"""Round 4, experiment 133: the pilot runner.

STATUS ON 27 DECEMBER 2026: DEVELOPMENT PHASE of round 4, before the round-4 freeze. Nothing here
is frozen; nothing here is a test result. Run on development orbits only so far (rehearsal).

Two entry points (from the campaign folder, PYTHONDONTWRITEBYTECODE=1 exported):

    .env/bin/python -B experiments/133_round4_pilot/p4_run.py gate --workers 8
        the two gate orbits of N1 only: preparation, 768 neighbour runs with label A and label B,
        192 runs again at integrator tolerance 1e-15. Then p4_gate.py decides the gate.

    .env/bin/python -B experiments/133_round4_pilot/p4_run.py pilot --family N1 --workers 8
    .env/bin/python -B experiments/133_round4_pilot/p4_run.py pilot --family N2 --workers 8
    .env/bin/python -B experiments/133_round4_pilot/p4_run.py pilot --family N3 --workers 8
        the remaining pilots. Refused until p4_gate.py has written the gate result; the rest of N1
        is run only if the gate is met (if it is not, set N1 is not run and its pilot ends there).

What the runner refuses
    - to start unless the lock guard holds (p4_lib.lock_guard): the SHA-256 of
      PREPILOT_LOCK_ROUND4.md as it is now stands in LOGBOOK.md, it is not the first lock, and the
      lock covers the code that runs;
    - any orbit id that is not in the pilot selection of experiment 131 (read at run time);
    - a family without a pilot (K, U4), and any id of a test list;
    - a folder that was started under another lock, another selection or other code.
    With --rehearsal-dev the lock guard is not applied, the orbits are the development orbits of
    rehearsal_dev_selection.json, any orbit id that begins with r4 is refused, and every file name
    and every record says "rehearsal on development orbits".

Stages of one entry point, in this order: prep (blind quantities of each orbit), main (the pilot
ladder of 24 rungs from 1e-06 to 0.562, 16 neighbours per rung, 2,000 periods; one JSON line per
neighbour), recheck (every neighbour whose index is a multiple of 4, again at tolerance 1e-15).

Resume: start the same command again. Lines cut by an interruption and records with status
"error" are removed and those jobs run again; every other finished job is kept (the job id is the
key). journal.jsonl holds one line per start and per end of a stage; stage_log.jsonl one line per
ended stage with its start and end times.
"""
from __future__ import annotations

import argparse
import collections
import json
import os
import platform
import sys
import time

import p4_lib as PL

SCRIPT = "p4_run.py"
EXECUTED = [PL.HERE / n for n in ("p4_lib.py", "p4_worker.py", "p4_run.py")]
FILES = {"prep": "prep.jsonl", "main": "neighbours.jsonl", "recheck": "recheck_tol.jsonl"}
TAGS = {"main": "pilot", "recheck": "tol"}


# ---------------------------------------------------------------------------------------------
def run_lost_jobs_apart(func, lost, path, workers, log_every=500):
    """Copy of experiments/110_round3_test/r3_run.run_lost_jobs_apart: jobs that the frozen job
    runner handed back as lost are run again in pieces that are halved until a piece runs clean or
    holds one job, so that a job which ends its worker process loses only itself."""
    from rfi import jobs
    pieces, still = [list(lost)], []
    while pieces:
        piece = pieces.pop(0)
        bad = set(jobs.run(func, piece, path, workers=max(1, min(int(workers), len(piece))), log_every=log_every)["failed_ids"])
        rest = [j for j in piece if j["id"] in bad]
        if len(rest) <= 1:
            still += [j["id"] for j in rest]
        else:
            pieces += [rest[:len(rest) // 2], rest[len(rest) // 2:]]
    return still


def run_jobs(func, todo, path, workers, log_every=500):
    """The frozen job runner rfi.jobs.run (resume by job id), then the lost jobs in pieces."""
    from rfi import jobs
    n_dropped = PL.drop_unusable_lines(path)
    info = jobs.run(func, todo, path, workers=workers, log_every=log_every)
    n_lost = len(info["failed_ids"])
    if n_lost:
        lost = set(info["failed_ids"])
        print(f"  {n_lost} jobs were handed back as lost (a worker process ended, or a job raised); they are run again in pieces",
              flush=True)
        still = run_lost_jobs_apart(func, [j for j in todo if j["id"] in lost], path, workers, log_every)
        info = dict(info, ran=info["ran"] + n_lost - len(still), failed_ids=still)
    info["error_lines_removed_before_the_start"] = n_dropped
    info["lost_and_run_again_in_pieces"] = n_lost
    return info


def be_nice(level):
    try:
        cur = os.nice(0)
        if cur < level:
            os.nice(level - cur)
        return os.nice(0)
    except OSError:
        return None


# ---------------------------------------------------------------------------------------------
def open_folder(mode, fam, plan, guard_info, entry_point):
    """config_used.json and plan.json of the family folder; refuse a folder started under another
    lock, selection, plan or code."""
    family = fam["family"]
    mode.fam_dir(family).mkdir(parents=True, exist_ok=True)
    code = {f.name: PL.sha256(f) for f in EXECUTED}
    used = {"family": family, "mode": mode.name, "guard": guard_info, "sources": fam["sources"], "plan": plan,
            "frozen_config_sha256": PL.FROZEN_CONFIG_SHA256, "label_v2_sha256": PL.LABEL_V2_SHA256, "code_sha256": code,
            "python": sys.version.split()[0], "platform": platform.platform(),
            "unseal_variable_set": bool(os.environ.get("RFI_UNSEAL_LOCKBOX"))}
    f = mode.path(family, "config_used.json")
    if f.exists():
        old = json.loads(f.read_text())
        for key, what in (("code_sha256", "other code"), ("sources", "another selection or list"), ("plan", "another plan")):
            if old.get(key) != PL.jsonable(used[key]):
                raise SystemExit(f"REFUSED: {mode.fam_dir(family)} was started with {what}. Records of two kinds are not "
                                 "mixed; use a new output folder (a pilot has one folder: ask the coordinator). "
                                 "Nothing was computed.")
        if (old.get("guard") or {}).get("lock_sha256") != guard_info.get("lock_sha256"):
            raise SystemExit(f"REFUSED: {mode.fam_dir(family)} was started under another pre-pilot lock. Nothing was computed.")
    PL.write_json(f, mode.stamp(used))
    pl = {"family": family, "gate_orbits": fam["gate_orbits"], "label_b": fam["label_b"], "plan": plan,
          "orbits": [{k: o[k] for k in ("id", "role", "group", "walk_position", "closed_by_preparation", "label_b_n",
                                        "revolutions_per_period")} for o in fam["orbits"]]}
    PL.write_json(mode.path(family, "plan.json"), mode.stamp(pl))
    return used


def prep_rows(mode, family):
    return {r["id"]: r for r in PL.read_jsonl(mode.path(family, FILES["prep"])) if r.get("status") == "ok"}


def verdict_wanted(o):
    """The frozen labeller's code word that the selection group of a pilot orbit needs."""
    return "unstable" if o["role"] == "unstable" else "stable"


def usable_orbits(orbits, prep):
    """(usable, left_out): `usable` are the orbits whose neighbours are run, those with a
    preparation row of status "ok" (the state used closes to the bound) whose verdict of the
    frozen labeller is that of the selection group; `left_out` are the ids of the others. An
    orbit that is left out is reported and the selection is not changed (README section 7,
    reading 20; design 3.1, "How a pilot is run"). Its planned neighbours have no record, which
    the gate, the ladder rule and the cost rules read as they read any missing record.
    Added 27 December 2026 by the agent `lock-repair`: until then stage_neighbours took every
    orbit with a row of status "ok", so that the neighbours of an orbit whose verdict was not
    that of its group would have been run, against the text of the lock."""
    usable = [o for o in orbits if o["id"] in prep and prep[o["id"]].get("verdict") == verdict_wanted(o)]
    kept = {o["id"] for o in usable}
    return usable, [o["id"] for o in orbits if o["id"] not in kept]


def stage_prep(mode, fam, orbits, workers):
    import p4_worker as PW
    family = fam["family"]
    path = mode.path(family, FILES["prep"])
    items = [{"id": o["id"], "rec": o["record"], "role": o["role"], "group": o["group"], "what_this_is": mode.words()}
             for o in orbits]
    info = run_jobs(PW.prep_pilot, items, path, min(workers, max(1, len(items))), log_every=4)
    rows = {r["id"]: r for r in PL.read_jsonl(path)}
    bad = []
    for o in orbits:
        r = rows.get(o["id"])
        if r is None or r.get("status") != "ok":
            bad.append({"id": o["id"], "why": (r or {}).get("error", "no preparation row")})
            continue
        want = verdict_wanted(o)
        if r.get("verdict") != want:
            bad.append({"id": o["id"], "why": f"the frozen labeller says {r.get('verdict')!r}; the selection group "
                                              f"{o['group']!r} needs {want!r} (the labeller's code words)"})
    return {"orbits": len(orbits), "ran_now": info["ran"], "kept_from_before": info["skipped"],
            "orbits_without_a_usable_preparation": bad, "cpu_seconds": float(sum(rows[o["id"]].get("cpu_prep", 0.0)
                                                                                 for o in orbits if o["id"] in rows))}


def make_jobs(mode, fam, orbits, prep, plan, stage):
    """The neighbour jobs of a stage, by the frozen rfi.neighbourhood.make_jobs: neighbour k of
    rung number j of an orbit is fixed by (base seed 20261224, orbit id, j, k); j is the position
    of the rung in the ladder of the plan, counted from 0 at the smallest rung."""
    from rfi import neighbourhood as nb
    frozen = PL.frozen_config()
    over = {"tol": float(plan["recheck_tol"])} if stage == "recheck" else {}
    cfg = PL.run_cfg(frozen, plan["n_periods"], plan["mid_periods"], **over)
    missing = set(nb.DEFAULT_CONFIG) - set(cfg)
    if missing:
        raise SystemExit(f"the frozen run settings lack {sorted(missing)}: no value of the neighbour run may be left to a default")
    todo, expect = [], {}
    for o in orbits:
        p = prep[o["id"]]
        js = nb.make_jobs(p["orb"], plan["ladder"], int(plan["n_neighbours"]), cfg, tag=TAGS[stage])
        if stage == "recheck":
            js = [j for j in js if j["k"] % int(plan["recheck_step"]) == 0]
        for j in js:
            j["mu"] = float(p["mu"])
            j["pilot"] = {"family": fam["family"], "role": o["role"], "what_this_is": mode.words(),
                          "label_b_n": o["label_b_n"] if (stage == "main" and fam["label_b"]) else None,
                          "revolutions_per_period": o["revolutions_per_period"]}
        expect[o["id"]] = len(js)
        todo += js
    return todo, expect


def stage_neighbours(mode, fam, orbits, plan, workers, stage):
    import p4_worker as PW
    family = fam["family"]
    prep = prep_rows(mode, family)
    usable, left_out = usable_orbits(orbits, prep)
    todo, expect = make_jobs(mode, fam, usable, prep, plan, stage)
    path = mode.path(family, FILES[stage])
    print(f"[{PL.utc_now()}] {family} {stage}: {len(usable)} orbits, {len(todo)} jobs -> {path.name} (workers {workers})", flush=True)
    info = run_jobs(PW.neighbour_pilot, todo, path, workers)
    want = {j["id"]: j for j in todo}
    rows = PL.records_by_id(path)
    per = collections.defaultdict(collections.Counter)
    status = collections.Counter()
    unusable = []
    for jid, job in want.items():
        r = rows.get(jid)
        oid = job["orb"]["id"]
        c = per[oid]
        c["planned"] += 1
        if r is None:
            unusable.append(jid)
            continue
        c["records"] += 1
        status[str(r.get("status"))] += 1
        for k in ("cpu_total", "cpu_frozen_worker", "cpu_seconds"):
            c[k] += float(r.get(k) or 0.0)
        c["cpu_label_b"] += float((r.get("label_b") or {}).get("cpu_label_b") or 0.0)
        c["second_runs"] += bool((r.get("label_b") or {}).get("second_run"))
        if r.get("status") == "error" or r.get("linear_error") or PL.missing_label_fields(r, plan["n_periods"]):
            unusable.append(jid)
    tot = collections.Counter()
    for c in per.values():
        tot.update(c)
    summary = {"stage": stage, "orbits": len(usable), "orbits_left_out_without_preparation": left_out,
               "jobs_planned": len(todo), "ran_now": info["ran"], "kept_from_before": info["skipped"],
               "jobs_without_a_usable_record": len(unusable), "first_such_jobs": unusable[:8],
               "error_lines_removed_before_the_start": info["error_lines_removed_before_the_start"],
               "lost_and_run_again_in_pieces": info["lost_and_run_again_in_pieces"],
               "end_reasons": dict(status),
               "cpu_seconds_frozen_worker_sum": float(tot["cpu_total"]),
               "cpu_seconds_frozen_worker_mean_per_run": float(tot["cpu_total"] / max(1, tot["records"])),
               "cpu_seconds_label_b_sum": float(tot["cpu_label_b"]), "second_runs_for_label_b": int(tot["second_runs"]),
               "cpu_seconds_all_sum": float(tot["cpu_seconds"]),
               "per_orbit": {o: {k: (float(v) if k.startswith("cpu") else int(v)) for k, v in c.items()} for o, c in per.items()}}
    return summary


# ---------------------------------------------------------------------------------------------
def gate_state(mode):
    """(exists, met) of the gate result that p4_gate.py wrote for the gate family of the mode."""
    fam = PL.REHEARSAL_FAMILY if mode.rehearsal else "N1"
    f = mode.path(fam, "gate_result.json")
    if not f.exists():
        return False, None
    return True, bool(json.loads(f.read_text()).get("gate_met"))


def main(argv=None):
    ap = argparse.ArgumentParser(description="Round 4 pilot runner (experiment 133)")
    ap.add_argument("entry", choices=("gate", "pilot"))
    ap.add_argument("--family", default=None, help="pilot: N1, N2 or N3 (rehearsal: DEV)")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--stage", choices=("prep", "main", "recheck", "all"), default="all")
    ap.add_argument("--rehearsal-dev", action="store_true",
                    help="rehearsal on development orbits: no lock guard; any orbit id that begins with r4 is refused")
    ap.add_argument("--rehearsal-reduced", action="store_true", help="rehearsal only: the small plan of the tests")
    ap.add_argument("--rehearsal-selection", default=None, help="rehearsal only: another selection file")
    ap.add_argument("--out", default=None, help="rehearsal only: another output folder")
    ap.add_argument("--nice", type=int, default=5)
    a = ap.parse_args(argv)

    mode = PL.Mode(a.rehearsal_dev, a.out)
    if not mode.rehearsal and (a.rehearsal_reduced or a.rehearsal_selection or a.out):
        raise SystemExit("REFUSED: --rehearsal-reduced, --rehearsal-selection and --out belong to --rehearsal-dev")
    workers = PL.n_workers(a.workers)
    if a.entry == "gate":
        family = PL.REHEARSAL_FAMILY if mode.rehearsal else "N1"
        if a.family not in (None, family):
            raise SystemExit(f"REFUSED: the gate is run on the two gate orbits of {family} only")
    else:
        family = a.family or (PL.REHEARSAL_FAMILY if mode.rehearsal else None)
        if family is None:
            raise SystemExit("REFUSED: entry point 'pilot' needs --family N1, N2 or N3")
    plan = PL.reduced_rehearsal_plan() if a.rehearsal_reduced else PL.registered_plan()

    # 1. the guard, before anything of a pilot orbit is read or computed
    if not mode.rehearsal:
        guard_info = PL.guard(mode, EXECUTED)
    fam = PL.family_of(mode, family, a.rehearsal_selection)
    ids_all = [o["id"] for o in fam["orbits"]]
    if mode.rehearsal:
        guard_info = PL.guard(mode, EXECUTED, ids_all)
    if a.entry == "gate":
        ids = list(fam["gate_orbits"])
        if len(ids) != PL.N_GATE_ORBITS:
            raise SystemExit(f"REFUSED: the selection gives {len(ids)} gate orbits, not {PL.N_GATE_ORBITS}")
    else:
        exists, met = gate_state(mode)
        if not exists:
            raise SystemExit("REFUSED: the gate result does not exist. The two gate orbits of N1 run first (p4_run.py gate), "
                             "then p4_gate.py decides the gate; the remaining pilots start after that. Nothing was computed.")
        if family in ("N1",) and not met:
            raise SystemExit("REFUSED: the gate is not met, so set N1 is not run and the pilot of N1 ends with its two gate "
                             "orbits (first lock, section 8.3). Nothing was computed.")
        ids = ids_all
    PL.refuse_unselected(fam, ids)
    orbits = [o for o in fam["orbits"] if o["id"] in set(ids)]

    nice = be_nice(a.nice)
    open_folder(mode, fam, plan, guard_info, a.entry)
    head = ("REHEARSAL ON DEVELOPMENT ORBITS (no orbit of a round-4 family; nothing here is a pilot or a test result)"
            if mode.rehearsal else f"ROUND 4 PILOT (lock {guard_info['lock_sha256'][:16]}... stands in LOGBOOK.md)")
    print(f"{head}: entry point {a.entry}, family {family}, {len(orbits)} orbits, plan {len(plan['ladder'])} rungs x "
          f"{plan['n_neighbours']} neighbours x {plan['n_periods']} periods", flush=True)
    stages = ("prep", "main", "recheck") if a.stage == "all" else (a.stage,)
    exit_code = 0
    for stage in stages:
        open_starts = [e for e in PL.read_jsonl(mode.path(family, "journal.jsonl"))
                       if e.get("stage") == stage and e.get("entry_point") == a.entry]
        n_start = sum(e.get("event") == "start" for e in open_starts)
        n_end = sum(e.get("event") == "end" for e in open_starts)
        PL.journal(mode, family, {"event": "start", "entry_point": a.entry, "stage": stage, "workers": workers, "nice": nice,
                                  "orbits": ids, "earlier_starts_of_this_stage": n_start, "earlier_ends_of_this_stage": n_end,
                                  "resumes_a_start_without_an_end": bool(n_start > n_end),
                                  "lock_sha256": guard_info.get("lock_sha256"), "script": SCRIPT})
        t0 = time.time()
        if stage == "prep":
            info = stage_prep(mode, fam, orbits, workers)
            bad = len(info["orbits_without_a_usable_preparation"])
        else:
            info = stage_neighbours(mode, fam, orbits, plan, workers, stage)
            bad = info["jobs_without_a_usable_record"] + len(info["orbits_left_out_without_preparation"])
        info["ended_with_jobs_that_lack_a_usable_record"] = bool(bad)
        PL.stage_log(mode, family, a.entry, stage, t0, info, workers)
        PL.journal(mode, family, {"event": "end", "entry_point": a.entry, "stage": stage, "wall_seconds": time.time() - t0,
                                  "ended_with_jobs_that_lack_a_usable_record": bool(bad), "script": SCRIPT})
        short = {k: v for k, v in info.items() if k != "per_orbit"}
        print(f"[{PL.utc_now()}] {family} {stage} ENDED: {json.dumps(PL.jsonable(short))}", flush=True)
        if bad:
            exit_code = 3
            if stage == "prep":
                print("An orbit of the selection has no usable preparation; its neighbours are not run. This is reported, "
                      "not repaired: the selection is not changed by the runner.", flush=True)
    if exit_code:
        print("Some jobs lack a usable record. Start the same command again: lost jobs and jobs with status 'error' are run "
              "again; finished jobs are kept.", flush=True)
    else:
        nxt = ("p4_gate.py" if a.entry == "gate" else "p4_gate.py --part b16 (N1), then p4_ladder.py and p4_cost.py")
        print(f"All stages of this entry point ended with a usable record for every planned job. Next: {nxt}.", flush=True)
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
