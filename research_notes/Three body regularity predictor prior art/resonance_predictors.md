# Prior art, angle 2: resonance-based and frequency-based stability predictors scored against N-body outcomes

Compiled 24 December 2026. Question asked: has a resonance-based or frequency-based test S, computed per
system across a population, already been scored against independent outcomes (ideally held-out)?

This file extends `../Three body stability determinants/stability_criteria.md`; records already verified
there (Wisdom 1980, Chirikov 1979, Laskar & Petit 2017, Petit, Laskar & Boué 2018, Mardling & Aarseth 2001,
Vynatheya et al. 2022, Lalande & Trani 2022, Hayashi et al. 2022/2023) are not repeated.

## How to read the tags

- `FT`: I read the full text (arXiv PDF or publisher PDF, converted with pdftotext) for the passage cited.
- `ABS`: abstract only (arXiv, OpenAlex or publisher).
- `REC`: bibliographic record only (Crossref / OpenAlex / arXiv listing).
- `UNVERIFIED`: not confirmed against a primary record.
- Classes: **(A)** a resonance- or frequency-based quantity computed per system across many systems and
  scored against independent outcomes; **(B)** related but different; **(C)** searched, nothing found.
- Quotation marks enclose text copied from the source.

## Headline

1. **Compact systems of three or more planets: class (A) exists and is mature.** SPOCK (2020) uses a
   "strength over distance-from-resonance" feature and scores it on about 20,000 held-out systems. An
   analytic resonance-overlap lifetime estimate (Petit et al. 2020) was scored on the same hold-out by
   Cranmer et al. (2021) and did poorly. A single frequency-based number (the AMD spectral fraction) was
   scored on a 40% test split of about 20,000 systems by Volk & Malhotra (2024).
2. **Two planets around a star (and the restricted problem): a tested resonance-overlap criterion exists**
   (Deck et al. 2013; Hadden & Lithwick 2018; Ramos et al. 2015), compared with N-body grids by eye. No
   accuracy figure is reported. These criteria have no fitted parameters, so "held-out" does not apply.
3. **Hierarchical triples with comparable masses: partly done.** Mardling (2008, IAU Symp. 246) gives a
   parameter-free resonance-overlap algorithm and compares it with a direct-integration grid for equal
   masses, by eye only. Iwakura, Funato & Makino (2025) score a Fourier-based number on 8,000 equal-mass
   coplanar triples (AUC above 98%), with the threshold chosen on the same data.
4. **Non-hierarchical comparable masses, and catalogues of periodic orbits: nothing found** that predicts
   stable versus unstable from resonance distance and strength, or from a frequency analysis, and scores it.
   The nearest items certify stability orbit by orbit (Hristov et al. 2026; Chen et al. 2026) or classify
   with a neural network on masses (Liao, Li & Yang 2022).
5. **Every tested predictor found here predicts the onset of chaos or survival over a finite time
   (10⁴ to 10⁹ orbits). None claims "regular forever".**

---

## Lead 1. Resonance-overlap criteria tested on populations

### 1.1 Hadden & Lithwick 2018 (how the criterion was tested)

S. Hadden, Y. Lithwick, "A Criterion for the Onset of Chaos in Systems of Two Eccentric Planets",
Astronomical Journal 156(3), 95 (2018). DOI 10.3847/1538-3881/aad32c; arXiv:1803.08510. Crossref + arXiv PDF.
`FT` (Section 3). Record already in the earlier notes; the test details below are new.

- **Predictor.** Resonance "optical depth" τ_res (covering fraction of resonances of all orders); chaos
  predicted where τ_res = 1. No fitted parameter.
- **Outcome it is compared with.** Chaos, measured with MEGNO in REBOUND/WHFast integrations lasting 3000
  orbits. Test-particle maps: "trajectories with tLy > 1300P′ are considered regular". Massive-planet suites:
  chaos "taken to mean MEGNO > 5 after a 3000 orbit integration, though our results are not sensitive to the
  choice of MEGNO threshold". "longer integration runtimes, up to 10⁶ orbits, do not significantly change
  the number of simulations classified as chaotic."
- **Population.** Period-ratio by eccentricity grids (Figures 5 and 6), then "suites of numerical
  simulations with a wide range of planet masses and spacings", equal-mass planets, fixed phases
  (Figures 7 and 8); Figure 8 caption gives masses over [10⁻¹⁰ – 10⁻³] M∗. Grid dimensions are not stated in
  the text I read.
- **Agreement.** Stated in words only: "broadly agrees with the N-body results", "agrees quite well",
  "excellent overall agreement". No accuracy, no confusion matrix.
- **Stated caveats.** "non-chaotic regions extend above the predicted overlap region ... most prominently
  for the first-order 3:2 and 4:3 resonances"; "the curve τres = 1 is not a sharp boundary. A mixture of
  chaotic and regular trajectories is generically expected in regions of marginal resonance overlap and the
  boundary between regular and chaotic phase-space exhibits fractal structure".
- **Class: (B) leaning (A).** Resonance-based, computed over a population, compared with independent
  integrations, but scored by eye, and it predicts chaos over 3000 orbits, not long-term regularity.

### 1.2 Deck, Payne & Holman 2013

K. M. Deck, M. Payne, M. J. Holman, "First-order resonance overlap and the stability of close two-planet
systems", Astrophysical Journal 774(2), 129 (2013). DOI 10.1088/0004-637X/774/2/129; arXiv:1307.8119.
Crossref + arXiv PDF. `FT` (abstract, Section 4 headings and captions).

- First-order resonance overlap for two massive planets on nearly circular orbits. "Numerical integrations
  confirm that the planetary mass ratio has little effect on the structure of the chaotic phase space".
  Lyapunov-time maps are overplotted with predicted resonance widths (Figures 5–6, 10–11).
- "the resonant overlap criterion only predicts the extent of the chaotic zone where ∼all orbits will be
  chaotic". The abstract adds that a criterion for eccentric orbits "likely needs to take into account
  second order resonances".
- No numerical accuracy. **Class (B) leaning (A)**, as 1.1.

### 1.3 Ramos, Correa-Otto & Beaugé 2015 (found during search)

X. S. Ramos, J. A. Correa-Otto, C. Beaugé, "The resonance overlap and Hill stability criteria revisited",
Celestial Mechanics and Dynamical Astronomy 123(4), 453–479 (2015). DOI 10.1007/s10569-015-9646-z;
arXiv:1509.03607. Crossref + arXiv PDF. `FT` (abstract only read).

- Planar circular restricted problem. They "compare their predictions with detailed dynamical maps
  constructed with N-body simulations. We show that the boundary between (Hill) stable and unstable orbits
  is not smooth but characterized by a rich structure generated by the superposition of different
  mean-motion resonances which does not allow for a simple global expression for stability."
- **Class (B).** Restricted problem; visual comparison.

### 1.4 Quillen 2011

A. C. Quillen, "Three-body resonance overlap in closely spaced multiple-planet systems", MNRAS 418(2),
1043–1054 (2011). DOI 10.1111/j.1365-2966.2011.19555.x; arXiv:1106.0156. Crossref + arXiv PDF.
`FT` (abstract only read).

- Overlap of zeroth-order three-body resonances "when interplanetary separation is less than an order unity
  factor times the planet mass to the one quarter power". Diffusion coefficients are "Crudely estimated".
- No population test of its own in the abstract. **Class (B).** Three or more planets.

### 1.5 Petit, Pichierri, Davies & Johansen 2020

A. C. Petit, G. Pichierri, M. B. Davies, A. Johansen, "The path to instability in compact multi-planetary
systems", Astronomy & Astrophysics 641, A176 (2020). DOI 10.1051/0004-6361/202038764; arXiv:2006.14903.
Crossref + arXiv PDF. `FT` (abstract, Section 6 opening).

- Analytic survival time from chaotic diffusion driven by overlapping three-body resonances; initially
  circular, coplanar, three planets. "We obtain an analytical estimate of the survival time consistent with
  numerical simulations over four orders of magnitude for the planet-to-star-mass ratio ε, and 6 to 8 orders
  of magnitude for the instability time."
- Own test: three REBOUND suites at planet masses 10⁻⁷, 10⁻⁵ and 10⁻³ M☉, random initial angles; agreement
  stated in words ("particularly striking for the intermediate case").
- **Independent scoring exists: see 2.4 (Cranmer et al. 2021).** On a generic eccentric hold-out the estimate
  did poorly.
- **Class (A) by virtue of the independent scoring**, for three-planet systems, with a poor result outside
  its design regime.

### 1.6 Tamayo, Murray, Tremaine & Winn 2021

D. Tamayo, N. Murray, S. Tremaine, J. Winn, "A Criterion for the Onset of Chaos in Compact, Eccentric
Multiplanet Systems", Astronomical Journal 162(5), 220 (2021). DOI 10.3847/1538-3881/ac1c6a;
arXiv:2106.14863. Crossref + arXiv PDF. `FT` (abstract, figure captions).

- "the onset of chaos is determined by the overlap of two-body mean motion resonances (MMRs) ... secular
  evolution causes the MMR widths to expand and contract adiabatically, so that the chaotic boundary is
  established where MMRs overlap at their greatest width." Gives a corrected AMD threshold.
- Test: MEGNO maps from REBOUND/WHFast over "a suite of configurations", compared by eye; one figure compares
  the MEGNO map "to instability times measured through integrations lasting up to 10⁷ orbits". Stated
  misfit: "≈ 10% too" [large/small, line truncated in my extract] at wider separations.
- No accuracy figure. **Class (B) leaning (A).** Three or more planets.

### 1.7 Rath, Hadden & Lithwick 2022

J. Rath, S. Hadden, Y. Lithwick, "The Criterion for Chaos in Three-planet Systems", Astrophysical Journal
932(1), 61 (2022). DOI 10.3847/1538-4357/ac5f57; arXiv:2110.02956. Crossref + arXiv PDF. `FT` (abstract).

- "(i) The simplest criterion, which is based on overlapping mean motion resonances (MMR's), only agrees with
  numerical simulations at a very crude level. (ii) Much greater accuracy is attained by considering
  neighboring MMR's that do not overlap. ... (iii) Even greater accuracy is provided by the overlap of
  three-body resonances (3BR's), which accounts for fine-grained structure seen in maps from N-body
  simulations, and also predicts the Lyapunov times. ... (iv) We compare both criteria with high-resolution
  maps of chaos from N-body simulations, and show that they agree at a high level of detail."
- Agreement is by comparison of maps; the body text says the theory "predicts the Lyapunov times to moderate
  accuracy". No classification score. **Class (B) leaning (A).** Three planets.

### 1.8 Lammers, Hadden & Murray 2024 (found during search)

C. Lammers, S. Hadden, N. Murray, "The Instability Mechanism of Compact Multiplanet Systems", Astrophysical
Journal 972(1), 53 (2024). DOI 10.3847/1538-4357/ad5be6; arXiv:2403.17928. Crossref + arXiv PDF.
`FT` (abstract only read).

- "dynamical models that account for small sets of resonant interactions between the planets can accurately
  recover N-body instability times. This points toward a simple physical picture in which a handful of
  three-body resonances, generated by interactions between nearby two-body mean motion resonances, overlap
  and drive chaotic diffusion, leading to instability." They "report an empirical fit to enable quick
  instability time predictions."
- **Class (B).** The predictor is a reduced resonant model that is itself integrated, plus an empirical fit.

### 1.9 Bodart, Petit & Libert 2026 (found during search)

J. Bodart, A. C. Petit, A.-S. Libert, "General AMD-stability criterion for multi-planet systems",
arXiv:2612.22319 (14 December 2026; "Accepted for publication in A&A"). arXiv API. `ABS`.

- "The critical AMD is obtained by minimizing the system's AMD under the resonance overlap constraint, for
  given mass and period ratios. We test the framework on several compact three-planet systems in first-order
  resonance, demonstrating good agreement with numerical results."
- **Class (B).** Tested on "several" systems; no population score in the abstract.

### 1.10 Mardling 2008 (IAU Symposium 246): resonance overlap for general three-body hierarchies

R. A. Mardling, "Resonance, Chaos and Stability in the General Three-Body Problem", Proceedings of the
International Astronomical Union 3(S246), 199–208 (symposium held 2007, published 2008).
DOI 10.1017/S1743921308015615. Crossref + Cambridge Core PDF. `FT` (whole paper).

This is a different item from the Lecture Notes in Physics 760 chapter recorded in the earlier notes
(DOI 10.1007/978-1-4020-8431-7_3, still `REC`).

- **Predictor.** Widths of the [n:1] mean-motion resonances between inner and outer orbits, from explicit
  expressions "which contain no empirical parameters"; the system is deemed unstable when neighbouring
  resonances overlap. The algorithm (their Section 6): "(1) Identify which [n : 1](2) resonance the system
  is near and calculate the distance δσn from that resonance ... (5) ... deem the system unstable if" both
  neighbouring-resonance energies are negative. Stated validity: coplanar, "both m2/m1 > 0.01 and
  m3/m1 > 0.01, or ... at least one of m2/m1 > 0.05 or m3/m1 > 0.05".
- **So this is a distance-against-strength test for comparable-mass hierarchical triples.**
- **Outcome it is compared with.** A grid of equal-mass coplanar systems with initially circular inner
  binaries, over initial period ratio and outer eccentricity. "A dot corresponding to the initial conditions
  is plotted if a direct numerical integration of the three-body equations of motion results in an unstable
  system." Instability is judged by the two-nearby-systems ("ghost") divergence test, the same definition
  used for Mardling & Aarseth 2001.
- **Agreement.** By eye, Figure 4: "The boundary structure is reproduced reasonably well, although the
  boundary itself should be slightly lower, a result of the fact that the resonance overlap criterion does
  not recognize the unstable nature of points near to but outside the separatrix."
- **Stated limits.** With zero initial inner eccentricity the raw widths vanish ("Clearly zero resonance
  width is incorrect!"); the fix is to use the eccentricity induced at the first outer periastron passage
  and the octupole maximum. The algorithm "will sometimes make the opposite mistake (deem an unstable triple
  stable) if the configuration is close to the stability boundary". "An analysis of the success or otherwise
  of this formulation of the stability problem is given in Mardling (2008a, in preparation)."
- **Class (A) in kind, weak in scoring.** One mass ratio (equal), one inner eccentricity, coplanar; no
  accuracy figure; grid size not stated.

### 1.11 Mardling 2013

R. A. Mardling, "New developments for modern celestial mechanics – I. General coplanar three-body systems.
Application to exoplanets", MNRAS 435(3), 2187–2226 (2013). DOI 10.1093/mnras/stt1438; arXiv:1308.0607.
Crossref + arXiv PDF. `FT` (abstract, Section 2.3).

- This paper gives the disturbing-function expansions and resonance widths. It does **not** contain the
  population test. It defers it: "This is thoroughly addressed in Paper II in which stability maps are
  plotted which clearly demonstrate the success of (43) as a predictor of instability using the concept of
  resonance overlap. Simple algorithms are also provided for determining the stability of any moderate-mass
  ratio hierarchical triple."
- **Paper II was not found** (OpenAlex title search "Mardling New developments for modern celestial
  mechanics II": 76 loose hits, none a Paper II; arXiv author search au:Mardling with ti:resonance or
  ti:"celestial mechanics": 8 hits, only Paper I).
- **Class (B)** on its own.

### 1.12 Mushkin & Katz 2020

J. Mushkin, B. Katz, "A simple random walk model explains the disruption process of hierarchical, eccentric
three-body systems", MNRAS 498(1), 665–673 (2020). DOI 10.1093/mnras/staa2492. Crossref + OpenAlex abstract.
`ABS`.

- Comparable-mass hierarchical triples. "By comparing with three-body numerical integrations, we show that
  the evolution and disruption of such systems can be statistically described as a simple random walk
  process in the outer orbit's energy, where the energy exchange per pericenter passage (step size) is
  calculated from the initial conditions." It is "demonstrated to reproduce the statistical evolution of
  numerical ensembles without fitting parameters", and "provides a characteristic lifetime, instead of
  answering the binary question (stable/unstable)".
- **Class (B).** Not resonance- or frequency-based; statistical lifetimes of ensembles, not a per-system
  verdict.

### 1.13 Iwakura, Funato & Makino 2025 (found during search)

R. Iwakura, Y. Funato, J. Makino, "A new approach for predicting the stability of hierarchical triple
systems. I. Coplanar cases", Publications of the Astronomical Society of Japan 77(5), 985–995 (2025).
DOI 10.1093/pasj/psaf074; arXiv:2505.10076. Crossref + arXiv PDF. `FT` (Sections 2.1, 3.1, 3.3).

- **Population.** Equal masses (m1 = m2 = m3 = 0.5 M☉), coplanar, e_in = 0.5, e_out = 0.25 fixed; four
  values of Q near the Mardling–Aarseth limit for each of prograde and retrograde; outer argument of
  periapsis and both mean anomalies sampled on a 10 × 10 × 10 grid: "4×10×10×10 = 4000 initial conditions
  for prograde orbits, and 4000 initial conditions for retrograde". Integrated up to 10⁹ inner periods.
- **Predictor.** Fourier transform of the semi-major-axis ratio over "the first 1000 inner orbital periods"
  (abstract). The number used is the share of power below the fundamental frequency ("the sum of the power
  of frequencies lower than this fundamental frequency ... as a ratio to the total power of all peaks").
  Small ratio means stable.
- **Score.** "The AUC is over 98% for distinguishing systems stable for more than 10⁶ Pin, and over 99% for
  identifying systems stable for more than 10⁷ Pin." At the threshold that maximises the F-measure,
  "Accuracy is very high, 0.98–0.99"; for the stable class "the precision is around 0.9 and recall rate is
  around 0.7 ... because 95–97% of the systems are unstable."
- **Not held-out.** "We chose the value of the threshold so that the F-measure is the maximum" on the same
  8,000 systems; no train/test split is described in the passages read. The frequency cut-offs (0.09 and
  0.16) were also set from the same runs.
- **What it is not.** It is not computed from initial conditions; it needs a 1000-period integration. It is
  not a resonance-distance-against-strength formula. The authors attribute the peaks to "mean-motion or
  secular resonances" only in passing.
- **Class (A) in kind for one narrow slice** (equal mass, coplanar, two fixed eccentricities), in-sample.
  This is the closest existing item to "a frequency-based number scored across a population of
  comparable-mass triples".

### 1.14 "Zhang, Naoz & Will 2023 or similar updated triple criteria"

Not found. arXiv author search au:Naoz AND au:Will AND abs:stability returned 4 hits, none a triple
stability criterion by Zhang, Naoz & Will. Updated triple criteria that do exist and are already in the
earlier notes: Vynatheya et al. 2022, Hayashi et al. 2022/2023, Tory et al. 2022. One further record seen
by title only: T. Hayashi, A. A. Trani, Y. Suto, "Stability of hierarchical triples comprising a central
massive body and a tight binary: the effect of inner and outer eccentricities on the binary breakup
condition", arXiv:2409.06253 (`REC`).

---

## Lead 2. Frequency-map, NAFF and short-integration predictors across catalogues

### 2.1 Tamayo et al. 2020 (SPOCK): feature list and feature importance

Record in the earlier notes (PNAS 117(31), 18194–18205; DOI 10.1073/pnas.2001258117; arXiv:2007.06521).
`FT` (Table 1, Sections 2C and 3A–3C) read again for this question.

- **The resonance feature is a strength divided by a distance from resonance.** "For each adjacent planet
  pair, we also search for the strongest j:j-k MMR within 3% of the pair's period ratio, and record its
  non-dimensionalized strength, s = sqrt((m_i + m_{i+1})/M⋆) · (e₋/e_cross)^{k/2} / [(j n_{i+1} − (j−k) n_i)/n_i]"
  (their Eq. 4). "we store its median value over the short integration as MMRstrengthnear and
  MMRstrengthfar."
- **Table 1, features "ranked by their relative importance"** (feature, description, importance):
  EMcrossnear, "Initial orbit-crossing e− value", 6844; MMRstrengthnear, "Median strength of nearest MMR",
  6568; MMRstrengthfar, 6392; EPstdnear, "Stdev of e+ mode", 6161; EMfracstdfar, "Stdev of e− mode /
  EMcross", 5815; EMfracstdnear, 5509; EMcrossfar, 5077; EPstdfar, 5009; MEGNOstd, "Stdev of chaos
  indicator", 4763; MEGNO, "Chaos indicator", 4350.
- So the two analytic resonance-strength features rank second and third of ten, and the two MEGNO features
  rank last. The authors' own caution: "While the feature importances are close enough that one should not
  overinterpret their relative values, it is clear that the resonant features are providing important
  dynamical information."
- **Held-out scoring.** "We adopt an 80%-20% train-test split"; "Using a holdout test set of ≈ 20,000
  integrations". ROC-AUC on the resonant hold-out: N-body 0.99, SPOCK 0.95, MEGNO 0.87, AMD 0.74, Hill 0.72.
  "At an FPR of 10%, SPOCK correctly classifies 85% of stable systems, MEGNO 49%, AMD 36%, and Hill 30%."
  On the random (non-resonant) set: SPOCK AUC 0.98, MEGNO 0.95, AMD 0.92, Hill 0.82; "At an FPR of 10%,
  N-body correctly classifies 99.8% of systems, SPOCK 94%, MEGNO 87%, AMD 74% and Hill 39%."
- **On MEGNO alone as a predictor:** "55% of the systems with MEGNO values consistent with being regular
  (non-chaotic) were, in fact, unstable." A short chaos indicator does not certify long-term stability.
- **Out-of-distribution failure the authors report:** for one Kepler-307 test "the FPR is 87%".
- **Scope.** Star plus three or more planets, mass ratios 10⁻⁷ to 10⁻⁴, stability over 10⁹ orbits, features
  taken from a 10⁴-orbit integration (not from initial conditions alone).
- **Class (A).** A resonance-strength-over-distance quantity, per system, across about 100,000 systems,
  scored on about 20,000 unseen ones. Different problem class from the three-body problem.

### 2.2 Tamayo et al. 2016 (precursor)

D. Tamayo, A. Silburt, D. Valencia, K. Menou, M. Ali-Dib, C. Petrovich, C. X. Huang, H. Rein, "A machine
learns to predict the stability of tightly packed planetary systems", Astrophysical Journal Letters 832(2),
L22 (2016). DOI 10.3847/2041-8205/832/2/L22. OpenAlex record + abstract. `ABS`.

- "training an XGBoost machine-learning algorithm on physically motivated features yields an accurate
  classifier of stability in packed systems" over 10⁷ orbits. Feature list not checked. **Class (B)/(A)
  undetermined.**

### 2.3 Lam & Kipping 2018 (three bodies: binary plus planet)

C. Lam, D. M. Kipping, "A machine learns to predict the stability of circumbinary planets", MNRAS 476(4),
5692–5697 (2018). DOI 10.1093/mnras/sty022. OpenAlex record + abstract. `ABS`.

- The classical polynomial criterion "is unable to capture islands of instability introduced by mean motion
  resonances, causing the accuracy of the criterion to approach that of a random coin-toss when close to the
  boundary"; a deep neural network trained on REBOUND runs has accuracy that "never drops below 86 per
  cent". **Class (B).** Learned from initial conditions, not a resonance formula; planet is low mass.

### 2.4 Cranmer et al. 2021: an analytic resonance-overlap estimator scored on a hold-out

M. Cranmer, D. Tamayo, H. Rein, P. Battaglia, S. Hadden, P. J. Armitage, S. Ho, D. N. Spergel, "A Bayesian
neural network predicts the dissolution of compact planetary systems", PNAS 118(40), e2026053118 (2021).
DOI 10.1073/pnas.2026053118; arXiv:2101.04117. Crossref + arXiv PDF. `FT` (abstract, Table 1).

- Model "trained directly from short N-body time series of raw orbital elements"; no hand-built resonance
  features. Trains "on 60% of our ≈ 100,000 training examples", tests on "the holdout test dataset of
  ≈ 20,000 examples not seen during" training.
- **Table 1** ("Statistical summaries of each estimator applied to a holdout test portion of the resonant
  dataset, and all of the random dataset"), columns RMSE (dex) and classification accuracy (AUC):
  - Resonant: Obertas et al. (2017) 2.12, 0.628; **Petit et al. (2020) 3.22, 0.530**; Tamayo et al. (2020)
    1.48, 0.946; modified Tamayo+20 0.99, 0.946; "Ours" 1.02, 0.952; theoretical limit 0.43, 0.992.
  - Random: Obertas 2.41, 0.721; **Petit et al. (2020) 3.09, 0.517**; Tamayo et al. (2020) 1.24, 0.949;
    "Ours" 1.20, 0.939; theoretical limit 0.44, 0.989.
- The authors on analytic estimates: "such analytical estimates perform poorly in the generic eccentric case
  where the effects of 2-body MMRs are dominant".
- **Why this matters here.** It is a direct, published instance of an analytic resonance-overlap predictor
  scored on unseen systems. Outside the circular regime it was designed for, its AUC is close to 0.5.
- **Class (A)** for the scoring of Petit et al. 2020; **(B)** for the neural network itself.

### 2.5 Volk & Malhotra 2020 and 2024: the spectral fraction

K. Volk, R. Malhotra, "Dynamical Instabilities in Systems of Multiple Short-period Planets Are Likely Driven
by Secular Chaos: A Case Study of Kepler-102", Astronomical Journal 160(3), 98 (2020).
DOI 10.3847/1538-3881/aba0b0; arXiv:2003.05040. Crossref + arXiv PDF. `FT` (abstract, Section 4).

- Spectral fraction: the fraction of frequencies in the power spectrum of a short integration
  ("∼ 5 × 10⁶ orbits") above a power threshold. "We find a rather sharp transition at a spectral fraction of
  0.01: below this value all of the cases are stable for the full 5 × 10⁹ orbital periods of the long
  simulations; above this value, survival times generally decrease."
- No classification score in this paper. **Class (B) leaning (A).**

K. Volk, R. Malhotra, "Differences between Stable and Unstable Architectures of Compact Planetary Systems",
Astronomical Journal 167(6), 271 (2024). DOI 10.3847/1538-3881/ad3de5; arXiv:2404.06567. Crossref + arXiv
PDF. `FT` (abstract, Section 5 and Table 1).

- "We propagated 21,400 simulated planetary systems up to 5 billion orbits of the innermost planet;
  approximately 13% of these simulations ended in a planet-planet collision".
- Gradient-boosting classifier on "∼ 20000 simulations, of which ∼ 2000 were unstable"; "a training set
  consisting of 60% of the simulations and a testing set of the remaining 40%".
- **Table 1** (PPV, TPR, ROC-AUC for predicting instability): amd spectral fraction alone 0.65, 0.54, 0.75;
  average period ratio alone 0.83, 0.47, 0.73; both 0.79, 0.67, 0.82; plus average Δ and mass CV 0.80, 0.69,
  0.84; plus additional features 0.81, 0.78, 0.88.
- "Including our assessment of whether planets in these systems are in, near, or not near MMRs does not
  change the classifier's performance in these metrics."
- **Class (A).** A single frequency-content number per system, scored on unseen systems. Three or more
  planets; modest accuracy alone (AUC 0.75); needs a 5 × 10⁶-orbit integration.

### 2.6 Frequency-map analysis as a chaos indicator on populations

- F. Marzari, "Dynamical behaviour of multiplanet systems close to their stability limit", MNRAS 442(2),
  1110–1116 (2014). DOI 10.1093/mnras/stu929. OpenAlex record + abstract. `ABS`. Two and three planets:
  "The evolution of a large number of systems is numerically computed and their dynamical behaviour is
  investigated with the frequency map analysis as chaos indicator. ... frequent cases of stable chaos are
  found in the proximity of the Hill limit." Used as a diagnostic, not scored as a predictor. **Class (B).**
- M. Stalport, J.-B. Delisle, S. Udry, E. C. Matthews, V. Bourrier, A. Leleu, "A general stability-driven
  approach for the refinement of multi-planet systems", Astronomy & Astrophysics 664, A53 (2022).
  DOI 10.1051/0004-6361/202142809. OpenAlex record + abstract. `ABS`. NAFF frequency drift as a "fast chaos
  indicator"; "a general procedure to calibrate the NAFF indicator on any multi-planet system"; "We validate
  the calibration approach by a comparison with long integrations performed on HD 202696." Validation on one
  system, applied to four. **Class (B).**
- P. Robutel (Crossref and OpenAlex list one author; usually cited as Robutel & Laskar), "Frequency Map and
  Global Dynamics in the Solar System I: Short Period Dynamics of Massless Particles", Icarus 152(1), 4–28
  (2001). DOI 10.1006/icar.2000.6576. `REC`; second author not confirmed from the metadata; content not
  read. Test particles in the Solar System: a global map, not a scored predictor (statement from the title
  only).
- F. Marzari, H. Schöll, P. Tricarico, "Frequency map analysis of the 3/1 resonance between planets b and c
  in the 55 Cancri system", A&A 442, 359 (2005), DOI 10.1051/0004-6361:20053164; and "A numerical study of
  the 2:1 planetary resonance", A&A 453, 341 (2006), DOI 10.1051/0004-6361:20054655. `REC` (OpenAlex only).
  Single-system or single-resonance studies by title.
- Correia et al. stability maps: not checked. `UNVERIFIED`.
- Bailey, Gilbert & Fabrycky 2022: not found by title search. `UNVERIFIED`.
- Yee, Tamayo, Hadden & Winn, "How Close are Compact Multiplanet Systems to the Stability Limit?",
  Astronomical Journal 162(2), 55 (2021), DOI 10.3847/1538-3881/ac00a9 (`ABS`): applies SPOCK to observed
  systems; not a new predictor. Doty, Weiss, He & Petit, arXiv:2501.06358 (`ABS`): SPOCK on 126 systems;
  "characteristic eccentricities are approximately 20% of the eccentricities necessary for two-body
  mean-motion resonance overlap".

**Answer to the lead's question.** Yes: short-integration frequency or chaos measures are used as predictors
of long-term stability and scored on held-out systems, for compact systems of three or more planets (SPOCK,
Volk & Malhotra 2024), and in-sample for equal-mass coplanar triples (Iwakura et al. 2025). None of these is
computed from initial conditions alone.

---

## Lead 3. Non-hierarchical problem and periodic-orbit catalogues

### 3.1 Trani, Leigh, Boekholt & Portegies Zwart 2024

A. A. Trani, N. W. C. Leigh, T. C. N. Boekholt, S. Portegies Zwart, "Isles of regularity in a sea of chaos
amid the gravitational three-body problem", Astronomy & Astrophysics 689, A24 (2024).
DOI 10.1051/0004-6361/202449862; arXiv:2403.03247. Crossref + arXiv PDF. `FT` (abstract; keyword scan of
the body).

- "Using three-body simulations performed with the accurate, regularized code tsunami, we established
  criteria for identifying regular trajectories"; "regular trajectories occupy a significant fraction of the
  phase space, ranging from 28% to 84% depending on the initial setup".
- A scan of the full text for "frequenc", "KAM", "quasi-periodic", "resonance overlap" found only the phrase
  "democratic resonance" (a different usage). The regular regions are found by integration, not predicted.
- **Class (B).** Brute force; no resonance or frequency predictor.

### 3.2 Hristov, Hristova & Tanikawa 2026

I. Hristov, R. Hristova, K. Tanikawa, "An extensive search for stable periodic orbits of the equal-mass zero
angular momentum three-body problem", New Astronomy 125, 102528 (2026). DOI 10.1016/j.newast.2026.102528;
arXiv:2510.22802 (26 October 2025). Crossref + arXiv PDF. `FT`.

- **How the four stability regions are characterised.** By brute-force decay times on a grid, then by which
  known orbit generates each region, then by syzygy pattern: "The yellow regions correspond to the points
  from the grid with a size 2⁻⁹ for which t*decay > 10000." "The largest region is generated by the Schubart
  and S orbits (377 i.c.s). We have one region generated by the Figure-8 orbit (346 i.c.s) and one region
  generated by the Broucke orbit (101 i.c.s). We also have a small intermediate region ... with 147 i.c.s."
  "the solutions from each region are characterized by a certain pattern in their syzygy sequences."
- **A resonance check is applied across the whole catalogue, but only to orbits already known to be
  linearly stable.** "The non-resonance condition states that we have no resonances of order 4 or less, i.e.
  there is no nonzero integer vector solution (k0, k1, k2) to the linear equation k1ω1 + k2ω2 = k0 having
  0 < |k1| + |k2| ≤ 4". Result: "All i.c.s satisfy it." "Checking of the twist condition remains for future
  work."
- **No predictive rule.** The check is a necessary condition for a KAM theorem, passed by all 971, so it
  discriminates nothing in this sample. Nothing predicts which periodic orbits are stable. The stability
  angles ω1, ω2 are published "with 40 correct digits", which is the raw material a resonance-distance test
  would need.
- **Class (B).**

### 3.3 Chen, Chen, Liang & Yuille 2026 (found during search; posted two days before this note)

Y. Chen, Y. Chen, K. Liang, A. Yuille, "Linear and KAM stability of spatial three-body orbits, and their
continuation to unequal masses", arXiv:2612.37210v1 (22 December 2026; "Comments welcome"; not peer
reviewed). arXiv API + PDF. `FT` (abstract and scattered passages; not read in full).

- "a computer-assisted framework for proving the existence, linear stability, and Kolmogorov-Arnold-Moser
  (KAM) stability of periodic solutions to the spatial 3BP." "we reassess 185 spatial periodic solutions
  suggested to exist and be numerically stable in the catalogue of Li and Liao (2026), rigorously establish
  existence in every case, yet find that 75 are linearly unstable "false positives", with some instabilities
  so weak that their characteristic growth times exceed trillions of orbital periods." "Together, these
  results yield a catalog of 154 inequivalent stable spatial periodic orbits."
- The KAM step is exactly a small-divisor-plus-twist test at each orbit: "the 128 nonresonance conditions
  are checked with exact" arithmetic [line truncated], and the twist matrix determinant is enclosed.
- **Their statement on what a failed test means:** "The lemma is a sufficient criterion. A failed enclosure
  of a small divisor or a twist determinant gives no evidence by itself of nonlinear instability."
- On weak instability: "Among the 74 unstable representatives, |λ| − 1 is below 10⁻⁵ in 54 cases, below
  10⁻¹⁰ in 37 and below 10⁻²⁰ in 21. ... This is a time scale of the linearised dynamics. It does not
  predict when a finite perturbation will lead to escape."
- **Class (B), and the closest item in the periodic-orbit regime.** It certifies "regular nearby, forever"
  orbit by orbit across a catalogue using non-resonance and twist. It is a proof per orbit, not a predictor
  scored on unseen orbits, and it says explicitly that failing the test predicts nothing.
- The Li & Liao 2026 spatial catalogue (10,059 orbits, 1,504 equal-mass, 185 flagged stable) is known here
  only `via Chen et al. [FT]`.

### 3.4 Dmitrašinović, Hudomal, Shibayama & Sugita 2018

V. Dmitrašinović, A. Hudomal, M. Shibayama, A. Sugita, "Linear stability of periodic three-body orbits with
zero angular momentum and topological dependence of Kepler's third law: a numerical test", Journal of
Physics A: Mathematical and Theoretical 51(31), 315101 (2018). DOI 10.1088/1751-8121/aaca41;
arXiv:1705.03728. Crossref + arXiv PDF. `FT` (abstract, Section IV headings).

- The rule they propose and test links **period to topology**, not stability to anything: "the recently
  proposed linear relationship between the scale-invariant period Ts.i. = T|E|^{3/2}, and the topology of an
  orbit, on several hundred planar Newtonian periodic three-body orbits."
- On stability: "21 orbits are linearly stable, which includes all of the progenitors. This is consistent
  with the Birkhoff-Lewis theorem, which implies existence of infinitely many periodic orbits for each
  stable progenitor". Footnote: "Only roughly one out of ten of the newly discovered orbits are linearly
  stable".
- So the only stability regularity stated is an observation: the shortest-period orbit of each of the ten
  sequences (six distinct progenitors) is linearly stable. No rule says which longer orbits are stable.
- **Class (B).**

### 3.5 Liao, Li & Yang 2022 (found during search)

S. Liao, X. Li, Y. Yang, "Three-body problem — From Newton to supercomputer plus machine learning", New
Astronomy 96, 101850 (2022). DOI 10.1016/j.newast.2022.101850; arXiv:2106.11010. Crossref + arXiv PDF.
`FT` (abstract, Section on stability).

- Within one family of relatively periodic orbits continued in the masses: "there are 16739 linearly stable
  periodic orbits among the 35895 computer-generated periodic orbits" (second case). "We can give an ANN
  classifier model to classify the periodicity and stability of the orbits for arbitrary" masses [line
  truncated]. Test-set confusion matrix, second case: 846 of 852 stable orbits and 943 of 946 unstable
  orbits correctly labelled (rows as printed: 846/1/5 and 1/943/2).
- **Class (B).** This is a predictor across a catalogue scored on unseen cases, but the inputs are the two
  mass values within one orbit family (interpolating a two-dimensional stability map). No resonance or
  frequency content.

### 3.6 Other machine-learning items seen (not resonance-based)

- T. F. L. L. Pinheiro, R. Sfair, G. Ramon, "Machine-learning approach for mapping stable orbits around
  planets", A&A 693, A246 (2025). DOI 10.1051/0004-6361/202451831. `ABS`. Star–planet–test particle, 10⁵
  simulations, stability over 10⁴ planet periods, XGBoost accuracy 98.48%. **(B)**.
- N. Payot, M. Pasquato, A. A. Trani, Y. Hezaveh, L. Perreault-Levasseur, "Active learning meets fractal
  decision boundaries: a cautionary tale from the Sitnikov three-body problem", arXiv:2311.18010 (NeurIPS
  2023 workshop). `ABS`. "we showcase an AL failure when predicting the stability of the Sitnikov three-body
  problem ... We link this failure to the fractal nature of our classification problem's decision
  boundary." **(B)**.
- A. F. Asl, D. F. Mota, D. Fremstad, F. Rahimi, "Predicting the final states of binary-single scattering
  with machine learning", arXiv:2607.16763 (submitted to A&A). `ABS`. 5.8 million scatterings, XGBoost;
  "prediction failures concentrate near chaotic boundaries"; "all models fail to generalize to new
  datasets". **(B)**.
- F. Crespo, J. F. Palacián, E. A. Turner, P. Yanguas, "The orbital architecture of 14 Herculis system as a
  KAM-stable three-body configuration", arXiv:2611.23033. `ABS`. One system; analytic KAM under
  "smallness, non-resonance, and non-degeneracy conditions". **(B)**.
- M. Cacciola, "Physics-based Machine Learning for quantifying the chaos in the gravitational three-body
  problem", University of Padova thesis (2024). `REC` (OpenAlex title only). Not read.

---

## Lead 4. Targeted arXiv searches, 2019–2026

See "Queries logged". Five of the seven first-round queries returned zero hits. The non-zero ones surfaced
Lammers et al. 2024, Bodart et al. 2026, Iwakura et al. 2025, Chen et al. 2026 and Hristov et al. 2026, all
recorded above. No hit proposes or tests a resonance-distance-against-strength predictor for non-hierarchical
comparable-mass motion or for a periodic-orbit catalogue.

---

## Regime-by-regime verdict

| Regime | Tested resonance- or frequency-based predictor found? | Best evidence | Reported accuracy | Held-out? |
|---|---|---|---|---|
| Test particle or two planets around a star | Yes, resonance overlap | Wisdom 1980 (earlier notes); Deck et al. 2013; Hadden & Lithwick 2018; Ramos et al. 2015 | Words only: "broadly agrees"; "not a sharp boundary" | Not applicable (no fitted parameters); compared with N-body/MEGNO grids by eye |
| Compact systems, three or more planets | **Yes, class (A)** | SPOCK 2020 (resonance strength over distance as features); Cranmer et al. 2021 scoring Petit et al. 2020; Volk & Malhotra 2024 spectral fraction | SPOCK AUC 0.95 (resonant) and 0.98 (random); Petit et al. estimate AUC 0.530 and 0.517, RMSE 3.22 and 3.09 dex; spectral fraction alone AUC 0.75, with other features 0.88 | Yes: ≈ 20,000 unseen systems (SPOCK, Cranmer); 40% test split (Volk & Malhotra) |
| Hierarchical triples, comparable masses | Partly | Mardling 2008 IAU (parameter-free overlap algorithm versus equal-mass grid); Iwakura et al. 2025 (Fourier low-frequency power ratio, 8,000 equal-mass coplanar triples) | Mardling: "reproduced reasonably well", no figure. Iwakura: AUC > 98% (stable > 10⁶ P_in), accuracy 0.98–0.99, precision ≈ 0.9 and recall ≈ 0.7 for the stable class | Mardling: not applicable, by eye. Iwakura: no, threshold tuned on the same runs; one mass ratio, fixed eccentricities, coplanar |
| Non-hierarchical, comparable masses | **None found** | Trani et al. 2024 maps regular regions by integration only | — | — |
| Periodic-orbit catalogues | **None found** as a scored predictor | Hristov et al. 2026 (order ≤ 4 non-resonance check, all 971 stable orbits pass); Chen et al. 2026 preprint (rigorous non-resonance plus twist for 154 spatial orbits); Liao, Li & Yang 2022 (neural network on masses, not resonance-based) | Liao et al.: 846/852 stable and 943/946 unstable correct on the test set | Liao et al.: yes, but inputs are masses within one family |

Three qualifications that apply to every "Yes" row:

1. **The outcome is never "regular forever".** It is chaos within 3000 orbits (Hadden & Lithwick), divergence
   of a nearby system (Mardling), or survival to 10⁶–10⁹ orbits (SPOCK, Volk & Malhotra, Iwakura).
2. **Chaos and instability are different outcomes.** SPOCK: "55% of the systems with MEGNO values consistent
   with being regular (non-chaotic) were, in fact, unstable"; Marzari 2014 reports "frequent cases of stable
   chaos".
3. **The scored predictors that work use a short integration**, not initial conditions alone (SPOCK 10⁴
   orbits; spectral fraction 5 × 10⁶ orbits; Iwakura 1000 inner periods). The predictors that use initial
   conditions alone (overlap criteria) are the ones scored only by eye, or scored and found weak (Petit et
   al. 2020 on the SPOCK hold-out).

What this means for the "possibly new" claim: "S used as a predictor across a whole catalogue, tested on
unseen cases" is **not new as a method** (SPOCK does it with a strength-over-distance feature) and **not new
for hierarchical equal-mass triples in kind** (Mardling 2008; Iwakura et al. 2025). It **was not found** for
(i) non-hierarchical comparable-mass motion, (ii) periodic-orbit catalogues with a stable-versus-unstable
score, and (iii) any regime with held-out scoring of a predictor computed from initial conditions or from the
orbit's own frequencies for comparable masses. This is the result of the searches logged below, not a proof
of absence.

---

## Corrections to the brief

1. **Mardling 2013 does not contain the tested criterion.** It gives the expansions and resonance widths and
   defers the stability maps to a "Paper II", which I could not find. The population comparison is in
   Mardling's IAU Symposium 246 paper, "Resonance, Chaos and Stability in the General Three-Body Problem"
   (DOI 10.1017/S1743921308015615), a different item from the Lecture Notes in Physics 760 chapter named in
   the brief ("Resonance, chaos and stability: the three-body problem in astrophysics"), whose content
   remains unread.
2. **The Mardling test is by eye and for one configuration family** (equal mass, coplanar, initially circular
   inner binary). There is no accuracy figure.
3. **Hadden & Lithwick 2018 report no numerical agreement.** Indicator: MEGNO (> 5 after 3000 orbits, or
   Lyapunov time < 1300 periods). Agreement is stated in words.
4. **SPOCK: yes, the analytic resonance-strength features are among the most important** (ranks 2 and 3 of
   10; MEGNO features rank 9 and 10), with the authors' caution that the importances are close. Its
   resonance feature has exactly the "strength divided by distance from resonance" form.
5. **Cranmer et al. 2021 use no resonance features**; the relevant content is its Table 1, which scores
   Petit et al. 2020 on the hold-out. Crossref lists eight authors (Cranmer, Tamayo, Rein, Battaglia,
   Hadden, Armitage, Ho, Spergel).
6. **"Volk & Malhotra 2024 or similar"** is Volk & Malhotra 2024, AJ 167, 271, "Differences between Stable
   and Unstable Architectures of Compact Planetary Systems". The predictor is the "amd spectral fraction".
7. **"Robutel & Laskar 2001"**: full title is "Frequency Map and Global Dynamics in the Solar System I:
   Short Period Dynamics of Massless Particles"; Crossref and OpenAlex list P. Robutel alone.
8. **"Zhang, Naoz & Will 2023"** and **"Bailey, Gilbert & Fabrycky 2022"**: not found.
9. **Hristov, Hristova & Tanikawa**: arXiv posting is 26 October 2025; journal publication is New Astronomy
   125, 102528 (2026).
10. **Mushkin & Katz 2020 is not a resonance criterion**; it is a random walk in the outer orbit's energy
    giving lifetimes, not a stable/unstable verdict.
11. **Dmitrašinović et al. 2018** propose a period–topology rule, not a stability rule.

---

## Queries logged

arXiv API (`export.arxiv.org/api/query`; searches metadata and abstracts, not full text), all restricted to
submittedDate 2019-01-01 to 2026-12-31 unless noted. Run 24 December 2026.

| # | Query | Hits |
|---|---|---|
| Q1 | all:"resonance overlap" AND all:"three-body" AND all:"equal mass" | 0 |
| Q2 | all:KAM AND all:"three-body" AND all:"machine learning" | 0 |
| Q3 | all:"frequency analysis" AND all:"periodic orbits" AND all:"three-body problem" AND all:stability | 0 |
| Q4 | all:"small divisors" AND all:stability AND (all:triple OR all:"three-body") | 0 |
| Q5 | all:chaos AND all:"hierarchical triple" AND all:resonance | 1 (Stone & Leigh 2019, statistical solution; not relevant) |
| Q6 | abs:"three-body" AND abs:"periodic orbits" AND abs:stability AND (abs:predict OR abs:predictor OR abs:classifier) | 5, none relevant |
| Q7 | abs:"resonance overlap" AND (abs:triple OR abs:triples) | 0 |
| Q8 | abs:"resonance overlap" AND abs:"three-body" | 5 (Bodart et al. 2026; Lammers et al. 2024; Doty et al. 2025; two not relevant) |
| Q9 | abs:"frequency map" AND abs:"three-body" | 0 |
| Q10 | abs:"three-body problem" AND (abs:"machine learning" OR abs:"neural network") AND (abs:chaos OR abs:chaotic OR abs:regular) | 10 (Payot et al. 2023; Asl et al. 2026; rest are trajectory emulators) |
| Q11 | au:Naoz AND au:Will AND abs:stability (no date limit) | 4, none the sought paper |
| Q12 | ti:stability AND (ti:triple OR ti:triples) AND (abs:criterion OR abs:criteria) | 5 (Iwakura et al. 2025; Hayashi et al. 2024; Hayashi et al. 2023; Vynatheya et al. 2022; Lepp & Martin 2026) |
| Q13 | abs:KAM AND abs:"three-body" AND abs:"periodic orbits" | 5 (Chen et al. 2026; Hristov et al. 2025; Crespo et al. 2026; two not relevant) |

Note on Q5: the brief's phrase was "onset of chaos"; the query run used the single word chaos, which is
broader.

Web search (general engine, four queries): (a) resonance overlap criterion, hierarchical triple stars,
comparable masses, tested against N-body; (b) equal-mass three-body regular versus chaotic regions from
resonance or frequency analysis; (c) machine learning to predict stability of periodic orbits in the
three-body catalogue; (d) "spectral fraction" stability predictor. These surfaced the Mardling IAU paper,
Ramos et al. 2015, Trani et al. 2024, Liao et al. 2022, Pinheiro et al. 2025 and Volk & Malhotra 2024. Hit
counts are not available for this engine.

OpenAlex title searches were used for record look-up only.

---

## Not verified

- **Mardling 2008, Lecture Notes in Physics 760 chapter**: content unread (paywalled). It may contain more
  on tests than the IAU paper.
- **Mardling "Paper II" and "Mardling 2008a, in preparation"**: not found; I cannot say they do not exist
  under another title.
- **Grid sizes** for Hadden & Lithwick 2018, Deck et al. 2013 and Mardling 2008: not stated in the passages
  read.
- **Read only in part**: Deck et al. 2013, Petit et al. 2020, Tamayo et al. 2021, Rath et al. 2022, Quillen
  2011, Ramos et al. 2015, Lammers et al. 2024, Trani et al. 2024, Liao et al. 2022, Dmitrašinović et al.
  2018, Chen et al. 2026, Iwakura et al. 2025 (whether any held-out check appears outside Sections 2–3.3
  was not confirmed). Two quotations above are marked as truncated by the text extraction.
- **Abstract only**: Mushkin & Katz 2020, Tamayo et al. 2016, Lam & Kipping 2018, Marzari 2014, Stalport et
  al. 2022, Yee et al. 2021, Pinheiro et al. 2025, Bodart et al. 2026, Payot et al. 2023, Asl et al. 2026,
  Crespo et al. 2026, Doty et al. 2025.
- **Record only or unverified**: Robutel (& Laskar) 2001 authorship and content; Marzari, Schöll & Tricarico
  2005/2006; Correia et al.; Bailey, Gilbert & Fabrycky 2022; Zhang, Naoz & Will 2023; Cacciola 2024 thesis;
  Hayashi, Trani & Suto arXiv:2409.06253; Li & Liao 2026 spatial catalogue (known only through Chen et al.).
- **Chen et al. 2026 is a two-day-old preprint**, not peer reviewed; its counts are the authors' claims.
- **ADS was not searched** (no token; the abstract page redirected to a script-rendered site). Full-text
  search engines (ADS full text, Google Scholar) could surface items that arXiv metadata search misses,
  especially conference papers and theses.
- **Citation chasing was not done**: I did not list the papers citing Mardling 2008, Hadden & Lithwick 2018,
  Trani et al. 2024 or Hristov et al. 2026, which is the most likely place for an unseen comparable-mass
  resonance predictor to appear.
- **Languages and venues**: English-language arXiv and journal literature only. The Russian-language work of
  Orlov, Martynova, Rubinov and colleagues on stability regions (cited by Hristov et al.) was not examined.
