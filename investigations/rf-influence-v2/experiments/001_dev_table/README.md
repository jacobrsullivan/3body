# Experiment 001: the development table of campaign 2

*28 December 2026. Written by an AI agent (Claude, task label `dev-table`) for the coordinator of campaign 2. Not reviewed by a mathematician or a statistician. No claim of novelty is made.*

**Status: DEVELOPMENT DATA.** The tables hold orbits that campaign 1 (`../../../rf-influence-v1/`) measured. Nothing found on them is a test result. Every measured quantity is "regular over N periods" under label v2 of campaign 1, with N in the column `n_periods`.

## What it does

`build_table.py` reads stored result files of campaign 1 and writes the one development table of campaign 2:

| File (in `../../data/dev_table/`) | Content |
|---|---|
| `dev_orbits.csv` | one row per measured orbit of a set: identity, family and family group, role, masses, period, the family's labels, linear stability quantities, every stored ingredient of the round-4 rule and of the round-3 candidates, the measured rho_50 with its code and ladder, x_R and x_V, and the path and SHA-256 of the files each group of values came from |
| `dev_share_curves.csv` | per orbit, measurement, horizon and distance: neighbours sampled and neighbours regular |
| `dev_horizon.csv` | per orbit followed beyond 2,000 periods: rho_50 and counts at each stored horizon |
| `COLUMNS.md` | every column, its origin (stored or arithmetic), and the columns that are empty for whole sets |
| `SOURCES.md` | sets, family groups and what is uncertain about them, what was computed here, points found while building, the source files with their SHA-256 |
| `SHA256.txt` | checksums of the five files above, of the script and of `checks.json` |

In this folder: `build_table.py`; `SOURCES_TEMPLATE.md` (the prose of `SOURCES.md`; the script fills in three tables and two counts); `checks.json` (every check, written by the script).

## How to run

One command, from any folder. The Python of campaign 1 is used read-only because it has pandas and pyarrow (the master table of experiment 104 stores its share curves as parquet); no module of campaign 1 is imported and no bytecode is written.

```
env -u RFI_UNSEAL_LOCKBOX PYTHONDONTWRITEBYTECODE=1 ../../../rf-influence-v1/.env/bin/python -B build_table.py
```

About 2 seconds on one core (measured once). The script writes no time stamp; two runs give the same bytes (compared on 28 December 2026 with `shasum -a 256`, section "Checks").

## Guards

- The script stops if `RFI_UNSEAL_LOCKBOX` is set.
- Every file is opened through one function that refuses any path outside `results/` of campaign 1 and any path with a `sealed` or `raw` folder in it, and that records the SHA-256 of the file.
- Nothing is written under campaign 1.
- Nothing is computed on an orbit. Arithmetic on stored columns is listed in `SOURCES.md`, section 4; the one piece that is more than a ratio or a logarithm is rho_50 from stored counts for 325 rows that have no stored value, by the rule of campaign 1, which gives the stored value on every row that has one.

## Checks (all in `checks.json`)

| Check | Outcome |
|---|---|
| Rows of the round-4 test sets K, U4, N2, N3 against 40, 40, 84, 80 | equal |
| Rows of the round-4 pilots N1, N2, N3 against 2, 20, 18 | equal |
| Rows of the round-3 test sets A, D, C2, L, H, U against the frozen tables (208, 128, 96, 80, 65, 80) | equal |
| The 855 in-scope development orbits: per set against `r4_dev.py`; every key of `dev_per_orbit.csv` used once | equal; yes |
| rho_50 and code of the 855 against `dev_per_orbit.csv` | 855 compared, largest relative difference 0, no code differs |
| The round-3 primary and E_perp of the 855 against `reg_P`, `reg_E_perp` of `dev_per_orbit.csv` | largest relative difference 0 |
| rho_50 formed again from the share counts against the stored value, every row with both | 1,456 compared, none differs (largest relative difference 6.7e-16) |
| rho_50 of the 32 in-scope round-4 pilot orbits from counted labels against `ladder_result.json` | largest relative difference 0 |
| Median x_R, x_V of the deciding orbits against `LOGBOOK.md` entry 42 of campaign 1 | N2 +0.2638, +0.2782 (logbook +0.264, +0.278); N3 +0.2292, +0.2440 (+0.229, +0.244); K -0.0966, +0.0154 (-0.097, +0.015) |
| Cap is the predicted radius, N2 | 54 (R), 47 (V) of 64, as entry 42 |
| Horizon part of round 4: 48 orbits; smaller / equal / larger; median change; net losses | 31 / 16 / 1; -0.0143 dex; 88 and 54, as entry 42 |
| Development horizon run of experiment 130: 16 orbits | 13 / 3 / 0; -0.0172 dex; 45 and 28, as entry 25 and S8 |
| Linearly unstable rows of rounds 1 to 3 against the 446 of S9 | 446 |
| Sealed predictions of round 4 (`predictions.csv`) against `orbit_table.csv`, 11 columns | no cell differs |
| Stored `turns_min` against `n_periods` x `angle_min` | 784 compared, none differs |
| Duplicate ids | none; no record id occurs in two sets |
| Per-row source checksums against the files (checked by a second script, not the builder) | 77 files, none differs |

## What was not checked

- The meaning and units of stored columns were taken from the documents of campaign 1 and not derived again (for example `relative_rotation`, `u_scale`).
- No value was compared with a raw neighbour record, except the label words of the round-4 pilots, which are counted here. The share curves are those of the tables of campaign 1.
- The identity of roadmap_case1 with the retrograde hierarchical family (the reason for the supergroup) is taken from the logbook of campaign 1.
- `results/115_lagrange_verify/horizon_8000.csv` and the rehearsal folders were not compared with the files used.
- The table was not read by a second agent.

## Notes for whoever builds a fresh test list in campaign 2

The record ids of every measured orbit of campaign 1 are in `dev_orbits.csv` (column `orbit_id`); campaign 1 kept the ids of its round-3 test orbits out of its own development files. All of them are development orbits now, and a fresh list must exclude them, together with the unmeasured candidates and stand-ins named in `SOURCES.md`, section 5, point 10, on which orbit quantities and predicted radii were computed.
