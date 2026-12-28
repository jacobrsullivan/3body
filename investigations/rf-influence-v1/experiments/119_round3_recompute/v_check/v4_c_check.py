#!/usr/bin/env python
"""v_check, part 4: the predicted radii of agent c_predicted_radii, compared by my own code with
predictions.csv of the test.

    --first   own_values.jsonl of agent c (first pass, from the protocol text)
    --second  own_values_pass2.jsonl of agent c (second pass)
    --rerun   my rerun of recompute_c_pass2.py into the scratch folder
Reads only; writes <out>/v4_c_check.json.
"""
import argparse
import csv
import json
import os

SETS = ["A", "D", "C2", "L", "H", "U"]
Q5 = ["rho_geo", "E_perp", "P"]
Q1 = ["kappa_exact", "rho_S2"]


def load(path):
    return {(r["set"], r["orbit_id"]): r for r in map(json.loads, open(path))}


def rel(a, b):
    return abs(a - b) / abs(b)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--first", required=True)
    ap.add_argument("--second", required=True)
    ap.add_argument("--rerun", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    T = os.path.join(os.path.abspath(a.root), "results", "110_round3_test", "test_run")
    pred, first10 = {}, {}
    for s in SETS:
        rows = list(csv.DictReader(open(os.path.join(T, s, "predictions.csv"), newline="")))
        for r in rows:
            pred[(s, r["orbit_id"])] = r
        first10[s] = [r["orbit_id"] for r in rows if r["in_scope"] == "1"][:10]
    res = {}
    for name, path in (("first_pass", a.first), ("second_pass", a.second), ("my_rerun_of_second_pass", a.rerun)):
        d = load(path)
        blk = {"orbits": len(d),
               "orbits_are_the_earliest_10_in_scope_rows_of_predictions_csv":
                   all(sorted(o for (s_, o) in d if s_ == s) == sorted(first10[s]) for s in SETS)}
        for var in ("own", "frozen"):
            tol5 = 0.05 if var == "own" else 1e-9
            out = {}
            for q in Q1 + Q5:
                col = {"P": "P", "rho_geo": "rho_geo", "E_perp": "E_perp", "kappa_exact": "kappa_exact", "rho_S2": "rho_S2"}[q]
                tol = 1e-5 if q in Q1 else tol5
                worst, n_out, where, signed = 0.0, 0, [], []
                for key, r in d.items():
                    v = r["variants"][var][q]
                    ref = float(pred[key][col])
                    e = rel(v, ref)
                    if e > tol:
                        n_out += 1
                        where.append([key[0], key[1], ref, v, (v - ref) / ref])
                    worst = max(worst, e)
                out[q] = {"tolerance": tol, "values": len(d), "outside": n_out, "largest_relative_difference": worst,
                          "outside_list_set_orbit_script_recomputed_relative": where}
            flips = [[k[0], k[1]] for k, r in d.items()
                     if bool(r["variants"][var]["cap_binds"]) != (pred[k]["PE_binds"] == "1")]
            out["cap_binds_flag_differs"] = flips
            blk[var] = out
        res[name] = blk
    # rerun against the stored second pass, every number of the variants
    d2, d3 = load(a.second), load(a.rerun)
    worst = 0.0
    for k in d2:
        for var in ("own", "frozen"):
            for q in Q1 + Q5:
                worst = max(worst, rel(d3[k]["variants"][var][q], d2[k]["variants"][var][q]))
    res["my_rerun_against_the_stored_second_pass"] = {"largest_relative_difference": worst, "same_orbits": set(d2) == set(d3)}
    with open(os.path.join(a.out, "v4_c_check.json"), "w") as f:
        json.dump(res, f, indent=1)
        f.write("\n")
    for name in res:
        if name.startswith("my_rerun_against"):
            print(name, res[name])
            continue
        for var in ("own", "frozen"):
            print(name, var, {q: (res[name][var][q]["outside"], "%.2e" % res[name][var][q]["largest_relative_difference"])
                              for q in Q1 + Q5}, "cap flips", len(res[name][var]["cap_binds_flag_differs"]))


if __name__ == "__main__":
    main()
