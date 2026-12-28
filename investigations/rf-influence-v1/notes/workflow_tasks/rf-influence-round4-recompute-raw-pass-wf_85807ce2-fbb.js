export const meta = {
  name: 'rf-influence-round4-recompute-raw-pass',
  description: 'Round 4: a second, independent pass of the recomputation that starts from the raw neighbour records (shares, labels, completeness, chain), built and tried on development records only, before step 3 of the test',
  phases: [
    { title: 'Build', detail: 'raw-record pass from the protocol text' },
    { title: 'Check', detail: 'adversarial read' },
  ],
}
const ROOT = '/Users/bob/Developer/3body/wp1-wp4-demo-v1/investigations/rf-influence-v1'
const SCR = '/private/tmp/claude-501/s/728465154207/scratchpad/r4rawpass'
const COMMON = (label) => `
You are one agent of a research campaign on the planar three-body problem (campaign folder ROOT = ${ROOT}). Your label: ${label}. The coordinator is another AI (Claude). Run NO git command. Python: ROOT/.env/bin/python -B with PYTHONDONTWRITEBYTECODE=1 exported and RFI_UNSEAL_LOCKBOX unset. Scratch folder: ${SCR}/${label}/ (create it). AT MOST 2 PROCESSES: the long runs of the test use 8 cores now.
STATE (28 December 2026, about 06:20 GMT). Round 4, the last round, is FROZEN (LOGBOOK.md entry 36) and its test is RUNNING: predictions sealed (entry 38), main runs done (entry 39), long runs under way; step 3 (the analysis) has NOT been made. Protocol: PROTOCOL_ROUND4.md (section 13.5 defines the independent recomputation; sections 4 and 10 define the outcome label, the shares, the measured radius and the horizon tables); file formats: experiments/137_round4_test/INTERFACE.md. A first pass of the recomputation exists: experiments/141_round4_recompute/recompute.py (by another agent); it starts from the stage tables (share_curves.csv, orbit_table.csv, horizon tables) and does not read the raw records. YOUR PASS IS THE OTHER HALF and is independent of that agent: do not read recompute.py, rc_compare.py or their README before your own code is written and frozen.
HARD RULES:
1. NOTHING OF THE TEST RUN: do not open, list in detail, hash or read any file under results/137_round4_test/test_run/ or results/137_round4_test/manifest_checks/. Build and try on DEVELOPMENT records only: results/137_round4_test/rehearsal_dev/ (the rehearsal on development stand-in sets Kdev, U4dev, N2dev, N3dev, N1dev: neighbours.jsonl, recheck_tol.jsonl, neighbours_long.jsonl, recheck_long.jsonl or whatever INTERFACE.md names, with the stage tables formed from them, chain.jsonl, stages.jsonl, seals). Do not open anything under results/133_round4_pilot/pilot/ or results/131_round4_families/.
2. AFTER THE FREEZE NO LISTED FILE MAY CHANGE: edit NOTHING that ROUND4_FREEZE_MANIFEST.txt lists (grep before you touch a file), write nothing under results/137_round4_test/, never edit LOGBOOK.md, run no builder of experiments/139_round4_freeze, do NOT run the test files of experiments/137_round4_test, start no stage of the pipeline with config_round4.json. Python with -B always.
3. Wording: plain declarative English; "regular over 2,000 periods"; "linearly stable" / "linearly unstable"; no "proves", "validated", "confirmed", "works". Report faithfully what you did and did not check.
`
const RESULT = {
  type: 'object',
  properties: {
    summary: { type: 'string' },
    files_written: { type: 'array', items: { type: 'string' } },
    numbers_a_coordinator_needs: { type: 'array', items: { type: 'string' } },
    open_points: { type: 'array', items: { type: 'string' } },
  },
  required: ['summary', 'files_written', 'numbers_a_coordinator_needs', 'open_points'],
}
const FIND = {
  type: 'object',
  properties: {
    summary: { type: 'string' },
    findings: { type: 'array', items: { type: 'object', properties: {
      severity: { type: 'string', enum: ['blocker', 'major', 'minor'] }, where: { type: 'string' }, what: { type: 'string' }, evidence: { type: 'string' }, proposed_fix: { type: 'string' } },
      required: ['severity', 'where', 'what', 'evidence', 'proposed_fix'] } },
    not_checked: { type: 'array', items: { type: 'string' } },
  },
  required: ['summary', 'findings', 'not_checked'],
}
phase('Build')
const build = await agent(COMMON('raw-pass-build') + `
YOUR TASK: build the raw-record pass of the independent recomputation (protocol 13.5: (a) the chain of checksums; (b) the tables formed again from the raw records). You own the new files ROOT/experiments/141_round4_recompute/raw_pass.py and RAW_PASS_README.md and the new folder ROOT/results/141_round4_recompute/raw_pass/ (do not touch the other files of experiments/141_round4_recompute or results/141_round4_recompute).
WHAT IT DOES, for a run folder (rehearsal now; the test run later), per set that is run:
 1. THE LABEL AGAIN: for every record of neighbours.jsonl (and of the re-check file, and of the long-run and long re-check files) form the outcome label v2 at each horizon the record holds, with the FROZEN label function experiments/100_label_repair/label_v2.py (it is frozen code of round 3, on the manifest, the registered definition of the label: importing it is right; protocol 4.2 says what it reads). Read how the pipeline's stage tables apply it ONLY from INTERFACE.md and the protocol, not from r4_tables.py: if those texts do not determine something (which field is the linear excursion, which horizon key, what "complete" means, how a missing record counts), write down what you took, and only then, after your first version is frozen (copy with SHA-256 and time in your results folder), read r4_tables.py to explain differences; a difference that comes from the pipeline departing from the protocol is reported, not absorbed.
 2. THE SHARES AND COMPLETENESS AGAIN: per orbit and rung the number of neighbours planned, with a record, and regular over the horizon; compare with share_curves.csv (and share_curves_long.csv per horizon) cell by cell on whole numbers; per orbit "complete" (every planned neighbour has a usable record) against the column complete of orbit_table.csv and complete_long of horizon_table.csv; the number of planned neighbours per rung (32 in the test; the rehearsal may differ: read the config) and the rungs of the set's ladder against the config; the planned rungs of each horizon orbit against horizon_plan.json.
 3. THE MEASURED RADIUS AGAIN: rho_50 and its code from your shares (protocol 4.4) against the columns of orbit_table.csv, and per horizon against horizon_table.csv.
 4. THE RE-CHECK: per set the number of re-checked neighbours and of labels that change between regular and not regular, against what stage tables recorded (stages.jsonl) and the orbit table's columns.
 5. THE LONG RUNS AT 2,000 PERIODS: the label of each long run at 2,000 periods against the label of the same neighbour in the main runs (horizon condition (d)); the per-neighbour rows of horizon_neighbours.csv against your labels.
 6. THE CHAIN: every line of chain.jsonl against the SHA-256 of the record file it names; with --logbook, whether each of those checksums stands in LOGBOOK.md (for the test run the coordinator logs them: the main-run ones are in entry 39); the seal lines 1, 2, 4, 5 and 6 to 9 of each set's predictions.sha256 against the files they name (protocol section on the seal; line 3 is a digest of prediction inputs: form it again if the protocol or INTERFACE.md gives the recipe exactly, otherwise say that it is not checked); seals_anchor.json against the seals; with --manifest, config_sha256 and manifest_sha256 of seals_anchor.json against the manifest and its config line.
 7. NO PREDICTION ENTERS: the pass reads no predicted radius and compares nothing with one (it may hash predictions.csv for the seal). Say so in the output.
OUTPUT: raw_pass_<set>.json with every count, and RAW_PASS_REPORT.md: per set the cells compared and differing in each of the seven parts, every difference listed (orbit, rung, neighbour), exit code 0 only if nothing differs and every checksum check passes. It must refuse to write inside the run folder. Memory: the record files are large (tens of thousands of JSON lines per set): stream them.
COMMAND LINE: experiments/141_round4_recompute/raw_pass.py --run-folder <folder> --config <config> --out <folder> [--manifest ROUND4_FREEZE_MANIFEST.txt] [--logbook LOGBOOK.md].
TRY IT NOW on results/137_round4_test/rehearsal_dev/ with experiments/137_round4_test/config_rehearsal.json, output under results/141_round4_recompute/raw_pass/rehearsal_dev/. The rehearsal reused stored round-3 records for the main runs (INTERFACE.md and the pipeline README section 5 say how: the record files there may hold reused records with a marker) and ran its long runs fresh; expect agreement, and explain every difference before you change anything.
Return: cells compared and differing per part and set on the rehearsal; every difference with its cause; what the texts did not determine and what you took; the SHA-256 of the frozen first version and of the final raw_pass.py; the exact one-line command for the test run (run folder results/137_round4_test/test_run, config experiments/137_round4_test/config_round4.json, --manifest, --logbook, --out results/141_round4_recompute/raw_pass/test_run, console output kept in a file beside it), and its exit codes.`, { label: 'raw-pass-build', phase: 'Build', schema: RESULT })
phase('Check')
const check = await agent(COMMON('raw-pass-check') + `
YOUR TASK: an adversarial read of the raw-record pass that the agent raw-pass-build wrote: experiments/141_round4_recompute/raw_pass.py with RAW_PASS_README.md and results/141_round4_recompute/raw_pass/. You edit nothing in the campaign folder. Its return: ${JSON.stringify(build)}
1. Does raw_pass.py form the label with the frozen label_v2.py as protocol 4.2 defines the label (which fields, which thresholds, which horizon), and the shares, completeness and rho_50 as protocol 4.3 and 4.4 say? Check against the TEXT with made-up records and hand answers (a neighbour without a record; a record with the status of an error; a label that needs the linear excursion; a share exactly one half; a radius below and above the ladder; a recrossing share curve). Does it import anything from experiments/137_round4_test (it must not, except nothing; label_v2.py of experiment 100 is allowed)?
2. Can it miss what it is for? Plant faults in a scratch COPY of one rehearsal set (never in the campaign folder): one label flipped in share_curves.csv (a count changed by 1), one orbit's complete flag changed, one rho_50 changed in the last digit, one record line removed from neighbours.jsonl, one record's energy error raised above 1e-9, one line of chain.jsonl changed, one seal line changed, one horizon_neighbours row changed; run raw_pass.py on each copy and say whether each fault is found and named, and with which exit code.
3. Run it yourself on the rehearsal record (output to your scratch folder) and confirm the reported counts.
4. The command for the test run: read it against the layout of a test run in INTERFACE.md (you may not open the test run): what will it do with set N1 (not_run.json only), with the 12 hierarchical members of N2, with the linearly unstable orbits, with a ladder of 11, 14, 17 or 23 rungs and 32 neighbours per rung, with the horizon lists of 24 orbits? Is anything in it specific to the rehearsal (reused records, made-up config entries) that will break or mislead on the test? Time and memory on files of 30,000 to 36,000 records per set (measure on the largest rehearsal file and scale).
5. Freeze rule: shasum -a 256 -c ROUND4_FREEZE_MANIFEST.txt from ROOT gives every line OK; nothing written under results/137_round4_test/.
Severity: blocker = the pass would report agreement where the tables are wrong, or cannot run on the test; major = must be repaired before it is run on the test; minor = the rest. For each blocker or major finding give the exact repair.`, { label: 'raw-pass-check', phase: 'Check', schema: FIND })
return { build, check }
