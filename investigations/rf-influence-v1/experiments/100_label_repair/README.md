# Experiment 100: repair of the "near" part of the outcome label (DEVELOPMENT, exploratory)

Written 25 December 2026. Units: G = 1. Iteration round 3 of 4. Results folder:
`results/100_label_repair/`. All paths are relative to the campaign folder
`investigations/rf-influence-v1`.

**Status of everything in this folder: development-phase, exploratory.** Nothing here is a
result of a frozen test and nothing here changes a verdict of opening 1. Every definition and
every constant below was chosen after the data it is scored on had been seen. The numbers say how
candidate labels behave on orbits that are already measured; they are design input for a protocol
that still has to be frozen.

**What was read.** Stage files of finished runs, read-only: `prep.jsonl`, `neighbours.jsonl`,
`config_used.json`, `sample.json` / `set.json` of
`results/080_lockbox/liliao_large__nonhier135445/` (the 417 sampled orbits of the opened family
and no other orbit of it), `results/090_replication/{R2,R2b,R3,R4}/`,
`results/070_regular_pilot/liliao_large__roadmap_case{1,2}/`; the 8,000-period runs
`results/083_opening1_remeasure/part2_neighbours.jsonl` and
`results/071_regular_pilot_verify/long_neighbours.jsonl`, `long_y1_neighbours.jsonl`; and
`results/083_opening1_remeasure/part3_linear.jsonl` for a cross-check. No catalogue was loaded,
`rfi.catalog` was not imported, `RFI_UNSEAL_LOCKBOX` was never set (`lr_lib.py` refuses to run if
it is), no file under `data/*/sealed/` was opened, and nothing was computed for an orbit of the
opened family outside its sample. Frozen code (`src/rfi`) was imported and not changed.

Wording: "linearly stable" and "linearly unstable" are labeller A's verdicts for displacements in
the plane. "Regular" always means "regular for N periods at the stated distance".

## 1. Result in brief

- The recommended condition is a **linear bound** (candidate `c`): a neighbour is "near" when its
  stored excursion over the horizon is at most 3 times the excursion that the same measurement
  gives when the same initial displacement is moved by the linearised flow, over the horizon for
  a linearly stable orbit and over the time in which the orbit's largest multiplier grows a
  displacement by a factor 3 otherwise. Exact definition: section 6. Code:
  `experiments/100_label_repair/label_v2.py`, tests `test_label_v2.py` (24 pass).
- On the 141 linearly stable sampled orbits of the opened family it gives the same Y and the same
  per-rung outcome Z as the pre-registered variant "departure bound off" (Y = 1 for 115; 0 of 141
  orbits and 0 of 1,269 rungs differ), so all 20 orbits that failed only through the frozen bound
  are labelled Y = 1. Of the 24,378 regular neighbours of these orbits it calls 1 "not near"
  (`results/100_label_repair/tables.md`, T1, T3, T7).
- On the 276 linearly unstable sampled orbits it gives Y = 1 for 2 (bound off: 27; frozen
  label: 0). Of the 27 linearly unstable orbits with regular neighbours, 25 are labelled Y = 0 (T4).
- A purely empirical alternative, **proportionality** (candidate `b`), gives 0 of 276 and the same
  Y on the 141, but it fails on the replication sets R2 and R2b (Y = 1 for 11 of 101 orbits of R2b
  against 51 with the bound off), because the stored excursion of those long orbits has a
  resolution floor (section 5.7).
- The drift test (candidate `d`) does not do the job: 25 of the 27 keep Y = 1, and its labels
  change with the horizon (250 of 1,408 labels change between 2,000 and 8,000 periods: 22 lost,
  228 gained; T5).
- What the recommended label still gets wrong is in section 7. Its weakest point: close to the
  change from linearly stable to linearly unstable, "leaving" has no sharp meaning, and there the
  label depends on its two constants.

## 2. Terms

- **Neighbour, rho, rung.** A motion started at distance rho from the orbit in the scale-free norm
  of `rfi.neighbourhood`; the rungs are the distances of the ladder (1e-5 to 1e-1 in half
  decades; the pilot: 1e-4 to 1e-2).
- **Horizon N.** Number of periods after which the indicators are read. Each set stores two:
  N/2 and N (N = 2,000; R2 and R2b: N between 100 and 1,000, `results/100_label_repair/orbits.json`).
- **Excursion.** Stored per neighbour and horizon: the largest distance, over the samples of the
  run up to the horizon (16 per period), of the shape (r12, r13, r23) / ell from a polyline of
  4,096 points of the reference orbit's shape curve (`rfi.neighbourhood.shape_excursion`).
- **Regular.** Reached the horizon, relative energy error at most 1e-9, MEGNO finite and at most
  3.0. This is the frozen label with the departure bound and the drift test off.
- **Near.** The condition this experiment is about. "Regular and near" is the outcome label.
- **Y.** 1 when the share of regular-and-near neighbours at rho = 1e-4 is at least 0.9, else 0.
  Every sampled neighbour of the rung counts in the denominator.
- **Z.** Per rung: 1 when that share is at least 1/2. **Connected Z**: 1 when Z = 1 at the rung
  and at every smaller rung of the ladder.
- **Strata.** st1 to st4: linearly stable with margin in (0, 1e-4], (1e-4, 1e-3], (1e-3, 1e-2],
  above 1e-2; un1 to un5: linearly unstable with margin in [-1e-4, 0), [-1e-3, -1e-4),
  [-1e-2, -1e-3), [-1e-1, -1e-2), below -1e-1 (`PROTOCOL.md` section 7).
- **The 20, the 37.** The 37 linearly stable sampled orbits of the opened family with Y = 0 under
  the frozen label and Y = 1 with the bound off; 20 of them are in st4 (experiment 084).
- **The 27.** The linearly unstable sampled orbits of the opened family with Y = 1 when the bound
  is off; 26 of them sit just past a period doubling (experiment 084).
- **Reduced monodromy matrix, mu.** The derivative of the period map (composed with the inverse of
  the orbit's relative rotation), written in the frozen basis of the reduced normal space (4
  dimensions for a planar orbit). mu is the largest modulus of its eigenvalues: 1 for a linearly
  stable orbit, above 1 for a linearly unstable one.
- **Linear excursion L.** The excursion measurement applied to the linearised motion: see
  candidate `c`.

## 3. The candidates

Each candidate is a condition "near"; the label is "regular and near". Constants are given at
their central value. `labels_lib.py` holds the array versions, `label_v2.py` the record version of
the recommended one.

| Name | "near" when | Needs |
|---|---|---|
| `frozen` | excursion at most 10 times the excursion of the first period (the frozen primary label; reference) | the record |
| `a` | always (pre-registered variant "departure bound off") | the record |
| `b` | proportionality: with rho_0, rho_1 the two smallest rungs, E_0 and E_1 the median excursion of the orbit's neighbours that reached the horizon at rho_0 and rho_1: the orbit passes the gate when ln(E_1 / E_0) / ln(rho_1 / rho_0) is at least 1/2, and a neighbour at rho is near when the orbit passes the gate and its excursion is at most c_p (rho / rho_0) E_0, c_p = 10. If the gate fails, no neighbour of the orbit is near | all neighbours of the orbit at the two smallest rungs |
| `b_reg` | the same with E_0, E_1 taken over the regular neighbours | the same |
| `c` | linear bound: excursion at most c_l times L, c_l = 3. L is the largest distance from the same polyline, at the same sample times, of the points x_ref + d, where d is the neighbour's initial displacement moved by the linearised flow along the orbit, over the first P* periods. P* = N when mu^N is at most g = 3; otherwise the whole number of periods in which mu grows a displacement by g, floor(ln g / ln mu), and at least 1 | the record, the neighbour's initial state (redrawn from the stored seed), the orbit's reference state |
| `c_fo` | as `c`, with the first-order excursion (component of the linearised shape displacement orthogonal to the curve's tangent; no polyline) and P* rounded down to a grid | the same |
| `e` | orbit-level linear tube: excursion at most c_l rho K, c_l = 3, K the largest first-order excursion per unit distance among 256 fresh draws over P* periods | the record and one number of the orbit |
| `d` | the frozen pipeline's drift test: relative frequency drift at most 1e-7 | the record |

Why `c` has a span P*. Around a linearly stable orbit the linearised motion is bounded, so its
excursion over the whole horizon is the right yardstick, however elongated the motion is. Around a
linearly unstable orbit the linearised motion grows without bound, and a yardstick taken over the
whole horizon would allow anything. P* stops the yardstick when the growth along the expanding
direction reaches the factor g. The rule is one formula in mu and N: an orbit so weakly linearly
unstable that mu^N is at most g is treated like a linearly stable one. The verdict of the orbit is
not an input. mu is.

## 4. How to run

From the campaign folder, with `PY=.env/bin/python` and `E=experiments/100_label_repair`. Every
script sets one thread per process, writes no bytecode into frozen folders and takes its paths
from its own location. At most 6 worker processes; heavy steps under `nice -n 5`. Seed of every
random step: 20261227 (`lr_lib.SEED`; used for the fresh draws of `d01_linear.py`). The neighbours
are redrawn with the seeds stored in each run's `config_used.json`.

| Order | Command | Workers | Wall time here | Reads | Writes (in `results/100_label_repair/`) |
|---|---|---|---|---|---|
| 1 | `$PY $E/d00_build.py` | 1 | 2 s | stage files of the seven run folders | `orbits.json` (758 orbits), `neighbours_all.npz` (184,208 runs), `d00_check.json` |
| 2 | `nice -n 5 $PY $E/d01_linear.py --workers 6` | 6 | 486 s (2,755 s CPU) | step 1, `prep.jsonl` | `linear_all.npz` (first-order gains on a grid of spans, fresh-draw quantiles, eigenvalue moduli of the reduced monodromy matrix), `d01_console.log` |
| 3 | `nice -n 5 $PY $E/d01b_linear_obs.py main --workers 6` | 6 | 965 s | step 1, `prep.jsonl` | `linear_obs_all.npz` (L on a grid of spans for the 69,186 neighbours that reached N/2), `d01b_console.log` |
| 4 | `nice -n 5 $PY $E/d01c_exact_spans.py main --workers 6` | 6 | 62 s | steps 1, 2 | `linear_exact_main.npz` (L at the exact P* for 7 values of g; 143 orbits, 12,126 neighbours), `d01c_main_console.log` |
| 5 | `$PY $E/d02_long_build.py` | 1 | 1 s | the three 8,000-period files, step 1 | `neighbours_long.npz` (1,408 runs, 31 orbits), `d02_check.json` |
| 6 | `nice -n 5 $PY $E/d01b_linear_obs.py long --workers 6` | 6 | 19 s | step 5 | `linear_obs_long.npz`, `d01b_long_console.log` |
| 7 | `nice -n 5 $PY $E/d01c_exact_spans.py long --workers 6` | 6 | 5 s | steps 2, 5 | `linear_exact_long.npz`, `d01c_long_console.log` |
| 8 | `$PY $E/d03_compare.py` | 1 | 2 s | steps 1 to 7 | `tables.md` (T1 to T9), `summary.json`, `orbit_labels.csv` |
| 9 | `$PY $E/d04_check_label_v2.py` | 1 | 2 s | stage files, steps 1 to 4 | `d04_check.json`, `label_v2_outcomes.csv` |
| 10 | `nice -n 5 $PY $E/d05_resolution.py --workers 4` | 4 | 6 s | steps 1 to 4, `prep.jsonl` | `resolution.json`, `resolution_tables.md` |
| tests | `$PY -m pytest $E/test_label_v2.py -q` | 1 | 2 s | stage files of experiments 070 and 080, steps 8 and 9 | nothing (delete `$E/__pycache__` afterwards) |

Steps 2, 3 and 6 write one file per orbit into `linear_parts/`, `linear_obs_parts/` and
`linear_obs_long_parts/` and can be resumed; the three folders were deleted after merging (the
merged `.npz` files hold everything), so a new run starts from the beginning. The machine was
shared (14 cores, load average 2 at the start and about 12 during step 3).

Checks built into the steps:

- Step 1 reproduces the frozen tables of the opened family: 78 / 63 / 0 / 276 (frozen label),
  113 / 28 / 1 / 275 (bound 30), 115 / 26 / 9 / 267 (bound 100), 115 / 26 / 27 / 249 (bound off)
  (`d00_check.json`).
- Steps 2 to 7 draw each neighbour again and compare its phase with the stored one: 0 of 69,186
  (and 0 of 1,108) differ (console logs).
- Step 5: the 2,000-period excursion of each of the 1,408 long runs equals the pipeline's stored
  value (`d02_check.json`).
- Step 9 applies `label_v2.label` to each of the 184,208 stored records at both horizons and
  finds 0 of 368,416 labels, 0 of 758 values of Y and 0 orbits' Z different from the array version
  of step 8; the stored L equals the values that experiment 083 computed with its own script for
  24,931 neighbours of the 141 linearly stable orbits (largest relative difference 0); and
  `label_v2.linear_excursion` (step 4) equals the script of step 3 on the 37,620 values where
  both exist (largest relative difference 0) (`d04_check.json`). The two scripts and experiment
  083 share the construction and the frozen functions of `rfi`, so this checks the bookkeeping,
  not the construction.
- T9 of `tables.md` reproduces known rank correlations of S2 with rho_50: 0.894 (frozen label)
  and 0.901 (bound off) on the 141, 0.425 and 0.573 on R2b.

## 5. Tables

Full tables: `results/100_label_repair/tables.md` (T1 to T9), `resolution_tables.md` (R1, R2);
the same numbers as JSON in `summary.json`, `resolution.json`; one line per orbit in
`orbit_labels.csv` (Y and the share at 1e-4 under every candidate, Z strings, membership of the
20, the 37 and the 27) and `label_v2_outcomes.csv`.

### 5.1 Y at rho = 1e-4, opened family (T1): orbits with Y = 1

| stratum | orbits | `frozen` | `a` | `b` | `c` | `e` | `d` | `c`, connected |
|---|---|---|---|---|---|---|---|---|
| st1 | 13 | 2 | 5 | 5 | 5 | 5 | 5 | 5 |
| st2 | 32 | 19 | 24 | 24 | 24 | 24 | 24 | 24 |
| st3 | 32 | 23 | 32 | 32 | 32 | 32 | 32 | 32 |
| st4 | 64 | 34 | 54 | 54 | 54 | 54 | 54 | 54 |
| un1 | 7 | 0 | 4 | 0 | 1 | 1 | 3 | 0 |
| un2 | 45 | 0 | 18 | 0 | 0 | 7 | 17 | 0 |
| un3 | 64 | 0 | 4 | 0 | 0 | 0 | 4 | 0 |
| un4 | 64 | 0 | 1 | 0 | 1 | 1 | 1 | 1 |
| un5 | 96 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| linearly stable | 141 | 78 | 115 | 115 | 115 | 115 | 115 | 115 |
| linearly unstable | 276 | 0 | 27 | 0 | 2 | 9 | 25 | 1 |

"`c`, connected": Y = 1 and Z = 1 at the two smaller rungs. `b_reg` equals `b` and `c_fo` equals
`c` in this table. The two linearly unstable orbits with Y = 1 under `c` are 1.011_1.015 (un1,
margin -4.1e-5) and 0.963_1.008 (un4, margin -0.071, a complex instability).

### 5.2 Y at rho = 1e-4, replication sets and pilot (T1): orbits with Y = 1

| set | orbits | `frozen` | `a` | `b` | `c` | `c_fo` | `e` | `d` |
|---|---|---|---|---|---|---|---|---|
| R2 (linearly stable) | 40 | 17 | 32 | 16 | 32 | 17 | 29 | 24 |
| R2b (linearly stable) | 101 | 32 | 51 | 11 | 51 | 27 | 45 | 47 |
| R3 (linearly stable) | 48 | 48 | 48 | 48 | 48 | 48 | 48 | 48 |
| R4 (linearly stable) | 48 | 48 | 48 | 47 | 47 | 47 | 48 | 44 |
| pilot, roadmap_case1, linearly stable | 31 | 31 | 31 | 31 | 31 | 31 | 31 | 31 |
| pilot, roadmap_case1, undecided | 1 | 1 | 1 | 1 | 1 | 1 | 1 | 1 |
| pilot, roadmap_case2, linearly stable | 32 | 24 | 26 | 26 | 26 | 26 | 26 | 19 |
| pilot, roadmap_case2, linearly unstable | 40 | 0 | 1 | 0 | 0 | 0 | 0 | 0 |

By stratum: `tables.md`, T1. Each rung of the replication sets has 16 neighbours, so Y = 1 needs
15 of 16. The one orbit of R4 that `c` moves from Y = 1 to Y = 0 (10.8000_11.9000, st4) has 3 of
16 regular neighbours at 1e-4 whose excursion is about 0.010 whatever their starting distance
(also at 3e-4 and 1e-3), 3.1 to 6.7 times the linear excursion: neighbours of a linearly stable
orbit that settled elsewhere (records of `results/090_replication/R4/neighbours.jsonl`). The frozen
bound did not catch them (4 of 4,245 regular neighbours of R4 called not near, T7). The undecided pilot orbit has mu - 1 = 5.7e-6, so P* = N (`summary.json`, key `spans`).

### 5.3 Per-rung outcome Z, opened family (T2): orbits with Z = 1 at 1e-5, 3e-5, ..., 1e-1

| stratum | orbits | candidate | 1e-5 | 3e-5 | 1e-4 | 3e-4 | 1e-3 | 3e-3 | 1e-2 | 3e-2 | 1e-1 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| st1 | 13 | `frozen` | 3 | 3 | 3 | 5 | 5 | 4 | 0 | 0 | 0 |
| st1 | 13 | `a`, `c` | 10 | 6 | 6 | 5 | 5 | 4 | 0 | 0 | 0 |
| st1 | 13 | `b` | 6 | 6 | 6 | 5 | 5 | 4 | 0 | 0 | 0 |
| st2 | 32 | `frozen` | 25 | 25 | 24 | 24 | 18 | 11 | 1 | 0 | 0 |
| st2 | 32 | `a`, `c` | 31 | 28 | 26 | 24 | 18 | 11 | 1 | 0 | 0 |
| st2 | 32 | `b` | 28 | 28 | 26 | 24 | 18 | 11 | 1 | 0 | 0 |
| st3 | 32 | `frozen` | 30 | 29 | 29 | 29 | 26 | 18 | 1 | 0 | 0 |
| st3 | 32 | `a`, `b`, `c` | 32 | 32 | 32 | 31 | 26 | 19 | 1 | 0 | 0 |
| st4 | 64 | `frozen` | 55 | 51 | 50 | 46 | 32 | 10 | 0 | 0 | 0 |
| st4 | 64 | `a`, `b`, `c` | 64 | 63 | 62 | 53 | 33 | 10 | 0 | 0 | 0 |
| un1 | 7 | `frozen` | 0 | 0 | 0 | 1 | 3 | 4 | 1 | 0 | 0 |
| un1 | 7 | `a` | 5 | 5 | 5 | 4 | 3 | 4 | 1 | 0 | 0 |
| un1 | 7 | `c` | 0 | 1 | 1 | 1 | 1 | 4 | 1 | 0 | 0 |
| un2 | 45 | `frozen` | 0 | 0 | 0 | 0 | 14 | 16 | 2 | 0 | 0 |
| un2 | 45 | `a` | 18 | 18 | 18 | 18 | 18 | 16 | 2 | 0 | 0 |
| un2 | 45 | `c` | 0 | 0 | 2 | 6 | 13 | 16 | 2 | 0 | 0 |
| un3 | 64 | `frozen` | 0 | 0 | 0 | 0 | 4 | 6 | 0 | 0 | 0 |
| un3 | 64 | `a` | 4 | 4 | 5 | 7 | 7 | 8 | 0 | 0 | 0 |
| un3 | 64 | `c` | 0 | 0 | 0 | 0 | 4 | 7 | 0 | 0 | 0 |
| un4 | 64 | `a`, `c` | 1 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 0 |
| un5 | 96 | every candidate | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

`b` gives Z = 0 at every rung of every linearly unstable orbit. With the connected rule, `c`
gives Z = 1 for one linearly unstable orbit (0.963_1.008, un4, rungs 1e-5 to 3e-4) and 0 for the
275 others; on the linearly stable orbits of the opened family connected Z equals Z. Where `b`
differs from `a` on linearly stable orbits (7 rungs of st1 and st2, all at 1e-5), the gate
failed: at those orbits the regular region ends between the two smallest rungs, the survivors at
the second rung are the neighbours with small excursion, and the median does not grow with rho.

### 5.4 The 20, the 37 and the 27 (T3, T4)

Orbits with Y = 1 at the central constant and at one third and three times it:

| candidate (constant) | the 20: / 3 | central | x 3 | the 37: / 3 | central | x 3 | the 27: / 3 | central | x 3 |
|---|---|---|---|---|---|---|---|---|---|
| `frozen` (bound 10) | 0 | 0 | 18 | 0 | 0 | 35 | 0 | 0 | 1 |
| `a` | 20 | 20 | 20 | 37 | 37 | 37 | 27 | 27 | 27 |
| `b` (c_p = 10) | 18 | 20 | 20 | 33 | 37 | 37 | 0 | 0 | 0 |
| `c` (c_l = 3, g = 3) | 1 | 20 | 20 | 9 | 37 | 37 | 1 | 2 | 4 |
| `e` (c_l = 3) | 20 | 20 | 20 | 37 | 37 | 37 | 5 | 9 | 19 |
| `d` (drift 1e-7) | 19 | 20 | 20 | 36 | 37 | 37 | 22 | 25 | 27 |

For `c`, "one third" is c_l = 1: the label then asks a neighbour to stay inside the linear
excursion itself, which half of them miss by a few per cent, so this setting is not usable (see
5.6). Under `c` the median share of regular-and-near neighbours at 1e-4 over the 27 is 0.00; the
27 have Z = 1 at 1, 2, 4, 8, 16, 24, 3, 0, 0 orbits for the nine rungs, and connected Z = 1 at
1, 1, 1, 1, 0, 0, 0, 0, 0. Over all 276 linearly unstable orbits, 30 have Z = 1 at some rung under
`c` (frozen label: 28; bound off: 33), most of them at 1e-3 and 3e-3.

### 5.5 Labels that change with the horizon (T5)

Between N/2 and N, same neighbours. "lost": regular and near at N/2, not at N.

| set | runs | `frozen`: lost / gained / orbits whose Y changes / rungs whose Z changes | `a` | `b` | `c` | `d` |
|---|---|---|---|---|---|---|
| opened family | 133,440 | 296 / 6 / 0 / 7 | 713 / 475 / 3 / 24 | 665 / 5 / 0 / 17 | 329 / 10 / 0 / 6 | 631 / 1,036 / 9 / 31 |
| R2 | 5,760 | 135 / 12 / 1 / 9 | 120 / 15 / 2 / 5 | 120 / 3 / 1 / 8 | 121 / 18 / 1 / 5 | 93 / 429 / 6 / 33 |
| R2b | 14,544 | 215 / 4 / 1 / 17 | 219 / 5 / 2 / 15 | 270 / 49 / 3 / 18 | 217 / 6 / 2 / 15 | 215 / 158 / 8 / 22 |
| R3 | 6,912 | 16 / 4 / 0 / 0 | 16 / 4 / 0 / 0 | 16 / 4 / 0 / 0 | 16 / 4 / 0 / 0 | 8 / 141 / 0 / 13 |
| R4 | 6,912 | 48 / 5 / 0 / 3 | 49 / 5 / 0 / 3 | 49 / 4 / 0 / 3 | 49 / 2 / 0 / 2 | 71 / 333 / 1 / 18 |
| pilot, roadmap_case1 | 5,120 | 3 / 1 / 0 / 0 | 3 / 1 / 0 / 0 | 3 / 1 / 0 / 0 | 4 / 1 / 0 / 0 | 15 / 85 / 0 / 4 |
| pilot, roadmap_case2 | 11,520 | 80 / 32 / 0 / 2 | 207 / 65 / 2 / 7 | 181 / 39 / 1 / 6 | 88 / 37 / 0 / 4 | 60 / 573 / 4 / 14 |

Runs followed for 8,000 periods (1,408 runs at rho = 1e-4: 13 orbits of the opened family with 64
neighbours each, experiment 083; 18 pilot orbits with 32 each, experiment 071):

| candidate | regular and near at 2,000 | at 4,000 | at 8,000 | lost 2,000 to 8,000 | gained | Y = 1 at 2,000 | at 8,000 | orbits whose Y changes |
|---|---|---|---|---|---|---|---|---|
| `frozen` | 827 | 831 | 832 | 0 | 5 | 14 of 31 | 15 | 1 |
| `a` | 1,082 | 1,075 | 1,065 | 24 | 7 | 20 | 20 | 2 |
| `b` (reference and gate of 2,000 periods) | 932 | 935 | 936 | 1 | 5 | 18 | 19 | 1 |
| `c` | 958 | 961 | 961 | 1 | 4 | 18 | 19 | 1 |
| `d` | 825 | 959 | 1,031 | 22 | 228 | 12 | 19 | 7 |

Under `c` the one orbit whose Y changes is the pilot orbit 10.1000_0.9000 (st1; 0 at 2,000, 1 at
8,000). Under `a` also the linearly unstable orbit 0.998_1.002 of the opened family changes (1 to
0); under `c` it is 0 at both horizons. `b` could not be evaluated properly beyond 2,000 periods,
because the two smallest rungs were not run longer.

### 5.6 Sensitivity to the constants (T6)

Orbits with Y = 1; "Y differs" and "Z differs" count orbits and rungs, over all 758 orbits and
6,542 rungs, that differ from the central constant.

| candidate | constant | opened, lin. stable (141) | st4 (64) | opened, lin. unstable (276) | R2b (101) | R4 (48) | pilot, lin. stable (63) | pilot, lin. unstable (40) | Y differs | Z differs |
|---|---|---|---|---|---|---|---|---|---|---|
| `frozen` | 3.33 | 10 | 1 | 0 | 14 | 35 | 49 | 0 | 115 | 436 |
| `frozen` | 10 | 78 | 34 | 0 | 32 | 48 | 55 | 0 | 0 | 0 |
| `frozen` | 30 | 113 | 52 | 1 | 46 | 48 | 57 | 0 | 60 | 124 |
| `b` | 3.33 | 111 | 52 | 0 | 8 | 41 | 57 | 0 | 16 | 4 |
| `b` | 10 | 115 | 54 | 0 | 11 | 47 | 57 | 0 | 0 | 0 |
| `b` | 30 | 115 | 54 | 0 | 11 | 48 | 57 | 0 | 1 | 0 |
| `c` | c_l = 1 | 47 | 7 | 1 | 5 | 0 | 0 | 0 | 300 | 820 |
| `c` | c_l = 3 | 115 | 54 | 2 | 51 | 47 | 57 | 0 | 0 | 0 |
| `c` | c_l = 9 | 115 | 54 | 4 | 51 | 48 | 57 | 0 | 3 | 27 |
| `e` | 1 | 115 | 54 | 5 | 31 | 46 | 57 | 0 | 31 | 118 |
| `e` | 3 | 115 | 54 | 9 | 45 | 48 | 57 | 0 | 0 | 0 |
| `e` | 9 | 115 | 54 | 19 | 51 | 48 | 57 | 1 | 20 | 77 |
| `d` | 3.33e-8 | 114 | 53 | 22 | 40 | 40 | 47 | 0 | 25 | 83 |
| `d` | 1e-7 | 115 | 54 | 25 | 47 | 44 | 50 | 0 | 0 | 0 |
| `d` | 3e-7 | 115 | 54 | 27 | 50 | 46 | 51 | 0 | 13 | 61 |

Both constants of `c` (T6, second table; a factor 3 each way in the span P* is g = 3^(1/3) = 1.44
and g = 27). First number: linearly unstable orbits of the opened family with Y = 1, of 276.
Second: linearly stable orbits of the other six sets whose Y differs from `a`, of 300. For every
cell with c_l of 1.5 or more, the 141 linearly stable orbits of the opened family have the Y and
the Z of `a`.

| g \ c_l | 1 | 1.5 | 2 | 3 | 5 | 9 |
|---|---|---|---|---|---|---|
| 1.44 | 0 ; 231 | 0 ; 17 | 0 ; 7 | 1 ; 1 | 1 ; 0 | 2 ; 0 |
| 1.5 | 0 ; 231 | 0 ; 17 | 0 ; 7 | 1 ; 1 | 2 ; 0 | 2 ; 0 |
| 2 | 0 ; 231 | 1 ; 17 | 1 ; 7 | 1 ; 1 | 2 ; 0 | 2 ; 0 |
| 3 | 1 ; 231 | 1 ; 17 | 2 ; 7 | **2 ; 1** | 2 ; 0 | 4 ; 0 |
| 5 | 1 ; 231 | 2 ; 17 | 2 ; 7 | 2 ; 1 | 3 ; 0 | 5 ; 0 |
| 9 | 2 ; 231 | 2 ; 17 | 2 ; 7 | 2 ; 1 | 4 ; 0 | 6 ; 0 |
| 27 | 2 ; 231 | 4 ; 17 | 4 ; 7 | 6 ; 1 | 8 ; 0 | 10 ; 0 |

Reading: c_l has a hard lower end. A regular neighbour of a linearly stable orbit follows the
linearised motion closely (5.8), so c_l = 1 cuts through the middle of the distribution, and
values below 3 start to cut regular neighbours in the sets with stronger nonlinearity (R2, R2b,
pilot roadmap_case2). From c_l = 3 upwards nothing changes for linearly stable orbits, and the
count of linearly unstable orbits with Y = 1 rises slowly with both constants (1 to 6 of 276 for
g from 1.44 to 27 at c_l = 3; 2 to 4 for c_l from 3 to 9 at g = 3).

### 5.7 Why proportionality fails on R2 and R2b: the stored excursion has a resolution floor

`resolution_tables.md`, R1 and R2. The reference shape curve is stored as a polyline of 4,096
points equally spaced in time. Between two points the true curve leaves the chord. For the
orbits of the opened family (periods 5.2 to 8.8) that sag is 1.6e-3 at its largest on the orbit
(median over orbits; near close passages) but 9e-6 at the 16 phases a neighbour run samples
(median over start phases and orbits), far below the excursions at rho = 1e-5. For R2b (periods up
to 858, median 333) it is 3.5e-2 at the sampled phases: the stored excursion of a neighbour at
1e-5 is then mostly sag. Stored excursion divided by the first-order linear excursion, regular
neighbours of linearly stable orbits, median: 0.99 to 1.00 at every rung up to 1e-3 in the opened
family, but 6.5, 2.6, 1.4 at 1e-5, 3e-5, 1e-4 in R2b. With the same measurement applied to the
linearised motion (candidate `c`) the median is 1.00 at those rungs in R2b too. At large rho the
ratio falls far below 1 in R2 and R2b (0.008 at 1e-2 in R2b): the nearest point of a long curve
lies on another loop, so the measurement also has a ceiling.

Consequences. (i) `b` needs excursions at the two smallest rungs to scale with rho; in R2b they do
not, the gate fails and almost no neighbour is near (5,388 of 6,799 regular neighbours called not
near; T7). (ii) `c_fo` and `e` compare a measured value that contains the sag with a linear value
that does not, and fail the same way (27 and 45 of 101 with Y = 1 against 51). (iii) `c` does not
have this problem, because the sag enters both sides. (iv) The frozen bound compared two
sag-dominated numbers in R2b. (v) Around long orbits no excursion-based condition can see a
neighbour that leaves at large rho.

### 5.8 What the linear bound decides (T7, T8)

Stored excursion divided by L (g = 3), regular neighbours at the final horizon:

| set | orbits | regular neighbours | median | 95 % | 99 % | share above 3 | called not near by `c` | by `frozen` |
|---|---|---|---|---|---|---|---|---|
| opened family | linearly stable | 24,378 | 0.99 | 1.02 | 1.11 | 0.0000 | 1 | 2,927 |
| opened family | linearly unstable | 6,672 | 8.79 | 324 | 803 | 0.637 | 4,248 | 4,691 |
| R2 | linearly stable | 3,185 | 1.00 | 1.57 | 2.75 | 0.0078 | 25 | 373 |
| R2b | linearly stable | 6,799 | 0.99 | 1.32 | 2.12 | 0.0025 | 17 | 386 |
| R3 | linearly stable | 6,654 | 1.00 | 1.03 | 1.16 | 0.0000 | 0 | 0 |
| R4 | linearly stable | 4,245 | 1.00 | 1.18 | 1.52 | 0.0024 | 10 | 4 |
| pilot, roadmap_case1 | linearly stable | 4,960 | 1.00 | 1.02 | 1.09 | 0.0000 | 0 | 0 |
| pilot, roadmap_case2 | linearly stable | 3,061 | 1.01 | 1.58 | 2.57 | 0.0075 | 23 | 103 |
| pilot, roadmap_case2 | linearly unstable | 314 | 10.1 | 213 | 358 | 0.745 | 234 | 267 |

The one neighbour of a linearly stable orbit of the opened family that `c` calls not near
(orbit 0.987_0.989, rho = 0.1) reaches 1,046 times the orbit's largest separation (field
`r_max_over_rmax` of its record in `results/080_lockbox/liliao_large__nonhier135445/neighbours.jsonl`). For the 27, the median ratio
is 178, 63, 21, 6.9, 1.9, 0.72 at rho = 1e-5 to 3e-3: their neighbours' excursion does not depend
on the starting distance, so the ratio falls as rho rises and passes below 3 near 1e-3 (T8,
second table). P* at g = 3 is the horizon for every linearly stable orbit of every set (largest
mu - 1 among them 1.3e-8) and 1 to 199 periods (median 6) for the 276 linearly unstable orbits of
the opened family (`summary.json`, key `spans`). mu does not depend on where along the orbit it
is computed: over the base points of an orbit's neighbours it varies by at most 8.8e-7 for
linearly stable orbits and by at most 2.8e-5 of mu - 1 for linearly unstable ones
(`linear_obs_all.npz`, keys `mu`, `mu_spread`).

Measured radius rho_50 (T9): under `c` it equals the bound-off value for all 141 linearly stable
orbits of the opened family (rank correlation of S2 with rho_50 0.901 under both), and differs for
1 of 40 (R2), 3 of 101 (R2b), 2 of 48 (R4) and 3 of 32 (pilot roadmap_case2) orbits.

## 6. Recommendation (development phase; to be frozen by the protocol, not by this file)

**Candidate `c`, with c_l = 3 and g = 3.** In three sentences:

1. A neighbour is *regular* at a horizon of N periods when it reaches N periods without escape,
   close approach or step limit, its relative energy error is at most 1e-9 and its MEGNO is finite
   and at most 3.0.
2. Its *linear excursion* L is the stored excursion measurement (same polyline of the reference
   shape curve, same 16 sample times per period, same distance function) applied to the points
   x_ref(t) + d(t), where d(t) is the neighbour's initial displacement moved by the linearised
   flow along the orbit, over the first P* periods; P* = N if mu^N <= 3, otherwise
   floor(ln 3 / ln mu) and at least 1, with mu the largest modulus of the eigenvalues of the
   orbit's reduced monodromy matrix.
3. The neighbour is *near* when its stored excursion over the N periods is at most 3 L, and
   *regular and near* when it is both.

Exact construction of L (as coded in `label_v2.linear_excursion`): base point x_b = orbit state at
the neighbour's phase (`rfi.neighbourhood.base_point`); B = `normal_basis(x_b)` (12 x 4),
G = `metric_diagonal`; sample fractions f_j = j stride / s, stride = max(1, s // 16), s the
orbit's `samples_per_period` (16 samples per period for s = 32 or 64); X_j and Phi_j = state and
Jacobian of the flow from x_b at times f_j T (`rfi.dynamics.integrator(2, 1, 0, 1e-18)`);
M_red = B^T G R(-theta) Phi(T) B with theta the orbit's relative rotation; c_0 = B^T G (x - x_b),
c_n = M_red c_(n-1); L = max over n < P* and j of
`shape_excursion(pair_distances(X_j + Phi_j B c_n) / ell, reference_shape_curve(orb))`. mu is
computed from M_red at the reference state (`label_v2.orbit_context`).

The frequency-drift test and the first-period bound are not part of the label.

Outcomes: Y and Z as defined in section 2. **Proposed in addition, for the coordinator to decide:**
read both with the connected rule (a rung counts only if at least half of the neighbours are
regular and near at that rung and at every smaller rung). It is the reading that rho_50 already
uses. On the stored data it changes nothing for the linearly stable orbits of the opened family,
R3, R4 and the pilot, removes the Z = 1 rungs of 29 of the 30 linearly unstable orbits that have
any, and lowers the linearly unstable orbits with Y = 1 from 2 to 1 of 276. Its cost: where share
curves are noisy (16 neighbours per rung), one low rung switches off every rung above it (28
rungs of 16 orbits in R2b, 4 rungs of 3 orbits in R2; columns `Z_by_rung` and
`Z_connected_by_rung` of `label_v2_outcomes.csv`).

What a pipeline has to do: when it runs a neighbour, also compute L for each horizon and store it
in the record as `record["linear"] = {"<N>": {"span": P*, "excursion": L}}`
(`label_v2.neighbour_linear` returns exactly this), and compute mu once per orbit. L is needed
only for neighbours that are regular. Cost here: 69,186 neighbours in 965 s of wall time with 6
workers on a shared machine, long orbits of R2b included. `label_v2.label(record, N, context)`
then returns one of `regular_near`, `regular_not_near`, `chaotic`, `unreliable`, `escape`, `close`,
`steplimit`, `fail`; `outcome_Y`, `outcome_Z` build the outcomes. A record without a linear
excursion raises an error and is never given a default.

Why not `b`. It needs no linearised flow and no multiplier, and on the opened family it does what
is asked (115 of 141, 0 of 276). But it is a statement about an orbit's whole set of neighbours,
it depends on the ladder (the two smallest rungs must lie inside the regular region and above the
resolution floor), it switched off 7 rungs of linearly stable orbits of the opened family for a
reason that is a selection effect (5.3), and it fails on R2 and R2b (5.7).

## 7. What the recommended label still gets wrong

1. **Orbits near the change from linearly stable to linearly unstable.** Two of the 276 linearly
   unstable orbits keep Y = 1: 1.011_1.015 (un1, mu = 1.0064, P* = 171; its period-doubled
   companion is the closest of the 12 that experiment 084 located, at distance 1.2e-3; share of
   regular-and-near neighbours at 1e-4: 0.97) and 0.963_1.008 (un4, complex instability,
   mu = 1.019, P* = 57; share 0.95: its neighbours stay within 3 times the range the linearised
   flow reaches in 57 periods). Both in `orbit_labels.csv`. For such orbits "the neighbour left" has
   no sharp meaning, and the count depends on the constants (0 to 10 of 276 over the grid of 5.6).
2. **Middle rungs of linearly unstable orbits.** At rho of 1e-3 to 3e-3, comparable with the
   distance of the period-doubled companion, a neighbour's excursion is within 3 times the linear
   one although it circulates about the companion: 30 of 276 linearly unstable orbits have Z = 1
   at some rung (frozen label: 28). The connected rule removes 29 of them; without it a rule
   "linearly unstable means Z = 0" is wrong at those rungs by construction of the label.
3. **It uses mu.** The verdict is not an input, but P* is a function of the largest multiplier,
   which is stability data of the orbit. A label for a test of a predictor built on linear
   stability therefore shares an input with the predictor. What is shared is narrow: for a
   linearly unstable orbit the label still asks whether the measured neighbour grew beyond 3 times
   the capped linear excursion, and a neighbour that did not is "near" (this is how the two orbits
   of item 1 keep Y = 1).
4. **For linearly stable orbits it is almost the label "regular".** It calls 76 of 53,282 regular
   neighbours of linearly stable orbits "not near" over all sets (T7). The repair of the 37 orbits
   is, in effect, the pre-registered variant "bound off"; the linear bound earns its place on the
   linearly unstable orbits and on single cases like the R4 orbit of 5.2.
5. **Long orbits.** Above the resolution floor the label works in R2b, but at large rho the
   excursion of a long orbit has a ceiling (5.7) and no excursion-based condition sees a departure.
6. **Strongly linearly unstable orbits.** P* is at least one period, within which the linearised
   flow may already have grown by more than 3. In the stored data no orbit with P* of 3 or less
   has a regular neighbour, so this was not exercised.
7. **Y from 16 neighbours** changes with a single neighbour (the R4 orbit: 13 of 16).

## 8. Limits of this experiment

- Development phase. The constants 3 and 3 were chosen on the data shown here; the 417 orbits of
  the opened family are the ones on which the flaw of the frozen label was diagnosed.
- Planar orbits, 4-dimensional reduced normal space, double precision. `label_v2` raises for
  other dimensions.
- Finite horizon: "near" is "near for N periods". 8,000 periods were available for 31 orbits at
  one distance.
- The un1 and un2 strata of the opened family are exhausted by the first sample (7 of 7 and 45 of
  45 orbits, `results/080_lockbox/liliao_large__nonhier135445/sample.json`, key `population`), so a
  later sample of that family cannot test the label on orbits just past a period doubling other
  than in un3.
- Candidate `b` was scored beyond 2,000 periods with the reference of 2,000 periods.
- `e` uses the largest of 256 random draws as the orbit's number, not an exact supremum.
- The comparison with the linearised flow was not repeated at higher precision.
- No figure was made.
- While this experiment ran, another process wrote `src/rfi/__pycache__/normal_form.cpython-312.pyc`
  (25 December, 20:47). Experiment 100 never imports `rfi.normal_form` and sets
  `sys.dont_write_bytecode`; no source file of `src/rfi` changed
  (`shasum -a 256 -c experiments/080_lockbox/FREEZE_MANIFEST.txt`: all equal except `PROTOCOL.md`,
  as recorded in `LOGBOOK.md` entry 11).

## 9. Files

| File | Content |
|---|---|
| `lr_lib.py` | paths, the seven measured sets, thresholds, small helpers; refuses to run with `RFI_UNSEAL_LOCKBOX` set |
| `labels_lib.py` | array versions of every candidate, shares, Y, Z |
| `label_v2.py` | the recommended label for one record: `span_periods`, `base_label`, `near`, `label`, `outcome_Y`, `outcome_Z`, `orbit_context`, `linear_excursion`, `neighbour_linear` |
| `test_label_v2.py` | 24 tests: pure functions, the base label against `rfi.neighbourhood.classify`, integration on stored orbits |
| `d00_build.py` to `d05_resolution.py` | the steps of section 4 |
| `results/100_label_repair/tables.md`, `summary.json` | T1 to T9 |
| `results/100_label_repair/resolution_tables.md`, `resolution.json` | R1, R2 |
| `results/100_label_repair/orbit_labels.csv`, `label_v2_outcomes.csv` | one line per orbit |
| `results/100_label_repair/*.npz`, `orbits.json` | intermediate tables (section 4) |
| `results/100_label_repair/d0*_check.json`, `*_console.log` | checks and run logs |
