"""Experiment 111, step 6: do the pilot radii still move with the horizon? The same neighbours of
the 7 linearly stable pilot orbits, followed for 8,000 periods instead of 2,000.

DEVELOPMENT PHASE. Pilot orbits only (SEEN, excluded from any test). Not a test of any candidate.

Method: the jobs of l04_pilot_neighbours.py (same ladder list, so the same rung indices and the
same random draws: neighbour k of rung j starts from the same state), restricted to the 9 rungs
from 5.62e-4 to 0.0562 where the share curves fall, with n_periods = 8,000 and horizons 2,000,
4,000 and 8,000; frozen worker and label v2 as in step 4. 7 x 9 x 16 = 1,008 runs.

Run from the campaign folder (resumable; about 7 minutes on 4 workers):
    nice -n 5 .env/bin/python experiments/111_lagrange_rehearsal/l06_pilot_horizon.py --workers 4
Writes results/111_lagrange_rehearsal/pilot_horizon_neighbours.jsonl and pilot_horizon.json.
"""
from __future__ import annotations

import argparse
import collections
import math
import time

import l_lib as L
from l_lib import nb, np
from l04_pilot_neighbours import LADDER, N_NEIGHBOURS

RUNGS = list(range(3, 12))          # 5.62e-4 .. 0.0562
HORIZONS = [2000, 4000, 8000]


def main():
    import label_v2 as V2
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    w = L.workers(a.workers)
    print(L.BANNER, flush=True)
    cfg, sha = L.frozen_config()
    run_cfg = dict(cfg["o3"]["run"])
    run_cfg["n_periods"] = HORIZONS[-1]
    run_cfg["horizons"] = HORIZONS
    prep = [p for p in L.read_jsonl(L.OUT / "pilot_prep.jsonl") if p["label_record"]["verdict"] == "stable"]
    todo = []
    for p in prep:
        L.guard_not_test(p["id"])
        for j in nb.make_jobs(p["orb"], LADDER, N_NEIGHBOURS, run_cfg, tag="iso8k"):
            if j["rho_index"] in RUNGS:
                j["mu"] = p["mu"]
                todo.append(j)
    out = L.OUT / "pilot_horizon_neighbours.jsonl"
    L.pl.drop_error_lines(out)
    t0 = time.time()
    print(f"{len(prep)} orbits x {len(RUNGS)} rungs x {N_NEIGHBOURS} neighbours = {len(todo)} jobs, {w} workers", flush=True)
    info = L.jobs.run(L.neighbour_with_linear, todo, out, workers=w, log_every=100)
    rows = [r for r in L.read_jsonl(out) if r["id"] in {j["id"] for j in todo}]
    short = {(r["orbit"], int(r["rho_index"]), int(r["k"])): r for r in L.read_jsonl(L.OUT / "pilot_neighbours.jsonl")}
    by = collections.defaultdict(list)
    for r in rows:
        by[r["orbit"]].append(r)
    orbits, same, n_cmp = [], 0, 0
    for p in prep:
        rs, mu = by[p["id"]], p["mu"]
        o = {"id": p["id"], "turns_slow_angle_per_2000_periods": 2000.0 * min(p["twist"]["omega"])}
        for hz in HORIZONS:
            cur = [c for c in L.share_curve(rs, LADDER, hz, mu) if c["rho_index"] in RUNGS]
            r50, code = L.rho50_of(cur)
            o[f"rho50_{hz}"], o[f"code_{hz}"] = r50, code
            o[f"share_{hz}"] = [c["share"] for c in cur]
        # the 2,000-period label of these runs against the label of the 2,000-period runs of step 4
        for r in rs:
            s = short[(r["orbit"], int(r["rho_index"]), int(r["k"]))]
            n_cmp += 1
            same += V2.label(r, 2000, {"mu": mu}) == V2.label(s, 2000, {"mu": mu})
        o["log10_rho50_8000_over_2000"] = (math.log10(o["rho50_8000"] / o["rho50_2000"])
                                           if o["code_8000"] == 0 and o["code_2000"] == 0 else None)
        orbits.append(o)
    cpu = float(sum(r.get("cpu_integrate", 0.0) + r.get("cpu_indicators", 0.0) for r in rows))
    full = [r["cpu_integrate"] + r["cpu_indicators"] for r in rows if r["status"] == "completed"]
    d = [o["log10_rho50_8000_over_2000"] for o in orbits if o["log10_rho50_8000_over_2000"] is not None]
    S = {"status": L.BANNER, "rungs": [LADDER[j] for j in RUNGS], "horizons": HORIZONS, "n_neighbours": N_NEIGHBOURS,
         "frozen_config_sha256": sha, "jobs": len(todo), "results": len(rows),
         "status_counts": dict(collections.Counter(r["status"] for r in rows)),
         "labels_at_2000_equal_to_the_2000_period_runs": [int(same), int(n_cmp)],
         "orbits": orbits,
         "log10_rho50_8000_over_2000": {"n": len(d), "median": float(np.median(d)), "min": float(min(d)), "max": float(max(d))},
         "n_orbits_with_smaller_radius_at_8000": int(sum(x < 0 for x in d)),
         "cpu_seconds": cpu, "cpu_seconds_per_neighbour_that_reaches_8000_periods_mean": float(np.mean(full)) if full else None,
         "job": info, "wall_seconds_this_start": time.time() - t0}
    L.write_json(L.OUT / "pilot_horizon.json", S)
    print("labels at 2,000 periods equal to those of the 2,000-period runs: %d of %d" % (same, n_cmp))
    print("%-10s %6s %10s %10s %10s %8s" % ("id", "turns", "rho50@2000", "@4000", "@8000", "log10"))
    for o in orbits:
        print("%-10s %6.0f %10.3g %10.3g %10.3g %8s" % (o["id"], o["turns_slow_angle_per_2000_periods"], o["rho50_2000"], o["rho50_4000"],
                                                       o["rho50_8000"], "-" if o["log10_rho50_8000_over_2000"] is None else "%+.2f" % o["log10_rho50_8000_over_2000"]))
    print("CPU hours %.2f; done in %.0f s" % (cpu / 3600, time.time() - t0))
    if info["failed_ids"]:
        raise SystemExit("some jobs failed; start the same command again")


if __name__ == "__main__":
    main()
