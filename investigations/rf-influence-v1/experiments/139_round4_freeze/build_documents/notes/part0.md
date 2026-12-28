# Round 4: the notes of the freeze. Every difference between the registered pre-pilot lock and the frozen test, each with its reason

**What this file is, and the first difference.** The registered pre-pilot lock of round 4 says in its section 0: ⟦The freeze manifest of round 4 will list every difference between this file and the frozen test, each with its reason (entry 25, decision 7); a difference that the manifest does not list is a deviation.⟧ The manifest itself holds checksum lines only, because the freeze guard of the test pipeline refuses a manifest that holds any other line. **This file therefore carries the list and the reasons, and it is itself a line of the manifest** (`LOGBOOK.md` entry 33, decision 12, point D4; row D4 of section 2.3). That is a difference from the lock's letter, and it is said here before any other.

**Status when this file was written.** Written on 27 December 2026 between 23:00 and 23:30 GMT (the clock of the machine) for the campaign `investigations/rf-influence-v1`, in the DEVELOPMENT PHASE of round 4, after the pilots and before the round-4 freeze. The freeze had not been made: `ROUND4_FREEZE_MANIFEST.txt` and `results/137_round4_test/test_run/` did not exist. `PROTOCOL_ROUND4.md` did not exist at 23:00 GMT, when the work on this file began; another agent wrote it during the same half hour (it stood on disk at 23:24 GMT), and it was not read for this file; it was searched once for the name of this file. **Nothing in this file is a test result.** No neighbour of a test orbit had been integrated and no candidate or predicted radius of an orbit of a round-4 test family existed, as far as the files and the audit of entry 33 show. The file becomes binding when the freeze manifest lists its SHA-256 and the SHA-256 of that manifest is registered in `LOGBOOK.md`.

**Who wrote it.** An AI research agent (task label `notes-writer`, workflow `wf_a931615a-650`), on the instruction of the coordinator of the campaign, which is another AI (Claude) and directs the AI research agents. The file decides nothing: every decision in it is a rule of the lock or a decision of a logbook entry, and the entry is named. Not reviewed by a mathematician or a statistician.

**The repair of 27 to 28 December 2026** (23:48 GMT to the time of the last build; this file calls it the repair of 28 December). Four AI agents reviewed `PROTOCOL_ROUND4.md`, this file, the config and the fixed readings (protocol against lock; protocol against code; a cold reader; config and readings: 52 findings, no blocker). A further AI agent (task label `freeze-repair`) then corrected both documents, two texts of the config, the test helper, documents of the pipeline folder and the check of the config, and added the test that compares the fixed texts of the code with the protocol; it changed no pipeline module. Rows that the repair added or changed say so; section 2.4, point 9, lists every file changed. The reviewers read this file in part (sections 1 to 5 by one of them; single rows by the others), and no second agent has read the repair.

**The closing of the 18 points (28 December 2026).** The repair returned 18 points on which no logbook entry had decided. `LOGBOOK.md` entry 34 (00:21 GMT on 28 December 2026) closed every one of them. A further AI agent (task label `close-points`) then wrote the decisions into `PROTOCOL_ROUND4.md` and into this file: the list below; the rows that had named one of the points (A4, C20, C32, C43, C46, C47, C51, C53, C54, C55, D1, B7, B12, E9 and text 19 of section 4); section 2.4, points 9 and 14; section 2.5; section 6.3; and the last part of section 7. It changed no pipeline module, no test file and no config.

**The decisions of entry 35 (28 December 2026).** An AI agent that wrote none of the files (task label `final-read`) read the parts of both documents that were changed for entry 34 and returned no blocker, 2 major and 10 minor findings. `LOGBOOK.md` entry 35 (01:03 GMT on 28 December 2026) decided them in 11 decisions. A further AI agent (task label `close-points-2`) then wrote those decisions into `PROTOCOL_ROUND4.md` and into this file: rows C46, C51, C56 and C57; section 2.5; section 6.3; one sentence before the list of the 18 points; and the last part of section 7. It changed no pipeline module, no test file and no config. No second agent had read the edits made for entry 35 when this file was built.

**The two sides that are compared.**

- *The lock:* `PREPILOT_LOCK_ROUND4.md`, SHA-256 `dfea75e3eefc0452789a16ad116f480e78e4249ef1779f656ed9c25b76df48a5`, registered by `LOGBOOK.md` entry 29. At 23:00 GMT the file on disk had this checksum and `shasum -a 256 -c PREPILOT_LOCK_ROUND4.sha256` gave 136 of 136 OK.
- *The test as it stood when this file was last built* ({{time}} GMT on 28 December 2026): the pipeline `experiments/137_round4_test/` as its `SHA256.txt` lists it (written again on 28 December 2026; 24 of 24 lines OK). First 12 digits of the SHA-256: `config_round4.json` `{{sha12:experiments/137_round4_test/config_round4.json}}` (filled at 22:52 GMT on 27 December; two texts corrected at 23:52 GMT; it began `7007b64bb32e` between the two), `r4_lib.py` `{{sha12:experiments/137_round4_test/r4_lib.py}}`, `r4_run.py` `{{sha12:experiments/137_round4_test/r4_run.py}}`, `r4_workers.py` `{{sha12:experiments/137_round4_test/r4_workers.py}}`, `r4_tables.py` `{{sha12:experiments/137_round4_test/r4_tables.py}}`, `r4_stats.py` `{{sha12:experiments/137_round4_test/r4_stats.py}}`, `r4_analyse.py` `{{sha12:experiments/137_round4_test/r4_analyse.py}}`, `r4_sentences.py` `{{sha12:experiments/137_round4_test/r4_sentences.py}}` (version 1.3), `r4_conclude.py` `{{sha12:experiments/137_round4_test/r4_conclude.py}}`, `INTERFACE.md` `{{sha12:experiments/137_round4_test/INTERFACE.md}}` (one sentence corrected on 28 December; it began `44a6bd58580f` before). The rule library `experiments/132_round4_rule/r4_rule.py` (`6f0c8e87d1cd`) and its text `RULE_TEXT_ROUND4.md` (`6b0808005823`) are the files that the lock covers. The second code is `experiments/136_round4_second_code/code/r4second.py` (`94ed06274925`). **The manifest, not this file, fixes the checksums of the frozen test;** a file that changes between this writing and the freeze has the checksum of the manifest.

**Base of the list.** `notes/21_round4_lock_vs_pipeline.md` (the comparison of the lock with the pipeline by the agent `lock-vs-pipeline`, 86 rows), as changed by `LOGBOOK.md` entry 33 and by the five tasks that carried out that entry before this file was written (`one-radius`, `label-rule`, `w-mix`, `sentence-fix`, `config-fill`). Every row was read again against the files as they stood at 23:00 GMT; a row of the note that no longer held was corrected, and section 1 says where each number of the note went.

**Points that were open when this file was built for the repair of 28 December 2026, and how entry 34 closed them.**

@@OPEN_POINTS@@

**Where the ten points that the first build of this file marked as not decided went.** The numbers in brackets are those of the first build; "point n" is point n of the list above. (1) Row D6: closed, the test was added. (2) The five failing tests: closed, the test helper was repaired (row D1). (3) The trials not repeated: point 9. (4) The two module docstrings, and (10) the sixth made-up example: point 18. (5) The files of section 6.3: point 17. (6) The protocol was not compared with this file: three reviewers and the repair compared the two in the rows that the findings name; section 7 says what stays not compared. (7) The procedure of row C51: points 5 and 6. (8) The wording for the one radius: point 2. (9) The text of the config that called the seeds "PROPOSED": corrected (row C46).

## 1. How to read this file

**Terms.** Each is defined here once.

- *The lock:* the registered pre-pilot lock named above. It fixes the rule, the sets, the bars, the gate, the ladder rule, the order of cuts and the fixed sentences of round 4. "Lock 5 (4.3)" means section 5 of the lock, in its passage with the heading 4.3 (section 5 keeps the headings of the design).
- *The design:* `notes/19_round4_design.md`, the longer text, which the lock covers by its checksum.
- *The frozen test:* the code, the config and the documents that the freeze manifest fixes, and the procedure by which the coordinator runs them.
- *The freeze manifest:* `ROUND4_FREEZE_MANIFEST.txt`, a list of lines "SHA-256, two spaces, path". The freeze is the act of writing the SHA-256 of the manifest into `LOGBOOK.md`.
- *The sets:* N1 (the set that is not run; its family is named in the registered sentence only), N2 (co-orbital orbits of the quasi-satellite type) and N3 (resonant orbits) are the three sets of families of round 4; K (elliptic Lagrange solutions) and U4 (prograde hierarchical orbits) are two controls. N1 and N2 are the "not-seen" sets, the only ones that enter a statement about transfer.
- *Form R and form V:* the two registered forms of the rule. Each gives a predicted radius for an orbit.
- *Linearly stable, linearly unstable:* the verdict of the frozen labeller A on the linearised motion about an orbit.
- *In scope:* an orbit that meets the five scope conditions of lock 3.2. *Deciding orbit:* a selected in-scope orbit on which the bars are read.
- *Neighbour, rung, ladder:* a neighbour is a trajectory started at a small displacement from an orbit; a rung is one distance at which 32 neighbours are started; the ladder of a set is its list of rungs.
- *Regular over 2,000 periods:* the word of the frozen label v2 for a neighbour that meets its four conditions over 2,000 periods of the orbit.
- *rho_50:* the measured radius of an orbit: the distance at which the share of neighbours that are regular over 2,000 periods falls through one half. A radius outside the ladder is "censored".
- *Near pair:* an (orbit, rung) pair whose rung lies within 0.5 decades of rho_50. A rule is "right" on a near pair when it says "regular" or "not regular" for that rung as the measured share does.
- *x:* log10 of rho_50 divided by the predicted radius of a form.
- *The bars:* T1 (size: the median of x), T2 (order: near pairs right against the best single radius, which is called C0), T3 (against a fit of the measured radii on the labels of the family; the fit is "the opponent", the better of rule Q and rule N), W (linearly unstable orbits), C (on control U4), the control check on K, and H1 to H4 (the horizon part, to 32,000 periods).
- *The five evaluations:* every bar that reads a predicted radius is evaluated five times (library radii, radii of the second code, library radii times 1 - T_own and times 1 + T_own, library radii of a second cloud). A bar is "not decided" when the five do not agree.
- *Second code:* an independent program written from the rule text alone. *T_text and T_own:* the two tolerances between the library and the second code.
- *Stage 1, walk, seal, anchor:* stage 1 prepares and predicts the candidates of a list in draw order (the walk) until the quotas are full; the seal of a set is one checksum over its predictions, its selection and every input of the prediction, written before any neighbour run; the anchor is the checksum of the file that holds the seals of all sets.
- *Pilot, gate:* the pilots measured neighbours of pilot orbits, which belong to no test list, under the registered lock. The horseshoe gate is a set of five criteria on two pilot orbits of N1 that decides whether set N1 is run.
- *Cut:* one of five reductions of the test, in a registered order, that the cost rule applies when the projected cost is above the ceiling of 240 CPU hours.
- *Simulations S1 to S9:* the simulations of lock section 11, on development data and made-up tables.
- *Fixed reading:* a reading with no verdict whose value is fixed before the freeze (lock 5 (4.6)).
- *Development orbits:* the orbits measured in rounds 1 to 3, whose outcomes are known; 855 of them are linearly stable and in scope, and 446 are linearly unstable.
- *Result:* what the test prints: numbers, verdict words and sentences.

**The classes.** They are those of the note, with one more.

- **(a)** A difference that a logbook entry decided, or that is the registered consequence of a pilot outcome: section 2.1.
- **(c)** A reading that the frozen test takes where the lock is silent: section 2.2.
- **(d)** A departure from the lock's letter: section 2.3.
- **(n)** Points of entries 29 to 34 and of the audit that are stated for the record and are not differences between the lock and the frozen test: section 2.4.
- **(b)** A quantity that the lock leaves to a fixed rule and that now has its value: section 3.
- **(e)** A statement of the lock that was out of date when the lock was registered, or that is without an object now: section 5.

Section 4 gives in full the texts that the pipeline prints and the lock does not fix. Section 6 says what the manifest must hold. Section 7 says what was not compared.

**The columns of sections 2, 3 and 5.** "Lock" gives the place in the lock and a short quotation. "The frozen test" says what the code, the config or the procedure does; every such statement was read in the file that it names, at 23:00 GMT on 27 December 2026, unless the row says otherwise. "Reason" is why. "Decided by" names the entry of `LOGBOOK.md`; "reading, accepted by entry 33, decision n" means that the lock is silent and that the entry accepts the reading of the code. The last column answers one question: can the result read differently than under the lock's letter, or, for a reading, than under another reading that the lock's words allow? *Number* means a statistic or a count that the result prints. *Word* means a verdict word of a bar, the word of a form on a set, a pattern or the mark for transfer. *Sentence* means the text of a printed sentence where no word changes. "None" means none of the three. A cell begins with the kind of thing that can change, and then names the case.

**The rows by what they can change** (from the last column; each row names its case, and in most rows the case is one that is not expected to occur).

| What can change | Rows |
|---|---|
| A word, the selection, or which orbits are scored or measured | Registered consequences and values of fixed rules: A2, B1, B2, B11, B12. Readings: C1, C2, C4, C9, C11, C16, C17, C20, C21, C22, C37, C38, C40, C43, C49, C52, C53, C54. Departures from the lock's letter: D3, D5 |
| A number of a reading with no verdict, or a count that decides nothing | C6, C8, C27, C47, C48, C49, C56, B10a, B10b |
| The text of a sentence, and no number or word | A6, C15, C23, C24, C25, C26, C28, C29, C30, C31, C32, C33, C36, C39, C42, C45, C57, D1, D2, B6, B7, B8, E9 |
| None | every other row |

The rows of sections 3 and 5 follow the order of the lock's sections, not the order of their numbers.

**Quotations.** Text in double quotation marks after the word "Lock" or "Design" is copied from the registered file; a script compared every such quotation with the file, letter for letter. Inner quotation marks of a quoted text are written as single quotation marks, and "..." between two pieces marks words left out.

**Checksums.** A SHA-256 of a manifest, a seal, an anchor or an unregistered lock is written with its first 12 digits only, in this file as in every document that the coordinator or an agent writes, because the guards of the pipeline accept a checksum that stands anywhere in `LOGBOOK.md` in full and no such checksum should be copied by accident. The files that the pipeline itself writes (seal files, `seals_anchor.json`, stage logs with their command lines) hold these checksums in full; the guards read `LOGBOOK.md` only. The checksum of the registered lock and the checksums of ordinary files (reports, scripts, outputs of simulations and pilots) are written in full where a reader may need them.

**Where the numbers of the note went.** Rows keep the numbers of `notes/21_round4_lock_vs_pipeline.md`. A1 to A5 are in section 2.1. A6 is row E15. A7, A8, A9, A11 and A12 are points 1 to 5 of section 2.4, because they are not differences. A10 is part of row B3. B1 to B11 are in section 3, with B10 divided into B10a and B10b and with the gate added as B12. C1 to C46 are in section 2.2, without C7 and C41 (each is the lock's own rule and no difference) and without C10 (it is part of row D5); C47 to C52 are added. D1 to D5 are in section 2.3, with D6 added. E1 to E12 are in section 5, with E13 to E17 added. The repair of 28 December 2026 added A6 and C53 to C57.
