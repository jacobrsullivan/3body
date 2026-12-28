# Experiment 010: hardening and audit of labeller A

Written 24 December 2026. Units G = 1. Everything below is tagged **[computed here]** (script and
output file named), **[read]** (in `data/hristov/PROVENANCE.md` or the loader's records) or
**[recalled]**. No stability quantity was computed for any lock-box record; `RFI_UNSEAL_LOCKBOX`
was never set.

## Purpose

1. Review and harden `src/rfi/labels.py` (labeller A: signed linear-stability margin, verdict,
   precision ladder) and give it a test file.
2. Audit it against the multipliers and stability angles that the Sofia group published to
   20 to 40 digits. Those values are an audit reference, not labels.
3. Recommend, with evidence, the numbers `PROTOCOL.md` must fix for outcome O1.

## What changed in `src/rfi/labels.py`

Public names kept: `analyse_double`, `analyse_mp`, `label_record`, `margin_two_pairs`,
`margin_from_rho`, `verdict_from_ladder`, `DECIDE_FACTOR`, `LADDER`. Verdict codes unchanged
(`"stable"` means linearly/spectrally stable, nothing more).

| Item | Original version | Now |
|---|---|---|
| Margin, complex quadruplet (disc < 0) | `-sqrt(-disc)` | `min(2 - |rho|, -sqrt(-disc))`, continuous across disc = 0. The sign never differs. The size differs when two indices far outside [-2, 2] nearly coincide: the two equal-mass Lagrange benchmarks have margins -83 and -136, where the original formula returned a number below 1e-2 in size whenever rounding made their double pair complex (test `test_equal_mass_lagrange_margins_are_not_near_zero`) |
| Rung 0 | two tolerances from the same rounded state | three double-precision runs at the two tolerances; two of them start one unit in the last place away from the record's state (fixed signs) |
| Error estimate | difference of the two runs | largest pairwise difference, multiplied by `max(1, closure / (jac_max * eps))`: the measured response to a state change of size eps, scaled to the state error that the closure error implies |
| Strong-instability shortcut | spectral radius above 10 in two runs | largest multiplier above 100 in all runs, agreeing within a factor 2 after the same scaling, and closure below 1e-9 |
| Multiprecision runs | 12-dimensional system, partly untested, needed `ic_strings` with keys `q0, v0, period` (no catalogue has them) | centre-of-mass-reduced 8-dimensional system (2.3 times cheaper at 113 bits, `bench_formulations.json`), states rebuilt from each source's own `ic_strings` layout and checked against the record's floats; rotation `exp(+-i theta)` multipliers handled at every rung |
| Ladder | 0, 113, 200, 400 bits; two multiprecision rungs always required | 0, 80, 113, 160, 224, 320, 448 bits; any two successive finite runs can decide |
| Failures | exception, verdict `"error"` | a run that cannot be followed is recorded (`ok: false`) and the ladder goes on; step budgets |
| Extras | | per-run reciprocity and symplectic residuals, energy drift (double), CPU time, full-precision coefficient strings; `label_record(prior=...)` continues a stored ladder without recomputation; `redecide` re-applies the rule to stored runs; lock-box records are refused |

The module docstring states the definitions and the rule in full.

## How to run

From the investigation root, with `.env/bin/python`. At most 6 worker processes are used.

| Step | Command | CPU time measured here |
|---|---|---|
| Tests | `.env/bin/python -m pytest tests/test_labels.py -q -p no:cacheprovider` | 70 tests, 7 to 25 s |
| Rung 0, all 3,285 audited records | `experiments/010_label_audit/s01_run_ladder.py 0` | 1.1 CPU hours (about 30 minutes wall with 6 workers on the loaded machine) |
| Same-state pair (evidence for the rung-0 design) | `experiments/010_label_audit/s00_same_state_pair.py` | 0.2 CPU hours |
| Choose the multiprecision sample | `experiments/010_label_audit/s01a_select.py wave1`, then `... wave2`, then `s01b_targeted.py` | seconds |
| Multiprecision ladder, sample | `sh experiments/010_label_audit/run_ladder_sample.sh 6 1 5 wave2.ids` and `sh experiments/010_label_audit/run_ladder_targeted.sh 1 5` | 8.8 CPU hours (818 runs; about 2.5 hours wall, partly on a loaded machine) |
| Closure calibration | `experiments/010_label_audit/s03_closure_calibration.py --n 60` | about 20 minutes wall with one worker |
| Tables | `experiments/010_label_audit/s02_compare.py`, then `s04_models.py` | 1 minute |
| Check of the two-pass rung 0 | `experiments/010_label_audit/s05_check_two_pass_rung0.py` | 2 minutes |
| Full against reduced multiprecision system | `experiments/010_label_audit/s06_bench_formulations.py` | 15 seconds |

Every stage is resumable (records already in an output file are skipped). Fixed seed 20261224.

How the stored files were actually produced, where it differs from the commands above:

- Rung 0 of `stab971`, `fig8sat821` and `chor462` was run when rung 0 still had two runs; the
  third run was added afterwards by `s01u_upgrade_rung0.py` through `label_record(prior=...)`.
  `s05_check_two_pass_rung0.py` reran 90 of those records from scratch: 90 of 90 identical
  (coefficients of the three runs, closure, decision). The same script applies `redecide` to
  the stored runs of all 3,285 records: the stored decisions, verdicts, margins and errors come
  out again for all of them, so the stored files match the module as it is now **[computed
  here, `results/010_label_audit/two_pass_check.json`]**.
- The multiprecision ladder ran in several jobs, planned for at most 6 workers in total (for
  about two minutes there were 7, when a one-worker job overlapped a six-worker one before it
  was stopped; short single-process checks also ran beside the jobs): wave 1
  (rungs 1 to 4), the targeted records (separate stage files, tag `targeted`), part of wave 2
  with one worker (tag `w2`), wave 2 (rungs 1 to 4), then rung 5 as three single-subset jobs.
  Two jobs overlapped on some `euler12431` and `fig8sat821` records, so a few rung-1 and rung-2
  results are stored twice (identical values; the reader keeps one). The union is what the
  wave-2 command above produces, plus the targeted records.

## Files

`experiments/010_label_audit/`

| File | What it is |
|---|---|
| `audit_lib.py` | audited subsets and the fixed-seed samples; published reference (indices and margin with mpmath at 60 digits); reader of the stage files |
| `s00_same_state_pair.py` | one more double run per record from the unmoved state |
| `s01_run_ladder.py` | stage runner: rung 0 for everything, rung k for records still undecided |
| `s01a_select.py`, `s01b_targeted.py` | which undecided records go up the ladder |
| `s01u_upgrade_rung0.py` | one-off, see above |
| `run_ladder_sample.sh`, `run_ladder_targeted.sh` | drivers |
| `s02_compare.py` | join with published values; agreement tables |
| `s03_closure_calibration.py` | truncated starting states |
| `s04_models.py` | error-estimate coverage, decide-factor scan, precision need, cost |
| `s05_check_two_pass_rung0.py` | see above |
| `s06_bench_formulations.py` | CPU time of the full and the reduced multiprecision system on the figure-eight |

`results/010_label_audit/`

| File | What it is |
|---|---|
| `runs/<subset>.rung<k>[.tag].jsonl` | full labeller output per record after rung k (every run with coefficients as strings, closure, steps, CPU time) |
| `runs/_two_run/` | the rung-0 files before the third run was added |
| `same_state/stab971.jsonl` | the extra double run from the unmoved state |
| `selection/` | ids taken up the ladder and the strata they came from |
| `audit_records.csv` | **one row per audited record**: our verdict, margin, error, rung, bits, closure, wall and CPU seconds; published indices, margin and its uncertainty; agreement; relative differences of indices, margin and angles |
| `tables.json`, `tables.md`, `models.json`, `models.md` | every table of this README as data |
| `closure_calibration.jsonl`, `closure_calibration_summary.json` | truncation experiment |
| `two_pass_check.json`, `bench_formulations.json` | see above |
| `logs/` | console output of the jobs |

## Audited records

All masses 1, planar, zero angular momentum, periodic in the inertial frame **[read]**.

| Subset | Tier | Records audited | Published reference **[read]** |
|---|---|---|---|
| `stab971` | validation | 971 (all) | 4 multipliers and 2 angles, 40 digits; all flagged linearly stable |
| `fig8sat821` | development | 821 (all) | angles of the 82 rows flagged linearly stable (about 30 digits, from a PDF); angle and real multiplier of 12 hyperbolic-elliptic twins; otherwise only the flag (linearly stable or not) |
| `chor462` | development | 462 (all) | angles of the 150 rows flagged linearly stable; 16 twins; otherwise only the flag |
| `chor164_triv259` | development | 259 (all) | 4 multipliers, 25 digits |
| `chor164_nontriv` | development | 164 (all) | 4 multipliers, 25 digits |
| `euler12431` | validation | 408: fixed-seed sample of 400 plus the 8 flagged linearly stable | 4 multipliers, 20 digits |
| `sym4860_euler` | development | 200: fixed-seed sample | 4 multipliers, 30 digits |

The published margin is computed from the published numbers with the same definition as ours;
for a pair on the unit circle it uses the printed angle (or `atan2` of the printed multiplier), so
that a pair at 1e-20 from +1 keeps its relative accuracy. Where the printed digits cannot resolve
the margin (relative uncertainty above 1e-3) the record is left out of error statistics.

## Results

All tables are **[computed here]** by `s02_compare.py` (-> `tables.md`) and `s04_models.py`
(-> `models.md`) from the stage files; the per-record numbers are in `audit_records.csv`.
"Published" always means computed with mpmath from the numbers printed by the source.

### 1. Tests

`tests/test_labels.py`: 70 tests pass. They cover all 21 benchmark records (verdict, class,
closure, reciprocity and symplectic residuals), the margin on synthetic index pairs for every
case (elliptic-elliptic, gap-limited, elliptic-hyperbolic, hyperbolic-hyperbolic, inverse
hyperbolic, complex quadruplet near and far from the circle, both sides of a Krein collision,
both sides of +1 and of -1, continuity across a double hyperbolic pair, slacks of 1e-40 and
1e-30 in multiprecision, three pairs, one pair), the decision rule, and orbits periodic up to a
rotation: the four hierarchical benchmarks at every rung; the check that ignoring the
`exp(+-i theta)` multipliers makes them unstable; squared multipliers after two relative periods
(double and 80 bits); invariance under a turn of the frame and a shift of the starting point;
planar orbits embedded in space (12 and 14 symmetry-forced multipliers, double and 80 bits).
Also: full against reduced formulation, the published 30-digit angles of the figure-eight
reproduced at 113 bits, rebuilding of starting states for five catalogue layouts, continuation
from a stored result, the lock-box guard.

### 2. Double precision (rung 0), every audited record

**Agreement of the verdict per subset**

Reference: the sign of the published margin; for records with only a source flag, the flag.

| subset | records | with published multipliers or angles | rung 0: agree | rung 0: disagree | rung 0: undecided | final: agree | final: disagree | final: undecided | error / no reference | taken above rung 0 |
|---|---|---|---|---|---|---|---|---|---|---|
| stab971 | 971 | 971 | 210 | 0 | 761 | 290 | 0 | 681 | 0 | 80 |
| fig8sat821 | 821 | 94 | 772 | 0 | 49 | 815 | 5 | 1 | 0 | 49 |
| chor462 | 462 | 166 | 345 | 0 | 117 | 368 | 2 | 92 | 0 | 25 |
| chor164_triv259 | 259 | 259 | 189 | 0 | 70 | 209 | 0 | 50 | 0 | 20 |
| chor164_nontriv | 164 | 164 | 27 | 0 | 137 | 69 | 0 | 95 | 0 | 42 |
| euler12431 | 408 | 408 | 154 | 0 | 254 | 403 | 0 | 5 | 0 | 249 |
| sym4860_euler | 200 | 200 | 0 | 0 | 200 | 25 | 0 | 175 | 0 | 25 |

No decided verdict disagrees with a published multiplier or angle, at any rung, and at rung 0
none disagrees with a source flag either. Seven records decided on the ladder come out linearly
stable although their source does not flag them so; they are examined in section 4. In double precision the labeller
decides 1,697 of 3,285 records; the rest go up the ladder or stay undecided.

**Agreement by size of the published margin (all subsets)**

| published | |published margin| | records | rung 0: agree | rung 0: disagree | rung 0: undecided | taken above rung 0 | of those: agree | disagree | still undecided | final: agree | final: disagree | final: undecided |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| published linearly stable | < 1e-30 | 50 | 0 | 0 | 50 | 6 | 6 | 0 | 0 | 6 | 0 | 44 |
| published linearly stable | 1e-30 .. 1e-27 | 23 | 0 | 0 | 23 | 6 | 6 | 0 | 0 | 6 | 0 | 17 |
| published linearly stable | 1e-27 .. 1e-24 | 22 | 0 | 0 | 22 | 4 | 4 | 0 | 0 | 4 | 0 | 18 |
| published linearly stable | 1e-24 .. 1e-21 | 34 | 0 | 0 | 34 | 12 | 12 | 0 | 0 | 12 | 0 | 22 |
| published linearly stable | 1e-21 .. 1e-18 | 38 | 0 | 0 | 38 | 17 | 17 | 0 | 0 | 17 | 0 | 21 |
| published linearly stable | 1e-18 .. 1e-15 | 60 | 0 | 0 | 60 | 15 | 15 | 0 | 0 | 15 | 0 | 45 |
| published linearly stable | 1e-15 .. 1e-12 | 60 | 0 | 0 | 60 | 12 | 12 | 0 | 0 | 12 | 0 | 48 |
| published linearly stable | 1e-12 .. 1e-9 | 78 | 0 | 0 | 78 | 15 | 15 | 0 | 0 | 15 | 0 | 63 |
| published linearly stable | 1e-9 .. 1e-6 | 150 | 0 | 0 | 150 | 27 | 27 | 0 | 0 | 27 | 0 | 123 |
| published linearly stable | 1e-6 .. 1e-3 | 281 | 113 | 0 | 168 | 15 | 15 | 0 | 0 | 128 | 0 | 153 |
| published linearly stable | 1e-3 .. 1e0 | 411 | 243 | 0 | 168 | 6 | 6 | 0 | 0 | 249 | 0 | 162 |
| published linearly stable | >= 1 | 17 | 13 | 0 | 4 | 0 | 0 | 0 | 0 | 13 | 0 | 4 |
| published unstable | 1e-21 .. 1e-18 | 4 | 0 | 0 | 4 | 4 | 4 | 0 | 0 | 4 | 0 | 0 |
| published unstable | 1e-15 .. 1e-12 | 3 | 0 | 0 | 3 | 2 | 2 | 0 | 0 | 2 | 0 | 1 |
| published unstable | 1e-12 .. 1e-9 | 1 | 0 | 0 | 1 | 1 | 1 | 0 | 0 | 1 | 0 | 0 |
| published unstable | 1e-9 .. 1e-6 | 7 | 0 | 0 | 7 | 5 | 5 | 0 | 0 | 5 | 0 | 2 |
| published unstable | 1e-6 .. 1e-3 | 13 | 9 | 0 | 4 | 0 | 0 | 0 | 0 | 9 | 0 | 4 |
| published unstable | 1e-3 .. 1e0 | 8 | 8 | 0 | 0 | 0 | 0 | 0 | 0 | 8 | 0 | 0 |
| published unstable | >= 1 | 1002 | 351 | 0 | 651 | 326 | 326 | 0 | 0 | 677 | 0 | 325 |

**Agreement by size of the published margin (stab971)**

| published | |published margin| | records | rung 0: agree | rung 0: disagree | rung 0: undecided | taken above rung 0 | of those: agree | disagree | still undecided | final: agree | final: disagree | final: undecided |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| published linearly stable | < 1e-30 | 50 | 0 | 0 | 50 | 6 | 6 | 0 | 0 | 6 | 0 | 44 |
| published linearly stable | 1e-30 .. 1e-27 | 23 | 0 | 0 | 23 | 6 | 6 | 0 | 0 | 6 | 0 | 17 |
| published linearly stable | 1e-27 .. 1e-24 | 22 | 0 | 0 | 22 | 4 | 4 | 0 | 0 | 4 | 0 | 18 |
| published linearly stable | 1e-24 .. 1e-21 | 27 | 0 | 0 | 27 | 6 | 6 | 0 | 0 | 6 | 0 | 21 |
| published linearly stable | 1e-21 .. 1e-18 | 29 | 0 | 0 | 29 | 10 | 10 | 0 | 0 | 10 | 0 | 19 |
| published linearly stable | 1e-18 .. 1e-15 | 48 | 0 | 0 | 48 | 5 | 5 | 0 | 0 | 5 | 0 | 43 |
| published linearly stable | 1e-15 .. 1e-12 | 52 | 0 | 0 | 52 | 11 | 11 | 0 | 0 | 11 | 0 | 41 |
| published linearly stable | 1e-12 .. 1e-9 | 65 | 0 | 0 | 65 | 4 | 4 | 0 | 0 | 4 | 0 | 61 |
| published linearly stable | 1e-9 .. 1e-6 | 125 | 0 | 0 | 125 | 12 | 12 | 0 | 0 | 12 | 0 | 113 |
| published linearly stable | 1e-6 .. 1e-3 | 220 | 69 | 0 | 151 | 11 | 11 | 0 | 0 | 80 | 0 | 140 |
| published linearly stable | 1e-3 .. 1e0 | 299 | 134 | 0 | 165 | 5 | 5 | 0 | 0 | 139 | 0 | 160 |
| published linearly stable | >= 1 | 11 | 7 | 0 | 4 | 0 | 0 | 0 | 0 | 7 | 0 | 4 |

The same table for each of the other subsets is in `tables.md`.

Below a published margin of 1e-6 no record is decided in double precision (0 of 530).
Between 1e-6 and 1e-3 it is 122 of 294, above 1e-3 615 of 1438.

**Why rung 0 was redesigned.** Two double-precision runs from the same rounded state agree with
each other much better than they agree with the truth, because they share the error made by
rounding the catalogue state to 16 digits, and on orbits with close approaches the margin
responds to that rounding far more strongly than to the tolerance.

**Rung 0 rules compared (double precision only)**

| subset | rule | records | decided | decided wrongly |
|---|---|---|---|---|
| stab971 | original version (same state, spectral-radius shortcut) | 971 | 562 | 281 |
| stab971 | same state, no shortcut | 971 | 292 | 11 |
| stab971 | same state, large-multiplier shortcut of this version without its closure condition | 971 | 333 | 52 |
| stab971 | this version (three runs, states one unit in the last place apart, scaled error) | 971 | 210 | 0 |

All 971 are published as linearly stable, and every one taken up the ladder here came out
linearly stable with the published margin (section 3), so "decided wrongly" means a decided
"unstable".

**Rung 0: actual error of the margin divided by the estimate used by the rule**

| subset | runs compared | records | median | 90 % | 99 % | max | share above 10 |
|---|---|---|---|---|---|---|---|
| stab971 | three runs (this version) | 963 | 1.49e-03 | 1.16e-01 | 1.05e+00 | 1.58e+00 | 0.00 % |
| stab971 | two runs, second from the moved state | 963 | 2.61e-03 | 3.47e-01 | 5.58e+00 | 2.98e+02 | 0.52 % |
| stab971 | two runs from the same state | 962 | 3.24e-03 | 5.21e-01 | 8.79e+00 | 2.51e+02 | 0.94 % |
| fig8sat821 | three runs (this version) | 94 | 5.14e-02 | 1.46e-01 | 3.12e-01 | 1.15e+00 | 0.00 % |
| fig8sat821 | two runs, second from the moved state | 94 | 6.67e-02 | 2.77e-01 | 4.45e+00 | 1.04e+01 | 1.06 % |
| chor462 | three runs (this version) | 166 | 3.20e-02 | 1.02e-01 | 2.60e-01 | 6.90e-01 | 0.00 % |
| chor462 | two runs, second from the moved state | 166 | 5.15e-02 | 2.54e-01 | 4.57e+00 | 8.20e+00 | 0.00 % |
| chor164_triv259 | three runs (this version) | 259 | 1.24e-01 | 3.91e-01 | 1.35e+00 | 2.85e+00 | 0.00 % |
| chor164_triv259 | two runs, second from the moved state | 259 | 2.15e-01 | 9.65e-01 | 7.08e+00 | 1.45e+01 | 0.39 % |
| chor164_nontriv | three runs (this version) | 164 | 7.20e-03 | 1.98e-01 | 1.01e+00 | 5.57e+00 | 0.00 % |
| chor164_nontriv | two runs, second from the moved state | 164 | 1.03e-02 | 6.22e-01 | 1.98e+00 | 6.34e+00 | 0.00 % |
| euler12431 | three runs (this version) | 407 | 1.24e-02 | 3.68e-01 | 1.20e+00 | 6.89e+00 | 0.00 % |
| euler12431 | two runs, second from the moved state | 407 | 1.97e-02 | 7.98e-01 | 9.40e+00 | 4.56e+01 | 0.98 % |
| sym4860_euler | three runs (this version) | 186 | 7.36e-02 | 3.56e+00 | 1.87e+05 | 3.18e+06 | 6.99 % |
| sym4860_euler | two runs, second from the moved state | 186 | 3.04e-01 | 1.28e+01 | 3.74e+06 | 1.19e+09 | 10.75 % |
| all | three runs (this version) | 2239 | 2.11e-02 | 3.20e-01 | 2.83e+00 | 3.18e+06 | 0.58 % |
| all | two runs, second from the moved state | 2239 | 3.53e-02 | 1.00e+00 | 1.43e+01 | 1.19e+09 | 1.38 % |
| all | two runs from the same state | 962 | 3.24e-03 | 5.21e-01 | 8.79e+00 | 2.51e+02 | 0.94 % |

**Rung 0: the same ratio against the closure error of the double-precision run (all subsets)**

"sign wrong" counts runs whose margin has the wrong sign (whether decided or not); "unscaled" uses the largest pairwise difference without the closure factor.

| closure error | records | decided | sign wrong | scaled estimate: 90 % | 99 % | max | share above 10 | unscaled: 90 % | 99 % | max | share above 10 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 0 .. 1e-12 | 111 | 83 | 9 | 1.73e-01 | 6.65e-01 | 6.90e-01 | 0.00 % | 6.36e-01 | 1.05e+00 | 1.23e+00 | 0.00 % |
| 1e-12 .. 1e-09 | 709 | 428 | 96 | 1.47e-01 | 5.41e-01 | 2.85e+00 | 0.00 % | 1.24e+00 | 4.07e+00 | 1.09e+01 | 0.28 % |
| 1e-09 .. 1e-06 | 430 | 226 | 99 | 2.87e-01 | 1.04e+00 | 6.89e+00 | 0.00 % | 1.24e+00 | 4.94e+00 | 1.40e+01 | 0.23 % |
| 1e-06 .. 0.001 | 545 | 0 | 252 | 2.31e-01 | 1.07e+00 | 2.19e+00 | 0.00 % | 1.21e+00 | 3.05e+00 | 7.15e+00 | 0.00 % |
| 0.001 .. inf | 444 | 0 | 78 | 1.01e+00 | 7.69e+03 | 3.18e+06 | 2.93 % | 1.73e+00 | 1.23e+04 | 7.61e+07 | 5.41 % |

With three runs and closure below 1e-3 the estimate was never too small by more than a factor
6.9 (1,795 records). Above 1e-3 the trajectory has left the orbit and the estimate means
nothing (this is where the large ratios of `sym4860_euler` in the table before come from); the
absolute closure bound (1e-6) keeps those runs from deciding.

**Rung 0: closure bound scan (margin rule; the shortcut keeps its own bound of 1e-9)**

| closure bound | decided | wrong |
|---|---|---|
| 1e-12 | 768 | 0 |
| 1e-09 | 1470 | 0 |
| 1e-06 | 1697 | 0 |
| 1e-05 | 1789 | 0 |
| 0.0001 | 1859 | 0 |
| 0.001 | 1879 | 0 |
| 0.01 | 1892 | 0 |
| 0.1 | 1892 | 0 |
| inf | 1892 | 0 |

With the scaled estimate the absolute closure bound is not what prevents wrong decisions (none
at any bound); it only removes runs whose estimate can no longer be trusted.

**Rung 0: decide factor scan (all audited records with a reference)**

| decide factor | records | three runs: decided | wrong | two runs (moved state): decided | wrong |
|---|---|---|---|---|---|
| 3 | 3285 | 1725 | 0 | 1746 | 1 |
| 10 | 3285 | 1697 | 0 | 1709 | 0 |
| 30 | 3285 | 1670 | 0 | 1681 | 0 |
| 100 | 3285 | 1649 | 0 | 1655 | 0 |

**Relative difference from the published values (records whose verdict agrees)**

| subset | group | records | indices: median | indices: max | margin: median | margin: max | angles: median | angles: max |
|---|---|---|---|---|---|---|---|---|
| stab971 | decided in double | 210 | 6.94e-09 | 6.48e-06 | 1.12e-06 | 5.85e-03 | 3.92e-07 | 2.92e-03 |
| stab971 | decided above rung 0 | 80 | 2.59e-34 | 1.05e-12 | 8.13e-20 | 9.65e-10 | 4.06e-20 | 4.82e-10 |
| fig8sat821 | decided in double | 59 | 1.50e-09 | 8.13e-08 | 2.45e-07 | 4.21e-03 | 1.19e-07 | 2.11e-03 |
| fig8sat821 | decided above rung 0 | 35 | 1.24e-27 | 7.54e-17 | 7.67e-19 | 5.24e-10 | 3.83e-19 | 2.62e-10 |
| chor462 | decided in double | 98 | 2.66e-08 | 1.22e-06 | 7.64e-07 | 8.44e-03 | 2.16e-07 | 4.23e-03 |
| chor462 | decided above rung 0 | 22 | 5.38e-27 | 4.12e-16 | 5.47e-19 | 3.81e-09 | 2.02e-19 | 1.91e-09 |
| chor164_triv259 | decided in double | 189 | 6.11e-08 | 1.88e-03 | 7.61e-09 | 9.81e-05 | 6.60e-08 | 4.90e-05 |
| chor164_triv259 | decided above rung 0 | 20 | 7.90e-13 | 5.46e-09 | 6.67e-14 | 1.05e-10 | 7.66e-20 | 4.75e-17 |
| chor164_nontriv | decided in double | 27 | 3.39e-06 | 9.25e-04 | 3.66e-07 | 3.65e-05 | - | - |
| chor164_nontriv | decided above rung 0 | 42 | 2.06e-11 | 4.34e-07 | 1.19e-12 | 4.23e-09 | - | - |
| euler12431 | decided in double | 154 | 8.94e-07 | 1.98e-03 | 2.03e-07 | 3.85e-05 | 5.17e-11 | 8.18e-09 |
| euler12431 | decided above rung 0 | 249 | 6.64e-12 | 1.51e-06 | 1.46e-12 | 1.82e-08 | 6.03e-12 | 6.84e-12 |
| sym4860_euler | decided above rung 0 | 25 | 2.24e-14 | 3.98e-10 | 2.10e-15 | 3.98e-10 | - | - |

In double precision the smaller index of a strongly unstable orbit is poorly determined (it is
the difference of two traces of size lambda^2); the verdict does not depend on it.

### 3. Multiprecision ladder (sample)

Selection (`s01a_select.py`, `selection/selection_wave2.json`): from the records undecided at
rung 0, a fixed-seed random order inside strata of the published margin, a cap on the number of
integration steps, a quota per stratum; plus 7 targeted records (`s01b_targeted.py`). 490
records were taken above rung 0, up to 224 bits; the 320-bit rung was run for the 8 of them
still undecided there. 489 of the 490 are decided.

**Rung at which the verdict was decided**

| subset | rung 0 (double) | rung 1 (80 bits) | rung 2 (113 bits) | rung 3 (160 bits) | rung 4 (224 bits) | rung 5 (320 bits) | rung 6 (448 bits) | undecided at the rung reached |
|---|---|---|---|---|---|---|---|---|
| stab971 | 210 | 8 | 27 | 25 | 19 | 1 | 0 | 681 |
| fig8sat821 | 772 | 7 | 22 | 13 | 2 | 4 | 0 | 1 |
| chor462 | 345 | 3 | 11 | 9 | 0 | 2 | 0 | 92 |
| chor164_triv259 | 189 | 11 | 4 | 5 | 0 | 0 | 0 | 50 |
| chor164_nontriv | 27 | 31 | 11 | 0 | 0 | 0 | 0 | 95 |
| euler12431 | 154 | 222 | 27 | 0 | 0 | 0 | 0 | 5 |
| sym4860_euler | 0 | 5 | 13 | 7 | 0 | 0 | 0 | 175 |

**Multiprecision pairs: actual error of the upper run divided by the estimate**

(only where the actual error is above ten times the uncertainty of the published margin)

| pair (bits) | pairs | median | 90 % | 99 % | max | share above 10 |
|---|---|---|---|---|---|---|
| double -> 80 | 473 | 1.14e-08 | 1.16e-07 | 1.15e-02 | 6.72e+00 | 0.00 % |
| 80 -> 113 | 187 | 9.59e-11 | 1.17e-09 | 1.22e-06 | 2.85e-05 | 0.00 % |
| 113 -> 160 | 75 | 7.88e-15 | 3.59e-14 | 7.18e-14 | 7.18e-14 | 0.00 % |
| 160 -> 224 | 20 | 4.19e-20 | 1.29e-19 | 2.59e-19 | 2.78e-19 | 0.00 % |

**Multiprecision pairs: decide factor scan**

| decide factor | deciding pairs, records with published multipliers or angles | against the published sign | deciding pairs, records with a source flag only | against the flag (see section 4) |
|---|---|---|---|---|
| 3 | 487 | 0 | 16 | 7 |
| 10 | 473 | 0 | 16 | 7 |
| 30 | 461 | 0 | 15 | 7 |
| 100 | 452 | 0 | 15 | 7 |

The estimate of a multiprecision pair is the error of its lower run, so it is very conservative
for the upper run whose margin is reported.

### 4. Individual investigations

**Disagreements (any rung, against published values or flags)**

| id | T* | source flag | published margin | our verdict | by | our margin | error | bits | closure | vs reference (published values; the flag where nothing else is published) | vs flag | rung 0 | same starting state in stab971 (published margin there) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| hristov-fig8sat821-0418 | 249.4 | False | - | stable | margin | 7.53e-54 | 4.64e-61 | 320 | 4.59e-93 | DISAGREE | DISAGREE | undecided | - |
| hristov-fig8sat821-0419 | 249.4 | False | - | stable | margin | 7.53e-54 | 2.30e-60 | 320 | 8.55e-93 | DISAGREE | DISAGREE | undecided | - |
| hristov-fig8sat821-0648 | 378.7 | False | - | stable | margin | 3.25e-36 | 5.09e-41 | 224 | 6.37e-64 | DISAGREE | DISAGREE | undecided | hristov-stab971-0197 (3.25e-36) |
| hristov-fig8sat821-0766 | 508.0 | False | - | stable | margin | 2.22e-34 | 8.86e-41 | 224 | 1.24e-63 | DISAGREE | DISAGREE | undecided | hristov-stab971-0354 (2.22e-34) |
| hristov-fig8sat821-0810 | 563.5 | False | - | stable | margin | 1.98e-55 | 4.57e-60 | 320 | 1.20e-92 | DISAGREE | DISAGREE | undecided | - |
| hristov-chor462-234 | 877.6 | False | - | stable | margin | 2.11e-40 | 2.19e-59 | 320 | 4.15e-92 | DISAGREE | DISAGREE | undecided | - |
| hristov-chor462-235 | 877.6 | False | - | stable | margin | 2.11e-40 | 1.34e-59 | 320 | 2.95e-92 | DISAGREE | DISAGREE | undecided | - |

What the table shows, case by case. All seven disagreements are with a source flag (the row
is not flagged as linearly stable in the 2022 satellite table or the 2023 choreography table);
in all seven our verdict is linearly stable with a margin below 1e-33; none is with a
published multiplier or angle.

- **`fig8sat821` rows 648 and 766.** The 2022 table does not mark them as linearly stable **[read]**; the
  971 database lists the same starting states (rows 197 and 354; equal to 25 digits by the
  loader's `ic_key` **[read]**) as linearly stable with smaller angles 2.87e-19 and 2.37e-18
  turns **[read]**, that is margins 3.246e-36 and 2.219e-34. Our ladder, run independently on
  the records of both databases: at 113 bits the margins are -2.9e-27 and -3.5e-27 (wrong sign,
  pure rounding error, and correctly left undecided); at 160 bits +3.246e-36 and +2.219e-34; at
  224 bits the same values with error estimates of 5e-41 and 9e-41, closure 6e-64 and 1e-63.
  So it is neither our precision, nor a twin confusion, nor the parametrisation: the labeller
  agrees with the later source, and a computation with fewer than about 145 bits cannot see
  these margins. The working precision behind the 2022 flags was not checked here.
- **`fig8sat821` rows 418 and 419** (two starting states of one solution, T* = 249.42), **row
  810** (T* = 563.48) and **`chor462` rows 234 and 235** (two starting states of one solution,
  T* = 877.56). Not flagged as linearly stable **[read]**; no multipliers are published for them; none has a
  row with the same T* (40 digits) in the 971 list, and T* = 877.56 is outside that list's
  range T* < 800 **[read]**. On the ladder one index equals 2 within the error of every rung up
  to 160 bits (slack about +-1e-17, +-1e-27, +-1e-41, changing sign from rung to rung). At 224
  bits the slack is +7.5305e-54 for rows 418 and 419 (the two records agree to 5 digits although
  they start from different states), +1.9803e-55 for row 810 and +2.1099e-40 for both `chor462`
  rows; the 320-bit runs give the same values with error estimates between 5e-61 and 2e-59 and
  closure between 5e-93 and 4e-92. By this computation the pairs are elliptic, at about 4.4e-28,
  7.1e-29 and 2.3e-21 turns from +1. It is not our precision (two precisions agree and, for two
  of the three solutions, two starting states agree), not a twin confusion (each record is
  integrated from its own state; row 817, next to row 810 in T*, comes out unstable with margin
  -8.8e-57) and not the parametrisation (the closure errors above). The likeliest reading is
  that the flag means "not established as linearly stable at the precision used": the 971 paper
  says that orbits with a pair very close to +1 that failed its verification were discarded
  (quoted in `notes/02_index_topology_twins.md`, section 3.5 **[read]**). Whether the 2022 and
  2023 tables followed the same policy was not checked. Margins of this size are 30 and more decades below
  the marginal threshold recommended below; the point for the campaign is that a missing flag in those two tables is not a
  statement that an orbit is linearly unstable.
- **No decided verdict contradicts a published multiplier or angle.** Of the 1,210 records
  with published values that are decided, all have the published sign. For the 473 of them
  decided above rung 0 the relative difference of the margin from the published one has median
  2e-13 and maximum 2e-08 (the maximum is an 80-bit run against 20 printed digits); the
  stability angles of the 135 elliptic-elliptic ones agree to a median of 1e-19 (relative; maximum 2e-09).
- **Twins.** In every published special pair whose two members were taken to a decision, the
  labeller returns "stable" for the stable member and "unstable" for its hyperbolic-elliptic
  twin, with margins of opposite sign and (except for the figure-eight and its own twin) equal
  size to 3 or more digits, down to +-1.3e-20 (table below). Each record is integrated from its
  own starting state, so equal T* cannot mix two orbits up: rows 607 and 608 of `fig8sat821`,
  which share T* to 50 digits **[read]**, are both decided unstable in double precision with
  margins -58.09768763 that differ in the 11th digit.
- **Parametrisation.** Every record taken above rung 0 was rebuilt from its strings
  (`ic_origin` = `hristov:euler_half_twist` for all 490) and every decided one closes below
  1e-6 by construction of the rule; the multiprecision runs of the linearly stable records close to
  between 1e-17 and 1e-93 depending on the rung.
- **Records flagged by `data/hristov/PROVENANCE.md`.** `stab971` row 92, whose multipliers the
  provenance check could not reproduce in double precision, is left undecided at rung 0 here
  (closure 5.7e-8, the three double-precision margins scatter by more than 1e5); it was not in
  the ladder sample. The most marginal published orbit, `stab971` row 206 (smaller angle 1.9e-21 turns **[read]**, margin 1.4e-40), was not in the sample either: its three double-precision margins scatter by 7e6 (closure 1.3e-7), and the model puts its need at about 190 bits, that is a decision at the 320-bit rung.
- **Undecided after the ladder.** One record taken up the ladder is still undecided at 320 bits: `fig8sat821` row 694 (T* = 434.17, not flagged as linearly stable). The slack 2 - rho of one pair is +2.7e-17, -2.3e-26, -1.8e-41, -4.5e-60 and +3.0e-89 at 80, 113, 160, 224 and 320 bits: it follows the working precision, so the pair is at +1 as far as 320 bits can tell (|margin| below about 5e-60; an exact degeneracy or a smaller splitting). Every other record taken up was decided. The other 1,098 "undecided" records in the tables were not attempted above double precision.

**Special pairs of fig8sat821 and chor462 (a linearly stable orbit and its hyperbolic-elliptic twin; roles as published)**

| id | T* | published role | partner row | published margin | our verdict | our margin | error | bits | against published |
|---|---|---|---|---|---|---|---|---|---|
| hristov-fig8sat821-0001 | 9.2377 | stable member | 2 | 2.8000e-03 | stable | 2.8000e-03 | 6.9e-12 | 0 | agree |
| hristov-fig8sat821-0002 | 9.2377 | hyperbolic-elliptic member | 1 | -8.3877e-03 | unstable | -8.3877e-03 | 5.1e-13 | 0 | agree |
| hristov-fig8sat821-0168 | 157.0322 | stable member | 169 | 1.5689e-04 | stable | 1.5689e-04 | 2.9e-08 | 0 | agree |
| hristov-fig8sat821-0169 | 157.0322 | hyperbolic-elliptic member | 168 | -1.5689e-04 | unstable | -1.5689e-04 | 6.4e-09 | 0 | agree |
| hristov-fig8sat821-0182 | 157.0331 | hyperbolic-elliptic member | 183 | -1.6566e-06 | unstable | -1.6564e-06 | 2.3e-09 | 0 | agree |
| hristov-fig8sat821-0183 | 157.0331 | stable member | 182 | 1.6566e-06 | stable | 1.6565e-06 | 2.0e-08 | 0 | agree |
| hristov-fig8sat821-0184 | 157.0368 | stable member | 185 | 2.9519e-10 | stable | 2.9519e-10 | 5.3e-18 | 113 | agree |
| hristov-fig8sat821-0185 | 157.0368 | hyperbolic-elliptic member | 184 | -2.9519e-10 | unstable | -2.9519e-10 | 3.1e-18 | 113 | agree |
| hristov-fig8sat821-0413 | 249.1902 | stable member | 414 | 4.6043e-04 | stable | 4.6043e-04 | 1.1e-08 | 0 | agree |
| hristov-fig8sat821-0414 | 249.1902 | hyperbolic-elliptic member | 413 | -4.6042e-04 | unstable | -4.6042e-04 | 6.6e-09 | 0 | agree |
| hristov-fig8sat821-0516 | 286.3497 | stable member | 517 | 2.5412e-08 | stable | 2.5412e-08 | 2.0e-17 | 113 | agree |
| hristov-fig8sat821-0517 | 286.3497 | hyperbolic-elliptic member | 516 | -2.5412e-08 | unstable | -2.5412e-08 | 1.6e-09 | 80 | agree |
| hristov-fig8sat821-0566 | 314.0662 | stable member | 568(9) | 8.7407e-06 | stable | 8.7371e-06 | 6.2e-08 | 0 | agree |
| hristov-fig8sat821-0567 | 314.0662 | stable member | 568(9) | 8.7407e-06 | stable | 8.7350e-06 | 2.1e-07 | 0 | agree |
| hristov-fig8sat821-0568 | 314.0662 | hyperbolic-elliptic member | 566(7) | -8.7216e-06 | unstable | -8.7305e-06 | 6.1e-08 | 0 | agree |
| hristov-fig8sat821-0569 | 314.0662 | hyperbolic-elliptic member | 566(7) | -8.7216e-06 | unstable | -8.7085e-06 | 1.4e-07 | 0 | agree |
| hristov-fig8sat821-0601 | 341.7937 | hyperbolic-elliptic member | 602 | -9.8284e-19 | unstable | -9.8284e-19 | 1.2e-27 | 160 | agree |
| hristov-fig8sat821-0602 | 341.7937 | stable member | 601 | 9.8284e-19 | stable | 9.8284e-19 | 9.9e-28 | 160 | agree |
| hristov-fig8sat821-0709 | 452.5880 | hyperbolic-elliptic member | 710 | -1.1621e-07 | unstable | -1.1621e-07 | 1.4e-09 | 80 | agree |
| hristov-fig8sat821-0710 | 452.5880 | stable member | 709 | 1.1621e-07 | stable | 1.1621e-07 | 3.9e-09 | 80 | agree |
| hristov-fig8sat821-0811 | 563.4799 | hyperbolic-elliptic member | 812 | -2.7226e-08 | unstable | -2.7226e-08 | 9.1e-12 | 113 | agree |
| hristov-fig8sat821-0812 | 563.4799 | stable member | 811 | 2.7248e-08 | stable | 2.7248e-08 | 1.1e-11 | 113 | agree |
| hristov-fig8sat821-0815 | 563.4800 | hyperbolic-elliptic member | 816 | -1.3441e-20 | unstable | -1.3441e-20 | 1.3e-26 | 160 | agree |
| hristov-fig8sat821-0816 | 563.4800 | stable member | 815 | 1.3441e-20 | stable | 1.3441e-20 | 1.4e-26 | 160 | agree |


(Rows of `fig8sat821` only; the 31 rows of `chor462` are in `tables.md`.)

### 5. Precision needed, and what it costs

**CPU time per integration step of a multiprecision run (reduced system)**

| bits | runs | CPU ms per step: median | 10 % | 90 % | steps relative to the double run | total CPU s |
|---|---|---|---|---|---|---|
| 80 | 490 | 3.47 | 2.83 | 3.67 | 0.99 | 5690 |
| 113 | 203 | 6.86 | 6.47 | 7.15 | 0.96 | 6787 |
| 160 | 88 | 15.97 | 14.77 | 16.30 | 0.95 | 7306 |
| 224 | 29 | 40.79 | 37.72 | 46.83 | 0.94 | 7045 |
| 320 | 8 | 108.13 | 106.91 | 108.81 | 0.93 | 4735 |

Power-law fit of the medians: 7.40 ms x (bits / 113)^2.51 per step. Used below: 80 bits 3.5 ms, 113 bits 6.9 ms, 160 bits 16.0 ms, 224 bits 40.8 ms, 320 bits 108.1 ms, 448 bits 233.2 ms.

**Integration steps per unit of scale-free period T* (double precision, tolerance 1e-18), and rung-0 CPU time**

| subset | records | steps / T*: median | 90 % | max | rung 0 CPU s per record: median | rung 0 CPU s: total |
|---|---|---|---|---|---|---|
| stab971 | 965 | 22.8 | 39.6 | 58.5 | 1.70 | 2060 |
| fig8sat821 | 821 | 10.9 | 12.2 | 20.5 | 0.48 | 420 |
| chor462 | 462 | 10.4 | 11.6 | 20.5 | 1.64 | 753 |
| chor164_triv259 | 259 | 11.7 | 13.9 | 20.5 | 0.64 | 177 |
| chor164_nontriv | 164 | 21.1 | 28.4 | 51.2 | 0.88 | 140 |
| euler12431 | 407 | 24.6 | 38.3 | 118.6 | 0.27 | 119 |
| sym4860_euler | 192 | 37.2 | 62.4 | 567.3 | 0.68 | 177 |

Model: the margin error falls by a factor 2 per bit, so the precision at which the margin
becomes decidable is need = 52 + log2(10 x double-precision error / |margin|). Checked on the
records that the ladder decided:

**Check of the precision model on the records decided above rung 0**

Predicted lowest adequate rung (from the double-precision error) against the lower run of the pair that actually decided.

| predicted (bits) | actual (bits) | records |
|---|---|---|
| 52 | 52 | 274 |
| 80 | 52 | 12 |
| 80 | 80 | 104 |
| 80 | 113 | 8 |
| 113 | 80 | 2 |
| 113 | 113 | 49 |
| 113 | 160 | 1 |
| 160 | 80 | 1 |
| 160 | 113 | 1 |
| 160 | 160 | 18 |
| 160 | 224 | 1 |

Same rung: 445 of 471; within one rung: 470.

Applied to every record with a published margin:

**Working precision at which the margin becomes decidable: model for every record (stab971)**

need = 52 + log2(10 x actual double-precision error / |published margin|) bits

| bits needed | records | integration steps (double run) | ladder goes up to (bits) | estimated CPU hours for the ladder |
|---|---|---|---|---|
| <= 52 (double) | 277 | 1754083 | - | 0.0 |
| 52 .. 80 | 286 | 3234420 | 113 | 9.3 |
| 80 .. 113 | 185 | 2720844 | 160 | 19.9 |
| 113 .. 160 | 144 | 2611243 | 224 | 48.7 |
| 160 .. 224 | 57 | 1252157 | 320 | 60.9 |
| 224 .. 320 | 14 | 428149 | 448 | 48.6 |
| > 320 | 0 | 0 | > 448 | not estimated |
| double run not finite | 8 | - | - | not estimated |

Estimated total: 187 CPU hours.

(`models.md` has the same table for all published stable and all published unstable records.)

**Precision cap: records decided and CPU cost of the whole ladder, model (stab971; 971 records, 8 of them with no finite double-precision run and not counted as decided)**

| ladder stops at | decided (model) | share | CPU hours, cumulative | CPU hours added by this rung |
|---|---|---|---|---|
| double only | 277 | 29 % | 0 | - |
| 80 bits | 277 | 29 % | 9.9 | 9.9 |
| 113 bits | 563 | 58 % | 29.4 | 19.5 |
| 160 bits | 748 | 77 % | 60.5 | 31.1 |
| 224 bits | 892 | 92 % | 109.1 | 48.6 |
| 320 bits | 949 | 98 % | 159.6 | 50.5 |
| 448 bits | 963 | 99 % | 187.3 | 27.7 |

Reading of these tables for the question "how many of the published linearly stable orbits
need more than 113 bits, and what does it cost":

- 215 of the 971 (22 %) have a margin that only becomes decidable above 113 bits of working
  precision (need > 113), 71 above 160 bits and 14 above 224 bits; 8 more could not be
  followed at all in double precision, so the model gives no number for them. Because a
  decision needs two rungs, a ladder that stops at 113 bits decides only the records with
  need <= 80: 563 of 971.
- Deciding all of them by this ladder is estimated at 187 CPU hours (model), of which the
  records that need more than 113 bits take 158. Measured examples: `stab971` row 197
  (T* = 379, 3,700 steps, margin 3.2e-36) took 14 + 27 + 60 + 171 = 272 CPU seconds for the four
  multiprecision rungs up to 224 bits; `stab971` row 51 (T* = 194, 8,100 steps, margin 4.7e-32) took 30 + 56 + 129 + 310 + 845 = 1,370 CPU seconds up to 320 bits; `chor462` row 234 (T* = 878, 8,200 steps, margin 2.1e-40) 1,450 CPU seconds. The whole audit used 9.8 CPU hours (1.1 for rung 0, 8.8 for 818 multiprecision runs).
- The need is set by two things: the size of the margin (each factor of 10 costs 3.3 bits) and
  the error of the double-precision margin, which grows with the period (table by T*: median
  from 1e-7 below T* = 100 to 0.5 above T* = 700 for `stab971`, with a 90th percentile that is
  many orders larger, where the double-precision trajectory leaves the orbit).
- For strongly unstable orbits the cost is not the margin but following the orbit: the double
  run fails for a largest multiplier above about 1e8, and the multiprecision run that
  succeeds still needs the next rung to confirm it.

**stab971: double-precision error and precision need against the scale-free period**

| T* | records | double error of the margin: median | 90 % | published margin: median | bits needed: median | 90 % | max | decided in double |
|---|---|---|---|---|---|---|---|---|
| 0 .. 100 | 15 | 1.05e-07 | 2.91e-05 | 3.30e-02 | 36 | 53 | 78 | 9 |
| 100 .. 200 | 41 | 1.42e-04 | 1.45e-01 | 1.46e-05 | 56 | 141 | 157 | 12 |
| 200 .. 300 | 57 | 1.67e-03 | 1.24e+02 | 1.92e-04 | 59 | 149 | 186 | 10 |
| 300 .. 400 | 103 | 2.34e-02 | 2.85e+06 | 8.74e-06 | 68 | 155 | 191 | 21 |
| 400 .. 500 | 120 | 4.92e-03 | 9.11e+03 | 2.25e-06 | 72 | 129 | 189 | 27 |
| 500 .. 600 | 169 | 5.17e-02 | 1.89e+08 | 2.73e-05 | 68 | 147 | 244 | 41 |
| 600 .. 700 | 217 | 4.20e-01 | 2.29e+14 | 1.93e-06 | 75 | 160 | 287 | 49 |
| 700 .. 800 | 249 | 4.93e-01 | 1.05e+19 | 8.01e-07 | 78 | 156 | 239 | 41 |

**Published unstable orbits by largest published multiplier**

| largest multiplier | records | double run not finite | double closure error: median | decided in double | taken above rung 0 | of those, decided with upper run at |
|---|---|---|---|---|---|---|
| 1e0 .. 1e2 | 59 | 0 | 2.03e-12 | 39 | 13 | 80 bits: 3, 113 bits: 6, 160 bits: 4 |
| 1e2 .. 1e4 | 61 | 0 | 3.35e-11 | 59 | 2 | 80 bits: 2 |
| 1e4 .. 1e6 | 127 | 0 | 2.04e-09 | 105 | 17 | 80 bits: 15, 113 bits: 2 |
| 1e6 .. 1e8 | 225 | 0 | 4.63e-07 | 123 | 96 | 80 bits: 85, 113 bits: 11 |
| 1e8 .. 1e12 | 352 | 2 | 1.09e-04 | 42 | 184 | 80 bits: 161, 113 bits: 23 |
| 1e12 .. 1e16 | 131 | 4 | 1.93e+00 | 0 | 13 | 80 bits: 2, 113 bits: 10, 160 bits: 1 |
| 1e16 .. 1e24 | 81 | 9 | 5.64e+00 | 0 | 13 | 113 bits: 7, 160 bits: 6 |
| 1e24 .. 1e40 | 2 | 0 | 5.13e+00 | 0 | 0 | - |

### 6. Closure calibration (starting states that are not converged)

`s03_closure_calibration.py`: 180 development-tier orbits decided at rung 0, each relabelled in
double precision after rounding (vx, vy, T) to 6, 8, 10 and 12 significant digits (720 cases).

| digits kept | cases | closure error: median | max | true shift / estimate of the rule: median | 99 % | max | estimate covers the shift | 10 x estimate covers | decided | decided wrongly | sign of the margin changed |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 6 | 180 | 1.3e-03 | 3.4e+01 | 0.06 | 6.4 | 99.3 | 96.7 % | 98.9 % | 0 | 0 | 20 |
| 8 | 180 | 1.7e-05 | 1.4e+00 | 0.07 | 1.0 | 3.9 | 98.9 % | 100.0 % | 11 | 0 | 1 |
| 10 | 180 | 1.3e-07 | 3.4e-01 | 0.08 | 0.9 | 5.8 | 98.9 % | 100.0 % | 118 | 0 | 0 |
| 12 | 180 | 1.2e-09 | 6.9e-03 | 0.07 | 2.3 | 7.8 | 96.1 % | 100.0 % | 161 | 0 | 0 |
| all | 720 | 6.0e-06 | 3.4e+01 | 0.07 | 2.5 | 99.3 | 97.6 % | 99.7 % | 290 | 0 | 21 |

The unscaled difference of the runs misses this error completely (it is 1e2 to 1e11 times too
small): all runs follow the same wrong trajectory. `closure x jac_max` is too small by up to
5e3; `closure x jac_max^2` is never too small but is typically 2,700 times too large. The scaled
estimate of the rule is within a factor 10 in 99.7 % of the cases, and in all cases with 8 or
more digits. By closure error: the true shift never exceeds 7.8 times the estimate below a closure of 0.1 (677 cases) and does so by up to 99 above (43 cases, 5 % beyond a factor 10). Counting a case as decided when |margin| > 10 x estimate, a closure bound of 1e-6 / 1e-4 / 1e-3 / none decides 290 / 414 / 449 / 459 of the 720 cases, none wrongly (`closure_calibration_summary.json`).

## Recommendations for `PROTOCOL.md` (outcome O1)

Each number is what `src/rfi/labels.py` now uses, with the evidence for it.

| Quantity | Recommended value | Evidence (all computed here) |
|---|---|---|
| Rung 0 | three double-precision runs: tolerances 1e-15, 1e-15, 1e-18; the second and third from the state moved by one unit in the last place (two different sign patterns) | two runs from the same state: 11 decided verdicts of 971 contradict the published one; one moved state: none wrong, but the true error exceeded 10 x the estimate for 0.5 % of `stab971`; two moved states: largest ratio 6.9 over the records that close below 1e-3 |
| Error estimate | largest pairwise difference of the margins x max(1, closure / (jac_max x eps)), eps = 2^-52 at rung 0 and 2^-(bits of the lower rung) above | closure calibration: covers the true shift within a factor 10 in 99.7 % of 720 truncated states (all with 8 or more digits); the unscaled difference is too small by 1e2 to 1e11 |
| Decide factor | 10 | rung 0: 0 wrong among 1,697 decided at factor 10; still 0 wrong at factor 3 (1,725 decided); factor 30 or 100 would undecide 27 or 48 more records. Multiprecision pairs: 0 wrong among 473 deciding pairs of records with published values (factor 10; 487 at factor 3, 452 at 100). Largest observed ratio of true error to estimate at closure below 1e-3: 6.9 |
| Closure bound | 1e-6 absolute (largest absolute difference of the 6 x dim state components after one period, catalogue units with orbit size of order 1): the value the audit ran with. It may be relaxed to 1e-4 for catalogues whose states are not converged, which would otherwise stay undecided at every precision. 1e-9 for the strong-instability shortcut | no wrong decision at any bound: rung 0 decides 1,697 records at 1e-6, 1,859 at 1e-4, 1,879 at 1e-3 and 1,892 with no bound; truncated states 290, 414, 449 and 459 of 720. The estimate itself stays within a factor 8 of the true error up to a closure of 1e-3 on catalogue states and 0.1 on truncated states, and fails beyond; 1e-4 is one decade inside the former limit |
| Strong-instability shortcut | all runs: largest multiplier above 100, values within a factor 2 after the same scaling, closure below 1e-9 | without a closure condition two same-state runs call 41 of the 971 published linearly stable orbits unstable; the original version's "spectral radius above 10" calls 270 unstable. With the conditions: 0 decisions at rung 0 and 14 above came from the shortcut, none against the reference |
| Ladder | 0 (double), 80, 113, 160, 224 bits; tolerance 2^-bits; next rung only if undecided | cost per step grows as bits^2.5; a decision needs the rung below to be accurate already, so close spacing is cheaper than 113 / 200 / 400 (measured costs in section 5) |
| Precision cap | 224 bits (rung 4). Records undecided at the cap are reported as undecided | `stab971` model: a 160-bit cap decides 748 of 971, 224 bits 892, 320 bits 949, at 60.5, 109.1 and 159.6 CPU hours; the last step buys 57 orbits for 50.5 CPU hours |
| "Marginal" for stratified reporting | \|margin\| < 1e-6 (for a pair near +1 or -1: stability angle within 1.6e-4 turns of 0 or 1/2). Suggested strata: \|margin\| >= 1e-3; 1e-6 to 1e-3; below 1e-6 (marginal); undecided | no record with a published margin below 1e-6 was decided in double precision (0 of 530); 122 of 294 between 1e-6 and 1e-3; 615 of 1438 above 1e-3. 441 of 971 published linearly stable orbits of that database are marginal in this sense. In the published "special pairs" the two twins have margins of opposite sign and, in all but the figure-eight's own pair, nearly equal size (section 4) |
| Cost model | CPU seconds per orbit = steps x c(bits). steps = s x T*, with s = 10 to 12 (figure-eight satellites and choreographies) and 21 to 37 (other families), median, tolerance 1e-18; multiprecision runs take 0.93 to 0.99 of the double-precision steps. c: double 57 microseconds per step per run (three runs at rung 0); 80 bits 3.5 ms; 113 bits 6.9 ms; 160 bits 16.0 ms; 224 bits 40.8 ms; 320 bits 108.1 ms; fit 7.4 ms x (bits / 113)^2.51. A record that needs n bits costs every rung up to the lowest one >= n plus the next | section 5 |
| Needed precision | n = 52 + log2(10 x double-precision error of the margin / \|margin\|) bits; a strongly unstable orbit must also be followed at all: decided in double up to a largest multiplier of about 1e6 to 1e8, at 80 / 113 bits up to about 1e12, at 113 / 160 bits up to about 1e24 | model check: the predicted rung is the actual one for 445 of 471 records decided on the ladder; table by largest multiplier |

Proposed wording for `PROTOCOL.md` section 2, in place of the two bullets "Linear stability
margin" and "Verdict":

> - **Linear stability margin.** Two pairs with indices rho_1, rho_2, the roots of
>   rho^2 - a rho + (b - 2), disc = a^2 - 4 (b - 2). If disc >= 0: the smallest of 2 - |rho_1|,
>   2 - |rho_2| and sqrt(disc). If disc < 0 (complex quadruplet): the smaller of 2 - |rho|
>   (|rho| = sqrt(b - 2)) and -sqrt(-disc). Three pairs: the same with the three indices and the
>   discriminant of their cubic. Positive exactly when every pair is on the unit circle and no
>   two pairs coincide. Stored as a signed number with an error estimate.
> - **Verdict (outcome O1, primary).** Precision ladder: three double-precision runs (two from
>   the state moved by one unit in the last place), then 80, 113, 160 and 224 bits from the
>   catalogue's full-precision strings. Error estimate of two successive rungs: the difference
>   of their margins times max(1, closure / (jac_max x eps)). "Linearly stable" or "linearly
>   unstable" when the margins agree in sign, |margin| exceeds 10 times the error estimate and
>   the closure error is at most 1e-6; "linearly unstable" also when every run shows a largest
>   multiplier above 100, consistent within a factor 2, with closure at most 1e-9; "undecided"
>   otherwise, at 224 bits at the latest. An orbit with |margin| < 1e-6 is called marginal.
>   Definitions in full: docstring of `src/rfi/labels.py`.

## Limits and things not verified

- **The multiprecision ladder was run on a sample, not on every record.** Records left
  "undecided" in the tables were not attempted above the rung shown; they are not failures of
  the method. Except for `fig8sat821` the sample excludes orbits with more integration steps
  than the cap in `s01a_select.py` (4,000 for `euler12431`, 6,000 to 9,000 for the others): of
  the 761 `stab971` records undecided at rung 0 only 249 pass the cap and 80 were taken, so
  the orbits with the most steps were checked only in double precision. The counts of orbits
  that need more than 113 bits come from the precision model, which was checked on the sample
  (table "Check of the precision model").
- **The published values are a reference, not a proof.** Agreement means two computations with
  different codes agree. For records with only a source flag the comparison is with the flag.
- **Nothing here is rigorous.** No interval arithmetic; a decided verdict rests on the agreement
  of two precisions and the closure error. An orbit sitting exactly at a multiplier collision
  can never be decided this way.
- **The margin goes to zero at every collision of two pairs on the unit circle**, including
  collisions of pairs with the same Krein signature, which cannot destabilise. The Krein
  signature is not computed. Such orbits would be reported as marginal or undecided.
- **Scope of the audit.** Equal masses, planar, zero angular momentum, inertially periodic
  (the Sofia databases). Unequal masses and orbits periodic up to a rotation are covered only by
  the 21 benchmarks and the unit tests; three-dimensional bookkeeping (12 or 14 symmetry-forced
  multipliers, three pairs) is tested only on planar orbits embedded in space, because the
  spatial catalogue is lock-box. `zero_L` (which decides between 12 and 14) is taken from
  |L| < 1e-9 x scale in double precision.
- **Starting states that are not converged** (Li-Liao planar: about 1e-8) are not refined here.
  The rule scales the error estimate with the closure error and will leave small margins of such
  orbits undecided; refining them (Newton on the return map) is a separate tool.
- **`highprec_inputs`** was checked against the record's floats for three records (start, middle,
  end) of five subsets (tests) and for every record taken above rung 0 (the check runs inside
  `label_record`; a mismatch would show as `ic_origin` starting with "floats(").
- **CPU times** were measured while other jobs loaded the machine (load average between 8 and
  125 on 14 cores); efficiency cores and contention inflate them. Wall times in the stage files
  are not usable for a cost model; for CPU time per step the 10 % and 90 % quantiles lie within
  20 % of the median at every precision.
- **The rung-0 error estimate fails when the double-precision trajectory leaves the orbit**
  (closure error above about 1e-3); the absolute closure bound 1e-6 keeps such runs from
  deciding. The bound is absolute and assumes catalogue units with orbit sizes of order 1.
- The development labels in `results/labels_rung0/` were made with the original version of
  this module; they were not regenerated here (not in the scope of this task).
