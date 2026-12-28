"""Experiment 116, step 3: neighbour runs of the development orbits of hier114.

DEVELOPMENT PHASE. Method as experiment 114 did for hier114 (u04_pilot_neighbours.py, itself the
logic of experiments/090_replication/run_neighbours.py): jobs from the stored reference orbit
(dev_prep.jsonl, field "orb") with the frozen run settings (o3.run of
experiments/080_lockbox/config_lockbox.json: tolerance 1e-18, stops, base seed 20261224, uniform
phase), 2,000 periods with horizons 1,000 and 2,000; each job is run by the frozen worker
run_regular_test.neighbour_work and the linear excursion that label v2 needs is added
(h_lib.neighbour). Neighbour ids "<orbit id>|d116|r<rung index>|k<k>"; the seeded draw depends on
(orbit id, rung index, k) only.

Ladder: the 22 rungs that experiment 114 recommends for hier114 (h_lib.LADDER). 32 neighbours per
rung.
  draws of this experiment (48 + 6 orbits)   k = 0 .. 31 on every rung
  pilot orbits of experiment 114 (6 orbits)   k = 16 .. 31 on every rung; the other 16 neighbours
                                              of a rung are the stored runs of the pilot stage
                                              named in h_lib.PILOT_SOURCE (read, not repeated)

Refuses to start unless dev_predictions.json has the SHA-256 recorded in dev_predictions.sha256.

Run from the campaign folder (resumable; about 55 minutes wall with 8 worker processes):
    nice -n 5 .env/bin/python -B experiments/116_hier_dev/h03_neighbours.py --workers 8
Writes results/116_hier_dev/dev_neighbours.jsonl and dev_run.json.
"""
from __future__ import annotations

import argparse
import collections
import json
import time

import h_lib as H
from h_lib import L


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--workers", type=int, default=8)
    a = ap.parse_args()
    w = H.workers(a.workers)
    print(H.BANNER, flush=True)
    rec = (H.OUT / "dev_predictions.sha256").read_text().split()
    if H.sha256_file(H.OUT / "dev_predictions.json") != rec[0]:
        raise SystemExit("REFUSED: dev_predictions.json does not have the recorded SHA-256")
    cfg, sha = L.frozen_config()
    run_cfg = H.run_config(cfg)
    prep = H.all_prep()
    mu = json.loads((H.OUT / "dev_mu.json").read_text())
    todo = []
    for oid, p in prep.items():
        H.guard(oid, (p["dev"]["q_in"], p["dev"]["q_out"], p["dev"]["X"]))
        ks = range(16, H.N_NEIGHBOURS) if p["dev"]["origin"] == "pilot" else range(H.N_NEIGHBOURS)
        todo += [H.make_job(p["orb"], mu[oid], j, k, run_cfg) for j in range(len(H.LADDER)) for k in ks]
    out = H.OUT / "dev_neighbours.jsonl"
    L.pl.drop_error_lines(out)
    t0 = time.time()
    print(f"{len(prep)} orbits, {len(todo)} jobs, {w} workers; predictions SHA-256 {rec[0]} ({' '.join(rec[2:])})", flush=True)
    info = H.jobs.run(H.neighbour, todo, out, workers=w, log_every=2000)
    ids = {j["id"] for j in todo}
    rows = [r for r in H.read_jsonl(out) if r["id"] in ids]
    cpu = sum(r.get("cpu_integrate", 0.0) + r.get("cpu_indicators", 0.0) for r in rows)
    f = H.OUT / "dev_run.json"
    prev = json.loads(f.read_text()) if f.exists() else {"status": H.BANNER, "starts": []}
    prev["starts"].append({
        "started": time.strftime("%Y-%m-%d %H:%M:%S GMT", time.gmtime(t0)), "workers": w, "jobs": len(todo),
        "ran": info["ran"], "skipped": info["skipped"], "failed": info["failed_ids"], "wall_seconds": time.time() - t0})
    prev.update({"ladder": H.LADDER, "n_neighbours": H.N_NEIGHBOURS, "pilot_source_stage_and_rung_index": H.PILOT_SOURCE,
                 "run_cfg": run_cfg, "frozen_config_sha256": sha, "predictions_sha256": rec[0],
                 "predictions_written": " ".join(rec[2:]), "results": len(rows),
                 "status_counts": dict(collections.Counter(r.get("status") for r in rows)),
                 "linear_errors": sum("linear_error" in r for r in rows), "cpu_seconds_integration_and_indicators": cpu,
                 "cpu_seconds_linear_excursion": sum(r.get("cpu_linear", 0.0) for r in rows),
                 "imported_files_sha256": H.imported_files_sha()})
    H.write_json(f, prev)
    print(f"done in {time.time() - t0:.0f} s; results {len(rows)} of {len(todo)}; CPU of the neighbours {cpu / 3600:.2f} h; "
          f"status {prev['status_counts']}; linear errors {prev['linear_errors']}", flush=True)
    if info["failed_ids"]:
        raise SystemExit("some jobs failed; start the same command again")


if __name__ == "__main__":
    main()
