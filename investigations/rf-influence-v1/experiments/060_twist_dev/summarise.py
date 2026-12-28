"""Experiment 060, part 3 (tables): final statuses and distributions from the job output.

Run from the investigation root (seconds; no integration):
    .env/bin/python experiments/060_twist_dev/summarise.py

Reads results/060_twist_dev/{roadmap_case2,fig8sat821,chor462}.jsonl (written by twist_job.py),
applies the library's default thresholds (rfi.normal_form.apply_thresholds) and writes
    results/060_twist_dev/table_<subset>.csv   one row per orbit tried
    results/060_twist_dev/summary.json         counts, distributions, lists
and prints the tables used in the README.
"""
import collections
import copy
import csv
import json
import math
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from rfi import catalog, normal_form as nf  # noqa: E402

OUT = ROOT / "results" / "060_twist_dev"
SUBSETS = {"roadmap_case2": ("liliao_large", "roadmap_case2"), "fig8sat821": ("hristov", "fig8sat821"),
           "chor462": ("hristov", "chor462")}
PCT = (0, 5, 25, 50, 75, 95, 100)
NEAR_DEGENERATE = 1e-3          # |smaller / larger eigenvalue of tau| below this is called near-degenerate


def pct(values):
    a = np.array([v for v in values if v is not None and math.isfinite(v)], dtype=float)
    if len(a) == 0:
        return None
    return {"n": int(len(a)), **{f"p{p}": float(np.percentile(a, p)) for p in PCT}}


def fmt(d, f="%.3g"):
    if d is None:
        return "-"
    return "  ".join(f % d[f"p{p}"] for p in PCT) + f"   (n={d['n']})"


def load(name):
    path = OUT / f"{name}.jsonl"
    if not path.exists():
        return []
    rows = [json.loads(l) for l in path.read_text().splitlines() if l.strip()]
    def read(fname):
        f = OUT / fname
        return [json.loads(l) for l in f.read_text().splitlines() if l.strip()] if f.exists() else []
    # verdicts of the current rfi.labels (relabel.py); twists computed by relabel.py for orbits
    # that became "stable"
    final = {x["id"]: x for x in read("labels_final.jsonl")}
    extra = {x["id"]: x for x in read("twist_extra.jsonl")}
    for r in rows:
        f = final.get(r["id"])
        if f is None:
            continue
        r["label_job"] = r["label"]
        r["label"] = {k: f.get(k) for k in ("verdict", "margin", "margin_err", "closure", "decided_by", "labels_sha256")}
        if f["verdict"] == "stable" and not r.get("twist") and r["id"] in extra:
            r["twist"], r["seconds_twist"] = extra[r["id"]]["twist"], extra[r["id"]].get("seconds_twist")
            r.pop("not_attempted", None)
        if f["verdict"] != "stable" and r.get("twist"):
            r["twist_not_counted"] = r["twist"]
            r["twist"] = None
            r["not_attempted"] = (f"rfi.labels (current version) verdict in double precision is '{f['verdict']}'; a twist "
                                  "computed under the earlier two-run verdict is not counted")
        elif f["verdict"] != "stable":
            r["not_attempted"] = f"rfi.labels verdict in double precision is '{f['verdict']}'"
    rescue = {}
    if (OUT / "rescue.jsonl").exists():                 # second pass (rescue_job.py)
        rescue = {x["id"]: x for x in (json.loads(l) for l in (OUT / "rescue.jsonl").read_text().splitlines() if l.strip())}
    for r in rows:
        if r.get("twist"):
            r["raw"] = copy.deepcopy(r["twist"])        # as computed, thresholds off
            nf.apply_thresholds(r["twist"])             # library defaults
            r["first_pass_status"] = r["twist"]["status"]
            if r["twist"]["status"] == "ill_conditioned" and r["id"] in rescue:
                r["second_pass"] = rescue[r["id"]]["twist"].get("multi")
                if rescue[r["id"]]["twist"]["status"] == "ok":
                    r["twist"] = rescue[r["id"]]["twist"]
                    r["rescued"] = True
            r["scores"] = nf.scores(r["twist"])
    return rows


def published(name):
    """Catalogue data used only for comparison and for explaining failures (development tier)."""
    src, sub = SUBSETS[name]
    out = {}
    for r in catalog.load(src, sub):
        g = r.get("given") or {}
        ang = g.get("stability_angles")
        out[r["id"]] = {"angles": sorted(float(a) for a in ang) if ang else None,
                        "twins": (r.get("derived") or {}).get("same_tstar_ids") or [],
                        "tstar": g.get("T_star")}
    return out


def reason(r):
    if r.get("twist") is None:
        return r.get("not_attempted", "not attempted")
    t = r["twist"]
    s = t["status"]
    if s == "ok":
        return ""
    if s == "near_resonance":
        k = t["delta4_k"]
        return f"resonance {k[0]} w1 + {k[1]} w2 = {k[2]} at distance {t['delta4']:.2e} < res_tol {t['res_tol']:g}"
    if s == "ill_conditioned":
        u = t["unreliable"]
        txt = (f"error estimate of tau {u['tau_err_rel']:.1e} (jet symplecticity defect "
               f"{max(t['sympl_defect_rel']):.1e}) above err_tol {t['err_tol']:g}")
        m = r.get("second_pass")
        if m:
            est = ", ".join("%.0e" % e if e is not None else "-" for e in m["estimates"])
            sp = "%.1e" % m["spread_rel"] if m.get("spread_rel") is not None else "-"
            txt += f"; second pass from 4 starting points: estimates {est}, disagreement of the two best {sp}"
        return txt
    return f"{s}: {t.get('error', '')}"


def table(name, rows, pub):
    cols = ["id", "m1", "m2", "m3", "period", "relative_rotation", "label_verdict", "label_margin", "label_margin_err",
            "status", "reason", "omega1", "omega2", "published_omega1", "published_omega2", "sigma1", "sigma2",
            "tau11", "tau12", "tau22", "det_tau", "action_unit_T_absH", "det_tau_hat", "tau_cond_inv", "inertia_pos",
            "inertia_neg", "tau_err_rel", "sympl_defect_rel_max", "delta4", "delta4_k", *[f"delta_order{q}" for q in range(1, 9)],
            "nearest_res_1", "nearest_res_2", "nearest_res_3", "h2_max", "h3_max", "S0_margin", "S1_resdist",
            "S2_twist_reach", "S3_nf_radius", "S4_combined", "S5_twist_cond", "seconds"]
    with (OUT / f"table_{name}.csv").open("w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(cols)
        for r in sorted(rows, key=lambda r: r["id"]):
            t = r.get("twist") or {}
            ok = t.get("status") == "ok"
            pa = (pub.get(r["id"]) or {}).get("angles") or [None, None]
            om = t.get("omega") or [None, None]
            tau = t.get("tau") if ok else None
            res = t.get("resonances") or []
            sc = r.get("scores") or {}
            dq = t.get("delta_by_order") or [None] * 8
            rs = [f"{x['k'][0]} w1 + {x['k'][1]} w2 = {x['k0']} (order {x['order']}, dist {x['dist']:.3e})" for x in res[:3]]
            rs += [""] * (3 - len(rs))
            w.writerow([r["id"], *r["masses"], t.get("period", r["period_in"]), t.get("relative_rotation", r["relative_rotation_in"]),
                        r["label"]["verdict"], r["label"]["margin"], r["label"]["margin_err"], t.get("status", "not_attempted"),
                        reason(r), om[0], om[1], pa[0], pa[1],
                        *(t["sigma"] if ok else [None, None]),
                        *([tau[0][0], tau[0][1], tau[1][1]] if ok else [None] * 3),
                        t.get("det_tau"), t.get("action_unit"), t.get("det_tau_hat"), t.get("tau_cond_inv"),
                        *(t["tau_inertia"] if ok else [None, None]), t.get("tau_err_rel"),
                        max(t["sympl_defect_rel"]) if t.get("sympl_defect_rel") else None,
                        t.get("delta4"), " ".join(map(str, t["delta4_k"])) if t.get("delta4_k") else None, *dq, *rs,
                        t.get("h2_max"), t.get("h3_max"), *[sc.get(k) for k in ("S0_margin", "S1_resdist", "S2_twist_reach",
                                                                              "S3_nf_radius", "S4_combined", "S5_twist_cond")],
                        (r.get("seconds_label") or 0) + (r.get("seconds_twist") or 0)])


def summarise(name, rows, pub):
    s = {"n_tried": len(rows)}
    s["label_verdicts"] = dict(collections.Counter(r["label"]["verdict"] for r in rows))
    s["twist_status"] = dict(collections.Counter((r.get("twist") or {}).get("status", "not_attempted") for r in rows))
    ok = [r for r in rows if (r.get("twist") or {}).get("status") == "ok"]
    s["n_ok"] = len(ok)
    s["not_done"] = [{"id": r["id"], "period": r["period_in"], "label": r["label"]["verdict"],
                      "margin": r["label"]["margin"], "margin_err": r["label"]["margin_err"],
                      "published_angles": (pub.get(r["id"]) or {}).get("angles"), "reason": reason(r)}
                     for r in sorted(rows, key=lambda r: r["id"]) if (r.get("twist") or {}).get("status") != "ok"]
    T = [r["twist"] for r in ok]
    s["abs_det_tau_hat"] = pct([abs(t["det_tau_hat"]) for t in T])
    s["log10_abs_det_tau_hat"] = pct([math.log10(abs(t["det_tau_hat"])) for t in T if t["det_tau_hat"] != 0])
    s["abs_det_tau_raw"] = pct([abs(t["det_tau"]) for t in T])
    s["tau_cond_inv"] = pct([t["tau_cond_inv"] for t in T])
    s["det_sign"] = dict(collections.Counter("positive" if t["det_tau"] > 0 else "negative" for t in T))
    s["inertia"] = dict(collections.Counter(f"{t['tau_inertia'][0]}+ {t['tau_inertia'][1]}-" for t in T))
    s["krein_signs"] = dict(collections.Counter(f"({t['sigma'][0]:+d}, {t['sigma'][1]:+d})" for t in T))
    s["tau_err_rel"] = pct([t["tau_err_rel"] for t in T])
    s["det_err_rel"] = pct([t["det_err_est"] / abs(t["det_tau"]) for t in T if t["det_tau"] != 0])
    s["sympl_defect_rel_max"] = pct([max(t["sympl_defect_rel"]) for t in T])
    s["omega1"] = pct([t["omega"][0] for t in T])
    s["omega2"] = pct([t["omega"][1] for t in T])
    s["delta4"] = pct([t["delta4"] for t in T])
    s["delta_by_order"] = {str(q): pct([t["delta_by_order"][q - 1] for t in T]) for q in range(1, 9)}
    s["delta_up_to_order8"] = pct([min(t["delta_by_order"]) for t in T])
    s["nearest_low_order_vector"] = dict(collections.Counter(
        f"{t['delta4_k'][0]} w1 + {t['delta4_k'][1]} w2 = {t['delta4_k'][2]}" for t in T).most_common(8))
    s["nearest_vector_up_to_8"] = dict(collections.Counter(
        f"order {t['resonances'][0]['order']}" for t in T).most_common(8))
    for k in ("S0_margin", "S1_resdist", "S2_twist_reach", "S3_nf_radius", "S4_combined", "S5_twist_cond"):
        s[k] = pct([r["scores"][k] for r in ok])
    s["twist_reach_limiting_order"] = dict(collections.Counter(
        f"{t['resonance_actions'][3]['k']}" for t in T if t["resonance_actions"][3]["k"]).most_common(6))
    near = sorted([r for r in ok if r["twist"]["tau_cond_inv"] < NEAR_DEGENERATE], key=lambda r: r["twist"]["tau_cond_inv"])
    s["near_degenerate_threshold"] = NEAR_DEGENERATE
    s["n_near_degenerate"] = len(near)
    s["near_degenerate"] = [{"id": r["id"], "masses": r["masses"], "tau": r["twist"]["tau"], "det_tau": r["twist"]["det_tau"],
                             "det_err_est": r["twist"]["det_err_est"], "tau_cond_inv": r["twist"]["tau_cond_inv"],
                             "omega": r["twist"]["omega"]} for r in near[:15]]
    # determinant not distinguishable from zero at the estimated accuracy
    s["n_det_within_error_of_zero"] = sum(1 for t in T if abs(t["det_tau"]) <= 10 * t["det_err_est"])
    s["det_within_error_of_zero"] = [{"id": r["id"], "det_tau": r["twist"]["det_tau"], "det_err_est": r["twist"]["det_err_est"],
                                      "tau_cond_inv": r["twist"]["tau_cond_inv"], "tau_err_rel": r["twist"]["tau_err_rel"]}
                                     for r in ok if abs(r["twist"]["det_tau"]) <= 10 * r["twist"]["det_err_est"]]
    # audit against published angles (Hristov subsets only)
    diffs = []
    for r in rows:
        t = r.get("twist") or {}
        pa = (pub.get(r["id"]) or {}).get("angles")
        if pa and t.get("omega"):
            diffs.append((max(abs(t["omega"][0] - pa[0]), abs(t["omega"][1] - pa[1])), t["status"]))
    if diffs:
        s["omega_minus_published_ok"] = pct([d for d, st in diffs if st == "ok"])
        s["omega_minus_published_other"] = pct([d for d, st in diffs if st != "ok"])
    # two catalogue rows of the same orbit (same T*): an independent accuracy check. Computed on the
    # raw results (thresholds off) of every pair, and separately on pairs whose final status is ok.
    def twin_stats(pool, field):
        byid = {r["id"]: r for r in pool}
        pairs = []
        for r in pool:
            for tw in (pub.get(r["id"]) or {}).get("twins", []):
                if tw in byid and r["id"] < tw:
                    a, b = r[field], byid[tw][field]
                    ha, hb = np.array(a["tau_hat"]), np.array(b["tau_hat"])
                    pairs.append({"ids": [r["id"], tw],
                                  "det_hat_rel_diff": abs(a["det_tau_hat"] - b["det_tau_hat"]) / abs(a["det_tau_hat"]),
                                  "tau_hat_rel_diff": float(np.abs(ha - hb).max() / np.abs(ha).max()),
                                  "omega_diff": max(abs(a["omega"][i] - b["omega"][i]) for i in range(2)),
                                  "sigma_equal": a["sigma"] == b["sigma"],
                                  "est": max(a["tau_err_rel"], b["tau_err_rel"]), "delta4": a["delta4"]})
        return {"n_pairs": len(pairs), "sigma_equal": sum(1 for p in pairs if p["sigma_equal"]),
                "det_hat_rel_diff": pct([p["det_hat_rel_diff"] for p in pairs]),
                "tau_hat_rel_diff": pct([p["tau_hat_rel_diff"] for p in pairs]),
                "ratio_true_over_estimate": pct([p["tau_hat_rel_diff"] / p["est"] for p in pairs if p["est"] > 0]),
                "worst": sorted(pairs, key=lambda p: -p["tau_hat_rel_diff"])[:5]}
    s["twin_rows_raw"] = twin_stats([r for r in rows if (r.get("raw") or {}).get("status") == "ok"], "raw")
    s["twin_rows"] = twin_stats(ok, "twist")
    s["first_pass_status"] = dict(collections.Counter(r.get("first_pass_status", "not_attempted") for r in rows))
    s["n_second_pass_tried"] = sum(1 for r in rows if r.get("second_pass"))
    s["n_second_pass_ok"] = sum(1 for r in rows if r.get("rescued"))
    s["second_pass_ok_ids"] = sorted(r["id"] for r in rows if r.get("rescued"))
    raw = [r["raw"] for r in rows if (r.get("raw") or {}).get("status") == "ok"]
    s["raw_error_estimate_by_distance"] = [
        {"delta4_range": [lo, hi], "n": len(sel), "tau_err_rel": pct([t["tau_err_rel"] for t in sel]),
         "period": pct([t["period"] for t in sel])}
        for lo, hi in ((0, 1e-4), (1e-4, 3e-4), (3e-4, 1e-3), (1e-3, 3e-3), (3e-3, 1e-2), (1e-2, 1.0))
        for sel in [[t for t in raw if lo <= t["delta4"] < hi]]]
    s["seconds_per_orbit"] = pct([(r.get("seconds_twist") or 0) for r in ok])
    return s


def main():
    summary = {"thresholds": {"res_tol": nf.DEFAULT_RES_TOL, "err_tol": nf.DEFAULT_ERR_TOL, "max_order": nf.DEFAULT_MAX_ORDER}}
    for name in SUBSETS:
        rows = load(name)
        if not rows:
            print(name, "no output yet")
            continue
        pub = published(name)
        table(name, rows, pub)
        s = summarise(name, rows, pub)
        summary[name] = s
        print(f"\n=== {name}: tried {s['n_tried']}; label verdicts {s['label_verdicts']}; twist status {s['twist_status']}")
        print(f"  first pass: {s['first_pass_status']}; second pass tried {s['n_second_pass_tried']}, ok {s['n_second_pass_ok']}")
        print("percentiles: min 5 25 50 75 95 max")
        for key, f in (("abs_det_tau_hat", "%.3g"), ("log10_abs_det_tau_hat", "%.2f"), ("abs_det_tau_raw", "%.3g"),
                       ("tau_cond_inv", "%.2e"), ("tau_err_rel", "%.1e"), ("det_err_rel", "%.1e"), ("sympl_defect_rel_max", "%.1e"),
                       ("omega1", "%.4f"), ("omega2", "%.4f"), ("delta4", "%.4f"), ("delta_up_to_order8", "%.5f"),
                       ("S0_margin", "%.2e"), ("S1_resdist", "%.2e"), ("S2_twist_reach", "%.2e"), ("S3_nf_radius", "%.2e"),
                       ("S4_combined", "%.2e"), ("S5_twist_cond", "%.2e"), ("seconds_per_orbit", "%.1f")):
            print(f"  {key:26s} {fmt(s[key], f)}")
        for q in range(1, 9):
            print(f"  delta order {q}              {fmt(s['delta_by_order'][str(q)], '%.4f')}")
        for key in ("det_sign", "inertia", "krein_signs", "nearest_low_order_vector", "nearest_vector_up_to_8",
                    "twist_reach_limiting_order"):
            print(f"  {key}: {s[key]}")
        print(f"  near-degenerate twist (cond_inv < {NEAR_DEGENERATE}): {s['n_near_degenerate']}; "
              f"det within 10 x error of zero: {s['n_det_within_error_of_zero']}")
        for d in s["near_degenerate"][:5]:
            print("    ", d["id"], "tau", np.round(d["tau"], 5).tolist(), "det %.4g +- %.1g" % (d["det_tau"], d["det_err_est"]),
                  "cond_inv %.1e" % d["tau_cond_inv"])
        if "omega_minus_published_ok" in s:
            print("  |omega - published| (status ok):   ", fmt(s["omega_minus_published_ok"], "%.1e"))
            print("  |omega - published| (other status):", fmt(s["omega_minus_published_other"], "%.1e"))
        for key, lab in (("twin_rows_raw", "all computed pairs (thresholds off)"), ("twin_rows", "pairs with final status ok")):
            tw = s[key]
            print(f"  twin rows of one orbit, {lab}: {tw['n_pairs']} pairs; Krein signs equal in {tw['sigma_equal']}")
            print(f"     tau_hat rel diff {fmt(tw['tau_hat_rel_diff'], '%.1e')}")
            print(f"     true difference / internal estimate: {fmt(tw['ratio_true_over_estimate'], '%.1f')}")
        print("  raw internal error estimate of tau by distance to the nearest resonance of order <= 4:")
        for b in s["raw_error_estimate_by_distance"]:
            if b["n"]:
                print(f"     delta4 in [{b['delta4_range'][0]:g}, {b['delta4_range'][1]:g}): n={b['n']}  "
                      f"median {b['tau_err_rel']['p50']:.1e}  max {b['tau_err_rel']['p100']:.1e}  "
                      f"(periods {b['period']['p0']:.0f} to {b['period']['p100']:.0f})")
        print(f"  not done ({len(s['not_done'])}):")
        for d in s["not_done"]:
            pa = d["published_angles"]
            print("    ", d["id"], "T=%.1f" % d["period"], "| label", d["label"], "margin %.1e +- %.0e" % (d["margin"], d["margin_err"]),
                  "| published angles", ("%.2e %.4f" % tuple(pa)) if pa else "-", "|", d["reason"])
    (OUT / "summary.json").write_text(json.dumps(nf.jsonable(summary), indent=1))
    print("\nwritten", OUT / "summary.json")


if __name__ == "__main__":
    main()
