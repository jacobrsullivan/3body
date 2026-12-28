# Campaign report, part A: the development phase

Written 24 December 2026. Units: G = 1. This part covers the work done on development data
before the sealed family was opened. It contains no result of the sealed-data run.

Paths are relative to the campaign folder `investigations/rf-influence-v1`. Every number is
copied from the file named beside it. Where two files disagree, the file written by a script
is used (list in section 10). Nothing is rigorous, and no claim of originality is made
(`CHARTER.md`).

## 1. Question and approach

The owner asked for a symbolic "influence" that tells which repeating three-body orbits keep
orderly neighbours. A design review showed that the goal as written cannot fail, so it was
replaced by four bounded hypotheses with pass marks fixed in advance. Data are split into
tiers, and the best-protected tier may be opened three times at most.

The owner's goal (`CHARTER.md`):

> Assume that "regular-forever" of a stable repeating orbit of a 3 body system is an emergent
> property of a unseen influence, and this influence can be described symbolically to be used to
> predict which 3-body system represent regular-forever stable repeating orbits. Research, design,
> test ... iteratively and systematically, keeping careful documentation to enable future
> researchers to replicate your findings, ... until you have found the solution.

Terms. A *repeating orbit* returns to its starting state after a period T, or after T followed
by a fixed rotation of the whole system. Its *multipliers* are the factors by which small
displacements grow over one period. It is *linearly stable* when every multiplier lies on the
unit circle: small displacements do not grow exponentially.

**Why the goal was replaced** (red-team review).

| Objection | Source |
| --- | --- |
| The assumption cannot fail: read generously it is Floquet's theorem plus a KAM theorem; read strictly it only claims that a formula exists | `PROTOCOL.md` section 1 |
| "Iterate until solved" always succeeds: of 50 candidates with no signal, the best reaches a median AUC of 0.73 on 40 test units (synthetic). AUC is the chance of ranking a positive case above a negative one; 0.5 is chance | `notes/04_red_team_design_review.md` |
| Catalogue orbits are not independent: a random split scores 0.997, a split by whole families 0.51 (synthetic) | same |

**The four hypotheses** (`PROTOCOL.md` section 1). S_bin is 1 when the orbit's margin
(section 4) is positive.

| Name | Statement |
| --- | --- |
| H-regular (primary) | On a sealed family S_bin predicts the measured outcome Y: linearly unstable orbits have Y = 0; linearly stable orbits with margin above 1e-2 have Y = 1 |
| H-graded | Among linearly stable orbits, the score S4 (section 7) ranks the measured size of the regular region better than the margin |
| H-boundary | Procedure P1 (section 5), fitted at anchor orbits, predicts the verdict of the other orbits better than models fitted to the anchors' labels, also just outside the catalogue's mass box |
| H-compress | A predictor reading the tidal harmonics only up to a fixed K predicts the verdict |

**Outcomes** (`PROTOCOL.md` section 2).

- **O1, the verdict:** "linearly stable", "linearly unstable" or "undecided" (section 4).
- **O3, the neighbourhood:** neighbours drawn at distance rho from the orbit are each followed
  for N periods and labelled (section 6). Y = 1 when at least 0.9 of 64 neighbours at
  rho = 1e-4 are "regular and near" after 2,000 periods.

**Data tiers** (`PROTOCOL.md` section 4; enforced by `src/rfi/catalog.py`).

| Tier | Use | Subsets |
| --- | --- | --- |
| Development | free | `benchmarks`; `liliao_large`: `roadmap_case1`, `roadmap_case2`; `liliao_planar`: `equal695`, `freefall316`; `hristov`: `sym4860_*`, `fig8sat821`, `chor164_*`, `chor462`, `new123`; families generated before the freeze |
| Validation | each use logged in `results/registry.csv` | `hristov`: `stab971`, `euler12431`, `euler_add332`, `euler421562` |
| Lock-box | sealed | `liliao_large`: `nonhier135445`, `spatial10059` (and `pianotrio`); `liliao_planar`: `unequal1349`; `hristov`: `free24582` |
| Post-freeze | generated after the freeze | orbits continued to mass points more than 2 grid steps outside every catalogue row |

The tiers were fixed after data acquisition. Before that, the acquisition scripts read the
sources' stability fields for every subset, the later lock-box subsets included, and stored
samples of them beside the scripts. On 25 December 2026 those files were moved into `sealed/`
folders (`data/SEALED_FILES.md`; `REPLICATION.md` section 2;
`notes/11_completeness_review.md`, finding 2). This paragraph was added on 25 December 2026,
after the fact-check of this report.

**Limits.** The budget is three openings and four iteration rounds; once spent, the campaign
reports "not supported within this budget" (`PROTOCOL.md` section 8).

## 2. What the influence is

To linear order, the neighbours of a repeating orbit feel only the orbit's own tide, a matrix
that repeats every period. Its Fourier coefficients fill Hill's matrix, whose spectrum gives
the multipliers. **With every harmonic kept this is a second way of computing the same
multipliers, not a prediction**; agreement with direct integration is a software check.

Terms (`experiments/020_hill_dev/README.md` section 2).

- **Tidal matrix G(t).** With displacements weighted by the square root of each mass,
  neighbours obey xi'' = G(t) xi. A positive eigenvalue of G is a direction that repels.
- **Fourier table.** The coefficients G_k of G over one period; "harmonic k" is G_k.
- **Hill's matrix.** A solution is a periodic function times exp(mu t) (Floquet's theorem).
  Inserting the Fourier table gives a matrix eigenvalue problem for mu. The other route
  integrates the linearised equations for one period.
- **Stability index.** rho = lambda + 1/lambda for a multiplier pair (lambda, 1/lambda); the
  pair is on the unit circle exactly when rho is real and between -2 and 2.

**Software check: the two routes agree.**

| Check | Result | Source |
| --- | --- | --- |
| Figure-eight orbit (three equal masses on one figure-eight curve): error of the Hill route in the four non-trivial exponents | 2.1e-4 at 14 harmonics, 1.6e-6 at 20, 8.3e-11 at 30, 4.0e-14 at 40 | `experiments/000_prototype_figure8/proto_results.json` |
| Same orbit, table cut at harmonic K | verdict wrong for K = 0 to 8, right from K = 10; index error in plain time 9e-3 at K = 16 and 8e-6 at K = 24 (6e-4 and 4e-8 with the clock of section 3) | `LOGBOOK.md` entry 2 (experiment 004; no stored output) |
| Harmonics up to 256, with the clock of section 3: coefficients equal the label's to 1e-6 | 21 of 21 benchmarks; 1,500 of 1,500 and 300 of 300 orbits of the two development mass families | `results/020_hill_dev/tables.md` |

**Routh's criterion as the simplest case.** In the circular Lagrange orbit the bodies sit at
the corners of a rotating equilateral triangle. Its tidal table holds only harmonics 0 and
+-2, so in the rotating frame the coefficients are constant. The characteristic polynomial in
the exponent s factors exactly (SymPy,
`experiments/002_routh_symbolic/routh_from_tidal_table.py`; stored output
`results/002_routh_symbolic/stdout_routh_from_tidal_table.txt`, written 25 December 2026; result
also in `LOGBOOK.md` entry 1):

    s^2 (s^2 + w^2)^3 (s^4 + w^2 s^2 + (beta/4) w^4),   beta = 27 (m1 m2 + m2 m3 + m3 m1) / M^2

Here w is the rotation rate and M the total mass. The opening two factors are forced by
symmetry. The quartic gives the four other exponents, imaginary exactly when beta < 1. That is
Routh's criterion: linearly stable exactly when beta < 1 (Hu, Long and Sun 2014, tag [FT],
attributing it to Gascheau 1843 and Routh 1875, tag [REC]; `data/benchmarks/PROVENANCE.md`).

**The time-averaged tide repels.**

| Statement | Result | Source |
| --- | --- | --- |
| Logbook, figure-eight: the constant term G_0 has eigenvalues 0, 0 (translations), 1.2565 twice, 1.5020 twice; it "repels in every direction" | one orbit | `LOGBOOK.md` entry 1 |
| Census: the trace of G_0 is positive and the tide cut at K = 0 is linearly unstable | 2,248 of 2,248 orbits | `results/020_hill_dev/summary.json`; `experiments/020_hill_dev/README.md` section 5.5 |
| Census: all four in-plane directions repel | 2,244 of 2,248 | same |
| Exceptions: the four hierarchical benchmarks (a close pair and a distant third body) have one slightly attracting direction | eigenvalue -0.002 to -0.010, in units of (2 pi / T)^2 | same |

So "repels in every direction" is not general. Corrected: the averaged tide always has a
repelling direction in the plane, because the trace of G is positive at every instant, and
alone it gave linear stability for none of the 2,248 orbits of the census
(`results/020_hill_dev/tables.md`, table Td). Where an orbit of the census is linearly stable,
the oscillating part of the tide does it: the sense in which the influence is "unseen".

**Limits.** The census covers samples of six development subsets in double precision. Harmonics
2 to 9 of the figure-eight are as large as the constant term (`LOGBOOK.md` entry 1), so
low-order averaging formulas are not expected to converge.

## 3. Can the table be shortened?

On development data, no. The number of harmonics the verdict needs grows with the orbit's own
content: the median ratio of K_min to K_90 is 1.5 to 2.0 in the three subsets where it can be
measured (terms below; `results/020_hill_dev/tables.md`, table Tb). At K = 0 and K = 1 the cut
tide calls every orbit linearly unstable, and in the sample of the mass family `roadmap_case2`
it does so up to K = 8 (same file, table Ta). A slowed clock halves the median number needed
in one family and leaves the median unchanged elsewhere.

Terms (`experiments/020_hill_dev/README.md` section 2). *K* is the highest harmonic read.
*K_min* is the smallest K on the test list from which the prediction equals the label at every
larger K. *K_90* is the smallest K holding 90% of the table's oscillating power. *Balanced
accuracy* is the mean of the shares of linearly stable and of linearly unstable orbits called
right; a constant rule scores 0.5. The *clock* replaces time by a variable that runs slowly
when bodies are close; the multipliers do not change.

**Balanced accuracy against K, with the clock** (`results/020_hill_dev/tables.md`, table Ta).

| Subset (linearly stable / linearly unstable by the label) | K = 4 | 8 | 16 | 32 | 64 | 256 |
| --- | --- | --- | --- | --- | --- | --- |
| benchmarks (10 / 11) | 0.850 | 0.900 | 1.000 | 1.000 | 1.000 | 1.000 |
| `roadmap_case2`, the development mass family (665 / 835, weighted to 35,895) | 0.500 | 0.500 | 0.768 | 0.999 | 1.000 | 1.000 |
| `fig8sat821`, long equal-mass orbits (12 / 233) | 0.500 | 0.500 | 0.542 | 0.542 | 0.542 | 0.708 |

**Harmonics needed by linearly stable orbits** (same file, tables Tb and Tc).

| Subset | Orbits | K_min with the clock: 10%, median, 90% | Median K_min, plain time | Median K_min / K_90 |
| --- | --- | --- | --- | --- |
| benchmarks | 10 | 2, 4, 12 | 4 | 1.50 |
| `roadmap_case2` | 665 | 16, 16, 24 | 32 | 1.60 |
| `roadmap_case1` | 300 | 6, 8, 12 | 8 | 2.00 |
| `fig8sat821` | 12 | 128, above 256, above 256 | above 256 | not measurable |

Further facts (`experiments/020_hill_dev/README.md` sections 5.2 to 5.6):

- At K = 0 and K = 1 every orbit is predicted linearly unstable (6,744 of 6,744 cases each).
- The clock lowers K_min for 664 of 665 `roadmap_case2` orbits; in `roadmap_case1` it lowers
  it for 121, leaves 54 and raises 125.
- As a fraction of the number of harmonics that hold the tidal table to 1e-6, K_min has 10%,
  50% and 90% points 0.35, 0.41, 0.47 in `roadmap_case2` (665 orbits) and 0.15, 0.21, 0.34 in
  `roadmap_case1` (300 orbits) (`experiments/020_hill_dev/README.md` section 5.3;
  `results/020_hill_dev/per_orbit_kmin.json`; recomputed on 25 December 2026 by the checker of
  `REPORT.md`, `LOGBOOK.md` entry 11).

**Conclusion and limits.** These data hold no short table, so H-compress is expected to fail
for a small fixed K. The protocol's bar is at K = 16 (balanced accuracy at least 0.90), where
the development family scores 0.768. A rule fitted to labels on the same harmonics is another
candidate and is not bounded by this result. Double precision; samples, not whole subsets; K
above 256 not run; the K list is coarse, so ratios carry a factor 1.3 to 2.

## 4. Labels

Every test needs a trustworthy verdict for each orbit. Labeller A computes a signed margin on
a ladder of precisions and declines to decide when its runs disagree. Its original rule was
wrong for 281 of 971 published orbits; an independently written labeller B gives no opposite
verdict on any compared record where both decide (2,000 sampled development orbits, 21
benchmarks and 1,283 Sofia records; sources in the table below).

**The margin** (`PROTOCOL.md` section 2). In the plane, eight multipliers are forced by
symmetry and are never tested. The other four form two pairs with indices rho_1 and rho_2. The
margin is the smallest of 2 - |rho_1|, 2 - |rho_2| and the gap between the indices, with a
sign: positive exactly when both pairs are on the unit circle and do not coincide.

**Labeller A** (`src/rfi/labels.py`) makes three double-precision runs, two from the state
moved by one unit in the last place. It decides when the margins agree in sign and |margin|
exceeds 10 times an error estimate, which grows with the *closure error* (how far the
catalogue state misses its own start after one period). Otherwise it repeats at 80, 113, 160
and 224 bits, then reports "undecided".

**Audit against published multipliers** (Sofia databases: equal masses, planar, zero angular
momentum; `results/010_label_audit/tables.md`).

| Quantity | Value |
| --- | --- |
| Records audited; decided in double precision | 3,285; 1,697 |
| Decided records with published multipliers or angles; of these with the published sign | 1,210; 1,210 |

**The failure of the original rule**, on the 971 orbits that the Sofia group publishes as
linearly stable (same file).

| Rung-0 rule | Decided | Decided wrongly |
| --- | --- | --- |
| Original: two runs from the same rounded state; "linearly unstable" when the largest multiplier exceeded 10 twice | 562 | 281 |
| Current rule | 210 | 0 |

The cause: both runs shared the error made by rounding the catalogue state to 16 digits. On
orbits with close approaches the margin responds to that rounding far more than to the
integrator's tolerance, so two agreeing runs were both wrong.

**Labeller B** (`src/rfi_b/`) was written without reading A's code: another integrator, and
the symmetry directions removed by a change of coordinates.

| Comparison | Result | Source |
| --- | --- | --- |
| 2,000 sampled `roadmap_case2` orbits | 2,000 verdicts agree; margin difference median 2.8e-10, largest 1.3e-09, explained by the catalogue's closure error (median 7.1e-11) | `results/011_labeller_b/tables.md` |
| 21 benchmarks; 1,283 Sofia records | 21 expected verdicts; 0 opposite verdicts | `experiments/011_labeller_b/README.md` sections 6.1, 6.6 |

**Marginal orbits.** An orbit is *marginal* when |margin| < 1e-6; for a pair near +1 or -1
that is a stability angle within 1.6e-4 turns of 0 or 1/2.

| Fact | Value | Source |
| --- | --- | --- |
| Published linearly stable orbits that are marginal | 441 of 971 | `experiments/010_label_audit/README.md`, recommendations |
| Records with published margin below 1e-6 decided in double precision | 0 of 530 | `results/010_label_audit/tables.md` |
| Rows their source does not flag that come out linearly stable at 224 to 320 bits | 7, margins 1.98e-55 to 2.22e-34 | `experiments/010_label_audit/README.md` section 4 |

So a missing flag does not mean "linearly unstable", and every score is given by margin
stratum.

**Krein-signature caveat.** Each pair on the unit circle carries a sign, its Krein signature.
Two pairs that meet can leave the circle only if their signs are opposite (Krein's theorem;
tagged "recalled" in `experiments/011_labeller_b/README.md`). The margin also falls to zero
where pairs of equal sign meet, which cannot destabilise: this was the case for 47 of 47
sampled `roadmap_case1` orbits whose margin was the gap term, and for 3 of 4 hierarchical
benchmarks (`results/011_labeller_b/krein_check.json`). The pipeline does not compute
signatures; it stores the smaller of 2 - |rho_j| beside the margin.

**Limits.** No interval arithmetic: a verdict rests on two precisions agreeing. The ladder ran
on a sample. The audit covers equal masses only; other cases rest on the 21 benchmarks and
unit tests.

## 5. Linear-stability boundaries in the masses

In the development family the boundary between linearly stable and linearly unstable orbits is
a curve in the plane of two masses. No compact formula for it was found. Interpolating the
stability coefficients between "anchor" orbits works from about 75 anchors up, and fails
across gaps.

The family is `liliao_large/roadmap_case2`: 35,895 orbits with m3 = 1, m1 up to 27.4, m2 up to
37.9; 16,739 linearly stable, 19,156 linearly unstable
(`experiments/030_boundary_surrogate/README.md`). A close pair turns three times, backwards,
while the third body goes round once (`results/032_boundary_physics/score_summary.json`).

**The anchor surrogate P1** fits the two coefficients that determine the indices, at anchors
spread over the mass plane without labels, by a spline in log masses; then it applies the
exact margin formula (`results/030_boundary_surrogate/tables.md`, tables T3 and T4).

| Anchors | P1: balanced accuracy on the other orbits (wrong verdicts) | Best label-only model, picked with hindsight (wrong verdicts) |
| --- | --- | --- |
| 30 | 0.9342 (2,357) | 0.9687 (1,123) |
| 100 | 0.9853 (514) | 0.9801 (687) |
| 300 | 0.9989 (37) | 0.9848 (521) |
| 1,000 | 0.99997 (1 of 34,895) | 0.9884 (404) |

Limits of P1 (`experiments/030_boundary_surrogate/README.md`). Across a gap in the mass plane
it averages 0.68 to 0.73 over nine layouts, against 0.83 to 0.85 for the best label-only
model; within 0.2 in log mass of the anchors it keeps 0.98 to 0.999. It was tuned on this one
family, so its scores are optimistic. It is an interpolation
table with one term per anchor: a weaker statement than Routh's criterion, which needs no
anchors.

**The search for a compact formula** used symbolic regression, an automated search over short
formulas; size is counted in nodes (operators, variables, constants).

| Test | Result | Source |
| --- | --- | --- |
| Check on 8,000 synthetic Lagrange orbits | Routh's form recovered in 4 of 5 splits | `experiments/031_boundary_symbolic/README.md` section 3 |
| Development family: formula of 22 nodes on held-out blocks; separately fitted formulas on two held-out bands | 0.957, against 0.972 for a pair of fitted conics; 0.504 and 0.967 | `results/031_boundary_symbolic/p2_summary.csv` |
| Best single combination of masses, m1 + 0.25 m2, scored where it was chosen | 0.979 | `results/031_boundary_symbolic/collapse_scan.csv` |

The negative result: accuracy keeps rising with each added constant, and the chosen formulas
differ from split to split. The test blocks were looked at more than once.

**Two mechanisms** (`experiments/032_boundary_physics/README.md` section 2). No orbit of the
family has complex indices.

| Piece | Event | Boundary rows | What happens |
| --- | --- | --- | --- |
| A, the *fold* | index 1 reaches +2 | 112 of 375 | followed in its rotation angle at fixed masses, the family turns around in scale-free angular momentum. The sign of a test built on this equals the side of +2 on which index 1 lies for 35,895 of 35,895 orbits (`results/032_boundary_physics/score_summary.json`, key `fold_vs_rho1`): an identity of mechanics that recomputes this part of the label, not a prediction |
| B, *period doubling* | index 2 reaches -2 | 263 of 375 | orbits of twice the period branch off (18 converged solutions, some possibly the same orbit reached twice; their linear stability was not computed). No quantity of the orbit itself was found that marks the event |

**Published criteria for triple systems** on these orbits
(`results/032_boundary_physics/score_summary.json`); AUC as in section 1.

| Criterion (tag as in the experiment's README) | Orbits on its favourable side | AUC |
| --- | --- | --- |
| Hill-type (Georgakarakos 2008, arXiv:1408.5431, [read]) | 0 of 35,895 | 0.894 |
| Mardling and Aarseth 2001; Eggleton and Kiseleva 1995; Vynatheya et al. 2022 (all [read] in arXiv:2207.03151) | 0; 0; 0 | 0.805; 0.842; 0.824 |
| Routh's beta < 1 | 0 | 0.474 |

Every criterion puts all orbits, the linearly stable ones included, on its unfavourable side.
This is no contradiction: the criteria concern escape or exchange for generic starting phases,
and these orbits are phase-locked.

**Continuation** follows a family from one mass point to the next, correcting the orbit at
each step (`src/rfi/continuation.py`).

| Test | Result | Source |
| --- | --- | --- |
| 500 random and 300 near-boundary catalogue orbits refined | 0 verdicts changed | `results/040_continuation/tables.md` |
| One orbit continued to 200 catalogue mass points | 200 of 200 are the catalogue's orbits: one family | same |
| Extension beyond the catalogue, four directions | 1.3 to 7.6 times further in mass, linearly stable throughout; it ends where the orbit becomes two circuits of an orbit of half the period (for example at m2 = 97.386 for m1 = 10.9) | `experiments/040_continuation/README.md` section 2c |

**The figure-eight's mass interval** (m1 = m2 = 1, m3 varied;
`results/040_continuation/figure8_summary.json`). Simó's offsets "dnu" were read in
`data/benchmarks/PROVENANCE.md`, tag [FT preprint].

| End | m3, double precision | dnu here | dnu, Simó |
| --- | --- | --- | --- |
| lower | 0.9998791096759 | -2.3266e-5 | -2.32e-5 |
| upper (a fold) | 1.0000403005783 | +0.77557e-5 | +0.77e-5 |

The values agree with Simó's to the digits he prints if his digits are truncated and not
rounded (differences 6.6e-8 and 5.6e-8 in dnu; `results/040_continuation/tables.md`,
section 3); runs at 113 bits differ from the double-precision values by 8.6e-16 and 8.8e-16.

**Limits.** One family; rung-0 labels; planar orbits and in-plane displacements only.
Literature values come from the provenance file, not from the papers. The low-mass ends of
the family were not resolved.

## 6. Measuring regular motion around an orbit

Outcome O3 comes from direct simulation and uses no linearised equation: displace the orbit in
many random directions, follow each neighbour for N periods, and count those whose motion
stays orderly. On control orbits the tool returns both outcomes. It also showed that "orderly"
and "stays near the orbit" differ, and that one of its two indicators misjudges slow
modulations in short runs.

**The measurement** (`src/rfi/neighbourhood.py`; `experiments/050_o3_dev/README.md` section 3).

| Element | Definition |
| --- | --- |
| Distance rho | a mass-weighted size of the displacement, unchanged when the whole system is rescaled |
| Draw | uniform in phase along the orbit and in direction, with directions that only shift, rotate, rescale or change energy or angular momentum removed; the neighbour keeps the orbit's exact energy and angular momentum |
| Early stops | close approach (a pair closer than 0.01 of the orbit's closest distance), escape (beyond 10 times its largest separation), unreliable (energy error above 1e-9) |
| MEGNO | a time-averaged measure of how fast nearby paths separate: at most about 2 here for orderly motion, growing with time for chaotic motion |
| Frequency drift | relative change of the main frequency between the two halves of the run |
| "Regular" | alive at N, MEGNO at most 3.0, drift at most 1e-7; thresholds fixed from controls beforehand |

**Controls:** share of regular neighbours for N = 2,000 periods, 64 neighbours per distance
(`results/050_o3_dev/tables.md`).

| Control orbit | Linear verdict | rho = 1e-4 | 1e-3 | 1e-2 |
| --- | --- | --- | --- | --- |
| Figure-eight | linearly stable | 1.00 | 1.00 | 0.33 |
| Lagrange, beta = 1.006 | linearly unstable, growth 0.17 per period | 0.81 | 0.70 | 0.08 |
| Lagrange, beta = 9; Euler (three bodies on a line) | linearly unstable | 0.00 | 0.00 | 0.00 |
| Development orbit, margin +0.0307 | linearly stable | 1.00 | 0.56 | 0.00 |
| Development orbits, margins -0.0032 and -1.265 | linearly unstable | 0.00 | 0.00 | 0.00 |

**The linearly unstable orbit with regular-looking neighbours.** Just outside Routh's range
(beta = 1.006) about 0.8 of the neighbours pass both indicators. They do not stay near the
orbit: their excursion grows to 10 to 80 times that of the opening period, then settles
(`experiments/050_o3_dev/README.md` section 7.2). A label "departed" (excursion above 10 times
that of the opening period) lowers this control's share to 0.00 at rho = 1e-4 and leaves the
linearly stable controls unchanged. The factor 10 was chosen after seeing these controls, with
a thin margin.

**Sensitivity** (`experiments/050_o3_dev/README.md`).

| Question | Result | Section |
| --- | --- | --- |
| Labels changing when N is doubled, 3,584 neighbours | 3.3% from 500 to 1,000; 2.5% from 1,000 to 2,000 | 6.4 |
| Development orbit at rho = 1e-3, longer runs | share 0.56, 0.59, 0.91 at N = 2,000, 4,000, 8,000 | 6.4 |
| Same cell at drift thresholds 1e-8, 1e-7, 1e-6; MEGNO alone | 0.22, 0.56, 0.88; 0.91 | 6.3 |
| Labels at N = 2,000 against N = 8,000, 576 neighbours | 14.2% disagree with the drift test; 5.6% with MEGNO alone | 7.3 |
| Synthetic signal with a slow modulation | flagged falsely when the half run holds fewer than about four periods of the modulation | 8 |

**Limits.** Every share is "regular for N periods at distance rho": slow chaos passes as
regular, and slow regular modulation fails as chaotic. The thresholds come from two orbits;
the long runs cover nine cells picked because they were still moving.

## 7. Twist and graded scores

The twist says how the rotation rates of neighbours change with their distance from the orbit.
A twist that is not degenerate, with no low-order resonance, is the condition of a KAM theorem
that guarantees many regular neighbours. The tool reproduces published twist values, supplies
graded scores, and finds on two grid lines of the development family a sign change of the
twist determinant between neighbouring linearly stable orbits; by continuity the twist is
degenerate somewhere between them (terms below).

Terms (`experiments/060_twist_dev/README.md`; `notes/03_kam_normal_form_and_regularity_tests.md`).

- **Stability angles.** Near a linearly stable planar orbit, neighbours circle it in two
  modes, by omega_1 and omega_2 turns per period.
- **Twist matrix tau.** To leading order each rate shifts in proportion to the modes' actions
  I (squared amplitudes): omega becomes omega + tau I. Multiplied by T |H| (period times
  energy), the 2 x 2 matrix tau is free of scale. The twist is *degenerate* when its
  determinant is zero.
- **Resonance of order n.** A relation k1 omega_1 + k2 omega_2 = integer with |k1| + |k2| = n.
- **The KAM statement.** No resonance up to order 4 and a non-degenerate twist give
  quasi-periodic motions of positive measure around the orbit (quoted in the note from
  arXiv:2612.37210v1, tag [FT]; planar form in Kapela and Simó, arXiv:1105.3235, tag [FT]).
  The condition is sufficient only.

**Validation** against Kapela and Simó's intervals as read in the note
(`results/060_twist_dev/validation.json`).

| Orbit | Published interval of the determinant | Computed |
| --- | --- | --- |
| Figure-eight | [-15.373, -15.372] | -15.3723797728 |
| Rotating eight, M = 0.0048828125 | [-15.497, -15.496] | -15.4962985173 |

A second rotating eight was checked too. Every computed entry of the three matrices lies in
its interval except one: at M = 0.0048828125 the off-diagonal entry has the published size
and the opposite sign, as the note had found; not resolved.

**The scores** (`PROTOCOL.md` section 5; larger means a larger predicted regular region).

| Score | Definition |
| --- | --- |
| S0 | the margin |
| S1 | distance to the nearest resonance up to order 8, weighted by the order squared |
| S2, twist reach | smallest action in one mode at which the twist shifts the rates onto a resonance of order at most 4 |
| S3, normal-form radius | where the change of variables removing the low-order terms stops being close to the identity |
| S4 | the smaller of S2 and S3: the registered candidate |
| S5 | ratio of the smaller to the larger eigenvalue of tau; reported only |

**The degenerate-twist curve** (300 sampled linearly stable `roadmap_case2` orbits).

| Fact | Value | Source |
| --- | --- | --- |
| Determinant positive; negative | 102; 198 | `results/060_twist_dev/part3_tables.md` |
| Ratio of the two eigenvalues | median 3.5e-3; smallest 4.1e-6 | same |
| Along m1 = 11.4 | scale-free determinant +58.4 at m2 = 3.3, -632 at m2 = 3.4; zero interpolated at 3.308; nearest resonance of order at most 3 at 0.010 turns | `results/060_twist_dev/degenerate_scan.json` |
| Along m2 = 1.5 | sign change between m1 = 10.4 and 10.5; zero interpolated at 10.497 | same |

By continuity the determinant vanishes on a curve through linearly stable orbits: an
inference from two grid lines in double precision. The KAM condition fails there; being
sufficient only, it then says nothing about the motion.

**The 971 published orbits** (validation tier, logged; `results/061_twist_stab971/summary.json`).
Of 210 decided linearly stable in double precision, 160 have a twist within the tool's error
threshold. Among these the smallest scale-free |determinant| is 25.7 (the figure-eight) and
the smallest eigenvalue ratio 4.7e-5; no degenerate twist was met. The other 811 have no
value.

**Limits.** Double precision, no interval arithmetic. Slow angles below about 2e-4 turns were
not attempted. The tool's error estimate was too small by up to a factor 9.1 on paired
catalogue rows; its threshold allows for that. S2 and S3 are heuristics with one calibration
point (the figure-eight).

## 8. Pilot of the main test

The pilot ran the whole pipeline on the two development mass families: 104 orbits, 16,640
neighbour runs of 2,000 periods (`experiments/070_regular_pilot/README.md`). No linearly
unstable orbit had Y = 1; linearly stable orbits had Y = 1 reliably only with margin above
1e-2. An adversarial verifier confirmed the numbers and corrected three readings, and the
design changed before the freeze; the verifier also listed 15 defects.

**H-regular in `roadmap_case2`** (72 orbits, 8 per margin stratum, rho = 1e-4, N = 2,000).
Table cells: S_bin = 1 and Y = 1 / S_bin = 1 and Y = 0 / S_bin = 0 and Y = 1 / S_bin = 0 and
Y = 0.

| Label of a neighbour | Table | Balanced accuracy: sample; weighted to the family | Y = 1 in the four linearly stable strata, smallest margin leftmost |
| --- | --- | --- | --- |
| With the drift test (the pilot's own) | 19 / 13 / 0 / 40 | 0.877; 0.966 | 0, 4, 7, 8 of 8 |
| Without it (the protocol's primary) | 24 / 8 / 0 / 40 | 0.917; 0.971 | 3, 6, 7, 8 of 8 |

Sources: `results/071_regular_pilot_verify/stats_recompute.json`;
`results/080_lockbox_smoke/pilot_reanalysis/pilot_comparison.md`
(`experiments/080_lockbox/README.md` section 6).

**H-graded in `roadmap_case2`** (32 linearly stable orbits; Spearman rank correlation with
rho_50, the distance at which the regular share falls to one half; same sources).

| Label | S0 | S2 | S4 | S4 minus S0 [95% interval, orbits resampled as one group]; interval when resampled inside strata | rho_50 inside / below / above the ladder |
| --- | --- | --- | --- | --- | --- |
| With the drift test | 0.831 | 0.763 | 0.928 | +0.097 [0.00, 0.23]; inside strata [0.01, 0.17] | 19 / 13 / 0 |
| Without it | 0.563 | 0.909 | 0.866 | +0.303 [0.05, 0.58]; inside strata [0.14, 0.46] | 28 / 2 / 2 |

The intervals depend on the resampling. `results/071_regular_pilot_verify/stats_recompute.json`
resamples the 32 orbits as one group; `results/080_lockbox_smoke/pilot_reanalysis/pilot_comparison.md`
resamples inside strata of S0, which is the protocol's rule (`PROTOCOL.md` section 6), and also
lists the pilot's own [0.06, 0.59] for the label without the drift test.

In `roadmap_case1` all 32 sampled orbits have Y = 1; with one class the test is
uninformative. A logistic regression on masses, period and closest approach scores 0.864 on
the `roadmap_case2` sample; S_bin is not separated from it.

**The verifier** (`experiments/071_regular_pilot_verify/README.md`).

| Finding | Detail |
| --- | --- |
| Confirmed | every headline statistic, recomputed from the raw files with independent code; 656 of 656 stored neighbour runs reproduced; no leak found |
| Corrected | "13 of 32 linearly stable orbits have Y = 0" describes the drift test at N = 2,000; at N = 8,000 the same neighbours give a share of at least 0.9 for 6 of the 13 |
| Corrected | by the pilot's own minimum (20 orbits in each class of Y) the test was uninformative: 19 orbits had Y = 1 |
| Corrected | the "departed" bound is harmless only with the drift test on; without it the bound decides 370 labels and the Y of 3 orbits |

**Design changes that followed** (`PROTOCOL.md` sections 2 and 7; `LOGBOOK.md` entries 5, 6).

| Change | Reason |
| --- | --- |
| "Regular and near" is judged by MEGNO, escape, close approach and departure (bound 10); the drift test is reported beside it | the drift test cannot resolve slow angles at N = 2,000 |
| Nine distances from 1e-5 to 1e-1; 64 neighbours at rho = 1e-4 | the five-step ladder bracketed neither family |
| H-regular is judged by two exact one-sided bounds: (i) linearly stable orbits with margin above 1e-2 have Y = 1, lower bound at least 0.85; (ii) linearly unstable orbits have Y = 1 in at most 5%, upper bound | a resampling interval cannot bound an empty cell; at pilot size the exact bound for (ii) is 0.254 |
| Sample: 64 orbits in the top linearly stable stratum, 32 in the other three, 64 per linearly unstable stratum, 32 undecided | bar (ii) needs the larger counts |

**Limits.** Development data, eight orbits per stratum. S4 was chosen under the label with the
drift test; under the protocol's label S2 ranks above it. The re-analysis returns "met" for
H-graded under the protocol's label; its README adds that a bar and a label chosen with this
family in view are "not evidence".

## 9. Canonical forms, duplicates and families

Before any split, each catalogue row needs an identity that does not depend on how the orbit
was written down, and a family, so that copies of one orbit cannot sit on both sides of a
split. The index was built without reading or computing any stability quantity
(`experiments/012_canonical/README.md`).

**Counts** (`results/012_canonical/readme_tables.md`).

| Group | Records | Distinct orbits | Families |
| --- | --- | --- | --- |
| Sofia databases (`hristov`) | 471,427 | 230,450 | 31 |
| `liliao_large` | 210,549 | 210,086 | 1,109 |
| `liliao_planar` | 2,360 | 2,358 | 1,256 |
| All, with the 21 benchmark records | 684,357 | 442,572 | 2,374 |
| Development / validation / lock-box tier | 77,626 / 435,296 / 171,435 | 72,145 / 212,416 / 158,884 | 42 / 26 / 2,350 |

**Rules** (`src/rfi/canonical.py`; `experiments/012_canonical/FAMILY_RULES.md`, frozen before
any source flag was read).

| Item | Rule |
| --- | --- |
| Identity | the same orbit up to scale, mass unit, body order, starting phase, rotation, mirror image and time direction |
| Fingerprint | time averages and extremes of the three pair distances; one orbit when fingerprints differ by at most 1e-5 and scale-free periods T* by at most 1e-6 |
| Families | by mass sheet (3 families, the largest with 135,445 orbits); by cell of the starting-state plane for equal-mass orbits; by name or topological word elsewhere |

**Findings** (`experiments/012_canonical/README.md`).

- `roadmap_case1` lists 85 orbits twice, and every row is three circuits of a shorter orbit.
- The spatial catalogue lists 378 orbits twice and holds 54 pairs of *twins*: different orbits
  with equal time averages and different extremes. There are 93 twin groups in all.
- 79 lock-box records (69 orbits) are also listed in an open tier.

**Unresolved** (`experiments/012_canonical/README.md`, section "Unresolved cases"; the doubtful
pairs are listed in `results/012_canonical/unresolved_cases.json`, which also holds a fourth
pair, `freefall316` F12 / F13, that the README calls one orbit by the rule used for the Sofia
databases).

| Case | State |
| --- | --- |
| Family rule for the spatial catalogue | names are ranks by period, not lineages; one of 1,106 families holds 2,792 of 9,681 orbits; needs a protocol decision |
| `roadmap_case1` | exact triple covers or not: undecided |
| Two pairs with a fingerprint distance between 1e-5 and 1e-3 and one pair with equal fingerprints and different words; five twin pairs in different families | kept as different orbits; listed |
| 95 records without a usable fingerprint | each its own orbit; a copy among them would not be seen |
| Sofia rows listed only in the 60-digit file | cannot be checked beyond their digits |

**Limits.** On the Sofia check the fingerprint missed 5 of 922 copies and failed to separate 1
of 684 pairs of different orbits. Sofia rows are not integrated: rows with the same published
T* digits count as one orbit.

## 10. Limits of the development phase

**Not rigorous.** No interval arithmetic anywhere; a verdict rests on two precisions agreeing.
O3 is a finite measurement. The KAM condition is sufficient only. Every interval resamples
orbits of one family and treats them as independent.

**Not run.**

- The multiprecision ladder for whole catalogues; for the 971 published orbits alone it is
  estimated at 187 CPU hours (`experiments/010_label_audit/README.md` section 5).
- Genuinely three-dimensional orbits, and displacements out of the plane, in any experiment.
- Runs longer than 8,000 periods.
- Scoring of any candidate on the validation tier: its four uses were audits and descriptive
  jobs (`results/registry.csv`).

**Known weak points.**

- One development family holds both verdicts; all mass families come from one source.
- Choices made with development scores in view: P1's variables, the block layout of the
  formula search, the candidate S4, the margin threshold 1e-2, the departure bound 10.
- Without the drift test, the departure bound decided the Y of 3 of 72 development orbits, all
  with margins of size 1e-4 or below (`PROTOCOL.md` section 7).
- Slow instabilities cannot show in 2,000 periods: 2 of the 19,156 linearly unstable
  development orbits grow by less than a factor 10 in that time
  (`experiments/071_regular_pilot_verify/README.md` section 7).
- Single neighbours can be reproduced only from the stored reference states.
- The shared labeller was replaced while experiments 020, 060 and 070 ran; each relabelled
  afterwards, and one row of experiment 060 changed, to "undecided" (their READMEs).
- Background searches were short and are not a literature review.

**Disagreements between files.**

| Item | One file | Another file | Used here |
| --- | --- | --- | --- |
| Ratio K_min / K_90 | "1.3 to 3", `LOGBOOK.md` entry 4 | "roughly 1 to 3", `experiments/020_hill_dev/README.md` | `results/020_hill_dev/tables.md` |
| K that carries H-compress | 32 proposed, `experiments/020_hill_dev/README.md` section 6 | 16, `PROTOCOL.md` section 7 | the protocol |
| Development orbits "hierarchical" | yes, from an unsaved check, `experiments/031_boundary_symbolic/README.md` | "not hierarchical in the usual sense", `experiments/032_boundary_physics/README.md` | `results/032_boundary_physics/score_summary.json` |
| Pilot orbits "whose neighbours leave" | 3, `experiments/070_regular_pilot/README.md` | 6, `experiments/071_regular_pilot_verify/README.md` | the verifier |
| Pipeline of the main test | scripts of experiment 070, `PROTOCOL.md` section 5 | the copy in experiment 080, `experiments/080_lockbox/README.md` section 4 | see `REPLICATION.md` |
| S4 minus S0, 95% interval (with the drift test; without it) | [0.00, 0.23]; [0.05, 0.58], `results/071_regular_pilot_verify/stats_recompute.json` | inside strata [0.01, 0.17]; [0.14, 0.46], and the pilot's own [0.00, 0.23]; [0.06, 0.59], `results/080_lockbox_smoke/pilot_reanalysis/pilot_comparison.md` | both shown in section 8 |
| Spatial-catalogue orbits listed more than once | 383, `LOGBOOK.md` entry 3; 381, `data/liliao_large/PROVENANCE.md` caveat 5 | 378 listed twice, `experiments/012_canonical/README.md` | 378, which fits `results/012_canonical/readme_tables.md` (10,059 records, 9,681 distinct orbits) |
