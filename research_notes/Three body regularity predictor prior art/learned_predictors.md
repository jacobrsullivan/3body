# Learned and data-driven predictors of regular versus chaotic (stable versus unstable) three-body motion: prior art

Prior-art search, angle 3 of 3, run 24 Dec 2026. Question: has anyone already built a predictor of
"regular forever" (or a finite-time proxy) that is trained on some orbits and scored on unseen ones, for the
general three-body problem or its periodic-orbit catalogues, including by machine learning?

**Tags.** `FT` full text opened and the quoted passage read. `ABS` abstract read on a primary record
(Crossref, arXiv, OpenAlex/publisher abstract). `REC` bibliographic record only. `UNVERIFIED` seen only in
a search-engine summary or not openable. `PREPRINT` not refereed.
Papers already recorded in `../Three body stability determinants/stability_criteria.md` and
`../Three body integrability literature update/*.md` are cited by name only and were not re-verified.

**Classes.** (A) predictor of regular-forever / KAM-type stability, or a finite-time proxy, scored on
held-out orbits of the general three-body problem or its periodic-orbit catalogues. (B) related, but
another problem class or no held-out scoring. (C) searched, nothing found.

## Headline

1. **One class-A item exists, and the brief under-described it.** Liao, Li & Yang (2022), §3, trains a
   neural-network classifier of *linear stability and periodicity* on general-problem periodic orbits and
   reports held-out test accuracy of 99.94% and 99.52% `FT`. It is narrow: inputs are the two masses
   only, each model covers one orbit family, and the split is random within that family.
2. **Nothing found (class C)** for: a stability predictor scored across topologically different families
   of a general-problem catalogue; any resonance-based score evaluated on held-out catalogue orbits; a
   learned regular-versus-chaotic classifier for non-hierarchical comparable-mass systems; a learned
   stability-index predictor for CR3BP catalogues with held-out scoring; GALI applied to the general
   three-body problem; a count of conserved quantities used as a regular/chaotic classifier for any
   three-body system.
3. **A two-day-old preprint changes the label problem.** Chen, Chen, Liang & Yuille, arXiv:2612.37210
   (22 Dec 2026), gives computer-assisted proofs of linear and KAM stability for 154 spatial equal-mass
   periodic orbits and finds that 75 of the 185 orbits flagged "linearly stable" in the Li–Liao spatial
   catalogue are linearly unstable `ABS` `PREPRINT`. Its KAM criterion is itself a low-order
   non-resonance test plus a twist condition, so a rigorous relative of "S" already exists at elliptic
   periodic orbits. It is a certificate, not a predictor scored on unseen orbits.

## Classification table

| Work | System | Predicts | Held-out scoring | Class |
|---|---|---|---|---|
| Liao, Li & Yang 2022, §3 | General planar problem, one family per model, masses vary | stable / unstable / non-periodic (linear stability) | Yes, random 5% test split: 99.94%, 99.52% `FT` | **A (narrow)** |
| Chen, Chen, Liang & Yuille 2026 | Spatial equal-mass periodic orbits | Proves linear + KAM stability orbit by orbit | No (certificates, not a predictor) | B, supplies labels |
| Wan, Vynatheya, Xu, Wenliang & Zhu 2026 | Hierarchical triples near the stability boundary | stable to a horizon | Yes `FT` | B (hierarchical) |
| Vynatheya et al. 2022; Lalande & Trani 2022 (in existing notes) | Hierarchical triples | stable / unstable | Yes | B |
| Iwakura, Funato & Makino 2025 | Equal-mass coplanar hierarchical triples, "mixed region" | stable / unstable from Fourier periodicity of first 1000 inner orbits | Not stated in abstract `ABS` | B |
| Lam & Kipping 2018 | Circumbinary planet (star–star–planet) | stable / unstable | Yes, ≥ 86% near boundary `ABS` | B |
| Pinheiro, Sfair & Ramon 2025; Sfair et al. 2025 | Star–planet–test particle; elliptic restricted | stable / unstable | Yes, 98.48% `ABS` | B |
| Payot et al. 2023 | Sitnikov problem | stable / unstable | Active learning fails `ABS` | B, cautionary |
| Tamayo et al. 2020 (SPOCK) | Star + 3 or more planets | stable over 10⁹ orbits | Yes, ≈ 20,000 holdout `FT` | B |
| Celletti et al. 2022; Barrio et al. 2023; Lee & Flach 2020; Boullé et al. 2020; Saltas & Lukes-Gerakopoulos 2024; Jiménez-López & García-Garrido 2025; Chernyshov et al. 2025; Choi 2026 | Pendulum, standard map, Lorenz, Hénon–Heiles and other toy systems | regular / chaotic | Yes, various | B |
| Osmanov 2025; Lukin et al. 2022 | Hénon–Heiles, two bodies on a rod; ion motion in current sheets | chaotic if conserved-quantity count < degrees of freedom | No | B |
| Gil et al. 2024; Litteri et al. 2026; Pyatko & Aksenov 2026; Trigg et al. 2026 | CR3BP periodic orbits | Generates or clusters orbits; stability not predicted | No | B |

## Lead 1. Machine-learning classification of chaos / regularity in few-body dynamics

**Generic Hamiltonian classifiers (class B, none on the three-body problem)**

- A. Celletti, C. Gales, V. Rodriguez-Fernandez, M. Vasile, "Classification of regular and chaotic motions in Hamiltonian systems with deep learning", *Scientific Reports* 12(1), article 1890 (3 Feb 2022). DOI 10.1038/s41598-022-05696-9. `ABS` (Crossref). CNNs classify motion type from time series; tested "on a model problem known as the forced pendulum and on a relevant problem in Celestial Mechanics"; a CNN trained on one model is used on another. Celletti's later review names the celestial problem as the spin–orbit problem: A. Celletti, "From perturbative methods to machine learning techniques in space science", *Boll. Unione Mat. Ital.* 18(1), 149–166 (2024), DOI 10.1007/s40574-024-00422-x `ABS`. Not an orbital three-body classifier.
- R. Barrio, Á. Lozano, A. Mayora-Cebollero, C. Mayora-Cebollero, A. Miguel, A. Ortega, S. Serrano, R. Vigara, "Deep Learning for chaos detection", *Chaos* 33(7), 073146 (2023). DOI 10.1063/5.0143876. `ABS`. Logistic map and Lorenz system; MLP, CNN, LSTM classify time series as regular or chaotic.
- W. S. Lee, S. Flach, "Deep Learning of Chaos Classification", arXiv:2004.10980 (23 Apr 2020). `ABS`. Chirikov standard map; "we train with one set of control parameters, and successfully test in a complementary set"; also logistic map and a discrete Lorenz system. Journal reference not checked.
- N. Boullé, V. Dallas, Y. Nakatsukasa, D. Samaddar, "Classification of chaotic time series with deep learning", *Physica D* 403, 132261 (2020). DOI 10.1016/j.physd.2019.132261. `REC`.
- A. Corbetta, T. G. de Jong, "How neural networks learn to classify chaotic time series", *Chaos* 33(12), 123101 (2023). DOI 10.1063/5.0160813; arXiv:2306.02300. `ABS`. Trained networks fall into a low group (0.72 mean accuracy) and a high group (0.94).
- C. Mayora-Cebollero, A. Mayora-Cebollero, Á. Lozano, R. Barrio, "Full Lyapunov exponents spectrum with Deep Learning from single-variable time series", *Physica D* 472, 134510 (2025). DOI 10.1016/j.physd.2024.134510. `REC`.
- I. D. Saltas, G. Lukes-Gerakopoulos, "A deep classifier of chaos and order in Hamiltonian systems of two degrees of freedom", arXiv:2402.12359 (1 Feb 2024). `ABS` `PREPRINT`. Trained on Poincaré maps of a perturbed pendulum; applied to geodesics of a non-Kerr spacetime; "generalises with good accuracy on unseen datasets".
- J. Jiménez-López, V. J. García-Garrido, "Learning the chaotic and regular nature of trajectories in Hamiltonian systems with Lagrangian descriptors", *Chaos, Solitons & Fractals* 191, 115876 (2025). DOI 10.1016/j.chaos.2024.115876; arXiv:2407.18831. `REC`.
- D. Chernyshov, A. Satanin, L. Shchur, "Determining the boundary of dynamical chaos in the generalized Chirikov map via machine learning", arXiv:2509.11593. `ABS` `PREPRINT`. ResNet18 on Lyapunov maps; recovers the known critical K of the standard map.
- J. Choi, "Extrapolating the emergence of Hamiltonian chaos with random-feature Hamiltonian neural networks", *Chaos* 36(12), 123127 (2026). DOI 10.1063/5.0356059; arXiv:2607.28977. `ABS`. Trained only where invariant tori dominate; predicts the mixed phase space at unseen parameter values in four two-degree-of-freedom families, including Hénon–Heiles. The nearest thing found to "predict where tori break up, out of sample", but not for a three-body system.

**Three-body systems, learned stability or outcome classifiers (class B)**

- S. Wan, P. Vynatheya, D. Xu, L. K. Wenliang, Y. Zhu, "Benchmarking Machine Learning for Chaotic Three-Body Dynamics in Astrophysics", arXiv:2611.08634 (5 Nov 2026), accepted at a NeurIPS 2026 workshop. `FT` (arXiv v1) `PREPRINT`. Hierarchical triples near the stable/unstable boundary, REBOUND IAS15, sampled every 5 outer orbits for 10,000 outer orbits; ensemble-level split giving 111,936 / 24,000 / 24,000 systems for train / validation / test. From initial conditions only (their Table 8): Mardling–Aarseth accuracy 0.6187, AUROC 0.7529; Vynatheya formula 0.6600, 0.7536; Vynatheya MLP 0.7267, AUROC 0.9086; XGBoost accuracy 0.8053, AUROC 0.8525. With an observed prefix of 512 samples, XGBoost on dynamical summaries reaches accuracy 0.9329, AUROC 0.9851. Quote: "early dynamics enable strong stability prediction, while precise long-horizon trajectory forecasting remains difficult."
- R. Iwakura, Y. Funato, J. Makino, "A new approach for predicting the stability of hierarchical triple systems. I. Coplanar cases", *Publ. Astron. Soc. Japan* 77(5), 985–995 (2025). DOI 10.1093/pasj/psaf074. `ABS`. Fourier analysis of the semi-major-axis ratio over the first 1000 inner periods: "the evolution of stable triples is more periodic than that of unstable ones"; "periodicity in orbital evolution can serve as a robust indicator of stability". Not machine learning; conceptually the closest existing "regularity predicts stability" test. Accuracy figure not in the abstract.
- C. Lam, D. Kipping, "A machine learns to predict the stability of circumbinary planets", *MNRAS* 476(4), 5692–5697 (2018). DOI 10.1093/mnras/sty022. `ABS`. The polynomial criterion "is unable to capture islands of instability introduced by mean motion resonances"; DNN accuracy "never drops below 86 per cent, even when tightly surrounding the boundary of instability".
- T. F. L. L. Pinheiro, R. Sfair, G. Ramon, "Machine-learning approach for mapping stable orbits around planets", *Astron. Astrophys.* 693, A246 (2025). DOI 10.1051/0004-6361/202451831; arXiv:2412.04568. `ABS`. Star–planet–test particle, 10⁵ simulations, stable = survives 10⁴ planet periods; XGBoost accuracy 98.48%.
- R. Sfair, T. F. L. L. Pinheiro, G. Ramon, E. Vieira, "The resilience of the sailboat stable region", *Astron. Astrophys.* 703, A266 (2025). DOI 10.1051/0004-6361/202555889; arXiv:2510.11855. `ABS`. 1.2 million elliptic three-body simulations; XGBoost extended to about 10⁹ initial conditions; checked with surfaces of section and Lyapunov exponents.
- N. Payot, M. Pasquato, A. A. Trani, Y. Hezaveh, L. Perreault-Levasseur, "Active learning meets fractal decision boundaries: a cautionary tale from the Sitnikov three-body problem", arXiv:2311.18010 (NeurIPS 2023 workshop). `ABS` `PREPRINT`. "we showcase an AL failure when predicting the stability of the Sitnikov three-body problem ... We link this failure to the fractal nature of our classification problem's decision boundary."
- S. Fu, Z. Xu, D. Wu, S. Gong, "Deep Neural Network-Based High-Precision Identification of Weak Stability Boundary Structures", *IEEE Trans. Aerosp. Electron. Syst.* 62, 7208–7223 (2026). DOI 10.1109/TAES.2026.3668754; arXiv:2512.00457. `ABS`. Test precision 97.26–99.91%. Restricted problem; "stability" here is ballistic capture, not regular motion.
- A. Farhani Asl, "Machine learning prediction of binary formation in three-body gravitational encounters", arXiv:2607.16776. `ABS` `PREPRINT`. XGBoost on 30 features; accuracy and F1 above 0.94 on a balanced test set. Predicts a scattering outcome, not regularity.
- M. Cranmer, D. Tamayo, H. Rein, P. Battaglia, S. Hadden, P. J. Armitage, S. Ho, D. N. Spergel, "A Bayesian neural network predicts the dissolution of compact planetary systems", *PNAS* 118(40), e2026053118 (2021). DOI 10.1073/pnas.2026053118. `ABS`. Three or more planets; learns its own instability metrics.
- Tamayo et al. 2020 (SPOCK; record in existing notes), re-opened here for one point `FT` (arXiv:2007.06521): two of its ten features are `MMRstrengthnear` and `MMRstrengthfar`, "Median strength of nearest MMR"; holdout set ≈ 20,000; at a 10% false-positive rate "SPOCK correctly classifies 85% of stable systems, MEGNO 49%, AMD 36%". So a resonance-strength feature already sits inside a learned stability predictor with held-out scoring, but for systems of three or more planets.
- X. Li, J. Li, Z. J. Xia, N. Georgakarakos, "Machine learning prediction for mean motion resonance behaviour – The planar case", arXiv:2201.06743, DOI 10.1093/mnras/stac166 (MNRAS; volume and pages not checked). `ABS`. ANN predicts the resonant angle of Neptune 2:3 resonators; restricted setting.

**Statistical outcome theories named in the brief (not learned predictors).** Manwadkar et al., Ginat & Perets and the flux-based theory are in the existing notes. P. Heinämäki, H. J. Lehto, M. J. Valtonen, A. D. Chernin, "Chaos in three-body dynamics: Kolmogorov–Sinai entropy", *MNRAS* 310(3), 811–822 (1999), DOI 10.1046/j.1365-8711.1999.02859.x `REC`. Y. Dandekar, E. Springer, S. Zard, A. A. Trani, B. Kol, O. Birnholtz, "Planar Three-Body Problem: theoretical predictions and simulation results", arXiv:2608.30414 `ABS` `PREPRINT`: flux-based predictions for ergodic outcomes against one million simulations per mass set; no regular/chaotic predictor.

**Non-hierarchical comparable-mass systems: class C.** Trani et al. 2024 (existing notes; Crossref abstract re-read: regular trajectories occupy "from 28% to 84%" of phase space "depending on the initial setup") identifies regular trajectories after the fact; no predictor. Works citing it (38 in OpenAlex, titles screened) contain no learned regular/chaotic classifier. Two leads could not be opened: M. Cacciola, "Physics-based Machine Learning for quantifying the chaos in the gravitational three-body problem", University of Padova thesis, academic year 2024/2025 (`UNVERIFIED`, abstract-level description only: feedforward networks "to discern the chaos"); J. Pinto, "A global geometric framework for chaos in the free-fall three-body problem", *Celest. Mech. Dyn. Astron.* 138(4), article 35 (2026), DOI 10.1007/s10569-026-10307-0 (`REC`, abstract withheld by publisher). E. Zhang, S. Naoz, C. M. Will, "A Stability Timescale for Nonhierarchical Three-body Systems", *Astrophys. J.* 952(2), 103 (2023), DOI 10.3847/1538-4357/acd782 `ABS` is analytic and assumes "two massive objects in a circular orbit and a test particle", so it is a restricted-problem result despite the title.

**Neural operators for three-body chaos maps: class C.** No paper found.

## Lead 2. Machine learning on catalogues of general three-body periodic orbits

**Class A (narrow).** S. Liao, X. Li, Y. Yang, "Three-body problem — From Newton to supercomputer plus machine learning", *New Astronomy* 96, 101850 (2022). DOI 10.1016/j.newast.2022.101850; arXiv:2106.11010. `FT` (arXiv v2).
- §3, "Classification for orbits based on machine learning": "We employ a theorem given by Kepela and Simó [52] to determine the linear stability of periodic orbits of three-body problem through the monondromy matrix" (their spelling; ref. 52 is Kapela & Simó, *Nonlinearity* 20 (2007) 1241).
- "The orbits are classified into three categories: stable periodic orbits, unstable periodic orbits and non-periodic orbits." Classifier: fully connected, input 2 neurons (m1, m2), six hidden layers of 256, output 3, cross-entropy loss.
- Data: two cases of relatively periodic "BHH satellite" orbits at fixed rotation angle. Case 1 (θ = 0.3831608876556280): 29,150 stable, 0 unstable, 3,128 non-periodic. Case 2 (θ = 0.0105056462558377): 16,739 stable, 19,156 unstable, 5,900 non-periodic.
- "the whole dataset is randomly divided into three sets, the training set (90%), validation set (5%) and test set (5%)." Test accuracy 99.94% (case 1) and 99.52% (case 2); macro F1 0.9980 and 0.9932. Case 2 test confusion matrix rows: stable 846 / 1 / 5; unstable 1 / 943 / 2; non-periodic 1 / 0 / 291.
- Limits, from the text: one model per family; the only inputs are the two masses; a random split inside a smooth two-parameter family tests interpolation, not transfer to unseen families; the label is linear stability; case 1 has no unstable class at all.

**Class B, label source.** Y. Chen, Y. Chen, K. Liang, A. Yuille, "Linear and KAM stability of spatial three-body orbits, and their continuation to unequal masses", arXiv:2612.37210 (22 Dec 2026). `ABS` + passages `FT` `PREPRINT`.
- Abstract: "we reassess 185 spatial periodic solutions suggested to exist and be numerically stable in the catalogue of Li and Liao (2026), rigorously establish existence in every case, yet find that 75 are linearly unstable 'false positives', with some instabilities so weak that their characteristic growth times exceed trillions of orbital periods. The remaining solutions yield 108 inequivalent linearly-and-KAM-stable orbits. Together, these results yield a catalog of 154 inequivalent stable spatial periodic orbits."
- Body: Li and Liao "report 10,059 spatial periodic orbits over a range of mass ratios, 1,504 of them with equal masses, of which 185 are classified as linearly stable". "Among the 74 unstable representatives, |λ| − 1 is below 10⁻⁵ in 54 cases, below 10⁻¹⁰ in 37 and below 10⁻²⁰ in 21." (75 in the abstract, 74 "representatives" in the body; not reconciled here.)
- KAM criterion used (their Lemma 1): simple unit-circle multipliers; "k · ω ∉ Z for every k ∈ Z³ with 0 < |k|₁ ≤ 4"; non-singular twist matrix of the Birkhoff normal form. Conclusion: invariant three-tori whose union "has positive measure in every neighbourhood" with density one at the orbit. "The lemma is a sufficient criterion. A failed enclosure of a small divisor or a twist determinant gives no evidence by itself of nonlinear instability."
- Scope statement: this is "accumulation by invariant tori filling most of every sufficiently small neighbourhood", one of "the two standard forms of stability of an elliptic periodic orbit in more than two degrees of freedom". It is not a statement that every nearby motion is regular forever.
- The paper states that several large language models performed and cross-checked parts of the computation. Two days old; treat every number as provisional.
- Bearing on the hypothesis: (i) it supplies rigorously labelled orbits on which a predictor could be scored; (ii) it shows double-precision catalogue stability flags are unreliable as labels; (iii) its criterion is a non-resonance-plus-twist test, i.e. a rigorous, orbit-by-orbit relative of S. It does not score any test on unseen orbits.

**Other catalogue-related ML (class B, no stability prediction).**
- N. Kollias, N. Matzakos, "Physics-Informed Neural Networks for Discovering Periodic Orbits in the Gravitational Three-Body Problem", arXiv:2607.23501 (26 Jul 2026). `ABS` `PREPRINT`. PINNs recover periodic orbits including "orbit families absent from the training data"; 23–25% of runs converge to families not in the training data. Finds orbits; does not predict stability.
- Non-ML regularity across a catalogue, already in the notes: Dmitrašinović, Hudomal, Shibayama & Sugita 2018 (period–topology relation; 21 linearly stable orbits).
- Works citing Liao, Li & Yang 2022 (50 in OpenAlex, titles screened): no stability predictor; follow-ons are orbit generators (CR3BP halo initial conditions, libration-point orbits, the VAE papers below).

**Class C.** No paper found that predicts linear or KAM stability of general-problem periodic orbits from initial conditions, period, topology word or mass ratios *across families*, and none from the Hristov or Dmitrašinović groups using machine learning. No generative (diffusion, VAE) model for general-problem periodic orbits that also predicts stability.

## Lead 3. CR3BP catalogues: learned stability index or bifurcation prediction

**Class C for the target itself.** No paper found that trains a model to predict the stability index or bifurcations across the JPL catalogue (or a similar database) and scores it on held-out orbits.

**Class B, orbit generation and clustering.**
- Á. F. Gil, W. Litteri, V. Rodriguez-Fernandez, D. Camacho, M. Vasile, "Generative Design of Periodic Orbits in the Restricted Three-Body Problem", arXiv:2408.03691; Proceedings of SPAICE 2024, pp. 430–436; DOI 10.5281/zenodo.13885649. `FT`. Dataset: "44,112 periodic initial conditions in the Earth-Moon CR3BP, classified into 40 families", supplied by NASA with "periods, stabilities, and Jacobi constants". Stability is inspected in the latent space, not predicted: the period is encoded along one axis; "Regarding the other features, no clear correlation was found. We observed high stability in the middle of the distribution".
- W. Litteri, Á. F. Gil, M. Vasile, V. Rodriguez-Fernandez, D. Camacho, "Generation of periodic orbits in the restricted three-body problem with a variational autoencoder", *Celest. Mech. Dyn. Astron.* 138(3), article 25 (2026). DOI 10.1007/s10569-026-10299-x. `ABS`. Convolutional VAE on trajectory time series; continuation in physical and latent space. No stability prediction in the abstract.
- L. Pyatko, S. Aksenov, "A Neural Network Approach for Generating Libration Point Orbits", *Regular and Chaotic Dynamics* 31(5), 794–813 (2026). DOI 10.1134/S1560354726050072. `ABS`. Orbit construction and station-keeping near Sun–Earth L1.
- K. M. Trigg, D. J. Broyles, R. A. Bettinger, T. J. Kapolka, "Application of machine learning to discover dynamical structures in 4D Poincaré maps in the circular restricted three-body problem", *Astrophys. Space Sci.* 371(9), article 107 (2026). DOI 10.1007/s10509-026-04638-5. `ABS`. Unsupervised clustering of Poincaré crossings; no labels, no held-out accuracy.
- G. A. Caritá, S. Aljbaae, M. H. M. Morais, A. C. Signor, V. Carruba, A. F. B. A. Prado, H. Hussmann, "Image classification of retrograde resonance in the planar circular restricted three-body problem", *Celest. Mech. Dyn. Astron.* 136(2), article 10 (2024). DOI 10.1007/s10569-024-10181-8. `REC`.
- A TU Delft thesis on generative and regressive models for CR3BP periodic orbits, said by a search summary to cover "stability measures" and transformer-diffusion architectures: `UNVERIFIED` (file exceeded the fetch size limit; title and author not confirmed). This is the most likely place for an unpublished stability-index regressor.

## Lead 4. Counting local conserved quantities as a detector of regular motion

**GALI (verified).**
- Ch. Skokos, T. C. Bountis, Ch. Antonopoulos, "Geometrical properties of local dynamics in Hamiltonian systems: The Generalized Alignment Index (GALI) method", *Physica D* 231(1), 30–54 (2007). DOI 10.1016/j.physd.2007.04.004. `REC` (Crossref; already in existing notes).
- C. Skokos, T. Bountis, C. Antonopoulos, "Detecting chaos, determining the dimensions of tori and predicting slow diffusion in Fermi–Pasta–Ulam lattices by the Generalized Alignment Index method", *Eur. Phys. J. Special Topics* 165(1), 5–14 (2008). DOI 10.1140/epjst/e2008-00844-2. `REC` (Crossref).
- Applied to the general three-body problem? **Not found (class C).** The authors' own review, Ch. Skokos, T. Manos, "The Smaller (SALI) and the Generalized (GALI) Alignment Indices: Efficient Methods of Chaos Detection", arXiv:1412.7401 `FT`, lists astronomical uses of SALI only for restricted or special cases: "the Sitnikov problem", "two-planet extrasolar systems initially trapped in the 3:1 mean motion resonance", "the Caledonian symmetric four-body problem", and "the circular restricted three-body problem [75]" (O. Racoveanu, *Astron. Nachr.* 335(8), 877–885 (2014), DOI 10.1002/asna.201212110 `REC`). GALI's astronomical uses listed there are galactic models. The review predates 2015, so later applications cannot be excluded; searches for 2015–2026 found none.
- Related chaos-indicator studies in restricted or planetary three-body settings: A. M. Koksin, V. A. Shefer, "Variational Chaos Indicators: Application to the Restricted Three-Body Problem", *Proc. IAU* 9(S310), 35–38 (2014), DOI 10.1017/S1743921314007777 `REC`; E. M. Moneer, F. L. Dubeibe, Y. M. Allawi, M. M. Alanazi, T. C. Hinse, E. E. Zotos, "Classification of Trajectories in a Two-planet Exosystem Using the Generalized Three-body Problem", *Astrophys. J.* 952(2), 104 (2023), DOI 10.3847/1538-4357/acd75f `ABS` (maps bounded regular, chaotic, collision and escape; indicator not named in the abstract).

**Learned count of conserved quantities used as a chaos test (class B, not three-body).**
- L. Osmanov, "Deciphering complexity: machine learning insights into the chaos", *Eur. Phys. J. B* 98(1), article 5 (2025). DOI 10.1140/epjb/s10051-024-00840-y; arXiv:2408.02005 (arXiv title: "Deciphering Complexity: Machine Learning Insights into Chaotic Dynamical Systems"). `FT` (arXiv). "If the algorithm [AI Poincaré] discovers that the number of conserved quantities is fewer than the system's degrees of freedom, it indicates that the system's behavior is chaotic." Plots the effective manifold dimension against a parameter to locate the transition to chaos; looks for "almost integrable" trajectories "where conserved quantities deviate from whole numbers". Systems: Hénon–Heiles and two bodies swinging on a rod. No held-out scoring, no three-body application. This is the closest published statement of "regular where the extra conserved quantities exist, used as a test".
- A. S. Lukin, A. V. Artemyev, D. L. Vainchtein, A. A. Petrukovich, "Regimes of ion dynamics in current sheets: The machine learning approach", *Phys. Rev. E* 106(6), 065205 (2022). DOI 10.1103/PhysRevE.106.065205. `ABS`. "we apply a machine learning approach, AI Poincaré, to determine parametrical domains where adiabatic invariants are conserved." A map of where invariants survive, in a plasma problem.
- Liu & Tegmark 2021, Liu, Madhavan & Tegmark 2022 and Adriazola et al. arXiv:2610.23760 are in the existing notes; they count invariants (including for a three-body example) but do not use the count as a classifier scored on unseen trajectories.

**Class C.** No paper found that uses the number of detected conserved quantities (manifold dimension, Koopman eigenfunctions, neural deflation, GALI torus dimension) to classify three-body or N-body trajectories as regular or chaotic. Koopman-specific searches were limited (see Not verified).

## Lead 5. arXiv / OpenAlex keyword searches, 2020–2026

Covered by the items above. Two further records surfaced only here:
- Y. Chen, T. Matsubara, T. Yaguchi, "KAM Theory Meets Statistical Learning Theory: Hamiltonian Neural Networks with Non-zero Training Loss", *Proc. AAAI Conf. Artif. Intell.* 36(6), 6322–6332 (2022). DOI 10.1609/aaai.v36i6.20582. `ABS`. Uses KAM theory to bound the behaviour of a learned Hamiltonian; not a torus predictor.
- T. Kovács, "Advanced Techniques in Stability Analysis of Trans-Neptunian Objects", *Universe* 12(7), 203 (2026). DOI 10.3390/universe12070203. `ABS`. Review placing SALI/GALI, MEGNO, frequency analysis and machine-learning surrogates side by side for the restricted, many-perturber setting.

"learning invariant tori" and "physics-informed KAM tori" returned no three-body paper.

## Baselines to beat

| Setting | Strongest existing baseline found | What a resonance-based predictor must do |
|---|---|---|
| **Hierarchical triples** | On each paper's own sample: Vynatheya et al. MLP 95%, Lalande & Trani CNN AUC > 95% (existing notes). On the harder near-boundary benchmark of Wan et al. 2026 `FT`: from initial conditions, XGBoost accuracy 0.805 and Vynatheya MLP AUROC 0.909, against Mardling–Aarseth 0.619 / 0.753; with early dynamics (512-sample prefix), XGBoost on dynamical summaries accuracy 0.933, AUROC 0.985. Iwakura et al. 2025 report "very high accuracy" from Fourier periodicity `ABS` (no number). | Beat AUROC ≈ 0.91 from initial conditions alone, or ≈ 0.985 if a short integration is allowed, on the public Wan et al. split. |
| **Non-hierarchical, comparable masses** | No learned or analytic predictor found. Labels exist (Trani et al. 2024: regular fraction 28–84% by setup). | Beat the majority-class rate for the chosen setup and a short-integration chaos indicator (finite-time Lyapunov, MEGNO, SALI). Expect a fractal boundary (Payot et al. 2023; Trani et al. 2024). |
| **Periodic-orbit catalogues, general problem** | Liao, Li & Yang 2022 `FT`: 99.52% test accuracy, macro F1 0.9932, for stable / unstable / non-periodic within one family, random split, masses as the only inputs. No cross-family baseline exists. The direct computation (monodromy matrix) is cheap and is the real competitor; Chen et al. 2026 show it fails in double precision for very weak instabilities and provide 154 certified KAM-stable spatial orbits. | Score on families withheld from fitting; state whether the label is linear stability, certified KAM stability, or long integration; beat or explain the direct Floquet computation. Within-family interpolation at 99.5% is already done. |
| **CR3BP catalogues** | No learned stability-index predictor with held-out scoring found. The JPL catalogue stores the stability index for every orbit (existing notes), so the direct computation is the baseline. Nearby restricted-problem classifiers: 98.48% (Pinheiro et al. 2025, test-particle survival), ≥ 86% near the boundary (Lam & Kipping 2018). | Predict the stored stability index or the stable/unstable flag on withheld families or withheld systems. |

## Queries logged

arXiv API (`export.arxiv.org/api/query`), relevance-sorted; the API returned HTTP 429 from the third batch onward, so later lookups used arXiv abstract pages, the arXiv HTML search, OpenAlex and Crossref.

| Query | Hits |
|---|---|
| all:"three-body" AND all:"periodic orbits" AND all:"neural network" AND all:stability | 0 |
| all:"three-body problem" AND all:"machine learning" AND all:"periodic orbits" | 3 |
| all:"three-body" AND all:"linear stability" AND all:"periodic orbit" AND (predict OR "machine learning" OR neural) | 0 |
| all:"three-body" AND regular AND chaotic AND (classifier OR classification) AND (neural OR ML OR deep learning) | 0 |
| all:KAM AND all:neural AND all:tori | 3 (none three-body) |
| all:"invariant tori" AND ("neural network" OR "machine learning" OR "physics-informed") | 2 (Choi 2026; accelerator dynamic aperture) |
| abs:"three-body" AND abs:chaotic AND abs:regular AND (neural OR ML OR deep learning) | 2 (neither a classifier) |
| abs:"three-body" AND abs:stability AND ("neural network" OR "machine learning") AND abs:periodic | 3 (Pinheiro et al. relevant) |
| abs:"three-body" AND ("diffusion model" OR generative OR autoencoder) AND abs:orbits | 251 (loose; top 10 screened) |
| abs:"deep learning" AND abs:"chaos detection" | 1 |
| abs:Hamiltonian AND regular AND chaotic AND classification AND (deep learning OR neural network OR ML) | 2 |
| abs:"stability index" AND (neural OR "machine learning") AND ("three-body" OR CR3BP) | 0 |
| abs:"three-body" AND abs:"neural operator"; conserved-quantities count query | failed (429) |

arXiv HTML search (all fields, newest first): `"three-body problem" "machine learning" stability` 5; `three-body triple stability machine learning classifier` 1 (Wan et al.); `KAM tori neural network learning invariant tori` 1 (not three-body); `three-body neural operator` 58 (first 14 screened, none relevant); three further multi-term queries returned 0.

OpenAlex `search=` (counts are loose full-text matches; top 6 screened each): three-body + periodic orbits + stability + neural network + classification 284; three-body problem + regular chaotic classifier + machine learning 88; three-body + linear stability + periodic orbits + predict + ML 33; restricted three-body + stability index + neural network 8; "generalized alignment index" + three-body 25; "number of conserved quantities" + chaotic regular + ML 13; invariant tori + neural network + KAM 37; three-body + chaos + neural network + Lyapunov + triple 214; "alignment index" + "general three-body problem" 3; GALI + three-body problem + tori 29; MEGNO + hierarchical triple 25; Lyapunov + periodic orbits + equal mass + KAM + figure-eight 5 (found arXiv:2612.37210); halo orbit + neural network + stability 243; periodic orbit + CR3BP + ML + stability classification 33.

OpenAlex citing-works screens (title keywords learn, neural, predict, classif, regular, chaos, stabilit, generative, transformer): Liao, Li & Yang 2022, 50 citing, 18 title matches, no stability predictor; Trani et al. 2024, 38 citing, 16 matches, no predictor; Vynatheya et al. 2022, 69 citing, 20 matches; Lalande & Trani 2022, 27 citing, 16 matches.

Web search (13 queries): ML prediction of linear stability of general-problem periodic orbits; Celletti et al. title; CR3BP stability-index prediction (two phrasings); non-hierarchical regular/chaotic classification; GALI and the three-body problem; chaos indicators for the general three-body problem; conserved-quantity counts as a chaos indicator; diffusion or transformer periodic-orbit generators; stability from topology word; neural operators and chaos maps; Cacciola thesis.

NASA ADS was not queried (no API token available).

## Not verified

- **TU Delft thesis** on generative and regressive CR3BP periodic-orbit models: could not be opened; title, author and whether it scores a stability-index regressor on held-out orbits are unknown.
- **Cacciola (Padova) thesis**: only a search-engine description of the repository abstract.
- **Pinto 2026** and **Caritá et al. 2024**: abstracts not retrievable; records only.
- **Chen, Chen, Liang & Yuille, arXiv:2612.37210**: abstract and selected passages read; proofs not checked; unrefereed, posted 22 Dec 2026; the 75-versus-74 count of unstable orbits is not reconciled.
- **Liao, Li & Yang 2022**: numbers are from arXiv v2 (dated May 2022), not the publisher PDF.
- **Wan et al. 2026**: numbers from arXiv v1; the prediction horizon attached to the quoted table rows and the physical length of a "512" prefix were not traced through the paper.
- **Iwakura et al. 2025**: accuracy figure and whether it is scored on held-out systems not in the abstract.
- **Sfair et al. 2025**: an accuracy "over 97%" appeared only in a search summary, not in the abstract text read.
- **Lee & Flach 2020**, **Li, Li, Xia & Georgakarakos 2022**: journal volume and pages not checked.
- **Lukin et al. 2022**, **Celletti et al. 2022**, **Barrio et al. 2023**: abstracts only; held-out accuracies not extracted.
- **GALI on the general three-body problem**: a negative from one review (to 2014) plus keyword searches; not exhaustive.
- **Koopman-eigenfunction counts as a regularity classifier**: no dedicated query beyond the general ones.
- Several non-refereed uploads (Zenodo, Research Square) with titles on three-body regular islands and stability surfaced in OpenAlex; none was opened or relied on.
