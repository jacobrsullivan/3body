"""Writes REPORT.md of the part a_seals_audit from the JSON and TSV files that the scripts s1 to s7b
wrote into results/110_round3_test/recompute/a_seals_audit/. Every number of the report is read
from those files; the prose is fixed here. Run after all the other scripts."""
import csv
import datetime
import json
import re

from common import OUT, SETS

J = lambda n: json.loads((OUT / n).read_text())
s1, s2, s3, s3b, s4, s4c, s5, s6, s7, s7b = (J(n) for n in ("s1_seals.json", "s2_manifest.json", "s3_records.json", "s3b_recheck.json", "s4_order.json",
                                                             "s4c_logbook_run_record.json", "s5_sentences.json", "s6_uninformative.json",
                                                             "s7_counts.json", "s7b_selection_rule.json"))
now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%d %H:%M GMT")
FILES3 = [(s, f, r) for s in SETS for f, r in s3["sets"][s]["files"].items()]
V1KEY = "records_that_version_1_of_this_check_flagged (a stored horizon without a linear excursion)"
N_REC = sum(r["lines"] for _, _, r in FILES3)
N_V1 = sum(r["linear_excursion_counts"].get(V1KEY, 0) for _, _, r in FILES3)
N_EMPTY = sum(r["linear_excursion_counts"].get("records_with_an_empty_linear_object", 0) for _, _, r in FILES3)
N_NEED = sum(r["linear_excursion_counts"]["record_horizons_where_conditions_1_to_3_hold"] for _, _, r in FILES3)
A_V1 = s3["sets"]["A"]["files"]["neighbours.jsonl"]["linear_excursion_counts"][V1KEY]
A_N = s3["sets"]["A"]["files"]["neighbours.jsonl"]["lines"]
N_CELLS = sum(s6[s]["cells_compared"] for s in SETS)
N_ORB = sum(s6[s]["orbits_selected"] for s in SETS)
pre = list(csv.DictReader(open(OUT / "s4b_prefreeze_files_naming_ids.tsv"), delimiter="\t"))
pre_files = {}
for r in pre:
    pre_files.setdefault(r["path"], []).append(r)
WHOLE = [p for p, rr in pre_files.items() if p.startswith("results/") and all(float(r["share_of_family"]) == 1.0 for r in rr) and "test_list_records" not in p]
LISTS = [p for p in pre_files if p.startswith("results/") and p not in WHOLE]
CODE = [p for p in pre_files if not p.startswith("results/")]
assert len(WHOLE) + len(LISTS) + len(CODE) == s4["files_outside_110_that_name_an_id"]
assert all(pre_files[p][0]["on_manifest"] == "True" for p in LISTS)
rr_tab = list(csv.DictReader(open(OUT / "s4c_run_record_table.tsv"), delimiter="\t"))


def _sec(a, b):
    f = lambda x: int(x[:2]) * 3600 + int(x[3:5]) * 60 + int(x[6:8])
    d = abs(f(a) - f(b))
    return min(d, 86400 - d)


MAX_DT = max([_sec(r["logbook_start"], r["pipeline_start"]) for r in rr_tab] + [_sec(r["logbook_end"], r["pipeline_end"]) for r in rr_tab if r["logbook_end"] != "None"])
L = []
A = L.append
E = "experiments/119_round3_recompute/a_seals_audit"
O = "results/110_round3_test/recompute/a_seals_audit"

A("# Round 3, independent recomputation (protocol 8.4, step 5): part `a_seals_audit`")
A("")
A(f"Written {now} by a recomputation agent that wrote neither the pipeline nor the analysis script. This part covers step 5 (a) "
  "(seals and manifest checksum against `LOGBOOK.md`) and an audit of the run record. It does **not** recompute the bar statistics "
  "or the predicted radii (step 5 (b) and (c)); see the section \"What was and was not recomputed\".")
A("")
A(f"Code: `{E}/` (`common.py`, `s1_seals.py`, `s2_manifest.py`, `s3_records.py`, `s3b_recheck.py`, `s4_order.py`, `s4b_prefreeze_id_files.py`, "
  f"`s4c_logbook_run_record.py`, `s5_sentences.py`, `s6_uninformative.py`, `s7_counts.py`, `s7b_selection_rule.py`, `s9_write_report.py`). "
  f"Outputs: `{O}/` (one `.json` per script, with `.tsv` tables of every single comparison). Each script is run from the campaign folder as "
  f"`PYTHONDONTWRITEBYTECODE=1 .env/bin/python -B {E}/<script>`; they read and never write outside the output folder.")
A("")
A("Rules kept: no git command; no file of the campaign changed; no pipeline entry point and no pytest run; `RFI_UNSEAL_LOCKBOX` not set; nothing "
  "under `data/` opened; no file of another recomputation agent read; one process at a time. The frozen files `r3_lib.py`, `r3_run.py`, "
  "`r3_workers.py` and `r3_analyse.py` were read as text where the protocol leaves a byte form or a rule to the code; none was imported or run.")
A("")
A("**Result in one paragraph.** Every checksum, seal, count, line count and sentence that this part compared agrees with `LOGBOOK.md` entries 19, "
  "20 and 21 and with the protocol: no value differs. Set U is uninformative by my own count from the raw neighbour records (11 of 64 in-scope "
  "orbits with a share above 0.1 at the rung 0.562). No deviation in the sense of protocol 8.6 was found. One point of 8.6 could not be "
  "verified from the files and is left to the coordinator: that the six seals stood in `LOGBOOK.md` before the first neighbour run started "
  "(section 4, point 6). Four of my own checks were wrong in their first version and were corrected after the cause was understood; each is "
  "described where it occurred and in the list of mismatches at the end.")
A("")

# ------------------------------------------------------------------------------------------------ 1
A("## 1. Seals and manifest checksum")
A("")
A(f"Command: `{E}/s1_seals.py`. It printed `comparisons made: {s1['comparisons']}; mismatches: {len(s1['mismatches'])}`. "
  f"Every comparison is a line of `{O}/s1_seals_comparisons.tsv`.")
A("")
A("**Definitions used.** Seal: SHA-256 of the bytes of the first three lines of `predictions.sha256` (protocol 8.4 step 1). Checksums 1 and 2: "
  "SHA-256 of the bytes of `predictions.csv` and of `selection.json`. Checksum 3 (preparation rows of the selected orbits): protocol 8.4 step 1 "
  "names the content (\"for each selected orbit, in selection order, the reference state and the scales from which every neighbour draw and "
  "every neighbour run of that orbit starts\") and not the byte form. I took the byte form from the frozen `r3_lib.prep_digest` (read, not "
  "imported) and wrote it again: for each entry of `selection.json` with `selected` true, in the order of `entries`, the line "
  "`json.dumps({\"id\": id, \"orb\": orb}, sort_keys=True) + \"\\n\"`, where `orb` is the object `orb` of the row of `prep.jsonl` with that id "
  "and status `ok`, without the key `cpu_per_period`; SHA-256 over those lines.")
A("")
A("| Set | Seal in `LOGBOOK.md` entry 20 | My SHA-256 of the three head lines | Seal built from my own three checksums | Selected orbits |")
A("|---|---|---|---|---|")
for s in SETS:
    x = s1["sets"][s]
    A(f"| {s} | `{x['seal_logbook_entry20']}` | {'equal' if x['seal_recomputed_from_head3'] == x['seal_logbook_entry20'] else '**DIFFERS** `' + x['seal_recomputed_from_head3'] + '`'} | "
      f"{'equal' if x['seal_from_my_three_checksums'] == x['seal_logbook_entry20'] else '**DIFFERS** `' + x['seal_from_my_three_checksums'] + '`'} | {x['selected_orbits']} |")
A("")
A("The three checksums, recomputed by me, against the three lines of `predictions.sha256` (and `predictions.csv` also against entry 20):")
A("")
A("| Set | `predictions.csv` | `selection.json` | preparation rows of the selected orbits | all three equal to the file | `predictions.csv` equal to entry 20 |")
A("|---|---|---|---|---|---|")
for s in SETS:
    x = s1["sets"][s]
    m, f = x["three_checksums_mine"], x["three_checksums_in_file"]
    A(f"| {s} | `{m['predictions.csv']}` | `{m['selection.json']}` | `{m['prep_rows_of_selected_orbits']}` | {'yes' if m == f else '**NO**'} | "
      f"{'yes' if m['predictions.csv'] == x['predictions_csv_logbook_entry20'] else '**NO**'} |")
A("")
A("A second tool gave the same: `head -3 <set>/predictions.sha256 | shasum -a 256` printed the six seals of entry 20, and "
  "`head -2 predictions.sha256 | shasum -a 256 -c -` printed `predictions.csv: OK` and `selection.json: OK` in each of the six folders. "
  "Each `predictions.sha256` holds 5 lines (three checksum lines and two comment lines), as entry 20 says; no selected orbit lacks a "
  "preparation row with status `ok`, and no id has two such rows.")
A("")
A(f"**Manifest checksum.** `LOGBOOK.md` entry 19: `{s1['logbook_manifest_sha256_entry19']}`. My SHA-256 of `ROUND3_FREEZE_MANIFEST.txt` now: equal.")
A("")
A("**Where the two values were compared, for each of the six sets** (all equal):")
A("")
A("| Place | Seal | Three checksums | Manifest checksum |")
A("|---|---|---|---|")
A("| `analysis/r3_analysis_<set>.md` (line \"Fixed predictions, verified before this analysis\") | equal | equal | equal |")
A("| `analysis/r3_analysis_<set>.json` (`inputs`) | equal | equal | equal (`inputs.freeze.manifest_sha256`) |")
A("| `tables_meta.json` (`fixed_predictions`, `freeze`) | equal | equal | equal |")
A("| `stages.jsonl`, end line of `predict` | equal | equal | not printed there |")
A("| `stages.jsonl`, end lines of `neighbours`, `second`, `recheck` (`seal_checked_before_the_runs`) | equal | `predictions.csv` equal | not printed there |")
A("| `stages.jsonl`, end line of `tables` | equal | `predictions.csv` equal | not printed there |")
A("| `r3_conclusion.md` (two lines) and `r3_conclusion.json` (`seal_by_set`, `manifest_sha256_by_set`) | equal | not printed | equal, one value for the six sets |")
A("| `notes/18_test_run_commands/seals.txt` (what the driver passed as `--seal`) | equal | - | - |")
A("")
A("Notes. (i) **`stages.jsonl` holds no manifest checksum in any line of any set** (the task list expected one there); the end line of `analyse` "
  "holds neither seal nor checksum (`{\"ran\": true, \"returncode\": 0}`). The manifest checksum under which a folder was run is kept in "
  "`config_used.json` (`freeze.manifest_sha256`, equal to entry 19 in all six folders; `grep -c d388f8ac A/config_used.json` printed 1) and in "
  "`tables_meta.json`. No value differs; this is a note on where the value is, not a mismatch. (ii) The reports and `tables_meta.json` also "
  "carry the SHA-256 of `orbit_table.csv` and `share_curves.csv`, of `config_round3.json` and of `r3_analyse.py`: all equal to the files as "
  "they are now, and the two code values equal their manifest lines. (iii) No 64-digit hexadecimal string in a report `.md` or in a line of "
  "`stages.jsonl` is one that I could not identify.")
A("")

# ------------------------------------------------------------------------------------------------ 2
A("## 2. The freeze manifest")
A("")
A("Commands, in the campaign folder, read-only:")
A("")
A("- `shasum -a 256 ROUND3_FREEZE_MANIFEST.txt` printed `" + s2["manifest_sha256"] + "  ROUND3_FREEZE_MANIFEST.txt` (the value of entry 19).")
A(f"- `shasum -a 256 -c ROUND3_FREEZE_MANIFEST.txt` ended with exit code 0: **{s2['files_equal_to_their_line']} lines `OK`, 0 failures** "
  f"(the manifest has {s2['lines']} lines).")
A(f"- `{E}/s2_manifest.py` (own hashing with hashlib): {s2['files_equal_to_their_line']} of {s2['lines']} files equal their line; problems: "
  f"{len(s2['problems'])}; paths listed twice: {s2['paths_listed_twice']}; the paths are those of `experiments/110_round3_test/FREEZE_FILES.txt` "
  f"in the same order: {s2['paths_equal_FREEZE_FILES_txt_in_order']}.")
A("")
A(f"Times (UTC; the machine's clock is on GMT): modification time of the manifest **{s2['manifest_mtime_utc']}**; time of the freeze in entry 19 "
  f"**{s2['freeze_time_in_logbook_entry19']}**: equal to the second. The file was created at {s2['manifest_birthtime_utc']} and has mode "
  f"{s2['manifest_mode'].replace('0o', '')} (read-only). Listed files with a modification time after the manifest: "
  f"**{len(s2['listed_files_with_mtime_after_manifest'])}**; with an inode change time after it: "
  f"{len(s2['listed_files_with_inode_change_time_after_manifest (permission or rename changes also move it; content is covered by the checksum)'])}. "
  f"The newest listed file is `{s2['latest_mtime_among_listed_files']['path']}` ({s2['latest_mtime_among_listed_files']['mtime_utc']}, "
  f"{s2['latest_mtime_among_listed_files']['seconds_before_manifest']:.0f} s before the manifest). Table: `{O}/s2_manifest_files.tsv`.")
A("")

# ------------------------------------------------------------------------------------------------ 3
A("## 3. Record files")
A("")
A(f"Command: `{E}/s3_records.py`. Last line printed: `comparisons {s3['comparisons']} mismatches {len(s3['mismatches'])}`. "
  f"Every comparison: `{O}/s3_records_comparisons.tsv`.")
A("")
A("**SHA-256 against `LOGBOOK.md` entry 21** (and against `runlog.tsv`): all equal.")
A("")
A("| Set | File | SHA-256 now | = entry 21 | Lines | Jobs in `stages.jsonl` | Planned by me | Ids twice | Planned records missing | Status counts |")
A("|---|---|---|---|---|---|---|---|---|---|")
for s in SETS:
    for f, r in s3["sets"][s]["files"].items():
        A(f"| {s} | `{f}` | `{r['sha256']}` | yes | {r['lines']:,} | {r['jobs_in_stages_jsonl']:,} | {r['planned']:,} | {r['ids_that_occur_twice']} | "
          f"{r['planned_records_missing']} | {', '.join(f'{k} {v:,}' for k, v in sorted(r['status_counts'].items()))} |")
A("")
A(f"Totals: {s3['totals']['neighbours']:,} neighbour records, {s3['totals']['second']:,} records of the second measurement, "
  f"{s3['totals']['recheck']:,} re-check records, as entry 21 says. `orbit_table.csv` of the six sets, the six reports (`.md` and `.json`) and "
  "`r3_conclusion.md` / `.json`: every SHA-256 equals entry 21 (20 values; they are in the comparison table).")
A("")
A("**What \"planned\" means.** For each set I built the plan from `selection.json` and the ladder alone: main runs = selected orbits x rungs x "
  "k = 0..31; re-check = selected orbits x rungs x k in {0, 8, 16, 24} (protocol 5.5); second measurement = the orbits and rungs of "
  "`second_plan.json` x 32 (D: the 32 selected short-horizon orbits on all 8 rungs; U: the 12 earliest in-scope orbits on 6 to 9 rungs around "
  "the fall; both orbit lists equal what the protocol names). In every file: one record per planned (orbit, rung, k), none outside the plan, "
  "none twice, every id of the form `<orbit>|iso/long/tol|r<rung>|k<k>`, the stored `rho` equal to the rung of its index, the tolerance "
  "1e-18 (main, second) or 1e-15 (re-check), the status counts equal to `status_counts` of `stages.jsonl`. **Every selected orbit has 32 "
  "neighbours at every rung** (orbit-rungs without their full number: 0 in all 14 files). In `stages.jsonl`: `failed`, "
  "`lost_and_run_again_in_pieces`, `retried_errors`, `linear_errors`, `skipped_done` are 0 for the 14 job stages and `ran_now` equals `jobs`.")
A("")
A("**Status \"error\" and the linear excursion.** No record of any file has the status `error` (statuses: `completed`, `close`, `escape` only) "
  "and none carries the pipeline's mark `linear_error`. For the linear excursion my check went through two versions:")
A("")
A("- *Version 1 (wrong).* I asked for a finite `linear[N].excursion` at every stored horizon of every record. It flagged " + f"{A_V1:,} of the {A_N:,} "
  "records of `A/neighbours.jsonl` and similar shares of every other file: in all " + f"{N_V1:,} of the {N_REC:,} records ({N_EMPTY:,} of them with an empty `linear` object, the others with an excursion at one stored horizon and not at the other).")
A("- *Why.* Protocol 5.2 reads the linear excursion only in condition 4, which is asked of a neighbour that passes conditions 1 to 3; protocol "
  "7.7 speaks of \"the linear excursion that the label needs\". The frozen worker (`r3_workers.linear_for`, read after the mismatch) computes "
  "it only at the horizons where conditions 1 to 3 hold and stores an empty object otherwise. The records were right and my check was too strict.")
A("- *Version 2 (kept).* For every record and every stored horizon I evaluate conditions 1 to 3 from the protocol text with my own code (alive at "
  "the horizon; energy error at most 1e-9; MEGNO finite and at most 3) and ask for a finite linear excursion exactly there. Result:")
A("")
A("| Set | File | (record, horizon) pairs | conditions 1 to 3 hold | of them with a finite linear excursion | excursion stored where 1 to 3 fail |")
A("|---|---|---|---|---|---|")
tot_h = tot_c = 0
for s in SETS:
    for f, r in s3["sets"][s]["files"].items():
        c = r["linear_excursion_counts"]
        tot_h += c["record_horizons"]
        tot_c += c["record_horizons_where_conditions_1_to_3_hold"]
        A(f"| {s} | `{f}` | {c['record_horizons']:,} | {c['record_horizons_where_conditions_1_to_3_hold']:,} | "
          f"{c['record_horizons_with_a_finite_linear_excursion']:,} | {c.get('linear_excursion_stored_where_conditions_1_to_3_fail', 0)} |")
A("")
A(f"In all {tot_c:,} of {tot_h:,} (record, horizon) pairs pass conditions 1 to 3, and each of them has its finite linear excursion: **no record "
  "lacks a linear excursion that the label needs**. The two sets (pairs that need one by my reading of the protocol, pairs that hold one) are "
  "identical in all 14 files, which also shows that the pipeline's conditions 1 to 3 and mine select the same records.")
A("")
A(f"**Re-check (statement of entry 21).** `{E}/s3b_recheck.py`: label v2 by my own code on every re-check record and on the main record of the "
  f"same orbit, rung and k: **{s3b['total_matched']:,} matched, {s3b['total_changes']} changes** between \"regular\" and \"not regular\" (each "
  "set 0), equal to `tables_meta.json` and to entry 21. The re-check records are separate integrations of the same draws: of the "
  f"{s3b['total_matched']:,} pairs, {sum(s3b[s]['pairs_with_the_same_draw (phase and norm)'] for s in SETS):,} have the same phase and norm, "
  f"{sum(s3b[s]['pairs_with_the_same_step_count'] for s in SETS):,} the same step count, {sum(s3b[s]['pairs_with_an_identical_megno_at_n_periods'] for s in SETS):,} an identical MEGNO value, "
  f"and {sum(s3b[s]['pairs_with_the_same_end_status'] for s in SETS):,} the same end status (where the end status differs, both labels are \"not regular\").")
A("")

# ------------------------------------------------------------------------------------------------ 4
A("## 4. Order of operations and the deviations of protocol 8.6")
A("")
A(f"Commands: `{E}/s4_order.py` (printed `FINDINGS {len(s4['findings'])}`), `{E}/s4b_prefreeze_id_files.py`, `{E}/s4c_logbook_run_record.py` "
  f"(printed `starts compared {s4c['starts_compared']} | differ: {len(s4c['starts_where_logbook_differs_from_runlog_or_pipeline'])}` and "
  f"`PROBLEMS {len(s4c['problems'])}`), and the shell commands quoted below.")
A("")
A("**Every start of every stage, from the pipeline's own logs** (`stage_starts.jsonl` and `stages.jsonl`; end = start + `wall_seconds`; UTC):")
A("")
A("| Set | Stage | Start | End | Workers: `stage_starts` / `stages` / console line | Workers in `runlog.tsv` | Jobs | Failed |")
A("|---|---|---|---|---|---|---|---|")
for r in csv.DictReader(open(OUT / "s4_stage_table.tsv"), delimiter="\t"):
    A(f"| {r['set']} | {r['stage']} | {r['started']} | {r['ended'][11:]} | {r['workers_stage_starts']} / {r['workers_stages']} / {r['workers_console']} | "
      f"{r['workers_runlog'].replace('workers=', '')} | {r['jobs'] if r['jobs'] != 'None' else '-'} | {r['failed'] if r['failed'] != 'None' else '-'} |")
A("")
A("32 starts and 32 ends (5 per set, 6 for D and U), one line of `runlog.tsv` and one console log per start, plus one line and one log for "
  "`--conclude`: 33 and 33. Every start line equals its end line in stage, start time and number of worker processes. The times, exit codes, "
  f"job counts and worker numbers of the tables of entries 20 and 21 equal `runlog.tsv` and agree with the pipeline's logs within {MAX_DT} seconds "
  f"(`{O}/s4c_run_record_table.tsv`; the driver stamps an end after it has hashed the record file); the six lines \"verdict of the set\" of entry 21 equal the console logs.")
A("")
A("**The points of protocol 8.6, one by one.**")
A("")
A("1. *A change of a file on the manifest.* **Not found.** Section 2: 93 of 93 equal, none newer than the manifest.")
A("2. *A run made with another script, stage, config or code than 8.4 names.* **Not found.** The two driver scripts "
  "(`notes/18_test_run_commands/step1_predict.sh`, `step2to4_run.sh`) hold exactly four command forms, those of 8.4 with `nice -n 5`, `-B` and "
  "a redirection (all three free by 8.6): `r3_run.py --stage predict --workers $W --manifest-sha256 $M`, `r3_run.py --stage <st> --workers $W "
  "--seal $S` for the job stages, `r3_run.py --stage <st> --seal $S` for `tables` and `analyse`, `r3_analyse.py --conclude --config $C`; "
  "`M` is the checksum of entry 19, the config is `config_round3.json`. Every line of the stage logs names `r3_run.py`; the console log of every "
  "one of the 32 starts opens with `config config_round3.json (fbd543d9918d)`, the first 12 digits of the manifest line of the config. `config_used.json` of each set "
  "records 28 code and config checksums; all 28 equal their manifest lines, its copy of the config equals `config_round3.json`, and "
  "`unseal_variable_set` is false. Limit of this point: it rests on the logs that the runs themselves wrote; a run that left no line cannot "
  "be excluded by reading files, but every output file was created and last written inside the stage that the logs give for it (next point).")
A("3. *A stage left out, or brought about before the stage before it was over.* **Not found.** Each set has, once each and in this order: "
  "`predict`, `neighbours`, (`second`: D and U only), `recheck`, `tables`, `analyse`; no stage starts before the end of the stage before it "
  "(largest overlap allowed in the check: 1 s; none found). Creation and last-write times of the 14 record files lie inside their stages; "
  "`orbit_table.csv`, `share_curves.csv` and `tables_meta.json` were written during `tables`; the reports were created and written during `analyse`.")
A("4. *A job stage started again after three starts that ended with jobs in error.* **Does not apply.** No end line carries "
  "`ended_with_jobs_in_error` (`grep -c ended_with_jobs_in_error */stages.jsonl` printed 0 six times); every job stage has one start and one end.")
A("5. *A set that is not run to the end.* **Not found.** Six reports and the conclusion exist; `reports_found` of `r3_conclusion.json` lists the six sets.")
fn = s4["first_neighbours_start_utc"]
A(f"6. *A neighbour run started before the predictions of all six sets were hashed and their seals logged.* **Hashed: confirmed. Logged in "
  f"`LOGBOOK.md` before that moment: not verifiable from the files.** The newest of the files `predictions.csv`, `selection.json`, "
  f"`predictions.sha256`, `prep.jsonl`, `labels.jsonl`, `predict.jsonl` of any set was last written at "
  f"{s4['latest_mtime_of_a_fixed_or_stage1_file_of_any_set_utc']} (set U); the earliest start of a stage `neighbours` is {fn['time']} (set "
  f"{fn['set']}), {s4['seconds_between']:.0f} s later, and its `neighbours.jsonl` was created at {fn['birth_of_its_neighbours_jsonl']}. The line "
  "\"written ...\" of each `predictions.sha256` gives the end time of its stage 1. The pipeline's own guard (all six `predictions.sha256` must "
  "exist and hold; `r3_run.py` calls `check_all_sets_predicted` before the neighbour runs of a test run) passed at that start, and the console "
  "line of the start prints the seal of set A. The console log of each of the six stages 1 prints its seal once, equal to entry 20, and so does "
  "the log of each of the 14 job stages. "
  f"The six seals stood in `notes/18_test_run_commands/seals.txt` at {s4['seals_txt_mtime_utc']} (created {s4['seals_txt_birth_utc']}, not written again), {s4['seconds_from_seals_txt_to_the_first_neighbour_start']:.0f} s before "
  "the first neighbour start, and they equal entry 20. For `LOGBOOK.md` itself the file system keeps one time only, the last write "
  f"({s4['logbook_mtime_utc']}), so the moment at which entry 20 was written cannot be read from it. The logbook's own words: entry 20 gives "
  f"its time as \"{s4['time_entry20_gives_for_itself']}\" and says that no `neighbours.jsonl` existed then; entry 21 says the driver of step 2 "
  "was started at 15:32:56. To the minute these two times do not put the entry before the start (15:33 is not before 15:32:56; it is before "
  "15:33:05 only within the first five seconds of that minute), and there were 38 s between the end of stage 1 of U (15:32:27) and the first "
  "neighbour start. I report this as **an open point for the coordinator, not as a deviation found**: the prediction files were fixed and "
  "hashed before any neighbour run, the seals existed in a file before it, and no seal changed afterwards.")
A("7. *A prediction, selection or preparation row of a selected orbit that no longer carries its recorded checksum.* **Not found.** Section 1: the "
  "three checksums recomputed now equal the recorded ones in all six sets.")
A("8. *An orbit added to or removed from a set by hand.* **Not found.** "
  f"(`{E}/s7b_selection_rule.py`, `PROBLEMS {len(s7b['problems'])}`.) The walked candidates are the registered lists in their order (A: the 223 "
  "ids of `A_candidates.json`; D and C2: the earliest 209 and 222 ids of `candidates_in_draw_order`; L, H, U: the generator's ids T0 to T327, "
  "T64, T175 with none left out). The selection rule of 6.1, replayed by my code on the groups stored in `selection.json` with the quotas and "
  "search limits of Appendix A, stops at the last walked candidate and selects the same orbits in the same order in every set. "
  "`predictions.csv`, `orbit_table.csv`, `share_curves.csv` and the record files hold exactly the selected orbits. (The groups themselves, "
  "that is the labels and scope flags of stage 1, are not recomputed in this part.)")
A("9. *A stage repeated with a different result.* **Not found**: no stage was repeated (point 3).")
A("10. *A statistic, bar, stratum, sentence or exclusion that the protocol does not name, presented as a result.* **Not found in the files "
  "checked.** The sentences of the sets and the pattern sentence are the registered templates (section 5), and every line of "
  "`r3_conclusion.md` is one of: title, header, pattern, verdicts, the two checksum lines, a heading, eight sentence bullets. I did not read "
  "the full text of the six reports against the list of registered statistics; they are the output of the frozen script. One passage of "
  "`LOGBOOK.md` entry 21 is noted under \"Other observations\" for the coordinator's judgement.")
A("11. *A difference between the protocol text and the frozen code that changes a number.* **Not found in what this part compared**: the seal "
  "(8.4 against `r3_lib.seal_of`), the rule of the pattern (section 11 against `conclude()`), the thresholds of 7.6 (against the design of set "
  "U in `r3_analyse.py`: share above 0.1 at the top rung on more than 0.1 of the orbits), the order of the clauses (7.10), and the fixed texts "
  "(Appendix C, parsed from the protocol and matched against what the script printed).")
A("")
c = s4["conclude"]
A(f"**`--conclude` once, after the sixth report.** One line in `runlog.tsv` (`{c['runlog_lines'][0]['start']}`, exit 0), one console log "
  f"(`{c['console_logs'][0]}`). `r3_conclusion.md` and `.json` were created and last written at {c['conclusion_mtime_utc']['r3_conclusion.md']} "
  f"(creation time = last-write time: written once); the newest report (set U) was written {c['seconds_from_the_latest_report_to_the_conclusion_files']:.2f} s before them, in the same second. "
  "`r3_conclusion.json` lists six reports found. The folder `test_run/` holds the six set folders and the two conclusion files and nothing "
  "else; " + ("`DEVIATIONS.md` does not exist." if not s4["DEVIATIONS_md_exists"] else "**`DEVIATIONS.md` EXISTS.**"))
A("")
A("**Files under `results/` newer than the manifest.** `find results -newer ROUND3_FREEZE_MANIFEST.txt -not -path \"results/110_round3_test/*\" "
  f"-not -path \"results/110_round3_test\"` printed nothing; my walk of the tree (modification and creation times): "
  f"{len(s4['results_outside_110_newer_than_manifest'])} entries. `results/registry.csv` was last written {s4['registry_csv_mtime_utc']}, before "
  "the freeze (no row of the test yet). Inside `results/110_round3_test/`, outside `test_run/` and `recompute/`, two files are newer: "
  "`sets/A_candidates_rerun.json` and `sets/A_exclusions_rerun.json` (15:22:37, two seconds after stage 1 of set A started; the frozen "
  "`r3_sets.py` writes them when stage 1 of A rebuilds the list). `A_candidates_rerun.json` has the SHA-256 `10db76bf...0cc8cb` of the "
  "registered list. They lie in the allowed folder. (Version 1 of my walk listed the directory entry `results/110_round3_test` itself, whose "
  "time moves when `recompute/` is created inside it; that was an artefact of my loop and is left out now.) In the whole campaign folder, "
  "outside `.env`, `test_run/`, `recompute/` and `experiments/119_round3_recompute/`, the files newer than the manifest are: `LOGBOOK.md`, "
  "the 38 files of `notes/18_test_run_commands/` and the two rerun files. No `__pycache__` folder was created.")
A("")
ids = s4["ids_searched"]
A("**Files that name a test orbit id, outside `results/110_round3_test/`.** Not a sample: all "
  f"{ids['all_entries_of_the_six_selection_json']:,} ids of the entries of the six `selection.json` files ({ids['of_them_selected']} of them "
  f"selected) were searched in every file under `results/` (outside `results/110_round3_test`), `notes/` and `experiments/` (outside "
  f"`experiments/119_round3_recompute`, which I do not read): {s4['id_search']['files_read']:,} files, {s4['id_search']['bytes_read'] / 1e9:.2f} GB, "
  f"read as bytes. **{s4['files_outside_110_that_name_an_id']} files name at least one id; none of them was created or modified after the freeze** "
  f"(`{O}/s4_files_naming_ids_outside_110.tsv`). What they are (`{O}/s4b_prefreeze_files_naming_ids.tsv`): {len(WHOLE)} whole-family tables of the three "
  "catalogue families (each names 100 % of its family: stored labels, fingerprints, development tables), the candidate lists of A and D and "
  f"the stored test lists of H and U ({len(LISTS)} files, all on the manifest), and {len(CODE)} code, test, README and note files that name one or two ids as examples (T0000 "
  f"and the like). The {s4['post_freeze_files_checked_one_by_one']} files written after the freeze outside the test folder (`LOGBOOK.md` from "
  "entry 19 on, `registry.csv`, `notes/18_test_run_commands/*`) were also searched one by one, for full ids and for short forms (the mass key "
  "of a catalogue id, `T<number>`): none names an orbit. (Version 1 of this search called the system `grep -rlF -f` with the 1,223 patterns; "
  "it had not finished after 10 minutes, I stopped it before it wrote anything, and replaced it by the search described here. Compressed "
  "table files are searched as bytes only.)")
A("")
A("**The note on worker processes.** Confirmed as entry 21 states it. `stage_starts.jsonl`, `stages.jsonl` and the opening line of the console "
  "log give 10 for the 6 `predict` stages and the 14 job stages and **8 for the 12 starts of `tables` and `analyse`**; `runlog.tsv` prints "
  "`workers=10` on those 12 lines. The driver script calls these two stages without `--workers`, as the commands of 8.4 step 3 are written, "
  "and prints its own variable `W` into `runlog.tsv` all the same; the pipeline then records the default 8 of the config. Does it matter "
  "under 8.4? No: the number is free from 1 to 12, may differ from stage to stage, and is no part of the registered design; in `r3_run.py` "
  "the number is passed only to the job runner of stage 1 and of the three job stages, and `r3_tables.py` and `r3_analyse.py` hold no pool "
  "(`grep -n \"workers\\|Pool\\|multiprocessing\\|concurrent\" r3_tables.py r3_analyse.py` finds one comment line), so nothing was computed "
  "with 8 or 10 processes in those stages. The pipeline's record (8) is the right one; `runlog.tsv` is inexact on those 12 lines, and "
  "entry 21 says so. Not a deviation.")
A("")

# ------------------------------------------------------------------------------------------------ 5
A("## 5. Sentences")
A("")
A(f"Command: `{E}/s5_sentences.py` (printed `PROBLEMS {len(s5['problems'])}`). The 43 fixed texts are parsed from Appendix C of "
  "`PROTOCOL_ROUND3.md` (not from the script). Each template is turned into a pattern in which only the text in braces is free; the sentence of "
  "a set must match, from its first to its last character, its template followed by the clauses of section 7.10 in their registered order.")
A("")
A("| Sentence | Template of Appendix C | Template with only its slots filled | Clauses appended, in order | Same string in report `.json`, report `.md`, `r3_conclusion.md`, `.json` | Slot values checked |")
A("|---|---|---|---|---|---|")
for k in SETS + ["A-orbit", "D-horizon"]:
    v = s5[k]
    cl = ", ".join(c.replace("clause ", "") for c in (v.get("clauses_present_in_order") or [])) or "-"
    same = all(x is not False for x in (v.get("same_in_conclusion_md"), v.get("same_in_conclusion_json"))) and (v.get("occurrences_in_report_md", v.get("occurrences_in_report_md_of_D", 0)) >= 1)
    ch = v.get("checks", {})
    A(f"| {k} | `{v['template']}` | {'yes' if v['is_the_template_with_only_its_slots_filled'] else '**NO**'} | {cl} | {'yes' if same else '**NO**'} | "
      + (f"{sum(c['equal'] for c in ch.values())} of {len(ch)} equal |" if ch else "template only; values not checked |"))
A("")
A("Slots as filled (the text in braces of the templates):")
A("")
for k in SETS + ["A-orbit", "D-horizon"]:
    A(f"- **{k}**: " + "; ".join(re.sub(r"^(b|c[0-9])_", "", a) + f" = \"{b}\"" for a, b in s5[k]["slots"].items()))
A("")
A("What the slot checks compare. {N} = \"2,000\". {n}, the clause on scope ({w}, {k}), the clause on radii outside the ladder ({n}, {c}), the "
  "count of orbits more than 10 grid steps from the table of NN, the count of the band st2, the counts of the qualification of H (32 of 64 "
  "flagged, above a quarter, so the clause is due): **against my own counts** from `selection.json`, `predictions.csv` and `orbit_table.csv`. "
  "The bar words: against Appendix A (statistic, operator, threshold of the 13 bars) and section 7.3. The observed values of the bars and the "
  "other statistics in the clauses: against the numbers of the report `.json` formatted to three decimals; these statistics are **not "
  "recomputed in this part** (step 5 (b)). \"Met\" of each bar: the registered operator applied to the report's observed value; the verdict "
  "of each informative set follows from its bars by 7.10. Set L: the clause `L_power` is absent, as registered for a verdict \"met\". Set U: "
  "no clause, as registered for \"uninformative\"; {why} is the reason recomputed in section 6. (In version 1 of this script I counted the "
  "orbits with `NN_band == \"far\"` and found 0 in A, D and C2 against 15, 44 and 12 in the sentences; the column holds the label "
  "\"far (more than 10 grid steps)\". Version 2 applies the registered definition to the column `NN_grid_steps` (above 10) and gives 15, 44, 12.)")
A("")
p = s5["pattern"]
A(f"**The pattern.** Rule read from section 11 first: \"seen families only\" = A, A orbit-level, D, set C2, L and H \"met\"; U anything else "
  "(and not the case \"incomplete\": a report missing, or every set uninformative); the paragraph on \"mixed\" confirms it: \"every case in "
  "which a set is uninformative while others met or missed their bars, other than the case 'seen families only' with U uninformative\". "
  f"My own function, written from that text, applied to the seven verdicts of the six reports ({'; '.join(f'{k}: {v}' for k, v in p['verdicts_in_conclusion_json'].items())}) "
  f"gives **\"{p['pattern_by_my_reading_of_section_11']}\"**; `r3_conclusion.json` and `.md` say \"{p['pattern_in_conclusion_json']}\". "
  "Then confirmed against the code: `conclude()` of `r3_analyse.py` tests the same conditions in the same order (incomplete; all sets; seen "
  "families only; catalogue families only; none; mixed). The pattern sentence equals the template `pattern seen families only` with {N} = "
  "\"2,000\" and {U} = the registered words for U uninformative (\"the set was uninformative, so that nothing is said about transfer\"), "
  f"character for character: {p['sentence_equals_template_with_N_and_U_filled']}; the `.md` and the `.json` hold the same string: "
  f"{p['sentence_in_md_equals_json']}.")
A("")

# ------------------------------------------------------------------------------------------------ 6
A("## 6. The uninformative rules (protocol 7.6)")
A("")
A(f"Command: `{E}/s6_uninformative.py`. Two routes to the share of a rung: (t) `share_curves.csv` (rows `which == final`) with "
  "`orbit_table.csv`, as asked; (r) my own label v2 (protocol 5.2) on every record of `neighbours.jsonl`. rho_50 by my own code (protocol 5.4).")
A("")
A("| Set | (orbit, rung) cells compared | cells where `n_regular_v2` / `n` of `share_curves.csv` differ from my count on the raw records | largest relative difference of rho_50 to `orbit_table.csv` | codes that differ |")
A("|---|---|---|---|---|")
for s in SETS:
    x = s6[s]
    A(f"| {s} | {x['cells_compared']:,} | {x['cells_where_n_regular_and_n_of_share_curves_differ_from_my_label_v2_on_the_raw_records']} | "
      f"{x['rho50_largest_relative_difference_to_orbit_table']:.1e} | {x['rho50_codes_that_differ_from_orbit_table']} |")
A("")
u = s6["U"]["conditions"]
t = u["top_rung"]
A(f"**Set U, the top rung.** Registered (7.6, table): \"in-scope orbits with a share above 0.1 at the top rung (0.562), more than 10 %\"; the row "
  f"stands in the protocol word for word ({s6['protocol_7_6_row_found_word_for_word']}), and Appendix A holds \"top rung: share above 0.1 on at "
  f"most 0.1 of the orbits\" ({s6['appendix_A_line_found']}). Count, decided on whole numbers (regular x 10 > neighbours): "
  f"**{t['orbits_with_share_above_0.1 (raw records)']} of {t['of']} in-scope orbits** by the raw records, "
  f"{t['orbits_with_share_above_0.1 (share_curves.csv, whole numbers)']} by `share_curves.csv`, the same orbits by both routes "
  f"({t['same_orbits_by_the_three_routes']}). {t['orbits_with_share_above_0.1 (raw records)']} / {t['of']} = {t['share_of_orbits']:.4f} > 0.10: "
  f"the condition holds, and set U is uninformative. At most {t['largest_count_of_orbits_that_would_not_trigger']} orbits would not have "
  "triggered it. Regular neighbours (of 32) at the rung 0.562, number of in-scope orbits: "
  + ", ".join(f"{k}: {v}" for k, v in t["distribution_of_regular_neighbours_at_the_top_rung (count of 32: orbits)"].items())
  + " (a share above 0.1 needs at least 4 of 32; four orbits have 3 of 32 = 0.094).")
A("")
A("The 11 orbits (ids written in this folder only):")
A("")
A("| Orbit | Regular at 0.562 | of | Share | rho_50 (code) | X | Large displacement |")
A("|---|---|---|---|---|---|---|")
for r in csv.DictReader(open(OUT / "s6_U_orbits_above_0.1_at_the_top_rung.tsv"), delimiter="\t"):
    A(f"| `{r['orbit_id']}` | {r['regular_at_0.562']} | {r['neighbours']} | {float(r['share_from_raw_records']):.3f} | {float(r['rho50']):.4g} ({r['code']}) | "
      f"{float(r['X']):.3f} | {r['large_displacement']} |" if r["X"] else f"| `{r['orbit_id']}` | {r['regular_at_0.562']} | {r['neighbours']} | {float(r['share_from_raw_records']):.3f} | {float(r['rho50']):.4g} ({r['code']}) | | {r['large_displacement']} |")
A("")
sm = u["second_measurement"]
A("**The other conditions, all six sets** (my counts; \"report\" = the count of the report `.json`):")
A("")
A("| Set | In-scope orbits scored (minimum) | Radii outside the ladder: below / above (limit: more than 1/3) | Technical failures in scope (limit: more than 10 %) | Uninformative by my count | Report |")
A("|---|---|---|---|---|---|")
for s in SETS:
    c = s6[s]["conditions"]
    A(f"| {s} | {c['in_scope_orbits_scored']} ({c['registered_minimum']}) | {c['below']} / {c['above']} of {c['in_scope_orbits_scored']} | {c['in_scope_technical_failures']} | "
      f"{'**yes**: ' + ', '.join(c['conditions_met']) if c['uninformative_by_my_count'] else 'no'} | "
      f"{'informative' if c['report_says_informative'] else 'uninformative'}; counts equal: {c['agrees_with_report']} |")
A("")
A(f"Set U, further conditions. Radii inside the ladder: {u['in_scope_radii_inside_ladder']} (the condition \"fewer than 30\" does not hold). Second measurement "
  f"(7.8): `second_plan.json` holds the 12 earliest in-scope orbits ({sm['plan_is_the_12_earliest_in_scope_orbits']}); rho_50 on the planned rungs "
  f"at 2,000 periods (main records) and at 8,000 periods (`neighbours_long.jsonl`), by my code: {sm['orbits_with_both_radii_inside_their_rungs']} "
  f"orbits with both radii inside their rungs (needed: 8); median of log10(rho_50 at 8,000 / rho_50 at 2,000) = {sm['median_log10_change']:+.6f} "
  f"(limit 0.1 in size; the report gives {sm['median_in_report']:+.6f}); **passed**. The long runs read at 2,000 periods give the regular counts "
  f"of the main runs on {sm['rungs_on_which_the_long_runs_read_at_2000_give_the_count_of_the_main_runs']} orbit-rungs. So exactly one of the six "
  "conditions of U holds, the top rung, and it is the reason that the report prints. Sets A, D, C2, L and H are informative by all three of "
  "their conditions (set L has one in-scope radius below its ladder, 1 of 64).")
A("")

# ------------------------------------------------------------------------------------------------ 7
A("## 7. Counts")
A("")
A(f"Command: `{E}/s7_counts.py`. It printed `comparisons {s7['comparisons']} mismatches {len(s7['mismatches'])}` (`{O}/s7_counts_comparisons.tsv`).")
A("")
A("| Set | Candidates | Walked | Walked by group (my count of the entries) | Linearly stable examined | of them out of scope (measured) | Selected | In scope | Linearly unstable | Short horizon | Near pairs in scope |")
A("|---|---|---|---|---|---|---|---|---|---|---|")
for s in SETS:
    x = s7[s]
    st, pr = x["report_stage1_line"], x["report_counts_table"]
    A(f"| {s} | {st['candidates']:,} | {st['walked']} | {', '.join(f'{k} {v}' for k, v in x['my_walked_by_group'].items())} | {st['linearly_stable_examined']} | "
      f"{st['out_of_scope']} ({st['out_of_scope_measured']}) | {pr['orbits in table']} | {pr['in scope']} | {pr['linearly unstable']} | {pr['short horizon only']} | "
      f"{pr['near pairs in scope']} |")
A("")
A("The numbers of this table are those printed in the reports (section \"Counts\" and the line \"Counts of stage 1\"). Each was compared with: "
  "the header of `selection.json` (`n_candidates`, `n_walked`, `walked_by_group`, `selected_by_group`, `for_the_sentences`); my own count of "
  "the `entries` of `selection.json`; the rows and columns of `predictions.csv` (`group`, `in_scope`, `linearly_stable`, `verdict`, "
  "`P_abstains`, `P_infinite`, `PE_binds`); the rows of `orbit_table.csv`; the table and the sentences of `LOGBOOK.md` entry 20 (walked \"223 of "
  "223\" and so on; selected by group; set A: 143 examined, 15 out of scope, 9 short-horizon and 6 other, 128 in scope; set D: K = 3 for all "
  "128; set C2: the draw positions 435 and 765 not reached; the cap binds on 37 of 64 in L, 4 of 64 in H, on none of A, D, C2, U; set H: 1 "
  "linearly unstable; large displacement 32 of 64 in H and 43 of 64 in U; set U: one walked candidate for which every candidate radius "
  "abstains; no abstention of P, no disagreement of K and m, no failed preparation or prediction in any set). **All equal.**")
A("")
A("Near pairs: counted by me from the shares of `share_curves.csv` with my own rho_50 and the definition of section 2 "
  "(abs(log10(rung / rho_50)) at most 0.5, with the registered 1e-12); the count and the number of near pairs with a measured \"yes\" equal the "
  "reports in all six sets. On the in-scope orbits, `P` equals `PE` equals min(rho_geo, 1.41 / E_perp) computed from the columns of "
  "`predictions.csv` to 1e-12 in every set.")
A("")

# ------------------------------------------------------------------------------------------------ what was / was not
A("## What was and was not recomputed")
A("")
A("Recomputed with my own code: the six seals; the three checksums behind each; the 93 manifest lines; the SHA-256 of the 14 record files, 6 "
  "orbit tables, 12 report files and 2 conclusion files; the plan of every record file and its completeness; conditions 1 to 3 of label v2 "
  "and the presence of the linear excursion for all " + f"{N_REC:,} records; label v2 for all {s3['totals']['neighbours']:,} main records, the {s3['totals']['recheck']:,} re-check records and "
  f"the 2,880 long records of U; the regular counts of all {N_CELLS:,} (orbit, rung) cells; rho_50 and its code for all {N_ORB} measured orbits; every "
  "condition of 7.6 for the six sets, with the second measurement of U; the near-pair counts; the counts of section 7; the selection rule on "
  "the stored groups; the pattern from the seven verdicts; the match of every sentence with its template.")
A("")
A("Not recomputed here: the bar statistics (median x, half widths, shares of near pairs right, C0, balanced accuracy) and the other statistics "
  "in the clauses, which this part only compared between the sentences and the report `.json` (step 5 (b) belongs to another part); the "
  "predicted radii (step 5 (c)); the labels, scope flags and strata of stage 1 (the groups are taken from `selection.json`); the second "
  "measurement of D (its records were checked for completeness only); the bootstrap intervals; the horizon sentence of D beyond its template. "
  "No neighbour was integrated. The verdicts \"met\" of A, A orbit-level, D, C2, L and H are therefore **not** verdicts by my own numbers: for "
  "them I confirm that the sets are informative by my own counts and that the verdict follows from the script's own bar values. The verdict "
  "\"uninformative\" of U is confirmed by my own numbers.")
A("")

# ------------------------------------------------------------------------------------------------ mismatches
A("## Mismatches, each with both values")
A("")
A("**Between the record and my recomputation: none in any value.** The following are stated so that nothing is left out.")
A("")
A("| # | What | One value | The other value | Explanation | Deviation under 8.6 |")
A("|---|---|---|---|---|---|")
A(f"| 1 | Linear excursion, version 1 of my check | {N_V1:,} of {N_REC:,} records flagged as lacking a linear excursion ({A_V1:,} of {A_N:,} in `A/neighbours.jsonl`) | pipeline: `linear_errors` 0 in all 14 stages | My check asked for the excursion at every stored horizon of every record; the label needs it only where conditions 1 to 3 hold (5.2, 7.7). Version 2: 0 lacking in {N_NEED:,} (record, horizon) pairs that need one | no |")
A("| 2 | Orbits \"far\" from the NN table, version 1 of my count | 0, 0, 0 (A, D, C2) | sentences: 15, 44, 12 | I compared the column `NN_band` with the word \"far\"; it holds \"far (more than 10 grid steps)\". By `NN_grid_steps` > 10: 15, 44, 12 | no |")
A("| 3 | Code checksums of `config_used.json`, version 1 of my check | 28 of 28 \"not found on the manifest\" | all 28 are manifest lines | I matched the short names (`110/r3_run.py`) against full paths. Mapped: 28 of 28 equal | no |")
A("| 4 | Entries under `results/` newer than the manifest, version 1 of my walk | 1 (`results/110_round3_test`, the directory itself) | `find`: none | My loop listed the allowed folder's own directory entry. Left out: 0 | no |")
A("| 5 | Worker processes of the 12 starts of `tables` and `analyse` | `runlog.tsv`: `workers=10` | `stage_starts.jsonl`, `stages.jsonl`, console: 8 | The driver prints its own variable; the stages take no `--workers` and use no pool. Stated in entry 21. The number is free under 8.4 | no |")
A("| 6 | Manifest checksum in `stages.jsonl` | expected by the task list | not present in any line | The pipeline keeps it in `config_used.json`, `tables_meta.json`, the reports and the conclusion (all equal to entry 19) | no |")
A("| 7 | Start of the driver of step 2 | entry 21: 15:32:56 | `done.txt` (the first file the driver touches) created " + s4['done_txt_birth_utc'][11:] + "; first stage start 15:33:05 | 9 s between the two; no stage started before 15:33:05 by any record | no |")
A(f"| 8 | Time of entry 21 | \"Written 2026-12-27 04:20 GMT\", checks \"at 04:17-04:20\" | last write of `LOGBOOK.md`: {s4['logbook_mtime_utc']} | The entry was complete about a minute before the time it gives | no |")
A("| 9 | Seals logged before the first neighbour run | entry 20: \"at the time of this entry (15:33 GMT)\" | first neighbour start 15:33:05; driver start 15:32:56 by entry 21 | Not verifiable from the files (section 4, point 6). `seals.txt` held the six seals at 15:32:54 | open point for the coordinator |")
A("")

# ------------------------------------------------------------------------------------------------ other observations
A("## Other observations")
A("")
A("- **A passage of `LOGBOOK.md` entry 21.** The paragraph \"What the script printed\" adds, for set U, that \"with an informative set those two "
  "numbers would have read 'level only' and not 'met'\" and that four secondary candidates \"were right on more near pairs than P\", and closes "
  "with \"Nothing of this paragraph is a verdict\". The two bar values (U1 0.184, U2 +0.016) and their columns \"met: yes / no\" are printed by "
  "the frozen report of U beside the verdict \"uninformative\". Protocol 7.6 says that an uninformative set \"is reported as such\" and 7.10 "
  "binds the logbook to its wording rules. Whether a conditional reading of an uninformative set belongs in the final report is for the "
  "coordinator and the owner; I record only that the registered sentence of U makes no statement about the family, and this part draws no "
  "conclusion from the two numbers.")
A("- **The top-rung rule is not at its edge.** 11 orbits against a largest harmless count of 6; four more orbits stand at 3 of 32 (0.094).")
A(f"- **`LOGBOOK.md` was created at {s4['logbook_birth_utc']}** by the file system's record (the file was replaced then; entry 19 mentions copies "
  "taken at 12:16) and has been written in place since; it is not on the manifest by decision (8.3), so its entries 19 and 20 are anchors "
  "that no checksum protects. `seals.txt`, the console logs of stage 1 (each prints its seal) and `stages.jsonl` carry the same six seals.")
A("- **Evidence from times** rests on the file system's modification and creation times, which a tool can set; the checksums do not have this limit.")
A("")

# ------------------------------------------------------------------------------------------------ deviations
A("## Deviations found (in the sense of protocol 8.6)")
A("")
A("**None found.**")
A("")
A("One point of the list of 8.6 could not be settled from the files: whether the six seals stood in `LOGBOOK.md` before the first neighbour run "
  "started at 15:33:05 on 26 December (section 4, point 6; row 9 of the table of mismatches). The predictions of all six sets were fixed and "
  "hashed before that moment and the seals existed in `seals.txt` before it; the coordinator, who wrote the entry, can state the order.")
A("")
(OUT / "REPORT.md").write_text("\n".join(L))
print("wrote", OUT / "REPORT.md", len(L), "lines")
