# Round 3 before the freeze: adversarial review of blinding and leakage

**DEVELOPMENT PHASE. Nothing is frozen and nothing in this note is a test result.** Written 26 December 2026 by an AI review agent (label "redteam-leakage") for the coordinator of the campaign `investigations/rf-influence-v1`. Paths are relative to the campaign folder. The agent repaired nothing: this note lists faults and the smallest repair for each. Not reviewed by a person.

## 1. Purpose and result in short

**Purpose.** To try to show that information about the outcomes of test orbits could reach, or has reached, the rule, the ladders, the scope condition, the bars or the choice of orbits of the round-3 test, before the coordinator freezes `PROTOCOL_ROUND3.md` and the pipeline of `experiments/110_round3_test/`.

**Result.** The review found no blocker, 4 major findings and 12 minor ones (section 5).

- No sign was found that an outcome of a test orbit exists anywhere, or that anything was computed on a test orbit of sets A, D or C2 in round 3. The agent's own search of 4,540 files (4,636 on a second run at the end of the review, with the same result), with table readers for binary files, names no candidate outside files that hold one row for every orbit of a family, with two exceptions in `data/` (finding 7).
- The blindness of set U holds as far as key names and file names can show: no file holds a candidate radius, a twist matrix, E_perp, N3 or a level shift at a predicted radius for an orbit of the family `hpro114` (section 6, check 3).
- The four major findings are about what the freeze and the registered sentences do not cover. (1) Nothing after the neighbour runs checks that the predictions are the ones whose checksum was logged. (2) The raw catalogue files that hold the records of sets A, D and C2 are not pinned, and the protocol says they are. (3) In sets D and C2 the test orbits are not kept away from measured development orbits, and in development the measured radius of the nearest measured orbit predicts a radius about as precisely as P does. (4) The sentences registered for set A do not say that the margin bands next to the change of linear stability are absent from the set.

State of the files reviewed (opening 16 characters of each SHA-256, taken at the end of the review): `PROTOCOL_ROUND3.md` 476eceff433c5a65; `experiments/110_round3_test/config_round3.json` 11c92708350dd0c9; `r3_run.py` fd313ed19d56ea92; `r3_sets.py` 1620635b9ddbea6c; `r3_predict.py` 379d9f92bd48e4ac; `r3_analyse.py` a84e987ee5523269; `r3_lib.py` 127395684d867b25. `ROUND3_FREEZE_MANIFEST.txt` and `results/110_round3_test/test_run/` did not exist.

## 2. Terms

- **Repeating orbit, record, family.** A planar three-body motion that returns to its starting state after one period; one such orbit as stored; a set of such orbits that depends smoothly on parameters.
- **Neighbour.** A motion started slightly displaced from the orbit. **rho**: the scale-free size of the displacement; 1 is roughly the size of the orbit.
- **Regular.** A neighbour that passes the outcome label "v2" of `experiments/100_label_repair/label_v2.py` over the measurement horizon (2,000 periods). Every statement here is "regular over N periods", never for all time.
- **rho_50.** The measured radius: the lowest distance at which the share of regular neighbours falls through one half.
- **Linearly stable / linearly unstable.** Verdict of the frozen program `src/rfi/labels.py` ("labeller A") on whether small in-plane displacements grow exponentially to lowest order.
- **Stability angles.** The two rhythms, in turns per period, at which a slightly displaced neighbour circles a linearly stable orbit.
- **P.** The predicted radius of the primary candidate, P = min(rho_geo, 1.41 / E_perp), computed from the orbit alone (`PROTOCOL_ROUND3.md` section 3).
- **x.** log10(measured rho_50 / P). **Half width**: half of the 16 % to 84 % range of x over a set.
- **In scope.** The five conditions of `PROTOCOL_ROUND3.md` section 4, computed from the orbit alone. Deciding statistics use in-scope orbits.
- **Development orbit.** An orbit measured before the freeze. **Test orbit, candidate.** An orbit on one of the six lists of the test (sets A, D, C2, L, H, U), on which nothing is to be computed before the freeze.
- **Opened family.** `liliao_large/nonhier135445`, whose stability data opening 1 unsealed on 25 December 2026. Its 135,445 orbits lie on a grid of step 0.001 in the masses of bodies 1 and 2. **Grid step**: one step of the mass grid of a catalogue family. **Grid distance**: the larger of the two mass differences, in grid steps.
- **The 417.** The orbits of the opened family that opening 1 measured; 141 of them are linearly stable.
- **Freeze, manifest.** The act of writing `ROUND3_FREEZE_MANIFEST.txt`, a list of files with their SHA-256 (a checksum: a fingerprint of a file's content).
- **Stage 1 / stage 2.** Stage 1 of `r3_run.py` labels and prepares the candidates and writes the predictions and their checksum; stage 2 runs the neighbours.
- **Bar.** A threshold, fixed in advance, that a statistic of a set must meet (`PROTOCOL_ROUND3.md` section 7.3).
- **Severity.** Blocker: the test would be invalid or could not run. Major: a claim would be overstated or a bar unsound. Minor: everything else.

## 3. What was read and what was not

Read: `REPORT.md`; `LOGBOOK.md` entries 12 to 17; `PROTOCOL_ROUND3.md` (whole); the code of `experiments/110_round3_test/` (`r3_lib.py`, `r3_sets.py`, `r3_run.py`, `r3_workers.py` whole; `r3_predict.py`, `r3_tables.py`, `r3_analyse.py`, the three test files and `config_round3.json` in the parts that concern lists, scope, labels and checksums); `src/rfi_r3/catalog_round3.py`, `src/rfi/catalog.py` and `tests/test_catalog_round3.py`; `data/SEALED_FILES.md`, `data/liliao_large/loader.py` (as text) and `data/derived/orbit_index_schema.md`; the READMEs of experiments 102, 110, 114 and 117 in the parts on what was read; parts of `notes/13_round3_statistics.md` and of `results/112_round3_stats/passmarks.md`; `results/registry.csv`.

Of test orbits: the ids of the candidates of A, D and C2 (the masses are part of the id) and, from `data/derived/orbit_index.parquet`, their identity columns (see the last bullet). Of the test lists of L and H: the three family parameters, through `test_params()` of the two generators. Of the family `hpro114`: file names, counts of lines that name the prefix, and key names inside the files of `results/114_unseen_family/prograde/` (obtained with `grep -o` and `uniq -c`; no value was shown). The generator `unseen_family_pro.py` was not imported.

Of development orbits: `results/104_dev_master/dev_orbits.parquet`, `results/118_cap_judge/orbit_radii.csv`, `results/102_round3_sets/A_exclusions.json`, `results/110_round3_test/sets/C2_exclusions.json`, `results/111_lagrange_rehearsal/pilot_prep.jsonl`, the two exclusion lists of experiments 113 and 116.

Not done: `RFI_UNSEAL_LOCKBOX` was never set. No file under `data/*/sealed/` was opened. No loader was run as a program. No sealed subset was loaded. No orbit was integrated, labelled, prepared or predicted by this agent, and no neighbour was run. No id of a candidate was printed; the scripts print counts and file names. No file other than this note, its support folder and one row of `results/registry.csv` was written. No git command was run. One process at a time.

**Three acts that the coordinator should weigh.**
- The identity check (script `lk04`) read, for the candidates of A, D and C2, the columns `orbit_id`, `orbit_n_records`, `twin_group`, `identity_basis`, `fp_quality`, `prim_mult` and `family_id` of the orbit index, and printed their counts. These columns were computed for every catalogue record on 24 December 2026. The task allowed "id, masses and starting state"; `prim_mult` (the number of circuits of a record) goes beyond that. The printed fact is that it equals 3 for all 256 candidates of D and 1 for all candidates of A and C2.
- The scan of whole-family files (section 6, check 1) showed the key names of one line of each of six such files; the line may belong to a test orbit. No value was shown.
- The raw catalogue files of `data/raw/liliao_large/`, which also hold sealed subsets, were hashed (not read) against `data/liliao_large/MANIFEST.json`. `data/SEALED_FILES.md` permits hashing.

## 4. How to run the checks

From the campaign folder, with `export PYTHONDONTWRITEBYTECODE=1; unset RFI_UNSEAL_LOCKBOX`:

| Command | What it shows | Run time here |
|---|---|---|
| `.env/bin/python -B notes/14_support_leakage/lk01_scan_candidate_ids.py` | every file that names a candidate of A, D or C2, with counts; parquet, npz and gz files are read as tables | 6 s |
| `.env/bin/python -B notes/14_support_leakage/lk02_scan_generated_ids.py` | which folders name which class of id of the generated families | 20 s |
| `.env/bin/python -B notes/14_support_leakage/lk03_A_mass_grid.py` | set A on the mass grid against the 417; how alike development neighbours are | 2 s |
| `.env/bin/python -B notes/14_support_leakage/lk04_identity_of_candidates.py` | identity of every candidate against every record used before | 2 s (25 s when the files are not yet in the file cache) |
| `.env/bin/python -B notes/14_support_leakage/lk05_D_C2_mass_grid.py` | sets D and C2 on the mass grid; the nearest-measured-orbit comparison | 3 s |
| `.env/bin/python -B notes/14_support_leakage/lk06_generated_lists.py` | test lists of L and H against exclusion lists and pilot, by parameters | 2 s |
| `.env/bin/python -B notes/14_support_leakage/lk07_scanner_and_raw_files.py` | what the pipeline's text search misses; raw files against their checksums | 1 s (20 s when the files are not yet in the file cache) |
| `.env/bin/python -B -m pytest tests/test_catalog_round3.py -q -p no:cacheprovider` | the guard tests (16 passed in 3.2 s) | 4 s |

The other tests of the pipeline were not run by this agent.

## 5. Findings

| No. | Severity | Finding |
|---|---|---|
| 1 | major | After the neighbour runs nothing checks the predictions against their recorded checksum, and stage 1 can overwrite predictions and checksum without a word |
| 2 | major | The raw catalogue files with the records of A, D and C2 are not pinned by the freeze; the protocol says the loader checks them |
| 3 | major | Sets D and C2: test orbits are not kept away from measured development orbits, and the nearest measured radius predicts about as precisely as P |
| 4 | major | The sentences of set A leave out that the margin bands next to the change of linear stability are absent |
| 5 | minor | The scope of every catalogue test orbit can be worked out from files that existed before the scope rule; the protocol says so for the generated sets only |
| 6 | minor | For set A the verdict falls back to the stored label when the computed label fails |
| 7 | minor | The exclusion search of the pipeline cannot see ids inside parquet and npz files and looks under `results/` only; two candidates of C2 are named under `data/` |
| 8 | minor | Two candidate files and the config carry sentences that contradict the protocol |
| 9 | minor | At least 14 test cases on the manifest are written to fail once the manifest exists; the protocol says the tests run unchanged at any later time |
| 10 | minor | "No selection step reads a stored label" does not hold for the list of set A; section 6.3 does not mention the stored labels of `roadmap_case1` |
| 11 | minor | What section 6.7 lists as seen of the blind family leaves out three stored items |
| 12 | minor | The exclusion lists of L and H remove exact duplicates only; 82 of 480 candidates of L lie close to a measured development orbit |
| 13 | minor | `load_generated` of the guard module runs any module and function it is given |
| 14 | minor | The fixed sentences give the number of in-scope orbits and not how many linearly stable candidates were out of scope |
| 15 | minor | The pipeline does not enforce "predictions of all six sets before any neighbour run", and `--stage all` skips the logging step |
| 16 | minor | The manifest itself has no anchor that the pipeline or the analysis checks |

### Finding 1 (major). The chain from the hashed predictions to the analysis has no check after stage 2

**Evidence.**
- `experiments/110_round3_test/r3_run.py` line 496 defines `check_predictions_fixed`; its only call is line 603, at the start of the neighbour stage. `stage_tables` (line 649) calls `r3_tables.write_tables`, which reads `predictions.csv` and `selection.json` (lines 164 to 165 of `r3_tables.py`) without comparing them with `predictions.sha256`.
- `r3_analyse.py` (function `main`, from line 1830) reads `orbit_table.csv` and `share_curves.csv`, takes `in_scope` and every radius from the table, and records only the checksums of those two tables. `grep -n "predictions.sha256\|check_predictions_fixed" r3_tables.py r3_analyse.py` gives no line. The script also accepts any tables through `--orbits --shares --out`, and `--conclude` does not check the manifest.
- `r3_run.py` lines 452 to 462: when `neighbours.jsonl` does not exist or is empty, a second start of stage 1 writes `predictions.csv`, `selection.json` and `predictions.sha256` again, with a new time, whatever stood there. Section 8.4 of the protocol computes the predictions of all six sets and then runs the neighbours of the sets one after another; for set U hours pass between the two. In that time a second start of stage 1 for U would replace the logged predictions without a refusal. The intermediate files `labels.jsonl`, `prep.jsonl` and `predict.jsonl`, from which a second start resumes and from which stage 2 takes the orbit it integrates, are not hashed.

**Why it matters.** The central promise of the design is that scope flags and radii are fixed before any outcome exists. As the code stands, only the entry in `LOGBOOK.md` holds that promise, and no step of section 8.4 compares the files that are analysed with that entry. A scope flag changed in `predictions.csv` or `orbit_table.csv` after the runs would pass every automatic check.

**Smallest repair.** (a) In stage 1, when `predictions.sha256` exists and the files computed now differ from it, refuse, as the code already does once neighbour runs exist. (b) Call `check_predictions_fixed` in `stage_tables`, write the checksum of `predictions.csv` into `tables_meta.json`, and let `r3_analyse.py --config` verify `predictions.sha256`, compare the columns `in_scope`, `group` and `P` of the orbit table with `predictions.csv`, and print the checksum into the report. (c) Add to section 8.4, step 5: the independent agent compares the six checksums in the reports with those logged in step 1.

### Finding 2 (major). The records of sets A, D and C2 are not pinned

**Evidence.** `PROTOCOL_ROUND3.md` line 539 (section 8.3) and `experiments/110_round3_test/FREEZE_FILES.txt` say that the raw catalogue files are not hashed because "the frozen loader checks them against `data/liliao_large/MANIFEST.json`, which is hashed". `data/liliao_large/loader.py` lines 322 to 341 check the number of parsed rows and nothing else; the file never computes a checksum (script `lk07`: "the loader mentions hashlib or computes a checksum: False"). No file of `experiments/110_round3_test/` or `experiments/080_lockbox/` compares a raw file with `MANIFEST.json`. The starting states and masses of every test orbit of A, D and C2 come from five raw files. Today the 23 raw files equal their checksums (script `lk07`).

**Smallest repair.** Either add the five raw files (`non-hierarchical-3b-supplementary_data.txt`, `roadmap/Data/case1_periodic_orbit.dat`, `case2_periodic_orbit.dat`, `case1_classification.dat`, `case2_classification.dat` under `data/raw/liliao_large/`) to `FREEZE_FILES.txt` and to `r3_lib.ROUND3_FILES`, or add a step to sections 8.1 and 8.4 in which the raw files are hashed against `MANIFEST.json` before the freeze and after the last neighbour run, with both results in `LOGBOOK.md`. In both cases correct the sentence of section 8.3.

### Finding 3 (major). Sets D and C2: no guard distance, and the nearest measured orbit predicts about as well as P

**Evidence** (script `lk05`; development outcomes from `results/118_cap_judge/orbit_radii.csv`; ids of candidates only).
- The draw of set A keeps a candidate at least 3 grid steps from each of the 417. The draws of D and C2 have no such rule (`r3_sets.draw_C2`; `results/102_round3_sets/D_candidates.json`, key `order_rule`).
- Set D (`roadmap_case1`, grid step 0.01): of the earliest 177 candidates, the length of the expected walk, 14 lie within 2 grid steps of a development orbit with neighbour runs (sets R3 and pilot1, 79 orbits), 48 within 5 and 116 within 10; the median is 8.
- Set C2 (`roadmap_case2`, grid step 0.1): of the earliest 235 candidates, 11 lie within 2 grid steps of a development orbit with neighbour runs (R4 and pilot2, 80 orbits), 40 within 5 and 105 within 10; the median is 11.
- Development orbits at such distances resemble each other. `roadmap_case1`, 48 orbits: correlation of x between pairs at 6 to 10 steps +0.40 (14 pairs), at 11 to 20 steps +0.71 (36 pairs), beyond 50 steps -0.11. `roadmap_case2`, 77 orbits: +0.60 at 6 to 10 steps (32 pairs) and +0.91 for log10 rho_50; +0.20 at 11 to 20 steps.
- Leave one out, with the measured rho_50 of the nearest other development orbit as the prediction: on `roadmap_case1` its half width is 0.081 against 0.122 for P (48 orbits; median distance to the nearest other orbit 10 steps); on `roadmap_case2` 0.173 against 0.139 (77 orbits; 8 steps), where one radius for every orbit gives 0.432. On the opened family the same comparison favours P clearly: 0.537 against 0.187 (137 orbits).

**Why it matters.** Bar D2 (half width of x at most 0.14) and bar C2-2 are described in section 7.3 as asking "for something that a rule with no knowledge of the single orbit cannot deliver". In development, a rule that knows only the masses and the measurements already made delivers the precision of D2 better than P does, and comes close to P on `roadmap_case2`. The bars D1, D2 and C2-1 were also placed on the development orbits that are the neighbours of the test orbits. A pass on D or C2 is then weaker evidence for the rule than the words "fresh orbits" and "transfer of the numbers" suggest. Section 10.10 gives the correlation with the nearest neighbour (+0.54 and +0.50); it does not say that test orbits are not kept away from development orbits, and it gives no comparison with the nearest measured radius.

**Smallest repair.** Text only: add the counts and the leave-one-out numbers above to sections 6.3, 6.4 and 10.10, and to the "met" sentences of D and C2 the clause "in development the measured radius of the nearest measured orbit predicted a radius as precisely". Better, and still before the freeze: write into `predictions.csv`, from ids alone, the grid distance of each test orbit to the nearest development orbit with neighbour runs and the measured rho_50 of that orbit; report, with no bar, the statistics of that comparator beside P and the statistics of P on the test orbits more than 10 grid steps from every development orbit.

### Finding 4 (major). What set A leaves out is not in its sentences

**Evidence.**
- `results/102_round3_sets/A_candidates.json`: the bands st1 (linearly stable, margin at most 1e-4; 13 orbits in the family), un1 and un2 (linearly unstable, margin above -1e-3; 7 and 45 orbits) are used up and hold no test orbit. Band st2 has 15 orbits left, all taken.
- `PROTOCOL_ROUND3.md` section 10.7: on the development stand-in that contains those bands the balanced accuracy of bar A3 is 0.879, under the bar of 0.88; the value 0.952 in the table of section 7.3 is for the design without them.
- Section 7.10: the sentences for A read "on {n} fresh in-scope orbits of the opened family" and "at distance 0.001 the rule separated the orbits ..."; neither names the missing bands. The pattern sentences of section 11 speak of "fresh orbits".
- Script `lk03`: every one of the 143 linearly stable orbits of set A lies within 17 grid steps of a measured linearly stable orbit (65 within 5 steps, 128 within 10), in a family that spans 300 by 500 steps. Of the 15 orbits of st2, 10 lie one grid step from one of the 417 and 11 within two. Between development orbits one step apart the correlation of x is +0.49 (22 pairs) and of log10 rho_50 +0.60; at two steps +0.20 and +0.32 (40 pairs); at 3 to 5 steps +0.11 and +0.29 (175 pairs).

**Why it matters.** The yes/no reading of the rule is hardest next to the change of linear stability, and that is the part of the family the test cannot sample. A reader of the registered sentence would take the 80 linearly unstable and about 138 in-scope orbits as a sample of the family. The word "unseen" does not fit set A in any sense but "not measured": the protocol rightly calls it in-family, and the test orbits are interpolation points among the 141 measured ones. For x the guard of 3 steps is adequate on the development numbers above; for the radius itself it is not, and band st2 has no guard.

**Smallest repair.** Add to both sentences of A, and to the pattern sentences that name A: "The sample holds no orbit of the margin bands next to the change of linear stability (linearly stable with margin at most 1e-4, linearly unstable with margin above -1e-3), which earlier measurements used up; on development orbits that include those bands the orbit-level value was 0.879." Report the statistics of A with and without band st2, and say in section 6.2 that all linearly stable test orbits lie within 17 grid steps of a measured one.

### Finding 5 (minor). Scope is not prospective for the catalogue sets either

**Evidence.** Key names (no value read): `results/080_lockbox/liliao_large__nonhier135445/labels.jsonl` holds `angles_turns`, `coeffs` and `lam_max` for all 135,445 orbits of the opened family; `results/070_regular_pilot/liliao_large__roadmap_case1/labels.jsonl` holds `angles_turns` for all 29,150 records; `results/labels_rung0/liliao_large__roadmap_case2.jsonl` holds `runs[].angles_turns`, and `results/030_boundary_surrogate/dev_table.npz` the multipliers of all 35,895 records; `data/derived/orbit_index.parquet` holds `prim_mult`, the number of circuits. From these, scope conditions 1, 3, 4 and 5 of every candidate of A, D and C2 follow without a new calculation. Section 10.10 says this of L, H and U; sections 6.2 to 6.4 speak of "margin and verdict" or "labels". A search of the code of experiments 100 to 118 found no script that reads those angles for orbits outside the development sets.

**Smallest repair.** One sentence in section 10.10: for A, D and C2 the stored labels of 24 and 25 December hold the stability angles of every candidate, so these sets, too, are prospective in the radii and the predictions and not in the scope.

### Finding 6 (minor). Silent fall-back to the stored label in set A

**Evidence.** `r3_predict.py` lines 441 to 448 (`verdict_of`): when neither the frozen worker nor `label_direct` returns one of the three verdict codes, the function returns the stored verdict of opening 1 whenever `stored` is passed. `r3_run.py` passes it for set A, because the config sets `stored_labels_for_comparison`. The docstring limits the fall-back to `label_source = stored_opened_family`; the code does not test `label_source`. Section 8.5 says "the computed verdict decides the group of the orbit".

**Smallest repair.** In `verdict_of`, use `stored` only when the set says `label_source = stored_opened_family`; otherwise return no verdict, so that the orbit is counted as undecided.

### Finding 7 (minor). Limits of the exclusion search

**Evidence.**
- `r3_sets.scan_ids` (line 103) searches the bytes of a file for ids written as plain text. Script `lk07`: of the 2,938 ids held in 15 parquet files under `results/` (summed over files) it sees 62; in `results/104_dev_master/dev_orbits.parquet` it sees 0 of the 141 ids of the opened family. Ids in npz files are stored four bytes per character and are not seen at all.
- `scan_results` (line 118) walks `results/` only. Script `lk01`: `data/liliao_large/validation.json` and `validation_full.json`, written by the data acquisition of 24 December 2026, each name one candidate of C2, at positions 435 and 765 of the draw order (counted from 0); the record at 435 has the keys `monodromy_double` and `flag_linearly_stable`. Both lie beyond the expected stop of the walk near candidate 235.
- The search has no effect on today's lists: the agent's own scan with table readers found no candidate of A, D or C2 in any file other than these two and the files with one row per orbit of a family (section 6, check 1).

**Smallest repair.** State both limits in sections 6.2 to 6.4 and say that the report marks the two candidates of C2 if the walk reaches them. Or let `scan_results` read parquet and npz files as tables and scan `data/` (without `raw/`, `derived/` and `sealed/`); the list of C2 would then change by two entries and its checksum with it.

### Finding 8 (minor). Sentences in files on the manifest that contradict the protocol

**Evidence.** `results/110_round3_test/sets/C2_candidates.json`, key `order_rule` (written by `r3_sets.py` line 487): "takes an orbit when its stored rung-0 label is 'stable' (linearly stable)"; the protocol and the config say that no stored label is read. `results/102_round3_sets/D_candidates.json`, key `order_rule`: "an orbit enters the set only if its preparation and its twist status are ok", the rule of an earlier design. `config_round3.json` line 80: "K and m from two calculations that must agree"; the protocol and the code use three.

**Smallest repair.** Add the three sentences to the table "Where the pipeline differs from the two reference documents" of section 3.1 with the remark that the pipeline holds. Rewriting the files would change their checksums in the config and in Appendix A.

### Finding 9 (minor). Tests that cannot pass after the freeze

**Evidence.** `test_r3_pipeline.py` line 188 and `test_r3_ext.py` lines 458 and 489 assert that the manifest does not exist or does not hold (1 + 6 + 6 cases), and `test_second_lock_details` (line 509) expects a refusal that a valid manifest lifts. Section 8.4, step 0, says the tests run "before the freeze and, unchanged, at any later time", and the test files are on the manifest. The assertions come before any call of the pipeline, so a run after the freeze fails without starting a stage.

**Smallest repair.** Turn the four assertions into `pytest.skip` when the manifest exists, before the freeze; or name the 14 cases in section 8.4 as expected to fail after it.

### Finding 10 (minor). Two statements about stored labels

**Evidence.** Section 6.1: "No selection step reads a stored outcome or a stored label of a test orbit." Section 6.2: the list of set A was drawn by bands of the stored margin. Section 6.3 does not say that `results/070_regular_pilot/liliao_large__roadmap_case1/labels.jsonl` holds a label with angles for every record of the family of D, test orbits included; section 6.4 says the like for C2.

**Smallest repair.** Reword 6.1 to "After the lists are fixed, no selection step ..."; add the sentence of 6.4 to 6.3.

### Finding 11 (minor). The account of what was seen of the blind family is short by three items

**Evidence** (key names in `results/114_unseen_family/prograde/`, no value read). `grid.jsonl` holds, for 684 points, `delta4`, `delta4_k` and `delta_by_order` (the distance of the stability angles from the nearest resonance line, which is the numerator of the twist reach S2), `tau_err_rel` and `sigma`; 80 points hold `cost_run` with `status` and `periods_reached`, one neighbour run at rho = 1e-5 (`experiments/114_unseen_family/README.md` section 12). `pilot_summary.json` holds `level_shift_median_at_rung_nearest_rho_50`. Section 6.7, item 1, lists angles, Krein signs, the twist status "and its error estimate", scope flags and "the cost of a run". None of the three items is a prediction.

**Smallest repair.** Add to item 1 of section 6.7: the distance to the nearest line of order at most 4 for every grid point, and one neighbour run of 2,000 periods at rho = 1e-5 for 80 grid points with its end state.

### Finding 12 (minor). Exclusion by exact parameters only

**Evidence.** `r3_sets.generated_entries` line 580 drops a candidate when its three parameters equal those of an entry within a relative 1e-9. Development draws and test draws come from different seeds, so nothing is dropped (0 of 480 and 0 of 1,200; script `lk06`). In the unit box of the region, 13 of the 480 candidates of L lie within 0.05 of a measured Lagrange development orbit and 82 within 0.10 (smallest 0.024). Of the earliest 70 candidates of H, none lies within 0.05 and 8 lie within 0.10.

**Smallest repair.** Say in sections 6.5 and 6.6 that the exclusion lists guard against a repeated draw and not against a neighbour in parameter space, with the counts above.

### Finding 13 (minor). A wide door in the guard module

**Evidence.** `src/rfi_r3/catalog_round3.py` line 154: `load_generated(module_path, function)` runs any Python file and any function of it, strips keys of `given` and `derived` by name, and refuses an id that contains the name of a sealed subset. Called with a loader of `data/`, it would load that source's records before the refusal, and it relies on key names for what it strips. No call of this kind exists in the pipeline. The agent did not try one.

**Smallest repair.** Refuse a module path that is not one of the three generators named in the config (or any path under `data/`).

### Finding 14 (minor). The sentences count in-scope orbits only

**Evidence.** In a walk the quota of in-scope orbits is filled from later candidates (`r3_run.walk_stop`), so a set always shows 64 or 96 in-scope orbits whatever share of the linearly stable candidates was out of scope. In development 22 of the 48 linearly stable orbits of R3 are out of scope (section 4 of the protocol). The sentences of section 7.10 carry {n}; section 11 asks for the counts elsewhere in the report.

**Smallest repair.** Add to each sentence: "({k} of the {w} linearly stable candidates examined were out of scope; the rule makes no statement about them)".

### Finding 15 (minor). Order across sets is a promise of the operator

**Evidence.** `stage_neighbours` checks the predictions of its own set only. `--stage all` runs stage 1 and stage 2 of a set in one call, with no pause in which the checksum reaches `LOGBOOK.md` (`r3_run.py`, function `main`).

**Smallest repair.** In the test phase, refuse `--stage all`, and let stage 2 refuse unless `predictions.sha256` exists for all six sets.

### Finding 16 (minor). The manifest has no anchor

**Evidence.** `r3_lib.check_freeze` and `manifest_state` compare the listed files with the manifest. Nothing compares the manifest with the checksum that section 8.2 puts into `LOGBOOK.md`; a manifest written again after a change of a listed file would be accepted. `config_used.json` of each set stores `manifest_sha256`.

**Smallest repair.** Let `r3_analyse.py --conclude` require the same `manifest_sha256` in the six `config_used.json` files and print it, and let the report compare it with the logbook.

## 6. Checks that found no fault

1. **Exclusion check on ids, by the agent's own scan** (script `lk01`; 4,540 files, and 4,636 on a second run, under `results/`, `experiments/`, `notes/`, `data/`, `src/`, `tests/` and the top folder; sealed folders, raw catalogues and the folder of the blind family left out). The 223 orbits of A, the 256 candidates of D and the 1,024 of C2 are named only in their own list files, in files that hold one row for every orbit of a family (fingerprints of experiment 012, labels, flags, boundary tables, the orbit index) and in the two files of finding 7.
2. **Identity** (script `lk04`). No candidate of A, D or C2 has the `orbit_id` of any of the 8,486 records used before, none shares an `orbit_id` with any other catalogue record, and none is in a twin group. The 2,571 excluded ids of `roadmap_case1` were found again. Two orbits of A have their mirror point in the mass plane among the 417; the index treats mirror points as different orbits.
3. **Blindness of U** (file names and contents searched for `hpro114`; script `lk02`). Ids of the family occur in results only under `results/114_unseen_family/prograde/` (6 pilot ids, 600 list ids). Elsewhere the prefix occurs in guard code, tests, documents and config files. No key named or containing `rho_geo`, `E_perp`, `E_lin`, `N3`, `h3_max`, `kappa`, `rho_S2`, `S2` to `S4`, `rho_cov`, `scores` or `tau` (other than `tau_err_rel`) occurs in that folder. The rehearsal folder `dev_U` and the stand-ins named "U" of experiment 112 hold ids of hier114 development orbits only.
4. **No generated test-list id in any result file** other than the two stored lists (script `lk02`).
5. **Lagrange pilot against test list** (script `lk06`). The 8 pilot orbits come from draws beyond the 480 test draws, all 8 are in the exclusion list, and the smallest distance to a test candidate is 0.042 of the unit box. `lagrange_family.py` was last written at 00:15:45 on 26 December, after the pilot runs ended (23:58:36 on 25 December), and no earlier checksum of it exists; the pilot parameters recomputed from the present file equal those stored at 23:53:58 for 8 of 8, and the SHA-256 of `test_params()` equals the one in the README of experiment 111, so the stream of draws did not change. The stored lists of H and U (00:35 and 01:38 on 26 December) are older than the pilot runs of their families.
6. **Guard module.** A sealed subset is refused before the frozen loader is called; a source without a subset is refused; the opened family comes back with the stability keys stripped; the only places that hold stability data in a record are `given` and `derived` (`data/liliao_large/loader.py`, read as text); workers receive records without `given` (`run_regular_test.slim_rec`). 16 guard tests pass.
7. **Order inside a set.** Scope flags, groups, strata and every radius are computed in stage 1 and written to `predictions.csv` and `selection.json` before stage 2, which refuses to start without their checksum file. No script of experiments 110 and 112 other than the list stage opens a candidate file (finding 1 is about what happens afterwards).
8. **Scope on development orbits.** The orbits that conditions 4 and 5 remove are not the misfits: on the opened family 13 of 117 in-scope orbits and 5 of 18 removed ones with a radius inside the ladder have abs(x) above 0.3.

## 7. Limits, and the weakest point of this review

- **Weakest point.** The leave-one-out comparison of finding 3 rests on 48 and 77 development orbits and on pair counts as small as 14; the correlations by distance are noisy, and the development orbits were drawn by other rules than the test candidates. The direction (near neighbours on the mass grid resemble each other in `roadmap_case1` and `roadmap_case2`) agrees with section 10.10 of the protocol, but the sizes could move a good deal.
- Absence of a leak was checked by ids, file names and key names. Whether a person or an agent looked at a stored angle of a test orbit cannot be seen from files.
- The agent did not run the pipeline tests, the rehearsal or the statistics, and did not check formulas, bars or simulations; those belong to the two other reviews.
- The 50 orbits of the opened family that the data acquisition checked on 24 December are named only in a sealed file, which was not opened; whether one of them is among the 223 of set A was not checked.
- Files of the campaign changed while the review ran (other review agents were at work); the checksums of section 1 fix the state that was read last.

## 8. Files

| File | Content |
|---|---|
| `notes/14_round3_redteam_leakage.md` | this note |
| `notes/14_support_leakage/lk01_scan_candidate_ids.py` to `lk07_scanner_and_raw_files.py` | the seven check scripts of section 4; they print counts and file names and write nothing |
| `results/registry.csv` | one row for this review |
