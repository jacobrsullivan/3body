# Experiment 011: labeller B (independent second labeller) and its comparison with labeller A

Written 24 December 2026 by the agent that owns `src/rfi_b/`, `experiments/011_labeller_b/`
and `results/011_labeller_b/`. Units: G = 1. Planar orbits only.

Wording used below: "stable" and "unstable" as verdicts always mean *linearly stable* /
*linearly unstable for perturbations in the plane*, in the sense of `PROTOCOL.md` section 2
(outcome O1). Nothing here is a statement about long-time behaviour.

## 1. Purpose

`PROTOCOL.md` section 3.4 requires two independent implementations of the linear-stability
label. Labeller A (`src/rfi/`) uses heyoka's Taylor integrator and obtains the stability indices
from traces of powers of the monodromy matrix after subtracting the multipliers that symmetries
force. Labeller B, written here, uses a different integrator and removes the symmetry-forced
directions by explicit reduction. This experiment builds B, checks it against closed forms,
literature values and published 30-digit stability angles, and compares it with A.

**Independence.** I did not read `src/rfi/stability.py`, `labels.py`, `hill.py`,
`dynamics.py` or `data/benchmarks/flow.py`. `src/rfi_b/` imports nothing from `src/rfi`; the
scripts here import only `rfi.catalog` (to load records) and `rfi.jobs` (to run batches). heyoka
is not imported by `rfi_b` (loading the `benchmarks` source through `rfi.catalog` executes that
source's own generator module; that is the catalogue's code, not the labeller's). What I know of
A comes from `PROTOCOL.md`, `LOGBOOK.md` and A's **output files**; one property of A's margin
formula was inferred from those outputs (section 6.3). Late in the work I also read two output
files and one log line of the audit task (section 6.6).

## 2. How to run

All commands from the investigation root, with `.env/bin/python`. At most 4 worker processes
(`rfi.jobs.run`, single-threaded linear algebra). No random numbers are used except the two
fixed-seed samples (seeds 20261224 and 20261225 in `make_samples.py`).

| step | command | time measured here (4 workers, machine heavily loaded by other jobs) |
|---|---|---|
| samples | `experiments/011_labeller_b/make_samples.py` | 3 s |
| benchmarks | `experiments/011_labeller_b/run_labels.py bench` | 2 s |
| roadmap_case2 sample (2,000) | `... run_labels.py case2` | 105 s |
| roadmap_case1 sample (500) | `... run_labels.py case1` | 14 s |
| Sofia, double precision | `... run_labels.py fig8sat821 0` ; `... run_labels.py chor462 0` | 876 s ; 1,458 s |
| Sofia, multiprecision ladder for records undecided in double precision | `... run_labels.py fig8sat821 mp 1000 2400` ; `... run_labels.py chor462 mp 600 2400` (arguments: largest period, seconds allowed per record) | 3,276 s ; 2,577 s |
| forced multiprecision for named records (ids in section 6.6) | `... run_labels.py chor462 ids ID,ID,...` ; `... run_labels.py fig8sat821 ids ID,ID` | 319 s ; 63 s |
| internal checks | `... checks.py` | about 6 min, one process |
| audit against published angles | `... audit_angles.py 6` | 336 s |
| multiprecision confirmation near the boundary | `... mp_confirm_case2.py 40` | 22 s |
| Krein-signature diagnostic | `... krein_check.py` | 10 s |
| tables | `... compare.py` | 15 s |

Every batch is resumable (records already in the output file are skipped). To regenerate from
scratch delete `results/011_labeller_b/*.jsonl` first. `dev/` holds four small development
checks that only print.

## 3. Definitions used by labeller B (exact)

### 3.1 Coordinates

Jacobi coordinates remove the centre of mass exactly (`src/rfi_b/jacobi.py`):

    Q1 = q2 - q1,   Q2 = q3 - (m1 q1 + m2 q2)/(m1 + m2),   P_a = mu_a dQ_a/dt,
    mu1 = m1 m2/(m1 + m2),   mu2 = m3 (m1 + m2)/(m1 + m2 + m3),
    H = |P1|^2/(2 mu1) + |P2|^2/(2 mu2) - m1 m2/|Q1| - m1 m3/|Q2 + al Q1| - m2 m3/|Q2 - be Q1|,
    al = m2/(m1 + m2),  be = m1/(m1 + m2).

The state z = (Q1, Q2, P1, P2) has 8 components and is canonical, with symplectic form
w(x, y) = x^T J y, J = [[0, I], [-I, 0]]. The four multipliers forced by the centre of mass
(exp(+-i theta) for an orbit that closes after a rotation by theta) never appear.

### 3.2 Monodromy matrix

The equations of motion and the first-order variational equations dPhi/dt = J Hess(H) Phi are
written by hand (`dp853.py`, `taylor_fp.py`). For an orbit with z(T) = R(theta) z(0), where
R(theta) rotates each of the four 2-vectors counter-clockwise,

    M8 = R(-theta) Phi(T)        (8 x 8, symplectic).

### 3.3 Reduction to the 4 x 4 map (`reduce.py`)

M8 fixes u1 = X_H(z0) (shift along the orbit) and u2 = X_L(z0) (rotation of the system), and
it preserves W = ker dH(z0) ∩ ker dL(z0), a 6-dimensional subspace containing u1 and u2. The
reduced map M4 is the map induced on the 4-dimensional symplectic quotient W / span(u1, u2).

*Generic branch ("flag").* Because w(u1, u2) = {H, L} = 0, u2 is orthogonal to J u1.
Orthonormalise (u1, u2) to (a1, a2); {a1, a2, J a1, J a2} is orthonormal and spans a J-invariant
4-space whose orthogonal complement C is also J-invariant. Choose n1, n2 in C (projected
coordinate vectors of largest norm, re-orthogonalised twice) so that {n1, n2, J n1, J n2} is
orthonormal, and set G = [n1, n2, -J n1, -J n2]. Then G^T J G = J4 and

    M4 = -J4 G^T J M8 G .

No eigenvalue or eigenvector is computed and nothing is subtracted from a trace.

*Relative equilibria ("homographic" branch).* For circular Lagrange and Euler orbits u1 and u2
are parallel and the construction above is undefined (the code switches when the sine of the
angle between them is below 1e-6). The starting state is then a central configuration in rigid
rotation, the 4-space Hs = span{(Q, 0), (jQ, 0), (0, P), (0, jP)} (j = quarter turn) of
homographic motions is invariant and symplectic, and M4 is M8 restricted to the w-orthogonal
complement of Hs, with a symplectic basis from a symplectic Gram-Schmidt step. For every
homographic orbit (also elliptic ones) both branches are computed and compared.

### 3.4 Stability indices

    A = tr M4,   B = (A^2 - tr M4^2)/2,   D = A^2 - 4B + 8,
    rho_1, rho_2 = roots of rho^2 - A rho + (B - 2) = 0     (rho = lambda + 1/lambda),

computed as rho_big = (A + sign(A) sqrt(D))/2, rho_small = (B - 2)/rho_big when D >= 0, and
A/2 +- i sqrt(-D)/2 when D < 0. D = (rho_1 - rho_2)^2.

### 3.5 Signed margin (the exact formula B uses)

    margin_B = min( 2 - |rho_1| ,  2 - |rho_2| ,  D/4 )

with |rho| the modulus when the indices are complex. The first two terms are positive exactly
when the (real) index lies in (-2, 2); D/4 = ((rho_1 - rho_2)/2)^2 is negative exactly when the
pairs form a complex quadruplet. `PROTOCOL.md` says "the scaled discriminant slack" without
fixing the scale; D/4 is my choice (it is a polynomial in A and B, so it crosses zero linearly in
a parameter, like the other two terms). The output keeps `s1`, `s2`, `sD`, `D` and `active_term`
separately, so any other scaling can be recomputed without re-integration. **Labeller A's
outputs follow a different scaling, sign(D) sqrt|D|; see section 6.3.**

### 3.6 Precision ladder, error estimate, verdict (`labeller.py`)

| rung | integrator | run a (looser) | run b (tighter) |
|---|---|---|---|
| 0 | SciPy `DOP853`, double precision | rtol 1e-12, atol 1e-14 | rtol 3e-14, atol 1e-15 |
| 1 | fixed-point Taylor (`taylor_fp.py`) | p = 128 + 2L bits, tol 1e-18 x 2^-L | p = 160 + 2L, tol 1e-24 x 2^-L |
| 2 | same | 192 + 2L, 1e-32 x 2^-L | 224 + 2L, 1e-38 x 2^-L |
| 3 | same | 320 + 2L, 1e-56 x 2^-L | 352 + 2L, 1e-64 x 2^-L |

L = ceil(log2 max|Phi|) found so far (p rounded up to a multiple of 32). The multiprecision
integrator works on exact rational inputs: the 150 to 180 digit decimal strings of the Sofia
records, or the exact binary value of the catalogue's doubles otherwise.

    margin      = margin(b)
    margin_err  = max( |margin(a) - margin(b)|,          "tolerance_spread"
                       |margin(b) - margin'(b)|,         "recip_margin_spread": c3 used instead of c1
                       |margin(b) - margin_ts(b)|,       "reduction_spread": see below
                       roundoff_floor(b) )               16 eps max(1, |M4|)   (squared if |A| > 4)
    followed    = closure(b) <= 1e-6
    verdict     = stable     if followed and margin >  10 margin_err
                  unstable   if followed and margin < -10 margin_err
                  undecided  otherwise

`margin_ts` is the margin from the same M8 *without* reduction: A = tr M8 - 4,
B = (A^2 - (tr M8^2 - 4))/2 (four unit multipliers subtracted from the power sums). For an
exactly closed orbit in exact arithmetic the last three error terms vanish; they measure how
much the answer depends on the treatment of a catalogue state that does not close exactly. The
factor k = 10 and the closure gate 1e-6 are my choices (`PROTOCOL.md` section 7 is still TBD).
The ladder climbs while the verdict is undecided, up to a maximum rung and a time budget per
record; from rung 2 on it also stops when a rung did not shrink margin_err tenfold.

The reduction-spread term was added after the first comparison with A (section 6.2 explains
why). It changed no verdict on the benchmarks or on the two roadmap samples. The rung-2 and
rung-3 settings were lowered once (from 256/288 and 448/480 bits) before any multiprecision
label was produced, to fit the computing time.

### 3.7 Invariant checks stored for every run

| field | meaning | zero when |
|---|---|---|
| `closure_cart` | max abs difference of R(-theta) x(T) and x(0) over positions and velocities (centre-of-mass frame) | the catalogue state is exactly periodic |
| `sympl4` | max abs entry of M4^T J4 M4 - J4 | orbit closed and arithmetic exact |
| `recip_c3`, `recip_det` | reciprocity of the characteristic polynomial x^4 + c1 x^3 + c2 x^2 + c3 x + c4 of M4: abs(c3 - c1)/max(1, abs(A)) and abs(c4 - 1), with c4 = det M4 and c3 = -det M4 tr(M4^-1) by Gaussian elimination | same |
| `leak` | components of M8 G along the directions conjugate to u1, u2 (W not invariant) | same |
| `fix_time`, `fix_rot` | relative size of M8 u1 - u1 and M8 u2 - u2 | same |
| `sympl8` | max abs entry of M8^T J M8 - J | arithmetic exact (independent of closure) |
| `dE_rel`, `dL` | energy and angular-momentum drift over one period | arithmetic exact |
| `xcheck_margin` | margin from the other reduction branch (homographic orbits only) | - |
| `trace_sub_margin` | margin without reduction (diagnostic and error term) | - |

## 4. How B differs from A

| | labeller A (as described in `PROTOCOL.md` / `LOGBOOK.md`) | labeller B |
|---|---|---|
| integrator, double precision | heyoka adaptive Taylor | SciPy DOP853 (explicit Runge-Kutta 8(5,3)) |
| integrator, multiprecision | heyoka with multiprecision reals | Taylor series in fixed-point integer arithmetic, written here (`taylor_fp.py`): recurrences of automatic differentiation, order ceil(-ln(tol)/2 + 1), step from the last two coefficients |
| equations | generated by heyoka | hand-written, Jacobi coordinates |
| centre of mass | subtracted from traces (multipliers 1 or exp(+-i theta)) | removed by the coordinates |
| time shift / energy, rotation / angular momentum | subtracted from traces | explicit symplectic reduction to 4 x 4 |
| relative equilibria | (not known to me) | separate homographic reduction |
| margin, discriminant term | sign(D) sqrt(abs(D)) (inferred from A's outputs) | D/4 |
| error estimate | two tolerances / precisions | two tolerances / precisions, plus reciprocity and reduction spreads |

## 5. Internal checks of B (all computed here)

Script `checks.py`, output `results/011_labeller_b/checks.json`; script `audit_angles.py`, output
`audit_angles.jsonl`; script `mp_confirm_case2.py`, output `mp_confirm_case2.jsonl`.

| check | result |
|---|---|
| variational matrix against central finite differences of the flow (multiprecision, step 2^-50; figure-eight, one hierarchical benchmark, two roadmap_case2 orbits) | largest relative difference 5.5e-26 |
| fixed-point Taylor integrator against DOP853 after one period (same four orbits) | state: at most 6.0e-14; variational matrix: at most 7.5e-13 relative |
| two Taylor runs of the figure-eight (128 bits, tol 1e-20; 192 bits, tol 1e-30; 256 bits, tol 1e-40) | differences 1.8e-22 and 8.8e-33 in the state, 9.5e-20 and 4.3e-30 in the variational matrix (`dev/t_fp.py`, printed only) |
| circular Lagrange benchmarks against rho = 2 cosh(2 pi s), s^4 + s^2 + beta/4 = 0 | relative difference at most 6.6e-14 for beta = 0.29, 0.77, 1.006, 8.81; 1.1e-8 at beta = 9, where the two indices coincide (a double root loses half the digits) |
| figure-eight against 2 Re(lambda) of Kapela and Simo's enclosures (values as quoted in `data/benchmarks/PROVENANCE.md`; I did not open the paper) | differences 6.1e-14 and 2.8e-13 |
| generic reduction against homographic reduction (5 elliptic Lagrange orbits, 1 elliptic Euler orbit) | relative index difference at most 2.5e-11 (4e-15 to 6e-13 for five of the six) |
| double precision against multiprecision margin, 21 benchmarks | every difference is within 10 x the double-precision margin_err; largest relative difference 1.7e-8 (Euler orbit with multiplier 5e7) |
| **published stability angles** (Sofia tables, 30 significant digits): 12 records with the shortest periods, T = 6.3 to 210, at 256 bits, tol 1e-45 | largest abs(nu_B - nu_published) = 3.6e-31, i.e. agreement to the last published digit; closure 2e-47 to 6e-44 |
| the 40 roadmap_case2 orbits closest to the boundary, double precision against 160-bit Taylor | abs(margin_dp - margin_mp): median 4.6e-13, max 1.6e-12; closure is the same in both (median 6.1e-11): the catalogue state, not the arithmetic, is the limit |

## 6. Results

Full tables: `results/011_labeller_b/tables.md` (written by `compare.py`); numbers:
`summary.json`; per-orbit comparison: `compare_case2.csv`, `compare_hristov.csv`.

### 6.1 Benchmarks: 21 of 21 expected verdicts reproduced

All 21 are decided at rung 0 (double precision). Expected verdicts are the `given` fields of the
benchmark records, read after labelling.

| id | class expected | B verdict | rho_1 | rho_2 | margin | margin_err | active term | closure |
|---|---|---|---|---|---|---|---|---|
| bench-lagrange-e0-m1_0.01_0.001 | EE | stable | 1.936283008 | -0.3866545107 | 6.37e-02 | 3.5e-11 | rho1 | 1.7e-14 |
| bench-lagrange-e0-m1_0.02_0.01 | EE | stable | 1.280040989 | -1.996521739 | 3.48e-03 | 2.6e-12 | rho2 | 6.3e-15 |
| bench-lagrange-e0-m1_0.03_0.01 | CS | unstable | -0.5338941563 +- 0.334i | | -1.11e-01 | 4.6e-12 | disc | 3.8e-15 |
| bench-lagrange-e0-m1_1_1 | CS/HH edge | unstable | 85.0314572 (double) | | -8.30e+01 | 8.7e-05 | rho | 7.7e-15 |
| bench-lagrange-e0-m3_4_5 | CS | unstable | 82.08004156 +- 2.03i | | -8.01e+01 | 1.7e-10 | rho | 4.1e-14 |
| bench-lagrange-e0.3-m1_0.01_0.001 | EE | stable | 1.939081028 | -1.367773697 | 6.09e-02 | 5.0e-11 | rho1 | 4.0e-14 |
| bench-lagrange-e0.1-m1_0.02_0.008 | EH | unstable | 1.419908711 | -2.19031668 | -1.90e-01 | 3.2e-12 | rho2 | 4.3e-15 |
| bench-lagrange-e0.2-m1_0.03_0.012 | EE | stable | -0.2083670755 | -1.878760044 | 1.21e-01 | 2.6e-12 | rho2 | 7.8e-15 |
| bench-lagrange-e0.5-m1_1_1 | HH | unstable | 137.8496377 | 137.8496377 | -1.36e+02 | 1.6e-05 | rho1 | 2.7e-14 |
| bench-lagrange-e0.8-m1_0.01_0.001 | EH | unstable | 1.929510184 | -52.88913046 | -5.09e+01 | 1.9e-05 | rho2 | 2.0e-12 |
| bench-euler-e0-mid1-m1_1_1 | EH | unstable | 58978.3722 | -1.370017401 | -5.90e+04 | 9.0e-06 | rho1 | 8.4e-12 |
| bench-euler-e0-mid1-m3_4_5 | EH | unstable | 52353.07194 | -1.461829305 | -5.24e+04 | 2.9e-04 | rho1 | 2.9e-11 |
| bench-euler-e0-mid0-m3_4_5 | EH | unstable | 320483.7491 | 0.3865376667 | -3.20e+05 | 1.0e-02 | rho1 | 7.0e-11 |
| bench-euler-e0-mid1-m1_0.001_0.01 | EH | unstable | 53929906.26 | -0.2814611929 | -5.39e+07 | 3.5e+05 | rho1 | 1.1e-08 |
| bench-euler-e0.3-mid2-m1_2_3 | EH or HH | unstable | 5052.817088 | -1.72630357 | -5.05e+03 | 3.5e-06 | rho1 | 3.5e-12 |
| bench-figure8-simo | EE | stable | 1.99719995 | -0.5951932803 | 2.80e-03 | 3.5e-06 | rho1 | 3.9e-08 |
| bench-figure8-refined | EE | stable | 1.997199964 | -0.595193335 | 2.80e-03 | 3.1e-13 | rho1 | 1.1e-14 |
| bench-hier-pro-ratio5-m1_1_0.01 | EE | stable | 1.631403826 | 1.626173507 | 6.84e-06 | 1.6e-12 | disc | 5.7e-15 |
| bench-hier-retro-ratio5-m1_1_0.01 | EE | stable | 1.74065763 | 1.736583355 | 4.15e-06 | 1.4e-12 | disc | 3.8e-15 |
| bench-hier-pro-ratio8-m1_0.5_0.1 | EE | stable | 1.910587354 | 1.91050434 | 1.72e-09 | 1.3e-12 | disc | 1.1e-14 |
| bench-hier-pro-ratio10-m1_1_1 | EE | stable | 1.93740917 | 1.936239277 | 3.42e-07 | 8.7e-13 | disc | 6.9e-15 |

Remarks. (i) The five circular Lagrange and four circular Euler records use the homographic
branch; the six elliptic ones use the generic branch and are cross-checked by the other.
(ii) For the two equal-mass Lagrange records the two indices coincide to rounding, so B cannot
say whether the class is CS or HH; the verdict (linearly unstable) does not depend on it.
(iii) The four hierarchical orbits are linearly stable with two nearly equal indices, so their
margin is the small discriminant term (down to 1.7e-9); see section 7.2. (iv) The record
`bench-euler-e0-mid1-m1_0.001_0.01` (multiplier 5e7) is decided in double precision with a
relative margin error of 6e-3; its 160-bit margin differs from the double one by 1.7e-8
relative (`checks.json`).

### 6.2 roadmap_case2: B against A on 2,000 sampled orbits

Sample: `make_samples.py` (seed 20261224): the 300 orbits with the smallest abs(margin_A)
(all below 1.91e-4) plus 100 from each of 17 equal-count strata of margin_A among the other
35,595. A's values: `results/labels_rung0/liliao_large__roadmap_case2.jsonl`. B decided every
orbit at rung 0.

**Verdicts: 2,000 of 2,000 agree** (995 linearly stable, 1,005 linearly unstable); no margin
has the opposite sign; in the 300 closest to the boundary 202 / 98, all agreeing. B also equals
the catalogue flag for all 2,000.

| subset | n | abs(margin_B - margin_A): median | 90% | 99% | max | index difference: median | max | relative index difference: max |
|---|---|---|---|---|---|---|---|---|
| all | 2,000 | 2.8e-10 | 7.4e-10 | 1.0e-09 | 1.3e-09 | 4.1e-10 | 1.3e-09 | 1.1e-09 |
| 300 closest to the boundary | 300 | 7.1e-10 | 1.0e-09 | 1.1e-09 | 1.1e-09 | 7.2e-10 | 1.1e-09 | 1.1e-09 |
| abs(margin_A) < 1e-5 | 16 | 7.2e-10 | 1.1e-09 | 1.1e-09 | 1.1e-09 | 7.2e-10 | 1.1e-09 | 6.7e-10 |
| 1e-5 to 1e-3 | 330 | 6.8e-10 | 9.9e-10 | 1.1e-09 | 1.1e-09 | 6.9e-10 | 1.1e-09 | 1.1e-09 |
| 1e-3 to 0.1 | 912 | 2.7e-10 | 5.0e-10 | 5.8e-10 | 6.4e-10 | 3.3e-10 | 7.1e-10 | 6.1e-10 |
| 0.1 to 1 (unstable) | 235 | 4.3e-11 | 1.0e-10 | 1.6e-10 | 2.8e-10 | 4.1e-10 | 4.6e-10 | 2.3e-10 |
| above 1 (unstable) | 507 | 3.8e-10 | 7.3e-10 | 1.0e-09 | 1.3e-09 | 4.3e-10 | 1.3e-09 | 3.3e-10 |

- The differences are mildly larger near the boundary (median 7.1e-10 for the 300 closest
  against 2.5e-10 for the rest; Spearman rank correlation of abs(margin_A) with the difference
  -0.15). They never approach the margin itself: the largest ratio
  abs(margin_B - margin_A) / abs(margin_A) is 1.2e-3, and the smallest abs(margin) in the family
  is 6.5e-7. There is no verdict disagreement, so nothing clusters.
- In this family the discriminant term is never the active one (B: 1,216 times rho_1, 784 times
  rho_2), so the two discriminant scalings (section 6.3) play no role here: B's formula applied
  to A's stored coefficients returns A's margin to 9e-16.

**Diagnosis of the 1e-10 to 1e-9 difference.** It is not integration error. B stores, as a
diagnostic, the margin it gets from its own 8 x 8 matrix without reduction (four unit
multipliers subtracted from the power sums, i.e. A's kind of treatment applied to B's matrix):

| quantity | median | 90% | 99% | max |
|---|---|---|---|---|
| abs(margin_B, reduced - margin_A) | 2.8e-10 | 7.4e-10 | 1.0e-09 | 1.3e-09 |
| abs(margin_B, trace subtraction - margin_A) | 1.5e-12 | 4.6e-12 | 9.9e-12 | 2.6e-11 |
| B's tolerance spread of the margin | 1.4e-11 | 4.1e-11 | 1.3e-10 | 6.9e-10 |
| B's reciprocity spread of the margin | 1.9e-10 | 9.7e-10 | 1.9e-09 | 1.3e-08 |

So DOP853 and heyoka agree to about 1e-12 on the same quantity, and the remaining 3e-10 is the
difference between two ways of removing the symmetry directions **when the orbit does not
close**. These catalogue states miss closure by 3.7e-11 to 9.2e-11 (median 7.1e-11, the same in
A and B, and the same at 160 bits). On a non-closed arc the two fixed vectors and the invariant
subspace are only approximately preserved, and the reduced map is symplectic only to about
5e-10 (table below), so "the" indices are defined only to that accuracy. The two treatments
agree to 3e-12 or better on the benchmark orbits of moderate multiplier size that close to
4e-14 or better (`bench.jsonl`, field `err_terms.reduction_spread`), and they differ by 3.5e-6
on the 8-digit figure-eight record, which misses closure by 3.9e-8. In 160-bit arithmetic the
spread on the 40 orbits closest to the boundary is unchanged (median 6.7e-10,
`mp_confirm_case2.jsonl`), so it is a property of the catalogue states.

| invariant of B on this sample | median | 90% | 99% | max |
|---|---|---|---|---|
| closure | 7.1e-11 | 8.2e-11 | 9.0e-11 | 9.2e-11 |
| symplectic residual of the reduced 4 x 4 map | 5.2e-10 | 9.2e-10 | 1.2e-09 | 1.6e-08 |
| reciprocity, abs(c3 - c1)/max(1, abs(A)) | 1.5e-10 | 2.8e-10 | 5.4e-10 | 9.8e-10 |
| reciprocity, abs(det - 1) | 1.5e-10 | 3.2e-10 | 4.2e-10 | 4.4e-09 |
| leak out of ker dH ∩ ker dL | 1.4e-10 | 2.4e-10 | 5.5e-10 | 1.3e-09 |
| margin_err of B | 4.6e-10 | 1.0e-09 | 1.9e-09 | 1.3e-08 |
| margin_err of A | 3.9e-13 | 2.0e-12 | 5.5e-12 | 9.2e-12 |

**Consequence for the error estimates.** abs(margin_B - margin_A) is within 10 x margin_err_B
for 100 % of the sample (within 1 x for 73 %), but within 10 x margin_err_A for only 0.4 %
(7 of 2,000). A's error estimate (two tolerances) measures the integration error, about 1e-12,
and not the closure-defect ambiguity, about 1e-9. In this family that changes no verdict
(smallest abs(margin) / margin_err_B = 680). It would matter for margins below about 1e-8 on
catalogue states of this quality. Before the reduction-spread term was added to B's own error
estimate, B's estimate covered only 89 % at 10 x; that is why the term was added.

### 6.3 A definitional difference found: the scale of the discriminant term

`PROTOCOL.md` does not fix "the scaled discriminant slack". From A's output files (not its
code): recomputing the margin from A's two stored coefficients as
min(2 - abs(rho_1), 2 - abs(rho_2), sign(D) sqrt(abs(D))) reproduces A's stored margin to 4e-16
(fig8sat821 audit file, 821 records) and 4e-15 (chor462, 462 records). So A's margin uses
abs(rho_1 - rho_2) (and -2 abs(Im rho) for a complex quadruplet) where B uses D/4.

- The sign, and therefore the verdict, is the same for both scalings.
- The *size* differs whenever the discriminant term is the smallest: for every complex-unstable
  orbit (example: fig8sat821-0406, margin_A = -445.6, margin_B = -49,640, same indices
  119.9876 +- 222.8i) and for linearly stable orbits with close indices (example: chor462-308,
  indices -0.0147 and -0.8771: A 0.862, B 0.186).
- How often: never in roadmap_case2; 47 of the 500 roadmap_case1 orbits (ratio up to 2.7);
  54 of 821 and 63 of 462 Sofia records; the four hierarchical benchmarks.
- Anything stratified "by margin size" depends on this choice. It needs one formula in the
  protocol. B's files keep `s1`, `s2`, `D` so either can be produced.

### 6.4 roadmap_case1: 500 sampled orbits

Simple random sample (seed 20261225) of the 29,150 orbits. No labeller-A file for this family
existed in `results/` when this was written, so B is compared with the catalogue (which states
that all are linearly stable).

| B verdict | n | margin: min | 10% | median | 90% | max | margin_err: median | max |
|---|---|---|---|---|---|---|---|---|
| linearly stable | 500 | 1.65e-06 | 1.33e-04 | 2.97e-03 | 1.28e-02 | 2.14e-02 | 1.0e-09 | 6.4e-09 |

All 500 are decided at rung 0; 143 have margin below 1e-3 and none below 1e-6. Closure
6.0e-11 (median) to 8.2e-11; symplectic residual of the reduced map at most 1.3e-10. In 47
orbits the margin is the discriminant term (section 6.3).

### 6.5 Sofia subsets `hristov/fig8sat821` (821 records) and `hristov/chor462` (462 records)

Equal masses, zero angular momentum, periods 6.3 to 305 (fig8sat821) and 6.3 to 903 (chor462),
starting states with 150 and 180 digits. Catalogue flags and published stability angles were
read only by `compare.py`, after labelling.

**Rung 0 (double precision), all 1,283 records.** DOP853 follows every record (largest closure
1.1e-9 in fig8sat821 and 4.7e-9 in chor462; largest multiplier 8.5e5). Decided at rung 0:
772 of 821 and 343 of 462. Every rung-0 verdict equals the catalogue flag. The undecided ones
are marginal orbits (abs(margin) from 3e-12 to 3e-3; for the chor462 records with T above 600
the double-precision margin_err is 3e-06 at the median and 8e-04 at most).

**Multiprecision ladder.** fig8sat821: all 49 records undecided at rung 0 (3,276 s wall, 4
workers). chor462: the 25 undecided records with T <= 600 (2,577 s), plus 5 named records with
T = 778 to 901 (section 6.6). **Where it stops:** 91 chor462 records with T = 616 to 903 remain
undecided at rung 0 because no multiprecision run was made for them; this is a limit of
computing time, not of precision. Measured cost of rung 1 is 0.26 s per unit of period per
record (median over the 25 ladder runs, machine load average 7 to 30), so those records (sum of periods 69,969) need about 5 core-hours at
rung 1, about twice that again for each record that needs rung 2 and several times more for
rung 3. The ladder itself reaches margins of about 1e-57 at rung 3 (352 and 384 bits);
one record (fig8sat821-0694) is still undecided there, abs(margin) < 1.4e-58.

| subset | catalogue flag | B linearly stable | B linearly unstable | B undecided |
|---|---|---|---|---|
| fig8sat821 | stable (82) | 82 | 0 | 0 |
| fig8sat821 | not stable (739) | 5 | 733 | 1 |
| chor462 | stable (150) | 112 | 0 | 38 (not run in multiprecision) |
| chor462 | not stable (312) | 1 | 258 | 53 (not run in multiprecision) |

Rungs that decided: fig8sat821 772 at rung 0 (two of them confirmed by forced rung-1 runs), 38
at rung 1, 4 at rung 2, 6 at rung 3; chor462 343 at rung 0 (two confirmed by forced runs), 21 at
rung 1 by the ladder and 3 more (T > 600) by forced runs, 3 at rung 2, 1 at rung 3.

**Against published stability angles** (82 + 150 records; rho_published = 2 cos(2 pi nu)):

| B result from | n (fig8sat821 / chor462) | abs(rho_B - rho_published): median | max |
|---|---|---|---|
| rung 0 | 52 / 130 | 1.5e-09 / 2.0e-08 | 5.1e-08 / 9.5e-05 |
| rung 1 | 27 / 17 | 2.4e-25 / 3.4e-25 | 1.4e-20 / 6.3e-22 |
| rung 2 | 3 / 3 | 7.1e-31 / 9.6e-31 | 9.6e-31 / 9.6e-31 |

For the 30 fig8sat821 and 20 chor462 records with published angles whose final result is a
multiprecision one, B's margin equals the margin computed from the published angles to a
relative 4e-8 or better (this last comparison is done in doubles, which is what limits it).
Example: fig8sat821-0666, published smaller angle 2.615e-12 turns, margin 2.6997e-22 from both.

**Seven records flagged "not stable" in the catalogue for which B does not return "unstable"**
(all at rung 3, two runs at 352 and 384 bits, closure 1e-67 or better; A's rung-0 file has all
of them undecided):

| record | T | B verdict | margin_B | margin_err | note |
|---|---|---|---|---|---|
| fig8sat821-0648 | 212 | linearly stable | 3.2457e-36 | 7e-67 | `data/hristov/PROVENANCE.md` (caveat 3) says the newer 971 database lists this starting state as stable with second angle 2.9e-19 turns, which gives (2 pi nu)^2 = 3.3e-36 |
| fig8sat821-0766 | 282 | linearly stable | 2.2189e-34 | 4e-66 | same caveat: second angle 2.4e-18 turns, (2 pi nu)^2 = 2.3e-34 |
| fig8sat821-0418 | 144 | linearly stable | 7.5305e-54 | 1e-58 | same orbit as 0419 from another starting state; the two margins agree to 12 digits |
| fig8sat821-0419 | 208 | linearly stable | 7.5305e-54 | 4e-59 | |
| fig8sat821-0810 | 293 | linearly stable | 1.9804e-55 | 6e-59 | margin / margin_err = 3,100 |
| chor462-234 | 498 | linearly stable | 2.1099e-40 | 2e-66 | corresponds to a stability angle of 2.3e-21 turns |
| fig8sat821-0694 | 277 | undecided | 1.2e-67 | 1e-58 | zero within the error at rung 3 |

I did not load the `stab971` subset (validation tier), so for the last five rows I have no
published value to compare with; the two-line statement about 0648 and 0766 rests on the text
of the provenance file. One more rung-3 verdict has a small ratio: fig8sat821-0817, linearly
unstable with margin -8.8e-57, margin / margin_err = 62. These are properties of the published
150-digit starting states at the stated precisions; a margin of 1e-54 says nothing practical
about the neighbourhood of the orbit.

### 6.6 Sofia subsets: B against labeller A

A's rung-0 (double precision) results for both subsets appeared during this experiment, written
by the audit task (experiment 010): `results/010_label_audit/runs/fig8sat821.rung0.jsonl`
(SHA-256 `e9f1efa7...54faf5`, modified 17:51:54) and `chor462.rung0.jsonl`
(`c7cd35cb...faf78d`, 17:53:31). I read those two output files and nothing else of that task.

| | fig8sat821 (821) | chor462 (462) |
|---|---|---|
| both decided at rung 0, same verdict | 770 | 341 |
| both decided, opposite verdicts | **0** | **0** |
| both undecided at rung 0 | 47 | 115 |
| A decided, B undecided at rung 0 | 2 | 4 |
| A undecided, B decided at rung 0 | 2 | 2 |
| A (rung 0) decided and B (final) agrees | 772 of 772 | 345 of 345 |
| A undecided at rung 0, B final | 34 stable, 14 unstable, 1 undecided | 19 stable, 7 unstable, 91 undecided |

Margins at rung 0, differences divided by max(1, abs(margin)):

| quantity | fig8sat821: median | 99% | max | chor462: median | 99% | max |
|---|---|---|---|---|---|---|
| raw difference (two discriminant scalings) | 3.0e-10 | 11 | 110 | 1.8e-08 | 1.3 | 27 |
| A's scaling applied to B's indices | 2.5e-10 | 5.7e-07 | 7.0e-05 | 1.3e-08 | 1.0e-04 | 1.8e-04 |
| B's scaling applied to A's coefficients | 2.5e-10 | 1.3e-07 | 2.3e-05 | 1.2e-08 | 9.5e-05 | 1.6e-04 |
| relative index difference | 1.4e-09 | 6.6e-07 | 2.2e-05 | 2.4e-08 | 7.6e-05 | 9.7e-05 |

- The large raw differences (31 records in each subset differ by more than 10 %) are entirely
  the definitional difference of section 6.3; with one scaling on both sides the largest
  relative difference is 7e-5 and 2e-4.
- With matching scaling the difference is within 10 x margin_err for 99.4 % (A's estimate) and
  100 % (B's estimate) of fig8sat821 and for 100 % / 100 % of chor462. The five fig8sat821
  exceptions for A are strongly unstable orbits (margin -5.5e2 to -1.4e4, relative difference
  1e-10 to 3e-9, 12 to 18 times A's estimate); no verdict depends on them.

**Every record where the rung-0 verdicts differ** (ten; in each one side is undecided, never
opposite). B's multiprecision run was made for all ten (three by the ladder, seven forced;
the forced ones were chosen after seeing this table's first two columns):

| record | T | A rung 0 | margin_A +- err | B rung 0 | margin_B +- err (A's scaling) | B multiprecision (A's scaling) | diagnosis |
|---|---|---|---|---|---|---|---|
| fig8sat821-0568 | 300 | unstable | -8.73e-06 +- 6e-08 | undecided | -8.69e-06 +- 1.2e-06 | unstable, -8.72e-06 | B's double-precision tolerance spread (1.2e-6) is large on this long orbit; A's value is right |
| fig8sat821-0771 | 279 | stable | 1.94e-06 +- 8e-08 | undecided | 1.95e-06 +- 3.3e-07 | stable, 1.94e-06 | same |
| fig8sat821-0625 | 301 | undecided | 1.33e-06 +- 2.8e-07 | stable | 1.32e-06 +- 6e-08 | stable, 1.32e-06 | A's spread is the larger one here; B's value is right |
| fig8sat821-0720 | 242 | undecided | 1.74e-06 +- 2.0e-07 | stable | 1.73e-06 +- 8e-08 | stable, 1.74e-06 | same |
| chor462-215 | 449 | stable | 2.73e-06 +- 2.4e-07 | undecided | 2.78e-06 +- 7.6e-07 | stable, 2.75e-06 | B's spread larger |
| chor462-388 | 778 | unstable | -1.57e-03 +- 1.2e-04 | undecided | -1.58e-03 +- 4.5e-04 | unstable, -1.56e-03 | B's spread larger |
| chor462-432 | 841 | unstable | -3.10e-03 +- 8e-05 | undecided | -3.11e-03 +- 4.1e-04 | unstable, -3.10e-03 | B's spread larger |
| chor462-450 | 896 | stable | 1.14e-03 +- 5e-05 | undecided | 1.16e-03 (D/4 form: 3.6e-06 +- 2.2e-06) | stable, 1.14e-03 (D/4 form 3.66e-06) | definitional: B's margin is the discriminant term, which is 300 times smaller than A's and inside B's error |
| chor462-212 | 901 | undecided | -1.12e-03 +- 3.2e-03 | unstable | -1.08e-03 (D/4 form: -2.49e-04 +- 4e-07) | unstable, -1.07e-03 (D/4 form -2.49e-04) | complex quadruplet just outside the circle; A's two runs differ by 3e-3 |
| chor462-429 | 788 | undecided | -4.19e-05 +- 8.5e-06 | unstable | -4.19e-05 +- 3.7e-06 | unstable, -4.19e-05 | A's spread larger |

In all ten the decided side is confirmed by multiprecision, and both rung-0 margins lie within
their own error estimates of the multiprecision value. **Clustering:** all ten have
abs(margin) <= 3.1e-3 and T >= 242; the differences are a near-boundary, long-period effect of
double precision, as expected.

## 7. Findings that concern the protocol and labeller A

### 7.1 The discriminant term needs an exact formula
See section 6.3. A's outputs follow sign(D) sqrt(abs(D)); B uses D/4. Verdicts are unaffected;
margin sizes differ wherever that term is active.

### 7.2 A small discriminant term is not always closeness to instability
Script `krein_check.py`, output `krein_check.json`. Two multiplier pairs on the unit circle can
leave it after colliding only if their Krein signatures are opposite (Krein's theorem; recalled,
not re-read for this note). Signatures computed here from the eigenvectors of B's reduced map
(sign of i conj(v)^T J4 v; double precision; used for this diagnostic only):

| set | orbits whose margin is the discriminant term | same signature | opposite |
|---|---|---|---|
| roadmap_case1 sample | 47 | 47 | 0 |
| hierarchical benchmarks | 4 | 3 | 1 (the retrograde one) |

So for all 47 roadmap_case1 orbits and three of the four hierarchical benchmarks the small
discriminant term (down to 1.7e-9) does not indicate a nearby complex instability, in either
scaling. If the margin is to be read as a distance to the stability boundary, the discriminant
term should count only for pairs of opposite signature; that needs a decision in the protocol.
B does not implement it.

### 7.3 A's margin_err does not cover the closure defect
See section 6.2: on roadmap_case2 the A-B difference (about 3e-10) is a few hundred times A's
margin_err (about 4e-13) and is explained by the non-closure of the catalogue states (7e-11).
A possible repair on A's side: add to margin_err a term that vanishes for closed orbits, for
example the spread between the trace-subtraction indices and the indices after an explicit
reduction, or a multiple of closure x norm of the monodromy matrix; or refine each orbit to
closure before labelling.

### 7.4 Numbers the protocol still has to fix (B's current choices)
k = 10 for the verdict; closure gate 1e-6; rung settings of section 3.6.

## 8. Limits and things not verified

- Planar only. No three-dimensional orbits, no out-of-plane perturbations.
- chor462: 91 records (T = 616 to 903) have only a double-precision result and are undecided.
- The comparison with A covers roadmap_case2 (A's full rung-0 file) and A's rung-0 audit files
  for the two Sofia subsets. There was no A output for the benchmarks or for roadmap_case1, and I
  may not run A's code, so B was compared there with expected verdicts and catalogue flags only.
- A's audit files were being produced while I worked; I used them as found at the times given.
- The sqrt scaling of A's discriminant term is an inference from A's output files.
- Error estimates are empirical (two runs plus invariant-based terms), not rigorous bounds.
  At rung 3 several verdicts rest on margins of 1e-54 to 1e-57 with margin / margin_err between
  62 and 2e5. There is no external check for those except the two records in the provenance
  caveat.
- For catalogue states that do not close (roadmap families: 7e-11), the indices are defined
  only to about 1e-9; B's margin_err includes this, and no orbit of the two samples has
  abs(margin) below 6e-7. B does not refine orbits.
- The reduction-spread term of margin_err was added after the first comparison with A; the
  figure "89 % coverage before" is from that first run of `compare.py`, whose log was
  overwritten by later runs.
- The generic reduction is ill-conditioned for nearly circular homographic orbits (sine of the
  angle between time shift and rotation 1.7e-3 at e = 0.1); the two branches still agree to
  4e-15 there, but no orbit with 0 < e < 0.1 was tried.
- DOP853 is about 20 times slower per orbit than A's integrator on the Sofia subsets (876 s
  against the 46 s reported in A's audit log for fig8sat821; different worker counts and a
  loaded machine, so the ratio is rough).
- The fixed-point Taylor integrator has no rigorous error control. Its checks are those of
  section 5; the strongest is the agreement with 30-digit published angles on 12 records and,
  through the ladder and the forced runs, on 50 records to 1.4e-20 or better.
- Krein's theorem and Jorba and Zou's order rule are recalled, not re-read. The Kapela-Simo
  multipliers and all other literature values are second-hand through the provenance files.
- Timings were taken while the machine load average was between 7 and 120.

## 9. Files

`src/rfi_b/`: `jacobi.py`, `dp853.py`, `taylor_fp.py`, `reduce.py`, `labeller.py`.

`experiments/011_labeller_b/`: `common.py`, `make_samples.py`, `run_labels.py`, `compare.py`,
`checks.py`, `audit_angles.py`, `mp_confirm_case2.py`, `krein_check.py`, `dev/` (four printing
checks).

`results/011_labeller_b/`:

| file | content |
|---|---|
| `sample_case2.json`, `sample_case1.json` | the fixed-seed samples (ids, strata, margin_A) |
| `bench.jsonl`, `case2.jsonl`, `case1.jsonl` | labeller B output, one JSON object per orbit: verdict, rung, margin, margin_err, err_terms, rho, s1, s2, sD, D, active_term, invariants, and every run in `runs` |
| `fig8sat821_rung0.jsonl`, `chor462_rung0.jsonl` | double-precision pass, all records |
| `fig8sat821_mp.jsonl`, `chor462_mp.jsonl` | ladder results for records undecided at rung 0 (`margin_str`, `rho_str` hold 40 digits) |
| `fig8sat821_diag.jsonl`, `chor462_diag.jsonl` | forced multiprecision runs of seven named records |
| `audit_angles.jsonl`, `mp_confirm_case2.jsonl`, `checks.json`, `krein_check.json` | checks of section 5 and 7.2 |
| `compare_case2.csv` | per-orbit A-B comparison, 2,000 rows |
| `compare_hristov.csv` | per-record comparison with flags, published angles and A's audit files, 1,283 rows |
| `summary.json`, `tables.md` | all summary numbers and tables |
| `log_*.txt` | console logs of the runs |
