"""Experiment 071: the other direction of 04_long_horizon.py. Do orbits that the pilot gives
Y = 1 keep it when the same neighbours are run to N = 8000?

    .env/bin/python experiments/071_regular_pilot_verify/04b_long_horizon_y1.py [workers]

Orbits: one pilot orbit with Y = 1 from each of roadmap_case2 st2, st3, st4 and roadmap_case1
st1, picked by a generator seeded with (VERIFY_SEED, "longY1") among the orbits with Y = 1 in
that stratum. Neighbours: the pilot's own 32 at rho = 1e-4, N = 8000, horizons 1000 to 8000.
Output: results/071_regular_pilot_verify/long_y1_neighbours.jsonl, long_y1_compare.json.
"""
from __future__ import annotations

import collections
import json
import sys

import v_common as V
from v_common import OUT, PILOT_EXP


def main():
    from rfi import jobs
    from rfi import neighbourhood as nb
    workers = int(sys.argv[1]) if len(sys.argv) > 1 else V.WORKERS
    cfg = json.loads((PILOT_EXP / "config_pilot.json").read_text())
    rng = V.rng_for("longY1")
    run_cfg = dict(cfg["o3"]["run"], n_periods=8000, horizons=[1000, 2000, 4000, 8000])
    todo, chosen, old = [], [], {}
    for fam, strata in (("roadmap_case2", ("st2", "st3", "st4")), ("roadmap_case1", ("st1",))):
        prep, sample, neigh = V.load_family(fam)
        for st in strata:
            cand = []
            for s in sorted(sample["sample"], key=lambda s: s["draw"]):
                if s["stratum"] != st:
                    continue
                r0 = [r for r in neigh[s["id"]] if r["rho_index"] == 0]
                if sum(V.my_label(r, 2000) == "regular" for r in r0) / len(r0) >= 0.9:
                    cand.append(s["id"])
            oid = cand[int(rng.integers(len(cand)))]
            chosen.append(oid)
            old[oid] = {r["k"]: r for r in neigh[oid] if r["rho_index"] == 0}
            js = nb.make_jobs(prep[oid]["orb"], cfg["o3"]["rho_ladder"], int(cfg["o3"]["n_neighbours"]), run_cfg, tag="longy1")
            todo += [j for j in js if j["rho_index"] == 0]
    print(chosen, len(todo), flush=True)
    print(jobs.run(V.neighbour_job, todo, OUT / "long_y1_neighbours.jsonl", workers=workers, log_every=32))
    runs = collections.defaultdict(list)
    for r in V.read_jsonl(OUT / "long_y1_neighbours.jsonl"):
        runs[r["orbit"]].append(r)
    out = []
    for oid in chosen:
        rs = runs[oid]
        row = {"orbit": V.short(oid), "n": len(rs),
               "labels_at_1000_2000_equal_to_pilot": int(sum(all(V.my_label(r, h) == V.my_label(old[oid][r["k"]], h) for h in (1000, 2000)) for r in rs))}
        for h in (1000, 2000, 4000, 8000):
            row[f"share_{h}"] = sum(V.my_label(r, h) == "regular" for r in rs) / len(rs)
            row[f"share_megno_only_{h}"] = sum(V.my_label(r, h, drift=None) == "regular" for r in rs) / len(rs)
            row[f"counts_{h}"] = dict(collections.Counter(V.my_label(r, h) for r in rs))
        out.append(row)
    V.write_json(OUT / "long_y1_compare.json", out)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
