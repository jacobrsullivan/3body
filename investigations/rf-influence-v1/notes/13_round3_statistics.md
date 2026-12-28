# Note 13. Round 3: the statistics, the deciding bars and the rules of the conclusion

Second version, written 26 December 2026 for round 3 of the `rf-influence-v1` campaign by an AI research agent
(label "r3ext-stats"). It replaces the version of the same day by the agent "stats", whose design it keeps for the
sets A, D and C2 and extends to the decisions of `LOGBOOK.md` entry 17 (primary PE, comparators C2 and C3, sets L, H
and U). Units: G = 1. Paths are relative to `investigations/rf-influence-v1/`.

**Dated note, 26 December 2026 (repair after three adversarial reviews).** Sections 1 to 14 stand as they were written and are the record of the design at that time. Section 15, added at the end, lists every point at which `PROTOCOL_ROUND3.md` and `r3_analyse.py` version 2.1 now differ from them; the protocol and the script hold. **Second dated note, 26 December 2026 (after the last check before the freeze).** Section 16, added at the end, lists what version 2.2 of the script changed; the protocol and the script hold.

**Status: DEVELOPMENT PHASE. This is a design document. Nothing in it is a test result and nothing in it is frozen.**
It becomes binding when the round-3 protocol cites it and the round-3 manifest lists the checksum of
`experiments/110_round3_test/r3_analyse.py`, which implements it. Every number below comes from development orbits
(orbits measured before, with known outcomes). No orbit of the test sets A, D, C2, L or H was touched. **Nothing of
the family hpro114 (set U) was read, computed or printed**: where set U is simulated, development orbits of other
families stand in for it. No sealed file was read and `RFI_UNSEAL_LOCKBOX` was never set. Not reviewed by a
statistician. No claim of originality is made.

**Bottom line.**

1. Round 3 has **twelve deciding bars**: three for set A, two each for D, C2, L and U, one for H (section 5). Every
   other statistic is reported without a bar.
2. The analysis script reproduces the development table of experiment 118 (`results/118_cap_judge/table.md`) for
   P = PE, comparator C2, C1, C0 and PN on all seven development sets: 320 numbers, largest difference 3.3e-16
   (`results/112_round3_stats/reproduce.md`, section 1).
3. The bars of A, D and C2 are unchanged. On every catalogue development orbit PE equals `rho_geo` bit for bit, and
   the simulation gives the earlier numbers again (1,238 numbers, largest difference 0; `passmarks.md`, last
   section).
4. If fresh orbits behave like the development orbits of their family and the uncertainty of the development
   estimates is carried along, the ten bars of the five sets from seen families are all met with probability 0.56
   to 0.76 (section 9). The range is the choice of Lagrange stand-in: 24 orbits on which the cap constant was not
   tuned, or all 55.
5. **Set H tests the size of the radius along the period ratio X and nothing else.** A rule with no knowledge of the
   single orbit meets its one bar with probability 1.000. This is stated in the bar table, in the sentence of the
   set and in the conclusion.
6. **Set U has three outcomes fixed in advance**: "the rule transfers" (both bars met), "level only" (the size bar
   met, the second bar not), "does not transfer" (the size bar not met). If the family behaves like hier114, the
   expected outcome is "level only" (probability 0.97 to 1.00), with P too generous by a factor of about 1.3 to
   1.7 at the median; if it behaves like the Lagrange family, "transfers" (0.96). The probability that all twelve
   bars are met is therefore between 0.00 and 0.73.
7. The pilot radii of set U (range 0.012 to 0.26, `LOGBOOK.md` entry 16) were used for nothing here. They may be
   used for the ladder of U only (section 5.6).

## 1. Terms

- **Repeating orbit, neighbour, distance rho.** A repeating orbit is a planar three-body motion that returns to its
  starting state after one period (up to a rotation). A neighbour is a motion started at distance rho from it in the
  scale-free norm of `src/rfi/neighbourhood.py` (1 is roughly the orbit's own size).
- **Linearly stable.** Verdict of labeller A (`src/rfi/labels.py`): small displacements in the plane do not grow
  exponentially, in the linearised motion. **Linearly unstable**: they do. **Undecided**: double precision cannot
  place the orbit.
- **Regular (label v2).** A neighbour is regular at a horizon of N periods when it reaches N periods, its relative
  energy error is at most 1e-9, its MEGNO (a chaos indicator that tends to 2 for orderly motion) is at most 3, and
  its excursion is at most 3 times the excursion of the linearised motion
  (`experiments/100_label_repair/label_v2.py`, candidate "c").
- **Rung, ladder, share.** A rung is one measured distance; the ladder is the list of rungs of a set. The share of
  a rung is the number of regular neighbours divided by the number of sampled neighbours.
- **rho_50 and its censoring code.** The smallest distance at which the share falls through 1/2: the lowest pair of
  consecutive rungs with share at least 1/2 and then below 1/2, interpolated linearly in log rho
  (`rfi.neighbourhood.regular_radius`). Code 0: inside the ladder. Code -1: the share is below 1/2 at the smallest
  rung; the coded value is the smallest rung divided by 3. Code +1: the share never falls through 1/2; the coded
  value is the largest rung times 3.
- **Predicted radius.** A number computed from the orbit alone. A linearly unstable orbit has the predicted radius 0
  for every candidate ("not regular at any rung"). **Abstention**: no prediction. **Infinite**: the candidate found
  no limit and says "regular" at every rung.
- **P, the primary.** PE = min(`rho_geo`, 1.41 / E_perp). `rho_geo` is the radius of
  `results/106_refine_judge/frozen_candidates.md`, section 2. E_perp is the lowest-order excursion of the shape of
  the triangle per unit displacement, orthogonal to the shape curve of the orbit
  (`results/118_cap_judge/frozen_candidates_v2.md`, sections 5 and 13). "The cap binds" on an orbit when
  1.41 / E_perp is below `rho_geo`.
- **Comparators.** **C1** = `rho_S2` (no tuned number). **Comparator C2** = `rho_geo` without the cap. (The name
  C2 is also that of a test set; this note always writes "comparator C2" or "set C2".) **C0** = one radius for
  every orbit of the set, refitted on the scored sample (section 3.1). **C3** = one radius for every orbit of the
  set, fixed from development data before the freeze (section 3.6).
- **The rule.** "A neighbour cloud at distance rho is regular over the measurement horizon exactly when the orbit is
  linearly stable and rho <= predicted radius."
- **In scope.** An orbit that is linearly stable, has twist status "ok", does not sit on a resonance line of order
  at most 4, has both stability angles (the two rhythms of a displaced neighbour, in turns per period) at least
  0.003 from 0 and from 1/2, and whose slower angle makes at least 20 turns within the horizon. The flag is
  computed from the orbit alone before any neighbour run. **Short-horizon orbit**: linearly stable and out of scope
  only because of the 20-turn condition.
- **Negative control.** A linearly unstable orbit that is measured like the others.
- **x.** log10(measured rho_50 / predicted radius), for an orbit with code 0 and a finite positive prediction.
  x > 0: the prediction is too strict; x < 0: too generous. **Half width**: half of the 16 % to 84 % range of x.
  **dex**: one unit of log10; 0.1 dex is a factor 1.26, 0.2 dex a factor 1.58, 0.3 dex a factor 2.
- **Near pair.** An (orbit, rung) pair with abs(log10(rung / rho_50)) <= 0.5, the coded value standing in for a
  censored radius. The rule is right for a pair when [rung <= predicted radius] equals [share >= 1/2].
- **Spread of the radii.** The 16 % to 84 % range of log10(rho_50) over the in-scope orbits of a set with a radius
  inside the ladder, in decades.
- **Stratum.** A group of in-scope orbits defined before any neighbour run and written with the predictions: the
  band of the nominal period ratio X (sets H and U), the band of the mass parameter beta (set L), and the flag
  "large displacement". **Level shift**: after a displacement is drawn, the sampler moves the neighbour onto the
  energy and angular-momentum level of the orbit; the level shift is the size of that correction divided by rho.
  **Large displacement**: the median level shift of the draws at the rung nearest P exceeds 0.05.
- **Development orbits and stand-ins.** Orbits measured before the freeze. "opened": the 141 linearly stable of the
  417 orbits sampled from `liliao_large/nonhier135445` by opening 1. "R3": 48 orbits of `liliao_large/roadmap_case1`.
  "R4", "pilot2": 48 and 32 orbits of `liliao_large/roadmap_case2`. "Lagrange development set": 55 linearly stable
  elliptic Lagrange solutions (experiments 111 and 113), of which the "tuning half" (24) fixed the constant 1.41 and
  the "scoring half" (24) did not. "hier114 development set": 53 linearly stable in-scope orbits of the retrograde
  hierarchical family (experiment 116). They stand in for the sets A, D, C2, L and H. No development orbit of the
  prograde family hpro114 (set U) exists.
- **Bootstrap.** Resampling the orbits of a set with replacement to see how much a statistic would move from one
  sample to another. **Cell**: a group of orbits with neighbouring parameters (section 4).
- **Two-stage draw.** A simulated test sample drawn from a resample of the development pool, so that the
  uncertainty of the development estimate enters.

## 2. Which orbits count for what

| Group | Counts in | Reported apart |
|---|---|---|
| In scope, measured | every deciding statistic; every stratum | |
| Linearly unstable, measured (negative controls) | the orbit-level outcome and the all-pairs figure "with negative controls", as predicted "no" | number of (orbit, rung) pairs with at least half of the neighbours regular, by rung |
| Short-horizon orbits (measured in set D only) | nothing deciding; the horizon hypothesis | share of near pairs right, median and half width of x |
| Other linearly stable orbits out of scope | nothing; counted, not measured (`LOGBOOK.md` entry 17, decision U5) | count |
| Undecided verdict | nothing | count |
| Technical failure | nothing; counts towards "uninformative" (section 7) | list of ids |

Deciding statistics use all in-scope orbits of a set. No stratum and no flag removes an orbit from them.

In development the scope condition leaves 117 of the 141 opened orbits, 26 of 48 of R3 (17 short-horizon orbits),
42 of 48 of R4, all 55 Lagrange and all 53 hier114 orbits (`results/112_round3_stats/standins/scope_counts.md`).

## 3. The statistics, exactly

All are computed by `experiments/110_round3_test/r3_analyse.py` from two tables: one row per orbit (identity, scope
flags, strata, one radius per candidate) and one row per (orbit, rung) with the number of neighbours and the number
of regular neighbours. rho_50 is read from the second table by the script and compared with the column of the orbit
table.

### 3.1 (a) Share of near pairs right

Over the in-scope orbits: the number of near pairs for which the rule is right, divided by the number of near
pairs. The near pairs depend on the measured radius only, so every candidate is scored on the same pairs. An
abstention counts as wrong on every near pair of its orbit. An infinite prediction is scored as "yes" at every rung.

**C0.** With rungs r_1 < ... < r_n the cuts are r_1 / 2, the geometric means of consecutive rungs, and 2 r_n. For
each cut c the rule "regular at rho when rho <= c" is scored on the near pairs of the in-scope orbits; C0 is the
cut with the largest share right (the smallest such cut on a tie). It is fitted on the outcomes it is scored on and
so has every advantage. No fixed radius can score above it.

### 3.2 (b) x: median and half width

Over the in-scope orbits with code 0 and a finite positive prediction: median of x; half width
= (84 % point - 16 % point) / 2 (`numpy.percentile`, linear). Reported beside them: the median with censored radii
entered at their coded values, the number of orbits within a factor 2 and off by more than a factor 3, and the
Spearman rank correlation of predicted with measured radius.

A candidate could shorten the list of its x values by abstaining. So a bar on x counts as **not met** when P gives
no finite radius for more than 5 % of the in-scope scored orbits.

### 3.3 (c) Orbit-level yes/no outcome at one reference distance

For the rung nearest the registered reference distance: **measured yes** = share at that rung at least 1/2;
**predicted yes** = linearly stable and reference distance <= predicted radius. Orbits: the in-scope orbits and the
negative controls (predicted "no"). An abstention counts as wrong. Sensitivity = predicted yes among measured yes;
specificity = predicted no among measured no; balanced accuracy = their mean. Also reported: the number of in-scope
orbits right, and the trivial rule "regular exactly when linearly stable".

| Set | Reference distance | Also reported | Status | Development (in-scope orbits measured yes / no; orbits for which P is right) |
|---|---|---|---|---|
| A | 1e-3 | 3e-4, 3e-3 | deciding bar A3 | opened: 74 / 43 |
| D | 0.1 | 0.056, 0.178 | reported | R3: 14 / 12 |
| C2 | 3e-3 | 1e-3, 1e-2 | reported | R4: 20 / 22 |
| L | 3.16e-3 **and** 5.62e-3 | 1.78e-3 | reported at both rungs; no bar | Lagrange: 32 / 23, P right for 44 of 55; at 5.62e-3: 21 / 34, P right for 47 (`rho_geo` without the cap: 50 and 42) |
| H | 0.133 | 0.1, 0.178 | registered reading; no bar | hier114: 26 / 27, P right for 44 of 53 (C1 45, one radius 27) |
| U | the rung nearest the median measured radius | | descriptive: the distance is chosen from the outcomes | none |

For set L one distance is fragile (`results/118_cap_judge/verdict.md`, section 8.2): at 3.16e-3 the radius without
the cap is right more often than P, one rung higher P is ahead. Both rungs are therefore reported side by side and
neither carries a bar. If a registered reference distance is not a rung of the measured ladder, the reading is not
made and the script says so; for set A the bar A3 is then uninformative.

### 3.4 (d) All-pairs balanced accuracy

Over every measured (orbit, rung) pair of the in-scope orbits: positive = share at least 1/2; sensitivity,
specificity, balanced accuracy of the rule. A second version adds the pairs of the negative controls. No bar: most
pairs lie far from any radius and are right for any reasonable rule (`LOGBOOK.md` entry 13).

### 3.5 (e) Paired differences

Share of near pairs right of P minus that of C1, of comparator C2, of C0, of C3 and of every secondary reading, on
the same in-scope orbits. Intervals: 10,000 bootstrap resamples, **95 % percentile interval for every comparison**,
seed sequence [20261231, 1] for orbits resampled and [20261231, 2] for cells resampled (section 4). **C0 is refitted
inside every resample.** Also reported: the differences of abs(median x) and of the half width against C1.

### 3.6 Reported beside these, with no bar

- **Secondary readings** (`LOGBOOK.md` entry 17): PN = min(`rho_geo`, 5.12 x N3); the smaller of both caps;
  `rho_cov` x 0.637 with and without the cap; `rho_self`; a L^b; `rho_geo` and P with the dense cloud of 512
  directions. Each is scored on the same statistics when the orbit table supplies its column, and the report says
  whether it would have met the bars of the primary. No verdict attaches to these.
- **C3, one radius fixed from development data.** The median measured rho_50 (a radius outside the ladder at its
  coded value) of all linearly stable development orbits of the same family; for set U, where no development orbit
  exists, of the hier114 and the Lagrange development orbits together. Values: A 0.001316, D 0.1334, C2 0.002408,
  L 0.003896, H 0.1283, U 0.01506. The pipeline agent computed them
  (`results/110_round3_test/sets/C3_radii.json`) and the pipeline writes them into the column `C3` of the
  predictions; `st01_standins.py` recomputed them from its own tables (`results/112_round3_stats/c3_check.json`,
  equal to 1e-12). The script uses the column and warns if it differs from the number it holds.
- **Shuffled predictions.** The predictions of P are permuted among the in-scope orbits 2,000 times (seed
  [20261231, 3]). Reported: the mean share of near pairs right of the shuffles and the share of shuffles at least as
  good as P. Shuffling keeps the level of the predictions and destroys their assignment to orbits.
- **The cap.** The number of in-scope orbits on which the cap binds, and the paired difference of P against
  comparator C2. Expected: none on A, D and C2; about 3 of 53 on H; about two thirds on L.
- **Strata** (section 3.7).

### 3.7 Strata: computed before any neighbour run, reported beside the deciding statistics

For every level of a stratum the report gives the number of in-scope orbits, the median x of P with a 95 %
interval, the half width, and the share of near pairs right of P, C1, comparator C2 and one radius refitted inside
the stratum. A level with fewer than 3 orbits is listed with its count only. **Expected in advance** (median x of P
on the development orbits of the level; `results/112_round3_stats/strata_expected.json`):

| Set | Stratum | Level | Expected median x of P | Development orbits |
|---|---|---|---|---|
| L | beta | 0.08 to 0.12 | +0.47 (too strict by a factor 3) | 12 |
| L | beta | rest | -0.08 | 43 |
| H | X | 1 to 1.5 | +0.19 (too strict by a factor 1.5) | 9 |
| H | X | 1.5 to 2.5 | -0.12 | 11 |
| H | X | 2.5 to 4 | -0.09 | 15 |
| H | X | 4 to 8 | -0.22 (too generous by a factor 1.7) | 18 |
| H | large displacement | yes / no | -0.22 / +0.12 | 26 / 27 |
| U | X | 3 to 4 | +0.02 | 10 |
| U | X | 4 to 5.5 | -0.25 | 5 |
| U | X | 5.5 to 7 | -0.21 | 12 |
| U | X | 7 to 9 | -0.26 | 1 |
| U | large displacement | yes / no | -0.22 / +0.12 | 26 / 27 |

The rows of set U are **not** numbers of the family hpro114. They are the hier114 development orbits whose X lies
in the band: what is expected **if** the prograde family behaves like the retrograde one at the same X. For the
band 7 to 9 there is one development orbit (X = 7.2).

On the hier114 development set, one radius refitted inside each band of X is right on 0.870, 0.901, 0.925 and
0.919 of the near pairs, against 0.725, 0.901, 0.800 and 0.794 for P
(`results/112_round3_stats/dev_reports/r3_analysis_H_dev_in_scope.md`).

**Qualification for large displacements (sets H and U).** When more than a quarter of the in-scope orbits of the
set are flagged, the verdict sentence of the set is followed by a fixed sentence that gives the number of flagged
orbits and the median x of P with and without them (section 8). The verdict itself is not changed. Reason: where a
draw is not a small displacement, the measured radius describes the sampled cloud, and a misfit there cannot be
assigned to the rule or to the sampler (`results/118_cap_judge/verdict.md`, section 8.3). On the hier114 development
set 26 of 53 orbits are flagged, so the qualification is expected to apply to H and, if U resembles it, to U.

## 4. Intervals and the dependence between orbits

Orbits of one family lie on a grid or in a smooth region of parameters, and neighbours resemble each other. On the
catalogue stand-ins the correlation of x of P between an in-scope orbit and its nearest neighbour in the mass plane
is +0.17 (opened), +0.54 (R3) and +0.50 (R4) (`results/112_round3_stats/dependence.md`). So a bootstrap that treats
orbits as independent gives intervals that are too narrow.

**Registered second interval.** The in-scope orbits are sorted by one coordinate (ties by id) and cut into 4 bands
of equal count; inside a band they are sorted by a second coordinate and cut into 4 cells: 16 cells, defined from
the coordinates alone (`r3_analyse.mass_cells`). Coordinates: m1 and m2 for A, D and C2; beta and e for L; X and
q_in for H and U; the next pair that the orbit table holds otherwise (`REGISTERED[set]["cell_coords"]`). The block
bootstrap draws 16 cells with replacement and takes all orbits of a drawn cell. Both intervals are reported for
every statistic that has one.

**How much wider.** On the catalogue stand-ins the interval with cells is 0.89 to 1.63 times as wide as with orbits
resampled (median 1.18). On the generated development sets: Lagrange 1.23 to 1.47 (median x of P: 1.24; P minus
C0: 1.47); hier114 0.97 to 1.72 (median x of P: 1.72) (`dev_reports/r3_analysis_L_dev_in_scope.md`,
`r3_analysis_H_dev_in_scope.md`). A block bootstrap with 16 blocks is noisy, and it sees only dependence inside a
cell. That all orbits of a set belong to one family is not seen by any resampling inside the set; this is why the
conclusions are kept per family (section 8).

**No deciding bar uses an interval.** Every bar is a threshold on a point value. The intervals describe the
uncertainty; the chance that a bar is met or missed by sampling alone is handled by the simulation (section 5).

## 5. The deciding bars

### 5.1 The twelve bars (for the protocol)

| Bar | Role | Statistic and threshold | Development value | Stand-in |
|---|---|---|---|---|
| A1 | second | share of near pairs right of P minus that of C0 at least +0.10 | +0.179 | opened, 117 in scope |
| A2 | size | abs(median x) of P at most 0.10 | 0.024 | |
| A3 | orbit-level | balanced accuracy of the orbit-level outcome at rho = 1e-3 at least 0.88, the linearly unstable orbits counted as predicted "no" | 0.952 (simulated median for the design of A) | |
| D1 | size | abs(median x) of P at most 0.15 | 0.085 | R3, 26 in scope |
| D2 | second | half width of x of P at most 0.14 | 0.085 | |
| C2-1 | size | abs(median x) of P at most 0.20 | 0.129 | R4, 42 in scope |
| C2-2 | second | share of near pairs right of P minus that of C0 at least +0.03 | +0.131 | |
| L1 | size | abs(median x) of P at most 0.20 | 0.018 (all 55); 0.045 (scoring half) | Lagrange |
| L2 | second | share of near pairs right of P minus that of C0 at least +0.03 | +0.109 (all 55); +0.062 (scoring half) | |
| H1 | size | abs(median x) of P at most 0.25 | 0.118 | hier114, 53 |
| U1 | size | abs(median x) of P at most 0.30 | none | none |
| U2 | second | share of near pairs right of P minus that of C0 at least +0.03, and a spread of the radii of at least 0.5 decades; with a smaller spread the bar cannot be tested and counts as not met | none | none |

"Size" bars (role `level` in the script) ask that the predicted radius has the right size at the median: within a factor 1.26 (A), 1.41 (D),
1.58 (C2, L), 1.78 (H), 2 (U). "Second" bars ask for something that a rule with no knowledge of the single orbit
cannot deliver. Development values: `results/112_round3_stats/reproduce.md`, section 3.

### 5.2 How they were set

A fresh sample is simulated by drawing development orbits with replacement, and every statistic is computed by the
functions of `r3_analyse.py` (`st04_passmarks.py` for A, D, C2; `st05_passmarks_generated.py` for L, H, U; 4,000
samples, 2,000 for the ladder models).

- **A.** 15 + 32 + 96 linearly stable orbits drawn from the opened orbits of margin bands st2, st3, st4, of which
  the in-scope ones count; 16 + 32 + 32 linearly unstable orbits from bands un3, un4, un5; ladder as measured.
- **D.** 96 orbits drawn from the 26 in-scope orbits of R3: stored rungs and shares, and a model of the test ladder.
- **C2.** 96 orbits drawn from the 42 in-scope orbits of R4: stored rungs and shares (nine half-decade rungs from
  1e-5 to 1e-1, which is the decided ladder), and two ladder models.
- **L.** 64 orbits drawn from the 55 Lagrange development orbits, and from the 24 of the scoring half.
- **H.** 64 orbits drawn from the 53 hier114 development orbits.
- **U.** 64 orbits drawn from four stand-ins, none of them the family: (a) hier114, all 53; (b) hier114 with X at
  least 2.5 (33 orbits); (c) hier114 with X from 4 to 8 (18 orbits, every one too generous by a factor of about
  1.7); (d) the 55 Lagrange orbits.

Scored on the same samples: P shuffled among the orbits; C0 in the place of P; C3 in the place of P; C1 and
comparator C2 in the place of P; P multiplied by 10^delta (a wrong level); cells drawn; the two-stage draw.

Rule of placement, kept from the earlier version: (i) the bar is met with probability at least 0.85 in the plain
draw from the pool that is out of sample for every tuned number; (ii) shuffled predictions, C0 and C3 fail at least
one bar of the set, except on H (section 5.4); (iii) the value is a round number, and "P minus C0" carries the same
margin, +0.03, wherever it is used outside set A. The bars of A, D and C2 were placed by the earlier version with
P = `rho_geo`. **The change of primary forces no change there**: PE equals `rho_geo` on every one of the 307
catalogue development orbits (asserted in `st_lib.master`), and the rerun reproduces all 1,238 simulated numbers of
A, D and C2 exactly.

### 5.3 Probability of meeting each bar, for P and for three rules with no knowledge of the single orbit

Where two or three numbers are given for D and C2 they are for the stored ladder and the ladder models. For L:
all 55 / scoring half. Sources: `results/112_round3_stats/passmarks.md` (A, D, C2), `passmarks_v2.md` (L, H).

| Bar | P, plain draw | P, two-stage draw | P shuffled | C0 in the place of P | C3 in the place of P |
|---|---|---|---|---|---|
| A1 | 0.998 | 0.957 | 0.000 | 0.000 | 0.000 |
| A2 | 1.000 | 1.000 | 0.947 | 0.204 | 0.961 |
| A3 | 1.000 | 0.997 | 0.000 | 0.000 | 0.000 |
| **A, all three** | 0.998 | 0.954 | 0.000 | 0.000 | 0.000 |
| D1 | 1.000; 1.000 | 0.997 | 0.999; 0.998 | 0.741; 0.999 | 0.801; 0.820 |
| D2 | 0.997; 0.999 | 0.916 | 0.000; 0.001 | 0.004; 0.015 | 0.004; 0.015 |
| **D, both** | 0.997; 0.999 | 0.914 | 0.000; 0.001 | 0.004; 0.015 | 0.004; 0.013 |
| C2-1 | 1.000; 1.000; 1.000 | 1.000 | 0.996; 0.986; 0.992 | 0.534; 0.559; 0.976 | 0.989; 0.983; 0.987 |
| C2-2 | 0.992; 0.969; 1.000 | 0.911 | 0.011; 0.009; 0.000 | 0.000 | 0.000 |
| **C2, both** | 0.992; 0.969; 1.000 | 0.911 | 0.011; 0.009; 0.000 | 0.000 | 0.000 |
| L1 | 1.000 / 1.000 | 0.999 / 0.996 | 0.984 / 0.982 | 0.346 / 0.295 | 0.966 / 0.783 |
| L2 | 0.996 / 0.865 | 0.955 / 0.706 | 0.000 / 0.000 | 0.000 | 0.000 |
| **L, both** | 0.996 / 0.865 | 0.955 / 0.706 | 0.000 / 0.000 | 0.000 | 0.000 |
| **H1 (the one bar of H)** | 1.000 | 1.000 | **1.000** | **1.000** | **1.000** |
| U1, U2 | section 5.6 | | | | |

Reading the table:

- **Size bars alone mean little.** Shuffling keeps the level, so shuffled predictions meet A2, D1, C2-1, L1, H1 and
  U1 whenever P does; C3 meets them where the development median of the family happens to hold. This is why every
  set except H pairs the size bar with a second bar. What a size bar rejects is a wrong level: P multiplied by
  10^+0.2 meets A2 with probability 0.000, L1 with 0.35 / 0.21 and H1 with 0.009.
- **Second bars.** C0 scores exactly 0 on "P minus C0" and C3 at most 0, by construction: neither can meet A1,
  C2-2, L2 or U2. Shuffled predictions meet them with probability at most 0.011. For D2 see below.
- **C3 is in sample here.** It is the median of the very orbits that are resampled, so its columns are upper
  estimates of what a radius fixed in advance can meet.
- **D2 (precision) stands in the place of a skill bar on D**, as in the earlier version: the radii of
  roadmap_case1 span 0.31 decades in development, nearly every near pair is decided by the level alone, and a bar
  "P minus C0 at least +0.03" would be met with probability 0.78 / 0.34 only.
- **L.** The cap is what set L tests: `rho_geo` without the cap, in the place of P, meets L1 with probability 0.007
  / 0.071 and both bars with 0.005 / 0.009. The lower probabilities of L2 (0.865 plain, 0.706 two-stage) come from
  the scoring half, a pool of 24 orbits; with all 55 they are 0.996 and 0.955, but 24 of those fixed the constant.
- **No bar on P minus C1 and none on P minus comparator C2.** Both differences are reported with both intervals.

### 5.4 Set H: the size of the radius along X, and nothing else

In development one refitted radius is right on as many near pairs as the rule (336 against 327 of 406;
`results/118_cap_judge/table.md`), because the radii of the family span only 0.39 decades. No bar of the form "P
beats one radius" can be met there: "P minus C0 at least +0.03" has probability 0.017, and "above 0" 0.16
(`passmarks_v2.md`). Set H therefore carries:

1. **one deciding bar, H1**: abs(median x) of P at most 0.25;
2. **a registered reading with no bar**: the orbit-level outcome at the reference distance 0.133 (development: P
   right for 44 of 53 orbits, the answer of the majority for 27);
3. **four registered readings with no bar**: the bands of X with the expected values of section 3.7.

**What H1 can and cannot show.** A rule with no knowledge of the single orbit meets H1 with probability 1.000:
shuffled predictions, one refitted radius, and the fixed radius C3 = 0.1283. H1 is therefore not evidence that the
rule tells orbits apart. It is a test that can fail: P more generous by a factor 1.58 (10^+0.2) meets it with
probability 0.009, and by a factor 1.26 with 0.96. A pass says "the computed radii, with no number refitted, have
the right size for this family within a factor 1.78 at the median". The expected trend of the error along X (from
+0.19 at small X to -0.22 at large X) is stated in advance and reported per band.

The report of every set also gives the share of shuffles at least as good as P. On the hier114 development set it
is 0.0005 (mean share of the shuffles 0.667 against 0.805 for P): the assignment of the radii to the orbits
carries information even though one radius does as well. This is a reported reading, not a bar.

### 5.5 Set L

Both bars are of the kind used for set C2. Known in advance: P is too strict for beta from 0.08 to 0.12 (median x
+0.47 on 12 development orbits), and about a fifth of the draws fall there. The deciding statistics use all
in-scope orbits; the band is reported beside them. The orbit-level outcome is reported at two rungs and carries no
bar (section 3.3).

### 5.6 Set U: three outcomes, and three rules that must not be able to pass

**Outcomes, fixed in advance.**

| Outcome | Condition | Words of the conclusion |
|---|---|---|
| **met** | U1 and U2 met | "the rule transfers to a family not seen": the size is right within a factor 2 at the median and the rule is right on more near pairs than the best single radius |
| **level only** | U1 met; U2 not met, or not testable because the radii span fewer than 0.5 decades | "only the size of the radius transferred"; nothing is said about telling orbits apart |
| **not met** | U1 not met, whatever U2 gives | "the rule did not transfer as a radius" |
| **uninformative** | section 7 | no statement |

**Probabilities on the four stand-ins** (64 orbits; `passmarks_v2.md`, section "Set U: summary over the
stand-ins"). Each cell: met / level only / not met.

| In the place of P | (a) hier114, all 53 | (b) hier114, X from 2.5 | (c) hier114, X from 4 to 8 | (d) Lagrange, 55 |
|---|---|---|---|---|
| P, plain draw | 0.005 / 0.995 / 0.000 | 0.000 / 1.000 / 0.000 | 0.000 / 1.000 / 0.000 | 0.995 / 0.005 / 0.000 |
| P, two-stage draw | 0.033 / 0.968 / 0.000 | 0.000 / 1.000 / 0.000 | 0.000 / 1.000 / 0.000 | 0.961 / 0.039 / 0.000 |
| (a) C3, the radius 0.01506 fixed from development data | 0.000 / 0.000 / 1.000 | 0.000 / 0.000 / 1.000 | 0.000 / 0.000 / 1.000 | 0.000 / 0.000 / 1.000 |
| (b) P shuffled among the orbits of the set | 0.000 / 1.000 / 0.000 | 0.000 / 1.000 / 0.000 | 0.000 / 1.000 / 0.000 | 0.000 / 1.000 / 0.000 |
| C0, one radius refitted on the sample | 0.000 / 1.000 / 0.000 | 0.000 / 1.000 / 0.000 | 0.000 / 1.000 / 0.000 | 0.000 / 0.729 / 0.271 |
| (c) P more generous by a further factor 1.58 (10^+0.2) | 0.000 / 0.076 / 0.923 | 0.000 / 0.000 / 1.000 | 0.000 / 0.000 / 1.000 | 0.533 / 0.434 / 0.033 |
| P more generous by a further factor 2 (10^+0.3) | 0.000 / 0.001 / 1.000 | 0.000 / 0.000 / 1.000 | 0.000 / 0.000 / 1.000 | 0.001 / 0.356 / 0.642 |

How the three cases of the task are handled:

- **(a) One radius fixed from development data (C3).** Probability of meeting every U bar: **0.000 on every
  stand-in, and 0 by construction on any family**, because no fixed radius can be right on more near pairs than the
  refitted one. It meets U1 only if the median radius of the family lies within a factor 2 of 0.01506, which holds
  on none of the stand-ins. The sentence of set U states what C3 gave (section 8), so that a "level only" outcome
  can be read against it.
- **(b) Predictions shuffled among the orbits of the set.** Probability of meeting every U bar: **0.000 on every
  stand-in.** Shuffling keeps the level, so shuffled predictions give "level only" whenever P meets U1. This is
  what "level only" means: the radii computed from the orbits of the family have the right size, which a number
  carried over from other families (C3) does not have; that they are assigned to the right orbits is not shown.
- **(c) The known overshoot of `rho_geo` by a factor 1.7.** On the 18 hier114 development orbits with X from 4 to
  8 the median x is -0.22 and every orbit is too generous. With such orbits in the place of U, U1 is met with
  probability 1.000 (0.22 lies inside 0.30) and U2 with 0.000: the outcome is **"level only" with probability
  1.000, and every U bar is met with probability 0.000**. An overshoot larger by a further factor 1.26 gives "not
  met" with probability 0.999. The bar 0.30 was not lowered to turn the known overshoot into a failure, and not
  raised to make room for a larger one: a factor 2 is the tolerance stated for a family not seen, and the sentence
  of set U always gives the median x and the factor (section 8), so that "within a factor 2" cannot be read as
  "unbiased". A bar of 0.20 would be met in case (c) with probability 0.001 / 0.090 (plain / two-stage), a bar of
  0.25 with 0.85 / 0.70.

**Expected in advance.** If hpro114 behaves like hier114 at the same X: "level only", median x between -0.12 and
-0.22. If it behaves like the Lagrange family: "met". The cap constant 1.41 has been seen at work on the Lagrange
family only, so stand-in (d) is the favourable case.

**What the pilot radii of U may and may not be used for.** Experiment 114 measured five linearly stable pilot
orbits of hpro114 (rho_50 from 0.012 to 0.26). These numbers were used for the ladder of U (25 rungs up to 0.562)
and for nothing else. They were not used here: not for a bar, not for C3, not for a reference distance, not for a
stand-in, not for an expected value. After the freeze they may not enter any statistic: the pilot orbits are seen
and are not test orbits. The orbit-level reading of U takes its distance from the test outcomes and is therefore
labelled descriptive.

## 6. Two secondary measurements at 8,000 periods

### 6.1 The horizon hypothesis (set D; secondary; no deciding bar; its verdict enters no set verdict)

The 32 short-horizon orbits of D are measured at 2,000 periods and, with the same neighbours, at 8,000 periods.

**Wording (`LOGBOOK.md` entry 17, decision U5).** "The median x of the short-horizon orbits is closer to the
in-scope median x at 8,000 periods than at 2,000."

**Statistic.** x = log10(rho_50 / P). m_in = median x of the in-scope orbits at 2,000 periods (they are measured at
2,000 periods only). Scored short-horizon orbits: both radii inside the ladder and a finite positive P.
d_2000 = abs(median x of the scored short-horizon orbits at 2,000 - m_in); d_8000 = the same with their x at 8,000.

**Outcome words.** "closer" when d_8000 < d_2000; "not closer" otherwise (a tie is "not closer");
"uninformative" with fewer than 20 scored short-horizon orbits. Reported beside it: d_2000 - d_8000 with a 95 %
interval (short-horizon and in-scope orbits resampled separately, seed [20261231, 4]); the number of orbits whose
radius is smaller, equal or larger at 8,000 periods; the same table for C1 and comparator C2. The sentence always
carries the difference and its interval, so that a difference of a few thousandths is not read as a finding.

**What development data say (the only proxy, one doubling earlier: 1,000 against 2,000 periods).** On the 17
short-horizon orbits of R3 the median x is +0.075 at 1,000 and +0.071 at 2,000 periods, the in-scope median
-0.085: distance 0.160 and 0.157, "closer" by 0.004. Five radii are smaller at 2,000 periods and twelve are
unchanged (`passmarks.md`, section "Horizon hypothesis"). The hypothesis is well posed in this wording, and the
expected change is small.

### 6.2 The second measurement of set U

The 12 earliest in-scope orbits of U in draw order are followed to 8,000 periods with the same neighbours on the
rungs around the fall of their share curve. For each, rho_50 is read on those rungs at 2,000 and at 8,000 periods.
The check is **passed** when at least 8 orbits give both radii inside those rungs and the median of
log10(rho_50 at 8,000 / rho_50 at 2,000) is at most 0.1 decades in size. Otherwise set U is uninformative
(section 7). The measurement, its size and the limit of 0.1 decades are the recommendation of experiment 114
(`experiments/114_unseen_family/README.md`, section 14, item 6). Rehearsal on the hier114 development set (8
orbits, experiment 116): median change -0.025 decades, passed (`reproduce.md`, section 5).

## 7. Rules written in advance (for the protocol)

**A set is uninformative** when any of these holds; its verdict is then "uninformative", never "met", "level only"
or "not met":

| Condition | A | D | C2 | L | H | U |
|---|---|---|---|---|---|---|
| in-scope orbits scored, fewer than | 90 | 64 | 64 | 40 | 40 | 40 |
| planned in-scope orbits | about 138 | 96 | 96 | 64 | 64 | 64 |
| in-scope radii outside the ladder, more than | 1/3 | 1/3 | 1/3 | 1/3 | 1/3 | 1/3 |
| in-scope orbits with a technical failure, more than | 10 % | 10 % | 10 % | 10 % | 10 % | 10 % |
| in-scope orbits with a radius inside the ladder, fewer than | | | | | | 30 |
| in-scope orbits with a share above 0.1 at the top rung (0.562), more than | | | | | | 10 % |
| second measurement at 8,000 periods (section 6.2) not passed, or missing | | | | | | yes |

The last three rows are those of experiment 114 for hpro114
(`experiments/114_unseen_family/README.md`, section 14). Two more of its conditions are taken in another form:

- **Spread of the radii below 0.5 decades.** The set stays informative for the size bar U1. The second bar U2
  cannot be tested and counts as not met, so the best outcome is "level only" (section 5.6).
- **Level shift.** Experiment 114 proposed "uninformative when the median level shift at the rung nearest rho_50
  exceeds 0.1 for more than a quarter of the in-scope orbits" and noted that this is likely to hold with X up to
  9, unless the orbits above the level are reported apart. Entry 17 keeps the region, puts no filter on family
  parameters and lets all in-scope orbits decide. The condition is therefore applied as a **qualification, not as
  a reason to void the set**: the flag "large displacement" is a stratum, and above a quarter of flagged orbits
  the fixed qualifying sentence of section 8 follows the verdict. When the share table carries the median level
  shift per rung, the script also reports the level shift at the rung nearest the measured radius and the share
  above 0.1. `REGISTERED["U"]` can turn this into a hard condition if the coordinator decides so (section 13).

**The orbit-level outcome is uninformative** (set A: bar A3 gets no verdict) when the set is uninformative, when
fewer than 20 in-scope orbits (15 in L, H and U) fall in either measured class at the reference distance, or when
the reference distance is not a rung of the measured ladder.

**Technical failure.** An orbit for which a rung of the ladder has no result, or fewer than 3/4 of the largest
neighbour count of that rung. Such an orbit is left out of every statistic and listed. A neighbour that ends in an
escape, a close approach, a step limit or an unreliable energy is a result (it is "not regular"). A linearly stable
orbit out of scope that the design does not measure is counted and is not a failure.

**Abstentions.** P abstains when the two calculations of K and m differ, when an input is undefined, or when the
cap is undefined; the pipeline marks it (`P_abstains`) and the script then gives P no value whatever the column
holds. An abstention on an in-scope orbit counts as wrong on every near pair of the orbit and in the orbit-level
outcome, and it has no x. If P gives no finite radius for more than 5 % of the in-scope scored orbits, every bar on
x counts as not met. An infinite prediction is scored as "yes" at every rung and counted. Abstentions are counted
and never make a set uninformative: a rule that abstains is a rule that fails.

**Censored radii.** They enter the near pairs with their coded value and have no x. The median of x with coded
values is reported beside the registered median.

**The re-check at another integrator tolerance** (every 8th neighbour) is reported by the pipeline and never
changes a label or a statistic of this note.

**Verdict of a set.** "Met" when the set is informative and every bar of the primary is met; "not met" when it is
informative and at least one is not; set U alone has "level only" (section 5.6); "uninformative" otherwise. Set A
has a second, separate verdict for the orbit-level bar A3. The horizon hypothesis has its own outcome word and
enters nothing.

**Reported apart, always:** the groups of section 2; every stratum; every candidate other than P; the counts
behind every share; the number of orbits on which the cap binds.

## 8. Sentences of the conclusion (for the protocol)

### 8.1 One sentence per set and outcome

The script prints one of these per set; the report uses them unchanged, with the numbers filled in. {n} is the
number of in-scope orbits scored, {N} the horizon in periods, {bars} the bars with their observed values. "The
rule" stands for: 'a neighbour cloud at distance rho is regular over {N} periods exactly when the orbit is linearly
stable and rho <= P', with P = min(rho_geo, 1.41 / E_perp). The exact texts are `r3_analyse.SENTENCES`.

| Set | Outcome | Sentence |
|---|---|---|
| A | met | In-family: on {n} fresh in-scope orbits of the opened family, measured after the freeze, the rule met both registered bars ({bars}). The line fractions of rho_geo (f_1 = f_2 and f_3) were tuned on this family, so this is a statement inside one family. |
| A | not met | In-family: on {n} fresh in-scope orbits of the opened family the rule with P did not meet its registered bars ({bars}). |
| A, orbit-level | met / not met | In-family, orbit-level: at distance 0.001 the rule separated the orbits with at least half of their neighbours regular from the others with a balanced accuracy of {value} (bar 0.88), linearly unstable orbits counted as predicted 'not regular'. / ... did not meet its bar (balanced accuracy {value}, bar 0.88). |
| D | met | Transfer of the numbers to a catalogue family seen in development: on {n} fresh in-scope orbits of roadmap_case1 the radius P, with no number refitted, met both registered bars ({bars}). The bars test the size of the predicted radius (median of x) and its precision (spread of x). The share of near pairs right carries no bar in this set, because in development one radius for every orbit did nearly as well on it. |
| D | not met | ... the radius P, with no number refitted, did not meet its registered bars ({bars}). |
| C2 | met / not met | Transfer of the numbers to a catalogue family seen in development: on {n} fresh in-scope orbits of roadmap_case2 the rule with P, with no number refitted, met both registered bars ({bars}). / ... did not meet its registered bars ({bars}). |
| L | met | Generated family seen in development: on {n} fresh in-scope elliptic Lagrange solutions the rule with P, with no number refitted, met both registered bars ({bars}). The cap constant 1.41 was tuned on 24 development orbits of this family and the form of the cap was chosen with this family in view, so this is not a statement about transfer. |
| L | not met | Generated family seen in development: on {n} fresh in-scope elliptic Lagrange solutions the rule with P, with no number refitted, did not meet its registered bars ({bars}). |
| H | met | Generated family seen in development (retrograde hierarchical; it contains roadmap_case1): on {n} fresh in-scope orbits the predicted radius P had the registered size ({bars}). This set tests the size of the radius along the period ratio X only. In development one radius for every orbit was right as often as the rule, so no statement that the rule tells the orbits of this family apart is made. |
| H | not met | ... the predicted radius P did not have the registered size ({bars}). |
| U | met | Family not seen in development (prograde hierarchical, hpro114): on {n} in-scope orbits the rule with P, unchanged, met both registered bars ({bars}). The size of the predicted radius was right within a factor 2 at the median, and the rule was right on more near pairs than the best single radius fitted to these outcomes. {size} {c3} The prograde and the retrograde family are two branches of one construction, and the retrograde branch was seen in development. |
| U | level only | Family not seen in development (prograde hierarchical, hpro114): on {n} in-scope orbits the predicted radius P, unchanged, had the registered size ({U1}); the second bar was not met ({U2}). The size of the radius transferred within a factor 2 at the median. That the rule tells the orbits of this family apart better than one radius was not shown. {size} {c3} |
| U | not met | Family not seen in development (prograde hierarchical, hpro114): on {n} in-scope orbits the predicted radius P, unchanged, did not have the registered size ({U1}; second bar: {U2}). As a radius the rule did not transfer to this family. {size} {c3} |
| any | uninformative | Set {X} is uninformative ({why}); no statement about {the family} is made. |
| Horizon | closer / not closer / uninformative | Horizon (secondary; no deciding bar): the median x of the {n} short-horizon orbits of set D with both radii inside the ladder was {a} at 2,000 periods and {b} at 8,000 periods; the median x of the in-scope orbits at 2,000 periods was {m}. The distance between the two medians fell from {d1} to {d2} (difference {d}, 95 % interval {ci}), so the median x of the short-horizon orbits is closer to the in-scope median x at 8,000 periods than at 2,000. / ... went from {d1} to {d2} ..., so ... is not closer ... |

{size}: "The median x was {x}: at the median P was too generous (or: too strict) by a factor {f}."
{c3}: "One radius fixed from development data before the freeze (0.015058) gave a median x of {y}."

**Qualification for large displacements** (sets H and U, appended when more than a quarter of the in-scope orbits
are flagged): "Qualification, registered in advance: for {k} of the {n} orbits the predicted radius lies where the
median level shift of a draw exceeds 0.05, so that the neighbours are not small displacements of the orbit; there
the measurement describes the cloud as sampled. On the other {m} orbits the median x of P is {x1}; on the {k} it
is {x2}."

### 8.2 The overall conclusion: one sentence per pattern of outcomes

`r3_analyse.py --conclude` reads the six reports and picks the pattern by a fixed rule (`conclude()`), so that the
wording cannot be chosen after the outcomes are known. Seven verdicts enter: A, A orbit-level, D, C2, L, H, U.

| Pattern | Condition | Sentence |
|---|---|---|
| **all sets** | all seven "met" | On fresh orbits of the five sets drawn from families seen in development (A, D, C2, L and H; the family of D is a slice of the family of H) and of the one set drawn from a family not seen (U), all measured after the freeze, the rule 'a neighbour cloud at distance rho is regular over 2,000 periods exactly when the orbit is linearly stable and rho <= P', with P = min(rho_geo, 1.41 / E_perp), met every registered bar. On every set the bars test that the predicted radius has the right size within a stated factor; on sets A, C2, L and U they also test that the rule is right on more near pairs than the best single radius, on set D that the error of the radius has a small spread, and on set H nothing beyond the size. The statement is limited to in-scope orbits, to label v2, to 2,000 periods and to these six families; the family not seen is a second branch of a construction whose other branch was seen. |
| **seen families only** | A, A orbit-level, D, C2, L, H "met"; U anything else | On fresh orbits of the five sets drawn from families seen in development (A, D, C2, L and H; the family of D is a slice of the family of H), measured after the freeze, the rule [as above] met every registered bar. On the family not seen in development (set U) {the predicted radius had the registered size and the second bar was not met, so that only the size of the radius transferred / the predicted radius did not have the registered size, so that the rule did not transfer as a radius / the set was uninformative, so that nothing is said about transfer}. The numbers of the rule were tuned on two of the seen families and its form was chosen with all of them in view, so the result shows that the fitted rule holds on fresh orbits of those families over 2,000 periods; it does not show that the rule transfers to a family that played no part in building it. |
| **catalogue families only** | A, A orbit-level, D, C2 "met"; L or H not "met" | On fresh orbits of the three catalogue families (sets A, D and C2), measured after the freeze, the rule [as above] met every registered bar. It did not do so on every generated family: {L: ...; H: ...; U: ...}. The rule in its registered form is therefore supported, over 2,000 periods, for the three families of repeating orbits from the catalogue on which it was built, and not beyond them. |
| **none** | no verdict is "met" or "level only", and at least one is "not met" | On none of the six sets did the rule [as above] meet its registered bars ({list}). The rule in its registered form is not supported by this test. |
| **mixed** | anything else | The outcomes differ from set to set and no summary is given: {list}. Each set is described by its own sentence. |
| **incomplete** | a report is missing, or every set is uninformative | No overall conclusion is drawn: {list}. |

The per-set sentences are always printed below the pattern sentence.

### 8.3 What may and may not be said

1. *In-family* rests on set A alone. *Transfer of the numbers to a catalogue family* is stated for D and for C2
   separately.
2. A pass on A, D, C2, L or H is never described as transfer of the form: the form of `rho_geo` was chosen with
   the three catalogue families in view, the cap with the Lagrange family in view, and hier114 was seen before the
   freeze.
3. A pass on H is never described as the rule telling orbits apart.
4. *Transfer to a family not seen* rests on set U alone, and only the outcome "met" is called transfer. "Level
   only" is called by that name. hpro114 is always described as the second branch of a construction whose other
   branch was seen.
5. An uninformative set is named as such and is never counted with the sets that met their bars, nor with those
   that did not.
6. **Not allowed:** a count such as "five of six sets"; a summary word ("mostly", "largely", "partly"); a
   statement for a family that was not measured; a statement beyond the horizon of the measurement (the words are
   "regular over 2,000 periods"); a statement about linearly unstable orbits other than the counts of the negative
   controls; a verdict on the comparison with C1 or comparator C2, which is described with its interval.

## 9. Multiplicity

There are twelve deciding bars: A1, A2, A3, D1, D2, C2-1, C2-2, L1, L2, H1, U1, U2. The horizon hypothesis and the
second measurement of U carry no bar. The sets are measured on different orbits, so in the simulation their
outcomes are independent and the probabilities multiply (`passmarks.md` and `passmarks_v2.md`, sections
"Multiplicity").

| If fresh orbits behave like the development orbits of their family | A (3 bars) | D (2) | C2 (2) | L (2) | H (1) | catalogue sets (7 bars) | seen-family sets (10 bars) |
|---|---|---|---|---|---|---|---|
| plain draw | 0.998 | 0.997 to 0.999 | 0.969 to 1.000 | 0.996 (all 55); 0.865 (scoring half) | 1.000 | 0.963 to 0.997 | 0.960; 0.833 (with the less favourable ladder model of D and C2) |
| two-stage draw | 0.954 | 0.914 | 0.911 | 0.955; 0.706 | 1.000 | 0.795 | **0.759; 0.561** |

With set U (two bars), two-stage draw, all twelve bars met:

| If hpro114 behaves like | with L from all 55 | with L from the scoring half |
|---|---|---|
| hier114, all 53 | 0.025 | 0.018 |
| hier114 with X from 2.5, or from 4 to 8 | 0.000 | 0.000 |
| the Lagrange family | 0.729 | 0.539 |

So if the development effect sizes hold, the chance that at least one of the ten bars of the seen families is
missed is 0.24 to 0.44, and the chance that all twelve are met lies between 0.00 and 0.73, depending on a family
about which nothing is known here. One missed bar among twelve is close to the expected course of events. This is
the reason for the rules of section 8: every set carries its own sentence, the overall sentence is fixed per
pattern, and no count of sets is given. No correction of the bars for multiplicity is made; the probabilities of
section 5.3 for rules with no knowledge of the single orbit are per set.

## 10. Known in advance, with numbers (for section 10 of the protocol)

Every number is a development value; sources in brackets.

1. **The cap has been seen at work on the Lagrange family only.** It binds on 0 of 307 catalogue development
   orbits, on 3 of 53 hier114 orbits (changing no near pair) and on 35 of 55 Lagrange orbits
   (`results/118_cap_judge/table.md`). On A, D and C2 the primary is expected to equal `rho_geo` on every orbit.
2. **Lagrange, beta from 0.08 to 0.12:** P too strict, median x +0.47 on 12 orbits (95 % interval -0.02 to
   +0.55); elsewhere -0.08 on 43 (`dev_reports/r3_analysis_L_dev_in_scope.md`).
3. **hier114 along X:** median x +0.19 for X from 1 to 1.5 (too strict by a factor 1.5), -0.12, -0.09, and -0.22
   for X from 4 to 8 (too generous by a factor 1.7 on every one of 18 orbits). No cap repairs it. This is a stated
   risk for U, whose X runs from 3 to 9: the expected outcome there is "level only" with median x near -0.2.
4. **hier114 is tested for the size of the radius along X, not for ranking:** one refitted radius is right on 336
   of 406 near pairs, P on 327. Set H carries no bar of the form "P beats one refitted radius" (section 5.4).
5. **Weakly linearly unstable orbits:** on the 7 linearly unstable hier114 development orbits the rule is right
   for 152 of 154 (orbit, rung) pairs; two orbits with largest multiplier moduli 1.023 and 1.010 reach a share of
   at least 1/2 at the single rung 0.0422.
6. **Dependence of `rho_geo` on its cloud of 128 directions:** more than 10 % on 12 of 120 development orbits
   (`results/118_cap_judge/verdict.md`, section 6.4); the readings with the dense cloud are reported beside P.
7. **Large displacements:** on 26 of 53 hier114 development orbits the median level shift at the rung nearest P
   exceeds 0.05 (all 18 with X from 4 to 8); there the median x is -0.22, elsewhere +0.12. At large X the measured
   radius lies near 0.2 of the orbit's size, where a draw is not a small displacement.
8. **Set C2:** P is expected to be slightly worse than C1 (share of near pairs right 0.857 against 0.917 on the 42
   in-scope orbits of R4).
9. **Set A, bar A3:** on the full development stand-in the balanced accuracy is 0.879, just under the bar; that
   stand-in holds the margin bands un1 and un2 next to the change of linear stability, which set A does not
   contain. The simulation of the design of A gives 0.952 at the median and 0.925 at the 5 % point.

## 11. Limits of the simulation

- **It resamples the orbits on which P was built.** The line fractions were tuned on the opened family, the form of
  `rho_geo` was chosen with R3 and R4 in view, the cap constant was tuned on 24 Lagrange orbits and the form of the
  cap was chosen with all 55 and with hier114 in view. Every probability is conditional on fresh orbits behaving
  like these, and the bars were placed with the same orbits in view.
- **The pools are small.** D rests on 26 in-scope orbits, C2 on 42, the out-of-sample Lagrange pool on 24.
- **Nothing can be simulated for U itself.** The four stand-ins bracket what is known; the family may behave like
  none of them. The spread of the hier114 radii (0.39 decades) decides the stand-in outcomes "level only"; if the
  radii of hpro114 spread more widely, U2 becomes testable and its outcome is open.
- **The ladder models of D and C2 are idealisations** (one exponent per family).
- **The generated sets are simulated on their stored ladders.** For L the development ladder has 13 rungs for 46
  orbits and 17 or 21 for the others; the test ladder has 17. For U the stand-ins carry the ladders of their own
  families, not the 25 rungs of U.
- **Dependence beyond a cell is not modelled** (section 4), and the generated families are smooth three-parameter
  families, for which the intervals with orbits resampled are 1.2 to 1.7 times too narrow by the cell bootstrap.
- **Label v2, the scope condition and the designs are taken as decided.**

## 12. The script, its tests and its checks

`experiments/110_round3_test/r3_analyse.py` (version 2.0) holds the registered numbers (`REGISTERED`), the
statistics, the bootstrap with fixed seeds, the verdicts, the sentences and the rule of the overall conclusion,
and writes `r3_analysis_<set>.json` and `.md`. It is called as stage 3b of the pipeline
(`r3_analyse.py --config <config> --set <set>`, reading `orbit_table.csv` and `share_curves.csv` of the run
folder), on two table files, or with `--conclude --config <config>` for the overall conclusion. It uses numpy and
pandas only and refuses to run when `RFI_UNSEAL_LOCKBOX` is set. It integrates nothing and reads no catalogue.

- **Against experiment 118.** On the seven development sets and three Lagrange subsets beside them, with every
  orbit of a set counted as in the judge's table: median x, half width, number and share of near pairs right for
  PE, `rho_geo`, `rho_S2`, C0, PN, the smaller of both caps, `rho_cov` x 0.637 and its capped form. 320 numbers,
  largest difference 3.3e-16; mean share over the seven sets 0.820 (PE), 0.814 (PN), 0.805 (`rho_geo`), 0.776
  (`rho_S2`), as in `table.md` (`reproduce.md`, section 1).
- **Against experiment 106.** 93 numbers for `rho_geo`, `rho_S2` and four readings on the opened family, R3 and
  R4: largest difference 0 (`reproduce.md`, section 2).
- **End to end.** Development stand-ins for all six sets were written in the column layout of the pipeline
  (`P`, `PE`, `C3`, `P_abstains`, `stratum_X_band`, `stratum_beta_band`, `X_nominal`, `large_displacement`,
  `which` = final / long) and analysed through the command line; return code 0 six times; the bar statistics equal
  those of the direct call (`end_to_end.md`). The script was also run, with output to a scratch folder, on the
  four rehearsal folders that the pipeline had written at the time (`dev_opened`, `dev_R3`, `dev_R4`, `dev_L` of
  `results/110_round3_test/rehearsal_dev_v2/`): the column PE equals min(rho_geo, 1.41 / E_perp) and the column P
  on every orbit, and the verdict is "uninformative" for these sets of one to five orbits, as it must be.
- **Tests.** 35 tests in `experiments/112_round3_stats/test_r3_analyse.py`: the reader of rho_50 against
  `rfi.neighbourhood.regular_radius` on 441 development curves; hand-made cases for near pairs, censoring,
  abstention, the orbit-level outcome, the uninformative rules, the verdicts of every set, the three outcomes of
  U, its second measurement, top-rung and spread rules, the strata and the qualification, the horizon hypothesis,
  the patterns of the conclusion; the cap rule against `capped` of `experiments/118_cap_judge/final_candidates.py`;
  the seven sets of experiment 118; C3 and the expected stratum values against their files; the refusal of
  rehearsal overrides in the test phase; a source check that nothing of hpro114 is opened.

**What the script takes from the pipeline's orbit table.** Required: `orbit_id`, `verdict`, `in_scope`, `PE` (or
`rho_geo` and `E_perp`), `rho_geo`, `rho_S2`. Used when present: `P` and `primary` (compared with `PE`),
`P_abstains`, `C3`, `E_perp` (the column PE is compared with the formula), the secondary readings `PN`, `PEN`,
`rho_cov_c`, `rho_cov_c_PE`, `rho_self`, `aLb`, `rho_geo_dense`, `P_dense`, the strata `stratum_X_band` (or
`X_band`), `stratum_beta_band` (or `beta_band`), `large_displacement`, the parameters `X_nominal`, `beta`, `m1`,
`m2`, and `rho50_v2_final` with its code. When a band column is missing, the band is formed from `X_nominal` or
`beta` with the registered edges. From the share curves: `which`, `rho`, `n`, `n_regular_v2`, and
`level_shift_median` when present.

**Rehearsals.** A development-phase config may carry `rehearsal_design_overrides` in a set (for example a lower
minimum number of orbits) and other horizons for a second measurement; the report then says so at its head. In the
test phase the key is refused and the horizons must be the registered ones. In a development-phase run every
printed sentence is preceded by a fixed mark that says it comes from a rehearsal on development orbits and is not
a test result, because the registered sentences speak of fresh orbits and of the family of the set. With the draft
config `experiments/110_round3_test/config_round3.json` as it stood on 26 December 2026, the design of each of the
six sets equals the registered one, every registered reference distance is a rung of the set's ladder, and the
rehearsal sets `dev_opened`, `dev_R3`, `dev_R4`, `dev_L`, `dev_H`, `dev_U` map to the designs A, D, C2, L, H, U.

**After the six sets.** The pipeline calls the script once per set. The overall conclusion is a separate call,
`r3_analyse.py --conclude --config <config>`, to be made once all six reports exist.

## 13. Open points for the coordinator

1. **L2.** With +0.03 the bar is met with probability 0.865 (plain) and 0.706 (two-stage) from the scoring half,
   0.996 and 0.955 from all 55. The alternatives "+0.02" (0.911 / 0.744; shuffled 0.000) and "above 0" (0.973 /
   0.834; shuffled 0.001 to 0.008) give more power and the same protection; +0.03 was kept for one margin in all
   sets.
2. **U1 at 0.30.** It lets the known overshoot by a factor 1.7 count as "size met" (section 5.6, case c). A bar
   of 0.25 or 0.20 would turn that case into "not met" with probability 0.15 to 0.30, or 0.91 to 1.00.
3. **Level shift on U** is a qualification, not a voiding condition (section 7). To make it a voiding condition,
   a threshold on the share of flagged orbits has to be chosen without knowledge of U.
4. **H has one bar.** A second reading that P passes in development and shuffles do not ("P against its own
   shuffles", share 0.0005) is reported; it could be made a bar, but C0 and C3 are not shuffles and would not be
   tested by it.
5. **C3.** An earlier draft of this note computed C3 from in-scope orbits with a radius inside the ladder (A 0.00141, D
   0.114, C2 0.00279). The pipeline agent computed it from all linearly stable development orbits with coded
   values (A 0.001316, D 0.1334, C2 0.002408), which is the literal reading of entry 17. The script now holds the
   pipeline's numbers and uses the column `C3`; L, H and U are the same under both readings.
6. **The name C2** stands for a test set and for a comparator. A different name for the comparator in the
   protocol would avoid misreading.
7. **Tests of the script** live in `experiments/112_round3_stats/`. If the round-3 manifest should cover them, add
   `test_r3_analyse.py`, `st_lib.py`, `st02_reproduce.py` and `st06_end_to_end.py`.

**Weakest point of this note.** The bars of L, H and U were placed with the development outcomes of the Lagrange
and hier114 sets in view, on pools of 24 to 55 orbits, and for set U there is no orbit at all: its bars are a
tolerance of a factor 2 and the margin of set C2, and its probabilities are those of stand-in families. The
outcome "level only" is likely, and it is an outcome that shuffled predictions share.

## 14. Files

| File | Content |
|---|---|
| `experiments/110_round3_test/r3_analyse.py` | the analysis script, version 2.0 |
| `experiments/112_round3_stats/README.md` | how to run everything, run times |
| `experiments/112_round3_stats/st_lib.py`, `st01_standins.py` | development stand-in tables, scope flags, check of C3, expected stratum values |
| `experiments/112_round3_stats/st02_reproduce.py` | checks against experiments 118 and 106; development reports of the six stand-ins |
| `experiments/112_round3_stats/st03_dependence.py` | dependence on the mass grid |
| `experiments/112_round3_stats/st04_passmarks.py` | simulation for A, D, C2 |
| `experiments/112_round3_stats/st05_passmarks_generated.py` | simulation for L, H, U; multiplicity |
| `experiments/112_round3_stats/st06_end_to_end.py` | end-to-end run in the pipeline's table format; the conclusion patterns |
| `experiments/112_round3_stats/test_r3_analyse.py` | 35 tests |
| `results/112_round3_stats/passmarks.md`, `.json` | A, D, C2: simulated distributions, bar probabilities, horizon proxy, check against the earlier run |
| `results/112_round3_stats/passmarks_v2.md`, `.json` | L, H, U: the same; summary for U; multiplicity over twelve bars |
| `results/112_round3_stats/passmarks_v1_rho_geo.json` | the output of the earlier run with P = `rho_geo`, kept for the check |
| `results/112_round3_stats/reproduce.md`, `.json` | the judges' numbers reproduced; development values in scope |
| `results/112_round3_stats/end_to_end.md`, `.json`, `e2e/` | the end-to-end run and its run folders |
| `results/112_round3_stats/c3_check.json`, `strata_expected.json` | C3 recomputed; expected values per stratum |
| `results/112_round3_stats/dependence.md`, `.json` | neighbour correlation, interval widths |
| `results/112_round3_stats/standins/` | stand-in tables, `scope_counts.md` |
| `results/112_round3_stats/dev_reports/` | full reports of the script on the stand-ins (development) |

## 15. Changes after the adversarial reviews of 26 December 2026 (development phase)

Written by the repair agent. Nothing here is a test result; no test orbit was touched. The three reviews are `notes/14_round3_redteam_leakage.md`, `notes/14_round3_redteam_statistics.md` and `notes/14_round3_redteam_code.md`; `notes/15_round3_review_response.md` lists every finding with the decision. Where sections 1 to 14 of this note say otherwise, the protocol and `r3_analyse.py` version 2.1 hold.

| Section of this note | What it says | What holds now | Finding |
|---|---|---|---|
| 5 (bars); 5.3 | twelve deciding bars; D has D1 and D2; "C0 and C3 meet D2 with probability 0.004 to 0.015" | thirteen bars: D3 is added (half width of x of P at most 0.80 times the half width of log10 rho_50 of the same orbits; 1 for every single radius). D1 and D2 are unchanged. On the test ladder one radius may meet D1 and D2 (`results/112_round3_stats/passmarks_v3.md`) | statistics-1 |
| 3 (statistics) | the pooled share of near pairs right | also reported: the share with every orbit weighted alike; a power law in X and one radius per band of X for H and U; the comparator NN for A, D and C2 | statistics-2, statistics-8, leakage-3 |
| 7 (rules); 7.x on technical failures | a rung with fewer than 3/4 of the planned neighbours | an orbit with any planned neighbour without a result (32 per rung, from the config) | code-1, statistics-11 |
| 7 (abstentions) | no rule for a prediction that raises an error | counted with the in-scope orbits without a finite P unless the orbit is linearly unstable | statistics-10 |
| 6.1 (horizon hypothesis) | the sentence carries the difference and its interval | it also carries the share of the distance that closed; seed [20261231, 4, c] | statistics-12, code-8 |
| 8 (sentences); 8.3 (patterns) | the sentences as listed; pattern "catalogue families only" when L or H is not "met"; pattern "none" when no verdict is "met" or "level only" | the texts of `r3_analyse.SENTENCES`, `CLAUSES` and `CONCLUSIONS` (protocol Appendix C): every sentence names the horizon, the sentences of A name the missing margin bands, "holds" became "met its registered bars", clauses carry reported numbers. "Catalogue families only" needs L or H "not met" and U not "met"; "none" needs all seven verdicts "not met"; an uninformative set never counts as a miss | statistics-5, statistics-6, leakage-4, leakage-14 |
| 9 (multiplicity) | "the sets are measured on different orbits, so the probabilities multiply"; 0.56 to 0.76 for ten bars | the sets are not independent (D is a slice of H; candidate i of U has the mass ratios of candidate i of H); the product for eleven bars is a guide (`passmarks_v3.md`) | statistics-14 |
| 10 | "about a fifth of the draws of set L" in the band of beta | about a fifth of the in-scope orbits; 4.0 % of the candidates | statistics-13 |
| 12 (the script) | options `--design`, `--boot`, `--out` | refused with a config of phase "test"; the analysis verifies the fixed predictions and the seal | statistics-11, leakage-1 |

Not changed: every other bar and threshold, the conditions under which a set is uninformative (the top-rung condition of U included; its chance of voiding the set is now stated in the protocol, section 10.13), the size bars (they are not decided with coded radii; protocol section 10.16), the strata and their expected values.

## 16. Changes after the last check before the freeze, 26 December 2026 (development phase)

Written by the agent of the last fixes (label "prefreeze-fix"). Nothing here is a test result; no test orbit was touched. The three checks are `notes/16_prefreeze_testpath.md`, `notes/16_prefreeze_repairs.md` and `notes/16_prefreeze_coldread.md`; `notes/17_prefreeze_response.md` lists every finding with what was done. Where sections 1 to 15 of this note say otherwise, the protocol and `r3_analyse.py` version 2.2 hold. No bar, threshold, statistic, seed or number of resamples was changed.

| Section of this note | What it says | What holds now | Finding |
|---|---|---|---|
| 8 (sentences) | "The rule" printed as 'a neighbour cloud at distance rho is regular over {N} periods exactly when ...' | 'at least half of a cloud of neighbours at distance rho is regular over {N} periods exactly when the orbit is linearly stable and rho <= P' | coldread-H6 |
| 8.3 (patterns); section 15, row on patterns | pattern "catalogue families only" when A, A orbit-level, D and set C2 are "met", L or H is "not met" and U is not "met"; its sentence ends "supported ... and not beyond them" | the pattern needs "not met" on each of L, H and U; every other such case is "mixed"; the sentence says "met its registered bars ... on fresh in-scope orbits of the three catalogue families, and on none of the three generated families" | repairs-R1, coldread-H1 |
| 8.3, pattern "all sets" | the sentence as listed | it also names the tuned numbers (the line fractions on the family of set A, the cap constant on the family of set L), the orbit-level bar of set A, and "the sampled regions of these six families" | coldread-H7 |
| 8 (clauses) | the clause on sampling is attached to every "not met" of set L; the clause on comparator NN says "every measured development orbit" | the clause on sampling is attached only where bar L1 was met and bar L2 was not, and says that the figure is no statement about the cause of the miss; the clause on NN names the reference table of the comparator, which does not hold every measured development orbit | coldread-H4, -H5, repairs-R4 |
| 8 (sentences of H and of U) | as listed | the sentences of H give the factor 1.78; the sentence "met" of U says with what in view its region, ladder and voiding conditions were set | coldread-H9, -H10 |
| 5 (bars on "P minus C0": A1, C2-2, L2, U2) | the difference of the two shares against the threshold | the same threshold on one quotient of whole numbers, (near pairs right of P minus near pairs right of C0) / near pairs, so that an exact tie counts as met, as "at least" says; the difference of two rounded shares can fall one rounding step below the bar | coldread-F2 |
| the simulated pass marks of experiment 112 (section 15, rows that cite `passmarks_v3.md`) | `results/112_round3_stats/passmarks_v3.md` | the stored file was made with version 2.1 and is kept; run again with version 2.2 the simulation gives the same figures within 0.001 (A1, two-stage draw: 0.958 for 0.957; the product over the eleven bars: 0.532 to 0.731 for 0.532 to 0.730; `notes/17_support/passmarks_v3_rerun_with_version_2.2.md`) | coldread-F2 |
| 12 (the script) | called directly, the script reads the tables and writes | with a config of phase "test" it stops unless the round-3 manifest holds, for one set and for `--conclude`; `--conclude` also stops unless the reports carry the checksum of the manifest that holds | testpath-TP-3, repairs-R7 |
