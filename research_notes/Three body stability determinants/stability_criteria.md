# What determines stability in the gravitational three-body problem: verified criteria

Compiled 24 Dec 2026. Scope: a fixed list of references on stability criteria, filling the gap left by the
24 Dec 2026 integrability literature update (which already covers non-integrability theorems, KAM tori,
Arnold diffusion, periodic-orbit catalogues and "isles of regularity"). Those topics are not repeated here.

## How to read the tags

| Tag | Meaning |
|---|---|
| `FT` | I opened and read the full text (arXiv PDF or publisher PDF) for the statement given. |
| `ABS` | I read the abstract (publisher page, arXiv, OpenAlex copy of the abstract, or a zbMATH review). |
| `REC` | Bibliographic record only (Crossref / zbMATH). Nothing about content is confirmed by me. |
| `via X [FT]` | The statement about this paper is taken from another paper X, whose full text I read. It is second-hand. |
| `UNVERIFIED` | I could not confirm it. Do not rely on it. |

Record sources: Crossref REST API (`api.crossref.org`), arXiv API, OpenAlex API (abstracts), zbMATH Open API,
Springer article pages. Nothing below is filled in from memory; where my own reading of notation or my own
inference enters, it is marked "my reading" or "inference".

---

## 1. Hill stability from the integrals

### Records

| Reference | Record | Tag |
|---|---|---|
| C. Marchal, G. Bozis, "Hill stability and distance curves for the general three-body problem", Celestial Mechanics 26(3), 311–333 (1982). DOI 10.1007/BF01230725 | Crossref + Springer abstract | `ABS` |
| C. Marchal, D. G. Saari, "Hill regions for the general three-body problem", Celestial Mechanics 12(2), 115–129 (1975). DOI 10.1007/BF01230206 | Crossref + Springer abstract | `ABS` |
| K. Zare, "The effects of integrals on the totality of solutions of dynamical systems", Celestial Mechanics 14(1), 73–83 (1976). DOI 10.1007/BF01247133 | Crossref + Springer abstract | `ABS` |
| K. Zare, "Bifurcation points in the planar problem of three bodies", Celestial Mechanics 16(1), 35–38 (1977). DOI 10.1007/BF01235726 | Crossref + Springer abstract | `ABS` |
| V. G. Golubev, "Regions where motion is impossible in the three-body problem", Sov. Phys. Dokl. 12, 529–531 (1967); transl. from Dokl. Akad. Nauk SSSR 174, 767–770 (1967). Zbl 0166.42903 | zbMATH record | `REC` |
| V. G. Golubev, "Hill stability in the unrestricted three-body problem", Sov. Phys. Dokl. 13, 373–375 (1968); transl. from Dokl. Akad. Nauk SSSR 180, 308–311 (1968). Zbl 0187.22301 | zbMATH record | `REC` |
| S. Smale, "Topology and mechanics. I", Inventiones Mathematicae 10(4), 305–331 (1970). DOI 10.1007/BF01418778. Zbl 0202.23201 | Crossref + zbMATH review | `ABS` |
| S. Smale, "Topology and mechanics. II: The planar n-body problem", Inventiones Mathematicae 11(1), 45–64 (1970). DOI 10.1007/BF01389805. Zbl 0203.26102 | Crossref + zbMATH review | `ABS` |
| C. Marchal, *The Three-Body Problem*, Studies in Astronautics 4, Elsevier, Amsterdam, 1990, xvi + 576 pp. Zbl 0719.70006 | zbMATH record + review | `REC` for the Hill-stability content |
| G. B. Valsecchi, A. Carusi, A. E. Roy, "The effect of orbital eccentricities on the shape of the Hill-type analytical stability surfaces in the general three-body problem", Celestial Mechanics 32(3), 217–230 (1984). DOI 10.1007/BF01236601 | Crossref + Springer abstract | `ABS` |
| A. C. Petit, J. Laskar, G. Boué, "Hill stability in the AMD framework", A&A 617, A93 (2018). DOI 10.1051/0004-6361/201833088; arXiv:1806.08869 | Crossref + arXiv PDF | `FT` |

### What each establishes

- **Marchal & Saari 1975** `ABS`: for the general three-body problem there are regions of physical and
  configuration space where motion cannot occur, analogous to the Hill regions of the circular restricted
  problem; "These regions depend upon the constants of energy and angular momentum."
- **Zare 1976** `ABS`: regions of possible motion for the planar three-body problem; zero-velocity surfaces;
  "The governing parameters are the energy, angular momentum and the masses of the participating bodies."
- **Zare 1977** `ABS`: "An essential parameter in the planar problem of three bodies is the product of the
  square of the angular momentum and of the total energy (c²H)." "There exist critical values of this
  parameter below which exchange between bodies cannot occur." The paper gives an analytical criterion for
  these "bifurcation points" for any given masses. Domain: planar, general masses.
- **Marchal & Bozis 1982** `ABS`: Hill stability is extended from the circular restricted problem to the
  general three-body problem (also to positive energy). "Hill stable systems of negative energy present a
  hierarchy: they have a close binary that can be neither approached nor disrupted by the third body."
  Restricted, planetary and lunar limits and some stellar cases are analysed.
- **The explicit criterion, as stated in Petit, Laskar & Boué 2018** `FT` (their Proposition 1, attributed to
  Marchal & Bozis 1982). With H the energy and G the norm of the total angular momentum they form two
  lengths, a generalised semi-major axis a ∝ −1/H and a generalised semi-latus rectum p ∝ G², and state
  "a and p are the two length units that can be built from the first integrals H and G". Sundman's
  inequality gives (ρ/ν)² ≥ p/a, where ρ is the mean quadratic distance and ν the mean harmonic distance,
  and p/a is proportional to −H·G² with a factor that depends only on the masses (their eq. 15). The
  function R = (ρ/ν)² depends only on the shape of the triangle and the masses; it has minima at the
  equilateral points and three saddles at the collinear points L1, L2, L3. Proposition 1: for a
  negative-energy system with m0 ≥ m1 ≥ m2, if P2 is not initially inside the Hill region of P1, "the system
  is Hill stable if p/a > R(L1)". Because R depends only on ratios of mutual distances, the argument is made
  in the plane of the three bodies and is not restricted to planar motion; their AMD form of the criterion
  is "only expanded in the planets-to-star mass ratio ε and not in the semi-major axis ratio, in
  eccentricities nor in the mutual inclination".
- **Limits of the criterion, same source** `FT`: "if P2 is in the outer region, the Hill stability cannot
  constrain the possibility of ejection. Similarly, if P2 is closer to the star (in the inner region), a
  collision with the star is still possible." Abstract: "Hill stability does not protect from the ejection of
  the outer planet." On chaos: the authors cite Deck et al. 2013 for "an area where orbits are chaotic due to
  the overlap of MMR but long lived due to Hill stability", and their own maps show a region of Hill-stable
  chaotic orbits near mean-motion-resonance overlap.
- **Smale 1970 I, II** `ABS` (zbMATH reviews): the integral manifolds are I_{c,p} = (E × J)⁻¹(c,p) for energy
  c and angular momentum p; the bifurcation set Σ is the set of (c,p) over which the topological type of
  I_{c,p} changes. For the planar n-body problem (part II) "The bifurcation set of the energy-angular
  momentum map I is the union of the critical values of I and the coordinate axes", and "The critical values
  of I can be described by the relative equilibria of the problem." Rigorous; planar n-body.
- **Valsecchi, Carusi & Roy 1984** `ABS`: Hill-type stability surfaces for non-zero initial eccentricities
  differ significantly from the zero-eccentricity ones; "no analytical guarantee of Hill-type stability can be
  given to any of the satellites against solar perturbations."
- **Golubev 1967, 1968; Marchal 1990** `REC`: existence, title, venue and pages confirmed. I did not open the
  text, so I record no content.

### Answer to the key question

Yes, with three qualifications, all from sources I read.

1. The scale-invariant product (angular momentum)² × (energy), with a mass-dependent normalisation, compared
   with its value at a collinear (Euler) central configuration, gives a rigorous **sufficient** condition for
   Hill stability: a close binary that "can be neither approached nor disrupted by the third body" (Marchal &
   Bozis `ABS`), no exchange (Zare 1977 `ABS`, planar). It is a theorem resting on Sundman's inequality
   (Petit et al. `FT`).
2. It needs negative energy and one discrete fact about the initial state: which region the system starts
   in (Petit et al. `FT`, Proposition 1). The integrals and masses alone do not supply that.
3. It says nothing about escape of the third body (stated explicitly in Petit et al. `FT`) and it does not
   exclude chaos (Hill-stable chaotic orbits are reported in the same paper and attributed to Deck et al.
   2013). The converse does not hold as a theorem: failing the inequality only removes the topological
   barrier.

---

## 2. Lagrange equilateral solutions

### Records

| Reference | Record | Tag |
|---|---|---|
| M. Gascheau, "Examen d'une classe d'équations différentielles et application à un cas particulier du problème des trois corps", Comptes Rend. Acad. Sciences 16 (1843) 393–394 | citation as printed in Hu–Long–Sun 2014 reference list | `via Hu–Long–Sun [FT]` |
| E. J. Routh, "On Laplace's three particles with a supplement on the stability or their motion", Proc. London Math. Soc. 6 (1875) 86–97 | citation as printed in Hu–Long–Sun 2014 reference list | `via Hu–Long–Sun [FT]` |
| J. M. A. Danby, "The stability of the triangular Lagrangian points in the general problem of three bodies", Astronomical Journal 69, 294 (1964). DOI 10.1086/109271 (Hu–Long–Sun cite pp. 294–296) | Crossref + abstract | `ABS` |
| G. E. Roberts, "Linear Stability of the Elliptic Lagrangian Triangle Solutions in the Three-Body Problem", J. Differential Equations 182(1), 191–218 (2002). DOI 10.1006/jdeq.2001.4089. Zbl 1181.70015 | Crossref + zbMATH record; no abstract obtainable | `REC`, content `via Hu–Long–Sun [FT]` |
| R. Martínez, A. Samà, C. Simó, "Stability diagram for 4D linear periodic systems with applications to homographic solutions", J. Differential Equations 226(2), 619–651 (2006). DOI 10.1016/j.jde.2006.01.014. Zbl 1108.34032 | Crossref + zbMATH review | `ABS`, plus `via Hu–Long–Sun [FT]` |
| K. R. Meyer, D. S. Schmidt, "Elliptic relative equilibria in the N-body problem", J. Differential Equations 214(2), 256–298 (2005). DOI 10.1016/j.jde.2004.09.006 | Crossref | `REC`, content `via Hu–Long–Sun [FT]` |
| X. Hu, S. Sun, "Morse index and stability of elliptic Lagrangian solutions in the planar three-body problem", Advances in Mathematics 223(1), 98–119 (2010). DOI 10.1016/j.aim.2009.07.017. Zbl 1354.70026 | Crossref + abstract (Semantic Scholar copy) | `ABS` |
| X. Hu, Y. Long, S. Sun, "Linear Stability of Elliptic Lagrangian Solutions of the Planar Three-Body Problem via Index Theory", Arch. Ration. Mech. Anal. 213(3), 993–1045 (2014). DOI 10.1007/s00205-014-0749-6; arXiv:1206.6162 | Crossref + arXiv PDF | `FT` (introduction and summary of results) |
| X. Hu, Y. Ou, P. Wang, "Trace Formula for Linear Hamiltonian Systems with its Applications to Elliptic Lagrangian Solutions", Arch. Ration. Mech. Anal. 216(1), 313–357 (Crossref issued 2014). DOI 10.1007/s00205-014-0810-5; arXiv:1308.4745 | Crossref + arXiv PDF | `FT` (introduction) |

### What each establishes

- **Mass parameter** (Hu–Long–Sun `FT`, eq. 1.4): β = 27(m1m2 + m1m3 + m2m3)/(m1 + m2 + m3)², β ∈ [0, 9].
- **Circular case, e = 0** (Hu–Long–Sun `FT`, listed among results "rigorously proved", attributed to
  Gascheau 1843 and Routh 1875 "independently"): "the relative equilibrium, i.e., the case of e = 0, is
  linearly stable if and only if β < 1; it is only spectrally stable and not linearly stable when β = 1, and
  linearly unstable (in fact, CS) when β > 1." β < 1 is exactly 27(m1m2 + m2m3 + m3m1) < (m1 + m2 + m3)².
  Rigorous, sharp, planar, all masses.
- **Danby 1964** `ABS`: the elliptic equilateral configuration "is stable (against infinitesimal
  displacements)" if the mass combination (m1m2 + m2m3 + m3m1)/(m1 + m2 + m3)² "is less than some quantity
  that depends only on the eccentricity of the Keplerian orbits".
- **Roberts 2002** (`via Hu–Long–Sun [FT]`): "reduced all the symmetries of the problem and their first
  integrals and studied the case of sufficiently small e ≥ 0 by perturbation techniques"; partial stability
  bifurcation diagram.
- **Meyer & Schmidt 2005** (`via Hu–Long–Sun [FT]`): decomposed the fundamental solution symplectically into
  a Keplerian part and an "essential part" (a path of 4 × 4 symplectic matrices) that decides stability.
- **Martínez, Samà & Simó 2006** (zbMATH review `ABS`): normal-form stability regions for a family of
  4-dimensional time-periodic linear Hamiltonian systems, "applied to the study of the linear stability of
  homographic solutions of the generalized planar three-body problem, for some homogeneous gravity potential
  of degree −α, 0 < α < 2, including the Newtonian case α = 1". (`via Hu–Long–Sun [FT]`): rigorous for small
  e and for e close to 1; "a much more complete bifurcation diagram numerically" over the full (β, e) range.
- **Hu & Sun 2010** `ABS`: relates Morse index and stability of elliptic Lagrangian solutions through
  Maslov-type index theory; "an estimate of the algebraic multiplicity of unit eigenvalues of its monodromy
  matrix in terms of the Morse index"; "a criterion to spectral stability of relative equilibrium".
- **Hu, Long & Sun 2014** `FT`: a rigorous analytical method over the full rectangle [0, 9] × [0, 1): three
  curves exist (two −1-degeneracy curves and one envelope curve), and "the linear stability pattern of such
  elliptic Lagrangian solutions changes if and only if the parameter (β, e) passes through each of these
  three curves" (abstract). Before this paper, "the major part of the intermediate region in the (β, e)
  rectangle ... is totally unknown theoretically, besides numerical results." They also record that for β
  slightly larger than 1 "some of the elliptic relative equilibrium with e > 0 small can be linearly stable
  even though the relative equilibrium with e = 0 is not."
- **Hu, Ou & Wang 2014** `FT` (introduction): explicit estimates of a stable region and a hyperbolic region
  from a trace formula. They note it was proved in Hu–Long–Sun that the Lagrangian orbit "is hyperbolic for
  β = 9 (equal mass case) with any eccentricity e ∈ [0, 1)", and by Ou that it is hyperbolic for β > 8.

### Answers to the key questions

- **Is linear stability determined by exactly two parameters, β and e?** Yes. Hu–Long–Sun `FT`: "the
  stability of elliptic Lagrangian solutions depends on two parameters, namely the mass parameter β ∈ [0, 9]
  ... and the eccentricity e ∈ [0, 1)". Consistent with Danby `ABS` and Hu–Ou–Wang `FT`. Planar problem,
  linear stability only.
- **Is nonlinear (Lyapunov) stability known?** `UNVERIFIED`. I found no source in this pass that proves or
  refutes nonlinear stability of the equilateral solutions of the general three-body problem. The only
  related statement I read is in Barutello–Jadanza–Portaluri (item 4) `FT`: the Lyapunov-function approach
  (showing an integral has an isolated extremum) "never works in the case of relative equilibria, and for
  this reason it is hopeless to try to prove their stability (or instability)" by that route. The
  restricted-problem result of K. R. Meyer, D. S. Schmidt, "The stability of the Lagrange triangular point
  and a theorem of Arnold", J. Differential Equations 62(2), 222–236 (1986), DOI 10.1016/0022-0396(86)90098-7
  is `REC` only.

---

## 3. Euler collinear solutions

| Reference | Record | Tag |
|---|---|---|
| Q. Zhou, Y. Long, "Maslov-Type Indices and Linear Stability of Elliptic Euler Solutions of the Three-Body Problem", Arch. Ration. Mech. Anal. 226(3), 1249–1301 (2017). DOI 10.1007/s00205-017-1154-8; arXiv:1510.06822 | Crossref + arXiv PDF | `FT` (introduction, Theorems 1.1 and 1.5, Section 3) |
| X. Hu, Y. Ou, "Collision Index and Stability of Elliptic Relative Equilibria in Planar n-body Problem", Commun. Math. Phys. 348(3), 803–845 (2016). DOI 10.1007/s00220-016-2695-7; arXiv:1509.02605 | Crossref + arXiv abstract | `ABS` |

- **Zhou & Long 2017** `FT`. The stability of elliptic Euler solutions depends on two parameters: the
  eccentricity e and a mass parameter β ∈ [0, 7] (a different β from the Lagrange one; it is defined through
  the root of Euler's quintic). For the circular case, Section 3 concludes that for β ≥ 0 the essential part
  of the monodromy "possesses one pair of positive hyperbolic characteristic multipliers ... and one pair of
  elliptic characteristic multipliers". Theorem 1.5 lists the normal form of the essential monodromy for all
  β ≥ 0 and 0 ≤ e < 1; in every case with β > 0 the normal form contains the summand D(2).
- **My reading of Theorem 1.5**: D(2) denotes a positive real hyperbolic pair in Long's notation, so the
  elliptic Euler solutions have at least one hyperbolic pair, hence are linearly unstable, for every
  admissible mass parameter and every eccentricity in [0, 1). The paper does not use the words "linearly
  unstable" in the passages I read; this sentence is my inference from the listed normal forms. The circular
  statement (one hyperbolic pair, one elliptic pair) is explicit.
- **Hu & Ou 2016** `ABS`: introduces a collision index and gives "some new hyperbolic criteria"; proves that
  "generically, the ERE of minimal central configurations are hyperbolic in the near-collision case", with
  "detailed analysis of Euler collinear orbits in the near-collision case".

**Answer.** Circular Euler relative equilibria: linearly unstable for all masses (one positive hyperbolic
pair), explicit in Zhou & Long `FT`. Elliptic Euler orbits: unstable for all masses and all e ∈ [0, 1) on my
reading of their Theorem 1.5. Planar, linear, rigorous.

---

## 4. Index theory and variational character

### Records

| Reference | Record | Tag |
|---|---|---|
| D. Offin, "Hyperbolic minimizing geodesics", Trans. Amer. Math. Soc. 352(7), 3323–3338 (2000). DOI 10.1090/S0002-9947-00-02483-1 | Crossref + abstract | `ABS` |
| D. Offin, H. Cabral, "Hyperbolicity for symmetric periodic orbits in the isosceles three body problem", Discrete Contin. Dyn. Syst. S 2(2), 379–392 (2009). DOI 10.3934/dcdss.2009.2.379 | Crossref + abstract | `ABS` |
| X. Hu, S. Sun, "Index and Stability of Symmetric Periodic Orbits in Hamiltonian Systems with Application to Figure-Eight Orbit", Commun. Math. Phys. 290(2), 737–777 (2009). DOI 10.1007/s00220-009-0860-y. Zbl 1231.37031 | Crossref + Springer abstract | `ABS` |
| X. Hu, Y. Ou, P. Wang 2014 (see item 2) | | `ABS` for the general criterion |
| V. L. Barutello, R. D. Jadanza, A. Portaluri, "Linear instability of relative equilibria for n-body problems in the plane", J. Differential Equations 257(6), 1773–1813 (2014). DOI 10.1016/j.jde.2014.05.017; arXiv:1310.8318 | Crossref + arXiv PDF | `FT` (introduction, statements) |
| X. Hu, A. Portaluri, R. Yang, "A dihedral Bott-type iteration formula and stability of symmetric periodic orbits", Calc. Var. Partial Differ. Equ. 59(2), Paper No. 51, 40 pp. (2020). Zbl 1485.70008; arXiv:1705.09173 | zbMATH record + arXiv PDF | `FT` (introduction, Section 5 statements) |
| A. Portaluri, L. Wu, R. Yang, "Linear instability for periodic orbits of non-autonomous Lagrangian systems", arXiv:1907.05864 | arXiv abstract; journal publication not checked | `ABS` |
| A. Portaluri, L. Wu, R. Yang, "Linear instability of periodic orbits of free period Lagrangian systems", arXiv:2109.12022 | arXiv abstract; journal publication not checked | `ABS` |
| G. E. Roberts, "Spectral instability of relative equilibria in the planar n-body problem", Nonlinearity 12(4), 757–769 (1999). DOI 10.1088/0951-7715/12/4/302 | Crossref + abstract | `ABS` |

### Exactly what is proven

- **Offin 2000** `ABS`: a Sturm-type comparison theorem for linearised Hamiltonian flows via Lagrangian
  intersection theory; "a sufficient condition that arclength minimizing closed geodesics, for an
  n-dimensional Riemannian manifold, are hyperbolic under the geodesic flow. This partially answers a
  conjecture of G. D. Birkhoff." Setting: geodesic flows, not the n-body problem.
- **Offin & Cabral 2009** `ABS`: in the isosceles three-body problem with arbitrary masses, symmetric
  action-minimising non-collision periodic orbits exist, and Theorem 4.1 states that "the minimizing curves in
  the three dimensional reduced energy momentum surface can be extended to periodic curves which are
  generically hyperbolic." Sufficient condition, generic, inside an invariant subsystem, minimisation over a
  symmetry class.
- **Hu & Sun 2009** `ABS`: stability criteria for symmetric periodic orbits from Maslov index theory, built
  on "a generalized Bott-type iteration formula for periodic solution in the presence of finite group
  action"; a formula relating the Morse index of an orbit of a Lagrangian system to the Maslov index of the
  fundamental solution; application to the figure-eight, where "we clarify the relationship between linear
  stability and its variational nature on various loop spaces." The precise theorem statements are
  `UNVERIFIED` (paywalled; zbMATH review withheld).
  `via Hu–Portaluri–Yang [FT]`: the Morse index of the figure-eight is 2 on the full loop space and 0 on two
  symmetric subspaces ("n₋(x) = 2, n₋² = n₋³ = 0 ... follows directly from [HS09, Remark 5.12]"), and "these
  results were numerically obtained".
- **Hu, Ou & Wang 2014** `ABS`: a trace formula that "connects the monodromy matrix of a symmetric periodic
  orbit with the infinite sum of eigenvalues of the Hessian of the action functional"; from it, estimates of
  the relative Morse index and "a series of new stability criteria for the symmetric periodic orbits".
- **Barutello, Jadanza & Portaluri 2014** `FT`: "Theorem. Let x̄ be a critical point of the augmented
  potential and assume that it has even nullity. If iMorse(x̄) is odd, then the relative equilibrium
  corresponding to x̄ is spectrally unstable." "Corollary. ... If its Morse index or its nullity are odd then
  the corresponding relative equilibrium is linearly unstable." Planar n-body-type problems, α-homogeneous
  and logarithmic potentials. Sufficient condition for instability only. The same paper restates Moeckel's
  conjecture: a linearly stable relative equilibrium corresponds to a non-degenerate minimum of the augmented
  potential. That is a conjecture, not a theorem.
- **Hu, Portaluri & Yang 2020** `FT`: "Corollary 3 (Offin 1992). We assume that the operator L is reversible,
  non-degenerate ... and have a vanishing Morse index. Then the associated monodromy matrix M_T is
  hyperbolic." Also: "the figure-eight orbit can be seen as the minimizer of the action functional on the
  D6-equivariant loop space".
- **Portaluri, Wu & Yang** `ABS`: general criteria "for a priori detecting the linear instability of a
  periodic orbit ... simply by looking at the parity of the spectral index", "inspired by the classical
  Poincaré criterion about the instability of orientation preserving minimizing closed geodesics on
  surfaces".
- **Roberts 1999** `ABS`: "An inequality is derived which must be satisfied for a relative equilibrium of the
  n-body problem to be spectrally stable."

### Answer

There are verified theorems, and all of them are one-directional sufficient conditions.

- Parity criteria: odd Morse (or spectral) index implies linear or spectral instability (Barutello et al.
  `FT`; Portaluri–Wu–Yang `ABS`).
- Minimiser criteria in special settings: reversible, non-degenerate, Morse index zero implies hyperbolic
  (Offin, as quoted in Hu–Portaluri–Yang `FT`); symmetric minimisers in the isosceles problem are generically
  hyperbolic (Offin & Cabral `ABS`).
- No theorem I verified says that action minimisers of the n-body problem are unstable in general. The
  figure-eight is a counter-example to any such blanket statement: it is a minimiser on a symmetric loop
  space (Hu–Portaluri–Yang `FT`) and it is linearly stable (item 5). Its Morse index on the full loop space
  is 2, not 0 (`via Hu–Portaluri–Yang [FT]`).
- The index is a property of a given periodic orbit and its linearisation. It is not a function of the
  integrals.

---

## 5. Figure-eight stability

| Reference | Record | Tag |
|---|---|---|
| T. Kapela, C. Simó, "Computer assisted proofs for nonsymmetric planar choreographies and for stability of the Eight", Nonlinearity 20(5), 1241–1255 (2007). DOI 10.1088/0951-7715/20/5/010 | Crossref + abstract | `ABS` |
| J. Galán, F. J. Muñoz-Almaraz, E. Freire, E. Doedel, A. Vanderbauwhede, "Stability and Bifurcations of the Figure-8 Solution of the Three-Body Problem", Phys. Rev. Lett. 88(24), 241101 (2002). DOI 10.1103/PhysRevLett.88.241101 | Crossref + abstract | `ABS` |
| C. Simó, "Dynamical properties of the figure eight solution of the three-body problem", in *Celestial Mechanics. Dedicated to Donald Saari for his 60th birthday*, Contemporary Mathematics 292, AMS, 2002, pp. 209–228. DOI 10.1090/conm/292/04926. Zbl 1151.70316 | Crossref + zbMATH summary | `ABS` |
| G. E. Roberts, "Linear stability analysis of the figure-eight orbit in the three-body problem", Ergodic Theory Dynam. Systems 27(6), 1947–1963 (2007). DOI 10.1017/S0143385707000284 | Crossref + abstract | `ABS` |

- **Galán et al. 2002** `ABS`: stability "as the masses are varied"; "It is shown by numerical continuation
  and the evaluation of the characteristic multipliers that the solution is stable only in a narrow mass
  interval." Numerical continuation, not a theorem.
- **Simó 2002** `ABS` (zbMATH summary): "The key property is stability"; among the hundreds of three-body
  choreographies found numerically, the eight "is the only one found to be stable".
- **Kapela & Simó 2007** `ABS`: computer-assisted proof giving rigorous bounds on the monodromy matrix,
  "used to show linear stability of the Eight solution restricted to the plane and zero angular momentum
  motions." Equal masses; note the restriction.
- **Roberts 2007** `ABS`: "the well-known figure-eight orbit of the three-body problem is linearly stable";
  rigorous estimates show "the characteristic multipliers are distinct and lie on the unit circle."

**Answer.** Verified at abstract level: the eight is linearly stable at equal masses (rigorous: Kapela &
Simó; Roberts), and the stable range in mass is "a narrow mass interval" (numerical: Galán et al.). The width
of that interval as a number is `UNVERIFIED`; I did not open the PRL or the Simó text. Nonlinear stability is
not addressed by any abstract I read.

---

## 6. Hierarchical triples: empirical and semi-analytic criteria

### Records

| Reference | Record | Tag |
|---|---|---|
| P. Eggleton, L. Kiseleva, "An Empirical Condition for Stability of Hierarchical Triple Systems", Astrophys. J. 455, 640 (1995). DOI 10.1086/176611 | Crossref + abstract | `ABS`; formula `via Vynatheya et al. [FT]` |
| R. A. Mardling, S. J. Aarseth, "Tidal interactions in star cluster simulations", MNRAS 321(3), 398–420 (2001). DOI 10.1046/j.1365-8711.2001.03974.x | Crossref + abstract | `ABS`; formula `via Vynatheya et al. [FT]`, method `via Hayashi et al. 2023 [FT]` |
| R. Mardling, S. Aarseth, "Dynamics and Stability of Three-Body Systems", in *The Dynamics of Small Bodies in the Solar System* (1999), pp. 385–392. DOI 10.1007/978-94-015-9221-5_38 | Crossref | `REC` |
| R. A. Mardling, "Resonance, Chaos and Stability: The Three-Body Problem in Astrophysics", in *The Cambridge N-Body Lectures*, Lecture Notes in Physics 760 (2008), pp. 59–96. DOI 10.1007/978-1-4020-8431-7_3 | Crossref + chapter abstract (uninformative) | `REC` for the stability content |
| M. Valtonen, H. Karttunen, *The Three-Body Problem*, Cambridge University Press, 2006. DOI 10.1017/CBO9780511616006; ISBN 9780521852241 | Crossref | `REC` |
| M. Tory, E. Grishin, I. Mandel, "Empirical stability boundary for hierarchical triples", Publ. Astron. Soc. Australia 39, e062 (2022). DOI 10.1017/pasa.2022.57; arXiv:2208.14005 | Crossref + arXiv PDF | `FT` |
| T. Hayashi, A. A. Trani, Y. Suto, "Dynamical Disruption Timescales and Chaotic Behavior of Hierarchical Triple Systems", Astrophys. J. 939(2), 81 (2022). DOI 10.3847/1538-4357/ac8f48; arXiv:2207.12672 | Crossref + arXiv abstract | `ABS` |
| T. Hayashi, A. A. Trani, Y. Suto, "Lagrange versus Lyapunov Stability of Hierarchical Triple Systems: Dependence on the Mutual Inclination between Inner and Outer Orbits", Astrophys. J. 943(1), 58 (2023). DOI 10.3847/1538-4357/acac1e; arXiv:2209.08487 | Crossref + arXiv PDF | `FT` (introduction) |
| P. Vynatheya, A. S. Hamers, R. A. Mardling, E. P. Bellinger, "Algebraic and machine learning approach to hierarchical triple-star stability", MNRAS 516(3), 4146–4155 (2022). DOI 10.1093/mnras/stac2540; arXiv:2207.03151 | Crossref + arXiv PDF | `FT` |
| P. Vynatheya, R. A. Mardling, A. S. Hamers, "Quadruple-star systems are not always nested triples: a machine learning approach to dynamical stability", MNRAS 525(2), 2388–2398 (2023). DOI 10.1093/mnras/stad2410; arXiv:2301.09930 | Crossref + arXiv abstract | `ABS` |
| F. Lalande, A. A. Trani, "Predicting the Stability of Hierarchical Triple Systems with Convolutional Neural Networks", Astrophys. J. 938(1), 18 (2022). DOI 10.3847/1538-4357/ac8eab; arXiv:2206.12402 | Crossref + arXiv PDF | `FT` |

### Quantity, definition of "stable", accuracy

| Criterion | Quantity that decides | Definition of "stable" | Kind | Reported accuracy |
|---|---|---|---|---|
| Eggleton & Kiseleva 1995 | Y = a_out(1 − e_out) / [a_in(1 + e_in)] compared with Y_crit(q_in, q_out); stable if Y > Y_crit (`via Vynatheya [FT]`). I did not transcribe the Y_crit expression (text extraction garbled) | "remains in the same hierarchical configuration after 100 orbits of the 'outer' binary" (`via Vynatheya [FT]`) | Empirical fit (`ABS`: "A new empirical criterion") | Overall score 0.86 on the Vynatheya et al. test set (`FT`, their Table 4) |
| Mardling & Aarseth 2001 | R_p,crit / a_in = 2.8 [(1 + q_out)(1 + e_out)/(1 − e_out)^{1/2}]^{2/5} (1 − 0.3 i_mut/π), with R_p = a_out(1 − e_out); stable if R_p > R_p,crit (`via Vynatheya [FT]`, their eq. 2). No dependence on e_in or q_in | Two nearly identical systems (differing by Δe_in = 10⁻⁷) are integrated and the divergence of a_in is judged at 100 outer periods (`via Hayashi 2023 [FT]`, citing a private communication from Mardling). Hayashi et al. therefore classify it as a Lyapunov-type (chaos) criterion, not an escape criterion | Semi-analytic: analytic form from a chaos boundary, numerical factor fitted; the inclination factor is called "ad-hoc" by Vynatheya et al. | Overall score 0.90 on the same test set (`FT`) |
| Tory, Grishin & Mandel 2022 | a_in / R_p,out ≤ 10^(−0.6 + 0.04 q_out) · q_out^(0.32 + 0.1 q_out) for coplanar prograde systems, with a further inclination factor (`FT` abstract) | "An orbit was classified as stable if it survived for 100 outer orbital periods (P_out) without disruption" (`FT`) | Empirical fit to N-body grids | "predicts the stability of 10⁴ orbits randomly initialised close to the stability boundary with 87.7% accuracy" (`FT`) |
| Vynatheya et al. 2022, formula | Updated Mardling–Aarseth form with added (1 + e_in) dependence and a non-linear inclination dependence; same (1 + q_out)^{2/5} factor, no q_in dependence (`FT`) | "stable if it remains bound for 100 outer orbits and if the semimajor axes of both inner and outer orbits do not change by more than 10% of the initial value" (`FT`) | Algebraic fit | Overall 93%; precision stable/unstable 93%/92%; recall 85%/96% (`FT`) |
| Vynatheya et al. 2022, MLP | Multilayer perceptron on initial orbital parameters, trained on 10⁶ triples integrated with MSTAR (`FT`) | Same as above | Learned classifier | Overall 95%; precision 93%/96%; recall 92%/96% (`FT`) |
| Vynatheya, Mardling & Hamers 2023 | MLPs for 2+2 and 3+1 quadruples, 5 × 10⁵ systems each (`ABS`) | "stability (or long-term boundedness)" (`ABS`); integration length not checked | Learned classifier | 94% (2+2) and 93% (3+1); "nested triple" approach 88% and 66% (`ABS`) |
| Lalande & Trani 2022 | CNN on time series from the first 5 × 10⁵ inner orbits; best model uses six series: semimajor-axis ratio, both eccentricities, mutual inclination, two arguments of pericentre. 5 × 10⁶ triples simulated with TSUNAMI (`FT` abstract) | Run to 10⁸ inner periods; unstable if a "breakup" occurs, defined as a1/a2 deviating from its initial value by more than 15% (`FT`) | Learned classifier that needs a short integration | Area under the curve "over 95%" (0.956 in text) (`FT`) |
| Hayashi, Trani & Suto 2022 | Improved fit to the Mardling–Aarseth criterion, plus an empirical fit to disruption timescales up to 10⁹ inner periods (`ABS`) | Disruption time, not a binary label | Empirical fit to N-body | No single accuracy figure in the abstract. "the disruption timescales of triples are highly sensitive to the tiny change of the initial parameters" (`ABS`) |
| Hayashi, Trani & Suto 2023 | Disruption timescale T_d / P_out as a function of orbital parameters, runs up to 10⁷ P_out (`ABS`) | "Lagrange stability" = no escape or disruption, contrasted with "Lyapunov-like stability" = chaos (`ABS`, `FT`) | N-body survey | ZKL oscillations destabilise roughly 60° < i_mut < 150°; i_mut > 160° strongly stabilised (`ABS`) |

Further verified statements:

- Tory et al. `FT`: "Hierarchical systems are deemed stable if they maintain their hierarchical structure
  without collision or ejection for a large number" of orbits; they note Hayashi et al. 2022 showed "some
  orbits (especially orbits with large e_out and large mutual inclinations) could reach instability much
  later, after ≳ 10⁴ P_out". Their stable fraction is computed over 20 mean anomalies per grid point, so the
  outcome depends on orbital phase.
- Vynatheya et al. `FT`: "The physical origin of chaotic behaviour in hierarchical triples involves resonant
  interactions between the inner orbit and harmonics of the outer orbit (Mardling 2008, 2013)." They also
  state their classification "is not absolute" because 100 outer orbits does not capture long-term evolution.
- Hayashi et al. 2023 `FT`: Lyapunov-type stability "may not be directly used in judging" whether a triple
  stays bound; "their Lagrange stability cannot be determined from the short-term local behavior that
  characterizes Lyapunov stability."
- Lalande & Trani `FT`: "triple systems are inherently chaotic, and the boundary between stable and unstable
  orbits is fractal in the initial phase space. Consequently, any criterion based only on partial initial
  conditions is destined to be approximate at best."
- Mardling 2008 and Valtonen & Karttunen 2006: existence confirmed; I record no content from them.

---

## 7. Planetary regime

### Records

| Reference | Record | Tag |
|---|---|---|
| J. Wisdom, "The resonance overlap criterion and the onset of stochastic behavior in the restricted three-body problem", Astronomical Journal 85, 1122–1133 (1980). DOI 10.1086/112778 | Crossref (first page) + OpenAlex (page range, abstract) | `ABS`; scaling law `via Hadden & Lithwick [FT]` |
| B. Gladman, "Dynamics of Systems of Two Close Planets", Icarus 106(1), 247–263 (1993). DOI 10.1006/icar.1993.1169 | Crossref + abstract | `ABS` |
| B. V. Chirikov, "A universal instability of many-dimensional oscillator systems", Physics Reports 52(5), 263–379 (1979). DOI 10.1016/0370-1573(79)90023-1 | Crossref | `REC`; character `via Hadden & Lithwick [FT]` |
| J. Laskar, A. C. Petit, "AMD-stability and the classification of planetary systems", A&A 605, A72 (2017). DOI 10.1051/0004-6361/201630022; arXiv:1703.07125 | Crossref + arXiv PDF | `FT` (Section 3) |
| A. C. Petit, J. Laskar, G. Boué, "Hill stability in the AMD framework", A&A 617, A93 (2018). DOI 10.1051/0004-6361/201833088; arXiv:1806.08869 | Crossref + arXiv PDF | `FT` |
| S. Hadden, Y. Lithwick, "A Criterion for the Onset of Chaos in Systems of Two Eccentric Planets", Astronomical Journal 156(3), 95 (2018). DOI 10.3847/1538-3881/aad32c; arXiv:1803.08510 | Crossref + arXiv PDF | `FT` (introduction, Section 2 summary, discussion) |
| D. Tamayo, M. Cranmer, S. Hadden, H. Rein, P. Battaglia, A. Obertas, P. J. Armitage, S. Ho, D. N. Spergel, C. Gilbertson, N. Hussain, A. Silburt, D. Jontof-Hutter, K. Menou, "Predicting the long-term stability of compact multiplanet systems", PNAS 117(31), 18194–18205 (2020). DOI 10.1073/pnas.2001258117; arXiv:2007.06521 | Crossref + OpenAlex (pages) + arXiv PDF | `FT` (abstract, methods passages) |

### What decides stability, and is it rigorous

| Reference | Deciding quantity | Domain | Rigorous? |
|---|---|---|---|
| Chirikov 1979 | Overlap of resonance widths | General nearly integrable Hamiltonian systems | No. "The heuristic criterion states that large-scale chaos arises ... when domains of resonant motion overlap" (`via Hadden & Lithwick [FT]`) |
| Wisdom 1980 | Orbital spacing against mass ratio: first-order mean-motion resonances overlap when (a′ − a)/a′ < 1.46 μ′^{2/7} (`via Hadden & Lithwick [FT]`) | Planar circular restricted problem, small μ (`ABS`: μ = 10⁻³, 10⁻⁴, 10⁻⁵) | No. Heuristic overlap criterion, "found to be in remarkably good agreement" with numerically determined Kolmogorov–Sinai entropy (`ABS`). It predicts chaos, not escape |
| Gladman 1993 | Fractional orbital separation: "for initially circular planetary orbits the system will be Hill stable (that is, stable against close approaches for all time) if the fractional orbital separation Δ > 2.4(μ1 + μ2)^{1/3}" (`ABS`) | Two planets and a star, small mass ratios, initially circular | Derived "by examining the topological stability of the three-body problem", so a leading-order form of the rigorous Hill criterion; "supported by numerical integrations". Also: "A region of bound chaos exterior to the Hill-stable zone is demonstrated." |
| Laskar & Petit 2017 | Relative angular momentum deficit: a two-planet system "is AMD-stable if and only if" C/Λ′ < C_c(α, γ), where C_c depends only on the semi-major-axis ratio α and mass ratio γ (`FT`) | Planetary systems, secular approximation | Rigorous only as a no-orbit-crossing condition under AMD conservation. The step to real stability is a stated conjecture: "we conjecture that in absence of short period resonances, the AMD-stability ensures the practical long-term stability of the system" (`FT`) |
| Petit, Laskar & Boué 2018 | Hill criterion rewritten as a threshold on total AMD given semi-major axes and masses (`FT`) | Two planets, expanded only in ε = (m1 + m2)/m0; "remains excellent up to values of about 10⁻³" | The underlying Hill criterion is rigorous (item 1); the AMD form is a truncated expansion in ε. "Hill stability does not protect from the ejection of the outer planet." |
| Hadden & Lithwick 2018 | Resonance "optical depth" τ_res = 1 defines a critical eccentricity as a function of masses and spacing; spacing enters in units of μ′^{1/4} a′ (`FT`) | Two massive, eccentric, coplanar planets, closely spaced; valid for masses below Wisdom's μ^{2/7} line | No. Heuristic overlap criterion checked against numerical simulations. "the curve τ_res = 1 is not a sharp boundary ... the boundary between regular and chaotic phase-space exhibits fractal structure" (`FT`) |
| Tamayo et al. 2020 (SPOCK) | Gradient-boosted classifier on ten summary features (including MEGNO and resonant quantities) measured in an integration of the first 10⁴ orbits (`FT`) | Compact systems of three or more planets, stability over 10⁹ orbits; instability defined as a pair of planets crossing their Hill spheres. Trained on ≈ 100,000 three-planet systems; holdout test set of ≈ 20,000 (`FT`) | No. Learned classifier. It "significantly outperforms previous methods based on systems' angular momentum deficit, chaos indicators, and parametrized fits" (`ABS`). I did not record a numerical true/false-positive rate |

Note on scope: SPOCK concerns a star with three or more planets, so it is not a three-body result.

---

## 8. Long-time and effective stability theorems

| Reference | Record | Tag |
|---|---|---|
| L. Niederman, "Stability over exponentially long times in the planetary problem", Nonlinearity 9(6), 1703–1751 (1996). DOI 10.1088/0951-7715/9/6/017 | Crossref + abstract | `ABS` |
| N. N. Nekhoroshev, "An exponential estimate of the time of stability of nearly-integrable Hamiltonian systems", Russian Mathematical Surveys 32(6), 1–65 (1977). DOI 10.1070/RM1977v032n06ABEH003859 | Crossref + contents list | `ABS` (contents only) |
| M. Herman, "Some open problems in dynamical systems", Proceedings of the International Congress of Mathematicians 1998 (Documenta Mathematica, Extra Volume ICM 1998, II), pp. 797–808. Crossref DOI 10.4171/dms/1-2/76 (EMS Press) | Crossref + PDF | `FT` (Section 7) |

- **Niederman 1996** `ABS`: "we derive constructively a Nekhorochev-like result of stability in the planetary
  n-body problem. This allows us to give bounds on the variation of the semi-major axes of the planets over
  very long times." Requires extending exponential-stability theorems to "nearly integrable degenerate
  systems". Rigorous theorem. The admissible mass ratios and the explicit time bound are `UNVERIFIED` (not in
  the abstract).
- **Nekhoroshev 1977** `ABS` (contents list): the main theorem is an exponential estimate of the stability
  time under steepness conditions; §12 is "Application of the main theorem to the many-body problem".
- **Herman 1998** `FT`. Already recorded in the existing notes
  (`weaker_integrability_hidden_symmetry.md`, line 52); I re-opened the PDF and the wording matches. Section
  7 is titled "The oldest open question in dynamical systems." The question, for the n-body problem in space
  with n ≥ 3, after fixing the centre of mass and reparametrising the flow on each energy surface: "Is for
  every e the non wandering set of the Hamiltonian flow of H_e on H_e⁻¹(0) nowhere dense in H_e⁻¹(0)? In
  particular, this would imply that the bounded orbits are nowhere dense and no topological stability
  occurs." He adds: "The only thing known is that, even when e < 0, wandering sets do exist", and that
  bounded orbits having positive Lebesgue measure for an open set of masses "is a remarkable result announced
  by V.I. Arnold".

---

## 9. Frequency-map analysis as a stability diagnostic

| Reference | Record | Tag |
|---|---|---|
| J. Laskar, "The chaotic motion of the solar system: A numerical estimate of the size of the chaotic zones", Icarus 88(2), 266–291 (1990). DOI 10.1016/0019-1035(90)90084-M | Crossref | `REC` |
| J. Laskar, "Frequency analysis for multi-dimensional systems. Global dynamics and diffusion", Physica D 67(1–3), 257–281 (1993). DOI 10.1016/0167-2789(93)90210-R. Zbl 0783.58027 | Crossref + zbMATH record | `REC` |
| H. S. Dumas, J. Laskar, "Global dynamics and long-time stability in Hamiltonian systems via numerical frequency analysis", Phys. Rev. Lett. 70(20), 2975–2979 (1993). DOI 10.1103/PhysRevLett.70.2975 | Crossref + abstract | `ABS` (supporting) |
| J. Laskar, "Frequency map analysis and quasiperiodic decompositions", arXiv:math/0305364 (2003) | arXiv abstract | `ABS` (supporting) |

- **Laskar 1990** `REC`: by its title, a numerical estimate of the size of the chaotic zones of the solar
  system. Laskar's 2003 abstract lists "Laskar, 1988, 1990" as applications of frequency analysis to solar
  system dynamics. No further content confirmed.
- **Laskar 1993** `REC`: no abstract obtainable. The method, in the author's later words (`ABS`, 2003):
  "Frequency Map Analysis is a numerical method based on refined Fourier techniques which provides a clear
  representation of the global dynamics of many multi-dimensional systems, and which is particularly adapted
  for systems of 3-degrees of freedom and more." Dumas & Laskar `ABS`: "a numerical technique for studying the
  long-time dynamics of nearly integrable Hamiltonian systems or symplectic maps over large regions of phase
  space."
- One-sentence status: frequency analysis is a numerical diagnostic computed from an integrated trajectory.
  It is not a theorem and not a function of the integrals.

---

## 10. Fractal stability boundaries and chaotic scattering

| Reference | Record | Tag |
|---|---|---|
| P. T. Boyd, S. L. W. McMillan, "Chaotic scattering in the gravitational three-body problem", Chaos 3(4), 507–523 (1993). DOI 10.1063/1.165956 | Crossref + abstract | `ABS` |
| P. Hut, J. N. Bahcall, "Binary-single star scattering. I - Numerical experiments for equal masses", Astrophys. J. 268, 319–341 (1983). DOI 10.1086/160956 | Crossref (first page) + OpenAlex (page range, abstract) | `ABS` |
| P. Hut, "The topology of three-body scattering", Astronomical Journal 88, 1549–1559 (1983). DOI 10.1086/113445 | Crossref + abstract | `ABS` (supporting) |
| N. C. Stone, N. W. C. Leigh, "A statistical solution to the chaotic, non-hierarchical three-body problem", Nature 576(7787), 406–410 (2019). DOI 10.1038/s41586-019-1833-8; arXiv:1909.05272 | Crossref + arXiv abstract | `ABS` (supporting) |

- **Boyd & McMillan 1993** `ABS`: initial-value maps for a binary and an incoming star "contain regular
  regions separated by rivers of chaotic behavior", with a "scaling present in these regions". The word
  "fractal" does not appear in the abstract; whether the paper calls the basin boundaries fractal is
  `UNVERIFIED`.
- **Hut & Bahcall 1983** `ABS`: a Monte Carlo programme of about a million orbit integrations producing cross
  sections and reaction rates for equal masses. The abstract says nothing about fractal boundaries;
  `UNVERIFIED` for that claim.
- **Hut 1983** `ABS`: maps "from initial to final motion" for 10,000 scattering experiments; "the topology of
  the solutions is shown to agree well with theoretical predictions". No statement about fractals in the
  abstract.
- **Verified statements that the boundary is fractal** come from two full texts read for other items, each
  an assertion by the authors, not a proof: Lalande & Trani 2022 `FT` ("the boundary between stable and
  unstable orbits is fractal in the initial phase space") and Hadden & Lithwick 2018 `FT` (the boundary
  between regular and chaotic phase space "exhibits fractal structure", citing Lichtenberg & Lieberman 1983).
- **Stone & Leigh 2019** `ABS`: under an ergodic assumption they derive "closed-form distributions of
  outcomes (e.g. binary orbital elements) given the conserved integrals of motion", in "good agreement" with
  simulations for resonant encounters. This is a statistical statement about ensembles; it does not decide
  the fate of an individual initial condition.

---

## Cross-cutting answers (only from what is verified above)

### (a) Quantities that are functions of the classical integrals and masses alone

- The Hill-stability parameter: −(energy) × (angular momentum)², normalised by a function of the masses, and
  its critical value at a collinear central configuration, which depends on the masses only (Zare 1977 `ABS`;
  Petit et al. `FT`). One extra discrete datum is needed: which region the system starts in.
- The topological type of the integral manifold I_{c,p} and the bifurcation set where it changes (Smale
  `ABS`). For the planar n-body problem the bifurcation values are those of the relative equilibria.
- The forbidden regions of configuration space (Marchal & Saari `ABS`; Zare 1976 `ABS`).
- Statistically only: the distribution of outcomes of non-hierarchical resonant encounters (Stone & Leigh
  `ABS`).
- For the special homographic families the deciding parameters are the masses plus one orbit parameter:
  β alone for circular Lagrange (Gascheau–Routh), (β, e) for elliptic Lagrange, a mass parameter and e for
  Euler. These classify one family of orbits, not arbitrary configurations.

### (b) Quantities that require the phase-space point (orbital elements, phases, or a trajectory)

- Osculating-element criteria: Eggleton–Kiseleva, Mardling–Aarseth, Tory et al., the Vynatheya et al. formula
  and MLP (semi-major-axis ratio or pericentre ratio, eccentricities, mutual inclination, mass ratios). Tory
  et al. average over mean anomaly, so the true outcome also depends on phase.
- AMD-based criteria: masses, semi-major axes and the AMD. The AMD is conserved in the secular system, not
  in the full problem (Laskar & Petit `FT`).
- Resonance-overlap criteria: Wisdom (masses, spacing), Hadden & Lithwick (masses, spacing, eccentricities).
- Criteria that need a short integration: Lalande & Trani CNN (first 5 × 10⁵ inner orbits), SPOCK (first 10⁴
  orbits), the Mardling–Aarseth "ghost orbit" test, frequency-map analysis, Lyapunov-type indicators.
- Disruption timescales (Hayashi et al.), which are reported to be "highly sensitive to the tiny change of
  the initial parameters".
- Linear stability and index invariants of a specific periodic orbit: monodromy multipliers, Morse and
  Maslov indices (items 2 to 5).

### (c) Rigorous conditions versus fits

| Class | Members |
|---|---|
| Rigorous theorem, sufficient condition | Hill stability from c²H (no close approach or exchange; silent on escape and on chaos). Odd Morse index ⇒ instability of relative equilibria (Barutello et al.). Morse index zero + reversible + non-degenerate ⇒ hyperbolic (Offin, as quoted). Exponentially long stability times in the planetary problem (Niederman; Nekhoroshev) |
| Rigorous theorem, sharp for linear stability of one orbit family | Gascheau–Routh β < 1 for circular Lagrange. Structure of the (β, e) diagram for elliptic Lagrange (Hu–Long–Sun) with explicit region estimates (Hu–Ou–Wang). Euler collinear instability (Zhou–Long). Linear stability of the figure-eight at equal masses (Kapela–Simó, Roberts; computer-assisted or rigorous numerics) |
| Rigorous, topological | Smale's classification of integral manifolds by energy and angular momentum |
| Heuristic or semi-analytic | Chirikov overlap; Wisdom μ^{2/7}; Hadden–Lithwick; Mardling–Aarseth; AMD-stability as a predictor of long-term stability (conjectured by its authors) |
| Empirical fit to N-body runs | Eggleton–Kiseleva; Tory et al.; Vynatheya et al. formula; Hayashi et al. timescale fits; Gladman's Δ > 2.4(μ1 + μ2)^{1/3} is a leading-order form of the rigorous Hill criterion, checked numerically |
| Learned classifier | Vynatheya et al. MLP (95%); quadruple MLPs (94%, 93%); Lalande–Trani CNN (AUC > 95%); SPOCK |
| Numerical survey or diagnostic | Galán et al. (mass interval of the eight); Martínez–Samà–Simó full diagram; frequency-map analysis; scattering maps (Hut; Hut & Bahcall; Boyd & McMillan) |

### One observation that bears on the reframed question

No source verified here gives a quantity built from the integrals and masses that decides stability sharply.
The one rigorous integral-based criterion (Hill) is one-sided and concerns close approach only. Every
criterion that addresses escape or long-term survival uses the phase-space point and is a fit or a
classifier with reported accuracy of roughly 86 to 95% over 100 outer orbits; the authors of two of them
state that the boundary is fractal and that criteria based on partial initial conditions can only be
approximate (Lalande & Trani `FT`). The existence of several inequivalent meanings of "stable" is itself
documented: Hill (no close approach), Lagrange (no escape), Lyapunov-like (no chaos), linear or spectral
stability of a periodic orbit (Hayashi et al. 2023 `FT`; Petit et al. `FT`).

---

## Corrections to the brief

1. **Hu, Long & Sun 2014, Arch. Ration. Mech. Anal. 213**: the title is "Linear Stability of Elliptic
   Lagrangian Solutions of the Planar Three-Body Problem via Index Theory" (pp. 993–1045), not "Morse index
   and stability of elliptic Lagrangian solutions in the planar three-body problem".
2. **Hu & Sun 2010, Adv. Math. 223**: the full title is "Morse index and stability of elliptic Lagrangian
   solutions in the planar three-body problem" (pp. 98–119). The brief's shorter title omitted the last
   phrase.
3. **Hayashi, Trani & Suto**: two papers with different titles. 2022: "Dynamical Disruption Timescales and
   Chaotic Behavior of Hierarchical Triple Systems", ApJ 939, 81. 2023: "Lagrange versus Lyapunov Stability
   of Hierarchical Triple Systems: Dependence on the Mutual Inclination between Inner and Outer Orbits", ApJ
   943, 58.
4. **Vynatheya 2023 follow-up**: authors are Vynatheya, Mardling, Hamers (no Bellinger); title "Quadruple-star
   systems are not always nested triples: a machine learning approach to dynamical stability", MNRAS 525(2),
   2388–2398.
5. **Mardling & Aarseth 2001**: the abstract of "Tidal interactions in star cluster simulations" does not
   mention the triple-stability criterion; it mentions only "stable hierarchical systems". The formula is
   known to me only through later papers that quote it. Hayashi et al. and Vynatheya et al. also cite
   Mardling & Aarseth 1999.
6. **Mardling & Aarseth stability definition**: per Hayashi et al. 2023 it is a divergence-of-nearby-orbits
   test at 100 outer periods, so it is a chaos criterion and not an escape criterion.
7. **Golubev**: 1967 is "Regions where motion is impossible in the three-body problem" (Sov. Phys. Dokl. 12,
   529–531); 1968 is "Hill stability in the unrestricted three-body problem" (Sov. Phys. Dokl. 13, 373–375).
8. **Zare**: 1976 is "The effects of integrals on the totality of solutions of dynamical systems" (Celest.
   Mech. 14, 73–83); 1977 is "Bifurcation points in the planar problem of three bodies" (Celest. Mech. 16,
   35–38). The c²H statement is in the 1977 abstract and both are planar.
9. **Hill criterion wording**: the theorem needs negative energy and a condition on the initial region. It is
   not a statement about the integrals alone.
10. **Kapela & Simó 2007**: the proved statement is linear stability "restricted to the plane and zero
    angular momentum motions".
11. **Herman 1998**: the section title is "The oldest open question in dynamical systems" (question, not
    problem). The question is about the non-wandering set being nowhere dense; "bounded orbits are nowhere
    dense" is the stated consequence.
12. **Tamayo et al. 2020 (SPOCK)**: applies to compact systems of three or more planets, not to the
    three-body problem.
13. **Euler solutions**: the mass parameter β in Zhou & Long ranges over [0, 7] and is not the Lagrange β.
14. **Hu, Ou & Wang**: Crossref gives issue 216(1) with issued year 2014; the brief's year is consistent with
    that record.

## Not verified

- Content of Golubev 1967 and 1968, Marchal's 1990 book, Valtonen & Karttunen 2006, Mardling 2008, Mardling &
  Aarseth 1999, Chirikov 1979, Meyer & Schmidt 1986 and 2005: records only.
- The Eggleton–Kiseleva Y_crit expression (not transcribed) and the original text of the Mardling–Aarseth
  formula (quoted second-hand).
- Roberts 2002 (JDE 182): no abstract obtainable; its content is recorded second-hand from Hu–Long–Sun.
- Abstracts of Laskar 1990 (Icarus) and Laskar 1993 (Physica D): not obtainable; records only.
- The precise theorem statements of Hu & Sun 2009 (CMP 290) beyond the abstract.
- The numerical width of the mass interval in which the figure-eight is stable (Galán et al.; Simó).
- Nonlinear (Lyapunov) stability of the Lagrange equilateral solutions in the general three-body problem: no
  source found in this pass.
- That elliptic Euler orbits are "linearly unstable" in those words: inferred by me from the normal forms in
  Zhou & Long, Theorem 1.5.
- Whether Boyd & McMillan 1993 or Hut & Bahcall 1983 describe basin boundaries as fractal: not in their
  abstracts.
- Mass-ratio thresholds and explicit time bounds in Niederman 1996.
- SPOCK's numerical true-positive and false-positive rates.
- Journal publication details of the two Portaluri–Wu–Yang preprints.
- Wisdom 1980 and Hut & Bahcall 1983 page ranges come from OpenAlex; Crossref gives only the first page.
