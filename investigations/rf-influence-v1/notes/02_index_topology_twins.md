# Note 02 — Index theory, topological symbols and twin orbits as predictors of linear stability

Written 24 December 2026 by an AI research agent for the rf-influence-v1 campaign. Units: G = 1.
This note makes no novelty claim; see "Prior art verdict" for what was and was not found.

## 0. How to read this note

**Evidence tags.**

- **[FT]** I opened the full text (arXiv PDF, open-access PDF or author copy) and read the passage.
- **[FT2]** I read the statement as quoted in the full text of a *different* paper, which is named.
- **[ABS]** abstract only (publisher page, Crossref, OpenAlex or arXiv abstract).
- **[REC]** bibliographic record only.
- **[MEM]** from my own memory, not checked.
- **[DERIVED]** my own derivation, shown in the text.
- **[RUN]** I ran code in this session; scripts and captured output are in `notes/02_support/`.

**How identifiers were checked.** arXiv ids: the arXiv API or abstract page returned that title and
those authors. DOIs: the Crossref API returned a record with that title and those authors. I did
not follow `doi.org` redirects. Details per reference are in section 9.

**Main points, in one screen.**

1. For any multiplier-free point ω = e^{iθ} of the unit circle, the parity of the ω-Morse index is
   *identical* to the sign of the characteristic polynomial of the monodromy matrix at ω
   (Bolotin and Treschev's generalised Hill formula [FT]). For θ ≠ 0 no symmetry reduction is
   needed. For the planar three-body problem this reads
   (−1)^{i_θ} = sign[(2cos θ − T1)(2cos θ − T2)], with T_j = λ_j + 1/λ_j the two reduced traces
   [DERIVED, section 1.3; checked numerically on the figure-eight at 349 values of θ, RUN].
2. Parity at ω = 1 and ω = −1 gives only *sufficient conditions for instability*. With a 2×2
   reduced return map the two parities decide stability completely. With a 4×4 reduced map (planar
   three-body problem) they cannot separate stable orbits from doubly hyperbolic or
   complex-unstable ones [DERIVED, section 1.4].
3. On the 4,860 published free-fall orbits (all unstable) index parity would flag 198 orbits
   (4.1 %); the other 4,662 have det(I − P) > 0 and det(I + P) > 0, exactly like a stable orbit
   [RUN on the published eigenvalues].
4. What does decide stability topologically is the *whole* function θ ↦ i_θ on (0, π): its total
   variation equals the number of elliptic pairs when multipliers are simple. Computing it needs
   the same information as Floquet theory, so as a predictor it restates the definition of
   stability (the charter rules that out as a "solution").
5. Twin pairs exist in the three-body catalogues (11 + 13 published pairs, one linearly stable and
   one elliptic-hyperbolic member). The twin with the smaller scale-invariant period (hence
   smaller action) is the stable one in 7 of 11 and 8 of 13 pairs; 14 of the 23 distinct pairs
   [RUN]. There is no universal action ordering. This is what the literature predicts beyond two
   degrees of freedom (Dullin and Meiss 1998 [FT]); the torsion matrix of the figure-eight is
   indefinite (Kapela and Simó [FT]).
6. Half of the 971 published "linearly stable" starting states have their smaller stability angle
   below 3.1e-4 (in units of full turns), a quarter below 9e-8, a tenth below 2.6e-13 [RUN]. All
   971 pass the order-4 non-resonance test only in the exact-arithmetic sense. A double-precision
   labeller cannot reproduce these labels.
7. The syzygy rules of Hristov, Hristova and Tanikawa reproduce the four region labels for
   971 of 971 starting states [RUN]. The rules were stated for stable orbits only; nobody has
   reported how many *unstable* orbits satisfy them.
8. The Fourier-truncated Hill matrix works for the figure-eight and fails for orbits with close
   approaches (moth I: tidal Fourier coefficients still of size 1 at harmonic 400) [RUN]. This
   matters for candidates C1 and C4 of the charter.

---

## 1. Index theory: Morse index, Maslov-type index and linear stability (question a)

### 1.1 Objects and notation

- Configuration space of dimension m; Lagrangian L(x, ẋ, t) strictly convex in ẋ; γ a τ-periodic
  solution. For three bodies in the plane m = 6, or m = 4 after fixing the centre of mass.
- **Monodromy matrix** P (2m × 2m, symplectic): the linearised period map. Its eigenvalues are the
  Floquet multipliers. They come in pairs (λ, 1/λ).
- **Reduced return map** P̃ (2n_r × 2n_r): P with the unit multipliers forced by the conserved
  quantities removed. Planar three-body problem: 12 multipliers, 8 equal to 1, 4 left, so
  n_r = 2 [FT: Hristov et al. 2024 JPCS, citing Roberts 2007: "eight of the eigenvalues of M are
  equal to 1. The linear stability is determined by the other four"].
- **Reduced traces** T_j = λ_j + 1/λ_j, j = 1..n_r. An elliptic pair has T_j = 2cos(2πν_j) in
  (−2, 2), with ν_j the stability angle in turns. T_j > 2: hyperbolic pair with positive
  multipliers ("direct"). T_j < −2: hyperbolic with negative multipliers ("inverse"). T_1, T_2
  complex conjugate: complex quadruple ("loxodromic").
- **ω-index** i_ω(γ), ω = e^{iθ} on the unit circle: the number of negative directions of the second
  variation h(ξ) = ∫_0^τ (|ξ'|² − ξᵀ ∇²V(γ(t)) ξ) dt (for L = |ẋ|²/2 − V) on vector fields with
  ξ(t + τ) = ω ξ(t). The ordinary **Morse index** is i_1. Bott's index for antiperiodic variations
  is i_{−1}.
- **Maslov-type (Conley–Zehnder) index** of the linearised Hamiltonian flow: for
  Legendre-convex Lagrangians it equals the Morse index. Quote: "the Morse index of an extremal
  loop is equal to its Conley-Zehnder index", m⁻(x) = i_1(γ_x), attributed to Viterbo and to Long
  and An [FT: Deng and Offin 2022, Theorem 3]. For every ω: φ_ω(x) = i_ω(γ), ν_ω(x) = ν_ω(γ)
  [FT2: Long's book p. 172, as Lemma 2.3 of Hu, Long and Sun 2014].
- "Degrees of freedom" below: N_red is the number of degrees of freedom after all symmetries are
  removed. The return map on an energy level then has n_r = N_red − 1 multiplier pairs. So
  "2 reduced degrees of freedom" means P̃ is 2×2 (restricted problem, collinear or isosceles
  three-body problem) and "3 reduced degrees of freedom" means P̃ is 4×4 (planar three-body
  problem at fixed angular momentum).

### 1.2 Theorems, with hypotheses

**(A) Hill's formula.** Bolotin and Treschev 2010, Theorem 5.1 [FT]. Hypotheses: smooth
time-periodic Lagrangian on TM, strictly convex in velocity; γ a τ-periodic trajectory; H the
Hessian operator of the action on τ-periodic W^{1,2} fields; Q the parallel-transport monodromy.

> "det(I − P) = σ(−1)^m β det H, where β = e^{−mτ} det²(e^τ I − Q), σ = det Q."
> "β > 0 and σ = ±1 depending on whether ... the trajectory γ preserves or reverses orientation.
> If M is orientable, then σ = 1 always."

Generalised form (their eq. 1.5) for any complex ρ: ρ^{−m} det(P − ρI) = σ(−1)^m β det H_ρ, with
H_ρ the Hessian on ρ-quasi-periodic fields. Consequence stated on their p. 49:

> "(−1)^{ind_ρ γ} = sign det H_ρ = σ(−1)^m sign(ρ^{−m} det(ρI − P))" for |ρ| = 1, "if ρ is not an
> eigenvalue of P".

**(B) Instability from parity, non-degenerate fixed-period case.** Bolotin and Treschev,
Corollary 5.2 [FT]:

> "Suppose the trajectory γ is nondegenerate and σ(−1)^{m+ind γ} < 0. Then γ has a real multiplier
> ρ > 1."

Their proof is one line: F(ρ) = det(ρI − P) has F(1) < 0 and F(+∞) = +∞. The same statement, also
for Lagrangians that are not Legendre convex (Morse index replaced by a spectral-flow index), is
Theorem 1 and Corollary 1 of Portaluri, Wu and Yang 2021 [FT]:

> "(OR) x is orientation preserving and ι_Mor(x) + n is odd; (NOR) x is non orientation preserving
> and ι_Mor(x) + n is even; then x is linearly unstable."

Hypotheses there: n-dimensional Riemannian manifold, non-autonomous Lagrangian, strictly convex
(L1) and "exactly quadratic in the velocities" (N2).

**(C) Closed geodesics.** Bolotin and Treschev, Corollary 5.3 [FT]: "Suppose the closed geodesic γ
is nondegenerate and σ(−1)^{m+ind γ} > 0. Then ... F(ρ) = det(ρI − P) has a real root ρ > 1." Note
the opposite sign to (B): one multiplier pair is lost to the time-translation symmetry. "In
particular, nondegenerate closed geodesics of locally minimal length on an even-dimensional
orientable manifold are exponentially unstable." Poincaré's surface theorem as they state it:
"Let γ be a closed geodesic on a 2-dimensional Riemannian manifold. If γ² is nondegenerate, then γ
has hyperbolic (elliptic) type if and only if ind γ² is even (odd)." They credit Bolotin 1988,
Treschev 1988, and "recently" Hu and Sun 2009 "using the theory of Maslov index".
Hu, Portaluri and Yang 2019 extend the criterion to semi-Riemannian closed geodesics [ABS, seen
only through a search-engine summary of arXiv:1706.07619].

**(D) Antiperiodic index.** Bolotin and Treschev p. 50 [FT]: "(−1)^{ind_{−1} γ} = σ sign F(−1).
Thus, if ind_{−1} γ is odd, there exists a real multiplier ρ < −1 ... ind_{−1} γ = ind γ² − ind γ.
Thus, if ind γ and ind γ² are not even or odd simultaneously, then γ is unstable."

**(E) Autonomous systems (one forced pair of unit multipliers).** Bolotin and Treschev,
Proposition 6.5 [FT]: "Let a periodic trajectory γ have exactly 2 unit multipliers. Suppose that
σ(−1)^{m+ind γ} dE/dτ < 0. Then γ has a real multiplier ρ > 1." Here E(τ) is the energy along the
family of periodic orbits through γ and ind γ is the fixed-period Morse index. Proposition 6.6
[FT], for a particle in R^m in a potential homogeneous of degree k, k(k − 2) ≠ 0: "Let a periodic
trajectory γ have exactly 2 unit multipliers. Suppose that (−1)^{m+ind γ}(k − 2)/k < 0. Then γ has
a real multiplier ρ > 1." For Newton, k = −1 and (k − 2)/k = 3 > 0, so the condition is
"m + ind γ odd" [DERIVED: arithmetic].
Free-period version: Portaluri, Wu and Yang 2022, Corollary 1 [FT]: for a strictly convex
autonomous Lagrangian and an orbit "admitting an orbit cylinder", "(OR) x is orientation
preserving and ι_Mor(x, T) + n is even ... then x is linearly unstable", where ι_Mor(x, T) is the
index of the *free-period* action. Their Corollary 3.15 [FT] links the two indices:
ι_Mor(x, T) − ι^T_Mor(x) = 1 if T′(h) ≥ 0 and 0 if T′(h) < 0. The two papers agree
[DERIVED: with dE/dτ > 0 the free-period index is one larger, which swaps "odd" and "even"].
Ureña 2022 [ABS]: "When the configuration space is two-dimensional and orientable we show that
every closed orbit minimizing the free-period action functional is orbitally unstable."

**(F) Systems with symmetry (the N-body case).** Bolotin and Treschev section 6 [FT]. Let
V = Ker(P − I) have dimension k, N = Ker(P − I)² dimension 2k, with a non-degeneracy condition
("nondegenerate mod V"). Then:

- Corollary 6.1: det(P̃ − I) = σ^⊥(−1)^{m−k} β^⊥ det H^⊥ with β^⊥ > 0, where H^⊥ is the Hessian of
  the Routh-reduced system.
- Corollary 6.4: (−1)^{ind h} = (−1)^{ind h^⊥ + ind b}, where "the quadratic form b on the
  generalized eigenspace N = Ker(P − I)² is defined by b(v) = ω((P − I)v, v)". For the energy
  alone, Lemma 6.4: (−1)^{ind b} = −sign dE/dτ.
- Corollary 6.6: "For ρ ≠ 1 the ρ-index of the system (E, Λ) equals the ρ-index of the Routh
  system (E^⊥, Λ^⊥)." And: "Proposition 6.9 is not true for ρ = 1. Then the relation between
  indices is more complicated."

So the ordinary Morse index (ω = 1) of an N-body periodic orbit does *not* by itself fix the sign
of det(I − P̃). The parity of ind b, which encodes how period and rotation angle change with
energy and angular momentum along the family, also enters.

**(G) Bott-type iteration formula.** Bott 1956; Long 1999 [REC]. As stated in Hu, Portaluri and
Yang 2020, eq. (1.2), and Deng and Offin 2022, Theorem 5 [FT]: "i_z(γ^m) = Σ_{ω^m = z} i_ω(γ)", in
particular i_1(γ^m) = Σ_{ω^m = 1} i_ω(γ). In words: the Morse index of the orbit run m times is
the sum of the ω-indices over the m-th roots of unity.

**(H) One-degree-of-freedom (2×2) case, necessary and sufficient.** Deng and Offin 2022,
Theorem 6 [FT]: "Let x : R/TZ → R² be a T-periodic solution of a periodic Hamiltonian system.
Suppose x and x² are non-degenerate, then x is elliptic if and only if i_1(x²) is odd,
equivalently, x is hyperbolic if and only if i_1(x²) is even."

**(I) Jumps of the ω-index and Krein type.** Long's splitting numbers, as listed in Barutello,
Jadanza and Portaluri 2016, Proposition 2.15 [FT]: for ω on the upper unit semicircle,
i_ω(γ) − i_1(γ) = S⁺_M(1) + Σ_{ω0} (S⁺_M(ω0) − S⁻_M(ω0)) − S⁻_M(ω), the sum over eigenvalues ω0 of
M strictly between 1 and ω; S^±_M(ω) = 0 if ω is not an eigenvalue; 0 ≤ S^±_M(ω) ≤ dim ker(M − ωI);
S⁺_M(ω) + S⁻_M(ω) ≤ algebraic multiplicity of ω. So i_ω is piecewise constant in θ and can change
only at multipliers on the unit circle.

**(J) Relative equilibria.** Hu and Sun 2009 (C. R. Math.) [ABS]: "For the planar n-body problem,
if the Morse index or the nullity of a central configuration as a critical point of Newton
potential function restricted on the 'shape sphere' is odd, then the relative equilibrium
corresponding to the central configuration is linearly unstable." Barutello, Jadanza and Portaluri
2014 (J. Differential Equations; this, not the 2016 paper, is their relative-equilibria paper)
[FT]: Theorem 3.11 "If JA is spectrally stable, then n⁻(A) is even"; Theorem 4.1 "Let x̄ be a
critical point of the augmented potential function ... and assume that ν(x̄) is even. If
i_Morse(x̄) is odd, then the relative equilibrium corresponding to x̄ is spectrally unstable";
Corollary 4.2 "If i_Morse(x̄) or ν(x̄) are odd then the corresponding relative equilibrium is
linearly unstable." They add: "no sufficient condition for detecting the linear or spectral
stability has been found thus far", and quote Moeckel's conjecture that a linearly stable relative
equilibrium comes from a non-degenerate minimum of the potential on the shape sphere.

**(K) Lagrange's equilateral solutions.** Mass parameter β = 27(m1m2 + m2m3 + m3m1)/(m1+m2+m3)²
in [0, 9], eccentricity e.

- Hu and Sun 2010 (Adv. Math.) [FT2: Theorems 2.4 and 2.5 of Hu, Long and Sun 2014]. With φ_k the
  Morse index of the k-th iterate and φ_1 = 0: "2 ≤ φ_2 ≤ 4 and e(M)/2 ≥ φ_2. Moreover (i) If
  φ_2 = 4, then the Lagrangian solution is spectrally stable; (ii) If φ_2 = 3, then the Lagrangian
  solution is linearly unstable; (iii) If φ_2 = 2, then the Lagrangian solution is spectrally
  stable if there exists some integer k ≥ 3, such that φ_k > 2(k − 1). (iv) If φ_k = 2(k − 1), for
  all k ∈ N, then the Lagrangian solution is linearly unstable." e(M) is the number of
  multipliers on the unit circle. (The indices here include the Kepler part of the motion.)
- Hu, Long and Sun 2014 (ARMA) [FT]: Theorem 1.1: the essential 4×4 part γ_{β,e}(2π) is
  non-degenerate for all (β, e) in (0, 9] × [0, 1) and i_1(γ_{β,e}) = 0. Theorem 1.2: i_{−1}
  equals 2, 1, 0 on three β-intervals separated by two "−1 degeneracy curves" Γ_s, Γ_m; the orbit
  is strongly linearly stable where i_{−1} = 2, elliptic-hyperbolic where i_{−1} = 1, and stable
  again between Γ_m and a third curve Γ_k where i_{−1} = 0. Γ_k is a Krein-collision curve
  and is *not* an index-parity event. Circular case as they summarise it: linearly stable if and
  only if β < 1; a multiplier pair passes −1 at β = 3/4; Krein collision at β = 1. Proposition
  1.4: for equal masses (β = 9) the matrix is hyperbolic with "a pair of positive double
  eigenvalues".
- Barutello, Jadanza and Portaluri 2016 (ARMA) [FT], circular orbit, potentials 1/r^α: Morse index
  of the Lagrange circular orbit is 0 for α in [1, 2); for α in [0, 1) it is 2 if
  β ≥ 36(1 − α)/(α + 2)² and 4 otherwise. Abstract: "the boundary of the stability region is the
  envelope of a family of curves on which the Morse indices of the iterates jump."

**(L) Figure-eight.** Hu and Sun 2009 (Commun. Math. Phys.) [ABS, via search-engine text of the
Springer abstract; the publisher page returned HTTP 503 to me]: stability criteria for symmetric
periodic orbits from Maslov index theory, applied to the figure-eight on various loop spaces.
Their Theorem 1.1 is a Bott-type formula for cyclic symmetry [FT2: Hu, Portaluri and Yang 2020].
Hu, Portaluri and Yang 2020 (Calc. Var.) [FT]: dihedral Bott-type formula; Theorem 3 gives the
Morse indices of the eight in the six G_h-equivariant spaces; Remark 1.7: "the claims n⁻(x) = 2,
n²⁻(x) = n³⁻(x) = 0, follows directly from [HS09, Remark 5.12]; ... these results were
numerically obtained by using Matlab." So the Morse index of the figure-eight on T-periodic loops
is 2. Independent confirmations: Fukuda, Fujiwara and Ozaki 2018 [FT abstract and eq. 33]: for
potential −1/r^a, "N = 4 for 0 ≤ a < a0, N = 2 for a0 < a < a1, N = 0 for a1 < a ... where
a0 = 0.9966 and a1 = 1.3424"; Berti et al. 2025 [FT]: Morse index 0 on the fundamental domain, 2
on the period; my own computation gives 2 with nullity 4 [RUN].
Their Theorem 4 and Corollary 2 [FT] are a hyperbolicity test for dihedrally symmetric orbits: if
the Sturm operator on [0, T/(2n)] with Neumann conditions is positive definite, the orbit is
hyperbolic. Corollary 3, attributed to Offin 1992: a reversible, non-degenerate operator
L = −d²/dt² + Q(t) with vanishing Morse index has hyperbolic monodromy.

**(M) Offin.** Offin 2000 (Trans. AMS) [ABS, Crossref]: Sturm-type comparison theorem from
Lagrangian intersection theory; "a sufficient condition that arclength minimizing closed
geodesics, for an n-dimensional Riemannian manifold, are hyperbolic under the geodesic flow. This
partially answers a conjecture of G. D. Birkhoff." Offin and Cabral 2009 (isosceles three-body
problem) [REC]. Contreras and Offin 2024 (arXiv:2410.08426) [ABS]: relation between strict local
minimisers of time-dependent Lagrangian systems and hyperbolicity.

### 1.3 Is the parity statement equivalent to the sign of det(I − P̃)?

**Yes for ω ≠ 1, exactly, and without any reduction. For ω = 1 only after correcting for the
symmetry block.**

[DERIVED] Let 2k be the algebraic multiplicity of the multiplier 1 and n_r = m − k. Then

    ρ^{−m} det(ρI − P) = (ρ + 1/ρ − 2)^k · Π_{j=1..n_r} (ρ + 1/ρ − T_j).

At ρ = e^{iθ}, θ ≠ 0, the first factor is (2cos θ − 2)^k with sign (−1)^k. Insert in (A) with
σ = 1 (Euclidean configuration space):

    (−1)^{i_θ} = (−1)^{n_r} · sign Π_j (2cos θ − T_j),        0 < θ ≤ π, θ not a multiplier angle.   (1)

Planar three-body problem, n_r = 2:

    (−1)^{i_θ} = sign[(2cos θ − T1)(2cos θ − T2)].                                                     (2)

For a complex quadruple T2 = conj(T1) and the product is |2cos θ − T1|² > 0. Limits:
parity of i_{0+} is the sign of (2 − T1)(2 − T2) = det(I − P̃); parity of i_{−1} is the sign of
(2 + T1)(2 + T2) = det(I + P̃).

[DERIVED] Meaning of the sign of det(I − P̃). Group the multipliers of a real symplectic matrix:
a pair on the unit circle contributes |1 − λ|² > 0; a complex quadruple contributes a positive
number; a negative real pair contributes (1 − λ)(1 − 1/λ) > 0; a positive real pair λ > 1
contributes −(λ − 1)²/λ < 0. Hence **sign det(I − P̃) = (−1)^(number of direct hyperbolic pairs)**
and likewise sign det(I + P̃) = (−1)^(number of inverse hyperbolic pairs).

[RUN] Check on the figure-eight (`omega_index.py fourier`, Hill matrix in a Fourier basis, 97
harmonics, unreduced R^6): i_θ = 4 for 0 < θ < 2πν_2, 5 for 2πν_2 < θ < 2πν_1, 4 for
2πν_1 < θ ≤ π, with the two jumps bracketed in [0.052, 0.054] and [1.870, 1.880]; the published
angles give 2πν_2 = 0.05292 and 2πν_1 = 1.87297. Formula (2) holds at 349 of 349 sampled θ.
Same result with 49 harmonics. At θ = 0 the index is 2 with four zero eigenvalues.

At ω = 1 the orbit is degenerate (det(I − P) = 0 = det H) and (A) says nothing. By (F),
sign det(P̃ − I) = (−1)^{m−k} (−1)^{ind h} (−1)^{ind b} [DERIVED from Corollaries 6.1 and 6.4 with
σ = σ^⊥ = 1]. Figure-eight: m − k even, ind h = 2, det(I − P̃) > 0, hence ind b is even if the
non-degeneracy hypothesis of (F) holds, which I did not check. The observed
i_{0+} − i_1 = 4 − 2 = 2 [RUN] is consistent with that. I did not compute b itself.

### 1.4 What can and cannot be concluded

**P̃ is 2×2 (n_r = 1, "2 reduced degrees of freedom").** From (1): (−1)^{i_θ} = −sign(2cos θ − T).

| type | T | i_{0+} | i_{−1} | i_1(γ²) = i_1 + i_{−1} |
|---|---|---|---|---|
| elliptic | −2 < T < 2 | odd | even | odd |
| direct hyperbolic | T > 2 | even | even | even |
| inverse hyperbolic | T < −2 | odd | odd | even |

[DERIVED; the last column reproduces Deng and Offin's Theorem 6 and Poincaré's statement in (C).]
So in this case two parities decide linear stability: **stable ⇔ det(I − P̃) > 0 and
det(I + P̃) > 0 ⇔ |tr P̃| < 2.** Equivalent to Greene's residue R = (2 − tr P̃)/4 in (0, 1)
[FT: Meiss 1992, "Positive residue corresponds to either an elliptic or a reflection hyperbolic
orbit ... Negative residue always corresponds to a hyperbolic orbit"].

**P̃ is 4×4 (n_r = 2, planar three-body problem).** From (2):

| type | (T1, T2) | i_{0+} parity = sign det(I − P̃) | i_{−1} parity = sign det(I + P̃) | parity flips of i_θ on (0, π) |
|---|---|---|---|---|
| EE, stable | both in (−2, 2) | even (+) | even (+) | 2 |
| E H⁺ | one > 2 | odd (−) | even (+) | 1 |
| E H⁻ | one < −2 | even (+) | odd (−) | 1 |
| H⁺H⁺ | both > 2 | even (+) | even (+) | 0 |
| H⁻H⁻ | both < −2 | even (+) | even (+) | 0 |
| H⁺H⁻ | one > 2, one < −2 | odd (−) | odd (−) | 0 |
| complex quadruple | conjugate pair | even (+) | even (+) | 0 |

[DERIVED] Consequences.

- Odd parity at ω = 1 or at ω = −1 *proves* instability. Even parity at both proves nothing:
  EE, H⁺H⁺, H⁻H⁻ and the complex quadruple are indistinguishable.
- The loss of stability by Krein collision (EE → complex quadruple) changes no parity and no
  determinant sign. Hu, Long and Sun's curve Γ_k is an example [FT].
- Full criterion in terms of the reduced characteristic polynomial
  λ⁴ − Aλ³ + Bλ² − Aλ + 1, A = T1 + T2 = tr P̃, B = 2 + T1T2: stable (distinct multipliers) ⇔
  Δ = A² − 4(B − 2) > 0 and B − 2A + 2 > 0 and B + 2A + 2 > 0 and |A| < 4. The middle two are
  det(I ∓ P̃) > 0. The first and last are not parity statements [DERIVED]. This is the classical
  stability triangle of Broucke 1969 and Howard and MacKay 1987 [REC for both; attribution from
  memory]. Li, Li and Liao 2021 use it in the form "T² − (α − 4)T + β − 4α + 8 = 0 ... If
  Δ = (α − 4)² − 4(β − 4α + 8) > 0, |T1| < 2 and |T2| < 2, then all eigenvalues of the monodromy
  matrix A are on the unit circle", α = trace and β = second elementary symmetric function of the
  8×8 monodromy matrix, credited to Kapela and Simó [FT]. That is the same statement:
  α = 4 + T1 + T2, β = 6 + 4(T1 + T2) + 2 + T1T2 [DERIVED].
- **What the full index function gives.** By (I), θ ↦ i_θ is a step function whose steps sit at
  multipliers on the unit circle, each step bounded by the multiplicity. So the total variation
  of i_θ on (0, π) is at most the number of multiplier pairs on the open upper semicircle, and
  **total variation = n_r proves spectral stability** [DERIVED from (I)]. When the multipliers
  are simple each elliptic pair gives a step of exactly ±1 (parity flips by (2)), so then
  stable ⇔ total variation = n_r. Hu and Sun's Lagrange theorem in (K) is this statement
  sampled at roots of unity: if no multiplier lies on the unit circle away from 1, i_θ is
  constant and by (G) the index of the k-th iterate grows exactly linearly in k; any excess over
  linear growth certifies an elliptic pair [DERIVED].
- **Limitation.** Knowing i_θ for all θ means knowing where the multipliers cross the unit
  circle. With the iterates γ, γ², ..., γ^K one learns i_θ only at the roots of unity of order
  ≤ K, and two elliptic angles inside the same gap with opposite step signs stay invisible. In
  the published stable set many angles lie within 1e-6 of 0 (section 3.5), far below any
  practical K. As a predictor of stability the index function is Floquet theory in other
  variables.

### 1.5 Index data computed here for three orbits [RUN]

Scripts: `02_support/omega_index.py`; output: `02_support/run_outputs.txt`. Starting states
from the published 971 table, rows 1, 2, 3. Double precision, DOP853, tolerances 1e-13.

| orbit (row) | published angles ν | Krein sign of i·v^H J v for the multiplier e^{+2πiν} | i_θ found |
|---|---|---|---|
| figure-eight (1) | 0.008422725, 0.298092529 | +, − | i_1 = 2 (nullity 4); 4 \| 5 \| 4; steps +1 at 2πν_2, −1 at 2πν_1 |
| moth I (2) | 0.159012939, 0.491881305 | +, + | 10 at θ = 0.5, 11 at θ = 2.0, 12 at θ = 3.13 (two finest meshes agree) |
| butterfly III (3) | 0.001736338, 0.378728364 | +, − | not converged (count still rising with refinement: 12 → 16 at θ = 1.2, 12 → 15 at θ = 2.8) |

J is the standard symplectic matrix for z = (q, p). Observed rule: Krein sign + gives a step +1 as
θ increases through the angle, sign − gives −1 (figure-eight; consistent with moth I). This is a
calibration on two orbits, not a proof. The figure-eight has mixed Krein signs and moth I has
equal signs. Bott sums for the figure-eight from (G): ind(γ²) = 6, ind(γ³) = 10, ind(γ⁴) = 16,
ind(γ⁵) = 20, ind(γ⁶) = 24. These follow from the step function above; I did not compute them
independently on multiple-period loops.

Two numerical lessons.

- **Fourier-truncated Hill matrix.** Converged for the figure-eight (minimum mutual distance
  0.69; tidal Fourier coefficients about 1e-13 at harmonic 100). For moth I (minimum mutual
  distance 0.08) the coefficients are still 4.4 at harmonic 200 and 1.1 at harmonic 400, and the
  index is wrong at every truncation tried (up to ±200 harmonics). A uniform-time Fourier
  "rhythm table" is not a usable representation for orbits with close approaches.
- **Finite elements on a mesh with steps ∝ r_min^{3/2}, inertia by block elimination.**
  Converged for the figure-eight away from θ = 0 and for moth I at about 27,000 nodes. Not
  converged for butterfly III at 56,000 nodes (117,000 in an earlier run). Near-zero eigenvalues
  make the count fragile. The discretisation shifts eigenvalues upward, so coarse meshes
  under-count.

---

## 2. Poincaré–Birkhoff pairs and the action ordering of twins (question b)

### 2.1 Area-preserving twist maps (P̃ is 2×2): the ordering is a theorem

- Existence of pairs. For each rotation number m/n a twist map has "at least two orbits" by the
  Poincaré–Birkhoff theorem; the minimax principle gives the second one: "For every (m, n) there
  exists an index-1, periodic orbit — the minimax orbit" [FT: Meiss 1992, section VI.E]. The
  minimising orbit exists by Aubry and Le Daeron 1983 and Mather 1982 [REC; cited there].
- Stability of each twin [FT: Meiss 1992]:

  > "the residue (2.16) of a nondegenerate minimizing orbit must be negative (MacKay and Meiss,
  > 1983), indicating that it is hyperbolic ... On the other hand, the residue of a nondegenerate
  > minimax orbit must be positive, so that it is either elliptic or hyperbolic with reflection."

- The formula behind it [FT: Dullin and Meiss 1998, eq. 12, citing MacKay and Meiss 1983; my
  transcription, the PDF text layer is damaged]: for a period-n orbit of a map with generating
  function L(x, x′), R = −(1/4) det M_n(1) / Π_{i=1..n} (−b_i), with M_n(1) the Hessian of the
  periodic action and b_i = L_12(x_i, x_{i+1}).
  "when d = 1 and the twist is negative definite, nondegenerate minimal orbits are hyperbolic".
  With R = (2 − tr)/4 this is section 1.3 for n_r = 1: index 0 gives a direct hyperbolic orbit,
  index 1 an elliptic or inverse hyperbolic one. So in two degrees of freedom the twin with the
  **larger** action (the minimax) is the elliptic one, for a twist of definite sign. If the
  twist has the opposite sign the roles of minimum and maximum swap [DERIVED: replace L by −L].
- What the minimax twin does later: "If it is reflection hyperbolic, then this typically means
  that the elliptic orbit has undergone a period-doubling bifurcation" [FT: Meiss 1992].

### 2.2 More than two degrees of freedom: the ordering is not a theorem

- Dullin and Meiss 1998 [FT], abstract: "It is well known that nondegenerate minima of the action
  correspond to hyperbolic orbits of the map when the twist is negative definite and the map is
  two-dimensional. We show that for more than two dimensions, periodic orbits with minimal action
  in symplectic twist maps with negative definite twist are not necessarily hyperbolic." In the
  text: for a *fixed point* with symmetric negative definite twist B, M_1(e^{iφ}) = M_1(1) +
  2(1 − cos φ)(−B) is positive definite, so "a nondegenerate minimizing fixed point is hyperbolic
  in d dimensions"; "If the twist B_1 is symmetric but indefinite it is certainly possible to
  have elliptic multipliers"; for periodic orbits "the resulting multipliers can be either HH,
  CQ, EE, or EH"; "there is no such simple relation" between residues and the Hessian for d > 1.
- Arnaud 1998 [ABS, IOP page; some symbols were lost in extraction]: "Kook and Meiss studied an
  example of a four-dimensional Lagrangian system and noticed that a minimizer of the Lagrangian
  action is often hyperbolic. In this paper, we prove that ... there exists an open set U ... of
  strictly convex and superlinear Lagrangians L ... such that for each L in U, the ... periodic
  orbits minimizing the Lagrangian action of L in the class have their hyperbolic dimension at
  most 2."
- How many orbits per resonance. Kook and Meiss 1989 [ABS, via index listing]: reversible maps
  with N degrees of freedom have at least 2^N symmetric periodic orbits for each frequency
  vector, one minimising and generically 2^N − 1 "minimax". Bernstein and Katok 1987 [REC]:
  Birkhoff periodic orbits near integrable convex Hamiltonians.
- What survives [DERIVED from sections 1.3 and 1.4]: at a fold (a multiplier pair passing +1)
  the two branches differ by one in Morse index and the lower-index branch has the lower action
  (normal form x³/3 − μx plus a non-degenerate quadratic form). The parity of the index fixes the
  sign of det(I − P̃). So of two twins exactly one has det(I − P̃) > 0, and only that one *can* be
  stable. Whether it is the lower or the upper one depends on the parity of the lower index, and
  being on the right side does not make it stable (it may be H⁺H⁺ or complex unstable).
- Existence near an elliptic orbit in three degrees of freedom: the Birkhoff–Lewis theorem (1933)
  [REC]. Dmitrašinović et al. 2018 [FT] stress that the Poincaré–Birkhoff theorem "applies only
  to systems with two degrees-of-freedom, to which class the planar three-body problem does not
  belong", and that Birkhoff–Lewis needs a twist condition that nobody has checked for the
  progenitors other than the figure-eight.

### 2.3 Evidence from the three-body catalogues

- Published observation [FT: Hristov et al. 2023 (satellites), 2023 (choreographies)]: "Moore's
  and Simo's figure-eight form a pair of solutions with equal topological power and very close
  T* where one orbit is linearly stable, and the other is of hyperbolic-elliptic type ... 11 such
  pairs are observed" among 821 satellites of the eight; "13 pairs" among 462 choreographies. In
  each pair the elliptic angle of the unstable twin is close to the larger angle of the stable
  twin, the stable twin's other angle is close to 0 and the unstable twin's real multiplier is
  slightly above 1. The papers do not discuss which twin has the larger period or action.
- Action ordering equals T* ordering [DERIVED]. For a periodic Newtonian orbit S = 3|E|T
  [FT: Dmitrašinović and Šuvakov 2015, "the identity S = 3|E|T"]. At fixed period T0 the rescaled
  orbit has S = 3 T*^{2/3} T0^{1/3}; at fixed energy ∮p·dq = 2T*/|E|^{1/2}. Both increase with
  T* = T|E|^{3/2}.
- **Result [RUN: `tables_check.py`, part C; 150- and 180-digit published T*].**

  | database | pairs | stable twin has the smaller T* | relative gap (T*_HE − T*_stable)/T* ranges over |
  |---|---|---|---|
  | 821 satellites | 11 | 7 | −3.4e-15 ... +1.6e-7 |
  | 462 choreographies | 13 | 8 | −9.3e-14 ... +2.2e-12 |

  One pair is in both lists (T* = 341.7937149...), so 14 of 23 distinct pairs. Moore's
  (stable, T* = 9.23768125072455) and Simó's (λ = 1.0959, T* = 9.23768275085126) eights: the
  stable twin is lower. The two worked examples printed in the papers (T* = 249.190180520...;
  600.424230253...) also have the stable twin lower; the full tables do not.
- Interpretation [DERIVED, qualitative]. By 2.2 a universal ordering needs a twist of definite
  sign. Kapela and Simó 2017 [FT] give the torsion matrix of the figure-eight (energy
  h = −1.2929708570, period ≈ 2π): d11 = −37.61, d12 = d21 = 3.511, d22 = 0.0821,
  det = −15.3732. It is indefinite. So both orderings are expected among satellites of the eight.
  A sharper guess is that the ordering of a pair follows the sign of kᵀDk for the resonance
  vector k of that pair. **I did not test this.** A quick look at clusters of satellites with
  equal power and near-equal T* showed patterns such as (stable, unstable, unstable, stable) that
  do not fit the simplest separable model, so treat the guess with suspicion.
- Related fact [FT: Fukuda, Fujiwara and Ozaki 2018, 2019]: the Morse index of the eight changes
  by 2 at exponent a0 = 0.9966 of the potential −1/r^a, just below Newton's a = 1, and Simó's H
  orbit is the branch bifurcating there. The Moore/Simó pair is therefore a bifurcation pair in
  the exponent of the force law.

---

## 3. Symbolic topology of three-body orbits and what is said about stability (question c)

### 3.1 Free-group words on the shape sphere

- Montgomery 1998 [ABS, OpenAlex]: "A reduced periodic orbit is one which is periodic modulo a
  rigid motion. If such an orbit for the planar N-body problem is collision free then it
  represents a conjugacy class in the projective coloured braid group. Under a 'strong force'
  assumption which excludes the original Newtonian potential we prove that in most conjugacy
  classes there is a collision-free reduced periodic solution". Nothing on stability.
- Šuvakov and Dmitrašinović 2013 [FT]: shape sphere with three punctures (two-body collisions)
  on the equator (collinear configurations); stereographic projection from one puncture; word in
  a, b, A = a⁻¹, B = b⁻¹; a family is a conjugacy class. 15 starting states, 13 distinct orbits,
  from the collinear starting state x1 = −1, x2 = 1, x3 = 0, velocities (ẋ1, ẏ1) for bodies 1
  and 2 and −2(ẋ1, ẏ1) for body 3, G = m = 1. Figure-eight: (ab)(AB). Only stability statement:
  "We expect our solutions to be either stable or marginally unstable, as otherwise they probably
  would not have been found by the present method."
- Ambiguities [FT: Dmitrašinović et al. 2018, App. B]: cyclic permutation of letters,
  time reversal (inverse word), choice of puncture for the projection.

### 3.2 Syzygy sequences

- A syzygy is a collinear instant. Montgomery 2007 [FT, arXiv preprint titled "The only
  syzygy-free solution is Lagrange's"]: "Every solution admits a syzygy except one: the Lagrange
  homothety solution" (zero angular momentum, negative energy, any masses).
- Moeckel and Montgomery 2015 [ABS, Crossref; the arXiv version 1412.2263 has the title
  "Realizing all free homotopy classes for the Newtonian three-body problem"]: "Each homotopy
  class corresponds to a unique 'reduced' syzygy sequence. We prove that each reduced syzygy
  sequence is realized by a periodic solution ... The realizing solutions have small, nonzero
  angular momentum, repeatedly come very close to triple collision, and have lots of 'stutters'".
  Nothing on stability.
- Tanikawa and Mikkola 2008 [FT]: symbol i if body i is in the middle and the signed area goes
  from + to −, symbol i + 3 if it goes from − to +. Tanikawa and Mikkola 2015 [ABS]: structure
  of the free-fall plane by symbol sequences.
- Conversion [FT: Dmitrašinović et al. 2018, App. C]: "a = 12, A = 21, b = 32, B = 23; (ii)
  11 = 22 = 33 = empty sequence". Figure-eight: abAB → (123)². Three symbols suffice for closed
  collisionless orbits. The sequence is defined up to cyclic rotation and relabelling.

### 3.3 Period–topology relation

- Dmitrašinović and Šuvakov 2015 [FT]: linear dependence of the rescaled period on word length
  for 46 orbits; "The worst-case disagreement ... is about 10%". Stability is posed as an open
  question there.
- Dmitrašinović, Hudomal, Shibayama and Sugita 2018 [FT]: T_s.i.(w)/T_s.i.(w_p) ≃ N_w/N_{w_p},
  N_w = n_w + n̄_w half the word length; "more than 200" orbits in "ten algebraically
  well-defined sequences"; fits T_s.i. = c1 N_w + c2 with c1 from 9.194 ± 0.004 (dragonfly) and
  9.2377 ± 0.0014 (figure-eight) to 9.967 ± 0.012 (butterfly III); the relation is "still
  approximate, and not exact".
- Check on the 971 stable set [RUN: `period_per_syzygy.py`]: T* per syzygy lies in
  [1.5368, 1.5396] (figure-eight region), [1.5321, 1.5359] (Broucke), [1.5075, 1.5301]
  (intermediate), [1.4196, 1.4967] (Schubart/S). The four intervals are disjoint. Six times the
  first interval is 9.22–9.24, matching c1 = 9.2377.

### 3.4 Everything I found that links the symbols to stability

1. Dmitrašinović et al. 2018 [FT], abstract: "21 orbits are linearly stable, which includes all
   of the progenitors. This is consistent with the Birkhoff-Lewis theorem, which implies existence
   of infinitely many periodic orbits for each stable progenitor". The "progenitor" is the orbit
   "with the shortest period in its sequence". Six progenitors for ten sequences: figure-eight,
   butterfly III and moth I (collisionless); Schubart, Broucke's isosceles orbit and the S-orbit
   (with collisions). Section VI: "Some of the longer-period orbits are linearly stable: a) the
   seventh satellite of 'figure-8' orbit; b) moth II ...; and c) the 'bumblebee' orbit". Footnote
   53: "Only roughly one out of ten of the newly discovered orbits are linearly stable".
2. Janković and Dmitrašinović 2016 [FT]: in the Broucke–Hadjidemetriou–Hénon family "all of our
   newly found satellite orbits fall into a region of the progenitor L(T) curve that corresponds
   to stable progenitor BHH orbits, with one possible exception".
3. Hristov, Hristova and Tanikawa 2025/2026 [FT]: four stability regions, each with a syzygy
   pattern (section 3.5).
4. Šuvakov 2014 [FT]: eleven satellites of the eight with powers k = 7, 11, 14, 17; one k = 7
   choreography shown stable by a 1000-period return test.
5. Hristov et al. 2023 [FT]: 821 satellites (abAB)^k, k from 4 to 62; 82 linearly stable.
6. Roberts' conjecture [FT2: Bakker et al. 2010]: "the only linearly stable periodic orbits in the
   equal mass n-body problem are those that exhibit a time-reversing symmetry."
7. Hristov et al. 2024, 2025 [FT]: every known equal-mass collisionless free-fall periodic orbit
   is unstable; syzygy sequences are published for them but not related to the multipliers.

I found no statement that a word or syzygy pattern *implies* linear stability, and no count of
unstable orbits sharing the patterns of item 3.

### 3.5 Hristov, Hristova and Tanikawa, arXiv:2510.22802 (New Astronomy 125, 102528, 2026) [FT]

**Setting.** Equal masses 1, zero angular momentum, "Euler half-twist" start: bodies at (−1, 0),
(0, 0), (1, 0); velocities (v_x, v_y) for bodies 1 and 3 and (−2v_x, −2v_y) for body 2;
E = −2.5 + 3(v_x² + v_y²); domain v_x ≥ 0, v_y ≥ 0, E < 0. Scale-invariant time t* = t|E|^{3/2}.

**Search.** Decay times on a 2^{−9} grid (about 171,000 points) to t* = 10000, decay when
r_max > 5d, d = 3/|E|. Around points with t*_decay > 1500 a 2^{−13} grid (about 7,000,000
points); Newton's method on the half-period condition with a high-order Taylor integrator; "About
95000 periodic orbits are found" with T* < 800. Candidates: no departure after 100 periods at
128 bits. Then Newton to return proximity 1e-220.

**Linear stability, as computed and verified.** Monodromy matrices by the Taylor method, "with
160 correct digits". "Four of the eigenvalues determine the linear stability. The remaining
eigenvalues are all equal to one [Roberts]." Eigenvalues with the Advanpix multiprecision toolbox
for MATLAB; "verified results ... by comparing the results of two computations with different
precisions". "we discard those orbits from the list, for which there is a pair of eigenvalues
that are very close to 1 or −1 and that do not pass our verification test." Extra test: 64-bit
simulation to t* = 1e6, none departs. They note that "spectral stability" is the more correct
term.

**Stability angles.** "two complex conjugate pairs on the unit circle: e^{i2πω1}, e^{−i2πω1},
e^{i2πω2}, e^{−i2πω2}, 0 < ω1 < ω2 < 0.5. In this case we call the solution linearly stable. The
real numbers ω1 and ω2 are called frequencies or sometimes stability angles or Floquet
exponents." Given to 40 digits.

**Order-4 non-resonance check.** "there is no nonzero integer vector solution (k0, k1, k2) to the
linear equation k1ω1 + k2ω2 = k0 having 0 < |k1| + |k2| ≤ 4". "All i.c.s satisfy it." "Checking of
the twist condition remains for future work."

**Result.** "971 linearly stable collisionsless periodic orbits' i.c.s with T* < 800" (spelling as in the source); "971 i.c.s
(685 distinct solutions)"; 286 solutions have two starting states (symmetry type II), 399 have
one (type I).

**Four regions and their syzygy patterns** (body numbering from the starting state; symbol = body
in the middle):

| region | count | pattern, quoted |
|---|---|---|
| Figure-8 | 346 | "of the form (213)^{2k}, k ∈ N" |
| Broucke | 101 | "containing the subsequence (213)²(231)²" (best-known member: Bumblebee) |
| intermediate (islands) | 147 | "contain the subsequence (213)² 2123 (123)², considered cyclically, and do not contain (213 2123 123)²" (Moth I) |
| largest (Schubart and S) | 377 | "contain (213 2123 123)² or (2123 123)², considered cyclically" (Butterfly III) |

"For the other regions we did not manage to find a general formula". "It seems that the Figure-8
orbit plays a constructive role in each other region by 'hybridizing' itself with the 'basic'
orbit".

**Selection effect, in their words:** "the percent of the stable orbits in [Šuvakov–Dmitrašinović,
Li–Liao] is rather high, because the numerical approaches used are not well-suited for unstable
orbits." "The list of orbits from [Li and Liao 2017] contains at least 101 new linearly stable
orbits".

**My checks on their published tables [RUN: `tables_check.py`, part A].**

- 971 entries, four eigenvalues each, | |λ| − 1 | ≤ 6.5e-41; angles equal |arg λ|/2π to 30 digits.
  The file does not list the two angles in increasing order (larger first in 949 of 971).
- Region files map one-to-one onto the 971 list: 346 / 101 / 147 / 377.
- The four rules, applied in the order figure-8, largest, intermediate, Broucke, reproduce the
  database region for 971 of 971. The Broucke pattern occurs in no other region. The intermediate
  pattern also occurs in 2 sequences of the largest region, so the "do not contain" clause is
  needed. All figure-8 sequences are (213)^{2k} with k from 1 to 86 and no other region has that
  form. All lengths are even; no sequence has a repeated symbol.
- Non-resonance margin = distance of k1ω1 + k2ω2 from the nearest integer, minimised over
  0 < |k1| + |k2| ≤ 4. Quantiles over the 971: minimum 1.9e-21, 10 % 2.6e-13, 25 % 9.0e-8,
  median 3.0e-4, 75 % 5.4e-3, maximum 0.072. The nearest resonance is ω_small ≈ 0 for 760 of 971:
  a multiplier pair almost at +1. 278 starting states have margin below 1e-6, at least 149 below
  1e-10.
  Median smaller angle by region: figure-8 1.6e-3, Broucke 3.8e-3, intermediate 2.4e-3,
  Schubart/S 2.5e-6.
- det(I − P̃) > 0 for all 971, as it must be.

So "all satisfy the non-resonance condition" is true as an exact statement and uninformative as
a margin. The same phenomenon is reported in Hristov, Hristova, Montgomery and Trettel 2026 [FT]
for another family: "For the other 570, a pair of eigenvalues equals 1 to within the precision of
the computation, so even double-double precision cannot decide."

### 3.6 Free-fall paper, arXiv:2503.00432 [FT]

Authors: Hristov, Hristova, Puzynina, Sharipov, Tukhliev (Commun. Nonlinear Sci. Numer. Simul.
151, 109066, 2025). Tanikawa is not an author of this one.

- Class: equal-mass free-fall orbits with central symmetry, Euler half-twist state at t = 0 and
  free-fall state at t = T/4. 4,860 orbits with T* < 120, 100 digits.
- "All 4860 orbits found are additionally investigated for linear stability by computing the
  corresponding monodromy matrices and finding their eigenvalues. Since the monodromy matrices are
  of the same (Jacobian) type as the matrices in Newton's method, they are computed in the same
  way as them - using the Taylor series method. To find the eigenvalues, we use the
  Multiprecision Computing Toolbox Advanpix for MATLAB. Four of the eigenvalues determine the
  linear stability [Roberts]." Given "with 30 correct digits".
- **Linearly stable: 0 of 4,860.** "All solutions are unstable: 4 of Loxodromic type, 198 of
  hyperbolic-elliptic type and the rest are of hyperbolic-hyperbolic type." Largest Lyapunov
  exponent per period μ_max between ≈ 6.512 and ≈ 73.369, mean 33.651, variance 67.297.
- Companion paper for the method, Hristov, Hristova, Dmitrašinović and Tanikawa 2024 (J. Phys.
  Conf. Ser.) [FT]: 12 × 12 monodromy matrix M_ij = ∂X_i(T)/∂X_j(0), eigenvalue types elliptic
  e^{±2πiν}, marginal ±1, hyperbolic ±e^{±μ}, loxodromic e^{±μ±iν}; verification "using different
  precisions and comparing the results". All 24,582 free-fall starting states with T* < 80
  (12,409 distinct solutions [FT: Hristov et al. 2024 CMDA abstract]) are unstable: "23969
  hyperbolic-hyperbolic and 613 hyperbolic-elliptic".
- My parse of the 4,860 eigenvalue file [RUN: `tables_check.py`, part B]: 4 loxodromic, 198
  elliptic-hyperbolic, 4,658 doubly hyperbolic. All 198 have a *positive* hyperbolic pair, so
  det(I − P̃) < 0. All 4,658 are H⁺H⁺. No negative real multiplier anywhere, so det(I + P̃) > 0
  for all 4,860. Index parity at ω = ±1 therefore flags 198 of 4,860.

---

## 4. Rules of thumb in the literature, with counts (question d)

| statement | numbers | source, tag |
|---|---|---|
| "all of the progenitors" of the sequences are linearly stable | 6 progenitors; 21 stable of "more than 200" orbits | Dmitrašinović et al. 2018 [FT] |
| "Only roughly one out of ten of the newly discovered orbits are linearly stable" | about 10 % | same, footnote 53 [FT] |
| unequal-mass family | 13,315 linearly stable of 135,445 (9.8 %) | Li, Li and Liao 2021 [FT] |
| satellites of the figure-eight | 82 linearly stable of 821 starting states (76 new) | Hristov et al. 2023 [FT] |
| trivial choreographies | 108 linearly stable (150 starting states) of 462 | Hristov et al. 2023 LNCS [FT] |
| search not biased toward stable orbits, T* < 70 | 7 stable of 6,333 solutions (8 of 12,431 starting states; 0.1 %), "All stable solutions are old ones" | Hristov and Hristova 2024 [FT] |
| inside the stability regions, T* < 800 | 971 verified stable starting states out of "about 95000" periodic orbits (1 %) | Hristov, Hristova and Tanikawa [FT] |
| equal-mass free-fall orbits are all unstable | 0 of 24,582 (T* < 80); 0 of 4,860 (T* < 120) | Hristov et al. 2024, 2025 [FT] |
| brake orbits, masses 2:3:4, inside one island | 984 stable, 4,792 unstable, 570 undecided of 6,346 | Hristov, Hristova, Montgomery and Trettel 2026 [FT] |
| among Simó's choreographies only the eight is stable | "the only one found to be stable"; 345 choreographies "all highly unstable" | Simó 2002 [ABS, author's preprint abstract]; Šuvakov 2014 [FT], who cites a private communication |
| action minimisation finds mostly unstable orbits | "all but one of the choreographies, are unstable ... Simpler solutions are more likely to be stable than exotic ones" | Vanderbei 2004 [ABS] |
| stable orbits need a time-reversing symmetry | conjecture | Roberts 2007 [FT2: Bakker et al. 2010] |
| satellites exist where the progenitor is stable | BHH family, 57 satellites | Janković and Dmitrašinović 2016 [FT] |
| stable orbits are the ones double-precision searches find | "stable periodic orbits are much easier to be found numerically" | Hristov and Hristova 2024 [FT]; Šuvakov and Dmitrašinović 2013 [FT] |
| the known stable orbits of 2016 | 25 linearly stable collisionless orbits in Rose's thesis; Broucke the only stable isosceles and Schubart the only stable rectilinear orbit found there | Rose 2016 [FT2: Hristov, Hristova and Tanikawa] |

Reading: "one in ten" is a property of how the lists were made. The fraction runs from 0 % to
about 30 % depending on the search.

One inconsistency found: Šuvakov 2014 [FT] calls Simó's H3 figure-eight "stable, but not a
choreography"; Hristov et al. 2023 [FT] compute it as hyperbolic-elliptic with
λ = 1.09587441937857 and ν = 0.297572835261762. The latter is a 30-digit eigenvalue computation.

---

## 5. Implementation recipe

1. **Labels.** Take the four non-trivial multipliers from the 12 × 12 monodromy matrix M. Do not
   diagonalise M to find them. Compute a = tr M and b = (a² − tr M²)/2, then T1 + T2 = a − 8 and
   T1T2 = b − 8a + 34 [DERIVED from eight unit multipliers; used in `omega_index.py`]. Solve the
   quadratic for T1, T2. Classify by section 1.4. Record T1, T2, not only a yes/no label.
2. **Precision.** In double precision this gave the small angle of butterfly III as 0.0017359
   against the published 0.0017363 [RUN]. A quarter of the 971 stable states have a pair within
   1e-7 turns of +1. Use multiprecision (heyoka or mpmath) and carry an error bar on 2 − T_j.
   Label "undecided" when |2 − T_j| or |2 + T_j| is below the error bar.
3. **Parity predictors (candidate C4).** p₊ = sign[(2 − T1)(2 − T2)], p₋ = sign[(2 + T1)(2 + T2)].
   Rule: p₊ < 0 or p₋ < 0 ⇒ unstable; otherwise no prediction. Score it as a one-sided rule. On
   the 4,860 free-fall set it must flag exactly 198 orbits through p₊ and none through p₋.
4. **If an index is wanted without the monodromy matrix.** Build the second variation on
   ξ(t + T) = e^{iθ} ξ(t) with θ ≠ 0 in the unreduced coordinates (no symmetry reduction needed,
   by (F)). Use a time mesh adapted to close approaches, or a regularised time. Count negative
   eigenvalues by an inertia (LDLᵀ) count, not by a dense eigen-solve. Evaluate at θ away from
   the multiplier angles; near them the count is unstable. Check convergence by halving the mesh
   until the count is unchanged twice.
5. **Do not use the ω = 1 Morse index for parity** unless the form b of (F) is also computed from
   N = Ker(P − I)². Use θ → 0⁺ instead, or p₊ from step 3.
6. **Index function as a certificate.** If the count at some θ_a < θ_b < θ_c reads (i, i ± 1, i)
   or (i, i ± 1, i ± 2) the orbit has two elliptic pairs. By construction this reproduces the
   label and is not an independent predictor.
7. **Syzygy symbols (candidate C4).** Integrate one period; record the middle body at each sign
   change of the signed area (x2 − x1)(y3 − y1) − (x3 − x1)(y2 − y1); cancel adjacent equal
   symbols cyclically; canonicalise over cyclic rotations, the 6 relabellings and reversal. Test
   the four patterns of section 3.5 as regular expressions on the doubled string.
8. **The test that has not been reported.** Compute the same patterns on *unstable* orbits from
   the same domain (the 12,431 Euler-start set with 8 stable members; Li and Liao's 695). Report
   the confusion matrix. If most unstable orbits also match a pattern, the patterns describe the
   region of initial conditions and not stability.
9. **Twin rule (candidate C5).** Group orbits by topological power and near-equal T*. For each
   stable/unstable pair record sign(T*_unstable − T*_stable), the type of the unstable member and
   p₊ of both. Baseline to beat: "stable twin is lower", right in 14 of 23 published pairs. If
   torsion matrices D are computed, test the sign of kᵀDk (section 2.3).
10. **Baseline that any symbolic predictor must beat.** T* per syzygy alone separates the four
    regions among stable orbits (section 3.3). Include it, and plain "inside a decay-time island",
    as baselines.

---

## 6. Validation targets

From the literature:

| # | quantity | value | source, tag |
|---|---|---|---|
| V1 | figure-eight stability angles | ν1 = 0.298092529004750122423759217553, ν2 = 0.00842272470813137798255957006197 | Hristov et al. 2023 [FT]; reproduced to 8 digits in double precision [RUN] |
| V2 | figure-eight multipliers | −0.297596667518713 ± 0.954691690275848 i; 0.998599982092038 ± 0.052896840792061 i | 971 table, row 1 [RUN read]; Kapela and Simó 2017 [FT] agree to about 15 digits |
| V3 | figure-eight start (Euler half-twist) | v_x = 0.347116888118926938242776920320, v_y = 0.532724945388030229262027987692, T = 6.32591398292621167758900033397, T* = 9.23768125072454969617021044239 | 971 table, row 1 [RUN read] |
| V4 | Simó's H figure-eight | λ = 1.09587441937857035881716297118, ν = 0.297572835261762177616886515603 | Hristov et al. 2023 [FT] |
| V5 | Morse index of the eight on T-periodic loops | 2 (and 0 on choreographic loops, Fukuda et al.) | Hu–Sun via HPY 2020; Fukuda et al. 2018; Berti et al. 2025 [FT]; [RUN] |
| V6 | torsion of the eight | d11 = −37.61, d12 = 3.511, d22 = 0.0821, det = −15.3732 (h = −1.2929708570) | Kapela and Simó 2017 [FT] |
| V7 | stable orbits of Dmitrašinović et al., Table II | moth I (0.159013, 0.491881); butterfly III (0.378728, 0.00173642); bumblebee (0.137149, 0.0325135); moth II (0.108451, 0.0886311); 21 rows | [FT]; the 971 table agrees to 5–6 digits, except butterfly III's small angle (0.00173634 there) [RUN read] |
| V8 | 971 set | regions 346 / 101 / 147 / 377; 685 distinct solutions | [FT]; [RUN] |
| V9 | 4,860 set | 4 loxodromic, 198 elliptic-hyperbolic, 4,658 doubly hyperbolic; μ_max from 6.512 to 73.369 | [FT]; counts [RUN] |
| V10 | 24,582 set | 23,969 doubly hyperbolic, 613 elliptic-hyperbolic | Hristov et al. 2024 JPCS [FT] |
| V11 | Lagrange circular orbit | linearly stable iff β < 1; −1 crossing at β = 3/4; i_1 = 0; i_{−1} = 2, 1, 0; equal masses hyperbolic with a positive double pair | Hu, Long and Sun 2014 [FT] |
| V12 | Lagrange circular orbit, Morse index | 0 for Newton's potential | Barutello, Jadanza and Portaluri 2016 [FT] |
| V13 | Lagrange iterates | φ_1 = 0, 2 ≤ φ_2 ≤ 4, rules (i)–(iv) of section 1.2 (K) | Hu and Sun 2010 [FT2] |
| V14 | Li, Li and Liao | 13,315 stable of 135,445 by the trace criterion | [FT] |
| V15 | twin pairs | 11 and 13 pairs; angles and multipliers in the two "pairs" tables | Hristov et al. 2023 [FT] |

Produced in this note (to be reproduced independently, not literature values) [RUN]:

| # | quantity | value |
|---|---|---|
| W1 | ω-index of the eight | i_1 = 2, nullity 4 in R^6; i_θ = 4, 5, 4 on (0, 0.05292), (0.05292, 1.87297), (1.87297, π] |
| W2 | iterates of the eight (Bott sums) | 6, 10, 16, 20, 24 for k = 2..6 |
| W3 | moth I | i_θ = 10, 11, 12 at θ = 0.5, 2.0, 3.13; Krein signs +, + |
| W4 | parity rule (2) | 349 of 349 samples on the eight |
| W5 | 4,860 set | p₊ < 0 for exactly the 198 elliptic-hyperbolic orbits; p₋ > 0 for all |
| W6 | twin ordering | stable twin lower in 7 of 11 and 8 of 13 |
| W7 | 971 non-resonance margins | quantiles in section 3.5 |
| W8 | syzygy rules | 971 of 971 |
| W9 | T* per syzygy by region | intervals in section 3.3 |

---

## 7. Prior art verdict

Scope of the search: arXiv API title and author queries (about 45), Crossref bibliographic
queries (about 70), seventeen web searches, and the reference lists of the papers read. It is not
exhaustive.

- **Index theory applied to individual three-body orbits: done.** Figure-eight (Hu and Sun 2009;
  Hu, Portaluri and Yang 2020; Fukuda, Fujiwara and Ozaki 2018, 2019), Lagrange (Hu and Sun 2010;
  Hu, Long and Sun 2014; Barutello, Jadanza and Portaluri 2016), Euler (Zhou and Long 2017
  [ABS]), relative equilibria (Hu and Sun 2009; Barutello, Jadanza and Portaluri 2014).
- **Morse index next to Floquet multipliers for a set of N-body orbits: done for ten orbits.**
  Berti, Canneori, Ciccarelli, De Blasi, Introna and Polimeni 2025 (arXiv:2511.17234) [FT]. They
  give no predictive rule and no scoring; they say the comparison "may serve as a useful tool for
  classifying".
- **Index parity scored as a stability predictor over a catalogue of hundreds or thousands of
  three-body periodic orbits: not found.** The parity is a function of the published multipliers
  (section 1.3), so the 4.1 % figure of this note could have been read off the published table
  at any time; I did not find it stated.
- **Symbols versus stability across a catalogue: done descriptively, on stable orbits only.**
  Hristov, Hristova and Tanikawa 2025/2026 (four patterns for 971 stable states); Dmitrašinović
  et al. 2018 (sequences, stable progenitors). A test of the patterns on unstable orbits: not
  found.
- **Action ordering of stable/unstable twins in three-body catalogues: not found.** The pairs are
  published (Hristov et al. 2023, two papers) without discussion of the ordering. The general
  theory says no universal ordering should be expected (Dullin and Meiss 1998).
- **Machine learning.** Liao, Li and Yang 2022 [ABS] train a neural network to predict periodic
  orbits for other masses. A search-engine summary says they also label orbits as stable,
  unstable or non-periodic with the trace criterion; I did not read the full text.

Project policy stands: an independent human literature review is needed before any novelty claim.

---

## 8. Not verified

- Hu and Sun 2009 (Commun. Math. Phys.) and Hu and Sun 2010 (Adv. Math.): full texts not
  accessible to me. Everything attributed to them comes from other papers ([FT2]) or abstracts.
  My memory says the 2009 paper contains an instability theorem for the eight under a parity
  condition on a symmetric-sector Morse index [MEM]; I could not confirm the wording.
- Hu, Portaluri and Yang 2019 (Nonlinearity): abstract seen only through a search-engine summary.
- MacKay and Meiss 1983, Kook and Meiss 1989, Bernstein and Katok 1987, Aubry and Le Daeron 1983,
  Mather 1982, Greene 1979, Birkhoff and Lewis 1933, Broucke 1969, Howard and MacKay 1987, Bott
  1956, Long 1999, Offin 1992, Offin and Cabral 2009: records only. The attribution of the 4×4
  stability triangle to Broucke and to Howard and MacKay is from memory.
- Montgomery's book "Four Open Questions for the N-Body Problem" (the KAM statement cited by
  Hristov et al., section 2.4), Roberts 2007 (abstract only), Rose's thesis, Martynova, Orlov and
  Rubinov 2009, Vasiljević, Raonić and Dmitrašinović 2023, Šuvakov and Shibayama 2016: not read.
- The convention "Krein sign + ⇒ step +1" is calibrated on two orbits only.
- The ω-indices of butterfly III did not converge. The moth I values rest on two meshes.
- The Bott sums W2 were not checked by a direct computation on multiple-period loops.
- The form b(v) = ω((P − I)v, v) was not computed for any orbit, so the ω = 1 parity relation of
  section 1.3 is checked only for consistency.
- The resonance-vector explanation of the twin ordering (sign of kᵀDk) is untested.
- I did not check whether the two members of each published pair are connected by a fold in some
  parameter or are Birkhoff twins of one resonant torus.
- The 4,860 syzygy file (with repeated symbols and two extra columns) was downloaded but not
  analysed.
- AIP Conference Proceedings volume for Hristov et al. 2023: arXiv and the authors' later papers
  say 2953, Crossref says 2968; article number 070003 and the DOI agree.
- arXiv:2612.31057 and arXiv:2612.12537 are less than three weeks old and not peer reviewed.

---

## 9. References

"arXiv ✓" = id returned this title and these authors from arXiv. "Crossref ✓" = DOI record with
this title and these authors returned by the Crossref API. Read level in brackets.

**Index theory**

- S. Bolotin, D. Treschev, "Hill's formula", Russian Math. Surveys 65 (2010) 191–257.
  doi:10.1070/RM2010v065n02ABEH004671 (Crossref ✓). arXiv:1006.1532 (✓). [FT]
- X. Hu, S. Sun, "Index and stability of symmetric periodic orbits in Hamiltonian systems with
  application to figure-eight orbit", Commun. Math. Phys. 290 (2009) 737–777.
  doi:10.1007/s00220-009-0860-y (Crossref ✓). [ABS]
- X. Hu, S. Sun, "Morse index and stability of elliptic Lagrangian solutions in the planar
  three-body problem", Adv. Math. 223 (2010) 98–119. doi:10.1016/j.aim.2009.07.017 (Crossref ✓).
  [FT2]
- X. Hu, S. Sun, "Stability of relative equilibria and Morse index of central configurations",
  C. R. Math. 347 (2009) 1309–1312. doi:10.1016/j.crma.2009.09.023 (Crossref ✓). [ABS]
- X. Hu, S. Sun, "Morse index and the stability of closed geodesics", Sci. China Math. 53 (2010)
  1207–1212. doi:10.1007/s11425-010-0064-0 (Crossref ✓). [REC]
- X. Hu, Y. Long, S. Sun, "Linear stability of elliptic Lagrangian solutions of the planar
  three-body problem via index theory", Arch. Ration. Mech. Anal. 213 (2014) 993–1045.
  doi:10.1007/s00205-014-0749-6 (Crossref ✓). arXiv:1206.6162 (✓). [FT]
- V. Barutello, R. D. Jadanza, A. Portaluri, "Linear instability of relative equilibria for n-body
  problems in the plane", J. Differential Equations 257 (2014) 1773–1813.
  doi:10.1016/j.jde.2014.05.017 (Crossref ✓). arXiv:1310.8318 (✓). [FT]
- V. Barutello, R. D. Jadanza, A. Portaluri, "Morse index and linear stability of the Lagrangian
  circular orbit in a three-body-type problem via index theory", Arch. Ration. Mech. Anal. 219
  (2016) 387–444. doi:10.1007/s00205-015-0898-2 (Crossref ✓). arXiv:1406.3519 (✓). [FT]
- X. Hu, A. Portaluri, R. Yang, "Instability of semi-Riemannian closed geodesics", Nonlinearity 32
  (2019) 4281–4316. doi:10.1088/1361-6544/ab1c87 (Crossref ✓). arXiv:1706.07619 (downloaded, not
  read). [ABS]
- X. Hu, A. Portaluri, R. Yang, "A dihedral Bott-type iteration formula and stability of
  symmetric periodic orbits", Calc. Var. PDE 59 (2020) 51. doi:10.1007/s00526-020-1709-7
  (Crossref ✓). arXiv:1705.09173 (✓). [FT]
- A. Portaluri, L. Wu, R. Yang, "Linear instability for periodic orbits of non-autonomous
  Lagrangian systems", Nonlinearity 34 (2021) 237–272. doi:10.1088/1361-6544/abcb0b (Crossref ✓).
  arXiv:1907.05864 (✓). [FT]
- A. Portaluri, L. Wu, R. Yang, "Linear instability of periodic orbits of free period Lagrangian
  systems", Electron. Res. Arch. 30 (2022) 2833–2859. doi:10.3934/era.2022144 (Crossref ✓).
  arXiv:2109.12022 (✓). [FT]
- Y. Deng, D. Offin, "Stability of periodic orbits by Conley-Zehnder index theory", J.
  Differential Equations 314 (2022) 473–490. doi:10.1016/j.jde.2022.01.020 (Crossref ✓).
  arXiv:1807.05171 (✓). [FT]
- D. Offin, "Hyperbolic minimizing geodesics", Trans. Amer. Math. Soc. 352 (2000) 3323–3338.
  doi:10.1090/S0002-9947-00-02483-1 (Crossref ✓). [ABS]
- D. Offin, "A spectral theorem for reversible second order equations with periodic
  coefficients", Differential Integral Equations 5 (1992) 615–629. doi:10.57262/die/1370979323
  (Crossref ✓). [FT2]
- D. Offin, H. Cabral, "Hyperbolicity for symmetric periodic orbits in the isosceles three body
  problem", Discrete Contin. Dyn. Syst. S 2 (2009) 379–392. doi:10.3934/dcdss.2009.2.379
  (Crossref ✓). [REC]
- G. Contreras, D. Offin, "Minimization and Hyperbolicity", arXiv:2410.08426 (✓). [ABS]
- A. J. Ureña, "Instability of closed orbits obtained by minimization", Nonlinearity 35 (2022)
  5193–5225. doi:10.1088/1361-6544/ac8264 (Crossref ✓). [ABS]
- Q. Zhou, Y. Long, "Maslov-type indices and linear stability of elliptic Euler solutions of the
  three-body problem", Arch. Ration. Mech. Anal. 226 (2017) 1249–1301.
  doi:10.1007/s00205-017-1154-8 (Crossref ✓). arXiv:1510.06822 (✓). [ABS]
- H. Fukuda, T. Fujiwara, H. Ozaki, "Morse index for figure-eight choreographies of the planar
  equal mass three-body problem", J. Phys. A 51 (2018) 145201. doi:10.1088/1751-8121/aab06d
  (Crossref ✓). arXiv:1710.04834 (✓). [FT, abstract and parts]
- H. Fukuda, T. Fujiwara, H. Ozaki, "Morse index and bifurcation for figure-eight choreographies
  of the equal mass three-body problem", J. Phys. A 52 (2019) 185201.
  doi:10.1088/1751-8121/ab1270 (arXiv-listed). arXiv:1901.00115 (✓). [FT, parts]
- D. Berti, G. M. Canneori, R. Ciccarelli, I. De Blasi, M. Introna, D. Polimeni, "Symmetric
  solutions of the n-body problem: a numerical study of Floquet multipliers and Morse indices",
  arXiv:2511.17234 (✓). [FT]
- R. Bott, "On the iteration of closed geodesics and the Sturm intersection theory", Comm. Pure
  Appl. Math. 9 (1956) 171–206. doi:10.1002/cpa.3160090204 (Crossref ✓). [REC]
- Y. Long, "Bott formula of the Maslov-type index theory", Pacific J. Math. 187 (1999) 113–149.
  doi:10.2140/pjm.1999.187.113 (Crossref ✓). [REC]
- G. E. Roberts, "Linear stability analysis of the figure-eight orbit in the three-body problem",
  Ergodic Theory Dynam. Systems 27 (2007) 1947–1963. doi:10.1017/S0143385707000284 (Crossref ✓).
  [ABS]
- T. Kapela, C. Simó, "Rigorous KAM results around arbitrary periodic orbits for Hamiltonian
  systems", Nonlinearity 30 (2017) 965–986. doi:10.1088/1361-6544/aa4ff3 (Crossref ✓).
  arXiv:1105.3235 (✓). [FT]
- L. Bakker, T. Ouyang, D. Yan, S. Simmons, G. Roberts, "Linear stability for some symmetric
  periodic simultaneous binary collision orbits in the four-body problem", Celest. Mech. Dyn.
  Astron. 108 (2010) 147–164. doi:10.1007/s10569-010-9298-y (Crossref ✓). arXiv:0905.4519 (✓).
  [FT, introduction]
- R. Broucke, "Stability of periodic orbits in the elliptic, restricted three-body problem", AIAA
  J. 7 (1969) 1003–1009. doi:10.2514/3.5267 (Crossref ✓). [REC]
- J. E. Howard, R. S. MacKay, "Linear stability of symplectic maps", J. Math. Phys. 28 (1987)
  1036–1051. doi:10.1063/1.527544 (Crossref ✓). [REC]

**Twist maps and twins**

- J. D. Meiss, "Symplectic maps, variational principles, and transport", Rev. Mod. Phys. 64
  (1992) 795–848. doi:10.1103/RevModPhys.64.795 (Crossref ✓). [FT, sections II.C and VI]
- H. R. Dullin, J. D. Meiss, "Stability of minimal periodic orbits", Phys. Lett. A 247 (1998)
  227–234. doi:10.1016/S0375-9601(98)00599-4 (Crossref ✓). [FT, author copy]
- R. S. MacKay, J. D. Meiss, "Linear stability of periodic orbits in Lagrangian systems", Phys.
  Lett. A 98 (1983) 92–94. doi:10.1016/0375-9601(83)90735-1 (Crossref ✓). [FT2]
- M.-C. Arnaud, "On the type of certain periodic orbits minimizing the Lagrangian action",
  Nonlinearity 11 (1998) 143–150. doi:10.1088/0951-7715/11/1/009 (Crossref ✓). [ABS]
- H. Kook, J. D. Meiss, "Periodic orbits for reversible, symplectic mappings", Physica D 35
  (1989) 65–86. doi:10.1016/0167-2789(89)90096-1 (Crossref ✓). [ABS]
- S. Aubry, P. Y. Le Daeron, Physica D 8 (1983) 381–422. doi:10.1016/0167-2789(83)90233-6
  (Crossref ✓). [REC]
- J. N. Mather, Topology 21 (1982) 457–467. doi:10.1016/0040-9383(82)90023-4 (Crossref ✓). [REC]
- D. Bernstein, A. Katok, Invent. Math. 88 (1987) 225–241. doi:10.1007/BF01388907 (Crossref ✓).
  [REC]
- G. D. Birkhoff, D. C. Lewis, "On the periodic motions near a given periodic motion of a
  dynamical system", Ann. Mat. Pura Appl. 12 (1933/34) 117–133. doi:10.1007/BF02413852
  (Crossref ✓). [REC]

**Topology, catalogues, stability counts**

- R. Montgomery, "The N-body problem, the braid group, and action-minimizing periodic solutions",
  Nonlinearity 11 (1998) 363–376. doi:10.1088/0951-7715/11/2/011 (Crossref ✓). [ABS]
- R. Montgomery, "The zero angular momentum, three-body problem: All but one solution has
  syzygies", Ergodic Theory Dynam. Systems 27 (2007) 1933–1946. doi:10.1017/S0143385707000338
  (Crossref ✓). arXiv:math/0601269 (different title, same theorem). [FT, preprint first pages]
- R. Moeckel, R. Montgomery, "Realizing all reduced syzygy sequences in the planar three-body
  problem", Nonlinearity 28 (2015) 1919–1935. doi:10.1088/0951-7715/28/6/1919 (Crossref ✓).
  arXiv:1412.2263 (different title). [ABS]
- K. Tanikawa, S. Mikkola, "A trial symbolic dynamics of the planar three-body problem",
  arXiv:0802.2465 (✓). [FT, sections 1–2]
- K. Tanikawa, S. Mikkola, "Symbol sequences and orbits of the free-fall three-body problem",
  Publ. Astron. Soc. Japan 67 (2015) 115. doi:10.1093/pasj/psv087 (Crossref ✓). [ABS]
- M. Šuvakov, V. Dmitrašinović, "Three classes of Newtonian three-body planar periodic orbits",
  Phys. Rev. Lett. 110 (2013) 114301. doi:10.1103/PhysRevLett.110.114301 (arXiv-listed).
  arXiv:1303.0181 (✓). [FT]
- M. Šuvakov, "Numerical search for periodic solutions in the vicinity of the figure-eight orbit:
  slaloming around singularities on the shape sphere", Celest. Mech. Dyn. Astron. 119 (2014)
  369–377. doi:10.1007/s10569-014-9572-5 (arXiv-listed). arXiv:1312.7002 (✓). [FT]
- V. Dmitrašinović, M. Šuvakov, "Topological dependence of Kepler's third law for collisionless
  periodic three-body orbits with vanishing angular momentum and equal masses", Phys. Lett. A 379
  (2015) 1939–1945. doi:10.1016/j.physleta.2015.06.026 (Crossref ✓). arXiv:1507.08096 (✓). [FT]
- M. R. Janković, V. Dmitrašinović, "Angular momentum and topological dependence of Kepler's
  third law in the Broucke-Hadjidemetriou-Hénon family of periodic three-body orbits", Phys. Rev.
  Lett. 116 (2016) 064301. doi:10.1103/PhysRevLett.116.064301 (arXiv-listed). arXiv:1604.08358
  (✓). [FT]
- V. Dmitrašinović, A. Hudomal, M. Shibayama, A. Sugita, "Linear stability of periodic three-body
  orbits with zero angular momentum and topological dependence of Kepler's third law: a numerical
  test", J. Phys. A 51 (2018) 315101. doi:10.1088/1751-8121/aaca41 (arXiv-listed).
  arXiv:1705.03728 (✓). [FT]
- X. Li, S. Liao, "More than six hundred new families of Newtonian periodic planar collisionless
  three-body orbits", Sci. China Phys. Mech. Astron. 60 (2017) 129511.
  doi:10.1007/s11433-017-9078-5 (arXiv-listed). arXiv:1705.00527 (✓). [FT, abstract; no stability
  analysis in it]
- X. Li, Y. Jing, S. Liao, "Over a thousand new periodic orbits of a planar three-body system with
  unequal masses", Publ. Astron. Soc. Japan 70 (2018) 64. doi:10.1093/pasj/psy057 (Crossref ✓).
  arXiv:1709.04775 (✓, preprint title "The 1223 new periodic orbits ..."). [FT, abstract]
- X. Li, X. Li, S. Liao, "One family of 13315 stable periodic orbits of non-hierarchical
  unequal-mass triple systems", Sci. China Phys. Mech. Astron. 64 (2021) 219511.
  doi:10.1007/s11433-020-1624-7 (Crossref ✓). arXiv:2007.10184 (✓). [FT]
- S. Liao, X. Li, Y. Yang, "Three-body problem — from Newton to supercomputer plus machine
  learning", New Astron. 96 (2022) 101850. doi:10.1016/j.newast.2022.101850 (Crossref ✓).
  arXiv:2106.11010 (✓). [ABS]
- I. Hristov, R. Hristova, I. Puzynin, T. Puzynina, Z. Sharipov, Z. Tukhliev, "Hundreds of new
  satellites of figure-eight orbit computed with high precision", AIP Conf. Proc. (2023) 070003.
  doi:10.1063/5.0177835 (Crossref ✓). arXiv:2203.02793 (✓). [FT] Data:
  https://db2.fmi.uni-sofia.bg/3body821/
- same authors, "A database of high precision trivial choreographies for the planar three-body
  problem", Lecture Notes in Computer Science 13858 (2023) 171–180.
  doi:10.1007/978-3-031-32412-3_15 (arXiv-listed). arXiv:2210.00594 (✓). [FT] Data:
  https://db2.fmi.uni-sofia.bg/3bodychor462/
- I. Hristov, R. Hristova, "An efficient approach for searching three-body periodic orbits
  passing through Eulerian configuration", Astron. Comput. 49 (2024) 100880.
  doi:10.1016/j.ascom.2024.100880 (arXiv-listed). arXiv:2404.16526 (✓). [FT, abstract and
  stability section]
- I. Hristov, R. Hristova, V. Dmitrašinović, K. Tanikawa, "Three-body periodic collisionless
  equal-mass free-fall orbits revisited", Celest. Mech. Dyn. Astron. 136 (2024) 7.
  doi:10.1007/s10569-023-10177-w (Crossref ✓). arXiv:2308.16159 (✓). [FT, abstract]
- same authors, "Instability of three-body periodic collisionless equal-mass free-fall orbits",
  J. Phys. Conf. Ser. 2910 (2024) 012030. doi:10.1088/1742-6596/2910/1/012030 (Crossref ✓; open
  access PDF). [FT]
- I. Hristov, R. Hristova, T. Puzynina, Z. Sharipov, Z. Tukhliev, "Numerical search for
  three-body periodic free-fall orbits with central symmetry", Commun. Nonlinear Sci. Numer.
  Simul. 151 (2025) 109066. doi:10.1016/j.cnsns.2025.109066 (Crossref ✓). arXiv:2503.00432 (✓).
  [FT] Data: https://db2.fmi.uni-sofia.bg/3bodysym4860/
- I. Hristov, R. Hristova, K. Tanikawa, "An extensive search for stable periodic orbits of the
  equal-mass zero angular momentum three-body problem", New Astron. 125 (2026) 102528.
  doi:10.1016/j.newast.2026.102528 (Crossref ✓). arXiv:2510.22802 (✓). [FT] Data:
  https://db2.fmi.uni-sofia.bg/3bodystab971/
- I. Hristov, R. Hristova, R. Montgomery, S. Trettel, "Surveying three-body brake orbits",
  arXiv:2612.31057 (✓). [FT, questions and section 10]
- C. Simó, "Dynamical properties of the figure eight solution of the three-body problem",
  Contemp. Math. 292 (2002) 209–228. doi:10.1090/conm/292/04926 (Crossref ✓). [ABS, preprint
  abstract at zeus.maia.ub.edu/dsg/2001/]
- R. J. Vanderbei, "New orbits for the n-body problem", Ann. N.Y. Acad. Sci. 1017 (2004) 422–433.
  doi:10.1196/annals.1311.024 (Crossref ✓). arXiv:astro-ph/0303153 (✓). [ABS]
- R. Montgomery, "Four Open Questions for the N-Body Problem", Cambridge University Press.
  doi:10.1017/9781009200608 (Crossref ✓). [REC]

---

## Appendix. Reproducing the computations of this note

Folder `notes/02_support/`:

- `fetch_tables.sh` downloads the published tables (about 6 MB) into `tables/`.
- `tables_check.py tables` → parts A (971 set), B (4,860 set), C (twin pairs). Needs mpmath.
- `period_per_syzygy.py tables` → section 3.3.
- `omega_index.py fourier|fe|krein ...` → section 1.5. Needs numpy and scipy.
- `run_outputs.txt` holds the outputs quoted here and the sha256 of the inputs as fetched on
  24 December 2026.

Environment used: the scratch environment named in the task (numpy, scipy, mpmath; heyoka not
needed). Run time: under ten minutes in total, most of it the finite-element counts.
