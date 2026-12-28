# Experiment 101: a yes/no rule from the twist reach S2, assessed on development data (DEVELOPMENT PHASE, EXPLORATORY)

Written 25 December 2026. Units: G = 1. Paths are relative to the campaign folder
`investigations/rf-influence-v1`.

**Status of everything in this folder: development-phase design work for iteration round 3 of 4.**
Nothing here is a test and nothing here is frozen. Every number was fitted, chosen or read on
orbits that the campaign had already measured, after their outcomes were known. Where a rule is
scored, the score is an expectation for a later test on orbits not used here, not a result. No
claim of originality is made, and nothing here is rigorous (double precision, no interval
arithmetic).

## 1. Purpose

Round 3 will register a yes/no rule built from the twist reach S2 and test it on orbits that have
not been measured. This experiment does the design work for that rule:

1. writes down the conversion of S2 to a distance, reproduces it for the 141 sampled linearly
   stable orbits of the opened family, and replaces the part that needs the random neighbour draw
   by a version computed from the orbit alone (section 5);
2. scores the rule against the measured outcomes under two labels that exist now (section 6);
3. fits baselines on the same data and compares (section 7), also across sets (section 8);
4. lists where the rule fails and what those orbits have in common (section 9);
5. says how much of the pooled accuracy is trivial and simulates pass marks (sections 10, 11);
6. ends with a proposal for the frozen test and its weakest point (section 12).

## 2. Terms

- **Linearly stable / linearly unstable.** Verdict of labeller A (`src/rfi/labels.py`) for
  displacements in the plane; **undecided** when it cannot place the orbit. The words `stable`
  and `unstable` in a file, a JSON key or a code are that labeller's codes and nothing more.
- **Neighbour, ladder, rung.** A neighbour is a motion started at a distance rho from the orbit
  in the scale-free norm of `src/rfi/neighbourhood.py` (1 is roughly the orbit's own size). The
  ladder is the list of distances that were measured (nine rungs from 1e-5 to 1e-1 in half
  decades; five rungs from 1e-4 to 1e-2 in the pilot); a rung is one of them.
- **Label.** A function that calls one neighbour "regular" or not at the orbit's final horizon N
  (2,000 periods; 300 periods for 99 of the 101 orbits of R2b). Two labels exist now. *Primary*
  (frozen): reaches N, energy error at most 1e-9, MEGNO at most 3.0, and largest excursion at
  most 10 times that of the first period. *Departure bound off* (pre-registered variant): the
  same without the last condition. `REPORT.md` section 5 explains why that condition is a flaw.
- **Z(o, rho).** 1 when at least half of the neighbours of orbit o at rung rho are regular.
- **Y(o).** 1 when at least 0.9 of the neighbours at rho = 1e-4 are regular (64 neighbours in the
  opened family, 32 in the pilot, 16 in R4 and R2b).
- **rho_50.** The distance at which the regular share first falls through 1/2, by the frozen
  interpolation; "below the ladder" when the share is under 1/2 at the smallest rung.
- **S2, the twist reach.** `REPORT.md` section 3: with stability angles omega_1 <= omega_2 (turns
  per period), Krein signs sigma_j, twist matrix tau and U = T |H| (period times size of the
  energy), S2 = (1/U) x the smallest |d_k / (tau k)_j| over resonances k = (k1, k2) with
  0 < |k1| + |k2| <= 4 and modes j = 1, 2, counting only pairs for which d_k / (tau k)_j has the
  sign sigma_j; d_k = k0 - (k1 omega_1 + k2 omega_2), k0 the nearest whole number,
  (tau k)_j = sum_l tau_lj k_l. S2 is an action (a squared amplitude), not a distance.
- **Balanced accuracy.** (share of the cases with outcome 1 that the rule calls 1 + share of the
  cases with outcome 0 that the rule calls 0) / 2. Undefined when one outcome is absent.
- **Sampling weight.** The opened family was sampled by margin band; an orbit's weight is the
  number of family orbits in its band divided by the number sampled from it
  (`results/080_lockbox/liliao_large__nonhier135445/sample.json`, key `population`).
  "Weighted to the family" means sums with these weights.
- **Sets.** *opened*: the 417 sampled orbits of `liliao_large/nonhier135445` (141 linearly
  stable, 276 linearly unstable). *R4*: 48 linearly stable orbits of the development family
  `liliao_large/roadmap_case2`. *R2b*: 101 linearly stable equal-mass orbits of
  `hristov/stab971`. *pilot2*: 72 orbits of `roadmap_case2` (32 linearly stable, 40 linearly
  unstable). *pilot1*: 32 orbits of `roadmap_case1` (31 linearly stable, 1 undecided).

## 3. Exact definitions

### 3.1 The rule

For an orbit o and a distance rho:

    P(o, rho) = 1   when the verdict is "linearly stable" and rho <= c * rho_S2(o)
    P(o, rho) = 0   when the verdict is "linearly unstable", or linearly stable and rho > c * rho_S2(o)
    abstain         when the verdict is "undecided" or the twist status is not "ok"

    rho_S2(o) = sqrt( S2(o) * U(o) / (2 pi kappa(o)) ),      U = T |H|

kappa(o) says how much normal-form action a displacement of unit size carries. A displacement d
at phase phi of the orbit has first-order normal-form amplitudes z_j = sigma_j (Omega(w, b_j) +
i Omega(w, a_j)), where w = Phi(phi T)^-1 d is d carried back to phase 0 with the linearised
flow Phi, v_j = a_j + i b_j are the mode vectors normalised to Omega(a_j, b_j) = sigma_j / 2, and
Omega(a, b) = sum_i m_i (a_q,i . b_v,i - a_v,i . b_q,i). Its scale-free action is
A = 2 pi (|z_1|^2 + |z_2|^2) / U. For a displacement of size rho, A = 2 pi kappa rho^2 / U with
kappa = (|z_1|^2 + |z_2|^2) / rho^2; setting A = S2 gives rho_S2. The variants of kappa:

| name here | kappa | needs the random draw |
|---|---|---|
| `draw (084)` | kappa_tot of experiment 084: mean of (\|z_1\|^2 + \|z_2\|^2) / rho^2 over the isotropic neighbours of the measurement's first seed stream (288 in the opened family: 9 rungs x 32), from `conversion.jsonl` of the run folder | yes |
| `exact` | kappa_exact = mean over phase phi of (\|c_1(phi)\|^2 + \|c_2(phi)\|^2) / 4, with c_j(phi) = B(phi)^T Jhat Phi(phi T) v_j; B(phi) is the frozen basis of the reduced normal space at x(phi) (12 x 4, orthonormal in the draw's norm, `rfi.neighbourhood.normal_basis`), Jhat the matrix of Omega. This is the exact expectation of the draw's first-order quantity: for d = rho B xi with xi uniform on the unit sphere of R^4, \|z_j\|^2 / rho^2 = \|xi . c_j\|^2, whose mean over xi is \|c_j\|^2 / 4 | no |
| `q50`, `q90` | the median and the 90th percentile of kappa(phi, xi) = \|xi . c_1\|^2 + \|xi . c_2\|^2 over phase and direction (2,048 phases with their weights, a fixed design of 512 directions, seed [20261227, 1]) | no |
| `FM q50`, `FM q90` | not a kappa: the frequency-map distance. For each (phi, xi), lam = max over resonances k of order <= 4 of ((tau^T k) . Ihat) / d_k with Ihat_j = 2 pi sigma_j \|xi . c_j\|^2; the normal-form frequencies of that neighbour reach a resonance when rho^2 lam >= 1. rho_FM_q = (q-quantile of lam)^(-1/2) | no |

The mode vectors v_j are taken from the monodromy matrix M = R(-theta) Phi(T) (eigenvector whose
eigenvalue is nearest to exp(2 pi i omega_j)), so nothing of the normal-form code is needed
beyond the stored omega_j, sigma_j, tau and U. The phase average uses 2,048 phases equally
spaced in a stretched time (ds = dt / g, g = (sum over pairs of r_ij^-2)^(-3/4)), because the
integrand has narrow peaks at the close approaches of the orbit. With phases uniform in time
2,048 points were not enough: on three orbits of the opened family tried while the script was
written, the value still changed by 2 % to 4 % between 1,024 and 2,048 points (seen on the
console, not stored). Code: `p01_orbit_quantities.py`, steps A to F.

### 3.2 Outcomes, populations, scoring

- Z on every rung and Y per orbit, under each label of `pred_lib.LABELS`.
- **Populations.** "Linearly stable" (JSON key `stable`): the orbits on which the rule can say
  yes. "All" (`all`): these and the linearly unstable orbits. Abstentions are counted and left
  out. Weighted versions (`stable_weighted`, `all_weighted`) where sampling weights exist.
- **Pooled over rungs**: every (orbit, rung) pair counts once.
- **Fitted numbers** maximise the balanced accuracy on the linearly stable orbits of the fitting
  set, pooled over rungs, unweighted unless stated; among maximising values the middle of the
  widest interval is taken (`rules_lib._best_threshold`).
- **Intervals**: 95 % bootstrap over orbits, 2,000 replicates, orbits resampled inside sampling
  strata (the frozen analysis does the same), seed [20261227, 3]. Differences between two rules
  are taken on the same replicates (paired), with fitted numbers held fixed.
- **Half splits**: 500 random splits of the orbits of each sampling stratum into two halves; every
  fitted number is fitted on one half and scored on the other. The spread over splits is not a
  confidence interval.

### 3.3 Baselines

All say no for a linearly unstable orbit (they are given the verdict). For a linearly stable
orbit and outcome Z: yes when log10 rho <= log10 a + b log10 x(o), with

| baseline | x(o) | fitted |
|---|---|---|
| (i) single radius | 1 (yes when rho <= r*) | r* |
| (ii) margin | linear-stability margin | a, b |
| (iii) twist entry | largest entry of \|tau_hat\|, tau_hat = tau x U | a, b |
| (iii) resonance distance | delta4, distance to the nearest resonance of order <= 4 | a, b |
| (iv) L | median linear transient amplification of experiment 084 (`d01_linear_departure.py`), recomputed here with the same seeds; for R2b at the orbit's own horizon | a, b |
| (v) logistic | logistic model on (log10 rho, log10 margin, m1, m2, log10 T*), classes weighted equally, features standardised, C = 100 | 6 coefficients |
| sqrt(S2), no conversion | sqrt(S2), b = 1 | a |
| S2 exact, a and b | rho_S2 (exact) | a, b |

For Y: yes when linearly stable and s log10 x >= t (direction s and threshold t fitted); (i) is
then "linear stability alone"; (v) is a logistic model on (log10 margin, m1, m2, log10 T*).
T* is `scale_free_period` of `rfi.neighbourhood.prepare_orbit`.

### 3.4 Taking another label

A label is a function of the per-neighbour columns of `neighbours_<set>.npz` (arrays `orbit`,
`rho_index`, `k`, `alive`, `megno`, `drift`, `energy_err`, `excursion`, `excursion_first`,
`status`, `t_end`, `phase`, all at the orbit's final horizon) that returns one boolean per
neighbour. Add it to `LABELS` (and a line to `LABEL_TEXT`) in `pred_lib.py` and run steps 3 to 5
again; every table then has a third block. A label that needs a quantity not in the columns can
join it on (`orbit`, `rho_index`, `k`); `orbit` is the index of the orbit in `orbits.json`
within its set.

## 4. How to run

From the campaign folder, with `PY=.env/bin/python` and `E=experiments/101_predictor_dev`. Every
script sets one thread per process, lowers its priority (nice 5), writes no bytecode into the
frozen folders and stops if `RFI_UNSEAL_LOCKBOX` is set. Seed of every random step: 20261227
(`pred_lib.SEED`), except the linear amplification, which keeps seed 20261226 of experiment 084
so that its numbers are reproduced.

| Order | Command | Workers | Wall time here | Reads | Writes (in `results/101_predictor_dev/`) |
|---|---|---|---|---|---|
| 0 | `nice -n 5 $PY $E/p00_build_dataset.py` | 1 | 2 s | `sample.json` or `set.json`, `prep.jsonl`, `neighbours.jsonl`, `config_used.json` of the five run folders; `results/084_opening1_diagnosis/q1_linearly_stable_orbits.csv` | `orbits.json` (670 orbits), `neighbours_<set>.npz` (171,536 neighbour runs), `p00_check.json` |
| 1 | `nice -n 5 $PY $E/p01_orbit_quantities.py --workers 6` | 6 | 110 to 135 s (649 CPU s) | `orbits.json`, `prep.jsonl`, `config_used.json` | `orbit_quantities.json` (353 linearly stable orbits with a twist) |
| 2 | `nice -n 5 $PY $E/p02_conversion_check.py` | 6 | 121 to 137 s (795 CPU s; `--skip-rerun` leaves out the frozen conversion: 2 s) | step 0, step 1, `conversion.jsonl` and `prep.jsonl` of the opened family, the csv of experiment 084, `results/084_opening1_diagnosis/linear_departure.json` | `conversion_check.json`, `conversion_check.md`, `conversion_141.csv`, `conversion_rerun.json` |
| 3 | `nice -n 5 $PY $E/p03_assess.py --boot 2000 --splits 500` | 1 | 63 to 67 s | steps 0, 1; `conversion.jsonl` of the opened family and of the pilot | `assess.json`, `assess.md` |
| 4 | `nice -n 5 $PY $E/p04_failures.py` | 1 | 1 s | steps 0, 1 | `failures.json`, `failures.md`, `failures_<set>.csv` |
| 5 | `nice -n 5 $PY $E/p05_proposals.py --sims 2000 --inner 300` | 1 | 28 to 30 s | steps 0, 1, 3 | `proposals.json`, `proposals.md` |

`pred_lib.py`: paths, label functions, S2 and its conversion, metrics. `rules_lib.py`: data
loader, the rules, fitting and scoring. Nothing integrates a neighbour. Step 1 integrates the
first-order variational equations of 353 measured orbits over one period each; step 2 imports the
frozen function `run_regular_test.conversion_work` read-only and runs it on the stored twist data
of the 141 orbits (it draws neighbours again and integrates nothing for long).

Checks of step 0 (`p00_check.json`): the label functions agree with
`rfi.neighbourhood.classify` on all 171,536 runs (0 differences under both labels); the tables
of linear stability against Y equal the frozen ones (78 / 63 / 0 / 276 primary,
115 / 26 / 27 / 249 departure bound off); rho_50 equals the csv of experiment 084 for all 141
orbits (largest relative difference 0); S2 recomputed by `pred_lib.s2_from_twist` equals the
stored S2 for all 353 orbits (largest relative difference 0). An independent recomputation of
the headline confusion tables from `orbits.json` and `orbit_quantities.json` alone (no code of
`rules_lib`) gave the same counts (not stored; the counts are in section 6).

What was not read: no sealed subset, no file under `data/*/sealed/`, no catalogue through any
loader, and of the opened family nothing beyond its 417 sampled orbits (`labels.jsonl` of the run
folder was not opened; the band populations come from `sample.json`).

## 5. The conversion (`conversion_check.md`, `conversion_check.json`, `conversion_141.csv`)

**Reproduction.** For the 141 orbits, S2 from the stored tau, omega, sigma; U from the stored
action unit; kappa_tot from the stored rows of `conversion.jsonl`; and rho_S2 all equal the
columns of `q1_linearly_stable_orbits.csv` (largest relative difference 0 for each). U equals
period x |energy| of the stored orbit to 4.2e-13. The frozen function `conversion_work`, run
again on the stored twist data, returned kappa_tot identical to the stored value for 141 of 141
orbits.

**kappa_tot of experiment 084 needs the draw, in two ways.**

1. It is a mean over 288 random neighbours of a quantity with a long tail (mean / median of the
   draw: median 2.5 over the orbits, up to 149).
2. It averages over all nine rungs, including rho = 0.03 and 0.1, where the displacement is not
   small and the first-order amplitude is not meaningful. Over the 141 orbits the ratio of
   kappa_tot (nine rungs) to the same mean over the rungs <= 1e-3 has median 1.05, 5 % to 95 %
   0.78 to 2.57, maximum 78; for 16 orbits it exceeds 2. At those rungs the value also depends
   on components of the mode vectors along the flow and the rotation: the same draw with mode
   vectors from the monodromy matrix agrees with the stored value to a factor 1.006 at
   rho = 1e-5 and differs by up to a factor 35 at rho = 0.1 (Krein signs equal to the stored
   ones for 141 of 141; eigenvector residual at most 1.9e-13).

**The version from the orbit alone** is kappa_exact (section 3.1). Quadrature: on every second
phase it changes by at most 9.1e-6 (opened), 3.0e-9 (R4), 0.013 (R2b), 1.2e-11 (pilot1),
2.7e-9 (pilot2).

| ratio over the 141 orbits | 5 % | median | 95 % | max |
|---|---|---|---|---|
| kappa_tot (084) / kappa_exact | 0.68 | 0.98 | 2.40 | 65.6 |
| kappa of the draw, rungs <= 1e-3 / kappa_exact | 0.63 | 0.84 | 1.83 | 2.71 |
| kappa_exact / kappa_q50 | 2.43 | 2.64 | 3.13 | 3.65 |
| kappa_q90 / kappa_q50 | 4.37 | 4.68 | 6.16 | 7.07 |

Because kappa_exact / kappa_q50 is nearly the same for every orbit, changing between the mean and
the median is close to changing c by the factor sqrt(2.64) = 1.62.

**Against the measured radius (141 orbits; ratio = measured rho_50 / predicted, on the orbits
whose rho_50 is inside the ladder):**

| conversion | label | Spearman, 141 | inside | median ratio | spread (factor, 1 sd) | within a factor 2 of the prediction |
|---|---|---|---|---|---|---|
| draw (084) | primary | 0.919 | 113 | 1.26 | 2.24 | 0.71 |
| draw (084) | departure bound off | 0.913 | 137 | 1.31 | 2.01 | 0.73 |
| exact | primary | 0.931 | 113 | 1.17 | 2.19 | 0.74 |
| exact | departure bound off | 0.922 | 137 | 1.24 | 1.89 | 0.76 |
| q50 | primary | 0.932 | 113 | 0.72 | 2.18 | 0.79 |
| q50 | departure bound off | 0.924 | 137 | 0.77 | 1.88 | 0.78 |
| none: sqrt(S2) | primary | 0.894 | 113 | 0.47 | 2.46 | 0.40 |
| none: sqrt(S2) | departure bound off | 0.901 | 137 | 0.45 | 2.07 | 0.36 |

The first two rows reproduce the numbers of experiment 084 (1.26; 77 % within a factor 2 of
1.26 times the prediction, here in the column of `conversion_check.md` "within a factor 2 of the
median ratio"). The Spearman values of this table use the coded value for a censored radius and
are not the 0.894 and 0.901 of `REPORT.md`, which are for S2 itself.

## 6. The rule against Z and Y (`assess.md` sections A and B, `assess.json`)

Abstentions: opened 0 of 417, R4 0 of 48, R2b 0 of 101, pilot2 0 of 72, pilot1 1 of 32 (verdict
undecided, twist status "not elliptic"). These sets were built from orbits that already had a
verdict and a twist, so the counts say little about a fresh catalogue: among the 971 records
behind R2b the twist was usable for 160 (`results/090_replication/R2b/set.json`).

Confusion tables are TP / FP / FN / TN ("positive" = the outcome is 1). c fitted = best on the 141
linearly stable orbits of the opened family (Z, pooled rungs): 1.07 (primary; bootstrap median
1.07, 95 % 1.03 to 1.70) and 1.54 (departure bound off; 1.37, 1.07 to 1.71) for the conversion
`exact`.

**Z, pooled over rungs, conversion `exact`.**

| set | label | c | linearly stable: TP / FP / FN / TN | balanced accuracy, linearly stable | all: TP / FP / FN / TN | balanced accuracy, all | balanced accuracy, all, weighted |
|---|---|---|---|---|---|---|---|
| opened | primary | 1 | 512 / 69 / 45 / 643 | 0.911 [0.894, 0.930] | 512 / 69 / 96 / 3076 | 0.910 [0.894, 0.926] | 0.952 [0.935, 0.967] |
| opened | primary | 1.07 | 517 / 70 / 40 / 642 | 0.915 [0.898, 0.933] | 517 / 70 / 91 / 3075 | 0.914 [0.898, 0.930] | 0.960 [0.945, 0.973] |
| opened | departure bound off | 1 | 575 / 6 / 58 / 630 | 0.949 [0.939, 0.960] | 575 / 6 / 232 / 2940 | 0.855 [0.833, 0.879] | 0.939 [0.921, 0.955] |
| opened | departure bound off | 1.54 | 606 / 29 / 27 / 607 | 0.956 [0.946, 0.965] | 606 / 29 / 201 / 2917 | 0.871 [0.848, 0.895] | 0.970 [0.957, 0.981] |
| R4 | both (identical) | 1 | 248 / 1 / 10 / 173 | 0.978 [0.966, 0.989] | (no linearly unstable orbits) | | |
| R4 | departure bound off | 1.54 | 253 / 24 / 5 / 150 | 0.921 [0.902, 0.941] | | | |
| R2b | primary | 1 | 167 / 5 / 235 / 502 | 0.703 [0.669, 0.740] | | | |
| R2b | departure bound off | 1 | 172 / 0 / 243 / 494 | 0.707 [0.675, 0.742] | | | |
| R2b | departure bound off | 1.54 | 205 / 4 / 210 / 490 | 0.743 [0.711, 0.776] | | | |
| pilot2 | primary | 1 | 81 / 5 / 13 / 61 | 0.893 [0.854, 0.931] | 81 / 5 / 13 / 261 | 0.921 [0.881, 0.957] | 0.952 [0.922, 0.980] |
| pilot2 | departure bound off | 1 | 83 / 3 / 14 / 60 | 0.904 [0.869, 0.939] | 83 / 3 / 21 / 253 | 0.893 [0.850, 0.932] | 0.951 [0.921, 0.979] |
| pilot2 | departure bound off | 1.54 | 88 / 12 / 9 / 51 | 0.858 [0.815, 0.900] | 88 / 12 / 16 / 244 | 0.900 [0.856, 0.938] | 0.953 [0.928, 0.975] |
| pilot1 | both | 1 | 155 / 0 / 0 / 0 | undefined: every pair has Z = 1; all 155 predicted right | | | |

Balanced accuracy weighted to the family, linearly stable orbits of the opened family, c = 1:
0.907 [0.883, 0.932] (primary), 0.940 [0.922, 0.956] (departure bound off).

The other conversions at c = 1, linearly stable orbits (opened primary / opened departure bound
off / R4 / R2b off / pilot2 off): draw (084) 0.907 / 0.943 / 0.979 / 0.707 / 0.899; q50
0.905 / 0.952 / 0.936 / 0.742 / 0.877; FM q50 0.904 / 0.951 / 0.897 / 0.756 / 0.866. On the
opened family the four conversions cannot be told apart at c = 1 (paired differences of `exact`
minus each of the others between -0.003 and +0.008, every interval including 0; `assess.json`,
key `C_baselines_in_sample`); on R4 and pilot2 `exact` and `draw` are ahead of `q50` and
`FM q50`.

**Z per rung, opened family, departure bound off, `exact`, c = 1** (linearly stable: TP / FP / FN
/ TN; linearly unstable: FN / TN):

| rung | linearly stable | balanced accuracy, linearly stable | linearly unstable | balanced accuracy, all | all, weighted |
|---|---|---|---|---|---|
| 1e-5 | 137 / 1 / 0 / 3 | 0.875 | 28 / 248 | 0.913 | 0.997 |
| 3e-5 | 126 / 1 / 3 / 11 | 0.947 | 28 / 248 | 0.899 | 0.974 |
| 1e-4 | 120 / 0 / 6 / 15 | 0.976 | 29 / 247 | 0.887 | 0.958 |
| 3e-4 | 102 / 1 / 11 / 27 | 0.933 | 30 / 246 | 0.855 | 0.905 |
| 1e-3 | 68 / 2 / 14 / 57 | 0.898 | 28 / 248 | 0.806 | 0.851 |
| 3e-3 | 22 / 1 / 22 / 96 | 0.745 | 28 / 248 | 0.651 | 0.743 |
| 1e-2 | 0 / 0 / 2 / 139 | 0.500 | 3 / 273 | 0.500 | 0.500 |
| 3e-2, 1e-1 | 0 / 0 / 0 / 141 | one class | 0 / 276 | one class | one class |

Under the primary label the same table has many false yes at the small rungs (25, 20, 15 at
1e-5, 3e-5, 1e-4) because 28 linearly stable orbits have a share below 1/2 already at 1e-5 under
that label; the per-rung tables of every set, label and of c fitted are in `assess.md`.

**Y at rho = 1e-4** (rule: c_Y x rho_S2 >= 1e-4), linearly stable orbits:

| set | label | conversion, c_Y | TP / FP / FN / TN | balanced accuracy, linearly stable | balanced accuracy, all |
|---|---|---|---|---|---|
| opened | primary | exact, 1 | 78 / 42 / 0 / 21 | 0.667 [0.618, 0.722] | 0.938 [0.924, 0.952] |
| opened | primary | exact, 0.147 (fitted) | 72 / 10 / 6 / 53 | 0.882 [0.824, 0.934] | 0.947 [0.913, 0.975] |
| opened | primary | q90, 1 | 78 / 36 / 0 / 27 | 0.714 [0.661, 0.772] | 0.947 [0.933, 0.960] |
| opened | departure bound off | exact, 1 | 113 / 7 / 2 / 19 | 0.857 [0.769, 0.944] | 0.885 [0.857, 0.913] |
| opened | departure bound off | exact, 0.538 (fitted) | 109 / 1 / 6 / 25 | 0.955 [0.904, 0.988] | 0.882 [0.853, 0.910] |
| opened | departure bound off | q90, 1 | 110 / 4 / 5 / 22 | 0.901 [0.828, 0.968] | 0.880 [0.850, 0.908] |
| R4 | both | exact, 1 | 48 / 0 / 0 / 0 | undefined: every orbit has Y = 1; all 48 right | |
| R2b | primary | exact, 1 | 19 / 12 / 13 / 57 | 0.710 [0.608, 0.808] | |
| R2b | departure bound off | exact, 1 | 25 / 6 / 26 / 44 | 0.685 [0.605, 0.770] | |
| pilot2 | departure bound off | exact, 1 | 25 / 2 / 1 / 4 | 0.814 [0.607, 1.000] | 0.941 [0.879, 0.989] |
| pilot2 | departure bound off | q90, 1 | 25 / 1 / 1 / 5 | 0.897 [0.700, 1.000] | 0.952 [0.896, 1.000] |
| pilot1 | both | exact, 1 | 31 / 0 / 0 / 0 | undefined: every orbit has Y = 1; all 31 right | |

The fitted c_Y differs by a factor 3.7 between the two labels (0.147 and 0.538): under the
primary label Y = 0 is mostly decided by the departure condition, which S2 does not describe.

## 7. Baselines on the opened family (`assess.md` section C)

Differences are "S2 rule (`exact`, c = 1, no fitted number) minus the row". Positive favours the
S2 rule. In-sample: paired bootstrap, 141 linearly stable orbits. Split: mean over 500 half
splits of the difference on the test half, with the 2.5 % and 97.5 % points over the splits.

**Outcome Z, pooled rungs, departure bound off.**

| rule | fitted numbers | balanced accuracy (141) | difference, in-sample | difference, half splits | balanced accuracy, weighted to the family | difference, weighted |
|---|---|---|---|---|---|---|
| S2 exact, c = 1 | none | 0.949 [0.939, 0.960] | | | 0.940 | |
| S2 exact, c fitted (1.54) | 1 | 0.956 [0.946, 0.965] | -0.006 [-0.017, 0.005] | -0.002 [-0.008, 0.009] | 0.960 | -0.021 [-0.037, -0.004] |
| S2 exact, a and b fitted (0.86, 0.92) | 2 | 0.958 [0.949, 0.968] | -0.009 [-0.019, 0.002] | -0.002 [-0.010, 0.008] | 0.965 | -0.026 [-0.040, -0.012] |
| sqrt(S2), a fitted (0.50) | 1 | 0.942 [0.932, 0.953] | 0.007 [-0.005, 0.019] | 0.013 [0.003, 0.027] | 0.951 | -0.012 [-0.031, 0.007] |
| (i) single radius (r* = 0.0017) | 1 | 0.871 [0.855, 0.887] | 0.079 [0.058, 0.099] | 0.079 [0.058, 0.098] | 0.904 | 0.035 [0.010, 0.059] |
| (ii) a x margin^b (9.8e-4, -0.08) | 2 | 0.879 [0.863, 0.896] | 0.071 [0.051, 0.090] | 0.079 [0.057, 0.106] | 0.921 | 0.019 [-0.005, 0.041] |
| (iii) a x (largest twist entry)^b (0.66, -0.86) | 2 | 0.938 [0.927, 0.949] | 0.012 [0.000, 0.023] | 0.021 [0.008, 0.035] | 0.966 | -0.027 [-0.045, -0.009] |
| (iii) a x delta4^b (0.0011, 0.02) | 2 | 0.883 [0.869, 0.897] | 0.066 [0.049, 0.084] | 0.073 [0.054, 0.095] | 0.919 | 0.020 [-0.006, 0.046] |
| (iv) a x L^b (0.0142, -1.68) | 2 | 0.944 [0.931, 0.957] | 0.005 [-0.008, 0.019] | 0.014 [-0.001, 0.031] | 0.950 | -0.010 [-0.035, 0.014] |
| (v) logistic | 6 | 0.885 [0.869, 0.900] | 0.065 [0.046, 0.083] | 0.071 [0.050, 0.093] | 0.926 | 0.014 [-0.011, 0.040] |

**Outcome Z, pooled rungs, primary label.**

| rule | balanced accuracy (141) | difference, in-sample | difference, half splits | difference, weighted |
|---|---|---|---|---|
| S2 exact, c = 1 | 0.911 [0.894, 0.930] | | | |
| (i) single radius | 0.824 [0.803, 0.845] | 0.087 [0.068, 0.107] | 0.087 [0.066, 0.105] | 0.058 [0.031, 0.084] |
| (ii) a x margin^b | 0.831 [0.810, 0.853] | 0.080 [0.062, 0.099] | 0.090 [0.068, 0.114] | 0.044 [0.016, 0.070] |
| (iii) a x (largest twist entry)^b | 0.907 [0.890, 0.924] | 0.004 [-0.010, 0.019] | 0.012 [-0.001, 0.029] | -0.015 [-0.036, 0.009] |
| (iii) a x delta4^b | 0.834 [0.812, 0.855] | 0.078 [0.060, 0.095] | 0.086 [0.067, 0.110] | 0.044 [0.017, 0.069] |
| (iv) a x L^b (0.053, -2.74) | 0.927 [0.912, 0.941] | -0.016 [-0.031, 0.002] | -0.010 [-0.028, 0.008] | -0.029 [-0.052, -0.003] |
| (v) logistic | 0.854 [0.834, 0.873] | 0.057 [0.038, 0.076] | 0.071 [0.046, 0.106] | 0.007 [-0.024, 0.039] |

**Outcome Y, linearly stable orbits (141), in-sample; difference = S2 exact, c_Y = 1 minus row.**

| rule | departure bound off: balanced accuracy | difference | primary: balanced accuracy | difference |
|---|---|---|---|---|
| S2 exact, c_Y = 1 | 0.857 [0.769, 0.944] | | 0.667 [0.618, 0.722] | |
| S2 exact, c_Y fitted | 0.955 [0.904, 0.988] | -0.098 [-0.184, -0.019] | 0.882 [0.824, 0.934] | -0.216 [-0.281, -0.148] |
| (i) linear stability alone | 0.500 | 0.357 [0.269, 0.444] | 0.500 | 0.167 [0.118, 0.222] |
| (ii) margin | 0.728 [0.633, 0.822] | 0.129 [0.017, 0.245] | 0.596 [0.540, 0.648] | 0.070 [0.012, 0.135] |
| (iii) largest twist entry | 0.937 [0.887, 0.977] | -0.081 [-0.170, -0.001] | 0.923 [0.878, 0.965] | -0.257 [-0.318, -0.192] |
| (iii) delta4 | 0.778 [0.690, 0.863] | 0.079 [-0.006, 0.162] | 0.639 [0.566, 0.713] | 0.028 [-0.043, 0.097] |
| (iv) L | 0.896 [0.833, 0.947] | -0.040 [-0.134, 0.056] | 0.979 [0.955, 1.000] | -0.313 [-0.366, -0.256] |
| (v) logistic | 0.742 [0.638, 0.829] | 0.115 [0.005, 0.231] | 0.791 [0.723, 0.857] | -0.125 [-0.199, -0.046] |

Reading, as expectations only:

- The S2 rule with no fitted number is ahead of the single radius, the margin, the resonance
  distance and the logistic model by 0.06 to 0.09 in balanced accuracy on the linearly stable
  orbits, in-sample and in half splits, under both labels.
- It is **not** separated from the linearised quantity L or from the largest twist entry, each
  with two fitted numbers: in-sample 0.005 [-0.008, 0.019] and 0.012 [0.000, 0.023] with the
  departure bound off; under the primary label L is ahead (-0.016 [-0.031, 0.002]). In half
  splits the S2 rule is ahead of L by 0.014 with the bound off (ahead in 96 % of the splits) and
  behind by 0.010 under the primary label.
- Weighted to the family (97 % of the linearly stable orbits lie in the top margin band) the
  lead over the single radius shrinks to 0.035 [0.010, 0.059] (bound off) and the fitted
  twist-entry rule is ahead of the S2 rule at c = 1 (-0.027 [-0.045, -0.009]).
- Fitting c adds nothing that survives a split (difference -0.002 in half splits).
- For Y the rule at c_Y = 1 is behind every rule that fits its threshold on the same data; under
  the primary label L alone gives 0.979.

## 8. Transfer (`assess.md` section D)

Fitted on one set, scored on another, nothing refitted. Balanced accuracy of Z on the linearly
stable orbits of the scoring set, departure bound off:

| rule | fitted on opened: on R4 | on R2b | on pilot2 | fitted on R4: on opened | fitted on R2b: on opened | fitted on pilot2: on opened |
|---|---|---|---|---|---|---|
| S2 exact, c = 1 (nothing fitted) | 0.98 [0.97, 0.99] | 0.71 [0.68, 0.74] | 0.90 [0.87, 0.94] | 0.95 | 0.95 | 0.95 |
| S2 exact, c fitted | 0.92 (c = 1.54) | 0.74 | 0.86 | 0.95 (c = 0.96) | 0.80 (c = 12.5) | 0.95 (c = 1.02) |
| (i) single radius | 0.94 | 0.80 | 0.81 | 0.87 | 0.85 | 0.87 |
| (ii) margin | 0.94 | 0.80 | 0.81 | 0.87 | 0.85 | 0.83 |
| (iii) largest twist entry | 0.94 | 0.55 | 0.85 | 0.91 | 0.52 | 0.89 |
| (iii) delta4 | 0.94 | 0.78 | 0.84 | 0.88 | 0.82 | 0.86 |
| (iv) L | 0.91 | 0.65 | 0.80 | 0.91 | 0.81 | 0.88 |
| (v) logistic | 0.50 | 0.50 | 0.50 | 0.74 | 0.82 | 0.71 |

Paired differences "S2 exact, c = 1 minus row", everything fitted on the opened family, bound off:
on R4 +0.041 [0.021, 0.063] (single radius), +0.033 [0.013, 0.051] (twist entry), +0.065
[0.040, 0.089] (L); on pilot2 +0.092 [0.035, 0.151], +0.054 [0.021, 0.084], +0.104
[0.042, 0.165]; on R2b **-0.089 [-0.126, -0.051]** (single radius), -0.096 [-0.133, -0.059]
(margin), +0.159 [0.132, 0.188] (twist entry), +0.055 [0.022, 0.089] (L). The primary label gives
the same signs (`assess.md`).

- Within the three sets of `liliao_large` (opened, R4, pilot2; 2,000 periods) the rule with no
  fitted number keeps its accuracy and every fitted baseline loses some. The c fitted on each of
  them is 1.54 (opened; 1.07 under the primary label), 0.96 (R4) and 1.02 (pilot2).
- On R2b the rule at c = 1 says no far too often (243 false no, 0 false yes with the bound off)
  and a single radius does better. The c fitted on R2b is 12.5. Section 9 shows that this goes
  with a horizon too short for the slow stability angle.
- Y: R4 and pilot1 hold no orbit with Y = 0. On R2b the rule at c_Y = 1 has balanced accuracy
  0.69 [0.60, 0.77] (bound off), ahead of every transferred baseline (differences +0.15 to
  +0.32); on pilot2 0.81 [0.61, 1.00] with 6 orbits of Y = 0.

## 9. Where the rule fails (`failures.md`, `failures.json`, `failures_<set>.csv`)

Rule `exact`, c = 1. Ratio = measured rho_50 / rho_S2; above 1 means the rule is too strict.

| set, label | inside the ladder | median ratio | spread (dex) | off by more than a factor 3 | of which too strict / too generous | rungs wrong (false no / false yes) |
|---|---|---|---|---|---|---|
| opened, departure bound off | 137 of 141 | 1.24 | 0.28 | 17 | 16 / 1 | 64 of 1,269 (58 / 6) |
| opened, primary | 113 of 141 | 1.17 | 0.34 | 42 | 10 / 32 | 114 of 1,269 (45 / 69) |
| R4, both | 48 of 48 | 1.02 | 0.21 | 2 | 2 / 0 | 11 of 432 (10 / 1) |
| R2b, departure bound off | 95 of 101 | 7.30 | 1.00 | 63 | 63 / 0 | 243 of 909 (243 / 0) |
| pilot2, departure bound off | 29 of 32 | 0.98 | 0.61 | 8 | 8 / 0 | 17 of 160 (14 / 3) |

**Opened family, departure bound off: the errors are one-sided (too strict) and sit where S2 is
given by a resonance of order 3 or 4 that involves both modes.**

| group | orbits | too strict | too generous | median ratio |
|---|---|---|---|---|
| S2 from a resonance of order 1 | 12 | 0 | 1 | 0.86 |
| order 2 | 20 | 0 | 0 | 0.92 |
| order 3 | 67 | 9 | 0 | 1.33 |
| order 4 | 42 | 7 | 0 | 1.46 |
| resonance involves one mode | 50 | 2 | 1 | 0.98 |
| resonance involves both modes | 91 | 14 | 0 | 1.34 |
| (1, 2) = 1 | 39 | 7 | 0 | 1.54 |
| (2, 2) = 1 | 7 | 4 | 0 | 3.42 |
| (0, 2) = 1 | 20 | 0 | 0 | 0.92 |
| another resonance within a factor 2 of S2 in action: yes | 99 | 6 | 1 | 1.12 |
| no (S2 from an isolated resonance) | 42 | 10 | 0 | 1.65 |
| near-degenerate twist (eigenvalue ratio of tau below 0.01) | 9 | 0 | 1 | 0.84 |
| eigenvalue ratio 0.01 to 0.1 | 28 | 5 | 0 | 1.23 |
| eigenvalue ratio above 0.1 | 104 | 11 | 0 | 1.26 |
| condition number of the normalising transformation above 100 | 17 | 3 | 1 | 1.29 |
| below 30 | 77 | 7 | 0 | 1.24 |
| margin band st1 / st2 / st3 / st4 | 13 / 32 / 32 / 64 | 3 / 3 / 0 / 10 | 0 / 1 / 0 / 0 | 0.96 / 1.09 / 1.25 / 1.33 |

Rank correlation of log(ratio) with: the order of the resonance +0.48; the ratio of the second
smallest resonance action to S2 +0.62; margin +0.24; eigenvalue ratio of tau +0.21; condition
number -0.04; kappa +0.03; L 0.00. So the rule is too strict mainly when one isolated resonance
of order 3 or 4 sets S2 (reaching such a resonance does not end regular motion for half of the
neighbours); twist conditioning, a near-degenerate twist and the margin band are not what the
failures have in common. The ten worst orbits in each direction, with the resonance, mode,
distance, Krein signs, angles, conditioning, kappa and L of each, are in `failures.md`; the three
worst with the bound off are 0.996_0.984 (st1, (1, 2) = 1, ratio 18), 1.049_1.131 (st4,
(2, 2) = 1, ratio 15) and 1.035_1.039 (st1, (1, 2) = 1, ratio 14).

Keeping resonances up to another order does not help in a consistent way (balanced accuracy of Z
at c = 1, linearly stable orbits, bound off; orders kept 2 / 3 / 4 / 5): opened 0.949 / 0.962 /
0.949 / 0.931; R4 0.901 / 0.953 / 0.978 / 0.946; pilot2 0.861 / 0.888 / 0.904 / 0.866. Order 4,
the registered S2, is best or near best.

**Opened family, primary label:** 32 orbits too generous, 25 of them with rho_50 below the
ladder; 25 of the 28 orbits with a linear departure share above 0.5 are among them. This is the
flaw of the label (`REPORT.md` section 5), not something S2 describes.

**R2b: the disagreement goes with the horizon.** Let "turns" = omega_1 x N, the number of turns
the slower stability angle makes within the measurement horizon.

| set (bound off) | turns below 4: orbits, balanced accuracy, median ratio | 4 to 20 | 20 or more |
|---|---|---|---|
| R2b | 35, 0.578, 119 | 28, 0.748, 8.0 | 38, 0.851, 2.1 |
| pilot2 | 8, 0.781, 2.4 | 11, 0.919, 1.8 | 13, 0.966, 1.2 |
| R4 | none | 6, 0.933, 1.8 | 42, 0.984, 0.99 |
| opened | 3, one class | 4, 0.984, 0.83 | 134, 0.950, 1.25 |

In R2b the rank correlation of log(ratio) with the turns is -0.61 and with the number of beats of
the resonance that gives S2 (d_k x N) -0.69; the 27 orbits whose S2 comes from (1, 0) = 0 have a
median ratio of 124. Where the horizon holds fewer than about 20 turns of the slower angle, the
measurement has not had time to show what the rule predicts, and the rule is too strict. Even
with 20 or more turns the R2b ratio (2.1) is above that of the other sets.

## 10. How much of the pooled-rung accuracy is trivial (`proposals.md` section T)

Opened family, rule `exact`, c = 1.

| quantity | primary | departure bound off |
|---|---|---|
| (orbit, rung) pairs of all 417 orbits | 3,753 | 3,753 |
| of which from linearly unstable orbits (every rule says no) | 2,484 (66 %); Z = 1 on 51 | 2,484; Z = 1 on 174 |
| rungs on which no orbit has Z = 1 | 0.03, 0.1 | 0.03, 0.1 |
| accuracy of "no everywhere" | 0.838 | 0.785 |
| balanced accuracy, all: best single radius with the verdict | 0.910 | 0.854 |
| balanced accuracy, all: S2 rule | 0.910 | 0.855 |
| ceiling of balanced accuracy, all, for any rule that says no for every linearly unstable orbit | 0.958 | 0.892 |
| balanced accuracy, linearly stable only: best single radius | 0.824 | 0.871 |
| balanced accuracy, linearly stable only: S2 rule | 0.911 | 0.949 |
| pairs of linearly stable orbits within half a decade of the orbit's measured radius ("near") | 254 of 1,269 | 278 of 1,269 |
| accuracy on near pairs: S2 rule / single radius | 0.713 / 0.594 | 0.799 / 0.640 |
| accuracy on far pairs: S2 rule / single radius | 0.960 / 0.867 | 0.992 / 0.935 |
| balanced accuracy on the rungs where 10 % to 95 % of the linearly stable orbits have Z = 1: S2 rule / single radius | 0.843 / 0.660 (1e-5 to 3e-3) | 0.931 / 0.742 (3e-5 to 3e-3) |

Said plainly: **on all orbits pooled over rungs the S2 rule adds nothing measurable to "the
verdict plus one radius for everybody" (0.910 against 0.910; 0.855 against 0.854).** Two thirds
of the pairs come from linearly unstable orbits, two rungs are empty, and with the departure
bound off the 174 pairs of linearly unstable orbits with Z = 1 cap every such rule at 0.892. The
rule's content is on the linearly stable orbits, and there on the one or two rungs next to each
orbit's radius: 56 of its 64 errors (bound off) are on those near pairs, where it is right 80 %
of the time against 64 % for the single radius. A test must therefore score the linearly stable
orbits apart and compare with the single radius.

Linearly unstable orbits: 0 of 276 have Y = 1 under the primary label and 27 of 276 with the
bound off (weighted share 7.2e-4; by margin band 4 of 7, 18 of 45, 4 of 64, 1 of 64, 0 of 96 from
the band nearest zero to the farthest). The frozen tables give the same count and weighted share
(`results/080_lockbox/liliao_large__nonhier135445/analysis/tables.md`, line 118).

## 11. Simulated pass marks (`proposals.md` section P, `proposals.json`)

A fresh sample of n linearly stable and n linearly unstable orbits is simulated by drawing with
replacement from the 141 + 276 measured orbits, 2,000 times for each n. Design S: orbits drawn
uniformly from the sample of opening 1 (margin bands 13 / 32 / 32 / 64). Design W: drawn with
probability proportional to the sampling weight (the family as it is). Comparator: the best
single radius, refitted on every simulated sample and inside each of the 300 bootstrap
replicates that give the lower bound of the difference. The 20th percentile of a statistic is
the pass mark that an effect of the size seen here meets with probability 0.8.

**Design S (by margin band).** 20th percentile at n = 48 / 64 / 100 (median in brackets):

| statistic | departure bound off | primary |
|---|---|---|
| Z, linearly stable, pooled: balanced accuracy of the S2 rule | 0.941 / 0.942 / 0.944 (0.950) | 0.899 / 0.900 / 0.902 (0.912) |
| Z, linearly stable: S2 rule minus best single radius | 0.061 / 0.064 / 0.067 (0.078) | 0.071 / 0.073 / 0.076 (0.086) |
| Z, linearly stable: bootstrap lower bound (2.5 %) of that difference | 0.025 / 0.032 / 0.042 | 0.036 / 0.043 / 0.052 |
| Z, linearly stable: S2 rule minus a x L^b (a, b frozen) | -0.005 / -0.004 / -0.001 (0.005) | -0.028 / -0.027 / -0.025 (-0.015) |
| Z, all (n + n): balanced accuracy of the S2 rule | 0.878 / 0.881 / 0.885 | 0.910 / 0.911 / 0.912 |
| Y, linearly stable: balanced accuracy, exact, c_Y = 1 | 0.792 / 0.799 / 0.810 (0.86) | 0.625 / 0.628 / 0.636 |
| Y, linearly stable: balanced accuracy, q90, c_Y = 1 | 0.847 / 0.854 / 0.862 (0.90) | 0.667 / 0.673 / 0.683 |
| Y, linearly stable: balanced accuracy, exact, c_Y = 0.5 (fitted here) | 0.921 / 0.924 / 0.930 | 0.694 / 0.700 / 0.707 |
| Y: exact 95 % lower bound of the share with Y = 1 among linearly stable orbits for which the rule says yes, exact, c_Y = 1 | 0.799 / 0.824 / 0.853 | 0.445 / 0.473 / 0.509 |
| the same, q90, c_Y = 1 | 0.836 / 0.858 / 0.886 | 0.479 / 0.507 / 0.543 |
| linearly stable orbits with Y = 0 in the sample (count) | 7 / 9 / 15 | 18 / 25 / 41 |

Probability of meeting candidate marks, design S, n = 48 / 64 / 100:

| candidate mark | departure bound off | primary |
|---|---|---|
| Z: balanced accuracy >= 0.93 | 0.968 / 0.987 / 0.996 | 0.120 / 0.091 / 0.037 |
| Z: balanced accuracy >= 0.90 | 1.000 / 1.000 / 1.000 | 0.781 / 0.799 / 0.842 |
| Z: balanced accuracy >= 0.88 | 1.000 / 1.000 / 1.000 | 0.975 / 0.986 / 0.998 |
| Z: difference to the single radius >= 0.04 and its bootstrap lower bound > 0 | 0.970 / 0.993 / 0.998 | 0.993 / 0.998 / 1.000 |
| Z: bootstrap lower bound of the difference to the single radius > 0 | 0.987 / 0.999 / 1.000 | 0.999 / 1.000 / 1.000 |
| Z: bootstrap lower bound of the difference to a x L^b > 0 | 0.087 / 0.084 / 0.108 | 0.002 / 0.001 / 0.000 |
| Y: lower bound of the yes-share >= 0.80, exact, c_Y = 1 | 0.785 / 0.910 / 0.985 | 0.000 / 0.000 / 0.000 |
| Y: lower bound of the yes-share >= 0.75, exact, c_Y = 1 | 0.964 / 0.987 / 1.000 | 0.001 / 0.001 / 0.000 |
| Y: lower bound of the yes-share >= 0.80, q90, c_Y = 1 | 0.937 / 0.986 / 0.999 | 0.000 / 0.000 / 0.000 |
| linearly unstable: exact 95 % upper bound of the unweighted share with Y = 1 <= 0.05 | 0.000 / 0.002 / 0.001 | 0.000 / 1.000 / 1.000 |

**Design W (proportional to the family), departure bound off.** Balanced accuracy of Z, linearly
stable: 20th percentile 0.931 / 0.932 / 0.934. Difference to the single radius: 0.019 / 0.022 /
0.025 (median 0.032), and its bootstrap lower bound is above 0 with probability 0.512 / 0.676 /
0.894. Under the primary label 0.927 / 0.980 / 0.998. In a sample drawn in proportion to the
family the linearly stable orbits are nearly all of the top margin band, their radii are close
together, the single radius is already good (0.90), and a comparison with it has little power
below n = 100. Under design W no simulated sample holds a linearly unstable orbit with Y = 1.

Limits of these numbers: they resample the data on which the rule and its conversion were chosen,
so they assume that a fresh sample behaves like the measured one; an orbit can enter a simulated
sample more than once; the label of the test is not known yet (run step 5 again with it,
section 3.4).

## 12. Proposal for the frozen test (development-phase recommendation)

**The rule, with no fitted number.** P(o, rho) = 1 when o is linearly stable by labeller A, its
twist status is "ok", and rho <= rho_S2(o) = sqrt(S2(o) x T|H| / (2 pi kappa_exact(o))); c = 1.
P = 0 for a linearly unstable orbit. Abstain for an undecided verdict or a twist that is not
"ok"; report the count. kappa_exact as in section 3.1 (monodromy eigenvectors, 2,048 phases in
stretched time, check on every second phase). This is the conversion of experiment 084 with its
mean taken exactly; it changes the median ratio of measured to predicted radius from 1.26 to
1.17 (primary) and from 1.31 to 1.24 (bound off).

Why c = 1 and not a fitted c: the fitted value is 1.07 or 1.54 depending on the label, 0.96 on
R4 and 1.02 on pilot2; it gains 0.004 to 0.006 in-sample, nothing in half splits, and the value
fitted with the bound off loses 0.06 on R4 and 0.05 on pilot2.

**Outcome: both, with Z as the one that decides.**

1. *Z, pooled over the nine rungs, on the linearly stable orbits of the fresh sample.* Bars,
   for a label that behaves like "departure bound off" and a sample drawn by margin band:
   (a) balanced accuracy at least 0.93 (expected 0.95; probability of passing 0.97 / 0.99 / 1.00
   at n = 48 / 64 / 100); (b) balanced accuracy minus that of the registered comparator at least
   0.04, with the 2.5 % bootstrap lower bound of the difference above 0 (expected 0.078;
   probability 0.97 / 0.99 / 1.00). For a label that behaves like the primary one, (a) would
   have to be 0.88 (probability 0.975 / 0.986 / 0.998); (b) can stay.
2. *Y per orbit, secondary and one-sided.* Among linearly stable orbits with P(o, 1e-4) = 1,
   the share with Y = 1 has an exact 95 % lower bound of at least 0.80 (bound off: 113 of 120
   here; probability 0.79 / 0.91 / 0.99; with 0.75: 0.96 / 0.99 / 1.00). A two-sided bar on Y
   is not recommended: a sample of 64 holds about 12 linearly stable orbits with Y = 0 (bound
   off; 7 at the 5th percentile), and the balanced accuracy of Y then has a 5 % to 50 % range
   of 0.74 to 0.86. If Y is to be predicted at the 0.9 level without a fitted number, the
   conversion with kappa_q90 (the 90th-percentile neighbour) fits that level better: 110 of
   114, lower-bound marks 0.84 / 0.86 / 0.89.
3. *Linearly unstable orbits.* Keep the frozen form of bar (ii) of H-regular (share with Y = 1,
   weighted to the family, exact upper bound at most 0.05), not an unweighted share: with the
   bound off 27 of 276 sampled linearly unstable orbits have Y = 1, nearly all in the two bands
   nearest zero, and an unweighted bar fails by design of the sample.
4. *Reported beside these, with no bar:* Z per rung; balanced accuracy on all orbits (on the
   417 measured orbits 0.855 with the bound off and 0.910 under the primary label, against 0.854
   and 0.910 for the single radius); the comparison with a x L^b at a = 0.0142, b = -1.68 (bound
   off; 0.0532, -2.74 primary), for which the expected difference is +0.005 (bound off) or
   -0.015 (primary) and no pass mark has power (0.09 to 0.11 at best).

**Registered comparator: the single radius,** "Z = 1 when linearly stable and rho <= r*", with r*
refitted on the test sample itself (the best of the ten possible cuts of the ladder). It is the
exact measure of the trivial part (section 10), it needs no number carried over from development
data, and refitting it on the test data gives it every advantage. The margin baseline (ii) is
within 0.01 of it on the linearly stable orbits of every set (0.017 above it when weighted to
the family) and adds little.

**Design conditions that the numbers above need.**

- Linearly stable orbits sampled by margin band as in opening 1, not in proportion to the family
  (section 11, design W).
- A horizon that holds at least about 20 turns of the slower stability angle (omega_1 x N >= 20),
  or such orbits reported apart: 134 of the 141 measured orbits of the opened family meet it at
  N = 2,000, 38 of 101 in R2b at its horizons (300 periods for 99 of the 101).
- The label fixed first; then step 5 run again with it to set bar (a).

**Weakest point.** The rule is not shown to need the twist. On the family that would carry the
test, a rule built from the linearised flow alone (a x L^b, two fitted numbers) does as well
(difference 0.005 [-0.008, 0.019] with the bound off, -0.016 [-0.031, 0.002] under the primary
label), and so does the largest twist entry alone. The proposed bars can show that the S2 rule
beats one radius for everybody; they cannot show that it beats L, and no affordable sample of
this family can (power at most 0.11 at n = 100). What separates S2 from L in the development
data is transfer without refitting (R4 +0.065, pilot2 +0.104, R2b +0.055 in balanced accuracy),
which a test inside one family does not exercise. Second: on R2b, the one set from another
source, the rule at c = 1 is beaten by a single radius (-0.089 [-0.126, -0.051]); the short
horizon explains much of it (section 9) but not all (ratio 2.1 where the horizon is long
enough), and no set with a long horizon outside `liliao_large` exists to check.

## 13. Limits

- Everything is in-sample or resampled from the sample. The conversion (`exact` in place of
  `draw`, the mean in place of the median) was chosen after seeing these data; since the mean
  and the median differ by a nearly constant factor 1.62, that choice is close to a choice of c
  between 0.62 and 1.
- One family (opened) carries sections 7, 10 and 11. R4 and pilot2 are the development family on
  which S2 was chosen. R2b is nearly one family (97 of 101 orbits), followed for 300 periods.
- The intervals treat orbits as independent; they are not (neighbouring mass points).
- Z and Y are measured with 16 to 64 neighbours per rung; near an orbit's radius Z is itself
  noisy, which bounds the accuracy any rule can reach on the near pairs. This bound was not
  estimated.
- Under the primary label 7 linearly stable orbits of the opened family and 18 of R2b have a Z
  that rises again at a larger rung; a rule of the form rho <= radius cannot follow that.
- The orbit-alone kappa is a first-order quantity (rho to 0). At rho of 0.01 and above the
  draw's displacement is corrected onto the energy level at second order and the first-order
  action is no longer what the neighbour has.
- kappa_q50, kappa_q90 and the frequency-map quantities depend on a fixed design of 512
  directions; on every second phase they change by at most 0.5 %.
- The frequency-map variant (`FM`) was computed but not developed further; it did no better.
- The twist data themselves (tau, omega, sigma) were taken as stored and not recomputed.
- Mode vectors come from a numerical eigen-decomposition of a non-normal 12 x 12 matrix with an
  eightfold eigenvalue 1; the check is the agreement with the stored draw at small rho
  (factor 1.006 at 1e-5) and with the stored Krein signs (353 of 353).
- Abstention was not exercised: these sets were chosen among orbits with a verdict and a twist.
- The simulated pass marks do not include the cost or the failure rate of the twist calculation
  on fresh orbits.

## 14. Files

| File (in `results/101_predictor_dev/`) | Content |
|---|---|
| `orbits.json` | one record per orbit of the five sets: verdict, margin, band, weight, stored twist data, S2 and what gives it, shares, Z, Y and rho_50 under each label |
| `neighbours_<set>.npz` | per-neighbour columns at the final horizon (input of the label functions) |
| `p00_check.json` | checks of step 0 |
| `orbit_quantities.json` | per linearly stable orbit: kappa of the draw (by rung), kappa_exact, quantiles, frequency-map quantiles, linear amplification, diagnostics |
| `conversion_check.json`, `.md`, `conversion_141.csv`, `conversion_rerun.json` | section 5 |
| `assess.json`, `assess.md` | sections 6 to 8: every confusion table, per rung, per set, per label; fitted numbers; bootstrap intervals; half splits; transfer |
| `failures.json`, `failures.md`, `failures_<set>.csv` | section 9 |
| `proposals.json`, `proposals.md` | sections 10 and 11 |

JSON keys `stable`, `unstable`, `stable_weighted`, `all`, `all_weighted` are population codes
(section 3.2). One row of `results/registry.csv` records this experiment.
