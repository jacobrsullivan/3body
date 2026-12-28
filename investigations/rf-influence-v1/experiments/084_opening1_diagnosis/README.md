# Experiment 084: diagnosis of the opening-1 results (EXPLORATORY, post hoc)

Written 25 December 2026. Units: G = 1.

**Status of everything in this folder: exploratory, post-hoc analysis of the test data of opening
1.** Nothing here is a result of the campaign and nothing here changes a verdict. The
confirmatory results are the four verdicts of the frozen analysis
(`results/080_lockbox/liliao_large__nonhier135445/analysis_before_postfreeze/tables.md`):
H-regular not met, H-graded met, H-compress not met, H-boundary pending. Every number below was
chosen, defined or fitted after those outcomes were seen. Where a rule or a threshold is scored,
the score is a hypothesis for a future test on orbits that were not used here.

Wording: "regular" always means "regular for N = 2,000 periods at the stated distance by the
indicators of `rfi.neighbourhood`". "Linearly stable" and "linearly unstable" are labeller A's
verdicts for perturbations in the plane. No novelty claim is made. Every number is **computed
here** (the script and the output file are named with it) unless tagged [frozen] (read in the
frozen tables) or [read] (read in another file of the campaign).

What was read: the stage files of the frozen run (read-only). No sealed subset was loaded, the
sealed loader was not used and `RFI_UNSEAL_LOCKBOX` was never set. Frozen code was imported
read-only (`lockbox_lib`, `analyse_lockbox.exact_weighted_upper`, `stage_hcompress.work`,
`rfi.neighbourhood`, `rfi.normal_form`, `rfi.dynamics`); no frozen file was edited and no
bytecode was written into the frozen folders. `postfreeze/` was not touched.

## 1. Answers in brief

Labels of Y used below: **primary** (the registered label: regular and near, departure bound 10)
and **bound off** (the registered sensitivity row with the departure test switched off).

1. **Bar (i) of H-regular failed for two different reasons, and the larger one is not the fact
   that H-graded measures.** Of the 30 top-stratum orbits with Y = 0 (primary), 20 have Y = 1
   with the bound off. Their neighbours are labelled "departed", and that label is reproduced
   neighbour by neighbour by the *linearised* flow: a bounded beat of the two normal modes whose
   largest shape excursion over 2,000 periods exceeds 10 times that of the first period. It is
   the same at every small distance, so it says nothing about the size of the regular region.
   The other 10 orbits (Y = 0 also with the bound off) are the fact H-graded measures: 7 of
   them have a predicted regular radius below the Y distance (rho_S4 < 1e-4; 6 by S2). Under the
   primary label a yes/no rule built from the graded scores alone is a weak predictor of Y
   (cross-validated balanced accuracy on the 141 linearly stable orbits 0.88 for a threshold on
   S4, against 0.50 for S_bin); the share of draws whose *linear* amplification exceeds 10
   predicts it better (0.97). With the bound off, a threshold on S2 reaches 0.93 against 0.50.
2. **The linearly unstable orbits with regular-looking neighbours are weakly unstable orbits
   next to a period-doubled companion.** 26 of the 27 have a stability index just below -2
   (multiplier just below -1; linear growth over 2,000 periods 1e5 to 1e33), the other one is a
   weak complex instability. Their neighbours' excursions stop growing (same value at N = 1,000
   and N = 2,000) at a size that does not depend on the starting distance. For 12 of 12 such
   orbits tried, a periodic orbit of twice the period was found at an O3 distance of 1.2e-3 to
   3.8e-2, linearly stable by the frozen margin formula; among 11 comparison orbits of the same
   kind with Y = 0, 3 have one. In the mass plane all 27 are within 1.5 grid steps of a
   linearly stable orbit of the family, but so are the comparison orbits.
3. **S2 predicts the measured radius in absolute units to within a factor of about 2 (one
   standard deviation), S4 to within about 2.5.** With the conversion of section 3 and no fitted
   number, rho_50 / rho_S2 has median 1.26 (primary) and 1.31 (bound off), and 77 % and 81 % of
   the orbits are within a factor 2 of that median. The mode-wise draw (12 orbits) gives
   log10 A_50 = 1.05 [0.92, 1.17] log10 S2 - 0.08 and A_50 / S2 between 0.16 and 2.4; for S4
   the slope is 1.08 [0.70, 1.28] (the frozen number) and A_50 / S4 runs from 0.16 to 80.
4. **S2 carries the ranking; S3 adds nothing detectable to it and makes S4 worse than S2.**
   Partial rank correlation with rho_50: S2 given S3 0.71 (primary) and 0.75 (bound off); S3
   given S2 0.19 [-0.04, 0.42] and 0.06 [-0.17, 0.32]. S0 has none (-0.05). Added post hoc: a
   quantity of the linearised flow alone, the median linear transient amplification L, ranks
   rho_50 as well as S4 does (0.85 and 0.80 against 0.84 and 0.82); S2 keeps a partial
   correlation of 0.73 and 0.75 given L. So "S4 beats the linear margin" holds as registered,
   and the linear margin was a weak baseline for this family.
5. **Points of the frozen tables that need a remark** (section 8): bar (ii) is in effect a
   statement about the stratum below -1e-1 only; the drift test changed 9 neighbour labels and
   no Y; C1-K gives the verdict of every sampled orbit at K = 192 and of none of the linearly
   stable ones at K <= 64; the flag audit compares two computations of the same criterion; the
   917 undecided orbits are strongly linearly unstable orbits whose catalogue states close
   poorly; two of the six blocks of the baselines hold no linearly stable orbit.

## 2. How to run

From the investigation root, with `PY=.env/bin/python` and `E=experiments/084_opening1_diagnosis`.
Do not change into the experiment's folder: a relative `PY` does not resolve there. The scripts
take every path from their own location (`diag_lib.py`), so they run from the investigation
root.

*Corrected on 25 December 2026 (`notes/11_completeness_review.md`, finding 12).* The earlier
text gave the commands after `cd experiments/084_opening1_diagnosis`. The corrected commands
were not executed, because each script overwrites its stored outputs; it was checked only that
`diag_lib.py`, imported from the investigation root, finds the run folder and the output
folder.

Heavy jobs were started with `nice -n 10`. Every script
sets one thread per process and never writes bytecode. Seeds: 20261226 for every random step of
this folder (fresh linear draws, cross-validation folds, bootstraps, choice of orbits in d04).

| Order | Command | Workers | Wall time here | Reads | Writes (in `results/084_opening1_diagnosis/` unless stated) |
|---|---|---|---|---|---|
| 1 | `$PY $E/d00_build_table.py` | 1 | 4 s | `sample.json`, `prep.jsonl`, `neighbours.jsonl`, `conversion.jsonl` | `orbits.json` (417 orbits), `neighbours_compact.npz` (133,440 runs), `d00_check.json` |
| 2 | `$PY $E/d01_linear_departure.py` | 2 | 112 s | `prep.jsonl`, d00 | `linear_departure.json` |
| 3 | `$PY $E/d03_unstable_regular.py` | 1 | 6 s (16 s the first time) | `labels.jsonl`, d00 | `family_labels.npz`, `q2_summary.json`, `q2_tables.md` |
| 4 | `$PY $E/d02_regular_failures.py` | 1 | 14 s | d00, d01, d03, `conversion.jsonl` | `q1_summary.json`, `q1_tables.md`, `q1_linearly_stable_orbits.csv` |
| 5 | `$PY $E/d04_second_solution.py` | 2 | 299 s | `prep.jsonl`, d00, d03 | `q2_second_solution.json`, `q2_second_solution.md` (`--tables-only` rebuilds the table) |
| 6 | `$PY $E/d05_calibration.py` | 1 | 3 s | `modewise.jsonl`, d00 | `q3_summary.json`, `q3_tables.md` |
| 7 | `$PY $E/d06_graded_scores.py` | 1 | 42 s | d00, d01 | `q4_summary.json`, `q4_tables.md` |
| 8 | `$PY $E/d07a_hcompress_larger_K.py` | 1 | 402 s | `prep.jsonl` | `hcompress_larger_K.jsonl` |
| 9 | `$PY $E/d07_tables_audit.py` | 1 | 28 s | stage files, d00, d03, d07a | `q5_summary.json`, `q5_tables.md` |
| 10 | `$PY $E/d08_figures.py` | 1 | 6 s | d00, d01, d03 | `figures/fig1` to `fig6` (PNG, in this folder) |

`diag_lib.py` holds the paths and small helpers. Check of step 1 against the frozen analysis:
the 2 x 2 tables of S_bin against Y come out as 78 / 63 / 0 / 276 (primary and with the drift
test), 113 / 28 / 1 / 275 (bound 30), 115 / 26 / 9 / 267 (bound 100), 115 / 26 / 27 / 249 (bound
off), and rho_50 is inside the ladder for 113 and below it for 28 of the 141 linearly stable
orbits: all equal to [frozen] (`d00_check.json`).

## 3. Definitions used here

- **Strata**: st1 to st4 = linearly stable with margin in (0, 1e-4], (1e-4, 1e-3], (1e-3, 1e-2],
  above 1e-2; un1 to un5 = linearly unstable with margin in [-1e-4, 0), [-1e-3, -1e-4),
  [-1e-2, -1e-3), [-1e-1, -1e-2), below -1e-1. The 32 orbits drawn from the "undecided" pool
  are in un5 (all decided at 80 bits).
- **Share curve**: share of "regular" neighbours at each of the nine distances rho = 1e-5 to
  1e-1 (O3 norm), by the frozen functions (`rfi.neighbourhood.classify`,
  `lockbox_lib.summarise_orbit`). Y = [share at rho = 1e-4 >= 0.9] (64 neighbours).
- **Amplification** of a neighbour (frozen definition): largest shape excursion up to the
  horizon divided by that of the first period; the primary label calls a neighbour that passes
  MEGNO and the energy test "departed" when it exceeds 10.
- **Conversion between the scores' action units and the O3 norm.** S2, S3, S4 are scale-free
  actions: A = (|I_1| + |I_2|) / (T |H|), I_j = 2 pi sigma_j |z_j|^2, z_j the normal-form
  amplitudes of `rfi.normal_form` (displacement y = 2 Re(sum_j z_j v_j), mode vectors
  v_j = a_j + i b_j normalised to Omega(a_j, b_j) = sigma_j / 2, Omega the mass-weighted
  symplectic form sum_i m_i (da_q,i . db_v,i - da_v,i . db_q,i)). The O3 norm of a displacement
  is |d|^2 = sum_i (m_i / M)(|dq_i|^2 / ell^2 + |dv_i|^2 / u^2). For the frozen isotropic draw,
  `conversion.jsonl` stores the first-order amplitudes z_j = sigma_j (Omega(d, b_j) + i
  Omega(d, a_j)) of each of its 288 neighbours (9 rungs x 32, first seed stream; mode vectors
  carried to the base point with the linearised flow) and kappa_j = mean of |z_j|^2 / rho^2,
  kappa_tot = kappa_1 + kappa_2. The mean scale-free action of a neighbour at O3 distance rho
  is therefore A(rho) = 2 pi kappa_tot rho^2 / (T |H|), and the **predicted radius** of a score
  S is

      rho_S = sqrt( S * T|H| / (2 pi kappa_tot) ).

  No number is fitted. Over the 141 linearly stable orbits kappa_tot runs from 8.2 to 3,178
  (median 27.1; 5 % to 95 %: 9.3 to 481) and T |H| from 11.0 to 18.9 (median 16.4). kappa of
  single draws is widely spread inside one orbit (95th over 5th percentile: median 77), and its
  mean is 1.6 to 149 times its median (median 2.5), so the mean is one choice among several;
  the median is reported beside it in section 6 (`q3_summary.json`).
- **Linear departure share** (d01): the share of draws whose amplification, computed from the
  first-order variational equations alone, exceeds 10. The variational equations are integrated
  once over one period (transition matrices Phi(t_i) on 32 points, monodromy M); a displacement
  d0 at phase phi evolves as Phi(t_i) M^n Phi(phi T)^-1 d0; its shape excursion to first order
  is the component of d(r12, r13, r23)/ell orthogonal to the tangent of the reference curve.
  512 fresh draws per orbit (phase on the grid, direction uniform in the frozen normal basis).
  It does not depend on rho. `linear_departure.json`.
- **Classes of an orbit with Y = 0** (section 4): R when rho_S4 < 1e-4, L when the linear
  departure share exceeds 0.1 (then at most 0.9 of the neighbours can be "regular and near",
  whatever the size of the regular region).

## 4. Question 1: the linearly stable orbits with Y = 0 (EXPLORATORY)

Script `d02_regular_failures.py`; tables `q1_tables.md`; every linearly stable orbit with all
quantities named in the question (margin, margin_rho, both stability angles, Krein signs, the
three nearest resonances to order 8 and the nearest of order <= 4 with distances and kind, the
scale-free twist matrix and its determinant, S2 with its resonance and mode, S3 and what limits
it, S4, kappa_tot, T|H|, rho_S2, rho_S3, rho_S4, rho_50 and its censoring code under both
labels, Y under four labels, predicted and measured departure share, both share curves, the
label counts at 1e-4, masses) in `q1_linearly_stable_orbits.csv`.

### 4.1 What the "departed" label is at small distance

- The 1,134 neighbours labelled "departed" at rho = 1e-4 around linearly stable orbits have
  MEGNO with median 1.61 (5 % to 95 %: 0.35 to 1.96; 99.6 % below 2.5), and for 98.6 % of them
  the largest excursion at N = 2,000 equals that at N = 1,000: bounded motion with no growth in
  the second half of the run. Their amplification is 10.4, 14.7, 35.2 at the 5th, 50th and 95th
  percentile.
- The linearised flow reproduces the measured amplification. Neighbour by neighbour (the 32
  actual neighbours at rho = 1e-5 of each orbit, re-drawn with the frozen sampler; 4,337
  neighbours that are regular with the bound off): correlation of the logarithms 0.94, median
  of measured / linear 1.02 (25 % to 75 %: 0.97 to 1.12), same side of the bound 10 for 96.2 %.
  Orbit by orbit (137 orbits with at least 16 such neighbours at rho <= 3e-5; fresh draws
  against measured share): Pearson 0.985, Spearman 0.954, mean absolute difference 0.028,
  largest 0.34. Figure 5.
- So at small distance "departed" is a property of the linear map: a beat whose first-period
  excursion is small compared with its largest one. The linear departure share exceeds 0.1 for
  52 of the 141 linearly stable orbits (st1 12 of 13, st2 11 of 32, st3 7 of 32, st4 22 of 64)
  and 0.5 for 28. It rises with the condition number of the mode vectors (Spearman 0.69) and
  has almost no rank correlation with the margin (-0.11). At bounds 30 and 100 the linear share
  still exceeds 0.1 for 19 and 8 orbits.
- The protocol stated this sensitivity in advance for margins of 1e-4 or below on the
  development family (section 7 of PROTOCOL.md). On the opened family it reaches the top
  stratum: 22 of its 64 orbits have a linear departure share above 0.1 and are expected to have
  Y = 0 under the primary label for this reason alone (all 22 do).

![fig5](figures/fig5_linear_departure.png)

### 4.2 Classes of the orbits with Y = 0

| stratum | orbits | Y = 0 primary | of these Y = 1 with the bound off | class R only | class L only | R and L | neither | Y = 0 with the bound off | of these rho_S4 < 1e-4 | of these rho_S2 < 1e-4 | Y = 1 (bound off) with rho_S4 < 1e-4 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| st1 | 13 | 11 | 3 | 0 | 2 | 9 | 0 | 8 | 7 | 7 | 2 |
| st2 | 32 | 13 | 5 | 0 | 5 | 6 | 2 | 8 | 6 | 6 | 0 |
| st3 | 32 | 9 | 9 | 0 | 7 | 0 | 2 | 0 | 0 | 0 | 0 |
| st4 | 64 | 30 | 20 | 1 | 12 | 10 | 7 | 10 | 7 | 6 | 5 |
| all | 141 | 63 | 37 | 1 | 26 | 25 | 11 | 26 | 20 | 19 | 7 |

- Top stratum, primary label: of the 30 orbits with Y = 0, 22 are in class L (12 L only, 10 R
  and L), 1 is R only, 7 are in neither class. The 7 have a share at 1e-4 between 0.78 and
  0.89, just under the level 0.9. For 4 of them every neighbour that is not "regular" is
  "departed" (7 or 9 of 64); two more add 5 close approaches or 1 chaotic label to 3 and 7
  departed ones; the seventh (0.906_0.887, Y = 0 also with the bound off) loses 9 neighbours
  to close approaches. Their predicted linear share is 0.04 to 0.10, at the edge of class L.
  Over all strata 11 orbits are in neither class, all with a share between 0.78 and 0.89.
- Top stratum, bound off: 10 orbits with Y = 0; rho_S4 < 1e-4 for 7 of them and rho_S2 < 1e-4
  for 6. In the other direction, 5 top-stratum orbits with Y = 1 have rho_S4 < 1e-4.
- With the bound off the share with Y = 1 in the top stratum is 54 of 64 (exact one-sided 95 %
  lower bound 0.749), with bound 30 it is 52 of 64 (0.714): bar (i) would not have been met
  under those labels either [frozen counts; bounds computed here].
- Where they sit (table "Where the linearly stable orbits sit in the mass plane" of
  `q1_tables.md`, figure 4): the top-stratum orbits with Y = 0 (primary) are at a median of 2.2
  grid steps (of 0.001 in mass) from the nearest orbit that is not linearly stable, against 8.6
  for those with Y = 1; 11 of the 30 have m1 below 0.9, the narrow lower-left arm of the
  linearly stable region, against 1 of 34. A margin above 1e-2 does not mean "far from the
  boundary in the mass plane" in this family.

The 30 top-stratum orbits, one line each (resonances as (k1, k2) = k0, order, kind, distance in
turns; tau_hat = tau T|H|; all Krein signs are -1/+1; class as defined above):

| orbit (m1_m2) | margin | omega1, omega2 | nearest resonances to order 8 | tau_hat (11, 12, 22) | det tau_hat | S2 (resonance, mode) | S3 | rho_S2 | rho_S4 | rho_50 primary | rho_50 bound off | lin. dep. share pred / meas | Y bound off | class |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 0.922_0.929 | 0.094 | 0.2840, 0.2917 | (5,2)=2 o7 def 0.0036; (6,1)=2 o7 def 0.0041; (1,-1)=0 o2 ind 0.0077 | 1.9e5, -4.0e5, 2.1e5 | -1.2e11 | 8.6e-8 ((4,0)=1, 2) | 1.9e-8 | 2.0e-5 | 9.3e-6 | below ladder | 1.8e-4 | 0.99 / 1.00 | 0 | R+L |
| 0.986_1.056 | 0.83 | 0.2631, 0.3326 | (0,3)=1 o3 sin 0.0021; (0,6)=2 o6 sin 0.0041; (5,-1)=1 o6 ind 0.017 | 2.0e3, -5.4e3, 1.0e5 | 1.7e8 | 6.9e-9 ((0,3)=1, 2) | 4.0e-8 | 2.3e-5 | 2.3e-5 | 2.1e-5 | 2.5e-5 | 0.20 / 0.12 | 0 | R+L |
| 0.845_0.750 | 0.52 | 0.1524, 0.1992 | (0,5)=1 o5 sin 0.0038; (4,2)=1 o6 def 0.0079; (4,-3)=0 o7 ind 0.012 | 4.1e4, -7.2e4, 3.2e4 | -3.9e9 | 6.0e-7 ((2,-1)=0, 2) | 6.8e-8 | 7.2e-5 | 2.4e-5 | below ladder | 1.8e-4 | 0.88 / 0.91 | 0 | R+L |
| 0.886_0.822 | 0.020 | 0.0225, 0.3345 | (0,3)=1 o3 sin 0.0034; (0,6)=2 o6 sin 0.0069; (1,-6)=-2 o7 ind 0.016 | 7.2e3, -3.5e3, -2.5e4 | -1.9e8 | 4.5e-8 ((0,3)=1, 2) | 2.7e-7 | 3.1e-5 | 3.1e-5 | below ladder | 1.4e-4 | 0.73 / 0.77 | 0 | R+L |
| 1.056_1.184 | 0.51 | 0.1157, 0.3327 | (0,3)=1 o3 sin 0.0018; (0,6)=2 o6 sin 0.0037; (3,5)=2 o8 def 0.011 | 6.0e2, -1.0e3, 5.1e4 | 3.0e7 | 1.2e-8 ((0,3)=1, 2) | 7.1e-8 | 3.3e-5 | 3.3e-5 | 5.5e-5 | 5.6e-5 | 0.08 / 0.03 | 0 | R |
| 0.929_0.886 | 0.014 | 0.0308, 0.4815 | (1,2)=1 o3 def 0.0062; (2,4)=2 o6 def 0.012; (3,4)=2 o7 def 0.018 | 1.7e3, -2.5e4, -1.3e4 | -6.5e8 | 1.3e-7 ((1,2)=1, 1) | 2.3e-7 | 7.2e-5 | 7.2e-5 | 2.1e-5 | 1.6e-4 | 0.50 / 0.44 | 0 | R+L |
| 0.844_0.744 | 0.32 | 0.0907, 0.2359 | (2,-5)=-1 o7 ind 0.0022; (6,2)=1 o8 def 0.016; (5,-2)=0 o7 ind 0.018 | 1.2e4, -1.3e4, 4.1e3 | -1.3e8 | 7.2e-7 ((3,-1)=0, 1) | 2.8e-7 | 1.2e-4 | 7.4e-5 | below ladder | 1.9e-4 | 0.55 / 0.54 | 0 | R+L |
| 0.906_0.887 | 1.04 | 0.1971, 0.3297 | (5,-3)=0 o8 ind 0.0037; (0,3)=1 o3 sin 0.011; (5,0)=1 o5 sin 0.014 | 8.8e2, -2.0e3, 1.3e4 | 7.2e6 | 2.8e-7 ((0,3)=1, 2) | 1.6e-6 | 1.8e-4 | 1.8e-4 | 1.9e-4 | 2.0e-4 | 0.06 / 0.12 | 0 | neither |
| 0.943_0.967 | 0.41 | 0.2865, 0.3209 | (1,-4)=-1 o5 ind 0.0029; (7,0)=2 o7 sin 0.0057; (2,-5)=-1 o7 ind 0.031 | 6.9e3, -1.6e4, 1.3e4 | -1.6e8 | 7.9e-7 ((0,3)=1, 1) | 2.2e-6 | 1.9e-4 | 1.9e-4 | below ladder | 1.9e-4 | 0.74 / 0.67 | 0 | L |
| 0.971_1.024 | 0.47 | 0.2862, 0.3260 | (7,0)=2 o7 sin 0.0032; (1,-7)=-2 o8 ind 0.0038; (1,-4)=-1 o5 ind 0.018 | 4.7e3, -9.9e3, 9.6e3 | -5.4e7 | 7.3e-7 ((0,3)=1, 1) | 3.2e-6 | 2.3e-4 | 2.3e-4 | below ladder | 1.7e-4 | 0.65 / 0.58 | 0 | L |
| 1.049_1.131 | 0.036 | 0.0305, 0.4697 | (2,2)=1 o4 def 4.1e-4; (4,4)=2 o8 def 8.2e-4; (3,4)=2 o7 def 0.030 | 1.7e3, -4.3e3, -2.1e3 | -2.2e7 | 3.2e-8 ((2,2)=1, 2) | 1.9e-7 | 3.8e-5 | 3.8e-5 | 2.1e-5 | 5.3e-4 | 0.41 / 0.48 | 1 | R+L |
| 0.808_0.754 | 0.58 | 0.1243, 0.2310 | (8,0)=1 o8 sin 0.0059; (2,-1)=0 o3 ind 0.017; (6,1)=1 o7 def 0.023 | 1.1e4, -1.4e4, 4.6e3 | -1.5e8 | 4.8e-7 ((2,-1)=0, 1) | 3.3e-7 | 7.0e-5 | 5.8e-5 | 3.0e-5 | 4.5e-4 | 0.51 / 0.50 | 1 | R+L |
| 0.851_0.751 | 0.24 | 0.0784, 0.2428 | (3,-1)=0 o4 ind 0.0075; (6,-2)=0 o8 ind 0.015; (3,-5)=-1 o8 ind 0.021 | 1.0e4, -1.0e4, 3.1e3 | -7.4e7 | 7.1e-7 ((0,4)=1, 1) | 3.4e-7 | 1.2e-4 | 8.2e-5 | below ladder | 2.5e-4 | 0.56 / 0.66 | 1 | R+L |
| 0.988_1.063 | 0.63 | 0.2681, 0.3208 | (1,-4)=-1 o5 ind 0.015; (5,2)=2 o7 def 0.018; (5,-1)=1 o6 ind 0.020 | 3.6e3, -8.9e3, 1.1e4 | -4.2e7 | 1.2e-6 ((0,3)=1, 2) | 3.7e-6 | 8.9e-5 | 8.9e-5 | 2.4e-5 | 3.2e-4 | 0.47 / 0.44 | 1 | R+L |
| 0.929_0.890 | 0.058 | 0.0714, 0.4615 | (1,2)=1 o3 def 0.0057; (2,4)=2 o6 def 0.011; (5,-3)=-1 o8 ind 0.028 | 4.3e2, -1.4e4, -7.1e3 | -2.0e8 | 2.1e-7 ((1,2)=1, 1) | 4.0e-7 | 1.0e-4 | 1.0e-4 | 6.1e-4 | 8.0e-4 | 0.10 / 0.08 | 1 | neither |
| 0.966_1.014 | 0.25 | 0.2964, 0.3180 | (2,-5)=-1 o7 ind 0.0030; (1,-1)=0 o2 ind 0.022; (1,-4)=-1 o5 ind 0.025 | 1.4e4, -2.8e4, 1.5e4 | -5.6e8 | 5.6e-7 ((0,3)=1, 1) | 7.3e-7 | 1.2e-4 | 1.2e-4 | below ladder | 3.0e-4 | 0.90 / 0.89 | 1 | L |
| 0.865_0.779 | 0.16 | 0.0639, 0.2723 | (3,3)=1 o6 def 0.0087; (4,-1)=0 o5 ind 0.017; (1,-4)=-1 o5 ind 0.025 | 4.4e3, -4.4e3, 1.6e3 | -1.3e7 | 1.3e-5 ((1,3)=1, 1) | 1.1e-6 | 5.5e-4 | 1.6e-4 | below ladder | 5.0e-4 | 0.49 / 0.56 | 1 | L |
| 0.868_0.786 | 0.15 | 0.0615, 0.2806 | (2,-4)=-1 o6 ind 8.3e-4; (1,7)=2 o8 def 0.025; (3,3)=1 o6 def 0.026 | 3.6e3, -3.7e3, 1.5e3 | -8.3e6 | 1.3e-5 ((1,3)=1, 1) | 1.5e-6 | 5.5e-4 | 1.9e-4 | 7.9e-5 | 5.2e-4 | 0.41 / 0.44 | 1 | L |
| 0.926_0.933 | 0.83 | 0.2570, 0.3254 | (4,3)=2 o7 def 0.0040; (1,-7)=-2 o8 ind 0.021; (0,3)=1 o3 sin 0.024 | 2.2e3, -5.7e3, 1.2e4 | -6.8e6 | 6.9e-7 ((0,3)=1, 2) | 3.6e-6 | 2.5e-4 | 2.5e-4 | 2.4e-4 | 3.0e-4 | 0.28 / 0.23 | 1 | L |
| 0.895_0.868 | 1.29 | 0.1968, 0.3015 | (2,2)=1 o4 def 0.0032; (1,6)=2 o7 def 0.0061; (4,4)=2 o8 def 0.0065 | 1.4e3, -2.9e3, 2.5e3 | -4.9e6 | 1.1e-6 ((2,2)=1, 1) | 1.5e-6 | 2.6e-4 | 2.6e-4 | 5.0e-4 | 6.8e-4 | 0.18 / 0.16 | 1 | L |
| 1.029_1.137 | 0.91 | 0.1737, 0.3417 | (2,-1)=0 o3 ind 0.0057; (4,-2)=0 o6 ind 0.011; (2,-4)=-1 o6 ind 0.019 | 1.4e3, -3.0e3, -4.2e3 | -1.5e7 | 9.7e-7 ((2,-1)=0, 1) | 4.4e-6 | 3.3e-4 | 3.3e-4 | 3.5e-4 | 3.5e-4 | 0.04 / 0.02 | 1 | neither |
| 1.061_1.183 | 0.19 | 0.0696, 0.3586 | (3,5)=2 o8 def 0.0015; (4,2)=1 o6 def 0.0046; (1,-3)=-1 o4 ind 0.0061 | 7.7e2, -1.0e3, -1.0e3 | -1.8e6 | 3.1e-6 ((1,-3)=-1, 2) | 7.5e-6 | 4.8e-4 | 4.8e-4 | 1.1e-3 | 1.2e-3 | 0.09 / 0.05 | 1 | neither |
| 0.884_0.839 | 0.93 | 0.1600, 0.2925 | (1,-4)=-1 o5 ind 0.0099; (3,-5)=-1 o8 ind 0.018; (2,-1)=0 o3 ind 0.027 | 1.4e3, -2.7e3, 1.8e3 | -4.7e6 | 3.8e-6 ((2,-1)=0, 2) | 2.6e-5 | 4.8e-4 | 4.8e-4 | 2.4e-4 | 5.3e-4 | 0.13 / 0.17 | 1 | L |
| 0.996_1.073 | 0.85 | 0.2374, 0.3475 | (4,3)=2 o7 def 0.0077; (7,1)=2 o8 def 0.0095; (3,-2)=0 o5 ind 0.017 | 9.5e2, -2.8e3, -3.3e3 | -1.1e7 | 4.3e-6 ((0,3)=1, 2) | 1.5e-5 | 5.0e-4 | 5.0e-4 | 6.8e-4 | 7.3e-4 | 0.05 / 0.11 | 1 | neither |
| 0.943_0.963 | 0.90 | 0.2654, 0.3431 | (5,2)=2 o7 def 0.013; (5,-1)=1 o6 ind 0.016; (1,5)=2 o6 def 0.019 | 1.5e3, -4.0e3, -3.6e3 | -2.1e7 | 2.7e-6 ((0,3)=1, 2) | 1.9e-5 | 5.4e-4 | 5.4e-4 | 5.5e-4 | 6.4e-4 | 0.11 / 0.16 | 1 | L |
| 1.034_1.154 | 1.17 | 0.1819, 0.3136 | (2,2)=1 o4 def 0.0090; (1,-7)=-2 o8 ind 0.013; (4,4)=2 o8 def 0.018 | 1.0e3, -2.1e3, 2.7e3 | -1.7e6 | 4.2e-6 ((2,2)=1, 1) | 5.0e-6 | 5.6e-4 | 5.6e-4 | 5.8e-4 | 6.4e-4 | 0.09 / 0.16 | 1 | neither |
| 1.038_1.166 | 1.26 | 0.1903, 0.2927 | (3,-2)=0 o5 ind 0.014; (1,-4)=-1 o5 ind 0.020; (2,2)=1 o4 def 0.034 | 1.6e3, -3.2e3, 2.3e3 | -6.5e6 | 1.0e-5 ((2,-1)=0, 2) | 1.2e-5 | 5.9e-4 | 5.9e-4 | 5.5e-4 | 6.3e-4 | 0.20 / 0.25 | 1 | L |
| 0.892_0.852 | 0.82 | 0.1494, 0.3197 | (2,-4)=-1 o6 ind 0.020; (2,-1)=0 o3 ind 0.021; (0,3)=1 o3 sin 0.041 | 5.0e2, -9.2e2, 3.0e3 | 6.1e5 | 4.6e-6 ((0,3)=1, 2) | 1.9e-5 | 5.9e-4 | 5.9e-4 | 9.0e-4 | 9.2e-4 | 0.08 / 0.03 | 1 | neither |
| 0.882_0.827 | 0.56 | 0.1215, 0.3034 | (5,-2)=0 o7 ind 8.5e-4; (1,-7)=-2 o8 ind 0.0022; (8,0)=1 o8 sin 0.028 | 9.0e2, -1.5e3, 1.6e3 | -7.7e5 | 1.0e-5 ((3,-1)=0, 2) | 2.9e-5 | 7.5e-4 | 7.5e-4 | 8.4e-4 | 1.0e-3 | 0.13 / 0.09 | 1 | L |
| 0.912_0.865 | 0.069 | 0.0419, 0.4069 | (1,-5)=-2 o6 ind 0.0075; (5,-3)=-1 o8 ind 0.011; (4,2)=1 o6 def 0.018 | 1.2e3, -1.1e3, -4.3e2 | -1.8e6 | 3.5e-5 ((1,0)=0, 1) | 4.8e-5 | 1.5e-3 | 1.5e-3 | 7.4e-4 | 9.3e-4 | 0.16 / 0.12 | 1 | L |

Their whole share curves under both labels, with the label counts at 1e-4, are in
`q1_tables.md` (section "Share curves of those 30 orbits"); figure 1 shows every linearly stable
orbit. Under the primary label the curves of class-L orbits are flat at 1 minus the linear
departure share from 1e-5 up to the radius of the regular region, and only then fall.

![fig1](figures/fig1_share_curves_linearly_stable.png)

### 4.3 Yes/no rules built from the graded scores (hypotheses for future tests)

Post hoc on the test data. A rule predicts Y = 0 for every linearly unstable orbit and, for a
linearly stable orbit, Y = 1 when its condition holds. "141" = the linearly stable sampled
orbits (S_bin alone has balanced accuracy 0.5 there by construction); "417" = all sampled
orbits, unweighted and weighted to the family by sampling stratum. Every rule that was tried is
in `q1_tables.md`; the tables below are a selection, and the rules were written after the
classes of section 4.2 had been seen.

Rules with no fitted number (the thresholds are the Y distance 1e-4, the Y level 0.9 and the
departure bound 10):

| label of Y | rule | TP / FP / FN / TN (141) | accuracy (141) | bal. acc. (141) | bal. acc. (417) | bal. acc. (417, weighted) | precision [exact 95 % lower] |
|---|---|---|---|---|---|---|---|
| primary | S_bin [frozen] | 78 / 63 / 0 / 0 | 0.553 | 0.500 | 0.907 | 0.976 | 0.553 [0.480] |
| primary | S_bin and rho_S4 >= 1e-4 | 77 / 37 / 1 / 26 | 0.730 | 0.700 | 0.939 | 0.971 | 0.675 [0.596] |
| primary | S_bin and rho_S2 >= 1e-4 | 77 / 40 / 1 / 23 | 0.709 | 0.676 | 0.935 | 0.969 | 0.658 [0.579] |
| primary | S_bin and linear departure share <= 0.1 (no graded score) | 77 / 12 / 1 / 51 | 0.908 | 0.898 | 0.976 | 0.994 | 0.865 [0.791] |
| primary | S_bin and rho_S4 >= 1e-4 and linear departure share <= 0.1 | 76 / 11 / 2 / 52 | 0.908 | 0.900 | 0.971 | 0.980 | 0.874 [0.799] |
| primary | S_bin and (share of the draw with action below S4 at 1e-4) x (1 - linear departure share) >= 0.9 | 77 / 9 / 1 / 54 | 0.929 | 0.922 | 0.980 | 0.996 | 0.895 [0.824] |
| bound off | S_bin [frozen] | 115 / 26 / 0 / 0 | 0.816 | 0.500 | 0.858 | 0.988 | 0.816 [0.753] |
| bound off | S_bin and rho_S4 >= 1e-4 | 108 / 6 / 7 / 20 | 0.908 | 0.854 | 0.869 | 0.949 | 0.947 [0.899] |
| bound off | S_bin and rho_S2 >= 1e-4 | 110 / 7 / 5 / 19 | 0.915 | 0.844 | 0.875 | 0.957 | 0.940 [0.891] |
| bound off | S_bin and share of the draw with action below S4 at 1e-4 >= 0.9 | 109 / 4 / 6 / 22 | 0.929 | 0.897 | 0.877 | 0.958 | 0.965 [0.921] |
| bound off | S_bin and linear departure share <= 0.1 (no graded score) | 87 / 2 / 28 / 24 | 0.787 | 0.840 | 0.803 | 0.867 | 0.978 [0.931] |

Thresholds chosen by cross-validation over orbits (5 folds over the 141, stratified by Y, 20
repeats; out-of-fold scores, mean [min, max] over the repeats; the threshold maximises the
balanced accuracy of the training folds):

| label of Y | rule | accuracy (141) | bal. acc. (141) | bal. acc. (417) | bal. acc. (417, weighted) | threshold, median over folds |
|---|---|---|---|---|---|---|
| primary | S_bin and S0 > t | 0.594 [0.582, 0.610] | 0.562 [0.552, 0.574] | 0.863 [0.849, 0.884] | 0.975 [0.975, 0.975] | margin 10^-3.41 |
| primary | S_bin and S2 > t | 0.835 [0.809, 0.837] | 0.829 [0.799, 0.831] | 0.921 [0.915, 0.922] | 0.910 [0.897, 0.911] | S2 10^-5.24 |
| primary | S_bin and S4 > t | 0.877 [0.851, 0.879] | 0.878 [0.855, 0.880] | 0.923 [0.900, 0.926] | 0.909 [0.870, 0.913] | S4 10^-5.29 |
| primary | S_bin and rho_S2 > t | 0.884 [0.844, 0.887] | 0.882 [0.845, 0.884] | 0.940 [0.903, 0.942] | 0.926 [0.899, 0.928] | rho 10^-3.20 |
| primary | S_bin and linear departure share < t | 0.963 [0.950, 0.972] | 0.966 [0.951, 0.974] | 0.968 [0.966, 0.974] | 0.987 [0.985, 1.000] | 0.04 |
| primary | S_bin and rho_S4 > t1 and linear departure share < t2 | 0.945 [0.922, 0.965] | 0.947 [0.925, 0.965] | 0.962 [0.944, 0.978] | 0.979 [0.956, 0.999] | 10^-6.3 (no constraint), 0.05 |
| bound off | S_bin and S0 > t | 0.812 [0.801, 0.816] | 0.697 [0.670, 0.708] | 0.833 [0.828, 0.837] | 0.987 [0.987, 0.987] | margin 10^-3.24 |
| bound off | S_bin and S2 > t | 0.904 [0.894, 0.908] | 0.926 [0.920, 0.929] | 0.859 [0.854, 0.861] | 0.901 [0.890, 0.908] | S2 10^-5.97 |
| bound off | S_bin and S4 > t | 0.887 [0.879, 0.894] | 0.907 [0.881, 0.920] | 0.851 [0.847, 0.856] | 0.901 [0.889, 0.915] | S4 10^-5.97 |
| bound off | S_bin and rho_S2 > t | 0.901 [0.887, 0.915] | 0.921 [0.875, 0.933] | 0.858 [0.850, 0.864] | 0.910 [0.898, 0.924] | rho 10^-3.51 |
| bound off | S_bin and linear departure share < t | 0.878 [0.844, 0.901] | 0.860 [0.818, 0.880] | 0.852 [0.834, 0.862] | 0.940 [0.920, 0.956] | 0.42 |

Reading, as hypotheses only:

- Under the primary label the failure of S_bin is mostly not the fact that the graded scores
  measure. The a-priori radius rules leave 37 to 40 false positives; adding the linear
  departure share removes about 26 of them; the linear departure share alone does as well as
  any rule that uses a graded score (cross-validated balanced accuracy 0.966 on the 141).
- With the bound off the failure of S_bin is largely the fact that the graded scores measure:
  the a-priori rule "rho_S4 >= 1e-4" gets 128 of 141 right (S_bin: 115), a cross-validated
  threshold on S2 has balanced accuracy 0.926, and a threshold on the margin 0.697.
- A threshold tuned for balanced accuracy on a sample with equal strata lowers the balanced
  accuracy weighted to the family (0.90 to 0.93 against 0.976 to 0.988 for S_bin): the top
  stratum holds 97 % of the linearly stable orbits of the family and the tuned thresholds
  give up some of its orbits. On all 417 with the bound off every rule also misses the 27
  linearly unstable orbits with Y = 1 (section 5).
- A bar like (i), read on the orbits of the top stratum that a rule predicts as Y = 1 (share
  with Y = 1, exact one-sided 95 % lower bound): primary label, product rule 34 of 39 (0.749);
  bound off, rho_S4 >= 1e-4: 49 of 52 (0.858); bound off, product rule 39 of 39 (0.926). These
  are counts on the data the rules were written on.

## 5. Question 2: linearly unstable orbits with regular-looking neighbours (EXPLORATORY)

Scripts `d03_unstable_regular.py`, `d04_second_solution.py`; tables `q2_tables.md`,
`q2_second_solution.md`; figure 2.

![fig2](figures/fig2_share_curves_linearly_unstable.png)

### 5.1 Share against rho by stratum and label

Mean share of "regular" neighbours over the orbits of the stratum:

| stratum | orbits | label | 1e-5 | 3e-5 | 1e-4 | 3e-4 | 1e-3 | 3e-3 | 1e-2 | 3e-2 | 1e-1 | orbits with Y = 1 | orbits with share >= 0.9 at some rho |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| un1 | 7 | primary | 0.000 | 0.000 | 0.033 | 0.121 | 0.304 | 0.496 | 0.214 | 0.022 | 0.000 | 0 | 2 |
| un1 | 7 | bound 30 | 0.000 | 0.067 | 0.145 | 0.277 | 0.491 | 0.500 | 0.214 | 0.022 | 0.000 | 1 | 3 |
| un1 | 7 | bound 100 | 0.085 | 0.156 | 0.375 | 0.518 | 0.527 | 0.500 | 0.214 | 0.022 | 0.000 | 1 | 3 |
| un1 | 7 | bound off | 0.536 | 0.612 | 0.679 | 0.571 | 0.527 | 0.500 | 0.214 | 0.022 | 0.000 | 4 | 4 |
| un2 | 45 | primary | 0.000 | 0.000 | 0.011 | 0.094 | 0.269 | 0.308 | 0.120 | 0.010 | 0.000 | 0 | 7 |
| un2 | 45 | bound 30 | 0.001 | 0.010 | 0.105 | 0.270 | 0.355 | 0.322 | 0.120 | 0.010 | 0.000 | 0 | 14 |
| un2 | 45 | bound 100 | 0.013 | 0.111 | 0.285 | 0.387 | 0.372 | 0.322 | 0.120 | 0.010 | 0.000 | 7 | 15 |
| un2 | 45 | bound off | 0.392 | 0.392 | 0.397 | 0.399 | 0.372 | 0.322 | 0.120 | 0.010 | 0.001 | 18 | 18 |
| un3 | 64 | primary | 0.000 | 0.000 | 0.001 | 0.007 | 0.068 | 0.124 | 0.041 | 0.002 | 0.000 | 0 | 0 |
| un3 | 64 | bound off | 0.062 | 0.067 | 0.083 | 0.105 | 0.129 | 0.135 | 0.041 | 0.002 | 0.000 | 4 | 4 |
| un4 | 64 | primary | 0.000 | 0.000 | 0.000 | 0.001 | 0.003 | 0.003 | 0.003 | 0.000 | 0.000 | 0 | 0 |
| un4 | 64 | bound off | 0.016 | 0.016 | 0.015 | 0.013 | 0.003 | 0.003 | 0.003 | 0.000 | 0.000 | 1 | 1 |
| un5 | 96 | primary | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0 | 0 |
| un5 | 96 | bound off | 0.001 | 0.005 | 0.005 | 0.001 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0 | 0 |

- Under the primary label no linearly unstable orbit has Y = 1 [frozen], and the share is 0 at
  rho <= 3e-5 for every one of them. But the curves are not monotone: the share rises with rho,
  and 9 orbits (2 of un1, 7 of un2) reach 0.9 or more at rho = 1e-3 or 3e-3 before falling
  (5 orbits at 1e-3, 6 at 3e-3). The count "0 of 276" belongs to the distance 1e-4.
- With the bound off the curves of the 27 orbits with Y = 1 look like those of linearly stable
  orbits: flat near 1 up to 1e-3 or 3e-3, then falling.
- Both facts have one description: a neighbour started at rho leaves the orbit at the linear
  rate, then its excursion stops at a size that does not depend on rho; the label says
  "departed" when that size is more than 10 times the first-period excursion, that is, for
  small rho only.

### 5.2 The 27 orbits with Y = 1 when the bound is off

| kind | count | strata |
|---|---|---|
| one stability index just below -2 (-2.00003 to -2.00144), the other between 0.999 and 1.802 | 26 | un1 4, un2 18, un3 4 |
| complex pair of indices (-0.707 +- 0.035 i) | 1 | un4 (0.963_1.008, margin -0.071) |

- Linear growth over the horizon, (largest multiplier)^2000: from 1e5.0 to 1e33.0, median
  1e17.3 (e-folding 26 to 174 periods). A neighbour at 1e-4 following the linearised equations
  would be at order 1 after 9 e-foldings, inside the run for all 27 (the slowest has 11.5).
  The measured neighbours are not: the largest excursion of the MEGNO-regular neighbours at rho <= 1e-4 is
  the same at N = 1,000 and N = 2,000 (ratio 1.000 for every orbit), MEGNO has median 1.63,
  and the excursion saturates at 0.012 to 0.15 in shape units, the first-period excursion of a
  neighbour at an O3 distance of 1.0e-3 to 1.6e-2.
- No linearly unstable orbit whose index exceeds +2 has Y = 1 with the bound off (0 of 42 in
  un2 to un5), and none of un5.
- One expectation was **not** borne out: for a period doubling with a fixed cubic coefficient
  the saturation size grows as the square root of |margin|. Over the 29 orbits of this kind
  with at least 32 MEGNO-regular neighbours at small rho, the slope of log size on
  log |margin| is 0.09 [-0.10, 0.35] (Spearman 0.20). The size follows the place in the family
  (the other index) more than the margin. Open.
- Mass plane: all 27 are within 1.5 grid steps (of 0.001) of a linearly stable orbit of the
  family (26 at 1.0, one at 1.4). This does not separate them: the orbits of un1 to un3 with
  Y = 0 are at 1.0 to 3.6 grid steps (median 1.0). Whole table in `q2_tables.md`.

The 27 orbits one by one (margin, indices, multiplier, growth, both share curves, MEGNO,
saturation size, distance to the nearest linearly stable orbit) are in `q2_tables.md`.

### 5.3 A second solution: the period-doubled companion

For an orbit with a multiplier just below -1, the reading "weakly unstable member inside a
regular region" predicts a periodic orbit of about twice the period at the same masses, energy
and angular momentum, close by and linearly stable. It was searched as a fixed point of P o P
that is not a fixed point of P (P = `rfi.normal_form.ReducedMap`, the exact reduced return
map), from 80 starts per orbit; its stability is the frozen margin formula applied to the
derivative of P o P by central differences at two step sizes. Orbits: a seeded choice among the
sampled orbits with an index below -2 in un1, un2, un3: 12 with Y = 1 (bound off) and 11 with
Y = 0.

| Y, bound off | orbits tried | companion found | companion linearly stable |
|---|---|---|---|
| 1 | 12 | 12 | 12 |
| 0 | 11 | 3 | 3 |

| orbit | stratum | margin | Y, bound off | share, bound off, rho = 1e-5 ... 3e-3 | O3 distance of the companion's two section points | period / 2T | margin of the companion (two step sizes) |
|---|---|---|---|---|---|---|---|
| 0.998_1.002 | un1 | -3.31e-5 | 1 | 0.75 0.88 0.94 0.56 0.31 0.50 | 0.0179 / 0.0168 | 1.000000 | 0.0060 / 0.0060 |
| 0.997_0.999 | un1 | -4.83e-5 | 1 | 0.75 0.75 0.97 1.00 0.97 0.94 | 0.0242 / 0.0242 | 1.000000 | 0.00119 / 0.00119 |
| 0.998_1.001 | un1 | -4.85e-5 | 1 | 0.62 0.81 0.98 0.97 1.00 0.88 | 0.0107 / 0.0103 | 1.000000 | 0.00119 / 0.00119 |
| 1.011_1.015 | un1 | -4.13e-5 | 1 | 1.00 1.00 1.00 1.00 1.00 0.75 | 0.00124 / 0.00125 | 1.000000 | 3.30e-4 / 3.30e-4 |
| 1.000_1.013 | un1 | -8.34e-5 | 0 | 0.00 0.00 0.00 0.00 0.00 0.00 | none found | - | - |
| 0.996_0.998 | un1 | -3.03e-5 | 0 | 0.62 0.84 0.86 0.47 0.41 0.44 | 0.0399 / 0.0399 | 1.000000 | 0.00604 / 0.00604 |
| 0.999_1.008 | un1 | -4.67e-5 | 0 | 0.00 0.00 0.00 0.00 0.00 0.00 | none found | - | - |
| 1.008_1.012 | un2 | -8.94e-4 | 1 | 1.00 1.00 1.00 1.00 1.00 0.91 | 0.00676 / 0.0066 | 1.000000 | 0.00726 / 0.00726 |
| 0.997_0.998 | un2 | -1.79e-4 | 1 | 0.94 0.91 1.00 0.97 0.94 0.91 | 0.0203 / 0.0203 | 1.000000 | 0.00182 / 0.00182 |
| 1.000_1.003 | un2 | -1.97e-4 | 1 | 0.91 0.97 1.00 0.97 1.00 0.97 | 0.00695 / 0.00679 | 1.000000 | 0.00171 / 0.00171 |
| 0.996_0.997 | un2 | -5.15e-4 | 1 | 0.97 1.00 0.95 0.81 0.56 0.72 | 0.0375 / 0.0375 | 1.000000 | 0.0085 / 0.0085 |
| 0.996_0.987 | un2 | -8.07e-4 | 1 | 1.00 0.97 1.00 1.00 0.97 0.91 | 0.0135 / 0.0135 | 1.000000 | 0.00653 / 0.00653 |
| 1.022_1.077 | un2 | -1.57e-4 | 0 | 0.00 0.00 0.00 0.03 0.28 0.06 | none found | - | - |
| 0.993_0.994 | un2 | -6.78e-4 | 0 | 0.00 0.00 0.00 0.00 0.00 0.00 | none found | - | - |
| 0.934_0.897 | un2 | -8.57e-4 | 0 | 0.00 0.00 0.00 0.16 0.12 0.03 | none found | - | - |
| 0.984_0.983 | un2 | -4.73e-4 | 0 | 0.00 0.00 0.00 0.00 0.00 0.00 | none found | - | - |
| 1.004_1.029 | un2 | -3.84e-4 | 0 | 0.00 0.00 0.00 0.00 0.00 0.00 | none (one invalid root, see below) | - | - |
| 0.996_0.994 | un3 | -0.00137 | 1 | 1.00 1.00 1.00 1.00 0.97 0.81 | 0.0304 / 0.0304 | 1.000000 | 0.0127 / 0.0127 |
| 1.006_1.010 | un3 | -0.00128 | 1 | 0.97 0.97 0.98 1.00 0.97 0.88 | 0.00914 / 0.00886 | 1.000000 | 0.0106 / 0.0106 |
| 1.004_1.008 | un3 | -0.00144 | 1 | 0.97 1.00 1.00 0.97 0.97 0.88 | 0.0114 / 0.0109 | 1.000000 | 0.0124 / 0.0124 |
| 1.017_1.022 | un3 | -0.00432 | 0 | 0.03 0.22 0.41 0.78 0.78 0.56 | 0.0102 / 0.0106 | 1.000000 | 0.0359 / 0.0359 |
| 0.940_0.910 | un3 | -0.00646 | 0 | 0.00 0.00 0.00 0.00 0.06 0.12 | none found | - | - |
| 1.002_1.011 | un3 | -0.00603 | 0 | 0.00 0.00 0.00 0.00 0.00 0.00 | 0.0353 / 0.0314 | 1.000002 | 0.146 / 0.146 |

- Check of the machinery: the margin of DP(0) by finite differences agrees with labeller A's
  margin for all 23 orbits (largest difference 1.5e-7, largest relative difference 0.35 %;
  `q2_second_solution.md`).
- Of the 3 comparison orbits with a companion, two have high shares short of Y = 1
  (0.996_0.998: 0.86 at 1e-4; 1.017_1.022: 0.78 at 3e-4 and 1e-3), and one (1.002_1.011) has
  no regular neighbour at all although a linearly stable companion exists at 0.035.
- The size at which the neighbours' excursion saturates (section 5.2, as an O3 distance) is
  0.34 to 0.94 times the companion's distance (median 0.75, Spearman 0.70, 14 orbits): the
  neighbours stop at about the distance of the companion.
- Honest record of the search: a first run kept roots at distances of 1e-7 with 4 times the
  orbit's own margin; they were the orbit itself to within the solver's tolerance (P o P - id
  is nearly singular along the weakly unstable direction). The script now rejects a root whose
  residual exceeds 1e-7 of its distance (9 rejected, counted per orbit), and the search radius
  was widened from 1e-2 to 1e-1 in section coordinates, which found 8 more companions (7 in
  the first run, 15 in the final one). One far
  root (1.004_1.029, return time not near 2T) is listed as invalid. "None found" means none
  within this search, not absence.

## 6. Question 3: the size of the regular region in absolute units (EXPLORATORY)

Script `d05_calibration.py`; tables `q3_tables.md`; figure 6. Intervals: 95 % bootstrap over
orbits, 2,000 replicates. "Factor (1 sd)" is 10 to the standard deviation of log10 of the ratio.

### 6.1 Mode-wise draw (12 orbits, primary label; the bound-off numbers differ in the second digit)

| fit (log10 y on log10 x) | n | slope [95 %] | intercept [95 %] | rms residual (dex) | median of y / x | min to max of y / x | factor (1 sd) | within a factor 3 of the median |
|---|---|---|---|---|---|---|---|---|
| A_50 (smallest of the three types) on S2 | 12 | 1.05 [0.92, 1.17] | -0.08 [-0.77, 0.72] | 0.38 | 0.37 | 0.16 to 2.4 | 2.52 | 0.83 |
| A_50 on S3 | 12 | 1.10 [0.66, 1.32] | 0.32 [-1.61, 1.56] | 0.78 | 0.37 | 0.081 to 80 | 6.71 | 0.67 |
| A_50 on S4 | 12 | 1.08 [0.70, 1.28] | 0.38 [-1.34, 1.64] | 0.72 | 0.57 | 0.16 to 80 | 5.74 | 0.58 |
| A_50 of type mode1 on the twist reach along mode 1 | 12 | 0.99 [0.72, 1.17] | 0.10 [-1.00, 1.01] | 0.41 | 1.33 | 0.18 to 7.5 | 2.68 | 0.75 |
| A_50 of type mode2 on the twist reach along mode 2 | 12 | 1.12 [0.98, 1.23] | 0.41 [-0.21, 1.04] | 0.32 | 0.63 | 0.16 to 2.4 | 2.43 | 0.67 |
| A_50 of type mixed on the twist reach along the diagonal | 12 | 1.05 [0.89, 1.23] | -0.20 [-0.93, 0.73] | 0.37 | 0.29 | 0.11 to 1.7 | 2.50 | 0.83 |
| the three types pooled | 36 | 1.08 [0.98, 1.16] | 0.24 [-0.25, 0.67] | 0.45 | 0.71 | 0.11 to 7.5 | 2.93 | 0.69 |

- The S4 row reproduces the frozen calibration (slope 1.08 [0.67, 1.27], intercept 0.38
  [frozen]; the intervals differ in the bootstrap seed).
- The measured A_50 is 0.37 times S2 in the median and between 0.16 and 2.4 times S2 over the
  12 orbits. For S4 the range is 0.16 to 80: one orbit (0.997_0.995, margin 3.8e-5) has
  S3 = 8.6e-7 against a measured 6.9e-5. Its S3 is set by the small divisor of the resonance
  (0, 2) = 1 (section 7).
- "Twist reach along a direction" is the frozen formula of S2 restricted to one ray of the
  action quadrant (`d05_calibration.reach`). Per-orbit actions for every type: `q3_tables.md`.

### 6.2 Isotropic draw (all linearly stable orbits whose rho_50 is inside the ladder)

| label | fit | n | slope [95 %] | intercept [95 %] | rms (dex) | median of rho_50 / rho_S | 5 % to 95 % | factor (1 sd) | within a factor 2 of the median | within a factor 3 |
|---|---|---|---|---|---|---|---|---|---|---|
| primary | rho_50 on rho_S2 | 113 | 0.99 [0.85, 1.13] | 0.08 [-0.30, 0.46] | 0.35 | 1.26 | 0.37 to 4.9 | 2.24 | 0.77 | 0.87 |
| primary | rho_50 on rho_S3 | 113 | 0.93 [0.73, 1.12] | -0.19 [-0.71, 0.30] | 0.45 | 0.79 | 0.22 to 8.0 | 2.81 | 0.64 | 0.77 |
| primary | rho_50 on rho_S4 | 113 | 0.99 [0.81, 1.14] | 0.15 [-0.32, 0.58] | 0.40 | 1.37 | 0.46 to 8.8 | 2.53 | 0.72 | 0.82 |
| bound off | rho_50 on rho_S2 | 137 | 0.88 [0.79, 0.97] | -0.17 [-0.43, 0.07] | 0.29 | 1.31 | 0.72 to 6.6 | 2.01 | 0.81 | 0.88 |
| bound off | rho_50 on rho_S3 | 137 | 0.77 [0.64, 0.88] | -0.59 [-0.94, -0.28] | 0.41 | 1.11 | 0.45 to 9.6 | 2.80 | 0.61 | 0.84 |
| bound off | rho_50 on rho_S4 | 137 | 0.83 [0.72, 0.94] | -0.24 [-0.58, 0.05] | 0.37 | 1.46 | 0.75 to 14 | 2.43 | 0.74 | 0.85 |

- **S2**: the measured radius is 1.26 to 1.31 times the predicted one in the median, with a
  scatter of a factor 2.0 to 2.2 (one sd) over 2.5 decades of radius, and about four orbits in
  five within a factor 2 of the median ratio. The median ratio is the same in the four margin
  strata to within the scatter (bound off: 1.58, 1.19, 1.32, 1.37 for st1 to st4). The slope is
  compatible with 1 under the primary label and is 0.88 [0.79, 0.97] with the bound off.
- **S4**: median 1.37 to 1.46, scatter a factor 2.4 to 2.5; its errors are one-sided (up to a
  factor 100 too small, never more than a factor of about 3 too large relative to the median
  with the bound off: rho_50 / rho_S4 runs from 0.52 to 103 around its median 1.46).
- So the answer to "within a factor that is the same across orbits" is: yes for S2 at the level
  of a factor 2 (one sd), with a tail to 14 to 18 times; less so for S4.
- The orbits left out (28 under the primary label, 4 with the bound off) have a share below
  1/2 already at 1e-5. Under the primary label 26 of the 28 have a linear departure share
  above 0.5, so their rho_50 is undefined by the label and not small by the dynamics (24 of
  the 28 are inside the ladder with the bound off). Leaving them out biases the primary-label
  rows towards orbits with little linear beating.
- Variants (same table in `q3_tables.md`): with the median of kappa over the draw in place of
  its mean the median ratio becomes 0.74 to 0.78 and the scatter a factor 2.2 (primary) and
  1.9 (bound off); with the kappa of the mode that gives S2, 0.87 to 0.93 and a factor 2.0 to
  2.3; with no conversion at all (rho_50 against sqrt(S2)) the scatter is a factor 2.1 to 2.5
  and the Spearman correlation is 0.88 to 0.89 against 0.89 to 0.91 with it. The conversion
  sets the absolute scale; it adds little to the ranking. In action units
  (A_50,iso = 2 pi kappa_tot rho_50^2 / T|H| against S2) the same scatter is a factor 4 to 5.

![fig6](figures/fig6_predicted_radius.png)

## 7. Question 4: what separates the graded scores (EXPLORATORY)

Script `d06_graded_scores.py`; tables `q4_tables.md`; figure 3. Partial Spearman correlation
= partial Pearson correlation of the ranks. Intervals: 95 % bootstrap over orbits with one
resampling group (the frozen bar resamples inside strata).

### 7.1 Partial rank correlations with rho_50, 141 linearly stable orbits

| score (given = controlling for) | primary label | departure bound off |
|---|---|---|
| S0 | -0.048 [-0.226, 0.138] | -0.078 [-0.265, 0.114] |
| S1 | 0.242 [0.065, 0.408] | 0.225 [0.048, 0.401] |
| S2 | 0.894 [0.841, 0.931] | 0.901 [0.844, 0.939] |
| S3 | 0.784 [0.682, 0.859] | 0.755 [0.640, 0.841] |
| S4 | 0.838 [0.757, 0.894] | 0.821 [0.725, 0.891] |
| S2 given S0 | 0.894 [0.839, 0.930] | 0.902 [0.848, 0.939] |
| S3 given S0 | 0.806 [0.732, 0.863] | 0.783 [0.698, 0.850] |
| S4 given S0 | 0.845 [0.772, 0.896] | 0.833 [0.756, 0.894] |
| S2 given S3 | 0.707 [0.503, 0.827] | 0.752 [0.607, 0.850] |
| S3 given S2 | 0.193 [-0.044, 0.416] | 0.058 [-0.167, 0.315] |
| S2 given S0, S3 | 0.675 [0.471, 0.803] | 0.722 [0.578, 0.828] |
| S3 given S0, S2 | 0.221 [-0.003, 0.437] | 0.104 [-0.110, 0.349] |
| *added post hoc, linear quantities:* | | |
| L = minus the median linear transient amplification | 0.848 [0.764, 0.905] | 0.803 [0.702, 0.876] |
| minus kappa_tot | 0.765 [0.670, 0.835] | 0.725 [0.620, 0.801] |
| *added post hoc, parts of S2:* | | |
| minus the largest entry of abs(tau_hat) | 0.836 [0.761, 0.887] | 0.809 [0.717, 0.875] |
| delta4 (distance to the nearest resonance of order <= 4) | 0.225 [0.055, 0.388] | 0.236 [0.059, 0.402] |
| S2 given L | 0.728 [0.602, 0.815] | 0.753 [0.635, 0.837] |
| S4 given L | 0.452 [0.274, 0.617] | 0.465 [0.300, 0.643] |
| S3 given L | 0.165 [-0.063, 0.388] | 0.183 [-0.041, 0.405] |
| L given S2 | 0.584 [0.381, 0.730] | 0.424 [0.182, 0.638] |
| S2 given the largest entry of abs(tau_hat) | 0.662 [0.490, 0.780] | 0.706 [0.589, 0.806] |

Differences of plain Spearman correlations (paired bootstrap, one group): S4 - S0 = 0.886
[0.707, 1.059] and 0.899 [0.720, 1.073]; S2 - S4 = 0.057 [-0.006, 0.126] and 0.080
[0.023, 0.148]; S2 - S3 = 0.110 [0.018, 0.208] and 0.146 [0.064, 0.242]; **S4 - L = -0.010
[-0.066, 0.046] and 0.018 [-0.031, 0.074]**; S2 - L = 0.046 [-0.035, 0.130] and 0.099
[0.027, 0.187].

- S0 has no rank correlation with rho_50 in this family and controlling for it changes nothing.
- S2 and S3 share most of their ranking (Spearman 0.82 between them), and what they do not
  share is on S2's side: S3 given S2 is not distinguishable from 0, S2 given S3 is 0.71 to
  0.75. S4 = S2 for 91 orbits and S4 = S3 for 50; on those 50, S2 ranks rho_50 better than the
  S3 that replaces it (0.91 against 0.80 primary, 0.90 against 0.77 bound off).
- Most of S2's ranking comes from the size of the twist, little from the distance to the
  resonance: the largest entry of |tau_hat| alone gives 0.81 to 0.84, delta4 alone 0.23.
- A quantity of the linearised flow alone, L, ranks rho_50 about as well as S4. Under the
  primary label part of that is the label itself (section 6.2: a large linear departure share
  pushes rho_50 below the ladder), but it is 0.80 with the bound off too. S2 keeps 0.73 to 0.75
  given L, and L keeps 0.42 to 0.58 given S2. L, kappa_tot and the size of the twist are
  strongly related among themselves (Spearman 0.78 to 0.93).
- Consequence for the reading of H-graded (which stays "met" as registered): the registered
  baselines S0 and S1 are the linear margin and a resonance distance; neither sees the
  non-normality of the linear map, which in this family ranks the radius nearly as well as the
  normal-form scores. S4 is not separated from L; S2 is, with the bound off.

### 7.2 Within margin strata

Spearman with rho_50 [95 %]:

| label | stratum | n | rho_50 below the ladder | S0 | S2 | S3 | S4 | L | S2 given L |
|---|---|---|---|---|---|---|---|---|---|
| primary | st1 | 13 | 10 | 0.06 [-0.47, 0.60] | 0.73 [0.47, 0.88] | 0.73 [0.47, 0.89] | 0.73 [0.47, 0.89] | 0.73 [0.47, 0.89] | 0.19 [-0.11, 0.42] |
| primary | st2 | 32 | 7 | 0.32 [-0.05, 0.61] | 0.95 [0.85, 0.99] | 0.70 [0.39, 0.88] | 0.81 [0.58, 0.93] | 0.75 [0.46, 0.90] | 0.89 [0.71, 0.97] |
| primary | st3 | 32 | 2 | -0.03 [-0.38, 0.34] | 0.92 [0.80, 0.97] | 0.66 [0.39, 0.82] | 0.89 [0.72, 0.95] | 0.84 [0.65, 0.93] | 0.75 [0.42, 0.91] |
| primary | st4 | 64 | 9 | -0.21 [-0.46, 0.04] | 0.77 [0.62, 0.88] | 0.87 [0.79, 0.92] | 0.85 [0.75, 0.91] | 0.89 [0.79, 0.95] | 0.59 [0.31, 0.76] |
| bound off | st1 | 13 | 3 | 0.06 [-0.54, 0.63] | 0.98 [0.86, 1.00] | 0.91 [0.63, 1.00] | 0.96 [0.76, 1.00] | 0.91 [0.68, 0.98] | 0.86 [-0.06, 1.00] |
| bound off | st2 | 32 | 1 | 0.36 [-0.01, 0.62] | 0.95 [0.85, 0.99] | 0.71 [0.39, 0.89] | 0.82 [0.59, 0.94] | 0.76 [0.48, 0.91] | 0.90 [0.72, 0.98] |
| bound off | st3 | 32 | 0 | -0.02 [-0.38, 0.33] | 0.93 [0.82, 0.97] | 0.66 [0.39, 0.83] | 0.89 [0.72, 0.96] | 0.83 [0.65, 0.93] | 0.78 [0.48, 0.92] |
| bound off | st4 | 64 | 0 | -0.27 [-0.51, -0.00] | 0.81 [0.67, 0.89] | 0.87 [0.78, 0.92] | 0.86 [0.75, 0.92] | 0.84 [0.73, 0.92] | 0.65 [0.44, 0.79] |

S2 is ahead of S3 in the three strata with margin below 1e-2 and not in the top stratum, where
S3 and L do as well or better. In the top stratum the margin tends to rank the radius the
wrong way (-0.21 and -0.27). In st1 under the primary label 10 of 13 orbits are censored and
the entries are ties.

### 7.3 The orbits where S4 fails worst, with a diagnosis each

The ratio rho_50 / rho_S4 is to be read against its median over the uncensored orbits (1.4 to
1.5). Tables with every number: `q4_tables.md`.

**S4 far too small (bound off; the primary label gives the same list for the orbits it does not
censor).** Two mechanisms.

| orbit | stratum | omega1, omega2 | Krein | rho_50 | rho_S4 | rho_S2 | rho_50 / rho_S4 | diagnosis |
|---|---|---|---|---|---|---|---|---|
| 0.996_0.984 | st1 | 0.1438, 0.4990 | -1/-1 | 6.1e-3 | 5.9e-5 | 3.3e-4 | 102 | S4 = S3, set by the small divisor of (0, 2) = 1 (the period-doubling resonance, 0.0021 turns away). The twist moves the frequency away from 1/2, so S2 does not count that resonance and takes (1, 2) = 1 at 0.14 turns; the measured radius is larger still |
| 1.035_1.039 | st1 | 0.0763, 0.4987 | -1/-1 | 1.2e-3 | 2.6e-5 | 9.6e-5 | 46 | the same |
| 0.997_0.995 | st1 | 0.1599, 0.4990 | -1/-1 | 6.7e-3 | 2.5e-4 | 1.5e-3 | 26 | the same (this is the mode-wise orbit with A_50 / S4 = 80) |
| 0.996_0.981 | st2 | 0.1375, 0.4950 | -1/-1 | 5.3e-3 | 3.2e-4 | 7.0e-4 | 17 | the same |
| 1.002_1.005 | st1 | 0.1599, 0.4988 | -1/-1 | 5.9e-3 | 4.2e-4 | 2.1e-3 | 14 | the same |
| 0.922_0.929 | st4 | 0.2840, 0.2917 | -1/+1 | 1.8e-4 | 9.3e-6 | 2.0e-5 | 19 | the two angles nearly coincide with opposite Krein signs ((1, -1) = 0 at 0.0077; margin 0.094 against margin_rho 1.48): S3 is set by that divisor, the twist entries are 2e5 and kappa_tot 511; both scores too small, and every neighbour "departs" linearly (share 0.99) |
| 0.933_0.924 | st4 | 0.1910, 0.3962 | -1/+1 | 3.7e-4 | 2.4e-5 | 2.4e-5 | 15 | S4 = S2 from (1, -3) = -1 at 0.0024; the conversion is the problem: kappa_tot = 1,055 is a mean carried by a few draws (median 7.1); with the median the predicted radius is 2.9e-4 |
| 1.049_1.131 | st4 | 0.0305, 0.4697 | -1/+1 | 5.3e-4 | 3.8e-5 | 3.8e-5 | 14 | S4 = S2 from the order-4 resonance (2, 2) = 1 at 4.1e-4 turns, of the kind that keeps a sign-definite combination of the actions; reaching it does not end the regular region |

The first mechanism accounts for the orbits where S4 = S3 loses to S2: all have both Krein
signs equal (-1/-1) and omega2 within 0.005 of 1/2. S3 treats the nearness of the 1:2 resonance
as a hazard whatever the sign of the twist; S2 uses the sign. These are the linearly stable
counterparts of section 5: next to a period doubling on the side where nothing is lost.

**S4 too large.** With the bound off the worst case is a factor 6.6 below the median ratio and
it is an orbit censored below the ladder (1.013_0.973, omega1 = 0.0023 from the 1:1 resonance,
linear departure share 0.96); the next ones are within a factor 3 (0.957_0.943 and 0.991_0.992,
both with (0, 2) = 1 closer than 0.004 turns and opposite Krein signs). Under the primary label
the eight worst are all censored below the ladder with a linear departure share of 0.49 to
0.90 (1.032_0.999, 0.971_1.024, 1.040_1.022, 0.943_0.967, 0.865_0.779, 1.038_1.109,
0.987_0.987, 0.966_1.014): the share curve sits below 1/2 at every small distance because of
the linear beat. With the bound off all eight have rho_50 inside the ladder, 1.2e-4 to 5.0e-4,
against rho_S4 of 1.2e-4 to 5.1e-4 (ratios 0.75 to 3.1). This is the label, not the score.

![fig3](figures/fig3_scores_vs_rho50.png)

![fig4](figures/fig4_mass_plane.png)

## 8. Question 5: points of the frozen tables that need a remark (EXPLORATORY)

Script `d07_tables_audit.py` (`d07a_hcompress_larger_K.py` for the first item); tables
`q5_tables.md`, numbers `q5_summary.json`. None of these changes a verdict. Nothing found
here contradicts a number of the frozen analysis: every frozen count that was recomputed (the
five 2 x 2 tables, the censoring counts, the Spearman correlations of H-graded, the calibration
slope and intercept, the K = 64 predictions of C1-K, the flag counts) came out the same. The
remarks are about what those numbers can and cannot carry.

1. **H-compress: 0.500 at every K, including K = 64.** Every sampled orbit is predicted
   linearly unstable at K = 0 to 64; the margins of the truncated problem for the linearly
   stable orbits at K = 64 are -334 or below (median -1,378), far from a near miss [frozen
   file]. Reason: with the clock exponent 1.5 the tidal table of this family has its largest
   harmonic at 29 to 51 (median 34) and, in the median orbit, 59 % of the oscillating power of harmonics 1 to 64 lies
   in 33 to 64 (closest approach over largest separation: median 0.029). Run beyond the
   registered K with the frozen worker (exploratory, not the registered test):

   | K | pred. stable & stable | pred. stable & unstable | pred. unstable & stable | pred. unstable & unstable | balanced accuracy | median relative error of the margin, linearly stable |
   |---|---|---|---|---|---|---|
   | 64 | 0 | 0 | 141 | 276 | 0.500 | 2.3e5 |
   | 96 | 69 | 74 | 72 | 202 | 0.611 | 25 |
   | 128 | 118 | 3 | 23 | 273 | 0.913 | 0.038 |
   | 192 | 141 | 0 | 0 | 276 | 1.000 | 7.4e-8 |
   | 256 | 141 | 0 | 0 | 276 | 1.000 | 2.0e-8 |

   K = 64 gives the frozen predictions for 417 of 417 orbits. The verdict needs K between 128
   and 192 here, 4 to 6 times the harmonic of largest norm; the development family needed 32
   to 64 [read, 080 README]. "Not met" stands; the failure is one of table length, as the
   development study said it would be.
2. **Bar (ii) is in effect a bar on the stratum below -1e-1.** The sampling weights of the
   linearly unstable strata are 5.7e-5, 3.7e-4, 0.0032, 0.022, 0.967 (un1 to un5) and 0.0075
   (undecided pool). The exact bound with no event at all is 0.0442, 0.006 under the bar. It
   is 0.0443 with the 27 events of the bound-off label, and would be 0.0478 (still "met") if
   every sampled orbit of un1, un2 and un3 had Y = 1; one event in un5 would give 0.0696. The
   bar cannot see the strata where linearly unstable orbits with regular neighbours exist. The
   table of H-regular shows the same exact bound 0.044 in all five label rows for this reason.
3. **The row "with the drift test" equals the primary row in every count.** The drift test
   flags 53 neighbours that MEGNO does not; 44 of them are already "departed"; 9 labels change
   from regular, in 7 orbits; no Y and no rho_50 changes. On the pilot it had moved 5 of 32
   linearly stable orbits [read, 080 README section 6]. Why the test is nearly silent
   on this family was not examined here (44 of its 53 flags fall on neighbours that the
   departure bound has already removed); open.
4. **Horizon: no Y changes between N = 1,000 and N = 2,000.** Consistent with what the
   not-regular labels are. Around linearly stable orbits the not-regular neighbours at 1e-4 are
   "departed" (the linear beat, complete within the first hundreds of periods) or "close" (a
   pair distance below 0.01 of the orbit's closest approach): 992 close approaches, at a median
   of 113 periods (5 % to 95 %: 30 to 498). "Chaotic" (MEGNO above 3 at the horizon) is rare: 38
   of 9,024 neighbours at the Y rung. Leaving the regular region of these orbits means a fast
   run to a near-collision, not slow diffusion that a longer horizon would uncover. Table by
   stratum and rho in `q5_tables.md`.
5. **Flag audit: 0 disagreements in 134,528.** The catalogue's field is documented as a linear
   criterion on the monodromy matrix (`flags.json`: "linear (Kapela-Simo trace criterion on the
   monodromy matrix)"), the criterion labeller A applies. The audit therefore compares two
   computations of one quantity from the same starting states; it supports the numerics of both
   and is no evidence about the criterion. The counts match exactly (13,315 flagged, 13,315
   linearly stable), including the 20 decided orbits with |margin| below 1e-4.
6. **Undecided orbits.** The 917 are not near the boundary: their rung-0 margins are -22.1 to
   -12.6 (largest multiplier 14.5 to 24.0, below the shortcut at 100), and their catalogue
   states close to 8e-9 to 6e-6, so the error estimate scaled by the closure error exceeds a
   tenth of the margin. They lie in one corner of the mass box (m1 0.996 to 1.056, m2 0.700 to
   0.811), all are flagged unstable by the catalogue, and the 32 sampled ones are all linearly
   unstable at 80 bits (margins -21.3 to -13.1). The row "undecided ... 917 | 0 | 0" of the
   O1 x O3 table reads oddly beside "ladder: 32 sent": the 32 are listed in the stratum below
   -1e-1 (96 = 64 + 32), with the weight of the undecided pool.
7. **"closure_bound_met: 0.556".** 185 of 417 reference states close worse than the bound 1e-12
   (refinement accepted for 120). For the linearly stable strata this is immaterial: largest
   closure error 3.5e-11, none above 1e-10. The value 5.95e-7 belongs to the stratum below
   -1e-1, where 34 of 96 states close worse than 1e-10; all of their neighbours are lost at
   every distance, so no table depends on it.
8. **Leave-one-block-out baselines near chance (0.49 to 0.68).** Two of the six blocks hold no
   linearly stable orbit at all (b01: 0 of 20,885; b20: 0 of 15,820) and a third has one orbit
   with Y = 1 under the primary label (b00); 69 of the 78 orbits with Y = 1 are in b11 and b21.
   Leaving a block out removes most of the positives or tests on a block with none, and the
   nearest neighbours of a held-out block lie across its edge. The comparison "S_bin minus
   baseline" is therefore a comparison with a baseline that could not learn; the protocol's
   remark that such a baseline would do about as well as S_bin did not come true on this
   family with these blocks.
9. **H-boundary strata.** (a) At 100 anchors P1 is wrong for 10 of 13, 42 of 48 and 237 of 381
   orbits of st1 to st3, worse than a coin, and at 30 anchors for 7 of 7, 36 of 45 and 259 of
   386 of un1 to un3: its boundary is displaced to one side (575 linearly stable orbits called
   unstable against 315 the other way at 100 anchors; 1,588 against 2,338 at 30). These strata
   lie within about one grid step of the boundary and P1's mean boundary error at 100 anchors
   is 0.6 grid steps, so this is the expected size; at 1,000 anchors 6 of 438 are wrong. (b)
   The "best baseline" is chosen with the test labels among about 20 and is not monotone in the
   number of anchors (svm_rbf 0.744, mlp 0.919, svm_rbf 0.900, mlp 0.950; svm_rbf scores 0.505
   at 100 anchors): generous to the baselines and noisy, and P1's gain stays above the bar at
   every size. (c) Several label-only baselines are constant classifiers (0.50000: the
   least-squares polynomials up to degree 6 and the linear logit at 1,000 anchors), because
   only 86 of the 1,000 anchors carry a linearly stable label (4 of 30, 11 of 100, 25 of 300).
   (d) 61 anchors were skipped as unusable at 1,000 (46 linearly unstable, 12 undecided, 3
   linearly stable); they stay in the test set.
10. **Labeller B: largest difference 0.0053.** It is on a margin of -19.1 (relative 2.8e-4);
    the five largest are all in the stratum below -1e-1. Among linearly stable orbits the
    largest difference is 4.9e-7.
11. **"Worst relative energy error 1.4e-04".** 1,833 neighbour runs exceed 1e-9, of which 17
    reach N = 2,000 and are labelled "unreliable"; the rest ended earlier in a close approach
    or an escape and are counted not regular in any case.
12. **H-graded: censored share 0.199.** All 28 are "below the ladder", and 24 of them are
    inside the ladder with the bound off (section 6.2): under the primary label the censoring
    of rho_50 is mostly the linear beat. The Spearman correlations of the bar are nearly the
    same with the bound off (S4 0.821, S0 -0.078, difference 0.899).

## 9. Hypotheses for future tests (not results)

Each would need orbits not used here, and a registration before the outcome is seen.

1. The label "regular and near" with a departure bound relative to the first period measures a
   property of the linear map on orbits whose modes beat. A departure test that does not have
   this property (for example, excursion relative to the largest excursion of the linearised
   motion, or to rho) would separate "left the neighbourhood" from "beats".
2. With such a label, or with the bound off, "linearly stable and rho_S2 >= rho" predicts Y at
   distance rho with no fitted number; expected balanced accuracy on linearly stable orbits
   near 0.85 to 0.93, precision near 0.94.
3. S2, not S4, as the graded candidate; S3 adds nothing to it and is misled by the 1:2
   resonance on the side where the twist detunes away from it.
4. The median linear transient amplification L as a baseline for H-graded beside S0 and S1. On
   this family S4 is not separated from it.
5. A linearly unstable orbit with a multiplier just below -1 has regular neighbours (bound off)
   when a linearly stable period-doubled companion exists within about 0.04 in the O3 norm.
6. C1-K needs K of 4 to 6 times the harmonic of largest norm of the clocked tidal table.

## 10. Limits

- Post hoc throughout. The classes, the rules, the conversion variants and the added quantity L
  were all chosen after looking at this data; cross-validation protects the thresholds, not
  the choice of what to threshold. One family, 141 linearly stable and 276 linearly unstable
  sampled orbits, stratified by margin and not representative of the family without the
  weights.
- Y and rho_50 are finite-time, finite-sample measurements: 64 neighbours at 1e-4 (a share of
  0.86 against 0.90 is 3 neighbours), 32 at the other rungs, N = 2,000 periods, rungs half a
  decade apart. "Regular" is MEGNO below 3 at 2,000 periods; thin chaotic layers with longer
  times are not seen, in particular near the weakly unstable orbits of section 5.
- The linear departure share is a first-order computation with its own draws and a 32-point
  grid per period (the frozen run samples the excursion 16 times per period); it agrees with
  the measured share to 0.03 in the mean and differs by up to 0.34 for single orbits.
- The conversion uses the mean of a broad distribution (kappa of single draws spans a factor
  77 inside a typical orbit) and first-order amplitudes; S2 is a single-mode action compared
  with a total action. The factor-2 agreement of section 6 includes these choices.
- Section 5.3 is a search, not an exhaustive one: 23 orbits, 80 starts each, radius up to 0.1
  in section coordinates, derivative by finite differences, stability by the sign of a margin
  of 3e-4 to 0.15 (two step sizes agree). No companion was looked for around the 16 orbits
  with Y = 1 that were not drawn, nor around the orbit with the complex pair.
- Section 5.2's saturation size is a median over the MEGNO-regular neighbours at rho <= 1e-4
  in shape units, converted to an O3 distance with the orbit's own first-period excursion per
  unit rho; the comparison with the companion's distance (ratio 0.34 to 0.94) is of that
  accuracy.
- The larger-K run of C1-K uses the reference states of `prep.jsonl` (the catalogue state or
  its accepted refinement) so as not to load the sealed catalogue; the frozen stage used the
  catalogue records. Its K = 64 predictions equal the frozen ones for all 417 orbits.
- Bootstrap intervals here resample orbits as one group, seed 20261226; the frozen bar
  resamples inside strata with its own seed, so intervals differ in the second digit.
- Not done: the post-freeze orbits (the job was still running), the replication sets of
  Amendment 1, any re-integration of neighbours, any change of a frozen threshold.

## 11. Files

| File | Content |
|---|---|
| `diag_lib.py` | paths, seed, small helpers |
| `d00_build_table.py` to `d08_figures.py`, `d07a_hcompress_larger_K.py` | section 2 |
| `figures/fig1_share_curves_linearly_stable.png` | share against rho, st1 to st4, both labels |
| `figures/fig2_share_curves_linearly_unstable.png` | the same, un1 to un5 |
| `figures/fig3_scores_vs_rho50.png` | S0, S2, S4 against rho_50, both labels |
| `figures/fig4_mass_plane.png` | mass-plane maps of rho_50 (both labels) and of S4 |
| `figures/fig5_linear_departure.png` | measured against linear amplification; departure share per orbit |
| `figures/fig6_predicted_radius.png` | rho_50 against rho_S2 and rho_S4 |
| `results/084_opening1_diagnosis/q1_*` to `q5_*` | tables (`.md`), every number (`.json`), per-orbit table (`.csv`) |
| `results/084_opening1_diagnosis/orbits.json`, `neighbours_compact.npz`, `family_labels.npz` | compact copies of the frozen stage outputs used by the scripts |
| `results/084_opening1_diagnosis/linear_departure.json`, `hcompress_larger_K.jsonl`, `q2_second_solution.json` | the three computations made here |
| `results/084_opening1_diagnosis/d04.log`, `d07a.log` | console logs of the two long runs |
