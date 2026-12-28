# Experiment 040: continuation of periodic-orbit families in the masses

Written 24 December 2026. Data tier used: **development only** (`liliao_large/roadmap_case2`
and `benchmarks`, both through `rfi.catalog.load`). No lock-box subset was loaded; the generator
was started once on a lock-box subset name to confirm that it refuses before loading anything.
Units: G = 1. "Stable" always means *linearly stable for perturbations in the plane*.

## Purpose

1. A tool (`src/rfi/continuation.py`) that refines a planar periodic orbit, or one periodic up
   to a fixed rotation, to near round-off, and follows its family through the mass plane.
2. Validation on the development family `roadmap_case2` (rotation angle theta = 0.0105056462558377).
3. The ends of the linearly stable mass interval of the figure-eight.
4. A generator of "post-freeze" orbits with a manifest.

## The tool in brief

Everything is in `src/rfi/continuation.py` (planar only; three dimensions are not implemented).

| piece | what it does |
|---|---|
| `CollinearProblem(theta, mode)` | Shanghai parametrisation: unknowns (x1, v1, v2, T), theta fixed. The collinear start with perpendicular velocities fixes phase and orientation, r2 - r3 = 1 fixes the scale, the centre-of-mass frame fixes translations and boosts, fixed theta picks the member of the angular-momentum family. `mode="half"`: after T/2, turned back by theta/2, the bodies are again on the x axis with velocities along y (6 equations, least squares). `mode="full"`: the 12 closure equations at T (least squares) |
| `EightSymmetricProblem(T)` | figure-eight type orbits with m1 = m2: unknowns (a, c, d) of the collinear start q1 = (a, 0) = -q2, q3 = 0, v1 = v2 = (c, d); T held; equations q3 = 0, v1 = v2 at T/2 |
| `FullStateProblem(constraints, ...)` | no symmetry: unknowns (state, T, theta); 12 closure equations bordered by centre of mass, momentum, a phase row, an orientation row and two constraints chosen from T, theta, L; least squares |
| `refine`, `solve` | Gauss-Newton with least-squares solves; double precision or multiprecision (mpmath arithmetic, heyoka `real` integration) |
| `continue_path` | pseudo-arclength (default) or natural-parameter continuation along a straight line in mass space; step control; rejects steps on Newton failure, large predictor-corrector distance, large tangent turn, or a change of fingerprint; records folds, changes of stability type, a branch-point indicator; stability of every orbit through `rfi.labels.analyse_double` |
| `fingerprint` | reduced cyclic syzygy word, winding numbers of the three relative vectors, smallest and largest distance |
| `locate_root` | zero of a scalar function (margin, an index crossing, the mass component of the tangent, ...) between two consecutive branch points, optionally with the corrector at multiprecision |
| `half_period_test`, `scale_invariants` | the second collinear instant of an orbit and its second starting state; scale-free invariants |

Derivatives with respect to the masses come from heyoka variational equations
(`hy.var_args.vars | hy.var_args.params` on `rfi.dynamics.system`), checked against finite
differences in the tests.

## How to run

From the investigation root, in this order (each script writes under `results/040_continuation/`).
`RFI_040_WORKERS=n` lowers the number of worker processes (never above 4).

| command | what | runtime measured here (machine heavily loaded, load average about 50) |
|---|---|---|
| `.env/bin/python experiments/040_continuation/a_refine.py` | 2a, 500 fixed-seed orbits | 24 s, 4 workers |
| `.env/bin/python experiments/040_continuation/a_refine.py near` | 2a, the 300 orbits nearest the stability boundary (reads `results/labels_rung0/liliao_large__roadmap_case2.jsonl` of experiment 003) | 19 s, 3 workers |
| `.env/bin/python experiments/040_continuation/b_continue_to_targets.py` | 2b | 326 s, 3 workers |
| `.env/bin/python experiments/040_continuation/c_extend_beyond.py` | 2c, 8 directions | 120 s, 4 workers |
| `.env/bin/python experiments/040_continuation/d_figure8.py` | 3 (`sym`, `anti`, `nomp` select parts) | sym 1250 s (14 s without multiprecision), anti 350 s, 1 process |
| `.env/bin/python experiments/040_continuation/d2_figure8_folds.py` | 3, folds of the second direction | about 10 s |
| `.env/bin/python experiments/040_continuation/e_generate_postfreeze.py --source liliao_large --subset roadmap_case2 --seed-id liliao_large:roadmap_case2:10.0000_5.0000 --targets-file experiments/040_continuation/postfreeze_test_targets.csv --tag test_case2` | 4 | 136 s, 3 workers |
| `.env/bin/python experiments/040_continuation/f_report.py` | collects all tables into `tables.md` | 1 s |
| `.env/bin/python -m pytest tests/test_continuation.py -q` | 9 tests | 25 s (11 s CPU) |

`a_refine.py all` (all 35,895 orbits) exists but was **not completed** here: it was started and
stopped after about 1,800 orbits because of the machine load; its partial output was deleted.
Seeds: 20261224 (2a), 20261225 (2b targets), 20261226 (second-representation check).

## Output files (`results/040_continuation/`)

| file | content |
|---|---|
| `refine500.jsonl`, `refine_near300.jsonl` (+ `_summary.json`) | per orbit: catalogue and refined (x1, v1, v2, T), closure, coefficients a, b, indices, margin at two tolerances, verdict |
| `targets200.jsonl`, `targets200_summary.json` | per target: route, continued and catalogue states, differences, margins along the path, events, fingerprints |
| `extend_<direction>.jsonl` | every accepted orbit of each direction (masses, unknowns, T, tangent, a, b, indices, margin, types, fingerprint, half-period test) |
| `extend_summary.json`, `second_representation_check.json` | located folds, changes of type, period-halving points, end of each run; the two-representation check |
| `figure8_sym_branch.jsonl`, `figure8_anti_<variant>_<sign>_branch.jsonl` | figure-eight branches |
| `figure8_summary.json`, `figure8_anti_folds.json` | roots in double and multiprecision (with every multiprecision evaluation), literature values with tags |
| `postfreeze_test_case2/orbits.jsonl`, `MANIFEST.json` | generated orbits and the manifest |
| `tables.md` | all tables below, machine-written |
| `*.log`, `extend_runs.jsonl` | console logs and the job runner's raw output |

## Results

All numbers in this section are **computed here** by the scripts above (full tables:
`results/040_continuation/tables.md`), except where a source is named.

### 2a. Does refinement change the margins or a verdict? No verdict changed.

| sample | orbits | closure before: median / max | closure after: median / max | change of (x1, v1, v2, T): median / max | change of margin: median / max | smallest abs(margin) after | largest change / abs(margin) | verdicts changed |
|---|---|---|---|---|---|---|---|---|
| 500 random | 500 | 7.2e-11 / 9.2e-11 | 4.1e-14 / 2.9e-13 | 2.3e-9 / 4.5e-8 | 3.6e-10 / 1.2e-7 | 6.6e-5 | 9.2e-6 | 0 |
| 300 with smallest abs(margin) | 300 | 6.4e-11 / 7.5e-11 | 3.8e-14 / 2.0e-13 | 9.1e-9 / 6.3e-8 | 5.2e-10 / 2.6e-8 | 6.5e-7 | 8.8e-4 | 0 |

- Newton converged for every orbit of both samples in 1 to 4 iterations; the half-period and
  the full-period equations give the same orbit to 4.2e-12. (The two samples may share orbits;
  they were not de-duplicated against each other.)
- Verdicts (two integrator tolerances, `rfi.labels.verdict_from_ladder`): 236 stable / 264
  unstable in the random sample and 202 / 98 in the near-boundary sample, identical before and
  after refinement. No margin changes sign.
- The catalogue's 6e-11 closure error corresponds to errors of 1e-9 to 6e-8 in the starting
  values and moves the margin by at most 1.2e-7. In this family that is at least 1,100 times
  smaller than the smallest margin met (8.8e-4 of it).
- For the near-boundary orbits the margin of the *catalogue* state depends on the integrator
  tolerance by up to 8.9e-8 (median 1.0e-8); after refinement by at most 1.1e-10.
- Not done: the whole family (35,895 orbits).

### 2b. One orbit continued to 200 catalogue mass points: the same orbits.

Seed: catalogue row (m1, m2) = (10.0, 5.0). Targets span m1 0.3 to 26.9, m2 0.3 to 35.6.

| quantity | value |
|---|---|
| targets reached | 200 of 200, all along the straight segment (no fallback route needed) |
| same orbit as the Newton-refined catalogue row (difference below 1e-9) | 200 of 200 |
| difference of (x1, v1, v2, T) from the refined catalogue row: median / max | 6.9e-14 / 4.5e-12 |
| difference from the catalogue row as printed: min / median / max | 1.2e-9 / 2.4e-9 / 2.7e-8 |
| closure: continued orbits, median / max; catalogue rows, median / max | 4.9e-14 / 4.4e-13; 7.3e-11 / 9.1e-11 |
| margin, continued orbit minus catalogue state: median / max of abs | 1.8e-10 / 9.3e-8; sign differs for 0 targets |
| accepted orbits per path: median / max; rejected steps in total | 35 / 96; 0 |
| fingerprint | `23232323|1,-3,1` on every orbit of every path |
| paths crossing a stability boundary; paths passing a fold | 102; 0 |

So the catalogue rows are one connected family, and the only difference from the catalogue is
its own convergence error (1e-9 to 3e-8 in the starting values).

### 2c. Beyond the catalogue's range: where the family ends

Two facts found on the way, both needed to read the table:

- **Two starting states per orbit.** Each orbit of this family has two collinear instants per
  period (t = 0 and t = T/2), hence two starting states in the Shanghai parametrisation (other
  phase, other scale). Check on 40 catalogue orbits: the constructed second state satisfies the
  equations to 2.1e-13 before any Newton step; T |E|^(3/2) agrees to 7e-15 and the coefficients
  (a, b) to 1.6e-8 and 1.3e-7. Scale ratio between the two instants: 0.115 to 0.584. The
  catalogue lists one of the two.
- **Period-halving points.** Where the two instants coincide (scale ratio 1) the orbit is two
  traversals of an orbit of period T/2 and rotation theta/2 + pi. Pseudo-arclength continuation
  turns round there and retraces the family in the other representation, so in the mass plane
  the family **ends** there, on a relative periodic orbit of half the period. Measured at four
  such points: the half-period orbit closes to 2e-11 ... 5e-8 and has a stability index equal to
  -2 within 4e-6 (a multiplier pair at -1: a period doubling of the shorter orbit); the larger
  index of the family reaches 2 from below (within 5e-9) without crossing, and the Jacobian has
  a second null direction (indicator 3e-14 ... 2e-11).

| direction | catalogue edge (seed row) | where the run ends | on the way | linear stability on the extension |
|---|---|---|---|---|
| m2 up at m1 = 10.9 | m2 = 12.8 | period-halving point at m2 = 97.38618 | nothing | EE throughout, margin up to 0.072, tending to 0 at the end |
| m2 up at m1 = 2.5 | m2 = 37.9 (largest m2 in the catalogue) | period-halving point at m2 = 116.16156, reached after a fold at m2 = 116.31893 | fold: indices (1.99979, 1.997), no change of type | EE throughout, margin at most 0.0054 |
| m1 up at m2 = 3.8 | m1 = 27.4 (largest m1) | period-halving point at m1 = 33.55236, reached after a fold at m1 = 36.97212 | fold: indices (1.99884, 1.964), no change of type | EE throughout, margin at most 0.0059 |
| diagonal from (11, 11) | about (11.5, 11.5) | period-halving point at m1 = m2 = 49.07770 | nothing | EE throughout, margin up to 0.086 |
| m2 down at m1 = 10.9 | m2 = 0.5 | reaches m2 = 1e-6: the family continues to a massless body 2 | EE -> EH at m2 = 0.403335 and EH -> EE at m2 = 0.013444 (larger index through 2 both times) | EE, then EH for 0.0134 < m2 < 0.4033, then EE; margins below 1e-3 in size |
| m1 down at m2 = 1.0 | m1 = 0.1 | corrector fails at m1 = 0.01091; bodies 2 and 3 approach to 0.012 | nothing | EI throughout, smaller index down to -102 |
| m1 down at m2 = 20 | m1 = 0.9 | corrector fails at m1 = 0.18029; bodies 2 and 3 approach to 0.033 | HI -> EI at m1 = 0.767348 | unstable throughout |
| m2 down at m1 = 0.1 | m2 = 0.1 | **not resolved**: 600 steps used, at m2 = 0.00497 after folds at m2 = 0.00859 and 0.02175 | three changes of type between HI and EI | unstable throughout, smaller index down to -480 |

- Between the fold and the period-halving point (m2 = 116.16 ... 116.32 at m1 = 2.5;
  m1 = 33.55 ... 36.97 at m2 = 3.8) two different orbits of the family exist at the same masses.
- At these two folds no stability index reaches 2. theta is held fixed, so a fold in the masses
  is a fold of the fixed-theta slice of the angular-momentum family, not a multiplier at +1.
- The fingerprint `23232323|1,-3,1` is the same on all 1,238 orbits of the eight runs.
- The catalogue's coverage is therefore not the family's range: in the four "up" directions the
  family goes on for a factor 1.3 to 7.6 in the mass and stays linearly stable (in the plane)
  to its end. Whether the catalogue's own table of "non-periodic" mass points contains points
  where this family exists was **not checked** (that table is not reachable through
  `rfi.catalog.load`).
- The low-mass ends are less certain: "approach to collision" means that the corrector stopped
  converging while the smallest distance was shrinking; no regularised integration was used, so
  it is not shown that the family ends in a collision orbit.
- The half-period family was not followed.

### 3. Figure-eight: ends of the linearly stable interval

m1 = m2 = 1, m3 varied, period held at T = 6.32591398, symmetric parametrisation.
Literature values are **read in `data/benchmarks/PROVENANCE.md`** (not in the papers) and carry
the tags given there.

| end | m3, double | m3, 113 bits | m3, 200 bits | Simo's dnu, tag [FT preprint] | dnu computed here | benchmark agent's m3, tag [NUM] | this minus benchmark |
|---|---|---|---|---|---|---|---|
| lower | 0.9998791096759 | 0.99987910967586397203 | 0.99987910967586397203 | -2.32e-5 (m3 = 0.999879454 after conversion) | -2.3266e-5 | 0.999879110 | -3.2e-10 |
| upper | 1.0000403005783 | 1.0000403005782872621 | 1.0000403005782872621 | +0.77e-5 (m3 = 1.000040011) | +0.77557e-5 | 1.000040301 | -4.2e-10 |

- Multiprecision minus double: 8.6e-16 (lower) and 8.8e-16 (upper). The two multiprecision
  runs agree in all 20 printed digits; at the root the multiprecision margin is 1.6e-17 in size
  and the orbit closes to 1e-32.
- Agreement with Simo is to the digits he prints (differences 6.6e-8 and 5.6e-8 in dnu, i.e.
  his values look truncated to three digits), with the benchmark agent's independent
  double-precision values to 4e-10 (the precision to which they are quoted). Other sources in
  PROVENANCE.md give no numbers: Galan et al. 2002, tag [ABS] ("stable only in a narrow mass
  interval"); Li, Li & Liao, tag [FT] of the citing sentence ("only 10^-5").
- **Which pair crosses, and how.** At both ends it is the slow pair (rotation number 0.00842 at
  equal masses; index 1.9972). Its index rises to 2: the pair meets at +1 and leaves the unit
  circle along the positive real axis (EE -> EH). The fast pair does not take part (index
  -0.59364 at both ends, -0.59519 at equal masses).
  - *Lower end:* the family passes through smoothly (mass component of the tangent -0.035 on both
    sides, no fold), and the index crosses 2 transversally. The Jacobian of the symmetric problem
    stays regular (smallest singular value 0.11) while that of the unrestricted problem goes to
    zero linearly in the distance from the root (4.0e-3, 2.0e-3, 1.0e-3, 5.2e-4 at 4e-5, 2e-5,
    1e-5, 5e-6 below it; 5.3e-4, 1.1e-3, 2.2e-3, 4.5e-3 at the same distances above). This is
    what a branch point at which the symmetry breaks looks like, and PROVENANCE.md quotes Simo
    calling this end a pitchfork. The bifurcating branch itself was not followed.
  - *Upper end:* a fold of the family. The zero of the tangent's m3 component and the root of the
    margin agree to 1.2e-15. The family turns back; on the returning branch the slow pair is real.
    That branch passes m3 = 1 with (a, c, d) = (1.00370, 0.33882, 0.53518) and indices
    (2.00829, -0.58901): a second, linearly unstable symmetric orbit at equal masses with the same
    period and the same fingerprint `132132|0,0,0`.
- **Second direction**, masses (1 + d, 1 - d, 1), no symmetry assumed (`FullStateProblem`):

| variant | d at the margin root, double | d, 113 bits | d at the fold | fold minus root |
|---|---|---|---|---|
| period held, theta = 0 | 2.7454346970639e-5 | 2.745434697070133e-5 | 2.7454346970753e-5 | 1.1e-16 |
| period held, L = 0 | 2.7454346970671e-5 | 2.745434697070133e-5 | 2.7454346970678e-5 | 7.8e-18 |

  The stable interval on this line is |d| < 2.7454347e-5 (the run with the opposite sign gives
  the same value to 2e-16). It ends in a fold with the slow pair at +1 (EE -> EH). The two
  variants are the same orbits: with theta = 0 imposed, |L| stays below 8e-16; with L = 0
  imposed, |theta| stays below 2e-14. (My reading, not from a source: the mirror image of an
  inertially periodic member is again one at the same masses, and the family is locally unique,
  so L = 0.) No published number for this line was available to compare with. Consistency only:
  in total-mass-1 units the largest mass at this end is 1/3 + 0.915e-5, inside the range
  0.33330654 ... 0.33334673 that PROVENANCE.md quotes from Simo for the stable region.

### 4. Post-freeze generator (tested on roadmap_case2 only)

`e_generate_postfreeze.py` takes a family seed and a list of mass points, refuses points that a
catalogue row covers (default: a row within 2 grid steps), continues from the seed (straight
segment, then two L-shaped routes; a route is abandoned when the branch folds away from the
target), refines, labels at two tolerances, and writes `orbits.jsonl` plus `MANIFEST.json`
(command, seed, every target with status, counts, SHA-256 of the orbit file and of the code,
versions, settings). For a seed outside the development tier it stops unless `--authorised-by`
is given, and then computes no stability quantity for the seed or for orbits on the way.
**Open point for the coordinator:** continuation from a seed has to integrate the variational
equations along the seed orbit (the transition matrix over T/2 enters the Newton step). No
index, margin or verdict is formed from it, but hard rule 1 forbids computing "a monodromy
matrix" for a lock-box orbit, so whether a lock-box seed may be used at all needs a decision
before the generator is run on such a family.

Test run, 30 requested targets (`postfreeze_test_targets.csv`):

| outcome | count | detail |
|---|---|---|
| generated | 23 | 22 linearly stable, 1 unstable ((10.9, 0.05), margin -5.1e-4); closure 8e-15 ... 4e-13; margin error 7e-16 ... 9e-11; fingerprint `23232323|1,-3,1` on all |
| refused, covered by the catalogue | 5 | one catalogue row and four points within 0.2 of a row |
| not reached | 2 | (10.9, 99.0) and (40.0, 3.8), both beyond the ends found in 2c; all three routes turned back |

The generator was run twice (136 s with 3 workers, 112 s with 4); both runs wrote the same
`orbits.jsonl` bit for bit (SHA-256 `436560070e68...`).

Margins of the generated orbits beyond the edge reach 0.071 at (10.9, 45), larger than the
largest stable margin inside the catalogue (0.031, logbook entry 3). The lock-box check:
`--subset nonhier135445` exits with "tier 'lockbox': refusing" before any data is loaded.

## Limits and things not verified

- Planar only. Stability is for in-plane perturbations. Three dimensions: not implemented.
- Labels of generated orbits are double precision at two tolerances (rung 0 of `rfi.labels`).
- "The family ends" rests on numerics: closure of the half-period orbit to 2e-11 ... 5e-8 and an
  index at -2 within 4e-6 at four points. Near those points the Jacobian is singular, so the
  located positions are good to about 1e-5 in the mass (fold and period-halving point located
  separately differ by 6e-6 to 1e-4).
- The coverage rule of the generator (distance to the nearest row) is my choice; the protocol
  does not yet define "mass ranges no catalogue row covers".
- The multiprecision confirmation uses the same bracket and the same constraint as the double
  run and starts from its solutions; it checks the arithmetic of the corrector and of the
  monodromy matrix, not the method.
- Literature values were taken from PROVENANCE.md; I did not read the papers. Which constraints
  Simo imposed off the line m1 = m2 was not checked.
- The fingerprint uses 2,048 samples per period; a very short double crossing could be missed
  (it would cancel in the reduced word).
- The branch-point indicator `sv_gap` is a ratio of singular values without a calibrated
  threshold; it was read, not thresholded.
- Runtimes were measured on a machine with a load average near 50 and overstate the cost.
- During development one exploratory script name collided with another agent's file in the
  shared scratch folder and that agent's script was run four times by mistake (it printed a
  figure-eight twist calculation; nothing was written into the project). Exploration was then
  moved to a private subfolder.
