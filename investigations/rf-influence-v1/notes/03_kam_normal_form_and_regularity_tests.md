# Note 03. From linear stability to "regular forever": KAM at an elliptic periodic orbit, the twist matrix, and empirical regularity tests

Written 24 December 2026 for the `rf-influence-v1` campaign. Units: G = 1.

**Evidence tags.** [FT] full text opened and the passage read. [ABS] abstract only. [REC] bibliographic
record only (Crossref or arXiv metadata). [MEM] from memory, not checked. [DERIVED] own derivation or
own computation; the derivation is shown or the script is named. Scripts and their saved outputs are in
`notes/03_support/`. Section 10 lists every source with how its identifier was checked.

**Bottom line for the campaign.**

1. The theorem behind "level 3" exists in exactly the form the charter assumes: elliptic fixed point of
   the reduced return map, no resonance up to order 4, non-singular twist matrix, gives invariant tori
   of positive measure and density one at the orbit. It does not give stability of every neighbour.
2. The twist matrix is a finite computation from the order-3 jet of the return map. The recipe in
   section 3 was run here on the figure-eight and on two rotating eights and reproduces the published
   rigorous enclosures of Kapela and Simó to all printed digits (section 4.3).
3. Theory gives no usable radius for the regular region. The practical estimate is "distance to the
   nearest low-order resonance divided by the twist". For the figure-eight it predicts the position of
   the bounding unstable orbits to 18 percent (section 5.3).
4. No finite simulation can confirm "forever". Chen et al. certify catalogue orbits whose unstable
   multiplier differs from 1 by 2 x 10^-54. Outcome O3 must therefore be reported as "regular for N
   returns at radius rho", and O1 needs validated multipliers (section 6.4).

---

## 1. The theorem (task part a)

### 1.1 Statement used for spatial orbits: Chen, Chen, Liang and Yuille, Lemma 1

Source: arXiv:2612.37210v1, section 2.3 [FT]. Verbatim:

> "Lemma 1 (KAM tori at an elliptic fixed point). Let F be a real-analytic symplectic map defined near
> a fixed point x∗ of a six-dimensional real-analytic symplectic manifold. Assume that
> (a) DF(x∗) has six simple eigenvalues e^{±2πiω_j}, j = 1, 2, 3, on the unit circle;
> (b) k · ω ∉ Z for every k ∈ Z^3 with 0 < |k|_1 ≤ 4;
> (c) the twist matrix τ of the Birkhoff normal form (3) of F is nonsingular.
> Then every neighbourhood of x∗ contains F-invariant Lagrangian three-tori on each of which F is
> conjugate, by a conjugacy of class C^12, to the translation by a vector v with
> |e^{2πik·v} − 1| ≥ γ|k|_1^{−5} for all 0 ≠ k ∈ Z^3, where γ > 0 depends on the torus. The union of
> these tori has positive measure in every neighbourhood of x∗ and Lebesgue density one at x∗."

The normal form (3) it refers to [FT]: "In angles measured in turns and signed actions I, the Birkhoff
normal form gives θ ↦ θ + ω + τ I + O(|I|^{3/2}), I ↦ I + O(|I|^{5/2}), with remainders uniform on each
sector |I_j| ≥ κ|I|, κ > 0."

How it is proved [FT]: "Lemma 1 follows from Shang's KAM theorem for exact symplectic maps [24, 25],
whose smallness condition depends explicitly on the Lipschitz constants of the frequency map. Writing
the actions as I = ρ^2 p with p in a fixed compact set, the map near x∗ is a perturbation of size
O(ρ^3) of an integrable map whose twist is of size ρ^2". Supplement S3.3 takes n = 3, Diophantine
exponent ν = 5, λ = 7, and counts the excluded resonant slabs directly to get density one [FT].

Status of the criterion [FT]: "The lemma is a sufficient criterion. A failed enclosure of a small
divisor or a twist determinant gives no evidence by itself of nonlinear instability."

### 1.2 What the conclusion is and is not

- **Is:** a Cantor family of invariant Lagrangian n-tori with Diophantine rotation vectors; positive
  measure in every neighbourhood; Lebesgue density one at the fixed point. For the flow: on the level
  {H = H0, J = J0} "the motions on the reconstructed flow-invariant tori have positive measure and
  density one at every point of the periodic orbit" (Theorem 3) [FT]. In the full 12-dimensional phase
  space the tori are five-dimensional and still have positive measure (Corollary 3) [FT].
- **Is not:** Lyapunov stability. Verbatim [FT]: "The conclusion allows exceptional trajectories and
  does not imply Lyapunov stability." and "Lyapunov stability, which in this dimension is decided by
  the full nonlinear map beyond any finite-order normal form [33, 34], is the natural next question."
- Independent statement of the same distinction, Bounemoura, Fayad and Niederman, arXiv:1509.00285,
  section 1.3 [FT]: KAM stability means "in any sufficiently small neighborhood of the origin, there
  exist a positive measure set of Lagrangian invariant tori, on which the dynamics is conjugated to a
  linear flow, having the origin as a Lebesgue density point. In general, KAM stability does not have
  direct implications on Lyapounov stability." The exceptions they list: a sign-definite quadratic
  part, and n = 2 degrees of freedom with isoenergetic non-degeneracy, where "the two-dimensional tori
  disconnect each three-dimensional energy level".
- **Counting for the three-body problem** [DERIVED]: invariant tori separate phase space only when
  their codimension in the section is one, that is for a 2-dimensional return map. The reduced return
  map is 4-dimensional for planar orbits and 6-dimensional for spatial ones (section 2), so tori never
  confine there. Arnold diffusion through the gaps is not excluded by anything in this note.
- Explicit Lyapunov-unstable elliptic equilibria exist: Fayad, arXiv:1809.09059v3 abstract [FT]:
  "explicit real entire Hamiltonians on R^{2d}, d ≥ 4, that have a Lyapunov unstable elliptic
  equilibrium with an arbitrary chosen frequency vector whose coordinates are not all of the same
  sign." Smooth examples: Douady 1988 [REC].
- **Mixed Krein signs matter here.** The figure-eight has Krein signs (−, +) (section 4.3,
  [DERIVED]), and among the 80 "earlier KAM records" of Chen et al. the Krein signs "are mixed for 63
  orbits and all equal for 17" [FT]. So the
  sign-definite exception does not apply and energy cannot be used as a Lyapunov function.

### 1.3 The planar version: Kapela and Simó

Source: arXiv:1105.3235v1 [FT] (journal version: Nonlinearity 30 (2017) 965–986 [REC], not opened).
They treat the 4-dimensional Poincaré map at fixed energy and angular momentum. After the normal form
(their eq. 9) z_j ↦ z_j exp(i2π(α_j + d_j1|z_1|^2 + d_j2|z_2|^2)), verbatim: "For the map (9) the
non-degeneracy KAM condition is simply that the determinant of the torsion d = d11 d22 − d12 d21 must
be different from zero." The theorem itself is cited to Arnold and Avez 1967 and Moser 1962, not
restated [FT]. Their non-resonance condition: "A vector (λ_1, ..., λ_n) ∈ C^n satisfies the
non-resonant condition up to order r if for all multiindices k ... such that 1 < |k| ≤ r and all
j ... we have λ_j ≠ λ^k", applied with r = 3 over the 2n eigenvalues [FT].

Equivalence of the two non-resonance conditions [DERIVED]: λ_j = λ^k with |k| ≤ 3 over
{μ_1, μ̄_1, ..., μ_n, μ̄_n} means an integer relation among the ω's of total order at most 3 + 1 = 4.
Orders 1 and 2 (μ_j = 1, μ_j = −1, μ_i = μ_j^{±1}) are the "simple, nonreal" part of hypothesis (a).
Order 3 is needed to remove the quadratic terms of the map, order 4 to remove the non-resonant cubic
terms. Number of integer vectors to test: 128 for n = 3 (Chen et al.: "the 128 nonresonance
conditions" [FT]); 40 for n = 2 [DERIVED: 4 + 8 + 12 + 16].

### 1.4 Statement for general n [DERIVED from 1.1]

Shang's theorem as quoted in supplement S3.2 of Chen et al. requires Diophantine exponent ν > n + 1
[FT of the quotation; Shang's own text not opened]. The proof of Lemma 1 uses n only there and in the
count of resonant slabs. For the planar case take n = 2 and any ν > 3. So: an analytic symplectic map
of R^{2n} with an elliptic fixed point, simple unimodular multipliers, k·ω ∉ Z for 0 < |k|_1 ≤ 4 and
det τ ≠ 0 has invariant Lagrangian n-tori of positive measure and density one at the fixed point. This
generalisation is mine; for n = 2 it agrees with what Kapela and Simó use.

Weaker hypotheses exist but are not needed here: for a Diophantine frequency vector, tori of positive
measure are known without any twist condition when n = 2 (Rüssmann; Fayad and Krikorian for maps),
and conjectured by Herman in general [FT, as reviewed in arXiv:1509.00285 section 1.3; primary
papers REC only].

---

## 2. Reducing the symmetries first (task part a, continued)

The monodromy matrix of a three-body periodic orbit always has trivial multipliers. They must be
removed before any of section 1 applies.

### 2.1 Space, J ≠ 0 (Chen et al., Definition 1 and Lemma S1) [FT]

State after removing the centre of mass: x = (q_1, q_2, w_1, w_2) ∈ R^12 with q_i = r_i − r_3,
w_i = dq_i/dt, momenta p = M w, M = (1/3)[[2I, −I], [−I, 2I]] for unit masses, Ω = Σ dq_i ∧ dp_i.
Integrals B = (H, J) ∈ R^4. Verbatim definition:

> "Near the orbit the level set Σ = {H = H0, J = J0} is an eight-dimensional analytic submanifold, and
> the restriction of Ω to Σ has the two-dimensional kernel spanned by X and ξ_a. Let S ⊂ Σ be a
> six-dimensional analytic section through x0 transverse to this kernel, so that Ω|S is symplectic.
> For x ∈ S near x0 there are unique t(x) near T and φ(x) near 0 with
> P(x) := R_a(φ(x)) Φ_{t(x)}(x) ∈ S. The map P is the reduced return map."

Here X is the Hamiltonian vector field, a = J0/|J0|, R_a(φ) the rotation about a and ξ_a its
generator. Lemma S1(iii) [FT]: "The eigenvalues of DΦ_T(x0), counted with algebraic multiplicity, are
the six eigenvalues of DP(x0) and the eigenvalue 1 with multiplicity six", and the scaling generator
Z = (q, −w/2) satisfies DΦ_T(x0) Z = Z − (3/2) T X, so the eigenvalue 1 carries a Jordan block.
Lemma S1(iv),(v) rebuild flow-invariant tori and transfer positive measure and density one from S to
Σ. Requirement: X and ξ_a linearly independent, which "excludes exactly the relative equilibria".

### 2.2 Dimension count for every case [DERIVED, consistent with 2.1 and with Kapela and Simó]

| Setting | Phase space (centre of mass removed) | Integrals fixed | Symmetry directions removed | Reduced map | Frequencies | Twist matrix |
|---|---|---|---|---|---|---|
| Plane, J = 0 or J ≠ 0 | 8 | H, J (2) | time, rotation (2) | 4 | 2 | 2 x 2 |
| Space, J ≠ 0 | 12 | H, J (4) | time, rotation about J (2) | 6 | 3 | 3 x 3 |
| Space, J = 0 | 12 | degenerate, see below | | | | |

- **Plane.** J is a scalar and the rotation acts freely away from total collision, so J = 0 is an
  ordinary level. The same construction serves J = 0 and J ≠ 0. For J ≠ 0 the fixed point of P is in
  general a relative periodic orbit (periodic in a rotating frame). Kapela and Simó do this with
  explicit reduced coordinates (section 4.2) and keep J as a parameter [FT].
- **A planar orbit with J ≠ 0 viewed in space.** Reflection through the orbit plane splits DP into a
  planar 4 x 4 block and a vertical 2 x 2 block, one extra frequency ω_3. The vertical variational
  equation is δz_i'' = Σ_j m_j (δz_j − δz_i)/r_ij^3. The coordinates x_i(t) and y_i(t) of the orbit
  solve this same linear equation (they are the infinitesimal tilts), and their symplectic product is
  Σ m_i (x_i ẏ_i − y_i ẋ_i) = J. For J ≠ 0 they form one symplectic pair, which is the trivial part;
  the other two solutions give e^{±2πiω_3}. The twist matrix is a full 3 x 3 matrix: the blocks
  decouple only at linear order.
- **Space, J = 0.** A three-body motion with zero angular momentum is planar [MEM, classical]. In the
  vertical block the two tilt solutions are periodic and have symplectic product J = 0, so the fixed
  space of the 4 x 4 vertical monodromy contains a Lagrangian plane and all four vertical multipliers
  equal 1 [DERIVED: a symplectic matrix that is the identity on a Lagrangian subspace L induces the
  identity on R^4/L]. Hypothesis (b) therefore fails for the spatial reduced map: the third frequency
  tends to an integer as |J| → 0. **Consequence:** for the zero-angular-momentum catalogues (Hristov
  et al.; Li and Liao planar) the available theorem is the planar one, on the level J = 0 and on
  nearby planar levels. A statement in the full spatial phase space near a J = 0 orbit needs a
  separate argument and is not covered by any source read here.

### 2.3 Using discrete symmetries (the "symmetry shortcut") [FT, supplement S4]

If Φ_{T/m}(x0) = G x0 with G = ε R_a(2πk/m) S a symmetry (S a relabelling of bodies, ε = ±1,
G^m = 1), let Q be the reduced map that follows the flow for time near T/m, applies G^{-1} and returns
to the slice. Then P = Q^m as germs, and "if Q multiplies z_j by μ_j(1 + Σ_l d_jl|z_l|^2) in normal
form, then Q^m multiplies it by μ_j^m (1 + m Σ_l d_jl|z_l|^2), so the twist of the full return is
τ_jl = (m σ_l/4π^2) Im d_jl, where the eigenvalue μ_j of Q is chosen with μ_j^m in the upper
half-plane." Chen et al. state all tests for the full return P. Non-resonance of P implies
non-resonance of Q [FT]; the converse fails, since k·ω_Q ∉ Z does not prevent m k·ω_Q ∈ Z [DERIVED].

Why this matters physically [DERIVED, an inference]: for the figure-eight the third-period map Q has
slow rotation number (ν_1 + k)/3 for some integer k. Simó's three companion orbits, exchanged by
relabelling the bodies and placed on a triangle around the eight, are what a 1:3 resonance of Q looks
like, which requires k not divisible by 3 and puts Q within ν_1/3 = 0.0028 of that resonance. This was
not checked by computing Q. A resonance test on P alone reports the same fact as "ν_1 close to an
integer" (section 5.3).

### 2.4 Scaling [FT, supplement S3.1]

"Under the scaling q ↦ λq, w ↦ λ^{−1/2} w of the three-body problem the actions acquire a factor √λ and
τ a factor 1/√λ, while the frequencies are unchanged." So ω and the signs of det τ and of the
eigenvalues of τ are scale-free, the entries are not. For equal unit masses τ·|H|^{−1/2} is
scale-invariant [DERIVED: action scales as |H|^{−1/2}]. Chen et al.: "The magnitude of D_τ depends on
the units, whereas its nonvanishing is the criterion used here."

---

## 3. Algorithm: from the order-3 jet to the twist matrix

Conventions are those of Chen et al., supplement S3.1 and S4 [FT]. Steps 1 to 9 were implemented and
run (section 4.3).

**Input.** Section coordinates y ∈ R^{2n} centred on the fixed point, the constant matrix J_S of the
symplectic form at the fixed point (Ω(u, w) = u^T J_S w), and the Taylor polynomial
P(y) = A y + P_2(y) + P_3(y) + O(|y|^4). The chart need only be symplectic to first order: "Resonant
coefficients are chart independent ... can be read off in any chart tangent to the symplectic
eigenframe" [FT].

1. **Spectrum.** Eigenpairs A v_j = μ_j v_j with |μ_j| = 1, Im μ_j > 0, j = 1..n.
   ω_j = arg(μ_j)/2π ∈ (0, 1/2).
2. **Krein signs and normalisation.** Write v_j = a_j + i b_j. σ_j = sign Ω(a_j, b_j). Rescale v_j so
   that Ω(a_j, b_j) = σ_j/2.
3. **Complex coordinates.** V = [v_1, v̄_1, ..., v_n, v̄_n], u = V^{-1} y = (z_1, z̄_1, ..., z_n, z̄_n),
   Λ = diag(μ_1, μ̄_1, ..., μ_n, μ̄_n).
4. **Transform the jet.** G(u) = V^{-1} P(V u) = Λu + B(u) + C(u), B and C homogeneous of degree 2
   and 3. Index components and exponents by the 2n entries of u.
5. **Quadratic homological equation.** For every component j and every exponent α with |α| = 2:
   (H_2)_{j,α} = B_{j,α} / (Λ^α − Λ_j). The denominators are non-zero exactly when there is no
   resonance of order ≤ 3.
6. **Corrected cubic.** R = C + DB·H_2, that is R_j(u) = C_j(u) + Σ_k (∂B_j/∂u_k)(u) (H_2)_k(u).
7. **Resonant coefficients.** d_jl = μ_j^{-1} × [coefficient of the monomial z_j z_l z̄_l in R_{z_j}]
   (for l = j the monomial is z_j^2 z̄_j). Then z_j ↦ μ_j z_j (1 + Σ_l d_jl|z_l|^2) + O(4). Check:
   Re d_jl = 0 to rounding.
8. **Twist matrix.** τ_jl = σ_l Im d_jl / (4π^2). Check: τ symmetric. Angles in turns, signed actions
   I_j = 2πσ_j|z_j|^2, and θ ↦ θ + ω + τI.
9. **Margins.** Δ_4 = min over 0 < |k|_1 ≤ 4 of dist(k·ω, Z); D_τ = det τ; also 1/‖τ^{-1}‖_∞, the
   quantity that enters Shang's smallness condition through b = 2πρ^2/‖τ^{-1}‖_∞ [FT]. Record the
   inertia of τ (numbers of positive and negative eigenvalues).

Derivation of steps 5 to 7 [DERIVED, reproducing S4]: seek H(u) = u + H_2 + H_3 with
G∘H = H∘N, N = Λu + N_3. Degree 2: ΛH_2 + B = H_2∘Λ. Degree 3:
N_3 − (C + DB·H_2) = ΛH_3 − H_3∘Λ, and the right side has zero coefficient on every monomial
z_j|z_l|^2 of component z_j. Hence N_3 restricted to those monomials equals R.

**Two consequences of step 5** [DERIVED]:

- Only order-3 divisors enter τ. An exact order-4 resonance does not make τ infinite; it adds resonant
  cubic terms that the theorem does not allow. So test Δ_4 separately; do not expect τ to warn you.
- τ grows like 1/Δ_3, where Δ_3 is the distance to the nearest resonance of order ≤ 3. Large |τ|
  usually signals a nearby low-order resonance, not robust twist. The figure-eight is the example:
  the smallest order-2 divisor is |μ_1 − 1| = 0.0529 and |τ_11| is two orders above |τ_22|.

**Conversion to the Kapela–Simó convention** [DERIVED, checked numerically]. They pick from each pair
the eigenvector with Ω(a, b) = −1/2 and use unsigned |z_j|^2. Then
d^KS = −2π diag(σ) τ diag(σ), and for n = 2, det d^KS = 4π^2 det τ. Chen et al. state the same
relation up to sign: "With nonnegative actions and oriented angles the twist matrix becomes
diag(σ) τ diag(σ), and with angles in radians and the conjugate actions I_j/2π it is multiplied by
4π^2; both changes preserve the nonsingularity of τ" [FT]. A misprint to be aware of in
arXiv:1105.3235v1: the text below eq. (9) says "d_jk = c_jk/λ_j", but the printed numbers satisfy
d_jk = c_jk/(2πλ_j), as their two-dimensional example states [DERIVED:
(−235.975 + 12.4995i)/(0.99860 − 0.05290i)/2π = −37.61].

---

## 4. Numerical practice (task part b)

### 4.1 Getting the order-3 jet of the return map

Methods in the literature:

- **Numerical differentiation of the Poincaré map**, Simó 2002 [FT, author's preprint]: error model
  E(ε) ≈ Aε^2 + B/ε^k for order k, optimal step per order, quadruple precision for k up to 15. He
  notes the alternative "integration of higher order variational equations" and that the model "at
  order 3 gives that the torsion is non degenerate".
- **Rigorous C^r-Lohner algorithm (CAPD)**, Kapela and Simó [FT]: 200-bit interval arithmetic,
  Taylor order 50 for the eight. "To compute all the derivatives up to order r for an n dimensional
  ODE we need to solve n·C(n+r, n) equations."
- **Validated degree-3 jets in six slice variables**, Chen et al., Methods M8 [FT]: "Polynomial jets
  of degree three in the six variables (84 coefficients per component) are propagated by validated
  Taylor steps ... at the next node the time and rotation corrections are solved order by order so
  that the jet lands on the next slice". Arithmetic: 256-bit fixed point for 48 orbits.
- **Jet transport / high-order variational equations in a Taylor integrator**: Gimeno, Jorba,
  Jorba-Cuscó, Miguel and Zou 2023 [REC]. Second-order variational equations for N-body codes: Rein
  and Tamayo 2016 [REC].

**heyoka** [DERIVED: run with heyoka 7.15.0, Python 3.12.16, numpy 2.5.5, scipy 1.18.1, in `.env`]:

- `hy.var_ode_sys(sys, args, order=3)`; `args` is a list of state variables, parameters `hy.par[i]`
  or `hy.time` [FT of the class docstring]. The state then holds, for every original variable, all
  partial derivatives up to the order. Count: n_state × C(n_args + order, order). For the reduced
  planar problem (6 states, 7 arguments) this is 6 × 120 = 720 states.
- `ta.get_mindex(i)` returns `[component, α_1, ..., α_m]` for state i. The stored values are raw
  partial derivatives; divide by α! to get Taylor coefficients. (Verified indirectly: with that
  division the published twist is reproduced.)
- Return-time derivatives: write the system as dx/ds = T f(x) with T = `hy.par[0]`, integrate s from
  0 to 1 and include `hy.par[0]` in `args`. The jet is then a polynomial in (δx, δT).
- When the state is reset by hand, reset the variational part too (zeros, and the identity on the
  first-order block of the initial-condition arguments).
- Cost measured: order-3 jet of the figure-eight over one period at tol 1e-18 in double precision,
  0.7 to 2.3 s including compilation.
- Sizes if no reduction is done before integrating [DERIVED]: planar relative coordinates, 8 states
  and 9 arguments, 8 × 220 = 1,760; spatial, 12 states and 13 arguments, 12 × 560 = 6,720. Do not
  simply restrict the arguments to the slice directions: the constraint correction c(s) of route B
  below is quadratic in s and brings in first and second derivatives along the gradient directions.
  Take the full jet and compose afterwards.

### 4.2 Building the reduced return map

**Route A, explicit reduced coordinates (planar, equal masses; validated here).** Kapela and Simó,
section 3.1, following Whittaker [FT]. Variables (q1, q2, q3, p1, p2, p3): q1 = |m3m1|, (q2, q3) the
components of m3m2 along and across m3m1, p4 = M the angular momentum, kept as a parameter:

    H = p1^2 + p2^2 + p3^2 + p1 p2 − (p3/q1) L + L^2/q1^2
        − 1/q1 − 1/sqrt(q2^2 + q3^2) − 1/sqrt((q1 − q2)^2 + q3^2),   L = q2 p3 − q3 p2 − M.

(Re-derived here from their two generating functions; it agrees with their eq. (2) [DERIVED].) Section
q3 = 0, p3 > 0, canonical coordinates y = (q1, q2, p1, p2), p3 from H = h. Steps:

1. Jet of the flow Φ(δx, δT) to order 3 (720 states).
2. Energy constraint: w(y) = δp3 as a degree-3 polynomial, by the iteration
   w ← w − [H(x0 + (y1, y2, 0, y3, y4, w)) − h]/∂_{p3}H(x0), truncated at degree 3, five passes.
3. Return time: τ(y) from τ ← τ − Φ_{q3}(ξ(y), τ)/∂_T Φ_{q3}(0), five passes.
4. P(y) = components (q1, q2, p1, p2) of Φ(ξ(y), τ(y)) − x0, truncated at degree 3.

All polynomial algebra is on dictionaries {exponent tuple: coefficient}; no symbolic package is
needed. The chart is singular only at q1 = 0 (collision of bodies 1 and 3) and assumes unit masses.

**Route B, slices in inertial-type coordinates (any masses, plane or space; not run here)** [DERIVED
from Definition 1, Lemma S1 and S4 of Chen et al.]:

1. At x0 compute X (the vector field), ξ (rotation generator about J0, or the planar rotation
   generator) and the gradients of H and of the components of J.
2. W = orthonormal basis of {w : ∇H·w = 0, ∇J_i·w = 0, X·w = 0, ξ·w = 0}. Its dimension is 4 in the
   plane and 6 in space. J_S = W^T J W.
3. Slice: x(s) = x0 + W s + N c(s), N spanned by the gradients, c(s) = O(s^2) solving B(x(s)) = B(x0)
   order by order (same iteration as step 2 of route A).
4. Jet of Ψ(x, t, φ) = R(φ) Φ_t(x): the flow part from heyoka, the rotation as an explicit polynomial
   in φ.
5. Solve X·(Ψ − x0) = 0 and ξ·(Ψ − x0) = 0 for (t(s), φ(s)) order by order (2 x 2 constant Jacobian).
6. s' = W^T (Ψ(x(s), t(s), φ(s)) − x0). This is exact because W is orthogonal to X, ξ and to the
   gradients.

Checks that cost nothing: A^T J_S A = J_S; Re d_jl = 0; τ symmetric; conservation of B along the jet;
independence of the starting phase on the orbit; agreement of P with Q^m when a symmetry is used.

### 4.3 Validation run on the figure-eight and two rotating eights [DERIVED]

Script `notes/03_support/eight_twist.py`, outputs `out_eight_twist_M0.txt`, `_M1.txt`, `_M2.txt`.
Route A, double precision, heyoka tolerance 1e-18. (In the M1 and M2 output files the last printed
line still quotes the published M = 0 values; compare with the table below instead.)

| Quantity | This run | Published | Source |
|---|---|---|---|
| Eight, ν_1 | 0.008422724708131426 | 0.00842 27247 08131 | Simó 2002 preprint [FT] |
| Eight, ν_2 | 0.2980925290047459 | 0.29809 25290 04750 | Simó 2002 preprint [FT] |
| Eight, d11 | −37.60921837 | −37.6[09, 10] | Kapela–Simó v1 [FT] |
| Eight, d12 = d21 | 3.51008208 | 3.51[0, 1] | same |
| Eight, d22 | 0.08114244 | 0.08[1, 2] | same |
| Eight, det d | −15.37237977 | −15.37[2, 3] | same |
| M = 0.0048828125, det d | −15.49629852 | −15.49[6, 7] | same, Table 2 |
| M = 0.0048828125, d11, d22 | −36.39482781, 0.08812147 | −36.39[4, 5], 0.08[8, 9] | same |
| M = 0.0048828125, d12 | +3.50558593 | −3.50[5, 6] (sign differs) | same |
| M = 0.1484375, d | [[−0.54964, 3.28043], [3.28043, 1.55711]] | [[−0.5[49, 50], 3.28[0, 1]], [3.28[0, 1], 1.55[7, 8]]] | same |
| M = 0.1484375, det d | −11.617057 | −11.61[7, 8] | same |

Bracket notation: −37.6[09, 10] is the interval [−37.610, −37.609], read from the rendered PDF page.
The sign of d12 for M = 0.0048828125 in Table 2 of the arXiv version is opposite to this run and to
their own value at M = 0, which is 0.0049 away in M; the determinant is unaffected. The rotating
eights were found to be fixed points at the same energy h = −1.2929708570 (residual 1.6e-15), which
the paper does not state explicitly.

In the Chen et al. convention the figure-eight (unit masses, h = −1.2929708570, T = 6.283185308069548)
has

    ω = (0.008422724708, 0.298092529005),  Krein signs σ = (−, +),
    τ = [[ 5.98569301,  0.55864691],
         [ 0.55864691, −0.01291422]],   det τ = −0.38938693,
    Δ_4 = 0.0084227 at k = (1, 0),   smallest order-2 divisor 0.0529.

Internal error indicators: |A^T J A − J| = 3.6e-14, max |Re d| = 3.8e-11, asymmetry of τ 1.5e-12.

**Independent check by frequency analysis** (`eight_fma.py`, `out_eight_fma.txt`) [DERIVED]: the
exact return map was iterated 1024 times from small normal-mode amplitudes and the rotation numbers
of z_1, z_2 measured with a Hann-windowed peak search. Measured shifts against τ·I:

| Start (|z_1|, |z_2|) | measured δω_1 | (τI)_1 | measured δω_2 | (τI)_2 |
|---|---|---|---|---|
| (0.002, 0) | −1.4813e-4 | −1.4672e-4 | | |
| (0.004, 0) | −6.1854e-4 | −5.9695e-4 | | |
| (0, 0.01) | | | −8.1452e-6 | −8.2359e-6 |
| (0, 0.02) | | | −3.2871e-5 | −3.4327e-5 |
| (0.002, 0.01) | 2.0096e-4 | 1.9505e-4 | −2.2533e-5 | −2.2647e-5 |

Agreement is 1 percent at the smaller amplitudes and 4 percent at the larger, as expected from the
neglected O(I^2) terms. Actions were measured in linear eigen-coordinates, which adds an error of the
same order.

### 4.4 Conditioning [DERIVED unless tagged]

- Loss from divisors: about log10(1/Δ_3) digits in τ (1.3 digits for the eight).
- Loss from the monodromy: the order-k jet scales like the k-th power of the largest norm of DΦ_t
  along the orbit, while the reduced quantities are O(1). Expect to lose about 3·log10 max_t‖DΦ_t‖
  digits at order 3. For the eight this is negligible in double precision (11 to 12 digits kept). It
  will not be for long orbits with close approaches.
- What the rigorous papers needed: 200-bit intervals and Taylor order 50 for the eight (rigour, not
  conditioning) [FT]; multiprecision was forced for a period-16 orbit of a quartic potential [FT];
  Chen et al.: "For ill-conditioned products we propagate the derivative in moving bases, enclosing
  the change of basis at every junction" [FT].
- Remedies: use the symmetry shortcut (jet over T/m, then m-th power); multiple shooting with
  re-centred jets; heyoka with extended or multiple precision. Hristov et al. compute monodromy
  matrices "with 160 correct digits" for their long orbits [FT], which indicates the scale of
  precision that catalogue orbits with scale-invariant period up to 800 may require even at order 1.
- Near-degenerate cases: if two multipliers nearly coincide the eigenvector matrix V is
  ill-conditioned; if the multiplier is within about 1e-6 of ±1 the classification itself is in doubt.
  Hristov et al. "discard those orbits from the list, for which there is a pair of eigenvalues that
  are very close to 1 or -1 and that do not pass our verification test" [FT].

### 4.5 Other published numbers for stability angles

- Dmitrašinović, Hudomal, Shibayama and Sugita 2018, Table II of arXiv:1705.03728 [FT]: "Moore 8:
  0.298093, 0.00842275"; "S-orbit: 0.131093, 0.470591"; further rows for other linearly stable orbits
  (not transcribed).
- Hristov, Hristova and Tanikawa 2026 [FT of arXiv v1]: eigenvalues and ω_1, ω_2 "with 40 correct
  digits" for 971 orbits in their online data; "all given digits of ω_1 and ω_2 for the Figure-8 orbit
  from [9] coincide with our first digits" ([9] is Simó 2002).
- Chen et al., supplement S4 [FT], spatial choreography "entry 5" (T ≈ 34.4657786467,
  H ≈ −1.5175335793, |J| ≈ 0.2701119007): ω ≈ (0.2026204560, 0.1604004893, 0.0695023683), Krein signs
  (−, +, +), smallest fourth-order distance > 0.0058866 at k = ±(1, 0, −3),
  τ_5 ≈ [[−3.7290, 24.3674, −15.7763], [24.3674, −29.1966, −4.0503], [−15.7763, −4.0503, −1.4288]],
  det τ_5 ≈ 11134.915619, one positive and two negative eigenvalues. Over all 154 orbits:
  Δ_4 > 5.29 x 10^-28, |D_τ| > 1.30 x 10^-3, 1/‖τ^{-1}‖_∞ > 0.0260.

---

## 5. How large is the regular region? (task part c)

### 5.1 What theory offers

- **KAM itself gives no radius.** The proof of Lemma 1 shows that the excluded relative measure is
  O(c) with the Diophantine constant γ = cρ^2, for ρ below an unspecified ρ_0 [FT, S3.3]. Chen et
  al., outlook: "The tori of Theorem 3 invite explicit radii, and Corollary 3 invites a quantitative
  form" [FT]. On explicit KAM constants in the n-body problem, Barbieri and Niederman,
  arXiv:1810.05987, introduction [FT]: "the direct application of KAM theorems to the n-body problem,
  with n ≥ 3, usually leads to pessimistic estimates on the maximal size that the perturbation can
  reach".
- **Effective (finite-time) stability near an elliptic equilibrium**, reviewed in arXiv:1509.00285,
  section 1.5 [FT]; T(r) is the time for which every solution starting within r stays within 2r:
  - no assumption: T(r) of order r^-1;
  - non-resonant up to order K: T(r) at least of order r^{-K+1}, with the caution "the neighborhood
    in which the effective stability holds depends on K and may be very small depending in particular
    on the arithmetics of α";
  - Diophantine frequency, analytic: T(r) at least of order exp((γ r^-1)^{1/(τ+1)}) (Giorgilli et al.
    1989 [REC]);
  - quadratic part of the normal form positive definite: exp(r^{−(K−3)/2n}) (Niederman 1998; Fassò,
    Guzzo and Benettin 1998; Pöschel 1999 [REC]);
  - both: doubly exponential (Morbidelli and Giorgilli 1995 [REC]); generically doubly exponential
    (Bounemoura, Fayad and Niederman, the paper itself [FT abstract]).
  These are for equilibria of flows. Their transfer to fixed points of return maps is standard [MEM]
  but was not checked. Improved a-priori bounds from a computed normal form: Guzzo, Caracciolo and
  Pinzari 2026 [ABS]. Normal forms around periodic orbits with effective stability estimates in the
  restricted problem: Jorba and Villanueva 1998 [REC].
  **Applicability to the eight** [DERIVED]: τ is indefinite (det τ < 0) and the Krein signs are
  mixed, so the convex route is closed; only the generic steep results could apply, and their
  constants are not explicit.
- **Nearest-resonance estimate** [DERIVED]. In the normal form the rotation vector at signed action I
  is ω + τI. A resonance k·ω' ∈ Z is reached on the hyperplane k·τI = m − k·ω. The smallest action at
  which it is met is
  |I|_k = δ_k / ‖τ^T k‖, restricted to the admissible orthant σ_j I_j ≥ 0, with δ_k = dist(k·ω, Z).
  Rank the low-order k by |I|_k. Resonances of order ≤ 4 are the ones that can destroy all tori at
  small radius; higher orders open chains of islands whose half-width in action is of order
  sqrt(|V_k| / |k^T τ k|), V_k the amplitude of the resonant term, of order |I|^{|k|/2} (pendulum
  approximation, Chirikov 1979 [REC; formula MEM]). Overlap of neighbouring chains is Chirikov's
  criterion for the last torus; Greene's residue criterion is sharper but is for 2-dimensional maps
  only (Greene 1979 [REC; scope MEM]).
- **Geometric boundary** (Simó 2002 [FT]): "The boundaries of the stability domain near E are the
  stable/unstable manifolds of the center manifold of the H points." This is the mechanism to look
  for in more than two degrees of freedom: codimension-one manifolds of nearby partially hyperbolic
  periodic orbits, which nearly match ("The distance between these manifolds is exponentially small
  in the distance between the points").

### 5.2 What has been measured for the figure-eight

Simó 2002, author's preprint dated 2 May 2001 [FT; text machine-extracted from PostScript]. Units:
h = −1/2, total mass 1, T ≈ 1.67611 89237 59279.

- Scan of a 2-dimensional subsection (ẋ_3, ẏ_3) of the collinear section, grid step 0.0005 on
  [0.0005, 3]^2: "We started scanning 36 x 10^6 initial data. Most of them escape very soon. After 300
  (resp. 3 000) passages through C the number of orbits which subsist is near 1.84 x 10^6 (resp.
  2.63 x 10^5). For 30 000 passages through C still more than 2.12 x 10^5 points subsist." That is 0.59
  percent of the scanned square [DERIVED]. Stop rule: min r_ij < 10^-6 or maximum distance > 10.
- Near the eight "the boundary is very sharp ... most of the points inside this part of the picture
  should subsist forever and that only a tiny fraction is affected by diffusion." Elsewhere on the
  boundary scattered points keep escaping.
- Three hyperbolic-elliptic companions H1, H2, H3 with the same energy, period
  T ≈ 1.67611 91959 47797, traces tr_1 ≈ 2.00838 77350 62189, tr_2 ≈ −0.58895 54022 02053, multiplier
  1.09587 44193 78570, ν_3 ≈ 0.29757 28352 61762. They sit "at the vertices of an equilateral triangle
  having the center at E". Along the slow family of invariant curves the rotation number "which was
  already small at E, tends to zero when we approach the boundary".
- In the scan plane E = (0.7494421911, 1.1501789858) and H3 = (0.7314393557, 1.1555045090): distance
  0.0188 [DERIVED from the printed coordinates].
- Masses: totally elliptic only inside a small triangle in mass space, "the minimum and maximum
  values of the masses in the triangle are ≈ 0.33330654 and ≈ 0.33334673". With mass changes of order
  10^-2 "essentially no point subsist". Same conclusion in Galán et al. 2002 [REC] and, as summarised
  by Chen et al., "the figure eight stays stable over a mass range of width about 10^-5" [FT].
- In angular momentum (Kapela and Simó, section 3.2 [FT]): the rotating eights stay elliptic up to
  M_pd ≈ 0.4467, where α_2 = 1/2 and a period doubling occurs; "for most of them the numerical
  simulation suggests the existence of tori, but for some resonances they seem to be destroyed."

Hristov, Hristova and Tanikawa 2026, arXiv:2510.22802v1 [FT]. Domain: Euler half-twist initial
conditions (v_x, v_y), equal unit masses, J = 0.

- Decay criterion from Martynova, Orlov and Rubinov 2009: r_max > 5d, d = 3/|E|. Scale-invariant time
  t* = t|E|^{3/2}, integrated to t* = 10^4 on a 2^-9 grid (about 171,000 points), verified by raising
  precision and by a reversibility test.
- "Stability regions" are t*_decay > 1500 (search stage) and t*_decay > 10^4 (reported). Four regions;
  the figure-eight region holds 346 of the 971 linearly stable initial conditions found.
- "Note that since we integrate only up to finite times, the regions of stability only give us an
  idea of where the true regions of bounded motion are contained."
- The 971 orbits themselves were then run at 64-bit precision "up to t* = 10^6 and none of the
  solutions found diverge from the periodic orbit".

Martynova, Orlov and Rubinov 2009 [REC]; described in [FT of Hristov et al.] as computing decay times
on the same domain, with a figure-eight region "qualitatively very similar to the one computed
previously in [9]" (Simó).

Not found: any published radius, in action or phase-space units, of the regular region of the eight,
and any decay-time map by the Hristov group centred on the eight other than the 2D-domain map above.

### 5.3 The nearest-resonance estimate tested on the eight [DERIVED]

Script `eight_H.py`, output `out_eight_H.txt`. Along the slow mode the twist drives ω_1 to zero at
I_1* = −ω_1/τ_11 = −0.0014071 (the sign agrees with σ_1 = −1), that is |z_1|* = 0.01497. Newton
searches on the exact return map from 48 starting points on that scale found exactly three other fixed
points, 120 degrees apart in arg z_1, at |z_1| = 0.01231, 0.01229, 0.01231 and |z_2| < 3e-4, with
T/T_E − 1 = 1.6239e-7, traces 2.008387735 and −0.588955397, multipliers 1.0958744 and 0.9125133. These
are Simó's H orbits (his period ratio gives 1.6239e-7 and his traces agree to 9 digits).

So "resonance distance over twist" places the bounding unstable orbits at 0.0150 against the true
0.0123, a ratio of 0.82. One orbit, one direction; this is a calibration point, not a law. It is the
closest thing in this note to candidate C3 of the charter, expressed in normal-form quantities.

---

## 6. Empirical tests of "regular for a long time" (task part d)

### 6.1 Indicators

| Indicator | Regular orbit | Chaotic orbit | Extra cost | Thresholds printed in the literature |
|---|---|---|---|---|
| Finite-time maximal Lyapunov number | decays like ln t / t | tends to σ > 0 | 1 deviation vector | ln T / T; empirical 0.00155 for T = 10^4 [FT, Maffione, Giordano, Cincotta 2011] |
| MEGNO, time-averaged Y | tends to 2; below 2 near stable periodic orbits, above near unstable ones | grows as σt/2 | 1 deviation vector plus 2 quadratures | 2.01 [FT, same]; classes Y < 2.01, 2.01 to 3, 3 to 20 [FT, same] |
| FLI | grows like log t | grows linearly in t | 1 deviation vector | time-dependent, N for N iterations of a map [FT, Maffione et al. 2011] |
| SALI = GALI_2 | constant on an n-torus, n ≥ 2 | decays as exp(−(λ_1 − λ_2)t) | 2 deviation vectors | 10^-12 and 10^-4 with "sticky chaotic" between [FT, Maffione et al. 2011, citing Skokos et al. 2004] |
| GALI_k | constant for 2 ≤ k ≤ n; t^{−2(k−n)} for n < k ≤ 2n | exponential, rate Σ(λ_1 − λ_i) | k deviation vectors | GALI_3 ≤ 10^-8 (3 d.o.f. example), GALI_4 ≤ 10^-12 by t = 500 (Hénon–Heiles) [FT, Skokos and Manos] |
| Frequency drift (FMA, NAFF) | frequencies converge like 1/T^4 with a Hann window | frequencies wander | none; needs a stored signal | none verified here, see 6.3 |
| Survival (decay time) | no escape | escape after a finite time | none | r_max > 5d, d = 3/|E| [FT, Hristov et al.]; min r_ij < 10^-6 or distance > 10 [FT, Simó] |

Supporting statements:

- MEGNO [FT, Maffione, Giordano and Cincotta, arXiv:1108.5481]: for quasi-periodic orbits
  "Y ≈ 2 − ln(1 + λ_q t)^2/(λ_q t) + O", with λ_q "the linear rate of divergence around γ_q"; for
  chaotic orbits the average grows as (σ_i/2) t; "dγ ≲ 2 or dγ ≳ 2 for stable periodic orbits (or
  resonant elliptic tori), or unstable periodic orbits (or hyperbolic tori) respectively". On the
  threshold: "one should keep in mind that a single orbit is in general dominated by the dynamics of
  its surroundings ... the threshold value of a regular orbit would be Y ∼ d where d could be taken as
  the mean value of Y over a rather small domain around the orbit." Original definitions: Cincotta
  and Simó 2000; Cincotta, Giordano and Simó 2003 [REC].
- Reliability of thresholds [FT, Maffione, Darriba, Cincotta and Giordano, arXiv:1108.2196]: "the
  theoretical fixed threshold of the MEGNO(2,0) needs to be carefully adjusted ... its threshold is
  the most sensitive to an experimental rearrangement"; "The SALI has the robustest threshold".
- GALI near a stable periodic orbit [FT, Skokos and Manos, arXiv:1412.7401, eqs. 23 and 37]: on the
  periodic orbit itself GALI_k ∝ t^{−(k−1)} for 2 ≤ k ≤ 2N−1 and t^{−2N} for k = 2N; for regular
  neighbours "the GALI_2 ... initially follows the same power law decay of the periodic orbit
  (GALI_2 ∝ t^-1), but later on it stabilizes to a constant positive value. We see that the further
  the orbit is located from the periodic one the sooner the GALI_2 deviates from the power law decay."
  Threshold policy: "a safe policy is to define this threshold to be a few orders of magnitude smaller
  than the minimum value obtained by the GALI_k for the tested regular orbits."
- Frequency analysis [FT, Laskar, arXiv:math/0305364, section 5]: for quasi-periodic KAM solutions of
  an analytic Hamiltonian system "using the weight χ_p, we can obtain an accuracy for the frequency
  analysis of order 1/T^{2p+2} on these solutions, which gives in particular 1/T^4 when using the
  Hanning window (χ_1)." Primary papers: Laskar 1990, 1993; Laskar, Froeschlé and Celletti 1992 [REC].
- FLI: Froeschlé, Lega and Gonczi 1997; Froeschlé, Guzzo and Lega 2000; Guzzo, Lega and Froeschlé
  2002; Lega, Guzzo and Froeschlé 2003; OFLI2 with second-order variational equations, Barrio 2005
  [all REC].

### 6.2 Points specific to neighbours of an elliptic periodic orbit [DERIVED]

- **Weak shear.** Close to the orbit the divergence rate of a regular neighbour is λ_q of order
  ‖τ‖·|I| per return. MEGNO approaches 2 and GALI_2 leaves its t^-1 transient only after about
  1/(‖τ‖ |I|) returns. For the eight at |z_2| = 0.01 the shear of the fast mode is 8e-6 turns per
  return: variational indicators need more than 10^5 returns to settle, while the frequency itself
  is measured to 1e-9 in 4096 returns (section 6.3). Near an elliptic orbit frequency analysis is the
  efficient tool; variational indicators become efficient near the boundary.
- **Neutral directions.** A perturbation that changes H, J or the scale moves to a neighbouring member
  of the orbit's family with a different period. The separation then grows linearly in time. This is
  regular but looks like drift in inertial coordinates. Either perturb inside the level (H0, J0), or
  measure everything on the section in reduced coordinates.
- **Detection horizon.** A neighbour at distance ρ of an orbit with unstable multiplier λ leaves the
  linear regime after about ln(ρ_esc/ρ)/ln|λ| returns. With N = 10^4 returns and ρ_esc/ρ = 10^3 only
  ln|λ| > 7e-4 is detectable.

### 6.3 Frequency drift: what was measured here [DERIVED]

`eight_fma.py`: one regular neighbour of the eight, amplitudes (0.002, 0.01), plain Hann-windowed
peak search (no iterative removal of lines). Change of the estimate when the window is doubled:

| N returns | |f_1(N) − f_1(N/2)| | |f_2(N) − f_2(N/2)| |
|---|---|---|
| 512 | 5.0e-6 | 3.9e-7 |
| 1024 | 5.4e-8 | 8.2e-9 |
| 2048 | 2.6e-8 | 3.8e-9 |
| 4096 | 1.7e-9 | 3.0e-11 |

The decay is fast but not monotone, because neighbouring lines are not removed. A proper NAFF with
line subtraction should do better. No literature threshold for frequency drift was verified for this
note; calibrate as in 6.5.

### 6.4 Known failure modes

1. **Finite run length against weak instability.** Chen et al., abstract and introduction [FT]: of 185
   catalogue entries classified as linearly stable, 75 are linearly unstable, "with some instabilities
   so weak that their characteristic growth times exceed trillions of orbital periods", "expanding
   Floquet multipliers satisfying |λ| − 1 as small as 2 x 10^-54". No simulation separates these from
   stable orbits. Hristov et al. also note that "some of the hyperbolic-elliptic orbits with a small
   Lyapunov exponent pass the initial rough test of a simulation of 100 periods" [FT].
2. **Sticky chaos.** Orbits near island boundaries mimic regular motion for long times; the SALI
   literature reserves a "sticky chaotic" band between its two thresholds, and MEGNO values in
   (2.01, 3) are read as "slight unstable (or even regular)" [FT, both Maffione papers]. Stickiness
   and cantori: Efthymiopoulos et al. 1997; Meiss 1992, 2015 [REC].
3. **Slow diffusion in more than two degrees of freedom.** Tori do not separate (section 1.2). Simó
   on the eight: points inside "remain confined (except by Arnol'd diffusion and by the small lack of
   coincidence of the manifolds, both of them exponentially small phenomena)" [FT]. Detection of
   Arnold diffusion needs very long runs (Lega, Guzzo and Froeschlé 2003 [REC]). Chaotic but
   long-lived orbits ("stable chaos"): Milani and Nobili 1992 [REC].
4. **Numerical chaos.** Trani et al. 2024, abstract [FT]: "Integration errors manifest as numerical
   chaos, artificially enhancing the mixing of the phase space and affecting the reliability of
   individual simulations". Hristov et al. verify decay times by raising precision until all points
   agree and by a reversibility test [FT].
5. **Indicator artefacts.** Dependence on the initial deviation vectors: Barrio, Borczyk and Breiter
   2009 [REC, title only]. FLI has no reference value for regular motion [FT, Maffione, Giordano,
   Cincotta: "it does not provide any reference value for regular motion"].
6. **Threshold drift with run length.** The MEGNO threshold "is just an estimation of the value to be
   used" [FT]; GALI thresholds are system-specific [FT].

### 6.5 Recommended protocol for scoring one neighbourhood

Design goals: both outcomes must occur within each orbit's sample (regular near the centre, not
regular farther out) and across orbits (elliptic orbits against unstable controls); every threshold
is calibrated on cases whose status is known.

1. **Prerequisites per orbit.** Fixed point of the reduced return map to the working precision;
   ω, σ, V from section 3; τ if the order-3 jet is affordable.
2. **Sample points.** On the level (H0, J0), in section coordinates y = y0 + 2 Re(Σ_j v_j z_j) with
   z_j = ρ a_j e^{iφ_j}. Directions a on the unit simplex of actions (for n = 2: slow mode only, fast
   mode only, three mixed), 4 random phase pairs each, radii ρ on a geometric ladder with ratio 2.
   Start the ladder at ρ_0 = 0.05 ρ_res, where ρ_res is the nearest-resonance radius of section 5.1
   (or, without τ, the smallest ρ at which 1 percent of samples escape), and continue until every
   sample escapes. About 20 samples per radius.
3. **Integration.** Taylor integrator, tolerance at rounding level, N = 4096 returns for the standard
   run and N = 65,536 for a 10 percent subsample. Precedents: 1500 returns for the illustration of
   Chen et al. [FT]; 30,000 section passages (5,000 revolutions) in Simó's scan [FT]; t* = 10^4 for
   decay maps and 10^6 for confirmation in Hristov et al. [FT].
4. **Per-sample scores.**
   - Survival: escape by r_max > 5d, d = 3/|E|, or collision by min r_ij < 10^-6 [FT for both rules].
   - Frequency drift: δ = max_j |f_j(first half) − f_j(second half)| from the section series
     z_j(k) = (V^{-1}(y_k − y0))_j, Hann window; and the convergence ratio between N/2 and N.
   - One variational indicator for corroboration: GALI_{2n} time to a threshold, or MEGNO, in the
     reduced variables. Use literature thresholds only as starting values (MEGNO 2.01; GALI_4 10^-12).
   - At the two smallest radii: compare measured frequency shifts with τI. Disagreement beyond 10
     percent indicates an error in τ or a resonance, not chaos.
5. **Calibration of the drift threshold.** Take the distribution of δ over (i) samples at ρ_0 around
   orbits whose order-4 margin and twist are comfortably non-zero and (ii) samples that later escape,
   truncated before escape. Put the threshold between the two distributions and report the overlap.
   In the one case measured here regular drift at N = 4096 was 2e-9.
6. **Decision per radius.** f(ρ) = fraction of samples that survive and have δ below threshold.
   Report the whole curve and ρ_50, the radius where f falls to 1/2.
7. **Decision per orbit, with horizon.** "Regular at horizon N" if f(ρ) → 1 as ρ decreases over at
   least three radii (the density-one signature of section 1.1). "Not regular at horizon N" if
   f(ρ) stays below 1/2 at all radii above the detection horizon of section 6.2. Otherwise
   "undecided". Always state N and the smallest detectable ln|λ|.
8. **Controls.** Negative: the hyperbolic-elliptic companions of the eight (multiplier 1.0959,
   e-folding in 11 returns) and catalogue orbits certified unstable by Chen et al. Positive: the
   eight itself, where f(ρ) should reach 1 well inside |z_1| = 0.0123. Robustness: repeat 5 percent of
   samples with tolerance tightened by 10^3, reversed in time, and with different deviation vectors.

---

## 7. Implementation recipe

1. Refine the periodic orbit as a fixed point of the reduced return map on its level (H0, J0); Newton
   on the section until the residual is at rounding level. Record T, H, J, and for relative periodic
   orbits the rotation angle.
2. Detect symmetries Φ_{T/m}(x0) = G x0. If present, plan to work with the shorter map Q and take the
   m-th power (section 2.3).
3. Choose the reduction: route A (explicit reduced coordinates, planar, unit masses) or route B
   (slices; needed for unequal masses and for space). Section 4.2.
4. Integrate the order-3 variational system with `hy.var_ode_sys(rhs, state_vars + [hy.par[0]], order=3)`
   on ds/dt-scaled equations dx/ds = T f(x), s from 0 to 1, tolerance 1e-18 or tighter. Divide by α!.
5. Compose polynomials to get P(y) to degree 3: energy (and angular-momentum) constraint, return-time
   (and rotation) correction, projection. Five fixed-point passes are enough at degree 3.
6. Check A^T J_S A = J_S to 1e-10 or better. If it fails, raise precision before going on.
7. Eigen-decomposition, Krein signs, normalisation Ω(a_j, b_j) = σ_j/2 (steps 1 to 3 of section 3).
8. Compute Δ_4 over all k with 0 < |k|_1 ≤ 4 (40 vectors for n = 2, 128 for n = 3), and Δ_3.
9. Homological step and resonant coefficients (steps 5 to 7 of section 3). Check Re d_jl ≈ 0.
10. τ_jl = m σ_l Im d_jl/(4π^2) (m = 1 without symmetry). Check symmetry. Store τ, det τ,
    1/‖τ^{-1}‖_∞, inertia of τ, and the scale-free τ|H|^{-1/2}.
11. Estimate accuracy: repeat with a different starting phase on the orbit and with tolerance changed
    by 10^3; the spread is the error bar. If it exceeds 1 percent of |det τ|, move to extended
    precision.
12. Verify τ by frequency analysis at two small amplitudes (section 4.3).
13. Compute nearest-resonance radii |I|_k for |k|_1 ≤ 6 (section 5.1).
14. Run the neighbourhood protocol of section 6.5.
15. Store per orbit: ω, σ, Δ_3, Δ_4, τ, det τ, error bars, f(ρ), ρ_50, N, thresholds used.

Working reference implementation of steps 1 and 4 to 10 for route A: `notes/03_support/eight_twist.py`
(about 200 lines, runs in 2 s).

---

## 8. Validation targets

Numbers an implementation must reproduce. Units as stated per row.

| # | Target | Value | Source and tag |
|---|---|---|---|
| 1 | Figure-eight stability angles (any units) | ν_1 ≈ 0.00842 27247 08131, ν_2 ≈ 0.29809 25290 04750 | Simó 2002, author's preprint, section 4 [FT] |
| 2 | Same, lower precision | 0.298093, 0.00842275 | Dmitrašinović et al. 2018, Table II [FT of arXiv:1705.03728] |
| 3 | Eight, multipliers of the reduced return map | 0.998599982092038[3,4] ∓ i 0.05289684079206[06,07]; −0.29759666751871[29,30] ± i 0.95469169027584[84,85] | Kapela–Simó arXiv v1, section 5.2 [FT] |
| 4 | Eight, fixed point in reduced coordinates (q1, q2, p1, p2), unit masses, h = −1.2929708570 | (1.990983769917805[2,3], 0.995491884958902[6,7], −0.34790196496310[19,20], 0.69580392992620[39,40]) | same [FT] |
| 5 | Eight, torsion in the Kapela–Simó convention | d11 ∈ −37.6[09,10]; d12 = d21 ∈ 3.51[0,1]; d22 ∈ 0.08[1,2]; det ∈ −15.37[2,3] | same [FT]; reproduced, section 4.3 [DERIVED] |
| 6 | Eight, cubic normal-form coefficients | c11 ∈ −235.97[4,5] + i 12.[499,500]; c12 ∈ 22.02[3,4] − i 1.16[6,7]; c21 ∈ −6.56[3,4] + i 21.05[5,6]; c22 ∈ −0.15[1,2] + i 0.48[6,7] | same [FT]; reproduced up to complex conjugation [DERIVED] |
| 7 | Rotating eight M = 0.0048828125, same h | x = (1.99093165934726[5,6], 1.00891201424929[20,21], −0.35720356479085[83,84], 0.69594446838582[83,84]); multipliers 0.998512197[6,7] ∓ i 0.05452883[4,5], −0.29874539[1,2] ± i 0.95433285[1,2]; det d ∈ −15.49[6,7] | Kapela–Simó Table 2 [FT]; reproduced [DERIVED] |
| 8 | Rotating eight M = 0.1484375, same h | x = (1.95151129154493[04,05], 1.37517486704577[18,19], −0.70657699537120[14,15], 0.83553626775480[04,05]); multipliers 0.65401844[6,7] ∓ i 0.756478[599,600], −0.62092254[4,5] ± i 0.78387192[4,5]; det d ∈ −11.61[7,8] | same [FT]; reproduced [DERIVED] |
| 9 | Period doubling of the rotating eights | M_pd ≈ 0.4467 (α_2 = 1/2) | Kapela–Simó section 3.2 [FT]; not reproduced |
| 10 | Companions H of the eight (h = −1/2, total mass 1) | T_H ≈ 1.67611 91959 47797 against T_E ≈ 1.67611 89237 59279; tr_1 ≈ 2.00838 77350 62189; tr_2 ≈ −0.58895 54022 02053; multiplier 1.09587 44193 78570; ν_3 ≈ 0.29757 28352 61762 | Simó 2002 preprint [FT]; traces and period ratio reproduced, section 5.3 [DERIVED] |
| 11 | Eight in the Chen et al. convention (unit masses, h = −1.2929708570) | σ = (−, +); τ = [[5.98569301, 0.55864691], [0.55864691, −0.01291422]]; det τ = −0.38938693 | this note [DERIVED]; equals row 5 through d^KS = −2π diag(σ) τ diag(σ) |
| 12 | Spatial choreography, entry 5 of Chen et al. | ω ≈ (0.2026204560, 0.1604004893, 0.0695023683); σ = (−, +, +); det τ_5 ≈ 11134.915619; τ_5 as in section 4.5 | arXiv:2612.37210v1, S4 [FT]; not reproduced (initial conditions not fetched) |
| 13 | Mass range of the elliptic eight (total mass 1) | masses between ≈ 0.33330654 and ≈ 0.33334673 | Simó 2002 preprint, section 5 [FT]; not reproduced |
| 14 | Survival counts in Simó's scan | 1.84 x 10^6, 2.63 x 10^5, > 2.12 x 10^5 of 36 x 10^6 after 300, 3,000, 30,000 passages | same, section 3 [FT]; not reproduced |
| 15 | Frequency-analysis accuracy on a regular orbit | error ∝ 1/T^4 with a Hann window | Laskar, arXiv:math/0305364 [FT] |

---

## 9. Prior art verdict

No novelty is claimed. What exists, as far as the sources read here show:

- **Order-4 non-resonance plus twist, rigorously, for a catalogue: yes, for spatial equal-mass
  orbits.** Chen, Chen, Liang and Yuille, arXiv:2612.37210v1 (22 December 2026) [FT]: 154
  inequivalent orbits, all with certified Δ_4 > 0 and det τ ≠ 0, including 108 from the Li–Liao 3D
  catalogue; 75 further Li–Liao "stable" entries shown linearly unstable. Twist data are tabulated
  (their Table S2). Open in their own words: explicit radii, measure bounds, unequal masses for the
  KAM step, "the unequal-mass tables of the same catalogue and the planar catalogues are natural next
  targets".
- **Planar, zero angular momentum catalogue: non-resonance done, twist not.** Hristov, Hristova and
  Tanikawa, arXiv:2510.22802v1 [FT]: 971 linearly stable orbits; "All i.c.s satisfy it [the
  non-resonance condition]"; "Checking of the twist condition remains for future work"; "It would be
  excellent to prove the KAM-stability rigorously as done for the Figure-8". One web search on
  24 December 2026 found no later paper computing the twist for these 971 orbits. That is weak
  evidence of absence.
- **Single orbits:** figure-eight non-rigorously (Simó 2002 [FT]); figure-eight and two rotating
  eights rigorously (Kapela and Simó [FT]); one spatial orbit conditionally (Bešević 2026, Zenodo;
  known only through its citation in Chen et al. [FT of the citation]).
- **Empirical neighbourhood maps:** decay-time or survival maps on two-dimensional slices of initial
  conditions (Simó 2002 [FT]; Martynova, Orlov and Rubinov 2009 [REC]; Hristov et al. 2026 [FT]);
  global regular fractions without reference to periodic orbits (Trani et al. 2024 [FT abstract]).
  Not found: frequency-map, MEGNO or GALI scoring of the neighbourhood of each orbit across a
  catalogue of three-body periodic orbits, and no measured radius of a regular region in normal-form
  units. The search for these was two web queries; it is not a literature review.
- **A symbolic predictor of the outcome (the campaign's goal):** nothing found in these sources. The
  nearest idea is the syzygy-sequence pattern per stability region in Hristov et al. [FT], which is
  descriptive.

---

## 10. Sources and how each identifier was checked

Checked on 24 December 2026. "Crossref" means the DOI was resolved through the Crossref API and the
returned authors, title, venue, volume and pages match. "arXiv" means the abstract page or PDF was
fetched and the title and authors match.

Read in full text:

- Y. Chen, Y. Chen, K. Liang, A. Yuille, "Linear and KAM stability of spatial three-body orbits, and
  their continuation to unequal masses", arXiv:2612.37210v1 [math.DS], 22 Dec 2026. arXiv: PDF and
  abstract page fetched. [FT: sections 1, 2, 4, 6, 7, Methods M8, supplement S2, S3, S4, S10]
- T. Kapela, C. Simó, "Rigorous KAM results around arbitrary periodic orbits for Hamiltonian systems",
  arXiv:1105.3235v1 (only version on arXiv). Journal: Nonlinearity 30(3) (2017) 965–986,
  doi:10.1088/1361-6544/aa4ff3 (Crossref). [FT of arXiv v1; journal text not opened]
- C. Simó, "Dynamical properties of the figure eight solution of the three-body problem", in Celestial
  Mechanics (Evanston 1999), Contemporary Mathematics 292, AMS 2002, 209–228,
  doi:10.1090/conm/292/04926 (Crossref). [FT of the author's preprint
  `zeus.maia.ub.edu/dsg/2001/0104simo.ps.gz`, 19 pages; figures not viewed]
- I. Hristov, R. Hristova, K. Tanikawa, "An extensive search for stable periodic orbits of the
  equal-mass zero angular momentum three-body problem", arXiv:2510.22802v1; New Astronomy 125 (2026)
  102528, doi:10.1016/j.newast.2026.102528 (Crossref). [FT of arXiv v1]
- A. Bounemoura, B. Fayad, L. Niederman, "Double exponential stability for generic real-analytic
  elliptic equilibrium points", arXiv:1509.00285v1. Published as "Super-exponential stability for
  generic real-analytic elliptic equilibrium points", Advances in Mathematics 366 (2020) 107088,
  doi:10.1016/j.aim.2020.107088 (Crossref). [FT of the introduction]
- B. Fayad, "Lyapunov unstable elliptic equilibria", arXiv:1809.09059v3; J. Amer. Math. Soc. 36 (2023)
  81–106, doi:10.1090/jams/997 (Crossref). [FT of abstract and first page]
- Ch. Skokos, T. Manos, "The Smaller (SALI) and the Generalized (GALI) Alignment Indices: Efficient
  Methods of Chaos Detection", arXiv:1412.7401; Lecture Notes in Physics 915 (2016) 129–181,
  doi:10.1007/978-3-662-48410-4_5 (Crossref). [FT of the passages quoted]
- J. Laskar, "Frequency map analysis and quasiperiodic decompositions", arXiv:math/0305364. [FT of
  section 5]
- N. P. Maffione, C. M. Giordano, P. M. Cincotta, "Testing a fast dynamical indicator: The MEGNO",
  arXiv:1108.5481; Int. J. Non-Linear Mech. 46 (2011) 23–34, doi:10.1016/j.ijnonlinmec.2010.06.008
  (Crossref). [FT of the passages quoted]
- N. P. Maffione, L. A. Darriba, P. M. Cincotta, C. M. Giordano, "A comparison of different indicators
  of chaos based on the deviation vectors: application to symplectic mappings", arXiv:1108.2196;
  Celest. Mech. Dyn. Astron. 111 (2011) 285–307, doi:10.1007/s10569-011-9373-z (Crossref). [FT of
  section 2]
- V. Dmitrašinović, A. Hudomal, M. Shibayama, A. Sugita, "Linear stability of periodic three-body
  orbits with zero angular momentum and topological dependence of Kepler's third law: a numerical
  test", arXiv:1705.03728; J. Phys. A 51 (2018) 315101, doi:10.1088/1751-8121/aaca41 (Crossref). [FT
  of Table II]
- S. Barbieri, L. Niederman, "Sharp Nekhoroshev estimates for the three-body problem around periodic
  orbits", arXiv:1810.05987v1; J. Differential Equations 268 (2020) 3749–3780,
  doi:10.1016/j.jde.2019.10.013 (Crossref). [FT of abstract and introduction. Despite the title it
  treats the planetary and restricted problems by periodic averaging, not neighbourhoods of the orbits
  studied here]
- A. A. Trani, N. W. C. Leigh, T. C. N. Boekholt, S. Portegies Zwart, "Isles of regularity in a sea of
  chaos amid the gravitational three-body problem", arXiv:2403.03247v3; A&A 689 (2024) A24,
  doi:10.1051/0004-6361/202449862 (Crossref). [FT of abstract]
- M. Guzzo, C. Caracciolo, G. Pinzari, "Improved stability estimates at elliptic equilibria of
  Hamiltonian systems", arXiv:2601.18268v1; Discrete Contin. Dyn. Syst. (2026),
  doi:10.3934/dcds.2026063 (Crossref). [ABS]

Bibliographic record only (DOI resolved through Crossref, text not opened):

- Z. Shang, "A note on the KAM theorem for symplectic mappings", J. Dynam. Differential Equations 12
  (2000) 357–383, doi:10.1023/A:1009068425415. Its content is known here only through the quotation in
  Chen et al. The preprint server (archive.mpim-bonn.mpg.de/id/eprint/375) returned HTTP 503.
- T. Kapela, C. Simó, Nonlinearity 20 (2007) 1241–1255, doi:10.1088/0951-7715/20/5/010.
- G. E. Roberts, Ergodic Theory Dynam. Systems 27 (2007) 1947–1963, doi:10.1017/S0143385707000284.
- J. Galán, F. J. Muñoz-Almaraz, E. Freire, E. Doedel, A. Vanderbauwhede, Phys. Rev. Lett. 88 (2002)
  241101, doi:10.1103/PhysRevLett.88.241101.
- A. Chenciner, J. Féjoz, R. Montgomery, "Rotating Eights: I", Nonlinearity 18 (2005) 1407–1424,
  doi:10.1088/0951-7715/18/3/024.
- C. Wulff, M. Roberts, "Hamiltonian systems near relative periodic orbits", SIAM J. Appl. Dyn. Syst. 1
  (2002) 1–43, doi:10.1137/S1111111101387760.
- R. Douady, Ann. Sci. École Norm. Sup. 21 (1988) 1–46, doi:10.24033/asens.1549.
- L. H. Eliasson, B. Fayad, R. Krikorian, "KAM-tori near an analytic elliptic fixed point", Regul.
  Chaotic Dyn. 18 (2013) 801–831, doi:10.1134/S1560354713060154 (arXiv:1401.5748); "Around the
  stability of KAM tori", Duke Math. J. 164 (2015) 1733–1775, doi:10.1215/00127094-3120060.
- B. Fayad, R. Krikorian, "Herman's last geometric theorem", Ann. Sci. École Norm. Sup. 42 (2009)
  193–219, doi:10.24033/asens.2093.
- A. Giorgilli, A. Delshams, E. Fontich, L. Galgani, C. Simó, J. Differential Equations 77 (1989)
  167–198, doi:10.1016/0022-0396(89)90161-7.
- F. Fassò, M. Guzzo, G. Benettin, Comm. Math. Phys. 197 (1998) 347–360, doi:10.1007/s002200050454.
- L. Niederman, Nonlinearity 11 (1998) 1465–1479, doi:10.1088/0951-7715/11/6/002.
- J. Pöschel, Internat. Math. Res. Notices 1999(4) 203, doi:10.1155/S1073792899000100 (Crossref gives
  no title for this DOI).
- A. Morbidelli, A. Giorgilli, J. Stat. Phys. 78 (1995) 1607–1617, doi:10.1007/BF02180145.
- À. Jorba, J. Villanueva, Physica D 114 (1998) 197–229, doi:10.1016/S0167-2789(97)00194-2.
- B. V. Chirikov, Phys. Rep. 52 (1979) 263–379, doi:10.1016/0370-1573(79)90023-1.
- J. M. Greene, J. Math. Phys. 20 (1979) 1183–1201, doi:10.1063/1.524170.
- C. Simó, A. Vieiro, Nonlinearity 22 (2009) 1191–1245, doi:10.1088/0951-7715/22/5/012.
- A. I. Martynova, V. V. Orlov, A. V. Rubinov, "The structure of non-hierarchical triple system
  stability regions", Astronomy Reports 53 (2009) 710–721, doi:10.1134/S1063772909080034.
- P. M. Cincotta, C. Simó, A&AS 147 (2000) 205–228, doi:10.1051/aas:2000108 (publisher PDF returned
  HTTP 403).
- P. M. Cincotta, C. M. Giordano, C. Simó, Physica D 182 (2003) 151–178,
  doi:10.1016/S0167-2789(03)00103-9.
- C. Froeschlé, E. Lega, R. Gonczi, Celest. Mech. Dyn. Astron. 67 (1997) 41–62,
  doi:10.1023/A:1008276418601.
- C. Froeschlé, M. Guzzo, E. Lega, Science 289 (2000) 2108–2110, doi:10.1126/science.289.5487.2108.
- M. Guzzo, E. Lega, C. Froeschlé, Physica D 163 (2002) 1–25, doi:10.1016/S0167-2789(01)00383-9.
- E. Lega, M. Guzzo, C. Froeschlé, Physica D 182 (2003) 179–187, doi:10.1016/S0167-2789(03)00121-0.
- R. Barrio, Chaos Solitons Fractals 25 (2005) 711–726, doi:10.1016/j.chaos.2004.11.092.
- R. Barrio, W. Borczyk, S. Breiter, Chaos Solitons Fractals 40 (2009) 1697–1714,
  doi:10.1016/j.chaos.2007.09.084.
- Ch. Skokos, J. Phys. A 34 (2001) 10029–10043, doi:10.1088/0305-4470/34/47/309.
- Ch. Skokos, T. Bountis, Ch. Antonopoulos, Physica D 231 (2007) 30–54,
  doi:10.1016/j.physd.2007.04.004.
- J. Laskar, Icarus 88 (1990) 266–291, doi:10.1016/0019-1035(90)90084-M; Physica D 67 (1993) 257–281,
  doi:10.1016/0167-2789(93)90210-R.
- J. Laskar, C. Froeschlé, A. Celletti, Physica D 56 (1992) 253–269, doi:10.1016/0167-2789(92)90028-L.
- C. Efthymiopoulos, G. Contopoulos, N. Voglis, R. Dvorak, J. Phys. A 30 (1997) 8167–8186,
  doi:10.1088/0305-4470/30/23/016.
- J. D. Meiss, Rev. Mod. Phys. 64 (1992) 795–848, doi:10.1103/RevModPhys.64.795; Chaos 25 (2015)
  097602, doi:10.1063/1.4915831.
- A. Milani, A. M. Nobili, Nature 357 (1992) 569–571, doi:10.1038/357569a0.
- J. Gimeno, À. Jorba, M. Jorba-Cuscó, N. Miguel, M. Zou, Appl. Math. Comput. 442 (2023) 127743,
  doi:10.1016/j.amc.2022.127743.
- H. Rein, D. Tamayo, MNRAS 459 (2016) 2275–2285, doi:10.1093/mnras/stw644 (arXiv:1603.03424).
- F. Biscani, D. Izzo, MNRAS 504 (2021) 2614–2628, doi:10.1093/mnras/stab1032 (the heyoka paper).

---

## 11. Not verified

- **Shang's theorem** was not read; its hypotheses and estimates are taken from the quotation in
  supplement S3.2 of Chen et al. The generalisation of Lemma 1 to n = 2 in section 1.4 is mine.
- **Chen et al. is a three-day-old preprint (v1).** Its statements are quoted as written; neither its
  certificates nor its data archive were examined, and entry 5 was not recomputed.
- **Kapela and Simó: only arXiv v1 was read.** The journal version may differ, in particular in the
  formula below eq. (9) and in the sign of d12 in Table 2.
- **Simó 2002:** read from the author's PostScript preprint by a text extractor written for this
  note. Digits were copied from that extraction; figures (the stability region plots) were not
  viewed, so nothing here describes their shape.
- **Route B of section 4.2** (slices in inertial coordinates, spatial case, unequal masses) is
  designed but not run. Everything run here is planar with unit masses in the Kapela–Simó reduced
  coordinates.
- **Section 2.2, spatial case at J = 0:** the degeneracy argument is my derivation; no source was
  found that states it. "Zero angular momentum implies planar motion" is quoted from memory.
- **Conditioning estimates of section 4.4** (digits lost) are heuristics, tested only on the eight,
  which is well conditioned.
- **Transfer of the equilibrium results of section 5.1 to return maps** is asserted from memory.
- **The pendulum width formula, Chirikov overlap and the scope of Greene's criterion** are from
  memory; only the bibliographic records were checked.
- **Frequency-drift thresholds used in the literature** (Laskar, Robutel and Laskar, Valluri and
  Merritt, and others) were not verified and none is quoted. The MEGNO and FLI primary papers were not
  opened; their properties are quoted from the two Maffione et al. papers.
- **The nearest-resonance estimate** has one data point (ratio 0.82 for the eight). The frequency
  drift numbers of section 6.3 come from one orbit and a simplified estimator.
- **The protocol of section 6.5 has not been run.** Its numerical choices (20 samples per radius,
  ratio 2, N = 4096 and 65,536) are proposals sized from the measurements in 4.3 and 6.3, not values
  taken from a source.
- **Prior art:** the searches were a handful of web queries on 24 December 2026. Project policy
  requires an independent human literature review before any novelty statement.
- Bešević 2026 (Zenodo) and the 2025 Lund bachelor thesis on the eight's stability radius, which a
  search result mentioned, were not opened.
