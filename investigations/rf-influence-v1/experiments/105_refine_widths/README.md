# Experiment 105 (widths): resonance widths and overlap as a size estimate (DEVELOPMENT PHASE, EXPLORATORY)

Written 25 December 2026. Units: G = 1. Iteration round 3 of 4. Paths are relative to the campaign
folder `investigations/rf-influence-v1`. Code: `experiments/105_refine_widths/`. Results:
`results/105_refine_widths/`.

**Status of everything in this folder: development-phase, exploratory.** Nothing here is a test and
nothing is frozen. Every orbit used was measured before and its outcome was known. Every choice
(which candidates to build, which to recommend) was made after seeing these data. No claim of
originality is made, and nothing is rigorous (double precision, no interval arithmetic).

## 1. Purpose and result in brief

Task: find, on development data only, one formula with no number refitted per family that predicts
the measured radius rho_50 of the regular region of a linearly stable repeating orbit, looking
through one lens: the width of resonances of order 3 and 4 and their overlap.

Result, stated plainly:

1. **No candidate built from resonance widths beats rho_S2 on transfer.** The spread across sets
   of the per-set median log ratio is 0.33 for rho_S2. For the thirteen width-based candidates other
   than the outer border it lies between 0.25 and 0.47, and for none of them is the paired bootstrap
   interval of the difference below 0 (`results/105_refine_widths/scores.md`, table T2). The pooled
   spread is between 0.22 and 0.33 against 0.31; for the five coverage rules with zones or overlap
   the interval of that difference lies below 0 or ends at it (-0.04 to -0.09). On R3 the
   inner-border candidates rank the radius better than rho_S2 (Spearman 0.68 to 0.72 against 0.33),
   but the faster stability angle omega_2 alone ranks it as well (0.77; `worst.md`, table W9), so
   this cannot be credited to the width.
2. **The outer border fails** (spread across sets 2.03; per-set medians from -0.04 to -2.07; T1).
3. **The "opposite idea"** (orders 1 and 2 act at the centre, orders 3 and 4 only through overlap)
   removes most of the too-strict errors inside the opened family (of the 16 orbits where rho_S2 is
   too strict by more than a factor 3, 2 to 5 remain) but makes 6 to 14 of the other 121 too
   generous by more than a factor 3 (`worst.md`, W8), and does not improve the spread across sets
   (0.31 to 0.47). At the level of single neighbours it is worse than "inside no zone" on every set
   (`neighbour_level.md`, table N2).
4. **What does improve transfer in this experiment is not a width.** The candidate `cov_centre`
   (the distance at which half of the neighbours, each with its own split of action between the two
   modes, have reached the centre of a resonance of order at most 4) has a spread across sets of
   0.19 [0.15, 0.44] against 0.33 [0.24, 0.60] (paired difference -0.13 [-0.25, -0.04]) and a pooled
   spread of 0.23 against 0.31 (difference -0.08 [-0.12, -0.04]). It is the quantity `FM q50` that
   experiment 101 computed and set aside (equal to 1.5e-5 on 353 orbits;
   `test_candidate.py`). It predicts a radius 1.6 to 1.8 times the measured one in three sets, so its
   yes/no reading at c = 1 is worse than that of rho_S2 on R4; with one constant tuned on the opened
   family (c = 0.637) it is not worse on any set (section 9).
5. The pendulum half-width formula was checked on one orbit with the truncated return map: measured
   half-width 0.83 of the formula, libration frequency 1.07 of the formula (section 4). On two
   other orbits the truncated map was not accurate enough to check it.

## 2. Terms

- **Linearly stable.** Verdict of labeller A (`src/rfi/labels.py`) for displacements in the plane.
- **Neighbour, rho, rung, ladder.** A neighbour is a motion started at distance rho from the orbit in
  the scale-free norm of `src/rfi/neighbourhood.py`. A rung is one measured distance; the ladder is
  the list of rungs of a set.
- **Regular (label v2).** Candidate "c" of experiment 100 (`experiments/100_label_repair/label_v2.py`):
  regular for N periods (reached the horizon, energy error at most 1e-9, MEGNO at most 3) and
  excursion at most 3 times the linearised excursion. Every statement is "for N periods at distance
  rho".
- **rho_50.** The distance at which the share of regular neighbours first falls through 1/2
  (`rho50_v2_final` of `results/104_dev_master/dev_orbits.parquet`); "inside the ladder" when its
  censoring code is 0.
- **Stability angles omega_1 <= omega_2** (turns per period), **Krein signs sigma_j**, **twist
  matrix tau**, **U = T |H|**: as stored (`rfi.normal_form.analyse`).
- **Mode amplitude z_j and action I_j.** z_j is the complex amplitude of mode j in the
  eigen-coordinates of the return map. I_j = 2 pi sigma_j |z_j|^2 is the signed action, conjugate
  to the angle phi_j in turns. The rotation vector of a neighbour is nu = omega + tau I.
- **Resonance line (k, k0).** k = (k1, k2) whole numbers, k0 the whole number nearest to k.omega,
  the triple divided by its greatest common divisor. d = k0 - k.omega. Order = |k1| + |k2| of the
  reduced vector. Lines that have a vector of order at most 4 are used.
- **Ray.** The path in action space of one neighbour as rho grows: I_j(rho) = 2 pi sigma_j kap_j
  rho^2, where kap_j = |z_j|^2 / rho^2 depends on the phase and the direction of the displacement.
  The **mean ray** has kap_j = kappa_j, the average over phase and direction (`kappa_1`, `kappa_2`
  of the master table).
- **Centre of a line on a ray.** The rho at which k.(omega + tau I(rho)) = k0:
  rho_c = sqrt(d / a) with a = k . tau (2 pi sigma kap), defined when d / a > 0.
- **Zone, inner and outer border.** Section 3.
- **Log ratio.** log10(measured rho_50 / predicted radius). Above 0 the prediction is too strict.
- **Sets.** opened: the 141 linearly stable of the 417 sampled orbits of `liliao_large/nonhier135445`.
  R4 (48) and pilot2 (32): `liliao_large/roadmap_case2`. R3 (48, with the extended ladder of
  experiment 102) and pilot1 (31, all radii above its ladder): `liliao_large/roadmap_case1`. R2b
  (101): equal-mass orbits of `hristov/stab971`. "R2b_turns20": the 38 orbits of R2b with at least
  20 turns of the slower stability angle within the horizon (omega_1 N >= 20).

## 3. Derivation of the half-width (stated, not rigorous)

**Normalisation.** `results/104_dev_master/jets/<set>.npz` holds the return map in eigen-coordinates
u = (z_1, conj z_1, z_2, conj z_2): u_c -> lam_c u_c + B uu + C uuu. With the mode vectors
normalised to Omega(Re v_j, Im v_j) = sigma_j / 2 the Poisson bracket is {z_j, conj z_j} = i sigma_j,
so a function g generates d z_j / dt = i sigma_j dg / d(conj z_j). Check: g = (1/2) I.tau I gives
z_j -> z_j exp(2 pi i (tau I)_j), which is the code's relation tau_jl = sigma_l Im d_jl / (4 pi^2).

**Resonant term.** For a vector k let m_k be the monomial of lowest degree with that vector
(z_j^k_j for k_j > 0, conj z_j^|k_j| for k_j < 0; degree = order). The map is, to the order of the
jet, z_j -> lam_j (z_j + i sigma_j dg/d(conj z_j)) with g = sum over k of A_k m_k + conj(A_k) conj(m_k).
So A_k is read from one monomial of the map: the coefficient of (conj m_k) / (conj z_j) in component
z_j equals i sigma_j lam_j p conj(A_k), p the exponent of z_j in m_k (and the mirror statement when
m_k holds conj z_j). Order 3: tensor B. Order 4: the cubic terms after the quadratic normalising
step, **made symplectic**: the code's step u = w + H2 ww is symplectic to second order only; with
the time-one flow w + H2 ww + H2(w, H2 ww) the cubic terms are R - den3 * sym(H2 . H2)
(`w_lib.r_symplectic`; the terms that give tau do not change). Function: `w_lib.ham_coeffs`.

Checks of the normalisation (`results/105_refine_widths/candidates_check.json`,
`coefficients.csv`): a line that involves both modes gives two estimates of |A_k|, one from each
component. Their relative difference is 5.9e-10 at the median and at most 1.3e-5 for order 3;
2.5e-8 at the median and at most 7.0e-3 for order 4. Without the symplectic completion the order-4
estimates differ by 0.59 at the median. Synthetic maps with a known A_k are recovered to 1e-12 for
nine vectors and three sign pairs (`test_candidate.py`).

**Pendulum.** Near a line, with I = I* + k p and psi = k.phi, the motion follows
H = (1/2) M p^2 + F cos(2 pi psi), M = k.tau k, F = 2 |A_k| |z_1|^|k1| |z_2|^|k2|. The separatrix
reaches p_max = 2 sqrt(F / |M|) (half-width in action along k), the half-width in frequency is
|M| p_max = 2 sqrt(F |M|), and the libration frequency is sqrt(F |M|) turns per period. A neighbour
with actions I is **inside the zone** of the line when |d - k.tau I| <= 2 sqrt(F(I) |M|). On a ray
F = f rho^n with f = 2 |A_k| kap_1^(|k1|/2) kap_2^(|k2|/2) and n the order, so the zone is
|d - a rho^2| <= W rho^(n/2), W = 2 sqrt(f |M|). The **inner border** rho_in is the first rho that
satisfies it, the **outer border** rho_out the end of that first interval (infinite if it never
ends). For order 4 both sides scale as rho^2: rho_in^2 = d / (a + W), and the zone has no outer
border when W >= |a|. For order 3 the width term wins at small rho, so a zone can be entered where
the ray has no centre. Lines of order 1 and 2 have no width here (their resonant terms were not
derived); they act at their centre. Function: `w_lib.zones`.

Two variants: (`tauk`) for a line of order 3 the twist is recomputed with that line's own
quadratic terms kept in the map, so that its small divisor does not enter tau
(`w_lib.tau_without`); (`x`) the half-width is enlarged by the shift of the fixed points that comes
from the amplitude dependence of F, F |sum_j k_j |k_j| / (2 I_j)|.

What the zones look like (`results/105_refine_widths/zones_mean_ray.csv`, mean ray; summary in
`worst.md`, table W10): the half-width
in frequency divided by |d| at the centre has median 0.71 in the opened family (10 % to 90 %: 0.09
to 2.64; above 1 for 32 % of the lines of order 3 or 4 with a centre), 0.43 in R4, 0.35 in pilot2
and 1.06 in R2b; it is above 1 for 7 % (R4), 10 % (pilot2) and 52 % (R2b) of those lines
(`worst.md`, table W10). So these are not narrow chains: in the opened family and in R2b a typical
zone is about as wide as its distance from the orbit, and there the pendulum picture is used
outside its range. In R3 the zone entered first is the line (2, -1) = 0 of order 3 for all 48
orbits; it has no centre on the mean ray and is entered through the width term alone.

## 4. Check of the half-width on single orbits (`w02_map_check.py`, `map_check.json`)

The truncated return map s -> P1 s + P2 ss + P3 sss is iterated from 648 initial conditions placed
across the zone of the line nearest on the mean ray (81 values of p from -3 to 3 p_max, 8 values of
the resonant angle; normal-form amplitudes mapped with the quadratic transformation). A trajectory
librates when its resonant angle stays within one turn.

| orbit (opened family) | line | h2_max x amplitude | iterations | half-width measured / formula | centre shift / p_max | libration frequency measured / formula | change of total action of circulating trajectories |
|---|---|---|---|---|---|---|---|
| 0.997_1.001 | (3, 1) = 1 | 0.035 | 133,501 | 0.83 | -0.08 | 1.07 | 0.15 |
| 1.028_1.011 | (2, 2) = 1 | 0.13 | 8,316 | 1.31 | -0.86 | 1.99 | 0.28 |
| 1.032_1.020 | (2, 2) = 1 | 0.19 | 4,461 | 1.46 | -1.09 | not measurable | 0.17 |

Grid step in p: 0.075 p_max. The first row is the check: the formula holds to about 20 % in
half-width and 7 % in libration frequency (expected 0.96 at that libration amplitude). Its limit:
the truncated map is not symplectic, and the total action of trajectories outside the zone changed
by 15 % over the run. In the other two rows the amplitude is larger, the total action changes by
17 % to 28 % within a few libration periods, and the centre of the zone lies one half-width from
where the second-order twist puts it. Those rows do not check the formula; they show that at
h2_max x amplitude of 0.13 to 0.19 the position of a zone is uncertain by about its own width.

Against the measured share curves of the same three orbits (stored neighbours, label v2;
`map_check.json`, key `stored_neighbours_by_zone`): the neighbours whose first-order actions lie
inside the zone are regular in 6 of 6 cases for 0.997_1.001 (rungs 0.0003 and 0.001), in 16 of 16
for 1.028_1.011 (rungs 0.001 to 0.01), and in 9 of 9 at rungs 0.001 and 0.003 but 0 of 3 at 0.01
and 0.03 for 1.032_1.020. For these three orbits rho_S2 is too strict by factors 5.9, 4.7 and 3.4:
reaching this isolated zone did not end regular motion.

## 5. Candidates (exact definitions in `candidate.py`; values in `candidates.csv`)

No candidate holds a number fitted to a measured radius. Fixed numbers: 2 pi, the order cap 4, the
share 1/2 that defines rho_50, and the sizes of the fixed design.

| name | frame | definition |
|---|---|---|
| `rho_S2` | reference | sqrt(S2 U / (2 pi kappa_exact)), c = 1 |
| `aLb` | reference | a L^b with log10 a = -1.848417, b = -1.68, frozen from the opened family (experiment 101, `assess.json`, departure bound off): 2 tuned numbers |
| `axis_le2`, `axis_le3` | axes (as S2: all action in one mode) | S2 with lines of order at most 2, at most 3 |
| `axis_single34` | axes | S2 with orders 1, 2 and those lines of order 3, 4 that involve one mode (on an axis F = 0 for a line that involves both modes) |
| `ray_centre_all` | mean ray | first centre of a line of order at most 4 |
| `ray_inner_all`, `ray_inner_3`, `ray_inner_4` | mean ray | min(first centre of order 1, 2; first inner border of a zone of order 3 or 4 / of order 3 / of order 4) |
| `ray_outer_first` | mean ray | min(first centre of order 1, 2; outer border of the zone entered first) |
| `ray_overlap` | mean ray | min(first centre of order 1, 2; first rho inside two zones at once): the opposite idea |
| `..._tauk`, `..._x` | mean ray | the two variants of section 3 |
| `cov_centre` | coverage, fixed design | smallest rho at which rays of weight 1/2 have passed a centre of order at most 4 (no width) |
| `cov_le2_exact`, `cov_le3_exact` | coverage | the same with lines of order at most 2, at most 3 |
| `covz_zone_cum` | coverage | weight 1/2 of the rays have passed a centre of order 1, 2 or entered a zone (inner border) |
| `covz_zone_now` | coverage | weight 1/2 are beyond a centre of order 1, 2 or inside a zone at rho (inner and outer border) |
| `covz_zone_pass` | coverage | weight 1/2 are beyond any centre or inside a zone |
| `covz_overlap_now`, `covz_overlap_cum` | coverage | weight 1/2 are beyond a centre of order 1, 2 or inside two zones at once (now / at some smaller rho): the opposite idea |
| `draw_*` | coverage, stored draws | the same rules on the measurement's own draws (cross-check; needs the draw) |

**Fixed design** (from the orbit alone; `w01_design.py`): 2,048 phases equally spaced in the
stretched time of experiment 101 with their weights, times the fixed 512 directions xi of experiment
101 (seed sequence [20261227, 1]); kap_j = |xi . c_j(phi)|^2 with c_j(phi) = B(phi)^T Jhat Phi(phi T)
v_j. `cov_centre` uses all 512 directions, the `covz_*` rules the first 16 and a grid of rho with
0.02 dex per step. The phase averages of |c_j|^2 / 4 equal `kappa_1`, `kappa_2` of the master table
(relative difference 0; `design_check.json`).

## 6. Scoring (`w_lib.score`, one function for every candidate)

For each of opened, R4, pilot2, R3, R2b, R2b_turns20, with label v2 at the final horizon:
median, 16 % and 84 % points of the log ratio over the orbits whose measured radius is inside the
ladder (an infinite prediction is left out and counted); Spearman rank correlation of the predicted
with the measured radius over all orbits of the set (a censored radius enters with its coded value,
an infinite prediction as the largest), with a 95 % bootstrap interval; and the share of (orbit,
rung) pairs within half a decade of the measured radius for which [rung <= predicted radius] equals
[share of regular neighbours >= 1/2].

Transfer, over opened, R4, pilot2, R3, R2b_turns20: `range` and `sd` of the five per-set medians;
`pooled half`: half the 16-84 % width of the pooled log ratios about their common median, every set
weighted equally; `pooled rms`. Bootstrap: 2,000 replicates, orbits resampled inside each set, seed
20261228; differences against rho_S2 on the same resamples (`w_lib.transfer_boot`,
`w_lib.near_boot`). Check of the scoring function: for rho_S2 it returns the numbers of experiment
101 (opened: 137 inside, median ratio 1.24, 278 near pairs, accuracy 0.799; R4 1.02; R3 Spearman
0.33; `test_candidate.py`).

## 7. How to run

From the campaign folder, `PY=.env/bin/python`, `E=experiments/105_refine_widths`. One thread per
process, at most 5 workers, no bytecode written into other folders. The machine was shared (load
average 2 to 5).

| Order | Command | Workers | Wall time here | Writes (in `results/105_refine_widths/`) |
|---|---|---|---|---|
| 1 | `nice -n 5 $PY $E/w01_design.py --workers 5` | 5 | 22 s (103 CPU s) | `design/<set>.npz` (57 MB), `design_check.json` |
| 2 | `nice -n 5 $PY $E/w02_map_check.py` | 1 | 128 s | `map_check.json` |
| 3 | `nice -n 5 $PY $E/w03_candidates.py --workers 5` | 5 | 275 s (1,007 CPU s) | `candidates.csv`, `zones_mean_ray.csv`, `coefficients.csv`, `candidates_check.json` |
| 4 | `nice -n 5 $PY $E/w04_score.py --boot 2000` | 1 | 41 s | `scores.json`, `scores.md` |
| 5 | `nice -n 5 $PY $E/w05_neighbour_level.py` | 1 | 3 s | `neighbour_level.json`, `neighbour_level.md` |
| 6 | `nice -n 5 $PY $E/w06_worst.py` | 1 | 23 s | `worst.json`, `worst.md`, `worst_orbits.csv` |
| test | `$PY -m pytest -q -p no:cacheprovider $E/test_candidate.py` | 1 | 12 s | nothing (34 tests pass) |

Step 1 integrates one period of the first-order variational equations per orbit (441 rows of the
master table). Step 2 iterates a polynomial map. Nothing else integrates; no neighbour is simulated.
Delete `$E/__pycache__` after a run.

What was read: `results/104_dev_master/` (master table, jets, neighbour table);
`prep.jsonl` and the list files of the seven run folders through `experiments/104_dev_master/m_lib.py`
(step 1; of the opened family only its sampled linearly stable orbits);
`results/101_predictor_dev/assess.json` (two coefficients) and `orbit_quantities.json` (one
cross-check in the test). `RFI_UNSEAL_LOCKBOX` was never set (`w_lib.py` refuses to run if it is).
No catalogue was loaded, no file under `data/*/sealed/` was opened, no sealed subset was touched.
`results/102_round3_sets/A_candidates.json` and `D_candidates.json` were searched as text for id
strings only; steps 1 to 3 assert that none of the 2,990 ids is among the orbits worked on.

## 8. Results (development-phase; all numbers in `scores.md` unless another file is named)

**T1/T2 in short.** Per-set median log ratio, and the transfer scores with 95 % bootstrap intervals.
`diff` = candidate minus rho_S2 on the same resamples; negative is better.

| candidate | opened | R4 | pilot2 | R3 | R2b all | R2b_turns20 | range of medians | diff | pooled half | diff |
|---|---|---|---|---|---|---|---|---|---|---|
| `rho_S2` | 0.09 | 0.01 | -0.01 | 0.27 | 0.85 | 0.32 | 0.33 [0.24, 0.60] | | 0.31 [0.26, 0.37] | |
| `aLb` | 0.02 | -0.30 | -0.36 | 1.04 | -0.30 | -1.51 | 2.56 [2.39, 2.92] | 2.23 [1.89, 2.57] | 1.11 | 0.80 [0.62, 0.91] |
| `axis_le2` | -0.15 | -0.23 | -0.24 | 0.16 | 0.47 | -0.09 | 0.40 [0.24, 0.55] | 0.07 [-0.26, 0.22] | 0.32 | 0.01 [-0.06, 0.08] |
| `axis_single34` | -0.04 | -0.05 | -0.02 | 0.16 | 0.66 | 0.09 | 0.21 [0.15, 0.46] | -0.11 [-0.28, 0.03] | 0.29 | -0.02 [-0.07, 0.02] |
| `ray_inner_all` | 0.17 | 0.03 | -0.02 | 0.12 | 0.80 | 0.35 | 0.37 [0.22, 0.68] | 0.04 [-0.10, 0.14] | 0.28 | -0.03 [-0.07, 0.03] |
| `ray_inner_3` | 0.08 | -0.08 | -0.10 | 0.12 | 0.75 | 0.27 | 0.37 [0.20, 0.61] | 0.04 [-0.14, 0.17] | 0.28 | -0.03 [-0.08, 0.02] |
| `ray_inner_4` | 0.04 | -0.00 | -0.05 | -0.09 | 0.69 | 0.21 | 0.31 [0.20, 0.58] | -0.02 [-0.19, 0.16] | 0.29 | -0.02 [-0.07, 0.02] |
| `ray_outer_first` | -0.11 | -0.26 | -0.30 | -2.07 | 0.43 | -0.04 | 2.03 [1.87, 2.25] | 1.70 [1.38, 1.89] | 0.95 | 0.65 [0.57, 0.72] |
| `ray_overlap` | -0.00 | -0.08 | -0.24 | -0.09 | 0.54 | 0.17 | 0.41 [0.20, 0.49] | 0.08 [-0.20, 0.12] | 0.27 | -0.03 [-0.10, 0.01] |
| `covz_zone_cum` | -0.04 | -0.13 | -0.11 | 0.12 | 0.54 | 0.10 | 0.25 [0.22, 0.47] | -0.07 [-0.19, 0.02] | 0.25 | -0.05 [-0.08, -0.00] |
| `covz_zone_now` | -0.05 | -0.20 | -0.18 | 0.12 | 0.46 | 0.06 | 0.32 [0.27, 0.46] | -0.01 [-0.18, 0.10] | 0.27 | -0.04 [-0.08, 0.00] |
| `covz_overlap_cum` | -0.22 | -0.21 | -0.30 | 0.02 | 0.38 | -0.14 | 0.32 [0.21, 0.38] | -0.01 [-0.27, 0.05] | 0.22 | -0.09 [-0.14, -0.03] |
| `cov_centre` (no width) | -0.20 | -0.25 | -0.25 | -0.07 | 0.47 | -0.06 | 0.19 [0.15, 0.44] | -0.13 [-0.25, -0.04] | 0.23 [0.20, 0.28] | -0.08 [-0.12, -0.04] |

With all of R2b in place of the restricted set the range is 0.85 for rho_S2, 0.65 to 1.08 for the
width-based candidates other than the outer border and 0.72 for `cov_centre`: no candidate removes
the dependence on the horizon. `ray_centre_all` has no finite value for 32 of the 48 orbits of R3 (the mean ray never
reaches a centre there). The variants `tauk` and `x` change the range by at most 0.06 (table T2).

**Rank correlation (T3).** Opened family, R4, pilot2 and R2b_turns20: every candidate except `aLb`
(0.80, 0.15, 0.23, 0.37) and the outer border is within 0.06 of rho_S2 (0.92, 0.93, 0.82, 0.89). R3: rho_S2 0.33
[0.04, 0.56], `ray_inner_all` 0.72 [0.52, 0.84], `covz_zone_cum` 0.69 [0.51, 0.81], `cov_centre`
0.56 [0.29, 0.74], `ray_outer_first` -0.60. omega_2 alone: 0.77 (`worst.md`, W9).

**Yes/no reading on the pairs within half a decade of the radius (T4, T6).** Mean over the five
transfer sets: rho_S2 0.771; `covz_zone_cum` 0.773 (difference 0.00 [-0.04, 0.04]); `ray_overlap`
0.764 (-0.01 [-0.04, 0.02]); `ray_inner_all` 0.757 (-0.01 [-0.04, 0.01]); `cov_centre` at c = 1
0.751 (-0.02 [-0.07, 0.02]). The width-based candidates without the variant `x` gain on R3 (+0.07
to +0.17) and lose on R4 (-0.06 to -0.29). With one constant tuned on the opened family (table T5): `cov_centre x c`,
c = 0.637: 0.802 (+0.03 [0.01, 0.06]; per set 0.820, 0.885, 0.787, 0.800, 0.716, against 0.799,
0.885, 0.770, 0.738, 0.662 for rho_S2 at c = 1); `covz_overlap_cum x c`, c = 0.602: 0.781
(+0.01 [-0.02, 0.03]); `rho_S2 x c`, c = 1.242: 0.749 (-0.02 [-0.05, 0.01]). pilot1: every
candidate except `aLb` predicts a radius above its ladder top for all 31 orbits, as measured.

**Single neighbours (`neighbour_level.md`).** 91,440 stored neighbours, each placed by its own
first-order actions.

- Share regular by position (N1; opened / R4 / pilot2 / R3 / R2b_turns20): in no zone and no centre
  passed 0.95 / 0.94 / 0.87 / 0.98 / 0.96; inside one zone before its centre 0.48 / 0.20 / 0.23 /
  0.41 / 0.55; inside one zone beyond a centre 0.17 / 0.19 / 0.07 / 0.28 / 0.24; inside two or more
  zones 0.11 / 0.05 / 0.19 / 0.20 / 0.16; beyond a centre of order 1 or 2: 0.01 / 0.02 / 0.12 / 0.10
  / 0.07. These shares are confounded with rho.
- Accuracy on the neighbours within half a decade of their orbit's radius (N2; opened / R4 / pilot2 /
  R3 / R2b / R2b_turns20): one radius rho_S2 per orbit 0.699 / 0.779 / 0.693 / 0.688 / 0.558 / 0.632;
  "no centre passed" 0.790 / 0.771 / 0.691 / 0.685 / 0.654 / 0.781; "no centre passed and in no zone"
  0.816 / 0.827 / 0.726 / 0.759 / 0.657 / 0.796; the opposite idea 0.756 / 0.758 / 0.676 / 0.728 /
  0.648 / 0.766. So the zones add 0.00 to 0.07 to the centres at the level of single neighbours, and
  the opposite idea is below "in no zone" on every set. No interval was computed for this table.
- Inside exactly one zone (N3): the share regular falls with the number of librations that fit in
  the horizon, N sqrt(F |M|): 0.94 below 0.3 (16 neighbours), 0.77 from 0.3 to 1 (43), 0.45 from 1
  to 3 (159), 0.35 from 3 to 10 (490), 0.29 above 10 (2,079). By kind: lines that involve one mode
  0.19 (order 3) and 0.09 (order 4); both modes 0.16 to 0.44.

**Where the best candidate is worst (`worst.md`, `worst_orbits.csv`; c x `cov_centre`).**

- Every orbit off by more than a factor 3 is too strict, none too generous: opened 10 of 137 (rho_S2
  16), R4 1 of 48 (2), pilot2 4 of 29 (5), R3 0 of 48 (9), R2b 55 of 95 (60), R2b_turns20 8 of 36
  (12) (W6).
- The largest errors go with a short horizon: where the limiting line makes fewer than one beat
  within the horizon (|d| N < 1) the median log ratio is 2.11 in R2b (24 orbits), 0.81 in pilot2 (1)
  and 0.50 in the opened family (2); from 1 to 4 beats 0.80 in R2b (19). The five worst orbits of R2b
  are limited by (1, 0) = 0 with 0.14 to 2.4 beats and are off by factors above 1,000; the two worst
  of pilot2 by the same line with 2.3 and 2.6 beats, off by factors 60 to 100 (W3, W7). The measured
  radius of such an orbit is a statement about N periods; the formula has no N in it.
- In the opened family the five worst are the orbits where rho_S2 is worst: an isolated line of
  order 3 or 4, four of the five involving both modes ((1, 2) = 1 twice, (3, 1) = 1, (2, 2) = 1) and
  (4, 0) = 1, with 153 to 568 turns of the slower angle, so the horizon is not the reason. Table W8:
  of the 16 orbits where rho_S2 is too strict by more than 3, `cov_centre` leaves 4, the coverage
  rules with zones 8 to 10, the overlap rules 2 to 5. The check of section 4 shows the reason for three of them:
  neighbours inside such a zone stay regular.
- R3: the orbits limited by (1, 0) = 0 are too strict (median 0.20, 25 orbits), those limited by
  (3, -1) = 0 are not (0.04, 23) (W1, W2).
- At the predicted radius the quadratic normalising transformation is not small: h2_max x amplitude
  is above 1 for 43 of 48 orbits of R4, 28 of 29 of pilot2 and 45 of 137 of the opened family (W5).
  The normal form is used at its limit there; the errors do not grow with this number in these data.

## 9. Recommended candidate (development-phase recommendation)

**For the question of this lens: do not add resonance widths or overlap to the rule.** They do not
improve transfer, their gain on R3 is not separable from omega_2, and the half-width of a typical
zone is as large as its distance from the orbit, where the pendulum formula does not hold.

**The candidate with the best transfer scores in this experiment is `cov_centre`, which uses no
width.** Exact definition (function `candidate.rho_cov_from_orbit`; test
`test_candidate.py::test_recommended_function_reproduces_the_table`):

Inputs, all from one orbit: omega (2), sigma (2), tau (2 x 2, raw units) from
`rfi.normal_form.analyse` with status "ok"; c_j(phi_g) (complex 4-vectors, j = 1, 2) on the 2,048
phases phi_g of the stretched-time grid with weights w_g (`w01_design.py`, steps A, B, D).

1. Lines. For each of the 20 vectors k with 0 < |k1| + |k2| <= 4 (first non-zero component
   positive): k0 = the whole number nearest to k.omega; divide (k1, k2, k0) by their greatest common
   divisor; drop repeats; d = k0 - k.omega.
2. Rays. For each phase g and each of the 512 fixed directions xi_m (seed sequence [20261227, 1],
   standard normal 512 x 4, rows normalised): kap_j = |xi_m . c_j(phi_g)|^2, weight w_g / 512,
   e_j = 2 pi sigma_j kap_j.
3. lam(g, m) = max over the lines of (k . tau e) / d.
4. lam* = the largest x such that the rays with lam >= x have weight at least 1/2.
5. rho_cov = 1 / sqrt(lam*).

Tie rules and undefined terms: if d = 0 for a line, rho_cov = 0. If lam* <= 0 (fewer than half of
the rays ever reach a centre), rho_cov is infinite and the orbit is reported as "no limit found";
this did not occur for any of the 441 development rows. A line with k . tau e = 0 on a ray is never
reached by that ray. A tie between lines needs no rule (a maximum is taken). Abstain when the
verdict is undecided or the twist status is not "ok".

Yes/no rule: regular at rho when the orbit is linearly stable and rho <= c x rho_cov. With no tuned
number, c = 1. **Declared tuned number:** c = 0.637, chosen so that the median log ratio of the
opened family is 0 (`scores.json`, key `tuned`); it was tuned on the opened family only and applied
unchanged to the other sets. Instead of c the share can be tuned: q = 0.25 gives the opened family a
median of -0.01 and is not better (T5, T6).

**Weakest points.**

1. It is not a result of this lens, and it is not new in the campaign: it is `FM q50` of experiment
   101, which scored below rho_S2 there by balanced accuracy at c = 1. Its advantage appears only
   under a score that ignores a constant factor.
2. At c = 1 it is too generous by a factor 1.6 to 1.8 in the opened family, R4 and pilot2, and its
   yes/no reading on R4 is worse than that of rho_S2 by 0.26 [0.16, 0.35]. It needs the constant,
   and the constant comes from the family that would carry a test.
3. Its lead in transfer rests on R3 and R2b_turns20 (R3 median -0.07 against +0.27 for rho_S2). The
   radii of R3 span a factor 3.7 and rest on two rungs of 16 neighbours; 22 of its 48 orbits have
   fewer than 20 turns of the slower angle. The upper end of the interval of its range (0.44) is
   above the point value of rho_S2 (0.33).
4. It keeps the two failures of rho_S2: orbits with few beats of the limiting line within the
   horizon, and isolated lines of order 3 or 4 in the opened family.

## 10. Limits

- Development phase; every orbit was measured before; candidates and scores were chosen with the
  outcomes in view. The intervals treat orbits as independent; they are not (mass grids; 97 of the
  101 orbits of R2b are one family).
- Five sets carry the transfer score, three of them from `liliao_large`, and two pairs share a
  catalogue subset (R4 and pilot2; R3 and pilot1). A range over five medians is a coarse statistic.
- Measured radii are interpolated between rungs half a decade apart with 16 to 64 neighbours per
  rung (a quarter decade at the top of R3).
- The resonant coefficients come from a jet of order 3: terms of order 5 and above are absent, and
  the amplitude dependence of A_k and of tau beyond that order is ignored. Lines of order 1 and 2
  were given no width.
- The pendulum formula was checked on one orbit, with a map that is not symplectic (section 4).
- The jets depend on where along the orbit the section is placed; |A_k| and the widths were not
  recomputed for a second section. tau, omega and sigma do not depend on it.
- Actions of the neighbours are first order in rho. At the radii of R3 (0.05 to 0.18) and of the
  larger rungs elsewhere the true actions differ.
- No horizon enters any candidate. Table N3 suggests that a zone acts only when at least about one
  libration fits in the horizon; this was not turned into a candidate (59 neighbours lie below one
  libration).
- The table of single neighbours is confounded with rho and has no intervals.
- Planar orbits, double precision, no interval arithmetic.

## 11. Files

| File | Content |
|---|---|
| `w_lib.py` | data loader, resonant coefficients, twist with a line kept, zones on a ray, the scoring function, bootstrap |
| `candidate.py` | every candidate radius as a function of one orbit; the recommended function `rho_cov_from_orbit` |
| `w01_design.py` to `w06_worst.py` | the six steps of section 7 |
| `test_candidate.py` | 34 tests: normalisation on synthetic maps, consistency of the coefficients, zone borders in closed form, the scoring function against experiment 101, the recommended function against `candidates.csv` and `scores.json`, and against `FM q50` of experiment 101 |
| `results/105_refine_widths/design/<set>.npz` | c_j(phi) (complex64), weights, kappa_1, kappa_2 per orbit |
| `results/105_refine_widths/candidates.csv` | 441 rows, every candidate radius |
| `results/105_refine_widths/zones_mean_ray.csv`, `coefficients.csv` | every line of every orbit on the mean ray (d, a, M, A_k, W, centre, borders, kind); |A_k| with the spread of its estimates |
| `results/105_refine_widths/scores.json`, `scores.md` | tables T1 to T6 |
| `results/105_refine_widths/neighbour_level.json`, `.md` | tables N1 to N3 |
| `results/105_refine_widths/worst.json`, `worst.md`, `worst_orbits.csv` | tables W1 to W10 |
| `results/105_refine_widths/map_check.json` | section 4 |
| `results/105_refine_widths/*_check.json`, `w0*_console.log` | checks and run logs |

One row of `results/registry.csv` records this experiment.
