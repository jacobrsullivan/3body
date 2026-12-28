export const meta = {
  name: 'rf-influence-round4-build1b',
  description: 'Round 4, build run 1b: closure rework of the lists, library repair, pilot code (tested on development orbits only), statistician reading, then the rebuilt pre-pilot lock and an adversarial check of it',
  phases: [
    { title: 'Rework', detail: 'closure rework, library repair, pilot code, statistician reading' },
    { title: 'Lock', detail: 'rebuild the pre-pilot lock from entry 26 and the rework results' },
    { title: 'Verify', detail: 'adversarial check of the lock; one repair pass if needed' },
  ],
}

const ROOT = '/Users/bob/Developer/3body/wp1-wp4-demo-v1/investigations/rf-influence-v1'
const SCR = '/private/tmp/claude-501/s/728465154207/scratchpad/r4build1b'

const COMMON = (label, procs) => `
You are one agent of a research campaign on the planar three-body problem. Your label: ${label}.
Campaign folder ROOT = ${ROOT}. Run NO git command of any kind. Python: ROOT/.env/bin/python -B with PYTHONDONTWRITEBYTECODE=1 (heyoka, numpy, scipy are installed there). Scratch folder for anything temporary: ${SCR}/${label}/ (create it). Use at most ${procs} processes at a time; other agents share the 14 cores.

READ FIRST, in this order: ROOT/LOGBOOK.md entries 24, 25 and 26 (from the heading "entry 24: ROUND 4 OPENED" to the end of the file; entry 26 holds the coordinator's decisions that your task carries out); ROOT/notes/19_round4_design.md; ROOT/PREPILOT_LOCK_ROUND4.md (the FIRST lock, which was NOT accepted; entry 26 says what changes).

HARD RULES (a breach makes the round worthless; when unsure, do less and report):
1. BLIND RULE. Before the round-4 freeze no neighbour may be integrated and no candidate or predicted radius computed, printed or stored for any orbit of a test family (lists N1, N2, N3, K, U4 under results/131_round4_families/, test lists AND pilot lists, and the 259 scout probe orbits of results/130_round4_design/families/). The pilots themselves are run later by the coordinator, after the lock checksum is in LOGBOOK.md, not by you. All orbits of rounds 1 to 3 are development data and may be used freely.
2. FROZEN FILES. Never edit, move or rewrite a file named in ROOT/ROUND3_FREEZE_MANIFEST.txt or ROOT/experiments/080_lockbox/FREEZE_MANIFEST.txt, nor anything under results/110_round3_test/, nor PROTOCOL.md, PROTOCOL_ROUND3.md, REPORT*.md. Never run experiments/110_round3_test/r3_run.py or r3_analyse.py, and never run the round-3 pytest files, inside ROOT (they rewrite logs). You may import frozen library code read-only.
3. SEALED DATA. Never open data/*/sealed/, never set RFI_UNSEAL_LOCKBOX, never run data/liliao_large/loader.py by itself.
4. Do not edit LOGBOOK.md. Do not edit files another agent of this run owns (ownership is stated in your task).
5. WORDING in anything you write for the record: plain declarative English; "regular over 2,000 periods", never "forever" for a measured quantity; "linearly stable" / "linearly unstable", never bare "stable"; no "proves", "validated", "confirmed", "works"; no novelty words; no "mostly", "largely", "partly"; "met its registered bars", never "passed".
6. Report faithfully: what you did, what you checked and how, what you did not check. If something failed, say so with the output. Do not round a failure into a success.
`

const RESULT = {
  type: 'object',
  properties: {
    summary: { type: 'string' },
    files_written: { type: 'array', items: { type: 'string' } },
    numbers_a_coordinator_needs: { type: 'array', items: { type: 'string' } },
    decisions_taken_by_you: { type: 'array', items: { type: 'string' } },
    open_points: { type: 'array', items: { type: 'string' } },
  },
  required: ['summary', 'files_written', 'numbers_a_coordinator_needs', 'decisions_taken_by_you', 'open_points'],
}

const P_CLOSURE = COMMON('n1-closure', 5) + `
YOUR TASK: carry out decisions 1 and 11 of LOGBOOK entry 26. You own experiments/131_round4_families/ and results/131_round4_families/ (nobody else writes there during this run). Read their README.md, COUNTS.md and SELECTION_NOT_BLIND.md first, and section 14.2 point 1 of the first lock.

A. Closure after the frozen preparation (decision 1). Both designs (results/130_round4_design/design-transfer-first/, design-best-rule/) and the merged design say a record is used if it closes to 1e-12 AFTER the frozen preparation. The lists as built dropped records on the generated closure. Read how the scout's probe did it (experiments/130_round4_design/families/, and its report under results/130_round4_design/families/), where "the frozen preparation repaired 2 of 6 such records", and do exactly that:
 - label_lists.py also puts the block "not_closed" of each list file (every one of the eight lists that has such a block) through the same blind chain; a record that meets the 1e-12 bound after the frozen preparation gets a label row and scope flags like any closed candidate; a record that does not stays "not closed" with no label, and its closure after the preparation is stored.
 - r4f_lists.records_checked (or whatever serves records to later stages) serves the repaired records, in list order, with a flag that says the record was closed by the preparation.
 - NO list file changes (verify byte for byte against the list-file lines of LISTS_SHA256.txt before and after). No polishing step in a generator; the bound is not made relative to the period; no orbit id changes.
 - Form again: labels, counts.json, COUNTS.md, pilot_selection.json, the walks. State for every list: closed before / closed after the preparation / still not closed; in scope; deciding; linearly unstable; for N2 the hierarchical counts; ratio of deciding orbits to quota. State the walks under the quotas and search limits of the first lock (section 4): at which candidate each walk stops, how many linearly unstable orbits are met, for N2 how many hierarchical in-scope orbits are met. State the N1 closure table by band of c and by period before and after. State the pilot selection (which ids, plain or edge, linearly unstable ones) and the two gate orbits by the rule "the first two in-scope pilot orbits of N1 in the pilot walk order". Apply the existing lengthening rule of the README mechanically if a list now falls short of it or no longer needs its lengthening; do not shorten anything.
 - What may be computed on a candidate is exactly what experiment 131 computed before (orbit, closure, period, frozen labeller A verdict, stability angles, Krein signs, twist status, K, scope flags, largest multiplier modulus, steps per period, hierarchy flag, revolutions per period). No neighbour, no sampler draw, no radius of any kind.
B. Stand-in exclusion (decision 11). Put the stand-in draws of results/132_round4_rule/standin_parameters.json on the formal exclusion list: check_exclusions.py compares list K (and any other list in whose region a draw could lie) against them and exclusions.json records the result. If a candidate coincided with a draw (it should not; nearest was 0.020 in the unit box) report it and do not remove anything by yourself.
C. Keep the folder whole: update tests (pytest file of 131 must pass; add tests for the repaired records), README.md, SELECTION_NOT_BLIND.md (what is now stored per candidate), rebuild_check (the lists still rebuild byte for byte), LISTS_SHA256.txt via write_sha256.py. Do NOT edit notes/19_round4_design.md or PREPILOT_LOCK_ROUND4.md; the lock agent does that from your return value, so return every number it needs.
Return: every count above as short self-contained lines in numbers_a_coordinator_needs; any decision you took; what you did not check.`

const P_RULE = COMMON('rule-strict', 3) + `
YOUR TASK: carry out decision 2 of LOGBOOK entry 26. You own experiments/132_round4_rule/ (except RULE_TEXT_ROUND4.md, which you must NOT change) and results/132_round4_rule/. Another run, working at the same time, calls r4_rule.py as a library; make your edit early, in one step, and leave the file importable at every moment.

1. In experiments/132_round4_rule/r4_rule.py, the two places (check_inputs and phase_data) that read a missing or empty orb.relative_rotation as 0 must read orb["relative_rotation"] without a default, so that a missing or empty entry makes both forms abstain as case 1 of section 4.2 of RULE_TEXT_ROUND4.md says. Look for any other place where the library supplies a default for an entry that the text calls an input, and list each (repair it the same way only if the text is unambiguous; otherwise report it).
2. Add tests for the new behaviour to test_r4_rule.py and run the whole test file.
3. Show that no prediction changes: run the library again on the 855 development orbits and on the stand-ins (results/132_round4_rule/standin_prep.jsonl) writing to your scratch folder, and compare every stored column of results/132_round4_rule/dev_per_orbit.csv and standin_per_orbit.csv bit for bit (or state the largest difference and why). Do not overwrite a stored result unless it is identical or you report exactly what changed.
4. Update experiments/132_round4_rule/SHA256.txt and README.md (one dated paragraph: what changed and why, the checksum of r4_rule.py before and after).
Return the checksums before and after, the test outcome, the comparison outcome, and anything else you found.`

const P_PILOT = COMMON('pilot-code', 4) + `
YOUR TASK: carry out decisions 6 and 4 of LOGBOOK entry 26: build the pilot code so that the coordinator can start the pilots with one command once the lock checksum is in LOGBOOK.md. You own a NEW folder experiments/133_round4_pilot/ and the rehearsal output folder results/133_round4_pilot/rehearsal_dev/. You must NOT integrate a neighbour of any test-family orbit and must NOT start a pilot; every test of your code runs on development orbits of rounds 1 to 3.

Read: first lock sections 3.3, 3.4, 8, 9 and 10 (label, measurement, pilot plan, horseshoe gate, ladder rule, cost rules); PROTOCOL_ROUND3.md section 5 and its label definition; the frozen code that makes a neighbour run and its label (src/rfi/neighbourhood.py, src/rfi_r3/, experiments/110_round3_test/r3_workers.py and r3_lib.py; read-only); experiments/131_round4_families/README.md for how records and the pilot selection are served (another agent is re-forming results/131_round4_families/pilot_selection.json right now: read it only at run time, pin nothing from it).

Build:
1. Pilot worker. Label A is label v2 as frozen, from the frozen worker unchanged (excursion and linear excursion sampled 16 times per period). Label B is a diagnostic: the same label with both excursions sampled n = 16 x ceil(R) times per period, R = the record's given.build.revolutions_per_period; thresholds, P* and the reference shape curve are those of label A; the sample times of A are among those of B. Decide whether B comes from the same run or a second run of the same neighbour (same seed, rung, index) and show on development orbits that (i) the pilot path gives label A identical, field by field, to the frozen worker on the same neighbours, and (ii) label B with n = 16 is identical to label A. Sampler seeds follow the frozen rule (base seed 20261224, orbit id, rung number, neighbour index).
2. Pilot runner. Inputs: a family, its pilot selection (16 in-scope orbits, 8 plain and 8 edge, plus 2 linearly unstable; for N1 the two gate orbits first), the pilot ladder (24 rungs from 1e-6 to 0.562, quarter decades, written as the round-3 ladders are written), 16 neighbours per rung, 2,000 periods; then the re-check at integrator tolerance 1e-15 of every neighbour whose index is a multiple of 4. One JSON line per neighbour with every field label v2 reads, label A, label B and n where the family is N1, end reason, relative energy error, steps, CPU seconds; a journal that allows a clean resume; a --workers option; a stage log with start and end times. The runner must REFUSE to start unless the SHA-256 of the current ROOT/PREPILOT_LOCK_ROUND4.md appears in ROOT/LOGBOOK.md (compute the checksum, search the logbook text), and must refuse any orbit id that is not in the pilot selection. Two entry points documented in the README: the gate (the two gate orbits of N1 only) and the remaining pilots.
3. Gate script: criteria a, b, c, e of section 8.3 of the first lock with its whole-number limits, and criterion d AS REPLACED by entry 26 decision 4: the gate fails when 8 or more of the 768 gate neighbours miss the label's energy condition (relative energy error above 1e-9) while meeting every other condition of "regular"; the largest energy error of a neighbour labelled regular is printed and decides nothing. Also criterion b on all 16 in-scope pilot orbits of N1 (fails with 123 or more of 6,144). Output: a JSON file and a short Markdown file with each criterion, its count, its limit and the verdict; purely mechanical.
4. Ladder script: the seven-step rule of section 9.1 of the first lock, applied to the pilot outcomes; read section 8.2 of the lock for exactly what a pilot may compute and store, and compute nothing beyond it. Output the ladder per family and the numbers the rule used.
5. Cost script: the projection formula and the order of cuts of section 10 of the first lock (with entry 26 decision 12), from the measured CPU seconds of the pilot runs; output the projected CPU hours and which cuts, if any, the rule triggers.
6. Prediction dry run on pilot orbits (entry 25 decision 8): a script that runs experiments/132_round4_rule/r4_rule.py predict on each pilot orbit inside a worker that discards every radius and returns only "ran" or the error text, and the CPU seconds. It has the same logbook guard as the runner. Test it on development orbits only.
7. Tests and a rehearsal on development orbits only: choose at least three development orbits of different kinds from the rounds 1 to 3 development sets (one Lagrange orbit, one hierarchical orbit with several inner revolutions per period so that n > 16 is exercised, one of the catalogue or roadmap families), run a short pilot on them into results/133_round4_pilot/rehearsal_dev/ (every file name and every record says "rehearsal on development orbits"), and run the gate, ladder and cost scripts on that output end to end. For the rehearsal the logbook guard is bypassed by an explicit --rehearsal-dev flag that refuses any orbit id beginning with r4. Report the measured CPU seconds per neighbour run and the overhead of label B.
8. README.md (what each file does, the exact commands, what the code may and may not compute, what was tested and on which orbits) and SHA256.txt of the folder.
Return: how label B is formed and what the identity tests showed; the exact launch commands; the measured costs; every place where the first lock's text was not enough for a script and the reading you took (the lock agent will write your reading into the lock, so be exact); what you did not check.`

const P_STAT = COMMON('stat-review', 2) + `
YOUR TASK: read the registered bars, rules and sentences of round 4 in the role of a sceptical statistician, before they are locked, and give the development figure for bar W (decisions 5 and 10 of LOGBOOK entry 26). You edit neither the design nor the lock. You own NEW folders experiments/134_round4_sims/ and results/134_round4_sims/ (sub-folders stat_review/ and S9_W_development/).

Read sections 4, 5 and 7 of notes/19_round4_design.md and sections 5, 6, 7 and 11 of the first lock with care; PROTOCOL_ROUND3.md sections 7 and 10 for the definitions they inherit (near pair, x, half width, censored radius, two-stage intervals).

A. For every bar and rule (T1; T2 in both forms; T3 with its opponents; W; C; the K check; the five-evaluation rule "decided within tolerance"; "uninformative"; the level and pattern words; the mark for transfer; H1 to H4 with their conditions; the simulation change rules of section 11 with the thresholds 0.80, 0.05, 0.70, the band ladder 0.04 to 0.08, the clause window 0.00 to +0.06) ask:
 1. Is the statistic fully defined: denominators, ties, a median of an even count, zero near pairs, a set with every radius censored, a family whose spread is exactly 0.5 decades, an opponent fit that fails or is rank-deficient, fewer orbits than coefficients after the scored orbit is left out?
 2. Can a script apply the rule with no judgement? Name every place where two readers could compute different numbers or print different words.
 3. Does every combination of outcomes over the five evaluations and over the bars lead to exactly one word and one sentence? Enumerate; name each uncovered or doubly covered combination.
 4. Is there leakage: does a quantity on one side of a comparison see the scored orbit, the measured radii of the set, or a choice made after the data?
 5. Multiplicity: how many verdict-bearing readings are there per form and in all, and does the registered statement about chance say so correctly?
 6. Are the thresholds of the simulation change rules coherent with each other and with the bar values (for example: can the T3 band rule withdraw the words by a quirk of sample size; can the second form of T2 be registered on shuffled radii)?
 Write no opinion without a concrete case. For each finding give: class (one of: arithmetic error; contradiction; undefined case; not mechanical; leakage; weakness that needs only a stated limit; would change a bar value or a set), the exact place (file, section, sentence), a worked example with numbers, and the exact replacement text you propose, taking the reading that makes a claim harder to reach. Findings of the last class are for the coordinator and must say what would change.
B. Development figure for bar W (simulation S9). The round-3 test record is development data now: read (never write) results/110_round3_test/test_run/<set>/orbit_table.csv, share_curves.csv and predictions.csv for the six sets, and the development tables of rounds 1 to 3 where linearly unstable orbits were measured. For the linearly unstable orbits compute the W statistic as the first lock defines it (share of their (orbit, rung) pairs with at least half of the neighbours regular) per set and in bins of the largest multiplier modulus (for example below 1.01, 1.01 to 1.1, 1.1 to 2, above 2), with counts, and the chance that a set of 8 or of 16 such orbits drawn with replacement from each bin mix meets W at 0.10. Say plainly what this does and does not show for orbits with a multiplier modulus near 1.003 and 1.03 (such orbits are among those the N1 and N3 walks take). Code in experiments/134_round4_sims/, outputs with a short REPORT.md in results/134_round4_sims/S9_W_development/.
C. Write results/134_round4_sims/stat_review/REPORT.md with the findings in order of weight.
Return the findings in full in numbers_a_coordinator_needs / open_points (the lock agent applies them from your return value and your report): put each finding of class "would change a bar value or a set" in open_points beginning with the words "FOR THE COORDINATOR:".`

const LOCK_SCHEMA = {
  type: 'object',
  properties: {
    lock_sha256: { type: 'string' },
    sha_list_sha256: { type: 'string' },
    design_sha256: { type: 'string' },
    files_covered: { type: 'number' },
    changes_made: { type: 'array', items: { type: 'string' } },
    stat_findings_applied: { type: 'array', items: { type: 'string' } },
    returned_to_coordinator: { type: 'array', items: { type: 'string' } },
    ready_for_pilots: { type: 'boolean' },
    reason: { type: 'string' },
  },
  required: ['lock_sha256', 'sha_list_sha256', 'design_sha256', 'files_covered', 'changes_made', 'stat_findings_applied', 'returned_to_coordinator', 'ready_for_pilots', 'reason'],
}

const VERIFY_SCHEMA = {
  type: 'object',
  properties: {
    summary: { type: 'string' },
    sha_list_ok: { type: 'boolean' },
    blind_rule_holds: { type: 'boolean' },
    findings: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          severity: { type: 'string', enum: ['blocker', 'major', 'minor'] },
          where: { type: 'string' },
          what: { type: 'string' },
          proposed_fix: { type: 'string' },
        },
        required: ['severity', 'where', 'what', 'proposed_fix'],
      },
    },
    ready_for_pilots: { type: 'boolean' },
  },
  required: ['summary', 'sha_list_ok', 'blind_rule_holds', 'findings', 'ready_for_pilots'],
}

phase('Rework')
const [closure, rule, pilot, stat] = await parallel([
  () => agent(P_CLOSURE, { label: 'n1-closure', phase: 'Rework', schema: RESULT }),
  () => agent(P_RULE, { label: 'rule-strict', phase: 'Rework', schema: RESULT }),
  () => agent(P_PILOT, { label: 'pilot-code', phase: 'Rework', schema: RESULT }),
  () => agent(P_STAT, { label: 'stat-review', phase: 'Rework', schema: RESULT }),
])
log('rework done: closure ' + !!closure + ', rule ' + !!rule + ', pilot ' + !!pilot + ', stat ' + !!stat)

phase('Lock')
const P_LOCK = COMMON('lock-rebuild', 3) + `
YOUR TASK: rebuild the pre-pilot lock of round 4. You own ROOT/PREPILOT_LOCK_ROUND4.md, ROOT/PREPILOT_LOCK_ROUND4.sha256, ROOT/notes/19_round4_design.md and a NEW folder experiments/135_round4_lock/ for the builder scripts. The first lock (SHA-256 ab066f1450bdf44e916d5170ba2f0cd436b90ab2ae902004a4e889472bfd6fe3) was never registered. Its builder scripts are in /private/tmp/claude-501/s/728465154207/scratchpad/r4build/lock/ (build_lock.py, lock_template.md, covered.py, indep_check.py, edit_design.py); copy what you reuse into experiments/135_round4_lock/ so that the lock can be rebuilt from the campaign folder.

Inputs: LOGBOOK entry 26 (the coordinator's fourteen decisions; each must be carried into the design and the lock, in place, not as an appendix that contradicts the body) and the return values of the four rework agents below. A null means that agent failed: then say so, set ready_for_pilots to false and do what can still be done.

RESULT OF n1-closure (lists re-formed with closure after the frozen preparation; stand-in exclusions):
${JSON.stringify(closure)}

RESULT OF rule-strict (library reads the rotation without a default):
${JSON.stringify(rule)}

RESULT OF pilot-code (pilot worker, runner, gate, ladder, cost scripts; tested on development orbits only):
${JSON.stringify(pilot)}

RESULT OF stat-review (findings on bars and rules; development figure for W):
${JSON.stringify(stat)}

Do:
1. Correct notes/19_round4_design.md in place and extend its section 10.3 with numbered entries (PL-14 onward) saying what changed, by which decision of entry 26 or which finding.
2. Statistician's findings (decision 5 of entry 26): apply a finding that is an arithmetic error, a contradiction, an undefined case or a place that is not mechanical, with the reading that makes a claim harder to reach; record a weakness as a stated limit; do NOT apply a finding that would change a bar value or a set: list it in returned_to_coordinator with what it would change. If you disagree with a finding, say why and leave the text. Every applied finding gets its PL number.
3. Where pilot-code reported that the lock's text was not enough for a script, write its reading into the lock (or correct the script's reading if it contradicts entry 26; then say so in returned_to_coordinator, since you do not own that folder).
4. Rebuild the lock so that it is one self-contained file: the rule text and library checksums, regions and streams, generator and list checksums, the counted walks and the pilot selection with the two gate orbits as now formed, every bar and value, the T3 opponents, the tolerance rule, the gate criteria (d as replaced), the ladder rule, the cost rules and order of cuts, the fixed sentences, the simulation change rules, the horizon part, decision 14 of entry 26 on changes after the lock, the cap expectation on N1 (decision 7), what the seal covers (decision 9), the W development figure with what it does not show (decision 10), everything computed so far on orbits of the test families, and what was not checked. Section 0 says that this lock replaces a first lock that was never registered and why. The section "what waits for the coordinator" holds only what is still undecided.
5. Rebuild PREPILOT_LOCK_ROUND4.sha256 over every file the lock rests on (experiments and results 131, 132, 133, 134 as they bear on the lock, the design, the builder scripts; not the lock itself, not rehearsal outputs unless you state why). "shasum -a 256 -c PREPILOT_LOCK_ROUND4.sha256" must report every file OK from ROOT.
6. Run the consistency checks again and state each outcome: the candidates of all eight lists formed again independently from the stated streams and regions; exclusions; the test files of 131, 132 and 133 (run them; do not run round-3 test files); constants in the lock equal those in RULE_TEXT_ROUND4.md and r4_rule.py; limits in the gate, ladder and cost scripts equal those in the lock; the pilot selection and gate orbits in the lock equal results/131_round4_families/pilot_selection.json; no list, label or log file under results/131 to 135 holds a radius-like field for a test-family orbit; no neighbour record of a test-family orbit exists anywhere under ROOT or under /private/tmp/claude-501/s/728465154207/scratchpad/ (the rehearsal of experiment 133 is on development orbits: verify that by the orbit ids); both earlier freeze manifests still hold.
7. ready_for_pilots is true only if nothing undecided can change which orbits are pilot orbits, a gate criterion, the ladder rule, a bar, a set, or a predicted radius.
Return the checksums (lock, list, design), the number of files covered, the changes, the findings applied, what goes back to the coordinator, and the verdict with its reason.`
const lock = await agent(P_LOCK, { label: 'lock-rebuild', phase: 'Lock', schema: LOCK_SCHEMA })

phase('Verify')
const P_VERIFY = COMMON('lock-verify', 3) + `
YOUR TASK: you wrote nothing of round 4. Check the rebuilt pre-pilot lock adversarially. You edit NOTHING in the campaign folder (write notes only in your scratch folder). The lock agent reports: ${JSON.stringify(lock)}

Check, and try to break:
1. "shasum -a 256 -c PREPILOT_LOCK_ROUND4.sha256" from ROOT; the SHA-256 of PREPILOT_LOCK_ROUND4.md against the value reported above.
2. Each of the fourteen decisions of LOGBOOK entry 26: is it carried into the lock and the design in place, with no sentence elsewhere in either file that still says the old thing? Quote each contradiction.
3. Lock against code and data: the gate limits and criterion d in experiments/133_round4_pilot/ against the lock; the ladder rule; the cost formula and order of cuts; the pilot selection and the two gate orbits against results/131_round4_families/pilot_selection.json; the counted walks against the stored labels (recount them yourself with your own short script from the label files); the constants of both forms in the lock against RULE_TEXT_ROUND4.md and against r4_rule.py; the library's behaviour for a missing rotation.
4. The blind rule: search ROOT and /private/tmp/claude-501/s/728465154207/scratchpad/ for any neighbour record, share, radius or predicted radius of an orbit whose id begins with r4 or of a scout probe orbit. The pilot rehearsal must be on development orbits only; verify by ids. Check that the pilot runner refuses to start without the lock checksum in LOGBOOK.md (run it; it must refuse now) and refuses ids outside the pilot selection.
5. Can a script apply every rule of the lock with no judgement? Walk through: the pilot, the gate, the ladder, the cost rule, each bar over five evaluations, the words, the patterns, the combination sentences, the horizon statistics. Name every place where two careful readers could get different results.
6. Wording: any sentence in the lock or the design that says more than was measured, or uses a forbidden word (see the wording rule).
Severity: "blocker" = can change which orbits are pilot or test orbits, a gate verdict, a ladder, a bar verdict or a predicted radius, or breaks the blind rule; "major" = a contradiction or an undefined case that a pilot or the pipeline will meet; "minor" = the rest. For each finding give the exact place, what is wrong, and the exact fix you propose. ready_for_pilots is true only with no blocker and no major finding.`
const verdict = await agent(P_VERIFY, { label: 'lock-verify', phase: 'Verify', schema: VERIFY_SCHEMA })

let repair = null
const serious = verdict ? verdict.findings.filter(f => f.severity !== 'minor') : []
if (verdict && serious.length) {
  log('verify found ' + serious.length + ' blocker/major findings; one repair pass')
  const P_REPAIR = COMMON('lock-repair', 3) + `
YOUR TASK: repair the rebuilt pre-pilot lock after its adversarial check. You own ROOT/PREPILOT_LOCK_ROUND4.md, ROOT/PREPILOT_LOCK_ROUND4.sha256, ROOT/notes/19_round4_design.md and experiments/135_round4_lock/ (the builder scripts; rebuild the lock with them). You may also correct a script under experiments/133_round4_pilot/ where a finding shows that it contradicts the lock or LOGBOOK entry 26 (then run its tests and update its SHA256.txt), and nothing else.
The lock agent reported: ${JSON.stringify(lock)}
The checker's findings (all of them; repair every blocker and major one, and each minor one that is a plain error):
${JSON.stringify(verdict.findings)}
For each finding: repair it as proposed, or repair it another way and say why, or decline it with a reason. A finding that would change a bar value or a set is NOT applied: list it in returned_to_coordinator. Take the reading that makes a claim harder to reach. Then rebuild the lock and its checksum list, run "shasum -a 256 -c" from ROOT, run the test files of experiments 131, 132 and 133 again, and check once more that the pilot runner refuses to start (the checksum of the new lock is not in LOGBOOK.md yet). ready_for_pilots is true only if nothing undecided can change which orbits are pilot orbits, a gate criterion, the ladder rule, a bar, a set, or a predicted radius. In changes_made list each finding with what you did.`
  repair = await agent(P_REPAIR, { label: 'lock-repair', phase: 'Verify', schema: LOCK_SCHEMA })
}

return { closure, rule, pilot, stat, lock, verdict, repair }
