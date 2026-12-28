"""Round 4, simulation S3, cases (a) and (b): can "ahead" be reached, and by what?

STATUS: DEVELOPMENT PHASE of round 4 (27 December 2026); written by an AI research agent (task
label `simulations`). Development data only (the stored neighbour records of round-3 sets L and
U, read with the frozen label module; development sets devL, H, devH). No list, label or pilot
file of a round-4 family is read; no orbit is integrated. THESE CASES MOVE NOTHING: the band of
T3 follows from the nulls (c) and (d) alone (s3_t3_band.py).

PREPILOT_LOCK_ROUND4.md, section 11, row S3: "(a) the radius measured from one half of the
stored neighbours, a stand-in for a perfect prediction of the other half, on a family smooth in
its labels and on one rough in them; (b) a label rule from another sample" ... shows "whether
'ahead' can be reached; whether a noisy opponent hands it out".

Case (a). The 32 stored neighbours of every rung are split by their draw index k: the 16 with
even k and the 16 with odd k. The radius measured from one half (rho_50 of its share curve, the
coded value when it is censored) is the predicted radius; the other half is the outcome: its
share curve gives the measured radius, the near pairs, the answers, and the radii that rule Q
and rule N are fitted on. Both directions are run. Sets: L (Lagrange, rough in its labels) and
U (prograde hierarchical, smooth in its labels), the stand-in families of the band rule.
The label of a neighbour is label v2 of the frozen module (experiments/100_label_repair/
label_v2.py, imported read-only), with mu of the orbit, as r3_tables.share_curve forms it; the
script checks that all 32 neighbours together give the stored count of every rung.

Case (b). A label rule fitted on another development sample of the family (least squares on
the standardised labels: linear, and all terms of degree at most 2) is scored against the
opponent on the full stored share curves: L from devL, devL from L, H from devH, devH from H.
Set U has no other sample.

In both cases: the full set, and 2,000 samples of 48 of its orbits drawn without replacement
(sorted), with the opponents fitted again on the sample, as the nulls of the band rule do.
T3 is read by r4_stats (t3_opponents, set_opponent, t3_word) at every band of the rule.

Run (about 2 minutes, one process):
  PYTHONDONTWRITEBYTECODE=1 .env/bin/python -B experiments/134_round4_sims/s3_cases_a_b.py
"""
import argparse
import collections
import json
import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import sims_common as C  # noqa: E402

sys.path.insert(0, str(C.ROOT / "experiments" / "100_label_repair"))
import label_v2 as V2  # noqa: E402  (frozen; imported read-only)

SEED = [20270104, 134, 3]
N_SUB = 2000
RUN = C.ROOT / "results" / "110_round3_test" / "test_run"
LAG = [("beta", "id"), ("q", "log10"), ("e", "id")]
HIER = [("q_in", "id"), ("q_out", "id"), ("X", "log10")]
LABELS = {"L": LAG, "devL": LAG, "U": HIER, "H": HIER, "devH": HIER}
S3_BAND = C.OUT / "S3" / "s3_band.json"


def labels_of(records, labels):
    st = C.stats()
    return np.stack([st.transform([r[c] for r in records], how) for c, how in labels], axis=1)


def half_curves(name):
    """Per in-scope orbit of a round-3 set (order of orbit_table.csv): the numbers of regular
    neighbours per rung among the draws with even k and with odd k."""
    table = [r for r in C.read_csv(RUN / name / "orbit_table.csv") if r["group"] == "in_scope"]
    ids = [r["orbit_id"] for r in table]
    mu = {r["orbit_id"]: float(r["mu"]) for r in table}
    horizon = {r["orbit_id"]: int(r["n_periods"]) for r in table}
    want = set(ids)
    counts = {i: collections.defaultdict(lambda: [0, 0, 0, 0]) for i in ids}     # rho -> [reg even, n even, reg odd, n odd]
    with open(RUN / name / "neighbours.jsonl") as fh:
        for line in fh:
            if not line.strip():
                continue
            r = json.loads(line)
            if r.get("status") == "error" or r.get("orbit") not in want or r["id"].split("|")[1] != "iso":
                continue
            o = r["orbit"]
            reg = V2.label(r, horizon[o], {"mu": mu[o]}) == "regular_near"
            c = counts[o][float(r["rho"])]
            j = 0 if int(r["k"]) % 2 == 0 else 2
            c[j] += int(reg)
            c[j + 1] += 1
    stored = collections.defaultdict(dict)
    for r in C.read_csv(RUN / name / "share_curves.csv"):
        if r["which"] == "final" and r["orbit_id"] in want and int(r["horizon"]) == horizon[r["orbit_id"]]:
            stored[r["orbit_id"]][float(r["rho"])] = (int(r["n_regular_v2"]), int(r["n"]))
    rungs = sorted(counts[ids[0]])
    even, odd, bad = [], [], 0
    for i in ids:
        if sorted(counts[i]) != rungs:
            raise SystemExit(f"{name} {i}: the rungs of the neighbour records are not those of the set")
        for rho in rungs:
            c = counts[i][rho]
            bad += (c[0] + c[2], c[1] + c[3]) != stored[i][rho] or c[1] != 16 or c[3] != 16
        even.append([counts[i][rho][0] / counts[i][rho][1] for rho in rungs])
        odd.append([counts[i][rho][2] / counts[i][rho][3] for rho in rungs])
    return np.array(rungs), np.array(even), np.array(odd), int(bad), len(ids) * len(rungs)


def t3_reading(cv, lab, radius, bands):
    """The difference to the opponent and the word at every band, for the radii `radius` on the
    curves cv with the labels lab (the pipeline's functions)."""
    st = C.stats()
    opp = st.set_opponent(cv, st.t3_opponents(cv.rho50, cv.code, lab, lab, "quadratic"))
    n_near = int(cv.n_near.sum())
    rf = int(cv.right(radius).sum())
    d = (rf - opp["right"]) / n_near
    return {"near_pairs": n_near, "right_rule": rf, "right_Q": opp["right_Q"], "right_N": opp["right_N"], "opponent": opp["chosen"],
            "difference": d, "words": {str(b): st.t3_word(rf, opp["right"], n_near, b)[1] for b in bands},
            "radii_inside_the_ladder": opp["radii_inside_the_ladder"], "orbits_where_Q_took_N": opp["orbits_where_Q_took_N"]}


def with_subsamples(rungs, share, lab, radius, bands, rng, n_sub):
    st = C.stats()
    full = t3_reading(st.Curves(rungs, share), lab, radius, bands)
    n = share.shape[0]
    if n <= 48:          # a set of 48 orbits or fewer has no sample of 48 that differs from it (devL: 46 on one ladder)
        return {"orbits": n, "full_set": full, "samples_of_48": None}
    cnt = {str(b): {"ahead": 0, "level": 0, "behind": 0} for b in bands}
    d = np.zeros(n_sub)
    for i in range(n_sub):
        idx = np.sort(rng.choice(n, 48, replace=False))
        r = t3_reading(st.Curves(rungs, share[idx]), lab[idx], radius[idx], bands)
        d[i] = r["difference"]
        for b in bands:
            cnt[str(b)][r["words"][str(b)]] += 1
    return {"orbits": n, "full_set": full, "samples_of_48": {"samples": n_sub, "mean_difference": float(d.mean()), "sd": float(d.std()), "words": cnt}}


def label_rule(lab_fit, y_fit, lab_target, design):
    st = C.stats()
    L = np.vstack([lab_fit, lab_target])
    n = len(lab_fit)
    z = st.standardise(L, np.arange(n))
    A = st.t3_design(z, "quadratic") if design == "quadratic" else st.t3_design(
        z, "linear_class_signs", classes=np.zeros(len(L)), class_levels=[], signs=np.zeros((len(L), 0)))
    out = np.full(len(lab_target), np.nan)
    for k in range(len(lab_target)):
        p, why = st.rule_q_predict(A[:n], y_fit, A[n + k])
        if p is None:
            raise SystemExit(f"the label rule could not be fitted: {why}")
        out[k] = 10.0 ** p
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(C.OUT / "S3"))
    ap.add_argument("--samples", type=int, default=N_SUB)
    a = ap.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    st = C.stats()
    bands = st.T3_BANDS
    band = {q: v["band"] for q, v in json.loads(S3_BAND.read_text())["band_per_quota"].items()} if S3_BAND.exists() else {}
    t0 = time.time()
    S = C.stand_in_sets(["L", "U", "H", "devL", "devH"])
    case_a, case_b = [], []
    for si, name in enumerate(("L", "U")):
        s = S[name]
        lab = labels_of(s.all_records, LABELS[name])
        rungs, even, odd, bad, cells = half_curves(name)
        if bad or not np.allclose(rungs, s.rungs, rtol=1e-12, atol=0):
            raise SystemExit(f"set {name}: the labels formed here do not give the stored counts on {bad} of {cells} (orbit, rung) cells")
        for di, (pred_half, out_half, what) in enumerate(((even, odd, "predicted from the even draws, scored on the odd draws"),
                                                         (odd, even, "predicted from the odd draws, scored on the even draws"))):
            pred = st.Curves(rungs, pred_half).rho50
            res = with_subsamples(rungs, out_half, lab, pred, bands, np.random.default_rng(SEED + [0, si, di]), a.samples)
            res.update({"set": name, "direction": what, "cells_whose_32_labels_give_the_stored_count": cells - bad, "cells": cells,
                        "predicting_radii_censored": int((st.Curves(rungs, pred_half).code != 0).sum())})
            case_a.append(res)
    for pi, (name, other) in enumerate((("L", "devL"), ("devL", "L"), ("H", "devH"), ("devH", "H"))):
        s = S[name]
        kept = sorted([r for r in s.all_records if r["key"] in set(s.keys)], key=lambda r: s.keys.index(r["key"]))
        lab = labels_of(kept, LABELS[name])
        fit = [r for r in S[other].all_records if r["code"] == 0]
        lab_f, y_f = labels_of(fit, LABELS[other]), np.log10(np.array([r["rho50"] for r in fit]))
        for di, design in enumerate(("linear", "quadratic")):
            pred = label_rule(lab_f, y_f, lab, design)
            res = with_subsamples(s.rungs, s.share, lab, pred, bands, np.random.default_rng(SEED + [1, pi, di]), a.samples)
            res.update({"set": name, "rule": f"{design} in the labels, fitted on {len(fit)} orbits of {other}"})
            case_b.append(res)
    wall = time.time() - t0
    js = {"simulation": "S3, cases (a) and (b)", "moves": "nothing; the band follows from the nulls (c) and (d) alone",
          "band_of_S3_per_quota": band, "bands": list(bands), "samples_of_48_per_case": a.samples, "case_a": case_a, "case_b": case_b}
    (out / "s3_cases_a_b.json").write_text(json.dumps(js, indent=1) + "\n")

    def words(res, b):
        if res["samples_of_48"] is None:
            return "no sample (fewer than 49 orbits)"
        w = res["samples_of_48"]["words"][str(b)]
        n = res["samples_of_48"]["samples"]
        return f"{w['ahead'] / n:.3f} / {w['level'] / n:.3f} / {w['behind'] / n:.3f}"

    hdr = ["Near pairs", "Right: rule; Q; N", "Opponent", "Difference, all orbits"] + [f"word at {b:.2f}" for b in bands] \
        + ["48 orbits: mean difference (sd)"] + [f"48 orbits, ahead / level / behind at {b:.2f}" for b in (0.03, 0.06, 0.08)]

    def row(res):
        f = res["full_set"]
        return [f["near_pairs"], f"{f['right_rule']}; {f['right_Q']}; {f['right_N']}", f["opponent"], f"{f['difference']:+.4f}"] \
            + [f["words"][str(b)] for b in bands] \
            + [f"{res['samples_of_48']['mean_difference']:+.4f} ({res['samples_of_48']['sd']:.4f})" if res["samples_of_48"] else "no sample"] \
            + [words(res, b) for b in (0.03, 0.06, 0.08)]

    md = ["# Simulation S3, cases (a) and (b): whether \"ahead\" can be reached, and by what", "",
          "Written by `experiments/134_round4_sims/s3_cases_a_b.py`. Development data only; hindsight; no verdict attaches to any number. "
          "These cases move nothing: the band of T3 follows from the nulls (c) and (d) alone (`s3_tables.md`).", "",
          "Band of simulation S3: " + ", ".join(f"{b} at {q} orbits" for q, b in band.items()) + ".", "",
          "## Case (a): the radius measured from one half of the stored neighbours, scored on the other half", "",
          "16 neighbours per rung in each half. The opponents are fitted on the radii of the scored half.", "",
          C.table(["Set", "Direction", "Predicting radii censored"] + hdr,
                  [[r["set"], r["direction"], r["predicting_radii_censored"]] + row(r) for r in case_a]), "",
          "The labels of all 32 neighbours formed here give the stored count of regular neighbours on "
          + "; ".join(f"{r['cells_whose_32_labels_give_the_stored_count']} of {r['cells']} (orbit, rung) cells of set {r['set']}" for r in case_a[::2]) + ".", "",
          "## Case (b): a label rule fitted on another sample of the family", "",
          C.table(["Scored set", "Rule"] + hdr, [[r["set"], r["rule"]] + row(r) for r in case_b]), ""]
    (out / "s3_cases_a_b.md").write_text("\n".join(md))
    sums = {n: C.sha(out / n) for n in ("s3_cases_a_b.json", "s3_cases_a_b.md")}
    (out / "s3_cases_a_b_run_log.json").write_text(json.dumps({"wall_seconds": round(wall, 1), "ended_utc": time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime()),
                                                                 "r4_stats_version": st.VERSION, "sha256_r4_stats_when_loaded": C.stats_sha_when_loaded(),
                                                                 "sha256_script": C.sha(__file__), "sha256_label_v2": C.sha(C.ROOT / "experiments/100_label_repair/label_v2.py"),
                                                                 "numpy": np.__version__, "sha256_outputs": sums}, indent=1) + "\n")
    print("\n".join(md))
    print(json.dumps(sums, indent=1))


if __name__ == "__main__":
    main()
