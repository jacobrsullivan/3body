"""Round 4 design, scout "rule", step 1: one period of every development orbit, kept in a cache.

DESIGN PHASE of round 4; development orbits only (r4_data.py). For each in-scope orbit the output
of rule4.phase_data (states at the 2,048 phases, the two modes carried along the orbit, phase
weights) is written to a cache folder OUTSIDE the campaign folder (about 1 MB per orbit), so that
the later steps integrate nothing. One period of the first-order variational equations per orbit;
no neighbour is run.

Run:  ../../../.env/bin/python -B r4_frames.py --workers 4
Writes results/130_round4_design/rule/frames_log.json (counts and CPU time; no orbit id).
"""
import argparse
import json
import multiprocessing as mp
import time

import numpy as np

import r4_data as D
import rule4 as R


def work(rec):
    t0 = time.process_time()
    path = D.cache_path(rec["key"])
    if path.exists():
        return rec["key"], rec["set"], 0.0, "cached"
    try:
        pd = R.phase_data(rec["orb"], rec["twist"]["omega"])
        np.savez(path, X=pd["X"], PV=pd["PV"], w=pd["w"], f=pd["f"], sigma=np.array(pd["sigma"]), eig_miss=pd["eig_miss"])
        return rec["key"], rec["set"], time.process_time() - t0, "ok"
    except Exception as exc:  # noqa: BLE001
        return rec["key"], rec["set"], time.process_time() - t0, "error " + repr(exc)[:200]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--sets", default="")
    a = ap.parse_args()
    assert 1 <= a.workers <= 4
    D.CACHE.mkdir(parents=True, exist_ok=True)
    recs = D.all_records(a.sets.split(",") if a.sets else None)
    t0 = time.time()
    with mp.Pool(a.workers) as pool:
        res = pool.map(work, recs, chunksize=4)
    by = {}
    for key, s, cpu, status in res:
        b = by.setdefault(s, {"orbits": 0, "computed": 0, "errors": 0, "cpu": []})
        b["orbits"] += 1
        b["computed"] += status == "ok"
        b["errors"] += status.startswith("error")
        if status == "ok":
            b["cpu"].append(cpu)
        if status.startswith("error"):
            print(key, status)
    out = {s: {"orbits": b["orbits"], "computed_now": b["computed"], "errors": b["errors"],
               "cpu_seconds_median": float(np.median(b["cpu"])) if b["cpu"] else None,
               "cpu_seconds_max": float(np.max(b["cpu"])) if b["cpu"] else None} for s, b in by.items()}
    out["wall_seconds"] = time.time() - t0
    out["workers"] = a.workers
    print(json.dumps(out, indent=1))
    if not a.sets:
        (D.OUT / "frames_log.json").write_text(json.dumps(out, indent=1) + "\n")


if __name__ == "__main__":
    main()
