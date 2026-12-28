# Note 01. What theory says the "unseen influence" should be, and what "forever" can mean

*Campaign 2, phase 0, lens "theory". Written 28 December 2026 by an AI research agent (Claude) for the coordinator. Not reviewed by a mathematician or a statistician. Nothing here is rigorous. No claim of novelty is made. **Every number computed on the development table is DEVELOPMENT work on orbits measured in campaign 1 and is not a test result.** Measured quantities are "regular over N periods" under label v2 of campaign 1 (N = 2,000 unless said); none bears on all time.*

**How each statement is marked.**

- **[C1: file]** taken from a file of campaign 1 (`../rf-influence-v1/`), which I read; the tags inside that file ([FT], [ABS], [REC], [DERIVED]) say how far its author checked the source. I checked no source again.
- **[MEM]** from memory, not checked against any source.
- **[DER]** derived here; not checked by anyone else.
- **[CHK: file, key]** checked numerically in experiment 005; the file is in `results/005_theory_checks/` and the script in `experiments/005_theory_checks/`.

**Reader.** A physicist who has not worked on Hamiltonian perturbation theory. A *repeating orbit* is a planar motion of three point masses that returns to its starting state after a period T, up to a rotation of the whole system. A *neighbour* is a motion started slightly displaced from it; rho is its scale-free distance from the orbit.

## 0. Bottom line

1. After the symmetries are removed, the planar three-body problem has three degrees of freedom. Around a linearly stable repeating orbit there are two normal frequencies. KAM theory then gives, under three checkable conditions, a set of neighbours of positive measure that stay on invariant tori for all time, with a share that tends to one as the distance tends to zero. It gives no size, and with three degrees of freedom the tori do not wall in the other neighbours: a slow drift is not excluded. (Section 1.)
2. "Regular forever" is therefore a statement that no measurement can show and that theory gives only for a *share* of neighbours *in the limit of small distance*. Strictly regular regions with walls exist only in problems of two degrees of freedom; the orbits of campaign 1 are not of that kind, and the nearest such problems are limits of the families N2, N3 and Lagrange in which one light mass goes to zero and the other light body moves on a circle. The strongest statement that a finite computation can support is a radius with a law for how it changes with the horizon, tested by predicting a longer run; the five horizons stored do not yet fix that law. (Sections 1.4 to 1.6.)
3. Theory names three things that set the size of the regular region: (a) the distance of the two normal frequencies to a low-order resonance, divided by the torsion; (b) the strength of the resonant term of that resonance; (c) the distance at which the series itself stops making sense. The base radius of campaign 1 (rho_geo, rho_res) is (a) with tuned fractions that stand in for (b). Its cap, 1.41 / E_perp, is none of the three. (Section 2.)
4. No argument I can make gives the cap one constant across families, and the development table speaks against it. On that table it is the cap, not the torsion part, that was too strict on N2 and N3. (Sections 2.6, 2.7 and 3.)
5. Five hypotheses for campaign 2 follow, each with its cost and with the observation that would refute it. (Section 4.)

## 1. The reduced problem, and what KAM theory gives and does not give

### 1.1 Degrees of freedom

Three bodies in a plane have 6 degrees of freedom (a phase space of 12 dimensions). Fixing the centre of mass removes 2. The rotation symmetry removes 1 more once the angular momentum L is fixed. **Three degrees of freedom remain** (a reduced phase space of 6 dimensions). On a level of the energy the motion has 5 dimensions, and a section across a repeating orbit has 4. So the return map of a repeating orbit is a symplectic map of 4 dimensions, and a linearly stable orbit has two pairs of multipliers exp(+-2 pi i omega_j) on the unit circle: **two normal frequencies** omega_1, omega_2, in turns per period. [C1: `src/rfi/normal_form.py`, module text; `notes/12_regular_forever_statement.md`, section 0; `notes/03_kam_normal_form_and_regularity_tests.md`, section 2.2.] [DER for the count as written here.]

### 1.2 The normal form near the orbit

In suitable coordinates each mode j has an angle theta_j and a signed action I_j (I_j = 2 pi sigma_j |z_j|^2, sigma_j = +-1 the Krein sign). To lowest order one turn of the orbit acts as

    theta -> theta + omega + tau I,        I -> I,

with tau the 2 x 2 **twist (torsion) matrix**: it says how the two rhythms of a neighbour change with its amplitude. The terms left out are of higher order in the amplitude, and some of them cannot be removed by any change of coordinates: the resonant terms, one family for each whole-number relation k_1 omega_1 + k_2 omega_2 = n (a *resonance line* of order |k_1| + |k_2|). [C1: note 12, section 0; `RULE_TEXT_ROUND4.md`, section 1.]

### 1.3 What KAM theory gives

Campaign 1 assembled the statement it calls Theorem A [C1: note 12, section 1.1, where its sources and the gaps in them are listed]. For a real-analytic symplectic map of dimension 4 with a fixed point: if (A1) the multipliers are on the unit circle and distinct, (A2) no resonance line of order up to 4 passes through omega, and (A3) det tau is not zero, then every neighbourhood of the fixed point holds invariant 2-dimensional tori on which the motion is a rotation with two incommensurate frequencies; their union has positive measure and **density one at the fixed point**.

In words: under three conditions that can be computed from the orbit, some neighbours keep an orderly, never exactly repeating pattern for all time, and the closer one looks, the nearer their share comes to 100 per cent. Campaign 1 notes that the dimension-4 statement was assembled from a dimension-6 lemma, a flow theorem and a paper that uses it without restating it [C1: note 12, section 7].

A check that the table allows: at the smallest distance measured (median 0.0055 of rho_50), all neighbours are regular over 2,000 periods for 1,009 of the 1,020 in-scope orbits used here [CHK: `small_numbers.json`, key `share_regular_at_the_smallest_distance`]. This agrees with density one; it is a finite-time observation and does not show it.

### 1.4 What it does not give

- **No size.** The theorem holds "for rho below some rho_0" that it does not state. Where explicit constants have been worked out in celestial mechanics they came out far below the observed sizes [C1: note 12, section 3.1; note 03, section 5.1].
- **No statement about a named neighbour, nor about the neighbours between the tori.**
- **No walls in more than two degrees of freedom.** In the 4-dimensional section the tori have 2 dimensions: they do not separate the space, and a neighbour between them may drift away along the web of resonance lines (Arnold diffusion). Linear stability plus KAM does not give stability in Lyapunov's sense [C1: note 12, section 1.4]. With 2 degrees of freedom the section has 2 dimensions, the tori are closed curves, and a neighbour inside one stays inside for all time.
- **Long times, not all time, for every neighbour.** Estimates of Nekhoroshev type say that every neighbour starting within r stays within 2r for a time that grows faster than any power of 1/r: of order exp((r* / r)^a) under further conditions (a Diophantine frequency vector, or a sign-definite normal form), with constants that were not found computed for any three-body repeating orbit [C1: note 12, section 1.5, with the table of hypotheses]. For maps the number of turns is quoted as N(r) / N_0 = sqrt(r / r*) exp((r* / r)^(1/kappa)), kappa about (d + 1) / 2 [C1: same section, quoting a paper that quotes the original]. Read backwards this gives a radius that shrinks like an inverse power of the logarithm of the time: r(N) about r* / (ln N)^kappa [DER from that formula; MEM that accelerator physics models the "dynamic aperture" as D(N) = D_inf + b / (ln N)^kappa].

### 1.5 Where a region is regular for all time in the strict sense, and what in campaign 1 comes closest

A region bounded by invariant tori exists only where tori separate: **two degrees of freedom.**

- *The planar circular restricted problem* (two primaries on a circle, a third body of zero mass): 2 degrees of freedom; tori of dimension 2 inside an energy level of dimension 3 trap what lies between them. Computer-assisted results of this kind exist for one asteroid model [C1: note 12, section 2, row "Restricted circular planar problem"; ABS there].
- *The triangular point L4 of that problem*: stable in Lyapunov's sense for almost all admissible mass ratios [C1: note 12, section 2; ABS and REC there].
- *Invariant sub-problems of the three-body problem with 2 degrees of freedom* (collinear; isosceles) [MEM]: a neighbour displaced inside the sub-problem can be walled in, a general planar neighbour cannot.

**No orbit of campaign 1 lives in such a problem.** All have three bodies of non-zero mass and a 4-dimensional return map. What comes closest [DER; the numbers CHK: `small_numbers.json`]:

| Family | Its 2-degree-of-freedom limit | How far the measured orbits are from it |
|---|---|---|
| N2, quasi-satellite (G08) | one light mass to zero, the other light body on a circle: a quasi-satellite orbit of the circular restricted problem | ratio of the two light masses 0.13 to 0.99 (median 0.54); both light bodies move on non-circular paths (abs(eps_in) 0.26 to 0.55) |
| N3, resonant 2:1, 3:1, 3:2 (G09) | the same limit: a resonant periodic orbit of the circular restricted problem | ratio 0.18 to 0.98 (median 0.49); smallest light mass 0.001 of the heavy one |
| Lagrange (G05, sets L, devL, K) | one mass to zero and eccentricity zero: L4 of the circular restricted problem | eccentricity 0.10 to 0.59, never zero; with e > 0 even the restricted limit is the *elliptic* restricted problem, which has a time-dependent term and no walls [MEM] |
| catalogue and hierarchical families (G01 to G03, G06, G07) | none: no small mass (largest mass share 0.35 to 0.71 at the median) | - |

So the strict sense is out of reach for the measured orbits. It is within reach of a *computation* on the limit problems, which is the idea of hypothesis H5.

Equal Krein signs do not help: for an equilibrium a sign-definite energy is a Lyapunov function, but on a fixed level of energy and angular momentum around a periodic orbit none is left [C1: note 12, section 1.4, DERIVED there].

### 1.6 What "regular forever" can and cannot mean as a testable statement

Campaign 1 sorted the possible meanings [C1: note 12, section 5]; I agree with that list and add what follows.

**Cannot be tested or shown:** "every neighbour within rho is regular for all time" (false in general with three degrees of freedom, and beyond any finite run); "a neighbour regular over N periods is regular for all time".

**Can be stated as theory, with conditions checked numerically:** "the conditions of Theorem A hold for this orbit" (campaign 1's predicate R). It is true for every in-scope orbit by construction of the scope, so it sorts nothing [C1: note 12, section 4.2].

**The strongest versions that a finite computation can support**, in rising order of strength:

- **F1. A radius with a law for the horizon, tested by prediction.** Measure rho_50(N), or the number of regular neighbours n(N), on a ladder of horizons; fix a law (for example n(N) = n_inf + b / (ln N)^kappa with kappa fixed in advance); fit it up to a horizon and predict the count at a horizon 4 or 16 times longer. A law that survives gives "a limit n_inf, by extrapolation with a law that passed a prediction test": still not "forever", but a statement that can fail. What the stored runs say [CHK: `horizon_counts.csv`, `horizon_laws.csv`]: for the 48 orbits of N2 and N3 the neighbours regular over 2,000, 4,000, 8,000, 16,000 and 32,000 periods number 4,762, 4,706, 4,674, 4,644 and 4,620. "The same loss at every doubling" fits worst (root mean square residual 8.4 neighbours; three laws with a limit: 2.2 to 4.3). The laws with a limit put it at 0.889 (inverse logarithm), 0.936 (inverse logarithm squared) and 0.957 (power law, exponent 0.42) of the 4,762. So the data favour a limit over no limit, and do not say where it is: the share lost in the limit differs by a factor 2.6 between laws they do not separate. At 512,000 periods the four laws predict 4,474, 4,536, 4,558 and 4,578, which a run could tell apart.
- **F2. Frequency drift.** A neighbour on a torus has two fixed frequencies; one that drifts along the resonance web does not. Measuring the two frequencies over [0, N] and [N, 2N] bounds the drift per period, and the share of neighbours whose drift is below the resolution of the method is a sharper finite-time notion of "on a torus" than a chaos indicator below a threshold [C1: note 03, section 6.3, where campaign 1 tried it; MEM for the method being standard]. It converts "regular over N periods" into "no drift larger than epsilon over N periods", which extrapolates as a bound on the time to drift a given distance.
- **F3. Walls in a limit problem, and continuity in the mass.** In the 2-degree-of-freedom limits of section 1.5 the last invariant curve around the orbit can be computed, and what lies inside is regular for all time in the strict sense, as far as a non-rigorous computation can say (rigorously with interval arithmetic, which this campaign does not do). The measurable claim for the three-body families is then: as the small mass ratio tends to zero, rho_50(N) tends to that computed radius, for every N measured.

## 2. Which symbolic quantities should set the size

### 2.1 Frequency distance over torsion (where the twist carries a neighbour onto a line)

A neighbour with actions I has the rhythms omega + tau I. It reaches the line (k, n) where k . (omega + tau I) = n, that is where (tau^T k) . I = d_k, with d_k = n - k . omega the distance to the line in frequency. A typical neighbour at distance rho has I_j = 2 pi sigma_j kappa_j rho^2, with kappa_j the mean square of mode j per unit rho^2. So it reaches the line at

    rho_k^2 = d_k / S_k,      S_k = 2 pi sum_l (tau^T k)_l sigma_l kappa_l,

if that is positive, and never otherwise (the twist carries it away from the line). [DER; it is the "level" of `RULE_TEXT_ROUND4.md`, step R4-8, with the ray replaced by the mean ray and the fraction 1.] **This is "frequency distance divided by torsion, converted to a distance".** The idea is old in accelerator physics ("detuning with amplitude") and in work on Trojan asteroids [C1: note 12, section 3.2, FT there]; campaign 1 did not find the scalar itself under a name.

Campaign 1 has three versions: rho_S2 (rounds 1 and 2: one mode at a time, the nearest whole number n, no fitted constant); rho_geo (round 3: a cloud of 2 million directions, the median over them, the fraction f of the way to the line with f = 1/4, 1/4, 1/2, 1 for the orders 1 to 4); rho_res (round 4: the same with f = 1/4 for every order and the sign-definite lines left out). [C1: `RULE_TEXT_ROUND4.md`, steps R4-7, R4-8, R4-11 and section 5.]

### 2.2 The strength of the resonant term (what the fractions stand for)

The line is not a wall at the place where the linear twist reaches it. Near a resonance the motion is governed by a one-degree-of-freedom *resonant normal form*; to lowest order, for a line of order q [MEM for the form; DER for the roots]:

    odd q (1 or 3):    d = S rho^2 + A rho        A = q c_k sqrt(kappa) / 2 pi
    even q (2 or 4):   d = (S + B) rho^2          B = q c_k kappa / 2 pi

with c_k the coefficient of the resonant monomial (degree q - 1 in the map for q = 3, 4; degree 2 and 3 for q = 1, 2). The smallest positive root is where the unstable periodic points that bound the region sit:

    odd:   rho = 2 d / (A + sqrt(A^2 + 4 S d))   (with d > 0 after a change of sign of d and S; no root if A^2 + 4 S d < 0)
    even:  rho = sqrt(d / (S + B))               (no root if S + B <= 0)

Two limits: for a weak resonant term the root is the torsion reach sqrt(d / S) of section 2.1; for a weak twist it is d / A, "distance divided by strength". For order 3 the strength term is always the leading one close enough to the line; for order 4 the two are of the same order in rho, so the region ends at a fixed *fraction* 1 / (1 + B / S) of the torsion reach in action. **A tuned fraction per order is a stand-in for B / S, which differs from orbit to orbit.**

Checks:

- *Two textbook islands* [CHK: `model_islands.json`]. For a pendulum the separatrix lies at 0.318 of the action at which the linear twist would bring the frequency to zero (1 / pi [MEM], computed 0.3183); for a well with a cubic term, at 0.158 (1 / (2 pi) [MEM], computed 0.158). Campaign 1's tuned 0.25 for the orders 1 and 2 lies between them.
- *One orbit of campaign 1*: for the figure-eight the bounding unstable orbits lie at 0.82 of the amplitude that distance over twist gives, 0.67 in action [C1: note 03, section 5.3].
- *The formula above on the table* [CHK: `scores_by_group.csv`, formula `T_rnf4_all`]. Campaign 1 stores, per line, the largest monomial of the 3-jet with that k, not the resonant coefficient. With that stand-in for c_k and no fitted number, the median of x = log10(rho_50 / radius) is between -0.19 and +0.20 in seven of the eight family groups and +1.61 on Lagrange. So without any tuned fraction the level is right to a factor 1.6 in seven groups and wrong by a factor 40 in one. I did not find out why Lagrange fails; I suspect the stand-in (a maximum over components in coordinates that are badly conditioned there), which only the true coefficients can settle.

### 2.3 Width of the resonances and their overlap

A line of order q has a zone of width, in action, of order sqrt(c_k I^(q/2) / |k . tau k|) [C1: note 03, section 5.1, formula from memory there]. For q of 5 and more the zone is thin near the orbit, so such a line removes few neighbours; where the zones of neighbouring lines overlap, tori are lost wholesale (Chirikov's criterion) [MEM]. Two consequences that the table can check:

- Counting lines of order 5 to 8 as walls should make the prediction worse. It does: the closed-form reach over lines of order up to 4, 6 and 8 has a mean rank correlation with rho_50 inside the groups of 0.69, 0.57 and 0.41 [CHK: `scores_summary.csv`, rows `T_reach4_V`, `T_reach6_V`, `T_reach8_V`]. Campaign 1 found the same [C1: `LOGBOOK.md`, entry 16].
- An overlap criterion needs the widths, hence the coefficients c_k, for neighbouring lines. Campaign 1 does not store them. Not checked.

### 2.4 Where the series stops making sense

The normal form is a series in the amplitude. Two bounds on its range:

- *The normalising change of variables stops being near the identity* at rho_h2 = 1 / (h2_max sqrt(kappa)) (quadratic terms as large as the linear ones) and rho_h3 = 1 / sqrt(h3_max kappa) (cubic terms). Both are stored by campaign 1 (its score S3 and candidate N3) [C1: `src/rfi/normal_form.py`, `scores`; `LOGBOOK.md`, entry 16].
- *The Hamiltonian is singular only at collisions*, so no series around the orbit converges beyond the distance to the collision set. In the mass metric that distance is, for the pair (b, c), sqrt(m_b m_c / ((m_b + m_c) M)) r_bc / ell [DER]; rho_coll is its smallest value over the pairs and the period [CHK: `orbit_geometry.csv`; one integration of each stored orbit over one period, smallest pair distance equal to the stored one to 6e-7].

What the table says [CHK: `family_differences.csv`, `scores_summary.csv`]: at the measured radius the quadratic terms are 0.27 to 1.2 times the linear ones in seven groups and 38 times on Lagrange (column `median_v_h2`): there the series is used far outside its range, as campaign 1 noted [C1: `LOGBOOK.md`, entry 16]. rho_coll orders nothing (mean rank correlation 0.02) and is 1.7 to 61 times larger than rho_50 at the group medians (`scores_by_group.csv`, formula `rho_coll`, column `median_x`): the region ends before the collision set, for other reasons.

### 2.5 How these scale with the masses when one body is heavy and two are light

Write mu for the share of the two light masses in the total. All exponents in this subsection are [MEM] unless marked; they are the classical scalings of planetary dynamics and hold for mu tending to zero.

| Quantity | Scaling | Remark |
|---|---|---|
| normal frequencies | of order mu (secular) and of order sqrt(mu) (libration in a resonance), in units of the orbital frequency | at mu = 0 the motion is two Kepler ellipses and both normal frequencies vanish: the problem is degenerate, and both the frequency distance and the torsion are created by the perturbation |
| Lagrange, small eccentricity | the two frequencies are sqrt(beta) / 2 and 1 - beta / 8 turns per period (the second is beta / 8 from a whole turn), with beta = 27 (m1 m2 + m1 m3 + m2 m3) / M^2, about 27 mu | [CHK: `small_numbers.json`, `identities_checked`: for the 39 orbits with e below 0.15 the larger stored angle is 1.09 times sqrt(beta) / 2 and the smaller 1.16 times beta / 8 at the median; beta / (27 mu) = 0.99] |
| width of a libration island in the orbital radius, delta a / a | sqrt(mu) for the 1:1 resonance (tadpoles: sqrt(8 mu / 3)); sqrt(mu e^q) for a resonance of order q at eccentricity e | the region is long in the angle and thin in the radius |
| Hill radius (reach of a close encounter of the two light bodies) | (mu / 3)^(1/3) | |
| overlap of first-order resonances | delta a / a about 1.3 mu^(2/7) | |
| scale-free torsion tau x action unit | of order 1 for the Kepler part; the transverse part carries powers of mu that depend on the mode | not derived here |

What rho means in such a system [DER]: the length scale ell of campaign 1 is the root of the mass-weighted mean square size, so ell is about sqrt(mu) times the orbital radius a [CHK: `small_numbers.json`: the slope of log(ell / r_max) on log mu is 0.54, 0.41 and 0.60 in G05, G08 and G09]. A displacement of scale-free size rho moves a light body by about rho x a. So **rho is, roughly, the displacement of a light body in units of the orbit's size**, and a libration island of width sqrt(mu) in delta a / a has a radius rho of order sqrt(mu).

Could the table test these exponents? No. In each of G05, G08 and G09 mu spans about one decade, and the Lagrange set reaches the linear stability limit (beta from 0.08 to 1.07), where the region shrinks to nothing for another reason. The slopes found are not asymptotic ones: rho_50 against mu has the slope -0.67 (95 % interval -1.00 to -0.32) on G05, -0.26 (-0.54 to -0.03) on G08 and +0.24 (+0.05 to +0.45) on G09 [CHK: `mass_scaling.csv`, quantity `rho50`]. A test of the scalings needs orbits with mu down to 1e-4 or 1e-5 (hypothesis H5).

### 2.6 The rule of campaign 1 in these terms

P = min(base radius, 1.41 / E_perp). [C1: `RULE_TEXT_ROUND4.md`, steps R4-8 to R4-10.]

- **The base radius is 2.1**: frequency distance over torsion, converted to rho, with a cloud of directions in place of the mean ray, lines of order up to 4, and the rule for orbits that are several circuits of a shorter one.
- **Its fractions stand in for 2.2**: one number per order where theory has a ratio B / S or A^2 / (S d) per orbit and per line. The sign rule of form V (leave out the sign-definite lines) is a statement about which resonant terms can move both actions; campaign 1 marks its physical reason as from memory, not checked.
- **It lacks**: the resonant coefficients c_k (2.2), so it cannot tell a strong line from a weak one of the same order; any width or overlap (2.3); any use of the range of the series (2.4), although h2_max and h3_max are stored.
- **The cap is none of these.** E_perp is the largest lowest-order excursion of the neighbour's *shape* (the three pair distances divided by ell) from the shape curve of the orbit, per unit rho. So rho = 1.41 / E_perp is the distance at which the *linearised* motion would carry some pair distance 1.41 ell away from the orbit. Campaign 1 says as much: "an empirical limit with one tuned constant; no mechanism is claimed for it" [C1: `RULE_TEXT_ROUND4.md`, step R4-10]. It was found on the Lagrange family, where the neighbours are lost "at the edge of the libration of the two smaller bodies" [C1: `LOGBOOK.md`, entry 16], that is at the separatrix of the libration island: an instance of 2.2 that the base radius misses there because the series is far out of range (2.4).

### 2.7 Is one constant in c / E_perp expected across families? No.

**Argument** [DER]. The constant is a length in units of ell: the excursion of the shape at which neighbours are lost. Where the loss happens at a separatrix or at a close approach, that length is the distance in shape space from the orbit to that structure. It is a property of the family's geometry (which island, which pair), not a number of nature. In a system of one heavy and two light bodies ell is about sqrt(mu) a, so a fixed constant says "lost when a pair distance is off by 1.41 sqrt(mu) a". That has the mass scaling of a libration island in the radial direction (2.5), which may be why one constant served within the Lagrange family; it does not have the scaling of an excursion along the orbit (of order a, whatever mu), nor that of a Hill radius (mu^(1/3)), and the prefactor of an island depends on the resonance and on the eccentricity. E_perp also takes the largest excursion over all pairs, phases and directions: it does not know which direction leads to the structure.

**What the table says** [CHK: `cap_constant_by_group.csv`, `mass_scaling.csv`, `scores_summary.csv`; figure 2]:

- The constant that the orbits want, the median of rho_50 x E_perp where the cap is below rho_res, is 1.85 (95 % interval 1.68 to 2.21) on Lagrange, 3.02 (2.63 to 3.39) on N2 and 2.92 (2.25 to 3.43) on N3. The first interval does not meet the other two.
- Inside each of the three groups rho_50 x E_perp falls with mu: slopes -0.81, -0.98 and -0.64, every 95 % interval below -0.4. Campaign 1 saw this on Lagrange ("the product falls with the mass parameter beta" [C1: `LOGBOOK.md`, entry 16]).
- E_perp rises as mu falls on N2 and N3 (slopes -0.72 and -0.88), near or beyond the -1/2 that the definition of ell gives; rho_50 does not follow. On Lagrange E_perp is flat (-0.13, interval -0.34 to +0.03), which the argument above does not explain.
- Refitted with groups left out, the constant comes out 1.33 times 1.41 without N2 and 3.55 times 1.41 with it.

**What should replace the constant.** In order of how much theory backs each:

1. *Nothing.* On the table rho_res alone is at least as good as rho_res with any cap I tried, when whole groups are left out (section 3).
2. *The range of the series, entering smoothly.* The cap was needed where rho_50 / rho_h2 is 38 and not where it is below 1.3. A radius that falls below rho_res as rho_res / rho_h3 grows does this without a constant in units of ell (hypothesis H2).
3. *The true resonant coefficient of the binding line* (2.2), which makes fractions and cap unnecessary if the theory is right (hypothesis H3).
4. *If an excursion is kept:* the excursion of the pair and phase that lead to the bounding structure, against the distance to that structure. I tried two crude forms, the constant replaced by d_min / ell and by r_max / ell; neither beat rho_res alone (`scores_summary.csv`, rows `min(rho_res, c x cap_dmin)` and `..cap_rmax`). They were added after I had seen the slopes above, and count as such.

## 3. The numerical checks in brief

Full account with every number and its file: `results/005_theory_checks/REPORT.md`. On 1,020 in-scope orbits in eight family groups, scored in sample and with whole groups left out, under both groupings of the table. 31 formulas were scored; the lists were fixed in the scripts before scores were read, except two marked as added later.

- **Does frequency distance over torsion track rho_50?** Inside families: yes on this table. rho_res has a rank correlation with rho_50 of 0.63 to 0.93 in the eight groups, rho_S2 (no fitted constant) 0.68 to 0.91. Across families, as stored and with no number fitted here: the median x of rho_res is between -0.12 and +0.06 in all eight groups, that of rho_S2 between -0.11 and +0.17. With one constant taken from the other groups the worst group is off by 0.13 (rho_res) and 0.18 (rho_S2).
- **Do N2 and N3 differ from the seen families in the order that binds, the torsion, or the higher-order terms?** No, in none of the three (table in the report). They differ in the cap: it is below rho_res on 64 % and 58 % of their orbits, on 48 % of Lagrange and on none elsewhere, and on N2 it does not order the orbits it decides (rank correlation -0.06).
- **Does the size of the next terms add anything?** A power law in rho_res and rho_h3 with coefficients from the other groups lowers the left-out residual from 0.132 to 0.108, with coefficients that hardly move between folds (0.52 to 0.57 and 0.34 to 0.40); a shuffle of rho_h3 inside the groups never did as well in 500 tries.

**Caution that applies to all of it.** The reading "rho_res without the cap" on N2 and N3 was chosen after their result was known, and campaign 1's own frozen analysis had printed it with no verdict. The fractions and the sign rule of rho_res were chosen with groups G01 to G07 in view. Eight groups are few. None of this is a test.

## 4. Hypotheses for campaign 2

Costs use CPU times stored by campaign 1 [CHK: `small_numbers.json`, key `cpu_seconds_stored_by_campaign_1`]: the twist calculation takes 0.2 to 1.2 s per orbit at the median; measuring one orbit over 2,000 periods (352 to 736 neighbours) took 230 to 580 s at the median, 0.4 to 0.9 s per neighbour. "Fresh" means orbits that no part of the work has seen, with bars fixed before the first measurement.

**H1. The torsion radius carries over without a cap.** *Statement:* for in-scope orbits of a fresh family, rho_res of `RULE_TEXT_ROUND4.md` with every constant unchanged and no cap predicts rho_50 over 2,000 periods: absolute median x at most 0.25, and where rho_50 spreads over at least 0.5 decades it orders the orbits better than the best single radius. *Per orbit:* the prediction library of campaign 1 (no new code); the measurement as in round 4. *Cost:* as round 4: 2 to 9 CPU hours per set of 40 to 84 orbits for the main measurement. *Refuted if* the median x is beyond 0.25 in every evaluation, or the order bar is missed, on a family where the cap would have been below rho_res on a large share of orbits. *Weak point known in advance:* Lagrange-like orbits (median x -0.12, with a tail of orbits where rho_res is far too generous); a fresh family of that kind is the hardest test.

**H2. Where the series is out of range the region is smaller, by a law in rho_res / rho_h3 and not by a cap in units of ell.** *Statement:* log10 rho_50 = -0.22 + 0.55 log10 rho_res + 0.36 log10 rho_h3 (coefficients frozen from the development table) has a smaller median absolute error than rho_res alone on a fresh family, and the gain is largest where rho_res / rho_h3 is largest. *Per orbit:* h3_max and kappa_exact, already produced by the twist calculation. *Cost:* none beyond H1. *Refuted if* the error is not smaller than that of rho_res alone on the fresh orbits, or the frozen coefficients give a median x beyond 0.25 while rho_res alone does not. Three fitted numbers; on the development table the gain is 0.02 decades, so the test needs enough orbits to see that.

**H3. The fractions are the strength of the resonant term.** *Statement:* with the true resonant coefficient c_k of each line of order up to 4, the smallest root of section 2.2 over the lines, with no fraction and no cap, predicts rho_50 as well as rho_res with its tuned fraction; and the ratio rho_50 / (torsion reach of the binding line) falls as B / S (or A^2 / (S d)) of that line rises. *Per orbit:* the 3-jet of the return map (already computed inside the twist calculation, not stored) and the extraction of one coefficient per line: seconds per orbit, no neighbour. This can be done first on the 1,020 development orbits, as development work. *Refuted if* with true coefficients the Lagrange group stays off by more than 0.5 decades, or the ratio does not fall with B / S inside the groups (rank correlation not below 0). The stand-in available now is right in level on seven groups and wrong by 1.6 decades on Lagrange.

**H4. The count of regular neighbours follows a law with a limit, and the law can be told by a longer run.** *Statement:* for the 48 orbits of N2 and N3 already followed to 32,000 periods, the number regular over 128,000 and over 512,000 periods lies within a stated interval of the value that one law, registered in advance among those of section 1.6, predicts from the five horizons stored; "the same loss at every doubling" is the registered alternative (4,543 and 4,474 against 4,572 to 4,593 and 4,536 to 4,578 for the laws with a limit). *Per orbit:* the same neighbours run on. *Cost:* about 0.6 to 0.9 CPU s per neighbour per 2,000 periods, so 256 times that to 512,000 periods: for the 4,620 neighbours still regular, about 200 to 300 CPU hours; a quarter of that to 128,000. These orbits are development data, so this is a development measurement of the law; the test of a limit on fresh orbits follows it. *Refuted if* the losses per doubling stop shrinking (no limit supported), or the counts leave the interval of the registered law. Even if it passes, it supports a limit by extrapolation and does not show "regular forever".

**H5. In the limit of one vanishing light mass the measured radius tends to the radius of the last wall of the restricted problem.** *Statement:* for a family of the N2 or N3 type continued to mass ratios of the light bodies of 1e-2, 1e-3 and 1e-4 with the heavier light body on a circle, rho_50 over 2,000 and over 32,000 periods tends to the radius, in the same norm, of the outermost invariant curve around the corresponding periodic orbit of the planar circular restricted problem; and the radii scale with the mass of the heavier light body as section 2.5 says (to be fixed in advance per family). *Per orbit:* the family generator of campaign 1 at small masses; a 2-dimensional return map of the restricted problem with a search for the last invariant curve by rotation number (new code; minutes per orbit); the neighbour measurement as before. *Refuted if* the measured radii do not approach the computed one within the resolution of the ladder as the ratio falls, or approach it at 2,000 periods and fall away from it at 32,000. This is the only route here by which a computed object that is regular for all time in the strict sense (up to the lack of rigorous arithmetic) is tied to a measurement.

## 5. What I did not check

- No source of the literature was opened. Every statement about published work is from a file of campaign 1 or from memory, and is marked.
- The derivations marked [DER] (the roots of section 2.2, the reading of E_perp, the mass-metric distance to collision, the count of section 1.1 as worded) were not checked by a second person or program. The factors q / 2 pi in A and B were derived for a line of one mode and used unchanged for lines of both modes.
- The resonant coefficients were not computed; `T_rnf4_all` uses a stand-in. Why it fails on Lagrange is open.
- The asymptotic mass scalings of section 2.5 were not tested (the table cannot), apart from the two identities marked.
- The time laws of section 1.6 were fitted to pooled counts of two runs; the lens "horizon" of phase 0 treats this in depth and may differ.
- Whether the limits of section 1.5 exist as smooth continuations of campaign 1's generators (N2 and N3 at a mass ratio of 1e-4 with a circular outer body) was not tried.
- Displacements out of the plane (a third normal frequency) are outside everything here, as in campaign 1.

## 6. What would change my conclusions

- A source that gives a theorem with a *size* for a 4-dimensional map under conditions that can be checked numerically would change section 1.4.
- An argument, or data from fresh families, showing one constant in an excursion rule across families would change 2.7. The form most likely to do so measures the excursion of the pair that leads to the bounding structure against a length that does not shrink with the light masses.
- True resonant coefficients that leave the Lagrange group off by a decade would weaken 2.2 as the reading of the fractions, and H3 with it.
- A fresh family on which rho_res without a cap is off by more than 0.25 decades would refute H1 and send the search back to what bounds the region there.
- A longer run in which the losses per doubling stop shrinking would remove the support for a limit in F1.
