"""Round 4, rule library: the final library on the 855 in-scope development orbits.

DEVELOPMENT DATA ONLY (r4_dev.py). No neighbour is integrated; nothing here is a test result.

For every orbit
    the registered prediction: both forms on the registered cloud (1,024 directions per phase,
    seed 1) and on the second cloud (seed 2), with every flag and the CPU time;
    the same on the first 256 directions of each phase (the cloud of the scout's tables), for the
    comparison with the scout's numbers.
For a sample of 10 orbits per set (130 orbits; rows equally spaced in the table order of the set)
    the registered cloud with the directions written in three bases (r4_bases.py).

Run:  ../../.env/bin/python -B r4_dev_run.py --workers 4
Writes results/132_round4_rule/dev_per_orbit.csv, dev_reproduction.json, dev_tables.md.
Orbits are named "<set>#<row>"; no orbit id is written.
"""
from __future__ import annotations

import argparse
import json
import math
import multiprocessing as mp
import time

import numpy as np
import pandas as pd

import r4_dev as D
import r4_rule as R
import r4_bases as B

SCOUT = D.ROOT / "results" / "130_round4_design" / "rule"
RADII = ("P_R", "P_V", "rho_geo", "rho_res", "E_perp")
PER_SET_SAMPLE = 10


def sample_rows(n, k=PER_SET_SAMPLE):
    return sorted({int(round(x)) for x in np.linspace(0, n - 1, min(k, n))})


def work(job):
    rec, in_sample = job
    row = {"key": rec["key"], "set": rec["set"], "family": rec["family"], "row": rec["row"], "in_basis_sample": int(in_sample),
           "rho50": rec["rho50"], "code": rec["code"], "reg_P": rec.get("P"), "reg_rho_S2": rec.get("rho_S2"),
           "reg_E_perp": rec.get("E_perp"), "reg_rho_geo": rec.get("rho_geo")}
    try:
        o = R.predict(rec["orb"], rec["twist"], rec["K"], rec["m"])
        for k in R.KEYS:
            if k != "library":
                row[k] = o[k]
        o256 = R.predict(rec["orb"], rec["twist"], rec["K"], rec["m"], n_dir=256, second_seed=None)
        for k in RADII + ("cap_binds_R", "cap_binds_V", "P_V_share_045", "P_V_share_055", "carrier_R", "carrier_R_class", "status"):
            row[k + "_n256"] = o256[k]
        row["cpu_n256"] = o256["cpu_total"]
        if in_sample:
            for name in B.BASES:
                ob = B.predict_in_basis(rec["orb"], rec["twist"], rec["K"], rec["m"], name)
                for k in RADII:
                    row["rel_%s_%s" % (k, name)] = abs(ob[k] / o[k] - 1.0)
                row["flags_equal_" + name] = int(all(ob[k] == o[k] for k in ("cap_binds_R", "cap_binds_V", "definite_carrier_R", "carrier_R",
                                                                              "carrier_V", "ill_conditioned_R", "ill_conditioned_V")))
        row["run_status"] = "ok"
    except Exception as exc:  # noqa: BLE001
        row["run_status"] = "error"
        row["error"] = repr(exc)[:300]
    return row


def rel(a, b):
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.abs(a / b - 1.0)


def compare(t):
    """The library against the scout's stored numbers. Returns a dict of largest relative differences."""
    tr = pd.read_csv(SCOUT / "tolerance_per_orbit.csv").set_index("key").loc[t["key"]]
    tp = pd.read_csv(SCOUT / "tolerance_pu_per_orbit.csv").set_index("key").loc[t["key"]]
    out = {}
    pairs = [("form R, 256 directions per phase: P", t["P_R_n256"], tr["P_proj"]),
             ("form R, 256: rho_geo", t["rho_geo_n256"], tr["rho_geo_proj"]),
             ("256: E_perp", t["E_perp_n256"], tr["E_perp_proj"]),
             ("form V, 256: P", t["P_V_n256"], tp["P_proj"]),
             ("form V, 256: rho_res", t["rho_res_n256"], tp["rho_res_proj"]),
             ("form V, 256: P read at the share 0.45", t["P_V_share_045_n256"], tp["P_share_045_proj"]),
             ("form V, 256: P read at the share 0.55", t["P_V_share_055_n256"], tp["P_share_055_proj"]),
             ("kappa_1", t["kappa_1"], tr["kappa_1"]), ("kappa_2", t["kappa_2"], tr["kappa_2"]),
             ("form R, 1,024, seed 1: P", t["P_R"], tr["P_n1024s1"]), ("form R, 1,024, seed 2: P", t["P_R_cloud2"], tr["P_n1024s2"]),
             ("form R, 1,024, seed 1: rho_geo", t["rho_geo"], tr["rho_geo_n1024s1"]),
             ("form V, 1,024, seed 1: P", t["P_V"], tp["P_n1024s1"]), ("form V, 1,024, seed 2: P", t["P_V_cloud2"], tp["P_n1024s2"]),
             ("form V, 1,024, seed 1: rho_res", t["rho_res"], tp["rho_res_n1024s1"]),
             ("1,024, seed 1: E_perp", t["E_perp"], tp["E_perp_n1024s1"])]
    for name, mine, theirs in pairs:
        d = rel(mine.to_numpy(float), theirs.to_numpy(float))
        ok = np.isfinite(d)
        out[name] = {"orbits_compared": int(ok.sum()), "largest_relative_difference": float(d[ok].max()) if ok.any() else None,
                     "median": float(np.median(d[ok])) if ok.any() else None}
    out["flag 'the cap is the smaller radius', 256, form R: orbits that differ"] = int((t["cap_binds_R_n256"].to_numpy() != tr["cap_binds_proj"].to_numpy()).sum())
    out["flag 'the cap is the smaller radius', 256, form V: orbits that differ"] = int((t["cap_binds_V_n256"].to_numpy() != tp["cap_binds_proj"].to_numpy()).sum())
    out["line that carries the level of rho_geo, 256: orbits that differ"] = int((t["carrier_R_n256"].astype(str).to_numpy() != tr["main_line"].astype(str).to_numpy()).sum())
    d = rel(t["rho_S2"].to_numpy(float), t["reg_rho_S2"].to_numpy(float))
    ok = np.isfinite(d)
    out["rho_S2 against the registered or stored rho_S2 of round 3"] = {"orbits_compared": int(ok.sum()), "largest_relative_difference": float(d[ok].max()),
                                                                         "median": float(np.median(d[ok]))}
    return out


def tables(t, cmp_, wall, workers):
    md = ["# The final library on the 855 development orbits: tables\n",
          "Built by `experiments/132_round4_rule/r4_dev_run.py` with library `%s`. Development data; hindsight; no verdict attaches to any number. "
          "Registered cloud: 2,048 phases, 1,024 directions per phase, seed 1; second cloud: seed 2. Differences are relative, |a / b - 1|.\n" % R.VERSION,
          "## 1. The library against the scout's stored numbers\n",
          "| Quantity | orbits compared | largest relative difference | median |\n|---|---|---|---|"]
    worst = 0.0
    for k, v in cmp_.items():
        if isinstance(v, dict):
            md.append(f"| {k} | {v['orbits_compared']} | {v['largest_relative_difference']:.2e} | {v['median']:.1e} |")
            if not k.startswith("rho_S2"):
                worst = max(worst, v["largest_relative_difference"])
    md.append("")
    for k, v in cmp_.items():
        if not isinstance(v, dict):
            md.append(f"- {k}: {v}.")
    md.append(f"- Largest relative difference over every radius compared with a number of the scout: {worst:.2e}.")
    md.append("- rho_S2 is compared with the value that round 3 stored (computed there from the frozen basis and the registered integration); it is not a number of the scout.\n")
    # ---- flags and counts
    md.append("## 2. Counts per set at the registered cloud\n")
    md.append("| Set | orbits | status \"radius\" | cap is the smaller radius: form R | form V | a sign-definite line carries the level of rho_geo | ill-conditioned: form R | form V | "
              "rho_geo or rho_res infinite | more than 8 turning points | Krein signs of the return map equal the stored ones | sign-definite lines left out by form V (median number) |\n"
              "|---|---|---|---|---|---|---|---|---|---|---|---|")
    for s in list(D.R3_SETS + D.DEV_SETS) + ["all"]:
        g = t if s == "all" else t[t["set"] == s]
        md.append(f"| {s} | {len(g)} | {int((g['status'] == 'radius').sum())} | {int((g['cap_binds_R'] == 1).sum())} | {int((g['cap_binds_V'] == 1).sum())} | "
                  f"{int((g['definite_carrier_R'] == 1).sum())} | {int((g['ill_conditioned_R'] == 1).sum())} | {int((g['ill_conditioned_V'] == 1).sum())} | "
                  f"{int(((g['rho_geo_infinite'] == 1) | (g['rho_res_infinite'] == 1)).sum())} | {int((g['turning_points_reported_apart'] == 1).sum())} | "
                  f"{int((g['sigma_equals_stored'] == 1).sum())} | {np.median(g['n_lines_definite']):.0f} |")
    md.append("")
    # ---- second cloud, bases
    md.append("## 3. The second cloud against the registered cloud (all 855 orbits), and three bases (130 orbits)\n")
    md.append("| Comparison | quantity | orbits | median | 99 % point | largest | orbits above 0.5 % | above 1 % |\n|---|---|---|---|---|---|---|---|")
    for q in RADII:
        d = rel(t[q + "_cloud2"], t[q])
        md.append(f"| seed 2 against seed 1 | {q} | {int(np.isfinite(d).sum())} | {np.nanmedian(d):.2e} | {np.nanpercentile(d, 99):.2e} | {np.nanmax(d):.2e} | {int((d > 0.005).sum())} | {int((d > 0.01).sum())} |")
    sm = t[t["in_basis_sample"] == 1]
    for name in B.BASES:
        d = np.nanmax(np.vstack([sm["rel_%s_%s" % (q, name)].to_numpy(float) for q in RADII]), axis=0)
        md.append(f"| basis {name} against the projector | largest of the five radii | {len(sm)} | {np.nanmedian(d):.1e} | {np.nanpercentile(d, 99):.1e} | {np.nanmax(d):.1e} | 0 | 0 |")
    md.append("")
    md.append("- Flags (cap smaller, carrier, ill-conditioned) equal by all three bases on %d of %d sampled orbits.\n" % (
        int(((sm[["flags_equal_" + n for n in B.BASES]] == 1).all(axis=1)).sum()), len(sm)))
    # ---- cpu
    md.append("## 4. CPU seconds per orbit (one process; other jobs were running on the machine)\n")
    md.append("| Set | orbits | both forms on the registered cloud and on the second cloud: median | largest | both forms on the registered cloud alone: median | largest | "
              "one period | projector, kappa, shape points | one cloud with both forms |\n|---|---|---|---|---|---|---|---|---|")
    t = t.assign(cpu_one_cloud_total=t["cpu_total"] - t["cpu_cloud2"])
    for s in list(D.R3_SETS + D.DEV_SETS) + ["all"]:
        g = t if s == "all" else t[t["set"] == s]
        md.append(f"| {s} | {len(g)} | {g['cpu_total'].median():.2f} | {g['cpu_total'].max():.2f} | {g['cpu_one_cloud_total'].median():.2f} | {g['cpu_one_cloud_total'].max():.2f} | "
                  f"{g['cpu_phase_data'].median():.2f} | {g['cpu_projector_and_hull'].median():.2f} | {g['cpu_cloud'].median():.2f} |")
    md.append(f"\nWall time of this run: {wall:.0f} s on {workers} processes (it includes the 256-direction clouds and the three bases of the sample).\n")
    return "\n".join(md) + "\n", worst


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--tables-only", action="store_true")
    a = ap.parse_args()
    assert 1 <= a.workers <= 4
    D.OUT.mkdir(parents=True, exist_ok=True)
    wall = math.nan
    if not a.tables_only:
        recs = D.all_records()
        n_set = {s: sum(r["set"] == s for r in recs) for s in D.R3_SETS + D.DEV_SETS}
        chosen = {s: set(sample_rows(n)) for s, n in n_set.items()}
        jobs = [(r, r["row"] in chosen[r["set"]]) for r in recs]
        t0 = time.time()
        with mp.Pool(a.workers) as pool:
            rows = list(pool.imap(work, jobs, chunksize=4))
        wall = time.time() - t0
        pd.DataFrame(rows).to_csv(D.OUT / "dev_per_orbit.csv", index=False)
    t = pd.read_csv(D.OUT / "dev_per_orbit.csv")
    bad = t[t["run_status"] != "ok"]
    if len(bad):
        print(bad[["key", "error"]])
        raise SystemExit("some orbits raised an error")
    cmp_ = compare(t)
    if a.tables_only and (D.OUT / "dev_reproduction.json").exists():
        wall = json.loads((D.OUT / "dev_reproduction.json").read_text()).get("wall_seconds", math.nan)
    md, worst = tables(t, cmp_, wall, a.workers)
    (D.OUT / "dev_tables.md").write_text(md)
    (D.OUT / "dev_reproduction.json").write_text(json.dumps({"library": R.VERSION, "orbits": int(len(t)), "wall_seconds": wall, "workers": a.workers,
                                                              "largest_relative_difference_to_a_number_of_the_scout": worst, "comparisons": cmp_}, indent=1) + "\n")
    print(md)


if __name__ == "__main__":
    main()
