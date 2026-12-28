# Experiment 030: sparse-anchor surrogates of the stability coefficients (H-boundary, development study 1 of 3)

Written 24 December 2026. Development tier only: `liliao_large / roadmap_case2` (35,895 planar
orbits, m3 = 1, periodic up to a fixed rotation), the 21 `benchmarks`, and a closed-form family
built here. No lock-box subset was loaded, and no lock-box quantity was computed.

## Purpose

Test this idea on the development family: the reduced characteristic coefficients (a, b) of an
orbit (its two stability indices are the roots of rho^2 - a rho + (b - 2)) vary smoothly with
the masses along a continuation family, so a formula of stated size fitted to (a, b) at a few
**anchor** orbits should give the linear-stability verdict and the position of the stability
boundary elsewhere in the mass plane, and do so better than any model fitted to the yes/no
labels of the same anchors. Then recommend one frozen procedure, P1, for a single unchanged
application to a sealed family.

## Short answer

All numbers below are computed here (scripts and output files are listed under "Files").

1. **Interpolation (anchors spread over the family): the idea holds from about 75 anchors up, and
   fails below about 50.** With P1, balanced accuracy on the non-anchor orbits is 0.9853 at
   n = 100, 0.9989 at n = 300 and 0.99997 at n = 1,000 (1 wrong verdict in 34,895). The best of
   up to 42 label-only baselines on the same anchors, picked with the test labels, reaches
   0.9801, 0.9848 and 0.9884 (687, 521 and 404 wrong). At n = 10, 20 and 30 the label-only
   baselines are better than P1 (for example 1,123 against 2,357 wrong at n = 30).
2. **Boundary location.** With 1,000 anchors the predicted boundary coincides with the
   labeller's on the 0.1 grid except at one grid edge (largest distance 0.07 in mass units); the
   best baseline is off by 0.10 on average and 0.28 at worst. With 300 anchors P1 is within
   0.009 on average of the true boundary but also draws a small spurious island 6 mass units
   away from it.
3. **Extrapolation across a gap: the advantage does not survive.** With anchors confined to a
   block that holds 40% of the family and the test block beyond a gap, P1's balanced accuracy
   averages 0.68 to 0.73 over nine layouts, the five cross-validated baselines average 0.62 to
   0.76, and the best baseline picked with the test labels averages 0.83 to 0.85. P1 beats that
   best baseline in 1, 1 and 2 of 9 layouts (n = 30, 100, 300).
   **Short range only:** within 0.2 in log mass of the training block (masses up to about 20%
   outside it) P1 keeps balanced accuracy 0.98 to 0.999 against 0.92 to 0.96 for the best
   cross-validated baseline; between 0.2 and 0.4 it is 0.94 to 0.97 against 0.88 to 0.95 (equal
   at n = 30); beyond 0.8 every model is near chance.
4. **What kind of formula.** A global polynomial or rational function in the masses is a poor
   surrogate on this family (it needs degree 20, 231 terms per coefficient, to get below 110
   wrong verdicts). The working surrogate is a spline with one term per anchor, so its "stated
   size" is n + 6 terms per coefficient. On mass windows as narrow as the sealed family's box a
   degree-4 polynomial (15 terms per coefficient) fitted to 30 anchors makes no error at all.
5. **Two weaknesses found.** (i) Noise: relative noise of 1e-4 in the anchors' (a, b) raises the
   errors at n = 1,000 from 1 to about 420; 1e-6 raises them to 6; 1e-8 does nothing. (ii) On a
   second family with a closed form (circular Lagrange, Routh's boundary), P1 in log-mass
   variables has no consistent advantage over label-only models up to n = 100 (wrong verdicts
   of about 3,500: 103 against 87 at n = 30, 102 against 155 at n = 50, 46 against 30 at
   n = 100); the same spline in the mass ratios themselves has (27, 20 and 5 wrong). P1 locates
   Routh's boundary to within one grid step from n = 50. P1 also marks as linearly unstable a thin strip
   where one index touches -2 without crossing it.

## How to run

From the investigation root, in this order (each script says what it writes):

```
.env/bin/python experiments/030_boundary_surrogate/s00_build_table.py          # 10 s
.env/bin/python experiments/030_boundary_surrogate/s01_map.py                  # 1 min
.env/bin/python experiments/030_boundary_surrogate/s02_interp.py               # 2.6 min, 3 workers
.env/bin/python experiments/030_boundary_surrogate/s03_extrap.py               # 2.7 min, 3 workers
.env/bin/python experiments/030_boundary_surrogate/s04_windows.py              # 3.0 min, 3 workers
.env/bin/python experiments/030_boundary_surrogate/p1_procedure.py             # writes p1_definition.json
.env/bin/python experiments/030_boundary_surrogate/s05_p1_eval.py              # 2.7 min, 3 workers
.env/bin/python experiments/030_boundary_surrogate/s06_report.py               # 1 min
.env/bin/python experiments/030_boundary_surrogate/s07_selftest_lagrange.py    # 2 min, 1 process
```

Times are wall-clock on the shared 14-core machine, as measured in the runs reported here. The
JSONL outputs are resumable: delete a file to recompute it. Seeds are fixed in the scripts.
Requirements: the campaign environment `.env` and `results/labels_rung0/liliao_large__roadmap_case2.jsonl`.

## Files

Code (this folder):

| File | What it is |
|---|---|
| `p1_procedure.py` | **The recommended procedure P1 as a function with no free parameter** (numpy only) |
| `p1_definition.json` | The same definition as data |
| `bs_lib.py` | Variables, anchor rules, function classes, targets, decision rule, metrics (incl. the boundary location error) |
| `bs_run.py` | Fits every surrogate and every label-only baseline on one anchor set and scores them |
| `s00` ... `s07` | The steps listed above |
| `fig_*.png` | Figures (regenerated by s01, s06, s07) |

Outputs (`results/030_boundary_surrogate/`):

| File | What it is |
|---|---|
| `dev_table.npz` | Masses joined with Labeller A's rung-0 output: a, b, indices, margin, verdict, closure, period (35,895 rows) |
| `map_summary.json` | Counts, boundary pieces, smoothness numbers, all-data polynomial fits |
| `interp.jsonl` | s02: 120 anchor designs x about 100 models each (11,878 scored rows) |
| `extrap.jsonl`, `extrap_layouts.json` | s03: 9 layouts x 4 variable sets x 3 anchor counts (10,464 scored rows); layout sizes |
| `windows.jsonl`, `windows_table.json` | s04: 15 sub-windows x 3 variable sets x up to 6 anchor counts; window sizes |
| `p1_eval.jsonl` | s05: P1 and baselines; parts `ladder`, `starts`, `noise`, `extrap`, `windows` |
| `tables.md`, `summary.json` | s06: every table below (T2 to T9), and headline numbers as data |
| `selftest.json`, `lagrange.json` | s07: checks of `p1_procedure.py`; the closed-form family |
| `*.log` | Run summaries |

## Definitions used in every table

- **Label.** Labeller A, rung 0 (double precision at two integrator tolerances): "linearly stable"
  when the signed margin is positive. All 35,895 orbits are decided (16,739 linearly stable,
  19,156 linearly unstable). Labeller A has not yet been cross-checked by the second labeller.
- **Decision rule for every coefficient surrogate.** The exact margin formula
  (`rfi.labels.margin_two_pairs`) applied to the fitted (a, b); linearly stable when positive.
- **Test set.** Interpolation: every orbit that is not an anchor. Extrapolation: the test block.
- **Balanced accuracy**, with the confusion table; positive class = linearly stable.
- **Boundary location error**, in mass units (the catalogue grid step is 0.1). B_true = the
  mid-points of the grid edges joining a linearly stable and a linearly unstable orbit by the
  labeller (466 edges). B_pred = the same with predicted verdicts. `t2p` = distance from each
  point of B_true to the nearest point of B_pred; `p2t` = the reverse. Reported: mean, 95th
  percentile and maximum of each, and the symmetric mean (mean t2p + mean p2t) / 2. An error
  below about half a grid step cannot be seen. A large p2t with a small t2p means a spurious
  predicted boundary far from the true one.
- **|margin| strata**, fixed before any score: 0-0.001, 0.001-0.003, 0.003-0.01, 0.01-0.032,
  0.032-1, above 1.
- **Size of a formula**: number of fitted terms per coefficient.
- **"Best baseline"** always means the best of all label-only models at that anchor set
  **chosen with the test labels**. It is an upper bound for the baselines, so comparisons against
  it are conservative for P1. Baselines whose hyper-parameters are chosen by cross-validation on
  the anchors alone are named `logit_cv`, `knn_cv`, `mlp`, `svm_rbf`; `gbt` uses fixed settings.

## T1. Map of the development family (s01; `fig_map.png`, `fig_cuts.png`, `fig_alldata_fit.png`)

![map](fig_map.png)

| Quantity | Value |
|---|---|
| Orbits; mass range | 35,895; m1 0.1 to 27.4, m2 0.1 to 37.9, m3 = 1, grid step 0.1, one orbit per mass point |
| Where orbits exist | One connected region with a curved outer edge; 1,105 orbits lie on that edge (642 linearly stable, 463 linearly unstable), so the edge of existence is not a stability boundary |
| Verdicts | 16,739 linearly stable (upper part of the region, larger m1), 19,156 linearly unstable |
| Indices | Always real in this family (discriminant between 0.10 and 649): **no collision of the two indices anywhere**. One index, rho_hi, stays between 1.901 and 2.113; the other, rho_lo, runs from -23.6 to 1.68 |
| Boundary pieces (466 grid edges) | rho_hi crosses +2 on 155 edges (m2 from 0.4 to 11.35, m1 between 7.2 and 10.25); rho_lo crosses -2 on 309 edges (m2 from 11.6 to 37.6, m1 between 2.35 and 7.15); both cross on 2 edges at the corner near (m1, m2) = (7.2, 11.3) |
| Kinds of linearly unstable orbit | only rho_hi > 2: 2,819; only rho_lo < -2: 2,310; both: 14,027 |
| Margins | Linearly stable orbits: at most 0.0307, median 0.0104, 5% below 0.00088. Linearly unstable: median -1.27, 5% above -0.0032. So 2,545 linearly stable orbits (15%) have margin below 0.003 |
| Smoothness in the masses | a and b are smooth on the grid: in the upper half of the region the fourth difference of a along m1 has median 2.5e-8 and maximum 7.6e-7 (the data's noise floor is at or below that). Curvature is concentrated at small masses: the second difference of a along m1 has median 7.6e-4 and maximum 4.4 |
| Kinks | The margin has kinks (range 21.6, second difference up to 4.4 at the switch between its branches); a and b have none |

Polynomial fitted by least squares to **all** orbits (a smoothness measure, not a prediction):
wrong verdicts out of 35,895 when the exact margin formula is applied to the fit.

| Variables | degree 8 (45 terms): target (a, b) / indices | degree 16 (153 terms) | degree 24 (325 terms) | RMS error of a at degree 24 |
|---|---|---|---|---|
| mass ratios m1/m3, m2/m3 | 5,400 / 1,542 | 1,692 / 102 | 893 / 78 | 3.0e-2 |
| square roots of the mass ratios | 2,016 / 613 | 177 / 40 | 22 / 4 | 7.7e-4 |
| logarithms of the mass ratios | 1,543 / 443 | 127 / 56 | 25 / 11 | 2.7e-3 |
| mass fractions m1/M, m2/M | 2,202 / 580 | 364 / 104 | 61 / 29 | 1.4e-2 |
| symmetric functions of the mass fractions (Routh's variable and the product) | 9,142 / 9,177 | 8,732 / 8,726 | 8,611 / 8,601 | 2.2 |

Reading: (a, b) are smooth but not polynomial-like over a mass range of a factor 270 to 380;
logarithms or square roots of the mass ratios are the better variables; the symmetric functions
cannot work because the three bodies play different roles in this family. Fitting the indices
gives fewer wrong verdicts than fitting (a, b) at the same error in a, because the verdict hangs
on rho_hi - 2, which is 100 times smaller than the range of a and b.

## Candidate procedures (s02)

- **Anchor rules (no label information):** farthest-point ordering over the catalogue's mass
  points in the model's variables (nested in n); uniformly random subsets (3 seeds).
- **Anchor counts:** 10, 20, 30, 50, 75, 100, 150, 200, 300, 500, 750, 1,000.
- **Variables:** mass ratios (`m`), their square roots (`sqrtm`), their logarithms (`logm`), mass
  fractions (`frac`), each mapped affinely to [-1, 1]^2.
- **Function classes and sizes:** polynomial of total degree d = 1 ... 20 ((d+1)(d+2)/2 terms);
  Chebyshev tensor basis of degree d x d, d = 2 ... 10 ((d+1)^2 terms); rational P_d / Q_e with
  (d, e) from (2,1) to (8,4) (terms of P plus terms of Q minus 1); polyharmonic splines through
  the anchors: thin-plate r^2 log r and cubic r^3 (n + 3 terms), quintic r^5 (n + 6 terms).
  Least-squares classes are used only when n is at least twice the number of terms.
- **Fitted targets:** (a, b); the sorted indices; asinh of p(+2) = b - 2a + 2 and p(-2) = b + 2a + 2
  (a compressed form of the two threshold functions); the signed margin; the label (+1 / -1).
- **Label-only baselines on the same anchors:** logistic regression on the same polynomial basis
  (degrees 1 to 8, and degree and penalty chosen by cross-validation); k nearest neighbours;
  gradient-boosted trees (200 trees, depth 3); a neural network (two hidden layers of 32);
  a support-vector machine with a radial kernel; and the same function classes fitted to the label.

## T2. Candidate function classes, interpolation split, farthest-point anchors (s02)

Wrong verdicts out of about 35,000 test orbits; minimum over the sizes allowed at that n (terms <= n / 2 for least-squares classes) and over the variable sets m, sqrtm, logm, frac. Choosing the minimum uses the test labels, so each cell is an optimistic bound for its class.

| fitted target | function class | n=30 | n=100 | n=300 | n=1000 |
|---|---|---|---|---|---|
| (a, b) | polyharmonic spline (n + 3 or n + 6 terms) | 1159 | 203 | 32 | 1 |
| (a, b) | polynomial, total degree d | 4426 | 2099 | 184 | 64 |
| (a, b) | Chebyshev tensor, degree d x d | 9389 | 4235 | 884 | 589 |
| (a, b) | rational P_d / Q_e | 5989 | 1912 | 1078 | 1340 |
| sorted indices | polyharmonic spline (n + 3 or n + 6 terms) | 315 | 121 | 34 | 1 |
| sorted indices | polynomial, total degree d | 2673 | 981 | 54 | 12 |
| sorted indices | Chebyshev tensor, degree d x d | 5481 | 1734 | 223 | 87 |
| sorted indices | rational P_d / Q_e | 1267 | 448 | 132 | 108 |
| asinh of p(+2), p(-2) | polyharmonic spline (n + 3 or n + 6 terms) | 1284 | 244 | 90 | 13 |
| asinh of p(+2), p(-2) | polynomial, total degree d | 4377 | 1689 | 641 | 98 |
| asinh of p(+2), p(-2) | Chebyshev tensor, degree d x d | 7538 | 2864 | 973 | 549 |
| signed margin | polyharmonic spline (n + 3 or n + 6 terms) | 3478 | 3145 | 1774 | 845 |
| signed margin | polynomial, total degree d | 4542 | 4242 | 2645 | 2544 |
| signed margin | Chebyshev tensor, degree d x d | 4707 | 4392 | 4521 | 3462 |
| yes/no label (+1/-1) | polyharmonic spline (n + 3 or n + 6 terms) | 1783 | 1438 | 819 | 404 |
| yes/no label (+1/-1) | polynomial, total degree d | 1607 | 807 | 551 | 231 |
| yes/no label (+1/-1) | Chebyshev tensor, degree d x d | 2056 | 767 | 608 | 229 |
| yes/no label (+1/-1) | rational P_d / Q_e | 1400 | 803 | 742 | 601 |

Spline surrogate of (a, b): wrong verdicts by variable set and kernel (farthest-point anchors in that variable set).

| variables | kernel | 30 | 100 | 300 | 1000 |
|---|---|---|---|---|---|
| frac | spline_cubic | 6737 | 3282 | 1221 | 206 |
| frac | spline_quintic | 7749 | 1909 | 577 | 95 |
| frac | spline_tps | 5227 | 3383 | 1414 | 334 |
| logm | spline_cubic | 2438 | 769 | 91 | 13 |
| logm | spline_quintic | 2402 | 524 | 32 | 1 |
| logm | spline_tps | 2238 | 913 | 151 | 26 |
| m | spline_cubic | 2176 | 749 | 333 | 99 |
| m | spline_quintic | 2247 | 1320 | 245 | 37 |
| m | spline_tps | 1527 | 722 | 204 | 58 |
| sqrtm | spline_cubic | 2633 | 259 | 70 | 8 |
| sqrtm | spline_quintic | 6486 | 290 | 137 | 9 |
| sqrtm | spline_tps | 1159 | 203 | 67 | 17 |

Same, uniformly random anchors (mean of 3 seeds) against farthest-point anchors; spline_quintic, target (a, b).

| vs | rule | 30 | 100 | 300 | 1000 |
|---|---|---|---|---|---|
| logm | fps | 2402 | 524 | 32 | 1 |
| logm | random | 2038 | 802 | 285 | 88 |
| m | fps | 2247 | 1320 | 245 | 37 |
| m | random | 5278 | 1465 | 376 | 101 |


![candidates](fig_candidates.png)

Reading of T2:

- The spline through the anchors is the only class that reaches a few wrong verdicts. Global
  polynomials need more than 150 terms; rational functions and tensor bases are worse.
- The signed margin is a bad target (kinks and a range of 21 against a decision scale of 0.01).
  The label is a better target than the margin.
- The sorted indices are a better target than (a, b) below about 200 anchors and equal above.
  P1 still uses (a, b): the indices have a square-root singularity where they collide, and a
  complex pair cannot be written as two real indices. This family has no such collision, so the
  choice cannot be tested on it; the Lagrange check below is the test (the naive index target
  fails there by construction).
- Logarithms of the mass ratios with the quintic kernel are best from 150 anchors up.
- Farthest-point anchors matter: random anchors give 285 and 88 wrong at n = 300 and 1,000,
  against 32 and 1.

## The recommended procedure P1

Machine-readable: `p1_procedure.py` (function `run`) and `p1_definition.json`. SHA-256 at the
time of the runs reported here (also in `results/030_boundary_surrogate/selftest.json`):
`p1_procedure.py` a1703b3cb26d08bcd29276e4c514be604e54704aec180b481bfaa14c363f9985,
`p1_definition.json` 762da0e96c29b3b3de51b083e24793d60500b069e9c0c1eed8e2c6f31fbf4b19.
P1 is a recommendation; it is frozen only when the coordinator records a checksum in the logbook.

| Choice | P1 |
|---|---|
| Variables | u = ln(m1/m3), v = ln(m2/m3); shifted to the centre of the family's bounding box and divided by half its longer side (one scale for both) |
| Anchor rule | Farthest-point ordering of the family's mass points in those variables, started at the point nearest the box centre; rows sorted by (m1, m2, m3) and coordinates rounded to 9 decimals so that the ordering does not depend on row order or rounding. No label is used |
| Anchor count | **n = 1,000**. Declared secondary sizes, from the same ordering cut short: 30, 100, 300 |
| Usable anchor | finite (a, b), closure at most 1e-6, the labeller's last two runs agree to 1e-7 (1 + \|value\|); otherwise the orbit is skipped and the ordering continues |
| Target | (a, b) at the anchors, untransformed |
| Function class | For each coefficient, the quintic polyharmonic spline through the anchors: sum of w_i \|x - x_i\|^5 plus a polynomial of total degree 2, with the six usual side conditions. **n + 6 terms per coefficient** (1,006 at n = 1,000), no smoothing |
| Decision rule | Exact margin formula applied to the fitted (a, b); linearly stable when positive |
| Scored on | Non-anchor orbits only |
| Reported with it | Leave-one-out residuals at the anchors and the number of anchors whose leave-one-out verdict is wrong (uses no test label) |

Why n = 1,000 and not 300: the advantage over label-only models grows with n (T4), the sealed
family has 3.8 times as many orbits, and its structure is unknown. The cost is 1,000 labeller
runs, 0.74% of that family. The nested sizes give the learning curve at no extra cost.

Checks of the function (s07, `selftest.json`): run end to end from `rfi.catalog` and the label
file it reproduces the scores of T3 at n = 30, 100, 300, 1,000 with no anchor skipped; it agrees
with SciPy's `RBFInterpolator` to 4.5e-8; the anchor ordering is unchanged when rows are permuted
or all masses are multiplied by a constant; the residual at the anchors is 3.5e-8; the
leave-one-out formula agrees with brute-force refits to 1e-10 at 12 anchors.

## P1 on the development family

## T3. Procedure P1 on the whole development family (interpolation split), by number of anchors

Positive class = linearly stable. Test set = all non-anchor orbits. Boundary errors in mass units (grid step 0.1): mean distance from the true boundary to the predicted one (t2p), from the predicted to the true one (p2t), and the largest of all those distances (max). `LOO mism.` = anchors whose leave-one-out verdict is wrong (P1's own diagnostic, no test label used).

| n | terms | bal. acc. | TP | FN | FP | TN | wrong | t2p | p2t | max | rms a | LOO mism. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 10 | 16 | 0.75813 | 8723 | 8013 | 95 | 19054 | 8108 | 0.725 | 5.495 | 17.16 | 6.8e-01 | 1 |
| 20 | 26 | 0.90372 | 15164 | 1570 | 1890 | 17251 | 3460 | 0.475 | 4.419 | 16.92 | 4.4e-01 | 4 |
| 30 | 36 | 0.93419 | 15607 | 1125 | 1232 | 17901 | 2357 | 0.270 | 2.318 | 16.56 | 1.8e-01 | 3 |
| 50 | 56 | 0.96678 | 15755 | 976 | 155 | 18959 | 1131 | 0.147 | 1.942 | 16.88 | 1.6e-01 | 6 |
| 75 | 81 | 0.98958 | 16442 | 283 | 75 | 19020 | 358 | 0.042 | 1.261 | 17.04 | 1.0e-01 | 6 |
| 100 | 106 | 0.98526 | 16380 | 345 | 169 | 18901 | 514 | 0.094 | 1.400 | 17.04 | 5.5e-02 | 6 |
| 150 | 156 | 0.99687 | 16617 | 101 | 4 | 19023 | 105 | 0.017 | 0.179 | 4.20 | 1.8e-02 | 1 |
| 200 | 206 | 0.99801 | 16659 | 48 | 21 | 18967 | 69 | 0.014 | 0.110 | 6.07 | 1.4e-02 | 1 |
| 300 | 306 | 0.99892 | 16663 | 29 | 8 | 18895 | 37 | 0.009 | 0.088 | 6.07 | 1.2e-02 | 1 |
| 500 | 506 | 0.99960 | 16639 | 7 | 7 | 18742 | 14 | 0.004 | 0.004 | 0.10 | 6.3e-03 | 1 |
| 750 | 756 | 1.00000 | 16611 | 0 | 0 | 18534 | 0 | 0.000 | 0.000 | 0.00 | 1.6e-03 | 1 |
| 1000 | 1006 | 0.99997 | 16551 | 0 | 1 | 18343 | 1 | 0.000 | 0.000 | 0.07 | 1.1e-03 | 1 |

## T4. P1 against label-only baselines fitted to the yes/no labels of the same anchors

Balanced accuracy on the non-anchor orbits. Baselines use the variables of P1 (`logm_iso`) unless marked `m_iso` (mass ratios). `*_cv`, `mlp`, `svm_rbf`: hyper-parameters by cross-validation on the anchors. `best baseline` = the best of all baseline rows at that n, chosen with the test labels (optimistic for the baselines).

| n | P1 | logit_cv | knn_cv | gbt | mlp | svm_rbf | mlp|m_iso | svm_rbf|m_iso | label spline quintic | label spline tps | best label poly (LS) | best logit poly | best baseline | which | wrong: P1 / best baseline |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 10 | 0.7581 | 0.7279 | 0.7133 | 0.8335 | 0.8273 | 0.7213 | 0.8978 | 0.7006 | 0.7896 | 0.8105 | 0.8568 | 0.9010 | 0.9010 | logit_poly1|m_iso | 8108 / 3787 |
| 20 | 0.9037 | 0.8121 | 0.7542 | 0.8353 | 0.8424 | 0.7902 | 0.9366 | 0.7458 | 0.7470 | 0.7779 | 0.9499 | 0.8915 | 0.9499 | ls_poly3|m_iso | 3460 / 1745 |
| 30 | 0.9342 | 0.8479 | 0.8641 | 0.8500 | 0.8127 | 0.8514 | 0.9099 | 0.9295 | 0.9124 | 0.8815 | 0.9687 | 0.9194 | 0.9687 | ls_poly3|m_iso | 2357 / 1123 |
| 50 | 0.9668 | 0.8075 | 0.8712 | 0.8499 | 0.8116 | 0.8410 | 0.9022 | 0.8950 | 0.9298 | 0.8829 | 0.9631 | 0.9142 | 0.9631 | ls_poly3|m_iso | 1131 / 1335 |
| 75 | 0.9896 | 0.8686 | 0.8968 | 0.8962 | 0.9573 | 0.8778 | 0.9358 | 0.9597 | 0.8968 | 0.9093 | 0.9761 | 0.9782 | 0.9782 | logit_poly2|logm_iso | 358 / 766 |
| 100 | 0.9853 | 0.8828 | 0.8958 | 0.8987 | 0.9750 | 0.9239 | 0.9282 | 0.9236 | 0.9092 | 0.9184 | 0.9707 | 0.9801 | 0.9801 | logit_poly4|logm_iso | 514 / 687 |
| 150 | 0.9969 | 0.9656 | 0.8667 | 0.9016 | 0.9734 | 0.9725 | 0.9300 | 0.9328 | 0.9415 | 0.9417 | 0.9563 | 0.9790 | 0.9790 | logit_poly2|logm_iso | 105 / 726 |
| 200 | 0.9980 | 0.9790 | 0.9405 | 0.8999 | 0.9775 | 0.9840 | 0.9778 | 0.9720 | 0.9475 | 0.9529 | 0.9812 | 0.9864 | 0.9864 | logit_poly3|m_iso | 69 / 478 |
| 300 | 0.9989 | 0.9846 | 0.9428 | 0.9249 | 0.9788 | 0.9564 | 0.9788 | 0.9697 | 0.9571 | 0.9613 | 0.9848 | 0.9830 | 0.9848 | ls_poly6|logm_iso | 37 / 521 |
| 500 | 0.9996 | 0.9847 | 0.9677 | 0.9512 | 0.9826 | 0.9861 | 0.9838 | 0.9843 | 0.9709 | 0.9716 | 0.9873 | 0.9865 | 0.9873 | ls_poly12|logm_iso | 14 / 473 |
| 750 | 1.0000 | 0.9888 | 0.9757 | 0.9553 | 0.9895 | 0.9811 | 0.9888 | 0.9857 | 0.9771 | 0.9779 | 0.9888 | 0.9883 | 0.9895 | mlp|logm_iso | 0 / 382 |
| 1000 | 1.0000 | 0.9876 | 0.9778 | 0.9631 | 0.9865 | 0.9840 | 0.9884 | 0.9846 | 0.9793 | 0.9792 | 0.9852 | 0.9880 | 0.9884 | mlp|m_iso | 1 / 404 |

Polynomial surrogates of (a, b) on the same anchors (least squares, variables of P1; `P1C` is degree 12). Wrong verdicts.

| n | P1 (spline) | degree 2 (6 terms) | degree 4 (15 terms) | degree 6 (28 terms) | degree 8 (45 terms) | degree 12 (91 terms) | degree 16 (153 terms) | degree 20 (231 terms) |
|---|---|---|---|---|---|---|---|---|
| 10 | 8108 | - | - | - | - | - | - | - |
| 20 | 3460 | 15058 | - | - | - | - | - | - |
| 30 | 2357 | 13916 | 5569 | - | - | - | - | - |
| 50 | 1131 | 14621 | 5893 | - | - | - | - | - |
| 75 | 358 | 14146 | 5789 | 9312 | - | - | - | - |
| 100 | 514 | 14444 | 6636 | 9568 | 1838 | - | - | - |
| 150 | 105 | 14198 | 5544 | 8890 | 1860 | - | - | - |
| 200 | 69 | 13628 | 6116 | 8932 | 1959 | 575 | - | - |
| 300 | 37 | 13156 | 6428 | 8207 | 1977 | 553 | - | - |
| 500 | 14 | 12575 | 6175 | 7608 | 1995 | 521 | 124 | 162 |
| 750 | 0 | 12015 | 6228 | 7692 | 2002 | 508 | 145 | 108 |
| 1000 | 1 | 11213 | 5975 | 7137 | 1897 | 505 | 143 | 108 |

## T5. P1 and the best baseline, stratified by |margin| (labeller's margin), n = 100, 300, 1000

Cells: wrong / orbits in the stratum (linearly stable ones wrong + linearly unstable ones wrong). Strata fixed in advance. Every linearly stable orbit of this family has margin < 0.032.

| n | model | 0-0.001 | 0.001-0.003 | 0.003-0.01 | 0.01-0.032 | 0.032-1 | 1-inf |
|---|---|---|---|---|---|---|---|
| 100 | P1 | 165 / 1308 (110+55) | 31 / 2136 (23+8) | 85 / 6626 (70+15) | 172 / 9700 (142+30) | 61 / 5462 (0+61) | 0 / 10563 (0+0) |
| 100 | best baseline (logit_poly4|logm_iso) | 223 / 1308 (169+54) | 111 / 2136 (106+5) | 258 / 6626 (243+15) | 41 / 9700 (1+40) | 54 / 5462 (0+54) | 0 / 10563 (0+0) |
| 100 | mlp | 133 / 1308 (79+54) | 76 / 2136 (76+0) | 363 / 6626 (361+2) | 159 / 9700 (153+6) | 119 / 5462 (0+119) | 8 / 10563 (0+8) |
| 100 | svm_rbf | 332 / 1308 (162+170) | 364 / 2136 (109+255) | 1137 / 6626 (728+409) | 165 / 9700 (72+93) | 755 / 5462 (0+755) | 0 / 10563 (0+0) |
| 300 | P1 | 11 / 1298 (8+3) | 16 / 2126 (14+2) | 9 / 6608 (7+2) | 1 / 9683 (0+1) | 0 / 5446 (0+0) | 0 / 10434 (0+0) |
| 300 | best baseline (ls_poly6|logm_iso) | 119 / 1298 (117+2) | 77 / 2126 (72+5) | 236 / 6608 (224+12) | 34 / 9683 (5+29) | 55 / 5446 (0+55) | 0 / 10434 (0+0) |
| 300 | mlp | 191 / 1298 (51+140) | 181 / 2126 (46+135) | 270 / 6608 (244+26) | 50 / 9683 (8+42) | 65 / 5446 (0+65) | 0 / 10434 (0+0) |
| 300 | svm_rbf | 184 / 1298 (9+175) | 306 / 2126 (108+198) | 281 / 6608 (147+134) | 94 / 9683 (0+94) | 750 / 5446 (0+750) | 0 / 10434 (0+0) |
| 1000 | P1 | 1 / 1259 (0+1) | 0 / 2087 (0+0) | 0 / 6539 (0+0) | 0 / 9606 (0+0) | 0 / 5381 (0+0) | 0 / 10023 (0+0) |
| 1000 | best baseline (mlp|m_iso) | 142 / 1259 (114+28) | 87 / 2087 (76+11) | 28 / 6539 (0+28) | 78 / 9606 (0+78) | 69 / 5381 (0+69) | 0 / 10023 (0+0) |
| 1000 | mlp | 156 / 1259 (120+36) | 107 / 2087 (96+11) | 31 / 6539 (4+27) | 83 / 9606 (0+83) | 96 / 5381 (0+96) | 0 / 10023 (0+0) |
| 1000 | svm_rbf | 143 / 1259 (103+40) | 70 / 2087 (59+11) | 43 / 6539 (14+29) | 91 / 9606 (0+91) | 221 / 5381 (0+221) | 0 / 10023 (0+0) |

Balanced accuracy inside each stratum that holds both classes.

| n | model | 0-0.001 | 0.001-0.003 | 0.003-0.01 | 0.01-0.032 | 0.032-1 | 1-inf |
|---|---|---|---|---|---|---|---|
| 100 | P1 | 0.8689 | 0.9852 | 0.9869 | 0.9772 |  |  |
| 100 | best baseline (logit_poly4|logm_iso) | 0.8382 | 0.9624 | 0.9712 | 0.9805 |  |  |
| 300 | P1 | 0.9917 | 0.9937 | 0.9985 | 0.9995 |  |  |
| 300 | best baseline (ls_poly6|logm_iso) | 0.9335 | 0.9728 | 0.9742 | 0.9855 |  |  |
| 1000 | P1 | 0.9987 | 1.0000 | 1.0000 | 1.0000 |  |  |
| 1000 | best baseline (mlp|m_iso) | 0.8981 | 0.9650 | 0.9870 | 0.9607 |  |  |

Boundary location error (mass units; grid step 0.1) of P1 and of the baselines at the same anchors.

| n | model | true edges | predicted edges | t2p mean | t2p 95% | t2p max | p2t mean | p2t max | symmetric mean |
|---|---|---|---|---|---|---|---|---|---|
| 30 | P1 | 466 | 739 | 0.270 | 1.245 | 1.552 | 2.318 | 16.556 | 1.294 |
| 30 | best baseline (ls_poly3|m_iso) | 466 | 438 | 0.410 | 1.860 | 4.020 | 1.177 | 16.736 | 0.793 |
| 30 | mlp | 466 | 484 | 1.767 | 3.598 | 3.669 | 1.862 | 3.669 | 1.815 |
| 30 | svm_rbf | 466 | 394 | 1.940 | 4.915 | 7.071 | 1.556 | 1.965 | 1.748 |
| 30 | knn_cv | 466 | 567 | 1.414 | 3.896 | 6.053 | 1.375 | 3.736 | 1.395 |
| 30 | gbt | 466 | 304 | 2.237 | 7.838 | 10.050 | 1.256 | 3.253 | 1.747 |
| 100 | P1 | 466 | 585 | 0.094 | 0.255 | 0.316 | 1.400 | 17.040 | 0.747 |
| 100 | best baseline (logit_poly4|logm_iso) | 466 | 461 | 0.177 | 0.316 | 0.962 | 0.169 | 0.400 | 0.173 |
| 100 | mlp | 466 | 451 | 0.259 | 0.500 | 2.277 | 0.207 | 0.707 | 0.233 |
| 100 | svm_rbf | 466 | 395 | 1.024 | 3.531 | 5.675 | 0.705 | 1.700 | 0.865 |
| 100 | knn_cv | 466 | 656 | 0.736 | 2.018 | 4.174 | 0.773 | 2.214 | 0.754 |
| 100 | gbt | 466 | 258 | 1.634 | 5.341 | 6.329 | 0.677 | 1.868 | 1.156 |
| 300 | P1 | 466 | 474 | 0.009 | 0.071 | 0.100 | 0.088 | 6.075 | 0.049 |
| 300 | best baseline (ls_poly6|logm_iso) | 466 | 455 | 0.140 | 0.316 | 1.118 | 0.126 | 0.400 | 0.133 |
| 300 | mlp | 466 | 466 | 0.194 | 0.500 | 1.061 | 0.186 | 0.539 | 0.190 |
| 300 | svm_rbf | 466 | 455 | 0.404 | 0.800 | 0.854 | 0.407 | 0.854 | 0.406 |
| 300 | knn_cv | 466 | 492 | 1.420 | 7.638 | 9.798 | 0.324 | 1.300 | 0.872 |
| 300 | gbt | 466 | 672 | 0.501 | 1.600 | 1.924 | 0.531 | 2.154 | 0.516 |
| 1000 | P1 | 466 | 466 | 0.000 | 0.000 | 0.071 | 0.000 | 0.071 | 0.000 |
| 1000 | best baseline (mlp|m_iso) | 466 | 465 | 0.100 | 0.200 | 0.283 | 0.100 | 0.283 | 0.100 |
| 1000 | mlp | 466 | 470 | 0.116 | 0.224 | 0.300 | 0.116 | 0.300 | 0.116 |
| 1000 | svm_rbf | 466 | 465 | 0.142 | 0.300 | 0.510 | 0.143 | 0.707 | 0.143 |
| 1000 | knn_cv | 466 | 632 | 0.147 | 0.361 | 0.583 | 0.206 | 1.005 | 0.177 |
| 1000 | gbt | 466 | 563 | 0.253 | 0.570 | 0.700 | 0.317 | 1.393 | 0.285 |

## T6. Dependence of P1 on the anchor set, and on noise in the anchors' (a, b)

Wrong verdicts on non-anchor orbits. `fps, other start`: the ordering started from 5 random starting anchors. `random`: 5 uniformly random anchor sets (not P1's rule). Cells: minimum / median / maximum over the 5.

| anchor sets | n=30 | n=100 | n=300 | n=1000 |
|---|---|---|---|---|
| P1 (as defined) | 2357 | 514 | 37 | 1 |
| fps, other start | 1891 / 3871 / 6704 | 353 / 479 / 552 | 20 / 43 / 55 | 0 / 2 / 5 |
| random | 779 / 1432 / 1974 | 166 / 757 / 1145 | 138 / 234 / 321 | 32 / 79 / 137 |

Noise: each anchor value replaced by value + sigma (1 + |value|) xi, xi standard normal; mean wrong verdicts over 3 seeds.

| n | sigma=0 | sigma=1e-08 | sigma=1e-06 | sigma=0.0001 | sigma=0.001 | sigma=0.01 |
|---|---|---|---|---|---|---|
| 100 | 514.0 | 514.0 | 512.7 | 951.7 | 2875.3 | 7530.7 |
| 300 | 37.0 | 37.0 | 37.3 | 433.0 | 1681.0 | 5329.7 |
| 1000 | 1.0 | 1.0 | 6.0 | 417.3 | 2022.7 | 5486.3 |


![learning curves](fig_learning_curves.png)

![P1 map](fig_p1_map.png)

Reading of T3 to T6:

- **Learning curve.** Between n = 50 and 500 P1's wrong verdicts fall from 1,131 to 14 (roughly
  like n^-2); the best baseline's fall from 1,335 to 473 (roughly like n^-0.5). The curves cross
  near n = 50.
- **Where P1 errs.** At n = 100 and 300 its errors sit in three places (`fig_p1_map.png`): along
  the left edge of the region where the margin of linearly stable orbits tends to zero (m2 below
  1, a marginal strip), at the far right tip, and along the rho = -2 piece. At n = 1,000 the one
  error has |margin| below 0.001.
- **Strata.** At n = 300 and 1,000 P1 is better than the best baseline in every stratum. At
  n = 100 it is better in the three strata below 0.01 and slightly worse in the stratum
  0.01-0.032 (balanced accuracy 0.977 against 0.980).
- **Spurious boundaries.** For n up to 100 P1 draws false boundaries far from the true one
  (largest distance 17 mass units, in the marginal strip); at n = 150 to 300 one small island
  remains (4 to 6 units away); from n = 500 there is none. The label-only models do not show
  this failure.
- **Anchor set.** Other starting points of the ordering give 20 to 55 wrong at n = 300 and 0 to 5
  at n = 1,000, so the single figure "1 wrong" is typical and not exact. Intervals by resampling
  whole families cannot be given: this is one family.
- **Noise.** See "Two weaknesses" above; the usable-anchor rule of P1 (two labeller runs agreeing
  to 1e-7 relative) is set from this table. In this family the two runs agree to 2e-11 in a and
  1e-10 in b for every orbit.
- **P1C** (degree-12 polynomial, 91 terms per coefficient, same anchors): about 500 wrong at
  every n from 200 up. On the whole development family it is not competitive.

## Extrapolation

Layouts (fixed before any extrapolation score; sizes in `extrap_layouts.json`): for a coordinate
c in {m1, m2, m1/m2, m1 + m2}, `c_up` trains on the 40% of orbits with the smallest c and tests
on the 50% with the largest (the 10% between is the gap); `c_down` is the mirror image;
`centre_out` trains on a central block in log masses that contains no linearly stable orbit at
all (2,610 orbits) and tests on the outer 30,792. Anchors: P1's ordering inside the training block.

## T7. Extrapolation: anchors only inside a training block, test block beyond a gap

Balanced accuracy on the test block. P1 is applied unchanged to the training block (its anchors are the farthest-point ordering of the block). Baselines see the same anchors. `best baseline` is chosen per cell with the test labels. `stable anchors` = number of linearly stable anchors.

| layout | n | stable anchors | P1 | P1 boundary sym. mean | mlp | svm_rbf | logit_cv | knn_cv | gbt | best baseline | which |
|---|---|---|---|---|---|---|---|---|---|---|---|
| centre_out | 30 | 0 | 0.499 | 11.70 | 0.500 | 0.500 | 0.500 | 0.500 | 0.500 | 0.500 | svm_rbf |
| m1_down | 30 | 23 | 0.743 | 1.45 | 0.500 | 0.768 | 0.500 | 0.604 | 0.757 | 0.768 | svm_rbf |
| m1_up | 30 | 1 | 0.756 | 1.03 | 0.600 | 0.679 | 0.500 |  | 0.500 | 0.877 | ls_poly3 |
| m2_down | 30 | 8 | 0.622 | 4.37 | 0.718 | 0.861 | 0.754 | 0.858 | 0.802 | 0.976 | spline_quintic |
| m2_up | 30 | 5 | 0.544 | 8.32 | 0.826 | 0.707 | 0.818 | 0.792 | 0.676 | 0.828 | logit_poly1 |
| ratio_down | 30 | 9 | 0.611 | 4.03 | 0.522 | 0.760 | 0.815 | 0.743 | 0.503 | 0.845 | logit_poly4 |
| ratio_up | 30 | 3 | 0.573 | 1.53 | 0.816 | 0.755 | 0.756 | 0.734 | 0.634 | 0.957 | spline_tps |
| sum_down | 30 | 19 | 0.872 | 1.23 | 0.917 | 0.946 | 0.845 | 0.729 | 0.849 | 0.946 | svm_rbf |
| sum_up | 30 | 4 | 0.922 | 1.57 | 0.889 | 0.905 | 0.897 | 0.774 | 0.849 | 0.914 | ls_poly3 |
| centre_out | 100 | 0 | 0.641 | 2.46 | 0.500 | 0.500 | 0.500 | 0.500 | 0.500 | 0.500 | svm_rbf |
| m1_down | 100 | 75 | 0.752 | 0.98 | 0.514 | 0.743 | 0.522 | 0.700 | 0.700 | 0.872 | spline_tps |
| m1_up | 100 | 2 | 0.536 | 2.31 | 0.540 | 0.500 | 0.500 | 0.500 | 0.500 | 0.667 | ls_poly4 |
| m2_down | 100 | 18 | 0.688 | 4.62 | 0.780 | 0.560 | 0.602 | 0.889 | 0.887 | 0.894 | spline_tps |
| m2_up | 100 | 15 | 0.593 | 7.00 | 0.625 | 0.677 | 0.600 | 0.754 | 0.600 | 0.875 | spline_tps |
| ratio_down | 100 | 25 | 0.682 | 2.88 | 0.523 | 0.741 | 0.553 | 0.656 | 0.500 | 0.882 | knn1 |
| ratio_up | 100 | 5 | 0.551 | 1.71 | 0.596 | 0.526 | 0.602 | 0.542 | 0.500 | 0.857 | logit_poly6 |
| sum_down | 100 | 58 | 0.912 | 0.76 | 0.950 | 0.716 | 0.831 | 0.763 | 0.859 | 0.950 | mlp |
| sum_up | 100 | 10 | 0.834 | 4.35 | 0.841 | 0.745 | 0.897 | 0.815 | 0.824 | 0.955 | ls_poly4 |
| centre_out | 300 | 0 | 0.658 | 2.38 | 0.500 | 0.500 | 0.500 | 0.500 | 0.500 | 0.500 | svm_rbf |
| m1_down | 300 | 233 | 0.767 | 0.88 | 0.500 | 0.509 | 0.510 | 0.683 | 0.681 | 0.802 | spline_tps |
| m1_up | 300 | 4 | 0.722 | 1.13 | 0.508 | 0.502 | 0.504 | 0.500 | 0.500 | 0.836 | ls_poly8 |
| m2_down | 300 | 57 | 0.714 | 4.24 | 0.786 | 0.692 | 0.677 | 0.882 | 0.866 | 0.909 | spline_tps |
| m2_up | 300 | 47 | 0.667 | 5.14 | 0.811 | 0.782 | 0.851 | 0.642 | 0.585 | 0.853 | logit_poly6 |
| ratio_down | 300 | 91 | 0.727 | 2.18 | 0.579 | 0.723 | 0.652 | 0.912 | 0.529 | 0.912 | knn_cv |
| ratio_up | 300 | 18 | 0.509 | 1.92 | 0.537 | 0.690 | 0.537 | 0.605 | 0.750 | 0.873 | spline_tps |
| sum_down | 300 | 165 | 0.918 | 0.76 | 0.853 | 0.595 | 0.774 | 0.766 | 0.875 | 0.875 | gbt |
| sum_up | 300 | 28 | 0.872 | 4.15 | 0.877 | 0.866 | 0.899 | 0.772 | 0.824 | 0.906 | logit_poly4 |

Mean over the nine layouts:

| n | P1 | mlp | svm_rbf | logit_cv | knn_cv | gbt | best baseline |
|---|---|---|---|---|---|---|---|
| 30 | 0.683 | 0.699 | 0.764 | 0.710 | 0.717 | 0.675 | 0.846 |
| 100 | 0.688 | 0.652 | 0.634 | 0.623 | 0.680 | 0.652 | 0.828 |
| 300 | 0.728 | 0.661 | 0.651 | 0.656 | 0.696 | 0.679 | 0.830 |

Layouts (of 9) where P1 beats the hindsight-best baseline: n=30: 1, n=100: 1, n=300: 2. Where it beats all five cross-validated baselines: n=30: 2, n=100: 2, n=300: 4.

## T8. Extrapolation by distance from the training block

All orbits outside the training block (gap included), binned by distance to the nearest training-block orbit in (ln m1, ln m2); a distance of 0.1 is about a 10% change of one mass. Confusion tables pooled over the nine layouts. Cells: balanced accuracy (pooled), then share of wrong verdicts.

| n | model | 0-0.1 | 0.1-0.2 | 0.2-0.4 | 0.4-0.8 | 0.8-1.6 | >1.6 |
|---|---|---|---|---|---|---|---|
| 30 | P1 | 0.982, 0.018 | 0.980, 0.021 | 0.954, 0.045 | 0.784, 0.192 | 0.627, 0.391 | 0.542, 0.399 |
| 30 | mlp | 0.908, 0.091 | 0.916, 0.082 | 0.913, 0.082 | 0.746, 0.223 | 0.609, 0.408 | 0.617, 0.333 |
| 30 | svm_rbf | 0.915, 0.087 | 0.932, 0.071 | 0.953, 0.049 | 0.857, 0.127 | 0.637, 0.380 | 0.575, 0.373 |
| 30 | logit_cv | 0.929, 0.071 | 0.917, 0.082 | 0.895, 0.100 | 0.730, 0.245 | 0.585, 0.431 | 0.562, 0.387 |
| 30 | knn_cv | 0.833, 0.165 | 0.815, 0.190 | 0.779, 0.229 | 0.672, 0.331 | 0.538, 0.454 | 0.512, 0.475 |
| 30 | gbt | 0.898, 0.102 | 0.892, 0.108 | 0.841, 0.157 | 0.653, 0.326 | 0.530, 0.482 | 0.739, 0.259 |
| 30 | label spline quintic | 0.891, 0.109 | 0.895, 0.106 | 0.897, 0.105 | 0.775, 0.219 | 0.566, 0.437 | 0.714, 0.310 |
| 100 | P1 | 0.994, 0.006 | 0.979, 0.020 | 0.936, 0.058 | 0.761, 0.206 | 0.593, 0.425 | 0.489, 0.448 |
| 100 | mlp | 0.963, 0.035 | 0.947, 0.048 | 0.894, 0.096 | 0.692, 0.267 | 0.557, 0.464 | 0.531, 0.408 |
| 100 | svm_rbf | 0.935, 0.065 | 0.916, 0.085 | 0.865, 0.136 | 0.695, 0.286 | 0.433, 0.585 | 0.352, 0.602 |
| 100 | logit_cv | 0.934, 0.064 | 0.920, 0.075 | 0.888, 0.103 | 0.701, 0.266 | 0.505, 0.515 | 0.496, 0.464 |
| 100 | knn_cv | 0.947, 0.053 | 0.913, 0.087 | 0.854, 0.144 | 0.673, 0.305 | 0.485, 0.529 | 0.493, 0.471 |
| 100 | gbt | 0.923, 0.074 | 0.875, 0.119 | 0.802, 0.187 | 0.614, 0.353 | 0.490, 0.526 | 0.516, 0.445 |
| 100 | label spline quintic | 0.911, 0.089 | 0.827, 0.171 | 0.725, 0.266 | 0.604, 0.367 | 0.415, 0.601 | 0.347, 0.627 |
| 300 | P1 | 0.999, 0.001 | 0.995, 0.005 | 0.968, 0.029 | 0.871, 0.112 | 0.630, 0.386 | 0.487, 0.449 |
| 300 | mlp | 0.954, 0.044 | 0.927, 0.068 | 0.884, 0.103 | 0.706, 0.251 | 0.567, 0.454 | 0.513, 0.424 |
| 300 | svm_rbf | 0.950, 0.049 | 0.897, 0.096 | 0.812, 0.170 | 0.719, 0.244 | 0.588, 0.429 | 0.605, 0.363 |
| 300 | logit_cv | 0.953, 0.045 | 0.930, 0.066 | 0.882, 0.111 | 0.704, 0.269 | 0.532, 0.486 | 0.503, 0.436 |
| 300 | knn_cv | 0.941, 0.058 | 0.895, 0.104 | 0.824, 0.170 | 0.659, 0.318 | 0.491, 0.521 | 0.512, 0.461 |
| 300 | gbt | 0.935, 0.064 | 0.901, 0.098 | 0.839, 0.158 | 0.640, 0.335 | 0.529, 0.483 | 0.737, 0.260 |
| 300 | label spline quintic | 0.942, 0.057 | 0.840, 0.153 | 0.698, 0.282 | 0.563, 0.399 | 0.513, 0.497 | 0.744, 0.240 |

Orbits per bin (pooled over layouts): 0-0.1: 12955, 0.1-0.2: 13657, 0.2-0.4: 27887, 0.4-0.8: 50213, 0.8-1.6: 75764, >1.6: 24668.


![extrapolation by distance](fig_extrap_distance.png)

Reading of T7 and T8:

- No model extrapolates across these gaps. The test block lies up to a factor of ten in mass
  away from the anchors; the spline grows like the fifth power of distance outside its data.
- `centre_out` is the one layout where labels carry no information (every anchor is linearly
  unstable, so every label-only model predicts one class: 0.500). P1 reaches 0.50, 0.64 and 0.66
  there: it does sense a boundary it has never seen, but locates it badly (boundary error 2.4
  mass units at n = 100 and 300).
- In s03 (all candidate classes; `extrap.jsonl`) the best single surrogate configuration over
  the nine layouts, picked with the test labels and so optimistic, had mean balanced accuracy
  0.83 at n = 30 (rational P_3 / Q_2 of the indices, mass ratios; worst layout 0.53), 0.84 at
  n = 100 (quintic spline of the indices, log masses; worst 0.69) and 0.86 at n = 300 (rational
  P_4 / Q_4 of the indices, mass ratios; worst 0.68). The best single label-only configuration
  had 0.80, 0.80 and 0.79 (worst layout 0.50 each time). So a small edge for coefficient
  surrogates exists on average, but no configuration is reliable layout by layout.
- By distance (T8) the advantage of P1 is clear up to 0.4 in log mass and gone by 0.8.

So for H-boundary on this family: "held-out part of the mass plane" is supported when the
held-out orbits are interleaved with the anchors or lie within about 20% in mass of them, and
not supported for a held-out block across a gap.

## Transfer checks

### T9. Sub-windows with the sealed family's shape (s04, s05 part `windows`; `fig_windows.png`)


Windows have the shape of the sealed family's mass box in log masses (0.318 x 0.539) times the scale, centred on five points near the boundary (15 windows, 248 to 14,130 orbits). Cells: mean share of wrong verdicts over the windows of that scale, in percent (worst window in brackets). Baselines: best of all label-only models per window, chosen with the test labels.

| scale | model | n=10 | n=20 | n=30 | n=50 | n=100 | n=200 |
|---|---|---|---|---|---|---|---|
| 1 | P1 | 0.627 (2.52) | 0.000 (0.00) | 0.000 (0.00) | 0.000 (0.00) | 0.000 (0.00) | 0.000 (0.00) |
| 1 | P1C_12 | - | - | - | - | - | 0.000 (0.00) |
| 1 | polyfit_8 | - | - | - | - | 0.000 (0.00) | 0.000 (0.00) |
| 1 | polyfit_4 | - | - | 0.000 (0.00) | 0.000 (0.00) | 0.000 (0.00) | 0.000 (0.00) |
| 1 | best baseline | 4.780 (6.08) | 3.604 (5.42) | 2.173 (3.28) | 1.513 (3.55) | 1.201 (2.00) | 0.686 (1.16) |
| 1 | mlp | 7.661 (11.16) | 6.025 (8.33) | 3.216 (6.52) | 2.175 (3.92) | 1.565 (2.53) | 0.771 (1.16) |
| 1 | svm_rbf | 11.079 (18.11) | 6.591 (9.21) | 5.394 (8.19) | 3.580 (5.05) | 1.403 (2.00) | 1.958 (2.74) |
| 2 | P1 | 1.110 (3.68) | 0.177 (0.40) | 0.032 (0.10) | 0.004 (0.02) | 0.000 (0.00) | 0.000 (0.00) |
| 2 | P1C_12 | - | - | - | - | - | 0.000 (0.00) |
| 2 | polyfit_8 | - | - | - | - | 0.000 (0.00) | 0.000 (0.00) |
| 2 | polyfit_4 | - | - | 0.093 (0.29) | 0.081 (0.20) | 0.073 (0.21) | 0.083 (0.23) |
| 2 | best baseline | 7.799 (15.51) | 3.641 (7.07) | 2.895 (7.51) | 1.869 (2.69) | 1.139 (1.74) | 0.899 (1.35) |
| 2 | mlp | 13.058 (22.24) | 4.466 (7.07) | 4.357 (7.75) | 2.582 (5.12) | 1.846 (2.77) | 1.011 (1.38) |
| 2 | svm_rbf | 11.584 (18.85) | 5.152 (7.66) | 4.296 (7.68) | 3.743 (5.18) | 2.519 (6.13) | 1.414 (2.30) |
| 4 | P1 | 2.443 (5.21) | 0.446 (1.35) | 0.213 (0.44) | 0.079 (0.18) | 0.009 (0.02) | 0.000 (0.00) |
| 4 | P1C_12 | - | - | - | - | - | 0.000 (0.00) |
| 4 | polyfit_8 | - | - | - | - | 0.021 (0.05) | 0.025 (0.06) |
| 4 | polyfit_4 | - | - | 2.682 (10.35) | 2.450 (9.35) | 2.206 (8.11) | 1.854 (6.98) |
| 4 | best baseline | 8.359 (15.79) | 4.030 (5.76) | 2.817 (5.06) | 3.059 (5.23) | 1.687 (2.54) | 1.059 (1.82) |
| 4 | mlp | 14.344 (20.12) | 7.003 (11.10) | 5.196 (9.04) | 4.560 (6.30) | 2.469 (3.15) | 1.505 (1.90) |
| 4 | svm_rbf | 14.584 (22.95) | 7.860 (11.07) | 4.396 (7.60) | 4.973 (7.03) | 3.030 (4.31) | 1.751 (2.88) |

Windows per cell: scale 1: n=10: 5, n=20: 5, n=30: 5, n=50: 5, n=100: 4, n=200: 3; scale 2: n=10: 5, n=20: 5, n=30: 5, n=50: 5, n=100: 5, n=200: 5; scale 4: n=10: 5, n=20: 5, n=30: 5, n=50: 5, n=100: 5, n=200: 5.


![windows](fig_windows.png)

Inside a window the size of the sealed family's mass box, 20 anchors are enough for zero wrong
verdicts in all five windows, and the best label-only model with the same 20 anchors is wrong on
3.6% of the window. A degree-4 polynomial (15 terms per coefficient) does the same from 30
anchors. This supports a compact formula on a narrow mass box **if** (a, b) of the sealed family
vary as gently with log mass as they do here, which is not known.

### A second family with a closed form: the circular Lagrange triangle (s07; `fig_lagrange.png`)

From this campaign's experiment 002 the non-trivial exponents s of the circular Lagrange orbit
satisfy s^4 + w^2 s^2 + (beta/4) w^4 = 0, beta = 27 (m1 m2 + m2 m3 + m3 m1) / M^2. Hence, over
one period, rho = 2 cosh(2 pi sqrt(z)), z = (-1 +- sqrt(1 - beta)) / 2, and a = rho_1 + rho_2,
b = rho_1 rho_2 + 2 are analytic in beta through Routh's boundary beta = 1, where the two
indices **collide** (a kind of boundary the development family does not have). Check of this
closed form against Labeller A on the five circular Lagrange benchmarks: a and b agree to a
relative 1e-12 or better (largest absolute difference 7.5e-11, where b is about 7,232;
`lagrange.json`), and the verdicts agree.

Family: m3 = 1, m1 and m2 on a 60 x 60 grid of step 0.001 (3,600 orbits, 743 linearly stable,
78 boundary edges). Wrong verdicts on the non-anchor orbits:

| n | P1 | same spline in the mass ratios (not P1) | best scikit-learn baseline | spline fitted to the label | P1 largest t2p (grid step 0.001) |
|---|---|---|---|---|---|
| 10 | 634 | 116 | 417 (svm_rbf) | 367 | 0.0072 |
| 20 | 294 | 99 | 135 (logit_cv) | 261 | 0.0061 |
| 30 | 103 | 27 | 87 (logit_cv) | 153 | 0.0060 |
| 50 | 102 | 20 | 155 (gbt) | 189 | 0.0010 |
| 100 | 46 | 5 | 30 (logit_poly2) | 126 | 0.0010 |
| 300 | 2 | 0 | 8 (logit_poly3) | 59 | 0 |

![Lagrange](fig_lagrange.png)

Reading:

- P1 finds Routh's boundary to within one grid step from n = 50, so a collision boundary is
  handled by fitting (a, b). Fitting the sorted indices instead gives more than 2,200 wrong at
  every n; that is by construction (a complex pair has no two real indices), not a subtle result.
- P1's errors here are **inside** the linearly stable region: a strip along beta = 3/4, where
  one index touches -2 without crossing (the margin goes to zero and comes back), and the
  small-mass corner. Any surrogate with a finite error turns such a tangency into a thin strip
  of "linearly unstable" verdicts; label-only models do not.
- The variables matter when the family spans a wide range of mass ratios (here a factor 60):
  logarithms spend most anchors at small masses, away from the boundary, and the mass ratios
  themselves are the better variables. On the development family it is the other way round
  (T2). Neither choice is right for every family.
- With the boundary nearly a straight line in the masses, logistic regression with a quadratic
  basis is a strong label-only baseline: P1 does not beat it until n = 300.

## How each choice of P1 transfers to the sealed family (m1 in [0.8, 1.1], m2 in [0.7, 1.2], 0.001 grid)

| Choice | Depends on the development mass range? | Remark |
|---|---|---|
| Variables ln(m1/m3), ln(m2/m3) | No (scale-free ratios; the frame is taken from the family it is applied to) | Over a box where the masses change by a factor 1.4 and 1.7, logarithms and mass ratios are nearly affine images of each other; on development windows of that size both give zero errors from n = 100 (logarithms from n = 20). The Lagrange check shows the choice matters only for wide ranges |
| Anchor rule | No | Uses the family's own mass points; needs distinct mass points (true of the sealed family according to its PROVENANCE: one orbit per mass pair; read in a source, not checked here) |
| n = 1,000 | Count fixed; fraction differs | 2.8% of the development family, 0.74% of the sealed one. If the sealed coefficients vary with log mass no faster than here, far fewer would do; if they vary much faster (the orbit is longer and more strongly unstable), 1,000 may not be enough. The leave-one-out diagnostic will show which, before any test label is read |
| Target (a, b) | No | Needs a family with two non-trivial multiplier pairs (planar). Handles +2, -2 and collision boundaries; the last kind was tested only on the closed-form family |
| Quintic spline, no smoothing | No (invariant under shift, rotation and uniform scaling of the variables) | Exact interpolation amplifies noise: the anchors' (a, b) must be good to about 1e-7 relative. The sealed catalogue is reported to close less well than the development one in double precision for some orbits (PROVENANCE: worst closure 5.6e-6; read in a source). Such orbits are skipped as anchors by the usable-anchor rule, but an anchor that passes the rule with a wrong (a, b) would damage the fit locally |
| Decision rule | No | The exact formula; no threshold |
| Expected weak spots | - | (i) orbits with tiny \|margin\|; (ii) lines where an index touches +-2 or the indices touch each other without crossing: P1 will draw a thin false strip; (iii) the edge of the region where orbits exist, if (a, b) vary fast there |

Matched baselines recommended for the same opening (all in `bs_run.baseline_rows`, variables of
P1, labels of P1's anchors only): `logit_cv`, `knn_cv`, `gbt`, `mlp`, `svm_rbf`, the quintic
spline fitted to the label, and least-squares polynomials of degree 2 to 12 fitted to the label;
report each, and the best of them chosen with the test labels as an upper bound.

A bar that P1 would have met on the development family at n = 1,000, for the coordinator to
consider: balanced accuracy on non-anchor orbits above the best baseline's by at least 0.005
(development: 0.99997 against 0.9884), and mean boundary error (t2p) below half that of the best
baseline (development: 0.000 against 0.100). On the development family the same bar is also met
at n = 75 and at every n from 150 to 750; it is not met at n = 100 (boundary part: 0.094
against 0.177) nor at n = 50 or below.

## Limits, and what was not verified

- **One development family, tuned on it.** Variables, kernel and anchor rule were chosen by
  looking at this family's test scores, so the development scores of P1 are optimistic. The
  window and Lagrange checks were run after the choice and are the only untuned evidence; in the
  Lagrange check P1 was not the best variant.
- **Labels.** Labeller A at rung 0 only, not yet audited by the second labeller. 1,315 orbits
  have |margin| below 0.001; their verdicts were decided in double precision.
- **No interval.** With one family, an interval by resampling families does not exist. The
  spread over five other anchor orderings is given in T6.
- **Interpolation is not prediction of an unseen region.** P1 computes the stability
  coefficients at 1,000 orbits of the family it is applied to. What it predicts is the rest of
  the same family. That is how the campaign's protocol words H-boundary ("fitted ... on part of
  the family"), but it is a weaker statement than Routh's criterion, which needs no anchors.
- **Size.** "n + 6 terms per coefficient" is an interpolation table with a closed-form kernel.
  Whether that counts as "a formula of stated size" is for the protocol to decide. The compact
  alternatives measured here: degree-20 polynomial (231 terms), 108 wrong on the development
  family; degree-4 to degree-8 polynomials (15 to 45 terms), zero wrong on windows of the
  sealed family's size.
- **Extrapolation layouts** are nine cuts of one family; "best baseline" in T7 is the maximum of
  about 20 models per cell and so is biased upward.
- **Baselines** were given modest tuning (cross-validation on the anchors over small grids). A
  Gaussian-process classifier and larger networks were not tried.
- **Not done:** multiprecision labels; any use of orbit data other than the masses (starting
  state, period) as surrogate inputs; smoothing splines or Gaussian-process regression, which
  might remove the noise sensitivity; adaptive anchor placement near the predicted boundary
  (left out because the task asked for a placement rule that uses no label information; its
  effect was not measured).
- s02 to s04 used `bs_lib.fps_order` (box-normalised variables, no rounding of coordinates);
  P1 uses its own ordering (one scale, rounded). The two differ slightly in the anchors chosen,
  which is why T2 shows 524 / 32 / 1 and T3 shows 514 / 37 / 1 for the same model.

## Sources of the numbers

- Computed here: every number in the tables and in "Short answer" (scripts s00 to s07; outputs
  under `results/030_boundary_surrogate/`).
- Read in a source: the sealed family's mass box, grid and size (task statement and
  `data/liliao_large/PROVENANCE.md`); its closure figures and "one orbit per mass pair" (same
  PROVENANCE file); the Lagrange quartic (LOGBOOK entry 1, experiment 002).
- Recalled, then checked here: that leave-one-out residuals of a spline interpolant with a
  polynomial tail follow from the inverse of the augmented matrix (Rippa's formula). s07
  compares it with brute-force refits at 12 anchors (`selftest.json`, key
  `loo_formula_vs_brute_force`).
