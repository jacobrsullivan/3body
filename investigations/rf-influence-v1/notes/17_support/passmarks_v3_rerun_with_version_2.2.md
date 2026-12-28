**DEVELOPMENT PHASE. A rerun, not the file on record.** Made on 26 December 2026 after the last check before the freeze (`notes/17_prefreeze_response.md`, finding coldread-F2) by running `experiments/112_round3_stats/st07_repair_passmarks.py` unchanged with version 2.2 of the analysis script and with its output folder pointed at a scratch folder. The file on record, made with version 2.1, is `results/112_round3_stats/passmarks_v3.md`; it was not overwritten. Two figures differ from it, each by 0.001: set A, two-stage draw, bar A1 (0.958 here, 0.957 on record) and the upper end of the product over the eleven bars (0.731 here, 0.730 on record). Nothing here is a test result.

# Experiment 112: pass marks after the adversarial reviews (DEVELOPMENT PHASE, EXPLORATORY)

Written by `experiments/112_round3_stats/st07_repair_passmarks.py` with `r3_analyse.py` (r3_analyse 2.2). Label v2. P = PE = min(rho_geo, 1.41 / E_perp); C0 = one radius refitted on every simulated sample; C3 = one radius fixed from development data; 'P shuffled' = the predictions of P permuted among the orbits of the sample.
Every simulated sample is drawn from development orbits, so every probability assumes that fresh orbits behave like the development orbits of the family. 'Two-stage draw': the development pool is resampled with replacement before the sample is drawn, so that the uncertainty of the development estimate enters.

## Set D: the three bars D1, D2 and D3

Development values on the 26 in-scope orbits of R3. Stored radii: half width of log10 rho_50 0.155; x of P: median -0.085, half width 0.085, ratio 0.546. Centres refitted (common exponent 5.25, range 4.75 to 5.75; median shift +0.017 dex): half width of log10 radius 0.129; x of P: median -0.050, half width 0.069, ratio 0.537.

Bars: D1 abs(median x) of P at most 0.15; D2 half width of x of P at most 0.14; D3 half width of x of P at most 0.80 times the half width of log10 rho_50 of the same orbits. Probability that the bar is met, 96 in-scope orbits per sample:

| ladder and model | draw | in the place of P | D1 | D2 | D3 | D1 and D2 (the bars before the repair) | all three | median of the ratio of D3 |
|---|---|---|---|---|---|---|---|---|
| stored rungs and shares (16 neighbours) | plain | P | 1.000 | 0.997 | 0.997 | 0.997 | 0.997 | 0.568 |
| stored rungs and shares (16 neighbours) | plain | P shuffled | 0.998 | 0.000 | 0.000 | 0.000 | 0.000 | 1.213 |
| stored rungs and shares (16 neighbours) | plain | C0 in the place of P | 0.743 | 0.005 | 0.000 | 0.005 | 0.000 | 1.000 |
| stored rungs and shares (16 neighbours) | plain | C3 in the place of P | 0.805 | 0.005 | 0.000 | 0.005 | 0.000 | 1.000 |
| stored rungs and shares (16 neighbours) | two-stage | P | 0.998 | 0.909 | 0.890 | 0.909 | 0.878 | 0.567 |
| stored rungs and shares (16 neighbours) | two-stage | P shuffled | 0.950 | 0.030 | 0.002 | 0.029 | 0.001 | 1.186 |
| stored rungs and shares (16 neighbours) | two-stage | C0 in the place of P | 0.636 | 0.133 | 0.000 | 0.099 | 0.000 | 1.000 |
| stored rungs and shares (16 neighbours) | two-stage | C3 in the place of P | 0.653 | 0.133 | 0.000 | 0.101 | 0.000 | 1.000 |
| test ladder, model of step 4: centre = stored radius, exponent 4.7 | plain | P | 1.000 | 0.998 | 0.986 | 0.998 | 0.986 | 0.611 |
| test ladder, model of step 4: centre = stored radius, exponent 4.7 | plain | P shuffled | 1.000 | 0.000 | 0.000 | 0.000 | 0.000 | 1.227 |
| test ladder, model of step 4: centre = stored radius, exponent 4.7 | plain | C0 in the place of P | 1.000 | 0.009 | 0.000 | 0.009 | 0.000 | 1.000 |
| test ladder, model of step 4: centre = stored radius, exponent 4.7 | plain | C3 in the place of P | 0.809 | 0.009 | 0.000 | 0.009 | 0.000 | 1.000 |
| test ladder, model of step 4: centre = stored radius, exponent 4.7 | two-stage | P | 0.997 | 0.934 | 0.880 | 0.932 | 0.870 | 0.603 |
| test ladder, model of step 4: centre = stored radius, exponent 4.7 | two-stage | P shuffled | 0.959 | 0.015 | 0.000 | 0.015 | 0.000 | 1.199 |
| test ladder, model of step 4: centre = stored radius, exponent 4.7 | two-stage | C0 in the place of P | 0.999 | 0.143 | 0.000 | 0.143 | 0.000 | 1.000 |
| test ladder, model of step 4: centre = stored radius, exponent 4.7 | two-stage | C3 in the place of P | 0.682 | 0.143 | 0.000 | 0.107 | 0.000 | 1.000 |
| test ladder, centres refitted, common exponent 5.25 | plain | P | 1.000 | 1.000 | 0.973 | 1.000 | 0.973 | 0.646 |
| test ladder, centres refitted, common exponent 5.25 | plain | P shuffled | 1.000 | 0.044 | 0.000 | 0.044 | 0.000 | 1.286 |
| test ladder, centres refitted, common exponent 5.25 | plain | C0 in the place of P | 1.000 | 0.944 | 0.000 | 0.944 | 0.000 | 1.000 |
| test ladder, centres refitted, common exponent 5.25 | plain | C3 in the place of P | 0.974 | 0.944 | 0.000 | 0.919 | 0.000 | 1.000 |
| test ladder, centres refitted, common exponent 5.25 | two-stage | P | 0.999 | 0.993 | 0.853 | 0.992 | 0.851 | 0.631 |
| test ladder, centres refitted, common exponent 5.25 | two-stage | P shuffled | 0.998 | 0.167 | 0.002 | 0.166 | 0.000 | 1.260 |
| test ladder, centres refitted, common exponent 5.25 | two-stage | C0 in the place of P | 1.000 | 0.798 | 0.000 | 0.798 | 0.000 | 1.000 |
| test ladder, centres refitted, common exponent 5.25 | two-stage | C3 in the place of P | 0.838 | 0.798 | 0.000 | 0.681 | 0.000 | 1.000 |

For C0 and C3 the ratio of D3 is 1 on every sample, by construction: no single radius can meet D3.

## Rules with no skill, plain and two-stage draw (sets A, C2, L, H)

Probability that each bar, and every bar of the set, is met when something else stands in the place of P.

| set and pool | draw | in the place of P | bars | all bars of the set |
|---|---|---|---|---|
| A (opened family, by band) | plain | P | A1 0.997; A2 1.000; A3 1.000 | 0.997 |
| A (opened family, by band) | plain | P shuffled | A1 0.000; A2 0.947; A3 0.000 | 0.000 |
| A (opened family, by band) | plain | C0 in the place of P | A1 0.000; A2 0.197; A3 0.000 | 0.000 |
| A (opened family, by band) | plain | C3 in the place of P | A1 0.000; A2 0.965; A3 0.000 | 0.000 |
| A (opened family, by band) | two-stage | P | A1 0.958; A2 1.000; A3 0.996 | 0.954 |
| A (opened family, by band) | two-stage | P shuffled | A1 0.000; A2 0.938; A3 0.000 | 0.000 |
| A (opened family, by band) | two-stage | C0 in the place of P | A1 0.000; A2 0.229; A3 0.000 | 0.000 |
| A (opened family, by band) | two-stage | C3 in the place of P | A1 0.000; A2 0.847; A3 0.000 | 0.000 |
| C2 (R4, 42 in scope, stored ladder) | plain | P | C2-1 1.000; C2-2 0.993 | 0.993 |
| C2 (R4, 42 in scope, stored ladder) | plain | P shuffled | C2-1 0.996; C2-2 0.010 | 0.010 |
| C2 (R4, 42 in scope, stored ladder) | plain | C0 in the place of P | C2-1 0.531; C2-2 0.000 | 0.000 |
| C2 (R4, 42 in scope, stored ladder) | plain | C3 in the place of P | C2-1 0.986; C2-2 0.000 | 0.000 |
| C2 (R4, 42 in scope, stored ladder) | two-stage | P | C2-1 0.999; C2-2 0.912 | 0.912 |
| C2 (R4, 42 in scope, stored ladder) | two-stage | P shuffled | C2-1 0.985; C2-2 0.007 | 0.007 |
| C2 (R4, 42 in scope, stored ladder) | two-stage | C0 in the place of P | C2-1 0.640; C2-2 0.000 | 0.000 |
| C2 (R4, 42 in scope, stored ladder) | two-stage | C3 in the place of P | C2-1 0.904; C2-2 0.000 | 0.000 |
| L (all 55 Lagrange development orbits) | plain | P | L1 1.000; L2 0.995 | 0.995 |
| L (all 55 Lagrange development orbits) | plain | P shuffled | L1 0.979; L2 0.001 | 0.001 |
| L (all 55 Lagrange development orbits) | plain | C0 in the place of P | L1 0.344; L2 0.000 | 0.000 |
| L (all 55 Lagrange development orbits) | plain | C3 in the place of P | L1 0.974; L2 0.000 | 0.000 |
| L (all 55 Lagrange development orbits) | two-stage | P | L1 1.000; L2 0.957 | 0.957 |
| L (all 55 Lagrange development orbits) | two-stage | P shuffled | L1 0.967; L2 0.001 | 0.001 |
| L (all 55 Lagrange development orbits) | two-stage | C0 in the place of P | L1 0.481; L2 0.000 | 0.000 |
| L (all 55 Lagrange development orbits) | two-stage | C3 in the place of P | L1 0.851; L2 0.000 | 0.000 |
| L (the 24 not used for tuning) | plain | P | L1 1.000; L2 0.851 | 0.851 |
| L (the 24 not used for tuning) | plain | P shuffled | L1 0.981; L2 0.000 | 0.000 |
| L (the 24 not used for tuning) | plain | C0 in the place of P | L1 0.310; L2 0.000 | 0.000 |
| L (the 24 not used for tuning) | plain | C3 in the place of P | L1 0.776; L2 0.000 | 0.000 |
| L (the 24 not used for tuning) | two-stage | P | L1 0.998; L2 0.718 | 0.718 |
| L (the 24 not used for tuning) | two-stage | P shuffled | L1 0.950; L2 0.000 | 0.000 |
| L (the 24 not used for tuning) | two-stage | C0 in the place of P | L1 0.507; L2 0.000 | 0.000 |
| L (the 24 not used for tuning) | two-stage | C3 in the place of P | L1 0.523; L2 0.000 | 0.000 |
| H (53 hier114 development orbits) | plain | P | H1 1.000 | 1.000 |
| H (53 hier114 development orbits) | plain | P shuffled | H1 1.000 | 1.000 |
| H (53 hier114 development orbits) | plain | C0 in the place of P | H1 1.000 | 1.000 |
| H (53 hier114 development orbits) | plain | C3 in the place of P | H1 1.000 | 1.000 |
| H (53 hier114 development orbits) | two-stage | P | H1 1.000 | 1.000 |
| H (53 hier114 development orbits) | two-stage | P shuffled | H1 0.999 | 0.999 |
| H (53 hier114 development orbits) | two-stage | C0 in the place of P | H1 1.000 | 1.000 |
| H (53 hier114 development orbits) | two-stage | C3 in the place of P | H1 1.000 | 1.000 |

## All bars of a set, and of the five sets from seen families (two-stage draw)

| set | probability that P meets every bar of the set |
|---|---|
| A | 0.954 |
| D (stored ladder) | 0.878 |
| D (test ladder, model of step 4) | 0.870 |
| D (test ladder, centres refitted) | 0.851 |
| C2 | 0.912 |
| L (all 55) | 0.957 |
| L (the 24) | 0.718 |
| H | 1.000 |

All eleven bars of the five sets A, D, C2, L and H: 0.532 to 0.731 (the range is over the three models of D and the two pools of L). The product assumes independent sets; the sets are not independent (the family of D is a slice of the family of H), so the figure is a guide and not a probability with a known error.

