export const meta = {
  name: 'rf-influence-round4-status-page',
  description: 'Write the round-4 status for the owner, put it first on the owner page, fact-check it against the logbook and files, repair, rebuild',
  phases: [
    { title: 'Write', detail: 'status document and page build' },
    { title: 'Check', detail: 'numbers against the record; wording and readability' },
    { title: 'Repair', detail: 'apply findings, rebuild, screenshots' },
  ],
}

const ROOT = '/Users/bob/Developer/3body/wp1-wp4-demo-v1/investigations/rf-influence-v1'
const SCR = '/private/tmp/claude-501/s/728465154207/scratchpad/r4status'

const COMMON = (label) => `
You are one agent of a research campaign on the planar three-body problem. Your label: ${label}.
Campaign folder ROOT = ${ROOT}. Run NO git command. Python for campaign code: ROOT/.env/bin/python -B with PYTHONDONTWRITEBYTECODE=1. The page builder needs /private/tmp/claude-501/s/728465154207/scratchpad/env-full/bin/python (read experiments/099_report_page/README.md). Scratch folder: ${SCR}/${label}/ (create it). At most 2 processes; other runs share the machine.
HARD RULES:
1. Read-only everywhere except the files your task says you own. Never edit LOGBOOK.md, PREPILOT_LOCK_ROUND4.*, notes/19_round4_design.md, REPORT.md, REPORT_round3.md, any file on ROUND3_FREEZE_MANIFEST.txt, anything under results/110_round3_test/, experiments/131 to 137 or their results. Never run a pilot, a neighbour integration or a prediction. Never read anything under results/133_round4_pilot/pilot/ (if it exists). Never open data/*/sealed/.
2. WORDING: plain declarative English; "regular over 2,000 periods", never "forever" for a measured quantity (the owner's question is about "regular forever": say plainly that nothing measured shows it); "linearly stable" / "linearly unstable", never bare "stable"; no "proves", "validated", "confirmed", "works"; no novelty or discovery words; no "mostly", "largely", "partly"; "met its registered bars"; never "published" for the page (say "created" or "updated"). No claim about round 4's outcome: nothing has been measured on a round-4 test family.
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
const writer = await agent(COMMON('status-writer') + `
YOUR TASK: write the round-4 status for the owner of the project and put it first on the owner page. You own ROOT/REPORT_round4_status.md (new), ROOT/experiments/099_report_page/build.py, its README.md and the built ROOT/experiments/099_report_page/index.html.

THE READER is the owner: intelligent, not a specialist in celestial mechanics or statistics, reading on a screen, switching in from other work. They asked earlier for sections to be "more understandable". They know the campaign's question (find a symbolic quantity that predicts which three-body orbits stay regular forever) and saw the round-3 result on this page. Lead with where things stand. Define every term at first use in a few plain words (or avoid it). Full sentences, short paragraphs, small tables only for facts that are a list. No internal labels without a gloss (say "the co-orbital horseshoe set (N1)" once, then a plain name). 900 to 1,400 words for the status itself.

SOURCES (read them; every number in the status must be traceable to one of them, and you return the source of each number): ROOT/LOGBOOK.md entries 24, 25, 26, 27 (the coordinator's record; where sources differ, the latest logbook entry governs); ROOT/notes/19_round4_design.md; ROOT/PREPILOT_LOCK_ROUND4.md (a lock that is being rebuilt today and is NOT registered); results/131_round4_families/COUNTS.md; results/134_round4_sims/S9_W_development/REPORT.md; results/136_round4_second_code/compare/REPORT_round2.md; experiments/133_round4_pilot/README.md; REPORT_round3.md section 1 for the round-3 result; REPORT_round3_status.md and the current build.py for how an interim status was shown before.

THE STATE TO REPORT (as of 27 December 2026, about 16:00 GMT; check each point against the sources and correct me where a source says otherwise):
- Round 4 is the fourth and last round. It asks whether the rule of round 3 carries to families of orbits of a new kind, with a radius now fixed by a written text, and with some orbits followed 16 times longer.
- Nothing has been measured on any round-4 test family yet. The design, the orbit lists, the rule text, an independent second code and the pilot code exist; the checksum lock that must precede the first pilot measurement has been rebuilt three times after checks found open points and is being rebuilt a last time now; the test pipeline is being built.
- What is fixed: the sets (two families not seen before: co-orbital horseshoe orbits and co-orbital orbits of the quasi-satellite type; one set of planetary-type resonant orbits run as an extrapolation of round 3's unseen family; two small controls); two forms of the rule treated alike (the round-3 form, and a revised form that leaves out a class of resonance lines that round-3 data suggested in hindsight cannot drive instability; say "suggested in hindsight", not more); the bars in plain words (size, order, comparison with a fit of the family's own parameters, a negative control on linearly unstable orbits); the horizon part (56 orbits followed past 2,000 periods, 48 of them to 32,000).
- What the preparation showed so far (development data and counts only): the independent second code agrees with the library to 3.5e-06 for both forms on 855 development orbits and 24 stand-ins (limit: same integrator package); list sizes and how many candidates are in scope; the horseshoe list is a selection by numerical closure (63 of 267 built candidates do not close); on light-mass stand-ins the cap term is 20 to 40 times below both base radii, so the two forms may be one number on the horseshoe set; in the record of rounds 1 to 3 no linearly unstable orbit with a multiplier of 1.1 or more kept a regular rung, weakly unstable ones sometimes did; the development horizon run of 16 orbits to 32,000 periods showed the measured radius shrinking slightly (median -0.017 in log10, none growing).
- Decisions that made claims harder (entries 26, 27): the order test for narrow sets was dropped; the word "ahead" got a stricter null; an orbit whose radius falls out of its planned range in the long runs enters as a bound; the horseshoe gate's energy criterion now equals the label's own limit; no condition can void a set the way round 3's unseen set was voided.
- What comes next, in order: register the lock; two-orbit horseshoe gate; pilots (16 in-scope orbits per new family) that set the measuring ladders and the cost; protocol, adversarial reviews, audit, freeze; the test (about 20 hours of machine time by the plan's estimate, not measured on horseshoe orbits); independent recomputation; report. Target for the freeze: the morning of 28 December GMT, not before the pre-freeze check says ready. Give no date for the result beyond what the logbook supports.
- What stays with the owner: any opening of sealed catalogue data (two openings remain, none planned); commit or push of the campaign to the public repository; the independent human literature review, without which no claim of novelty is made.
- Limits to say plainly: nothing measured in any round shows "regular forever"; round 4 measures 2,000 periods, with a sample to 32,000; the selection of test orbits is known before the freeze (labels are stored per candidate), though no radius is; one machine.

DO:
1. Write ROOT/REPORT_round4_status.md: title, a line "Status of 27 December 2026, HH:MM GMT. Interim: nothing has been measured on a round-4 test family.", then the status. Sections along the lines of: Where things stand; What round 4 tests; What is fixed in advance; What the preparation has shown; What changed since the plan, and why; What happens next; What stays your decision; Limits.
2. Change build.py so that the page shows this status as its FIRST part, above the round-3 result, under a heading that makes its interim nature unmistakable, with the round-3 result and everything else unchanged below it; navigation updated; the builder's guards (no remote resource, light and dark, the existing checks) keep passing and gain checks for the new part (present, first, carries the interim line, no forbidden word). Do not restyle the page.
3. Build index.html, run every check of the builder, take screenshots of the top of the page (desktop and narrow, light and dark) into your scratch folder as the earlier page work did, look at them, and fix what is broken (overflow, clipped tables, unreadable contrast).
4. Return: the path and SHA-256 of REPORT_round4_status.md and index.html, the size of index.html, the check counts, the screenshot paths, and a list "number -> source (file, section or entry)" for every number in the status.`, { label: 'status-writer', phase: 'Write', schema: RESULT })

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
  { key: 'facts', text: 'FACTS. Check every number, count, date, name and causal statement of ROOT/REPORT_round4_status.md against the record: LOGBOOK.md entries 24 to 27 (and any later entry: if a later entry exists, the status may be out of date; say exactly where), results/131_round4_families/COUNTS.md and counts.json, results/136_round4_second_code/compare/REPORT_round2.md, results/134_round4_sims/S9_W_development/REPORT.md, notes/19_round4_design.md, PREPILOT_LOCK_ROUND4.md, REPORT_round3.md section 1. Recompute what can be recomputed with a short script. A statement with no source is a finding. Also check that the built page experiments/099_report_page/index.html shows the same text as the status file and that the round-3 part below it is unchanged in content (compare with the text of REPORT_round3.md section 1).' },
  { key: 'overclaim-and-reader', text: 'OVERCLAIM AND THE READER. Read ROOT/REPORT_round4_status.md as the owner would: a clever reader who is not a specialist and who was not in the work. (a) Any sentence that says or implies more than was done or measured (an outcome of round 4, transfer, "regular forever", novelty, a date that is not supported), any forbidden word of the wording rule, any place where a preparation step reads like a result. (b) Any term used without a plain gloss, any internal label, any sentence the reader would have to read twice, any paragraph that buries what matters; say what the reader would wrongly conclude. (c) Is the first screen enough to know where things stand and what is theirs to decide? Give exact replacement text for each finding.' },
]
const checks = await parallel(LENSES.map(l => () => agent(COMMON('check-' + l.key) + `
YOUR TASK: adversarial check of the round-4 status before the owner page is updated. You edit nothing in the campaign folder. Your lens: ${l.text}
The writer reports: ${JSON.stringify(writer)}
Severity: "wrong" = a false statement or number; "misleading" = true words that leave a false impression; "unclear" = the owner would not understand or would misread; "minor" = the rest.`, { label: 'check-' + l.key, phase: 'Check', schema: FINDINGS })))
const all = checks.filter(Boolean).flatMap((c, i) => c.findings.map(f => ({ lens: LENSES[i].key, ...f })))
log('status findings: ' + all.length)

phase('Repair')
const repair = await agent(COMMON('status-repair') + `
YOUR TASK: repair the round-4 status and the owner page after two checks. You own ROOT/REPORT_round4_status.md, ROOT/experiments/099_report_page/build.py, its README.md and index.html.
The writer reports: ${JSON.stringify(writer)}
Findings: ${JSON.stringify(all)}
Verify each finding against the record yourself (a finding can be wrong; LOGBOOK.md governs, latest entry first). Repair every "wrong" and "misleading" one, and each "unclear" one unless the repair would add length without adding understanding; say for each what you did or why you declined. Keep the status within about 1,400 words. Then set the status line's time to the present GMT time, rebuild index.html with the page builder, run all its checks, take the four screenshots again (desktop and narrow, light and dark, top of page) and look at them. Return per finding what you did; the paths and SHA-256 of REPORT_round4_status.md and index.html; the size of index.html in bytes; the check counts; the screenshot paths; and the first 150 words of the status as it now reads.`, { label: 'status-repair', phase: 'Repair', schema: RESULT })

return { writer, findings: all, repair }
