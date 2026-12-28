# Experiment 114: blind rehearsal of one more family for round 3 (hierarchical orbits)

**Status: DEVELOPMENT PHASE (iteration round 3 of 4, before the freeze). Nothing here is frozen and
nothing here is a test result.** Written 26 December 2026 by a research agent for the coordinator.
Paths are relative to the campaign folder `investigations/rf-influence-v1`. Units: G = 1.

**The rehearsal is blind.** For no orbit of the two families of this experiment was a prediction of
the size of the regular region computed, stored or printed, and no measured radius was compared with
anything computed from the orbit. Section 3 says how that was kept and where it has a qualification.

## 0. The result in short

1. **Family 1 (retrograde hierarchical orbits, here `hier114`) is handled by the campaign's
   code without any change, but it is NOT a family that the design of the rule has not seen.** Every
   one of the 64 prepared development records of the catalogue family `liliao_large/roadmap_case1`
   (the 48 measured orbits of set R3 and 16 more) is three circuits of a member of `hier114` at one
   fixed nominal period ratio, X = 1.8276: the scale-free period, the ratio of smallest to largest
   pair distance and both stability angles agree to 1.3e-13 or better (section 5). The proposed test
   set D is drawn from the same catalogue family. The second catalogue family of the development
   data (`roadmap_case2`, sets R4, pilot2, proposed set C2) also has an inner pair and an outer body
   that turn in opposite senses, with a different kind of orbit.
2. `hier114` was still rehearsed in full (sections 4 to 9), because that was done before the
   identity was found. Blind pilot, five linearly stable orbits: measured radii from 0.081 to 0.20,
   a spread of 0.40 decades.
3. **The one fallback the task allows was therefore used: the same construction with the outer body
   turning in the same sense as the inner pair (prograde, here `hpro114`), sections 11 to 14.** The
   campaign's code handles it as well. No development record examined is a member (the two catalogue
   families with a hierarchy are retrograde). Blind pilot, five linearly stable orbits: measured
   radii from 0.012 to 0.26, a spread of 1.3 decades.
4. Recommendation (section 14): use `hpro114` as the set that tests transfer to a family not seen in
   development; do not describe `hier114` in that way.

## 1. Purpose

Round 3 will test a yes/no rule: "a cloud of neighbours at distance rho from a repeating planar
three-body orbit is regular over the measurement horizon exactly when the orbit is linearly stable
and rho <= rho_pred", with rho_pred computed from the orbit alone (`LOGBOOK.md` entry 14). The pilot
of the elliptic Lagrange family (experiment 111) compared predictions with measured radii and so
turned that family into development data. This experiment prepares one more family, generated
without any catalogue, for a test of transfer, and keeps it blind:

a. a generator with a pilot list and a seeded test list;
b. feasibility on a coarse grid that is disjoint from both lists;
c. a blind pilot of the ladder of distances;
d. a recommendation: region, ladder, neighbours per rung, expected number of usable orbits, cost,
   and the conditions under which the set must be declared uninformative.

## 2. Terms

- **Repeating orbit.** A three-body motion that returns to its starting state after one period T.
  **Relative periodic orbit:** it returns after T up to a rotation of the whole system by a fixed
  angle theta, x(T) = R(theta) x(0); it repeats in a rotating frame. T is then the **relative
  period**.
- **Hierarchical orbit.** Two bodies (the **inner pair**, here bodies 2 and 3) stay close to each
  other and the third (the **outer body**, body 1) moves around the pair on a wider path.
  **Retrograde:** the outer body turns in the opposite sense to the pair. **Prograde:** in the same
  sense.
- **Two-circle guess.** The starting state built from two circular Kepler motions. **X**, the
  **nominal period ratio**, is the revolution time of the outer circle over that of the inner one in
  this guess. It fixes theta exactly (retrograde: theta = -2 pi / (X + 1); prograde:
  theta = +2 pi / (X - 1)); the period ratio of the converged orbit differs a little from X.
- **q_in, q_out.** q_in = m3 / m2 (lighter over heavier body of the pair); q_out = m1 / (m2 + m3)
  (outer body over the pair). Masses are scaled so that m2 + m3 = 1.
- **Closure error.** Largest difference between the state after one relative period, rotated back by
  theta, and the starting state (`rfi.dynamics.closure_error`).
- **Linearly stable.** Verdict "stable" of labeller A (`src/rfi/labels.py`): small displacements in
  the plane do not grow exponentially, to lowest order. **mu**: the largest modulus of a multiplier
  (growth factor of a small displacement per relative period); mu = 1 for a linearly stable orbit.
- **Stability angles (omega_1 <= omega_2).** The two rhythms at which a slightly displaced neighbour
  circles the orbit, in turns per relative period, stored in (0, 1/2). **Krein sign:** +1 or -1 per
  angle. **Beats:** the number of turns of the difference omega_2 - omega_1 within the horizon.
- **Twist status "ok".** The frozen thresholds of `rfi.normal_form.apply_thresholds` are met: no line
  of order <= 4 nearer than 1e-4 and a relative error estimate below 1e-3. **Line of order n:** a
  whole-number combination k1 omega_1 + k2 omega_2 = whole number with |k1| + |k2| = n.
- **K.** The number of circuits of a shorter orbit that a record makes (1 for a record that is not a
  multiple cover), found by `experiments/105_refine_geometry/g06_primitive.py`.
- **In scope.** The scope condition of round 3, from the orbit alone: linearly stable, twist status
  "ok", not exactly on a line of order <= 4, both stability angles at least 0.003 from 0 and from
  1/2, and at least 20 turns of the slower angle within the horizon.
- **Neighbour, rung, ladder.** A neighbour is a motion started at distance rho from the orbit in the
  scale-free norm of `src/rfi/neighbourhood.py` (rho = 1 is roughly the size of the orbit). A rung is
  one distance, the ladder the list of rungs.
- **Level shift.** After drawing a displacement the sampler moves the neighbour onto the energy and
  angular-momentum level of the orbit; the level shift is the size of that correction divided by
  rho. A draw is isotropic only when it is small.
- **Regular and near (label v2).** Candidate "c" of `experiments/100_label_repair/label_v2.py`,
  unchanged: the neighbour reaches the horizon without escape, close approach or step limit, its
  energy error is at most 1e-9, its MEGNO (a chaos indicator) is at most 3, and its excursion is at
  most 3 times the excursion of the linearised motion of the same displacement.
- **Share, rho_50, fall.** Share: the part of a rung's neighbours that are regular and near. rho_50:
  the distance at which the share falls through 1/2 going up the ladder, interpolated in log rho
  (`rfi.neighbourhood.regular_radius`; code 0 inside the ladder, -1 below it, +1 above it). Fall: from
  the last rung with share at least 0.9 to the nearest later rung with share at most 0.1.
- **Grid point, pilot orbit, test candidate.** Three disjoint kinds of family member: points of a
  regular grid, the 6 members of `pilot_list()`, the members of `test_list()`.

## 3. What was read and what was not; how the rehearsal was kept blind

Computed on grid points and pilot orbits (never on a test candidate): the orbit itself (Newton
refinement, closure), the labeller's verdict and margin, the stability angles and Krein signs, the
twist status with its error estimate, K, the scope condition, the orbit scales and integration
steps, the level shift of sampler draws, and mu (which label v2 needs). On pilot orbits also
neighbour runs. On test candidates: the orbit only (refinement, closure and the identity check of
section 4), so that `test_list()` can return records.

Not computed, for any orbit of either family: `rho_geo`, `rho_S2`, `rho_cov`, `rho_self`, any radius
built from the linearised excursion per unit displacement, the round-1 scores S1 to S5.

How this is kept in code (`u_lib.py`):

- The frozen preparation worker `run_regular_test.prep_work` is called unchanged in a process in
  which the two functions that turn the twist into scores (`rfi.normal_form.scores`,
  `run_regular_test._s2_detail`) are replaced by stubs that return nothing. Of the twist result only
  the fields `TWIST_KEEP` leave the worker (status, angles, Krein signs, distance to the nearest
  line, error estimates). A test checks, on one seen pilot orbit of the Lagrange rehearsal, that the
  kept fields are equal to those of the frozen worker with its scores.
- Label v2 needs, per neighbour, the excursion of the linearised motion. It is computed, used for
  the label and dropped: neighbour records hold the label and not that number.
- No function of `experiments/106_refine_judge/candidates.py` that returns a radius is called; only
  its scope function `sits_on_a_line`.
- `guard_not_test` refuses test candidate ids in every function that computes a stability quantity
  or runs a neighbour. Tests check that no result file names a test candidate (except the stored
  lists themselves) and that no result file holds a prediction field.

**Qualification 1.** The frozen twist function `rfi.normal_form.analyse` forms, inside itself, the
twist matrix and the action at which each resonance would be reached, which are the ingredients of
the round-1 score S2. They are needed for the status "ok" and cannot be switched off without editing
a frozen file. They are discarded inside the worker and were never stored or printed.

**Qualification 2.** Because `roadmap_case1` is a slice of `hier114` (section 5), the development
files of the campaign already hold predictions and measured radii for members of `hier114` at
X = 1.8276 (sets R3 and pilot1). I did not read those predictions. I did read, after the identity was
found, the measured radii of R3 (column `rho50_v2_final` of `results/104_dev_master/dev_orbits.csv`)
as a check of my own measurement (section 8): a comparison of measured with measured.

Read: the frozen code and configuration (imported, never edited); the development code named in
`u_lib.py` (label v2, `g06_primitive.py`, `candidates.sits_on_a_line`); for section 5 the stored
preparation rows of the development sets R3 and R4 (`results/090_replication/R3/prep.jsonl`,
`R4/prep.jsonl`, 64 rows each) and the per-set summary of `results/104_dev_master/dev_orbits.csv` (masses, angles,
Krein signs, measured radii; no prediction column was printed); one stored row of
`results/111_lagrange_rehearsal/pilot_prep.jsonl` in a test.

Not read, not done: no catalogue was loaded; `RFI_UNSEAL_LOCKBOX` was never set; no file under
`data/*/sealed/` was opened; the candidate lists of experiments 102 and 110 and
`lagrange_family.test_list()` were not opened; no file of experiments 080, 110, 111, 112 or of
`src/rfi` was edited. **No paper was opened.** The names "Broucke, Hadjidemetriou, Henon" come from
the task text and from `data/liliao_large/PROVENANCE.md`, which reports that the catalogue's paper
calls both `roadmap` families "BHH satellite" orbits.

**Earlier contact of the campaign with hierarchical orbits** (for the reader who weighs the word
"unseen"): (a) two of the three catalogue families of the development data, see section 5;
(b) experiment 071 (round 1) ran the frozen pipeline on benchmark records, among them one prograde
and one retrograde hierarchical orbit with masses (1, 1, 0.01) and separation ratio 5, with twist,
round-1 scores and neighbour runs at up to 200 periods
(`results/071_regular_pilot_verify/portability/benchmarks_analysis/tables.md`); (c) the label
audits of experiments 010 and 011 used the four hierarchical benchmark records. The design of the
rule (experiments 101 to 106) used the 441 development orbits only.

## 4. Family 1, `hier114` (retrograde): generator and checks

`unseen_family.py`. A member is given by (q_in, q_out, X). Construction in the convention of the
catalogue `data/liliao_large`: at t = 0 the bodies are on the x axis with velocities along y,
r2 - r3 = (1, 0), body 1 at x1 > 1, centre of mass at rest at the origin. The two-circle guess is
corrected by the campaign's own refinement `rfi.continuation.CollinearProblem(theta, "half")`
(unknowns x1, v1, v2, T; theta held), the refinement the frozen pipeline applies to catalogue records
of this convention. A converged solution is accepted only if it is the intended orbit: over T / 2
the pair turns by exactly pi + theta / 2 and the outer body by exactly theta / 2, and the outer body
stays farther from the pair's centre of mass than the pair's own separation.

**The campaign's code accepts orbits that close only up to a rotation.** `slim_rec`, `label_work`,
`prep_work`, `rfi.neighbourhood.prepare_orbit`, the twist code and `g06_primitive.py` take the field
`relative_rotation`; the catalogue families `roadmap_case1` and `roadmap_case2` are stored that way.
No change was needed.

| Check | Result | Source |
|---|---|---|
| Newton iteration, 640 region grid points | converged and accepted for 640 of 640, in 3 to 7 iterations | `results/114_unseen_family/grid_summary.json`, key `region` |
| Closure error over the full relative period, grid | median 2.2e-15, largest 1.1e-14 | same |
| Same, 1,200 test candidates | accepted 1,200 of 1,200; median 2.3e-15, largest 1.2e-14 | `lists_summary.json` |
| For comparison: closure of catalogue records | 4e-11 to 9e-11 as stored for the `roadmap` families (`data/liliao_large/PROVENANCE.md`); bound of the frozen pipeline 1e-12 (`config_lockbox.json`, `refine.closure_bound`) | |
| Frozen preparation | never attempts its own refinement (closure below its bound for 640 of 640) | `grid.jsonl`, field `refine_attempted_by_prep` |
| Below the region (X from 0.70 to 0.98, 28 points) | accepted 0, 1, 1, 2, 3, 4, 4 of 4 at X = 0.70, 0.75, 0.80, 0.85, 0.90, 0.95, 0.98: the iteration starts to land on other orbits, which the identity check rejects | `grid_summary.json`, key `edge_by_X` |

## 5. `hier114` is not unseen: `roadmap_case1` is a slice of it

`u07_identity.py`, result `results/114_unseen_family/identity_roadmap.json`. Development data only:
the 64 rows of `results/090_replication/R3/prep.jsonl` (the 48 measured orbits of R3 and 16 more
records that experiment 090 prepared while walking its list) and the 64 rows of `R4/prep.jsonl`. The
candidate lists of round 3 exclude every record named in an earlier result file
(`experiments/102_round3_sets/README.md`; `experiments/110_round3_test/r3_sets.py`), so none of these
rows is a reserved orbit.

`LOGBOOK.md` entry 14 records that every record of `roadmap_case1` is three circuits of a shorter
orbit. For each of the 64 records I integrated the stored reference state over one third of its
period, built the member of `hier114` with the same masses and rotation angle, and compared three
quantities that do not depend on scale, orientation or starting phase:

| Quantity | Result for the 64 records |
|---|---|
| Close pair | bodies 2 and 3 for 64 of 64; the outer body turns in the opposite sense for 64 of 64 |
| Closure at one third of the period | at most 7.0e-13 |
| Nominal period ratio from the outer body's turn | X = 1.827569 for every record (rotation at one third of the period: (theta + 2 pi) / 3 = 2.2221 rad) |
| Member of `hier114` with the same masses and X | built and accepted for 64 of 64 |
| Scale-free period, member against record / 3 | largest relative difference 4.9e-14 |
| Smallest over largest pair distance | largest difference 1.2e-13 |
| Stability angles, member against the record's angles of the shorter orbit | largest difference 8.3e-14 (64 of 64 records have stored angles) |
| Mass ratios | q_in from 0.27 to 0.99, q_out from 0.022 to 0.52; inside the region box of section 6 for 12 of 64 |

So these records of `roadmap_case1` are members of `hier114` with X = 1.8276, stored as three
circuits and as mirror images. The development master table holds 48 (R3) and 31 (pilot1) records of
this catalogue family (the 31 were not put through this comparison; they have the same rotation
angle, `results/104_dev_master/dev_orbits.csv`), the rule that counts resonance lines on the shorter
orbit was introduced for them (`LOGBOOK.md` entry 14), and the proposed test set D consists of
further records of the same catalogue family.

The other catalogue family, `roadmap_case2` (64 records: the 48 measured orbits of R4 and 16 more):
the close pair is again bodies 2 and 3 for 64 of 64; per period the pair turns 2.9983 turns one way
while the outer body turns 1.0017 turns the other way, and the pair's separation varies by a factor
of 2.1 to 4.3 over the period (smallest over largest separation from 0.23 to 0.47). These are not
members of `hier114` (K = 1, and the pair's separation is far from constant), but they are orbits
with a retrograde hierarchy. No member was built for them.

Consequence: a test on `hier114` is a test of transfer **along the period ratio inside a family of
which the design has seen one slice**, not a test on an unseen family.

## 6. `hier114`: feasibility grid, region and lists

`u02_grid.py`; `results/114_unseen_family/grid.jsonl`, `grid_summary.json`. Region grid: cell
centres of a 4 x 4 x 40 partition of q_in in [0.20, 0.60], q_out in [0.20, 0.80], log X in
[log 1, log 8] (640 points). Edge scan: 56 points below and above. No neighbour was run except one
per 8th region point for its cost.

| Question | Answer (640 region points unless said otherwise) |
|---|---|
| Convergence of the refinement | 640 of 640 |
| Linearly stable | 628 (98.1 %); linearly unstable 12 (1.9 %), all with X from 1.08 to 1.20 and q_in = 0.25 or 0.35; mu from 1.004 to 1.064 per period; 0 undecided (every verdict decided by margin, error at most 8.8e-11) |
| K | 1 for 628 of 628 (smallest mismatch of the state at T / K, K = 2..6: 0.71) |
| Twist status | "ok" for 627 of 628; one "near_resonance" (a line of order 4 at distance 9.5e-5); relative error of the twist at most 6.1e-12 |
| Krein signs | (+1, -1) for 628 of 628 |
| Stability angles | both near 1 / (X + 1): omega_1 from 0.113 to 0.410, omega_2 from 0.116 to 0.498; **omega_2 - omega_1 from 0.0028 to 0.118, median 0.020**, so every member lies close to the line omega_1 = omega_2 (order 2); it is the nearest line of order <= 4 for 375 of 628 |
| Distance of an angle from 0 or 1/2 | from 0.0018 to 0.24, median 0.15; 5 points within 0.003 of 1/2 (all at X below 1.09) |
| Turns of the slower angle in 2,000 periods | 225 to 819 |
| Beats of the two angles in 2,000 periods | 5.6 to 236, median 41; 5.6 to 8.9 (median) in the band X from 6 to 8 |
| **In scope** | **622 of 640 (97.2 %)**; out of scope: 12 linearly unstable, 5 by an angle near 1/2, 1 by the twist status |
| Level shift (median of 8 draws) | at rho = 0.01: median over points 0.0031, largest 0.014; at rho = 0.1: 0.031, largest 0.13. The campaign recorded at most 0.05 at rho = 0.01 for its catalogue orbits (`experiments/050_o3_dev/README.md`) |
| Integration steps per relative period | 15 to 36; 32 samples per period for every point |
| Cost of preparation | median 0.19 CPU s per orbit |
| **Cost of one neighbour run of 2,000 periods** (80 points) | **median 0.56 CPU s**, 95 % point 0.73, largest 0.76 |
| Above the region (edge scan) | twist status "ok" for 4 of 4 up to X = 32; "near_resonance" for 2 of 4 at X = 48 and 4 of 4 at X = 64 (omega_2 - omega_1 falls below 1e-4) |

Region (`unseen_family.REGION`): **q_in uniform in [0.20, 0.60], q_out uniform in [0.20, 0.80], X
uniform in log X in [1.0, 8.0]**. Reasons. Masses: the largest mass share is 0.39 to 0.69 over the
1,200 candidates (the Lagrange region has it above 0.95) and the largest over the smallest mass is
1.67 to 5.0, so no candidate is near three equal masses; two of the three masses can be equal (the
outer body can equal a body of the pair). X >= 1.0: the smallest value at which the refinement gave
the intended orbit for every grid point (it starts to fail below 0.95). X <= 8.0: beyond it the two
stability angles make fewer than about 5 beats in 2,000 periods, so the slowest motion of the
linearised neighbourhood is not resolved by the horizon; the scope condition does not see this,
because it counts turns of the slower angle only. The X limit is a judgement.

Lists. One stream `numpy.random.default_rng(20270101)`. Draws 0 to 1,199 are `test_list()` (ids
`hier114-T0000` to `T1199`, in draw order); draws 1,200 to 21,199 are a pool from which
`pilot_list()` takes, for each of 6 targets written in the code, the nearest draw. 1,200 candidates
and not 300 because linearly unstable members are rare: about 22 are expected among 1,200, and the
16th about at candidate 850. Smallest distance in the unit box between a test candidate and a pilot
orbit 0.031, and a grid point 0.0060 (`grid_summary.json`). SHA-256 of the 1,200 x 3 parameter array:
`bc639b91db7f5a465906c6140f4eb733d4e6b29d1a5b242f23cc8e55cf943bd4`. `test_list()` reads a stored copy
of the refined records, `results/114_unseen_family/test_list_records.json` (SHA-256
`11838e618c8caca0fd8e8804be0087979cd857d549f0729ecad4da951be17aec`, checked on every call), and
refines again when the file is absent or different (7 seconds).

## 7. `hier114`: the pilot orbits (now seen)

`u03_pilot_prepare.py`; `pilot_scope.json`. Targets placed by hand from the grid (verdict and scope
only), before any neighbour run of a list member.

| Orbit | q_in | q_out | X | Verdict | mu | In scope | Angles | Krein signs | K |
|---|---|---|---|---|---|---|---|---|---|
| P0 | 0.457 | 0.353 | 1.216 | linearly stable | 1 | yes | 0.3921, 0.4811 | +1, -1 | 1 |
| P1 | 0.291 | 0.646 | 1.846 | linearly stable | 1 | yes | 0.3385, 0.3815 | +1, -1 | 1 |
| P2 | 0.552 | 0.497 | 2.574 | linearly stable | 1 | yes | 0.2703, 0.2963 | +1, -1 | 1 |
| P3 | 0.244 | 0.287 | 4.016 | linearly stable | 1 | yes | 0.1963, 0.2062 | +1, -1 | 1 |
| P4 | 0.395 | 0.692 | 7.172 | linearly stable | 1 | yes | 0.1215, 0.1260 | +1, -1 | 1 |
| P5 | 0.249 | 0.616 | 1.137 | linearly unstable | 1.0496 | no | - | - | 1 |

P1 lies next to the slice X = 1.8276 of section 5; this was not known when the targets were placed.

## 8. `hier114`: measured radii, ladder, horizon, cost

`u04_pilot_neighbours.py`, `u05_pilot_analyse.py`, `u06_pilot_horizon.py`; tables in
`results/114_unseen_family/pilot_tables.md`. Frozen run settings, 2,000 periods, 16 neighbours per
rung, label v2. Three stages: half decades from 1e-5 to 1 (1,056 runs), quarter decades from 1e-3 to
1 (1,248 runs), eighth decades from 0.0316 to 0.562 (1,056 runs). The stages are not independent
samples: the sampler's draw depends on the orbit, the index of the rung and the number of the
neighbour, so the same 16 directions are placed at other distances. Where two stages have the same
rung at the same index (0.1) the 96 runs are the same neighbours and gave the same labels, 96 of 96.

| Orbit | X | rho_50, half decades | quarter decades | eighth decades | Geometric mean | Fall in eighth decades | Level shift at the rung nearest rho_50 |
|---|---|---|---|---|---|---|---|
| P0 | 1.22 | 0.073 | 0.085 | 0.087 | 0.081 | 0.0562 to 0.178 | 0.025 |
| P1 | 1.85 | 0.114 | 0.107 | 0.104 | 0.108 | 0.0562 to 0.178 | 0.026 |
| P2 | 2.57 | 0.170 | 0.147 | 0.162 | 0.159 | 0.075 to 0.237 | 0.050 |
| P3 | 4.02 | 0.178 | 0.178 | 0.196 | 0.184 | 0.1 to 0.316 | 0.060 |
| P4 | 7.17 | 0.193 | 0.211 | 0.205 | 0.203 | 0.1 to 0.422 | 0.125 |

- **Every share is 1.00 at every rung up to 0.0316** for the five linearly stable orbits, in all
  three stages. The radii lie between 0.07 and 0.21: **a spread of 0.40 decades** over the five
  orbits (standard deviation of log10 0.17). The largest difference between stages for one orbit is
  0.07 decades.
- Check against development data (measured against measured): the 48 orbits of R3, which are members
  at X = 1.8276 measured over 2,000 of their periods (6,000 relative periods of the shorter orbit),
  have rho_50 from 0.049 to 0.178, median 0.133 (`results/104_dev_master/dev_orbits.csv`, column
  `rho50_v2_final`); P1, at X = 1.846, has 0.104 to 0.114.
- **The falls are about half a decade wide** (0.50 to 0.63 decades in eighth decades). Quarter
  decades leave only one rung strictly inside the fall of P0 and of P4; eighth decades leave 3 or 4.
- Every neighbour is lost at rho = 0.562 and at rho = 1. Neighbours are lost mostly by a close
  approach (318 of the 431 lost runs of the five linearly stable orbits in the eighth-decade stage),
  then by the chaos indicator (68) and by escape (44). "Regular but not near": 0 runs in that stage.
- **Linearly unstable pilot orbit P5** (mu = 1.0496): share 0.00 at every rung from 1e-5 to 0.0178;
  up to rho = 0.01 the neighbours end in a close approach or an escape after 130 to 260 periods on
  average. At single larger rungs
  some neighbours are regular and near: at most 5 of 16 (rho = 0.0316 in the quarter-decade stage,
  0.0422 in the eighth-decade stage). The share stays below 1/2 at every rung of every stage.
- **Horizon.** The neighbours of the eighth-decade stage followed for 8,000 periods (880 runs; the
  labels at 2,000 periods reproduce the 2,000-period runs, 880 of 880): rho_50 at 8,000 against 2,000
  periods changes by 0.000, -0.018, 0.000, -0.041, -0.012 decades for P0 to P4. At 1,000 against 2,000
  periods the largest change is 0.06 decades. The radii have settled on these five orbits.
- **Cost** (`pilot_summary.json`, key `cost`): 0.63 CPU s per neighbour that reaches 2,000 periods
  (95 % point 0.81, largest 1.44); the linearised motion for the label adds 0.077 s; preparation
  0.28 s per orbit. All 3,360 pilot runs of the three stages: 0.44 CPU hours with the label; the
  horizon check 0.53 CPU hours with the label.

## 9. `hier114`: what a set on this family would look like

Only if the coordinator wants a set for transfer along the period ratio inside a seen family.

1. Region and list: section 6, unchanged; `test_list()` in draw order.
2. **Ladder, 22 rungs:** half decades from 1e-5 to 3.16e-4 (4 rungs), quarter decades from 1e-3 to
   0.0178 (6), eighth decades from 0.0316 to 0.562 (11), and 1. The rungs below 0.0316 gave share 1.00
   for every linearly stable pilot orbit; they are kept for members near the border of linear
   stability, which the pilot did not sample.
3. 32 neighbours per rung, 2,000 periods.
4. Expected: 97 % of candidates in scope (about 1,166 of 1,200; the 64th after about 66 candidates);
   about 22 linearly unstable among 1,200, so the quota of 16 is reached near the end of the list or
   not at all (the grid share 1.9 % rests on 12 points).
5. CPU: 393 s per in-scope orbit from the pilot means; **64 + 16 orbits about 7.2 CPU hours**, 11.1
   if every run went to 2,000 periods (a linearly unstable orbit with mu near 1.004 may do that).
6. **Expected to be uninformative for ranking:** the five pilot radii span 0.40 decades and R3 spans
   0.56 decades (0.049 to 0.178), so one radius for every orbit will be hard to tell from a rule that
   ranks. What such a set can show is the level of the measured radius against a prediction.
7. X = 1.8276 +- a margin should be cut out of the region, or the set described as overlapping D.

## 10. How to run

From the campaign folder. `-B` keeps Python from writing bytecode folders. At most 2 worker
processes. Family `hier114` is the default; **prefix every command with `RFI114_FAMILY=pro`** for the
fallback family `hpro114`, whose outputs go to `results/114_unseen_family/prograde/`. Run times on an
Apple M4 Pro while other agents were using the machine.

| Step | Command | Run time, `hier114` | Run time, `hpro114` |
|---|---|---|---|
| Lists (parameters only) | `.env/bin/python -B experiments/114_unseen_family/unseen_family.py` (or `unseen_family_pro.py`) | 1 s | 1 s |
| Stored test list | `.env/bin/python -B experiments/114_unseen_family/u01_lists.py` | 7 s | 22 s |
| Grid | `nice -n 5 .env/bin/python -B experiments/114_unseen_family/u02_grid.py --workers 2` | 260 s wall, 373 CPU s | 103 s wall, 204 CPU s |
| Pilot preparation | `.env/bin/python -B experiments/114_unseen_family/u03_pilot_prepare.py` (refuses once neighbour results exist) | 2 s | 2 s |
| Pilot neighbour runs | `nice -n 5 .env/bin/python -B experiments/114_unseen_family/u04_pilot_neighbours.py --stage half --workers 2`; then `--stage quarter` and `--stage eighth` (`hier114`) or `--stage fine` (`hpro114`) | 250 s, 299 s, 257 s wall | 323 s, 642 s wall |
| Horizon check | `nice -n 5 .env/bin/python -B experiments/114_unseen_family/u06_pilot_horizon.py --workers 2` | 960 s wall, 0.53 CPU hours | 2,152 s wall, 1.19 CPU hours |
| Pilot analysis | `.env/bin/python -B experiments/114_unseen_family/u05_pilot_analyse.py` (after the horizon check, whose table it includes) | 2 s | 2 s |
| Identity with the catalogue families (`hier114` only) | `.env/bin/python -B experiments/114_unseen_family/u07_identity.py` | 14 s | - |
| Tests | `.env/bin/python -B -m pytest experiments/114_unseen_family/test_unseen.py -q -p no:cacheprovider`; `RFI114_FAMILY=pro .env/bin/python -B -m pytest experiments/114_unseen_family/test_unseen_pro.py -q -p no:cacheprovider` | 13 tests, 3 s | 8 tests, 2 s |

The grid and the neighbour runs are resumable (finished lines are skipped). A different build of
heyoka or NumPy can change single neighbour runs (`REPLICATION.md` section 1); the stored test lists
protect the records of the test candidates against that.

## 11. Fallback family, `hpro114` (prograde): why, generator and checks

**Why a fallback.** The task names the prograde construction as the family to use if family 1
cannot be handled by the campaign's code. Family 1 can be handled; it failed on the other premise
of the task, that the design has not seen it (section 5). Using the fallback for that reason is my
judgement, and the coordinator may overrule it. Nothing in the retrograde pilot was used to set up
the prograde one except the code and the mass box.

`unseen_family_pro.py`. Same parameters, convention and refinement as section 4, with the outer
body turning in the same sense as the pair (theta = +2 pi / (X - 1); the relative period is now
longer than one revolution of the pair). The two-circle guess converges directly only for the larger
period ratios, so a member is built in two tries: Newton from the two-circle guess with steps
limited to 1; if that is not accepted, the orbit of the same masses at X = 12 is followed in X in
steps of at most 10 %, a refused step being halved. The same identity check (both turning angles now
counter-clockwise).

| Check | Result | Source |
|---|---|---|
| Members built, 640 region grid points (X from 3 to 16) | accepted 640 of 640 (430 direct, 210 by following in X) | `results/114_unseen_family/prograde/grid_summary.json` |
| Closure error over the full relative period, grid | median 4.0e-15, largest 2.1e-14 | same |
| Same, 600 test candidates | accepted 600 of 600 (292 direct, 308 by following); median 4.0e-15, largest 2.7e-14 | `prograde/lists_summary.json` |
| Where the direct iteration is accepted, following in X arrives at the same solution | difference below 1e-10 at one point | `test_unseen_pro.py` |
| Below the region (X from 2.4 to 2.9, 24 points) | accepted 24 of 24, all linearly unstable (mu from 2.4 to 45); below about X = 2.3 to 2.4 the following stops | `grid_summary.json`, key `edge_by_X`; scratch runs, not stored |

An earlier version of the following rescaled the previous solution by the ratio of two-circle guesses;
it stalled where one component of the guess passes through zero and rejected 37 of 640 grid points.
The stored grid was made after that was repaired (the previous solution is now shifted by the
difference of the guesses).

**Is `hpro114` unseen?** In the 64 records of R3 and the 64 of R4 the outer body turns in the
opposite sense to the pair (section 5), so none is a prograde member. The other development sets were
not examined geometrically: the opened family `nonhier135445` is described by its source as
non-hierarchical and has pair distances that fall to 0.007 to 0.04 of the largest
(`dev_orbits.csv`, column `d_min_over_r_max`; `hpro114` has 0.12 to 0.31), and the sets R2 and R2b
have three equal masses, outside the mass box. Prior contact: item (b) of section 3. A reader may
still object that prograde and retrograde orbits come from one construction, and that the design has
therefore seen "hierarchical orbits" as a class.

## 12. `hpro114`: feasibility grid, region and lists

Region grid: cell centres of a 4 x 4 x 40 partition of q_in in [0.20, 0.60], q_out in [0.20, 0.80],
log X in [log 3, log 16] (640 points); edge scan 44 points. Rows of the table: all 640 points, and in
brackets the 416 points with X below 9 (the region chosen below).

| Question | Answer |
|---|---|
| Linearly stable | 608 of 640 (95.0 %) [384 of 416]; linearly unstable 32, all with X from 3.06 to 3.33, where 32 of 48 points are linearly unstable; mu from 1.06 to 2.80, median 1.74; 0 undecided (every verdict decided by margin, error at most 5.0e-10) |
| K | 1 for 608 of 608 (smallest mismatch 0.40) |
| Twist status | "ok" for 606 of 608; two "near_resonance" (lines of order 4 at distances 3.0e-6 and 8.9e-6); relative error at most 8.8e-11 |
| Krein signs | (+1, +1) for 593, (+1, -1) for 15 (all with X from 3.06 to 3.33) |
| Stability angles | both near 1 / (X - 1): omega_1 from 0.066 to 0.39, omega_2 from 0.068 to 0.495; omega_2 - omega_1 from 0.0006 to 0.33, median 0.0087; the line omega_1 = omega_2 is the nearest of order <= 4 for 444 of 608 |
| Distance of an angle from 0 or 1/2 | from 0.0045 to 0.24; no point within 0.003 |
| Beats of the two angles in 2,000 periods | 1.2 to 662, median 17; by band of X: 4.8 to 14 (median) for X from 7 to 9; 2.3 to 6.7 for 9 to 12; 1.2 to 3.2 for 12 to 16 |
| **In scope** | **606 of 640 (94.7 %) [382 of 416, 91.8 %]** |
| Level shift (median of 8 draws) | at rho = 0.01: median over points 0.0092, largest 0.039; at rho = 0.03: 0.028, largest 0.13; at rho = 0.1: 0.093, largest 0.26. About three times that of `hier114` |
| Integration steps per relative period | 13 to 40 |
| **Cost of one neighbour run of 2,000 periods** (80 points) | **median 0.46 CPU s**, 95 % point 0.63; 6 of the 80 runs at rho = 1e-5 ended early (escape or close approach; linearly unstable points) |
| Above the region | twist status "ok" for 4 of 4 up to X = 32, "near_resonance" at 48 and 64 |

Region (`unseen_family_pro.REGION`): **q_in uniform in [0.20, 0.60], q_out uniform in [0.20, 0.80]
(the mass box of `hier114`), X uniform in log X in [3.0, 9.0]**. X >= 3.0 keeps the window of linear
instability (X from 3.06 to 3.33), which supplies linearly unstable members and members just beyond
it; X <= 9.0 keeps at least about 5 beats of the two angles in 2,000 periods. Both limits are
judgements.

Lists: the same seed and stream layout as section 6 (`numpy.random.default_rng(20270101)`; the mass
ratios of candidate i are therefore those of candidate i of `hier114`, the period ratio is mapped to
the other interval). 600 test candidates `hpro114-T0000` to `T0599`; the pilot orbits are pool draws.
Smallest distance in the unit box between a test candidate and a pilot orbit 0.020, and a grid point
0.0059. SHA-256 of the 600 x 3 parameter array:
`e397f69a77c4c2643e1066efb5e41d1fdd5b2a375e5002336ee6342e195319e7`; stored copy of the records
`results/114_unseen_family/prograde/test_list_records.json`, SHA-256
`6a14214c1ccabdccaf91c36a1da61689bd2a434e3d7e0485339158a930d81dc0`.

Expected yield of the 600 candidates, from the 416 grid points with X below 9: about 551 in scope
(91.8 %) and about 46 linearly unstable (7.7 %). Walking the list, the 64th in-scope orbit is
expected after about 70 candidates and the 16th linearly unstable one after about 210.

## 13. `hpro114`: pilot, measured radii, ladder, horizon, cost

Pilot orbits (`prograde/pilot_scope.json`; targets placed by hand from the grid):

| Orbit | q_in | q_out | X | Verdict | mu | In scope | Angles | Krein signs | K |
|---|---|---|---|---|---|---|---|---|---|
| P0 | 0.454 | 0.360 | 3.566 | linearly stable | 1 | yes | 0.3371, 0.4431 | +1, +1 | 1 |
| P1 | 0.302 | 0.662 | 4.406 | linearly stable | 1 | yes | 0.2163, 0.3000 | +1, +1 | 1 |
| P2 | 0.553 | 0.504 | 5.538 | linearly stable | 1 | yes | 0.1968, 0.2198 | +1, +1 | 1 |
| P3 | 0.247 | 0.285 | 7.010 | linearly stable | 1 | yes | 0.1599, 0.1654 | +1, +1 | 1 |
| P4 | 0.395 | 0.692 | 8.495 | linearly stable | 1 | yes | 0.1247, 0.1328 | +1, +1 | 1 |
| P5 | 0.296 | 0.353 | 3.104 | linearly unstable | 2.174 | no | - | - | 1 |

Two stages, 16 neighbours per rung, 2,000 periods, label v2: half decades from 1e-5 to 1 (1,056
runs), then eighth decades from 0.00316 to 0.562 (stage "fine", 19 rungs, 1,824 runs). Tables:
`results/114_unseen_family/prograde/pilot_tables.md`.

| Orbit | X | rho_50, half decades | eighth decades | rho_50 at 1,000 periods, eighth decades | Fall in eighth decades | Level shift at the rung nearest rho_50 (eighth decades) |
|---|---|---|---|---|---|---|
| P0 | 3.57 | 0.0114 | 0.0133 | 0.0178 | 0.00562 to 0.0237 | 0.011 |
| P1 | 4.41 | 0.0541 | 0.0562 | 0.0562 | 0.0316 to 0.133 | 0.040 |
| P2 | 5.54 | 0.100 | 0.075 | 0.115 | 0.0422 to 0.178 | 0.081 |
| P3 | 7.01 | 0.156 | 0.162 | 0.178 | 0.075 to 0.316 | 0.179 |
| P4 | 8.50 | 0.251 | 0.261 | 0.287 | from 0.1; share still 0.25 at 0.562 | 0.228 |

- **The radii span 1.3 decades** (0.012 to 0.26 as geometric means of the two stages; standard
  deviation of log10 0.50 in the eighth-decade stage). Every share is 1.00 up to 0.00562 for the five
  linearly stable orbits. The largest difference between the stages for one orbit is 0.12 decades
  (P2).
- The falls are 0.62 to 0.63 decades wide where they end inside the ladder; eighth decades leave 4
  rungs strictly inside each, quarter decades 1 or 2.
- **The top of the ladder is not clean.** For P4 the share is 0.19 to 0.25 from 0.316 to 0.562, and in
  the half-decade stage 2 or 3 of 16 neighbours are labelled regular and near at rho = 1 for P1, P3,
  P4 and for the linearly unstable P5. At these distances the level shift is 0.2 to 0.6: the draw is
  no longer a displacement from the orbit, and the allowance of the condition "near" (3 times the
  excursion of the linearised motion) is of the size of the orbit. rho_50 reads the lowest crossing
  of 1/2 and is not affected, but "every neighbour is lost at the top" does not hold.
- **For P3 and P4 the level shift at the radius is 0.18 and 0.23**: for the members with X above
  about 7 the measured radius lies where the draw is not isotropic.
- Neighbours are lost mostly by the chaos indicator (279 of the 580 lost runs of the five linearly
  stable orbits in the eighth-decade stage), then by escape (178) and by a close approach (121);
  "regular but not near" 2 runs.
- **Linearly unstable pilot orbit P5** (mu = 2.17): share 0.00 at every rung up to 0.562 in both
  stages; 2 of 16 regular and near at rho = 1 in the half-decade stage.
- **Horizon.** The neighbours of the eighth-decade stage followed for 8,000 periods (1,520 runs; the
  labels at 2,000 periods reproduce the 2,000-period runs, 1,520 of 1,520): rho_50 at 8,000 against
  2,000 periods changes by +0.063, -0.018, -0.025, -0.028, -0.021 decades for P0 to P4. The increase
  for P0 is one neighbour whose chaos indicator was above 3 at 2,000 periods and not at 8,000. Between
  1,000 and 2,000 periods the changes were larger for two orbits: -0.13 decades (P0) and -0.19 (P2),
  at most -0.04 for the other three. Of the 279 neighbours labelled chaotic at 2,000 periods, 125 had
  escaped, come close or become unreliable by 8,000, 153 were still labelled chaotic and 1 was regular
  and near. So on these five orbits the radii are settled to about 0.06 decades at 2,000 periods and
  were not at 1,000.
- **Cost** (`prograde/pilot_summary.json`): 0.74 CPU s per neighbour that reaches 2,000 periods
  (median 0.63, 95 % point 1.45, largest 3.9); the label adds 0.075 s; all 2,880 pilot runs 0.53 CPU
  hours with the label; the horizon check 1.19 CPU hours.

## 14. Recommendations

**Which family.** Use `hpro114` as the set for transfer to a family not seen in development. Do not
describe `hier114` so. If a set on `hier114` is wanted as well, see section 9.

For a set on `hpro114`:

1. **Region and list:** section 12; generator `experiments/114_unseen_family/unseen_family_pro.py`,
   function `test_list`, in list order (the form `generated_walk` of experiment 110 reads).
2. **Ladder, 25 rungs:** half decades from 1e-5 to 3.16e-4 (4 rungs), quarter decades 1e-3 and
   1.78e-3 (2), eighth decades from 0.00316 to 0.562 (19). The six lowest rungs were piloted in half
   decades only (share 1.00 for five of five); they are for members nearer the window of linear
   instability than P0. No rung at 1.
3. **32 neighbours per rung, 2,000 periods**, label v2, as for the other sets.
4. **Expected:** about 551 of 600 candidates in scope; 64 are reached after about 70 candidates; 16
   linearly unstable after about 210.
5. **CPU for 64 + 16 orbits:** 596 s per in-scope orbit from the pilot means, **about 11.4 CPU
   hours**; 14.5 if every run went to 2,000 periods; preparation of about 210 candidates one minute.
6. **Declare the set uninformative for the size statistics when any of these holds:**
   - fewer than 30 in-scope orbits have rho_50 inside the ladder (code 0);
   - the 16 % to 84 % range of log10 rho_50 over the in-scope orbits is below 0.5 decades (pilot: the
     five radii span 1.3 decades, so this is not expected);
   - for more than a quarter of the in-scope orbits the median level shift at the rung nearest rho_50
     exceeds 0.1 (pilot: 2 of 5, the two with X above 7). **This condition is likely to be met with
     X up to 9.** Either lower the upper limit of X to about 7 before the freeze (about 77 % of the
     draws fall below 7; the list should then be drawn again from the same seed; on the grid 286 of
     the 320 points with X below 7 are in scope and 32 are linearly unstable), or keep the region and
     report the orbits above the level apart, as the Lagrange rehearsal proposed;
   - in a re-run of a subsample at 8,000 periods the median change of log10 rho_50 exceeds 0.1
     decades (pilot: at most 0.06 for one orbit, median 0.02; but 0.13 and 0.19 between 1,000 and
     2,000 periods for two of five, so such a re-run should be registered for this family);
   - for more than a tenth of the in-scope orbits the share at the top rung (0.562) is above 0.1
     (pilot: 1 of 5), because the label then no longer describes a neighbourhood.
7. **The 16 linearly unstable orbits are not a hard case for the rule here:** mu is at least 1.06 on
   the grid, median 1.74. (On `hier114` they would be: mu from 1.004 to 1.064.)
8. **For the freeze.** The list is defined by the generator's code and by the stored copy of the
   records, so both must enter the manifest of round 3. SHA-256 on 26 December 2026:
   `unseen_family_pro.py` `c6afdf24dd83c3087869a2abedd4ab0473624f7cc0a3eed00cbfe3e9c493e410`,
   `results/114_unseen_family/prograde/test_list_records.json`
   `6a14214c1ccabdccaf91c36a1da61689bd2a434e3d7e0485339158a930d81dc0`; and for `hier114`
   `unseen_family.py` `2d11ef6630a117a89b806fe420ad6b286ee39fc419ccb1c2755d84ef7ecac66e`,
   `results/114_unseen_family/test_list_records.json`
   `11838e618c8caca0fd8e8804be0087979cd857d549f0729ecad4da951be17aec`. A change of the region (for
   example the upper limit of X) changes the list and both checksums.

## 15. Limits, and the weakest points of this work

- **Using the fallback was my judgement** (section 11). The task tied it to the code not handling
  family 1; I used it because family 1 is not unseen.
- **"Unseen" is shown for `hpro114` only against R3 and R4** by geometry, and for the other sets by
  what their sources say. Prograde and retrograde orbits are two branches of one construction.
- **Each pilot is 5 linearly stable orbits with 16 neighbours per rung**, placed by hand; the stages
  of a pilot share their random directions. A radius is known to about a tenth of a decade. Nothing
  here estimates the distribution of radii over a region; in particular no pilot orbit lies close to
  a border of linear stability, where small radii are expected, and the six lowest rungs of both
  proposed ladders rest on five curves each.
- **The level shift at the measured radius is large** for the more hierarchical members of both
  families (0.13 for `hier114` P4; 0.18 and 0.23 for `hpro114` P3 and P4).
- **Both families lie close to the line omega_1 = omega_2** throughout (order 2). This is a property
  of the families, stated from the orbit alone; what it means for any candidate was not looked at.
- The upper limits of X (8 and 9) are judgements from the number of beats, a quantity the scope
  condition of round 3 does not contain.
- The grids fix verdict, angles and scope of any test candidate by interpolation; a test on these
  lists is prospective in the measured radii and in the predictions, not in the scope.
- Qualifications 1 and 2 of section 3.
- No paper was opened; the family names are taken from the task and the campaign's notes.
- One scratch script of the prograde exploration hung in a close encounter and was stopped by me;
  the step limit of the generator (`MAX_STEP`) was added because of it.

## 16. Files

`experiments/114_unseen_family/`

| File | Content |
|---|---|
| `unseen_family.py` | family `hier114`: generator, region, `pilot_list()`, `test_list()`, `check_disjoint` |
| `unseen_family_pro.py` | fallback family `hpro114`: the same interface |
| `u_lib.py` | guards, frozen imports, the blind preparation and the blind neighbour worker, scope, share curves |
| `u01_lists.py` | builds the stored test list |
| `u02_grid.py` | feasibility grid and its summary |
| `u03_pilot_prepare.py`, `u04_pilot_neighbours.py`, `u05_pilot_analyse.py`, `u06_pilot_horizon.py` | the pilot |
| `u07_identity.py` | section 5 |
| `test_unseen.py`, `test_unseen_pro.py` | tests (13 and 8 pass) |

`results/114_unseen_family/` (family `hier114`) and `results/114_unseen_family/prograde/` (family
`hpro114`, the same file names except `identity_roadmap.json`)

| File | Content |
|---|---|
| `test_list_records.json`, `lists_summary.json` | stored records of the test candidates (orbit only) and their checks |
| `grid.jsonl`, `grid_summary.json` | one line per grid point; the answers of sections 6 and 12 |
| `pilot_prep.jsonl`, `pilot_scope.json` | blind preparation rows of the 6 pilot orbits |
| `pilot_neighbours.jsonl`, `pilot_run.json` | neighbour records with their labels; run record |
| `pilot_summary.json`, `pilot_orbits.csv`, `pilot_share_curves.csv`, `pilot_tables.md` | share curves, radii, falls, candidate ladders, cost |
| `pilot_horizon_neighbours.jsonl`, `pilot_horizon.json` | the 8,000-period check |
| `identity_roadmap.json` | section 5 |
