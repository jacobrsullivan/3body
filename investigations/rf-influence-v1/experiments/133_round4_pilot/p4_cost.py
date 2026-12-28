"""Round 4, experiment 133: the cost projection of the test and the order of cuts (first lock,
section 10; LOGBOOK.md entry 26, decision 12). Reads CPU time and counts only. Purely mechanical.

STATUS ON 27 DECEMBER 2026: DEVELOPMENT PHASE of round 4, before the round-4 freeze. Run on
development orbits only so far (rehearsal).

    .env/bin/python -B experiments/133_round4_pilot/p4_cost.py              (after p4_ladder.py)
    options: --orbits-n1 72 --orbits-n2 84 --orbits-n3 80   the orbits that the walk of each set takes by the
             stored labels (defaults: the numbers of section 10 of the FIRST lock; give the numbers of the rebuilt lock
             if they differ)

The projection, in CPU hours (the formula of the lock):
    c_F     mean CPU seconds of a pilot run of family F at 2,000 periods on the rungs of its test
            ladder: all main pilot runs of the family on those rungs (every pilot orbit measured,
            linearly unstable ones included; runs that end early included). The CPU seconds of a
            run are those of the frozen worker (field cpu_total: integration, indicators, the
            linear excursion of label A); the second run for label B and the re-check runs are
            not in it, because a test run makes neither a label B nor counts the re-check here.
    R_F     number of rungs of the test ladder of F (p4_ladder.py);  n_F  orbits measured.
    main_F  = n_F x R_F x 32 x c_F / 3,600 for N1, N2, N3;  main_K = 3;  main_U4 = 6.5
    recheck = 0.13 x (the sum of the five main terms)
    long_F  = (orbits of the horizon list of F) x 6 x 32 x c_F x 16 x 1.3 / 3,600 for N2 and N3
              (24 orbits each), and x 4 x 1.3 in place of x 16 x 1.3 for N1 (8 orbits)
    stage 1 and second code = 5
    projection = the sum of all terms.
Ceiling: 240 CPU hours (LOGBOOK.md entry 28, decision 1, in place of the 200 of entry 26,
decision 5; the constant is CEILING_CPU_HOURS of this file). If the projection is above 240, the
cuts are applied one at a time, in this order, and the projection is formed again after each,
until it is at or below 240 or the five cuts are spent:
    1  the horizon list of N1 (long_N1 = 0)
    2  control U4 (main_U4 = 0, and with it its share of the re-check)
    3  the horizon lists of N2 and N3 from 24 to 16 orbits each
    4  the quota of N1 from 64 to 48 (n_N1 smaller by 16)
    5  the quota of N3 from 64 to 48 (n_N3 smaller by 16)
A cut changes the term it concerns and nothing else (the re-check is always 0.13 times the sum of
the main terms as they then stand).

If the gate is not met, set N1 is not run: main_N1 and long_N1 are 0 from the start, and cuts 1
and 4 then change nothing.

Output: cost_result.json and COST_RESULT.md in the output folder of the mode. With
--rehearsal-dev the one development stand-in family is put in the place of N1, N2 and N3; the
numbers then say nothing about the test.
"""
from __future__ import annotations

import argparse
import copy
import json
import sys

import p4_lib as PL

SCRIPT = "p4_cost.py"
EXECUTED = [PL.HERE / n for n in ("p4_lib.py", "p4_cost.py")]
#: The ceiling, in CPU hours: 240, by LOGBOOK.md entry 28, decision 1 (27 December 2026), in place of
#: the 200 that entry 26, decision 5, had accepted (240 is 1.2 x 196.2, rounded up to the next 10).
#: It is set here and not in p4_lib.COST: p4_lib.py is one of the three files that a pilot run
#: executes and is left as the rehearsal on development orbits recorded it. The entry
#: `ceiling_cpu_hours` of p4_lib.COST still holds 200.0; no code reads it, and this file replaces it.
CEILING_CPU_HOURS = 240.0
C = dict(PL.COST, ceiling_cpu_hours=CEILING_CPU_HOURS)


def terms_of(state):
    """Every term of the projection, in CPU hours, for one state of the plan.
    state: {"c": {F: seconds}, "rungs": {F: R_F}, "orbits": {F: n_F}, "horizon": {F: orbits of the horizon list},
            "main_K": hours, "main_U4": hours, "run": {F: bool}}."""
    t = {}
    for F in ("N1", "N2", "N3"):
        on = state["run"][F]
        t[f"main_{F}"] = (state["orbits"][F] * state["rungs"][F] * C["neighbours_per_rung_test"] * state["c"][F] / 3600.0) if on else 0.0
        factor = C["long_factor_N1"] if F == "N1" else C["long_factor_N2_N3"]
        t[f"long_{F}"] = (state["horizon"][F] * C["long_rungs"] * C["neighbours_per_rung_test"] * state["c"][F] * factor / 3600.0) if on else 0.0
    t["main_K"] = state["main_K"]
    t["main_U4"] = state["main_U4"]
    t["recheck"] = C["recheck_factor"] * sum(t[k] for k in ("main_N1", "main_N2", "main_N3", "main_K", "main_U4"))
    t["stage1_and_second_code"] = C["stage1_and_second_code_cpu_hours"]
    t["projection"] = sum(v for k, v in t.items())
    return t


def apply_cut(state, i):
    """State after cut i (1 to 5). A cut changes the term it concerns and nothing else."""
    s = copy.deepcopy(state)
    if i == 1:
        s["horizon"]["N1"] = 0
    elif i == 2:
        s["main_U4"] = 0.0
    elif i == 3:
        s["horizon"]["N2"] = min(s["horizon"]["N2"], C["horizon_list_orbits_after_cut_3"])
        s["horizon"]["N3"] = min(s["horizon"]["N3"], C["horizon_list_orbits_after_cut_3"])
    elif i == 4:
        s["orbits"]["N1"] = s["orbits"]["N1"] - C["orbits_fewer_after_a_quota_cut"]
    elif i == 5:
        s["orbits"]["N3"] = s["orbits"]["N3"] - C["orbits_fewer_after_a_quota_cut"]
    else:
        raise ValueError(i)
    return s


def project(c, rungs, orbits, run=None, ceiling=None):
    """The projection and the cuts that the rule triggers.
    c, rungs, orbits: {F: value} for N1, N2, N3. run: {F: bool} (default all True).
    Returns {"steps": [{cuts_applied, terms}], "cuts_triggered": [...], "final": terms, ...}."""
    ceiling = C["ceiling_cpu_hours"] if ceiling is None else float(ceiling)
    state = {"c": {F: float(c[F]) for F in ("N1", "N2", "N3")}, "rungs": {F: int(rungs[F]) for F in ("N1", "N2", "N3")},
             "orbits": {F: int(orbits[F]) for F in ("N1", "N2", "N3")}, "horizon": dict(C["horizon_list_orbits"]),
             "main_K": C["main_K_cpu_hours"], "main_U4": C["main_U4_cpu_hours"],
             "run": {F: True for F in ("N1", "N2", "N3")} if run is None else dict(run)}
    steps = [{"cuts_applied": [], "terms": terms_of(state)}]
    cuts = []
    for i in range(1, 6):
        if steps[-1]["terms"]["projection"] <= ceiling:
            break
        state = apply_cut(state, i)
        cuts.append(i)
        steps.append({"cuts_applied": list(cuts), "terms": terms_of(state)})
    final = steps[-1]["terms"]
    return {"ceiling_cpu_hours": ceiling, "steps": steps, "cuts_triggered": cuts,
            "cuts_triggered_in_words": [C["cuts"][i - 1] for i in cuts], "final": final,
            "projection_before_any_cut": steps[0]["terms"]["projection"], "projection_after_the_cuts": final["projection"],
            "at_or_below_the_ceiling": bool(final["projection"] <= ceiling),
            "state_after_the_cuts": {"orbits": state["orbits"], "horizon_list_orbits": state["horizon"], "main_U4": state["main_U4"]}}


def mean_cpu(mode, family, test_ladder):
    """c_F and the counts behind it: every main pilot record of the family on a rung of the test
    ladder."""
    plan_file = json.loads(mode.path(family, "plan.json").read_text())
    pl = plan_file["plan"]
    want = {j for o in plan_file["orbits"] for j in PL.planned_ids(o["id"], "pilot", pl["ladder"], pl["n_neighbours"])}
    on = set(float(g) for g in test_ladder)
    recs = [r for jid, r in PL.records_by_id(mode.path(family, "neighbours.jsonl")).items()
            if jid in want and float(r["rho"]) in on and r.get("status") != "error"]
    planned = sum(1 for o in plan_file["orbits"] for j, rho in enumerate(pl["ladder"]) if float(rho) in on) * int(pl["n_neighbours"])
    if not recs:
        raise SystemExit(f"no pilot record of {family} on a rung of its test ladder")
    cpu = [float(r["cpu_total"]) for r in recs]
    b = [float((r.get("label_b") or {}).get("cpu_label_b") or 0.0) for r in recs]
    return {"family": family, "runs": len(recs), "runs_planned_on_these_rungs": planned, "mean_cpu_seconds": sum(cpu) / len(cpu),
            "sum_cpu_seconds": sum(cpu), "largest_cpu_seconds": max(cpu),
            "runs_that_ended_early": sum(1 for r in recs if r.get("status") != "completed"),
            "label_b_mean_cpu_seconds_not_in_the_projection": sum(b) / len(b)}


def markdown(mode, res):
    L = [mode.md_head("Cost projection of the test and the order of cuts")]
    L.append(f"Written {PL.utc_now()} by `{SCRIPT}`. Formula and order of cuts: first lock, section 10. Ceiling: "
             f"{res['projection']['ceiling_cpu_hours']:g} CPU hours.\n\n")
    if res.get("stand_in"):
        L.append("*" + res["stand_in"] + "*\n\n")
    L.append("| Family | Pilot runs on the rungs of the test ladder | Mean CPU seconds c_F | Rungs R_F | Orbits n_F | Run |\n|---|---|---|---|---|---|\n")
    for F in ("N1", "N2", "N3"):
        i = res["inputs"][F]
        L.append(f"| {F} | {i['runs']:,} of {i['runs_planned_on_these_rungs']:,} planned | {i['mean_cpu_seconds']:.3f} | {i['rungs']} | {i['orbits']} | "
                 f"{'yes' if i['run'] else 'no: ' + str(i.get('why_not_run'))} |\n")
    L.append("\n| Step | main N1 | main N2 | main N3 | main K | main U4 | re-check | long N1 | long N2 | long N3 | stage 1 and second code | Projection (CPU hours) |\n"
             "|---|---|---|---|---|---|---|---|---|---|---|---|\n")
    for s in res["projection"]["steps"]:
        t = s["terms"]
        name = "before any cut" if not s["cuts_applied"] else "after cut " + ", ".join(str(i) for i in s["cuts_applied"])
        L.append(f"| {name} | {t['main_N1']:.1f} | {t['main_N2']:.1f} | {t['main_N3']:.1f} | {t['main_K']:.1f} | {t['main_U4']:.1f} | {t['recheck']:.1f} | "
                 f"{t['long_N1']:.1f} | {t['long_N2']:.1f} | {t['long_N3']:.1f} | {t['stage1_and_second_code']:.1f} | **{t['projection']:.1f}** |\n")
    p = res["projection"]
    if p["cuts_triggered"]:
        L.append("\n**Cuts that the rule triggers:** " + "; ".join(p["cuts_triggered_in_words"]) + f". Projection after them: "
                 f"{p['projection_after_the_cuts']:.1f} CPU hours" + ("" if p["at_or_below_the_ceiling"] else ", still above the ceiling with all five cuts spent") + ".\n")
    else:
        L.append(f"\n**No cut is triggered:** the projection of {p['projection_before_any_cut']:.1f} CPU hours is at or below the ceiling.\n")
    L.append(f"\nWall time at the measured 8.4 CPU hours per wall hour: {p['projection_after_the_cuts'] / 8.4:.1f} hours.\n")
    L.append("\nThe cost rules read CPU time and counts only. The second runs for label B and the pilot re-check runs are not in c_F.\n")
    return "".join(L)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Round 4: cost projection and order of cuts (experiment 133)")
    d = C["orbits_measured_first_lock"]
    ap.add_argument("--orbits-n1", type=int, default=d["N1"])
    ap.add_argument("--orbits-n2", type=int, default=d["N2"])
    ap.add_argument("--orbits-n3", type=int, default=d["N3"])
    ap.add_argument("--rehearsal-dev", action="store_true")
    ap.add_argument("--out", default=None, help="rehearsal only: another output folder")
    a = ap.parse_args(argv)
    mode = PL.Mode(a.rehearsal_dev, a.out)
    ids = []
    for fam in mode.families():
        f = mode.path(fam, "plan.json")
        if f.exists():
            ids += [o["id"] for o in json.loads(f.read_text())["orbits"]]
    guard = PL.guard(mode, EXECUTED, ids)
    lf = mode.top("ladder_result.json")
    if not lf.exists():
        raise SystemExit(f"NOT READY: {lf} does not exist; run p4_ladder.py first.")
    ladders = {f["family"]: f for f in json.loads(lf.read_text())["families"]}
    orbits = {"N1": a.orbits_n1, "N2": a.orbits_n2, "N3": a.orbits_n3}
    source = {F: (PL.REHEARSAL_FAMILY if mode.rehearsal else F) for F in ("N1", "N2", "N3")}
    inputs, c, rungs, run = {}, {}, {}, {}
    for F in ("N1", "N2", "N3"):
        lad = ladders.get(source[F]) or {}
        if lad.get("ladder") is None:
            gate_out = (F == "N1" and not mode.rehearsal and "gate is not met" in str(lad.get("why")))
            if not gate_out:
                raise SystemExit(f"NOT READY: family {source[F]} has no ladder ({lad.get('why')}); the projection needs the "
                                 "ladders of N1, N2 and N3 (N1: unless the gate is not met).")
            inputs[F] = {"runs": 0, "runs_planned_on_these_rungs": 0, "mean_cpu_seconds": 0.0, "rungs": 0, "orbits": orbits[F],
                         "run": False, "why_not_run": "the gate is not met; set N1 is not run"}
            c[F], rungs[F], run[F] = 0.0, 0, False
            continue
        m = mean_cpu(mode, source[F], lad["ladder"])
        inputs[F] = {**m, "rungs": len(lad["ladder"]), "orbits": orbits[F], "run": True}
        c[F], rungs[F], run[F] = m["mean_cpu_seconds"], len(lad["ladder"]), True
    res = {"script": SCRIPT, "written": PL.utc_now(), "guard": guard, "constants": C, "inputs": inputs,
           "orbits_measured_are_the_defaults_of_the_first_lock": orbits == C["orbits_measured_first_lock"],
           "projection": project(c, rungs, orbits, run)}
    if mode.rehearsal:
        res["stand_in"] = ("Rehearsal on development orbits: the one development stand-in family is put in the place of N1, N2 "
                           "and N3. The numbers say nothing about the cost of the test.")
    PL.write_json(mode.top("cost_result.json"), mode.stamp(res))
    md = markdown(mode, res)
    PL.write_text(mode.top("COST_RESULT.md"), md)
    print(md)
    return 0


if __name__ == "__main__":
    sys.exit(main())
