# Experiment 141, parts (c) and (d) of the independent recomputation of round 4

Written 28 December 2026 by an AI research agent (task label `parts-cd-build`) for the coordinator of the campaign (Claude, an AI system). Version 3 of the script was checked by a second AI agent (`parts-cd-check`); a third (`parts-cd-run`) repaired it after that check (version 4, section 12), ran it on the test run and wrote sections 12 and 13 and the passages marked "version 4". Not reviewed by a mathematician or a statistician. Paths are relative to the campaign folder.

**When this was made.** Round 4 was frozen, run and concluded before this work began (`LOGBOOK.md` entries 36 to 42), and entry 43, correction 3, records that parts (c) and (d) of protocol section 13.5 had been run by neither pass of the recomputation. The script of this file was written after the result was known. Everything it writes says so. It was built, checked and repaired on the development rehearsal record only (`results/137_round4_test/rehearsal_dev/`, config `experiments/137_round4_test/config_rehearsal.json`). Up to the moment at which the checksum of version 4 was written into `results/141_round4_recompute/parts_c_d/SCRIPT_SHA256_BEFORE_THE_TEST_RUN.txt`, no file under `results/137_round4_test/test_run/` was opened, listed, hashed or read for this work, and the script was not run there. Sections 1 to 12 hold no test result. Section 13 says where the outputs of the run on the test run are.

## 1. What protocol 13.5 asks, and what the script is

Protocol 13.5: "(c) the two sealed prediction files against each other (T_text), and the second code with its own directions (T_own) and its own linear stability quantities, on every selected orbit; (d) every bar again with those radii." And: "a decided bar that the recomputation finds on the other side is a deviation".

`parts_c_d.py` (version text `r4 parts c d 4 (28 December 2026)`; sections 2 to 11 were written for version 3, and section 12 lists what version 4 changes) does both parts for every set of a run folder that was run. It lists and decides nothing: whether an item of its list is a deviation is the coordinator's decision.

| File | Content |
|---|---|
| `experiments/141_round4_recompute/parts_c_d.py` | the script |
| `experiments/141_round4_recompute/PARTS_C_D_README.md` | this file |
| `results/141_round4_recompute/parts_c_d/frozen_v1/` | the script as first tried, its SHA-256 and time, and the output and console text of its first run on the rehearsal record |
| `results/141_round4_recompute/parts_c_d/rehearsal_dev/`, `rehearsal_dev.console.txt` | output and console text of the final version on the rehearsal record |
| `results/141_round4_recompute/parts_c_d/superseded_v2/` | output and console text of version 2 on the rehearsal record (section 8) |
| `results/141_round4_recompute/parts_c_d/scratch_trials/` | the scripts of the trials on changed copies (section 7) and their console summaries |
| `results/141_round4_recompute/parts_c_d/SHA256.txt` | checksums of the files of the build (versions 1 to 3) |
| `results/141_round4_recompute/parts_c_d/repair_v4/` | version 3 as checked, the script that makes version 4 from it, the scripts and console texts of the trials of version 4, and `SHA256.txt` |
| `results/141_round4_recompute/parts_c_d/rehearsal_dev_v4/`, `rehearsal_dev_v4.console.txt` | output and console text of version 4 on the rehearsal record |
| `results/141_round4_recompute/parts_c_d/SCRIPT_SHA256_BEFORE_THE_TEST_RUN.txt` | the checksum of the script as run on the test run, written before that run |
| `results/141_round4_recompute/parts_c_d/test_run/`, `test_run.console.txt`, `test_run_rerun_second_code/`, `test_run_rerun_second_code.console.txt` | outputs and console texts of the two runs on the test run (section 13) |

Neither file is on `ROUND4_FREEZE_MANIFEST.txt`. No file on that manifest was changed, nothing under `results/137_round4_test/` was written, and `recompute.py`, `rc_compare.py`, `raw_pass.py` and `LOGBOOK.md` were not changed. No stage of the pipeline, no builder, no test file of experiment 137 and no neighbour integration was run. No git command was run.

## 2. What the sealed `second_code.csv` holds, and whether a new run of the second code is needed

Read in `experiments/136_round4_second_code/code/README.md` (sections 3, 4 and 7) and in `r4second.py` (`CLOUDS`, `predict`, `geometry`, `mode_vectors`, `k_from_text`, `main`), and checked on the five files of the rehearsal record:

- **The own-direction radii are in the sealed file.** The command line of `r4second.py` has no option that leaves a cloud out: every call forms three clouds, the registered one (`_s1`), the second one of the text (`_s2`) and the cloud of own directions (`_own`: numpy PCG64 with the seed 136004, four normal numbers per ray in an orthonormal basis of the reduced normal space; README section 4). The pipeline ran it with `--workers <n> --no-timing` and without `--no-k-check`. Each `second_code.csv` therefore has 156 columns, among them `P_R_own`, `P_V_own` and 36 more columns with the ending `_own`. The pipeline read from that file `P_R_s1`, `P_V_s1`, `rho_geo_s1`, `rho_res_s1`, `E_perp_s1`, `status` and `case` only (`INTERFACE.md` 5.3); the `_own` columns were sealed with the file (line 5 of the seal) before any neighbour run, and a search of the eight modules of the pipeline for a name with the ending `_own` found none: no stage and no analysis reads them.
- **No new run is needed for the radii.** Part (c) reads `P_R_own` and `P_V_own` from the sealed file. As a check and not as a source, the option `--rerun-second-code` runs `r4second.py` again on the sealed `second_input.jsonl` of each set, into the output folder, with the console text kept, and compares the bytes of the new table with the sealed one.
- **"Its own linear stability quantities."** The second code is handed the two stability angles, the two signs, the twist matrix, the action unit, K and m. It does not form them again from nothing. What it does compute itself: it integrates its own flow matrix over one period, forms its own return map and takes, for each stored angle, the eigenvalue nearest to exp(2 pi i omega_j). From this the sealed file holds `eig_miss` (the largest distance between a chosen eigenvalue and the point of its stored angle; above 1e-4 both forms abstain, case 4), `krein_map_1` and `krein_map_2` (the signs of its own eigenvectors) with `flag_krein_differs`, `K_text_check` (K by its own check of section 2.1 of the rule text) and `n_on_line` (pairs that sit on a line exactly, case 10). **The angles of the chosen eigenvalues are not a column.** They need one further call. The script makes it by importing `r4second.py` unchanged and calling `read_inputs`, `read_K_m`, `j_matrix`, `phases`, `integrate_flow`, `mode_vectors`, `resonance_lines` and `k_from_text`; no cloud is formed, and the call took 1.5 seconds for the 256 orbits of the rehearsal record on three processes. **m has no computation in the second code** (its README, section 7, point 2); the label of labeller A and the twist status are not read by it. For m and the twist status nothing of the second code's own exists to compare. **Corrected in version 4:** version 3 said the same of the label, and that is not so for the multipliers. For a selected linearly unstable orbit the second code's own functions give its return map from the `orb` entry of `prep.jsonl`, and with it the largest multiplier modulus; version 4 forms it (section 12).

## 3. What the script computes

All of part (c) is formed by code of `parts_c_d.py` itself, written from protocol 7.1, 7.2 and 4.1 and from `INTERFACE.md` 5.1 and 5.3. Part (d) is formed by the functions of the first pass.

**(c1) The two sealed files against each other.** For every row of `predictions.csv` (one per selected orbit): the status of the library (`prediction_kind`: radius, abstain, `not_regular`, the kind that the pipeline writes for a linearly unstable orbit) and of the second code (`status` of its row: radius, abstain, failed; "not asked" when the orbit is linearly unstable and has no row; "row absent" otherwise). The statuses are equal for the pairs radius and radius, abstain and abstain, `not_regular` and not asked. For each form the difference abs(`P_X_s1` / `P_X` - 1) where both codes give a radius; per orbit the larger of the two forms (protocol 7.2); the count beyond T_text (strictly greater than the value of the config, 1e-4); the largest with its orbit, per form and over both; the orbits on which one code alone gives a radius; the rule of protocol 7.2 on whole numbers, 20 x (orbits beyond) > (orbits asked). Beside it: the same differences for `rho_geo`, `rho_res` and `E_perp` (printed; no tolerance is registered for them). **Compared with what stage seal wrote:** per orbit the columns `second_status`, `second_case`, `P_R_second`, `P_V_second`, `rho_geo_second`, `rho_res_second`, `E_perp_second` (as doubles), `second_rel_diff`, `second_beyond_T_text`, `second_only_one_code`, `second_sha256`, `second_version`, `library_sha256`; and the three values `second_beyond_T_text`, `second_only_one_code`, `largest_second_rel_diff` of the last record of stage seal in `stages.jsonl`. Also checked: that the selected linearly stable orbits with twist status "ok", the lines of `second_input.jsonl` and the rows of `second_code.csv` are the same ids in the same order; lines 1, 4, 5 and 8 of `predictions.sha256` against the files.

**(c2) Own directions.** For every orbit with a row of the second code and each form: abs(`P_X_own` / `P_X` - 1); per orbit the larger of the two forms; the count beyond T_own (strictly greater than 0.0111), per orbit and per form; the largest with its orbit; the median and the 99 % point; the same difference against the second code's own text-direction radius (the effect of the directions alone); orbits on which one of library and own-direction cloud alone gives a radius; the flags "the cap is the smaller radius", "base radius infinite", "ill-conditioned", "a sign-definite line carries the level" and the two carrier lines, library against the second code, once for the text's directions and once for the own directions.

**(c2) Linear stability quantities.** Per orbit: 17 values handed to the second code in `second_input.jsonl` (both angles, both signs, the four entries of the twist matrix, the action unit, K, m_1, m_2, the period, the rotation, the three masses) against the columns of `predictions.csv`, as doubles; K, m_1, m_2 that the second code reports as used; `eig_miss` of both codes against 1e-4; `krein_map_1`, `krein_map_2` against the stored signs; `K_text_check` against K; `n_on_line` against the library's `on_a_line`. From the further call: the own angle of each mode (the argument of the chosen eigenvalue in turns, on the branch of the stored angle), its difference from the stored angle, the modulus of the chosen eigenvalue minus 1, the distance to the next eigenvalue (which shows whether the pairing by "nearest" is unambiguous), and scope conditions 3, 4 and 5 of protocol 4.1 formed with the own angles (on a line by `r4second.resonance_lines`; at least 0.003 from 0 and 1/2; at least 20 turns in 2,000 periods), against `scope_off_line`, `scope_angle_margin`, `scope_turns`, `angle_distance_min`, `turns_min`. The call is also compared with the sealed columns `eig_miss`, `krein_map_1`, `krein_map_2`, `K_text_check`, which it must reproduce.

**(c2) The selected orbits for which the second code was not asked (version 4).** For every selected orbit with the prediction kind `not_regular` and no row of the second code: the `orb` entry of its row in `prep.jsonl` (masses, starting state, period, rotation); the flow matrix over one period by `r4second.integrate_flow`; the return map `rotation12(-rotation) @ flow matrix`, as `r4second.mode_vectors` forms it in its first line (that function itself needs two stored angles, which a linearly unstable orbit does not have); the moduli of its 12 eigenvalues. The largest is set beside the column `mu` of `predictions.csv`, with abs(second code / mu - 1) and the bin of the W sentence (protocol 9.4) of each. The period, the rotation and the three masses of the `orb` entry are compared with the columns `T`, `relative_rotation`, `m1`, `m2`, `m3` of `predictions.csv` as doubles. No predicted radius and no bar is formed from these orbits.

**(d) Every bar again.** Three passes of `recompute.analyse_set` and `recompute.conclude` per run: the registered five evaluations; the own-direction radii alone; the own-direction radii in the place of evaluation 2. Per set and form the report prints T1 (low and high median), T2, T3, C, the control check, the 5 % rule, the uninformative conditions, word and class, and for the run the patterns, the mark, the combination and the named rule, each with the registered values of the pipeline's `analysis/r4_analysis_<set>.json` and `r4_conclusion.json` beside the values with the own-direction radii, and whether the statistic of the own-direction radii lies inside the range of the five registered evaluations. The registered pass must reproduce the pipeline's file (numbers to a relative 1e-9, words exactly); a difference there is a finding.

## 4. Readings taken where the protocol does not determine part (c) or (d)

1. **"The two sealed prediction files"** are `predictions.csv` (library, seed 1) and `second_code.csv` (second code, columns `_s1`). The copy of the second code's radii inside `predictions.csv` is compared with `second_code.csv` as well, so that all three statements of the same numbers are covered.
2. **"Beyond" a tolerance** is strictly greater, as `INTERFACE.md` 5.1 words it for T_text; the same is taken for T_own.
3. **The difference with own directions** is against the library's registered radius, per protocol 7.2 ("abs(P of the second code / P of the library - 1), the larger of the two forms"). The difference against the second code's own text-direction radius is printed beside it and enters no count.
4. **"On every selected orbit."** The second code is not asked for a linearly unstable orbit (protocol 7.1): such an orbit has the status pair `not_regular` / "not asked" (`not_regular` is the prediction kind that the pipeline writes for a linearly unstable orbit), which counts as equal, and it enters no difference of radii. **Version 4:** its largest multiplier modulus is formed with the second code's functions and set beside `mu`. No tolerance is registered for that difference. Reading taken, fixed before the run on the test run: a finding of the kind `stability` is written when the call ends with an error, when the two values fall into different bins of the W sentence (edges 1.01, 1.1 and 2 of the config), or when the second code's largest modulus is not more than 1e-4 above 1 (1e-4 is the distance within which the rule text, case 4, lets an eigenvalue belong to a point of the unit circle). A difference that moves no bin is printed and is not a finding.
5. **Abstentions on both sides.** The library writes a reason in words and the second code a case number. The script prints both side by side for every orbit on which both abstain, as a note, and does not judge whether they name the same case.
6. **"Its own linear stability quantities"**: section 2. The own angle is taken on the branch of the stored angle. The pairing of eigenvalue and mode is the second code's (nearest to the stored angle), so it rests on the handed angle; the distance to the next eigenvalue is printed for that reason.
7. **Scope with the own angles.** Condition 3 is formed with the K and m handed to the second code (the pipeline forms it with the K and m of each of the three calculations of round 3). Conditions 1 and 2 are not formed again. The script's formulas for `angle_distance_min` and `turns_min` are first applied to the stored angles and compared with the sealed columns; where they do not give them, a note says so.
8. **How the radii are put into the bars.** `recompute.py` cannot be told on its command line which radii to read. It is loaded as a module, not changed, and its function `eval_radii(row, form, T_own)` (the five radii of protocol 7.1 for one orbit and one form) is replaced in memory for the time of a call of `analyse_set`. Every statistic, outcome and word is then formed by `recompute.py`: `analyse_set` (with `t1_of_form`, `t2_of_form`, `opponents_of`, `t3_of_form`, `word_and_class`, `five_percent`) and `conclude`.
9. **"Met in all five" with one evaluation.** The protocol's bars read five evaluations; part (d) reads one further set of radii, and the protocol does not say how a bar is read on it. Reading taken: the own-direction radius stands in all five places. A bar is then met when that one evaluation meets it and not met when it does not; "not decided" cannot arise; T1 is "uninformative" by condition 3 when that one evaluation is split; a T3 word is the word of that one evaluation. The factors 1 - T_own and 1 + T_own are not applied to the own-direction radii. **Consequence:** where the registered analysis has a bar "not decided", the reading with one evaluation gives another word by construction, and the script lists it as a changed word.
10. **The second reading, given beside it:** the own-direction radius in the place of evaluation 2, with evaluations 1, 3, 4 and 5 as registered, read by the rule of protocol 7.1.
11. **An orbit without an own-direction radius** (the cloud gives none, the second code abstains or failed, or its row is absent) has no radius in that evaluation: it abstains there, counts as wrong on each of its near pairs and is counted in the 5 % rule. This is the rule of protocol 7.1 for evaluation 2, taken over.
12. **"A decided bar on the other side."** Decided: the registered word is met or not met (T3: ahead, level or behind), on a set where the protocol reads the bar for a verdict (T1, T2, T3 on a set that plays N1, N2 or N3, T2 only when it is read; C on U4; the control check on K). On the other side: the outcome of the own-direction evaluation is not the outcome that all five registered evaluations have (for T1 this includes "split"). T1, T2 on K and U4 and a T2 that could not be tested are printed and not counted.
13. **Not formed again:** bar W (it reads no predicted radius; its word is printed and is the same by construction), the horizon part, the readings with no verdict, the sentences.

## 5. Command line, outputs, exit codes

```
parts_c_d.py --run-folder <folder> --config <config> --out <folder> [--workers N] [--no-stability-call] [--rerun-second-code]
```

- `--workers N` (default 1, at most 4): processes for the further call. With `--rerun-second-code`, `r4second.py` gets N - 1 worker processes (at least 1), so that N processes compute at most.
- `--no-stability-call`: the further call is left out; the sealed columns are still compared.
- `--rerun-second-code`: section 2. It writes `<set>_second_code_rerun.csv` and `<set>_second_code_rerun.console.txt` into `--out`, never into the run folder.
- Refused: `--out` inside the run folder, under `results/137_round4_test` or under `experiments/`; `RFI_UNSEAL_LOCKBOX` set; a module of `experiments/137_round4_test` loaded.

Outputs in `--out`: `parts_c_d_<set>.json` (every orbit of parts (c1) and (c2), the bars of part (d) in all three passes), `parts_c_d_conclusion.json` (patterns, mark, combination, all findings and notes, the checksum checks), `PARTS_C_D_REPORT.md`, `SHA256_outputs.txt`. In a rehearsal every JSON carries `"what_this_is": "rehearsal on development orbits"` and the report begins with that line.

| Exit code | Meaning |
|---|---|
| 0 | no finding |
| 1 | at least one finding; the report is written and lists each with its kind |
| 2 | wrong command line |
| 3 | refused, or a needed file is missing; no report |
| 4 | version 4: the script ended with an error of its own; no result; the console text then ends with a line that begins "ERROR" |

**Kinds of findings (each sets exit code 1).** Those the task names: `status` (the status differs between the two files, or one of library and own-direction cloud alone gives a radius), `beyond_T_text`, `beyond_T_own`, `bar_side` (a decided bar on the other side), `word_own_alone`, `word_own_as_evaluation_2` (a word, class, pattern, mark, combination or named rule changes). Added by this script, because each would need an explanation before parts (c) and (d) can be called done: `checksum` (a file read does not have its stated SHA-256), `file` (ids or order of the three files disagree, or a radius cell contradicts its status), `sealed_column` (a column or count that stage seal wrote differs from what the script forms), `flag_text_directions` (a flag or carrier line differs between the library and the second code with the text's directions), `stability` (a handed value differs from `predictions.csv`; a sign, K, "on a line" or a scope flag differs; the eigenvalue miss is above 1e-4 in one code alone; the further call does not reproduce the sealed columns; version 4: for a selected orbit that was not asked, the cases of reading 4), `registered_mismatch` (the registered pass formed here differs from the pipeline's file), `pipeline_file_missing`, `refused_set`, `rerun` (the new run of the second code does not give the bytes of the sealed table). Notes do not set the exit code: flags or carrier lines that differ with the own directions (another cloud can carry another line, and no bar reads a flag), orbits on which both codes abstain, warnings of `recompute.py`.

### The command for the test run

**Version 4: two runs were made, as the check advised** (section 13): first the command below without `--rerun-second-code` and with the output folder and console file named there, which takes seconds and writes every part; then the same command with `--rerun-second-code` into a second folder, `results/141_round4_recompute/parts_c_d/test_run_rerun_second_code`, so that the 8 to 10 minutes of the second code come after every part has been written once and nothing is overwritten. The console file lies beside the output folder, not in it.

From the campaign folder, after `shasum -a 256 experiments/141_round4_recompute/parts_c_d.py` has given the checksum of section 9:

```
env -u RFI_UNSEAL_LOCKBOX PYTHONDONTWRITEBYTECODE=1 .env/bin/python -B experiments/141_round4_recompute/parts_c_d.py --run-folder results/137_round4_test/test_run --config experiments/137_round4_test/config_round4.json --out results/141_round4_recompute/parts_c_d/test_run --workers 3 --rerun-second-code > results/141_round4_recompute/parts_c_d/test_run.console.txt 2>&1; echo "exit code $?" | tee -a results/141_round4_recompute/parts_c_d/test_run.console.txt
```

- **Expected running time.** Without `--rerun-second-code` the rehearsal record (256 orbits asked, five sets) took 2.5 seconds. With it, 601 seconds (600 seconds in the run of version 2): 2.3 seconds of wall time per orbit asked, with two worker processes of `r4second.py`. The test run has four sets that were run (N1 was not run, by the protocol) and I did not read how many orbits were asked; for 200 to 260 orbits this gives 8 to 10 minutes, and more if the records of the test families are longer than those of the development orbits. At its peak one process of `r4second.py` needs about 1 GB of memory (its README).
- **The script reads in the run folder,** per set: `predictions.csv`, `second_code.csv`, `second_input.jsonl`, `predictions.sha256`, `stages.jsonl` (the records of stage seal), `not_run.json`, `analysis/r4_analysis_<set>.json`, version 4 also `prep.jsonl` (of which it uses the `orb` entry of the selected orbits that were not asked), and through `recompute.py` `selection.json`, `orbit_table.csv` and `share_curves.csv`; in the root: `seals_anchor.json`, `r4_conclusion.json`, `cost_after_main.json`. It opens no neighbour record, no list of a family and no pilot file. It writes only into `--out`.
- **What to read first:** the table of section 1 of `PARTS_C_D_REPORT.md`, then its section 6 (findings and notes). A set that was not run appears as "not run". If the registered analysis has a bar that is "not decided", findings of the kind `word_own_alone` follow by construction (reading 9); the reading with the own-direction radii as evaluation 2 is the one that stays within the protocol's rule of five.

## 6. Result on the rehearsal record (development stand-in sets; not a test result)

Final version, `results/141_round4_recompute/parts_c_d/rehearsal_dev/`; exit code 0; 23 checksum checks, none failed; 0 findings; 1 note.

| Set (plays) | selected | asked | status differs | beyond T_text | largest difference, text directions (orbit) | beyond T_own | largest difference, own directions (orbit) | signs, K, scope flag or case differ | decided bars on the other side | words changed (own alone; own as evaluation 2) |
|---|---|---|---|---|---|---|---|---|---|---|
| Kdev (K) | 40 | 32 | 0 | 0 | 1.81e-12 (lag111-T011) | 0 | 0.2797 % (lag111-T032) | 0 | 0 | 0; 0 |
| U4dev (U4) | 40 | 32 | 0 | 0 | 2.85e-13 (hpro114-T0005) | 0 | 0.1297 % (hpro114-T0000) | 0 | 0 | 0; 0 |
| N2dev (N2) | 65 | 64 | 0 | 0 | 3.33e-13 (hier114-T0042) | 0 | 1.1009 % (hier114-T0040) | 0 | 0 | 0; 0 |
| N3dev (N3) | 80 | 64 | 0 | 0 | 3.11e-13 (hpro114-T0042) | 0 | 0.1297 % (hpro114-T0000) | 0 | 0 | 0; 0 |
| N1dev (N1) | 64 | 64 | 0 | 0 | 2.50e-12 (liliao_large:roadmap_case1:0.4700_1.8800) | 0 | 0.1896 % (liliao_large:roadmap_case1:0.1200_2.8800) | 0 | 0 | 0; 0 |

- **(c1).** 256 orbits asked; on all 256 both codes give a radius; the 33 linearly unstable orbits have the pair `not_regular` / "not asked" (version 3 printed the first word without the underscore). The three values of the record of stage seal equal this count on all five sets, the largest difference as the same double. Every column of `predictions.csv` that stage seal wrote equals what the script forms, on every row (`second_rel_diff` as the same double on all 256).
- **(c2), own directions.** Medians of the difference per set between 0.018 % and 0.084 %; none beyond T_own = 1.11 %. Patterns, mark, combination and named rule are the same in all three passes (pattern C for both forms, "neither", no rule named).
- **(c2), stability.** 4,352 handed cells compared, none differs. No sign, no K, no "on a line" and no scope flag differs. The largest eigenvalue miss is 5.0e-10 (Kdev) in both codes. The largest difference between an own angle and the stored angle is 8.0e-11 turns (Kdev); on the other four sets it is below 3e-14 turns. The further call gave the sealed `eig_miss` as the same double on 256 of 256 orbits, and the sealed signs and K on all.
- **(d).** The registered pass formed here equals the pipeline's files on all 423 entries compared (81, 69, 91, 91, 91). Of the 29 bars formed, 17 are read for a verdict on their set; all 17 are decided in the registered analysis, and the own-direction radii give the registered outcome on each. All 39 statistics of the own-direction radii lie inside the range of the five registered evaluations; the largest shift against evaluation 1 is 0.0006 (low median of T1, form V, Kdev).
- **The second code run again** (`--rerun-second-code`): the new table has the bytes of the sealed `second_code.csv` on all five sets.

**Every difference found, with its cause.**

| # | What | Cause |
|---|---|---|
| 1 | Text directions: the largest difference between the two codes is 2.9e-13 to 2.5e-12, depending on the set | Rounding: two codes with the same directions and the same integrator package, another order of arithmetic. Eight orders of magnitude below T_text. |
| 2 | Own directions, N2dev, `hier114-T0040`: 1.1009 % for both forms, the largest of the record and below T_own by 0.009 percentage points | This is the development orbit H#039 of the second code's README and of protocol 7.2: the one orbit that set T_own = 1.11 % (1.1009 % rounded up). The library flags it ill-conditioned for both forms (factors 1.84 and 3.32). The script finds the number the protocol states. |
| 3 | Note: N2dev, `hier114-T0028`: the carrier line of form R is (1,3,1) in the library and (2,2,1) in the cloud of own directions | The development orbit H#027 of the second code's README (section 6): two lines with shares 0.503 and 0.501 of the band, so that another cloud carries the other line. Both lines are sign-definite; the flags are equal; the radii differ by 0.09 % and 0.17 %. No bar reads the carrier line. With the text's directions the two codes name the same line. |
| 4 | Kdev: eigenvalue miss up to 5.0e-10 and own angle 8.0e-11 turns from the stored angle, against 1.5e-13 and below on the other sets | Both codes give the same miss (5.03e-10 library, 5.02e-10 second code), so it is a property of the stored angle of that orbit (the frozen preparation), not a difference between the codes. It is five orders of magnitude below the limit of case 4. |
| 5 | Statistics of part (d) with the own-direction radii differ from evaluation 1 by up to 0.0006 | The own-direction radii differ from the registered ones by 0.02 % to 0.08 % at the median; log10 of a factor 1.0008 is 0.0003. No outcome and no word changes. |

## 7. Trials on changed copies, and a cross-check of the substitution

The rehearsal record has no abstention, no status difference and nothing beyond a tolerance, so it reaches none of the branches that write a finding. For that reason the tables of the rehearsal record were copied to a scratch folder and changed, one made-up change per copy (`scratch_trials/make_variant.py`, `drive.sh`). Made-up tables; development orbits; nothing of this is a result.

| Copy | Made-up change | Findings of the final version |
|---|---|---|
| `base` | none | 0; exit code 0 |
| `text_beyond` | one `P_R_s1` times 1.0003 | 1 `beyond_T_text`, 4 `sealed_column`, 1 `checksum` |
| `own_half` | every own-direction radius of N3dev halved | 64 `beyond_T_own`, 4 `bar_side`, 8 + 8 changed words |
| `own_near_T1` | own-direction radii of form R of N3dev times 0.84 | 64 `beyond_T_own`; T1 of form R: registered "met", own-direction outcome "not met" (median x +0.254); word "not met" with the own radii alone and "size not decided" with the own radii as evaluation 2 |
| `own_shift_small` | own-direction radii of form V of U4dev times 0.80 | 32 `beyond_T_own`, bar C on the other side |
| `status` | the second code abstains on one orbit, fails on one, one row removed, one own cloud without a value | 6 `status`, 1 `file`, 6 `sealed_column`; three deciding orbits without an own-direction radius among 53 make the 5 % rule hold (20 x 3 > 53), so T1 reads "not met" for both forms: 2 `bar_side`, 8 + 8 changed words |
| `library_abstains` | the library abstains where the second code gives a radius | 2 `status`, 3 `sealed_column`, and `registered_mismatch` (the pipeline's file was not changed with the table) |
| `both_abstain` | both codes abstain on two orbits, one of them with a made-up eigenvalue miss of 0.0004 in both files | 2 notes with reason and case side by side and 1 note for the miss in both codes; no `status` finding; 1 `stability` (the further call does not give the made-up miss) and `registered_mismatch` (the pipeline's file was not changed with the table) |
| `signs` | a sign, a K check, an eigenvalue miss and `n_on_line` changed in the sealed file | 4 `stability` |
| `handed` | an angle and a K changed in `second_input.jsonl` | 2 `stability` |
| `flag` | a flag and a carrier line of the text cloud changed | 2 `flag_text_directions` |
| `pipeline_word` | a word, an outcome and a statistic changed in the pipeline's analysis file, a pattern in the conclusion | 5 `registered_mismatch`, and 2 + 2 changed words, because the registered words are those of the pipeline's files |
| `not_run` | N1dev replaced by `not_run.json` | the set is printed as not run; pattern F in all three passes; 2 `registered_mismatch` and 2 + 2 changed words against the unchanged conclusion file |

Every copy but `base` also gives the finding `checksum` for the changed file, where the changed file is under the seal. The counts are those of the final version (`scratch_trials/trials_summary_final.txt`). The refusals were tried: `--out` inside the run folder, `--out` under `results/137_round4_test` (nothing was created there), `RFI_UNSEAL_LOCKBOX` set, a missing run folder, a missing `second_code.csv` (each exit code 3), a missing option (exit code 2).

**Cross-check of the substitution** (`scratch_trials/xcheck.py`). The same radii were put in by a second route: copies of the tables in which the radius columns of `predictions.csv` and `orbit_table.csv` hold the own-direction radii, analysed by the unchanged command line of `recompute.py` (for "own alone" all radius columns and a copy of the config with T_own = 0; for "own as evaluation 2" the columns `P_X_second`). Against the output of `parts_c_d.py`: 484 statistics, outcomes and words compared on each of four copies (`base`, `own_near_T1`, `status`, `own_shift_small`), none differs.

**Check of the two reading functions of part (d)** (`scratch_trials/view_check.py`). The rehearsal record has no bar that is "not decided", no uninformative set and no withdrawn word. The functions that read the pipeline's analysis file and the output of `recompute.py` into one layout were therefore also run on the three made-up outcome records of the rehearsal (`results/137_round4_test/rehearsal_dev/made_up_outcomes/`, with the outputs that the first pass wrote for them): 1,133 statistics, outcomes and words compared, none differs. These records reach "not decided" for T1, C and the control check, "uninformative", "not read", "met in full", a set that was not run, and the patterns A, E and F. Parts (c) and (d) themselves were not run on these records: they hold no file of the second code.

## 8. Changes since the version first tried

The first version (`frozen_v1/parts_c_d_v1_as_first_tried.py`, SHA-256 in section 9) was frozen before its first run and gave, on the rehearsal record, the counts of section 6 and exit code 0 (`frozen_v1/rehearsal_dev_first_try/`). Changes made afterwards, none driven by a number of the rehearsal record. Changes 1 to 5 are version 2 (SHA-256 `61c586224f112d7f765d5f4171572a42ab6f9ced442a3b7f21019ae874304f78`), whose full output on the rehearsal record, with the second code run again, is kept in `superseded_v2/`; change 6 is version 3, the final one. All three versions gave the same counts on the rehearsal record:

| # | Change | Reason |
|---|---|---|
| 1 | An orbit for which the second code was to be asked and that has no row has no radius in the own-direction evaluation (version 1 left the registered radii in place) | Seen in the trial `status`; version 1 contradicted reading 11. Stage seal refuses a file with a missing row, so the case is not expected in a sealed run |
| 2 | The columns `second_sha256`, `second_version`, `library_sha256` of `predictions.csv` are compared | completeness of the comparison with what stage seal wrote |
| 3 | An eigenvalue miss above 1e-4 is a finding when one code alone has it, or when the second code gives a radius all the same; in both codes together it is a note. An error of the further call on an orbit on which the second code gives no radius is a note | version 1 would have listed an abstention that both codes share as a difference |
| 4 | Orbits on which both codes abstain are printed with the library's reason and the second code's case, as notes | reading 5 |
| 5 | The report prints, per set, the distance to the next eigenvalue, the moduli of all 12 eigenvalues and the differences of `kappa_exact` and `rho_S2`; `SHA256_outputs.txt` is written | output only |
| 6 | Version 3: a finding of the kind `bar_side` says when the 5 % rule holds in the own-direction evaluation, and the report prints one line per bar on which the rule holds in any evaluation | Seen in the trial `status`: the statistic printed lay inside the bar while the outcome was "not met". Text only; no number, count, finding or exit code changes |

## 9. Checksums

| File | SHA-256 |
|---|---|
| `experiments/141_round4_recompute/parts_c_d.py`, version 4, the version run on the test run | `5ca295b9583e5c642e41361895b588b075010b1082ae9b1043434a4b307c0444` |
| version 3, the version that was checked; kept as `results/141_round4_recompute/parts_c_d/repair_v4/parts_c_d_v3_as_checked.py` | `33e3407cd553405ef26e4e2a21d09011fcec8a8aa7b2378b4b93734dbd3c7d5f` |
| `results/141_round4_recompute/parts_c_d/frozen_v1/parts_c_d_v1_as_first_tried.py`, frozen 28 December 2026, 09:23:26 UTC, before its first run | `d44b16ba093bad53f6debe41f237ebaf800b2a52ce0c55f7933eb5e7564b7402` |
| `experiments/141_round4_recompute/recompute.py` (imported, not changed; the script checks it) | `18fc9f33fb8c58eb3094873b728cd5b4002fff33c7e967f5b23eab08a504c2e4` |
| `experiments/136_round4_second_code/code/r4second.py` (imported and run, not changed; the script checks it against this value and against line 8 of every seal) | `94ed0627492536f66c2e7391ce90b5dfcc9becd6bff4cc60473b365f0a7143c1` |

`results/141_round4_recompute/parts_c_d/SHA256.txt` holds these and the checksums of the outputs. Times are those of the clock of the machine.

## 10. What was read for this work

`PROTOCOL_ROUND4.md` sections 4.1, 7, 8.1 to 8.4, 8.6 to 8.8, 9.1, 9.5 to 9.8, 13.5, 13.6; `experiments/137_round4_test/INTERFACE.md`; `experiments/136_round4_second_code/code/README.md` and `r4second.py`; `experiments/141_round4_recompute/README.md`, `recompute.py`, and of `rc_compare.py` the table of words and the lines that compare the bars; the two configs (`tolerance`, `scope`, `bars`, `uninformative`, `rule`, `neighbours`, `order_of_sets`, `plays`); `LOGBOOK.md`, read only: the lines of entry 43, correction 3, and the lines that state the checksums of the first pass; `ROUND4_FREEZE_MANIFEST.txt`, searched for the names of the files touched. Of the pipeline's code, to learn how a reason of an abstention is written and where the library fills `eig_miss`: `r4_workers.py` lines 236 to 262 and nine lines of `r4_rule.py` found by a search. Of the rehearsal record: the files named in section 3.

Two commands went further than intended, and are said here. (1) The file names of `results/141_round4_recompute/test_run/` (the outputs of the first pass on the test run) were printed once by a listing of the parent folder; none of those files was opened. (2) At the end, to check that this work had written nothing under `results/137_round4_test/`, one `find` for files newer than the start of the work walked that folder, `test_run/` and `manifest_checks/` included. It read file times only, its output was filtered to leave out `test_run/`, and it printed nothing. No file under `results/137_round4_test/test_run/` or `results/137_round4_test/manifest_checks/` was opened, and no name or content of such a file was seen.

**Checks made at the end of the work:** `shasum -a 256 -c ROUND4_FREEZE_MANIFEST.txt` gave OK for all 375 lines (the manifest lists no file of the test run); `recompute.py`, `rc_compare.py` and `raw_pass.py` have the checksums that the logbook states; `LOGBOOK.md` was last written before this work began; no bytecode folder was written under experiments 136, 137 or 141.

## 11. Limits

- Version 3 was built and tried by one agent and checked by a second. The lines that version 4 changes were written by a third agent and tried by that agent alone; no second agent has read them.
- **Part (d) is not independent of the first pass:** it is the arithmetic of `recompute.py` with other radii. What it adds is the radii. An error of `recompute.py` that the pipeline shares would not show.
- **The second code is a limited check of the library** (protocol 7.3): both use the same Taylor integrator package, both read the same preparation rows, and the second code is handed the angles, the signs, K and m. Its own quantities test whether the stored angles and signs belong to the return map of the stored state; they do not test the frozen preparation's labeller, its twist matrix or m.
- **One cloud of own directions**, one generator, one seed. The spread of the own-direction radii over seeds was not measured, so "the own-direction radii leave every word as it is" is a statement about this one cloud.
- The reading "one evaluation in place of five" is mine (reading 9); the protocol gives none. The second reading is printed beside it.
- **The part added in version 4 is a limited check of labeller A.** It uses the second code's integrator (the Taylor package that the library also uses) and the starting state that the frozen preparation stored. It forms one number per orbit, the largest eigenvalue modulus of a 12 x 12 matrix in double precision. It does not form the verdict of labeller A, its margin or its ladder of precisions, and it has no tolerance of its own.
- The rehearsal record reaches no branch that writes a finding; those branches were run on made-up changes only (section 7). The abstention branch of part (c1) with real reasons of the library was not run on any record.
- Agreement on development records says that the script and the pipeline give the same numbers on those inputs. It says nothing about the test families.

## 12. Version 4: the repair after the check (28 December 2026, agent `parts-cd-run`; made after the result of round 4 was known and before the script was run on the test run)

The check of version 3 (agent `parts-cd-check`) returned one major and six minor findings and the verdict "not ready". I read each against the protocol text and the files before changing anything.

**The major finding holds.** Protocol 13.5 (c) asks for the second code's "own linear stability quantities, on every selected orbit". The selected orbits of a set are its in-scope orbits and its linearly unstable orbits (`INTERFACE.md` 5.1: only the groups `in_scope` and `linearly_unstable` can be selected). Version 3 formed nothing of the second code for the linearly unstable ones and counted each as an equal status pair. Protocol 7.1 says that the second code is not asked for such an orbit, so no prediction of it exists; but its functions do give a return map for any stored state, and the largest eigenvalue modulus of that map is a linear stability quantity of its own that can be set beside the column `mu`. The statement of version 3 that nothing of the second code's own exists to compare for the label was therefore not right for the multiplier. These are the orbits that bar W reads.

Version 4 is made from version 3 by `results/141_round4_recompute/parts_c_d/repair_v4/apply_repair_v4.py` (23 exact replacements, each of which must match once); version 3 is kept beside it as `parts_c_d_v3_as_checked.py`.

| # | Change | Finding of the check | Reason |
|---|---|---|---|
| 1 | New part `part_c2_not_asked` with `multiplier_job` and `w_bin`; report section 4.3; a column of the table of section 1 and of the console line; two lines of "what this script did not check"; `prep.jsonl` named among the files read and its SHA-256 printed | major | Section 3, "(c2) The selected orbits for which the second code was not asked", and reading 4 of section 4 say what is formed and when a finding is written. No tolerance is registered for the difference between `mu` and the second code's modulus; the three cases that write a finding were fixed before the run on the test run |
| 2 | The table of section 1 and the console line have the count "one of library and own-direction cloud alone gives a radius" | minor 1 | In version 3 a set with such findings could read "status differs 0; beyond T_own 0" in the table |
| 3 | An error of the script itself ends with exit code 4 and a last line that begins "ERROR" | minor 3 (a) | In version 3 it ended with exit code 1, the code of "at least one finding; the report is written" |
| 4 | In the further call, an error inside `k_from_text` leaves K empty and the other quantities in place | minor 3 (c) | `r4second.py` itself does this (`_k_check`); version 3 made the whole call of that orbit an error |
| 5 | A finding of the kind `bar_side` on a T3 bar prints the registered T1 and T2 words of that form and set, and that the T3 word enters the word of a form only when T1 and T2 are met (table of protocol 9.1) | minor 6 | T3 counts as read for a verdict also where it enters no word of the form; the listing is kept and now says so |
| 6 | The status label of a linearly unstable orbit is printed as `not_regular`, the pipeline's prediction kind, with a sentence that says what it is; the figure "largest abs(modulus - 1) over all 12 eigenvalues" says that it includes the eigenvalues that lie at 1 in exact arithmetic | minor 7 | wording |

**Not changed, and why.** Minor 3 (b), the run of the second code comes before part (d): met by the order of the two runs on the test run (section 5), not by a change of the script. Minor 4, the console file lies beside the output folder: accepted as it is. Minor 5, which reading counts for "a decided bar on the other side" and whether "split" counts: this is the coordinator's decision; the script lists both readings, each finding under its own kind, and `SCRIPT_SHA256_BEFORE_THE_TEST_RUN.txt` states this before the run.

**Version 4 on the rehearsal record** (development stand-ins; not a test result; `results/141_round4_recompute/parts_c_d/rehearsal_dev_v4/`, with `--rerun-second-code`, 595 seconds): exit code 0, 0 findings, 1 note (the carrier line of `hier114-T0028`, section 6), 23 checksum checks with none failed; the second code run again gives the bytes of the sealed table on all five sets. Every number of every output file equals that of version 3 (`repair_v4/trials/rehearsal_v3_against_v4.txt`: the only differences are the new part, the label `not_regular`, the checksum of `prep.jsonl` and one more line of "not checked").

The new part on the rehearsal record:

| Set | selected orbits not asked | with a multiplier of the second code | largest abs(second code / mu - 1) (orbit) | smallest multiplier of the second code | orbits by bin of the W sentence, the same for mu and for the second code | period, rotation and masses against `predictions.csv`: cells compared; differing |
|---|---|---|---|---|---|---|
| Kdev | 8 | 8 | 1.22e-13 (lag111-T005) | 1.1826197 | 1.1 to 2: 2; above 2: 6 | 40; 0 |
| U4dev | 8 | 8 | 6.66e-14 (hpro114-T0097) | 1.2404369 | 1.1 to 2: 7; above 2: 1 | 40; 0 |
| N2dev | 1 | 1 | 2.66e-15 (hier114-T0022) | 1.0100928 | 1.01 to 1.1: 1 | 5; 0 |
| N3dev | 16 | 16 | 6.66e-14 (hpro114-T0097) | 1.1408037 | 1.1 to 2: 13; above 2: 3 | 80; 0 |
| N1dev | 0 | | | | | |

**Trials of the new branches on changed copies** (made-up changes on scratch copies of the rehearsal record; `repair_v4/trials/mkvar.py`, `runvar.sh`, `trials_summary_v4.txt`, `consoles/`):

| Copy | Made-up change (set N3dev) | Outcome |
|---|---|---|
| `base` | none | 0 findings, exit code 0 |
| `mu_other_bin` | `mu` of one linearly unstable orbit set from 1.64 to 5.93 | 1 `stability` (bin "above 2" against "1.1 to 2"), 1 `checksum`; exit code 1 |
| `mu_same_bin` | the same `mu` times 1 + 1e-6 | no `stability` finding (the difference is printed; no tolerance is registered), 1 `checksum`; exit code 1 |
| `no_prep` | `prep.jsonl` removed | 1 `file`; exit code 1 |
| `period_cell` | the period of one `orb` entry times 1 + 1e-9 | 1 `file`; exit code 1 |
| `stable_state` | the `orb` entry of a linearly unstable orbit replaced by that of a linearly stable one | 5 `file`, 2 `stability` (another bin; largest modulus 1.00000003, not more than 1e-4 above 1); exit code 1 |
| `no_orb` | one `orb` entry removed | 1 `stability` (no multiplier); exit code 1 |
| `bad_state` | a starting state of 11 numbers | 1 `stability` for that orbit alone (the call ended with an error); exit code 1 |
| `broken_table` | `share_curves.csv` replaced by two lines of no meaning | exit code 4, last line "ERROR: ..." |

Changes 2 and 5 were tried on three scratch copies of the checking agent (`v_own_all_missing`, `v_T3_three`, `v_T2_two`): apart from the texts of changes 1, 2 and 5, the findings of version 4 are those of version 3 line for line (`consoles/ck_*.console.txt`). Change 4 was tried by replacing `k_from_text` in memory by a function that raises (`kcheck_trial.py`): K is empty and every other quantity of the call is unchanged.

**What the repair does not reach.** The lines that version 4 adds were read by no second agent. The new part forms one number per orbit and has no registered tolerance. Its three finding cases ran on made-up changes only. The verdict of labeller A is not formed again.

## 13. The run on the test run (28 December 2026, agent `parts-cd-run`; made after the result of round 4 was known)

**Order of events.** The SHA-256 of version 4 (`5ca295b9583e5c642e41361895b588b075010b1082ae9b1043434a4b307c0444`) was written into `results/141_round4_recompute/parts_c_d/SCRIPT_SHA256_BEFORE_THE_TEST_RUN.txt` at 10:38:42 GMT, with the readings fixed before the run and with what I had seen of the test by then. The script was not changed afterwards. Two runs followed, with the two commands of that file:

| Run | Output folder, console text | Start and end (GMT) | Exit code | Findings; notes | Checksum checks made; failed |
|---|---|---|---|---|---|
| 1, without a run of the second code | `test_run/`, `test_run.console.txt` | 10:38:46 to 10:38:48 | 0 | 0; 0 | 19; 0 |
| 2, with `--rerun-second-code` | `test_run_rerun_second_code/`, `test_run_rerun_second_code.console.txt` | 10:38:57 to 10:47:30 | 0 | 0; 0 | 19; 0 |

The JSON files of the two runs are equal in every entry apart from times and the entries of the second code's new run; the two reports differ in their time line and in the sentence on that run. In run 2 the second code, run again on the sealed `second_input.jsonl` of K, U4, N2 and N3, gave the bytes of the sealed `second_code.csv` on all four sets. Set N1 was not run (gate) and appears as "not run".

**What the report of run 1 states** (`test_run/PARTS_C_D_REPORT.md`, SHA-256 `b38b1d9e8971490815c1afb37a0eadda4889a498275801bbc5994b0faa05f084`; every number below is in it or in the JSON files beside it):

| Set | selected | second code asked | linearly unstable, not asked | status differs | beyond T_text | largest difference, text directions (orbit) | beyond T_own | largest difference, own directions (orbit) | orbits that differ in a sign, K, a scope flag or a case | decided bars on the other side | words changed (own alone; own as evaluation 2) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| K | 40 | 32 | 8 | 0 | 0 | 3.10e-12 (r4k-T0006) | 0 | 0.2124 % (r4k-T0013) | 0 | 0 | 0; 0 |
| U4 | 40 | 32 | 8 | 0 | 0 | 1.56e-13 (r4u4-T0013) | 0 | 0.1048 % (r4u4-T0016) | 0 | 0 | 0; 0 |
| N2 | 84 | 76 | 8 | 0 | 0 | 3.55e-11 (r4n2-T0030) | 0 | 0.1740 % (r4n2-T0038) | 0 | 0 | 0; 0 |
| N3 | 80 | 64 | 16 | 0 | 0 | 6.04e-11 (r4n3-T0091) | 0 | 0.2685 % (r4n3-T0233) | 0 | 0 | 0; 0 |

- **(c1).** 204 orbits asked; both codes give a radius on all 204; no abstention in either code. The record of stage seal and every column that it wrote equal this count on all four sets.
- **(c2), own directions.** No orbit beyond T_own = 1.11 %; the largest difference is 0.2685 %. No flag and no carrier line differs, with the text's directions or with the own directions.
- **(c2), stability.** 3,468 handed cells compared, none differs. No sign, K, "on a line" or scope flag differs; the further call gave no error on 204 orbits and reproduced the sealed columns on all. The largest eigenvalue miss is 3.2e-10 (K, the same in both codes); the largest difference between an own angle and the stored angle is 5.0e-11 turns (K).
- **(c2), the 40 selected linearly unstable orbits.** The second code's return map gives a multiplier for all 40. The largest abs(second code / mu - 1) is 4.5e-10 (`r4n2-T0198`); no bin of the W sentence differs; the smallest multiplier of the second code is 1.0298 (`r4n2-T0180`), so none is within 1e-4 of 1. No tolerance is registered for this difference.
- **(d).** The registered pass formed here equals the pipeline's files on 332 of 332 entries. 23 bars were formed; 13 are read for a verdict on their set; all 13 are decided in the registered analysis, and the own-direction radii give the registered outcome on each. No word, class, pattern, mark, combination or named rule changes in either reading: pattern F for form R and for form V, mark not reached by either, combination "neither", no rule named. All 31 statistics of the own-direction radii lie inside the range of the five registered evaluations; the largest shift against evaluation 1 is 0.0005 (median x of T1, form R, N2: +0.2633 against +0.2638; bar 0.25, not met in both).
- `test_run_count_by_a_second_route.txt` holds a count of part (c) made after the run by a short script that imports nothing of the campaign (`repair_v4/trials/own_count.py`); it gives the same counts and the same largest differences.

**Checks after the two runs.** `shasum -a 256 -c ROUND4_FREEZE_MANIFEST.txt`: OK on 375 of 375 lines. `recompute.py`, `rc_compare.py` and `raw_pass.py` have the checksums of `LOGBOOK.md` entry 40. No file under `results/137_round4_test/` is newer than the start of this work; `LOGBOOK.md` was last written at 09:11, before it. No bytecode folder under experiments 132, 136, 137 or 141. No git command was run.

**What parts (c) and (d) as run do not cover.** The limits of section 11 stand. In short: the own-direction radii are one cloud with one seed; part (d) is the arithmetic of the first pass with other radii, so an error that `recompute.py` and the pipeline share would not show; both codes use the same integrator package and the same preparation rows; m, the twist matrix, the twist status and the verdict of labeller A are not formed again; scope conditions 1 and 2 are not formed again, and condition 3 is formed with the handed K and m; bar W, the horizon part and the sentences are not formed again; no finding branch of the script ran on the test run, because the test run gave no finding. The lines added in version 4 were read by no second agent. During run 2 a reading script of a fraction of a second was started once, so that five processes existed for that moment.
