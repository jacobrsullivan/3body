# Experiment 020: the Hill-matrix candidate and the information-truncation study

24 December 2026. Development tier only (benchmarks; `liliao_large` roadmap_case1 and
roadmap_case2; `hristov` fig8sat821 and chor462; `liliao_planar` equal695). No validation or
lock-box subset was loaded, and no stability quantity was computed for any orbit outside the
development tier.

Every number below is **computed here** unless tagged otherwise; the script and the output file are
named with each table. Full tables: `results/020_hill_dev/tables.md` and
`results/020_hill_dev/summary.json`.

Wording used in this file. "Label-stable" / "label-unstable": linearly stable / unstable according
to the reference label (monodromy route, double precision, `rfi.labels.label_record` at rung 0:
runs at two integrator tolerances that must agree). "Predicted stable": the K-truncated field is linearly stable
by the rule of section 2. Nothing here measures regularity of neighbouring motion.

## 1. Purpose

1. Generalise `src/rfi/hill.py` (candidate C1): separate the information truncation K from the
   numerical truncation N, take the verdict from power sums, treat orbits periodic up to a
   rotation, three dimensions, the regularised clock, and diagnostics that do not use the answer.
2. Measure, on development orbits, how many tidal harmonics the linear-stability verdict needs
   (hypothesis H-compress of PROTOCOL.md).
3. Recommend a frozen definition for the H-compress test on validation data.

**Result in one paragraph.** The generalised code reproduces the monodromy route on all 21
benchmarks and on the development samples when K is large (a software check, not a prediction).
With few harmonics the candidate is a constant classifier: the K-truncated field of a
label-stable orbit stays linearly unstable until K reaches roughly 1 to 3 times the number of
harmonics that hold 90 % of the tidal table's oscillating power (median 1.5 to 2 in the three
subsets where this can be measured). In the mass family roadmap_case2 no label-stable orbit
is predicted stable at K <= 8 and 2 % at K = 12, in any clock. For the long equal-mass orbits only
the figure-eight itself is predicted stable at any K <= 64, and 19 of 29 label-stable records are
still predicted unstable at K = 256. The clock with p = 1.5 halves the K needed in roadmap_case2 and
does not change it in the other subsets. On this evidence there is no compact table: the number
of harmonics needed grows with the orbit's own content, and H-compress with a small fixed K is
expected to fail.

## 2. Definitions

- **Field.** Mass-weighted displacement `xi_i = sqrt(m_i) dq_i`; neighbours obey `xi'' = G(t) xi`.
  A positive eigenvalue of G is a repelling direction. The centre of mass is removed with a constant
  basis (4 coordinates in the plane, 6 in space).
- **Rotating frame.** For an orbit that closes after a rotation by theta the frame turns at
  `w = theta / T`; the generator is `[[-w J, I], [Gt, -w J]]` (Coriolis and centrifugal terms in the
  `-w J` blocks). Its multipliers are those of the twisted monodromy matrix used by the labeller.
- **Clock.** `dt = g dtau`, `g = (sum over pairs of 1 / r_ij)^(-p)`; the table is then the pair
  `(g_k, (g Gt)_k)` in tau. p = 0 is plain time. The K = 0 entry gives the same multipliers in every
  clock (`g_0 (gG)_0 Ttau^2 = G_0 T^2`; checked in `tests/test_hill.py`).
- **K (information).** Harmonics `|k| <= K` of the table are read, the rest set to zero.
- **N (numerics).** Size of Hill's matrix (Bloch harmonics `|k| <= N`). For fixed K the limit
  N -> infinity is the exact Floquet problem of the K-truncated field. `hill.floquet_ode` computes
  that limit directly (heyoka integration of the truncated linear field over one period, 64
  segments with running normalisation); `hill.floquet_hill` is the matrix route.
- **Verdict rule.** Power sums `p_k = sum of lambda^k over all multipliers - (symmetry-forced sum)`,
  the second term from `stability.trivial_power_sum` minus the removed centre-of-mass part (planar:
  4). Indices and margin as in `rfi.labels`. Predicted stable exactly when the margin is > 0. A
  multiplier beyond e^600 is reported as an overflow and counted unstable. The largest real part
  of an exponent is recorded and never thresholded. The symmetry-forced multipliers are not
  identified; their known sum is subtracted.
- **Matched-information meaning.** Every prediction scored here is *the verdict of the exact
  Floquet problem for the K-truncated field*. It is what a closed formula in harmonics 0 to K
  would reproduce if it were exact, so it bounds such formulas from above as approximations of
  Floquet theory. A rule fitted to labels on the same K harmonics is a different candidate and is
  not bounded by it.
- **K_min.** Smallest K of the list from which the prediction equals the label at every larger K
  of the list. Task list: 0, 1, 2, 3, 4, 6, 8, 12, 16, 24, 32, 48, 64. Supplementary: 96, 128, 192,
  256. The list is coarse, so K_min is known to a factor 1.3 to 2.
- **Descriptors that do not use the answer.** `H_path`: harmonics the path (rotating frame, plain
  time) needs so that the neglected tail is 1e-6 of its oscillating part (root-sum-square).
  `H_tidal`: the same for the table in the clock used. `k_dom`: index of the largest harmonic
  (k >= 1). `K_90`: smallest K holding 90 % of the table's oscillating power (computed from the
  2-norms of harmonics 1..64; undefined when the table has not decayed by k = 64). Closest
  approach times `|E| / (m1 m2 + m1 m3 + m2 m3)`. Scale-free period
  `T |E|^1.5 sqrt(M) / (m1 m2 + m1 m3 + m2 m3)^1.5`; for equal masses `n8 = T |E|^1.5 / 9.2377`,
  the length in figure-eight periods.

## 3. How to run

From the campaign folder, in this order (each script is resumable and uses at most 4 workers;
`--workers=N` lowers that):

```
.env/bin/python -m pytest tests/test_hill.py -q                      # 105 tests
.env/bin/python experiments/020_hill_dev/run_study.py                # main study
.env/bin/python experiments/020_hill_dev/run_relabel.py              # labels again, one labeller version
.env/bin/python experiments/020_hill_dev/run_census.py               # time-averaged field
.env/bin/python experiments/020_hill_dev/run_hill_check.py           # N against the N -> inf limit
.env/bin/python experiments/020_hill_dev/run_harmonic_removal.py     # single harmonics removed
.env/bin/python experiments/020_hill_dev/run_symmetry_sector.py      # oracle diagnostic (needs study labels)
.env/bin/python experiments/020_hill_dev/run_frame_choice.py         # other rotating frames
.env/bin/python experiments/020_hill_dev/analyse.py                  # tables.md, summary.json
.env/bin/python experiments/020_hill_dev/make_figures.py             # two PNG files
```

Seeds are fixed in `common.py` (`SEED = 20261224`). Samples: all 21 benchmarks; roadmap_case2
1,500 orbits in 9 margin strata (166 or 167 each) of
`results/labels_rung0/liliao_large__roadmap_case2.jsonl`, with stratum weights for re-weighting to
the family of 35,895; roadmap_case1 300; equal695 100; fig8sat821 254 (all 154 with period <= 100
and 100 of the 667 longer ones); chor462 73 (all 13 with period <= 100 and 60 of the 449 longer).

**Runtime as measured** (the machine carried other jobs throughout: load average 50 to 120 on 14
cores, so these are upper bounds; not re-measured on a free machine). Sum of per-orbit times:
study 14,965 s (benchmarks 59, case2 5,658, case1 714, equal695 2,955, fig8sat821 4,013, chor462
1,566), about 1.5 h of wall time on 3 workers; Hill check 2,700 s on 1 worker; symmetry sector 438
s, frame choice 222 s on 1 worker; census 55 s and re-labelling 135 s on 4 workers; tests 70 to
141 s; analysis and figures a few seconds.

**Deviation from the task as written.** fig8sat821, chor462 and equal695 were sampled, not run in
full, because of the machine load. The Hill-matrix route was run on a sub-sample (37 orbits); the
study itself uses the direct route, which is the N -> infinity limit of the same K-truncated
problem (section 5.1 shows the two agree).

## 4. Output files

`results/020_hill_dev/`

| file | content |
|---|---|
| `study__<subset>.jsonl` | one line per orbit: label, descriptors, and for clocks p = 0, 1, 1.5 and 17 values of K the coefficients, margin, verdict, overflow flag and log-norm of the K-truncated field; table sizes and convergence flags; harmonic norms 0..64 |
| `relabel.jsonl` | rung-0 labels of all studied orbits from one stated version of `rfi.labels`, with its SHA-256 |
| `census.jsonl` | time-averaged field of every studied orbit from the clock table: scaled eigenvalues, trace, K = 0 exponent |
| `hill_check.jsonl` | 37 orbits, Hill matrix on the ladder N = 16..122 against the direct route, per K and clock |
| `harmonic_removal.json` | 17 orbits, one harmonic removed at a time from the K = 256 field |
| `symmetry_sector.jsonl` | 100 label-stable orbits, oracle diagnostic of section 5.6 |
| `frame_choice.jsonl` | 124 relative periodic orbits in frames n = -2..3 |
| `per_orbit_kmin.json` | K_min, K_idx and descriptors per orbit |
| `tables.md`, `summary.json` | every table of this file in full, and the numbers behind them |
| `run_*.log` | run logs |

`experiments/020_hill_dev/`: the scripts above, `common.py` (samples and the per-orbit worker),
`fig_accuracy_vs_K.png`, `fig_kmin_vs_rhythm.png`.

## 5. Results

### 5.0 Labels and where double precision stops

Script `run_study.py`; table T0 of `tables.md`.

| subset | orbits run | label-stable | label-unstable | undecided in double precision | closure > 1e-6 | used | catalogue flag differs from label |
|---|---|---|---|---|---|---|---|
| benchmarks | 21 | 10 | 11 | 0 | 0 | 21 | no flags |
| roadmap_case2 | 1,500 | 665 | 835 | 0 | 0 | 1,500 | 0 of 1,500 |
| roadmap_case1 | 300 | 300 | 0 | 0 | 0 | 300 | 0 of 300 |
| fig8sat821 | 254 | 12 | 233 | 9 | 0 | 245 | 0 of 245 |
| chor462 | 73 | 15 | 43 | 15 | 0 | 58 | 0 of 58 |
| equal695 | 100 | 2 | 12 | 86 | 36 | 14 | no flags |

- fig8sat821: the 9 undecided orbits all have |margin| <= 1.1e-7 with closure <= 3e-12 (periods
  89 to 301). chor462: the 15 undecided have |margin| between 2e-9 and 2.5e-4 and periods 502 to
  903. Double precision cannot place these marginal orbits; they are left out of every score.
- equal695: for 86 of 100 orbits the labeller's double-precision runs disagree (36 also miss
  closure by more than 1e-6; closest approaches down to 1.7e-6). This subset is not usable in double
  precision beyond the 14 orbits kept.
- The catalogues list some orbits more than once (same scale-free period and margin at another
  scale, and the same orbit in both Sofia lists). Counts are records, not distinct orbits.
- roadmap_case1 has no label-unstable orbit, so it has no balanced accuracy and cannot show false
  "stable" predictions.
- **Labeller version.** `rfi.labels` (another task's file) was revised while the study ran, so the
  stored labels come from the version on disk when each subset started. All 2,248 orbits were
  labelled again afterwards (`run_relabel.py`, `relabel.jsonl`, table T0b) with `labels.py` of
  SHA-256 `7de3e2a6c60f01490d13d139c48dba71c367c8f9cac679edeafcb99d683a79f7`: the same 2,138
  orbits are decided, with the same verdict for every one, and margins equal to within 4e-6
  (relative). The 105,261 stored margins of the truncated fields were checked against the current
  `margin_two_pairs`: no difference.

### 5.1 Software checks of the generalised code (part 1)

- `tests/test_hill.py`: 105 tests pass. They cover: all 21 benchmarks by the Hill matrix (clock
  1.5, N raised by its own rule; plain time at N = 48 for 20 of them) and by the direct route, to
  1e-6 in the scaled characteristic coefficients; 16 relative periodic development orbits (10 of
  roadmap_case2, 6 of roadmap_case1); other rotating frames (n = +-1) at full K; agreement of the
  two routes for truncated fields (K = 0, 3, 8, 16, three clocks); K = 0 clock independence; three
  dimensions (planar benchmarks placed in space, tilted when truly periodic: three index pairs for
  L != 0, two for L = 0); the window, the symmetry-forced sums, the tidal matrix; the legacy
  interface used by experiments 000 to 004.
- The e = 0.8 Lagrange benchmark is the one case where plain time fails at the test's matrix size
  (N = 40: coefficients off by more than 1e-3) while the clock p = 1.5 passes at the same size.
- Largest K against the label over the study (table Tsw): at K = 256 with clock 1.5 the coefficients
  agree to 1e-6 (scaled) for 21 of 21 benchmarks, 1,500 of 1,500 roadmap_case2 and 300 of 300
  roadmap_case1 orbits. In plain time 1,413 of 1,500 roadmap_case2 orbits reach that at K = 256
  (their plain-time tables need up to 480 harmonics). For the long equal-mass orbits K = 256 is far
  too small in any clock (22 of 245 in fig8sat821).
- **N is numerics** (`run_hill_check.py`, table Tn; 37 orbits x 8 values of K x 2 clocks = 592
  cases). The N-ladder stops when the coefficients change by <= 1e-9 between successive N.

| clock | cases | stopping rule met by N = 122 | of those, within 1e-7 of the direct route | same verdict as the direct route (all cases) |
|---|---|---|---|---|
| plain time | 296 | 263 | 263 | 296 |
| p = 1.5 | 296 | 280 | 280 | 296 |

  The 49 cases that did not meet the rule are flagged by the rule itself: long plain-time tables
  at K = 64 or all harmonics, and violently unstable truncated fields whose coefficients (1e6 to
  1e24) cannot settle to 1e-9. The window weight defect at the stopping N is at most 1.6e-12. The
  eigenvector spread at N = 36 (weight in the outer fifth of the harmonics) has quantiles (10, 50,
  90 %) 1e-20, 9e-13, 4e-8 for the 116 cases within 1e-7 of the direct route and 3e-7, 4e-4, 6e-2 for
  the 90 that are not, so it separates converged from unconverged matrices without a reference.

### 5.2 (a) Verdict accuracy against K

Script `analyse.py`, table Ta; figure `fig_accuracy_vs_K.png`. Balanced accuracy of the verdict;
0.500 is any constant rule. roadmap_case2 is re-weighted to the whole family; roadmap_case1 shows
the share of its (all label-stable) orbits that are predicted stable.

| subset (label-stable / label-unstable) | clock | K=0 | 2 | 4 | 8 | 12 | 16 | 24 | 32 | 48 | 64 | 128 | 256 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| benchmarks (10 / 11) | plain | 0.500 | 0.700 | 0.800 | 0.900 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| benchmarks | 1.5 | 0.500 | 0.650 | 0.850 | 0.900 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| roadmap_case2 (665 / 835) | plain | 0.500 | 0.500 | 0.500 | 0.500 | 0.500 | 0.500 | 0.717 | 0.764 | 0.874 | 0.983 | 1.000 | 1.000 |
| roadmap_case2 | 1 | 0.500 | 0.500 | 0.500 | 0.500 | 0.502 | 0.740 | 0.841 | 0.969 | 1.000 | 1.000 | 1.000 | 1.000 |
| roadmap_case2 | 1.5 | 0.500 | 0.500 | 0.500 | 0.500 | 0.502 | 0.768 | 0.950 | 0.999 | 1.000 | 1.000 | 1.000 | 1.000 |
| roadmap_case1 (300 / 0), share predicted stable | plain | 0.00 | 0.00 | 0.17 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| roadmap_case1, share predicted stable | 1.5 | 0.00 | 0.00 | 0.29 | 0.63 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 | 1.00 |
| fig8sat821 (12 / 233) | plain | 0.500 | 0.500 | 0.500 | 0.500 | 0.540 | 0.540 | 0.542 | 0.542 | 0.542 | 0.542 | 0.542 | 0.542 |
| fig8sat821 | 1.5 | 0.500 | 0.500 | 0.500 | 0.500 | 0.540 | 0.542 | 0.542 | 0.542 | 0.542 | 0.542 | 0.625 | 0.708 |
| chor462 (15 / 43) | plain | 0.500 | 0.500 | 0.500 | 0.500 | 0.533 | 0.533 | 0.533 | 0.533 | 0.533 | 0.533 | 0.533 | 0.533 |
| chor462 | 1.5 | 0.500 | 0.500 | 0.500 | 0.500 | 0.533 | 0.533 | 0.533 | 0.533 | 0.533 | 0.533 | 0.600 | 0.600 |
| equal695 (2 / 12) | 1.5 | 0.500 | 0.500 | 0.500 | 0.500 | 0.750 | 0.750 | 0.750 | 0.750 | 0.750 | 0.750 | 1.000 | 1.000 |

- At K = 0 and K = 1 every orbit of every subset is predicted unstable, in every clock (6,744 of
  6,744 orbit-clock cases at each of the two values).
- roadmap_case2, unweighted sample, clock 1.5: share of label-stable orbits predicted stable 0.00
  (K <= 8), 0.02 (12), 0.70 (16), 0.96 (24), 0.997 (32); share of label-unstable orbits predicted
  unstable 1.00 (K <= 12), 0.88 (16), 0.91 (24), 0.999 (32). The errors at K = 16 and 24 on the
  unstable side are orbits close to the boundary (margin stratum (-0.01, 0]: 49 % and 62 % correct).
- In fig8sat821 and chor462 the only label-stable record predicted stable at any K <= 64 is the
  figure-eight. At K = 64 the truncated field of 32 of 245 (fig8sat821) and 42 of 58 (chor462) used
  orbits has a multiplier beyond e^600.
- Baselines on the roadmap_case2 sample (table Tbase; random 5-fold split inside one mass family,
  which favours the baselines): nearest neighbour in the mass plane 0.976 balanced accuracy,
  boosted trees on masses 0.972, boosted trees on masses and descriptors 0.983. The truncated
  field reaches 0.500 at K <= 8, 0.791 at K = 16, 0.998 at K = 32 (unweighted, clock 1.5). It beats
  these baselines only from K = 32, where it has read about three quarters of the harmonics the
  table needs for 1e-6 (median `H_tidal` 41 for the label-stable orbits).

### 5.3 (b) K_min against the orbit's own content

Tables Tb, Th, Trel; figure `fig_kmin_vs_rhythm.png`. Label-stable orbits, clock 1.5 unless said.

| subset | n | K_min, 10 / 50 / 90 % | H_path (plain), 10 / 50 / 90 % | H_tidal, 10 / 50 / 90 % | k_dom, median | K_min / K_90, 10 / 50 / 90 % | share with K_min <= K_90 | share with K_min <= 2 K_90 |
|---|---|---|---|---|---|---|---|---|
| benchmarks | 10 | 2, 4, 12 | 1, 4, 20 | 2, 6, 32 | 2 | 1.00, 1.50, 2.10 | 0.30 | 0.90 |
| roadmap_case2 | 665 | 16, 16, 24 | 34, 42, 73 | 38, 41, 59 | 6 | 1.33, 1.60, 1.78 | 0.00 | 0.99 |
| roadmap_case1 | 300 | 6, 8, 12 | 20, 25, 28 | 32, 38, 41 | 4 | 1.50, 2.00, 3.00 | 0.09 | 0.63 |
| fig8sat821 | 12 | 128, >256, >256 | 296, 564, 1389 | 304, 672, 1553 | 34 | (one orbit has K_90) | | |
| chor462 | 15 | 128, >256, >256 | 296, 3686, 5550 | 304, 3522, 4597 | 28 | (one orbit has K_90) | | |

- **K_min follows the orbit's own harmonic content.** Rank correlation of K_min with `H_tidal`:
  0.79 (roadmap_case2), 0.84 (benchmarks), 0.90 (fig8sat821, n = 12); with `H_path` 0.79, 0.76,
  0.90. In roadmap_case1 K_min takes only three values on the list and the correlations (-0.2 to
  -0.55) carry no weight.
- K_min is a fixed fraction of the 1e-6 content, not a small number: K_min / H_tidal has quantiles
  0.35, 0.41, 0.47 in roadmap_case2 and 0.15, 0.21, 0.34 in roadmap_case1; and it is never below the
  band that carries the power: K_min <= K_90 for 0 of 665 roadmap_case2 orbits.
- The simple orbits are the only ones with a short table, because their own content is short:
  circular Lagrange K_min = 2 (the table holds harmonics 0 and 2 only); the four hierarchical
  benchmarks 2 to 6; eccentric Lagrange (e = 0.2, 0.3) 3 to 6; figure-eight 12; roadmap_case1 4 to 12.
  No class was found in which K_min is much smaller than the orbit's content.
- **Length scaling for equal masses** (table Th). Distinct label-stable orbits of the three
  equal-mass subsets with K_min <= 256:

| length n8 (figure-eight periods) | label margin | records | K_min plain | p = 1 | p = 1.5 | K_min(1.5) / n8 | H_path | H_tidal (1.5) |
|---|---|---|---|---|---|---|---|---|
| 1.00 (the figure-eight) | +2.8e-3 | 3 | 12 | 12 | 12 | 12 | 20 | 32 |
| 2.62 | +2.6e-3 | 1 | >256 | 256 | 96 | 37 | 924 | 184 |
| 7.00 | +9.1e-1 | 4 | >256 | 192 | 128 | 18 | 296 | 304 |
| 7.99 | +3.3e-2 | 2 | >256 | 256 | 192 | 24 | 478 | 389 |

  The other 19 of the 29 label-stable records have n8 between 17 and 151 and are still predicted
  unstable at K = 256. Twelve or more harmonics per figure-eight period are needed in every
  measured case, so a list ending at 64 cannot reach an orbit longer than about five such periods.
- **A relative rule** (table Trel; not the fixed-K hypothesis): reading the smallest list value
  K >= c K_90 gives balanced accuracy 0.528 / 0.956 / 0.993 / 1.000 at c = 1 / 1.5 / 2 / 3 in
  roadmap_case2, 0.650 / 0.850 / 0.950 / 1.000 on the benchmarks, and a share predicted stable of
  0.29 / 0.58 / 0.63 / 1.00 in roadmap_case1. The verdict needs two to three times the band that
  holds 90 % of the table's power.

Answer to the question of the task: K_min is essentially the orbit's own harmonic content. In
these development data there is no compact table.

### 5.4 (c) Gain from the clock

Table Tc. Label-stable orbits.

| subset | n | median K_min: plain | p = 1 | p = 1.5 | orbits with K_min(1.5) below / equal to / above plain |
|---|---|---|---|---|---|
| benchmarks | 10 | 4 | 4 | 4 | 3 / 4 / 3 |
| roadmap_case2 | 665 | 32 | 16 | 16 | 664 / 1 / 0 |
| roadmap_case1 | 300 | 8 | 12 | 8 | 121 / 54 / 125 |
| fig8sat821 | 12 | >256 | >256 | >256 | 4 / 8 / 0 |
| chor462 | 15 | >256 | >256 | >256 | 2 / 13 / 0 |

- The clock shortens the *table*: median `H_tidal` of the label-stable roadmap_case2 orbits is 93
  in plain time, 56 at p = 1, 41 at p = 1.5; for fig8sat821 1,296, 846, 672.
- It lowers K_min by a factor of about two in roadmap_case2 and makes three long orbits reachable
  within K <= 256 (table of 5.3). It gives nothing on the benchmarks and roadmap_case1.
- It does not change the conclusion of 5.3: K_min / H_tidal is the same or larger with the clock
  (0.31 plain, 0.41 at p = 1.5 in roadmap_case2).

### 5.5 (d) Census of the time-averaged field

Script `run_census.py` (clock table; agrees with the plain-time table to 2e-10 wherever the latter
converged), table Td. Eigenvalues of G_0 scaled by (T / 2 pi)^2; four in-plane eigenvalues per orbit.

| subset | orbits | all four repelling | three repelling | smallest eigenvalue: min, median | trace > 0 | K = 0 verdict unstable | K = 0 largest Re(mu) T: min, median |
|---|---|---|---|---|---|---|---|
| benchmarks | 21 | 17 | 4 | -0.0098, 0.50 | 21 | 21 | 4.08, 4.77 |
| roadmap_case2 | 1,500 | 1,500 | 0 | 0.51, 0.62 | 1,500 | 1,500 | 15.3, 16.6 |
| roadmap_case1 | 300 | 300 | 0 | 0.63, 0.64 | 300 | 300 | 8.68, 8.99 |
| equal695 | 100 | 100 | 0 | 1.27, 3.4e5 | 100 | 100 | 7.75, 6.9e3 |
| fig8sat821 | 254 | 254 | 0 | 1.24, 456 | 254 | 254 | 7.75, 145 |
| chor462 | 73 | 73 | 0 | 1.27, 1.0e4 | 73 | 73 | 7.75, 690 |

- The logbook's claim holds on all 2,248 orbits: the time-averaged field has a repelling direction
  in the plane (the trace is positive at every instant: `tr G = sum (m_i + m_j) / r_ij^3`), and the
  K = 0 field is linearly unstable for every orbit, label-stable or not.
- It is stronger than the claim for 2,244 orbits (all four in-plane directions repel) and weaker
  for the four hierarchical benchmarks, where one eigenvalue is slightly negative (-0.002 to -0.010
  scaled). "Repels in every direction" (LOGBOOK entry 1, figure-eight) is not general.
- **One-number summaries** (42 scanned; AUC, 0.5 = no separation; table in `tables.md`). In
  roadmap_case2 the size of the averaged field separates the classes: largest eigenvalue of G_0
  AUC 0.090 (0.910 with the sign reversed), trace 0.096, margin of the K = 1 or K = 2 field
  0.90 to 0.92. The scale-free period alone gives 0.073 (0.927 reversed), and the nearest neighbour
  in the mass plane a balanced accuracy of 0.976. So inside this mass family the low harmonics carry
  the position in the family and nothing beyond the baselines. In fig8sat821 and chor462 the same
  summaries give 0.43 to 0.58; the best single number there is the closest approach (0.861 in
  fig8sat821, 12 label-stable records, and 0.530 in chor462), which is not a low harmonic.
- The plain-time table of the equal695 orbits is not converged even at 262,144 samples (2 of 14
  used orbits); the census therefore uses the clock table for every subset.

### 5.6 (e) Which harmonics matter

Script `run_harmonic_removal.py`, table Te: one harmonic pair removed from the K = 256 field.

| orbit (label margin) | clock | harmonics whose removal flips the verdict (j <= 40) | largest j changing the coefficients by > 1e-2 | by > 1e-6 |
|---|---|---|---|---|
| figure-eight (+2.8e-3) | plain | 0 to 9 (all ten) | 15 | 25 |
| Lagrange e = 0.3 (+6.1e-2) | plain / 1.5 | 0 to 6 / 0 to 4 | 9 / 4 | 14 / 6 |
| hierarchical, three benchmarks (+1e-3 to +5e-3) | plain | 0 and 2 (one also 4) | 2 | 2 to 4 |
| roadmap_case2 label-stable, four orbits (+1.5e-3 to +1.4e-2) | plain / 1.5 | 26 to 30 harmonics up to 31 / 15 to 19 harmonics up to 18 | 40 / 23 to 24 | 40 / 34 to 37 |
| roadmap_case2 near the boundary, two orbits (-5e-5, -8e-5) | 1.5 | 16 to 26 (to predicted stable) | 19 to 20 | 29 to 32 |
| roadmap_case2 label-unstable, two orbits (-0.7, -1.0) | 1.5 | 28 only | 39 | 40 |
| roadmap_case1, two orbits (+1.9e-2, +2.8e-2) | plain | 0 to 6 (one also 9) | 8 to 11 | 26 to 29 |

- For a label-stable orbit every harmonic below roughly K_min is individually necessary: removing
  any one of them makes the field strongly unstable (coefficient changes of 6e2 to 2e10). There is
  no small subset of harmonics that carries the verdict, except for the hierarchical benchmarks
  (harmonics 0 and 2, as for the circular Lagrange orbit).
- Removing a harmonic also breaks the field's symmetry-forced multipliers, so this measures the
  damaged field as the blind rule sees it.

**Supplementary diagnostic with the true answer** (`run_symmetry_sector.py`, table Ts; not a
candidate). At the last K with a wrong verdict the two index pairs closest to the true ones are
already elliptic in 30 of 30 roadmap_case1 orbits and 7 of 10 benchmarks, while the other two
pairs sit 1.1 to 5.6 away from their exact value 2: there the blind rule fails because truncation
moves the symmetry-forced multipliers. Handling that sector exactly would lower the median K_min
from 8 to 2 (plain) or 6 (clock) in roadmap_case1 and from 4 to 2 on the benchmarks. In
roadmap_case2 the diagnostic shows no such gain (33 of 60 at clock 1.5, 10 of 60 in plain time; the
oracle K is higher than the blind one for 51 of 60). The matching is fragile when a true index is
within 1e-2 of 2, which is the case for most roadmap orbits, so this is an indication only.

**Rotating frame** (`run_frame_choice.py`, table Tf). Frames n = -2..3 change the median K_min of
the label-stable roadmap_case2 orbits between 12 and 24 (n = 0: 16) and of roadmap_case1 between 6
and 12 (n = 0: 8). Choosing per orbit the frame with the shortest table does not help (12 and 12).
No frame gives a compact table.

## 6. Recommendation: frozen definition for the H-compress test

Proposed text for PROTOCOL.md sections 5 to 7 (candidate "C1-K"):

1. **Input.** Masses, starting state, period and relative rotation of one catalogue record; one
   period integrated with `rfi.hill.sample_orbit` (heyoka, tolerance 1e-18).
2. **Coordinates.** Mass-weighted Cartesian displacements, centre of mass removed
   (`hill.com_basis`), frame turning at `w = theta / T` (`frame_turns = 0`). Evidence: 5.6, frames.
3. **Clock.** p = 1.5. Evidence: 5.4 (factor two in roadmap_case2, no loss elsewhere beyond the
   list resolution), and the plain-time table does not converge for orbits with close approaches.
4. **Table.** `hill.table_auto` defaults (sampling raised x4 from 8,192 until harmonics |k| <= 256
   change by <= 1e-9 of the largest, cap 262,144). A table that does not converge is scored as a
   failure of the candidate, not dropped.
5. **K.** Registered values 4, 8, 16, 32, 64, each a separate row of the registry; **primary
   K = 32**, the smallest value with balanced accuracy above the roadmap_case2 baselines on
   development data.
6. **N rule.** None: the prediction is `hill.floquet_ode(tab, K)` (tolerance 1e-15, 64 segments).
   N is numerics; if the Hill matrix is used as a cross-check, ladder N = 16, 24, 36, 54, 81, 122
   until the coefficients change by <= 1e-9, and any verdict disagreement between the routes is
   reported (0 of 592 on development data).
7. **Verdict rule.** As in section 2: power sums minus the reduced symmetry-forced sum, margin of
   `rfi.labels`, predicted stable exactly when margin > 0, overflow beyond e^600 counted unstable.
   The band |margin| <= 1e-6 is reported separately and scores are given three ways.
8. **Baselines it must beat, under the same split.** Majority class; the constant "unstable"
   rule (which is K = 0 and K = 1, balanced accuracy 0.5); a threshold on each single descriptor
   fitted on development data and frozen (scale-free period, closest approach, `k_dom`, `K_90`,
   `H_path`, `H_tidal`); nearest neighbour and boosted trees on masses and starting state, with
   and without those descriptors. Cost is not an advantage: the candidate integrates the same one
   period as the label does.
9. **Second registered variant (a different hypothesis).** K = smallest registered value
   >= c K_90 with c = 2 and c = 3, K_90 from the same table. It reads an amount that grows with
   the orbit's content (and uses the norms of harmonics up to 64 to find K_90), so a pass says how
   far beyond its power band the table must be read; it does not show a compact table.
10. **Scoring.** Balanced accuracy with the confusion table, by family, stratified by margin and
    by scale-free length; undecided labels counted three ways.

**Plain statement.** The development evidence already says H-compress fails for small K.
At K <= 8 the candidate equals the constant "unstable" rule on roadmap_case2 (0 of 665
label-stable orbits predicted stable), on fig8sat821, chor462 and equal695; it is right at small K
only for orbits whose own tidal table is short (Lagrange, hierarchical benchmarks, part of
roadmap_case1). At the proposed primary K = 32 it works inside roadmap_case2 (0.999 re-weighted)
because that family's tables are about 40 harmonics long, and it is at 0.54 on the long
equal-mass orbits. If the validation orbits are as long as the development satellites (all but the
figure-eight have n8 >= 2.6 and need K >= 96), every registered K will predict "unstable" for
essentially all of them. I did not look at the validation tier, so its lengths are not known to
me.

**What could still be tested.** (i) The relative variant of item 9. (ii) A formulation that
removes the symmetry-forced directions exactly before truncating (5.6 suggests a gain of at most a
factor of four in K, in two of three subsets, from a fragile diagnostic). Neither turns a long
table into a short one on roadmap_case2.

## 7. Limits and things not verified

- Double precision only. Marginal and long orbits are left undecided (5.0); no multiprecision
  label was computed, so nothing is said about orbits with |margin| below about 1e-7.
- fig8sat821, chor462 and equal695 are samples (254 of 821, 73 of 462, 100 of 695). Label-stable
  long orbits are few (12, 15 and 2 records, with repeats of the same orbit).
- K larger than 256 was not run; "K_min > 256" is a lower bound. The direct route is compiled for
  harmonics up to 256.
- The K list is coarse; ratios such as K_min / K_90 inherit a factor 1.3 to 2 of uncertainty.
  `K_90` and `k_dom` use the 2-norms of harmonics 1 to 64 only.
- Three dimensions were checked only with planar orbits placed in space (and tilted). The
  development tier holds no genuinely non-planar orbit, and relative periodic orbits were tested
  only with the rotation axis along z.
- The Hill-matrix route was compared with the direct route on 37 orbits, not on the whole study.
- Frames were scanned for n = -2..3 only. The symmetry-sector diagnostic uses the true answer and
  is fragile near index 2.
- The baselines of 5.2 use a random split inside one family and only the 1,500 sampled orbits.
- roadmap_case1 has one class; its numbers say nothing about false "stable" predictions.
- Runtimes were measured on a heavily loaded machine.
- Prior art was not searched in this experiment; no claim of novelty is made.

## 8. Notes for shared files (not applied; see the agent summary)

- LOGBOOK entry 1 says the time-averaged field of the figure-eight "repels in every direction";
  that holds for 2,244 of the 2,248 orbits studied and not for the four hierarchical benchmarks
  (5.5). The trace statement in the same entry holds for all.
- PROTOCOL.md section 6 lists "the time-averaged field (K = 0), which is a constant classifier in
  the plane": confirmed here for 2,248 orbits, and K = 1 is the same constant classifier.
- `src/rfi/hill.py` SHA-256 `8f33097742e7c934a0f75950a2bc582cd14f3531811a55746e9576923613dbc0`,
  `tests/test_hill.py` SHA-256 `e7b3f50fd48eeb914d98fce8b3b89c65b263759a897ccec9c279552c091889f9`.
