"""Experiment 130, scout "horizon", step 3: the neighbours of the plan of step 2, followed for
32,000 periods and read at 1,000, 2,000, 4,000, 8,000, 16,000 and 32,000 periods.

DEVELOPMENT PHASE of round 4. Exploratory. Development orbits only (measured orbits of round 3).
The pipeline of round 3 is NOT run: this script reads the stored preparation rows of the chosen
orbits (results/110_round3_test/test_run/<set>/prep.jsonl, read-only), draws each neighbour with
the frozen sampler and runs it with hz_run.work (the frozen integration and indicators without
the spectral lines; frozen label v2). Run settings: section o3.run of the frozen config of the
first freeze (tolerance 1e-18, double precision, stops, base seed 20261224), checked against its
SHA-256, with n_periods = 32,000.

Run (resumable; at most 6 worker processes):
    nice -n 5 .env/bin/python -B experiments/130_round4_design/horizon/hz03_run.py --workers 6
    ... --cost-check      runs only one neighbour per orbit (the draw k = 0 of the lowest rung)
    ... --recheck [--sets D,C2,L,H,U]   the same neighbours with draw index 0, 8, 16, 24 at
                          integrator tolerance 1e-15 -> long_recheck_tol.jsonl
Writes results/130_round4_design/horizon/long_neighbours.jsonl (orbits named by set and row).
"""
from __future__ import annotations

import argparse
import json
import os
import time

import hz_lib as H
import hz_run

FROZEN = {"file": "experiments/080_lockbox/config_lockbox.json",
          "sha256": "ca2bcb71238e4f7229af1fdd873e8f8b5671f0801e2685abe0547d90c7442c92"}


def build_jobs(plan):
    from rfi import jobs  # noqa: F401
    frozen = H.RL.frozen_config({"frozen_config": FROZEN})
    run_cfg = dict(frozen["o3"]["run"])
    run_cfg["n_periods"] = int(plan["horizons"][-1])
    run_cfg["horizons"] = [int(h) for h in plan["horizons"]]
    todo = []
    by_set = {}
    for o in plan["orbits"]:
        by_set.setdefault(o["set"], []).append(o)
    for s, os_ in by_set.items():
        rows = {r["row"]: r for r in H.table_rows(s)}
        want = {rows[o["row"]]["orbit_id"]: o for o in os_}
        lad = H.ladder_of(s)
        for p in H.read_jsonl(H.TEST_RUN / s / "prep.jsonl"):
            o = want.get(p["id"])
            if o is None:
                continue
            r = rows[o["row"]]
            if r["group"] != "in_scope":
                raise SystemExit("only in-scope orbits are run here")
            for j in o["rungs"]:
                for k in range(int(plan["n_neighbours"])):
                    todo.append({"id": f"{o['orbit']}|hz|r{j}|k{k}", "label": o["orbit"], "orb": p["orb"], "rho": float(lad[j]),
                                 "rho_index": int(j), "k": k, "cfg": run_cfg, "mu": float(r["mu"])})
    return todo


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--cost-check", action="store_true")
    ap.add_argument("--recheck", action="store_true",
                    help="the re-check at integrator tolerance 1e-15: every neighbour whose draw index is a multiple of 8, as protocol 5.5 of round 3")
    ap.add_argument("--sets", default="", help="with --recheck: only these sets, e.g. D,C2,L,H,U")
    a = ap.parse_args()
    w = max(1, min(6, a.workers))
    print(H.BANNER, flush=True)
    try:
        os.nice(5)
    except OSError:
        pass
    plan = json.loads((H.OUT / "long_plan.json").read_text())
    todo = build_jobs(plan)
    if a.cost_check:
        first = {}
        for j in todo:
            if j["k"] == 0:
                first.setdefault(j["label"], j)
        todo = list(first.values())
    out = H.OUT / "long_neighbours.jsonl"
    if a.recheck:
        keep = set(filter(None, a.sets.split(","))) or set(H.SETS)
        new = []
        for j in todo:
            if j["k"] % 8 == 0 and j["label"].split("#")[0] in keep:
                j = dict(j)
                j["cfg"] = dict(j["cfg"], tol=1e-15)
                j["id"] = j["id"].replace("|hz|", "|tol|")
                new.append(j)
        todo = new
        out = H.OUT / "long_recheck_tol.jsonl"
    from rfi import jobs
    t0 = time.time()
    print(f"{len(todo)} jobs, {w} workers -> {out.name}", flush=True)
    info = jobs.run(hz_run.work, todo, out, workers=w, log_every=100)
    ids = {j["id"] for j in todo}
    rows = [r for r in H.read_jsonl(out) if r["id"] in ids]
    cpu = sum(r.get("cpu_total", 0.0) for r in rows)
    print(f"ran {info['ran']}, skipped {info['skipped']}, failed {len(info['failed_ids'])}; records {len(rows)}; "
          f"CPU of these records {cpu / 3600:.3f} h; wall {time.time() - t0:.0f} s", flush=True)
    if a.cost_check:
        for r in sorted(rows, key=lambda r: r["id"]):
            print(f"  {r['id']:22s} {r['status']:9s} t_end {r['t_end']:8.0f}  cpu integrate {r.get('cpu_integrate', 0):7.2f}  indicators {r.get('cpu_indicators', 0):6.2f}  "
                  f"linear {r.get('cpu_linear', 0):6.2f}  total {r.get('cpu_total', 0):7.2f} s  energy {r.get('energy_err', float('nan')):.2e}")
    if info["failed_ids"]:
        raise SystemExit("some jobs failed; start the same command again")


if __name__ == "__main__":
    main()
