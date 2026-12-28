# Experiment 005: checks of the theory of the regular region on the development table

*Campaign 2, phase 0, lens "theory". Written 28 December 2026 by an AI research agent (Claude). **DEVELOPMENT work: every orbit was measured in campaign 1, and nothing computed here is a test result.** No claim of novelty. The theory is in `notes/01_theory_of_the_regular_region.md`; the findings, with every number and its file, in `results/005_theory_checks/REPORT.md`.*

## Run

    ./run_all.sh

About 2 minutes on one core. It uses the Python of campaign 1 (`../../../rf-influence-v1/.env/bin/python -B`, with `PYTHONDONTWRITEBYTECODE=1` and `RFI_UNSEAL_LOCKBOX` unset) for its packages only: **no code of campaign 1 is imported**, no file is written outside `results/005_theory_checks/` (matplotlib's font cache goes to the system temporary folder), no sealed file is opened, and **no neighbour is integrated**. A step refuses any path that contains `/sealed/`.

## What each step does

| Step | Reads | Writes | What it computes |
|---|---|---|---|
| `step0_orbit_geometry.py` | preparation rows of campaign 1 (`orb.state0`, masses, period) for the 1,020 orbits | `orbit_geometry.csv` | integrates each stored reference orbit once over one period (scipy DOP853, rtol 1e-11) and takes the smallest distance of each pair of bodies; from it the mass-metric distance to collision `rho_coll`. Check: smallest distance equals the stored `d_min` to 6e-7; closure 8e-9. This is the only quantity computed from orbits |
| `step1_features.py` | `dev_orbits.csv`; `twist.divisor_table` of the preparation rows | `features.csv` | closed-form radii from stored numbers: torsion reach per line and its minimum over orders 4, 6, 8; strength radius; resonant-normal-form radius; rho_h2, rho_h3; torsion measures |
| `step2_scores.py` | the above | `scores_summary.csv`, `scores_by_group.csv`, `scores_meta.json` | 26 radii against rho_50, in sample and with whole family groups left out, for 8 groups and for 5 supergroups |
| `step2b_two_term.py` | the above | `two_term_summary.csv`, `two_term_by_group.csv`, `two_term_within_group.csv` | 5 log-linear models with groups left out; shuffle null (500) for the second term |
| `step3_family_differences.py` | the above | `family_differences.csv`, `cap_constant_by_group.csv`, `mass_scaling.csv` | where N2 and N3 differ from the seen families; the constant each group wants in c / E_perp; slopes on the light-mass share |
| `step4_horizon_laws.py` | `dev_horizon.csv` | `horizon_counts.csv`, `horizon_laws.csv` | four time laws fitted to the counts of regular neighbours at 2,000 to 32,000 periods |
| `step5_model_islands.py` | nothing | `model_islands.json` | separatrix action over linear-twist action for a pendulum and a cubic well |
| `step6_figures.py` | the above | `figures/fig1..fig5 *.png` | the five figures |
| `step7_table_checks.py` | `dev_orbits.csv`; `orbit_table.csv`, `predictions.csv`, `prep.jsonl` of the round-4 test sets; `dev_per_orbit.csv` of experiment 132 | `table_checks.json` | compares the columns this experiment relies on with the files of campaign 1 (largest relative difference found: 0) |
| `step8_small_numbers.py` | `dev_orbits.csv`, `dev_share_curves.csv`, `prep.jsonl` and `timing.csv` of the round-4 test sets | `small_numbers.json` | label ranges, share regular at the smallest distance, stored CPU times, two identities of the note |

`theory_lib.py` holds the shared functions (selection of rows, the list of lines of step R4-7 of campaign 1's rule text, the reach radius, the scoring with groups left out). `log_step*.txt` in the results folder hold the printed output of each step; `SHA256.txt` the checksums of the tables.

## Rows

1,020 orbits: `dev_orbits.csv` rows with `P_R` not empty, `rho50_code` = 0 and `n_periods` = 2000 (in scope, measured over 2,000 periods, radius inside the ladder). Groups: `family_group` (8 with such rows) and `family_supergroup` (5).

## What was tried

Everything that was scored is in the scripts; nothing was removed after its score was seen.

- **31 formulas.** 20 radii with at most one multiplicative constant and 4 of the form min(base, c x second), listed in `step2_scores.py` before any score was read; 2 more of the second form (`cap_dmin`, `cap_rmax`) added after step 3 and marked so in the script; 5 log-linear models in `step2b_two_term.py`, first run in a scratch script and then kept unchanged.
- **19 features** in `features.csv` or formed in `step2_scores.table`: `T_reach{4,6,8}_{all,V}`, `T_sep`, `T_str4_V`, `T_rnf4_all`, `T_rnf4_V`, `rho_h2`, `rho_h3`, `rho_delta4`, `rho_coll`, `sqrt_mu_light`, `cap_dmin`, `cap_rmax`, and two not scored (`tw_norm`, `tau_hat_norm`). `T_reach6_all` and `T_reach8_all` are formed and not scored.
- **Choices.** One selection of rows. Two groupings. Medians, equal weight per group. For min(base, c x second): c on a grid of 121 values of log10 c from -1.5 to 1.5, minimising the mean over training groups of the median absolute x. Four time laws. 13 quantities regressed on the light-mass share in three groups, alone and with the family's labels.
- **Looked at in scratch scripts and not kept**: the closed-form reach with campaign 1's fractions against the stored `rho_geo` and `rho_res` (rank correlation 0.988; group medians of the log ratio from -0.21 to +0.19); medians of the stored rule columns per group; x of `rho_res` on the Lagrange group by bands of eccentricity; the most frequent binding lines per group.

## Figures

| File | Axes in words |
|---|---|
| `fig1_x_by_group.png` | across: log10 of measured radius over predicted radius; down: family group; four panels for four predicted radii |
| `fig2_cap_constant_vs_light_mass.png` | across: share of the two light masses in the total mass; up: measured radius times E_perp; one panel per group of one heavy and two light bodies |
| `fig3_next_terms_and_cap_by_group.png` | across: measured radius over rho_h2 (left), cap over rho_res (right); down: family group |
| `fig4_horizon_laws.png` | across: horizon in periods; up: neighbours regular over that horizon as a share of those regular over 2,000 periods; four fitted laws |
| `fig5_rho50_vs_rho_res.png` | across: rho_res; up: measured radius rho_50; one panel per family group |

## Known limits

See `REPORT.md`, sections 4 and 5. In short: development data only; the resonant-normal-form radius uses the largest stored monomial per line as a stand-in for the resonant coefficient; the closed-form reach uses the mean ray, not campaign 1's cloud; no independent review of the scripts.
