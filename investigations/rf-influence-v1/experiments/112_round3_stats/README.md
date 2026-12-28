# Experiment 112: the statistics of round 3 (DEVELOPMENT PHASE, EXPLORATORY)

Second version, written 26 December 2026 (agent "r3ext-stats"), after the decisions of `LOGBOOK.md` entry 17. It
replaces the version of the same day by the agent "stats", whose scripts it keeps and extends. Units: G = 1.
Iteration round 3 of 4; no lock-box opening. Paths are relative to the campaign folder
`investigations/rf-influence-v1`. Code: `experiments/112_round3_stats/` and the analysis script
`experiments/110_round3_test/r3_analyse.py`. Results: `results/112_round3_stats/`. Design document:
`notes/13_round3_statistics.md`.

**Third pass, 26 December 2026 (agent "repair"), after three adversarial reviews.** Section 8 at the end says what
changed: one more deciding bar (D3; thirteen bars), a seventh step (`st07_repair_passmarks.py`), version 2.1 of the
analysis script, 39 tests. Where sections 1 to 7 and section 8 differ, section 8 and `PROTOCOL_ROUND3.md` hold.

**Status of everything in this folder: development-phase, exploratory.** Nothing here is a test and nothing is
frozen. Every orbit used was measured before and its outcome was known. Every probability is an expectation for a
later test on orbits not used here. No claim of originality is made.

## 1. Purpose and result in brief

Round 3 will test, on orbits not measured before, the yes/no rule "a neighbour cloud at distance rho from a
repeating planar three-body orbit is regular over 2,000 periods exactly when the orbit is linearly stable and
rho <= P". This experiment fixes how that test is scored: the statistics, the bars that decide, the rules for an
uninformative set, and the sentences of the conclusion. It also writes and tests the script that does the scoring.
The second version extends all of it to the primary P = PE = min(rho_geo, 1.41 / E_perp), to the comparators C2
(`rho_geo` without the cap) and C3 (one radius fixed from development data), and to the generated sets L, H and U.

1. **Twelve deciding bars**: A three, D two, C2 two, L two, H one, U two (section 5.1).
2. **The script reproduces the development table of experiment 118** on its seven development sets for PE,
   `rho_geo`, `rho_S2`, C0 and PN: 320 numbers, largest difference 3.3e-16 (`reproduce.md`).
3. **The bars of A, D and C2 are unchanged.** PE equals `rho_geo` on every catalogue development orbit, and the
   rerun gives the 1,238 simulated numbers of the earlier run again, to the last digit (`passmarks.md`).
4. **All ten bars of the five sets from seen families are met with probability 0.56 to 0.76** when the
   uncertainty of the development estimates is carried along (two-stage draw); with set U, all twelve with 0.00 to
   0.73, depending on which development family hpro114 resembles (`passmarks_v2.md`).
5. **Set H tests the size of the radius only**: a rule with no knowledge of the single orbit meets its bar with
   probability 1.000. **Set U has three outcomes fixed in advance**: met, level only, not met.
6. **The script ran end to end** on development stand-ins for all six sets written in the pipeline's table format,
   and on the four rehearsal folders the pipeline had written (`end_to_end.md`).

## 2. Terms

- **Linearly stable / linearly unstable.** Verdict of labeller A (`src/rfi/labels.py`) for displacements in the
  plane.
- **Neighbour, rung, ladder, share.** A neighbour is a motion started at distance rho from the orbit in the
  scale-free norm of `src/rfi/neighbourhood.py`. A rung is one measured distance, the ladder the list of rungs. The
  share of a rung is the number of regular neighbours divided by the number sampled.
- **Regular.** Label v2 (candidate "c" of `experiments/100_label_repair/label_v2.py`).
- **rho_50.** The smallest distance at which the share falls through 1/2, interpolated in log rho between two
  rungs; a radius below or above the ladder is censored and carries a coded value (smallest rung / 3, largest
  rung x 3).
- **P.** The primary PE = min(`rho_geo`, 1.41 / E_perp) (`results/118_cap_judge/frozen_candidates_v2.md`). **C1**
  = `rho_S2`. **Comparator C2** = `rho_geo` without the cap. **C0** = one radius for every orbit of a set, refitted
  on the scored sample. **C3** = one radius for every orbit of a set, fixed from development data.
- **In scope.** Linearly stable, twist status "ok", off every resonance line of order at most 4, both stability
  angles at least 0.003 from 0 and 1/2, at least 20 turns of the slower angle within the horizon.
  **Short-horizon orbit**: only the last condition fails.
- **x.** log10(measured rho_50 / predicted radius); below 0: too generous. **Half width**: half of the 16 % to
  84 % range of x.
- **Near pair.** An (orbit, rung) pair within half a decade of the measured rho_50. **Share of near pairs right**:
  the share of near pairs for which the rule is right.
- **Stand-in.** A development set scored as if it were a test set: the opened family for A, R3 for D, R4 for C2,
  the Lagrange development set for L, the hier114 development set for H. For U there is no development orbit; where
  U is simulated or rehearsed, hier114 or Lagrange development orbits stand in.
- **Bar.** A threshold fixed in advance that a statistic must meet. **Size bar** (role `level` in the script): on
  abs(median x). **Second bar**: one that a rule with no knowledge of the single orbit cannot meet.
- **Two-stage draw.** A simulated sample drawn from a resample of the development pool, so that the uncertainty
  of the development estimate enters.
- **Stratum.** A group of in-scope orbits defined before any neighbour run: band of the nominal period ratio X,
  band of the mass parameter beta, flag "large displacement" (median level shift of the draws at the rung nearest
  P above 0.05).
- **Cell.** One of 16 groups of in-scope orbits with neighbouring parameters, for the block bootstrap.

## 3. What was read and what was not

- Read: `results/104_dev_master/dev_orbits.parquet`, `dev_share_curves.parquet`;
  `results/106_refine_judge/predictions.csv`, `scores.json`; `results/100_label_repair/label_v2_outcomes.csv`;
  `results/118_cap_judge/orbit_radii.csv`, `rule.json`, `hier_share_curves.csv`, `lagrange_share_curves.csv`,
  `protocol_numbers.json`; `results/116_hier_dev/dev_orbit_table.csv`, `dev_horizon.json`;
  `results/113_lagrange_dev/dev_orbit_table.csv`, `dev_share_curves.csv` (the nine linearly unstable orbits);
  `results/110_round3_test/sets/C3_radii.json`; the READMEs and result notes named in the task; and, for one
  check with output to a scratch folder, the tables of `results/110_round3_test/rehearsal_dev_v2/` (`dev_opened`,
  `dev_R3`, `dev_R4`, `dev_L`: development orbits).
- **Nothing of the family hpro114 (set U).** `unseen_family_pro.py` was not imported, the folder of the prograde
  family was not opened, no pilot radius of that family entered any number. A test checks the sources for it.
- `RFI_UNSEAL_LOCKBOX` was never set, also not in a test. No catalogue was loaded, `rfi.catalog` was not imported,
  no file under `data/*/sealed/` was opened, no sealed subset was touched.
- **No test orbit was computed on.** `results/102_round3_sets/A_candidates.json` and `D_candidates.json` were
  searched as text for id strings only (`st_lib.master()` asserts that none is among the 441 development rows).
  `lagrange_family.test_list()` and `unseen_family.test_list()` were not called. No id of a candidate file was
  printed.
- Nothing was integrated: no neighbour, no variational equation. Every number is arithmetic on stored quantities.
- Imported read-only, with bytecode writing switched off: `experiments/106_refine_judge/candidates.py` (the
  function `sits_on_a_line`); in tests `rfi.neighbourhood.regular_radius` and
  `experiments/118_cap_judge/final_candidates.py` (the functions `capped` and `primary`, to show that the cap rule
  of the script is the same).
- No file of experiments 100 to 109, 111, 113 to 118 or of their result folders was edited. No frozen file was
  edited. Of `experiments/110_round3_test/` only `r3_analyse.py` was written.
- Written outside this experiment's two folders: `experiments/110_round3_test/r3_analyse.py`,
  `notes/13_round3_statistics.md`, one appended row of `results/registry.csv`.
- The stand-in tables and the end-to-end run folders under `results/112_round3_stats/` hold ids of development
  orbits only, all of them named before in other result folders.

## 4. How to run

From the campaign folder, one process each (no worker pool):

```
export PYTHONDONTWRITEBYTECODE=1; unset RFI_UNSEAL_LOCKBOX
PY=.env/bin/python; E=experiments/112_round3_stats; R=results/112_round3_stats
```

| Order | Command | Run time here | Writes (in `results/112_round3_stats/`) |
|---|---|---|---|
| 1 | `$PY $E/st01_standins.py` | 3 s | `standins/<name>_orbits.parquet`, `<name>_shares.parquet` (A, D, C2, C2p, L, H), `D_shares_half_horizon.parquet`, `U_shares_8000_periods.parquet`, `scope_counts.json`, `.md`; `c3_check.json`; `strata_expected.json` |
| 2 | `$PY $E/st02_reproduce.py` | 9 s | `reproduce.json`, `.md`; `dev_reports/r3_analysis_*.json`, `.md` |
| 3 | `$PY $E/st03_dependence.py` | 1 s | `dependence.json`, `.md` |
| 4 | `$PY $E/st04_passmarks.py --check $R/passmarks_v1_rho_geo.json` | 30 to 40 s | `passmarks.json`, `.md` |
| 5 | `$PY $E/st05_passmarks_generated.py` | 3 s | `passmarks_v2.json`, `.md` (reads `passmarks.json`) |
| 6 | `$PY $E/st06_end_to_end.py` | 4 s | `e2e/` (config, six run folders with tables and `analysis/`, `r3_conclusion.md`), `end_to_end.json`, `.md` (reads `reproduce.json`) |
| test | `$PY -m pytest $E/test_r3_analyse.py -q` | 3 s (35 tests pass) | nothing |

Console output of each step: `st0N_console.log`. Steps 2 and 6 need step 1; step 5 needs step 4; step 6 compares
with step 2. Machine: Apple M4 Pro, shared. Seeds: `[20261231, 1..4]` and `[20261231, 10, i, j]` in the analysis
script (bootstrap over orbits, over cells, shuffles, horizon, strata); `[20261232, 29, 30, 33..35]` in step 3,
`[20261232, 1..8]` in step 4, `[20261232, 100..106]` in step 5. `passmarks_v1_rho_geo.json` is the output of step
4 as the earlier version wrote it with P = `rho_geo`; `--check` stops with an error if a number of the designs A,
D or C2 differs from it.

The analysis script itself:

```
$PY experiments/110_round3_test/r3_analyse.py --config experiments/110_round3_test/config_round3.json --set A
$PY experiments/110_round3_test/r3_analyse.py --conclude --config experiments/110_round3_test/config_round3.json
$PY experiments/110_round3_test/r3_analyse.py --set A --orbits <orbits file> --shares <shares file> --out <folder>
```

With `--config` it reads `orbit_table.csv` and `share_curves.csv` of `<out_root>/<set>` and writes
`<out_root>/<set>/analysis/r3_analysis_<set>.json` and `.md`; with `--conclude` it reads the six reports and writes
`<out_root>/r3_conclusion.json` and `.md`. A set of 64 to 223 orbits takes 2 to 4 s.

## 5. Results

### 5.1 The deciding bars and their probabilities (`passmarks.md`, `passmarks_v2.md`)

Probability that the bar is met in the simulation. For D and C2: stored ladder; ladder models. For L: drawn from
all 55 Lagrange development orbits / from the 24 of the scoring half.

| Bar | Statistic and threshold | P, plain draw | P, two-stage draw | P shuffled | C0 in the place of P | C3 in the place of P |
|---|---|---|---|---|---|---|
| A1 | share of near pairs right of P minus that of C0 at least +0.10 | 0.998 | 0.957 | 0.000 | 0.000 | 0.000 |
| A2 | abs(median x) of P at most 0.10 | 1.000 | 1.000 | 0.947 | 0.204 | 0.961 |
| A3 | balanced accuracy of the orbit-level outcome at rho = 1e-3 at least 0.88 | 1.000 | 0.997 | 0.000 | 0.000 | 0.000 |
| D1 | abs(median x) of P at most 0.15 | 1.000; 1.000 | 0.997 | 0.999; 0.998 | 0.741; 0.999 | 0.801; 0.820 |
| D2 | half width of x of P at most 0.14 | 0.997; 0.999 | 0.916 | 0.000; 0.001 | 0.004; 0.015 | 0.004; 0.015 |
| C2-1 | abs(median x) of P at most 0.20 | 1.000; 1.000; 1.000 | 1.000 | 0.996; 0.986; 0.992 | 0.534; 0.559; 0.976 | 0.989; 0.983; 0.987 |
| C2-2 | share of near pairs right of P minus that of C0 at least +0.03 | 0.992; 0.969; 1.000 | 0.911 | 0.011; 0.009; 0.000 | 0.000 | 0.000 |
| L1 | abs(median x) of P at most 0.20 | 1.000 / 1.000 | 0.999 / 0.996 | 0.984 / 0.982 | 0.346 / 0.295 | 0.966 / 0.783 |
| L2 | share of near pairs right of P minus that of C0 at least +0.03 | 0.996 / 0.865 | 0.955 / 0.706 | 0.000 | 0.000 | 0.000 |
| H1 | abs(median x) of P at most 0.25 | 1.000 | 1.000 | 1.000 | 1.000 | 1.000 |
| U1 | abs(median x) of P at most 0.30 | see below | | | | |
| U2 | share of near pairs right of P minus that of C0 at least +0.03, with a spread of the radii of at least 0.5 decades | see below | | | | |

All bars of a set together, two-stage draw: A 0.954, D 0.914, C2 0.911, L 0.955 / 0.706, H 1.000. Catalogue sets
(seven bars) 0.795; seen-family sets (ten bars) 0.759 / 0.561. A rule with no knowledge of the single orbit
(shuffled predictions, C0, C3) meets all bars of a set with probability at most 0.015 on A, D, C2 and L, and with
1.000 on H.

Set U on stand-ins (met / level only / not met; `passmarks_v2.md`):

| In the place of P | hier114, all 53 | hier114, X from 2.5 | hier114, X from 4 to 8 | Lagrange, 55 |
|---|---|---|---|---|
| P, two-stage draw | 0.033 / 0.968 / 0.000 | 0.000 / 1.000 / 0.000 | 0.000 / 1.000 / 0.000 | 0.961 / 0.039 / 0.000 |
| C3 (0.01506) | 0.000 / 0.000 / 1.000 | 0.000 / 0.000 / 1.000 | 0.000 / 0.000 / 1.000 | 0.000 / 0.000 / 1.000 |
| P shuffled | 0.000 / 1.000 / 0.000 | 0.000 / 1.000 / 0.000 | 0.000 / 1.000 / 0.000 | 0.000 / 1.000 / 0.000 |
| P more generous by a further factor 1.58 | 0.000 / 0.076 / 0.923 | 0.000 / 0.000 / 1.000 | 0.000 / 0.000 / 1.000 | 0.533 / 0.434 / 0.033 |

### 5.2 The analysis script against the judges (`reproduce.md`)

Against experiment 118, every orbit of a set counted (median x / half width / near pairs right):

| Set | Orbits | P = PE | Comparator C2 = `rho_geo` | C1 = `rho_S2` | C0 | PN |
|---|---|---|---|---|---|---|
| opened | 141 | -0.02 / 0.19 / 235 of 278 | the same | +0.09 / 0.23 / 222 | -0.61 / 0.68 / 182 | as P |
| R4 | 48 | -0.11 / 0.13 / 79 of 96 | the same | +0.01 / 0.16 / 85 | +0.16 / 0.38 / 70 | as P |
| pilot2 | 32 | -0.10 / 0.21 / 50 of 61 | the same | -0.01 / 0.33 / 47 | -0.48 / 0.54 / 40 | as P |
| R3 (merged ladder) | 48 | -0.01 / 0.12 / 115 of 130 | the same | +0.27 / 0.20 / 96 | +0.00 / 0.14 / 114 | as P |
| R2b (at least 20 turns) | 38 | +0.02 / 0.31 / 56 of 74 | the same | +0.32 / 0.42 / 49 | -0.43 / 0.64 / 45 | as P |
| Lagrange, scoring half | 24 | -0.04 / 0.23 / 77 of 96 | -0.31 / 0.23 / 67 | -0.12 / 0.33 / 74 | -0.26 / 0.57 / 71 | +0.02 / 0.29 / 73 |
| hier114 | 53 | -0.12 / 0.23 / 327 of 406 | -0.12 / 0.24 / 327 | -0.04 / 0.27 / 327 | -0.08 / 0.19 / 336 | -0.12 / 0.24 / 327 |

These are the cells of `results/118_cap_judge/table.md`; 320 numbers over ten sets and eight radii were compared
with `rule.json`, largest absolute difference 3.3e-16. Against experiment 106 (93 numbers): largest difference 0.

With the registered scope condition (development values, not test results):

| Stand-in for | In scope | Share of near pairs right P / C1 / comparator C2 / C0 | P minus C0 [95 %] | Median x of P [95 %] | Half width | Verdict line printed |
|---|---|---|---|---|---|---|
| A | 117 | 0.850 / 0.795 / 0.850 / 0.671 | +0.179 [+0.111, +0.218] | -0.024 [-0.048, +0.002] | 0.164 | met; orbit-level not met (0.879; see below) |
| D | 26 | 0.851 / 0.776 / 0.851 / 0.806 | +0.045 [-0.066, +0.088] | -0.085 [-0.118, -0.036] | 0.085 | met |
| C2 | 42 | 0.857 / 0.917 / 0.857 / 0.726 | +0.131 [+0.012, +0.167] | -0.129 [-0.152, -0.083] | 0.120 | met |
| L | 55 | 0.814 / 0.736 / 0.686 / 0.705 | +0.109 [+0.045, +0.159] | -0.018 [-0.103, +0.065] | 0.195 | met |
| H | 53 | 0.805 / 0.805 / 0.805 / 0.828 | -0.022 [-0.083, +0.031] | -0.118 [-0.163, -0.069] | 0.234 | met (size only) |
| U (hier114 standing in) | 53 | the same as H | | | | level only |

On the stand-in for A the orbit-level balanced accuracy of P at 1e-3 is 0.879, just below the bar 0.88. That
stand-in holds all 276 sampled linearly unstable orbits, 52 of them from the two margin bands next to the change of
linear stability, which set A does not contain; the simulation of the design of A gives 0.952 at the median.

### 5.3 Strata on the development sets (`strata_expected.json`; `dev_reports/`)

Median x of P: Lagrange, beta from 0.08 to 0.12: +0.47 (12 orbits), rest -0.08 (43). hier114 by X: +0.19 (1 to
1.5; 9 orbits), -0.12 (1.5 to 2.5; 11), -0.09 (2.5 to 4; 15), -0.22 (4 to 8; 18). hier114, large displacement:
-0.22 (26 orbits) against +0.12 (27). hier114 orbits in the bands of set U: +0.02 (3 to 4; 10), -0.25 (4 to 5.5;
5), -0.21 (5.5 to 7; 12), one orbit above 7 (-0.26). These are registered in the script as the values expected in
advance; for set U they are what is expected if hpro114 behaves like hier114 at the same X.

### 5.4 Dependence (`dependence.md`; `dev_reports/`)

Correlation of x of P between an in-scope orbit and its nearest neighbour in the mass plane: +0.17 (opened), +0.54
(R3), +0.50 (R4). The 95 % interval with the 16 registered cells resampled is 0.89 to 1.63 times as wide as with
single orbits resampled on the catalogue stand-ins (median 1.18), 1.23 to 1.47 on the Lagrange development set
(cells in beta and e) and 0.97 to 1.72 on hier114 (cells in X and q_in).

### 5.5 Secondary measurements (`passmarks.md`, `reproduce.md`)

Horizon hypothesis of set D, proxy one doubling earlier: on the 17 short-horizon orbits of R3 the median x is
+0.075 at 1,000 and +0.071 at 2,000 periods against an in-scope median of -0.085; the distance falls from 0.160 to
0.157. Second measurement of set U, rehearsed on 8 hier114 development orbits (experiment 116): median change of
log10 rho_50 between 2,000 and 8,000 periods -0.025 decades; passed.

### 5.6 End to end (`end_to_end.md`)

Six stand-ins in the pipeline's table format, six calls `r3_analyse.py --config ... --set <set>`, return code 0
each; bar statistics equal to the direct call; verdict lines on development data: A met (orbit-level not met), D
met, C2 met, L met, H met, U level only; `--conclude` gives the pattern "mixed" for these and each of the five
other patterns for hypothetical verdicts.

## 6. Limits

- Development phase. The simulations resample the orbits on which the primary was built and chosen, and the bars
  were placed with the same orbits in view.
- The pools are small: 26 in-scope orbits for D, 42 for C2, 24 out-of-sample orbits for L.
- **Nothing is known here about hpro114.** The four stand-ins for U bracket the development families; the family
  may behave like none of them.
- The generated sets are simulated on their stored ladders, not on the ladders of the test (L: 13 rungs for most
  development orbits against 17; U: the ladders of the stand-in families against 25 rungs).
- The ladder models of D and C2 are idealisations.
- The cell bootstrap has 16 blocks and sees only dependence inside a cell. That all orbits of a set belong to one
  family is not seen by any resampling.
- The stand-in for A holds linearly unstable orbits of margin bands that set A does not have.
- The check on the pipeline's own tables used four rehearsal folders of one to five orbits; a full-size run folder
  does not exist before the test.

## 7. Files

| File | Content |
|---|---|
| `st_lib.py` | guards, paths, the development stand-in tables (catalogue sets, Lagrange, hier114), scope flags |
| `st01_standins.py` | writes the stand-ins; scope counts; check of C3; expected stratum values |
| `st02_reproduce.py` | checks against experiments 118 and 106; development reports of the six stand-ins |
| `st03_dependence.py` | dependence on the mass grid |
| `st04_passmarks.py` | simulation for A, D, C2; check against the earlier run |
| `st05_passmarks_generated.py` | simulation for L, H, U; multiplicity over twelve bars |
| `st06_end_to_end.py` | end-to-end run in the pipeline's table format; the patterns of the conclusion |
| `test_r3_analyse.py` | 35 tests of the analysis script and of the stand-ins |
| `results/112_round3_stats/` | `reproduce`, `passmarks`, `passmarks_v2`, `end_to_end`, `dependence` (`.md`, `.json`); `passmarks_v1_rho_geo.json`; `c3_check.json`; `strata_expected.json`; `standins/`; `dev_reports/`; `e2e/`; `st01_console.log` to `st06_console.log` |

## 8. Third pass: after the adversarial reviews (26 December 2026, development phase)

Nothing here is a test and nothing is frozen. No test orbit was touched and nothing of hpro114 was read. The reviews
are `notes/14_round3_redteam_*.md`; every finding and decision is in `notes/15_round3_review_response.md`.

**What changed in the analysis script** (`experiments/110_round3_test/r3_analyse.py`, version 2.1): a third deciding
bar for set D (D3: half width of x of P at most 0.80 times the half width of log10 rho_50 of the same orbits; the
ratio is 1 for every single radius); the technical-failure rule (any planned neighbour missing); the rule for a failed
prediction; reported with no bar: the share of near pairs right with every orbit weighted alike, the comparator NN
(sets A, D, C2), a power law in X and one radius per band of X (sets H, U), the bars of A without band st2, the
orbits listed apart; new texts of sentences, clauses and patterns; the rule of the overall conclusion no longer
counts an uninformative set as a miss; options refused with a config of phase "test"; the fixed predictions are
verified before a pipeline folder is analysed.

**Step 7** (`st07_repair_passmarks.py`; one process; writes `results/112_round3_stats/passmarks_v3.json`, `.md` and
overwrites nothing written before):

```
.env/bin/python -B experiments/112_round3_stats/st07_repair_passmarks.py        # 15 s here; console log in results/112_round3_stats/st07_console.log
```

It gives (a) the probability that P, shuffled predictions, one refitted radius and the fixed radius C3 meet D1, D2,
D3 and all three, on the stored ladder and on the test ladder under two models of the share curves (centre = stored
radius; centre fitted again), plain and two-stage draw; (b) the two-stage figures of the rules with no skill for A,
C2, L and H; (c) the probability that every bar of a set is met with thirteen bars. Results (plain draw / two-stage
draw; `passmarks_v3.md`):

| In the place of P | D1 and D2 only, test ladder, centre = stored radius | D1 and D2 only, test ladder, centres refitted | D1, D2 and D3: stored ladder | test ladder, centre = stored radius | test ladder, centres refitted |
|---|---|---|---|---|---|
| P | 0.998 / 0.932 | 1.000 / 0.992 | 0.997 / 0.878 | 0.986 / 0.870 | 0.973 / 0.851 |
| P shuffled | 0.000 / 0.015 | 0.044 / 0.166 | 0.000 / 0.001 | 0.000 / 0.000 | 0.000 / 0.000 |
| C0 | 0.009 / 0.143 | 0.944 / 0.798 | 0.000 / 0.000 | 0.000 / 0.000 | 0.000 / 0.000 |
| C3 | 0.009 / 0.107 | 0.919 / 0.681 | 0.000 / 0.000 | 0.000 / 0.000 | 0.000 / 0.000 |

Development values on the 26 in-scope orbits of R3: half width of log10 rho_50 0.155 with the stored radii and 0.129
with refitted centres (common exponent 5.25, range 4.75 to 5.75); ratio of the half width of x of P to it 0.546 and
0.537. Every bar of a set, two-stage draw: A 0.954, D 0.851 to 0.878, C2 0.912, L 0.718 (the 24 orbits not used for
tuning) to 0.957 (all 55), H 1.000; all eleven bars of the five sets 0.53 to 0.73 (a product that assumes
independent sets). Rules with no skill meet every bar of A, C2 or L with probability at most 0.010 and every bar of
D with at most 0.001. The figures of the review are reproduced: its independent code gave 0.913 / 0.697 for C3
against D1 and D2 with refitted centres (0.919 / 0.681 here) and 0.967 / 0.839 for P against the ratio bar alone
(0.973 / 0.853 here).

**Steps 2 and 6 were run again with version 2.1 of the script** (`st02_reproduce.py`, 7 s; `st06_end_to_end.py`,
2 s; console logs `st02_console.log`, `st06_console.log`). Step 2: the checks against experiments 118 and 106 hold
as before; every number of `reproduce.md` is unchanged, and two lines are longer (bar D3 on the stand-in for D:
ratio 0.546, met; the horizon sentence with the share of the distance that closed). Step 6: the six stand-ins went
through the pipeline's table format and `r3_analyse.py --config ... --set <set>` with return code 0, the bar
statistics equal the direct call (12 statistics per set, largest difference 0), the verdict lines are those of
before the repair (A met with the orbit-level outcome not met at 0.879, D, C2, L and H met, U level only), and
`--conclude` gives every pattern for hypothetical verdicts, among them "mixed" for the case that one set is
uninformative and the others missed their bars. In `st06_end_to_end.py` that hypothetical case was changed (it
stood for the pattern "none" before). The outputs of both steps as version 2.0 wrote them are kept in
`results/112_round3_stats/v2.0_before_repair/`.

**Steps 1, 3, 4 and 5 were not run again.** Their outputs (`standins/`, `dependence.md`, `passmarks.md`,
`passmarks_v2.md`) do not depend on the changes. `passmarks.md` and `passmarks_v2.md` state twelve bars; the bars
they score are unchanged by the repair (D3 is added, nothing is replaced), so their probabilities for the single
bars stand, and their figures "all bars of set D" and "all ten bars" are superseded by `passmarks_v3.md`.

**Tests**: `.env/bin/python -B -m pytest experiments/112_round3_stats/test_r3_analyse.py -q -p no:cacheprovider`,
39 tests pass in 2 s (35 before; four added: bar D3, the clauses and reported blocks, the rules in X, the
technical-failure rule; four changed for the thirteen bars, the horizon sentence, the 5 % rule and the patterns of
the conclusion).

**Limit.** The reviewer's own recomputation of model (ii) (`notes/14_support/console_rt03.log`, `console_rt04.log`)
and step 7 here use the same idea and separate code; step 7 fits the centres on a grid of 600 points and the
exponent in steps of 0.25, as the reviewer did. Which model of the test ladder is nearer the truth cannot be settled
before the test.

