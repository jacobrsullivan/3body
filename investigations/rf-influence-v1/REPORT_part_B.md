# Campaign report, part B: the sealed-data test

Written 25 December 2026. Units: G = 1. This part covers the one opening of sealed data, its
checks and the replication of one result. It stands beside part A (`REPORT_part_A.md`), which
holds the development phase and the fuller definitions. It was brought up to date later on the
same day, after the results of Amendment 3 (section 7) and of experiment 083 (section 6) were
in; the changed passages and the checks made on them are listed in
`notes/09_report_part_B_factcheck.md`, section "Addendum, 25 December 2026".

Paths are relative to the campaign folder `investigations/rf-influence-v1`. Every number is
copied from the file named beside it; a script-written file is cited where one was found, a
README otherwise. A few counts are marked "computed for this report": they were counted from
the files named with them and are listed in `notes/09_report_part_B_factcheck.md`. Short names:
**run folder** = `results/080_lockbox/liliao_large__nonhier135445`;
**frozen tables** = `analysis/tables.md` in the run folder; **verdict file** and **frozen
summary** = `verdicts.json` and `summary.json` in the same `analysis` folder; **082**, **084**,
**090** = the README of `experiments/082_opening1_recompute`, `084_opening1_diagnosis`,
`090_replication`.

Two kinds of result are kept apart. **Confirmatory:** the four verdicts of the frozen analysis,
and replication verdicts under rules written before the measurement (section 7 says where that
holds only in part). **EXPLORATORY:** everything from experiment 084, which was chosen, defined
or fitted after the outcomes were seen, and from experiment 083 everything measured beyond
2,000 periods; it is marked each time and changes no verdict.

Wording: "regular" always means "regular for N periods at distance rho by the indicators of the
neighbourhood tool", with N = 2,000 unless another N is given. The "regular region" of an
orbit is the range of distances rho within which at least half of its neighbours are regular
and near (section 1) for N periods; its measured radius is rho_50. Nothing here is rigorous,
and no claim of originality is made (`CHARTER.md`).

## 1. The test in one page

One sealed family of 135,445 orbits was opened once, under a protocol whose text, code and
configuration had been fixed by checksum beforehand. Of the four hypotheses, one was met
(H-graded), two were not met (H-regular, H-compress) and one was uninformative (H-boundary).

**Terms** (fuller in part A, sections 1, 4 and 6).

- **Margin.** A signed number computed from the orbit's multipliers (the factors by which small
  displacements grow over one period). It is positive exactly when the orbit is *linearly
  stable*: small displacements do not grow exponentially. **S_bin** = 1 when the margin is
  positive.
- **Stratum.** A band of the margin: st1 to st4 are linearly stable with margin in (0, 1e-4],
  (1e-4, 1e-3], (1e-3, 1e-2], above 1e-2; un1 to un5 are linearly unstable with margin in
  [-1e-4, 0), [-1e-3, -1e-4), [-1e-2, -1e-3), [-1e-1, -1e-2), below -1e-1.
- **Neighbour.** A copy of the orbit displaced by a distance rho (a mass-weighted, scale-free
  size) and followed for N periods. It is **"regular and near"** when it reaches N without
  escape or close approach, its MEGNO (a time-averaged measure of how fast nearby paths
  separate) is below 3.0, its energy error is below 1e-9, and it has not **departed**: its
  excursion stays within 10 times that of its opening period (`PROTOCOL.md` section 2).
- **Y.** 1 when at least 0.9 of 64 neighbours at rho = 1e-4 are regular and near after 2,000
  periods. **rho_50** is the distance at which that share falls to 1/2.
- **Balanced accuracy.** The mean of the shares called right in each of the two true classes
  (Y = 1 and Y = 0 for H-regular; linearly stable and linearly unstable for H-boundary and
  H-compress); 0.5 is chance. "Weighted" means each stratum counts by its share of the family.

**What was frozen** (`LOGBOOK.md` entry 6). The test suite passed (295 tests) before the freeze.

| Item | SHA-256 |
| --- | --- |
| `PROTOCOL.md`, version 1.0 | `ee87927639160f4c195d1f3abf813faf842f1282cbd3c5103e6856abca88e120` |
| `experiments/080_lockbox/FREEZE_MANIFEST.txt` (every code, config, loader and environment file of the run) | `c09c1b021f88682810c10c63c1897fcbaf3180c7d07e28126be91db4b3339ed6` |
| `experiments/080_lockbox/config_lockbox.json` | `ca2bcb71238e4f7229af1fdd873e8f8b5671f0801e2685abe0547d90c7442c92` |

The verdict file records that no code file differed from the manifest during or after the run.

**The sealed family.** `liliao_large / nonhier135445`: 135,445 planar orbits of one family, at
most one per point of a grid of step 0.001 (not every grid point has an orbit) with m1 from 0.8
to 1.1, m2 from 0.7 to 1.2 and m3 = 1; each closes in the inertial frame and is not a repeat of
a shorter orbit (`PROTOCOL.md` section 4; `data/liliao_large/PROVENANCE.md`). Its equal-mass
member has period T = 7.5397 (same file); the pipeline's README, written before the opening,
gives the range as "5 to 9" (`experiments/080_lockbox/README.md` section 8). In double
precision the labeller called 13,315 orbits linearly stable, 121,213 linearly unstable and 917
undecided (`labels_summary.json` of the run folder).

"Sealed" means that the loader `rfi.catalog.load` hides the stability data of the family until
the unsealing variable is set (`PROTOCOL.md` section 4). It does not mean that nobody had read
those data before the freeze. The data-acquisition scripts were run before the seal was set and
read the catalogue's own flags, and the number of orbits of this family that the catalogue
flags as linearly stable (13,315) is written in `LOGBOOK.md` entry 3, three entries before the
freeze of entry 6 (`data/liliao_large/PROVENANCE.md`; `REPLICATION.md` section 2).

**The four hypotheses and their pass marks** (`PROTOCOL.md` sections 1 and 7).

| Hypothesis | Statement | Met when | Uninformative when |
| --- | --- | --- | --- |
| H-regular (primary) | S_bin predicts Y | (i) in st4 the share with Y = 1 has an exact 95% lower bound of at least 0.85; and (ii) among linearly unstable orbits the weighted share with Y = 1 has an exact 95% upper bound of at most 0.05 | fewer than 20 sampled orbits in a class of Y, fewer than 3 populated strata on a side, or fewer than 20 in st4 |
| H-graded | score S4 ranks rho_50 better than the margin S0 | rank correlation of S4 minus that of S0 at least 0.10, with its 95% lower bound above 0 | fewer than 30 orbits, or more than one third with rho_50 off the ladder |
| H-boundary | procedure P1 predicts the verdict better than models fitted to labels, also just outside the catalogue's mass box | at 1,000 anchors: balanced accuracy at least 0.005 above the best label-only baseline, and boundary error at most half that baseline's; and at least 0.95 outside the box | fewer than 100 orbits of a verdict inside; fewer than 30 of a verdict outside |
| H-compress | the tide cut at harmonic K predicts the verdict | balanced accuracy at least 0.90 at K = 16 | fewer than 20 sampled orbits of a verdict |

**What was run** (files of the run folder).

| Stage | Count | CPU seconds | Source |
| --- | --- | --- | --- |
| Labels, every orbit, double precision | 135,445 | 10,432 | `labels_summary.json` |
| Sample by stratum; undecided orbits relabelled at up to 113 bits | 417 orbits; 32 sent, 32 decided | - | frozen tables |
| Neighbour runs of 2,000 periods | 133,440 (320 per orbit) | 189,405 | `stages.jsonl`; frozen tables |
| Same neighbours at a looser tolerance (1e-15) | 33,360 | 40,727 | same |
| Runs for 500 periods: 72 at 113 bits and their 72 double-precision twins | 144 | 17,801 | same; `recheck_mp.jsonl` (field `prec`) |
| Mode-wise runs (neighbours displaced along mode 1, along mode 2, or along both) | 5,184, 12 orbits | 22,589 | same; `experiments/080_lockbox/README.md` section 3 |
| Second labeller (B) on the sample | 417 | 196 | frozen tables |
| Cut tide C1-K on the sample | 417 | 60 | same |
| P1 and its baselines, four anchor sizes | one process, 721 s wall | - | `stages.jsonl` |
| Orbits continued outside the mass box (section 4) | 538 targets | 35,417 | `postfreeze/MANIFEST.json` |

The stages up to P1 took 8.5 hours on 10 workers, with no failed job (`LOGBOOK.md` entry 7).

**Verdicts** (verdict file).

| Hypothesis | Verdict | Numbers of the pass mark |
| --- | --- | --- |
| H-regular | **not met** | (i) 34 of 64, exact lower bound 0.421, needed 0.85; (ii) 0 of 276, exact upper bound 0.044, needed at most 0.05 |
| H-graded | **met** | difference 0.886, lower bound 0.740; 141 orbits; 0.199 off the ladder |
| H-boundary | **uninformative** | inside the box P1 0.99815 against 0.94985; outside, 4 linearly stable and 135 linearly unstable orbits, fewer than 30 of each |
| H-compress | **not met** | balanced accuracy 0.500 at K = 16 |

**Limits.** One family and one opening, of the three allowed (`LOGBOOK.md` entry 7). Sections
2 to 5 say what each verdict does and does not carry.

## 2. H-regular: the yes/no score

No linearly unstable sampled orbit had Y = 1, so half of the claim held. The other half failed:
in the top stratum 34 of 64 linearly stable orbits had Y = 1, far below the pass mark, and it
failed under every pre-registered variant of the label. The weighted score is high largely
because about nine tenths of the family is linearly unstable.

**The 2 x 2 tables.** Cells: S_bin = 1 and Y = 1 / S_bin = 1 and Y = 0 / S_bin = 0 and Y = 1 /
S_bin = 0 and Y = 0. The "drift test" adds a frequency-drift indicator; "departure bound" is
the factor 10 in the definition of "departed". "Worst case" is the weighted balanced accuracy
with the share of bar (ii) set to its upper bound.

| Label of a neighbour | Table | Bar (i): Y = 1 of 64 in st4; exact lower bound | Bar (ii): Y = 1 of 276; exact upper bound | Weighted balanced accuracy [95%] | Worst case |
| --- | --- | --- | --- | --- | --- |
| Primary (bound 10, no drift test) | 78 / 63 / 0 / 276 | 34; 0.421 | 0; 0.044 | 0.976 [0.970, 0.981] | 0.760 |
| With the drift test | 78 / 63 / 0 / 276 | 34; 0.421 | 0; 0.044 | 0.976 [0.970, 0.982] | 0.760 |
| Departure bound 30 | 113 / 28 / 1 / 275 | 52; 0.714 | 1; 0.044 | 0.990 [0.985, 0.995] | 0.824 |
| Departure bound 100 | 115 / 26 / 9 / 267 | 54; 0.749 | 9; 0.044 | 0.990 [0.983, 0.995] | 0.830 |
| Departure bound off | 115 / 26 / 27 / 249 | 54; 0.749 | 27; 0.044 | 0.988 [0.981, 0.993] | 0.829 |
| Primary at N = 1,000 | 78 / 63 / 0 / 276 | 34; 0.421 | 0; 0.044 | 0.976 [0.970, 0.982] | 0.760 |

Sources: frozen tables. Outside the primary row the frozen tables give the counts of bar (i)
only; its lower bounds are in the frozen summary (keys
`h_regular.<label>.verdict.condition_i.exact_lower_bound`) and were recomputed in 082, section
5(c).

**By stratum:** orbits with Y = 1 (frozen tables). With the drift test the counts equal the
primary ones.

| Stratum | In the family | Sampled | Primary | Bound 30 | Bound 100 | Bound off |
| --- | --- | --- | --- | --- | --- | --- |
| st1 | 13 | 13 | 2 | 5 | 5 | 5 |
| st2 | 48 | 32 | 19 | 24 | 24 | 24 |
| st3 | 381 | 32 | 23 | 32 | 32 | 32 |
| st4 | 12,873 | 64 | 34 | 52 | 54 | 54 |
| un1 | 7 | 7 | 0 | 1 | 1 | 4 |
| un2 | 45 | 45 | 0 | 0 | 7 | 18 |
| un3 | 386 | 64 | 0 | 0 | 0 | 4 |
| un4 | 2,695 | 64 | 0 | 0 | 1 | 1 |
| un5 | 118,080 | 96 | 0 | 0 | 0 | 0 |

The 96 of un5 are 64 drawn there and 32 drawn from the 917 undecided orbits; all 32 came out
linearly unstable at higher precision.

**Both error rates, primary label** (frozen tables). Linearly unstable with Y = 1: 0 of 276;
weighted share 0.000; exact upper bound 0.044. Linearly stable with Y = 0: 63 of 141; weighted
share 0.464 [0.355, 0.583].

**Baselines** (frozen tables; fitted to Y, each tested on a block of the mass plane it was not
fitted on; S_bin is fitted to nothing).

| Predictor | Weighted balanced accuracy [95%] | S_bin minus it [95%] |
| --- | --- | --- |
| S_bin | 0.976 [0.970, 0.981] | - |
| Majority class | 0.500 | 0.476 |
| Logistic regression on period, closest approach and mass ratios | 0.618 [0.484, 0.765] | 0.358 [0.211, 0.492] |
| 3 nearest neighbours in the mass ratios | 0.553 [0.448, 0.707] | 0.423 [0.268, 0.528] |

**Why the pass mark was missed, in the frozen analysis' own terms.** Bar (ii) held (0.044
against 0.05). Bar (i) did not: 34 of 64, lower bound 0.421 against 0.85. The exact lower
bound reaches 0.85 from 60 of 64 (59 gives 0.843, 60 gives 0.863; computed in
`notes/10_report_top_factcheck.md`, row F29). At the distance of Y
the neighbours of st4 orbits were labelled: regular 3,206, departed 648, close approach 191,
chaotic 35, escape 15, unreliable 1 (frozen tables). So most neighbours that failed did so
through the "departed" label, and with the departure bound off 54 of the 64 have Y = 1. The
protocol had named this sensitivity in advance, for margins of 1e-4 or below (`PROTOCOL.md`
section 7); here it reached the top stratum.

**Limits of the confirmatory result.**

- The frozen column "equal-strata" (0.907) is the unweighted value on the sample; with each
  stratum given equal weight it is 0.875 (082, section 7). No bar uses either.
- Bar (ii) rests on one stratum: un5 carries 0.967 of the weight. One orbit with Y = 1 among
  its 64 would have given a bound of 0.0696 (`results/084_opening1_diagnosis/q5_summary.json`,
  key `bar_ii_sensitivity`, EXPLORATORY; also 082, section 7, computed there as exploratory).
- "0 of 276" belongs to rho = 1e-4 and N = 2,000 only.

### EXPLORATORY (experiment 084, post hoc): the two causes

*Cause 1: the "departed" label follows the linearised motion.* The 1,134 neighbours labelled
"departed" at rho = 1e-4 around linearly stable orbits have a median MEGNO of 1.61, and for
98.6% the largest excursion is the same at N = 1,000 and N = 2,000: no growth in the second
half of the run. The excursion ratio is reproduced from the linearised equations alone. The
comparison was made on other neighbours: 4,337 at rho = 1e-5 that are regular for N = 2,000
with the bound off. For them the correlation of the logarithms of the measured and the linear
ratio is 0.94, and the two fall on the same side of the bound 10 for 96.2% (084, section 4.1;
`results/084_opening1_diagnosis/q1_summary.json`, key `linear_departure_check.neighbour_level`).
The reading offered: two modes beat against each other, and a quiet opening period makes the
later swing count as leaving. This says nothing about the size of the region where neighbours
are regular for N = 2,000.

*Cause 2: a regular region (N = 2,000) smaller than the test distance.* Converting a score to a
predicted radius rho_S (section 3) gives the classes below
(`results/084_opening1_diagnosis/q1_tables.md`). L: the linearised motion alone labels more
than a tenth of the neighbours "departed". R: the predicted radius from S4 is below 1e-4.

| Stratum | Y = 0, primary | Of these, Y = 1 with the bound off | L only | R only | R and L | Neither |
| --- | --- | --- | --- | --- | --- | --- |
| st4 | 30 | 20 | 12 | 1 | 10 | 7 |
| all four | 63 | 37 | 26 | 1 | 25 | 11 |

Of the 10 st4 orbits with Y = 0 even with the bound off, 7 have a predicted radius below 1e-4.
The 11 orbits in neither class all have a share between 0.78 and 0.89, just under 0.9.

*Linearly unstable orbits with regular-looking neighbours (N = 2,000, rho = 1e-4, bound off).*
Of the 27, 26 have one stability index just below -2 (-2.00003 to -2.00144; a multiplier just
below -1), and one has a weak complex pair. Their neighbours' excursions stop growing at a size
that does not depend on rho (084, section 5.2). A search for a second periodic orbit of twice
the period found one, linearly stable by the frozen margin formula, for 12 of 12 such orbits
tried, at a distance of 1.2e-3 to 3.8e-2, and for 3 of 11 comparison orbits with Y = 0
(`results/084_opening1_diagnosis/q2_second_solution.md`). The reading offered: a weakly
linearly unstable orbit sitting beside a period-doubled companion.

**Limits of the exploratory part.** Classes, thresholds and the conversion were chosen on the
test data. The companion search covered 23 orbits; "none found" is not absence (084, section
10).

## 3. H-graded: the size of the regular region

Among the 141 linearly stable sampled orbits, S4 ranked the measured radius rho_50 (N = 2,000)
far better than the margin, whose rank correlation with it (-0.048 [-0.213, 0.111]) cannot be
told from 0. The pass mark was met with room. The component S2 alone ranked it better than S4;
S2 was not the registered score of this test, so that comparison is a reading made after the
outcome was seen.

**The measured radius.** For each orbit the share of regular-and-near neighbours was measured
at nine distances from 1e-5 to 1e-1, half a decade apart, with 32 neighbours each (64 at 1e-4).
rho_50 is where the share falls through 1/2: the lowest rung below 1/2, interpolated
log-linearly from the rung before it. It lay inside the ladder for 113 orbits and below it for
28, which are placed at one third of the smallest rung (frozen tables; 082, section 4). The
measured radius lay between below 1e-5 (the 28 orbits) and 0.0107; the smallest value inside
the ladder is 2.1e-5 (computed for this report from `analysis/orbit_table.csv` of the run
folder, column `rho50_primary`).

**Rank correlations.** Spearman's coefficient compares two rankings: 1 is the same order, 0 no
relation. Intervals: 95%, orbits resampled inside strata (frozen tables).

| Score | Meaning | With rho_50 at N = 2,000 | At N = 1,000 |
| --- | --- | --- | --- |
| S0 | the margin | -0.048 [-0.213, 0.111] | -0.055 |
| S1 | distance to the nearest resonance, by order | 0.242 [0.069, 0.410] | 0.230 |
| S2 | twist reach (below) | 0.894 [0.843, 0.929] | 0.888 |
| S3 | normal-form radius (below) | 0.784 [0.681, 0.857] | 0.772 |
| **S4** | the smaller of S2 and S3 | 0.838 [0.757, 0.896] | 0.827 |
| S5 | conditioning of the twist | 0.215 [0.066, 0.353] | 0.213 |
| **S4 minus S0** | the registered difference | **0.886 [0.740, 1.034]** | 0.882 [0.735, 1.027] |

With the drift test the point values are the same and the difference is 0.886 [0.737, 1.031].
Resampling all orbits as one group gives [0.705, 1.065]. A difference of two correlations can
exceed 1. Verdict: **met** (needed at least 0.10, lower bound above 0).

**Calibration slope** (no pass mark). For 12 orbits, neighbours were displaced in three ways
(along mode 1, along mode 2, along both), at the nine distances of the ladder. For each way the
action at which the share of regular-and-near neighbours (N = 2,000) falls to 1/2 was found;
A_50 is the smallest of those that fall inside the ladder (`experiments/080_lockbox/README.md`
section 3; `experiments/080_lockbox/analyse_lockbox.py`, function `calibration`). The slope of
log A_50 on log S4 is 1.08 [0.67, 1.27], intercept 0.38 [-1.46, 1.55]; a slope near 1 was
expected (frozen tables).

**The formulas of S2 and S4** (`experiments/060_twist_dev/README.md`, part 4 and "Method").
Inputs, all from the orbit alone:

- omega = (omega_1, omega_2): the stability angles, in turns per period, of the two modes in
  which neighbours circle a linearly stable planar orbit;
- sigma_1, sigma_2: the sign (+1 or -1) attached to each mode (its Krein sign);
- tau: the 2 x 2 twist matrix, which says how the angles shift with the modes' actions I:
  omega becomes omega + tau I. The action of mode j is I_j = 2 pi sigma_j times its squared
  amplitude, so I_j has the sign sigma_j (`experiments/060_twist_dev/README.md`,
  "Conventions");
- U = T |H|, period times the size of the energy, an action that makes everything scale-free;
- h2 and h3: the largest coefficient, in size, of the quadratic part and of the non-resonant
  cubic part of the change of variables that brings the return map to normal form.

All of them except U come from the Taylor expansion, to order 3, of the orbit's return map
(the map that takes a neighbouring state on a section through the orbit to its next crossing);
U needs only the period and the energy (`experiments/060_twist_dev/README.md`, "Purpose" and
"Method", steps 3, 4 and 6). No neighbour is simulated to compute a score.

**S2, twist reach.** Take every integer pair k = (k1, k2) with 0 < |k1| + |k2| <= 4 and each
mode j = 1, 2. Let d_k = k0 - k.omega, with k0 the integer nearest to k.omega, and let
(tau k)_j be component j of tau times k (the code takes tau transposed times k,
`rfi.normal_form.resonance_action`; the two are the same for a symmetric tau). The ratio
d_k / (tau k)_j is the action in mode j alone at which k.(omega + tau I) becomes an integer,
that is, at which the twist has carried the angles onto that resonance. Keep the ratios with
sigma_j d_k / (tau k)_j >= 0, the only ones an action of the right sign can reach. Then

    S2 = (1 / U) x the smallest |d_k / (tau k)_j| among those kept.

**S4.** With S3 = (2 pi / U) x min(1 / h2^2, 1 / h3),

    S4 = min(S2, S3).

Code: `rfi.normal_form.scores`. The cut-off 4 was a free choice fixed before the test.

**Limits of the confirmatory result.** S4 was chosen on development data under another label
(`PROTOCOL.md` section 5). The baseline it beat, S0, shows no detectable ranking in this
family (-0.048 [-0.213, 0.111]). One family; the interval treats its orbits as independent.

### EXPLORATORY (experiment 084, post hoc, and a descriptive check of experiment 090)

*Absolute agreement of S2 with no fitted number.* A score is an action; the measured radius is
a distance. They are joined by rho_S = sqrt(S x T|H| / (2 pi kappa_tot)), where kappa_tot is
the mean squared mode amplitude of the frozen draw per unit rho squared (084, section 3).

| Quantity (`results/084_opening1_diagnosis/q3_tables.md`) | Primary label, 113 orbits | Bound off, 137 orbits |
| --- | --- | --- |
| rho_50 / rho_S2: median | 1.26 | 1.31 |
| share of orbits within a factor 2 of that median | 0.77 | 0.81 |
| scatter, as a factor (one standard deviation) | 2.24 | 2.01 |
| rho_50 / rho_S4: median; scatter | 1.37; 2.53 | 1.46; 2.43 |

The share 0.77 is 87 of 113 orbits within a factor 2 of 1.26 times the prediction; within a
factor 2 of the prediction itself there are 80 of 113, that is 0.71 (recomputed from
`results/084_opening1_diagnosis/q1_linearly_stable_orbits.csv` by the checker of `REPORT.md`).
With the amplitude factor of the mode that gives S2, or with its median over the draw in place
of its mean, the median ratio is 0.87 or 0.74 (same tables file). Two ingredients of S2 taken
alone (`results/084_opening1_diagnosis/q4_tables.md`): the largest twist entry ranks rho_50 at
0.836 [0.761, 0.887], a larger twist going with a smaller radius, and the distance to the
nearest resonance of order at most 4 at 0.225 [0.055, 0.388]. All of this is exploratory.

*Partial correlations* (what one score adds once another is known;
`results/084_opening1_diagnosis/q4_tables.md`, primary label). S2 given S3: 0.707
[0.503, 0.827]. S3 given S2: 0.193 [-0.044, 0.416]. So S3 adds nothing detectable to S2.

*A post-hoc competitor from the linearised motion.* L, minus the median linear transient
amplification (how much the linearised motion swells before settling), was added after the
outcome. It ranks rho_50 at 0.848 [0.764, 0.905], and S4 minus L is -0.010 [-0.066, 0.046]: S4
is not separated from it. S2 keeps 0.728 [0.602, 0.815] once L is known (same file). So "S4
beats the margin" holds as registered, and the margin was a weak baseline for this family.

*S3, and so S4, depends on the starting state; S2 does not* (090, section 6.2; a descriptive
check outside any bar). Fifteen orbits of set R2 (section 7) are listed twice, from two
starting states. Within these pairs S0 agrees to 3e-5 and S2 to 3e-4 relative, while S3 differs
by a factor 1.2 to 222 (median 8.9), and S4 by more than 1% in 10 pairs. A score of an orbit
should not change with the point at which the orbit is cut. The larger set R2b (section 7)
shows the same on 59 orbits that are listed twice: S0 agrees to 3.3e-4 and S2 to 8.9e-4
relative, S3 differs by a factor of up to 264 (median 4.3), and S4 by more than 1% in 40 pairs
(`results/090_replication/R2b/set.json`, key `checks.records_of_one_orbit`; 090, section 11.2,
item 5).

**Limits.** The agreement "within a factor 2" includes the choice of a mean for kappa_tot,
whose single draws span a factor 77 inside a typical orbit (084, section 10). L and the
conversion were chosen on the test data.

## 4. H-boundary

Inside the catalogue's mass box, P1 located the linear-stability boundary far better than any
model fitted to labels, at every anchor size. Outside the box the test could not be made: the
continued orbits held only 4 linearly stable ones, so the verdict is "uninformative".

**Terms.** *Anchors* are orbits chosen without their labels, spread over the mass plane. *P1*
fits a smooth surface through the anchors' two stability coefficients and then applies the
exact margin formula (part A, section 5). A *label-only baseline* sees the same anchors but
only their verdicts. *Boundary error* is the mean distance, in mass units, from the true
boundary to the predicted one; the grid step is 0.001.

**Inside the box** (frozen tables; scored on orbits that are not anchors; the best baseline is
picked with the test labels, which favours the baselines).

| Anchors | Test orbits | P1 balanced accuracy | P1 wrong | Best baseline: its balanced accuracy; wrong | Gain | Boundary error: P1; that baseline |
| --- | --- | --- | --- | --- | --- | --- |
| 30 | 134,498 | 0.93070 | 3,926 | support-vector machine: 0.74423; 20,773 | 0.18647 | 0.0028; 0.0450 |
| 100 | 134,428 | 0.97709 | 890 | neural network: 0.91869; 6,666 | 0.05840 | 6.051e-4; 0.0106 |
| 300 | 134,228 | 0.99609 | 160 | support-vector machine: 0.90024; 5,524 | 0.09585 | 1.163e-4; 0.0065 |
| 1,000 | 133,528 | 0.99815 | 65 | neural network: 0.94985; 2,458 | 0.04830 | 4.768e-5; 0.0020 |

Both inside parts of the pass mark hold at 1,000 anchors: gain 0.0483 against 0.005, and a
boundary error well under half the baseline's (verdict file).

**By margin stratum,** P1 wrong / orbits (frozen tables).

| Anchors | st1 | st2 | st3 | st4 | un1 | un2 | un3 | un4 | un5 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 100 | 10 / 13 | 42 / 48 | 237 / 381 | 286 / 12,862 | 0 / 7 | 7 / 45 | 38 / 386 | 56 / 2,694 | 214 / 117,992 |
| 1,000 | 0 / 13 | 1 / 47 | 5 / 378 | 41 / 12,791 | 0 / 7 | 0 / 45 | 1 / 382 | 1 / 2,676 | 16 / 117,189 |

At 100 anchors P1 is wrong for most linearly stable orbits with margin below 1e-2; at 1,000
it is not.

**Outside the box (Amendment 2).** The frozen plan was to follow the family by continuation
(stepping the masses and re-solving for the orbit) to 4,226 lattice points outside the box,
within 0.2 in log mass. The cost had been estimated at 0.7 to 5 CPU hours; after 38 targets it
stood at 89 CPU seconds per target, about 100 CPU hours for the lattice. The stage was stopped
and restarted on 500 targets drawn by a seeded shuffle, with the frozen worker unchanged
(`notes/07_amendment_2_postfreeze_subset.md`; `experiments/081_postfreeze_subset/run_subset.py`).
The script that drove the restart is not a frozen file (section 8, item 4).

| Outcome of the 538 targets | Count | Source |
| --- | --- | --- |
| Orbit generated | 139 | `postfreeze/MANIFEST.json` |
| Target not reached by continuation | 335 | same |
| Starting orbit could not be refined | 64 | same |
| Generated orbits: linearly unstable; linearly stable | 135; 4 | same |

Amendment 2 asks for the counts of both groups of targets. They are computed for this report
from the list `targets` of `postfreeze/MANIFEST.json` and from
`results/081_postfreeze_subset/subset_0_500.json` (listed in
`notes/09_report_part_B_factcheck.md`, row 23).

| Group | Targets | Orbit generated | Not reached | Starting orbit not refined |
| --- | --- | --- | --- | --- |
| Finished before the restart (`t00000` to `t00041`) | 42 | 16, all linearly unstable | 26 | 0 |
| The 500 of the seeded shuffle | 500 | 124: 4 linearly stable, 120 linearly unstable | 312 | 64 |
| In both groups | 4 | 1, linearly unstable | 3 | 0 |

The two groups together are the 538 targets (42 + 500 - 4). All 4 linearly stable orbits come
from the shuffle.

P1 on the 139 (verdict file): none of the 4 linearly stable orbits recognised, 2 of the 135
linearly unstable ones called linearly stable, balanced accuracy 0.493. By log distance from
the box: 1 wrong of 52 up to 0.05; 5 wrong of 52 from 0.05 to 0.1, among them all 4 linearly
stable orbits; 0 wrong of 35 beyond. The baseline that was best inside the box scores 0.489
there; the best of the 21 outside is a degree-12 polynomial at 0.907, chosen with those labels.

**Verdict: uninformative,** because fewer than 30 post-freeze orbits of a verdict exist (4
linearly stable). The rule gives "uninformative" precedence over the other parts
(`experiments/080_lockbox/README.md` section 4, reading 7).

**Interpolation against extrapolation.** Between anchors inside the box P1 works: 65 wrong
verdicts in 133,528. Beyond the box nothing supports it: only 4 of the 139 orbits generated
there are linearly stable, and P1 was wrong on each of them. The logbook reads this as the
linearly stable part of the family not continuing there (`LOGBOOK.md` entry 8); no table tests
that reading. Four orbits settle nothing either way. The supported statement is about
interpolation only.

**Limits.** The logbook and the files differ on the early targets, and the files settle it.
`LOGBOOK.md` entry 8 says 38 targets were finished before the stop and 4 of the 500 were among
them, which would give 534. The files give 42 finished before the restart (the opening 42
lines of `postfreeze/generated.jsonl`; the restart's console log,
`results/080_lockbox/postfreeze_subset_console.log`, reports 42 skipped and 496 run), 4 of
them in the shuffle: 42 + 496 = 538. Amendment 2 gives 38 as the count after 35 minutes, when
the cost was read; those 38 lines hold the 22 not reached and 16 generated that it states, and
the 4 lines after them are targets not reached. A later logbook entry gives the files' counts
(`LOGBOOK.md` entry 9, disclosure 4: 42 finished, 38 when the amendment was written). The
baselines' scores were not recomputed independently (082, section 8).

## 5. H-compress

The tide cut at harmonic K = 16 called every sampled orbit linearly unstable: balanced accuracy
0.500 against a pass mark of 0.90. The same holds at every registered K up to 64. Development
work had predicted this failure (part A, section 3).

**By K** (C1-K is the exact linear-stability calculation with the orbit's tidal table cut at
harmonic K). Cells, with "LS" for linearly stable and "LU" for linearly unstable: predicted LS
and truly LS / predicted LS, truly LU / predicted LU, truly LS / predicted LU and truly LU.

| K | Table | Balanced accuracy | Status | Source |
| --- | --- | --- | --- | --- |
| 0, 4, 8, 16, 32, 64 | 0 / 0 / 141 / 276 at each | 0.500 | confirmatory | frozen tables |
| 96 | 69 / 74 / 72 / 202 | 0.611 | EXPLORATORY | `results/084_opening1_diagnosis/q5_tables.md` |
| 128 | 118 / 3 / 23 / 273 | 0.913 | EXPLORATORY | same |
| 192, 256 | 141 / 0 / 0 / 276 at each | 1.000 | EXPLORATORY | same |

At K = 64 the cut problem is not close: the largest margin it gives a linearly stable orbit is
-334 (082, section 5(e)).

**EXPLORATORY note (084, section 8).** With the frozen time variable the tidal table of this
family has its largest harmonic at 29 to 51 (median 34), beyond the registered K = 16. The
verdict needs K between 128 and 192, 4 to 6 times that harmonic, against 32 to 64 in the
development family. The larger K were run after the result, with the frozen worker on stored
reference states.

**Limits.** 417 sampled orbits of one family. That every harmonic kept reproduces the verdict
is a software check, not a prediction (`PROTOCOL.md` section 1).

## 6. Checks

The tolerance and 113-bit re-checks found no change of a regular / not-regular label under the
primary label (tolerance at N = 2,000; 113 bits at N = 500), and labeller B gave no opposite
verdict. Between N = 1,000 and N = 2,000, 302 of 133,440 neighbour labels changed and no Y. An
independent recomputation from the raw stage files found no number that differs: of 220
quantities 210 are equal, 4 are equal within the noise of the resampling and 6 had nothing to
compare with; it did not cover the orbits outside the mass box. A re-measurement of 24 orbits
with other neighbours changed no Y under the primary label. These checks cover arithmetic,
bookkeeping and the neighbour draw, not the definition of the outcome.

| Check | Result | Source |
| --- | --- | --- |
| Labeller B (another integrator, written without reading labeller A; `LOGBOOK.md` entry 5) on the 417 sampled orbits | same verdict for 417 of 417; none opposite. Difference of the common margin term: median 1.8e-10, largest 0.0053, on a margin of -19.1 | frozen tables; the margin of that orbit from `results/084_opening1_diagnosis/q5_summary.json`, key `labeller_b` (EXPLORATORY, post hoc) |
| Flag audit: the catalogue's own flags against labeller A | 0 disagreements among 134,528 decided orbits; the 917 undecided are all flagged not linearly stable | frozen tables; 082, section 6(g) |
| Looser tolerance (1e-15 against 1e-18), every fourth neighbour, N = 2,000 | 33,360 neighbours matched; 0 changes between regular and not under the primary label (1 with the departure bound off); 805 changes of the finer label, 730 of them between "escape" and "close approach" | frozen tables; 082, section 6(i) |
| 113-bit arithmetic, N = 500: 8 neighbours (4 at rho = 1e-4, 4 at rho = 1e-3) of each of 9 linearly stable orbits | 72 pairs; 0 changes between regular and not | frozen tables; `experiments/080_lockbox/README.md` section 3; `recheck_mp.jsonl` of the run folder |
| Horizon: N = 1,000 against 2,000 | 302 of 133,440 labels change (296 from regular to not); Y changes for 0 of 417 orbits; rank agreement of rho_50 0.998 | frozen tables |
| Energy | worst relative error 1.4e-4 over all runs; a neighbour whose error exceeds 1e-9 is never counted regular | frozen tables; `PROTOCOL.md` section 2 |
| Closure of the reference states | 185 of 417 above the bound 1e-12; the largest, 5.95e-7, is in un5 | frozen tables (185; 5.95e-7); `experiments/080_lockbox/config_lockbox.json`, key `closure_bound` (the bound); the stratum from `results/084_opening1_diagnosis/q5_summary.json`, key `closure_of_reference_states` (EXPLORATORY remark) |
| Linearly unstable orbits too slow to show in 2,000 periods | 0 of 121,213 grow by less than a factor 1,000 | frozen tables |
| S_bin from the catalogue state against the refined state | differs for 0 orbits | frozen tables |

**The flag audit** compares two computations of the same criterion: the catalogue's flag is
documented as a linear test on the same matrix that labeller A uses. Agreement supports the
numerics of both and is no evidence about the criterion (084, section 8; EXPLORATORY, post
hoc).

**Independent recomputation (experiment 082).** Required by `PROTOCOL.md` section 8.

| Question | Answer (082) |
| --- | --- |
| How many quantities | 220 compared: 210 equal (counts exact, real numbers to 1e-9 relative), 4 equal within the Monte-Carlo spread of bootstrap ends, 6 with no counterpart, 0 different |
| Verdicts | the same: H-regular not met, H-graded met, H-compress not met, both inside parts of H-boundary hold |
| How it was kept independent | code written from the protocol's definitions and the tool's documentation before the pipeline's analysis outputs were opened; the analysis script was never read; the neighbourhood module was not imported |
| What it compared against | the analysis made before the post-freeze stage (section 8, item 8); the post-freeze part was not examined |
| What it does not cover | nothing was re-integrated: margins, neighbour runs, scores and P1's fit are taken from the stage files, so an error upstream would be reproduced. The sample draw could be reproduced only after reading its rule in the code |

**Re-measurement (experiment 083).** It reads the stored reference states of the run folder
and loads no catalogue (`experiments/083_opening1_remeasure/README.md`, sections 0 to 3).

| Check | Result | Source |
| --- | --- | --- |
| Other neighbours: 24 sampled orbits (15 linearly stable, 9 linearly unstable), 48 further neighbours drawn with other seeds at each of four distances (1e-5, 1e-4, 1e-3, 1e-2), N = 2,000; 4,608 runs | Y differs from the pipeline's Y for 0 of 24 orbits under the primary label (Y = 1 for 7 in both draws), and for 1 of 24 with the departure bound off (42 of 48 against 60 of 64 regular neighbours) | `results/083_opening1_remeasure/part1_summary.json`, keys `Y.primary.Y_differs`, `Y.departure_off.Y_differs` |
| Longer horizon: the pipeline's own 64 neighbours at rho = 1e-4 of 13 of those orbits, run to 8,000 periods; 832 runs. The values beyond 2,000 periods are EXPLORATORY, post hoc, by that experiment's own README | under the primary label 372 of 832 neighbours are regular at 2,000, at 4,000 and at 8,000 periods, none changes between regular and not regular, and Y changes for 0 of 13 orbits. With the departure bound off Y changes for 1 of 13, a linearly unstable orbit | `results/083_opening1_remeasure/part2_summary.json`, keys `totals.primary`, `totals.departure_off` |

**Limits.** The tolerance re-check covers every fourth neighbour. The 113-bit re-check covers
72 neighbours (8 for each of 9 linearly stable orbits, at rho = 1e-4 and 1e-3) for 500 periods.
Both labellers are floating-point programs (double precision, with higher-precision rungs for
orbits they cannot decide) that agree with each other; neither is validated numerics
(`PROTOCOL.md` section 2; 082, section 6(h)).

## 7. Replication of the graded result

The frozen protocol asks that a positive result show the same sign of effect on post-freeze
orbits, that is, orbits generated after the freeze (`PROTOCOL.md` section 8). Amendment 1
restated this as "orbits not used before" and planned sets of orbits not yet measured
(`notes/06_amendment_1_replication_plan.md`). Of the plan's three sets, one was not built
and was declared uninformative, one met the pass mark weakly and one was uninformative. Under
the plan's own rule the result is not replicated, for a reason that is not evidence against
it. An extended plan (Amendment 3) was then run; its results are at the end of this section.
Under its rule the result is replicated for the score S2 and, for the registered score S4, on
one of two sets. The limits of that statement are listed with the results.

**Amendment 1's plan** (`notes/06_amendment_1_replication_plan.md`). For each set: the same
difference as in section 3, at least 0.10 with its lower bound above 0; uninformative with
fewer than 30 orbits or more than one third off the ladder. "Replicated" when met on R1 and on
one of R2 and R3, with no set pointing the other way. 16 neighbours per rung.

| Set | Orbits | What happened | Source |
| --- | --- | --- | --- |
| R1 | linearly stable orbits continued outside the box of the opened family | **declared uninformative; not built.** It needed 30 to 48; the 538 targets gave 4 (section 4), and the further batches that Amendment 2 prescribed were not run (section 8, item 5) | `notes/08_amendment_3_replication_extension.md` (the minimum of 30); `notes/06_amendment_1_replication_plan.md` (48 drawn); `LOGBOOK.md` entry 8 ("30 to 48") |
| R2 | 40 records of a published set of linearly stable equal-mass orbits (`hristov/stab971`) | **met:** S4 minus S0 = 0.466 [0.109, 0.771]; 0.075 off the ladder | `results/090_replication/analysis/tables.md` |
| R3 | 48 orbits of a second mass family (`liliao_large/roadmap_case1`; not the development mass family, which is `liliao_large/roadmap_case2`) | **uninformative:** 33 of 48 have rho_50 above the ladder | same |

**The four caveats on R2** (same file; 090, section 6.2).

1. S4 itself ranks weakly: 0.219 [-0.112, 0.517], an interval that contains 0. The difference
   passes because S0 ranks the radius backwards (-0.247 [-0.519, 0.076]).
2. The 40 records are 25 distinct orbits. With one record per orbit the difference is 0.490
   [0.089, 0.919] or 0.441 [0.053, 0.856], by choice of record, and 25 is below the minimum
   of 30.
3. 32 of the 40 records were followed for only 100 periods, because the horizon was set to
   equal scale-free time and these orbits are long.
4. S3, and so S4, depends on the starting state (section 3).

One further point, found while writing this part: one R2 record, `hristov-stab971-0002`, is the
equal-mass member of the opened family (`results/012_canonical/lockbox_orbits_in_open_tiers.csv`).
It was not in the sample of opening 1 (no row in the frozen `orbit_table.csv`). The same record
is one of the 101 orbits of R2b below.

**R3** gives 0.852 [0.493, 1.167], but on 9 distinct values of rho_50, mostly a comparison of
orbits above and below 1/2 at the last rung (090, section 6.1). The margin's own rank
correlation there is -0.491 [-0.677, -0.271] (`results/090_replication/analysis/tables.md`).

**Verdict under Amendment 1's rule.** The machine-written result is "undetermined", written
while R1 had no output (`results/090_replication/analysis/tables.md`). With R1 declared
uninformative it becomes "not replicated under the rule of Amendment 1 (R1 uninformative)"
(`notes/08_amendment_3_replication_extension.md`). The README of experiment 090 records no
recomputation by a second agent (090, section 10). For this report the radii and the point
values of the rank correlations of R2 and R3 were recomputed from the raw neighbour files, in
the way described in the last caveat of this section; they equal the stored values. The
intervals were not recomputed.

**Amendment 3: extended replication (`notes/08_amendment_3_replication_extension.md`).** The
plan:

| Set | Orbits | Horizon |
| --- | --- | --- |
| R2b | all 160 eligible records of the same published set, reduced to distinct orbits; the 40 records of R2 are measured again | N = max(300, round(9,238 / T*)) periods, T* the scale-free period as the catalogue gives it |
| R4 | 48 linearly stable orbits with a computable twist of the development mass family `liliao_large/roadmap_case2`, drawn with seed 20261226, excluding orbits measured in the pilot or the smoke test | 2,000 periods |

S2 is registered beside S4. For each set and each of the two scores: (a) the difference from
S0 at least 0.10 with its 95% lower bound above 0, and (b) the 95% lower bound of the score's
own correlation above 0. "Replicated" for a score when both hold on both sets; "replicated on
one further family set" when on one; otherwise "not replicated".

A set is uninformative with fewer than 30 orbits or more than one third off the ladder.
Measurement as in Amendment 1: nine distances, 16 neighbours each, the frozen thresholds and
primary label, with the bound-off label reported beside it. The mid-run horizon is N/2.

**Results of Amendment 3** (inserted by the coordinator on 25 December 2026 and checked
afterwards; `notes/09_report_part_B_factcheck.md`, addendum). The numbers of the table and of
the list under it are from `results/090_replication/analysis_amendment3/tables.md`, written by
`experiments/090_replication/analyse_amendment3.py`, unless another file is named. Primary
label, final horizon; intervals are 95% bootstrap intervals over orbits.

| Set | Orbits; inside / below / above the ladder | Spearman(S0, rho_50) | Spearman(S2, rho_50) | S2 - S0 | Verdict for S2 | Spearman(S4, rho_50) | S4 - S0 | Verdict for S4 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| R2b, distinct orbits of the published equal-mass set | 101; 93 / 8 / 0 | -0.281 [-0.448, -0.107] | 0.425 [0.227, 0.593] | 0.706 [0.453, 0.940] | met | 0.114 [-0.097, 0.309] | 0.395 [0.205, 0.583] | not met: condition (b) fails |
| R4, fresh sample of the development mass family | 48; 48 / 0 / 0 | -0.209 [-0.541, 0.101] | 0.940 [0.879, 0.965] | 1.148 [0.832, 1.454] | met | 0.932 [0.864, 0.962] | 1.141 [0.830, 1.444] | met |

- **S2: replicated** by the rule of Amendment 3 (conditions (a) and (b) hold on both sets).
- **S4: replicated on one further family set** (R4). On R2b its own correlation has an interval
  that contains 0.
- **Under the rule of Amendment 1: not replicated**, because R1 was declared uninformative and
  was not built (section 8, item 5). The analysis script copies this sentence from the plan and
  computes nothing for it.
- With the departure bound off the verdicts are the same (R2b: S2 0.573 [0.404, 0.692], S4
  0.154 [-0.051, 0.345]; on R4 no rho_50 changes).
- Under the two conditions of Amendment 3 the earlier set R2 reads "not met" for both scores,
  because condition (b) fails: S2 0.257 [-0.086, 0.561], S4 0.219 [-0.112, 0.517]. R2 is not
  part of the rule of Amendment 3; the same file gives this for reference.
- R2b run: the 160 eligible records are 101 distinct orbits; 14,544 neighbour runs, 18.30 CPU
  hours (`results/090_replication/logs/neighbours_R2b.log`). All 101 were measured; the 60
  CPU-hour budget was not reached, and the closure rule excluded no orbit
  (`results/090_replication/R2b/budget.json`; `results/090_replication/logs/prepare_R2b.log`).
  Of R2's 40 records, 25 are in R2b, one for each of the 25 orbits of R2; the plan's words
  "the 40 records of R2 are measured again" hold in that sense only
  (`results/090_replication/R2b/set.json`, key `checks.earlier_set_R2`).
- R4 run: 48 orbits, 6,912 neighbour runs, 2.24 CPU hours
  (`results/090_replication/logs/neighbours_R4.log`).
- R2 and R3 recomputed by the same script from their stored outputs agree with
  `results/090_replication/analysis/summary.json` in all 174 numbers compared.

What this adds to opening 1: on the sealed family S2 was not the registered candidate, so its
rank correlation there (0.894) is a post-hoc reading of a frozen table. For R4, and for 76 of
the 101 orbits of R2b, S2 was registered before their radius was measured. Two things support
this. The configuration file that holds the checksum of the plan as it was implemented has the
file time 09:30:30, and the earliest neighbour run of the two sets started at 09:34:11
(`experiments/090_replication/config_amendment3.json`; `results/090_replication/R4/stages.jsonl`).
And none of these 124 orbits, under any of its catalogue records, occurs in another of the 44
files under `results/` that hold results per distance (neighbour runs, re-checks, mode-wise
runs and conversions; computed for this report with the orbit index; the 25 other orbits of
R2b are those of R2). The correlation of S2 with the radius is high on the opened family and
on the development mass family (0.89 and 0.94) and moderate on the published equal-mass set
(0.43).

Caveats recorded by the replication's own write-up (`experiments/090_replication/README.md`,
sections 11.2 and 11.12) and by the fact-check of the top-level report
(`notes/10_report_top_factcheck.md`):

- 25 of the 101 orbits of R2b had been measured in R2 (23 of them for fewer periods, 2 for the
  same number), and R2's result was known when Amendment 3 was written. On the 76 orbits with
  no earlier measurement S2 gives 0.512 [0.316, 0.662] and both conditions hold; S4 gives 0.018
  [-0.223, 0.254] and condition (b) fails (descriptive; enters no verdict).
- R2b is nearly one family: 97 of its 101 orbits belong to the family `EQ-FIG8` of the orbit
  index, the figure-eight and its satellites (recounted for this report from
  `data/derived/orbit_index.parquet`). 99 of the 101 were followed for 300 periods, one for 382
  and the figure-eight itself for 1,000. A radius measured on this set is a radius for 300
  periods for all but two orbits.
- On R2b the rank correlation of S2 is moderate (0.425), and the difference from S0 is large
  there (0.706) in part because S0 ranks the radius backwards (-0.281 [-0.448, -0.107]).
- R4 is a fresh sample of the development family, on which the scores were chosen. It is not a
  further family.
- The intervals treat the orbits of a set as independent. Each radius rests on 16 neighbours
  per distance, in double precision, with no re-check at another tolerance or precision.
- The frozen protocol (section 8) asked for the same sign of effect on post-freeze orbits and
  for an independent recomputation of the headline numbers by an agent that did not write the
  pipeline. No replication set is post-freeze. The author of the replication checked its
  numbers with a second script of its own
  (`experiments/090_replication/check_headline_amendment3.py`).
  For this report an agent that wrote none of the replication code recomputed three things
  for all 149 orbits of R2b and R4: the radius rho_50 from the raw neighbour files, the scores
  S2, S3 and S4 from the stored angles, twist matrices and normal-form coefficients with the
  formulas of section 3, and the point values of the rank correlations. All equal the stored
  values. The twist matrices themselves were not recomputed, and the intervals were only
  repeated with another random stream, under which conditions (a) and (b) read the same
  (`notes/09_report_part_B_factcheck.md`, addendum). This goes part of the way to the frozen
  requirement and does not meet it in full.

**Limits.** R2 and R2b are equal-mass orbits from one source; R3 and R4 come from the same
source as the opened family. R4 is a fresh sample of the development family on which S4 was
chosen (`PROTOCOL.md` section 5); the pipeline's README calls "met" on that family "not
evidence" (`experiments/080_lockbox/README.md` section 6). "Met" on R4 is therefore weaker
evidence than on a family not used in development. R2b holds the 25 orbits of R2 again
(section 8, item 6), and none of these sets is post-freeze (section 8, item 7). The run
configuration of R2b adds a CPU budget and a closure exclusion that the plan does not state;
neither took effect (section 8, item 10).

## 8. Deviations from the frozen protocol

Four dated amendments and several other departures are listed with what had been seen at the
time. None changed the frozen code or the four verdicts' rules. One bears on a verdict of
opening 1: the cut of the post-freeze lattice (H-boundary, item 4). Four bear on the
replication verdict: the two replication plans (items 3 and 6), a rule of Amendment 2 that was
not carried out (item 5), and the frozen replication requirement, which no planned set meets
(item 7).

1. **Amendment 0 (clerical).** The protocol named the pilot's scripts as the pipeline; their
   copy in `experiments/080_lockbox` ran. That folder's README says 6 workers for neighbour
   runs; the configuration, 10, is what ran. Written after the run. *Effect on a verdict:
   none;* the freeze manifest lists the files that ran.
2. **The coordinator looked at the neighbour outputs before the frozen analysis ran,** with two
   short scripts whose output was not stored. Seen: 34 of 64 in st4 with Y = 1 (54 with the
   bound off), 0 of 276 linearly unstable with Y = 1 (27 with the bound off), correlations of
   about -0.05, 0.84 and 0.89 for S0, S4 and S2 (`notes/06_amendment_1_replication_plan.md`).
   *Effect:* none on opening 1, whose code and configuration match the manifest; it did shape
   the replication plan.
3. **Amendment 1 (replication plan).** Written with item 2 in view, before any radius had been
   measured on the orbits of its sets. The pilot had measured other orbits of R3's family: 28
   of 31 off the ladder (`notes/06_amendment_1_replication_plan.md`, table of sets). *Effect:*
   on the replication verdict only.
4. **Amendment 2 (post-freeze lattice cut to a seeded subset).** Seen: the status and cost of
   38 targets; no label or score. *Effect: yes, on H-boundary.* "Uninformative" follows from
   the count of 4 linearly stable orbits among 538 targets; the full lattice has 4,226. By the
   proportion that `notes/08` itself uses ("about 12" at 1,500 targets) the full lattice would
   have been near the minimum of 30; that is an estimate made here, not a result. What was
   seen (0 of 4 right) points away from "met".
   The restart was driven by a script that is not in the freeze manifest
   (`experiments/081_postfreeze_subset/run_subset.py`;
   `experiments/080_lockbox/FREEZE_MANIFEST.txt`). It refuses to run unless the unsealing
   variable is set, loads the sealed catalogue a second time to read the seed orbits, and
   calls the frozen worker. It has no row of its own in `results/registry.csv`, whose
   opening-1 row names `run_all.sh` only. The protocol allows lock-box orbits as continuation
   seeds after opening 1 (`PROTOCOL.md` section 4). The counts by group of targets that the
   amendment promises are in section 4.
5. **Amendment 2's rule for R1 was not carried out.** It asked for further batches of 250
   targets, in the same shuffled order, until 48 linearly stable orbits with a computable
   twist were found or 1,500 targets had been tried
   (`notes/07_amendment_2_postfreeze_subset.md`). Generation stopped at the 500 of the subset:
   `results/081_postfreeze_subset` holds one file, `subset_0_500.json`. Amendment 3 declared
   R1 uninformative from a projection ("about 12" at 1,500 targets;
   `notes/08_amendment_3_replication_extension.md`). Seen: 4 linearly stable orbits among the
   139 generated. *Effect:* on the replication verdict only.
6. **Amendment 3 (replication extended; S2 registered).** Seen: the frozen H-graded numbers,
   R2 and R3, and the count of 4 linearly stable post-freeze orbits. By the plan's stated time
   (09:26) that count was read from the generated orbits before the frozen scoring stage
   (`postfreeze/MANIFEST.json`, key `written_utc`: 09:28:45) and the final frozen analysis
   (file times 09:33) had run; no frozen code or rule uses it. The stated time itself cannot
   be confirmed (item 10).
   The amendment replaces a rule that, with R1 declared uninformative, could not be
   satisfied. It also adds condition (b), raises the shortest horizon of the published
   equal-mass set (`hristov/stab971`, "the Sofia set" in the plan) from 100 to 300 periods and
   counts distinct orbits.
   Each change answers a weakness already seen in R2: S4's own interval containing 0; 32 of 40
   records at 100 periods; 40 records for 25 orbits (section 7). R2b contains the 25 orbits of
   R2 (one of R2's 40 records for each; `results/090_replication/R2b/set.json`, key
   `checks.earlier_set_R2`), whose radii had been seen, 23 of them at a shorter horizon. So
   the plan's sentence "before any orbit of the two sets below was measured" does not hold
   for those 25 orbits. On the other 76 the two conditions read the same for S2 (section 7;
   descriptive). *Effect:* on the replication verdict only.
   S2 was registered after it had been seen to outrank S4 on the opened family, so its results
   there are not confirmatory. Experiment 084's README, which recommends S2 over S4, carries
   an earlier file time (09:12) than the amendment's stated time (09:26) and is not in the
   amendment's list of things seen. The logbook says the coordinator read that README after
   writing the amendment (`LOGBOOK.md` entry 9, disclosure 2); no file can show the order of
   reading.
7. **The frozen replication requirement is not met by any planned set.** Version 1.0 asks for
   the same sign of effect on post-freeze orbits
   (`results/080_lockbox/PROTOCOL_as_frozen_v1.0.md` section 8). R1 was the only post-freeze
   set and was not built; R2, R3, R2b and R4 are catalogue orbits
   (`notes/06_amendment_1_replication_plan.md`;
   `notes/08_amendment_3_replication_extension.md`). *Effect:* on the replication verdict.
   The verdict "replicated" that S2 has under Amendment 3 (section 7) is not replication in
   the frozen sense.
8. **The frozen analysis ran twice:** once before the post-freeze scores existed
   (`analysis_before_postfreeze`) and once after. The two `tables.md` differ only in the
   post-freeze rows (compared here). Experiments 082 and 084 read the earlier one. *Effect:
   none.*
9. **The amendments were copied into `PROTOCOL.md` after the run,** so the freeze check now
   reports that file as changed; the frozen text is kept as
   `results/080_lockbox/PROTOCOL_as_frozen_v1.0.md` (`LOGBOOK.md` entry 8). *Effect: none.*
10. **The plan files no longer match their recorded checksums, and stated times cannot be
    confirmed.** Experiment 090 recorded `0f89ff2b...7315c` for the Amendment 1 plan and
    `21b21309...483d` for the Amendment 3 plan
    (`experiments/090_replication/config_replication.json`, `config_amendment3.json`); the
    files now hash to `5468f96c...e187` and `11e985a1...ebd5`, and all three plan files carry
    the file time 09:44:43 of 25 December, later than the times they state. `PROTOCOL.md`
    carries the same file time, ten minutes after the copy time that its own text states
    (09:34) and after the last change of the logbook (09:34:15). `config_replication.json`
    gives the Amendment 1 plan's time as 06:05 GMT, against 06:00 in the plan;
    `config_amendment3.json` gives the Amendment 3 plan's time as 10:05 GMT, against 09:26 in
    the plan. What was edited is now established for the two replication plans: the logbook
    says the coordinator replaced estimated clock times by file times at 09:44 and changed
    nothing else (`LOGBOOK.md` entry 9, disclosure 1), and putting the earlier time back in
    the date line ("06:05 GMT" in the Amendment 1 plan, "10:05 GMT" in the Amendment 3 plan)
    reproduces both recorded checksums in full (recomputed for this report; 090, section 11,
    says the same of the Amendment 3 plan). So the sets, rules and bars of both plans are those
    that experiment 090 implemented. The clock times themselves stay unconfirmed. For the
    Amendment 3 plan one bound comes from the files: its implemented text existed by 09:30:30,
    the file time of `config_amendment3.json`, which holds its checksum, and the earliest
    neighbour run of R4 or R2b started at 09:34:11 (`results/090_replication/R4/stages.jsonl`).
    The sets, counts, seeds, horizons and bars in both config files agree with the present
    texts. `config_amendment3.json` adds two rules that the plan does not state (keys
    `sets.R2b.budget` and `sets.R2b.closure_exclude_above`): a budget of 60 CPU hours for R2b,
    with its orbits run in order of increasing T*, and the exclusion of records whose closure
    exceeds 1e-6. The registry row for R2b repeats the budget (`results/registry.csv`), and the
    logbook says both rules were in the task given to the agent (`LOGBOOK.md` entry 9,
    disclosure 3). The budget did not bind: all 101 orbits were measured in 18.30 of 60 CPU
    hours, and the closure rule excluded no record (`results/090_replication/R2b/budget.json`;
    `results/090_replication/logs/prepare_R2b.log`). *Effect:* none.
11. **Smaller points, none with an effect on a verdict.** The frozen tables and the pipeline's
    README still word bar (i) as it stood before the last protocol change, while the verdict
    file applies the protocol's bar (082, section 7). The sample draw is documented only in
    the code (082, section 5(a)). Replication code changed after the R2 and R3 folders were
    started; the numbers are reported unchanged by the rebuild (090, section 10). The same
    holds for R2b and R4: `config_used.json` of both folders lists three scripts as changed
    after the folder was started (`analyse_amendment3.py`, `check_headline_amendment3.py`,
    `run_neighbours.py`). The README says that `run_neighbours.py` received its budget code
    before any neighbour ran and that the other two are analysis scripts written during the
    runs (090, section 11.12); only the final versions exist. Two things were looked at before
    the Amendment 3 runs had ended: a code test of the budget stop measured three orbits of
    R2b at 09:35, all three among the orbits of R2, and a provisional analysis of 9 orbits of
    R4 was made at 09:38 to test the analysis script. The README says no selection, score,
    threshold or rule changed afterwards (090, sections 11.10 and 11.12). The count of early
    post-freeze targets in `LOGBOOK.md` entry 8 (38) differs from the files (42); the files
    settle it (section 4). One R2 record is the equal-mass member of the opened family
    (section 7).

Budget: iteration round 2 of 4 is in use; openings used: 1 of 3 (`LOGBOOK.md` entry 7;
`notes/08_amendment_3_replication_extension.md`).

**Limits.** The list holds what the logbook, the amendments and the files show. An action that
left no trace in them cannot appear here.

## 9. Limits

What part B supports is narrow: one family, finite times and distances, double-precision
arithmetic, and an outcome label that is sensitive to its departure bound (the pre-registered
rows of section 2) and that, on EXPLORATORY evidence (084), may measure a beat of the
linearised motion. One result of four was positive. It was replicated for S2 under the rule of
Amendment 3 and not under the rule of Amendment 1, and no replication set meets the frozen
requirement of post-freeze orbits (section 7; section 8, item 7).

**Not rigorous.** No interval arithmetic was used anywhere. A verdict rests on runs at
different precisions agreeing. Every interval resamples orbits of one family as if they were
independent, which they are not.

**One family for the main test.** All 135,445 orbits are one planar family from one source,
with masses between 0.7 and 1.2. Only displacements in the plane were tried.

**Finite N and rho, double precision.** "Regular" was measured for 2,000 periods at nine
distances with 32 or 64 neighbours, in double precision; 72 neighbours of 9 orbits were re-run
at 113 bits for 500 periods. Y turns on few neighbours: the sampled orbit `1.031_1.035` has 55
of 64 regular and near, a share of 0.86 (frozen tables), 3 neighbours short of a share of 0.9
(the same arithmetic is in 084, section 10, EXPLORATORY). Slow chaos passes as regular at this
N.

**Weaknesses of the outcome label.**

- The departure bound compares with the opening period. EXPLORATORY evidence (section 2) says
  it then measures a beat of the linearised motion and not whether a neighbour left.
- Y is read at one distance. Linearly unstable orbits have regular-looking neighbours
  (N = 2,000) at larger distances: under the primary label 9 of them reach a share of 0.9 at
  rho = 1e-3 or 3e-3 (084, section 5.1, EXPLORATORY).
- Bar (ii) is in effect a statement about un5 alone (section 2).
- The baselines of H-regular could not learn: two of the six blocks hold no linearly stable
  orbit (084, section 8, EXPLORATORY remark).

**The graded result.** S4 beat a baseline whose rank correlation here cannot be told from 0
(section 3). EXPLORATORY (084): a quantity of the linearised motion, added post hoc, ranked
the radius as well as S4 (section 3). S4 is not a function of the orbit alone: it changes with
the starting state (section 3). On the two further sets of Amendment 3, S2 met both conditions
and S4 met them on one set only; one of those sets is a fresh sample of the development
family, and the other is nearly one family followed for 300 periods (section 7).

**What a theorem-level statement would need.** None of the following was done.

1. A validated enclosure of each periodic orbit and of its multipliers, to make "linearly
   stable" a rigorous statement.
2. Rigorous bounds on the angles and the twist: no resonance up to order 4 and a
   non-degenerate twist are the conditions of the KAM statement quoted in part A, section 7.
3. Even then the conclusion is limited. The statement gives many quasi-periodic neighbours
   close enough to the orbit, not all neighbours and not a size. With two modes those motions
   do not wall off the rest of the neighbourhood (general background, recalled [REC], not
   computed here). A statement for a stated distance and a stated time would need explicit
   bounds on the remainder of the normal form, of which S2 and S3 are unvalidated estimates.
