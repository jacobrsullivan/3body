# Note 15. Round 3: response to the three adversarial reviews, and the repair of protocol and pipeline

Written 26 December 2026 for the campaign `investigations/rf-influence-v1` by an AI research agent (label "repair"). Paths are relative to the campaign folder. Units: G = 1.

**Status: DEVELOPMENT PHASE. Nothing in this note is a test result and nothing is frozen by it.** Every number comes from development orbits (orbits measured before the freeze) or from arithmetic on registered lists. No orbit of a test set (A, D, C2, L, H, U) was labelled, prepared, predicted or measured. Nothing was computed, stored or printed for an orbit of the family hpro114 (set U). Of the folder `results/114_unseen_family/prograde/` one file was touched, the stored test list: the list stage and the test suite count its records through the generator's own check, and its checksum was taken in a dry run of the manifest command in a scratch folder. `RFI_UNSEAL_LOCKBOX` was never set, no file under `data/*/sealed/` was opened, no loader was run as a program. Of test orbits only ids were read (and, for set A, the stored labels that the list stage reads to rebuild the list). Not reviewed by a mathematician or a statistician. No claim of originality is made.

## 1. What this note is

Three AI agents reviewed the protocol of round 3 (`PROTOCOL_ROUND3.md`) and its pipeline (`experiments/110_round3_test/`) before the freeze, each through one lens: blinding and leakage (`notes/14_round3_redteam_leakage.md`, 16 findings), statistics (`notes/14_round3_redteam_statistics.md`, 15 findings), code (`notes/14_round3_redteam_code.md`, 14 findings). They found no blocker, 14 major points and 31 minor ones. This note records, for every finding, one of three decisions:

- **repaired**: document and code were changed together, with a test where code changed;
- **accepted as a limit**: nothing was changed in the design, and the point was written into section 10 of the protocol;
- **rejected**: with the reason.

**Result: 37 findings repaired, 8 accepted as a limit (4 of these with a reported number or a mark added); of one repaired finding (statistics-10) the second half was rejected.** No major finding is left open. No bar was weakened, the candidate P and the label are unchanged. One bar was added (D3). Section 4 lists what the coordinator must decide before the freeze. After the repair: 139 and 39 tests pass, the rehearsal of the whole pipeline on development orbits ran again from empty folders, and the freeze list has 91 files (section 7).

## 2. Terms

- **Linearly stable / linearly unstable.** Verdict of labeller A (`src/rfi/labels.py`) for displacements in the plane.
- **P.** The primary predicted radius, min(rho_geo, 1.41 / E_perp). **C0**: one radius for every orbit of a set, refitted on the test sample. **C3**: one radius per set fixed from development data.
- **x.** log10(measured rho_50 / predicted radius). **Half width**: half of the 16 % to 84 % range of x.
- **Near pair.** An (orbit, rung) pair within half a decade of the measured radius rho_50.
- **Bar.** A threshold fixed in advance that a statistic must meet. **Deciding bar**: one that enters the verdict of a set.
- **Seal.** The SHA-256 of the three checksums that fix the predictions of one set before its neighbour runs (of `predictions.csv`, of `selection.json`, and of the preparation rows of the selected orbits).
- **Manifest.** `ROUND3_FREEZE_MANIFEST.txt`, the list of frozen files with their SHA-256, which the coordinator writes. It does not exist yet.
- **Stage 1 / stage 2 / stage 3.** Predictions and selection; neighbour runs; tables and analysis.
- **Rehearsal.** A run of the whole pipeline on development orbits.
- **Two-stage draw.** A simulated sample drawn from a resample of the development pool, so that the uncertainty of the development estimate enters.

## 3. The findings and what was done

Abbreviations of places: P = `PROTOCOL_ROUND3.md` (section numbers after the repair); run = `experiments/110_round3_test/r3_run.py`; lib = `r3_lib.py`; an = `r3_analyse.py`; tests: `test_r3_repair.py` (new), `test_r3_pipeline.py`, `test_r3_ext.py`, `test_r3_protocol.py` in the same folder, and `experiments/112_round3_stats/test_r3_analyse.py`.

### 3.1 Review "blinding and leakage"

| Finding | Severity | Decision | What changed | Where |
|---|---|---|---|---|
| leakage-1. Nothing checks the predictions after the neighbour runs; stage 1 can overwrite predictions and checksum | major | repaired | Stage 1 never replaces fixed predictions: when `predictions.sha256` exists and what it computes differs, it stops and writes nothing. The checksum file now holds three lines (predictions, selection, preparation rows of the selected orbits) and their seal. The tables stage and the analysis verify the checksums again; the analysis also compares the columns group, scope, verdict, P, PE, rho_geo, rho_S2, C3 and NN of the orbit table with `predictions.csv` and prints checksums, seal and manifest checksum into the report. In a test run every stage after stage 1 needs `--seal` | run (`stage_predict`, `stage_tables`, `require_seal`), lib (`check_predictions_fixed`, `prep_digest`, `seal_of`), `r3_tables.write_tables`, an (`_fixed_predictions`, `_compare_with_predictions`); P 8.4 steps 1 to 5; tests `test_stage_1_never_replaces_fixed_predictions`, `test_tables_and_analysis_verify_the_fixed_predictions`, `test_neighbour_stage_needs_fixed_predictions` |
| leakage-2. The raw catalogue files of A, D and C2 are not pinned; the protocol says the loader checks them | major | repaired | The five raw files are on the freeze list and in `r3_lib.ROUND3_FILES`; the sentence of P 8.3 is corrected (the loader counts rows and compares no checksum) | `FREEZE_FILES.txt` group 1h, lib; P 8.3; test `test_raw_catalogue_files_are_on_the_freeze_list_and_equal_the_loaders_manifest` |
| leakage-3. D and C2: no guard distance from measured development orbits; the nearest measured orbit predicts about as precisely as P | major | repaired by a reported comparator (no bar), and stated as a limit | New reported comparator NN for A, D and C2: the measured radius of the nearest measured development orbit, from the two masses alone, written into `predictions.csv` in stage 1 with the grid distance and a stratum "near / far" (more than 10 grid steps). Reference table `results/110_round3_test/sets/NN_reference.json` (no id in plain text; on the manifest). The analysis scores NN like every candidate and reports P on the far orbits; the sentences of A, D and C2 carry both. The counts and the leave-one-out numbers are in the protocol | `r3_sets.nearest_development_orbit`, `r3_dev_checks.py nn`, run, an (`CLAUSES["nn"]`, strata `NN_band`), both configs; P 3.7, 6.3, 6.4, 6.8, 7.9, 10.10, Appendix C; tests `test_reference_table_of_NN_names_no_id_and_has_its_checksum`, `test_nearest_development_orbit_by_hand`, `test_NN_leaves_the_orbit_itself_out_in_the_rehearsal`, `test_clauses_of_the_sentences_and_the_blocks_reported_with_no_bar` |
| leakage-4. The sentences of set A omit that the margin bands next to the change of linear stability are absent | major | repaired | Both sentences of A, both sentences of A orbit-level and the three pattern sentences that name A say so; the orbit-level sentence also gives the development value 0.879 with those bands. The analysis reports the bars with the orbits of band st2 left out, and strata by margin band. P 6.2 says that every linearly stable orbit of A lies within 17 grid steps of a measured one | an (`A_BANDS`, `SENTENCES`, `without_stratum`); P 6.2, 7.9, 7.10, 10.7, 11, Appendix C; test `test_registered_design_thirteen_bars_and_the_wording_of_every_sentence` |
| leakage-5. The scope of every catalogue test orbit follows from files older than the scope rule | minor | accepted as a limit | One paragraph: A, D and C2 are prospective in radii and predictions, not in scope | P 10.10 |
| leakage-6. For set A the verdict falls back to the stored label when the computed label fails | minor | repaired | `verdict_of` uses the stored label only under `label_source = stored_opened_family`; otherwise the orbit has no verdict and counts as undecided | `r3_predict.verdict_of`, run; P 8.5; test `test_linearly_unstable_orbit_is_predicted_not_regular` |
| leakage-7. The exclusion search cannot see ids in parquet and npz files and reads `results/` only; two candidates of C2 are named under `data/` | minor | accepted as a limit, with a mark | Both limits are stated. The two candidates (draw positions 435 and 765, verified by a test) stay in the list; if the walk reaches one, stage 1 marks it and the report lists it apart with the bars computed also without it. The list of C2 and its checksum are unchanged | config key `candidates_named_in_files_under_data`, run, an (`APART_FLAGS`); P 6.1, 6.4, Appendix A; test `test_the_two_candidates_of_C2_named_under_data_are_registered_by_position` |
| leakage-8. Two candidate files and the config carry sentences that contradict the protocol | minor | repaired (config) and documented (candidate files) | The sentence of the config now says "three calculations". The two `order_rule` texts are listed in the table of P 3.1 with the remark that the pipeline holds; the files are not rewritten because their checksums are registered | both configs; P 3.1 |
| leakage-9. 14 test cases are written to fail once the manifest exists | minor | repaired | The four test functions (14 cases) skip themselves when the manifest exists; one more test guards its last step the same way | `test_r3_pipeline.py`, `test_r3_ext.py`; P 8.4 step 0 |
| leakage-10. "No selection step reads a stored label" does not hold for the list of A; 6.3 does not mention the stored labels of `roadmap_case1` | minor | repaired | Reworded ("After the lists are fixed, ..."); the sentence on stored labels added to 6.3 | P 6.1, 6.3 |
| leakage-11. The account of what was seen of hpro114 leaves out three stored items | minor | repaired | K and m, the distance to the nearest line of each order, and the cost run of 80 grid points are named | P 6.7 item 1 |
| leakage-12. The exclusion lists of L and H remove exact duplicates only | minor | accepted as a limit | Stated with the counts (13 and 82 of 480 for L; 0 and 8 of 70 for H) | P 6.5, 6.6 |
| leakage-13. `load_generated` runs any module it is given | minor | repaired | Inside the campaign folder only the three generator modules are executed; never a module under a folder named `data` or `sealed`; the refusal comes before the file is opened | `src/rfi_r3/catalog_round3.py`; test `test_guard_executes_only_the_three_generator_modules` |
| leakage-14. The sentences give the number of in-scope orbits and not how many linearly stable candidates were out of scope | minor | repaired | Stage 1 counts them; a clause of every sentence gives both numbers | run (`for_the_sentences`), `r3_tables.py`, an (`CLAUSES["scope"]`); P 7.10, Appendix C |
| leakage-15. The pipeline does not enforce "predictions of all six sets before any neighbour run"; `--stage all` skips the logging step | minor | repaired | In a test run `--stage all` is refused, and a neighbour stage stops unless `predictions.sha256` exists and holds for every set of the config | run (`rules_of_a_test_run`), lib (`check_all_sets_predicted`); P 8.4 step 2; tests `test_rules_of_a_test_run`, `test_no_neighbour_run_before_the_predictions_of_all_sets` |
| leakage-16. The manifest has no anchor that the pipeline or the analysis checks | minor | repaired | Stage 1 of a test run needs `--manifest-sha256` (the value in the logbook) and stops on a mismatch; a run folder is not continued under another manifest; `--conclude` asks for one manifest checksum in the six reports and prints it with the six seals | run, lib (`open_run_folder`), an; P 8.2, 8.4; tests `test_a_run_folder_keeps_one_manifest`, `test_conclusion_of_a_test_run_needs_one_manifest_checksum` |

### 3.2 Review "statistics"

| Finding | Severity | Decision | What changed | Where |
|---|---|---|---|---|
| statistics-1 (F1). On the test ladder one radius can meet both bars of set D; D2 is not a bar on skill | major | repaired, by the stricter of the two options | D1 and D2 are kept unchanged and a third deciding bar D3 is added: half width of x of P at most 0.80 times the half width of log10 rho_50 of the same orbits (1 for every single radius, by construction). The reviewer proposed to replace D2; a replacement could be weaker than D2 when the radii of the test sample spread widely, the conjunction never is. Recomputed with the statistics code (section 5 below); the two-stage figures of the rules with no skill are now in P 7.3; the claim "at most 0.001" is gone; the reading error of the development ladder is P 10.18; the sentence of D gives what C3 scored against D1 and D2 | an (`REGISTERED["D"]`, `Scorer.half_width_radii_same_orbits`, `bar_statistics`), `experiments/112_round3_stats/st07_repair_passmarks.py`, `results/112_round3_stats/passmarks_v3.md`; P 7.2, 7.3, 7.4, 7.11, 10.18, Appendix A; test `test_bar_D3_cannot_be_met_by_one_radius_and_is_met_by_a_radius_that_follows_the_orbits` |
| statistics-2 (F2). "Met" on U shows only "better than one constant"; on hier114 a two-number function of X beats P | major | repaired by reported comparators (no bar), and stated | For H and U the analysis reports a power law in X and one radius per band of X, both refitted on the outcomes; the sentences of H and U carry their scores beside P and C0. No bar changes | an (`_x_law`, `CLAUSES["x_law"]`); P 7.4, 7.9, 10.15, Appendix C; test `test_power_law_in_X_and_one_radius_per_band_are_reported_for_H_and_U` |
| statistics-3 (F3). Unstated, not small chance that set U is voided by its top-rung condition | major | accepted as a limit; the condition is unchanged | The chance is stated with the reviewer's arithmetic; "uninformative" is named as a likely outcome of U. Changing the condition would be one more choice made with the pilot in view: left to the coordinator (section 4) | P 10.13 |
| statistics-4 (F4). Three "reported apart" categories and the changed verdicts of A have no code; "reported apart" is undefined | major | repaired | Defined: listed and counted, the orbit stays in every deciding statistic. The analysis lists the orbits of seven flags, counts those in scope, and gives the bars with them left out | an (`APART_FLAGS`, `_flag_blocks`, `_bars_without`); P 3.8, 7.9; test `test_clauses_of_the_sentences_and_the_blocks_reported_with_no_bar` |
| statistics-5 (F5). Two patterns of the overall conclusion print an unsupported sentence in edge cases | major | repaired | "Catalogue families only" needs L or H "not met" and U not "met"; "none" needs all seven verdicts "not met"; every other case is "mixed" | an (`conclude`); P 11; test `test_conclusion_patterns` |
| statistics-6 (F6). Three fixed texts read more strongly than the bars | minor | repaired | "Holds" became "met its registered bars"; the meaning of "all sets" says that on D and H only the size (and for D the spread) was tested; every sentence of an informative verdict names the horizon | an (`SENTENCES`, `CONCLUSIONS`); P 1, 7.10, 11, Appendix C |
| statistics-7 (F7). A censored orbit has no x and exactly one near pair | minor | accepted as a limit, with a clause | The bars are not changed. Every sentence gives the number of censored in-scope radii and the median x with coded values. Making the size bars decide on coded values would change six bars; left to the coordinator (section 4) | an (`CLAUSES["censored"]`); P 7.4, 10.16 |
| statistics-8 (F8). On the ladders of H and U an orbit's weight in the near-pair share depends on its measured radius | minor | repaired (reported) | The share with every orbit weighted alike is reported beside the pooled one for every set | an (`Scorer.near_orbit_weighted`); P 7.2, 7.9, 10.17 |
| statistics-9 (F9). Bar A3: the negative controls lift the balanced accuracy | minor | repaired (reported) | The orbit-level sentence prints the in-scope balanced accuracy | an; P 7.4, 10.7, Appendix C |
| statistics-10 (F10). A failed prediction removes an orbit before measurement; a failed neighbour run leaves its rung's count | minor | repaired for the prediction; the second half rejected in the reviewer's form | A failed prediction counts with the in-scope orbits without a finite P (5 % rule) unless the orbit is linearly unstable. A neighbour whose run fails is not counted as "not regular": as the code review showed (code-1), the pipeline drops the whole orbit, and that stricter rule is now the text | run, an; P 7.7; test `test_a_bar_on_x_is_not_met_when_p_leaves_out_too_many_orbits` |
| statistics-11 (F11). Options of the analysis that stay open | minor | repaired | With a config of phase "test" the analysis refuses `--design`, `--boot`, `--out`, `--horizon`, `--orbits`, `--shares`, `--development`; the planned number of neighbours comes from the config and must be 32; the sample of the independent recomputation is named | an (`main`); P 8.4 steps 3 and 5; tests `test_analysis_options_that_a_test_run_refuses`, `test_planned_neighbours_and_the_technical_failure_rule` |
| statistics-12 (F12). The horizon hypothesis is close to decided by construction | minor | accepted as a limit, with one number added | The sentence carries the share of the distance that closed | an; P 7.8, 10.19 |
| statistics-13 (F13). "About a fifth of the draws of set L" | minor | repaired | "About a fifth of the in-scope orbits"; 4.0 % of the candidates | P 10.4 |
| statistics-14 (F14). Section 7.11 multiplies probabilities of sets that are not independent | minor | repaired | The assumption is stated beside the figure | P 7.11 |
| statistics-15 (F15). L2 has close to one chance in three of being missed by sampling alone | minor | repaired (reported) | The sentence "not met" of L carries the figure | an (`CLAUSES["L_power"]`); P 10.20 |

### 3.3 Review "code"

| Finding | Severity | Decision | What changed | Where |
|---|---|---|---|---|
| code-1 (C1). The technical-failure rule of the protocol cannot occur: one missing neighbour record removes the orbit | major | repaired (the text follows the code) | Technical failure = an orbit with any planned neighbour without a result, after three starts of the stage; the constant of the analysis is 1 and the planned number is the registered 32 | an (`MIN_NEIGHBOURS_SHARE`, `NEIGHBOURS_PER_RUNG`), `r3_tables.py` (text); P 7.7, Appendix A |
| code-2 (C2). The second measurement of U stops for all 12 orbits when one lacks a main-run record | major | repaired | The orbit is left out of the plan and named; the others are measured; it counts as not scored | run (`second_plan`); P 7.6, 7.8; test `test_second_measurement_leaves_out_an_orbit_with_incomplete_main_runs` |
| code-3 (C3). Stage 1 does not stop when a job is lost; the selection then changes without notice | major | repaired | After each of the three job pools stage 1 stops when a job was lost and writes no selection | run (`_stop_on_lost_jobs`); P 3.8, 8.4; test `test_a_lost_job_stops_stage_1` |
| code-4 (C4). "Predictions fixed before any neighbour run" rests on the operator | major | repaired | See leakage-1; in addition the checksum file covers the preparation rows that stage 2 uses, stage 2 takes the logged seal as an argument, and the sentence of 8.4 says what a restart of stage 1 does | as leakage-1 |
| code-5 (C5). P is fixed by the orbit only to within about 3 %: the basis of the reduced normal space comes from an SVD | major | accepted as a limit; the basis is unchanged | The table of the reviewer is in the protocol; sections 8.4 and 9 say that byte equality needs the locked environment on the same kind of machine; step 5 of 8.4 has tolerances. A basis fixed by a rule would change every P and every draw and need every development check again: left to the coordinator (section 4) | P 8.4 step 5, 9, 10.8 |
| code-6 (C6). Set A: the twist is attempted from the label of the catalogue state alone | minor | repaired | When the label of the state used says linearly stable (or undecided) and the frozen worker left the twist out, the frozen worker is called a second time; the orbit is flagged and listed apart | `r3_workers.prep_work`; P 3.8, 8.5; tests `test_second_twist_pass_rule`, `test_prep_worker_computes_the_twist_when_only_the_label_of_the_state_used_says_linearly_stable` |
| code-7 (C7). The path of a linearly unstable orbit of the opened family never ran end to end | minor | repaired | The rehearsal set `dev_opened` holds one linearly unstable orbit that opening 1 sampled; the rehearsal was run again | `r3_sets.development_entries`, `config_rehearsal.json`; P 10.11; test `test_negative_control_of_the_opened_family_ran_end_to_end` |
| code-8 (C8). Seeds and resample counts that the protocol states differently or not at all | minor | repaired (text) | The seeds and counts of the strata and of the horizon interval are stated | P 7.5, 7.8 |
| code-9 (C9). Sentences that an outside reader would turn into other code, and commands that do not match | minor | repaired | (1) "every phase that step 2 does not leave out"; (2) quadrature and interpolation of the stretched time; (3) 4,096 samples behind ell and u; (4) the formula of the best-fitting angle; (5) the tests skip (leakage-9); (6) the README gives the staged commands, and the code refuses `--stage all`; (7) see leakage-8; (8) see statistics-4 | P 2, 3.2, 3.4, 8.4; `experiments/110_round3_test/README.md` |
| code-10 (C10). Part of the test suite checks stored result files; the stored rehearsal carries checksums of older code | minor | repaired | The rehearsal was run again from empty folders with the repaired code (`results/110_round3_test/rehearsal_dev_v3/`); a test compares the checksums of the code with those the rehearsal recorded | P 8.1 step 5, 10.11; test `test_rehearsal_on_record_was_made_by_the_present_code` |
| code-11 (C11). Resume details | minor | repaired | Error lines are dropped through a file written beside and renamed; every start of a stage is logged in `stage_starts.jsonl`; an `out_root` outside the campaign folder is refused with a clear message | lib (`drop_error_lines`, `log_start`), run; P 8.4; tests `test_error_lines_are_dropped_through_a_file_beside`, `test_out_root_outside_the_campaign_folder_is_refused` |
| code-12 (C12). One thin margin of the K threshold on a family that is not a test family | minor | accepted as a limit, with a reported number | The report gives the smallest mismatch at a rejected K per set | an (`_flag_blocks`); P 7.9, 10.11 |
| code-13 (C13). Protocol 6.7 item 1 omits two kinds of stored numbers for hpro114 | minor | repaired | See leakage-11 | P 6.7 |
| code-14 (C14). Small points | minor | repaired | The column lookup reads `primary_name`; the 15 digits of C3 are stated; `REPLICATION.md` has a section on round 3; rows beyond the stop of a walk are described | an (`with_primary`); P 3.6, 6.1; `REPLICATION.md` section 8 |

## 4. What the coordinator must decide before the freeze

Each point has a default that is already in the files; the freeze can go ahead with the defaults.

1. **Thirteen bars, not twelve.** Bar D3 was added and D2 kept (the stricter option). The alternative of the reviewer, to replace D2 by D3, would leave twelve bars and raise the chance that D is met.
2. **Censored radii (statistics-7).** Default: reported, not deciding. Alternative: decide the six size bars on the median of x with censored radii at their coded values; that would change six bars and is not done here.
3. **Top-rung condition of set U (statistics-3).** Default: unchanged. The set may well end "uninformative". Any change would be a choice made with the blind pilot in view.
4. **The basis of the reduced normal space (code-5).** Default: unchanged, with a 5 % tolerance for the independent recomputation. A basis fixed by a rule would need every development check again.
5. **The two candidates of C2 named under `data/` (leakage-7).** Default: kept and marked. Alternative: redraw the list of C2 with a search that also reads `data/` and table files; that changes the list by two entries and its checksum.
6. **The command line of the test run changed**: stage 1 needs `--manifest-sha256`, every later stage `--seal`, and `--stage all` is refused (section 6).
7. **The registered list of set A must be rebuilt once more immediately before the freeze** (protocol 8.1 step 1), because set A has no slack for exclusions.

## 5. The bars after the repair, with simulated probabilities

Development-phase simulations; they assume that fresh orbits behave like the development orbits of the family. Source: `results/112_round3_stats/passmarks.md`, `passmarks_v2.md` (unchanged bars) and `passmarks_v3.md` (written by `experiments/112_round3_stats/st07_repair_passmarks.py` after the repair). Plain draw / two-stage draw.

| Bar | Set | Statistic and threshold | Probability that P meets it: plain / two-stage draw |
|---|---|---|---|
| A1 | A | share of near pairs right of P minus that of C0 at least +0.10 | 0.997 / 0.957 |
| A2 | A | abs(median x) of P at most 0.10 | 1.000 / 1.000 |
| A3 | A | balanced accuracy of the orbit-level outcome at rho = 1e-3 at least 0.88 (separate verdict) | 1.000 / 0.996 |
| all of A | A | A1, A2 and A3 | 0.997 / 0.954 |
| D1 | D | abs(median x) of P at most 0.15 | 1.000 / 0.998 |
| D2 | D | half width of x of P at most 0.14 | 0.997 / 0.909 |
| D3 (added) | D | half width of x of P at most 0.80 times the half width of log10 rho_50 of the same orbits | 0.997 / 0.890 |
| all of D | D | D1, D2 and D3 | stored ladder 0.997 / 0.878; test ladder, centre = stored radius 0.986 / 0.870; test ladder, centres refitted 0.973 / 0.851 |
| C2-1 | C2 | abs(median x) of P at most 0.20 | 1.000 / 0.999 |
| C2-2 | C2 | share of near pairs right of P minus that of C0 at least +0.03 | 0.993 / 0.912 |
| all of C2 | C2 | C2-1 and C2-2 | 0.993 / 0.912 |
| L1 | L | abs(median x) of P at most 0.20 | from all 55: 1.000 / 1.000; from the 24 not used for tuning: 1.000 / 0.998 |
| L2 | L | share of near pairs right of P minus that of C0 at least +0.03 | from all 55: 0.995 / 0.957; from the 24: 0.851 / 0.718 |
| all of L | L | L1 and L2 | from all 55: 0.995 / 0.957; from the 24: 0.851 / 0.718 |
| H1 | H | abs(median x) of P at most 0.25 (a rule with no skill meets it too) | 1.000 / 1.000 |
| U1 | U | abs(median x) of P at most 0.30 | no development orbit; by stand-in families only |
| U2 | U | share of near pairs right of P minus that of C0 at least +0.03, with a spread of the radii of at least 0.5 decades | no development orbit; by stand-in families only |
| outcome of U | U | met / level only / not met (two-stage draw) | if hpro114 behaves like hier114: 0.033 / 0.968 / 0.000; like the Lagrange family: 0.961 / 0.039 / 0.000 (`passmarks_v2.md`) |

Thirteen deciding bars: A three (A1 and A2 give the verdict of the set, A3 a separate orbit-level verdict), D three, C2 two, L two, H one, U two. All eleven bars of the five sets from seen families, two-stage draw: 0.53 to 0.73 (a product that assumes independent sets, which they are not). Rules with no knowledge of the single orbit (shuffled P, C0, C3) meet every bar of A, C2 or L with probability at most 0.010, every bar of D with at most 0.001, and the one bar of H in nearly every sample. Before the repair, D1 and D2 alone were met by the fixed radius C3 with probability 0.919 / 0.681 on the test ladder with refitted centres and 0.009 / 0.107 with the stored radii as centres. The figures of this table come from one run of step 7 with its own seeds; the protocol's table of section 7.3 keeps, for the bars that did not change, the figures of the earlier runs (they differ by at most 0.014).

## 6. The command sequence of the frozen test

From the campaign folder. Nothing of this was run; every command is refused until the manifest exists and holds.

```
export PYTHONDONTWRITEBYTECODE=1; unset RFI_UNSEAL_LOCKBOX
PY=.env/bin/python; E=experiments/110_round3_test; C=$E/config_round3.json
# before the freeze (development phase): lists, tests
$PY -B $E/r3_run.py --config $C --stage sets
$PY -B -m pytest $E/test_r3_pipeline.py $E/test_r3_ext.py $E/test_r3_protocol.py $E/test_r3_repair.py tests/test_catalog_round3.py -q -p no:cacheprovider
$PY -B -m pytest experiments/112_round3_stats/test_r3_analyse.py -q -p no:cacheprovider
# the freeze (the coordinator): write the manifest, log its SHA-256
grep -v '^#' $E/FREEZE_FILES.txt | grep -v '^$' | while read f; do printf '%s  %s\n' "$(shasum -a 256 "$f" | cut -d' ' -f1)" "$f"; done > ROUND3_FREEZE_MANIFEST.txt
M=$(shasum -a 256 ROUND3_FREEZE_MANIFEST.txt | cut -d' ' -f1)        # into LOGBOOK.md with the time
# step 1: predictions of all six sets; each command prints the seal of its set
for s in A D C2 L H U; do nice -n 5 $PY -B $E/r3_run.py --config $C --set $s --stage predict --workers 8 --manifest-sha256 $M; done
# write the six seals into LOGBOOK.md, then set SEAL_A ... SEAL_U to them
# step 2 and 3, set by set (A, D, C2, L, H, U); "second" only for D and U
nice -n 5 $PY -B $E/r3_run.py --config $C --set A --stage neighbours --workers 8 --seal $SEAL_A
nice -n 5 $PY -B $E/r3_run.py --config $C --set A --stage recheck    --workers 8 --seal $SEAL_A
$PY -B $E/r3_run.py --config $C --set A --stage tables  --seal $SEAL_A
$PY -B $E/r3_run.py --config $C --set A --stage analyse --seal $SEAL_A
nice -n 5 $PY -B $E/r3_run.py --config $C --set D --stage neighbours --workers 8 --seal $SEAL_D
nice -n 5 $PY -B $E/r3_run.py --config $C --set D --stage second     --workers 8 --seal $SEAL_D
nice -n 5 $PY -B $E/r3_run.py --config $C --set D --stage recheck    --workers 8 --seal $SEAL_D
$PY -B $E/r3_run.py --config $C --set D --stage tables  --seal $SEAL_D
$PY -B $E/r3_run.py --config $C --set D --stage analyse --seal $SEAL_D
# ... the same five lines as for A for the sets C2, L and H; the same six lines as for D for set U
# step 4: the overall conclusion
$PY -B $E/r3_analyse.py --conclude --config $C
```

A neighbour stage that ends with "some jobs failed" is started again with the same command, at most three starts in all.

## 7. Checks run after the repair

All in the development phase, on development orbits only, with at most 3 worker processes.

| Check | Outcome | Where |
|---|---|---|
| Tests of pipeline, guard, protocol and repairs | 139 pass in 52 s (41 + 44 + 9 + 29 + 16), none skipped; before the repair 108 | section 6, second and third command |
| Tests of the analysis script | 39 pass in 2 s; before the repair 35 | `experiments/112_round3_stats/test_r3_analyse.py` |
| Rehearsal of the whole pipeline on 23 development orbits in six sets, from empty folders, 3 workers | 33 minutes (74, 37, 124, 292, 720, 749 s). 9,788 neighbour records of 2,000 periods equal to the stored records of the same draws, 416 of 8,000 periods equal, 10,850 linear excursions equal, 1,255 re-check runs with 0 changes; predictions equal experiments 106 and 118 to 3.8e-12 | `results/110_round3_test/rehearsal_dev_v3/`, `rehearsal_check.json` |
| The same rehearsal against the one on record before the repair | every shared column of predictions and orbit tables equal for the 22 common orbits; 11,450 neighbour records equal outside timing fields | `experiments/110_round3_test/README.md` section 13.2 |
| Two runs of the repaired code from empty folders | prediction files, selections, tables and second plans byte-identical; 11,495 neighbour records equal outside timing fields; the same seal under the present rule | the same section |
| The negative control of the opened family, end to end | ran (one linearly unstable development orbit) | `test_negative_control_of_the_opened_family_ran_end_to_end` |
| The analysis script 2.1 on the full-size development stand-ins of experiment 112: in memory, and through the pipeline's table format by steps 2 and 6 of experiment 112, run again (return code 0 for all six sets; the outputs of version 2.0 are kept in `results/112_round3_stats/v2.0_before_repair/`) | verdict lines as before the repair (A met with A3 not met at 0.879, D met with ratio 0.546, C2, L and H met); the reviewer's reported numbers come out again: on hier114 power law in X 0.882, one radius per band 0.909, C0 0.828, P 0.805; orbit-weighted "P minus C0" +0.003 on R3 and -0.008 on hier114 | `results/112_round3_stats/reproduce.md`, `end_to_end.md`, `e2e/`; the reviewer's numbers are in `notes/14_support/console_rt06.log` |
| Simulated pass marks with thirteen bars | section 5 | `results/112_round3_stats/passmarks_v3.md` |
| The list stage, ids only, after the repair (12:05) | set A unchanged; D and C2 equal to their files; no candidate named in a result file; nothing dropped from L or H | `results/110_round3_test/sets/sets_check.json` |
| The freeze of protocol 1.0 | 35 of 36 files equal (a test); none edited | `test_first_freeze_files_are_untouched` |

Not run: any stage of the test config beyond the list stage (refused without the manifest); the test suite in the state after the freeze; steps 1, 3, 4 and 5 of experiment 112 (their outputs do not depend on the changes); the checks `caps`, `predict`, `tables`, `levelshift` and `c3` of `r3_dev_checks.py` and the cost table (their inputs did not change).

## 8. Limits of this repair, and its weakest point

- **Weakest point.** The new guards of a test run (the refusal of `--stage all`, the need for `--seal` and `--manifest-sha256`, the check that all six sets have fixed predictions) were tested as functions on made-up folders and configs. No stage of a test run can be started before the manifest exists, so the path from the command line through `main` with a real manifest was never run. A mistake there would show as a refusal at the start of the test, not as a wrong result; the coordinator should expect to meet one and should not edit a frozen file to pass it (protocol section 8.6).
- The clauses of the sentences and the blocks reported with no bar were run on made-up tables in the tests and on the full-size development stand-ins of experiment 112 (steps 2 and 6, run again). The rehearsal sets of the pipeline are too small to print a sentence other than "uninformative". The comparator NN is the exception: the stand-in tables hold no such column, so the analysis script has scored it on made-up tables and on rehearsal folders of 2 or 3 orbits only; its development numbers come from the script that writes the reference table.
- The third bar of D was placed at 0.80 on the reviewer's proposal, with the development ratio of 0.546 and the simulated distribution of the ratio in view (median 0.57 to 0.65). It is one more number chosen with development outcomes in view.
- The probabilities of section 5 come from 26 in-scope orbits for D, 42 for C2 and 24 out-of-sample orbits for L, and they resample the orbits on which the rule was built. Which model of the test ladder of D is nearer the truth cannot be settled before the test.
- The second pass of the twist for set A was tried on one linearly stable development orbit handed to the worker with the wrong label; no orbit is known whose catalogue state and state used fall on different sides of the change of linear stability.
- The two candidates of C2 named under `data/` were found by a text search of JSON, CSV, Markdown and text files under `data/` outside `raw`, `derived` and `sealed`; the review's wider scan with table readers found the same two.
- The earlier rehearsal folders (`rehearsal_dev/`, `rehearsal_dev_v2/`, `rehearsal_dev_v3_run1/`) are kept. Their `predictions.sha256` files have the earlier form and do not pass the present check; the tests read `rehearsal_dev_v3/` only.
- Nothing here was reviewed by a mathematician or a statistician.

## 9. Files

| File | Content |
|---|---|
| `PROTOCOL_ROUND3.md` | repaired: sections 1, 2, 3.1, 3.2, 3.4, 3.6 to 3.8, 6.1 to 6.8, 7.2 to 7.11, 8.1 to 8.6, 9, 10.4, 10.7, 10.8, 10.10, 10.11, 10.13, 10.15 to 10.21 (10.15 to 10.20 are additions), 11, Appendix A (rebuilt), Appendix B (decisions of the repair), Appendix C (the fixed sentences; an addition) |
| `experiments/110_round3_test/` | `r3_lib.py`, `r3_run.py`, `r3_predict.py`, `r3_workers.py`, `r3_sets.py`, `r3_tables.py`, `r3_analyse.py`, `r3_dev_checks.py`, both configs, `FREEZE_FILES.txt`, `README.md` (section 13), the three earlier test files, and `test_r3_repair.py` (an addition) |
| `src/rfi_r3/catalog_round3.py` | the guard on generator modules |
| `experiments/112_round3_stats/` | `st07_repair_passmarks.py` (an addition), `st06_end_to_end.py` (one hypothetical case of the patterns), `test_r3_analyse.py`, `README.md` (section 8) |
| `results/110_round3_test/sets/NN_reference.json` | reference table of comparator NN (development data; no id in plain text) |
| `results/110_round3_test/sets/sets_check.json`, `sets_console.log` | the list stage after the repair |
| `results/110_round3_test/rehearsal_dev_v3/` | the rehearsal on record; `rehearsal_dev_v3_run1/`: the run before the checksum of the preparation rows was made independent of run times |
| `results/112_round3_stats/passmarks_v3.json`, `.md`, `st07_console.log` | simulated pass marks after the repair |
| `results/112_round3_stats/reproduce.*`, `end_to_end.*`, `dev_reports/`, `e2e/`, `st02_console.log`, `st06_console.log` | steps 2 and 6 of experiment 112 run again with version 2.1 of the analysis script; the earlier outputs are in `v2.0_before_repair/` |
| `notes/13_round3_statistics.md` | a dated head note and section 15 (what the repair changed) |
| `REPLICATION.md` | section 8 (round 3) |
| `notes/15_round3_review_response.md` | this note |
| `results/registry.csv` | one row |

Not edited: every file of the freeze of protocol 1.0; every file under `experiments/100` to `109`, `111`, `113` to `118` and their results folders; `LOGBOOK.md`; `ROUND3_FREEZE_MANIFEST.txt` does not exist and was not written.
