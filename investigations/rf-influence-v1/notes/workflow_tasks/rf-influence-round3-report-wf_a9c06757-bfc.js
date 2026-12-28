export const meta = {
  name: 'rf-influence-round3-report',
  description: 'Round 3, protocol 8.4 step 6: result report, exploratory notes and figure, registry and replication records, three independent checks, repair, and the rebuilt owner page (local file only)',
  phases: [
    { title: 'Draft', detail: 'report, exploratory analysis with figure, registry and replication records' },
    { title: 'Check', detail: 'numbers, protocol wording and completeness, cold read' },
    { title: 'Repair', detail: 'apply the findings; update the front report' },
    { title: 'Page', detail: 'rebuild the owner page locally and check it' },
  ],
}

const ROOT = '/Users/bob/Developer/3body/wp1-wp4-demo-v1/investigations/rf-influence-v1'

const RULES = `
You work inside the research campaign folder ${ROOT} (ROOT). Date: 27 December 2026. A registered, frozen test ("round 3") of a rule about periodic three-body orbits was run on 26-27 December and its conclusion became final on 27 December after an independent recomputation. The owner's question behind the campaign: find a quantity, computable from one repeating three-body orbit, that predicts whether (and how far around it) motion is regular "forever". The campaign can only measure "regular over a finite number of periods".

THE RESULT, as the frozen script printed it and the recomputation confirmed (do not restate it in other words where a fixed sentence exists):
- Pattern "seen families only". Verdicts: A met; A orbit-level met; D met; C2 met; L met; H met; U uninformative.
- Sources, in order of authority: ROOT/results/110_round3_test/test_run/r3_conclusion.md and .json (pattern sentence, the sentence of each set: FIXED TEXT, quote verbatim); ROOT/results/110_round3_test/test_run/<set>/analysis/r3_analysis_<set>.md and .json for set in A, D, C2, L, H, U (every statistic); ROOT/PROTOCOL_ROUND3.md (the registered design; section 7.10 wording rules; section 11 meanings; section 10 limits; Appendix C fixed sentences); ROOT/LOGBOOK.md entries 19 (freeze), 20 (six seals), 21 (run record), 22 (recomputation, coordinator's statements, three points raised, one remark withdrawn); ROOT/results/110_round3_test/recompute/*/REPORT.md (five reports of the recomputation).
- Earlier reports for continuity and style: ROOT/REPORT.md (front report of rounds 1-2), ROOT/REPORT_round3_status.md (interim status of round 3 written before the freeze; now out of date), ROOT/REPORT_part_A.md, ROOT/REPORT_part_B.md.

HARD RULES:
- Run no git command.
- Never edit, move or delete: any file listed in ROOT/ROUND3_FREEZE_MANIFEST.txt; anything under ROOT/results/110_round3_test/test_run/ or ROOT/results/110_round3_test/recompute/; ROOT/LOGBOOK.md; ROOT/PROTOCOL_ROUND3.md; ROOT/PROTOCOL.md. NEVER run ROOT/experiments/110_round3_test/r3_run.py or r3_analyse.py, and do not run pytest in ROOT.
- Never set RFI_UNSEAL_LOCKBOX; never open anything under ROOT/data/*/sealed/; run no loader file as a program.
- A file that contains the id of a test orbit (ids look like "hpro114-T0007", "hier114-T0005", "lag111-T044", "roadmap_case1:0.1300_0.7700", "roadmap_case2:...", or ids of the family nonhier135445) may be written ONLY under ROOT/results/110_round3_test/. Reports, notes, code and page text outside that folder must not contain a full test-orbit id (say "one orbit of set H" instead).
- Python: ROOT/.env/bin/python -B with PYTHONDONTWRITEBYTECODE=1 exported (no __pycache__). At most 3 processes at a time.
- Write only the files your task names. Scratch: /private/tmp/claude-501/s/728465154207/scratchpad/r3report/<your label>/.

WORDING RULES (protocol 7.10 and the campaign's own; a reader will hold the text against them):
- Never "five of six sets", never "mostly", "largely", "partly" about the outcome. Each set has its own sentence; an uninformative set is never counted with sets that missed their bars, and never with those that met them.
- Use "met its registered bars" (not "passed", "succeeded", "validated", "confirmed", "proved", "works"). Use "regular over 2,000 periods" for what was measured; never "forever", "stable" without "linearly", "permanently" for a measured quantity. "Transfer" may be claimed only for a verdict "met" of set U, which did not occur: the test says nothing about transfer to a family not seen in development.
- The family of set U (hpro114) is always described as "the second branch of a construction whose other branch was seen in development" when its unseen status is mentioned.
- Do not write that set U "would have read level only" or any other conditional verdict for U: the coordinator withdrew that remark (LOGBOOK entry 22). Its two statistics may be printed as the frozen report prints them, with the words "no verdict attaches".
- No claim of novelty, originality or discovery, and no comparison with the literature beyond "no independent human literature review has been made".
- Anything computed outside the registered analysis is headed "Exploratory" and carries the sentence that it decides nothing.
- Plain language: define each term at first use (the rule, P, rho_50, x, near pair, in scope, bar, uninformative, seal, freeze), full sentences, no shorthand invented during the work, numbers with their units and their source file. The reader is the owner: intelligent, not a specialist in this code, arriving cold.
`

const DRAFT_SCHEMA = {
  type: 'object',
  properties: {
    files_written: { type: 'array', items: { type: 'string' } },
    summary: { type: 'string' },
    open_points: { type: 'array', items: { type: 'string' } },
  },
  required: ['files_written', 'summary', 'open_points'],
}

phase('Draft')
const drafts = await parallel([
  () => agent(`${RULES}
YOUR TASK (label: report): write ROOT/REPORT_round3.md, the report of the round-3 test (protocol 8.4 step 6). It replaces ROOT/REPORT_round3_status.md as the account of round 3 (do not edit that file; another agent marks it superseded).

Protocol step 6 requires: every verdict with its sentence, every statistic without a bar, every count of sections 6 and 7; the logbook entry of the freeze and the entry of the six seals named as the anchors of the test. Read protocol sections 7.9, 7.10 and 11 first: they list what must be reported in every pattern (the comparison with C1 and comparator C2 with intervals and no verdict; the horizon outcome; for every stratum the observed median x of P with its interval beside the registered expectation, with no word of agreement or disagreement; counts of abstentions and of orbits out of scope; the NN comparator; the X-rules on H; the dense-cloud readings; and so on).

Structure (adapt headings, keep the order):
1. "The result in one page": what was asked, what was tested (the rule in one sentence with P defined in words), the pattern sentence verbatim, a table of the seven verdicts with each bar, its value and the observed statistic, then three short paragraphs: what this shows, what it does not show, what it means for the owner's question (use the "Meaning" paragraph of protocol section 11 for this pattern, quoted unchanged or not at all, then your plain explanation consistent with it). State plainly: nothing measured shows "regular forever"; the horizon is 2,000 periods (8,000 for two secondary measurements); the one set from a family not seen in development was uninformative, so the test does not say whether the rule can be carried to other families.
2. "How the test was protected": freeze (manifest, 93 files, its SHA-256), six seals, order of operations, who ran what; LOGBOOK entries 19 and 20 as anchors; the run record (entry 21: counts of runs, no failed job, no restart, re-check 0 changes in 34,200).
3. "Set by set": for each of A, D, C2, L, H, U: what the set is and why it was included, the fixed sentence verbatim (as a quotation), the bar table, the counts, the statistics without a bar that the report of the set prints (comparators, secondary readings, NN, strata with expectation beside observation, horizon), each with its interval where the report gives one. For U: why it is uninformative (the registered condition, 11 of 64, that this outcome was named as likely in advance in protocol section 10), its two bar statistics "as printed, no verdict attaches", and the table of candidates as printed. Keep long tables in an appendix if that helps the reader, but leave nothing out that step 6 requires.
4. "The independent recomputation": what five agents did, what agreed and to what precision, the three points raised (LOGBOOK entry 22: the unmet 5 % own-basis tolerance and what it means for how well the text alone fixes P; the phase-time arithmetic; two wording differences between text and code), the coordinator's statement on the order of entry 20, the withdrawn remark, and the list of what nobody recomputed.
5. "Limits": from protocol section 10 those that bear on this outcome (tuned numbers and on which families; form chosen with all seen families in view; set A has no orbit of the margin bands; in-scope only; label v2; 2,000 periods; set H tests the size only; D the size and the spread; the basis dependence of P; no literature review by a human; AI-run campaign).
6. "What is open": round budget (one iteration round and two lock-box openings remain), the questions the test leaves open (transfer to an unseen family; the horizon), decisions that belong to the owner (human literature review; any lock-box opening; commit/push of the folder, whose results derive from other groups' catalogues; 3D extension).
7. "How to repeat it": pointer to ROOT/REPLICATION.md and protocol 8.4 "Running the test a second time", the recompute folders, the workflow scripts under ROOT/notes/workflow_tasks/.
Every number must come from a named source file and be copied exactly (same digits as the source). Where the frozen report and the conclusion file give the same statistic, they must agree in your text. Do not compute new statistics. Length: as long as completeness needs; section 1 must stand alone on one page.
Return the list of files written, a summary, and open points (anything you could not source).`, { label: 'report', phase: 'Draft', schema: DRAFT_SCHEMA }),

  () => agent(`${RULES}
YOUR TASK (label: exploratory): analyses that the protocol does not name, written under the word "Exploratory"; they decide nothing and change no verdict. Output folder: ROOT/results/110_round3_test/exploratory/ (README.md plus data and figure files; orbit ids allowed here only). Code folder: ROOT/experiments/120_round3_exploratory/ (no full orbit ids in code or comments). Inputs: the orbit tables ROOT/results/110_round3_test/test_run/<set>/orbit_table.csv and share_curves.csv, predictions.csv, the report JSONs, and the checker's file ROOT/results/110_round3_test/recompute/v_check/first_pass_code_of_agent_c_on_all_in_scope_orbits.jsonl (predicted radii of all 512 in-scope orbits with another basis). Read protocol sections 2 to 7 for definitions before computing.

Do these, each with a short method note, a table, and a plain statement of what it shows and what it cannot show:
E1. Set U anatomy. Where in the family (period ratio X, inner mass ratio q_in, X band) are the 11 in-scope orbits whose share at the top rung 0.562 is above 0.1? How do their share curves look (do they fall and rise again, or never reach zero)? What ladder or region would have kept the set informative? What do the measured radii and the two measurements (2,000 and 8,000 periods) show? This is now development data: say so.
E2. All candidates on all six sets, one table: for the primary P and for every candidate the reports print (C1 = rho_S2, comparator C2 = rho_geo without the cap, PN, rho_cov x 0.637 with and without cap, rho_self, a L^b, the dense-cloud readings, rho_geo without the line fraction, C3, C0, NN where supplied): median x, half width of x, share of near pairs right, taken from the report JSONs (not recomputed). Which candidate, if any, is at least as good as P on every set by each of the three measures? State that picking a candidate from this table is hindsight, and that the table is the registered "reported with no bar" material put side by side.
E3. Basis dependence of P. From the checker's file: per set the distribution of log10(P with another basis / registered P) (median, 16-84 % range, largest), the same for rho_geo and E_perp, the number of orbits where the cap-binds flag changes, and the comparison of both with the registered dense-cloud reading (P_dense) of the orbit table. With the other-basis P, recompute the bar statistics as the checker did and show both columns. Say what a successor definition would need so that the text alone fixes the number (for example a basis-free cloud); this is a suggestion, not a decision.
E4. Figure for the owner page: predicted radius P against measured radius rho_50 for the 512 in-scope orbits, log-log, one small panel per set (six panels, common axes, the line "measured = predicted" and a band of a factor 2), radii outside the ladder marked differently, set U's panel labelled "uninformative: no verdict". Invoke the Skill tool with skill "dataviz" BEFORE writing any chart code and follow it (form, validated palette, marks, labels; a static SVG is acceptable; include a table view as a CSV beside it). Write the figure as one self-contained SVG file (no external fonts, scripts or images; system font stack; must read on a light and a dark page background: either transparent background with colours validated for both, or two files fig_predicted_vs_measured_light.svg and _dark.svg), width suited to a 900 px column, and render it to PNG to look at it yourself (use any tool available: the page builder environment /private/tmp/claude-501/s/728465154207/scratchpad/env-full/bin/python may have cairosvg or matplotlib; rsvg-convert or qlmanage may exist on this Mac); fix label collisions before you finish. Give a two-sentence caption that keeps to the wording rules.
E5. Design input for a possible fourth round (suggestions only; the coordinator decides): what the data of this test say a next test of transfer would need (which kind of family counts as not seen; how to set a ladder so that the set cannot become uninformative in this way; what to do about the basis dependence; which bars would be decisive), each with the evidence from E1 to E3. Do not design the round.

README.md starts with: "Exploratory. Nothing in this folder was registered before the test; nothing here is a verdict or changes one." Return files written, a summary of E1 to E5 in plain words with the key numbers, and open points.`, { label: 'exploratory', phase: 'Draft', schema: DRAFT_SCHEMA }),

  () => agent(`${RULES}
YOUR TASK (label: records): the records that let a later researcher find and repeat the test.
1. ROOT/results/registry.csv: read its header and several existing rows to learn the columns and the style, then APPEND (do not rewrite the file; keep existing bytes; write with a csv writer so quoting is right) one row per set (A, D, C2, L, H, U) for the round-3 test dated 2026-12-26/27, one row for the overall conclusion, and one row for the independent recomputation (step 5). Rows name NO orbit id. Each row gives tier (these are test sets of round 3, not lock-box openings; see how earlier rows word tiers), subset, what was run, the script, the scored candidate (P = min(rho_geo, 1.41 / E_perp)), the result (the verdict in the script's words with the bar statistics), and notes (seal of the set, manifest SHA-256, logbook entries 19 to 22). Take every value from ROOT/results/110_round3_test/test_run/ and LOGBOOK.md entries 19 to 22. Before writing, copy the current registry to your scratch folder; after writing, verify that the old content is an exact prefix of the new file and that the file parses.
2. ROOT/REPLICATION.md: read it, then add a new numbered section at the end, "Round 3: the registered test and its recomputation", that tells a stranger how to (a) verify the freeze and the seals (commands), (b) verify the record files against LOGBOOK entry 21 (commands), (c) rerun the three own-code recomputations of radii and bars from the raw records (the commands in ROOT/experiments/119_round3_recompute/*/ and what they print; read those folders and the REPORT.md files under ROOT/results/110_round3_test/recompute/), (d) run the whole test a second time in a COPY of the folder (protocol 8.4, "Running the test a second time"; say what must come out equal and what section 9 of the protocol says about another machine), with expected run time (about 12 h 45 min wall with 10 worker processes on the campaign's 14-core machine; take stage times from LOGBOOK entry 21) and the warning never to start r3_run.py or r3_analyse.py in the original folder. Do not change the existing sections except to fix a pointer that the new section makes wrong.
3. ROOT/notes/workflow_tasks/README.md: add rows to its table, in its format, for the two runs of 27 December: "rf-influence-round3-recompute-wf_89c19024-b6b.js" (run wf_89c19024-b6b, logbook entries 21-22, "round 3: independent recomputation of the test (step 5) and its adversarial check") and the run that you are part of (script name "rf-influence-round3-report-<run id>.js", run id to be filled by the coordinator: write the placeholder exactly as RUN-ID-TO-BE-FILLED; logbook entry 23; "round 3: report, exploratory notes, records, checks, owner page").
4. ROOT/experiments/119_round3_recompute/README.md (new file): what the folder is, one paragraph per subfolder (read them), how each was kept independent, where the outputs are. No orbit ids.
Return files written, a summary, open points.`, { label: 'records', phase: 'Draft', schema: DRAFT_SCHEMA }),
])

log('drafts done: ' + drafts.map(d => d ? d.files_written.length + ' files' : 'FAILED').join(', '))

phase('Check')
const FINDINGS_SCHEMA = {
  type: 'object',
  properties: {
    findings: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          severity: { type: 'string', enum: ['blocker', 'major', 'minor'] },
          file: { type: 'string' },
          where: { type: 'string', description: 'section and a quoted fragment that locates it' },
          problem: { type: 'string' },
          evidence: { type: 'string', description: 'source file and the value or sentence found there' },
          fix: { type: 'string' },
        },
        required: ['severity', 'file', 'where', 'problem', 'evidence', 'fix'],
      },
    },
    checked: { type: 'string', description: 'what you checked and how many items' },
    verdict: { type: 'string' },
  },
  required: ['findings', 'checked', 'verdict'],
}
const TARGETS = `Files to check: ROOT/REPORT_round3.md (the report of the test) and ROOT/results/110_round3_test/exploratory/README.md with its figure and tables. Also glance at the appended rows of ROOT/results/registry.csv and the new last section of ROOT/REPLICATION.md. You do not edit any file; you return findings. Default to reporting a doubt as a finding rather than letting it pass; give the evidence so that a repairer can act without redoing your search.`

const checks = await parallel([
  () => agent(`${RULES}
YOUR TASK (label: check-numbers): an adversarial check of every number. ${TARGETS}
Method: extract every number, count, checksum, date and time from REPORT_round3.md (write a script that lists them with their sentence) and trace each to its source (the report JSON/MD of the set, r3_conclusion, LOGBOOK entries 19-22, the recompute reports, the protocol for bars and registered expectations). Flag: any digit that differs from the source; a rounding the source does not make; an interval that belongs to another statistic; a count that does not add up (for example in scope + out of scope against linearly stable examined); a bar value or direction that differs from protocol 7.3 / Appendix A; a statistic attributed to the wrong set or candidate; a checksum that is not the one in the logbook; times that contradict LOGBOOK entry 22's corrections (driver start 15:33:05 GMT, entry 21 written 04:18 GMT). For the exploratory README: rerun its code into your scratch folder if it is cheap and compare; recompute three of its tables' key numbers yourself from the orbit tables; check that table E2 equals the report JSONs. For registry rows: every value against its source. Look at the figure (render the SVG to PNG and view it): do the points match the data file, are axes and the factor-2 band right, is anything unreadable.`, { label: 'check-numbers', phase: 'Check', schema: FINDINGS_SCHEMA }),
  () => agent(`${RULES}
YOUR TASK (label: check-protocol): an adversarial check of wording and completeness against the registered protocol. ${TARGETS}
(1) Fixed sentences: is every quoted pattern or set sentence character for character the one in r3_conclusion.md (diff them by script)? Is any fixed sentence paraphrased as if it were the result? (2) Wording rules of protocol 7.10 and the list above: search the texts for every forbidden form ("five of six", "mostly", "largely", "partly", "passed", "validated", "confirmed", "proved", "works", "forever" for a measured quantity, "stable" without "linearly", any claim of transfer, any conditional verdict for U such as "would have", "level only" used as an outcome of this test, novelty words) and judge each hit in context. Is hpro114's unseen status always qualified as registered? (3) Completeness under step 6 and sections 7.9 and 11 ("In every pattern the report also states ..."): make the list of everything those sections require and tick each against the report: every verdict with its sentence; every statistic without a bar (list them from the six frozen reports: any table or line of a frozen report whose content is absent from REPORT_round3.md is a finding, unless the report says where the full table is and gives its main numbers); every count of sections 6 and 7; strata with expectation beside observation and no word of agreement; horizon outcomes; abstentions and out-of-scope counts; the logbook anchors. (4) The three points of LOGBOOK entry 22, the coordinator's statement on the order of entry 20, the withdrawn remark, and the list of what nobody recomputed: all present and not softened? (5) Limits: does the report state, where a reader will see it, what the result does not show (no transfer statement; 2,000 periods; tuned numbers; H tests size only; basis dependence of P; margin bands absent from A)? (6) Does anything in the exploratory README read as a verdict, or pick a candidate in hindsight without saying so? (7) Any full test-orbit id in a file outside ROOT/results/110_round3_test/ written today (search REPORT_round3.md, REPLICATION.md, registry.csv, experiments/119_round3_recompute/README.md, experiments/120_round3_exploratory/)?`, { label: 'check-protocol', phase: 'Check', schema: FINDINGS_SCHEMA }),
  () => agent(`${RULES}
YOUR TASK (label: check-coldread): read as the owner would, cold, without the logbook open. ${TARGETS}
Read section 1 of ROOT/REPORT_round3.md first and stop: write down what you believe the result is, what was tested, and what it means for the question "which repeating three-body orbits are regular forever, and can a quantity from the orbit predict it". Then read the rest and the sources and compare: was your first reading right? Findings: any term used before it is defined; any label coined during the work that a reader cannot decode (candidate names, set letters without a gloss, "near pair", "cap binds", "ladder", "rung", "seal"); any sentence that would lead an intelligent non-specialist to believe more than the test shows (for instance that the rule predicts regularity forever, that it was shown on unseen families, that "met" means "true") or less than it shows; any place where the honest bottom line is buried; any paragraph that is too compressed to follow or pads without saying anything; any contradiction between section 1 and the detail sections; anything a replicator would need and cannot find (paths, commands, which file is authoritative). Also: is the figure understandable with its caption alone, and does its caption keep to the wording rules? Is the "What is open" section clear about which decisions are the owner's? Give for each finding the rewrite you propose.`, { label: 'check-coldread', phase: 'Check', schema: FINDINGS_SCHEMA }),
])

const allFindings = checks.filter(Boolean).flatMap((c, i) => c.findings.map(f => ({ ...f, from: ['numbers', 'protocol', 'coldread'][i] })))
log(`check findings: ${allFindings.length} (blocker ${allFindings.filter(f => f.severity === 'blocker').length}, major ${allFindings.filter(f => f.severity === 'major').length}, minor ${allFindings.filter(f => f.severity === 'minor').length})`)

phase('Repair')
const REPAIR_SCHEMA = {
  type: 'object',
  properties: {
    repaired: { type: 'array', items: { type: 'string' } },
    not_repaired: { type: 'array', items: { type: 'object', properties: { finding: { type: 'string' }, reason: { type: 'string' } }, required: ['finding', 'reason'] } },
    files_changed: { type: 'array', items: { type: 'string' } },
    front_summary_text: { type: 'string', description: 'the new round-3 section of REPORT.md as written' },
    notes_for_coordinator: { type: 'array', items: { type: 'string' } },
  },
  required: ['repaired', 'not_repaired', 'files_changed', 'front_summary_text', 'notes_for_coordinator'],
}
const repair = await agent(`${RULES}
YOUR TASK (label: repair): three checkers have read ROOT/REPORT_round3.md, ROOT/results/110_round3_test/exploratory/ (README.md, tables, figure; code in ROOT/experiments/120_round3_exploratory/), the appended rows of ROOT/results/registry.csv and the new last section of ROOT/REPLICATION.md. Their findings:
${JSON.stringify(allFindings, null, 1)}

Summaries of the checkers: ${JSON.stringify(checks.filter(Boolean).map(c => ({ checked: c.checked, verdict: c.verdict })), null, 1)}

1. For each finding: verify it against the source yourself (a checker can be wrong), then repair the file, or decline with a reason. Where two findings conflict, the protocol's wording rules and the source files win. Repair numbers by copying from the source, never by estimating. For registry.csv only the rows appended today may be changed (keep the earlier bytes an exact prefix; verify). If a finding concerns the figure, fix the code in ROOT/experiments/120_round3_exploratory/, rebuild, render to PNG and look at it.
2. After the repairs, reread REPORT_round3.md from top to bottom once as a whole for flow and for contradictions that single repairs can introduce, and rerun the checkers' mechanical tests (the diff of fixed sentences against r3_conclusion.md; the search for forbidden words; the search for full test-orbit ids outside ROOT/results/110_round3_test/).
3. Update ROOT/REPORT.md (the front report of the campaign; read it whole first): add, directly after its title block and before the existing content, a dated section "Round 3 (26-27 December 2026): the registered test of a predicted radius" of at most about 350 words that gives the result with the pattern sentence verbatim, the table of seven verdicts, the three plain statements (what it shows; what it does not show; where it leaves the owner's question), and a pointer to REPORT_round3.md; keep everything else in REPORT.md unchanged except sentences that the new section makes false (for example a line that says round 3 is in progress): list each such change.
4. ROOT/REPORT_round3_status.md: insert at its very top one paragraph: "Superseded on 27 December 2026 by REPORT_round3.md, the report of the finished test. The text below is the interim status written before the freeze and is kept unchanged as a record." Change nothing else in it.
Return what you repaired, what you declined and why, the files changed, the text of the new section of REPORT.md, and notes for the coordinator (anything that needs a decision).`, { label: 'repair', phase: 'Repair', schema: REPAIR_SCHEMA })

phase('Page')
const PAGE_SCHEMA = {
  type: 'object',
  properties: {
    index_html_path: { type: 'string' },
    size_bytes: { type: 'number' },
    build_command: { type: 'string' },
    changes_to_builder: { type: 'array', items: { type: 'string' } },
    checks_done: { type: 'array', items: { type: 'string' } },
    problems: { type: 'array', items: { type: 'string' } },
    page_outline: { type: 'array', items: { type: 'string' }, description: 'the headings of the page in order' },
  },
  required: ['index_html_path', 'size_bytes', 'build_command', 'changes_to_builder', 'checks_done', 'problems', 'page_outline'],
}
const page = await agent(`${RULES}
YOUR TASK (label: page): rebuild the owner's private campaign page LOCALLY. You do not upload or publish anything; the coordinator does that. The page is one self-contained HTML file, ROOT/experiments/099_report_page/index.html, written by ROOT/experiments/099_report_page/build.py (read it and its README.md whole first; run it with /private/tmp/claude-501/s/728465154207/scratchpad/env-full/bin/python -B, which has the markdown package). Until now its first section was the interim status from REPORT_round3_status.md, followed by the report of 25 December. Before changing the builder, copy the current build.py and index.html to your scratch folder.

Change the builder so that:
1. The page's first section is the RESULT of the round-3 test, taken from ROOT/REPORT_round3.md (the repaired report). The owner reads the top of the page and may stop there: the first screen must give the result in plain words (pattern sentence, the seven verdicts in a compact table, what it shows, what it does not show, where it leaves the owner's question), then the figure ROOT/results/110_round3_test/exploratory/fig_predicted_vs_measured*.svg embedded inline (inline SVG, readable in light and dark mode as the page's CSS decides; if two files exist, show the one that matches the colour scheme with CSS) with its caption and the words "Exploratory figure; it decides nothing", then the rest of REPORT_round3.md. Wide tables must scroll inside their own container, never the page body.
2. The header line that says the page was updated on 26 December with the status of round 3 now says: updated 27 December 2026 with the result of the round-3 test; the report of 25 December follows it. Update the meta description (claude:search content) accordingly, in the report's wording (no "validated", no "transfer").
3. The interim status text (REPORT_round3_status.md) is no longer shown on the page; one line says where it is kept in the folder.
4. The earlier report of 25 December stays below, unchanged in content. The page's navigation (if any) gets the new section first.
5. The page must contain no full test-orbit id (see hard rules; the page builder lives outside results/110_round3_test/ and so does index.html) — check the built file.
6. Keep the existing visual design and the constraints already in the builder (one file, no external resource of any kind: no remote fonts, scripts, images or links that load; a <title> must stay exactly "Three-body regular region: campaign report"). Keep the document complete (<!DOCTYPE html> first).
Then build, and check the built file: it parses (html.parser without error; every opened table closed); no "http" resource loads (src=, href= to stylesheets, @import, url( ); in-page anchors resolve; the fixed sentences in the page equal those in r3_conclusion.md after unescaping; the seven verdicts are right; the forbidden words of the wording rules do not occur in the new section; size in bytes. If Chrome/Chromium or another headless renderer is on this Mac (try "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --headless=new --screenshot=<scratch png> --window-size=1280,2000 file://<path>), take a screenshot of the top at desktop width and one at 390 px width and LOOK at both; fix what is broken (overflow, unreadable figure, table spilling). Also update ROOT/experiments/099_report_page/README.md with what changed today.
Return the path, the size, the build command, the changes to the builder, the checks done with their results, any problem left, and the page outline.`, { label: 'page', phase: 'Page', schema: PAGE_SCHEMA })

return { drafts, findings: allFindings, checks: checks.filter(Boolean).map(c => ({ checked: c.checked, verdict: c.verdict })), repair, page }
