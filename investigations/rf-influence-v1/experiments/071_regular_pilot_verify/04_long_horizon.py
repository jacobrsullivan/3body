"""Experiment 071, check (4) INTERPRETATION: are the pilot's readings of the 13 orbits where
S_bin and Y disagree right?  A direct test the pilot proposed and did not run.

    .env/bin/python experiments/071_regular_pilot_verify/04_long_horizon.py

The pilot reads 8 of the 13 as "flagged by the drift indicator because the half window holds
fewer than 4 periods of the slow stability angle" and suggests these neighbours may be regular.
If that reading is right, the SAME neighbours run four times longer (the half window then holds
four times as many slow periods) should pass the drift test.

Orbits (chosen from the pilot's outcomes, on purpose): the 13 roadmap_case2 orbits with
S_bin = 1 and Y = 0, plus the one linearly unstable orbit with a non-zero plain share at
rho = 1e-4, (7.4, 10.6). Neighbours: the pilot's own 32 at rho = 1e-4 (same seed, same refined
state), N = 8000 periods, horizons 1000, 2000, 4000, 8000; every other parameter as in the
pilot. The horizons 1000 and 2000 are prefixes of the same runs, so they must reproduce the
pilot's stored values: this is also a reproducibility check on 448 runs.

Output: results/071_regular_pilot_verify/long_neighbours.jsonl (resumable), long_orbits.json.
"""
from __future__ import annotations

import json

import v_common as V
from v_common import OUT, PILOT_EXP

EXTRA = ["liliao_large:roadmap_case2:7.4000_10.6000"]


def main():
    from rfi import jobs
    from rfi import neighbourhood as nb

    cfg = json.loads((PILOT_EXP / "config_pilot.json").read_text())
    prep, sample, neigh = V.load_family("roadmap_case2")
    ids = []
    for s in sample["sample"]:
        p = prep[s["id"]]
        r0 = [r for r in neigh[s["id"]] if r["rho_index"] == 0]
        share = sum(V.my_label(r, 2000) == "regular" for r in r0) / len(r0)
        y = int(share >= cfg["o3"]["y_share_level"])
        if p["S_bin"] != y or s["id"] in EXTRA:
            ids.append(s["id"])
    V.write_json(OUT / "long_orbits.json", ids)
    run_cfg = dict(cfg["o3"]["run"], n_periods=8000, horizons=[1000, 2000, 4000, 8000])
    todo = []
    for oid in ids:
        # the orbit dict stored by the pilot: same scales, same state, hence the same neighbours
        js = nb.make_jobs(prep[oid]["orb"], cfg["o3"]["rho_ladder"], int(cfg["o3"]["n_neighbours"]), run_cfg, tag="long")
        todo += [j for j in js if j["rho_index"] == 0]
    print(f"{len(ids)} orbits, {len(todo)} neighbour runs", flush=True)
    print(jobs.run(V.neighbour_job, todo, OUT / "long_neighbours.jsonl", workers=V.WORKERS, log_every=50))


if __name__ == "__main__":
    main()
