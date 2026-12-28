# Support files of note 14 (code review of round 3)

Written 26 December 2026 by an AI research agent (label "redteam-code"). Units: G = 1. Paths are relative to the campaign folder `investigations/rf-influence-v1`.

**Status: DEVELOPMENT PHASE. Nothing here is frozen and nothing here is a test result.** Every script uses development orbits (orbits whose neighbours were measured before 26 December 2026) or made-up jobs. No orbit of a test set and no orbit of the family `hpro114` is touched.

## Purpose

The checks behind `notes/14_round3_redteam_code.md`: does the pipeline of `experiments/110_round3_test/` do what `PROTOCOL_ROUND3.md` says, and does it give the same output after a crash, with another number of worker processes, and with code written from the protocol text.

## Terms

- **Rehearsal on record:** the run folders `results/110_round3_test/rehearsal_dev_v2/<set>/` of the build agent.
- **Rerun:** the same rehearsal run again by this review into another folder.
- **P, rho_geo, E_perp, rho_S2, kappa_exact, K, m:** as in `PROTOCOL_ROUND3.md` sections 2 and 3. **Linearly stable:** verdict of labeller A for displacements in the plane.
- **Basis B:** four vectors that span the reduced normal space at a point of the orbit (protocol section 3.2).

## What was read and what was not

Read: the stored preparation rows and prediction files of the rehearsal on record (development orbits); the code of the pipeline. Not read: any candidate file of a test set; any file of `results/114_unseen_family/prograde/`; any file under `data/*/sealed/`. `RFI_UNSEAL_LOCKBOX` was never set.

## How to run

From the campaign folder, with `export PYTHONDONTWRITEBYTECODE=1; unset RFI_UNSEAL_LOCKBOX; PY=.env/bin/python`. S is a scratch folder outside the campaign folder. Machine of the runs: Apple M4 Pro, shared.

| Script | Command | Run time | Worker processes |
|---|---|---|---|
| `rc01_independent_recompute.py` | `$PY -B notes/14_support_code/rc01_independent_recompute.py $S/rc01.json` | 14 s | 1 |
| `rc02_basis_sensitivity.py` | `$PY -B notes/14_support_code/rc02_basis_sensitivity.py $S/rc02.json` | 53 s | 1 |
| `rc03_compare_runs.py` | `$PY -I notes/14_support_code/rc03_compare_runs.py <folder A> <folder B> $S/out.json [set ...]` | 3 s | 1 |
| `rc04_crash_test.sh` | `S=$S notes/14_support_code/rc04_crash_test.sh 9 75` (needs `$S/config_crash.json`; see the head of the script) | 5 min | 3 |
| `rc05_lost_job_demo.py` | `$PY -B notes/14_support_code/rc05_lost_job_demo.py $S` | 2 s | 2 |
| `rc06_missing_neighbour.py` | `cp -R results/110_round3_test/rehearsal_dev_v2/dev_H $S/dev_H; $PY -B notes/14_support_code/rc06_missing_neighbour.py $S/dev_H` | 3 s | 1 |

The rerun of the rehearsal itself (33 minutes with 3 workers): write `$S/config_rehearsal_redteam.json`, a copy of `experiments/110_round3_test/config_rehearsal.json` in which only `out_root` is changed to `results/110_round3_test/redteam_code_rehearsal` (the pipeline accepts no run folder outside the campaign folder), then

```
for s in dev_opened dev_R4 dev_R3 dev_L dev_H dev_U; do
  nice -n 5 $PY experiments/110_round3_test/r3_run.py --config $S/config_rehearsal_redteam.json --set $s --stage all --workers 3; done
$PY -I notes/14_support_code/rc03_compare_runs.py results/110_round3_test/rehearsal_dev_v2 results/110_round3_test/redteam_code_rehearsal $S/out.json
```

and delete `results/110_round3_test/redteam_code_rehearsal` afterwards. The review deleted its three run folders (`redteam_code_rehearsal`, `redteam_code_crash`, `redteam_code_w1`) at its end; the comparison files below are what is kept of them.

`rc01` and `rc02` gave the same output file on a second run on the same machine.

## Results

In `notes/14_round3_redteam_code.md`: section 4 (runs), section 5 (findings C1, C3, C4, C5), section 6 (recomputation).

## Limits

- One machine, one environment. Nothing here was run with another build of NumPy, of its linear-algebra library or of heyoka.
- `rc01` takes the stability angles, the Krein signs, the twist matrix and the action unit from the stored preparation row; it does not derive the twist again. Its integrator is SciPy's DOP853 at tolerances 1e-13, not heyoka at 1e-18.
- `rc01` and `rc02` use five development orbits, one per rehearsal set.
- `rc04` kills a run twice at fixed times; other moments of a kill were not tried.

## Files

| File | Content |
|---|---|
| `rc01_independent_recompute.py` | rho_geo, rho_S2, E_perp, P, K and m of five development orbits from the protocol text |
| `out_rc01_independent_recompute.json`, `out_rc01_console.log` | its output |
| `rc02_basis_sensitivity.py` | how far P of the pipeline's own code moves when the record changes in its last digits or the basis B is turned |
| `out_rc02_basis_sensitivity.json`, `out_rc02_console.log` | its output |
| `rc03_compare_runs.py` | two run folders compared file by file |
| `out_rc03_recorded_vs_rerun_3_workers.json` | rehearsal on record (5 workers) against the rerun (3 workers), six sets |
| `out_rc03_recorded_vs_crash_and_resume.json` | the same against the run of `dev_L` that was killed twice |
| `out_rc03_recorded_vs_1_worker.json` | the same against `dev_R4` (all stages) and `dev_R3` (stage 1 only) with 1 worker; for `dev_R3` the entries "DIFFER" and "absent in one" are the files of the stages that were not run |
| `rc04_crash_test.sh`, `out_rc04_console.log`, `out_rc04_stages.jsonl` | the kill-and-resume test, its console and the stage log of its run folder |
| `rc05_lost_job_demo.py` | what the frozen job runner returns when a worker process dies twice (made-up jobs) |
| `rc06_missing_neighbour.py`, `out_rc06_console.log` | the tables and the analysis with one neighbour record removed |
| `console_pytest.log` | the two test commands of protocol section 8.4 step 0: 108 passed in 46.2 s, 35 passed in 1.6 s |
| `console_rehearsal_rerun_3_workers.log`, `console_rehearsal_1_worker.log` | consoles of the reruns |
| `trial_caps_check_limit3_summary.json`, `trial_predict_check_limit3_summary.json` | `r3_dev_checks.py caps` and `predict` with `--limit 3` (21 and 18 development orbits) |

In the copied logs the scratch folder is written `<scratch>` and paths are relative to the campaign folder.
