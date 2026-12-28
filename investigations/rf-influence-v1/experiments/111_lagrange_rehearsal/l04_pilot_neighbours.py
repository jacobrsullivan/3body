"""Experiment 111, step 4: neighbour runs of the 8 pilot orbits on a wide ladder.

DEVELOPMENT PHASE. Pilot orbits only (lagrange_family.pilot_list()); they are SEEN and excluded
from any test. Purpose: to set the ladder of the test and to measure cost. Not a test of any
candidate, and nothing in a candidate is changed because of these runs.

Method (the logic of experiments/090_replication/run_neighbours.py): for every pilot orbit the
jobs are built by rfi.neighbourhood.make_jobs from the stored reference orbit (pilot_prep.jsonl,
field "orb") with the frozen run settings (o3.run of experiments/080_lockbox/config_lockbox.json:
tolerance 1e-18, stops, base seed 20261224, uniform phase) and 2,000 periods with horizons 1,000
and 2,000; each job is run by the frozen worker run_regular_test.neighbour_work, and the linear
excursion that label v2 needs is added to the record (l_lib.neighbour_with_linear).
Ladder: 17 rungs in quarter decades from 1e-4 to 1 (LADDER below), 16 neighbours per rung:
8 x 17 x 16 = 2,176 runs. Neighbour ids "<orbit id>|iso|r<rung>|k<k>".

Refuses to start unless results/111_lagrange_rehearsal/pilot_predictions.json exists and its
SHA-256 equals the one recorded in pilot_predictions.sha256 (predictions before outcomes).

Run from the campaign folder (resumable; run time in README.md section 6):
    nice -n 5 .env/bin/python experiments/111_lagrange_rehearsal/l04_pilot_neighbours.py --workers 4
Writes results/111_lagrange_rehearsal/pilot_neighbours.jsonl and pilot_run.json.
"""
from __future__ import annotations

import argparse
import collections
import time

import l_lib as L
from l_lib import nb

#: quarter decades from 1e-4 to 1, written with three significant digits
LADDER = [1e-4, 1.78e-4, 3.16e-4, 5.62e-4, 1e-3, 1.78e-3, 3.16e-3, 5.62e-3, 1e-2, 1.78e-2, 3.16e-2, 5.62e-2,
          0.1, 0.178, 0.316, 0.562, 1.0]
N_NEIGHBOURS = 16


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    w = L.workers(a.workers)
    print(L.BANNER, flush=True)
    f = L.OUT / "pilot_predictions.json"
    rec = (L.OUT / "pilot_predictions.sha256").read_text().split()
    if L.sha256_file(f) != rec[0]:
        raise SystemExit("REFUSED: pilot_predictions.json does not have the recorded SHA-256")
    cfg, sha = L.frozen_config()
    run_cfg = dict(cfg["o3"]["run"])
    run_cfg["n_periods"] = L.HORIZON
    run_cfg["horizons"] = [L.MID, L.HORIZON]
    prep = L.read_jsonl(L.OUT / "pilot_prep.jsonl")
    todo = []
    for p in prep:
        L.guard_not_test(p["id"])
        if not p["id"].startswith("lag111-P"):
            raise SystemExit("only pilot orbits are run here")
        js = nb.make_jobs(p["orb"], LADDER, N_NEIGHBOURS, run_cfg, tag="iso")
        for j in js:
            j["mu"] = p["mu"]
        todo += js
    out = L.OUT / "pilot_neighbours.jsonl"
    L.pl.drop_error_lines(out)
    t0 = time.time()
    print(f"{len(prep)} orbits x {len(LADDER)} rungs x {N_NEIGHBOURS} neighbours = {len(todo)} jobs, {w} workers", flush=True)
    info = L.jobs.run(L.neighbour_with_linear, todo, out, workers=w, log_every=200)
    rows = [r for r in L.read_jsonl(out) if r["id"] in {j["id"] for j in todo}]
    cpu = sum(r.get("cpu_integrate", 0.0) + r.get("cpu_indicators", 0.0) for r in rows)
    prev = {}
    if (L.OUT / "pilot_run.json").exists():
        import json
        prev = json.loads((L.OUT / "pilot_run.json").read_text())
    starts = prev.get("starts", []) + [{"started": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(t0)), "workers": w,
                                        "ran": info["ran"], "skipped": info["skipped"], "failed": info["failed_ids"],
                                        "wall_seconds": time.time() - t0}]
    L.write_json(L.OUT / "pilot_run.json", {
        "status": L.BANNER, "ladder": LADDER, "n_neighbours": N_NEIGHBOURS, "run_cfg": run_cfg,
        "frozen_config_sha256": sha, "predictions_sha256": rec[0], "jobs": len(todo), "results": len(rows),
        "status_counts": dict(collections.Counter(r.get("status") for r in rows)),
        "linear_errors": sum("linear_error" in r for r in rows),
        "cpu_seconds_integration_and_indicators": cpu, "cpu_seconds_linear_excursion": sum(r.get("cpu_linear", 0.0) for r in rows),
        "starts": starts})
    print(f"done in {time.time() - t0:.0f} s; results {len(rows)} of {len(todo)}; CPU of the neighbours {cpu / 3600:.2f} h; "
          f"status {dict(collections.Counter(r.get('status') for r in rows))}", flush=True)
    if info["failed_ids"]:
        raise SystemExit("some jobs failed; start the same command again")


if __name__ == "__main__":
    main()
