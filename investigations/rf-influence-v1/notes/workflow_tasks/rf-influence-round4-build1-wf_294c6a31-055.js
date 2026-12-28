export const meta = {
  name: 'rf-influence-round4-build1',
  description: 'Round 4, build run 1: merged design, final family generators with candidate lists (records only), final rule library with its text, then the pre-pilot lock with checksums',
  phases: [
    { title: 'Build', detail: 'merged design; generators and lists; rule library and text' },
    { title: 'Lock', detail: 'pre-pilot lock assembled and checked against the files' },
  ],
}

const ROOT = '/Users/bob/Developer/3body/wp1-wp4-demo-v1/investigations/rf-influence-v1'

const RULES = `
You work inside the research campaign folder ${ROOT} (ROOT). Date: 27 December 2026. Round 4 is the fourth and LAST iteration round of a campaign on this question of the owner: find a quantity, computable from one repeating (periodic) planar three-body orbit, that predicts whether, and how far around it, motion is regular "forever" (the campaign can only measure "regular over N periods").

READ FIRST, in this order: ROOT/LOGBOOK.md entries 24 and 25 (aims and rules of round 4; the coordinator's twelve design decisions: THEY BIND YOU); ROOT/results/130_round4_design/judge-sceptic/JUDGEMENT.md and judge-owner/JUDGEMENT.md (the "must change" lists are accepted in full); ROOT/results/130_round4_design/design-transfer-first/DESIGN.md (the frame) and design-best-rule/DESIGN.md (named elements only); the scouts' reports ROOT/results/130_round4_design/families/REPORT.md, rule/REPORT.md, horizon/REPORT.md; ROOT/REPORT_round3.md sections 1, 5, 6; ROOT/PROTOCOL_ROUND3.md (the model for a protocol: read the parts your task touches).

HARD RULES:
- Run no git command.
- Never edit, move or delete: any file listed in ROOT/ROUND3_FREEZE_MANIFEST.txt or ROOT/experiments/080_lockbox/FREEZE_MANIFEST.txt; anything under ROOT/results/110_round3_test/ or ROOT/results/130_round4_design/ or ROOT/experiments/130_round4_design/ (copy from them); ROOT/LOGBOOK.md; ROOT/PROTOCOL_ROUND3.md; ROOT/PROTOCOL.md; ROOT/REPORT*.md. NEVER run ROOT/experiments/110_round3_test/r3_run.py or r3_analyse.py with the campaign folder as target. Do not run pytest on the round-3 tests (your own new tests in your own folder are fine: run them with -p no:cacheprovider).
- Sealed data: never set RFI_UNSEAL_LOCKBOX; never open anything under ROOT/data/*/sealed/; run no loader file as a program; catalogue data only through ROOT/src/rfi_r3/catalog_round3.py.
- BLIND RULE for orbits of the round-4 test families (horseshoe N1, quasi-satellite type N2, resonant N3, and the fresh candidates of the controls K and U4): before the freeze nothing is computed on them except the periodic orbit itself, its period, its linear stability quantities and its scope flags. NO neighbour of such an orbit is integrated and NO candidate radius (rho_geo, rho_res, E_perp, rho_S2, P, PU or any other) is computed for it, by anyone, before the freeze. The 259 orbits of ROOT/results/130_round4_design/families/all_orbits_with_stability_computed.csv are excluded from every test list.
- Python: ROOT/.env/bin/python -B with PYTHONDONTWRITEBYTECODE=1 exported (no __pycache__). CPU: at most the number of processes your task states.
- Write only into the folders your task names. Write no full id of a round-3 test orbit anywhere.
- Wording in every text: plain full sentences; terms defined at first use; never "forever", "stable" without "linearly", "proved", "validated", "confirmed", "works" for a measured quantity; "met its registered bars"; no claim of novelty; statements from memory of the literature marked "from memory, not checked against a source". Say what you did not check.
`

const OUT_SCHEMA = {
  type: 'object',
  properties: {
    files_written: { type: 'array', items: { type: 'string' } },
    summary: { type: 'string' },
    numbers_a_coordinator_needs: { type: 'array', items: { type: 'string' } },
    decisions_taken_by_you: { type: 'array', items: { type: 'string' }, description: 'every choice the sources left open and how you settled it' },
    open_points: { type: 'array', items: { type: 'string' } },
  },
  required: ['files_written', 'summary', 'numbers_a_coordinator_needs', 'decisions_taken_by_you', 'open_points'],
}

phase('Build')
const built = await parallel([
  () => agent(`${RULES}
YOUR TASK (label: merged-design): write ROOT/notes/19_round4_design.md, the single merged design of the round-4 test that the coordinator's decisions (LOGBOOK entry 25) and the two judges' recommendations define. Write only that file (scratch: /private/tmp/claude-501/s/728465154207/scratchpad/r4build/merged-design/). At most 2 processes, for small checks on development data only.
It must be complete enough that a protocol writer, a pipeline builder and a statistician can each work from it without asking: every element stated once, with its source (which design section or judge point it comes from), and every place where the two designs or the judges disagree resolved as entry 25 says, or, where entry 25 is silent, resolved by you with the reason (list these in your answer). Contents:
1. Claim under test, the two forms R and V (named exactly so; definitions by reference to the rule text that another agent is finalising as ROOT/experiments/132_round4_rule/RULE_TEXT_ROUND4.md; give the constants here), the rule that fixes which form the campaign names at the end (entry 25, decision 2), the scope condition, the label (v2 unchanged) and horizon.
2. The sets N1, N2, N3, K, U4: status clause of each (what a sceptic objects; N3's status "extrapolation within the construction of set U"), region, stream, list length, quotas (in scope, linearly unstable with quotas and search limits so that bar W is testable), the N2 rule for hierarchical members (another agent, label "generators", defines and implements the criterion that reads the orbit alone; refer to its file ROOT/experiments/131_round4_families/N2_HIERARCHY_RULE.md and state the requirement), exclusions, strata.
3. Pilots: what each computes, the two-orbit horseshoe gate with its criteria (usability of label and numerics only; the excursion-sampling agreement test of decision 6 with its 2 % limit and its consequence), the ladder rule written before any pilot (24 pilot rungs from 1e-6 to 0.562; how the test ladder follows mechanically from pilot radii and level shifts), cost rules, the order of cuts (decision 10).
4. Bars: T1, T2 (both forms of the order bar), T3 (exact definition of the two opponents fitted without the scored orbit; band and words), W, C (set U4), the control check on K, the decided-within-tolerance rule with its five evaluations, what makes a set uninformative (three conditions; none on a share), verdict words per form, the table of patterns with a fixed sentence skeleton for each (including the four combinations of the two forms, the case of one decided not-seen set, "order could not be tested" kept apart from "tested and missed", the stratum "the cap is the smaller radius" clause), and the readings with no verdict (rho_S2; one radius fitted on all development families; rho_p; a label rule fitted on pilot orbits).
5. Horizon part: lists, horizons, rungs plan, H1 to H4, per-family uninformative conditions, fixed sentences, the statement that label v2 becomes stricter with the horizon; no extrapolation sentence.
6. Protections and order of operations: pre-pilot lock (what it holds), freeze manifest, seals (predictions of both forms, second-code predictions and seed-2 cloud sealed in stage 1 before any neighbour run), reviews, audit of everything seen of each test family, independent recomputation after the run, what counts as a deviation (single orbit beyond text tolerance = flag; more than 5 % of a set = deviation).
7. Simulations required before the freeze, each with the bar it supports and the rule for changing a band or word shown to be a coin toss.
8. Budget at 8.4 CPU hours per wall hour, step by step, and the list of development steps before the freeze with owner (which later agent does it).
9. A table "what the report may say in each outcome" in plain words for the owner, and what the rule is silent on.
Keep it under about 9,000 words; tables where they help. Return the summary, the numbers a coordinator needs, every decision you took yourself, and open points.`, { label: 'merged-design', phase: 'Build', schema: OUT_SCHEMA }),

  () => agent(`${RULES}
YOUR TASK (label: generators): the final generators of the round-4 families and their candidate lists. Code folder: ROOT/experiments/131_round4_families/ (new). Output folder: ROOT/results/131_round4_families/ (new). At most 5 processes.
Start from the scout's code (ROOT/experiments/130_round4_design/families/: copy what you need, do not edit it there) and from the generators of round 3 (ROOT/experiments/111_lagrange_rehearsal/lagrange_family.py, ROOT/experiments/114_unseen_family/unseen_family_pro.py: import or copy; they are frozen, do not edit).
1. One module per family with a documented, deterministic construction: N1 co-orbital horseshoe orbits; N2 co-orbital orbits of the quasi-satellite type; N3 planetary-type prograde resonant orbits 2:1, 3:1, 3:2; K elliptic Lagrange solutions (region of set L of round 3, new stream); U4 prograde hierarchical orbits (region of set U of round 3, new independent stream). Regions, streams (numpy default_rng seeds), list lengths and draw rules as in ROOT/results/130_round4_design/design-transfer-first/DESIGN.md (sets N1, N2, N3, K; pilots with streams k = 21 to 23, 8 plain and 8 edge draws) and as LOGBOOK entry 25 decision 3 says for U4 (32 in scope plus 8 linearly unstable; choose list length from the round-3 yield of set U: 64 in scope from 176 walked). Each candidate has an id that encodes family and list position, never its masses.
2. For N2: define and implement the criterion "hierarchical member" that reads the orbit alone (for example from the minimum and maximum separations of the two light bodies relative to their distance from the heavy body over one period, or from the winding of the light pair about each other), fixed now and before any pilot; test it on the scout's probe orbits (4 of 19 in-scope probes showed the retrograde hierarchy); write ROOT/experiments/131_round4_families/N2_HIERARCHY_RULE.md with the exact definition, the threshold and how it was chosen (linear quantities and geometry only; no neighbour, no radius).
3. Build the candidate lists: test lists and, separately, pilot lists, with no shared masses between any two lists and none of the 259 excluded scout orbits (check by parameters to a tolerance you state). For every candidate: the closed periodic orbit as a record in the format the frozen preparation takes (see how ROOT/experiments/114_unseen_family/u01_lists.py stores records), with closure error and period. For horseshoe candidates that do not close to the 1e-12 bound of the frozen preparation: record them as "not closed" (counted, skipped), as the design says.
4. Counts allowed before the freeze (LOGBOOK entry 25 decision 8): label every test and pilot candidate linearly stable / unstable with the frozen labeller functions and compute its scope flags (protocol section 4 of PROTOCOL_ROUND3.md; twist status; turns of the slower angle in 2,000 periods), exactly as the blind chain of the scout did. From these counts alone decide whether each test list is long enough for its quotas (64 in scope for N1, N2 non-hierarchical, N3; 32 for K and U4; linearly unstable quotas: at least 8 where the family has them) with a margin of 1.5; lengthen a short list from the same stream and say so. Store labels and flags; store NO radius of any kind. State in a file SELECTION_NOT_BLIND.md that list lengths were set with these counts in view.
5. Tests (pytest in your code folder, run them): determinism of every list (rebuilt twice, byte-equal), exclusions hold, no shared masses, records load in the frozen preparation, the N2 criterion on the probes.
6. Write README.md (how each family is built, in words a physicist can follow; regions; commands; times; what was computed on test candidates: orbit, linear quantities, scope flags, nothing else) and LISTS_SHA256.txt with the SHA-256 of every list file and generator module.
Return the summary; the numbers a coordinator needs (per family: candidates, closed, linearly stable, in scope, hierarchical, linearly unstable, expected quota reach, CPU time; period in revolutions and steps per period for cost estimates); every decision you took; open points.`, { label: 'generators', phase: 'Build', schema: OUT_SCHEMA }),

  () => agent(`${RULES}
YOUR TASK (label: rule-library): the final, text-fixed definition of the two registered forms and the library that computes them. Code folder: ROOT/experiments/132_round4_rule/ (new). Output folder: ROOT/results/132_round4_rule/ (new). At most 4 processes.
Start from the scout's library ROOT/experiments/130_round4_design/rule/rule4.py and its report section 5 (steps R4-1 to R4-13); copy, do not edit there.
1. Write ROOT/experiments/132_round4_rule/RULE_TEXT_ROUND4.md: the complete definition in words and formulas of form R = min(rho_geo, 1.41 / E_perp) with every constant of round 3 (all resonance lines of order at most 4; fractions 0.25 for orders 1 and 2, 0.5 for order 3, 1 for order 4) and form V = PU = min(rho_res, 1.41 / E_perp) (sign-definite lines left out; fraction 1/4 for every order up to 4), both on the text-fixed cloud (2,048 phases, 1,024 directions per phase, seed 1; the generator in whole-number arithmetic written out so that another programmer gets the same bits; projection onto the reduced normal space in the scale-free norm; phase-time arithmetic written out), plus the second cloud (seed 2) used by the tolerance rule, plus the comparator rho_S2. The text must be sufficient BY ITSELF: an agent who reads only this file and the format of a preparation row must be able to write a second code. Include: inputs taken from the preparation row (which fields; note that the seal of round 3 covered only part of the row: say which fields the prediction reads), every tie and undefined case (abstention, infinite radius, no resonance line left after the sign rule, cap not defined), units, and worked numbers for two development orbits (inputs and every intermediate value) so that a second code can check itself. Do not include any code of the library in the text.
2. Final library r4_rule.py (both forms, cap, stratum flags "the cap is the smaller radius", "a sign-definite line carries the level of rho_geo", ill-conditioned flag, CPU time), with tests: reproduces the scout's numbers on the 855 development orbits (state the largest difference), basis independence on a sample with three bases, determinism.
3. Stand-in orbits with light masses (judge-owner's must-change): build elliptic Lagrange orbits of the seen family with light masses of 3e-5 to 3e-4 and of 0.005 to 0.05 (two bodies light, one heavy), as many as 24, with the frozen Lagrange generator if its region allows or with a copy whose region you extend, and run the library on them with three bases: does it run, how long, what tolerance holds? These are development orbits of a seen family, not test orbits. Report failures of the prediction for any class of orbit.
4. Continuity table: form R on the text-fixed cloud against the registered round-3 P for the 512 round-3 in-scope orbits (per-set median x, half width, share of near pairs right, side of each round-3 bar), so that the protocol can state in what sense round 3 speaks for form R. And form V on the same orbits, same table.
5. Timing per orbit at the registered cloud size, for both forms together.
Write README.md and SHA256.txt (library, text, tests). Return the summary, the numbers a coordinator needs (tolerances measured, timings, continuity table highlights), every decision you took (every tie or undefined case you had to settle in the text), and open points.`, { label: 'rule-library', phase: 'Build', schema: OUT_SCHEMA }),
])

const names = ['merged-design', 'generators', 'rule-library']
const builtOut = built.map((b, i) => ({ label: names[i], result: b }))
log('build agents done: ' + builtOut.map(b => b.label + (b.result ? '' : ' FAILED')).join(', '))

phase('Lock')
const LOCK_SCHEMA = {
  type: 'object',
  properties: {
    lock_path: { type: 'string' },
    lock_sha256: { type: 'string' },
    files_covered: { type: 'number' },
    inconsistencies_found_and_how_resolved: { type: 'array', items: { type: 'string' } },
    unresolved_for_coordinator: { type: 'array', items: { type: 'string' } },
    ready_for_pilots: { type: 'boolean' },
    reason: { type: 'string' },
  },
  required: ['lock_path', 'lock_sha256', 'files_covered', 'inconsistencies_found_and_how_resolved', 'unresolved_for_coordinator', 'ready_for_pilots', 'reason'],
}
const lock = await agent(`${RULES}
YOUR TASK (label: prepilot-lock): assemble and check the PRE-PILOT LOCK of round 4 (LOGBOOK entry 25, decision 7; judge-sceptic's must-change). Three agents have just written: the merged design ROOT/notes/19_round4_design.md; the generators and candidate lists under ROOT/experiments/131_round4_families/ and ROOT/results/131_round4_families/; the rule text and library under ROOT/experiments/132_round4_rule/ and ROOT/results/132_round4_rule/. Their summaries:
${JSON.stringify(builtOut, null, 1)}

1. Check consistency, adversarially, before anything is locked: does the merged design agree with entry 25 on every one of the twelve decisions and with every "must change" of the two judges (make the list and tick each)? Do regions, streams, list lengths and quotas in the design equal what the generators implement (read the code and the lists, not the README)? Does RULE_TEXT_ROUND4.md define both forms exactly as the design names them, and does the library do what the text says (read both; run its tests)? Are the candidate lists free of the 259 excluded orbits and of shared masses (rerun the checks)? Is anything stored for a test candidate beyond orbit, linear quantities and scope flags (search the list files for any radius-like field)? Was any neighbour integrated (search results/131 and results/132 for neighbour records)? Where you find an inconsistency between the design and an implementation, correct the DESIGN TEXT if the implementation follows entry 25 and the judges, or report it as unresolved if the implementation is wrong (do not edit generators or library; say exactly what must change).
2. Write ROOT/PREPILOT_LOCK_ROUND4.md: a self-contained statement, fixed before any pilot neighbour run, of: the two forms (by SHA-256 of RULE_TEXT_ROUND4.md and of the library file, plus the constants in clear); the scope condition and label; for each of N1, N2, N3, K, U4 the region, stream, list file with SHA-256, generator module with SHA-256, quotas, status clause; the N2 hierarchy criterion (in clear, with the SHA-256 of its file); every bar with its statistic and value (T1, T2 in both forms, T3 with both opponents and its band, W, C, control check on K, H1 to H4), the tolerance rule; the conditions for an uninformative set; the verdict words; the pattern table with its sentence skeletons; the pilot plan (lists with SHA-256, what a pilot may compute, the horseshoe gate criteria and consequence, the excursion-sampling agreement test and its 2 % limit); the ladder rule in a form a script can apply to pilot outcomes without judgement; the cost rules and the order of cuts; the list of simulations still to be run and the rule under which a simulation may change a band or word (and that every such change will be listed in the freeze manifest with its reason); the list of everything computed so far on test-family orbits (the scout's 259 probe orbits; labels and scope flags of the candidate lists). End with a table of every file the lock covers and its SHA-256, written also as ROOT/PREPILOT_LOCK_ROUND4.sha256 in shasum format (verify it with "shasum -a 256 -c").
3. Report the SHA-256 of ROOT/PREPILOT_LOCK_ROUND4.md and of the .sha256 file, the number of files covered, every inconsistency found and how it was resolved, and anything unresolved. Set ready_for_pilots to true only if nothing unresolved could change a bar, a region, a list or the rule.
Write only: ROOT/PREPILOT_LOCK_ROUND4.md, ROOT/PREPILOT_LOCK_ROUND4.sha256, corrections to ROOT/notes/19_round4_design.md, and scratch under /private/tmp/claude-501/s/728465154207/scratchpad/r4build/lock/. At most 3 processes.`, { label: 'prepilot-lock', phase: 'Lock', schema: LOCK_SCHEMA })

return { built: builtOut, lock }
