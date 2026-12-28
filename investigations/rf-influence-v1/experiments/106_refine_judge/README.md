# Experiment 106: adversarial judge of the three refinement attempts (DEVELOPMENT PHASE, EXPLORATORY)

Written 25 December 2026. Units: G = 1. Iteration round 3 of 4. Paths are relative to the campaign
folder `investigations/rf-influence-v1`. Code: `experiments/106_refine_judge/`. Results:
`results/106_refine_judge/`.

**Status of everything in this folder: development-phase, exploratory.** Nothing here is a test and
nothing is frozen. Every orbit used was measured before and its outcome was known. Every score is
an expectation for a later test on orbits not used here. The intervals treat the orbits of a set as
independent; they are not (mass grids; 97 of the 101 orbits of R2b are one family), so every
interval is too narrow by an unknown amount. No claim of originality is made and nothing is
rigorous (double precision, no interval arithmetic).

## 1. Purpose and result in brief

Three independent attempts (experiments `105_refine_geometry`, `105_refine_widths`,
`105_refine_empirical`) each proposed a replacement for the campaign's size estimate rho_S2. This
experiment recomputes their headline numbers with scoring code written from the definitions,
attacks each candidate, and says what the frozen test of round 3 should register.

1. **The attempts' numbers are reproduced.** The judge's own implementations give the attempts'
   candidate radii for every development orbit (largest relative difference 6.0e-15 for the
   geometry candidate on 401 orbits, 8.7e-7 for the widths candidate on 441, 2.2e-16 for the
   empirical candidate on 441; `predictions_check.json`). Of 309 reported scores compared, 285
   agree to 5e-4. The 24 that differ are differences of convention, none of substance (section 6.2).
2. **All three candidates transfer better than rho_S2; the ranking is the same under every
   reading tried.** Spread across the five transfer sets of the per-set median of
   x = log10(measured / predicted): rho_S2 0.151, rho_self (empirical) 0.131, rho_cov (widths)
   0.094, rho_geo (geometry) 0.057. The order does not change with the label or when tuned numbers
   are tuned without the scored set. With any one set dropped rho_geo stays first of the four and
   rho_S2 last (tied with rho_self when R3 is dropped); rho_self passes rho_cov when R2b is dropped
   (sections 6.1, 7).
3. **Recommended primary: rho_geo.** Against rho_S2, paired over orbits: spread of set medians
   -0.095 [-0.160, -0.036], pooled half width -0.132 [-0.175, -0.084], share of near pairs right
   +0.056 [+0.027, +0.086] pooled over the transfer sets. Per set the near-pair gain is
   +0.047 (opened), -0.062 (R4), +0.049 (pilot2), +0.146 (R3), +0.095 (R2b with at least 20
   turns). The improvement is large enough to register a new candidate, with rho_S2 as the
   registered comparator (section 8).
4. **It is not better everywhere, and three things about it are weak.** On roadmap_case2 (R4) it is
   expected to be worse than rho_S2 (-0.062 [-0.135, +0.010]). On roadmap_case1 (R3) its near-pair
   accuracy (0.885) is that of one radius for every orbit (0.877) and of its own predictions
   shuffled among the orbits (0.846): there it gets the level right and carries no information
   about single orbits. Its three fractions are not pinned by the data (f12 between 0.10 and 0.42,
   f3 between 0.3 and 1.0, f4 between 0.35 and 2.0 depending on the set that tunes them), although
   the scores hardly move with them.
5. **Pass marks** for the three proposed test sets are in section 9.

## 2. Terms

- **Linearly stable / linearly unstable.** Verdict of labeller A (`src/rfi/labels.py`) for
  displacements in the plane. Every orbit scored here is linearly stable with twist status "ok".
- **Neighbour, rung, ladder.** A neighbour is a motion started at distance rho from the orbit in the
  scale-free norm of `src/rfi/neighbourhood.py`. A rung is one measured distance; the ladder is the
  list of rungs of a set.
- **Label v2.** Candidate "c" of `experiments/100_label_repair/label_v2.py`: a neighbour is regular
  when it reaches the horizon, its energy error is at most 1e-9, its MEGNO is at most 3, and its
  excursion is at most 3 times the excursion of the linearised motion. **Bound off**: the same
  without the last condition. **Primary**: the frozen label of opening 1 (excursion at most 10
  times that of the first period).
- **Horizon N.** Number of periods after which a neighbour is read (2,000; in R2b 300 for 99 of 101
  orbits). **Turns**: omega_1 x N, the turns of the slower stability angle within the horizon.
- **rho_50, inside the ladder.** The distance at which the share of regular neighbours first falls
  through 1/2, interpolated in log rho (`results/104_dev_master/dev_orbits.parquet`, column
  `rho50_v2_final`). Inside: code 0 of `rho50_code_v2_final`. A radius below or above the ladder is
  censored and carries a coded value (smallest rung / 3, largest rung x 3).
- **x.** log10(measured rho_50 / predicted radius), for orbits inside the ladder. x > 0: the
  prediction is too strict. **Half width**: half of the 16 % to 84 % range of x.
- **Near pair, near accuracy.** An (orbit, rung) pair with |log10(rung / measured rho_50)| <= 0.5
  (coded value for a censored radius). The rule "regular at rho when rho <= predicted radius" is
  right for the pair when [rung <= predicted radius] equals [share of regular neighbours >= 1/2].
  Near accuracy is the share of near pairs for which it is right.
- **Sets.** `opened`: the 141 linearly stable of the 417 sampled orbits of
  `liliao_large/nonhier135445`. `R4` (48) and `pilot2` (32): `liliao_large/roadmap_case2`. `R3` (48,
  with the extended ladder of experiment 102) and `pilot1` (31, every radius above its ladder; not
  scored): `liliao_large/roadmap_case1`. `R2b` (101): equal-mass orbits of `hristov/stab971`.
  `R2b_t20`: its 38 orbits with at least 20 turns. `R2` (40 records of 25 orbits of R2b at shorter
  horizons) is not scored. **Transfer sets**: opened, R4, pilot2, R3, R2b_t20.
- **Transfer scores.** *sd of medians*: standard deviation (n - 1) of the five per-set medians of
  x. *Range*: largest minus smallest. *Pooled half width*: half of the 16 % to 84 % range of x
  pooled over the five sets with the same total weight per set (the spread about the common
  median). The first three do not change when a candidate is multiplied by a constant.
- **Stability angles omega, Krein signs sigma, twist matrix tau, U = T |H|, kappa_exact, mode
  projections c_j(phi), primitive orbit, K, m**: defined in
  `results/106_refine_judge/frozen_candidates.md` section 1.
- **Candidates** (exact definitions in `frozen_candidates.md`, code in `candidates.py`):

| Name here | Attempt | In words | Tuned numbers |
|---|---|---|---|
| `rho_S2` | reference 1 | sqrt(S2 U / (2 pi kappa_exact)): the smallest single-mode action at which the shifted angles meet a resonance of order at most 4, converted to a distance; c = 1 | 0 |
| `aLb` | reference 2 | 10^(-1.848417) x L^(-1.68), L the median linear transient amplification of experiment 084; the two numbers fitted on the opened family by experiment 101 | 2 |
| `rho_geo` | geometry (`frac_prim`) | the distance at which half of the neighbours of an isotropic draw, each with its own split of action between the two modes, have come the share f of the way (in action) to a resonance line of the primitive orbit; f = 0.25 for orders 1 and 2, 0.5 for order 3, 1 for order 4 | 2 (f12, f3) |
| `rho_cov`, `rho_cov_c` | widths (`cov_centre`; "FM q50" of experiment 101) | the distance at which half of the neighbours have reached the nearest line of some k of order at most 4; `rho_cov_c` is 0.637 times it | 0; 1 |
| `rho_self` | empirical | rho_S2 with the pairs (resonance k, mode j) left out when mode j takes no part in the resonance (k_j = 0) | 0 |
| `rho_geo_K1`, `rho_first_prim` | variants of the geometry candidate | rho_geo with every record treated as one circuit; rho_geo with all fractions equal to 1 | 2; 0 |

## 3. What was read and what was not

- Read: `results/104_dev_master/dev_orbits.parquet`, `dev_share_curves.parquet`; the stored mode
  projections `results/105_refine_geometry/cmodes/` (401 orbits, double precision) and
  `results/105_refine_widths/design/` (441 rows, single precision); `results/105_refine_geometry/primitive.csv`
  (K, m); for comparison the attempts' `candidates.parquet`, `candidates.csv`, `final_orbits.csv`,
  `scores.json`, `final_table.csv`; the READMEs named in the task.
- `RFI_UNSEAL_LOCKBOX` was never set (`j_lib.py` stops if it is). No catalogue was loaded,
  `rfi.catalog` was not imported, no file under `data/*/sealed/` was opened, no sealed subset was
  touched. Of the opened family only the 141 linearly stable sampled orbits of the master table
  occur.
- The test orbits of the coming frozen test were not computed on.
  `results/102_round3_sets/A_candidates.json` and `D_candidates.json` were searched as text for id
  strings; `j_lib.load_orbits` asserts that none of them is among the 441 rows
  (`test_candidates.py::test_no_development_orbit_is_a_test_orbit`). While looking at the files
  the judge printed the first 300 characters of each (the keys `status`, `family`, `n_family`,
  `labels_file`, `n_records`, `seed`, `stream_text` and the start of `exclusion`); no orbit id and
  no outcome is in that text.
- Nothing was integrated: no neighbour, no variational equation. Every number is arithmetic on
  stored quantities. The mode projections and K, m were **not** recomputed (section 10).
- No file outside `experiments/106_refine_judge/` and `results/106_refine_judge/` was written,
  except one appended row of `results/registry.csv`.

## 4. How to run

From the campaign folder, with `PY=.env/bin/python`, `E=experiments/106_refine_judge` and
`PYTHONDONTWRITEBYTECODE=1`. One thread per process. Machine: 14 cores, shared (load average 1.6 to
2.4 when the runs started).

| Order | Command | Workers | Wall time here | Writes (in `results/106_refine_judge/`) |
|---|---|---|---|---|
| 1 | `nice -n 5 $PY $E/j01_predictions.py --workers 4` | 4 | 25 s (91 CPU s) | `predictions.csv`, `predictions_check.json` |
| 2 | `nice -n 5 $PY $E/j02_score.py --boot 2000` | 1 | 12 s | `scores.json`, `scores.md`, `disagreements.csv`, `disagreements.md` |
| 3 | `nice -n 5 $PY $E/j03_attack.py --workers 5 --perms 20` | 5 | 13 min in two runs: 8 min 2 s for the grid of fractions and the other designs (2,308 CPU s), then 5 min 9 s for the other designs again and the permutations (1,431 CPU s); one run from nothing was not timed | `attack.json`, `attack.md`, `geo_grid.npz`, `design_sensitivity.csv`, `perm_cache.npz` |
| 4 | `nice -n 5 $PY $E/j04_passmarks.py --sims 2000 --inner 300` | 1 | 11 s | `paired.json`, `passmarks.json`, `passmarks.md` |
| 5 | `nice -n 5 $PY $E/j05_extra.py` | 1 | 1 s | `extra.json`, `extra.md` |
| test | `$PY -m pytest $E/test_candidates.py -q -p no:cacheprovider` | 1 | 12 s (10 tests pass) | nothing |

Step 3 with `--reuse` reads `geo_grid.npz`, `design_sensitivity.csv` and `perm_cache.npz` if they
exist and then takes 2 s; without the flag it computes everything again. As run here: the grid was
computed in a first run that stopped at an assertion with too tight a tolerance (1e-12 against a
file written with 12 digits); the second run reused the grid and computed the rest. Seeds:
`[20261229, 2]` bootstrap of step 2; `[20261229, 3]` permutations; `[20261229, 4]` and
`[20261229, 5]` paired bootstrap and simulations of step 4; `[20261229, 9]` half splits;
`[20261229, 11..13]` the three other direction designs. Console output of each step:
`j0N_console.log`. Delete `$E/__pycache__` after a run.

## 5. The scoring (`j_lib.py`; written from the task text, not from the attempts' code)

Per set (opened, R4, pilot2, R3, R2b, R2b_t20), label v2 at the final horizon: median, 16 % and
84 % points of x over the orbits inside the ladder (`numpy.percentile`); Spearman rank correlation
of the predicted with the measured radius over all orbits of the set (coded value for a censored
radius), and over the orbits inside the ladder; near accuracy. Across the five transfer sets: sd
and range of the medians; pooled half width with the sets weighted equally (weighted quantiles by
linear interpolation of the cumulated weight); the 68 % point of |x - common median| and of |x|.
Bootstrap: orbits resampled with replacement inside each set, 2,000 replicates, 95 % percentile
intervals; differences between two candidates are taken on the same resamples, tuned numbers held
fixed.

## 6. Results: the recomputed headline table

### 6.1 The table (`scores.md` tables T1 to T4; `scores.json`)

Median x (half width):

| candidate | tuned | opened | R4 | pilot2 | R3 | R2b | R2b_t20 |
|---|---|---|---|---|---|---|---|
| `rho_S2` | 0 | +0.09 (0.23) | +0.01 (0.16) | -0.01 (0.33) | +0.27 (0.20) | +0.85 (1.01) | +0.32 (0.42) |
| `aLb` | 2 | +0.02 (0.27) | -0.30 (0.30) | -0.36 (0.37) | +1.04 (0.13) | -0.30 (1.93) | -1.51 (0.60) |
| `rho_geo` | 2 | -0.02 (0.19) | -0.11 (0.13) | -0.10 (0.21) | -0.01 (0.12) | +0.59 (1.17) | +0.02 (0.31) |
| `rho_cov` | 0 | -0.20 (0.21) | -0.25 (0.13) | -0.25 (0.28) | -0.07 (0.12) | +0.47 (1.10) | -0.06 (0.33) |
| `rho_cov_c` | 1 | -0.00 (0.21) | -0.05 (0.13) | -0.06 (0.28) | +0.12 (0.12) | +0.67 (1.10) | +0.14 (0.33) |
| `rho_self` | 0 | +0.09 (0.22) | +0.01 (0.17) | -0.01 (0.41) | +0.11 (0.08) | +0.81 (1.01) | +0.32 (0.43) |

Orbits inside the ladder: 137 of 141, 48 of 48, 29 of 32, 48 of 48, 95 of 101, 36 of 38.

Spearman rank correlation over all orbits [95 %]:

| candidate | opened | R4 | pilot2 | R3 | R2b | R2b_t20 |
|---|---|---|---|---|---|---|
| `rho_S2` | 0.92 [0.87, 0.95] | 0.93 [0.85, 0.97] | 0.82 [0.58, 0.93] | 0.33 [0.05, 0.57] | 0.41 [0.22, 0.58] | 0.89 [0.78, 0.94] |
| `aLb` | 0.80 [0.70, 0.87] | 0.15 [-0.17, 0.42] | 0.23 [-0.16, 0.57] | 0.35 [0.08, 0.57] | -0.29 [-0.46, -0.10] | 0.37 [0.03, 0.66] |
| `rho_geo` | 0.93 [0.88, 0.96] | 0.94 [0.88, 0.97] | 0.85 [0.61, 0.96] | 0.40 [0.13, 0.64] | 0.30 [0.10, 0.48] | 0.90 [0.81, 0.95] |
| `rho_cov_c` | 0.92 [0.87, 0.95] | 0.94 [0.86, 0.97] | 0.85 [0.62, 0.95] | 0.56 [0.32, 0.75] | 0.34 [0.15, 0.52] | 0.91 [0.82, 0.94] |
| `rho_self` | 0.92 [0.87, 0.95] | 0.93 [0.85, 0.97] | 0.77 [0.53, 0.89] | 0.72 [0.53, 0.84] | 0.41 [0.21, 0.57] | 0.89 [0.77, 0.93] |

Near accuracy [95 %] (near pairs: 278, 96, 61, 130, 196, 74):

| candidate | opened | R4 | pilot2 | R3 | R2b | R2b_t20 | pooled pairs of the 5 transfer sets | mean of the 5 sets |
|---|---|---|---|---|---|---|---|---|
| `rho_S2` | 0.799 [0.757, 0.838] | 0.885 [0.823, 0.938] | 0.770 [0.672, 0.859] | 0.738 [0.701, 0.780] | 0.592 | 0.662 [0.579, 0.747] | 0.781 [0.755, 0.806] | 0.771 |
| `aLb` | 0.795 | 0.740 | 0.672 | 0.623 | 0.566 | 0.541 | 0.710 | 0.674 |
| `rho_geo` | 0.845 [0.806, 0.882] | 0.823 [0.760, 0.885] | 0.820 [0.726, 0.903] | 0.885 [0.829, 0.933] | 0.638 | 0.757 [0.667, 0.847] | 0.837 [0.811, 0.862] | 0.826 |
| `rho_cov` (c = 1) | 0.791 | 0.625 | 0.721 | 0.862 | 0.663 | 0.757 | 0.770 | 0.751 |
| `rho_cov_c` | 0.824 [0.784, 0.863] | 0.885 [0.823, 0.938] | 0.787 [0.695, 0.871] | 0.800 [0.752, 0.852] | 0.622 | 0.716 [0.627, 0.800] | 0.812 [0.785, 0.840] | 0.802 |
| `rho_self` | 0.799 | 0.885 | 0.721 [0.627, 0.820] | 0.892 [0.848, 0.936] | 0.597 | 0.662 | 0.808 [0.782, 0.833] | 0.792 |
| one radius per set, refitted on the set itself | 0.655 | 0.729 | 0.656 | 0.877 | 0.587 | 0.608 | | 0.705 |

Transfer over opened, R4, pilot2, R3, R2b_t20 [95 %]:

| candidate | sd of the 5 medians | range of the 5 medians | pooled half width | pooled 68 % point of abs(x) | sd with all of R2b |
|---|---|---|---|---|---|
| `rho_S2` | 0.151 [0.104, 0.242] | 0.328 [0.237, 0.606] | 0.305 [0.256, 0.363] | 0.298 [0.256, 0.345] | 0.355 |
| `aLb` | 0.916 [0.860, 1.051] | 2.557 [2.390, 2.918] | 1.100 [0.926, 1.199] | 1.024 | 0.591 |
| `rho_geo` | 0.057 [0.033, 0.119] | 0.130 [0.081, 0.306] | 0.173 [0.141, 0.224] | 0.173 [0.151, 0.197] | 0.296 |
| `rho_cov`, `rho_cov_c` | 0.094 [0.065, 0.169] | 0.193 [0.151, 0.437] | 0.225 [0.190, 0.273] | 0.308; 0.213 [0.189, 0.239] | 0.305 |
| `rho_self` | 0.131 [0.088, 0.226] | 0.328 [0.224, 0.623] | 0.272 [0.222, 0.333] | 0.277 [0.234, 0.332] | 0.343 |

With all of R2b in place of R2b_t20 no candidate transfers (sd 0.30 to 0.36).

### 6.2 Disagreements with the attempts' own numbers (`disagreements.md`, `disagreements.csv`)

309 numbers compared, 285 equal to 5e-4, 24 different. All 24 are of four kinds:

1. **Geometry attempt, rank correlations (12 rows).** Its tables give the Spearman rank correlation
   over the orbits inside the ladder only and do not say so; the other two attempts and the judge
   use all orbits with coded values. Over the inside orbits the judge gets the geometry attempt's
   values to 5e-4. Over all orbits they are higher: rho_S2 0.82 against 0.76 on pilot2 and 0.41
   against 0.32 on R2b; rho_geo 0.85 against 0.81 on pilot2 and 0.30 against 0.20 on R2b.
2. **Pooled spreads (10 rows).** Differences of 0.001 to 0.011 from the rule used for a weighted
   quantile (for rho_S2: 68 % point of |x| 0.298 here, 0.309 in the empirical attempt; pooled half
   width 0.305 here, 0.306 widths, 0.310 geometry).
3. **Widths attempt, near accuracy of the opened family with the tuned constant (1 row).** With
   c = 0.637 as declared the judge gets 0.824; the attempt's table (0.820) used the unrounded
   c = 0.636507. One pair of 278 changes with the rounding.
4. **Geometry attempt, pooled half width with the sets weighted equally (1 row, 0.175 against
   0.173).** As kind 2.

Three statements of the attempts' summaries that the recomputation qualifies:

- Geometry: "the pooled half width is 0.168 against 0.263" is the version with orbits weighted
  equally (137 of the 298 pooled orbits are from the family the numbers were tuned on). With sets
  weighted equally it is 0.173 against 0.305. Both are in its tables; the summary quotes the first.
- Widths: "spread across sets 0.19 against 0.33" is the range of the five medians. As a standard
  deviation it is 0.094 against 0.151. The statement that no width-based candidate beats rho_S2
  was not recomputed here (only its recommended candidate was).
- Empirical: confirmed as stated, including the 69 rows on which rho_self differs from rho_S2 and
  the direction of the change per set (`attack.md` section F1: closer to the measured radius for 25
  of 26 changed orbits of R3, 5 of 8 of the opened family, 5 of 5 of R2b; farther for 6 of 7 of
  pilot2 and 2 of 2 of R4).

## 7. Attacks

### 7.1 Tuned numbers and choices made after the outcomes were seen

| candidate | numbers fitted to measured radii | fitted on | choices made with outcomes in view | selected among |
|---|---|---|---|---|
| `rho_S2` | 0 | | order cap 4; sign rule; S2 in place of the registered S4 after opening 1; the conversion kappa_exact among six variants (experiment 101); c = 1 kept after a fitted c was tried | |
| `aLb` | 2 | opened | L was defined after opening 1 (experiment 084); fitted under the label "bound off" | eight baselines of experiment 101 |
| `rho_self` | 0 | | all of rho_S2; the own-action rule, chosen after R3 was seen | 13 one-at-a-time rule changes and a grid of 336 rule combinations; 4,089 fitted forms and a symbolic regression were tried and set aside |
| `rho_cov_c` | 1 (c = 0.637) | opened | share 1/2 (seven shares from 0.10 to 0.50 are stored); nearest lines only; 512 directions | 26 candidates of the widths attempt; the quantity existed before as "FM q50" of experiment 101 |
| `rho_geo` | 2 (f12 = 0.25, f3 = 0.5) | opened | f4 = 1; the grouping of orders into (1, 2), (3), (4); lines on both sides of k . omega; the primitive-orbit rule with its threshold 1e-4; share 1/2; 128 directions on every second phase | about 20 variants, with R3, R4, pilot2 and R2b in view |

Common to every row: label v2 (chosen in experiment 100); R2b restricted to at least 20 turns in
the transfer score (a condition stated by experiment 101 before the attempts); pilot1 and R2 not
scored; the scoring itself was fixed in this round.

### 7.2 Refit check (`attack.md` sections A2 and E; `extra.md` sections X3 and X4)

- **rho_geo, fractions tuned on one set and scored on the others.** The tuned values move a lot
  and the scores little. Tuned on opened, R4, pilot2, R3, R2b_t20 with f4 = 1: f12 = 0.21, 0.15,
  0.12, 0.10, 0.42 and f3 = 0.5, 0.3, 0.5, 0.85, 0.5; the sd of the five medians is 0.050 to 0.085
  and the mean near accuracy 0.780 to 0.833 (declared numbers: 0.057 and 0.826). With f4 free the
  sets choose f4 = 0.7, 0.35, 0.7, 0.35, 2.0.
- **Held out.** Fractions tuned on four sets and scored on the fifth, mean over the five:
  |median x| 0.067, 68 % point of |x| 0.186, near accuracy 0.819. Declared rho_geo: 0.052, 0.195,
  0.826. rho_S2: 0.141, 0.316, 0.771. The held-out version is better than rho_S2 on four sets and
  worse on R4 (near accuracy 0.823 against 0.885).
- **The choice among the geometry attempt's 15 stored variants, repeated without each set.** The
  variant chosen on four sets (`frac_prim` three times, `frac_open` twice), with one constant
  from those four, scored on the fifth: |median x| 0.074, 68 % point 0.180, near accuracy 0.820
  (mean of five). So the selection among variants does not explain the gain over rho_S2.
- **Half splits of the opened family** (200 splits): fractions tuned on one half give, on the
  other half, a near accuracy of 0.841 against 0.797 for rho_S2 (difference +0.044; 5 % to 95 % of
  the splits +0.007 to +0.086).
- **One constant tuned on four sets, scored on the fifth** (the like-for-like check for the other
  candidates), mean |median x| / 68 % point / near accuracy: rho_cov 0.102 / 0.242 / 0.764;
  rho_self 0.099 / 0.278 / 0.760; rho_S2 0.163 / 0.326 / 0.753 (worse than rho_S2 with c = 1:
  a fitted constant does not help it); rho_geo 0.058 / 0.175 / 0.830.
- **As declared, on the four sets other than the opened family** (no number of any candidate was
  tuned there): |median x| / 68 % point / near accuracy: rho_S2 0.153 / 0.340 / 0.764; rho_self
  0.112 / 0.319 / 0.790; rho_cov_c 0.092 / 0.235 / 0.797; rho_geo 0.060 / 0.204 / 0.821.

### 7.3 Permutation check (`attack.md` section C; 20 permutations inside each set)

The twist block (omega, sigma, tau, K, m) of each orbit was exchanged with that of another orbit
of the same set; the conversion block (c_j(phi), w, or kappa_exact) was kept.

| candidate | version | Spearman: opened / R4 / pilot2 / R3 / R2b_t20 | near accuracy: the same sets | mean |
|---|---|---|---|---|
| `rho_S2` | as computed | 0.92 / 0.93 / 0.82 / 0.33 / 0.89 | 0.799 / 0.885 / 0.770 / 0.738 / 0.662 | 0.771 |
| `rho_S2` | twist of another orbit, own conversion | 0.26 / 0.16 / 0.13 / -0.05 / 0.24 | 0.606 / 0.693 / 0.611 / 0.738 / 0.561 | 0.642 |
| `rho_S2` | own twist, conversion of another orbit | 0.83 / 0.89 / 0.82 / 0.28 / 0.77 | 0.709 / 0.858 / 0.713 / 0.742 / 0.628 | 0.730 |
| `rho_S2` | prediction shuffled inside the set | 0.00 / -0.02 / 0.02 / -0.01 / -0.03 | 0.595 / 0.680 / 0.616 / 0.735 / 0.554 | 0.636 |
| `rho_geo` | as computed | 0.93 / 0.94 / 0.85 / 0.40 / 0.90 | 0.845 / 0.823 / 0.820 / 0.885 / 0.757 | 0.826 |
| `rho_geo` | twist of another orbit, own conversion | 0.28 / 0.12 / 0.10 / -0.08 / 0.24 | 0.625 / 0.711 / 0.608 / 0.804 / 0.576 | 0.665 |
| `rho_geo` | own twist, conversion of another orbit | 0.83 / 0.87 / 0.79 / 0.37 / 0.80 | 0.754 / 0.785 / 0.738 / 0.880 / 0.707 | 0.773 |
| `rho_geo` | prediction shuffled inside the set | 0.01 / -0.02 / 0.03 / -0.00 / -0.02 | 0.596 / 0.697 / 0.625 / 0.846 / 0.570 | 0.667 |

(`rho_self` and `rho_cov` are in `attack.md`.) Reading:

- In the opened family, R4, pilot2 and R2b_t20 the score is carried by the twist block: with the
  conversion of another orbit the rank correlation stays at 0.77 to 0.89; with the twist of another
  orbit it falls to 0.10 to 0.28. The conversion adds 0.03 to 0.09 in near accuracy.
- **In R3 nothing orbit-specific is shown for rho_S2 or rho_geo.** Shuffled inside the set, rho_geo
  keeps a near accuracy of 0.846 (as computed 0.885) and rho_S2 0.735 (0.738); one radius for
  every orbit gets 0.877. The gain of rho_geo over rho_S2 on R3 is a gain in level (median x -0.01
  against +0.27), not in ranking. Only rho_self loses clearly when shuffled there (0.892 to 0.801).
- **U carries nothing: it cancels** in rho_S2, rho_self, rho_cov and rho_geo (checked for rho_geo
  to 4.5e-12). **kappa alone** (`attack.md` section D): 1 / sqrt(kappa_exact) has rank correlations
  0.79 / 0.54 / 0.23 / -0.15 / 0.75 and an sd of medians of 0.733; it ranks inside two sets and
  does not set the level. **The twist with the conversion and no resonance at all**,
  1 / sqrt(2 pi kappa_exact max|tau_ij|): rank correlations 0.83 / 0.87 / 0.89 / 0.82 / 0.91, sd of
  medians 0.128, pooled half width 0.243, which is better than rho_S2 (0.151, 0.305) on transfer
  and far better on R3 (0.82 against 0.33). The distance to the nearest resonance alone: 0.24 /
  0.14 / 0.47 / -0.32 / -0.04. So the resonance part of every candidate refines the ranking inside
  the opened family and R4 (0.83 to 0.92, 0.87 to 0.93) and is not what carries the transfer.

### 7.4 Label and dropped sets (`scores.md` tables T6, T7)

- Under label v2, with the bound off and under the frozen primary label the order of the
  candidates is the same for the sd of medians (rho_geo 0.057 / 0.062 / 0.063; rho_cov 0.094 /
  0.096 / 0.104; rho_self 0.131 / 0.134 / 0.145; rho_S2 0.151 / 0.154 / 0.167), for the pooled
  half width and for the mean near accuracy (rho_geo 0.826 / 0.826 / 0.801; rho_cov_c 0.802 /
  0.802 / 0.779; rho_self 0.792 / 0.792 / 0.770; rho_S2 0.771 / 0.771 / 0.750).
- Dropping one transfer set at a time: rho_geo has the smallest sd of the remaining medians in four
  of five cases (0.050 to 0.064); without R2b_t20 the variant with no fraction is ahead (0.044
  against 0.050). rho_S2 is last of the four in four cases; without R3 rho_self and rho_S2 tie at
  0.151. Without R2b_t20, rho_self falls to 0.058: its remaining misfit is R2b alone.
- **Horizon** (`extra.md` sections X1, X2). The restriction of R2b matters for every candidate,
  not for their order: with at least 4, 10, 20, 30, 50 turns required the sd is 0.191, 0.163,
  0.151, 0.148, 0.148 for rho_S2 and 0.124, 0.081, 0.057, 0.095, 0.055 for rho_geo. With 20 turns
  required in every set the medians of rho_geo are -0.02, -0.13, -0.13, -0.09, +0.02 (sd 0.068)
  and those of rho_cov_c +0.00, -0.07, -0.03, +0.05, +0.14 (sd 0.079): the two are then not
  separated, and rho_geo is too generous by about 0.1 dex in three sets. In R3 the misfit of
  rho_S2 sits in the 20 orbits with 4 to 20 turns (median x +0.38; +0.17 for the 26 with more), and
  the gain of rho_self is confined to them (+0.08; +0.15 for the 26 others, where rho_S2 has
  +0.17). The own-action rule is therefore confounded with a short horizon in the one set that
  supports it.

### 7.5 Undefined or infinite predictions; sensitivity to the numerical design

- No candidate is undefined or infinite on any of the 441 development rows
  (`predictions_check.json`). 0 of 441 orbits sit exactly on a line of order at most 4. How each
  can be undefined is listed in `frozen_candidates.md`.
- pilot1 (31 orbits, every measured radius above the ladder top 0.01): rho_S2, rho_self, rho_cov_c
  and rho_geo predict a radius of at least 0.01 for 31 of 31; aLb for 29 of 31 (`extra.md` X5).
- **The cloud candidates depend on the fixed directions in roadmap_case1** (`attack.md` A1,
  `extra.md` X6). With three other sets of 128 directions rho_geo changes by at most 0.036 dex in
  the opened family, 0.019 in R4, 0.016 in R2b, but by up to 0.084 dex in R3 (more than 0.02 dex
  for 26 of 48 orbits) and 0.198 in pilot1. rho_cov on three other sets of 512 directions: up to
  0.139 dex in R3 and 0.233 in pilot1. In that family the levels of the rays cluster, so the
  half-weight point jumps between clusters. The set-level scores hardly move (R3 median x of
  rho_geo -0.012, -0.004, -0.007, +0.004, and -0.003 with 512 directions on all phases; near
  accuracy 0.885 to 0.915), but a single orbit's radius there is uncertain by this amount.

## 8. Decision (development-phase recommendation)

**Primary: `rho_geo`** (`candidates.rho_geo`; exact definition in
`results/106_refine_judge/frozen_candidates.md` section 2).

**Registered comparator: `rho_S2`** with c = 1 and kappa_exact (`candidates.rho_S2`). **Trivial
comparator:** one radius for every orbit, refitted on the test sample. **Reported beside these with
no bar:** `rho_cov_c`, `rho_self`, `aLb`, and three readings of the primary (dense design; every
record as one circuit; no fraction).

Why rho_geo and not the others:

- It has the best transfer scores and the best near accuracy of the four, under each label, with
  any set dropped but one, and with its numbers tuned without the scored set (section 7).
- Against rho_cov_c, the simplest member of the same family (one fraction for every order, nearest
  lines only, no primitive-orbit rule), paired over orbits (`passmarks.md` table P1): near accuracy
  pooled +0.025 [+0.000, +0.050], sd of medians -0.037 [-0.084, +0.003], pooled half width -0.051
  [-0.077, -0.022]. The lead is small and only the last interval excludes zero. rho_cov_c is the
  better of the two on R4 (0.885 against 0.823) and never worse than rho_S2 on any set; rho_geo is
  better on the opened family (0.845 against 0.824) and on R3 (0.885 against 0.800). If the
  coordinator prefers the candidate with the fewest choices, rho_cov_c is the defensible
  alternative; the judge ranks it second.
- Against rho_self: near accuracy pooled +0.030 [+0.000, +0.058], sd of medians -0.074
  [-0.145, -0.019], pooled half width -0.099 [-0.147, -0.054]. rho_self has no tuned number, but
  it equals rho_S2 on 372 of 441 rows, gains only on R3, goes the wrong way on roadmap_case2, and
  its gain on R3 is confined to orbits with fewer than 20 turns (section 7.4).

**Is the improvement over rho_S2 worth a new candidate?** Yes, for the transfer criterion.
rho_geo minus rho_S2, paired bootstrap over orbits, 95 % (`scores.md` table T5):

| quantity | difference |
|---|---|
| sd of the five set medians | -0.095 [-0.160, -0.036] |
| pooled half width | -0.132 [-0.175, -0.084] |
| pooled 68 % point of abs(x) | -0.125 [-0.179, -0.085] |
| near accuracy, pooled pairs of the five transfer sets | +0.056 [+0.027, +0.086] |
| near accuracy, mean of the five sets | +0.055 [+0.021, +0.088] |
| near accuracy, opened | +0.047 [+0.007, +0.087] |
| near accuracy, R4 | -0.062 [-0.135, +0.010] |
| near accuracy, pilot2 | +0.049 [-0.033, +0.131] |
| near accuracy, R3 | +0.146 [+0.070, +0.213] |
| near accuracy, R2b | +0.046 [+0.005, +0.087] |
| near accuracy, R2b_t20 | +0.095 [-0.013, +0.192] |

The pooled spread falls by about two fifths and the medians of the five sets come within a range
of 0.13 dex (rho_S2: 0.33). The near-pair gain is modest and not uniform.

**If rho_S2 were kept as the primary**, the frozen test could honestly claim at most this: inside
the opened family and inside roadmap_case2 (the family on which S2 was developed) the rule beats
one radius for every orbit (simulated near accuracy 0.785 against 0.674 on set A and 0.885
against 0.750 on set C2; `passmarks.md`). On roadmap_case1 it would be expected to be too strict
by a factor 1.9 at the median (x = +0.27) and to lose to one radius for every orbit (0.72 to 0.74
against 0.88 to 0.91). No statement about transfer of the level between families could be made.

**Weakest points of the recommendation.**

1. The form of rho_geo was chosen with all development sets in view. The held-out checks of
   section 7.2 bound how much of its lead this explains (little), but they reuse the same five sets,
   and every test set of round 3 is a family the design has seen.
2. On roadmap_case1 the candidate is supported in level only. Its rank correlation there is 0.40
   [0.13, 0.64], below rho_self (0.72), below the twist-only radius (0.82) and below what the
   coarse radii allow (about 0.75, as estimated by the empirical attempt; not recomputed here).
   The geometry attempt's own check found that a neighbour's line level says nothing about its
   fate in R3 (area under the ROC curve 0.43; not recomputed here).
3. f4 = 1 is the weak number: R4 alone would take 0.35, and rho_geo is 0.11 dex too generous on
   both sets of roadmap_case2.
4. The primitive-orbit rule acts only in roadmap_case1. In R3 it moves the median from +0.06 to
   -0.01, leaves the near accuracy at 0.885 and lowers the rank correlation from 0.55 to 0.40
   (`scores.md`, row `rho_geo_K1`). It is kept because without it the prediction would depend on
   how many circuits of the same orbit a record holds; the data do not ask for it.

## 9. Pass marks for the frozen test (`passmarks.md`, `passmarks.json`)

A fresh sample is simulated by drawing development orbits with replacement, 2,000 times; inside
each simulated sample an inner bootstrap (300) gives the 2.5 % lower bound of a difference. The
20th percentile (80th for a quantity that should be small) over the simulations is the bar that an
effect of the size seen in development meets with probability 0.8. Bars are rounded to the safe
side; the probability of meeting each is given.

- **(i) Set A**, fresh sample of the opened family: 15 + 32 + 96 orbits drawn from the 32 + 32 + 64
  development orbits of margin bands st2, st3, st4; rungs and neighbours as measured (nine rungs,
  32 neighbours, 64 at 1e-4). The band nearest the change of linear stability (st1) has no fresh
  orbit and is not simulated.
- **(ii) Set D**, roadmap_case1: 96 orbits drawn from the 48 of R3. The test ladder (eight rungs
  from 0.01 to 0.56 in quarter decades, 32 neighbours) differs from the measured one, so two
  simulations were run: the stored rungs and shares (16 neighbours), and a model in which each
  drawn orbit keeps its measured radius, the share of regular neighbours at rho is
  1 / (1 + (rho / radius)^4.9) (exponent fitted to the stored shares of R3), 32 neighbours are
  drawn per rung and the radius is read again.
- **(iii) Set C2**, roadmap_case2: 48 or 96 orbits drawn from the 48 of R4; rungs and neighbours as
  measured (nine rungs, 16 neighbours).

Simulated values, 20th percentile / median / 80th percentile:

| statistic | A | D, stored ladder | D, test-ladder model | C2, 48 orbits | C2, 96 orbits |
|---|---|---|---|---|---|
| near accuracy, rho_geo | 0.836 / 0.853 / 0.867 | 0.869 / 0.885 / 0.900 | 0.904 / 0.915 / 0.925 | 0.792 / 0.823 / 0.854 | 0.802 / 0.823 / 0.844 |
| near accuracy, rho_S2 | 0.766 / 0.785 / 0.801 | 0.726 / 0.738 / 0.751 | 0.701 / 0.717 / 0.733 | 0.863 / 0.885 / 0.917 | 0.865 / 0.885 / 0.901 |
| near accuracy, one radius refitted on the sample | 0.661 / 0.674 / 0.689 | 0.859 / 0.877 / 0.893 | 0.898 / 0.909 / 0.920 | 0.729 / 0.750 / 0.771 | 0.729 / 0.740 / 0.755 |
| near accuracy, rho_cov_c | 0.818 / 0.832 / 0.850 | 0.785 / 0.800 / 0.816 | 0.847 / 0.858 / 0.868 | 0.865 / 0.885 / 0.917 | 0.870 / 0.885 / 0.901 |
| near accuracy, rho_self | 0.766 / 0.785 / 0.801 | 0.878 / 0.892 / 0.907 | 0.868 / 0.883 / 0.896 | 0.863 / 0.885 / 0.917 | 0.865 / 0.885 / 0.901 |
| near accuracy, aLb | 0.797 / 0.815 / 0.832 | 0.617 / 0.624 / 0.629 | 0.496 / 0.497 / 0.499 | 0.708 / 0.740 / 0.771 | 0.719 / 0.740 / 0.760 |
| rho_geo minus rho_S2 | +0.049 / +0.067 / +0.087 | +0.124 / +0.147 / +0.169 | +0.179 / +0.198 / +0.218 | -0.094 / -0.062 / -0.031 | -0.083 / -0.062 / -0.042 |
| its 2.5 % lower bound | +0.007 / +0.026 / +0.045 | +0.067 / +0.093 / +0.119 | +0.130 / +0.151 / +0.173 | -0.167 / -0.135 / -0.104 | -0.135 / -0.115 / -0.089 |
| rho_geo minus one radius | +0.158 / +0.178 / +0.197 | -0.008 / +0.008 / +0.023 | -0.005 / +0.005 / +0.016 | +0.042 / +0.073 / +0.104 | +0.057 / +0.083 / +0.104 |
| median x of rho_geo | -0.036 / -0.032 / -0.024 | -0.022 / -0.012 / +0.005 | -0.024 / -0.013 / +0.001 | -0.136 / -0.108 / -0.090 | -0.129 / -0.108 / -0.097 |
| half width of x, rho_geo | 0.128 / 0.164 / 0.192 | 0.114 / 0.125 / 0.135 | 0.116 / 0.124 / 0.134 | 0.104 / 0.123 / 0.144 | 0.115 / 0.125 / 0.139 |
| median x of rho_S2 | +0.100 / +0.109 / +0.122 | +0.239 / +0.275 / +0.305 | +0.234 / +0.267 / +0.311 | -0.017 / +0.009 / +0.052 | -0.004 / +0.009 / +0.045 |
| Spearman of rho_geo | 0.930 / 0.941 / 0.951 | 0.323 / 0.403 / 0.474 | 0.313 / 0.387 / 0.468 | 0.918 / 0.938 / 0.953 | 0.927 / 0.940 / 0.951 |

**Proposed bars** (probability of meeting each in the simulation):

| set | kind of statement | bar | probability |
|---|---|---|---|
| A | in-family | near accuracy of rho_geo at least 0.83 | 0.875 |
| A | in-family, against the registered comparator | near accuracy of rho_geo minus that of rho_S2 at least +0.04, and the 2.5 % bootstrap lower bound of the difference above 0 | 0.899 and 0.872 |
| A | in-family, against the trivial comparator | rho_geo minus one refitted radius at least +0.15, lower bound above 0 | 0.879 and 1.000 |
| A | in-family, level | abs(median x) at most 0.10; half width of x at most 0.20 | 1.000; 0.890 |
| A | | all bars of the set together | 0.708 |
| D | transfer without refitting, level | abs(median x) at most 0.12; half width at most 0.15 | 1.000; 0.98 (both simulations) |
| D | transfer without refitting | near accuracy of rho_geo at least 0.83 | 0.999 (stored ladder), 1.000 (model) |
| D | transfer, against the registered comparator | rho_geo minus rho_S2 at least +0.08, lower bound above 0 | 0.991 and 0.998 (stored), 1.000 (model) |
| D | transfer, against the trivial comparator (non-inferiority) | rho_geo minus one refitted radius at least -0.05 | 1.000 |
| D | | all bars of the set together | 0.975 (stored), 0.980 (model) |
| C2, 48 orbits | transfer without refitting | near accuracy at least 0.78; abs(median x) at most 0.15; half width at most 0.15 | 0.912; 0.992; 0.849 |
| C2, 48 orbits | transfer, against the registered comparator (non-inferiority) | rho_geo minus rho_S2 at least -0.10 | 0.834 |
| C2, 48 orbits | transfer, against the trivial comparator | rho_geo minus one refitted radius at least +0.04 | 0.824 |
| C2, 48 orbits | | all bars of the set together | 0.638 |
| C2, 96 orbits | transfer without refitting | near accuracy at least 0.80; abs(median x) at most 0.14; half width at most 0.14 | 0.833; 0.980; 0.811 |
| C2, 96 orbits | transfer, against the comparators | rho_geo minus rho_S2 at least -0.09; minus one refitted radius at least +0.05 | 0.872; 0.852 |
| C2, 96 orbits | | all bars of the set together | 0.631 |
| A, D, C2 together | transfer of the level | largest abs(median x) of the three sets at most 0.15; range of the three medians at most 0.15 | 0.992; 0.967 |
| A, D, C2 together | against the registered comparator | range of the three medians smaller for rho_geo than for rho_S2; mean over the three sets of (near accuracy of rho_geo minus that of rho_S2) at least +0.04 | 1.000; 0.958 |

rho_S2 against the same marks: it would meet "largest abs(median x) at most 0.15" in 0 of 2,000
simulations and "range at most 0.15" in 0.026 of them; on D its abs(median x) is at most 0.12 in
0 of 2,000; on A its near accuracy reaches 0.83 in 0.018.

Notes for whoever writes the protocol:

- **Which bars decide.** Each bar is met with probability at least 0.8 one at a time; all bars of
  a set together are met with 0.71 (A), 0.98 (D), 0.63 to 0.64 (C2). The protocol should name one
  or two deciding bars per set and report the rest. Proposal: for A the difference to rho_S2 with
  its lower bound; for D abs(median x) and the difference to rho_S2; for C2 the non-inferiority
  bar against rho_S2 and abs(median x); across sets the largest abs(median x).
- **In-family** are all statements on set A: the two fractions were tuned on the 137 development
  orbits of that family, and the conversion of rho_S2 was chosen there. **Transfer without
  refitting** are the statements on D and C2, and the statement across the three sets: no number
  of the primary was fitted on roadmap_case1 or roadmap_case2. But the *form* of the primary was
  chosen with R3, R4 and pilot2 in view, roadmap_case2 is the family on which S2 itself was
  developed, and no test set is a family the design has not seen. "Transfer of the numbers, not of
  the form" is the honest wording.
- **On C2 the primary is expected to lose to rho_S2** (-0.062). The bar there is a non-inferiority
  margin of 0.10 (48 orbits) or 0.09 (96 orbits). A superiority bar on C2 would fail by design.
- **On D the primary is not expected to beat one radius for every orbit** (+0.008; the radii of
  that family span a factor 3.7). What D can show is the level without refitting and the
  difference to rho_S2. A rank-correlation bar on D has no support in development (0.40
  [0.13, 0.64]).
- **Horizon.** 22 of the 48 orbits of R3 have fewer than 20 turns of the slower angle. The bars of
  D are for the set as drawn. The protocol should also report D split at 20 turns: in development
  the median x of rho_geo is +0.08 below 20 turns and -0.09 above (`extra.md` X1).

## 10. Limits

- Development phase. Nothing here is a test. The simulations resample the orbits on which the
  candidates were built and chosen, so they assume that a fresh sample behaves like the measured
  one; an orbit can enter a simulated sample more than once; the between-orbit dependence (mass
  grids) is ignored, so the percentiles are too narrow.
- **The inputs of the cloud candidates were not recomputed.** The mode projections were read as
  stored by two attempts (they agree to 5.6e-8, one copy being single precision, and reproduce
  kappa_1, kappa_2 of experiment 104 to 2.8e-9), which checks storage and not the construction:
  all three calculations follow the script of experiment 101. K = 3, m = (2, 1) for roadmap_case1
  is taken from the geometry attempt (`primitive.csv`) and was not checked by a second
  calculation. The twist data are those of the master table.
- The judge's functions were written from the READMEs, but the numerical conventions (seeds,
  normalisation of directions, the rule for the half-weight point) had to be read in the attempts'
  code to reproduce their values; a misreading shared with them would not show.
- The model for set D (one exponent for every orbit, the measured radius taken as the true one) is
  an idealisation; the stored-ladder simulation uses 16 neighbours and other rungs than the test.
  Bars for D that hold under both are proposed for that reason.
- The pass marks are for label v2, the proposed ladders and the proposed numbers of orbits. With
  another label or ladder, step 4 must be run again.
- Five transfer sets from three families of one catalogue and one family of another. A standard
  deviation of five medians is a coarse statistic (interval of rho_geo: 0.033 to 0.119).
- The near accuracy depends on the spacing of the rungs and gives every near pair the same weight,
  so sets with finer ladders weigh more in a pooled figure.
- Three claims of the attempts are quoted and were not recomputed: the area under the ROC curve of
  single neighbours (geometry), the ceiling of the rank correlation in R3 (empirical), and that no
  width-based candidate beats rho_S2 (widths).
- Planar orbits, in-plane displacements, double precision. No figure was made.

## 11. Files

| File | Content |
|---|---|
| `candidates.py` | one function per candidate: `rho_geo` (primary), `rho_S2` (comparator), `rho_cov`, `rho_self`, `rho_aLb`, `rho_tw`; `sits_on_a_line`, `predict_regular` |
| `test_candidates.py` | 10 tests; the last recomputes the table of section 6.1 for rho_S2, aLb, rho_self and rho_geo from the functions |
| `j_lib.py` | guards, loader, the scoring functions |
| `j01_predictions.py` to `j05_extra.py` | the five steps of section 4 |
| `results/106_refine_judge/frozen_candidates.md` | exact definitions of the primary and the comparators |
| `results/106_refine_judge/predictions.csv`, `predictions_check.json` | every candidate radius per development row; comparison with the attempts' stored values |
| `results/106_refine_judge/scores.md`, `scores.json` | tables T1 to T8 |
| `results/106_refine_judge/disagreements.md`, `.csv` | the attempts' numbers against the judge's |
| `results/106_refine_judge/attack.md`, `attack.json`, `geo_grid.npz`, `design_sensitivity.csv`, `perm_cache.npz` | sections 7.2, 7.3, 7.5 |
| `results/106_refine_judge/passmarks.md`, `passmarks.json`, `paired.json` | sections 8 and 9 |
| `results/106_refine_judge/extra.md`, `extra.json` | horizon classes, half splits, held-out constants, censored orbits, other designs |
| `results/106_refine_judge/j0N_console.log` | console output of each step |

One row of `results/registry.csv` records this experiment.
