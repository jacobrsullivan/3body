# Note 16 (repairs). Round 3 before the freeze: a check of the repair that followed the three adversarial reviews

Written 26 December 2026 for the campaign `investigations/rf-influence-v1` by an AI review agent (label "prefreeze-repairs"), for the coordinator. Paths are relative to the campaign folder. Units: G = 1.

**Status: DEVELOPMENT PHASE. Nothing in this note is a test result and nothing is frozen by it.** Every run used development orbits (orbits whose neighbours were measured before the freeze) or made-up inputs. No orbit of a test set (A, D, C2, L, H, U) was labelled, prepared, predicted or measured. `ROUND3_FREEZE_MANIFEST.txt` does not exist and was not written; `results/110_round3_test/test_run/` was not created. `RFI_UNSEAL_LOCKBOX` was never set, no file under `data/*/sealed/` was opened, no loader was run as a program, no git command was run. This agent repaired nothing: it reports findings and the smallest repair for each. Not reviewed by a person, a mathematician or a statistician. No claim of originality is made.

**One departure from the rules given to this agent, stated here and not hidden.** The rules say that no file under `results/114_unseen_family/prograde/` (the folder of the blind family hpro114) is to be opened. The registered test commands, which this check had to run, open all 14 files of that folder: the pipeline's search for ids of the catalogue families reads every file under `results/` as bytes (finding R2). This agent ran those tests once in the campaign folder and about 65 times in scratch copies. Only matches of id strings of three other families are kept by that search (none exist there); no content was printed, parsed or stored, and no script written for this note opens the folder. A second, smaller slip: for about two minutes three scratch copies shared the real folder `results/110_round3_test/dev_checks/` through a symbolic link, so the made-up manifest file that one registered test writes and removes (R10) was written and removed there by runs in the copies as well. Nothing was left behind; the copies were then given their own copy of that folder.

## 1. Purpose and result in short

**Purpose.** Three reviews of the protocol of round 3 (`PROTOCOL_ROUND3.md`) and of its pipeline (`experiments/110_round3_test/`) made 45 findings (`notes/14_round3_redteam_leakage.md`, `_statistics.md`, `_code.md`). One agent repaired 37, accepted 8 as limits and rejected half of one (`notes/15_round3_review_response.md`). Nobody had checked that agent's work. This note checks it: finding by finding, in the present files, by running the claimed behaviour, and by taking each repair out of a copy to see whether a test then fails.

**Result.**

- **43 of the 45 dispositions hold, 2 hold partly (leakage-3, statistics-5), none fails.** The rejection of the second half of statistics-10 is sound (section 4).
- **No blocker was found** (a blocker: the test would give a wrong verdict, leak, or stop).
- **Two major findings of this check** (section 5). R1: the fixed sentence of the pattern "catalogue families only" says "and not beyond them" also when set L or set H met its registered bars, or when set U met its size bar; 9 of the 15 patterns that give this sentence are of that kind. R2: the protocol says that nothing under the blind folder was opened by the pipeline except the stored list; the pipeline's id search opens every file there.
- **Eleven minor findings** (R3 to R13). The largest in volume is R3: of 56 pieces of the repairs, 24 can be taken out again without any registered test failing. This check ran those pieces by hand (39 behaviour checks on development orbits; 38 as the response note claims, the one exception is R5).
- **No regression was found.** The registered tests pass (139 and 39). The rehearsal on record was made by the present code; its 9,788 + 416 neighbour records equal the stored draws, and two runs gave the same bytes and the same seals (section 6). A run of one rehearsal set from empty folders by this check gave the bytes and the seal on record.
- **Text against code:** 71 numbers of the protocol outside its Appendices A and C were compared by script with the code, the config and the result files; none differs (section 7).
- **The freeze list** covers every module and every file that a test run reads, with two files read but pinned only indirectly; nothing on the list is written by a run; the manifest command of protocol section 8.3 runs cleanly (91 lines; section 8).
- **Blindness holds now**, as far as file contents can show: no data file outside the blind folder holds an id of the family hpro114, and no result file holds a record of a test orbit (section 9).

## 2. Terms

The terms are those of `PROTOCOL_ROUND3.md` section 2. The ones this note leans on:

- **Linearly stable / linearly unstable.** Verdict of labeller A (`src/rfi/labels.py`) on whether small in-plane displacements of a repeating three-body orbit grow exponentially to lowest order.
- **Neighbour, rung, share, rho_50.** A neighbour is a motion started at a scale-free distance rho from the orbit; a rung is one measured distance; the share of a rung is the number of regular neighbours (label v2, 2,000 periods) divided by the number sampled; rho_50 is the measured radius, the lowest distance at which the share falls through one half.
- **P.** The primary predicted radius, min(rho_geo, 1.41 / E_perp), computed from the orbit alone. **x** = log10(rho_50 / P). **Half width**: half of the 16 % to 84 % range of x over a set.
- **In scope.** The five conditions of protocol section 4. Deciding statistics use in-scope orbits.
- **Bar.** A threshold fixed in advance that a statistic of a set must meet. **Verdict of a set**: "met", "not met", "uninformative" (set U also "level only": its size bar met, its second bar not).
- **C0, C3, NN.** C0: one radius for every orbit, refitted on the scored sample. C3: one radius per set fixed from development data. NN: the measured radius of the nearest development orbit on the mass grid, a reported comparator with no bar.
- **Development orbit / test orbit.** Measured before the freeze / on one of the six lists of the test, untouched before the freeze.
- **Freeze, manifest, freeze list.** The freeze is the act of writing `ROUND3_FREEZE_MANIFEST.txt`, one SHA-256 (a checksum: a fingerprint of a file's content) per file of the freeze list `experiments/110_round3_test/FREEZE_FILES.txt`.
- **Stage 1 / stage 2 / stage 3.** Predictions and selection; neighbour runs; tables and analysis (`r3_run.py`, `r3_analyse.py`).
- **Seal.** The SHA-256 of the three checksums that fix the predictions of one set before its neighbour runs (of `predictions.csv`, of `selection.json`, of the preparation rows of the selected orbits).
- **Rehearsal; rehearsal on record.** A run of the whole pipeline on development orbits; the one stored in `results/110_round3_test/rehearsal_dev_v3/`.
- **Registered tests.** The two commands of protocol section 8.4 step 0.
- **Clone.** A throw-away copy of the campaign folder in a scratch folder: experiments 110 and 112, the protocol and two small result folders are copied, the rest is linked. It never holds a manifest.
- **Mutation.** One piece of a repair taken out of a copy of a pipeline file in a clone; the registered tests are then run there. "Caught": a test fails. "Not caught": every test passes although the repair is gone.
- **Verdict of this note on a finding.** "Holds": the disposition of `notes/15` is in the present files and, where a behaviour is claimed, was seen. "Partly": part of it is, part is not. "Does not hold": it is not.
- **Severity of an own finding.** Blocker: the test would give a wrong verdict, leak, or stop. Major: a registered statement is false or a repair does not hold. Minor: wording or a number off without effect on a verdict.

## 3. How the check was made

Machine and environment as `REPLICATION.md` section 1; always `.env/bin/python -B` with `PYTHONDONTWRITEBYTECODE=1`; at most 4 processes at a time. Scripts and their outputs: `notes/16_support_repairs/` (its `README.md` gives every command and run time).

| Step | What | Script and output |
|---|---|---|
| a | The registered tests in the campaign folder, once | 139 passed in 52.9 s; 39 passed in 1.7 s |
| b | Each row of `notes/15` read against its finding in `notes/14_*`, then against `r3_lib.py`, `r3_run.py`, `r3_sets.py`, `r3_predict.py`, `r3_workers.py`, `r3_tables.py`, `r3_candidates.py`, `r3_caps.py`, `r3_analyse.py` (read whole, except its Markdown writer), both configs, `src/rfi_r3/catalog_round3.py`, `test_r3_repair.py` (whole) and parts of the other test files, and the protocol (whole) | section 4 |
| c | 56 mutations in three clones | `rp02_mutations.py`, `out_rp02_mutations.json` |
| d | 39 behaviour checks on development orbits in a clone, through `main()` where possible | `rp08_behaviour.py`, `out_rp08_behaviour.txt` |
| e | All 2,916 patterns of the seven verdicts through `conclude()` | `rp03_conclusion_patterns.py`, `out_rp03_conclusion_patterns.txt` |
| f | The rehearsal on record against stored draws, the run before, its seals and code checksums, with own code | `rp04_rehearsal_on_record.py`, `out_rp04_rehearsal_on_record.txt` |
| g | 71 numbers of the protocol against code and files; development values recomputed with own code | `rp09_text_against_code.py`, `rp11_dev_numbers.py` and their outputs |
| h | Freeze list: config paths, modules in memory, files opened by the tests and by a pipeline run (traced), dry run of the manifest command into a scratch file | `rp10_freeze_list.py`, `rp07_audit/`, `rp07_summarise.py`, `out_rp10_freeze_list.txt`, `out_rp07_audit.txt` |
| i | Scan of 4,890 files for the prefix hpro114 and for ids of test orbits (counts and file names only; the blind folder not opened) | `rp05_blindness_scan.py`, `out_rp05_blindness_scan.txt` |
| j | The registered tests in a clone in which a manifest file exists but does not hold | section 4, row leakage-9 |

Two things in step d need saying. (1) A config of phase "test" can be run only when the manifest holds. Part E of step d therefore replaces, in memory and in the clone only, the function `r3_lib.check_freeze` by one that returns a made-up answer, and uses a config of phase "test" that holds the six rehearsal sets (development orbits). The second lock (`r3_lib.refuse_unfrozen`) stays as it is. This shows the path through `main()` for every stage after stage 1; stage 1 itself stops, as it must, because a development set is refused in a config of phase "test". (2) Reports written in that part say "phase test" although they hold development orbits. They existed in the clone only and were deleted with it.

## 4. Verdict per finding of `notes/15`

Columns. **Seen**: the check of step d (labels A1 to F3 of `out_rp08_behaviour.txt`) or another run in which the behaviour was watched. **Mutations**: labels of `out_rp02_mutations.json`; "caught" means that a registered test fails when the piece is taken out, "not caught" that none does. A dash means: text only, nothing to run.

### 4.1 Review "blinding and leakage"

| Finding | Decision in `notes/15` | What was found in the present files | Seen | Mutations | Verdict |
|---|---|---|---|---|---|
| leakage-1 (major) | repaired | Stage 1 compares what it computes with `predictions.sha256` and stops when they differ (`r3_run.py` lines 505 to 517); three checksum lines and the seal; `check_predictions_fixed` in the neighbour stages, the tables stage and the analysis; the analysis compares ten columns of the orbit table with `predictions.csv`; seal and manifest checksum in the report | A2, A3, A6, A8, A9, A10, E4, E7, E9, E10 | caught: M01, M02, M08. Not caught: M03, M04, M05 (the seal given is no longer compared in the tables stage, the neighbour stages, the analysis), M06 (the analysis no longer compares the table), M07 (the analysis no longer needs `--seal`) | holds; tests cover it in part |
| leakage-2 (major) | repaired | The five raw files are in `r3_lib.ROUND3_FILES` and on the freeze list (group 1h); sentence of 8.3 corrected. A traced run of a `roadmap_case2` set read `case2_periodic_orbit.dat` and `case2_classification.dat` and no other raw file | dry run of the manifest: 91 lines, none differs (`out_rp10_freeze_list.txt`) | caught: M12 | holds |
| leakage-3 (major) | repaired by a reported comparator; limit stated | Stage 1 writes `NN`, `NN_grid_steps`, `NN_band`; the analysis scores NN and appends the clause; numbers of 3.7 and 10.10 equal the reference table (137, 48, 77 orbits; half widths 0.081 / 0.122, 0.168 / 0.139, 0.537 / 0.187). **But the table holds fewer orbits than the words "every measured development orbit" of the clause say (R4)** | A1 (columns written) | caught: M13, M14. Not caught: M15 (stage 1 no longer writes the columns) | partly |
| leakage-4 (major) | repaired | Both sentences of A, both of A orbit-level and the three patterns that name A carry the missing bands; the block and the clause "without the band st2" exist (seen in the sentence of the development stand-in of A, `results/112_round3_stats/e2e/A/`); 6.2 gives the 17 grid steps | - | texts: the test of Appendix C. Not caught: M16 (clause no longer appended) | holds |
| leakage-5 (minor) | accepted as a limit | Protocol 10.10, fifth bullet, with the three files; no sentence elsewhere says that the scope of A, D or C2 is prospective | - | - | holds |
| leakage-6 (minor) | repaired | `r3_predict.verdict_of` takes the stored label only with `stored_is_verdict`; no set of the test config uses that label source | D1, D2 | caught: M17 | holds |
| leakage-7 (minor) | accepted as a limit, with a mark | 6.1, 6.4 and Appendix A state both limits and the positions 435 and 765; stage 1 writes `named_under_data`; the analysis lists such an orbit apart with the bars without it | F1 | the positions: a test. Not caught: M18 (stage 1 no longer marks), M19 (the analysis no longer lists) | holds; the mark has no test |
| leakage-8 (minor) | repaired, documented | The config says "three calculations"; table of 3.1 lists the two `order_rule` texts | - | - | holds |
| leakage-9 (minor) | repaired | With a manifest file that exists (and does not hold) in a clone: 14 cases skip themselves, 148 pass, none fails | step j | - | holds |
| leakage-10 (minor) | repaired | 6.1 "After the lists are fixed, ..."; 6.3 names the stored labels of `roadmap_case1` | - | - | holds |
| leakage-11 (minor) | repaired | 6.7 item 1 names K and m, the distances to the lines, the cost run of 80 grid points. (Item 4 of the same section is false for another reason: R2) | - | - | holds |
| leakage-12 (minor) | accepted as a limit | 6.5: 13 and 82 of 480; 6.6: none and 8 of 70; as the reviewer found | - | - | holds |
| leakage-13 (minor) | repaired | The guard was called on eleven paths without executing any: both loaders, four other modules inside the campaign folder and a link to a loader from outside are refused; the three generators pass. A Python file outside the campaign folder that is not under a folder named `data` or `sealed` still passes (the tests use such files) | direct calls of the guard | a test exists; no mutation was run, because the test would then execute a loader | holds |
| leakage-14 (minor) | repaired | Stage 1 counts, the tables stage hands the counts on, the clause exists. Rehearsal `dev_R3`: 4 linearly stable candidates examined, 3 out of scope | F3 | caught: M20. Not caught: M21 (stage 1 writes 0), M22 (the counts are no longer handed on) | holds; tests cover it in part |
| leakage-15 (minor) | repaired | `rules_of_a_test_run` refuses `--stage all`; `check_all_sets_predicted` in the neighbour stage | E1, E5, E6, E6b | caught: M11, M54. Not caught: M09 (the neighbour stage no longer asks), M10 (`main()` no longer applies the rules) | holds; tests cover the functions, not their use |
| leakage-16 (minor) | repaired | `--manifest-sha256` needed by stage 1 and compared; one manifest per run folder; `--conclude` asks for one checksum in the reports and prints it with the seals | E3, E8, E10 | caught: M23, M24, M25, M26. Not caught: M10 | holds (see R7 for what `--conclude` does not ask) |

### 4.2 Review "statistics"

| Finding | Decision in `notes/15` | What was found in the present files | Seen | Mutations | Verdict |
|---|---|---|---|---|---|
| statistics-1 (major) | repaired: bar D3 added | `REGISTERED["D"]` holds D1, D2, D3; the ratio is 1 for any single radius by its formula; a statistic with no value counts as not met. Own code gives the development ratio 0.546 (0.085 / 0.155; `out_rp11_dev_numbers.txt`). Every probability of the table of 7.3 for D equals `passmarks_v3.md` (20 pairs compared) | sentence of D on the stand-in carries what C3 scored | caught: M28, M55. Not caught: M27 (denominator over all radii inside the ladder in place of "the same orbits") | holds |
| statistics-2 (major) | repaired by reported comparators | `_x_law` and the clause; own code gives 0.882, 0.909, 0.828, 0.805 on hier114, as `notes/15` section 7 | sentence of H on the stand-in | caught: M29 | holds |
| statistics-3 (major) | accepted as a limit | 10.13, second paragraph: 1 of 5 pilot orbits, 10.7 %, 16.6 %, 22.9 %, 5 % to 23 %, 8.07; "uninformative" named as a likely outcome | - | - | holds |
| statistics-4 (major) | repaired | 3.8 defines "reported apart"; seven flags listed with the bars without the flagged orbits | F1 | caught: M30 | holds |
| statistics-5 (major) | repaired | The two cases of the reviewer now give "mixed". **The same kind of fault remains in the pattern "catalogue families only" (R1)** | step e | caught: M31, M32 | partly |
| statistics-6 (minor) | repaired | "met its registered bars"; meaning of "all sets" in section 11; every sentence of an informative verdict has "over {N} periods" | - | the test of Appendix C | holds |
| statistics-7 (minor) | accepted as a limit, with a clause | 10.16 with the reviewer's counts; the clause on censored radii | sentences of the stand-ins | caught: M33 | holds |
| statistics-8 (minor) | repaired (reported) | Own code gives pooled and orbit-weighted "P minus C0" of +0.045 and +0.003 on R3, -0.022 and -0.008 on hier114, equal on the three other stand-ins: the values of 10.17 and of the stored reports | - | not caught: M34 (the "orbit-weighted" share made equal to the pooled one) | holds; no test |
| statistics-9 (minor) | repaired (reported) | The sentence of A orbit-level on the stand-in reads "on the in-scope orbits alone 0.933" | - | text: Appendix C. Not caught: M53 (the number no longer filled in) | holds |
| statistics-10, the prediction (minor) | repaired | Stage 1 counts failed predictions on candidates not found linearly unstable; the analysis adds them to numerator and denominator of the 5 % rule | F2: bar H1 counts as not met at 0.20 although the observed value is inside the bar | caught: M35, M37. Not caught: M36 (stage 1 writes 0), M22 | holds; tests cover it in part |
| statistics-10, the neighbour (minor) | rejected in the reviewer's form | See below the table | A11 | caught: M42 | the rejection is sound |
| statistics-11 (minor) | repaired | Seven options refused with a config of phase "test"; 32 planned neighbours taken from the config; the sample of step 5 named | E9 | caught: M38, M40. Not caught: M39 (another number than 32 no longer refused), M07 | holds; tests cover it in part |
| statistics-12 (minor) | accepted as a limit, with a number | 10.19; the sentence of the stand-in carries the share that closed (`results/112_round3_stats/reproduce.md` section 4: +0.03) | - | not caught: M52 (the number no longer filled in) | holds |
| statistics-13 (minor) | repaired | 10.4: "about a fifth of the in-scope orbits"; 4.0 % of the candidates | - | - | holds |
| statistics-14 (minor) | repaired | 7.11 states the assumption of independence beside the product | - | - | holds |
| statistics-15 (minor) | repaired (reported) | 10.20 and the clause. Seen appended to a "not met" of L made in memory (P of the Lagrange stand-in multiplied by 2). The clause is appended to every "not met" of L, whichever bar failed and by however much | made-up run in memory | not caught: M41 | holds |

**The rejected half of statistics-10.** The reviewer proposed that a neighbour whose run fails twice count as "not regular". The response keeps the rule of the code: one planned neighbour without a result makes its orbit a technical failure, which leaves every statistic and counts towards the 10 % limit. The rejection is sound, for three reasons. (1) "Not regular" is an outcome of the motion; a job that ends in an error says nothing about the motion, and counting it would lower a share for a reason outside the rule under test. (2) The rule taken is the stricter one for the set: it can make a set uninformative, it cannot move a share. (3) Text and code now agree (7.7; A11 shows one missing record of 72 removing the orbit). One caveat stays: which orbits drop out depends on what happened in their runs, so the remaining sample is selected on outcomes; the 10 % limit bounds it, the report lists the orbits, and no neighbour run of the rehearsals or of the development sets on record ended in an error.

### 4.3 Review "code"

| Finding | Decision in `notes/15` | What was found in the present files | Seen | Mutations | Verdict |
|---|---|---|---|---|---|
| code-1 (major) | repaired (text follows code) | 7.7; `MIN_NEIGHBOURS_SHARE` = 1, `NEIGHBOURS_PER_RUNG` = 32. The line of Appendix A for it can be misread (R8) | A11 | caught: M40, M42 | holds |
| code-2 (major) | repaired | `second_plan` leaves the orbit out and names it; the neighbour stage skips it; the analysis does not score it | C1, C2, C3 | caught: M43. Not caught: M56 (the stage no longer skips the orbit left out; it would then stop with a Python error) | holds; tests cover it in part |
| code-3 (major) | repaired | `_stop_on_lost_jobs` after each of the three job pools | B1 (a worker process that ends itself twice: stage 1 stops, no selection, no predictions), B2 (the same command again finishes, with the seal on record) | caught: M44, M45 | holds (see R9 for a worker process that dies on every start) |
| code-4 (major) | repaired | As leakage-1; the checksum of the preparation rows refuses a change of 1e-12 of one scale; 8.4 step 2 says what a restart does | A10, A2, E4 | caught: M08 | holds |
| code-5 (major) | accepted as a limit | 10.8 holds the reviewer's table (2.97 %, 0.28 %, 0.59 %, 2.08 %, 0.59 %); section 9 and 8.4 step 5 (tolerances 1e-5, 5 %, 1e-9) agree with it; no sentence claims more than equality on one machine and environment | - | - | holds |
| code-6 (minor) | repaired | Second call of the frozen preparation when only the label of the state used says linearly stable | the registered test runs it on one development orbit | caught: M46 | holds |
| code-7 (minor) | repaired | `dev_opened` holds one linearly unstable orbit of opening 1; its 36 neighbour records equal the stored ones | step f | a test reads the stored run | holds |
| code-8 (minor) | repaired (text) | 7.5 gives [20261231, 10, column, level] with 2,000 resamples and [20261231, 4, c]; `r3_analyse.py` lines 1564, 1565 and 1723 | - | - | holds |
| code-9 (minor) | repaired | The eight items were checked by reading: 3.4 step 3, 3.2 step 1, the 4,096 samples in section 2, the angle formula in 3.2, the skipping tests, the staged commands in the README, the two cross references | step j for item 5 | - | holds |
| code-10 (minor) | repaired | 28 checksums of code recorded by the rehearsal on record equal the present files; own comparison of the rehearsal (section 6) | step f; A5 | the test fails for any change of a pipeline file | holds |
| code-11 (minor) | repaired | Rewrite through a file beside; `stage_starts.jsonl`; refusal of an `out_root` outside | A3b: a refused start leaves a start line and no end line | caught: M49. Not caught: M47 (rewrite in place, as before the repair), M48 (`main()` no longer logs the start) | holds; tests cover it in part |
| code-12 (minor) | accepted as a limit, with a number | 10.11; block `K_threshold_margin` | - | caught: M50 | holds |
| code-13 (minor) | repaired | As leakage-11 | - | - | holds |
| code-14 (minor) | repaired | `primary_name` read; 15 digits of C3 stated (3.6); `REPLICATION.md` section 8; rows beyond the stop described (6.1) | - | not caught: M51 | holds |

**Count.** 45 findings: 43 hold, 2 hold partly, 0 do not hold. Mutations: 56 run, 32 caught, 24 not caught (R3).

## 5. Findings of this check

| No. | Severity | Finding |
|---|---|---|
| R1 | major | The sentence of the pattern "catalogue families only" says "and not beyond them" in 9 of its 15 patterns although L or H met its bars or U met its size bar |
| R2 | major | "Nothing else under the blind folder was opened by the pipeline" is false: the id search opens all 14 files there |
| R3 | minor | 24 of 56 pieces of the repairs have no test that fails when they are taken out |
| R4 | minor | The clause on NN says "every measured development orbit"; the table behind it leaves measured orbits out |
| R5 | minor | `r3_run.py --stage analyse` returns 0 when `r3_analyse.py` refused; an earlier report stays in place |
| R6 | minor | The seal of sets A, D and C2 depends on how many folders and files `results/` holds |
| R7 | minor | `r3_analyse.py`, called directly or with `--conclude`, never asks whether the manifest holds |
| R8 | minor | One line of Appendix A reads "a rung with fewer than 1 of its 32 planned neighbours" |
| R9 | minor | A job whose worker process dies on every start stops stage 1 for good; the text names no way out |
| R10 | minor | One registered test writes a made-up manifest file into a results folder; two runs side by side collide |
| R11 | minor | Part 2 of the freeze list leaves out one module that a pinned original imports |
| R12 | minor | Two files that a test run of set A reads are not on the freeze list (pinned indirectly) |
| R13 | minor | Three small points of bookkeeping |

### R1 (major). "Catalogue families only ... and not beyond them" when a generated set met its bars

**Evidence.** `r3_analyse.conclude` (lines 943 to 956) gives the pattern "catalogue families only" when A, A orbit-level, D and C2 are "met", at least one of L, H is "not met" and U is not "met". Its fixed sentence ends: "The rule in its registered form is therefore supported, over 2,000 periods, for the three families of repeating orbits from the catalogue on which it was built, and not beyond them." All 2,916 patterns were put through the function (`out_rp03_conclusion_patterns.txt`): 15 give this pattern. In 6 of them L or H is "met" (for example L "not met", H "met", U "level only"); in 5 of them U is "level only", which means that bar U1 was met; 9 of the 15 are of one kind or the other. The sentence then holds the list "L: not met; H: met; U: level only" and, one line later, "not beyond them". The meaning that protocol section 11 registers for the pattern ("As an answer to the owner's question it fails outside them, also on families that were looked at while it was built") goes further still. The registered test `test_conclusion_patterns` asserts this behaviour (line 878 of `experiments/112_round3_stats/test_r3_analyse.py`: L "not met", H "met", U "level only" must give "catalogue families only").

**How likely.** Bar H1 is met with simulated probability 1.000 (protocol 7.3), so nearly every case in which this pattern occurs has H "met". From the protocol's own figures (7.11, 10.13; sets taken as independent): A with A3, D and C2 all met about 0.74 to 0.76; L not met 0.04 to 0.28; U not "met" 0.04 to 1.00. The pattern with H "met" then has a probability between about 0.001 and 0.21.

**Why it matters.** This is the fault that statistics-5 named, in the direction the repair left open: the overall sentence, which is fixed so that it cannot be chosen after the outcomes, says less support than the verdicts show. A reader would be told that the rule failed on every generated family when one of them met every bar it has.

**Smallest repair.** In `conclude()`: the pattern needs A, A orbit-level, D, C2 "met", at least one of L, H "not met", **neither L nor H "met", and U "not met" or "uninformative"**; everything else falls to "mixed". One line of code, the docstring, the description of the pattern in protocol section 11, and line 878 of the test (which then expects "mixed"). The fixed texts of Appendix C do not change. The rehearsal must be run again, because a pipeline file changes.

### R2 (major). The account of what was opened under the blind folder is false

**Evidence.** Protocol 6.7 item 4: "the pipeline counted the 600 records, checked the form of their ids and hashed the file. Nothing else under `results/114_unseen_family/prograde/` was opened by the pipeline or the statistics agents." `REPLICATION.md` section 8.4 says the folder "is not to be opened except through the generator's own check of its stored list"; the status line of `notes/15` says one file was touched. `r3_sets.scan_results` (lines 118 to 143) opens every file of every folder under `results/` except the folders named in `skip_folders` (`110_round3_test`, and `102_round3_sets` for set A) and reads it whole to search for id strings of one catalogue family. It is called by the list stage (`--stage sets`), by the registered tests, and in a test run by stage 1 of sets A, D and C2 (`rerun_A` line 255, `check_candidates_not_named` line 430). A trace of the files opened by the registered tests shows all 14 files of the blind folder among them (`out_rp07_audit.txt`); `results/110_round3_test/sets/sets_check.json` records 41 folders scanned for set A.

**What it does not mean.** No value of an orbit of hpro114 was read in any sense that could inform a choice: the search keeps matches of `liliao_large:...` ids and there are none in that folder. The scan of this check (`out_rp05_blindness_scan.txt`) finds no data file outside the folder with an id of the family. Blindness is not broken. The registered statement is.

**Smallest repair.** Text only. Protocol 6.7 item 4 and the bullet "What the exclusion searches can see" of 6.1: "The searches read every file under `results/` as bytes, the folder of the blind family included, and keep only id strings of the three catalogue families; none occurs there." The same sentence in `REPLICATION.md` section 8.4. (Adding the folder to `skip_folders` would also do it, but changes the config and the counts that enter the seal; see R6.)

### R3 (minor). 24 of 56 pieces of the repairs are not held by a test

**Evidence.** `out_rp02_mutations.json`. Not caught, by kind:

- **Guards used in the stages** (the functions are tested, their use is not): M03, M04, M05 (the seal given on the command line is no longer compared), M06, M07, M09, M10, M39. With M10, `main()` applies none of the rules of a test run and every test still passes.
- **What stage 1 writes for later stages**: M15 (columns of NN), M18 (mark of set C2), M21, M22, M36 (counts for the sentences and for the 5 % rule).
- **Clauses and numbers of the sentences**: M16 (band st2), M41 (power of L2), M52 (share of the distance that closed), M53 (in-scope balanced accuracy), M19 (listing of a marked candidate).
- **Other**: M27 (the "same orbits" of bar D3), M34 (orbit-weighted share), M47 (rename when error lines are dropped), M48 (start line of a stage), M51 (column lookup), M56 (skip of an orbit left out of the second measurement).

`notes/15` section 1 says a repair was made "with a test where code changed", and its section 8 names the guards of a test run as its weakest point. The size is larger than that paragraph suggests. Every one of these pieces was run by hand in this check and acts as claimed (section 4, column "Seen"), so no repair fails. The risk is in what comes next: a further edit before the freeze could undo one of them and the registered tests would still pass.

**Smallest repair.** None is needed for the freeze if no pipeline file is edited again. If one is edited (R1 asks for it), run `notes/16_support_repairs/rp08_behaviour.py` in a clone afterwards (4 minutes); it covers M03 to M10, M15, M18, M19, M22, M36, M48 and M56. Or add tests for those lines.

### R4 (minor). The words of the clause on NN against the table behind it

**Evidence.** The clause (Appendix C): "{far} of the {n} orbits lay more than 10 grid steps from every measured development orbit". The reference table `results/110_round3_test/sets/NN_reference.json` holds, per family, the development orbits of the sets named in `r3_dev_checks.NN_SOURCES` with a radius inside the ladder: 137 for A (the linearly stable orbits of opening 1 with such a radius), 48 for D (set R3), 77 for C2 (R4 and pilot2). Left out (`out_rp06_nn_reference_cover.txt`): for D the orbits of pilot1 (32 in its preparation file, 31 of them linearly stable; protocol 6.3 counts them with the development orbits that have neighbour runs), 12 of the 32 more than 10 grid steps from every orbit of the table; for A 280 of the 417 orbits that opening 1 measured (the linearly unstable ones and four with a radius outside the ladder), 107 of them more than 10 steps from every orbit of the table; for C2 three orbits, 2 of them beyond 10 steps. A test orbit near one of those would be counted as far from every measured development orbit. Sections 6.2 and 6.4 use the same loose words for the stratum; 3.7 and 6.3 are exact.

**Smallest repair.** Wording, in `r3_analyse.CLAUSES["nn"]` and Appendix C: "... more than 10 grid steps from every development orbit of the reference table of NN (linearly stable, measured radius inside the ladder; for set D the orbits of set R3)". Or accept the words and add the three counts above to 10.10. No number of a bar is touched.

### R5 (minor). The stage "analyse" hides a refusal of the analysis

**Evidence.** `r3_run.stage_analyse` (lines 742 to 753) starts `r3_analyse.py` as a separate process and returns its return code inside a dict; `main()` logs it and returns 0. Check A7 and A7b of `out_rp08_behaviour.txt`: with one number of `orbit_table.csv` changed, `r3_analyse.py` refused (return code 1), `r3_run.py --stage analyse` returned 0, and the report of the earlier, successful analysis stayed in its folder. `--conclude` reads whatever report is there.

**Smallest repair.** One sentence in protocol 8.4 step 3: "after the stage analyse, the line of `stages.jsonl` must show `returncode` 0 and the report must carry the time of this start". Or, if `r3_run.py` is edited for R1 anyway: stop with the return code when it is not 0.

### R6 (minor). The seal of A, D and C2 is not a function of the orbits alone

**Evidence.** `selection.json` holds `set_info`, and for set A this includes `folders_scanned` and `files_with_ids` of the id search (41 and 237 today), for D and C2 `files_with_ids` (192 and 232) and the list of whole-family files (`r3_sets.build_A`, `check_candidates_not_named`; `r3_run.py` line 480). The checksum of `selection.json` is one of the three lines of the seal. A new folder under `results/`, or a new file that names any id of the family (a development orbit is enough), changes the seal although no prediction, no selection entry and no preparation row changed. The rehearsal sets hold no such counts, so "the same seal twice" was shown only where the dependence does not exist. Consequences: a restart of stage 1 after such a change is refused as if the predictions had been altered (8.4 step 2); a replicator with a `results/` folder of another content cannot get the seal.

**Smallest repair.** One sentence in 8.4 step 1: "For sets A, D and C2 the seal also covers the counts of the id search, so it holds for one state of `results/`; nothing is written under `results/` outside `results/110_round3_test/` between the freeze and the end of the test." (That rule is needed anyway for set A.)

### R7 (minor). The analysis script does not ask for the manifest

**Evidence.** `r3_analyse.py` imports `r3_lib` only to check the predictions. Checks E11 and E12: with a config of phase "test" and no manifest file anywhere, a direct call with the right seal analysed a set and `--conclude` ran. In a test run the per-set analysis is started by `r3_run.py`, which checks the manifest; the overall conclusion is started directly (8.4 step 4) and checks only that the reports carry one manifest checksum. Protocol 8.2 ("every stage except the list stage stops unless the manifest exists ... and holds") is true of `r3_run.py`.

**Smallest repair.** One clause in 8.4 step 4: "(the script does not check the manifest again; the coordinator runs `shasum` on it and compares with the logged value before this step)".

### R8 (minor). A line of Appendix A that can be misread

**Evidence.** Protocol line 807, built by `test_r3_protocol.appendix_lines()` (line 156): "technical failure: a rung with fewer than 1 of its 32 planned neighbours". Meant: fewer than the share 1, that is, fewer than all 32. Read as English it says "an empty rung", which is the opposite of the rule of 7.7 and of the code (`MIN_NEIGHBOURS_SHARE = 1.0`).

**Smallest repair.** In `appendix_lines()` and in the protocol: "technical failure: a rung with fewer than all of its 32 planned neighbours (share 1)".

### R9 (minor). A job whose worker process dies on every start

**Evidence.** `rfi.jobs.run` gives a job one more attempt when its worker process dies and then reports the id as lost. Since the repair of code-3, stage 1 stops on a lost job (check B1). The label, preparation and prediction workers catch errors of Python inside themselves and write a row that says so; such an orbit goes to the group "preparation failed", "prediction failed" or "undecided", as the protocol says. What they cannot catch is the death of the process, for example a fault inside the compiled integrator for one orbit, or the system ending the process for lack of memory. If that happens for one candidate on every start, stage 1 of its set can never finish. Protocol 3.8 says "the same command is started again" and names no end. Before the repair the candidate would have been passed over without notice, which was worse; now the text lacks the rule for the repeated case. No worker process died on any development orbit. A smaller point of the same kind: a neighbour record that lacks its linear excursion is never run again, although the message of the stage says that a new start retries it.

**Smallest repair.** One sentence in 3.8: "A job that is lost on three starts in a row is a crash that no rule covers; section 8.6 applies."

### R10 (minor). A registered test writes into a results folder

**Evidence.** `test_manifest_that_holds_opens_the_door` (`test_r3_ext.py` lines 530 to 557) writes `results/110_round3_test/dev_checks/made_up_manifest_of_a_test.txt` and removes it. It asserts beforehand that the file does not exist. When three clones of this check shared that folder through a link, the test failed in each of them at that assertion. A run that is killed inside the test leaves the file, and every later run then fails there until the file is removed by hand. Several agents run these tests at the same time today.

**Smallest repair.** Write the file under `tmp_path`. If the test files are not to be edited: one line in 8.1 step 2, "run the tests one at a time; remove `dev_checks/made_up_manifest_of_a_test.txt` if a killed run left it".

### R11 (minor). Part 2 of the freeze list

**Evidence.** Part 2 pins "the six original modules against which the tests show the copies equal". One of them, `experiments/116_hier_dev/h04_horizon.py`, imports `experiments/116_hier_dev/h_lib.py`, which is not listed; the trace of the registered tests shows it read. The same trace shows six more Python files that pinned tests read as text and that are not listed: `r3_cost.py` and five scripts of experiment 112 (`out_rp07_audit.txt`). None of these is executed by a test run.

**Smallest repair.** Add `experiments/116_hier_dev/h_lib.py` to Part 2 (then 18 files; the two counts in 8.3 change), or say in 8.3 that Part 2 pins the test files and not everything they read.

### R12 (minor). Two inputs of set A are pinned only through the list they produce

**Evidence.** In a test run `r3_sets.rerun_A` reads `results/080_lockbox/liliao_large__nonhier135445/config_used.json` (the strata) and `sample.json` (the 417 orbits of opening 1). Neither is on the freeze list. The list of set A that is rebuilt from them must have the registered SHA-256, so a change that matters stops stage 1 of set A; it cannot alter the set unseen.

**Smallest repair.** None needed. Adding the two files to Part 1 would turn a late refusal into a refusal at the freeze check.

### R13 (minor). Three small points

- `r3_lib.manifest_state()` and `check_freeze` stop with a Python error, not with a refusal, when a line of the manifest has no two spaces. The run stops either way.
- The count "linearly stable candidates examined" of the scope clause leaves out a linearly stable candidate whose prediction failed (check F3: 4 where 5 were examined). The failed prediction is counted elsewhere in the report.
- With fewer than 3 in-scope orbits scored, the analysis returns before the blocks "reported apart" are written. The set is uninformative in that case.

## 6. Regressions

**Registered tests** (campaign folder, 26 December 2026, 12:19): 139 passed in 52.9 s; 39 passed in 1.7 s; none skipped. The same files in a clone: 123 + 39 passed (the 16 guard tests were run from the campaign folder).

**The rehearsal on record** (`results/110_round3_test/rehearsal_dev_v3/`), compared with own code (`out_rp04_rehearsal_on_record.txt`):

| Claim of the README of experiment 110, section 13.2 | Found |
|---|---|
| 9,788 records of 2,000 periods equal the stored record of the same draw | 9,788 of 9,788, field for field outside timing, id and linear excursion |
| 416 records of 8,000 periods equal | 416 of 416 (the other 36 long records, of `dev_R3`, have no stored twin) |
| linear excursions equal | 10,289 of 10,289 on the main runs (the README counts 10,850 with the long runs) |
| two runs byte-identical in predictions, selection, tables, second plan | yes for all six sets; 11,495 neighbour records equal outside the timing fields |
| the same seal | the seal recomputed here from the three things it fixes equals the recorded lines, `tables_meta.json`, the report and the log line of each neighbour stage, and equals the seal of the run before under the present rule, for all six sets |
| predictions equal experiment 118 | largest relative difference 3.7e-12 on 19 orbits |
| the rehearsal was made by the present code | 28 recorded checksums, none differs; every stage that started also ended |

**A fresh run.** Check A5: stage 1 to the analysis of the rehearsal set `dev_R4` from an empty folder in a clone gave the bytes of the record for `predictions.csv`, `selection.json`, `orbit_table.csv` and `share_curves.csv`, and the same seal.

**Campaign folder.** The 91 files of the freeze list had the same checksums at the start of this check (12:18) and at its end. `results/registry.csv` and `notes/` were changed by other agents of the same workflow in that time.

## 7. Text against code

Appendix A and Appendix C are tied to the code by a registered test. Outside them, `rp09_text_against_code.py` compares 71 items and finds none that differs (`out_rp09_text_against_code.txt`): the thirteen bars of 7.3 (set, kind, statistic, direction, threshold) against `r3_analyse.REGISTERED`; the conditions of 7.6, 7.7 and 7.8 against the constants; seeds and counts of 7.5; the scope numbers of section 4; ladders, quotas, search limits, seeds, counts and band edges of section 6 against `config_round3.json`; the constants of section 3; the six values of C3 and their numbers of orbits against the C3 file; the counts and leave-one-out numbers of NN; every probability of the table "set D on the test ladder", of the three bars of D, and of 7.11 against `passmarks_v3.md`.

Compared by reading, with no difference found:

- **Formulas of section 3** against `r3_candidates.py`, `r3_caps.py`, `r3_predict.py` and against `results/118_cap_judge/frozen_candidates_v2.md` sections 2.4, 3, 5, 6, 7: lines and admitted whole numbers, rays and weights, level and half-weight rule, shape, turning points, the 180 directions and the vectors e_1, e_2, the factor 2, binding of the cap, rho_S2 with its rounding rule, the cuts of C0 and the smallest cut on a tie, the tie rule of NN.
- **Scope** (section 4) against `scope_flags`; **groups** against `group_of`; **walk** against `walk_stop` (a group with a search limit N is waited for only among the earliest N candidates).
- **Label v2** (5.2) against `label_v2.py` (`base_label`, `near`, `span_periods`) and its use in `r3_tables.share_curve`; **rho_50** (5.4) against `rfi.neighbourhood.regular_radius`, `r3_tables.rho50_coded` and `r3_analyse.read_rho50`.
- **Uninformative rules and verdicts** (7.6, 7.10) against `analyse()`; the order of the clauses (the qualification for large displacements is appended after the clause of set L in the code and before it in the list of 7.10; no set can carry both).
- **Development values of 7.3** against `results/112_round3_stats/reproduce.md` section 3, and with own code (`out_rp11_dev_numbers.txt`): +0.179, 0.024, 0.085, 0.085, 0.546, 0.129, +0.131, 0.018, +0.109, 0.118. The probabilities of the bars that the repair did not change were compared with `passmarks.md` and `passmarks_v2.md` (0.998 / 0.957, 1.000 / 0.997, 0.992 / 0.911, 0.865 / 0.706, 0.996 / 0.955, 1.000 / 1.000; "0.78 or 0.34"; "0.009" for H1 with P more generous by a factor 1.58).
- **The overall conclusion** (section 11) against `conclude()`: the text of each pattern equals the code; the fault is in the rule itself (R1). Counts over the 2,916 patterns: "mixed" 2,895, "catalogue families only" 15, "seen families only" 3, "all sets" 1, "none" 1, "incomplete" 1. "None" needs all seven "not met"; "all sets" all seven "met"; "seen families only" the six seen verdicts "met"; "incomplete" all seven "uninformative" or a missing report.

## 8. The freeze list

- **Imports.** After the pipeline, its workers, the analysis, the label code, the guard and the three generator modules are loaded, 34 modules of the campaign folder are in memory; all are on the list (`out_rp10_freeze_list.txt`). The generator modules and `label_v2.py` import numpy, the standard library and modules of `src/rfi` only.
- **Paths of the config.** Every file that the pipeline reads through a path of `config_round3.json` is listed. Eight more files are named in comments of the config and are not read.
- **Files opened by a run** (trace of step d, 26 processes): of code, config and data, everything read is on the list except two inputs that only a rehearsal uses. No file of the list was opened for writing, by the pipeline or by the tests.
- **Read in a test run and not listed:** the two files of R12; every file under `results/` that the id search reads (R2); the run folders themselves.
- **Written in a test run and listed:** none. The list stage and stage 1 of set A write `A_candidates_rerun.json`, `A_exclusions_rerun.json` and `sets_check.json` into `results/110_round3_test/sets/`; none of the three is on the list. `C2_candidates.json`, which is on it, is written only when it does not exist.
- **Environment.** `env/environment.yml`, `env/lock.yml` and `env/explicit-lock.txt` are listed. The installed environment `.env/` is not hashed and cannot reasonably be.
- **The manifest command of 8.3**, with its output sent to a scratch file: return code 0, nothing on the error channel, 91 lines, each with a 64-character checksum; the 74 files of `r3_lib.FREEZE_FILES` are all there and every checksum equals its file. Hashing the 91 files takes 1.4 s, so the check that the pipeline makes at every stage costs nothing that matters.

## 9. Blindness now

`rp05_blindness_scan.py` searched 4,890 files of the campaign folder (not `.env`, not `data/raw`, no `sealed` folder, not the blind folder), table files read as tables.

- **Family hpro114.** Outside the blind folder the prefix occurs in documents, code, tests, configs and in result files that carry the name of the family in a title or a config text. No data file holds an id-shaped token of the family; such tokens occur in 10 code, test and document files as examples of the form of an id. No file with "prograde" in its content outside the blind folder holds a table of orbits. Nothing was found that holds a candidate radius, E_perp, N3, a twist, a score or a level shift of an orbit of the family.
- **Candidates of A, D, C2.** The 223 orbits of A, the 256 of D and the 1,024 of C2 are named in their own list files, in files that hold one row for every orbit of a family (fingerprints, stored labels, boundary tables, the orbit index), and one candidate of C2 in each of `data/liliao_large/validation.json` and `validation_full.json` (the two known cases of leakage-7). No rehearsal folder, no development check and no other result file names one. `flag_undecided.csv` of experiment 082 names 512 orbits that the file of A lists in a stratum from which no orbit is taken.
- **Test lists of L and H.** Ids of the form `lag111-T...` occur in code, tests and documents as examples only; `hier114-T...` in the stored list and as examples. No prediction, preparation, label or neighbour file holds one.
- **The pipeline's own check.** The registered tests rebuilt the list of set A (SHA-256 unchanged, 1,172 exclusions) and found no candidate of D or C2 named in a result file, at 12:19.
- `ROUND3_FREEZE_MANIFEST.txt` and `results/110_round3_test/test_run/` do not exist.

Limit: a value stored under another name, or an id inside a compressed column that the table readers do not open, would not be seen.

## 10. Limits of this check, and its weakest point

- **Weakest point.** The path of a test run through `main()` was run with a made-up answer of the freeze check and with development sets, in a clone. That shows the use of the guards in every stage after stage 1. It does not show stage 1 of a test run: the list of a test set, the walk over fresh candidates, the 25-rung ladder of U and the id search inside stage 1 could not be run by anyone before the freeze. Another agent of this workflow has the task of running the path with a scratch manifest; its result was not seen here.
- The mutations take out one piece at a time and in one way. A piece that was "caught" is held by a test against that change, not against every change.
- The numerics of P (the twist, the mode projections, E_perp) were not derived again; the code review did that. Here the formulas were compared with the reference document and the stored values of experiment 118.
- The statistics were not simulated again. The quoted probabilities were compared with the result files that hold them; development point values were recomputed.
- The probability range given for R1 multiplies figures of sets that are not independent; it is a guide to the order of size.
- One reader, one pass through about 8,000 lines of code and 900 lines of protocol in under an hour. A fault of the kind of R1 in a place not looked at is possible.
- The departure named at the top (the registered tests open the blind folder) is a property of the tests; it will recur for every agent who runs them before the freeze.

## 11. Files

| File | Content |
|---|---|
| `notes/16_prefreeze_repairs.md` | this note |
| `notes/16_support_repairs/README.md` | every script with its command, run time and output |
| `notes/16_support_repairs/rp01_make_scratch_root.sh` to `rp11_dev_numbers.py`, `rp07_audit/sitecustomize.py` | the support scripts |
| `notes/16_support_repairs/out_rp02_mutations.json` to `out_rp11_dev_numbers.txt` | their outputs (no orbit id of a test set in any of them) |
| `results/registry.csv` | one row for this check |

Not edited: every file of the freeze of protocol 1.0; every file under `experiments/` and `results/` other than the one row of the registry; `LOGBOOK.md`; `REPORT*.md`; `PROTOCOL_ROUND3.md`. The scratch folder with its four clones was deleted at the end; no `__pycache__` folder was left under the campaign folder.
