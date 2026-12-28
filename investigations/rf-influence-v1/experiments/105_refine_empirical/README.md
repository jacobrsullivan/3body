# Experiment 105: a least-theory search for a size estimate that transfers between sets (DEVELOPMENT PHASE, EXPLORATORY)

Written 25 December 2026. Units: G = 1. Iteration round 3 of 4. Paths are relative to the campaign
folder `investigations/rf-influence-v1`. Results folder: `results/105_refine_empirical/`.

**Status of everything in this folder: development-phase, exploratory.** Nothing here is a test and
nothing here is frozen. Every orbit used was measured before and its outcome was known. Every rule,
every form and every number below was chosen or fitted with those outcomes in view. Where a
candidate is scored, the score is an expectation for a later test on orbits not used here. No claim
of originality is made and nothing is rigorous (double precision, no interval arithmetic).

## 1. Purpose

Find, on development data only, an estimate of the radius of the regular region of a linearly
stable repeating orbit that predicts the measured radius with one formula and no number refitted per
family. This experiment takes the view "what do the data say with the least theory": it changes the
rules of the twist reach S2 one at a time, fits small closed forms and runs symbolic regression,
always fitting on one set and scoring on the others. It is meant as a ceiling and a check for two
theory-led attempts made at the same time by other agents (not read here).

Result in brief (all development-phase):

1. **No fitted expression transfers better than the unfitted twist reach.** Of 4,089 products of
   powers of at most three orbit quantities, each fitted on one set and scored on the four others,
   none has a smaller leave-one-set-out error than rho_S2 with no fitted number (section 6.3).
   Symbolic regression gives the same picture (section 6.4).
2. **No expression of the linearised flow alone transfers.** The best of 833 such products has a
   leave-one-set-out error of 0.85 decades against 0.32 for rho_S2; the fitted a L^b of experiment
   101 has per-set medians that differ by up to 2.6 decades (sections 6.1, 6.3, 6.4).
3. **The twist carries the transfer.** A radius built from the twist matrix and the conversion
   alone (no stability angle, no resonance) ranks the measured radius with a rank correlation of
   0.82 to 0.91 in every set, and for orbits whose two Krein signs are equal one constant fits all
   five sets: 0.257, 0.261, 0.267, 0.289, 0.246 (section 6.5). The resonance part of S2 adds
   accuracy inside the opened family and R4, and it is what goes wrong on R3.
4. **One rule change, with no tuned number, removes most of the misfit on R3:** count a pair
   (resonance k, mode j) only if mode j takes part in the resonance (k_j != 0). Called rho_self here.
   On R3 the median of measured / predicted goes from 1.88 to 1.29 and the rank correlation from
   0.33 to 0.72 (the coarse measured radii cap it near 0.75). On the opened family, R4 and R2b the
   scores move by 0.01 or less; on the pilot of roadmap_case2 it is slightly worse (section 6.6).
5. **Taken over all sets, the gain of rho_self over rho_S2 is small and not separated from zero**
   (pooled 68 % point of the absolute log error 0.277 against 0.309, difference -0.032
   [-0.069, +0.013]). It is separated on R3 alone. That is the honest size of the improvement.
6. **What limits the transfer** (section 6.7): on R3 the size estimate (which pair is counted), and
   for the rank correlation the coarse measured radii; not the conversion and not the horizon. On
   R2b the horizon.

Recommended candidate: rho_self (exact definition in section 8, code `candidate.py`, test
`test_candidate.py`). Its weakest point is in section 9.

## 2. Terms

- **Linearly stable.** Verdict of labeller A (`src/rfi/labels.py`) for displacements in the plane.
- **Neighbour, rung, ladder.** A neighbour is a motion started at distance rho from the orbit in the
  scale-free norm of `src/rfi/neighbourhood.py`. A rung is one measured distance; a ladder the list
  of rungs of a set.
- **Label.** Candidate "c" of experiment 100 (`experiments/100_label_repair/label_v2.py`, "label
  v2"): a neighbour is regular when it reaches the horizon with energy error at most 1e-9 and MEGNO
  at most 3, and its excursion is at most 3 times the excursion of the linearised motion.
- **Horizon N.** Number of periods after which a neighbour is read (2,000; in R2b 300 for 99 of 101
  orbits).
- **rho_50, "inside the ladder".** The distance at which the share of regular neighbours first falls
  through 1/2, interpolated in log rho (`results/104_dev_master/dev_orbits.parquet`, column
  `rho50_v2_final`). "Inside" means code 0 of `rho50_code_v2_final`; a radius below or above the
  ladder is "censored" and carries a coded value (smallest rung / 3, largest rung x 3).
- **Stability angles omega_1 <= omega_2** (turns per period), **Krein signs sigma_j** (+1 or -1),
  **twist matrix tau** (tau_hat = tau U is its scale-free form), **U = T |H|**: from
  `rfi.normal_form.analyse`, as stored in the master table.
- **Resonance k = (k1, k2), order, k0, d_k.** k0 is the whole number nearest to
  k1 omega_1 + k2 omega_2, d_k = k0 - (k1 omega_1 + k2 omega_2), order = |k1| + |k2|.
- **Pair (k, j), single-mode action, admissible.** For a resonance k and a mode j the signed action
  I = d_k / (tau^T k)_j is the action in mode j alone at which the shifted angles reach the
  resonance. The pair is admissible when I has the sign sigma_j (the "sign rule").
- **S2 (twist reach).** (1/U) x the smallest |I| over admissible pairs of order at most 4
  (`REPORT.md` section 3).
- **kappa_exact, kappa_1, kappa_2.** Mean first-order action of a displacement of unit size, total
  and per mode (`experiments/101_predictor_dev/README.md` section 3.1).
- **rho_S2** = sqrt(S2 U / (2 pi kappa_exact)): reference 1.
- **L.** Median linear transient amplification of experiment 084 (master table, column `L`).
  Reference 2 is a L^b with log10 a = -1.848417, b = -1.68, the values fitted on the opened family by
  experiment 101 (`results/101_predictor_dev/assess.json`, key
  `labels/departure_off/fits_opened/Z/(iv) a * L^b`).
- **Own-action pair ("self"), other-mode pair ("cross").** A pair (k, j) with k_j != 0, and one
  with k_j = 0 (the resonance does not involve the mode whose action is counted).
- **rho_self.** rho_S2 computed over own-action pairs only.
- **rho_tw** = sqrt(U / (2 pi kappa_exact max_ij |tau_hat_ij|)): the distance at which the largest
  twist entry, applied to the mean action of a displacement, shifts an angle by one turn.
- **rho_line2.** The radius of the second resonance line: as rho_S2, with the smallest admissible
  action that belongs to another resonance line than the first (master table,
  `line2_action_hat`).
- **Beats.** |d_k| N: how often the resonant combination goes round within the horizon.
- **Turns.** omega_1 N: turns of the slower stability angle within the horizon.
- **x.** log10(measured rho_50 / predicted radius). x > 0: the prediction is too strict.
- **Dex, decade.** A factor 10 in the radius; 0.30 dex is a factor 2.

## 3. What was read and what was not

- Read: `results/104_dev_master/dev_orbits.parquet` (441 rows) and `dev_neighbours.parquet` (only
  in step 5, the stored outcomes); `results/101_predictor_dev/assess.json` for the two frozen
  numbers of reference 2; the READMEs named in the task. Nothing was integrated and no twist was
  recomputed: every candidate is arithmetic on stored per-orbit quantities.
- `RFI_UNSEAL_LOCKBOX` was never set (`lib105.py` stops if it is). No catalogue was loaded, no file
  under `data/*/sealed/` was opened, no sealed subset was touched. Of the opened family only its
  141 linearly stable sampled orbits occur.
- The test orbits of the coming frozen test were not computed on: `lib105.load_orbits` searches
  `results/102_round3_sets/A_candidates.json` and `D_candidates.json` as text for id strings and
  asserts that none is among the 441 rows.
- The folders of the two other refinement agents were not read.

## 4. How to run

From the campaign folder, with `PY=.env/bin/python`, `E=experiments/105_refine_empirical`. One
thread per process; no bytecode kept (delete `$E/__pycache__` after a run). The machine was shared
(14 cores, load average 1.6 to 6.8 during the runs).

| Step | Command | Workers | Wall time here | Writes (in `results/105_refine_empirical/`) |
|---|---|---|---|---|
| 2 | `nice -n 5 $PY $E/e02_s2_variants.py --boot 1000` | 1 | 21 s | `s2_variants.md`, `.csv`, `.json`, `s2_grid.csv` |
| 3 | `nice -n 5 $PY $E/e03_power_forms.py` | 1 | 47 to 57 s | `power_forms.md`, `.json`, `power_forms_loso.csv` |
| 4 | `nice -n 5 $PY $E/e04_pysr.py --workers 5` | 5 | 96 to 126 s (368 CPU s) | `pysr/<fit>__<group>.json` (12 files), `pysr_fronts.csv`, `pysr.md`, `pysr_summary.json` |
| 5 | `nice -n 5 $PY $E/e05_limits.py --reps 300` | 1 | 6 s | `limits.md`, `.json` |
| 6 | `nice -n 5 $PY $E/e06_final.py --boot 1000 --pairs 1000` | 1 | 30 s | `final.md`, `.json`, `final_table.csv`, `final_orbits.csv`, `worst_orbits.csv` |
| 7 | `nice -n 5 $PY $E/e07_robustness.py` | 1 | 1 s | `robustness.md`, `.json` |
| test | `$PY -m pytest $E/test_candidate.py -q -p no:cacheprovider` | 1 | 1 s | nothing (6 tests pass) |

There is no step 1: `lib105.py` (loader, the scoring function) and `forms105.py` (candidate radii,
features) are libraries. Console output of each step: `e0N_console.log`. Seeds: 20261228
(`lib105.SEED`) for every bootstrap; `[20261228, 5]` for the resampling of neighbours;
`[20261228, 6]` for the paired bootstrap; pysr runs serially inside each job with
`deterministic=True, random_state=20261228`. Steps 3, 4 and 6 were run twice: `pysr_fronts.csv` and
`final_table.csv` came out byte-identical (SHA-256 compared, 25 December 2026).

## 5. The scoring function (`lib105.score`; used for every number of section 6)

Scoring sets: `opened` (141 orbits, 137 inside the ladder), `R4` (48, 48), `pilot2` (the pilot of
roadmap_case2: 32, 29), `R3` with the extended ladder of experiment 102 (48, 48), `R2b` (101, 95)
and `R2b_t20`, the orbits of R2b with at least 20 turns of the slower angle within the horizon
(38, 36). For a predicted radius per orbit:

- per set: median, 16 % and 84 % points of x over the orbits inside the ladder; the 68 % point of
  |x| (`abs_p68`: what the formula gets with no common factor removed); Spearman rank correlation
  between prediction and measured radius over all orbits of the set (coded value for a censored
  radius, as experiment 101 does) with a 95 % bootstrap interval over orbits; and the **near
  accuracy**: over the (orbit, measured rung) pairs with |log10(rung / measured rho_50)| <= 0.5, the
  share for which [rung <= predicted radius] equals [share of regular neighbours at the rung >= 1/2]
  (278, 96, 61, 130, 196, 74 pairs).
- transfer, over `opened`, `R4`, `pilot2`, `R3`, `R2b_t20`: the standard deviation and the range of
  the five per-set medians (`sd_med`, `range_med`); the common median of x pooled with the same
  total weight per set; the 68 % point of |x - common median| (`pooled_p68`); and the 68 % point of
  |x| (`pooled_abs_p68`). The same with all of R2b in place of `R2b_t20` is in the tables.
- A candidate with tuned numbers is scored with the numbers tuned on the opened family only. Its
  leave-one-set-out version fits on each set in turn and reports the mean, over the other transfer
  sets, of `abs_p68` (`loso_abs_p68`) and of |median x|.
- A censored radius does not enter the medians. Orbits with an undefined prediction are counted
  (`n_undef`) and left out; no reported candidate leaves an orbit of these sets undefined.
- Intervals treat the orbits of a set as independent. They are not (mass grids; 97 of the 101
  orbits of R2b are one family), so every interval is too narrow by an unknown amount.

As a ceiling, the measured radius itself as the prediction gets a near accuracy of 0.984 (mean over
the transfer sets; `s2_variants.md`, last row of table A); a radius re-read after resampling the
neighbours gets 0.91 to 0.96 (section 6.7).

## 6. Results

### 6.1 The two references (`final.md` section 2, `final_table.csv`)

| | opened | R4 | pilot2 | R3 | R2b | R2b_t20 |
|---|---|---|---|---|---|---|
| rho_S2: median x [16 %, 84 %] | +0.09 [-0.04, +0.41] | +0.01 [-0.14, +0.18] | -0.01 [-0.24, +0.43] | +0.27 [+0.12, +0.51] | +0.85 [+0.22, +2.24] | +0.32 [+0.04, +0.88] |
| rho_S2: Spearman [95 %] | 0.92 [0.88, 0.95] | 0.93 [0.86, 0.96] | 0.82 [0.58, 0.92] | 0.33 [0.04, 0.57] | 0.41 [0.24, 0.58] | 0.89 [0.79, 0.94] |
| rho_S2: near accuracy | 0.799 | 0.885 | 0.770 | 0.738 | 0.592 | 0.662 |
| a L^b: median x [16 %, 84 %] | +0.02 [-0.22, +0.31] | -0.30 [-0.55, +0.06] | -0.36 [-0.77, -0.03] | +1.04 [+0.82, +1.09] | -0.30 [-1.71, +2.14] | -1.51 [-2.06, -0.86] |
| a L^b: Spearman [95 %] | 0.80 [0.71, 0.87] | 0.15 [-0.16, 0.44] | 0.23 [-0.17, 0.57] | 0.35 [0.08, 0.58] | -0.29 [-0.46, -0.11] | 0.37 [0.02, 0.68] |
| a L^b: near accuracy | 0.795 | 0.740 | 0.672 | 0.623 | 0.566 | 0.541 |

Transfer: rho_S2 `sd_med` 0.151 [0.102, 0.250], `pooled_abs_p68` 0.309 [0.256, 0.352]; a L^b 0.916
and 1.025. The median ratios 10^x of rho_S2 reproduce the numbers the task quotes (1.24 opened,
1.02 R4, 1.88 R3; `s2_variants.json`, key `checks`). The quantity L does as well as rho_S2 inside
the opened family (near accuracy 0.795 against 0.799) and nowhere else.

### 6.2 The rules of S2 changed one at a time (`s2_variants.md` tables A to D)

Per-set median x, then the transfer scores (no tuned number in any row except where a number is
shown; those numbers were not tuned, they are a scan):

| change | opened | R4 | pilot2 | R3 | R2b_t20 | sd_med | pooled_abs_p68 | mean Spearman | mean near accuracy |
|---|---|---|---|---|---|---|---|---|---|
| none (rho_S2) | +0.09 | +0.01 | -0.01 | +0.27 | +0.32 | 0.151 | 0.309 | 0.78 | 0.771 |
| order cap 3 | +0.02 | -0.07 | -0.09 | +0.17 | +0.23 | 0.145 | 0.277 | 0.73 | 0.781 |
| order cap 5 | +0.18 | +0.12 | +0.28 | +0.36 | +0.55 | 0.169 | 0.519 | 0.78 | 0.694 |
| order cap 2 | -0.15 | -0.23 | -0.24 | +0.16 | -0.09 | 0.162 | 0.341 | 0.66 | 0.731 |
| sign rule off | +0.21 | +0.10 | +0.13 | +0.32 | +0.45 | 0.142 | 0.403 | 0.74 | 0.735 |
| kappa of the action mode in place of kappa_exact | -0.02 | -0.06 | -0.11 | +0.12 | +0.21 | 0.131 | 0.299 | 0.78 | 0.759 |
| mean-neighbour ray in place of single-mode actions | +0.01 | -0.07 | -0.12 | -0.30 | +0.22 | 0.190 | 0.309 | 0.68 | 0.715 |
| only resonances of one mode (k1 k2 = 0) | -0.04 | -0.05 | -0.02 | +0.16 | +0.07 | 0.092 | 0.271 | 0.67 | 0.759 |
| **own-action pairs only (rho_self)** | +0.09 | +0.01 | -0.01 | +0.11 | +0.32 | 0.131 | 0.277 | 0.85 | 0.792 |
| second resonance line (rho_line2) | -0.06 | -0.07 | -0.21 | +0.07 | +0.17 | 0.147 | 0.250 | 0.87 | 0.780 |
| drop resonances with fewer than 10 beats | +0.08 | +0.01 | -0.09 | +0.24 | +0.19 | 0.135 | 0.277 | 0.80 | 0.783 |
| drop resonances with fewer than 30 beats | +0.05 | -0.03 | -0.09 | +0.16 | +0.06 | 0.096 | 0.278 | 0.81 | 0.783 |
| normal-form radius S3 in place of S2 | -0.05 | +0.15 | +0.39 | -0.26 | +0.16 | 0.247 | 0.325 | 0.78 | 0.742 |
| S4 = min(S2, S3) | +0.14 | +0.17 | +0.39 | +0.27 | +0.40 | 0.120 | 0.410 | 0.77 | 0.734 |

What the table says:

- **Order cap.** 4 is at or near the best; 5 and 6 make every set too strict, 2 too generous. Cap 3
  helps the opened family and R3 and hurts R4 and the pilot (their limiting pairs are of order 4).
- **Sign rule.** Switching it off makes every set too strict. It stays.
- **Mode rule.** This is where the data move. The pairs that the measured radii contradict on R3
  are of one type only: order 1, one mode, the other mode's action ((1, 0) = 0 reached through
  the action of mode 2). 18 % of such pairs are passed by more than a factor 2 with half of the
  neighbours still regular, against 0 to 3 % for every other type of order up to 4 on R3
  (`s2_variants.md`, table C). rho_S2 takes that pair for 26 of the 48 orbits of R3 (median x 0.36,
  65 % above 0.3). Dropping other-mode pairs gives rho_self.
- **A grid of 336 rule combinations** (cap 3/4/5, sign on/off, four pair rules, two kappa rules,
  seven horizon rules; `s2_grid.csv`; 294 of them leave no orbit undefined): the 15 best by
  `pooled_abs_p68` lie between 0.233 and 0.256 and 12 of the 15 use the own-action rule. The
  surface is flat: once that rule is in, no further choice is separated from another.
- **Choosing the combination on one set alone** and scoring it on the others (table at the end of
  `s2_variants.md`): the chosen combination differs for every fitting set (cap 5 one-mode; cap 4
  sign off with a horizon floor; cap 3 own-action; ...), and its `pooled_abs_p68` is 0.299, 0.282,
  0.272, 0.242, 0.285, 0.355 for the fitting sets opened, R4, pilot2, R3, R2b_t20, R2b, against
  0.309 for rho_S2. Only the choice made on R3 (own-action pairs, cap 3) is clearly below it. So
  the own-action rule is a finding about R3, not a rule the other sets ask for.

### 6.3 Fitted small forms, leave-one-set-out (`power_forms.md`, `power_forms_loso.csv`)

29 positive quantities (17 of the linearised flow and the orbit: L, cond_V, margin, the angles and
their gaps, delta4, the kappas, scaled period, U, closest approach, mass ratio; 2 of the horizon; 10
that need the twist). Every product of powers of one, two or three of them was fitted by least
squares in logarithms on each of the five transfer sets and scored on the others: 4,089 forms.

| group | forms | best `loso_abs_p68` | median | best form |
|---|---|---|---|---|
| reference: rho_S2, no fitted number | | 0.316 | | |
| reference: rho_self, no fitted number | | 0.298 | | |
| one constant: c rho_tw / c rho_self / c rho_S2 / c kappa^-1/2 | 4 | 0.309 / 0.318 / 0.352 / 1.441 | | |
| linearised flow only | 833 | 0.846 | 1.904 | cond_V, margin, kappa_1 |
| uses the twist | 2,470 | 0.402 | 0.959 | L, eigenvalue ratio of tau, rho_self |
| uses the horizon (no twist) | 326 | 0.862 | | cond_V, kappa_1, turns |
| uses the twist and the horizon | 460 | 0.449 | | turns, rho_S2, second-line action |
| min(c1 rho_self, c2 rho_tw), three fitted constants | | 0.256 | | |

- **None of the 4,089 fitted products is below rho_S2 with no fitted number (0.316).** Fitting
  exponents buys accuracy inside a set and loses it on the others: the ten forms with the best
  in-sample fit (0.14 to 0.16) have leave-one-set-out errors of 0.50 to 1.47.
- **Linearised flow alone:** the best of 833 forms has 0.846, and its worst per-set median is off
  by 2.1 decades. With the fitted numbers of the opened family, the best linear form is off by a
  median factor 4.5 on R3 and 6.4 on R2b.
- A fitted constant in front of rho_S2 makes transfer worse (0.352 against 0.316): c = 1 is right.
- The only fitted family below the references is min(c1 rho_self, c2 rho_tw), 0.256 (section 6.5).

### 6.4 Symbolic regression (`pysr.md`, `pysr_fronts.csv`)

pysr 2.7.3 on log10 inputs, operators + - * / min max, L1 loss, complexity at most 12, 400
iterations, fitted on each of the five transfer sets and, as an in-sample ceiling, on all five at
once (`pooled5`). Two input groups: `lin` (14 quantities of the linearised flow and the orbit) and
`twist` (14 quantities, among them rho_S2, rho_self, rho_tw, rho_line2, the detuning of the S2
resonance, the S3 radius). Pareto fronts are in `pysr.md`; `other_abs_p68` is the mean `abs_p68` on
the transfer sets other than the fitting set.

| fitted on | group | most accurate in-sample: complexity, L1 in-sample, `other_abs_p68` | best on the other sets (hindsight): expression, `other_abs_p68` |
|---|---|---|---|
| opened | lin | 11, 0.272, 1.488 | `-2.279 - L`, 0.931 |
| opened | twist | 11, 0.161, 0.316 | `0.971 * rself`, 0.277 |
| R4 | lin | 11, 0.120, 2.038 | `-1.618 - condV`, 0.720 |
| R4 | twist | 7, 0.075, 0.470 | `rhoS2`, 0.354 |
| pilot2 | lin | 11, 0.107, 1.356 | `-1.723 - condV`, 0.748 |
| pilot2 | twist | 11, 0.068, 0.762 | `max(rhoS2, -3.449)`, 0.397 |
| R3 | lin | 7, 0.042, 2.230 | `min(-0.854, mratio)`, 2.212 |
| R3 | twist | 11, 0.046, 0.938 | 0.938 |
| R2b_t20 | lin | 11, 0.305, 1.234 | `(-0.609 - Tstar) - kap`, 0.846 |
| R2b_t20 | twist | 7, 0.193, 0.268 | `rline2`, 0.240 |
| pooled5 (in-sample) | lin | 11, 0.300, (0.336 in-sample) | |
| pooled5 (in-sample) | twist | 11, 0.182, (0.211 in-sample) | `min(rtw - 0.563, rline2)` at complexity 5: `pooled_abs_p68` 0.212 |

(Names are log10 of the quantities; `rself` alone means rho = rho_self, `0.971 * rself` means
rho = rho_self^0.971.)

- `lin`: 28 front members over the five fitting sets; `other_abs_p68` smallest 0.720, median 1.471;
  none below the rho_S2 reference (0.316). Even fitted on all five sets at once, the linear front
  reaches a mean `abs_p68` of 0.336 (`pooled_abs_p68` 0.308 to 0.318 at complexity 7 to 11), about
  what rho_S2 reaches with no fit at all (0.316 and 0.309).
- `twist`: 26 front members; 5 at or below the reference: `0.971 * rself` fitted on the opened
  family (0.277); `rline2`, `max(rline2, c)` and `max(max(c, rS3 - 0.09), rline2)` fitted on R2b_t20
  (0.240, 0.240, 0.268); and the complexity-11 member fitted on the opened family (0.316, equal to
  the reference to three digits). On the opened family and on R4 the simplest front member is a
  candidate radius itself (`rself`, `rhoS2`); every member that adds fitted structure to it
  transfers worse, except the last one named.
- Ceiling: fitted on all five sets at once, the front reaches `pooled_abs_p68` 0.212 with one fitted
  number (complexity 5) and 0.179 with two (complexity 9 and 11). An unfitted candidate at 0.24 to
  0.28 is within 0.03 to 0.10 of what an expression of these inputs reaches when fitted to all the
  data.
- The pooled fit chose `min(rtw - 0.563, rline2)`: a twist cap with the constant 10^-0.563 = 0.273.

### 6.5 The twist-only radius and one constant (`s2_variants.md` table F, `final.json`)

rho_tw uses the twist matrix and kappa_exact only. Median of measured rho_50 / rho_tw, orbits
inside the ladder, split by whether the two Krein signs are equal:

| | opened | R4 | pilot2 | R3 | R2b_t20 | R2b (all) |
|---|---|---|---|---|---|---|
| equal signs: orbits, constant, half-width (dex) | 44, 0.257, 0.37 | 48, 0.261, 0.20 | 29, 0.267, 0.31 | 48, 0.289, 0.11 | 21, 0.246, 0.28 | 33, 0.347, 0.54 |
| opposite signs: orbits, constant, half-width | 93, 0.125, 0.27 | none | none | none | 15, 0.362, 0.31 | 62, 1.591, 0.99 |
| Spearman of rho_tw with rho_50, all orbits | 0.83 | 0.87 | 0.89 | 0.82 | 0.91 | 0.50 |

- For equal Krein signs the constant is the same within 0.07 dex in five sets from three families
  and two sources: the measured radius is where the largest twist entry has shifted an angle by
  about 0.26^2 = 0.07 turn. With the largest eigenvalue or the Frobenius norm of tau_hat in place of
  the largest entry the constants are 0.26 to 0.33 (range 0.10 dex): the choice of norm matters
  little.
- For opposite signs it is not one constant (0.125 in the opened family). There the resonance
  part of S2 sets the level: rho_S2 has median x +0.10 and +0.09 for the two sign classes of the
  opened family.
- As a rule with one constant from all opened orbits (c = 0.148, candidate E5) it is too strict by
  0.25 to 0.32 dex on every other set, because 93 of the 137 opened orbits have opposite signs.
- This is the sense in which the twist carries the transfer: the magnitude of tau with the
  conversion ranks every set and fixes the level for equal signs; the detuning d_k of the nearest
  admissible resonance refines the ranking inside the opened family (Spearman 0.83 to 0.92,
  difference 0.095 [0.052, 0.152]) and inside R4 (0.87 to 0.93), and is needed for opposite signs.

### 6.6 All candidates under the one scoring function (`final.md`, `final_table.csv`)

Numbers tuned on the opened family only (`final.json`, key `tuned_on_opened`): c = 0.257 (median of
rho_50 / rho_tw over the 44 opened orbits with equal Krein signs inside the ladder); c = 0.148 (the
same over all 137); B = 7 (smallest `abs_p68` on the opened family over a grid of 13 values);
d0 = 0.02 (the same over 10 values); E8: least squares on the opened family; E9: the most accurate
member of the pysr front fitted on the opened family.

Median x per set and transfer scores:

| candidate | tuned numbers | opened | R4 | pilot2 | R3 | R2b | R2b_t20 | sd_med | pooled_p68 | pooled_abs_p68 |
|---|---|---|---|---|---|---|---|---|---|---|
| REF1 rho_S2 | 0 | +0.09 | +0.01 | -0.01 | +0.27 | +0.85 | +0.32 | 0.151 | 0.297 | 0.309 |
| REF2 a L^b | 2 | +0.02 | -0.30 | -0.36 | +1.04 | -0.30 | -1.51 | 0.916 | 1.095 | 1.025 |
| **E1 rho_self (recommended)** | 0 | +0.09 | +0.01 | -0.01 | +0.11 | +0.81 | +0.32 | 0.131 | 0.270 | 0.277 |
| E2 min(rho_self, 0.257 rho_tw) | 1 | +0.09 | +0.06 | +0.06 | +0.11 | +0.85 | +0.32 | 0.109 | 0.209 | 0.243 |
| E3 rho_line2 | 0 | -0.06 | -0.07 | -0.21 | +0.07 | +0.54 | +0.17 | 0.147 | 0.261 | 0.250 |
| E4 min(rho_line2, 0.257 rho_tw) | 1 | -0.04 | +0.03 | +0.02 | +0.08 | +0.55 | +0.18 | 0.082 | 0.200 | 0.208 |
| E5 0.148 rho_tw (twist only) | 1 | +0.00 | +0.25 | +0.26 | +0.29 | +0.70 | +0.32 | 0.128 | 0.264 | 0.342 |
| E5b 0.257 rho_tw (twist only) | 1 | -0.24 | +0.01 | +0.02 | +0.05 | +0.46 | +0.08 | 0.128 | 0.264 | 0.268 |
| E6 rho_self with \|d_k\| + 7/N | 1 | +0.06 | -0.00 | -0.10 | +0.09 | +0.64 | +0.25 | 0.128 | 0.240 | 0.254 |
| E7 rho_self with \|d_k\| + 0.02 for orders 3, 4 | 1 | -0.00 | -0.06 | -0.10 | +0.05 | +0.68 | +0.26 | 0.140 | 0.245 | 0.240 |
| E8 a L^b1 (eigenvalue ratio of tau)^b2 rho_self^b3 | 4 | -0.09 | +0.01 | -0.03 | +0.19 | +0.44 | -0.09 | 0.116 | 0.222 | 0.234 |
| E9 pysr on the opened family, complexity 11 | 4 | +0.00 | -0.11 | -0.10 | +0.11 | +0.74 | +0.18 | 0.128 | 0.249 | 0.232 |

Spearman [95 %] and near accuracy:

| candidate | opened | R4 | pilot2 | R3 | R2b | R2b_t20 |
|---|---|---|---|---|---|---|
| REF1 rho_S2 | 0.92 [0.88, 0.95]; 0.799 | 0.93 [0.86, 0.96]; 0.885 | 0.82 [0.58, 0.92]; 0.770 | 0.33 [0.04, 0.57]; 0.738 | 0.41 [0.24, 0.58]; 0.592 | 0.89 [0.79, 0.94]; 0.662 |
| E1 rho_self | 0.92 [0.88, 0.95]; 0.799 | 0.93 [0.86, 0.96]; 0.885 | 0.77 [0.55, 0.88]; 0.721 | 0.72 [0.51, 0.84]; 0.892 | 0.41 [0.23, 0.58]; 0.597 | 0.89 [0.78, 0.94]; 0.662 |
| E2 min(rho_self, 0.257 rho_tw) | 0.92 [0.88, 0.95]; 0.799 | 0.95 [0.90, 0.98]; 0.885 | 0.85 [0.70, 0.93]; 0.754 | 0.70 [0.47, 0.83]; 0.892 | 0.41 [0.23, 0.58]; 0.597 | 0.89 [0.78, 0.94]; 0.662 |
| E3 rho_line2 | 0.91 [0.86, 0.94]; 0.759 | 0.93 [0.87, 0.96]; 0.823 | 0.82 [0.64, 0.89]; 0.689 | 0.77 [0.59, 0.87]; 0.938 | 0.50 [0.34, 0.65]; 0.633 | 0.90 [0.79, 0.95]; 0.689 |
| E4 min(rho_line2, 0.257 rho_tw) | 0.90 [0.85, 0.94]; 0.766 | 0.94 [0.89, 0.97]; 0.875 | 0.89 [0.79, 0.93]; 0.721 | 0.75 [0.54, 0.85]; 0.938 | 0.51 [0.35, 0.65]; 0.628 | 0.90 [0.81, 0.95]; 0.689 |
| E5b 0.257 rho_tw | 0.83 [0.74, 0.89]; 0.701 | 0.87 [0.75, 0.93]; 0.844 | 0.89 [0.78, 0.94]; 0.721 | 0.82 [0.68, 0.90]; 0.908 | 0.50 [0.34, 0.65]; 0.648 | 0.91 [0.81, 0.95]; 0.757 |
| E6 rho_self with \|d_k\| + 7/N | 0.92 [0.87, 0.95]; 0.806 | 0.93 [0.86, 0.97]; 0.906 | 0.79 [0.60, 0.88]; 0.721 | 0.72 [0.51, 0.84]; 0.908 | 0.47 [0.29, 0.63]; 0.643 | 0.91 [0.81, 0.95]; 0.716 |

(The rows of REF2, E5, E7, E8 and E9 are in `final.md`.)

Paired differences, candidate minus rho_S2, on the same 1,000 bootstrap resamples of orbits
(`final.md` section 3):

| candidate | R3 near accuracy | pilot2 near accuracy | opened near accuracy | R3 Spearman | sd_med | pooled_abs_p68 |
|---|---|---|---|---|---|---|
| E1 rho_self | +0.154 [+0.108, +0.201] | -0.049 [-0.109, 0.000] | 0 | +0.390 [+0.092, +0.703] | -0.020 [-0.045, +0.003] | -0.032 [-0.069, +0.013] |
| E2 min(rho_self, 0.257 rho_tw) | +0.154 [+0.108, +0.201] | -0.016 [-0.050, 0.000] | 0 | +0.372 [+0.078, +0.676] | -0.042 [-0.103, -0.004] | -0.066 [-0.101, -0.016] |
| E3 rho_line2 | +0.200 [+0.152, +0.246] | -0.082 [-0.161, 0.000] | -0.040 [-0.090, +0.014] | +0.443 [+0.155, +0.734] | -0.005 [-0.091, +0.026] | -0.059 [-0.101, +0.005] |
| E4 min(rho_line2, 0.257 rho_tw) | +0.200 [+0.152, +0.246] | -0.049 [-0.117, +0.017] | -0.032 [-0.080, +0.018] | +0.416 [+0.127, +0.705] | -0.070 [-0.153, -0.007] | -0.101 [-0.144, -0.053] |
| E6 rho_self with \|d_k\| + 7/N | +0.169 [+0.120, +0.215] | -0.049 [-0.121, +0.016] | +0.007 [-0.015, +0.032] | +0.395 [+0.097, +0.704] | -0.024 [-0.089, +0.001] | -0.055 [-0.091, -0.014] |
| REF2 a L^b | -0.115 [-0.169, -0.066] | -0.098 [-0.217, +0.032] | -0.004 [-0.054, +0.040] | +0.018 [-0.352, +0.444] | +0.764 [+0.643, +0.900] | +0.716 [+0.588, +0.772] |

Reading:

- **rho_self against rho_S2.** The two differ for 69 of the 441 rows (opened 8, R4 2, pilot2 7, R3
  26, R2b 5, pilot1 21; `final.md` section 5). Where they differ and the radius is inside the ladder,
  median x goes from 0.36 to 0.09 on R3 (closer for 25 of 26), from 0.19 to 0.04 on the opened
  family (5 of 8), from 0.30 to 0.28 on R2b (5 of 5), and the wrong way on roadmap_case2: -0.24 to
  -0.45 on the pilot (closer for 1 of 7) and -0.11 to -0.30 on R4 (0 of 2). The gain on R3 is
  separated from zero; over all sets it is not (`pooled_abs_p68` -0.032 [-0.069, +0.013]).
- **The twist cap (E2)** makes up for the loss on roadmap_case2 and is the first candidate whose
  transfer scores are separated from those of rho_S2 (`sd_med` -0.042 [-0.103, -0.004],
  `pooled_abs_p68` -0.066 [-0.101, -0.016]). On the opened family and on R3 it changes nothing (the
  cap is the smaller term for 1 % and 19 % of their orbits; 56 % in R4, 58 % in the pilot). Its
  constant cannot be fixed on the opened family without a choice: over all opened orbits the
  constant is 0.148, and with rho_self beside it any c from 0.25 to 1 gives the same opened score
  (`final.json`, key `c_tw_cap_scan_opened_abs68`). The value 0.257 comes from the opened orbits
  with equal Krein signs, a subset picked after the other sets had shown the same constant.
- **The second resonance line (E3, E4)** has the best transfer scores (E4: `sd_med` 0.082,
  `pooled_abs_p68` 0.208) and the best R3, but it is more generous than rho_S2 on the family it
  would be tested on first: near accuracy on the opened family 0.759 to 0.766 against 0.799
  (difference -0.04 to -0.03, interval including 0), and it puts 0 of the 4 opened orbits with a
  radius below the ladder below the smallest rung (rho_S2 and rho_self: 3 of 4; `final.md`
  section 4).
- **A horizon floor (E6)** tuned on the opened family helps where the horizon is short (R2b near
  accuracy +0.051 [+0.025, +0.082]) and is neutral at 2,000 periods.
- **Other labels and the half horizon** (`robustness.md`): with the departure bound off, under the
  frozen primary label, and at the half horizon the comparison of rho_self with rho_S2 is the same
  (R3 near accuracy 0.885 to 0.892 against 0.733 to 0.738; pooled 0.274 to 0.280 against 0.311 to
  0.313).
- **Censored sets** (`final.md` section 4): all 31 orbits of pilot1 have a measured radius above
  their ladder (largest rung 0.01); rho_S2 and rho_self predict a radius of at least 0.01 for 31 of
  31 (smallest prediction 0.010 and 0.016).

### 6.7 What limits the transfer to R3 and to R2b (`limits.md`, `limits.json`)

| question | R3 | R2b |
|---|---|---|
| **Coarse measured radii?** Neighbours of each rung resampled 300 times, rho_50 read again | The 48 radii span a half-width of 0.143 dex and take 28 distinct values; resampling noise 0.045 dex. A re-drawn radius has a rank correlation with the measured one of 0.75 [0.54, 0.91] (two re-draws with each other: 0.61) and a near accuracy of 0.96. So no predictor can be expected above about 0.75 in rank; rho_self has 0.72, rho_S2 0.33. **The radii cap the rank correlation; they do not explain the offset or the near accuracy of rho_S2 (0.738).** | Half-width 0.99 dex, noise 0.12 dex; ceiling 0.96 [0.89, 0.99] in rank, 0.875 in near accuracy. **Not the limit** (rho_S2: 0.41 and 0.592). |
| **The horizon?** | log10(rho_50 at 1,000 periods / at 2,000): median 0.000, mean +0.008, above +0.05 for 1 of 48. x does go with the beats of the S2 resonance (median 0.75, 0.50, 0.33, 0.14 for 1 to 3, 3 to 10, 10 to 30, 30 to 100 beats; `s2_variants.md` table C), but the radius does not move when the horizon doubles. **Not the horizon**: the pairs with a small detuning are too strict in themselves, and on R3 they are the other-mode pairs. | Median x by turns of the slower angle: 2.09 below 4 turns (33 orbits), 0.90 for 4 to 20 (26), 0.32 for 20 and more (36). The same orbit measured in R2 (100 to 216 periods) and in R2b (300): 21 orbits, log10 of the ratio of radii median +0.06, mean +0.30, above +0.05 for 14 of 21, largest +2.37. Half horizon against final: mean +0.11, above +0.05 for 26 %. **The horizon is the main limit.** The orbits that are worst (x up to 3.7) have omega_1 between 0.0005 and 0.008: the slower angle makes less than one to three turns in 300 periods. |
| **The conversion from action to distance?** Mean first-order action of the stored neighbours at the rung nearest the radius, divided by 2 pi kappa_exact rho^2 / U | 1.04 (16 % to 84 %: 0.93 to 1.12), with the full displacement 1.05: an error of 0.01 dex in x. The level-set correction is 3 % of the displacement at rho = 0.1. **Not the conversion.** | 0.89 (0.59 to 1.34): 0.03 dex. **Not the conversion.** |
| **The size estimate?** | Median x: rho_S2 +0.27, rho_self +0.11, 0.257 rho_tw +0.05. **Yes: the offset comes from one type of pair.** What is left (+0.11, a factor 1.3) is the level seen on the opened family (+0.09). | Where the horizon is long enough the estimate is still too strict by a factor 2.1 (x = +0.32); dropping resonances with fewer than 30 beats within the horizon brings that to +0.06, the second resonance line to +0.17, the twist-only radius to +0.08. With 300 periods "few beats" and "small detuning" cannot be told apart, so whether this remainder is the horizon or the estimate is open. |

### 6.8 Trying to break rho_self (`final.md` sections 5 and 6, `worst_orbits.csv`, `final_orbits.csv`)

Orbits off by more than a factor 3, of those inside the ladder:

| set | too strict | too generous | what they have in common |
|---|---|---|---|
| opened (137) | 16 | 0 | 15 of 16 sit on a resonance that involves both modes. For 9 the resonance is very close (fewer than 20 beats, detuning 0.0004 to 0.008: (2, 2) = 1, (3, 1) = 1, (1, 2) = 1, (0, 3) = 1); there 0.257 rho_tw is within a factor 3.6 on the generous side at worst and mostly within a factor 2 (x_tw -0.56 to +0.12). 5 have equal Krein signs, omega_2 within 0.01 of 1/2 and the pair ((1, 2) = 1, mode 2) far from resonance (148 to 316 beats); there the twist-only radius is off by nearly the same factor (x_tw 0.48 to 1.26 against x 0.53 to 1.26), so the twist itself is suspect next to omega_2 = 1/2 (not examined). The other 2: (2, -1) = 0 and (3, 1) = 1 |
| R4 (48) | 2 | 0 | one (0, 3) = 1 at 2.9 beats; one (1, -3) = -1, also off for the twist-only radius |
| pilot2 (29) | 5 | 3 | too strict: (1, 0) = 0 with omega_1 between 0.0005 and 0.004, fewer than 9 turns in 2,000 periods (x up to 2.15; horizon). Too generous by factors 3.4 to 6.4: three orbits with omega_1 near 0.0013 whose other-mode pair, which rho_self drops, was within a factor 1.9 of the measured radius |
| R3 (48) | 2 | 0 | (3, -1) = 0 at 12 to 13 beats, x 0.53 and 0.60; the twist-only radius is right for both |
| R2b (95) | 59 | 0 | 47 of 59 have fewer than 20 turns (horizon, section 6.7) |

The failures are one-sided (too strict) except on the pilot of roadmap_case2. Two patterns stand
out and neither is cured by rho_self: a very close resonance that involves both modes does not end
the regular region (opened, R3, R4), and where the slower angle is nearly zero the measurement
horizon is too short to see what the estimate predicts (pilot2, R2b). The three pilot2 orbits are
the direct counter-example to the rule: for them the dropped pair was the better one.

## 7. Answers to the two questions of the task (development-phase)

**Does any expression of the linearised flow alone (L, cond_V, margin, omega) transfer as well as
the best expression that uses the twist?** No. Leave-one-set-out error (mean 68 % point of |x| on the
other sets): best of 833 linear products 0.846, best of 28 pysr front members 0.720, a L^b with the
opened family's numbers 1.03 pooled; against 0.316 for rho_S2 and 0.298 for rho_self with no fitted
number, 0.309 for one constant times the twist-only radius. Fitted on all five sets at once, the
best linear expression reaches 0.31 to 0.34 in-sample, which is what the twist reach gets without
any fit. Inside the opened family alone the linear quantity L is as good as rho_S2 (near accuracy
0.795 against 0.799): it helps inside a set and does not transfer.

**What limits transfer to R3 and to R2b?** R3: the size estimate (an other-mode pair of order 1 is
counted for 26 of 48 orbits and is too strict by a median factor 2.3), and beyond that the coarse
measured radii, which cap the rank correlation near 0.75; not the conversion (1 % in x) and not the
horizon. R2b: the horizon (300 periods against slower angles that make fewer than 20 turns for 63
of 101 orbits); not the conversion (0.03 dex) and not the coarseness; for the 36 orbits with a long
enough horizon a factor 2.1 remains whose cause this data set cannot separate.

**Which ingredients carry the transfer, which only help inside a set.**

| ingredient | carries transfer? | evidence |
|---|---|---|
| twist matrix tau with the conversion kappa_exact | yes | twist-only radius: Spearman 0.82 to 0.91 in every set; one constant (0.25 to 0.29) for equal Krein signs in five sets |
| detuning d_k of the nearest admissible resonance, order cap 4, sign rule | partly | no fitted number, medians within 0.10 dex on opened, R4, pilot2; needed for opposite Krein signs; raises Spearman inside opened and R4 by 0.06 to 0.10; wrong on R3 through other-mode pairs |
| own-action rule | on R3 | section 6.6; neutral on opened, R4, R2b; against it: 3 orbits of pilot2 |
| second resonance line, twist cap | yes, modestly | E2 and E4 are the only candidates with transfer scores separated from rho_S2; each needs a choice made with all sets in view |
| horizon (beats, turns) | only where the horizon is short | R2b |
| L, cond_V, margin, the kappas alone, masses, period, closest approach | no | sections 6.3, 6.4 |
| fitted constants and exponents | no | in-sample error 0.14 to 0.18 becomes 0.5 to 1.5 on other sets; c = 1 beats a fitted c |
| normal-form radius S3 | no | `sd_med` 0.247; it also depends on where the section is placed |

## 8. The recommended candidate: exact definition

`experiments/105_refine_empirical/candidate.py`, function `twist_reach_self`. No number in it was
fitted to a measured radius. The order cap 4, the sign rule, the conversion and c = 1 are those of
the stored S2 and rho_S2; the one change is the own-action rule.

**Inputs** (from one linearly stable orbit, no neighbour): omega = (omega_1, omega_2) in turns per
period; sigma = (sigma_1, sigma_2), each +1 or -1; the 2 x 2 twist matrix tau in raw units; U = T |H|;
kappa_exact. The first four are the output of `rfi.normal_form.analyse`; kappa_exact is computed as
in `experiments/101_predictor_dev/p01_orbit_quantities.py` (monodromy eigenvectors normalised to
Omega(a_j, b_j) = sigma_j / 2; 2,048 phases in stretched time).

**Formula.** For each of the 20 resonance vectors k = (k1, k2) with 0 < |k1| + |k2| <= 4 (one of each
pair +k, -k: first non-zero component positive) and each mode j in {1, 2} **with k_j != 0**:

    x = k1 omega_1 + k2 omega_2,   k0 = whole number nearest to x,   d_k = k0 - x
    a = (tau^T k)_j = tau_1j k1 + tau_2j k2
    the pair is admissible when a != 0 and (d_k / a) sigma_j >= 0
    A_kj = |d_k / a| / U

    S2self   = smallest A_kj over admissible pairs
    rho_self = sqrt( S2self U / (2 pi kappa_exact) )

**Rule.** "Regular at distance rho (for the horizon of the measurement)" when the orbit is linearly
stable and rho <= rho_self.

**Tie rules.** An exact half in x goes to the even whole number (`numpy.round`, as the stored code).
k, 2k, 3k, 4k of one resonance line give the same A; the radius is the exact minimum, and the pair
reported is, among those within a relative 1e-9 of it, the one of lowest order, then the earlier k in
the list of `candidate.resonance_vectors`, then mode 1.

**Undefined cases.** No admissible pair: status `no_admissible_pair`, radius NaN, the pipeline
abstains for the orbit and counts it (0 of the 441 development rows). A non-finite input, a sigma
that is not +-1, U <= 0 or kappa_exact <= 0: status `bad_input`, abstain. A verdict other than
"linearly stable", or a twist status other than "ok": the rule says no, or abstains, as in
experiment 101 section 3.1. d_k = 0 exactly gives radius 0 with status `ok`.

**Test.** `test_candidate.py` (6 tests): with the own-action rule switched off the function returns
the stored S2, rho_S2 and limiting pair for 441 of 441 rows (relative difference at most 1e-12);
with it on, no row is undefined, the radius is never below rho_S2, and it differs from rho_S2 for
the 69 rows of section 6.6; the rows REF1, E1 and E2 of `final_table.csv` are recomputed from the
function and `lib105.score` and agree to 1e-9; three synthetic cases cover the dropped pair, the
tie rule and the undefined cases.

**Second choice, with one tuned number (E2):** min(rho_self, 0.2571 x rho_tw), rho_tw =
1 / sqrt(2 pi kappa_exact max_ij |tau_ij|) (`candidate.radius_with_twist_cap`; undefined only when
both terms are). On the opened family and on roadmap_case1, the two families of the planned test
sets, it is expected to score as rho_self does (cap active for 1 % and 19 % of the orbits).

## 9. Limits and the weakest point

- **Weakest point.** The own-action rule was chosen after seeing R3, and its whole measured gain is
  the 26 orbits of R3 for which rho_S2 used an other-mode pair. Those orbits lie on one mass grid of
  one family, their radii are coarse (two rungs a quarter to half a decade apart, 16 neighbours
  each), and no second set of that family exists in the development data to check it (the 31 pilot
  orbits of roadmap_case1 all have radii above their ladder). On roadmap_case2 the rule goes the
  wrong way for 8 of 9 changed orbits. Pooled over the sets, its advantage over rho_S2 is not
  separated from zero. A reason can be given (a resonance that does not involve mode j has a
  strength set by the other mode's action, so motion in mode j alone should not be stopped by it),
  but it was not tested here and the three pilot2 orbits speak against it as a general rule.
- **Every choice was made on all development sets.** The leave-one-set-out scores of sections 6.2
  to 6.4 are honest for the fitted numbers; the decision which candidates to report, and the rule
  changes themselves, were made with every set in view. The fresh orbits of the test lists were
  not touched.
- **Five sets, three families, two sources.** opened, R4 + pilot2 and R3 are three mass families of
  one catalogue; R2b is nearly one family of another, at a horizon too short for most of it. "Same
  median in every set" is a statement about these five numbers.
- **The intervals assume independent orbits** and are too narrow. The paired bootstrap holds tuned
  numbers fixed.
- **The label and the ladder.** All numbers are for label v2 at the final horizon; other labels
  and the half horizon change little (`robustness.md`). The near accuracy depends on the half-decade
  spacing of the rungs.
- **The twist-only constant 0.26** holds for equal Krein signs; its use as a cap rests on a subset
  chosen after the fact (section 6.6). For opposite signs the two sets that have such orbits
  disagree (0.125 and 0.362), one of them at a short horizon.
- **Nothing here says why.** Whether a close resonance involving both modes is harmless because it
  is weak, whether the twist is inflated next to omega_2 = 1/2, and why other-mode pairs behave
  differently on roadmap_case1 and roadmap_case2 are questions for the theory-led attempts.
- **Inputs were taken as stored.** No twist, kappa or radius was recomputed (experiment 104 checked
  them); double precision; planar orbits and in-plane displacements only.
- **pysr** was run with one configuration (400 iterations, 20 populations of 33, one seed per job);
  a longer search could find other expressions. The fronts repeat exactly with the same seed.
- No figure was made.

## 10. Files

| File | Content |
|---|---|
| `lib105.py` | loader with the guards of section 3; **the scoring function** `score`; table helpers; the two references |
| `forms105.py` | resonance pairs for any order cap and rule; twist-reach variants; the 29 features; least-squares power forms |
| `candidate.py` | **the recommended estimate** `twist_reach_self`; the rule `predict_regular`; the twist cap of E2 |
| `test_candidate.py` | 6 tests (section 8) |
| `e02_s2_variants.py` | section 6.2, 6.5; pair types the radii contradict; beats; horizon tables |
| `e03_power_forms.py` | section 6.3 |
| `e04_pysr.py` | section 6.4 |
| `e05_limits.py` | section 6.7 |
| `e06_final.py` | sections 6.1, 6.6, 6.8; numbers tuned on the opened family |
| `e07_robustness.py` | other labels, half horizon |
| `results/105_refine_empirical/final.md`, `final.json`, `final_table.csv` | every reported candidate under the one scoring function; paired differences; tuned numbers |
| `results/105_refine_empirical/final_orbits.csv`, `worst_orbits.csv` | per orbit: rho_S2, rho_self, their limiting pairs, x for each, twist-only and second-line radii; the worst orbits |
| `results/105_refine_empirical/s2_variants.md`, `.csv`, `.json`, `s2_grid.csv` | one-at-a-time changes, the grid of 336 combinations, leave-one-set-out choice |
| `results/105_refine_empirical/power_forms.md`, `.json`, `power_forms_loso.csv` | 4,089 fitted products and 42 two-radius combinations |
| `results/105_refine_empirical/pysr.md`, `pysr_fronts.csv`, `pysr_summary.json`, `pysr/` | Pareto fronts with their scores on every set; per job the predictions of every front member |
| `results/105_refine_empirical/limits.md`, `.json` | section 6.7 |
| `results/105_refine_empirical/robustness.md`, `.json` | section 6.6, last bullets |
| `results/105_refine_empirical/e0N_console.log` | console output of each step |

One row of `results/registry.csv` records this experiment.
