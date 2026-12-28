export const meta = {
  name: 'rf-influence-round3-generalise',
  description: 'Round 3, before the freeze: why the rule is too generous on Lagrange orbits (development set + excursion-limit hypothesis), adversarial check, and a blind rehearsal of a second unseen family',
  phases: [
    { title: 'Develop', detail: 'Lagrange development set and diagnosis; blind rehearsal of a hierarchical family' },
    { title: 'Verify', detail: 'independent recomputation and attack of the diagnosis' },
  ],
}

const ROOT = '/Users/bob/Developer/3body/wp1-wp4-demo-v1/investigations/rf-influence-v1'
const COMMON = `
You work inside the research campaign folder ${ROOT} (call it ROOT). It is an untracked folder of a git worktree; run NO git command at all.
Python: always ROOT/.env/bin/python (see ROOT/REPLICATION.md section 1). Tests: ROOT/.env/bin/python -m pytest.

BACKGROUND (read first): ROOT/REPORT.md; ROOT/LOGBOOK.md entries 12 to 14; ROOT/results/106_refine_judge/frozen_candidates.md (exact definitions of the candidate radii rho_geo, rho_S2, rho_cov, rho_self); ROOT/experiments/106_refine_judge/README.md; ROOT/experiments/100_label_repair/README.md (outcome label v2); ROOT/experiments/104_dev_master/README.md (development master table of 441 orbits in five catalogue sets; column L = excursion of the linearised motion per unit displacement); ROOT/experiments/101_predictor_dev/README.md (how kappa_exact and L are defined); ROOT/experiments/090_replication/README.md (neighbour runner); ROOT/experiments/111_lagrange_rehearsal/ (generator lagrange_family.py, pilot scripts) and ROOT/results/111_lagrange_rehearsal/pilot_tables.md, pilot_orbits.csv.

CONTEXT. Round 3 of the campaign will be a pre-registered test of a rule "the neighbours of a repeating planar three-body orbit at distance rho are regular over the horizon exactly when the orbit is linearly stable and rho <= rho_pred", rho_pred computed from the orbit alone. Nothing is frozen yet. The primary candidate so far is rho_geo (a resonance reach: the distance at which half of a fixed cloud of neighbours has gone a set fraction of the way, in action, to its first resonance line of order <= 4). A pilot on 7 linearly stable elliptic Lagrange orbits, a family the rule's design had never seen, found rho_geo too generous: x = log10(measured rho_50 / predicted) from -0.12 to -1.05, median -0.48; rho_S2 median -0.39.

THE COORDINATOR'S OBSERVATION (a hypothesis to test hard, not a conclusion). In pilot_orbits.csv the linearised excursion per unit displacement is 220 to 490 for the Lagrange orbits, against medians of 1.1 to 4.2 in the catalogue sets. The product measured rho_50 x (linear excursion / rho) is 2.07, 3.2, 1.88, 1.82, 0.90, 1.05, 0.41 for pilot orbits P0..P6, while in the five catalogue development sets rho_50 x L never exceeds about 0.2. So in the Lagrange family the neighbours may be lost when their linearised excursion reaches about the size of the orbit itself in the scale-free norm (a global, geometric limit), before any resonance line is reached; in the catalogue families the resonance reach binds first. Candidate form: rho_pred = min(rho_geo, c_e / L), or the same limit applied ray by ray inside the cloud. With c_e = 2 the seven pilot values of x would be +0.01, +0.2, -0.03, -0.04, -0.12, -0.28, -0.25.

HARD RULES (a breach goes in your "issues" field):
- Never set RFI_UNSEAL_LOCKBOX. Never open ROOT/data/*/sealed/. Never run data/liliao_large/loader.py by itself. No sealed subset is to be read.
- Nothing may be computed on the reserved test orbits: ROOT/results/102_round3_sets/A_candidates.json, D_candidates.json, the round-3 draw of roadmap_case2 in ROOT/results/110_round3_test/sets/ (if present), and lagrange_family.test_list(). Do not print their ids.
- Do not edit any file under ROOT/experiments/080_lockbox, ROOT/src/rfi (first-freeze files), ROOT/experiments/110_round3_test, 111_lagrange_rehearsal or 112_round3_stats (other agents are working there); import from them read-only with bytecode writing switched off.
- Development-phase work must say so at the top of every document and console summary. Wording: plain English for an outside researcher; "linearly stable", never bare "stable"; never "proves", "novel", "first"; never "forever" for a measured quantity; define each term at first use; numbers with their source file.
- Stay within the worker-process limit of your task. Use your own scratch subfolder /private/tmp/claude-501/s/728465154207/scratchpad/<your-label>/ and delete it at the end; delete __pycache__ folders you create under ROOT.
- Append one row to ROOT/results/registry.csv in the format of the existing rows. Write a README.md in your experiment folder: purpose, terms, what was read and what was not, how to run (exact commands, run times), results, limits, files.
- Your final answer is data for the coordinator. Be exact, give file paths, and state the weakest point of your own work.
`
const OUT = {
  type: 'object',
  properties: {
    summary: { type: 'string' },
    recommendation: { type: 'string' },
    key_numbers: { type: 'array', items: { type: 'string' } },
    files_written: { type: 'array', items: { type: 'string' } },
    weakest_point: { type: 'string' },
    issues: { type: 'array', items: { type: 'string' } },
  },
  required: ['summary', 'recommendation', 'files_written', 'weakest_point', 'issues'],
}

const LAGDEV = `${COMMON}
YOUR TASK (label: lagdev; at most 3 worker processes): build a Lagrange DEVELOPMENT set and find out why the candidates are too generous there. Work in ROOT/experiments/113_lagrange_dev/ and ROOT/results/113_lagrange_dev/.

1. Development orbits. Draw 56 elliptic Lagrange orbits with your own seed (20261231) over the same parameter region as lagrange_family.py uses for its lists, keeping the linearly stable ones (aim for at least 44 linearly stable; add draws if needed) and at most 8 linearly unstable ones. Assert that none coincides with a member of lagrange_family.test_list() or pilot_list() (compare parameters only; smallest distance in (m1, m2, m3, e) reported) and write the list to a file that the frozen pipeline can later use as an exclusion list. The 7 + 1 pilot orbits and their stored runs are development data too: include them.
2. Measure. Neighbour runs exactly as the pilot did (same runner logic, label v2, 2,000 periods), 32 neighbours per rung, quarter decades from 1e-4 to 0.1 (extend downward for an orbit whose share is already below 1/2 at 1e-4, and upward if it is still above 1/2 at 0.1). Record for every neighbour what the label needs plus: how the run ended (completed, close approach and between which two bodies, escape), the time of the end, the stored excursion, the linearised excursion of the same displacement, and the first-order mode actions.
3. Predictions for every development orbit: rho_geo, rho_S2, rho_cov x 0.637, rho_self (functions of ROOT/experiments/106_refine_judge/candidates.py; mode projections and primitive-orbit code of experiment 105), L and kappa_exact as in experiment 101, the stability angles, Krein signs, twist, which line and order gives each candidate its value.
4. Diagnosis. Test the coordinator's hypothesis against rivals, each with numbers:
   (a) excursion limit: is measured rho_50 x L roughly constant where the resonance reach does not bind, and what is the spread? Is the limit better stated on the orbit-level L, on the linearised excursion of each neighbour (ray by ray), or on a physical quantity of the family (for example the angular libration amplitude of the two smaller bodies, or the closest approach of the linearised motion)? At the level of single neighbours inside one rung: does the neighbour's own linearised excursion tell lost from regular (area under the ROC curve), and does it do so better than its resonance level?
   (b) higher-order resonance lines: does raising the order cap (5 to 12) or counting lines in the slow angle explain the misfit without an excursion term?
   (c) horizon: does rho_50 still move between 1,000, 2,000 and (for 12 orbits) 8,000 periods?
   (d) validity of the normal form: size of the neglected terms at the predicted radius; error estimates of the twist.
   (e) anything specific to the family: very small masses in the scale-free norm, the slow stability angle (the short-period mode lies close to one turn per period), the role of eccentricity.
   What ends the lost neighbours physically (close approach of the two small bodies, exchange into a horseshoe-type motion, escape, chaos with all bodies bound)?
5. Candidate repair, if and only if the data support one mechanism clearly: write the exact formula of a combined radius with the FEWEST tuned numbers (state each number, on which orbits it was tuned, and what value a principled argument would give, for example c_e = 1 "excursion equals the size of the orbit"), implemented as a function with tests. Tune on half of the Lagrange development orbits (seeded split) and score on the other half and on the 7 pilot orbits. Then apply the combined radius UNCHANGED to the five catalogue development sets (opened, R4, pilot2, R3 merged ladder, R2b with at least 20 turns; master table of experiment 104, radii of ROOT/results/106_refine_judge/predictions.csv) and report for each: on how many orbits the new term binds, and median x, half width and near-pair accuracy before and after (near-pair accuracy as defined in frozen_candidates.md). A repair that worsens a catalogue set must be reported as such. Also report the same scores for rho_S2 and rho_cov x 0.637 each combined with the same term, so that the coordinator can choose the primary on six development sets.
6. If the hypothesis fails, say so and report what the data do support. Do not force a fit.`

const UFAM = `${COMMON}
YOUR TASK (label: ufamily; at most 2 worker processes): a BLIND rehearsal of one more family that the rule's design has not seen, to serve as the test of transfer to an unseen family. Work in ROOT/experiments/114_unseen_family/ and ROOT/results/114_unseen_family/.

Why blind: the Lagrange pilot compared predictions with measured radii and thereby turned the Lagrange family into development data. For this family NO candidate radius (rho_geo, rho_S2, rho_cov, rho_self, L-based or any other prediction of the regular radius) may be computed or printed by you for any of its orbits, and no comparison of a prediction with a measured radius may be made. You may compute what the scope condition needs: the labeller's verdict, stability angles, Krein signs, twist status, the primitive-orbit number K.

Family, in order of preference (take the first that the campaign's code can handle; spend at most one fallback attempt):
 (1) Hierarchical retrograde periodic orbits of the planar three-body problem with unequal masses (the Broucke-Hadjidemetriou-Henon type): an inner binary and a third body on a wider orbit that revolves in the opposite sense. In the limit of large separation these are two Kepler circles; a starting state built from two circular Kepler motions with a chosen period ratio is close to an orbit that repeats in a rotating frame (a relative periodic orbit), which a Newton refinement can converge. Check first whether the campaign's preparation, labeller and twist code accept orbits that close only up to a rotation (see how ROOT/src/rfi handles "relative periodic" records, ROOT/experiments/040_continuation, and the catalogue families, some of which are stored with a rotation angle); if they do not, use (2).
 (2) The same construction, prograde, with a large period ratio; or, failing that, another family that can be generated without any catalogue (state which and why).
Do:
 a. A generator module unseen_family.py with pilot_list() (at most 6 orbits) and test_list() (at least 300 candidates in a seeded draw order, seed 20270101, from which a frozen pipeline will take the first 64 linearly stable in-scope orbits and 16 linearly unstable ones if such exist), in the record format of the catalogue loaders, with refinement to a closure error comparable to the catalogue families (report it). Parameter region: mass ratios well away from the Lagrange family's dominant-mass corner and from equal masses; period ratios from the smallest that still converges up to moderately hierarchical ones; say what the region is and why.
 b. Feasibility on a coarse grid disjoint from both lists: convergence rate of the refinement, share linearly stable, K, twist status, how close the stability angles lie to 0 and 1/2, the share IN SCOPE (linearly stable, twist ok, not on a line of order <= 4, both angles at least 0.003 from 0 and from 1/2, at least 20 turns of the slower angle in 2,000 periods), cost per neighbour run.
 c. A blind ladder pilot on pilot_list() only: neighbour runs with the existing runner (label v2, 2,000 periods, 16 neighbours per rung, half decades from 1e-5 upward until every neighbour is lost) to choose the test ladder (quarter decades around the range where the shares fall; at least two rungs inside each fall) and to measure cost. Report the measured radii and the proposed ladder, and nothing about predictions.
 d. Recommend: region, ladder, neighbours per rung, expected number of in-scope orbits, CPU hours for 64 + 16 orbits, and the conditions under which the set must be declared uninformative.
If neither family can be made to work, say so with the evidence; do not improvise beyond one fallback.`

phase('Develop')
const [lagdev, ufam] = await parallel([
  () => agent(LAGDEV, { label: 'develop:lagrange', phase: 'Develop', schema: OUT }),
  () => agent(UFAM, { label: 'develop:unseen-family', phase: 'Develop', schema: OUT }),
])

phase('Verify')
const verify = await agent(`${COMMON}
YOUR TASK (label: lagverify; at most 3 worker processes): adversarial check of the Lagrange diagnosis, before the coordinator changes the rule that goes to a pre-registered test. Work in ROOT/experiments/115_lagrange_verify/ and ROOT/results/115_lagrange_verify/.

The diagnosis agent reported:
SUMMARY: ${lagdev ? lagdev.summary : '(no result returned; read ROOT/experiments/113_lagrange_dev/README.md and its results folder)'}
RECOMMENDATION: ${lagdev ? lagdev.recommendation : ''}
WEAKEST POINT (its own words): ${lagdev ? lagdev.weakest_point : ''}
KEY NUMBERS: ${lagdev ? (lagdev.key_numbers || []).join(' | ') : ''}
ISSUES: ${lagdev ? (lagdev.issues || []).join(' | ') : ''}

Do, with your own code written from the written definitions (read theirs only to learn conventions):
 1. Recompute the per-orbit radii rho_50 of the Lagrange development orbits from the stored neighbour files, the combined radius they propose, and their headline scores on the Lagrange halves, on the pilot orbits and on the five catalogue development sets. List every disagreement.
 2. Attack the mechanism. Default to refuted if you cannot confirm. In particular: is the "excursion term" just a proxy for something simpler (mass ratio, eccentricity, the slow angle, kappa_exact), judged by rank correlation after removing each? Would a one-number rule with no mechanism (one radius for every Lagrange orbit; a fitted power of L) do as well on the held-out half? Is the tuned constant stable under resampling and between halves? Does the term bind on any catalogue orbit, and if it never does, say plainly that the catalogue data cannot test it. Does it contradict the campaign's earlier finding that the excursion-based estimate a L^b does not transfer? Does the measured radius depend on the horizon in a way that would undo the result?
 3. Check the label on this family: with linearised excursions of several hundred per unit displacement, does the "near" condition of label v2 (stored excursion at most 3 times the linearised excursion) still do its job, does it ever decide the radius, and is the stored excursion affected by the polyline resolution floor noted in experiment 100?
 4. State which candidate (rho_geo, rho_S2, rho_cov x 0.637, each with or without the proposed term) you would register as primary on the six development sets and why, and what you would register as the comparators. Give the exact formula, tie rules and undefined cases of the combined radius as you would freeze it, implemented as a function with tests in your folder, and the per-set scores.
Write ROOT/results/115_lagrange_verify/verdict.md. Do not touch any reserved test orbit.`, { label: 'verify:lagrange', phase: 'Verify', schema: OUT })

return { lagdev, ufam, verify }
