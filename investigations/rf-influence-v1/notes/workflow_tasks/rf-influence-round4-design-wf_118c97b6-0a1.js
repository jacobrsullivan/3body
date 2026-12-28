export const meta = {
  name: 'rf-influence-round4-design',
  description: 'Round 4 (last iteration round): three scouts (new families, a basis-free rule, the horizon), two independent designs, two adversarial judges; product: notes/19_round4_design.md',
  phases: [
    { title: 'Scout', detail: 'families not seen; basis-free radius and form of the rule; horizon' },
    { title: 'Design', detail: 'two independent designs of the round-4 test' },
    { title: 'Judge', detail: 'two adversarial judges; merged recommendation' },
  ],
}

const ROOT = '/Users/bob/Developer/3body/wp1-wp4-demo-v1/investigations/rf-influence-v1'

const RULES = `
You work inside the research campaign folder ${ROOT} (ROOT). Date: 27 December 2026.

BACKGROUND. The owner's question: find a quantity, computable from one repeating (periodic) planar three-body orbit, that predicts whether, and how far around it, motion is regular "forever". The campaign can measure only "regular over N periods". State of the work (read these before anything else, in this order): ROOT/REPORT_round3.md section 1, sections 5 and 6 (the result of the round-3 test, its limits, what is open); ROOT/results/110_round3_test/exploratory/README.md (exploratory notes E1 to E5 on the outcomes; they decide nothing); ROOT/LOGBOOK.md entries 22 to 24 (the recomputation, the close of round 3, the opening of round 4 with its aims and rules); ROOT/PROTOCOL_ROUND3.md (the registered design of round 3: sections 2 to 7 for the rule, the scope, the label, the sets, the bars; section 10 for limits; it is the model for a round-4 protocol). Earlier: ROOT/REPORT.md (rounds 1 and 2).
In short: round 3 froze the rule "at least half of a cloud of neighbours at distance rho from a repeating planar three-body orbit is regular over 2,000 periods exactly when the orbit is linearly stable and rho <= P", P = min(rho_geo, 1.41 / E_perp), and tested it on six sets of fresh orbits. On the five sets from families seen in development the rule met its registered bars; the one set from a family not seen (U) was uninformative; so nothing is known about transfer. The recomputation showed that P depends on a basis that rounding decides (more than 5 % on 48 of 512 orbits, up to 41.5 %). Round 4 is the fourth and LAST iteration round. Its aims (LOGBOOK entry 24): (1) a registered test of transfer to families that are not a branch or a slice of any construction measured so far, built so that a set cannot become uninformative as set U did, with bars that say whether the rule adds to what the known parameters of a family already tell; (2) a rule whose number the protocol text fixes (no dependence on a basis decided by rounding; stated accuracy; a second code must meet the recomputation tolerance before the freeze); (3) a registered statistic on how the measured radius changes as the horizon grows.

HARD RULES:
- Run no git command.
- Never edit, move or delete: any file listed in ROOT/ROUND3_FREEZE_MANIFEST.txt or ROOT/experiments/080_lockbox/FREEZE_MANIFEST.txt; anything under ROOT/results/110_round3_test/; ROOT/LOGBOOK.md; ROOT/PROTOCOL_ROUND3.md; ROOT/PROTOCOL.md; ROOT/REPORT*.md. NEVER run ROOT/experiments/110_round3_test/r3_run.py or r3_analyse.py with the campaign folder as target (you may import frozen modules as libraries, and you may copy code into your own folder and change the copy). Do not run pytest in ROOT.
- Sealed data: never set the environment variable RFI_UNSEAL_LOCKBOX; never open anything under ROOT/data/*/sealed/; run no loader file as a program; read ROOT/data/SEALED_FILES.md section 1 before touching anything under ROOT/data/ or ROOT/results/0*; catalogue data only through ROOT/src/rfi_r3/catalog_round3.py. The five still-sealed catalogue subsets (spatial10059, pianotrio, unequal1349, free24582, free_selfdual236) are not available to round 4: opening one is the owner's decision. You may say what an opening could add; you may not plan the round around one.
- All orbits measured in rounds 1 to 3 are development data and may be analysed freely (the round-3 test sets included: ROOT/results/110_round3_test/test_run/<set>/ for A, D, C2, L, H, U; read-only).
- Orbits of a family proposed as a round-4 TEST family: before the round-4 freeze nothing may be computed on them except what a blind generation needs (the periodic orbit itself, its period, its linear stability quantities, its scope flags). No neighbour of such an orbit is integrated and no candidate radius is computed for it by you. Feasibility probes are allowed within this limit, are listed in your report (parameters of every probe orbit), and stay few.
- Python: ROOT/.env/bin/python -B with PYTHONDONTWRITEBYTECODE=1 exported (no __pycache__). CPU: the machine has 14 cores and other agents run beside you; keep to the number of processes your task states.
- Write only into the folders your task names. A file that holds ids of round-3 test orbits may be written only under ROOT/results/110_round3_test/ (which you must not write to) — so write no full round-3 test-orbit id anywhere; refer to orbits by set and row number or parameters.
- Wording: plain full sentences, terms defined at first use, numbers with source files. No claim of novelty or of a literature comparison ("no independent human literature review has been made"). Never "forever", "stable" without "linearly", "proved", "validated" for a measured quantity. Say what you did not check. When you state something from memory of the scientific literature, mark it "from memory, not checked against a source".
`

const SCOUT_SCHEMA = {
  type: 'object',
  properties: {
    report_path: { type: 'string' },
    key_findings: { type: 'array', items: { type: 'string' } },
    recommendation: { type: 'string' },
    costs: { type: 'string', description: 'CPU and wall-time figures a designer needs' },
    risks: { type: 'array', items: { type: 'string' } },
    not_checked: { type: 'array', items: { type: 'string' } },
  },
  required: ['report_path', 'key_findings', 'recommendation', 'costs', 'risks', 'not_checked'],
}

phase('Scout')
const scouts = await parallel([
  () => agent(`${RULES}
YOUR TASK (label: scout-families). Output folder: ROOT/results/130_round4_design/families/ . Code folder: ROOT/experiments/130_round4_design/families/ . At most 4 processes.
Question: which families of periodic planar three-body orbits can round 4 use as TEST families that count as "not seen", and can be generated reliably on this machine within about a day of work?
1. Read how the generated families of round 3 were built and what made them cheap or fragile: ROOT/experiments/111_lagrange_rehearsal/ (elliptic Lagrange solutions), ROOT/experiments/114_unseen_family/ (retrograde hierarchical "hier114", prograde hierarchical "hpro114": README, unseen_family.py, unseen_family_pro.py, u02_grid.py), ROOT/experiments/116_hier_dev/, and the frozen preparation in ROOT/src/rfi/ (how an orbit record is refined, labelled linearly stable or not, and how its stability angles, twist and scope flags are computed). Read protocol sections 4 (scope), 6.5 to 6.7 and 10.13 to 10.15 (what "seen" meant for sets L, H and U and what went wrong with U) and exploratory notes E1 and E5.
2. List every construction of periodic planar three-body orbits you can think of that is NOT a branch or slice of what was measured (measured so far: the catalogue families of sets A, D, C2 and the development families of rounds 1 and 2 listed in REPORT.md; elliptic Lagrange; retrograde and prograde hierarchical with the mass and period-ratio regions of protocol 6.6 and 6.7). Candidates to consider at least: planetary-type resonant periodic orbits (a heavy body with two light bodies near a mean-motion resonance such as 2:1 or 3:2), co-orbital periodic orbits (tadpole or horseshoe type, beyond the Lagrange solutions themselves), figure-eight-type choreographies continued in the masses, families continued from the circular restricted problem to three finite masses, hierarchical orbits in a mass or eccentricity region disjoint from the measured one (say why that would or would not count as not seen), eccentric-inner-binary hierarchical orbits, periodic orbits found by a direct search (shooting from random symmetric initial conditions) with no family structure at all. For each: how a periodic orbit is found numerically (what continuation or shooting, from what start), which parameters label it, what share is expected to be linearly stable AND in scope (protocol section 4: twist available, off low-order resonance lines, enough turns within 2,000 periods), whether the measured radius is likely governed by one known parameter (the weakness of H and U), the largest radius expected against a ladder whose top rung must stay where draws are still small displacements (E5 point 2), and what could make the set uninformative.
3. Feasibility probes (within the blind limit above): for the three or four most promising constructions, write a generator in your code folder and actually find periodic orbits: at least 20 probe orbits per construction spread over its parameter region, each closed to the accuracy the frozen preparation requires, each labelled linearly stable or unstable with the frozen labeller functions, with its scope flags. Record time per orbit, failure rate, share linearly stable, share in scope. Probe orbits are listed with their parameters and are excluded from any later test set. Integrate no neighbour; compute no candidate radius (no rho_geo, E_perp, rho_S2, P).
4. Recommend: which two or three constructions round 4 should use as families not seen, with region, labels, an estimate of how many in-scope orbits a list of N candidates yields, the pilot each needs before the freeze (how many orbits, what it may compute), and how the round-3 trap (a family whose region was set with a grid and pilot orbits of the family in view, protocol 10.14) is kept small. Also say what a lock-box opening would add that generated families cannot.
Write REPORT.md in your output folder (method, every probe table, recommendation, costs, what you did not check). Return the structured summary.`, { label: 'scout-families', phase: 'Scout', schema: SCOUT_SCHEMA }),

  () => agent(`${RULES}
YOUR TASK (label: scout-rule). Output folder: ROOT/results/130_round4_design/rule/ . Code folder: ROOT/experiments/130_round4_design/rule/ . At most 4 processes.
Question: what exactly should the round-4 primary radius be, so that (a) the protocol text fixes its number, and (b) its form is the best supported by ALL development data now in hand, without fitting the outcomes of one family?
1. Understand the round-3 definitions from the protocol text (sections 3.2 to 3.9, Appendix A) and then from the frozen code (ROOT/experiments/110_round3_test/r3_candidates.py, r3_predict.py, r3_caps.py; ROOT/src/rfi/neighbourhood.py; the generator modules of experiments 104, 105, 117, 118). Read LOGBOOK entry 22 point 1, the recompute reports ROOT/results/110_round3_test/recompute/c_predicted_radii/REPORT.md and v_check/REPORT.md, and exploratory notes E2 and E3.
2. A definition the text fixes. Design and implement (in your code folder, as a library a later pipeline can import) a version of rho_geo and E_perp, and hence of P, that does not depend on the choice of basis of the reduced normal space: for example a cloud of directions that is uniform on the unit sphere of that space in the metric the protocol uses, large enough and built from a fixed, text-defined sequence so that any two valid bases give the same number to a stated tolerance; or a closed form / optimisation over directions where the quantity allows it. Also fix in words the arithmetic of the phase times (LOGBOOK entry 22 point 2). Then MEASURE the tolerance: compute the new quantities for a spread of at least 120 development orbits (all six round-3 sets and the earlier development sets) with at least three different bases each (the frozen SVD basis, and two of your own), and report the distribution of the differences. State the tolerance a second code can be held to (target: 1 % or better; say what cloud size and CPU time per orbit that costs). Compare the new numbers with the registered P and with the registered dense reading (columns rho_geo_dense, P_dense, E_perp_dense of the orbit tables).
3. The form of the rule, with all development data in view. Using the measured radii of every development orbit (round-3 sets A, D, C2, L, H, U: ROOT/results/110_round3_test/test_run/<set>/orbit_table.csv; and the earlier development master of experiment 104 and the sets of experiments 113, 116 with their results folders), compare as candidates for the primary: the basis-free P; the same with other fixed constants; rho_S2 (the round 1-2 estimate, column rho_S2); rho_cov x 0.637 with and without the cap; rho_self; and any form you can derive from the orbit record that would have captured what P missed on set U (E1: on U the measured radius rises with the period ratio X while P levels off) WITHOUT using a family parameter such as X as input, because the rule must be computable for an orbit of any family. For each candidate: median x, half width of x, share of near pairs right, per set and pooled, and leave-one-family-out versions where a constant is fitted. Be explicit that every such comparison is hindsight on development data and that the choice will be tested on fresh families. Look for a physical reason for the U trend (for instance: is the label's condition "strays at most 3 times its linear excursion" what limits the radius at small X and something else at large X? does the level shift of the draws matter?), and say whether a single form across families is supported or whether the data favour reporting two candidates side by side with one registered as primary.
4. Recommend one primary (with its exact definition, constants, and which were tuned on what), at most two registered comparators, and the recomputation tolerance. Give CPU time per orbit for the prediction.
Write REPORT.md in your output folder with method, tables, the recommended definition in protocol-ready wording, costs, and what you did not check. Return the structured summary.`, { label: 'scout-rule', phase: 'Scout', schema: SCOUT_SCHEMA }),

  () => agent(`${RULES}
YOUR TASK (label: scout-horizon). Output folder: ROOT/results/130_round4_design/horizon/ . Code folder: ROOT/experiments/130_round4_design/horizon/ . At most 6 processes.
Question: what can round 4 register and measure about how the measured radius rho_50 changes as the horizon grows, so that the final report can say honestly what the measurements show about longer times, and what they cannot show about "forever"?
1. What is already in hand. Collect every measurement of the same orbit at two horizons: the second measurements of round 3 (ROOT/results/110_round3_test/test_run/D/ and U/: neighbours_long.jsonl, the columns of orbit_table.csv on the long rungs, the horizon sections of the frozen reports), the horizon pilots of experiments 111 and 114 (l06_pilot_horizon.py, u06_pilot_horizon.py and their results), and anything in rounds 1 and 2 (REPORT_part_A.md, REPORT_part_B.md; the neighbour records store indicators at half the horizon: field "horizons" holds 1,000 and 2,000 in the round-3 records, so every one of the 273,600 neighbour records of round 3 already gives the label at 1,000 and at 2,000 periods). Compute from the raw records, with label v2 applied at each stored horizon (protocol 5.2; the linear excursion is stored per horizon), the radius at 1,000 and 2,000 periods for all 657 measured orbits of round 3 and at 2,000 and 8,000 for the 44 with a second measurement. Report the distribution of the change of log10 rho_50 per doubling or quadrupling of the horizon, by set, and whether the change shrinks as the horizon grows.
2. A development measurement at a longer horizon. Choose about 16 in-scope development orbits spread over the six round-3 sets (rule for the choice stated before running; they are development data) and measure their radius at 2,000, 8,000 and 32,000 periods on the five or six rungs around their fall, 32 neighbours per rung, same neighbours at every horizon, using the frozen worker functions as a library (ROOT/experiments/110_round3_test/r3_workers.py and ROOT/src/rfi; copy what you need into your code folder rather than running the pipeline). Budget: at most 10 CPU hours in total; check the cost on a few jobs first (a neighbour at 8,000 periods cost about 4 CPU seconds in set U and about 5 in set D; scale for 32,000) and cut the plan to fit. Report rho_50 against the horizon for each orbit, the change per quadrupling, energy errors at the long horizon, and how many neighbours change label between horizons and in which direction (regular to not regular, or the reverse).
3. What can be said in principle (short; mark each statement of theory "from memory, not checked against a source"): what KAM-type and Nekhoroshev-type results say about motion near a linearly stable periodic orbit of a system with this many degrees of freedom after reduction (count them for the planar three-body problem), what a finite-horizon measurement can and cannot show, and which measurable statistic comes closest to the owner's word "forever" (for example: the change of the radius per fourfold horizon and whether those changes shrink geometrically, so that the radius has a finite limit by extrapolation; or the share of neighbours inside 0.5 x rho_50 that change label between 8,000 and 32,000 periods).
4. Recommend a registered horizon statistic for round 4: on which orbits (how many per set), which horizons, which rungs, what statistic, what bar or (if no bar can be justified) what fixed reporting sentence for each outcome, what makes it uninformative, and its CPU cost. Say what wording the result would allow about longer times under the campaign's wording rules.
Write REPORT.md in your output folder (method, tables, recommendation, costs, what you did not check). Return the structured summary.`, { label: 'scout-horizon', phase: 'Scout', schema: SCOUT_SCHEMA }),
])

const scoutNames = ['scout-families', 'scout-rule', 'scout-horizon']
const scoutOut = scouts.map((s, i) => ({ label: scoutNames[i], result: s }))
log('scouts done: ' + scoutOut.map(s => s.label + (s.result ? '' : ' FAILED')).join(', '))

phase('Design')
const DESIGN_SCHEMA = {
  type: 'object',
  properties: {
    design_path: { type: 'string' },
    one_paragraph: { type: 'string' },
    test_sets: { type: 'array', items: { type: 'string' } },
    primary_rule: { type: 'string' },
    bars: { type: 'array', items: { type: 'string' } },
    horizon_part: { type: 'string' },
    patterns_and_meanings: { type: 'array', items: { type: 'string' } },
    cost_estimate: { type: 'string' },
    development_steps_before_freeze: { type: 'array', items: { type: 'string' } },
    weakest_points: { type: 'array', items: { type: 'string' } },
  },
  required: ['design_path', 'one_paragraph', 'test_sets', 'primary_rule', 'bars', 'horizon_part', 'patterns_and_meanings', 'cost_estimate', 'development_steps_before_freeze', 'weakest_points'],
}
const designBrief = (label, stance) => `${RULES}
YOUR TASK (label: ${label}): write a complete DESIGN for the round-4 test, as ROOT/results/130_round4_design/${label}/DESIGN.md (that folder only). You do not run computations beyond small checks on development data (at most 2 processes).
Three scouts have reported. Their summaries:
${JSON.stringify(scoutOut, null, 1)}
Read their full reports (paths above) before designing.

Your stance: ${stance}
Another designer works independently with a different stance; do not read ROOT/results/130_round4_design/design-*/ of the other.

The design must give, in protocol-ready form:
1. The claim under test in one sentence, and what each possible outcome would mean for the owner's question (as section 11 of PROTOCOL_ROUND3.md does: patterns with fixed sentences; an uninformative set never counted with met or not met).
2. The rule: the primary radius with its exact definition and constants (which tuned on what), the scope condition, the label and horizon, comparators (few).
3. The test sets: for each, the family, why it counts as seen or not seen (be strict: say what a sceptic would object), region, how candidates are listed and drawn (seeded), quotas, the ladder and why the set cannot become uninformative as set U did, pilots before the freeze and what they may compute, strata.
4. The bars: for each set, each bar with its statistic, value and the reason for the value (from development data or simulation; say which simulation is needed before the freeze), including at least one bar that says whether the rule adds to what the family's known parameters already tell (E5 point 4), the rule that a bar counts as decided only if it keeps its side over the recomputation tolerance, and conditions that make a set uninformative (acting on single orbits where possible).
5. The horizon part: orbits, horizons, statistic, bar or fixed sentences.
6. Order of operations and protections (freeze manifest, seals, adversarial review before the freeze, independent recomputation with a second code for the predictions, what is a deviation), taking over what worked in round 3 (protocol section 8) and repairing what did not (LOGBOOK entry 22: tolerance for own-basis recomputation; phase-time arithmetic; wording differences).
7. Budget: number of orbits, neighbour runs, CPU hours and wall time on the 14-core machine (round 3: 273,600 runs at 2,000 periods, 11,072 at 8,000 and 34,200 re-check runs took 12 h 44 min with 10 worker processes), and the development work needed before the freeze, as a list of steps with their own cost. The whole round, development and test, should fit in about two days of machine time.
8. The weakest points of your own design, stated plainly.
Return the structured summary.`

const designs = await parallel([
  () => agent(designBrief('design-transfer-first', 'TRANSFER FIRST. The one thing round 3 could not say is whether the rule carries to a family that played no part in building it. Spend the round on the cleanest and strongest test of that: as many independent not-seen families as can be done well, the rule changed as little as the basis repair requires (so that the round-3 result on seen families still speaks for it), few bars, and a design a sceptic cannot dismiss. Treat every change of the form of the rule as a cost that needs a strong reason.'), { label: 'design-transfer-first', phase: 'Design', schema: DESIGN_SCHEMA }),
  () => agent(designBrief('design-best-rule', 'BEST RULE. This is the last round, so the rule tested should be the best the development data support, not the one that happened to be frozen in round 3: if the 512 measured orbits of round 3 and the earlier sets show that another form is better across families (or that P misses a trend, as on set U), change it now, and test the changed rule on fresh orbits of BOTH seen and not-seen families so that the result stands on its own. Weigh what is lost when the round-3 verdicts no longer speak for the rule under test.'), { label: 'design-best-rule', phase: 'Design', schema: DESIGN_SCHEMA }),
])

phase('Judge')
const JUDGE_SCHEMA = {
  type: 'object',
  properties: {
    report_path: { type: 'string' },
    fatal_flaws: { type: 'array', items: { type: 'object', properties: { design: { type: 'string' }, flaw: { type: 'string' }, repair: { type: 'string' } }, required: ['design', 'flaw', 'repair'] } },
    scores: { type: 'string', description: 'each design scored 0-10 on: answers the owner question; cannot be dismissed by a sceptic; cannot end uninformative; feasible in two days; honest about limits' },
    recommended_design: { type: 'string', description: 'which design, or a merge: say exactly which elements from which' },
    must_change_before_freeze: { type: 'array', items: { type: 'string' } },
    open_decisions_for_coordinator: { type: 'array', items: { type: 'string' } },
  },
  required: ['report_path', 'fatal_flaws', 'scores', 'recommended_design', 'must_change_before_freeze', 'open_decisions_for_coordinator'],
}
const judgeBrief = (label, lens) => `${RULES}
YOUR TASK (label: ${label}): judge two designs for the round-4 test adversarially. Write ROOT/results/130_round4_design/${label}/JUDGEMENT.md (that folder only). No computation beyond small checks on development data (at most 2 processes).
The designs: ROOT/results/130_round4_design/design-transfer-first/DESIGN.md and ROOT/results/130_round4_design/design-best-rule/DESIGN.md. Their authors' summaries: ${JSON.stringify(designs, null, 1)}
The scouts' reports they rest on: ROOT/results/130_round4_design/families/REPORT.md, rule/REPORT.md, horizon/REPORT.md. Summaries: ${JSON.stringify(scoutOut.map(s => ({ label: s.label, recommendation: s.result && s.result.recommendation, risks: s.result && s.result.risks, not_checked: s.result && s.result.not_checked })), null, 1)}
Your lens: ${lens}
For each design: try to break it. Where does a scout's claim carry more weight than its evidence (check the evidence in the scout's files)? Which outcome patterns would leave the owner with nothing (uninformative, mixed)? What would a hostile reviewer say about "not seen"? Is any bar set where it is met or missed by chance (ask for the simulation that would show it)? Is the budget real? What does the design silently drop from the aims of LOGBOOK entry 24? Then recommend: one design or a merge, stated element by element, the changes that must be made before a protocol is written, and the decisions that only the coordinator can take. Return the structured summary.`
const judges = await parallel([
  () => agent(judgeBrief('judge-sceptic', 'THE SCEPTICAL REFEREE: a specialist in celestial mechanics and in pre-registered testing who assumes the campaign will fool itself: leakage between development and test, families that are not really new, bars that cannot fail or cannot be met, statistics that depend on a tolerance, a horizon statistic that sounds like "forever" and is not.'), { label: 'judge-sceptic', phase: 'Judge', schema: JUDGE_SCHEMA }),
  () => agent(judgeBrief('judge-owner', 'THE OWNER\'S ADVOCATE: what does the owner get at the end in each outcome, in plain words? Which design gives an answer to "can a quantity from the orbit predict which repeating three-body orbits have regular motion around them, how far, and for how long" that is worth the last round? Penalise a design that is rigorous and says nothing, and one that says much and could be wrong. Also check feasibility hard: the last round must finish.'), { label: 'judge-owner', phase: 'Judge', schema: JUDGE_SCHEMA }),
])

return { scouts: scoutOut, designs, judges }
