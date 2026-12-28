# Note 16. Round 3: cold read of the protocol before the freeze, for freedom that the text leaves after the outcomes are known

Written 26 December 2026 for the campaign `investigations/rf-influence-v1` by an AI research agent (label "prefreeze-coldread"). Paths are relative to the campaign folder.

**Status: DEVELOPMENT PHASE. Nothing in this note is a test result and nothing is frozen by it.** `ROUND3_FREEZE_MANIFEST.txt` did not exist while it was written. No orbit of a test set was labelled, prepared, predicted or measured. Nothing was computed, stored or printed for an orbit of the family hpro114, and no file under `results/114_unseen_family/prograde/` was opened. This agent repaired nothing: it changed no file other than this note and one row of `results/registry.csv`. Not reviewed by a mathematician or a statistician.

## 1. What this note is

`PROTOCOL_ROUND3.md` (909 lines; "the protocol") is about to be frozen. After the freeze no word of it can change. This note reads it as an outside statistician and referee would who will later hold the authors to it and who assumes that the authors will use any choice the text leaves. It answers five questions: (1) where could the coordinator still choose once outcomes are known; (2) does the text agree with itself; (3) do the fixed sentences say more than the bars can show; (4) are the coordinator's decisions of `LOGBOOK.md` entries 16 to 18 in the text; (5) could an outside researcher rerun the test from the text.

**Result in brief: 2 blockers, 15 major and 27 minor findings (44 in all).** Neither blocker needs a change of code: both are closed by one or two sentences. Decision 15 of entry 18 (the number of worker processes) is not in the text; section 5.1 below gives the exact sentences to change.

## 2. Terms

- **Coordinator.** Claude, which directs the AI research agents of the campaign and alone writes the manifest.
- **Freeze; manifest.** The freeze is the act of writing `ROUND3_FREEZE_MANIFEST.txt`, the list of files with their SHA-256 (a checksum: a fingerprint of a file's content).
- **Linearly stable / linearly unstable.** Verdict of the campaign's frozen program `src/rfi/labels.py` (labeller A) on whether a small displacement in the plane grows exponentially to lowest order.
- **P.** The predicted radius of the rule under test, min(rho_geo, 1.41 / E_perp), computed from the record of one orbit.
- **rho_50.** The measured radius: the lowest distance at which the share of regular neighbours falls through 1/2.
- **x.** log10(measured rho_50 / predicted radius). **Half width**: half of the 16 % to 84 % range of x over a set.
- **Near pair.** An (orbit, distance) pair within half a decade of rho_50.
- **Bar.** A threshold fixed in advance. **Deciding bar**: one that enters a verdict. There are thirteen.
- **Verdict of a set.** "Met", "not met", "uninformative" (and "level only" for set U). **Pattern**: the overall sentence that the script picks from the seven verdicts (section 11 of the protocol).
- **Technical failure.** An orbit for which a planned neighbour run has no result.
- **Stage.** A step of the pipeline `experiments/110_round3_test/r3_run.py`: `predict` (stage 1), `neighbours`, `second` (the second measurement at 8,000 periods; sets D and U), `recheck`, `tables`, `analyse`.
- **Seal.** The SHA-256 of the three checksums that fix the predictions of one set before its neighbour runs.
- **Severity.** Blocker: a verdict could be chosen after the outcomes are known, or the text contradicts the code on a deciding quantity. Major: a sentence could mislead a reader about what was shown, or a reported number has two readings. Minor: wording. Where the frozen code settles a point that the text leaves open and the point decides nothing, the finding is graded minor; where the open point feeds a verdict it is graded major.

Line numbers are those of `PROTOCOL_ROUND3.md` as read at about 12:20 GMT (SHA-256 at the end of this note). Replication gaps (Part 5) are graded minor: they mislead nobody and decide nothing, but a replicator would have to guess. "Code" lines are those of the named file under `experiments/110_round3_test/`.

## 3. What was read and what was run

Read in full: `PROTOCOL_ROUND3.md`; `LOGBOOK.md` entries 16, 17, 18; `notes/15_round3_review_response.md`; `results/112_round3_stats/passmarks_v3.md`. Read in part: `r3_analyse.py` (constants, `Engine`, `Scorer`, sentences, `conclude`, `analyse`, `main`), `r3_run.py` (`walk_stop`, stage 1 job pools, neighbour stages, `second_plan`, `main`), `r3_lib.py` (worker cap, stage logs, run folder), `r3_tables.py` (the fall rule, completeness), `r3_workers.py`, `r3_candidates.sits_on_a_line`, `r3_predict.scope_flags`, `test_r3_protocol.py`, `FREEZE_FILES.txt`, the section heads of `results/118_cap_judge/frozen_candidates_v2.md` and of the README of experiment 110, section 8 of `REPLICATION.md`, the limits sections of the three review notes `notes/14_round3_redteam_*.md`, line 1 to 18 of `results/118_cap_judge/table.md`.

Run (one process each, no simulation): six cases of `test_r3_protocol.py` that compare the text with the code (6 pass, 0.5 s); two snippets of plain arithmetic on threshold ties (no orbit data); one listing of the key names and counts of `results/110_round3_test/sets/NN_reference.json` (development data); one listing of the header keys and rule texts of `results/110_round3_test/sets/C2_candidates.json` and `results/102_round3_sets/D_candidates.json` (the candidate lists were held in memory by the JSON reader and nothing of them was printed or stored).

## 4. Findings

### Part 1. Freedom left after the freeze

**F1 (blocker). The verdict of set U can be turned into "uninformative" by leaving out, or mistiming, the stage `second`; the text names both routes and calls neither a deviation.**
- Lines 453, 455, 473, 609, 624. Line 453: "second measurement at 8,000 periods not passed, or missing | ... | yes". Line 455: "An orbit of the 12 whose main runs are not complete when the stage "second" is started is left out of the plan, named in `second_plan.json`, and counts as not scored". Line 473: "If the check is not passed, or is missing, set U is uninformative."
- Code: `r3_analyse.py` 1336 to 1342 (no table of the long horizon gives "the registered second measurement ... is missing" and the set is uninformative); `r3_run.py` 650 to 668 (the plan is written at the earliest start of the stage, an orbit with incomplete main runs is left out, and a later start with another plan is refused, so an early start cannot be undone); `r3_run.py` 731 to 753 (the stages `tables` and `analyse` check the seal and nothing about the stage `second`).
- Why it matters. The orbit table of U can be built, and the report of U printed, before the stage `second` is run. An operator who sees that bar U1 is missed can then leave the stage out, or start it while main runs are incomplete so that fewer than 8 of the 12 orbits are scored. The verdict becomes "uninformative" in place of "not met", and the overall sentence changes from "the rule did not transfer as a radius" to "nothing is said about transfer" (lines 907, 908). Section 7.6 puts "uninformative" above every other verdict (line 443), and the list of deviations of line 624 does not hold "a stage left out" or "a stage started out of order".
- Smallest repair (text only, two sentences). (a) Add to the list of line 624: "a stage of section 8.4 left out, or started before the stage that precedes it in the order `neighbours`, `second`, `recheck`, `tables`, `analyse` had ended for that set;". (b) Add to the bullet of line 455: "The stage `second` is started only after the stage `neighbours` of the set has ended (section 8.4). 'Missing' in the table above covers a stage that was run in that order and gave no usable table; a stage that was not run, or was started early, is a deviation, and the set is then reported as not analysed as registered, never as uninformative."

**F2 (blocker by the letter of the severity rule; a rare case). At an exact tie, the four bars on a difference of two shares are decided by rounding, against the words "at least".**
- Lines 391, 395, 402, 404, 407 and Appendix A lines 758, 777, 785, 802. Line 391: "Every bar is a threshold on a point value." Line 395: "share of near pairs right of P minus that of C0 at least +0.10".
- Code: `r3_analyse.py` 587 (`out["diff_P_C0"] = out["near_P"] - out["near_C0"]`, a difference of two quotients in double precision) and 857 (`value >= bar`).
- Why it matters. With n near pairs, P right on p and C0 right on c, the text says "met" when (p - c) / n = 0.10 exactly. The script computes p/n - c/n, which is 0.09999999999999999 for (p, c, n) = (12, 2, 100), and prints "not met". Plain arithmetic over n from 100 to 700: of 22,021 exact ties of the bar +0.10 the script decides 13,525 as "not met"; of 2,723 exact ties of the bar +0.03 it decides 704 as "not met". The case needs n to be a multiple of 10 (bar A1) or of 100 (bars C2-2, L2, U2) and the difference to sit exactly on the bar; a rough estimate of its chance is below 1 in 1,000. The quotients of the one-third, 10 % and 5 % rules are single divisions and were found exact (no mismatch for 30 to 200 orbits).
- Smallest repair (text only). Add after line 391: "The script decides each bar in double precision on the value it prints. For the four bars on a difference of two shares (A1, C2-2, L2, U2) a difference that equals the bar exactly in whole numbers counts as met; if the script prints 'not met' in such a case, the report gives the two counts, states the tie, and the verdict by whole numbers stands." Alternative (code): compare `(p - c) * 100 >= bar * 100 * n` in whole numbers, or `value >= bar - 1e-12`; this changes a file on the freeze list and needs the tests and the rehearsal again.

**F3 (major). The rule "at most three starts" of a neighbour stage leaves the number of starts open, and the logs cannot tell a resume after an interruption from a start that clears errors.**
- Lines 463, 615. Line 463: "after the neighbour stage has been started three times in all". Line 615: "A neighbour stage is started at most three times in all to clear jobs that ended in an error" and "a resume is not a deviation".
- Code: `r3_run.py` 623 to 625 (a stage with a failed job ends through `SystemExit`, so no line reaches `stages.jsonl`), 826 and `r3_lib.py` 524 to 529 (`stage_starts.jsonl` holds the stage and the time, and nothing on how the start before it ended). A start that ended in errors and a start that was killed leave the same trace.
- Why it matters. "At most" lets the operator stop after one or two starts, or count a resume as a start. Each orbit that then lacks a neighbour is a technical failure: it leaves every statistic, and above 10 % the set is uninformative (line 450). The same holds for the stage `second` of U, where 5 unscored orbits of 12 void the set. No job ended in an error in development (line 679), so the case is not expected; if it occurs the choice is open.
- Smallest repair (text only; the phrase "at most three times" must stay, a test asks for it). Replace the sentence of line 615 by: "**A neighbour stage (`neighbours`, `second`, `recheck`) that ends with jobs in error is started again with the same command until no job is in error; it is started at most three times in all for that purpose.** A start that follows an interruption (the start before it was killed and printed no line 'DONE') is a resume and is not counted. The coordinator writes into `LOGBOOK.md`, for every start of every stage, the time, the number of worker processes and how the start before it ended; an orbit that still lacks a neighbour after the third counted start is a technical failure (section 7.7), and the later stages go on."

**F4 (major). The independent recomputation of step 5 has no rule for a disagreement, and the text does not define the percentiles on which two deciding bars rest.**
- Lines 50, 384, 411, 612. Line 50: "**Half width**: half of the 16 % to 84 % range of x over a set." Line 612: "(b) recomputes, with its own code, the measured radii of every orbit ... and the bar statistics ... A conclusion is final only after this step."
- Code: `r3_analyse.expanded_percentile` (320 to 334) takes numpy's default percentile (linear interpolation between order statistics at position q (n - 1) / 100); the median is the same function at 50.
- Why it matters. Bars D2 and D3 and the 0.5-decade condition of bar U2 are thresholds on a 16 % to 84 % range. On 96 orbits other common conventions (nearest rank, position q (n + 1) / 100) move the half width by about the gap between neighbouring order statistics. An agent that writes "its own code" from the text can get another value of D2 than the script; the text then gives no rule for which value decides, and the conclusion "is final only after this step".
- Smallest repair. (a) Add to line 50: "Percentiles are taken by linear interpolation between order statistics at position q (n - 1) / 100 (the default of `numpy.percentile`); the median is the 50 % point of the same rule." (b) Add to step 5 (line 612): "The verdicts are those of the script. A difference between the recomputation and the script in a measured radius (more than a relative 1e-9), in a bar statistic (more than 1e-9) or in a verdict is a deviation (section 8.6); both values are reported, and the difference is explained before the conclusion is called final."

**F5 (major). What a deviation does to a verdict and to the pattern is not said; one rule of section 8.6 cannot be carried out; and nothing says that all six sets are run to the end.**
- Lines 569, 611, 615, 624, 626, 733. Line 626: "A result obtained under a deviation is reported with the deviation beside it" and "If a file on the manifest must change to make a run possible at all ... the change is described, the manifest is not rewritten, the old file is kept". Line 569: "every stage except the list stage stops unless ... every file it lists has the listed SHA-256". Line 733: "Pattern "incomplete" (a report is missing, or every set is uninformative)".
- Why it matters. (a) With a changed file and an unchanged manifest the pipeline refuses every stage, so the rule of line 626 cannot be followed without disabling the lock; how is not said. (b) "A stage repeated with a different result" is a deviation (line 624), and the text does not say which of the two results stands. (c) The text does not say whether a verdict obtained under a deviation keeps its place in the pattern of section 11. (d) Step 3 runs "per set" (line 610), so the report of set A can be read before the neighbours of U are run; nothing says that the later sets must then be run. A test stopped after the early sets ends in the pattern "incomplete", whose sentence is "No overall conclusion is drawn", and the list of deviations does not name it.
- Smallest repair. Add to section 8.6: "All six sets are run through every stage of section 8.4 whatever the earlier sets gave; a set that is not run to the end is a deviation, and the pattern 'incomplete' is then printed with the reason. The order of the sets in steps 2 and 3 is free. Where a stage was repeated with a different result, the result of the earliest complete run is the registered one. A verdict obtained under a deviation keeps its place in the pattern of section 11; the pattern sentence is then followed by the list of deviations. If a file on the manifest has to change, no stage can run under the manifest (lock 1 of section 8.2): the registered test then ends for the sets whose stage `analyse` had not ended, those sets are reported as not run, the sets that were analysed keep their verdicts, and anything run after the change is exploratory." (This is the reading that agrees with the lock. If the coordinator wants a run to go on after such a change, the text must say by what act the lock is lifted and that the sets measured afterwards carry a mark in every sentence; the pipeline reads the one file name `ROUND3_FREEZE_MANIFEST.txt`, `r3_lib.py` line 54.)

**F6 (major). For the analysis, the text does not say whether the text or the script decides when they differ.**
- Lines 68 and 371. Line 68 (candidates): "If a sentence of this section and the frozen code differ, the code decides what is computed, and the difference is recorded as a deviation". Line 371 (statistics): "where it and this text differ, this text and the script hold".
- Why it matters. Section 3 gives the code the last word for the predicted radii. Section 7 names no order between the text and `r3_analyse.py`. Findings F2, F7, F8, F11, F15 and C6 are places where they read differently; in each the coordinator could cite whichever suits.
- Smallest repair. Add to line 371: "If this text and the script differ on a statistic, a bar or a verdict, the script decides what is printed, the difference is a deviation (section 8.6), and the report gives the value by the text beside it. The one exception is the tie rule of section 7.3."

**F7 (major). Appendix A prints the one-third limit as "0.333333"; section 7.6 and the code hold 1/3.**
- Lines 449 and 807. Line 449: "in-scope radii outside the ladder, more than | 1/3". Line 807: "uninformative when more than 0.333333 of the in-scope radii lie outside the ladder".
- Code: `r3_analyse.py` 272 (`1.0 / 3.0`) and 1317; `test_r3_protocol.py` 154 prints the constant with six digits.
- Why it matters. With 32 censored radii of 96 (or 46 of 138, 30 of 90) the share is 0.3333...: "more than 0.333333" by Appendix A, so uninformative; not more than 1/3 by section 7.6 and by the code, so informative. Appendix A is headed "The registered numbers as the code holds them".
- Smallest repair. Print "1/3" (one edit in `test_r3_protocol.py` line 154, a file of Part 2 of the freeze list, and the same words in line 807), or add after the block of Appendix A: "'0.333333' stands for one third exactly; a share equal to one third does not void a set."

**F8 (major). Appendix A describes a technical failure as "a rung with fewer than 1 of its 32 planned neighbours".**
- Lines 463 and 807. Line 463: "An orbit for which any planned neighbour (32 on every rung) has no result".
- Code: `r3_analyse.py` 276 (`MIN_NEIGHBOURS_SHARE = 1.0`, a share of the planned number).
- Why it matters. "Fewer than 1 of its 32" reads as "no neighbour at all". Section 7.7 and the code mean "fewer than all 32". The two readings give different counts of technical failures, which feed the 10 % rule.
- Smallest repair. In `test_r3_protocol.py` line 156 and in line 807: "technical failure: an orbit with a rung that holds fewer than all of its 32 planned neighbours (a share below 1)".

**F9 (minor). The rule for the rungs of the second measurement of U has two readings.** Line 357: "from one rung below the last rung with a share of at least 0.9 to one rung above the nearest later rung with a share of at most 0.1". `r3_tables.fall_of` (69 to 86) takes the last rung of the unbroken run of rungs with a share of at least 0.9 that begins at the smallest rung; a share curve that dips below 0.9 and recovers gives another answer under the other reading, and a curve below 0.9 at the smallest rung has "no fall". Repair: replace "the last rung with a share of at least 0.9" by "the last rung of the unbroken run of rungs, counted from the smallest, with a share of at least 0.9 (no fall if the smallest rung is below 0.9)".

**F10 (minor). Scope condition 3 is an exact equality in double precision, which the text does not say.** Line 226: "it does not sit on a resonance line of order 4 or less of the primitive orbit"; line 185: "k . omega equal to an admitted whole number". `r3_candidates.sits_on_a_line` (252 to 262) tests `lo - x == 0.0`. A reader may expect a tolerance (the twist status uses 1e-4 turns, line 100). Repair: add "exactly, in double precision; nearness to a line is covered by the twist status of condition 2" to line 226.

**F11 (minor). A near pair is taken with a tolerance of 1e-12 in the code and with none in the text.** Line 51: "abs(log10(rung / rho_50)) <= 0.5"; `r3_analyse.py` 362: `<= NEAR_HALF_DECADE + 1e-12`. On the registered ladders no rung lies exactly half a decade from another rung or from a coded radius (the nearest case is 0.4997 decades, between 0.001 and 0.00316), so a near pair can change only if a measured radius falls within 1e-12 decades of such a point. Repair: add "(the script allows 1e-12)" to line 51.

**F12 (minor). Reported numbers whose form the text leaves open.** Each is settled by the frozen script and decides nothing; a replicator would have to guess.
- "rank correlation" (line 384): the script takes Spearman's with mean ranks for ties (`spearman`, 654).
- "the share of shuffles at least as good as P" (line 478): the script reports (k + 1) / (2,000 + 1), not k / 2,000 (1421).
- The block bootstrap (line 439): not computed with fewer than 32 in-scope orbits (1359); bands and cells of unequal count are cut by whole-number division (611, 615).
- "one radius per registered band of X" (line 482): on a tie the smallest cut, as for C0; orbits outside every band form one more group (1063 to 1069).
- The reference rung of U (line 486): nearest in log distance to the median of the radii inside the ladder, the lower rung on a tie (1264).
- The horizon sentence (line 471): "the share of the distance that closed" has no value when d_2000 = 0.
- Repair: one clause each in sections 7.2, 7.5, 7.8 and 7.9.

**F13 (minor). Section 11 asks the report to state "every stratum against its expectation" (line 736) and gives no form.** A word such as "as expected" would be a judgement made after the outcomes. Repair: "the observed median x of each stratum with its interval beside the registered expectation, with no word of agreement or disagreement".

**F14 (minor). The rules on wording bind "the report" only.** Line 518: "the report uses them unchanged"; line 547 lists what is "not allowed". The owner page (`experiments/099_report_page/`), the logbook entry of the result and messages to the owner are not named. Repair: add to line 542: "These rules hold for every text of the campaign that states a result of round 3: the report, the owner page, the logbook and messages to the owner."

**F15 (minor). `--conclude` does not stop when a report is missing, and can be run more than once.** Line 611: "once, after the six reports exist ... It stops unless the six reports carry one and the same checksum of the manifest". `r3_analyse.main` (2202 to 2228) skips a missing report, prints the pattern "incomplete", and stops only when the reports that exist carry different checksums. Repair: "Run before the six reports exist it prints the pattern 'incomplete'; only the run made after the sixth report counts."

**F16 (minor). Two rows of section 3.8 disagree on a lost label job.** Line 194: "the catalogue state is not linearly stable by labeller A (or its label job was lost)". Line 196: a lost label job stops stage 1. Under line 196 the case in brackets cannot arise. Repair: "(or its label job ended in an error)".

### Part 2. Internal consistency

**C1 (minor). Simulated probabilities of the same bars differ between section 7.3 and section 7.11, and one joint probability is printed above its own part.**
- Line 404 (bar L2): "0.865 / 0.706 (from the 24); 0.996 / 0.955 (from all 55)". Line 553: "0.718 to 0.957 (L)". Lines 708 and 899: "0.71".
- The probability that L1 and L2 are both met (0.718) cannot exceed the probability that L2 is met (0.706). The two come from different simulation runs: section 7.3 from `results/112_round3_stats/passmarks.md` and `passmarks_v2.md`, section 7.11 from `passmarks_v3.md`, which gives L2 0.851 / 0.718 and 0.995 / 0.957.
- The same holds for line 395 (A1 0.998 against 0.997 in `passmarks_v3.md`), line 397 (A3 0.997 against 0.996), line 402 (C2-2 0.992 / 0.911 against 0.993 / 0.912; line 553 has 0.912) and line 403 (L1 0.996 against 0.998).
- The fixed clause of line 899 prints 0.71; the latest file rounds to 0.72.
- Repair: take the numbers of `passmarks_v3.md` into lines 395 to 404, or add to line 410: "The figures of this table for A, set C2 and L are those of the earlier runs; `passmarks_v3.md` repeats them within 0.012 (L2 from the 24: 0.851 / 0.718)."

**C2 (minor). Two development values of bar A3.** Line 397: "0.952 (simulated median for the design of A)". Line 652: "the balanced accuracy of P is 0.951 with them". Sources differ (`results/112_round3_stats/reproduce.md` and `notes/14_support/console_rt02.log`). Repair: name the source beside each.

**C3 (minor). "Seven development sets from five families" (line 21) against six.** The seven sets of `results/118_cap_judge/table.md` are the opened family, R4, pilot2, R3, R2b, the Lagrange scoring half and hier114. R2b is the published equal-mass set of line 237 and "belongs to no test family" (line 681), so the sets come from six families. Section 10.2 (line 642) names five and leaves that set out, and line 644 counts its 38 orbits among "307 catalogue development orbits" although line 31 defines a catalogue family as one of `data/liliao_large`. Repair: "from six families (five of them families of a test set)" in line 21, and the equal-mass set named in line 642.

**C4 (minor). The ratio in the row of bar D3.** Line 400: "0.546 (0.085 / 0.155)". 0.085 / 0.155 is 0.548; the 0.546 of `passmarks_v3.md` comes from unrounded values. Repair: "0.546 (from 0.0846 and 0.155)" or drop the bracket.

**C5 (minor). The cross-reference of section 8.5 to section 3.8.** Line 620: "Every orbit on which the computed and the stored verdict differ is listed in the report ... (`verdict_equals_stored`; section 3.8)". The table of section 3.8 (lines 181 to 196) has no row for that case; the flag exists in `r3_analyse.APART_FLAGS`. The flag `named_under_data` of set C2 (line 327) is not in the table either. Repair: two rows in section 3.8.

**C6 (minor). Bar A3 when the orbit-level outcome is uninformative.** Line 456: "for set A: bar A3 gets no verdict". Section 11 (line 714) and the script give it the verdict "uninformative", which sends the pattern to "mixed". Repair: "bar A3 gets the verdict 'uninformative'".

**C7 (minor). The header and one bracket are behind the logbook.** Line 3: "from the decisions of the coordinator ... in `LOGBOOK.md` entries 14 to 17". Entry 18 holds sixteen more. Line 608: "(The coordinator's decision asks for this order inside each set; doing it for all six sets ahead of every neighbour run is the stricter form ...)". Decision 14 of entry 18 now asks for the stricter form. Repair: "entries 14 to 18"; "(decision 14 of `LOGBOOK.md` entry 18; it costs about 1.1 CPU hours)".

**C8 (minor). Reference distances.** Line 486: "L at both 0.00316 and 0.00562". Appendix A line 786: "reference distance 0.00316; also 0.00562, 0.00178", and lines 761, 770, 778, 794 give two further distances for A, D, set C2 and H that the body does not mention. Repair: "at the reference distance and the two further distances of Appendix A".

**C9 (minor). A word that the wording rules exclude stands in a file of the freeze list.** `experiments/110_round3_test/FREEZE_FILES.txt` line 133: "the originals against which the tests ... the copies in experiments/110_round3_test equal", with the verb that the campaign replaces by "show". Repair: "show".

**Checked and found in agreement.** Counts of set A (15 + 32 + 96 = 143 and 16 + 32 + 32 = 80, 223 in all; lines 295, 307). The freeze list: 5 + 13 + 5 + 7 + 1 + 1 + 36 + 6 = 74 and 17, 91 lines in `FREEZE_FILES.txt` (lines 580 to 591). Cost: the per-set figures of line 295 to 300 sum to 101.6 and 106.2 CPU hours (line 631). Neighbour runs: 62,784 + 32,768 + 27,648 + 43,520 + 45,760 + 64,000 = 276,480 (line 631, "about 276,000"). Ladders: 9, 8, 9, 17, 22 and 25 rungs in Appendix A as in line 295 to 300. C3: the six values of line 157 to 162 against Appendix A. Size factors of line 412 (10^0.10 = 1.26 to 10^0.30 = 2.00). The arithmetic of line 694 (10.7 %, 16.6 %, 22.9 %, 8.07). Development counts 141 + 276 = 417, 53 + 7 = 60, 55 + 53 = 108, 307 + 53 + 55 = 415. Expected strata of U: 10 + 5 + 12 + 1 = 28 hier114 orbits. The table of line 418 to 423 and the paragraph of line 425 against `passmarks_v3.md`: every figure equal. The product of line 553 (0.53 to 0.73) and of line 692 (0.70). Cross-references to sections 10.3, 10.6, 10.7, 10.8, 10.10 to 10.13 and 10.15 to 10.19, to section 13.4 of the README of experiment 110, and to sections 10 and 13 of `frozen_candidates_v2.md`: each points at a passage that says what is claimed. Six cases of `test_r3_protocol.py` (Appendix A, Appendix C, the thirteen bars, the list file, the section heads, the wording rules): pass.

### Part 3. Honesty of the claims

**H1 (major). The pattern "catalogue families only" says "and not beyond them" in cases where a generated set met its bars or was not decided.**
- Lines 724 and 902: "It did not do so on every generated family: {others}. The rule in its registered form is therefore supported, over {N} periods, for the three families of repeating orbits from the catalogue on which it was built, and not beyond them."
- Code: `conclude` (951): A, A orbit-level, D and set C2 "met", at least one of L, H "not met", U not "met".
- Why it matters. The pattern is printed when L is "met" and H is "not met" (then "not beyond them" contradicts the sentence of L), and when U is "level only" (its own sentence says "The size of the radius transferred within a factor 2 at the median", line 886) or "uninformative" (its own sentence says that no statement is made). "Supported ... for the three families" also reads more widely than "met its registered bars on fresh in-scope orbits", the wording that line 544 prescribes, and "on which it was built" leaves out that the cap was built on the Lagrange family.
- Smallest repair (one string in `r3_analyse.CONCLUSIONS`, Appendix C line 902 and line 724): replace the last sentence but one by "On fresh in-scope orbits of the three catalogue families the rule in its registered form therefore met its registered bars over {N} periods; what it gave on each generated family is said in the sentence of that set." Or keep the text and narrow the pattern to L and H both "not met" and U "not met".

**H2 (major). The "Meaning" paragraphs of section 11 say in other words what section 7.10 rules out, and their standing in the report is not said.**
- Line 719: "*Meaning for the owner's question:* P is a quantity from the orbit that says, over 2,000 periods and inside its scope, how far the regular neighbours of a linearly stable orbit extend, on six families, one of which took no part in building it". Line 722: "the campaign has a description that holds up on new orbits of the families it studied". Line 725: "the rule describes the catalogue families from which it came". Line 544: "never as "the rule holds": the words are "met its registered bars"".
- Why it matters. These paragraphs are in the frozen text and are not in the script, so the report can quote them or not. Line 719 states as a fact what the bars test only at the median and within a factor of 1.26 to 2; "took no part in building it" leaves out that the region, the ladder and the voiding conditions of U were set with six pilot orbits in view (line 696). It also does not say that "which orbits" rests on the linear-stability label alone, tested at one distance with negative controls far from the change of linear stability, nor that the scope leaves out a class of linearly stable orbits (63 of 101 of an equal-mass set, line 237).
- Smallest repair (text only). Line 719: "P met its registered bars as an estimate, over 2,000 periods and inside its scope, of how far the regular neighbours of a linearly stable orbit extend: at the median within a factor of 1.26 to 2, on six families, one of which was not seen in development (its region and ladder were set with six pilot orbits in view). It is not an answer for all time (section 10.12), not for orbits out of scope, not for families of another kind, and it does not show which orbits have regular neighbours beyond the label of linear stability." Line 722: "... a rule that met its registered bars on new orbits of the families it studied." Line 725: "the rule met its bars on the catalogue families ...". Add to line 716: "The paragraphs headed 'Meaning' are quoted in the report unchanged or not at all."

**H3 (major). Rule 3 of section 7.10 and the fixed texts for "level only" contradict each other.**
- Line 546: "only the outcome "met" is called transfer. "Level only" is called by that name." Line 886: "The size of the radius transferred within a factor 2 at the median." Line 906: "so that only the size of the radius transferred". The same words stand in line 721.
- Why it matters. A referee who holds the authors to line 546 finds the script's own sentence in breach of it. Section 7.4 (line 432) says that shuffled predictions share the outcome "level only".
- Smallest repair (text only). Line 546: "... and only the outcome "met" is called transfer of the rule. "Level only" is called by that name; its sentence says that the size of the radius transferred within a factor 2 at the median, and nothing more."

**H4 (major). The clause on sampling is attached to every "not met" of set L, whichever bar was missed and by whatever margin.**
- Lines 524, 538 and 899: "... so close to one case in three misses it by sampling alone." Code: `r3_analyse.py` 1542 (`set_name == "L" and set_verdict == "not met"`).
- Why it matters. If L misses the size bar L1, or misses L2 with a difference far below +0.03, the report still carries a sentence that reads as a mitigation. The figure is the chance that a rule as good as the development scores misses L2; it says nothing about a miss that was observed.
- Smallest repair (code, one condition, with Appendix C unchanged): append the clause only when L1 is met and L2 is not. Text-only alternative, in line 538: "8. set L, verdict "not met": the probability, computed before the test, of missing the second bar by sampling alone; the clause is a figure registered in advance and is no statement about the cause of the miss that was observed."

**H5 (major). The clause on the nearest development orbit says "every measured development orbit"; the table behind it holds fewer.**
- Lines 175, 481, 535, 676 and 897: "{far} of the {n} orbits lay more than 10 grid steps from every measured development orbit".
- `results/110_round3_test/sets/NN_reference.json`: set D uses the 48 orbits of R3; set C2 the 77 orbits of R4 and pilot2 with a radius inside the ladder; set A the 137 linearly stable orbits with a radius inside the ladder.
- Why it matters. Line 317 counts 79 development orbits of `roadmap_case1` with neighbour runs (R3 and pilot1); the 31 of pilot1 are not in the table. Line 329 names "the earlier pilots of rounds 1 and 2" on `roadmap_case2`; they are not in the table. For set A the 276 linearly unstable and 4 further linearly stable orbits measured by opening 1 are not in it. An orbit called "far" can lie next to a measured orbit.
- Smallest repair (text only). Add to line 175: "In the clause of the sentences, 'measured development orbit' means an orbit of this table; the 31 orbits of pilot1 (set D), the pilots of rounds 1 and 2 (set C2) and the orbits of opening 1 without a radius inside the ladder (set A) are not in it." Or change the string of `CLAUSES["nn"]` to "from every development orbit of the reference table".

**H6 (major). The rule as the fixed sentences print it drops "at least half of".**
- Line 17 (the rule): "At least half of a cloud of neighbours at distance rho ... is regular over the measurement horizon exactly when ...". Lines 518, 866, 867, 900 to 903 (`RULE_TEXT`): "a neighbour cloud at distance rho is regular over {N} periods exactly when the orbit is linearly stable and rho <= P".
- Why it matters. Line 520 says that every sentence can be quoted alone. Quoted alone, "a neighbour cloud ... is regular" reads as "the neighbours are regular". A share of one half of 32 sampled neighbours is a much weaker statement.
- Smallest repair (one string in `r3_analyse.RULE_TEXT`, then Appendix C by `test_r3_protocol.py --print-sentences`, and line 518): "'at least half of a cloud of neighbours at distance rho is regular over {N} periods exactly when the orbit is linearly stable and rho <= P'". Text-only alternative, weaker: a definition in section 2, "a cloud is called regular when at least half of its sampled neighbours are regular".

**H7 (major). The sentence of a full pass does not say that numbers of the rule were tuned on two of the six families.**
- Lines 718 and 900 ("all sets") against line 721 and 901 ("seen families only"), which says: "The numbers of the rule were tuned on two of the seen families and its form was chosen with all of them in view".
- Why it matters. The pattern "all sets" is the sentence most likely to be quoted. It says "families seen in development", a term that a reader of the sentence alone does not know to include tuning. `LOGBOOK.md` entry 16, decision 4, asks that the report name the tuned numbers. The sentence also does not mention the orbit-level bar A3, which is one of the seven verdicts behind it, and "limited to ... these six families" can be read as a statement for the whole of each family.
- Smallest repair (one string, Appendix C, line 718): insert before "Set A holds no orbit": "The numbers of the rule were tuned on two of the seen families (the line fractions f_1 = f_2 and f_3 on the family of set A, the cap constant on the family of set L) and its form was chosen with all five in view." and replace "to these six families" by "to the sampled regions of these six families".

**H8 (major). Section 10 does not state several limits that the campaign knows.**
1. *The series behind rho_geo is used outside the range where its neglected terms are small.* `LOGBOOK.md` entry 16: "the normal form is used far outside its range (neglected terms at rho_geo about 100 times the leading ones against 0.6 to 2.3 on the catalogue sets)". Lines 142 and 644 call the cap "an empirical limit of validity of the truncated series"; a reader takes from this that the series is within its range where the cap does not bind. By the same entry the neglected terms are 0.6 to 2.3 times the leading ones there. Add to section 10.3.
2. *The guards of a test run were tested as functions on made-up folders only* (entry 18, weak points; `notes/15_round3_review_response.md` section 8). The path through the command line with a real manifest cannot be run before the freeze. Add to section 10.11, with whatever the check of the test path, made in parallel with this note, found.
3. *The repairs after the three reviews were reviewed by nobody but the agent that made them* (entry 18). Line 710 reads as if the response closed the reviews. Add to section 10.21, with the outcome of the checks that follow this note.
4. *The fixed sentences, the clauses and the comparator NN were never produced by the pipeline on a set of full size.* `notes/15` section 8: the rehearsal sets are too small to print a sentence other than "uninformative"; the analysis has scored NN on made-up tables and on folders of 2 or 3 orbits. Add to section 10.11.
5. *Worker counts.* Line 605 says that "any number from 1 to 12 gives the same results". Equal bytes were shown for 1, 3 and 5 on development orbits; `notes/14_round3_redteam_code.md` section 10 says that 8 or 12 workers could not be run. Section 5.1 below gives the wording.
6. *Fifty orbits of the opened family that the data acquisition of 24 December checked are named only in a sealed file*; whether one of them is among the 223 of set A was not checked (`notes/14_round3_redteam_leakage.md` section 7). Add to section 6.2 or 10.10.
7. *Line 675: "No script of the campaign read those angles for an orbit outside the development sets."* The leakage review could verify this by ids, file names and key names only, and says so. Reword: "No script found by the review reads ...; whether an agent looked at a stored angle cannot be seen from files."
8. *The threshold 0.80 of bar D3 was placed with the development ratio 0.546 in view* (entry 18). Line 704 says why the bar was added and not how its number was set. Add half a sentence.
9. *The records of set L are built anew at each call, with no stored copy* (`notes/14_round3_redteam_code.md` section 9); for H and U line 286 demands the stored copy. Add to line 286 or section 10.11.
10. *The scope leaves out a known class of linearly stable orbits* (63 of 101 of the equal-mass set, with measured radii 10 to more than 100 times the prediction). It stands in section 4 (line 237) and not in section 10. Add a line that points to it.

**H9 (minor). "Had the registered size" hides the factor.** Lines 882, 886, 906: "the predicted radius P had the registered size". For H this means abs(median x) at most 0.25, a factor of up to 1.78 at the median; the sentence of H does not give the factor (the sentences of U do). Repair: add "(within a factor 1.78 at the median)" to the sentence of H, or define "registered size" in line 518.

**H10 (minor). The sentence of U "met" does not say what the blindness of U leaves out.** Line 885 ends with the two branches of one construction. It does not say that the region, the ladder and the voiding conditions of U were set with six pilot orbits of the family in view (line 696). Repair: one clause in the sentence, or a line in the report beside it.

**H11 (minor). Fixed wording outside Appendix C.** Appendix C (line 863) says that it holds the fixed texts "word for word as the script holds them". The script also holds the fillers {size} ("The median x was ...: at the median P was too generous / strict by a factor ...") and {c3} ("One radius fixed from development data before the freeze (...) gave a median x of ..."), the reasons {why}, and the notes of the bars (`r3_analyse.py` 1444, 1449, 1470, 1474, 1315 to 1342). They are frozen with the script; the appendix is not complete. Repair: one sentence in line 863 that names them.

**No finding.** The protocol makes no claim of originality (lines 5, 710, 736 say that none is made). The words that the wording rules exclude do not occur; the two verdict words of the labeller never stand without "linearly"; the phrase of the owner about all time occurs twice, both times as the owner's wording or the name of a note (lines 11, 690). Sections 1, 10.12 and 11 state that a measurement over 2,000 periods cannot show regular motion for all time (lines 11, 690, 714, 719, 736). Every sentence of an informative verdict names the horizon.

### Part 4. Decisions of the coordinator

**D1 (major). Decision 15 of `LOGBOOK.md` entry 18 is not in the text, and three sentences stand against it (lines 608, 624, 632).** Section 5.1 gives the quotes and the new wording. One more point: the decision says "recorded per stage". The pipeline prints the number in the opening line of each stage and stores it in `stages.jsonl` for the neighbour stages that end without an error (`r3_run.py` 621, 818); for the stage `predict`, and for a neighbour stage that ends with jobs in error, no file holds it. The record must therefore be the coordinator's line in `LOGBOOK.md`, or the code must write it into `stage_starts.jsonl`.

**D2 (minor). Decision 13 is half in the text.** Line 593 says that the review notes are not hashed. It does not say that their SHA-256 are written into the logbook entry of the freeze. Repair: add to line 567: "The same entry records the SHA-256 of `notes/14_round3_redteam_*.md`, of `notes/15_round3_review_response.md` and of the notes of the checks made after them."

**D3 (minor). Decision 16 (no update of the owner page before the freeze) is not in the text.** It need not be; step 6 of section 8.4 could name the owner page among the texts written after the test (see F14).

**Found as decided.** Entry 16: hpro114 as the family not seen, blind until the freeze, with the weakness named (lines 25, 350 to 363, 674); hier114 as a development family that contains set R3 (lines 315, 341 to 348); the cap worded as an empirical limit with one tuned number and no mechanism (lines 142, 644); the six sets (line 293 to 300). Entry 17: the primary PE with the departure from the tie clause of decision 3(b), its reason and the figures 0.820, 0.814, +0.006, -0.006 to +0.018 (line 218); PN, the smaller of both caps and rho_cov x 0.637 with the cap as secondary readings (lines 168 to 170); comparators C1, comparator C2 and C0 (lines 150 to 152); the tuned numbers with their sources (lines 208 to 212); the cap seen at work on one family (line 644); the factor 1.7 at X from 4 to 8 as a stated risk for U (line 648); no bar "P beats one refitted radius" on H (line 648); weakly linearly unstable orbits (line 652); the two exclusion lists (lines 336, 345). Entry 18: decisions 1 to 12 and 14 (thirteen bars, lines 389 to 407 and 846; censored radii, line 700; top-rung condition of U unchanged, line 694; U1 at 0.30 and L2 at +0.03, lines 829, 830; level shift as a qualifying clause, lines 458, 537; second measurement with 8 of 12, lines 455, 473; one bar on H, lines 431, 833; the basis unchanged, line 666; the two candidates of set C2, line 327; `label_direct` for set A, line 620; the K and m disagreement as a counted abstention, lines 186, 465; hashing the stored list of U, line 836; predictions of all six sets and six seals in the logbook before any neighbour run, line 608).

### Part 5. Readability for replication

**R1 (minor). The text does not say how the test is run a second time.** The config fixes the output folder (`results/110_round3_test/test_run`), the config is on the manifest, the analysis refuses another folder (line 610), and line 615 says "A set is run once". A replicator who starts the commands of section 8.4 in the campaign folder resumes into the finished folders and computes nothing. Repair: add to section 8.4: "To run the test again, copy the campaign folder, remove `results/110_round3_test/test_run/` in the copy, and run steps 1 to 4 there with the manifest unchanged; on the campaign's machine and environment the six seals and every table must come out equal."

**R2 (minor). What "replicated" means on another machine is not said.** Line 633: a different build or machine changes "every draw direction, every neighbour run and the trailing digits of rho_geo, E_perp and P (up to about 3 %)". A rerun elsewhere is therefore a new sample of neighbours and gives other seals. Step 5 gives tolerances for the predicted radii only. Repair: add to section 9: "On another kind of machine a rerun is a new sample of the neighbours: predictions agree within the tolerances of step 5, measured radii within their sampling error (of the order of 0.04 dex, section 10.11), and a verdict whose statistic lies within that error of its bar can differ."

**R3 (minor). The commands of steps 2 and 3 are not written out.** Line 609 names the stages and the option `--seal`; the full lines stand in section 5 of the README of experiment 110 and in section 6 of `notes/15`, neither of which is on the manifest, and both differ from line 608 by `nice -n 5` and `-B`. Under line 624 "a run made with another command ... than section 8.4 names" is a deviation. Repair: one full command line per stage in section 8.4, and the wording of section 5.1 below for line 624.

**R4 (minor). Places where a replicator must read the code.** The percentile rule (F4); exact equality on a resonance line (F10); the fall rule (F9); the conventions of F12; the two streams of one bootstrap generator (line 439: in-scope orbits, then negative controls, drawn from the same generator in that order, `r3_analyse.py` 1352 to 1354); the label "on the state that the neighbour runs use" for sets other than A (line 224: the label of the frozen preparation, `r3_predict.verdict_of`). Section 3 is a description, and line 68 says so; the code review rebuilt K, m and rho_S2 from the text exactly and rho_geo, E_perp and P to 0.04 % to 3 % (line 666), which the tolerance of step 5 allows for.

**R5 (minor). The anchors of the test are in a file that is not hashed.** The checksum of the manifest and the six seals are in `LOGBOOK.md` (line 683 says so). The text does not say which entry. Repair: "the logbook entry of the freeze and the entry of the seals are named in the report".

## 5. Exact wording for the open decision

### 5.1 Decision 15 of entry 18: the number of worker processes

The decision: the number is free between 1 and 12 and recorded per stage; a run with another count than 8 is not a deviation.

**Section 8.4, line 605, now:**
> The config sets 8 worker processes; any number from 1 to 12 gives the same results on one machine and environment, because every neighbour is fixed by its seed (the code review compared rehearsal runs with 1, 3 and 5 workers and found predictions, selections, tables and neighbour records equal; `notes/14_round3_redteam_code.md`).

**Proposed:**
> **The number of worker processes is free between 1 and 12 and is no part of the registered design.** The config sets 8 as its default; the option `--workers n` may be given to any stage, and n may differ from stage to stage and from set to set (the pipeline refuses a number outside 1 to 12). A run with another number than 8 is not a deviation. The number used is recorded for every stage of every set: the pipeline prints it in the opening line of the stage, and the coordinator writes it into `LOGBOOK.md` with the time at which the stage was started. On one machine and environment the results do not depend on it, because every neighbour is fixed by its seed: rehearsal runs on development orbits with 1, 3 and 5 workers gave equal predictions, selections, tables and neighbour records (`notes/14_round3_redteam_code.md`, section 4). Runs with 8 or 12 workers were not compared before the freeze; the seals and the recomputation of step 5 are the check. The line "workers 8 (at most 12)" of Appendix A gives the default and the cap of the config.

**Section 8.4, lines 601 to 603 and 608, now:**
> `PY=.env/bin/python; E=experiments/110_round3_test; C=$E/config_round3.json`
> `for s in A D C2 L H U; do $PY $E/r3_run.py --config $C --set $s --stage predict --workers 8 --manifest-sha256 $M; done`

**Proposed:**
> `PY=.env/bin/python; E=experiments/110_round3_test; C=$E/config_round3.json; W=<a number from 1 to 12; 8 is the default of the config>`
> `for s in A D C2 L H U; do $PY $E/r3_run.py --config $C --set $s --stage predict --workers $W --manifest-sha256 $M; done`

**Section 8.6, line 624, now:**
> a run made with another command, config or code than section 8.4 names;

**Proposed:**
> a run made with another script, stage, config or code than section 8.4 names (the number of worker processes between 1 and 12, the options `-B` and `nice`, and the redirection of the console output are free and are no part of the command in this sense);

**Section 9, line 632, now:**
> **Wall time**: 13.0 to 13.6 hours with 8 worker processes on the campaign's machine (Apple M4 Pro, 10 performance and 4 efficiency cores). A run with 12 workers was never made; 8.6 to 9.0 hours is a lower bound for it.

**Proposed:**
> **Wall time** depends on the number of worker processes, which is free between 1 and 12 and recorded per stage (section 8.4): 13.0 to 13.6 hours if every stage uses 8 on the campaign's machine (Apple M4 Pro, 10 performance and 4 efficiency cores), and 101.6 to 106.2 hours with 1. A run with 12 workers was never made; 8.6 to 9.0 hours is a lower bound for it.

**Appendix B, one more row of the second table:**
> | The number of worker processes | Free between 1 and 12 and recorded per stage; another number than 8 is not a deviation (`LOGBOOK.md` entry 18, decision 15) |

None of these sentences holds a phrase that `test_r3_protocol.py` asks for or forbids; the phrase "at most three times" (asked for by the test) is kept in the wording of F3.

## 6. The findings in one table

| Id | Severity | Lines | In brief | Repair needs |
|---|---|---|---|---|
| F1 | blocker | 453, 455, 473, 609, 624 | set U can be voided by leaving out or mistiming the stage `second` | text |
| F2 | blocker by the letter; rare | 391, 395, 402, 404, 407 | exact ties of A1, C2-2, L2, U2 fall by rounding | text (or one line of code) |
| F3 | major | 463, 615 | "at most three starts": the count is open and cannot be audited | text |
| F4 | major | 50, 384, 411, 612 | percentiles undefined; no rule when the recomputation differs | text |
| F5 | major | 569, 611, 615, 624, 626, 733 | effect of a deviation; all six sets to the end; a rule that the lock forbids | text |
| F6 | major | 68, 371 | text or script, for the analysis | text |
| F7 | major | 449, 807 | "0.333333" against 1/3 | test file and text, or text |
| F8 | major | 463, 807 | "fewer than 1 of its 32" | test file and text |
| F9 to F16 | minor | see above | fall rule; exact line test; tolerance; forms of reported numbers; strata; scope of the wording rules; `--conclude`; lost label job | text |
| C1 to C9 | minor | see above | probabilities of two simulation runs; A3; six families; ratio; two cross-references; header; distances; one word in the list file | text |
| H1 | major | 724, 902 | "and not beyond them" where L met or U was level only or undecided | one string, or the pattern rule |
| H2 | major | 719, 722, 725 | "Meaning" paragraphs say "holds up", "describes", "says how far" | text |
| H3 | major | 546, 886, 906 | "only 'met' is called transfer" against "the size ... transferred" | text |
| H4 | major | 524, 538, 899 | sampling clause on every "not met" of L | one condition, or text |
| H5 | major | 175, 481, 535, 676, 897 | "every measured development orbit" | text |
| H6 | major | 17, 518, 866 | the printed rule drops "at least half of" | one string |
| H7 | major | 718, 900 | full-pass sentence without the tuning | one string |
| H8 | major | 142, 605, 644, 675, 679 to 688, 704, 710 | ten limits not stated in section 10 | text |
| H9 to H11 | minor | see above | "registered size"; blindness of U; fillers outside Appendix C | text |
| D1 | major | 605, 608, 624, 632, 751 | decision 15 not in the text | text (section 5.1) |
| D2, D3 | minor | 567, 593 | decisions 13 and 16 | text |
| R1 to R5 | minor | 610, 615, 633 and see above | how to run the test again; what "replicated" means on another machine; full commands; places that need the code; which logbook entry | text |

Repairs that change a file other than the protocol: F7 and F8 (`test_r3_protocol.py`, lines 154 and 156; a file of Part 2 of the freeze list); H1, H6, H7 and, if the code route is taken, H4 and F2 (`r3_analyse.py`; then Appendix C by `--print-sentences`, the tests, and the rehearsal of section 8.1 step 5, because the checksum of the code changes); C9 (`FREEZE_FILES.txt`). Every other repair is a change of the protocol text alone. After any change of the text, the six cases of `test_r3_protocol.py` named in section 3 must be run again: they ask for exact phrases and forbid others.

## 7. Limits of this note, and its weakest point

- **Weakest point.** The search for freedom was made by one reader in one pass of about an hour, with the code opened only where the text raised a question. The parts of the code that were not opened (`r3_predict.py` apart from the scope function, `r3_caps.py`, `r3_sets.py`, the Markdown writer of the analysis, the two frozen modules of the earlier freeze) can hold differences from the text that this note does not list. The two blockers were confirmed by reading the code paths, not by running them: no stage of a test run can be started before the freeze, and the rehearsal was not run by this agent.
- The chance of the tie of F2 is a rough estimate from the development spread of the statistic, not a simulation.
- Line numbers refer to the text as read; a repair moves them.
- The check of the test path through the command line, and the check that every repair is in the code, were made by other agents at the same time; this note does not know their findings, and limits 2 and 3 of H8 should be worded with them.
- Proposed sentences were written to keep the phrases that `test_r3_protocol.py` asks for and to avoid the words it forbids; they were not inserted and the test was not run on them.
- Not reviewed by a mathematician or a statistician.

## 8. Files

| File | What |
|---|---|
| `notes/16_prefreeze_coldread.md` | this note |
| `results/registry.csv` | one row |

SHA-256 of `PROTOCOL_ROUND3.md` as read (909 lines, unchanged between 12:20 and 12:36 GMT): `b577a8dc13b51bfa7863dff4f964df828ec3937a97835778436905d58222c888`. Nothing else was written. No scratch file was made; no `__pycache__` folder was created.
