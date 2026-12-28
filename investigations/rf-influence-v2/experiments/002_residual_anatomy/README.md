# Experiment 002: residual anatomy (where and why the rule of campaign 1 did not carry over)

*28 December 2026. Written by an AI agent (Claude, task label `residual-anatomy`) for the coordinator of campaign 2. Not reviewed by a mathematician or a statistician. No claim of novelty is made.*

**Status: DEVELOPMENT DATA.** Every orbit read here was measured in campaign 1 (`../../../rf-influence-v1/`, a closed, read-only record). Nothing found here is a test result. Every measured quantity is "regular over 2,000 periods" under label v2 of campaign 1 (32,000 periods where said). The report is `../../results/002_residual_anatomy/REPORT.md`.

## What it does

It takes the development table (`../../data/dev_table/`) and, read-only, a few stored result files of campaign 1, and asks where the predicted radius P = min(base radius, 1.41 / E_perp) of campaign 1 missed, family group by family group. No orbit and no neighbour is integrated; no module of campaign 1 is imported.

## How to run

One command, from any folder (about 5.5 minutes on one core, measured once; most of it is resampling):

```
sh run_all.sh
```

It uses the Python of campaign 1 (`../../../rf-influence-v1/.env/bin/python -B`, `PYTHONDONTWRITEBYTECODE=1`, `RFI_UNSEAL_LOCKBOX` unset; matplotlib's cache goes to `$TMPDIR`). It writes only under `../../results/002_residual_anatomy/` (`tables/`, `figures/`, one log per script). The resampling seeds are fixed (`ra_common.py`, `SEED`), so a second run gives the same tables.

## Scripts

| Script | Writes | Content |
|---|---|---|
| `ra_common.py` | | paths, the analysis sample, resampling, the rho_50 rule of campaign 1; refuses any path with a `sealed` or `raw` folder and any path outside `results/` of campaign 1 |
| `ra00_check_table.py` | T00 | the columns used here compared cell by cell with campaign 1's files |
| `ra01_distributions.py` | T01, T02 | x_R, x_V per group and set (median, 16 %, 84 %), by binding term, labels, turns, masses |
| `ra02_cap.py` | T03, T04, T05, T18, T19 | the cap constant each group would need; variance of log rho_50 that c / E_perp explains; trend with the light mass share; other normalisations of the cap; fits of x within N2 and N3 |
| `ra03_ordering.py` | T06, T07 | rank correlations of 76 stored quantities with rho_50 and x, per group, with intervals; fits on the family's labels |
| `ra04_curves.py` | T08 to T11 | steepness of the share curves, sampling noise of rho_50, kinds of non-regular neighbour at the crossing, the "near" condition switched off, level shifts |
| `ra05_sampling.py` | T12, T13, T14, T20 | revolutions per period of N2 and N3 against 16 samples per period; how neighbours end (which pair meets); light-pair geometry; margin of the "near" condition |
| `ra06_leave_group_out.py` | T15, T16 | eleven variants of the rule, each scored with the family group (and the supergroup) left out of the fit, next to the in-sample score |
| `ra07_horizon_check.py` | T17 | x at 32,000 periods for the 48 orbits of N2 and N3 followed that long |
| `ra08_figures.py` | F1 to F7 | figures (PNG) |

## The analysis sample

In-scope orbits (`role == in_scope`) measured over 2,000 periods with a stored predicted radius and rho_50 inside the ladder: 1,009 orbits in eight family groups (G01 245, G02 122, G03 151, G05 150, G06 117, G07 96, G08 64, G09 64). The 11 hierarchical members of N2 with a radius inside the ladder are reported apart (T01) and enter nothing else. Percentiles are by linear interpolation (pandas default). Intervals are 95 % percentile intervals from 2,000 resamples of orbits.

## Files of campaign 1 that are read (all under `results/`, none sealed)

- `results/110_round3_test/test_run/<A, D, C2, L, H, U>/share_curves.csv` and `results/137_round4_test/test_run/<K, U4, N2, N3>/share_curves.csv` (counts by kind of neighbour and level shift per distance);
- `results/137_round4_test/test_run/<K, U4, N2, N3>/orbit_table.csv` and `results/132_round4_rule/dev_per_orbit.csv` (check T00 only);
- `results/137_round4_test/test_run/<N2, N3>/prep.jsonl` (turns per period, pair-distance ranges, labels) and `neighbours.jsonl` (how each stored neighbour ended, stored excursion and linear excursion).

## What was computed here that the table lacks

Nothing is computed from an orbit. From stored records: (a) the largest whole number of revolutions per period of N2 and N3 orbits, read from `given.build.turns_body1_minus_theta` and `turns_pair23_minus_theta` of the preparation rows; (b) the smallest and largest distance of each pair from `given.build.pair_distance_range`; (c) counts of stored neighbour records by `status`, `event_pair` and MEGNO, and the ratio of the stored excursion to three times the stored linear excursion; (d) rho_50 with the "near" condition of label v2 switched off, from the stored column `n_regular_off`, by the rho_50 rule of campaign 1.

## Faults found in the development table

None. T00 compares 52,843 cells in 155 column checks; the largest relative difference is 0. In 200 cells (40 linearly unstable orbits of K, U4, N2, N3; columns P_R, P_V, rho_geo, rho_res, rho_S2) campaign 1's table holds 0 and the development table is empty; `COLUMNS.md` says so ("Empty unless `prediction_kind` is `radius`").

## What was tried (count)

- 30 columns for strata (T02); 76 stored quantities against three targets in each of eight groups (T06, 470 quantity-and-group rows); 9 quantities of the light pair (T14).
- 4 normalisations of the cap (T18); 6 sets of regressors for three targets in N2 and N3 (T19); 7 targets against the light mass share in each group (T05); 3 label fits, each scored four ways (T07).
- 11 variants of the rule under two groupings (T15, T16), six of them with one fitted constant.
- About ten further one- and two-regressor fits were looked at in a scratch folder and not kept; no number from them is quoted.
- Choices: two measures of steepness, two noise models, two definitions of "just above the radius" (the upper rung of the crossing pair; that rung and the next), the hierarchical members of N2 left out.

## Campaign 1 untouched

After the last run: `find ../../../rf-influence-v1 -newer ../../CHARTER.md -type f` gives nothing, and `shasum -a 256 -c FOLDER_MANIFEST_round4.sha256` in campaign 1's folder gives 7,194 of 7,194 lines OK.
