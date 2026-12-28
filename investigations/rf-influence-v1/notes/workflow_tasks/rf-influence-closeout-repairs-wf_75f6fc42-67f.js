export const meta = {
  name: 'rf-influence-closeout-repairs',
  description: 'Apply the completeness review: seal repair, replication documentation, stale report text, and an adversarial check of the corrected top-level report',
  phases: [{ title: 'Repair' }, { title: 'Verify' }],
}
const ROOT = '/Users/bob/Developer/3body/wp1-wp4-demo-v1/investigations/rf-influence-v1'
const RULES = `
Campaign folder: ${ROOT} (all paths below are relative to it). Read notes/11_completeness_review.md first; it is the review you are acting on. Python: .env/bin/python. Run heavy commands with nice -n 5; the machine is shared.

Hard rules:
- Never set the variable RFI_UNSEAL_LOCKBOX. Never print, open in a pager, or read into your context the values of stability fields (flags, multipliers, stability indices, stable/unstable counts) of the still-sealed subsets spatial10059, pianotrio, unequal1349, free24582, free_selfdual236. When a file may hold such values, work only through scripts that handle the values without printing them, and inspect structure by key names and counts only.
- Do not edit: PROTOCOL.md, LOGBOOK.md, CHARTER.md, REPORT.md, anything under results/080_lockbox/, and any file listed in experiments/080_lockbox/FREEZE_MANIFEST.txt (check the list before editing any file under src/, data/, env/ or experiments/080_lockbox/). If a fix needs a frozen file, do not make it; list it under not_done with the exact change for the next freeze.
- Do not run git commands that change state (no add, commit, stash, checkout, reset). Do not delete result files.
- Wording in anything you write: "linearly stable" / "linearly unstable", never an unqualified "stable"; no "novel", "new discovery", "proves", "forever" for a measured quantity. Plain sentences, define terms, exact file paths.
- Stay inside your own task's files. Other agents are editing other files of the folder at the same time; the split is given below.
- Your final answer is data for the coordinator: what you changed (file by file), what you verified and how, what you did not do and why.`
const OUT = { type: 'object', properties: {
  summary: { type: 'string' },
  files_changed: { type: 'array', items: { type: 'string' } },
  verified: { type: 'array', items: { type: 'string' } },
  not_done: { type: 'array', items: { type: 'string' } },
  issues: { type: 'array', items: { type: 'string' } },
}, required: ['summary', 'files_changed', 'not_done', 'issues'] }

phase('Repair')
const tasks = [
  { key: 'seal', prompt: `You repair the seal on stability data (findings 2 and 4 of notes/11_completeness_review.md).${RULES}

Your files: everything under data/ that is not frozen; experiments/003_dev_labels/label_dev.py; experiments/012_canonical/ (script 03_validate_rules.py, README, design note); a new file data/SEALED_FILES.md.

Do:
1. Finding 2a. For each of the six stored files outside a sealed/ folder (data/liliao_large/validation.json, validation_full.json, extra_checks.json; data/hristov/validation.json, validation_checkpoint.jsonl, crosscheck.json): move the original into the sealed/ folder of its source (create data/hristov/sealed/ with a README.txt modelled on data/liliao_large/sealed/README.txt), and leave in its place a copy from which every record and every summary that belongs to a lock-box subset is removed. Decide which subsets are lock-box from rfi.catalog.TIERS (import it; do not guess). Before the opening the family liliao_large/nonhier135445 was lock-box and it is now opened: keep its records out of the stripped copies as well and say so. Write the stripping as one script, data/strip_sealed_copies.py, that works on key names and subset names, prints only counts, and can be re-run. After it, confirm by counting key names (grep -c style, no values shown) that no lock-box subset name remains in a stripped copy, and that the sealed originals hash to what they hashed before the move (take SHA-256 before and after).
2. Finding 2b. Apply the one-line fixes to the scripts that are not frozen (validate.py, duplicate_check.py, extra_checks.py of liliao_large; validate.py, crosscheck.py, loader.py's command-line printing of hristov; experiments/003_dev_labels/label_dev.py). Read each script around the named lines first and adapt the fix so the script still runs for development-tier subsets; check with python -m py_compile and, where cheap and safe, a dry run on a development-tier subset only. Do not run any of these scripts over a lock-box subset. For frozen files (data/liliao_large/loader.py, src/rfi/catalog.py) write the exact change under not_done.
3. Finding 4. Write data/liliao_large/duplicate_groups_ids.json holding only the key ids of each group of the sealed duplicate_check.json (by script, without printing other keys), point experiments/012_canonical/03_validate_rules.py at it, and correct the path in the README and design note of experiment 012. Do not run the script if it writes under results/ and takes long; py_compile it and test the changed read in isolation.
4. Write data/SEALED_FILES.md: a table of every file that holds stability data of a lock-box subset, where it now lies, which script wrote it, and the rule (do not open before the opening of that subset). Include what notes/11 finding 2 says about prose that states sealed flag counts, and about finding 2c (the seal accepts any non-empty value) as an open item for the next freeze.
5. Run the test suite (.env/bin/python -m pytest tests -q from the campaign folder) and report the count.` },
  { key: 'repl', prompt: `You complete the replication documentation (findings 3, 7, 12, 13 and section 9 of notes/11_completeness_review.md).${RULES}

Your files: REPLICATION.md; READMEs under experiments/ (except experiments/012_canonical/, which another agent edits, and nothing frozen under experiments/080_lockbox/ - its README.md is not in the freeze manifest and may be edited, check the manifest); experiments/081_postfreeze_subset/run_subset.py docstring only; new stored outputs under results/000_prototype_figure8, results/001_clock, results/002_routh_symbolic, results/004_K_truncation; notes/external/; a new pytest.ini in the campaign folder.

Do:
1. Append the text of section 9 of notes/11 to REPLICATION.md as its section 7. Before appending, check every command, path, file name and number in that text against the folder (does the script exist, does it take those arguments, does the output file exist) and correct what is wrong. Change REPLICATION.md's title, first paragraph and its section "Not covered here" so that they describe a document covering both the development phase and the sealed-data run; keep everything else of the existing text.
2. Finding 3: add experiments/081_postfreeze_subset/README.md (purpose, the exact command that was run on 25 December 2026 as far as the folder shows it, arguments as the code really takes them, outputs, run time, the fact that 42 earlier targets came from an interrupted run of the frozen driver and cannot be regenerated on purpose). Correct the docstring of run_subset.py to match the code. Say plainly in REPLICATION.md section 7 which command lines were not recorded at the time.
3. Finding 7: run each print-only script once and store its output (routh_from_tidal_table.py, check_lib.py, proto_mp.py, clock_proto.py, k_trunc_fig8.py) as results/<experiment>/stdout_<script>.txt with a first line giving the command and date (25 December 2026). If a script would take more than 20 minutes, do not run it; say so. Add a README of a few lines to each of experiments/000_prototype_figure8, 001_clock, 002_routh_symbolic, 003_dev_labels, 004_K_truncation: purpose, command, run time, output, and the logbook entry that reports it.
4. Finding 12: correct each stale statement of the table in the named README (not the row for experiments/012_canonical and not CHARTER.md).
5. Finding 13: copy ../../reports/Three body regularity hypothesis.md and the folder ../../research_notes/Three body figure eight tables/ into notes/external/ with a README.md saying where each comes from and the date of the copy.
6. Add a pytest.ini to the campaign folder that reproduces the settings the tests rely on from ../../pytest.ini (read it; keep it minimal), then run .env/bin/python -m pytest tests -q from the campaign folder and report the count.` },
  { key: 'partB', prompt: `You bring REPORT_part_B.md up to date and re-check it (finding 6 of notes/11_completeness_review.md).${RULES}

Your files: REPORT_part_B.md; notes/09_report_part_B_factcheck.md (append only).

Do:
1. Apply the five replacements of the table "Sentences of REPORT_part_B.md that are stale" in section 5 of notes/11, and rows 6 and 7 of the first table of that section (the range of the measured radius; the order-3 Taylor expansion). Line numbers may have moved: find each sentence by its text. Before applying a replacement, check each number in it against the file it names.
2. REPORT_part_B.md was fact-checked when it had 608 lines (notes/09). Everything inserted since has not been checked: the block "Results of Amendment 3" in section 7 (including a list of caveats added on 25 December after 12:38), and any sentence you change in step 1. Check every number and every factual statement of those parts against results/090_replication/analysis_amendment3/summary.json and tables.md, results/090_replication/R2b/ and R4/ (set.json, budget.json, config_used.json), results/083_opening1_remeasure/, experiments/090_replication/README.md section 11, and PROTOCOL.md Amendment 3. Recompute rather than trust where a recomputation is cheap (for example Spearman correlations from the orbit_table_*.csv files, counts of horizons, the count of orbits of the figure-eight family). Correct what is wrong in REPORT_part_B.md.
3. Read REPORT_part_B.md once from top to bottom for statements that the Amendment 3 results or the corrections of notes/10_report_top_factcheck.md have made stale or contradictory (for example a description of the sealed family as never looked at, "second mass family" used for roadmap_case2, "three amendments"), and correct them.
4. Append to notes/09_report_part_B_factcheck.md a dated section "Addendum, 25 December 2026: parts added after the first check" with one table row per item checked (location, what it says, what the source says, source file, verdict, change made).` },
]
const repairs = await parallel(tasks.map(t => () => agent(t.prompt, { label: `repair:${t.key}`, phase: 'Repair', schema: OUT })))

phase('Verify')
const VER = { type: 'object', properties: {
  residual: { type: 'array', items: { type: 'object', properties: {
    location: { type: 'string' }, says: { type: 'string' }, source_says: { type: 'string' }, source: { type: 'string' }, replacement: { type: 'string' } },
    required: ['location', 'says', 'source_says', 'replacement'] } },
  checked_count: { type: 'number' }, notes: { type: 'string' } }, required: ['residual', 'checked_count'] }
const verify = await agent(`You are an adversarial checker. The coordinator rewrote REPORT.md after the fact-check in notes/10_report_top_factcheck.md (113 items, 49 needing change) and after section 5 of notes/11_completeness_review.md (13 statements). Your job is to find what is still wrong in the present REPORT.md, not to confirm it.${RULES}

You edit nothing. Read REPORT.md as it is now, and:
1. For each of the 49 items of notes/10 that are not marked OK, and each of the 13 rows of section 5 of notes/11, decide whether the present text has dealt with it. List every one that is not dealt with, or dealt with in a way that brings in a new error.
2. The rewrite introduced numbers that were not in the version that was fact-checked. Check each against the result files, by recomputation where cheap: "0.51 [0.32, 0.66]" on 76 orbits; "97 of 101" and "99 of 101"; the exploratory rank correlations 0.84, 0.23, 0.85; "63 of the 141", "37", "26", "15"; "27 of 276" and "26 of the 27"; medians 0.87 and 0.74; "160", "761", "50" of 971; "7 further records" with margins 2e-55 to 2e-34; "121,213" and "917"; "538 of 4,226"; "97%"; "to 1e-6 on the 1,821 development orbits"; "2,244 of the 2,248"; "210", "4", "6" of 220; the S2 formula as printed against src/rfi/normal_form.py (functions resonance_action and scores) and experiments/060_twist_dev/README.md. Sources: results/080_lockbox/liliao_large__nonhier135445/analysis/ (orbit_table.csv, tables.md, verdicts.json, summary.json), results/084_opening1_diagnosis/, results/082_opening1_recompute/, results/090_replication/analysis_amendment3/, results/010_label_audit/, results/020_hill_dev/, results/061_twist_stab971/, REPORT_part_A.md, REPORT_part_B.md.
3. Read the lede (the paragraph under the italic note) and section 5 as a sceptical referee would. Does any sentence claim more than the tables support? Is anything a reader needs in order to weigh the result left out?
Return every residual problem with exact replacement text. Return an empty list only if you found none after doing all three steps.`, { label: 'verify:report', phase: 'Verify', schema: VER })
return { repairs, verify }
