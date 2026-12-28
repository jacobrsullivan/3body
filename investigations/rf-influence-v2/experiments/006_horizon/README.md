# 006_horizon: what the longer runs of campaign 1 say about a limit as the horizon grows

*Phase 0 of campaign 2, lens "horizon". Written 28 December 2026 by an AI research agent (Claude) for the coordinator. DEVELOPMENT DATA ONLY: every orbit and neighbour read here was measured in campaign 1, and nothing found here is a test result. No neighbour was integrated. Not reviewed by a mathematician or a statistician. No claim of novelty.*

The report is `../../results/006_horizon/REPORT.md`.

## One command

```sh
sh experiments/006_horizon/run_all.sh
```

About 30 seconds on one process. It needs campaign 1's Python environment (`../rf-influence-v1/.env`: numpy, pandas, scipy, matplotlib) and starts every script as `env -u RFI_UNSEAL_LOCKBOX PYTHONDONTWRITEBYTECODE=1 .../python -B`, so nothing is written under campaign 1. No sealed folder is opened (`hlib.guard_path` refuses a path that holds `/sealed/`). The only code imported from campaign 1 is `experiments/100_label_repair/label_v2.py` (the label, pure functions). Output goes to `results/006_horizon/`, with one log per script and `SHA256.txt`. Two runs give the same tables byte for byte (seeds are fixed in the scripts).

## Scripts

| Script | What it does |
|---|---|
| `hlib.py` | paths, the guard, a copy of campaign 1's rule for reading rho_50 from a share curve, the place bands, the list of four duplicate orbit-runs, the loader |
| `h01_neighbours.py` | reads the raw neighbour records of the long runs (round-4 horizon part; experiment 130; the rehearsal of the round-4 pipeline; the round-3 second measurement) and applies label v2 at every horizon stored; checks against `horizon_neighbours.csv` of campaign 1 and against the development table |
| `h02_shares_losses.py` | share curves against the horizon; losses per step; causes; the horizon-dependent terms of the label; campaign 1's numbers formed again |
| `h03_laws.py` | six laws for the cumulative net loss, fitted by Poisson likelihood; intervals by resampling orbits; predictions for 128,000 and 10^6 periods and the limit; scores with whole family groups left out |
| `h04_where_who.py` | losses by place; per-orbit losses and 14 features; a forward look from MEGNO of the neighbours still regular |
| `h05_design.py` | costs from the stored CPU times; expected counts under each law; simulated interval on the ratio of successive losses. **Designs a measurement; runs none** |
| `h06_figures.py` | six figures (PNG) |
| `h07_check.py` | the counts by a second route (development table alone), and the widest pool to 8,000 periods |

## Pools

- **R4**: the 48 orbits of N2 and N3 of campaign 1's round-4 horizon part.
- **pool32**: the 67 distinct orbits followed to 32,000 periods: R4, the 16 of experiment 130, and 3 of the 4 rehearsal orbits. One rehearsal orbit (`H|hier114-T0000`) is the same orbit with the same neighbours as a row of experiment 130 and is dropped.
- **pool8**: pool32 and the round-3 second measurement to 8,000 periods (41 of its 44 orbits; 3 are in pool32 already): 108 orbits, of which 32 are out-of-scope short-horizon orbits of set D.

Family groups G01 to G10 and supergroups are those of `data/dev_table/dev_orbits.csv`.

## Tables in `results/006_horizon/`

| File | Rows | Key columns |
|---|---|---|
| `neighbours_long.csv` | one neighbour of a long run (21,920) | `run` (R4, E130, REH, R3), `uid`, `rho`, `k`, `label_<h>` (word of label v2 at horizon h), `megno_<h>`, `lnd_<h>`, `exc_<h>`, `lin_<h>`, `span_<h>`, `energy_<h>`, `src_<h>` (long or main record), `status_long`, `t_end_long`, `cpu_*` |
| `share_by_distance.csv` | orbit-run x distance | `n`, `n_regular_<h>`, `rho_over_rho50_2000`, `place`, `dup` |
| `orbit_horizon.csv` | orbit-run | `rho50_<h>`, `code_<h>` (formed here on the planned distances), `n_regular_<h>`, `n_regular_<h>_<a,b,c,d>` (by place), `dlog_*`, `net_*` |
| `pooled_share_by_place.csv` | pool x band | `n_at_<h>`, `n_regular_<h>` |
| `loss_steps.csv` | pool x step x place | `regular_at_start`, `lost`, `gained`, `net`, `lost_to_<word>` |
| `causes.csv` | pool x fate | what became of every neighbour regular at 2,000 periods |
| `lyapunov_times.csv` | lost neighbour | `detected_at`, `lyapunov_time_periods` = last horizon / (2 x MEGNO there), `detected_over_lyapunov_time` |
| `label_horizon_terms.csv` | pool x horizon | counts per label word, energy errors, MEGNO of regular neighbours, the "near" ratio, spans |
| `laws_fit.csv` | pool x window x law | `net_losses_per_doubling`, `expected`, `shape` with interval, `deviance`, `degrees_of_freedom` |
| `laws_predictions.csv` | pool x window x law x horizon (128000, 1000000, limit) | `extra_dlog_after_32000`, `total_dlog_from_2000` with intervals, `factor_on_rho50_at_2000` |
| `laws_leave_group_out.csv` | pool x window x grouping x law | `deviance_in_sample_shape`, `deviance_shape_from_other_groups` |
| `laws_radius_direct.csv` | pool x law | laws fitted to the mean change of log10 rho_50 directly |
| `place_rates.csv` | pool x place | rates per doubling, ratio of successive doublings with interval |
| `orbit_losses.csv` | orbit-run | losses on the edge distances and the 14 features `f01` to `f14` |
| `who_loses.csv` | target x grouping x feature | deviances in sample and with groups left out; rank correlations |
| `megno_forecast.csv` | pool x step x MEGNO band | observed losses by band; forecasts |
| `design_costs.csv` | pool x zone | stored CPU hours to 32,000 periods; estimates to 128,000 and 512,000 |
| `design_expected_counts.csv` | pool x law | expected net losses of the next two fourfold steps |
| `design_power.csv` | pool x design x law assumed true | simulated ratio and interval |
| `h0*_*.json` | | the numbers quoted in the report, by key |

## Things a reader should know

1. `orbit_horizon.csv` forms rho_50 on the planned distances only. For one orbit of experiment 130 (`C2|liliao_large:roadmap_case2:14.0000_4.8000`) the crossing at 1,000 and 2,000 periods lies above the planned distances (code +1 here); campaign 1 read the next distance from the main records, and `h03_laws.py` uses that stored value for the radius at 2,000 periods.
2. The label at 1,000 periods of the round-4, rehearsal and round-3 neighbours comes from the main records of the same neighbours (`src_1000` = main). The distances were planned from the share curve at 2,000 periods, so the step from 1,000 to 2,000 is not on the same footing as the later steps.
3. The Lyapunov time in `lyapunov_times.csv` uses "time-averaged MEGNO of chaotic motion grows like N / (2 T_L)", which I state from memory, not checked against a source.
4. Counted choices: 6 laws x 2 windows x 3 pools x 2 targets; 14 features x 2 targets as single-feature models, 2 groupings; 5 MEGNO bands and 2 MEGNO thresholds; 7 laws x 5 designs in the simulation. No formula was kept or dropped after seeing a score; all are in the tables.
