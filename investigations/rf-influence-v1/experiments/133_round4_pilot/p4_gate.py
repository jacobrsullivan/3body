"""Round 4, experiment 133: the horseshoe gate (first lock, section 8.3; criterion d as replaced
by LOGBOOK.md entry 26, decision 4). Purely mechanical: counts, whole-number limits, a verdict.

STATUS ON 27 DECEMBER 2026: DEVELOPMENT PHASE of round 4, before the round-4 freeze. Run on
development orbits only so far (rehearsal).

    .env/bin/python -B experiments/133_round4_pilot/p4_gate.py                 (after p4_run.py gate)
    .env/bin/python -B experiments/133_round4_pilot/p4_gate.py --part b16      (after p4_run.py pilot --family N1)

Part "gate": the 768 neighbours of the two gate orbits of N1 (2 orbits, 24 rungs, 16 each), read
at 2,000 periods.
    a  every neighbour record carries every field that label v2 reads.
       Counted: planned neighbours whose record lacks a field (a missing record, a record with
       status "error" and a record without the linear excursion where the label needs it count).
       The gate fails with 1 or more.
    b  label A (label v2 as frozen, 16 excursion samples per period) against label B (the same
       label with both excursions at n = 16 x ceil(R) samples per period).
       Counted: neighbours whose two label words differ (a neighbour for which label B could not
       be formed counts as differing). The gate fails with 16 or more of 768 (more than 2 %).
    c  runs that end at the step limit. The gate fails with 8 or more of 768 (1 % or more).
    d  (entry 26, decision 4) neighbours that miss the energy condition of the label (relative
       energy error above 1e-9 at the horizon) while meeting every other condition of "regular"
       (they reach the horizon; MEGNO finite and at most 3; excursion at most 3 times the linear
       excursion). The gate fails with 8 or more of 768 (1 % or more). The largest relative
       energy error of a neighbour labelled regular is printed and decides nothing.
    e  the 192 neighbours whose index is a multiple of 4, run again at integrator tolerance 1e-15.
       Counted: neighbours that are regular in one of the two runs and not in the other (a planned
       re-check without a usable record counts as a change). The gate fails with 2 or more of 192
       (1 % or more). Changes of the label word among the words that are all "not regular" are
       printed and decide nothing.
Part "b16": criterion b on the neighbours of all 16 in-scope pilot orbits of N1; the set fails
with 123 or more of 6,144 (more than 2 %). The count on the two linearly unstable pilot orbits is
printed and decides nothing.

Consequence, fixed by the lock: if a criterion fails, set N1 is not run. No part of the label, of
the scope or of a bar changes. The gate does not ask that any neighbour be regular, and reads no
radius.

Output: gate_result.json and GATE_RESULT.md (part gate), gate_b16_result.json and
GATE_B16_RESULT.md (part b16), in the family folder. With --rehearsal-dev the same on the
development stand-in family; every file name says so.
"""
from __future__ import annotations

import argparse
import collections
import json
import sys

import p4_lib as PL

SCRIPT = "p4_gate.py"
EXECUTED = [PL.HERE / n for n in ("p4_lib.py", "p4_gate.py")]


def differs_b(rec, mu, horizon):
    """(label A, label B, differ) of one neighbour record (None: no record)."""
    if rec is None:
        return "no_record", "no_record", True
    la, lb = PL.label_a(rec, mu, horizon), PL.label_b(rec, horizon)
    return la, lb, bool(la != lb or la == "no_label")


def count_b(ids, main, mu_of, horizon):
    """Criterion b over a list of planned job ids."""
    out = {"neighbours": len(ids), "differ": 0, "label_b_not_formed": 0, "second_runs": 0, "second_run_not_equal_to_first": 0,
           "by_pair_of_words": collections.Counter(), "n_of_label_b": {}}
    for jid in ids:
        rec = main.get(jid)
        oid = jid.split("|")[0]
        la, lb, d = differs_b(rec, mu_of[oid], horizon)
        out["differ"] += d
        if lb in ("no_label_b", "no_record"):
            out["label_b_not_formed"] += 1
        b = (rec or {}).get("label_b") or {}
        out["second_runs"] += bool(b.get("second_run"))
        out["second_run_not_equal_to_first"] += bool(b.get("second_run") and not b.get("second_run_equals_first"))
        if d:
            out["by_pair_of_words"][f"A {la} / B {lb}"] += 1
        if b.get("n") is not None:
            out["n_of_label_b"][oid] = b["n"]
    out["by_pair_of_words"] = dict(out["by_pair_of_words"])
    return out


def recheck_label(main_rec, re_rec, mu, horizon):
    """Label of a re-check record, read as experiments/110_round3_test/r3_tables.recheck_summary
    reads it: its own linear excursion, or that of the main run when it has none (the linear
    excursion depends on the draw only)."""
    import label_v2 as V2
    if re_rec is None or re_rec.get("status") == "error":
        return "no_record"
    b = dict(re_rec)
    key = str(int(horizon))
    if key not in (b.get("linear") or {}):
        b["linear"] = (main_rec or {}).get("linear") or {}
    try:
        return V2.label(b, horizon, {"mu": float(mu)})
    except KeyError:
        return "regular_without_linear_excursion"


def evaluate_gate(plan_file, main, recheck, prep):
    """The five criteria on the gate orbits. Returns the result dict."""
    pl = plan_file["plan"]
    N = int(pl["n_periods"])
    gate = list(plan_file["gate_orbits"])
    mu_of = {o: float(prep[o]["mu"]) for o in gate if o in prep}
    missing_prep = [o for o in gate if o not in prep]
    ids = [j for o in gate for j in PL.planned_ids(o, "pilot", pl["ladder"], pl["n_neighbours"])]
    ids_re = [j for o in gate for j in PL.planned_ids(o, "tol", pl["ladder"], pl["n_neighbours"], pl["recheck_step"])]
    limits = PL.gate_limits(len(ids), len(ids_re))
    if pl.get("registered_size") and (len(ids) != PL.GATE_NEIGHBOURS or len(ids_re) != PL.GATE_RECHECKED):
        raise SystemExit(f"the plan gives {len(ids)} gate neighbours and {len(ids_re)} re-checks, not 768 and 192")
    for o in missing_prep:
        mu_of[o] = float("nan")

    # a
    lacking = {}
    for jid in ids:
        miss = PL.missing_label_fields(main.get(jid), N)
        if miss or (main.get(jid) or {}).get("linear_error"):
            lacking[jid] = miss or ["linear (the frozen worker reported an error)"]
    # b
    b = count_b(ids, main, mu_of, N)
    # c
    n_steplimit = sum(1 for jid in ids if (main.get(jid) or {}).get("status") == "steplimit")
    # d
    n_energy_only, n_unreliable, e_max_regular, n_regular = 0, 0, None, 0
    for jid in ids:
        rec = main.get(jid)
        if rec is None:
            continue
        key = str(N)
        if (rec.get("base_label") or {}).get(key) == "unreliable":
            n_unreliable += 1
            eo = (rec.get("energy_only") or {}).get(key)
            if eo is None or rec.get("energy_only_error"):
                n_energy_only += 1          # the other conditions could not be read: counted against the gate
            elif eo.get("meets_every_other_condition_of_regular"):
                n_energy_only += 1
        if PL.is_regular(PL.label_a(rec, mu_of[jid.split("|")[0]], N)):
            n_regular += 1
            e = rec["horizons"][key]["energy_err"]
            e_max_regular = e if e_max_regular is None else max(e_max_regular, e)
    # e
    n_change, n_word_change, n_re_missing = 0, 0, 0
    for jid in ids_re:
        oid, _, rj, kk = jid.split("|")
        m = main.get(f"{oid}|pilot|{rj}|{kk}")
        r = recheck.get(jid)
        la = PL.label_a(m, mu_of[oid], N) if m is not None else "no_record"
        lb = recheck_label(m, r, mu_of[oid], N)
        if lb == "no_record" or la in ("no_record", "no_label"):
            n_re_missing += 1
            n_change += 1
            continue
        n_change += PL.is_regular(la) != PL.is_regular(lb)
        n_word_change += la != lb

    rows = [
        ("a", "neighbour records that lack a field that label v2 reads", len(lacking), limits["a"], len(ids)),
        ("b", "neighbours on which label A and label B differ", b["differ"], limits["b"], len(ids)),
        ("c", "runs that end at the step limit", n_steplimit, limits["c"], len(ids)),
        ("d", "neighbours that miss the energy condition (relative energy error above 1e-9) and meet every other "
              "condition of 'regular'", n_energy_only, limits["d"], len(ids)),
        ("e", "neighbours run again at integrator tolerance 1e-15 that change between regular and not regular",
         n_change, limits["e"], len(ids_re)),
    ]
    criteria = [{"criterion": c, "what_is_counted": w, "count": int(n), "fails_from": int(lim), "of": int(of),
                 "verdict": "fails" if n >= lim else "holds"} for c, w, n, lim, of in rows]
    failed = [c["criterion"] for c in criteria if c["verdict"] == "fails"]
    return {
        "part": "gate", "family": plan_file["family"], "gate_orbits": gate, "horizon_periods": N,
        "gate_neighbours": len(ids), "gate_neighbours_run_again": len(ids_re),
        "limits_are_the_whole_numbers_of_the_lock": bool(pl.get("registered_size")),
        "criteria": criteria, "criteria_that_fail": failed, "gate_met": not failed,
        "consequence": ("every criterion holds: the gate is met; set N1 is run" if not failed else
                        f"criterion {', '.join(failed)} fails: the gate is not met; set N1 is not run; nothing is said about "
                        "the horseshoe family; no part of the label, the scope or a bar changes")
        if plan_file["family"] == "N1" else
                       (("every criterion holds" if not failed else f"criterion {', '.join(failed)} fails")
                        + " on the development stand-in family; this is a rehearsal and decides nothing for any set"),
        "printed_and_deciding_nothing": {
            "largest_relative_energy_error_of_a_neighbour_labelled_regular": e_max_regular,
            "neighbours_labelled_regular": n_regular,
            "neighbours_with_energy_error_above_1e-9_at_the_horizon": n_unreliable,
            "re-checked_neighbours_whose_label_word_changes_at_all": n_word_change,
            "planned_re-checks_without_a_usable_record_counted_as_changes": n_re_missing,
            "criterion_b_detail": b,
            "first_records_that_lack_a_field": dict(list(lacking.items())[:8]),
            "gate_orbits_without_a_preparation_row": missing_prep,
        },
    }


def evaluate_b16(plan_file, main, prep):
    """Criterion b on all in-scope pilot orbits of the family; the linearly unstable ones apart."""
    pl = plan_file["plan"]
    N = int(pl["n_periods"])
    in_scope = [o["id"] for o in plan_file["orbits"] if o["role"] == "in_scope"]
    unstable = [o["id"] for o in plan_file["orbits"] if o["role"] == "unstable"]
    mu_of = {o: float(prep[o]["mu"]) if o in prep else float("nan") for o in in_scope + unstable}
    ids = [j for o in in_scope for j in PL.planned_ids(o, "pilot", pl["ladder"], pl["n_neighbours"])]
    ids_u = [j for o in unstable for j in PL.planned_ids(o, "pilot", pl["ladder"], pl["n_neighbours"])]
    registered = bool(pl.get("registered_size")) and len(in_scope) == PL.N_IN_SCOPE_PILOT
    if registered and len(ids) != PL.B16_NEIGHBOURS:
        raise SystemExit(f"the plan gives {len(ids)} neighbours of the in-scope pilot orbits, not 6,144")
    lim = PL.B16_FAILS_FROM if registered else PL.fails_from_more_than(0.02, len(ids))
    b, bu = count_b(ids, main, mu_of, N), count_b(ids_u, main, mu_of, N)
    fails = b["differ"] >= lim
    return {
        "part": "b16", "family": plan_file["family"], "in_scope_pilot_orbits": in_scope, "horizon_periods": N,
        "limits_are_the_whole_numbers_of_the_lock": registered,
        "criteria": [{"criterion": "b on the in-scope pilot orbits",
                      "what_is_counted": "neighbours of the in-scope pilot orbits on which label A and label B differ",
                      "count": int(b["differ"]), "fails_from": int(lim), "of": len(ids), "verdict": "fails" if fails else "holds"}],
        "criteria_that_fail": ["b on the in-scope pilot orbits"] if fails else [], "gate_met": not fails,
        "consequence": ("the criterion holds: set N1 is run" if not fails else
                        "the criterion fails: set N1 is not run; nothing is said about the horseshoe family; no part of the "
                        "label, the scope or a bar changes")
        if plan_file["family"] == "N1" else
                       (("the criterion holds" if not fails else "the criterion fails")
                        + " on the development stand-in family; this is a rehearsal and decides nothing for any set"),
        "printed_and_deciding_nothing": {
            "criterion_b_detail_in_scope": b,
            "linearly_unstable_pilot_orbits": unstable,
            "neighbours_of_the_linearly_unstable_pilot_orbits": len(ids_u),
            "of_them_label_A_and_label_B_differ": int(bu["differ"]),
            "criterion_b_detail_linearly_unstable": bu,
        },
    }


def markdown(mode, res):
    title = "The horseshoe gate" if res["part"] == "gate" else "Criterion b on all in-scope pilot orbits"
    lines = [mode.md_head(title + f" (family {res['family']})")]
    if not res["limits_are_the_whole_numbers_of_the_lock"]:
        lines.append("*The number of neighbours is not that of a registered pilot (768 gate neighbours with 192 run again; "
                     "6,144 neighbours of 16 in-scope orbits): the limits below are formed from the percentages of the lock "
                     "for the number of neighbours of this run and are not registered numbers.*\n\n")
    lines.append(f"Read at {res['horizon_periods']:,} periods. Written {PL.utc_now()} by `{SCRIPT}`.\n\n")
    lines.append("| Criterion | What is counted | Count | Fails from | Of | Verdict |\n|---|---|---|---|---|---|\n")
    for c in res["criteria"]:
        lines.append(f"| {c['criterion']} | {c['what_is_counted']} | {c['count']:,} | {c['fails_from']:,} | {c['of']:,} | {c['verdict']} |\n")
    lines.append(f"\n**Verdict:** {res['consequence']}.\n\n")
    lines.append("Printed, deciding nothing:\n\n")
    p = res["printed_and_deciding_nothing"]
    if res["part"] == "gate":
        e = p["largest_relative_energy_error_of_a_neighbour_labelled_regular"]
        lines.append(f"- largest relative energy error of a neighbour labelled regular: {('%.3e' % e) if e is not None else 'no neighbour is labelled regular'} "
                     f"({p['neighbours_labelled_regular']:,} neighbours labelled regular);\n")
        lines.append(f"- neighbours with a relative energy error above 1e-9 at the horizon: {p['neighbours_with_energy_error_above_1e-9_at_the_horizon']:,};\n")
        lines.append(f"- re-checked neighbours whose label word changes at all: {p['re-checked_neighbours_whose_label_word_changes_at_all']:,}; "
                     f"planned re-checks without a usable record (counted as changes): {p['planned_re-checks_without_a_usable_record_counted_as_changes']:,};\n")
        d = p["criterion_b_detail"]
    else:
        lines.append(f"- neighbours of the linearly unstable pilot orbits on which label A and label B differ: "
                     f"{p['of_them_label_A_and_label_B_differ']:,} of {p['neighbours_of_the_linearly_unstable_pilot_orbits']:,};\n")
        d = p["criterion_b_detail_in_scope"]
    lines.append(f"- label B: n per orbit {json.dumps(d['n_of_label_b'])}; second runs made: {d['second_runs']:,}; second runs that "
                 f"did not reproduce the first run: {d['second_run_not_equal_to_first']:,}; neighbours for which label B could "
                 f"not be formed: {d['label_b_not_formed']:,}; differing pairs of label words: {json.dumps(d['by_pair_of_words'])}.\n")
    lines.append("\nThe gate reads no radius and does not ask that any neighbour be regular. Label B is a diagnostic of the pilot "
                 "and is never the label of a test.\n")
    return "".join(lines)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Round 4: the horseshoe gate (experiment 133)")
    ap.add_argument("--part", choices=("gate", "b16"), default="gate")
    ap.add_argument("--rehearsal-dev", action="store_true")
    ap.add_argument("--out", default=None, help="rehearsal only: another output folder")
    a = ap.parse_args(argv)
    mode = PL.Mode(a.rehearsal_dev, a.out)
    family = PL.REHEARSAL_FAMILY if mode.rehearsal else "N1"
    plan_path = mode.path(family, "plan.json")
    if not plan_path.exists():
        raise SystemExit(f"NOT READY: {plan_path} does not exist; the runner has not been started. No verdict.")
    plan_file = json.loads(plan_path.read_text())
    ids = [o["id"] for o in plan_file["orbits"]]
    guard = PL.guard(mode, EXECUTED, ids)
    entry = "gate" if a.part == "gate" else "pilot"
    for stage in (("main", "recheck") if a.part == "gate" else ("main",)):
        if not PL.stage_ended(mode, family, entry, stage):
            raise SystemExit(f"NOT READY: stage {stage} of entry point {entry} has not ended for {family} "
                             f"(no line in {mode.fname('stage_log.jsonl')}). No verdict.")
    prep = {r["id"]: r for r in PL.read_jsonl(mode.path(family, "prep.jsonl")) if r.get("status") == "ok"}
    main_recs = PL.records_by_id(mode.path(family, "neighbours.jsonl"))
    if a.part == "gate":
        res = evaluate_gate(plan_file, main_recs, PL.records_by_id(mode.path(family, "recheck_tol.jsonl")), prep)
        base_json, base_md = "gate_result.json", "GATE_RESULT.md"
    else:
        res = evaluate_b16(plan_file, main_recs, prep)
        base_json, base_md = "gate_b16_result.json", "GATE_B16_RESULT.md"
    res["written"] = PL.utc_now()
    res["script"] = SCRIPT
    res["guard"] = guard
    res["inputs_sha256"] = {mode.fname(n): PL.sha256(mode.path(family, n)) for n in ("plan.json", "prep.jsonl", "neighbours.jsonl")
                            + (("recheck_tol.jsonl",) if a.part == "gate" else ())}
    PL.write_json(mode.path(family, base_json), mode.stamp(res))
    md = markdown(mode, res)
    PL.write_text(mode.path(family, base_md), md)
    print(md)
    return 0


if __name__ == "__main__":
    sys.exit(main())
