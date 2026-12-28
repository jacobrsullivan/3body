# Experiment 060: twist matrix and resonance data of linearly stable orbits (development tier)

Written 24 December 2026. Units: G = 1. Nothing here is rigorous (double precision, no
interval arithmetic). No novelty claim is made.

**Evidence tags.** "computed here" = by a script in this folder, output path given. "read in
notes/03" = a number quoted in `notes/03_kam_normal_form_and_regularity_tests.md`, whose author
read the source in full text; the source was not re-opened for this experiment. "recalled" =
from memory, not checked against a source.

## Purpose

1. Library code `src/rfi/normal_form.py`: for one planar periodic orbit (zero or non-zero angular
   momentum, any masses, periodic or periodic up to a rotation) compute the order-3 Taylor
   expansion of the reduced symplectic return map, the stability angles, the Birkhoff normal form
   to order 4 (the 2 x 2 twist matrix), the resonances up to order 8, and conditioning
   diagnostics, with a clear status when the twist is not computable.
2. Validate it (published values, invariance, symplecticity, synthetic maps, frequency analysis).
3. Apply it to development-tier catalogues.
4. Propose graded scores for hypothesis H-graded (PROTOCOL.md section 1).

## How to run

From the investigation root, with `.env/bin/python`:

Run in this order (each step reads the outputs of the earlier ones):

| # | Command | What | Runtime measured here |
|---|---|---|---|
| 0 | `.env/bin/python -m pytest tests/test_normal_form.py -q` | 24 fast tests | 8 s (25 s under load) |
| 1 | `.env/bin/python experiments/060_twist_dev/validate.py` | part 2, single process | 49 s (4 to 5 min under load) |
| 2 | `.env/bin/python experiments/060_twist_dev/twist_job.py` | part 3 first pass: label, then twist; 4 workers, resumable | under load: roadmap_case2 191 s; fig8sat821 840 s; chor462 about 3,200 s |
| 3 | `.env/bin/python experiments/060_twist_dev/relabel.py` | rung-0 verdicts from the current `rfi.labels`, with its SHA-256; 4 workers | 72 s |
| 4 | `.env/bin/python experiments/060_twist_dev/rescue_job.py` | part 3 second pass on "ill_conditioned" orbits (four starting points); 4 workers | 1,548 s for 30 orbits |
| 5 | `.env/bin/python experiments/060_twist_dev/shift_check.py` | accuracy check from another starting point; 4 workers | 93 s |
| 6 | `.env/bin/python experiments/060_twist_dev/degenerate_scan.py` | det tau along two lines of the mass grid, single process | 21 s |
| 7 | `.env/bin/python experiments/060_twist_dev/summarise.py` | final statuses, tables, distributions (no integration) | seconds |
| 8 | `.env/bin/python experiments/060_twist_dev/make_tables.py > results/060_twist_dev/part3_tables.md` | the Markdown tables of part 3 below | seconds |

"Under load" means a load average of 50 to 120 on the 14 cores (other jobs of the campaign);
those runtimes are upper bounds. Seeds: sample of roadmap_case2 `numpy` seed 20261224; tilted
sections seeds 1, 2; synthetic maps seeds 0 to 4; random directions seed 5.

**The shared labeller changed during step 2.** `src/rfi/labels.py` was replaced by its owner
while the job ran (rung 0 went from two double-precision runs to three, two of them from states
moved by one unit in the last place). roadmap_case2, fig8sat821 and 13 rows of chor462 were
labelled by the first version, 137 rows of chor462 by a later one. Step 3 recomputed all 532
rung-0 verdicts with the version of 18:33 on 24 December 2026 (SHA-256
`7de3e2a6c60f01490d13d139c48dba71c367c8f9cac679edeafcb99d683a79f7`). One verdict changed
(fig8sat821 row 700, "stable" to "undecided"); the tables below use the recomputed verdicts and
do not count the twist of that row. A fresh run of step 2 labels with the current version.

## Files

| File | Content |
|---|---|
| `src/rfi/normal_form.py` | the library (about 1,150 lines) |
| `tests/test_normal_form.py` | 24 tests |
| `validate.py` | part 2; writes `results/060_twist_dev/validation.json`, `validation_stdout.txt` |
| `twist_job.py` | part 3; writes `results/060_twist_dev/{roadmap_case2,fig8sat821,chor462}.jsonl` (raw, thresholds off), logs `job.log`, `job_chor462.log` |
| `relabel.py` | writes `labels_final.jsonl` (verdict, margin, error, SHA-256 of `labels.py`) and, if an orbit became "stable", `twist_extra.jsonl` (none did) |
| `rescue_job.py` | second pass with `analyse_multi`; writes `rescue.jsonl`, `rescue_stdout.txt` |
| `summarise.py` | merges the above, applies the default thresholds; writes `table_<subset>.csv` (one row per orbit: verdict, status, reason, angles, twist, determinant, resonances, scores), `summary.json`, `summarise_stdout.txt` |
| `shift_check.py` | writes `shift_check.jsonl`, `shift_check_summary.json` |
| `degenerate_scan.py` | writes `degenerate_scan.json` |
| `make_tables.py` | writes `part3_tables.md` |

Each line of the `.jsonl` files holds: `id`, `label` (verdict, margin, error from
`rfi.labels.label_record`, rung 0), and `twist` = the dict returned by
`rfi.normal_form.analyse` (below), or `null` with `not_attempted` = reason.

## Method (route B of notes/03, section 4.2, run here)

Notes/03 validated "route A" (explicit reduced coordinates, unit masses) and designed "route B"
without running it. The library implements route B in a canonical chart, so that one code path
serves every case of the task. The polynomial steps (constraint, landing, homological equation)
follow notes/03 section 3 and its script `notes/03_support/eight_twist.py`; they are written
here on symmetric tensors with `numpy.einsum` instead of dictionaries.

1. **Coordinates.** x = (Q1, Q2, P1, P2) in R^8, Q_i = r_i - r_3, P_i = m_i (v_i - v_cm), i = 1, 2.
   This is a canonical chart of the phase space with the centre of mass removed:
   Omega(u, w) = u^T JC w, JC = [[0, I], [-I, 0]];
   H = |P1|^2/2m1 + |P2|^2/2m2 + |P1+P2|^2/2m3 - m1 m3/|Q1| - m2 m3/|Q2| - m1 m2/|Q1-Q2|;
   L = Q1 x P1 + Q2 x P2. X = JC grad H generates time, xi = JC grad L generates rotations.
   Masses are runtime parameters of one compiled integrator.
2. **Slice.** x(s) = x0 + W s + N c(s), s in R^4. Default section: W is an orthonormal basis of
   the orthogonal complement of span{grad H, grad L, X, xi}, built as (e1, e2, JC^T e1, JC^T e2);
   N = (grad H, grad L); c(s) = O(s^2) is solved order by order so that H and L keep their values.
   *The chart is exactly symplectic with the standard matrix.* Derivation: the pulled-back form is
   E(s)^T JC E(s) with E = W + N Dc(s). W^T JC W is the standard matrix by construction.
   W^T JC N = 0 because JC N = (X, xi), orthogonal to W. N^T JC N = 0 because
   grad H . JC grad L = {H, L} = 0. So the form is constant. (Computed here: the code evaluates
   the pulled-back form to degree 2 and finds it constant to 1e-9; `validation.json`, V3.)
   Another section is given by two covectors (a, b) replacing (X, xi); W and N are then sheared
   along X and xi, the form is no longer constant, and the symplecticity test uses the
   s-dependent form.
3. **Flow jet.** heyoka `var_ode_sys` of order 3 in (x, T) with the equations written as
   dx/ds = T X(x): 8 x 220 = 1,760 states. The rotation R(-theta - phi) is an explicit cubic
   polynomial in phi.
4. **Return map.** The return time t(s) and rotation phi(s) are solved order by order so that
   the image lies on the section; P(s) = Pi (image - x0), Pi the projector onto s along N, X, xi.
5. **Fixed point.** Before the jet, the orbit is refined by Newton as a fixed point of the
   reduced map on its own level (H0, L0), using first-order jets (period and rotation angle are
   re-solved). Catalogue rows converged to 1e-10 reach 1e-14. The step is refused if it would
   move the point by more than 1e-3.
6. **Normal form.** Eigenvectors v_j of P1 with Im mu_j > 0, normalised to
   Omega(Re v_j, Im v_j) = sigma_j / 2; quadratic homological equation H2 = B / (Lambda^alpha -
   Lambda_j); corrected cubic R = C + DB.H2; d_jl = coefficient of z_j |z_l|^2 in R_j divided by
   mu_j; tau_jl = sigma_l Im d_jl / (4 pi^2).
7. **Several starting points** (`analyse_multi`). The twist matrix does not depend on where the
   orbit is cut, but the rounding error of the jet does (two starting states of one orbit gave
   estimates 4e-5 and 3e-3). `analyse_multi` repeats the analysis from the starting points
   0, 0.19, 0.43, 0.71 of the period, keeps the run with the smallest internal estimate, and
   replaces that estimate by the disagreement with the second-best run when it is larger.

**Conventions** (notes/03 section 3). Angles omega_1 <= omega_2 in turns, in (0, 1/2); Krein
signs sigma_j; signed actions I_j = 2 pi sigma_j |z_j|^2, where |z_j|^2 is the symplectic area of
mode j divided by 2 pi; normal form theta -> theta + omega + tau I. Kapela-Simo convention:
d_KS = -2 pi diag(sigma) tau diag(sigma), det d_KS = 4 pi^2 det tau.
**Scale-free twist.** tau_hat = tau * T |H|. T |H| is an action that depends only on the orbit, so
det tau_hat = det tau (T |H|)^2 does not change under q -> lambda q, v -> lambda^(-1/2) v, nor
under a change of the mass unit. (Computed here: the figure-eight at two sizes gives
det tau_hat = -25.6991392506 and -25.6991392502; `validation.json`, V1.)

**Conversion used for the published fixed points** (derived here). Kapela and Simo's reduced
variables (q1, q2, q3, p1, p2, p3; angular momentum M) are the heliocentric canonical variables in
the frame whose first axis is Q1: Q1 = (q1, 0), Q2 = (q2, q3), P1 = (p1, -L/q1), P2 = (p2, p3),
L = q2 p3 - q3 p2 - M. Substituting into the kinetic energy |P1|^2 + |P2|^2 + P1.P2 for unit
masses gives their Hamiltonian as quoted in notes/03 section 4.2 term by term, and
Q1 x P1 + Q2 x P2 = M.

### What `analyse` returns

`status`; `x0`, `state0` (refined starting point, reduced and inertial); `period`,
`relative_rotation`, `energy`, `angular_momentum`; `refine` (residual before and after, shift);
`closure`, `sympl_defect`, `sympl_defect_rel` (degrees 0, 1, 2 of DP^T omega(P) DP - omega),
`jet_norms`; `margin`, `rho` (trace-based, same definition as `rfi.labels`); `omega`,
`omega_tol_diff`; `delta_by_order` (smallest distance for each order 1..8), `delta4`, `delta4_k`;
`resonances` (the 12 nearest of the 72 relations of order <= 8, each with k, k0, order, dist, kind,
the action at which the normal form reaches it, and k.tau.k); and, when the status is "ok":
`sigma`, `tau`, `det_tau`, `tau_eig`, `tau_inertia`, `tau_cond_inv` (|smaller / larger
eigenvalue|), `tau_inv_norm_inf`, `action_unit` (= T |H|), `tau_hat`, `det_tau_hat`, `d_KS`,
`det_d_KS`, `d`, `tau_err_abs`, `tau_err_rel`, `tau_tol_diff`, `det_tol_diff`, `det_err_est`,
`tau_asym`, `re_d_max`, `cond_V`, `h2_max`, `h3_max`, `min_divisor_quadratic`,
`min_divisor_cubic`, `divisor_table`, `resonance_actions`, `mode_vectors_inertial` (the two
normalised eigenvectors as inertial displacement and velocity vectors, for sampling neighbours
at a chosen action). `analyse_multi` adds `multi` (every run) and `tau_err_rel_internal`. Use
`normal_form.jsonable` before `json.dumps`.

### Thresholds and statuses

- `near_resonance`: a resonance of order <= 4 closer than `res_tol` = 1e-4 turns. The twist
  fields are `None`; raw numbers are kept under `unreliable` for diagnosis only.
- `ill_conditioned`: internal error estimate of tau (largest of: difference between integrator
  tolerances 1e-15 and 1e-18, asymmetry of tau, |Re d| / 4 pi^2; relative to max |tau|) above
  `err_tol` = 1e-3, or a relative symplecticity defect of the jet above it. Twist fields `None`.
- `not_elliptic`, `failed`: see the module docstring.

How the two numbers were chosen (computed here, `summary.json` and `shift_check_summary.json`;
tables under "Accuracy checks" below): the internal estimate was compared with two independent
measures of the true error. (i) Recomputing from a starting point moved by 0.37 T:
roadmap_case2, 300 orbits, relative difference of tau median 2.4e-12, largest 3.7e-9;
satellites with T <= 130, 13 orbits, largest 7.0e-6, at most 3.8 times the estimate. (ii) Pairs
of catalogue rows that are two starting states of one orbit (same T*; different size and phase):
37 pairs in fig8sat821 and chor462 with thresholds off, the scale-free twist differs by at most
9.1 times the estimate; the worst pair (fig8sat821 rows 771, 772; slow angle 2.2e-4 turns)
differs by 8.6 percent with an estimate of 0.9 percent. Hence `err_tol` = 1e-3 on the estimate.
With it, the 32 pairs in which both rows end with status "ok" differ by at most 0.35 percent
(median 4e-6 and 1e-5 in the two subsets). The first version of this experiment used 1e-2, the
number of notes/03 recipe step 11; it was tightened after seeing the factor 9. Raw estimates
reached 1e-1 at resonance distances of 1.8e-4 to 2.6e-4 and no orbit closer than 1e-4 to a
resonance of order <= 4 received a "stable" verdict at rung 0 with the current labeller; hence
`res_tol` = 1e-4, with the error test deciding above it.

## Results, part 2: validation (`results/060_twist_dev/validation.json`)

### V1. Figure-eight and two rotating eights against published values

Starting points: the fixed points printed by Kapela and Simo (read in notes/03, section 8 rows
4, 7, 8), unit masses, h = -1.2929708570, converted as above. The period and rotation angle of
the rotating eights are not printed in notes/03; they are solved here.

| Quantity | Published (read in notes/03) | notes/03 route A (computed there) | Route B (computed here) |
|---|---|---|---|
| Eight, nu_1 | 0.00842 27247 08131 (Simo 2002); 0.008422724708131378 (Hristov table, via catalogue) | 0.008422724708131426 | 0.008422724708135832 (KS point); 0.00842272470811952 (catalogue state) |
| Eight, nu_2 | 0.29809 25290 04750; 0.29809252900475012 | 0.2980925290047459 | 0.29809252900475000; 0.2980925290047462 |
| Eight, d11 | -37.6[09, 10] | -37.60921837 | -37.6092183715 |
| Eight, d12 = d21 | 3.51[0, 1] | 3.51008208 | 3.5100820806 |
| Eight, d22 | 0.08[1, 2] | 0.08114244 | 0.0811424351 |
| Eight, det d | -15.37[2, 3] | -15.37237977 | -15.3723797728 |
| M = 0.0048828125, d11 | -36.39[4, 5] | -36.39482781 | -36.3948278134 |
| M = 0.0048828125, d22 | 0.08[8, 9] | 0.08812147 | 0.0881214730 |
| M = 0.0048828125, d12 | -3.50[5, 6] | +3.50558593 | +3.5055859253 (sign differs from the published table, as in notes/03) |
| M = 0.0048828125, det d | -15.49[6, 7] | -15.49629852 | -15.4962985173 |
| M = 0.1484375, d11 | -0.5[49, 50] | -0.54964 | -0.5496414806 |
| M = 0.1484375, d12 | 3.28[0, 1] | 3.28043 | 3.2804275531 |
| M = 0.1484375, d22 | 1.55[7, 8] | 1.55711 | 1.5571090400 |
| M = 0.1484375, det d | -11.61[7, 8] | -11.617057 | -11.6170566493 |
| Eight, tau (Chen convention) | - | [[5.98569301, 0.55864691], [0.55864691, -0.01291422]], det -0.38938693 | [[5.9856930096, 0.5586469138], [0.5586469138, -0.0129142196]], det -0.3893869285 |

Bracket notation as in notes/03: -37.6[09, 10] is the interval [-37.610, -37.609]. Every route-B
value lies inside its published interval, except the sign of d12 at M = 0.0048828125. Solved
here: M = 0.0048828125 has T = 6.283110019268, theta = -0.0797480056; M = 0.1484375 has
T = 6.218885401555, theta = -2.3026870698 rad (rotation over one period; the sign depends on the
orientation of M). Multipliers: within 3e-14 of the published enclosures for the eight and
inside them for M = 0.1484375. For M = 0.0048828125 the real part of the first multiplier
quoted in notes/03 (0.998512197[6, 7]) differs from ours (0.9985121963) by 1.3e-9; the quoted
real and imaginary parts (0.05452883[4, 5]) do not have unit modulus together, ours do, and
route A of notes/03 gives the same angle as route B to 1e-14. Not resolved (transcription or
misprint; the source was not re-read).

### V2. Invariance (computed here)

Seven variants per orbit: starting point moved by 0.13, 0.37, 0.71 of the period; two random
tilted sections; two relabellings of the bodies (a different body becomes the origin of the
chart, which changes the chart when the masses differ). Largest relative difference from the
base run:

| Orbit | masses | L | theta (rad) | sigma | det tau_hat | max diff of det tau | max diff of tau |
|---|---|---|---|---|---|---|---|
| figure-eight | 1, 1, 1 | 0 | 0 | (-, +) | -25.699 | 1.9e-11 | 1.8e-12 |
| rotating eight M = 0.1484375 | 1, 1, 1 | 0.148 | -2.3027 | (-, +) | -19.026 | 9.4e-9 | 1.4e-8 |
| roadmap_case2 2.6, 37.5 | 2.6, 37.5, 1 | 10.49 | 0.0105 | (-, -) | -1.258e5 | 1.1e-10 | 2.3e-11 |
| roadmap_case2 7.1, 21.5 | 7.1, 21.5, 1 | 29.53 | 0.0105 | (-, -) | -4.321e4 | 1.2e-11 | 2.8e-12 |

The whole matrix tau is invariant, not only its determinant, and the Krein signs agree in all
28 variants.

### V3. Symplecticity of the order-3 map (computed here)

Relative defect of DP^T omega(P) DP - omega at degrees 0, 1, 2 in s, for the four orbits above,
default and tilted sections (8 cases): at most 7.5e-14, 2.0e-12 and 1.5e-10. Negative control:
changing one cubic coefficient by a relative 1e-6 raises the degree-2 defect to between 1.9e-7
and 2.0e-6. In the default section the pulled-back form is the constant standard matrix (its
value at s = 0 equals the standard matrix to 1e-15 in all 8 cases); in the tilted sections it is
not constant and the test uses the s-dependent form.

### V4. The polynomial against the integrated return map (computed here)

Largest error of the order-3 polynomial over three random directions, for |s| halved three
times: ratios 15.9, 16.0, 15.9 (figure-eight); 16.1, 16.0, 16.0 (rotating eight); 16.0, 16.1,
19.1 (roadmap 2.6, 37.5; the last value is at rounding level, 8e-14). Expected 16 for a
remainder of degree 4.

### V5. Synthetic maps (computed here)

- Five maps S o C o N o C^-1 o S^-1 (N an integrable twist map with prescribed angles, Krein
  signs and twist; C two polynomial symplectic shears; S a linear symplectic map; all four sign
  patterns, one with det tau = 0): angles recovered to 1e-16, tau to at most 8e-15, Krein signs
  in all five, the zero determinant to 1e-15.
- Quadratic Henon map (an exactly polynomial symplectic map), three pairs of angles: tau equals
  the closed form -(3 cot(a/2) + cot(3a/2)) / (32 pi^2) to 1e-15. The closed form is recalled
  (accelerator-physics literature, not re-read); the agreement is the check.
- Coupled cubic polynomial map (no closed form): rotation numbers of 4,096 exact iterates
  against omega + tau I, four starts: relative differences 3e-4 to 8e-4 where one contribution
  dominates the shift; 1.1e-2 and 4.7e-2 for the first mode in the two mixed starts, where its
  two contributions nearly cancel (predicted shifts 1.9e-8 and 6.9e-8 turns).

### V6. Frequency analysis of the integrated return map (computed here)

1,024 returns from small normal-mode amplitudes; measured shift of each rotation number against
tau I (six starts per orbit, two amplitude levels chosen so that the own shift is 1e-5 and 4e-5
turns):

| Orbit | largest relative difference between measured and predicted shift |
|---|---|
| figure-eight | 1.6e-2 (2.8e-3 without the start where the two contributions nearly cancel) |
| rotating eight M = 0.1484375 | 2.0e-3 |
| roadmap_case2 2.6, 37.5 (unequal masses, L = 10.5) | 5.7e-3 |
| roadmap_case2 7.1, 21.5 (unequal masses, L = 29.5) | 4.4e-3 |

The differences grow with the amplitude, as expected from the neglected terms of order I^2. For
unequal masses and non-zero angular momentum this is the only check against something other
than the normal-form code itself, together with V2 and V3.

## Results, part 3: development-tier orbits

Computed here: `results/060_twist_dev/summary.json`, `table_<subset>.csv`, `part3_tables.md`.
Source flags only select the orbits: all 82 flagged rows of hristov/fig8sat821, all 150 flagged
rows of hristov/chor462, and 300 of the 16,739 flagged rows of liliao_large/roadmap_case2
(seed 20261224). Verdict: `rfi.labels.label_record` with `max_rung = 0` (double precision).
The twist was attempted only for verdict "stable". The multiprecision rungs of `rfi.labels`
were not run: an orbit undecided at rung 0 is reported as not done, whatever its true status.

### Reading of the tables (the tables themselves follow)

1. **Coverage.** roadmap_case2: 300 of 300. fig8sat821: 46 of 82 (53 with verdict "stable",
   that is linearly stable, at rung 0). chor462: 83 of 150 (94 with verdict "stable"). Of the
   85 rows with verdict "undecided" at rung 0, 74 have a published slow angle of at most 2.2e-4
   turns (all 29 of fig8sat821, 45 of the 56 of chor462): there 2 - rho = (2 pi omega)^2 is
   below 2e-6 and is not resolved from the rounding error of a monodromy matrix over 89 to 900
   time units. The other 11 (chor462 rows 216, 230, 231, 260, 362, 363, 376, 389, 391, 431,
   449) have published slow angles from 2.6e-4 to 1.3e-2 and periods 460 to 900; their rung-0
   margins are within 40 percent of the value implied by the published angles, but the
   labeller's error estimate exceeds a tenth of the margin. For comparison, the earlier
   two-run version of the labeller returned "stable" down to a published slow angle of 6.9e-5.
2. **Of the 147 orbits with verdict "stable" in the Hristov subsets, 129 have a twist** with
   internal error estimate below 1e-3 (12 of them only from the second pass) and 18 do not
   (estimates or disagreement between starting points from 1.0e-3 to 2.6e-1). These 18 have slow angles from
   1.8e-4 to 2.6e-2 and periods from 149 to 866; a longer mantissa is needed for them.
3. **Size of the determinant.** |det tau_hat| runs from 4.9 to 3.4e9 in roadmap_case2 (median
   9.0e3) and from 26 (the figure-eight itself) to 6.6e15 and 4.8e16 in the satellite subsets
   (medians 1.7e11 and 6.9e12). The satellites are long orbits (periods up to 900) and tau is
   the twist per return in units of T |H|, so large values are expected; no interpretation
   beyond that is offered.
4. **Degenerate twist.** In roadmap_case2 the determinant has both signs (102 positive, 198
   negative) and the matrix is close to rank one throughout: the ratio of its eigenvalues has
   median 3.5e-3, is below 1e-3 for 68 of the 300 orbits, and reaches 4.1e-6 (masses 9.9, 0.5,
   1). Along the grid line m1 = 11.4 the smaller eigenvalue of tau_hat goes linearly through
   zero between m2 = 3.3 and 3.4 (interpolated zero at m2 = 3.308) while the larger one changes
   by 1 percent and the nearest resonance of order <= 3 stays 0.010 turns away; a second
   crossing lies between m1 = 10.4 and 10.5 on the line m2 = 1.5. The sign therefore changes
   through zero, not through a divergence at a resonance. By continuity (an inference; only
   these two lines were followed, in double precision) the twist determinant vanishes on a
   curve of the mass plane that passes through linearly stable orbits of this family, away from
   low-order resonances. On such a curve condition (c) of the KAM statement quoted in notes/03
   section 1.1 does not hold although (a) and (b) do; the statement is a sufficient criterion,
   so this says nothing by itself about the motion there. Catalogue row (11.4, 3.3) is the
   closest found (eigenvalue ratio 8.7e-6). No orbit of the two Hristov subsets has an eigenvalue
   ratio below 3e-3; for three chor462 rows (104, 105, 407) the determinant is within ten error
   estimates of zero, so its sign is not established.
5. **Krein signs.** All 300 roadmap_case2 orbits have equal signs (-, -). The Hristov subsets are
   mostly mixed: (-, +) or (+, -) for 34 of 46 and 48 of 83.
6. **Resonances.** In roadmap_case2 the slow angle is at most 0.027 turns and the nearest
   relation of order <= 4 is omega_1 = 0 for 278 of 300 orbits; up to order 8 the nearest
   relation has order 5 to 8 for 174 of 300, with distances down to 1e-6 (order 7). In the
   satellite subsets the nearest relation of order <= 4 is omega_1 = 0 or 2 omega_1 = omega_2
   for 33 of 46 and 40 of 83 orbits.

The tables below are the output of `make_tables.py` (`results/060_twist_dev/part3_tables.md`),
pasted unchanged.

### Accounting: which orbits could be done

| Subset | tried | label stable | label undecided | label other | twist ok | of which only in the second pass | near_resonance | ill_conditioned | not_elliptic or failed |
|---|---|---|---|---|---|---|---|---|---|
| roadmap_case2 | 300 | 300 | 0 | 0 | 300 | 0 | 0 | 0 | 0 |
| fig8sat821 | 82 | 53 | 29 | 0 | 46 | 2 | 0 | 7 | 0 |
| chor462 | 150 | 94 | 56 | 0 | 83 | 10 | 0 | 11 | 0 |

### Orbits not done, with the reason

**roadmap_case2**: none.

**fig8sat821**: 36 not done.

- 29 with `rfi.labels` verdict not 'stable' in double precision (twist not attempted). Published slow angle of these rows: 2.62e-12 to 2.10e-04 turns. Rows: 0184, 0333, 0334, 0422, 0423, 0516, 0528, 0529, 0572, 0573, 0602, 0605, 0606, 0625, 0652, 0666, 0672, 0700, 0701, 0710, 0720, 0729, 0740, 0755, 0756, 0799, 0805, 0812, 0816.
- row 0183 (T = 149.1, published angles 2.05e-04, 0.1139): error estimate of tau 1.0e-03 (jet symplecticity defect 4.3e-11) above err_tol 0.001; second pass from 4 starting points: estimates 1e-03, 7e-02, 8e-05, 3e-04, disagreement of the two best 1.7e-03.
- row 0413 (T = 252.0, published angles 3.42e-03, 0.2750): error estimate of tau 1.2e-02 (jet symplecticity defect 5.4e-11) above err_tol 0.001; second pass from 4 starting points: estimates 1e-02, 5e-05, 7e-04, 3e-02, disagreement of the two best 2.1e-03.
- row 0567 (T = 166.8, published angles 4.71e-04, 0.0510): error estimate of tau 1.3e-02 (jet symplecticity defect 1.2e-13) above err_tol 0.001; second pass from 4 starting points: estimates 1e-02, 5e-01, 7e-04, 7e-03, disagreement of the two best 5.2e-03.
- row 0624 (T = 205.3, published angles 1.83e-04, 0.2403): error estimate of tau 9.6e-02 (jet symplecticity defect 2.6e-12) above err_tol 0.001; second pass from 4 starting points: estimates 5e-02, 5e-03, 2e-03, 8e-03, disagreement of the two best 2.2e-03.
- row 0728 (T = 250.0, published angles 2.67e-04, 0.0724): error estimate of tau 3.4e-03 (jet symplecticity defect 1.3e-10) above err_tol 0.001; second pass from 4 starting points: estimates 3e-02, 2e-03, 8e-01, 4e-01, disagreement of the two best 2.0e-02.
- row 0768 (T = 292.1, published angles 1.08e-03, 0.4644): error estimate of tau 4.0e-02 (jet symplecticity defect 4.8e-12) above err_tol 0.001; second pass from 4 starting points: estimates 2e-02, 2e-03, 2e-04, 7e-04, disagreement of the two best 1.2e-03.
- row 0783 (T = 274.8, published angles 2.37e-03, 0.4274): error estimate of tau 1.2e-03 (jet symplecticity defect 4.0e-11) above err_tol 0.001; second pass from 4 starting points: estimates 1e-03, 2e-02, 2e-01, 9e-02, disagreement of the two best 4.9e-03.

**chor462**: 67 not done.

- 56 with `rfi.labels` verdict not 'stable' in double precision (twist not attempted). Published slow angle of these rows: 7.20e-13 to 1.26e-02 turns. Rows: 048, 051, 052, 063, 064, 096, 097, 119, 154, 176, 197, 198, 207, 208, 216, 218, 219, 230, 231, 232, 233, 242, 243, 251, 252, 260, 299, 300, 303, 304, 318, 319, 322, 334, 348, 349, 358, 362, 363, 364, 369, 376, 381, 389, 391, 393, 410, 413, 417, 418, 419, 428, 431, 438, 449, 454.
- row 086 (T = 274.8, published angles 2.37e-03, 0.4274): error estimate of tau 1.2e-03 (jet symplecticity defect 4.0e-11) above err_tol 0.001; second pass from 4 starting points: estimates 1e-03, 2e-02, 2e-01, 9e-02, disagreement of the two best 4.9e-03.
- row 087 (T = 540.5, published angles 2.37e-03, 0.4274): error estimate of tau 1.7e-02 (jet symplecticity defect 1.7e-10) above err_tol 0.001; second pass from 4 starting points: estimates 2e-02, 2e-02, 7e-02, 4e-02, disagreement of the two best 2.4e-02.
- row 141 (T = 650.5, published angles 2.18e-02, 0.0811): error estimate of tau 1.3e-02 (jet symplecticity defect 1.5e-11) above err_tol 0.001; second pass from 4 starting points: estimates 3e-02, 8e-03, 1e-03, 1e-03, disagreement of the two best 3.3e-03.
- row 155 (T = 748.4, published angles 3.91e-03, 0.1631): error estimate of tau 3.5e-03 (jet symplecticity defect 1.1e-10) above err_tol 0.001; second pass from 4 starting points: estimates 3e-03, 5e-03, 1e-01, 2e-03, disagreement of the two best 6.3e-03.
- row 215 (T = 448.9, published angles 2.64e-04, 0.0763): error estimate of tau 9.4e-02 (jet symplecticity defect 1.1e-11) above err_tol 0.001; second pass from 4 starting points: estimates 2e-01, 3e+00, 2e-01, 2e+00, disagreement of the two best 2.6e-01.
- row 227 (T = 865.6, published angles 3.11e-03, 0.1009): error estimate of tau 2.0e-03 (jet symplecticity defect 1.6e-09) above err_tol 0.001; second pass from 4 starting points: estimates 6e-03, 1e-02, 1e-02, 3e-02, disagreement of the two best 1.2e-03.
- row 239 (T = 703.8, published angles 4.15e-03, 0.0248): error estimate of tau 1.4e-03 (jet symplecticity defect 2.3e-09) above err_tol 0.001; second pass from 4 starting points: estimates 1e-03, 5e-04, 8e-05, 5e-03, disagreement of the two best 1.0e-03.
- row 283 (T = 605.1, published angles 1.25e-03, 0.2137): error estimate of tau 3.5e-03 (jet symplecticity defect 3.6e-13) above err_tol 0.001; second pass from 4 starting points: estimates 9e-03, 1e-02, 6e-03, 1e-03, disagreement of the two best 3.1e-03.
- row 360 (T = 739.4, published angles 2.58e-02, 0.0321): error estimate of tau 1.7e-03 (jet symplecticity defect 1.1e-09) above err_tol 0.001; second pass from 4 starting points: estimates 1e-03, 5e-03, 1e-03, 8e-03, disagreement of the two best 5.6e-04.
- row 378 (T = 705.8, published angles 7.16e-03, 0.0800): error estimate of tau 3.3e-03 (jet symplecticity defect 1.0e-09) above err_tol 0.001; second pass from 4 starting points: estimates 9e-04, 5e-03, 9e-02, 5e-03, disagreement of the two best 5.1e-03.
- row 424 (T = 769.4, published angles 3.51e-03, 0.1878): error estimate of tau 1.1e-02 (jet symplecticity defect 2.6e-10) above err_tol 0.001; second pass from 4 starting points: estimates 3e-02, 2e-01, 8e-03, 3e-03, disagreement of the two best 5.6e-03.

### Distributions over orbits with status ok (percentiles: min, 5, 25, 50, 75, 95, max)

**|det tau_hat| (scale-free)**

| Subset | n | min | 5 | 25 | 50 | 75 | 95 | max |
|---|---|---|---|---|---|---|---|---|
| roadmap_case2 | 300 | 4.85 | 150 | 265 | 9.02e+03 | 1.43e+05 | 4.47e+06 | 3.39e+09 |
| fig8sat821 | 46 | 25.7 | 8.97e+07 | 3.94e+09 | 1.73e+11 | 2.31e+12 | 1.01e+15 | 6.61e+15 |
| chor462 | 83 | 25.7 | 1.1e+10 | 4.84e+11 | 6.92e+12 | 1e+14 | 3.29e+15 | 4.81e+16 |

**|det tau| (catalogue units)**

| Subset | n | min | 5 | 25 | 50 | 75 | 95 | max |
|---|---|---|---|---|---|---|---|---|
| roadmap_case2 | 300 | 0.000286 | 0.00725 | 0.027 | 0.982 | 9.36 | 333 | 3.55e+05 |
| fig8sat821 | 46 | 0.388 | 5.41e+03 | 1.17e+05 | 1.38e+06 | 1.41e+07 | 8.74e+09 | 5.56e+10 |
| chor462 | 83 | 0.388 | 1.58e+05 | 1.89e+06 | 9.91e+06 | 1.42e+08 | 2.77e+09 | 1.15e+11 |

**|smaller / larger eigenvalue of tau|**

| Subset | n | min | 5 | 25 | 50 | 75 | 95 | max |
|---|---|---|---|---|---|---|---|---|
| roadmap_case2 | 300 | 4.1e-06 | 3.3e-04 | 1.1e-03 | 3.5e-03 | 2.7e-02 | 4.5e-02 | 2.5e-01 |
| fig8sat821 | 46 | 3.1e-03 | 5.7e-03 | 5.1e-02 | 2.1e-01 | 4.1e-01 | 8.9e-01 | 1.0e+00 |
| chor462 | 83 | 4.0e-03 | 8.1e-03 | 5.2e-02 | 1.6e-01 | 2.7e-01 | 5.8e-01 | 9.3e-01 |

**omega_1 (turns)**

| Subset | n | min | 5 | 25 | 50 | 75 | 95 | max |
|---|---|---|---|---|---|---|---|---|
| roadmap_case2 | 300 | 0.0006 | 0.0059 | 0.0120 | 0.0169 | 0.0204 | 0.0240 | 0.0272 |
| fig8sat821 | 46 | 0.0002 | 0.0006 | 0.0029 | 0.0187 | 0.0652 | 0.2401 | 0.3289 |
| chor462 | 83 | 0.0008 | 0.0016 | 0.0168 | 0.0926 | 0.1850 | 0.2558 | 0.3436 |

**omega_2 (turns)**

| Subset | n | min | 5 | 25 | 50 | 75 | 95 | max |
|---|---|---|---|---|---|---|---|---|
| roadmap_case2 | 300 | 0.0986 | 0.1220 | 0.1962 | 0.2784 | 0.3738 | 0.4371 | 0.4821 |
| fig8sat821 | 46 | 0.0206 | 0.0385 | 0.0910 | 0.2127 | 0.2722 | 0.4028 | 0.4880 |
| chor462 | 83 | 0.0112 | 0.0449 | 0.1926 | 0.2722 | 0.3847 | 0.4921 | 0.4974 |

**distance to nearest resonance of order <= 4**

| Subset | n | min | 5 | 25 | 50 | 75 | 95 | max |
|---|---|---|---|---|---|---|---|---|
| roadmap_case2 | 300 | 0.0006 | 0.0046 | 0.0107 | 0.0159 | 0.0199 | 0.0238 | 0.0272 |
| fig8sat821 | 46 | 0.0002 | 0.0003 | 0.0023 | 0.0045 | 0.0225 | 0.0398 | 0.0486 |
| chor462 | 83 | 0.0001 | 0.0013 | 0.0047 | 0.0096 | 0.0291 | 0.0410 | 0.0626 |

**distance to nearest resonance of order <= 8**

| Subset | n | min | 5 | 25 | 50 | 75 | 95 | max |
|---|---|---|---|---|---|---|---|---|
| roadmap_case2 | 300 | 0.00000 | 0.00088 | 0.00341 | 0.00761 | 0.01234 | 0.01869 | 0.02220 |
| fig8sat821 | 46 | 0.00004 | 0.00022 | 0.00180 | 0.00301 | 0.00626 | 0.01908 | 0.01995 |
| chor462 | 83 | 0.00001 | 0.00018 | 0.00205 | 0.00463 | 0.00799 | 0.01480 | 0.01995 |

**internal relative error estimate of tau**

| Subset | n | min | 5 | 25 | 50 | 75 | 95 | max |
|---|---|---|---|---|---|---|---|---|
| roadmap_case2 | 300 | 2.5e-13 | 6.5e-13 | 1.2e-12 | 1.9e-12 | 3.0e-12 | 7.9e-12 | 1.9e-10 |
| fig8sat821 | 46 | 6.9e-13 | 2.4e-09 | 1.2e-07 | 4.3e-06 | 2.4e-05 | 5.4e-04 | 7.5e-04 |
| chor462 | 83 | 6.9e-13 | 2.3e-08 | 1.8e-06 | 1.3e-05 | 1.1e-04 | 4.9e-04 | 8.5e-04 |

**largest relative symplecticity defect of the jet**

| Subset | n | min | 5 | 25 | 50 | 75 | 95 | max |
|---|---|---|---|---|---|---|---|---|
| roadmap_case2 | 300 | 1.0e-13 | 2.5e-13 | 5.2e-13 | 1.4e-12 | 4.0e-12 | 1.2e-11 | 2.6e-11 |
| fig8sat821 | 46 | 8.0e-15 | 4.4e-14 | 2.5e-12 | 8.3e-12 | 7.4e-11 | 9.0e-10 | 1.9e-09 |
| chor462 | 83 | 1.6e-13 | 8.7e-13 | 5.5e-12 | 3.2e-11 | 1.6e-10 | 3.3e-09 | 2.1e-08 |

**S0 margin**

| Subset | n | min | 5 | 25 | 50 | 75 | 95 | max |
|---|---|---|---|---|---|---|---|---|
| roadmap_case2 | 300 | 1.38e-05 | 1.37e-03 | 5.69e-03 | 1.13e-02 | 1.64e-02 | 2.27e-02 | 2.92e-02 |
| fig8sat821 | 46 | 1.94e-06 | 1.30e-05 | 3.38e-04 | 1.38e-02 | 1.11e-01 | 6.51e-01 | 9.13e-01 |
| chor462 | 83 | 2.78e-05 | 9.89e-05 | 3.62e-03 | 1.53e-01 | 5.02e-01 | 1.03e+00 | 1.16e+00 |

**S1**

| Subset | n | min | 5 | 25 | 50 | 75 | 95 | max |
|---|---|---|---|---|---|---|---|---|
| roadmap_case2 | 300 | 5.02e-05 | 5.60e-03 | 1.19e-02 | 1.68e-02 | 2.04e-02 | 2.40e-02 | 2.72e-02 |
| fig8sat821 | 46 | 2.22e-04 | 5.55e-04 | 2.31e-03 | 1.71e-02 | 4.78e-02 | 1.51e-01 | 2.65e-01 |
| chor462 | 83 | 3.15e-04 | 1.28e-03 | 1.15e-02 | 4.07e-02 | 8.64e-02 | 1.59e-01 | 2.56e-01 |

**S2**

| Subset | n | min | 5 | 25 | 50 | 75 | 95 | max |
|---|---|---|---|---|---|---|---|---|
| roadmap_case2 | 300 | 1.58e-08 | 1.97e-06 | 1.20e-05 | 3.11e-05 | 2.61e-04 | 3.00e-04 | 3.02e-04 |
| fig8sat821 | 46 | 3.77e-12 | 1.77e-11 | 1.31e-09 | 1.38e-08 | 1.30e-07 | 9.48e-07 | 1.73e-04 |
| chor462 | 83 | 2.86e-12 | 3.35e-11 | 4.35e-10 | 1.56e-09 | 6.09e-09 | 2.32e-07 | 1.73e-04 |

**S3**

| Subset | n | min | 5 | 25 | 50 | 75 | 95 | max |
|---|---|---|---|---|---|---|---|---|
| roadmap_case2 | 300 | 6.13e-09 | 1.53e-06 | 9.51e-06 | 2.53e-05 | 5.80e-05 | 9.39e-05 | 1.07e-04 |
| fig8sat821 | 46 | 6.00e-17 | 2.37e-14 | 4.78e-11 | 2.52e-09 | 2.83e-08 | 2.37e-06 | 1.09e-03 |
| chor462 | 83 | 3.43e-14 | 5.30e-13 | 2.78e-11 | 6.99e-10 | 1.66e-08 | 7.67e-07 | 1.09e-03 |

**S4**

| Subset | n | min | 5 | 25 | 50 | 75 | 95 | max |
|---|---|---|---|---|---|---|---|---|
| roadmap_case2 | 300 | 6.13e-09 | 1.14e-06 | 6.77e-06 | 2.28e-05 | 5.70e-05 | 9.39e-05 | 1.07e-04 |
| fig8sat821 | 46 | 6.00e-17 | 2.37e-14 | 3.27e-11 | 1.36e-09 | 1.94e-08 | 3.71e-07 | 1.73e-04 |
| chor462 | 83 | 3.43e-14 | 5.30e-13 | 2.59e-11 | 2.32e-10 | 2.03e-09 | 1.47e-07 | 1.73e-04 |

**Smallest resonance distance by order (median over orbits with status ok; in brackets the minimum)**

| Subset | order 1 | order 2 | order 3 | order 4 | order 5 | order 6 | order 7 | order 8 |
|---|---|---|---|---|---|---|---|---|
| roadmap_case2 | 0.0169 [5.9e-04] | 0.0338 [1.2e-03] | 0.0477 [1.8e-03] | 0.0568 [2.4e-03] | 0.0516 [2.2e-04] | 0.0399 [2.3e-04] | 0.0301 [1.0e-06] | 0.0228 [3.5e-04] |
| fig8sat821 | 0.0187 [2.2e-04] | 0.0340 [4.4e-04] | 0.0129 [2.2e-04] | 0.0155 [7.9e-04] | 0.0234 [1.1e-03] | 0.0189 [2.3e-04] | 0.0152 [4.0e-05] | 0.0174 [6.9e-04] |
| chor462 | 0.0926 [8.4e-04] | 0.0814 [1.7e-03] | 0.0309 [1.1e-04] | 0.0250 [1.7e-03] | 0.0252 [1.3e-05] | 0.0234 [1.5e-04] | 0.0254 [1.4e-04] | 0.0184 [4.2e-05] |

### Signs and nearest resonances (orbits with status ok)

| Subset | det tau > 0 | det tau < 0 | inertia of tau | Krein signs (sigma_1, sigma_2) | nearest relation of order <= 4 (count) | order of the nearest relation up to order 8 |
|---|---|---|---|---|---|---|
| roadmap_case2 | 102 | 198 | 1+ 1-: 198; 2+ 0-: 102 | (-1, -1): 300 | 1 w1 + 0 w2 = 0: 278; 1 w1 + -3 w2 = -1: 7; 0 w1 + 3 w2 = 1: 6; 0 w1 + 4 w2 = 1: 5; 1 w1 + 3 w2 = 1: 4 | order 1: 116; order 8: 76; order 7: 46; order 5: 28; order 6: 24; order 4: 6; order 3: 4 |
| fig8sat821 | 6 | 40 | 1+ 1-: 40; 2+ 0-: 4; 0+ 2-: 2 | (-1, +1): 29; (-1, -1): 12; (+1, -1): 5 | 1 w1 + 0 w2 = 0: 21; 2 w1 + -1 w2 = 0: 12; 3 w1 + -1 w2 = 0: 5; 1 w1 + 3 w2 = 1: 2; 1 w1 + -1 w2 = 0: 2 | order 1: 16; order 8: 6; order 3: 6; order 7: 6; order 4: 6; order 5: 4; order 6: 2 |
| chor462 | 9 | 74 | 1+ 1-: 74; 0+ 2-: 3; 2+ 0-: 6 | (-1, +1): 44; (-1, -1): 33; (+1, -1): 4; (+1, +1): 2 | 1 w1 + 0 w2 = 0: 23; 2 w1 + -1 w2 = 0: 17; 1 w1 + 3 w2 = 1: 8; 3 w1 + -1 w2 = 0: 7; 0 w1 + 2 w2 = 1: 5 | order 8: 14; order 5: 13; order 1: 12; order 7: 10; order 4: 10; order 6: 10; order 3: 10; order 2: 4 |

### Near-degenerate twist

| Subset | status ok | cond_inv < 1e-3 | |det tau| within 10 x its error estimate | smallest cond_inv |
|---|---|---|---|---|
| roadmap_case2 | 300 | 68 | 0 | 4.1e-06 |
| fig8sat821 | 46 | 0 | 0 | 3.1e-03 |
| chor462 | 83 | 0 | 3 | 4.0e-03 |

chor462 row 104: det tau = -7.867e+05 with error estimate 1.5e+05 (cond_inv 8.9e-03, relative error of tau 8.3e-04): the sign of the determinant is not well established at this precision.

chor462 row 105: det tau = -7.485e+05 with error estimate 1.0e+05 (cond_inv 8.9e-03, relative error of tau 6.1e-04): the sign of the determinant is not well established at this precision.

chor462 row 407: det tau = -6.715e+07 with error estimate 8.3e+06 (cond_inv 8.0e-03, relative error of tau 4.9e-04): the sign of the determinant is not well established at this precision.

### Accuracy checks

| Subset | check | n | Krein signs equal | relative difference of tau_hat: median | max | true / internal estimate: median | max |
|---|---|---|---|---|---|---|---|
| fig8sat821 | two catalogue rows of one orbit, thresholds off | 12 | 12 | 4.8e-06 | 8.6e-02 | 0.6 | 9.1 |
| fig8sat821 | the same, both rows status ok | 11 | 11 | 3.7e-06 | 2.3e-03 | 0.7 | 4.5 |
| chor462 | two catalogue rows of one orbit, thresholds off | 25 | 25 | 1.2e-05 | 5.0e-02 | 0.6 | 8.6 |
| chor462 | the same, both rows status ok | 21 | 21 | 9.6e-06 | 3.5e-03 | 0.5 | 8.6 |
| roadmap_case2 | starting point moved by 0.37 T (status ok) | 300 | 300 | 2.4e-12 | 3.7e-09 | 0.6 | 60.8 |
| fig8sat821 | starting point moved by 0.37 T (status ok) | 10 | 10 | 7.4e-07 | 7.0e-06 | 0.8 | 3.8 |
| chor462 | starting point moved by 0.37 T (status ok) | 3 | 3 | 5.6e-11 | 1.1e-09 | 0.4 | 1.2 |

fig8sat821: |omega - published angle| over 46 orbits with status ok: median 3.6e-11, max 1.0e-08.

chor462: |omega - published angle| over 83 orbits with status ok: median 1.9e-10, max 1.6e-06.

**Raw internal error estimate of tau against the distance to the nearest resonance of order <= 4 (thresholds off)**

| Subset | distance range | n | periods | median estimate | max estimate |
|---|---|---|---|---|---|
| roadmap_case2 | 0.0003 to 0.001 | 1 | 9 to 9 | 1.9e-10 | 1.9e-10 |
| roadmap_case2 | 0.001 to 0.003 | 4 | 4 to 11 | 6.1e-12 | 1.5e-11 |
| roadmap_case2 | 0.003 to 0.01 | 60 | 2 to 10 | 1.8e-12 | 3.8e-11 |
| roadmap_case2 | 0.01 to 1 | 235 | 2 to 7 | 2.0e-12 | 1.7e-11 |
| fig8sat821 | 0.0001 to 0.0003 | 6 | 149 to 281 | 2.2e-03 | 9.6e-02 |
| fig8sat821 | 0.0003 to 0.001 | 5 | 167 to 283 | 3.5e-04 | 1.3e-02 |
| fig8sat821 | 0.001 to 0.003 | 10 | 90 to 292 | 3.0e-05 | 4.0e-02 |
| fig8sat821 | 0.003 to 0.01 | 15 | 6 to 297 | 2.5e-06 | 1.2e-02 |
| fig8sat821 | 0.01 to 1 | 17 | 35 to 277 | 3.1e-07 | 2.0e-05 |
| chor462 | 0.0001 to 0.0003 | 2 | 449 to 767 | 4.7e-02 | 9.4e-02 |
| chor462 | 0.0003 to 0.001 | 3 | 243 to 896 | 3.2e-03 | 1.1e-02 |
| chor462 | 0.001 to 0.003 | 12 | 275 to 876 | 7.3e-04 | 1.7e-02 |
| chor462 | 0.003 to 0.01 | 36 | 6 to 886 | 2.5e-05 | 1.1e-02 |
| chor462 | 0.01 to 1 | 41 | 35 to 881 | 1.1e-05 | 1.3e-02 |

### det tau along two lines of the roadmap_case2 mass grid

**m1 = 11.4, m2 = 2.4 ... 4.0**

| m1 | m2 | verdict | omega_1 | omega_2 | det tau_hat | smaller eigenvalue of tau_hat | larger eigenvalue | cond_inv | distance to resonance of order <= 3 |
|---|---|---|---|---|---|---|---|---|---|
| 11.4 | 2.4 | stable | 0.00775 | 0.24923 | +4.4450e+03 | +1.5467 | +2873.8 | 5.4e-04 | 0.0078 |
| 11.4 | 2.5 | stable | 0.00801 | 0.25154 | +4.1409e+03 | +1.4586 | +2838.9 | 5.1e-04 | 0.0080 |
| 11.4 | 2.6 | stable | 0.00827 | 0.25376 | +3.7863e+03 | +1.3499 | +2804.8 | 4.8e-04 | 0.0083 |
| 11.4 | 2.7 | stable | 0.00853 | 0.25592 | +3.3835e+03 | +1.2208 | +2771.6 | 4.4e-04 | 0.0085 |
| 11.4 | 2.8 | stable | 0.00878 | 0.25801 | +2.9346e+03 | +1.0713 | +2739.3 | 3.9e-04 | 0.0088 |
| 11.4 | 2.9 | stable | 0.00902 | 0.26003 | +2.4414e+03 | +0.9015 | +2708.1 | 3.3e-04 | 0.0090 |
| 11.4 | 3.0 | stable | 0.00927 | 0.26200 | +1.9056e+03 | +0.7116 | +2677.9 | 2.7e-04 | 0.0093 |
| 11.4 | 3.1 | stable | 0.00951 | 0.26390 | +1.3289e+03 | +0.5017 | +2648.8 | 1.9e-04 | 0.0095 |
| 11.4 | 3.2 | stable | 0.00975 | 0.26574 | +7.1266e+02 | +0.2720 | +2620.5 | 1.0e-04 | 0.0097 |
| 11.4 | 3.3 | stable | 0.00998 | 0.26753 | +5.8435e+01 | +0.0225 | +2593.2 | 8.7e-06 | 0.0100 |
| 11.4 | 3.4 | stable | 0.01021 | 0.26927 | -6.3232e+02 | -0.2464 | +2566.7 | 9.6e-05 | 0.0102 |
| 11.4 | 3.5 | stable | 0.01044 | 0.27096 | -1.3581e+03 | -0.5345 | +2540.9 | 2.1e-04 | 0.0104 |
| 11.4 | 3.6 | stable | 0.01066 | 0.27260 | -2.1174e+03 | -0.8416 | +2515.9 | 3.3e-04 | 0.0107 |
| 11.4 | 3.7 | stable | 0.01088 | 0.27420 | -2.9087e+03 | -1.1674 | +2491.5 | 4.7e-04 | 0.0109 |
| 11.4 | 3.8 | stable | 0.01110 | 0.27575 | -3.7302e+03 | -1.5116 | +2467.7 | 6.1e-04 | 0.0111 |
| 11.4 | 3.9 | stable | 0.01131 | 0.27725 | -4.5804e+03 | -1.8739 | +2444.4 | 7.7e-04 | 0.0113 |
| 11.4 | 4.0 | stable | 0.01152 | 0.27872 | -5.4574e+03 | -2.2537 | +2421.5 | 9.3e-04 | 0.0115 |

Sign change between 11.4000_3.3000 and 11.4000_3.4000; linear interpolation puts det tau = 0 at 3.308.

**m2 = 1.5, m1 = 10.0 ... 11.2**

| m1 | m2 | verdict | omega_1 | omega_2 | det tau_hat | smaller eigenvalue of tau_hat | larger eigenvalue | cond_inv | distance to resonance of order <= 3 |
|---|---|---|---|---|---|---|---|---|---|
| 10.0 | 1.5 | unstable | - | - | - | - | - | - | - |
| 10.1 | 1.5 | unstable | - | - | - | - | - | - | - |
| 10.2 | 1.5 | unstable | - | - | - | - | - | - | - |
| 10.3 | 1.5 | stable | 0.00154 | 0.24412 | -3.7890e+06 | -75.3614 | +50278.1 | 1.5e-03 | 0.0015 |
| 10.4 | 1.5 | stable | 0.00232 | 0.24216 | -1.3674e+05 | -6.4290 | +21268.9 | 3.0e-04 | 0.0023 |
| 10.5 | 1.5 | stable | 0.00288 | 0.24024 | +4.6914e+03 | +0.3484 | +13466.7 | 2.6e-05 | 0.0029 |
| 10.6 | 1.5 | stable | 0.00332 | 0.23834 | +1.7241e+04 | +1.7515 | +9843.5 | 1.8e-04 | 0.0033 |
| 10.7 | 1.5 | stable | 0.00369 | 0.23647 | +1.5929e+04 | +2.0548 | +7752.2 | 2.7e-04 | 0.0037 |
| 10.8 | 1.5 | stable | 0.00401 | 0.23463 | +1.3124e+04 | +2.0534 | +6391.5 | 3.2e-04 | 0.0040 |
| 10.9 | 1.5 | stable | 0.00430 | 0.23281 | +1.0651e+04 | +1.9593 | +5435.9 | 3.6e-04 | 0.0043 |
| 11.0 | 1.5 | stable | 0.00455 | 0.23102 | +8.7031e+03 | +1.8407 | +4728.3 | 3.9e-04 | 0.0045 |
| 11.1 | 1.5 | stable | 0.00478 | 0.22925 | +7.2008e+03 | +1.7213 | +4183.4 | 4.1e-04 | 0.0048 |
| 11.2 | 1.5 | stable | 0.00498 | 0.22750 | +6.0375e+03 | +1.6095 | +3751.1 | 4.3e-04 | 0.0050 |

Sign change between 10.4000_1.5000 and 10.5000_1.5000; linear interpolation puts det tau = 0 at 10.497.

## Part 4: graded scores proposed for H-graded

All are computed by `rfi.normal_form.scores(result)` from one orbit's data alone; all are
oriented so that larger means a larger predicted regular region; `table_<subset>.csv` holds
their values. Notation: omega = (omega_1, omega_2) in turns; delta_k = dist(k.omega, Z);
|k| = |k1| + |k2|; tau the twist matrix; sigma the Krein signs; U = T |H| the action unit.

| Score | Exact formula | Reads |
|---|---|---|
| S0 margin (baseline) | min(2 - \|rho_1\|, 2 - \|rho_2\|, sqrt(disc)), rho_j = 2 cos(2 pi omega_j), disc = (rho_1 - rho_2)^2: the margin of `rfi.labels` | linear |
| S1 order-weighted resonance distance (baseline "distance without strength") | min over 0 < \|k\| <= q of \|k\|^nu delta_k, with q = 8, nu = 2 | linear |
| S2 twist reach | (1/U) min over 0 < \|k\| <= q_t, j = 1, 2 of \|d_k / (tau k)_j\|, restricted to sigma_j d_k / (tau k)_j >= 0, with d_k = k0 - k.omega (k0 the integer nearest to k.omega) and q_t = 4. It is the smallest single-mode action I_j at which k.(omega + tau I) is an integer | linear + twist |
| S3 normal-form radius | (2 pi / U) min(1 / h2^2, 1 / h3); h2 = largest modulus of a coefficient of the quadratic normalising map H2 (monomial coefficient divided by its divisor), h3 = the same for the non-resonant cubic terms of R | 3-jet: strength and distance of every resonance of order <= 4 |
| S4 combined | min(S2, S3) | all |
| S5 twist conditioning | \|smaller eigenvalue of tau\| / \|larger eigenvalue of tau\| | twist |

The numbers q = 8, nu = 2, q_t = 4 are free choices. They should be written into PROTOCOL
section 7 before any comparison with measured regular shares, and variants (q_t = 2, 6, 8;
nu = 1, 3) registered as separate rows of the registry rather than tuned afterwards.

**What each predicts.**

- S0: the regular region grows with the distance of the multipliers from +-1 and from each
  other. It cannot tell a weak resonance from a strong one, and it sees only orders 1 and 2.
- S1: the same, with resonances up to order 8, each discounted by a power of its order. No
  strength, no twist: it is the baseline "distance to resonance without strength" of PROTOCOL
  section 6.
- S2: the regular region ends, along mode j*, near the action A2 = S2 * U, that is at the
  normal-mode amplitude |z_j*| = sqrt(A2 / 2 pi), where the twist has detuned the rotation
  vector onto a resonance of order <= 4. Calibration point (read in notes/03, section 5.3,
  computed there): for the figure-eight this gives |z_1| = 0.0150 against bounding unstable
  orbits found at 0.0123, ratio 0.82. Computed here for the same orbit: S2 * U = 0.0014071
  (k = (1, 0)), the same number.
- S3: the regular region ends where the transformation to normal form stops being near the
  identity: amplitude min(1 / h2, 1 / sqrt(h3)). It is "distance divided by strength" for each
  resonance of order <= 4 (candidate C3 of the charter in normal-form quantities). For the
  figure-eight it gives 0.0376 (computed here: h2 = 26.6 from the terms with k = (3, 0)),
  three times the true 0.0123: on this one orbit S2 is the closer estimate.
- S4: the smaller of the two radii.
- S5: where the twist is nearly degenerate the KAM smallness condition is harder to meet (it
  involves 1 / ||tau^-1||, notes/03 section 3 step 9), so at a fixed small radius the regular
  share should be lower, or the regular region should be elongated along the weak direction.
  S5 is a secondary score: the theorem does not order orbits by det tau.

The radii of S2 and S3 are predictions in absolute units, not only rankings. This is what makes
them falsifiable beyond a rank correlation.

**How to test against measured regular shares** (the O3 tool of another agent; not built here).

1. Sampling. Neighbours on the orbit's level (H0, L0) at x = slice point with coordinates
   s = 2 Re(z_1 v_1 + z_2 v_2), |z|-radius rho, using `mode_vectors_inertial` (first order) or
   `Frame.slice_point` (exact level). Then the unsigned action of mode j is |z_j|^2 and the
   scale-free radius is 2 pi rho^2 / U. A distance in another norm cannot be compared with S2
   or S3 without this conversion.
2. Outcome per orbit: the radius rho_50 at which the regular share falls to 1/2 (whole curve
   kept), converted to A_50 = 2 pi rho_50^2 / U; separately along mode 1 only, mode 2 only, and
   mixed.
3. Ranking test (H-graded as written): Spearman correlation of each score with A_50 across
   orbits, intervals by resampling whole families, stratified by S0 as PROTOCOL section 3
   requires. H-graded holds for a score if its correlation exceeds that of S0 and of S1 by a
   margin fixed in advance.
4. Calibration test (stronger): regress log A_50 on log S2 (or S3, S4). The scores predict
   slope 1 and an intercept near 0 (the figure-eight gives 2 log10(0.82) = -0.17). A slope far
   from 1 falsifies the mechanism even if the ranking is good.
5. Direction test: S2 names the mode j* and the resonance k that should bound the region. The
   measured boundary should be closest along that mode, and the bounding unstable periodic
   orbits should have the period multiple and winding that k states.
6. Controls: orbits with status `near_resonance` or `ill_conditioned` have no S2..S5 and must be
   reported as such, not dropped; the figure-eight companions of notes/03 section 5.3 as a known
   boundary.

## Limits and things not verified

- Double precision only. Orbits whose slow stability angle is below about 2e-4 turns are not
  decided by `rfi.labels` at rung 0 and were not attempted; a multiprecision version (heyoka
  `real`, the same tensors in `mpmath` or `python-flint`) is the next step for them and was not
  written. The order-3 jet at 113 bits is expected to cost about 200 times the double run
  (LOGBOOK entry 1 timing for order 1), not measured here.
- The internal error estimate underestimated the true error by up to a factor 9 on catalogue
  twin rows (37 pairs, two subsets of one source); `err_tol` allows for that factor.
- The conditioning depends on the starting point on the orbit. `analyse_multi` tries four fixed
  starting points; it does not search for the best one, and it was applied only to the 30
  orbits that the single run reported as ill-conditioned.
- The multiprecision rungs of `rfi.labels` were not run. 85 flagged rows are "undecided" at
  rung 0 and were not attempted, including 11 whose angles are not tiny.
- The first-pass verdicts were produced by two versions of the shared labeller (see "How to
  run"); the final tables use one version, recomputed afterwards.
- Planar perturbations only. For a planar orbit in space there is a third (vertical) frequency
  and a 3 x 3 twist matrix (notes/03 section 2.2); not implemented. Spatial orbits are not
  handled. Relative equilibria (Lagrange, Euler circular orbits) are rejected by construction.
- The classification of resonances into "single", "definite", "indefinite" (a resonance
  k conserves k2 I1 - k1 I2, sign-definite in the unsigned actions when k1 k2 sigma1 sigma2 < 0)
  is derived here and was not checked against a source.
- S2 and S3 are heuristics with one calibration point (the figure-eight). No measured regular
  share was used anywhere in this experiment.
- The published numbers were taken from notes/03, not from the papers. The sign of d12 at
  M = 0.0048828125 and one multiplier digit differ from the quotation, as stated in V1.
- Kapela-Simo, Chen et al. and the other sources named in notes/03 were not re-read; the Henon
  closed form is recalled.
- Lock-box subsets were not loaded. Only `rfi.catalog.load` was used, for `benchmarks` (not
  needed in the end), `hristov/fig8sat821`, `hristov/chor462` and `liliao_large/roadmap_case2`.
