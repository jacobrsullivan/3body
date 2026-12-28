# Experiment 137, the run stages: README section

*Written 27 December 2026 by an AI research agent (task label `stages`) for the coordinator. DEVELOPMENT PHASE of round 4. This file is not the protocol and not a result. Not reviewed. It is a file of its own beside `README_analysis.md`, so that the two halves of the pipeline could be written without a collision; the coordinator may join the two. Paths are relative to the campaign folder.*

**Note of the task `rehearsal`, 27 December 2026, after `LOGBOOK.md` entry 28.** `README.md` of this folder is the complete description of the pipeline now; this file is kept as the stages agent's account of its readings (section 7) and of its own rehearsal. The four modules of this half were not changed after this file was written. What no longer holds:
- Section 6 describes the rehearsal that the stages agent ran from 16:52 to 17:36 GMT. Its folder was set aside (outside the campaign folder, in the scratch folder of the task `rehearsal`), and `results/137_round4_test/rehearsal_dev/` now holds the rehearsal that `README.md` section 5 describes, run with the joined code and the config as it stands. The figures of section 6 are those of the earlier run.
- The ceiling of the cost rule is 240 CPU hours (entry 28, decision 1); the config was changed, the code was not. The projection of 54.0 CPU hours "against the ceiling of 200" in section 6 was formed with the earlier config.
- Section 7, point 5 (a null ladder of N2 or N3): the lock now gives such a set the pilot ladder of 24 rungs (PL-59); the config then holds that ladder with `ladder.source = "config"` (`INTERFACE.md` section 10, point 6). The refusal of a null ladder stands.
- Three files were added to the folder: `rehearse_guards.py`, `rehearse_made_up.py`, `test_r4_join.py`.

**Note of the task `pipeline-repair`, 27 December 2026, after `LOGBOOK.md` entries 29 and 30 and three adversarial reviews.** `README.md` is the description that holds. Three of the four modules of this half were changed in the repair (`r4_lib.py`, `r4_run.py`, `r4_tables.py`; `r4_workers.py` was not), and `r4_drive.sh`. What no longer holds here; `README.md` section 7 says what replaced each:
- The freeze guard takes the config in use: a test run refuses every config but `experiments/137_round4_test/config_round4.json` with the checksum of the manifest.
- `r4_lib.FREEZE_FILES` holds the four analysis modules, the files of simulation S3, `PROTOCOL_ROUND4.md` and `ROUND4_FREEZE_NOTES.md`; `PROPOSED_LATER` is empty. The manifest holds checksum lines only.
- A test config must hold the figures of simulations S1, S2, S5, the fixed readings, and a criterion text in a form of lock section 6 when the gate is not met.
- The horizon stages read `mu`, `P_R`, `P_V` and `turns_band` from the sealed `predictions.csv`; stage `predict` and stage `seal` refuse beside any neighbour record without a seal; the rehearsal guard resolves paths; the driver does not start a job stage a fourth time.
- Section 7, point 1 (which label decides) is closed as far as the stored labels go: `README.md` section 10.

**Note of the task `sentence-fix`, 27 December 2026, after `LOGBOOK.md` entry 33.** No module of this half was changed. Corrected in this file: the checksum of the anchor of the stages agent's rehearsal in section 6, which is registered nowhere, is cut to 12 digits; "Which text holds" names entries 29 to 33. What no longer holds here; `README.md` says what replaced each:
- The table of guards in section 4 and every sentence that takes `check_test_config` for the pre-freeze check of the filled config: that function does not look at the ladder checksums and checks the entries that only the analysis reads for presence and not for use. The pre-freeze check is `experiments/139_round4_freeze/prefreeze_config_check.py` (`README.md` step 3.1.2 and section 11).
- The order of commands of a test run: `README.md` section 3.2 holds, with the procedure of entry 33, decision 16 (the state of every set as the first command after the freeze; `shasum -a 256 -c` of the manifest before each start; the hand check of the label columns after step 1; the registering line forms; step 2 by hand).
- The analysis stages of the rehearsal of `README.md` section 5 were run again at 22:26 and 22:40 GMT after `r4_sentences.py` was changed (`README.md` section 7.3); no run stage was repeated.

**Which text holds.** The registered lock (SHA-256 beginning `dfea75e3eefc`, `LOGBOOK.md` entry 29) with entries 29 to 33, then `notes/19_round4_design.md`, then `INTERFACE.md`. Section 9 below says which files of the lock this half was first read against. Nothing in this folder is frozen. The code has been run on development orbits and on made-up tables only. No list, label file or pilot file of a round-4 test family was opened in building or running it.

## 1. Files of this half

| File | Content |
|---|---|
| `r4_lib.py` | Guards (freeze, blind, rehearsal, one config and anchor per folder), the plan in force (`effective_plan`), ladders, the seal of a set, the anchor, the chain, stage logs, CSV and JSON writers. `FREEZE_FILES` is a proposal (section 8). |
| `r4_workers.py` | One call per orbit or per neighbour: the frozen label and preparation workers with the added fields; `predict_work` (scope, K and m, `r4_rule.predict`, level shifts, strata); `neighbour_work` (the frozen worker of round 3 on the frozen keys of the job); `run_state_no_spectra` and `long_work` (the long runs). |
| `r4_run.py` | The command line and every stage. |
| `r4_tables.py` | `orbit_table.csv`, `share_curves.csv`, `tables_meta.json`; the rung plan; the three horizon tables. |
| `r4_drive.sh` | Driver after the model of the round-3 driver: `step1`, `step2`, `step3`. |
| `test_r4_stages.py` | 73 tests: guards and their refusals, pure rules on made-up inputs, a miniature rehearsal and a trial of the test path on development orbits. |
| `results/137_round4_test/rehearsal_dev/` | The rehearsal on record (section 6). |

Frozen code is imported and never edited: `src/rfi` (sampler, run function, radius function, job runner), `experiments/080_lockbox/run_regular_test.py` (labeller A, preparation), `experiments/100_label_repair/label_v2.py`, and of round 3 `r3_predict.py` (`primitive`, `scope_flags`, `level_shift_at`) and `r3_workers.py` (`neighbour_work`) with what they import. The analysis modules are not imported, and they import nothing from this half.

## 2. How to run

From the campaign folder:

```
export PYTHONDONTWRITEBYTECODE=1; unset RFI_UNSEAL_LOCKBOX
PY=.env/bin/python; E=experiments/137_round4_test
```

**Tests** (about one minute with three worker processes; they write into pytest's temporary folder only):

```
$PY -B -m pytest $E/test_r4_stages.py -q -p no:cacheprovider
```

Seventeen cases belong to the time before the freeze (every stage of a test run is refused while no manifest exists; the workers refuse an id of a round-4 list). They skip themselves once `ROUND4_FREEZE_MANIFEST.txt` exists.

**One stage:**

```
$PY -B $E/r4_run.py --config C --stage <stage> [--set S] [--workers n] [--manifest-sha256 M] [--anchor A]
```

Without `--set` a stage of a set is run for every set in the order `order_of_sets`. The stages `anchor`, `cost` and `conclude` belong to the run and take no `--set`. A test run needs `--manifest-sha256` at every stage. Every stage after `anchor` needs `--anchor` in both phases.

**The rehearsal** (config `config_rehearsal.json`; writes under `results/137_round4_test/rehearsal_dev/` only):

```
zsh $E/r4_drive.sh $E/config_rehearsal.json step1 5     # standins, predict, second_code, seal per set; anchor
zsh $E/r4_drive.sh $E/config_rehearsal.json step2 5     # neighbours, recheck, tables; horizon_plan; cost; long, recheck_long, horizon_tables
zsh $E/r4_drive.sh $E/config_rehearsal.json step3 5     # analyse per set; conclude
```

The same, stage by stage (`A` is the SHA-256 of `rehearsal_dev/seals_anchor.json`, which stage `anchor` prints):

```
C=$E/config_rehearsal.json
for st in standins predict second_code seal; do $PY -B $E/r4_run.py --config $C --stage $st --workers 5; done
$PY -B $E/r4_run.py --config $C --stage anchor
for st in neighbours recheck tables horizon_plan; do $PY -B $E/r4_run.py --config $C --stage $st --workers 5 --anchor $A; done
$PY -B $E/r4_run.py --config $C --stage cost --anchor $A
for st in long recheck_long horizon_tables analyse; do $PY -B $E/r4_run.py --config $C --stage $st --workers 5 --anchor $A; done
$PY -B $E/r4_run.py --config $C --stage conclude --anchor $A
```

To repeat the rehearsal from nothing, move `results/137_round4_test/rehearsal_dev/` away first: a folder started under one config or anchor refuses another, and a sealed folder is never overwritten.

**The test run, after the freeze** (not run; every command is refused until the manifest holds and its SHA-256 stands in `LOGBOOK.md`). `M` is the SHA-256 of `ROUND4_FREEZE_MANIFEST.txt` as it stands in `LOGBOOK.md`; `W` is the number of worker processes (1 to 10 by the config; the second code uses at most 3).

```
C=$E/config_round4.json
# stage 1 of every set, in the order K, U4, N2, N3, N1, before any neighbour run of any set
for s in K U4 N2 N3 N1; do
  nice -n 5 $PY -B $E/r4_run.py --config $C --set $s --stage predict     --workers $W --manifest-sha256 $M
  nice -n 5 $PY -B $E/r4_run.py --config $C --set $s --stage second_code --workers 3  --manifest-sha256 $M
  nice -n 5 $PY -B $E/r4_run.py --config $C --set $s --stage seal                     --manifest-sha256 $M
done
nice -n 5 $PY -B $E/r4_run.py --config $C --stage anchor --manifest-sha256 $M
# THE COORDINATOR WRITES THE SEALS AND THE SHA-256 OF seals_anchor.json INTO LOGBOOK.md. A = that SHA-256.
for s in K U4 N2 N3 N1; do
  nice -n 5 $PY -B $E/r4_run.py --config $C --set $s --stage neighbours --workers $W --manifest-sha256 $M --anchor $A
  nice -n 5 $PY -B $E/r4_run.py --config $C --set $s --stage recheck    --workers $W --manifest-sha256 $M --anchor $A
  $PY -B $E/r4_run.py --config $C --set $s --stage tables --manifest-sha256 $M --anchor $A
done
for s in N2 N3 N1; do $PY -B $E/r4_run.py --config $C --set $s --stage horizon_plan --manifest-sha256 $M --anchor $A; done
$PY -B $E/r4_run.py --config $C --stage cost --manifest-sha256 $M --anchor $A          # the second decision point
for s in N2 N3 N1; do
  nice -n 5 $PY -B $E/r4_run.py --config $C --set $s --stage long           --workers $W --manifest-sha256 $M --anchor $A
  nice -n 5 $PY -B $E/r4_run.py --config $C --set $s --stage recheck_long   --workers $W --manifest-sha256 $M --anchor $A
  $PY -B $E/r4_run.py --config $C --set $s --stage horizon_tables --manifest-sha256 $M --anchor $A
done
for s in K U4 N2 N3 N1; do $PY -B $E/r4_run.py --config $C --set $s --stage analyse --manifest-sha256 $M --anchor $A; done
$PY -B $E/r4_run.py --config $C --stage conclude --manifest-sha256 $M --anchor $A
```

With the driver: `R4_MANIFEST_SHA256=$M zsh $E/r4_drive.sh $C step1 $W`; then the coordinator logs the seals and the anchor and writes the checksum of the anchor into `results/137_round4_test/test_run/_drive/anchor.txt`; then `step2` and `step3`. The driver stops at the first stage that ends with another exit code than 0, notes every start in `_drive/runlog.tsv`, and keeps the console output of every start under `_drive/console/`.

**Starts, ends, resumes.** Every start of a stage writes one line into `stage_starts.jsonl` and every end one line into `stages.jsonl` of the set (stages of the run, and stages of a set that is not run: the same two files in the output root). A start that a guard refuses before the folder of the set is opened writes no line. A job stage (`neighbours`, `recheck`, `long`, `recheck_long`) resumes with the same command: finished records are kept, records with the status "error" are dropped and run again. A start that ends with a job lost, with the status "error" or without its linear excursion ends with exit code 1 and the mark `ended_with_jobs_in_error`; the stage is over after one start without that mark or three with it, and a test run refuses a fourth such start. A stage is refused until the stages before it are over for the set: `recheck` after `neighbours`; `tables` and `horizon_plan` after both; `long` after the plan and `cost_after_main.json`; `recheck_long` after `long`; `horizon_tables` after both. Every end of a job stage appends the SHA-256 of its record file to `chain.jsonl` in the output root.

**A sealed prediction is never computed again.** When `predictions.sha256` exists, `predict` and `second_code` run no job. `predict` assembles the selection and the input of the second code from the stored rows and stops if they differ from the sealed files. `seal` assembles `predictions.csv` and the nine checksums and stops if they differ. Nothing is rewritten.

**A set that is not run** (the gate of N1 not met; U4 under cut 2) gets `<set>/not_run.json` and no other file; every stage of it ends with exit code 0, and the anchor lists it.

## 3. Guards in the code

| Guard | Where | What it refuses |
|---|---|---|
| Freeze | `r4_lib.check_freeze`, `freeze_state` | With phase `test`: every stage unless `ROUND4_FREEZE_MANIFEST.txt` exists, every line has the form `<SHA-256><two spaces><path>`, every file of `FREEZE_FILES` is listed, every listed file has its SHA-256 now, the manifest has the SHA-256 given with `--manifest-sha256`, and that SHA-256 stands in `LOGBOOK.md`. |
| Blind, paths | `r4_lib.refuse_blind_path` | Opening a file under `results/131_round4_families/`, `results/133_round4_pilot/pilot/` or `results/130_round4_design/families/` unless the freeze holds. Called before the list file, the label file, the ladder file of the pilot, every reuse file and every stand-in source is opened. |
| Blind, ids | `r4_lib.refuse_r4_ids`, `worker_guard` | Computing anything for an id that begins `r4n1`, `r4n2`, `r4n3`, `r4k`, `r4u4` unless the freeze holds: in the parent process before every batch of jobs, and again inside every worker. |
| Rehearsal | `r4_lib.check_rehearsal` | A rehearsal config whose lists are not development stand-ins from `results/110_round3_test/test_run/`, whose output root is not the rehearsal root, whose ladder comes from a pilot file, or whose sets name a blind folder or a round-4 id. |
| Test config | `r4_lib.check_test_config` | A test config with rehearsal entries (reuse, stand-in labels, stand-in hierarchy flag), with a T3 band and a withdrawal that are both not entered, or with the gate of N1 not entered. |
| Seal | `r4_lib.check_seal` | Every stage from `neighbours` on, the tables and the cost stage unless `predictions.sha256` holds its nine lines and they equal the files; in a test run also unless lines 7 to 9 are the checksums of the manifest and the seal stands in `LOGBOOK.md`. |
| Anchor | `r4_lib.check_anchor`, `check_set_in_anchor` | Every stage after `anchor` unless `seals_anchor.json` has the SHA-256 given with `--anchor`, names this config and manifest, holds the seal of the set, and in a test run its SHA-256 stands in `LOGBOOK.md`. A neighbour stage also compares the seal of every other set with the anchor. |
| One folder, one run | `r4_lib.open_run_folder` | A folder started under another config, manifest or anchor. |
| Sealed data | import of `r4_lib` | `RFI_UNSEAL_LOCKBOX` set: the module stops. No catalogue is loaded by this half. |

`test_r4_stages.py` shows each refusal, with made-up configs, a made-up manifest and logbook in a temporary folder, and made-up job dictionaries that hold no orbit. Not exercised: the guard on `RFI_UNSEAL_LOCKBOX` (the tests never set the variable).

**One rehearsal-only relaxation.** On 27 December the three rule files were still being amended by other tasks. In a rehearsal a stage goes on with a printed note when nothing but lines 7 to 9 of a seal (the three rule files) differs from the files; a test run refuses. `seal` itself refuses in both phases when a prediction row was computed with another `r4_rule.py`, or `second_code.csv` with another `r4second.py`, than the file that stands there.

## 4. Stage 1 in detail

- **Candidates.** Test run: `r4f_lists.served_checked(key, "test", sha256, labels_sha256)` serves the used records; the candidates block of the same list file gives the draw order and the states. A candidate "not built", and a built candidate that the stored label rows do not serve, is counted from the list and nothing is computed for it. Rehearsal: the stand-in list of stage `standins`.
- **Walk.** In pools of 32 candidates, then 16 more at a time; the pool sizes are fixed numbers so that `selection.json` does not depend on the number of workers. `walk_stop` is the function of round 3 on roles. A search limit counts candidates of the candidates block, the ones that are not built included. Rows of candidates beyond the stop can exist in `predict.jsonl`; they are counted in `selection.json` and are in no other file.
- **Per served record:** labeller A on the stored record (`labels.jsonl`); the frozen preparation (`prep.jsonl`), with the hierarchy flag of N2 and the closest pair where a set asks; then `predict_work`.
- **Verdict.** The label that the frozen preparation computes for the state it uses, as `PROTOCOL_ROUND3.md` section 4 words condition 1 of the scope. The label of the stored record is carried beside it (`verdict_record`, `margin_record`, `verdict_record_differs`).
- **Closure.** A served record whose state misses the bound 1e-12 in the stage's own preparation goes to the group `not_closed`; nothing is predicted for it, and it is counted.
- **K and m:** `r3_predict.primitive` (the three calculations of round 3). When they disagree, K and m are null in the row and `r4_rule.predict(orb, twist, None, None)` is called; the library abstains under case 3 and returns rho_S2.
- **Library:** `r4_rule.predict(orb, twist, K, m)` once per linearly stable orbit with twist status "ok"; its seed-1 and seed-2 radii go into the row. A linearly unstable orbit gets `not_regular` with every radius column 0 and no library call. An abstention is a row with `prediction_kind = abstain` and the library's reason. An error raised anywhere in `predict_work` gives a row with the status "error": the candidate goes to the group `predict_failed`, the walk takes the next one, and `for_the_sentences.predict_failed_not_linearly_unstable` counts it unless labeller A found the state linearly unstable.
- **Second code:** the command of the config as a separate process on `second_input.jsonl` (the selected linearly stable orbits with twist status "ok", in selection order), with `--no-timing`; `second_code.log` holds the command, the checksums of the input and of `r4second.py`, its version string, and the CPU seconds of the process and its workers.
- **Seal:** the nine lines of `INTERFACE.md` section 4.

## 5. CPU seconds of stage 1 per orbit

Measured in the rehearsal on record (27 December 2026; 5 worker processes, the second code with 3; the machine was shared with other tasks, load average 8 to 28 during the run). CPU seconds per orbit, from the fields of the rows (`cpu_seconds` of the label row, `cpu_prep`, the parts of `cpu_predict`) and, for the second code, from the CPU time of the child process and its workers divided by its rows:

| Stand-in | Orbits prepared | Label (stored record) | Preparation | mu | K and m | Library | Level shifts | Orbits with a library call | Second code | Orbits in the second code |
|---|---|---|---|---|---|---|---|---|---|---|
| Kdev | 48 | 0.013 | 0.35 | 0.055 | 0.007 | 3.68 | 0.04 | 32 | 4.72 | 32 |
| U4dev | 80 | 0.016 | 0.43 | 0.069 | 0.008 | 4.03 | 0.13 | 64 | 5.46 | 32 |
| N2dev | 65 | 0.017 | 0.50 | 0.075 | 0.008 | 4.60 | 0.14 | 64 | 5.65 | 64 |
| N3dev | 80 | 0.017 | 0.45 | 0.073 | 0.008 | 4.13 | 0.13 | 64 | 5.42 | 64 |
| N1dev | 128 | 0.031 | 0.97 | 0.083 | 0.020 | 4.50 | 0.08 | 128 | 5.60 | 64 |
| all five | 401 | 0.021 | 0.61 | 0.074 | 0.012 | 4.29 | 0.11 | 352 | 5.44 | 256 |

- **Preparation** is the frozen worker in all: closure, label of the state used, twist, scales. **Library** is one call of `r4_rule.predict`, which forms the seed-1 and the seed-2 cloud. **Second code** forms three clouds per orbit (seed 1, seed 2, its own directions). The hierarchy flag is a made-up label in the rehearsal and the closest pair cost less than 0.001 CPU seconds per orbit; the cost of `n2_hierarchy.hierarchy` was not measured.
- In all: label 8, preparation 244, mu 29, K and m 4, library 1,510, level shifts 38, second code 1,393 CPU seconds; **0.90 CPU hours** for stage 1 of the five stand-ins, 16 minutes of wall time.
- The same stage on a busier machine (the first pass of the rehearsal, load average 12 to 98): library 4.1 to 5.0 and second code 6.3 to 6.7 CPU seconds per orbit. On tiny sets on a quieter machine: library 3.2 to 4.3, second code 4.9 to 5.6.
- Not measured: any orbit of a round-4 family. The lock books 5 CPU hours for stage 1 and the second code of the test.

## 6. The rehearsal on record

`results/137_round4_test/rehearsal_dev/`, run once from an empty folder through `r4_drive.sh` (steps 1, 2 and 3) on 27 December 2026, 16:52 to 17:36 GMT by the machine clock, with 5 worker processes. Config `config_rehearsal.json`, SHA-256 `04660779...`; anchor, SHA-256 beginning `877935b4ab93` (the anchor of a rehearsal, registered nowhere; cut to 12 digits by the task `sentence-fix`). Every stage of every set ended with exit code 0 at its first start. An earlier pass of step 1, made while two columns were still being added, lies outside the campaign folder and is not the record.

| Stand-in (plays; round-3 set) | Candidates walked | Selected: deciding + linearly unstable (+ hierarchical in scope) | Rungs | Main records; re-check records | Seal |
|---|---|---|---|---|---|
| Kdev (K; L) | 48 of 80 | 32 + 8 | 17 | 21,760; 2,720 | `5de23fc0...` |
| U4dev (U4; U) | 72 of 80 | 32 + 8 | 25 | 32,000; 4,000 | `9982e3a7...` |
| N2dev (N2; H) | 65 of 65, the list ended first | 53 + 1 + 11 | 22 | 45,760; 5,720 | `3230c6c3...` |
| N3dev (N3; U) | 80 of 80 | 64 + 16 | 25 | 64,000; 8,000 | `63789bb3...` |
| N1dev (N1; D) | 128 of 128 | 64 + 0 | 8 | 16,384; 2,048 | `18fb59e0...` |

**What it showed.**

- **Stage 1.** 401 orbits went through labeller A and the frozen preparation, 352 through the library, 256 through the second code. No preparation and no prediction failed; no form abstained; K = 1 on every orbit of four stand-ins and K = 3 on every orbit of N1dev; the three calculations of K and m agreed on every orbit. The second code gave a radius for 256 of 256 orbits; the largest difference to the library was 2.5e-12 (no orbit beyond T_text). The seed-2 radius of form R differed from the seed-1 radius by 0.48 % at most on the deciding orbits. On Kdev the cap is the smaller radius of form R on 18 of 32 deciding orbits and the two forms are one number on 15.
- **The inputs are those of round 3.** For the 289 selected orbits, 5,202 cells of `predictions.csv` (mu, the stability angles, the Krein signs, three twist entries, K, m, the agreement flag, the scope flag, the turns, the angle distance, the verdict, rho_S2, kappa) equal the stored round-3 predictions of the same orbits to a relative 1e-9: 0 differ.
- **Two runs from nothing gave the same seal lines.** Lines 3 to 9 of the seal (the digest of the prediction inputs, `second_input.jsonl`, `second_code.csv`, the ladder, the three rule files) are equal in the first pass and in the run on record for all five stand-ins; for N1dev, which was computed with the same code in both, all nine lines and the seal are equal.
- **Reuse.** Every main record (179,904) and every re-check record (22,488) was a stored round-3 record that met the four conditions; none was run fresh. For the earliest selected orbit of each stand-in, 388 neighbours (k = 0, 8, 16, 24 of every rung) were run fresh by the worker of this pipeline: 388 of 388 equal the stored records outside the timing fields.
- **Tables.** 12,978 cells of the five orbit tables (the share at 2,000 and at 1,000 periods at every rung, rho_50 and its code at both horizons, the flag `complete`, the number of records) equal the round-3 tables of the same orbits: 0 differ. All 289 orbits are complete. 34 radii are censored below (the 33 linearly unstable orbits measured and one in-scope orbit of Kdev), none above. Re-check: 22,488 neighbours; the label of none changes.
- **Horizon part.** Two orbits per stand-in were planned (6, 6, 5 rungs each for N2dev, N3dev, N1dev); 1,088 long runs and 136 re-check runs were made fresh, to 32,000 periods (N1dev: 8,000). Every planned run has a result; all 6 orbits are scored; none left its planned rungs. The labels at 2,000 periods of the long runs equal those of the main runs on 1,088 of 1,088 neighbours. No neighbour misses the energy condition at the final horizon; the label of none of the 136 re-checked runs changes at the final horizon. Regular neighbours at 2,000 and at the final horizon: N2dev 222 and 213, N3dev 216 and 183, N1dev 207 and 203. Change of the radius on the planned rungs: -0.034 and -0.003 dex (N2dev), -0.029 and -0.028 (N3dev), -0.005 and -0.015 (N1dev, to 8,000 periods). These are six development orbits and say nothing about a test family.
- **Cost of the long runs.** N2dev 2,428, N3dev 3,525, N1dev 935 CPU seconds for the long runs and 261, 407, 105 for their re-check: 2.1 CPU hours in all. The formula of the second decision point gave 1.96, 2.89 and 0.73 CPU hours for the three long terms (5.6 in all; the formula has no term of its own for the re-check of the long runs): the long runs alone cost 1.9 CPU hours, about a third of the projected 5.6. A long run has no block of spectral lines, and a neighbour that ends early costs no more at a longer horizon.
- **Second decision point.** Projection 54.0 CPU hours against the ceiling of 200 (a rehearsal number: main terms 6.6, 8.3, 13.8, 2.8, 6.9; re-check 5.0; long terms as above; 5 for stage 1); no cut.
- **Logs.** One start line and one end line per stage and set; every line of `stage_starts.jsonl`, `stages.jsonl` and `chain.jsonl`, every JSON file and the head of every `second_code.log` and `predictions.sha256` carry the words "rehearsal on development orbits". `chain.jsonl` has 16 lines, and each record file has the SHA-256 that its last line records. No file of the folder names an id of a round-4 list.
- **Hand-over.** `analyse` ended with exit code 0 and a last line `set <S>: ...` for the five stand-ins, and `conclude` with `conclusion: ...`. The files under `<set>/analysis/` and `r4_conclusion.*` are written by the analysis half; what they say is its matter. They rest on development orbits with made-up labels and are no result.
- `config_used.json` of Kdev, U4dev and N2dev names `r4_sentences.py` and `r4_stats.py` under `code_changed_during_run`: the analysis half changed those two files while the run was under way. The four modules of this half, the config and the three rule files had the same SHA-256 before and after the run.

**What the rehearsal does not show.** Every neighbour record of the main runs is a stored one; fresh main runs were made for 388 neighbours here and for 128 in the trial of the test path in the tests. No stand-in has a candidate that is not built or not closed, a hierarchy flag of the registered rule, a set that is not run, a cut, a technical failure, an abstention, a failed prediction or a radius that leaves its planned rungs; these paths are covered by the tests on made-up inputs only (and the walk over candidates that are not built or not closed, with fresh neighbour runs, by the trial of the test path on development orbits).

## 7. Where the lock or the interface was not enough, and the reading taken

Each reading is in the code and can be changed before the freeze. None was chosen with an outcome of a test family in view.

1. **Which label decides the verdict of an orbit.** The lock says "linearly stable by the frozen labeller A" and keeps the scope of `PROTOCOL_ROUND3.md` section 4, whose condition 1 names the label of the state that the neighbour runs use. The stored label rows of experiment 131, on which the lock's counted walks rest, hold the label of the stored record. The two are the same computation except for records closed by the preparation (12 in the counted walk of N1, 1 in N2, 1 in N3). Reading: the label of the state used decides; the other is carried beside it and differences are counted in `selection.json`.
2. **K.** The stored label rows hold K from one calculation; stage 1 uses the three calculations of round 3. An orbit on which they disagree stays in scope if it sits on a line under none of the three readings (round 3), and both forms abstain.
3. **Candidates that the stored label rows do not serve.** The lock says that stage 1 puts every served record through its own preparation. A built candidate that is not served is taken as "not closed" from the stored rows; stage 1 does not prepare it again.
4. **Hierarchy flag and closest pair of N2** are formed on the stored record, as `label_lists.py` formed the flag, also for a record closed by the preparation.
5. **A null ladder for N2 or N3.** `INTERFACE.md` section 7 says the set is then not run; `not_run.json` knows the reasons "gate" and "cut 2" only, and lock section 9.1 gives such a set the pilot ladder. Reading: refuse.
6. **Bands.** `turns_band`: exactly 40 turns belongs to "20 to 40"; an orbit below 20 turns has no band. A label equal to an edge of a band with open ends goes to the band above it (c = 0.45 is "above 0.45"; abs(eps_in) = 0.40 is "from 0.40"); the band of K includes both ends and the bands of U4 are those of round 3.
7. **Large displacement** is formed per form for an orbit with a radius, at the rung nearest that radius in log distance, the lower rung on a tie; `level_shift_rung_X` holds the rung, `level_shift_rung_index_X` its number.
8. **Columns of a linearly unstable orbit.** The radii of the library (seed 1 and seed 2), rho_S2 and the four radii of the second code are 0; E_perp, the cap and every flag are empty.
9. **`second_rel_diff`** is formed where both codes give both forms. `second_version` and `second_sha256` are those of the file that computed `second_code.csv`, from the head of `second_code.log`.
10. **`recrossing`** needs a crossing pair. For a radius censored below, every rung lies above the crossing: the flag is 1 when any rung has a share of at least 1/2. For a radius censored above it is 0.
11. **Rung plan.** The window is read as -0.75 <= log10(rung / rho_50) <= +0.5 in double precision with no tolerance. An orbit of a horizon list whose main runs are not complete gets no plan, like an orbit with a censored radius.
12. **Condition (d).** `labels_2000_differ` counts neighbours whose label changes between regular and not regular; `label_words_2000_differ` counts differences of the eight label words of label v2.
13. **Energy at the final horizon of a run that ended before it:** the record's own energy error (`INTERFACE.md` section 9, point 8).
14. **Second decision point.** A cut that was made before the freeze is not applied again. Cut 1 is listed also when the long term of N1 is already 0 (lock section 10: taken in its order, changes nothing). If the projection is above the ceiling after cuts 1 and 3, the file says so in `projection_above_the_ceiling_after_every_cut_that_can_still_be_applied` and the long runs go on with 16 orbits; the lock names no further step.
15. **Cut 1 before the freeze.** The horizon stages of N1 then write a plan without orbits and empty record files.
16. **T3 band not entered.** A test run is refused at every stage, stage 1 included, until the band or the withdrawal stands in the config for N1, N2 and N3.
17. **`horizon_table.csv` carries three columns beyond the interface:** `scored`, `left_planned_rungs` and `change_or_bound_dex`, formed by readings (i) to (iii) of lock section 7. The analysis forms the same numbers from the other columns with its own code.
18. **Logs of a set that is not run** and of the stages of the run are in the output root, because the folder of such a set may hold `not_run.json` only.
19. **The analysis is done** when the script ends with exit code 0 and its last line begins `set <S>:` (or `conclusion:`).

## 8. The list of files for the freeze (a proposal)

`r4_lib.FREEZE_FILES` = `ROUND4_FILES` + the files of the first freeze without `PROTOCOL.md`. `ROUND4_FILES` names the four modules of this half, `config_round4.json`, `INTERFACE.md`, the three rule files, the list server and its library, the hierarchy rule and its code, `LISTS_SHA256.txt`, the five test lists and their label files, the five round-3 modules that are imported, `label_v2.py`, the manifest of the first freeze, the lock, the design and `env/environment.yml`. `PROPOSED_LATER` names what did not exist when this was written and must be added before the freeze: `PROTOCOL_ROUND4.md` and the four analysis modules. Not on the list: the ladder file of the pilot (its SHA-256 stands in the config, which is listed); `r4_drive.sh` and the two test files (they compute nothing that enters a result); the files of the simulations and of the fixed readings. The coordinator fixes the list.

## 9. What was checked against the rebuilt lock, and what was not checked

- Three files of the lock were on disk while this half was written. The file of 15:13 GMT (`d9516a62...`) was read before the code was written: its sections 0 to 5, 7, 9, 10 and 12. Of the file rebuilt after entry 27 (`05f8f6b2...`, on disk from 16:26 by the file clock) these were read: sections 2, 5 (4.8, the passage on abstentions and failed predictions), 7, 10, 12 and 14.3. The file was built once more (`bdddcf43...`, on disk from 16:55, the file when this section was written): in it 14 passages that the stages implement were searched for and stand word for word (the scored orbit and the planned rungs taken as the ladder; readings i and ii; conditions a to d; the window and the crossing pair; the censored orbit without a plan; the horizon lists and the horizons read; the served record that misses the bound; the failed prediction; the seed rule; the main term of the second decision point; cut 3), and the rows of quotas, search limits and horizon lists of its section 4.2 were read. It was not read again in full. The horizon files hold what the rebuilt section 7 reads: per orbit whether it has a plan and every planned long run has a result, rho_50 on the planned rungs at every horizon with its code, the lowest and the top planned rung; per neighbour the label at every horizon, the energy value, the re-check. The other sections of the rebuilt lock were not read again line by line.
- Not run: any stage on an orbit of a round-4 list; the reading of a ladder file of a pilot (the function is tested only for its refusals); `r4f_lists.served_checked` and `n2_hierarchy.hierarchy` (they are called in a test run only; in the rehearsal the hierarchy flag is a made-up label).
- Not tested: a kill and a resume in the middle of a job stage (the resume is that of the frozen job runner, used as round 3 used it); a job that ends its worker process; more than 5 worker processes; another machine.
- The memory and the CPU time of a long run on a horseshoe orbit are not known: the samples per period of such an orbit, which set the size of the arrays of a run of 8,000 periods, were not looked at.
- The second code needs about 1.2 GB per process by its own README; the cap of 3 workers was used and not varied.
- `r4_drive.sh` was run in a rehearsal only.
