# 031 Boundary, symbolic: compact closed forms for a stability boundary in the mass plane

Development study 2 of 3 for hypothesis H-boundary (PROTOCOL.md section 1). 24 December 2026.
Data tier: development only (`liliao_large / roadmap_case2`, 35,895 orbits, m3 = 1, labels from
labeller A, `results/labels_rung0/`), plus synthetic circular Lagrange orbits. No lock-box
subset was loaded and no stability quantity was computed for any lock-box orbit.

Every number below was computed here; the script and the output file are named beside it.
"Grid step" is the catalogue's mass step (0.1 for the development family). "Linearly stable"
always means: for perturbations in the plane, by the sign of labeller A's margin.

## Bottom line

1. **The development family has no compact law of the Routh kind.** No single combination of
   the masses carries the verdict (best one-variable ceiling 97.9 %, for m1 + 0.25 m2), the
   boundary has two pieces that meet at a corner, and accuracy on held-out blocks keeps rising
   with the number of fitted constants without levelling off: 2 constants 0.95, 6 constants
   0.96, 10 constants 0.97, 18 constants 0.99 (balanced accuracy, split S8, table in "Hand
   forms").
2. **The frozen procedure P2 passes the Lagrange sanity test on verdicts and boundary position,
   and recovers Routh's form in 4 of 5 splits.** On exact Lagrange data it returns a function of
   sigma2 alone whose zero is within 3.3e-4 (relative) of 1/27 in four splits. In the fifth (the
   primary split S8) it returns a 7-node expression in mu1 and sigma3 that gives the same
   verdicts on the test blocks but is not Routh's form; a direct fit shows Routh's form has the
   lower loss there, so the search missed it, also with three times the effort.
3. **On the development family the P2 formula (22 nodes, 6 constants) does not beat the best
   baseline.** Split S8, test blocks: balanced accuracy 0.957 against 0.972 for one conic per
   index edge fitted by logistic regression, 0.946 boosted trees, 0.933 nearest neighbours,
   0.952 one straight line. Extrapolation to a held-out band of the mass plane fails in one
   direction (0.504) and holds roughly in the other (0.967).
4. **Formulas for (a, b) fit their gross shape but cannot place the boundary.** A 15-node and a
   13-node expression leave 1.3 % and 2.0 % of the variance of a and b unexplained on the
   training blocks, yet the verdict derived from them has balanced accuracy 0.69 on the test
   blocks, because the tangent edge is decided by 2 - rho_hi, whose whole range is 0.1.
5. **Shortest adequate description found:** two curves m1 = h(m2), one per boundary piece, each
   a cubic or quartic (about 9 constants in all) for a root-mean-square error under half a grid
   step, in-sample. The shortest crude description is two one-constant inequalities,
   m1 M > c1 m3^2 and m1 > c2 sigma2 m3 with c1 near 128 and c2 near 28 (balanced accuracy 0.95
   on held-out interleaved blocks and 0.75 on one held-out band; boundary off by 2.6 grid steps
   in the median and 30 at the 95th percentile). It was written down after seeing the searches
   on every split.

## How to run

From the campaign root, in this order. Wall times were measured with the machine loaded
(load average 60 to 110); searches use at most 4 worker processes, each single-threaded.

| Step | Command (`.env/bin/python experiments/031_boundary_symbolic/...`) | Time |
| --- | --- | --- |
| 0 | `00_build_table.py` | 10 s |
| 1 | `01_lagrange_check.py` | 10 s |
| 2 | `02_collapse.py` | 1 min |
| 3 | `03_variants.py lagrange`, then `03_variants.py dev` | 16 min, 13 min |
| 4 | `04_hand_forms.py`, `04b_curve_complexity.py` | 3 min |
| P2 | `p2_procedure.py lagrange`, then `p2_procedure.py dev` | 11 min, 15 min |
| 5 | `05_indices_and_curves.py` | 5 min |
| 6 | `06_figures.py`, `07_constants_remark.py`, `08_determinism_check.py` | 1 min |
| 9 | `09_lagrange_effort.py`, `09b_routh_form_loss.py` | 6 min |

The first import of PySR installs Julia (206 s here). Searches are serial and deterministic:
12 searches that were run twice with identical inputs gave identical Pareto fronts and
identical evaluation counts (`08_determinism_check.py`, `determinism_check.csv`). Search output
is resumable: a search whose id is already in a `*fronts.jsonl` file is not repeated. To
regenerate from nothing, delete `results/031_boundary_symbolic/` first; step 3 for Lagrange was
run in two parts (see "Failures and changes"), which the determinism check covers.

Files: `common.py` (table, features), `p2lib.py` (splits, targets, search, selection, scores),
`p2_procedure.py` (the frozen procedure), `runner.py` (one process per search, retried if it
dies).

## Definitions used here

- **Variables** (all invariant under a common rescaling of the masses): x1 = m1/m3, x2 = m2/m3,
  mu_i = m_i/M, sigma2 = (m1 m2 + m2 m3 + m3 m1)/M^2, sigma3 = m1 m2 m3/M^3.
- **Edge functions.** With (a, b) the reduced characteristic coefficients, the two indices are
  the roots of rho^2 - a rho + b - 2. y_D = a^2 - 4(b - 2); where y_D >= 0, y_hi = 2 - rho_max
  and y_lo = 2 + rho_min. The orbit is linearly stable exactly when all three are positive.
  In the development family y_D > 0 everywhere (smallest index gap 0.32), so the verdict is
  "y_hi > 0 and y_lo > 0". For Lagrange orbits y_D alone decides.
- **Blocks** live in the unit box of the family's mass points. S8: 8 x 8 blocks, colour
  (i mod 4) XOR g[j mod 4] with g = (0, 2, 1, 3); colours 0, 1 train (32 blocks), 2 valid (16),
  3 test (16). S1: the same with 4 x 4 blocks. S2 / S2r: bands along m2, lowest 40 % train,
  next 20 % valid, top 40 % test, and the reverse. S3 / S3r: the same along m1.
- **Size** of an expression: nodes (operators, variables and constants each count 1).
- **Boundary location error**, in grid steps: zero crossings of a decision function between
  neighbouring grid points are located by linear interpolation. "true -> pred" is the distance
  from each crossing of labeller A's margin inside the test blocks to the nearest predicted
  crossing anywhere; "pred -> true" is the reverse. Linear interpolation alone leaves 0.1 to
  0.3 steps (seen on Lagrange data), and where two edge formulas meet, their relative scaling
  moves an interpolated crossing by up to 0.5 steps (seen when `variants_dev.csv` was
  regenerated after a change of scaling: same verdicts, boundary errors shifted by up to 0.54).
  Differences below half a grid step should not be read.

## Results

### 1. Shape of the family (`00_build_table.py`, `figures/fig00_maps.png`)

The orbits are hierarchical: bodies 2 and 3 form the close pair, body 1 is the outer one
(checked by integrating 12 orbits; exploratory, not saved). Exchanging bodies 2 and 3 does not
map the family to itself (234 mass pairs checked; exploratory, not saved), so nothing forces
symmetric functions of the masses.

16,739 linearly stable, 19,156 unstable. The boundary of the linearly stable region has two
pieces (`boundary_points.csv`, 466 interpolated crossings):

| Piece | Condition | Where it is the boundary | Crossings |
| --- | --- | --- | --- |
| T (tangent) | rho_hi = +2 | 0.4 <= m2 <= 11.4, m1 from 7.2 to 10.2 | 156 |
| PD (period doubling) | rho_lo = -2 | 11.5 <= m2 <= 37.6, m1 from 2.3 to 7.1 | 310 |

They cross near (m1, m2) = (7.2, 11.5). Each curve continues inside the unstable region
(304 and 161 further crossings), and rho_hi = +2 has a second branch at m1 < 0.85 that never
bounds the linearly stable region. The right-hand edge of the linearly stable region is the edge of the
family (the catalogue has no orbit beyond it), not a stability boundary.

### 2. Collapse onto one variable (`02_collapse.py`, `collapse_one_variable.csv`, `collapse_scan.csv`, `figures/fig02_collapse.png`)

"Unexplained" = share of variance left by the best function of the variable alone (100
equal-count bins, in-sample). "Ceiling" = balanced accuracy of the best verdict rule that reads
the variable alone (in-sample, optimistic). "Spread" = spread of the variable along a boundary
piece over its spread in the family (0 would mean the piece is a level set).

| Variable | Unexplained: margin | y_hi | y_lo | a | b | Ceiling | Spread T | Spread PD |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| m1 | 0.10 | 0.60 | 0.08 | 0.07 | 0.08 | 0.860 | 0.16 | 0.29 |
| m2 | 0.98 | 0.93 | 0.88 | 0.88 | 0.89 | 0.617 | 0.46 | 0.96 |
| mu1 | 0.61 | 0.89 | 0.40 | 0.40 | 0.41 | 0.728 | 0.57 | 0.31 |
| mu3 | 0.66 | 0.46 | 0.70 | 0.70 | 0.69 | 0.721 | 0.52 | 0.33 |
| sigma2 | 0.81 | 0.58 | 0.83 | 0.83 | 0.82 | 0.633 | 0.74 | 0.94 |
| sigma3 | 0.79 | 0.38 | 0.78 | 0.78 | 0.77 | 0.714 | 0.54 | 0.63 |
| m1/m2 | 0.67 | 0.92 | 0.46 | 0.46 | 0.47 | 0.715 | 1.36 | 0.07 |
| m1/(m2 + m3) | 0.61 | 0.89 | 0.40 | 0.40 | 0.41 | 0.728 | 1.03 | 0.09 |
| m1 m2 | 0.51 | 0.51 | 0.64 | 0.64 | 0.63 | 0.751 | 0.67 | 0.20 |
| m1 M (added after the searches) | 0.10 | 0.39 | 0.10 | 0.10 | 0.09 | 0.953 | 0.07 | 0.18 |
| m1/sigma2 (added after the searches) | 0.08 | 0.36 | 0.05 | 0.05 | 0.04 | 0.941 | 0.48 | 0.02 |
| best m1 cos(phi) + m2 sin(phi): phi = 14 deg, i.e. m1 + 0.25 m2 | | | | | | 0.979 | 0.04 (both pieces) | |
| best log-mass direction: phi = 14 deg | | | | | | 0.909 | | |

- (a, b) and rho_lo are, to within 4 to 8 % of their variance, functions of the outer mass
  alone, or of m1/sigma2.
- rho_hi, which decides the tangent piece, collapses onto nothing tried (at best 31 % left).
- The symmetric functions sigma2, sigma3 that carry the Lagrange law carry little here.
- Any two independent variables determine everything (the mass plane is two-dimensional), so
  the only two-variable test with content is additivity: F(m1) + G(m2) leaves 3.4 % of a, 8.7 %
  of y_hi, and the signs of the two additive fits reproduce the verdict with balanced accuracy
  0.959 in-sample (`collapse_additive.csv`).

### 3. Lagrange sanity test of the pipeline (`p2_procedure.py lagrange`, `results/.../p2/lagrange__*`, `figures/fig06_p2_lagrange.png`)

Data: 8,000 circular Lagrange orbits, m1 = 0.4 ... 80 (step 0.4), m2 = 0.05 ... 2 (step 0.05),
m3 = 1; (a, b) from the exact quartic. The closed form agrees with labeller A on 8 orbits to
7e-13 relative (`01_lagrange_check.py`, `lagrange_check.csv`). Routh: linearly stable iff
sigma2 < 1/27 = 0.0370370.

| Split | Selected formula for y_D (f > 0 predicted linearly stable) | Nodes | Zero in sigma2 | Relative difference from 1/27 | Test BA | Boundary error, median / 95 % (steps) |
| --- | --- | --- | --- | --- | --- | --- |
| S8 | (mu1 - (sigma3 + 0.961522)) * 2395.29 | 7 | not a function of sigma2 alone | | 1.000 | 0.10 / 0.18 |
| S2 | (0.0370423 - sigma2) / (0.00246326/sigma2 + 0.0108020)^2 | 10 | 0.0370423 | +1.4e-4 | 1.000 | 0.11 / 0.18 |
| S2r | (0.0370355 - sigma2) / 0.000320312 | 5 | 0.0370355 | -4.1e-5 | 1.000 | 0.12 / 0.29 |
| S3 | 1.94246/sigma2 - 52.4633 | 5 | 0.0370251 | -3.2e-4 | 0.9996 | 0.10 / 0.19 |
| S3r | (0.0370352 - sigma2) / 0.000349770 | 5 | 0.0370352 | -5.0e-5 | 1.000 | 0.13 / 0.32 |

(`constants_lagrange.csv`.) Baselines on the same test blocks: one line 0.976 to 0.999, conic
0.998 to 1.000, 5 nearest neighbours 0.797 to 0.968, boosted trees 0.798 to 0.959
(`p2_summary.csv`). In this box the Routh boundary is close to a straight line, so the line
and the conic also do well; the Lagrange test checks the pipeline, it does not rank methods.

Does the pipeline recover "linearly stable iff beta < 1"? **Verdicts and boundary: yes, in all
five splits. The form: in four of five.**

- With the variable set that contains sigma2: in S8 the search with the edge scale kept
  (mu1 - 0.96185) K at 5 nodes and built on it. On that training sample the best
  K (c - sigma2) has loss 3.23e-4 and no wrong sign, the best K (mu1 - c) 3.65e-4 and 0.075 %
  wrong signs (`09b_routh_form_loss.py`, `routh_form_loss.csv`): Routh's form was the better
  5-node expression and the search did not find it. Three times the iterations (41.0 million
  loss evaluations) returned the same 7-node expression (`09_lagrange_effort.py`). On the
  Routh boundary with body 1 dominant, mu1 can only lie between 0.9615 and 0.9619 (by hand,
  from sigma2 = mu1 (1 - mu1) + mu2 mu3 = 1/27 with 0 <= mu2 mu3 <= (1 - mu1)^2 / 4; on the
  interpolated crossings of this grid it ranges from 0.9613 to 0.9622, checked interactively),
  which is why "mu1 = constant" is so close to Routh's form on any such grid.
- With raw masses only (x1, x2; `03_variants.py lagrange`, `variants_lagrange.csv`): the search
  returns a straight line, for example x1 - 25.37 - 25.12 x2 (7 nodes), accurate to about one
  grid step in the box. It does not return Routh's conic.

### 4. Development family, frozen procedure (`p2_procedure.py dev`, `results/.../p2/dev_roadmap_case2__*`, `figures/fig06_p2_dev.png`, `fig06_fronts_dev.png`)

Selected formulas (f > 0 on both means predicted linearly stable; `p2_formulas.csv`):

| Split | y_hi (tangent edge) | y_lo (period-doubling edge) | Nodes | Constants |
| --- | --- | --- | --- | --- |
| S8 | ((x1 + 3.51534) - 204.828 mu3) (x1 - 0.486573) | 2.47184 - 82.6037 sigma2 / (x1 + mu1/0.218620) | 22 | 6 |
| S1 | (mu2/x1)^2 + x1/(mu3/0.0264152)^2 - 1.90323 | x1/sigma2 - 27.2279 | 18 | 3 |
| S2 | (x1 + (1.51372/x1)^2)/0.335508 - 33.0502 + x2 | 1.72670 - 10.8954/x1 | 17 | 5 |
| S2r | (x1 - 0.832749) ((x1 - 0.636798)/sigma2 - 20.9098) | (3 mu1)^2 + (-1.32785/x1 - mu3/0.0337830 + 1.28849)/sigma2 | 29 | 6 |
| S3 | x1 - 120.532 mu3 | x1 - 6.11076 | 8 | 2 |
| S3r | not fitted: the training band holds no sign change | not fitted | 0 | 0 |

The formulas differ in structure from split to split. Scores on the test blocks
(`p2_summary.csv`; BA = balanced accuracy; errors in grid steps):

| Split (test blocks: linearly stable / unstable / crossings) | Model | BA | Wrongly called linearly stable | Wrongly called unstable | true -> pred median | 95 % | max | pred -> true 95 % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| **S8** (5324 / 3552 / 131) | P2 formula, 22 nodes | 0.957 | 61 | 368 | 1.36 | 2.94 | 5.12 | 13.38 |
| | one line (logistic) | 0.952 | 191 | 227 | 3.91 | 27.45 | 33.89 | 5.89 |
| | conic per edge (logistic) | **0.972** | 43 | 239 | 1.87 | 2.88 | 5.73 | 5.37 |
| | 5 nearest neighbours | 0.933 | 0 | 718 | 3.57 | 11.27 | 12.45 | 13.98 |
| | boosted trees, classifier | 0.946 | 0 | 577 | 3.84 | 8.93 | 9.74 | 9.42 |
| | boosted trees, margin regression | 0.932 | 0 | 722 | 4.18 | 8.39 | 10.88 | 9.06 |
| **S1** (6202 / 1108 / 143) | P2 formula, 18 nodes | 0.839 | 356 | 0 | 3.97 | 15.84 | 22.78 | 5.17 |
| | one line | 0.810 | 397 | 136 | 4.54 | 34.06 | 41.09 | 7.02 |
| | conic per edge | 0.934 | 134 | 75 | 1.79 | 3.59 | 7.59 | 3.15 |
| | 5 nearest neighbours | 0.930 | 0 | 866 | 5.72 | 29.48 | 36.27 | 23.40 |
| | boosted trees, classifier | **0.945** | 0 | 685 | 5.99 | 29.56 | 36.34 | 9.50 |
| **S2**, train low m2, test high m2 (1763 / 2774 / 172) | P2 formula, 17 nodes | 0.504 | 0 | 1748 | 71.7 | 139.5 | 147.3 | 17.3 |
| | one line | **0.914** | 479 | 0 | 3.55 | 36.02 | 44.09 | 7.63 |
| | conic per edge | 0.873 | 702 | 0 | 6.80 | 48.39 | 56.45 | 10.38 |
| | 5 nearest neighbours; boosted trees | 0.661; 0.661 | 0 | 1195 | 18.7 | 83.9 | 91.8 | 12.1 |
| **S2r**, train high m2, test low m2 (13113 / 12521 / 200) | P2 formula, 29 nodes | 0.967 | 248 | 611 | 4.08 | 17.50 | 24.28 | 31.33 |
| | one line | 0.962 | 935 | 6 | 6.16 | 10.91 | 10.97 | 10.92 |
| | conic per edge | **0.976** | 0 | 626 | 3.47 | 14.38 | 22.59 | 7.06 |
| | 5 nearest neighbours; boosted trees | 0.884; 0.884 | 2914 | 0 | 22.1 | 36.3 | 36.8 | 32.2 |
| **S3** | test band holds 4807 linearly stable orbits and no boundary: uninformative | | | | | | | |
| **S3r** | training band holds no boundary: P2 and every baseline return "all linearly stable", BA 0.500 | | | | | | | |

Fit of the P2 formula on its own training blocks: BA 0.985 (S8), 0.987 (S2), 0.997 (S2r);
boundary error median 1.58, 1.73, 0.35 steps. So at 11 nodes per edge the formula does not
reproduce even the training boundary to one grid step, except on S2r.

Reading:

- Interleaved blocks (S8): the P2 formula locates the boundary inside the test blocks about as
  well as the conic in the forward direction (1.4 / 2.9 against 1.9 / 2.9 steps) but draws a
  predicted boundary where there is none (pred -> true 13 steps at the 95th percentile): it
  misses the turn of the tangent piece at m2 < 2 and runs on to m1 = 12 (figure). Its balanced
  accuracy is 0.015 below the conic baseline.
- Larger blocks (S1): worse for every model; the P2 formula underfits because the one-standard-
  error rule, with only one validation block on the boundary, picked 5 nodes for y_lo.
- Bands: in S2 the selected y_lo = 1.73 - 10.9/x1 is a vertical line that the top band
  contradicts; in S2r the fit carries over to the low band with a median error of 4 steps.
  Nearest neighbours and trees cannot extrapolate at all; the straight line is the most
  robust model across the two bands (0.914, 0.962).

### 5. Other targets, plain squared error (`05_indices_and_curves.py`, split S1, `l2_summary.csv`, `l2_scores.csv`)

Same grammar, cap, effort and selection rule (score: validation squared error).

| Target | Nodes | Constants | Unexplained variance: train | valid | test | Formula |
| --- | --- | --- | --- | --- | --- | --- |
| a | 15 | 4 | 0.013 | 0.009 | 0.068 | -19.8822/((1.28639 - sigma2) + x1) + mu1 - 10.4340 sigma2 + 4.91922 |
| b | 13 | 4 | 0.020 | 0.011 | 0.062 | -49.8250/((x1 + 1.48164) - sigma2) + 2.28542 + 0.617339/sigma2 |
| margin | 14 | 3 | 0.031 | 0.016 | 0.56 | -54.6708/((x1 - mu2) + 3.44454 - 4.79664 sigma2)^2 + mu2 |
| y_hi | 17 | 3 | 0.087 | 0.25 | 0.59 | (((x1 - 1.60291)/mu1)^2 - 233.643) 0.394071 mu2 sigma3^2/sigma2 |
| y_lo | 17 | 4 | 0.010 | 0.011 | 0.048 | -23.8635/(mu1 - 2 sigma2 + x1 + 1.56682) + 10.9185 (0.537228 - sigma2) |
| curve T, x1 = h(x2) | 10 | 3 | rms 0.096 (train) | | rms 0.26 (test), mass units | 2983.01/(18.0454/x2 + x2^2 + 283.004) |
| curve PD, x1 = h(x2) | 15 | 5 | rms 0.055 (train) | | rms 0.86 (test) | 15.0279 - (x2 + 0.0141980)(75.7350/((x2 + 6.77032) x2) + 0.340331) |

Verdict from these, test blocks of S1: from (a, b) BA 0.689; from the margin formula 0.856;
from y_hi, y_lo fitted by plain squared error 0.940 (boundary median 8 steps); from the two
curves 0.820 (train 0.993, boundary median 0.46 steps on train and 5.4 on test).

So: short formulas for the coefficients exist in the sense of a few per cent of variance, and
the curves can be written with 3 to 5 constants each on the blocks they were fitted to, but
neither carries the boundary into a held-out block of this size.

### 6. Hand forms (`04_hand_forms.py`, `hand_forms_scores.csv`, `hand_forms_constants.json`, `figures/fig04_hand_forms.png`; `04b_curve_complexity.py`, `curve_complexity.csv`)

Fitted on train + valid, scored on test. A line has 5 nodes and 2 constants; a conic written as
x1 (a x1 + b x2 + d) + x2 (c x2 + e) + f has 21 nodes and 5 free constants, one above the search
cap of 20; a cubic about 47 nodes and 9 free constants.

| Form | Nodes | Constants | BA: S8 | S1 | S2 | S2r | S8 boundary, median / 95 % |
| --- | --- | --- | --- | --- | --- | --- | --- |
| H1 one line, m1 + c m2 > K (c = 0.25, K = 10.5 on S8) | 5 | 2 | 0.952 | 0.810 | 0.914 | 0.962 | 3.9 / 27.4 |
| H5 two motifs, m1 > c1 mu3 and m1 > c2 sigma2 (c1 = 128.7, c2 = 28.2 on S8; post hoc) | 10 | 2 | 0.955 | 0.945 | 0.754 | 0.948 | 2.6 / 30.0 |
| H2 two lines, one per edge | 10 | 4 | 0.932 | 0.915 | 0.516 | 0.962 | 8.6 / 79.2 |
| P2 formula (section 4) | 22 | 6 | 0.957 | 0.839 | 0.504 | 0.967 | 1.4 / 2.9 |
| H3 two conics | 42 | 10 | 0.972 | 0.933 | 0.873 | 0.976 | 1.9 / 2.9 |
| H3L two conics in log masses | 50 | 10 | 0.972 | 0.921 | 0.698 | 0.693 | 1.0 / 4.9 |
| H4 two cubics | 94 | 18 | 0.986 | 0.961 | 0.834 | 0.815 | 0.5 / 4.6 |
| C3 two cubic curves m1 = h(m2) | 29 | 8 | 0.966 | 0.945 | 0.622 | 0.948 | 1.9 / 26.8 |

In-sample complexity of the two active pieces as curves m1 = h(m2), root-mean-square error in
grid steps by polynomial degree 1 ... 5:

| Piece | Best coordinates | 1 | 2 | 3 | 4 | 5 |
| --- | --- | --- | --- | --- | --- | --- |
| PD active (310 points) | log m1 against m2 | 1.78 | 1.57 | 0.14 | 0.17 | 0.03 |
| T active (156 points) | m1 against log m2 | 6.54 | 1.23 | 0.85 | 0.35 | 0.08 |

**Is there a compact law?** Not one found here. Accuracy rises with every added constant, the
formulas chosen by the search change from split to split, and richer forms extrapolate worse
(cubics: 0.986 on interleaved blocks, 0.82 to 0.83 on bands). The shortest description that
is adequate to half a grid step is the pair of curves above: a cubic for the period-doubling
piece and a quartic for the tangent piece, 9 constants, in-sample only.

### 7. Remark on constants (`07_constants_remark.py`, `constants_lagrange.csv`, `constants_dev.csv`)

A remark, not a claim.

- When the law is exact (Lagrange), the constant 1/27 comes back in each split that returns
  Routh's form, to between 4e-5 and 3e-4 relative.
- In the development family no constant comes back: the selected formulas share no structure
  across splits. Two 5-node motifs do recur on the Pareto fronts of every split that fits the
  edge: x1 - c mu3 for the tangent edge with c = 120.5, 124.9, 125.1, 125.7 (9 to 12 % wrong
  signs on the training blocks), and x1 - c sigma2 for the period-doubling edge with c = 26.6,
  27.2, 27.9, 27.9, 29.1 (4 to 6 % wrong signs; front tables in `results/.../p2/`; the same
  form with c = 26.7 and 27.5 also appears twice for the tangent edge). 27 sigma2 is the
  Lagrange parameter beta, so the second reads "m1/m3 near beta". The spread of c (9 %) is
  about 200 times the spread seen for an exact law, and the motif misplaces the boundary by
  several grid steps, so nothing here supports reading c as 27.
- Testing constants against fractions with denominators up to 12 has no power for constants of
  size 20 to 200 (10 of 22 lie within 0.1 % of such a fraction, as chance would give).

### 8. How many expressions were searched (`search_ledger.csv`)

Every search counts its loss evaluations inside Julia (each candidate expression is evaluated
at least once; constant optimisation adds repeated evaluations of the same expression, so the
count is an upper bound on distinct expressions).

| Group | Searches | Loss evaluations |
| --- | --- | --- |
| Variants, Lagrange (3 scales x 2 variable sets x 3 splits) | 18 | 131,314,650 |
| Variants, development (2 scales x 2 variable sets x 2 splits x 2 targets) | 16 | 112,709,615 |
| P2, Lagrange (5 splits x 2 scales) | 10 | 71,363,654 |
| P2, development (5 fitted splits x 2 targets x 2 scales) | 20 | 138,165,010 |
| Plain squared error: a, b, margin, y_hi, y_lo, two curves | 7 | 49,279,591 |
| Search-effort side experiment (Lagrange S8, 900 iterations) | 2 | 41,042,801 |
| Discarded: first Lagrange run on a grid whose test blocks held no boundary | 2 | 14,892,739 |
| **Total in the ledger** | **75** | **558,768,060** |

Not in the ledger: four smoke tests on toy data, about 2.6 million evaluations in the three
that were counted. Twelve of the P2 searches repeat variant searches exactly (same inputs, same
result), so the number of distinct searches is 63. Besides the searches: 7 hand forms and
3 curve fits on each of 4 splits; 16 one-variable collapses, 3 angle scans of 90 angles and
8 additive pairs.

## Recommended frozen procedure P2

Script: `p2_procedure.py` with `p2lib.py` and `runner.py`; every setting is in `p2lib.FROZEN`
and in the docstring of `p2_procedure.py`. SHA-256 at the time of writing:

    3af88c6ca50477dbc5c292c9c2beac3121b1e18f8c49630d29c64fe91e7d7311  p2lib.py
    a0455b9aaefbb7721de3457aee352b78bf7ee725629b3f6193ec2a6dfd8ae95e  p2_procedure.py
    b824e54eaa3a2071d48fae1f3ee7d6e24f844c985d40fe5cb2e435f5e915ff08  runner.py

| Item | Fixed value |
| --- | --- |
| Input | One CSV row per orbit: m1, m2, m3, a, b from the labeller. P2 loads no catalogue and computes no monodromy matrix |
| Variables | x1, x2, mu1, mu2, mu3, sigma2, sigma3 |
| Targets | y_D, y_hi, y_lo; a target is fitted only if both signs occur in the training block (each at least max(5, 0.1 %) of its points), otherwise it keeps its sign |
| Primary split | S8: 8 x 8 interleaved blocks of the unit box; 32 train, 16 valid, 16 test |
| Extrapolation splits | S2, S2r, S3, S3r; each a separate fit, reported separately, never pooled |
| Search | PySR 2.7.3, serial, deterministic, seed 20261224; operators + - * / and square; at most 20 nodes per target; 16 populations of 27; 380 cycles per iteration; 300 iterations; 64-bit constants; 4,000 seeded training points |
| Loss | (tanh f - tanh(y/s))^2; two searches per target: s = median of abs(y) on the training block ("q50"), and s = median of abs(y) over training points with a grid neighbour of opposite sign ("edge") |
| Selection | per target, among the Pareto-front members of both searches: the smallest expression whose share of wrong signs on the valid block is within one standard error (over 8 x 8 cells) of the best; ties in size go to the lower share |
| Decision | F = min of the selected f_k; predicted linearly stable iff F > 0 |
| Baselines | majority; one line (logistic regression on x1, x2); one conic per fitted target (logistic regression on quadratic features); 5 nearest neighbours; boosted trees as classifier and as regressor of the margin; all fitted on train + valid, which favours them |
| Outputs | `<tag>__<split>__formula.json` (formula, sizes, counts, hash), `__scores.csv`, `__decision.csv`, front tables |

**Applying it to the sealed family of 135,445 orbits** (m1 0.800 ... 1.100, m2 0.700 ... 1.200,
m3 = 1, step 0.001; unit box 300 x 500 steps, so an S8 block is 37.5 x 62.5 steps; S8 gives
about 67,700 train, 33,900 valid and 33,900 test orbits if the box is evenly filled):

    .env/bin/python experiments/031_boundary_symbolic/p2_procedure.py table <labels.csv> nonhier135445 0.001 0.001

The fit reads a, b only on train and valid rows: with the test rows of S8 blanked, the search
inputs and the formula hash of the development run are unchanged (checked, exploratory). So
the coordinator can produce the formula from a table whose test rows are empty, record its
hash, and score afterwards with the full table (the searches are not repeated). Labelling
train and valid rows of a lock-box family is the "candidate's own training step" of PROTOCOL
section 4 and needs the authorised opening; this study did none of it. Expected cost: at most
30 searches, 8 to 30 minutes on 4 workers.

**Recommended decision rule** (numbers to be confirmed in PROTOCOL section 7; they sit between
what the Lagrange test reaches and what the development baselines reach, and are otherwise a
judgement). On the test blocks of S8:

- T0, informative: at least 30 true boundary crossings and at least 100 orbits of each class;
  otherwise the test is declared uninformative.
- T1, size: at most 20 nodes per fitted target (enforced); total nodes and constants reported.
- T2, verdict: balanced accuracy of the P2 formula at least that of the best baseline minus
  0.005.
- T3, boundary: median true -> pred error at most 1.0 grid step, and 95th percentile at most
  3.0 grid steps in both directions.

H-boundary counts as supported on the family by P2 if T0 to T3 hold; if T0 holds and T2 or T3
fails, as not supported by P2. The word "extrapolates" may be used only for a band split that
passes T0 to T3 on its own. Under this rule: Lagrange passes on S8 and on all four bands; the
development family fails T2 (0.957 against 0.972) and T3 (median 1.36; pred -> true 13.4).

What the development study says to expect: if the sealed family's boundary is as curved as
this one, P2 will lose to the conic baseline; over the sealed family's narrow mass range
(30 % in m1, 50 % in m2, against a factor of 270 here) the indices may be close to low-order
polynomials, in which case the conic baseline will be strong and T2 will be the binding test.
Neither statement was tested on sealed data.

## Failures and changes

**What was changed after looking** (everything below was decided on development or synthetic
data; none of it touched a lock-box subset):

1. Lagrange grid: the first grid (m2 up to 4) put no boundary in the test blocks, so every
   baseline scored 1.000; changed to m2 up to 2. The first run is kept under `discarded/`.
2. Loss scale: first the median of abs(y) alone. On Lagrange data that gives correct verdicts
   but long expressions; the edge scale gives Routh's 5-node form (`variants_lagrange.csv`). On
   the development family the median scale did better on the validation band of S2r (0.981
   against 0.938, `variants_dev.csv`). P2 now runs both and pools the candidates.
3. Selection score: validation loss was replaced by the share of wrong signs, because losses
   on two scales are not comparable.
4. Primary split: 4 x 4 blocks (S1) were replaced by 8 x 8 (S8) after the S1 test scores of
   the variants had been seen (0.72 to 0.92) and after noticing that only one S1 validation
   block contains the boundary. **The S8 numbers of the development family are therefore not a
   clean held-out estimate**: the design was chosen with knowledge of test-block scores of the
   same family.
5. The conic-per-edge baseline was added to P2 after hand conics were seen to beat the search.
6. Not changed after the first search: grammar, cap of 20 nodes, search effort, seed, variable
   set (raw masses alone were compared and not adopted: worse on Lagrange, mixed here).

**Failures.**

- `rfi.jobs.run` stopped making progress when one worker died of a segmentation fault inside
  Julia's garbage collector (machine load 60): the pool waited for the lost job. 12 of 18
  searches had been written; the run was killed and finished with `runner.py` (one process per
  search, Julia with one thread, retry on death). No search needed a retry afterwards.
- The search missed Routh's form on Lagrange split S8 (section 3).
- P2 on the development band split S2: balanced accuracy 0.504.

## Limits and things not verified

- One family. Blocks of one mass plane are not independent units; no interval is given for
  any score, and with a single family none can honestly be.
- The development test blocks were looked at more than once (variants, hand forms, the choice
  of S8). Treat every development score as optimistic.
- Labels are labeller A at rung 0 (double precision, two tolerances); labeller B's cross-check
  was not available to this study. The smallest abs(margin) in the family is 6.5e-7 with error
  estimates near 1e-12, and no orbit is undecided, so the verdicts used here do not depend on
  the precision ladder. P2's scoring takes the sign of the margin for every row; the three-way
  scoring of undecided orbits required by PROTOCOL section 3.7 is **not implemented**.
- "Planar perturbations only", as for the labels.
- The search is a heuristic: 300 iterations did not always reach the best expression of a
  given size (Lagrange S8), and three times the effort did not either. Pooling several seeds
  is an untested remedy.
- P2 cannot predict a boundary that the training block does not contain (S3r): with no sign
  change it returns a constant.
- The decision-rule numbers (0.005, 1.0, 3.0 grid steps, 30 crossings) are proposals.
- The orbit-geometry check, the test of the exchange of bodies 2 and 3, the blanked-test-rows
  check and the whole-family score of the two-motif form were run interactively and leave no
  output file.
- No literature search was done here; whether the two motifs or the boundary curves of this
  family appear in print is unknown to this study.

## Output files (`results/031_boundary_symbolic/`)

| File | Content |
| --- | --- |
| `dev_table.csv` | masses, period, (a, b), indices, margin, verdict for 35,895 orbits |
| `boundary_points.csv` | 1,193 interpolated crossings of rho_hi = +2 and rho_lo = -2, with piece and `active` flag |
| `collapse_one_variable.csv`, `collapse_scan.csv`, `collapse_additive.csv` | section 2 |
| `lagrange_check.csv` | closed form against labeller A, 8 orbits |
| `variants/`, `variants_lagrange.csv`, `variants_dev.csv` | step 3: fronts, formulas and scores per scale, variable set, split and selection rule |
| `p2/` | frozen-procedure runs: `*__fronts.jsonl`, per split `formula.json`, `scores.csv`, `decision.csv`, per target `front.csv`, search inputs `.npz` |
| `p2_summary.csv`, `p2_formulas.csv` | sections 3 and 4 |
| `hand_forms_scores.csv`, `hand_forms_constants.json`, `curve_complexity.csv` | section 6 |
| `l2/`, `l2_summary.csv`, `l2_scores.csv` | section 5 |
| `constants_lagrange.csv`, `constants_dev.csv` | section 7 |
| `search_ledger.csv` | every search with its count of loss evaluations |
| `determinism_check.csv` | 12 repeated searches, all identical |
| `effort/`, `routh_form_loss.csv` | side experiment of section 3 |
| `discarded/` | the first Lagrange run (old grid) |
