# Experiment 111: rehearsal of the elliptic Lagrange family for set L of round 3

**Status: DEVELOPMENT PHASE (iteration round 3 of 4, before the freeze). Nothing here is frozen and
nothing here is a test result.** Written 25 and 26 December 2026 by a research agent for the
coordinator. Paths are relative to the campaign folder `investigations/rf-influence-v1`. Units:
G = 1.

## 1. Purpose

Round 3 will test a yes/no rule: "a cloud of neighbours at distance rho from a repeating planar
three-body orbit is regular over the measurement horizon exactly when the orbit is linearly stable
and rho <= rho_pred", with rho_pred computed from the orbit alone
(`results/106_refine_judge/frozen_candidates.md`). Sets A, D and C2 come from catalogue families
that the design of the rule has seen. Set L is meant to test the rule on a family that the design
has not been tuned on: the elliptic Lagrange solutions, which can be written in closed form.

This experiment answers four questions before the freeze:

1. Can the campaign's code (generator format, labeller, twist code, neighbour runner, label v2,
   candidate functions) handle this family at all?
2. Which part of the family should the test sample, and by which seeded rule?
3. Which ladder of distances brackets the measured radii, and what does a run cost?
4. Under which conditions must set L be declared uninformative?

It is a rehearsal of feasibility and of the ladder. It does not tune, repair or choose any
candidate.

## 2. Terms

- **Repeating orbit.** A three-body motion that returns exactly to its starting state after one
  period T.
- **Elliptic Lagrange solution.** Three masses at the corners of an equilateral triangle that
  rotates and pulses. Every body moves on a Kepler ellipse of eccentricity e about the common
  centre of mass, all with one period, so the motion repeats in the inertial frame.
- **beta.** The mass parameter 27 (m1 m2 + m2 m3 + m3 m1) / (m1 + m2 + m3)^2. Together with e it
  decides linear stability of the family. **q** = m3 / m2 is the ratio of the two small masses.
- **Linearly stable.** Verdict "stable" of labeller A (`src/rfi/labels.py`): small displacements
  in the plane do not grow exponentially, to lowest order. **Margin**: by how much.
- **Stability angles (omega_1 <= omega_2).** The two rhythms at which a slightly displaced
  neighbour circles the orbit, in turns per period, stored in (0, 1/2) by
  `rfi.normal_form.analyse`. The **slow angle** is omega_1. **Krein sign**: +1 or -1 per angle.
- **Twist (tau, tau_hat).** How the two rhythms change as the displacement grows; tau_hat = tau x U
  with U = T |H| (period times size of the energy). **Twist status "ok"**: the frozen thresholds of
  `rfi.normal_form.apply_thresholds` are met.
- **Line of order n.** A whole-number combination k1 omega_1 + k2 omega_2 = whole number with
  |k1| + |k2| = n.
- **Neighbour, rung, ladder.** A neighbour is a motion started at distance rho from the orbit in
  the scale-free norm of `src/rfi/neighbourhood.py` (displacements weighted by mass share and
  divided by the orbit's mass-weighted size **ell** and speed **u**). A rung is one distance, the
  ladder the list of rungs.
- **Level shift.** After drawing a displacement, the sampler moves the neighbour onto the exact
  energy and angular-momentum level of the orbit. The level shift is the size of that correction
  divided by rho (field `level_shift` of a neighbour record). A draw is isotropic only when it is
  small.
- **Regular and near (label v2).** Candidate "c" of `experiments/100_label_repair/label_v2.py`,
  unchanged: the neighbour reaches the horizon without escape, close approach or step limit, its
  energy error is at most 1e-9, its MEGNO (a chaos indicator) is at most 3, and its excursion is
  at most 3 times the excursion of the linearised motion of the same displacement.
- **rho_50.** The distance at which the share of regular-and-near neighbours falls through 1/2,
  going up the ladder, interpolated in log rho (`rfi.neighbourhood.regular_radius`). Code 0: inside
  the ladder; code -1: below it; code +1: above it.
- **Fall of a share curve.** The rungs between the last one with share at least 0.9 and the
  nearest later one with share at most 0.1.
- **P, C1.** P = `rho_geo`, the primary candidate; C1 = `rho_S2`, the registered comparator
  (`experiments/106_refine_judge/candidates.py`). **x** = log10(measured rho_50 / predicted radius);
  x < 0 means the prediction is too generous.
- **In scope.** The scope condition of round 3, from the orbit alone: linearly stable, twist status
  "ok", not exactly on a line of order <= 4, both stability angles at least 0.003 away from 0 and
  from 1/2, and at least 20 turns of the slow angle within the horizon (N x omega_1 >= 20).
- **Grid point, pilot orbit, test candidate.** Three disjoint kinds of family member: points of a
  regular grid (section 5), the 8 members of `pilot_list()` (section 7), the 480 members of
  `test_list()` (section 6).

## 3. What was read and what was not

Read or computed:

- Closed-form members of the family built by `lagrange_family.py`: 912 grid points and 8 pilot
  orbits. On grid points: labeller, twist, orbit scales, scope, the number of circuits, and draws
  of neighbours without any run. On pilot orbits: the same, plus every candidate radius, plus
  neighbour runs.
- `data/benchmarks/generators.py`, function `lagrange_essential_matrix` (the 4 x 4 linear system of
  the family as printed in Hu, Long and Sun 2014, eq. 2.19, written by an earlier agent), as a
  reference for the stability angles; `data/benchmarks/PROVENANCE.md` section 1 for the published
  stability chart and its table D2 of border values.
- The frozen code of the campaign, imported and called unchanged (`l_lib.py` lists it), and the
  development code of round 3: label v2, `g01_cmodes.py`, `g06_primitive.py`, `candidates.py`.
- Two development orbits (one orbit each of the replication sets R3 and R4, stored rows of
  `results/090_replication/*/prep.jsonl`) and their rows of
  `results/106_refine_judge/predictions.csv`, in one test of the wiring of the predictions.

Not read, not done:

- **Nothing was computed on a test candidate** beyond its parameters, masses and starting state.
  `l_lib.guard_not_test` refuses test ids in every function that computes; a test checks that no
  result file names one.
- No catalogue was loaded. `RFI_UNSEAL_LOCKBOX` was never set. No file under `data/*/sealed/` was
  opened. The candidate lists A and D of experiment 102 were not opened. No frozen file was edited.
- **No paper was opened in this experiment.** Danby 1964, Roberts 2002 and Martinez, Sama and Simo
  2006 are named in the task; what this README says about the literature comes from the campaign's
  own notes in `data/benchmarks/PROVENANCE.md` (which record what earlier agents read: Hu, Long and
  Sun 2014 in full text, a preprint of Martinez, Sama and Simo) and is checked here only
  numerically.

**Earlier contact of the campaign with Lagrange solutions (the coordinator should weigh this when
calling the family "never seen").** The rule's design (experiments 101 to 106) used the 441
development orbits only; none is a Lagrange solution. But: (a) experiment 050 calibrated the
thresholds of the outcome label (MEGNO at most 3, energy error) partly on a *circular* Lagrange
orbit with beta = 0.29 at rho <= 1e-3 and measured its share curve up to rho = 0.1
(`experiments/050_o3_dev/README.md`); (b) experiment 002 derived Routh's criterion for the circular
case; (c) label audits used the ten benchmark Lagrange records, five of them elliptic
(`experiments/011_labeller_b/README.md`). No twist, no candidate radius and no neighbour run of an
*elliptic* Lagrange orbit existed before this experiment.

## 4. Step 1: the generator and its checks

`lagrange_family.py` builds a member from (beta, q, e): total mass 1, semi-major axis of the
triangle's side 1, so T = 2 pi for every member; start at pericentre; centre of mass at rest at the
origin; relative rotation 0. The record has the campaign format and is accepted by the frozen
`slim_rec`, `label_work`, `prep_work` and by `rfi.neighbourhood.prepare_orbit`. `l_lib.prepare`
calls the frozen workers in the order of `experiments/090_replication/prepare_sets.py`
(label of the record, then preparation with S_bin = [margin > 0]).

Checks on all 912 grid points (`results/111_lagrange_rehearsal/grid_summary.json`, key
`checks_all_points`) and on the 8 pilot orbits (`pilot_summary.json`):

| Check | Result |
|---|---|
| Return error after one period (integration, tolerance 1e-18) | median 9.3e-15, largest 1.6e-13 (912 grid points); largest 1.7e-14 (pilot). No refinement was attempted for any point |
| Integrated state against the closed form (Kepler's equation) at five other times | largest difference 1.7e-14 (8 pilot orbits, `pilot_predictions.json`) |
| Energy against -(m1 m2 + m2 m3 + m3 m1) / 2 | relative error at most 3.1e-15 |
| Angular momentum against its closed form | relative error at most 5.6e-16 (grid); at most 2.2e-16 (pilot, corrected value, see below) |
| Labeller verdict against the reference 4 x 4 system | equal for 912 of 912 (322 linearly stable, 590 linearly unstable, 0 undecided) |
| Stability angles against the reference 4 x 4 system | median difference 4.4e-12, largest 1.1e-9 (290 linearly stable points with e >= 1e-3) |
| Stability angles against the circular formula w^2 = (1 +- sqrt(1 - beta)) / 2 | difference = 3.60 e^2 for e from 1e-6 to 0.01 (largest of 8 points per e; `i_small_e`), as expected for a correction of second order in e |

For the 7 linearly stable pilot orbits the labeller decides by margin (margins 0.0067 to 0.40,
errors below 1e-11), the twist status is "ok", the Krein signs are (-1, -1) for six and (-1, +1)
for the one in the second window (`pilot_predictions.json`).

**An error of mine, kept visible.** The angular-momentum check of `l03_pilot_prepare.py` read the
wrong component of `rfi.dynamics.angular_momentum` (it returns (0, 0, L_z)). The stored
`pilot_predictions.json` and `pilot_prep.jsonl` therefore hold the wrong value 1.0 in the one field
`generator_checks.angular_momentum_rel_err`. I did not rewrite those files, because the
predictions file was hashed before the neighbour runs. The code is corrected, and the corrected
values (at most 2.2e-16) are in `pilot_summary.json`, key `angular_momentum_rel_err_corrected`. No
prediction depends on that field.

## 5. Step 2: five technical questions, answered on a coarse grid

Script `l02_grid.py`; results `grid.jsonl`, `grid_summary.json`. Two grids: 792 region points (cell
centres of a 24 x 11 x 3 partition of beta in [0.08, 1.25], e in [0.05, 0.60], log10 q in
[-1.5, 0]) and a scan of 120 points at 15 eccentricities from 1e-6 to 0.15. No neighbour was run.

**(i) From which e upward is the family usable? Three different limits.**

| Property | Result | Limit on e |
|---|---|---|
| Labeller decided | "linearly stable" for 8 of 8 scan points at every e from 1e-6 upward, equal to the reference system | none |
| Twist code | fails for e <= 3e-4 (error "section is not transverse to the symmetry directions", 8 of 8); mixed between 1e-3 and 0.01; status "ok" for 8 of 8 from e = 0.02, where the relative error estimate of tau is 8.8e-4, close to the frozen threshold 1e-3; 1.9e-4 at 0.03; 4.8e-5 at 0.05 | e >= 0.02, with little room; e >= 0.05 with room |
| Number of circuits K | mismatch of the state at T / K is about 3.4 e (0.0034 at e = 1e-3), so the 1e-4 threshold of `g06_primitive.py` would call a record with e below about 3e-5 several circuits | e >> 3e-5 |
| Sampler (level shift) | the normal space has dimension 4 at every e of the scan, but the level shift grows like rho / e: median at rho = 0.01 of 0.19 (e = 0.02), 0.11 (0.05), 0.082 (0.075), 0.057 (0.10), 0.052 (0.125), 0.031 (0.15) (largest of the 8 scan points). In the region grid: median 0.049 and largest 0.081 in the row e = 0.075; median 0.027 and largest 0.048 in the row e = 0.125 (72 points each). The campaign recorded at most 0.05 at rho = 0.01 for its catalogue orbits (`experiments/050_o3_dev/README.md`) | **e >= 0.10** |

I set the lower limit of the region to **e = 0.10**. It is a judgement: the small scan alone
(8 draws per point) would put it at 0.15, the region grid at about 0.10.

**(ii) Single circuits?** Yes. K = 1 for 204 of 204 in-scope region points; the smallest mismatch
at T / K, K = 2 to 6, is 0.28 against the threshold 1e-4 (0.48 for e >= 0.10).

**(iii) Where do the stability angles lie?** In-scope region points with e >= 0.10 (159 of 720;
`grid_summary.json`, key `region_e_0p10_to_0p60`):

- slow angle omega_1: 0.013 to 0.30, median 0.033. That is 26 to 595 turns in 2,000 periods,
  median 67; **75 % of these points make fewer than 100 turns**. For small beta, omega_1 is about
  beta / 8, so the 20-turn condition is what sets the lower limit beta = 0.08;
- 1/2 - omega_2: 0.0054 to 0.33, median 0.18 (the border of period doubling is omega_2 = 1/2);
- distance to the nearest line of order <= 4: 1.7e-4 to 0.066, median 0.020; 6 of 159 below 1e-3.
  The nearest line is omega_1 = 0 itself (order 1) for 99 of 159;
- **share in scope at 2,000 periods: 159 of 720 = 22.1 %** (25.8 % with e from 0.05). Every
  linearly stable region point is in scope (0 lost to the twist status, to the 0.003 margins, to
  the 20 turns or to a line). 561 of 720 = 77.9 % are linearly unstable.

**(iv) Twist.** Status "ok" for 159 of 159; relative error of tau at most 1.2e-5. |det tau_hat|
ranges from 0.038 to 2.3e9 (median 69) and **changes sign inside the region** (35 positive, 124
negative), so a surface det tau = 0 crosses it; the ratio of the two eigenvalues of tau goes down
to 1e-5. The largest entry of tau_hat ranges from 0.58 to 1.1e5. For comparison, the development
sets have medians of that entry between 4.6 (pilot 1) and 3.4e6 (R2b)
(`results/104_dev_master/dev_orbits.parquet`).

**(v) Cost.** Preparation 0.14 to 1.0 CPU seconds per orbit, 18 to 42 integration steps per
period, 32 samples per period for every point. Neighbour runs: section 7.

## 6. Step 3: the region and the two lists

Region (`lagrange_family.REGION`): **beta uniform in [0.08, 1.25], log10 q uniform in [-1.5, 0]
(q from 0.032 to 1), e uniform in [0.10, 0.60]**. Masses: m1 from 0.95 to 0.997; the smallest
mass is 2e-4 to 0.014 on the in-scope grid points. Reasons: beta >= 0.08 from the 20-turn condition; beta <= 1.25 covers
the main linearly stable window (beta below 0.61 at e = 0.10, falling to 0.10 at e = 0.60), the
thin second window below the border where the two pairs of multipliers meet (beta about 0.90 to
1.02 at e = 0.10, closing near e = 0.31), and linearly unstable members beyond both
(`data/benchmarks/PROVENANCE.md`, table D2); e >= 0.10 from question (i); e <= 0.60 because the
linearly stable, in-scope window shrinks to beta below about 0.10 there.

One stream `numpy.random.default_rng(20261230)` gives all draws. Draws 0 to 479 are
`test_list()` (ids `lag111-T000` to `T479`, in draw order). Draws 480 to 20,479 are a pool from
which `pilot_list()` takes, for each of 8 targets written in the code, the nearest draw (ids
`lag111-P0` to `P7`). The index ranges do not overlap. Smallest distance in the unit box between a
test candidate and a pilot orbit: 0.042; between a test candidate and a region grid point: 0.0050
(`lagrange_family.check_disjoint`, printed by `l02_grid.py`).

For the freeze: the SHA-256 of the 480 x 3 array `test_params()` (float64, C order, columns beta,
q, e) is `cd75e115d7171a6b3265cbfbfb1905cb40822289f4a22985c9983ee84263edf6`; `lagrange_family.py` itself must enter the manifest of
round 3, because the list is defined by its code.

Expected yield of the 480 candidates, from the grid shares: about 106 in scope (binomial standard
deviation 9) and about 374 linearly unstable. The frozen pipeline, walking the list in draw order,
should reach 64 in-scope orbits after about 290 candidates and 16 linearly unstable ones after
about 21.

## 7. Step 4: the pilot (8 orbits, now seen)

**The 8 pilot orbits have been measured. They are excluded from any test, and nothing in a
candidate may be changed because of them.** Order of operations, as rehearsed: predictions written
and hashed (`pilot_predictions.json`, SHA-256 `d3ed2c17...684b70ab`, 25 December 2026 23:53:58
GMT), neighbour runs started 23:54:54 (`pilot_run.json`); the runner refuses to start if the hash
differs.

Runs: 17 rungs in quarter decades from 1e-4 to 1, 16 neighbours per rung, 2,000 periods, frozen
worker and frozen run settings, label v2: 2,176 runs (898 reached 2,000 periods, 859 ended in a
close approach, 419 in an escape; no error). Tables: `results/111_lagrange_rehearsal/pilot_tables.md`.

| Orbit | beta | q | e | Verdict | Turns of the slow angle | rho_50 | P = rho_geo | x(P) | C1 = rho_S2 | x(C1) |
|---|---|---|---|---|---|---|---|---|---|---|
| P0 | 0.146 | 0.104 | 0.125 | linearly stable | 38 | 0.0042 | 0.0303 | -0.86 | 0.0305 | -0.86 |
| P1 | 0.298 | 0.522 | 0.113 | linearly stable | 83 | 0.0144 | 0.0432 | -0.48 | 0.0350 | -0.39 |
| P2 | 0.488 | 0.097 | 0.117 | linearly stable | 147 | 0.0048 | 0.0121 | -0.40 | 0.0070 | -0.16 |
| P3 | 0.180 | 0.496 | 0.314 | linearly stable | 47 | 0.0063 | 0.0308 | -0.69 | 0.0241 | -0.58 |
| P4 | 0.318 | 0.049 | 0.257 | linearly stable | 87 | 0.0020 | 0.0027 | -0.12 | 0.0015 | +0.13 |
| P5 | 0.103 | 0.299 | 0.453 | linearly stable | 26 | 0.0035 | 0.0387 | -1.05 | 0.0252 | -0.86 |
| P6 | 0.983 | 0.303 | 0.116 | linearly stable (second window) | 463 | 0.00091 | 0.0016 | -0.25 | 0.0012 | -0.12 |
| P7 | 1.141 | 0.278 | 0.111 | linearly unstable (largest multiplier 2.2 per period) | - | below the ladder: share 0.00 at every rung up to 0.316 | "not regular" | - | "not regular" | - |

What the pilot shows about the rule, as numbers and without any proposal (source
`pilot_summary.json`):

- **Both candidates are too generous on these 7 orbits.** x(P): median -0.48 (a factor 3.0),
  range -1.05 to -0.12; 2 of 7 within a factor 2. x(C1): median -0.39 (a factor 2.4), range -0.86
  to +0.13; 3 of 7 within a factor 2. rho_cov x 0.637: median -0.29, 4 of 7 within a factor 2.
  P with no fraction: median -0.49.
- On the 28 pairs (orbit, rung) within half a decade of the measured radius, the rule is right for
  0.61 of them with P and with C1, against 0.79 for one radius (0.0042) fitted to these same pairs.
  Descriptive only: 7 orbits, 16 neighbours per rung.
- x is the more negative the fewer turns the slow angle makes (rank correlation 0.89 for P and
  for C1 over 7 orbits; descriptive).
- The measured radii span 1.2 decades (9.1e-4 to 0.0144; standard deviation of log10 0.38).
- The condition "near" plays no part: rho_50 without it is identical for 7 of 7, and 0 of 1,456
  neighbour runs of the 7 orbits at rungs up to 0.1 are "regular but not near". Of the 665 that
  are not regular, 503 end in a close approach (494 of them between the two small bodies), 126 in
  an escape, 36 are chaotic by MEGNO.
- **Horizon** (`l06_pilot_horizon.py`, `pilot_horizon.json`): the same neighbours of the 7 orbits
  followed for 8,000 periods (9 rungs, 1,008 runs). The labels at 2,000 periods reproduce the
  2,000-period runs for 1,008 of 1,008. rho_50 at 8,000 against 2,000 periods: median -0.01
  decades, largest change -0.04. At 1,000 against 2,000 periods the largest change is +0.08
  decades (P3). The radii have settled at 2,000 periods on these orbits.

**Ladder.** Every share is 1.00 at 1e-4 for the 7 linearly stable orbits. The falls are 0.75 to
1.25 decades wide. Quarter decades leave 2 to 4 rungs strictly inside each fall; half decades
leave 1 for four of the seven (`pilot_summary.json`, key `candidate_ladders`). Above 0.1 nothing is
learnt: shares are at most 0.06 at 0.0562 for all 7, and from 0.178 upward 0 to 3 of 16
neighbours per rung are labelled regular and near without any pattern.

**Cost** (`pilot_summary.json`, key `cost`): a neighbour that reaches 2,000 periods costs 0.70 CPU
seconds on average (95 % point 1.01, largest 5.3); the linear excursion of label v2 adds 0.075 s
per neighbour; preparation 0.23 s and predictions 0.34 s per orbit. All 2,176 pilot runs: 0.20 CPU
hours, 222 s of wall time on 4 workers. The 8,000-period check: 0.37 CPU hours, 442 s.

## 8. Recommendations for set L

1. **Region and lists:** as in section 6, unchanged; `test_list()` in draw order; the 64 earliest
   candidates that are linearly stable and in scope, plus the 16 earliest that are linearly
   unstable.
2. **Ladder: 17 rungs in quarter decades from 1e-5 to 0.1** (1e-5, 1.78e-5, 3.16e-5, 5.62e-5,
   1e-4, ..., 0.0562, 0.1). The top is 0.85 decades above the largest pilot radius; the bottom is 2
   decades below the smallest, because test orbits closer to a linear stability border than the
   pilot's are expected to have smaller radii. The four rungs below 1e-4 were not piloted (share
   1.00 at 1e-4 for 7 of 7).
3. **32 neighbours per rung, 2,000 periods**, as for sets A and D. 64 per rung would be
   affordable and would halve the sampling variance of each share.
4. **Expected count of in-scope orbits:** about 106 among the 480 candidates; 64 are asked for.
5. **CPU hours for 64 + 16 orbits** (43,520 neighbour runs): about 4.0 from the pilot means, plus
   0.9 for the linear excursions, plus minutes for preparing about 290 candidates: **about 5 CPU
   hours**. Upper estimate if every neighbour ran its 2,000 periods at the 95 % cost: 12.2 + 0.9 =
   about 13 CPU hours.
6. **Declare set L uninformative for the size statistics when any of these holds:**
   - fewer than 30 in-scope orbits have rho_50 inside the ladder (code 0);
   - fewer than 48 in-scope orbits are found among the 480 candidates (expected 106);
   - the 16 % to 84 % range of log10 rho_50 over the in-scope orbits is below 0.5 decades, because
     then one radius for every orbit (C0) cannot be told from a rule that ranks (pilot: 0.53
     decades over 7 orbits, so this is a live risk);
   - for more than a quarter of the in-scope orbits the median level shift at the rung nearest to
     rho_50 exceeds 0.1 (pilot: largest 0.075, orbit P1); report those orbits apart in any case.
7. **The 16 linearly unstable orbits cannot test the rule near the border.** All 561 linearly
   unstable grid points have a largest multiplier of at least 1.14 per period (median 4.5). The
   prediction "not regular at any rung" will be right for trivial reasons; these orbits only show
   that the pipeline handles them.

How this family differs from the catalogue families, for the reader of the result:

- **Masses.** One body holds 95 % to 99.7 % of the mass; the smallest mass is 2e-4 to 0.014. In
  every development set m3 = 1 and the mass ratios stay within 1 : 40
  (`dev_orbits.parquet`). The scale-free norm weights displacements by mass share, so at norm rho
  the lightest body can be displaced by up to rho x sqrt((m2 + m3) / m3) triangle sides, which is
  5.7 rho at q = 0.032.
- **Size.** ell is 0.063 to 0.20 while the triangle's side is of order 1, because ell is the
  mass-weighted size and the heavy body sits near the centre of mass. The statement "rho = 1 is
  roughly the orbit's own size" does not hold here. The excursion of the linearised motion,
  measured as the label measures it, is 220 to 490 times rho at the rung nearest to rho_50.
- **How neighbours are lost.** Mostly by a close approach of the two small bodies, not by the
  chaos indicator.
- **Slow angle.** Three quarters of the in-scope region has fewer than 100 turns of the slow
  angle in 2,000 periods, and the nearest line of order <= 4 is usually omega_1 = 0 itself. Yet
  the measured radii did not move between 2,000 and 8,000 periods.
- **Nearness to a relative equilibrium.** At e = 0 the orbit is a relative equilibrium, where the
  campaign's sampler and twist code are not defined. For small e the level shift grows like
  rho / e; the limit e >= 0.10 keeps it at the level of the catalogue orbits at rho = 0.01, and it
  reaches 0.13 (median of the pilot) at rho = 0.1.
- **Two parameters decide the linear part.** Linear stability and both stability angles depend on
  (beta, e) only; the twist and the mode projections also depend on q.

## 9. Limits, and the weakest points of this work

- **The pilot is 7 linearly stable orbits with 16 neighbours per rung.** A radius is known to
  about a quarter decade. The numbers of section 7 describe these 7 orbits and are not an estimate
  for the family.
- **The targets of the pilot were placed by hand** from the stability chart, after the grid had
  been run and before any neighbour run. They are not a random sample of the region.
- **The lower limit e = 0.10 is a judgement** between two readings of the level shift (section 5).
- **The grid reveals the family.** The family has three parameters and is smooth, so the grid
  (spacing 0.049 in beta, 0.05 in e, half a decade in q) fixes the linear stability, angles and
  twist of any test candidate to within interpolation. Nothing was computed on a candidate, but
  the test of set L is prospective only in the measured radii, not in the inputs of the rule. The
  frozen preparation stores the round-1 scores of each grid point (among them the twist reach S2);
  no candidate radius, which needs the mode projections, was computed on a grid point.
- **The four lowest rungs of the recommended ladder were not piloted.**
- **a L^b and the dense-design reading of P were not computed** for the pilot orbits (a L^b needs
  the 512-draw quantity L of experiment 104).
- **The literature was not opened** (section 3). The stability chart rests on the campaign's own
  numerical table and on this grid.
- **The earlier contact listed in section 3** qualifies the word "unseen" for this family.
- `l_lib.predict` reproduces the judge's stored values for one orbit each of R3 (K = 3) and R4
  (K = 1) to 1e-6; it calls the same development functions the judge named, so this checks the
  wiring, not the functions.

## 10. How to run

From the campaign folder. `-B` keeps Python from writing bytecode folders. At most 4 worker
processes.

| Step | Command | Run time (Apple M4 Pro) |
|---|---|---|
| Lists (parameters only) | `.env/bin/python -B experiments/111_lagrange_rehearsal/lagrange_family.py` | 1 s |
| Grid | `nice -n 5 .env/bin/python -B experiments/111_lagrange_rehearsal/l02_grid.py --workers 4` | 27 s wall, 102 CPU s |
| Pilot preparation and predictions | `.env/bin/python -B experiments/111_lagrange_rehearsal/l03_pilot_prepare.py` | 5 s (refuses once neighbour results exist) |
| Pilot neighbour runs | `nice -n 5 .env/bin/python -B experiments/111_lagrange_rehearsal/l04_pilot_neighbours.py --workers 4` | 222 s wall, 0.24 CPU hours with the linear excursions |
| Pilot analysis | `.env/bin/python -B experiments/111_lagrange_rehearsal/l05_pilot_analyse.py` | 3 s |
| Horizon check | `nice -n 5 .env/bin/python -B experiments/111_lagrange_rehearsal/l06_pilot_horizon.py --workers 4` | 442 s wall, 0.37 CPU hours |
| Tests (15 pass) | `.env/bin/python -B -m pytest experiments/111_lagrange_rehearsal/test_lagrange.py -q` | 2 s |

The grid and the neighbour runs are resumable (finished lines are skipped). A different build of
heyoka or NumPy can change single neighbour runs (`REPLICATION.md` section 1).

## 11. Files

`experiments/111_lagrange_rehearsal/`

| File | Content |
|---|---|
| `lagrange_family.py` | closed-form generator, region, `pilot_list()`, `test_list()`, `check_disjoint` |
| `l_lib.py` | guards, frozen imports, `prepare`, `scope_of`, `predict`, label v2 helpers |
| `l02_grid.py` | the two grids and their summary |
| `l03_pilot_prepare.py`, `l04_pilot_neighbours.py`, `l05_pilot_analyse.py`, `l06_pilot_horizon.py` | the pilot |
| `test_lagrange.py` | 15 tests |

`results/111_lagrange_rehearsal/`

| File | Content |
|---|---|
| `grid.jsonl`, `grid_summary.json` | one line per grid point; answers to questions (i) to (iv) |
| `pilot_prep.jsonl` | frozen preparation rows of the 8 pilot orbits |
| `pilot_predictions.json`, `pilot_predictions.sha256` | scope and candidate radii, hashed before the neighbour runs |
| `pilot_neighbours.jsonl`, `pilot_run.json` | 2,176 neighbour records with their linear excursions; run record |
| `pilot_summary.json`, `pilot_orbits.csv`, `pilot_share_curves.csv`, `pilot_tables.md` | share curves, radii, x, candidate ladders, cost |
| `pilot_horizon_neighbours.jsonl`, `pilot_horizon.json` | the 8,000-period check |
