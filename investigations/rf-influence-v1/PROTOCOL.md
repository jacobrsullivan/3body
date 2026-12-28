# Protocol

**Status: version 1.0.** Frozen by the logbook entry that records this file's SHA-256. After
the freeze it changes only by dated amendments at the end. Written 24 December 2026 after the
red-team review (`notes/04_red_team_design_review.md`), the phase 2 development studies
(`experiments/010` to `060`) and the pilot (`experiments/070`, `071`). Everything decided here
was decided on development-tier data only.

## 1. What is being tested

The owner's assumption ("an unseen influence, describable symbolically, decides which repeating
orbits are regular forever") cannot fail as written: read generously it is Floquet's theorem plus
a KAM theorem; read strictly it is an existence claim over all formulas. It is replaced by
bounded statements that can fail.

**Fixed background (mathematics, not a hypothesis).** To first order the motion of neighbours of
a periodic orbit is governed by the tidal matrix K(t) along the orbit. Its Fourier table defines
Hill's matrix, whose spectrum gives the Floquet exponents. With every harmonic kept this is a
second way of computing the multipliers. Its agreement with the variational equations is a
software check and is never reported as predictive accuracy.

**The quantity S.** For one orbit, from the orbit alone:

- S_bin = 1 if the signed linear-stability margin (section 2) is positive, else 0;
- graded scores S0 to S5 (section 5), of which S4 is the registered candidate.

**Hypotheses.**

- **H-regular (primary).** On a sealed family, S_bin predicts the measured outcome Y (section 2):
  whether at least 0.9 of sampled neighbours at distance 1e-4 are regular and still near the
  orbit after 2,000 periods. In two parts: linearly unstable orbits have Y = 0, and linearly
  stable orbits with margin above 1e-2 have Y = 1. S_bin is computed from the linearised equations along the orbit; Y
  comes from direct simulation of displaced neighbours. No part of S_bin is fitted to Y.
- **H-graded (secondary 1).** Among linearly stable orbits of the sealed family, S4 ranks the
  measured size of the regular region (rho_50) better than the linear margin S0.
- **H-boundary (secondary 2).** Procedure P1, fitted to the stability coefficients at anchor
  orbits of the sealed family, predicts the linear-stability verdict of its other orbits better
  than label-only models built on the same anchors, and keeps doing so on orbits generated after
  the freeze just outside the catalogue's mass box.
- **H-compress (secondary 3).** A predictor that reads only tidal harmonics up to a fixed K
  predicts the linear-stability verdict. Development evidence (experiment 020) says this fails
  for small K; the test is run to record the result on sealed data.
- **Descriptive results** (no bar): audit of catalogue stability flags against our labels; the
  census of the time-averaged tidal field; mechanisms of loss of stability.

## 2. Definitions

- **Units.** G = 1.
- **Repeating orbit.** A solution that returns to its starting state after a period T, or after
  T followed by a rotation of the whole system by a fixed angle theta.
- **Monodromy matrix.** Derivative of the period map with respect to the starting state; for an
  orbit periodic up to rotation, composed with the inverse rotation.
- **Symmetry-forced multipliers.** Plane: 4 at 1 and 4 at exp(+-i theta). Space, non-zero
  angular momentum: 6 at 1 and 6 at exp(+-i theta); zero angular momentum: 6 and 8. They are
  never thresholded; their known power sums are subtracted from traces
  (`rfi.stability.trivial_power_sum`).
- **Stability indices.** The other multipliers come in pairs (lambda, 1/lambda); rho = lambda +
  1/lambda. Two pairs: the roots of rho^2 - a rho + (b - 2), with (a, b) the reduced
  characteristic coefficients.
- **Linear-stability margin.** With disc = a^2 - 4 (b - 2). If disc >= 0: the smallest of
  2 - |rho_1|, 2 - |rho_2| and sqrt(disc). If disc < 0: the smaller of 2 - sqrt(b - 2) and
  -sqrt(-disc). Three pairs: the same with three indices and the discriminant of their cubic.
  Positive exactly when every pair is on the unit circle and no two pairs coincide. The
  discriminant term also goes to zero where two pairs of the same Krein signature meet, which
  cannot destabilise; the Krein signature is not computed, so the smaller of the two
  (2 - |rho_j|) is stored beside the margin as `margin_rho`.
- **Verdict (outcome O1).** Labeller A, `rfi.labels.label_record`: three double-precision runs
  (two from the state moved by one unit in the last place), then 80, 113, 160 and 224 bits from
  the catalogue's full-precision strings. Error estimate: difference of successive margins times
  max(1, closure / (jac_max x eps)). "Linearly stable" or "linearly unstable" when the margins
  agree in sign, |margin| exceeds 10 times the error estimate and the closure error is at most
  1e-6; "linearly unstable" also when every run shows a largest multiplier above 100, consistent
  within a factor 2, with closure at most 1e-9; otherwise "undecided". |margin| < 1e-6 is called
  marginal. Perturbation class: in the plane for planar orbits.
- **O2** (order-4 non-resonance, twist) is reported as numbers (`rfi.normal_form.analyse`) and is
  not scored as a yes/no outcome: an exact low-order resonance is a measure-zero event, so on
  catalogue orbits O2 coincides with O1.
- **Outcome O3.** Defined by `rfi.neighbourhood` (docstring): neighbours drawn at distance rho in
  the mass-weighted scale-free norm, on the orbit's energy and angular-momentum level, in the
  reduced normal space (symmetry and family directions removed), uniform in phase and direction;
  each integrated for N periods; labelled regular, chaotic, escape, close approach, step limit or
  unreliable.
- **Primary regularity label.** A neighbour is "regular and near" at horizon N when it reaches N
  without escape or close approach, its MEGNO is below 3.0, its energy error is below 1e-9, and
  it has not departed (excursion at most 10 times that of its first period). The frequency-drift
  indicator (threshold 1e-7) is **not** part of the primary label: experiments 050 and 070 showed
  it cannot resolve orbits whose slow stability angle has fewer than about 4 turns in the half
  window, and that at N = 2,000 it disagrees with N = 8,000 more often than MEGNO alone does. The
  label with the drift test added is reported beside every result.
- **Y.** For one orbit: 1 if the share of "regular and near" neighbours at rho = 1e-4 after
  N = 2,000 periods is at least 0.9 (64 neighbours), else 0.
- **rho_50.** The distance at which the share of "regular and near" neighbours falls to 1/2, by
  log-linear interpolation on the ladder; censored below or above the ladder where it does not.
- **Wording.** "Regular forever" is never used for a measured quantity. Every O3 number is quoted
  as "regular for N periods at distance rho".

## 3. Labels

1. Catalogue stability flags are never labels or inputs. They are compared with our labels
   after an opening, as a descriptive result.
2. Sealed family: labeller A at rung 0 for every orbit; sampled orbits that are undecided go up
   the ladder to 113 bits. Orbits still undecided form their own stratum and every score is
   given three ways (removed, counted stable, counted unstable).
3. Independent check: labeller B (`src/rfi_b/`, different integrator, explicit symmetry
   reduction) is run on every sampled orbit; any verdict disagreement is investigated and
   reported.
4. Audit basis: 21 benchmarks; published 20 to 40 digit multipliers of the Sofia databases (no
   decided verdict of labeller A disagrees, experiment 010); labeller B on 2,000 development
   orbits (no disagreement, experiment 011).

## 4. Data

Catalogues, provenance and checksums: `data/<source>/PROVENANCE.md`, `MANIFEST.json`. Identity
and family table: `data/derived/orbit_index.parquet`, rules in
`experiments/012_canonical/FAMILY_RULES.md`. All code reads catalogues through
`rfi.catalog.load`, which enforces the tiers.

| Tier | Subsets |
| --- | --- |
| Development | `benchmarks`; `liliao_large`: `roadmap_case1`, `roadmap_case2`; `liliao_planar`: `equal695`, `freefall316`; `hristov`: `sym4860_*`, `fig8sat821`, `chor164_*`, `chor462`, `new123`; families generated before the freeze |
| Validation | `hristov`: `stab971`, `euler12431`, `euler_add332`, `euler421562` |
| Lock-box | `liliao_large`: `nonhier135445`, `spatial10059` (and `pianotrio`); `liliao_planar`: `unequal1349`; `hristov`: `free24582` |
| Post-freeze | Orbits generated by continuation after the freeze, at mass points more than 2 grid steps outside every catalogue row |

- **Opening 1 (this protocol):** `liliao_large / nonhier135445`: 135,445 orbits, one family
  (`LL-NH`), masses m1 in [0.8, 1.1], m2 in [0.7, 1.2], m3 = 1, periodic in the inertial frame,
  every orbit primitive. Used for all four hypotheses and the flag audit.
- Openings 2 and 3 are reserved. They need an amendment that states their purpose first.
- A lock-box orbit may serve as a continuation seed for post-freeze orbits after opening 1.
- The seal: the loader strips stability fields unless `RFI_UNSEAL_LOCKBOX` is set to the token
  written in the logbook entry of the opening.

## 5. Candidates (frozen definitions)

| Candidate | Definition | Code |
| --- | --- | --- |
| S_bin | margin > 0 from labeller A | `src/rfi/labels.py` |
| S0 | the margin | `rfi.normal_form.scores` |
| S1 | min over 0 < \|k\| <= 8 of \|k\|^2 dist(k.omega, Z) | same |
| S2 twist reach | smallest single-mode action at which the twist detunes the rotation vector onto a resonance of order <= 4, in units of T \|H\| | same |
| S3 normal-form radius | (2 pi / U) min(1 / h2^2, 1 / h3) from the order-3 normal form | same |
| **S4** | min(S2, S3): the registered graded candidate. It was chosen on the pilot under the label with the drift test; under the primary label of section 2 the pilot's rank correlations were 0.91 for S2, 0.87 for S4 and 0.56 for S0. S2 and S3 are reported beside S4 | same |
| S5 | twist conditioning (reported only) | same |
| P1 | quintic polyharmonic spline of (a, b) in log mass ratios through 1,000 label-free farthest-point anchors, then the exact margin formula; nested sizes 30, 100, 300 reported | `experiments/030_boundary_surrogate/p1_procedure.py`, `p1_definition.json` |
| C1-K | verdict of the exact Floquet problem for the tidal table cut at harmonic K, clock exponent 1.5, K = 4, 8, 16, 32, 64 | `src/rfi/hill.py`, definition in `experiments/020_hill_dev/README.md` section 6 |

The pipeline for H-regular and H-graded is `experiments/070_regular_pilot/run_regular_test.py`
and `analyse_regular_test.py` with the configuration `experiments/080_lockbox/config_lockbox.json`.
Checksums of every file named in this section are in the freeze entry of the logbook.

## 6. Baselines and metrics

- **H-regular.** Majority class; logistic regression on (log scale-free period, closest approach
  over largest separation, log mass ratios) and 3 nearest neighbours on the log mass ratios, both
  scored leave-one-block-out over the six blocks of the mass plane with edges m1 = 0.9, 1.0 and
  m2 = 0.95. These baselines are fitted to Y; S_bin is not. Inside one smooth family a baseline
  fitted to Y is expected to do about as well as S_bin near the boundary; the bars below are on
  S_bin's own two error rates.
- **H-graded.** S0 and S1.
- **H-boundary.** On the same anchors and their labels only: cross-validated logistic regression,
  nearest neighbours, boosted trees, a small neural network, a support-vector machine, and the
  same spline and polynomials fitted to the label (`experiments/030_boundary_surrogate/bs_run.py`).
  Both each baseline and the best of them chosen with the test labels are reported.
- **H-compress.** The constant classifiers (K = 0 and majority).
- **Metrics.** Balanced accuracy with the confusion table. For the stratified sample, the value
  weighted to the family (each stratum weighted by its share of the family) is primary and the
  equal-strata value is reported beside it. Intervals: 95%, bootstrap over orbits within strata.
  Spearman rank correlation for H-graded. Boundary location error as in
  `experiments/030_boundary_surrogate/bs_lib.py`. Where S_bin is compared with a fitted
  baseline, the baseline is refitted inside every bootstrap replicate.

## 7. Numbers fixed in advance

**Sample.** Strata of the signed margin: linearly stable (0, 1e-4], (1e-4, 1e-3], (1e-3, 1e-2],
above 1e-2; linearly unstable [-1e-4, 0), [-1e-3, -1e-4), [-1e-2, -1e-3), [-1e-1, -1e-2), below
-1e-1. Up to 32 orbits per linearly stable stratum, except 64 in the top stratum (margin above 1e-2,
which carries bar (i)), and up to 64 per linearly unstable stratum
(their neighbours end early, so they are cheap, and bar (ii) needs the larger count), seed
20261224. Orbits undecided at rung 0 form a tenth stratum, "undecided", sampled up to 32.

**O3.** Ladder rho = 1e-5 to 1e-1 in half decades (nine rungs). 32 neighbours per rung, 64 at
rho = 1e-4. N = 2,000 periods, horizons 1,000 and 2,000. Double precision, tolerance 1e-18.
Close approach at 0.01 of the orbit's closest distance; escape at 10 times its largest
separation. Departure bound: excursion more than 10 times that of the first period. Re-checks:
every fourth neighbour index at tolerance 1e-15; 2% of orbits at 113 bits for 500 periods.

**Known sensitivity, stated in advance** (experiment 071): without the drift test the departure
bound decided 370 labels and the Y of 3 of 72 development orbits, all with margins of size 1e-4
or below. Every H-regular table is therefore also given at departure bounds 30 and 100 and with
the bound off, and with the drift test on. Neighbours are reproducible one by one only from the
stored reference states (`prep.jsonl`), because the basis of the normal space is not a
continuous function of the reference state; the distribution of the draw is unaffected.

**Bars.**

| Hypothesis | Met when | Uninformative when |
| --- | --- | --- |
| H-regular | (i) among linearly stable orbits with margin above 1e-2 (the top stratum), the share with Y = 1 has an exact 95% lower bound at or above 0.85; **and** (ii) among linearly unstable orbits, the weighted share with Y = 1 has an exact 95% upper bound at or below 0.05. Each exact bound is the extreme value of the weighted sum of stratum shares p_i for which the product over strata of the binomial tail probabilities of the observed counts is at least 0.05 | fewer than 20 sampled orbits in either class of Y, fewer than 3 populated strata on either side of zero, or fewer than 20 sampled linearly stable orbits with margin above 1e-2 |
| H-graded | Spearman(S4, rho_50) minus Spearman(S0, rho_50) is at least 0.10 with its 95% lower bound above 0 | fewer than 30 linearly stable sampled orbits with a computable twist, or more than one third of them with a censored rho_50 |
| H-boundary | P1 at 1,000 anchors: balanced accuracy on non-anchor orbits at least 0.005 above the best label-only baseline, **and** mean boundary error at most half the best baseline's; **and** on post-freeze orbits within 0.2 in log mass of the box, balanced accuracy at least 0.95 | fewer than 100 orbits of either verdict among non-anchor orbits; fewer than 30 post-freeze orbits of either verdict |
| H-compress | balanced accuracy of C1-K at K = 16 at least 0.90 on the sampled orbits | fewer than 20 sampled orbits of either verdict |

**Why H-regular has two one-sided bars and no bar on balanced accuracy.** The pilot showed that
S_bin is one-sided near the boundary: a linearly stable orbit with a margin below about 1e-2 may
or may not have Y = 1, depending on the family and on N (development family, primary label: 3 of
8, 6 of 8, 7 of 8 and 8 of 8 orbits with Y = 1 in the four strata, and 1 of 3 in the third
stratum of the smoke test). And a weighted balanced accuracy cannot
be bounded from below by a bootstrap when a cell of the table is empty: with the linearly
unstable orbits about nine tenths of a family, an unseen 4% of them with Y = 1 would cut it to
about 0.86. The two bars state what S_bin is claimed to do: "linearly unstable" predicts "not
regular nearby", and "linearly stable with margin above 1e-2" predicts "regular nearby". The
orbits in between are reported stratum by stratum and are the subject of H-graded.

**Reported whatever the outcome:** the O1 x O3 table by stratum; both error rates of S_bin; the
weighted balanced accuracy with its bootstrap interval and its value with the share of bar (ii)
at its upper bound; the equal-strata scores; every score with the drift test added; horizon flips; the calibration slope
of log A_50 on log S4 from the mode-wise draw (expected near 1; no bar).

## 8. Process

- **Registry.** Every use of validation or lock-box data is a row of `results/registry.csv`.
- **Freeze.** SHA-256 of this file, of the configuration and of every candidate's code is written
  to the logbook before the seal is lifted.
- **Budget.** Three lock-box openings and four iteration rounds in total. When spent, the
  campaign reports "not supported within this budget", which is a complete result.
- **Replication.** A positive claim needs its bar met on the lock-box and the same sign of
  effect on post-freeze orbits, and an independent recomputation of its headline numbers by an
  agent that did not write the pipeline.
- **Wording.** No "proves", no "forever" for measured quantities, no unqualified "stable", no
  novelty words. Every number in the report is tagged: computed here (script and output path),
  read in a source, or recalled. Project policy: no novelty claim before an independent human
  literature review.

## Amendments

The text above is version 1.0 as frozen (SHA-256 `ee87927639160f4c195d1f3abf813faf842f1282cbd3c5103e6856abca88e120`,
copy in `results/080_lockbox/PROTOCOL_as_frozen_v1.0.md`). The amendments below were written at the times they
state, as files in `notes/`, and copied here on 25 December 2026 at 09:34 GMT, after the frozen run of opening 1
and its analysis had finished. Results obtained under different versions are not pooled.

### Amendment 0 (clerical, 25 December 2026)

Section 5 names the pilot scripts of `experiments/070_regular_pilot/` as the pipeline. The pipeline that ran
is their copy in `experiments/080_lockbox/` (`run_all.sh`, `run_regular_test.py`, `postfreeze.py`,
`analyse_lockbox.py`), as the freeze manifest lists. Section 7 says the pipeline was started with 10 workers
for neighbour runs; the 080 README says 6. The configuration (10) is what ran.

### Amendment 1 (plan written 25 December 2026, 06:00 GMT): replication of the graded result

Written 25 December 2026, 06:00 GMT (file time), while the opening-1 run was still in its re-check stage.
It is copied into `PROTOCOL.md` as Amendment 1 when that run has finished (the frozen files
must not change while the run reads them).

### What had been seen when this was written

The coordinator looked at the neighbour outputs of opening 1 before the frozen analysis had run
(two short scripts, output in the session log, not stored). What they showed:

- H-regular, primary label: among the 64 sampled linearly stable orbits with margin above 1e-2,
  34 have Y = 1; with the departure bound off, 54. So bar (i) will not be met. No linearly
  unstable sampled orbit has Y = 1 under the primary label (0 of 276); with the departure bound
  off, 27 do, mostly with margins of size 1e-3 or below.
- H-graded: rank correlation with the measured regular radius, 141 linearly stable sampled
  orbits: about -0.05 for the linear margin S0, 0.84 for S4 and 0.89 for S2.

These are preliminary. The frozen analysis decides the verdicts of opening 1, and nothing in
this amendment changes them.

### Why a replication

`PROTOCOL.md` section 8: a positive claim needs its bar met on the lock-box and the same sign of
effect on orbits not used before, and an independent recomputation. H-graded looks positive, so
it is replicated. H-regular is **not** re-tested with a changed label: its verdict from opening
1 stands, and the pre-registered sensitivity rows are reported.

### Replication sets

No regular-radius measurement exists for any orbit of these sets at the time of writing.

| Set | Orbits | Why it is fresh | Selection (uses no outcome) |
| --- | --- | --- | --- |
| R1 post-freeze | Orbits generated by `experiments/080_lockbox/postfreeze.py` from the sealed family at mass points outside the catalogue's box | Not in any catalogue | Linearly stable by labeller A with a computable twist; 48 drawn with seed 20261225 from the sorted ids |
| R2 Sofia | `hristov/stab971`, the orbits with a rung-0 verdict "linearly stable" and twist status "ok" in experiment 061 (160 orbits; equal masses, zero angular momentum, four regions of the starting-state plane) | Validation tier; never measured with the neighbourhood tool | The 40 with the smallest scale-free period T* (ties by id) |
| R3 second mass family | `liliao_large/roadmap_case1` (development tier; the pilot's ladder was too short to measure it: 28 of 31 censored) | Uninformative before | 48 drawn with seed 20261225 from the sorted ids of orbits with a computable twist |

### Measurement

Scores S0 to S5 from `rfi.normal_form` (for R2: the values stored by experiment 061, computed
before any neighbour is run). Neighbourhood tool with the frozen thresholds and primary label;
the label with the departure bound off is reported beside it. Ladder: the nine rungs 1e-5 to
1e-1. 16 neighbours per rung. Horizon: 2,000 periods for R1 and R3; for R2, whose orbits are 3
to 60 times longer, the same length in scale-free time as 1,000 periods of the figure-eight
(N = 9,238 / T*, at least 100 periods), with the mid-run horizon at half of it.

### Bar

For each set: Spearman(S4, rho_50) minus Spearman(S0, rho_50) at least 0.10 with its 95%
bootstrap lower bound above 0. Uninformative with fewer than 30 orbits or more than one third
censored. S2 and S3 are reported beside S4.

**H-graded is called replicated** when the bar is met on R1 and on at least one of R2 and R3,
and no set shows a difference whose 95% upper bound is below 0.

### Budget

This is iteration round 2 of 4. No lock-box opening is used: R1 are generated orbits, R2 is
validation tier (logged in the registry), R3 is development tier.

### Amendment 2 (written 25 December 2026, 08:22 GMT): post-freeze targets limited to a seeded random subset

Written 25 December 2026, 08:22 GMT (file time). Copied into `PROTOCOL.md` when the opening-1 analysis has
been written (the frozen files are not changed before that).

**What happened.** Stage "generate" of `experiments/080_lockbox/postfreeze.py` was to follow the
sealed family by continuation to 4,226 lattice points outside the catalogue's mass box. The
cost model taken from the development family predicted 0.7 to 5 CPU hours. After 35 minutes 38
targets were done (22 not reached, 16 generated) at a mean of 89 CPU seconds per target, which
puts the whole lattice at about 100 CPU hours. The stage was stopped by the coordinator.

**What had been seen.** Only the status and cost of those 38 targets. No label, margin or score
of any post-freeze orbit had been read, and the frozen analysis had not run.

**Change.** The targets are a random subset of the lattice: the 4,226 target ids are sorted,
shuffled with numpy's default generator seeded with 20261225, and the first 500 are taken. The
frozen worker `postfreeze.generate_work` is run unchanged on them
(`experiments/081_postfreeze_subset/run_subset.py`), writing to the same `generated.jsonl`.
The 38 targets finished before the stop stay in the file (they are the first in lattice order,
a far corner of the lattice) and are scored with the rest; counts are reported for both groups.
The frozen script is then run with `--stages score`, and the frozen analysis after it.

**Rule for set R1 of Amendment 1.** If the subset yields fewer than 48 linearly stable orbits
with a computable twist, further batches of 250 targets are taken in the same shuffled order
until there are 48 or until 1,500 targets have been tried. R1 is uninformative below 30.

Nothing else changes. The bar of H-boundary and its "uninformative" rule are as frozen.

### Amendment 3 (plan written 25 December 2026, 09:26 GMT): replication of the graded result, extended

Written 25 December 2026, 09:26 GMT (file time), before any orbit of the two sets below was measured with
the neighbourhood tool. Copied into `PROTOCOL.md` with Amendments 1 and 2.

### What had been seen

- Opening 1, frozen analysis: H-graded met on the sealed family (S4 - S0 = 0.886, lower bound
  0.740, 141 orbits). Rank correlations with the regular radius there: S0 -0.05, S2 0.89,
  S3 0.78, S4 0.84 (the coordinator's preliminary numbers; the frozen analysis is the record).
- Amendment 1's sets: R2 (40 Sofia records) met the bar, weakly: S4's own correlation was 0.22
  with an interval containing 0, the 40 records were 25 distinct orbits, 32 were followed for
  only 100 periods, and S3 turned out to depend on the starting state of the orbit (factor 1.2
  to 222 between the two listed starting states of one orbit) while S0 and S2 do not. R3 (second
  mass family) was uninformative: 33 of 48 orbits censored above the ladder.
- R1 cannot be run: the 538 post-freeze targets tried gave 139 orbits, of which 4 are linearly
  stable (the linearly stable part of the opened family does not continue outside its catalogue
  box). Amendment 2's rule would stop at 1,500 targets with about 12, below the minimum of 30.
  **R1 is declared uninformative.**

### Consequence for Amendment 1's rule

Amendment 1 called H-graded replicated when its bar was met on R1 and on one of R2, R3. With R1
impossible that rule cannot be satisfied, whatever the data say. It is replaced, before the new
measurements, by the rule below. The verdict under the old rule is reported as well:
"not replicated under the rule of Amendment 1 (R1 uninformative)".

### New sets

| Set | Orbits | Selection (uses no outcome) |
| --- | --- | --- |
| R2b Sofia, distinct orbits | `hristov/stab971`: all 160 records with a rung-0 verdict "linearly stable" and twist status "ok" in experiment 061, reduced to distinct orbits with the orbit index of experiment 012 (first record by id of each orbit). The 40 records of R2 are re-measured under the new horizon rule | none beyond the reduction to distinct orbits |
| R4 development mass family, fresh sample | `liliao_large/roadmap_case2`: 48 linearly stable orbits with a computable twist, drawn with seed 20261226 from the sorted ids, excluding every orbit measured in the pilot (experiment 070) or the smoke test (experiment 080) | seeded draw |

### Measurement

As Amendment 1 (nine-rung ladder, 16 neighbours per rung, frozen thresholds and primary label,
the label with the departure bound off beside it), except the horizon of R2b:
N = max(300, round(9,238 / T*)) periods, mid horizon N/2. R4: 2,000 periods.

### Candidates and bars

S2 (twist reach) is registered beside S4, because S3 and therefore S4 depend on the starting
state and S2 does not. For each set and for each of S2 and S4:

- (a) Spearman(score, rho_50) minus Spearman(S0, rho_50) at least 0.10 with its 95% bootstrap
  lower bound above 0; **and**
- (b) the 95% bootstrap lower bound of Spearman(score, rho_50) itself above 0.

Uninformative with fewer than 30 orbits or more than one third censored.

**H-graded is called replicated for a score** when (a) and (b) hold for that score on both R2b
and R4. If they hold on one of the two, it is "replicated on one further family set". Otherwise
"not replicated".

### Budget

Still iteration round 2 of 4 (replication). No lock-box opening is used.
