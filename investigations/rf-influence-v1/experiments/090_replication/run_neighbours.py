"""Experiment 090, step (b): the neighbourhood measurement (outcome O3) for one replication set.

    nice -n 10 .env/bin/python experiments/090_replication/run_neighbours.py R3
    nice -n 10 .env/bin/python experiments/090_replication/run_neighbours.py R2 [--first 20]

Reads OUT_ROOT/<SET>/set.json and prep.jsonl (prepare_sets.py) and runs, for every orbit of the
set, the nine-rung ladder with 16 neighbours per rung through rfi.neighbourhood, exactly as
stage "neighbours" of experiments/080_lockbox/run_regular_test.py does: the jobs are built by
rfi.neighbourhood.make_jobs from the stored reference orbit (prep.jsonl, field "orb") with the
frozen run settings (tolerance, stops, seeds: o3.run of config_lockbox.json), and each job is
run by the frozen worker run_regular_test.neighbour_work. Differences from that stage, all from
the specification: 16 neighbours per rung instead of 32, no extra neighbours at rho = 1e-4, and
the horizon of the set (R1, R3: 2,000 periods, mid horizon 1,000; R2: N = max(100,
round(9238 / T*)) periods, mid horizon N // 2).

Neighbour ids are "<orbit id>|iso|r<rung>|k<k>", k = 0..15: with the frozen base seed these
are the first 16 neighbours of each rung that the frozen pipeline would draw for the same
reference state.

Amendment 3 (config_amendment3.json is the default config for these sets):

    nice -n 5 .env/bin/python experiments/090_replication/run_neighbours.py R4
    nice -n 5 .env/bin/python experiments/090_replication/run_neighbours.py R2b

R4: 2,000 periods, mid horizon 1,000. R2b: N = max(300, round(9238 / T*)) periods, mid N // 2;
the orbits are run in the order of the set (increasing T*) in batches of consecutive orbits, and
no batch is started once the CPU seconds measured by the workers for this set (integration +
indicators, summed over neighbours.jsonl) have reached the budget of the config (60 CPU hours).
The specification asks for that stop when the cost estimate exceeds the budget; here it is
always armed for a set with a budget, so that the budget is also a ceiling when the estimate is
below it and wrong. What was measured is written to <SET>/budget.json (orbits measured, orbits
not measured, CPU spent, why the run ended); the analysis uses the measured orbits and says so.

--first K   only the first K orbits of the set order (R2, R2b: smallest T* first). The rest is run
            by starting the command again without it.
--budget-cpu-hours X   code tests only: another budget; refused in the config's own out_root.
Resumable: finished neighbours (one JSON line each in neighbours.jsonl) are skipped; lines with
status "error" are retried. At most 4 worker processes at niceness 10 with config_replication.json;
at most 8 at niceness 5 with config_amendment3.json.
"""
from __future__ import annotations

import argparse
import collections
import json
import sys
import time

sys.dont_write_bytecode = True      # no bytecode cache beside this folder's or the frozen files
import replication_lib as rl  # noqa: E402
from replication_lib import ROOT, pl, nb, jobs

SCRIPT = "run_neighbours.py"


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("set", choices=rl.ALL_SETS)
    ap.add_argument("--config", default=None,
                    help="default: config_replication.json (R1, R2, R3), config_amendment3.json (R2b, R4)")
    ap.add_argument("--out-root", default=None)
    ap.add_argument("--workers", type=int, default=None)
    ap.add_argument("--first", type=int, default=None)
    ap.add_argument("--budget-cpu-hours", type=float, default=None,
                    help="code tests only (another output root): replaces the budget of the set")
    a = ap.parse_args()

    rcfg, cfg_path, cfg_sha = rl.load_config(a.config or rl.default_config(a.set))
    if a.set not in rcfg["sets"]:
        sys.exit(f"REFUSED: set {a.set} is not defined in {cfg_path.name}")
    niceness = rl.be_nice(int(rcfg["nice"]))
    workers = rl.n_workers(rcfg, a.workers)
    cfg = rl.effective_config(rcfg, rl.frozen_config(rcfg))
    out = rl.set_dir(a.out_root or (ROOT / rcfg["out_root"]), a.set)
    sset, prep = rl.read_set(out)
    if sset.get("config_sha256") != cfg_sha:
        sys.exit(f"REFUSED: {out}/set.json was made with another config")
    rl.open_run_folder(out, rcfg, cfg_path, cfg_sha, a.set, cfg, SCRIPT)
    if not sset["complete"]:
        print(f"WARNING: set {a.set} is not complete ({sset['n_selected']} of {sset['n_want']} orbits)", flush=True)
    o3 = cfg["o3"]
    sel = sset["selected"] if a.first is None else sset["selected"][:int(a.first)]
    expect = rl.expected_neighbours(cfg)
    jobs_of = {}
    for s in sel:
        p = prep.get(s["id"])
        if not p or p.get("status") != "ok":
            sys.exit(f"no usable prep row for {s['id']}")
        if p.get("followable") is False:
            sys.exit(f"{s['id']} is marked not followable in double precision and must not be in the set")
        jobs_of[s["id"]] = nb.make_jobs(p["orb"], o3["rho_ladder"], int(o3["n_neighbours"]),
                                        rl.run_cfg_for(cfg, s["n_periods"], s["mid"]), tag="iso")
        assert len(jobs_of[s["id"]]) == expect
    todo = [j for s in sel for j in jobs_of[s["id"]]]
    order = [s["id"] for s in sel]
    want = {j["id"] for j in todo}
    bud = rcfg["sets"][a.set].get("budget")
    if a.budget_cpu_hours is not None:
        if not bud:
            sys.exit("REFUSED: --budget-cpu-hours is for a set that has a budget in its config")
        if out.parent == (ROOT / rcfg["out_root"]).resolve():
            sys.exit("REFUSED: --budget-cpu-hours is for code tests in another output root (--out-root)")
        bud = dict(bud, cpu_hours=float(a.budget_cpu_hours), overridden_on_the_command_line=True)
    t0 = time.time()
    print(f"[{time.strftime('%H:%M:%S')}] neighbours {a.set}: {len(sel)} orbits x {expect} neighbours = {len(todo)} jobs "
          f"-> {out} (workers {workers}, nice {niceness})"
          + (f"; budget {bud['cpu_hours']:g} CPU hours" if bud else ""), flush=True)
    n_err = pl.drop_error_lines(out / "neighbours.jsonl")

    def state():
        """(rows of these orbits, ids of orbits with all their results and no error, CPU seconds of
        every row of the file)."""
        rows_ = pl.read_jsonl(out / "neighbours.jsonl")
        per = collections.Counter(r["orbit"] for r in rows_ if r["id"] in want and r.get("status") != "error")
        return rows_, {i for i in order if per.get(i, 0) == expect}, rl.neighbour_cpu_seconds(rows_)

    info = {"skipped": None, "ran": 0, "seconds": 0.0, "failed_ids": []}
    if not bud:
        info = jobs.run(rl.neighbour_work, todo, out / "neighbours.jsonl", workers=workers,
                        chunksize=int(o3["chunksize"]), log_every=200)
    else:
        est_f = out / "cost_estimate.json"
        est = json.loads(est_f.read_text())
        est_s = {o["id"]: float(o["cpu_seconds"]) for o in est["orbits"]}
        budget_s = float(bud["cpu_hours"]) * 3600.0
        batches, why = [], None
        while True:
            rows, done, spent = state()
            if len(done) == len(order):
                why = "every orbit of the list has all its neighbour results"
                break
            if spent >= budget_s:
                why = f"the budget is spent ({spent / 3600:.2f} of {budget_s / 3600:g} CPU hours)"
                break
            batch = rl.next_batch(order, done, est_s, budget_s - spent, int(bud["max_orbits_per_batch"]))
            tb = time.time()
            print(f"[{time.strftime('%H:%M:%S')}] batch {len(batches) + 1}: {len(batch)} orbits ({batch[0]} .. {batch[-1]}); "
                  f"done {len(done)} of {len(order)}; CPU spent {spent / 3600:.2f} h", flush=True)
            bi = jobs.run(rl.neighbour_work, [j for i in batch for j in jobs_of[i]], out / "neighbours.jsonl",
                          workers=workers, chunksize=int(o3["chunksize"]), log_every=400)
            info["ran"] += bi["ran"]
            info["failed_ids"] += bi["failed_ids"]
            batches.append({"orbits": batch, "ran": bi["ran"], "failed": len(bi["failed_ids"]), "wall_seconds": time.time() - tb,
                            "cpu_hours_spent_before": spent / 3600.0,
                            "estimate_cpu_hours_of_the_batch": sum(est_s[i] for i in batch) / 3600.0})
            if bi["failed_ids"] or (bi["ran"] == 0 and len(state()[1] & set(batch)) < len(batch)):
                why = "a batch had failed jobs"
                break
        rows, done, spent = state()
        # the measured orbits are a prefix of the set order unless something failed
        measured = [i for i in order if i in done]
        first_missing = next((k for k, i in enumerate(order) if i not in done), len(order))
        budget_info = {"set": a.set, "budget_cpu_hours": float(bud["cpu_hours"]),
                       "overridden_on_the_command_line": bool(bud.get("overridden_on_the_command_line", False)),
                       "estimate_cpu_hours_all_orbits": est["cpu_hours_total"],
                       "estimate_exceeds_budget": bool(est["cpu_hours_total"] > float(bud["cpu_hours"])),
                       "cpu_hours_spent": spent / 3600.0, "ended_because": why,
                       "stopped_by_budget": bool(len(done) < len(order) and spent >= budget_s),
                       "order": "the set order: increasing T* (ties by id)", "first": a.first,
                       "orbits_in_the_list": len(order), "orbits_measured": measured,
                       "n_orbits_measured": len(measured),
                       "orbits_not_measured": [i for i in order if i not in done],
                       "measured_orbits_are_the_first_of_the_order": bool(len(measured) == first_missing),
                       "written": time.strftime("%Y-%m-%d %H:%M:%S")}
        if a.first is None:            # the record of the whole set; a --first start does not replace it
            pl.write_json(out / "budget.json", budget_info)
        info["budget"] = {k: v for k, v in budget_info.items() if k not in ("orbits_measured", "orbits_not_measured")}
        info["batches"] = batches
        print(f"[{time.strftime('%H:%M:%S')}] ended because {why}; {len(measured)} of {len(order)} orbits measured; "
              f"CPU spent {spent / 3600:.2f} h of {budget_s / 3600:g}", flush=True)
    info["retried_errors"] = n_err
    rows = pl.read_jsonl(out / "neighbours.jsonl")
    mine = [r for r in rows if r["id"] in want]
    info["orbits"] = len(sel)
    info["first"] = a.first
    info["results_for_these_orbits"] = len(mine)
    info["status_counts"] = dict(collections.Counter(r.get("status") for r in mine))
    info["cpu_seconds_these_orbits"] = rl.neighbour_cpu_seconds(mine)
    rl.log_stage(out, SCRIPT, "neighbours", t0, info)
    print(f"[{time.strftime('%H:%M:%S')}] done in {time.time() - t0:.0f} s; status counts {info['status_counts']}; "
          f"CPU of these neighbours {info['cpu_seconds_these_orbits'] / 3600:.2f} h", flush=True)
    print(f"RESUME SUMMARY neighbours {a.set}: jobs run now {info['ran']}, already done and skipped "
          f"{len(want & {r['id'] for r in rows}) - info['ran']}, failed {len(info['failed_ids'])}", flush=True)
    if info["failed_ids"] or info["status_counts"].get("error"):
        sys.exit("some jobs failed or ended with status 'error'; start the same command again to retry them")

if __name__ == "__main__":
    main()
