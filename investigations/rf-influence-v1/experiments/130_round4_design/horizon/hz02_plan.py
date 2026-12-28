"""Experiment 130, scout "horizon", step 2: which development orbits and which rungs are followed
to 32,000 periods. No integration. The rule below was written before any run of step 3.

DEVELOPMENT PHASE of round 4. Exploratory. The orbits are measured orbits of round 3, which are
development data since LOGBOOK.md entry 23.

RULE FOR THE ORBITS (uses the radius at 2,000 periods and nothing about any other horizon)
    In each of the six sets: the in-scope orbits whose rho_50 at 2,000 periods lies inside the
    ladder, sorted by that rho_50 (ties by row number); cut into N_PER_SET blocks of equal size
    (numpy.array_split); from each block the orbit at position len(block) // 2. With
    N_PER_SET = 3 this gives 18 orbits: a small, a middle and a large radius of every set.
    If the cost check of step 3 says that 18 orbits do not fit into the budget of 10 CPU hours,
    the sets are cut to 2 orbits (blocks of halves), the costliest sets first, by the estimated
    cost alone and before any long result is read (option --per-set A=3,D=2,...).

RULE FOR THE RUNGS
    The rungs j of the set's ladder with -0.75 <= log10(rung_j / rho_50 at 2,000) <= +0.5; if
    these are more than six, the six nearest to rho_50 in log distance. 32 neighbours per rung,
    the neighbours k = 0 .. 31 of round 3 (same seed, rung index and draw index: same starting
    states).

HORIZONS
    One run of 32,000 periods per neighbour, read at 1,000, 2,000, 4,000, 8,000, 16,000 and
    32,000 periods.

Run:  .env/bin/python -B experiments/130_round4_design/horizon/hz02_plan.py [--per-set A=3,...]
Writes results/130_round4_design/horizon/long_plan.json (orbits by set and row; no orbit id).
"""
from __future__ import annotations

import argparse
import math

import hz_lib as H
from hz_lib import np

N_PER_SET = 3
HORIZONS = [1000, 2000, 4000, 8000, 16000, 32000]
WINDOW = (-0.75, 0.5)
MAX_RUNGS = 6
N_NEIGHBOURS = 32


def choose(rows, n_blocks):
    ins = [r for r in rows if r["group"] == "in_scope" and int(r["rho50_code_v2_final"]) == 0]
    ins.sort(key=lambda r: (float(r["rho50_v2_final"]), r["row"]))
    blocks = np.array_split(np.arange(len(ins)), n_blocks)
    return [ins[int(b[len(b) // 2])] for b in blocks], len(ins)


def rungs_for(ladder, r50):
    js = [j for j, r in enumerate(ladder) if WINDOW[0] - 1e-12 <= math.log10(r / r50) <= WINDOW[1] + 1e-12]
    if len(js) > MAX_RUNGS:
        js = sorted(sorted(js, key=lambda j: abs(math.log10(ladder[j] / r50)))[:MAX_RUNGS])
    return js


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--per-set", default="", help="e.g. A=3,D=2 (default 3 for every set)")
    a = ap.parse_args()
    per = {s: N_PER_SET for s in H.SETS}
    for item in filter(None, a.per_set.split(",")):
        k, v = item.split("=")
        per[k] = int(v)
    plan = {"status": H.BANNER, "rule_orbits": __doc__.split("RULE FOR THE ORBITS")[1].split("RULE FOR THE RUNGS")[0].strip(),
            "rule_rungs": __doc__.split("RULE FOR THE RUNGS")[1].split("HORIZONS")[0].strip(),
            "horizons": HORIZONS, "n_neighbours": N_NEIGHBOURS, "per_set": per, "orbits": []}
    total = 0.0
    for s in H.SETS:
        rows, lad = H.table_rows(s), H.ladder_of(s)
        chosen, n_ins = choose(rows, per[s])
        main_by = H.neighbours_by_orbit(s, "main")
        for r in chosen:
            r50 = float(r["rho50_v2_final"])
            js = rungs_for(lad, r50)
            recs = [x for x in main_by[r["orbit_id"]] if int(x["rho_index"]) in set(js)]
            alive = [x for x in recs if x["horizons"]["2000"].get("alive")]
            ci = float(np.mean([x["cpu_integrate"] for x in alive])) if alive else float("nan")
            # upper estimate: every neighbour alive at 2,000 periods runs to 32,000 (16 times the integration)
            est = sum(16.0 * x["cpu_integrate"] if x["horizons"]["2000"].get("alive") else x["cpu_integrate"] for x in recs)
            total += est
            plan["orbits"].append({
                "orbit": r["label"], "set": s, "row": r["row"], "n_in_scope_inside_ladder": n_ins, "rho50_2000": r50,
                "turns_min_2000": float(r["turns_min"]), "omega_1": float(r["omega_1"]), "omega_2": float(r["omega_2"]),
                "rungs": js, "rung_distances": [lad[j] for j in js],
                "log10_rung_over_rho50": [round(math.log10(lad[j] / r50), 4) for j in js],
                "share_2000": [float(r[f"share_v2_final_r{j:02d}"]) for j in js],
                "n_jobs": len(js) * N_NEIGHBOURS, "n_alive_at_2000": len(alive),
                "cpu_integrate_per_2000_periods_mean": ci, "cpu_upper_estimate_integration_seconds": est})
            print(f"{r['label']}  rho50 {r50:.4g}  turns {float(r['turns_min']):7.1f}  rungs {js}  offsets {plan['orbits'][-1]['log10_rung_over_rho50']}  "
                  f"shares {plan['orbits'][-1]['share_2000']}  alive {len(alive)}/{len(recs)}  cpu/2000p {ci:.2f} s  upper {est / 3600:.2f} h", flush=True)
    plan["n_orbits"] = len(plan["orbits"])
    plan["n_jobs"] = sum(o["n_jobs"] for o in plan["orbits"])
    plan["cpu_upper_estimate_integration_hours"] = total / 3600
    H.write_json(H.OUT / "long_plan.json", plan)
    print(f"{plan['n_orbits']} orbits, {plan['n_jobs']} jobs, upper estimate of the integration part {total / 3600:.2f} CPU hours")


if __name__ == "__main__":
    main()
