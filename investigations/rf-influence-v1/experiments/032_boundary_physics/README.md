# Experiment 032: why the development family loses linear stability where it does

Development study 3 of 3 for hypothesis H-boundary (PROTOCOL.md section 1). Approach: physics
before fitting. Data tier: **development only** (`liliao_large/roadmap_case2`, 35,895 orbits;
a 1,500-orbit sample of `liliao_large/roadmap_case1`). No lock-box subset was loaded.
Written 24 December 2026. Units G = 1, m3 = 1.

## Result in brief

1. **The orbits.** Bodies 2 and 3 form the close pair in every orbit. In one period the pair
   turns three times, backwards, while body 1 goes round once: a retrograde 3:1 lock with both
   orbits eccentric and their long axes held anti-aligned. These numbers are fixed by the shape
   of the orbit, so they are the same on both sides of the stability boundary.
2. **The boundary has two pieces with two different causes.** No complex instability occurs.
   - Piece A (m2 from 0.4 to 11.5): stability index 1 passes +2. This happens exactly
     where the family, followed in the rotation angle theta at fixed masses, turns around in
     its scale-free angular momentum (a fold).
   - Piece B (m2 from 11.4 to 37.6): the second index passes -2 (period doubling). Orbits of
     twice the period branch off there; 18 such solutions were computed.
3. **A test from the orbits alone works for piece A and only for piece A.** The sign of the
   fold functional D (defined below) equals the side of +2 on which index 1 lies for all
   35,895 orbits. It is an identity of Hamiltonian mechanics, so it is a second way of
   computing that part of the label, not an empirical law. No counterpart was found for period
   doubling.
4. **No single formula in masses or orbit shape was found for the whole boundary.** Published
   triple-stability criteria call every one of these orbits unstable.
5. **Recommended procedure P3** (`p3_procedure.py`): fold functional for the +2 event, plus one
   fitted quadratic form in (ln m1, ln m2) per other event. Predicting each m2 band from the
   other five, balanced accuracy is 0.978, against 0.935 for nearest neighbours and 0.959 for
   one quadratic form fitted to the verdict.

## How to run

From the investigation root, in this order (4 worker processes at most):

```
.env/bin/python experiments/032_boundary_physics/01_orbit_table.py roadmap_case2   # 20 s
.env/bin/python experiments/032_boundary_physics/02_fold_functional.py roadmap_case2  # 4.5 min
.env/bin/python experiments/032_boundary_physics/03_theta_continuation.py          # 30 s
.env/bin/python experiments/032_boundary_physics/04_neighbour_frequencies.py       # 20 s
.env/bin/python experiments/032_boundary_physics/05_score.py                       # 2 min
.env/bin/python experiments/032_boundary_physics/06_extra_checks.py                # 1 min
.env/bin/python experiments/032_boundary_physics/07_p3_check.py                    # 20 s
```

Seeds are fixed (32). `01`, `02`, `04` and `06` resume from their JSONL output; delete it to
recompute. Labels for `roadmap_case2` are read from `results/labels_rung0/` (labeller A).

## Files

| File | What it is |
|---|---|
| `common.py` | Kepler elements, Euler collinear configurations, the symmetric corrector (no variational equations) |
| `01_orbit_table.py` | One integration per orbit: windings, elements of the close pair and of the outer orbit, energy, angular momentum, symmetry check, Hill-type quantities |
| `02_fold_functional.py` | Fold functional D for every orbit from two re-converged neighbours at theta0 +- 2e-4 |
| `03_theta_continuation.py` | Continuation in theta at fixed masses at 9 mass points; fold and index events located independently |
| `04_neighbour_frequencies.py` | Frequencies of a displaced neighbour of 72 linearly stable orbits, by Fourier analysis |
| `05_score.py` | Merges everything; boundary pieces; published criteria; baselines; block-split scores; figures |
| `06_extra_checks.py` | Fold functional on a `roadmap_case1` sample; search for period-doubled orbits |
| `p3_procedure.py`, `07_p3_check.py` | The recommended procedure as one file, and its scores |
| `fig_mass_plane.png` | Which index is outside (-2, 2); index 1 with the zero of D; index 2 |
| `fig_theta_continuation.png` | L^2\|E\|, index 1 and index 2 against theta at 9 mass points |
| `fig_fold_and_p3.png` | D against index 1; errors of P3 under the band split |
| `fig_descriptors.png` | Eccentricities and the Hill-type ratio over the mass plane |

Outputs in `results/032_boundary_physics/`:

| File | Content |
|---|---|
| `orbit_table__roadmap_case2.csv` (`.jsonl`) | 35,895 rows from `01` |
| `fold__roadmap_case2.csv` (`.jsonl`, `.log`) | 35,895 rows from `02` (the JSONL also holds the three converged starting states) |
| `merged__roadmap_case2.csv` | table used for every score: descriptors, D, indices, margin, verdict, band |
| `boundary_points.csv` | interpolated crossings of index 1 = +2, index 2 = -2 and D = 0 along each m2 row |
| `score_summary.json` | every number of sections 1, 2, 4, 5 below |
| `theta_continuation.json` | rows of `03` |
| `neighbour_freq.csv`, `neighbour_freq_summary.json` | `04` |
| `case1_sample.csv`, `extra_checks.json` | `06` |
| `p3_check.json` | scores, fitted constants and SHA-256 of `p3_procedure.py` |

Every number below is **computed here** unless tagged. Tags: [read] read in the named source
on 24 December 2026; [MEM] recalled from memory, not checked against a source.

## 1. The orbits (question 1)

Source: `score_summary.json`, key `description`; script `01`.

| Property | Value over the 35,895 orbits |
|---|---|
| Close pair | bodies 2 and 3 (masses m2 and 1); three closest approaches per period in every orbit |
| Winding of the pair's line per period | -2.998328 turns (retrograde), identical to 11 digits for all orbits |
| Winding of body 1 about either pair member | +1.001672 turns, i.e. 1 + theta/2 pi |
| In the frame turning with the pattern | pair -3 turns, outer body +1 turn, exactly; relative angle -4 turns |
| Semi-major axis ratio outer/inner (time means of osculating values) | 2.13 to 4.86, median 2.54 |
| Closest outer distance / largest pair separation | 0.37 to 3.15, median 0.94 |
| Mean eccentricity of the pair | 0.33 to 0.82, median 0.50 |
| Mean eccentricity of the outer orbit | 0.07 to 0.68, median 0.41 |
| Apsidal lines in the pattern frame | outer periapsis direction 0 (to 2e-10 rad), pair periapsis direction pi (to 2e-10 rad) |
| Order on the line | t = 0: 1, 3, 2 (outer body farthest); t = T/2: 2, 3, 1 (outer body closest) |
| Symmetry | reversing: perpendicular crossing of the syzygy line at t = 0 and, turned by theta/2, at t = T/2 (residual at most 8e-9, the accuracy of the catalogue) |
| Scale-free angular momentum ell = L \|E\|^(1/2) / (same for the circular Lagrange orbit) | -0.40 to 0.98, median 0.78; negative for 450 orbits (m1 at most 0.5) |
| L^2 \|E\| / largest value at an Euler collinear orbit | 0 to 0.883, median 0.50 |
| Period T (with r23(0) = 1) | 1.46 to 12.08 |

So the family is not hierarchical in the usual sense: the period ratio is 3 and the outer body
comes as close to the pair as the pair is wide. The period ratio does not vary over the mass
plane; what varies is the eccentricities and the size ratio (`fig_descriptors.png`).

Linearly stable orbits have lower eccentricities (pair: median 0.43 against 0.56 for the
unstable ones; outer: 0.27 against 0.49) and larger ell (0.90 against 0.64), but the ranges
overlap widely.

## 2. Which index crosses what (question 2)

Indices rho1 >= rho2 are the roots of rho^2 - a rho + (b - 2) from labeller A's (a, b).

| Quantity | Value |
|---|---|
| Both indices in (-2, 2): linearly stable | 16,739 |
| Index 1 above +2 only | 2,819 |
| Index 2 below -2 only | 2,310 |
| Both outside | 14,027 |
| Complex indices (a^2 - 4(b - 2) < 0) | 0; the two indices are never closer than 0.320 |
| Range of index 1 | 1.901 to 2.113 |
| Range of index 2 | -23.58 to 1.680 |
| Largest margin of a linearly stable orbit | 0.0307 |

| Boundary piece | Event | Rows of constant m2 | m2 range | m1 range |
|---|---|---|---|---|
| A | index 1 = +2 (a multiplier pair at +1) | 112 | 0.4 to 11.5 | 7.12 to 10.23 |
| B | index 2 = -2 (period doubling) | 263 | 11.4 to 37.6 | 2.35 to 7.14 |

The two curves cross near (m1, m2) = (7.1, 11.5) and continue inside the unstable region
(620 row crossings of index 1 = +2 in all, 376 of index 2 = -2). See `fig_mass_plane.png`.

![mass plane](fig_mass_plane.png)

**What happens at piece A: a fold of the family in theta.** At fixed masses the family is a
curve parametrised by theta. The classical statement [MEM] is that a multiplier pair beyond the
symmetry-forced ones sits at +1 where the energy at fixed angular momentum has an extremum
along that curve, i.e. where L \|E\|^(1/2) does. Checks:

- `03`: at 7 mass points the extremum of L^2\|E\| and the crossing index 1 = +2 were located
  independently. They coincide to within 2e-5 rad in theta at all 9 events found
  (for example m1 = 10, m2 = 3: 0.01176 and 0.01175; 0.02519 and 0.02520).
- `02` + `05`: with D = d(L \|E\|^(1/2))/d theta at fixed masses, D > 0 exactly when index 1
  is below +2, for **35,895 of 35,895** orbits. Along the 620 row crossings the zero of D and
  the zero of (index 1 - 2) differ by 0.0008 in m1 (median; largest 0.014; grid step 0.1).
- The same test written with ln(L^2\|E\|) fails for the 450 orbits with L < 0 and only for
  those: the signed quantity is the right one.

![continuation](fig_theta_continuation.png)

**What happens at piece B: period doubling.** `06` looked for orbits that close after 2T and a
rotation 2 theta but not after T. It found 18 converged solutions (some may be the same orbit
reached twice), at m2 = 11.6, 19.6 and 27.6, all at m1 above the
boundary value of that row (7.121, 5.526, 3.506), with m1 approaching that value as the
amplitude shrinks (for example 5.5299 and 5.5295 at m2 = 19.6). So the doubled branch lies on
the side where the catalogue orbit is still linearly stable. The stability of the doubled
orbits was not computed. L^2\|E\| has no extremum in theta where index 2 passes -2
(`fig_theta_continuation.png`, columns 5 to 7: the extremum sits at the index-1 event, which
is 0.0005 to 0.002 rad away from the index-2 event).

**The catalogue's "non-periodic" region is not a stability event.** 1,022 orbits have a
non-periodic neighbour in the mass grid. They include all four types (639 linearly stable,
235 + 35 + 113 unstable). None has index 2 within 0.01 of -2. 203 have index 1 within 0.001 of
+2; these lie where index 1 tends to +2 over a whole region (small m2), not on a crossing.
Why the source's search ends there was not determined. One observation from `03`: at
m1 = 3.5, m2 = 27.6 the continuation in theta ends near theta = 0.036 with both indices
approaching +2 and each other (gap 0.07), after which the corrector jumps to another orbit.
That is the pattern expected where a satellite family joins a repeated simpler orbit [MEM].
Whether the mass-plane edge is the same event was not tested.

**Sign of D is not universal.** On a 1,500-orbit sample of `roadmap_case1` (theta = 0.383),
labeller A at rung 0 gives 1,463 linearly stable and 37 undecided, no index above +2, and
D < 0 for all 1,500. In `roadmap_case2` index 1 below +2 goes with D > 0. The sign convention
is one bit that has to be measured per family.

## 3. Do the stability angles track physical frequencies? (question 3)

**The orbit's own named frequencies cannot do it.** In the pattern frame the pair's mean
motion is -3 times the outer one for every orbit and both apsidal lines are fixed (section 1).
A condition such as "n_in / n_out is an integer" holds identically on both sides of the
boundary.

**The angles are the libration frequencies of neighbours, and that can be measured without
linearised equations.** `04` displaces the starting state of 72 linearly stable orbits by 3e-5
(relative), follows the motion for 1,024 periods, and takes the two strongest lines that are not
harmonics of the basic frequency, without using the stability angles.

| Mode | Orbits | Measured line minus angle / 2 pi (turns per period) | Where its strongest line is |
|---|---|---|---|
| Slow (index 1) | 54 with angle above the resolution 0.0073 | median 3.2e-5, largest 3.5e-4; all 54 within 1e-3 | directly at the angle (harmonic 0) in e_out, in the relative apsidal angle, and in e_in for 45 of 54 |
| Fast (index 2) | 72 | median 2.0e-4; 67 within 5e-3 | directly at the angle (harmonic 0) in e_in and e_out for all 67 |

The 5 misses of the fast mode are five orbits lying within 0.04 in m1 of piece A, where the
slow line and its overtones fill the four strongest places. For 18 orbits the slow angle is below the resolution
and was not tested. All 72 neighbours stayed bounded for 1,024 periods at that displacement.

Reading:

- The slow mode is a libration of the two eccentricities and of the angle between the apsidal
  lines, with period 36 T or longer among linearly stable orbits (median 62 T). Piece A is
  where its frequency reaches zero.
- The fast mode is a libration of the eccentricities with period between 10.9 T and 2 T.
  Piece B is where its period equals 2 T: a 1:2 resonance between this libration and the
  orbital period.

**Named secular frequencies do not reproduce the angles.** Quadrupole apsidal precession
angles per period [MEM], evaluated with each orbit's mean elements:
g_in T = 2 pi (9/4) q_out (a_in/a_out)^3 (1 - e_in^2)^(1/2) / (1 - e_out^2)^(3/2),
g_out T = 2 pi (3/4) [m2 m3/(m2 + m3)^2] (a_in/a_out)^2 (1 + 1.5 e_in^2) / (1 - e_out^2)^2.
Over the 16,739 linearly stable orbits: fast angle / g_in T ranges from 0.48 to 20 (median
1.9), and the two are anti-correlated (Spearman -0.96); slow angle / g_out T ranges from 0.01
to 2.1 (Spearman -0.12). At period ratio 3 and these eccentricities that is no surprise; it
means no formula for the libration frequencies in the orbit's elements is offered here.

So the boundary is a resonance condition only in this sense: slow libration frequency = 0
(piece A), fast libration frequency = half the orbital frequency (piece B). Both frequencies
belong to neighbours of the orbit. Only the slow one has an expression in the family's own data.

## 4. Published criteria on these orbits (question 4)

Elements: time means of osculating values over one period (script `01`). q_out = m1/(m2 + m3),
q_in = lighter/heavier pair member. "Ratio" is measured value / critical value; above 1 means
the orbit is on the side the criterion labels "stable". Source for all rows: `score_summary.json`, key `published_criteria`.

| Criterion | Formula and source | Ratio over the family | Orbits on its "stable" side | Balanced accuracy as stated | AUC of the ratio | Best single threshold, fitted on all orbits |
|---|---|---|---|---|---|---|
| Hill-type | L^2\|E\| against its value at the collinear configurations. Statement [read] in Georgakarakos 2008, arXiv:1408.5431 (citing Szebehely and Zare 1977; Marchal and Bozis 1982). Value at a relative equilibrium, I U^2/2, derived here; Euler's quintic [MEM], checked by the central-configuration residual (at most 2e-14) | 0 to 0.883 (largest collinear value); 0 to 0.931 (smallest) | 0 | 0.500 | 0.894 | 0.808 at 0.51 |
| Mardling-Aarseth 2001 | R_p/a_in > 2.8 [(1 + q_out)(1 + e_out)/(1 - e_out)^(1/2)]^(2/5) (1 - 0.3 i/pi). [read] as eq. 2 of Vynatheya et al. 2022, arXiv:2207.03151 | 0.154 to 0.585 (i = 0); 0.220 to 0.836 (i = pi) | 0 | 0.500 | 0.805 | 0.721 |
| Eggleton-Kiseleva 1995 | Y = a_out(1 - e_out)/[a_in(1 + e_in)] > 1 + 3.7/Q - 2.2/(1 + Q) + (1.4/q_in^(-1/3)) (Q - 1)/(Q + 1), Q = q_out^(-1/3). [read] as eq. 1 of arXiv:2207.03151 | 0.200 to 0.480 | 0 | 0.500 | 0.842 | 0.745 |
| Vynatheya et al. 2022 | Y > 2.4 [(1 + q_out)/((1 + e_in)(1 - e_out)^(1/2))]^(2/5) [((1 - 0.2 e_in + e_out)/8)(cos i - 1) + 1], at i = pi. [read] eq. 4 of arXiv:2207.03151; their e-tilde set to e_in because its definition has no real value at i = pi | 0.256 to 0.791 | 0 | 0.500 | 0.824 | 0.732 |
| Routh-Gascheau | beta = 27 (m1 m2 + m2 m3 + m3 m1)/M^2 < 1. Derived in experiment 002 for the Lagrange orbit | beta from 1.69 to 9.00 | 0 | 0.500 | 0.474 | 0.590 |

Every criterion places the whole family on its unstable side, including the 16,739 linearly
stable orbits. This does not contradict them: they are statements about escape or exchange for
generic starting phases, and these orbits are phase-locked. As rankings they carry information
(AUC 0.80 to 0.89) but none locates the boundary (best threshold 0.81 at most, against 0.857
for a threshold on m1 alone). No symmetric mass combination is constant along either piece:
along piece B, m1 m2 + m1 + m2 ranges from 101 to 134; along piece A, m1 ranges from 7.1 to
10.2 (exploratory, see Limits).

## 5. The criterion and its score (question 5)

### The part that follows from the mechanism

    D = d( L |E|^(1/2) ) / d theta   at fixed masses;   index 1 is below +2  <=>  D > 0.

Size: one derivative of one scalar. Inputs: the orbit and two neighbours of its own family at
theta0 +- 2e-4, re-converged from the catalogue state by a corrector that uses only the
half-period map and finite differences in (x1, v1, v2, T). No fitted number; one sign bit.

For piece B the mechanism gives the kind of event but no functional of the orbit, so that part
of any criterion has to be fitted.

### P3

P3 = [D > 0] AND [Q(ln m1, ln m2) > 0], with Q a quadratic form (6 coefficients) fitted by
logistic regression to "index 2 above -2" on the training part. Full definition, including
what it does when other events occur: `p3_procedure.py`
(SHA-256 `d9052d9955c5a29e2004fba9bbf05dedf20b8682203073e5b4f1f7b73db96441`, with `common.py`
`44786a0f3c3962b1219182d3c0106a74aaa6b8c3877dc63e97b967a9cc6b5768`).

### Scores

Positive class: linearly stable. "Row error" is, per m2 row, the absolute difference between
the predicted and the true number of unstable cells times 0.1, i.e. the displacement of the
boundary in m1 (median / 95th percentile over rows). Error rates are given for three strata of
|margin|: below 1e-3 (1,315 orbits, 927 linearly stable), 1e-3 to 1e-2 (8,773; 7,136), at
least 1e-2 (25,807; 8,676). Source: `score_summary.json` key `scores`, and `p3_check.json`.

**Each of 6 m2 bands predicted from the other five** (edges 2.05, 5.05, 9.05, 14.05, 21.05;
35,895 test orbits):

| Predictor | Balanced accuracy | False stable | False unstable | Row error, median / p95 | Error rate by stratum |
|---|---|---|---|---|---|
| Majority class | 0.500 | 0 | 16,739 | 2.4 / 16.6 | 0.71 / 0.81 / 0.34 |
| Threshold on m1/m3 | 0.799 | 2,304 | 4,724 | 2.0 / 3.2 | 0.28 / 0.32 / 0.15 |
| Threshold on m2/m3 | 0.574 | 4,809 | 10,049 | 2.4 / 10.2 | 0.30 / 0.38 / 0.43 |
| Threshold on m1/(m2 + m3) | 0.659 | 5,970 | 6,189 | 2.4 / 8.2 | 0.30 / 0.34 / 0.34 |
| Threshold on m1/m2 | 0.651 | 6,280 | 6,193 | 2.4 / 8.7 | 0.30 / 0.34 / 0.35 |
| 5 nearest neighbours on (m1, m2) | 0.935 | 330 | 1,873 | 0.5 / 1.4 | 0.14 / 0.12 / 0.04 |
| Hill-type ratio, threshold refitted | 0.731 | 3,957 | 5,545 | 2.3 / 5.7 | 0.30 / 0.34 / 0.24 |
| Mardling-Aarseth ratio, threshold refitted | 0.646 | 6,473 | 6,185 | 2.4 / 9.0 | 0.30 / 0.34 / 0.36 |
| One quadratic form in (ln m1, ln m2) fitted to the verdict | 0.959 | 527 | 921 | 0.3 / 0.6 | 0.26 / 0.09 / 0.01 |
| Two quadratic forms in (ln m1, ln m2), one per index | 0.927 | 2,685 | 101 | 0.5 / 2.2 | 0.21 / 0.05 / 0.08 |
| Fold functional alone (no fit) | 0.940 | 2,310 | 0 | 0.3 / 1.5 | 0.004 / 0.005 / 0.088 |
| **P3** | **0.978** | 818 | 21 | 0.1 / 0.9 | 0.006 / 0.006 / 0.030 |
| P3 with Q in (e_in, e_out) | 0.962 | 180 | 1,102 | 0.3 / 0.9 | 0.002 / 0.099 / 0.016 |
| P3 with Q in (ln m2, rmin13/rmax23) (pair chosen on all data, see Limits) | 0.994 | 161 | 55 | 0.0 / 0.2 | 0.005 / 0.007 / 0.006 |

**Across the two pieces** (balanced accuracy; row error median):

| Predictor | Train m2 <= 11.3, test m2 > 11.3 (14,272 orbits) | Train m2 > 11.3, test m2 <= 11.3 (21,623 orbits) |
|---|---|---|
| 5 nearest neighbours | 0.701; 1.1 | 0.894; 2.0 |
| Threshold on m1/m3 | 0.551; 1.8 | 0.765; 4.3 |
| One quadratic form fitted to the verdict | 0.761; 1.5 | 0.694; 5.4 |
| Two quadratic forms, one per index | 0.869; 0.7 | 0.726; 3.7 |
| Fold functional alone | 0.892; 0.65 | 0.984; 0.3 |
| **P3** | **0.924; 0.3** | **0.9993; 0.0** |

**Other settings:** fitted and tested on all orbits, P3 0.9965 (one quadratic form for the
verdict 0.985; nearest neighbours 1.000, which is memorisation). Trained on 500 random orbits
(seed 32) and tested on the other 35,395: P3 0.994, one quadratic form for the verdict 0.985,
1 nearest neighbour 0.969, 5 nearest neighbours 0.956.

![fold and P3](fig_fold_and_p3.png)

Where P3 goes wrong under the band split: 752 of the 818 cells wrongly predicted linearly
stable are in the top band (m2 above 21) and 66 in the band below it; they lie along piece B,
where the quadratic form for index 2 is extrapolated, except 59 in a patch at m1 below 1.5
(right panel). The 21 cells wrongly predicted unstable are in the band 9.05 to 14.05. The fold
part contributes no error anywhere.

## Recommended frozen procedure P3 and what must be re-measured elsewhere

Procedure (the file `p3_procedure.py` is the definition):

1. For each orbit of the family, re-converge it with `common.correct` at its own theta0 and at
   theta0 +- 2e-4, same masses. Compute D by central difference.
2. On a declared training part with labels (a, b) from an independent labeller, form the three
   event indicators: an index above +2, an index below -2, complex indices.
3. Fit the sign bit so that [sigma D < 0] agrees best with "an index above +2". If the
   agreement on the training part is below 0.99, the family has +1 events that are not folds;
   then fit a quadratic form for that event too and say so.
4. For "below -2" and "complex", fit one quadratic form in (ln m1, ln m2) each (constant if the
   training part has one class).
5. Predict linearly stable where no event is predicted.

For the sealed family of 135,445 orbits (m1 in [0.8, 1.1], m2 in [0.7, 1.2], theta = 0):

| Ingredient | Carries over unchanged? |
|---|---|
| The code, the step 2e-4, the 0.99 rule, the form of Q, the logistic settings | Yes |
| The fold identity itself | Yes as mathematics, for orbits with the same reversing symmetry. The provenance note says that family uses the same collinear start with perpendicular velocities, so the symmetry should hold; convergence of the corrector there is **not verified** |
| The sign bit sigma | **No.** It differs between the two development families. Needs labelled orbits |
| Which events occur (+2, -2, complex), and whether all +1 events are folds | **No.** Unknown there. In the development family there were no complex indices and no +1 event that was not a fold; neither need hold |
| All coefficients of Q | **No.** Refit on the training part of that family |
| The share of the boundary that the fold part covers | **No.** Here 112 of 375 boundary rows. If the sealed boundary is mostly period doubling or complex, P3 reduces to fitted quadratic forms |
| Orbit-shape pairs such as (e_in, e_out) or rmin13/rmax23 | **No.** They assume a close pair. Not part of P3 |
| Neighbours at theta = +-2e-4 | Must be generated by continuation off the catalogue. This reads no stability column and builds no monodromy matrix, but it does differentiate the half-period map in 4 directions. The coordinator should decide whether that is admissible before the lock-box is opened, since step 1 determines the sign of (index - 2) for fold events by itself |

## Limits

- **The fold test is an identity, not an empirical law about these orbits.** Its agreement with
  labeller A (35,895 of 35,895) is a cross-check of two computations of the same thing. Under
  the red-team rules it must not be reported as predictive accuracy. What P3 predicts in the
  charter's sense is only the fitted part. The honest reading of the table is: "one of the two
  boundary pieces can be had from the family's own geometry; the other still needs labels".
- **No mechanism-derived formula for period doubling.** Piece B is 70% of the boundary rows.
- **One family with both verdicts.** Transfer was tested only inside it (bands, pieces) and,
  for the sign of D, on a one-class sample of `roadmap_case1`. Nothing here says how P3 does on
  a non-hierarchical family.
- **Choices made after seeing the data.** The pair (ln m2, rmin13/rmax23) was the best of 210
  pairs tried on all orbits; its 0.994 is optimistic and it is not part of P3. The band edges,
  the three variable pairs and the quadratic degree were fixed before the block-split scores
  were looked at, but after the maps of section 2. The statements about mass combinations in
  section 4 come from a list of 13 tried.
- **Labels.** Rung 0 of labeller A (double precision, two tolerances) for `roadmap_case2`;
  37 of 1,500 `roadmap_case1` labels are undecided at that rung and were left so.
- **Neighbour frequencies** are for one displacement direction and size, 72 orbits. The fast
  line sits systematically below the angle (by 2e-4 turns in the median, more near piece B);
  this shrinks with the displacement (checked at two orbits, not recorded in a file).
- **Period-doubled orbits:** found only in the class symmetric about the t = 0 syzygy;
  their stability and their extent were not computed.
- **Sources.** The classical fold statement, Euler's quintic and the quadrupole precession
  formulas are [MEM]. The fold statement and the quintic are supported by the computations
  above; the precession formulas are not checked. Mardling and Aarseth 2001 and Eggleton and Kiseleva 1995 were read only as quoted in
  arXiv:2207.03151. The source paper of the family (arXiv:2106.11010) was read on ar5iv for the
  description of the family; it gives no stability mechanism.
- **Access to the classification table.** `05_score.py` reads the development-tier table
  `load_roadmap_classification(2)` through `rfi.catalog._module`, because `rfi.catalog` has no
  public call for it.
- **Corrector.** An earlier version with a line search failed on 3,275 orbits; the version in
  `common.py` (plain Newton, relative tolerances, step 2e-4) converges on all 35,895 with
  residual at most 1e-11.
