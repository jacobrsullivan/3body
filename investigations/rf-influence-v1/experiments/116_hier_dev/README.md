# Experiment 116: a development set of the retrograde hierarchical family `hier114`, and the candidate radii along the period ratio

**Status: DEVELOPMENT PHASE (iteration round 3, before the freeze). Nothing here is frozen and
nothing here is a test result.** Written 26 December 2026 by a research agent for the coordinator.
Paths are relative to the campaign folder `investigations/rf-influence-v1`. Units: G = 1.
Results folder: `results/116_hier_dev/`. No number was tuned on this set.

## 1. Purpose

Round 3 will test a yes/no rule: "the neighbours of a repeating planar three-body orbit at distance
rho are regular over the horizon exactly when the orbit is linearly stable and rho <= rho_pred",
with rho_pred computed from the orbit alone. The primary candidate `rho_geo` fits five catalogue
development sets and is too generous on elliptic Lagrange orbits. Two caps on `rho_geo` compete as
a stated limit of validity of the truncated series behind it (`LOGBOOK.md` entry 16). This
experiment builds and measures a development set of the retrograde hierarchical family `hier114`
(experiment 114), which contains the catalogue set R3 at one period ratio, and scores `rho_geo`,
two comparators and the two caps along the period ratio X from 1 to 8. Predictions were written
and hashed before the neighbour runs. The selection rule of entry 16 is served, not applied: this
file reports the numbers that rule needs.

## 2. Result in brief

Sources: `results/116_hier_dev/scores.md` and `diagnosis.md` unless another file is named.

1. **Set.** 53 linearly stable in-scope orbits (48 draws of this experiment, 5 pilot orbits of
   experiment 114) and 7 linearly unstable ones (6 draws, 1 pilot orbit). 42,240 neighbour records
   on a 22-rung ladder, 32 per rung, 2,000 periods, label v2. rho_50 lies inside the ladder for 53
   of 53: from 0.0022 to 0.256, median 0.128.
2. **`rho_geo` holds in level over the set and has a clear trend along X.** Median x -0.12, half
   width 0.24, near pairs right 327 of 406 (0.805), 44 of 53 within a factor 2, rank correlation
   +0.92. x falls by 0.59 per decade of X (95 % interval 0.42 to 0.75): median x +0.19 for X from 1
   to 1.5 (too strict), -0.12 and -0.09 in the two middle bands, -0.23 with a half width of 0.04
   for X from 4 to 8 (too generous by a factor 1.7, the same for every orbit there).
3. **Neither cap changes a score on this set.** PE = min(rho_geo, 1.41 / E_perp) binds on 3 of 53
   orbits (all with X above 5) and changes no near pair. PN = min(rho_geo, c_N x N3) binds on no
   orbit for c_N = 3, 4, 5.25, 6.5, 8 or 12. Largest rho_geo x E_perp / 1.41: 1.218. Largest
   rho_geo / N3: 0.824, so PN would bind here only for c_N below 0.824. By rule 3(a) of entry 16
   neither cap is set aside by this set (difference in the share of near pairs right: 0.000 for
   every cap). Neither cap repairs the overshoot for X from 4 to 8.
4. **One radius for every orbit does as well as `rho_geo` here.** Refitted on the set (0.154) it has
   336 of 406 near pairs right (0.828); difference to `rho_geo` +0.022, 95 % interval -0.035 to
   +0.077. For X from 2.5 to 4 and from 4 to 8 a refitted radius is better by 0.125 (intervals
   +0.050 to +0.200 and +0.068 to +0.180). The set can inform ranking in the sense that its spread
   (standard deviation of log10 rho_50 0.32) is 8 times the sampling error of a radius (0.04), but
   the spread is carried by X: the rank correlation of rho_50 with X alone is +0.90, and inside the
   two upper bands the spread is 0.08 and 0.07 decades.
5. **Linearly unstable orbits.** The rule "not regular" is right for 152 of 154 (orbit, rung)
   pairs. Two weakly linearly unstable orbits (largest multiplier modulus 1.023 and 1.010) have a
   share of regular-and-near neighbours of 0.625 and 0.5 at the one rung rho = 0.0422, while every
   neighbour nearer than 0.01 is lost.
6. **Diagnosis of the trend** (section 8): the misfit has three parts, none of them the horizon.
   The two caps do not see the part at large X: there the sizes of the neglected normal-form terms
   at rho_geo are below 1, yet rho_geo is reached by extrapolating the linear change of a stability
   angle over 1.2 to 1.5 times the slower angle itself.

## 3. Terms

- **Repeating orbit, neighbour, rung, ladder, rho.** A neighbour is a motion started at distance
  rho from the orbit in the scale-free norm of `src/rfi/neighbourhood.py` (rho = 1 is roughly the
  size of the orbit). A rung is one measured distance, the ladder the list of rungs.
- **Hierarchical orbit, retrograde; q_in, q_out, X.** Two bodies (the inner pair, bodies 2 and 3)
  stay close and the third (the outer body, body 1) moves around the pair on a wider path in the
  opposite sense. q_in = m3 / m2, q_out = m1 / (m2 + m3). X, the nominal period ratio, is the
  revolution time of the outer circle over that of the inner one in the two-circle starting guess
  of the generator (`experiments/114_unseen_family/unseen_family.py`). The orbit repeats after one
  relative period up to a rotation of the whole system.
- **Linearly stable.** Verdict "stable" of labeller A (`src/rfi/labels.py`) for displacements in
  the plane. The tables store the labeller's words `stable` and `unstable` in the column `verdict`.
  **mu**: largest modulus of a multiplier (growth factor of a small displacement per period).
- **Stability angles omega_1 <= omega_2, Krein signs, twist tau, U, kappa_exact.** As in
  `results/106_refine_judge/frozen_candidates.md` section 1. **Turns of the slower angle**:
  2,000 x omega_1. **Beats**: 2,000 x (omega_2 - omega_1), the turns of the difference of the two
  angles within the horizon.
- **In scope.** The scope condition of round 3 (`experiments/114_unseen_family/README.md`
  section 2): linearly stable, twist status "ok", not exactly on a line of order 4 or less, both
  stability angles at least 0.003 from 0 and from 1/2, at least 20 turns of the slower angle within
  the horizon.
- **Line (k1, k2, n), order.** A whole-number combination k1 omega_1 + k2 omega_2 = n; order
  |k1| + |k2|.
- **Regular and near (label v2); lost.** Candidate "c" of `experiments/100_label_repair/label_v2.py`,
  unchanged: the neighbour reaches the horizon without escape, close approach or step limit, its
  relative energy error is at most 1e-9, its MEGNO (a chaos indicator) is at most 3, and its
  excursion is at most 3 times the excursion of the linearised motion of the same displacement.
  Lost: any other label.
- **Share, rho_50, code, fall.** Share: the part of a rung's 32 neighbours that are regular and
  near. rho_50: the distance at which the share falls through 1/2 going up the ladder, interpolated
  in log rho (`rfi.neighbourhood.regular_radius`); code 0 inside the ladder, -1 below (value
  smallest rung / 3), +1 above (largest rung x 3). Fall: from the last rung with a share of at
  least 0.9 to the nearest later rung with a share of at most 0.1.
- **x.** log10(measured rho_50 / predicted radius). x < 0: the prediction is too generous; x > 0:
  too strict. **Half width**: half of the 16 % to 84 % range of x. **Within a factor 2**:
  |x| <= log10 2.
- **Near pair; share of near pairs right.** An (orbit, rung) pair with the rung within half a
  decade of the measured rho_50. The rule is right for it when [rung <= predicted radius] equals
  [share at the rung >= 1/2] (`frozen_candidates.md` section 1).
- **rho_geo, rho_S2, rho_cov x 0.637, rho_self; one refitted radius.** The candidates and the
  comparator C0 of `frozen_candidates.md`. rho_geo is the primary: the distance at which half of a
  fixed cloud of displacements has reached a set fraction (0.25 for orders 1 and 2, 0.5 for order
  3, 1 for order 4) of the way, in action, to a resonance line of order 4 or less.
- **E_perp, PE.** E_perp: first-order excursion of the shape per unit displacement, in units of the
  orbit's mass-weighted size (`experiments/115_lagrange_verify/capped_radius.py`,
  `E_lin_of_orbit`). PE = min(rho_geo, 1.41 / E_perp); 1.41 was tuned on 24 Lagrange orbits.
- **h2_max, h3_max, N3, PN.** h2_max (h3_max): the largest size, over the non-resonant terms of
  degree 2 (degree 3) of the return map, of coefficient / divisor, that is, of the quadratic
  (cubic) part of the change of variables that brings the map to its normal form
  (`rfi.normal_form.birkhoff`). N3 = 1 / sqrt(h3_max x kappa_exact): the distance at which the
  cubic part equals the linear part. PN = min(rho_geo, c_N x N3). The coordinator fixes c_N from
  Lagrange data elsewhere; here PN is scored for c_N in {3, 4, 5.25, 6.5, 8, 12}.
- **A cap binds** on an orbit when it gives a radius strictly below rho_geo.
- **eps2, eps3.** h2_max sqrt(kappa_exact) rho and h3_max kappa_exact rho^2: sizes, relative to the
  linear part, of the quadratic and cubic parts of that change of variables at distance rho.
- **Level shift.** After drawing a displacement the sampler moves the neighbour onto the energy and
  angular-momentum level of the orbit; the level shift is the size of that correction divided by
  rho. A draw is isotropic only when it is small.
- **rho_tw.** Twist-only radius 1 / sqrt(2 pi kappa_exact max|tau_ij|) of experiment 106: no
  stability angle and no resonance enters. A reading, with no bar.

## 4. What was read and what was not

Read or computed:

- Members of `hier114` drawn here: 48 draws of seed 20270102 over `unseen_family.REGION` and 28
  draws of seed 20270103 with X in [1.05, 1.25] (orbit, verdict, frozen preparation with the twist
  for all 76; predictions and neighbour runs for the 54 kept).
- The 6 pilot orbits of experiment 114 (`unseen_family.pilot_list()`), prepared again in full; the
  reference orbits equal the stored ones of `results/114_unseen_family/pilot_prep.jsonl` field by
  field. Their stored neighbour records (`pilot_neighbours.jsonl`) are reused. Also read:
  `pilot_summary.json` (the recommended ladder), `pilot_orbits.csv`.
- Of `unseen_family.test_params()`: the 1,200 parameter triples only, to compare with the draws
  and to refuse them (`h_lib.guard`). `test_list()` was never called and
  `results/114_unseen_family/test_list_records.json` was not opened.
- Code imported read-only with bytecode writing switched off: `src/rfi`, experiments 080, 100,
  105, 106, 111 (`l_lib.py`), 114 (`unseen_family.py`), 115 (`capped_radius.py`, `v_lib.py`).
  No file of those folders was edited. For background: the READMEs and result notes named in the
  task.

Not read, not done:

- `RFI_UNSEAL_LOCKBOX` was never set (`h_lib.py` refuses to run if it is). No file under
  `data/*/sealed/` was opened. No catalogue was loaded. `data/liliao_large/loader.py` was not run.
- Nothing was computed on a reserved test orbit. `results/102_round3_sets/`, the candidate files
  of `results/110_round3_test/sets/` and `lagrange_family.test_list()` were not opened or called.
  (`experiments/111_lagrange_rehearsal/l_lib.py` imports the module `lagrange_family`; none of its
  list functions is called here.)
- **The prograde family `hpro114` is blind.** `unseen_family_pro.py` was never imported, no file
  under `results/114_unseen_family/prograde/` was opened, no prograde orbit was generated, and
  nothing was computed, stored or printed for any orbit of that family. Qualification: the README
  of experiment 114, which the task names as background, states the measured radii of the five
  prograde pilot orbits (its section 13), and `LOGBOOK.md` entry 16 states their range. They were
  read there and used for nothing.
- No paper was opened.

## 5. How to run

From the campaign folder. `-B` keeps Python from writing bytecode folders. At most 8 worker
processes. Run times on an Apple M4 Pro (14 cores) on which another agent was working at the same
time.

| Step | Command | Run time |
|---|---|---|
| 1. Development list | `.env/bin/python -B experiments/116_hier_dev/h01_draw.py` | 16 s |
| 2. Predictions, hashed before the runs | `nice -n 5 .env/bin/python -B experiments/116_hier_dev/h02_predict.py --workers 8` | 28 s |
| 3. Neighbour runs, 2,000 periods | `nice -n 5 .env/bin/python -B experiments/116_hier_dev/h03_neighbours.py --workers 8` | 2,898 s wall; 5.41 CPU hours of runs and 0.94 of linear excursions |
| 4. 8,000 periods, 8 orbits | `nice -n 5 .env/bin/python -B experiments/116_hier_dev/h04_horizon.py --workers 7` | 759 s wall; 1.16 CPU hours of runs and 0.29 of linear excursions |
| 5. Tables | `.env/bin/python -B experiments/116_hier_dev/h05_tables.py` | 4 s |
| 6. Scores | `.env/bin/python -B experiments/116_hier_dev/h06_score.py` | 2 s |
| 7. Diagnosis | `.env/bin/python -B experiments/116_hier_dev/h07_diagnose.py` | 2 s |
| Tests (13 pass) | `.env/bin/python -B -m pytest experiments/116_hier_dev/test_hier_dev.py -q -p no:cacheprovider` | 7 s |

Steps 3 and 4 are resumable (finished lines are skipped). Steps 1 and 2 refuse to run again once
neighbour results exist; steps 3 to 6 refuse to run unless `dev_predictions.json` has the recorded
SHA-256. Order: 1, 2, 3, then 4 and 5 in either order, 6 after 5, 7 after 4 and 6. Steps 5 to 7
give byte-identical files when run again. A different build of heyoka or NumPy can change single
neighbour runs (`REPLICATION.md` section 1).

## 6. The development set (tasks 1 to 3)

**List** (`dev_list.json`, `dev_exclusion_list.json`). Main draw: one block of
`numpy.random.default_rng(20270102).random((1024, 3))` mapped to the box of
`unseen_family.REGION` (q_in uniform in [0.20, 0.60], q_out uniform in [0.20, 0.80], X uniform in
log X in [1, 8]) by the rule of `unseen_family._draw`, walked in order until 48 linearly stable
in-scope draws were found. That took 48 draws: every one was a member, linearly stable and in
scope, and none was linearly unstable. The second draw was therefore used
(`numpy.random.default_rng(20270103)`, the same mass box, X uniform in log X in [1.05, 1.25]): 28
draws examined, 6 linearly unstable (all kept, mu from 1.010 to 1.086), 22 linearly stable (not
kept, not measured). Ids `hier116-D000` to `D047` and `hier116-U000` to `U027` (the draw index).
With the 5 + 1 pilot orbits of experiment 114 the set has 60 orbits: 53 linearly stable and in
scope, 7 linearly unstable.

No development orbit has the parameters of a member of `unseen_family.test_params()` (asserted for
both whole blocks and the pilot orbits). Smallest distance in the unit box of (q_in, q_out, log X)
to a test candidate: examined main draws 0.0189, examined draws of the second block 0.0276, pilot
orbits 0.0310 (whole blocks of 1,024 and 150 draws: 0.0062 and 0.0092).
`dev_exclusion_list.json` holds the 76 examined draws and the 6 pilot orbits (id, q_in, q_out, X,
masses, origin, kept or not), in the format of `results/113_lagrange_dev/dev_exclusion_list.json`:
the frozen pipeline must not take a test orbit with the parameters of any entry. The family has
three parameters and is smooth, so the development set also informs about the test orbits near it;
no minimum distance was imposed.

**Predictions** (`dev_predictions.json`, SHA-256
`ae1df90d8e08e520366ac44ccb09034bc68b35936752095e6598cba3094fe77e`, written 26 December 2026
03:54:28 GMT; the pool of neighbour runs started at 03:55:21 GMT, `dev_run.json`). Per orbit:
rho_geo, rho_S2, rho_cov x 0.637 and rho_self (functions of
`experiments/106_refine_judge/candidates.py` through `l_lib.predict` of experiment 111, K and m by
`g06_primitive.py` as in experiment 105), E_perp and PE (`capped_radius.py`, unchanged), h2_max and
h3_max with the resonance vector, divisor and coefficient of the term behind each, kappa_exact, N3,
PN for six values of c_N, the stability angles, Krein signs, twist status and error estimates, the
line and order that give rho_geo its value, turns of the slower angle, beats, eps2 and eps3 at
rho_geo, and mu. **For the 6 pilot orbits the measured radii already existed (16 neighbours per
rung, experiment 114) when the file was written**; only the 48 + 6 draws of this experiment have
predictions that precede every one of their neighbour runs.

What the predictions say about the family, from the orbit alone (`dev_orbit_table.csv`): Krein
signs (+1, -1) and K = 1 for 53 of 53; relative error estimate of the twist at most 3.3e-12; the
nearest line of order 4 or less at a distance of at least 1.8e-4; at least 243 turns of the slower
angle and 7.6 beats within 2,000 periods. rho_geo takes its value mainly from the line (0, 2, 1)
for 26 orbits, (0, 4, 1) for 11, (0, 3, 1) for 7, and from five other lines for 9. h3_max comes
from the vector (1, 3) for 25 orbits and (1, 1) for 12; from (1, -1), the vector of the two nearly
equal angles, for 2. E_perp is 3.05 to 5.88; the excursion that label v2 stores, per unit rho, is
0.93 to 1.10 times E_perp.

**Runs** (`dev_neighbours.jsonl`, `dev_run.json`). The runner logic of experiment 114 for
`hier114`: frozen worker `run_regular_test.neighbour_work`, frozen run settings (tolerance 1e-18,
base seed 20261224), 2,000 periods with labels at 1,000 and 2,000, label v2. Ladder: the 22 rungs
that experiment 114 recommends (half decades 1e-5 to 3.16e-4, quarter decades 1e-3 to 0.0178,
eighth decades 0.0316 to 0.562, and 1). 32 neighbours per rung: for the 54 draws k = 0 to 31; for
the 6 pilot orbits the 16 stored neighbours of the pilot stage that holds the rung
(`h_lib.PILOT_SOURCE`) and 16 new ones, k = 16 to 31. 40,128 new runs (27,166 reached 2,000
periods, 10,467 close approaches, 2,495 escapes, no error) and 2,112 stored ones. Unlike the blind
worker of experiment 114 the linear excursion of each neighbour is kept in the record.

**Per neighbour** (`dev_neighbour_table.parquet`, 42,240 rows): source, rung, status (completed,
close, escape), the pair of the close approach (`event_pair`: 0 outer body with the heavier inner
body, 1 outer body with the lighter one, 2 the inner pair), end time in periods, labels at 1,000
and 2,000 periods, MEGNO, energy error, stored excursion, linear excursion of label v2, level
shift, phase of the base point.

**Per orbit** (`dev_orbit_table.csv`, 60 rows): parameters, masses, verdict, mu, stability angles,
Krein signs, every prediction of the hashed file, rho_50 and its code at 1,000 and 2,000 periods,
the fall, the sampling error of rho_50, rho_50 from each half of the neighbours, x for five radii,
how the neighbours near rho_50 ended, level shifts. Share curves: `dev_share_curves.csv`.

**Measured.** rho_50 inside the ladder for 53 of 53 in-scope orbits, from 0.0022 (`hier116-D018`,
X = 2.20, which lies 1.8e-4 from the line 3 omega_2 = 1) to 0.256; median 0.128. No in-scope orbit
has a share above 0.1 at the two top rungs. Falls are 0.25 to 1.4 decades wide, median 0.50. The
condition "near" plays no part (6 of 12,992 neighbours on the near rungs are regular but not
near).

**8,000 periods** (`dev_horizon.json`). The 8 draws at the positions round(i x 47 / 7) of the 48
in-scope draws sorted by X (X = 1.00, 1.35, 1.90, 2.86, 3.30, 5.11, 6.12, 6.81), the rungs around
each fall, the same neighbours, 1,856 runs. Labels at 2,000 periods reproduce the 2,000-period
runs for 1,856 of 1,856. log10(rho_50 at 8,000 / at 2,000 periods): -0.033 to -0.010, median
-0.025.

## 7. Scores (task 4)

All in-scope orbits (53; 406 near pairs). Source: `scores.md`, which also has the tables for the 48
draws alone, the 5 pilot orbits, and each band of X.

| Radius | median x | half width | near pairs right | within a factor 2 | rank correlation with rho_50 | cap binds on |
|---|---|---|---|---|---|---|
| rho_geo | -0.12 | 0.24 | 327 of 406 (0.805) | 44 of 53 | +0.92 | - |
| rho_S2 | -0.04 | 0.27 | 327 of 406 (0.805) | 41 of 53 | +0.81 | - |
| rho_cov x 0.637 | -0.07 | 0.25 | 334 of 406 (0.823) | 44 of 53 | +0.89 | - |
| PE = min(rho_geo, 1.41 / E_perp) | -0.12 | 0.23 | 327 of 406 (0.805) | 44 of 53 | +0.92 | 3 |
| PN = min(rho_geo, c_N x N3), each c_N in {3, 4, 5.25, 6.5, 8, 12} | -0.12 | 0.24 | 327 of 406 (0.805) | 44 of 53 | +0.92 | 0 |
| one radius for every orbit, refitted on these orbits (0.154) | -0.08 | 0.19 | 336 of 406 (0.828) | 48 of 53 | - | - |
| reading: rho_geo with no line fraction | -0.27 | 0.26 | 289 of 406 (0.712) | 27 of 53 | +0.88 | - |
| reading: twist-only radius rho_tw | -0.78 | 0.11 | 205 of 406 (0.505) | 0 of 53 | +0.93 | - |

On the 48 draws alone: rho_geo median x -0.12, half width 0.24, 293 of 366 (0.801).

By band of X (median x / half width / near pairs right; the refitted radius is refitted inside the
band):

| Band of X | orbits | rho_geo | rho_S2 | rho_cov x 0.637 | PE | one refitted radius | cap binds: PE / PN |
|---|---|---|---|---|---|---|---|
| 1 to 1.5 | 9 | +0.19 / 0.17 / 50 of 69 (0.725) | -0.04 / 0.29 / 0.768 | +0.09 / 0.23 / 0.768 | as rho_geo | 0.870 (radius 0.087) | 0 / 0 |
| 1.5 to 2.5 | 11 | -0.12 / 0.06 / 73 of 81 (0.901) | -0.01 / 0.19 / 0.877 | -0.07 / 0.05 / 0.951 | as rho_geo | 0.901 (0.115) | 0 / 0 |
| 2.5 to 4 | 15 | -0.09 / 0.23 / 96 of 120 (0.800) | +0.30 / 0.28 / 0.725 | +0.02 / 0.31 / 0.775 | as rho_geo | 0.925 (0.154) | 0 / 0 |
| 4 to 8 | 18 | -0.23 / 0.04 / 108 of 136 (0.794) | -0.17 / 0.04 / 0.853 | -0.19 / 0.04 / 0.816 | -0.22 / 0.05 / 0.794 | 0.919 (0.205) | 3 / 0 |

**The two caps.**

- rho_geo x E_perp / 1.41: 16 %, 50 %, 84 % points and largest value 0.14, 0.42, 0.90, **1.218**
  (`hier116-D027`, X = 6.49). PE binds on `hier116-D027`, `D036` and `D046` (X above 5, q_out from
  0.20 to 0.28), moves their x from -0.20, -0.20, -0.23 to -0.11, -0.16, -0.20, and changes no
  near pair. It would bind on no orbit for a constant above 1.72.
- rho_geo / N3: 0.30, 0.52, 0.74 and largest value **0.824** (`hier114-P4`, X = 7.17). PN binds on
  no orbit for any c_N of the list, and would bind on some orbit only for c_N below 0.824. By
  band, the largest rho_geo / N3 is 0.47, 0.80, 0.63, 0.82.
- Rule 3(a) of `LOGBOOK.md` entry 16 on this set: neither cap lowers the share of near pairs right
  (difference 0.000 for PE and for PN at every c_N).

**Can the set inform ranking?** Standard deviation of log10 rho_50: 0.323 (16 % to 84 % range
0.39 decades). Sampling error of one radius: 0.039 decades from resampling the 32 neighbours of
each rung, 0.036 from the two halves of 16 neighbours. So 98 % of the variance of log10 rho_50 is
not sampling error. But the spread is ordered by X: rank correlation of rho_50 with X alone +0.90;
rank correlation of rho_geo with rho_50 after removing X +0.65 (rho_S2 +0.49, rho_cov x 0.637
+0.60); inside the bands the standard deviation of log10 rho_50 is 0.18, 0.52, 0.08, 0.07, and
the 0.52 of the second band rests on two orbits near a line of order 3. rho_geo shuffled among the
orbits keeps 0.667 of the near pairs (95 % of shuffles 0.631 to 0.704), against 0.805 unshuffled
and 0.828 for one refitted radius. Reading: the set tests the level of a radius along X; on a
fresh sample of this family one refitted radius is expected to do as well as the primary on near
pairs, and inside the bands above X = 2.5 better.

**Linearly unstable orbits** (7; mu from 1.010 to 1.086). Largest share of regular-and-near
neighbours at any rung: 0.03 to 0.28 for five orbits; 0.625 (`hier116-U026`, mu = 1.023) and 0.5
(`hier116-U027`, mu = 1.010), both at rho = 0.0422. For these two the share is 0 at every rung up
to 0.01 (the neighbours end in a close approach or an escape) and between 0.28 and 0.62 from
0.0316 to 0.075. The rule "not regular" is right for 152 of 154 (orbit, rung) pairs.

## 8. Diagnosis of the trend along X (task 5)

rho_geo does not miss by the level bar of the task (|median x| = 0.12), but x has a clear trend
with X, so the diagnosis was run. It reads stored tables only and proposes no tuned number. All
numbers: `diagnosis.md`, `diagnosis.json`.

1. **Too strict close to the line 2 omega_2 = 1 (X below 1.5).** For the 8 orbits there whose
   rho_geo comes from that line (order 2, at 0.006 to 0.050 turns), x is +0.10 / +0.19 / +0.41
   (16 %, 50 %, 84 %); with no line fraction it is -0.20 / -0.11 / +0.11. The neighbours stay
   regular out to about the distance at which the linear change of the angle reaches the line
   itself, not a quarter of the way.
2. **Too strict close to two lines of order 4 that combine both angles with the same sign (X near
   3.1).** The 4 orbits whose rho_geo comes from 2 omega_1 + 2 omega_2 = 1 or
   omega_1 + 3 omega_2 = 1 have x from +0.14 to +0.71, and measured radii (0.094 to 0.149) like
   those of their neighbours in X. The family has Krein signs (+1, -1); rho_geo does not use the
   signs when it decides which lines count. An observation on 4 orbits, not a tested rule.
3. **Too generous for X from 4 to 8 by a nearly constant factor.** x = -0.29 / -0.23 / -0.20 over
   18 orbits (rho_50 0.18 / 0.23 / 0.25; rho_geo 0.33 / 0.39 / 0.40). No line of order 4 or less
   is near: rho_geo takes its value from a line 0.30 to 0.73 turns away, and its fraction of that
   distance is a change of the stability angle of 1.2 to 1.5 times the slower angle itself.
4. **Neither cap sees part 3.** There eps2 at rho_geo is 0.58 to 0.87 and eps3 0.47 to 0.59; E_perp
   is 3.1 to 3.7 and N3 0.46 to 0.55. The neglected terms of the change of variables are not
   large where the extrapolation of the angles is.
5. **Horizon: no.** 8,000 against 2,000 periods: -0.033 to -0.010 decades on 8 orbits, no larger
   for the orbits with about 10 beats than for those with more than 100. 2,000 against 1,000
   periods on 53 orbits: median -0.016, one orbit -0.33 (`hier116-D018`).
6. **Beats: not separable from X.** Rank correlation of the beats with X -1.00; with x after
   removing X -0.10.
7. **What ends the lost neighbours** (rungs within half a decade of rho_50; 6,552 lost of 12,992):
   4,135 close approaches (1,584 of the inner pair, 2,551 of the outer body with an inner body),
   609 escapes, 1,801 reach 2,000 periods and are chaotic by MEGNO. Those that end early do so
   after 9 / 45 / 323 periods. For X from 4 to 8, 755 of 1,218 close approaches are of the inner
   pair.
8. **Level shift of the sampler.** At the rung nearest rho_50 it is 0.014 to 0.027 for X from 1 to
   1.5 and 0.062 to 0.087 for X from 4 to 8 (above 0.1 for 2 orbits). Inside that rung the draws
   with the larger level shift tend to be the ones that are lost (area under the ROC curve
   0.56 / 0.79 / 0.90 over orbits). At distances near 0.2 the draw is not a small isotropic
   displacement, and part of the measured radius there may describe the sampler.

**What the data support.** On this family the resonance reach of order 4 or less is right in
level where a low-order line of one angle is at a moderate distance (X from 1.5 to 4, without the
four orbits of part 2), too strict by about a factor 1.5 where the line 2 omega_2 = 1 is very near,
and too generous by a factor 1.7 where no line is near and the radius comes from a far line. The
third part is a limit of validity of the same truncated series, but of the linear change of the
angles with action, not of the size of the change of variables; neither E_perp nor N3 measures it.
The data do not identify what bounds the regular region for X from 4 to 8 (the measured radius is
then about 0.2 of the orbit's size, where the level shift of the draws is no longer small).

## 9. Deviations from the task, and choices

- **Second draw.** The main draw met no linearly unstable orbit, so all 6 linearly unstable draws
  come from the second draw (X in [1.05, 1.25]), as the task allows. The 22 linearly stable
  members examined in that draw are on the exclusion list and were not measured.
- **Out-of-scope linearly stable draws** would have been kept, measured and reported apart; none
  occurred.
- **Pilot orbits.** Topped up as asked: 16 stored and 16 new neighbours per rung. The stored 16 of
  different rungs share random directions where the pilot stages share a rung index (a correlation
  between rungs, not a bias of a share); the new 16 are independent of everything stored.
- **Step 4 ran with 7 worker processes**, so that tables and scores could be made beside it within
  the limit of 8 processes.
- **Step 5 of the task was run although |median x| is 0.12**, because of the trend with X.
- **Added readings**: rho_self, rho_geo with no line fraction and rho_tw, all from the hashed file;
  the quadratic analogue N2 = 1 / (h2_max sqrt(kappa_exact)) is in the hashed file and was not
  scored.
- **The term behind h2_max and h3_max** is read from the full table of
  `rfi.normal_form.birkhoff`, which needs one more call of `rfi.normal_form.analyse` per orbit; the
  two maxima equal the stored ones to 1e-9.
- The record of each new neighbour keeps the linear excursion of label v2 (experiment 114 dropped
  it for blindness).

## 10. Limits, and the weakest points of this work

- **The upper half of the set measures radii near 0.2 of the orbit's size**, where the level shift
  of the draws is 0.06 to 0.09 and goes with being lost. The overshoot of rho_geo for X from 4 to 8
  is measured there. How much of it belongs to the sampler was not separated (it would need draws
  made in another way, which the frozen worker does not offer).
- **The diagnosis is descriptive.** Parts 1 to 3 are associations with the line that gives rho_geo
  its value, on 8, 4 and 18 orbits. No variant of rho_geo was computed beyond the readings that
  were in the hashed file, and no trajectory was integrated again.
- **The set is ordered by X.** It tests level along X; it cannot show that a rule ranks orbits
  better than X does, and one refitted radius scores as well as the primary.
- **The linearly unstable orbits come from one corner** (X from 1.07 to 1.19, q_in from 0.21 to
  0.30) and are weakly linearly unstable.
- **32 neighbours per rung, eighth decades around the fall.** A radius is known to about 0.04
  decades; the near-pair counts of one orbit rest on about 8 rungs.
- **The 8,000-period check** covers 8 orbits and the rungs around each fall.
- The predictions of the 5 linearly stable pilot orbits were written after their radii were known.
- K and m were found by one calculation (`g06_primitive.py`; K = 1 for every orbit); the second
  calculation that `frozen_candidates.md` asks for before a freeze was not made here.
- Intervals from resampling treat the orbits as independent; they come from a smooth
  three-parameter family.
- While waiting for step 3, five shell loops of mine that polled for the end of the pool did not
  stop by themselves; I stopped them by process id. They ran no computation.

## 11. Files

`experiments/116_hier_dev/`

| File | Content |
|---|---|
| `h_lib.py` | guards, imports, the seeded draws, the ladder, share curves, the neighbour worker |
| `h_predict.py` | everything predicted for one orbit; N3, PN |
| `h_score.py` | x, half width, near pairs, one refitted radius, rank correlations, sampling error of a radius |
| `h01_draw.py` to `h07_diagnose.py` | the steps of section 5 |
| `test_hier_dev.py` | 13 tests |

`results/116_hier_dev/`

| File | Content |
|---|---|
| `dev_list.json`, `dev_exclusion_list.json` | the 76 examined draws and the 6 pilot orbits; the exclusion list for the frozen pipeline |
| `dev_prep.jsonl`, `dev_mu.json` | frozen preparation rows of the 60 kept orbits; mu |
| `dev_predictions.json`, `dev_predictions.sha256` | predictions, hashed before the neighbour runs |
| `dev_neighbours.jsonl`, `dev_run.json`, `h03_console.log` | 40,128 neighbour records of this experiment; run record |
| `dev_horizon_neighbours.jsonl`, `dev_horizon.json`, `h04_console.log` | the 8,000-period check |
| `dev_orbit_table.csv`, `dev_share_curves.csv`, `dev_neighbour_table.parquet` | the tables of section 6 |
| `scores.md`, `scores.json` | section 7 |
| `diagnosis.md`, `diagnosis.json` | section 8 |
