# Support files of `notes/16_prefreeze_testpath.md`

**DEVELOPMENT PHASE. Written 26 December 2026, before the freeze of round 3, by an AI research agent (label "prefreeze-testpath"). Nothing in this folder is a test result, and nothing here writes a manifest or an output folder in the campaign folder.** Everything ran in scratch copies ("mirrors") of the campaign folder, on development orbits (orbits measured before the freeze) only. The mirrors, their manifests and their output folders were deleted at the end.

**Read this before any log.** The logs show lines such as `ROUND 3 TEST RUN (frozen files checked against ROUND3_FREEZE_MANIFEST.txt)` and `set U (design U): verdict of the set: uninformative`. They come from a trial config of phase "test" whose six sets are the six DEVELOPMENT sets of `experiments/110_round3_test/config_rehearsal.json` under the names A, D, C2, L, H, U (`dev_opened`, `dev_R3`, `dev_R4`, `dev_L`, `dev_H`, `dev_U`). "Set U" of a log is the rehearsal set `dev_U`: development orbits of the retrograde family `hier114`. No orbit of a test set and no orbit of the blind family `hpro114` was computed on. The manifest named in the logs was a scratch file inside a mirror.

## How the trial was made

Terms: the *manifest* is the file `ROUND3_FREEZE_MANIFEST.txt` that the coordinator writes at the freeze (one line per file with its SHA-256, a checksum); a *mirror* is a folder built by `build_mirror.py`; `T` in the logs is the wrapper `trial_main.py`.

```
S=<an empty scratch folder>; R=<the campaign folder>; mkdir $S/support; cp *.py *.sh $S/support/
export PYTHONDONTWRITEBYTECODE=1; unset RFI_UNSEAL_LOCKBOX
$R/.env/bin/python -B $S/support/build_mirror.py $R $S/mirrorX trial      # the main trial
sh $S/support/make_manifest.sh $S/mirrorX                                 # the command of protocol 8.3, inside the mirror
cd $S/mirrorX; . ../support/env.sh
for s in A D C2 L H U; do T --config $C --set $s --stage predict --workers 8 --manifest-sha256 $M; done > $S/logs/trial_step1_predict.log
zsh $S/support/trial_step2.sh $S/mirrorX $S/logs/trial_step1_predict.log 8                       # protocol 8.4 steps 2 to 4
$R/.env/bin/python -B $S/support/compare_with_rehearsal.py $S/mirrorX/results/110_round3_test/test_run $R/results/110_round3_test/rehearsal_dev_v3
```

Mirror F (failure paths, worker counts) is a second mirror of kind `trial` with `trial_main_fault.py` copied beside `r3_run.py`, and with a copy of the output folders of mirror X as they were after stage 1 (`$S/snapshot_after_predict`) or at the end (`$S/final_test_run_mainX`). Mirror T is a mirror of kind `tests`. The scripts name these folders as they were in the session; the mirror paths in `env.sh`, `flip_byte.py` and `run_tests_in_mirror.sh` are checked against the name `scratchpad/prefreeze-testpath/mirror*`, so a repeat in another place needs that name or an edit of those checks.

## Files

| File | What it is |
|---|---|
| `build_mirror.py` | builds a mirror: copies of `experiments/110_round3_test`, `experiments/112_round3_stats`, `tests`, `pytest.ini`; real folders for `results/`, `results/110_round3_test/`, its `dev_checks/` and `sets/`; links for everything else. Kind `trial` replaces the mirror's `config_round3.json` by the trial config; kind `tests` changes nothing |
| `config_TRIAL_development_sets.json` | the trial config as it was in mirrors X and F (SHA-256 `4a876e58b4fe...`); NOT the registered config |
| `make_manifest.sh` | the command of `PROTOCOL_ROUND3.md` section 8.3, character for character; refuses to run in the campaign folder |
| `env.sh` | the settings of protocol 8.4 for a shell inside a mirror; defines `T` and `run` |
| `trial_main.py` | the wrapper: hands its command line to `r3_run.main()`; bypasses the one refusal `a development set in a config of phase 'test'`; refuses to run in the campaign folder or with a set that is not a development set |
| `trial_main_fault.py` | the wrapper with one job made to fail (switches `R3_TRIAL_FAULT`, `R3_TRIAL_FAULT_JOB`, `R3_TRIAL_FAULT_PREDICT`) |
| `trial_step2.sh` | protocol 8.4 steps 2 to 4 for the six sets |
| `compare_with_rehearsal.py` | output folders of a trial against the rehearsal on record |
| `failure_G1_tamper.sh`, `flip_byte.py` | one changed byte in a prediction file, a selection, a preparation row, a file on the manifest; a wrong seal; a rewritten manifest |
| `failure_G2_faults.sh` | a neighbour job that fails in three ways, three starts each |
| `failure_G3_interrupt.sh` | a neighbour stage ended with SIGKILL and resumed |
| `failure_G4_final_state.sh` | the analysis and the overall conclusion on changed files |
| `failure_G5_stage1_lost_job.sh` | a lost job in stage 1 |
| `failure_G6_empty_timing.sh` | the starts that follow a start in which no job finished |
| `worker_count.sh` | one set from an empty folder with 8, 10, 12 and 8 worker processes |
| `run_tests_in_mirror.sh`, `conftest_tripwire.py` | the registered test commands in a mirror in three states of the manifest; the tripwire raises when an id of a test list reaches a function that computes |
| `logs/` | console output; every file begins with a line that says DEVELOPMENT PHASE |

## Logs

| Log | Section of the note |
|---|---|
| `step7_tests_in_ROOT.log` | 8: the registered tests in the campaign folder |
| `failure_paths_before_predict.log`, `trial_step1_predict.log`, `trial_step1b_predict_second_start.log`, `sha_after_*.txt`, `mtime_after_*.txt` | 3 and 4: refusals before any prediction; stage 1; stage 1 again |
| `trial_step2_run.log` | 3: neighbours, second, recheck, tables, analyse, conclusion |
| `compare_trial_with_rehearsal.json` | 5 |
| `failure_G1_tamper.log` to `failure_G6_empty_timing.log`, `failure_G2a_tables_after_fourth_start.log`, `guard_by_id_prefix.log` | 4 and 9 |
| `worker_count.log`, `worker_count_compare.log`, `compare_run*_with_rehearsal.json` | 6 |
| `tests_in_mirror_summary.log`, `tests_T0_*.log` to `tests_T3_*.log` | 7 |

## Two things a reader should know

- After the runs a few words of comments and of printed headings were changed in the kept scripts, and in the lines that those headings left in two logs (`failure_G2_faults.log`, `failure_G4_final_state.log`); a block of `compare_with_rehearsal.py` that never produced output was removed, and the kept script was run again on one folder and gave the same report. `run_tests_in_mirror.sh` lost one line that did nothing. No command, check or number changed.
- `config_TRIAL_development_sets.json` holds the ids of development orbits of the catalogue families (those of `config_rehearsal.json`). `logs/guard_by_id_prefix.log` holds four made-up ids with the prefix of a test list (no such orbits exist). No file of this folder holds an id of a test orbit.
