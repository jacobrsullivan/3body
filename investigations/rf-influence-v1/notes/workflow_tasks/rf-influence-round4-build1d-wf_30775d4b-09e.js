export const meta = {
  name: 'rf-influence-round4-build1d',
  description: 'Round 4, build run 1d: one narrow rebuild of the pre-pilot lock with the five decisions of entry 28, and a check of exactly what changed',
  phases: [
    { title: 'Lock', detail: 'narrow rebuild (pass g)' },
    { title: 'Verify', detail: 'check that only the decided things changed' },
  ],
}
const ROOT = '/Users/bob/Developer/3body/wp1-wp4-demo-v1/investigations/rf-influence-v1'
const SCR = '/private/tmp/claude-501/s/728465154207/scratchpad/r4build1d'
const COMMON = (label) => `
You are one agent of a research campaign on the planar three-body problem. Your label: ${label}.
Campaign folder ROOT = ${ROOT}. Run NO git command. Python: ROOT/.env/bin/python -B with PYTHONDONTWRITEBYTECODE=1. Scratch folder: ${SCR}/${label}/ (create it). At most 3 processes.
HARD RULES: (1) BLIND RULE: no neighbour integrated, no candidate or predicted radius computed, printed or stored for any orbit of a round-4 test family (ids r4n1, r4n2, r4n3, r4k, r4u4; scout probes); never start a pilot entry point; never read results/133_round4_pilot/pilot/. (2) Never edit a file on ROUND3_FREEZE_MANIFEST.txt or experiments/080_lockbox/FREEZE_MANIFEST.txt, anything under results/110_round3_test/, PROTOCOL*.md, REPORT*.md, LOGBOOK.md; never run round-3 scripts or tests in ROOT; never open data/*/sealed/. (3) In any file you write, the checksum of a lock file that is not registered is written with its first 12 digits only. (4) Wording: plain declarative English; "linearly stable", never bare "stable"; no "proves", "validated", "confirmed", "works". (5) Report faithfully what you did, checked, and did not check.
Read LOGBOOK.md entries 26, 27 and 28 in full first.`

const LOCK_SCHEMA = {
  type: 'object',
  properties: {
    lock_sha256: { type: 'string' },
    sha_list_sha256: { type: 'string' },
    design_sha256: { type: 'string' },
    files_covered: { type: 'number' },
    changes_made: { type: 'array', items: { type: 'string' } },
    returned_to_coordinator: { type: 'array', items: { type: 'string' } },
    ready_for_pilots: { type: 'boolean' },
    reason: { type: 'string' },
  },
  required: ['lock_sha256', 'sha_list_sha256', 'design_sha256', 'files_covered', 'changes_made', 'returned_to_coordinator', 'ready_for_pilots', 'reason'],
}

phase('Lock')
const lock = await agent(COMMON('lock-g') + `
YOUR TASK: one narrow rebuild of the pre-pilot lock. You own ROOT/PREPILOT_LOCK_ROUND4.md, ROOT/PREPILOT_LOCK_ROUND4.sha256, ROOT/notes/19_round4_design.md, experiments/135_round4_lock/ (read its README.md; add a pass "g" of design and template edits after pass f, in the way passes e and f were added), and in experiments/133_round4_pilot/ exactly: the ceiling constant of p4_cost.py with the comment beside it, the tests of that constant in test_p4_pilot.py, the counting of a --stage prep start if any code or README sentence states it, README.md, SHA256.txt (via write_sha256.py). Before you change anything, copy the lock, its checksum list, the design and the files of experiment 133 as they stand into your scratch folder (folder "before/"): the checker compares against them.
The lock on disk (build of 17:55 GMT, first 12 digits b31e42afcedd) is NOT registered. Change ONLY what the five decisions of entry 28 require, in place, in design and lock, so that no sentence still says the old thing:
1. Ceiling 240 CPU hours in place of 200 (design 3.5 and 8.1, MD-6 in 10.2, lock section 10 and 14.3 and every other place; p4_cost.py). Form again with p4_cost.project the figures that depend on it: the cost per run of N1 from which each cut is applied at the plan's other inputs, the same for N2 and N3 with N1 at 7.2, the case of 15 rungs; state the reason as entry 28 gives it. The paragraph "One point to look at before registering" becomes a statement of the decision.
2. A start with --stage prep is not a counted start (lock 8.3, 14.3 reading 3, design 3.3, README of 133).
3. The readings that entry 28, decision 3, accepts are stated as rules accepted by the coordinator (entry 28), no longer as "to look at before registering".
4. Case 6 against case 4 (decision 4): one paragraph in the section on failed predictions and abstentions (lock 5, design 4.8) and in 14.3, as the decision words it.
5. Tolerances read again after amendment 1: T_text = 1e-4, T_own = 1.11 %, unchanged; source results/136_round4_second_code/compare/REPORT_round3.md (879 of 879 orbits with a radius in both codes; largest difference with the text's directions 3.5e-06; 140 of 144 altered or made-up rows with the same status and case). Remove "the second code has not yet been brought to the amended text" wherever it stands, and say that the second code (r4second 1.2) and its comparison are fixed by the freeze manifest, not by this lock.
Section 0 lists the build of 17:55 GMT among the earlier, unregistered files (12 digits). The section "what waits for the coordinator" must hold nothing that can change a pilot orbit, a gate criterion, the ladder rule, the cost rule, a bar, a set, the orbits a bar is read on, or a predicted radius. Then rebuild lock and checksum list; "shasum -a 256 -c PREPILOT_LOCK_ROUND4.sha256" from ROOT; consistency_checks.py (extend it with a part for this pass: old sentences absent, new ones present, the figures formed again); the test files of experiments 131, 132 (from its own folder) and 133, one after another; the pilot guard called as a function (refuses now; accepts with a scratch copy of LOGBOOK.md plus the checksum line). Write a unified diff of lock, design and each changed file of 133 against "before/" into your scratch folder and return its path and line counts. Return the full SHA-256 of the final lock (it is the candidate for registration, so it is written in full in your return value only, not in any file except the checksum machinery that needs it).`, { label: 'lock-g', phase: 'Lock', schema: LOCK_SCHEMA })

phase('Verify')
const verdict = await agent(COMMON('lock-g-check') + `
YOUR TASK: you wrote nothing of round 4. Check the narrow rebuild of the pre-pilot lock before the coordinator registers it. You edit NOTHING in the campaign folder. The lock agent reports: ${JSON.stringify(lock)}
1. Compare ROOT/PREPILOT_LOCK_ROUND4.md, ROOT/notes/19_round4_design.md and every file of experiments/133_round4_pilot/ with the copies under ${SCR}/lock-g/before/ by your own diff. EVERY changed line must follow from one of the five decisions of LOGBOOK entry 28 (or be a head note, section 0, section 13 to 16 bookkeeping line). List any changed line that does not, quoted.
2. Each of the five decisions: carried in place in lock AND design; search both files for leftovers ("200 CPU", "ceiling of 200", "2 to 4 %", "look at before registering", "counted start", "not yet been brought", "before amendment 1", "7.51", "9.16") and judge each hit: historical statement or a rule that still says the old thing.
3. Recompute with p4_cost.project (import it; nothing is run on an orbit) the plan's projection and the cost per run from which each cut is applied under the ceiling of 240, and compare with the figures the lock prints. Check the ceiling constant in p4_cost.py and that the cost script's rehearsal on the development stand-in output still runs.
4. "shasum -a 256 -c PREPILOT_LOCK_ROUND4.sha256" from ROOT; the SHA-256 of the lock against the reported value; consistency_checks.py exit code; run experiments/133_round4_pilot/test_p4_pilot.py; call the pilot guard as a function: it must refuse now.
5. Blind rule: results/133_round4_pilot/pilot/ must not exist; no file under ROOT/results/13* or the scratchpad written in the last three hours holds a neighbour record, share or radius of an orbit of a test family (search by id prefix).
6. Does the "what waits for the coordinator" section hold anything that can change a pilot orbit, a gate criterion, the ladder rule, the cost rule, a bar, a set, the orbits a bar is read on, or a predicted radius?
Severity: "blocker" = a changed rule that no decision asked for, a figure that is wrong, a checksum or test failure, a breach of the blind rule, or an open point of the kind in item 6; "major" = a leftover sentence that states the old rule as current; "minor" = the rest. ready_for_pilots is true only with no blocker and no major finding.`, {
  label: 'lock-g-check', phase: 'Verify', schema: {
    type: 'object',
    properties: {
      summary: { type: 'string' },
      sha_list_ok: { type: 'boolean' },
      lock_sha256_seen: { type: 'string' },
      blind_rule_holds: { type: 'boolean' },
      findings: { type: 'array', items: { type: 'object', properties: { severity: { type: 'string', enum: ['blocker', 'major', 'minor'] }, where: { type: 'string' }, what: { type: 'string' }, proposed_fix: { type: 'string' } }, required: ['severity', 'where', 'what', 'proposed_fix'] } },
      ready_for_pilots: { type: 'boolean' },
    },
    required: ['summary', 'sha_list_ok', 'lock_sha256_seen', 'blind_rule_holds', 'findings', 'ready_for_pilots'],
  }
})
return { lock, verdict }
