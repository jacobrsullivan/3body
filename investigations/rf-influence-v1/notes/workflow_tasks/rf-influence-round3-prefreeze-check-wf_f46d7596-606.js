export const meta = {
  name: 'rf-influence-round3-prefreeze-check',
  description: 'Round 3: last independent check before the freeze (test-run path, repairs, cold read), then fixes and a confirmation',
  phases: [
    { title: 'Verify', detail: 'three independent checks of the repaired protocol and pipeline' },
    { title: 'Fix', detail: 'apply confirmed findings, rerun tests, rehearsal and list stage' },
    { title: 'Confirm', detail: 'check the fixes against a snapshot taken before them' },
  ],
}

const ROOT = '/Users/bob/Developer/3body/wp1-wp4-demo-v1/investigations/rf-influence-v1'
const SNAP = '/private/tmp/claude-501/s/728465154207/scratchpad/prefreeze_snapshot'

const COMMON = `
You work inside the research campaign folder ${ROOT} (call it ROOT). It is an untracked folder of a git worktree; run NO git command at all.
Python: always ROOT/.env/bin/python with -B and PYTHONDONTWRITEBYTECODE=1 (see ROOT/REPLICATION.md section 1). Tests: ROOT/.env/bin/python -B -m pytest ... -q -p no:cacheprovider.

STATE (26 December 2026, about 12:20 GMT). DEVELOPMENT PHASE. Round 3 of the campaign is about to be frozen. Nothing is frozen yet: ROOT/ROUND3_FREEZE_MANIFEST.txt does not exist and ONLY THE COORDINATOR may ever write it. No orbit of a test set has been labelled, prepared, predicted or measured.
Read first, in this order:
- ROOT/LOGBOOK.md entries 16, 17 and 18 (entry 18 = what the build run delivered, the coordinator's decisions on the open points, the weak points known before the freeze).
- ROOT/PROTOCOL_ROUND3.md (the protocol that is about to be frozen; 909 lines) and ROOT/experiments/110_round3_test/README.md.
- ROOT/notes/15_round3_review_response.md (the 45 findings of three adversarial reviews and what the repair did); the reviews are ROOT/notes/14_round3_redteam_leakage.md, _statistics.md, _code.md.
- As needed: ROOT/notes/13_round3_statistics.md, ROOT/results/112_round3_stats/passmarks_v3.md, ROOT/results/118_cap_judge/frozen_candidates_v2.md, ROOT/experiments/110_round3_test/FREEZE_FILES.txt.

WHAT ROUND 3 TESTS. A yes/no rule, registered in advance: "at least half of a cloud of neighbours at distance rho from a repeating planar three-body orbit is regular over 2,000 periods exactly when the orbit is linearly stable and rho <= P", with P = min(rho_geo, 1.41 / E_perp) computed from the record of the orbit alone. Six test sets: A, D, C2 (catalogue families), L, H (generated families seen in development), U (generated family hpro114, NOT seen). Thirteen deciding bars. Predictions of all six sets are sealed by checksum before any neighbour run.

HARD RULES (a breach must be reported in your "issues" field, never hidden):
- Never write ROOT/ROUND3_FREEZE_MANIFEST.txt and never create ROOT/results/110_round3_test/test_run/. Any manifest you need for a trial lives in your scratch folder only.
- Never set the environment variable RFI_UNSEAL_LOCKBOX. Never open anything under ROOT/data/*/sealed/. Never run a loader as a program.
- NOTHING may be computed on a test orbit: the candidates of ROOT/results/102_round3_sets/A_candidates.json and D_candidates.json, the C2 draw in ROOT/results/110_round3_test/sets/, lagrange_family.test_list(), unseen_family.test_list(), unseen_family_pro.test_list(). No label, preparation, twist, prediction, neighbour run. Never print their ids. Trials use DEVELOPMENT orbits only (the sets of ROOT/experiments/110_round3_test/config_rehearsal.json: dev_opened, dev_R4, dev_R3, dev_L, dev_H, dev_U).
- Family hpro114 is BLIND: no candidate radius, E_perp, N3, twist, score or level shift for any of its orbits. Do not open any file under ROOT/results/114_unseen_family/prograde/ (hashing a file there with shasum is allowed; reading its content is not).
- Do not write an orbit id of a catalogue family into any file under ROOT/results/ outside ROOT/results/110_round3_test/ (it would make set A unfillable).
- Do not edit: the 36 files of ROOT/experiments/080_lockbox/FREEZE_MANIFEST.txt; anything under experiments 100-109, 111, 113-118 or their results folders; LOGBOOK.md; REPORT*.md; the owner page files under experiments/099_report_page/.
- Wording in anything you write: plain English for an outside researcher; "linearly stable", never bare "stable"; never "proves", "novel", "new discovery", "first"; never "forever" for a measured quantity; define each term at first use; numbers with their source file. Development-phase work says so at the top.
- Stop only processes you started. Use your own subfolder /private/tmp/claude-501/s/728465154207/scratchpad/<your-label>/ for temporary files; delete it at the end unless told to keep it. Delete __pycache__ folders you create under ROOT.
- Append exactly one row to ROOT/results/registry.csv describing what you read and wrote, in the format of the existing rows.
- Your final answer is data for the coordinator, not a message to a person. Be exact; give absolute file paths; state the weakest point of your own work.
`

const FINDINGS = {
  type: 'object',
  properties: {
    summary: { type: 'string' },
    findings: { type: 'array', items: { type: 'object', properties: {
      id: { type: 'string' },
      severity: { type: 'string', enum: ['blocker', 'major', 'minor'] },
      title: { type: 'string' },
      evidence: { type: 'string' },
      smallest_repair: { type: 'string' },
      files: { type: 'array', items: { type: 'string' } },
    }, required: ['id', 'severity', 'title', 'evidence', 'smallest_repair'] } },
    checks_that_passed: { type: 'array', items: { type: 'string' } },
    weakest_point: { type: 'string' },
    issues: { type: 'array', items: { type: 'string' } },
  },
  required: ['summary', 'findings', 'checks_that_passed', 'weakest_point', 'issues'],
}

const REPORT = {
  type: 'object',
  properties: {
    summary: { type: 'string' },
    files_written: { type: 'array', items: { type: 'string' } },
    files_on_freeze_list_changed: { type: 'array', items: { type: 'string' } },
    findings_disposition: { type: 'array', items: { type: 'object', properties: {
      id: { type: 'string' }, disposition: { type: 'string' }, what_changed: { type: 'string' },
    }, required: ['id', 'disposition', 'what_changed'] } },
    key_numbers: { type: 'array', items: { type: 'string' } },
    weakest_point: { type: 'string' },
    issues: { type: 'array', items: { type: 'string' } },
    open_questions_for_coordinator: { type: 'array', items: { type: 'string' } },
  },
  required: ['summary', 'files_written', 'files_on_freeze_list_changed', 'findings_disposition', 'key_numbers', 'weakest_point', 'issues', 'open_questions_for_coordinator'],
}

phase('Verify')

const P_TESTPATH = `${COMMON}
YOUR LABEL: prefreeze-testpath. You REPAIR NOTHING and edit no file of the pipeline; you report findings. At most 8 worker processes.

TASK. The guards of a test run (config phase "test") were tested only as functions on made-up folders. The path from the command line through main() with a real manifest has never been run, and it cannot be run in ROOT before the freeze. A mistake there would stop the real test after the freeze, when no file may change. Find such mistakes now.

Build the closest trial you can WITHOUT touching a test orbit and WITHOUT writing a manifest in ROOT:
1. Read r3_run.py, r3_lib.py, r3_analyse.py, r3_sets.py to see exactly how a test run differs from a rehearsal (phase, check_freeze, manifest path, --manifest-sha256, --seal, refusal of --stage all, "all six sets have fixed predictions", --conclude, guard by id prefix, the 14 self-skipping tests).
2. Make a trial "test-phase" run on DEVELOPMENT sets. Suggested route (choose the most faithful one that the code allows, and say which you chose and what it does NOT exercise): a wrapper script in your scratch folder that imports the pipeline modules, points the manifest path and the output root to your scratch folder (monkeypatching module constants; do not edit files in ROOT), uses a config with phase "test" whose six sets are the development sets of config_rehearsal.json (renamed if the code needs the names A, D, C2, L, H, U), writes a manifest in scratch with the command of protocol section 8.3, and then calls main() with the argument lists of protocol section 8.4, in that order: stage predict for all six sets with --manifest-sha256; then per set neighbours, second (where planned), recheck, tables, analyse with --seal; then --conclude. An alternative is a scratch copy of the needed part of ROOT (ROOT is 3.3 GB; copy only what is needed).
3. Try the failure paths through main(): wrong --manifest-sha256; missing --seal; wrong --seal; --stage all; neighbours of one set before the predictions of all six exist; stage predict started a second time (must rewrite nothing); a changed byte in predictions.csv, in selection.json and in a preparation row (each must stop the next stage); a changed byte in a freeze-listed file copy if your route allows it; a lost neighbour job and the "at most three starts" rule; an interrupted stage resumed with the same command (kill your own process mid-stage); --conclude with one report carrying another manifest checksum.
4. Compare the trial's outputs with the rehearsal on record (ROOT/results/110_round3_test/rehearsal_dev_v3/): predictions, selections, tables and neighbour records must be equal outside timing fields, and the analysis verdicts equal.
5. Worker count: run one development set (dev_R4 or dev_L) with 10 and with 12 workers and compare bytes with the 3-worker rehearsal on record. Report the wall time and CPU efficiency at 8, 10 and 12 workers (the machine has 10 performance and 4 efficiency cores). The coordinator wants to state in the protocol that the worker count is free between 1 and 12.
6. Check that the 14 test cases that "skip themselves once the manifest exists" really skip (and that the rest still pass) when the manifest exists in your trial route, as far as your route allows.
7. Run the registered test commands of protocol 8.4 step 0 once in ROOT as they are now and report counts.

For every departure between what protocol section 8 says the commands do and what they did, give a finding with the exact command, the output, and the smallest repair. Severity: blocker = the real test would stop or give a wrong result; major = a registered check does not work as written; minor = wording.
Write your review to ROOT/notes/16_prefreeze_testpath.md (development phase stated at the top; commands, outputs, findings, what the trial did not exercise) and keep your wrapper scripts in ROOT/notes/16_support_testpath/ with a README.md. Then delete your scratch folder.
`

const P_REPAIRS = `${COMMON}
YOUR LABEL: prefreeze-repairs. You REPAIR NOTHING; you report findings. At most 4 worker processes. Adversarial: assume every "repaired" is unproven until you have seen the code do it.

TASK. Three reviews made 45 findings; one agent repaired 37 of them, accepted 8 as limits, and nobody has checked that agent's work. Check it.
1. For EVERY row of ROOT/notes/15_round3_review_response.md: read the original finding in notes/14_*, then verify the disposition in the present files.
   - "repaired": find the code or text that implements it; where a behaviour is claimed (a stage stops, a checksum is compared, a clause is appended, a comparator is written), run it on development data or made-up inputs in your scratch folder and see it happen; check that a test covers it (ROOT/experiments/110_round3_test/test_r3_repair.py and the other test files) and that the test would fail if the repair were removed (mutate a COPY in scratch, never the file in ROOT).
   - "accepted as a limit": check that section 10 of the protocol states the limit with the size the reviewer found, and that no sentence elsewhere contradicts it.
   - the rejected half of statistics-10: judge whether the rejection is sound.
   Give a verdict per finding: holds / partly / does not hold.
2. Regressions: did a repair break something else? Run the registered test commands (protocol 8.4 step 0). Compare the rehearsal on record (ROOT/results/110_round3_test/rehearsal_dev_v3/) with the checks its README claims (records equal to the stored draws; two runs byte-identical).
3. Text against code, number by number. The protocol says only Appendix A and Appendix C are mechanically tied to the code. Check the rest by hand where a wrong number would change a verdict:
   - the thirteen bars (statistic, threshold, direction, which orbits) in protocol 7.3 against r3_analyse.REGISTERED and the functions that compute them;
   - the uninformative conditions of 7.6 and the rules of 7.7 against the code;
   - the scope condition of section 4 against scope_flags; the selection rules, quotas, search limits, ladders and reference distances of section 6 against config_round3.json and r3_sets.py;
   - the formulas of section 3 (rho_geo, E_perp, P, comparators C0, C1 = rho_S2, comparator C2 = rho_geo, C3, NN) against r3_candidates.py, r3_caps.py, r3_predict.py and against ROOT/results/118_cap_judge/frozen_candidates_v2.md;
   - label v2 (section 5) against experiments/100_label_repair/label_v2.py and its use in r3_tables.py; rho_50 against the code;
   - the overall-conclusion rule (section 11) against r3_analyse's conclude code: enumerate ALL patterns of the seven verdicts (A, A orbit-level, D, C2, L, H, U with U in four states) programmatically, print which fixed sentence each gives, and look for a pattern whose sentence says more than its verdicts support;
   - every probability and development value quoted in 7.3, 7.4 and 7.11 against results/112_round3_stats/passmarks_v3.md and reproduce.md.
4. The freeze list: is every file that a test run imports or reads on ROOT/experiments/110_round3_test/FREEZE_FILES.txt (trace the imports of r3_run.py and r3_analyse.py and every file path the config names; include the environment lock files and the generator modules)? Is anything listed that a test run writes to (which would break the manifest during the run)? Does the manifest command of protocol 8.3 run cleanly on the list (output to scratch only)?
5. Blindness right now: scan for any file outside ROOT/results/114_unseen_family/prograde/ that holds a computed quantity of an hpro114 orbit; confirm no result folder holds a label, preparation, prediction or neighbour record of a test orbit (by id prefix for the generated sets; for A, D, C2 use the pipeline's own list stage logic or an id scan that prints counts only).
Write your review to ROOT/notes/16_prefreeze_repairs.md (development phase stated at the top; a table with one row per finding of notes/15 and your verdict; then your own findings with evidence and smallest repair) and keep support scripts in ROOT/notes/16_support_repairs/ with a README.md. Severity: blocker = the test would give a wrong verdict, leak, or stop; major = a registered statement is false or a repair does not hold; minor = wording or a number off without effect on a verdict.
`

const P_COLD = `${COMMON}
YOUR LABEL: prefreeze-coldread. You REPAIR NOTHING; you report findings. You run no simulation and at most small single-process scripts.

TASK. Read ROOT/PROTOCOL_ROUND3.md from its opening line to its last as an outside statistician and referee who will later hold the authors to it, and who assumes the authors will use any freedom the text leaves. The protocol is about to be frozen; after that no word can change. Find what still needs to change.
1. FREEDOM LEFT AFTER THE FREEZE. List every place where, once outcomes are known, the coordinator could still choose: an undefined case, two readings of a rule, a statistic defined in two places differently, a "may", an unstated tie rule, an unstated order, a threshold given in words but not in the code or the reverse, a set or stratum whose membership depends on a judgement, a report item with no fixed form. For each, say which outcome it could change (a verdict, a sentence, a reported number) and give the smallest wording that closes it. Check especially: section 3.8 (ties and undefined cases), section 4 (scope), 6.1 to 6.8 (selection walks, quotas, search limits, what happens when a quota cannot be filled), 7.6 and 7.7, 7.8 (the two secondary measurements), 7.10 (verdicts, sentences, clauses), 8.4 to 8.6 (order, restarts, deviations), section 11 (overall conclusion patterns) and Appendix C (the fixed sentences).
2. INTERNAL CONSISTENCY. Every number that appears more than once must agree with itself (bars, counts of orbits, ladders, rungs, costs, probabilities, checksums, counts of files, counts of tests). Every cross-reference ("section 10.13") must point at a section that says what is claimed. Appendix A and Appendix C against the body. Report each mismatch with both line numbers.
3. HONESTY OF THE CLAIMS. For each fixed sentence of Appendix C and each pattern of section 11, ask: does the sentence say more than the bars behind it can show? Does any sentence drift toward "the rule holds", toward transfer where only fit was tested, toward a statement beyond 2,000 periods, toward "regular forever"? Does the text anywhere claim originality, or use "proves", "novel", "first", "forever" for a measurement, or bare "stable"? Does section 1 or 11 state plainly what a full pass would NOT show for the owner's question (a quantity that says which repeating orbits are regular for all time)? Is section 10 (limits known in advance) complete against LOGBOOK.md entries 16 to 18 and against notes/14_* and notes/15: name any limit known to the campaign that the protocol does not state.
4. DECISIONS OF THE COORDINATOR. Check that the sixteen decisions of LOGBOOK.md entry 18 and the decisions of entries 16 and 17 are in the protocol as decided (the primary PE with the recorded departure from the tie clause; hier114 as a development family; hpro114 as the blind family U and what was and was not seen of it; the thirteen bars; the comparators). Decision 15 of entry 18 (the number of worker processes is free between 1 and 12 and recorded per stage; a run with another count than 8 is not a deviation) is NOT yet in the text: quote the sentences of sections 8.4, 8.6 and 9 that must change and propose the exact new wording.
5. READABILITY FOR REPLICATION. Could a researcher with the campaign folder and this text alone rerun the test and recompute every verdict? Name each step where they would have to guess.
Write your review to ROOT/notes/16_prefreeze_coldread.md (development phase stated at the top; findings numbered, each with line numbers, quoted text, why it matters, smallest repair). Severity: blocker = a verdict could be chosen after the fact, or the text contradicts the code on a deciding quantity; major = a sentence could mislead a reader about what was shown, or a reported number has two readings; minor = wording.
`

const [tp, rp, cr] = await parallel([
  () => agent(P_TESTPATH, { label: 'verify:testpath', phase: 'Verify', schema: FINDINGS }),
  () => agent(P_REPAIRS, { label: 'verify:repairs', phase: 'Verify', schema: FINDINGS }),
  () => agent(P_COLD, { label: 'verify:coldread', phase: 'Verify', schema: FINDINGS }),
])

const all = [['testpath', tp], ['repairs', rp], ['coldread', cr]]
const missing = all.filter(([, r]) => !r).map(([n]) => n)
if (missing.length) log(`Verifier(s) returned nothing: ${missing.join(', ')} - their lens is NOT covered`)
const flat = all.filter(([, r]) => r).flatMap(([n, r]) => r.findings.map(f => ({ ...f, id: `${n}-${f.id}` })))
const counts = ['blocker', 'major', 'minor'].map(s => `${s} ${flat.filter(f => f.severity === s).length}`).join(', ')
log(`Verify: ${flat.length} findings (${counts})`)

phase('Fix')

const P_FIX = `${COMMON}
YOUR LABEL: prefreeze-fix. At most 8 worker processes. You are the last agent to edit files before the coordinator freezes them.

Three independent checks of the repaired protocol and pipeline have just returned. Their reviews are ROOT/notes/16_prefreeze_testpath.md, ROOT/notes/16_prefreeze_repairs.md, ROOT/notes/16_prefreeze_coldread.md (verifiers that returned nothing: ${missing.length ? missing.join(', ') : 'none'}). Their findings as data:
${JSON.stringify(flat, null, 1)}

TASK.
1. Judge every finding on the evidence (reproduce it before you change anything; a finding that does not reproduce is "rejected" with the reason). Then repair every blocker and major, and every minor whose repair is a few words or lines. Rules for repairs:
   - NEVER weaken a deciding bar, never change P, the label, the scope condition, a test list, a seed, a ladder, a quota or a threshold. If a finding can only be closed by such a change, do NOT make it: put it in open_questions_for_coordinator with the stricter and the simpler option.
   - Where text and code differ, change the TEXT to follow the code unless the code is wrong against a coordinator decision in LOGBOOK.md entries 16 to 18; say which you did.
   - A limit that cannot be removed is written into section 10 of the protocol with its size.
   - Make decision 15 of LOGBOOK.md entry 18 true in the protocol text (sections 8.4, 8.6, 9): the number of worker processes is free between 1 and 12, is recorded per stage by the pipeline (check that it is; if it is not, say so and record it in the text as "written into LOGBOOK.md by the coordinator"), and a run with another count than 8 is not a deviation. Quote the evidence for equal bytes at other counts from the reviews.
   - The protocol's status paragraph must name this last check (notes/16_*) and your response note beside the three reviews.
2. After the LAST edit of any file on ROOT/experiments/110_round3_test/FREEZE_FILES.txt:
   - regenerate Appendix A and Appendix C of the protocol if anything they mirror changed (see test_r3_protocol.py);
   - run the registered test commands of protocol 8.4 step 0; all must pass;
   - if any file of the pipeline changed (anything the rehearsal's recorded code checksums cover), run the rehearsal on development orbits once more from empty folders exactly as ROOT/experiments/110_round3_test/README.md section 13.4 says, into a new out_root if the README asks for one, and show that its records equal the stored draws and that the test which compares code checksums with the rehearsal on record passes;
   - run the list stage: .env/bin/python -B experiments/110_round3_test/r3_run.py --config experiments/110_round3_test/config_round3.json --stage sets, and report that set A is unchanged (SHA-256 10db76bf...0cc8cb), the C2 draw equals its file, no candidate of D is named in a result file;
   - make a dry run of the manifest command of protocol 8.3 into your scratch folder and check it with the pipeline's own check function pointed at the scratch file; report the number of lines.
3. Update ROOT/experiments/110_round3_test/FREEZE_FILES.txt only if a file a test run needs is missing from it or a file a test run writes is on it.
4. Write ROOT/notes/17_prefreeze_response.md: development phase at the top; one row per finding (id, severity, disposition: repaired / accepted as a limit / rejected / left for the coordinator, what changed and where); the test counts; the rehearsal result; the SHA-256 (full) of every freeze-listed file you changed, before and after (the state before your work is recorded in ${SNAP}/sha_before.txt, with copies of the files under ${SNAP}/files/; do not change that folder).
5. Do NOT write the manifest. Do NOT start any stage of config_round3.json other than the list stage. Leave LOGBOOK.md, REPORT*.md and the owner page alone.
In files_on_freeze_list_changed give every freeze-listed path whose bytes differ from ${SNAP}/sha_before.txt at the end of your work.
`

const fix = await agent(P_FIX, { label: 'fix', phase: 'Fix', schema: REPORT })

phase('Confirm')

const P_CONFIRM = `${COMMON}
YOUR LABEL: prefreeze-confirm. You REPAIR NOTHING; you report. At most 4 worker processes. Adversarial.

Before the last round of fixes the coordinator recorded the SHA-256 of all 91 freeze-listed files in ${SNAP}/sha_before.txt and copied them (except raw catalogue files and the blind list) to ${SNAP}/files/. An agent then applied fixes and wrote ROOT/notes/17_prefreeze_response.md. Its report as data:
${fix ? JSON.stringify(fix, null, 1) : 'THE FIX AGENT RETURNED NOTHING - establish from the files what, if anything, changed.'}

TASK.
1. Recompute the SHA-256 of every file on ROOT/experiments/110_round3_test/FREEZE_FILES.txt and list every file that differs from sha_before.txt (and any file added to or removed from the list). The set must equal what the fix agent reports; name any file that changed without being reported.
2. For every changed file, diff it against its copy under ${SNAP}/files/ and read the whole diff. For each hunk say which finding it serves and whether it does what notes/17 claims. Flag any hunk that (a) changes a deciding bar, P, the label, the scope condition, a test list, a seed, a ladder, a quota or a threshold, (b) serves no finding, (c) weakens a guard, (d) makes text and code disagree.
3. Take the findings of the three reviews (ROOT/notes/16_prefreeze_*.md) marked blocker or major and check in the present files that each is closed as notes/17 says; run the behaviour where one is claimed (development data or made-up inputs, scratch folder only).
4. Run the registered test commands of protocol 8.4 step 0 and report counts. Check that the rehearsal on record matches the present code checksums (the test that compares them) and that the list-stage output ROOT/results/110_round3_test/sets/sets_check.json reports set A unchanged with SHA-256 beginning 10db76bf.
5. Dry-run the manifest command of protocol 8.3 into your scratch folder; report the number of lines and that the pipeline's own check accepts it when pointed at the scratch file.
6. Confirm: ROOT/ROUND3_FREEZE_MANIFEST.txt does not exist; ROOT/results/110_round3_test/test_run/ does not exist; RFI_UNSEAL_LOCKBOX is unset in your shell; no file outside ROOT/results/114_unseen_family/prograde/ holds a computed quantity of an hpro114 orbit.
Give a finding for anything that should stop the freeze (blocker), should be fixed before it (major), or is cosmetic (minor). In your summary answer in one line: READY TO FREEZE or NOT READY, and why. Write your check to ROOT/notes/17_prefreeze_confirm.md. At the end give the full SHA-256 of PROTOCOL_ROUND3.md, config_round3.json, r3_run.py, r3_lib.py, r3_analyse.py and FREEZE_FILES.txt as they are now.
`

const confirm = await agent(P_CONFIRM, { label: 'confirm', phase: 'Confirm', schema: FINDINGS })

return { counts, missing, verify: { testpath: tp, repairs: rp, coldread: cr }, fix, confirm }
