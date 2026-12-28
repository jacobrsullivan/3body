"""Round 4, experiment 133: the prediction dry run on pilot orbits (LOGBOOK.md entry 25, decision
8; first lock, sections 8.2 and 12): the prediction code is run on each pilot orbit INSIDE A
WORKER THAT DISCARDS EVERY RADIUS. Only "ran" or the error text, and the CPU seconds, leave the
worker. Precedent: experiment 114.

STATUS ON 27 DECEMBER 2026: DEVELOPMENT PHASE of round 4, before the round-4 freeze. Run on
development orbits only so far (rehearsal).

    .env/bin/python -B experiments/133_round4_pilot/p4_predict_dryrun.py --family N1 --workers 4
    (also N2, N3; the same lock guard as the pilot runner; only orbits of the pilot selection)

What the worker does for one orbit, and what it returns
    1. the frozen label worker and the frozen preparation worker of experiment 080
       (run_regular_test.label_work, prep_work), unchanged and NOT blinded: the twist matrix that
       the rule library needs is formed here;
    2. for an orbit that the frozen labeller calls linearly stable and whose twist status is "ok":
       K and m by the three calculations of the round-3 pipeline (r3_predict.primitive), then
       experiments/132_round4_rule/r4_rule.predict(orb, twist, K, m);
    3. everything is deleted inside the worker. The worker returns {"id", "outcome", "cpu_seconds",
       "what_this_is"} and nothing else. "outcome" is one of
           "ran"                                    the library returned
           "not called: <reason>"                   linearly unstable orbit, or twist status not "ok"
                                                    (both are known from the stored label rows)
           "error: <text of the exception>"         the preparation or the library raised
       No radius, no flag of the rule, no abstention code and no twist quantity is returned,
       printed or stored. Whether the library abstained is not returned either.

Output: prediction_dryrun.jsonl (one line per orbit) and prediction_dryrun_summary.json in the
family folder. With --rehearsal-dev the same on the development stand-in family.
"""
from __future__ import annotations

import argparse
import json
import sys
import time

import p4_lib as PL

SCRIPT = "p4_predict_dryrun.py"
EXECUTED = [PL.HERE / n for n in ("p4_lib.py", "p4_predict_dryrun.py")]
RETURNED_KEYS = ("id", "outcome", "cpu_seconds", "what_this_is")


def predict_discard(item):
    """One orbit: prediction with every radius discarded here. See the module text."""
    import math
    t0 = time.process_time()
    rid = item["rec"]["id"]
    outcome = None
    try:
        for p in (PL.DIR132,):
            if str(p) not in sys.path:
                sys.path.insert(0, str(p))
        import run_regular_test as rrt
        import r3_predict as P3
        import r4_rule as R
        cfg = PL.frozen_config()
        slim = rrt.slim_rec(item["rec"])
        lab = rrt.label_work({"id": rid, "rec": slim, "cfg": cfg["labels"]})
        margin = lab.get("margin")
        s_bin = int(margin is not None and math.isfinite(margin) and margin > 0)
        prep = rrt.prep_work({"id": rid, "rec": slim, "cfg": cfg, "S_bin": s_bin})
        if prep.get("status") != "ok":
            raise RuntimeError("frozen preparation: " + str(prep.get("error")))
        tw = prep.get("twist") or {}
        if lab.get("verdict") != "stable":
            outcome = "not called: the frozen labeller does not call the orbit linearly stable"
        elif tw.get("status") != "ok":
            outcome = "not called: the twist status of the frozen preparation is not 'ok'"
        else:
            omega = [float(x) for x in tw["omega"]]
            pr = P3.primitive(prep["orb"], omega)
            K, m = (pr["K"], (pr["m_1"], pr["m_2"])) if pr["km_agree"] else (None, None)
            result = R.predict(prep["orb"], {k: tw[k] for k in ("status", "omega", "sigma", "tau", "action_unit")}, K, m)
            del result, pr, omega
            outcome = "ran"
        del prep, tw, lab
    except Exception as exc:  # noqa: BLE001
        outcome = "error: " + repr(exc)[:300]
    return {"id": rid, "outcome": outcome, "cpu_seconds": time.process_time() - t0, "what_this_is": item.get("what_this_is")}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Round 4: prediction dry run on pilot orbits, radii discarded (experiment 133)")
    ap.add_argument("--family", default=None, help="N1, N2 or N3 (rehearsal: DEV)")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--rehearsal-dev", action="store_true")
    ap.add_argument("--rehearsal-selection", default=None)
    ap.add_argument("--out", default=None, help="rehearsal only: another output folder")
    a = ap.parse_args(argv)
    mode = PL.Mode(a.rehearsal_dev, a.out)
    workers = PL.n_workers(a.workers)
    family = a.family or (PL.REHEARSAL_FAMILY if mode.rehearsal else None)
    if family is None:
        raise SystemExit("REFUSED: --family N1, N2 or N3 is needed")
    if not mode.rehearsal:
        guard = PL.guard(mode, EXECUTED)
    fam = PL.family_of(mode, family, a.rehearsal_selection)
    ids = [o["id"] for o in fam["orbits"]]
    if mode.rehearsal:
        guard = PL.guard(mode, EXECUTED, ids)
    PL.refuse_unselected(fam, ids)
    from rfi import jobs
    path = mode.path(family, "prediction_dryrun.jsonl")
    PL.drop_unusable_lines(path, bad=lambda r: str(r.get("outcome", "")).startswith("error"))
    items = [{"id": o["id"], "rec": o["record"], "what_this_is": mode.words()} for o in fam["orbits"]]
    t0 = time.time()
    print(("REHEARSAL ON DEVELOPMENT ORBITS: " if mode.rehearsal else "ROUND 4 PILOT ORBITS: ")
          + f"prediction dry run, family {family}, {len(items)} orbits; every radius is discarded inside the worker", flush=True)
    info = jobs.run(predict_discard, items, path, workers=min(workers, len(items)), log_every=4)
    rows = {r["id"]: r for r in PL.read_jsonl(path)}
    extra = sorted({k for r in rows.values() for k in r} - set(RETURNED_KEYS))
    if extra:
        raise SystemExit(f"the dry-run file holds fields beyond {RETURNED_KEYS}: {extra}")
    kinds = {}
    for o in fam["orbits"]:
        r = rows.get(o["id"])
        k = "no line" if r is None else r["outcome"].split(":")[0]
        kinds[k] = kinds.get(k, 0) + 1
    cpu = [r["cpu_seconds"] for r in rows.values() if r["outcome"] == "ran"]
    summary = {"script": SCRIPT, "written": PL.utc_now(), "family": family, "guard": guard, "orbits": len(items),
               "outcomes": kinds, "errors": {i: r["outcome"] for i, r in rows.items() if r["outcome"].startswith("error")},
               "cpu_seconds_per_orbit_that_ran": {"n": len(cpu), "mean": (sum(cpu) / len(cpu)) if cpu else None,
                                                  "largest": max(cpu) if cpu else None},
               "cpu_seconds_include": "the frozen label, the frozen preparation, K and m, and the rule library",
               "wall_seconds": time.time() - t0, "ran_now": info["ran"], "kept_from_before": info["skipped"],
               "what_left_the_worker": list(RETURNED_KEYS)}
    PL.write_json(mode.path(family, "prediction_dryrun_summary.json"), mode.stamp(summary))
    print(json.dumps(PL.jsonable({k: v for k, v in summary.items() if k != "guard"}), indent=1))
    return 0 if not summary["errors"] and "no line" not in kinds else 3


if __name__ == "__main__":
    sys.exit(main())
