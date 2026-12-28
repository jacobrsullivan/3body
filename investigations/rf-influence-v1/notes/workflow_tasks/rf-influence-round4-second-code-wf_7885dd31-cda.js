export const meta = {
  name: 'rf-influence-round4-second-code',
  description: 'Round 4: an independent second code written from RULE_TEXT_ROUND4.md alone, run on the 855 development orbits and the stand-ins; comparison with the library; tolerances fixed by the rule of the design',
  phases: [
    { title: 'Inputs', detail: 'export the preparation rows of the development orbits and stand-ins' },
    { title: 'Second code', detail: 'written from the rule text alone' },
    { title: 'Compare', detail: 'library against second code; tolerances; at most two fix rounds' },
  ],
}

const ROOT = '/Users/bob/Developer/3body/wp1-wp4-demo-v1/investigations/rf-influence-v1'
const SCR = '/private/tmp/claude-501/s/728465154207/scratchpad/r4second'

const COMMON = (label, procs) => `
You are one agent of a research campaign on the planar three-body problem. Your label: ${label}.
Campaign folder ROOT = ${ROOT}. Run NO git command of any kind. Python: ROOT/.env/bin/python -B with PYTHONDONTWRITEBYTECODE=1 (heyoka, numpy, scipy, mpmath are installed there). Scratch folder: ${SCR}/${label}/ (create it). Use at most ${procs} processes at a time; other agents share the 14 cores.

HARD RULES:
1. BLIND RULE. No neighbour may be integrated and no candidate or predicted radius computed, printed or stored for any orbit of a round-4 test family (anything under results/131_round4_families/, ids beginning with r4, and the 259 scout probe orbits under results/130_round4_design/families/). You work on development orbits of rounds 1 to 3 and on the Lagrange stand-ins of results/132_round4_rule/ only.
2. FROZEN FILES. Never edit a file named in ROOT/ROUND3_FREEZE_MANIFEST.txt or ROOT/experiments/080_lockbox/FREEZE_MANIFEST.txt, nor anything under results/110_round3_test/, nor PROTOCOL*.md, REPORT*.md, LOGBOOK.md, PREPILOT_LOCK_ROUND4.*, notes/19_round4_design.md, RULE_TEXT_ROUND4.md. Never run experiments/110_round3_test/r3_run.py or r3_analyse.py or the round-3 pytest files inside ROOT.
3. SEALED DATA. Never open data/*/sealed/, never set RFI_UNSEAL_LOCKBOX, never run data/liliao_large/loader.py by itself.
4. WORDING for the record: plain declarative English; "linearly stable", never bare "stable"; no "proves", "validated", "confirmed", "works"; no novelty words.
5. Report faithfully what you did, what you checked and what you did not check.
`

const RESULT = {
  type: 'object',
  properties: {
    summary: { type: 'string' },
    files_written: { type: 'array', items: { type: 'string' } },
    numbers_a_coordinator_needs: { type: 'array', items: { type: 'string' } },
    text_points: { type: 'array', items: { type: 'string' } },
    open_points: { type: 'array', items: { type: 'string' } },
  },
  required: ['summary', 'files_written', 'numbers_a_coordinator_needs', 'text_points', 'open_points'],
}

phase('Inputs')
const inputs = await agent(COMMON('inputs-export', 2) + `
YOUR TASK: export the inputs for an independent second code, so that its author never has to open the library. You own NEW folders experiments/136_round4_second_code/inputs_export/ and results/136_round4_second_code/inputs/.
Read experiments/132_round4_rule/README.md, section 2 of experiments/132_round4_rule/RULE_TEXT_ROUND4.md ("Inputs: the preparation row") and the loader the library used for the 855 development orbits (experiments/132_round4_rule/r4_dev.py and r4_dev_run.py). Write:
- results/136_round4_second_code/inputs/dev_prep.jsonl: one line per development orbit (all 855, in the order of results/132_round4_rule/dev_per_orbit.csv), each line holding exactly the preparation row that section 2 of the rule text describes (the same fields as results/132_round4_rule/standin_prep.jsonl: id, orb, twist, K, m, and anything else the text names as an input), with full double precision (repr round trip);
- results/136_round4_second_code/inputs/standin_prep.jsonl: a byte copy of results/132_round4_rule/standin_prep.jsonl;
- results/136_round4_second_code/inputs/README.md: the fields, the counts, the SHA-256 of both files, and a statement that NO output of the library (no radius, no level, no excursion) is in these files. Check that statement by listing the keys of every line.
Verify that feeding a row of dev_prep.jsonl to the library's predict gives the stored value of dev_per_orbit.csv for at least 20 orbits spread over the sets (this check is yours; its numbers stay out of the inputs folder).
Return counts, checksums and anything a reader of the rule text alone would be missing in these rows.`, { label: 'inputs-export', phase: 'Inputs', schema: RESULT })

phase('Second code')
const P_SECOND = COMMON('second-code', 4) + `
YOUR TASK: write an independent second code for the round-4 predicted radii FROM THE RULE TEXT ALONE and run it on the development orbits and the stand-ins. You own NEW folders experiments/136_round4_second_code/code/ and results/136_round4_second_code/second/.

INDEPENDENCE (the whole value of your work): you may read ONLY (a) ROOT/experiments/132_round4_rule/RULE_TEXT_ROUND4.md and (b) the input files under ROOT/results/136_round4_second_code/inputs/ (dev_prep.jsonl, standin_prep.jsonl, README.md). You must NOT open, list the contents of, import or run: anything else under experiments/132_round4_rule/ or results/132_round4_rule/; experiments/130_round4_design/ and results/130_round4_design/ (they hold an earlier second code and the scout's rule); any file under ROOT/src/; experiments/110_round3_test/, 117_validity_cap/, 118_cap_judge/, 119_round3_recompute/; results of earlier predictions anywhere; LOGBOOK.md, notes/, PROTOCOL*.md, REPORT*.md, PREPILOT_LOCK_ROUND4.md. Do not grep across ROOT. Use only general numerical libraries (numpy, scipy, heyoka, mpmath, the standard library): your own equations of motion, your own variational flow, your own linear algebra, your own generator arithmetic as the text writes it out. If the text does not tell you something you need, do NOT look it up in the campaign: take the reading you judge most literal, write it down as a text point, and go on.

The inputs-export agent reports about the input files: ${JSON.stringify(inputs)}

Do:
1. Implement the definition of section 3 of the text (R4-1 to R4-13), the rule, ties and undefined cases of section 4 with every numbered case, both registered forms, the comparator, the flags, the first cloud (seed 1) and the second cloud (seed 2) with the text's directions, and in addition a variant "own directions": the same numbers of phases and directions, but the directions drawn by a generator of your own choice (state it), which the text does not fix.
2. Check yourself against the worked numbers of section 7 of the text (orbits A and B and the made-up list of lines) and report each comparison with its relative difference. These worked numbers are the only outputs of anybody else that you may look at.
3. A command-line entry: input a JSONL of preparation rows, output a CSV with one row per orbit: id, every intermediate the text names per orbit (the two base radii, E_perp, the cap, the level quantities, the flags), form R, form V, the comparator, for seed 1, for seed 2 and for own directions, the case number where a form abstains, and CPU seconds. Deterministic; a --workers option.
4. Run it on all 855 development orbits and all stand-ins. Write results/136_round4_second_code/second/dev_second.csv and standin_second.csv with their SHA-256 in a SHA256.txt, BEFORE anyone compares them with the library. Report CPU seconds per orbit (median, largest, and how it grows with the number of revolutions or the period), since this code must later predict every selected test orbit, some with periods of several hundred time units.
5. README.md in the code folder: how to run it, which libraries it uses, every text point.
Return in text_points EVERY place where the text was silent, ambiguous, or could be read two ways, with the section, the two readings and the one you took; in numbers_a_coordinator_needs the worked-number comparisons, counts of orbits predicted / abstained per case, and the timing.`
let second = await agent(P_SECOND, { label: 'second-code', phase: 'Second code', schema: RESULT })

const CMP_SCHEMA = {
  type: 'object',
  properties: {
    summary: { type: 'string' },
    library_sha256: { type: 'string' },
    numbers_a_coordinator_needs: { type: 'array', items: { type: 'string' } },
    T_text: { type: 'string' },
    T_own: { type: 'string' },
    orbits_beyond_default_tolerance: { type: 'number' },
    discrepancies_for_second_code_author: { type: 'array', items: { type: 'string' } },
    text_changes_proposed: { type: 'array', items: { type: 'string' } },
    library_faults_suspected: { type: 'array', items: { type: 'string' } },
    files_written: { type: 'array', items: { type: 'string' } },
    open_points: { type: 'array', items: { type: 'string' } },
    agreement_reached: { type: 'boolean' },
  },
  required: ['summary', 'library_sha256', 'numbers_a_coordinator_needs', 'T_text', 'T_own', 'orbits_beyond_default_tolerance', 'discrepancies_for_second_code_author', 'text_changes_proposed', 'library_faults_suspected', 'files_written', 'open_points', 'agreement_reached'],
}

phase('Compare')
const cmpPrompt = (round, secondResult, prev) => COMMON('compare-' + round, 4) + `
YOUR TASK (round ${round}): compare the independent second code with the library and fix the tolerances by the rule of the design. You own NEW folder results/136_round4_second_code/compare/ and experiments/136_round4_second_code/compare/. You do NOT edit the second code (experiments/136_round4_second_code/code/), the library (experiments/132_round4_rule/), or RULE_TEXT_ROUND4.md.
Read ROOT/notes/19_round4_design.md section 4.8 (decided within tolerance; the tolerance defaults 1e-4 for a code that follows the text and 1 % for a code with its own directions, each raised to the largest difference measured on the 855 development orbits and the stand-ins if that is larger; one orbit beyond tolerance is a flag, more than 5 % of a set is a deviation), experiments/132_round4_rule/README.md and RULE_TEXT_ROUND4.md.
The second-code author reports: ${JSON.stringify(secondResult)}
${prev ? 'The comparison of the round before reported: ' + JSON.stringify(prev) : ''}
Do:
1. First check that results/136_round4_second_code/second/SHA256.txt matches dev_second.csv and standin_second.csv (they were written before any comparison).
2. Run the library (experiments/132_round4_rule/r4_rule.py; record its SHA-256, another agent may have repaired one default in it today) on the same input rows (results/136_round4_second_code/inputs/), seed 1 and seed 2, or use results/132_round4_rule/dev_per_orbit.csv and standin_per_orbit.csv after checking on at least 50 orbits that they equal a fresh run.
3. Compare per orbit and per quantity: form R, form V, both base radii, E_perp, the cap, the comparator, the flags, the abstention cases; seed 1 against seed 1 and seed 2 against seed 2 (the text's directions: this fixes T_text), second code's own directions against library seed 1 (this fixes T_own), and library seed 1 against library seed 2 for reference. Give the distribution of relative differences (median, 99th percentile, largest, the orbit of the largest) per development set and for the stand-ins, and the count of orbits beyond the defaults 1e-4 and 1 %.
4. Diagnose every orbit beyond the default tolerance and every disagreement of a flag or an abstention: is it (a) a fault of the second code, (b) a place where the text can be read two ways (then quote the text and say which reading each code took), or (c) a place where the library departs from the text? For (a) write in discrepancies_for_second_code_author ONLY what an author who must not see the library may be told: the orbit id, the quantity, the two values, and the section of the TEXT you think was misread; no library code, no description of how the library computes it. For (b) propose the exact clarifying sentence in text_changes_proposed (a clarification must leave the library's values unchanged). For (c) describe it in library_faults_suspected with the evidence.
5. State T_text and T_own by the rule (default or the largest measured difference if larger), per the design, and whether the rule's result is usable: a T_text far above 1e-4 means the text does not yet fix the number.
6. Write results/136_round4_second_code/compare/REPORT_round${round}.md with tables, and the per-orbit CSV.
agreement_reached is true when no item of kind (a) remains and every orbit is within the stated tolerances.`

let cmp = await agent(cmpPrompt(1, second, null), { label: 'compare-1', phase: 'Compare', schema: CMP_SCHEMA })
const history = [{ second, cmp }]
let round = 1
while (cmp && !cmp.agreement_reached && cmp.discrepancies_for_second_code_author.length && round < 3) {
  round++
  const fix = await agent(COMMON('second-code-fix-' + round, 4) + `
YOUR TASK: you continue the work of the author of the independent second code under experiments/136_round4_second_code/code/ (read its README.md and code; you own that folder and results/136_round4_second_code/second/).
INDEPENDENCE: you may read ONLY ROOT/experiments/132_round4_rule/RULE_TEXT_ROUND4.md, the inputs under ROOT/results/136_round4_second_code/inputs/, and the second code's own folders. You must NOT open, list, import or run anything else under experiments/132_round4_rule/ or results/132_round4_rule/, nor experiments/130_round4_design/, results/130_round4_design/, ROOT/src/, experiments/110_round3_test/, 117 to 119, results/136_round4_second_code/compare/, LOGBOOK.md, notes/, PROTOCOL*.md, PREPILOT_LOCK_ROUND4.md. Do not grep across ROOT.
A comparison with the library found differences. You are told only where: ${JSON.stringify(cmp.discrepancies_for_second_code_author)}
For each: read the text again. If the text supports a different reading from the one the code took, and that reading is at least as literal, repair the code and say what you changed; if the text does not support a change, change nothing and say so (the text is then at fault, which is a finding, not a failure of yours). Never fit the code to the other value without a reason in the text. Then run the code again on all 855 development orbits and the stand-ins, keep the earlier outputs as dev_second_round${round - 1}.csv and standin_second_round${round - 1}.csv, write the new dev_second.csv and standin_second.csv and update SHA256.txt before any comparison. Return what changed and every text point.`, { label: 'second-code-fix-' + round, phase: 'Compare', schema: RESULT })
  if (!fix) break
  second = fix
  cmp = await agent(cmpPrompt(round, second, cmp), { label: 'compare-' + round, phase: 'Compare', schema: CMP_SCHEMA })
  history.push({ second, cmp })
}
return { inputs, history, rounds: round }
