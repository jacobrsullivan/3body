# Experiment 083: re-measurement of a subsample of opening 1 with other seeds and a longer horizon, and what the departure bound measures

Written 25 December 2026. Units: G = 1. Family: `liliao_large / nonhier135445` (opening 1).
Results folder: `results/083_opening1_remeasure/`.

**What is confirmatory and what is not.** The verdicts of opening 1 are those of the frozen
analysis (`results/080_lockbox/liliao_large__nonhier135445/analysis/verdicts.json`); nothing
here changes them. Part 1 and the 2,000-period values of part 2 re-measure the frozen quantity
(same label, thresholds, stops, tolerance, horizon) on a subsample: they are checks of the
frozen measurement. Everything at 4,000 and 8,000 periods, and all of part 3, is
**exploratory, post hoc analysis**, done after the verdict table had been seen, and is marked
"exploratory" wherever it appears.

**Wording.** "Regular" means "regular for N periods at distance rho by the indicators of
`rfi.neighbourhood`". "MEGNO-regular" means: reached the horizon, energy error at most 1e-9,
MEGNO below 3.0 (the frozen label `departure_off`). "Departed" is the frozen label for a
MEGNO-regular neighbour whose largest shape excursion up to the horizon exceeds 10 times that of
its first period. "Linearly stable / unstable" are labeller A's verdicts for perturbations in the
plane. Every number below is **computed here** (file named with it) unless tagged [read].

## 0. Results in short

| Question | Result | File |
|---|---|---|
| Part 1. Do 48 new neighbours per orbit and distance (other seeds) give the pipeline's shares? 24 orbits x 4 distances | Primary label: 0 of 96 comparisons differ at p < 0.05 (Fisher exact, uncorrected), no pair of exact 95 % intervals is disjoint, mean absolute difference of shares 0.029, largest 0.167. **Y differs for 0 of 24 orbits** (Y = 1 for 7 in both draws). With the departure bound off: Y differs for 1 of 24 (42 of 48 against 60 of 64, one neighbour short of the 0.9 level) | `part1_tables.md`, `part1_summary.json` |
| Part 2. Does the horizon matter? The pipeline's own 64 neighbours at rho = 1e-4 of 13 orbits, run to 8,000 periods | Prefix check: 832 of 832 runs reproduce the stored values up to 2,000 periods bit for bit. Primary label: 372 of 832 regular at 2,000, 4,000 and 8,000 periods; no neighbour changes label after 2,000; **Y changes for 0 of 13 orbits**. Departure bound off (exploratory beyond 2,000): 586, 576, 565 of 832; 23 neighbours go from regular to chaotic, 2 the other way; Y changes for 1 orbit, a linearly unstable one (60, 50, 40 of 64). The other linearly unstable orbit of stratum un1 keeps Y = 1 with the bound off at 8,000 periods (62 of 64) | `part2_tables.md`, `part2_summary.json` |
| Part 3 (exploratory). What does the departure bound measure around linearly stable orbits? | **Not leaving the orbit, and not the slow angle.** The ratio that the bound tests is reproduced by the linearised flow along the orbit (Floquet solution), in which the motion is bounded: rank correlation 0.9998 at rho = 1e-5 and 0.996 at rho = 1e-4; of 2,611 "departed" labels at rho <= 1e-4, 2,596 are predicted by the linear flow alone; Y with the label decided by the linear prediction equals the pipeline's Y for 140 of 141 orbits. The formula 1 / (2 pi nu_slow) has rank correlation -0.03 to -0.16 with the measured ratio. "Departed" neighbours of linearly stable orbits reach a median excursion of 1.3 % of the orbit's size at rho = 1e-4 (largest 7.2 %) and do not grow between 1,000 and 2,000 periods (nor to 8,000 in part 2) | `part3_tables.md`, `part3_summary.json`, `part3_orbits.csv` |
| Part 3 (exploratory). And around linearly unstable orbits? | There the same test flags neighbours that MEGNO does not: 97 % of the MEGNO-regular neighbours at rho = 1e-4 are "departed", with median ratio 32 to 110 by stratum and median excursion 2.7 % to 11 % of the orbit's size | `part3_tables.md` T6 |

Plain statement asked for by the task: around a linearly stable orbit, at rho up to 3e-4, the
frozen departure bound (10 times the first-period excursion) measures **how elongated the
linearised, bounded motion is in the shape variables relative to where on it the neighbour
starts**. It does not measure leaving. It is not specific to a slow stability angle either:
the coordinator's formula is refuted as a predictor (section 5.2), although its mechanism is
visible in the smallest-margin stratum (section 5.4). Around a linearly unstable orbit the
bound does flag neighbours that have moved an order of magnitude further, which MEGNO at 2,000
periods does not flag. The test cannot tell the two cases apart at the value 10.

## 1. What was run

From the investigation root, with `PYTHONDONTWRITEBYTECODE=1` (no bytecode is written into the
frozen folders). No catalogue is loaded: every orbit comes from the reference state stored in
`prep.jsonl` (`orb`), so `RFI_UNSEAL_LOCKBOX` is never set and no other sealed subset is touched.

```
P=.env/bin/python; E=experiments/083_opening1_remeasure
$P $E/select_orbits.py                                  # selection.json (seed 83083083)
$P $E/run_remeasure.py --check                          # 4 stored neighbours again: all fields equal
nice -n 10 $P $E/run_remeasure.py --part 2 --workers 3  # part2_neighbours.jsonl
nice -n 10 $P $E/departure_linear.py --workers 1        # part3_linear.jsonl
nice -n 10 $P $E/departure_linear_part2.py --workers 1  # part2_linear.jsonl
nice -n 10 $P $E/run_remeasure.py --part 1 --workers 4  # part1_neighbours.jsonl
$P $E/analyse_part1.py ; $P $E/analyse_part2.py ; $P $E/analyse_part3.py
```

All job scripts are resumable (one JSON line per finished job; `rfi.jobs.run`).

| Step | Jobs | Workers | Wall time | CPU time |
|---|---|---|---|---|
| part 2 | 832 runs of 8,000 periods | 3 | 4,711 s | 3.69 h |
| part 1 | 4,608 runs of 2,000 periods (2,354 completed, 2,210 ended by a close approach, 44 by an escape; no failed job) | 1 for the first 980 runs (09:17 to 09:59, while part 2 held 3 workers), then stopped and resumed with 4 for the other 3,628 | about 42 min + 2,827 s | 3.76 h |
| part 3, linear prediction | 141 orbits, 24,931 neighbours | 1 | 1,788 s | 1,550 s |
| part 2, linear prediction | 13 orbits, 832 neighbours | 1 | 294 s | 288 s |
| the three analyses | one process each | 1 | under 1 min each | |

At no time were more than 4 worker processes of this experiment running; the analysis scripts
(one process, under a minute) and a few short development runs were started beside them. The
machine was shared (load average 14 to 22 on 14 cores).

**Seeds.** Selection: numpy `default_rng(83083083)`. New neighbours of part 1: base seed
83000001 (phase, direction and tangent vector of each neighbour are functions of the base seed,
the orbit id, the rung index and k, as in `rfi.neighbourhood._rng`). Part 2: the pipeline's
seeds, 20261224 for k = 0..31 and 20261225 for k = 32..63.

**Frozen settings used unchanged** (`experiments/080_lockbox/config_lockbox.json`, section
`o3`): tolerance 1e-18, double precision, close approach at 0.01 d_min, escape at 10 r_max, step
cap 400, chunk 4 periods, uniform phase, MEGNO 3.0, energy 1e-9, departure bound 10, share level
0.9, labels through `lockbox_lib.label_thresholds` and `rfi.neighbourhood.classify`. Only the
base seed (part 1) and `n_periods`, `horizons` (part 2) differ.

## 2. Selection (`select_orbits.py`, `selection.json`)

One generator seeded with 83083083; strata in the order st1, st2, st3, st4, un1, un2, un3; in
each, `rng.choice(sorted ids of the final stratum in sample.json, size = n, replace = False)`,
draw order kept. Part 2 takes the first 3 (st2, st3, st4) or 2 (un1, un2) of each draw. All 24
have `status = ok` in `prep.jsonl`.

| Stratum | Orbit (m1_m2) | Margin | Stability angles (turns per period) | In part 2 |
|---|---|---|---|---|
| st1 | 0.996_0.984 | +4.160e-05 | 0.1438, 0.4990 |  |
| st1 | 0.987_0.987 | +7.367e-05 | 0.1735, 0.4986 |  |
| st1 | 1.059_1.167 | +9.500e-05 | 0.0016, 0.3960 |  |
| st2 | 0.998_0.998 | +6.157e-04 | 0.1616, 0.4961 | yes |
| st2 | 1.037_1.010 | +9.643e-04 | 0.0049, 0.3874 | yes |
| st2 | 0.999_1.001 | +2.850e-04 | 0.1629, 0.4973 | yes |
| st2 | 1.014_1.018 | +9.805e-04 | 0.1402, 0.4950 |  |
| st3 | 1.022_1.026 | +3.247e-03 | 0.1216, 0.4909 | yes |
| st3 | 1.020_1.024 | +2.845e-03 | 0.1267, 0.4915 | yes |
| st3 | 0.946_0.923 | +1.432e-03 | 0.1368, 0.4940 | yes |
| st3 | 1.045_1.122 | +5.841e-03 | 0.0589, 0.4878 |  |
| st4 | 0.986_1.056 | +8.285e-01 | 0.2631, 0.3326 | yes |
| st4 | 0.973_0.995 | +2.615e-01 | 0.2216, 0.4177 | yes |
| st4 | 0.851_0.751 | +2.379e-01 | 0.0784, 0.2428 | yes |
| st4 | 1.038_1.146 | +7.260e-01 | 0.1413, 0.3599 |  |
| un1 | 0.997_0.999 | -4.829e-05 | 0.1655 | yes |
| un1 | 0.998_1.002 | -3.311e-05 | 0.1667 | yes |
| un1 | 1.000_1.013 | -8.338e-05 | 0.1734 |  |
| un2 | 1.004_1.029 | -3.843e-04 | 0.1755 | yes |
| un2 | 0.988_0.988 | -7.793e-04 | 0.1726 | yes |
| un2 | 0.999_1.004 | -7.168e-04 | 0.1665 |  |
| un3 | 1.017_1.022 | -4.322e-03 | 0.1345 |  |
| un3 | 1.006_1.013 | -8.706e-03 | 0.1578 |  |
| un3 | 1.001_1.014 | -3.409e-03 | 0.1717 |  |

In this family most small margins come from an angle close to 1/2 (a multiplier pair close to
-1), not close to 0. nu_slow below is the distance of the nearest angle to 0 or to 1/2.

## 3. Part 1: 48 new neighbours per orbit and distance (`analyse_part1.py`)

48 neighbours at rho = 1e-5, 1e-4, 1e-3, 1e-2 (rung indices 0, 2, 4, 6 of the frozen ladder; ids
`...|re83|r<j>|k<k>`), 2,000 periods. Compared with the pipeline's neighbours of the same orbit
and rung (64 at rho = 1e-4, 32 elsewhere), read from `neighbours.jsonl`; the pipeline shares
recomputed here equal `orbit_table.csv` of the frozen analysis in 96 of 96 cells. Intervals:
exact (Clopper-Pearson) 95 %. Test: Fisher's exact test, two-sided, per orbit and rung.

Regular neighbours, **primary label**, new draw against pipeline:

| Stratum | Orbit | rho = 1e-5 | rho = 1e-4 | rho = 1e-3 | rho = 1e-2 | Y new / pipeline |
|---|---|---|---|---|---|---|
| st1 | 0.996_0.984 | 15/48 vs 14/32 | 25/48 vs 31/64 | 44/48 vs 31/32 | 8/48 vs 6/32 | 0 / 0 |
| st1 | 0.987_0.987 | 27/48 vs 14/32 | 16/48 vs 24/64 | 0/48 vs 1/32 | 0/48 vs 0/32 | 0 / 0 |
| st1 | 1.059_1.167 | 0/48 vs 1/32 | 0/48 vs 0/64 | 0/48 vs 0/32 | 0/48 vs 0/32 | 0 / 0 |
| st2 | 0.998_0.998 | 48/48 vs 32/32 | 48/48 vs 64/64 | 48/48 vs 32/32 | 20/48 vs 15/32 | 1 / 1 |
| st2 | 1.037_1.010 | 2/48 vs 3/32 | 6/48 vs 4/64 | 1/48 vs 1/32 | 0/48 vs 0/32 | 0 / 0 |
| st2 | 0.999_1.001 | 48/48 vs 32/32 | 48/48 vs 64/64 | 48/48 vs 32/32 | 19/48 vs 16/32 | 1 / 1 |
| st2 | 1.014_1.018 | 45/48 vs 27/32 | 45/48 vs 63/64 | 47/48 vs 32/32 | 5/48 vs 2/32 | 1 / 1 |
| st3 | 1.022_1.026 | 48/48 vs 31/32 | 48/48 vs 63/64 | 48/48 vs 32/32 | 3/48 vs 3/32 | 1 / 1 |
| st3 | 1.020_1.024 | 47/48 vs 31/32 | 47/48 vs 63/64 | 47/48 vs 32/32 | 8/48 vs 4/32 | 1 / 1 |
| st3 | 0.946_0.923 | 27/48 vs 20/32 | 24/48 vs 29/64 | 16/48 vs 10/32 | 0/48 vs 0/32 | 0 / 0 |
| st3 | 1.045_1.122 | 33/48 vs 18/32 | 36/48 vs 43/64 | 11/48 vs 7/32 | 0/48 vs 0/32 | 0 / 0 |
| st4 | 0.986_1.056 | 34/48 vs 27/32 | 1/48 vs 1/64 | 0/48 vs 0/32 | 0/48 vs 0/32 | 0 / 0 |
| st4 | 0.973_0.995 | 48/48 vs 32/32 | 48/48 vs 63/64 | 41/48 vs 28/32 | 2/48 vs 3/32 | 1 / 1 |
| st4 | 0.851_0.751 | 22/48 vs 12/32 | 16/48 vs 20/64 | 2/48 vs 2/32 | 0/48 vs 0/32 | 0 / 0 |
| st4 | 1.038_1.146 | 43/48 vs 32/32 | 48/48 vs 61/64 | 26/48 vs 21/32 | 1/48 vs 0/32 | 1 / 1 |
| un1 | 0.997_0.999 | 0/48 vs 0/32 | 0/48 vs 1/64 | 25/48 vs 18/32 | 16/48 vs 16/32 | 0 / 0 |
| un1 | 0.998_1.002 | 0/48 vs 0/32 | 0/48 vs 0/64 | 1/48 vs 3/32 | 17/48 vs 8/32 | 0 / 0 |
| un1 | 1.000_1.013 | 0/48 vs 0/32 | 0/48 vs 0/64 | 0/48 vs 0/32 | 0/48 vs 0/32 | 0 / 0 |
| un2 | 1.004_1.029 | 0/48 vs 0/32 | 0/48 vs 0/64 | 0/48 vs 0/32 | 0/48 vs 0/32 | 0 / 0 |
| un2 | 0.988_0.988 | 0/48 vs 0/32 | 0/48 vs 0/64 | 0/48 vs 0/32 | 0/48 vs 0/32 | 0 / 0 |
| un2 | 0.999_1.004 | 0/48 vs 0/32 | 0/48 vs 0/64 | 0/48 vs 0/32 | 5/48 vs 1/32 | 0 / 0 |
| un3 | 1.017_1.022 | 0/48 vs 0/32 | 0/48 vs 2/64 | 24/48 vs 20/32 | 6/48 vs 4/32 | 0 / 0 |
| un3 | 1.006_1.013 | 0/48 vs 0/32 | 0/48 vs 0/64 | 0/48 vs 0/32 | 1/48 vs 2/32 | 0 / 0 |
| un3 | 1.001_1.014 | 0/48 vs 0/32 | 0/48 vs 0/64 | 0/48 vs 0/32 | 0/48 vs 0/32 | 0 / 0 |

The exact intervals of every cell, and the same table with the departure bound off, are in
`part1_tables.md`; every row is in `part1_shares.csv`.

| Label | Orbits where Y differs (of 24) | Y = 1, new | Y = 1, pipeline | Comparisons with p < 0.05 (of 96) | Intervals disjoint | Mean difference of shares, new minus pipeline | Mean absolute difference |
|---|---|---|---|---|---|---|---|
| primary | 0 | 7 | 7 | 0 | 0 | -0.0056 | 0.029 |
| with the drift test | 0 | 7 | 7 | 0 | 0 | -0.0053 | 0.028 |
| departure bound 30 | 0 | 10 | 10 | 0 | 0 | -0.0028 | 0.020 |
| departure bound 100 | 1 | 10 | 11 | 0 | 0 | -0.0052 | 0.015 |
| departure bound off | 1 | 12 | 13 | 0 | 0 | -0.0056 | 0.016 |

- **Y differs for 0 of 24 orbits under the primary label.** The one difference under the
  bounds 100 and off is orbit st4 0.851_0.751: 42 of 48 (0.875) against 60 of 64 (0.9375);
  pooled 102 of 112 (0.911), which is above the level.
- Pooled over the 24 orbits, primary label, new against pipeline: 487/1,152 and 326/768 at
  rho = 1e-5; 456/1,152 and 596/1,536 at 1e-4; 429/1,152 and 302/768 at 1e-3; 111/1,152 and
  80/768 at 1e-2.
- The largest difference of shares is 0.167 (un1 0.997_0.999 at rho = 1e-2, 16/48 against
  16/32, p = 0.17). At rho = 1e-4, the distance that defines Y, the largest is 0.078 under the
  primary label (st3 1.045_1.122, 36/48 against 43/64) and 0.0625 with the bound off (st4
  0.851_0.751, 42/48 against 60/64). The smallest p of the 96 primary comparisons is 0.080.
- Three things seen in the pipeline's draw are seen again in the new draw: a linearly stable
  orbit with margin 0.83 whose neighbours at rho = 1e-4 end in close approaches (st4
  0.986_1.056: 1 of 48 regular); orbits whose Y is 0 only through the "departed" label (st1
  0.996_0.984: 25 of 48 primary, 48 of 48 with the bound off; st3 0.946_0.923; st3 1.045_1.122);
  and linearly unstable orbits that have Y = 1 once the bound is off (un1 0.997_0.999: 44 of 48;
  un1 0.998_1.002: 44 of 48).

![part 1](../../results/083_opening1_remeasure/fig_part1_shares.png)

## 4. Part 2: the pipeline's 64 neighbours at rho = 1e-4, run to 8,000 periods (`analyse_part2.py`)

The jobs are built by the frozen functions (`nb.make_jobs` for k = 0..31,
`run_regular_test.extra_jobs` for k = 32..63) and run by `run_regular_test.neighbour_work`, with
`n_periods = 8000` and horizons 1,000, 2,000, 4,000, 8,000. A run is integrated in chunks of 4
periods and its indicators at a horizon are those of the prefix, so the values at 1,000 and 2,000
periods must be those of the pipeline.

**Prefix check.** 832 of 832 runs reproduce bit for bit the stored phase, norm, level residual,
first-period excursion and, at 1,000 and 2,000 periods, alive flag, MEGNO, excursion, drift,
energy error and log-norm of the tangent vector; 4,160 of 4,160 labels at 2,000 periods (five
label variants) equal the pipeline's.

Regular neighbours of 64 by horizon (2,000 is the protocol's horizon; 4,000 and 8,000 are
**exploratory**):

| Stratum | Orbit | Margin | Primary: 1,000 / 2,000 / 4,000 / 8,000 | Y primary | Bound off: 1,000 / 2,000 / 4,000 / 8,000 | Y bound off | Growth of the excursion 2,000 -> 8,000 (median; largest) | Median MEGNO at 2,000 / 8,000 |
|---|---|---|---|---|---|---|---|---|
| st2 | 0.998_0.998 | +6.16e-04 | 64 / 64 / 64 / 64 | 1/1/1/1 | 64 / 64 / 64 / 64 | 1/1/1/1 | 1.001; 1.00 | 0.17 / 0.83 |
| st2 | 1.037_1.010 | +9.64e-04 | 4 / 4 / 4 / 4 | 0/0/0/0 | 23 / 23 / 23 / 23 | 0/0/0/0 | 1.000; 1.00 | 1.36 / 1.76 |
| st2 | 0.999_1.001 | +2.85e-04 | 64 / 64 / 64 / 64 | 1/1/1/1 | 64 / 64 / 64 / 64 | 1/1/1/1 | 1.000; 1.00 | 0.06 / 0.44 |
| st3 | 1.022_1.026 | +3.25e-03 | 63 / 63 / 63 / 63 | 1/1/1/1 | 64 / 64 / 64 / 64 | 1/1/1/1 | 1.001; 1.00 | 1.15 / 1.70 |
| st3 | 1.020_1.024 | +2.85e-03 | 63 / 63 / 63 / 63 | 1/1/1/1 | 64 / 64 / 64 / 64 | 1/1/1/1 | 1.001; 1.00 | 1.22 / 1.73 |
| st3 | 0.946_0.923 | +1.43e-03 | 29 / 29 / 29 / 29 | 0/0/0/0 | 61 / 61 / 61 / 61 | 1/1/1/1 | 1.000; 1.01 | 1.66 / 1.88 |
| st4 | 0.986_1.056 | +8.28e-01 | 1 / 1 / 1 / 1 | 0/0/0/0 | 1 / 1 / 1 / 1 | 0/0/0/0 | 1.000; 1.00 | 0.12 / 0.59 |
| st4 | 0.973_0.995 | +2.61e-01 | 63 / 63 / 63 / 63 | 1/1/1/1 | 63 / 63 / 63 / 63 | 1/1/1/1 | 1.000; 1.00 | 0.01 / 0.13 |
| st4 | 0.851_0.751 | +2.38e-01 | 20 / 20 / 20 / 20 | 0/0/0/0 | 61 / 60 / 59 / 59 | 1/1/1/1 | 1.001; 1.05 | 1.67 / 1.89 |
| un1 | 0.997_0.999 | -4.83e-05 | 1 / 1 / 1 / 1 | 0/0/0/0 | 35 / 62 / 63 / 62 | 0/1/1/1 | 1.001; 1.01 | 0.95 / 1.61 |
| un1 | 0.998_1.002 | -3.31e-05 | 1 / 0 / 0 / 0 | 0/0/0/0 | 23 / 60 / 50 / 40 | 0/1/0/0 | 1.002; 1.02 | 1.64 / 1.93 |
| un2 | 1.004_1.029 | -3.84e-04 | 0 / 0 / 0 / 0 | 0/0/0/0 | 0 / 0 / 0 / 0 | 0/0/0/0 | - | - |
| un2 | 0.988_0.988 | -7.79e-04 | 0 / 0 / 0 / 0 | 0/0/0/0 | 0 / 0 / 0 / 0 | 0/0/0/0 | - | - |

Totals over the 13 orbits (832 neighbours):

| Label | Regular at 1,000 / 2,000 / 4,000 / 8,000 | Orbits with Y = 1 at the four horizons | Orbits whose Y changes 2,000 -> 8,000 | Neighbours regular -> not, 2,000 -> 8,000 | Not -> regular |
|---|---|---|---|---|---|
| primary | 373 / 372 / 372 / 372 | 5 / 5 / 5 / 5 | 0 | 0 | 0 |
| with the drift test | 372 / 372 / 372 / 372 | 5 / 5 / 5 / 5 | 0 | 0 | 0 |
| departure bound 30 | 458 / 455 / 454 / 454 | 6 / 6 / 6 / 6 | 0 | 1 | 0 |
| departure bound 100 | 506 / 520 / 511 / 504 | 7 / 7 / 7 / 7 | 0 | 16 | 0 |
| departure bound off | 523 / 586 / 576 / 565 | 7 / 9 / 8 / 8 | 1 | 23 | 2 |

- **Primary label: the share and Y do not change with the horizon** between 2,000 and 8,000
  periods for any of the 13 orbits; the count of regular neighbours changes by one between
  1,000 and 2,000.
- **Departure bound off** (exploratory beyond 2,000): nothing changes for the 9 linearly stable
  orbits except that st4 0.851_0.751 loses one neighbour to "chaotic" between 1,000 and 2,000
  and one more by 4,000. All the other movement is in stratum un1: orbit 0.998_1.002 goes 60, 50, 40 of 64 (Y from 1 to 0 at 4,000); orbit
  0.997_0.999 stays at 62 of 64 at 8,000 periods, so **with the bound off a linearly unstable
  orbit still has Y = 1 after four times the protocol's horizon**. The 23 neighbours that stop
  being regular all become chaotic by MEGNO. The count at 1,000 periods is lower than at 2,000
  for these two orbits (MEGNO above 3 at 1,000 and below 3 later), which is why the row is not
  monotone.
- The largest excursion does not grow after 2,000 periods: median growth factor 1.000 to 1.002
  per orbit, largest single value 1.05. The two un1 orbits have a median largest excursion of
  0.092 and 0.152 of the orbit's size at 8,000 periods, against 0.0013 to 0.022 for the nine
  linearly stable orbits (`part2_summary.json`, `excursion_median_8000`).
- Exploratory, linear prediction to 8,000 periods (`departure_linear_part2.py`): among the
  MEGNO-regular neighbours of the 9 linearly stable orbits the measured "departed" labels are
  those of the linearised flow at every horizon (for example st4 0.851_0.751: 40 measured, 40
  linear, 40 both, of 60 at 2,000; st3 0.946_0.923: 32, 34, 32 of 61), with the measured ratio
  within a median factor 10^0.002 to 10^0.016 of the prediction at 8,000 periods. For the two un1
  orbits the linear flow grows exponentially and overshoots the measured ratio by a median
  factor of about 10^19 to 10^23; the measured ratio (median 78 and 160 at 2,000 periods) is set
  by the nonlinear motion.

![part 2](../../results/083_opening1_remeasure/fig_part2_horizon.png)

## 5. Part 3 (EXPLORATORY, post hoc): what the departure bound measures

Everything in this section was computed after the verdict table of opening 1 had been seen. It
describes the frozen label; it does not replace it and it changes no verdict.

### 5.1 Method (`departure_linear.py`, `analyse_part3.py`)

Data: the 45,120 stored neighbours of the 141 linearly stable sampled orbits (all nine rungs).
24,931 were alive at 2,000 periods; 24,378 of them are MEGNO-regular. For each, R = largest
excursion up to 2,000 periods / excursion of the first period (`nb.amplification`; for a run
that reaches 2,000 periods the numerator is the stored `excursion_end`). R > 10 is "departed".

Linear prediction of R for every one of those neighbours:

1. The neighbour is drawn again with the frozen sampler (same seed stream; the phase equals the
   stored one for all 24,931). Its base point x_b and displacement d_0 are kept.
2. The variational equations are integrated from x_b over one period (`rfi.dynamics.integrator`
   with first-order variations, tolerance 1e-18), giving the flow Jacobian Phi_j at 16 times per
   period (the tool samples the excursion 16 times per period).
3. With B the basis of the reduced normal space at x_b (`nb.normal_basis`, orthonormal in the
   O3 norm, metric G), the reduced monodromy matrix is M_red = B^T G Phi_16 B (4 x 4). Dropping
   the components along the flow and the rotation is exact for the excursion to first order.
4. The linear displacement at period n, sample j is Phi_j B M_red^n (B^T G d_0). It is added to
   the reference state and scored with the tool's own observable (`nb.shape_excursion` against
   `nb.reference_shape_curve`). R_lin = largest predicted excursion over 2,000 periods /
   predicted first-period excursion.

Nothing nonlinear enters R_lin, and the eigenvalues of M_red lie on the unit circle for these
orbits, so the predicted motion is bounded. A neighbour with R_lin > 10 gets the label
"departed" while moving on the linear solution.

Per orbit, from phase 0: the largest singular value of M_red^n for n up to 2,000, and of the
reduced transition matrix B(tau)^T G Phi(tau) B(0) M_red^n over n up to 2,000 and 64 values of
tau (the largest growth of the O3 norm that the linear flow allows).

Checks: the eigen-angles of M_red equal labeller A's `angles_turns` to 6.4e-8 turns for all 141
orbits, its eigenvalues have modulus 1 to 1.3e-8 and its determinant is 1 to 6.6e-9; the predicted first-period excursion equals the measured one to a median factor
10^0.0000 (rho = 1e-5) to 10^0.0004 (rho = 1e-4); Y and the share at rho = 1e-4 recomputed here
equal `orbit_table.csv` of the frozen analysis for 141 of 141 orbits.

### 5.2 The measured ratio against the two predictions

MEGNO-regular neighbours at 2,000 periods, by rung (`part3_tables.md` T1):

| rho | Neighbours | Median R | Share with R > 10 | Spearman(R, R_lin) | Median abs log10(R / R_lin) | Share with R within 10 % of R_lin | Departed: measured / linear / both | Measured only | Linear only | R > 2 R_lin | Spearman(R, 1 / (2 pi nu_slow)) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1e-5 | 4,337 | 3.82 | 0.182 | 0.9998 | 0.0005 | 0.983 | 789 / 789 / 788 | 1 | 1 | 0 | -0.03 |
| 3e-5 | 4,166 | 3.90 | 0.165 | 0.9996 | 0.0014 | 0.970 | 688 / 699 / 686 | 2 | 13 | 1 | -0.12 |
| 1e-4 | 7,972 | 3.70 | 0.142 | 0.996 | 0.0047 | 0.924 | 1,134 / 1,222 / 1,122 | 12 | 100 | 0 | -0.16 |
| 3e-4 | 3,533 | 3.37 | 0.073 | 0.984 | 0.013 | 0.810 | 258 / 352 / 255 | 3 | 97 | 0 | -0.15 |
| 1e-3 | 2,583 | 2.85 | 0.020 | 0.915 | 0.039 | 0.523 | 51 / 226 / 49 | 2 | 177 | 0 | -0.10 |
| 3e-3 | 1,440 | 2.31 | 0.003 | 0.808 | 0.101 | 0.256 | 5 / 162 / 2 | 3 | 160 | 2 | -0.06 |
| 1e-2 | 330 | 1.91 | 0.003 | 0.735 | 0.175 | 0.130 | 1 / 45 / 1 | 0 | 44 | 0 | -0.09 |

- At rho <= 1e-4 the measured ratio **is** the linear ratio: 2,596 of the 2,611 "departed"
  labels are predicted by the linearised flow. The 15 that are not are borderline (measured R
  10.0 to 12.9 against a prediction of 8.6 to 10.0) except one neighbour at rho = 3e-5 with
  R = 18.0 against 8.0. No MEGNO-regular neighbour at rho = 1e-4 exceeds twice its linear
  prediction.
- Where the two differ, the linear flow predicts **more** "departed" labels than are measured
  (100 at rho = 1e-4, 177 at 1e-3): at larger distance the real motion swings out less than the
  linear one. The share of "departed" among MEGNO-regular neighbours falls with the distance
  (0.18 at 1e-5, 0.02 at 1e-3). On the same 128 orbits it is 0.157, 0.160, 0.142 at the three
  smallest rungs, and the per-orbit shares at 1e-5 and 1e-4 have rank correlation 0.94 (T5). A
  label that measured leaving would not be independent of the starting distance in this way.
- **The slow-angle formula does not predict the ratio.** Per neighbour the rank correlation of
  R with 1 / (2 pi nu_slow) is -0.03 to -0.16. Per orbit at rho = 1e-4 (128 orbits with at least
  16 MEGNO-regular neighbours, T2): the share of "departed" has rank correlation +0.16 with
  nu_slow (the hypothesis needs a negative one), +0.11 with the margin, 0.995 with the share
  predicted by the linear flow, and the orbit's median R has -0.21 with 1 / (2 pi nu_slow) and
  0.998 with its median R_lin. The mean absolute difference between measured and predicted
  share is 0.014 (largest 0.23).
- The one MEGNO-regular neighbour at rho = 0.1 has R = 5,580 and an excursion of 3,730 orbit
  sizes: a neighbour that has left, which the bound is there to catch.

The hypothesis in its two-sided form (cut nu_slow = 1 / (20 pi) = 0.0159, T2b):

| Group | Orbits | MEGNO-regular neighbours at rho = 1e-4 | Departed | Pooled share | Orbits with no departed neighbour | Orbits with share above 0.1 | Median 1 / (2 pi nu_slow) | Median of the orbits' median R |
|---|---|---|---|---|---|---|---|---|
| nu_slow below the cut | 66 | 4,068 | 477 | 0.117 | 33 | 22 | 32 | 3.5 |
| nu_slow above the cut | 62 | 3,841 | 648 | 0.169 | 22 | 26 | 1.55 | 4.3 |

Half of the orbits with a slow angle have no "departed" neighbour at all, and the orbits
without a slow angle have the larger share.

![ratio](../../results/083_opening1_remeasure/fig_part3_ratio_vs_predictions.png)

![per orbit](../../results/083_opening1_remeasure/fig_part3_share_departed_per_orbit.png)

### 5.3 What this does to Y (rho = 1e-4, all 141 linearly stable sampled orbits, T2c)

| Stratum | Orbits | MEGNO-regular neighbours | Departed (measured) | Share | Departed (linear prediction) | Y = 1, primary | Y = 1, bound off | Y = 0 only through "departed" | Y = 1 when "departed" is decided by the linear prediction | Orbits where that Y equals the primary Y |
|---|---|---|---|---|---|---|---|---|---|---|
| st1 | 13 | 379 | 113 | 0.298 | 143 | 2 | 5 | 3 | 2 | 13 of 13 |
| st2 | 32 | 1,698 | 173 | 0.102 | 190 | 19 | 24 | 5 | 19 | 32 of 32 |
| st3 | 32 | 2,041 | 200 | 0.098 | 215 | 23 | 32 | 9 | 23 | 32 of 32 |
| st4 | 64 | 3,854 | 648 | 0.168 | 674 | 34 | 54 | 20 | 35 | 63 of 64 |

The counts 34 of 64 (primary) and 54 of 64 (bound off) in st4 are the pipeline's [read:
`tables.md`, logbook entry 7] and are reproduced here from `neighbours.jsonl`. Of the 30 orbits
of the top stratum with Y = 0, 20 have Y = 0 only through the "departed" label, and that label
is reproduced by the linearised flow (Y from the linear prediction equals the primary Y for 63
of the 64 orbits). The other 10 have Y = 0 with the bound off as well (close approaches, escapes
or MEGNO above 3 among their neighbours); they are not examined here.

### 5.4 Is it the slow mode? The linear growth itself (T3)

| Stratum | Orbits | Median 1 / (2 pi nu_slow) | Median of max sigma(M_red^n), n <= 2,000 | Median condition number of the eigenvectors of M_red | Median max sigma within the first period | Median max sigma over 2,000 periods |
|---|---|---|---|---|---|---|
| st1 | 13 | 148 | 105 | 109 | 16.3 | 299 |
| st2 | 32 | 41.7 | 19.0 | 20.8 | 16.0 | 52.1 |
| st3 | 32 | 16.7 | 9.45 | 9.46 | 15.8 | 39.4 |
| st4 | 64 | 1.51 | 19.5 | 20.4 | 17.0 | 83.6 |

- Among the 77 orbits with nu_slow below the cut, the largest O3-norm growth of M_red^n has rank
  correlation 0.47 with 1 / (2 pi nu_slow) and a median of 0.62 / (2 pi nu_slow): the swing that
  the hypothesis describes exists in the linear flow of the slow-angle orbits.
- Over all 141 orbits that growth has rank correlation 0.01 with 1 / (2 pi nu_slow) and 0.999
  with the condition number of the eigenvectors of M_red. Among the 64 orbits above the cut the
  growth is a median 12.6 times the formula: their reduced monodromy matrices are far from
  normal in the O3 norm for reasons that have nothing to do with a slow angle.
- The flow inside one period already stretches the O3 norm by a median factor of about 16 in
  every stratum. The label divides by the first-period excursion, so what counts is the growth
  over 2,000 periods relative to the first period: about 18 in st1, 3.3 in st2, 2.5 in st3 and
  4.9 in st4 (ratios of the medians in the last two columns). This is the order of the measured shares of
  "departed" (0.30, 0.10, 0.10, 0.17).
- Per orbit, the share of "departed" has rank correlation 0.83 with the largest singular value
  over 2,000 periods, 0.78 with its ratio to the first-period value, 0.69 with the condition
  number of the eigenvectors, -0.50 with d_min / ell, and -0.04 with the difference of the two
  angles (T2).
- The second clause of the hypothesis ("directions where the first-period excursion is
  untypically small") is supported: in the 47 orbits with at least 5 departed and 5
  regular-and-near neighbours at rho = 1e-4, the departed ones have a first-period excursion
  0.53 times that of the others (median over orbits) and an excursion at 2,000 periods 1.54
  times theirs. Numerator and denominator both contribute; the denominator slightly more.

So: the first clause of the hypothesis (slow angle below about 0.016 implies "departed") is
**refuted** as stated; the mechanism it names is present in the smallest-margin stratum; the
second clause is supported; and the general statement that fits all strata is that the bound
tests the linear swing relative to the first period.

### 5.5 Do the "departed" neighbours end far from the orbit? (T4, T6)

Excursions are distances in (r12, r13, r23) / ell, that is, fractions of the orbit's size ell.

| rho | Label | Neighbours | Median excursion | 90 % | Largest | Median excursion / rho | Median excursion / (d_min / ell) | Median growth 1,000 -> 2,000 | Share above 0.1 |
|---|---|---|---|---|---|---|---|---|---|
| 1e-5 | departed | 789 | 0.0020 | 0.0062 | 0.038 | 198 | 0.035 | 1.000 | 0 |
| 1e-5 | regular and near | 3,548 | 0.00037 | 0.0011 | 0.022 | 37 | 0.005 | 1.000 | 0 |
| 1e-4 | departed | 1,134 | 0.0131 | 0.0315 | 0.072 | 131 | 0.24 | 1.000 | 0 |
| 1e-4 | regular and near | 6,838 | 0.0036 | 0.0104 | 0.078 | 36 | 0.050 | 1.000 | 0 |
| 1e-3 | departed | 51 | 0.044 | 0.072 | 0.088 | 44 | 0.93 | 1.000 | 0 |
| 1e-3 | regular and near | 2,532 | 0.029 | 0.059 | 0.124 | 29 | 0.37 | 1.000 | 0.005 |

Around linearly stable orbits the "departed" neighbours at rho = 1e-4 stay close in absolute
terms: median 1.3 % of the orbit's size, none above 7.2 %, about 3.6 times the excursion of the
neighbours labelled regular and near, and no growth between 1,000 and 2,000 periods (the largest
"regular and near" excursion, 0.078, is above the largest "departed" one). The excursion scales
with rho at the small rungs: median excursion / rho at 1e-5, 3e-5, 1e-4 is 37, 36, 36 for the
neighbours labelled regular and near and 198, 164, 131 for the departed ones.

The same label on the linearly unstable sampled orbits (no linear prediction was made for them):

| Stratum | MEGNO-regular neighbours at rho = 1e-4 | Departed | Share | Median R | 90 % of R | Median excursion of the departed | Largest |
|---|---|---|---|---|---|---|---|
| st1 | 379 | 113 | 0.298 | 5.9 | 18.2 | 0.011 | 0.032 |
| st2 | 1,698 | 173 | 0.102 | 3.2 | 10.2 | 0.011 | 0.037 |
| st3 | 2,041 | 200 | 0.098 | 3.2 | 9.9 | 0.013 | 0.046 |
| st4 | 3,854 | 648 | 0.168 | 4.2 | 13.4 | 0.015 | 0.072 |
| un1 | 304 | 289 | 0.951 | 84.7 | 253 | 0.094 | 0.156 |
| un2 | 1,143 | 1,110 | 0.971 | 57.4 | 175 | 0.054 | 0.176 |
| un3 | 340 | 336 | 0.988 | 110 | 253 | 0.108 | 0.162 |
| un4 | 61 | 61 | 1.000 | 31.8 | 49.1 | 0.027 | 0.043 |
| un5 | 29 | 29 | 1.000 | 42.2 | 73.8 | 0.035 | 0.044 |

Share of MEGNO-regular neighbours at rho = 1e-4 with R above 10 / 30 / 100: 0.142 / 0.011 /
0.0001 around linearly stable orbits (7,972 neighbours) and 0.972 / 0.781 / 0.342 around
linearly unstable ones (1,877 neighbours). The pipeline's pre-registered sensitivity rows [read:
`analysis/tables.md`] give the consequence for Y: orbits with Y = 1 among the 141 linearly
stable and the 276 linearly unstable sampled orbits are 78 and 0 at the bound 10, 113 and 1 at
30, 115 and 9 at 100, 115 and 27 with the bound off; H-regular is "not met" in every one of
these rows.

![linearly stable and linearly unstable orbits](../../results/083_opening1_remeasure/fig_part3_stable_vs_unstable.png)

![excursion](../../results/083_opening1_remeasure/fig_part3_absolute_excursion.png)

## 6. Limits

- **Sample sizes.** Part 1 has 24 orbits and part 2 has 13; "0 of 24" and "0 of 13" are
  statements about those orbits. With 3 or 4 orbits per stratum no rate per stratum can be
  given. The exact one-sided 95 % upper bound of a rate of which 0 of 24 were seen is 0.117.
- **Part 1 tests the draw, not the code.** Same reference states, same sampler, integrator,
  indicators and machine. It says how much the shares move with other seeds. Fisher's test is
  conservative for small counts and many cells are 0 against 0, so "0 of 96 below 0.05" is
  weaker evidence than the count suggests. Y is read on 48 neighbours here and on 64 in the
  pipeline, so the level 0.9 falls at 44 of 48 against 58 of 64.
- **Part 2** extends the horizon by a factor 4 in double precision; it says nothing about longer
  times. The two un2 orbits contribute nothing (all 64 neighbours end in a close approach before
  1,000 periods).
- **Part 3 is exploratory and post hoc.** It was designed after the verdict table was seen, to
  test a hypothesis formed from that table. The linear prediction shares the sampler, the basis
  of the normal space, the reference curve and the excursion function with the tool it explains;
  only the dynamics differ (linearised against full). It was made for the linearly stable
  orbits only. The per-orbit singular values are from phase 0; other phases were not scanned.
  Neighbours of one orbit are not independent, and orbits of one family are not independent, so
  the p values of the rank correlations are indications.
- "MEGNO-regular" is a finite-time statement at 2,000 periods and distance rho. Nothing here
  says that the linearly stable orbits' neighbours stay near for longer than was integrated.
- **No verdict changes.** H-regular stays "not met". A different departure rule would be a new
  label and would need an amendment written before fresh data are measured. Section 5.5 shows
  what the pre-registered rows at 30, 100 and off already report; it does not select one.
- The 10 orbits of the top stratum with Y = 0 even with the bound off are outside this task.

## 7. State of the frozen files

No file of `FREEZE_MANIFEST.txt`, of the run folder, `LOGBOOK.md` or `CHARTER.md` was written by
this experiment, and git was not touched. `shasum -c experiments/080_lockbox/FREEZE_MANIFEST.txt`
at the end of the work: 35 files match; `PROTOCOL.md` does not, because the coordinator appended
the amendments to it at 09:34 to 09:44 on 25 December (logbook entry 8; the frozen text is kept in
`results/080_lockbox/PROTOCOL_as_frozen_v1.0.md`). The run folder gained `analysis/` at 09:33
(the coordinator's final analysis); its `orbit_table.csv` is byte-identical to the one in
`analysis_before_postfreeze/` that the checks here read. `postfreeze/` was not opened.

## 8. Files

Scripts (`experiments/083_opening1_remeasure/`):

| File | Content |
|---|---|
| `remeasure_lib.py` | paths, selection rule, readers of the stage files, exact binomial interval |
| `select_orbits.py` | the 24 and 13 orbits |
| `run_remeasure.py` | the neighbour runs of parts 1 and 2; `--check` |
| `departure_linear.py`, `departure_linear_part2.py` | linear prediction of the departure ratio (exploratory) |
| `analyse_part1.py`, `analyse_part2.py`, `analyse_part3.py` | tables, summaries, figures |
| `plot_style.py` | figure style |

Outputs (`results/083_opening1_remeasure/`):

| File | Content |
|---|---|
| `selection.json` | seed, rule, the orbits with stratum, margin, angles |
| `part1_neighbours.jsonl` | 4,608 new runs (same fields as the pipeline's `neighbours.jsonl`) |
| `part1_summary.json`, `part1_tables.md`, `part1_shares.csv`, `fig_part1_shares.png` | part 1 |
| `part2_neighbours.jsonl` | 832 runs of 8,000 periods with horizons 1,000, 2,000, 4,000, 8,000 |
| `part2_linear.jsonl` | linear prediction of the excursion at the four horizons (exploratory) |
| `part2_summary.json`, `part2_tables.md`, `part2_orbits.csv`, `fig_part2_horizon.png` | part 2 |
| `part3_linear.jsonl` | per orbit: reduced monodromy summary; per neighbour: predicted excursions (exploratory) |
| `part3_summary.json`, `part3_tables.md`, `part3_orbits.csv`, `fig_part3_*.png` (four figures) | part 3 (exploratory) |
| `run_log.jsonl`, `part*_console*.log` | job reports and console output |
