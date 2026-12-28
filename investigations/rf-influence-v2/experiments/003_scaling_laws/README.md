# Experiment 003: classical scalings with the mass ratio (campaign 2, phase 0)

*Written 28 December 2026 by an AI agent (Claude), label "scaling-laws". DEVELOPMENT DATA: every
orbit here was measured in campaign 1; nothing found here is a test result. No claim of novelty.
Statements about the literature are from memory and were not checked.*

## One command

```
sh experiments/003_scaling_laws/run_all.sh
```

Run from the folder of campaign 2 (`rf-influence-v2`) or from anywhere; about 2 minutes on 2
processes. It uses the Python of campaign 1 (`../rf-influence-v1/.env/bin/python -B`, with
`PYTHONDONTWRITEBYTECODE=1` and `RFI_UNSEAL_LOCKBOX` unset), reads campaign 1 only (the JSON-lines
files that column `src_orbit` of the development table names), and writes only under
`results/003_scaling_laws/`. No neighbour is integrated, nothing of campaign 1 is imported or run,
no sealed file is opened (the script refuses a path that holds the name of a sealed subset), and no
git command is used. Two runs give the same bytes for every CSV (seed 20261228).

## Steps

| Script | What it does | Output (under `results/003_scaling_laws/`) |
|---|---|---|
| `s1_orbit_features.py` | Integrates each of the 1,112 in-scope REFERENCE ORBITS over one period (scipy DOP853, rtol 1e-12, 2,048 samples; no neighbour) and forms classical two-body quantities | `orbit_features.csv` |
| `s2_exponents.py` | Least squares of log10 rho_50 on log10 of mass ratios, within and across family groups; 95 % intervals from 4,000 resamples of orbits | `exponents.csv`, `scale_check.csv`, `log_s2.txt` |
| `s3_candidates.py` | 61 candidates `rho = c x (mass ratio)^p x f^s` and one constant, scored in sample and with whole family groups left out | `candidates_list.csv`, `candidates_scores.csv`, `candidates_summary.csv`, `candidates_vs_rule_intervals.csv`, `log_s3.txt` |
| `s4_figures.py` | Five figures (PNG) | `fig1_...png` to `fig5_...png` |
| `s5_checks.py` | Checks against campaign 1's reported counts and stored scales | `checks.json` |
| `sl_common.py` | Loading, derived columns, near pairs, best single radius | |

## Quantities computed here (`orbit_features.csv`, one row per `uid`)

Bodies are ranked by mass: h (heaviest), m (middle), l (lightest).

- `closure_here`: largest component of (state after one period, turned back by `relative_rotation`
  taken in radians) minus the starting state. At most 1.3e-7 (2.1e-9 outside devR2b), which also
  shows that the stored `relative_rotation` is in radians.
- `ell_here`, `d_min_here`, `r_max_here`: the scales of `rfi.neighbourhood.prepare_orbit`, formed
  again. `ell` agrees with the stored value to 3.4e-7. `d_min` agrees to 5.6e-5 outside the sets
  A, devA and devR2b; in those three the 2,048 samples miss close approaches (difference up to a
  factor 2.3), so pair minima of those sets are coarse here. The analysis uses the stored `d_min`.
- `r_hm_*`, `r_hl_*`, `r_ml_*`: smallest, largest and mean distance of each pair.
- Closest-pair split: the pair with the smallest mean separation is the "inner pair"
  (`inner_pair`), the third body the "outer" one. `rin_*`: separation of the pair; `rout_*`:
  distance of the third body from the pair's centre of mass; `a_in, e_in, a_out, e_out`: time means
  of the osculating two-body elements (inner: mass of the pair; outer: total mass); `sense`: +1
  when the two motions turn the same way.
- Heavy-centred elements of the two lighter bodies: `a_hm, e_hm, a_hl, e_hl`.

Derived in `sl_common.load` (not stored in a file): `mu_L` = (m_m + m_l) / M; `mu_min` = m_l / M;
`hier` = rout_min / rin_max; `hill_in` = rin_max / (rout_min x (m_pair / (3 m_third))^(1/3));
`dLL_RH` = r_ml_min / ((a_hm + a_hl) / 2 x ((m_m + m_l) / (3 m_h))^(1/3)); `conv_min` =
ell x sqrt(M / m_l) / d_min; `Y_peri` = a_out (1 - e_out) / a_in; `Y_crit_MA` =
2.8 [(1 + q_out)(1 + e_out) / sqrt(1 - e_out)]^(2/5) with q_out = m_third / m_pair. **The last
formula and the factor 0.7 used for a retrograde outer orbit are written from memory and were not
checked against a source.**

## Scoring (`s3_candidates.py`)

- Rows: in-scope orbits measured over 2,000 periods that have a predicted radius of campaign 1's
  rule: eight family groups, 1,010 orbits (the 12 hierarchical members of N2 are scored apart and
  never fitted on). Pilot orbits have no predicted radius and are not scored.
- Fit: least squares in log10 on the training orbits with a radius inside the ladder; each group
  weighted by 1 / its number of orbits.
- Schemes: `in_sample`; `group` (one of eight groups left out); `supergroup` (G02, G06, G07, G09
  leave together); `class_heavy_light` (fit on the other two of G05, G08, G09);
  `class_hierarchical` (fit on the other three of G02, G06, G07, G09);
  `fit_on_four_hierarchical_groups` (scored on the 12 hierarchical members of N2).
- Scores: median x = median log10(rho_50 / prediction) over radii inside the ladder; share of near
  pairs right as in `PROTOCOL_ROUND4.md` sections 2 and 8.3 of campaign 1 (censored radii enter with
  their coded value). Baselines: rule R and rule V of campaign 1 (no fit here), one constant radius
  fitted on the other groups, and C0, the best single radius of the scored group itself.
- `checks.json` shows that this scoring gives campaign 1's own counts for N2, N3, K and U4.

## Count of what was tried

- Formulas scored: 61 and one constant (`candidates_list.csv`). 57 were fixed before any left-out
  score was seen; 4 were added after seeing results: `IV:(Y_peri / Y_crit)^s` after a scatter plot,
  and the three `V:` forms after the regression of the rule's residual on the mass ratio.
- Mass variables: 5 looked at (mu_L, mu_min, mu_mid, m_l / m_m, sum m_i m_j / M^2), 2 used in
  candidates. Orbit-derived quantities: 14 looked at in rank correlations (among them two forms of
  the stability angles and two eccentricities that are not used further) and 2 more in a scatter
  plot (Y_peri / Y_crit and a Kepler period ratio); 14 used in candidates (10 simple ones, and
  hill_disp, hier_q, Y_margin and the radius P_R of campaign 1's rule).
- Regression models of `s2_exponents.py`: 12 kinds (A to K, with E2) on 17 samples and 6 pooled
  samples.
- Fitting choices made once and not varied: least squares in log10; equal weight per group;
  radii inside the ladder only; time means of osculating elements; 2,048 samples per period.
- Exploratory scripts (not needed to reproduce anything) are in the scratch folder
  `/private/tmp/claude-501/s/728465154207/scratchpad/v2phase0/scaling-laws/`.
