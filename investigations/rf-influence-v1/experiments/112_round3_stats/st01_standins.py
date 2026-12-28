"""Experiment 112, step 1: the DEVELOPMENT stand-in tables, written as files.

DEVELOPMENT PHASE, EXPLORATORY. Writes, for each development set that stands in for a test set,
the orbit table and the share table in the form the frozen analysis script takes
(results/112_round3_stats/standins/<name>_orbits.parquet, <name>_shares.parquet), and a count of
the scope flags per set and margin band (standins/scope_counts.json, scope_counts.md).
Second pass of 26 December 2026: the stand-ins carry the primary PE = min(rho_geo, 1.41 / E_perp)
and the capped readings of experiment 118; the generated development sets L (Lagrange, 55 + 9
orbits) and H (hier114, 53 + 7 orbits) are written too; and two files of numbers that the
analysis script registers are computed here:
  c3_check.json         C3 of each set, recomputed: the median measured rho_50 of all linearly
                        stable development orbits of the family (set U: of the hier114 and
                        Lagrange development orbits together); it must equal the file of the
                        pipeline, results/110_round3_test/sets/C3_radii.json, and the number
                        registered in r3_analyse.py
  strata_expected.json  the median x of P per stratum on the development orbits (bands of X,
                        band of beta, large displacements): the values expected in advance
No test orbit is touched: st_lib.master() asserts that no development orbit is a test candidate,
and nothing of the family hpro114 is read.
"""
from __future__ import annotations

import json
import sys

import numpy as np
import pandas as pd

import st_lib as L


def main():
    out = L.OUT / "standins"
    out.mkdir(parents=True, exist_ok=True)
    print("DEVELOPMENT PHASE, EXPLORATORY: stand-in tables from development orbits; nothing here is a test.")
    summary = {}
    for name in ["A", "D", "C2", "C2p", "L", "H"]:
        o, s = L.stand_in(name)
        o.to_parquet(out / f"{name}_orbits.parquet", index=False)
        s.to_parquet(out / f"{name}_shares.parquet", index=False)
        print(f"{name}: {len(o)} orbits ({int(o.linearly_stable.sum())} linearly stable, {int(o.in_scope.sum())} in scope, "
              f"{int(o.short_horizon_only.sum())} short-horizon only), {len(s)} (orbit, rung) rows")
    L.share_table("R3", "half").to_parquet(out / "D_shares_half_horizon.parquet", index=False)
    L.hier_long().to_parquet(out / "U_shares_8000_periods.parquet", index=False)
    m = L.master()
    R = L.R

    # ---- C3: one radius per set, fixed from development data ------------------------------------
    # The pipeline agent computed C3 (experiments/110_round3_test/r3_dev_checks.py) and wrote it to
    # results/110_round3_test/sets/C3_radii.json; the pipeline puts it into the column C3 of the
    # predictions. Here the same rule is applied again to this experiment's own stand-in tables:
    # the median measured rho_50 of ALL linearly stable development orbits of the family, a radius
    # outside the ladder entering with its coded value. The three numbers must agree.
    def med(g, scope_only=False):
        g = g[g["linearly_stable"].astype(bool)]
        if scope_only:
            g = g[g["in_scope"].astype(bool) & (g["rho50_code"] == 0)]
        return {"orbits": int(len(g)), "median_rho50": float(np.median(g["rho50"]))}
    lo, ho = L.lagrange_dev()[0], L.hier_dev()[0]
    pools = {"A": ("opened family: the 141 linearly stable orbits sampled by opening 1", m[m.set == "opened"]),
             "D": ("roadmap_case1: the 48 orbits of R3", m[m.set == "R3"]),
             "C2": ("roadmap_case2: the 48 orbits of R4 and the 32 of pilot2", m[m.set.isin(["R4", "pilot2"])]),
             "L": ("Lagrange development set: 55 orbits", lo), "H": ("hier114 development set: 53 orbits", ho),
             "U": ("the hier114 and the Lagrange development orbits together (no development orbit of hpro114 exists): 108 orbits", pd.concat([lo, ho], ignore_index=True))}
    pipe = json.loads((L.ROOT / "results" / "110_round3_test" / "sets" / "C3_radii.json").read_text())["radii"]
    c3 = {}
    for k, (text, g) in pools.items():
        e = {"development_orbits": text, **med(g), "in_scope_with_a_radius_inside_the_ladder_for_information": med(g, True),
             "file_of_the_pipeline": float(pipe[k]["C3"]), "registered_in_r3_analyse": R.REGISTERED[k]["c3"]}
        e["all_three_equal"] = bool(abs(e["median_rho50"] - e["file_of_the_pipeline"]) <= 1e-12 * e["median_rho50"] and e["file_of_the_pipeline"] == e["registered_in_r3_analyse"])
        assert e["all_three_equal"] and e["orbits"] == pipe[k]["n_orbits"], (k, e)
        c3[k] = e
    L.dump({"status": "DEVELOPMENT PHASE; computed from development orbits before the freeze",
            "rule": "C3 = median measured rho_50 (label v2, 2,000 periods; a radius outside the ladder at its coded value) of all linearly stable development orbits of the family",
            "source_of_the_registered_numbers": "results/110_round3_test/sets/C3_radii.json (written by the pipeline agent); recomputed here from the stand-in tables of experiment 112",
            "sets": c3}, L.OUT / "c3_check.json")
    print("C3 (recomputed here, file of the pipeline, registered in r3_analyse):", {k: (e["median_rho50"], e["file_of_the_pipeline"], e["registered_in_r3_analyse"]) for k, e in c3.items()})

    # ---- strata: the values expected in advance --------------------------------------------------
    def by(g, col):
        g = g[g["in_scope"].astype(bool) & (g["rho50_code"] == 0)].copy()
        g["x"] = np.log10(g["rho50"] / g["PE"])
        return {str(k): {"median_x": float(v["x"].median()), "development_orbits": int(len(v))} for k, v in g.groupby(col) if str(k) != ""}
    hu = L.hier_dev(L.X_EDGES_U)[0]
    for t in (ho, hu, lo):
        t["large_displacement"] = t["large_displacement"].map({1.0: "yes", 0.0: "no"}).fillna("")
    se = {"H": {"X_band": by(ho, "X_band"), "large_displacement": by(ho, "large_displacement")},
          "L": {"beta_band": by(lo, "beta_band"), "large_displacement": by(lo, "large_displacement")},
          "U": {"note": "hier114 development orbits with X in the bands of set U, a stand-in: what is expected IF the prograde family behaves like the retrograde one at the same X. Nothing of hpro114 entered.",
                "X_band": by(hu, "X_band"), "large_displacement": by(hu, "large_displacement")}}
    for k in ("H", "L", "U"):
        for col, spec in R.REGISTERED[k]["strata"].items():
            for lev, ex in spec["expected"].items():
                got = se[k][col][lev]
                assert abs(round(got["median_x"], 2) - ex["median_x"]) < 1e-9 and got["development_orbits"] == ex["development_orbits"], (k, col, lev, got, ex)
    L.dump({"status": "DEVELOPMENT PHASE; computed from development orbits before the freeze", "x": "log10(measured rho_50 / PE)", "sets": se}, L.OUT / "strata_expected.json")
    print("strata expected:", se)
    md = ["# Experiment 112: scope flags of the development orbits (DEVELOPMENT PHASE, EXPLORATORY)", "",
          "Written by `experiments/112_round3_stats/st01_standins.py` from `results/104_dev_master/dev_orbits.parquet`. Every row is a linearly stable orbit with twist status ok.",
          "In scope: off every line of order at most 4, both stability angles at least 0.003 from 0 and 1/2, and at least 20 turns of the slower angle in the horizon. Short horizon only: only the last condition fails.", "",
          "| set | orbits | on a line | angle margin fails | fewer than 20 turns | in scope | short horizon only | other out of scope |", "|---|---|---|---|---|---|---|---|"]
    for s, g in m.groupby("set"):
        e = {"orbits": int(len(g)), "on_a_line": int((~g.scope_off_line).sum()), "angle_margin_fails": int((~g.scope_angle_margin).sum()),
             "fewer_than_20_turns": int((~g.scope_turns20).sum()), "in_scope": int(g.in_scope.sum()), "short_horizon_only": int(g.short_horizon_only.sum())}
        e["other_out_of_scope"] = e["orbits"] - e["in_scope"] - e["short_horizon_only"]
        e["in_scope_by_band"] = {b: [int(h.in_scope.sum()), int(len(h))] for b, h in g.groupby("stratum")}
        summary[s] = e
        md.append(f"| {s} | {e['orbits']} | {e['on_a_line']} | {e['angle_margin_fails']} | {e['fewer_than_20_turns']} | {e['in_scope']} | {e['short_horizon_only']} | {e['other_out_of_scope']} |")
    md += ["", "In scope by margin band (in scope / orbits):", "", "| set | st1 | st2 | st3 | st4 |", "|---|---|---|---|---|"]
    for s, e in summary.items():
        md.append(f"| {s} | " + " | ".join(f"{e['in_scope_by_band'].get(b, [0, 0])[0]} / {e['in_scope_by_band'].get(b, [0, 0])[1]}" for b in ["st1", "st2", "st3", "st4"]) + " |")
    # orbit-level classes by rung: in-scope orbits with at least half of the neighbours regular / fewer
    md += ["", "In-scope orbits with at least half of their neighbours regular / with fewer, by rung (label v2; the choice of the reference distance of the orbit-level outcome rests on this table):", "",
           "| set | rung: yes / no |", "|---|---|"]
    classes = {}
    tabs = [(L.STAND_IN[k], L.stand_in(k, with_unstable=False)) for k in ["A", "D", "C2", "C2p"]]
    tabs += [("Lagrange development set", L.stand_in("L", with_unstable=False)), ("hier114 development set", L.stand_in("H", with_unstable=False))]
    for label, (o, s) in tabs:
        o2, s2 = R.normalise_tables(o, s)
        rungs, share, _ = R.share_matrix(o2["orbit"].tolist(), s2)
        E = R.Engine(rungs, share)
        sc = o2["in_scope"].to_numpy()
        e = {f"{r:g}": [int((E.z[:, j] & E.meas[:, j] & sc).sum()), int((~E.z[:, j] & E.meas[:, j] & sc).sum())] for j, r in enumerate(E.rungs)}
        classes[label] = e
        md.append(f"| {label} | " + "; ".join(f"{k}: {v[0]} / {v[1]}" for k, v in e.items() if v[0] and v[1]) + " |")
    summary["in_scope_classes_by_rung"] = classes
    L.dump(summary, out / "scope_counts.json")
    (out / "scope_counts.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    return 0


if __name__ == "__main__":
    sys.exit(main())
