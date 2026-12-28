#!/usr/bin/env python
"""Round 3, protocol 8.4 step 5 (c): comparison of the recomputed predicted radii
(own_values*.jsonl, written by recompute_c.py) with predictions.csv of the test run.

Reads only; writes a JSON and a Markdown table file beside the own values.

Run:  PYTHONDONTWRITEBYTECODE=1 .env/bin/python -B \
        experiments/119_round3_recompute/c_predicted_radii/compare_c.py \
        --own <own_values.jsonl> --tag <tag>
"""
from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TEST = ROOT / "results" / "110_round3_test" / "test_run"
OUT = ROOT / "results" / "110_round3_test" / "recompute" / "c_predicted_radii"
SETS = ["A", "D", "C2", "L", "H", "U"]

#: quantity -> (column of predictions.csv, tolerance variant "own", tolerance variant "frozen")
QUANT = {
    "kappa_exact": ("kappa_exact", 1e-5, 1e-5),
    "rho_S2": ("rho_S2", 1e-5, 1e-5),
    "rho_geo": ("rho_geo", 0.05, 1e-9),
    "E_perp": ("E_perp", 0.05, 1e-9),
    "P": ("P", 0.05, 1e-9),
}


def rel(mine, script):
    if mine is None or script is None:
        return None
    if math.isinf(mine) and math.isinf(script):
        return 0.0
    if script == 0:
        return math.inf if mine != 0 else 0.0
    return (mine - script) / abs(script)


def fnum(s):
    if s is None or s == "":
        return None
    return float(s)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--own", default=str(OUT / "own_values.jsonl"))
    ap.add_argument("--tag", default="first_pass")
    args = ap.parse_args()
    own = [json.loads(line) for line in open(args.own)]
    script = {}
    for s in SETS:
        with open(TEST / s / "predictions.csv", newline="") as f:
            for r in csv.DictReader(f):
                script[(s, r["orbit_id"])] = r
    rows, worst, outside = [], {}, []
    for o in own:
        r = script[(o["set"], o["orbit_id"])]
        row = {"set": o["set"], "pos": o["position_among_in_scope"], "orbit_id": o["orbit_id"],
               "K_script": int(r["K"]), "K_mine": o["common"]["K"],
               "m_script": [int(r["m_1"]), int(r["m_2"])], "m_mine": o["common"]["m_mod_K"],
               "turning_points_script": int(r["E_perp_turning_points"]),
               "turning_points_mine": o["common"]["E_perp_turning_points"],
               "PE_binds_script": int(r["PE_binds"]),
               "q": {}}
        for q, (col, tol_own, tol_frozen) in QUANT.items():
            sv = fnum(r[col])
            row["q"][q] = {"script": sv}
            for var, tol in (("own", tol_own), ("frozen", tol_frozen)):
                mv = o["variants"][var][q]
                d = rel(mv, sv)
                row["q"][q][var] = {"mine": mv, "rel": d, "tol": tol,
                                    "inside": (d is not None and abs(d) <= tol)}
                key = (q, var)
                if d is not None and (key not in worst or abs(d) > abs(worst[key]["rel"])):
                    worst[key] = {"rel": d, "set": o["set"], "orbit_id": o["orbit_id"], "tol": tol}
                if d is None or abs(d) > tol:
                    outside.append({"set": o["set"], "pos": o["position_among_in_scope"], "orbit_id": o["orbit_id"],
                                    "quantity": q, "variant": var, "script": sv, "mine": mv, "rel": d, "tol": tol})
        for var in ("own", "frozen"):
            row[f"cap_binds_{var}"] = o["variants"][var]["cap_binds"]
        rows.append(row)

    worst_per_set = {}
    for row in rows:
        for q in QUANT:
            for var in ("own", "frozen"):
                d = row["q"][q][var]["rel"]
                key = f"{row['set']}|{q}|{var}"
                if d is not None and abs(d) > abs(worst_per_set.get(key, 0.0)):
                    worst_per_set[key] = d

    summary = {
        "own_values_file": str(Path(args.own).name), "n_orbits": len(rows),
        "largest_relative_difference": {f"{q}|{var}": v for (q, var), v in sorted(worst.items())},
        "largest_relative_difference_per_set": worst_per_set,
        "n_values_outside_tolerance": len(outside), "outside_tolerance": outside,
        "K_and_m_equal": all(r["K_script"] == r["K_mine"] and
                             [a % r["K_script"] for a in r["m_script"]] == r["m_mine"] for r in rows),
        "turning_points_equal": all(r["turning_points_script"] == r["turning_points_mine"] for r in rows),
        "cap_binds_equal_own": all(bool(r["PE_binds_script"]) == r["cap_binds_own"] for r in rows),
        "cap_binds_equal_frozen": all(bool(r["PE_binds_script"]) == r["cap_binds_frozen"] for r in rows),
        "rows": rows,
    }
    jpath = OUT / f"comparison_{args.tag}.json"
    mpath = OUT / f"comparison_{args.tag}.md"
    for p in (jpath, mpath):
        if p.exists():
            raise SystemExit(f"{p} exists: refused (nothing is overwritten)")
    with open(jpath, "w") as f:
        json.dump(summary, f, indent=1)

    def g(x):
        return "none" if x is None else f"{x:.12g}"

    def e(x):
        return "none" if x is None else f"{x:+.2e}"

    L = []
    for s in SETS:
        L.append(f"### Set {s}\n")
        for q in QUANT:
            L.append(f"**{q}** (tolerance: own basis {QUANT[q][1]:g}, frozen basis {QUANT[q][2]:g})\n")
            L.append("| # | orbit | script | mine, own basis | rel. diff. | mine, frozen basis | rel. diff. |")
            L.append("|---|---|---|---|---|---|---|")
            for row in rows:
                if row["set"] != s:
                    continue
                c = row["q"][q]
                mark_o = "" if c["own"]["inside"] else " **outside**"
                mark_f = "" if c["frozen"]["inside"] else " **outside**"
                L.append(f"| {row['pos'] + 1} | {row['orbit_id']} | {g(c['script'])} | {g(c['own']['mine'])} | "
                         f"{e(c['own']['rel'])}{mark_o} | {g(c['frozen']['mine'])} | {e(c['frozen']['rel'])}{mark_f} |")
            L.append("")
    with open(mpath, "w") as f:
        f.write("\n".join(L) + "\n")

    print("largest relative difference per quantity and variant:")
    for (q, var), v in sorted(worst.items()):
        print(f"  {q:12s} {var:7s} {v['rel']:+.3e}  (tol {v['tol']:g})  {v['set']} {v['orbit_id']}")
    print("values outside tolerance:", len(outside))
    for o in outside:
        print("  ", o)
    for k in ("K_and_m_equal", "turning_points_equal", "cap_binds_equal_own", "cap_binds_equal_frozen"):
        print(k, summary[k])
    print("written", jpath, mpath)


if __name__ == "__main__":
    main()
