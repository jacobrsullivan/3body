#!/usr/bin/env python
"""v_check, part 5: two further statements of the reports checked with my own label (v2_own.label):
  (i)  the re-check at tolerance 1e-15 (section 5.5): label changes between the main run and the
       re-check run of the same neighbour;
  (ii) the horizon hypothesis of set D (section 7.8): d_2000, d_8000, outcome word;
  (iii) energy errors: is any stored energy error negative (b1 compares the value, b2 its size)?
Reads only; writes <out>/v5_extra.json.
"""
import argparse
import csv
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v2_own as own  # noqa: E402  (my own code, same folder)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    T = os.path.join(os.path.abspath(a.root), "results", "110_round3_test", "test_run")
    res = {"recheck": {}, "negative_energy_errors": {}}
    for s in own.SETS:
        main_lab, neg = {}, 0
        with open(os.path.join(T, s, "neighbours.jsonl")) as f:
            for line in f:
                r = json.loads(line)
                h = r["horizons"].get("2000", {})
                if h.get("energy_err") is not None and h["energy_err"] < 0:
                    neg += 1
                if r["k"] % 8 == 0:
                    main_lab[(r["orbit"], r["rho_index"], r["k"])] = own.label(r, 2000)
        res["negative_energy_errors"][s] = neg
        n = ch = unmatched = 0
        tols = set()
        with open(os.path.join(T, s, "recheck_tol.jsonl")) as f:
            for line in f:
                r = json.loads(line)
                tols.add(r.get("tol"))
                key = (r["orbit"], r["rho_index"], r["k"])
                if key not in main_lab:
                    unmatched += 1
                    continue
                n += 1
                ch += ((own.label(r, 2000) == "R") != (main_lab[key] == "R"))
        res["recheck"][s] = {"matched_pairs": n, "unmatched": unmatched, "planned": len(main_lab),
                             "changes_regular_not_regular": ch, "tolerances_in_file": sorted(tols)}
    # ---- horizon hypothesis, set D ----
    rungs = own.LAD["D"]
    preds = list(csv.DictReader(open(os.path.join(T, "D", "predictions.csv"), newline="")))
    lab, _, _ = own.read_labels(os.path.join(T, "D", "neighbours.jsonl"), [2000])
    ll, nl, _ = own.read_labels(os.path.join(T, "D", "neighbours_long.jsonl"), [8000])

    def rad(table, o, N):
        cells = [table[o][N][j] for j in range(len(rungs))]
        return own.radius(rungs, [sum(1 for x in c if x == "R") for c in cells])
    xin, x2, x8 = [], [], []
    for p in preds:
        P = float(p["P"])
        r2, c2 = rad(lab, p["orbit_id"], 2000)
        if p["in_scope"] == "1" and c2 == 0:
            xin.append(math.log10(r2 / P))
        if p["group"] == "short_horizon":
            r8, c8 = rad(ll, p["orbit_id"], 8000)
            if c2 == 0 and c8 == 0 and P > 0 and math.isfinite(P):
                x2.append(math.log10(r2 / P))
                x8.append(math.log10(r8 / P))
    m_in = own.percentile(xin, 50)
    d2 = abs(own.percentile(x2, 50) - m_in)
    d8 = abs(own.percentile(x8, 50) - m_in)
    js = json.load(open(os.path.join(T, "D", "analysis", "r3_analysis_D.json")))
    res["horizon_hypothesis_D"] = {
        "long_records": nl, "scored_short_horizon_orbits": len(x2), "median_x_in_scope": m_in,
        "d_2000": d2, "d_8000": d8, "d_2000_minus_d_8000": d2 - d8,
        "outcome": "uninformative" if len(x2) < 20 else ("closer" if d8 < d2 else "not closer"),
        "script_block_horizon": {k: v for k, v in js["horizon"].items() if not isinstance(v, (dict, list))}}
    with open(os.path.join(a.out, "v5_extra.json"), "w") as f:
        json.dump(res, f, indent=1)
        f.write("\n")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
