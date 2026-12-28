# Round 4: the two registered forms of the predicted radius, defined in words and formulas

*Written 27 December 2026 by an AI research agent for the coordinator of the campaign `investigations/rf-influence-v1/`. Not reviewed by a mathematician or a statistician. Nothing here is a test result. No claim of novelty is made: no independent human literature review has been made. This text is not frozen until a freeze manifest lists it with its SHA-256. A library that implements it is `experiments/132_round4_rule/r4_rule.py`; this text contains none of its code and is meant to be sufficient without it.*

*Amended 27 December 2026 (amendment 1, section 11; decision 7 of `LOGBOOK.md` entry 27), before the freeze. The amendment adds clarifying sentences, each marked [A1.n] where it stands, and replaces the wording at four places where it was untrue or had become untrue; section 11 lists every one with its earlier wording and its reason. It changes no step, no constant and no worked number. [A1.1]*

## 0. What this text fixes

For one repeating planar three-body orbit that is linearly stable, this text defines two predicted radii, each a number computed from the orbit alone, with no neighbour integrated:

- **form R:** P_R = min(rho_geo, 1.41 / E_perp). This is the form that round 3 registered, with every constant of round 3. Only the cloud of directions behind it is new.
- **form V:** P_V = min(rho_res, 1.41 / E_perp). In the design documents of round 4 it is called PU. It differs from form R in two points: resonance lines of one class (the sign-definite lines, step R4-7) are left out, and one fraction, 1/4, is used for every order of a line.

Both are computed on one text-fixed cloud (2,048 phases, 1,024 directions per phase, seed 1) and a second time on a second cloud (seed 2). The text also defines the comparator rho_S2, three flags, and what happens in every tie and undefined case.

**How to read this text for a second code.** Sections 2 to 4 are the definition. Section 5 lists the constants. Section 6 states the tolerances measured so far. Section 7 gives worked numbers for two development orbits, with inputs and intermediate values, so that a second code can check itself step by step. A reader needs this file and the format of a preparation row (section 2.1) and nothing else. Section 11 lists the sentences that amendment 1 added or replaced. Where a sentence marked [A1.n] says what the library `r4_rule.py` does, the text as first written was silent or could be read two ways at that place: the sentence fixes the reading for the status of an orbit, and where it concerns arithmetic it names the order that gives the digits of the library (a second code stays bound by the tolerance of section 6, not by the last digit). [A1.2]

**What "the same number" can mean.** The whole-number part of the generator (step R4-6, point 1) is exact: every correct code gets the same bits. Everything after it passes through an integration of the equations of motion and through the functions ln, sqrt, cos and sin, so two correct codes agree to a small relative difference and not to the last bit. Section 6 gives the differences measured.

## 1. Terms

- **Repeating orbit; record; period T; relative rotation theta.** A planar motion of three point masses that returns to its starting state after the time T, up to a rotation of the whole system by the angle theta. A record is one such orbit as stored: three masses, positions and velocities at time 0, T and theta, with the centre of mass at rest at the origin.
- **State.** The 12 numbers x = (q_1, q_2, q_3, v_1, v_2, v_3): the position q_b = (q_b,x, q_b,y) and the velocity v_b = (v_b,x, v_b,y) of body b = 1, 2, 3. "Position places" are the first six entries, "velocity places" the last six.
- **Equations of motion.** With the gravitational constant set to 1: d q_b / dt = v_b and d v_b / dt = a_b = sum over the two other bodies c of m_c (q_c - q_b) / |q_c - q_b|^3. f(x) = (v_1, v_2, v_3, a_1, a_2, a_3) is their right-hand side.
- **Flow matrix Phi.** Phi(t) = d x(t) / d x(0), the 12 x 12 matrix of partial derivatives of the state at time t with respect to the starting state. It solves d Phi / dt = (d f / d x) Phi with Phi(0) = 1 (the first-order variational equations).
- **Rotation R(alpha).** R(alpha) turns each of the six 2-vectors of a state by the angle alpha: (x, y) goes to (x cos alpha - y sin alpha, x sin alpha + y cos alpha). The record satisfies x(T) = R(theta) x(0) up to its closure error.
- **Linearly stable.** No small displacement in the plane grows exponentially, to lowest order (decided by the campaign's labeller; not part of this text).
- **ell, u; scale-free norm; rho.** ell is the root of the time average of sum_b m_b |q_b|^2 / M along the orbit, u the same for the velocities, M the total mass. The scale-free size of a displacement d of the state is the root of sum_b (m_b / M) (|d_q,b|^2 / ell^2 + |d_v,b|^2 / u^2). rho is the scale-free distance of a neighbour from the orbit. ell and u are inputs (section 2).
- **Stability angles omega_1 <= omega_2; Krein signs sigma_1, sigma_2; twist matrix tau; action unit A_u.** Inputs (section 2). The eigenvalues exp(2 pi i omega_j) of the linearised return map give the two rhythms, in turns per period, at which a slightly displaced neighbour circles the orbit. sigma_j, +1 or -1, is the sign that the action of mode j can take. To lowest order a neighbour with the signed actions I = (I_1, I_2) has the angles omega + tau I. A_u is T times the size of the energy of the orbit.
- **Primitive orbit; K; m.** A record whose state returns, up to a rotation, already after T / K is K circuits of a shorter (primitive) orbit. Its angles satisfy omega_j = K omega'_j - m_j with whole numbers m = (m_1, m_2) and omega' the angles of the primitive orbit. K = 1 and m = (0, 0) for a single circuit. Inputs (section 2).
- **Resonance line; order.** A relation k_1 omega_1 + k_2 omega_2 = n with whole numbers k_1, k_2, n. Its order is |k_1| + |k_2|.
- **Phase; direction; ray; cloud.** A phase is one of 2,048 points of the orbit. A direction is a displacement of scale-free size 1 at a phase. A ray is one (phase, direction) pair with a weight. The cloud is the set of all rays.
- **Mode squares s_1, s_2 of a ray.** The squared lowest-order amplitudes of the two modes for the unit displacement of the ray.
- **Level of a ray; the level rule.** Steps R4-8 and R4-9. The level rule turns the levels of all rays into one number: the value that rays of half of the total weight reach or exceed.
- **Abstention; infinite radius.** A form abstains when it gives no number. An infinite radius means that the form found no limit.

## 2. Inputs

### 2.1 The preparation row

The pipeline of the campaign writes one row per prepared orbit (a JSON object, one line of a file `prep.jsonl`). The prediction reads two of its fields, `orb` and `twist`, and of those the following entries and no others:

| Entry | What it is | Unit |
|---|---|---|
| `orb.masses` | m_1, m_2, m_3 | mass |
| `orb.state0` | the starting state x(0): q_1,x, q_1,y, q_2,x, q_2,y, q_3,x, q_3,y, v_1,x, v_1,y, v_2,x, v_2,y, v_3,x, v_3,y; centre of mass at rest at the origin | length; length / time |
| `orb.period` | T | time |
| `orb.relative_rotation` | theta, radians, counter-clockwise positive | radian |
| `orb.ell`, `orb.u` | the scales of the scale-free norm | length; length / time |
| `twist.omega` | omega_1, omega_2, in turns per period, as stored (in round 3 they lie in (0, 1/2) with omega_1 <= omega_2) | turns per period |
| `twist.sigma` | sigma_1, sigma_2, each +1 or -1 | none |
| `twist.tau` | the 2 x 2 twist matrix (tau_11, tau_12; tau_21, tau_22), in turns per period per unit of action | 1 / (mass x length^2 / time) |
| `twist.action_unit` | A_u = T times the size of the energy | mass x length^2 / time |

The units are those of the record, with the gravitational constant equal to 1. Every radius defined here is a pure number (a scale-free distance), and E_perp is a pure number per unit of rho.

The two angles are used as stored: they are not reduced to (0, 1/2) and not put in order, whatever their values. [A1.3]

`twist.tau` is read row by row: a list of the two rows (tau_11, tau_12) and (tau_21, tau_22), or one list of the four numbers tau_11, tau_12, tau_21, tau_22, gives the same matrix; any other shape is a list of the wrong length (case 1 of section 4.2). [A1.4]

**Entries that are present and are not read.** `orb` also holds `id`, `dim`, `d_min`, `r_max`, `energy`, `angular_momentum`, `scale_free_period`, `closure`, `com_shift`, `steps_per_period`, `rigid`, `cpu_per_period`, `k_lead`, `k_tail`, `samples_per_period`. `twist` also holds `status` (the pipeline calls the prediction only when it is "ok") and several dozen quantities of the normal-form calculation, among them entries named `state0`, `period` and `relative_rotation` of its own. **The prediction takes the state, the period and the rotation from `orb`, never from `twist`.** The prediction does not read `twist.status`: handed a row whose status is not "ok", it computes as for any other row. Leaving such rows out is the task of the pipeline. [A1.5]

**K and m are not in the preparation row.** The pipeline computes them by three calculations that must agree (as in round 3) and hands them to the prediction as two further inputs: K, a whole number of at least 1, and m = (m_1, m_2), two whole numbers. For a check a second code can form K itself: K is the largest whole number from 2 to 6 for which the state at T / K, rotated back by the best-fitting angle, equals the starting state to 1e-4 in the scaled units (positions divided by ell, velocities by u), and 1 if there is none.

The prediction has no value of its own for K or for m: both are handed over with every call, the library has no default for either, and a pipeline whose calculations give no agreed value hands over "no value" (null) for them, which is case 3 of section 4.2. Where a file of rows carries them beside the fields `orb` and `twist` (the stand-in rows of experiment 132 and the rows exported for the second code do, as the entries `K` and `m` of the line, m as a list of two whole numbers), those entries are the two further inputs. [A1.6]

The check on K of the paragraph above is an aid for the author of a second code and no part of the prediction: the library does not make it, its outcome changes no radius and no status, and there is no check for m, which is taken as handed over. [A1.7]

**What the seal of round 3 covered.** In round 3 the seal of a set was built from three checksums: of the table of predictions, of the selection, and of the preparation rows of the selected orbits. The third checksum covered, for each selected orbit, its id and the field `orb` without the entry `cpu_per_period`. It did not cover the field `twist`. So of the inputs of the prediction, the entries of `orb` in the table above were under that checksum, and `twist.omega`, `twist.sigma`, `twist.tau`, `twist.action_unit`, K and m were not; they were under the seal only as columns of the table of predictions. Whoever builds the seal of round 4 should decide whether its third checksum covers those four entries of `twist` and K and m as well. This text only states which entries the prediction reads.

### 2.2 When the prediction is asked for

The rule (section 4.1) uses a radius only for an orbit that the labeller finds linearly stable and whose twist status is "ok". For a linearly unstable orbit no radius is computed: the rule says "not regular" at every distance, and the pipeline writes 0 into every radius column, as in round 3.

## 3. The definition

### R4-1. Coordinates

M = m_1 + m_2 + m_3. W is the diagonal 12 x 12 matrix with the entry sqrt(m_b / M) / ell at the two position places of body b and sqrt(m_b / M) / u at its two velocity places. The scale-free size of a displacement d is the Euclidean length of W d.

J is the 12 x 12 matrix of the form Omega(a, b) = sum_b m_b (a_q,b . b_v,b - a_v,b . b_q,b) = a^T J b: it has m_b at (position place of body b, the same velocity place of body b) and -m_b at the mirrored entry, and 0 elsewhere.

### R4-2. Phases (the arithmetic is written out)

All arithmetic is in double precision. N = 32,768.

1. The orbit is integrated from the starting state x(0) to the times T_i = (T x i) / N for i = 0, 1, ..., N: the product T x i is formed first and then divided by N.
2. g_i = (r_12^-2 + r_13^-2 + r_23^-2)^(-3/4) at the state of step i, with r_bc the distance of bodies b and c.
3. sigma_0 = 0 and, for i = 1, ..., N in this order, sigma_i = sigma_(i-1) + (1 / g_i + 1 / g_(i-1)) / 2. Then s_i = sigma_i / N. (This sigma is a running sum and has nothing to do with the Krein signs.)
4. Phase g, for g = 0, 1, ..., 2,047, has the stretched time S_g = (g x s_N) / 2,048 (product first). Its fraction f_g of the period is read by linear interpolation of the pairs (s_i, i / N): with j the step for which s_j <= S_g < s_(j+1), f_g = ((j + 1) / N - j / N) / (s_(j+1) - s_j) x (S_g - s_j) + j / N. f_0 = 0.
5. The time of phase g is t_g = f_g x T. Phase 0 is the starting state. The t_g increase strictly with g and lie below T.
6. With X_g the state at the time t_g (step R4-3) and g(X_g) the function of point 2 at that state, the weight of phase g is w_g = g(X_g) divided by the sum of g(X_g) over the 2,048 phases.

On points 1 and 2: the library takes the states at the N + 1 times T_i from one call of the grid output of its integrator, started once at time 0 and not started again at a T_i; it forms r_bc^2 as the sum of the two squared coordinate differences, takes 1 / r_bc^2, adds the three terms in the order of the pairs (1, 2), (1, 3), (2, 3), and raises the sum to the power -0.75. [A1.8]

On point 5: that the t_g increase strictly and lie below T is a property of the construction and not a condition that is tested; the library makes no check of it, and no case of section 4.2 belongs to it. [A1.9]

Formed in plain loops from the same states at the N + 1 steps, points 3 and 4 give the fractions f_g of the library to the last bit (checked on four development orbits). With states from another integrator the last digits of f_g differ; section 6 gives what another integrator tolerance does to a radius.

Meaning: the phases are equally spaced in a stretched time that runs fast where two bodies are close, and w_g is proportional to the time that a motion spends near phase g.

### R4-3. States and flow

The states X_g = x(t_g) and the flow matrices Phi_g = Phi(t_g) for the 2,048 phases, and Phi_T = Phi(T), from the equations of motion with their first-order variational equations. The library uses a Taylor integrator at tolerance 1e-18. Any integration that gives the states and the flow matrices to a relative 1e-9 serves.

The library makes a second integration for this step: the equations of motion together with the variational equations, from the starting state and Phi = 1 at time 0, through the 2,048 phase times to T in one call of the grid output; it does not continue the integration of step R4-2. The tolerance 1e-18 is the value that the library hands to the adaptive Taylor integrator of the package heyoka as its parameter `tol`, in both integrations; what that parameter bounds inside the package was not examined for this text. [A1.10]

### R4-4. Mode vectors

M_T = R(-theta) Phi_T (a 12 x 12 real matrix). For j = 1, then for j = 2: v_j is the eigenvector of M_T whose eigenvalue is nearest to exp(2 pi i omega_j) among the eigenvalues not yet taken. It is scaled so that |Omega(Re v_j, Im v_j)| = 1/2: v_j is divided by sqrt(2 |Omega(Re v_j, Im v_j)|). A factor of modulus 1 on v_j is left free; no number below depends on it.

Two numbers are kept for the undefined cases of section 4.2: the largest of the two distances |eigenvalue chosen - exp(2 pi i omega_j)| (the "eigenvalue miss"), and the two signs of Omega(Re v_j, Im v_j) before the scaling.

### R4-5. The reduced normal space and its projector

At the state x = X_g, with a_b the acceleration of body b, eight row vectors of length 12 are formed (position places first, then velocity places; "at the places of body b" for every b = 1, 2, 3):

- c_1: m_b at the x position place of body b; c_2: m_b at the y position place of body b (the centre of mass);
- c_3: m_b at the x velocity place of body b; c_4: m_b at the y velocity place (the mean velocity);
- c_5, the gradient of the energy: -m_b a_b at the two position places of body b, m_b v_b at its two velocity places;
- c_6, the gradient of the angular momentum sum_b m_b (q_b,x v_b,y - q_b,y v_b,x): (m_b v_b,y, -m_b v_b,x) at the position places of body b, (-m_b q_b,y, m_b q_b,x) at its velocity places;
- c_7, the flow direction f(x): v_b at the position places, a_b at the velocity places;
- c_8, the rotation direction: (-q_b,y, q_b,x) at the position places, (-v_b,y, v_b,x) at the velocity places.

A is the 8 x 12 matrix with the rows c_1 W^-1, ..., c_6 W^-1, c_7 W, c_8 W. A displacement d lies in the **reduced normal space** at x exactly when A W d = 0: it keeps the centre of mass, the mean velocity, the energy and the angular momentum to lowest order and is orthogonal, in the scale-free norm, to the flow direction and to the rotation direction. The space has dimension 4.

Pi = 1 - A^T (A A^T)^-1 A is the orthogonal projector onto the null space of A. It does not change when the rows of A are rescaled or combined, and it names no basis of the space. Any correct way of forming it gives the same matrix up to rounding.

**Rank.** With every row of A divided by its Euclidean length, if the smallest singular value of A is at most 1e-9 times its largest at any phase, the space is not defined there (this happens for a relative equilibrium, where the flow direction and the rotation direction are parallel); see section 4.2.

### R4-6. Rays

D = 1,024. The seed is 1 for the registered cloud. For every phase g = 0, ..., 2,047 and every k = 0, ..., D - 1:

1. **Twelve uniform numbers u_0, ..., u_11, in whole-number arithmetic.** For a = 0, ..., 11:
   - c = seed x 2^40 + g x 2^24 + k x 2^4 + a + 1, as an unsigned 64-bit whole number;
   - z = (c x 9E3779B97F4A7C15) modulo 2^64 (the constant is written in hexadecimal);
   - z = ((z xor (z shifted right by 30 bits)) x BF58476D1CE4E5B9) modulo 2^64;
   - z = ((z xor (z shifted right by 27 bits)) x 94D049BB133111EB) modulo 2^64;
   - z = z xor (z shifted right by 31 bits);
   - u_a = (floor(z / 2^11) + 1/2) / 2^53. The sum and the division are formed in double precision as written (when floor(z / 2^11) is 2^52 or more the sum is rounded to the nearest double, an exact half to the even neighbour; the division is exact). u_a lies above 0 and is at most 1. [A1.11]

   A shift to the right fills with zeros. The three multiply-xor-shift steps are the output function of the generator known as SplitMix64, applied to a counter; no library generator is involved.
2. **Twelve normal numbers.** For p = 0, ..., 5: n_2p = sqrt(-2 ln u_2p) cos(2 pi u_2p+1) and n_2p+1 = sqrt(-2 ln u_2p) sin(2 pi u_2p+1).
3. **Direction.** y = Pi n, with Pi of phase g and n = (n_0, ..., n_11). The direction of the ray is d = W^-1 y / |y|, with |y| the Euclidean length of y. It is a displacement of scale-free size 1 in the reduced normal space, and it is uniformly distributed over the unit sphere of that space, which is how the neighbour sampler of the campaign draws a direction.
4. **Mode squares.** s_j = |d^T J Phi_g v_j|^2 for j = 1, 2 (d is real, Phi_g v_j is complex; the modulus of the complex number is squared).
5. **Weight.** The weight of the ray is w_g / D.

The rays are ordered phase by phase and, inside a phase, k = 0, 1, .... The first D' directions of a phase are the same for every cloud size D >= D'.

On points 2 and 4: the library forms 2 pi u as (2 x pi) x u, and the mode square as the squared modulus of (y / |y|) . (W^-1 J Phi_g v_j), which is d^T J Phi_g v_j; another order of the products can differ in the last digit. [A1.12]

On point 5: the library forms the weight of a ray as w_g divided by the sum, over all rays of the cloud, of the w_g of their phases; that sum is D up to rounding, so the weight is w_g / D up to rounding, and the level rule of step R4-8 uses the weights only through their shares of the total. [A1.13]

Check values (seed 1, g = 0, k = 0): u_0 = 0.09849682405779553, u_1 = 0.04539659207210006, n_0 = 2.06602091, n_1 = 0.6058214. Section 7 gives all twelve counters, values z, u_a and n_a for two rays.

### R4-7. Resonance lines and their classes

**The vectors.** The 20 whole-number vectors k = (k_1, k_2) with 0 < |k_1| + |k_2| <= 4 whose leading non-zero component is positive, in this order: k_1 = 0 with k_2 = 1, 2, 3, 4; k_1 = 1 with k_2 = -3, ..., 3; k_1 = 2 with k_2 = -2, ..., 2; k_1 = 3 with k_2 = -1, 0, 1; k_1 = 4 with k_2 = 0.

**The lines.** The list of lines starts empty. For each vector in that order:

1. y = k_1 omega_1 + k_2 omega_2.
2. The admitted whole numbers n are those for which n + k_1 m_1 + k_2 m_2 is a multiple of K. With r the remainder of -(k_1 m_1 + k_2 m_2) on division by K, taken in 0, ..., K - 1: n_low = r + K x floor((y - r) / K) is the largest admitted n at or below y, and n_high = n_low + K the next one.
3. For n = n_low and then for n = n_high: d = n - y. If d = 0 exactly, the pair is skipped. Otherwise let c be the greatest common divisor of |k_1|, |k_2| and |n| (a zero among them is ignored). The triple (k_1 / c, k_2 / c, n / c) names the line. If a line with that name is already in the list, nothing is done (the vectors come in an order in which the entry found first has the lowest order). Otherwise the line (k_1, k_2, n, d) with the order |k_1| + |k_2| is added at the end of the list.

The arithmetic of points 1 to 3 is in double precision as written: y, the quotient (y - r) / K, its floor and d = n - y are formed from the stored doubles, and "d = 0 exactly" is a test on the double d. [A1.14]

For each line the 2-vector g = (tau A_u)^T k / d, that is g_l = A_u (tau_1l k_1 + tau_2l k_2) / d for l = 1, 2.

**Classes.** A line is
- **single-mode** when k_1 = 0 or k_2 = 0;
- **sign-definite** when k_1 and k_2 are both different from 0 and sigma_1 k_1 sigma_2 k_2 < 0;
- **indefinite** when sigma_1 k_1 sigma_2 k_2 > 0.

The class uses the stored Krein signs `twist.sigma`. It does not change when k is replaced by -k, or when an angle is read as 1 minus itself (then its sigma and its k change sign together). This is the classification that the campaign's normal-form module stores as the "kind" of a resonance.

Form R counts every line of the list. Form V counts the single-mode and the indefinite lines and leaves the sign-definite lines out.

### R4-8. The level of a ray, the level rule, and the two base radii

**Level.** For a ray, a_j = 2 pi sigma_j s_j / A_u for j = 1, 2. Its level is the largest, over the lines counted by the form, of (g_1 a_1 + g_2 a_2) / f, with the fraction f of the line:

| | order 1 | order 2 | order 3 | order 4 |
|---|---|---|---|---|
| form R | 0.25 | 0.25 | 0.5 | 1 |
| form V | 0.25 | 0.25 | 0.25 | 0.25 |

A line with g_1 a_1 + g_2 a_2 <= 0 is never reached by the ray; it still takes part in the maximum. The action unit cancels in g . a.

**The level rule (used for every level of this text).** Given one value per ray and a share s (1/2 unless said otherwise): the rays are put in decreasing order of their value, by a sort that keeps the order of equal values (rays in the order of step R4-6). The weights are cumulated in that order. The level is the value of the ray at the earliest position at which the cumulated weight reaches s x (total weight) x (1 - 1e-12). The total weight is the last cumulated weight in that order, and the threshold is formed as (s x total weight) x (1 - 1e-12), in this order. [A1.15] In words: the value that rays of weight s reach or exceed.

**Base radii.** lambda is the level of the cloud by the level rule with the share 1/2. The base radius is lambda^(-1/2) if lambda > 0, and +infinity ("no limit found") otherwise. With the lines and fractions of form R the base radius is **rho_geo**; with those of form V it is **rho_res**.

Meaning: a neighbour at distance rho along a ray has the signed actions rho^2 a A_u; the twist moves its two rhythms, and it reaches the resonance line (k, n) where (g . a) rho^2 = 1. The base radius is the distance at which half of all neighbours have come the fraction f of the way, in action, to the nearest line that the form counts.

### R4-9. The excursion E_perp

1. **Shape.** The shape of a state is the three pair distances (r_12, r_13, r_23) divided by ell. S(x) is its 3 x 12 matrix of partial derivatives: the row of the pair (b, c), with b < c and e = (q_c - q_b) / |q_c - q_b|, has e / ell at the two position places of body c, -e / ell at those of body b, and 0 elsewhere. The rows are in the order (1, 2), (1, 3), (2, 3). t = S(x) f(x) is the tangent of the curve that the shape of the orbit traces.
2. **Turning points.** t_g is formed at every phase. A phase with |t_g| = 0 or with |t_g| below 1e-6 times the largest |t_g| over the 2,048 phases is a turning point and is left out of point 3.
3. **Shape points.** At every other phase, with t' = t_g / |t_g|: b = (1, 0, 0) if |t'_1| < 0.9 and b = (0, 1, 0) otherwise; e_1 = (t' x b) / |t' x b|; e_2 = t' x e_1 (cross products of 3-vectors). For k = 0, ..., 179: alpha_k = pi (k + 1/2) / 180 and n_k = cos(alpha_k) e_1 + sin(alpha_k) e_2. The shape point is (h_1, h_2) = (|n_k . S Phi_g v_1|, |n_k . S Phi_g v_2|): S Phi_g v_j is a complex 3-vector, n_k is real, and the modulus of their product is taken.
4. **Excursion of a ray.** For a ray with the mode squares s_1, s_2 (the rays of step R4-6): A = 2 x the largest of sqrt(s_1) h_1 + sqrt(s_2) h_2 over all shape points of all phases. (The largest value is attained at a vertex of the upper convex hull of the points; a code may use that.)
5. **E_perp** is the level of the values A by the level rule with the share 1/2.

Meaning: A is the largest lowest-order distance of the neighbour's shape from the shape curve of the orbit over all times, per unit rho. The count of turning points is kept (section 4.2).

### R4-10. The two registered forms

    P_R = min(rho_geo, 1.41 / E_perp)        (form R)
    P_V = min(rho_res, 1.41 / E_perp)        (form V)

1.41 / E_perp is called the cap. **Flag "the cap is the smaller radius"** (one per form): 1 when 1.41 / E_perp is strictly below the base radius of the form, 0 otherwise. When the two are equal the flag is 0. When the base radius is +infinity the form is the cap and the flag is 1.

The cap is an empirical limit with one tuned constant; no mechanism is claimed for it. Both base radii are empirical as well: the series behind them is used outside the range in which its neglected terms are small.

### R4-11. The comparator rho_S2

rho_S2 uses no cloud.

1. kappa_j = sum over the phases g of w_g |Pi_g q_j,g|^2 / 4, with the complex 12-vector q_j,g = W^-1 J Phi_g v_j and |.|^2 the sum of the squared moduli of its entries. kappa_exact = kappa_1 + kappa_2. (kappa_j is the mean of s_j over all directions and phases.)
2. For each of the 20 vectors k of step R4-7 and each mode j = 1, 2: y = k_1 omega_1 + k_2 omega_2; n_0 = the whole number nearest to y (an exact half goes to the even number); d = n_0 - y; a = tau_1j k_1 + tau_2j k_2. The pair (k, j) is admissible when a is not 0 and (d / a) sigma_j >= 0.
3. rho_S2 = sqrt(Z / (2 pi kappa_exact)), with Z the smallest |d / a| over the admissible pairs. If no pair is admissible, rho_S2 has no value.

A pair with d = 0 exactly is admissible by point 2 when a is not 0; then Z = 0 and rho_S2 = 0, which is what the library returns. [A1.16]

The primitive-orbit rule (K and m) is not used here: rho_S2 is the estimate of rounds 1 and 2 as round 3 registered it.

### R4-12. Two further flags, per orbit

**Flag "ill-conditioned"** (one per form). Every level of steps R4-8 and R4-9 is read a second and a third time with the shares 0.45 and 0.55 in place of 1/2. This gives, for each form, P_0.45 = min(base radius at the share 0.45, 1.41 / E_perp at the share 0.45) and P_0.55 likewise. The level falls when the share grows, so P_0.55 >= P_0.45. The flag is 1 when P_0.55 / P_0.45 is above 1.5. Such an orbit is listed and counted; it stays in every statistic.

**Flag "a sign-definite line carries the level of rho_geo"** (one per orbit; it concerns form R, every line counted, the fractions of form R). Among the rays whose level lies between the level read at the share 0.55 and the level read at the share 0.45, both ends included: for each line, the weight of those rays whose level that line gives (for a ray on which two lines give the same largest value, the line that comes first in the list of step R4-7). The carrier is the line with the largest such weight (the first in the list on a tie). The flag is 1 when the carrier is a sign-definite line, 0 otherwise. If rho_geo is +infinity the flag has no value.

The same construction with the lines and the fraction of form V names the carrier of rho_res; it is reported and carries no flag.

The share of the weight that is reported with a carrier is the weight of the rays of the band whose level that line gives, divided by the weight of all rays of the band. [A1.17]

### R4-13. The second cloud

Steps R4-6 to R4-10 are done a second time with seed = 2 in point 1 of step R4-6 and everything else unchanged (the same phases, weights, projectors, lines and shape points). This gives rho_geo, rho_res, E_perp, P_R and P_V of the second cloud. The tolerance rule of the protocol uses them as one of its evaluations. The registered forms are those of the cloud with seed 1.

The flags and the carriers of step R4-12 are not formed for the second cloud: for it the library returns rho_geo, rho_res, E_perp, P_R, P_V and the two flags "the cap is the smaller radius" of step R4-10, and nothing else. [A1.18]

## 4. The rule, ties and undefined cases

### 4.1 The rule

For each form, with P the radius of that form: "at least half of a cloud of neighbours at distance rho is regular over the horizon" exactly when the orbit is linearly stable, in scope, and rho <= P. A distance equal to P counts as "regular". A linearly unstable orbit gets "not regular" at every distance. For a linearly stable orbit out of scope the rule makes no statement. The scope conditions, the label "regular" and the horizon belong to the protocol and are not defined here.

### 4.2 Ties and undefined cases

The two forms share their inputs, the period, the lines and the cap. **Every case below that ends in an abstention is an abstention of both forms.** "Counted" means that the pipeline counts the orbit under that reason.

| No. | Case | What is done |
|---|---|---|
| 1 | An entry of section 2.1 is missing, or a mass, the state, T, theta, ell, u, an angle, an entry of tau or A_u is not a finite number; or a mass, T, ell or u is not positive | both forms abstain; counted |
| 2 | A Krein sign that is not +1 or -1; an action unit that is not positive | both forms abstain; counted |
| 3 | K and m have no agreed value (the calculations of the pipeline disagree), or are not whole numbers with K >= 1 | both forms abstain; counted. rho_S2 and kappa_exact, which do not use K and m, are still computed |
| 4 | The eigenvalue miss of step R4-4 is above 1e-4 (the stored angles are not eigenvalue angles of this record) | both forms abstain; counted |
| 5 | Two eigenvalues of M_T are equally near to exp(2 pi i omega_j) | the one that the eigenvalue routine lists first is taken. This cannot be fixed by a text; for an orbit whose twist status is "ok" the two angles differ by at least 1e-4 turns, and for an orbit in scope each lies at least 0.003 turns from 0 and from 1/2, so the eigenvalues concerned are separated. Not observed |
| 6 | Omega(Re v_j, Im v_j) = 0 for a chosen eigenvector | the vector cannot be scaled; the computation fails and the orbit is counted as "prediction failed". Not observed |
| 7 | The signs of Omega(Re v_j, Im v_j) differ from the stored Krein signs | the stored signs are used; the orbit is reported apart (flag). Not observed on 855 development orbits and 24 stand-in orbits |
| 8 | The conditions of step R4-5 have rank below 8 at a phase (the rank rule of that step) | both forms abstain ("relative equilibrium"); counted |
| 9 | The projection y of a ray has the length 0, or a mode square is not finite | the ray has no direction; both forms abstain; counted. Not observed |
| 10 | k . omega equals an admitted whole number exactly for a vector of order 4 or less (d = 0 in step R4-7) | the pair is skipped in the list of lines; the orbit sits on a resonance line and is out of scope; both forms abstain; counted |
| 11 | (g . a) <= 0 for a line and a ray | the ray never reaches that line (step R4-8) |
| 12 | Rays of less than half of the weight have a positive level (lambda <= 0) | the base radius is +infinity, "no limit found"; the form is then the cap, and its flag "the cap is the smaller radius" is 1; counted and reported apart, per form |
| 13 | No line is left for form V after the sign rule | this cannot happen while d is not 0 for the single-mode vectors: (1, 0) and (0, 1) are never sign-definite, and each gives two lines. If the list of form V is empty all the same, every level is -infinity, rho_res is +infinity, and case 12 applies |
| 14 | Equal levels of two rays | the sort keeps the order of the rays (step R4-8) |
| 15 | Every phase is a turning point, or there is no shape point (relative equilibrium) | the cap is not defined; both forms abstain; counted |
| 16 | E_perp, read at the share 0.5, 0.45 or 0.55, is not a positive finite number | the cap is not defined; both forms abstain; counted |
| 17 | More than 8 turning points among the 2,048 phases | E_perp is used as it is; the orbit is reported apart |
| 18 | The base radius equals the cap | the form is the common value; the flag "the cap is the smaller radius" is 0 |
| 19 | The base radius and the cap are both defined and the base radius is +infinity | the form is the cap (case 12). A form is never +infinity |
| 20 | P_0.55 / P_0.45 above 1.5 | the flag "ill-conditioned" is 1; the orbit stays in every statistic |
| 21 | Two lines carry equal weight in the carrier rule, or two lines give the same largest value for a ray | the line that comes first in the list of step R4-7 |
| 22 | The second cloud gives no value (case 9 for a ray of the second cloud) while the registered cloud does | the forms keep their values; the radii of the second cloud have no value; the protocol decides what the tolerance rule does then. Not observed |
| 23 | No admissible pair for rho_S2, or kappa_exact not positive | rho_S2 has no value; the forms are not affected |
| 24 | The integration or the linear algebra raises an error | the orbit is counted as "prediction failed" |

"Reported apart" means listed and counted; the orbit stays in every deciding statistic.

**More than one case, and where each case is decided.** An orbit to which more than one case of an abstention applies is counted under the first of them in this order: 1, 2, 4, 8, 3, 9, 10, 15, 16. [A1.19] The library decides the cases 1 and 2 before anything is integrated, case 4 after step R4-4, case 8 after the rank rule of step R4-5, case 3 after kappa_exact, rho_S2 and the shape points of step R4-9 are formed, case 9 after the rays of the registered cloud, and the cases 10, 15 and 16 after both clouds; an error of case 6 or case 24 that is raised before the point at which an abstention would be decided makes the orbit "prediction failed". "Prediction failed" is not an abstention: the library raises an error and returns no result, and the pipeline counts the orbit apart from the abstentions. [A1.20]

**rho_S2 in an abstention.** rho_S2 and kappa_exact are returned whenever the projectors of step R4-5 exist, also when the forms abstain by case 3, 9, 10, 15 or 16. In the cases 1, 2, 4 and 8 the library returns neither. [A1.21]

**What a number is in the cases 1 to 3.** A number is a JSON number (in a program: a whole number or a floating-point number). A text, also one that reads as a number, a truth value (true or false) and a list in the place of one number are not numbers and are never read as numbers; null in the place of a number counts as a missing entry. An entry of the table of section 2.1 that is not a number, or is not a list where the table gives several numbers, or is a list of another length than the table gives, is case 1. A Krein sign that is anything other than the number +1 or -1 (a text, a truth value, null, a number that is not finite) is case 2. A K or an m_j that is not a number or has no whole value, and an m that is not a list of two, is case 3; null for K or for m is the "no agreed value" of case 3. A whole number (K, m_1, m_2, a Krein sign) may be given as a floating-point number with a whole value (3.0, -1.0). None of these is an error: the library returns an abstention. [A1.22]

**A state or a flow that is not finite.** If the integration returns, without an error, a state X_g or a carried mode vector Phi_g v_j that is not finite at a phase, both forms abstain under a reason of its own ("a non-finite state or flow along the orbit"), decided after case 2 and before case 4. Not observed, and not run. [A1.23]

**The second cloud without E_perp.** A second cloud whose E_perp, read at the share 0.5, 0.45 or 0.55, is not a positive finite number is treated like case 22, except that its two base radii, which do not use E_perp, are returned: E_perp, P_R, P_V and the two flags of that cloud have no value, and the forms keep their values. In case 22 itself no radius of the second cloud is returned, the base radii included. [A1.24]

**Cases that did not occur.** On the 855 in-scope development orbits and the 24 stand-in orbits of section 6, the library met none of the cases 1 to 10, 12, 13, 15, 16, 17, 22, 23 and 24. The branches of the cases 1 to 4, 8, 12, 13, 16 and 20 were run with made-up or altered inputs (`test_r4_rule.py`), the cases 1 to 3 also with entries that are not numbers. The branches of the cases 6, 9, 22, 23 and 24 are reached through the whole prediction by checks of `test_r4_rule.py` (case 6 with a rotation of 0 in place of the stored one, case 23 with a twist matrix of 0, case 24 with two bodies at one place, the cases 9 and 22 with the function that forms the rays replaced by one that returns a ray without a direction). The branches of the cases 10, 15 and 17 were not run through the whole prediction (for case 10 the test "sits on a line" was run alone). [A1.25] Case 20 occurred: the flag "ill-conditioned" is 1 for form R on 8 and for form V on 6 of the 855 development orbits, and on no stand-in.

## 5. Constants, and where each comes from

| Number or choice | Value | Where it comes from |
|---|---|---|
| fine time steps N; phases | 32,768; 2,048 | round 3 |
| directions per phase D; seed | 1,024; 1 | design run of round 4 (scout "rule"); not tuned on outcomes |
| seed of the second cloud | 2 | design run of round 4 |
| the share that defines a level | 1/2 | round 3 |
| the factor (1 - 1e-12) of the level rule | | round 3 |
| largest order of a line | 4 | round 3, chosen with outcomes in view |
| fractions of form R | 0.25, 0.25, 0.5, 1 for the orders 1 to 4 | round 3: 0.25 and 0.5 tuned on 137 orbits of the opened catalogue family; 1 set by choice |
| fraction of form V | 0.25 for every order | the round-3 value of orders 1 and 2; its use for orders 3 and 4 was chosen in the design run of round 4 with all seven development families in view |
| lines left out by form V | the sign-definite lines | design run of round 4; found on set U of round 3. The physical reason given there is stated from memory, not checked against a source |
| cap constant | 1.41 | round 3, tuned on 24 elliptic Lagrange orbits |
| shape directions per phase; turning-point floor | 180; 1e-6 | round 3 |
| reported apart above this many turning points | 8 | round 3 |
| largest admitted eigenvalue miss | 1e-4 | round 3 |
| rank rule | smallest singular value at most 1e-9 times the largest, rows of unit length | the threshold of the basis function of round 3 |
| shares of the flags | 0.45 and 0.55 | design run of round 4 |
| factor of the flag "ill-conditioned" | 1.5 | design run of round 4 |
| generator constants | 9E3779B97F4A7C15, BF58476D1CE4E5B9, 94D049BB133111EB; shifts 30, 27, 31 | the published SplitMix64 output function (from memory, not checked against a source; the text fixes the numbers whatever their origin) |

Nothing is tuned for round 4 in this text.

## 6. Tolerances measured so far

All numbers of this section are from the library `r4_rule.py` (version "r4_rule 1.0 (27 December 2026)") on development orbits, at the registered cloud unless said otherwise. Version "r4_rule 1.1 (27 December 2026)" of the library, which amendment 1 made, returns on these 879 orbits the value of version 1.0 in every cell of the two per-orbit tables that is not a CPU time (section 11.4). [A1.26] Differences are relative, |a / b - 1|. Tables: `results/132_round4_rule/dev_tables.md`, `dev_tolerance_tables.md`, `standin_tables.md`. The orbits are the 855 in-scope development orbits of rounds 1 to 3 (thirteen sets, seven families) and 24 stand-in orbits: elliptic Lagrange solutions, a seen family, with one heavy body and two light ones (12 with light masses of 3e-5 to 3e-4 of the total, 12 with 0.005 to 0.05). No orbit of a round-4 test family is among them.

**The same text, other ways of computing.**

| What is changed | orbits | P_R: largest | P_V: largest | E_perp: largest |
|---|---|---|---|---|
| the directions written in one of three bases of the reduced normal space in place of the projector | 130 development (10 per set) | 4.7e-12 (largest of all radii and bases) | same | same |
| the same | 24 stand-ins | 2.8e-12 | same | same |
| integrator tolerance 1e-15 in place of 1e-18 | 855 development | 2.6e-06 | 2.6e-06 | 5.1e-06 |
| the same | 24 stand-ins | 2.9e-11 | 2.9e-11 | 2.9e-11 |
| every coordinate of the starting state changed by a relative 1e-13 | 855 development | 1.1e-05 | 1.1e-05 | 2.1e-05 |
| the same | 24 stand-ins | 4.0e-09 | 4.0e-09 | 4.0e-09 |
| two calls of the library (24 stand-ins, 1 development orbit); a call in another process (13 development orbits) | | 0 (equal to the last digit) | 0 | 0 |

- The larger differences belong to the opened catalogue family and to the equal-mass set (largest per set with the starting state changed: 1.1e-05 in set A, 4.5e-06 in devA, 8.5e-06 in devR2b; every other set below 2e-08). There a change of the starting state in the 13th digit grows along the orbit; this is a property of those orbits.
- The flags of this text (the cap is the smaller radius, per form; a sign-definite line carries the level of rho_geo) came out the same under each of these changes on every orbit on which they were compared: on the 855 development orbits for the integrator tolerance and the starting state, on the 130 sampled development orbits and the 24 stand-ins for the bases.
- A second code written from the words of the scout's steps, by the author of that library, agreed to 4.4e-06 at most on 130 development orbits, at 256 directions per phase (`results/130_round4_design/rule/REPORT.md`, section 2.2). It is not the independent second code that the freeze needs.
- This library returns the numbers of the scout's library, at 256 and at 1,024 directions per phase, to 2.95e-14 at most on all 855 orbits.

**The independent second code (experiment 136), measured on 27 December 2026 before amendment 1.** [A1.27] By the record of `LOGBOOK.md` entry 27, an agent that read only this text as it stood before the amendment (SHA-256 `448a44e3b669532e757c1d23b96d60b304f2f7cbdace0fc14c471c2362281b60`) and the exported input rows wrote a second code (`experiments/136_round4_second_code/code/r4second.py`, version 1.1). A further agent compared its tables with those of the library, version 1.0 (`results/136_round4_second_code/compare/REPORT_round2.md`). What follows are the measured figures of that comparison, with the limits that it stated:

- **With the directions of this text** (step R4-6 as written; seed 1 against seed 1 and seed 2 against seed 2) on the 855 development orbits and the 24 stand-ins, 879 orbits: the largest relative difference is 6.9e-06 for any quantity of a cloud (the cap and E_perp of orbit A#025, seed 1), 3.5e-06 for a form (P_R of A#025) and 3.4e-06 for rho_S2. No orbit is beyond 1e-4. Both codes return a radius for both forms on 879 of 879 orbits; every flag, carrying line, count of lines, Krein sign and count of turning points is equal on 879 of 879. The count of hull vertices differs on 873 orbits and enters no radius (section 7).
- **With the second code's own directions** (its own standard normal numbers, tolerance (b) below) against the registered cloud of the library: median 0.064 % for P_R and 0.059 % for P_V on the development orbits; largest 1.101 % on one orbit, H#039, for both forms; 0.64 % at most on every other orbit.
- **Limits.** Both codes integrate with the same Taylor integrator package (heyoka) at the tolerance 1e-18, with separately written equations; another integrator (DOP853) was tried by the author of the second code on 12 orbits only (1.2e-06 at most), and the comparison did not repeat it. The 1.101 % is set by one orbit with one stored seed; it is the sampling error of an orbit that both codes flag ill-conditioned, and it is not a bound on what another seed or another ill-conditioned orbit can show. The second code was not reviewed line by line. The cases 5, 6, 8, 9, 10, 13, 15, 16, 17, 21 and 22 of section 4.2 were run through neither code in that comparison. Nothing was measured on an orbit of a round-4 test family.
- **On made-up rows** (51 altered copies of development rows) the two codes gave the same outcome on 45. The 6 others held a text or a truth value in the place of a number, or an m that is not a pair; the library, version 1.0, read them as numbers or raised an error. Version 1.1 abstains on them as section 4.2 says (section 11.2).
- The comparison was made with the text before the amendment and the library before its repair. The second code has not yet been brought to the amended text; the comparison is to be made again after that (decision 7 of `LOGBOOK.md` entry 27).

**Another cloud: the sampling error of the directions.**

| Comparison | orbits | quantity | median | 99 % point | largest | orbits above 0.5 % | above 1 % |
|---|---|---|---|---|---|---|---|
| second cloud (seed 2) against the registered cloud | 855 development | P_R | 0.061 % | 0.23 % | 0.48 % | 0 | 0 |
| | | P_V | 0.064 % | 0.25 % | 0.48 % | 0 | 0 |
| | | E_perp | 0.066 % | 0.18 % | 0.20 % | 0 | 0 |
| second cloud against the registered cloud | 24 stand-ins | P_R, P_V | 0.16 % (light class), 0.11 % (medium class) | - | 0.22 % | 0 | 0 |
| a third seed against the registered cloud | 24 stand-ins | P_R, P_V | 0.03 %, 0.04 % | - | 0.13 % | 0 | 0 |
| the first 256 directions of each phase against all 1,024 | 24 stand-ins | P_R, P_V | 0.02 %, 0.05 % | - | 0.08 % | 0 | 0 |

**Another number of phases** (24 stand-ins; the registered cloud has 2,048 phases; not part of the definition, measured to see what the fixed number of phases costs).

| Phases x directions per phase | P_R: largest | P_V: largest | E_perp: largest |
|---|---|---|---|
| 1,024 x 2,048 | 0.18 % | 0.18 % | 0.18 % |
| 4,096 x 512 | 0.19 % | 0.19 % | 0.20 % |
| 64 x 4,096 | 0.71 % | 0.71 % | 0.71 % |
| 32 x 4,096 | 0.44 % | 0.44 % | 0.44 % |

- With 1,024 or 4,096 phases at the same number of rays the radii move by no more than they do with another seed. On these orbits the number of phases is not what limits the accuracy.
- The last two rows give a Lagrange orbit, which is one revolution, as few phases per revolution as a record of 32 or 64 revolutions has on the 2,048 registered phases; the horseshoe records of round 4 are 33 to 66 revolutions long. These two clouds have an eighth of the registered number of rays, so part of the 0.4 % to 0.7 % is sampling error. How far a Lagrange orbit stands in for a horseshoe orbit in this respect is not known.

**What the stand-in orbits showed besides.**

- The library ran on all 24 without an error and without an abstention.
- The 12 stand-ins with light masses of 3e-5 to 3e-4 are linearly stable with twist status "ok" and are out of scope: their slower angle lies between 0.0005 and 0.0012 turns per period, within 0.003 of 0, and makes 0.9 to 2.4 turns in 2,000 periods. The rule makes no statement about them; they were run for the arithmetic only. Two further draws of that class were linearly stable with twist status "failed" in the frozen preparation; the prediction is not asked for such an orbit.
- **On all 12 of them the cap is the smaller radius for both forms, by a factor 20 to 40** (rho_geo is 19.9 to 39.4 times 1.41 / E_perp and rho_res 20.0 to 39.7 times; E_perp lies between 3,655 and 7,520). The two forms are then one number. The scale ell of an orbit with one heavy and two light bodies is small against its pair distances (it is of the order of the root of the light mass share), and the shape of step R4-9 is measured in units of ell. The cap constant was tuned on Lagrange orbits whose two lighter masses together hold about 0.003 to 0.05 of the total mass; in these stand-ins they hold 0.00014 to 0.00036. Whether the cap has the right size at such masses was not measured: no neighbour of a stand-in was integrated.
- On the 12 stand-ins with light masses of 0.005 to 0.05 (all in scope) the cap is the smaller radius on 7 for form R and on 5 for form V.

**CPU time per orbit** (one process of the campaign's machine, other jobs running beside it; the frozen preparation is not included).

| What | orbits | median CPU seconds | largest |
|---|---|---|---|
| both forms on the registered cloud, with all flags and rho_S2 | 855 development | 1.93 | 2.43 |
| the same and the second cloud (one call of the library) | 855 development | 3.62 | 4.53 |
| the same and the second cloud | 24 stand-ins | 3.39 (light class), 3.47 (medium class) | 3.82 |
| parts, medians: one period with its flow matrices; projectors, kappa and shape points; one cloud with both forms | 855 development | 0.01; 0.19; 1.70 | |

An earlier run of the same computation, with more other jobs on the machine, gave medians of 2.12 and 3.98 seconds and largest values of 2.71 and 4.85; the radii of the two runs are equal to the last digit.

**Tolerances that these measurements support.** The coordinator fixes the tolerance of the protocol after the independent second code has run (decision 5 of `LOGBOOK.md` entry 25). What is measured so far supports:

- (a) for a code that follows this text with its own integrator, its own way of forming Pi and its own implementation of step R4-6: **a relative 1e-4** for rho_geo, rho_res, E_perp, P_R and P_V. The largest difference measured under the two changes that such a code cannot avoid is 2.1e-05 (E_perp, one orbit of the opened family), a margin of a factor 5; for P_R and P_V it is 1.1e-05, a margin of a factor 9.
- (b) for a code that replaces points 1 and 2 of step R4-6 by its own standard normal numbers, at least 1,024 directions per phase and other numbers at each phase: **1 %**. The largest difference between two clouds of this text's generator is 0.48 % on 855 development orbits and 0.22 % on the 24 stand-ins. (That is the difference of two estimates, which has about 1.4 times the spread of one estimate.)
- The independent second code with its own directions (experiment 136) differed from the registered cloud by 1.10 % on one development orbit (H#039, flagged ill-conditioned for both forms, factors 1.84 and 3.32), by 0.64 % at most on every other orbit, and by 0.37 % at most on the orbits without the flag. On H#039 two clouds of this text's generator differ by up to 1.25 % among the seeds 1 to 18. The 1 % of (b) is therefore not a bound for an orbit that carries the flag ill-conditioned. [A1.28]
- Decision 8 of `LOGBOOK.md` entry 27 set the tolerances of the protocol from the comparison above: 1e-4 for a code that follows this text, and 1.11 % for a code with its own directions (the 1.101 % of H#039 rounded up); both are to be read again by the same rule after amendment 1. Not measured: anything on an orbit of a round-4 test family. [A1.29]

## 7. Worked numbers

The numbers of sections 7.1 and 7.2 were written by `experiments/132_round4_rule/r4_worked.py`, which forms the intermediate values from the formulas of this text in plain linear algebra and stops if one differs from the library by more than a relative 1e-9. The same numbers with 17 significant digits, and the full state and vectors, are in `results/132_round4_rule/worked_examples.json`. Both orbits are generated orbits of earlier development sets; they are not test orbits of any round. A second code should reproduce the whole-number columns exactly, u_a to the last digit, and every other number to the tolerance of section 6.

Two notes on what is printed below. The count of hull vertices is that of the library's working list (the upper hull, from the smallest to the largest h_1, of the points that are left when the points of each phase are reduced to those that no other point of the same phase exceeds in both coordinates). This text does not define the count; it enters no radius, and a second code need not find it. In the tables of the rays the column "z after the three steps" holds the final z of point 1 of step R4-6, after the last xor with the shift by 31 bits. [A1.30]

### 7.1 Orbit A: an elliptic Lagrange solution (development set devL, row 047 of its in-scope orbits)


**Inputs** (field `orb` of the preparation row, then field `twist`, then K and m).

| Input | Value |
|---|---|
| masses m_1, m_2, m_3 | 0.98491027995324287, 0.0096810569108423082, 0.0054086631359148282 |
| state0: q_1 (x, y), q_2, q_3 | -0.010419210660143292, -0.0039404493618014815, 0.83083099945462457, -0.0039404493618014815, 0.41020589439724064, 0.72460360353658415 |
| state0: v_1 (x, y), v_2, v_3 | 0.0054973426376909197, -0.014535898257782289, 0.0054973426376909197, 1.1590969096806711, -1.0108984837518726, 0.57228050571144451 |
| period T | 6.2831853071795862 |
| relative_rotation theta | 0 |
| ell | 0.12441133016312038 |
| u | 0.12212445279835654 |
| omega_1, omega_2 | 0.057953195435976837, 0.3687855249093282 |
| sigma_1, sigma_2 | -1, -1 |
| tau_11, tau_12, tau_21, tau_22 | 15.914023916986826, -141.51086434809309, -141.51086434809309, 754.01665851252596 |
| action_unit A_u | 0.046854912833861631 |
| K; m_1, m_2 | 1; 0, 0 |

**R4-1, R4-2.** M = 1. Diagonal of W: position places of body 1, 2, 3: 7.976978137, 0.7908633557, 0.5911327669; velocity places: 8.126353388, 0.8056729001, 0.6022021974. g_0 = 0.33849077523613202, g_1 = 0.33849077772502123, sigma_1 = 2.9542902480162034, s_1 = 9.0157783447760115e-05, s_N = 2.2904294405053962. Sum of g(X_g) over the 2,048 phases: 894.15546453889215.

| Phase g | stretched time S_g = g s_N / 2,048 | step j with s_j <= S_g < s_(j+1) | f_g | t_g | w_g |
|---|---|---|---|---|---|
| 1 | 0.0011183737502467755 | 12 | 0.00037855934163325526 | 0.0023785584932456468 | 0.00037855962596830393 |
| 2 | 0.002236747500493551 | 24 | 0.00075711953939352214 | 0.0047571223656959543 | 0.00037856091090216848 |
| 1000 | 1.1183737502467754 | 15902 | 0.48531589577110978 | 3.0493297056497366 | 0.0006115720445641589 |
| 2047 | 2.2893110667551495 | 32755 | 0.99962144065836678 | 6.2808067486863406 | 0.00037855962596830447 |

**R4-3.** State at phase 1000 (t = 3.0493297056497366): q = (0.01468020645909255, 0.004440019413638403, -1.1409004425865916, 0.082981455334083076, -0.63112899682056001, -0.95705146082141213), v = (-0.0031294922834082224, 0.010845867891643718, -0.071811082545481048, -0.83887803183463749, 0.69841219595129733, -0.47349608391076492). First row of Phi at that phase: 0.9311868578, -0.05934093212, 0.04637569007, -0.002279863886, 0.02243745218, 0.06162079601, 3.043907517, -0.07805590258, 0.02804972115, 0.03799474343, -0.02262753266, 0.04006115914. Trace of that Phi: 6.68322744. Trace of M_T = R(-theta) Phi_T: 8.51093816.

**R4-4.** Targets exp(2 pi i omega_j): 0.934433716281+0.356137094216i; -0.678964636447+0.734170976309i. Eigenvalues chosen: 0.934433716281+0.356137094216i; -0.678964636455+0.734170976301i; largest distance 1.16e-11. Signs of Omega(Re v_j, Im v_j): -1, -1. The mode vectors, each multiplied by the complex number of modulus 1 that makes its largest component real and positive (a mode vector is fixed up to such a factor, which changes no later number):

| Place | v_1 | v_2 |
|---|---|---|
| q_1,x | -0.0569510791399-0.0441376495875i | -0.181117795203+0.00386821365252i |
| q_1,y | -0.0504239846103+0.0254828838707i | -0.104470486478-0.0180697856542i |
| q_2,x | -1.54566339301+4.49038004962i | 0.00862743838463-1.78882097812i |
| q_2,y | 7.58268348945+2.59252213041i | 21.2717247365+0.578360163963i |
| q_3,x | 13.1373237317+0i | 32.9658644245+2.49744418568i |
| q_3,y | -4.39023266983-9.28079773373i | -19.0506820434+2.25526709255i |
| v_1,x | 0.00910802970962+0.0507600969068i | 0.117436963824-0.00640912536176i |
| v_1,y | -0.0492273665875+0.0108662550633i | -0.201914675629-0.0111009307586i |
| v_2,x | -4.80052325804-1.62467992325i | -23.7636282643-0.652037635192i |
| v_2,y | 1.70162299607-5.0250029489i | -0.0759006405921+1.1293623126i |
| v_3,x | 6.93397718241-6.33530349276i | 21.1498039059+2.33418621041i |
| v_3,y | 5.91847366659+7.01560667681i | 36.9042465958+0i |

**R4-5, R4-6.** Smallest ratio, over the phases, of the smallest to the largest singular value of A (rows divided by their lengths): 0.03545. Two rays:

*Ray (g = 0, k = 0).*

| a | counter c | z after the three steps | u_a | n_a | Pi_aa | y_a | d_a |
|---|---|---|---|---|---|---|---|
| 0 | 1099511627777 | 1816945705467351922 | 0.098496824057795529 | 2.066020906400027 | 0.0035108109562383971 | -0.011536580930014369 | -0.00090755067623814298 |
| 1 | 1099511627778 | 837419315772622792 | 0.045396592072100062 | 0.60582139538148327 | 0.0035108109562385081 | 0.0018317964456838192 | 0.00014410232226480868 |
| 2 | 1099511627779 | 4580539516616893266 | 0.24831154475358691 | -0.37687868791088963 | 0.3571752375403785 | 0.074182301007611667 | 0.058861458162236049 |
| 3 | 1099511627780 | 13166404999472472597 | 0.71375224521260305 | -1.6260703057780646 | 0.35717523754038738 | 0.09153498623660894 | 0.072630299809575485 |
| 4 | 1099511627781 | 4866315414049237611 | 0.26380348719559404 | 1.1154275158709777 | 0.63931395150334913 | 0.056432314731539313 | 0.0599066453464513 |
| 5 | 1099511627782 | 16043478180926773137 | 0.86971869489922971 | -1.1920247884306461 | 0.63931395150334658 | -0.14718160021582705 | -0.15624303145454593 |
| 6 | 1099511627783 | 13868526191935747231 | 0.75181431132344279 | -0.052562107459108276 | 0.0035108109562388412 | 0.020828914943928904 | 0.0016084335062017234 |
| 7 | 1099511627784 | 4816153298360734956 | 0.26108419345529682 | 0.7535045114463067 | 0.0035108109562382861 | -0.09135181873256068 | -0.0070542957469200357 |
| 8 | 1099511627785 | 8016117574126780142 | 0.43455460443837429 | -0.68217093172338172 | 0.35717523754039526 | -0.90301128703144373 | -0.7033420653653869 |
| 9 | 1099511627786 | 12200688774698981594 | 0.66140066376740725 | -1.0961341890786687 | 0.35717523754036307 | 0.27876377113885475 | 0.21712495663968256 |
| 10 | 1099511627787 | 2395960807951123183 | 0.12988529565853663 | 1.9510687827391839 | 0.63931395150334147 | 0.92704510425676823 | 0.96603018831354937 |
| 11 | 1099511627788 | 771603348668714496 | 0.041828701346185493 | 0.52491687268953191 | 0.63931395150334902 | 0.85978554697962328 | 0.89594216079042477 |

|y| = 1.5935578371884294; trace of Pi = 4; s_1 = 0.0094945161795643631, s_2 = 0.027915421828258843; weight of the ray w_g / 1,024 = 3.6968671646155029e-07. a_1 = -1.2732027646651589, a_2 = -3.7434232114989197. Level in form R: 8166.8680102823137 (line 1,-3,-1); in form V: 13969.336074864283 (line 0,3,1). Excursion A = 137.99957741624331.

*Ray (g = 1000, k = 5).*

| a | counter c | z after the three steps | u_a | n_a | Pi_aa | y_a | d_a |
|---|---|---|---|---|---|---|---|
| 0 | 1116288843857 | 3389757727110808198 | 0.18375913459665322 | -1.2763803643294145 | 0.0035108109562388412 | 0.067700443794552173 | 0.0039560522010633316 |
| 1 | 1116288843858 | 6861208478654037322 | 0.37194685692163348 | 1.3263152059833452 | 0.0035108109562389522 | -0.072122520763694159 | -0.0042144547512760573 |
| 2 | 1116288843859 | 1586279549674589024 | 0.085992386696325862 | -2.1081062360899545 | 0.35717523754039238 | -0.97142447147445377 | -0.57255404379478192 |
| 3 | 1116288843860 | 8306847652123055023 | 0.45031511354689641 | 0.68035367583865969 | 0.35717523754039371 | -0.22764080243972939 | -0.13417065947672463 |
| 4 | 1116288843861 | 9237283088309318739 | 0.50075411961042859 | -0.58654789805939711 | 0.63931395150335724 | 0.38607072730669684 | 0.30443230799818433 |
| 5 | 1116288843862 | 6144544667350361817 | 0.33309643386377413 | 1.0194320568145434 | 0.63931395150335391 | 1.277805228382479 | 1.0076008548029518 |
| 6 | 1116288843863 | 7668497206400527272 | 0.41571006654392367 | -1.127346757038121 | 0.0035108109562389522 | 0.072035555537028131 | 0.0041319980236466138 |
| 7 | 1116288843864 | 7599249293265969440 | 0.41195612965089495 | 0.69614921077063341 | 0.0035108109562387302 | 0.034408525254183364 | 0.0019736914262262909 |
| 8 | 1116288843865 | 12191497963672630314 | 0.6609024289033234 | -0.64461531398052907 | 0.35717523754039671 | -0.06272864993939696 | -0.036292433071418079 |
| 9 | 1116288843866 | 6922419865108997749 | 0.37526513283039936 | 0.64247118201268127 | 0.35717523754039238 | -0.80276672407874894 | -0.46445057615199209 |
| 10 | 1116288843867 | 1560869052522487476 | 0.084614880885513555 | -2.0431119107581917 | 0.63931395150335735 | -0.88815286584413766 | -0.68747084571570227 |
| 11 | 1116288843868 | 8035851004119307857 | 0.43562435582179876 | 0.87463362718928406 | 0.63931395150335457 | 0.60968153299199845 | 0.47192132708471135 |

|y| = 2.1453151527065915; trace of Pi = 4; s_1 = 0.049333366313051796, s_2 = 0.059219334429255865; weight of the ray w_g / 1,024 = 5.9723832476968643e-07. a_1 = -6.6155428240998102, a_2 = -7.9412388046948061. Level in form R: 15656.054108200004 (line 1,-3,-1); in form V: 26705.808796712387 (line 0,3,1). Excursion A = 221.44722829027458.

Weighted mean of s_1 and of s_2 over the 2,097,152 rays: 0.0172661159, 0.05214300845 (compare kappa_1 and kappa_2 below: the mean of s_j over the cloud estimates kappa_j).

**R4-7.** 33 lines, 11 of them sign-definite (left out by form V). In the order of the text:

| No. | k_1 | k_2 | n | d | order | class | g_1 | g_2 |
|---|---|---|---|---|---|---|---|---|
| 1 | 0 | 1 | 0 | -0.3687855249093282 | 1 | single-mode | 17.97922848 | -95.799272 |
| 2 | 0 | 1 | 1 | 0.63121447509067186 | 1 | single-mode | -10.5043206 | 55.97049213 |
| 3 | 0 | 2 | 1 | 0.2624289501813436 | 2 | single-mode | -50.53161406 | 269.2491418 |
| 4 | 0 | 3 | 1 | -0.10635657472798465 | 3 | single-mode | 187.0259332 | -996.5359894 |
| 5 | 0 | 3 | 2 | 0.89364342527201535 | 3 | single-mode | -22.25880824 | 118.6022875 |
| 6 | 0 | 4 | 1 | -0.4751420996373128 | 4 | single-mode | 55.81891581 | -297.4216331 |
| 7 | 1 | -3 | -2 | -0.95159662070799222 | 4 | sign-definite | -21.68680237 | 118.3470298 |
| 8 | 1 | -3 | -1 | 0.048403379292007775 | 4 | sign-definite | 426.3563443 | -2326.668825 |
| 9 | 1 | -2 | -1 | -0.32038214561732048 | 3 | sign-definite | -43.71844319 | 241.2408116 |
| 10 | 1 | -2 | 0 | 0.67961785438267952 | 3 | sign-definite | 20.60953599 | -113.7245709 |
| 11 | 1 | -1 | -1 | -0.68916767052664862 | 2 | sign-definite | -10.70295333 | 60.88484097 |
| 12 | 1 | -1 | 0 | 0.31083232947335138 | 2 | sign-definite | 23.73025171 | -134.9919556 |
| 13 | 1 | 0 | 0 | -0.057953195435976837 | 1 | single-mode | -12.86642087 | 114.4109339 |
| 14 | 1 | 0 | 1 | 0.94204680456402312 | 1 | single-mode | 0.7915213977 | -7.038375569 |
| 15 | 1 | 1 | 0 | -0.42673872034530502 | 2 | indefinite | 13.79023916 | -67.2517028 |
| 16 | 1 | 1 | 1 | 0.57326127965469498 | 2 | indefinite | -10.26552677 | 50.0625223 |
| 17 | 1 | 2 | 0 | -0.79552424525463328 | 3 | indefinite | 15.73215185 | -80.48565558 |
| 18 | 1 | 2 | 1 | 0.20447575474536672 | 3 | indefinite | -61.20680782 | 313.1338993 |
| 19 | 1 | 3 | 1 | -0.16430977016396153 | 4 | indefinite | 116.5225137 | -604.6973051 |
| 20 | 1 | 3 | 2 | 0.83569022983603847 | 4 | indefinite | -22.91014871 | 118.8929482 |
| 21 | 2 | -2 | -1 | -0.37833534105329725 | 4 | sign-definite | -38.99254771 | 221.8130821 |
| 22 | 2 | -1 | -1 | -0.7471208659626255 | 3 | sign-definite | -10.8707707 | 65.0367905 |
| 23 | 2 | -1 | 0 | 0.2528791340373745 | 3 | sign-definite | 32.11723914 | -192.1484879 |
| 24 | 2 | 0 | 1 | 0.88409360912804635 | 2 | single-mode | 1.686812789 | -14.99949586 |
| 25 | 2 | 1 | 0 | -0.4846919157812819 | 3 | indefinite | 10.60298024 | -45.5308324 |
| 26 | 2 | 1 | 1 | 0.5153080842187181 | 3 | indefinite | -9.973021896 | 42.8256941 |
| 27 | 2 | 2 | 1 | 0.14652255930938995 | 4 | indefinite | -80.32659323 | 391.7336106 |
| 28 | 3 | -1 | -1 | -0.80507406139860227 | 4 | sign-definite | -11.01442743 | 68.59098448 |
| 29 | 3 | -1 | 0 | 0.19492593860139767 | 4 | sign-definite | 45.49127678 | -283.2912995 |
| 30 | 3 | 0 | 1 | 0.82614041369206948 | 3 | single-mode | 2.707712361 | -24.07755063 |
| 31 | 3 | 1 | 0 | -0.54264511121725878 | 4 | indefinite | 8.096504535 | -28.44943564 |
| 32 | 3 | 1 | 1 | 0.45735488878274122 | 4 | indefinite | -9.606388193 | 33.75485328 |
| 33 | 4 | 0 | 1 | 0.76818721825609271 | 4 | single-mode | 3.882648322 | -34.52532954 |

**R4-8.** Form R: lambda at the shares 0.5, 0.45, 0.55 = 7387.5448512335024, 9021.8945718856248, 5975.7685403251044; rho_geo = 0.011634559225256878. Form V: lambda = 12615.764538773843, 15410.587865235053, 10201.107360622254; rho_res = 0.0089031402055990191. Weight of the rays with a positive level: 1 (form R), 1 (form V).

**R4-9.** Turning points: 2; shape points: 368,280; vertices of their upper convex hull: 856; largest h_1 over all points 179.80964282390951, largest h_2 338.60958306999282; the hull vertex of largest h_2 is (127.5167558, 338.6095831), that of largest h_1 is (179.8096428, 153.9942241). At phase 1000: t = (0.08763822402, 0.08763822402, 0.08763822402), e_1 = (0, 0.7071067812, -0.7071067812), e_2 = (-0.8164965809, 0.4082482905, 0.4082482905); point for k = 0: (159.61019117096214, 136.96943479509804); for k = 90: (110.82680847312201, 111.7335797949291). E_perp at the shares 0.5, 0.45, 0.55 = 142.56931942521098, 155.48189710355012, 130.23043543471005; 1.41 / E_perp = 0.0098899258668318033.

**R4-10. P_R = 0.0098899258668318033; P_V = 0.0089031402055990191.** The cap is the smaller radius: form R yes, form V no.

**R4-11.** kappa_1 = 0.017284450828291571, kappa_2 = 0.052178838100301841, kappa_exact = 0.069463288928593409. Smallest |d / a| = 2.0138196000193681e-05, for k = (1, -3), nearest whole number -1, mode j = 2 (d = 0.048403379292007775, a = -2403.5608398856707). rho_S2 = 0.0067927037851034438.

**R4-12.** Form R at the shares 0.45 and 0.55: 0.0090685798557046636 and 0.010826962186630266, factor 1.193898313, ill-conditioned: no. Form V: 0.0080554609558286024 and 0.0099009379978400366, factor 1.229096392, ill-conditioned: no. Carrier of the level of rho_geo: line (k_1, k_2, n) = (1,-3,-1), sign-definite, with 1.0000 of the weight of the rays between the two levels; flag "a sign-definite line carries the level of rho_geo": yes. Carrier of the level of rho_res: (0,3,1), single-mode, 1.0000.

**Second cloud (seed 2).** u_0 of ray (0, 0): 0.01758973608992781. rho_geo = 0.011620585604559339, rho_res = 0.0088927552788436361, E_perp = 142.68682825077829, P_R = 0.0098817810815856368, P_V = 0.0088927552788436361.

**A smaller cloud for a quick check** (the first 256 directions of each phase, seed 1; not a registered number): rho_geo = 0.011632801291988052, rho_res = 0.0089009454793971057, E_perp = 142.634838171772, P_R = 0.0098853829686543198, P_V = 0.0089009454793971057.

### 7.2 Orbit B: a retrograde hierarchical orbit (development set devH, row 008 of its in-scope orbits)


**Inputs** (field `orb` of the preparation row, then field `twist`, then K and m).

| Input | Value |
|---|---|
| masses m_1, m_2, m_3 | 0.55130602527679839, 0.68695162630955586, 0.3130483736904443 |
| state0: q_1 (x, y), q_2, q_3 | 1.6069326842320166, 0, -0.57286329734088526, 0, -1.5728632973408854, 0 |
| state0: v_1 (x, y), v_2, v_3 | 0, -0.51745406128351235, 0, 0.60225803912065745, 0, -0.41030910375980173 |
| period T | 4.8281846495043812 |
| relative_rotation theta | -1.5479074243103077 |
| ell | 1.2499455721112465 |
| u | 0.53053664396831757 |
| omega_1, omega_2 | 0.24031949171057318, 0.25949293296118592 |
| sigma_1, sigma_2 | +1, -1 |
| tau_11, tau_12, tau_21, tau_22 | -0.20175913592314559, -0.22376325494103694, -0.22376325494103694, -0.27846912108745442 |
| action_unit A_u | 1.0541007594587977 |
| K; m_1, m_2 | 1; 0, 0 |

**R4-1, R4-2.** M = 1.551306025. Diagonal of W: position places of body 1, 2, 3: 0.4769320712, 0.5323818437, 0.3593899133; velocity places: 1.123653073, 1.254292867, 0.8467234749. g_0 = 0.81696895891551546, g_1 = 0.81696896009394948, sigma_1 = 1.2240367132261984, s_1 = 3.7354636023748732e-05, s_N = 1.2332120860425066. Sum of g(X_g) over the 2,048 phases: 1660.7038020636564.

| Phase g | stretched time S_g = g s_N / 2,048 | step j with s_j <= S_g < s_(j+1) | f_g | t_g | w_g |
|---|---|---|---|---|---|
| 1 | 0.0006021543388879427 | 16 | 0.00049194146500562209 | 0.0023751842297948414 | 0.00049194158772808687 |
| 2 | 0.0012043086777758854 | 32 | 0.00098388329889731213 | 0.0047503702406397333 | 0.00049194214089124115 |
| 1000 | 0.60215433888794268 | 16029 | 0.48917012678314292 | 2.3618036971304828 | 0.00045141847423825737 |
| 2047 | 1.2326099317036188 | 32751 | 0.99950805853499436 | 4.8258094652745864 | 0.00049194158772808644 |

**R4-3.** State at phase 1000 (t = 2.3618036971304828): q = (1.1688348099964116, -1.1045063980354348, -0.85166896583627183, 0.83529594375323168, -0.18952435831641667, 0.11216517360787341), v = (-0.3552356319836304, -0.37706082944465941, -0.042321834454041078, -0.013691900833449212, 0.71847233914909681, 0.69408308419571108). First row of Phi at that phase: 1.359029842, -0.1300342566, -0.2544831399, 0.1210408727, -0.1045467017, 0.008993383881, 2.59714548, -0.1397490492, -0.1477505295, 0.1170775408, -0.08759125336, 0.02267150833. Trace of that Phi: 17.54164005. Trace of M_T = R(-theta) Phi_T: 4.093900482.

**R4-4.** Targets exp(2 pi i omega_j): 0.0607869299339+0.998150764739i; -0.0596104968967+0.998221713178i. Eigenvalues chosen: 0.0607869299339+0.998150764739i; -0.0596104968967+0.998221713178i; largest distance 5.57e-15. Signs of Omega(Re v_j, Im v_j): +1, -1. The mode vectors, each multiplied by the complex number of modulus 1 that makes its largest component real and positive (a mode vector is fixed up to such a factor, which changes no later number):

| Place | v_1 | v_2 |
|---|---|---|
| q_1,x | 1.59588583858e-13+1.36928829327i | 8.41384438587e-14+0.097270136256i |
| q_1,y | 2.81761554203+0i | 0.249186908327-1.16011057559e-13i |
| q_2,x | 3.99042832349e-13-0.801620149014i | 3.13137544322e-14-0.490031587866i |
| q_2,y | -1.55913344314-4.78509711794e-13i | -1.2514011936-1.23232980504e-14i |
| q_3,x | 3.77120642088e-13-0.652367616443i | 2.10687655814e-14+0.904021256183i |
| q_3,y | -1.54071770171-4.8414714107e-13i | 2.30722757832+0i |
| v_1,x | 0.48890840591+5.15021026416e-14i | 0.0589705317917-1.03935172047e-14i |
| v_1,y | -5.14974686413e-14+0.448136551397i | 1.29077101136e-14+0.045912986085i |
| v_2,x | -0.33714730217-4.11202984011e-14i | 0.493789761222+8.40806126146e-15i |
| v_2,y | 1.95138688935e-14-0.214168711176i | -1.09890788992e-14+0.387388019157i |
| v_3,x | -0.121176998966-1.04426120343e-14i | -1.18742188191+2.06380445024e-15i |
| v_3,y | 3.6784585359e-14-0.319237679809i | 5.47015873006e-15-0.930938986217i |

**R4-5, R4-6.** Smallest ratio, over the phases, of the smallest to the largest singular value of A (rows divided by their lengths): 0.9089. Two rays:

*Ray (g = 0, k = 0).*

| a | counter c | z after the three steps | u_a | n_a | Pi_aa | y_a | d_a |
|---|---|---|---|---|---|---|---|
| 0 | 1099511627777 | 1816945705467351922 | 0.098496824057795529 | 2.066020906400027 | 0.40508462861644667 | 1.133153861699199 | 1.0046346012244316 |
| 1 | 1099511627778 | 837419315772622792 | 0.045396592072100062 | 0.60582139538148327 | 0.23962164695177324 | 0.62507286475669421 | 0.55417878317018177 |
| 2 | 1099511627779 | 4580539516616893266 | 0.24831154475358691 | -0.37687868791088963 | 0.2076496002590309 | -0.59344560849969152 | -0.47133909171851662 |
| 3 | 1099511627780 | 13166404999472472597 | 0.71375224521260305 | -1.6260703057780646 | 0.34665435124900112 | -0.75942489788660428 | -0.60316672070964572 |
| 4 | 1099511627781 | 4866315414049237611 | 0.26380348719559404 | 1.1154275158709777 | 0.18275639353346351 | -0.62466347188907279 | -0.7349469685627108 |
| 5 | 1099511627782 | 16043478180926773137 | 0.86971869489922971 | -1.1920247884306461 | 0.61823337939028455 | 0.29546386083225418 | 0.34762760848142127 |
| 6 | 1099511627783 | 13868526191935747231 | 0.75181431132344279 | -0.052562107459108276 | 0.40508462861644656 | -0.8276831285898486 | -0.3114638408237318 |
| 7 | 1099511627784 | 4816153298360734956 | 0.26108419345529682 | 0.7535045114463067 | 0.23962164695177313 | 0.86364556506680656 | 0.32499679589263153 |
| 8 | 1099511627785 | 8016117574126780142 | 0.43455460443837429 | -0.68217093172338172 | 0.2076496002590309 | 0.3495911654061461 | 0.1178520856034502 |
| 9 | 1099511627786 | 12200688774698981594 | 0.66140066376740725 | -1.0961341890786687 | 0.34665435124900112 | -0.78820335990627766 | -0.26571440882003644 |
| 10 | 1099511627787 | 2395960807951123183 | 0.12988529565853663 | 1.9510687827391839 | 0.18275639353346329 | 0.58051890685594976 | 0.28990155471133189 |
| 11 | 1099511627788 | 771603348668714496 | 0.041828701346185493 | 0.52491687268953191 | 0.61823337939028455 | 0.021494453854288043 | 0.010733975270120384 |

|y| = 2.3649623100929422; trace of Pi = 4; s_1 = 0.44435018456560399, s_2 = 0.092965766149018081; weight of the ray w_g / 1,024 = 4.8041152669701164e-07. a_1 = 2.648641058126731, a_2 = -0.55414165173176277. Level in form R: 96.754087126079099 (line 1,3,1); in form V: 194.70174929027846 (line 0,4,1). Excursion A = 3.250756699544441.

*Ray (g = 1000, k = 5).*

| a | counter c | z after the three steps | u_a | n_a | Pi_aa | y_a | d_a |
|---|---|---|---|---|---|---|---|
| 0 | 1116288843857 | 3389757727110808198 | 0.18375913459665322 | -1.2763803643294145 | 0.32620129305915435 | 0.030741655896626932 | 0.080775640717232575 |
| 1 | 1116288843858 | 6861208478654037322 | 0.37194685692163348 | 1.3263152059833452 | 0.31875349783141582 | 0.079073617986976902 | 0.20777092093560814 |
| 2 | 1116288843859 | 1586279549674589024 | 0.085992386696325862 | -2.1081062360899545 | 0.29485821170690063 | -0.23883899762688943 | -0.56220109328929546 |
| 3 | 1116288843860 | 8306847652123055023 | 0.45031511354689641 | 0.68035367583865969 | 0.26812718719011552 | -0.022462407727092275 | -0.052874071267913589 |
| 4 | 1116288843861 | 9237283088309318739 | 0.50075411961042859 | -0.58654789805939711 | 0.42068862087283643 | 0.3130078506610639 | 1.0914378947163892 |
| 5 | 1116288843862 | 6144544667350361817 | 0.33309643386377413 | 1.0194320568145434 | 0.37137118933957702 | -0.071660793498159001 | -0.24987649806275539 |
| 6 | 1116288843863 | 7668497206400527272 | 0.41571006654392367 | -1.127346757038121 | 0.32620129305915435 | -0.1046669186102331 | -0.11673118026695972 |
| 7 | 1116288843864 | 7599249293265969440 | 0.41195612965089495 | 0.69614921077063341 | 0.3187534978314156 | 0.034291568310746853 | 0.03824413000085395 |
| 8 | 1116288843865 | 12191497963672630314 | 0.6609024289033234 | -0.64461531398052907 | 0.29485821170690063 | 0.29440690908289507 | 0.29414314195889535 |
| 9 | 1116288843866 | 6922419865108997749 | 0.37526513283039936 | 0.64247118201268127 | 0.26812718719011563 | 0.27555028829035944 | 0.27530341532366842 |
| 10 | 1116288843867 | 1560869052522487476 | 0.084614880885513555 | -2.0431119107581917 | 0.42068862087283643 | -0.29722003555269838 | -0.43989210068150508 |
| 11 | 1116288843868 | 8035851004119307857 | 0.43562435582179876 | 0.87463362718928406 | 0.37137118933957702 | -0.45369308711195966 | -0.67147561160617431 |

|y| = 0.79797689737593314; trace of Pi = 4; s_1 = 0.037104295980256587, s_2 = 0.34847513940574015; weight of the ray w_g / 1,024 = 4.4083835374829821e-07. a_1 = 0.22116782029081103, a_2 = -2.077158047922921. Level in form R: 5333.5981201871327 (line 2,2,1); in form V: 183.00711789964535 (line 4,0,1). Excursion A = 1.9539832668009534.

Weighted mean of s_1 and of s_2 over the 2,097,152 rays: 0.3411836781, 0.4303193889 (compare kappa_1 and kappa_2 below: the mean of s_j over the cloud estimates kappa_j).

**R4-7.** 32 lines, 11 of them sign-definite (left out by form V). In the order of the text:

| No. | k_1 | k_2 | n | d | order | class | g_1 | g_2 |
|---|---|---|---|---|---|---|---|---|
| 1 | 0 | 1 | 0 | -0.25949293296118592 | 1 | single-mode | 0.9089612356 | 1.131184995 |
| 2 | 0 | 1 | 1 | 0.74050706703881408 | 1 | single-mode | -0.3185236542 | -0.3963966383 |
| 3 | 0 | 2 | 1 | 0.48101413407762816 | 2 | single-mode | -0.9807155352 | -1.220481858 |
| 4 | 0 | 3 | 1 | 0.22152120111644225 | 3 | single-mode | -3.194308479 | -3.975256236 |
| 5 | 0 | 4 | 1 | -0.037971731844743672 | 4 | single-mode | 24.84680108 | 30.92137206 |
| 6 | 1 | -3 | -1 | -0.46184069282701545 | 4 | indefinite | -1.071652196 | -1.396010636 |
| 7 | 1 | -3 | 0 | 0.53815930717298455 | 4 | indefinite | 0.9196767313 | 1.198036549 |
| 8 | 1 | -2 | -1 | -0.72133362578820137 | 3 | indefinite | -0.3591452918 | -0.4868759677 |
| 9 | 1 | -2 | 0 | 0.27866637421179863 | 3 | indefinite | 0.9296549549 | 1.260288429 |
| 10 | 1 | -1 | -1 | -0.98082655874938729 | 2 | indefinite | -0.02364797156 | -0.05879275448 |
| 11 | 1 | -1 | 0 | 0.019173441250612738 | 2 | indefinite | 1.209723297 | 3.007571479 |
| 12 | 1 | 0 | 0 | -0.24031949171057318 | 1 | single-mode | 0.8849654969 | 0.981481008 |
| 13 | 1 | 0 | 1 | 0.75968050828942679 | 1 | single-mode | -0.2799525012 | -0.3104844924 |
| 14 | 1 | 1 | 0 | -0.49981242467175913 | 2 | sign-definite | 0.8974236198 | 1.059204419 |
| 15 | 1 | 1 | 1 | 0.50018757532824087 | 2 | sign-definite | -0.8967505342 | -1.058409995 |
| 16 | 1 | 2 | 0 | -0.75930535763294504 | 3 | sign-definite | 0.901366605 | 1.083803812 |
| 17 | 1 | 2 | 1 | 0.24069464236705496 | 3 | sign-definite | -2.843488686 | -3.419012708 |
| 18 | 1 | 3 | 1 | -0.018798290594130851 | 4 | sign-definite | 48.95559544 | 59.39223822 |
| 19 | 1 | 3 | 2 | 0.98120170940586915 | 4 | sign-definite | -0.9379126641 | -1.137862422 |
| 20 | 2 | -2 | -1 | -0.96165311749877458 | 4 | indefinite | -0.04823892971 | -0.119929929 |
| 21 | 2 | -1 | 0 | -0.22114605045996044 | 3 | indefinite | 0.8568088801 | 0.8058182434 |
| 22 | 2 | -1 | 1 | 0.7788539495400395 | 3 | indefinite | -0.2432803993 | -0.2288022318 |
| 23 | 2 | 0 | 1 | 0.51936101657885358 | 2 | single-mode | -0.8189850667 | -0.9083046646 |
| 24 | 2 | 1 | 0 | -0.74013191638233233 | 3 | sign-definite | 0.8933784899 | 1.033967768 |
| 25 | 2 | 1 | 1 | 0.25986808361766767 | 3 | sign-definite | -2.544436872 | -2.944850077 |
| 26 | 2 | 2 | 1 | 0.00037515065648174861 | 4 | sign-definite | -2391.271174 | -2822.351606 |
| 27 | 3 | -1 | 0 | -0.46146554217053359 | 4 | indefinite | 0.8714721284 | 0.8972989336 |
| 28 | 3 | -1 | 1 | 0.53853445782946641 | 4 | indefinite | -0.7467569668 | -0.7688877339 |
| 29 | 3 | 0 | 1 | 0.27904152486828049 | 3 | single-mode | -2.286481826 | -2.535848567 |
| 30 | 3 | 1 | 0 | -0.98045140809290543 | 4 | sign-definite | 0.8913163722 | 1.021102683 |
| 31 | 3 | 1 | 1 | 0.01954859190709457 | 4 | sign-definite | -44.7035979 | -51.21297573 |
| 32 | 4 | 0 | 1 | 0.038722033157707281 | 4 | single-mode | -21.96934831 | -24.36535458 |

**R4-8.** Form R: lambda at the shares 0.5, 0.45, 0.55 = 1278.0055234319566, 2254.3247170281284, 313.95794867800959; rho_geo = 0.027972651495308164. Form V: lambda = 197.27339299481741, 226.72793902456334, 170.36301611526676; rho_res = 0.071197663708938541. Weight of the rays with a positive level: 1 (form R), 1 (form V).

**R4-9.** Turning points: 2; shape points: 368,280; vertices of their upper convex hull: 331; largest h_1 over all points 2.340168905571772, largest h_2 1.4071474132217665; the hull vertex of largest h_2 is (0.2464988828, 1.407147413), that of largest h_1 is (2.340168906, 0.09090647842). At phase 1000: t = (0.02074261757, -0.06811121886, -0.006575072426), e_1 = (0, -0.09608767613, 0.9953728741), e_2 = (-0.9569975881, -0.2887535644, -0.02787463844); point for k = 0: (0.088047650129457311, 1.1668480837852315); for k = 90: (2.1266029545784613, 0.39069394625622872). E_perp at the shares 0.5, 0.45, 0.55 = 3.2394206225121636, 3.3577481134380465, 3.1223039372942054; 1.41 / E_perp = 0.4352630190106489.

**R4-10. P_R = 0.027972651495308164; P_V = 0.071197663708938541.** The cap is the smaller radius: form R no, form V no.

**R4-11.** kappa_1 = 0.3412982544957377, kappa_2 = 0.43031655949286662, kappa_exact = 0.77161481398860432. Smallest |d / a| = 0.00037348314683367459, for k = (2, 2), nearest whole number 1, mode j = 2 (d = 0.00037515065648174861, a = -1.0044647520569827). rho_S2 = 0.0087769837043839352.

**R4-12.** Form R at the shares 0.45 and 0.55: 0.021061619552693138 and 0.056437043989029163, factor 2.679615585, ill-conditioned: yes. Form V: 0.066412140782790494 and 0.076614741372819983, factor 1.153625534, ill-conditioned: no. Carrier of the level of rho_geo: line (k_1, k_2, n) = (2,2,1), sign-definite, with 0.9927 of the weight of the rays between the two levels; flag "a sign-definite line carries the level of rho_geo": yes. Carrier of the level of rho_res: (4,0,1), single-mode, 0.5214.

**Second cloud (seed 2).** u_0 of ray (0, 0): 0.01758973608992781. rho_geo = 0.028088344729437251, rho_res = 0.071252753463205198, E_perp = 3.239513464438494, P_R = 0.028088344729437251, P_V = 0.071252753463205198.

**A smaller cloud for a quick check** (the first 256 directions of each phase, seed 1; not a registered number): rho_geo = 0.027855405141947242, rho_res = 0.071253325401149634, E_perp = 3.2379942743248433, P_R = 0.027855405141947242, P_V = 0.071253325401149634.

### 7.3 A made-up list of lines with K = 3

This needs no orbit. With omega = (0.12, 0.37), K = 3 and m = (2, 1), step R4-7 gives 33 lines, in this order, written (k_1, k_2, n; d):

(0, 1, -1; -1.37), (0, 1, 2; 1.63), (0, 2, 1; 0.26), (0, 3, 0; -1.11), (0, 3, 3; 1.89), (0, 4, -1; -2.48), (1, -3, -2; -1.01), (1, -3, 1; 1.99), (1, -2, -3; -2.38), (1, -2, 0; 0.62), (1, -1, -1; -0.75), (1, -1, 2; 2.25), (1, 0, -2; -2.12), (1, 0, 1; 0.88), (1, 1, 0; -0.49), (1, 1, 3; 2.51), (1, 2, -1; -1.86), (1, 2, 2; 1.14), (1, 3, 1; -0.23), (1, 3, 4; 2.77), (2, -2, 1; 1.5), (2, -1, -3; -2.87), (2, -1, 0; 0.13), (2, 0, -1; -1.24), (2, 1, -2; -2.61), (2, 1, 1; 0.39), (2, 2, 3; 2.02), (3, -1, -2; -1.99), (3, -1, 1; 1.01), (3, 0, 0; -0.36), (3, 1, -1; -1.73), (3, 1, 2; 1.27), (4, 0, 1; 0.52).

(d is printed to two decimals; in double precision the last digits differ.) For example, for k = (0, 2): y = 0.74, r is the remainder of -(0 x 2 + 2 x 1) = -2 on division by 3, which is 1; n_low = 1 + 3 x floor((0.74 - 1) / 3) = -2 and n_high = 1. The pair n = -2 has the name (0, 1, -1), which is in the list already from k = (0, 1), so nothing is done; n = 1 gives the new line (0, 2, 1). For k = (0, 4): n_low = 2 - 3 = -1 with the new name (0, 4, -1), and n_high = 2 with the name (0, 2, 1), already present.

With the Krein signs (+1, +1), and equally with (+1, -1), 11 of the 33 lines are sign-definite: for (+1, +1) those with k_1 k_2 < 0, for (+1, -1) those with k_1 k_2 > 0.

With the same angles and K = 1, m = (0, 0) the list also has 33 lines and begins (0, 1, 0; -0.37), (0, 1, 1; 0.63), (0, 2, 1; 0.26), (0, 3, 1; -0.11), (0, 3, 2; 0.89), (0, 4, 1; -0.48), (1, -3, -1; -0.01), (1, -3, 0; 0.99).

## 8. What a reader of a protocol should take from this

- Form R is the rule that round 3 tested, as a number that a text fixes. Form V is a revision made with the outcomes of round 3 in view; it has not predicted a fresh orbit.
- Both forms are empirical radii. Neither is a statement about unlimited time: the campaign measures "regular over N periods" for a stated N.
- The cap constant 1.41 was tuned on one family. On the twelve stand-in orbits of section 6 with light masses of 3e-5 to 3e-4 the cap is the smaller radius for both forms on every orbit, so that the two forms are one number there, and that number is the cap.

## 9. Decisions taken in writing this text

Each of these was open in the sources (the scout's steps R4-1 to R4-13, the protocol of round 3 and the two designs) and is settled above as stated.

1. **Names.** Form R is written P_R and form V is written P_V. Form R is the radius of the scout's step R4-11 and form V that of its step R4-10; the two roles are exchanged against the scout's text, as the coordinator decided.
2. **Both forms abstain together** (section 4.2). No case makes one form abstain and the other not.
3. **Eigenvalue miss above 1e-4: both forms abstain.** In round 3 this case made E_perp undefined, which made P abstain; here it is stated for the base radii as well, since they use the same mode vectors.
4. **Rank rule** (step R4-5): the threshold 1e-9 on the ratio of the singular values, rows of unit length, taken from the basis function of round 3. The scout's text said "rank below 8" without a number.
5. **Stored Krein signs decide the class of a line**; a difference from the signs of the return map is a flag, not an abstention (case 7).
6. **An orbit on a line (d = 0) makes both forms abstain** (case 10), as in round 3, although the list of lines can be formed without the skipped pair.
7. **No line left for form V** (case 13): +infinity, then the cap. Shown above to be unreachable for an orbit off the single-mode lines.
8. **The carrier flag** (step R4-12): the ends of the band are included; ties go to the line that comes first; the flag has no value when rho_geo is infinite. The order of the list of lines is written out in step R4-7 for this purpose.
9. **The ill-conditioned flag is per form**, with the cap read at the same share as the base radius. The scout defined it for one radius.
10. **The shares 0.45 and 0.55 are the written decimal numbers**, not 1/2 minus and plus 0.05 formed in double precision.
11. **The second cloud shares the phases, the projectors and the shape points** with the registered cloud; only the seed of step R4-6 differs. It therefore measures the sampling error of the directions and not the effect of the number of phases (section 6 gives a separate measurement of the latter).
12. **A missing second cloud does not make a form abstain** (case 22).
13. **rho_S2 keeps the definition of round 3** (nearest whole number, no primitive-orbit rule), with kappa_exact from the projector.
14. **The interpolation of step R4-2 is written as the formula with the slope first**, which is the arithmetic of the library; the scout measured that another reading changes a radius by a relative 9.6e-14 at most.
15. **E_perp must be positive and finite at all three shares** for the cap to be defined (case 16), because the flag "ill-conditioned" reads all three.
16. **The entries `state0`, `period`, `relative_rotation` inside `twist` are not read** (section 2.1).

## 10. What was not checked

1. An independent second code was written from this text as it stood before amendment 1 (experiment 136; section 6). Its author listed 26 places where the text was silent or could be read two ways; amendment 1 (section 11) settles those on which a number or a status can depend. The second code has not yet been brought to the amended text and compared again, so whether the amended text is sufficient by itself is not shown. [A1.31]
2. Nothing was computed on any orbit of a round-4 test family. The stand-in orbits are elliptic Lagrange orbits, a seen family; how far they stand in for horseshoe, quasi-satellite-type or resonant orbits is not known.
3. The inputs are taken as stored: the stability angles, the Krein signs, the twist, the action unit, the scales, K and m. Nothing of the normal-form calculation behind them is redone here.
4. Nothing was run on a second machine or environment. The functions ln, sqrt, cos and sin of another platform can differ in the last digit, which can move a level by one ray; that is far inside the tolerances of section 6 on every orbit measured.
5. The dependence of the cloud on the starting point of the record and on the numbering of the bodies was not measured; it should be of the size of the sampling error.
6. The scope conditions of round 3 refer to every line of order 4 or less, sign-definite or not. Whether the scope could be widened for form V was not studied.
7. The origin of the generator constants and the physical reason for leaving out sign-definite lines are stated from memory, not checked against a source.

## 11. Amendment 1 (27 December 2026)

*Made by an AI research agent (task label "rule-amend", build run 1c of round 4) to carry out decision 7 of `LOGBOOK.md` entry 27, before the lock is rebuilt and before the freeze. Development orbits and the 24 stand-in orbits only: no orbit of a round-4 test family was read or computed on, and no neighbour was integrated. Not reviewed by a mathematician or a statistician.*

**The rule of the amendment** (decision 14 of `LOGBOOK.md` entry 26 and decision 7 of entry 27). Where the text as first written was silent or could be read two ways, one sentence is added that states what the library does; such a sentence leaves every value of the library unchanged. Where the library did something that the text as first written did not allow, the text stays and the library is repaired (section 11.2). Wording that was untrue or had become untrue is replaced, and the earlier wording is kept in section 11.1.

**Sources.** C: the comparison of the second code with the library (`results/136_round4_second_code/compare/REPORT_round2.md`, section 7, proposals (b1) to (b7) and kind (c)). S n: point n of the list of 26 places, written by the author of the second code, where the text was silent or could be read two ways (the list of round 2). L: section 7 of `experiments/132_round4_rule/README.md` ("found, not changed"). A: found while the amendment was made.

### 11.1 Every sentence added or replaced

The wording that governs is the one at the mark [A1.n] in the text; this table gives the place, the first words and the reason. "Added" means that no sentence stood there before. For the four replacements the earlier and the present wording are given in full below the table.

| Mark | Place | Added or replaced | Reason; source |
|---|---|---|---|
| A1.1 | opening, second paragraph | added: "Amended 27 December 2026 ..." | says that the text was amended and where the list is; A |
| A1.2 | section 0, "How to read this text" | added: "Section 11 lists the sentences ..." | says how a sentence on the library is to be read; A |
| A1.3 | section 2.1, below the table | added: "The two angles are used as stored ..." | the text said "as stored" and not what is done with an angle outside (0, 1/2); the library uses it as it is; S 23 |
| A1.4 | section 2.1 | added: "`twist.tau` is read row by row ..." | the text did not fix the shape of the list; the library reads these two shapes (section 11.2, item 7); A |
| A1.5 | section 2.1, entries not read | added: "The prediction does not read `twist.status` ..." | the words in brackets before it could be read as "the prediction refuses such a row"; the library does not read the entry; C (b3), S 4 |
| A1.6 | section 2.1, K and m | added: "The prediction has no value of its own for K or for m ..." | the text called K and m inputs and did not say what a call without them returns, nor where a file of rows carries them; the default of the library was removed (section 11.2, item 4); S 1, L |
| A1.7 | section 2.1, K and m | added: "The check on K of the paragraph above ..." | the text gave a check for K with an undefined norm and angle and none for m, and did not say whether the check binds; the library makes no check; S 2, S 3 |
| A1.8 | step R4-2 | added: "On points 1 and 2: ..." | "the arithmetic is written out" left open how r^-2 and the power are formed and how the states at the T_i are taken; S 9 |
| A1.9 | step R4-2 | added: "On point 5: ..." | a fact was stated and no case covered its failure; the library makes no check; S 10 |
| A1.10 | step R4-3 | added: "The library makes a second integration ..." | one integration or two, and what "tolerance 1e-18" is; S 11, S 12 |
| A1.11 | step R4-6, point 1 | replaced (below) | the earlier sentence was untrue for about half of the numbers; C (b6), S 13 |
| A1.12 | step R4-6 | added: "On points 2 and 4: ..." | the order of the products was not fixed; S 14 |
| A1.13 | step R4-6 | added: "On point 5: ..." | the library divides w_g by a sum over all rays, which is D up to rounding only, where point 5 said "w_g / D"; A |
| A1.14 | step R4-7 | added: "The arithmetic of points 1 to 3 ..." | "d = 0 exactly" and the floor are tests on rounded doubles; S 16 |
| A1.15 | step R4-8, the level rule | added: "The total weight is the last cumulated weight ..." | how the total is formed and the order of the product were not fixed; another reading can move a level by one ray; C (b4), S 15 |
| A1.16 | step R4-11 | added: "A pair with d = 0 exactly ..." | whether such a pair is admissible was not said; S 18 |
| A1.17 | step R4-12 | added: "The share of the weight that is reported ..." | section 7 prints a share that the step did not define; S 19 |
| A1.18 | step R4-13 | added: "The flags and the carriers of step R4-12 ..." | "steps R4-6 to R4-10" left open whether the flags of step R4-12 are formed for the second cloud; the library does not form them; S 20 |
| A1.19 | section 4.2, below the table | added: "An orbit to which more than one case ..." | no order was given for an orbit to which two cases apply; the order is that of the library; C (b5), S 7, S 22 |
| A1.20 | section 4.2 | added: "The library decides the cases 1 and 2 ..." and ""Prediction failed" is not an abstention ..." | where an error stands in that order, and whether "prediction failed" is an abstention, were not said; S 7, S 26 |
| A1.21 | section 4.2 | added: "rho_S2 and kappa_exact are returned ..." | the text said so for case 3 only; C (b7), S 8 |
| A1.22 | section 4.2 | added: the paragraph "What a number is in the cases 1 to 3" | the cases said "not a finite number", "not +1 or -1" and "not whole numbers"; the paragraph says what that means for a text, a truth value, null, a list and a whole number given as a floating-point number. It goes with the repair of the library (section 11.2, items 1 to 3); C kind (c), S 6, L |
| A1.23 | section 4.2 | added: the paragraph "A state or a flow that is not finite" | the library has this branch and the text had no case for it; A |
| A1.24 | section 4.2 | added: the paragraph "The second cloud without E_perp" | case 22 named only case 9 for the second cloud; S 21 |
| A1.25 | section 4.2, "Cases that did not occur" | replaced (below) | checks added on 27 December 2026 reach further cases through the whole prediction; L |
| A1.26 | section 6, opening | added: "Version "r4_rule 1.1 (27 December 2026)" ..." | the library has a second version; section 11.4 |
| A1.27 | section 6 | added: the block "The independent second code (experiment 136) ..." | the measured agreement with the second code and its limits; decision 7 of `LOGBOOK.md` entry 27 |
| A1.28 | section 6, tolerance (b) | added: the bullet "The independent second code with its own directions ..." | the 1 % of (b) does not hold on one orbit that carries the flag ill-conditioned; C (b2) |
| A1.29 | section 6, last bullet | replaced (below) | the second code has run, and the coordinator has set the tolerances |
| A1.30 | section 7, before 7.1 | added: "Two notes on what is printed below ..." | the printed count of hull vertices is not defined by the text, and the column "z after the three steps" holds the z after the fourth operation; C (b1), S 17, S 24 |
| A1.31 | section 10, item 1 | replaced (below) | a second code has been written |

**The four replacements, earlier and present wording.**

- **A1.11.** Earlier: "This is exact in double precision and lies strictly between 0 and 1." Now: "The sum and the division are formed in double precision as written (when floor(z / 2^11) is 2^52 or more the sum is rounded to the nearest double, an exact half to the even neighbour; the division is exact). u_a lies above 0 and is at most 1." Reason: when floor(z / 2^11) is 2^52 or more, floor + 1/2 needs 54 bits and is not a double; for the floor 2^53 - 1 the rounded result is exactly 1. Every correctly rounded evaluation gives the same double, so no u_a changes; the check values and all 48 printed u_a of section 7 stand.
- **A1.25.** Earlier: "The branches of the cases 1 to 4, 8, 12, 13, 16 and 20 were run with made-up or altered inputs (`test_r4_rule.py`). The branches of the cases 6, 9, 10, 15, 17, 22, 23 and 24 were not run through the whole prediction (for case 10 the test "sits on a line" was run alone)." Now: "The branches of the cases 1 to 4, 8, 12, 13, 16 and 20 were run with made-up or altered inputs (`test_r4_rule.py`), the cases 1 to 3 also with entries that are not numbers. The branches of the cases 6, 9, 22, 23 and 24 are reached through the whole prediction by checks of `test_r4_rule.py` (case 6 with a rotation of 0 in place of the stored one, case 23 with a twist matrix of 0, case 24 with two bodies at one place, the cases 9 and 22 with the function that forms the rays replaced by one that returns a ray without a direction). The branches of the cases 10, 15 and 17 were not run through the whole prediction (for case 10 the test "sits on a line" was run alone)."
- **A1.29.** Earlier: "Not measured here: the same differences for the independent second code, and anything on an orbit of a round-4 test family." Now: "Decision 8 of `LOGBOOK.md` entry 27 set the tolerances of the protocol from the comparison above: 1e-4 for a code that follows this text, and 1.11 % for a code with its own directions (the 1.101 % of H#039 rounded up); both are to be read again by the same rule after amendment 1. Not measured: anything on an orbit of a round-4 test family."
- **A1.31.** Earlier: "No second code has been written from this text yet. Whether the text is sufficient by itself is therefore not shown; that is the task of the agent who writes the second code (decision 5 of `LOGBOOK.md` entry 25)." Now: "An independent second code was written from this text as it stood before amendment 1 (experiment 136; section 6). Its author listed 26 places where the text was silent or could be read two ways; amendment 1 (section 11) settles those on which a number or a status can depend. The second code has not yet been brought to the amended text and compared again, so whether the amended text is sufficient by itself is not shown."

No other sentence of sections 0 to 10 was changed. Sections 7.1 and 7.2 are word for word the stored `worked_examples.md` (SHA-256 `806f5aa1141d97fb15527aa0d25aeaeef7b001505e68820763d8f891a94228f5`), as before.

### 11.2 The library: version 1.1

`experiments/132_round4_rule/r4_rule.py` carries the version string "r4_rule 1.1 (27 December 2026)". SHA-256 before the amendment (version 1.0): `52fc9363a9b28b1fb09b9caf454e3c99a16af40be70256bd165c4eea74f0b7b6`; after: the line of `experiments/132_round4_rule/SHA256.txt`. No step of the computation and no constant was changed. What was changed:

Repairs, where version 1.0 did something that the text as first written did not allow:

1. **An entry of section 2.1 that is a text or a truth value** was read as a number when it could be converted (a mass given as the text of its number, `orb.u` given as true, the Krein signs given as texts), and radii were returned. Cases 1 and 2 say "not a finite number" and "not +1 or -1". Version 1.1 reads no text and no truth value as a number: both forms abstain under case 1, or under case 2 for a Krein sign, and nothing is integrated. (C kind (c), rows 10, 11 and 15 of the altered rows; L.)
2. **A K that is a text which is not a number, a K that is not finite, an m that is not a list of two, an m with an entry that is not finite** made the library raise an error. Case 3 says that both forms abstain and that rho_S2 is still computed. Version 1.1 abstains under case 3 and returns rho_S2 and kappa_exact. (C kind (c), rows 23 and 25; L.)
3. **A K given as the truth value true** was read as K = 1 and radii were returned. Version 1.1 abstains under case 3. (C kind (c), row 24.)
4. **The defaults K = 1 and m = (0, 0)** of the functions `predict`, `primitive_lines` and `sits_on_a_line` are removed: section 2.1 calls K and m inputs that the pipeline hands over. A call without them is refused by the language (an error of the call, before anything is computed); sentence A1.6 says what the text had left open. (L.)
5. **A second cloud with a ray without a direction** (case 22: "the radii of the second cloud have no value"): version 1.0 returned the two base radii of that cloud, formed from its other rays. Version 1.1 returns no radius of that cloud. (A; read in the source of version 1.0; version 1.1 is run by a check with the function that forms the rays replaced.)

What follows from the repairs, on rows that the frozen preparation cannot write:

6. The entries K, m_1 and m_2 of the result hold the whole numbers that were used and have no value when case 3 applies. Version 1.0 wrote the whole part of whatever it was handed (2 for K = 2.5).
7. `twist.tau` is read in the two shapes of sentence A1.4. Version 1.0 read any list that held four numbers in all (four rows of one number, for example); such a list is now a list of the wrong length (case 1).
8. A Krein sign that is null or not a number (NaN) is counted under case 2; version 1.0 counted it under case 1, and raised an error for an infinite sign. A whole number too large for a double in the place of a number of section 2.1 is counted under case 1 ("not a finite number"); version 1.0 raised an error.

On a row whose entries are numbers of the stated lengths, with K and m whole numbers, no line of the computation differs between the two versions.

### 11.3 Points that are not settled by a sentence, and why

- **S 5** (a linearly unstable orbit): the label is no input of the prediction; section 2.2 says that the pipeline writes the 0. Nothing to add.
- **S 11, second half** ("to a relative 1e-9": relative to what): the library makes no such test, and no number or status of the prediction depends on that sentence. What binds a second code is the tolerance of the protocol (section 6). Left as written.
- **S 25** (the directions of a code with its own normal numbers): not fixed by this text, by design (tolerance (b) of section 6).
- **The remarks of the same author on the exported input files** (which pairs K, m occur; which entries the files hold; the names of the ids): they concern the files of experiment 136 and not this text.
- **L, the development loader.** `experiments/132_round4_rule/r4_dev.py` gives K = 1 and m = (0, 0) to the 108 development orbits of devL and devH without the three calculations of the pipeline. It is no part of the library and was not changed; the README of experiment 132 records what was checked about it.
- **A, a comment in the library.** The opening text of the function `uniforms` of `r4_rule.py` still says "u in (0, 1)"; the sentence A1.11 is the correct one (u_a is at most 1). The comment was not changed, so that the file that computed the tables of section 11.4 is the file of `SHA256.txt`.

### 11.4 What was shown, and how

All of it on 27 December 2026, on one machine, with `r4_rule.py` version 1.1 (SHA-256 `6f0c8e87d1cdefdc9433aa9da198635800ad6ca29846c3d73cdf66237e72e360`, the same before and after each run). The scripts and outputs of these runs lie in a scratch folder that the README of experiment 132 names; the stored tables of `results/132_round4_rule/` are those of version 1.0 and were not written again, with the one exception named below.

- **The 855 development orbits: no stored value changed.** `r4_dev_run.py`, unchanged, was run with version 1.1: the registered cloud and the second cloud (seed 1 and seed 2), the cloud of 256 directions per phase, and the three bases on 130 orbits. Against the stored `dev_per_orbit.csv` (SHA-256 `ad2c4c7cc5e6d978ece5d8f7fd14667898e9687433beb8bf3fe0fb734b8bbd9b`), cell by cell, a number compared as a double and any other cell as the text written: **0 cells differ** of 89,775 (855 rows; the 105 of 111 columns that are not CPU times; 65,610 cells as doubles and 24,165 as text). The 6 columns of CPU seconds differ in every row, as between any two runs. No column of the table holds a version string.
- **The 24 stand-ins: no stored value changed.** The function `measure` of `r4_standins.py`, unchanged, on the 24 stored rows of `standin_prep.jsonl` (the preparation was not run again): against the stored `standin_per_orbit.csv` (SHA-256 `3de0790fb4c29c222212fafac604bdab30852bf9fbb21217a71bf5bc6df0c64e`), **0 cells differ** of 3,384 (24 rows; the 141 of 147 columns that are not CPU times; 3,168 cells as doubles and 216 as text). No column holds a version string.
- **The worked numbers.** `r4_worked.py`, unchanged, with version 1.1 wrote `worked_examples.md` byte for byte. `worked_examples.json` differs in one line, its entry "library", which holds the version string; that file was written again (SHA-256 before `caad9137009d9a55aa92d62e47b2b87b0f6a5397616e0e654960fe5452b00d9e`, after `7cb2b20ab59fc04d8df770517441a2bdb4973312f390f010ff10db9ca0743121`). It is the only stored result file that changed.
- **The six departures on made-up rows are closed.** The 51 altered rows of round 2 of the comparison were run again with the functions of `experiments/136_round4_second_code/compare/altered_inputs_round2.py`, called unchanged from a scratch script, library version 1.1 beside second code version 1.1 (SHA-256 `e0820152b82b9205ca419e74cd8a801b5b21d9be1c0c9a1496a344b904e2e51e`): the same outcome on 51 of 51 rows (45 of 51 with library version 1.0). The outcome of the library changed on the rows 10, 11, 15, 23, 24 and 25 and on no other: rows 10 and 11 abstain under case 1, row 15 under case 2, rows 23, 24 and 25 under case 3 with rho_S2 returned (it differs from the second code's by a relative 8e-16). On the 45 other rows every number of the library equals the stored run of round 2 to the last digit. The lists of lines of step R4-7 of the two codes are equal in 4,315 of 4,315 made-up cases.
- **A row straight from the frozen preparation.** Two stand-ins (`r4standin-light-00`, `r4standin-medium-00`) were prepared again and handed to version 1.1 without passing through a file, as the pipeline hands a row over: every entry is a list of floating-point numbers or whole numbers, or one such number; the 63 returned values of each equal the stored table.
- **The checks.** `test_r4_rule.py` with the files of `SHA256.txt`: 30 checks (24 before the amendment), none with a failed assertion, run as a program and under pytest. The six further checks cover: entries that are not numbers (cases 1 and 2), a K or an m that is not a whole number (case 3), no default for K and m, the two shapes of `twist.tau`, a cloud with a ray without a direction and a second cloud without E_perp, and the cases 23 and 24 through the whole prediction.

### 11.5 What was not checked

1. The second code has not been brought to the amended text. Whether an author who reads the amended text alone arrives at the reading of the library in every amended place is not shown; the figures of section 6 were measured before the amendment.
2. The sentences A1.8, A1.10, A1.12 and A1.13 state what the library does as read in its source. Of these, only the order of the three terms of sentence A1.8 was also run: on 200,000 made-up positions the written order gives the bits of the library in every one, and each of two other orders differs in about 17 % of them. What another order of the arithmetic does to a radius was not measured.
3. The branch of sentence A1.23 and the cases 10, 15 and 17 were not run through the whole prediction. The cases 9 and 22 were run only with the function that forms the rays replaced.
4. `r4_dev_tolerance.py`, `r4_continuity.py` and `r4_standin_exclusion.py` were not run again with version 1.1. The tables and summaries that name version 1.0 in their text (`dev_tables.md`, `dev_reproduction.json`, `dev_tolerance_tables.md`, `standin_summary.json`) are the records of the runs of version 1.0.
5. One machine and one environment. Nothing was computed on an orbit of a round-4 test family.
