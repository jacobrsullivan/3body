"""Experiment 114, step 6: do the pilot radii still move with the horizon? The same neighbours of
the 5 linearly stable pilot orbits, followed for 8,000 periods instead of 2,000.

DEVELOPMENT PHASE, BLIND. Pilot orbits only (SEEN, excluded from any test). Measured quantities
only; no prediction of a radius exists for these orbits.

Method: the jobs of one stage of u04_pilot_neighbours.py (hier114: stage "eighth", 11 rungs from
0.0316 to 0.562; hpro114: stage "fine"; same ladder list, so the same rung indices and the same
random draws: neighbour k of rung j starts from the same state), with n_periods = 8,000 and
horizons 2,000, 4,000 and 8,000; frozen worker and label v2 as in step 4 (u_lib.neighbour_blind).
hier114: 5 x 11 x 16 = 880 runs.

Run from the campaign folder (resumable; run time in README.md section 10):
    nice -n 5 .env/bin/python -B experiments/114_unseen_family/u06_pilot_horizon.py --workers 2
Writes results/114_unseen_family/pilot_horizon_neighbours.jsonl and pilot_horizon.json.
"""
from __future__ import annotations

import argparse
import collections
import math
import time

import u_lib as U
from u_lib import nb, np
from u04_pilot_neighbours import LADDERS, N_NEIGHBOURS

#: per family: the stage whose neighbours are followed for longer (its ladder brackets the falls)
STAGE = {"hier114": "eighth", "hpro114": "fine"}[U.uf.SOURCE]
EIGHTH = LADDERS.get(STAGE)

HORIZONS = [2000, 4000, 8000]


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--workers", type=int, default=2)
    a = ap.parse_args()
    w = U.workers(a.workers)
    print(U.BANNER, flush=True)
    if EIGHTH is None:
        raise SystemExit(f"stage {STAGE} is not defined for this family")
    cfg, sha = U.frozen_config()
    run_cfg = dict(cfg["o3"]["run"])
    run_cfg["n_periods"] = HORIZONS[-1]
    run_cfg["horizons"] = HORIZONS
    prep = [p for p in U.read_jsonl(U.OUT / "pilot_prep.jsonl") if p["label_record"]["verdict"] == "stable"]
    todo = []
    for p in prep:
        U.guard_not_test(p["id"])
        if not p["id"].startswith(U.uf.PREFIX + "-P"):
            raise SystemExit("only pilot orbits are run here")
        for j in nb.make_jobs(p["orb"], EIGHTH, N_NEIGHBOURS, run_cfg, tag=STAGE + "8k"):
            j["mu"] = p["mu"]
            todo.append(j)
    out = U.OUT / "pilot_horizon_neighbours.jsonl"
    U.pl.drop_error_lines(out)
    t0 = time.time()
    print(f"{len(prep)} orbits x {len(EIGHTH)} rungs x {N_NEIGHBOURS} neighbours = {len(todo)} jobs, {w} workers", flush=True)
    info = U.jobs.run(U.neighbour_blind, todo, out, workers=w, log_every=100)
    ids = {j["id"] for j in todo}
    rows = [r for r in U.read_jsonl(out) if r["id"] in ids]
    short = {(r["orbit"], int(r["rho_index"]), int(r["k"])): r for r in U.read_jsonl(U.OUT / "pilot_neighbours.jsonl")
             if r["id"].split("|")[1] == STAGE}
    by = collections.defaultdict(list)
    for r in rows:
        by[r["orbit"]].append(r)
    orbits, same, n_cmp = [], 0, 0
    for p in prep:
        rs = by[p["id"]]
        om = p["scope"]["angles"]
        o = {"id": p["id"], "X": p["pilot"]["X"], "turns_of_slow_angle_in_2000_periods": 2000.0 * min(om),
             "beats_of_the_two_angles_in_2000_periods": 2000.0 * abs(om[1] - om[0])}
        for hz in HORIZONS:
            cur = U.share_curve(rs, EIGHTH, hz)
            r50, code = U.rho50_of(cur)
            o[f"rho50_{hz}"], o[f"code_{hz}"] = r50, code
            o[f"share_{hz}"] = [c["share"] for c in cur]
        for r in rs:
            s = short[(r["orbit"], int(r["rho_index"]), int(r["k"]))]
            n_cmp += 1
            same += r["label_v2"]["2000"] == s["label_v2"]["2000"]
        for hz in (4000, 8000):
            o[f"log10_rho50_{hz}_over_2000"] = (math.log10(o[f"rho50_{hz}"] / o["rho50_2000"])
                                                if o[f"code_{hz}"] == 0 and o["code_2000"] == 0 else None)
        o["neighbours_regular_near_at_2000_lost_by_8000"] = int(sum(
            r["label_v2"]["2000"] == "regular_near" and r["label_v2"]["8000"] != "regular_near" for r in rs))
        o["neighbours_regular_near_at_2000"] = int(sum(r["label_v2"]["2000"] == "regular_near" for r in rs))
        orbits.append(o)
    d8 = [o["log10_rho50_8000_over_2000"] for o in orbits if o["log10_rho50_8000_over_2000"] is not None]
    cpu = sum(r.get("cpu_integrate", 0.0) + r.get("cpu_indicators", 0.0) for r in rows)
    res = {"status": U.BANNER, "stage": STAGE, "ladder": EIGHTH, "horizons": HORIZONS, "n_neighbours": N_NEIGHBOURS, "jobs": len(todo),
           "results": len(rows), "frozen_config_sha256": sha,
           "status_counts": dict(collections.Counter(r.get("status") for r in rows)),
           "labels_at_2000_equal_to_the_2000_period_runs": [int(same), int(n_cmp)],
           "log10_rho50_8000_over_2000": {"values": d8, "median": float(np.median(d8)) if d8 else None,
                                          "most_negative": float(min(d8)) if d8 else None},
           "orbits": orbits, "cpu_hours": cpu / 3600, "cpu_hours_label_linear_part": sum(r.get("cpu_linear", 0.0) for r in rows) / 3600,
           "wall_seconds_this_start": time.time() - t0, "ran_this_start": info["ran"], "workers": w}
    U.write_json(U.OUT / "pilot_horizon.json", res)
    print("labels at 2,000 periods equal to the 2,000-period runs: %d of %d" % (same, n_cmp))
    for o in orbits:
        print("%-11s rho_50 at 2,000 / 4,000 / 8,000 periods: %.4g / %.4g / %.4g   log10(8000/2000) %s   lost between 2,000 and 8,000: %d of %d" % (
            o["id"], o["rho50_2000"], o["rho50_4000"], o["rho50_8000"],
            "-" if o["log10_rho50_8000_over_2000"] is None else "%+.3f" % o["log10_rho50_8000_over_2000"],
            o["neighbours_regular_near_at_2000_lost_by_8000"], o["neighbours_regular_near_at_2000"]))
    print("CPU hours %.2f, wall %.0f s" % (cpu / 3600, time.time() - t0))
    if info["failed_ids"]:
        raise SystemExit("some jobs failed; start the same command again")


if __name__ == "__main__":
    main()
