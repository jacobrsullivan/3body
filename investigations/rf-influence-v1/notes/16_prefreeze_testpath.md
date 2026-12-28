# Round 3, before the freeze: a trial of the test-run path through `main()` with a manifest

**DEVELOPMENT PHASE. Written 26 December 2026, about 13:20 GMT, before the freeze of round 3, by an AI research agent (label "prefreeze-testpath") on the instruction of the coordinator (Claude, which directs the AI research agents). Nothing here is a test result. Nothing was frozen, nothing of the pipeline was edited, and nothing was repaired: this note reports findings.** `ROUND3_FREEZE_MANIFEST.txt` does not exist in the campaign folder and `results/110_round3_test/test_run/` was not created there. No orbit of a test set was labelled, prepared, predicted or measured. Every orbit that was computed on is a development orbit (an orbit measured before the freeze) of the rehearsal config `experiments/110_round3_test/config_rehearsal.json`. Not reviewed by a person.

Paths are relative to the campaign folder `investigations/rf-influence-v1` unless they begin with `/`. Scripts and console logs of this note: `notes/16_support_testpath/` (its `README.md` lists them).

## 1. The question, and the answer in brief

**Terms.** The *manifest* is the file `ROUND3_FREEZE_MANIFEST.txt` that the coordinator writes at the freeze: one line per file, with its SHA-256 (a checksum: a fingerprint of a file's content). A *test run* is a run of `experiments/110_round3_test/r3_run.py` with a config whose key `phase` says "test"; a *rehearsal* is a run with `phase` "development_rehearsal". The *seal* of a set is the SHA-256 of the three checksum lines that stage 1 writes into `predictions.sha256` (predictions, selection, preparation rows of the selected orbits). A *neighbour* is a displaced copy of an orbit that is integrated for 2,000 periods; a *neighbour job* is one such integration. A *worker process* is one of the parallel processes that run the jobs. A *mirror* is a copy of the campaign folder in a scratch folder, described in section 2.

**The question** (`LOGBOOK.md` entry 18, weak points): the guards of a test run were tested as functions on made-up folders only; the path from the command line through `main()` with a manifest was never run, and it cannot be run in the campaign folder before the freeze.

**The answer.**

- **No blocker was found** (blocker: the real test would stop or give a wrong result). In a mirror, with a manifest written by the command of `PROTOCOL_ROUND3.md` section 8.3 and a config of phase "test", the commands of section 8.4 ran in the registered order for six sets and ended without a stop: stage predict for six sets with `--manifest-sha256`, then per set neighbours, second (two sets), recheck, tables, analyse with `--seal`, then `--conclude`. 24 minutes with 8 worker processes; 13,700 neighbour jobs (11,552 of 2,000 periods, 704 of 8,000 periods, 1,444 of the re-check).
- Every guard that the protocol names refused as written when it was tried through `main()` (section 4): 49 refusal messages in the logs, each the registered one.
- Predictions, selections, neighbour records and tables equal the rehearsal on record (`results/110_round3_test/rehearsal_dev_v3/`) outside timing fields and the name of the set; the six verdicts are equal (section 5).
- With 8, 10 and 12 worker processes one development set gave the same bytes (section 6).
- With a manifest present, exactly the 14 announced test cases skip themselves and the other 125 + 39 pass (section 7). In the campaign folder as it is now: 139 passed, 39 passed, none skipped (section 8).
- **Five major findings** (a registered check or rule does not work as written) and **eight minor ones** (wording), section 9. The two that could cost a set: a neighbour job that ends its worker process loses every unfinished job of the stage for good (TP-1), and the rule "at most three starts" is counted by nobody (TP-5). Each has a repair of a few lines or of one sentence.
- What the trial did not exercise is in section 10. The largest gap: stage 1 on the lists of the real test sets.

## 2. The route chosen, and why

**The route: a scratch mirror of the campaign folder, the real command lines, and one bypass.**

`notes/16_support_testpath/build_mirror.py` builds a folder under the session's scratch folder in which

- `experiments/110_round3_test/`, `experiments/112_round3_stats/`, `tests/` and `pytest.ini` are byte-for-byte copies;
- the folders `results/`, `results/110_round3_test/`, `results/110_round3_test/dev_checks/` and `results/110_round3_test/sets/` are real folders, so that everything a run writes lands in the mirror;
- everything else (data, source code, the other experiments and result folders, the environment `.env`, the protocol text) is a symbolic link to the campaign folder and is only read.

`r3_lib.py` takes the campaign folder from its own location, so in a mirror the manifest path, the output folder `results/110_round3_test/test_run/` and every freeze-listed path resolve to the mirror, with no change of code and no change of a module constant. The manifest of a mirror is written by `make_manifest.sh`, which holds the command of protocol 8.3 character for character and refuses to run in the campaign folder. `r3_analyse.py` is started as a separate program by the stage "analyse", as in a real run.

**Three mirrors were used.**

| Mirror | Config `config_round3.json` | Used for |
|---|---|---|
| X ("trial") | the registered test config with its six sets replaced by the six development sets of `config_rehearsal.json`, renamed A, D, C2, L, H, U (`dev_opened`, `dev_R3`, `dev_R4`, `dev_L`, `dev_H`, `dev_U`), 32 neighbours per rung in every set | the main trial (sections 3, 5) |
| F ("trial") | the same bytes as X | failure paths and worker counts (sections 4, 6) |
| T ("tests") | the registered test config, unchanged | the registered tests with a manifest present (section 7) |

The trial config is kept as `notes/16_support_testpath/config_TRIAL_development_sets.json`. It differs from the registered config in `config_name`, `status` and `sets`, and in nothing else; `phase` is "test", `out_root` is `results/110_round3_test/test_run`, `workers` 8, `max_workers` 12. The sets had to be renamed because `r3_analyse.py --conclude` reads the six reports under the names A, D, C2, L, H, U, and the three catalogue sets had to run 32 neighbours per rung in place of the 4 of the rehearsal because the analysis of a test run refuses any other number (`r3_analyse.py`, `NEIGHBOURS_PER_RUNG`).

**The one bypass.** The pipeline does not allow a trial of the test path on development orbits: `r3_sets.build_set` stops with `REFUSED: a development set in a config of phase 'test'`. Command and output in mirror X with the unchanged `r3_run.py`:

```
$ .env/bin/python -B experiments/110_round3_test/r3_run.py --config experiments/110_round3_test/config_round3.json --set A --stage predict --workers 8 --manifest-sha256 d0e61c74...13060
ROUND 3 TEST RUN (frozen files checked against ROUND3_FREEZE_MANIFEST.txt): set A, stage predict, config config_round3.json (4a876e58b4fe), workers 8 -> results/110_round3_test/test_run/A
REFUSED: a development set in a config of phase 'test'
```

The wrapper `trial_main.py` (copied beside `r3_run.py` inside a mirror) replaces `build_set` by a function that makes the same two calls (`require_sealed`, `check_freeze` with the config of phase "test") and then calls the original with a copy of the config whose phase says "development_rehearsal". It hands its command line to `r3_run.main()` unchanged. Every other line of `r3_run.py`, `r3_lib.py`, `r3_sets.py`, `r3_tables.py`, `r3_workers.py` and `r3_analyse.py` ran as it is, with phase "test". In the logs the wrapper is written `T`.

**Safety.** In a mirror whose manifest holds, the second lock of the pipeline (`r3_lib.refuse_unfrozen`, which refuses ids of test lists while no manifest holds) is open, as it will be after the freeze. The wrapper therefore stops unless it runs outside the campaign folder, every set of its config is of a development kind, and no orbit id of the config belongs to a test list or to the blind family `hpro114`. Mirror T, which holds the registered config, got a tripwire (`conftest_tripwire.py`): every function through which the pipeline labels, prepares, predicts or integrates raises when it is handed an id of a test list. It never fired.

**Why not the other route** (a wrapper that changes `r3_lib.MANIFEST` and the output root inside the campaign folder): the worker processes are started by "spawn" and import the modules again, and the analysis is a separate program; neither would see a changed constant. `main()` also refuses an output root outside the campaign folder. The mirror needs neither.

## 3. The main trial (mirror X): the commands of protocol 8.4 in their order

Settings as in protocol 8.4 (`env.sh`): `export PYTHONDONTWRITEBYTECODE=1; unset RFI_UNSEAL_LOCKBOX; PY=.env/bin/python; E=experiments/110_round3_test; C=$E/config_round3.json`, and `M` = the SHA-256 of the mirror's manifest, `d0e61c74a320f26c3fb1e7dd1bbab9b3d30e1825ca2c03252674a6dbbbd13060` (91 lines; `shasum -a 256 -c ROUND3_FREEZE_MANIFEST.txt` reports 91 OK).

**Step 1, predictions of six sets** (log: `logs/trial_step1_predict.log`; 12:25:46 to 12:27:14 GMT). `T --config $C --set <set> --stage predict --workers 8 --manifest-sha256 $M` for A, D, C2, L, H, U. Each printed the banner `ROUND 3 TEST RUN (frozen files checked against ROUND3_FREEZE_MANIFEST.txt)`, the SHA-256 of `predictions.csv` and the seal. The seal printed for set A equals the SHA-256 of the three lines of its `predictions.sha256` computed with `shasum` (`c2728851...5ce7`), so an outside reader can check a logged seal without the pipeline.

**Step 1 again** (`logs/trial_step1b_predict_second_start.log`). The same six commands, then set A with 3 workers and set L with 1 worker. Each printed `predictions.sha256 exists; ... computed now equal the recorded checksums; nothing was rewritten`. Checksums of the 36 files of the six folders other than the stage logs and `config_used.json`, before against after: identical. Changed by the second start: `config_used.json` (rewritten at every start), `stage_starts.jsonl` and `stages.jsonl` (one line each).

**Steps 2 and 3, set by set** (`trial_step2.sh`, log `logs/trial_step2_run.log`; 12:28:11 to 12:52:11 GMT). For each set, with the seal read from the log of step 1: `--stage neighbours`, `--stage second` (D and U), `--stage recheck`, `--stage tables`, `--stage analyse`, each with `--seal`. Every command ended with exit code 0.

| Set (development set) | Neighbour jobs | Wall, neighbours | CPU / (wall x 8) | Second measurement | Re-check | Verdict printed |
|---|---|---|---|---|---|---|
| A (`dev_opened`) | 864 | 162 s | 0.98 | | 108 jobs, 20 s | uninformative |
| D (`dev_R3`) | 576 | 114 s | 0.97 | 288 jobs of 8,000 periods, 262 s | 72 jobs, 15 s | uninformative |
| C2 (`dev_R4`) | 576 | 84 s | 0.97 | | 72 jobs, 11 s | uninformative |
| L (`dev_L`) | 2,496 | 110 s | 0.98 | | 312 jobs, 14 s | uninformative |
| H (`dev_H`) | 4,224 | 281 s | 0.98 | | 528 jobs, 33 s | uninformative |
| U (`dev_U`) | 2,816 | 167 s | 0.98 | 416 jobs of 8,000 periods, 134 s | 352 jobs, 21 s | uninformative |

CPU is user plus system time of the command and its worker processes (`/usr/bin/time -p`). Over the 14 job stages: 1,429 s of wall time, 11,065 s of CPU, ratio 0.97. During this run another agent of the same check ran test processes on the machine (load average 15 to 17 against the 8 of this run), so the wall times are upper values. "Uninformative" is the registered verdict of a set with too few orbits (protocol 7.6); every trial set has 1 to 5 in-scope orbits.

**Step 4** (`$PY -B $E/r3_analyse.py --conclude --config $C`): `pattern: incomplete (A: uninformative; ... U: uninformative)`, the manifest checksum `d0e61c74...` six times, the six seals, exit code 0. Each report of a set prints its three checksums, its seal and the manifest checksum.

## 4. Failure paths through `main()`

Mirror F for all but the opening group. "Refused" means: the registered message, exit code 1, nothing computed. Logs under `notes/16_support_testpath/logs/`.

**Before any prediction** (mirror X; `failure_paths_before_predict.log`).

| Tried | Result |
|---|---|
| stage predict without `--manifest-sha256` | refused: `stage predict of a test run needs --manifest-sha256 ...` |
| stage predict with a wrong checksum (64 zeros; the word "garbage") | refused: `ROUND3_FREEZE_MANIFEST.txt does not have the SHA-256 given ...` |
| `--stage all`; no `--stage` option (its default is "all") | refused: `--stage all is not allowed in a test run ...` |
| neighbours without `--seal` | refused: `stage neighbours of a test run needs --seal ...` |
| neighbours, tables with a made-up seal, no predictions yet | refused: `predictions.sha256 does not exist ...` |
| 13 workers | refused: `13 workers; this config allows 1 to 12 worker processes` |
| `--conclude` with no report | **not refused**: writes `r3_conclusion.json` with the pattern "incomplete" (finding TP-3) |

**Order of the sets** (`trial_step1_predict.log`). With the predictions of A alone fixed, `--stage neighbours` and `--stage recheck` of A with the right seal: refused, `no predictions.sha256 yet for the sets ['D', 'C2', 'L', 'H', 'U']`. `--stage tables` of A in that state is not refused and writes a table with 0 complete orbits (finding TP-8).

**One changed byte** (`failure_G1_tamper.sh`, `failure_G1_tamper.log`; set C2, the six sets predicted, no neighbour run yet).

| Changed | Stage tried | Result |
|---|---|---|
| one byte of `predictions.csv` of C2 | neighbours, recheck, tables of C2 | refused: `predictions.csv does not have the SHA-256 recorded in predictions.sha256` |
| the same | neighbours of set A, whose own files are intact | refused, with the same message naming the file of C2 |
| the same | stage predict of C2 again | refused; the changed file was not rewritten |
| one byte of `selection.json` | neighbours, tables | refused |
| one byte of a preparation row, inside its field `orb` | neighbours, tables | refused: `the preparation rows of the selected orbits ... do not have the SHA-256 recorded` |
| the same | stage predict again | refused: `what stage 1 computes now differs from it in ['prep_rows_of_selected_orbits']` |
| one byte of the same row outside `orb` (a run-time field) | tables | runs (that part is not sealed, by design: stage 2 takes `orb` only) |
| the seal of set A given to set C2 | neighbours, tables | refused: `the seal given (--seal) is not the seal ...` |
| one byte appended to a Part 2 file of the manifest (the mirror's `test_r3_ext.py`) | predict, neighbours, tables, analyse | refused: `the round-3 manifest does not hold: ... differ ['experiments/110_round3_test/test_r3_ext.py']` |
| one byte appended to the protocol text (Part 1) | neighbours | refused in the same way |
| the manifest rewritten with two lines exchanged (it still holds; another checksum) | neighbours, tables | refused: `was started under another freeze manifest ...` |
| the same | predict with the old and with the new checksum | refused both times |
| a comment line put into the manifest | tables | stops with a Python traceback, not with a refusal (finding TP-9) |

At the end every file of the six folders equalled the snapshot taken after stage 1.

**A lost job in stage 1** (`failure_G5_stage1_lost_job.sh`). The worker process of one prediction job was made to end (`os._exit`) through `trial_main_fault.py`. Sets C2 and D: `STOPPED: 2 prediction jobs of set C2 were lost (a worker process died twice). No selection and no predictions were written.` (exit 1; no `predictions.csv`, `selection.json` or `predictions.sha256` in the folder). The same command again, the fault gone: the seal and both files equal the main trial byte for byte.

**A neighbour job that fails** (`failure_G2_faults.sh`, `failure_G2_faults.log`; set C2, 2 orbits, 576 jobs, 7 workers). Three ways to fail:

| Fault | After start 1 | After starts 2 and 3 | Later stages |
|---|---|---|---|
| the job returns the record `{"status": "error"}` (what the frozen worker writes when an integration raises) | 576 of 576 records, 1 with status error; exit 1, `some jobs failed, ended with status 'error' ...` | the error line is dropped and the job run again (`"retried_errors": 1`); exit 1 | recheck, tables, analyse run; the orbit is `complete = 0`, has no radius; the report counts 1 technical failure and says `0.50 of the in-scope orbits failed technically, more than 0.10` |
| the worker function raises | 575 of 576 records; `"failed": 1`; exit 1 | no change; exit 1 | (as above) |
| the worker **process** ends, job 418 of 576 | 411 of 576 records; `"failed": 165`; exit 1 | `"ran_now": 0, "failed": 165`: no further job is ever run | tables: orbit 2 incomplete with 123 of 288 records (finding TP-1) |
| the worker **process** ends, job 6 of 576 | 0 of 576 records | Python traceback `pandas.errors.EmptyDataError` (finding TP-2) | tables: 0 of 2 orbits complete |

A fourth start of the stage, the fault gone, is not stopped by the pipeline and completes the orbit (finding TP-5).

**An interrupted stage, resumed** (`failure_G3_interrupt.sh`; set L, 2,496 jobs). The stage was started in its own process group and the group was ended with SIGKILL after 30 s (993 records written; no process of the group left; one line in `stage_starts.jsonl`, none in `stages.jsonl`). The last record was then cut in half by hand, as a kill in the middle of a write would leave it. The same command again: `"ran_now": 1504, "skipped_done": 992`, exit 0. All 2,496 records equal those of the main trial and of the rehearsal on record outside timing fields.

**The end of a run** (`failure_G4_final_state.sh`, on a copy of the complete output of the main trial).

| Tried | Result |
|---|---|
| `--conclude`, one report (set H) with the leading character of its manifest checksum changed | refused: `the reports of the sets do not carry one and the same manifest checksum: {...}` |
| `--conclude`, the checksum removed from the report of H | refused, same message |
| `--conclude`, the report of U missing | not refused: pattern "incomplete", `U: not analysed` (registered pattern, protocol section 11; see TP-3) |
| one byte of `orbit_table.csv` changed, then `--stage analyse` | the analysis refuses (`orbit_table.csv or share_curves.csv does not have the checksum that tables_meta.json records`); **exit code of `r3_run.py`: 0** (finding TP-4) |
| one byte of `predictions.csv` changed after the neighbour runs | tables refused (exit 1); analyse: the analysis refuses, exit code of `r3_run.py` 0 |
| `--stage analyse` with the seal of another set | the analysis refuses; exit code of `r3_run.py` 0 |
| `r3_analyse.py` itself changed by one byte | `r3_run.py --stage analyse`: refused (manifest does not hold). `r3_analyse.py --config $C --set C2 --seal ...` called directly, and `--conclude`: **both run** (finding TP-3) |
| the field `status` of one neighbour record changed by hand | tables and analyse accept the changed file without notice (no checksum covers the neighbour records; observation TP-12). This field alone did not alter the table |
| tables and analyse of all six sets a second time | `orbit_table.csv`, `share_curves.csv`, the report text: byte-identical; the report JSON differs in two path fields only |

**The second lock through `main()`** (`guard_by_id_prefix.log`; mirror T without a manifest). A rehearsal config whose set `dev_L` names a made-up id with the prefix of a test list (`lag111-T...`, `hier114-T...`, `hpro114-T...`, `hpro114-P0`; no such orbits exist): each refused, `1 rehearsal ids belong to a test list or to the blind family hpro114. Nothing was read.`

## 5. The trial against the rehearsal on record

`compare_with_rehearsal.py`; full output `logs/compare_trial_with_rehearsal.json`. The rehearsal on record: `results/110_round3_test/rehearsal_dev_v3/`, 3 worker processes, phase "development_rehearsal". Records are matched by id; fields that hold a run time are left out.

| | A, D, C2 (32 neighbours per rung in the trial, 4 in the rehearsal) | L, H, U (32 in both) |
|---|---|---|
| `predictions.csv` | every cell equal, the column `set` apart | the same |
| checksum of the preparation rows of the selected orbits | equal | equal |
| `selection.json` | differs in `/set`, `/set_info/set`, `/phase`, `/status` and nowhere else | the same |
| `labels.jsonl`, `prep.jsonl` | 9 and 9 rows equal | 19 and 19 rows equal |
| `predict.jsonl` | equal, the field `set` apart | the same |
| `neighbours.jsonl` | the 108 + 72 + 72 records of the rehearsal are among the 864 + 576 + 576 of the trial, and equal | 2,496 + 4,224 + 2,816 of 9,536 equal |
| `neighbours_long.jsonl` | D: the 36 of the rehearsal among 288, equal | U: 416 of 416 equal |
| `recheck_tol.jsonl` | 27 + 18 + 18 of the rehearsal among 108 + 72 + 72, equal | 312 + 528 + 352 equal |
| `second_plan.json` | D: differs in `/set` only | U: differs in `/set` only |
| `orbit_table.csv`, `share_curves.csv` | differ in the counts and shares, as they must with 8 times the neighbours | every cell equal, the column `set` apart |
| verdict of the set | uninformative = uninformative | uninformative = uninformative |
| sentence of the verdict | A, C2: equal once the rehearsal's development mark is removed; D: differs (the count of radii inside the ladder changes with 32 neighbours) | equal once the mark is removed |

So the phase "test" changes no number of a prediction, a selection, a neighbour run or a table. Not comparable by construction: tables and counts of A, D and C2.

## 6. Worker count: 8, 10 and 12 processes

`worker_count.sh`, `logs/worker_count.log`, `logs/worker_count_compare.log`. Set L of the trial (the rehearsal set `dev_L`: 7 candidates walked, 6 orbits measured, 2,496 neighbour jobs, 312 re-check jobs), run from an **empty** folder through `main()` with the config of phase "test": predict, neighbours, recheck, tables, analyse. Four runs one after the other in mirror F, 13:05 to 13:13 GMT, no other busy process on the machine except one at the start of the run with 12.

| Workers | Wall, stage predict | Wall, neighbours | CPU (user + system) | CPU / (wall x workers) | Speed against 8 workers | Wall, re-check |
|---|---|---|---|---|---|---|
| 8 (run 1) | 17.3 s | 99.5 s | 784 s | 0.985 | | 12.7 s |
| 10 | 17.3 s | 81.3 s | 797 s | 0.981 | 1.20 (even share: 1.25) | 10.8 s |
| 12 | 17.2 s | 76.0 s | 886 s | 0.972 | 1.29 (even share: 1.50) | 10.3 s |
| 8 (run 4) | 17.1 s | 96.2 s | 758 s | 0.984 | | 12.8 s |

Speed is against the mean of the two runs with 8 (97.9 s). The machine has 10 performance and 4 efficiency cores (protocol section 9): the processes stay busy at every count (0.97 to 0.99), but with 12 two of them run on slower cores, so the same jobs cost 13 to 17 % more CPU time and the gain over 10 workers is small. The 8-worker stage of the main trial, with the other agent's load on the machine, took 110 s.

**Bytes.** For each of the four runs: `predictions.csv`, `selection.json`, the three checksum lines and the seal (`66127d9a...31d0`), `orbit_table.csv`, `share_curves.csv` and the report text are byte-identical to the 8-worker main trial; the report JSON differs in two path fields. Against the 3-worker rehearsal on record: 2,496 of 2,496 neighbour records and 312 of 312 re-check records equal outside timing fields, tables equal cell by cell (the column `set` apart), checksum of the preparation rows equal. Together with the code review's 1, 3 and 5 workers (`notes/14_round3_redteam_code.md`) the counts tried are 1, 3, 5, 8, 10, 12.

**For the protocol text** (the coordinator's decision 15 of `LOGBOOK.md` entry 18). Supported by this trial on one development set: "any number of worker processes from 1 to 12 gives the same predictions, selections, neighbour records and tables on one machine and environment". Not supported as it stands: "recorded per stage" (finding TP-6). The sentence of section 9 "8.6 to 9.0 hours is a lower bound" for 12 workers can be replaced by a measured ratio: 1.29 times the speed of 8 workers on one development set of 2,496 jobs, which would put 13.0 to 13.6 hours at about 10.1 to 10.5 hours, and 10 workers (1.20) at about 10.8 to 11.3 hours. These are extrapolations from one small set with short jobs. The CPU hours of section 9 hold for 8 workers or fewer; with 12 they rise by about one eighth.

## 7. The 14 test cases that skip themselves once the manifest exists

`run_tests_in_mirror.sh`, mirror T (the registered config, every pipeline file a byte-for-byte copy), the two commands of protocol 8.4 step 0, the tripwire loaded. Logs `logs/tests_*.log`.

| State of the mirror | Command 1 (five test files) | Command 2 (analysis script) |
|---|---|---|
| T0: no manifest (the campaign folder as it is now) | 139 passed | 39 passed |
| T1: a manifest exists and does not hold (one checksum wrong) | 125 passed, 14 skipped | 39 passed |
| T2: a manifest written with the command of protocol 8.3 that holds (SHA-256 `6416e996...bab1`) | 125 passed, 14 skipped | 39 passed |
| T3: as T2, and `results/110_round3_test/test_run/` exists (a copy of the trial's output) | 125 passed, 14 skipped | 39 passed |

The skipped cases in T1, T2 and T3 are the 14 that `experiments/110_round3_test/README.md` section 13.3 names: `test_test_phase_is_refused_without_a_manifest` (1), `test_every_stage_that_computes_is_refused_before_the_freeze` (6), `test_second_lock_refuses_an_id_of_a_test_list_whatever_the_config_says` (6), `test_second_lock_details` (1); each with the reason `a round-3 manifest exists: this test of the time before the freeze no longer applies`. The tripwire wrote nothing: with both locks open, no test handed an orbit of a test list to a function that labels, prepares, predicts or integrates. No `test_run` folder was created by the tests, and the made-up manifest that one test writes was removed by it each time.

Limit: T2 and T3 are the state right after the freeze in a mirror. The tests were not run against the output of a real test run.

## 8. The registered tests in the campaign folder as it is now

Run once, 12:24:03 to 12:24:57 GMT, from the campaign folder (`logs/step7_tests_in_ROOT.log`):

- `$PY -B -m pytest $E/test_r3_pipeline.py $E/test_r3_ext.py $E/test_r3_protocol.py $E/test_r3_repair.py tests/test_catalog_round3.py -q -p no:cacheprovider`: **139 passed in 51.97 s**, none skipped, none failed.
- `$PY -B -m pytest experiments/112_round3_stats/test_r3_analyse.py -q -p no:cacheprovider`: **39 passed in 1.64 s**.

Checksums of the files as they were (leading 16 characters of the SHA-256): `PROTOCOL_ROUND3.md` b577a8dc13b51bfa, `FREEZE_FILES.txt` 50c7ad9a14d87a24, `r3_run.py` fb91dfdb348bef07, `r3_lib.py` 2c59f08160ecf1e3, `r3_analyse.py` e2e1c022a8d7b7b8, `r3_sets.py` 6278f56045aaf55d, `config_round3.json` a15989c86864e204, `config_rehearsal.json` d448d9d480e39977. Also checked without touching an orbit, with the registered config: `check_numbers` passes, the registered design of each of the six sets is accepted for phase "test", every set plans 32 neighbours per rung, the C3 file and the table of comparator NN carry their checksums, 35 of the 36 files of the freeze of protocol 1.0 equal their checksums (`PROTOCOL.md` differs, as expected), all 74 files of `r3_lib.FREEZE_FILES` exist.

## 9. Findings

Severity: blocker = the real test would stop or give a wrong result; major = a registered check or rule does not work as written; minor = wording. No blocker. "Repair (code)" names a change of a file that is still unfrozen; "repair (text)" a sentence of the protocol. Nothing was repaired here.

### TP-1 (major). A neighbour job that ends its worker process loses every unfinished job of the stage, and no later start gets them back

- **Protocol**: 7.7 "A neighbour job that ends in an error is not a result; it is run again at every start of the stage"; 8.4 "an orbit that still lacks a neighbour is then a technical failure, and the later stages go on". The text treats a failing job as the loss of that job.
- **Command** (mirror F, set C2): `R3_TRIAL_FAULT=die R3_TRIAL_FAULT_JOB='<orbit 2 of the set>|iso|r4|k1' .env/bin/python -B experiments/110_round3_test/trial_main_fault.py --config $C --set C2 --stage neighbours --workers 7 --seal 5fc3738f...10dd`, three times.
- **Output**: start 1 `"jobs": 576, "ran_now": 411, "failed": 165`; starts 2 and 3 `"ran_now": 0, "skipped_done": 411, "failed": 165`; exit 1 each time; `orbit_table.csv: complete = ['1', '0']`. With the fault at job 6 of 576: 0 records after three starts.
- **Why**: the frozen job runner `src/rfi/jobs.py` rebuilds the pool once when a process dies. Every job that was not finished at that moment is handed back as lost, and in the next attempt the job that ends its process is at the head of the queue again.
- **What it would mean in the test**: one such job, met early in a stage, turns every orbit behind it in the order of submission into a technical failure; above 10 % the set is uninformative (protocol 7.6). A job that fails once (a process ended by the system, for example) is not affected: the retry inside the same start clears it. No lost job was met in development (protocol 10.11).
- **Smallest repair (code)**: in `r3_run._run_jobs`, when `info["failed_ids"]` is not empty, hand each lost job to `jobs.run` alone (one call per job, `workers=1`) before the summary is built, so that a job that ends its process loses only itself. About 8 lines; `rfi/jobs.py` stays untouched. **Or (text)**: one sentence in 7.7 and 10.11 that a job which ends its worker process is "a crash that no rule here covers" (8.6) and how it is then handled.

### TP-2 (major). After a start in which no job finished, every later start of a job stage of that set ends in a Python traceback

- **Command** (mirror F, the folder left by the trial above with the fault at job 6; no fault any more): `T --config $C --set C2 --stage neighbours --workers 8 --seal 5fc3738f...10dd`, twice, then `--stage recheck`.
- **Output**: each time `pandas.errors.EmptyDataError: No columns to parse from file` at `r3_run.py` line 612 (`old = pd.read_csv(tf)`), exit 1, no line in `stages.jsonl`. The records are nevertheless complete after the earlier of the two starts (576 of 576; re-check 72 of 72), and tables and analysis then give the bytes of the main trial. After `rm timing.csv` the same commands end with exit 0.
- **Why**: a start that finishes no job writes `timing.csv` as one empty line; every later start reads that file after its jobs and fails. The file is never rewritten, because the failure comes before the write.
- **Smallest repair (code)**: in `_run_jobs`, read the old file only when it holds a header (`if tf.exists() and tf.stat().st_size > 1:`), one line. **Or (text)**: 8.4 says that `timing.csv` is not a result and may be removed when a job stage ends with this error, and that the removal is logged.

### TP-3 (major). The analysis script, called directly, is outside the freeze lock; the overall conclusion runs without a manifest and creates the output folder of the test

- **Protocol**: 8.2 "With the config of the test, every stage except the list stage stops unless the manifest exists, lists every file ..., and every file it lists has the listed SHA-256". 8.4 step 4: "`$PY $E/r3_analyse.py --conclude --config $C`. It stops unless the six reports carry one and the same checksum of the manifest".
- **Command 1** (mirror T: the registered config, **no manifest**, the state of the campaign folder today): `.env/bin/python -B experiments/110_round3_test/r3_analyse.py --conclude --config experiments/110_round3_test/config_round3.json`
- **Output 1**: `pattern: incomplete (A: not analysed; ...)`, `wrote .../results/110_round3_test/test_run/r3_conclusion.json and .../r3_conclusion.md`, exit 0. The folder `results/110_round3_test/test_run/` is created. In the campaign folder the same command would create that folder before the freeze; the 14 cases of section 7 assert that it does not exist.
- **Command 2** (mirror F, complete output, `r3_analyse.py` changed by one appended space): `T --config $C --set C2 --stage analyse --seal ...` is refused (`the round-3 manifest does not hold: ... differ ['experiments/110_round3_test/r3_analyse.py']`); `.env/bin/python -B $E/r3_analyse.py --config $C --set C2 --seal ...` and `... --conclude --config $C` both run and write their files, exit 0.
- **Also**: with one report missing the conclusion does not stop; it writes the pattern "incomplete". That pattern is registered (section 11), so only the sentence of 8.4 step 4 is loose.
- **Smallest repair (code)**: in `r3_analyse.main()`, when the config says phase "test", call `r3_lib.check_freeze(cfg)` before anything is read or written (the script already imports `r3_lib` in `_fixed_predictions`); about 4 lines; covers `--conclude` and the direct call for one set. **Or (text)**: 8.2 says "every stage of `r3_run.py`"; 8.4 step 4 is preceded by `shasum -a 256 -c ROUND3_FREEZE_MANIFEST.txt` (it reported 91 OK on the mirror's manifest), and says "the pattern is 'incomplete' while a report is missing".

### TP-4 (major). `r3_run.py --stage analyse` ends with exit code 0 when the analysis refused, and the earlier report stays in place

- **Protocol**: 8.4 step 3, "The analysis stage calls `$PY $E/r3_analyse.py ...`, which verifies the checksums and the seal once more ...".
- **Command** (mirror F): `T --config $C --set C2 --stage analyse --seal <the seal of set A>`; the same with the right seal after one byte of `orbit_table.csv` or of `predictions.csv` was changed.
- **Output**: the analysis prints its refusal (`REFUSED: the seal given (--seal) is not the seal ...`; `REFUSED: orbit_table.csv or share_curves.csv does not have the checksum ...`); the exit code of `r3_run.py` is 0; `stages.jsonl` gets an end line `{"stage": "analyse", ..., "info": {"ran": true, "returncode": 1}}`. The report written by an earlier analysis is still in the folder, and `--conclude` reads it.
- **Smallest repair (code)**: in `r3_run.stage_analyse`, `if rc: raise SystemExit(...)` after the call, 2 lines. **Or (text)**: 8.4 step 3 says that the stage is done only when the line `set X (design X): verdict of the set: ...` is printed. The check of the repairs (`notes/16_prefreeze_repairs.md`) met the same exit code on its own route.

### TP-5 (major). "A neighbour stage is started at most three times in all" is counted by nobody, and the stage logs do not give the count

- **Protocol**: 8.4, last paragraph; 7.7.
- **Command** (mirror F, set C2, after three starts with a job that returns status error, then tables and analyse, which reported one technical failure): `T --config $C --set C2 --stage neighbours --workers 7 --seal 5fc3738f...10dd` a fourth time, the fault gone.
- **Output**: `"ran_now": 1, "skipped_done": 575, "failed": 0, "retried_errors": 1`, exit 0; the orbit is complete, and the stage tables, run again, gives another table (`n_complete` 2 where it was 1; `orbit_table.csv` SHA-256 `ab1d29ef...` where it was `a58ee64a...`; `logs/failure_G2a_tables_after_fourth_start.log`). The pipeline does not stop a fourth start.
- **The logs**: `stage_starts.jsonl` gets a line for every start that passed `main()`'s early checks, also for one refused a moment later for a wrong seal or for missing predictions of other sets (seen in section 4), and for the resume of a killed run. `stages.jsonl` gets no line for a start that ends with exit code 1. A start without an end can therefore be a kill, a refusal or a start with failed jobs.
- **What it would mean in the test**: whether an orbit is a technical failure or a measured orbit can depend on a start that only the coordinator counts, at a time when the table of the set can already be built.
- **Smallest repair (text)**: say what counts: "a start counts when the line `[hh:mm:ss] STAGE 2 neighbour runs, set X: ... jobs` is printed; a resume after an interruption counts; the coordinator writes each such start with its time into `LOGBOOK.md` before the next; a fourth is a deviation." **Or (code)**: in a test run let `stage_neighbours` write its own line into `stage_starts.jsonl` once the guards have passed and refuse when three such lines exist for the measurement; about 10 lines. The cold read (`notes/16_prefreeze_coldread.md`) raised the same point from the text.

### TP-6 (minor). The number of worker processes is recorded for job stages that end, and nowhere else

`stage_starts.jsonl` lines hold script, stage and time. `stages.jsonl` holds `"workers"` in the end lines of neighbours, second and recheck only. `config_used.json` holds the config's `"workers": 8` whatever `--workers` was (seen in the 12-worker run of section 6). The console banner of every command names the count. **Repair (text)**: "the console output of every command is kept; its banner names the number of worker processes". **Or (code)**: add the count to the line of `r3_lib.log_start`, 2 lines.

### TP-7 (minor). Wall time for 12 workers in protocol section 9

"A run with 12 workers was never made; 8.6 to 9.0 hours is a lower bound for it." Measured here on one development set: 1.29 times the speed of 8 workers with 12, 1.20 with 10, and 13 to 17 % more CPU time with 12 (section 6). **Repair (text)**: replace the sentence by these ratios and their source, and say that the CPU hours of section 9 are those of 8 workers or fewer.

### TP-8 (minor). The stages tables and analyse run whatever the state of the neighbour stage

`--stage tables` of set A ran with no neighbour record (section 4: `"n_orbits": 3, "n_complete": 0`, exit 0) and after starts that ended with failed jobs. That is needed once three starts are used up, but nothing tells a table built too early from a final one, and protocol 8.6 counts "a stage repeated with a different result" as a deviation. **Repair (text)**: 8.4 step 3 says that tables are built once per set, after the neighbour stage ended with exit code 0 or after its third counted start, and that the SHA-256 of `orbit_table.csv` printed by the stage is logged.

### TP-9 (minor). A manifest line without two spaces ends every stage in a Python traceback

A comment line at the head of the manifest: `ValueError: dictionary update sequence element #0 has length 1; 2 is required` from `r3_lib.check_freeze`. The command of 8.3 writes no such line (91 lines, all accepted). **Repair (text)**: 8.3 says that the manifest holds these lines and nothing else.

### TP-10 (minor). Words in the output of a test run

Every report and the overall conclusion of the trial, written with phase "test", carry in their head `r3_analyse 2.1 (development phase; binding once listed in the round-3 manifest)` (`r3_analyse.VERSION`). After the freeze that reads as if the report were a development report. Also: `1 in-scope orbits scored`. **Repair (code, wording only)**: a version string without the phase.

### TP-11 (minor). "Rewrites nothing" (protocol 8.4 step 2)

A second start of stage 1 leaves the 36 result files of the six folders unchanged (section 3). It rewrites `config_used.json` and adds a line to each of the two stage logs. From the code, not met in the trial: rows with an error status in `labels.jsonl`, `prep.jsonl` and `predict.jsonl` are dropped and computed again at every start. **Repair (text)**: "rewrites none of the three fixed files".

### TP-12 (minor, observation). No checksum covers the neighbour records

A file of neighbour records changed by hand after the runs is accepted by tables and analysis without notice (section 4; the one field changed in the trial did not alter the table, another could). The protocol does not claim otherwise, and the independent recomputation of step 5 reads the same file. **Suggestion (procedure, no code)**: at the end of each job stage the coordinator logs the SHA-256 of `neighbours.jsonl`, `neighbours_long.jsonl` and `recheck_tol.jsonl`.

### TP-13 (minor, from reading the code; not run). After the freeze, a file under `results/` outside `results/110_round3_test/` that names a test orbit stops a new start of stage 1 of A, D and set C2, and fails registered tests

`r3_sets.build_set` reruns the search for candidate ids over `results/` at every start of stage 1 of A (`build_A`: "the rerun of the exclusion logic changed the candidate list of set A") and of D and set C2 (`check_candidates_not_named`: "candidates of ... are named in result files"); the registered tests rerun it too. Protocol 8.4 steps 5 and 6 do not say where the independent recomputation and the report may write ids. **Repair (text)**: "files that name orbits of a test set are written under `results/110_round3_test/` only".

### Checked and found as written

Refusal without a manifest; `--manifest-sha256` missing or wrong; `--stage all` and its default; `--seal` missing or wrong at every later stage; the predictions of all six sets before any neighbour run or re-check; stage 1 again rewrites none of the fixed files and prints so; one changed byte in `predictions.csv`, `selection.json`, a preparation row, a Part 1 or Part 2 file of the manifest; one manifest per run folder; one manifest checksum over the six reports; a lost job in stage 1 stops it without a selection and the next start gives the same seal; an interrupted neighbour stage resumes with the same command and gives the same records; an error line is dropped and run again; the seal can be recomputed with `shasum`; the manifest command of 8.3 gives 91 lines that `check_freeze` and `shasum -c` both accept; the worker limit of 12; the 14 skipping test cases.

## 10. What the trial did not exercise

- **Stage 1 on the lists of the real test sets.** The kinds `opened_family_stratified` (set A: the rebuilt list of 223 orbits), `candidate_walk` (D, set C2: the id search, pools of 176 and 240) and `generated_walk` (L, H, U: the generator modules and the stored lists of H and U) were not run through stage 1. The wrapper passed over exactly the lines of `build_set` that choose among them. Those branches run in the list stage (`--stage sets`) and in the registered tests, where nothing is computed on an orbit.
- **The real config.** The trial config has the registered blocks for label, scope, candidates, strata and re-check, and development sets with their own ladders (9, 9, 9, 13, 22, 22 rungs against 9, 8, 9, 17, 22, 25) and quotas of 1 to 5 orbits. Checked with the registered config without an orbit: section 8.
- **Size.** 13,700 neighbour jobs against about 287,000 and their re-check; no stage longer than 5 minutes; the progress lines (`log_every` 1,000), memory and disk use of a stage of 60,000 jobs were not seen.
- **Verdicts.** Every trial set is "uninformative" by its size, so the bars and the sentences "met", "level only" and "not met" were not printed under phase "test". The second measurement of U ran for 2 orbits, not 12.
- **Protocol 8.4 steps 5 and 6** (independent recomputation, report, registry) and the list stage of 8.1 step 1.
- **The campaign folder itself.** The mirror's manifest pins the trial config, not the registered one; the mirror reads most files through links; the guard module `src/rfi_r3` resolves its own folder to the campaign folder. The registered tests were run with a manifest in a mirror only.
- **A quiet machine for the main trial.** Another agent's processes ran beside it; only the four runs of section 6 had the machine nearly to themselves.
- **Faults that were made, not met.** The three failing jobs of section 4 were made by a wrapper. Whether a real neighbour job can end its worker process is not known.

## 11. What was read and written

Read: `LOGBOOK.md` entries 16 to 18; `PROTOCOL_ROUND3.md` sections 6.1, 7.6, 7.7, 8, 9, 10.11, 11 in full and the rest by search; `experiments/110_round3_test/README.md` section 13; `notes/15_round3_review_response.md` (table of findings); the code of `r3_run.py`, `r3_lib.py`, `r3_workers.py`, the guards of `r3_analyse.py`, `r3_sets.py` and `r3_tables.py`, `src/rfi/jobs.py`, `src/rfi_r3/catalog_round3.py`; the two configs; the test files where they depend on the manifest; the rehearsal on record. Computed on: the 28 development orbits that stage 1 of the six rehearsal sets labels and prepares (23 of them measured), in scratch mirrors only. Of test orbits: ids only, through the pipeline's own guards (the candidate files of A, D and set C2 searched as text for id strings, to refuse them) and through the registered tests; none printed, none stored. Family `hpro114`: nothing computed, stored or printed; its stored list was hashed with `shasum` for the manifests of the mirrors; the registered tests, run once in the campaign folder and five times in mirror T, make the pipeline's id search read the files under `results/114_unseen_family/prograde/` as text for ids of the catalogue families (there are none), and one registered case lets the generator check and count its stored list.

Written in the campaign folder: this note; `notes/16_support_testpath/` (its `README.md`, 17 scripts, the trial config, 33 logs); one row of `results/registry.csv`. The registered test `test_manifest_that_holds_opens_the_door` wrote and removed its made-up manifest under `results/110_round3_test/dev_checks/` during the run of section 8, as it does at every run. The scratch folder, with the three mirrors and their manifests, was deleted.

## 12. Departures from the rules given to this check

- **Worker processes.** The general limit was 8. The step of section 6 asks for 10 and 12, and they were used for that step only (about 3 minutes in all). While the main trial ran with 8 workers, single short commands that were expected to be refused were run beside it (section 4, one changed byte), each with `--workers 1`; none started a job.
- **The folder of the blind family.** The rule was to open no file under `results/114_unseen_family/prograde/`. The registered tests, which this check was asked to run, make the pipeline's id search read every file under `results/` as text, that folder included, and keep id strings of the catalogue families only; one registered case lets the generator check and count its stored list. This happened once in the campaign folder and five times in mirror T. Nothing of the family was computed, stored or printed.
- **The interpreter.** The system `python3` was used three times to edit this agent's own scratch scripts (text replacement). Every run of the pipeline, of the tests and of the helper scripts used `.env/bin/python -B`.
- **Kept logs.** A few words of this agent's own headings were changed in two kept logs after the runs (`notes/16_support_testpath/README.md` says which).

No manifest and no `test_run` folder was written in the campaign folder; `RFI_UNSEAL_LOCKBOX` was never set; no file under a `sealed/` folder was opened; no loader was run as a program; no git command was run; no `__pycache__` folder was created under the campaign folder.

## 13. The weakest point of this note

The trial shows that the machinery of a test run works on development sets that pass through one bypassed door; it does not show that stage 1 of the six real sets runs to its end. A fault in the walk over fresh candidates, in the rebuilt list of set A or in a generator's stored list would be met only after the freeze, and the list stage and the registered tests are the only cover for it. Second: every fault of section 4 was made by hand, so TP-1 and TP-2 describe what the pipeline does if such a fault occurs, not how likely it is.
