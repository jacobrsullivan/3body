export const meta = {
  name: 'rf-influence-round4-status-page-2',
  description: 'Rewrite the round-4 status for the owner after the pilots (lock registered, horseshoe gate not met, pilots of N2 and N3 ended), put it first on the owner page, fact-check, repair, rebuild',
  phases: [
    { title: 'Write', detail: 'status document and page build' },
    { title: 'Check', detail: 'numbers against the record; wording and readability' },
    { title: 'Repair', detail: 'apply findings, rebuild, screenshots' },
  ],
}

const ROOT = '/Users/bob/Developer/3body/wp1-wp4-demo-v1/investigations/rf-influence-v1'
const SCR = '/private/tmp/claude-501/s/728465154207/scratchpad/r4status2'

const COMMON = (label) => `
You are one agent of a research campaign on the planar three-body problem. Your label: ${label}.
Campaign folder ROOT = ${ROOT}. Run NO git command. Python for campaign code: ROOT/.env/bin/python -B with PYTHONDONTWRITEBYTECODE=1. The page builder needs /private/tmp/claude-501/s/728465154207/scratchpad/env-full/bin/python (read experiments/099_report_page/README.md). Scratch folder: ${SCR}/${label}/ (create it). At most 2 processes; other runs share the machine.
HARD RULES:
1. Read-only everywhere except the files your task says you own. Never edit LOGBOOK.md, PREPILOT_LOCK_ROUND4.* (the lock is REGISTERED; its covered files must not change by one byte), notes/19_round4_design.md, REPORT.md, REPORT_round3.md, REPORT_round4_status.md (the earlier status of 17:57 GMT, kept as it is), any file on ROUND3_FREEZE_MANIFEST.txt, anything under results/110_round3_test/, anything under experiments/131 to 138 or their results. Never run a pilot script, a neighbour integration or a prediction; never start anything under experiments/133_round4_pilot or experiments/137_round4_test. Under results/133_round4_pilot/pilot/ you may READ only these files: N1/GATE_RESULT.md, N1/gate_result.json, LADDER_RESULT.md, ladder_result.json, COST_RESULT.md, cost_result.json, N2/prediction_dryrun_summary.json, N3/prediction_dryrun_summary.json, and the *.start.txt files of _starts/. Compute nothing from pilot records. Never open data/*/sealed/.
2. WORDING: plain declarative English; "regular over 2,000 periods", never "forever" for a measured quantity (the owner's question is about "regular forever": say plainly that nothing measured shows it); "linearly stable" / "linearly unstable", never bare "stable"; no "proves", "validated", "confirmed", "works"; no novelty or discovery words; no "mostly", "largely", "partly"; "met its registered bars"; never "published" for the page (say "created" or "updated"). No claim about round 4's outcome: no radius has been predicted for, and nothing has been compared on, any round-4 orbit; the pilots measured neighbours blind on orbits that belong to no test list. Nothing is said about the horseshoe family beyond the registered sentence (the gate is not met; the set is not run).
3. Report faithfully what you did and what you did not check.
`

const RESULT = {
  type: 'object',
  properties: {
    summary: { type: 'string' },
    files_written: { type: 'array', items: { type: 'string' } },
    checks: { type: 'array', items: { type: 'string' } },
    open_points: { type: 'array', items: { type: 'string' } },
  },
  required: ['summary', 'files_written', 'checks', 'open_points'],
}

phase('Write')
const writer = await agent(COMMON('status2-writer') + `
YOUR TASK: write the round-4 status for the owner of the project as it stands after the pilots, and put it first on the owner page in the place of the earlier interim status. You own ROOT/REPORT_round4_status_pilots.md (new), ROOT/experiments/099_report_page/build.py, its README.md and the built ROOT/experiments/099_report_page/index.html. The earlier status file ROOT/REPORT_round4_status.md stays on disk unchanged (its checksum stands in the logbook); the page no longer shows it.

THE READER is the owner: intelligent, not a specialist in celestial mechanics or statistics, reading on a screen, switching in from other work. They asked earlier for sections to be "more understandable", and they asked for this update "when the pilots finish". They know the campaign's question (find a symbolic quantity that predicts which three-body orbits stay regular forever), saw the round-3 result on this page and saw the earlier round-4 status (read it: ROOT/REPORT_round4_status.md; keep its terms and glosses where they still fit, so the page reads as an update and not as a new document). Lead with what happened: what is new since the last status must be in the first screen. Define every term at first use in a few plain words (or avoid it). Full sentences, short paragraphs, small tables only for facts that are a list. No internal labels without a gloss. 900 to 1,400 words for the status itself.

SOURCES (read them; every number in the status must be traceable to one of them, and you return the source of each number): ROOT/LOGBOOK.md entries 24 to 31 (the coordinator's record; entries 29, 30 and 31 are today's and are the heart of this update; where sources differ, the latest logbook entry governs); the pilot result files named in rule 1; ROOT/PREPILOT_LOCK_ROUND4.md sections 6, 8.3, 9, 10 (the registered lock); ROOT/REPORT_round4_status.md (the earlier status); results/134_round4_sims/SUMMARY.md (simulations S1 to S8, run on development data, under adversarial review: report at most the T3 band and say "under review"); experiments/137_round4_test/README.md (the test pipeline); REPORT_round3.md section 1; the current build.py.

THE STATE TO REPORT (27 December 2026, about 20:35 GMT; check each point against the sources and correct me where a source says otherwise):
- The lock is registered (entry 29, 19:29 GMT) after six files; an independent check of the last rebuild found no blocker and no major point. From that moment the rules of the test could not be shaped by a pilot outcome.
- THE MAIN NEWS: the horseshoe gate was not met (entry 30). The gate was a check, fixed in the lock, of whether the frozen outcome label and run settings can be used on horseshoe orbits; it was run on two orbits (768 neighbours). Four of its five criteria held (no missing fields, no run at the step limit, no neighbour failing the energy condition alone, no label change at a tighter integrator tolerance). One failed: the label samples a quantity 16 times per period; on these orbits the light bodies go round 33 and 47 times per period; with dense sampling 19 of 768 neighbours get a different word (limit: fewer than 16, i.e. at most 2 %). All 19 are on one of the two orbits and all go one way (the frozen label says not regular, the densely sampled one says regular). The consequence was fixed before the run: the horseshoe set is not run; nothing is said about the horseshoe family; no part of the label, scope or bars changes. Explain in two or three plain sentences why the coordinator does not simply repair the label and go on: changing the measure after seeing data is what the lock exists to prevent; the same label measures every other set. Say what this costs: one of the two not-seen families is gone, so the strongest statement round 4 can now reach is transfer "on one family only" (the quasi-satellite set); say that plainly and early.
- The pilots of the quasi-satellite set (N2) and the resonant set (N3) ended (entry 31): every planned run has a usable record (7,680 + 1,920 and 6,912 + 1,728); all 16 + 16 in-scope pilot orbits have a measured radius inside the measuring range (none censored); the re-check at tighter tolerance changed no label; the test ladders are 11 rungs (N2) and 14 rungs (N3); the cost projection of the test is 80.1 CPU hours, about 9.5 hours of wall time, no cut triggered (the earlier plan of about 193 to 196 assumed the horseshoe set); the prediction code ran on the pilot orbits in a dry run that discards every radius, with no error. What the pilots do not show: anything about either form of the rule.
- One pilot count that the owner should know because it bears on the negative control: of the four linearly unstable pilot orbits three had no distance with half or more of the neighbours regular, one (quasi-satellite type) had 5 of 24 such distances. Bar W is unchanged and is "not testable" on N2 as registered. (Entry 31 words this; use its words; it decides nothing.)
- The sets that will now be run: N2 (64 scored), N3 (64), K (32), U4 (32); the horizon part: 24 orbits each of N2 and N3 to 32,000 periods; none of the horseshoe set.
- The second-code point that the earlier status called undecided is decided (entry 28, decision 4): recorded as a limit; the library's status decides; orbits where the two codes differ in status are flagged. Tolerances unchanged.
- The test pipeline is built and was rehearsed end to end on development orbits; the registered simulations were run on development data (the band for the words "ahead"/"behind" came out at 0.06 and the words are kept; under review); three adversarial reviews of the pipeline are in progress (two returned with no blocker), then a repair.
- What comes next, in order: pipeline repair; protocol; adversarial reviews; audit; pre-freeze check; freeze (checksums in the logbook); the test (about 9.5 hours of wall time by the projection); independent recomputation; report. The freeze is not before the morning of 28 December GMT and not before the pre-freeze check says ready. Give no date for the result beyond what the logbook supports.
- What stays with the owner (unchanged): any opening of sealed catalogue data (two openings remain, none planned); commit or push of the campaign to the public repository; the independent human literature review, without which no claim of novelty is made. Add one new item as a possible later decision, clearly not started: a separate later study of horseshoe orbits with a label sampled densely enough would be new work outside round 4 (round 4 is the last round of this campaign); it is the owner's to ask for.
- Limits to say plainly: nothing measured in any round shows "regular forever"; round 4 measures 2,000 periods, with a sample to 32,000; the selection of test orbits is known before the freeze (labels are stored per candidate), though no radius is; one machine; pilots are 16 neighbours per distance on 16 orbits per family.

DO:
1. Write ROOT/REPORT_round4_status_pilots.md: title, a line "Status of 27 December 2026, HH:MM GMT. Interim: the pilots have ended; no test has been run and no prediction has been compared with a measurement on any round-4 orbit.", then the status. Sections along the lines of: What is new; The horseshoe gate, and why the set is not run; What the pilots of the other two sets showed; What round 4 can still say; What is fixed in advance (short: sets now run, two forms, four bars, as before); What happens next; What stays your decision; Limits.
2. Change build.py so that the page shows THIS status as its first part (in the place where the earlier interim status stood), under a heading that makes its interim nature unmistakable, with the round-3 result and everything else unchanged below it; navigation updated; the builder's guards keep passing and its round-4 checks are updated for the new file (present, first, carries the interim line, no forbidden word, word bound). Do not restyle the page. The bytes of the page from the round-3 part to the end should not change (compare with the current index.html before you rebuild; keep a copy of it in your scratch folder first).
3. Build index.html, run every check of the builder, take screenshots of the top of the page (desktop and narrow, light and dark) into your scratch folder as the earlier page work did (see /private/tmp/claude-501/s/728465154207/scratchpad/r4status/ for how), look at them, and fix what is broken (overflow, clipped tables, unreadable contrast).
4. Return: the path and SHA-256 of REPORT_round4_status_pilots.md and index.html, the size of index.html, the check counts, the screenshot paths, and a list "number -> source (file, section or entry)" for every number in the status.`, { label: 'status2-writer', phase: 'Write', schema: RESULT })

phase('Check')
const FINDINGS = {
  type: 'object',
  properties: {
    summary: { type: 'string' },
    findings: {
      type: 'array',
      items: {
        type: 'object',
        properties: {
          severity: { type: 'string', enum: ['wrong', 'misleading', 'unclear', 'minor'] },
          where: { type: 'string' },
          what: { type: 'string' },
          evidence: { type: 'string' },
          proposed_text: { type: 'string' },
        },
        required: ['severity', 'where', 'what', 'evidence', 'proposed_text'],
      },
    },
  },
  required: ['summary', 'findings'],
}
const LENSES = [
  { key: 'facts', text: 'FACTS. Check every number, count, time, name and causal statement of ROOT/REPORT_round4_status_pilots.md against the record: LOGBOOK.md entries 24 to 31 (and any later entry: if a later entry exists, the status may be out of date; say exactly where), the pilot result files that rule 1 lets you read, PREPILOT_LOCK_ROUND4.md (sections 6, 8.3, 9, 10), results/134_round4_sims/SUMMARY.md, REPORT_round3.md section 1. A statement with no source is a finding. Check in particular the account of the gate (what criterion b counts, the limit, the direction of the 19, the registered consequence) word by word against lock section 8.3 and entry 30, and that nothing is said about the horseshoe family beyond the registered consequence. Also check that the built page experiments/099_report_page/index.html shows the same text as the status file, that the earlier interim status is no longer shown, and that the page from the round-3 part to the end is unchanged (the writer kept a copy of the earlier index.html in its scratch folder).' },
  { key: 'overclaim-and-reader', text: 'OVERCLAIM AND THE READER. Read ROOT/REPORT_round4_status_pilots.md as the owner would: a clever reader who is not a specialist and who was not in the work, who read the earlier status (ROOT/REPORT_round4_status.md) some hours ago. (a) Any sentence that says or implies more than was done or measured (an outcome of round 4, transfer, "regular forever", novelty, an unsupported date, a statement about the horseshoe family, a pilot count read as evidence for or against the rule), any forbidden word of the wording rule, any place where a preparation step reads like a result. (b) Any term used without a plain gloss, any internal label, any sentence the reader would have to read twice, any paragraph that buries what matters; say what the reader would wrongly conclude. (c) Is the first screen enough to know what is new (lock registered, horseshoe set not run and what that costs, pilots of the other two sets ended, test not yet run) and what is theirs to decide? Does the reader understand WHY the horseshoe set is not run and why the label is not simply repaired, without feeling either reassured or alarmed beyond the facts? Give exact replacement text for each finding.' },
]
const checks = await parallel(LENSES.map(l => () => agent(COMMON('status2-check-' + l.key) + `
YOUR TASK: adversarial check of the round-4 status before the owner page is updated. You edit nothing in the campaign folder. Your lens: ${l.text}
The writer reports: ${JSON.stringify(writer)}
Severity: "wrong" = a false statement or number; "misleading" = true words that leave a false impression; "unclear" = the owner would not understand or would misread; "minor" = the rest.`, { label: 'status2-check-' + l.key, phase: 'Check', schema: FINDINGS })))
const all = checks.filter(Boolean).flatMap((c, i) => c.findings.map(f => ({ lens: LENSES[i].key, ...f })))
log('status findings: ' + all.length)

phase('Repair')
const repair = await agent(COMMON('status2-repair') + `
YOUR TASK: repair the round-4 status and the owner page after two checks. You own ROOT/REPORT_round4_status_pilots.md, ROOT/experiments/099_report_page/build.py, its README.md and index.html.
The writer reports: ${JSON.stringify(writer)}
Findings: ${JSON.stringify(all)}
Verify each finding against the record yourself (a finding can be wrong; LOGBOOK.md governs, latest entry first). Repair every "wrong" and "misleading" one, and each "unclear" one unless the repair would add length without adding understanding; say for each what you did or why you declined. Keep the status within about 1,400 words (the builder's bound). Then set the status line's time to the present GMT time, rebuild index.html with the page builder, run all its checks, check again that the page from the round-3 part to the end equals the earlier page byte for byte, take the four screenshots again (desktop and narrow, light and dark, top of page) and look at them. Return per finding what you did; the paths and SHA-256 of REPORT_round4_status_pilots.md and index.html; the size of index.html in bytes; the check counts; the screenshot paths; and the first 150 words of the status as it now reads.`, { label: 'status2-repair', phase: 'Repair', schema: RESULT })

return { writer, findings: all, repair }
