"""Experiment 113, step 5: does rho_50 still move with the horizon? The same neighbours of 12
linearly stable development orbits, followed for 8,000 periods instead of 2,000.

DEVELOPMENT PHASE. The 12 orbits: among the 48 linearly stable draws of this experiment, the 6
with the fewest turns of the slow stability angle within 2,000 periods (where a horizon effect is
most expected) and 6 more taken with numpy.random.default_rng([20261231, 8000]) from the rest.
Rungs of an orbit: from two rungs below the last rung with share at least 0.9 to one rung above
the first later rung with share at most 0.1 (share of regular-and-near neighbours at 2,000
periods), inside the 13 rungs of the main ladder. Same rung indices and k, so every neighbour
starts from the same state as in the 2,000-period run. Frozen worker, horizons 2,000, 4,000 and
8,000, label v2.

Run from the campaign folder (resumable; 1.2 CPU hours, about 30 minutes on 3 workers):
    nice -n 5 .env/bin/python -B experiments/113_lagrange_dev/d05_horizon.py --workers 3
Writes results/113_lagrange_dev/dev_horizon_neighbours.jsonl, dev_horizon.json.
"""
from __future__ import annotations

import argparse
import collections
import json
import math
import time

import d_lib as D
from d_lib import L, np

HORIZONS = [2000, 4000, 8000]
N_FEWEST, N_SEEDED = 6, 6


def choose(orbits):
    """orbits: rows of dev_orbit_table.csv (linearly stable draws of this experiment)."""
    st = sorted(orbits, key=lambda o: o["turns_slow_angle"])
    few = [o["id"] for o in st[:N_FEWEST]]
    rest = sorted(o["id"] for o in st[N_FEWEST:])
    rng = np.random.default_rng([D.SEED, 8000])
    return few, sorted(rng.choice(rest, N_SEEDED, replace=False).tolist())


def rungs_of(curve):
    """curve: list of (rho_index, share) on the main ladder, by increasing rho."""
    idx = [j for j, _ in curve]
    sh = [s for _, s in curve]
    last09 = max([i for i, s in enumerate(sh) if s >= 0.9 and all(x >= 0.9 for x in sh[:i + 1])], default=0)
    first01 = next((i for i in range(last09 + 1, len(sh)) if sh[i] <= 0.1), len(sh) - 1)
    lo, hi = max(0, last09 - 2), min(len(sh) - 1, first01 + 1)
    return idx[lo:hi + 1]


def main():
    import pandas as pd
    import label_v2 as V2
    from d03_neighbours import job
    from d04_tables import share_rows
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--workers", type=int, default=3)
    a = ap.parse_args()
    w = D.workers(a.workers)
    print(D.BANNER, flush=True)
    cfg, sha = L.frozen_config()
    run_cfg = dict(cfg["o3"]["run"])
    run_cfg["n_periods"] = HORIZONS[-1]
    run_cfg["horizons"] = HORIZONS
    ot = pd.read_csv(D.OUT / "dev_orbit_table.csv")
    st = ot[(ot.set == "dev113") & (ot.verdict == "stable")].to_dict("records")
    few, seeded = choose(st)
    sc = pd.read_csv(D.OUT / "dev_share_curves.csv")
    prep = D.all_prep()
    mu = json.loads((D.OUT / "dev_mu.json").read_text())
    todo, rung_of = [], {}
    for oid in few + seeded:
        D.guard_not_reserved(oid)
        c = sc[(sc.id == oid) & (sc.horizon == 2000) & (sc.rho_index <= 12)].sort_values("rho")
        rung_of[oid] = rungs_of(list(zip(c.rho_index.astype(int), c.share)))
        for j in rung_of[oid]:
            for k in range(D.N_NEIGHBOURS):
                jb = job(prep[oid]["orb"], mu[oid], j, k, run_cfg)
                jb["id"] = jb["id"].replace("|iso|", "|iso8k|")
                todo.append(jb)
    out = D.OUT / "dev_horizon_neighbours.jsonl"
    L.pl.drop_error_lines(out)
    t0 = time.time()
    print(f"{len(rung_of)} orbits, {len(todo)} jobs, {w} workers", flush=True)
    info = D.jobs.run(L.neighbour_with_linear, todo, out, workers=w, log_every=500)
    ids = {j["id"] for j in todo}
    rows = [r for r in D.read_jsonl(out) if r["id"] in ids]
    short = {(r["orbit"], int(r["rho_index"]), int(r["k"])): r for r in D.read_jsonl(D.OUT / "dev_neighbours.jsonl")}
    by = collections.defaultdict(list)
    for r in rows:
        by[r["orbit"]].append(r)
    orbits, same, n_cmp = [], 0, 0
    trow = {o["id"]: o for o in st}
    for oid in few + seeded:
        rs, m = by[oid], mu[oid]
        o = {"id": oid, "chosen_by": "fewest turns of the slow angle" if oid in few else "seeded draw",
             "turns_slow_angle_per_2000_periods": trow[oid]["turns_slow_angle"], "rungs": [D.RHO_OF_INDEX[j] for j in rung_of[oid]],
             "rho50_1000_main_run": trow[oid]["rho50_1000"], "rho50_2000_main_run": trow[oid]["rho50_2000"]}
        for hz in HORIZONS:
            cur = share_rows(rs, hz, m)
            r50, code = L.rho50_of(cur)
            o[f"rho50_{hz}"], o[f"code_{hz}"] = r50, code
            o[f"share_{hz}"] = [c["share"] for c in cur]
            o[f"n_chaotic_{hz}"] = int(sum(c["chaotic"] for c in cur))
        for r in rs:
            s = short[(r["orbit"], int(r["rho_index"]), int(r["k"]))]
            n_cmp += 1
            same += V2.label(r, 2000, {"mu": m}) == V2.label(s, 2000, {"mu": m})
        for hz in (4000, 8000):
            o[f"log10_rho50_{hz}_over_2000"] = (math.log10(o[f"rho50_{hz}"] / o["rho50_2000"])
                                                 if o[f"code_{hz}"] == 0 and o["code_2000"] == 0 else None)
        o["log10_rho50_2000_over_1000_main_run"] = math.log10(o["rho50_2000_main_run"] / o["rho50_1000_main_run"])
        orbits.append(o)
    cpu = float(sum(r.get("cpu_integrate", 0.0) + r.get("cpu_indicators", 0.0) for r in rows))
    d8 = [o["log10_rho50_8000_over_2000"] for o in orbits if o["log10_rho50_8000_over_2000"] is not None]
    S = {"status": D.BANNER, "horizons": HORIZONS, "n_neighbours": D.N_NEIGHBOURS, "frozen_config_sha256": sha,
         "orbits_fewest_turns": few, "orbits_seeded": seeded, "jobs": len(todo), "results": len(rows),
         "status_counts": dict(collections.Counter(r["status"] for r in rows)),
         "labels_at_2000_equal_to_the_2000_period_runs": [int(same), int(n_cmp)],
         "log10_rho50_8000_over_2000": {"n": len(d8), "median": float(np.median(d8)), "min": float(min(d8)), "max": float(max(d8))},
         "n_orbits_with_smaller_radius_at_8000": int(sum(x < 0 for x in d8)),
         "orbits": orbits, "cpu_seconds": cpu, "job": info, "wall_seconds_this_start": time.time() - t0}
    D.write_json(D.OUT / "dev_horizon.json", S)
    print("labels at 2,000 periods equal to those of the 2,000-period runs: %d of %d" % (same, n_cmp))
    print("%-12s %6s %10s %10s %10s %10s %8s" % ("id", "turns", "rho50@1000", "@2000", "@4000", "@8000", "log10 8000/2000"))
    for o in orbits:
        print("%-12s %6.0f %10.3g %10.3g %10.3g %10.3g %8s" % (
            o["id"], o["turns_slow_angle_per_2000_periods"], o["rho50_1000_main_run"], o["rho50_2000"], o["rho50_4000"], o["rho50_8000"],
            "-" if o["log10_rho50_8000_over_2000"] is None else "%+.3f" % o["log10_rho50_8000_over_2000"]))
    print("CPU hours %.2f; done in %.0f s" % (cpu / 3600, time.time() - t0))
    if info["failed_ids"]:
        raise SystemExit("some jobs failed; start the same command again")


if __name__ == "__main__":
    main()
