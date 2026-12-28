# Experiment 105 (geometry): where a neighbour's two actions meet the resonance lines (DEVELOPMENT PHASE, EXPLORATORY)

Written 25 December 2026. Units: G = 1. Iteration round 3 of 4. Paths are relative to the campaign
folder `investigations/rf-influence-v1`. Results folder: `results/105_refine_geometry/`.

**Status of everything in this folder: development-phase, exploratory.** Nothing here is a test and
nothing is frozen. Every orbit used was measured before, and its outcome was known when the
candidates were built, tuned and chosen. Scores are expectations for a later test on orbits not
used here, not results. Nothing is rigorous (double precision, no interval arithmetic), and no
claim of originality is made.

## 1. Purpose and result in brief

The task: find, on development data only, a size estimate for the regular region of a linearly
stable repeating orbit that predicts the measured radius with one formula and no number refitted
per family. The lens of this experiment: the twist reach S2 takes the smallest action along each
single-mode axis; a real neighbour has both actions non-zero. Where does the ray, or the cloud, of
the drawn neighbours' actions first meet each resonance line?

Result (development-phase; tables in section 7):

1. **A cloud candidate transfers better than rho_S2 on the development sets.** The recommended
   candidate `frac_prim` (section 6; two numbers tuned on the opened family only) has per-set
   medians of log10(measured / predicted) of -0.02 (opened), -0.11 (R4), -0.10 (pilot of
   roadmap_case2), -0.01 (R3 with the extended ladder) and +0.02 (R2b with at least 20 turns).
   The standard deviation of these five medians is 0.057 [0.033, 0.119], against 0.151
   [0.102, 0.241] for rho_S2; the pooled half width is 0.168 [0.138, 0.209] dex against 0.263
   [0.229, 0.305]. In 1,000 bootstrap replicates its standard deviation was below that of rho_S2
   every time (`results/105_refine_geometry/summary.md`, T1 and T2).
2. **With no tuned number at all the cloud already transfers better, but it is offset.** The
   distance at which half of the rays have met their first line (`first`, c = 1) has set medians
   -0.19, -0.25, -0.26, -0.08, -0.06 (standard deviation 0.093, pooled half width 0.201): the
   measured radius is about 0.55 to 0.87 times that distance in every set. Neighbours are lost
   *before* their first line, not at it and not at a second line.
3. **It is not better everywhere.** On R4 rho_S2 keeps the better yes/no reading (0.885 of the
   near pairs right, against 0.823 for `frac_prim`; difference -0.062 [-0.136, +0.010]). On R2b
   with all orbits every candidate fails as rho_S2 does (median +0.59 dex; rho_S2 +0.85): the
   horizon is too short there.
4. **The geometry is confirmed on single neighbours in three sets and not in R3.** Inside one
   rung of one orbit, the neighbour's own actions tell the lost neighbours from the regular ones
   with an area under the ROC curve of 0.96 (opened), 0.91 (R4), 0.88 (pilot2), but 0.43 in R3
   and 0.63 in R2b (`results/105_refine_geometry/neighbours_check.md`, N5). In R3 the agreement
   of the medians is therefore not backed by the mechanism.
5. **Which class of line is fatal does not transfer.** In the opened family a single-mode line of
   order 3 alone loses half of the neighbours at about 0.4 of the way to it and exchange lines are
   harmless; in R3 it is the other way round (section 7.4).
6. Negative results: the single ray along the mean actions (worse than rho_S2), the second
   distinct line, "orders 1 and 2 fatal on first contact", dropping exchange lines, and a
   horizon-aware filter (section 7.2).

Weakest point: the form of the recommended candidate (fractions by order, lines of the primitive
orbit) was chosen after its scores on all development sets had been seen. Only its two numbers
were tuned on the opened family alone. Its transfer score is therefore optimistic by an amount
this experiment cannot measure.

## 2. Terms

- **Linearly stable.** Verdict of labeller A (`src/rfi/labels.py`) for displacements in the plane.
- **Set.** `opened`: the 141 linearly stable of the 417 sampled orbits of
  `liliao_large/nonhier135445`. `R4`: 48 orbits of `liliao_large/roadmap_case2`. `pilot2`: the 32
  linearly stable pilot orbits of `roadmap_case2`. `R3`: 48 orbits of `liliao_large/roadmap_case1`,
  with the extended ladder of experiment 102. `pilot1`: 31 pilot orbits of `roadmap_case1` (every
  measured radius above the pilot's ladder; computed on, not scored). `R2b`: 101 equal-mass orbits
  of `hristov/stab971`. `R2b_long`: the 38 of them with at least 20 turns of the slower stability
  angle within the horizon (`turns_slow_angle` >= 20). Source of all of them:
  `results/104_dev_master/dev_orbits.parquet`.
- **Neighbour, rho, rung, ladder.** A motion started at distance rho from the orbit in the
  scale-free norm of `src/rfi/neighbourhood.py`; a rung is one measured distance, the ladder the
  list of rungs.
- **Regular** (label v2, candidate `c` of experiment 100): reached the horizon, energy error at
  most 1e-9, MEGNO at most 3, and excursion at most 3 times the linearised excursion.
- **rho_50, measured radius.** The distance at which the share of regular neighbours first falls
  through 1/2 (column `rho50_v2_final`); "inside the ladder" when its code
  `rho50_code_v2_final` is 0.
- **Stability angles omega_1 <= omega_2** (turns per period), **Krein signs sigma_j**, **twist
  matrix tau**, **U = T |H|**: from `rfi.normal_form.analyse`, as stored. tau_hat = tau x U.
- **Action.** The scale-free signed action of mode j is Ihat_j = 2 pi sigma_j |z_j|^2 / U, with z_j
  the first-order normal-form amplitude. The **admissible quadrant** is sigma_j Ihat_j >= 0.
- **Mode projection c_j(phi).** A displacement d = rho B(phi) xi at phase phi (B the frozen basis
  of the reduced normal space, xi a unit vector of R^4) has z_j = rho xi . c_j(phi)
  (`experiments/101_predictor_dev/README.md` section 3.1).
- **Ray.** The half-line of actions of one drawn neighbour as rho grows: Ihat = rho^2 a with
  a_j = 2 pi sigma_j |xi . c_j(phi)|^2 / U. **Cloud:** the rays of all phases and directions of
  the isotropic draw.
- **Resonance line.** For whole numbers k = (k1, k2) and n: the actions at which
  k . (omega + tau_hat Ihat) = n, that is (tau_hat^T k) . Ihat = d with d = n - k . omega. Its
  **order** is |k1| + |k2|. A ray meets it at rho = lam^(-1/2), lam = (tau_hat^T k) . a / d, when
  lam > 0. **Near line** of k: the whole number n nearest to k . omega (the lines S2 uses); **far
  line**: the whole number on the other side.
- **s (share of the way).** For one neighbour and one line: s = (tau_hat^T k) . Ihat / d. s >= 1:
  the neighbour's initial actions lie beyond the line.
- **Type of a line.** `single`: k1 = 0 or k2 = 0. `joint`: k1 k2 sigma_1 sigma_2 > 0; the resonance
  moves the two squared amplitudes in the same direction. `exch`: k1 k2 sigma_1 sigma_2 < 0; it
  moves them in opposite directions (an exchange).
- **Primitive orbit, circuits.** A record whose state returns (up to a rotation) already after
  T/K is K circuits of a shorter, primitive orbit. Its stored angles are omega_j = K omega'_j - m_j
  with whole numbers m_j, omega'_j the angles of the primitive orbit.
- **log ratio lr.** log10(measured rho_50 / predicted radius). lr > 0: the candidate is too
  strict; lr < 0: too generous. **Half width:** half of the 16 % to 84 % range of lr.
- **Near pair.** An (orbit, measured rung) pair with |log10 rho - log10 rho_50| <= 0.5 (coded
  value for a censored radius; the definition of experiment 101 section 10). **Z** = 1 when at
  least half of the neighbours of the rung are regular.
- **Edge distance.** Smallest distance of a stability angle of the primitive orbit from 0 or 1/2.

## 3. What was read and what was not

- Read-only: `results/104_dev_master/dev_orbits.parquet`, `dev_neighbours.parquet`; `sample.json` /
  `set.json` and `prep.jsonl` of the six run folders through `experiments/104_dev_master/m_lib.py`
  (imported, not edited); the number `(iv) a * L^b` of `results/101_predictor_dev/assess.json`.
- `RFI_UNSEAL_LOCKBOX` was never set (`g_lib.py` stops if it is). No catalogue was loaded, no file
  under `data/*/sealed/` was opened, no sealed subset was touched. Of the opened family only its
  141 linearly stable sampled orbits were used.
- The test orbits of the coming frozen test were not computed on:
  `results/102_round3_sets/A_candidates.json` and `D_candidates.json` were searched for id strings
  only (through `m_lib.test_orbit_ids`), and every script that computes asserts that none of its
  orbits is among them (also `test_g105.py::test_no_test_orbit_was_computed_on`).
- New calculations, all on development orbits: one period of the first-order variational equations
  per orbit for the mode projections (401 orbits) and once more with stops at T/K, K = 1..6
  (401 orbits). No neighbour was run and nothing was integrated for long.
- Other agents' folders (`experiments/105_refine_*` other than this one) were not read.

## 4. How to run

From the campaign folder, `PY=.env/bin/python`, `E=experiments/105_refine_geometry`. One thread per
process, at most 5 workers. Machine: 14 cores, shared (load average 2 to 4 during the runs).

| Order | Command | Wall time here | Reads | Writes (in `results/105_refine_geometry/`) |
|---|---|---|---|---|
| 1 | `nice -n 5 $PY $E/g01_cmodes.py --workers 5` | 18 s (90 s CPU) for 399 orbits; 2 more in a trial with `--limit 1 --sets opened,R4` | `prep.jsonl`, list files | `cmodes/<set>__<id>.npz` (401 files, 103 MB), `g01_console.log` |
| 2 | `nice -n 5 $PY $E/g02_tune.py` | 250 s | master table, `cmodes/` of the opened family | `tuned.json`, `g02_console.log` |
| 3 | `nice -n 5 $PY $E/g06_primitive.py --workers 5` | 8 s | `prep.jsonl` | `primitive.csv`, `g06_console.log` |
| 4 | `nice -n 5 $PY $E/g03_candidates.py --workers 5` | 37 s | master table, `cmodes/`, `tuned.json`, `primitive.csv` | `candidates.parquet`, `.csv`, `g03_console.log` |
| 5 | `$PY $E/g04_score.py` | 43 to 52 s | master table, `candidates.parquet` | `scores.json`, `scores.md`, `log_ratios.csv`, `g04_console.log` |
| 6 | `$PY $E/g05_neighbours.py` | about 3 s | master tables, `tuned.json`, `primitive.csv` | `neighbours_check.md`, `.json`, `g05_console.log` |
| 7 | `nice -n 5 $PY $E/g07_sensitivity.py` | 60 s | master table, `cmodes/`, `tuned.json`, `primitive.csv` | `sensitivity.md`, `.json`, `g07_console.log` |
| 8 | `$PY $E/g08_worst.py` | 1 s | `log_ratios.csv`, `candidates.parquet`, master table | `worst.md`, `worst.json`, `worst_orbits.csv`, `g08_console.log` |
| 9 | `$PY $E/g09_summary.py` | under 1 s | `scores.json` | `summary.md` |
| tests | `$PY -m pytest $E/test_g105.py -q` | 2 s (10 pass) | outputs of steps 1 to 5, `prep.jsonl` of two orbits | nothing; delete `$E/__pycache__` afterwards |

Step 2 reads the opened family only. Step 1 skips an orbit whose file exists. Seeds: directions
of the cloud `[20261228, 1]` (128 unit vectors of R^4); Spearman bootstrap `[20261228, 3]` (2,000
replicates); transfer bootstrap `[20261228, 5]`; yes/no bootstrap `[20261228, 6]`; cells of table
N5 `[20261228, 7]` (1,000 replicates each). `cmodes/` can be deleted and rebuilt with step 1.

Library files: `g_lib.py` (paths, refusal to run unsealed), `g_geom.py` (lines, cloud, radii),
`g_cands.py` (the candidates), `g_score.py` (the one scoring function), `g_recommended.py` (the
recommended candidate as one function).

## 5. The geometry and the candidates

Normal form: theta -> theta + omega + tau I. A neighbour with actions Ihat has the angles
omega + tau_hat Ihat; it sits on the resonance (k, n) when (tau_hat^T k) . Ihat = d. Along its ray
the left side grows as rho^2, so the ray meets the line at rho = lam^(-1/2). Because a_j carries the
sign sigma_j, the whole ray lies in the admissible quadrant.

S2 is the special case of two rays along the axes with all of kappa_exact in one mode: rho_S2 =
the nearer of the two points where those rays meet their first near line
(`test_g105.py::test_S2_is_the_two_axis_rays`, relative difference below 1e-9 on 24 orbits; also
asserted for all 322 single-circuit orbits in `g03_candidates.py`).

The cloud: every second phase of the 2,048-phase grid of experiment 101 (with its weights) times
128 fixed directions, 131,072 rays per orbit. On the full grid the candidate `first` changes by at
most 0.64 % (`g03_console.log`). The predicted radius of a cloud candidate is the smallest rho at
which the rays lost by then hold half of the weight ("half of the neighbours of a draw").

| Name | A ray is lost when | Tuned on data |
|---|---|---|
| `ref_S2` | reference: rho_S2 = sqrt(S2 U / (2 pi kappa_exact)), c = 1 | none |
| `ref_L` | reference: 10^-1.848417 x L^-1.68, coefficients of experiment 101 fitted on the opened family (`results/101_predictor_dev/assess.json`, key `labels / departure_off / fits_opened / Z / (iv) a * L^b`) | 2 (there) |
| `ref_const` | extra reference: 0.00134, the median measured radius of the opened family, for every orbit | 1 |
| `ray_mean` | one ray along the mean actions (sigma_1 kappa_1, sigma_2 kappa_2) meets its first line | none |
| `first_near` | it meets its first near line of order <= 4 (the frequency-map variant `FM q50` of experiment 101) | none |
| `first` | it meets its first line of order <= 4, near or far | none |
| `first_o3`, `first_o2` | as `first` with the order cap 3, 2 | none |
| `second` | it meets its second distinct line | none |
| `o2_or_second` | it meets a line of order 1 or 2, or two distinct lines of any order up to 4 ("orders 1 and 2 fatal on first contact") | none |
| `open` | as `first` without exchange lines | none |
| `first_beat` | as `first`, only lines with \|d\| N >= 1 (one beat within the horizon N) | none |
| `frac` | its action reaches f12 x that of a line of order 1 or 2, f3 x that of a line of order 3, or that of a line of order 4 | f12 = 0.25, f3 = 0.5 |
| `frac_or_second`, `frac_open` | `frac` or two distinct lines; `frac` without exchange lines | f12, f3 |
| `S2_prim`, `first_prim`, `second_prim`, `frac_prim` | the same with the lines of the primitive orbit only, each with its order there (section 5.2) | as above |
| `<name>_cal` | `<name>` times one number c that sets the opened family's median lr to zero | c (plus the above) |

Fixed numbers from the construction: 2 pi, the order cap 4, the share 1/2, "second", f4 = 1.
`frac_or_second` gives the same radius as `frac` for every orbit and is not listed again.

### 5.1 The two tuned numbers (`g02_tune.py`, `tuned.json`)

(f12, f3) minimise the mean of |lr| over the 137 orbits of the opened family whose measured radius
is inside the ladder, on a 15 x 15 grid from 0.10 to 1.00; no other set is read. Result: f12 = 0.25,
f3 = 0.5, mean |lr| 0.148 (0.241 at f12 = f3 = 1), median lr -0.020. The surface is flat near the
minimum: 0.148 to 0.155 for f12 from 0.18 to 0.30 and f3 from 0.45 to 0.60 (`g02_console.log`).
An independent reading gave the same numbers before the fit: among single neighbours of the opened
family that are near one class of line only, half are lost at s of about 0.2 to 0.3 for a
single-mode line of order 1 or 2 and at about 0.3 to 0.5 for a line of order 3 (table N3).

### 5.2 Records that are several circuits of a shorter orbit (`g06_primitive.py`, `primitive.csv`)

Experiment 012 found that every record of `roadmap_case1` is three circuits of a shorter orbit. A
line k . (omega + tau I) = n of such a record is a line of the same k of the primitive orbit only
when n + k . m is a multiple of K; otherwise it is a line of order K |k| of the primitive orbit,
beyond the cap. Computed here: the state at T/K, K = 1..6, fitted rotation, mismatch
max(|dq| / ell, |dv| / u); K accepted below 1e-4; m_j from the action of R(-a_K) Phi(T/K) on the
record's two mode vectors.

- All 48 orbits of R3 and all 31 of pilot1: K = 3, mismatch at T/3 at most 2.0e-12, m = (2, 1)
  (largest defect of K omega' - omega - m: 1.3e-7). All orbits of the other sets: K = 1; the
  smallest mismatch of a single-circuit record at T/2 is 1.9e-4, just above the threshold
  (`g06_console.log`).
- Consequences in R3: the line omega_1 = 0, which gives S2 for 26 of the 48 orbits as a line of
  order 1, is the line (3, 0) = 2 of the primitive orbit, order 3. The line (3, -1) = 0, which gives
  S2 for the other 22, is of order 12 on the primitive orbit and drops out.
- For a single-circuit record the `_prim` candidates equal the plain ones.

## 6. The recommended candidate (`g_recommended.py`, function `rho_geo`)

Candidate `frac_prim`. For one linearly stable planar orbit with twist status "ok":

**Inputs.** omega, sigma, tau, U = T |H| as stored by `rfi.normal_form.analyse`; the mode
projections c_j(phi) on the 2,048 phases with weights w (`g01_cmodes.mode_projections`); the number
of circuits K and the whole numbers m (`g06_primitive.work`); the fixed design of 128 directions.

**Formula.**

1. Lines. For each k with 0 < |k1| + |k2| <= 4 (one of each pair +-k): x = k . omega; admitted
   whole numbers n are those with n + k . m a multiple of K; take the largest admitted n <= x and
   the next one, n + K; d = n - x. Lines with equal (k1, k2, n) / gcd(|k1|, |k2|, |n|) are one line,
   of the lowest order among them. g = tau_hat^T k / d.
2. Rays. For every second phase phi (weight w) and each direction xi:
   a_j = 2 pi sigma_j |xi . c_j(phi)|^2 / U.
3. Level of a ray: Lambda = max over the lines of (g . a) / f_order, with f_1 = f_2 = 0.25,
   f_3 = 0.5, f_4 = 1.
4. The ray is lost at rho_ray = Lambda^(-1/2) when Lambda > 0, never otherwise.
5. rho_geo = the smallest rho at which the cumulated weight of the rays with rho_ray <= rho
   reaches 1/2.

Yes/no reading: regular at distance rho when the orbit is linearly stable and rho <= rho_geo.

**Ties and undefined terms.** Several lines with the same level: no effect (a maximum).
(tau_hat^T k) . a <= 0: the ray never meets that line. d = 0 (the orbit sits on a line of order
<= 4): the line is skipped and the orbit should be reported as an abstention (did not occur).
Fewer than half of the rays ever lost: the function returns +inf, "no finite radius"; the yes/no
rule then says yes at every distance and the orbit is counted apart (0 of 401 development orbits).
Verdict not linearly stable, or twist status not "ok": abstain.

**Test.** `test_g105.py`: the function reproduces `candidates.parquet` for 18 orbits from the
stored inputs (relative 1e-12) and for two orbits end to end from `prep.jsonl` (1e-9), and the
table of section 7.1 for `frac_prim` and `ref_S2` to the printed digits.

**Design conditions it needs** (from sections 7.3, 7.5): a horizon with at least 20 turns of the
slower stability angle, or such orbits reported apart; orbits with a stability angle within about
0.003 of 0 or 1/2 reported apart.

## 7. Tables

### 7.1 Per set (`summary.md` T1, T3, T4; all candidates in `scores.md`)

Cells: median lr (half width) / Spearman rank correlation / share of near pairs right. Orbits
scored: opened 137 of 141, R4 48, pilot2 29 of 32, R3 48, R2b 95 of 101, R2b_long 36 of 38. Near
pairs: 278, 96, 61, 130, 196, 74.

| candidate | tuned | opened | R4 | pilot2 | R3 | R2b | R2b_long |
|---|---|---|---|---|---|---|---|
| `ref_S2` | none | +0.09 (0.23) / 0.91 / 0.80 | +0.01 (0.16) / 0.93 / 0.89 | -0.01 (0.33) / 0.76 / 0.77 | +0.27 (0.20) / 0.33 / 0.74 | +0.85 (1.01) / 0.32 / 0.59 | +0.32 (0.42) / 0.87 / 0.66 |
| `ref_L` | 2 | +0.02 (0.27) / 0.79 / 0.79 | -0.30 (0.30) / 0.15 / 0.74 | -0.36 (0.37) / 0.26 / 0.67 | +1.04 (0.13) / 0.35 / 0.62 | -0.30 (1.93) / -0.34 / 0.57 | -1.51 (0.60) / 0.30 / 0.54 |
| `ref_const` | 1 | +0.00 (0.68) / - / 0.64 | +0.28 (0.38) / - / 0.73 | +0.13 (0.54) / - / 0.64 | +2.00 (0.14) / - / 0.62 | -0.36 (0.99) / - / 0.58 | -0.82 (0.64) / - / 0.53 |
| `ray_mean` | none | +0.01 (0.22) / 0.90 / 0.81 | -0.07 (0.19) / 0.94 / 0.71 | -0.12 (0.32) / 0.77 / 0.70 | -0.33 (0.17) / -0.31 / 0.58 | +0.66 (1.09) / 0.27 / 0.62 | +0.22 (0.36) / 0.88 / 0.70 |
| `first` | none | -0.19 (0.21) / 0.91 / 0.79 | -0.25 (0.13) / 0.94 / 0.61 | -0.26 (0.27) / 0.80 / 0.72 | -0.08 (0.11) / 0.52 / 0.86 | +0.47 (1.10) / 0.25 / 0.66 | -0.06 (0.33) / 0.90 / 0.76 |
| `first_cal` | c = 0.643 | +0.00 (0.21) / 0.91 / 0.82 | -0.06 (0.13) / 0.94 / 0.84 | -0.07 (0.27) / 0.80 / 0.80 | +0.11 (0.11) / 0.52 / 0.83 | +0.66 (1.10) / 0.25 / 0.62 | +0.13 (0.33) / 0.90 / 0.72 |
| `second` | none | -0.37 (0.28) / 0.90 / 0.66 | -0.35 (0.18) / 0.94 / 0.60 | -0.42 (0.30) / 0.84 / 0.69 | -0.23 (0.11) / 0.76 / 0.64 | +0.08 (0.93) / 0.36 / 0.67 | -0.27 (0.20) / 0.91 / 0.74 |
| `second_cal` | c = 0.428 | +0.00 (0.28) / 0.90 / 0.78 | +0.02 (0.18) / 0.94 / 0.88 | -0.05 (0.30) / 0.84 / 0.75 | +0.14 (0.11) / 0.76 / 0.78 | +0.45 (0.93) / 0.36 / 0.63 | +0.10 (0.20) / 0.91 / 0.70 |
| `o2_or_second_cal` | c = 0.484 | +0.00 (0.18) / 0.91 / 0.83 | -0.04 (0.18) / 0.94 / 0.86 | -0.08 (0.27) / 0.80 / 0.74 | +0.15 (0.12) / 0.39 / 0.78 | +0.54 (1.15) / 0.17 / 0.65 | +0.07 (0.25) / 0.89 / 0.77 |
| `open_cal` | c = 0.602 | +0.00 (0.19) / 0.91 / 0.85 | -0.11 (0.14) / 0.93 / 0.76 | -0.12 (0.27) / 0.81 / 0.75 | -0.10 (0.13) / 0.48 / 0.85 | +0.57 (1.14) / 0.23 / 0.65 | +0.05 (0.31) / 0.91 / 0.77 |
| `first_beat_cal` | c = 0.641 | +0.00 (0.21) / 0.92 / 0.83 | -0.06 (0.13) / 0.94 / 0.86 | -0.07 (0.21) / 0.91 / 0.82 | +0.11 (0.11) / 0.52 / 0.83 | +0.54 (0.94) / 0.38 / 0.65 | +0.11 (0.29) / 0.89 / 0.73 |
| `frac` | f12, f3 | -0.02 (0.19) / 0.93 / 0.85 | -0.11 (0.13) / 0.94 / 0.82 | -0.10 (0.21) / 0.81 / 0.82 | +0.06 (0.11) / 0.55 / 0.88 | +0.59 (1.17) / 0.20 / 0.64 | +0.02 (0.31) / 0.89 / 0.76 |
| `S2_prim` | none | as `ref_S2` | as `ref_S2` | as `ref_S2` | +0.17 (0.23) / 0.06 / 0.78 | as `ref_S2` | as `ref_S2` |
| `first_prim_cal` | c = 0.643 | as `first_cal` | as `first_cal` | as `first_cal` | +0.02 (0.12) / 0.39 / 0.88 | as `first_cal` | as `first_cal` |
| `second_prim_cal` | c = 0.428 | as `second_cal` | as `second_cal` | as `second_cal` | -0.04 (0.12) / 0.67 / 0.88 | as `second_cal` | as `second_cal` |
| **`frac_prim`** | f12, f3 | -0.02 (0.19) / 0.93 / 0.85 | -0.11 (0.13) / 0.94 / 0.82 | -0.10 (0.21) / 0.81 / 0.82 | -0.01 (0.12) / 0.40 / 0.88 | +0.59 (1.17) / 0.20 / 0.64 | +0.02 (0.31) / 0.89 / 0.76 |

Spearman intervals (95 % bootstrap), `frac_prim` against `ref_S2`: opened 0.93 [0.87, 0.96] and
0.91 [0.86, 0.95]; R4 0.94 [0.88, 0.97] and 0.93 [0.86, 0.96]; pilot2 0.81 [0.53, 0.96] and 0.76
[0.47, 0.91]; R3 0.40 [0.12, 0.63] and 0.33 [0.04, 0.57]; R2b 0.20 [-0.00, 0.40] and 0.32
[0.12, 0.50]; R2b_long 0.89 [0.78, 0.94] and 0.87 [0.75, 0.93]. Inside a set the ranking is not
separated from that of rho_S2 anywhere; the gain is in the level of the medians. In R3 the
highest rank correlation belongs to `second` (0.76 [0.57, 0.87]; 0.67 [0.42, 0.83] with the lines of
the primitive orbit).

Share of near pairs right minus that of `ref_S2`, paired 95 % bootstrap (`summary.md` T5):

| candidate | opened | R4 | pilot2 | R3 | R2b | R2b_long |
|---|---|---|---|---|---|---|
| `ref_S2_cal` (c = 1.24) | +0.007 [-0.025, +0.039] | -0.156 [-0.240, -0.073] | -0.066 [-0.159, +0.034] | +0.092 [+0.047, +0.136] | +0.020 [-0.005, +0.051] | +0.014 [-0.027, +0.055] |
| `first_cal` | +0.022 [-0.011, +0.057] | -0.042 [-0.104, +0.021] | +0.033 [-0.034, +0.115] | +0.092 [+0.037, +0.144] | +0.031 [-0.005, +0.070] | +0.054 [-0.027, +0.135] |
| `frac_prim` | +0.047 [+0.011, +0.086] | -0.062 [-0.136, +0.010] | +0.049 [-0.032, +0.131] | +0.146 [+0.071, +0.212] | +0.046 [+0.000, +0.092] | +0.095 [+0.000, +0.189] |

### 7.2 Transfer over opened, R4, pilot2, R3, R2b_long (`summary.md` T2)

| candidate | sd of the five set medians [95 %] | largest minus smallest | pooled half width [95 %] | pooled rms | set-balanced half width | replicates with sd below `ref_S2` | sd with R2b all | pooled half width with R2b all |
|---|---|---|---|---|---|---|---|---|
| `ref_S2` | 0.151 [0.102, 0.241] | 0.328 | 0.263 [0.229, 0.305] | 0.345 | 0.310 | | 0.355 | 0.433 |
| `ref_L` | 0.916 [0.858, 1.054] | 2.557 | 0.731 [0.649, 0.841] | 0.788 | 1.107 | 0.00 | 0.591 | 0.866 |
| `ref_const` | 1.032 [0.938, 1.141] | 2.820 | 0.944 [0.754, 1.174] | 0.983 | 1.230 | 0.00 | 0.920 | 0.824 |
| `ray_mean` | 0.203 [0.143, 0.260] | 0.558 | 0.297 [0.266, 0.324] | 0.360 | 0.314 | 0.10 | 0.374 | 0.475 |
| `first_near` | 0.089 [0.059, 0.169] | 0.195 | 0.201 [0.180, 0.243] | 0.299 | 0.227 | 0.99 | 0.306 | 0.364 |
| `first` | 0.093 [0.065, 0.171] | 0.195 | 0.201 [0.180, 0.243] | 0.299 | 0.227 | 0.99 | 0.305 | 0.362 |
| `first_o3` | 0.076 [0.054, 0.125] | 0.176 | 0.213 [0.181, 0.255] | 0.314 | 0.217 | 1.00 | 0.286 | 0.376 |
| `first_o2` | 0.088 [0.059, 0.124] | 0.236 | 0.250 [0.221, 0.279] | 0.349 | 0.250 | 0.98 | 0.284 | 0.387 |
| `second` | 0.078 [0.044, 0.117] | 0.192 | 0.218 [0.186, 0.266] | 0.305 | 0.205 | 1.00 | 0.203 | 0.329 |
| `o2_or_second` | 0.090 [0.066, 0.122] | 0.228 | 0.198 [0.173, 0.224] | 0.303 | 0.200 | 1.00 | 0.255 | 0.336 |
| `open` | 0.074 [0.045, 0.154] | 0.166 | 0.204 [0.167, 0.258] | 0.309 | 0.221 | 0.99 | 0.295 | 0.378 |
| `first_beat` | 0.089 [0.063, 0.153] | 0.182 | 0.192 [0.170, 0.232] | 0.289 | 0.215 | 1.00 | 0.255 | 0.334 |
| `frac` | 0.073 [0.051, 0.125] | 0.169 | 0.175 [0.151, 0.210] | 0.292 | 0.180 | 1.00 | 0.292 | 0.350 |
| `frac_open` | 0.050 [0.041, 0.119] | 0.112 | 0.170 [0.136, 0.224] | 0.300 | 0.181 | 1.00 | 0.306 | 0.348 |
| `S2_prim` | 0.134 [0.088, 0.228] | 0.328 | 0.255 [0.223, 0.303] | 0.346 | 0.302 | 0.97 | 0.356 | 0.438 |
| `first_prim` | 0.079 [0.046, 0.163] | 0.195 | 0.198 [0.165, 0.246] | 0.299 | 0.222 | 0.99 | 0.309 | 0.364 |
| `second_prim` | 0.060 [0.039, 0.115] | 0.152 | 0.234 [0.208, 0.280] | 0.308 | 0.231 | 0.99 | 0.212 | 0.357 |
| **`frac_prim`** | 0.057 [0.033, 0.119] | 0.130 | 0.168 [0.138, 0.209] | 0.293 | 0.175 | 1.00 | 0.296 | 0.352 |

These statistics do not change when a candidate is multiplied by a constant, so the `_cal`
versions have the same rows. Reading, as expectations only:

- Every cloud candidate has a smaller spread of the set medians than rho_S2 (0.05 to 0.09 against
  0.15) in at least 98 % of the replicates. Among the cloud candidates the intervals overlap; this
  table does not separate `frac_prim` from `first` or `second`.
- `ray_mean`, the single ray, is worse than rho_S2 (0.203) and has a negative rank correlation in
  R3 (-0.31): the cloud matters, not only the direction of its centre.
- `first_near` is the frequency-map variant that experiment 101 computed and set aside because its
  balanced accuracy at c = 1 was lower. Its constant offset (about -0.2 dex) hid that its set
  medians agree better than those of rho_S2.
- `second` and `o2_or_second` do not improve on `first`. With c = 1 `second` predicts 1.7 to 2.6
  times the measured radius in the four long-horizon sets: neighbours are not lost only at a
  second line.
- `open` (no exchange lines) and `frac_open` have the smallest spread of medians, but lose rank
  correlation in R3 (0.34 for `frac_open`) and contradict table N3 there.
- `first_beat` (horizon-aware) moves R2b all from +0.47 to +0.35 and pilot2's rank correlation
  from 0.80 to 0.91; it does not repair R2b.
- With R2b all in place of R2b_long no candidate transfers (standard deviation 0.20 to 0.37).
- The pooled rms (0.29 to 0.31 for most cloud candidates, 0.345 for rho_S2) is dominated by a few
  orbits that are off by a factor 10 and more (section 7.5).

### 7.3 Why rho_S2 works in the opened family, and where it cannot

In the opened family rho_S2 is right at the median for the orbits limited by a single-mode line
of order 1 or 2 (lr -0.05 and +0.03) and too strict for the other classes (+0.10 to +0.42;
`worst.md` W3, class of the limiting line). Two factors cancel for the first group: rho_S2 uses
the mean kappa, about 2.6 times the median one (experiment 101 section 5), and asks for the whole
action of the line, where half of the neighbours are lost at about a quarter of it
(0.25 x 2.6 = 0.66, a factor 0.81 in distance). For lines of order 3 and 4 the second factor is
larger and nothing cancels. `frac_prim` has medians between -0.11 and +0.03 in all eight classes of
the opened family.

### 7.4 The geometry on single neighbours (`neighbours_check.md`; 77,466 of 80,720 stored runs, level-set correction below 0.05)

Does a neighbour's fate follow from whether its initial actions lie beyond a line?

- **Beyond no line** the share of regular neighbours is 0.925 (opened), 0.903 (R4), 0.837
  (pilot2), 0.949 (R3), 0.917 (R2b). **Beyond exactly one line** it is 0.115, 0.119, 0.198, 0.359,
  0.681 (N1). So in the three `liliao_large` sets with 2,000 periods being beyond one line is
  nearly always enough, in R3 less so, in R2b not.
- **But the loss starts before the line** (N3, opened family, neighbours near one class of line
  only, share regular by s):

| class | s <= 0.1 | 0.1 to 0.2 | 0.2 to 0.3 | 0.3 to 0.5 | 0.5 to 0.7 | 0.7 to 1 | 1 to 1.5 |
|---|---|---|---|---|---|---|---|
| single, order 1 | 1.00 / 20,832 | 0.81 / 100 | 0.12 / 51 | 0.00 / 41 | 0.00 / 37 | 0.00 / 47 | 0.00 / 49 |
| single, order 2 | 1.00 | 0.89 / 197 | 0.09 / 94 | 0.04 / 76 | 0.00 / 42 | 0.02 / 41 | 0.03 / 38 |
| single, order 3 | 1.00 | 0.93 / 138 | 0.73 / 56 | 0.38 / 48 | 0.10 / 20 | 0.00 / 17 | 0.00 / 17 |
| joint, order 3 | 1.00 | 0.99 / 386 | 0.81 / 64 | 0.47 / 60 | 0.15 / 20 | 0.00 / 19 | 0.00 / 7 |
| joint, order 4 | 1.00 | 0.95 / 124 | 0.95 / 43 | 0.85 / 66 | 0.42 / 38 | 0.46 / 26 | 0.46 / 24 |
| single, order 4 | 1.00 | 1.00 / 29 | 1.00 / 8 | 1.00 / 23 | 1.00 / 5 | 1.00 / 3 | |
| exchange, order 3 | 1.00 | 0.98 / 44 | 0.92 / 24 | 1.00 / 13 | 1.00 / 4 | 1.00 / 7 | 1.00 / 2 |
| exchange, order 4 | 1.00 | 0.95 / 168 | 0.85 / 46 | 0.89 / 38 | 0.85 / 13 | 0.92 / 13 | 1.00 / 9 |

  In the opened family: lines of order 1 and 2 are fatal at about a quarter of the way, lines of
  order 3 (single or joint) at about 0.4, joint lines of order 4 lose about half of the neighbours
  from 0.5 on, and single-mode lines of order 4 and exchange lines are crossed without loss (small
  counts for the last two).
- **This pattern by class does not carry over.** In R3 (lines of the primitive orbit) the
  single-mode line of order 3 alone is harmless (0.87 to 1.00 in every bin with more than 4
  neighbours; 195 neighbours with s above 0.1), and an exchange line of order 3 loses neighbours
  gradually (0.92, 0.78, 0.74, 0.68, 0.45 over the five bins from 0.1 to 1). In R4 and pilot2 single-mode lines of order 4 lose neighbours from s of about 0.2 on
  (R4: 0.73 / 11, 0.74 / 19, 0.25 / 8 in the bins from 0.2 to 0.7; pilot2: 0.50 / 6, 0.25 / 4 in the
  bins from 0.2 to 0.5), where the opened family shows none lost. In R2b a
  single-mode line of order 1 alone is harmless (0.79 to 1.00): the horizon is short.
- **Per-neighbour rule "lost when level >= 1"** (N4), share right on the rungs near the orbit's
  radius: `frac` level 0.868 (opened), 0.856 (R4), 0.790 (pilot2), 0.662 (R3), 0.660 (R2b); first
  line 0.790, 0.771, 0.691, 0.659, 0.654; total action over S2: 0.810, 0.843, 0.738, 0.634, 0.647.
- **Inside one rung of one orbit** (N5; rungs with 20 % to 80 % regular), the area under the ROC
  curve of the neighbour's own level for "lost": opened 0.958 [0.945, 0.969] (153 cells), R4 0.906
  [0.872, 0.937] (45), pilot2 0.875 [0.833, 0.914] (38), R3 0.432 [0.356, 0.507] (23), R2b 0.633
  [0.601, 0.664] (228). At one distance from one orbit, the neighbours that are lost are those
  with the larger actions; this is direct support for a picture in the action plane in three
  sets. Two limits: the total action over S2 does as well in those sets (0.957, 0.896, 0.815), so
  this check does not tell the lines apart from the plain size of the action; and in R3 the
  line levels say nothing (0.43), while the total action says a little (0.672 [0.582, 0.765]).

### 7.5 Where the recommended candidate is worst (`worst.md`, `worst_orbits.csv`)

Orbits off by more than a factor 3, `frac_prim` against `ref_S2`: opened 7 against 16 (all too
strict), R4 0 against 2, pilot2 5 against 5, R3 0 against 9, R2b_long 7 against 12, R2b all 55
against 60 (W1).

- **Too strict by a factor 10 and more, next to the edge of linear stability.** Opened family:
  0.996_0.984 (lr +1.12; rho_S2 +1.26) and 1.035_1.039 (+0.99; +1.14), both in the margin band
  nearest zero, omega_2 = 0.499, limited by the joint line (1, 2) = 1. Pilot2: 7.6_10.4 (+2.11),
  7.9_9.7 (+1.93), 18.2_0.8 (+0.92), with omega_1 of 0.0005 to 0.0013, limited by omega_1 = 0, and
  with 0.9 to 2.5 turns of that angle in 2,000 periods. Next to the edge the twist is large (the
  normal form divides by the distance to the edge), every line is then predicted at a tiny action,
  and the neighbours do not follow. Neither the cloud nor the fractions repair this; rho_S2 fails
  on the same orbits by the same amount. It is not a general effect of the edge: in the opened
  family the median lr is -0.03 for the 3 orbits with edge distance below 0.001 and +0.04 for the
  15 between 0.001 and 0.003 (W3).
- **Too generous by a factor 2 to 3.4 in `roadmap_case2`** where the limiting line is of order 4
  or an exchange line of order 2: R4 15.2_5.2 (-0.40), 11.3_6.3 (-0.39), 12.5_7.9 (-0.38);
  pilot2 11.3_8.8 (-0.53). The class median for a single-mode line of order 4 is -0.27 in R4
  (rho_S2: -0.02). f4 = 1 is too large for this family: R4 alone would choose f4 = 0.35
  (`sensitivity.md`), the opened family 0.7 (flat from 0.5 to 1), R2b_long 3.
- **R2b with a short horizon.** Median lr by turns of the slower angle: below 4, +2.22 (33
  orbits); 4 to 20, +0.69 (26); 20 and more, +0.02 (36). No candidate of this experiment
  describes a radius measured before the slow angle has turned a few times.
- **R2b_long** keeps 7 orbits too strict by more than a factor 3 (worst: stab971-0510, +1.18),
  with no common feature found here (condition numbers from 15 to 456 among the six worst).

What the other sets would have chosen (`sensitivity.md`; diagnostic, not used): f3 = 0.5 is the
choice of the opened family, pilot2, R3 and R2b_long alike; f12 would be 0.12 in R4, pilot2 and R3
and 0.35 in R2b_long (opened: 0.25); f4 as above. At the tuned numbers the mean |lr| is 0.148
(opened), 0.161 (R4), 0.326 (pilot2), 0.104 (R3), 0.259 (R2b_long); the best of the grid per set
would give 0.146, 0.104, 0.287, 0.086, 0.249.

## 8. Limits

- **Development phase; selection on the data.** The two numbers were tuned on the opened family
  only. The form of the candidate was chosen among about twenty variants after their scores on
  all sets were seen, and R3, R4, pilot2 and R2b were all used for that choice. The transfer
  scores are therefore not out-of-sample.
- **The mechanism is not confirmed in R3**, the development set of the family proposed as test
  set (D): the line levels of single neighbours say nothing there (N5), the fatal class differs
  from the opened family (N3), and the rank correlation is 0.40 [0.12, 0.63]. The measured radii
  of R3 span a factor 3.7 and rest on two rungs of 16 neighbours a quarter decade apart. At
  rho of 0.05 to 0.18 the first-order actions and a twist from an order-3 jet may not describe
  the neighbour at all.
- **R4: the yes/no reading of rho_S2 is better** (0.885 against 0.823), and the candidate is
  0.11 dex too generous there and in pilot2.
- **Order 4 is the weak part.** f4 = 1 is a fixed choice ("the line itself"); the sets disagree
  on it by a factor 8. A quantity that knows the strength of each resonance (the resonant
  coefficients of the jets in `results/104_dev_master/jets/`) was not used here; another agent
  of this round has that lens.
- **Five sets, not five independent families.** opened, R4, pilot2 and R3 are from one catalogue
  (`liliao_large`); R4 and pilot2 are one family; 97 of 101 orbits of R2b are one family; orbits
  lie on mass grids, and the bootstrap treats them as independent. The standard deviation of
  five medians is itself a noisy statistic (interval 0.033 to 0.119).
- **Rows are pooled unequally:** 137 of the 298 pooled log ratios are from the opened family, on
  which the numbers were tuned. The set-balanced half width (0.175 against 0.310) is given for
  that reason.
- **Finite horizon.** The candidate has no time in it. Orbits with fewer than 20 turns of the
  slower angle are outside what it can describe (R2b all).
- **First order.** Actions are first-order in rho; the cloud ignores the sampler's level-set
  correction; the frequency map is the order-3 normal form (twist constant in the action).
- **Primitive orbit.** K is found by a threshold (1e-4) on the mismatch at T/K, K up to 6; one
  single-circuit record of the opened family has a mismatch of 1.9e-4 at T/2. Satellites that
  nearly repeat are treated as single circuits.
- **The stored twist data were taken as given** (tau, omega, sigma; not recomputed here), as was
  label v2.
- No figure was made.

## 9. Files

| File | Content |
|---|---|
| `g_lib.py`, `g_geom.py`, `g_cands.py`, `g_score.py`, `g_recommended.py` | libraries (section 4) |
| `g01_cmodes.py` ... `g09_summary.py`, `test_g105.py` | steps and tests (section 4) |
| `results/105_refine_geometry/cmodes/` | c_j(phi), weights, kappa_1, kappa_2 per orbit |
| `results/105_refine_geometry/tuned.json` | f12, f3, the loss surface |
| `results/105_refine_geometry/primitive.csv` | K, m, mismatches per orbit |
| `results/105_refine_geometry/candidates.parquet`, `.csv` | every candidate radius per orbit, the limiting line, edge distance |
| `results/105_refine_geometry/scores.json`, `scores.md`, `summary.md`, `log_ratios.csv` | scores of every candidate; condensed tables; lr per orbit and candidate |
| `results/105_refine_geometry/neighbours_check.md`, `.json` | tables N1 to N5 |
| `results/105_refine_geometry/sensitivity.md`, `.json` | what each set would choose (diagnostic) |
| `results/105_refine_geometry/worst.md`, `worst.json`, `worst_orbits.csv` | section 7.5 |
| `results/105_refine_geometry/g0*_console.log` | run logs |

One row of `results/registry.csv` records this experiment.
