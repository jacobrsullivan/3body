# Provenance: source "benchmarks"

Analytic and literature benchmark orbits whose stability is known independently of any
predictor built in this campaign. Units: G = 1. Planar. Written 24 December 2026.

Nothing is downloaded as data. The orbits are built by `generators.py` from closed-form
constructions or from literature starting values. Literature documents were fetched only to read
values from them; `MANIFEST.json` lists each one with URL, size and SHA-256 of the version read
(the files themselves are not stored here).

## Files

| file | what it is |
|---|---|
| `generators.py` | record generators (`lagrange`, `euler`, `figure_eight`, `hierarchical`, `load`) and the closed-form / numerical stability helpers |
| `flow.py` | independent integrator wrapper (heyoka), monodromy matrix, reduction, classifier, Newton refinements |
| `validate.py` | all numerical checks; writes `validation.json`, `benchmarks.json`, and `figure8_refined.json` |
| `benchmarks.json` | the 21 default records in the campaign format (for consumers without heyoka) |
| `validation.json`, `validation_stdout.txt` | results and console log of the last full run (0 failed checks, about 50 s) |
| `figure8_refined.json` | Newton-refined figure-eight starting values (re-derived and compared on every run) |
| `MANIFEST.json` | literature sources read (with hashes) and sources cited without being read |

Reproduce: `.env/bin/python data/benchmarks/validate.py` from the investigation root
(heyoka 7.15.0, numpy 2.5.5, scipy 1.18.1, Python 3.12.16; double precision, tolerance 1e-18).

## Evidence tags

- **[FT]** read by this agent in the full text of the cited document. "[FT preprint]" means the
  author's preprint was read, not the journal version.
- **[ABS]** only the abstract or publisher landing page was read.
- **[REC]** bibliographic record only (taken from the reference list of a paper that was read, or
  from a search result). The content was not read.
- **[MEM]** recalled from memory; not checked against any document.
- **[NUM]** computed here by `validate.py`. Not a literature value.

## Record conventions

Same layout as `data/liliao_*/loader.py`: `q0`, `v0` are 3 x 2 lists in the centre-of-mass frame
with zero total momentum; `relative_rotation` = theta means z(T) = R(+theta) z(0),
counter-clockwise. `ic_strings` is `{}` for closed-form constructions built from float inputs;
for the figure-eight and the hierarchical orbits it holds the decimal strings that rebuild the
state. `given.linearly_stable_expected` and `given.stability_class_expected` carry the verdict;
`given.verdict_evidence` says where it comes from. Classes: EE (all four non-trivial multipliers
on the unit circle), EH (one pair on the circle, one real pair), HH (two real pairs), CS (complex
quadruple off the circle).

## 1. Lagrange equilateral solutions

**Construction [NUM-checked closed form].** Side of the triangle follows a Kepler ellipse with
gravitational parameter M = m1 + m2 + m3, semi-major axis a, eccentricity e; start at pericentre.
Exact period T = 2 pi sqrt(a^3 / M), periodic in the inertial frame for every e in [0, 1).
Checked: closure after one period 2e-15 to 2e-14 for nine of the ten default records and
1.4e-12 for the tenth (e = 0.8, unstable, largest multiplier 53).

**Mass parameter.** beta = 27 (m1 m2 + m2 m3 + m3 m1) / (m1 + m2 + m3)^2, in (0, 9].
[FT] Hu, Long & Sun 2014, abstract and eq. (1.4).

**Circular case (e = 0).**

| statement | source | tag |
|---|---|---|
| linearly stable iff beta < 1; spectrally stable but not linearly stable at beta = 1; complex saddle for beta > 1 | Hu, Long & Sun 2014, introduction item (i), attributing it to Gascheau 1843 and Routh 1875 | [FT] for the statement, [REC] for the two originals |
| one multiplier pair reaches -1 at beta = 3/4; at beta = 9 the multipliers are a double positive real pair | same place | [FT] |
| non-trivial exponents: s^4 + s^2 + beta/4 = 0 in units of the angular velocity | classical; written here from memory and then verified | [MEM] + [NUM] |

[NUM] `validate.py` B: multipliers from the full three-body variational equations equal
exp(2 pi s) to relative error below 1e-13 for five mass triples (beta = 0.29, 0.77, 1.006, 8.81, 9).
[NUM] `validate.py` C: scan of beta across 1 for two mass shapes, (1, x, x) and (1, x, x/100):
stable for beta = 0.90 ... 0.99999 (max |mu| - 1 below 1e-12), unstable for beta = 1.00001 ... 1.10
with growth equal to the closed form to 4e-12; bisection gives a numerical critical value
beta = 1 + 2.0e-11 for both shapes (the offset is the detection threshold 1e-5 on |mu| - 1).
Masses at beta = 1: (1, 0.019819309683, 0.019819309683) and (1, 0.039650664897, 0.000396506649).

**Elliptic case (0 < e < 1): what the literature establishes.**

| statement | source | tag |
|---|---|---|
| stability depends only on (beta, e) | Hu, Long & Sun 2014, abstract | [FT] |
| the non-trivial part of the monodromy matrix is that of a 4-D linear Hamiltonian system (their eq. 2.17-2.19, after Meyer & Schmidt 2005) | Hu, Long & Sun 2014, section 2.3 | [FT]; Meyer & Schmidt [REC] |
| three curves Gamma_s, Gamma_m, Gamma_k, each a graph beta(e) over [0, 1); Gamma_s and Gamma_m leave (3/4, 0), Gamma_k leaves (1, 0); all tend to (0, 1) as e -> 1 | Hu, Long & Sun 2014, Thm 1.2 and the paragraph before it | [FT] |
| EE (strongly linearly stable) for 0 < beta < beta_s(e) and for beta_m(e) < beta < beta_k(e); EH for beta_s < beta < beta_m; no multiplier on the unit circle for beta > beta_k | Thm 1.2 (ix), (x), (xi), (v) | [FT] |
| slopes at (3/4, 0): d beta_s / d e = -sqrt(33)/4, d beta_m / d e = +sqrt(33)/4 | Hu, Long & Sun 2014, Prop. 7.4 | [FT] |
| beta_k is even in e | Hu, Long & Sun 2014, Thm 1.6 (ii) | [FT] |
| hyperbolic for every beta in (0, 9] once 1 - e is small enough | Hu, Long & Sun 2014, Thm 1.7 | [FT] |
| tongue from (3/4, 0): "beta_t+- = 3/4 +- d e + O(e^2), d = 0.4903894921666..." | Martinez, Sama & Simo, preprint of the 2006 JDE paper, eq. (60) | [FT preprint] **conflicts, see below** |
| numerically computed chart of the EE / EH / HH / CS regions for all (beta, e) | Martinez, Sama & Simo 2006, Fig. 5 (reproduced as Fig. 1 of Hu, Long & Sun) | [FT preprint]; figure only, no table of boundary values |
| "a point of contact of four different types of domains located at approximately (1.2091, 0.3145)" | Martinez, Sama & Simo, preprint of the second 2006 JDE paper, closing remarks; repeated in Hu, Long & Sun section 10 | [FT preprint], [FT] |
| locus where the two multiplier pairs coincide: beta = 5 + e^2 -+ 2 sqrt(2 (1 - e^2)(2 + e^2)), stated as the HH / CS boundary | Wang & Zhou, arXiv:2611.21172v1 (16 Nov 2026), Thm 1.1 | [FT], theorem statement only; **unrefereed preprint, five weeks old** |
| Danby 1964 treated the elliptic case first, numerically; Roberts 2002 reduced the problem and treated small e by perturbation, with a partial diagram | as described in Hu, Long & Sun 2014, introduction | [FT] for the description; Danby and Roberts themselves [REC] (not read) |

**How much is closed form, honestly.** Closed form: e = 0 (the criterion beta < 1 and the
exponents); the starting points 3/4 and 1 of the curves and the slopes +-sqrt(33)/4; and, if the
2026 preprint holds, the collision locus, whose lower branch is the Krein-collision curve
beta_k(e) for e below about 0.3145. Not closed form: the period-doubling curves beta_s(e) and
beta_m(e). They are the outer boundary of the main stable region and the left boundary of the
second one, so the stability region as a whole is known only as a numerically computed chart
plus rigorous qualitative theorems. No published table of boundary values was found; the only
published number off the e = 0 axis is the four-domain point.

**What was computed here [NUM]** (`validate.py` D; `validation.json` key `D_elliptic_lagrange`).

- D1: for ten (masses, e) pairs the four multipliers from the full three-body variational
  equations equal the eigenvalues of the 4-D essential system (integrated separately with SciPy)
  to relative error at most 1e-11, and the classes agree. This checks the transcription of eq. 2.19.
- D2: boundary values from the essential system. Stable (EE) windows are (0, beta_s) and, when it
  exists, (beta_m, beta_k).

| e | beta_s | beta_m | beta_k |
|---|---|---|---|
| 0.05 | 0.6790112929 | 0.8224702289 | 1.0050070357 |
| 0.10 | 0.6099528959 | 0.8959387833 | 1.0201127835 |
| 0.15 | 0.5432416067 | 0.9698843438 | 1.0455727942 |
| 0.20 | 0.4792635791 | 1.0437421357 | 1.0818185994 |
| 0.25 | 0.4183747560 | 1.1168965156 | 1.1294668194 |
| 0.30 | 0.3609004978 | 1.1886708027 | 1.1893333903 |
| 0.35 | 0.3071344781 | 1.2583133541 | = beta_m (no second window) |
| 0.40 | 0.2573368904 | 1.3249783650 | = beta_m |
| 0.50 | 0.1705048968 | 1.4453492115 | = beta_m |
| 0.60 | 0.1017051621 | 1.5397712350 | = beta_m |
| 0.70 | 0.0514671151 | 1.5930033711 | = beta_m |
| 0.80 | 0.0193383134 | 1.5776468576 | = beta_m |
| 0.90 | 0.0035272474 | 1.4265468081 | = beta_m |

- D3: half-width of the tongue divided by e, extrapolated to e = 0: 1.4361407 = sqrt(33)/4 to
  1e-12. **This confirms Hu, Long & Sun and contradicts the value d = 0.4903894921666 printed in
  eq. (60) of the Martinez-Sama-Simo preprint** if d is read as d beta / d e. Only the preprint
  was read; the journal version may differ or use another normalisation. Flag for the human
  literature review.
- D4: (beta_k(e) - 1) / e^2 = 2.0005, 2.0018, 2.0072 at e = 0.02, 0.04, 0.08, i.e. beta_k = 1 +
  2 e^2 + O(e^4), which is the expansion of the preprint formula.
- D5: the four-domain point (double multiplier -1) is at (beta, e) = (1.209132, 0.314507);
  published value approximately (1.2091, 0.3145).
- D6: at e = 0.2 the classes on both sides of each of the three curves (beta +- 0.002) were
  re-computed with the full three-body equations for two mass shapes: 12 of 12 as expected.
- D7: on both branches of the preprint formula the discriminant of the stability-index quadratic
  vanishes (relative size below 3e-12 at nine eccentricities); beta_k from D2 equals the lower
  branch to 1e-13 for e = 0.05 ... 0.30; the four-domain point lies on it. Above e = 0.3145 the
  lower branch separates HH from CS and is no longer a stability boundary.

The class stored in an elliptic Lagrange record is computed from the essential system when the
record is built (`verdict_evidence` says so). It is not a literature value.

## 2. Euler collinear solutions

| statement | source | tag |
|---|---|---|
| quintic (m3+m2) x^5 + (3m3+2m2) x^4 + (3m3+m2) x^3 - (3m1+m2) x^2 - (3m1+2m2) x - (m1+m2) = 0 for x = r12 / r23, body 2 in the middle; exactly one positive root | Zhou & Long, arXiv:1510.06822v3, eq. (2.1) | [FT] |
| mass parameter beta of eq. (1.4), range [0, 7] | same, eq. (1.4), Prop. 2.2 | [FT] |
| essential 4-D system, eq. (2.33)-(2.35) | same | [FT] |
| for every beta > 0 and e in [0, 1) the essential monodromy matrix contains a real hyperbolic pair (normal forms "R(theta) diamond D(2)", "D(-2) diamond D(2)", ...), so every Euler solution with positive masses is linearly unstable | same, Thm 1.5 | [FT] |
| journal reference of that paper: Arch. Rational Mech. Anal. 226 (2017) 1249-1301 | recalled | [MEM] |

`generators.euler` uses rho = r_mid,right / r_left,mid = 1/x; the quintic is the same polynomial
with the roles of the outer bodies exchanged. Exact period: with d the distance left-middle on a
Kepler ellipse of semi-major axis a, T = 2 pi sqrt(a^3 / lam),
lam = (mL + mM) + mR ((1 + rho)^-2 - rho^-2). This formula was derived here.

[NUM] `validate.py` E: (i) SymPy identity: numerator of the central-configuration condition
= -(rho + 1) x quintic, exactly; (ii) closure after one period for five records, 4e-15 to 9e-9 (the rounding floor multiplied
by the unstable multiplier, which reaches 5e7); (iii) circular case: multipliers
from the three-body variational equations equal exp(2 pi s) with
s^4 + (1 - beta) s^2 - beta (2 beta + 3) = 0 (the characteristic polynomial of eq. 2.35 at e = 0,
derived here) to relative error 5e-12 ... 3e-8; (iv) one elliptic record (e = 0.3) against the
essential system, relative error 2e-12; (v) the closed-form real exponent is positive for 2000
random mass triples (seed 20261224).

## 3. Figure-eight, equal masses

| value | source | tag |
|---|---|---|
| x1 = -x2 = 0.97000436 - 0.24308753 i, x3 = 0, v3 = -2 v1 = -2 v2 = -0.93240737 - 0.86473146 i, T = 6.32591398, masses 1 | Chenciner & Montgomery, Annals of Math. 152 (2000) 881-901, figure caption (arXiv:math/0011268); values due to Simo | [FT] |
| rotation numbers of the Poincare map at zero angular momentum: nu1 = 0.008422724708131, nu2 = 0.298092529004750 (multipliers exp(+-2 pi i nu)) | Simo, "Dynamical properties of the figure eight solution of the three-body problem", preprint of 2 May 2001, section 4; published in Contemp. Math. 292 (2002) 209-228 | [FT preprint]; journal pages [REC] (from the reference list of arXiv:1105.3235) |
| multipliers lambda_1,3 = 0.99859998209203843 -+ i 0.05289684079206076, lambda_2,4 = -0.297596667518713(05..29) +- i 0.9546916902758484, rigorous enclosures | Kapela & Simo, "Rigorous KAM results around arbitrary periodic orbits for Hamiltonian systems", arXiv:1105.3235, section 5.2 | [FT] |
| torsion determinant d = -15.3732 (non-zero), hence KAM stable on fixed energy and zero angular momentum | same | [FT] |
| journal reference of that paper: Nonlinearity 30 (2017) 965 | recalled | [MEM] |
| rigorous proof of linear stability | Kapela & Simo, Nonlinearity 20 (2007) 1241-1255, as described in arXiv:1105.3235 section 3 | [REC] (not read) |
| "the characteristic multipliers are distinct and lie on the unit circle" (rigorous numerics on one twelfth of the orbit) | Roberts, Ergodic Theory Dynam. Systems 27 (2007) 1947-1963, doi:10.1017/S0143385707000284 | [ABS]; no numbers on the abstract page |
| stable region in the masses (total mass 1, energy -1/2): a tiny curved triangle; on the line m1 = m2, with m3 = 1/3 + 2 dnu / sqrt(3): dnu_- = -2.32e-5 (lower vertex, pitchfork), dnu_+ = +0.77e-5 (fold); masses inside the triangle range over about 0.33330654 ... 0.33334673 | Simo preprint, section 5 | [FT preprint] |
| "the solution is stable only in a narrow mass interval" | Galan, Munoz-Almaraz, Freire, Doedel & Vanderbauwhede, Phys. Rev. Lett. 88 (2002) 241101, doi:10.1103/PhysRevLett.88.241101 | [ABS]; **the interval itself was not obtained from this paper** |
| "the stable mass region of the figure-eight solution is very narrow (only 10^-5)", citing Galan et al. | Li, Li & Liao, arXiv:2007.10184 | [FT] of the citing sentence |
| rotating eights lose stability by period doubling at angular momentum about 0.4467 | Kapela & Simo, arXiv:1105.3235, section 3.2 | [FT]; not used in a record |

Note on the Simo preprint: no PostScript interpreter was available, so the text was recovered
from the string operands of the PostScript file. Digits are legible (printed with thin spaces:
"0.0084227247 08 13 1", "0.2980925290 047 50"); the two rotation numbers were then reproduced
independently to 2e-15, which rules out a transcription error.

Conversion done here: with m1 = m2 = 1, Simo's window is m3 in (0.99987943, 1.00004001)
(from his rounded numbers).

[NUM] `validate.py` F:

- the 8-digit literature values close to 3.0e-8 (position) and 3.9e-8 (velocity) after one period;
- Newton refinement with the period held at T = 6.32591398 moves them by at most 3.4e-9 and gives
  closure 3e-15: x1 = 0.9700043566471243, y1 = -0.24308753046758408, v3x = -0.9324073706993297,
  v3y = -0.8647314620091359 (record `bench-figure8-refined`);
- rotation numbers 0.008422724708133 and 0.298092529004749: differences from Simo 1.6e-15 and
  7e-16; multipliers equal the Kapela-Simo enclosures to 1.4e-14; class EE;
- stability window with m1 = m2 = 1 and m3 varied (symmetric family, period held): lower end, where
  the slow pair reaches +1, at m3 = 0.999879110; upper end, a fold where Newton iteration stops
  converging and the slow stability index tends to 2, at m3 = 1.000040301 (last converged stable
  orbit 1.000040300). In Simo's coordinate: dnu_- = -2.3266e-5 and dnu_+ = +0.7756e-5 against his
  -2.32e-5 and +0.77e-5. The agreement is to the digits he quotes (as if truncated, not
  rounded); the differences are 7e-8 and 6e-8.

## 4. Two-body-like limits

**Hierarchical orbits (circular binary plus a distant third body).** Construction in
`generators.hierarchical`: syzygy start with perpendicular velocities in Jacobi vectors; the
two-body estimate (circular speeds, synodic period) is corrected by Newton iteration on
(u, w, T/2) until the configuration is again collinear with perpendicular velocities at T/2,
which makes the orbit exactly relative periodic by the reversing symmetry. Four default records:
(1, 1, 0.01) at separation ratio 5 prograde and retrograde, (1, 0.5, 0.1) at ratio 8, (1, 1, 1)
at ratio 10.

| statement | source | tag |
|---|---|---|
| coplanar prograde hierarchical triples are stable when a_out (1 - e_out) / a_in exceeds about 2.8 [(1 + q_out)(1 + e_out) / sqrt(1 - e_out)]^(2/5), q_out = m3 / (m1 + m2) | Mardling & Aarseth, Mon. Not. R. Astron. Soc. 321 (2001) 398 | [MEM], formula and reference recalled, **not checked** |
| these circular orbits are Poincare's periodic orbits of the first sort and, for equal masses, members of the Broucke-Hadjidemetriou-Henon family | recalled | [MEM] |

The "expected stable" verdict of these four records therefore rests on a recalled empirical
criterion (ratios 5 to 10 against a threshold near 2.8 to 3.3) and on the computation below, not
on a theorem that was read.

[NUM] `validate.py` G: closure up to the stated rotation 2e-15 to 1e-14 (the uncorrected two-body
estimate closes only to 1e-3 ... 6e-3); all four are EE with | |mu| - 1 | below 1e-14; rotation
numbers per relative period (0.098175, 0.098893), (0.081953, 0.082609), (0.047770, 0.047792),
(0.039922, 0.040296). In each orbit the two rotation numbers are close to each other and to
relative_rotation / 2 pi.

**Schubart and Broucke orbits: skipped.**

- Schubart's orbit is collinear with a binary collision twice per period. It cannot be integrated
  with the unregularised equations used here, so no closure check is possible. No starting values
  with a stated stability verdict were read. (Recalled only [MEM]: Henon, Celest. Mech. 15 (1977)
  243, studied its stability.)
- Broucke and Henon orbits: starting values are on the Suvakov-Dmitrasinovic "Three-body Gallery"
  web site (checked [FT]: entry "Broucke A 1", equal masses, period 6.283213, energy -0.854131,
  angular momentum 1.098206, positions and velocities to 10 decimals), but the site states no
  stability, and the original tables (Broucke, Celest. Mech. 12 (1975) 439; Henon, Celest. Mech.
  13 (1976) 267, both [MEM]) were not obtained. The task condition "reliable published starting
  values with stated stability" is not met, so no record was made.

## Method notes

- Floquet multipliers come from the 12 x 12 monodromy matrix of the first-order variational
  equations, multiplied by R(-theta) for relative periodic orbits. The trivial multipliers are
  removed exactly rather than by sorting eigenvalues: restrict to zero centre-of-mass shift and
  momentum (8-D), then to the kernel of dE and dL, then quotient by the time-shift and rotation
  directions. The result is 4 x 4, except at a circular relative equilibrium where time shift and
  rotation coincide and it is 6 x 6 (the extra semi-simple pair +1, +1 is dropped).
- The class comes from the two stability indices rho = mu + 1/mu (roots of rho^2 - A rho + B - 2
  with A = tr M, B = (tr^2 M - tr M^2)/2), not from eigenvalue moduli.
- The variational matrix is checked against central finite differences of the flow on every run
  (`validate.py` A0).
- `flow.py` does not import the campaign library `src/rfi`, so these checks are an independent
  implementation.

## Limits

- Over all 21 records the relative energy drift over one period is at most 1.7e-15 and the
  angular-momentum drift at most 3.6e-15.

- Double precision only. Closure of strongly unstable orbits is limited to about 1e-16 times the
  largest multiplier (3e-9 for the Euler record with multiplier 5e7).
- Classes of elliptic Lagrange records are computed, not quoted.
- The upper end of the figure-eight mass window is located by continuation with step halving and
  a square-root fit, not by solving the fold equations.
- The Wang & Zhou formula is from a recent preprint; here it is confirmed numerically at nine
  eccentricities only.
- Journal versions of the Martinez-Sama-Simo and Simo papers, and the papers of Roberts (2002,
  2007), Danby, Galan et al. and Kapela & Simo (2007) were not read in full.
