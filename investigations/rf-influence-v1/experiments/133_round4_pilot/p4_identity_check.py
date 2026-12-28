"""Round 4, experiment 133: the two identity checks of the pilot worker, on the records of the
rehearsal. REHEARSAL ON DEVELOPMENT ORBITS ONLY: this script has no pilot mode and refuses any
orbit id that begins with r4.

    .env/bin/python -B experiments/133_round4_pilot/p4_identity_check.py --workers 3

Check (i): the pilot path gives the record of the frozen worker, field by field.
    For a sample of the rehearsal neighbours (neighbour indices 1 and 9 of every rung of every
    orbit) the frozen worker experiments/110_round3_test/r3_workers.neighbour_work is run ALONE,
    in fresh worker processes that never run a second run and never form a label B. Each record
    is compared with the record that the pilot worker wrote for the same job: every field of the
    frozen record must be equal (the five fields that hold a run time are left out), and the
    pilot record must hold no other field than those and the ones the pilot worker adds under
    its own names. Label A, formed again here from the frozen-only record, must be the label A
    stored in the pilot record.
Check (ii): label B with n = 16 is label A.
    For every rehearsal neighbour of an orbit whose n is 16 and for which a second run was made:
    the excursion of label B must equal the stored excursion of the frozen record, the linear
    excursion of label B must equal the frozen linear excursion, the span must be equal and the
    label word must be equal, at every horizon. For the neighbours without a second run label B
    is label A by definition; they are counted apart.
Also counted over all rehearsal neighbours: second runs made; second runs that reproduced the
frozen record exactly (status, end time, steps, energy error, excursion at 16 samples per period
at every horizon); neighbours on which label A and label B differ, by n.

Output: identity_check.json and IDENTITY_CHECK.md in the rehearsal folder of the family.
"""
from __future__ import annotations

import argparse
import collections
import json
import sys

import p4_lib as PL
import p4_run as RUN
import p4_worker as PW

SCRIPT = "p4_identity_check.py"
SAMPLE_K = (1, 9)


def frozen_only_stamped(job):
    """The record of the frozen worker alone, put unchanged inside a line that says what the file is."""
    return {"id": job["id"], "what_this_is": PL.REHEARSAL_WORDS, "record_of_the_frozen_worker_alone": PW.frozen_only(job)}


def same(a, b):
    return json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)


def main(argv=None):
    ap = argparse.ArgumentParser(description="identity checks of the pilot worker on rehearsal records")
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--out", default=None)
    ap.add_argument("--rehearsal-selection", default=None)
    a = ap.parse_args(argv)
    mode = PL.Mode(True, a.out)
    family = PL.REHEARSAL_FAMILY
    fam = PL.rehearsal_family(a.rehearsal_selection)
    PL.guard(mode, [PL.HERE / "p4_lib.py", PL.HERE / "p4_worker.py", PL.HERE / SCRIPT], [o["id"] for o in fam["orbits"]])
    plan = json.loads(mode.path(family, "plan.json").read_text())["plan"]
    prep = RUN.prep_rows(mode, family)
    main_recs = PL.records_by_id(mode.path(family, "neighbours.jsonl"))
    N, mid = int(plan["n_periods"]), int(plan["mid_periods"])

    # ---- check (i) ----
    todo, _ = RUN.make_jobs(mode, fam, [o for o in fam["orbits"] if o["id"] in prep], prep, plan, "main")
    k_set = set(k for k in SAMPLE_K if k < int(plan["n_neighbours"])) or {0}
    todo = [j for j in todo if j["k"] in k_set]
    path = mode.path(family, "identity_frozen_only.jsonl")
    info = RUN.run_jobs(frozen_only_stamped, todo, path, PL.n_workers(a.workers))
    frozen = {jid: r["record_of_the_frozen_worker_alone"] for jid, r in PL.records_by_id(path).items()}
    n_cmp = n_equal = n_label_equal = n_extra_fields = 0
    differing = []
    for job in todo:
        f, p = frozen.get(job["id"]), main_recs.get(job["id"])
        if f is None or p is None:
            differing.append({"id": job["id"], "why": "a record is missing"})
            n_cmp += 1
            continue
        n_cmp += 1
        f_cmp = {k: v for k, v in f.items() if k not in PW.TIMING_KEYS}
        eq = same(f_cmp, PW.frozen_part(p))
        extra = set(p) - set(f) - set(PW.ADDED_KEYS)
        n_extra_fields += bool(extra)
        mu = float(prep[job["orb"]["id"]]["mu"])
        lab_eq = all(PL.label_a(f, mu, h) == (p.get("label_a") or {}).get(str(h)) for h in (mid, N))
        n_equal += eq
        n_label_equal += lab_eq
        if not eq or not lab_eq or extra:
            keys = sorted(k for k in set(f_cmp) | set(PW.frozen_part(p)) if not same(f_cmp.get(k), PW.frozen_part(p).get(k)))
            differing.append({"id": job["id"], "fields_that_differ": keys, "extra_fields": sorted(extra), "label_a_equal": lab_eq})

    # ---- check (ii) and the counts over all records ----
    n16 = collections.Counter()
    all_b = collections.defaultdict(collections.Counter)
    bad16 = []
    for o in fam["orbits"]:
        if o["id"] not in prep:
            continue
        mu = float(prep[o["id"]]["mu"])
        for jid in PL.planned_ids(o["id"], "pilot", plan["ladder"], plan["n_neighbours"]):
            r = main_recs.get(jid)
            if r is None:
                continue
            b = r.get("label_b") or {}
            c = all_b[int(o["label_b_n"])]
            c["neighbours"] += 1
            c["second_runs"] += bool(b.get("second_run"))
            c["second_runs_equal_to_the_frozen_record"] += bool(b.get("second_run") and b.get("second_run_equals_first"))
            c["label_b_not_formed"] += PL.label_b(r, N) == "no_label_b"
            c["label_a_and_label_b_differ_at_the_final_horizon"] += PL.label_a(r, mu, N) != PL.label_b(r, N)
            c["label_a_and_label_b_differ_at_the_mid_horizon"] += PL.label_a(r, mu, mid) != PL.label_b(r, mid)
            if int(o["label_b_n"]) != PL.SAMPLES_A:
                continue
            n16["neighbours"] += 1
            if not b.get("second_run"):
                n16["without_a_second_run_label_b_is_label_a_by_definition"] += 1
                ok = all((b.get("labels") or {}).get(str(h)) == (r.get("label_a") or {}).get(str(h)) for h in (mid, N))
            else:
                n16["with_a_second_run"] += 1
                ok = bool(b.get("second_run_equals_first"))
                for h, d in (b.get("horizons") or {}).items():
                    ok = ok and d["excursion"] == r["horizons"][h]["excursion"] and d["linear_excursion"] == r["linear"][h]["excursion"] \
                        and int(d["linear_span"]) == int(r["linear"][h]["span"]) and b["labels"][h] == r["label_a"][h]
                    n16["horizons_compared"] += 1
            n16["identical"] += ok
            if not ok:
                bad16.append(jid)
    res = {
        "script": SCRIPT, "written": PL.utc_now(), "plan": plan,
        "check_i_pilot_path_against_the_frozen_worker_alone": {
            "neighbour_indices_sampled": sorted(k_set), "records_compared": n_cmp, "records_equal_field_by_field": n_equal,
            "label_a_equal": n_label_equal, "pilot_records_with_a_field_of_unknown_origin": n_extra_fields,
            "fields_left_out_because_they_hold_a_run_time": list(PW.TIMING_KEYS), "first_differing": differing[:10],
            "frozen_only_runs_made_now": info["ran"], "kept_from_before": info["skipped"],
            "holds": bool(n_cmp > 0 and n_equal == n_cmp and n_label_equal == n_cmp and n_extra_fields == 0)},
        "check_ii_label_b_with_n_16_is_label_a": {**dict(n16), "first_not_identical": bad16[:10],
                                                  "holds": bool(n16["neighbours"] > 0 and n16["identical"] == n16["neighbours"])},
        "all_rehearsal_neighbours_by_n_of_label_b": {str(n): dict(c) for n, c in sorted(all_b.items())},
    }
    PL.write_json(mode.path(family, "identity_check.json"), mode.stamp(res))
    i, ii = res["check_i_pilot_path_against_the_frozen_worker_alone"], res["check_ii_label_b_with_n_16_is_label_a"]
    L = [mode.md_head("Identity checks of the pilot worker")]
    L.append(f"Written {PL.utc_now()} by `{SCRIPT}`. Plan: {len(plan['ladder'])} rungs, {plan['n_neighbours']} neighbours per rung, "
             f"{plan['n_periods']:,} periods.\n\n")
    L.append(f"- **Check (i), pilot path against the frozen worker alone:** {i['records_compared']:,} records compared (neighbour indices "
             f"{i['neighbour_indices_sampled']} of every rung of every orbit); equal field by field: {i['records_equal_field_by_field']:,}; "
             f"label A equal: {i['label_a_equal']:,}; pilot records with a field of unknown origin: {i['pilot_records_with_a_field_of_unknown_origin']}. "
             f"The check {'holds' if i['holds'] else 'DOES NOT HOLD'}.\n")
    L.append(f"- **Check (ii), label B with n = 16 against label A:** {ii.get('neighbours', 0):,} neighbours of orbits with n = 16; "
             f"with a second run: {ii.get('with_a_second_run', 0):,} ({ii.get('horizons_compared', 0):,} horizons compared: excursion, linear excursion, "
             f"span and label word equal); without a second run: {ii.get('without_a_second_run_label_b_is_label_a_by_definition', 0):,}; "
             f"identical: {ii.get('identical', 0):,}. The check {'holds' if ii['holds'] else 'DOES NOT HOLD'}.\n\n")
    L.append("| n of label B | Neighbours | Second runs | Second runs equal to the frozen record | Label B not formed | A and B differ at the final horizon | at the mid horizon |\n|---|---|---|---|---|---|---|\n")
    for n, c in res["all_rehearsal_neighbours_by_n_of_label_b"].items():
        L.append(f"| {n} | {c.get('neighbours', 0):,} | {c.get('second_runs', 0):,} | {c.get('second_runs_equal_to_the_frozen_record', 0):,} | "
                 f"{c.get('label_b_not_formed', 0)} | {c.get('label_a_and_label_b_differ_at_the_final_horizon', 0)} | "
                 f"{c.get('label_a_and_label_b_differ_at_the_mid_horizon', 0)} |\n")
    md = "".join(L)
    PL.write_text(mode.path(family, "IDENTITY_CHECK.md"), md)
    print(md)
    return 0 if (i["holds"] and ii["holds"]) else 3


if __name__ == "__main__":
    sys.exit(main())
