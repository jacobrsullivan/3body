# Replication guide: the development phase, the sealed-data run and the replication

Sections 1 to 6 were written on 24 December 2026, before the sealed-data run; section 7 was
added on 25 December 2026. Units: G = 1. This guide lists, in order, what to install, fetch and
run to reproduce the work of the campaign. Sections 1 to 6 cover the development phase reported
in `REPORT_part_A.md`. Section 7 covers what is reported in `REPORT_part_B.md`: the one run on
sealed data (opening 1, on the family `liliao_large/nonhier135445`), the checks of that run and
the replication of its graded result; it also lists the statements of sections 1 to 6 that no
longer describe the folder (section 7.6).

All paths are relative to the campaign folder `investigations/rf-influence-v1`, and every
command is run from that folder. Commands, run times and output files are copied from the
README of each experiment or from the file named beside them. Where the folder records no
command or no run time, this guide says so.

## 1. Machine and environment

| Item | Value | Source |
| --- | --- | --- |
| Machine used | Apple M4 Pro, 14 cores, 64 GB RAM | `LOGBOOK.md` entry 0 |
| Environment location | `.env/` in the campaign folder; every command calls `.env/bin/python` | `LOGBOOK.md` entry 1 |
| Definition, unpinned | `env/environment.yml` (conda-forge, Python 3.12, plus `pysr` through pip) | `env/environment.yml` |
| Exact package list | `env/lock.yml`; download URLs for osx-arm64 in `env/explicit-lock.txt` | same files |
| Build log | `env/create.log` (ends with `exit=0`) | `env/create.log` |

Versions that matter (`env/lock.yml`): Python 3.12.16, heyoka and heyoka.py 7.15.0, NumPy 2.5.5,
SciPy 1.18.1, SymPy 1.14.0, mpmath 1.4.1, pandas 3.1.2, scikit-learn 1.10.0, python-flint
0.9.0, pyarrow 26.0.1, pytest 9.2.0, matplotlib 3.11.2, PySR 2.7.3 with juliacall 0.9.36.

Steps.

1. Create the environment at `.env/` from `env/environment.yml`, or from the two lock files for
   the exact versions. The folder records that this was done (`LOGBOOK.md` entry 1) and not
   the command line. A command of this form does it (not taken from a file of the folder):
   `mamba env create -p .env -f env/environment.yml`.
2. Compare the result with `env/lock.yml`. A different heyoka or NumPy build can change
   integration steps and therefore single neighbour runs (section 5).
3. heyoka must be built with multiprecision reals (`heyoka.real`); every multiprecision run
   needs it (`data/liliao_large/PROVENANCE.md`, "Reproduce").
4. The initial import of PySR installs Julia; this took 206 s
   (`experiments/031_boundary_symbolic/README.md`).
5. Other tools: `curl`, `shasum` and `python3` for the fetch scripts
   (`data/liliao_planar/PROVENANCE.md`); `pdftotext` from poppler, version used 26.07.0
   (`data/hristov/PROVENANCE.md`); `bash` for `experiments/080_lockbox/run_all.sh`
   (`experiments/080_lockbox/README.md` section 12).

`.env/` and `data/raw/` are not under version control (`.gitignore`), so an empty machine has
neither.

## 2. Catalogues

Raw catalogue files live in `data/raw/<source>/` and must be fetched. Each source folder holds
its fetch script, loader, `MANIFEST.json` (URL, size, SHA-256, retrieval time) and
`PROVENANCE.md`. All code reads catalogues through `rfi.catalog.load`, which enforces the data
tiers (`src/rfi/catalog.py`).

| Source | Fetch | What arrives | May it be redistributed? (each `PROVENANCE.md`) |
| --- | --- | --- | --- |
| `benchmarks` | nothing to fetch; the 21 orbits are built by `data/benchmarks/generators.py` | 21 records | Nothing is downloaded as data; literature documents were read and are not stored |
| `hristov` (Sofia databases) | `bash data/hristov/download.sh; bash data/hristov/extract_pdf_text.sh; python data/hristov/build_manifest.py` | 1,695 files, 156,621,284 bytes, from `https://db2.fmi.uni-sofia.bg/` | No licence or terms stated on the site; "redistribution rights are not granted in writing anywhere on the site". Do not redistribute; cite the papers listed there |
| `liliao_large` | `python data/liliao_large/fetch.py` (commit-pinned URLs; checks size and SHA-256 against `MANIFEST.json`; `--verify` checks without network) | 23 files from `https://github.com/sjtu-liao/three-body`, commit `b96b0193579a9952299d710ed616f529bb7cf898` | The repository has no licence file. The raw files are kept out of version control and re-fetched; cite the three papers |
| `liliao_planar` | `bash data/liliao_planar/fetch.sh` (same pinned commit; rebuilds `MANIFEST.json`) | 14 files | None stated: "the authors keep all rights"; the tables are used with citation and "are not redistributed" |

What is in the folder and travels with it: the scripts, loaders, manifests with checksums,
validation outputs and provenance notes. No `PROVENANCE.md` states terms for the derived index
`data/derived/orbit_index.*`, which is built from the raw tables (section 4, experiment 012);
treat it like the raw data until the owner decides.

Use `.env/bin/python` wherever a PROVENANCE file writes `python`.

**Check the downloads.**

| Source | Command | Compare with | Run time |
| --- | --- | --- | --- |
| `benchmarks` | `.env/bin/python data/benchmarks/validate.py` | `data/benchmarks/validation.json`, `benchmarks.json`; last line of `validation_stdout.txt`: 21 records, 0 failed checks | 59.5 s (`data/benchmarks/validation_stdout.txt`; the provenance note says "about 50 s") |
| `hristov` | compare the rebuilt `MANIFEST.json` with the copy that came with the folder; the provenance note also lists `python data/hristov/validate.py; python data/hristov/crosscheck.py` (see the caution below) | `data/hristov/MANIFEST.json`; `validation.json`, `crosscheck.json` | not recorded |
| `liliao_large` | `python data/liliao_large/fetch.py --verify` (sizes and checksums; no network) | `data/liliao_large/MANIFEST.json` | not recorded |
| `liliao_planar` | `python data/liliao_planar/check_static.py; python data/liliao_planar/crosscheck_arxiv.py; python data/liliao_planar/validate.py` | `static_checks.json`, `crosscheck_arxiv.json`, `validation.json` in that folder | the multiprecision test took 105 CPU-minutes for 120 records on a busy machine (`data/liliao_planar/PROVENANCE.md`) |

Things to know about the data step.

- `download.sh` and `fetch.sh` write fresh logs, and `build_manifest.py` and `fetch.sh` rewrite
  `MANIFEST.json`. Keep a copy of the manifest that came with the folder and compare the
  SHA-256 values, so that a changed upstream file is noticed.
- `data/liliao_large/PROVENANCE.md` also lists `loader.py`, `validate.py --only-all`,
  `validate.py`, `extra_checks.py` and `duplicate_check.py`. They were run during data
  acquisition, before the tiers were fixed (`LOGBOOK.md` entry 3). Three of them touch sealed
  information: run by itself, `loader.py` prints the count of source flags for every subset,
  lock-box subsets included (its last lines); `validate.py` (pass B) computes multipliers for
  sampled orbits of every subset and compares them with the flags; `duplicate_check.py` writes
  a file that holds lock-box flags, which the coordinator later moved to
  `data/liliao_large/sealed/` (`LOGBOOK.md` entry 5). No development experiment needs these
  scripts. A replicator who wants a clean seal should not run them. Run directly, the loaders
  of the two Shanghai sources bypass `rfi.catalog` and its tiers.
- The same caution holds for `data/hristov/validate.py` and `data/hristov/crosscheck.py`: they
  read the source's stability fields of every subset, the lock-box subset `free24582`
  included, and `crosscheck.py` recomputes multipliers there (docstring and section
  "monodromy" of that script).
- The stability supplement of the `unequal1349` subset is not in the folder and is not fetched;
  obtaining it needs an owner decision (`data/liliao_planar/PROVENANCE.md`).

## 3. Test suite

Run the six test files; the counts add up to the 295 tests that the logbook reports as passed
before the freeze (`LOGBOOK.md` entries 5 and 6).

| Command | Tests | Run time | Source |
| --- | --- | --- | --- |
| `.env/bin/python -m pytest tests/test_hill.py -q` | 105 | 70 to 141 s | `experiments/020_hill_dev/README.md` section 3 |
| `.env/bin/python -m pytest tests/test_labels.py -q -p no:cacheprovider` | 70 | 7 to 25 s | `experiments/010_label_audit/README.md` |
| `.env/bin/python -m pytest tests/test_canonical.py -q` | 64 | 4 to 14 s | `experiments/012_canonical/README.md` |
| `.env/bin/python -m pytest tests/test_continuation.py -q` | 9 | 25 s | `experiments/040_continuation/README.md` |
| `.env/bin/python -m pytest tests/test_neighbourhood.py -q` | 23 | 5 s | `experiments/050_o3_dev/README.md` section 2 |
| `.env/bin/python -m pytest tests/test_normal_form.py -q` | 24 | 8 s (25 s under load) | `experiments/060_twist_dev/README.md` |

pytest reads its settings from `pytest.ini` of the parent repository, two folders above the
campaign folder (`../../pytest.ini`: verbose output, import mode `importlib`, strict markers);
the campaign folder has none of its own. With a copy of the campaign folder alone the tests
run under pytest's defaults; this was not tried. Add `-p no:cacheprovider` to each command, as
in the `test_labels.py` row, so that no `.pytest_cache` folder is written.

## 4. Experiments, in order

Run them in the order below: later experiments read outputs of earlier ones (the development
labels of experiment 003 are read by 011, 020, 030, 031, 032, 040, 050 and 070; 071 and 080
read the outputs of 070). In the tables, `E=` abbreviates the experiment's own folder, so
`E=/x.py` means `.env/bin/python experiments/<folder>/x.py`. Outputs are under
`results/<folder>/` unless a path is given. Most scripts resume: a record already in an output
file is skipped, so delete the output to recompute it.

### 4.1 Summary table: experiment, claim, command, output

| Experiment | Claim it supports | Main command | Output to compare |
| --- | --- | --- | --- |
| `000_prototype_figure8` | Hill's matrix reproduces the multipliers of the figure-eight; its averaged tide repels | `E=/proto.py` | `experiments/000_prototype_figure8/proto_results.json` |
| `001_clock` | a slowed clock leaves the multipliers unchanged and shortens the table | `E=/clock_proto.py` | printed; numbers in `LOGBOOK.md` entry 1 |
| `002_routh_symbolic` | Routh's criterion follows exactly from the tidal table | `E=/routh_from_tidal_table.py` | printed; factorisation in `LOGBOOK.md` entry 1 |
| `003_dev_labels` | development labels equal the catalogue flags for all 35,895 orbits | `E=/label_dev.py liliao_large roadmap_case2` | `results/labels_rung0/liliao_large__roadmap_case2.jsonl` |
| `004_K_truncation` | on the figure-eight the verdict is right only from K = 10 | `E=/k_trunc_fig8.py` | printed; table in `LOGBOOK.md` entry 2 |
| `010_label_audit` | labeller A has no decided verdict against a published multiplier; the original rule failed | `E=/s01_run_ladder.py 0`, the ladder drivers, `E=/s02_compare.py` (all steps in 4.3) | `results/010_label_audit/tables.md`, `models.md`, `audit_records.csv` |
| `011_labeller_b` | an independent labeller agrees with A | `E=/run_labels.py case2`, `E=/compare.py` (4.3) | `results/011_labeller_b/tables.md`, `summary.json` |
| `012_canonical` | orbit identities, duplicates and families | `E=/01_fingerprints.py`, `E=/02_build_index.py` (4.3) | `data/derived/orbit_index.parquet`, `results/012_canonical/readme_tables.md` |
| `020_hill_dev` | the number of harmonics the verdict needs grows with the orbit's own content (median ratio of K_min to K_90: 1.5 to 2.0, where K_min is the smallest harmonic count from which the verdict stays right and K_90 the count that holds 90% of the tidal table's oscillating power; `results/020_hill_dev/tables.md`, table Tb); census of the averaged tide | `E=/run_study.py`, `E=/run_census.py`, `E=/analyse.py` (4.3) | `results/020_hill_dev/tables.md`, `summary.json` |
| `030_boundary_surrogate` | the anchor surrogate P1 and its limits | `E=/s02_interp.py`, `E=/s05_p1_eval.py`, `E=/s06_report.py` (4.3) | `results/030_boundary_surrogate/tables.md`, `summary.json` |
| `031_boundary_symbolic` | no compact formula for the boundary was found | `E=/p2_procedure.py lagrange`, `E=/p2_procedure.py dev` (4.3) | `results/031_boundary_symbolic/p2_summary.csv`, `search_ledger.csv` |
| `032_boundary_physics` | two mechanisms; published criteria on these orbits | `E=/02_fold_functional.py roadmap_case2`, `E=/05_score.py` (4.3) | `results/032_boundary_physics/score_summary.json`, `p3_check.json` |
| `040_continuation` | one connected family; its extent; the figure-eight's mass interval | `E=/b_continue_to_targets.py`, `E=/c_extend_beyond.py`, `E=/d_figure8.py`, `E=/f_report.py` (4.3) | `results/040_continuation/tables.md`, `figure8_summary.json` |
| `050_o3_dev` | the neighbourhood measurement returns both outcomes; its sensitivities | `E=/04_ladder.py`, `E=/08_longer.py`, `E=/06_analyse.py` (4.3) | `results/050_o3_dev/tables.md`, `summary.json` |
| `060_twist_dev` | twist values match published ones; scores; degenerate-twist curve | `E=/validate.py`, `E=/twist_job.py`, `E=/degenerate_scan.py` (4.3) | `results/060_twist_dev/validation.json`, `part3_tables.md`, `degenerate_scan.json` |
| `061_twist_stab971` | twist of the published linearly stable orbits (descriptive) | `E=/run.py` | `results/061_twist_stab971/summary.json` |
| `070_regular_pilot` | pilot of H-regular and H-graded | `sh experiments/070_regular_pilot/run_pilot.sh` | `results/070_regular_pilot/analysis/summary.json`, `tables.md` |
| `071_regular_pilot_verify` | independent recomputation and corrections of the pilot | `sh experiments/071_regular_pilot_verify/run_all.sh` | `results/071_regular_pilot_verify/stats_recompute.json`, `long_compare.json`, `recompute_tables.md` |
| `080_lockbox`, development part | the frozen pipeline runs end to end and reproduces the pilot's numbers | `bash experiments/080_lockbox/run_all.sh liliao_large roadmap_case2 results/080_lockbox_smoke/liliao_large__roadmap_case2 experiments/080_lockbox/config_smoke.json`; `E=/compare_with_pilot.py` (4.3) | `results/080_lockbox_smoke/liliao_large__roadmap_case2/analysis/tables.md`, `results/080_lockbox_smoke/pilot_reanalysis/pilot_comparison.md` |

### 4.2 Experiments 000 to 004 (coordinator prototypes, no README)

| Step | Command | Run time | Compare |
| --- | --- | --- | --- |
| 000 | `E=/proto.py`; then `E=/check_lib.py` and `E=/proto_mp.py` (both print only) | not recorded; one period of the figure-eight with linearised equations takes 5 ms in double precision, 1 s at 113 bits, 6 s at 200 bits (`LOGBOOK.md` entry 1) | `proto_results.json`: closure 3.3e-15; Hill error 4.0e-14 at 40 harmonics |
| 001 | `E=/clock_proto.py` | not recorded | `LOGBOOK.md` entry 1: index error at 20 harmonics 1e-5 in plain time, 2e-7 with exponent 1 or 1.5 |
| 002 | `E=/routh_from_tidal_table.py` | not recorded | `LOGBOOK.md` entry 1: the factorised polynomial |
| 003 | `E=/label_dev.py liliao_large roadmap_case2` | 83 s on 9 workers for the original version (`LOGBOOK.md` entry 3); the script now asks for 6 workers | 35,895 orbits, all decided: 16,739 linearly stable, 19,156 linearly unstable (`LOGBOOK.md` entries 3 and 5) |
| 004 | `E=/k_trunc_fig8.py` | 18 minutes on the loaded machine; "seconds on a free machine" (`LOGBOOK.md` entry 2) | `LOGBOOK.md` entry 2: table of verdict and error against K |

`label_dev.py` loads through the source's own loader, not through `rfi.catalog`; use it on
development subsets only. The stored label file was regenerated with the current labeller; the
earlier one is kept in `results/labels_rung0/_first_version/` (`LOGBOOK.md` entry 5).

### 4.3 Experiments 010 to 080, step by step

**010_label_audit** (`experiments/010_label_audit/README.md`; at most 6 workers; seed 20261224).
It reads validation-tier subsets (`stab971`, `euler12431`); the use is a row of
`results/registry.csv`.

| Step | Command | Run time |
| --- | --- | --- |
| Rung 0, all 3,285 records | `E=/s01_run_ladder.py 0` | 1.1 CPU hours, about 30 minutes wall |
| Same-state pair | `E=/s00_same_state_pair.py` | 0.2 CPU hours |
| Choose the ladder sample | `E=/s01a_select.py wave1`, then `E=/s01a_select.py wave2`, then `E=/s01b_targeted.py` | seconds |
| Multiprecision ladder | `sh experiments/010_label_audit/run_ladder_sample.sh 6 1 5 wave2.ids` and `sh experiments/010_label_audit/run_ladder_targeted.sh 1 5` | 8.8 CPU hours, about 2.5 hours wall |
| Closure calibration | `E=/s03_closure_calibration.py --n 60` | about 20 minutes, one worker |
| Tables | `E=/s02_compare.py`, then `E=/s04_models.py` | 1 minute |
| Checks | `E=/s05_check_two_pass_rung0.py`; `E=/s06_bench_formulations.py` | 2 minutes; 15 seconds |

Compare `results/010_label_audit/tables.md` (1,697 of 3,285 decided in double precision; the
rule comparison on `stab971`: 562 decided and 281 wrong for the original rule, 210 and 0 for
the current one). The stored files came from several overlapping jobs; the README says the
commands above produce their union.

**011_labeller_b** (`experiments/011_labeller_b/README.md`; 4 workers). Needs the label file of
003 and, for the comparison, the rung-0 files of 010.

| Step | Command | Run time |
| --- | --- | --- |
| Samples | `E=/make_samples.py` | 3 s |
| Benchmarks; two mass-family samples | `E=/run_labels.py bench`; `E=/run_labels.py case2`; `E=/run_labels.py case1` | 2 s; 105 s; 14 s |
| Sofia subsets, double precision | `E=/run_labels.py fig8sat821 0`; `E=/run_labels.py chor462 0` | 876 s; 1,458 s |
| Sofia subsets, multiprecision | `E=/run_labels.py fig8sat821 mp 1000 2400`; `E=/run_labels.py chor462 mp 600 2400` | 3,276 s; 2,577 s |
| Named records | `E=/run_labels.py chor462 ids ID,ID,...`; `E=/run_labels.py fig8sat821 ids ID,ID` (ids in section 6.6 of the README) | 319 s; 63 s |
| Checks | `E=/checks.py`; `E=/audit_angles.py 6`; `E=/mp_confirm_case2.py 40`; `E=/krein_check.py` | about 6 min; 336 s; 22 s; 10 s |
| Tables | `E=/compare.py` | 15 s |

Compare `results/011_labeller_b/tables.md`: 2,000 of 2,000 verdicts equal to labeller A's.
`audit_angles.py` reads validation-tier rows (a registry row exists).

**012_canonical** (`experiments/012_canonical/README.md`; 4 workers; no random numbers). It
reads identity fields of every tier, lock-box included (masses, starting states, periods), and
no stability field.

| Step | Command | Wall time (load average 60 to 120) |
| --- | --- | --- |
| 1 | `E=/01_fingerprints.py` | 31 min |
| 2 | `E=/02_build_index.py` | 3.5 min |
| 3 | `E=/01b_candidate_fingerprints.py` | 27 min |
| 4 | `E=/02_build_index.py` | 3.5 min |
| 5 | `E=/03_validate_rules.py` | 1 min |
| 6 | `E=/04_flags_by_family.py` (source flags of development and validation subsets; registry row) | 15 s |
| 7 | `E=/05_twin_check_multiprecision.py` | 5 min |
| 8 | `E=/06_readme_tables.py > results/012_canonical/readme_tables.md` | 5 s |

Compare `results/012_canonical/readme_tables.md` (684,357 records, 442,572 orbits, 2,374
families) and `results/012_canonical/FAMILY_RULES.sha256`.

**020_hill_dev** (`experiments/020_hill_dev/README.md` section 3; at most 4 workers; seed
20261224).

| Step | Command | Run time (upper bounds, loaded machine) |
| --- | --- | --- |
| Main study | `E=/run_study.py` | about 1.5 hours wall on 3 workers |
| Labels again; census | `E=/run_relabel.py`; `E=/run_census.py` | 135 s; 55 s on 4 workers |
| Hill matrix against the direct route | `E=/run_hill_check.py` | 2,700 s, one worker |
| Side studies | `E=/run_harmonic_removal.py`; `E=/run_symmetry_sector.py`; `E=/run_frame_choice.py` | not recorded; 438 s; 222 s |
| Tables and figures | `E=/analyse.py`; `E=/make_figures.py` | a few seconds |

Compare `results/020_hill_dev/tables.md` (table Ta: balanced accuracy 0.768 at K = 16 and 0.999
at K = 32 for `roadmap_case2` with the clock).

**030_boundary_surrogate** (`experiments/030_boundary_surrogate/README.md`).

| Step | Command | Wall time |
| --- | --- | --- |
| Table and map | `E=/s00_build_table.py`; `E=/s01_map.py` | 10 s; 1 min |
| Interpolation, extrapolation, windows | `E=/s02_interp.py`; `E=/s03_extrap.py`; `E=/s04_windows.py` | 2.6 min; 2.7 min; 3.0 min (3 workers) |
| P1 | `E=/p1_procedure.py` (writes `p1_definition.json`); `E=/s05_p1_eval.py` | not recorded; 2.7 min |
| Report and self-test | `E=/s06_report.py`; `E=/s07_selftest_lagrange.py` | 1 min; 2 min |

Compare `results/030_boundary_surrogate/tables.md`, table T3 (1 wrong verdict of 34,895 at
1,000 anchors).

**031_boundary_symbolic** (`experiments/031_boundary_symbolic/README.md`; at most 4 workers;
load average 60 to 110).

| Step | Command | Time |
| --- | --- | --- |
| 0 to 2 | `E=/00_build_table.py`; `E=/01_lagrange_check.py`; `E=/02_collapse.py` | 10 s; 10 s; 1 min |
| 3 | `E=/03_variants.py lagrange`, then `E=/03_variants.py dev` | 16 min; 13 min |
| 4 | `E=/04_hand_forms.py`; `E=/04b_curve_complexity.py` | 3 min |
| P2 | `E=/p2_procedure.py lagrange`, then `E=/p2_procedure.py dev` | 11 min; 15 min |
| 5, 6 | `E=/05_indices_and_curves.py`; `E=/06_figures.py`; `E=/07_constants_remark.py`; `E=/08_determinism_check.py` | 5 min; 1 min |
| 9 | `E=/09_lagrange_effort.py`; `E=/09b_routh_form_loss.py` | 6 min |

Compare `results/031_boundary_symbolic/p2_summary.csv` (0.957 for the formula on the test
blocks) and `determinism_check.csv` (12 repeated searches identical).

**032_boundary_physics** (`experiments/032_boundary_physics/README.md`; at most 4 workers).

| Command | Time |
| --- | --- |
| `E=/01_orbit_table.py roadmap_case2` | 20 s |
| `E=/02_fold_functional.py roadmap_case2` | 4.5 min |
| `E=/03_theta_continuation.py`; `E=/04_neighbour_frequencies.py` | 30 s; 20 s |
| `E=/05_score.py`; `E=/06_extra_checks.py`; `E=/07_p3_check.py` | 2 min; 1 min; 20 s |

Compare `results/032_boundary_physics/score_summary.json`.

**040_continuation** (`experiments/040_continuation/README.md`; load average about 50;
`RFI_040_WORKERS=n` lowers the worker count).

| Step | Command | Run time |
| --- | --- | --- |
| Refinement | `E=/a_refine.py`; `E=/a_refine.py near` | 24 s; 19 s |
| 200 targets | `E=/b_continue_to_targets.py` | 326 s |
| Beyond the catalogue | `E=/c_extend_beyond.py` | 120 s |
| Figure-eight | `E=/d_figure8.py`; `E=/d2_figure8_folds.py` | 1,250 s and 350 s for its two parts (14 s without multiprecision); about 10 s |
| Post-freeze generator, test | `E=/e_generate_postfreeze.py --source liliao_large --subset roadmap_case2 --seed-id liliao_large:roadmap_case2:10.0000_5.0000 --targets-file experiments/040_continuation/postfreeze_test_targets.csv --tag test_case2` | 136 s |
| Tables | `E=/f_report.py` | 1 s |

Compare `results/040_continuation/tables.md` and `figure8_summary.json`. `a_refine.py all` was
started and not completed.

**050_o3_dev** (`experiments/050_o3_dev/README.md` section 2; 5 workers; about 55 minutes wall
for everything).

| Step | Command | CPU time | Output |
| --- | --- | --- | --- |
| 1, 2 | `E=/01_naff_synthetic.py`; `E=/02_controls.py` | about 1 min; seconds | `naff_synthetic.json`; `controls.json` |
| 3 | `E=/03_calibrate.py` | 0.17 h | `calibration.json`, `thresholds.json` |
| 4 | `E=/04_ladder.py` | 0.57 h with step 3 | `runs.jsonl` |
| 5 | `E=/05_recheck.py` | 0.09 h and 0.33 h | `recheck_tol.jsonl`, `recheck_tangent.jsonl`, `recheck_mp.jsonl` |
| 8 | `E=/08_longer.py` | 0.57 h | `runs_long.jsonl` |
| 6, 7 | `E=/06_analyse.py`; `E=/07_cost.py` | 15 s; 1 min | `tables.md`, `summary.json`, `share_table.csv`; `cost_model.json` |

**060_twist_dev** (`experiments/060_twist_dev/README.md`; 4 workers).

| Step | Command | Run time |
| --- | --- | --- |
| 1 | `E=/validate.py` | 49 s (4 to 5 min under load) |
| 2 | `E=/twist_job.py` | under load: 191 s, 840 s and about 3,200 s for its three subsets |
| 3 to 6 | `E=/relabel.py`; `E=/rescue_job.py`; `E=/shift_check.py`; `E=/degenerate_scan.py` | 72 s; 1,548 s; 93 s; 21 s |
| 7, 8 | `E=/summarise.py`; `E=/make_tables.py > results/060_twist_dev/part3_tables.md` | seconds |

**061_twist_stab971** (`experiments/061_twist_stab971/README.md`): `E=/run.py`, 4 workers, 35
minutes. Validation tier; a registry row exists. Compare `summary.json` (160 twists).

**070_regular_pilot** (`experiments/070_regular_pilot/README.md` section 3; 9 workers for
neighbour runs, 4 otherwise).

| Step | Command | Wall time |
| --- | --- | --- |
| Everything | `sh experiments/070_regular_pilot/run_pilot.sh` | 73 min + 2 min |
| One family | `E=/run_regular_test.py --source liliao_large --subset roadmap_case2 --sample-rule stratified_margin --config experiments/070_regular_pilot/config_pilot.json --out results/070_regular_pilot/liliao_large__roadmap_case2` | 41 min (`roadmap_case1`: 31 min) |
| Analysis | `E=/analyse_regular_test.py --config experiments/070_regular_pilot/config_pilot.json --out results/070_regular_pilot/analysis results/070_regular_pilot/liliao_large__roadmap_case2 results/070_regular_pilot/liliao_large__roadmap_case1` | 97 s |
| Checks | `E=/check_conversion.py <run folders>`; `E=/check_labels_version.py <run folders>` | 5 s each |

Compare `results/070_regular_pilot/analysis/summary.json` (table 19 / 13 / 0 / 40 under the
pilot's label).

**071_regular_pilot_verify** (`experiments/071_regular_pilot_verify/README.md` section 3; at
most 6 workers; load average 3 to 8).

| Step | Command | Wall time |
| --- | --- | --- |
| Everything | `sh experiments/071_regular_pilot_verify/run_all.sh` | about 27 min |
| Sample and statistics | `E=/02_sample_and_provenance.py`; `E=/01_stats_recompute.py` | 20 s; 1 to 2 min |
| Re-measurements | `E=/03_recompute_orbits.py`; `E=/04_long_horizon.py`; `E=/04b_long_horizon_y1.py 6` | 313 s; 369 s; about 3 min |
| Tables | `E=/06_compare_recompute.py`; `E=/07_small_checks.py` | seconds |
| Portability | `E=/05_portability.py units benchmarks`; `E=/05_portability.py equal695` | 30 s; 10 min |

Its author ran the steps one by one; `run_all.sh` was not executed end to end (README
section 10).

**080_lockbox, development part** (`experiments/080_lockbox/README.md` sections 5 to 7).

| Step | Command | Run time | Output |
| --- | --- | --- | --- |
| Smoke test on the development family | `bash experiments/080_lockbox/run_all.sh liliao_large roadmap_case2 results/080_lockbox_smoke/liliao_large__roadmap_case2 experiments/080_lockbox/config_smoke.json` | 43 minutes, 6 workers, load average 9 to 12 | `results/080_lockbox_smoke/liliao_large__roadmap_case2/analysis/` |
| Re-analysis of the pilot | `.env/bin/python experiments/080_lockbox/analyse_lockbox.py --config experiments/080_lockbox/config_lockbox.json --run results/070_regular_pilot/liliao_large__roadmap_case2 --out results/080_lockbox_smoke/pilot_reanalysis`, then `E=/compare_with_pilot.py` (the README gives this step in words; the command line follows step 3 of `experiments/080_lockbox/run_all.sh`) | not recorded | `results/080_lockbox_smoke/pilot_reanalysis/pilot_comparison.md` |
| Orbit periodic in the inertial frame | `E=/check_theta0.py` | not recorded | `results/080_lockbox_smoke/theta0_check.json` |

Started a second time, the smoke test must run 0 jobs and skip 51,990 (README section 5). Its
four verdicts are all "uninformative" by design (3 orbits per stratum).

### 4.4 Background notes (optional)

| Note | Command | Run time | Output |
| --- | --- | --- | --- |
| `notes/01_hill_floquet_effective_field.md` | `.env/bin/python notes/01_hill_floquet_checks.py [1..6]` | 4.4 minutes for checks 1 to 5 and 13.7 minutes for checks 5 and 6, at load average about 50 (the note's section "Not verified") | printed |
| `notes/02_index_topology_twins.md` | scripts in `notes/02_support/` (appendix of the note) | under ten minutes | `notes/02_support/run_outputs.txt` |
| `notes/03_kam_normal_form_and_regularity_tests.md` | scripts in `notes/03_support/` | not recorded | `notes/03_support/out_*.txt` |
| `notes/04_red_team_design_review.md` | `.env/bin/python notes/04_red_team_checks.py` | about 90 s | `notes/04_red_team_checks_output.json` |

## 5. What a replicator must know

**Timing.** Almost every run time above was measured while other jobs loaded the machine (load
averages between 3 and 125 on 14 cores are quoted in the READMEs). The READMEs call them upper
bounds; they were not re-measured on a free machine, and a run can take longer: in the
fact-check the whole test suite took 686 s at load average 14 to 20, more than the per-file
times of section 3 add up to (`notes/05_report_part_A_factcheck.md`, section 3). Experiment
004 is the extreme case: 18 minutes against "seconds" (`LOGBOOK.md` entry 2).

**Limits of double precision.**

| Fact | Source |
| --- | --- |
| Most linearly unstable Sofia orbits cannot be followed for one period in double precision | `data/hristov/PROVENANCE.md` |
| Labeller A decides 1,697 of 3,285 audited records in double precision, and none of 530 with a published margin below 1e-6 | `experiments/010_label_audit/README.md` |
| In `equal695`, 86 of 100 sampled orbits are undecided in double precision | `experiments/020_hill_dev/README.md` section 5.0 |
| The published states of `equal695` and `unequal1349` return to themselves only within about 2e-8 to 4e-8; refine before precise work | `data/liliao_planar/PROVENANCE.md` |
| The twist tool does not attempt orbits whose slow angle is below about 2e-4 turns | `experiments/060_twist_dev/README.md` |
| Development-family states miss closure by about 7e-11, which limits the indices to about 1e-9 | `experiments/011_labeller_b/README.md` section 6.2 |

**The neighbour draw.** A neighbour is a function of seed, orbit, distance index and number,
and of the reference state. The basis of the space of allowed displacements is not a
continuous function of that state: the same seed applied to a state that differs by 7e-11
gives another neighbour (`experiments/071_regular_pilot_verify/README.md`, item L9 and defect
D11). The distribution of the draw is unchanged. Consequences:

- Single neighbours can be reproduced only from the stored reference states, the file
  `prep.jsonl` of each run folder (`PROTOCOL.md` section 7).
- If you regenerate `prep.jsonl` on another machine or library build, expect shares to agree
  within binomial noise, not neighbour by neighbour.
- On the campaign's machine, 656 of 656 stored runs were reproduced from the stored states
  (same README, item L5).

**The labeller changed during the development phase.** `src/rfi/labels.py` was replaced while
experiments 020, 060 and 070 ran. Each relabelled afterwards; a fresh run uses the current
file. Check its SHA-256 against `experiments/080_lockbox/FREEZE_MANIFEST.txt`.

**Things that will not reproduce exactly as stored.**

- Files that carry CPU times (`labels.jsonl`, `prep.jsonl`, neighbour files) differ between
  runs in those fields (`experiments/080_lockbox/README.md` section 12).
- Some checks left no output: exploratory checks in experiments 031 and 032 (their "Limits"
  sections), and the earliest comparison log of experiment 011.
- Experiments 001, 002 and 004 print their results; the reference values are in the logbook.

**Worker counts and seeds.** Scripts fix their worker counts (1 to 10) and use single-threaded
linear algebra; results do not depend on the count. The usual seed is 20261224; exceptions are
listed in each README. For the frozen pipeline, the README of experiment 080 says 6 workers
for neighbour runs, while `experiments/080_lockbox/config_lockbox.json` and `LOGBOOK.md`
entry 6 say 10; the config is what runs.

**Which pipeline is the frozen one.** `PROTOCOL.md` section 5 names the scripts of experiment
070 with the configuration of experiment 080. Those scripts cannot run the protocol; the
pipeline is the modified copy in `experiments/080_lockbox/`, whose differences are listed in
`experiments/080_lockbox/CHANGES.md` (`experiments/080_lockbox/README.md` section 4, item 14).

## 6. Sealed-data rules

- **Tiers.** `rfi.catalog.load` strips every stability field from lock-box records unless the
  environment variable `RFI_UNSEAL_LOCKBOX` is set (`src/rfi/catalog.py`). The pipeline scripts
  refuse a subset outside the development tier before loading anything, and `rfi.labels`
  refuses lock-box records on its own (`experiments/080_lockbox/README.md` section 2).
- **Do not set the variable while reproducing sections 2 to 5.** Nothing in this guide needs it.
- **Registry.** Every use of validation or lock-box data is a row of `results/registry.csv`
  (`PROTOCOL.md` section 8). The development phase made four validation-tier uses: experiments
  010, 011 (`audit_angles.py`), 012 (step 6) and 061. A replication repeats them and should log
  them in its own registry.
- **Freeze.** Before a sealed run, `experiments/080_lockbox/verify_freeze.py` compares every
  frozen file with `experiments/080_lockbox/FREEZE_MANIFEST.txt`; the SHA-256 of that manifest,
  of `PROTOCOL.md` and of the configuration are in `LOGBOOK.md` entry 6.
- **Budget.** Three lock-box openings and four iteration rounds in total (`PROTOCOL.md`
  section 8). Opening 1 is the family `liliao_large/nonhier135445`; its command and token are in
  `LOGBOOK.md` entry 6. Its form is
  `RFI_UNSEAL_LOCKBOX=<token> bash experiments/080_lockbox/run_all.sh liliao_large nonhier135445 <output folder>`
  (`experiments/080_lockbox/README.md` section 1).
- **The sealed run.** The run of opening 1, its checks and the replication are described in
  section 7. The outputs under `results/080_lockbox/` were not read when sections 1 to 6 were
  written.
- **A leak to avoid.** 79 lock-box records are also listed in open tiers, where their source
  flags are visible (`results/012_canonical/readme_tables.md`; list in
  `results/012_canonical/lockbox_orbits_in_open_tiers.csv`). Section 2 names
  the data-acquisition scripts that read lock-box flags, and the provenance notes of the
  sources print flag counts of sealed subsets.

## 7. Sealed-data run and replication (added 25 December 2026)

Sections 1 to 6 were written before the sealed run. This section lists, in order, what was run
on the sealed family and after it (`REPORT_part_B.md`): commands, run times and the files to
compare. Sources: the READMEs of experiments 080 to 090, the logs under `results/`, and
`LOGBOOK.md` entries 6 to 10. Where the folder records no command or no run time, this section
says so. Conventions as in section 4: commands are run from the campaign folder, and `E=`
abbreviates the experiment's folder. "Run folder" means
`results/080_lockbox/liliao_large__nonhier135445`. "The variable" means the environment
variable `RFI_UNSEAL_LOCKBOX` of section 6.

The text of this section was drafted in `notes/11_completeness_review.md`, section 9. Before
it was appended, every command, path, file name and number in it was compared with the folder
(does the script exist, does it take those arguments, does the output file hold that value);
what differed was corrected here. Nothing of section 7.2 that needs the variable was executed
for that check, and the variable was never set. Statements read in code and not executed are
marked.

### 7.1 Before you start

| Point | What to know | Source |
| --- | --- | --- |
| Which steps need the variable | steps 1, 2, 4 and 5 of section 7.2: the pipeline of experiment 080 on the sealed family (`run_all.sh`, and `postfreeze.py` when it is called alone) and the script of experiment 081. The analysis (`analyse_lockbox.py`, steps 3 and 6) reads stage files only. Experiments 082, 083 and 084 read the stored stage files of the run folder and load no catalogue. Experiment 090 loads validation-tier and development-tier subsets only. The sentence of section 6, "Nothing in this guide needs it", holds for sections 1 to 6 | docstrings and READMEs of those experiments; `grep` for the variable in `experiments/` and `src/` |
| A second run of opening 1 | it reads sealed data again. Every use of lock-box data is a row of `results/registry.csv`, and the campaign has a budget of three openings (section 6). Ask the owner before repeating steps 1, 2, 4 or 5 | `PROTOCOL.md` section 8 |
| With the variable set, every sealed subset opens | `rfi.catalog.load` tests only that the variable is not empty; it does not compare it with a token. A script that loaded another lock-box subset while the variable is set would receive its stability fields. The scripts of section 7.2 load `liliao_large/nonhier135445` only | `src/rfi/catalog.py`, line 75; `notes/11_completeness_review.md`, finding 2c |
| The freeze check now refuses | `PROTOCOL.md` carries the amendments and no longer equals its line of `experiments/080_lockbox/FREEZE_MANIFEST.txt`. `run_all.sh` calls `verify_freeze.py` first, and that script stops a run on a sealed family when a frozen file differs (read in the code; not executed). Work in a copy of the folder in which `PROTOCOL.md` is replaced by `results/080_lockbox/PROTOCOL_as_frozen_v1.0.md` (SHA-256 `ee879276...e120`, the manifest's line for `PROTOCOL.md`). The other 35 frozen files verify with `shasum -a 256 -c experiments/080_lockbox/FREEZE_MANIFEST.txt` (run again on 25 December 2026: 35 OK, `PROTOCOL.md` FAILED). Only `run_all.sh` makes this check: `run_regular_test.py`, `postfreeze.py` and `run_subset.py`, started one by one, do not consult the manifest, and `analyse_lockbox.py` records the difference as a warning | `LOGBOOK.md` entry 8; `experiments/080_lockbox/verify_freeze.py`; `experiments/080_lockbox/run_all.sh` |
| Do not restart `run_all.sh` to resume | the post-freeze stage "generate" has no mark for "done": it runs every target that is not yet in `postfreeze/generated.jsonl`. A restart would continue over the rest of the 4,226 lattice targets; the whole lattice was put at about 100 CPU hours (read in the code; not executed) | `experiments/080_lockbox/postfreeze.py`; `notes/07_amendment_2_postfreeze_subset.md` |
| Stored inputs that must not be regenerated before experiment 090 | `results/061_twist_stab971/stab971.jsonl`, `results/labels_rung0/liliao_large__roadmap_case2.jsonl` and `data/derived/orbit_index.parquet` are checked by SHA-256, and `prepare_sets.py` refuses a file that differs. The first two carry timing fields, so a regenerated copy is refused; whether a rebuilt index is byte-identical was not tested. All three had their recorded checksums on 25 December 2026 | `experiments/090_replication/config_amendment3.json` (the first file also in `config_replication.json`); `experiments/090_replication/prepare_sets.py` |
| Single neighbours | reproducible only from the stored reference states (`prep.jsonl`), as in section 5 | `PROTOCOL.md` section 7 |
| Machine | as in section 1; other jobs ran throughout (load averages 2.6 to 16 at the starts of the stages of opening 1) | `stages.jsonl` of the run folder |

### 7.2 Opening 1 as it ran (experiments 080 and 081)

| # | Step | Command | Workers | Wall time | Output (in the run folder) | Source |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Freeze check, stages A to G, flags | `RFI_UNSEAL_LOCKBOX=<token> bash experiments/080_lockbox/run_all.sh liliao_large nonhier135445 results/080_lockbox/liliao_large__nonhier135445` | 10 for neighbour runs, 6 otherwise | 8.5 hours: 24 December 23:27:42 to 25 December 07:59:28 | the stage files of the table below; `logs/run_all.log` | `LOGBOOK.md` entries 6 and 7; `config_used.json`; `stages.jsonl`; `logs/run_all.log` |
| 2 | Post-freeze targets and generation (step 2 of the same command) | the same process | 6 | stopped by the coordinator; the stop is not logged. The run left 42 finished targets; `LOGBOOK.md` entries 7 and 8 and Amendment 2 say 38, the count when the cost was read | `postfreeze/targets.json` (4,226 targets); the first 42 lines of `postfreeze/generated.jsonl` | `notes/07_amendment_2_postfreeze_subset.md`; `REPORT_part_B.md` section 4, "Limits" |
| 3 | Frozen analysis, first pass | **not recorded.** Step 3 of `run_all.sh` with another output folder would be: `.env/bin/python experiments/080_lockbox/analyse_lockbox.py --config experiments/080_lockbox/config_lockbox.json --run results/080_lockbox/liliao_large__nonhier135445 --out results/080_lockbox/liliao_large__nonhier135445/analysis_before_postfreeze` | 1 | not recorded; files of 08:31 | `analysis_before_postfreeze/` | `LOGBOOK.md` entry 7 |
| 4 | Seeded subset of the lattice (Amendment 2) | **not recorded.** Of the form `RFI_UNSEAL_LOCKBOX=<token> .env/bin/python experiments/081_postfreeze_subset/run_subset.py`, with the console output sent to `results/080_lockbox/postfreeze_subset_console.log`. The slice 0 to 500 is the default; `run_subset.py 500` and `run_subset.py 0 500` give the same slice | 10 | 3,161 s, from about 08:22 to 09:15. 496 of the 500 targets were run; the other 4 were already in the file. The log's `skipped: 42` counts every target the file already held | 496 lines appended to `postfreeze/generated.jsonl`; `results/081_postfreeze_subset/subset_0_500.json` | `results/080_lockbox/postfreeze_subset_console.log`; `experiments/081_postfreeze_subset/README.md` |
| 5 | Post-freeze scoring | `RFI_UNSEAL_LOCKBOX=<token> .env/bin/python experiments/080_lockbox/postfreeze.py --source liliao_large --subset nonhier135445 --config experiments/080_lockbox/config_lockbox.json --run results/080_lockbox/liliao_large__nonhier135445 --out results/080_lockbox/liliao_large__nonhier135445/postfreeze --stages score` (the manifest records the part from `experiments/080_lockbox/postfreeze.py` on; the script refuses a sealed family without the variable) | 1 | 775 s for the scoring itself; `postfreeze/orbits.jsonl` has the file time 09:15:50 and the manifest was written at 09:28:45 UTC | `postfreeze/orbits.jsonl`, `postfreeze_scores.json`, `postfreeze_predictions.npz`, `MANIFEST.json` | `postfreeze/MANIFEST.json`, keys `command` and `written_utc`; `postfreeze/postfreeze_scores.json`, key `seconds` |
| 6 | Frozen analysis, final | **not recorded.** Step 3 of `run_all.sh` as written would be the command of step 3 above with `--out results/080_lockbox/liliao_large__nonhier135445/analysis` | 1 | not recorded for the run of 09:33; 274 s when repeated into another folder on 25 December | `analysis/verdicts.json`, `tables.md`, `summary.json`, `orbit_table.csv` | `LOGBOOK.md` entry 8; `notes/11_completeness_review.md` section 2 |

**Command lines that were not recorded at the time.** Three command lines of opening 1 are in
no log, note or logbook entry. The table gives for each the command that the code and the
output files imply, not a copy of what was typed:

1. the first analysis (step 3; output `analysis_before_postfreeze/`, file time 08:31);
2. the start of `experiments/081_postfreeze_subset/run_subset.py` (step 4; its output file
   has the file time 08:22:24);
3. the final analysis (step 6; output `analysis/`, file time 09:33).

Also not recorded: how and when the first generation run (step 2) was stopped, and how the
console output of steps 1 and 4 was sent to `results/080_lockbox/opening1_console.log` and
`results/080_lockbox/postfreeze_subset_console.log`. `logs/run_all.log` of the run folder holds
the output of step 1 and the first line of step 2 and nothing of steps 3 to 6. Two command
lines are recorded: step 1 in `LOGBOOK.md` entry 6, and step 5 in `postfreeze/MANIFEST.json`
(without the interpreter and the variable). On 25 December 2026 at 12:44 two more lines, a
Python `resource_tracker` warning, were appended to `opening1_console.log` and to
`logs/run_all.log`; they are not part of the run. The time is that at which worker processes
left over from step 2 were ended (`notes/11_completeness_review.md`, finding 11, describes
those processes; the cause of the two lines is inferred, not recorded).

The token and the full command of step 1 are in `LOGBOOK.md` entry 6; the token is also in
`results/opening1_token.txt`. Steps 3 and 6 read stage files only and need no variable. **The
cheapest check of the verdict table is therefore step 6 alone, with `--out` pointing at a new
folder:** it must reproduce `analysis/orbit_table.csv` byte for byte, and the other three files
up to one warning that `PROTOCOL.md` differs from the freeze manifest (done on 25 December;
`notes/11_completeness_review.md` section 2). Experiments 082, 083 and 084 read the folder of
step 3 (`analysis_before_postfreeze/`), so a re-run must produce it; the pipeline as documented
writes only `analysis/`. The two `tables.md` differ only in the post-freeze rows
(`REPORT_part_B.md` section 8, item 8), and the two `orbit_table.csv` are byte-identical
(`experiments/083_opening1_remeasure/README.md` section 7; compared again on 25 December).

The 538 post-freeze targets are the 42 of step 2 and the 500 of step 4, 4 of which are in both
(`postfreeze/generated.jsonl`, 538 lines; `results/081_postfreeze_subset/subset_0_500.json`).
**The 42 early targets cannot be regenerated on purpose.** No script selects them: they are the
targets `t00000` to `t00041`, the first of the lattice in the order of `targets.json`, which the
interrupted run happened to have finished. A re-run from an empty `generated.jsonl` that uses
step 4 alone gets 500 targets, and its post-freeze counts will differ from the stored ones.
Details: `experiments/081_postfreeze_subset/README.md`.

Stages of step 1 (`stages.jsonl` of the run folder; CPU seconds per stage are in
`REPORT_part_B.md` section 1):

| Stage | Jobs | Wall seconds | Writes |
| --- | --- | --- | --- |
| labels | 135,445 | 1,753 | `labels.jsonl`, `labels_summary.json` |
| sample (with the ladder for 32 undecided orbits) | 417 orbits | 15 | `sample.json`, `ladder.jsonl` |
| labeller B | 417 | 40 | `labeller_b.jsonl` |
| prep | 417 | 108 | `prep.jsonl` |
| neighbours | 133,440 | 19,354 | `neighbours.jsonl` |
| re-checks | 33,360 at the looser tolerance; 144 runs of 500 periods (72 at 113 bits and their 72 twins in double precision) | 6,229 | `recheck_tol.jsonl`, `recheck_mp.jsonl` |
| conversion | 141 | 118 | `conversion.jsonl` |
| mode-wise | 5,184 | 2,357 | `modewise.jsonl` |
| C1-K | 417 | 11 | `hcompress.jsonl` |
| P1 and baselines | one process | 721 | `hboundary.json`, `hboundary_predictions.npz` |
| flags | one read | under 1 | `flags.json` |

Compare:

| Quantity | Value | File |
| --- | --- | --- |
| Labels of the family | 13,315 linearly stable, 121,213 linearly unstable, 917 undecided | `labels_summary.json` of the run folder |
| Post-freeze targets | 139 generated, 335 not reached, 64 seed refinements failed; of the 139 generated orbits, 135 linearly unstable and 4 linearly stable | `postfreeze/MANIFEST.json`, keys `status_counts`, `verdict_counts` |
| The four verdicts | H-regular not met, H-graded met, H-boundary uninformative, H-compress not met | `analysis/verdicts.json`; `LOGBOOK.md` entry 8 |
| Files with timing fields | `labels.jsonl`, `prep.jsonl`, the neighbour files and `generated.jsonl` differ between runs in those fields | `experiments/080_lockbox/README.md` section 12 |

### 7.3 Checks of opening 1 (experiments 082, 083, 084)

None of the three loads a catalogue or needs the variable. Each sets
`PYTHONDONTWRITEBYTECODE` itself or asks for it.

**082_opening1_recompute** (`experiments/082_opening1_recompute/README.md` section 3).
`bash experiments/082_opening1_recompute/run_all.sh`: six scripts in order, one process,
84 s wall in all (`exact_bound.py` 2 s, `recompute.py` 35 s, `recompute_extras.py` 25 s,
`check_sample_draw.py` 4 s, `checks_exploratory.py` 10 s, `compare.py` 1 s; the single times
are rounded in the README). Compare `results/082_opening1_recompute/comparison.md`: 220
quantities, 210 equal, 4 equal within the noise of the resampling, 6 without a counterpart,
none different. It compares with `analysis_before_postfreeze/` and does not cover the
post-freeze part.

**083_opening1_remeasure** (`experiments/083_opening1_remeasure/README.md` section 1; seeds:
selection 83083083, new neighbours 83000001).

| Step | Command | Workers | Wall time |
| --- | --- | --- | --- |
| Selection; check of 4 stored neighbours | `E=/select_orbits.py`; `E=/run_remeasure.py --check` | 1 | not recorded |
| Part 2: 832 runs of 8,000 periods | `nice -n 10 .env/bin/python experiments/083_opening1_remeasure/run_remeasure.py --part 2 --workers 3` | 3 | 4,711 s (3.69 CPU hours) |
| Linear predictions | `nice -n 10 .env/bin/python experiments/083_opening1_remeasure/departure_linear.py --workers 1`; the same with `departure_linear_part2.py` | 1 | 1,788 s; 294 s |
| Part 1: 4,608 runs of 2,000 periods | `nice -n 10 .env/bin/python experiments/083_opening1_remeasure/run_remeasure.py --part 1 --workers 4` | 1, then 4 | about 42 minutes, then 2,827 s (3.76 CPU hours) |
| Tables | `E=/analyse_part1.py`; `E=/analyse_part2.py`; `E=/analyse_part3.py` | 1 | under 1 minute each |

Compare `results/083_opening1_remeasure/part1_summary.json` (key `Y.primary.Y_differs`: 0 of
24 orbits) and `part2_summary.json` (key `totals.primary.Y_changed_2000_to_8000`: empty;
13 orbits). Part 3 is exploratory.

**084_opening1_diagnosis** (`experiments/084_opening1_diagnosis/README.md` section 2;
exploratory and post hoc; seed 20261226). Until 25 December 2026 the README gave the commands
after a `cd` into the folder, where a relative interpreter path does not resolve; it was
corrected on that day. The scripts take their paths from their own location, so the form below
works from the campaign folder (read in the code; the scripts were not run again). In this
order:

| Step | Command | Workers | Wall time | Writes (in `results/084_opening1_diagnosis/`) |
| --- | --- | --- | --- | --- |
| 1 | `E=/d00_build_table.py` | 1 | 4 s | `orbits.json`, `neighbours_compact.npz`, `d00_check.json` |
| 2 | `E=/d01_linear_departure.py` | 2 | 112 s | `linear_departure.json` |
| 3 | `E=/d03_unstable_regular.py` | 1 | 6 s (16 s at first) | `family_labels.npz`, `q2_summary.json`, `q2_tables.md` |
| 4 | `E=/d02_regular_failures.py` | 1 | 14 s | `q1_summary.json`, `q1_tables.md`, `q1_linearly_stable_orbits.csv` |
| 5 | `E=/d04_second_solution.py` | 2 | 299 s | `q2_second_solution.json`, `q2_second_solution.md` |
| 6 | `E=/d05_calibration.py` | 1 | 3 s | `q3_summary.json`, `q3_tables.md` |
| 7 | `E=/d06_graded_scores.py` | 1 | 42 s | `q4_summary.json`, `q4_tables.md` |
| 8 | `E=/d07a_hcompress_larger_K.py` | 1 | 402 s | `hcompress_larger_K.jsonl` |
| 9 | `E=/d07_tables_audit.py` | 1 | 28 s | `q5_summary.json`, `q5_tables.md` |
| 10 | `E=/d08_figures.py` | 1 | 6 s | `experiments/084_opening1_diagnosis/figures/` (six PNG) |

Compare `d00_check.json` (key `all_equal`: true): the 2 x 2 tables of step 1 equal those of the
frozen analysis.

### 7.4 Replication of the graded result (experiment 090)

No variable is needed. The use of `hristov/stab971` is a validation-tier use; its two rows are
in `results/registry.csv`, and `prepare_sets.py` refuses without them. A replication logs its
own rows.

**Amendment 1: sets R3 and R2** (`experiments/090_replication/README.md` sections 3 and 7;
4 workers at niceness 10; seed 20261225 for the draw of R3).

| Step | Command | Wall time |
| --- | --- | --- |
| R3 | `nice -n 10 .env/bin/python experiments/090_replication/prepare_sets.py R3`; then `run_neighbours.py R3` in the same form | 15 s; 3,103 s (3.26 CPU hours) |
| R2 | the same two scripts with `R2` | 1 s; 1,592 s (1.66 CPU hours) |
| Analysis | `nice -n 10 .env/bin/python experiments/090_replication/analyse_replication.py` | 23 s |
| Checks | `E=/check_headline_numbers.py`; `E=/check_analysis_against_080_smoke.py` | 1 s; 7 s |

Compare `results/090_replication/analysis/tables.md`: R2 met with S4 minus S0 = 0.466
[0.109, 0.771]; R3 uninformative (33 of 48 above the ladder). R1 was not run.

**Amendment 3: sets R4 and R2b** (same README, sections 11.4 and 11.9; 8 workers at niceness 5;
`config_amendment3.json` is the default configuration of these sets; seed 20261226 for the
draw of R4).

| Step | Command | Wall time |
| --- | --- | --- |
| R4 | `nice -n 5 .env/bin/python experiments/090_replication/prepare_sets.py R4`; then `run_neighbours.py R4` in the same form | 13 s; 43 s for a first start with `--first 2`, then 992 s (2.24 CPU hours) |
| R2b | the same two scripts with `R2b` | 2 s; 8,411 s (18.30 CPU hours; the budget of 60 was not reached) |
| Analysis | `nice -n 5 .env/bin/python experiments/090_replication/analyse_amendment3.py` | 49 to 54 s |
| Check | `nice -n 5 .env/bin/python experiments/090_replication/check_headline_amendment3.py` | 3 s |

Compare `results/090_replication/analysis_amendment3/tables.md`, primary label:

| Set | Orbits | Spearman(S2, rho_50) | Spearman(S4, rho_50) | Spearman(S0, rho_50) | Verdict for S2; for S4 |
| --- | --- | --- | --- | --- | --- |
| R2b | 101 | 0.425 [0.227, 0.593] | 0.114 [-0.097, 0.309] | -0.281 [-0.448, -0.107] | met; not met |
| R4 | 48 | 0.940 [0.879, 0.965] | 0.932 [0.864, 0.962] | -0.209 [-0.541, 0.101] | met; met |

`analysis_amendment3/check_headline.json` must say `equal_to_summary: true` in each of its four
entries (two sets, two labels), and `check_against_stored_R2_R3.json` a largest difference of 0
over 174 numbers.

### 7.5 Notes 06 to 11

| Note | What it is | To repeat it |
| --- | --- | --- |
| `notes/06_amendment_1_replication_plan.md`, `notes/07_amendment_2_postfreeze_subset.md`, `notes/08_amendment_3_replication_extension.md` | the amendments as files; the same text is in `PROTOCOL.md` | nothing to run. Experiment 090 recorded the SHA-256 of notes 06 and 08 before their time stamps were corrected, so the recorded values differ from the files (`LOGBOOK.md` entry 9, disclosure 1; `REPORT_part_B.md` section 8, item 10) |
| `notes/09_report_part_B_factcheck.md` | fact-check of `REPORT_part_B.md` in its version of 10:26 (608 lines): 1,105 items | its short scripts were not kept; the note names the file behind each number |
| `notes/10_report_top_factcheck.md` | fact-check of `REPORT.md` in its version of 12:15 (143 lines): 113 items, 49 not OK | as above |
| `notes/11_completeness_review.md` | review of the folder for completeness and replicability, with the checks that were run | its section 2 lists the commands |
| `notes/external/` | copies of two items of the parent repository that the logbook cites: the page the campaign started from and the Fourier tables of the figure-eight orbit | nothing to run; `notes/external/README.md` gives the origin, the date of the copy and the checksums |

### 7.6 What changed in the folder on 25 December 2026, and which statements of sections 1 to 6 it affects

Sections 1 to 6 are kept as they were written on 24 December. The table lists their statements
that no longer describe the folder.

| Where | What it says | What holds since 25 December 2026 |
| --- | --- | --- |
| Section 3, last paragraph | the campaign folder has no `pytest.ini` of its own; running the tests with a copy of the folder alone "was not tried" | the campaign folder has a `pytest.ini` (test folder, import mode `importlib`, strict markers, and `-p no:cacheprovider`, so the option need not be typed). `.env/bin/python -m pytest tests -q` from the campaign folder: 295 passed in 81 s on 25 December 2026, with the campaign folder as pytest's root and no `.pytest_cache` written. Earlier the same day, without that file: 295 passed in 74 s under pytest's defaults and in 94 s under the parent repository's file (`notes/11_completeness_review.md`, section 2) |
| Section 4.1, rows 001, 002 and 004; section 4.2, heading and rows 000 to 004; section 5, "Experiments 001, 002 and 004 print their results" | no README; output printed only; run times not recorded | each of the folders `experiments/000_prototype_figure8`, `001_clock`, `002_routh_symbolic`, `003_dev_labels` and `004_K_truncation` has a README. The five print-only scripts were run once on 25 December 2026 and their output is stored (table below). `proto.py` of experiment 000 was not run again: it overwrites `proto_results.json` |
| Section 1, step 1 | the folder does not record a build of the environment from the lock files | a rebuild from `env/lock.yml` was tested on 25 December 2026 and is recorded in `env/REBUILD_TEST.md`, with its command and a run of the 295 tests (written by the coordinator; not repeated for this section) |
| Section 4.2, last paragraph | `label_dev.py` loads through the source's own loader, not through `rfi.catalog` | since 25 December 2026 at 12:58 the script loads through `rfi.catalog` and refuses a subset outside the development tier (read in the code; not executed). The stored label file was written by the earlier version |
| Section 5, "Worker counts and seeds" | the README of experiment 080 says 6 workers for neighbour runs | that README was corrected to 10; its status line and its note on resuming were corrected too (`notes/11_completeness_review.md`, finding 12) |
| Section 6, second item | "Nothing in this guide needs it" | true for sections 1 to 6; steps 1, 2, 4 and 5 of section 7.2 need the variable |
| Section 4.3, experiment 012, step 5 | `E=/03_validate_rules.py` | as written on 24 December the script read `data/liliao_large/duplicate_check.json`, which was moved to `data/liliao_large/sealed/` that evening, so the step would have stopped with a missing-file error (`notes/11_completeness_review.md`, finding 4). Repaired on 25 December 2026: part F of the script now reads `data/liliao_large/duplicate_groups_ids.json`, a copy that holds only the record ids of each duplicate group (381 groups, 764 ids), written by `data/strip_sealed_copies.py`. The script compiles; it was not run again, because it overwrites `results/012_canonical/validation_rules.json` |
| Section 2, "Check the downloads" and "Things to know about the data step" | stored validation outputs beside the loaders; one file with lock-box flags moved to `data/liliao_large/sealed/` | on 25 December 2026 at 12:55 seven more stored outputs that held stability data of lock-box subsets were moved, byte for byte, into `data/liliao_large/sealed/`, `data/hristov/sealed/` and `data/liliao_planar/sealed/`. At each old path lies a copy from which the records and summaries of lock-box subsets are removed (script `data/strip_sealed_copies.py`; it has a `--check` mode). The acquisition scripts were changed so that a new run no longer reads or stores stability data of lock-box subsets. `data/SEALED_FILES.md` lists every such file with its checksum, the state of each script, two changes that wait for the next freeze because they touch frozen files, and the rule: do not open these files before the opening of their subset. The `sealed/` folders are kept out of version control by the folder's ignore file |

Stored output of the print-only scripts (first line of each file: command, date, wall time,
exit status, load average):

| Script | Stored output | Wall time on 25 December 2026 |
| --- | --- | --- |
| `experiments/000_prototype_figure8/check_lib.py` | `results/000_prototype_figure8/stdout_check_lib.txt` | 7 s |
| `experiments/000_prototype_figure8/proto_mp.py` | `results/000_prototype_figure8/stdout_proto_mp.txt` | 8 s |
| `experiments/001_clock/clock_proto.py` | `results/001_clock/stdout_clock_proto.txt` | 14 s |
| `experiments/002_routh_symbolic/routh_from_tidal_table.py` | `results/002_routh_symbolic/stdout_routh_from_tidal_table.txt` | 6 s |
| `experiments/004_K_truncation/k_trunc_fig8.py` | `results/004_K_truncation/stdout_k_trunc_fig8.txt` | 132 s at load average 10 to 20 (54 s earlier the same day at about 5; 18 minutes on 24 December) |

The stored numbers equal those of `LOGBOOK.md` entries 1 and 2 after rounding. One number is
not reproducible in its last digit: the difference between the two routes at 40 harmonics in
`check_lib.py` (6.1e-13 in the stored copy, 4.7e-13 earlier the same day, 6e-13 in the
logbook). Not stored anywhere: the eigenvalues of the constant term of the figure-eight's tidal
table, which `proto.py` prints and does not write to `proto_results.json`
(`experiments/000_prototype_figure8/README.md`).

Also added on 25 December 2026: `experiments/081_postfreeze_subset/README.md` (the docstring of
`run_subset.py` was corrected to match the code; the code is unchanged), and corrections in the
READMEs of experiments 082 (the final verdict of H-boundary exists), 084 (commands) and 090
(title).

## 8. Round 3: the registered test of a predicted radius (added 26 December 2026; development phase)

**Status when this section was written: DEVELOPMENT PHASE.** Round 3 is not frozen and no test orbit has been prepared, predicted or measured. Everything a replicator can run today runs on development orbits (orbits measured before the freeze). The binding text is `PROTOCOL_ROUND3.md`; where this section and the protocol differ, the protocol holds.

**Terms.** *Linearly stable*: verdict of labeller A (`src/rfi/labels.py`). *Manifest*: `ROUND3_FREEZE_MANIFEST.txt`, the list of frozen files with their SHA-256 (a checksum), written by the coordinator at the freeze. *Seal*: the SHA-256 of the three checksums that fix the predictions of one test set before its neighbour runs. *Rehearsal*: a run of the whole pipeline on development orbits.

### 8.1 Where things are

| What | Where |
| --- | --- |
| Protocol of the test | `PROTOCOL_ROUND3.md` |
| Pipeline, configs, tests, list of files to freeze | `experiments/110_round3_test/` (`README.md` there gives every command with its run time) |
| Guard through which round 3 loads catalogue data | `src/rfi_r3/catalog_round3.py`; tests `tests/test_catalog_round3.py` |
| Statistics, simulated pass marks, stand-in tables | `experiments/112_round3_stats/`, `results/112_round3_stats/`; design note `notes/13_round3_statistics.md` |
| Development experiments behind the rule | experiments 100 to 106 and 111 to 118, each with a README |
| The three adversarial reviews and the response | `notes/14_round3_redteam_*.md`, `notes/15_round3_review_response.md` |
| The last check before the freeze (a trial of the test path in scratch copies, a check of the repairs, a cold read of the protocol) and the response | `notes/16_prefreeze_testpath.md`, `notes/16_prefreeze_repairs.md`, `notes/16_prefreeze_coldread.md`, `notes/17_prefreeze_response.md` |
| Rehearsal on record | `results/110_round3_test/rehearsal_dev_v4/` (made with the code as it stands after the last check; `rehearsal_dev_v3/` is the one before it) |

### 8.2 What can be run before the freeze

From the campaign folder, with `export PYTHONDONTWRITEBYTECODE=1; unset RFI_UNSEAL_LOCKBOX; PY=.env/bin/python; E=experiments/110_round3_test`. The variable `RFI_UNSEAL_LOCKBOX` is never set in round 3; every module of the pipeline stops if it is.

| Step | Command | Run time on the campaign's machine |
| --- | --- | --- |
| Tests of pipeline, guard and protocol | `$PY -B -m pytest $E/test_r3_pipeline.py $E/test_r3_ext.py $E/test_r3_protocol.py $E/test_r3_repair.py tests/test_catalog_round3.py -q -p no:cacheprovider` | about 1 minute, one process |
| Tests of the analysis script | `$PY -B -m pytest experiments/112_round3_stats/test_r3_analyse.py -q -p no:cacheprovider` | 2 s |
| The lists of the six sets (ids only) | `$PY -B $E/r3_run.py --config $E/config_round3.json --stage sets` | about 10 s |
| The rehearsal on development orbits, from empty folders | `for s in dev_opened dev_R4 dev_R3 dev_L dev_H dev_U; do nice -n 5 $PY -B $E/r3_run.py --config $E/config_rehearsal.json --set $s --stage all --workers 3; done`, then `$PY -B $E/r3_dev_checks.py rehearsal` | about 35 minutes with 3 worker processes |
| Simulated pass marks | `experiments/112_round3_stats/README.md` section 4, steps 1 to 7 | a few minutes, one process |

To repeat the rehearsal, empty `results/110_round3_test/rehearsal_dev_v4/` or point `out_root` of a copy of the rehearsal config to another folder inside the campaign folder. The pipeline never replaces fixed predictions: a second start of stage 1 in a folder that holds `predictions.sha256` compares and rewrites nothing.

### 8.3 What cannot be run before the freeze

Every stage of `r3_run.py` with `config_round3.json` other than `--stage sets` is refused until the manifest exists and every file it lists has the listed checksum. A second lock refuses every id of a test list whatever the config says. Do not write the manifest to try the commands: that is the coordinator's act, and it is the moment from which the test orbits may be touched. The command sequence of the frozen test is in `PROTOCOL_ROUND3.md` section 8.4, which holds where another file differs. Since the last check before the freeze the analysis script `r3_analyse.py` also refuses a config of phase "test" while the manifest does not hold, when it is called directly (before that check, `r3_analyse.py --conclude` with the registered config ran without a manifest and created the output folder of the test; it was never run so in the campaign folder).

### 8.4 What a replicator must know

- Results are reproducible byte for byte on the campaign's machine and environment, for any number of worker processes from 1 to 12 (shown on development orbits for 1, 3, 5, 8, 10 and 12; `PROTOCOL_ROUND3.md` section 8.4). The number is free and is recorded by the pipeline for every start of every stage. On another kind of machine, or with another build of the numerical libraries, the trailing digits of the predicted radius and every neighbour draw can differ (`PROTOCOL_ROUND3.md` section 10.8).
- Part of the tests read stored result files of the rehearsal and of the development checks; without the `results/` folder those cases are skipped.
- No orbit of the family hpro114 (set U) may be computed on before the freeze, pilot orbits included. The folder `results/114_unseen_family/prograde/` is not to be opened except through the generator's own check of its stored list. One more reader exists and a replicator should know it: the id searches of the catalogue sets (`r3_sets.scan_results`; they run at the list stage, in the registered tests, and in a test run at every start of stage 1 of A, D and set C2) read every file under `results/` as bytes, the 14 files of that folder among them, and keep only id strings of the three catalogue families; no such string occurs there, and nothing of the family is stored, printed or computed by them (`notes/16_prefreeze_repairs.md`; `PROTOCOL_ROUND3.md` sections 6.1 and 6.7).
- After the freeze, files that name orbits of a test set are written under `results/110_round3_test/` only, and no folder is added under `results/`: the seals of sets A, D and set C2 hold counts of the id search, and a later start of stage 1 would otherwise stop (`PROTOCOL_ROUND3.md` section 8.4, steps 1 and 6).

## 9. Round 3: the registered test and its recomputation (added 27 December 2026)

**Status when this section was written.** Round 3 was frozen on 26 December 2026 at 15:21:44 GMT, the test was run once from 26 December 15:22:34 GMT to 27 December 04:16:43 GMT, and its conclusion became final on 27 December after an independent recomputation (`LOGBOOK.md` entries 19 to 22). This section tells a reader who was not there how to check the freeze, the seals and the record of the run, how to repeat the recomputation, and how to run the whole test a second time. The binding text is `PROTOCOL_ROUND3.md`; where this section and the protocol differ, the protocol holds. Section 8 above describes the folder as it was before the freeze; section 9.9 lists its statements that no longer describe the folder.

**The result is not restated here.** It stands, in the fixed sentences of the frozen script, in `results/110_round3_test/test_run/r3_conclusion.md`: the pattern is "seen families only", and the verdicts are `A: met; A-orbit: met; D: met; C2: met; L: met; H: met; U: uninformative`. Quote from that file and from the six reports `results/110_round3_test/test_run/<set>/analysis/r3_analysis_<set>.md`. What was measured is "regular over 2,000 periods", and nothing longer.

### 9.1 Terms used in this section

Each term is defined in `PROTOCOL_ROUND3.md` section 2 or in the section named; this list is a reminder for a reader who arrives here first.

- **Repeating orbit, neighbour, cloud.** A repeating orbit is a planar motion of three point masses that returns to its starting state after one period, up to a rotation. A neighbour is a motion started at a scale-free distance rho from a point of the orbit, with the energy and the angular momentum of the orbit. The cloud is the set of neighbours of one orbit at one distance (32 per distance in this test). A distance that is measured is called a rung; the list of rungs of a set is its ladder.
- **Regular.** A neighbour is regular over 2,000 periods when it reaches 2,000 periods of the orbit without a close approach, an escape or a step limit, conserves energy to a relative 1e-9, has a chaos indicator (MEGNO) of at most 3, and strays at most 3 times as far from the orbit as its linearised motion does (protocol 5.2).
- **Linearly stable.** The frozen program `src/rfi/labels.py` finds that no small displacement in the plane grows exponentially, to lowest order.
- **rho_50, the measured radius.** The lowest distance at which the share of regular neighbours of an orbit falls through one half (protocol 5.4).
- **P, the predicted radius.** A number computed from the orbit alone, before any neighbour of it is run: P = min(rho_geo, 1.41 / E_perp), where rho_geo is computed from the stability angles of the orbit, its twist and its linearised motion (protocol 3.3) and E_perp from the shape of the orbit and the same linearised motion (protocol 3.4).
- **The rule.** "At least half of a cloud of neighbours at distance rho is regular over 2,000 periods exactly when the orbit is linearly stable and rho <= P" (protocol 3.5).
- **In scope.** An orbit about which the rule makes a statement: linearly stable, and meeting the four further conditions of protocol section 4. The deciding statistics use in-scope orbits only.
- **x.** log10(measured rho_50 / P) of one orbit. x below 0 means that the prediction is too generous.
- **Near pair.** A pair of an orbit and a rung that lies within half a decade of the measured radius of that orbit. The rule is right for the pair when it says "regular" exactly where at least half of the cloud is regular.
- **Bar.** A threshold for one statistic of one set, written into the protocol before the test (protocol 7.3 lists the thirteen deciding bars). A set "met its registered bars" when every one of its bars holds.
- **Uninformative.** The verdict of a set for which a condition of protocol 7.6 holds, so that its statistics decide nothing. Such a set is reported by its own sentence; it is counted neither with the sets that met their bars nor with sets that missed them.
- **Freeze, manifest.** The freeze is the act of writing `ROUND3_FREEZE_MANIFEST.txt`, the list of 93 files with their SHA-256 (a checksum). From that moment no listed file changes, and only from that moment may anything be computed on a test orbit.
- **Seal.** The SHA-256 of the three checksum lines that fix the predictions of one set before any of its neighbours is run: the checksums of `predictions.csv`, of `selection.json` and of the preparation rows of the selected orbits (protocol 8.4, step 1).
- **Test orbit, set.** An orbit of one of the six lists A, D, C2, L, H, U of protocol section 6, on which nothing was computed before the freeze.

### 9.2 Where things are

| What | Where |
| --- | --- |
| Protocol of the test (design, bars, fixed sentences, limits) | `PROTOCOL_ROUND3.md` (sections 7.10 and 11 and Appendix C for the sentences; section 10 for the limits) |
| The freeze | `ROUND3_FREEZE_MANIFEST.txt`; its checksum and time in `LOGBOOK.md` entry 19 |
| The six seals, logged before any neighbour run | `LOGBOOK.md` entry 20; copy in `notes/18_test_run_commands/seals.txt` |
| The record of the run (every start, checksums of the record files) | `LOGBOOK.md` entry 21; `notes/18_test_run_commands/runlog.tsv`, the two driver scripts and `console/` there |
| The report of the test, for the owner | `REPORT_round3.md` (sections 1, 5 and 6 first; it replaces `REPORT_round3_status.md`); a short section at the head of `REPORT.md` gives the result |
| The result: overall conclusion and the sentence of each set | `results/110_round3_test/test_run/r3_conclusion.md` and `.json` |
| Every statistic of a set | `results/110_round3_test/test_run/<set>/analysis/r3_analysis_<set>.md` and `.json` |
| Raw records of a set | `results/110_round3_test/test_run/<set>/`: `predictions.csv`, `selection.json`, `predictions.sha256`, `prep.jsonl`, `neighbours.jsonl`, `neighbours_long.jsonl` (sets D and U), `recheck_tol.jsonl`, `orbit_table.csv`, `share_curves.csv`, `stage_starts.jsonl`, `stages.jsonl` |
| The independent recomputation (step 5 of protocol 8.4) | code `experiments/119_round3_recompute/` (its `README.md`); five reports `results/110_round3_test/recompute/<label>/REPORT.md`; `LOGBOOK.md` entry 22 |
| Analyses that the protocol does not name (they decide nothing) | `results/110_round3_test/exploratory/` |
| One row per set, one for the conclusion, one for the recomputation | `results/registry.csv`, the eight rows dated 2026-12-27 |
| Task texts of the agents of the recomputation | `notes/workflow_tasks/rf-influence-round3-recompute-wf_89c19024-b6b.js` |

`REPORT_round3_status.md` is the interim status written before the freeze. It is out of date and holds no result of the test.

### 9.3 The rule for the original folder

**Never start `experiments/110_round3_test/r3_run.py` or `experiments/110_round3_test/r3_analyse.py` in the original campaign folder.** The test was run once and its folder `results/110_round3_test/test_run/` is the record. A start there computes no new neighbour, but it writes into the record: a start of stage 1 rewrites `config_used.json` and adds a line to `stage_starts.jsonl` and to `stages.jsonl`, and the stages `tables` and `analyse` and the option `--conclude` write their files again (protocol 8.4). After that the stage logs no longer hold the 5, 6, 5, 5, 5 and 6 lines that the recomputation counted, and the file times no longer show that nothing was touched after the run. Everything in sections 9.4 and 9.5 reads and writes nothing. Sections 9.6 to 9.8 write files; where they must be written is said in each.

Three further rules hold in the original folder and in any copy:

- `RFI_UNSEAL_LOCKBOX` is never set, no file under `data/*/sealed/` is opened, and no loader is run as a program (protocol 8.5).
- A file that names an orbit of a test set is written under `results/110_round3_test/` only, and no folder is added under `results/` (protocol 8.4, steps 1 and 6): the seals of sets A, D and C2 hold counts of a search for orbit ids under `results/`, and a later start of stage 1 in a copy would otherwise stop.
- Every command exports `PYTHONDONTWRITEBYTECODE=1` and calls `.env/bin/python -B`, so that no `__pycache__` folder appears beside frozen code.

### 9.4 Verify the freeze and the six seals

From the campaign folder. Nothing is written. Run time: a few seconds.

```
T=results/110_round3_test/test_run
shasum -a 256 ROUND3_FREEZE_MANIFEST.txt
shasum -a 256 -c ROUND3_FREEZE_MANIFEST.txt | grep -c ': OK$'
shasum -a 256 -c ROUND3_FREEZE_MANIFEST.txt | grep -v ': OK$'
grep -v '^#' experiments/110_round3_test/FREEZE_FILES.txt | grep -v '^$' | diff - <(cut -c67- ROUND3_FREEZE_MANIFEST.txt) && echo "same paths, same order"
for s in A D C2 L H U; do printf '%s %s\n' $s "$(head -3 $T/$s/predictions.sha256 | shasum -a 256 | cut -d' ' -f1)"; done
for s in A D C2 L H U; do printf '%s %s\n' $s "$(head -3 $T/$s/predictions.sha256 | shasum -a 256 | cut -d' ' -f1)"; done | diff - notes/18_test_run_commands/seals.txt && echo "six seals equal seals.txt"
for s in A D C2 L H U; do ( cd $T/$s && head -2 predictions.sha256 | shasum -a 256 -c - ); done
grep -o 'd388f8ac[0-9a-f]*' $T/r3_conclusion.md | sort | uniq -c
```

What must come out (each line was run for this guide on 27 December 2026 and gave this):

| Command | Output |
| --- | --- |
| line 2 | `d388f8ac7f0cc9db6387a89bd208d27f954ffbad6b743522338d4f98ad9930eb  ROUND3_FREEZE_MANIFEST.txt`, the value of `LOGBOOK.md` entry 19 |
| line 3 | `93`: every one of the 93 listed files has its listed checksum |
| line 4 | nothing |
| line 5 | `same paths, same order`: the manifest lists the files of `FREEZE_FILES.txt` and no other |
| line 6 | the six seals of `LOGBOOK.md` entry 20: A `13573e0a570ae723589b8ebae42c04feb02ed9b79b46cffa3f6c3580bf979da5`; D `437ef564a579d43ed4b86716b4524f9b511ea14f3f65530ec72f9bead69099d9`; C2 `1cbd735cf0df4e77dfb8b69d062fab5c7574bedf8a253e8cd4858678a247d13e`; L `f51371313452026bfc251371f717f885a38177927d1706dbf772709cf5c2bfd2`; H `cfc8da49ffc5951b3d782c4e5bbeb85f9b4a360f57882c813e2a67deb8dbfd02`; U `9110bf70baf2cc9d979170af0a92b7316d6e5dd152d99e3770e0ce668244ec66` |
| line 7 | `six seals equal seals.txt` (the file from which the driver script took the option `--seal` of every later stage) |
| line 8 | twelve lines, `predictions.csv: OK` and `selection.json: OK` for each set: the two files are those that were hashed before the neighbour runs |
| line 9 | `6` and the checksum of line 2: the conclusion carries one manifest checksum for the six sets |

Compare the six seals of line 6 by eye with the table of `LOGBOOK.md` entry 20 and with the line "Seal of the fixed predictions of each set" of `r3_conclusion.md`. The logbook is the anchor: the seals were written into it before the first neighbour run (entry 20, and the coordinator's statement on the order in entry 22). No checksum protects `LOGBOOK.md`; protocol 8.3 says so, and the copies that the runs wrote themselves (`seals.txt`, the console logs, `stages.jsonl`) carry the same six values.

The third checksum line of each set covers the preparation rows of the selected orbits: for each selected entry of `selection.json`, in the order of the file, the reference state and the scales from which every neighbour of that orbit starts. Its byte form is that of the frozen function `r3_lib.prep_digest`. The lines below write it again and print checksums only (written for this guide; run on 27 December 2026: six times `equal to the third line`). The recomputation did the same with its own code (`experiments/119_round3_recompute/a_seals_audit/s1_seals.py`).

```
export PYTHONDONTWRITEBYTECODE=1; unset RFI_UNSEAL_LOCKBOX
.env/bin/python -B - <<'EOF'
import hashlib, json
T = "results/110_round3_test/test_run"
for s in ["A", "D", "C2", "L", "H", "U"]:
    orb = {}
    for line in open("%s/%s/prep.jsonl" % (T, s)):
        r = json.loads(line)
        if r.get("status") == "ok":
            orb[r["id"]] = {k: v for k, v in r["orb"].items() if k != "cpu_per_period"}
    h = hashlib.sha256()
    for e in json.load(open("%s/%s/selection.json" % (T, s)))["entries"]:
        if e.get("selected"):
            h.update((json.dumps({"id": e["id"], "orb": orb[e["id"]]}, sort_keys=True) + "\n").encode())
    third = open("%s/%s/predictions.sha256" % (T, s)).read().split("\n")[2].split()[0]
    print(s, h.hexdigest(), "equal to the third line" if h.hexdigest() == third else "DIFFERS")
EOF
```

### 9.5 Verify the record files against `LOGBOOK.md` entry 21

Entry 21 holds 34 checksums: of the 14 record files of the job stages, of the 6 orbit tables, of the 12 report files and of the 2 conclusion files. From the campaign folder; nothing is written; under a minute.

```
T=results/110_round3_test/test_run
E21=$(sed -n '/^## 2026-12-27, entry 21:/,/^## 2026-12-27, entry 22:/p' LOGBOOK.md)
shasum -a 256 $T/*/neighbours.jsonl $T/*/neighbours_long.jsonl $T/*/recheck_tol.jsonl $T/*/orbit_table.csv $T/*/analysis/r3_analysis_*.md $T/*/analysis/r3_analysis_*.json $T/r3_conclusion.md $T/r3_conclusion.json | while read h f; do case "$E21" in *$h*) echo "in entry 21";; *) echo "NOT IN ENTRY 21: $f";; esac; done | sort | uniq -c
wc -l $T/*/neighbours.jsonl $T/*/neighbours_long.jsonl $T/*/recheck_tol.jsonl
for s in A D C2 L H U; do printf '%s %s %s\n' $s $(wc -l < $T/$s/stage_starts.jsonl) $(wc -l < $T/$s/stages.jsonl); done
grep -c ended_with_jobs_in_error $T/*/stages.jsonl
grep -o '"failed": [0-9]*' $T/*/stages.jsonl | sort | uniq -c
ls $T/DEVIATIONS.md
find $T -type f -newer $T/r3_conclusion.md
find results -newer ROUND3_FREEZE_MANIFEST.txt -type f -not -path "results/110_round3_test/*"
```

What must come out (run for this guide on 27 December 2026):

| Command | Output |
| --- | --- |
| line 3 | `34 in entry 21` and no line `NOT IN ENTRY 21` |
| line 4 | one record per planned job, as the column "jobs" of entry 21 gives them. `neighbours.jsonl`: A 59,904; D 32,768; C2 27,648; L 43,520; H 45,760; U 64,000 (273,600 runs of 2,000 periods). `neighbours_long.jsonl`: D 8,192; U 2,880 (11,072 runs of the second measurement). `recheck_tol.jsonl`: A 7,488; D 4,096; C2 3,456; L 5,440; H 5,720; U 8,000 (34,200 re-check runs). Total 318,872 |
| line 5 | `A 5 5`, `D 6 6`, `C2 5 5`, `L 5 5`, `H 5 5`, `U 6 6`: every stage of every set has one start and one end (sets D and U have the stage `second` besides) |
| line 6 | `0` for each of the six files: no stage ended with a job in error |
| line 7 | `"failed": 0` only (2 lines for A, C2, L and H, 3 for D and U) |
| line 8 | `No such file or directory`: no deviation in the sense of protocol 8.6 was recorded |
| line 9 | nothing: no file of the record was written after the conclusion |
| line 10 | `results/registry.csv` and nothing else (the registry rows of step 6; the protocol allows them and they name no orbit id) |

The number of worker processes of every start is in the key `workers` of `stage_starts.jsonl` and `stages.jsonl`: 10 for the stages `predict`, `neighbours`, `second` and `recheck`, and 8 for `tables` and `analyse`, which take no such option and run no neighbour (entry 21 explains why the coordinator's `runlog.tsv` prints 10 there).

A reader who wants more than checksums and counts runs the audit of the recomputation (section 9.7): it compares the seals and checksums in every place where they are printed (270 comparisons), checks that the record files hold one record per planned job with no id twice, and replays the order of the stages.

### 9.6 Rerun the three own-code recomputations of the measured radii and the bars

Three programs compute, each with its own code written from the text of the protocol, the label of every neighbour record, the share of every rung, the measured radius rho_50 of every orbit, the thirteen bar statistics, the seven verdicts and the pattern. They read `neighbours.jsonl`, `neighbours_long.jsonl` and `predictions.csv` of the six sets and nothing that the frozen analysis script wrote (the second program also reads one count from `selection.json`). They import no module of the campaign and integrate nothing. They are `recompute_b1.py` and `recompute_b2.py`, written by two agents that did not see each other's work, and `v2_own.py`, written by the agent that checked the two. None of the three authors was blind to the outcome: the task text of each named the verdicts of the script, and the author of `v2_own.py` had opened one report and one orbit table of the script, to learn their layout, before writing it (`results/110_round3_test/recompute/v_check/REPORT.md`, section 2). The first two recorded the checksums of their output before they opened any table of the script.

**Where the output goes.** The output files name test orbits. Give a new folder that does not exist yet, either under `results/110_round3_test/` (the campaign's rule of section 9.3) or outside the campaign folder, as the checking agent did on 27 December. Never give `results/110_round3_test/recompute/` itself: the files there are the record of the recomputation, and their checksums are in the reports.

From the campaign folder, one process:

```
export PYTHONDONTWRITEBYTECODE=1; unset RFI_UNSEAL_LOCKBOX
PY=.env/bin/python; X=experiments/119_round3_recompute; R=results/110_round3_test/recompute
O=results/110_round3_test/recompute_rerun      # a new folder; any name that does not exist yet
$PY -B $X/b1_radii_bars/recompute_b1.py --root "$PWD" --out $O/b1/first_pass
$PY -B $X/b2_radii_bars/recompute_b2.py --root "$PWD" --out $O/b2/first_pass
$PY -B $X/v_check/v2_own.py             --root "$PWD" --out $O/v/own
```

Run times on the campaign's machine: 3.1 s for `recompute_b1.py` and 3.3 s for `recompute_b2.py` (`results/110_round3_test/recompute/v_check/REPORT.md`, section 3); no run time of `v2_own.py` is recorded.

What they print.

- `recompute_b1.py`: one line per set and the line of the pattern, as in `results/110_round3_test/recompute/b1_radii_bars/first_pass_console.txt`:

  ```
  set U  scored  64 near  496  U1=0.184305(met)  U2=0.016129(NOT)  -> uninformative
  set A  scored 128 near  256  A1=0.160156(met)  A2=0.075686(met)  A3=0.918881(met)  -> met ; orbit-level met
  set D  scored  96 near  384  D1=0.055115(met)  D2=0.048647(met)  D3=0.555038(met)  -> met
  set C2 scored  96 near  192  C2-1=0.141875(met)  C2-2=0.114583(met)  -> met
  set L  scored  64 near  253  L1=0.047841(met)  L2=0.114625(met)  -> met
  set H  scored  64 near  499  H1=0.166843(met)  -> met
  pattern: seen families only
  ```

  "scored" is the number of in-scope orbits with a measured radius, "near" the number of near pairs. For set U the program prints its two statistics beside the verdict "uninformative", as the frozen report does; no verdict attaches to either number.
- `recompute_b2.py`: for each set the line `set <set>: verdict <verdict>` (for A with `; orbit-level met`), one line per bar with the statistic at full precision, the bar and `met` or `not met`, the counts, and every condition of protocol 7.6 with `"holds": true` or `false`. The stored copy is `results/110_round3_test/recompute/b2_radii_bars/first_pass_console.txt`. The only condition that holds is, for set U, `"share_above_0.1_at_top_rung_more_than_10%": {"value": "11/64", "holds": true}`.
- `v2_own.py`: one line per set with the verdict, the bar values to six digits (the same digits as above), the number of near pairs, the number of them for which P is right and for which the one refitted radius is right (A 256, 213, 172; D 384, 372, 367; C2 192, 165, 143; L 253, 209, 180; H 499, 401, 412; U 496, 370, 362), and the reason why a set is uninformative (an empty list for five sets; for U `share above 0.1 at the top rung on more than 10 % of the in-scope orbits`). These values are those of the stored `results/110_round3_test/recompute/v_check/own/own_bars.json`.

Compare the new files with the stored first passes:

```
diff -r $O/b1/first_pass $R/b1_radii_bars/first_pass && echo "b1: same bytes"
( cd $R/b1_radii_bars/first_pass && shasum -a 256 -c SHA256SUMS.txt | grep -c ': OK$' )
diff -r $O/b2/first_pass $R/b2_radii_bars/first_pass && echo "b2: same bytes"
( cd $R/b2_radii_bars/first_pass && shasum -a 256 -c ../first_pass_SHA256SUMS.txt 2>/dev/null | grep -c ': OK$' )
shasum -a 256 $X/b2_radii_bars/recompute_b2.py
diff -r $O/v/own $R/v_check/own && echo "third code: same bytes"
```

Expected: `b1: same bytes` (20 files: 19 result files and the list `SHA256SUMS.txt` that the program writes itself); `19` (the stored first pass of b1 is the one whose checksums the agent recorded before it opened any table of the script; the checksum of `SHA256SUMS.txt` itself, `3ecf0f6917119cf30bf0e43d90c40324601eb9d295e96194987db35901794d59`, is in its report); `b2: same bytes` (22 files); `22` (the 23rd line of that list is the code file, with a path relative to the campaign folder, which is why the next command hashes it apart: `1facb56fb8e8a259d7070f41865db5e4c2113f55f6b6883c82e608cf42e1416e`); `third code: same bytes` (13 files). The second and fourth command were run for this guide on 27 December 2026 and gave 19 and 22. The first, third and sixth were not run for this guide, and neither were the three programs: the rules under which this guide was written allowed its author to write no file that names a test orbit. The evidence is the checking agent's: it ran `recompute_b1.py` and `recompute_b2.py` again on 27 December and got the stored first-pass files byte for byte (its report, section 3), and it states that the output of `v2_own.py` did not change between its runs (section 2).

Compare the three with the frozen script. Each command reads the tables and reports of the script and writes into the new folder only:

```
$PY -B $X/b1_radii_bars/compare_b1.py --root "$PWD" --pass-dir $O/b1/first_pass --out $O/b1/compare_first_pass
$PY -B $X/b2_radii_bars/compare_b2.py --root "$PWD" --out $O/b2
$PY -B $X/v_check/v3_compare.py       --root "$PWD" --out $O/v
```

- `compare_b1.py` prints `total differences: 0` and, per set, the largest relative difference of rho_50 from `orbit_table.csv` (largest of the six: 1.6e-15, set A) with `differences 0`. It writes `comparison.md` and `comparison.json`.
- `compare_b2.py` prints for each set the four copies of the verdict (report JSON, report text, conclusion, its own), the checksums of its inputs against `LOGBOOK.md`, the counts of share values and radii that differ (0), every bar with the script's value, its own and the difference (largest 7.8e-16, bar D3), and `not agreeing []`. Its console output prints orbit ids (the orbit with the largest difference of each set); do not redirect it to a file outside `results/110_round3_test/`. It writes `$O/b2/comparison/`.
- `v3_compare.py` compares four sources value by value: the new output of `v2_own.py`, the stored first passes of b1 and b2 under `results/110_round3_test/recompute/`, and the script. It prints a summary that must hold `"orbits": 657`, `"orbits_with_a_code_that_differs_between_sources": 0`, `"orbit_rung_cells": 8550`, `"cells_where_the_regular_count_differs_between_own_b1_b2_share_curves_orbit_table": 0`, `"bars": 13`, `"largest_absolute_difference_of_a_bar_statistic_all_sources": 7.771561172376096e-16`, `"bar_decisions_equal_in_all_sources": true` and `"verdicts_equal_in_all_sources": true`, then the thirteen bars and the seven verdicts in the four sources.

The registered tolerances of protocol 8.4, step 5, are a relative 1e-9 for a measured radius and 1e-9 for a bar statistic. What this agreement does not show is listed in `LOGBOOK.md` entry 22 and in section 9.10.

### 9.7 The other parts of the recomputation

These parts write into fixed folders under `results/110_round3_test/recompute/`, or refuse to write where a file exists. **Run them in a copy of the campaign folder** (section 9.8, step 1; the folder `test_run/` stays in that copy), so that the stored outputs of 27 December stay as they are. None of the commands of this section was run for this guide.

**The audit of seals, manifest, records, order, sentences and counts** (`a_seals_audit`, step 5 (a)). Eleven scripts without options, each of which writes one `.json` file and its tables into `results/110_round3_test/recompute/a_seals_audit/` of the folder in which its code lies, and replaces what is there. One process; they import nothing of the campaign and read the frozen files as text.

```
export PYTHONDONTWRITEBYTECODE=1; unset RFI_UNSEAL_LOCKBOX
PY=.env/bin/python; A=experiments/119_round3_recompute/a_seals_audit
for f in s1_seals s2_manifest s3_records s3b_recheck s4_order s4b_prefreeze_id_files s4c_logbook_run_record s5_sentences s6_uninformative s7_counts s7b_selection_rule; do $PY -B $A/$f.py; done
$PY -B $A/s9_write_report.py      # writes REPORT.md of the part from the files above
```

Lines to look for (`results/110_round3_test/recompute/a_seals_audit/REPORT.md`): `s1_seals.py` ends with `comparisons made: 270; mismatches: 0`; `s3_records.py` with `comparisons ... mismatches 0`; `s3b_recheck.py` with `total matched 34200 changes 0`; `s7_counts.py` with `comparisons 432 mismatches 0`; `s4_order.py`, `s4c_logbook_run_record.py`, `s5_sentences.py` and `s7b_selection_rule.py` each end with a count of findings or problems, 0 on 27 December. The folder records no run time of these scripts. Two cautions. `s2_manifest.py` and `s4_order.py` read the modification and creation times of files: a copy keeps modification times only if it is made with `cp -Rp`, and it never keeps creation times, so statements of the stored report that rest on times describe the original folder on 27 December and need not come out equal. `s4_order.py` also searches `results/`, `notes/` and `experiments/` for orbit ids, so it sees every file written since.

**The predicted radii of the earliest 10 in-scope orbits of each set** (`c_predicted_radii`, step 5 (c)). These programs integrate the 60 orbits themselves once more from the stored preparation rows (`prep.jsonl`), with the frozen integrator `rfi.dynamics`, and compute kappa_exact, rho_S2, rho_geo, E_perp and P in two variants: with an own basis of the reduced normal space, and with the frozen function `rfi.neighbourhood.normal_basis`. No neighbour is integrated. Each program refuses to overwrite a file, so name new output files:

```
export PYTHONDONTWRITEBYTECODE=1; unset RFI_UNSEAL_LOCKBOX
PY=.env/bin/python; C=experiments/119_round3_recompute/c_predicted_radii; O=results/110_round3_test/recompute_rerun
mkdir -p $O/c
$PY -B $C/recompute_c.py       --workers 3 --out $O/c/own_values.jsonl --order-out $O/c/selection_order.json    # first pass, about 1 minute
$PY -B $C/recompute_c_pass2.py --workers 3 --out $O/c/own_values_pass2.jsonl                                    # second pass, about 2 minutes
$PY -B $C/compare_c.py --own $O/c/own_values.jsonl       --tag rerun_first_pass
$PY -B $C/compare_c.py --own $O/c/own_values_pass2.jsonl --tag rerun_pass2
```

`compare_c.py` writes `comparison_<tag>.json` and `.md` into `results/110_round3_test/recompute/c_predicted_radii/` (it has no option for another folder) and prints the largest relative difference of each quantity in each variant with the orbit on which it occurs (so its console output names orbits, like its files), the number of values outside the tolerance, and four lines on K and m, the turning points and the cap. Each value file holds both variants, so the stored comparisons count `values outside tolerance: 200` for the first pass (20 with the own basis, 180 with the frozen basis function) and `20` for the second pass (the 20 of the own basis; none with the frozen basis function). In both stored comparisons the four lines are `K_and_m_equal True`, `turning_points_equal True`, `cap_binds_equal_frozen True` and `cap_binds_equal_own False`: with the own basis the flag "the cap binds" differs on one of the 60 orbits. Expected, from the stored report (section 1), the stored files `comparison_first_pass.json` and `comparison_pass2.json`, and the count that the checking agent made with its own code (its report, section 3):

| Pass and variant (tolerance) | kappa_exact, rho_S2 (1e-5): values outside of 120, largest difference | rho_geo, E_perp, P: values outside of 180, largest difference |
| --- | --- | --- |
| first pass, own basis (5 %) | 0; 1.5e-14 | 20, on 10 of the 60 orbits; +11.1 % |
| first pass, frozen basis function, phase times from the protocol text (1e-9) | 0; 1.4e-14 | 180; 0.56 % |
| second pass, frozen basis function, phase times with the pipeline's arithmetic (1e-9) | 0; 4.3e-15 | 0; 3.6e-15 |

**The registered tolerance of 5 % for an own basis is not met, and that is the stored result, not a fault of the rerun.** The 128 directions of the cloud behind rho_geo are fixed in the coordinates of the basis, and the frozen basis function returns a basis of a four-fold degenerate space that rounding decides; another basis is another cloud. `LOGBOOK.md` entry 22 states the consequence as a limit of the result: the registered P is a number of the frozen code, fixed to the last digits only with bit-identical states. The first pass with the frozen basis function misses 1e-9 because the protocol text does not fix the last digits of the phase times; the second pass takes that arithmetic from the frozen code, so it shows that the stored predictions are what the frozen code gives from the stored preparation rows, and not more.

The other scripts of the folder (`cheap_checks.py`, `input_checks.py`, `basis_sensitivity.py`, `explain_c.py`, `build_report.py`) write one named file each into `results/110_round3_test/recompute/c_predicted_radii/` and refuse while that file exists; their commands are in section 10 of the stored report.

**The adversarial check** (`v_check`). `v2_own.py` and `v3_compare.py` are in section 9.6. The commands of the other five scripts are in section 10 of `results/110_round3_test/recompute/v_check/REPORT.md`; with the option `--out results/110_round3_test/recompute/v_check` they replace the stored files, so give another folder or run them in the copy. One of them is exploratory and decides nothing (`v6_other_basis.py`: the bar statistics with the radii of another basis in the place of column P).

### 9.8 Run the whole test a second time, in a copy

Protocol 8.4, "Running the test a second time": in the campaign folder the commands resume into the finished folders and compute nothing; to run the test again, copy the campaign folder, remove `results/110_round3_test/test_run/` in the copy, and run steps 1 to 4 there with the manifest unchanged. Nobody has done this for the six test sets: what follows is the registered procedure, and its expected outcome rests on the trial with development orbits before the freeze (`notes/16_prefreeze_testpath.md`).

**Expected run time**, from the one run of the test on the campaign's machine (Apple M4 Pro, 14 cores: 10 performance and 4 efficiency cores) with 10 worker processes: step 1 took 9 min 53 s and steps 2 to 4 took 12 h 43 min 38 s, about 12 h 55 min from the first command to the last (`LOGBOOK.md` entries 20 and 21; entry 22 corrects the start of the driver to 15:33:05 GMT). The protocol had estimated 101.6 to 106.2 CPU hours and about 10.8 to 11.3 hours with 10 worker processes (its section 9).

| Set | `predict` | `neighbours` (jobs) | `second` (jobs) | `recheck` (jobs) |
| --- | --- | --- | --- | --- |
| A | 1 min 33 s | 3 h 20 min 17 s (59,904) | | 35 min 47 s (7,488) |
| D | 4 min 0 s | 1 h 34 min 40 s (32,768) | 1 h 45 min 21 s (8,192) | 10 min 46 s (4,096) |
| C2 | 44 s | 1 h 13 min 19 s (27,648) | | 8 min 3 s (3,456) |
| L | 48 s | 40 min 16 s (43,520) | | 4 min 39 s (5,440) |
| H | 47 s | 54 min 34 s (45,760) | | 5 min 49 s (5,720) |
| U | 2 min 1 s | 1 h 29 min 28 s (64,000) | 29 min 32 s (2,880) | 10 min 39 s (8,000) |

Wall times from the start and end columns of the tables of entries 20 and 21. The stages `tables` and `analyse` of the six sets and the overall conclusion took 27 s together. The number of worker processes is free between 1 and 12 and is no part of the registered design; on one machine and environment the results do not depend on it (protocol 8.4).

**Step 1: the copy.** The campaign folder held 3.7 GB on 27 December 2026 (`.env/` 359 MB, `results/` 2.3 GB, of which `test_run/` 473 MB).

```
ORIG=<the original campaign folder, absolute path>; COPY=<a new folder outside it, absolute path>
cp -Rp "$ORIG" "$COPY"
cd "$COPY" && [ "$(pwd -P)" != "$(cd "$ORIG" && pwd -P)" ] && echo "in the copy"
```

Go on only if the last line printed `in the copy`. Every command below is run from the copy. If `.env/bin/python` of the copy does not start, use the interpreter of the original folder (`PY="$ORIG/.env/bin/python"`): the trial before the freeze ran its scratch copies with a link to the original environment, and with `PYTHONDONTWRITEBYTECODE=1` the interpreter writes nothing there.

**Step 2: empty the copy of the first run.**

```
[ "$(pwd -P)" != "$(cd "$ORIG" && pwd -P)" ] && rm -r results/110_round3_test/test_run
shasum -a 256 ROUND3_FREEZE_MANIFEST.txt
shasum -a 256 -c ROUND3_FREEZE_MANIFEST.txt | grep -c ': OK$'
```

The manifest is not written again: it must print the checksum of section 9.4 and `93`. Add no folder under `results/` of the copy and write no file there outside `results/110_round3_test/`: stage 1 of sets A, D and C2 counts what its search for orbit ids finds under `results/`, and the counts are under the seal.

**Step 3: the commands of protocol 8.4, steps 1 to 4.** The protocol is the authority for these lines; they are copied from it, with the manifest checksum of entry 19 and the seals of entry 20 (read here from `notes/18_test_run_commands/seals.txt`, which section 9.4 compared with the logbook).

```
export PYTHONDONTWRITEBYTECODE=1; unset RFI_UNSEAL_LOCKBOX
PY=.env/bin/python; E=experiments/110_round3_test; C=$E/config_round3.json; W=10
M=d388f8ac7f0cc9db6387a89bd208d27f954ffbad6b743522338d4f98ad9930eb
seal_of() { awk -v s="$1" '$1==s {print $2}' notes/18_test_run_commands/seals.txt; }

for s in A D C2 L H U; do $PY -B $E/r3_run.py --config $C --set $s --stage predict --workers $W --manifest-sha256 $M; done

for s in A D C2 L H U; do printf '%s %s\n' $s "$(head -3 results/110_round3_test/test_run/$s/predictions.sha256 | shasum -a 256 | cut -d' ' -f1)"; done | diff - notes/18_test_run_commands/seals.txt && echo "six seals equal those of the first run"

for s in A D C2 L H U; do S=$(seal_of $s)
  $PY -B $E/r3_run.py --config $C --set $s --stage neighbours --workers $W --seal $S
  if [ $s = D ] || [ $s = U ]; then $PY -B $E/r3_run.py --config $C --set $s --stage second --workers $W --seal $S; fi
  $PY -B $E/r3_run.py --config $C --set $s --stage recheck --workers $W --seal $S
done
for s in A D C2 L H U; do S=$(seal_of $s)
  $PY -B $E/r3_run.py --config $C --set $s --stage tables --seal $S
  $PY -B $E/r3_run.py --config $C --set $s --stage analyse --seal $S
done
$PY -B $E/r3_analyse.py --conclude --config $C
```

Stop after the second block if it does not print `six seals equal those of the first run`: the predictions of the copy are then not those of the first run, and the neighbour stages would refuse the seals of the first run in any case. A job stage that ends with exit code 1 ended with jobs in error; protocol 8.4 says how often it may be started again (at most three ends of that kind) and that an interrupted stage is resumed with the same command. The first run needed neither. The coordinator's two driver scripts (`notes/18_test_run_commands/step1_predict.sh`, `step2to4_run.sh`) run the same commands with `nice -n 5` and keep a log; in a copy they do nothing until `notes/18_test_run_commands/done.txt` of the copy is removed, because that file lists every stage of the first run as done.

**Step 4: what must come out equal.** Protocol 8.4: "On the campaign's machine and environment the six seals and every table must come out equal". From the copy, with `$ORIG` as above:

```
O="$ORIG/results/110_round3_test/test_run"; N=results/110_round3_test/test_run
for s in A D C2 L H U; do
  for f in predictions.csv selection.json orbit_table.csv share_curves.csv analysis/r3_analysis_$s.md; do cmp "$O/$s/$f" "$N/$s/$f" && echo "equal: $s/$f"; done
done
cmp "$O/r3_conclusion.md" "$N/r3_conclusion.md" && echo "equal: r3_conclusion.md"
cmp "$O/r3_conclusion.json" "$N/r3_conclusion.json" && echo "equal: r3_conclusion.json"
```

Expected: 32 lines `equal: ...`. With them the checksums of `predictions.csv` (entry 20) and of `orbit_table.csv`, of the six report texts and of the two conclusion files (entry 21) are reproduced, and so are the seven verdicts and the pattern, which the report texts hold.

Three kinds of file are not expected to have the bytes of the first run, and their checksums in entry 21 are not expected to come out again:

- `neighbours.jsonl`, `neighbours_long.jsonl` and `recheck_tol.jsonl` hold run times (the keys `cpu_integrate`, `cpu_indicators`, `cpu_linear`, `cpu_total`, `wall_seconds`). They must be equal record by record outside those fields. The block after this list compares them.
- `analysis/r3_analysis_<set>.json` and `config_used.json` hold the absolute path of the folder in which they were made (in the report JSON the two fields `inputs.config` and `inputs.run_folder`), so they differ in a copy at another path and are equal in everything else.
- `predictions.sha256` holds, after its three checksum lines, two comment lines, one of them with the time of writing; the three checksum lines and the seal are equal. `stage_starts.jsonl`, `stages.jsonl` and `timing.csv` hold times.

The neighbour records outside their timing fields: the lines below print counts only and write nothing. They were written for this guide with the rule of `notes/16_support_testpath/compare_with_rehearsal.py` for what a timing field is, and were tested on 27 December 2026 only by comparing the stored record with itself. Expected: for each of the 14 files the number of records of section 9.5 three times, and `differ outside timing fields 0`.

```
$PY -B - "$O" "$N" <<'EOF'
import json, re, sys
TIMING = re.compile(r"^(cpu|wall)|^seconds$|_seconds$|^cpu_per_period$")
def strip(o):
    if isinstance(o, dict):
        return {k: strip(v) for k, v in o.items() if not TIMING.search(k)}
    if isinstance(o, list):
        return [strip(v) for v in o]
    return o
def load(path):
    return {r["id"]: strip(r) for r in map(json.loads, open(path))}
for s in ["A", "D", "C2", "L", "H", "U"]:
    for name in ["neighbours.jsonl", "recheck_tol.jsonl"] + (["neighbours_long.jsonl"] if s in ("D", "U") else []):
        a, b = load("%s/%s/%s" % (sys.argv[1], s, name)), load("%s/%s/%s" % (sys.argv[2], s, name))
        both = a.keys() & b.keys()
        print(s, name, "records", len(a), len(b), "ids in both", len(both), "differ outside timing fields", sum(a[i] != b[i] for i in both))
EOF
```

What is expected to come out equal, and what is not, is taken from the trial on development orbits before the freeze: four runs of one development set through the path of a test run gave byte-identical `predictions.csv`, `selection.json`, checksum lines, seal, `orbit_table.csv`, `share_curves.csv` and report text, a report JSON that differed in two path fields, and neighbour records equal outside timing fields (`notes/16_prefreeze_testpath.md`, section 6). For the six test sets themselves the first repetition would be the first check of it.

**On another machine.** Protocol section 9 says that byte equality of predictions and draws needs the locked environment (`env/lock.yml`, `env/explicit-lock.txt`) on the same kind of machine, because a different build of heyoka, NumPy or the linear-algebra library, or another kind of machine, can change integration steps and the last digits of the basis of the reduced normal space, and with the basis every draw direction, every neighbour run and the trailing digits of rho_geo, E_perp and P. Its words: "On another kind of machine a rerun is a new sample of the neighbours, with other seals: the predictions agree within the tolerances of step 5 of section 8.4, the measured radii within their sampling error (of the order of 0.04 dex; section 10.11), and a verdict whose statistic lies within that error of its bar can differ. Such a rerun is a replication of the test and not a repetition of its bytes." Two things follow for the commands above. With other seals the neighbour stages refuse the seals of the first run, so each stage is given the seal that stage 1 of the new run printed, and those six seals are logged before the first neighbour run. And the recomputation of 27 December found that the predicted radius depends on the basis more than the protocol's "up to about 3 %" says: with another basis of the same space, P lay outside 5 % on 48 of the 512 in-scope orbits and outside 10 % on 5 (`LOGBOOK.md` entry 22). A run on another machine is therefore to be read as a replication with its own predictions, not as a check of the stored ones.

**The registered tests.** The two test commands of protocol 8.4, step 0, may be run at any time; run them in the copy as well, so that nothing is started in the original folder. Once the manifest exists, fourteen cases skip themselves. In a scratch copy in which a manifest of 93 lines held, the check before the freeze got `131 passed, 14 skipped` for the first command and `41 passed` for the second (`notes/17_prefreeze_confirm.md`); the folder records no run of the tests after the freeze.

### 9.9 Statements of section 8 that no longer describe the folder

Section 8 is kept as it was written on 26 December, before the freeze.

| Where | Statement | What holds since the freeze |
| --- | --- | --- |
| Heading and first paragraph of section 8 | "development phase"; "Round 3 is not frozen and no test orbit has been prepared, predicted or measured" | frozen on 26 December 2026 at 15:21:44 GMT; the six sets were predicted, measured and analysed; the conclusion is final (`LOGBOOK.md` entries 19 to 22) |
| Section 8.2 | "What can be run before the freeze" | the tests and the list stage can still be run (this section advises the copy); the rehearsal on development orbits can be repeated as section 8.2 says, into another output folder |
| Section 8.3 | every stage is "refused until the manifest exists"; "Do not write the manifest" | the manifest exists and holds, so the stages are no longer refused: in the original folder they would write into the record (section 9.3). The manifest is never written again |
| Section 8.4, first item | "the trailing digits of the predicted radius and every neighbour draw can differ" on another machine | so the protocol said; the recomputation found differences of more than 5 % in P with another basis on 48 of 512 in-scope orbits (section 9.8, "On another machine") |

### 9.10 What a replicator must know

- **The verdicts are those of the frozen script.** The recomputation repeats numbers; it gives no verdict of its own. A difference of more than a relative 1e-9 in a measured radius, of more than 1e-9 in a bar statistic, or in a verdict would be a deviation in the sense of protocol 8.6. None was found.
- **Set U is uninformative**, and the test says nothing about transfer to a family not seen in development. The family of set U (prograde hierarchical, hpro114) is the second branch of a construction whose other branch was seen in development. The frozen report of U prints two bar statistics; no verdict attaches to them, and the coordinator withdrew a remark of entry 21 that read them conditionally (`LOGBOOK.md` entry 22).
- **What nobody recomputed** (`LOGBOOK.md` entry 22): no neighbour was integrated again beyond the registered re-check at another tolerance (34,200 runs, 0 changes between "regular" and "not regular"); the linear-stability verdicts of stage 1; the number of circuits of a record and the whole numbers that go with it, by the second and third of the three calculations (the first was recomputed); the normal form behind the stability angles and the twist; rho_geo, E_perp and P of the 452 in-scope orbits beyond the registered 60 with the frozen basis; every statistic without a bar and every interval. The three recomputations of section 9.6 share one text and one kind of author, and agree with each other in every bit.
- **The anchors are in `LOGBOOK.md`**, which is not on the manifest: the manifest checksum (entry 19) and the six seals (entry 20). The coordinator states in entry 22, from the time stamps of the session record, that the seals stood in the logbook about ten seconds before the first neighbour run; the files cannot show it.
- **Orbit ids.** This guide names no test orbit. The orbits of a set are listed in `results/110_round3_test/test_run/<set>/selection.json`. The check of 27 December found the mass pair of one orbit of set A in a comment of `experiments/119_round3_recompute/a_seals_audit/s4_order.py`; the coordinator left the file as written (entry 22).
- **Who did the work.** The test, the recomputation and this section were compiled by AI agents; no independent human literature review has been made.

## 10. Round 4: the registered test of transfer and its recomputation (added 28 December 2026)

**Status when this section was written.** Round 4 was frozen on 28 December 2026 (the checksum of the manifest was entered in `LOGBOOK.md` entry 36 at 01:42 GMT), the test was run once from 01:43 to 08:06 GMT on the same day, and the coordinator recorded its conclusion as final after two passes of an independent recomputation (`LOGBOOK.md` entries 36 to 42). The two passes are two halves by two agents. When this section was written, parts (c) and (d) of `PROTOCOL_ROUND4.md` section 13.5 had been run by neither pass, and entry 43 of the logbook withdraws the word "final" as said too early. The two parts were run later on 28 December 2026, after the result was known, and no bar fell on the other side of its threshold (`LOGBOOK.md` entries 43 and 44); that this step was made late stays a recorded departure from the registered order. Sections 10.1, 10.4, 10.5 and 10.6 were brought up to date with those two entries on the same day. This section tells a reader who was not there how to check the freeze, the seals and the record of the run, how to repeat the recomputation, and how the whole test would be run a second time. The binding text is `PROTOCOL_ROUND4.md`; where this section and the protocol differ, the protocol holds. Sections 1 to 9 above are unchanged.

**The result is not restated here.** It stands, in the fixed sentences of the frozen script, in `results/137_round4_test/test_run/r4_conclusion.md`: on set N2, the one set that was run from a family that played no part in building the rule, both registered forms were given the word "not met"; on set N3 both were given "size only: order tested and missed"; pattern F, one set, for both forms; the campaign names no rule. Set N1 was not run. Quote from that file and from the four analysis files `results/137_round4_test/test_run/<S>/analysis/r4_analysis_<S>.md` (S: N2, N3, K, U4). The report is `REPORT_round4.md`; its section 2 defines the terms used below. What was measured is "regular over 2,000 periods", and over 32,000 periods for 48 orbits; nothing longer.

### 10.1 Where things are

| What | Where |
| --- | --- |
| Protocol of the test (bars, words, fixed sentences, limits) | `PROTOCOL_ROUND4.md`; every difference from the lock in `ROUND4_FREEZE_NOTES.md`; the lock `PREPILOT_LOCK_ROUND4.md` with its checksum list `PREPILOT_LOCK_ROUND4.sha256` |
| The freeze | `ROUND4_FREEZE_MANIFEST.txt` (375 checksum lines); its checksum in the registering line of `LOGBOOK.md` entry 36 |
| The four seals and the anchor, logged before any neighbour run | the registering lines of `LOGBOOK.md` entry 38 |
| The record of the run | `LOGBOOK.md` entries 37 to 44 (entry 42 holds the result, entry 43 three corrections to entry 42, entry 44 the parts of the recomputation that were made late); `results/137_round4_test/manifest_checks/` (the manifest check before every start, and the console output of every start); `results/137_round4_test/test_run/chain.jsonl` |
| The report | `REPORT_round4.md`; a short section at the head of `REPORT.md` |
| The result | `results/137_round4_test/test_run/r4_conclusion.md` and `.json`; per set `<S>/analysis/r4_analysis_<S>.md` and `.json` |
| Tables and raw records of a set | `results/137_round4_test/test_run/<S>/`: `predictions.csv`, `selection.json`, `predictions.sha256`, `second_code.csv`, `neighbours.jsonl`, `recheck_tol.jsonl`, `orbit_table.csv`, `share_curves.csv`, `tables_meta.json`, `stage_starts.jsonl`, `stages.jsonl`; for N2 and N3 also `horizon_plan.json`, `neighbours_long.jsonl`, `recheck_long.jsonl`, `horizon_table.csv`, `horizon_neighbours.csv`, `share_curves_long.csv`; for N1 `not_run.json` alone |
| The rule and the second code | `experiments/132_round4_rule/RULE_TEXT_ROUND4.md`, `r4_rule.py`; `experiments/136_round4_second_code/code/r4second.py` |
| The families and their lists | `experiments/131_round4_families/` (its `README.md`); `results/131_round4_families/` |
| The pipeline and its commands | `experiments/137_round4_test/README.md`, section 3.2 |
| The gate and the pilots | `experiments/133_round4_pilot/`; `results/133_round4_pilot/pilot/` |
| The simulations | `results/134_round4_sims/` |
| The independent recomputation | `experiments/141_round4_recompute/` (`README.md`, `RAW_PASS_README.md`, `PARTS_C_D_README.md`); `results/141_round4_recompute/test_run/` and `raw_pass/test_run/`; for parts (c) and (d), made late, `results/141_round4_recompute/parts_c_d/test_run/` |
| One row per registered reading | `results/registry.csv`, the 25 rows dated 2026-12-28 |
| Task texts of the agents | `notes/workflow_tasks/`, the files whose names begin `rf-influence-round4-` |

`REPORT_round4_status.md` and `REPORT_round4_status_pilots.md` are interim statuses written before the freeze. They hold no result of the test.

### 10.2 The rule for the original folder

**Never start `experiments/137_round4_test/r4_run.py`, `r4_analyse.py` or `r4_conclude.py` in the original campaign folder.** The test was run once, and `results/137_round4_test/test_run/` is its record; a start there writes into the record. No builder of `experiments/139_round4_freeze/` is run again, and the manifest is never written again. The commands of section 10.3 read and write nothing. Sections 10.4 and 10.5 write files; where they must be written is said in each.

In the original folder and in any copy: `RFI_UNSEAL_LOCKBOX` is never set, no file under `data/*/sealed/` is opened, and every command exports `PYTHONDONTWRITEBYTECODE=1` and calls `.env/bin/python -B`.

### 10.3 Verify the freeze, the seals and the record

From the campaign folder. Nothing is written. Run time: a few seconds. The commands were run on 28 December 2026 when this section was written and gave the results stated after each.

```
T=results/137_round4_test/test_run
shasum -a 256 -c ROUND4_FREEZE_MANIFEST.txt | grep -c ': OK$'
shasum -a 256 -c ROUND4_FREEZE_MANIFEST.txt | grep -vc ': OK$'
shasum -a 256 ROUND4_FREEZE_MANIFEST.txt; grep '^ROUND4 FREEZE MANIFEST SHA-256:' LOGBOOK.md
shasum -a 256 -c PREPILOT_LOCK_ROUND4.sha256 | grep -c ': OK$'
shasum -a 256 PREPILOT_LOCK_ROUND4.md
```

Expected: `375`; `0`; the checksum of the manifest and the registering line of entry 36 hold the same 64 digits, which begin `7e341e61272e`; `136`; `dfea75e3eefc0452789a16ad116f480e78e4249ef1779f656ed9c25b76df48a5` (the lock, entry 29). By the procedure of `LOGBOOK.md` entry 33, decision 16, the checksums of the manifest, of the seals and of the anchor are written in full in their registering lines of the logbook only; this guide gives their first 12 digits.

```
for s in K U4 N2 N3; do echo "$s $(head -9 $T/$s/predictions.sha256 | shasum -a 256 | cut -d' ' -f1)"; done
grep '^ROUND4 SEAL' LOGBOOK.md
shasum -a 256 $T/seals_anchor.json; grep '^ROUND4 ANCHOR SHA-256:' LOGBOOK.md
cat $T/N1/not_run.json
```

Expected: the four values of the loop equal the four registering lines of entry 38, in the order K, U4, N2, N3; they begin `eb025852e682`, `1fa0e12b1c64`, `c0e9c5b35d2c`, `2b25788208bd`. The checksum of the anchor file equals its registering line and begins `d864abd7162c`. Set N1 holds the one file `not_run.json`, with `"why": "gate"`. The seal of a set is the SHA-256 of the first nine lines of its `predictions.sha256`; those nine lines are the checksums of `predictions.csv`, `selection.json`, the prediction inputs of the selected orbits, `second_input.jsonl`, `second_code.csv`, the ladder, and the three rule files.

```
.env/bin/python -B -c "
import json,hashlib
T='results/137_round4_test/test_run'
n=sum(hashlib.sha256(open(T+'/'+r['set']+'/'+r['file'],'rb').read()).hexdigest()==r['sha256'] for r in map(json.loads,open(T+'/chain.jsonl')))
print(n,'of 12 record files equal their line of chain.jsonl')"
grep -c 'ROUND4_FREEZE_MANIFEST.txt, SHA-256 beginning' results/137_round4_test/manifest_checks/manifest_checks.txt
grep -c ': OK$' results/137_round4_test/manifest_checks/manifest_checks.txt
shasum -a 256 $T/r4_conclusion.md $T/r4_conclusion.json $T/N2/analysis/r4_analysis_N2.json $T/N3/analysis/r4_analysis_N3.json $T/K/analysis/r4_analysis_K.json $T/U4/analysis/r4_analysis_U4.json
```

Expected: `12 of 12 record files equal their line of chain.jsonl` (the twelve checksums stand in `LOGBOOK.md` entries 39 and 41); `51` manifest checks; `19125` lines "OK", which is 51 times 375; and the six checksums of `LOGBOOK.md` entry 42:

| File | SHA-256 |
| --- | --- |
| `r4_conclusion.md` | `4b2e1ca802719108751a87839525b437c23f195b4d9167e927b8a513b6a56fd5` |
| `r4_conclusion.json` | `aad4cd18e62116f5a52798aabacb22fca732c6163f12527215a0b2d13aa34504` |
| `r4_analysis_N2.json` | `191ca5f6424fa29c50cf459148642cc12d3e263513d8d295fc420597323d469a` |
| `r4_analysis_N3.json` | `d6f5771c112ccb94e3aa677b05305735de07a95d8f54aa9941d69ff21a49f60e` |
| `r4_analysis_K.json` | `51bff7943054f41ba3f492fa95c44b545adb05552e0e4cd61b16f767d333cab3` |
| `r4_analysis_U4.json` | `041d3f8df6cc83f4f4d9040a08f9d303e0624efb9e6b05d1d31a2ac7c1f5fbfc` |

`REPORT_round4.md`, section 10.5, lists the checksums of the tables, of the horizon files, of the registered documents and of the reports of the recomputation.

### 10.4 Rerun the independent recomputation

The recomputation has two passes, by two agents; they are two halves and not two full recomputations (`LOGBOOK.md` entries 40 and 42). `raw_pass.py` goes from the records of the neighbour runs to the stage tables; `recompute.py` goes from the stage tables to the bars, the words, the patterns, the mark, the combination and the horizon part, and `rc_compare.py` compares its output with the analysis files of the pipeline. Both read the record of the test and write only into the folder given with `--out`. **Give a new, empty folder outside `results/137_round4_test/` and outside `results/141_round4_recompute/`,** so that the kept outputs of 28 December 2026 are not overwritten; `<OUT1>` and `<OUT2>` below stand for two such folders. Run time: seconds, by their README files.

```
export PYTHONDONTWRITEBYTECODE=1; unset RFI_UNSEAL_LOCKBOX
shasum -a 256 experiments/141_round4_recompute/recompute.py experiments/141_round4_recompute/rc_compare.py experiments/141_round4_recompute/raw_pass.py
.env/bin/python -B experiments/141_round4_recompute/raw_pass.py --run-folder results/137_round4_test/test_run --config experiments/137_round4_test/config_round4.json --manifest ROUND4_FREEZE_MANIFEST.txt --logbook LOGBOOK.md --out <OUT1>; echo "exit code $?"
.env/bin/python -B experiments/141_round4_recompute/recompute.py --run-folder results/137_round4_test/test_run --config experiments/137_round4_test/config_round4.json --manifest ROUND4_FREEZE_MANIFEST.txt --logbook LOGBOOK.md --out <OUT2> --compare; echo "exit code $?"
```

Expected checksums of the three programs, entered in `LOGBOOK.md` entry 40 before the analysis of the test existed:

| File | SHA-256 |
| --- | --- |
| `recompute.py` | `18fc9f33fb8c58eb3094873b728cd5b4002fff33c7e967f5b23eab08a504c2e4` |
| `rc_compare.py` | `70c56e25962498d19ba51170e10e1c5c2094b7e3ecf3762c114c2774ee2a3ad6` |
| `raw_pass.py` | `555639f6f6de1d7b3ab7b4b8a1dfbe85b95438dd958d1bf5422d7047c03358b4` |

Expected results: exit code 0 from both. In `<OUT1>/RAW_PASS_REPORT.md`, section 1: 152,393 cells of shares, counts and completeness, 2,144 of rho_50, codes and flags, 504 of the re-check, 100,832 of the long runs and 173 checksum checks compared; none differing, none out of place. In `<OUT2>/comparison.md`: 894 numbers, 1,299 counts and 611 words compared; 0 differing. The kept reports of 28 December 2026 are `results/141_round4_recompute/raw_pass/test_run/RAW_PASS_REPORT.md` (SHA-256 `1d0997fccf4ccd207a50e9cf3e115241ea2ad7cb50dd3076a57febc18ff6b12a`) and `results/141_round4_recompute/test_run/comparison.md` (`203ff01763905bef92b8fb3d8788a90c6abac82e9f831837e958fc2523efe82f`). A report of a new run carries the time of its run, so its checksum can differ from these while every count is equal: compare the tables. These two commands were not run again for this guide; the results stated are those of `LOGBOOK.md` entry 42. They may be run in the original folder, because they write only into the folder given with `--out`.

**Parts (c) and (d) of protocol 13.5, made late, after the result was known.** The two passes cover parts (a) and (b) of `PROTOCOL_ROUND4.md` section 13.5. Parts (c) and (d) are: the two sealed prediction files against each other (tolerance T_text, 1e-4); the second code with its own directions (tolerance T_own, 1.11 %) and its own linear stability quantities, on every selected orbit; and every bar again with those radii. They had been run by neither pass when the coordinator recorded the conclusion as final. They were run on 28 December 2026 after the result was known, by an agent that wrote neither the pipeline nor the two passes (`LOGBOOK.md` entries 43 and 44). The script is `experiments/141_round4_recompute/parts_c_d.py`, with `PARTS_C_D_README.md` beside it. It was changed once after an independent check, by the agent that then ran it and that knew the headline result by then: a comparison for the linearly unstable selected orbits, which the check had found missing, and five smaller changes (`PARTS_C_D_README.md`, section 12). It was fixed by checksum at 10:38:42 GMT, before it was run on the test data (`results/141_round4_recompute/parts_c_d/SCRIPT_SHA256_BEFORE_THE_TEST_RUN.txt`); the lines added by that change were read by no second agent. The script reads the record of the test and writes only into the folder given with `--out`; it refuses a folder inside the run folder, under `results/137_round4_test/` or under `experiments/`. `<OUT3>` below stands for a third new, empty folder.

```
export PYTHONDONTWRITEBYTECODE=1; unset RFI_UNSEAL_LOCKBOX
shasum -a 256 experiments/141_round4_recompute/parts_c_d.py
.env/bin/python -B experiments/141_round4_recompute/parts_c_d.py --run-folder results/137_round4_test/test_run --config experiments/137_round4_test/config_round4.json --out <OUT3> --workers 3; echo "exit code $?"
```

Expected checksum of the script, as `LOGBOOK.md` entry 44 holds it: `5ca295b9583e5c642e41361895b588b075010b1082ae9b1043434a4b307c0444`. Expected results, those of entry 44 and of the kept report: exit code 0; findings 0, notes 0; 19 checksum checks, none failed. In `<OUT3>/PARTS_C_D_REPORT.md`:

| Set | Orbits compared | Status differs | Beyond T_text, directions of the text; largest difference | Beyond T_own, own directions; largest difference |
| --- | --- | --- | --- | --- |
| K | 32 | 0 | 0; 3.1e-12 | 0; 0.21 % |
| U4 | 32 | 0 | 0; 1.6e-13 | 0; 0.10 % |
| N2 | 76 | 0 | 0; 3.6e-11 | 0; 0.17 % |
| N3 | 64 | 0 | 0; 6.0e-11 | 0; 0.27 % |

These are the 204 selected orbits with a prediction; the other 40 of the 244 selected orbits are linearly unstable. The 3,468 cells that are handed to the second code (17 per orbit: its inputs, among them the stability angles, the signs, the twist matrix, K and m) equal the columns of `predictions.csv`, and no sign, K, "on a line" count or scope flag that the second code forms itself differs from the stored one (section 4.2 of the report). For the 40 linearly unstable orbits the second code's own multiplier differs from the stored one by at most 4.5e-10 in relative terms, and no orbit changes its bin. 13 bars are read for a verdict (K 2, U4 1, N2 4, N3 6); with the own-direction radii each has the outcome that all five registered evaluations gave it (the report prints this as "on the registered side"), and no word, pattern, mark or combination changes under either of the two readings that the report gives (the own-direction radii alone; the own-direction radii in the place of evaluation 2). The kept report of 28 December 2026 is `results/141_round4_recompute/parts_c_d/test_run/PARTS_C_D_REPORT.md` (SHA-256 `b38b1d9e8971490815c1afb37a0eadda4889a498275801bbc5994b0faa05f084`); a report of a new run carries the time of its run. With the further option `--rerun-second-code` the script also runs the second code again on the sealed inputs and compares its table with the sealed one byte for byte; on 28 December 2026 that run took from 10:38:57 to 10:47:30 GMT and gave the sealed bytes on all four sets (kept in `results/141_round4_recompute/parts_c_d/test_run_rerun_second_code/`). This command was not run again when this paragraph was written.

What the recomputation does not cover is listed in `REPORT_round4.md`, section 3.8, and in the three README files of `experiments/141_round4_recompute/`: no neighbour is integrated again; the intervals, the shuffled forms and the strata are not formed again; the selection walk, m, the twist matrix, the twist status and the labeller's verdict on linear stability are not formed again; scope conditions 1 and 2 are not formed again, and condition 3 is formed with the K and m handed to the second code (`PARTS_C_D_REPORT.md`, sections 4.2 and 7); the two passes are two halves by two agents; part (d) uses the arithmetic of the first pass, so an error shared by the first pass and the pipeline would not show there; both prediction codes use the same integrator package and the same preparation rows; the own-direction radii are one cloud with one seed (`LOGBOOK.md` entry 44).

### 10.5 Run the whole test a second time, in a copy

**This has not been tried for round 4.** The steps below are those of the README files named; none was run for this guide. Make them in a copy of the campaign folder, never in the original.

1. *The lists.* `experiments/131_round4_families/README.md`, section 10, gives the commands that build and label the lists. The check that builds every list again and compares it with the stored file byte for byte is

   ```
   .env/bin/python -B experiments/131_round4_families/rebuild_check.py --workers 2
   ```

   It writes `results/131_round4_families/rebuild_check.json`; expected: `"byte_equal": true` for every list. The command builds all eight lists again (five test lists and three pilot lists): about 2.5 CPU hours by the building times of the table of that README (8,963 CPU seconds in all), of which the N3 test list takes 2.0. The file that it rewrites stores the wall time and the number of workers and is one of the 136 files of the lock's checksum list: after the command, `shasum -a 256 -c PREPILOT_LOCK_ROUND4.sha256` gives 135 of 136 in the copy, with that file as the one that differs. The manifest of the freeze does not list the file. The README gives `--workers 5`; the number of workers changes no list. On the campaign's machine the rebuild gave the stored bytes; on another machine this was not tried (`PROTOCOL_ROUND4.md`, section 6.1). The pipeline does not build the lists: it reads the stored list and label files and refuses a file with another checksum.
2. *The rule.* `experiments/132_round4_rule/README.md`, section 4, gives the commands that repeat the development tables of the rule library; its tests are run with

   ```
   cd experiments/132_round4_rule && ../../.env/bin/python -B -m pytest -p no:cacheprovider -q test_r4_rule.py
   ```

3. *The test.* In the copy, remove `results/137_round4_test/test_run/` and `results/137_round4_test/manifest_checks/`. Then follow the block of `experiments/137_round4_test/README.md`, section 3.2, from its first line: it sets `M` to the checksum of the manifest, defines the helper `chk`, which checks the manifest before every start, and the helper `r4`, which starts `r4_run.py`, and it holds the hand checks. In short, with `A` the checksum of the new `seals_anchor.json`:

   ```
   # step 1, for s in K U4 N2 N3 N1 (4 worker processes for predict, 3 for second_code):
   r4 --set $s --stage predict --workers 4 && r4 --set $s --stage second_code --workers 3 && r4 --set $s --stage seal
   r4 --stage anchor
   # step 2, for s in K U4 N2 N3 N1 (8 worker processes):
   r4 --set $s --stage neighbours --workers 8 --anchor $A && r4 --set $s --stage recheck --workers 8 --anchor $A && r4 --set $s --stage tables --anchor $A
   # for s in N2 N3 N1:
   r4 --set $s --stage horizon_plan --anchor $A
   r4 --stage cost --anchor $A
   # for s in N2 N3 N1:
   r4 --set $s --stage long --workers 8 --anchor $A && r4 --set $s --stage recheck_long --workers 8 --anchor $A && r4 --set $s --stage horizon_tables --anchor $A
   # step 3, for s in K U4 N2 N3 N1:
   r4 --set $s --stage analyse --anchor $A
   r4 --stage conclude --anchor $A
   ```

   Every stage of N1 writes `N1/not_run.json` and nothing else. The first run took 01:43 to 08:06 GMT, with 8 worker processes in the job stages of step 2 (`LOGBOOK.md` entries 37 to 42).
4. *What to compare.* The seals (section 10.3), the twelve checksums of `chain.jsonl`, the tables, and the numbers of the analysis files and of the conclusion. The analysis files record the absolute path of the config, so in a copy at another path their checksums differ from those of section 10.3 even when every number is equal. No program of the campaign compares two runs of the test; compare the numbers of the two sets of analysis files with a script of your own. (`rc_compare.py` compares a recomputation with the analysis files of the same run folder.)

**What a second run must expect.**

- The stages from `neighbours` on refuse unless the seal of the set and the checksum of the anchor stand in the `LOGBOOK.md` of the folder in which they run. If the second run gives the seals of 28 December 2026, they stand there already. If a seal differs, the new seals and the new anchor must be entered in the logbook of the copy before the neighbour runs, and the run is then a new sample: a replication of the test and not a repetition of its bytes.
- On another machine, or with another build of the integrator package, the last digits of a predicted radius and every neighbour draw can differ. A statistic can then fall on the other side of its bar.
- A job stage resumes with the same command; a stage is over after one start without a job in error, or after three starts with one (`experiments/137_round4_test/README.md`, section 3.2).

### 10.6 What a replicator must know

- **The verdicts are those of the frozen scripts.** The recomputation repeats numbers; it gives no verdict of its own. In the first run it found no number, count or word that differs.
- **Set N1 was not run,** because the criteria of the gate were not met (criterion b: 19 of 768, fails from 16). Nothing is said about its family, here or in the report.
- **Set N3 enters no statement about transfer.** It is an extrapolation within the construction of set U of round 3.
- **The two passes of the recomputation are two halves by two agents,** not two full recomputations. The coordinator recorded the conclusion as final after them (`LOGBOOK.md` entry 42), before parts (c) and (d) of `PROTOCOL_ROUND4.md` section 13.5 (the second code with its own directions and its own linear stability quantities, and every bar again with those radii) had been run; entry 43 withdraws that statement as said too early. The two parts were run late, after the result was known: no bar fell on the other side, and no word, pattern, mark or combination changed (entry 44; section 10.4). That this step was made late stays a recorded departure from the registered order. `REPORT_round4.md`, section 3.8, gives what each pass and the late parts cover and the disclosures of their builders.
- **Entry 42 of the logbook is corrected by entry 43 in three places:** a statement about form V on the sets other than U4 (the four differences V minus R in the share of near pairs right are +0.086 on U4, where bar C reads it, +0.016 on K, -0.016 on N2 and -0.008 on N3, where no bar reads it); a phrase that graded the miss of the size bar, which is withdrawn (the number and the bar stand: median x +0.264 against 0.25, not met in all five evaluations); and the word "final", said before parts (c) and (d) were run. Quote the result from the conclusion and analysis files, not from entry 42.
- **The anchors are in `LOGBOOK.md`,** which is not on the manifest: the checksum of the manifest (entry 36), the four seals and the anchor (entry 38).
- **What was known before the freeze:** the measured radii of 32 pilot orbits of the families of N2 and N3, and the label files of the test orbits (the orbits and their linear stability quantities; no neighbour, no radius). `PROTOCOL_ROUND4.md`, section 14, names who read what.
- **Orbit ids.** This section names no test orbit. The orbits of a set are listed in `results/137_round4_test/test_run/<S>/selection.json`.
- **Who did the work.** The test, the recomputation, the report and this section were compiled by AI agents. No mathematician or statistician has reviewed them, and no independent human literature review has been made.
