# Experiment 137, the analysis half: README section

*Written 27 December 2026 by an AI research agent (task label `analysis`) for the coordinator. DEVELOPMENT PHASE of round 4. This file is not the protocol and not a result. Not reviewed by a mathematician or a statistician. It is written as a file of its own so that the agent of the run stages can write its section without a collision; the coordinator may join the two. Paths are relative to the campaign folder.*

**Note of the task `rehearsal`, 27 December 2026, after `LOGBOOK.md` entry 28.** `README.md` of this folder is the complete description of the pipeline now; this file is kept as the analysis agent's account of its choices. The following points of it no longer hold, and `README.md` section 7 says what replaced each:
- Section 4, choice 5 and section 5 (a set whose T3 words are withdrawn): the fragment, the row of the word table and the slot value "not read" are fixed by the lock now (section 6, PL-62; entry 28, decision 3). The text `OWN["t3_withdrawn"]` is gone; the fragment is `LOCK["labels_withdrawn"]`.
- Section 4, choices 21 and 22 (reading vi of H1): the lock widened the reading (PL-61). "At most" is printed when a bound below is not smaller than the lower middle value, "at least" when a bound above is not larger than the higher middle value, and a median with both is "bounded on neither side" and reads "beyond the registered limit".
- Section 4, choice 2 and the order fragment: the condition on few radii is read before the narrow set, and the words on the half width are left out with fewer than 2 radii (PL-64).
- Section 4, choice 28 (cuts): the hours of a cut made after the main runs are the projection of the step before the cut in `cost_after_main.json`; the ceiling printed is that of the config, 240 CPU hours (entry 28, decision 1).
- Sections 1 to 3: made-up tables may also lie under `results/137_round4_test/rehearsal_dev/made_up_outcomes/`. The five examples under `results/137_round4_test/rehearsal_tables/` were written with the analysis code as it stood at 16:59 GMT. *(This point said that they were not written again. They were written again at 21:31 GMT by the task `pipeline-repair` and at 22:28 and 22:41 GMT by the task `sentence-fix`; case 5 there prints the fragment of the lock for withdrawn words.)*
- Section 6: the lock file was rebuilt twice more (17:43 and 17:55 GMT); the tests pass against the file of 17:55 GMT (SHA-256 beginning `b31e42afcedd`).
- Section 8, second point: the analysis has now read tables written by the run stages (`README.md` section 5).

**Note of the task `pipeline-repair`, 27 December 2026, after `LOGBOOK.md` entries 29 and 30 and three adversarial reviews.** The lock is registered (SHA-256 beginning `dfea75e3eefc`, entry 29); `README.md` names it in full and is the description that holds. The three checksums of unregistered lock files in section 6 are cut to their first 12 digits, as entries 28 and 29 ask. Further points of this file that no longer hold; `README.md` section 7 says what replaced each:
- Section 3: a test run also refuses every config but `experiments/137_round4_test/config_round4.json`, and refuses while a figure of simulations S1, S2, S5 or a fixed reading that a set in the plan needs is null.
- Section 4, choice 6 (T3 not decided): withdrawn. The slot {d3} is the difference of evaluation 1, as the lock says; the labels fragment has no slot {values}.
- Section 4, choices 20 and 28 (number formats): a bar statistic is printed with as many digits as show the side of its bar; {h} of the cut sentence has one decimal.
- Section 5: the text "Every set: ..." of lock section 4.3 is printed; three texts were added to `OWN` (`H_left_out`, `H2_cut_3`, `S5_no_figure`); the layout of `simulation_figures.S5` has the key `no_figure_by_the_rule_of_row_S5`; a null entry is refused in a test run and listed as absent outside one.
- Section 7, "Guards tested" and the counts of tests: `test_r4_analysis.py` holds 98 tests now.
- In a rehearsal every sentence carries a mark in square brackets before it.

**Note of the task `sentence-fix`, 27 December 2026, after `LOGBOOK.md` entry 33.** `README.md` section 7.3 is the account that holds. Further points of this file that no longer hold:
- Section 5 ("the standard deviation of S1 in the order text") and section 6 ("the clause of S1"): up to `r4_sentences 1.2` the clause of simulation S1 and its standard deviation were parts of the order text, which the fragments "met" and "did not meet" use. Since `r4_sentences 1.3` the fragment of an order bar that is "not decided" carries them too (the clause when the window of evaluation 1 holds), after its values and inside the brackets, as lock section 11, row S1, asks of every T2 sentence of the first form (`LOGBOOK.md` entry 33, decision 2). The place of the two texts in that fragment is a reading that the lock does not fix.
- Sections 1, 6 and 7, the counts: `test_r4_analysis.py` holds 100 tests, and `--write-examples` writes six examples (232 files); the sixth, `case_06_order_not_decided_near_the_bar`, is for the changed fragment.
- The module docstrings of `r4_analyse.py`, `r4_conclude.py` and `r4_sentences.py` no longer say "Not reviewed."; they name the readings of `LOGBOOK.md` entries 32 and 33. `r4_stats.py` was not edited: its docstring still names entry 27 before the lock under "Which text holds" and says "compared with the lock as built after entry 27"; the order that holds is that of `README.md` (entry 33, decision 18, leaves the file as it is).
- The percentile arithmetic is that of `r4_stats.percentile` (the frozen round-3 form), not numpy's own order of operations (`INTERFACE.md` section 6.1 as corrected; entry 33, decision 11).

**Which text holds.** The registered lock with `LOGBOOK.md` entries 29 to 33 (see `README.md`), then `notes/19_round4_design.md`, then `INTERFACE.md`. Section 6 below says which files of the lock this code was first read against.

## 1. Files

| File | Content |
|---|---|
| `r4_stats.py` | Pure functions, one per statistic, each with the sentence of the lock that it implements in its docstring. No file access, no clock; a random generator is handed in. numpy only. |
| `r4_sentences.py` | The fixed sentences as templates. `LOCK` holds the texts copied from the lock with the slots written as the lock writes them; `OWN` holds texts that the lock names without fixing their words (section 4). |
| `r4_analyse.py` | The analysis of one set: guards, seal check, tables, bars over the five evaluations, words, readings with no verdict, intervals, sentences; writes `<set>/analysis/r4_analysis_<set>.json` and `.md`. |
| `r4_conclude.py` | Patterns over N1 and N2, mark for transfer, combination sentence, the rule that the campaign names, set sentences with the clause of the control check, the horizon part H1 to H4, the sentences of the cuts; writes `r4_conclusion.json` and `.md`. |
| `test_r4_analysis.py` | 92 tests on made-up tables and on the round-3 record of sets L and U; with `--write-examples` it writes the made-up example runs. |
| `results/137_round4_test/rehearsal_tables/` | Five made-up example runs with their analyses and conclusions. Every file there begins with or carries the words "made-up tables; no orbit was measured". |

## 2. Commands

```
PYTHONDONTWRITEBYTECODE=1 .env/bin/python -B experiments/137_round4_test/r4_analyse.py --config C --set S --anchor A
PYTHONDONTWRITEBYTECODE=1 .env/bin/python -B experiments/137_round4_test/r4_conclude.py --config C --anchor A
PYTHONDONTWRITEBYTECODE=1 .env/bin/python -B -m pytest experiments/137_round4_test/test_r4_analysis.py -q
PYTHONDONTWRITEBYTECODE=1 .env/bin/python -B experiments/137_round4_test/test_r4_analysis.py --write-examples
```

The last lines are `set S: form R: <word>; form V: <word>` and `conclusion: form R: pattern <letter>; form V: pattern <letter>; combination: <case>; named rule: <V, R or none>`. The tests write only into pytest's temporary folder.

## 3. Guards

- `RFI_UNSEAL_LOCKBOX` set: both scripts stop on import.
- **Phase `test`:** both scripts refuse unless `ROUND4_FREEZE_MANIFEST.txt` exists, every line has the form `<SHA-256><two spaces><path>`, it lists the four analysis modules, the three rule files and the config, no listed file differs from its checksum, and the SHA-256 of the manifest stands in `LOGBOOK.md`. The anchor must have the SHA-256 given with `--anchor`, that SHA-256 must stand in `LOGBOOK.md`, and the anchor must name this manifest and this config. The seal of the set is formed again from the recipe of `INTERFACE.md` section 4 (nine lines) and compared with `predictions.sha256`, with the anchor and, for lines 7 to 9, with the manifest. Output root: `results/137_round4_test/test_run` and no other; `--root` and `--boot` are refused.
- **Phase `development_rehearsal`:** every set of the config must be a development stand-in from `results/110_round3_test/test_run`; output root `results/137_round4_test/rehearsal_dev` and no other; seal and rehearsal anchor are checked; no manifest is needed.
- **Phase `made_up_tables`** (a config that the test file writes): tables under `results/137_round4_test/rehearsal_tables/` or outside the campaign folder; no seal exists and none is checked.
- **Outside a test run** a config that names `results/131_round4_families`, `results/133_round4_pilot` or `results/130_round4_design/families` is refused, and so is a table with an orbit id that begins with `r4n1`, `r4n2`, `r4n3`, `r4k` or `r4u4`. In every phase the analysis opens only the config, the manifest, the logbook, the three rule files (for their checksums) and files of the run folder; of those it reads `predictions.csv`, `selection.json`, `orbit_table.csv`, `share_curves.csv`, the horizon tables, the plan and cost files, and, for checksums only, `prep.jsonl`, `predict.jsonl`, `second_input.jsonl`, `second_code.csv`.
- The config's bar values are compared with those of the lock as `r4_stats.py` holds them; a difference is refused. A T3 band that is not one of 0.03, 0.04, 0.05, 0.06, 0.08, or a null band with a null withdrawal, is refused. A deciding scored orbit with a label of the T3 opponents that is not a finite number stops the analysis of the set.
- The sealed columns of `predictions.csv` must stand unchanged in `orbit_table.csv`; radii are taken from the sealed file. rho_50 is formed again from `share_curves.csv` (whole numbers `n_regular_v2 / n`) and compared with the table; a difference is recorded and printed as a warning, and the verdicts are those of the share curves.

## 4. Sentences of the lock that could not be implemented without a choice

In each case the reading was taken under which a claim is harder to reach, or, where no claim depends on it, the plainer one. Every choice is marked "CHOICE" in the code.

**Bars and words**

1. *Median of an even count ("the mean of the two middle values").* Computed as `a + 0.5 x (b - a)`, the arithmetic of the frozen `r3_analyse.expanded_percentile`, which the lock names. `(a + b) / 2` and `numpy.percentile` can differ from it in the last digit. With this arithmetic the round-3 values are reproduced exactly.
2. *T2, "a half width of log10 rho_50 of 0 over the orbits that enter x".* The lock does not name the evaluation. It is read in all five; one evaluation with a half width of 0, or with no orbit that enters x, gives "order could not be tested".
3. *T3, "With no fitted orbit".* T3 "could not be tested" when a scored orbit has no fitted orbit, that is, with fewer than two deciding scored radii inside the ladder. Consequence: the row "met, met, could not be tested" of the word table cannot come from a table, because T2 is met only with at least two radii inside the ladder. The row is implemented and tested through the functions.
4. *Rule Q, the sign terms.* The sign and indicator columns are not standardised; "sign times abs(eps_in)" uses the standardised abs(eps_in). With the intercept and the sign column in the design the fitted values are the same as with the raw product.
5. *T3 with the words "ahead" and "behind" withdrawn.* The T3 word is "not read", the word of the form is "size and order", the slot {t} reads "not read", and the fragment is the text `OWN["t3_withdrawn"]`, which the lock does not fix.
6. *T3 not decided.* The slot {d3} of the fragment holds the {values} text of PL-44 ("{v} in evaluation 1; {lo} to {hi} over the five evaluations").
7. *The 5 % fragment.* {k} and {n} are the numerator and the denominator of the rule (failed predictions in both). The fragment is printed when T1 is not met and evaluation 1 counts as not met by the 5 % rule; with T1 not decided the fragment "has no decided size bar" is printed with the five outcomes.
8. *"Set {S} is uninformative{ for form X}".* With condition 1 or 2, or condition 3 for both forms, the sentence is printed without " for form X" and no set sentence is printed. With condition 3 for one form the set sentence is printed with the fragment "gave no reading ..." for that form. The variant " for form X" is implemented and printed nowhere, because "no statement about {family} is made" would not hold while the other form has a statement.
9. *{family}.* The entry "Family" of the table of lock section 4.2.
10. *{n} of the set sentence, and "more than half of the deciding orbits" of the cap clause.* Both count the deciding scored orbits. The cap clause is read on whole numbers, 2 x k > n, with the sealed seed-1 flag.
11. *The clause of the control check.* It is added to the set sentences of N1, N2 and N3, joined to the fragments of its form with "; ". If set K was not run or not analysed, the clause "gave no decided reading" is carried.
12. *W.* A linearly unstable orbit is measured when the table marks it complete and its share curve holds every rung with 32 neighbours. Bins: 1.01 and 1.1 belong to the bin that begins with them, 2 belongs to "1.1 to 2". The alternative "bar W not testable: ..." is printed with the beginning "Set {S}, linearly unstable orbits: ". For N2 with no measured linearly unstable orbit that is not hierarchical, the bins printed are those of the hierarchical orbits. Multipliers are printed with four decimals below 1.1 and three significant digits from 1.1.
13. *Second code beyond T_text on more than 5 % of the selected orbits (design 6.4).* Read on whole numbers: 20 x (orbits beyond T_text) > (selected orbits for which the second code was asked). The analysis then appends the words "the text did not fix the prediction within the registered tolerance" and changes no bar.
14. *A radius that is not a positive finite number* counts as "no finite radius": no x, counted in the 5 % rule. NaN is wrong on every near pair; plus infinity is "yes at every rung" (the lock says a form is never infinite).
15. *No orbit enters the medians.* The outcome of T1 in that evaluation is "split" unless the 5 % rule holds (it holds whenever no scored orbit has a radius).
16. *No near pair.* A difference of shares has no value; T2 and C count as not met in that evaluation and T3 reads "level". This can occur only with no scored orbit or a ladder with gaps of more than one decade.
17. *Evaluations 3 and 4.* The factors are 1 - T_own and 1 + T_own. A T_own below 1 % or a T_text below 1e-4 is refused, since the rule of the lock ("the larger of") cannot give one.
18. *Quotients.* A difference of two shares is decided as one quotient of whole numbers in double precision, as the lock says. A test compares the verdict with exact fractions for every count up to 800 near pairs and every band.

**Patterns, mark, combination**

19. Pattern A: the {t} of a set with the word "met in full" is "ahead". Pattern B: an O? set reads "it could not be tested" or "it was not decided" by its T2 word. A not-seen set that was not run for another reason than the gate has no fixed sentence: `r4_conclude.py` stops with a message.
20. The number formats are those of round 3: three decimals; a sign on medians of x, differences and changes; two decimals for factors, spreads and the ratio of H2; infinite medians as "minus infinity" and "plus infinity".

**Horizon part**

21. *H1 with bounds (entry 27, decision 4).* The code follows the six readings of lock section 7 (PL-52), each quoted in the docstrings of `horizon_scored`, `horizon_change`, `median_with_bounds` and `h1`. No choice was needed beyond the next point.
22. *Equal values in the middle of a median (reading vi).* An orbit entered as a bound whose bound equals a middle value counts as a middle value, so that "at most" is printed, and H1 reads "beyond the registered limit", whenever the order of equal values could put a bound below in the middle.
23. *{sets} of the H1 sentence* is the names of the families that enter, joined by " and " ("N2 and N3"). {F} is printed with two decimals.
24. *Conditions.* L, E, R, C and the count of (d) are taken over the neighbours of every planned orbit of the list in force; a neighbour without a label at a horizon is left out of the sums; a family whose horizon tables do not exist has no scored orbit, so that condition (a) holds; "planned" is the number of rows of `horizon_table.csv` with a rank below the list in force (24 or 16; N1: 8).
25. *An N1 reading that its own conditions void* has no fixed sentence in the lock. The text `r4_conclude.N1_VOID` is printed.
26. *H2.* The scored orbits are pooled in the order N2, N3, each in the order of its table; one call `rng.integers(0, n, size=(n_boot, n))` of the stream `[seed, 4]`.
27. *H4.* Evaluation 1 only; near pairs among the planned rungs of each orbit; C0 and the two opponents are refitted on the horizon orbits at each horizon. No verdict.
28. *Cuts.* The slot {Part} is not fixed by the lock; the five texts are `r4_sentences.CUT_PARTS`. {h} is printed without decimals. For a cut after the main runs the hours are read from `cost_after_main.json` (a step with the keys `cut` and `projected_cpu_hours`, else `terms.projection`).

**Intervals and readings with no verdict (they decide nothing, except the interval of H2)**

29. Two-stage intervals as `PROTOCOL_ROUND3.md` 7.5: orbits resampled (stream `[seed, 1, set number]`; the weights of the deciding scored orbits, then from the same generator those of the measured linearly unstable orbits) and cells resampled (stream `[seed, 2, set number, number of the coordinate pair]`; 4 x 4 cells from `sets.<S>.cell_coords`; not computed with fewer than 32 deciding scored orbits). C0 is refitted inside every resample. The predictions of rule Q and rule N for an orbit are those of the full set; which of the two is the opponent is chosen again inside every resample. Strata: `[seed, 5, set number, stratum number, level number]`, at most 2,000 resamples. Shuffles: `[seed, 3, set number]`, `n_shuffles` permutations per form, form R first.
30. rho_p: the rank correlation between log10 rho_50 minus the prediction of rule Q for it and log10 of the predicted radius minus the prediction of rule Q fitted to the predicted radii, each without the scored orbit, over the orbits with a radius inside the ladder (at least 12).
31. The division of N2 by turning number: a member whose light pair revolves (turning number not 0) against one whose light pair swings (0), over the in-scope orbits measured.

## 5. Texts that the lock names without fixing their words

They stand in `r4_sentences.OWN`, `r4_sentences.CUT_PARTS`, `r4_sentences.FAMILY` and `r4_conclude.N1_VOID`, and should be copied into the protocol or replaced there: the scope clause, the censored-radii clause, the flag counts, the large-displacement qualification per form (the words of `PROTOCOL_ROUND3.md` 7.10), the N1 clause on candidates that are not closed, the N2 clause on hierarchical members, the standard deviation of S1 in the order text, the sentence on two forms with the same radius on a set, the abstention clause, the T3 fragment for withdrawn words, the bins of W with the figures of S9, the clause on linearly unstable orbits left out, the sentence for a set that the gate kept out, the five {Part} texts of the cuts.

**Keys of the config that the analysis reads and that are null or absent now** (the analysis prints no clause whose figure is absent and lists the absence in the `.md`):
`simulation_figures.S1 = {"by_quota": {"64": {"p_lo", "p_hi", "sd"}, "48": {...}}}` (`p_lo` null when S1 holds no stand-in family in the window); `simulation_figures.S2 = {"clause": text}`; `simulation_figures.S5 = {"clause_K": text, "clause_C": text}`; `fixed_readings.one_radius_from_all_development_families` (a number); `fixed_readings.label_rule_fitted_on_pilot_orbits.<S> = {"x": [[column, transform], ...], "intercept", "coefficients"}` (log10 of the radius, linear in the transformed labels). The manifest must list `r4_stats.py`, `r4_sentences.py`, `r4_analyse.py`, `r4_conclude.py`, the three rule files and the config.

## 6. Reconciliation with the lock

The code was written against `PREPILOT_LOCK_ROUND4.md` of 15:13 GMT (SHA-256 `d9516a62...`) and `LOGBOOK.md` entry 27, and then read again against the lock as built after entry 27. That lock was replaced on disk three times while this section was written, on 27 December 2026:

| On disk from (GMT) | SHA-256 |
|---|---|
| 16:26 | `05f8f6b2cc5f` (first 12 digits) |
| 16:51 | `c56a0bdcae99` (first 12 digits) |
| 16:55 | `bdddcf43892b` (first 12 digits) |

The 92 tests and the comparison of the quotes were run against each of the three files with the same outcome. What differs between the three files was not looked for beyond that (no copy of the earlier ones was kept); none carries a correction tag above PL-58. At 16:58 GMT none of the three checksums stood in `LOGBOOK.md`, which ended at entry 27. If the lock changes once more, the test `test_templates_stand_in_the_lock_letter_for_letter` shows every template that no longer stands in it; the quotes in the docstrings are compared by the scratch script `check_quotes.py` (section 7), which is no part of the tests.

- **T3 band (decision 1).** The band and the withdrawal are config values per set; the analysis does not run S3. A band outside 0.03, 0.04, 0.05, 0.06, 0.08 is refused. The lock fixes no fragment for a set whose words are withdrawn ("T3 is printed as a number with its interval and the highest word is 'size and order'"): choice 5.
- **Second form of T2 (decisions 2 and 3).** It does not exist in the code as a bar. The ratio of half widths is printed as a number with no verdict. A set with s below 0.5 reads "order could not be tested" and cannot reach the mark.
- **H1 (decision 4).** Statistic, counts, share, medians per set and per band, and the two sentences (H1 and the N1 reading) are those of lock section 7 with readings (i) to (vi). They were first taken from the edit script of build run 1c (`experiments/135_round4_lock/design_edits_e.py`) while the lock was being built, and then found letter for letter in each of the three files above.
- **PL-32 (decision 6).** The sentence on two forms reads "at most to twice the chance of one form, and not at all where the two forms give the same radius".
- **Tolerances (decision 8).** Evaluations 3 and 4 use 1 - T_own and 1 + T_own; a config with T_own below 0.01 or T_text below 1e-4 is refused, because the rule of the lock cannot give such a value. The values are read from the config (0.0111 and 1e-4 now; both are read again after rule amendment 1).
- **Quotes.** The quoted sentences in the docstrings of `r4_stats.py` were compared with each of the three files above by a script (`/private/tmp/claude-501/s/728465154207/scratchpad/r4pipeline/analysis/check_quotes.py`) (quotation marks, line breaks and emphasis marks set aside): 90 quoted pieces stand in the lock, the logbook or `PROTOCOL_ROUND3.md`; the 11 pieces that the script did not find are words of the docstrings themselves that stand between two quotes.
- **Sections of the lock that the analysis implements:** 3.4 (rho_50), 4.3 (status clauses), 5 (every bar, the tolerance rule, uninformative, flags), 6 (words, sentences, patterns, mark, combinations), 7 (horizon part), 10 (the sentence of a cut), 11 (the clause of S1; the band as a config value).

## 7. What was checked, and how

- 92 tests pass (`test_r4_analysis.py`; about 11 seconds).
- **Round 3.** On the round-3 record of sets L and U, rho_50 and its code, the near pairs, the near pairs right of P, the median and the half width of x, the cut and the count of C0, the difference to C0, the spread, the ratio of half widths, the bars L1, L2, U1, U2, the same statistics of two more candidates, and the interval of the median x and of the share of near pairs right with the frozen stream equal the frozen values under `results/110_round3_test/test_run/<set>/analysis/` as doubles (`==`). The interval of the difference to C0 agrees to 1e-15.
- **T3.** Rule Q with 10 coefficients and rule N on sets L and U give the near pairs right, the opponent and the differences of forms R and V of `results/134_round4_sims/stat_review/cases.json`, which another agent computed with other code.
- **Bar C and the control check on development data.** The round-3 record of set U read as control U4 gives shares of 0.845 and 0.746 and a difference of +0.099, the development value that the lock states; set L read as control K gives a median x of form R within 0.010 of that of the registered P.
- **Words and sentences.** Every combination of T1 outcomes over five evaluations (243), of T2 and T3 words gives one word, one class and one text of fragments; every row of the word table but one comes from a made-up table for N1, N2 and N3 (the exception is choice 3); every row of the pattern table and all 25 pairs of classes, with each reason for a set without a level, come from made-up tables; the four combination sentences, "on one family only", a set not run, U4 cut, a quota of 48, withdrawn words, the three conditions of "uninformative", the 5 % rule and its precedence are tested. Every template of `LOCK` stands in the lock file as written.
- **Random made-up tables.** A scratch script (`/private/tmp/claude-501/s/728465154207/scratchpad/r4pipeline/analysis/fuzz.py`) analysed 400 made-up sets with random sizes from 1 to 64 orbits, censored radii, technical failures, abstentions, infinite and tiny radii and failed predictions: none raised an error, every form got one word and one class, and no sentence kept an unfilled slot. With the registered 10,000 resamples and 2,000 shuffles the analysis of one set of 64 orbits took 2 to 3 seconds.
- **Edge cases tested:** zero near pairs; every radius censored below or above; s exactly 0.5; an even count for a median with infinite middle values; ties; a failed opponent fit (rule Q takes rule N on every orbit); one radius inside the ladder; exactly 5 % and exactly 10 %.
- **The two guarded paths in scratch copies.** Phase `test` was run from the command functions in a temporary tree that stands for the campaign folder, with a made-up manifest, logbook, anchor and seals and made-up tables: one refusal after another (no manifest; a file not listed; the manifest checksum not in the logbook; no anchor; the anchor checksum not in the logbook; `--boot`; a module changed; a rule file changed), then the analysis of five sets and the conclusion. Phase `development_rehearsal` was run the same way with stand-in names, seals and an anchor, and with a sealed file changed afterwards.
- **The seal recipe against the run stages.** On the stage-1 files that the run stages wrote for development stand-ins under `results/137_round4_test/rehearsal_dev/` (read only), `r4_analyse.check_seal` formed the nine lines again and they equal `predictions.sha256`: `Kdev`, `U4dev` and `N2dev` of a rehearsal start of about 16:30 GMT (seals `76ceeefe...`, `2e065b19...`, `5eaf0771...`), and `Kdev` of the start that replaced it (seal `5de23fc0...`, 16:53 GMT). `predictions.csv` and `selection.json` of these sets hold every column and key that the analysis reads, the T3 columns and strata of `N2dev` included. The folder of the first start no longer exists.
- **Guards tested:** refusal of a test run before the freeze (both scripts); refusal of round-4 ids, of a config that names a round-4 list, of a stand-in that is not one, of changed bar values, of a root inside the campaign folder; the unseal variable; the seal recipe on made-up files, with a changed twist entry and a wrong anchor; a changed sealed column.

## 8. What was not checked

- The test path with the manifest of the campaign: no manifest exists. The path was run in a scratch copy with a made-up manifest only (section 7).
- The rehearsal on development stand-ins through `r4_run.py` beyond stage 1: the rehearsal of the run stages was at its stage 1 when this file was written, so that no `orbit_table.csv`, `share_curves.csv` or horizon table written by the stages was read by this code. Their formats were read from `INTERFACE.md` and from `r4_tables.py`. The first analysis of a stand-in through `r4_run.py --stage analyse` is therefore the first run of the two halves together.
- The 12- and 9-coefficient designs of N2 and N3 on labels of a real family: no development family has a signed label or a resonance. They were run on made-up labels only.
- The horizon part on records of long runs: made-up horizon tables only.
- The intervals with cells resampled against round 3 (the round-3 script draws the weights of the negative controls from the cell generator as well; the streams of round 4 differ by design).
- No statistician and no mathematician has read the code.
