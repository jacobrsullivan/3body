# Note 12. The mathematical statement behind "regular forever" for a repeating orbit, and what the campaign's quantities have to do with it

Written 25 December 2026 for round 3 of the `rf-influence-v1` campaign by an AI research agent. Units: G = 1. **Status:
development-phase and exploratory, every line.** Not reviewed by a mathematician; nothing is rigorous; no claim of
originality (prior work is only "found" or "not found in the sources opened"). Paths are relative to
`investigations/rf-influence-v1/`. Only orbits already measured were used; no sealed stability data were read;
`RFI_UNSEAL_LOCKBOX` was never set.

**Evidence tags.** [FT] passage read in the full text today. [ABS] abstract read today. [REC] record resolved through
Crossref only: text not opened, content **UNVERIFIED**. [N03] from `notes/03_kam_normal_form_and_regularity_tests.md`
with its own tag, not reopened. [DERIVED] own derivation, unchecked. [COMPUTED] from stored files, command in section 7.

**Bottom line.** (1) The only rigorous meaning of "regular forever" here concerns a **share** of neighbours: under three
checkable conditions a positive-measure set of neighbours is quasi-periodic for all time, with a share tending to 1 as
the distance tends to 0. Not every neighbour; and in dimension 4 the orbit need not be Lyapunov stable. (2) The
conditions form a predicate R(orbit). Evaluated numerically (not certified) it is true for all 141 sampled linearly
stable orbits of the opened family, so it cannot split them into yes and no. (3) No theorem opened gives a usable size
of the region. S2 is the campaign's estimate of it; its idea was found in accelerator and Trojan-asteroid work, the
exact scalar not.

## 0. Notation (that of `src/rfi/normal_form.py`)

- **Reduced return map P:** the 4-dimensional symplectic map of one planar orbit after removing the centre of mass,
  fixing energy H and angular momentum L, and removing time shift and rotation. The orbit is a fixed point of P; a
  **neighbour** is a point near it. **rho:** its distance (`PROTOCOL.md` section 2).
- **omega = (omega_1, omega_2):** stability angles in turns, in (0, 1/2); the multipliers of P are exp(+-2 pi i
  omega_j). **sigma_j** = +-1: Krein signs. **Signed actions:** I_j = 2 pi sigma_j |z_j|^2. **Normal form** (Birkhoff,
  order 4): theta -> theta + omega + tau I, **tau** the 2 x 2 twist matrix.
- **Resonance of order |k| = |k1| + |k2|:** integers (k1, k2), not both zero, with k.omega an integer. **d_k** = k0
  minus k.omega, k0 the nearest integer. **delta4** = smallest |d_k| over 0 < |k| <= 4. **U** = T |H|.
- **Quasi-periodic:** on an invariant torus, moving as a rotation. **Density one at a point:** the share of a small ball
  around it that the set fills tends to 1. **Lyapunov stable:** every neighbour starting close enough stays close for
  all time.

## 1. The theorem for a linearly stable (elliptic) orbit with a 4-dimensional reduced return map

### 1.1 Statement

**Theorem A (KAM at an elliptic fixed point).** Let P be a real-analytic symplectic map of dimension 4 near a fixed
point x*. Assume

- (A1) the four multipliers exp(+-2 pi i omega_j) are on the unit circle and distinct (none is +1 or -1);
- (A2) k1 omega_1 + k2 omega_2 is not an integer for every integer (k1, k2) with 0 < |k1| + |k2| <= 4 (40 vectors, 20 up
  to sign; orders 1 and 2 repeat (A1));
- (A3) det tau != 0, tau from the normal form theta -> theta + omega + tau I + O(|I|^(3/2)), I -> I + O(|I|^(5/2)).

Then every neighbourhood of x* contains P-invariant Lagrangian 2-tori on which P is conjugate to a rotation by a
Diophantine vector; their union has positive measure in every neighbourhood and density one at x*.

**Where it is written.**

- Dimension 6, verbatim: Lemma 1 of Chen et al. 2026 (preprint), from Shang's theorem for exact symplectic maps [N03:
  FT]. The dimension-4 version is the derivation of notes/03 section 1.4.
- Dimension 4, used but not restated: Kapela and Simó, "the non-degeneracy KAM condition is simply that the determinant
  of the torsion ... must be different from zero", concluding "KAM stable on the level of fixed energy and angular
  momentum M = 0" [FT of arXiv:1105.3235]; they cite Arnold and Avez 1967 and Moser 1962 [not opened: UNVERIFIED].
- Flow at an equilibrium: Eliasson, Fayad and Krikorian 2013, Theorem 1.4: irrational frequency vector and
  non-degenerate Birkhoff normal form give KAM tori "of positive Lebesgue measure and density one at 0" [FT].
- **Not found in the sources opened:** one text stating Theorem A for dimension 4 with all three hypotheses and the
  density-one conclusion together.

The theorem needs (A1) to (A3) exactly; published applications certify them with interval arithmetic (section 2).

### 1.2 Which non-degeneracy condition

| Name | Condition | Applies to | Tag |
| --- | --- | --- | --- |
| Kolmogorov | derivative of the frequency map non-singular; here det tau != 0 | maps; flows in the whole phase space | [FT] Delshams and Gutiérrez, section 2 |
| Isoenergetic (Arnold) | det [[A, lambda], [lambda^T, 0]] != 0, A the Hessian of the order-4 normal form, lambda the frequencies | a flow on one energy level | [FT] same, condition (ndpfe1) |
| Rüssmann | the image of the frequency map lies in no hyperplane through the origin (det = 0 allowed if higher terms bend it) | weakest known; flows at an equilibrium | [FT] Eliasson, Fayad and Krikorian, before Theorem 1.2 |

- The campaign uses the return map on a fixed level (H, L), so its condition is **det tau != 0 for the map**. For the
  flow around the periodic orbit this is the isoenergetic condition: the map's rotation vector is the ratio of the
  transverse frequencies to the orbital frequency on the level [DERIVED; classical; not checked].

### 1.3 Relative measure as a function of the distance

- **Flow at an equilibrium** (Delshams and Gutiérrez 1996, Theorem `propK3`) [FT of the preprint source; the journal
  text not opened]. Frequencies non-resonant up to order K >= 4, isoenergetic condition: for 0 < r <= c1 r_K* the share
  of the ball B_r not on tori is at most c3 (7 r / r_K*)^((K-3)/2). Here r is a phase-space distance (actions up to r^2
  / 2), r_K* = alpha_K / (548 n c d K), alpha_K = smallest |k.lambda| over 0 < |k| <= K, and c, d bound the Taylor
  coefficients. With K = 4 the excluded share is O(r^(1/2)). The case det A != 0 is called analogous and simpler; an
  estimate of this type is credited to Pöschel 1982 [REC].
- **Diophantine frequencies** (same paper, Theorem `teoKAMpfe`) [FT]: excluded share at most c5 exp(-(1/16) (c4 gamma /
  r)^(1/(tau+1))). A frequency known to finite precision cannot be shown Diophantine; their "quasi-Diophantine" version
  holds outside a ball of about that precision.
- **Maps:** Chen et al. get an excluded share O(c) with Diophantine constant gamma = c rho^2, for rho below an
  unspecified rho_0 [N03: FT]. A rate for the 4-dimensional map case was **not found in the sources opened**.
- **Reading.** r_K* is the distance to the nearest resonance of order <= K over a bound on the nonlinear terms:
  "distance over strength", the structure of the campaign's S3, with constants far too small to use (section 3). The
  twist enters only through c1 and c3.

**What "forever" means in the theorem.** A neighbour on one of the tori stays on it under every iterate, forwards and
backwards: it is quasi-periodic for all time. This holds for a positive-measure set of neighbours whose share tends to 1
at the orbit. (On the level (H, L) the tori are 3-dimensional for the reduced flow [DERIVED, by the count of notes/03
section 2.2].) Nothing is said about one named neighbour, about the neighbours between the tori, or about displacements
out of the plane (a third frequency and a 3 x 3 twist matrix, not computed by the campaign).

### 1.4 Dimension 2 against dimension 4

- **Dimension 2 (Moser's twist theorem).** An elliptic fixed point of an area-preserving map that is not (2N+2)-resonant
  and has one of its first N twist coefficients non-zero is "nonlinearly stable": it has nested invariant neighbourhoods
  bounded by invariant circles [FT of Jin and Zhang, arXiv:2108.12098, citing Moser's book, Theorem 2.13; book not
  opened]. The circles enclose the point: Lyapunov stability. Likewise for flows with 2 degrees of freedom under the
  isoenergetic condition: "the two-dimensional tori disconnect each three-dimensional energy level" [FT, Bounemoura et
  al., section 1.3].
- **Dimension 4.** The 2-tori have codimension 2 in the section and do not separate it; a neighbour between them may
  drift away (Arnold diffusion). "In general, KAM stability does not have direct implications on Lyapounov stability"
  [FT, same section]. Dullin and Meiss 2003: the fixed point "is a limit point of a family of invariant tori. For the
  area-preserving case, this implies that the fixed point is stable" [FT].
- **Known elliptic points that are not Lyapunov stable:** smooth ones (Douady and Le Calvez 1983, "en dimension 4";
  Douady 1988) [titles read in the reference list of Bounemoura et al.]; real entire Hamiltonians with 4 or more degrees
  of freedom and a divergent normal form (Fayad 2023) [ABS]. For an analytic 4-dimensional map with (A1) to (A3),
  neither a Lyapunov-stability theorem nor a counter-example was found in the sources opened; Arnold's conjecture of
  generic Lyapunov instability is "wide open"  [FT, Bounemoura et al., section 1.4].
- Equal Krein signs (47 of the 141 orbits [COMPUTED]) do not help: the sign-definite exception is for equilibria, where
  the energy is a Lyapunov function [FT, same, section 1.3]; on a fixed level (H, L) none is left [DERIVED].

### 1.5 Effective stability over long but finite times (Nekhoroshev-type estimates)

T(r): a time for which **every** solution starting within r stays within 2r. Analytic flow near an elliptic equilibrium
[all FT of Bounemoura, Fayad and Niederman, section 1.5; the primary papers REC]:

| Hypothesis | T(r) at least of order |
| --- | --- |
| none; non-resonant up to order K | r^-1; r^(-K+1), in a neighbourhood that "may be very small" |
| Diophantine frequency | exp((gamma / r)^(1/(tau+1))) (Giorgilli et al. 1989; Delshams and Gutiérrez 1996) |
| quadratic part of the normal form positive definite, non-resonant to order K | exp(r^(-(K-3)/(2n))) (Niederman 1998; Fassò, Guzzo and Benettin 1998; Pöschel 1999) |
| both, or generically | doubly exponential (Morbidelli and Giorgilli 1995; Bounemoura et al. 2020) |

- **Maps:** number of turns N(r) / N0 = sqrt(r / r*) exp((r* / r)^(1/kappa)), kappa about (d + 1) / 2: Bazzani, Marmi
  and Turchetti 1990 as quoted by Bazzani et al. 2019 [FT of the quoting paper; the 1990 paper REC].
- This complements Theorem A: all neighbours for a finite time, against most neighbours for all time. The constants r*,
  gamma were not found computed for any three-body periodic orbit; the definite-twist row could apply to at most 18 of
  the 141 orbits (tau definite; 123 indefinite) [COMPUTED].

## 2. What is known for the three-body problem

| Object | Statement | How established | Source and tag |
| --- | --- | --- | --- |
| Planetary problem, 1 + n bodies, small planet masses | positive-measure set of quasi-periodic motions with 3n - 1 frequencies near circular coplanar Kepler motions | theorem; stated and partly shown by Arnold, completed after Herman | Féjoz 2004 [ABS]; Arnold 1963 [REC] |
| Same, spatial, away from coplanar circular motions | positive-measure set of (3n - 2)-dimensional quasi-periodic motions | theorem (announcement) | Pinzari 2014 [ABS]; Chierchia and Pinzari 2011, Robutel 1995 [REC: UNVERIFIED] |
| Restricted circular planar problem, Sun-Jupiter-Victoria, mass ratio up to 1/1000 | 2-dimensional tori on a 3-dimensional energy level that "trap" the motion (2 degrees of freedom) | computer-assisted estimates | Celletti and Chierchia 2007 [ABS]; secular Sun-Jupiter-Saturn: Locatelli and Giorgilli 2000 [REC: UNVERIFIED] |
| Figure-eight | linearly stable; twist non-degenerate; elliptic only in a mass range a few 1e-5 wide | numerical | Simó 2002 [N03: FT] |
| Figure-eight | linearly stable in the plane at zero angular momentum; independently from the first twelfth of the orbit, with entries "estimated rigorously" | computer-assisted bounds on the monodromy matrix; symmetry reduction with rigorous numerics | Kapela and Simó 2007 [ABS]; Roberts 2007 [ABS] |
| Figure-eight and two rotating eights | (A1) to (A3) hold: "KAM stable on the level of fixed energy and angular momentum" | computer-assisted, interval arithmetic | Kapela and Simó 2017 [FT of arXiv:1105.3235] |
| 154 spatial equal-mass orbits, 5 of them choreographies | linear and KAM conditions certified; 75 catalogue entries flagged linearly stable are linearly unstable | computer-assisted; preprint of 22 December 2026 | Chen et al., arXiv:2612.37210 [ABS; N03: FT] |
| 971 planar equal-mass orbits, zero angular momentum | linearly stable, non-resonance checked, twist open: "candidates for KAM-stable orbits" | numerical, high precision | Hristov, Hristova and Tanikawa 2026 [ABS; N03: FT] |
| Lagrange point L4, restricted planar circular problem (2 degrees of freedom) | Leontovich: "stable for almost all admissible mass ratios"; exceptions cut to "only one point besides the critical mass ratios of order two and three" | theorem | Deprit and Deprit-Bartholomé 1967 [ABS]; Markeev 1969, Meyer and Schmidt 1986 [REC: UNVERIFIED] |
| Lagrange relative equilibrium, planar three-body problem | where spectrally stable, outside six resonant cases: KAM tori of relative measure tending to 1 | claimed in a preprint with no journal reference on its arXiv page | Yu, arXiv:1911.12269v4 [ABS] |

- The planetary theorems concern nearly Keplerian motions with small planet masses, not the campaign's orbits.
- **Not found in the sources opened:** a Lyapunov-stability theorem or a rigorous radius of the region of tori for any
  three-body periodic orbit (Chen et al. name explicit radii as open [N03: FT]); KAM conditions certified for planar
  choreographies other than the eights, or for unequal-mass planar catalogue orbits.

## 3. How the size of the region of tori is estimated in the literature

### 3.1 Three routes

1. **Normal-form remainder ("effective stability region", "Nekhoroshev stability domain").** Build the normal form to
   high order, bound the remainder, find the largest ball whose drift over a chosen time stays below a bound: a lower
   bound, for all neighbours, for a finite time. L4, Sun-Jupiter: earlier estimates were smaller than the region of the
   real asteroids "by a factor 300 (in the best case) to 3000"; at order 34 four known asteroids fall inside (Giorgilli
   and Skokos 1997) [FT]. From the Birkhoff normal form of a symplectic mapping: 35 per cent of catalogued Trojans
   inside, 48 per cent with a resonant normal form (Efthymiopoulos and Sándor 2005) [ABS]; likewise for "4D symplectic
   mappings" (Lhotka, Efthymiopoulos and Dvorak 2008) [ABS].
2. **Resonances in action space.**
   - Overlap of neighbouring resonances as the limit of regular motion: Chirikov 1979 [REC: UNVERIFIED; the width
     formula of notes/03 section 5.1 is from memory].
   - **Found:** Páez and Efthymiopoulos 2018: "the inner border of the secondary resonance of lowermost order ...
     provides a good estimation of the region in phase-space for which the orbits remain regular", computed with "a
     resonant normal form"; and "A non-resonant normal form ... allows to find the location of secondary resonances" [FT
     of arXiv:1712.08460]. Their term: "boundary of effective stability".
   - **Found:** Dullin and Meiss 2003 describe the normal form by the "frequency map" with twist tau, measure the
     trapped volume around the elliptic point of a 4-dimensional map, and "observe that the island size is strongly
     influenced by the low order resonances" [FT]. No formula for the size.
   - Dimension 2: islands bounded by invariant manifolds of hyperbolic periodic points (Simó and Vieiro 2009) [ABS]; for
     the figure-eight, by the manifolds of three companion orbits (Simó 2002) [N03: FT].
3. **Direct tracking ("dynamic aperture", accelerators).** "The connected volume in the phase space of initial
   conditions that are bounded for a given number of iterations" (Todesco and Giovannozzi 1996) [ABS]; its shrinking
   with the number of turns is modelled on the Nekhoroshev estimate (Bazzani et al. 2019) [FT]. Its boundary "cannot be
   reliably estimated by analytical means"; "in higher dimensions there is no natural boundary enclosing the orbits"
   (Morozov and Giovannozzi 2026) [FT]. A finite-time measurement, like rho_50.

### 3.2 Is "smallest action at which omega + tau I meets a resonance of order at most q" used, and under what name?

**Found** (the mechanism, and estimates built on it; also the Trojan work of 3.1 and notes/03 section 5.1):

- Accelerator physics calls the dependence of the frequencies on the action "detuning with amplitude" or "tune shift
  with amplitude". "How these resonances are approached is determined by detuning with amplitude ... particles may be
  brought into resonances at smaller amplitudes ... and the dynamic aperture would be reduced" (Mönig et al. 2016) [FT].
  In a frequency map "the tune is crossing the (1,4) resonance ... This seems to be the main limitation of the DA",
  beside "the linear dependence of the tune shift to the action" (Papaphilippou 2014) [FT].
- A one-frequency estimate of this kind: "We can estimate the dynamic acceptance as that value of I for which the
  instantaneous tune ... is equal to 0", where it "exactly corresponds to the resonance" (Zimmermann et al. 1998) [FT].
  There the frequency shift comes from the resonant term itself, not from a twist matrix.

**Not found in the sources opened:** the scalar S2 itself (the minimum over resonances of order at most q and over modes
of |d_k / (tau k)_j|, with the Krein-sign restriction, divided by T |H|) under any name; any such scalar used as a score
to rank orbits across a catalogue; an established name for it ("twist reach" is the campaign's own label). The search
was 13 web queries and about 30 documents by an AI agent, not a literature review.

## 4. The predicate R(orbit) and the campaign's quantities

### 4.1 Definition

R(orbit) = R1 and R2 and R3: the hypotheses of Theorem A for the reduced return map of a planar orbit.

| Part | Theorem's condition | Stored quantity that evaluates it | Numerical decision proposed for the protocol |
| --- | --- | --- | --- |
| R1 | (A1): multipliers distinct, on the unit circle | `margin` (positive exactly then, `PROTOCOL.md` section 2); verdict of `rfi.labels.label_record` | the verdict is the stored string `"stable"` (meaning linearly stable): margins agree in sign, \|margin\| > 10 x `margin_err`, closure <= 1e-6 |
| R2 | (A2): d_k != 0 for 0 < \|k\| <= 4 | `twist.delta4` = smallest \|d_k\| (also `delta4_k`, `delta_by_order[0..3]`) | `delta4` >= `res_tol` = 1e-4 turns (status not `near_resonance`) |
| R3 | (A3): det tau != 0 | `twist.det_tau`, `det_err_est`; scale-free `det_tau_hat` = det tau x U^2 | twist status `ok` and \|`det_tau`\| > 10 x `det_err_est` |

- **Three values:** true; false (name the failing part); undecided (verdict `undecided`, or twist status
  `ill_conditioned`, `not_elliptic` or `failed`). Undecided orbits are reported, not dropped.
- **S1 does not evaluate R2.** S1 = min over 0 < |k| <= 8 of |k|^2 |d_k| mixes in orders 5 to 8, which Theorem A does
  not use. S1 > 0 implies delta4 > 0 and nothing more. Use `delta4`.
- **S5 does not evaluate R3.** S5 = |smaller / larger eigenvalue of tau| is positive exactly when det tau != 0, but it
  measures conditioning. The theorem does not order orbits by det tau or by S5.
- The factor 10 in R3 allows for the internal error estimate having been up to 9.1 times too small
  (`experiments/060_twist_dev/README.md`, "Thresholds and statuses"). 1e-4 and 10 are floating-point decisions, not
  parts of the theorem. **Not certified:** double precision (a multiprecision ladder for the verdict), no interval
  arithmetic. "R is true" below means "the numerical evaluation passed".

### 4.2 Values on the opened family (development; the 417 sampled orbits only)

| Quantity, [COMPUTED] from `results/080_lockbox/liliao_large__nonhier135445/prep.jsonl` | Value |
| --- | --- |
| R true (R1, R2 and R3 each hold) / false / undecided | 141 / 245 (linearly unstable) / 31 (verdict undecided; twist status `not_elliptic`) |
| smallest margin | 6.85e-6 |
| smallest delta4 | 3.74e-4 turns, k = (3, 1), k0 = 1, orbit `0.997_1.001` |
| order of the nearest resonance among orders <= 4 | order 1: 12 orbits; 2: 54; 3: 29; 4: 46 |
| smallest \|det tau\| / `det_err_est` | 27.6, orbit `1.059_1.167` |
| \|det_tau_hat\|: smallest, median, largest | 2.17e3, 8.29e5, 1.18e11 |
| S5: smallest, median | 5.96e-4, 0.246 |
| Krein signs (-, +) / (-, -); tau indefinite / definite | 94 / 47; 123 / 18 |

**R is constant on the linearly stable sample.** All 141 have R true, while the measured outcome Y at rho = 1e-4 and
2,000 periods is 1 for 78 of them under the frozen label and for 115 with the departure condition off
(`results/084_opening1_diagnosis/q1_linearly_stable_orbits.csv`, columns `Y_primary`, `Y_departure_off`). R cannot be
the yes/no rule. `PROTOCOL.md` section 2 said as much: "on catalogue orbits O2 coincides with O1".

### 4.3 What R(orbit) = true gives by theorem, and what it does not

**Gives** (if R1 to R3 were certified): on the orbit's level (H, L), within the plane, every small neighbourhood of the
orbit holds a positive-measure set of neighbours that are quasi-periodic for all time, with a share tending to 1 as rho
tends to 0.

**Does not give:** any size, that is no rho below which the share exceeds a stated value; the share at a fixed distance
such as rho = 1e-4, or after a fixed number of periods; anything about one named neighbour or about the neighbours
between the tori; Lyapunov stability of the orbit (section 1.4); anything out of the plane or on other levels of energy
and angular momentum; a ranking of two orbits that both have R true.

**Consequence for the outcome label.** The theorem's neighbours are quasi-periodic; it puts no bound on how far a torus
swings relative to its first period. Tori are elongated where the eigenvector matrix is badly conditioned
(`twist.cond_V` from 6.3 to 1,817, median 22.1, on the 141 [COMPUTED]). A label that agrees with the theorem must count
bounded elongated motion as regular.

### 4.4 S2: the campaign's estimate of size

**Definition** (`rfi.normal_form.scores`, `resonance_action`; `experiments/060_twist_dev/README.md`, part 4). For each
of the 20 integer vectors k with 0 < |k| <= 4 (one of each pair +-k): d_k = k0 - k.omega and a = tau k. For each mode j
with a_j != 0 put I_j = d_k / a_j and keep it if sigma_j I_j >= 0. Then

    S2 = (1 / U) x smallest kept |I_j|,      U = T |H| = `twist.action_unit`.

- In words: the smallest single-mode action at which the normal-form rotation vector omega + tau I lands on a resonance
  of order at most 4; also the smallest total unsigned action on it (`resonance_action`, docstring).
- As a distance: rho_S2 = sqrt(S2 x U / (2 pi kappa_tot)), kappa_tot = mean of (|z_1|^2 + |z_2|^2) / rho^2 over the
  drawn neighbours; no number is fitted (`experiments/084_opening1_diagnosis/README.md`, line 132).
- The limiting resonance has order 1 for 12 of the 141 orbits, 2 for 20, 3 for 67 and 4 for 42 [COMPUTED].

**Relation to R.** S2 is defined only where R is true. It uses the same 20 resonances as (A2), and tends to 0 when one
of them is approached from the side on which the twist carries the frequencies towards it. It uses the twist differently
from (A3): a larger twist gives a smaller S2, while the theorem only asks for a non-singular twist. No conflict: twist
lets tori exist, and it carries the frequencies to the next resonance.

**What would have to be shown to turn S2 into a theorem.** A statement "for rho <= c rho_S2 the share of neighbours on
tori is at least 1 - eps" needs all of:

1. certified enclosures of the orbit, omega and tau (interval arithmetic, as Kapela and Simó);
2. an explicit bound on the remainder of the normal form on the ball |I| <= c S2 U, small enough for a KAM theorem with
   explicit constants (`h2_max`, `h3_max` and `tau_inv_norm_inf` are proxies, not bounds);
3. control of the next terms of the frequency map (order I^2), so that no resonance of order <= 4 is met below c S2 U:
   this needs the order-5 jet and non-resonance to order 6;
4. a bound on the total measure of the zones of resonances of order 5 and higher inside the ball; they are met at
   smaller actions than S2 U and are what section 1.3 estimates;
5. for the converse (regular motion ends near S2): existence and size of the chaotic zone of the limiting resonance. KAM
   theorems do not give absence of tori. The campaign's one check is the figure-eight, whose bounding orbits lie at 0.82
   of the predicted amplitude [N03: DERIVED].

Even then the result would concern a share of neighbours for all time, not the finite-time radius rho_50; and by section
3.1 certified radii come out far below observed ones.

## 5. What can and cannot be meant by "regular forever"

*For a reader who is not a mathematician. A repeating orbit is a three-body motion that returns exactly to its start; a
neighbour starts slightly displaced from it.*

**Theorems, once stated conditions have been checked with guaranteed error bounds**

1. *"This orbit is linearly stable in its plane."* To first order, small in-plane displacements do not grow. A finite
   calculation that can be certified; the campaign computed it without guaranteed bounds.
2. *"As close to this orbit as you like there are neighbours that keep an orderly, never exactly repeating pattern for
   all time, and the closer you look, the nearer their share comes to 100 per cent."* The theorem of section 1, and the
   only rigorous sense of the phrase. It needs three checks: linear stability, no low-order resonance, a non-zero twist.
   Certified for the figure-eight and two rotating relatives and (in a recent preprint) for 154 orbits in space; for the
   campaign's 141 sampled linearly stable orbits the checks pass numerically, without guaranteed bounds.
3. *"Every neighbour that starts within a small distance r stays within 2r for a time that grows faster than any power
   of 1/r."* Theorems of this type exist, under conditions that computer arithmetic cannot check and with constants not
   worked out for these orbits. A very long time, not all time.
4. *"This orbit is linearly unstable, so it is not Lyapunov stable: some neighbours leave it."* True. It does not say
   that no neighbour is regular.

**Measurements over a finite time**

5. *"At distance rho, this share of the neighbours tried showed no chaos, escape or near-collision for 2,000 periods."*
   What the campaign measures.
6. *"The regular region of this orbit has radius rho_50"; "the score S2 ranks that radius".* Measured for a stated
   number of periods, range of distances and label (rank correlation 0.89 on the opened family, `REPORT.md` section 3).

**Neither**

7. *"Every neighbour of this orbit is regular for all time."* Not a theorem: around these orbits the orderly motions do
   not wall in the others, and a neighbour between them may drift away, perhaps only after an extremely long time. Not
   measurable: no finite run reaches all time.
8. *"The regular region has this size for all time."* No theorem opened gives a size. S2 is an estimate.
9. *"A neighbour that looked regular for 2,000 periods is regular for all time."* Does not follow: certified linear
   instabilities exist whose growth takes trillions of periods (Chen et al., abstract).
10. *"An orbit with a larger S2 is more regular for all time"*; and any sentence above for motion out of the plane.

**The honest short form:** "linearly stable, with the conditions of the KAM theorem met numerically; at distance rho, x
per cent of sampled neighbours regular for N periods". Never "regular forever" by itself.

## 6. Sources, with how each was checked (25 December 2026)

DOIs were resolved through the Crossref API (authors, title, venue, pages match) unless a line says otherwise.

- A. Delshams, P. Gutiérrez 1996, "Estimates on invariant tori near an elliptic equilibrium point of a Hamiltonian system", J. Differential Equations 131, 277-303, doi:10.1006/jdeq.1996.0165. [FT of the preprint source, web.ma.utexas.edu/mp_arc-bin/mpa?yn=96-53]
- L. H. Eliasson, B. Fayad, R. Krikorian 2013, "KAM-tori near an analytic elliptic fixed point", Regul. Chaotic Dyn. 18, 801-831, doi:10.1134/S1560354713060154. [FT of arXiv:1401.5748v1, section 1]
- A. Bounemoura, B. Fayad, L. Niederman 2020, "Super-exponential stability for generic real-analytic elliptic equilibrium points", Adv. Math. 366, 107088, doi:10.1016/j.aim.2020.107088. [FT of arXiv:1509.00285v1, sections 1.1 to 1.5]
- B. Fayad 2023, "Lyapunov unstable elliptic equilibria", J. Amer. Math. Soc. 36, 81-106, doi:10.1090/jams/997. [ABS, arXiv:1809.09059]
- T. Kapela, C. Simó 2017, "Rigorous KAM results around arbitrary periodic orbits for Hamiltonian systems", Nonlinearity 30, 965-986, doi:10.1088/1361-6544/aa4ff3. [FT of arXiv:1105.3235v1]
- T. Kapela, C. Simó 2007, "Computer assisted proofs for nonsymmetric planar choreographies and for stability of the Eight", Nonlinearity 20, 1241-1255, doi:10.1088/0951-7715/20/5/010. [ABS, publisher page]
- G. E. Roberts 2007, "Linear stability analysis of the figure-eight orbit in the three-body problem", Ergodic Theory Dynam. Systems 27, 1947-1963, doi:10.1017/S0143385707000284. [ABS in the Crossref record]
- J. Féjoz 2004, "Démonstration du 'théorème d'Arnold' sur la stabilité du système planétaire (d'après Herman)", Ergodic Theory Dynam. Systems 24, 1521-1582, doi:10.1017/S0143385704000410. [ABS in the Crossref record]
- G. Pinzari 2014, "Global Kolmogorov tori in the planetary N-body problem. Announcement of result", arXiv:1406.4493. [ABS]
- A. Celletti, L. Chierchia 2007, "KAM stability and celestial mechanics", Mem. Amer. Math. Soc. 187 (878), doi:10.1090/memo/0878. [ABS in the OpenAlex record]
- A. Deprit, A. Deprit-Bartholomé 1967, "Stability of the triangular Lagrangian points", Astron. J. 72, 173, doi:10.1086/110213. [ABS in the OpenAlex record]
- X. Yu 2019 to 2022, "On the Stability of Lagrange Relative Equilibrium in The Planar Three-body Problem", arXiv:1911.12269v4. [ABS; preprint]
- Y. Chen, Y. Chen, K. Liang, A. Yuille 2026, "Linear and KAM stability of spatial three-body orbits, and their continuation to unequal masses", arXiv:2612.37210. [ABS today; N03: FT]
- I. Hristov, R. Hristova, K. Tanikawa 2026, "An extensive search for stable periodic orbits of the equal-mass zero angular momentum three-body problem", arXiv:2510.22802. [ABS today; N03: FT]
- A. Giorgilli, C. Skokos 1997, "On the stability of the Trojan asteroids", Astron. Astrophys. 317, 254-261. [FT, scan at the ADS, bibcode 1997A&A...317..254G; no DOI]
- C. Efthymiopoulos, Z. Sándor 2005, "Optimized Nekhoroshev stability estimates for the Trojan asteroids with a symplectic mapping model of co-orbital motion", MNRAS 364, 253-271, doi:10.1111/j.1365-2966.2005.09572.x. [ABS in the OpenAlex record]
- C. Lhotka, C. Efthymiopoulos, R. Dvorak 2008, "Nekhoroshev stability at L4 or L5 in the elliptic-restricted three-body problem", MNRAS 384, 1165-1177, doi:10.1111/j.1365-2966.2007.12794.x. [ABS in the OpenAlex record]
- R. I. Páez, C. Efthymiopoulos 2018, "Secondary resonances and the boundary of effective stability of Trojan motions", Celest. Mech. Dyn. Astron., doi:10.1007/s10569-017-9814-4 (DOI from the arXiv page). [FT of arXiv:1712.08460]
- H. R. Dullin, J. D. Meiss 2003, "Twist singularities for symplectic maps", Chaos 13, 1-16, doi:10.1063/1.1529450 (DOI read on the paper). [FT, amath.colorado.edu/faculty/jdm/papers/TwistSingularities.pdf]
- C. Simó, A. Vieiro 2009, "Resonant zones, inner and outer splittings in generic and low order resonances of area preserving maps", Nonlinearity 22, 1191-1245, doi:10.1088/0951-7715/22/5/012. [ABS in the OpenAlex record]
- X. Jin, P. Zhang 2021, "Birkhoff Normal Form and Twist Coefficients of Periodic Orbits of Billiards", arXiv:2108.12098v3. [FT, introduction]
- E. Todesco, M. Giovannozzi 1996, "Dynamic aperture estimates and phase-space distortions in nonlinear betatron motion", Phys. Rev. E 53, 4067-4076, doi:10.1103/PhysRevE.53.4067. [ABS in the OpenAlex record]
- A. Bazzani, M. Giovannozzi, E. H. Maclean, C. E. Montanari, F. F. Van der Veken, W. Van Goethem 2019, "Advances on the modeling of the time evolution of dynamic aperture of hadron circular accelerators", Phys. Rev. Accel. Beams 22, 104003, doi:10.1103/PhysRevAccelBeams.22.104003. [FT of arXiv:1909.09516]
- Y. Papaphilippou 2014, "Detecting chaos in particle accelerators through the frequency map analysis method", Chaos 24, 024412, doi:10.1063/1.4884495. [FT of arXiv:1406.1545]
- S. Mönig, E. H. Maclean, T. H. B. Persson, J. Coello de Portugal, A. Langner, R. Tomás 2016, "Short term dynamic aperture with AC dipoles", Proc. IPAC2016, THPMR044, accelconf.web.cern.ch/ipac2016/papers/thpmr044.pdf. [FT; no DOI checked]
- F. Zimmermann et al. 1998, "Nonlinear Fields and Dynamic Aperture near Low-Order Resonances at the KEK/ATF", SLAC-PUB-7987, www.slac.stanford.edu/pubs/slacpubs/7750/slac-pub-7987.pdf. [FT]
- I. Morozov, M. Giovannozzi 2026, "Estimating the stability domain of symplectic maps: a robust method via a bounding-set of unstable initial conditions", IPAC'26 preliminary proceedings, WEP5028 (indico.jacow.org, event 95). [FT]
- Record only (DOI resolved; text not opened; content UNVERIFIED): Pöschel 1982, "Integrability of Hamiltonian systems on Cantor sets", Comm. Pure Appl. Math. 35, 653-696, doi:10.1002/cpa.3160350504; Arnold 1963, doi:10.1070/RM1963v018n06ABEH001143; Chierchia and Pinzari 2011, doi:10.1007/s00222-011-0313-z; Robutel 1995, doi:10.1007/BF00692089; Chenciner and Montgomery 2000, doi:10.2307/2661357; Locatelli and Giorgilli 2000, doi:10.1023/A:1011139523256; Markeev 1969, doi:10.1016/0021-8928(69)90117-8; Meyer and Schmidt 1986, doi:10.1016/0022-0396(86)90098-7; Bazzani, Marmi and Turchetti 1990, doi:10.1007/BF00051010; Douady 1988, doi:10.24033/asens.1549; Chirikov 1979, doi:10.1016/0370-1573(79)90023-1; Giorgilli et al. 1989, doi:10.1016/0022-0396(89)90161-7; Simó 2002, doi:10.1090/conm/292/04926 (content from notes/03).
- Neither opened nor resolved: Moser 1962; Moser, "Stable and Random Motions in Dynamical Systems"; Arnold and Avez 1967; Shang 2000; Douady and Le Calvez 1983.

## 7. Not verified, and how to repeat the numbers

- Theorem A for dimension 4 is assembled from a dimension-6 lemma of a three-day-old preprint, a flow theorem and a
  paper that uses it without restating it.
- "det tau != 0 for the return map is the isoenergetic condition of the flow", and the transfer of the measure rate and
  of the table of section 1.5 from equilibria of flows to fixed points of maps, are derivations or recollections, not
  quotations. Springer's pages could not be opened today (HTTP 503).
- The numerical evaluation of R is not a certificate. Section 4.2 covers one family, sampled by margin band.

Numbers tagged [COMPUTED]: run from the campaign folder; under 10 s; reads two result files; writes nothing.

    .env/bin/python - <<'EOF'
    import json, csv, collections as C, numpy as np
    rows = [json.loads(l) for l in open("results/080_lockbox/liliao_large__nonhier135445/prep.jsonl")]
    st = [r for r in rows if r["label"]["verdict"] == "stable"]; T = [r["twist"] for r in st]
    pc = lambda key, p: np.percentile([abs(t[key]) for t in T], p)
    print(C.Counter((r["label"]["verdict"], r["twist"]["status"]) for r in rows))
    print(sum(t["delta4"] >= 1e-4 for t in T), sum(abs(t["det_tau"]) > 10 * t["det_err_est"] for t in T))
    print(min(r["label"]["margin"] for r in st), min((t["delta4"], t["delta4_k"], r["id"]) for r, t in zip(st, T)))
    print(min((abs(t["det_tau"]) / t["det_err_est"], r["id"]) for r, t in zip(st, T)))
    print(pc("det_tau_hat", [0, 50, 100]), pc("tau_cond_inv", [0, 50]), pc("cond_V", [0, 50, 100]))
    print(C.Counter(tuple(t["sigma"]) for t in T), C.Counter(tuple(t["tau_inertia"]) for t in T))
    print(C.Counter(sum(map(abs, t["delta4_k"][:2])) for t in T), C.Counter(t["s2_detail"]["order"] for t in T))
    q = list(csv.DictReader(open("results/084_opening1_diagnosis/q1_linearly_stable_orbits.csv")))
    print(C.Counter(x["Y_primary"] for x in q), C.Counter(x["Y_departure_off"] for x in q))
    EOF
