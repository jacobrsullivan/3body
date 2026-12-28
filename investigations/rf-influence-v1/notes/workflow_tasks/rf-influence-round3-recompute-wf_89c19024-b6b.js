export const meta = {
  name: 'rf-influence-round3-recompute',
  description: 'Round 3, protocol 8.4 step 5: independent recomputation of the finished registered test (seals, measured radii, bar statistics, predicted radii), then an adversarial check of the recomputation',
  phases: [
    { title: 'Recompute', detail: 'four independent agents: seals and run audit, two own-code recomputations of radii and bars, predicted radii' },
    { title: 'Verify', detail: 'adversarial check of the four recomputations' },
  ],
}

const ROOT = '/Users/bob/Developer/3body/wp1-wp4-demo-v1/investigations/rf-influence-v1'

const RULES = `
You work inside the research campaign folder ${ROOT} (call it ROOT). A registered, frozen test ("round 3") of a rule about three-body periodic orbits has just been run there. Your job is one part of the INDEPENDENT RECOMPUTATION that the protocol requires (ROOT/PROTOCOL_ROUND3.md, section 8.4, step 5) before the conclusion of the test may be called final. You did not write the pipeline or the analysis script, and that is the point: your value is an independent result. Report what you find exactly, including anything that does not match. A recomputation that confirms a wrong number is worse than none, so never adjust your method to reach agreement without understanding and reporting why the first version differed.

HARD RULES (breaking one damages a frozen scientific record):
- Run no git command.
- Never edit, move, delete or overwrite any existing file in ROOT. In particular nothing under ROOT/results/110_round3_test/test_run/, nothing listed in ROOT/ROUND3_FREEZE_MANIFEST.txt, not LOGBOOK.md, not PROTOCOL_ROUND3.md.
- NEVER run ROOT/experiments/110_round3_test/r3_run.py or r3_analyse.py (or any other pipeline entry point) with the campaign folder as target: a start rewrites stage logs of the finished test. Do not run pytest in ROOT.
- Write your outputs ONLY into your own subfolder of ROOT/results/110_round3_test/recompute/ (given below) and your code ONLY into your own subfolder of ROOT/experiments/119_round3_recompute/ (given below). Create nothing else anywhere under ROOT. Scratch files go to /private/tmp/claude-501/s/728465154207/scratchpad/r3recompute/<your label>/.
- Never set the environment variable RFI_UNSEAL_LOCKBOX. Never open anything under ROOT/data/*/sealed/. Do not run any loader file as a program.
- Python: ROOT/.env/bin/python -B, with PYTHONDONTWRITEBYTECODE=1 exported, so that no __pycache__ appears. Use at most 3 processes at a time (other agents share the machine).
- Do not read files of other recomputation agents under ROOT/results/110_round3_test/recompute/ or ROOT/experiments/119_round3_recompute/ (independence).

Where things are:
- Protocol: ROOT/PROTOCOL_ROUND3.md (sections 2 terms, 3 rule and candidates, 4 scope, 5 label v2 / share / measured radius rho_50, 6 sets, 7 statistics, bars, uninformative rules, sentences, 8 order of operations, Appendix A registered numbers, Appendix C fixed sentences).
- Logbook: ROOT/LOGBOOK.md. Entry 19 = the freeze (manifest SHA-256), entry 20 = the six seals, entry 21 = the run record with checksums of every record file, orbit table and report.
- Test outputs: ROOT/results/110_round3_test/test_run/<set>/ for set in A, D, C2, L, H, U: predictions.csv, selection.json, predictions.sha256, prep.jsonl, labels.jsonl, predict.jsonl, neighbours.jsonl (one JSON record per neighbour run), neighbours_long.jsonl (sets D and U: second measurement at 8,000 periods), recheck_tol.jsonl, orbit_table.csv, share_curves.csv, tables_meta.json, stage_starts.jsonl, stages.jsonl, analysis/r3_analysis_<set>.md and .json (the script's report), and ROOT/results/110_round3_test/test_run/r3_conclusion.md / .json.
- Verdicts printed by the script: A met; A orbit-level met; D met; C2 met; L met; H met; U uninformative; pattern "seen families only".
`

const SUMMARY_SCHEMA = {
  type: 'object',
  properties: {
    report_path: { type: 'string', description: 'absolute path of the markdown report you wrote' },
    what_was_recomputed: { type: 'array', items: { type: 'string' } },
    what_was_not_recomputed: { type: 'array', items: { type: 'string' } },
    agreements: { type: 'array', items: { type: 'string' }, description: 'each item: what was compared, how many values, largest difference' },
    differences: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          item: { type: 'string' },
          script_value: { type: 'string' },
          recomputed_value: { type: 'string' },
          size: { type: 'string' },
          explanation: { type: 'string' },
          is_deviation_under_8_6: { type: 'boolean' },
        },
        required: ['item', 'script_value', 'recomputed_value', 'explanation', 'is_deviation_under_8_6'],
      },
    },
    verdicts_recomputed: { type: 'string', description: 'the verdict of each set as your own numbers give it, or "not applicable"' },
    other_observations: { type: 'array', items: { type: 'string' } },
    overall: { type: 'string', enum: ['agrees', 'agrees_with_notes', 'differs'] },
  },
  required: ['report_path', 'what_was_recomputed', 'what_was_not_recomputed', 'agreements', 'differences', 'verdicts_recomputed', 'overall'],
}

function radiiPrompt(label, hint) {
  return `${RULES}
YOUR PART: step 5 (b). Label: ${label}. Output folder: ROOT/results/110_round3_test/recompute/${label}/ . Code folder: ROOT/experiments/119_round3_recompute/${label}/ .

Recompute WITH YOUR OWN CODE, for all six sets (A, D, C2, L, H, U):
1. The label of every neighbour run from the raw record in neighbours.jsonl, by the definition of label v2 in PROTOCOL_ROUND3.md section 5.2 (and the terms it refers to; Appendix A holds the registered thresholds). Then the share regular at every rung of every orbit (5.3) and the measured radius rho_50 of every orbit with its code (inside / below / above the ladder; 5.4).
2. From those radii and from predictions.csv (the fixed predictions; column PE / P is the primary; read section 3 and 7.2 for x = log10(measured rho_50 / predicted radius), near pairs, "share of near pairs right", half width, the refitted single radius C0, balanced accuracy): every one of the thirteen deciding bar statistics of section 7.3 (A1, A2, A3, D1, D2, D3, C2-1, C2-2, L1, L2, H1, U1, U2 with the spread condition), the conditions of section 7.6 that make a set uninformative (evaluate every one of them for every set), and from these the verdict of every set including the orbit-level verdict of A. Also the two secondary measurements at 8,000 periods of section 7.8 (sets D and U, from neighbours_long.jsonl) as far as the text defines them. Bootstrap intervals are not required.
3. Compare: your shares and rho_50 against orbit_table.csv and share_curves.csv (tolerance: relative 1e-9 for a radius, exact for a count); your bar statistics against analysis/r3_analysis_<set>.json and .md (tolerance 1e-9); your verdicts against the script's.

INDEPENDENCE, in this order: (i) First read the protocol text and write your code from the text alone. Until your first-pass numbers are written to disk, do NOT open these files: experiments/110_round3_test/r3_analyse.py, r3_tables.py, r3_lib.py, r3_run.py, r3_workers.py, experiments/100_label_repair/label_v2.py, experiments/112_round3_stats/*, src/rfi_r3/*, and do not import any module of ROOT in your code (numpy/scipy/pandas/standard library only). (ii) Write your first-pass results (per-orbit radii and per-set bar statistics) to <output folder>/first_pass/ and record their SHA-256 in your report BEFORE comparing with the script's tables. (iii) Then compare. If something differs, you may now read the frozen code to find out why. Report every first-pass difference honestly with both values and the cause: a place where the protocol text is ambiguous or differs from what the code does is itself a finding (protocol 8.6: "a difference between this text and the frozen code that changes a number" is a deviation). If you then make a second pass with a corrected reading, keep the first-pass files and say exactly what you changed and why.
${hint}
Also record, per set: number of orbits, in-scope orbits, near pairs, neighbours read, neighbours with a technical label; the SHA-256 of each neighbours.jsonl / neighbours_long.jsonl you read (compare with LOGBOOK entry 21) and of predictions.csv (compare with LOGBOOK entry 20).

Write <output folder>/REPORT.md: what was and was not recomputed, method in your own words (so that a reader can repeat it), a table per set of script value / your value / difference for every bar statistic, the largest relative difference of rho_50 per set, counts, every difference with its explanation, and the commands to rerun your code. State plainly whether a bar statistic lies within 1e-9 of its bar. Return the structured summary.`
}

phase('Recompute')
const jobs = [
  {
    label: 'a_seals_audit',
    prompt: `${RULES}
YOUR PART: step 5 (a) plus an audit of the run record. Label: a_seals_audit. Output folder: ROOT/results/110_round3_test/recompute/a_seals_audit/ . Code folder: ROOT/experiments/119_round3_recompute/a_seals_audit/ .

Do all of this and report each with the evidence (command and what it printed):
1. Seals and manifest. For each of the six sets: the seal and the manifest checksum printed in analysis/r3_analysis_<set>.md and .json, in tables_meta.json, in stages.jsonl, and in r3_conclusion.md/.json, against the values written in LOGBOOK.md entry 19 (manifest) and entry 20 (six seals, and the SHA-256 of each predictions.csv). Recompute each seal yourself: SHA-256 of the three checksum lines at the head of predictions.sha256 (read protocol 8.4 step 1 for the definition), and recompute those three checksums themselves from predictions.csv, selection.json and the preparation rows of the selected orbits (find the exact definition of the third in the protocol and, if needed, in the frozen code; say which you used).
2. Manifest. Run "shasum -a 256 -c ROUND3_FREEZE_MANIFEST.txt" in ROOT (read-only) and "shasum -a 256 ROUND3_FREEZE_MANIFEST.txt"; report the count of OK lines and any failure. Check the modification time of the manifest against the entry-19 time, and that no listed file is newer than the manifest.
3. Record files. SHA-256 of every neighbours.jsonl, neighbours_long.jsonl, recheck_tol.jsonl, orbit_table.csv, the six reports and both conclusion files, against LOGBOOK entry 21. Count the lines of each record file against the job counts in stages.jsonl; check that every record has a unique id, that every selected orbit has its full number of neighbours at every rung, and that no record has status "error" or lacks its linear excursion.
4. Order and deviations. Go through the list of deviations in protocol 8.6 one item at a time and say, with evidence from stage_starts.jsonl, stages.jsonl, file times and ROOT/notes/18_test_run_commands/ (runlog.tsv, done.txt, the scripts, console/), whether it happened: order of stages per set; predictions of all six sets hashed before any neighbour run (compare file times with the first neighbours start); number of starts and ends per job stage; any stage that ended with jobs in error; any stage repeated; whether --conclude ran once and after the sixth report; whether anything under ROOT/results/ outside results/110_round3_test/ is newer than the manifest; whether any file outside results/110_round3_test/ names a test orbit id written after the freeze (sample ids from each selection.json and grep ROOT/results, ROOT/notes, ROOT/experiments excluding results/110_round3_test).
   Note for you: LOGBOOK entry 21 says the stages tables and analyse recorded 8 worker processes while the coordinator's runlog.tsv prints workers=10; check that statement and whether it matters under 8.4.
5. Sentences. Compare the sentence of each set in r3_conclusion.md and in each report with the fixed templates of PROTOCOL_ROUND3.md Appendix C and section 7.10/11: is each sentence the registered template with only the registered slots filled? Is the pattern "seen families only" the one that section 11 / the rule of conclude() assigns to the verdicts A met, A-orbit met, D met, C2 met, L met, H met, U uninformative? Read the rule in the protocol first, then confirm against the code.
6. Uninformative rule of set U. From share_curves.csv and orbit_table.csv count with your own code the in-scope orbits of U whose share at the top rung (0.562) is above 0.1; list them (ids may be written only in your output folder); confirm the count 11 of 64 and the registered threshold in the protocol (7.6). Do the same check for the corresponding conditions of the other five sets.
7. Counts. For every set compare the counts printed in the report (candidates walked, in scope, out of scope, linearly unstable, selected, near pairs) with selection.json, predictions.csv and LOGBOOK entry 20.

Write <output folder>/REPORT.md with one section per item above, every mismatch stated with both values, and a final list "deviations found" (or "none found") in the sense of protocol 8.6. Return the structured summary (use the field differences for every mismatch).`,
  },
  {
    label: 'b1_radii_bars',
    prompt: radiiPrompt('b1_radii_bars', 'Suggested working order for you: set U first (it decides the pattern), then A, D, C2, L, H.'),
  },
  {
    label: 'b2_radii_bars',
    prompt: radiiPrompt('b2_radii_bars', 'Suggested working order for you: set A first, then D, C2, L, H, U. Besides the per-set statistics, write for every set a file with one line per (orbit, rung): number of neighbours, number regular by your label, so that a later reader can compare rung by rung.'),
  },
  {
    label: 'c_predicted_radii',
    prompt: `${RULES}
YOUR PART: step 5 (c). Label: c_predicted_radii. Output folder: ROOT/results/110_round3_test/recompute/c_predicted_radii/ . Code folder: ROOT/experiments/119_round3_recompute/c_predicted_radii/ .

Recompute the PREDICTED radii of the earliest 10 in-scope orbits of each of the six sets in selection order (60 orbits; take the order from selection.json / predictions.csv and say how you determined "earliest in selection order"), from the stored preparation rows (prep.jsonl: the reference state and scales of each orbit), and compare with predictions.csv.

Quantities and tolerances registered in protocol 8.4 step 5: rho_S2 and kappa_exact to a relative 1e-5; rho_geo, E_perp and P = min(rho_geo, 1.41 / E_perp) to 5 % when your recomputation builds its own basis of the reduced normal space, and to 1e-9 when it uses the frozen function rfi.neighbourhood.normal_basis on the pipeline's own states (protocol section 10.8 explains why these differ). Definitions: PROTOCOL_ROUND3.md sections 3.2 to 3.4 (what is taken from one record; the base radius rho_geo; the excursion E_perp and the primary), section 2 (terms), Appendix A (registered numbers: line fractions, the constant 1.41, cloud sizes, seeds).

How to stay independent: write your own implementation from the protocol text. You may use numpy/scipy, and you may use the generic frozen library under ROOT/src/rfi (integrator, variational equations, the function rfi.neighbourhood.normal_basis) as building blocks, but your code must not import or copy ROOT/experiments/110_round3_test/r3_candidates.py, r3_predict.py, r3_caps.py, r3_workers.py or the generator modules of the development experiments that compute rho_geo or E_perp; do not open those files until your first-pass numbers are on disk with their SHA-256 in your report. After that you may read them to explain a difference; a place where the protocol text does not determine the number, or differs from the code, is a finding to report with both values (protocol 8.6). Do both variants where you can: (1) own basis of the reduced normal space (tolerance 5 %), (2) frozen normal_basis on the pipeline's states (tolerance 1e-9). If the catalogue state of a set-A, D or C2 orbit is needed beyond what prep.jsonl stores, use only what the stored rows hold; never load catalogue data yourself.

Also check for all in-scope orbits of all six sets (cheap): column P equals column PE equals min(rho_geo, 1.41 / E_perp) from the columns of predictions.csv (relative 1e-12), the count of orbits where the cap binds per set (LOGBOOK entry 20 says: 37 of 64 in L, 4 of 64 in H, none in A, D, C2, U), and that the scope flags of predictions.csv follow from the scope columns by the condition of protocol section 4.

Write <output folder>/REPORT.md: what was and was not recomputed (be exact: if a quantity could not be rebuilt from the text within your means, say so and say what you did instead), the method, a table per set of the 10 orbits with script value / your value / relative difference for each quantity and variant, the largest difference per quantity, every value outside its tolerance with its explanation, and the commands to rerun. Return the structured summary.`,
  },
]

const results = await parallel(jobs.map(j => () =>
  agent(j.prompt, { label: j.label, phase: 'Recompute', schema: SUMMARY_SCHEMA })
    .then(r => ({ label: j.label, result: r }), e => ({ label: j.label, error: String(e && e.message || e) }))
))

const done = results.filter(Boolean)
log(`recomputation agents finished: ${done.map(d => d.label + (d.error ? ' (ERROR)' : ' ' + d.result.overall)).join(', ')}`)

phase('Verify')
const VERIFY_SCHEMA = {
  type: 'object',
  properties: {
    report_path: { type: 'string' },
    independence_findings: { type: 'array', items: { type: 'string' }, description: 'did each recomputation keep the independence rules; evidence' },
    reruns: { type: 'array', items: { type: 'string' }, description: 'what you ran again and whether it gave the reported numbers' },
    spot_checks: { type: 'array', items: { type: 'string' } },
    b1_vs_b2: { type: 'string', description: 'do the two own-code recomputations agree with each other, value by value; largest difference' },
    unresolved_differences: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          item: { type: 'string' }, values: { type: 'string' }, assessment: { type: 'string' },
          is_deviation_under_8_6: { type: 'boolean' },
        },
        required: ['item', 'values', 'assessment', 'is_deviation_under_8_6'],
      },
    },
    rule_breaches: { type: 'array', items: { type: 'string' }, description: 'any file written outside the allowed folders, any frozen file changed, any pipeline entry point run' },
    not_covered: { type: 'array', items: { type: 'string' }, description: 'what step 5 asks for that no agent recomputed' },
    conclusion_may_be_called_final: { type: 'boolean' },
    reason: { type: 'string' },
  },
  required: ['report_path', 'independence_findings', 'reruns', 'spot_checks', 'b1_vs_b2', 'unresolved_differences', 'rule_breaches', 'not_covered', 'conclusion_may_be_called_final', 'reason'],
}

const verify = await agent(`${RULES}
YOUR PART: the adversarial check of the independent recomputation. Label: v_check. Output folder: ROOT/results/110_round3_test/recompute/v_check/ . Code folder: ROOT/experiments/119_round3_recompute/v_check/ . (The rule "do not read files of other recomputation agents" does not apply to you: reading them is your job.)

Four agents have just done the recomputation of protocol 8.4 step 5. Their structured summaries:
${JSON.stringify(done, null, 1)}

Their reports and files are under ROOT/results/110_round3_test/recompute/<label>/ and their code under ROOT/experiments/119_round3_recompute/<label>/ for the labels a_seals_audit, b1_radii_bars, b2_radii_bars, c_predicted_radii.

Your stance: assume the recomputation is weaker than it claims until shown otherwise. Try to show that (1) an agreement is hollow, or (2) a difference was explained away, or (3) a rule was broken. Concretely:
1. Independence. Read the code of b1, b2 and c. Does any of it import a module of ROOT that the rules forbade, or copy the script's numbers instead of computing them (for instance reading share columns of orbit_table.csv and "recomputing" from those, or reading rho_50 from the table)? Do the first-pass files exist with the SHA-256 stated in the reports, and were they written before the comparison (file times)? Where a second pass was made, is the change justified by the protocol text, and what would the verdicts be under the first pass?
2. Rerun. Run the code of b1 and b2 again into your scratch folder (not over their outputs) and confirm the reported numbers. Rerun at least variant (2) of agent c for a few orbits if it is cheap.
3. b1 against b2: compare their per-orbit radii and their bar statistics value by value; report the largest difference. Two independent codes that agree with each other and with the script to 1e-9 is the result wanted; anything else needs an explanation.
4. Spot checks of your own, with a third short piece of code written by you from the protocol text: for 5 orbits per set chosen by a rule you state (for example the orbits whose x is nearest the bar-relevant median), recompute the labels at the two rungs around rho_50 and the radius; and recompute by hand-level code the bar statistics U1, U2, the count behind "uninformative" for U, A1 and D3.
5. Differences. For every item in a "differences" list: is the explanation right? Is it a deviation under protocol 8.6 (a difference of more than a relative 1e-9 in a measured radius, more than 1e-9 in a bar statistic, a different verdict, or a difference between the protocol text and the frozen code that changes a number)? Does it change any verdict or the pattern?
6. Rules. Check that nothing under ROOT/results/110_round3_test/test_run/ was changed (compare SHA-256 of record files, orbit tables, reports and conclusion with LOGBOOK entry 21; check that stage_starts.jsonl and stages.jsonl of each set still hold the numbers of lines that the run wrote: A 5, D 6, C2 5, L 5, H 5, U 6), that "shasum -a 256 -c ROUND3_FREEZE_MANIFEST.txt" still gives 93 OK, that no __pycache__ and no new file exists under ROOT outside the two allowed recompute folders (find ROOT -newer ROOT/results/110_round3_test/test_run/r3_conclusion.json -type f, excluding the allowed folders and LOGBOOK.md), and that no file outside results/110_round3_test/ names a test orbit id.
7. Coverage. List what step 5 asks for and no agent did.

Write <output folder>/REPORT.md and return the structured summary. Set conclusion_may_be_called_final to true only if no unresolved difference touches a measured radius, a bar statistic or a verdict beyond the registered tolerances and no rule breach touches the record of the test; say in "reason" exactly what the statement rests on.`, { label: 'v_check', phase: 'Verify', schema: VERIFY_SCHEMA })

return { recompute: done, verify }
