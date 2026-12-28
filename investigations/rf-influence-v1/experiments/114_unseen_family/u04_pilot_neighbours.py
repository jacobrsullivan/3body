"""Experiment 114, step 4: blind neighbour runs of the 6 pilot orbits.

DEVELOPMENT PHASE, BLIND. Pilot orbits only (unseen_family.pilot_list()); they are SEEN and
excluded from any test. Purpose: to choose the ladder of the test and to measure cost. No
prediction of a radius exists for these orbits and none is compared with these runs.

Method (the logic of experiments/090_replication/run_neighbours.py): for every pilot orbit the
jobs are built by rfi.neighbourhood.make_jobs from the stored reference orbit (pilot_prep.jsonl,
field "orb") with the frozen run settings (o3.run of experiments/080_lockbox/config_lockbox.json:
tolerance 1e-18, stops, base seed 20261224, uniform phase) and 2,000 periods with horizons 1,000
and 2,000; each job is run by the frozen worker run_regular_test.neighbour_work and labelled
with outcome label v2 (u_lib.neighbour_blind). 16 neighbours per rung.

Three stages (the neighbour ids carry the stage, so the draws of the stages are independent):
  half      11 rungs in half decades from 1e-5 to 1 (the rule of the task: half decades from 1e-5
            upward until every neighbour is lost; 1 is the last rung because the scale-free
            distance 1 is the size of the orbit itself, and the analysis checks that every
            neighbour is lost at the top). Neighbour ids "<orbit id>|half|r<rung>|k<k>".
  quarter   the quarter-decade part of the ladder PROPOSED for the test after stage "half" was
            read (QUARTER below: quarter decades from 1e-3 to 1; stage "half" gave share 1.00 at
            every rung up to 0.0316 for the five linearly stable pilot orbits), run on the same
            pilot orbits to check that it leaves at least two rungs inside each fall.
            Neighbour ids "<orbit id>|quarter|r<rung>|k<k>".
  eighth    added after stage "quarter" was read: the falls are about half a decade wide, so
            quarter decades left only one rung strictly inside two of the five. EIGHTH below is
            the eighth-decade part of the ladder then proposed (0.0316 to 0.562), run on the same
            pilot orbits as the check. Neighbour ids "<orbit id>|eighth|r<rung>|k<k>".

Fallback family hpro114 (environment variable RFI114_FAMILY=pro; outputs under
results/114_unseen_family/prograde/): stage "half" as above, then stage "fine" (FINE_PRO below:
eighth decades from 0.00316 to 0.562, chosen after its stage "half" was read).

Run from the campaign folder (resumable; run times in README.md section 10):
    nice -n 5 .env/bin/python -B experiments/114_unseen_family/u04_pilot_neighbours.py --stage half --workers 2
    nice -n 5 .env/bin/python -B experiments/114_unseen_family/u04_pilot_neighbours.py --stage quarter --workers 2
    nice -n 5 .env/bin/python -B experiments/114_unseen_family/u04_pilot_neighbours.py --stage eighth --workers 2
Writes results/114_unseen_family/pilot_neighbours.jsonl and pilot_run.json.
"""
from __future__ import annotations

import argparse
import collections
import json
import time

import u_lib as U
from u_lib import nb

#: half decades from 1e-5 to 1, written with three significant digits
HALF = [1e-5, 3.16e-5, 1e-4, 3.16e-4, 1e-3, 3.16e-3, 1e-2, 3.16e-2, 0.1, 0.316, 1.0]
#: the ladder proposed for the test (chosen after stage "half"; README.md section 8)
QUARTER = [1e-3, 1.78e-3, 3.16e-3, 5.62e-3, 1e-2, 1.78e-2, 3.16e-2, 5.62e-2, 0.1, 0.178, 0.316, 0.562, 1.0]
#: eighth decades from 0.0316 to 0.562 (the part of the proposed ladder where the shares fall)
EIGHTH = [0.0316, 0.0422, 0.0562, 0.075, 0.1, 0.133, 0.178, 0.237, 0.316, 0.422, 0.562]
#: fallback family hpro114, chosen after its stage "half" was read: eighth decades from 0.00316 to
#: 0.562 (the falls of its five linearly stable pilot orbits lie between 0.00316 and beyond 0.316)
FINE_PRO = [0.00316, 0.00422, 0.00562, 0.0075, 0.01, 0.0133, 0.0178, 0.0237, 0.0316, 0.0422, 0.0562, 0.075, 0.1, 0.133, 0.178,
            0.237, 0.316, 0.422, 0.562]
#: stages per family, in the order in which they were run
LADDERS_BY_FAMILY = {
    "hier114": {"half": HALF, "quarter": QUARTER, "eighth": EIGHTH},
    "hpro114": {"half": HALF, "fine": FINE_PRO},
}
LADDERS = LADDERS_BY_FAMILY[U.uf.SOURCE]
N_NEIGHBOURS = 16


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--stage", choices=sorted(LADDERS), required=True)  # stages of the family in use
    ap.add_argument("--workers", type=int, default=2)
    a = ap.parse_args()
    w = U.workers(a.workers)
    print(U.BANNER, flush=True)
    cfg, sha = U.frozen_config()
    run_cfg = U.run_config(cfg)
    ladder = LADDERS[a.stage]
    prep = U.read_jsonl(U.OUT / "pilot_prep.jsonl")
    todo = []
    for p in prep:
        U.guard_not_test(p["id"])
        if not p["id"].startswith(U.uf.PREFIX + "-P"):
            raise SystemExit("only pilot orbits are run here")
        js = nb.make_jobs(p["orb"], ladder, N_NEIGHBOURS, run_cfg, tag=a.stage)
        for j in js:
            j["mu"] = p["mu"]
            j["stage"] = a.stage
        todo += js
    out = U.OUT / "pilot_neighbours.jsonl"
    U.pl.drop_error_lines(out)
    t0 = time.time()
    print(f"stage {a.stage}: {len(prep)} orbits x {len(ladder)} rungs x {N_NEIGHBOURS} neighbours = {len(todo)} jobs, {w} workers", flush=True)
    info = U.jobs.run(U.neighbour_blind, todo, out, workers=w, log_every=200)
    ids = {j["id"] for j in todo}
    rows = [r for r in U.read_jsonl(out) if r["id"] in ids]
    cpu = sum(r.get("cpu_integrate", 0.0) + r.get("cpu_indicators", 0.0) for r in rows)
    f = U.OUT / "pilot_run.json"
    prev = json.loads(f.read_text()) if f.exists() else {}
    stages = prev.get("stages", {})
    st = stages.get(a.stage, {"starts": []})
    st.update({"ladder": ladder, "n_neighbours": N_NEIGHBOURS, "jobs": len(todo), "results": len(rows),
               "status_counts": dict(collections.Counter(r.get("status") for r in rows)),
               "label_errors": sum("label_error" in r for r in rows),
               "cpu_seconds_integration_and_indicators": cpu,
               "cpu_seconds_label_linear_part": sum(r.get("cpu_linear", 0.0) for r in rows)})
    st["starts"].append({"started": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(t0)), "workers": w, "ran": info["ran"],
                         "skipped": info["skipped"], "failed": info["failed_ids"], "wall_seconds": time.time() - t0})
    stages[a.stage] = st
    U.write_json(f, {"status": U.BANNER, "run_cfg": run_cfg, "frozen_config_sha256": sha, "stages": stages})
    print(f"done in {time.time() - t0:.0f} s; results {len(rows)} of {len(todo)}; CPU of the neighbours {cpu / 3600:.3f} h; "
          f"status {st['status_counts']}; label errors {st['label_errors']}", flush=True)
    if info["failed_ids"]:
        raise SystemExit("some jobs failed; start the same command again")


if __name__ == "__main__":
    main()
