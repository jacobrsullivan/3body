"""Candidate (D): liliao_large/roadmap_case1 (development tier). How far must the ladder extend?

DEVELOPMENT-PHASE, EXPLORATORY. Reads the stored outputs of the replication set R3
(results/090_replication/R3 and analysis_amendment3/orbit_table_R3.csv; 48 orbits, 9 rungs x 16
neighbours, 2,000 periods). Nothing under results/090_replication is changed.

New calculation (development-tier orbits that were already measured): the conversion of S2, an
action, into a distance in the norm of the ladder, with the frozen function
`conversion_work` of experiments/080_lockbox/run_regular_test.py (imported read-only, no
bytecode written) and the neighbour draws of R3 (seed, phases and directions as stored in the
R3 configuration). The predicted radius is rho_S2 = sqrt(S2 * T|H| / (2 pi kappa_tot)), as in
experiments/084_opening1_diagnosis/README.md section 3. No neighbour is integrated.

Run from the investigation root (about 1 minute, 6 workers):
    nice -n 5 .env/bin/python experiments/102_round3_sets/s04_D_ladder.py
Writes results/102_round3_sets/D_conversion.jsonl, D_ladder.json, D_orbits.csv.
"""
from __future__ import annotations

import collections
import csv
import json
import math
import sys
import time

import numpy as np

import r3lib as L

sys.path.insert(0, str(L.ROOT / "experiments" / "080_lockbox"))
R3 = L.ROOT / "results" / "090_replication" / "R3"
TABLE = L.ROOT / "results" / "090_replication" / "analysis_amendment3" / "orbit_table_R3.csv"


def main():
    L.require_sealed()
    t0 = time.time()
    import run_regular_test as rrt      # frozen file, read-only import
    from rfi import jobs

    used = json.loads((R3 / "config_used.json").read_text())
    cfg = used["effective_config_080_layout"]
    sset = json.loads((R3 / "set.json").read_text())
    sel = [s["id"] for s in sset["selected"]]
    prep = {r["id"]: r for r in L.read_jsonl(R3 / "prep.jsonl")}
    items = [{"id": i, "orb": prep[i]["orb"], "twist": prep[i]["twist"], "cfg": cfg} for i in sel]
    out = L.OUT / "D_conversion.jsonl"
    info = jobs.run(rrt.conversion_work, items, out, workers=6, chunksize=1, log_every=16)
    conv = {r["id"]: r for r in L.read_jsonl(out)}

    table = {r["id"]: r for r in csv.DictReader(open(TABLE))}
    ladder = [float(x) for x in cfg["o3"]["rho_ladder"]]
    # measured cost per rung
    cpu = np.zeros(len(ladder)); cnt = np.zeros(len(ladder)); alive = np.zeros(len(ladder))
    status = collections.defaultdict(collections.Counter)
    full = []
    for r in L.read_jsonl(R3 / "neighbours.jsonl"):
        j = int(r["rho_index"])
        c = r["cpu_integrate"] + r["cpu_indicators"]
        cpu[j] += c; cnt[j] += 1; alive[j] += r["t_end"] / 2000.0
        status[j][r["status"]] += 1
        if r["status"] == "completed":
            full.append(c)
    rows = []
    for i in sel:
        t, c, p = table[i], conv[i], prep[i]
        s2 = float(t["S2"]); unit = float(p["twist"]["action_unit"])
        rho_s2 = math.sqrt(s2 * unit / (2 * math.pi * c["kappa_tot"])) if c.get("status") == "ok" else None
        rows.append({"id": i, "T_star_scale_free": float(t["T_star_scale_free"]), "S0_margin": float(t["S0"]), "S2": s2,
                     "action_unit_T_absH": unit, "kappa_tot": c.get("kappa_tot"), "rho_S2": rho_s2,
                     "rho50_primary": float(t["rho50_primary@final"]), "code_primary": int(t["code_primary@final"]),
                     "rho50_departure_off": float(t["rho50_departure_off@final"]),
                     "code_departure_off": int(t["code_departure_off@final"]),
                     "share_at_0.03_primary": float(t["share_r7_primary@final"]),
                     "share_at_0.1_primary": float(t["share_r8_primary@final"])})
    with open(L.OUT / "D_orbits.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)
    inside = [r for r in rows if r["code_primary"] == 0]
    above = [r for r in rows if r["code_primary"] == 1]
    ratio = np.array([r["rho50_primary"] / r["rho_S2"] for r in inside])
    rs2 = np.array([r["rho_S2"] for r in rows])
    med = float(np.median(ratio))
    pred_above = np.array([med * r["rho_S2"] for r in above])
    sh = np.array([r["share_at_0.1_primary"] for r in rows])

    def spearman(a, b):
        ra = np.argsort(np.argsort(a)); rb = np.argsort(np.argsort(b))
        return float(np.corrcoef(ra, rb)[0, 1])
    res = {
        "status": "development-phase, exploratory; development-tier orbits already measured in R3",
        "set": "R3 = 48 orbits of liliao_large/roadmap_case1, ladder 1e-5 to 1e-1 (9 rungs), 16 neighbours per rung, "
               "2,000 periods (results/090_replication/R3)",
        "rho50_primary_inside_below_above": [len(inside), sum(r["code_primary"] == -1 for r in rows), len(above)],
        "rho50_departure_off_inside_below_above": [sum(r["code_departure_off"] == 0 for r in rows),
                                                   sum(r["code_departure_off"] == -1 for r in rows),
                                                   sum(r["code_departure_off"] == 1 for r in rows)],
        "share_regular_at_rho_0.03_min": float(min(r["share_at_0.03_primary"] for r in rows)),
        "share_regular_at_rho_0.1": {"quantiles": L.quantiles(sh), "orbits_with_share_1.0": int((sh == 1.0).sum()),
                                     "orbits_with_share_at_least_0.9": int((sh >= 0.9).sum()),
                                     "orbits_with_share_below_0.5": int((sh < 0.5).sum())},
        "rho50_of_the_orbits_inside_the_ladder": L.quantiles([r["rho50_primary"] for r in inside]),
        "conversion": {"job": info, "kappa_tot_quantiles": L.quantiles([r["kappa_tot"] for r in rows]),
                       "action_unit_quantiles": L.quantiles([r["action_unit_T_absH"] for r in rows]),
                       "rho_S2_quantiles_all_48": L.quantiles(rs2),
                       "rho_S2_quantiles_radius_inside": L.quantiles([r["rho_S2"] for r in inside]),
                       "rho_S2_quantiles_radius_above": L.quantiles([r["rho_S2"] for r in above]),
                       "rho50_over_rho_S2_inside": L.quantiles(ratio),
                       "spearman_rho_S2_with_share_at_0.1_all_48": spearman(rs2, sh),
                       "spearman_S2_with_share_at_0.1_all_48": spearman(np.array([r["S2"] for r in rows]), sh),
                       "orbits_with_rho_S2_above_0.1": int((rs2 > 0.1).sum()),
                       "orbits_with_1.26_rho_S2_above_0.1": int((1.26 * rs2 > 0.1).sum()),
                       "of_those_measured_above_the_ladder": int(sum(1.26 * r["rho_S2"] > 0.1 and r["code_primary"] == 1 for r in rows)),
                       "predicted_radius_of_the_33_above_using_the_median_ratio_of_the_15_inside":
                           {"median_ratio": med, "quantiles": L.quantiles(pred_above)}},
        "measured_cost_R3": {"rho_ladder": ladder, "mean_cpu_seconds_per_neighbour_by_rung": (cpu / cnt).tolist(),
                             "mean_fraction_of_2000_periods_integrated_by_rung": (alive / cnt).tolist(),
                             "status_counts_by_rung": {str(ladder[j]): dict(status[j]) for j in sorted(status)},
                             "cpu_seconds_per_neighbour_alive_to_the_end": L.quantiles(full),
                             "cpu_hours_total": float(cpu.sum() / 3600)},
        "seconds": time.time() - t0}
    L.write_json(L.OUT / "D_ladder.json", res)
    print(json.dumps({k: v for k, v in res.items() if k != "measured_cost_R3"}, indent=1))
    print(json.dumps(res["measured_cost_R3"], indent=1))


if __name__ == "__main__":
    main()
