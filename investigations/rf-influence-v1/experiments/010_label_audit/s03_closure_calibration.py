"""Calibration of the closure part of the decision rule on starting states that are NOT converged.

    .env/bin/python experiments/010_label_audit/s03_closure_calibration.py [--workers 6] [--n 120]

Development-tier orbits only (hristov fig8sat821, chor462, chor164_triv259). An orbit qualifies
when rung 0 of the audit decided it with a relative error below 1e-4; its rung-0 margin is the
reference. Its starting state (vx, vy, T) is then rounded to d = 6, 8, 10, 12 significant digits,
which gives a closure error of known origin, and labelled again in double precision. Recorded:
the shift of the margin, the closure error, jac_max, the error estimate of the rule (pair
difference scaled by closure / (jac_max * eps)), and the verdict. Questions answered by the
summary: how often does the estimate cover the true shift, how often is a decided verdict wrong,
and how do the simpler proxies closure * jac_max and closure * jac_max^2 compare.

Output: results/010_label_audit/closure_calibration.jsonl (resumable) and
closure_calibration_summary.json. Fixed seed.
"""
import argparse
import json
from decimal import Context, Decimal

import numpy as np

import audit_lib as A
from rfi import jobs, labels

DIGITS = (6, 8, 10, 12)
SUBSETS = ("fig8sat821", "chor462", "chor164_triv259")


def rounded(s, d):
    return format(Context(prec=d).create_decimal(Decimal(s)), "e")


def work(item):
    rec, ref = item["rec"], item["ref"]
    out = {"id": rec["id"], "subset": rec["subset"], "ref_margin": ref, "tstar": item["tstar"], "cases": []}
    s = rec["ic_strings"]
    for d in DIGITS:
        vx, vy, T = (float(rounded(s[k], d)) for k in ("vx", "vy", "T"))
        r = dict(rec, v0=[[vx, vy], [vx, vy], [-2 * vx, -2 * vy]], period=T, ic_strings={},
                 id=f'{rec["id"]}@{d}')
        o = labels.label_record(r, max_rung=0)
        if o["verdict"] == "error":
            out["cases"].append({"digits": d, "verdict": "error"})
            continue
        b = A.double_runs(o)[-1]
        raw = A.pair_diff_double(o)
        raw = float("nan") if raw is None else raw
        out["cases"].append({"digits": d, "verdict": o["verdict"], "decided_by": o.get("decided_by"),
                             "margin": o["margin"], "err": o["margin_err"], "raw_pair_diff": raw,
                             "closure": b.get("closure"), "jac_max": b.get("jac_max"),
                             "shift": abs(o["margin"] - ref) if b.get("ok") else float("nan")})
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--n", type=int, default=120, help="orbits per subset")
    args = ap.parse_args()
    assert 1 <= args.workers <= 6
    rng = np.random.default_rng(A.SEED)
    items = []
    for subset in SUBSETS:
        state = A.latest_state(subset, upto=0)
        recs = A.audit_records(subset)
        ok = [r for r in recs if (st := state.get(r["id"])) and st["verdict"] in ("stable", "unstable")
              and st["margin_err"] < 1e-4 * abs(st["margin"])]
        pick = sorted(int(i) for i in rng.choice(len(ok), min(args.n, len(ok)), replace=False))
        for i in pick:
            r = ok[i]
            items.append({"id": r["id"], "rec": A.slim(r), "ref": state[r["id"]]["margin"],
                          "tstar": float(r["given"]["T_star"])})
        print(subset, "qualifying", len(ok), "picked", len(pick), flush=True)
    out_path = A.OUT / "closure_calibration.jsonl"
    print(jobs.run(work, items, out_path, workers=args.workers, chunksize=4, log_every=100), flush=True)

    rows = [dict(c, id=r["id"], ref=r["ref_margin"]) for r in jobs.read(out_path) for c in r["cases"]
            if c["verdict"] != "error" and c.get("closure") is not None and np.isfinite(c.get("shift", np.nan))]
    summary = {"n_orbits": len(jobs.read(out_path)), "n_cases": len(rows), "by_digits": {}}
    q = [0.5, 0.9, 0.99, 1.0]
    for d in DIGITS + ("all",):
        sel = [c for c in rows if d == "all" or c["digits"] == d]
        if not sel:
            continue
        shift = np.array([max(c["shift"], 1e-300) for c in sel])
        clo = np.array([c["closure"] for c in sel])
        J = np.array([c["jac_max"] for c in sel])
        err = np.array([max(c["err"], 1e-300) for c in sel])
        raw = np.array([max(c["raw_pair_diff"], 1e-300) for c in sel])
        decided = np.array([c["verdict"] in ("stable", "unstable") for c in sel])
        wrong = np.array([c["verdict"] in ("stable", "unstable") and (c["margin"] > 0) != (c["ref"] > 0) for c in sel])
        sign_flip = np.array([(c["margin"] > 0) != (c["ref"] > 0) for c in sel])
        summary["by_digits"][str(d)] = {
            "cases": len(sel),
            "closure_quantiles_50_90_99_100": [float(x) for x in np.quantile(clo, q)],
            "shift_over_rule_estimate_quantiles": [float(x) for x in np.quantile(shift / err, q)],
            "rule_estimate_covers_shift_share": float(np.mean(shift <= err)),
            "ten_times_rule_estimate_covers_shift_share": float(np.mean(shift <= 10 * err)),
            "shift_over_raw_pair_difference_quantiles": [float(x) for x in np.quantile(shift / raw, q)],
            "shift_over_closure_times_J_quantiles": [float(x) for x in np.quantile(shift / (clo * J), q)],
            "shift_over_closure_times_J2_quantiles": [float(x) for x in np.quantile(shift / (clo * J * J), q)],
            "decided": int(decided.sum()), "decided_wrong": int(wrong.sum()),
            "margin_sign_flipped_by_truncation": int(sign_flip.sum()),
            "decided_wrong_ids": [c["id"] + f'@{c["digits"]}' for c, w in zip(sel, wrong) if w][:20],
        }
    # coverage of the estimate against the closure error, and what other closure bounds would decide
    # (a case counts as decided here when |margin| > DECIDE_FACTOR x estimate and closure <= bound)
    summary["by_closure"] = []
    for lo, hi in ((0, 1e-8), (1e-8, 1e-6), (1e-6, 1e-4), (1e-4, 1e-3), (1e-3, 1e-2), (1e-2, 1e-1), (1e-1, np.inf)):
        x = np.array([max(c["shift"], 1e-300) / max(c["err"], 1e-300) for c in rows if lo <= c["closure"] < hi])
        if len(x):
            summary["by_closure"].append({"closure_from": lo, "closure_to": hi, "cases": len(x),
                                          "ratio_median": float(np.median(x)), "ratio_99": float(np.quantile(x, 0.99)),
                                          "ratio_max": float(x.max()), "share_above_10": float(np.mean(x > 10))})
    summary["closure_bound_scan"] = []
    for bound in (1e-6, 1e-5, 1e-4, 1e-3, 1e-2, 1e-1, np.inf):
        dec = [c for c in rows if c["closure"] <= bound and abs(c["margin"]) > labels.DECIDE_FACTOR * c["err"]]
        summary["closure_bound_scan"].append({"bound": bound, "decided": len(dec),
                                              "wrong": sum((c["margin"] > 0) != (c["ref"] > 0) for c in dec)})
    (A.OUT / "closure_calibration_summary.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary, indent=1))
