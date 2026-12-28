export const meta = {
  name: 'rf-influence-round4-build1c',
  description: 'Round 4, build run 1c: rule amendment 1 (text clarifications, library repair), the final pre-pilot lock with the decisions of entry 27 and its adversarial check; second code brought to the amended text and compared again',
  phases: [
    { title: 'Amend', detail: 'rule text clarifications and library repair, values shown unchanged' },
    { title: 'Lock', detail: 'final pre-pilot lock from entries 26 and 27' },
    { title: 'Verify', detail: 'adversarial check of the lock; one repair pass if needed' },
    { title: 'Second code', detail: 'second code to the amended text; comparison again' },
  ],
}

const ROOT = '/Users/bob/Developer/3body/wp1-wp4-demo-v1/investigations/rf-influence-v1'
const SCR = '/private/tmp/claude-501/s/728465154207/scratchpad/r4build1c'

const COMMON = (label, procs) => `
You are one agent of a research campaign on the planar three-body problem. Your label: ${label}.
Campaign folder ROOT = ${ROOT}. Run NO git command of any kind. Python: ROOT/.env/bin/python -B with PYTHONDONTWRITEBYTECODE=1. Scratch folder: ${SCR}/${label}/ (create it). Use at most ${procs} processes at a time; other agents share the 14 cores.

HARD RULES (a breach makes the round worthless; when unsure, do less and report):
1. BLIND RULE. Before the round-4 freeze no neighbour may be integrated and no candidate or predicted radius computed, printed or stored for any orbit of a test family (lists N1, N2, N3, K, U4 under results/131_round4_families/, test AND pilot lists, ids beginning with r4n1, r4n2, r4n3, r4k, r4u4, and the 259 scout probe orbits of results/130_round4_design/families/). The 24 Lagrange stand-ins (ids r4standin-...) and all orbits of rounds 1 to 3 are development data. The pilots are started later by the coordinator, not by you.
2. FROZEN FILES. Never edit a file named in ROOT/ROUND3_FREEZE_MANIFEST.txt or ROOT/experiments/080_lockbox/FREEZE_MANIFEST.txt, nor anything under results/110_round3_test/, nor PROTOCOL.md, PROTOCOL_ROUND3.md, REPORT*.md. Never run experiments/110_round3_test/r3_run.py or r3_analyse.py or the round-3 pytest files inside ROOT.
3. SEALED DATA. Never open data/*/sealed/, never set RFI_UNSEAL_LOCKBOX, never run data/liliao_large/loader.py by itself.
4. Do not edit LOGBOOK.md. Edit only what your task says you own.
5. WORDING for the record: plain declarative English; "regular over 2,000 periods", never "forever" for a measured quantity; "linearly stable" / "linearly unstable", never bare "stable"; no "proves", "validated", "confirmed", "works"; no novelty words; no "mostly", "largely", "partly"; "met its registered bars".
6. Report faithfully what you did, what you checked and how, and what you did not check.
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

phase('Amend')
const amend = await agent(COMMON('rule-amend', 8) + `
YOUR TASK: rule amendment 1 (decision 7 of LOGBOOK entry 27; read entries 26 and 27 first). You own experiments/132_round4_rule/ (RULE_TEXT_ROUND4.md included this time) and results/132_round4_rule/. Nobody else uses the library while you work; still, change each file in one step.

Inputs: ${SCR}/rule_amendment_inputs.json holds, from the comparison of the independent second code with the library (experiment 136): the clarifying sentences proposed for the text (rounds 1 and 2; round 2 repeats those still open), the places where the library departs from the text on inputs that are not numbers, the second-code author's list of places where the text was silent or could be read two ways, and the earlier findings of the agent that repaired the rotation default (section 7 of experiments/132_round4_rule/README.md, "found, not changed"). Read also results/136_round4_second_code/compare/REPORT_round2.md.

A. Text. Put into RULE_TEXT_ROUND4.md, at the places named, each proposed clarifying sentence (hull-vertex count; the note under tolerance (b) on ill-conditioned orbits; twist.status is not read by the prediction; the total weight and the order of the product in the level rule of R4-8; the order in which cases are counted when more than one applies: 1, 2, 4, 8, 3, 9, 10, 15, 16; the corrected sentence on u_a in R4-6; rho_S2 and kappa_exact returned whenever the projectors exist) and settle every further text point of the second-code author that could change a number or a status by ONE sentence each that states what the library does, provided the text as it stood allowed that reading. A clarification must leave every library value unchanged. Where the library does something the text as it stood did NOT allow, the text stays and the library is repaired (part B). Add a dated section "Amendment 1 (27 December 2026)" listing every changed sentence, old and new, with its reason. Record in the text the measured agreement with the second code so far (text's directions: largest 6.9e-06 on 879 orbits; own directions: largest 1.101 %, orbit H#039) as measured facts, with the limits the comparison stated.
B. Library. Repair r4_rule.py so that it does what the text says for inputs that are not numbers: K given as a text that is not a number, as a truth value, or m not a pair of whole numbers -> both forms abstain under case 3 (rho_S2 still returned as the text says); an entry of section 2.1 given as a text or a truth value -> abstain under case 1 or 2; no numeric text and no truth value is read as a number. Remove every default for something the text calls an input (K, m; say what the text says about where K and m come from and make text and library agree in the direction of the text; if the text is silent, add the clarifying sentence). New version string "r4_rule 1.1 (27 December 2026)". Add tests for every repaired case and run the whole test file.
C. Show that nothing changes on prepared rows: run the library again on all 855 development orbits and the 24 stand-ins, seed 1 and seed 2, into your scratch folder and compare every stored column of results/132_round4_rule/dev_per_orbit.csv and standin_per_orbit.csv as doubles; the outcome must be "0 cells differ" (version-string columns apart; if a stored file holds the version string, write the new tables and state exactly which cells changed). Run the altered-row cases of experiments/136_round4_second_code/compare/altered_inputs_round2.py logic yourself (do not edit that folder) to show the six departures are closed.
D. Update SHA256.txt and README.md of experiment 132 (dated paragraph; checksums before and after of every changed file).
Return: checksums before and after (r4_rule.py, RULE_TEXT_ROUND4.md, test file, SHA256.txt), the list of changed sentences, test and comparison outcomes, anything you declined and why.`, { label: 'rule-amend', phase: 'Amend', schema: RESULT })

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

const lockBranch = async () => {
  const lock = await agent(COMMON('lock-final', 3) + `
YOUR TASK: build the final pre-pilot lock of round 4. You own ROOT/PREPILOT_LOCK_ROUND4.md, ROOT/PREPILOT_LOCK_ROUND4.sha256, ROOT/notes/19_round4_design.md, experiments/135_round4_lock/ (builder scripts; read its README.md and follow its sequence, adding a pass "e" of design and template edits), and experiments/133_round4_pilot/README.md with that folder's SHA256.txt (two stale sentences named below; no code of that folder is to change unless a decision below requires it, and then its tests are run).
Read LOGBOOK.md entries 24 to 27 in full. Entry 27 holds ten decisions; the lock on disk (SHA-256 d9516a625e6466ca00899de5b617257274c93837d1d23e126d470110b4057ff4) was NOT registered and holds the four statistical findings "as written". Carry entry 27 into the design and the lock IN PLACE, so that no sentence anywhere in either file still says the old thing:
1. ST-C1: the band rule of T3 gets the second null (d) exactly as decision 1 of entry 27 words it, with the stand-in families, opponents, draws and generator of PL-40 for both nulls; state the generator stream for null (d) so that a script needs no judgement (extend the PL-40 stream by one further index, and say so); state what was known when this was decided. The statistician's text and worked case are in results/134_round4_sims/stat_review/ (REPORT.md, cases.md).
2. ST-C2 and ST-C3: the second form of T2 is not registered in round 4, as the coordinator's decision that revises entry 25, decision 4 (the lock on disk presents it as a default taken by the lock agent; reword). No "until decided" anywhere.
3. ST-C4: H1 is read with bounds, exactly as decision 4 of entry 27 words it; adjust the definition of a scored orbit, condition (a) of the families, the H1 sentence (it gives the number of orbits that entered as bounds, below and above), and say how the median and the share "changed by more than 0.10 dex" treat a bound (the reading under which a loss counts as a loss). Check H2 to H4 for the same case and make them definite.
4. PL-41: the rule on starts as decision 5 of entry 27 words it (replace "three starts, counted whatever ends it").
5. PL-32 accepted; the procedures of decision 10; decision 9 (no 8,000-period pilot reading; the W chance for the mix of multipliers of each walk is printed in the protocol and decides nothing: you may run experiments/134_round4_sims/s9_w_development.py --mix with the multipliers of the linearly unstable orbits each walk takes, read from the stored labels, and put the figures in the lock as development figures).
6. Rule amendment 1 was made just before you started. Its agent reports: ${JSON.stringify(amend)}
   Put the new checksums of RULE_TEXT_ROUND4.md and r4_rule.py (version "r4_rule 1.1") into the lock, say that amendment 1 was made before the lock, and check the constants of both forms in the lock against the amended text and library.
7. Tolerances (decision 8): T_text = 1e-4 and T_own = 1.11 % as measured before amendment 1, with the rule by which they are read again after it (another agent is doing that comparison now; do not wait for it, state the rule and the present values, and say that the protocol carries the values read after the amendment).
8. experiments/133_round4_pilot/README.md: correct the two stale places ("33 tests"; "the three executed files were not changed after the rehearsal") to what is true now, and update that folder's SHA256.txt.
9. Experiment 136 (second code) is still changing: the lock covers of it only the input files under results/136_round4_second_code/inputs/ and states that the second code and its comparison are fixed by the freeze manifest, not by this lock.
Then: rebuild the lock and its checksum list; "shasum -a 256 -c PREPILOT_LOCK_ROUND4.sha256" from ROOT must report every file OK; run the consistency checks of experiments/135_round4_lock/ on the final file; run the test files of experiments 131, 132 and 133; check that the pilot runner's guard refuses now (the new checksum is not in LOGBOOK.md) and would accept once the checksum stands there (test the second on a copy of LOGBOOK.md in your scratch folder if the guard function allows a path; otherwise say that it was not tested). Section 0 of the lock lists every earlier, unregistered lock file by checksum. The section "what waits for the coordinator" must be empty of anything that can change which orbits are pilot orbits, a gate criterion, the ladder rule, a bar, a set, the orbits a bar is read on, or a predicted radius; if something of that kind is still open, ready_for_pilots is false and you say exactly what.`, { label: 'lock-final', phase: 'Lock', schema: LOCK_SCHEMA })

  const verdict = await agent(COMMON('lock-check', 3) + `
YOUR TASK: you wrote nothing of round 4. Check the final pre-pilot lock adversarially before the coordinator registers it. You edit NOTHING in the campaign folder. Read LOGBOOK.md entries 24 to 27, ROOT/PREPILOT_LOCK_ROUND4.md, ROOT/notes/19_round4_design.md. The lock agent reports: ${JSON.stringify(lock)}
Check and try to break:
1. "shasum -a 256 -c PREPILOT_LOCK_ROUND4.sha256" from ROOT; the SHA-256 of the lock against the reported value.
2. Each of the fourteen decisions of entry 26 and the ten of entry 27: carried in place in lock AND design, with no sentence left that says the old thing (search for: "until", "ST-C", "second form", "case (c) alone", "three starts", "counted whatever", "1e-10", "not decided by", "waits for the coordinator"). Quote each contradiction.
3. The band rule of T3 with its two nulls and the H1 rule with bounds: can a script apply each with no judgement? Work one made-up example of each through by hand and say where two careful readers could differ.
4. Lock against code and data, by your own short scripts: the pilot selection and the two gate orbits against results/131_round4_families/pilot_selection.json; the counted walks against the stored label files; gate limits and criterion d, ladder rule and cost formula in experiments/133_round4_pilot/ against the lock; constants of both forms in the lock against RULE_TEXT_ROUND4.md (amended) and r4_rule.py 1.1; the library's behaviour on a missing rotation and on K given as text.
5. The blind rule: search ROOT and /private/tmp/claude-501/s/728465154207/scratchpad/ for any neighbour record, share, measured radius or predicted radius of an orbit of a test family (ids r4n1, r4n2, r4n3, r4k, r4u4, scout probes). The stand-ins r4standin-... are development data. Run the pilot runner's guard: it must refuse now.
6. Wording: sentences in the lock that say more than was measured or use a forbidden word.
Severity: "blocker" = can change which orbits are pilot or test orbits, a gate verdict, a ladder, a bar verdict, the orbits a bar is read on, or a predicted radius, or breaks the blind rule; "major" = a contradiction or undefined case that a pilot or the pipeline will meet; "minor" = the rest. Give for each the exact place, what is wrong, the exact fix. ready_for_pilots is true only with no blocker and no major finding.`, { label: 'lock-check', phase: 'Verify', schema: VERIFY_SCHEMA })

  let repair = null
  const serious = verdict ? verdict.findings.filter(f => f.severity !== 'minor') : []
  if (verdict && serious.length) {
    log('lock-check: ' + serious.length + ' blocker/major findings; one repair pass')
    repair = await agent(COMMON('lock-final-repair', 3) + `
YOUR TASK: repair the final pre-pilot lock after its adversarial check. You own ROOT/PREPILOT_LOCK_ROUND4.md, ROOT/PREPILOT_LOCK_ROUND4.sha256, ROOT/notes/19_round4_design.md and experiments/135_round4_lock/ (rebuild with its sequence, adding a pass "f"). You may correct a script or README under experiments/133_round4_pilot/ only where a finding shows that it contradicts the lock or LOGBOOK entries 26 and 27 (then run its tests and update its SHA256.txt). Read LOGBOOK.md entries 24 to 27.
The lock agent reported: ${JSON.stringify(lock)}
The checker's findings: ${JSON.stringify(verdict.findings)}
Repair every blocker and major finding and each minor one that is a plain error, as proposed or otherwise with your reason, taking the reading under which a claim is harder to reach. A finding that would change a bar value, a set, or a decision of entries 26 and 27 is NOT applied: list it in returned_to_coordinator. Rebuild the lock and its checksum list; "shasum -a 256 -c" from ROOT; run the consistency checks and the test files of experiments 131, 132, 133; check that the pilot runner's guard refuses now. In changes_made list each finding with what you did. ready_for_pilots is true only if nothing undecided can change which orbits are pilot orbits, a gate criterion, the ladder rule, a bar, a set, the orbits a bar is read on, or a predicted radius.`, { label: 'lock-final-repair', phase: 'Verify', schema: LOCK_SCHEMA })
  }
  return { lock, verdict, repair }
}

const CMP_SCHEMA = {
  type: 'object',
  properties: {
    summary: { type: 'string' },
    library_sha256: { type: 'string' },
    second_code_sha256: { type: 'string' },
    rule_text_sha256: { type: 'string' },
    T_text: { type: 'string' },
    T_own: { type: 'string' },
    numbers_a_coordinator_needs: { type: 'array', items: { type: 'string' } },
    open_points: { type: 'array', items: { type: 'string' } },
    agreement_reached: { type: 'boolean' },
  },
  required: ['summary', 'library_sha256', 'second_code_sha256', 'rule_text_sha256', 'T_text', 'T_own', 'numbers_a_coordinator_needs', 'open_points', 'agreement_reached'],
}

const secondBranch = async () => {
  const fix = await agent(COMMON('second-code-amend', 4) + `
YOUR TASK: you continue the work of the author of the independent second code under experiments/136_round4_second_code/code/ (read its README.md and r4second.py; you own that folder and results/136_round4_second_code/second/).
INDEPENDENCE: you may read ONLY ROOT/experiments/132_round4_rule/RULE_TEXT_ROUND4.md (it was amended today: read its section "Amendment 1" and then the whole text again), the inputs under ROOT/results/136_round4_second_code/inputs/, and the second code's own two folders. You must NOT open, list, import or run anything else under experiments/132_round4_rule/ or results/132_round4_rule/, nor experiments/130_round4_design/, results/130_round4_design/, ROOT/src/, experiments/110_round3_test/, 117 to 119, the compare folders of experiment 136, LOGBOOK.md, notes/, PROTOCOL*.md, PREPILOT_LOCK_ROUND4.md. Do not grep across ROOT.
Bring the code to the amended text: for each sentence of Amendment 1 say whether the code already does it or what you changed (the order in which cases are counted when more than one applies is one known difference). Change nothing that the text does not ask for. Keep the command-line entry (JSONL of preparation rows in, CSV out, --workers) and make sure it can be called for one orbit set at a time by a pipeline: document the exact command, the columns and the exit codes in README.md; version text "r4second 1.2". Check the worked numbers of section 7 again. Then run all 855 development orbits and the 24 stand-ins (text's directions seed 1 and seed 2, and own directions with the stored own seed), keep the earlier tables as dev_second_round2.csv and standin_second_round2.csv, write dev_second.csv and standin_second.csv and update SHA256.txt BEFORE any comparison. State how many cells differ from the round-2 tables (CPU columns apart) and why. Return what changed, every remaining text point, the timing.`, { label: 'second-code-amend', phase: 'Second code', schema: RESULT })

  const cmp = await agent(COMMON('compare-3', 4) + `
YOUR TASK (round 3 of the comparison): compare the independent second code (experiments/136_round4_second_code/code/, now version 1.2) with the library after rule amendment 1 (experiments/132_round4_rule/r4_rule.py, version 1.1) and read the tolerances again. You own results/136_round4_second_code/compare/ and experiments/136_round4_second_code/compare/ (add round-3 files; change no earlier file). You edit neither code nor the rule text.
Read LOGBOOK.md entry 27 (decisions 7 and 8), results/136_round4_second_code/compare/REPORT_round2.md, and the definition now fixed for the difference behind the tolerances: the difference of an orbit is abs(P of the second code / P of the library - 1), the larger of the two forms, over the orbits on which both codes give a radius; orbits on which only one code gives a radius are listed.
The second-code agent reports: ${JSON.stringify(fix)}
The amendment agent reports: ${JSON.stringify(amend)}
Do: (1) check second/SHA256.txt against the tables before reading a cell; (2) run the library 1.1 fresh on all 855 + 24 input rows, seed 1 and seed 2, and compare with the stored tables of results/132_round4_rule/; (3) compare second code and library as in round 2: text's directions seed 1 and seed 2, own directions against library seed 1, every flag, carrier, status and case number; (4) run altered rows for every case of section 4.2 of the text that can be reached by altering an input row (include the cases that amendment 1 touched: K as text, K as a truth value, m not a pair, entries as texts or truth values, missing rotation, twist.status not 'ok', and two cases applying at once) and state for each whether both codes give the same status and case; (5) state T_text and T_own by the rule of entry 27, decision 8 (T_text: the default 1e-4 or the largest measured difference if larger; T_own: the largest measured difference rounded up to the next 0.01 %, or 1 % if that is larger), with the orbit that sets each; (6) write REPORT_round3.md and the per-orbit CSV.
agreement_reached is true when every orbit is within the stated tolerances, statuses and case numbers agree on every row run, and no difference remains that is a fault of either code.`, { label: 'compare-3', phase: 'Second code', schema: CMP_SCHEMA })
  return { fix, cmp }
}

const [lockRes, secondRes] = await parallel([lockBranch, secondBranch])
return { amend, lock: lockRes, second: secondRes }
