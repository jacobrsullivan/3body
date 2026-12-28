# Experiment 141: the independent recomputation of the round-4 analysis

Written 28 December 2026 by an AI research agent (task label `recompute-build`) for the coordinator of the campaign (Claude, an AI system). Built and tried on development records and made-up tables only. No file of the test run (`results/137_round4_test/test_run/`, `results/137_round4_test/manifest_checks/`) was opened, listed in detail, hashed or read for this work. Nothing in this folder is a test result. Not reviewed by a second agent. Paths are relative to the campaign folder.

## 1. What it is

`recompute.py` forms the round-4 analysis a second time from the stage tables of a run, with code written from the text of `PROTOCOL_ROUND4.md`, and `rc_compare.py` compares its output with the analysis files that the pipeline of experiment 137 wrote. It is the step of protocol section 13.5, part (b), as far as the stage tables carry it, with the check of the config checksum of part (a). Neither file imports anything from `experiments/137_round4_test`; `recompute.py` stops if a module of that folder is loaded. Neither file is on `ROUND4_FREEZE_MANIFEST.txt`, and nothing on that manifest was changed.

| File | Content |
|---|---|
| `recompute.py` | the statistics, the checksum checks, the command line (1,831 lines) |
| `rc_compare.py` | the comparison with `r4_analysis_<set>.json` and `r4_conclusion.json`; it holds no statistic (752 lines) |
| `results/141_round4_recompute/frozen_v1/` | the first version, its SHA-256 and time, its outputs, and the first comparison |
| `results/141_round4_recompute/development_records/` | outputs and comparison reports of the final version on every development record |
| `results/141_round4_recompute/differential_trial/` | the two scratch scripts of the trial of section 5.4 and its summary |
| `results/141_round4_recompute/SHA256.txt` | checksums of the files of this experiment |

## 2. What it recomputes, and what it does not

**Read:** per set `predictions.csv`, `selection.json`, `orbit_table.csv` (the column `complete`, the columns of `rho_50` and the flags for checks, the re-check counts), `share_curves.csv`, `predictions.sha256`, `tables_meta.json`, `stages.jsonl` (checksums of tables only), `not_run.json`; for N1, N2, N3 `horizon_plan.json`, `horizon_table.csv`, `horizon_neighbours.csv`, `share_curves_long.csv`; in the root `seals_anchor.json`, `cost_after_main.json`; the config. With `--compare` also the pipeline's `analysis/r4_analysis_<set>.json` and `r4_conclusion.json`. It opens no `*.jsonl` record of a neighbour, no list of a family and no pilot file; the ladder is the one of `selection.json`.

**Recomputed per set and form** (protocol sections in brackets): the share of every rung as regular / sampled; `rho_50` and its code (4.4), compared with the table; the flags "tail" and "re-crossing" (4.4); the near pairs (2); the five evaluations with `T_own` of the config (7.1); x and its bounds, the low and the high median, the 5 % rule, the outcome of each evaluation, T1 over five evaluations, side and factor (8.2, 8.7); the spread s, C0 with its tie rule, the half widths, T2 with "could not be tested" for few radii and for a narrow set, the window of the S1 clause (8.3, 9.2); the opponents Q and N fitted without the scored orbit, with the designs of the config, the fallback of rule Q on rule N, the choice of the opponent, the T3 word of each evaluation and of the form, withdrawn words (8.4); the uninformative conditions 1 to 3 with their texts (8.8); the word and the class (9.1); bar W with its four bins, for N2 on the orbits that are not hierarchical (8.5); bar C on U4 and the control check on K (8.6); the comparison of library and second code against `T_text` (7.2); the clause of the cap (8.9); whether the two forms give the same radius on every deciding orbit (8.9); the hierarchical members of N2 apart (6.5); and, with evaluation 1 only and no verdict, `rho_S2`, the one radius of the config and the label rule of the config against T1 to T3, and the paired difference of the forms (8.9).

**Recomputed for the conclusion:** class and word of every set and form; the clause of the control; pattern A to G per form with the sentences of patterns F and G; the mark with the sets counted and excused; the combination with its sentence, "on N2, on one family only" included; the named rule (9.5 to 9.7); the cuts in force. **The horizon part** (10): the rung plan formed again as a check; per family planned, scored, the whole numbers of conditions (a) to (d) and the letters; `rho_50` at every horizon on the planned rungs, formed from the labels of `horizon_neighbours.csv`; per orbit the change or the bound; H1 with its counts, its median, the three print forms ("at most", "at least", "neither side"), the word, the medians per set and per band of turns; H2 with its two net losses, the ratio, **the interval by the stream [seed, 4] with one call `integers(0, n, size=(n_boot, n))`**, and the word; H3; H4 per family at 2,000 periods and at the final horizon; the reading of N1 to 8,000 periods where N1 is run.

**Checked** (protocol 13.5): `predictions.csv` and `selection.json` against the lines of `predictions.sha256`; the ladder of `selection.json` against the line `ladder`; the seal, formed as the SHA-256 of the nine lines, against `seals_anchor.json` and `tables_meta.json`; `orbit_table.csv` and `share_curves.csv` against `tables_meta.json` and against the last record of stage `tables` in `stages.jsonl`; the horizon plan and the three horizon tables against the last records of their stages; `config_sha256` of the anchor against the config given; the anchor checksum in `tables_meta.json` and in `cost_after_main.json`. With `--manifest`: `config_sha256` of the anchor and the config given against the manifest line of `experiments/137_round4_test/config_round4.json`; `manifest_sha256` of the anchor against the manifest file; the three rule lines of every seal against the manifest. With `--logbook`: that the SHA-256 of the manifest, of the anchor and every seal stand in the text of the logbook (the file is read only). 64 checks are made on the rehearsal record without a manifest, and 89 with a manifest and a logbook in a scratch copy (section 5.5).

**Not recomputed:**

- The shares themselves. The recomputation starts from `share_curves.csv` and from the column `complete` of the orbit table. It does not read `neighbours.jsonl`, so an error of stage `tables` in a share or in a label would not be found here. Protocol 13.5 (b) names "the raw records"; this tool covers the path from the stage tables on.
- Lines 3, 4 and 5 of the seal (the digest of the prediction inputs, `second_input.jsonl`, `second_code.csv`): those files are not read.
- Parts (c) and (d) of protocol 13.5: the second code with its own directions (`T_own`).
- Every reading that rests on a resampling stream other than the interval of H2: the intervals of orbits and of cells, the shuffled forms, the strata. The protocol states the streams (8.9) and gives the form of the call for H2 only (10.4).
- With no stream but not built: `rho_p`, the bars without the flagged orbits, the stratum of the cap, the strata of section 6.8, the division by the turning number.
- The set sentences, the fragments, the W, C, K and horizon sentences, the appended clauses and the number formats. Of the fixed sentences only those of patterns F and G, the combination sentence and the sentence printed after it are formed and compared (letter for letter, without the mark of a rehearsal). The sentences of patterns A to E are not formed; their letters and names are.

The comparison report lists, per file, every entry of the pipeline's files that it did not touch. On the rehearsal record these are 432 to 550 entries per set (the readings named above) and 8 of the conclusion.

## 3. How independent it is: what was read when

**Before the first version was frozen** (28 December 2026, 05:17:07 UTC by the clock of the machine; SHA-256 `ac77d22892a209dcd38190117f1ce25ce03c68e1b8935bf260d7872574cfba2a`; `results/141_round4_recompute/frozen_v1/recompute_v1.py`):

- `PROTOCOL_ROUND4.md` sections 1, 2, 3.4, 3.5, 4, 6.5 to 6.8, 7, 8, 9, 10, 12, 13.4 to 13.6 and the head of Appendix A. Appendix C was not read.
- `experiments/137_round4_test/INTERFACE.md`, whole.
- `PREPILOT_LOCK_ROUND4.md` sections 6 and 7, for the patterns A to E, the row of the withdrawn words and the N1 reading to 8,000 periods, which the protocol does not carry because set N1 is not run in the test and which the rehearsal and two made-up cases need.
- `config_round4.json`, `config_rehearsal.json` and the three `config_made_up.json` of the made-up outcomes.
- Of the development records: headers and a few rows of the stage tables, `selection.json`, `tables_meta.json`, `predictions.sha256`, the horizon files, `seals_anchor.json`, `cost_after_main.json`, the head of `chain.jsonl`, and the records of the stages `tables`, `horizon_plan`, `horizon_tables` and `analyse` in `N2dev/stages.jsonl`.
- **Two things that hold verdict words of the pipeline were seen before the freeze, and are said here:** the records of stage `analyse` in `N2dev/stages.jsonl` print the last line of the analysis of N2dev (both forms "size only: order could not be tested"); and the first 80 lines of `results/137_round4_test/rehearsal_dev/made_up_outcomes/README.md` print the last lines of the three made-up cases (the word of every set, the patterns, the combination) and some of their sentences. No number of an analysis file was taken from them into the code. The first version was run on the four records before it was frozen, and its words equalled those lines.
- Not opened before the freeze: any `r4_analysis_*.json`, `r4_conclusion.json` or `.md` of the pipeline; `r4_stats.py`, `r4_analyse.py`, `r4_conclude.py`, `r4_sentences.py`; the statistics of experiment 132; the scratch implementations of the reviewers.

**The percentile arithmetic.** The description of protocol 8.1 determined it. `r4_stats.percentile` was not read, before or after the freeze. The example of the text was checked: `(84 / 100.0) * (64 - 1)` gives `52.919999999999995` in the recomputation. On the development records every median and percentile agreed with the pipeline's to the tolerance.

**After the freeze:** the pipeline's analysis files of the development records, to write `rc_compare.py`; then, to explain differences, these parts of the pipeline code: `r4_stats.py` lines 194 to 213 (`pairs_right`, `has_radius`), 253 to 275 (`t1_medians`, `t1_outcome`), 324 to 336 (`spread_s`), 880 to 908 (side, factor, the window flag) and single lines found by `grep`; `r4_analyse.py` lines 196 to 300 (guards), 384 to 394, 460 to 512 (table checks), 655 to 709 (counts, flags, second code), 883 to 889, 1251 to 1300 (`main`); `r4_conclude.py` lines 130 to 260 (`horizon_family`, `h4_family`, `cut_3_applied`). `r4_sentences.py` was not opened. `r4_analyse.py` was also **run**, for the differential trial of section 5.4, on perturbed copies of development tables in a scratch folder with a config of phase `made_up_tables`; it was never started with `config_round4.json`, and it wrote only into the scratch folder.

## 4. The command for the test run

After step 3 of the test (the analysis of every set and the conclusion), from the campaign folder:

```
env -u RFI_UNSEAL_LOCKBOX PYTHONDONTWRITEBYTECODE=1 .env/bin/python -B experiments/141_round4_recompute/recompute.py --run-folder results/137_round4_test/test_run --config experiments/137_round4_test/config_round4.json --manifest ROUND4_FREEZE_MANIFEST.txt --logbook LOGBOOK.md --out results/141_round4_recompute/test_run --compare > results/141_round4_recompute/test_run.console.txt 2>&1; echo "exit code $?"; cat results/141_round4_recompute/test_run.console.txt
```

- Before it: `shasum -a 256 experiments/141_round4_recompute/recompute.py experiments/141_round4_recompute/rc_compare.py` must give the two checksums of section 9.
- It writes `recompute_<set>.json` for K, U4, N2, N3, N1, `recompute_conclusion.json`, `comparison.json` and `comparison.md` into `results/141_round4_recompute/test_run/`. It refuses an `--out` inside the run folder or under `results/137_round4_test`.
- **Exit code 0:** no difference and every checksum check passed. **1:** a checksum check failed or the analysis of a set was refused (a label that is not a finite number, a class or a sign outside the config). **2:** the comparison found a difference, or a file of the pipeline is missing. Lines beginning `CHECK FAILED`, `WARNING` and `PIPELINE FILE MISSING` say which.
- What to read first in `comparison.md`: the table of numbers, counts and words compared and differing; then the list of differences. A difference marked "cause known in advance" is one of section 6.2. Any other difference is to be explained before the conclusion is called final; a decided bar on the other side is a deviation (protocol 13.6).
- What to read in `recompute_conclusion.json`: `checksum_checks_failed`, `warnings`, `sets_refused`; and in each `recompute_<set>.json`: `rho50_check_against_table.differences`, `counts.flags_tail_recrossing_differ_from_table`, `radius_cells_of_deciding_orbits_that_are_not_empty_and_not_a_positive_finite_number` and `second_code.orbits_on_which_one_form_alone_has_a_radius_in_a_code`. The last two are expected to be empty and 0; if they are not, the differences of section 6.3 can show.
- The test has 10,000 resamples for the interval of H2 (`analysis.n_boot`); the run took under one second on the rehearsal record with 2,000.

## 5. Results on the development records

Tolerance: 1e-9 relative for numbers (floating point); exact equality for words (texts, true and false, "no value"), counts (whole numbers) and classes. Every row, equal or not, stands in `comparison.json` under `rows`.

### 5.1 The first version, as frozen

Run with the outputs and the comparison added and no statistic changed (`frozen_v1/recompute_v1c_with_outputs_and_comparison.py`; reports in `frozen_v1/comparison_of_v1/`).

| Record | Numbers compared; differing | Counts | Words |
|---|---|---|---|
| rehearsal on development stand-ins (`rehearsal_dev`, five sets) | 627; 0 | 851; 4 | 511; 3 |
| made-up case A | 524; 74 | 730; 57 | 434; 0 |
| made-up case B | 696; 79 | 971; 70 | 642; 44 |
| made-up case C | 706; 76 | 980; 54 | 578; 2 |

The word of every form on every set, every bar word, every pattern, mark, combination and named rule of the first version equalled the pipeline's on all four records. No number of a bar of the main analysis differed. The differences, with their causes, each found with the first version unchanged:

| # | Where | What differed | Cause | Kind |
|---|---|---|---|---|
| 1 | rehearsal: N2dev form V, N1dev both forms | `T2.within_0.03_of_the_bar`: the pipeline false, version 1 true | Version 1 gave the window on whole numbers whatever T2 read. Protocol 9.2: a T2 that could not be tested carries neither text of simulation S1. | my reading of a key; fixed (change C1) |
| 2 | rehearsal: Kdev, four counts `n_x` of readings with no verdict (31 against 32) | the pipeline's `n_x` counts the orbits with a finite x (a radius inside the ladder); version 1 counted the orbits that enter the two medians, the censored ones included | The interface does not define `n_x`. The medians were equal. | naming; both counts are now given |
| 3 | made-up cases: per horizon orbit the radius at 2,000 periods, the change, the inner region, and with them H1, H3 | Version 1 took the radius at 2,000 periods from the share curves of the main runs. The pipeline takes it from the horizon table (the long runs read at 2,000 periods on the planned rungs). | The protocol does not say from which table. In the made-up cases the horizon tables are not derived from the main share curves (the radii differ on every horizon orbit); on the rehearsal record the two radii are equal. | protocol does not determine it; made-up tables not consistent; changed (C4) |
| 4 | made-up case B, set N3: scored 24 against 17, and with it the families that enter, H1, H2, H3, H4 | Version 1 counted the rows of `horizon_neighbours.csv` that have a result. The made-up table states `complete_long` = 0 for 7 orbits whose 192 rows all have a result. | `INTERFACE.md` 5.6: the analysis forms "scored" from the columns of `horizon_table.csv`. | my fault against the interface; fixed (C3) |
| 5 | made-up cases: the count of the flag "tail", once per set | the pipeline counts the column `tail` of the orbit table; the recomputation forms the flag from the share curve | In the made-up tables the column `tail` is made up (1 on orbits whose share at the top rung is 0). On the rehearsal record the two counts are equal. | made-up tables not consistent; both counts are now given and compared; see 6.2 |
| 6 | made-up cases: `T1.factor` where the median x of evaluation 1 is exactly 0 | the pipeline's file holds no factor; the recomputation holds 10 to the power 0 | The pipeline gives a factor only where a side is defined. Protocol 8.2 defines the factor without that condition. | the pipeline differs from the text in a number that no sentence prints; kept as a difference; see 6.2 |

### 5.2 The final version

Reports: `results/141_round4_recompute/development_records/`. More entries are compared than in 5.1 because counts and readings with no verdict were added to the outputs.

| Record | Numbers compared; differing | Counts | Words | Checksum checks; failed |
|---|---|---|---|---|
| **rehearsal on development stand-ins** (Kdev, U4dev, N2dev, N3dev, N1dev and the conclusion) | **860; 0** | **1,317; 0** | **600; 0** | 64; 0 |
| **made-up outcomes, three cases together** | **2,525; 17** | **3,840; 14** | **1,892; 0** | no stated checksum exists |
| case A (gate not met, five cuts, one-set mark) | 631; 4 | 962; 3 | 478; 0 | |
| case B (uninformative, narrow, abstention, not decided) | 983; 6 | 1,485; 6 | 748; 0 | |
| case C (cuts after the main runs, withdrawn words, bounds) | 911; 7 | 1,393; 5 | 666; 0 | |
| made-up tables of `rehearsal_tables`, six cases together | 5,060; 30 | 7,811; 28 | 3,758; 2 | no stated checksum exists |

- **Made-up outcomes, the 31 differences:** 17 numbers are `T1.factor` without a side (row 6 above); 13 counts are the flag "tail" formed from the share curves against the made-up column (row 5); 1 count is `both_codes_give_a_radius` of set N2 in case B, where form R alone has no radius on 8 orbits (section 6.3, second point).
- **`rehearsal_tables`, the 60 differences:** 30 numbers and 2 words are `T1.factor` and its flag "lower limit" without a side; 28 counts are the flag "tail".
- No word of a form, no bar word, no bar statistic, no class, pattern, mark, combination or named rule differs on any of the ten records. The branches that the records reach include: gate not met with the one-set mark; a set cut to 48 orbits; U4 not run; uninformative by conditions 1 and 2 together and by condition 3 for both forms (condition 3 for one form alone is reached in the trial of 5.4 only); a narrow set; a form without a radius on more than 5 % of a set; T1, T2, the control check and bar C not decided; withdrawn T3 words; patterns A, B, C, D, E, F and G; the combinations "both", "V only" and "neither" ("R only" is reached by no stored record); a family left out of the horizon part by condition (a); H1 with 29 of 32 orbits entered as bounds and the print forms "at most" and "neither side"; H2 read and not read; cut 3.
- The interval of H2 was reproduced on every record on which H2 is read (rehearsal: [0.0526, 0.52] with 2,000 resamples).
- The stored analysis files of all ten records name, under `inputs.script_sha256`, the checksums of `r4_stats.py` and `r4_analyse.py` that the manifest lists (`540607472686...`, `a4af93e5eeac...`): the comparison is with the output of the frozen scripts.
- Warnings on the made-up records (3 to 56 per case) say that the radius at 2,000 periods of the long runs differs from that of the main share curves; for two cases that `complete_long` is 0 on orbits with every row present; and for four cases of `rehearsal_tables` that horizon files of a set are missing. They describe the made-up tables. On the rehearsal record there is no warning.

### 5.3 What the development records do not reach

The rehearsal record has one censored radius among its deciding orbits (in Kdev), no abstention, no technical failure and two orbits per horizon list. The made-up tables reach those branches with regular patterns. For that reason the trial of 5.4 was made.

### 5.4 A differential trial on perturbed development tables

Not asked for by the task; made to reach branches that the stored records do not. Scripts and summary: `results/141_round4_recompute/differential_trial/`. For each of 80 seeds the tables of the five rehearsal sets were copied to a scratch folder and changed at random: a subset of the orbits (1 to 41 deciding); a ladder cut at both ends, so that radii are censored; radii removed for both forms, for the second code or for the seed-2 cloud, with and without the flag; all radii of a form scaled so that the median x lies within 0.01 dex of 0.25, 0.20 or 0; second-code radii moved beyond `T_text`; technical failures; failed predictions in the 5 % rule; multipliers at the edges of the bins of W. The pipeline's `r4_analyse.py` was run on each set (config of phase `made_up_tables`, 50 resamples) and the recomputation was compared with it. The conclusion and the horizon part were not part of the trial.

- 400 analyses of a set; 58,516 numbers, 94,881 counts and 36,011 words compared.
- **No difference outside the classes below.** The classes: 191 rows are the flags and the `rho_50` check against columns of the orbit table that the perturbation left stale (by construction); 1,072 rows have one of the causes of section 6.2; 333 rows lie in sets into which the trial wrote a radius cell of 0 or of `inf` for a deciding orbit, which the file format rules out (section 6.3).
- The words of the pipeline met in the trial include 334 evaluations "split", 382 "uninformative", 126 "not decided", 52 "few radii", 390 "narrow", and every class.
- Before the final run of the trial, earlier runs of it led to change C6 and to the notes of section 6.2 (rows 2 to 7).

### 5.5 The checks of a test run, tried on a scratch copy

The tables of the rehearsal record were copied to a scratch folder with a scratch manifest (the rehearsal config under the name of the test config, the three rule files) and a scratch logbook, and the anchor, `tables_meta.json` and the cost file were brought to them. Result: 89 checks, 0 failed. Then: one changed byte in a copy of `share_curves.csv` gave 2 failed checks and exit code 1; a config with one changed value gave 2 failed checks and exit code 1; `--out` inside the run folder and `--out` under `results/137_round4_test` were refused; with `RFI_UNSEAL_LOCKBOX` set the script stops. The path of a real test run (the real manifest, the real logbook) was not tried, because no file of the test run was opened.

## 6. Differences that remain, and findings on the pipeline

### 6.1 None on the rehearsal record

### 6.2 Differences with a cause known in advance

The comparison marks these rows with "cause known in advance"; they stay in the count of differences. None can change a word, a bar or a printed sentence.

| # | Rows | The pipeline's file | The recomputation | Text |
|---|---|---|---|---|
| 1 | `T1.factor`, `T1.factor_is_a_lower_limit` | a factor only where a side is defined: low median above 0 or high median below 0, and no 5 % rule in evaluation 1 | 10 to the power of the smaller of the two absolute medians, whenever both medians have a value | Protocol 8.2 defines the factor without that condition. The factor is printed only in the fragment "did not have the registered size", where a side exists. **A difference between the pipeline and the text of the protocol, in a number that no sentence prints.** |
| 2 | `T1.side` under the 5 % rule | no side when the 5 % rule holds in evaluation 1 | the side of the medians of the orbits that have a radius | No sentence prints a side in that case (protocol 9.2). |
| 3 | the cut of C0, the block of T3 and the block of the hierarchical members, with no deciding scored orbit | absent | the smallest cut; "could not be tested"; the block | The set is uninformative by condition 1. |
| 4 | the spread with fewer than two radii inside the ladder | no value | the range by the percentile arithmetic (0 for one radius) | T2 reads "order could not be tested" on both sides. |
| 5 | the evaluations of a T3 that could not be tested | five evaluations against an opponent without a fit | none | The T3 word is "could not be tested" on both sides. |
| 6 | "the same radius on every deciding orbit" | read on the deciding scored orbits | read on every deciding orbit, as protocol 8.9 words it | They differ only where a technical failure has two different radii. |
| 7 | counts of the second code where one form alone has a radius | "both codes give a radius" and "one code gives a radius" are read on form R | read on either form | Protocol 3.5: both forms abstain together, so the case does not arise from the library. |

The count of the flag "tail" (and "re-crossing") formed from the share curves is compared with the pipeline's count from the column of the orbit table and is **not** marked: on a real run a difference there would say that the table and the share curves disagree.

### 6.3 Findings on the pipeline that the recomputation does not absorb

- **A radius cell of 0 or of `inf` on a deciding orbit.** Protocol 8.7: an orbit on which a form has "a radius that is not a positive finite number" has no x and "counts as wrong on each of its near pairs". The pipeline (`r4_stats.pairs_right`) counts as wrong only an empty cell; with 0 it scores the form as saying "not regular" at every rung, and with `inf` as saying "regular" at every rung, and so counts near pairs right. For x, the medians and the 5 % rule it treats both as no radius, as the text does. By `INTERFACE.md` 5.1 the columns `P_R` and `P_V` of an in-scope orbit hold a number or are empty, and by protocol 3.5 "a form is never infinite", so the case is not expected in the test. The recomputation follows the text and lists every such cell of a deciding orbit; if the list of the test run is empty, the difference cannot show.
- **The second code where one form alone has a radius** (row 7 above). Seen in made-up case B (1 count) and in the trial.
- **The factor of T1 without a side** (row 1 above).
- **Flags from the table.** The pipeline does not form "tail" and "re-crossing" again from the share curves; it counts the columns of the orbit table. Protocol 4.4 says that the analysis forms `rho_50`, its code and the near pairs again; it does not say so of the two flags, so this is not a departure. The recomputation forms both and lists each orbit on which the table differs.

No finding concerns a bar statistic, a word or a sentence on input that the file formats allow.

## 7. Changes since the first version

**Statistics and words** (each with its reason; the first version is kept unchanged in `frozen_v1/`):

| # | Change | Reason | Driven by |
|---|---|---|---|
| C1 | `within_0.03_of_the_bar` is true only where T2 is read; the window on whole numbers is kept under `difference_in_the_window_on_whole_numbers` | protocol 9.2 | difference 1 of section 5.1 |
| C2 | the side of T1 is named only where both medians lie on one side of zero (version 1: the side of the median with the smaller absolute value) | protocol 8.2 names a side for "a median x above 0" or "below 0" and has two medians; version 1's choice was arbitrary | no difference seen; a review of the code after the pipeline's rule was read |
| C3 | a horizon orbit is scored when the columns `planned` and `complete_long` of `horizon_table.csv` say so; the count of rows with a result stays as a check and gives a warning | `INTERFACE.md` 5.6 | difference 4 |
| C4 | the radius at 2,000 periods of the horizon part is the one read on the planned rungs from the labels of the long runs at 2,000 periods; the radius of the main runs stays as a check and gives a warning | the text does not determine it (section 8, point 20) | difference 3 |
| C5 | a family whose horizon list is in force and whose horizon tables are missing has no scored orbit, so condition (a) holds (version 1 left the family out of the output) | protocol 10.2 (a) on whole numbers | `rehearsal_tables` cases 05 and 06; my omission |
| C6 | two forms that both give no radius on an orbit count as "the same radius" there (version 1: not the same) | protocol 3.5: both forms abstain together; version 1 could then never read "the same" on a set with an abstention | the differential trial |
| C7 | the analysis of a set is refused when the sign of `eps_in` in rule Q of N2 is neither +1 nor -1 (version 1 passed 0 on) | protocol 8.4, "Refusals" | no difference seen |

**Outputs, checks and comparison, with no statistic changed:** the factors of evaluations 3 and 4; per evaluation of T1 the median of x inside the ladder, the half width of x and the number of orbits with a finite x; per evaluation of T2 the ratio of the half widths; the reason of an uninformative set and its first condition per form; the readings of the two forms with evaluation 1 in the layout of the readings with no verdict, with counts; the paired difference; counts by group, of the sealed flags, of infinite base radii, the selection counts; "both codes give a radius"; the orbits of W with a rung at 1/2 or more; the flags as the orbit table holds them; the list of radius cells that are not a positive finite number; the count of orbits on which one form alone has a radius; the same-radius flag on the scored orbits; `rho_50` and code at the final horizon per horizon orbit; H4 in the layout `{orbits, horizons}`; in the conclusion the classes per pattern, "one family only", the cuts in order, the seals formed here; the SHA-256 of the files read; the option `--logbook`; the option `--compare` and the file `rc_compare.py`; one unused function removed.

## 8. Places where the protocol text did not determine a computation, and what was taken

Where the pipeline's reading is known it is named. Points 1 to 18 and 22 to 27 were taken before the freeze of the first version; points 19 to 21 were changed afterwards (section 7).

1. **Share "at least 1/2" (4.4).** Read on whole numbers, 2 x regular >= sampled; the share in t is regular / sampled.
2. **Percentile (8.1).** Determined by the text. `lo` is the floor of the position and the other order statistic is at its ceiling.
3. **A median without a value, infinities of opposite sign (8.1, 8.2).** "No bar is met by it": for T1 the outcome of the evaluation is "split"; for the control check the evaluation is not met.
4. **The side of T1 when the two medians lie on two sides of zero, or a median is 0 (8.2).** No side. The factor is still formed. (The pipeline gives neither.)
5. **The cuts of C0 (8.3).** The geometric mean is `sqrt(a x b)`.
6. **"The half width of log10 rho_50 over the orbits that enter x" (8.3).** Taken over the deciding scored orbits with a radius inside the ladder and a finite radius of the form in the evaluation. (Equal to the pipeline's numbers.)
7. **The ratio of half widths with no verdict (8.1).** The half width of x over the same orbits, divided by that of log10 rho_50.
8. **Which orbits T3 scores (8.4).** Every deciding scored orbit, a censored one included; the fitted orbits are those with a radius inside the ladder other than the scored one.
9. **"With no fitted orbit" (8.4).** Read by its bracket: fewer than two radii inside the ladder.
10. **Standard deviation 0 (8.4).** Tested as exactly 0.0 of `numpy.std` with divisor n.
11. **Rule N with fewer than 6 orbits in its pool (8.4).** The mean over the pool; the pool is the fitted orbits of the same resonance when they are at least 7, and otherwise all fitted orbits.
12. **Equal distances "in draw order" (8.4).** A stable sort of the fitted orbits in the order of `predictions.csv`.
13. **The opponent's radius (8.4).** 10 to the power of the predicted logarithm; right when (rung <= that radius) equals (share at least 1/2).
14. **The order of the columns of rule Q's design (8.4).** All terms of degree at most 2 in the order 1, z1, z2, z3, z1 z1, z1 z2, z1 z3, z2 z2, z2 z3, z3 z3, then the sign terms. The order changes no fitted value beyond rounding.
15. **Bar W on N2 if linearly unstable orbits that are not hierarchical were measured (8.5).** The general rule on those orbits.
16. **"Both codes give a radius" (7.2).** Per form; an orbit counts when either form has a radius in a code. (The pipeline reads form R.)
17. **"The same radius on every deciding orbit" (8.9).** Every deciding orbit, scored or not; from version 2, two absent radii count as the same. (The pipeline reads the deciding scored orbits.)
18. **The median x of the hierarchical members (6.5).** The low median, the high median and the median inside the ladder are all given.
19. **"Every planned long run has a result" (10.1).** The tables do not define "result" for a row. Version 1: a row whose status is not `error` or `missing` and that has a label at the final horizon. Version 2: the column `complete_long`, with version 1's count as a check.
20. **"rho_50 at 2,000 periods" in the change, in the bounds and in the inner region (10.3, 10.4).** The text does not say whether the radius of the main runs or the one read on the planned rungs from the long runs. Version 2 takes the second. The two are equal unless a label at 2,000 periods differs between a long run and its main run, and then condition (d) leaves the family out.
21. **"Regular at 2,000 periods" in condition (b), H2 and H3 (10.2, 10.4).** The label of the long run at 2,000 periods (`regular_2000`), not that of the main run.
22. **"A neighbour without a label at a horizon is left out of these sums" (10.2).** A neighbour is left out of a sum when a label that this sum needs is missing. (The pipeline leaves a neighbour out of H2 and H3 when any of its labels at 2,000 periods, 8,000 periods and the final horizon is missing. The two readings differ only for a neighbour with a label at the final horizon and none at 8,000.)
23. **The planned orbits of condition (a) (10.2).** The orbits of `horizon_plan.json` with a rank below the number in force (`horizon_first_n` of the cost file, otherwise of the plan in force of `selection.json`). (The pipeline counts the rows of `horizon_table.csv`.)
24. **The rung plan as a check (10.1).** "At most the six nearest" and "always both rungs of the crossing pair": the six nearest in the window, and the crossing pair added if it is not among them. On the 6 horizon orbits of the rehearsal record the plans formed in this way equal the stored plans. On the made-up records they differ on nearly every orbit, because the made-up plans are not derived from the made-up share curves; the rule was therefore checked on 6 orbits only. The statistics use the rungs of the stored plan.
25. **H4 (10.4).** Per family. Each scored orbit has its planned rungs as its ladder; the cuts of C0 are those of the ladder of the set; the opponents are fitted per family at each horizon; a radius outside the planned rungs is censored with the bound formed from that rung. (Equal to the pipeline's numbers on the records that have H4.)
26. **The order of the orbits in the resamples of H2 (10.4).** The scored orbits of N2, then those of N3, each in the order of its plan, which is the order of its table.
27. **Patterns A to E, the withdrawn words, the N1 reading.** Not in the protocol, because set N1 is not run; taken from lock sections 6 and 7.

## 9. Checksums and times

| File | SHA-256 |
|---|---|
| first version, `frozen_v1/recompute_v1.py`, frozen 28 December 2026, 05:17:07 UTC | `ac77d22892a209dcd38190117f1ce25ce03c68e1b8935bf260d7872574cfba2a` |
| first version with outputs and comparison, no statistic changed, `frozen_v1/recompute_v1c_with_outputs_and_comparison.py` | `30c43bbaf0194ab1e1ff572a9febd5ccf64a6994b2b6081a6aa8913a006967fa` |
| final version, `experiments/141_round4_recompute/recompute.py` | `18fc9f33fb8c58eb3094873b728cd5b4002fff33c7e967f5b23eab08a504c2e4` |
| final version, `experiments/141_round4_recompute/rc_compare.py` | `70c56e25962498d19ba51170e10e1c5c2094b7e3ecf3762c114c2774ee2a3ad6` |

The final outputs of section 5.2 and the final run of the trial of 5.4 were made with the two final files (`differential_trial/code_sha_at_trial.txt`). Times are those of the clock of the machine.

## 10. Limits

- Built and tried by one agent; no second agent has read the code. Protocol 13.5 (b) asks for two agents blind to each other; this is one of them at most.
- The recomputation and the pipeline were written by AI agents of one kind from the same text, so a shared misreading of the protocol would not show as a difference. Section 8 lists the places where a reading was taken.
- Agreement on development records and made-up tables says that the two programs compute the same numbers on those inputs. It says nothing about the test families.
- The recomputation starts from the stage tables (section 2).
