export const meta = {
  name: 'rf-influence-report-part-a',
  description: 'Draft the development-phase part of the campaign report and the replication guide, fact-check every number against the result files, and correct',
  phases: [
    { title: 'Draft', detail: 'write REPORT_part_A.md and REPLICATION.md from the experiment folders' },
    { title: 'Check', detail: 'independent check of every number and citation in the draft' },
    { title: 'Correct', detail: 'apply the corrections' },
  ],
}
const ROOT = '/Users/bob/Developer/3body/wp1-wp4-demo-v1/investigations/rf-influence-v1'
const RULES = `
CONTEXT. Research campaign in ${ROOT} (read CHARTER.md, PROTOCOL.md, LOGBOOK.md first; then the README.md of every folder under experiments/, and the notes in notes/). Units G = 1.
HARD RULES. (1) Do NOT read anything under ${ROOT}/results/080_lockbox/ (a sealed-data run is in progress there; its results are not part of this task) and do not load any lock-box subset or set RFI_UNSEAL_LOCKBOX. You may read ${ROOT}/results/080_lockbox_smoke/ (development data). (2) Write only the files your task names. Do not touch git, src/, data/, PROTOCOL.md, LOGBOOK.md, CHARTER.md. (3) Every number you write must be copied from a file in the folder, with that file's path beside it (as a path in a "Source" column, footnote or parenthesis); if two files disagree, say so and use the one produced by the script, not the prose. Never invent a number or a citation; literature citations may be taken only from the notes and READMEs, with the evidence tag they carry there. (4) Wording rules of PROTOCOL.md section 8: no "proves", no "forever" for measured quantities, no unqualified "stable" (say "linearly stable" and so on), no novelty words ("new", "first", "discovered", "novel"). (5) Style: plain English for an intelligent reader who is not a specialist; define every technical term at first use; short paragraphs; tables for comparisons; state limits next to each result; no padding.
`
const SCHEMA = {
  type: 'object',
  properties: {
    status: { type: 'string', enum: ['complete', 'partial', 'failed'] },
    headline: { type: 'string' },
    files_written: { type: 'array', items: { type: 'string' } },
    issues: { type: 'array', items: { type: 'string' }, description: 'for the checker: every error found, with location, the wrong text, the right value and the file that shows it; for writers: open problems' },
  },
  required: ['status', 'headline', 'files_written', 'issues'],
}
phase('Draft')
const draft = await agent(`${RULES}
TASK: write two documents.
(A) ${ROOT}/REPORT_part_A.md: the development-phase part of the campaign report, for future researchers who want to understand and replicate the work. It must stand on its own. Sections, in this order:
 1. "Question and approach": the owner's goal (quote it from CHARTER.md), why it had to be replaced by bounded hypotheses (red-team review), the four hypotheses and the outcomes O1 and O3 as PROTOCOL.md defines them, and the data tiers. One page.
 2. "What the influence is": the tidal matrix along the orbit; Hill's matrix built from its Fourier table; the software check that the two routes agree (numbers from experiments 000, 004, 020); Routh's criterion derived exactly as the simplest case (experiment 002); the time-averaged field repels (the logbook statement AND its correction from experiment 020: how many orbits, which exceptions). State plainly that with every harmonic kept this is a second way of computing the same multipliers, not a prediction.
 3. "Can the table be shortened?" (H-compress, development evidence, experiment 020): how many harmonics the verdict needs, by subset; the clock; the conclusion and its limits.
 4. "Labels": labeller A, the audit against published multipliers (experiment 010), the failure of the first rule (281 of 971) and its cause, labeller B (experiment 011), what "marginal" means and how common marginal orbits are, the Krein-signature caveat.
 5. "Stability boundaries in the masses" (experiments 030, 031, 032, 040): the anchor surrogate and its limits; the search for a compact formula and its negative result; the two mechanisms (fold, period doubling); published triple criteria on these orbits; the continuation tool, how far the development family extends, and the figure-eight's mass interval against the literature values.
 6. "Measuring regular motion around an orbit" (experiment 050): the definition of the measurement, controls, both outcomes, the Lagrange orbit that is linearly unstable with regular-looking neighbours, sensitivity to the horizon and to the drift test.
 7. "Twist and graded scores" (experiments 060, 061): what the twist is, validation against published values, the scores S0 to S5, the degenerate-twist curve in the development family, the twist for the 971 published orbits.
 8. "Pilot of the main test" (experiments 070, 071, and the re-analysis in 080's README section 6): the results under both labels, what the verifier confirmed and corrected, and the design changes that followed (PROTOCOL.md and logbook entry 6).
 9. "Canonical forms, duplicates and families" (experiment 012): counts, rules, unresolved cases.
 10. "Limits of the development phase": what is not rigorous, what was not run, known weak points.
Each section: a two-or-three sentence summary first, then tables with a Source column, then limits. Target length 3,500 to 5,000 words.
(B) ${ROOT}/REPLICATION.md: a step-by-step guide to reproduce everything from an empty machine: environment (env/), fetching each catalogue (the scripts in data/*/, with what is and is not redistributable according to each PROVENANCE.md), the test suite, then every experiment in order with its command, expected runtime and the output file to compare, taken from each experiment's README. Include a table "experiment -> claim it supports -> command -> output". Note the things a replicator must know (shared-machine timing, double precision limits, the neighbour draw being reproducible only from stored reference states, the sealed-data rules). Do not describe results of the sealed-data run.
Return the structured summary.`, { label: 'draft:report-A', phase: 'Draft', schema: SCHEMA, agentType: 'general-purpose' })

phase('Check')
const check = await agent(`${RULES}
TASK: FACT-CHECK ${ROOT}/REPORT_part_A.md and ${ROOT}/REPLICATION.md. You did not write them; assume they contain errors. For EVERY number, count, percentage, file path, command and citation in both documents: open the cited source file (prefer the machine-written JSON/CSV/Markdown tables under results/ over README prose; where practical recompute the number from the JSONL with a short script) and compare. Also check: (a) that no statement is stronger than its source (for example "all" where the source says "all sampled", a development result presented as a test result, missing limits); (b) wording rules (no "proves", "forever" for measured quantities, unqualified "stable", novelty words); (c) that the sealed-data rule was respected (nothing from results/080_lockbox/ may appear); (d) that every command in REPLICATION.md exists as a file and matches the README it came from (run cheap ones that take under a minute, for example the test suite with ".env/bin/python -m pytest tests -q -p no:cacheprovider", to confirm they work; do not run long jobs). Write your findings to ${ROOT}/notes/05_report_part_A_factcheck.md as a table: location (document, section, sentence or table cell), what it says, what the source says, source path, verdict (OK / WRONG / UNSUPPORTED / OVERSTATED / WORDING), exact replacement text. Count how many items you checked. Do not edit the two documents. Return the structured summary with every non-OK item in issues.`, { label: 'check:report-A', phase: 'Check', schema: SCHEMA, agentType: 'general-purpose' })

phase('Correct')
const fix = await agent(`${RULES}
TASK: apply the corrections listed in ${ROOT}/notes/05_report_part_A_factcheck.md to ${ROOT}/REPORT_part_A.md and ${ROOT}/REPLICATION.md. For every non-OK item: open the source file yourself, confirm which side is right (the checker can be wrong too), then edit the document. If you disagree with the checker on an item, leave the text, and append a line to the fact-check note under a heading "Corrector's dissent" with your evidence. Afterwards re-read both documents once for consistency (numbers that appear twice must agree) and for the wording rules. Return the structured summary listing each change made and each dissent.`, { label: 'correct:report-A', phase: 'Correct', schema: SCHEMA, agentType: 'general-purpose' })
return { draft, check, fix }
