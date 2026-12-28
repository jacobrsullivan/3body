export const meta = {
  name: 'rf-influence-round4-freeze-prep-1',
  description: 'Round 4, before the freeze, part 1: a brief of every open decision, an independent check of the pipeline repair, the audit of everything seen of each test family, and the list of differences between the registered lock and the pipeline as built',
  phases: [
    { title: 'Prepare', detail: 'four independent read-only agents' },
  ],
}

const ROOT = '/Users/bob/Developer/3body/wp1-wp4-demo-v1/investigations/rf-influence-v1'
const SCR = '/private/tmp/claude-501/s/728465154207/scratchpad/r4freeze1'
const WF = '/Users/bob/.claude/projects/-Users-bob/ddc1ea98-ffb6-4d8d-a226-aed7d0a27d50/subagents/workflows'

const COMMON = (label) => `
You are one agent of a research campaign on the planar three-body problem (campaign folder ROOT = ${ROOT}). Your label: ${label}. The coordinator is another AI (Claude); it makes the decisions; you prepare, check and report.
Run NO git command. Python: ROOT/.env/bin/python -B with PYTHONDONTWRITEBYTECODE=1 exported and RFI_UNSEAL_LOCKBOX unset. Scratch folder: ${SCR}/${label}/ (create it; put every script and output of yours there). At most 3 processes; other work shares the machine.
STATE (27 December 2026, about 21:55 GMT). Round 4 is the last round. LOGBOOK.md entries 24 to 32 are the record; read entries 29 to 32 first (today: the pre-pilot lock PREPILOT_LOCK_ROUND4.md is REGISTERED, SHA-256 begins dfea75e3eefc; the horseshoe gate is NOT met, so set N1 is not run; the pilots of N2 and N3 have ended; test ladders of 11 and 14 rungs; cost projection 80.1 CPU hours). The test pipeline is experiments/137_round4_test/ (read its README.md and INTERFACE.md); it was built, rehearsed on development orbits, reviewed by three adversarial reviewers and repaired by workflow wf_9f7a8d47-a8a; the full return values of those agents (findings, repairs, open points) are in ${WF}/wf_9f7a8d47-a8a/journal.jsonl (one JSON object per line; rows with "type": "started" give "label" for a "key", rows with "result" hold the return value; labels: interface, stages, analysis, rehearsal, simulations, review-statistics, review-stages, review-blindness-and-sims, pipeline-repair). Simulations S1 to S8: experiments/134_round4_sims/ and results/134_round4_sims/ (SUMMARY.md first). The freeze has NOT been made: no ROUND4_FREEZE_MANIFEST.txt, no PROTOCOL_ROUND4.md, no results/137_round4_test/test_run/.
HARD RULES:
1. BLIND RULE. Before the round-4 freeze no neighbour may be integrated and no candidate or predicted radius may be computed, printed or stored for any orbit of a round-4 test family (ids beginning r4n1, r4n2, r4n3, r4k, r4u4; the 259 scout probe orbits). Never start anything under experiments/133_round4_pilot (no pilot entry point may ever be started again), never start a stage of experiments/137_round4_test/r4_run.py or r4_drive.sh under phase "test", never call r4_rule.predict or the second code on a round-4 orbit. Development orbits (rounds 1 to 3) and made-up tables are free.
2. Read-only in the campaign folder except the one file your task names as yours. Never edit LOGBOOK.md, PREPILOT_LOCK_ROUND4.*, any file the lock's checksum list covers (experiments 131, 132, 133 and their results, notes/19_round4_design.md, among others), any file on ROUND3_FREEZE_MANIFEST.txt or experiments/080_lockbox/FREEZE_MANIFEST.txt, anything under results/110_round3_test/, PROTOCOL.md, PROTOCOL_ROUND3.md. Never run experiments/110_round3_test/r3_run.py or r3_analyse.py or round-3 pytest inside ROOT. Never open data/*/sealed/ and never read stability data of the sealed lock-box subsets.
3. An unregistered checksum of a lock, manifest, seal or anchor is written with 12 digits only, wherever you write it.
4. WORDING in everything you write for others: plain declarative English, full sentences; "regular over 2,000 periods", never "forever" for a measured quantity; "linearly stable" / "linearly unstable", never bare "stable"; no "proves", "validated", "confirmed", "works"; no novelty or discovery words. Nothing is said about the horseshoe family beyond the registered sentence.
5. Report faithfully: what you did, what you did not check, anything of a test family that passed through your tool output.
`

const BRIEF = {
  type: 'object',
  properties: {
    summary: { type: 'string' },
    points: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          id: { type: 'string' },
          question: { type: 'string' },
          lock_words: { type: 'string', description: 'the exact words of the registered lock (section, row) and of logbook decisions that bear on it' },
          options: { type: 'array', items: { type: 'string' } },
          harder_for_a_claim: { type: 'string', description: 'which option makes a favourable statement harder to reach, and why' },
          recommendation: { type: 'string' },
          needs_code_change: { type: 'string', description: 'none, or the file and what would change, and whether the rehearsal must be repeated' },
        },
        required: ['id', 'question', 'lock_words', 'options', 'harder_for_a_claim', 'recommendation', 'needs_code_change'],
      },
    },
    not_checked: { type: 'array', items: { type: 'string' } },
  },
  required: ['summary', 'points', 'not_checked'],
}

const FIND = {
  type: 'object',
  properties: {
    summary: { type: 'string' },
    file_written: { type: 'string' },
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
  required: ['summary', 'file_written', 'findings', 'not_checked'],
}

phase('Prepare')
const [brief, repairCheck, audit, diffs] = await parallel([
  () => agent(COMMON('decisions-brief') + `
YOUR TASK: prepare, for the coordinator, a brief of EVERY decision that is still open before the round-4 protocol can be written and the test frozen. You write no file in the campaign folder; your return value is the brief.
Collect the open points from: the return values of pipeline-repair (open_points, decisions_taken_by_you), simulations (open points; "three points need your decision": the S1 clause figures, the S2 clause wording, one sentence of the lock that S8 does not support), the three reviews (findings marked for the coordinator), rehearsal, analysis and stages (choices listed in README_analysis.md section 4 and README_stages.md); LOGBOOK.md entries 25 to 32 (anything an entry leaves to "the protocol" or "the freeze manifest"); PREPILOT_LOCK_ROUND4.md sections 6, 11, 12, 14.3 and 15 (what the lock says is still to be fixed by a rule, by the protocol or by the freeze). Known points, each of which must be in the brief (add every other one you find):
 P1 the reading of the S1 clause ({p_lo} to {p_hi}; which stand-in families are "in the window"; the standard deviation printed in every T2 sentence of the first form; the window "about one standard deviation" against 0.60 to 0.65 found);
 P2 the wording and the share of the S2 clause ("a fixed clause with that share in every size and order sentence": which monotone function, which label rule, which share: the simulations agent took an isotonic fit, linear and quadratic least squares and gives 0.00 to 0.93);
 P3 the S5 clause (no figure by the rule of the row) and its config key;
 P4 the protocol sentences on the chances of the H2 words from S8, over all three models, at 48 orbits (the size that is run: 24 + 24, N1 not run) and what to do with the lock sentence that "not decided" is the expected word;
 P5 the two fixed_readings entries of config_round4.json (what they are, what the lock says, what value each takes);
 P6 the T3 band: 0.06 at 64 orbits by S3 (entered per set N2 and N3; and what the config needs for N1, which is not run);
 P7 evaluation 2 for an orbit on which the second code gives no radius and the library does (entry 28, decision 4, says the library's status decides how an orbit is treated; what should evaluation 2 take: state the options and what each does to "met in all five evaluations");
 P8 the texts the lock does not fix and the pipeline prints (r4_sentences.OWN, CUT_PARTS, FAMILY, r4_conclude.N1_VOID, the place of "Every set: ...", H_left_out, H2_cut_3, S5_no_figure): list each text in full with where it is printed, and say whether the lock already fixes other words for the same case;
 P9 number formats (more digits where three decimals would hide the side of a bar);
 P10 the three readings the code keeps (percentile arithmetic; half width of 0 read in all five evaluations; horizon condition (d) on regular against not regular);
 P11 "which label decides" in the walk and the three calculations of K and m in stage 1 against one in the stored flags;
 P12 the driver's missing pause between stage cost and the long runs (how the coordinator logs the cost and plan checksums before the first long run);
 P13 what the gate result changes in fixed sentences, patterns and the mark for transfer (lock section 6: which sentences are printed for N1, which pattern names remain reachable, the words "on one family only"), and whether any sentence of the lock assumes N1 was run;
 P14 the hierarchical members of N2 (in no verdict; reported apart) and bar W "not testable" on N2: what exactly is printed;
 P15 the logbook guard that accepts a checksum anywhere in LOGBOOK.md: the procedure the coordinator should follow for manifest, seal and anchor checksums;
 P16 the entries of config_round4.json that are still null and the exact value each must get, with its source (gate met false and the criterion text "criterion b: 19 of 768, fails from 16" (check it against lock section 6's slot {criterion} and N1/GATE_RESULT.md, which you may read); the ladder checksum from LOGBOOK entry 31; T3 entries; simulation figures; fixed readings).
For each point give: the exact words of the lock and logbook that bear on it; the options; which option makes a favourable statement harder to reach; your recommendation (prefer: the lock's letter; where the lock is silent, the reading under which a claim is harder; no change of any bar, set, orbit selection or predicted radius is possible now); and whether it needs a code change in experiments/137_round4_test (a change of r4_lib.py, r4_run.py, r4_workers.py, r4_tables.py or r4_stats.py means the rehearsal is repeated; say so). Where a figure must come from a simulation output, give the figure and the file and field it stands in, and recompute it from the stored samples if that takes under 10 minutes.
You may read results/133_round4_pilot/pilot/N1/GATE_RESULT.md, LADDER_RESULT.md and COST_RESULT.md, and nothing else under that folder.`, { label: 'decisions-brief', phase: 'Prepare', schema: BRIEF }),

  () => agent(COMMON('repair-check') + `
YOUR TASK: an independent, adversarial check of the pipeline repair (agent pipeline-repair of wf_9f7a8d47-a8a), which no second agent has read. You did not make it. You write no file in the campaign folder.
Material: the repair's return value in the journal; the 31 findings of the three reviews in the journal; copies of every file as the repair found it in /private/tmp/claude-501/s/728465154207/scratchpad/r4pipeline/pipeline-repair/before/ and before_134/; the files now in experiments/137_round4_test/ and results/134_round4_sims/; the registered lock.
DO:
1. Diff every changed file against before/. For each changed hunk of r4_lib.py, r4_run.py, r4_tables.py, r4_drive.sh, r4_sentences.py, r4_analyse.py, r4_conclude.py and the two configs: which finding it answers; whether it changes a bar, a word rule, a selection, a statistic or a fixed sentence of the lock (compare each fixed sentence in r4_sentences.LOCK with the lock text letter for letter by script); whether anything changed that no finding asked for. A change of a statistic or a rule that the lock does not carry is a blocker.
2. For each of the 5 major findings: is the repair right and complete? Try to break it (for the freeze guard: a manifest that lists another config; a config with one null figure for a set that is run; a manifest with a comment line; a criterion text that is not one of the lock's forms; a ladder file that disagrees with the gate entry). Use scratch trees outside the campaign folder, development orbits and made-up tables only, never phase "test" inside ROOT.
3. Run the three test files of experiments/137_round4_test (commands in its README; -p no:cacheprovider; they use development orbits and made-up tables) and report the counts. Run check_summary_s8.py.
4. The repair says "against the record made before the repair, every table and every number of the analyses and the conclusion is equal; only sentences changed". Check it yourself on the two rehearsal records (the earlier one was moved to .../pipeline-repair/rehearsal_dev_record_of_the_rehearsal_agent_1811_to_1908/).
5. The gate-not-met path is now the path of the real test. Read rehearse_test_path.py and its record; say what of the real path it exercises and what it cannot (list server on round-4 lists, the real ladder file with N1 null, quota sizes), and whether a fault there would be found before any neighbour of a test orbit is run or only after (a fault found after stage 1 and its seal is far more costly than one found before).
6. S8 summary row against S8 outputs, recomputed from the stored samples.
7. Leftovers: any text in experiments/137_round4_test or results/134_round4_sims that still describes a state before entries 29 to 31 as present (lock not registered, N1 planned, ceiling 200), and any full checksum of an unregistered lock.
Severity: blocker = the test as frozen would break a registered rule, or a stage would fail after the seals; major = must be repaired or decided before the freeze; minor = the rest.`, { label: 'repair-check', phase: 'Prepare', schema: FIND }),

  () => agent(COMMON('audit-seen') + `
YOUR TASK: the audit that LOGBOOK.md entry 25, decision 11, asks for before the freeze: an account of EVERYTHING that has been seen, computed or stored of each round-4 test family (N1 horseshoe, N2 quasi-satellite, N3 resonant, K Lagrange control, U4 prograde hierarchical control; test lists and pilot lists; the 259 scout probe orbits), by whom and when, and a check that the blind rule held. You own one file: ROOT/notes/20_round4_audit_seen.md (new). You compute nothing on a round-4 orbit: you read what exists.
Read entry 25 decision 11 and entry 24 for what the audit must cover; lock section 13 (what was computed on the families before the lock) and 8.2 (what a pilot may compute); results/131_round4_families/ (COUNTS.md, SELECTION_NOT_BLIND.md, exclusions.json, LISTS_SHA256.txt; you may read the list and label files: they hold initial conditions, closure, linear-stability labels and scope flags, which are known before the freeze by design); results/133_round4_pilot/pilot/ (ALL files: you may read them; they are pilot outputs under the registered lock; report which fields they hold; compute no new quantity from them beyond counts of records and of field names); the scout probes (find where they are: grep the logbook and notes for "scout" and "probe"); every scratch folder under /private/tmp/claude-501/s/728465154207/scratchpad/ and every workflow journal under ${WF}/ of the round-4 runs (wf_118c97b6-0a1 design, wf_294c6a31-055, wf_a6c9ea45-468, wf_7885dd31-cda, wf_e7e7c5bf-c56, wf_30775d4b-09e, wf_9f7a8d47-a8a, wf_22de6b13-64d, wf_6fbc03fe-290; some may be large: search them by script, do not read them whole).
DO, with scripts kept in your scratch folder:
1. SEARCH for any file (campaign folder, scratch folders, journals, task outputs under /private/tmp/claude-501/-Users-bob/) in which a round-4 orbit id (r4n1-, r4n2-, r4n3-, r4k-, r4u4-, r4standin- is a development stand-in and is allowed: report it apart) stands together with a predicted or candidate radius (field or word such as rho_geo, rho_res, E_perp, rho_S2, P_R, P_V, form R, form V, predicted, candidate radius) or, outside results/133_round4_pilot/pilot/, with a neighbour outcome, share or rho_50. Report every hit with its file, what it is and whether it breaks the blind rule. A hit that breaks it is a blocker.
2. TABLE per family: what exists (list, labels, pilot selection, pilot records, pilot results, dry-run rows), which quantities each holds, when written, by which agent or script, under which authority (lock section or logbook entry), and who has read it (agents that parsed label files, for example the stages reviewer; the coordinator, who read GATE_RESULT.md, LADDER_RESULT.md with the 32 pilot radii, COST_RESULT.md, and counted from the pilot records the label differences per orbit and rung and the rungs with at least half regular on six pilot orbits: entries 30 and 31).
3. THE 24 Lagrange stand-ins (r4standin-...): 6 lie inside K's region; confirm that none is a K candidate (compare initial conditions and parameters with the K list to a tolerance you state) and say what was computed on them.
4. Pilot orbits against test lists: confirm by ids and by initial conditions that no pilot orbit (N1 18, N2 20, N3 18) is in a test list, and that exclusions.json excludes what the lock says.
5. What the pilots told the coordinator that could, in principle, shape a later choice, and which choices are still open before the freeze (the brief of open decisions is being written by another agent; name the decisions that could be influenced by pilot knowledge: the reading of clauses, the protocol's wording; and say plainly whether any bar, set, selection or radius can still change: by the lock, none).
6. The dry-run files: confirm that prediction_dryrun.jsonl holds id, outcome, cpu_seconds, what_this_is and nothing else, for every row.
7. Write notes/20_round4_audit_seen.md: what was searched and how (so that a later reader can repeat it), the tables, every hit, the limits of the audit (what could not be searched: for example the memory of agents, console output not stored). Status header as other notes of the campaign carry it (date, written by an AI research agent, not reviewed).
Return the findings (blocker = the blind rule was broken or cannot be shown to hold; major = something must be decided or stated before the freeze; minor = the rest) and the path of the note.`, { label: 'audit-seen', phase: 'Prepare', schema: FIND }),

  () => agent(COMMON('lock-vs-pipeline') + `
YOUR TASK: list EVERY difference between the registered lock (PREPILOT_LOCK_ROUND4.md) and the test as it would be frozen now (experiments/137_round4_test/: config_round4.json, r4_lib.py, r4_run.py, r4_workers.py, r4_tables.py, r4_stats.py, r4_analyse.py, r4_sentences.py, r4_conclude.py, README.md, INTERFACE.md; the rule files of experiments/132_round4_rule; the second code experiments/136_round4_second_code; the simulations of experiments/134_round4_sims). The lock says: "The freeze manifest of round 4 will list every difference between this file and the frozen test, each with its reason." You own one file: ROOT/notes/21_round4_lock_vs_pipeline.md (new); it is the draft from which the coordinator writes ROUND4_FREEZE_NOTES.md.
Work section by section through the lock (0 to 16) and, for each rule, number, list, seed, stream, quota, limit, ladder, bar, word rule, sentence, evaluation, tolerance, horizon rule, cost rule and order of stages it fixes, find where the pipeline carries it and compare: by script where it is a number or a text (every number of the config against the lock; every fixed sentence; the seeds and streams; the order of cuts; the bars in r4_stats.py against section 6 and 4.x, by reading the code and by running it on made-up tables with hand-computed answers at the bars), by reading where it is a procedure. Then classify each difference: (a) decided by a logbook entry after the lock (entries 29 to 32: the gate result, N1 not run, ladders of 11 and 14 rungs, no cut, the corrections of entry 29 points 1 to 7 and of entry 32); (b) a quantity the lock leaves to a fixed rule and that now has its value (T3 band 0.06; ladders; cost); (c) a reading the pipeline took where the lock is silent (the pipeline READMEs list their choices; the repair added texts: check that the list is complete by your own comparison, not by trusting it); (d) a departure from the lock's letter that no entry decided (each of these is a finding: major if it can change a number, word or sentence of the result, minor otherwise; blocker if it changes a bar, a selection or a predicted radius); (e) statements of state in the lock that are out of date (entry 29 point 6 lists some). Also list what the lock fixes and the pipeline does NOT implement or exercise at all.
Also compare notes/19_round4_design.md section 6 (what the freeze manifest must hold: design 6.2 names generator modules, fixed readings, simulation notes) with r4_lib.FREEZE_FILES (80 paths) and say which files must be added to the manifest as lines, with their present SHA-256 (12 digits in the note are enough).
The note: a table of all differences with class, lock place, pipeline place, what differs, the reason or the entry that decided it, and what the freeze notes should say; then the findings of class (d); then what you did not compare. Status header as other notes carry it. Return the findings and the path.`, { label: 'lock-vs-pipeline', phase: 'Prepare', schema: FIND }),
])

return { brief, repairCheck, audit, diffs }
