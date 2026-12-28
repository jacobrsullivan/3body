"""Experiment 083: the neighbour runs.

  --part 1   48 NEW neighbours (base seed 83000001) per orbit at rho = 1e-5, 1e-4, 1e-3, 1e-2 for
             the 24 selected orbits, N = 2,000 periods, horizons 1,000 and 2,000; everything
             else is section o3.run of the frozen config            -> part1_neighbours.jsonl
  --part 2   the pipeline's own 64 neighbours at rho = 1e-4 of 13 of those orbits (same seeds,
             built by the frozen functions nb.make_jobs and run_regular_test.extra_jobs, run by
             run_regular_test.neighbour_work) to N = 8,000 periods with horizons 1,000, 2,000,
             4,000, 8,000                                           -> part2_neighbours.jsonl
  --check    two stored neighbours of one orbit again at N = 2,000 (prints the comparison)

Resumable (rfi.jobs.run). Start with `nice -n 10`. Workers: --workers (at most 4).
"""
import argparse
import json
import time

import remeasure_lib as rl
from remeasure_lib import nb, pl

import run_regular_test as rrt  # noqa: E402  (frozen pipeline script, imported read only)
from rfi import jobs  # noqa: E402


def part1_jobs(cfg, prep, sel):
    ladder = [float(r) for r in cfg["o3"]["rho_ladder"]]
    run_cfg = rrt._run_cfg(cfg, base_seed=rl.NEW_BASE_SEED)
    todo = []
    for name, ids in sel["part1"].items():
        for oid in ids:
            orb = prep[oid]["orb"]
            for rho in rl.PART1_RHO:
                j = [i for i, r in enumerate(ladder) if abs(r - rho) <= 1e-9 * rho]
                assert len(j) == 1
                j = j[0]
                todo += [{"id": f"{oid}|re83|r{j}|k{k}", "orb": orb, "rho": ladder[j], "rho_index": j, "k": k,
                          "cfg": dict(run_cfg)} for k in range(rl.PART1_N)]
    return todo


def part2_jobs(cfg, prep, sel, n_periods=rl.PART2_N_PERIODS, horizons=rl.PART2_HORIZONS):
    """Exactly the jobs of stage `neighbours` at the rung of Y, with a longer run."""
    o3 = cfg["o3"]
    jy = pl.y_index(cfg)
    run_cfg = rrt._run_cfg(cfg, n_periods=int(n_periods), horizons=[int(h) for h in horizons])
    todo = []
    for name, ids in sel["part2"].items():
        for oid in ids:
            orb = prep[oid]["orb"]
            iso = nb.make_jobs(orb, o3["rho_ladder"], int(o3["n_neighbours"]), run_cfg, tag="iso")
            todo += [j for j in iso if j["rho_index"] == jy]
            todo += rrt.extra_jobs(orb, cfg, run_cfg, "isox")
    return todo


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--part", type=int, choices=(1, 2))
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    assert 1 <= a.workers <= 4
    cfg = rl.cfg()
    prep = rl.prep_ok()
    sel = json.loads((rl.OUT / "selection.json").read_text())
    if a.check:
        oid = sel["part2"]["st3"][0]
        todo = [j for j in part2_jobs(cfg, prep, sel, 2000, (1000, 2000)) if j["orb"]["id"] == oid][30:34]
        stored = {r["id"]: r for r in rl.stored_neighbours([oid])}
        for j in todo:
            new, old = rrt.neighbour_work(j), stored[j["id"]]
            for key in ("status", "t_end", "phase", "excursion_end", "excursion_first_period"):
                print(j["id"], key, new[key], old[key], new[key] == old[key])
            for h in ("1000", "2000"):
                for key in ("megno", "excursion", "drift"):
                    print(j["id"], h, key, new["horizons"][h][key], old["horizons"][h][key],
                          new["horizons"][h][key] == old["horizons"][h][key])
        return
    todo = part1_jobs(cfg, prep, sel) if a.part == 1 else part2_jobs(cfg, prep, sel)
    out = rl.OUT / f"part{a.part}_neighbours.jsonl"
    pl.drop_error_lines(out)
    print(f"[{time.strftime('%H:%M:%S')}] part {a.part}: {len(todo)} jobs, {a.workers} workers -> {out}", flush=True)
    info = jobs.run(rrt.neighbour_work, todo, out, workers=a.workers, log_every=100)
    info["part"], info["workers"], info["n_jobs"] = a.part, a.workers, len(todo)
    info["finished"] = time.strftime("%Y-%m-%d %H:%M:%S")
    with (rl.OUT / "run_log.jsonl").open("a") as fh:
        fh.write(json.dumps(info) + "\n")
    print(f"[{time.strftime('%H:%M:%S')}] done: {json.dumps(info)[:400]}", flush=True)


if __name__ == "__main__":
    main()
