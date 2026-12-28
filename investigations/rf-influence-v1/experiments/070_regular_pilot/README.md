# Experiment 070: pilot of the main test (H-regular, H-graded) on two development families

Written 24 December 2026. Units: G = 1. Data tier: **development only**
(`liliao_large/roadmap_case2`, 35,895 orbits; `liliao_large/roadmap_case1`, 29,150 orbits), loaded
only through `rfi.catalog.load`. No lock-box or validation subset was loaded;
`RFI_UNSEAL_LOCKBOX` was never set. The script was started once on a lock-box subset name to
confirm that it refuses before loading anything (it does; nothing was written).

Every number below is **computed here** by the scripts of this folder; the output file is named
with each table. Numbers tagged [read] are quoted from another file of the campaign. Nothing is
rigorous: double precision, finite time, finite samples. "Regular" always means "regular for N
periods at distance rho by the indicators of `rfi.neighbourhood`". No novelty claim is made.

## 1. Purpose

A pipeline that runs the campaign's main test on one family of orbits, unchanged from family to
family, and a pilot of it on the two development families. The two hypotheses piloted:

- **H-regular.** S_bin = [linear-stability margin > 0], computed from the orbit alone, predicts
  Y = [share of neighbours that are regular and have not departed from the orbit, for N periods
  at the smallest rho of the ladder, is at least 0.9].
- **H-graded.** Among linearly stable orbits, the graded scores S2 ("twist reach"), S3
  ("normal-form radius") and S4 = min(S2, S3) rank and calibrate the measured size of the regular
  region (rho_50 and its action form A_50) better than the baselines S0 (linear margin) and S1
  (order-weighted resonance distance without strength).

## 2. Result in brief

1. **The pipeline runs end to end on both families** (104 orbits, 16,640 neighbour runs of 2,000
   periods, 5,760 mode-wise runs) in 73 minutes of wall time on 9 workers. Resuming was checked
   on a small test folder (9 orbits, N = 200): a second start skipped every job and reproduced
   `orbits.jsonl`.
2. **H-regular, family with both verdicts (`roadmap_case2`, 72 orbits).** S_bin is one-sided.
   No linearly unstable orbit has Y = 1 (0 of 40). Of the 32 linearly stable orbits 19 have
   Y = 1: 8 of 8 with margin above 1e-2, 7 of 8 in (1e-3, 1e-2], 4 of 8 in (1e-4, 1e-3], 0 of 8
   in (0, 1e-4]. Balanced accuracy 0.877 [0.86, 0.90] on the equal-strata sample, 0.966
   [0.93, 0.99] weighted to the family. On the equal-strata sample a logistic regression on
   masses, scale-free period and closest-approach ratio reaches 0.864: S_bin is **not** separated
   from it at this size (difference 0.013 [-0.06, 0.09]); weighted to the family the difference is
   0.094 [0.02, 0.17].
3. **The 13 linearly stable orbits with Y = 0 are of two kinds.** For 3 the neighbours escape or
   have close approaches at rho = 1e-4; the graded scores put the regular radius of exactly these
   orbits far below the ladder. For 8 the neighbours are flagged by the drift indicator while the
   run holds fewer than 4 periods of the orbit's slow stability angle, a case experiment 050 showed
   the indicator cannot resolve; 5 of the 8 reach the level when the drift test is switched off.
   The remaining 2 are flagged although the slow angle is resolved. So Y at N = 2000 is not
   converged for margins below about 1e-3: 22 % of the neighbour labels in (1e-4, 1e-3] change
   between N = 1000 and 2000, 4 orbits change Y, all from 0 to 1.
4. **H-regular, `roadmap_case1`** (all 29,150 orbits have a positive margin; 15 are undecided in
   double precision): 32 of 32 sampled orbits have Y = 1, down to margins of 1e-6 and one of
   1e-10. One outcome class only, so no balanced accuracy.
5. **H-graded, `roadmap_case2`** (32 orbits, all with a computable twist): Spearman correlation
   with rho_50 is 0.83 (S0), 0.83 (S1), 0.76 (S2), 0.92 (S3), 0.93 (S4). Differences: S4 - S0
   = +0.10 [0.00, 0.23], S3 - S0 = +0.09 [0.00, 0.21], S2 - S0 = -0.07 [-0.30, 0.12],
   S2 - S1 = -0.07 [-0.28, 0.13]. These depend on the drift threshold: with the drift test off
   S0 falls to 0.56 and S2 rises to 0.91 (S2 - S0 = +0.35 [0.05, 0.67]); at N = 1000 no graded
   score beats S0. The reason is in point 3: S0 and S1 are functions of the slow angle, and the
   drift indicator fails on slow angles.
6. **H-graded, `roadmap_case1`: uninformative.** The share never falls to 1/2 on the ladder for
   28 of 31 orbits. The rho ladder is too short at the top for this family and too short at
   the bottom for `roadmap_case2` (13 of 32 below it).
7. **Calibration.** The isotropic O3 draw does not convert cleanly into normal-form actions: at a
   fixed rho the action of a neighbour varies by a factor 26 (median over `roadmap_case2` orbits,
   95th over 5th percentile) with its direction and phase. Three estimates of A_50 were made
   (section 6.4); they disagree. For S4 in `roadmap_case2` the slope of log A_50 on log S4 is
   0.92 [0.54, 1.30] with the mean conversion (19 orbits), 0.42 [0.31, 0.83] with per-neighbour
   actions (27), 1.69 [0.60, 2.33] with the mode-wise draw (8). For S2 the slope is 0.2 to 0.6
   with every estimate. The measured A_50 is below the score in every variant (median factor
   0.05 to 0.5).
8. **Checks.** 2,080 neighbours re-run at tolerance 1e-15: no change between regular and not
   regular. 24 neighbours re-run in 113-bit arithmetic at N = 500: none. Labels of all 104
   sampled orbits recomputed with the version of `rfi/labels.py` that replaced the one used
   here during the run: identical.

## 3. How to run

From the investigation root. Workers: 9 for neighbour integrations, 4 for everything else (config
`workers`). Seeds are fixed in the config; every result is a function of (config, catalogue).

| Step | Command | Wall time measured here | Output |
|---|---|---|---|
| all | `sh experiments/070_regular_pilot/run_pilot.sh` | 73 min + 2 min | everything below |
| one family | `.env/bin/python experiments/070_regular_pilot/run_regular_test.py --source liliao_large --subset roadmap_case2 --sample-rule stratified_margin --config experiments/070_regular_pilot/config_pilot.json --out results/070_regular_pilot/liliao_large__roadmap_case2` | case2: 41 min; case1: 31 min | the run folder (section 5) |
| analysis | `.env/bin/python experiments/070_regular_pilot/analyse_regular_test.py --config experiments/070_regular_pilot/config_pilot.json --out results/070_regular_pilot/analysis results/070_regular_pilot/liliao_large__roadmap_case2 results/070_regular_pilot/liliao_large__roadmap_case1` | 97 s, one process | `analysis/summary.json`, `tables.md`, `orbit_table.csv`, `fig_*.png` |
| check 1 | `.env/bin/python experiments/070_regular_pilot/check_conversion.py <run folders>` | 5 s | `conversion_check.json` |
| check 2 | `.env/bin/python experiments/070_regular_pilot/check_labels_version.py <run folders>` | 5 s | `labels_version_check.json` |

Stage wall times (s), from `stages.jsonl` of each run folder (load average of the shared machine
10 to 40 during the runs):

| family | labels (whole family) | sample | prep | neighbours | recheck | conversion | mode-wise | assemble |
|---|---|---|---|---|---|---|---|---|
| roadmap_case2 | 240 | 0 | 11 | 1,368 | 297 | 7 | 546 | 0 |
| roadmap_case1 | 149 | 0 | 6 | 1,012 | 189 | 5 | 520 | 0 |

Every stage is resumable: finished orbits and finished neighbours are skipped; neighbour runs that
ended in a Python error are retried. `--stages a,b` runs a subset. A run folder refuses a config
whose SHA-256 differs from the one it was started with. `--sample-rule ids:<file>` runs a given
list of orbit ids (used for the smoke test only).

The script refuses, before loading, any subset whose tier is not "dev" unless
`RFI_UNSEAL_LOCKBOX` is set by an authorised opening; it never sets it. `rfi.labels` refuses
lock-box records independently.

## 4. What the pipeline does (all numbers are in `config_pilot.json`)

**Stage `labels`.** `rfi.labels.label_record(rec, max_rung = 0, tol_pair = (1e-15, 1e-18))` for
every orbit of the family: double precision, two integrator tolerances, three runs (labeller A,
rung 0). Stored: verdict, signed margin, its error estimate, indices, largest multiplier.
For `roadmap_case2` the existing file `results/labels_rung0/liliao_large__roadmap_case2.jsonl`
was **not** reused; all 35,895 orbits were labelled again (893 CPU seconds) and compared with it:
no verdict differs, no sign differs, largest margin difference 2.0e-11, no orbit changes stratum
(`labels_summary.json`, key `compare`).

**Stage `sample`.** Fixed strata of the signed margin, up to `n_per_stratum` = 8 orbits each,
drawn without replacement from the sorted ids with a generator seeded by (seed 20261224, family
name, stratum index):

| name | stratum |
|---|---|
| st1, st2, st3, st4 | linearly stable: (0, 1e-4], (1e-4, 1e-3], (1e-3, 1e-2], above 1e-2 |
| un1 ... un5 | linearly unstable: [-1e-4, 0), [-1e-3, -1e-4), [-1e-2, -1e-3), [-1e-1, -1e-2), below -1e-1 |

The same stage fixes the blocks of the mass plane for the baselines: a 3 x 2 grid at the
terciles of m1/m3 and the median of m2/m3 **over the whole family** (masses only; rule
`family_quantile_grid`; rule `explicit` takes edges from the config).

**Stage `prep`, per sampled orbit.**
1. Closure error of the catalogue state (`rfi.dynamics.closure_error`). If it exceeds
   `closure_bound` = 1e-12: Newton refinement with `rfi.continuation` at fixed masses (collinear
   parametrisation, half-period equations, when the record is in that convention; otherwise the
   full-state problem with period and rotation angle held). The refined state is accepted only
   if Newton converged, the closure error fell and no state component moved by more than
   `max_state_shift` = 1e-6 (identity check). Otherwise the catalogue state is used and the orbit
   is flagged.
2. Margin of the state in use, again with `rfi.labels.label_record` (rung 0).
   **S_bin = [margin > 0]**; the verdict (which may be "undecided") is stored beside it.
3. If S_bin = 1 or the verdict is undecided: `rfi.normal_form.analyse` (res_tol 1e-4, err_tol
   1e-3, tolerances 1e-15 and 1e-18); on status `ill_conditioned`, `analyse_multi` from four
   starting points. Scores from `rfi.normal_form.scores(q = 8, nu = 2, q_twist = 4)`; S0 is the
   labeller's margin. The status is recorded when the twist is not computable (scores S2 to S5
   are then missing). The resonance and mode that give S2 are recorded.
4. `rfi.neighbourhood.prepare_orbit` (scales ell, u, d_min, r_max, samples per period) and the
   features of the baselines: scale-free period T*, d_min / r_max, m1/m3, m2/m3.

**Stage `neighbours` (outcome O3).** The parameter set of experiment 050, section 11: rho ladder
1e-4, 3e-4, 1e-3, 3e-3, 1e-2; 32 neighbours per rho; uniform phase, uniform direction in the
reduced normal space, on the orbit's energy and angular-momentum level; N = 2000 periods,
horizons 1000 and 2000; heyoka, double precision, tolerance 1e-18; thresholds drift 1e-7, MEGNO
3.0, energy 1e-9. Every key of `rfi.neighbourhood.DEFAULT_CONFIG` is set in the config and the
script stops if one is missing. One JSON line per neighbour; the tables of spectral lines are
dropped, the leading line of each signal is kept.

- **Primary outcome:** label `departed` switched on with amplification 10 (a neighbour that
  passes both indicators but whose shape excursion exceeds 10 times that of its first period is
  not counted regular). Share = regular / 32. **Y = [share at rho = 1e-4 >= 0.9]** at N = 2000.
- **Plain** share: the same without `departed`. Both are stored at both horizons.
- Summaries per orbit: share per rho with Wilson interval, regular radius at level 0.9, rho_50,
  mean share over the ladder. rho_50 is *censored* when the share is already below 1/2 at
  rho = 1e-4 (code -1) or never falls to 1/2 on the ladder (code +1).

**Stage `recheck`.** The neighbours with k < 4 of every orbit and rho again at tolerance 1e-15;
4 neighbours at rho = 1e-4 and 1e-3 of 2 % of the orbits (seeded draw among the linearly stable
ones) in 113-bit arithmetic at N = 500, with a double-precision run of the same length to
compare with.

**Stage `conversion`** and **stage `modewise`**: section 6.4.

**Stage `assemble`.** `orbits.jsonl`, one line per sampled orbit with everything above.

## 5. Files

Scripts (`experiments/070_regular_pilot/`):

| File | Content |
|---|---|
| `config_pilot.json` | every numeric choice of both scripts (SHA-256 `99f03f09ba3d95d1...`) |
| `run_regular_test.py` | the pipeline; arguments source, subset, sample rule, config, output folder |
| `analyse_regular_test.py` | reads only the run folders; tables, figures |
| `pilot_lib.py` | shared helpers: strata, O3 summaries, symplectic projection |
| `run_pilot.sh` | the whole pilot |
| `check_conversion.py`, `check_labels_version.py` | the two checks of section 3 |
| `figures/` | copies of the PNG figures |

Run folder `results/070_regular_pilot/<source>__<subset>/`:

| File | Content |
|---|---|
| `config_used.json` | config, its SHA-256, SHA-256 of the two scripts and of the eight `rfi` modules used |
| `labels.jsonl`, `labels_summary.json` | margin and verdict of every orbit of the family; counts; comparison with the earlier file |
| `sample.json` | strata populations, the sample, block edges and block of each orbit |
| `prep.jsonl` | per sampled orbit: refinement, label, full twist result, scores, orbit scales, features |
| `neighbours.jsonl` | one line per neighbour (rho index, number, status, stop time, energy error, per-horizon drift, MEGNO, excursion, CPU) |
| `recheck_tol.jsonl`, `recheck_mp.jsonl` | the re-runs |
| `conversion.jsonl` | per orbit with a twist: \|z_1\|^2, \|z_2\|^2 of every isotropic neighbour, conversion factors, residuals |
| `modewise.jsonl` | one line per mode-wise neighbour |
| `orbits.jsonl` | **one line per orbit with everything** (strata, labels, scores, twist summary, O3 tables for primary and plain at both horizons, flips, conversion factors, cost) |
| `stages.jsonl` | wall time and load average per stage |

Figures (written to `results/070_regular_pilot/analysis/`, copied to `figures/`):

- ![regular share against rho, roadmap_case2](figures/fig_share_roadmap_case2.png)
  `fig_share_roadmap_case2.png`, `fig_share_roadmap_case1.png`: regular share against rho for the
  four orbits drawn earliest in each margin stratum, primary (solid, Wilson 95 % bars) and plain
  (dashed) outcome.
- ![scores against rho_50, roadmap_case2](figures/fig_scores_rho50_roadmap_case2.png)
  `fig_scores_rho50_roadmap_case2.png`, `fig_scores_rho50_roadmap_case1.png`: each score S0 to S5
  against rho_50; censored values drawn outside the ladder.
- ![calibration](figures/fig_calibration.png)
  `fig_calibration.png`: measured A_50 (estimates I1, I2, M of section 6.4) against S2, S3, S4.
- ![share at the smallest rho against the margin](figures/fig_o1_o3.png)
  `fig_o1_o3.png`: share at rho = 1e-4 against the signed margin, both families.

`results/070_regular_pilot/analysis/`: `summary.json` (every number of this README),
`tables.md` (every table, including those not pasted here), `orbit_table.csv`,
`fig_share_<family>.png`, `fig_scores_rho50_<family>.png`, `fig_calibration.png`,
`fig_o1_o3.png`. Also `conversion_check.json`, `labels_version_check.json`, `logs/`.

## 6. Results

### 6.1 Labels, sample, refinement (`sample.json`, `summary.json`)

| | roadmap_case2 | roadmap_case1 |
|---|---|---|
| orbits | 35,895 | 29,150 |
| verdicts (rung 0) | 16,739 linearly stable, 19,156 linearly unstable, 0 undecided | 29,135 linearly stable, 15 undecided (all with margin in (0, 1e-4]), 0 linearly unstable |
| strata st1 / st2 / st3 / st4 | 106 / 821 / 7,136 / 8,676 | 2,780 / 6,039 / 14,119 / 6,212 |
| strata un1 / un2 / un3 / un4 / un5 | 59 / 329 / 1,637 / 1,533 / 15,598 | all empty |
| sampled | 72 | 32 |
| closure error, catalogue state: median, max | 6.9e-11, 8.1e-11 | 5.9e-11, 8.2e-11 |
| refined and accepted | 72 of 72 | 31 of 32 |
| closure error, state used: median, max | 4.8e-14, 2.0e-13 | 1.6e-14, 4.1e-11 |
| largest change of margin by refinement | 6.9e-8 | 3.4e-9 |
| sign or stratum changed by refinement | 0 | 0 |
| twist status of the orbits with S_bin = 1 | ok 32 | ok 31, not_elliptic 1 |

The one orbit not refined is `roadmap_case1` (0.53, 0.47): Newton converges, but to a state
4.0e-5 away, which the identity check rejects. Its margin is 1.1e-10 with error estimate 3.9e-9
(verdict undecided; larger index 1.9999999999), and the reduced map of `rfi.normal_form` returns
the index 2.0000000000325 (not elliptic). It is kept with the catalogue state, counted with
S_bin = 1 as the definition says, and has no S1 to S5.

### 6.2 (c) O1 x O3 by margin stratum (`tables.md`; figure `figures/fig_o1_o3.png`)

`roadmap_case2`, primary outcome (regular and not departed, rho = 1e-4, N = 2000):

| stratum | orbits in family | sampled | S_bin = 1 | Y = 1 | Y = 1, plain share | Y = 1 at rho = 3e-4 | share at 1e-4: median [min, max] | mean share over ladder (median) | S_bin != Y |
|---|---|---|---|---|---|---|---|---|---|
| linearly stable, (0, 1e-4] | 106 | 8 | 8 | 0 | 0 | 0 | 0.05 [0.00, 0.38] | 0.01 | 8 |
| linearly stable, (1e-4, 1e-3] | 821 | 8 | 8 | 4 | 4 | 2 | 0.72 [0.22, 1.00] | 0.33 | 4 |
| linearly stable, (1e-3, 1e-2] | 7,136 | 8 | 8 | 7 | 7 | 3 | 0.97 [0.44, 1.00] | 0.45 | 1 |
| linearly stable, above 1e-2 | 8,676 | 8 | 8 | 8 | 8 | 5 | 1.00 [0.97, 1.00] | 0.53 | 0 |
| linearly unstable, [-1e-4, 0) | 59 | 8 | 0 | 0 | 0 | 0 | 0.00 [0.00, 0.00] | 0.00 | 0 |
| linearly unstable, [-1e-3, -1e-4) | 329 | 8 | 0 | 0 | 0 | 0 | 0.00 [0.00, 0.31] | 0.00 | 0 |
| linearly unstable, [-1e-2, -1e-3) | 1,637 | 8 | 0 | 0 | 0 | 0 | 0.00 [0.00, 0.00] | 0.00 | 0 |
| linearly unstable, [-1e-1, -1e-2) | 1,533 | 8 | 0 | 0 | 0 | 0 | 0.00 [0.00, 0.00] | 0.00 | 0 |
| linearly unstable, below -1e-1 | 15,598 | 8 | 0 | 0 | 0 | 0 | 0.00 [0.00, 0.00] | 0.00 | 0 |

`roadmap_case1`: st1, st2, st3, st4 each 8 sampled, 8 with S_bin = 1, 8 with Y = 1 (primary,
plain and at rho = 3e-4); share at 1e-4 equal to 1.00 for all 32; no disagreement. No neighbour
of this family escaped or had a close approach, at any rho (5,120 runs: 4,944 regular, 176
flagged).

Outcome counts over all isotropic neighbours at N = 2000, primary thresholds:
`roadmap_case2` 11,520 = 1,851 regular + 26 departed + 2,846 flagged by an indicator + 3,720
escape + 3,071 close approach + 6 unreliable (energy error above 1e-9; the worst is 1.2e-7).

**Orbits where S_bin and Y disagree: 13, all in `roadmap_case2`, all S_bin = 1 and Y = 0.**
Counts are regular / departed / flagged / escape / close approach of the 32 neighbours at
rho = 1e-4. "Slow periods" is N/2 times the slow stability angle: the number of periods of the
slowest linear mode in the half window of the drift indicator (experiment 050, section 8, found
false flags below 4). "S4 as rho" is sqrt(S4 U / (2 pi kappa_tot)), section 6.4. The reading in
the last column is produced by fixed rules from these numbers (`diagnose` in the analysis
script); it is a reading, not a finding.

| orbit (m1, m2) | stratum | margin | share at N = 1000 -> 2000 | counts | share, drift x10 / drift test off | slow periods | S4 as rho | reading |
|---|---|---|---|---|---|---|---|---|
| 7.6, 10.4 | st1 | 5.3e-5 | 0.00 -> 0.38 | 12/1/10/6/3 | 0.66 / 0.66 | 1.2 | 2.7e-6 | flagged by drift alone, slow angle not resolved; still below the level with the drift test off (9 neighbours leave) |
| 9.4, 0.4 | st1 | 6.4e-5 | 0.00 -> 0.06 | 2/0/30/0/0 | 0.16 / 1.00 | 1.3 | 3.5e-4 | flagged by drift alone, slow angle not resolved; passes with the drift test off |
| 9.6, 0.4 | st1 | 7.0e-5 | 0.03 -> 0.03 | 1/0/31/0/0 | 0.12 / 1.00 | 1.3 | 4.1e-4 | same |
| 18.2, 0.8 | st1 | 8.4e-6 | 0.00 -> 0.00 | 0/0/32/0/0 | 0.12 / 0.41 | 0.5 | 4.1e-4 | flagged by drift alone, slow angle not resolved; below the level with the drift test off |
| 7.9, 9.7 | st1 | 6.4e-5 | 0.03 -> 0.28 | 9/0/9/9/5 | 0.50 / 0.50 | 1.3 | 4.3e-6 | neighbours leave: the regular region, if any, is smaller than 1e-4 |
| 10.1, 0.9 | st1 | 6.2e-5 | 0.00 -> 0.00 | 0/0/32/0/0 | 0.03 / 0.81 | 1.3 | 1.3e-4 | flagged, 6 of 32 by MEGNO as well; slow angle not resolved |
| 9.6, 0.5 | st1 | 8.4e-5 | 0.00 -> 0.00 | 0/0/32/0/0 | 0.22 / 0.97 | 1.5 | 3.3e-4 | flagged by drift alone, slow angle not resolved; passes with the drift test off |
| 8.3, 8.7 | st1 | 9.0e-6 | 0.06 -> 0.28 | 9/0/6/6/11 | 0.47 / 0.47 | 0.5 | 3.0e-7 | neighbours leave |
| 10.3, 0.7 | st2 | 2.0e-4 | 0.00 -> 0.22 | 7/0/25/0/0 | 1.00 / 1.00 | 2.3 | 5.2e-4 | flagged by drift alone, slow angle not resolved; passes at drift x10 |
| 7.7, 10.3 | st2 | 4.8e-4 | 0.06 -> 0.41 | 13/1/7/3/8 | 0.62 / 0.62 | 3.5 | 3.7e-5 | neighbours leave |
| 7.3, 11.3 | st2 | 7.6e-4 | 0.25 -> 0.41 | 13/2/14/1/2 | 0.78 / 0.78 | 4.4 | 2.7e-5 | flagged although the slow angle is resolved |
| 10.4, 0.6 | st2 | 2.1e-4 | 0.00 -> 0.44 | 14/0/18/0/0 | 1.00 / 1.00 | 2.3 | 6.3e-4 | flagged by drift alone, slow angle not resolved; passes at drift x10 |
| 10.2, 7.0 | st3 | 6.8e-3 | 0.34 -> 0.44 | 14/0/10/4/4 | 0.62 / 0.62 | 13.2 | 1.1e-4 | flagged although the slow angle is resolved; 8 neighbours leave |

What the list shows:

- Six of the 13 orbits (m2 between 7.0 and 11.3) lose neighbours to escape or close approach at
  rho = 1e-4. For five of them S4 converted to this norm is 3e-7 to 4e-5, below the ladder; for
  (10.2, 7.0) it is 1.1e-4, at its lower end. Their S2 is set by the resonance k = (1, 0) or
  (0, 3) reached at a small action. These orbits are linearly stable with a regular region that
  the measurement at rho = 1e-4 does not see.
- Seven orbits (m2 at most 0.9) lose no neighbour: all 32 complete the run and 18 to 32 are
  flagged, almost all by the drift indicator alone, with 0.5 to 2.3 slow periods in the half
  window. Five of the seven reach a share of 0.97 to 1.00 with the drift test off. Whether these
  neighbours are regular with a modulation slower than the run, or weakly chaotic, is not
  decided at N = 2000.
- In `roadmap_case1` the orbits of the same margins (slow periods 0.2 to 1.3 in the half window)
  have share 1.00 at rho = 1e-4. So a slow angle alone does not trigger the drift flag; the
  amplitude of the slow modulation at the given rho matters (for those orbits S4 as rho is
  between 1.0e-2 and 2.5e-2, a hundred times the smallest rho).
- One linearly unstable orbit, (7.4, 10.6) with margin -8.2e-4, has plain share 0.62 at
  rho = 1e-4 and 0.31 with `departed` on (10 of 32 neighbours pass both indicators and move
  away by more than the bound). It is the only orbit where the `departed` label changes a share
  by more than 0.06. Y = 0 either way.

### 6.3 (a) H-regular (`tables.md`, `summary.json` key `h_regular`)

`roadmap_case2`, 72 orbits, S_bin against Y:

| outcome Y | S=1, Y=1 | S=1, Y=0 | S=0, Y=1 | S=0, Y=0 | balanced accuracy | 95 % interval | weighted to the family | 95 % interval |
|---|---|---|---|---|---|---|---|---|
| regular and not departed, rho = 1e-4, N = 2000 (**primary**) | 19 | 13 | 0 | 40 | 0.877 | [0.86, 0.90] | 0.966 | [0.93, 0.99] |
| plain regular share, rho = 1e-4 | 19 | 13 | 0 | 40 | 0.877 | [0.86, 0.90] | 0.966 | [0.93, 0.99] |
| regular and not departed, rho = 3e-4 | 10 | 22 | 0 | 40 | 0.823 | [0.80, 0.85] | 0.847 | [0.80, 0.90] |
| plain regular share, rho = 3e-4 | 10 | 22 | 0 | 40 | 0.823 | [0.80, 0.85] | 0.847 | [0.81, 0.91] |
| regular and not departed, rho = 1e-4, N = 1000 | 15 | 17 | 0 | 40 | 0.851 | [0.83, 0.87] | 0.940 | [0.90, 0.98] |

- Balanced accuracy = mean of the two recalls of Y. "Weighted to the family": each orbit weighs
  (orbits of its stratum in the family) / (orbits of its stratum in the sample).
- Intervals: percentile bootstrap, 2,000 replicates, orbits resampled inside each stratum. They
  are **not** the protocol's resampling of whole families (one run is one family), and they
  cannot widen a cell that is empty: the 0 of 40 in "S=0, Y=1" has, by itself, a one-sided 95 %
  upper bound of 7.2 % (1 - 0.05^(1/40)).
- Undecided orbits: none in this sample, so the three ways of counting them give the same number.
- The plain share gives the same table because `departed` changes no Y.

Per stratum the predictor is constant, so balanced accuracy is not defined there; the share of
orbits with Y = S_bin is: st1 0 of 8 [0.00, 0.32], st2 4 of 8 [0.22, 0.78], st3 7 of 8
[0.53, 0.98], st4 8 of 8 [0.68, 1.00], un1 to un5 8 of 8 each [0.68, 1.00] (Wilson 95 %).
By size of the margin, linearly stable and unstable strata of the same size together:

| \|margin\| | n | S=1,Y=1 | S=1,Y=0 | S=0,Y=1 | S=0,Y=0 | balanced accuracy | 95 % interval |
|---|---|---|---|---|---|---|---|
| at most 1e-4 | 16 | 0 | 8 | 0 | 8 | not defined (no Y = 1) | - |
| 1e-4 to 1e-3 | 16 | 4 | 4 | 0 | 8 | 0.833 | [0.77, 0.94] |
| 1e-3 to 1e-2 | 16 | 7 | 1 | 0 | 8 | 0.944 | [0.86, 1.00] |
| above 1e-2 | 24 | 8 | 0 | 0 | 16 | 1.000 | [1.00, 1.00] |

Baselines for Y that use no linearised equation, each scored by leaving out one of the six
mass-plane blocks in turn (edges m1/m3 = 4.0, 9.3; m2/m3 = 8.4; features standardised on the
training folds; training on the unweighted sample):

| predictor | balanced accuracy | 95 % interval | accuracy | S_bin minus it | 95 % interval | weighted to the family | S_bin minus it (weighted) | 95 % interval |
|---|---|---|---|---|---|---|---|---|
| S_bin (sign of the margin) | 0.877 | [0.86, 0.90] | 0.819 | - | - | 0.966 | - | - |
| majority class (Y = 0) | 0.500 | - | 0.736 | 0.377 | - | 0.500 | 0.466 | - |
| logistic regression on (log T*, d_min / r_max, log m1/m3, log m2/m3), C = 1, balanced class weights | 0.864 | [0.79, 0.94] | 0.875 | 0.013 | [-0.06, 0.09] | 0.872 | 0.094 | [0.02, 0.17] |
| 3 nearest neighbours in (log m1/m3, log m2/m3) | 0.735 | [0.65, 0.83] | 0.833 | 0.143 | [0.04, 0.24] | 0.761 | 0.205 | [0.08, 0.35] |

Confusion tables (predicted 1 and Y = 1, predicted 1 and Y = 0, predicted 0 and Y = 1,
predicted 0 and Y = 0): logistic 16 / 6 / 3 / 47; nearest neighbours 10 / 3 / 9 / 50. Sampled
orbits per block (of which Y = 1): b00 2 (0), b01 5 (3), b10 17 (0), b11 19 (4), b20 27 (10),
b21 2 (2): the stratified sample sits near the stability boundary, so two blocks hold two
orbits each.

On the equal-strata sample the logistic baseline has a higher accuracy than S_bin (0.875 against
0.819) and a balanced accuracy that is not separated from it. S_bin makes 13 errors, all of one
kind; the baseline makes 9, of both kinds.

Sensitivity of the primary table to the drift threshold (reported, not used: the frozen value is
x 1):

| drift threshold | S=1,Y=1 | S=1,Y=0 | S=0,Y=1 | S=0,Y=0 | balanced accuracy | Y = 1 in st1 / st2 / st3 / st4 |
|---|---|---|---|---|---|---|
| x 1 (frozen) | 19 | 13 | 0 | 40 | 0.877 | 0 / 4 / 7 / 8 |
| x 0.1 | 11 | 21 | 0 | 40 | 0.828 | 0 / 0 / 3 / 8 |
| x 10 | 21 | 11 | 0 | 40 | 0.892 | 0 / 6 / 7 / 8 |
| off (MEGNO only) | 24 | 8 | 0 | 40 | 0.917 | 3 / 6 / 7 / 8 |

No linearly unstable orbit has Y = 1 under any of the four.

*Exploratory, not one of the two hypotheses.* A yes/no rule with no free number, S_reg =
[S_bin = 1, twist computable, and S4 converted to the O3 norm with the orbit's mean factor is at
least 1e-4]: table 19 / 8 / 0 / 45, balanced accuracy 0.925 [0.89, 0.96], which is 0.047
[0.02, 0.08] above S_bin. It removes the five orbits of section 6.2 whose S4 is below the ladder
and none with Y = 1. Seen on one family after looking at the disagreements; it is a candidate to
register, not a result.

`roadmap_case1`: 32 / 0 / 0 / 0 under every variant. One class of Y and one class of S_bin, so
balanced accuracy and the baselines are not defined: **uninformative for H-regular**, as
expected for a family that the catalogue lists as linearly stable throughout.

### 6.4 The conversion between the O3 norm and normal-form actions: what is implemented

Notation of experiment 060: mode vectors v_j = a_j + i b_j with Omega(a_j, b_j) = sigma_j / 2;
a displacement in the slice is 2 Re(z_1 v_1 + z_2 v_2); U = T \|H\|; the scale-free action of
mode j is A_j = 2 pi \|z_j\|^2 / U, the unit in which S2, S3 and S4 are expressed.

**Amplitudes of an O3 neighbour (stage `conversion`).** For a neighbour x = x_b + d with base
point x_b at phase phi of the orbit:

    z_j = sigma_j ( Omega(d, b_j(phi)) + i Omega(d, a_j(phi)) ),
    Omega(a, b) = sum_i m_i (da_q,i . db_v,i - da_v,i . db_q,i)   (inertial displacements),

where v_j(phi) is the stored mode vector (`mode_vectors_inertial` of `rfi.normal_form`) carried
from the twist's starting point to x_b by the Jacobian of the flow (`rfi.dynamics.
flow_and_jacobian`; a relative rotation is undone when the end of the period is passed). The
flow preserves Omega, so the amplitudes are those of the normal form to first order in d. The
flow and rotation directions and the level-set correction drop out of the projection because
they are Omega-orthogonal to the modes. Checks, computed here:
- a point placed on the slice at known (z_1, z_2) is read back with relative error at most
  1.0e-9 at \|z_1\| = 1e-6, 1.4e-11 at 1e-4 and 1.0e-12 at 1e-2, over all 63 orbits with a twist
  (`check_conversion.py`, `conversion_check.json`);
- for the O3 neighbours, the part of d not accounted for by modes, flow and rotation, relative to
  rho, has a median that is largest, over orbits, at 8e-4, 3e-3, 1e-2, 3e-2, 0.12 for the five
  rho of the ladder in `roadmap_case2` and 2e-4 to 1.4e-2 in `roadmap_case1`. It is linear in rho
  (3e-7 at rho = 1e-7 on one orbit tried by hand, not stored). For single neighbours near a close
  approach of the pair it reaches 0.6 at rho = 3e-3 and 2 at rho = 1e-2: there the first-order
  amplitudes are rough.

**Why the isotropic draw does not convert cleanly.** kappa = (\|z_1\|^2 + \|z_2\|^2) / rho^2
depends on the direction and the phase of the draw. Over the 160 neighbours of one orbit its
95th percentile is 26 times its 5th (median over the 32 `roadmap_case2` orbits; 4.6 for
`roadmap_case1`). Its mean, kappa_tot, runs from 12 to 1,090 across `roadmap_case2` orbits and
from 0.37 to 2.8 across `roadmap_case1`. So "the share at distance rho" mixes neighbours whose
actions differ by more than a decade, and rho_50 is not a radius in action.

**Three estimates of A_50** (all from the primary outcome at N = 2000):

| name | draw | definition | exact? |
|---|---|---|---|
| I1 | isotropic | A_50 = 2 pi kappa_tot rho_50^2 / U; orbits with a censored rho_50 have none. For S2 also with kappa of the mode S2 names | mean conversion only |
| I2 | isotropic | each of the 160 neighbours gets its own A = 2 pi (\|z_1\|^2 + \|z_2\|^2) / U; a logistic curve of "regular" against log10 A is fitted (scikit-learn, ridge 1e-3); A_50 is its midpoint. No estimate when all or no neighbours are regular, when regularity does not fall with A, or when the midpoint lies outside the sampled actions (counted as censored) | per-neighbour, first order |
| M | mode-wise (stage `modewise`) | neighbours placed on the slice through the twist's starting point at s = 2 Re(z_1 v_1 + z_2 v_2), exactly on the level (`Frame.slice_point`), three types: mode 1 only, mode 2 only, both with equal \|z\|; angles uniform, seeded. Amplitudes chosen so that the root-mean-square O3 norm of the displacement over the angle equals the rho of the ladder: \|z_j\| = rho / sqrt(2 (\|a_j\|^2 + \|b_j\|^2)) in the O3 norm (both modes: the sum in the denominator). 16 neighbours per rung and type, same run parameters. A_50 by log interpolation of the share against the rung's action. Subset: the 3 orbits drawn earliest in each linearly stable stratum, 12 per family | actions exact; one section only |

The ladder of the mode-wise draw is tied to the O3 ladder and not to the scores, so that the
range searched cannot manufacture a calibration. Measured O3 norm over nominal rho: median 0.97
to 1.01, range 0.04 to 1.6, as the angle varies. Outcome counts of the mode-wise runs:
`roadmap_case2` 2,880 = 1,440 regular + 4 departed + 975 flagged + 253 escape + 208 close
approach; `roadmap_case1` 2,829 regular + 51 flagged.

### 6.5 (b) H-graded (`tables.md`, key `h_graded`; figures `figures/fig_scores_rho50_*.png`, `fig_calibration.png`)

Orbits used: S_bin = 1 and twist status ok: 32 (`roadmap_case2`), 31 (`roadmap_case1`). Censored
rho_50 are given the value smallest rho / 3 or largest rho x 3, which ties them at the ends of
the ranking. Intervals: bootstrap over orbits (inside families when pooled).

**Rank correlation with rho_50, primary outcome.**

| score | roadmap_case2 (n = 32) | roadmap_case1 (n = 31) | both families (n = 63) |
|---|---|---|---|
| S0 margin | 0.831 [0.69, 0.91] | 0.513 [0.31, 0.73] | 0.255 [0.00, 0.47] |
| S1 resonance distance | 0.834 [0.69, 0.91] | 0.513 [0.31, 0.73] | 0.280 [0.04, 0.48] |
| S2 twist reach | 0.763 [0.55, 0.88] | 0.500 [0.29, 0.69] | 0.910 [0.87, 0.93] |
| S3 normal-form radius | 0.925 [0.84, 0.95] | 0.445 [0.16, 0.67] | 0.940 [0.92, 0.95] |
| S4 = min(S2, S3) | 0.928 [0.86, 0.96] | 0.500 [0.29, 0.69] | 0.944 [0.93, 0.96] |
| S5 twist conditioning | 0.043 [-0.34, 0.43] | 0.479 [0.25, 0.69] | 0.822 [0.76, 0.88] |
| S2 - S0 | -0.067 [-0.30, 0.12] | -0.013 [-0.07, 0.00] | +0.655 [0.44, 0.89] |
| S3 - S0 | +0.094 [0.00, 0.21] | -0.068 [-0.22, 0.00] | +0.685 [0.47, 0.93] |
| S4 - S0 | +0.097 [0.00, 0.23] | -0.013 [-0.07, 0.00] | +0.689 [0.48, 0.92] |
| S2 - S1 | -0.071 [-0.28, 0.13] | -0.013 [-0.07, 0.00] | +0.630 [0.42, 0.87] |
| rho_50 inside the ladder / below / above | 19 / 13 / 0 | 3 / 0 / 28 | 22 / 13 / 28 |

How to read it:

- **`roadmap_case1` is uninformative**: 28 of 31 values are tied at "above the ladder". The
  correlations of about 0.5 come from the three or four smallest-margin orbits.
- **`roadmap_case2`**: S3 and S4 rank rho_50 better than S0 by about 0.10, with an interval whose
  lower end is at 0.00. S2 does not.
- **The pooled column is a contrast between two families**, not 63 independent orbits: regular
  regions are large in `roadmap_case1` and small in `roadmap_case2`, the action scores differ by
  two decades between the families and the margin does not. It shows that S2 to S4 carry the
  difference between these two families and S0 does not. Two families are two units.
- **S1 is not an independent baseline here.** The resonance that gives S1 is k = (1, 0) for 31 of
  32 `roadmap_case2` orbits and 31 of 31 `roadmap_case1` orbits, so S1 equals the slow angle and
  is a monotone function of S0 (Spearman of S0 with S1: 0.92 and 1.00). "S2 - S1" repeats
  "S2 - S0".

With the mean share over the ladder as the target, `roadmap_case2`: S0 0.80, S1 0.82, S2 0.73,
S3 0.86, S4 0.86; S4 - S0 = +0.06 [-0.14, 0.26]. With the plain share the numbers are the same
to 0.01.

**The ranking depends on the indicator settings** (`roadmap_case2`, n = 32, rho_50):

| target | S0 | S1 | S2 | S3 | S4 | S2 - S0 | S4 - S0 |
|---|---|---|---|---|---|---|---|
| frozen thresholds, N = 2000 | 0.83 | 0.83 | 0.76 | 0.92 | 0.93 | -0.07 [-0.30, 0.12] | +0.10 [0.00, 0.23] |
| frozen thresholds, N = 1000 | 0.84 | 0.84 | 0.58 | 0.83 | 0.82 | -0.26 [-0.57, 0.02] | -0.02 [-0.20, 0.15] |
| drift threshold x 0.1 | 0.82 | 0.80 | 0.55 | 0.80 | 0.77 | -0.27 [-0.60, 0.01] | -0.05 [-0.26, 0.14] |
| drift threshold x 10 | 0.66 | 0.71 | 0.84 | 0.85 | 0.87 | +0.19 [-0.07, 0.50] | +0.21 [-0.02, 0.48] |
| drift test off (MEGNO only) | 0.56 | 0.62 | 0.91 | 0.82 | 0.87 | +0.35 [0.05, 0.67] | +0.30 [0.06, 0.59] |

The tighter or shorter the drift test, the better S0 does and the worse S2 does. This is the
pattern expected if part of what the drift test flags at small margins is the unresolved slow
modulation of section 6.2: S0 and S1 are functions of the slow angle and "predict" that flag.
The pilot cannot tell how much of S0's 0.83 is of this kind; it says the comparison of S2 to S4
with S0 cannot be frozen before N and the drift rule are.

**Calibration**, log10 A_50 = intercept + slope x log10 score; the scores predict slope 1 and an
intercept near 0 (experiment 060 quotes -0.17 for the figure-eight).

`roadmap_case2`:

| score ~ estimate | n | slope | 95 % interval | intercept | 95 % interval | median log10(A_50 / score) | residual sd (dex) |
|---|---|---|---|---|---|---|---|
| S2 ~ I1 | 19 | 0.28 | [-0.19, 0.64] | -3.98 | [-6.18, -2.25] | -0.63 | 0.63 |
| S2 ~ I1, mode named by S2 | 19 | 0.21 | [-0.33, 0.61] | -4.49 | [-6.99, -2.56] | -0.75 | 0.65 |
| S2 ~ I2 | 27 | 0.33 | [0.22, 0.60] | -4.27 | [-5.11, -2.97] | -0.85 | 0.89 |
| S2 ~ I2, mode named by S2 | 26 | 0.35 | [0.24, 0.62] | -4.46 | [-5.27, -3.17] | -1.16 | 0.82 |
| S2 ~ M, smallest of the three types | 8 | 0.24 | [-0.63, 1.75] | -5.19 | [-8.87, 2.73] | -1.28 | 1.04 |
| S2 ~ M, mode named by S2 | 8 | 0.58 | [-0.22, 1.64] | -3.26 | [-6.64, 2.10] | -1.28 | 0.92 |
| S3 ~ I1 | 19 | 0.85 | [0.49, 1.26] | -1.12 | [-2.95, 0.78] | -0.34 | 0.45 |
| S3 ~ I2 | 27 | 0.43 | [0.30, 0.81] | -3.57 | [-4.41, -1.66] | -0.46 | 0.80 |
| S3 ~ M, smallest | 8 | 1.44 | [0.58, 1.99] | 1.20 | [-3.18, 4.32] | -1.07 | 0.48 |
| S4 ~ I1 | 19 | 0.92 | [0.54, 1.30] | -0.76 | [-2.63, 0.99] | -0.34 | 0.43 |
| S4 ~ I2 | 27 | 0.42 | [0.31, 0.83] | -3.55 | [-4.35, -1.51] | -0.46 | 0.79 |
| S4 ~ M, smallest | 8 | 1.69 | [0.60, 2.33] | 2.65 | [-3.24, 6.30] | -0.88 | 0.43 |

Which numbers come from which draw: rows "I1" and "I2" from the isotropic O3 draw (11,520
neighbours), rows "M" from the mode-wise draw (2,880 neighbours, 12 orbits, of which 8 have an
A_50 inside the ladder).

- S2: slope 0.2 to 0.6 in every variant; with I2 the interval excludes 1. In this family S2 does
  not give the size of the regular region in absolute units.
- S3 and S4: slope compatible with 1 for I1 and M and not for I2. The three estimates differ by
  more than their intervals suggest, so no calibration statement is supported yet. I1 leaves out
  the 13 orbits below the ladder, which are the ones with the smallest scores. I2 includes most
  of them, but its estimate cannot fall below the smallest action that the isotropic draw
  happens to sample: for the six orbits with S4 between 6e-12 and 7e-8 it is 2e-8 to 1e-7
  (middle row of `figures/fig_calibration.png`). This flattens the I2 slope.
- In every variant the measured A_50 is smaller than the score: median factor 10^-0.34 = 0.46
  (S3, S4 with I1) to 10^-1.3 = 0.05 (S2 with M).
- `roadmap_case1`: 3 (I1), 5 (I2) and 1 (M) orbits with an estimate; no calibration. Pooled
  rows are in `tables.md`; they inherit the two-family contrast.

**Direction test** (mode-wise subset). S2 names a mode; the measured A_50 should be smaller
along it. Of the 12 `roadmap_case2` orbits the two single-mode A_50 can be ordered for 8, and
the named mode has the smaller one for 3. In `roadmap_case1` they can be ordered for 1 orbit (it
disagrees); for the other 11 nothing fell to 1/2 on the ladder. Not supported at this size.

*Exploratory.* S converted to the O3 norm with the orbit's own mean factor, rho_pred =
sqrt(S U / (2 pi kappa_tot)), against rho_50, `roadmap_case2`: Spearman 0.68 (S2), 0.91 (S3),
0.90 (S4); for the 19 orbits inside the ladder the median of log10(rho_50 / rho_pred) is -0.32,
-0.17, -0.17; rho_pred(S4) is below the ladder for 5 orbits and all 5 are measured below it (13
are measured below it in all).

### 6.6 (d) Convergence (`tables.md`, key `convergence`)

Label changes between the horizons 1000 and 2000 of the same runs, primary thresholds:

| stratum | roadmap_case2: neighbours | flips | regular -> not | not -> regular | rate | roadmap_case1: flips of 1,280 | rate |
|---|---|---|---|---|---|---|---|
| st1 | 1,280 | 71 | 4 | 67 | 5.5 % | 100 (15, 85) | 7.8 % |
| st2 | 1,280 | 286 | 7 | 279 | 22.3 % | 0 | 0.0 % |
| st3 | 1,280 | 149 | 25 | 124 | 11.6 % | 0 | 0.0 % |
| st4 | 1,280 | 85 | 21 | 64 | 6.6 % | 0 | 0.0 % |
| un1 | 1,280 | 2 | 1 | 1 | 0.2 % | - | - |
| un2 | 1,280 | 13 | 0 | 13 | 1.0 % | - | - |
| un3, un4, un5 | 3,840 | 2 | 0 | 2 | 0.1 % | - | - |
| all | 11,520 | 608 | 58 | 550 | 5.3 % | 100 of 5,120 | 2.0 % |

By rho, linearly stable orbits of `roadmap_case2` (1,024 neighbours per rho): 17.0 %, 20.7 %,
12.6 %, 6.5 %, 0.9 % at rho = 1e-4 ... 1e-2; linearly unstable ones at most 0.6 %. In
`roadmap_case1` the flips are at rho = 3e-3 and 1e-2 of the smallest-margin stratum.

- 90 % of the flips in `roadmap_case2` are "flagged at 1000, regular at 2000".
- Orbit level: Y changes for 4 of 72 `roadmap_case2` orbits, all from 0 to 1: (15.3, 1.0),
  (11.8, 1.0), (16.5, 1.0) in st2 and (22.2, 1.7) in st3; their share at rho = 1e-4 goes from
  0.16, 0.25, 0.34, 0.50 to 1.00. None of 32 in `roadmap_case1`.
- rho_50 of the linearly stable orbits at the two horizons: Spearman 0.93 (`roadmap_case2`),
  0.83 (`roadmap_case1`, mostly ties).
- Same neighbours at tolerance 1e-15: 1,440 + 640 matched, **0** changes between regular and not
  regular at N = 2000; 246 changes among the non-regular labels in `roadmap_case2` (escape
  against close approach, as expected for scattering), 0 in `roadmap_case1`.
- 113-bit arithmetic, tolerance 1e-30, N = 500: 16 neighbours of 2 `roadmap_case2` orbits and 8
  of 1 `roadmap_case1` orbit, 0 label changes of any kind; drift values agree to a median of
  6e-8 and 3e-4 in log10.
- Worst relative energy error: 1.2e-7 (`roadmap_case2`; 6 neighbours above the 1e-9 bound,
  labelled unreliable) and 1.3e-13 (`roadmap_case1`).

### 6.7 Cost (`tables.md`, key `cost`)

CPU seconds are process times on a shared machine (load average 10 to 40). O3 per orbit = 160
neighbours x 2,000 periods with horizons 1000 and 2000.

| stratum | roadmap_case2: O3 per orbit, mean / median / max | mean fraction of N integrated | steps per period (median) | roadmap_case1: O3 per orbit, mean / median / max |
|---|---|---|---|---|
| st1 | 181 / 202 / 261 | 0.64 | 100 | 230 / 248 / 257 |
| st2 | 206 / 220 / 264 | 0.74 | 99 | 235 / 240 / 251 |
| st3 | 225 / 248 / 292 | 0.75 | 116 | 267 / 278 / 292 |
| st4 | 226 / 233 / 269 | 0.78 | 117 | 290 / 287 / 302 |
| un1 | 163 / 202 / 236 | 0.58 | 102 | - |
| un2 | 129 / 112 / 236 | 0.46 | 105 | - |
| un3 | 54 / 52 / 91 | 0.20 | 110 | - |
| un4 | 58 / 50 / 115 | 0.21 | 117 | - |
| un5 | 14 / 12 / 24 | 0.05 | 130 | - |

`roadmap_case1`: every neighbour lives to N = 2000 (fraction 1.00), 84 steps per period, and 26
of 32 orbits are sampled 64 times per period instead of 32, which doubles the cost of the
indicators.

| per family | roadmap_case2 | roadmap_case1 |
|---|---|---|
| labels of the whole family | 893 s (24.9 ms per orbit) | 517 s (17.7 ms per orbit) |
| prep (refinement, label, twist, scales), per orbit | 0.9 to 1.5 s if linearly stable, 0.04 s if not | 0.6 to 1.1 s |
| O3, all sampled orbits | 10,052 s | 8,177 s |
| tolerance re-check | 1,055 s | 959 s |
| 113-bit re-check | 1,335 s (16 neighbours + 16 double-precision twins) | 530 s (8 + 8) |
| conversion | 25 s | 19 s |
| mode-wise runs, 12 orbits | 4,411 s (368 s per orbit) | 4,515 s (376 s per orbit) |

## 7. Numbers the frozen protocol should fix, with the pilot evidence

These are proposals for PROTOCOL.md section 7. The pilot gives evidence for each; it decides
none. Where a choice of the pilot looks wrong it is said here and was left as it is.

**7.1 Sample size for the sealed family of 135,445 orbits.**

- Cost model from the pilot, per orbit, 5-rung ladder: linearly stable 230 to 290 CPU s
  (`roadmap_case1`, the like-for-like family: 84 steps per period against 76 to 88 for the
  figure-eight [read, experiment 050]; all neighbours alive); linearly unstable 163, 129, 54,
  58, 14 CPU s for un1 ... un5 (`roadmap_case2`). One orbit in each of the nine strata: about
  1,440 CPU s. Labels of all 135,445 orbits: 2,400 to 3,400 CPU s at 18 to 25 ms per orbit.
- Proposal: **n = 32 per stratum** (up to 288 orbits), about 13 CPU hours with the 5-rung ladder
  and about 23 with the 9-rung ladder of 7.3, plus one eighth for the tolerance re-check: under
  4 hours of wall time on 9 workers. Cost is not the constraint.
- Why 32: (i) a stratum in which all sampled orbits agree with S_bin has a Wilson 95 % lower
  bound of 0.68 with n = 8 and 0.89 with n = 32; (ii) 5 x 32 = 160 linearly unstable orbits put
  the 95 % upper bound on "linearly unstable with Y = 1" at 1.9 % if none is seen (7.2 % with
  the pilot's 40); (iii) the bootstrap standard deviation of S4 - S0 was 0.060 with 32 linearly
  stable orbits and should be near 0.03 with 128.
- The strata populations of the sealed family are not known before the opening; 13,315 of its
  orbits carry the catalogue's "S" flag [read, `data/liliao_large/PROVENANCE.md`]. If it resembles
  `roadmap_case2`, the two strata nearest zero hold about a hundred orbits each (106 and 59
  there), enough for 32.

**7.2 Bars for H-regular.**

- Fix which balanced accuracy carries the bar. On the equal-strata sample it depends on the
  design (how many strata sit near zero) and was 0.877; weighted to the family it estimates the
  family's own value and was 0.966 [0.93, 0.99]. Proposal: primary = weighted to the family, with
  the stratum table and the equal-strata value reported beside it.
- Proposal for the bar: lower end of the 95 % interval of the weighted balanced accuracy at
  least 0.90, **and** lower end of (S_bin minus the best no-linearisation baseline, weighted)
  above 0. Pilot: 0.966 [0.93, 0.99]; S_bin minus logistic 0.094 [0.02, 0.17]. With n = 32 the
  intervals should be about half as wide.
- The protocol should say in advance that the equal-strata comparison with the logistic baseline
  is expected to be a draw (pilot: +0.013 [-0.06, 0.09]): inside one smooth mass family, Y is
  predictable from the masses about as well as from the sign of the margin once the sample is
  concentrated at the boundary. A claim that S_bin "beats" baselines needs the family weighting,
  or held-out families.
- S_bin's two error rates must be reported apart (failure rule): pilot P(Y = 1 | S_bin = 0) =
  0 of 40; P(Y = 0 | S_bin = 1) = 13 of 32 on the equal-strata sample, concentrated at margins
  below 1e-3.
- Ceiling to state before the test: with the frozen N and drift threshold, linearly stable
  orbits with margin at most 1e-4 had Y = 0 in 8 of 8 cases in `roadmap_case2` and Y = 1 in 8 of
  8 in `roadmap_case1`. The outcome at small margins depends on the family and on N (section
  6.6), so no size-limited S_bin can be expected to exceed the weighted value by much.

**7.3 Choices of the O3 set that look wrong for this test (left unchanged here).**

1. *The rho ladder does not bracket either family.* rho_50 is below 1e-4 for 13 of 32
   `roadmap_case2` orbits and above 1e-2 for 28 of 31 `roadmap_case1` orbits. Proposal: nine
   rungs, 1e-5 to 1e-1 in half decades (experiment 050 already ran 3e-2 and 1e-1 on controls and
   suggested 3e-5). At rho >= 3e-2 the level correction distorts the draw (experiment 050,
   section 3); the mode-wise draw does not have that problem.
2. *N = 2000 with the drift test does not resolve margins below about 1e-3.* Evidence: 22 % of
   labels flip between N = 1000 and 2000 in (1e-4, 1e-3], Y changes for 4 orbits, 8 of the 13
   disagreements are drift flags with fewer than 4 slow periods in the half window, and the
   H-graded ranking reverses with the drift threshold (section 6.5). Options for the protocol,
   none tried here: N = 8000 for the linearly stable strata with margin below 1e-3 (4 times the
   cost of those strata); or the rule of experiment 050, N at least 8 / (slow angle), which makes
   the measurement depend on a linear quantity and must then be declared; or scoring those
   strata apart as "not resolved at N". The N = 8000 pilot proposed in experiment 050 remains
   undone.
3. *Y is a threshold on 32 draws.* Y = 1 needs 29 of 32. An orbit whose true share is exactly
   0.9 gets Y = 1 with probability 0.60. With 64 neighbours at the smallest rho the Wilson
   half-width at a share of 0.9 falls from 0.105 to 0.073.
4. *S1 with q = 8, nu = 2 is a copy of S0 in these families* (section 6.5). A baseline "distance
   to resonance without strength" that is independent of the margin needs the term k = (1, 0)
   and its multiples left out, or another weighting; registering it is a protocol decision.
5. *`departed` with amplification 10* changed no Y and 26 of 11,520 labels; it is cheap to keep.

**7.4 Bars for H-graded.**

- Register S4 as the graded candidate and S3 as the second; S2 alone did not pass in
  `roadmap_case2` at the frozen thresholds. (Development data; a choice among candidates on
  development data is allowed by the protocol.)
- Proposal for the bar: Spearman(S4, rho_50) minus Spearman(S0, rho_50) at least 0.10 with the
  lower end of its 95 % interval above 0, **within one family**, intervals by resampling
  families when several are available. Pilot: +0.097 [0.00, 0.23] at n = 32; bootstrap standard
  deviation 0.060.
- Do not pool families for this bar: the pooled difference was +0.69 [0.48, 0.92] on two
  families, which is a contrast between two units.
- The bar is only meaningful once item 2 of 7.3 is settled: the same data give -0.02 at
  N = 1000 and +0.30 with the drift test off.
- Calibration: keep it secondary. Fix one estimator in advance; the mode-wise draw (M) is the
  only one with exact actions and should be the registered one, on at least 20 orbits whose A_50
  falls inside the ladder (the pilot had 8). A bar of the form "the 95 % interval of the slope
  contains 1 and excludes 0" would have been met by S3 and S4 with M (1.44 [0.58, 1.99],
  1.69 [0.60, 2.33]) and failed by S2 (0.24 [-0.63, 1.75]) at pilot size, which is too wide to
  mean much.

**7.5 Minimum counts below which a test is uninformative.**

| test | minimum | pilot evidence |
|---|---|---|
| H-regular, per class of Y | 20 orbits with Y = 1 and 20 with Y = 0 (a perfect recall on 20 has a Wilson lower bound of 0.84; on 35, 0.90) | `roadmap_case2` had 19 and 53; `roadmap_case1` 32 and 0: uninformative |
| H-regular, per class of S_bin | both present, at least 3 populated strata on each side | `roadmap_case1` has no linearly unstable orbit |
| H-regular, per stratum table | 8 orbits for a row to be printed with an interval; rows with fewer are merged with the next stratum away from zero | every populated stratum had more than 8 orbits in the family |
| H-graded | 30 linearly stable orbits with a computable twist, of which at most one third with a censored rho_50 | `roadmap_case2`: 32, 41 % censored (marginal); `roadmap_case1`: 31, 90 % censored (uninformative) |
| calibration | 20 orbits with A_50 inside the ladder, same estimator | 8 (M), 19 (I1), 27 (I2) |
| baselines | every left-out block holds at least 8 sampled orbits; at least 4 blocks hold both classes of Y | 2 of 6 blocks held 2 orbits; 3 of 6 held both classes |

**7.6 Blocks for the baselines.**

- The rule implemented and proposed: `family_quantile_grid`, 3 x 2, edges at the terciles of
  m1/m3 and the median of m2/m3 over all orbits of the family. It needs masses only, so it can be
  fixed before any label of a sealed family is read, and gives blocks of comparable population
  (here 1,659 to 10,345 orbits in `roadmap_case2` because the family is not a rectangle; 4,242
  to 5,526 in `roadmap_case1`).
- For the sealed family's box (m1 in [0.8, 1.1], m2 in [0.7, 1.2], m3 = 1) the equivalent
  explicit edges, if the grid is uniform, are m1 = 0.9, 1.0 and m2 = 0.95 (rule `explicit`);
  whether the grid is uniform was not checked here because nothing was computed on that subset.
- The stratified sample clusters at the stability boundary, so some blocks receive few orbits
  (2 in two blocks here). With n = 32 per stratum that should ease; the minimum of 7.5 applies.
- Leaving out one block of a smooth family is a weak split (neighbouring blocks touch). The
  baseline scores here are therefore generous to the baselines; a split with a gap, or held-out
  families, would be stricter.

## 8. Library changes that would help (none made; `src/rfi` was not touched)

1. `rfi/jobs.py`, `run`: `fh.flush()` after every `fh.write(...)`. As it is, results are flushed
   every `log_every` jobs and when the file buffer fills, so a killed run loses up to a buffer
   of finished jobs (they are redone on resume; no wrong result, only lost time).
2. `rfi/normal_form.py`, `scores`: also return the resonance (k, k0), its order and the mode
   index that give S2. Worked around here by repeating its loop (`_s2_detail`).
3. `rfi/neighbourhood.py`, `regular_radius`: return a censoring code with rho_50 instead of
   `None` / `0.0` (worked around in `pilot_lib.rho50_coded`); and an option of `run_job` to take
   a prepared state, so that mode-wise neighbours need no separate worker.
4. `rfi/labels.py` was replaced by its owner at 20:36 on 24 December, after the labels of this
   pilot were made (SHA-256 `7de3e2a6...` then, `8df95d5c...` now). The 104 sampled orbits
   relabelled with the current file give identical verdicts and margins
   (`labels_version_check.json`). The family-wide labels were not recomputed with it.

## 9. What was and was not tuned

- No threshold of the O3 tool or of the scores was changed after seeing an outcome. The config
  was written before the first neighbour run and its SHA-256 is in both run folders.
- Changed after seeing results, in the **analysis only**: the sensitivity rows (drift x 0.1,
  x 10, off) and the exploratory rule S_reg were added after the `roadmap_case2` shares were
  seen; the rule that an I2 midpoint outside the sampled actions counts as censored was added
  after seeing two extrapolated values 4 decades below the data; the wording rules of the
  one-line readings were revised once. None of these enters the primary tables.
- The pilot's sample is the one drawn by the seed; no orbit was added or removed.

## 10. Limits and things not verified

- Two families from one source, both "BHH satellite" families of one paper. Nothing here says
  how another family behaves.
- Intervals are bootstrap intervals over orbits of one family. They ignore that neighbouring
  orbits of a family are not independent, and they cannot represent cells with zero counts.
- Labels are rung 0 only (double precision). 15 `roadmap_case1` orbits are undecided; one is in
  the sample. No multiprecision rung was run.
- Y and rho_50 are finite-time measurements at N = 2000 with thresholds calibrated in experiment
  050 on two control orbits. Section 6.6 shows they are not converged for small margins. No run
  longer than 2,000 periods was made.
- The conversion to actions is first order. For neighbours with a base point near a close
  approach its relative remainder reaches order 1 at rho = 1e-2.
- The mode-wise draw uses one section (the twist's starting point) and three amplitude ratios;
  16 neighbours per rung; 12 orbits per family.
- Planar orbits, in-plane neighbours only. The script records `not_attempted_not_planar` for
  three-dimensional records and has not been run on one.
- The refinement path for records that are not in the collinear convention
  (`FullStateProblem`) is written and was not exercised: all 104 orbits are collinear records.
- The `ids:` sample rule was used only in a smoke test with N = 200.
- The 113-bit check covers 24 neighbours of 3 orbits at N = 500.
- CPU figures were taken on a loaded machine.
- The readings of the disagreement list are rule-based summaries, not diagnoses confirmed by
  further runs.
- Whether the sealed family's mass grid is uniform, and how its strata are populated, is not
  known and was not looked at.
