"""Candidate (D), pilot: the 33 orbits of R3 whose radius lay above the ladder, measured at four
further distances (0.178, 0.3, 0.56 and 1.0 in the norm of the ladder).

DEVELOPMENT-PHASE, EXPLORATORY. Development-tier orbits (liliao_large/roadmap_case1) that the
replication set R3 already measured at 1e-5 to 1e-1. Purpose: to say how far the ladder must
extend upward and what a neighbour costs there. Not a test of any score.

Method: the reference states, scales and run settings of R3 (results/090_replication/R3/prep.jsonl
and config_used.json, key effective_config_080_layout) unchanged; 16 neighbours per new rung,
2,000 periods, horizons 1,000 and 2,000; frozen worker run_regular_test.neighbour_work (imported
read-only). The new rungs have ladder indices 9 to 12, so their random draws do not repeat the
draws of the stored rungs 0 to 8. Labels by rfi.neighbourhood.classify through
lockbox_lib.summarise_orbit, primary label (departure bound 10) and the label with the bound off.

Run from the investigation root (2,112 runs; about 10 minutes on 6 workers):
    nice -n 5 .env/bin/python experiments/102_round3_sets/s05_D_pilot.py
Writes results/102_round3_sets/D_pilot_neighbours.jsonl, D_pilot.json, D_pilot_orbits.csv.
"""
from __future__ import annotations

import collections
import csv
import json
import sys
import time

import numpy as np

import r3lib as L

sys.path.insert(0, str(L.ROOT / "experiments" / "080_lockbox"))
R3 = L.ROOT / "results" / "090_replication" / "R3"
NEW = [0.178, 0.3, 0.56, 1.0]
WORKERS = 6


def main():
    L.require_sealed()
    t0 = time.time()
    import lockbox_lib as pl            # frozen, read-only import
    import run_regular_test as rrt      # frozen, read-only import
    from rfi import jobs, neighbourhood as nb

    cfg = json.loads((R3 / "config_used.json").read_text())["effective_config_080_layout"]
    old = [float(x) for x in cfg["o3"]["rho_ladder"]]
    ladder = old + NEW
    n_nb = int(cfg["o3"]["n_neighbours"])
    prep = {r["id"]: r for r in L.read_jsonl(R3 / "prep.jsonl")}
    table = {r["id"]: r for r in csv.DictReader(open(L.OUT / "D_orbits.csv"))}
    above = [i for i, r in table.items() if int(r["code_primary"]) == 1]
    todo = []
    for i in above:
        jobs_all = nb.make_jobs(prep[i]["orb"], ladder, n_nb, dict(cfg["o3"]["run"]), tag="isoD")
        todo += [j for j in jobs_all if j["rho_index"] >= len(old)]
    out = L.OUT / "D_pilot_neighbours.jsonl"
    info = jobs.run(rrt.neighbour_work, todo, out, workers=WORKERS, chunksize=2, log_every=200)
    new = L.read_jsonl(out)
    stored = [r for r in L.read_jsonl(R3 / "neighbours.jsonl") if r["orbit"] in set(above)]
    by = collections.defaultdict(list)
    for r in stored + new:
        by[r["orbit"]].append(r)
    cfg2 = json.loads(json.dumps(cfg))
    cfg2["o3"]["rho_ladder"] = ladder
    rows, shares_p, shares_o = [], [], []
    for i in above:
        s = {}
        for lab in ("primary", "departure_off"):
            summ = pl.summarise_orbit(by[i], 2000, pl.label_thresholds(cfg2, lab), cfg2)
            s[lab] = (summ, pl.rho50_coded(summ, {"analysis": {"censor_factor": 3.0}}))
        shares_p.append(s["primary"][0]["share"]); shares_o.append(s["departure_off"][0]["share"])
        rows.append({"id": i, "rho_S2": float(table[i]["rho_S2"]),
                     "rho50_primary": s["primary"][1][0], "code_primary": s["primary"][1][1],
                     "rho50_departure_off": s["departure_off"][1][0], "code_departure_off": s["departure_off"][1][1],
                     **{f"share_primary_{ladder[j]:g}": s["primary"][0]["share"][j] for j in range(7, len(ladder))},
                     **{f"share_departure_off_{ladder[j]:g}": s["departure_off"][0]["share"][j] for j in range(7, len(ladder))}})
    with open(L.OUT / "D_pilot_orbits.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
    cpu = collections.defaultdict(list); alive = collections.defaultdict(list); status = collections.defaultdict(collections.Counter)
    for r in new:
        j = int(r["rho_index"])
        cpu[j].append(r.get("cpu_integrate", 0.0) + r.get("cpu_indicators", 0.0))
        alive[j].append(r.get("t_end", 0.0) / 2000.0)
        status[j][r.get("status")] += 1
    sp, so = np.array(shares_p), np.array(shares_o)
    r50 = np.array([r["rho50_primary"] for r in rows]); code = np.array([r["code_primary"] for r in rows])
    r50o = np.array([r["rho50_departure_off"] for r in rows]); codeo = np.array([r["code_departure_off"] for r in rows])
    rs2 = np.array([r["rho_S2"] for r in rows])
    res = {"status": "development-phase, exploratory pilot on development-tier orbits already measured in R3",
           "orbits": len(above), "new_rungs": NEW, "neighbours_per_rung": n_nb, "job": info,
           "mean_share_regular_by_rung_primary": {f"{ladder[j]:g}": float(sp[:, j].mean()) for j in range(7, len(ladder))},
           "mean_share_regular_by_rung_departure_off": {f"{ladder[j]:g}": float(so[:, j].mean()) for j in range(7, len(ladder))},
           "max_share_regular_by_rung_primary": {f"{ladder[j]:g}": float(sp[:, j].max()) for j in range(7, len(ladder))},
           "orbits_with_share_at_least_half_by_rung_primary": {f"{ladder[j]:g}": int((sp[:, j] >= 0.5).sum()) for j in range(7, len(ladder))},
           "orbits_with_share_at_least_half_by_rung_departure_off": {f"{ladder[j]:g}": int((so[:, j] >= 0.5).sum()) for j in range(7, len(ladder))},
           "rho50_primary_inside_below_above_extended_ladder": [int((code == 0).sum()), int((code == -1).sum()), int((code == 1).sum())],
           "rho50_departure_off_inside_below_above_extended_ladder": [int((codeo == 0).sum()), int((codeo == -1).sum()), int((codeo == 1).sum())],
           "rho50_primary_quantiles_of_those_inside": L.quantiles(r50[code == 0]),
           "rho50_departure_off_quantiles_of_those_inside": L.quantiles(r50o[codeo == 0]),
           "rho50_primary_over_rho_S2_of_those_inside": L.quantiles(r50[code == 0] / rs2[code == 0]),
           "cost_new_rungs": {f"{ladder[j]:g}": {"mean_cpu_seconds_per_neighbour": float(np.mean(cpu[j])),
                                                  "mean_fraction_of_2000_periods_integrated": float(np.mean(alive[j])),
                                                  "status_counts": dict(status[j])} for j in sorted(cpu)},
           "cpu_hours_new_runs": float(sum(sum(v) for v in cpu.values()) / 3600),
           "seconds": time.time() - t0}
    L.write_json(L.OUT / "D_pilot.json", res)
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
