# Note 14. Round 3: adversarial review of the code against the protocol, before the freeze (lens: does the code do what the protocol says, and can a stranger reproduce it)

Written 26 December 2026 by an AI research agent (label "redteam-code") for the campaign `investigations/rf-influence-v1`. Units: G = 1. Paths are relative to the campaign folder.

**Status: DEVELOPMENT PHASE. Nothing here is frozen and nothing here is a test result.** Every run of this review used development orbits (orbits whose neighbours were measured before today). No orbit of a test set (A, D, C2, L, H, U) was labelled, prepared, predicted or measured. Nothing was computed for any orbit of the family `hpro114`. Not reviewed by a mathematician or a statistician. This note repairs nothing: it lists what the review found and the smallest repair for each point.

## 1. Purpose and result in short

The coordinator asked for a review of `PROTOCOL_ROUND3.md` and of the pipeline in `experiments/110_round3_test/` before the freeze, with one question: does the code do what the protocol says, and can an outside researcher reproduce it.

Result.

- **No blocker was found** (a blocker: the test would be invalid or could not run).
- **Five major findings** (a claim would be overstated, or a registered rule and the code differ on which orbits are scored): C1 to C5 in section 5.
- **Nine minor findings**: C6 to C14.
- **What held.** With the code as it stands today, the rehearsal on development orbits was run again from empty folders with 3 worker processes. For all six rehearsal sets the prediction file, the selection file, the per-orbit table and the share curves are byte for byte those of the rehearsal on record (made with 5 workers), and all 11,450 neighbour records (9,752 main runs, 452 of the second measurements, 1,246 of the re-check) are equal field for field outside the timing fields. The same holds after two kills of a run (one in stage 1, one in stage 2) and with 1 worker. The test suite passes (108 and 35 tests). K and m of the primitive orbit, kappa_exact and rho_S2 were reproduced by code written from the protocol text.
- **What did not hold to the last digit.** rho_geo, E_perp and the primary P were reproduced from the protocol text to between 0.04 % and 3.0 % only. The cause is in finding C5: the pipeline takes the basis of a four-dimensional space from a singular value decomposition, and which basis comes back is decided by rounding.

## 2. Terms

- **Repeating orbit, record, neighbour, rung, ladder, share, rho_50, linearly stable, linearly unstable, in scope, K, m, stratum, freeze, manifest**: as in `PROTOCOL_ROUND3.md` section 2.
- **P.** The primary predicted radius, P = min(rho_geo, 1.41 / E_perp) (protocol section 3.4). **rho_geo**: the base radius of section 3.3. **E_perp**: the excursion of section 3.4. **rho_S2**: comparator C1 of section 3.6. **kappa_exact**: the phase average of section 3.2, step 6.
- **Reduced normal space; basis B.** At a point of the orbit, the four-dimensional space of displacements of protocol section 3.2. B is a 12 x 4 matrix whose columns span it. rho_geo and E_perp use 128 fixed directions written in the coordinates of B.
- **Stage 1, stage 2, stage 3.** Predictions and selection; neighbour runs; tables and analysis (`r3_run.py`).
- **Rehearsal on record.** The run folders `results/110_round3_test/rehearsal_dev_v2/<set>/` written by the build agent on 26 December between 08:33 and 08:54.
- **Rerun.** The same rehearsal run by this review into another folder.
- **Technical failure.** An orbit that the analysis leaves out of every statistic because its neighbour runs are not complete (protocol section 7.7).
- **Lost job.** A job whose worker process ended without a result on both attempts of the frozen job runner `rfi.jobs.run`.
- **Severity.** Blocker: the test would be invalid or could not run. Major: a claim would be overstated, a bar unsound, or the registered text and the code would score different orbits. Minor: everything else.

## 3. What was read, what was not, what was run

- **Read in full:** `PROTOCOL_ROUND3.md`; every file of `experiments/110_round3_test/` (`r3_lib.py`, `r3_candidates.py`, `r3_caps.py`, `r3_predict.py`, `r3_sets.py`, `r3_run.py`, `r3_workers.py`, `r3_tables.py`, `r3_analyse.py` except its Markdown writer, both configs, `FREEZE_FILES.txt`, `README.md`, `test_r3_protocol.py`; the other two test files by their test names and four tests in full); `src/rfi_r3/catalog_round3.py`; of the frozen code the functions the pipeline calls (`run_regular_test.prep_work`, `label_work`, `neighbour_work`; `rfi.jobs.run`; `rfi.neighbourhood.normal_basis`, `sample_neighbour`, `regular_radius`, `make_jobs`, `prepare_orbit`; `rfi.normal_form.scores`); `experiments/100_label_repair/label_v2.py` (constants, `span_periods`, `base_label`, `near`, `label`); the three generator modules (seeds, regions, list functions); the README of experiment 112 (sections 1 to 4); the parts of the README of experiment 114 on the two ladders and on what was kept of the twist record; `LOGBOOK.md` entry 17.
- **Read in part, by search:** `notes/13_round3_statistics.md` (seeds, technical failure), `results/118_cap_judge/frozen_candidates_v2.md` (wording of E_perp), `REPLICATION.md` (section 1 and its headings).
- **Not read:** the documents of rounds 1 and 2 beyond what the protocol quotes; experiments 105, 106, 113, 115 to 118 beyond the functions that the tests import; the Markdown writer of `r3_analyse.py`. The statistics themselves were not derived again (another review has that lens).
- **Test orbits.** Of the candidate files of A, D and C2 only header keys and counts were printed; no id was printed. The test suite calls the list functions of L, H and U (ids and family parameters of L and H; a count for U). Nothing else touched a test orbit.
- **Family `hpro114` (set U).** Section 8 says what was searched. For the 13 JSON and CSV files under `results/114_unseen_family/prograde/` a script listed the names of the keys and columns. It printed no value and no id, and stored nothing.
- `RFI_UNSEAL_LOCKBOX` was never set. No file under `data/*/sealed/` was opened. No loader was run as a program. No sealed subset was read.
- **No file of the freeze of protocol 1.0 was edited** (35 of 36 equal their checksums; the 36th is `PROTOCOL.md`; `r3_lib.first_freeze_state()`). No file under `experiments/` or `results/` on record was changed (section 7, last row).
- **Runs made by this review**, all on development orbits, at most 3 worker processes: section 4.

## 4. What was run, with commands and run times

Machine: Apple M4 Pro (10 performance and 4 efficiency cores), shared with other agents; `.env/bin/python` 3.12.16, NumPy 2.5.5 on OpenBLAS 0.3.34, heyoka 7.15.0, as `env/lock.yml` lists them. Every command ran from the campaign folder with `PYTHONDONTWRITEBYTECODE=1` and the unseal variable unset. S is a scratch folder outside the campaign folder; it was deleted at the end. The scripts are in `notes/14_support_code/`.

| # | What | Command | Wall time | Outcome |
|---|---|---|---|---|
| 1 | Test suite, as protocol section 8.4 step 0 writes it | `$PY -B -m pytest $E/test_r3_pipeline.py $E/test_r3_ext.py $E/test_r3_protocol.py tests/test_catalog_round3.py -q -p no:cacheprovider`; then `$PY -B -m pytest experiments/112_round3_stats/test_r3_analyse.py -q -p no:cacheprovider` | 46.2 s; 1.6 s | 108 passed; 35 passed (`console_pytest.log`) |
| 2 | Rehearsal, step 7 of the README of experiment 110, from empty folders | `for s in dev_opened dev_R4 dev_R3 dev_L dev_H dev_U; do nice -n 5 $PY $E/r3_run.py --config $S/config_rehearsal_redteam.json --set $s --stage all --workers 3; done`. The config is `config_rehearsal.json` with one change: `out_root` = `results/110_round3_test/redteam_code_rehearsal` | 73, 37, 124, 288, 726, 750 s (33 min in all; 195, 96, 328, 814, 2,091, 2,116 CPU s) | every stage ended with exit code 0 (`console_rehearsal_rerun_3_workers.log`) |
| 3 | Rerun against the rehearsal on record | `$PY -I notes/14_support_code/rc03_compare_runs.py results/110_round3_test/rehearsal_dev_v2 results/110_round3_test/redteam_code_rehearsal <out>` | 3 s | six sets: `predictions.csv`, `selection.json`, `second_plan.json`, `orbit_table.csv`, `share_curves.csv` byte-identical; 9,752 + 452 + 1,246 neighbour records, 0 differ outside the timing fields; analysis verdicts and bar statistics equal (`out_rc03_recorded_vs_rerun_3_workers.json`) |
| 4 | Step 8 of the README (`r3_dev_checks.py rehearsal`) applied to the rerun folder | the function `check_rehearsal()` with the config of row 2 | 3.7 s | its output equals `rehearsal_dev_v2/rehearsal_check.json` in every key |
| 5 | Kill and resume | `S=... notes/14_support_code/rc04_crash_test.sh 9 75` on `dev_L` | 5 min | killed with SIGKILL after 9 s (stage 1 under way) and again 75 s after the restart (992 of 2,496 neighbour lines written); the third start skipped the 992 and finished; all files equal the record as in row 3 (`out_rc04_console.log`, `out_rc03_recorded_vs_crash_and_resume.json`) |
| 6 | One worker | `--set dev_R4 --stage all --workers 1`; `--set dev_R3 --stage predict --workers 1` | 92 s; 25 s | `dev_R4`: all files equal the record; `dev_R3`: `predictions.csv` and `selection.json` byte-identical (`out_rc03_recorded_vs_1_worker.json`; the entries "DIFFER" and "absent in one" of `dev_R3` there are the files of later stages, which this run did not make) |
| 7 | rho_geo, rho_S2, E_perp, P, K and m from the protocol text | `$PY -B notes/14_support_code/rc01_independent_recompute.py <out>` | 14 s | section 6 |
| 8 | Sensitivity of P to the last digits of the record and to the basis | `$PY -B notes/14_support_code/rc02_basis_sensitivity.py <out>` | 53 s | finding C5 |
| 9 | One missing neighbour record | `rc06_missing_neighbour.py` on a copy of `dev_H` | 3 s | finding C1 |
| 10 | A lost job in the frozen job runner | `rc05_lost_job_demo.py` (made-up jobs, no orbit) | 2 s | finding C3 |
| 11 | Trials of steps 2 and 5 of the README | `$PY $E/r3_dev_checks.py caps --workers 3 --limit 3`; `... predict --workers 3 --limit 3` | 17 s; 15 s | 21 orbits: rho_geo, E_perp, PE, PN, rho_S2 equal the table of experiment 118 to 4.3e-12; 18 orbits: mode projections equal experiment 105 bit for bit, K and m agree for 18 of 18. The six trial files were moved out of `results/110_round3_test/dev_checks/` afterwards |
| 12 | The manifest command of protocol section 8.3, output to the scratch folder | the three lines of section 8.3 with `> $S/manifest_dry_run.txt` | 2 s | 84 lines; read with the pipeline's own rule they list every file of `r3_lib.FREEZE_FILES` and every checksum holds. No manifest was written in the campaign folder |
| 13 | C3 from the development table | median of `rho50` per family in `results/118_cap_judge/orbit_radii.csv` | 1 s | the six numbers of `results/110_round3_test/sets/C3_radii.json`, to every digit |

**Do the README commands work as written?** Step 7 and the test command work. Step 7 as written resumes into the folders on record and then runs nothing ("finished lines are skipped"); to repeat it from nothing a reader must delete the record or change `out_root`. `out_root` must lie inside the campaign folder: `r3_run.py` line 702 calls `out.relative_to(ROOT)` and stops with a Python error otherwise. Steps 1, 3, 4, 6 and 9 of the README were not run, because each overwrites a file on record; the list checks of step 1 ran inside the test suite without writing (set A unchanged at 10:07 on 26 December 2026).

## 5. Findings

### C1 (major). The registered rule for a technical failure cannot occur in the pipeline: one missing neighbour record removes the orbit

**Evidence.** Protocol section 7.7 and the last line of Appendix A: an orbit fails technically when a rung has no result "or fewer than 3/4 of the planned neighbours". `r3_analyse.py` holds that rule (line 256, `MIN_NEIGHBOURS_SHARE = 0.75`; line 1050). The table stage never lets it act: `r3_tables.py` line 185 sets `complete` = 1 only when every neighbour of every rung has a record and a linear excursion, and line 210 writes no share at all for an orbit that is not complete. Check: one of the 4,224 neighbour records of a copy of `dev_H` was removed, so that one rung of one in-scope orbit held 31 of 32 neighbours (0.97). Output of `rc06_missing_neighbour.py` (`out_rc06_console.log`): `complete 0`, `rho50_v2_final nan`, 0 share columns with a number, and the analysis reports `in_scope 5, in_scope_scored 4, technical_failures_in_scope 1`. By the text of the protocol that orbit is scored with a share of k / 31 on that rung.

**What it means.** The code is stricter than the text. A neighbour job that ends with an error on every attempt, or one linear excursion that fails, takes the whole orbit out and counts towards the 10 % limit of section 7.6. Section 8.6 would then call the difference a deviation. None of 9,752 neighbour runs of the rehearsal, on record or rerun, ended with an error. (Note 14 of the statistics review, F10, says the share is then taken over fewer neighbours; this check shows that the orbit is dropped.)

**Smallest repair.** Text: replace the sentence of section 7.7 by "an orbit for which any planned neighbour has no result, or lacks the linear excursion that the label needs" and change the constant behind the last line of Appendix A; or code: let `r3_tables.orbit_table` write the shares of an orbit whose rungs all hold at least 3/4 of their neighbours. One of the two, before the freeze.

### C2 (major). The second measurement of set U stops for all 12 orbits when one of them lacks one record of its main runs

**Evidence.** `r3_run.py` lines 582 to 584 (`second_plan`): `if len(recs) != len(ladder) * n_nb: raise SystemExit("REFUSED: the main runs of an orbit of set ... are not complete; ...")`. The stage then writes no plan and runs nothing. Protocol section 7.8 passes the check with "at least 8 orbits"; section 7.6 makes set U uninformative when the second measurement is "not passed, or missing". Stage 2 removes the error lines and retries those jobs at each start (`r3_run.py` lines 527, 528), and stops while an error is left (line 556); an error that repeats stays.

**What it means.** One neighbour job with a repeating error among the 9,600 main runs of the 12 orbits would void the only set that speaks about a family not seen, by a rule the protocol does not state.

**Smallest repair.** In `second_plan`, leave out (and name in `second_plan.json`) an orbit whose main runs are not complete, and plan the others. Three lines.

### C3 (major). Stage 1 does not stop when a job is lost, and the selection then changes without notice

**Evidence.** `r3_run.py` lines 321, 332 and 347 call `jobs.run(...)` for the labels, the preparation and the predictions and do not read what it returns. `rfi.jobs.run` retries a job once when its worker process dies and then reports it in `failed_ids` with no line in the output file (`rc05_lost_job_demo.py`, made-up jobs: `returned {'skipped': 0, 'ran': 3, 'failed_ids': ['made-up-2']} | rows written: ['made-up-0', 'made-up-1', 'made-up-3']`). Stage 2 reads that value and stops (line 556); stage 1 goes on: `group_of` (lines 244, 246) puts the orbit into `prep_failed` or `predict_failed`, a walk takes the next candidate in its place, and the prediction file is written and hashed. For set A a lost label job has one more effect: `sbin` (line 326) is then 0, and the frozen preparation attempts the twist only when that number is 1 (finding C6).

**What it means.** This is the one path found on which a crash can change results: a worker process that the system ends twice (lack of memory, a kill) in stage 1 changes which orbits a set holds. The count `preparation_or_prediction_failed` in `selection.json` is the only trace. A crash of the whole run does no harm (row 5 of section 4).

**Smallest repair.** After each of the three calls: `if info["failed_ids"]: raise SystemExit(...)`, as stage 2 does. A resume then retries the lost jobs.

### C4 (major). "Predictions fixed before any neighbour run" rests on the operator: a second start of stage 1 replaces the hashed files, and two inputs of stage 2 are not hashed

**Evidence.**
1. `r3_run.py` lines 452 to 465: while `neighbours.jsonl` is absent or empty, every start of stage 1 writes `predictions.csv`, `selection.json` and `predictions.sha256` again, with no comparison. Check on the rerun folder of `dev_R3` (a development orbit, red-team folder only): column `P` of one stored row of `predict.jsonl` was doubled by hand and stage 1 was started again. The run ended with exit code 0 and no warning; `predictions.sha256` changed from `90961706...508c1f` to `6802dc1d...6b73ca` with a new time. (The row was put back; the checksum is `90961706...` again.)
2. The same check shows that a later start of stage 1 does not compute the predictions again: it puts the table together from the rows stored in `predict.jsonl`. In the kill-and-resume run, stage 1 took 9.7 s at the start that completed it and 0.7 s at the next start (`notes/14_support_code/out_rc04_stages.jsonl`). Protocol section 8.4 step 2 says "it computes the predictions again, compares them with the file byte for byte".
3. `check_predictions_fixed` (stage 2) compares the two files with `predictions.sha256`, which lies beside them. It does not know the checksum that the coordinator wrote into `LOGBOOK.md`.
4. Stage 2 takes the reference state, ell and u of every orbit from `prep.jsonl` (`r3_run.py` line 516). `predictions.sha256` does not cover `prep.jsonl` or `predict.jsonl`.

**What it means.** The claim of section 8.4 holds only if someone compares the checksum that stage 2 prints with the one in the logbook, for each set, before the runs. Nothing in the code does it.

**Smallest repair.** (a) When `predictions.sha256` exists, stage 1 compares and refuses to replace a file that differs; the operator must delete it by hand and say so in the logbook. (b) Stage 2 takes the expected checksum of `predictions.csv` as an argument (the one from the logbook) and stops when it differs. (c) Add to `predictions.sha256` the SHA-256 of `prep.jsonl` restricted to the selected orbits, or a column with the checksum of each orbit's reference state. (d) Correct the sentence of section 8.4 step 2.

### C5 (major). The primary P is fixed by the orbit only to within about 3 %; its last digits come from the linear-algebra library

**Evidence.**
1. Code. `r3_predict.py` line 163 takes the basis B of the reduced normal space from `rfi.neighbourhood.normal_basis`, which returns the null-space rows of a singular value decomposition (`src/rfi/neighbourhood.py` lines 401 to 403). The space is well defined. Which four vectors span it in the output is not: the four singular values are equal (zero), so rounding decides. rho_geo and E_perp put 128 fixed directions into the coordinates of that basis at each of 1,024 phases (protocol section 3.3 step 2), so their value depends on which basis comes back. The protocol says "the code defines which basis is taken" (section 3.2).
2. Measurement with the pipeline's own functions (`rc02_basis_sensitivity.py`, five development orbits, six trials each; `out_rc02_console.log`). The starting state of the record was multiplied by 1 + 1e-13 x (a standard normal number) per component; the stored states close to about 1e-12.

| Orbit (rehearsal set) | Largest change of P, state changed by 1e-13 | another basis at every phase | one rotation of the basis at all phases | Largest change of rho_S2, state changed |
|---|---|---|---|---|
| `dev_opened` | 2.97 % | 0.93 % | 8.14 % | 5.0e-6 |
| `dev_R4` | 0.28 % | 1.49 % | 6.07 % | 8.1e-10 |
| `dev_R3` | 0.59 % | 1.77 % | 9.54 % | 1.9e-12 |
| `dev_L` (the cap binds) | 2.08 % | 1.93 % | 3.84 % | 3.1e-11 |
| `dev_H` | 0.59 % | 0.32 % | 1.77 % | 1.3e-12 |

3. The recomputation from the protocol text (section 6) meets the same limit: rho_S2 agrees to 5e-7 or better, rho_geo to 0.04 % to 3.0 %.
4. On one machine with one environment the value is fixed: three runs of stage 1 gave the same bytes (section 4, rows 3, 5, 6).

**What it means.**
- An outside researcher on another kind of machine, or with another build of NumPy or of its linear-algebra library, reproduces `predictions.csv` to a few per cent, not byte for byte. The same basis enters the frozen sampler (`sample_neighbour`), so there every neighbour is another draw of the same cloud, not only "single neighbour runs" as protocol section 9 says. The sentence of section 8.4, "any number from 1 to 12 gives the same results, because every neighbour is fixed by its seed", is true on one machine and one environment.
- Step 5 of section 8.4 (an agent recomputes P with its own code) names no tolerance. With its own integrator that agent will find differences of up to a few per cent and cannot say whether they are a fault.
- Where a rung lies within that spread of P, rounding decides the answer of the rule at that rung. On the development orbits, with the ladder of the test set of the same family, a rung lies within 1 % of P for 12 of 345 orbits and within 3 % for 31 of 345 (`results/118_cap_judge/orbit_radii.csv`, column `PE`; ladders of `config_round3.json`). One near pair of each such orbit is at stake, of about four per orbit, so the share of near pairs right can move by about 0.01 (the 12 orbits) to 0.02 (the 31) at most; the median x moves by at most 0.013 dex. This is small beside every bar, and it is not nothing beside the margins of 0.03 of bars C2-2, L2 and U2.
- Section 10.8 names the dependence on the cloud of 128 directions (more than 10 % on 12 of 120 orbits). It does not say that the cloud itself is turned by rounding from phase to phase.

**Smallest repair.** Text only: add the table above to section 10.8; say in section 9 that byte equality of the predictions and of the neighbour draws needs the locked environment on the same kind of machine; give step 5 of section 8.4 a tolerance (for instance rho_S2 and kappa_exact to 1e-5, rho_geo, E_perp and P to 5 %), or say that the recomputation takes B from `rfi.neighbourhood.normal_basis` on the frozen environment with the pipeline's own states. A basis fixed by a rule (four fixed reference vectors projected onto the space and made orthonormal in a fixed order) would remove the effect, but it changes every P and every neighbour draw, and every development check would have to be run again; that is the coordinator's choice and not the smallest repair.

### C6 (minor). Set A: the twist is attempted from the label of the catalogue state alone

`run_regular_test.prep_work` attempts the twist when `S_bin` = 1, or when its own label of the state used has a positive margin, or is undecided (line 428). For the opened family its own label is the refusal code `sealed`, so `S_bin_refined` is 0 (line 417) and only `S_bin` is left: the sign of the margin that `label_direct` gives for the catalogue state (`r3_run.py` lines 324 to 328). The verdict of the orbit, however, is that of the state used (`r3_predict.verdict_of`). An orbit of set A whose catalogue state has a margin at or below 0 and whose refined state is linearly stable gets the twist status `not_attempted_linearly_unstable`, falls into the group `out_of_scope_other` and is counted as "linearly stable out of scope" although the scope was never evaluated. In sets D, C2, L, H and U the frozen worker's own label covers this case. Set A holds no orbit of the margin bands next to zero, so the case is unlikely; a lost label job (C3) produces it too. **Repair:** in `r3_workers.prep_work`, when `label_direct` of the state used says linearly stable and the twist was not attempted, call the frozen worker once more with `S_bin` = 1; or count such orbits apart in `selection.json`.

### C7 (minor). The path of a linearly unstable orbit of the opened family never ran through the pipeline

Set A measures its 80 linearly unstable orbits (36 % of the set), and bar A3 uses them. `r3_sets.development_entries` admits only rows of `results/104_dev_master/dev_orbits.parquet`, and all 441 rows are linearly stable, so `dev_opened` cannot hold one. The parts were tested alone (`test_label_direct_on_development_orbits_of_the_opened_family`, `test_neighbour_worker_on_a_linearly_unstable_orbit`); the chain "refusal code `sealed`, `label_direct` says linearly unstable, no twist, radius columns 0, group `linearly_unstable`, neighbour runs, table, orbit-level statistic" ran only for generated families (`dev_L`, `dev_H`, `dev_U`, one orbit each). Reading the code found no fault in it. Protocol section 10.11 does not list it. **Repair:** let `dev_opened` name one of the 276 linearly unstable orbits that opening 1 sampled (development data) and run that set again (about 1 minute), or add the case to section 10.11.

### C8 (minor). Seeds and numbers of resamples that the protocol does not state, or states otherwise

| Where | Protocol | Code |
|---|---|---|
| Interval of the horizon hypothesis | "seed [20261231, 4]" (section 7.8) | `[SEED, 4, ci]`, that is [20261231, 4, 0] for P (`r3_analyse.py` line 1484); another seed sequence, so another stream |
| Interval of the median x of a stratum | 95 %, 10,000 resamples, seeds [20261231, 1] and [20261231, 2] "for every statistic that has one" (section 7.5) | 2,000 resamples, seed [20261231, 10, number of the stratum column, number of the level] (lines 1329, 1330); the README of experiment 112 says so, the protocol does not |

**Repair:** two sentences in the protocol.

### C9 (minor). Sentences of the protocol that an outside reader would turn into other code

1. Section 3.4 step 3: "At every other phase". In English this reads "at every second phase". The code takes every phase that is not a turning point (`r3_caps.py` line 266, over all 2,048). The two readings give E_perp to a relative 7e-5 or better on five orbits (`out_rc01_independent_recompute.json`), so no number is at stake. **Repair:** "At every phase that is not a turning point".
2. Section 3.2 step 1 does not say how the stretched time is formed from the 32,768 steps. The code uses the trapezoid rule and linear interpolation (`r3_predict.py` lines 148, 149). The recomputation took the same by guess.
3. Section 2 defines ell and u as time averages. The frozen `prepare_orbit` takes 4,096 equal time samples. For one of five orbits (`dev_opened`) u differs by 6e-7 from the average over 32,768 samples; for the others by 1e-12 or less.
4. Section 3.2, calculation A of K and m: "rotated back by the best-fitting angle". The code takes the angle of the complex number sum over components of conj(z0) zK with positions divided by ell and velocities by u (`r3_predict.py`, `primitive_state_return`). The recomputation took the same.
5. Section 8.4 step 0: "Tests (before the freeze and, unchanged, at any later time)". 14 of the 108 tests assert that the manifest does not exist or does not hold, that a test id is refused, or that `results/110_round3_test/test_run` does not exist (`test_r3_pipeline.py` lines 188, 197; `test_r3_ext.py` lines 458, 473, 489, 521; one test function, two that run once per set, and `test_second_lock_details`). They fail once the manifest is written, by design, and compute nothing then. The test files are on the manifest and cannot change then. **Repair:** say in step 0 which tests apply before the freeze only. (The leakage review lists the same point.)
6. Section 5 of the README of experiment 110 gives the test run as `--stage all` set by set. That starts the neighbour runs of set A before the predictions of D to U exist, against step 1 of protocol section 8.4. The code allows it. The README is not on the manifest and says that the protocol holds. **Repair:** change the README command, or let stage 2 of a config of phase `test` stop unless `predictions.sha256` exists for every set of `order_of_sets`.
7. Two files on the manifest describe a selection rule that no longer holds: the key `order_rule` of `results/110_round3_test/sets/C2_candidates.json` ("takes an orbit when its stored rung-0 label is ...") and of `results/102_round3_sets/D_candidates.json` ("only if its preparation and its twist status are ok"). The config key `candidates.comparator_C2_rho_geo.lines` says "two calculations" of K and m where there are three (the README says so already).
8. Section 3.8 and section 8.5 promise lists ("reported apart", "listed in the report") for which `r3_analyse.py` has no output; the numbers are in `predictions.csv`, `selection.json` and `tables_meta.json`. Section 8.4 step 6 should name the file and column of each. (The statistics review, F4, treats this at length.)

### C10 (minor). What the tests show is in part a statement about stored files

Nine test functions named `test_rehearsal_*` and four named `test_*_check_*` read the folders `rehearsal_dev_v2/` and `dev_checks/` and do not run the pipeline; where a folder is absent they are skipped, not failed. The `config_used.json` of the six rehearsal folders record the checksums of `r3_lib.py`, `r3_workers.py` and `config_round3.json` from before the last edits (README of experiment 110, section 12). The rerun of this review closes that gap for the code of 26 December 2026, 09:25. **Repair:** after the last edit of any file of the pipeline and before the freeze, run the rehearsal once more from empty folders (33 minutes with 3 workers) and compare with `rc03_compare_runs.py`; a stranger without the `results/` folder sees these tests skipped, and the protocol should say so.

### C11 (minor). Resume: one rewrite in place, and no line for a killed stage

`r3_lib.drop_error_lines` rewrites the whole output file with `write_text` when it finds an error line or a cut line (at the start of each stage). A second interruption during that rewrite would lose finished records of `neighbours.jsonl`; the runs are deterministic, so the cost is time, not results. A killed stage leaves no line in `stages.jsonl`; the resume shows only as `skipped_done` in the line of the next start. Section 8.4 says "a resume is logged by the pipeline". **Repair:** write to a temporary file and rename it; add the count `skipped_done` to the sentence of the protocol.

### C12 (minor). The margin of one threshold of K and m is small on one development family

Over the 401 catalogue development orbits, the smallest state mismatch at a rejected K is 1.9e-4 against the threshold 1e-4 (one orbit of the equal-mass set R2b; `results/110_round3_test/dev_checks/predict_check_summary.json`). On the 23 linearly stable orbits that the rehearsal prepared, of the families of the test sets, the mismatch is below 1e-11 at an accepted K and above 0.4 at a rejected one (`rehearsal_dev_v2/<set>/predict.jsonl`). Calculations A and C share that state test and its threshold, as the protocol says; only B decides K another way. A test orbit near the threshold would make the three disagree and P abstain, which the protocol counts against the rule. No repair is proposed; the report should give the smallest mismatch at a rejected K per set (column `smallest_mismatch_A_other_K` of `predictions.csv`).

### C13 (minor). The account of what was stored for `hpro114` is short by two kinds of numbers

Protocol section 6.7 item 1 lists what experiment 114 computed. The stored rows also hold the whole numbers m of the primitive orbit (keys `K` and `m`) and, from the frozen twist function, the distance of k . omega to the nearest whole number by order (`delta4`, `delta4_k`, `delta_by_order`), which is the input of score S1 of rounds 1 and 2 (`rfi.normal_form.scores`: S1 is the smallest order^2 x distance). Both follow from the stability angles, which the protocol lists. Item 2 says no "score of rounds 1 and 2" was computed for the family; `u_lib.py` switches the score functions off, so that is true of the scores, not of this input. **Repair:** add the two to item 1. (The leakage review lists the same point.)

### C14 (minor). Small points

- `r3_analyse.py` looks for a column `primary`; the pipeline writes `primary_name`. Only a line of information is lost.
- The analysis uses C3 as `predictions.csv` holds it (15 digits) and reports that it equals the registered number to 1e-9; the two differ in the 16th digit.
- `REPLICATION.md` has no section on round 3; protocol section 8.4 and the README of experiment 110 are the guide.
- A walk computes candidates beyond its stop when the pool is larger than needed; their rows stay in `predict.jsonl` (not hashed) and are not in `predictions.csv`. For set U that means predictions exist for candidates that are not part of the set; `selection.json` counts them.

## 6. Recomputation from the protocol text

`rc01_independent_recompute.py` shares no line with the pipeline. It integrates the orbit and its linearised flow with SciPy (DOP853, tolerances 1e-13) in place of heyoka, builds the stretched time, the weights, the mode vectors, the reduced normal space, the mode projections, kappa_exact, K and m, the lines, the rays, rho_geo, rho_S2, the shape points, E_perp and P from sections 2, 3.2, 3.3, 3.4 and 3.6. It takes from the stored preparation row what the frozen twist function gives: omega, the Krein signs, tau and the action unit. Five development orbits, one per rehearsal set (for `dev_L` one on which the cap binds). Numbers: `out_rc01_independent_recompute.json`; the pipeline's values are those of `rehearsal_dev_v2/<set>/predictions.csv`.

| Orbit (set) | K, m here / pipeline | kappa_exact, rho_S2: relative difference | rho_geo: own basis; basis of the frozen function on the states computed here | E_perp: the same two | P: the same two |
|---|---|---|---|---|---|
| `dev_opened` | 1, (0, 0) / same | -5e-7, +2.5e-7 | +1.71 %; -0.54 % | +0.01 %; -0.30 % | +1.71 %; -0.54 % |
| `dev_R4` | 1, (0, 0) / same | +1e-10, -7e-11 | +1.32 %; -0.04 % | -0.72 %; +0.22 % | +1.32 %; -0.04 % |
| `dev_R3` | 3, (2, 1) / same | -4e-14, +2e-14 | +0.54 %; +0.07 % | +0.41 %; -0.21 % | +0.54 %; +0.07 % |
| `dev_L` | 1, (0, 0) / same | -7e-12, +3e-12 | -2.58 %; +2.99 % | +2.57 %; -2.66 % | -2.51 %; +2.74 % |
| `dev_H` | 1, (0, 0) / same | +2e-13, -1e-13 | -0.30 %; +0.67 % | +0.86 %; +0.05 % | -0.30 %; +0.67 % |

- **rho_S2 and kappa_exact are reproduced** (5e-7 or better; the largest difference belongs to finding C9 item 3).
- **rho_geo, E_perp and P are reproduced to between 0.04 % and 3.0 %.** Even the frozen basis function, fed with states that differ from heyoka's in the twelfth digit, does not give the pipeline's number. Finding C5 explains it.
- **K and m.** Calculation A written from its sentence gives K = 3, m = (2, 1) for the orbit of `roadmap_case1` (state mismatch 6.6e-14 at K = 3; 1.1 or more at the other K) and K = 1 for the four others (mismatch 0.5 or more at every K above 1). A cross-check that compares no state for m: the eigenvalue lambda' of the map of T / 3 on the record's mode vector satisfies |lambda'^3 - exp(2 pi i omega_j)| = 5e-10. The pipeline's three calculations agree on the 23 linearly stable orbits that the rehearsal prepared and on the 18 orbits of the trial of row 11. The lines of rho_geo: 32 or 33 distinct lines per orbit from the 20 vectors.
- The tie and undefined cases of section 3.8 did not occur and were not exercised here.

## 7. Protocol beside code: what was compared, and the verdict

"Equal" means: the number or rule in the protocol text is the one the code uses, by reading the code and, where a file states the number, by the test `test_appendix_of_the_protocol_holds_the_numbers_of_the_code` (passed).

| Item | Protocol | Code | Verdict |
|---|---|---|---|
| f_1 = f_2, f_3, f_4; C_E; C_N; 0.637 | sections 3.3, 3.4, 3.7; Appendix A | `r3_candidates.py` `GEO_F12`, `GEO_F3`, `GEO_F4`, `COV_C_TUNED`; `r3_caps.py` `C_E`, `C_N`; `r3_run.check_numbers` compares config and code | equal |
| 20 vectors; admitted n; two sides; d = 0 skipped; one line per reduced (k, n); lowest order | 3.3 step 1 | `resonance_vectors`, `primitive_lines` | equal |
| Cloud: 128 directions, seed [20261228, 1], every second phase; dense: 512, [20261227, 1], every phase | 3.3 step 2; 3.7 | `fixed_directions`, `ray_amplitudes`, `GEO_*`, `COV_*` | equal |
| Level of a ray, half-weight rule with 1 - 1e-12, a sort that keeps the order of equal values, infinity when the level is not positive | 3.3 steps 3, 4; 3.8 | `rho_geo`, `radius_at_share`, `half_weight_level` | equal |
| E_perp: shape, tangent, floor 1e-6, 180 directions, e_1 and e_2, factor 2 | 3.4 | `r3_caps.shape_points`, `E_perp` | equal, but for the wording of step 3 (C9 item 1) |
| The cap binds when strictly below; equal means it does not bind | 3.4, 3.8 | `cap_binds`, `capped` | equal |
| rho_S2: nearest whole number, an exact half to the even number, admissible pairs, conversion with kappa_exact | 3.6 | `twist_reach`, `rho_S2` | equal |
| Stretched time, weights, mode vectors, c_j, kappa_exact | 3.2 steps 1 to 6 | `r3_predict.mode_projections` | equal; the quadrature is not in the text (C9 item 2); the basis B is fixed by rounding (C5) |
| K and m: K up to 6; 1e-4; 1e-4; 1e-6; 4,096 samples; agreement on K and on m modulo K | 3.2; Appendix A | `r3_predict.py` constants, `primitive`; `r3_caps.cover_of_record` | equal |
| Scope: 0.003; 20 turns with N x min(omega, 1 - omega); order 4; short-horizon orbit | 4 | `scope_flags`, `SCOPE_DEFAULT`, `group_of` | equal; for set A see C6 |
| Abstentions and undefined cases; every radius column 0 for a linearly unstable orbit | 3.8 | `predict_orbit`, `capped_radii` | equal by reading; only made-up inputs reach these branches |
| Label v2: c_l = 3, g = 3, MEGNO at most 3, energy error at most 1e-9, P* | 5.2 | `label_v2.py`; `r3_tables.check_label_numbers` | equal |
| rho_50: lowest downward crossing, log interpolation, censor factor 3, codes | 5.4 | `rfi.neighbourhood.regular_radius`, `r3_tables.rho50_coded`, `r3_analyse.read_rho50` | equal |
| Sampler seed (20261224, orbit id, rung number, k); run settings of `o3.run`; close 0.01, escape 10, step limit 400 per chunk of 4 periods | 5.1 | frozen config read with its SHA-256; `sample_neighbour`; the second measurement and the re-check use the same rung numbers and k | equal |
| Re-check: every 8th index, tolerance 1e-15, reported only | 5.5 | `stage_neighbours("recheck")`, `recheck_summary` | equal |
| Ladders of the six sets; 32 neighbours; 2,000 and 1,000 periods | 6.1; Appendix A | `config_round3.json`; the ladders of H and U equal those that `experiments/114_unseen_family/u05_pilot_analyse.py` proposes | equal |
| Set A: seed 20261227, stream text, guard 3, spacing 3, st2 exempt, 223 = 15 + 32 + 96 + 16 + 32 + 32 | 6.2 | `rerun_A`; the test rebuilt the file with the registered SHA-256 at 10:07 | equal |
| Sets D, C2: seeds 20261227 and 20261229, stream texts, 256 and 1,024 candidates, quotas 96 + 32 and 96 | 6.3, 6.4 | `draw_C2`, `read_candidate_file`, config | equal; the rule texts inside the two files are out of date (C9 item 7) |
| Sets L, H, U: seeds 20261230, 20270101; regions; 480, 1,200, 600 candidates; quotas 64 and 16; search limits 21, 0, 208; exclusion lists of 227 and 82 entries | 6.5 to 6.7 | generator modules; config; `walk_stop` | equal |
| Second measurements: D all rungs at 8,000 (read at 4,000); U earliest 12, rungs around the fall, read at 2,000, 4,000, 8,000 | 6.3, 6.7, 7.8 | config; `second_plan`, `rungs_around_fall` | equal; see C2 |
| Strata: band edges; lower edge included, last band holds its upper edge; beta band with both ends; level shift above 0.05 at the rung nearest P, the lower rung on a tie | 6.5 to 6.8 | `band_of`, `strata_from_parameters`, `level_shift_at` | equal |
| The twelve bars and their thresholds; uninformative conditions; 5 % rule; U: 30, 0.5 decades, top rung, second measurement | 7.3, 7.6, 7.7 | `r3_analyse.REGISTERED` and constants | equal |
| Technical failure | 7.7 | `r3_tables.py` line 185 | **differs (C1)** |
| Near pairs; C0 cuts and the smallest cut on a tie; C0 refitted in every resample; abstention wrong on every pair | 3.6, 7.2, 7.7 | `Engine`, `Scorer.near`, `best_cut` | equal |
| Intervals: 95 %, 10,000, seeds [20261231, 1], [.., 2]; shuffles 2,000 with [.., 3] | 7.5, 7.9 | lines 1189, 1200, 1249 | equal; two other seeds differ or are not stated (C8) |
| Patterns of the overall conclusion | 11 | `conclude` | equal by reading |
| C3: six numbers | 3.6 | C3 file; recomputed here | equal |
| Order of operations; resume | 8.4 | `r3_run.py` | **differs in what a second start of stage 1 does (C4)**; order across sets not enforced (C9 item 6) |
| Manifest: 68 + 16 files; command of 8.3 | 8.3 | `FREEZE_FILES.txt`, `r3_lib.FREEZE_FILES`; dry run in a scratch folder | equal; the command works |
| Files changed on record by this review | | `find results experiments src data tests -newermt "2026-12-26 09:20"` lists `results/registry.csv` alone (rows of the reviews) | none |

## 8. Blindness of set U

- **File names.** The only paths under the campaign folder that name the family are the 14 files of `results/114_unseen_family/prograde/` (search for "hpro" and "prograde" in names; `.env/` left out).
- **Contents of that folder, key names only.** No key or column is named after a candidate radius, E_perp, N3, kappa, the twist matrix tau, the action unit, h3_max, a score, or a level shift at a predicted radius. `pilot_prep.jsonl` keeps of the twist record: `closure, delta4, delta4_k, delta_by_order, err_tol, first_pass_status, margin_reduced_map, omega, omega_tol_diff, res_tol, sigma, status, sympl_defect_rel, tau_err_rel`. `grid.jsonl` and `pilot_prep.jsonl` hold `K`, `m`, `mu`, `level_shift` (per sampled rung). `pilot_summary.json` holds the level shift at the rung nearest the measured rho_50, which the protocol states. `test_list_records.json` holds the orbit and its construction only.
- **Outside that folder.** No data file (CSV, JSONL, Parquet, NPZ) under `results/` names the family; `results/registry.csv` names it in prose. Id-shaped tokens of the family occur in code, tests and documents only (9 files, among them `PROTOCOL_ROUND3.md` and the README of experiment 114). The files named after set U under `results/112_round3_stats/` and `results/110_round3_test/rehearsal_dev_v2/dev_U/` hold ids of `hier114` development orbits only.
- **Code.** `r3_lib.refuse_unfrozen` refuses every id that begins with `hpro114`, whatever the config says; `r3_sets.development_generated_entries` refuses a source file whose path names the family; the tests of both passed.
- **What the search adds to the protocol's account:** finding C13.
- This review computed nothing on an orbit of the family and did not import `unseen_family_pro.py` outside the test suite (which counts its list).

## 9. Checks that found no fault

- Worker count: 1, 3 and 5 workers give the same bytes (section 4).
- A crash of the whole run in stage 1 or in stage 2, and a resume: the same bytes (section 4, row 5). A cut last line is removed before the resume.
- The copies in `r3_candidates.py` and `r3_caps.py` against the originals: tests passed; trial of 21 orbits to 4.3e-12.
- The second lock: the pattern that finds the ids of A, D and C2 in their files matches all 223 proposed orbits of A (and the 2,733 listed ones), all 256 of D and all 1,024 of C2 (counts only).
- The manifest command and the pipeline's check of it (dry run).
- The records of set L are built at each call, with no stored copy. At the starting time 0 the generator uses additions, multiplications, divisions and square roots only (the Kepler iteration returns 0 at once), so the same bits are expected on every machine. Not run on another machine.
- The frozen config is read with its SHA-256 and compared with the manifest of the freeze of protocol 1.0.
- The modules that a test run imports are on the freeze list: the generator modules and `label_v2.py` import only NumPy, the standard library and frozen modules of `src/rfi`.

## 10. Limits of this review, and its weakest point

- **Weakest point: finding C5 rests on five orbits with six trials each, on one machine.** The sizes (0.3 % to 3 %) are what was seen there. How large the effect is over a whole test set, and what another machine or library gives, was not measured; the statement about other builds is an inference from the response to a change of 1e-13.
- Nothing that needs the manifest could be run: stage 1 on a real list, the 25-rung ladder of U, a walk of 208 candidates, 8 or 12 workers. The review read that code; it could not run it.
- The recomputation takes omega, the Krein signs, tau and the action unit from the frozen twist function. The twist was not derived again.
- Steps 2 and 5 of the README were run as trials of 3 orbits per set; steps 1, 3, 4, 6 and 9 were not run.
- `r3_analyse.py` was read for its rules and constants; its statistics were not computed again by other code.
- Finding C1 corrects a sentence of another review on the strength of one check on one orbit.

**Departures of this review from its own rules.** (1) One bytecode file (`src/rfi/__pycache__/neighbourhood.cpython-312.pyc`) was written by a run with the option `-I`, which ignores the variable that forbids it; the file was removed, and the folder holds its three earlier files. (2) The pipeline writes only inside the campaign folder, so three temporary run folders (`results/110_round3_test/redteam_code_rehearsal`, `redteam_code_crash`, `redteam_code_w1`) existed from 09:25 to the end of the review and were then deleted; they held ids of development orbits that `results/110_round3_test/` named already. (3) While the 3 workers of the rehearsal ran, short reading scripts of a few seconds ran beside them.

## 11. Files

| File | Content |
|---|---|
| `notes/14_round3_redteam_code.md` | this note |
| `notes/14_support_code/README.md` | how to run the checks |
| `rc01_independent_recompute.py`, `out_rc01_*` | section 6 |
| `rc02_basis_sensitivity.py`, `out_rc02_*` | finding C5 |
| `rc03_compare_runs.py`, `out_rc03_*` (three files) | section 4, rows 3, 5, 6 |
| `rc04_crash_test.sh`, `out_rc04_console.log`, `out_rc04_stages.jsonl` | section 4, row 5; finding C4 |
| `rc05_lost_job_demo.py` | finding C3 |
| `rc06_missing_neighbour.py`, `out_rc06_console.log` | finding C1 |
| `console_pytest.log`, `console_rehearsal_rerun_3_workers.log`, `console_rehearsal_1_worker.log` | section 4, rows 1, 2, 6 |
| `trial_caps_check_limit3_summary.json`, `trial_predict_check_limit3_summary.json` | section 4, row 11 |

One row of `results/registry.csv` records this review.
