#!/usr/bin/env python
"""v_check, part 6.  EXPLORATORY: decides nothing; the verdicts are those of the frozen script.

Question (task item 1): what would the bar statistics and the verdicts be with the predicted
radii of the FIRST pass of agent c_predicted_radii, i.e. computed from the protocol text
  variant "own"     with a basis of the reduced normal space other than the frozen one,
  variant "frozen"  with the frozen basis function on states at phase times computed from the
                    text (not with the last-bit arithmetic of the pipeline)?
Agent c recomputed 10 orbits per set.  Here its unchanged first-pass code (recompute_c.py,
--n 128) was run on EVERY in-scope orbit of the six sets, into the scratch folder; this script
puts those radii in the place of column P and runs my own statistics (v2_own.py) on them.
The measured radii are unchanged.  Reads only; writes <out>/v6_other_basis.json.
"""
import argparse
import csv
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import v2_own as own  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--values", required=True, help="output of recompute_c.py --n 128 (scratch)")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    root = os.path.abspath(a.root)
    T = os.path.join(root, "results", "110_round3_test", "test_run")
    vals = {}
    for line in open(a.values):
        r = json.loads(line)
        vals.setdefault(r["set"], {})[r["orbit_id"]] = r
    res = {"what": "EXPLORATORY; no result of the test. Bars with the predicted radii of another basis.", "sets": {}}
    for s in own.SETS:
        preds = {r["orbit_id"]: r for r in csv.DictReader(open(os.path.join(T, s, "predictions.csv"), newline=""))}
        ins = [o for o, r in preds.items() if r["in_scope"] == "1"]
        blk = {"in_scope_orbits": len(ins), "in_scope_orbits_recomputed": sum(1 for o in ins if o in vals.get(s, {}))}
        base = own.one_set(s, root, None, p_override={})
        blk["registered_P"] = {"bars": {b: v["value"] for b, v in base["bars"].items()},
                               "met": {b: v["met"] for b, v in base["bars"].items()}, "verdict": base["verdict"],
                               "verdict_orbit_level": base.get("verdict_orbit_level")}
        for var in ("own", "frozen"):
            ov, d = {}, []
            n_cap_flip = 0
            for o in ins:
                v = vals[s][o]["variants"][var]
                ov[o] = v["P"]
                d.append(math.log10(v["P"] / float(preds[o]["P"])))
                n_cap_flip += bool(v["cap_binds"]) != (preds[o]["PE_binds"] == "1")
            r = own.one_set(s, root, None, p_override=ov)
            rel = [abs(10 ** x - 1) for x in d]
            blk["P_of_variant_" + var] = {
                "P_against_script": {"median_log10_ratio": own.percentile(d, 50), "largest_relative_difference": max(rel),
                                     "orbits_outside_5_percent": sum(1 for x in rel if x > 0.05),
                                     "orbits_outside_1e-9": sum(1 for x in rel if x > 1e-9),
                                     "cap_binds_flag_differs": n_cap_flip},
                "kappa_exact_largest_relative_difference": max(
                    abs(vals[s][o]["variants"][var]["kappa_exact"] / float(preds[o]["kappa_exact"]) - 1) for o in ins),
                "rho_S2_largest_relative_difference": max(
                    abs(vals[s][o]["variants"][var]["rho_S2"] / float(preds[o]["rho_S2"]) - 1) for o in ins),
                "bars": {b: v["value"] for b, v in r["bars"].items()},
                "met": {b: v["met"] for b, v in r["bars"].items()},
                "bar_decisions_that_differ_from_the_registered": [b for b, v in r["bars"].items() if v["met"] != base["bars"][b]["met"]],
                "near_right_P": r["near_right_P"], "near_right_C0": r["near_right_C0"], "near_pairs": r["near_pairs"],
                "verdict": r["verdict"], "verdict_orbit_level": r.get("verdict_orbit_level")}
        res["sets"][s] = blk
    with open(os.path.join(a.out, "v6_other_basis.json"), "w") as f:
        json.dump(res, f, indent=1)
        f.write("\n")
    for s in own.SETS:
        b = res["sets"][s]
        print(s, b["in_scope_orbits"], b["in_scope_orbits_recomputed"])
        for k in ("registered_P", "P_of_variant_own", "P_of_variant_frozen"):
            print("   ", k, {x: round(y, 5) for x, y in b[k]["bars"].items()}, b[k]["met"], b[k]["verdict"],
                  b[k].get("verdict_orbit_level") or "", b[k].get("P_against_script", ""))


if __name__ == "__main__":
    main()
