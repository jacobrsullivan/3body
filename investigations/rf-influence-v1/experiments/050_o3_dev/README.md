# Experiment 050: the measurement tool for outcome O3

Date: 24 December 2026. Data tier: development only (benchmarks; `liliao_large/roadmap_case2`;
for the cost sample also `roadmap_case1`, `liliao_planar/equal695`, `hristov/fig8sat821`).
No lock-box record was loaded. No monodromy matrix, stability index, margin or verdict was
computed here; the margins of the three development-family orbits are read from
`results/labels_rung0/liliao_large__roadmap_case2.jsonl` (experiment 003).

Everything below is "computed here" unless tagged otherwise. Script and output file are given
with each table. All outputs are in `results/050_o3_dev/`.

## 1. Purpose

Outcome O3 of the protocol is "the share of sampled neighbours at distance rho whose motion looks
regular over N periods". This experiment builds the tool (`src/rfi/neighbourhood.py`, tests in
`tests/test_neighbourhood.py`), fixes its thresholds from controls, shows on eight control orbits
that it returns both outcomes, measures how the answer depends on N, on the thresholds and on
the arithmetic, and gives a cost model and a parameter set for a campaign.

## 2. How to run

From the investigation root, in this order. Workers: 5 (set in `common.py`). Seeds are fixed
(`base_seed = 20261224`; every neighbour is a function of seed, orbit id, rho index and number).
Batch scripts are resumable: finished neighbours are skipped.

| Step | Command | CPU time measured here | Output |
|---|---|---|---|
| tests | `.env/bin/python -m pytest tests/test_neighbourhood.py -q` | 5 s | 23 passed |
| 1 | `.env/bin/python experiments/050_o3_dev/01_naff_synthetic.py` | about 1 min | `naff_synthetic.json` |
| 2 | `.env/bin/python experiments/050_o3_dev/02_controls.py` | seconds | `controls.json` |
| 3 | `.env/bin/python experiments/050_o3_dev/03_calibrate.py` | 0.17 h (704 neighbours) | `runs.jsonl` (part), `calibration.json`, `thresholds.json` |
| 4 | `.env/bin/python experiments/050_o3_dev/04_ladder.py` | 0.57 h for all 3,584 neighbours, step 3 included | `runs.jsonl` |
| 5 | `.env/bin/python experiments/050_o3_dev/05_recheck.py` | tol and tangent: 0.09 h; mp: 0.33 h | `recheck_tol.jsonl`, `recheck_tangent.jsonl`, `recheck_mp.jsonl` |
| 8 | `.env/bin/python experiments/050_o3_dev/08_longer.py` | 0.57 h (576 neighbours) | `runs_long.jsonl` |
| 6 | `.env/bin/python experiments/050_o3_dev/06_analyse.py` | 15 s | `tables.md`, `summary.json`, `share_table.csv`, `fig_*.png` |
| 7 | `.env/bin/python experiments/050_o3_dev/07_cost.py` | 1 min | `cost_model.json` |

Wall time on the day: about 55 minutes for everything, on a machine whose load average was 60 to
120 on 14 cores throughout (other agents). CPU times are process times under that load and are
probably pessimistic for an idle machine; this was not measured.

A run that ended in a Python error is retried by step 4 (51 such runs in the first pass, all a
division by a zero leading frequency for chaotic neighbours; fixed in the module, see section 9).

## 3. Definitions (the full text is the docstring of `rfi/neighbourhood.py`)

**Scales of the reference orbit** (centre-of-mass frame, averages over one period):
`ell^2 = <sum m_i |q_i|^2>/M`, `u^2 = <sum m_i |v_i|^2>/M`, `d_min` and `r_max` the smallest and
largest pair distance.

**Norm.** `|d|^2 = sum_i (m_i/M) (|dq_i|^2/ell^2 + |dv_i|^2/u^2)`. It is unchanged by the scaling
`q -> s q, v -> s^-1/2 v, t -> s^3/2 t` and by a change of the mass unit (test
`test_normal_space_is_scale_free`). It is mass-weighted: a light body is displaced more than a
heavy one at the same rho. For the Lagrange control with masses (1, 0.01, 0.001) the pair
distances of a neighbour at rho move by about 250 rho ell (table in section 6.6).

**Reduced normal space** at a point x of the orbit: displacements that keep the centre of mass and
the total momentum, keep energy and angular momentum to first order, and are orthogonal in the
norm to the flow direction and to the rotation direction at x. Translations and boosts are
excluded by the first condition; the scaling direction and the two family directions (change of
energy, change of angular momentum) by the second; time shift and rotation by the third.
Dimension 4 in the plane (6 in space with L != 0, 4 in space with L = 0; tested).

**A neighbour at distance rho.** Base point x(t) with t uniform in one period; direction uniform
on the unit sphere of the reduced normal space at x(t); displacement rho times the direction;
then moved onto the exact energy and angular-momentum level and kept orthogonal to the symmetry
directions with norm exactly rho (alternating projections). Measured over all 3,584 ladder
neighbours (`summary.json`, key `energy`): norm equals rho to 4e-16 relative; residual of the
conserved quantities at most 1e-14 in natural units; overlap with the symmetry directions below
6e-15. The level correction changes the displacement by a relative amount of at most 0.011 for
rho <= 0.003, at most 0.05 at rho = 0.01 and up to 0.34 at rho = 0.1 on the figure-eight and the
development orbits (field `level_shift`), so at rho >= 0.03 the draw is visibly not isotropic.

**Relative equilibria are a special case.** On a circular Lagrange or Euler orbit the gradients of
energy and angular momentum are parallel and the flow is the rotation. The reduced normal space
then has dimension 6, the level set is a cone inside it, and the level correction is of order rho
(field `level_shift` near 1). Neighbours are on the exact level and at norm rho, but the draw is
not uniform on the cone. This affects four of the eight controls and no catalogue orbit.

**Perturbation class.** In-plane only for planar orbits. The module works in three dimensions when
given a three-dimensional state (dimension counts tested); no three-dimensional run was made.

**Integration.** heyoka 7.15 adaptive Taylor method, double precision, tolerance 1e-18, one
tangent vector (first-order variational equations, 24 equations in the plane), output S times
per period (S = 32 for all eight controls, from the harmonic content of the pair distances),
tangent vector renormalised every 4 periods.

**Stops, each its own outcome.**
- close approach: a pair distance below 0.01 d_min (terminal event of the integrator);
- escape: the body outside the closest pair is farther than 10 r_max from that pair's centre of
  mass, moving outwards, with positive two-body energy;
- step limit: more than 400 times the reference orbit's steps in one 4-period chunk (did not occur
  in any run of this experiment);
- unreliable: relative energy error above 1e-9 at a chunk end (2 of 3,584 neighbours at N = 2000).

**Indicators** at a horizon N (evaluated on prefixes of one run, so the values at N = 1000 are
exactly those of a 1000-period run; checked against separate runs, section 6.4).
- Frequency drift: for each of the three signals r_ij/ell, five spectral lines of the first half
  are found with a Hann window, Newton refinement and subtraction of fitted lines; the leading
  line is cleaned of the other four; the lines are followed into the second half. Drift = largest
  relative change of the leading line over the three signals.
- MEGNO, time-averaged, from the tangent vector started in the tangent space of the level set.

**Labels.** `regular` (alive at N, drift <= 1e-7 and MEGNO <= 3.0), `chaotic` (alive, an indicator
above), `escape`, `close`, `steplimit`, `unreliable`. The share is regular / all, with a Wilson
95 % interval.

**Summaries of one orbit's curve.** Regular radius: the largest rho of the ladder with share >= 0.9
there and at every smaller rho (0 if the smallest fails). rho_50: log-interpolated rho where the
share first falls through 1/2.

## 4. Thresholds, fixed from controls before the ladder was analysed

Rule (docstring of `03_calibrate.py`, written before the runs): drift threshold = 10 times the
largest drift of the regular class at N = 1000, rounded up to a half decade; MEGNO threshold = 3.0
unless the regular class comes within 0.5 of it; energy bound 1e-9 a priori.

Regular class: Lagrange inside the Routh range at rho = 1e-4, 3e-4, 1e-3 and the figure-eight at
rho = 1e-4, 3e-4 (320 neighbours). Chaotic class: Euler and Lagrange with equal masses at
rho = 1e-4, 1e-3, 1e-2 (384 neighbours; values of those still alive). Source: `calibration.json`.

| class | N | alive | drift: median, max (regular) or min (chaotic) | MEGNO: median, max (regular) or min (chaotic) |
|---|---|---|---|---|
| regular | 500 | 320 of 320 | 3.2e-10, max 5.0e-08 | 0.00, max 0.04 |
| regular | 1000 | 320 of 320 | 4.1e-11, max 4.2e-09 | 0.00, max 0.10 |
| regular | 2000 | 320 of 320 | 4.0e-12, max 9.3e-11 | 0.00, max 0.24 |
| chaotic | 500 | 128 of 384 | 0.50, min 1.5e-03 | 89.5, min 3.16 |
| chaotic | 1000 | 76 of 384 | 0.44, min 2.8e-04 | 133.7, min 2.86 |
| chaotic | 2000 | 44 of 384 | 0.29, min 8.2e-04 | 137.8, min 2.66 |

Frozen: **drift 1e-7, MEGNO 3.0, energy 1e-9** (`thresholds.json`; also the module defaults).
With them no chaotic-class neighbour is below both thresholds and no regular-class neighbour is
above one, at any of the three horizons. At N = 1000 the two classes are nearly five decades apart in drift (4.2e-9 against 2.8e-4).
MEGNO alone would miss one chaotic-class neighbour (2.86 at N = 1000, 2.66 at N = 2000; its drift
is 1.4e-3). The table is `calibration.json` as regenerated after the retry of section 9; the
thresholds were computed from the first pass, in which some chaotic-class runs had failed (23
fewer alive at N = 500), and the
rule gives the same values on the complete data because it reads only the regular class. MEGNO of the
regular class is near 0, not 2: close to a linearly stable orbit the tangent vector only
oscillates over these run lengths (the weak-shear point of note 03, section 6.2).

Limits of this calibration: the figure-eight and one Lagrange orbit only; rho <= 1e-3 only. The
three development-family orbits, the Lagrange orbit just outside the Routh range and all larger
rho had no part in it. See section 7 for where it is too tight or too loose.

Figure: `results/050_o3_dev/fig_indicators.png`.

## 5. Control orbits (`02_controls.py`, `controls.json`)

| key | record | masses | T* | ell | u | d_min | r_max | steps per period | closure | known or read |
|---|---|---|---|---|---|---|---|---|---|---|
| figure8 | bench-figure8-refined | 1, 1, 1 | 0.593 | 0.816 | 0.926 | 0.691 | 2.000 | 76 | 1.9e-15 | sizeable regular region (Simo 2002, as summarised in note 03) |
| lagrange_inside | bench-lagrange-e0-m1_0.01_0.001 | 1, 0.01, 0.001 | 0.0025 | 0.104 | 0.104 | 1 | 1 | 6 | 3.6e-15 | beta = 0.291 < 1: linearly stable (Routh) |
| lagrange_just_outside | bench-lagrange-e0-m1_0.03_0.01 | 1, 0.03, 0.01 | 0.016 | 0.193 | 0.197 | 1 | 1 | 6 | 1.4e-15 | beta = 1.006 > 1: complex instability, growth 0.17 per period (closed form) |
| lagrange_far_outside | bench-lagrange-e0-m1_1_1 | 1, 1, 1 | 0.428 | 0.577 | 1.000 | 1 | 1 | 6 | 7.4e-15 | beta = 9 |
| euler | bench-euler-e0-mid1-m1_1_1 | 1, 1, 1 | 0.504 | 0.816 | 0.913 | 1 | 2 | 6 | 2.8e-15 | linearly unstable |
| roadmap2_stable | liliao_large:roadmap_case2:8.7000_17.7000 | 8.7, 17.7, 1 | 0.317 | 0.911 | 2.098 | 0.381 | 2.675 | 124 | 8.3e-11 | margin +0.0307 (largest of 16,739 stable), indices 1.9693, -1.2721 [read] |
| roadmap2_weakly_unstable | liliao_large:roadmap_case2:8.7000_6.0000 | 8.7, 6.0, 1 | 0.391 | 1.101 | 1.563 | 0.399 | 2.903 | 114 | 6.7e-11 | margin -0.0032 (95th percentile of 19,156 unstable), indices 2.0032, -1.3682 [read] |
| roadmap2_unstable | liliao_large:roadmap_case2:4.7000_6.2000 | 4.7, 6.2, 1 | 0.456 | 0.969 | 1.549 | 0.346 | 2.591 | 122 | 6.5e-11 | margin -1.265 (median of the unstable), indices -3.2654, 2.0442 [read] |

T* = T |E|^(3/2) / M^(5/2). The development orbits close only to about 1e-10 (catalogue
precision), far below the smallest rho used. The task asked for two development orbits; the
weakly unstable one is an extra.

## 6. Results on the controls (`04_ladder.py`, `06_analyse.py`; full tables in `results/050_o3_dev/tables.md`)

64 neighbours per rho, N = 2000 periods, horizons 500, 1000, 2000. Figures:
`fig_share.png` (share against rho per control and horizon), `fig_outcomes.png` (outcome counts).

### 6.1 Regular share, "regular for N periods at distance rho" [Wilson 95 % interval]

**N = 1000**

| control | rho = 0.0001 | rho = 0.0003 | rho = 0.001 | rho = 0.003 | rho = 0.01 | rho = 0.03 | rho = 0.1 |
|---|---|---|---|---|---|---|---|
| figure8 | 1.00 [0.94, 1.00] | 1.00 [0.94, 1.00] | 1.00 [0.94, 1.00] | 0.98 [0.92, 1.00] | 0.31 [0.21, 0.43] | 0.02 [0.00, 0.08] | 0.05 [0.02, 0.13] |
| lagrange_inside | 1.00 [0.94, 1.00] | 1.00 [0.94, 1.00] | 1.00 [0.94, 1.00] | 1.00 [0.94, 1.00] | 0.36 [0.25, 0.48] | 0.05 [0.02, 0.13] | 0.00 [0.00, 0.06] |
| lagrange_just_outside | 0.75 [0.63, 0.84] | 0.75 [0.63, 0.84] | 0.61 [0.49, 0.72] | 0.25 [0.16, 0.37] | 0.06 [0.02, 0.15] | 0.00 [0.00, 0.06] | 0.00 [0.00, 0.06] |
| lagrange_far_outside | 0.00 [0.00, 0.06] | 0.00 [0.00, 0.06] | 0.00 [0.00, 0.06] | 0.00 [0.00, 0.06] | 0.00 [0.00, 0.06] | 0.00 [0.00, 0.06] | 0.00 [0.00, 0.06] |
| euler | 0.00 [0.00, 0.06] | 0.00 [0.00, 0.06] | 0.00 [0.00, 0.06] | 0.00 [0.00, 0.06] | 0.00 [0.00, 0.06] | 0.00 [0.00, 0.06] | 0.00 [0.00, 0.06] |
| roadmap2_stable | 1.00 [0.94, 1.00] | 0.92 [0.83, 0.97] | 0.47 [0.35, 0.59] | 0.11 [0.05, 0.21] | 0.00 [0.00, 0.06] | 0.00 [0.00, 0.06] | 0.00 [0.00, 0.06] |
| roadmap2_weakly_unstable | 0.00 [0.00, 0.06] | 0.00 [0.00, 0.06] | 0.00 [0.00, 0.06] | 0.00 [0.00, 0.06] | 0.00 [0.00, 0.06] | 0.00 [0.00, 0.06] | 0.00 [0.00, 0.06] |
| roadmap2_unstable | 0.00 [0.00, 0.06] | 0.00 [0.00, 0.06] | 0.00 [0.00, 0.06] | 0.00 [0.00, 0.06] | 0.00 [0.00, 0.06] | 0.00 [0.00, 0.06] | 0.00 [0.00, 0.06] |

**N = 2000**

| control | rho = 0.0001 | rho = 0.0003 | rho = 0.001 | rho = 0.003 | rho = 0.01 | rho = 0.03 | rho = 0.1 |
|---|---|---|---|---|---|---|---|
| figure8 | 1.00 [0.94, 1.00] | 1.00 [0.94, 1.00] | 1.00 [0.94, 1.00] | 0.98 [0.92, 1.00] | 0.33 [0.23, 0.45] | 0.02 [0.00, 0.08] | 0.05 [0.02, 0.13] |
| lagrange_inside | 1.00 [0.94, 1.00] | 1.00 [0.94, 1.00] | 1.00 [0.94, 1.00] | 1.00 [0.94, 1.00] | 0.58 [0.46, 0.69] | 0.06 [0.02, 0.15] | 0.02 [0.00, 0.08] |
| lagrange_just_outside | 0.81 [0.70, 0.89] | 0.86 [0.75, 0.92] | 0.70 [0.58, 0.80] | 0.34 [0.24, 0.47] | 0.08 [0.03, 0.17] | 0.00 [0.00, 0.06] | 0.00 [0.00, 0.06] |
| lagrange_far_outside | 0.00 [0.00, 0.06] | 0.00 [0.00, 0.06] | 0.00 [0.00, 0.06] | 0.00 [0.00, 0.06] | 0.00 [0.00, 0.06] | 0.00 [0.00, 0.06] | 0.00 [0.00, 0.06] |
| euler | 0.00 [0.00, 0.06] | 0.00 [0.00, 0.06] | 0.00 [0.00, 0.06] | 0.00 [0.00, 0.06] | 0.00 [0.00, 0.06] | 0.00 [0.00, 0.06] | 0.00 [0.00, 0.06] |
| roadmap2_stable | 1.00 [0.94, 1.00] | 0.91 [0.81, 0.96] | 0.56 [0.44, 0.68] | 0.17 [0.10, 0.28] | 0.00 [0.00, 0.06] | 0.00 [0.00, 0.06] | 0.00 [0.00, 0.06] |
| roadmap2_weakly_unstable | 0.00 [0.00, 0.06] | 0.00 [0.00, 0.06] | 0.00 [0.00, 0.06] | 0.00 [0.00, 0.06] | 0.00 [0.00, 0.06] | 0.00 [0.00, 0.06] | 0.00 [0.00, 0.06] |
| roadmap2_unstable | 0.00 [0.00, 0.06] | 0.00 [0.00, 0.06] | 0.00 [0.00, 0.06] | 0.00 [0.00, 0.06] | 0.00 [0.00, 0.06] | 0.00 [0.00, 0.06] | 0.00 [0.00, 0.06] |

### 6.2 Outcome counts at N = 2000: regular / chaotic / escape / close approach / step limit / unreliable / failed

| control | rho = 0.0001 | rho = 0.0003 | rho = 0.001 | rho = 0.003 | rho = 0.01 | rho = 0.03 | rho = 0.1 |
|---|---|---|---|---|---|---|---|
| figure8 | 64/0/0/0/0/0/0 | 64/0/0/0/0/0/0 | 64/0/0/0/0/0/0 | 63/0/0/1/0/0/0 | 21/0/0/43/0/0/0 | 1/0/0/63/0/0/0 | 3/0/0/61/0/0/0 |
| lagrange_inside | 64/0/0/0/0/0/0 | 64/0/0/0/0/0/0 | 64/0/0/0/0/0/0 | 64/0/0/0/0/0/0 | 37/8/1/18/0/0/0 | 4/8/8/44/0/0/0 | 1/6/11/46/0/0/0 |
| lagrange_just_outside | 52/12/0/0/0/0/0 | 55/9/0/0/0/0/0 | 45/19/0/0/0/0/0 | 22/32/3/7/0/0/0 | 5/11/9/39/0/0/0 | 0/2/18/44/0/0/0 | 0/0/17/47/0/0/0 |
| lagrange_far_outside | 0/0/35/28/0/1/0 | 0/0/32/32/0/0/0 | 0/0/33/31/0/0/0 | 0/1/32/31/0/0/0 | 0/1/39/24/0/0/0 | 0/1/31/32/0/0/0 | 0/0/42/22/0/0/0 |
| euler | 0/13/51/0/0/0/0 | 0/9/55/0/0/0/0 | 0/13/51/0/0/0/0 | 0/17/47/0/0/0/0 | 0/15/48/0/0/1/0 | 0/15/49/0/0/0/0 | 0/14/50/0/0/0/0 |
| roadmap2_stable | 64/0/0/0/0/0/0 | 58/6/0/0/0/0/0 | 36/25/3/0/0/0/0 | 11/13/24/16/0/0/0 | 0/0/44/20/0/0/0 | 0/0/43/21/0/0/0 | 0/0/40/24/0/0/0 |
| roadmap2_weakly_unstable | 0/5/23/36/0/0/0 | 0/9/31/24/0/0/0 | 0/1/32/31/0/0/0 | 0/0/30/34/0/0/0 | 0/1/30/33/0/0/0 | 0/0/31/33/0/0/0 | 0/0/29/35/0/0/0 |
| roadmap2_unstable | 0/0/30/34/0/0/0 | 0/0/36/28/0/0/0 | 0/0/42/22/0/0/0 | 0/0/38/26/0/0/0 | 0/0/34/30/0/0/0 | 0/0/28/36/0/0/0 | 0/0/36/28/0/0/0 |

The tool returns both outcomes within one orbit (share near 1 at small rho and near 0 at large
rho for the three orbits with a regular region) and across orbits (share 0 at every rho for
Euler, Lagrange far outside and the two linearly unstable development orbits). Escapes and close
approaches are the majority of the non-regular outcomes; "chaotic by indicator" is the minority.
Median time of a close approach: 17 to 44 periods on six controls, 101 periods for the weakly
unstable development orbit (none for Euler). Median time of an escape: 27 to 48 periods for
Lagrange outside the Routh range and for the stable and strongly unstable development orbits,
about 110 to 120 for Lagrange inside and the weakly unstable development orbit, 457 for Euler
(`tables.md`, last table).

### 6.3 Regular radius and its sensitivity

| control | N = 500 | N = 1000 | N = 2000 | rho_50 at N = 2000 | level 0.8 / 0.95 at N = 2000 |
|---|---|---|---|---|---|
| figure8 | 0.0003 | 0.003 | 0.003 | 0.0073 | 0.003 / 0.003 |
| lagrange_inside | 0.003 | 0.003 | 0.003 | 0.012 | 0.003 / 0.003 |
| lagrange_just_outside | 0 | 0 | 0 | 0.0019 | 0.0003 / 0 |
| lagrange_far_outside | 0 | 0 | 0 | 0 | 0 / 0 |
| euler | 0 | 0 | 0 | 0 | 0 / 0 |
| roadmap2_stable | 0.0003 | 0.0003 | 0.0003 | 0.0012 | 0.0003 / 0.0001 |
| roadmap2_weakly_unstable | 0 | 0 | 0 | 0 | 0 / 0 |
| roadmap2_unstable | 0 | 0 | 0 | 0 | 0 / 0 |

Regular radius at N = 2000, level 0.9, under other thresholds:

| control | frozen | drift/10 | drift x10 | megno 2.5 | megno 5 | megno 10 | drift only | megno only |
|---|---|---|---|---|---|---|---|---|
| figure8 | 0.003 | 0.003 | 0.003 | 0.003 | 0.003 | 0.003 | 0.003 | 0.003 |
| lagrange_inside | 0.003 | 0.003 | 0.003 | 0.003 | 0.003 | 0.003 | 0.003 | 0.003 |
| lagrange_just_outside | 0 | 0 | 0.0003 | 0 | 0 | 0 | 0 | 0.001 |
| lagrange_far_outside | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| euler | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| roadmap2_stable | 0.0003 | 0.0001 | 0.0003 | 0.0003 | 0.0003 | 0.0003 | 0.0003 | 0.001 |
| roadmap2_weakly_unstable | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| roadmap2_unstable | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Regular share at N = 2000 under other thresholds (rows that differ from the frozen ones):

| control | variant | rho = 0.0001 | rho = 0.0003 | rho = 0.001 | rho = 0.003 | rho = 0.01 | rho = 0.03 | rho = 0.1 |
|---|---|---|---|---|---|---|---|---|
| figure8 | frozen | 1.00 | 1.00 | 1.00 | 0.98 | 0.33 | 0.02 | 0.05 |
| lagrange_inside | frozen | 1.00 | 1.00 | 1.00 | 1.00 | 0.58 | 0.06 | 0.02 |
| lagrange_inside | drift/10 | 1.00 | 1.00 | 1.00 | 1.00 | 0.45 | 0.03 | 0.02 |
| lagrange_inside | drift x10 | 1.00 | 1.00 | 1.00 | 1.00 | 0.59 | 0.11 | 0.03 |
| lagrange_inside | megno only | 1.00 | 1.00 | 1.00 | 1.00 | 0.70 | 0.16 | 0.08 |
| lagrange_just_outside | frozen | 0.81 | 0.86 | 0.70 | 0.34 | 0.08 | 0.00 | 0.00 |
| lagrange_just_outside | drift/10 | 0.67 | 0.73 | 0.59 | 0.25 | 0.03 | 0.00 | 0.00 |
| lagrange_just_outside | drift x10 | 0.91 | 0.92 | 0.84 | 0.45 | 0.08 | 0.00 | 0.00 |
| lagrange_just_outside | megno only | 1.00 | 1.00 | 1.00 | 0.72 | 0.17 | 0.02 | 0.00 |
| roadmap2_stable | frozen | 1.00 | 0.91 | 0.56 | 0.17 | 0.00 | 0.00 | 0.00 |
| roadmap2_stable | drift/10 | 0.97 | 0.72 | 0.22 | 0.06 | 0.00 | 0.00 | 0.00 |
| roadmap2_stable | drift x10 | 1.00 | 1.00 | 0.88 | 0.34 | 0.00 | 0.00 | 0.00 |
| roadmap2_stable | megno only | 1.00 | 1.00 | 0.91 | 0.36 | 0.00 | 0.00 | 0.00 |

- The radius does not move with the MEGNO threshold between 2.5 and 10 on any control.
- It does not move with the drift threshold for the figure-eight and the Lagrange orbit inside
  the Routh range.
- For the stable development orbit the frozen drift threshold sits inside the bulk of the measured
  drifts at rho = 1e-3 (median 7e-8): the share there is 0.22, 0.56 or 0.88 for thresholds 1e-8,
  1e-7, 1e-6, and 0.91 with MEGNO alone. The radius is 1e-4, 3e-4, 3e-4 and 1e-3. Section 7.3 says
  what is and is not known about that drift.
- "Drift only" equals "frozen" in every cell: on these controls MEGNO flags no neighbour that the
  drift does not flag. The tangent vector costs about half of the integration and here serves as
  corroboration only.
- N = 500 is too short for the figure-eight: the radius is 3e-4 instead of 3e-3 because the drift
  of regular neighbours has not yet converged (the orbit's slow stability angle is 0.0084 turns
  per period [read, logbook entry 1], so a half window of 250 periods holds only two slow
  periods). The synthetic control reproduces this (section 8).
- rho_50 is 0.0073 for the figure-eight. A rough conversion of the distance of Simo's hyperbolic
  companions from the eight (0.0188 in his velocity scan plane, read in note 03) into this norm
  gives about 0.013 (velocity part only; positions not converted). Same order of magnitude; not a
  validation of either number.

### 6.4 Flips when N is doubled (same runs)

| control | n | 500 -> 1000: flips (reg->not, not->reg) | 1000 -> 2000: flips (reg->not, not->reg) |
|---|---|---|---|
| figure8 | 448 | 25 (0, 25) = 5.6 % | 1 (0, 1) = 0.2 % |
| lagrange_inside | 448 | 15 (0, 15) = 3.3 % | 16 (0, 16) = 3.6 % |
| lagrange_just_outside | 448 | 59 (5, 54) = 13.2 % | 38 (7, 31) = 8.5 % |
| lagrange_far_outside | 448 | 0 (0, 0) = 0.0 % | 0 (0, 0) = 0.0 % |
| euler | 448 | 0 (0, 0) = 0.0 % | 0 (0, 0) = 0.0 % |
| roadmap2_stable | 448 | 20 (13, 7) = 4.5 % | 35 (13, 22) = 7.8 % |
| roadmap2_weakly_unstable | 448 | 0 (0, 0) = 0.0 % | 0 (0, 0) = 0.0 % |
| roadmap2_unstable | 448 | 0 (0, 0) = 0.0 % | 0 (0, 0) = 0.0 % |
| **all** | 3584 | 119 (18, 101) = 3.3 % | 90 (20, 70) = 2.5 % |

Of the flips, 101 of 119 and 70 of 90 are "not regular -> regular": a neighbour flagged by the
drift indicator at the shorter horizon passes at the longer one. They sit where the share is in
transition: Lagrange inside at rho = 0.01 (14 of 16), Lagrange just outside at every rho up to
0.01, the stable development orbit at rho = 1e-3 (20 flips of 64, both directions) and 3e-3.
Controls with share 0 everywhere have no flips.

Longer runs in the cells where the share was still moving, same neighbours, N = 8000, horizons
2000, 4000, 8000 (`08_longer.py`; the two Lagrange controls and the stable development orbit):

| control | rho | n | share N = 2000 | N = 4000 | N = 8000 | flips 2000 -> 4000 (reg->not, not->reg) | flips 4000 -> 8000 | differs from ladder label at 2000 |
|---|---|---|---|---|---|---|---|---|
| lagrange_inside | 0.003 | 64 | 1.00 | 1.00 | 1.00 | 0 (0, 0) | 0 (0, 0) | 0 of 64 |
| lagrange_inside | 0.01 | 64 | 0.58 | 0.59 | 0.64 | 1 (0, 1) | 3 (0, 3) | 0 of 64 |
| lagrange_inside | 0.03 | 64 | 0.06 | 0.11 | 0.14 | 3 (0, 3) | 2 (0, 2) | 0 of 64 |
| lagrange_just_outside | 0.0001 | 64 | 0.81 | 0.84 | 0.88 | 4 (1, 3) | 4 (1, 3) | 0 of 64 |
| lagrange_just_outside | 0.0003 | 64 | 0.86 | 0.91 | 0.94 | 3 (0, 3) | 4 (1, 3) | 0 of 64 |
| lagrange_just_outside | 0.001 | 64 | 0.70 | 0.86 | 0.91 | 10 (0, 10) | 3 (0, 3) | 0 of 64 |
| lagrange_just_outside | 0.003 | 64 | 0.34 | 0.45 | 0.59 | 7 (0, 7) | 9 (0, 9) | 0 of 64 |
| roadmap2_stable | 0.0003 | 64 | 0.91 | 0.94 | 0.98 | 2 (0, 2) | 5 (1, 4) | 0 of 64 |
| roadmap2_stable | 0.001 | 64 | 0.56 | 0.59 | 0.91 | 18 (8, 10) | 20 (0, 20) | 0 of 64 |

The horizon-2000 labels of these runs equal the ladder labels for all neighbours, which checks
that horizons are true prefixes and that runs are reproducible. The shares in these cells keep
rising up to N = 8000: 0.70, 0.86, 0.91 for Lagrange just outside the Routh range at rho = 1e-3,
and 0.56, 0.59, 0.91 for the stable development orbit at rho = 1e-3, where 20 neighbours pass from
flagged to regular between N = 4000 and 8000. Of the flips, 39 of 48 (2000 to 4000) and 47 of 50
(4000 to 8000) are from flagged to regular. These nine cells were chosen because they were
moving; they are the worst case, not a sample of all cells.

### 6.5 Flips under other arithmetic (same neighbours, `05_recheck.py`)

| check | horizon | n matched | flips (ladder regular -> re-run not, the reverse) | any label change |
|---|---|---|---|---|
| tolerance 1e-15 (double) | 500 | 448 | 0 (0, 0) | 55 |
| tolerance 1e-15 (double) | 1000 | 448 | 0 (0, 0) | 63 |
| tolerance 1e-15 (double) | 2000 | 448 | 0 (0, 0) | 59 |
| other tangent vector (MEGNO flag only) | 500 | 224 | 0 (0, 0) | 23 |
| other tangent vector (MEGNO flag only) | 1000 | 224 | 0 (0, 0) | 21 |
| other tangent vector (MEGNO flag only) | 2000 | 224 | 0 (0, 0) | 18 |
| 113-bit, tolerance 1e-30 | 500 | 40 | 0 (0, 0) | 3 |
| 113-bit, tolerance 1e-30 | 1000 | 24 | 0 (0, 0) | 1 |

"Any label change" counts changes among the non-regular labels too (for example escape against
close approach), which is expected for chaotic trajectories. No neighbour changed between regular
and not regular in any of the three checks. In 113-bit arithmetic with tolerance 1e-30, started
from the same double-precision states (40 neighbours: 12 and 12 of the two Lagrange controls at
N = 1000, 8 of the figure-eight and 8 of the stable development orbit at N = 500), drift and MEGNO
of the neighbours alive agree with the double-precision values to better than 1 %. Three labels
changed among stop types at N = 500 (escape against close approach, all on the stable development
orbit at rho = 3e-3) and one at N = 1000 (a close approach at period 976 in double precision that
does not occur in 113 bits). The Euler control was not re-run in 113 bits (cost).

Worst relative energy error over each control's 448 ladder runs: 2.6e-12 (figure-eight), 6.2e-14
and 4.8e-13 (Lagrange inside, just outside), 2.4e-12 (stable development orbit), 1.0e-10 to
1.6e-9 for the four controls whose neighbours go through chaotic scattering (`summary.json`).

### 6.6 Indicator values, and how far regular neighbours move

Neighbours alive at N = 2000 (five controls; all eight in `tables.md`):

| control | rho | alive | drift median | drift max | MEGNO median | MEGNO max | excursion / rho median | max energy error |
|---|---|---|---|---|---|---|---|---|
| figure8 | 0.0001 | 64 | 8.0e-13 | 3.0e-11 | 0.00 | 0.00 | 6.17 | 9.7e-14 |
| figure8 | 0.0003 | 64 | 3.8e-12 | 9.3e-11 | 0.00 | 0.04 | 5.93 | 9.7e-14 |
| figure8 | 0.001 | 64 | 1.5e-11 | 1.5e-09 | 0.05 | 0.93 | 6.41 | 1.2e-13 |
| figure8 | 0.003 | 63 | 6.5e-11 | 3.6e-09 | 0.89 | 2.03 | 6.4 | 9.8e-14 |
| figure8 | 0.01 | 21 | 8.0e-11 | 2.2e-09 | 1.50 | 2.00 | 4.4 | 7.4e-14 |
| figure8 | 0.03 | 1 | 2.1e-10 | 2.1e-10 | 1.95 | 1.95 | 4.22 | 3.8e-14 |
| figure8 | 0.1 | 3 | 5.3e-11 | 7.2e-09 | 1.85 | 2.09 | 4.45 | 7.1e-14 |
| lagrange_inside | 0.0001 | 64 | 4.5e-12 | 6.7e-12 | 0.00 | 0.01 | 295 | 3.8e-14 |
| lagrange_inside | 0.0003 | 64 | 4.4e-12 | 6.8e-12 | 0.00 | 0.02 | 264 | 4.1e-14 |
| lagrange_inside | 0.001 | 64 | 7.1e-12 | 1.8e-11 | 0.01 | 0.24 | 234 | 4.3e-14 |
| lagrange_inside | 0.003 | 64 | 1.8e-11 | 7.1e-11 | 0.47 | 1.32 | 267 | 4.1e-14 |
| lagrange_inside | 0.01 | 45 | 4.5e-09 | 4.2e-04 | 1.48 | 2.60 | 248 | 4.6e-14 |
| lagrange_inside | 0.03 | 12 | 2.1e-07 | 4.6e-01 | 1.70 | 50.35 | 134 | 3.9e-14 |
| lagrange_inside | 0.1 | 7 | 3.9e-05 | 3.4e-01 | 1.94 | 195.21 | 78.5 | 6.2e-14 |
| lagrange_just_outside | 0.0001 | 64 | 1.8e-09 | 2.2e-05 | 1.92 | 2.18 | 6.42e+03 | 3.7e-14 |
| lagrange_just_outside | 0.0003 | 64 | 6.0e-10 | 1.1e-05 | 1.91 | 2.00 | 2.22e+03 | 3.3e-14 |
| lagrange_just_outside | 0.001 | 64 | 2.2e-09 | 6.6e-05 | 1.94 | 2.00 | 874 | 3.8e-14 |
| lagrange_just_outside | 0.003 | 54 | 4.7e-07 | 4.1e-03 | 1.93 | 21.73 | 394 | 3.7e-14 |
| lagrange_just_outside | 0.01 | 16 | 5.1e-06 | 3.1e-03 | 2.12 | 20.39 | 136 | 3.8e-14 |
| lagrange_just_outside | 0.03 | 2 | 2.1e-01 | 4.2e-01 | 41.41 | 81.54 | 6.56e+04 | 1.3e-13 |
| lagrange_just_outside | 0.1 | 0 | - | - | - | - | - | - |
| roadmap2_stable | 0.0001 | 64 | 2.6e-11 | 1.7e-08 | 0.94 | 1.82 | 15.6 | 1.5e-13 |
| roadmap2_stable | 0.0003 | 64 | 1.7e-09 | 4.0e-07 | 1.49 | 1.99 | 13.4 | 1.3e-13 |
| roadmap2_stable | 0.001 | 61 | 7.3e-08 | 4.3e-06 | 1.79 | 11.97 | 14.6 | 1.5e-13 |
| roadmap2_stable | 0.003 | 24 | 1.2e-07 | 4.1e-06 | 1.67 | 4.66 | 8.27 | 1.9e-13 |
| roadmap2_stable | 0.01 | 0 | - | - | - | - | - | - |
| roadmap2_stable | 0.03 | 0 | - | - | - | - | - | - |
| roadmap2_stable | 0.1 | 0 | - | - | - | - | - | - |
| roadmap2_weakly_unstable | 0.0001 | 5 | 1.4e-06 | 2.6e-05 | 2.41 | 9.51 | 441 | 4.4e-14 |
| roadmap2_weakly_unstable | 0.0003 | 9 | 1.1e-05 | 1.8e-03 | 5.32 | 33.42 | 153 | 4.0e-12 |
| roadmap2_weakly_unstable | 0.001 | 1 | 7.8e-05 | 7.8e-05 | 33.39 | 33.39 | 162 | 3.9e-14 |
| roadmap2_weakly_unstable | 0.003 | 0 | - | - | - | - | - | - |
| roadmap2_weakly_unstable | 0.01 | 1 | 1.2e-01 | 1.2e-01 | 19.47 | 19.47 | 1.08e+05 | 5.5e-12 |
| roadmap2_weakly_unstable | 0.03 | 0 | - | - | - | - | - | - |
| roadmap2_weakly_unstable | 0.1 | 0 | - | - | - | - | - | - |

"Excursion" is the largest distance of (r12, r13, r23)/ell from the closed curve the reference
orbit traces in that space. Its ratio to rho is 4 to 6 for the figure-eight, 8 to 16 for the
stable development orbit, about 250 for the Lagrange orbit with small masses (the mass weighting
of the norm), and 400 to 6,400 for the Lagrange orbit just outside the Routh range.

Regular and confined share at N = 2000 (regular, and excursion at most 10 times that of the first period; median and largest amplification among the regular neighbours in brackets):

| control | rho = 0.0001 | rho = 0.0003 | rho = 0.001 | rho = 0.003 | rho = 0.01 | rho = 0.03 | rho = 0.1 |
|---|---|---|---|---|---|---|---|
| figure8 | 1.00 (amp. med 1.18, max 1.65) | 1.00 (amp. med 1.15, max 1.73) | 1.00 (amp. med 1.16, max 1.55) | 0.98 (amp. med 1.18, max 1.97) | 0.33 (amp. med 1.2, max 1.55) | 0.02 (amp. med 1.13, max 1.13) | 0.05 (amp. med 1.12, max 1.17) |
| lagrange_inside | 1.00 (amp. med 1.03, max 1.19) | 1.00 (amp. med 1.03, max 1.44) | 1.00 (amp. med 1.04, max 1.42) | 1.00 (amp. med 1.04, max 1.42) | 0.58 (amp. med 1.11, max 1.31) | 0.06 (amp. med 1.22, max 1.26) | 0.02 (amp. med 1.03, max 1.03) |
| lagrange_just_outside | 0.00 (amp. med 78.5, max 461) | 0.00 (amp. med 27.6, max 260) | 0.36 (amp. med 9.94, max 41.8) | 0.25 (amp. med 7.63, max 24.6) | 0.08 (amp. med 6.77, max 9.86) | 0.00 | 0.00 |
| lagrange_far_outside | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| euler | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| roadmap2_stable | 1.00 (amp. med 1.47, max 3.6) | 0.91 (amp. med 1.56, max 3.58) | 0.56 (amp. med 1.69, max 5.03) | 0.17 (amp. med 1.41, max 2.2) | 0.00 | 0.00 | 0.00 |
| roadmap2_weakly_unstable | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |
| roadmap2_unstable | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 |

## 7. What the controls show about the tool

### 7.1 Both outcomes, and the fall with rho

Figure-eight: 1.00 up to rho = 1e-3, 0.98 at 3e-3, 0.33 at 1e-2, 0.02 to 0.05 beyond; every
non-regular neighbour ends in a close approach. Lagrange inside the Routh range: 1.00 up to 3e-3,
0.58 at 1e-2, 0.06 at 3e-2. Stable development orbit: 1.00 at 1e-4, 0.91 at 3e-4, 0.56 at 1e-3,
0.17 at 3e-3, 0 beyond. Euler, Lagrange far outside, both unstable development orbits: 0 of 448
each. The weakly unstable development orbit (margin -0.0032; one multiplier 1.058 per period
[read]) is separated from the stable one at every rho, including rho = 1e-4 where 59 of 64
neighbours escape or have a close approach and the other 5 are flagged.

### 7.2 A linearly unstable orbit whose neighbours look regular

Lagrange just outside the Routh range (beta = 1.006): share 0.81, 0.86, 0.70 at rho = 1e-4, 3e-4,
1e-3 for N = 2000, rising with N (section 6.4). These neighbours do not stay near the orbit: their
shape excursion grows to 10 to 80 times that of the first period (medians at rho = 1e-3 to 1e-4;
the motion settles at an excursion of 0.6 to 0.9 ell whatever rho is), with MEGNO 1.9 and a drift that keeps falling as
N grows. So the tool's "regular" means "the neighbour's own motion looks quasi-periodic", not "the
neighbour stays near the orbit". Here O1 (linearly unstable, growth 0.17 per period) and O3
(share 0.8 to 0.9) disagree on an orbit where both are measured with a wide margin. A plausible reading,
recalled and not checked in a source, is that just past the Routh value the unstable orbit is
surrounded by invariant tori of finite size.

The stored excursion lets a campaign count such neighbours apart. With the optional label
`departed` (regular by both indicators, excursion more than 10 times that of the first period;
`thresholds["amplification"] = 10`) the share of this control is 0.00, 0.00, 0.36, 0.25 at
rho = 1e-4 to 3e-3 and the shares of the figure-eight, Lagrange inside and the stable development
orbit are unchanged (largest amplification among their regular neighbours: 2.0, 1.4, 5.0). The
factor 10 was chosen after seeing these controls. It is not part of the frozen thresholds; it is
a proposal, and the margin between 5.0 and the smallest unstable-case medians (7 to 10 at
rho >= 1e-3) is thin.

### 7.3 Where the frozen drift threshold decides the answer

For the stable development orbit at rho = 1e-3 the drift of the 61 neighbours alive at N = 2000
has median 7e-8 and maximum 4e-6, MEGNO median 1.8. The median drift is 4e-8, 1e-7, 7e-8 at
N = 500, 1000, 2000: it does not fall with N, unlike the figure-eight (factor 15 to 30 per
doubling) and the Lagrange orbit inside the Routh range (factor 13). The synthetic control shows
the frequency routine itself resolves 1e-12 at these lengths, and the result is unchanged at
tolerance 1e-15 (0 flips of 448) and in 113-bit arithmetic (the four neighbours re-run at
rho = 1e-3 have drifts 1.7e-8, 3.5e-6, 1.3e-8, 2.0e-8 at N = 500 in both arithmetics). So the drift is a property of the trajectories: a
slow change of the main frequency at the 1e-7 level over 1,000 periods. Whether these neighbours
are weakly chaotic or regular with a modulation slower than the run is not decided at N = 2000. The N = 8000 runs lean towards the second reading for most of them:
the median drift falls to 4e-8 at N = 4000 and 9e-9 at N = 8000, the median MEGNO goes to 1.93,
and the share rises to 0.91; two or three of the 64 have MEGNO above 3 (the largest value is 12, 22, 43 at the three
horizons), and four have
escaped or had a close approach by N = 8000. So at N = 2000 the frozen drift threshold calls
"chaotic" a group of neighbours that N = 8000 calls regular.

How N = 2000 labels under other drift thresholds compare with the N = 8000 labels at the frozen
thresholds, on the 576 long-run neighbours (the nine moving cells; `tables.md`, last table):

| drift threshold at N = 2000 | regular at both | regular at 2000 only | regular at 8000 only | regular at neither | disagreement |
|---|---|---|---|---|---|
| 1e-8 | 299 | 0 | 148 | 129 | 25.7 % |
| 1e-7 (frozen) | 369 | 4 | 78 | 125 | 14.2 % |
| 3e-7 | 404 | 8 | 43 | 121 | 8.9 % |
| 1e-6 | 419 | 10 | 28 | 119 | 6.6 % |
| 3e-6 | 436 | 17 | 11 | 112 | 4.9 % |
| none (MEGNO only) | 447 | 32 | 0 | 97 | 5.6 % |

A looser drift threshold at N = 2000 would agree better with N = 8000 on these cells. The
threshold was not changed: it was fixed by the rule of section 4, the N = 8000 labels are not
the truth either, and these cells were selected after the fact. The numbers are here so that
the protocol can choose with them in view.

### 7.4 What N buys

Overall flip rate 3.3 % from 500 to 1000 and 2.5 % from 1000 to 2000 (3,584 neighbours), all in
transition cells. For the figure-eight, 0.2 % from 1000 to 2000. For the Lagrange controls and
the stable development orbit the share in the transition cells still rises at N = 8000. No
horizon tried here makes the shares in the transition zone independent of N. Cells with share 0
at N = 2000 stayed at 0 from N = 500 on, and cells with share 1 stayed at 1 from N = 1000 on.
The regular radius of the stable development orbit is 3e-4 at N = 2000; at N = 8000 the two cells
re-run give 0.98 at 3e-4 and 0.91 at 1e-3, so it would be 1e-3 if the 1e-4 cell (1.00 at
N = 2000, not re-run) holds.

## 8. Synthetic control of the frequency routine (`01_naff_synthetic.py`, `naff_synthetic.json`)

| test | result |
|---|---|
| one real line, 512 to 65,536 samples | error 3.9e-9 at 512, 2.3e-10 at 1,024, 1.6e-13 at 4,096, below 3e-15 from 16,384; log-log slope -4.3 over the first five sizes (Hann window: -4 expected, note 03 target 15) |
| nine lines from three base frequencies, amplitudes 1 to 0.001, 16,000 samples | relative frequency error at most 8.5e-10 for eight lines and 4.4e-7 for the 0.01-amplitude line nearest to zero frequency; amplitude error at most 2e-10 relative |
| two lines, amplitude ratio 0.1, leading line alone (no cleaning) | relative error 5.9e-5, 1.3e-5, 1.3e-6, 7.8e-8 at separations of 1, 2, 4, 10 bins |
| known linear frequency change D over 1,000 periods | indicator returns D/2 for D from 1e-9 to 1e-4 (to the three digits printed) |
| frequency random walk of size sigma | median indicator 0.3 to 0.5 sigma for sigma = 1e-8, 1e-6, 1e-4 |
| stationary signal shaped like a figure-eight neighbour (harmonics 2 and 4, sidebands at 0.0084 and 0.298 cycles per period of amplitude a) | see below |

Largest indicator value over 24 random phases (8 at N = 4000) for the stationary signal (it should be 0), tool
default (five lines, leading line cleaned) and, in brackets, the leading line alone:

| N periods | a = 1e-4 | a = 1e-2 | a = 0.1 |
|---|---|---|---|
| 250 | 1.3e-7 (1.8e-7) | 1.2e-5 (1.8e-5) | 1.3e-4 (1.8e-4) |
| 500 | 7.3e-9 (2.4e-8) | 4.8e-7 (2.6e-6) | 6.5e-6 (2.6e-5) |
| 1000 | 3.7e-12 (2.1e-9) | 3.5e-10 (2.1e-7) | 3.3e-9 (2.1e-6) |
| 2000 | 5.0e-14 (5.5e-11) | 5.5e-12 (6.3e-9) | 5.2e-11 (6.0e-8) |
| 4000 | 4.4e-16 (9.1e-12) | 7.6e-15 (9.4e-10) | 7.7e-14 (7.9e-9) |

So a regular neighbour with a slow modulation is flagged falsely when the half window holds fewer
than about four periods of that modulation (N = 500 here), and the cleaning step gains three
orders of magnitude once it holds four. Rule of thumb for the horizon: N >= 8 / (slowest
stability angle in turns per period) when that angle is known.

## 9. Bugs found while building, and what the tests cover

- First level-set projection used gradients at the base point; on relative equilibria it left a
  residual of order rho^2 off the level. Replaced by alternating projections with gradients at the
  current point; residual now below 1e-14 everywhere.
- First escape rule tested every body against the other two; a member of a close pair then
  "escapes" from the pair made of its partner and a distant third body. Now only the body outside
  the closest pair is tested (test `test_escape_rule`).
- Newton refinement of a spectral peak bisected away from a converged root; fixed.
- With more lines than the signal holds, spurious lines beside the leading one spoiled the
  cleaning; the leading line is now cleaned after every extracted line.
- A leading "line" at zero frequency (trend-dominated chaotic signal) raised a division by zero;
  it is now recorded as drift 1 (51 runs of the first pass were re-run).
- Tests (23, 5 s): frequency routine on synthetic signals; MEGNO limits 0, 2 and sigma t / 2;
  gradients against finite differences; symmetry directions tangent to the level; dimension counts
  in the plane and in space; scale-free norm; neighbour on the level at norm rho; isotropy of the
  directions; determinism; escape rule; excursion; Wilson interval; labels, shares, radius, flips;
  end to end on the figure-eight (regular at 1e-4, close approach at 0.3), Euler (not regular),
  Lagrange (the lines found are the two Routh frequencies and 1, to 2e-4); multiprecision path.

## 10. Cost model (`07_cost.py`, `cost_model.json`)

CPU per orbit = n_rho x n_neighbours x [ f_alive x N x (steps per period) x k_step
+ S x (sum of horizons) x k_sample ].

| quantity | value measured here | from |
|---|---|---|
| k_step | 6.0 microseconds per integrator step (planar, 24 equations, three events, output 32 times per period) | mean over the four non-rigid controls (5.8 to 6.1) |
| k_sample | 4.9 microseconds per stored sample and horizon (three signals, five lines, both halves, MEGNO, excursion) | median over the eight controls (3.3 to 4.2 for the four with most neighbours alive) |
| steps per period, neighbours alive to the end | 88 (figure-eight, reference orbit 76), 141 (stable development orbit, reference 124), 12 to 13 (Lagrange, reference 6) | `per_control` |
| f_alive (mean fraction of N integrated) | 0.63 figure-eight, 0.50 stable development orbit, 0.14 and 0.03 unstable development orbits | `per_control` |
| CPU per neighbour alive to N = 2000, three horizons | 1.4 s figure-eight, 2.0 s development orbits, 0.7 s Lagrange | `per_control` |

Steps per period against scale-free period, 60 seeded random orbits per development subset
(one period of plain integration each):

| subset | T* (min, median, max) | steps per period (median, 90 %, max) | S suggested | predicted CPU per orbit, 5 rho x 32 neighbours, N = 2000 periods, all alive (median, max) | same with N = 1000 / T* periods (median, max) |
|---|---|---|---|---|---|
| liliao_large/roadmap_case1 | 0.35, 0.53, 0.64 | 84, 87, 88 | 32 or 64 | 302 s, 313 s | 275 s, 344 s |
| liliao_large/roadmap_case2 | 0.07, 0.26, 0.53 | 127, 148, 168 | 32 (58 of 60) | 317 s, 470 s | 614 s, 3,343 s |
| liliao_planar/equal695 | 3.1, 17.5, 38.0 | 6,128, 15,524, 23,050 | 512 (51 of 60) | 12,900 s, 45,200 s | 644 s, 2,258 s |
| hristov/fig8sat821 | 3.0, 14.8, 36.1 | 2,055, 3,687, 5,007 | 512 (47 of 60) | 5,100 s, 10,700 s | 256 s, 537 s |

Steps per period are roughly proportional to T*: a least-squares line through the origin gives
333 steps per unit T*, with measured-over-fitted ratios from 0.39 to 2.5 (5th to 95th percentile).
Use the measured steps of each orbit (one period, milliseconds), not the line.

Reading: for the two mass families (T* below 0.65, 80 to 170 steps per period) 500 orbits at the
recommended set cost at most about 44 CPU hours if every neighbour lived to the end, and less in
practice (unstable orbits cost a few percent of that). For catalogues of long orbits a horizon of
2,000 periods costs hours per orbit; a horizon fixed in scale-free time is the affordable choice
and is also the like-for-like one. That choice is the protocol's, not this experiment's.

## 11. Recommended frozen parameter set for a campaign of 200 to 500 orbits

| item | value | why |
|---|---|---|
| norm, normal space, draw | as in section 3; `phase_mode = "uniform"`, `base_seed = 20261224` | scale-free; trivial directions removed; on the level |
| rho ladder | 1e-4, 3e-4, 1e-3, 3e-3, 1e-2 for the mass families; add 3e-5 if most stable orbits fail at 1e-4 in a 20-orbit pilot | the stable control with the largest margin of the family has radius 3e-4; nothing survives 1e-2 |
| neighbours per rho | 32 (Wilson 95 % half-width at most 0.17); 64 where a single cell is quoted | cost |
| N | 2000 periods, horizons 1000 and 2000, label at 2000, as the base; decide between this, a looser drift threshold, and N = 8000 by the pilot below | flip rate 2.5 % from 1000 to 2000 over all cells, but the transition cells of three controls move up to N = 8000 (6.4, 7.3); N = 500 fails on slow modes |
| integrator | heyoka, double precision, tolerance 1e-18, chunk 4 periods, S from `prepare_orbit` | energy error below 3e-12 on regular runs |
| stops | close approach 0.01 d_min; escape 10 r_max with positive two-body energy; step limit 400 | section 3 |
| indicators | five lines, two cleaning passes, tracking window 2 bins; one tangent vector | section 8 |
| thresholds | drift 1e-7, MEGNO 3.0, energy 1e-9 | section 4 |
| summaries | share per rho with Wilson interval; regular radius at 0.9; rho_50; mean share over the ladder | rho_50 or the mean share is the graded quantity for H-graded: the ladder radius takes few values |
| checks | every neighbour with k < 4 re-run at tolerance 1e-15; N-doubling flips from the stored horizons; 113-bit re-run at N = 500 for 4 neighbours at 2 rho on 2 % of the orbits | section 6 |

Pilot before the freeze (proposed, not run): 20 linearly stable and 10 linearly unstable orbits
of the development families, this parameter set with N = 8000 and horizons 2000, 4000, 8000.
Predicted cost 30 x 160 x about 9 s = 12 CPU hours at most. Fix N and the drift threshold by a
rule written before the pilot, for example the cheapest setting whose rho_50 ranking of the 20
stable orbits has rank correlation at least 0.9 with the N = 8000 ranking. One stable development
orbit, as here, cannot show whether the ranking is preserved.

Three decisions this experiment cannot make and the protocol should:

1. Whether O3 counts a neighbour that looks regular but has left the orbit (section 7.2). The
   optional `departed` label with amplification 10 is ready; its factor needs a control set chosen
   for that purpose.
2. Horizon in periods or in scale-free time for catalogues that mix short and long orbits
   (section 10).
3. How to quote cells where the drift threshold decides (section 7.3): report the share at the
   frozen threshold together with the shares at one decade either side, and treat the regular
   radius as known to one ladder step.

### Reporting template (one block per orbit)

```
orbit id, tier, masses, T, T*, closure error of the catalogue state
outcome name: "share regular for N = 2000 periods at distance rho"
norm: mass-weighted scale-free norm of rfi.neighbourhood; ell, u, d_min, r_max
draw: n per rho, uniform phase, uniform direction in the reduced normal space (dimension),
      on the orbit's energy and angular-momentum level (largest level residual),
      trivial directions removed (largest overlap), seed
per rho:  n | regular | chaotic | escape | close | steplimit | unreliable | share [Wilson 95 %]
          | flagged by both / drift only / MEGNO only | median amplification of regular neighbours
summaries: regular radius (level 0.9), rho_50, mean share
N-doubling: flips 1000 -> 2000 (regular->not, not->regular), per rho
integrator: heyoka version, double, tolerance 1e-18; worst relative energy error
re-runs: tolerance 1e-15, n matched, flips; 113-bit, n matched, flips (or "not run")
thresholds: drift, MEGNO, energy; file and SHA-256 of thresholds.json; shares at drift x 0.1 and x 10
perturbation class: in-plane only | full
```

`rfi.neighbourhood.share_table`, `regular_radius`, `flip_rate` and `paired_flip_rate` produce
these fields from the stored runs; `06_analyse.py` is a worked example.

## 12. Limits and things not verified

- Finite time, finite rho, finite sample: every share is "regular for N periods at distance rho".
  Slow chaos and sticky motion pass as regular; slow regular modulation fails as chaotic.
- Thresholds come from two orbits at small rho. Where they decide the answer is stated (7.3).
- Planar orbits, in-plane neighbours only. No three-dimensional run.
- One tangent vector per neighbour. The second-vector check covers 224 neighbours.
- The draw at relative equilibria is not uniform on the level cone; at rho >= 0.03 the level
  correction distorts the draw on ordinary orbits too.
- The close-approach stop (0.01 d_min) removes neighbours that might survive a close passage.
  For the figure-eight it accounts for every non-regular neighbour; its effect on the share was
  not measured by varying the factor.
- The escape factor, the close factor, S, the chunk length and the number of lines were not
  varied.
- Time reversal was not tested.
- CPU figures were taken on a heavily loaded machine.
- The step-limit stop never fired, so it is untested on real runs.
- The comparison with Simo's region (6.3) is an order-of-magnitude conversion, not a reproduction.
- Multiprecision re-runs cover 40 neighbours of four controls. `log_05_recheck_mp.txt` ends with a
  broken-pipe traceback from a worker of a cancelled first attempt (the one that included Euler);
  the 40 stored results are complete.
- The long runs cover nine cells chosen because their share was moving.

## 13. Files

| file | content |
|---|---|
| `src/rfi/neighbourhood.py` | the tool |
| `tests/test_neighbourhood.py` | 23 fast tests |
| `experiments/050_o3_dev/common.py` | constants: ladder, workers, calibration sets, paths |
| `experiments/050_o3_dev/01..08_*.py` | scripts of section 2 |
| `results/050_o3_dev/runs.jsonl` | one line per ladder neighbour (3,584): draw data, status, stop time, energy error, per-horizon indicators, lines found, excursion, CPU time |
| `results/050_o3_dev/runs_long.jsonl` | N = 8000 runs |
| `results/050_o3_dev/recheck_tol.jsonl`, `recheck_tangent.jsonl`, `recheck_mp.jsonl` | re-run subsets |
| `results/050_o3_dev/controls.json` | prepared control orbits and what was read about them |
| `results/050_o3_dev/calibration.json`, `thresholds.json` | calibration distributions; frozen thresholds and rule |
| `results/050_o3_dev/tables.md`, `summary.json`, `share_table.csv` | all tables; machine-readable summary |
| `results/050_o3_dev/fig_share.png`, `fig_outcomes.png`, `fig_indicators.png` | figures |
| `results/050_o3_dev/naff_synthetic.json` | synthetic control |
| `results/050_o3_dev/cost_model.json` | cost constants, catalogue samples, predictions |
| `results/050_o3_dev/log_*.txt` | console logs of the runs |
