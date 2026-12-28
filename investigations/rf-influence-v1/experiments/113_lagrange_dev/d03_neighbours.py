"""Experiment 113, step 3: neighbour runs of the Lagrange development orbits.

DEVELOPMENT PHASE. Method exactly as the pilot of experiment 111 (l04_pilot_neighbours.py, itself
the logic of experiments/090_replication/run_neighbours.py): jobs from the stored reference orbit
(dev_prep.jsonl, field "orb") with the frozen run settings (o3.run of
experiments/080_lockbox/config_lockbox.json: tolerance 1e-18, stops, base seed 20261224, uniform
phase), 2,000 periods with horizons 1,000 and 2,000; each job is run by the frozen worker
run_regular_test.neighbour_work, and the linear excursion that label v2 needs is added
(l_lib.neighbour_with_linear). Neighbour ids "<orbit id>|iso|r<rung index>|k<k>"; the seeded draw
depends on (orbit id, rung index, k) only.

Passes
  --pass main     56 kept draws x 13 rungs (quarter decades 1e-4 .. 0.1) x 32 neighbours, and for
                  the 8 pilot orbits of experiment 111 the neighbours k = 16 .. 31 on the same 13
                  rungs (k = 0 .. 15 are the stored pilot runs, which are read, not repeated).
  --pass extend   after the main pass: rungs 1e-5 .. 5.62e-5 (rung indices 20 .. 23) for every
                  orbit whose share of regular-and-near neighbours is below 1/2 at 1e-4, and rungs
                  0.178 .. 1 (indices 13 .. 16, the pilot's) for every orbit whose share is still
                  at least 1/2 at 0.1; 32 neighbours (pilot orbits: k = 16 .. 31 above 0.1, where
                  k = 0 .. 15 are stored; k = 0 .. 31 below 1e-4).

Refuses to start unless dev_predictions.json has the SHA-256 recorded in dev_predictions.sha256.

Run from the campaign folder (resumable):
    nice -n 5 .env/bin/python -B experiments/113_lagrange_dev/d03_neighbours.py --pass main --workers 3
    nice -n 5 .env/bin/python -B experiments/113_lagrange_dev/d03_neighbours.py --pass extend --workers 3
Writes results/113_lagrange_dev/dev_neighbours.jsonl and dev_run.json.
"""
from __future__ import annotations

import argparse
import collections
import json
import time

import d_lib as D
from d_lib import L


def job(orb, mu, j, k, run_cfg):
    return {"id": f"{orb['id']}|iso|r{j}|k{k}", "orb": orb, "rho": float(D.RHO_OF_INDEX[j]), "rho_index": int(j), "k": int(k),
            "cfg": dict(run_cfg), "mu": mu}


def all_rows():
    """Every neighbour row of the development orbits at 2,000 periods: this experiment's file and
    the stored pilot file of experiment 111 (read-only)."""
    rows = D.read_jsonl(D.OUT / "dev_neighbours.jsonl") + D.read_jsonl(D.OUT111 / "pilot_neighbours.jsonl")
    seen, out = set(), []
    for r in rows:
        if r["id"] not in seen and r.get("status") != "error":
            seen.add(r["id"])
            out.append(r)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--pass", dest="which", choices=("main", "extend"), required=True)
    ap.add_argument("--workers", type=int, default=3)
    a = ap.parse_args()
    w = D.workers(a.workers)
    print(D.BANNER, flush=True)
    rec = (D.OUT / "dev_predictions.sha256").read_text().split()
    if D.sha256_file(D.OUT / "dev_predictions.json") != rec[0]:
        raise SystemExit("REFUSED: dev_predictions.json does not have the recorded SHA-256")
    cfg, sha = L.frozen_config()
    run_cfg = dict(cfg["o3"]["run"])
    run_cfg["n_periods"] = D.HORIZON
    run_cfg["horizons"] = [D.MID, D.HORIZON]
    prep = D.all_prep()
    mu = json.loads((D.OUT / "dev_mu.json").read_text())
    todo, note = [], {}
    if a.which == "main":
        for oid, p in prep.items():
            D.guard_not_reserved(oid)
            ks = range(16, 32) if oid.startswith("lag111-P") else range(D.N_NEIGHBOURS)
            todo += [job(p["orb"], mu[oid], j, k, run_cfg) for j in range(len(D.LADDER)) for k in ks]
    else:
        rows = all_rows()
        by = collections.defaultdict(list)
        for r in rows:
            by[r["orbit"]].append(r)
        down, up = [], []
        for oid, p in prep.items():
            D.guard_not_reserved(oid)
            curve = {c["rho_index"]: c for c in L.share_curve(by[oid], D.LADDER, D.HORIZON, mu[oid])}
            if curve[0]["n"] < D.N_NEIGHBOURS or curve[12]["n"] < D.N_NEIGHBOURS:
                raise SystemExit(f"main pass not complete for {oid}")
            pil = oid.startswith("lag111-P")
            if curve[0]["share"] < 0.5:
                down.append(oid)
                todo += [job(p["orb"], mu[oid], j, k, run_cfg) for j in D.LADDER_DOWN for k in range(D.N_NEIGHBOURS)]
            if curve[12]["share"] >= 0.5:
                up.append(oid)
                todo += [job(p["orb"], mu[oid], j, k, run_cfg) for j in D.LADDER_UP
                         for k in (range(16, 32) if pil else range(D.N_NEIGHBOURS))]
        note = {"extended_downward": down, "extended_upward": up}
        print("extended downward (share below 1/2 at 1e-4):", len(down), "orbits; upward (share at least 1/2 at 0.1):", len(up), flush=True)
    out = D.OUT / "dev_neighbours.jsonl"
    L.pl.drop_error_lines(out)
    t0 = time.time()
    print(f"pass {a.which}: {len(todo)} jobs, {w} workers", flush=True)
    info = D.jobs.run(L.neighbour_with_linear, todo, out, workers=w, log_every=1000) if todo else {"ran": 0, "skipped": 0, "failed_ids": []}
    ids = {j["id"] for j in todo}
    rows = [r for r in D.read_jsonl(out) if r["id"] in ids]
    cpu = sum(r.get("cpu_integrate", 0.0) + r.get("cpu_indicators", 0.0) for r in rows)
    f = D.OUT / "dev_run.json"
    prev = json.loads(f.read_text()) if f.exists() else {"status": D.BANNER, "passes": []}
    prev["passes"].append({
        "pass": a.which, "started": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(t0)), "workers": w, "jobs": len(todo),
        "ran": info["ran"], "skipped": info["skipped"], "failed": info["failed_ids"], "wall_seconds": time.time() - t0,
        "results": len(rows), "status_counts": dict(collections.Counter(r.get("status") for r in rows)),
        "linear_errors": sum("linear_error" in r for r in rows), "cpu_seconds_integration_and_indicators": cpu,
        "cpu_seconds_linear_excursion": sum(r.get("cpu_linear", 0.0) for r in rows), **note})
    prev.update({"ladder": D.LADDER, "ladder_up": D.LADDER_UP, "ladder_down": D.LADDER_DOWN, "n_neighbours": D.N_NEIGHBOURS,
                 "run_cfg": run_cfg, "frozen_config_sha256": sha, "predictions_sha256": rec[0],
                 "imported_files_sha256": D.imported_files_sha()})
    D.write_json(f, prev)
    print(f"done in {time.time() - t0:.0f} s; results {len(rows)} of {len(todo)}; CPU of the neighbours {cpu / 3600:.2f} h; "
          f"status {dict(collections.Counter(r.get('status') for r in rows))}", flush=True)
    if info["failed_ids"]:
        raise SystemExit("some jobs failed; start the same command again")


if __name__ == "__main__":
    main()
