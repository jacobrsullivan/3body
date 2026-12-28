"""Item 3: the record files. SHA-256 against LOGBOOK entry 21 and runlog.tsv; lines against the job
counts of stages.jsonl; one record per planned neighbour, unique ids, no status "error", no record
without its linear excursion. Read-only; own code (the pipeline is not imported).

History of the linear-excursion check (kept on purpose). Version 1 of this script asked for a
finite `linear[N].excursion` at every stored horizon of EVERY record and flagged 41,478 of the
59,904 records of set A (and the like in every file). That was my check being wrong, not the
records: protocol 5.2 asks condition 4 (the only one that reads the linear excursion) of a
neighbour that passes conditions 1 to 3, and 7.7 speaks of "the linear excursion that the label
needs"; the frozen worker (r3_workers.linear_for, read after the mismatch) computes it only at
the horizons where conditions 1 to 3 hold and otherwise stores an empty object. Version 2, below,
evaluates conditions 1 to 3 from the protocol text and asks for the linear excursion exactly
there; it also counts the opposite case (an excursion stored where conditions 1 to 3 fail) and
the pipeline's own mark `linear_error`."""
import collections
import json
import math
import re
import sys

from common import HEX, ROOT, SETS, TEST, logbook_entry, read_jsonl, sha256_file, write_out

e21 = logbook_entry(21)
FILE_OF = {"neighbours": "neighbours.jsonl", "second": "neighbours_long.jsonl", "recheck": "recheck_tol.jsonl"}
TAG_OF = {"neighbours": "iso", "second": "long", "recheck": "tol"}

# ---- what the logbook says
log_rec, log_jobs = {}, {}
for m in re.finditer(r"^\| (A|D|C2|L|H|U) \| (neighbours|second|recheck) \|[^|]*\|[^|]*\| (\d+) \| (\d+) \| ([\d,]+) \| (\d+) \| `([a-z_.]+)` `(" + HEX + r")` \|$", e21, re.M):
    s, st, w, ex, jobs, failed, fname, h = m.groups()
    log_rec[(s, st)] = h
    log_jobs[(s, st)] = {"workers": int(w), "exit": int(ex), "jobs": int(jobs.replace(",", "")), "failed": int(failed), "file": fname}
log_table = {}
for m in re.finditer(r"^\| (A|D|C2|L|H|U) \| [\d:]+, 0 \| `(" + HEX + r")` \| [\d:]+, 0 \| (.*) \|$", e21, re.M):
    log_table[m.group(1)] = (m.group(2), m.group(3))
log_rep = {}
for m in re.finditer(r"^(A|D|C2|L|H|U) `(" + HEX + r")`, `(" + HEX + r")`[;.]$", e21, re.M):
    log_rep[m.group(1)] = (m.group(2), m.group(3))
mc = re.search(r"SHA-256 of `r3_conclusion.md` `(" + HEX + r")`,\s*of `r3_conclusion.json` `(" + HEX + ")`", e21)
log_concl = mc.groups()
tot = re.search(r"Totals: ([\d,]+) neighbour runs at 2,000 periods, ([\d,]+) runs of the second measurement\s+\(8,000 periods\), ([\d,]+) re-check runs", e21)
log_totals = [int(x.replace(",", "")) for x in tot.groups()]
assert len(log_rec) == 14 and len(log_table) == 6 and len(log_rep) == 6, (len(log_rec), len(log_table), len(log_rep))

# ---- runlog.tsv of the coordinator
runlog = {}
for ln in (ROOT / "notes/18_test_run_commands/runlog.tsv").read_text().splitlines():
    f = ln.split("\t")
    m = re.search(r"sha256\(([a-z_.]+)\)=(" + HEX + ")", f[-1])
    if m:
        runlog[(f[2], f[3])] = m.group(2)

mism, summary, cmp_rows = [], {}, []


def cmp(s, what, got, want, src):
    ok = got == want
    cmp_rows.append(f"{s}\t{what}\t{got}\t{want}\t{src}\t{'equal' if ok else 'DIFFERS'}")
    if not ok:
        mism.append({"set": s, "what": what, "value": got, "expected": want, "expected_from": src})


only = sys.argv[1:] or SETS
totals = collections.Counter()
for s in only:
    d = TEST / s
    sel = json.loads((d / "selection.json").read_text())
    sel_entries = [e for e in sel["entries"] if e["selected"]]
    sel_ids = [e["id"] for e in sel_entries]
    tm = json.loads((d / "tables_meta.json").read_text())
    ladder, n_nb = tm["rho_ladder"], tm["n_neighbours_per_rung"]
    stages = {r["stage"]: r for r in read_jsonl(d / "stages.jsonl")}
    plan_long = json.loads((d / "second_plan.json").read_text())["orbits"] if (d / "second_plan.json").exists() else None
    summary[s] = {"selected_orbits": len(sel_ids), "rungs": len(ladder), "neighbours_per_rung": n_nb, "files": {}}
    if plan_long is not None:
        # protocol 6.3: the 32 short-horizon orbits of D, every rung; 6.7: the 12 earliest in-scope orbits of U, rungs around the fall
        want_long = [e["id"] for e in sel_entries if e["group"] == "short_horizon"] if s == "D" else [e["id"] for e in sel_entries if e["group"] == "in_scope"][:12]
        cmp(s, "orbits of second_plan.json", list(plan_long), want_long, "selection.json (D: selected short-horizon orbits; U: 12 earliest in-scope orbits)")
        if s == "D":
            cmp(s, "rungs of second_plan.json", sorted({tuple(v["rungs"]) for v in plan_long.values()}), [tuple(range(len(ladder)))], "protocol 6.3: every rung")
        summary[s]["second_plan"] = {"orbits": len(plan_long), "rungs_per_orbit_min_max": [min(len(v["rungs"]) for v in plan_long.values()), max(len(v["rungs"]) for v in plan_long.values())]}
    main_ids = None
    for st in ("neighbours", "second", "recheck"):
        f = d / FILE_OF[st]
        if st == "second" and s not in ("D", "U"):
            cmp(s, "neighbours_long.jsonl exists", f.exists(), False, "protocol 8.4: second for D and U only")
            continue
        h = sha256_file(f)
        cmp(s, f"sha256 {FILE_OF[st]}", h, log_rec[(s, st)], "LOGBOOK entry 21")
        cmp(s, f"sha256 {FILE_OF[st]}", h, runlog[(s, st)], "runlog.tsv")
        info = stages[st]["info"]
        # the plan, built here from selection.json, the ladder, and (second) second_plan.json
        if st == "neighbours":
            plan = {(o, j, k) for o in sel_ids for j in range(len(ladder)) for k in range(n_nb)}
            per_orbit = {o: len(ladder) * n_nb for o in sel_ids}
        elif st == "recheck":
            plan = {(o, j, k) for o in sel_ids for j in range(len(ladder)) for k in range(0, n_nb, 8)}
            per_orbit = {o: len(ladder) * (n_nb // 8) for o in sel_ids}
        else:
            plan = {(o, j, k) for o, v in plan_long.items() for j in v["rungs"] for k in range(n_nb)}
            per_orbit = {o: len(v["rungs"]) * n_nb for o, v in plan_long.items()}
        n_lines = n_blank = 0
        ids = collections.Counter()
        seen = collections.Counter()
        status = collections.Counter()
        bad = collections.Counter()
        examples = collections.defaultdict(list)
        tols = collections.Counter()
        hz_seen = collections.Counter()
        info_counts = collections.Counter()
        ent = {e["id"]: e for e in sel_entries}
        with open(f) as fh:
            for line in fh:
                n_lines += 1
                if not line.strip():
                    n_blank += 1
                    continue
                r = json.loads(line)
                ids[r["id"]] += 1
                key = (r["orbit"], r["rho_index"], r["k"])
                seen[key] += 1
                status[str(r.get("status"))] += 1
                tols[r.get("tol")] += 1

                def flag(name):
                    bad[name] += 1
                    if len(examples[name]) < 5:
                        examples[name].append(r["id"])
                if r["id"] != f"{r['orbit']}|{TAG_OF[st]}|r{r['rho_index']}|k{r['k']}":
                    flag("id_is_not_orbit|tag|rJ|kK")
                if key not in plan:
                    flag("record_not_in_the_plan")
                if r["orbit"] in ent and not (0 <= r["rho_index"] < len(ladder) and r["rho"] == ladder[r["rho_index"]]):
                    flag("rho_is_not_the_rung_of_its_index")
                if r.get("status") == "error":
                    flag("status_error")
                if "linear_error" in r:
                    flag("has_key_linear_error")
                hz = r.get("horizons") or {}
                hz_seen[tuple(sorted(hz, key=int))] += 1
                lin = r.get("linear")
                if not isinstance(lin, dict):
                    flag("no_linear_object")
                    lin = {}
                if not lin:
                    info_counts["records_with_an_empty_linear_object"] += 1
                # Where does label v2 need the linear excursion? Protocol 5.2: condition 4 is asked
                # of a neighbour that passes conditions 1 to 3 at the horizon N. Conditions 1 to 3,
                # written here from the protocol text (not from label_v2.py):
                #   1. reaches N periods without close approach, escape or step limit  -> alive
                #   2. relative energy error at most 1e-9
                #   3. MEGNO finite and at most 3
                if any(not (isinstance((lin.get(N) or {}).get("excursion"), (int, float)) and math.isfinite((lin.get(N) or {}).get("excursion"))) for N in hz):
                    info_counts["records_that_version_1_of_this_check_flagged (a stored horizon without a linear excursion)"] += 1
                for N, hN in hz.items():
                    en, mg = hN.get("energy_err"), hN.get("megno")
                    c123 = (hN.get("alive") is True and isinstance(en, (int, float)) and math.isfinite(en) and abs(en) <= 1e-9
                            and isinstance(mg, (int, float)) and math.isfinite(mg) and mg <= 3)
                    x = (lin.get(N) or {}).get("excursion")
                    has = isinstance(x, (int, float)) and math.isfinite(x)
                    info_counts["record_horizons"] += 1
                    info_counts["record_horizons_where_conditions_1_to_3_hold"] += c123
                    info_counts["record_horizons_with_a_finite_linear_excursion"] += has
                    if c123 and not has:
                        flag("conditions_1_to_3_hold_and_no_finite_linear_excursion")
                    if has and not c123:
                        info_counts["linear_excursion_stored_where_conditions_1_to_3_fail"] += 1
                    if c123 and has:
                        ex = hN.get("excursion")
                        if not (isinstance(ex, (int, float)) and math.isfinite(ex)):
                            flag("conditions_1_to_3_hold_and_no_finite_stored_excursion")
                e = ent.get(r["orbit"])
                if e is not None and st != "second":
                    want_hz = {int(e["mid"]), int(e["n_periods"])}
                    got_hz = {int(N) for N in hz}
                    if not got_hz <= want_hz or (r.get("status") == "completed" and got_hz != want_hz):
                        flag("horizons_are_not_mid_and_n_periods_of_the_orbit")
        dup_ids = sum(1 for v in ids.values() if v > 1)
        dup_keys = sum(1 for v in seen.values() if v > 1)
        missing = plan - set(seen)
        got_per_orbit = collections.Counter(k[0] for k in seen)
        per_rung = collections.Counter((k[0], k[1]) for k in seen)
        want_per_rung = collections.Counter((k[0], k[1]) for k in plan)
        rungs_short = sum(1 for k, v in want_per_rung.items() if per_rung.get(k, 0) != v)
        orbits_short = sorted(o for o, n in per_orbit.items() if got_per_orbit.get(o, 0) != n)
        res = {"sha256": h, "lines": n_lines, "blank_lines": n_blank, "records": sum(ids.values()), "planned": len(plan),
               "jobs_in_stages_jsonl": info["jobs"], "ran_now": info["ran_now"], "skipped_done": info["skipped_done"],
               "failed": info["failed"], "lost_and_run_again_in_pieces": info["lost_and_run_again_in_pieces"],
               "retried_errors": info["retried_errors"], "linear_errors_in_stages_jsonl": info["linear_errors"],
               "ended_with_jobs_in_error_mark": bool(info.get("ended_with_jobs_in_error")),
               "ids_that_occur_twice": dup_ids, "orbit_rung_k_that_occur_twice": dup_keys,
               "planned_records_missing": len(missing), "orbit_rungs_without_their_full_number": rungs_short,
               "orbit_rungs_planned": len(want_per_rung), "orbits_planned": len(per_orbit),
               "orbits_without_their_full_number": orbits_short, "status_counts": dict(status),
               "status_counts_in_stages_jsonl": info["status_counts"], "tolerances": {str(k): v for k, v in tols.items()},
               "horizon_keys_of_the_records": {"/".join(k): v for k, v in hz_seen.items()},
               "linear_excursion_counts": dict(info_counts),
               "flags": dict(bad), "flag_examples": dict(examples)}
        summary[s]["files"][FILE_OF[st]] = res
        cmp(s, f"lines {FILE_OF[st]}", n_lines, info["jobs"], "stages.jsonl jobs")
        cmp(s, f"lines {FILE_OF[st]}", n_lines, log_jobs[(s, st)]["jobs"], "LOGBOOK entry 21 jobs")
        cmp(s, f"lines {FILE_OF[st]}", n_lines, len(plan), "my plan (selection x ladder x k)")
        cmp(s, f"ran_now {st}", info["ran_now"], info["jobs"], "stages.jsonl jobs")
        cmp(s, f"status counts {st}", dict(status), info["status_counts"], "stages.jsonl status_counts")
        cmp(s, f"unique ids {FILE_OF[st]}", dup_ids, 0, "every record has a unique id")
        cmp(s, f"missing planned records {FILE_OF[st]}", len(missing), 0, "full number of neighbours at every rung")
        cmp(s, f"orbit-rungs without full number {FILE_OF[st]}", rungs_short, 0, "full number of neighbours at every rung")
        cmp(s, f"records flagged {FILE_OF[st]}", dict(bad), {}, "no error status, no missing linear excursion, ids and rungs as planned")
        cmp(s, f"failed/lost/retried/linear_errors/skipped {st}",
            [info["failed"], info["lost_and_run_again_in_pieces"], info["retried_errors"], info["linear_errors"], info["skipped_done"]],
            [0, 0, 0, 0, 0], "LOGBOOK entry 21 (all 0)")
        totals[st] += n_lines
        if st == "neighbours":
            main_ids = set(seen)
        elif st == "recheck":
            cmp(s, "recheck records that have a main record with the same orbit, rung, k", len(set(seen) - main_ids), 0, "protocol 5.5")
        else:
            cmp(s, "second-measurement records that have a main record with the same orbit, rung, k", len(set(seen) - main_ids), 0, "protocol 7.8")
        print(s, st, "lines", n_lines, "jobs", info["jobs"], "dup ids", dup_ids, "missing", len(missing), "status", dict(status), "flags", dict(bad), "| linear:", dict(info_counts), flush=True)
    # tables, reports
    h = sha256_file(d / "orbit_table.csv")
    cmp(s, "sha256 orbit_table.csv", h, log_table[s][0], "LOGBOOK entry 21")
    cmp(s, "sha256 orbit_table.csv", h, runlog[(s, "tables")], "runlog.tsv")
    cmp(s, "sha256 report .md", sha256_file(d / "analysis" / f"r3_analysis_{s}.md"), log_rep[s][0], "LOGBOOK entry 21")
    cmp(s, "sha256 report .json", sha256_file(d / "analysis" / f"r3_analysis_{s}.json"), log_rep[s][1], "LOGBOOK entry 21")
    summary[s]["orbit_table_sha256"] = h
    summary[s]["verdict_line_in_logbook"] = log_table[s][1]

if only == SETS:
    cmp("all", "sha256 r3_conclusion.md", sha256_file(TEST / "r3_conclusion.md"), log_concl[0], "LOGBOOK entry 21")
    cmp("all", "sha256 r3_conclusion.json", sha256_file(TEST / "r3_conclusion.json"), log_concl[1], "LOGBOOK entry 21")
    cmp("all", "total neighbour runs", totals["neighbours"], log_totals[0], "LOGBOOK entry 21 totals")
    cmp("all", "total second-measurement runs", totals["second"], log_totals[1], "LOGBOOK entry 21 totals")
    cmp("all", "total re-check runs", totals["recheck"], log_totals[2], "LOGBOOK entry 21 totals")
    write_out("s3_records.json", json.dumps({"sets": summary, "totals": dict(totals), "comparisons": len(cmp_rows), "mismatches": mism}, indent=1) + "\n")
    write_out("s3_records_comparisons.tsv", "set\twhat\tvalue\texpected\texpected_from\tresult\n" + "\n".join(cmp_rows) + "\n")
print("comparisons", len(cmp_rows), "mismatches", len(mism))
for m in mism:
    print("MISMATCH", json.dumps(m)[:600])
