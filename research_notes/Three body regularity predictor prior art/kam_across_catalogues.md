# Prior art, angle 1 of 3: KAM / normal-form / Nekhoroshev tests computed orbit-by-orbit across a catalogue

Search date: 24 Dec 2026. Question: has anyone already used a resonance / KAM-type test "S" as a
**predictor across a whole catalogue of three-body orbits (or real objects), tested on unseen cases**?

Evidence tags: **FT** = I read the full text (PDF/HTML) myself; **FT-sum** = full text read through a
page-summarising fetch tool (numbers are the tool's reading of the page, not my own quote); **ABS** =
abstract read verbatim from a primary record (arXiv, publisher page, mp_arc, OpenAlex copy of the
publisher abstract); **REC** = bibliographic record only (Crossref / publisher metadata), contents not read;
**UNVERIFIED** = not confirmed against any primary record.

Classification: **(A)** resonance/KAM-type test computed per orbit across many orbits AND checked
against independent outcomes; **(B)** related (per-orbit rigorous or semi-analytic stability on several
objects but no predictive test, or a different problem class); **(C)** searched, nothing found.

## Short answer

- No (A) was found for the general three-body problem. Nobody was found who computes a graded
  resonance test per orbit over a catalogue and then scores it against independent outcomes on held-out
  orbits.
- The "compute a KAM test per orbit over a whole catalogue, with rigorous error bounds" half of the claim
  **is already done**, two days before this search: Chen, Chen, Liang & Yuille, arXiv:2612.37210
  (22 Dec 2026), 154 spatial orbits. Their test is binary (no resonance up to order 4, twist determinant
  non-zero), it passed on every orbit it was run on (154 of 154), and it was not compared with long
  integrations. So it is a certification, not a tested predictor.
- In the restricted problem (Jupiter Trojans) the per-object normal-form test over a catalogue is 20–30
  years old (4 of 98, 1 of 98, 23 of 34, 36 of 102 objects pass). These are one-sided sufficient
  conditions and none was scored against independent outcomes object by object.

## Lead 1. Trojan asteroids (restricted three-body problem)

All of these are class **(B)**: different problem class (restricted problem near L4/L5), one-sided
"provably stable for the age of the universe / Solar system" tests, no predictive scoring.

| Work | Record | Objects tested | What was computed | Passed | Checked against integrations? |
|---|---|---|---|---|---|
| Giorgilli & Skokos, "On the stability of the Trojan asteroids", Astron. Astrophys. 317, 254–261 (1997). No DOI. | **FT** (ADS scan, text layer) | Known L4 Trojans from "the 1994 catalog", epoch 14 Dec 1994; 98 objects according to the 2001 follow-up, which says it uses "exactly the same asteroids" | Planar circular RTBP; Birkhoff normal form (order 34 per the follow-up); Nekhoroshev-type radius of effective stability for the age of the universe, per asteroid | "four asteroids fall inside the estimated stability region"; worst case too small by a factor 30; "for most asteroids an improvement of our estimates by a factor 10 would ensure stability" | No per-object test seen (text searched by keyword, not read line by line) |
| Skokos & Dokoumetzidis, "Effective stability of the Trojan asteroids", Astron. Astrophys. 367(2), 729–736 (2001). DOI 10.1051/0004-6361:20000456; arXiv:astro-ph/0012225 | **FT** (ar5iv) | 98 real asteroids near L4, same catalogue | Spatial circular RTBP, normal form to order 29; planar to order 49 | Spatial: 1 of 98 (worst case off by a factor 34). Planar: 4 of 98 | No |
| Efthymiopoulos & Sándor, "Optimized Nekhoroshev stability estimates for the Trojan asteroids with a symplectic mapping model of co-orbital motion", MNRAS 364(1), 253–271 (2005). DOI 10.1111/j.1365-2966.2005.09572.x | **ABS** for the percentages; **FT-sum** for the counts | 667 numbered Trojans from AstDyS; the test applies to the 102 with proper inclination ≤ 5° | Hadjidemetriou mapping of the planar circular RTBP; Birkhoff normal form for symplectic maps (orders scanned up to r = 60), "iterated remainder" optimisation; stability time 10^10 yr | About 35 % non-resonant normal form (36 of 102), 48 % with a resonant normal form (49 of 102, described as non-rigorous) | Only qualitative: "rough agreement" with the Lyapunov-time classification of Tsiganis et al. 2005; a detailed comparison is said to be "in progress" |
| Gabern, Jorba & Locatelli, "On the construction of the Kolmogorov normal form for the Trojan asteroids", Nonlinearity 18(4), 1705–1734 (2005). DOI 10.1088/0951-7715/18/4/017; mp_arc 04-343 | **ABS** (mp_arc and IOP) | "the first 34 Trojan asteroids of the IAU Asteroid Catalog" | Planar RTBP; numerical frequencies of each asteroid, then the Kolmogorov normal form of the corresponding torus; computer-assisted existence proof of nearby tori for a high-order expansion of the Hamiltonian | Normal form "worked successfully for 23 of them"; the computer-assisted proof was "successfully applied to three Trojan asteroids" | Not stated in the abstract. A failure here means the algorithm did not converge, not that the orbit is unstable |
| Lhotka, Efthymiopoulos & Dvorak, "Nekhoroshev stability at L4 or L5 in the elliptic-restricted three-body problem – application to Trojan asteroids", MNRAS 384(3), 1165–1177 (2008). DOI 10.1111/j.1365-2966.2007.12794.x | **ABS** | Not given in the abstract | Planar elliptic RTBP mapping, Birkhoff normal form for 4D symplectic maps, approximate integrals expressed in proper elements | A stability domain for small proper libration and proper eccentricity < 0.01; "For most asteroids outside this domain macroscopic chaotic diffusion cannot be ruled out" | Not stated in the abstract |
| Robutel & Gabern, "The resonant structure of Jupiter's Trojan asteroids – I. Long-term stability and diffusion", MNRAS 372(4), 1463–1482 (2006). DOI 10.1111/j.1365-2966.2006.11008.x | **REC** + **FT-sum** (first half of the page only) | 70,000 synthetic initial conditions; real Trojans placed on the map (34 listed near one resonance family) | Purely numerical: frequency map analysis in a Sun–Jupiter–Saturn model, diffusion index from two 5 Myr windows, resonance families identified | Not a pass/fail test | Yes in the sense that the indicator itself comes from 10 Myr integrations and is compared with 1 Gyr runs. No analytic normal form per object |

Reading of this lead: the idea "compute a normal-form stability certificate for every object in a
catalogue" is established in the restricted problem. What it gives is a one-sided guarantee that covers a
minority of the catalogue (1 % to 48 %), and the objects that fail are "not proved", not "predicted
unstable". The only work with a two-sided, graded indicator compared with long integrations is Robutel &
Gabern, and that indicator is numerical frequency drift, not a small-divisor series.

Follow-up found in the same search: Robutel & Bodossian, "The resonant structure of Jupiter's Trojan
asteroids – II. What happens for different configurations of the planetary system", MNRAS 399(1), 69–87
(2009), DOI 10.1111/j.1365-2966.2009.15280.x, arXiv:0809.3526 (**ABS**): uses the planets' fundamental
frequencies "to predict and localize" resonance crossings in the swarms during migration. Class (B).

## Lead 2. KAM for specific asteroids, the Sun–Jupiter–Saturn system, and exoplanet systems

All class **(B)**: one object or a handful, restricted or secular planetary models, used as a proof or as
a constraint, never scored as a predictor.

- Celletti & Chierchia, "On the Stability of Realistic Three-Body Problems", Commun. Math. Phys. 186(2),
  413–449 (1997), DOI 10.1007/s002200050115. **ABS**: Sun–Jupiter–Ceres as a planar circular restricted
  problem with the Jupiter/Sun mass ratio replaced by a parameter; computer-assisted proof of stable
  quasi-periodic motions with frequencies close to the observed ones. One object. (The parameter range is a
  formula that did not render in the record I read; not transcribed.)
- Celletti & Chierchia, "KAM Stability for a three-body problem of the Solar system", Z. angew. Math.
  Phys. 57(1), 33–41 (2005 online), DOI 10.1007/s00033-005-0002-0. **ABS**: Sun–Jupiter + asteroid
  12 Victoria; iso-energetic KAM method. One object. The abstract calls itself a concise presentation of
  the Memoir below.
- Celletti & Chierchia, "KAM stability and celestial mechanics", Mem. Amer. Math. Soc. 187 (878) (2007),
  DOI 10.1090/memo/0878. **REC** (AMS page blocked automated access).
- Celletti & Ferrara, "An application of the Nekhoroshev theorem to the restricted three-body problem",
  Celest. Mech. Dyn. Astron. 64(3), 261–272 (1996), DOI 10.1007/bf00728351. **REC**; described by Skokos
  & Dokoumetzidis as a study of the orbit of Ceres.
- "Renea" (named in the brief): no record found in anything checked here. **UNVERIFIED**.
- Locatelli & Giorgilli, "Invariant Tori in the Secular Motions of the Three-body Planetary Systems",
  Celest. Mech. Dyn. Astron. 78, 47–74 (2000), DOI 10.1023/a:1011139523256. **ABS**: averaged
  Sun–Jupiter–Saturn dynamics, "we can prove the perpetual stability of the orbit", interval arithmetic.
  One system.
- Locatelli & Giorgilli, "Invariant tori in the Sun–Jupiter–Saturn system", Discrete Contin. Dyn. Syst. B
  7(2), 377–398 (2007), DOI 10.3934/dcdsb.2007.7.377. **ABS**: Kolmogorov normal form near the actual
  orbit; "If not a rigorous proof, we consider our calculation as a strong indication". One system.
- Volpi, Locatelli & Sansottera, "A reverse KAM method to estimate unknown mutual inclinations in
  exoplanetary systems", Celest. Mech. Dyn. Astron. 130(5), art. 36 (2018), DOI
  10.1007/s10569-018-9829-5, arXiv:1712.07390. **ABS**: two most massive planets of each system; the
  convergence radius of the Kolmogorov normal form is used to bound the mutual inclinations compatible
  with KAM stability. Three systems: HD 141399, HD 143761, HD 40307. KAM is used here as a prescription
  that constrains unknown parameters. It is not tested against an independent outcome.
- Caracciolo, Locatelli, Sansottera & Volpi, "Librational KAM tori in the secular dynamics of the
  υ Andromedæ planetary system", MNRAS 510(2), 2147–2166 (Crossref date 2021; arXiv:2108.11834), DOI
  10.1093/mnras/stab3514. **ABS**: one system; computer-assisted proof of convergence; "we can also
  extract a numerical indicator of robustness for the constructed invariant KAM tori", used to rank
  candidate inclinations. This robustness indicator is the nearest thing in this group to a graded score,
  but it is applied to one system and not validated against outcomes.
- Caracciolo, Locatelli, Sansottera & Volpi, "3D Orbital Architecture of Exoplanetary Systems:
  KAM-Stability Analysis", Regul. Chaotic Dyn. 29(4), 565–582 (2024), DOI 10.1134/s1560354724040038.
  **ABS**: "several single star two-planet nonresonant extrasolar systems", parameter scan over both
  inclinations. The number of systems is **UNVERIFIED** (not in the abstract; the page text names HD 4732
  as the case studied in depth and distinguishes "successful cases" from configurations where the
  algorithm has not yet worked).
- Danesi, Locatelli & Sansottera, "Existence proof of librational invariant tori in an averaged model of
  HD60532 planetary system", Celest. Mech. Dyn. Astron. 135(3), art. 24 (2023), DOI
  10.1007/s10569-023-10132-9. **ABS**: one system in a 3:1 mean-motion resonance, computer-assisted.
- Crespo, Palacián, Turner & Yanguas, "The orbital architecture of 14 Herculis system as a KAM-stable
  three-body configuration", arXiv:2611.23033 (17 Nov 2026). **ABS**: analytical (averaging, reduction,
  KAM) for one system. New lead from this search.

Adjacent, asteroid belt (not in the brief): Guzzo, Knežević & Milani, "Probing the Nekhoroshev Stability
of Asteroids", Celest. Mech. Dyn. Astron. 83, 121–140 (2002), DOI 10.1023/a:1020182715182 (**ABS**):
applies the spectral formulation of the Nekhoroshev theorem to real main-belt asteroids and reports that
it "allows us to clearly discriminate between different dynamical regimes" (Nekhoroshev, KAM, unstable
chaotic). This is a numerical per-object regime classifier in a many-body setting; class (B).
Morbidelli & Guzzo, "The Nekhoroshev theorem and the asteroid belt dynamical system", Celest. Mech. Dyn.
Astron. 65, 107–136 (Crossref 1997; Springer metadata 1996/03), DOI 10.1007/bf00048442 (**ABS**).
Pavlović & Guzzo, "Fulfillment of the conditions for the application of the Nekhoroshev theorem to the
Koronis and Veritas asteroid families", MNRAS 384(4), 1575–1582 (2008), DOI
10.1111/j.1365-2966.2007.12813.x (**REC**).

## Lead 3. Chen, Chen, Liang & Yuille, arXiv:2612.37210 (read in full)

Record (**FT**, PDF v1): Yixiong Chen, Yixian Chen, Kangkai Liang, Alan Yuille, "Linear and KAM stability
of spatial three-body orbits, and their continuation to unequal masses", arXiv:2612.37210 [math.DS],
submitted 22 Dec 2026, "Comments welcome". Not peer reviewed.

What the test is (their Lemma 1, derived from Shang's KAM theorem for symplectic maps). For the
six-dimensional reduced return map at the periodic orbit:
- (a) six simple multipliers e^{±2πiω_j}, j = 1, 2, 3, on the unit circle (this is linear stability);
- (b) k·ω ∉ Z for every integer vector k with 0 < |k|_1 ≤ 4 (no resonance up to order four; they describe
  128 conditions);
- (c) the 3×3 twist matrix of the Birkhoff normal form, obtained from the validated cubic jet of the
  return map, is non-singular.
Conclusion when it passes: the orbit is accumulated by invariant three-tori with Diophantine frequencies
whose union has positive measure and density one at the orbit, on the energy and angular-momentum level.

Coverage and outcome:
- The KAM test is run on the 154 linearly stable orbits only: 4 rotating figure eights, 42 of their own
  discoveries, 108 from the Li–Liao table. It is not run on all 185 Li–Liao rows.
- Of the 185 Li–Liao equal-mass rows flagged linearly stable, existence is certified for all 185; 110 are
  confirmed linearly stable (108 inequivalent orbits) and 75 are proved linearly unstable, some with
  |λ| − 1 as small as 2 × 10^-54.
- KAM result: 154 of 154 pass. Reported margins over the whole set: Δ4 > 5.29 × 10^-28 (smallest at
  Li–Liao row 560) and |det τ| > 1.30 × 10^-3 (smallest at row 4).
- So in this sample the KAM step separates nothing. All the discrimination happens at the linear step.
- They state the limits themselves: "The lemma is a sufficient criterion. A failed enclosure of a small
  divisor or a twist determinant gives no evidence by itself of nonlinear instability"; the conclusion
  "allows exceptional trajectories and does not imply Lyapunov stability"; the linear growth time "does not
  predict when a finite perturbation will lead to escape". Explicit radii of the tori and a lower bound on
  the measure are listed as open.

Comparison with long-time integration: none for the KAM claim. The only numerical comparisons are
floating-point continuation in the masses and multiplier checks at 284 test points.

Earlier work they cite for KAM on periodic orbits of the full problem: Kapela & Simó 2017 (three planar
orbits); Hristov, Hristova & Tanikawa 2026 ("further planar candidates"); Bešević, "A local KAM criterion
for orbit n49", Zenodo preprint, 12 Dec 2026, DOI 10.5281/zenodo.25115797 (**ABS**: conditional
criterion for one spatial candidate, non-resonance tests through order 25 and a twist determinant at 512
vertices, numerical enclosures taken as inputs, not peer reviewed). They cite no earlier catalogue-scale
KAM work. Their own literature search (through 18 Dec 2026: arXiv, Crossref, zbMATH, Zenodo, GitHub) leads
them to claim "the first unconditional computer-assisted proofs of KAM stability for genuinely spatial
periodic orbits of the equal-mass problem".

Provenance notes a reader should know: the paper states that GPT-6.3 Astra developed the certification
programs and the KAM calculation, with independent recomputation of frequencies and twist matrices for 48
orbits by Claude Opus 5.5; certificates and code "will be made publicly available with the final
submission". Independent replication is therefore not yet possible from public material.

Classification: **(B), and the closest prior art**. It does the "per orbit, across a catalogue, from
finite data with guaranteed error bounds" part. It does not do the "predictor tested against independent
outcomes" part, and its criterion has no grading by resonance strength versus distance beyond the fixed
order-4 cut-off.

arXiv searches for other catalogue-scale efforts returned only this paper, Hristov et al., and the
single-system work listed under Lead 2 (see "Queries logged").

## Lead 4. Simó and collaborators; normal forms and twist for many periodic orbits of the general problem

- Kapela & Simó, "Rigorous KAM results around arbitrary periodic orbits for Hamiltonian systems",
  Nonlinearity 30(3), 965–986 (2017), DOI 10.1088/1361-6544/aa4ff3, arXiv:1105.3235. **FT** (arXiv).
  Rigorous Birkhoff normal form to order 3 and twist (torsion) condition for three orbits: the figure
  eight and rotating eights at two selected angular momenta, M1 = 0.0048828125 and M2 = 0.1484375, chosen
  "far enough from resonances". For the rest of the family they give only this: "A non-rigorous exploration
  of orbits close to the rotating eights for |M| < Mpd gives evidence that for most of them the numerical
  simulation suggests the existence of tori, but for some resonances they seem to be destroyed."
  That sentence is a small, qualitative resonance-versus-simulation comparison along one family.
  Class (B).
- Simó, "Dynamical properties of the figure eight solution of the three-body problem", Contemp. Math.
  292, 209–228 (2002), DOI 10.1090/conm/292/04926. **REC** + **ABS** (author's preprint abstract, file
  truncated): stability of the eight is "the key property"; hundreds of other choreographies found, and
  the eight "is the only one found to be stable". Kapela & Simó say the numerical evidence in this paper
  "suggested that non only the orbit was linearly stable but also KAM theorem applies around it". Whether
  it tabulates twist coefficients for orbits other than the eight is **UNVERIFIED** (full text not
  obtained).
- Hristov, Hristova & Tanikawa, "An extensive search for stable periodic orbits of the equal-mass zero
  angular momentum three-body problem", New Astronomy 125, 102528 (2026), DOI
  10.1016/j.newast.2026.102528, arXiv:2510.22802. **FT** (arXiv v1). 971 verified initial conditions
  (685 distinct solutions) of linearly stable planar orbits. For all of them: (i) the order-4
  non-resonance condition is checked from stability angles known to 40 digits, "All i.c.s satisfy it";
  (ii) a 64-bit simulation to scale-invariant time t* = 10^6, "none of the solutions found diverge".
  "Checking of the twist condition remains for future work." Class (B), close to (A) in form: a resonance
  check and an independent long integration on every orbit of a 971-orbit catalogue. It is not a
  predictive test, because both checks are positive on every orbit and the orbits were selected for
  linear stability first.
- Dmitrašinović, Hudomal, Shibayama & Sugita, "Linear stability of periodic three-body orbits with zero
  angular momentum and topological dependence of Kepler's third law: a numerical test", J. Phys. A 51(31),
  315101 (2018), DOI 10.1088/1751-8121/aaca41, arXiv:1705.03728. **ABS**: several hundred planar orbits,
  21 linearly stable. Linear only; no KAM or twist. Class (B).
- Li & Liao, 3D catalogue, arXiv:2508.08568 (**ABS**; arXiv title "Discovery of 10,059 new
  three-dimensional periodic orbits of general three-body problem"): 10,059 orbits, 1,996 linearly
  stable. Linear only. The journal details given by Chen et al. (Sci. China Phys. Mech. Astron. 69(11),
  119515, 2026, DOI 10.1007/s11433-026-3056-8) are **UNVERIFIED** by me.
- Li, Li & Liao, "One family of 13315 stable periodic orbits of non-hierarchical unequal-mass triple
  systems", Sci. China Phys. Mech. Astron. 64(1), 219511 (Crossref date 2020), DOI
  10.1007/s11433-020-1624-7, arXiv:2007.10184. **ABS**: "stable" orbits across a mass range; the abstract
  does not say how stability was judged. No KAM or twist.
- Roberts 2007 (Ergodic Theory Dynam. Systems 27(6), 1947–1963) and Kapela & Simó 2007 (Nonlinearity
  20(5), 1241–1255) on linear stability of the eight: details taken from Chen et al.'s reference list
  only, **UNVERIFIED** by me. Hu & Sun: not checked.

No work was found that computes twist coefficients or Birkhoff normal forms for many periodic orbits of
the general three-body problem before Chen et al. (Dec 2026).

## Lead 5. Computer-assisted KAM at scale

- Figueras, Haro & Luque, "Rigorous Computer-Assisted Application of KAM Theory: A Modern Approach",
  Found. Comput. Math. 17(5), 1123–1193 (2017), DOI 10.1007/s10208-016-9339-3. **ABS**: a posteriori KAM
  verification with FFT; examples are the standard map (up to ε = 0.9716), the non-twist standard map and
  the Froeschlé map. No celestial-mechanics catalogue. Class (B), method only.
- Haro, Canadell, Figueras, Luque & Mondelo, "The Parameterization Method for Invariant Manifolds",
  Applied Mathematical Sciences, Springer (2016), DOI 10.1007/978-3-319-29662-3. **REC**.
- Kumar, Anderson & de la Llave: "Rapid and accurate methods for computing whiskered tori and their
  manifolds in periodically perturbed planar circular restricted 3-body problems", Celest. Mech. Dyn.
  Astron. 134(1), art. 3 (2022), DOI 10.1007/s10569-021-10057-1; "High-order resonant orbit manifold
  expansions for mission design in the planar circular restricted 3-body problem", Commun. Nonlinear Sci.
  Numer. Simul. 97, 105691 (2021); "Transfers between Jupiter–Ganymede and Jupiter–Europa resonant tori
  in a concentric circular restricted 4-body model", Acta Astronautica 211, 76–87 (2023); SIAM J. Appl.
  Dyn. Syst. 24(1), 219–258 (2025). All **REC**. By their titles these concern whiskered (unstable) tori
  and connections for mission design in restricted models, not a stability predictor over a catalogue.
  Contents not read.

Result for this lead: **(C)** for "catalogue application with predictions tested". Nothing found.

## Closest prior art

For the general three-body problem with non-hierarchical periodic-orbit catalogues:

1. **Chen, Chen, Liang & Yuille, arXiv:2612.37210 (22 Dec 2026, preprint).** Rigorous order-4
   non-resonance plus non-zero twist determinant, computed per orbit for 154 spatial equal-mass orbits
   (108 from the Li–Liao catalogue). 154 of 154 pass. No comparison with long integrations, no failing
   cases, no held-out set.
2. **Hristov, Hristova & Tanikawa, New Astronomy 125, 102528 (2026).** Order-4 non-resonance checked and
   t* = 10^6 integration run for all 971 planar linearly stable initial conditions. All pass both. Twist
   not computed.
3. **Kapela & Simó, Nonlinearity 30, 965 (2017).** Rigorous KAM for three planar orbits, and a one-sentence
   non-rigorous remark that along the rotating-eight family tori seem to be destroyed at some resonances.

What these leave open, stated as narrowly as the evidence allows:
- A **graded** test (resonance distance weighed against resonance strength, to arbitrary order) rather
  than a fixed order-4 pass/fail was not found for general three-body periodic orbits.
- A test with **both outcomes present** was not found. In items 1 and 2 every orbit that reaches the
  resonance/KAM step passes it, because the sample is pre-filtered by linear stability. A predictor cannot
  be scored on a sample with one outcome.
- A **comparison with independent outcomes on unseen orbits** was not found in this angle.
- Explicit sizes (torus radii, measure of the regular set) are named as open by Chen et al.

Two cautions for the hypothesis as worded:
- A periodic orbit is itself regular forever. What a KAM-type test certifies is the neighbourhood, and in
  the spatial problem (three reduced degrees of freedom) Chen et al. are explicit that positive-measure
  tori do not give Lyapunov stability. "Regular forever" needs to be defined as a statement about a set of
  nearby initial conditions, with a stated measure, for the claim to be testable.
- The Trojan literature shows what happens when such a test is one-sided: it certifies a minority (1 of 98
  up to 49 of 102) and says nothing about the rest. A two-sided S needs a failure criterion that is
  evidence of instability, which none of the works above supply.

Outside this angle but relevant to the wording "predictor tested on unseen cases": Crossref records exist
for resonance-overlap and machine-learning stability predictors in planetary systems, for example Hadden
& Lithwick, "A Criterion for the Onset of Chaos in Systems of Two Eccentric Planets", Astron. J. 156(3),
95 (2018), DOI 10.3847/1538-3881/aad32c; Tamayo et al., "Predicting the long-term stability of compact
multiplanet systems", PNAS 117(31), 18194–18205 (2020); Tamayo, Murray, Tremaine & Winn, "A Criterion for
the Onset of Chaos in Compact, Eccentric Multiplanet Systems", Astron. J. 162(5), 220 (2021), DOI
10.3847/1538-3881/ac1c6a; Rath, Hadden & Lithwick, "The Criterion for Chaos in Three-planet Systems",
Astrophys. J. 932(1), 61 (2022), DOI 10.3847/1538-4357/ac5f57. All **REC** only here; I did not read them.
They belong to the other search angles (see `resonance_predictors.md` in this folder, written by another
search) and are the likeliest place for a true class (A) result, in a different problem class.

## Queries logged

arXiv listing search (arxiv.org/search, all fields), 24 Dec 2026. Hit counts as returned:

| Query | Hits | Relevant |
|---|---|---|
| "KAM stability" "periodic orbits" "three-body" catalog | 1 | 2612.37210 |
| "KAM stability" "three-body" "periodic orbits" | 1 | 2612.37210 |
| "twist coefficient" "three-body" "periodic orbits" | 0 | |
| "Birkhoff normal form" choreographies | 0 | |
| "nonlinear stability" "figure-eight" three-body | 0 | |
| "KAM" "figure-eight" satellites three-body | 0 | |
| "Nekhoroshev" "periodic orbits" "three-body" catalogue | 0 | |
| "twist" "elliptic periodic orbits" "three-body" computer-assisted | 0 | |
| KAM stability three-body periodic orbits | 5 | 2612.37210; 2611.23033; 2510.22802; (2501.13089 three fixed centres; 1109.2892 Kirkwood gaps, both off-topic) |
| KAM stable periodic orbits three-body catalogue | 1 | 2612.37210 |
| twist coefficient three-body periodic orbit | 0 | |
| Birkhoff normal form choreography three-body | 0 | |
| nonlinear stability figure-eight three-body | 2 | 2612.37210; 2203.02793 (figure-eight satellites, numerical) |
| three-body periodic orbits stability long-term numerical integration linearly stable catalogue | 0 | |
| Nekhoroshev stability periodic orbit three-body | 1 | 1109.2892 (off-topic) |
| frequency map analysis three-body periodic orbits equal mass | 0 | |
| rigorous KAM periodic orbits | 8 | 2612.37210; 1105.3235; 2108.11834; rest dissipative spin-orbit |
| twist condition three-body periodic orbits | 1 | math/0304103 (Berti, Biasco & Valdinoci, periodic orbits near elliptic tori; off-topic) |
| KAM tori periodic orbit three-body computer-assisted proof equal masses | 0 | |
| Birkhoff normal form periodic orbit general three-body problem stability | 0 | |
| Nekhoroshev estimates catalogue asteroids normal form stability time real objects | 0 | |
| KAM stability exoplanetary systems normal form several systems | 0 | |
| effective stability normal form elliptic periodic orbit three-body problem torsion | 0 | |
| small divisors predictor stability three-body periodic orbits | 0 | |
| "reverse KAM method" | 1 | 1712.07390 |
| "The resonant structure of Jupiter's Trojan asteroids" | 1 | 0809.3526 (paper II) |

The arXiv listing search requires every term to match, so the zero counts are weak evidence. Several known
papers (Figueras–Haro–Luque, Kumar–Anderson–de la Llave, Caracciolo et al. 2024) also returned 0 by
author-plus-title query.

Crossref bibliographic queries (api.crossref.org/works?query.bibliographic=...): one per paper named in
Leads 1–5 (27 queries, each resolved to the record cited above), plus two keyword queries:
- "KAM stability periodic orbits three-body problem catalogue twist condition verified numerically many
  orbits": 95,270 loose matches; top four irrelevant to KAM (one 2026 Research Square posting by Kandel on
  post-Newtonian stability of non-hierarchical periodic orbits, not read).
- "twist coefficients Birkhoff normal form periodic orbits equal-mass three-body problem figure-eight
  satellites nonlinear stability": 14,667 loose matches; top four are billiards, asymmetric oscillations
  and two 2026 Research Square postings by Kandel on continuation of periodic orbits (not read).

Web search (general engine), five queries. Two were used only to locate primary copies (Giorgilli &
Skokos 1997; Gabern, Jorba & Locatelli 2005). Three were topical: catalogue-scale KAM/twist checks on
hundreds of three-body orbits; Simó 2002 twist/normal form; 2025–2026 catalogue KAM with Birkhoff normal
form. The topical ones returned only Hristov et al., Kapela & Simó, Dmitrašinović et al. and the Li–Liao
catalogues. No additional catalogue-scale KAM work.

Other sources: arXiv API, OpenAlex and Semantic Scholar returned HTTP 429 for most requests, so they
contributed only three abstracts (Efthymiopoulos & Sándor, Lhotka et al., Caracciolo et al. 2021). ADS
abstract pages need JavaScript and were not readable; the ADS scan of Giorgilli & Skokos was. zbMATH and
MathSciNet were not searched.

## Not verified

- Giorgilli & Skokos 1997: the number 98 comes from the 2001 follow-up, not counted in the 1997 table. The
  normal-form order 34 likewise. The 1997 text was keyword-searched, not read line by line.
- Efthymiopoulos & Sándor 2005: the counts 667, 102, 29/36/49 and r = 60 were read through a summarising
  fetch of the publisher page, not quoted by me. The percentages 35 % and 48 % are from the abstract.
- Lhotka et al. 2008: number of real asteroids tested and any comparison with integrations (abstract
  only). The libration bound in the abstract lost its degree sign in the copy read.
- Robutel & Gabern 2006: only the first half of the page was read, through the summarising tool; the
  size of the real-asteroid sample was not found.
- Gabern, Jorba & Locatelli 2005: which 11 asteroids failed and why; any comparison with integrations
  (abstract only).
- Celletti & Chierchia 2007 Memoir: contents (record only). CMP 1997 parameter range not transcribed.
  "Renea": not found.
- Caracciolo et al. 2024: number of exoplanet systems.
- Simó 2002: full text not obtained; whether it computes twist for orbits other than the eight.
- Li & Liao 2026 journal details, Roberts 2007 and Kapela & Simó 2007: taken from Chen et al.'s reference
  list only.
- Hu & Sun (index theory for the figure eight): not checked.
- Kumar, Anderson & de la Llave; Haro et al. book; Pavlović & Guzzo 2008; Celletti & Ferrara 1996; the
  planetary predictor papers (Hadden & Lithwick, Tamayo et al., Rath et al.): records only.
- Chen et al. 2612.37210: read in full as a PDF, but its certificates and code are not yet public, so none
  of its numbers were reproduced. It is a two-day-old preprint with AI-performed computations.
- Hristov et al.: the arXiv v1 was read; the published New Astronomy version was not compared with it.
- Whether any thesis, conference proceeding or non-indexed report does the catalogue-scale predictive
  test: not searched.

Scratch material (downloads, helper scripts, raw query output):
`/private/tmp/claude-501/s/728465154207/scratchpad/kam_prior_art/`
