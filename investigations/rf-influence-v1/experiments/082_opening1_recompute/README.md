# Experiment 082: independent recomputation of the numbers behind the four verdicts of opening 1

Written 25 December 2026. Units: G = 1. Family: `liliao_large / nonhier135445` (opening 1, logbook
entry 6). Wording: "regular" means "regular and near for N = 2,000 periods at the stated distance
rho by the stored indicators"; "linearly stable / linearly unstable" are verdicts of labeller A for
perturbations in the plane; `stable` / `unstable` in file fields are those codes. No novelty
claim is made.

## 1. Purpose and result

PROTOCOL.md section 8 asks for "an independent recomputation of its headline numbers by an agent
that did not write the pipeline". This folder recomputes every number behind the four verdicts
from the raw stage files of `results/080_lockbox/liliao_large__nonhier135445/`, with code written
here from the definitions in PROTOCOL.md sections 2, 6, 7, the module docstring of
`src/rfi/neighbourhood.py` and the documentation in `experiments/080_lockbox/README.md`.

**Result: no number differs.** 220 quantities were compared with the pipeline's
`analysis_before_postfreeze/summary.json`, `verdicts.json` and `orbit_table.csv`: 210 CONFIRMED
(counts equal; real numbers equal to 1e-9 relative), 4 CONFIRMED within Monte-Carlo error (ends
of bootstrap intervals; the random streams differ by construction), 6 with no counterpart on one
side, 0 DIFFERS. The four verdicts come out the same here: H-regular **not met**, H-graded
**met**, H-compress **not met**, H-boundary catalogue parts hold, post-freeze part pending (the
post-freeze folder was not read or touched). Full table: `results/082_opening1_recompute/comparison.md`.

*Added 25 December 2026 (`notes/11_completeness_review.md`, finding 12).* "Post-freeze part
pending" here and in the heading of section 5 (f) is the state at the time of writing. The
final verdict of H-boundary now exists: uninformative
(`results/080_lockbox/liliao_large__nonhier135445/analysis/verdicts.json`; `LOGBOOK.md`
entry 8). Experiment 082 did not recompute the post-freeze part of that verdict.

What "independent" covers and what it does not: section 8.

## 2. How it was done (order of work)

1. Read CHARTER, PROTOCOL, LOGBOOK, 080 README and CHANGES, notes 06 and 07, the docstring of
   `rfi.neighbourhood` (printed with `ast.get_docstring`; the module was **not imported**; the
   label definitions were reproduced from the docstring and PROTOCOL section 2), and
   `config_used.json` of the run folder.
2. Wrote `exact_bound.py` and `recompute.py` and ran them. Until then neither
   `analyse_lockbox.py` nor `lockbox_lib.py` nor anything in `analysis_before_postfreeze/` had
   been opened. The readings R1 to R6 in the docstring of `recompute.py` were fixed at that point.
3. Opened the pipeline's `summary.json`, `verdicts.json`, `tables.md`, `orbit_table.csv`. Wrote
   `recompute_extras.py` (auxiliary numbers that the summary prints and the first pass had not
   computed: neighbour classes, horizon flips, class changes in the re-checks, the boundary error
   of P1, Monte-Carlo spread of bootstrap ends) and `compare.py`. `recompute.py` was not changed
   in substance after step 2 (one dead loop was deleted; its output is identical, checked).
4. The sample draw could not be reproduced from the documentation. Only then were
   `stage_sample` in `run_regular_test.py` and `stable_rng` / `stratum_of` in `lockbox_lib.py`
   read (about 60 lines), and the rule re-implemented in `check_sample_draw.py`.
   `analyse_lockbox.py` was never read.

No sealed catalogue was loaded. `RFI_UNSEAL_LOCKBOX` was never set. No frozen file, no file of
the run folder, no logbook or charter was edited; git was not touched. No package was installed.

## 3. Commands, runtimes, seeds

From the investigation root (one process; measured 84 s wall in all on the shared machine):

```
bash experiments/082_opening1_recompute/run_all.sh
```

| Script | Does | Time (about) | Output in `results/082_opening1_recompute/` |
|---|---|---|---|
| `exact_bound.py` | exact stratified bound (KKT point by bisection) and its self-test: Clopper-Pearson for one stratum (8 cases, agreement 1e-15), brute-force grid for 2 and 3 strata (7 random cases), SLSQP from 12 starts for 4 to 9 strata (4 random cases, agreement 1e-11) | 2 s | `exact_bound_selftest.log` |
| `recompute.py` | parts (a) to (i), first pass | 35 s | `recompute.json`, `orbit_table.csv`, `flag_disagreements.csv` (header only: none), `flag_undecided.csv` (917 rows), `neighbour_label_changes_tol.csv` (header only: none), `recompute_console.log` |
| `recompute_extras.py` | second pass (E1 to E7) | 25 s | `extras.json` |
| `check_sample_draw.py` | re-draws the sample with the rule read in the code | 4 s | `sample_draw_check.json` |
| `checks_exploratory.py` | integrity checks of the stage files; exploratory description of the top stratum | 10 s | `exploratory.json` |
| `compare.py` | the comparison table | 1 s | `comparison.md`, `comparison.json` |

Seeds: bootstraps `numpy.random.default_rng(20261224)` (2,000 replicates, orbits resampled inside
sampling strata), one-group bootstrap 20261225, Monte-Carlo spread seeds 1001 to 1020 and 2001 to
2020, self-test 82. Everything else is deterministic.

## 4. Readings used here (fixed before the pipeline's analysis was opened)

| # | Reading | Open point of the text | Variant computed beside it |
|---|---|---|---|
| R1 | neighbour is "regular and near" at N: `horizons[N].alive`, MEGNO < 3.0, energy error of that horizon < 1e-9, excursion of that horizon <= 10 x `excursion_first_period`; drift label adds drift < 1e-7 | strict or non-strict inequalities | no neighbour sits on a threshold (0 exact ties among 35,213 completed runs); 107 are within 1 % of the bound 10 |
| R2 | share = regular-and-near / all neighbours of the rung | stopped runs in the denominator | - |
| R3 | Y from all 64 neighbours at rho = 1e-4 (`iso` k 0 to 31 and `isox` k 32 to 63), Y = 1 when share >= 0.9 | - | first 32 only (exploratory) |
| R4 | rho_50: first rung whose share is below 1/2, log-linear interpolation from the rung before it; below the ladder when the first rung is below 1/2; above when none is; coded rho_min / 3, rho_max x 3 in rank statistics | first or last crossing when shares are not monotone (133 of 417 orbits are not) | last crossing; first 32 at the rung of Y; uncensored only (all exploratory) |
| R5 | weight of a sampled orbit = population of its sampling stratum / orbits sampled from it | - | - |
| R6 | all 32 sampled undecided orbits were decided by the ladder (linearly unstable at 80 bits, margins -21.3 to -13.1), so "removed / counted stable / counted unstable" coincide | - | - |

All of R1 to R4 turned out to be the pipeline's readings: the nine shares, Y, the rho_50 code and
the rho_50 value agree for all 417 orbits.

## 5. Confirmatory results (the frozen bars), recomputed here

### (a) Strata and sample

| | st1 | st2 | st3 | st4 | un1 | un2 | un3 | un4 | un5 | undecided |
|---|---|---|---|---|---|---|---|---|---|---|
| population (labels.jsonl) | 13 | 48 | 381 | 12,873 | 7 | 45 | 386 | 2,695 | 118,080 | 917 |
| sampled | 13 | 32 | 32 | 64 | 7 | 45 | 64 | 64 | 64 | 32 |

Rung-0 verdicts: 13,315 linearly stable, 121,213 linearly unstable, 917 undecided; no decided
orbit outside the strata; all 917 undecided orbits have a rung-0 margin below -1e-1 (-22.1 to
-12.6). The stored margin equals the protocol's formula applied to the stored coefficients
(a, b) for all 135,445 orbits (largest relative difference 0). Sample: 417 orbits, no duplicate,
each a member of its stratum, counts as registered, label of record / final stratum / S_bin
recomputed without mismatch.

**The draw is not reproducible from the documentation.** README, CHANGES and PROTOCOL give the
seed and the counts, not the stream. 14 guesses (default_rng / RandomState / `random`, one stream
or one per stratum, file order or sorted ids) share 92 to 106 of 417 ids with the sample (the
strata taken whole account for 65). The rule in the code is: ids of a stratum sorted,
`default_rng(SeedSequence([20261224, crc32("liliao_large:nonhier135445"), stratum index]))`,
`rng.choice(len(ids), take, replace=False)`. Re-implemented here it returns the 417 ids in the
stored order, for all ten strata (`sample_draw_check.json`).

### (b) Neighbour labels

133,440 neighbour lines, 320 per orbit (9 x 32 + 32), all at tolerance 1e-18 in double precision,
drawn at the stated distance (largest relative deviation of the stored norm from rho 4e-16);
35,213 completed, 91,489 close approach, 6,738 escape. Regular and near at N = 2,000: 23,432
(primary), 23,423 (with the drift test), 27,039 / 28,894 / 31,050 (departure bound 30 / 100 /
off). Per-orbit values: `orbit_table.csv`.

Mean share of regular-and-near neighbours per rung, primary label, by final stratum:

| stratum | n | 1e-5 | 3e-5 | 1e-4 | 3e-4 | 1e-3 | 3e-3 | 1e-2 | 3e-2 | 1e-1 | Y = 1 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| st1 | 13 | 0.349 | 0.317 | 0.320 | 0.346 | 0.392 | 0.315 | 0.089 | 0.002 | 0 | 2 |
| st2 | 32 | 0.760 | 0.753 | 0.745 | 0.742 | 0.572 | 0.360 | 0.116 | 0.010 | 0 | 19 |
| st3 | 32 | 0.896 | 0.897 | 0.899 | 0.883 | 0.796 | 0.511 | 0.112 | 0.003 | 0 | 23 |
| st4 | 64 | 0.834 | 0.809 | 0.783 | 0.716 | 0.473 | 0.201 | 0.028 | 0.001 | 0 | 34 |
| un1 | 7 | 0 | 0 | 0.033 | 0.121 | 0.304 | 0.496 | 0.214 | 0.022 | 0 | 0 |
| un2 | 45 | 0 | 0 | 0.011 | 0.094 | 0.269 | 0.308 | 0.120 | 0.010 | 0 | 0 |
| un3 | 64 | 0 | 0 | 0.001 | 0.007 | 0.068 | 0.124 | 0.041 | 0.002 | 0 | 0 |
| un4 | 64 | 0 | 0 | 0 | 0.001 | 0.003 | 0.003 | 0.003 | 0 | 0 | 0 |
| un5 | 96 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

### (c) H-regular: NOT MET (pipeline: not met)

Primary label. Table S_bin x Y (S1Y1 / S1Y0 / S0Y1 / S0Y0): **78 / 63 / 0 / 276**; weighted to the
family 7,143.125 / 6,171.875 / 0 / 122,130.

| Bar | Count | Share | Exact 95 % bound | Needs | Holds |
|---|---|---|---|---|---|
| (i) linearly stable, margin above 1e-2, with Y = 1 | 34 of 64 | 0.531 | lower 0.42144 | >= 0.85 | no |
| (ii) linearly unstable with Y = 1 (six sampling strata: un1 to un5 and the undecided pool; weights 7, 45, 386, 2,695, 118,080, 917) | 0 of 276 | 0 | upper 0.044213 | <= 0.05 | yes |

Bar (i) has one stratum, so its bound is the one-sided Clopper-Pearson bound. Bar (ii): the
optimum puts everything in un5 (p = 0.04573 at n = 64, weight share 0.9668); the same value from
SLSQP with 12 starts (0.0442132). "Uninformative" conditions: Y = 1 / Y = 0 = 78 / 339; populated
strata 4 and 5; 64 orbits in the top stratum: none applies.

Reported, no bar: weighted balanced accuracy 0.97595, bootstrap interval here [0.9702, 0.9819]
(pipeline [0.9701, 0.9814]); 0.75964 with the unstable share at its upper bound; unweighted on
the sample 0.90708; with every stratum given equal weight 0.87489 (see section 7, item 2).

The same under the other labels (pre-registered sensitivity rows; the verdict is that of the
primary label):

| Label | Table | Bar (i): count, lower bound | Bar (ii): count (by stratum un1..un5, pool), weighted share, upper bound | Weighted bal. acc. [bootstrap] | With unstable share at its bound | By the bar |
|---|---|---|---|---|---|---|
| primary (bound 10) | 78 / 63 / 0 / 276 | 34 of 64, 0.4214 | 0 of 276 (0,0,0,0,0,0), 0, 0.04421 | 0.9759 [0.970, 0.982] | 0.7596 | not met |
| with the drift test | 78 / 63 / 0 / 276 | 34 of 64, 0.4214 | 0 of 276, 0, 0.04421 | 0.9759 [0.970, 0.982] | 0.7596 | not met |
| departure bound 30 | 113 / 28 / 1 / 275 | 52 of 64, 0.7140 | 1 of 276 (1,0,0,0,0,0), 8.2e-6, 0.04421 | 0.9902 [0.985, 0.994] | 0.8240 | not met |
| departure bound 100 | 115 / 26 / 9 / 267 | 54 of 64, 0.7494 | 9 of 276 (1,7,0,1,0,0), 4.1e-4, 0.04423 | 0.9896 [0.983, 0.995] | 0.8296 | not met |
| departure bound off | 115 / 26 / 27 / 249 | 54 of 64, 0.7494 | 27 of 276 (4,18,4,1,0,0), 7.2e-4, 0.04431 | 0.9879 [0.981, 0.993] | 0.8294 | not met |

Y = 1 by final stratum (st1, st2, st3, st4 of 13, 32, 32, 64): primary 2, 19, 23, 34; bound 30:
5, 24, 32, 52; bound 100 and off: 5, 24, 32, 54. The drift test changes 9 neighbour labels of
23,432 and no Y. At N = 1,000 the table and both bars are the same as at N = 2,000 (no orbit
changes Y).

### (d) H-graded: MET (pipeline: met)

141 linearly stable sampled orbits, twist status `ok` for all 141. rho_50 inside the ladder 113,
below 28, above 0; censored share 0.1986 (limit 1/3).

| Score | Spearman with rho_50 | 95 % interval here (inside strata) |
|---|---|---|
| S0 margin | -0.0485 | [-0.213, 0.104] |
| S1 | 0.2425 | [0.061, 0.401] |
| S2 twist reach | 0.8943 | [0.844, 0.930] |
| S3 normal-form radius | 0.7838 | [0.685, 0.857] |
| **S4** | 0.8377 | [0.758, 0.896] |
| S5 | 0.2147 | [0.068, 0.347] |
| **S4 - S0** | **0.8861** (needs >= 0.10) | **[0.745, 1.024]** (lower end needs > 0) |

Pipeline: 0.8861, interval [0.740, 1.034]. Over 20 further seeds here the lower end ranges from
0.730 to 0.747 (sd 0.004) and the upper from 1.019 to 1.039: the pipeline's ends lie inside.
One resampling group (not used by the bar): [0.715, 1.058] here, [0.705, 1.065] pipeline. S2
alone ranks rho_50 better than S4 in this family (S2 - S0 = 0.943), as on the pilot. With the
drift test every number of this block is the same (same Y and rho_50 for every orbit).

### (e) H-compress: NOT MET (pipeline: not met)

141 linearly stable, 276 linearly unstable sampled orbits; all 417 tables converged, no error.
C1-K predicts "linearly unstable" for every sampled orbit at every K = 0, 4, 8, 16, 32, 64:
confusion 0 / 0 / 141 / 276, balanced accuracy **0.500** at each K (bar: >= 0.90 at K = 16), also
0.500 weighted. The stored prediction equals the sign of the stored truncated margin everywhere.
Largest truncated margin among the 141 linearly stable orbits at K = 64: -334 (median -1,378).
35 to 38 orbits per K have an overflow (margin written as the string "-inf"); all of them are
linearly unstable, so they count as correct predictions.

### (f) H-boundary, catalogue part (post-freeze part pending; pipeline verdict so far: uninformative)

Scores on non-anchor orbits with a decided rung-0 verdict; positive class = linearly stable.
P1's confusion and balanced accuracy recomputed from `hboundary_predictions.npz` (joined to
`labels.jsonl` on the id: the two files are in different orders); the exact margin formula
applied here to the stored fitted (a, b) gives the stored fitted margin (difference 0) for all
135,445 orbits at all four sizes.

| Anchors | Test orbits (stable / unstable) | P1: TP / FN / FP / TN | P1 bal. acc. | Best baseline, as stored | Gain | P1 boundary error t2p_mean (recomputed here) | Best baseline's, as stored |
|---|---|---|---|---|---|---|---|
| 30 | 134,498 (13,311 / 121,187) | 11,723 / 1,588 / 2,338 / 118,849 | 0.93070 | svm_rbf 0.74423 | 0.18647 | 2.841e-3 | 4.502e-2 |
| 100 | 134,428 (13,304 / 121,124) | 12,729 / 575 / 315 / 120,809 | 0.97709 | mlp 0.91869 | 0.05840 | 6.051e-4 | 1.063e-2 |
| 300 | 134,228 (13,290 / 120,938) | 13,193 / 97 / 63 / 120,875 | 0.99609 | svm_rbf 0.90024 | 0.09585 | 1.163e-4 | 6.524e-3 |
| **1,000** | 133,528 (13,229 / 120,299) | **13,182 / 47 / 18 / 120,281** | **0.998149** | mlp **0.949854** | **0.04830** (needs >= 0.005) | **4.768e-5** | 1.964e-3 (ratio 0.024, needs <= 0.5) |

The baselines' predictions are not stored, so their balanced accuracy and boundary error are
read from `hboundary.json`; the maximum over the 16 to 21 stored baselines was re-taken here and
names the same baseline. The boundary error of P1 was recomputed here (grid of 270,087 edges at
step 0.001, 1,947 with an undecided end left out, 1,749 true boundary edges, 1,747 predicted at
1,000 anchors; mean distance between edge midpoints in the (m1, m2) plane) and equals the stored
value at all four sizes. P1's 65 wrong verdicts at 1,000 anchors by stratum: st2 1, st3 5, st4
41, un3 1, un4 1, un5 16.

## 6. Descriptive results (no bar), recomputed here

**(g) Flag audit.** 135,445 flags. Flag "stable" and A linearly stable: 13,315; flag "not
stable" and A linearly unstable: 121,213; flag "not stable" and A undecided: 917. Disagreements
among the 134,528 decided orbits: **0** (`flag_disagreements.csv` has no row). Undecided: 917,
none flagged stable, rung-0 margins -22.09 to -12.56, median -16.71 (`flag_undecided.csv`, with
the ladder verdict of the 32 sampled ones: all linearly unstable).

**(h) Labeller B against A, 417 sampled orbits.** Same verdict 417 of 417 (141 / 276); B decided
412 at rung 0 and 5 at rung 1. |min(2 - |rho_j|) of B - `margin_rho` of A|: median 1.78e-10,
largest 5.3e-3 (pipeline: the same). The largest value belongs to the undecided pool (margins
-13 to -21, relative difference at most 2.8e-4); over the 385 orbits decided at rung 0 the
largest is 2.7e-6. The stored `margin` fields of A and B are not comparable (largest difference
0.89): B's discriminant term is D / 4, A's is sqrt(D) (checked on all 141 linearly stable
orbits); the pipeline compares the term that is common to both.

**(i) Re-checks.** Tolerance 1e-15 against 1e-18: 33,360 re-runs (every k = 0 mod 4, each with
its twin). Labels changed at N = 2,000: **0** primary, 0 with the drift test, 0 at bounds 30 and
100, 1 with the bound off; 0 at N = 1,000. The six-way class (regular / departed / chaotic /
escape / close / unreliable) changes for 805 neighbours, 730 of them escape <-> close among runs
that stop either way. 113 bits, 500 periods: 9 orbits (all with S_bin = 1), 72 pairs, **0**
labels changed, 1 class change (escape -> close); |MEGNO difference| over the 52 pairs alive in
both: median 1.7e-9, largest 1.5e-7. Horizon: 302 primary neighbour labels differ between
N = 1,000 and 2,000 (296 regular -> not, 6 the other way) of 133,440; no orbit changes Y; rank
agreement of rho_50 between the horizons 0.9984.

## 7. Things found that are not differences of numbers

1. **Wording in the pipeline's `tables.md` and in 080 README section 4 reading 4.** Both still
   describe bar (i) as "the smaller of the bootstrap bound and the value with the share of bar
   (ii) at its exact upper bound" (the bar before the last protocol change). `verdicts.json`
   evaluates the protocol's bar (i) (34 of 64, exact lower bound 0.421); the 0.760 appears there
   as "reported, no bar". The verdict is not affected; the sentence is stale.
2. **"Equal-strata" column.** The pipeline's `balanced_accuracy_equal_strata` (0.907) is the
   unweighted value on the sample. With unequal counts per stratum (13 to 64) that is not an
   equal-strata value; with each stratum given equal weight it is 0.875 (primary label). No bar
   uses either.
3. **The sample draw is documented only in the code** (section 5a).
4. **Pitfalls of the stage files:** `labels.jsonl` is in order of job completion while the
   `.npz` is sorted by id; `hcompress.jsonl` writes "-inf" and "nan" as strings.
5. **Bar (ii) holds with little room and rests on one stratum.** The bound 0.0442 is the
   zero-event bound of the 64 orbits of un5 times its weight share. One orbit with Y = 1 among
   those 64 would have given 0.0696 (computed here, exploratory); one in un4 or in the undecided
   pool would have left it at 0.0442.

## 8. Limits

- **Independent at the analysis stage only.** Nothing was re-integrated: labeller A's margins,
  the neighbour runs with their MEGNO / energy / excursion values, the scores S0 to S5, the C1-K
  margins and P1's fitted coefficients are taken from the stage files as the frozen pipeline
  wrote them. The meaning of the stored fields (`alive`, `excursion`, `excursion_first_period`)
  was taken from their names and the docstring. An error upstream of the stage files would be
  reproduced here unchanged.
- **Baselines of H-boundary are read, not recomputed** (their predictions are not stored). The
  post-freeze part was not examined.
- **Bootstrap intervals** use this folder's own random stream; ends differ from the pipeline's
  by up to 0.01 and are compared through the spread of 20 seeds. They are intervals over orbits
  of one family, whose members are not independent.
- **The second pass** (`recompute_extras.py`) was written after the pipeline's summary had been
  seen; its class definition (E1) was a reading that happened to reproduce the pipeline's counts
  at the first attempt, which is weaker evidence than the first pass.
- **The exact bound** is exact for binomial sampling in each stratum; un1, un2 and st1 were taken
  whole (no sampling error there), which the binomial model ignores (conservative for those
  strata, negligible weight).
- The baselines of H-regular (logistic regression, nearest neighbours, leave-one-block-out) and
  the calibration slope of the mode-wise draw were not recomputed: no bar uses them.

## 9. Exploratory, post-hoc (not confirmatory; `exploratory.json`)

- Top stratum (margin above 1e-2, 64 orbits): the 30 orbits with Y = 0 have a median S4 of
  7.6e-7 against 1.0e-5 for the 34 with Y = 1; the share at rho = 1e-4 has rank correlation 0.78
  with S4, 0.71 with S2 and -0.21 with the margin. 9 of the 30 have rho_50 below the ladder, and
  20 of the 30 have Y = 1 with the departure bound off. Reference-state closure in this stratum
  is at most 3.5e-11, far below the smallest rho.
- Variants of the readings, primary label: Y from the first 32 neighbours gives 38 of 64 in bar
  (i) (lower bound 0.483) and 0 of 276 in bar (ii); rho_50 by the last crossing gives S4 - S0 =
  0.910 (inside / below 116 / 25); uncensored orbits only (113) give Spearman 0.742 for S4 and
  -0.434 for S0. H-graded under departure bounds 30, 100, off: S4 - S0 = 0.902, 0.899, 0.899
  with censored shares 0.071, 0.035, 0.028 (the pipeline's summary has no counterpart).
- Reference states: 185 of 417 exceed the closure bound 1e-12; the largest (5.9e-7) are in un5.

## 10. Files

| File | Content |
|---|---|
| `exact_bound.py` | exact stratified bounds and self-test |
| `recompute.py` | first pass, parts (a) to (i) |
| `recompute_extras.py` | second pass, E1 to E7 |
| `check_sample_draw.py` | the draw re-implemented from the rule read in the code |
| `checks_exploratory.py` | integrity checks, exploratory description |
| `compare.py` | comparison with the pipeline's analysis |
| `run_all.sh` | runs everything in order |
