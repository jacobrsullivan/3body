export const meta = {
  name: 'rf-influence-round4-pipeline',
  description: 'Round 4: build the test pipeline (stages, analysis with every registered bar and sentence), rehearse it on development stand-in sets, run the registered simulations, then an adversarial review and repair',
  phases: [
    { title: 'Interface', detail: 'file formats, config, stage plan' },
    { title: 'Build', detail: 'run stages and analysis in parallel' },
    { title: 'Rehearse', detail: 'end-to-end rehearsal on development stand-ins; simulations S1 to S8' },
    { title: 'Review', detail: 'adversarial review against the lock; repair' },
  ],
}

const ROOT = '/Users/bob/Developer/3body/wp1-wp4-demo-v1/investigations/rf-influence-v1'
const SCR = '/private/tmp/claude-501/s/728465154207/scratchpad/r4pipeline'

const COMMON = (label, procs) => `
You are one agent of a research campaign on the planar three-body problem. Your label: ${label}.
Campaign folder ROOT = ${ROOT}. Run NO git command of any kind. Python: ROOT/.env/bin/python -B with PYTHONDONTWRITEBYTECODE=1. Scratch folder: ${SCR}/${label}/ (create it). Use at most ${procs} processes at a time; other agents and, later today, pilot runs share the 14 cores.

READ FIRST: ROOT/LOGBOOK.md entries 24 to 27 (and any later entry); ROOT/PREPILOT_LOCK_ROUND4.md (the registered design in one file; it is being rebuilt today with the decisions of entry 27, so where the file on disk and entry 27 differ, ENTRY 27 GOVERNS: the T3 band rule has two nulls; the second form of T2 does not exist; H1 is read with bounds; read the file again before you finish and reconcile); ROOT/notes/19_round4_design.md; ROOT/PROTOCOL_ROUND3.md (sections 5 to 8 are the model for stages, seals, tables and the analysis); the round-3 pipeline experiments/110_round3_test/ (read-only model: r3_run.py, r3_workers.py, r3_lib.py, r3_predict.py, r3_tables.py, r3_analyse.py, its README and config) and the record it produced under results/110_round3_test/test_run/ (formats).

HARD RULES (a breach makes the round worthless; when unsure, do less and report):
1. BLIND RULE. Before the round-4 freeze no neighbour may be integrated and no candidate or predicted radius computed, printed or stored for any orbit of a test family (lists N1, N2, N3, K, U4 under results/131_round4_families/, test AND pilot lists, ids beginning with r4n1, r4n2, r4n3, r4k, r4u4, and the 259 scout probe orbits). You build and test the pipeline on DEVELOPMENT orbits only (rounds 1 to 3; the round-3 test record is development data now, read-only) and on made-up tables. Never read anything under results/133_round4_pilot/pilot/ (pilot outcomes; pilots may run while you work). The pipeline you build must itself refuse to touch a round-4 list unless the SHA-256 of ROOT/ROUND4_FREEZE_MANIFEST.txt stands in ROOT/LOGBOOK.md (that file does not exist yet), with an explicit rehearsal mode that accepts development stand-in sets only and writes only under a rehearsal folder.
2. FROZEN FILES. Never edit a file named in ROOT/ROUND3_FREEZE_MANIFEST.txt or ROOT/experiments/080_lockbox/FREEZE_MANIFEST.txt, nor anything under results/110_round3_test/, nor PROTOCOL.md, PROTOCOL_ROUND3.md, REPORT*.md. Never run experiments/110_round3_test/r3_run.py or r3_analyse.py or the round-3 pytest files inside ROOT (they rewrite logs). Import frozen library code read-only; copy and adapt pipeline code into the new folder instead of editing it.
3. SEALED DATA. Never open data/*/sealed/, never set RFI_UNSEAL_LOCKBOX, never run data/liliao_large/loader.py by itself.
4. Do not edit LOGBOOK.md, the lock, the design, experiments/131 to 136 or their results. Edit only what your task says you own.
5. WORDING in every fixed sentence and document: plain declarative English; "regular over 2,000 periods", never "forever" for a measured quantity; "linearly stable" / "linearly unstable", never bare "stable"; no "proves", "validated", "confirmed", "works"; no novelty words; no "mostly", "largely", "partly"; "met its registered bars". The fixed sentences are those of the lock, letter for letter.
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

phase('Interface')
const iface = await agent(COMMON('interface', 2) + `
YOUR TASK: write the interface of the round-4 test pipeline so that two agents can build its halves in parallel without meeting. You own NEW folder experiments/137_round4_test/ (only the files named here) and nothing else.
Write experiments/137_round4_test/INTERFACE.md and experiments/137_round4_test/config_round4.json (plus config_rehearsal.json for development stand-in sets):
1. Stage plan, modelled on round 3 (PROTOCOL_ROUND3.md section 8 and r3_run.py): stage 1 per set (walk of the stored list under the quotas and search limits of the lock, served by experiments/131_round4_families/r4f_lists.py; frozen preparation; scope flags; strata; the predictions under seal: library form R and form V with seed 1, the same with seed 2, the independent second code experiments/136_round4_second_code/code/r4second.py with the text's directions seed 1, called as a separate process; selection.json, predictions.csv, the seal); then, after the coordinator has logged the seals, neighbours (frozen worker, 32 per rung, 2,000 periods), re-check at integrator tolerance 1e-15, the horizon stage (lock section 7: rung plan, 8,000 and 32,000 periods; N1 to 8,000), tables, analysis per set, conclusion. Order of sets and what each stage may read. Where the cuts of the cost rule enter as config switches.
2. What the seal of a set covers (entry 26, decision 9): every input of the prediction (the whole preparation row with twist.omega, sigma, tau, action_unit, K, m), every predicted value of the five evaluations' sources (library seed 1, library seed 2, second code), the selection, the ladder, the checksums of r4_rule.py, r4second.py and RULE_TEXT_ROUND4.md. Exact recipe for the checksum.
3. File formats, column by column, for every file the run stages write and the analysis reads: predictions.csv, selection.json, prep.jsonl, neighbours.jsonl, recheck_tol.jsonl, neighbours_long.jsonl, orbit_table.csv, share_curves.csv, horizon tables, stage logs; keep round-3 names and columns wherever the meaning is the same, add columns for form V, seed 2, second code, flags, strata, the hierarchy flag of N2, the resonance of N3, the family labels that the T3 opponents use. Give a tiny example row for each.
4. The analysis outputs: per-set JSON (every statistic of every bar over the five evaluations, with counts), per-set Markdown with the fixed sentences, the conclusion JSON and Markdown (patterns per form, combination sentence, named rule, horizon statistics).
5. Ladders: K uses the 17 rungs of set L, U4 the 23 rungs of set U from 1e-4 (take both from the round-3 config), N1 to N3 come from the pilot ladder script's output file (experiments/133_round4_pilot/p4_ladder.py; read its README for the output format; the values do not exist yet, so the config holds a path and the rehearsal config holds development ladders).
6. Module layout and who writes what: run stages in r4_run.py, r4_workers.py, r4_lib.py, r4_tables.py (agent "stages"); analysis in r4_stats.py (pure functions for every statistic), r4_analyse.py, r4_sentences.py, r4_conclude.py (agent "analysis"); tests test_r4_stages.py and test_r4_analysis.py; output root results/137_round4_test/test_run/<set>/ and rehearsal root results/137_round4_test/rehearsal_dev/<stand-in>/.
7. Development stand-in sets for the rehearsal: name which stored development records can play N1, N2, N3 (three families with different label sets, one with a resonance-like discrete label if any exists, one with a narrow spread of radii), K and U4, how many orbits each, and that the rehearsal may reuse stored round-3 neighbour records where the frozen worker would reproduce them, or run a small number of fresh development neighbours.
Keep it exact and short enough to be read in ten minutes. Return the main choices and anything in the lock that was not enough to fix a format.`, { label: 'interface', phase: 'Interface', schema: RESULT })

phase('Build')
const [stages, analysis] = await parallel([
  () => agent(COMMON('stages', 5) + `
YOUR TASK: build the run stages of the round-4 test pipeline as experiments/137_round4_test/INTERFACE.md assigns them to agent "stages" (r4_run.py, r4_workers.py, r4_lib.py, r4_tables.py, test_r4_stages.py, a driver script like the round-3 step2to4 driver, README section on running). You own those files and results/137_round4_test/rehearsal_dev/ (stage outputs only). Do not touch the analysis files of the other agent. The interface agent reports: ${JSON.stringify(iface)}
Requirements beyond the interface:
- Stage 1 is a copy-and-adapt of the round-3 stage 1 with: the walk under quotas and search limits of the lock (deciding quota, linearly unstable quota with its search limit, N2 hierarchical members taken when met and never waited for); predictions from experiments/132_round4_rule/r4_rule.py predict (both forms, seed 1 and seed 2; K handed in as None when the three calculations of K disagree, as the rule text says) and from the second code as a separate process; abstentions and raised errors recorded as the lock's section on failed predictions says; the seal recipe of the interface; stage logs with one start and one end line per stage; a clean resume that never recomputes a sealed prediction; refusal to run stage 2 unless the seal file of the set exists and its checksum stands in LOGBOOK.md.
- Neighbour stages call the FROZEN worker unchanged (as the pilot code experiments/133_round4_pilot/p4_worker.py does for label A; read how it calls it). Seeds by the frozen rule (base seed 20261224, orbit id, rung number, neighbour index). The horizon stage follows lock section 7 exactly (which orbits, the rung plan around the 2,000-period radius, horizons, what is stored at each horizon; with entry 27 decision 4, an orbit whose radius leaves its planned rungs is kept with its bound).
- Tables: orbit_table.csv and share_curves.csv per set in the interface's format, radii by the frozen radius function, censored radii coded as round 3 codes them.
- Guards of hard rule 1 in code, with tests that show the refusals.
- Tests on development orbits and made-up inputs; a rehearsal of every stage on the development stand-in sets the interface names (small: a few orbits per stand-in, short ladders are acceptable for fresh runs; reuse of stored round-3 neighbour records where the interface allows it), written under results/137_round4_test/rehearsal_dev/ with "rehearsal" in every stage log.
- Measure and report CPU seconds per orbit of stage 1 by part (preparation, library predictions, second code).
Return what is built, the exact commands for each stage, what the rehearsal showed, and every place where lock or interface was not enough and the reading you took.`, { label: 'stages', phase: 'Build', schema: RESULT }),
  () => agent(COMMON('analysis', 4) + `
YOUR TASK: build the analysis of the round-4 test pipeline as experiments/137_round4_test/INTERFACE.md assigns it to agent "analysis" (r4_stats.py, r4_analyse.py, r4_sentences.py, r4_conclude.py, test_r4_analysis.py, README section on the analysis). You own those files and results/137_round4_test/rehearsal_tables/ (made-up tables and their outputs). Do not touch the run-stage files of the other agent. The interface agent reports: ${JSON.stringify(iface)}
Implement from the lock (sections 5, 6, 7 and 11 as rebuilt; entry 27 governs where they differ), every definition letter for letter:
- x, near pairs, censored radii as bounds, the spread s; T1 with its three outcomes per evaluation; T2 (first form only; a set with s below 0.5 decades reads "order could not be tested"); T3 with opponents Q and N fitted without the scored orbit, their label sets per family, the standardisation rule, rank-deficient and too-few-orbit cases, the band as a config value per set that simulation S3 fixes (default 0.03; words withdrawn when the config says so); W with its "not testable" cases (N2: hierarchical members are in no verdict); C on U4; the K check; the stratum "the cap is the smaller radius"; readings with no verdict (U4's T1 and T2, N2's hierarchical members, the division of N2 by turning number, the bins of W by multiplier).
- The five evaluations (library seed 1; second code; library times 1 - T_own; times 1 + T_own; library seed 2), the rule "decided within tolerance" per bar, PL-10 for T1, the precedence of the 5 % rule, flags for single orbits beyond T_text, "uninformative" by every registered condition.
- Verdict words, classes, the pattern table per form over N1 and N2, the status of N3 ("extrapolation within the construction of set U", in no pattern), the four combination sentences, the mark for transfer (MD-1, with "on one family only"), the named rule, the sentence on two forms (PL-32), every slot form as the lock fixes it.
- Horizon part: H1 with bounds (entry 27, decision 4), H2 with its three words and its condition of 30 net losses, H3, H4, the conditions per family, the sentence when no family enters; no sentence that extrapolates.
- Two-stage intervals as PROTOCOL_ROUND3.md section 7 defines them, with the seeds and cell coordinates written into config.
Pure functions in r4_stats.py, each with a docstring that quotes the lock sentence it implements. Tests: for EVERY row of the word table and the pattern table and each combination sentence, a made-up table that produces it (enumerate; assert that every combination of outcomes over the five evaluations and over the bars gives exactly one word and one sentence); edge cases (zero near pairs, every radius censored, s exactly 0.5, an even count for a median, ties, a failed opponent fit, a set not run, a set cut to 48); a check against round 3: on the round-3 record of sets L and U the functions shared with round 3 (x, near pairs, half width, the round-3 bars) reproduce the frozen analysis values under results/110_round3_test/test_run/<set>/analysis/ to the last digit. Report every sentence of the lock that could not be implemented without a choice, with the choice (take the reading under which a claim is harder to reach).`, { label: 'analysis', phase: 'Build', schema: RESULT }),
])

phase('Rehearse')
const [rehearsal, sims] = await parallel([
  () => agent(COMMON('rehearsal', 5) + `
YOUR TASK: join the two halves of the round-4 pipeline and rehearse it end to end on development stand-in sets. You own experiments/137_round4_test/ as a whole now (repair what does not fit, keep both halves' tests passing) and results/137_round4_test/rehearsal_dev/.
The interface agent reports: ${JSON.stringify(iface)}
The stages agent reports: ${JSON.stringify(stages)}
The analysis agent reports: ${JSON.stringify(analysis)}
Do:
1. Read PREPILOT_LOCK_ROUND4.md again as it stands now (it was rebuilt today) and reconcile the code with it; list every difference you found and what you changed.
2. Full rehearsal with the rehearsal config: stage 1 with seals for five development stand-in sets (playing N1, N2, N3, K, U4; at least 16 in-scope orbits each where the records allow, linearly unstable orbits included), the logbook guard exercised with a scratch copy of the logbook (the real LOGBOOK.md is not edited), neighbours (stored round-3 records reused where the frozen worker would reproduce them; a fresh sample of at least 200 development neighbour runs to show that fresh runs equal stored ones bit for bit), re-check, a small horizon stage on at least 4 development orbits to 8,000 periods, tables, analysis for every set over the five evaluations (second code really called), the conclusion with patterns, combination sentence, named rule and horizon sentences. Every output says "rehearsal on development orbits"; no verdict of the rehearsal means anything for round 4.
3. A second rehearsal on made-up outcomes that reaches the branches the first did not: a set not run (gate failed), a set cut to 48, a set uninformative, a narrow set ("order could not be tested"), a form that abstains on more than 5 % of a set, a bar not decided within tolerance, the one-set mark.
4. Run both test files and report counts. Time each stage and give the projected CPU hours of the real test by the cost formula of the lock, with the measured stage-1 cost per orbit.
5. Write experiments/137_round4_test/README.md completely (what each file does, the exact commands in order for the real test, the guards, what was rehearsed and on which orbits, what was not) and SHA256.txt of the folder.
Return the commands, what the rehearsals showed, every repair, and what is still not exercised.`, { label: 'rehearsal', phase: 'Rehearse', schema: RESULT }),
  () => agent(COMMON('simulations', 4) + `
YOUR TASK: run the simulations S1 to S8 that the lock (section 11, as rebuilt; entry 27 governs) requires before the freeze, with the pipeline's own statistics module experiments/137_round4_test/r4_stats.py (import it; do not copy formulas; if a function you need is missing or wrong, report it and write the smallest stand-in beside your simulation, clearly marked). You own experiments/134_round4_sims/ (add files; do not change s9_w_development.py or stat_review_cases.py, the lock covers them) and results/134_round4_sims/S1 ... S8/.
The analysis agent reports: ${JSON.stringify(analysis)}
They use development data (rounds 1 to 3; the round-3 test record is development data, read-only) and made-up tables only, never a pilot outcome (never read results/133_round4_pilot/pilot/) and never a test-family orbit.
- S3 FIRST, exactly as the lock fixes it (PL-40 with the second null of entry 27, decision 1): stand-in families round-3 sets L and U, 64 in-scope orbits each, opponents rule Q (10 coefficients) and rule N, the draws of the worked case (function t3_block of stat_review_cases.py), 20,000 samples per null, per family and per quota that can be run (64 and 48), the generator streams the lock states. Output: for each quota the band (smallest of 0.03, 0.04, 0.05, 0.06, 0.08 at which every null reads "level" in at least 16,000 of 20,000 on both families) or "words withdrawn", with the full table of shares. This is the one registered number a simulation fixes: make it reproducible by one command and state its checksum.
- S1 and S2 (T2, first form): chance of met / not met / not decided on stand-in families at 64 and 48 orbits for both forms, for shuffled radii and for a monotone function of one label and a label rule fitted on another sample; the clause for an observed difference between 0.00 and +0.06.
- S4 (T1 with censored radii on made-up tables with 10, 30, 50 % censored: the three outcomes).
- S5 (the K check on 32 Lagrange orbits and bar C on 32 prograde orbits in two-stage draws: the chance that a control is missed by sampling alone; apply the sentence rule of the lock).
- S6 (the share of simulated sets with a bar not decided under the five evaluations, using the stored second-code and seed-2 tables of the development orbits under results/136_round4_second_code/ and results/132_round4_rule/, and T_own = 1.11 %).
- S7 (counted in-scope candidates of every list against 1.5 times its quota, from results/131_round4_families/counts.json; labels and counts only).
- S8 (H1 with bounds and H2 for lists of 24 and 16 orbits, using the stored development horizon run of results/130_round4_design/horizon/ and the 1,000-to-2,000-period record: the chance of each H2 word; that H1 is a guard).
For each: a script, a REPORT.md with what it shows and what it does not, the exact sentence or number the lock says it may change and by which rule, and the SHA-256 of its output. A summary results/134_round4_sims/SUMMARY.md with one row per simulation: registered consequence, value.
Return the S3 band per quota with its table, each registered consequence, and every place where the lock's simulation rule needed a reading.`, { label: 'simulations', phase: 'Rehearse', schema: RESULT }),
])

phase('Review')
const FINDINGS = {
  type: 'object',
  properties: {
    summary: { type: 'string' },
    findings: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          severity: { type: 'string', enum: ['blocker', 'major', 'minor'] },
          where: { type: 'string' },
          what: { type: 'string' },
          evidence: { type: 'string' },
          proposed_fix: { type: 'string' },
        },
        required: ['severity', 'where', 'what', 'evidence', 'proposed_fix'],
      },
    },
    not_checked: { type: 'array', items: { type: 'string' } },
  },
  required: ['summary', 'findings', 'not_checked'],
}
const LENSES = [
  { key: 'statistics', text: 'THE STATISTICS: take every bar, word, pattern and horizon statistic of PREPILOT_LOCK_ROUND4.md (as it stands now) and LOGBOOK entry 27, and check r4_stats.py, r4_analyse.py, r4_sentences.py and r4_conclude.py against it sentence by sentence. Write your OWN independent implementation of T1, T2, T3 (both opponents), W, C, the K check, the five-evaluation rule and H1 with bounds in your scratch folder, from the lock text alone, before you read the pipeline code; run both on the rehearsal tables and on at least ten made-up tables built to sit on edges (a difference exactly at a bar value, s exactly 0.5, ties, censored radii on both sides, a bound orbit in H1) and report every number or word that differs. Check that the fixed sentences are the lock\'s letter for letter.' },
  { key: 'stages', text: 'THE RUN STAGES AND SEALS: check r4_run.py, r4_workers.py, r4_lib.py and r4_tables.py against the lock and the interface: the walk (recount each set\'s walk yourself from the stored label files of results/131_round4_families/ with your own script, labels only, and compare with what stage 1 would select in a dry mode that computes no prediction; if no such mode exists, read the code path and say so), quotas and search limits, the N2 hierarchy handling, the seal recipe (does it cover every input of the prediction and every predicted value of all three sources; can a prediction be recomputed after neighbours exist without the seal breaking), the guards (try to make the pipeline touch a round-4 list without the freeze manifest in the logbook; try to start neighbours without a logged seal; it must refuse), that the neighbour call is the frozen worker unchanged with the frozen seeds (compare fresh rehearsal records with stored round-3 records), resume behaviour (interrupt a rehearsal stage and resume; the outputs must be byte-equal to an uninterrupted run), the horizon rung plan, the table radii against the frozen radius function. Report every way the real run could differ from what the lock registers.' },
  { key: 'blindness-and-sims', text: 'BLINDNESS, SIMULATIONS AND DOCUMENTS: (a) search ROOT/experiments/137_round4_test, ROOT/results/137_round4_test, ROOT/experiments/134_round4_sims, ROOT/results/134_round4_sims and the scratch folders of this run for any neighbour record, share, measured or predicted radius of a test-family orbit, and for any read of results/133_round4_pilot/pilot/; (b) reproduce simulation S3 with its one command and compare the band and its checksum; read S1, S2, S5, S6, S8 for whether each applies the rule the lock states and whether its stated consequence follows from its own table; recompute one figure of each with your own short script; (c) read experiments/137_round4_test/README.md as someone who must run the real test from it alone: is every command there, in order, with what must be logged between stages; (d) wording of every fixed sentence and document against the wording rule.' },
]
const reviews = await parallel(LENSES.map(l => () => agent(COMMON('review-' + l.key, 4) + `
YOUR TASK: adversarial review of the round-4 test pipeline before the freeze. You built none of it. You edit NOTHING in the campaign folder (scratch only). Your lens: ${l.text}
The rehearsal agent reports: ${JSON.stringify(rehearsal)}
The simulations agent reports: ${JSON.stringify(sims)}
Severity: "blocker" = the real test would compute a wrong verdict, word or statistic, break a seal or the blind rule, or cannot run; "major" = a registered rule implemented otherwise than the lock says in a case the test can meet, or a document that would mislead the operator; "minor" = the rest. For each finding: the exact place, what is wrong, the evidence (numbers, a command and its output), the exact fix. List what you did not check.`, { label: 'review-' + l.key, phase: 'Review', schema: FINDINGS })))

const all = reviews.filter(Boolean).flatMap((r, i) => r.findings.map(f => ({ lens: LENSES[i].key, ...f })))
log('review findings: ' + all.length + ' (' + all.filter(f => f.severity === 'blocker').length + ' blocker, ' + all.filter(f => f.severity === 'major').length + ' major)')

let repair = null
if (all.length) {
  repair = await agent(COMMON('pipeline-repair', 5) + `
YOUR TASK: repair the round-4 test pipeline after three adversarial reviews. You own experiments/137_round4_test/, results/137_round4_test/rehearsal_dev/ and rehearsal_tables/, and experiments/134_round4_sims/ with results/134_round4_sims/S1 to S8 (not the S9 and stat-review files the lock covers).
The rehearsal agent reports: ${JSON.stringify(rehearsal)}
The findings (all lenses): ${JSON.stringify(all)}
For each finding: verify it yourself first (a finding can be wrong); then repair it as proposed, or otherwise with your reason, or decline it with the evidence. Where the lock is the thing at fault (silent, contradictory), do NOT edit the lock: implement the reading under which a claim is harder to reach and list the point for the coordinator. Add a test for every repaired blocker and major finding. Then run both test files, the full rehearsal again from stage 1, the made-up-outcome rehearsal, and simulation S3 again if anything it uses changed; update README.md and SHA256.txt. Return per finding what you did, the test counts, what changed in any registered consequence of a simulation, and every point for the coordinator in open_points beginning "FOR THE COORDINATOR:".`, { label: 'pipeline-repair', phase: 'Review', schema: RESULT })
}
return { iface, stages, analysis, rehearsal, sims, reviews, repair }
