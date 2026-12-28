# Experiment 113: a Lagrange development set, and why the candidate radii are too generous there

**Status: DEVELOPMENT PHASE (iteration round 3 of 4, before the freeze), exploratory. Nothing here
is frozen and nothing here is a test result.** Every choice in this experiment was made with the
development outcomes in view. Written 26 December 2026 by a research agent for the coordinator.
Paths are relative to the campaign folder `investigations/rf-influence-v1`. Units: G = 1.
Results folder: `results/113_lagrange_dev/`.

## 1. Purpose

Round 3 will test a yes/no rule: "the neighbours of a repeating planar three-body orbit at distance
rho are regular over the horizon exactly when the orbit is linearly stable and rho <= rho_pred",
with rho_pred computed from the orbit alone. On a pilot of 7 linearly stable elliptic Lagrange
orbits (experiment 111) the candidates were too generous. The coordinator proposed that in this
family the neighbours are lost when the excursion of their linearised motion reaches about the
size of the orbit, before any resonance line is reached, and proposed the form
rho_pred = min(rho_geo, c_e / L).

This experiment (a) builds a Lagrange development set that is disjoint from the test list,
(b) measures it as the pilot was measured, (c) tests the proposal against four rivals, and
(d) tunes one repair on half of the set, scores it on the other half and on the pilot, and applies
it unchanged to the five catalogue development sets.

## 2. Result in brief

1. **The comparison behind the proposal mixed two quantities.** The column `L` of the master
   table (experiments 101 and 104) is a ratio: largest linearised shape excursion over the horizon
   divided by the largest in the opening period. The pilot's 220 to 490 is the linearised excursion
   per unit displacement. With `L` computed for the Lagrange orbits as experiment 101 defines it,
   rho_50 x L has a median of 0.0058 (largest 0.028), the same as in the catalogue sets (medians
   0.0003 to 0.14). With one definition for every set (E_lin, section 3), the contrast is real but
   smaller than stated: rho_50 x E_lin has a median of 1.35 on the Lagrange set against 0.027 to
   0.55 on the catalogue sets, whose largest values are 0.94 (opened family), 0.96 (R2b) and 0.82
   (R3) (`repair.md` section 3).
2. **As a law, "rho_50 x excursion = constant" fails on this family.** Over 55 linearly stable
   orbits, log10(rho_50 x E_lin) has a standard deviation of 0.52, against 0.32 for
   x(rho_geo) and 0.61 for a single radius; it is 0.54 on the 45 orbits where rho_geo does not
   bind. The product falls with the mass parameter beta (median 5.1 for beta below 0.12, 0.95 to
   1.8 in the bands from 0.12 to 0.62, 0.20 in the second window near beta = 1).
3. **As a cap on the resonance radius it works, out of sample inside the family.**
   min(rho_geo, c_e / E_lin) with c_e = 1.585 tuned on 24 orbits: on the other 24 the share of
   near pairs right rises from 0.70 to 0.82 and the median of x from -0.31 to -0.04; on the 7
   pilot orbits from 0.61 to 0.93. Over 500 other splits c_e has a median of 1.48 (95 % of splits
   1.05 to 1.81) and the gain is positive in every split. The value from a principled argument,
   c_e = 1, is too strict (median x +0.16, near pairs right 0.74 on the scoring half).
4. **The cap changes nothing on the five catalogue development sets**: it binds on 0 of 307 orbits
   for c_e = 1, 1.585 and 2 (largest rho_geo x E_lin there: 0.90, in R3). This is a check that it
   does no harm, not a test of the cap.
5. **Rivals.** Raising the order cap of the resonance lines moves the median of x to zero at
   order 8 but leaves the spread (0.37 to 0.44) and worsens every catalogue set. The horizon plays
   no part (largest change of rho_50 between 2,000 and 8,000 periods: -0.026 decades). The twist
   is computed accurately, yet the normal form is used far outside the range where its leading
   terms dominate: the neglected terms at the predicted radius are about 100 times the leading
   ones on this family and 0.6 to 2.3 times on the catalogue sets.
6. **What ends the lost neighbours.** The libration of the two smaller bodies about the triangular
   configuration grows until they change to the other triangular side (the angle between them, seen
   from the largest body, passes 180 degrees: 74 % of the lost neighbours near rho_50), followed by
   a close approach of the two smaller bodies (58 %) or an escape (12 %). A further 17 % end in a
   close approach of the two smaller bodies with no such passage. 7 % reach 2,000 periods and are
   chaotic by the indicator. The unbroken run of surviving motions ends at a swing of that angle
   of 17 degrees (median), when the libration rhythm has changed by 0.9 % (median): far from any
   resonance line of order 4 or less that the linear change of the rhythm with action could reach.
7. **Known defect of the repair.** For beta between 0.08 and 0.12 (12 of 55 orbits) the repaired
   radius is too strict (median x +0.51; 7 orbits by more than a factor 3). A limit stated on the
   libration angle or on the relative change of a pair distance removes that trend inside the
   family but worsens the catalogue sets, so it does not transfer.

## 3. Terms

- **Repeating orbit, neighbour, rung, ladder, rho.** As in
  `results/106_refine_judge/frozen_candidates.md` section 1. rho is the distance of a neighbour
  from the orbit in the scale-free norm of `src/rfi/neighbourhood.py`.
- **Elliptic Lagrange orbit; beta, q, e.** Three masses at the corners of a rotating, pulsing
  equilateral triangle. beta = 27 (m1 m2 + m2 m3 + m3 m1) / (m1 + m2 + m3)^2 (with e it decides
  linear stability), q = m3 / m2, e the eccentricity (`experiments/111_lagrange_rehearsal`).
- **Linearly stable.** Verdict "stable" of labeller A (`src/rfi/labels.py`) for displacements in
  the plane. The tables store the labeller's own words `stable` and `unstable` in the column
  `verdict`.
- **Regular and near (label v2).** Candidate "c" of `experiments/100_label_repair/label_v2.py`,
  unchanged. **Lost**: any other label.
- **rho_50, code.** The distance at which the share of regular-and-near neighbours falls through
  1/2 going up the ladder, interpolated in log rho; code 0 when it lies inside the ladder.
- **x.** log10(measured rho_50 / predicted radius). x < 0: the prediction is too generous.
  **Half width**: half of the 16 % to 84 % range of x. **Near pair**: an (orbit, rung) pair
  within half a decade of the measured rho_50; the rule is right for it when
  [rung <= predicted] equals [share at the rung >= 1/2].
- **rho_geo, rho_S2, rho_cov x 0.637, rho_self.** The candidate radii of
  `frozen_candidates.md`; rho_geo is the primary.
- **Stability angles omega_1 <= omega_2, Krein signs, twist tau, U, kappa_exact, mode
  projections c_j(phi).** As in `frozen_candidates.md` section 1. On this family omega_2 is the
  rhythm of the libration of the two smaller bodies (mode 2), and omega_1 belongs to the mode
  whose rhythm is close to one turn per period (mode 1).
- **Linearised motion; to first order.** The motion of a displacement under the linear part of
  the equations about the orbit. "First-order" below always means "linear in the displacement".
- **Mode amplitudes |z_1|, |z_2|.** A displacement d at phase phi has
  z_j = d^T Jhat Phi(phi) v_j (experiment 101, section 3.1); for the seeded draw of a neighbour,
  d = rho B(phi) xi.
- **A(|z_1|, |z_2|).** The largest value that a linear functional of the linearised motion can
  reach over all times: 2 max over the phase of (|z_1| h_1 + |z_2| h_2), h_j = |f Phi v_j|
  (`d_linear.py`). Functionals: **shape** (the shape excursion of experiments 084, 101 and 104, in
  units of ell, the part along the reference shape curve removed), **theta** (the angle at the
  largest body between the two smaller ones; 60 degrees on the orbit), **rel** (relative change of
  a pair distance).
- **E_lin, Theta_lin, D_lin.** The value of A per unit rho that half of the fixed cloud of rays of
  rho_geo reaches (128 directions, every second of the 2,048 phases, phase weights), for the
  shape, the angle theta (radians) and the pair distance that changes most. E_lin is the
  "linearised excursion per unit displacement" of the coordinator's proposal, defined from the
  orbit alone and free of the horizon. It agrees with the excursion that label v2 stores: stored
  value / A_shape between 0.95 and 1.3 on a pilot orbit (test), median of rho_50 x Q 1.29 against
  1.35 (`diagnosis.md` section a).
- **ell, r_max.** Mass-weighted size of the orbit and its largest pair distance
  (`rfi.neighbourhood.prepare_orbit`).
- **L of experiment 101.** Median over 512 draws of (largest first-order shape excursion up to the
  horizon) / (largest in the opening period): a growth ratio, not an excursion per unit
  displacement.
- **eps2, eps3.** h2_max sqrt(kappa_exact) rho and h3_max kappa_exact rho^2: the sizes, relative
  to the linear part, of the quadratic and cubic parts of the change of variables that the normal
  form uses, at distance rho (h2_max, h3_max of `rfi.normal_form`).
- **Tuning half, scoring half.** The 48 linearly stable draws of this experiment, sorted by id and
  permuted with `numpy.random.default_rng([20261231, 2])`; the opening 24 of the permutation and
  the other 24.

## 4. What was read and what was not

Read or computed:

- Elliptic Lagrange orbits drawn here with seed 20261231 (219 draws labelled and prepared, 56
  kept) and the 8 pilot orbits of experiment 111 with their stored files
  (`results/111_lagrange_rehearsal/pilot_prep.jsonl`, `pilot_neighbours.jsonl`,
  `pilot_predictions.json`).
- Of `lagrange_family.test_params()`: the 480 parameter triples only, to compare with the draws
  and to refuse them (`d_lib.guard_not_reserved`). `test_list()` was never called.
- The master table of experiment 104, `results/106_refine_judge/predictions.csv`,
  `results/105_refine_geometry/primitive.csv`, and the stored `prep.jsonl` rows of the five
  transfer sets (opened family: its 141 sampled linearly stable orbits only; R4; pilot2; R3; R2b
  with at least 20 turns of the slower angle): one period of the first-order variational equations
  for each of these 307 orbits. No neighbour of a catalogue orbit was run.
- Code of experiments 080, 100, 104, 105, 106, 111 and `src/rfi`, imported read-only with bytecode
  writing switched off. No file of those folders was edited.

Not read, not done:

- `RFI_UNSEAL_LOCKBOX` was never set (`d_lib.py` refuses to run if it is). No file under
  `data/*/sealed/` was opened. No catalogue was loaded. `data/liliao_large/loader.py` was not run.
- Nothing was computed on a reserved test orbit. The candidate files of experiment 102 were
  searched for id strings only, through the existing guards `m_lib.test_orbit_ids` and
  `j_lib.load_orbits`, to assert that no orbit computed on is one of them; no id was printed.
  `results/110_round3_test/sets/` was not opened.
- No paper was opened.

## 5. How to run

From the campaign folder. `-B` keeps Python from writing bytecode folders. At most 3 worker
processes. Run times on an Apple M4 Pro that other agents were using at the same time.

| Step | Command | Run time |
|---|---|---|
| 1. Development list | `.env/bin/python -B experiments/113_lagrange_dev/d01_draw.py` | 12 s |
| 2. Candidate radii, hashed before the runs | `.env/bin/python -B experiments/113_lagrange_dev/d02_predict.py` | 21 s |
| 3. Neighbour runs | `nice -n 5 .env/bin/python -B experiments/113_lagrange_dev/d03_neighbours.py --pass main --workers 3` | 3,214 s wall; 2.12 CPU hours of runs and 0.54 of linear excursions |
| 3b. Extension of the ladder | the same with `--pass extend` | 57 s |
| 4. Tables | `.env/bin/python -B experiments/113_lagrange_dev/d04_tables.py` | 90 s |
| 5. Horizon, 12 orbits to 8,000 periods | `nice -n 5 .env/bin/python -B experiments/113_lagrange_dev/d05_horizon.py --workers 3` | 1.18 CPU hours (2,416 s wall on 2 workers after a restart) |
| 6. Trajectories of the neighbours near rho_50 | `nice -n 5 .env/bin/python -B experiments/113_lagrange_dev/d06_fates.py --workers 3` | 218 s |
| 7. Libration rhythm against amplitude | `nice -n 5 .env/bin/python -B experiments/113_lagrange_dev/d07_freq_curve.py --workers 3` | 116 s |
| 8. Linear frames of 307 catalogue development orbits | `nice -n 5 .env/bin/python -B experiments/113_lagrange_dev/d08_catalogue_frames.py --workers 3` | 34 s |
| 9. Diagnosis | `.env/bin/python -B experiments/113_lagrange_dev/d09_diagnose.py` | 63 s |
| 10. Repair and catalogue sets | `.env/bin/python -B experiments/113_lagrange_dev/d10_repair.py` | 250 s |
| 11. Other splits | `.env/bin/python -B experiments/113_lagrange_dev/d11_split_check.py` | 10 s |
| Tests (10 pass) | `.env/bin/python -B -m pytest experiments/113_lagrange_dev/test_combined.py -q -p no:cacheprovider` | 2 s |

Steps 3, 5, 6 and 7 are resumable (finished lines are skipped). Steps 1 and 2 refuse to run again
once neighbour results exist. Step 4 must follow step 3b, and steps 5, 6, 9, 10 follow step 4.
A different build of heyoka or NumPy can change single neighbour runs (`REPLICATION.md` section 1).

## 6. The development set (tasks 1 to 3)

**List** (`dev_list.json`, `dev_exclusion_list.json`). One block of
`numpy.random.default_rng(20261231).random((4096, 3))`, mapped to the box of
`lagrange_family.REGION` (beta in [0.08, 1.25], log10 q in [-1.5, 0], e in [0.10, 0.60]) by the
rule of `lagrange_family._draw`, walked in order until 48 linearly stable draws were found: 219
draws examined, 48 linearly stable (all kept), 171 linearly unstable (the 8 earliest kept). Ids
`lag113-D000` to `D218` (the draw index). No draw has the parameters of a member of the test list
or of the pilot list. Smallest distance in (m1, m2, m3, e): examined draws to a test candidate
3.7e-4, kept draws to a test candidate 1.4e-3, examined draws to a pilot orbit 3.4e-3; in the unit
box of (beta, log10 q, e) the kept draws are at least 0.024 from a test candidate.
`dev_exclusion_list.json` holds all 219 examined draws and the 8 pilot orbits (id, beta, q, e,
masses): the frozen pipeline must not take a test orbit with the parameters of any entry. The
family has three parameters and is smooth, so the development set also informs about the test
orbits near it; no minimum distance was imposed.

**Predictions** (`dev_predictions.json`, SHA-256 `91d9688f...ffe55ace`, written 26 December 2026
00:24 GMT, before the neighbour runs of this experiment started at 00:25). Functions of
`experiments/106_refine_judge/candidates.py` through `l_lib.predict` of experiment 111, unchanged;
the pilot radii are reproduced exactly. All 48 + 7 linearly stable orbits are in scope (twist
status "ok", K = 1, not on a line of order 4 or less, at least 20 turns of the slow angle).
Krein signs (-1, -1) for 50 orbits (main window), (-1, +1) for 5 (second window, beta near 1).

**Runs.** As the pilot: frozen worker, frozen run settings, 2,000 periods, label v2, 32 neighbours
per rung, 13 rungs in quarter decades from 1e-4 to 0.1, with the rung indices of the pilot ladder
(so the pilot's stored neighbours k = 0 to 15 are reused and k = 16 to 31 were added on these 13
rungs). 24,960 runs in the main pass (11,021 reached 2,000 periods, 10,377 close approaches, 3,562
escapes, no error). Extended downward to 1e-5 (4 rungs, 1,408 runs): the 9 linearly unstable
orbits and 2 linearly stable ones (`lag113-D114`, `lag113-D175`) whose share was below 1/2 at 1e-4.
No orbit needed rungs above 0.1.

**Measured** (`dev_orbit_table.csv`, `dev_share_curves.csv`). rho_50 lies inside the ladder for all
55 linearly stable orbits: from 2.1e-5 to 0.016, median 0.0039; sd of log10 rho_50 0.61. Linearly
unstable orbits (9): the share of regular-and-near neighbours is at most 0.03 at every rung up to
0.1. The condition "near" plays no part (3 of 22,880 neighbours are regular but not near; no
rho_50 changes without it).

**Per neighbour** (`dev_neighbour_table.parquet`, 28,544 rows): status, pair of the close
approach, time of the end, labels at 1,000 and 2,000 periods, stored excursion, linear excursion
of label v2, level shift, first-order mode amplitudes and signed scale-free actions, A for the
three functionals, and resonance levels for four line lists.

**Per orbit** (`dev_orbit_table.csv`, 64 rows): parameters, masses, stability angles, Krein signs,
twist matrix and its error estimates, kappa, the four candidate radii with the pair or lines that
give each its value, L and kappa_exact as in experiment 101, E_lin, Theta_lin, D_lin, rho_geo with
other line lists, rho_50 at 1,000 and 2,000 periods, x, and how the neighbours ended.

| Candidate, as registered | orbits | median x | half width | near pairs right | rank correlation with rho_50 |
|---|---|---|---|---|---|
| rho_geo (primary) | 55 | -0.32 | 0.32 | 151 of 220 (0.69) | +0.84 |
| rho_S2 | 55 | -0.14 | 0.33 | 162 of 220 (0.74) | +0.86 |
| rho_cov x 0.637 | 55 | -0.20 | 0.33 | 164 of 220 (0.75) | +0.82 |
| rho_self | 55 | -0.14 | 0.35 | 162 of 220 (0.74) | +0.85 |
| one radius for every orbit (0.0075, refitted on these orbits) | 55 | -0.28 | 0.52 | 155 of 220 (0.70) | - |

Source: `diagnosis.md` section A. On the 48 random draws the candidates are less generous than on
the 7 hand-placed pilot orbits (rho_geo: median -0.32 against -0.46), and they rank the radii well;
what fails is the level, and for 18 of 55 orbits rho_geo is generous by more than a factor 3.
rho_geo takes its value mainly from the line omega_1 = omega_2 (order 2) for 14 orbits, from
3 omega_2 = 1 (order 3) for 23, from another line of order 3 for 4 and from a line of order 4 for
14 (`dev_orbit_table.csv`, column `rho_geo_main_line`: the line that stops most of the rays).

## 7. Diagnosis (task 4)

All numbers from `diagnosis.md` and `diagnosis.json` unless another file is named.

### (a) Excursion limit

*Orbit level.* rho_50 x Q over the 55 orbits:

| Q | median of rho_50 x Q | sd of log10 | sd of log10 where rho_geo does not bind (45 orbits) |
|---|---|---|---|
| L of experiment 101 (growth ratio) | 0.0058 | 0.52 | 0.54 |
| E_lin (shape, units of ell) | 1.35 | 0.52 | 0.54 |
| E_lin x ell (change of a pair distance, triangle side = 1) | 0.14 | 0.45 | 0.48 |
| Theta_lin (libration angle) | 0.24 rad (13.6 degrees) | 0.44 | 0.47 |
| D_lin (relative change of a pair distance) | 0.21 | 0.44 | 0.47 |

For comparison: sd of x(rho_geo) 0.32, sd of log10 rho_50 0.61. None of these products is roughly
constant, with or without the orbits on which the resonance radius binds. 1 / E_lin alone ranks
the radii worse than rho_geo (rank correlation +0.52 against +0.84); 1 / Theta_lin and 1 / D_lin
rank them as well (+0.84). The product falls with beta (`repair.md`, table of beta bands): rho_50 x
Theta_lin is 26 degrees for beta below 0.12, 16 for 0.12 to 0.20, 9 to 14 above, 2.7 in the second
window. So the limit is better stated on a physical quantity of the family (the libration angle of
the two smaller bodies, or the relative change of their distance) than in units of ell, and it is
not one number even then.

*Single neighbours* (rungs within half a decade of rho_50; 55 orbits, 7,040 neighbours). Area
under the ROC curve for telling lost from regular:

| Score of the neighbour | inside one orbit, median | pooled over orbits, one threshold | sd across orbits of the log10 threshold |
|---|---|---|---|
| distance rho | 0.830 | 0.670 | 0.62 |
| own first-order shape excursion | 0.994 | 0.832 | 0.51 |
| own first-order libration of theta | 0.994 | 0.874 | 0.43 |
| stored linear excursion of label v2 | 0.994 | 0.835 | 0.51 |
| resonance level of rho_geo | 0.990 | 0.897 | 0.63 |
| resonance level, order 12 or less | 0.991 | 0.879 | 0.73 |
| larger of the resonance level and (shape excursion / 1.585)^2 | 0.993 | 0.922 | 0.50 |
| amplitude of mode 1 alone | 0.896 | 0.742 | 0.53 |
| amplitude of mode 2 alone | 0.992 | 0.828 | 0.54 |

Inside one orbit the neighbour's own excursion tells lost from regular almost without error, and
slightly better than its resonance level (difference of the two areas: mean +0.0065, 95 % interval
of the mean over orbits +0.0032 to +0.0104; higher in 37 orbits, lower in 14). Both rise with the
amplitude of mode 2, so inside one orbit they cannot be told apart by this measure. With one
threshold for all orbits the order is reversed (0.897 for the resonance level against 0.832), and
the combination of both is best (0.922). Ray by ray and orbit level give the same radii (near
pairs right 0.82 for both; `repair.md` section 1).

### (b) Resonance lines of higher order, no excursion term

| Line list | median x | half width | sd | near pairs right | rank correlation | generous / strict by more than a factor 3 |
|---|---|---|---|---|---|---|
| order 4 or less (rho_geo) | -0.32 | 0.32 | 0.32 | 0.69 | +0.84 | 18 / 1 |
| order 6 or less | -0.14 | 0.30 | 0.39 | 0.75 | +0.77 | 9 / 4 |
| order 8 or less | +0.02 | 0.33 | 0.40 | 0.76 | +0.72 | 2 / 8 |
| order 12 or less | +0.27 | 0.32 | 0.37 | 0.68 | +0.77 | 0 / 16 |
| order 4 or less plus k2 omega_2 = n up to k2 = 12 | -0.17 | 0.29 | 0.33 | 0.74 | +0.79 | 10 / 2 |
| lines in the slow angle (\|k1\| up to 12, \|k2\| up to 4), no fraction | +0.02 | 0.39 | 0.42 | 0.74 | +0.77 | 0 / 12 |

Raising the cap moves the median through zero near order 8 by trading orbits that were too
generous for orbits that are too strict. The spread does not fall, the rank correlation falls,
and near pairs right reach 0.76 at most (against 0.82 to 0.85 with the excursion cap). On the
catalogue sets every higher cap is worse: pooled near pairs right 0.837 at order 4, 0.800 at order
6, 0.718 at order 8, 0.637 at order 12 (`repair.md` section 2). Lines of higher order with the
linear change of the rhythm do not explain the misfit.

### (c) Horizon

rho_50 at 2,000 against 1,000 periods, 55 orbits: median of the log10 ratio 0.000, 16 % point
-0.021, smallest -0.082; no relation to the turns of the slow angle (rank correlation -0.08).
The same neighbours of 12 orbits at 8,000 periods (the 6 with the fewest turns of the slow angle,
22 to 26, and 6 seeded; 2,784 runs, `dev_horizon.json`): log10(rho_50 at 8,000 / at 2,000) from
-0.026 to 0.000, median 0.000 (11 orbits; the twelfth has its radius below the rungs that were
run). The labels at 2,000 periods reproduce the 2,000-period runs for 2,784 of 2,784. The radii
have settled; the misfit is not an effect of the horizon.

### (d) Validity of the normal form

- *Error of the twist.* The code's relative error estimate of tau has a median of 1.1e-7 and a
  largest value of 2.0e-5. The twist is not the problem numerically.
- *Size of the neglected terms.*

| Set | eps2 at rho_geo, median (16 % to 84 %) | eps3 at rho_geo, median | eps2 at the measured rho_50, median |
|---|---|---|---|
| Lagrange development | 100 (15 to 500) | 164 | 47 |
| opened family | 0.56 (0.23 to 1.1) | 0.65 | 0.53 |
| R4 | 1.8 | 1.7 | 1.4 |
| pilot2 | 2.3 | 2.8 | 2.5 |
| R3 | 0.59 | 0.20 | 0.55 |
| R2b, at least 20 turns | 1.1 | 0.66 | 1.4 |

  On the catalogue sets the predicted radius lies where the neglected terms are about as large as
  the leading ones. On this family it lies where they are about 100 times larger, and x(rho_geo)
  is the more negative the larger they are (rank correlation -0.63 with eps2, -0.73 with eps3).
  eps2 and eps3 depend on the coordinates of the calculation and give no radius by themselves:
  the neighbours stay regular out to eps2 = 47 (median), and the radius built from them in round 1
  (S3) is too strict by a factor 47 with a spread of 0.66.
- *The libration rhythm measured directly* (`dev_freq_curve.jsonl`, `freq_curve_summary.csv`;
  motions started along mode 2 alone, 28 amplitudes, two mode phases, 1,000 periods, 6,160 runs).
  At small amplitude the measured shift of the rhythm agrees with the first-order shift
  tau_22 I_2 (ratio: median 1.14; 16 % 0.94). For 65 of 110 rays the measured rhythm then leaves
  the first-order one by more than the first-order shift itself, at a first-order amplitude of
  4 degrees (median). The unbroken run of surviving motions ends at a first-order amplitude of
  8 degrees (median; 16 % 3, 84 % 18), where the actual swing of theta is 17 degrees and the
  rhythm has changed by a relative 0.009 (median; 84 % point 0.035). At that point no line of
  order 4 or less is within reach of a 1 % change of omega_2 unless the orbit already sits beside
  one. No wide island on a whole-number lock k nu = n (k up to 12) was seen at the end of a run
  (0 of 110 rays by the criterion of `diagnosis.md`; the pilot orbit P0 comes within 0.002 of
  5 nu = 1 on its last steps); the ladder is coarse and does not exclude narrow ones.

  The first-order twist is right where it is valid, and it stops being valid at about half the
  amplitude at which the neighbours are lost.

### (e) The family

Rank correlations with x(rho_geo): beta +0.63, m2 + m3 +0.63, omega_2 +0.77, kappa_exact +0.78,
turns of the slow angle +0.63, e -0.22, q +0.06, smallest mass +0.36, E_lin 0.00. A least-squares
fit of x(rho_geo) on (1, beta, e, log10 q) leaves a residual sd of 0.28 against 0.32. So the
misfit is governed by the mass parameter (the smaller the two small masses together, the more
generous the candidates), not by the eccentricity, the mass ratio of the two small bodies or the
smallest mass. The slow angle follows beta (omega_1 is about beta / 8), so "few turns of the slow
angle" and "small beta" cannot be separated here; the horizon check on the six orbits with the
fewest turns speaks against the slow angle as a cause. In the second window (5 orbits, beta near
1) the candidates are nearly right (median x -0.15).

### What ends the lost neighbours

On the rungs within half a decade of rho_50, 3,498 of 7,040 neighbours are lost: 2,675 by a close
approach (2,608 of them between the two smaller bodies), 592 by an escape, 231 reach 2,000 periods
and are chaotic by MEGNO. The run ends after 73 periods (median; 16 % 18, 84 % 359). Trajectories
integrated again (`dev_fates.jsonl`), with theta the angle at the largest body between the two
smaller ones:

| How a lost neighbour ended | neighbours | share |
|---|---|---|
| theta passed 180 degrees (change to the other triangular side, horseshoe-type motion), then a close approach of the two smaller bodies | 2,017 | 0.58 |
| theta never passed 180 degrees; close approach of the two smaller bodies | 591 | 0.17 |
| theta passed 180 degrees, then escape | 437 | 0.12 |
| theta never passed 180 degrees; escape | 155 | 0.04 |
| reached 2,000 periods, chaotic, theta always below 180 degrees | 143 | 0.04 |
| reached 2,000 periods, chaotic, after a passage through 180 degrees | 88 | 0.03 |
| close approach of the largest and the smallest body | 67 | 0.02 |

Of the lost neighbours whose theta passed 180 degrees, the passage came at 0.38 of the run's
length (median). The 3,542 regular-and-near neighbours kept theta between 28 and 111 degrees; none
passed 180 degrees; their largest swing away from 60 degrees has a median of 5.6 degrees and an
84 % point of 13.6; over the opening 50 periods their swing equals the first-order value (ratio:
median 1.00, 16 % 0.95, 84 % 1.10).

### Reading

The neighbours of these orbits are lost at the edge of the libration of the two smaller bodies
about the triangular configuration. That edge lies at a small change of the libration rhythm, so
a radius built on "the linear change of the rhythm reaches a low-order line" places it too far
out, the more so the smaller the masses. An excursion of the linearised motion is a proxy for
that edge: inside one orbit it sorts the neighbours almost without error, and across orbits it
needs a constant that depends on beta. The data do not support "the excursion equals the size of
the orbit" as the mechanism: the regular neighbours swing by 14 degrees at most at the 84 % point,
the constant is not 1 in any natural unit, and it is not the same across the family.

## 8. Candidate repair (task 5)

The data support an added limit clearly, and its mechanism only as a proxy (section 7). The repair
below is therefore an empirical cap with one tuned number. Code: `combined.py`; tests:
`test_combined.py`; tables: `repair.md`, `repair.json`, `split_check.json`.

**Formula.**

    rho_comb = min(R, c_e / E_lin),        c_e = 1.585

- R: rho_geo (or rho_S2, or rho_cov x 0.637), as in `frozen_candidates.md`, unchanged.
- E_lin: for each ray of the cloud of rho_geo (128 directions of
  `numpy.random.default_rng([20261228, 1])`, every second of the 2,048 phases, weight w_g) with
  first-order amplitudes a_j = |xi . c_j(phi_g)|, the largest first-order shape excursion
  A(a) = 2 max over (phi, n) of (a_1 |n . u_1(phi)| + a_2 |n . u_2(phi)|), with
  u_j(phi) = Q S Phi(phi) v_j (S = d(r12, r13, r23) / d(state) / ell, Q the projection orthogonal
  to the tangent of the reference shape curve, v_j the mode vector normalised to
  Omega(Re v_j, Im v_j) = sigma_j / 2), phi on every 8th of the 2,048 phases, n on 512 fixed unit
  vectors; E_lin is the value of A that rays of weight 1/2 reach or exceed (the rule of step 4 of
  rho_geo). Functions `combined.E_lin`, `combined.rho_combined_orbit`; the ray-by-ray version is
  `combined.rho_geo_exc` and gives the same scores.
- Numbers:

| Number | Value | Status |
|---|---|---|
| c_e | 1.585 | tuned on the 24 orbits of the tuning half, with R = rho_geo, so that the median of x is 0 there (bisection; 1.58475). Tuned in the same way for rho_S2: 1.85; for rho_cov x 0.637: 1.71. Over 500 other splits (rho_geo): median 1.48, 95 % of splits 1.05 to 1.81 |
| principled value | 1 | "the linearised motion changes the shape by the orbit's own mass-weighted size ell". Scored below; too strict |
| share 1/2, the design of 128 directions | | those of rho_geo |
| 256 phases, 512 unit vectors | | numerical grid, not tuned |

**Lagrange development set** (`repair.md` section 1):

| Radius | c_e | scoring half (24): median x / half width / near pairs right | pilot (7): near pairs right | all 55: near pairs right / within a factor 2 / rank correlation | cap binds (of 55) |
|---|---|---|---|---|---|
| rho_geo | - | -0.31 / 0.23 / 0.70 | 0.61 | 0.69 / 23 / +0.84 | - |
| min(rho_geo, c_e / E_lin) | 1.585 | -0.04 / 0.22 / 0.82 | 0.93 | 0.82 / 44 / +0.79 | 34 |
| min(rho_geo, c_e / E_lin) | 1 | +0.16 / 0.29 / 0.74 | 0.75 | 0.73 / 38 / +0.69 | 41 |
| min(rho_geo, c_e / E_lin) | 2 | -0.11 / 0.18 / 0.80 | 0.89 | 0.81 / 43 / +0.84 | 32 |
| rho_S2 | - | -0.12 / 0.33 / 0.77 | 0.68 | 0.74 / 30 / +0.86 | - |
| min(rho_S2, c_e / E_lin) | 1.585 | +0.06 / 0.20 / 0.84 | 0.96 | 0.84 / 46 / +0.85 | 30 |
| rho_cov x 0.637 | - | -0.15 / 0.30 / 0.76 | 0.71 | 0.75 / 32 / +0.82 | - |
| min(rho_cov x 0.637, c_e / E_lin) | 1.585 | +0.01 / 0.21 / 0.84 | 0.96 | 0.85 / 47 / +0.84 | 31 |
| one radius, fitted on the tuning half (0.0042) | - | -0.01 / 0.57 / 0.69 | 0.71 | 0.69 / 26 / - | - |
| c_e / E_lin alone | 1.36 (tuned) | | | 0.75 / 32 / +0.52 | - |

Over 500 other splits the gain in near pairs right on the scoring half is +0.094 for rho_geo (95 %
of splits +0.031 to +0.146), +0.083 for rho_S2 and +0.083 for rho_cov x 0.637, positive in 100 %,
100 % and 98 % of the splits (`split_check.json`).

**The five catalogue development sets, unchanged formula** (`repair.md` section 2; measured radii,
share curves and scoring functions of experiment 106; rho_geo recomputed here equals
`predictions.csv` to a relative 4.4e-12):

| Set | orbits (inside the ladder) | cap binds, c_e = 1.585 (also for 1 and 2) | rho_geo: median x / half width / near pairs right, before = after | rho_S2: the same | rho_cov x 0.637: the same |
|---|---|---|---|---|---|
| opened family | 141 (137) | 0 | -0.02 / 0.19 / 0.845 | +0.09 / 0.23 / 0.799 | 0.00 / 0.21 / 0.824 |
| R4 | 48 (48) | 0 | -0.11 / 0.13 / 0.823 | +0.01 / 0.16 / 0.885 | -0.05 / 0.13 / 0.885 |
| pilot2 | 32 (29) | 0 | -0.10 / 0.21 / 0.820 | -0.01 / 0.33 / 0.770 | -0.06 / 0.28 / 0.787 |
| R3, merged ladder | 48 (48) | 0 | -0.01 / 0.12 / 0.885 | +0.27 / 0.20 / 0.738 | +0.12 / 0.12 / 0.800 |
| R2b, at least 20 turns | 38 (36) | 0 | +0.02 / 0.31 / 0.757 | +0.32 / 0.42 / 0.662 | +0.14 / 0.33 / 0.716 |
| five sets pooled: near pairs right; sd of the set medians | | | 0.837; 0.057 | 0.781; 0.151 | 0.812; 0.094 |

The cap binds on no catalogue development orbit for any of the three radii and for c_e = 1, 1.585
or 2, so every score of experiment 106 is unchanged. The largest rho_geo x E_lin is 0.25 (opened
family), 0.12 (R4), 0.11 (pilot2), 0.90 (R3), 0.21 (R2b). R3 is the set nearest to the cap: with
c_e below about 0.9 it would bind there.

**For the choice of the primary on six development sets.** With the same cap (c_e = 1.585) the
sixth set (Lagrange scoring half) has a median of x of -0.04 (rho_geo), +0.06 (rho_S2), +0.01
(rho_cov x 0.637), and near pairs right of 0.82, 0.84, 0.84. The standard deviation of the six set
medians is 0.051 for rho_geo, 0.084 for rho_cov x 0.637 and 0.139 for rho_S2; without the cap it is
0.121, 0.112 and 0.171 (computed from the set medians of `repair.json`). rho_geo keeps the smallest spread of medians and the highest
pooled accuracy on the catalogue sets; the two others are slightly better on the Lagrange set
with the cap, where the cap, not the resonance part, gives the radius for more than half of the
orbits.

**Repairs that worsen a catalogue set** (reported as such):

- *Limit on the relative change of a pair distance*, min(R, c / D_lin), c tuned on the tuning half
  (0.219 for rho_geo). Inside the family it is the better form (all 55: near pairs right 0.83,
  48 within a factor 2, rank correlation +0.92, no trend with beta). On the catalogue sets it binds
  on 103 of 141 orbits of the opened family and near pairs right fall from 0.845 to 0.705 there,
  from 0.885 to 0.738 on R3, and pooled from 0.837 to 0.742.
- *Higher order caps*: section 7 (b).
- *Limit on E_lin ell / r_max* (the first-order change of a pair distance as a share of the
  largest pair distance of the orbit; added after the results on all six sets had been seen).
  Tuned on the tuning half c = 0.106: it removes most of the trend with beta (3 orbits strict by
  more than a factor 3 instead of 8) but binds on all 48 orbits of R3, where near pairs right fall
  from 0.885 to 0.738. With c = 0.16, a value chosen with every set in view, near pairs right are
  0.841 on the 55 Lagrange orbits and 0.915 on R3 (the other four sets unchanged); with c = 0.13,
  R3 falls to 0.738. The window is narrow and was found by looking; `combined.rho_combined_orbit_er`
  implements it as an exploratory reading only.

**Where the repair is off** (`repair.md`, table of beta bands; all 55 orbits):

| beta | orbits | median x of rho_geo | median x of min(rho_geo, 1.585 / E_lin) | strict by more than a factor 3 |
|---|---|---|---|---|
| 0.08 to 0.12 | 12 | -0.49 | +0.51 | 7 |
| 0.12 to 0.20 | 14 | -0.76 | +0.05 | 0 |
| 0.20 to 0.35 | 13 | -0.20 | -0.10 | 0 |
| 0.35 to 0.62 | 11 | -0.19 | -0.07 | 1 |
| 0.90 to 1.10 (second window) | 5 | -0.15 | -0.15 | 0 |

For the smallest masses the repair replaces a radius that is too generous by a factor 3 with one
that is too strict by a factor 3. The test list of set L is drawn from the same box, so about one
in five of its linearly stable orbits lies in that band.

## 9. Limits, and the weakest points of this work

- **The cap is fitted to one family and binds only there.** On six development sets it has one
  tuned number that only the sixth set can constrain. The catalogue sets show that it does no
  harm; they do not test it. If it is adopted, set L no longer tests a family that the design has
  not seen: the development draws come from the same box as its test list.
- **The mechanism is a proxy.** Section 7 shows where the neighbours are lost and that the
  first-order normal form is used outside its range there; it does not derive the limit. E_lin in
  units of ell has the wrong trend with the masses; the quantities that fit the family (libration
  angle, relative pair distance) do not transfer.
- **The constant is not pinned.** 1.05 to 1.81 over splits; c_e = 2 scores as well as the tuned
  value; the value with the most near pairs right on the tuning half is 2.0.
- **32 neighbours per rung, quarter decades.** A radius is known to about a tenth of a decade; the
  near-pair counts of one orbit rest on 4 rungs.
- **The rhythm curves** use two mode phases and a ladder of 28 amplitudes; they show the size of
  the range of mode 2 in which the motions survive and the departure from the first-order rhythm, not the fine structure
  at its edge. What limits the libration (which resonance, or an overlap of several) was not
  identified.
- **The 8,000-period check** covers 12 orbits and the rungs around each fall.
- **E_lin is a grid maximum** (256 phases, 512 directions): it can be low by about 0.5 %.
- **Two errors of mine, kept visible.** (1) `d_linear.upper_hull` at first kept the wrong side of
  the hull; a test found it. After the correction E_lin changed by at most 3 % on the Lagrange
  orbits and by a median of 1.6 % (R3: 12 %, at most 21 %) on the catalogue orbits; every table
  was computed again, and no conclusion changed. (2) The first run of `d07_freq_curve.py` failed
  for 4 orbits when the integrator stopped at a collision; the script was corrected and all 55
  orbits were run again.
- **The radii of the pilot orbits** were known before this experiment (16 neighbours per rung);
  only the 48 draws have predictions that were written before any of their neighbours ran.
- The neighbour-level amplitudes use the displacement before the sampler's level-set correction
  (the level shift has a median of 0.005 and a largest value of 0.07 at the rung nearest to
  rho_50, and a median of 0.13 at rho = 0.1).

## 10. Files

`experiments/113_lagrange_dev/`

| File | Content |
|---|---|
| `d_lib.py` | guards, imports, the seeded draws, ladders |
| `d_linear.py` | linear frame of one orbit; the functionals; E_lin, Theta_lin, D_lin; L of experiment 101; neighbour amplitudes |
| `d_variants.py` | radii with other line lists and with an excursion limit, from a stored frame |
| `d_score.py` | x, half width, near pairs, one radius (definitions of experiment 106) |
| `combined.py` | the repaired radius (`E_lin`, `rho_combined_orbit`, `rho_geo_exc`) and the exploratory second reading |
| `d01_draw.py` to `d11_split_check.py` | the steps of section 5 |
| `test_combined.py` | 10 tests |

`results/113_lagrange_dev/`

| File | Content |
|---|---|
| `dev_list.json`, `dev_exclusion_list.json` | the 219 examined draws; the exclusion list for the frozen pipeline (219 draws and 8 pilot orbits) |
| `dev_prep.jsonl`, `dev_mu.json` | frozen preparation rows of the 56 kept draws; mu of all 64 orbits |
| `dev_predictions.json`, `dev_predictions.sha256` | candidate radii, hashed before the neighbour runs |
| `dev_neighbours.jsonl`, `dev_run.json`, `d03_main_console.log` | 26,368 neighbour records of this experiment; run record |
| `dev_orbit_table.csv`, `dev_neighbour_table.parquet`, `dev_share_curves.csv` | the tables of section 6 (64 orbits; 28,544 neighbours including the pilot's stored ones) |
| `linear_frames/<id>.npz` | c_j(phi), weights, corner points of the functionals, twist data of the 55 linearly stable orbits |
| `dev_horizon_neighbours.jsonl`, `dev_horizon.json`, `d05_console.log` | the 8,000-period check |
| `dev_fates.jsonl` | 7,040 trajectories integrated again |
| `dev_freq_curve.jsonl`, `freq_curve_summary.csv` | libration rhythm against amplitude |
| `catalogue_frames/<set>__<id>.npz`, `catalogue_linear.csv` | linear frames and E_lin, D_lin of 307 catalogue development orbits |
| `diagnosis.md`, `diagnosis.json`, `neighbour_level_by_orbit.csv`, `variants_lagrange.csv` | section 7 |
| `repair.md`, `repair.json`, `variants_catalogue.csv`, `split_check.json` | section 8 |
