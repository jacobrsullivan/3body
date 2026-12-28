# Experiment 071: adversarial verification of the pilot (experiment 070)

Written 24 December 2026. Units: G = 1. Data tier: **development only** (`liliao_large`
`roadmap_case2` and `roadmap_case1`; `benchmarks`; `liliao_planar/equal695`), loaded through
`rfi.catalog.load`. No lock-box or validation subset was loaded, `RFI_UNSEAL_LOCKBOX` was never
set, and no script of the pilot was started on a lock-box name. Nothing in `src/rfi`, in the
pilot's folders, or in CHARTER, PROTOCOL or LOGBOOK was edited.

Every number below is **computed here** by the scripts of this folder unless tagged [pilot]
(copied from `experiments/070_regular_pilot/README.md`) or [read]. "Regular" always means
"regular for N periods at distance rho by the indicators of `rfi.neighbourhood`". Nothing is
rigorous: double precision, finite time, finite samples.

## 1. Purpose

The pilot's builder reported: "S_bin is one-sided (no linearly unstable orbit has Y = 1; 13 of
32 linearly stable ones have Y = 0), and the rho ladder, N and the drift test need protocol
decisions before a freeze." This experiment checks that report without trusting it: leaks,
correctness of stored values, every headline statistic, the interpretation, and whether the
scripts can serve another family. It also checks the pilot against the settings that
`PROTOCOL.md` (version 1.0 text, not yet frozen at the time of writing) takes from it.

## 2. Verdict in brief

1. **The pilot's numbers are right.** Every headline number recomputed from the raw JSONL with
   independent code agrees (section 5). The sample is a function of (labels, seed) and was
   re-drawn identically. 656 stored neighbour runs re-integrated here reproduce the stored
   labels, and the stored drift values bit for bit. Ten orbits re-measured with a different seed
   and 48 neighbours agree with the pilot within binomial intervals in 20 of 20 cells, and no Y
   changes. Margins agree between the pilot, labeller A re-run and labeller B. No leak was found.
2. **The interpretation needs three corrections.**
   - "13 of 32 linearly stable orbits have Y = 0" is a statement about the drift test at
     N = 2000. The same neighbours run to N = 8000 give a share of at least 0.9 for 6 of the 13
     (section 6.2). The pilot's reading "unresolved slow angle" is supported by this direct test
     for those 6; its count "3 orbits whose neighbours leave ... exactly these" is wrong (5
     orbits have S4 below the ladder), and the 2 orbits "flagged although the slow angle is
     resolved" also lose their drift flags by N = 8000.
   - By the pilot's own proposed minimum (20 orbits in each class of Y) the `roadmap_case2`
     test is uninformative: 19 orbits have Y = 1. The baseline comparison and H-graded are also
     below their proposed minima. The "Result in brief" does not say so.
   - "`departed` changed no Y and 26 labels; it is cheap to keep" holds only with the drift test
     on. With the drift test off, which is the label PROTOCOL.md version 1.0 adopts, `departed`
     decides 370 labels and 3 values of Y, among them the only linearly unstable orbit that
     would otherwise have Y = 1 (section 7).
3. **The scripts cannot run PROTOCOL.md version 1.0 unchanged** (section 8): Y is read at the
   smallest rung of the ladder, not at rho = 1e-4; one neighbour count serves every rung; a
   primary label without the drift test cannot be configured; undecided orbits are sampled and
   scored by the sign of an undecided margin; the protocol's bar (ii) is not computed, and with
   the bootstrap the protocol names it is met by any sample that shows no such orbit.
   A modified copy was being written in `experiments/080_lockbox/` while this was run; it was
   not verified here.

## 3. How to run

From the investigation root. At most 6 worker processes (`v_common.WORKERS`); seeds fixed in
`v_common.py` (`VERIFY_SEED = 71071071` for every choice made here, `NEW_BASE_SEED = 71000001`
for neighbour draws; the pilot's seed is 20261224). Integration steps are resumable.

| Step | Command | Wall time measured here | Output (`results/071_regular_pilot_verify/`) |
|---|---|---|---|
| all | `sh experiments/071_regular_pilot_verify/run_all.sh` | about 27 min | everything below |
| sample and provenance | `.env/bin/python experiments/071_regular_pilot_verify/02_sample_and_provenance.py` | 20 s, one process | `sample_check.json` |
| statistics | `... 01_stats_recompute.py` | 1 to 2 min, one process | `stats_recompute.json` |
| 10 orbits re-measured | `... 03_recompute_orbits.py` | 313 s, 6 workers, 2,000 runs | `recompute_pick.json`, `recompute_margins.json`, `recompute_neighbours.jsonl` |
| 14 orbits to N = 8000 | `... 04_long_horizon.py` | 369 s, 6 workers, 448 runs | `long_orbits.json`, `long_neighbours.jsonl` |
| 4 orbits with Y = 1 to N = 8000 | `... 04b_long_horizon_y1.py 6` | about 3 min, 128 runs (run here in two parts: interrupted once to stay within 6 workers, then resumed) | `long_y1_neighbours.jsonl`, `long_y1_compare.json` |
| tables of the three | `... 06_compare_recompute.py` | seconds | `recompute_compare.json`, `long_compare.json`, `recompute_tables.md` |
| small numbers | `... 07_small_checks.py` | seconds | `small_checks.json` |
| portability | `... 05_portability.py units benchmarks` ; `... 05_portability.py equal695` | 30 s ; 10 min (labels 216 s, prep 380 s) | `portability/summary_*.json`, run folders, logs |

Machine: 14 cores, shared; load average 3 to 8 during the runs.

## 4. Claims checked

Verdicts: CONFIRMED (recomputed or re-run here and equal within the stated tolerance), NOT
CONFIRMED (could not be reproduced or not supported by what was run), WRONG (contradicted).
"Pilot" numbers are from its README.

### 4.1 Leaks, seeds, resuming

| # | Claim or question | Verdict | Evidence |
|---|---|---|---|
| L1 | The sample rule uses no outcome information | CONFIRMED | `stage_sample` reads `labels.jsonl` only; strata populations recomputed from the margins equal `sample.json`; the sample re-drawn with an independent re-implementation of the rule is identical, both families, orbit by orbit and in order (`sample_check.json`: `sample_redrawn_identical`) |
| L2 | No predictor uses the outcome or a neighbour integration | CONFIRMED | S_bin and S0 to S5 are written in `prep.jsonl` (19:28:36, 19:31:13) before the neighbour stage starts (19:32:06, 20:09:04); the code path of `prep_work` calls `rfi.labels`, `rfi.normal_form`, `rfi.continuation`, `prepare_orbit` only. The exploratory rule S_reg uses kappa_tot, which is computed from the neighbour *draws* (geometry), not from their outcomes |
| L3 | The baselines use nothing from the linearised equations | CONFIRMED | features are T*, d_min / r_max (both from `prepare_orbit`: one plain integration, tangent vector zero) and the mass ratios. They are computed on the refined state, which Newton moved by at most 1e-6 (measured: closure 7e-11 to 2e-13); immaterial. Blocks come from masses of the whole family; edges recomputed here: 4.0, 9.3 and 8.4 |
| L4 | Baselines fitted without the left-out block; scaler fitted on training folds | CONFIRMED | re-implemented here (`lobo`): same confusion tables 16/6/3/47 and 10/3/9/50 |
| L5 | Seeds fixed; stored runs can be regenerated | CONFIRMED on this machine | 80 runs (pilot seed, k < 4, two rho, 10 orbits) and 576 runs (the prefixes N = 1000, 2000 of the N = 8000 runs) give the stored labels in 656 of 656 cases; largest relative difference of the drift value 0.0 |
| L6 | Resuming does not change the sample | CONFIRMED on smoke-test folders | the unchanged script run twice on `benchmarks` and on `equal695`: second start ran 0 jobs, `sample.json` and `orbits.jsonl` byte-identical. The pilot's own folders were not re-run. The pilot's test folder (9 orbits, N = 200) was not found and could not be inspected |
| L7 | Run is internally consistent | CONFIRMED | 72 and 32 orbits, 160 runs each, no duplicate id, no run of an orbit outside the sample, no error line, tolerance and precision as configured; norm equals rho to 4e-16; level residual at most 1e-14 |
| L8 | The script refuses a lock-box subset before loading | CONFIRMED by reading only | `main()` calls `catalog.tier` and exits before `catalog.load`. Not executed here: starting a pilot script on a lock-box name was judged not worth the risk |
| L9 | "every result is a function of (config, catalogue)" | NOT CONFIRMED as stated | true for a bit-identical reference state. The same (seed, orbit, rho index, k) drawn from the catalogue state instead of the refined state (difference 7e-11) is a different neighbour: same phase, shape excursion of the opening period different by a median of 11 to 39 % (10 orbits). Cause: `rfi.neighbourhood.normal_basis` takes its basis from an SVD null space, which is not a continuous function of the state. The draw has the same distribution, so no bias; but a run whose `prep.jsonl` is regenerated on another machine or library build need not reproduce neighbour by neighbour (defect D11) |

### 4.2 Correctness of stored values (10 orbits picked by seed, one per stratum of `roadmap_case2` and one of `roadmap_case1`)

| # | Claim | Verdict | Evidence (`recompute_tables.md`) |
|---|---|---|---|
| C1 | Family margins | CONFIRMED | labeller A re-run on the catalogue record with the current `rfi/labels.py`: difference 0.0 for 10 of 10 |
| C2 | Margins of the refined states | CONFIRMED | labeller A re-run: difference 0.0 for 10 of 10. Labeller B (`rfi_b`, rung 0): relative difference 7e-13 to 1e-7, at most 0.41 of the larger error estimate; same verdict for all 10 on both states |
| C3 | Orbit scales ell, u, d_min, r_max | CONFIRMED | recomputed from the refined state: identical; from the catalogue state: relative difference at most 2e-8 |
| C4 | Regular shares at rho = 1e-4 and 1e-3, N = 2000 | CONFIRMED | seed 71000001, 48 neighbours: the Wilson 95 % intervals overlap in 20 of 20 cells; Fisher p below 0.05 in 0 of 20 (1 expected by chance); Y equal for 10 of 10. Largest difference: (7.3, 11.3) at 1e-4, 13/32 = 0.41 against 15/48 = 0.31 (p = 0.47). The same with the drift test off: 20 of 20 overlap, smallest p 0.05 |
| C5 | Refinement does not change the measured shares | CONFIRMED within noise | catalogue state, same seed: shares within the binomial intervals of the refined-state shares in every cell (for example 15/48 against 19/48). Individual labels cannot be compared: see L9 |
| C6 | 2,080 neighbours at tolerance 1e-15: no change between regular and not | CONFIRMED | 1,440 + 640 matched, 0 flips, 246 other label changes in `roadmap_case2`, 0 in `roadmap_case1` (independent label code). This re-check uses the same state and seed; it says nothing about L9 |
| C7 | 24 neighbours in 113-bit arithmetic: no label change | CONFIRMED | 16 + 8 matched, 0 changes. The drift agreement figures were not recomputed |
| C8 | Labels identical under the replaced `rfi/labels.py` | CONFIRMED for the 10 orbits | see C1, C2; the pilot's own check of all 104 was not re-run |

### 4.3 Statistics (recomputed from `sample.json`, `prep.jsonl`, `neighbours.jsonl`, `conversion.jsonl`, `modewise.jsonl`; label, share, rho_50, bootstrap and baselines re-implemented)

| # | Pilot statement | Pilot value | Here | Verdict |
|---|---|---|---|---|
| S1 | 2 x 2 table, primary, `roadmap_case2` (S=1,Y=1 / S=1,Y=0 / S=0,Y=1 / S=0,Y=0) | 19 / 13 / 0 / 40 | 19 / 13 / 0 / 40 | CONFIRMED |
| S2 | Y = 1 by stratum st1 to st4 | 0, 4, 7, 8 of 8 | 0, 4, 7, 8 | CONFIRMED |
| S3 | Balanced accuracy, equal-strata sample | 0.877 [0.86, 0.90] | 0.877 [0.86, 0.90] | CONFIRMED (number). The interval is conditional on the design: resampling all 72 orbits without strata gives [0.82, 0.93] |
| S4 | Balanced accuracy weighted to the family | 0.966 [0.93, 0.99] | 0.966 [0.93, 0.99] | CONFIRMED (number). See D5 for what this interval cannot show |
| S5 | Accuracy of S_bin, majority, logistic, nearest neighbours | 0.819, 0.736, 0.875, 0.833 | 0.819, 0.736, 0.875, 0.833 | CONFIRMED; quoted with the class counts beside them |
| S6 | Logistic baseline: balanced accuracy; S_bin minus it | 0.864 [0.79, 0.94]; 0.013 [-0.06, 0.09] | 0.864 [0.79, 0.94]; 0.013 [-0.07, 0.09] | CONFIRMED (bootstrap noise in the second digit). With the baseline refitted in every replicate the difference has interval [-0.08, 0.23] (500 replicates): the pilot's interval leaves the baseline's fitting noise out (D9) |
| S7 | Same, weighted | 0.872; 0.094 [0.02, 0.17] | 0.872; 0.094 [0.02, 0.17] | CONFIRMED (number) |
| S8 | Nearest neighbours: balanced accuracy; difference; weighted | 0.735 [0.65, 0.83]; 0.143 [0.04, 0.24]; 0.761; 0.205 [0.08, 0.35] | 0.735 [0.65, 0.84]; 0.143 [0.04, 0.24]; 0.761; 0.205 [0.08, 0.35] | CONFIRMED |
| S9 | Orbits per block (with Y = 1) | 2 (0), 5 (3), 17 (0), 19 (4), 27 (10), 2 (2) | the same | CONFIRMED |
| S10 | Margin bands | n.d.; 0.833 [0.77, 0.94]; 0.944 [0.86, 1.00]; 1.000 | n.d.; 0.833 [0.77, 0.94]; 0.944 [0.86, 1.00]; 1.000 | CONFIRMED |
| S11 | Variants: plain; rho = 3e-4; N = 1000 | 19/13/0/40; 10/22/0/40 (0.823); 15/17/0/40 (0.851) | the same | CONFIRMED |
| S12 | Drift threshold x 0.1, x 10, off | 11/21/0/40 (0.828); 21/11/0/40 (0.892); 24/8/0/40 (0.917) | the same | CONFIRMED |
| S13 | One-sided 95 % upper bound of 0 of 40 | 7.2 % | 7.2 % | CONFIRMED. It is the unweighted bound; weighted to the family the exact bound from 8 per stratum is 25 % (D5) |
| S14 | Exploratory S_reg | 19/8/0/45, 0.925 [0.89, 0.96], +0.047 [0.02, 0.08] | the same | CONFIRMED (number); exploratory, seen after the outcomes, as the pilot says |
| S15 | `roadmap_case1`: 32/0/0/0 in every variant | 32/0/0/0 | 32/0/0/0 | CONFIRMED |
| S16 | Spearman with rho_50, `roadmap_case2`, S0 to S5 | 0.831, 0.834, 0.763, 0.925, 0.928, 0.043 | 0.831, 0.834, 0.763, 0.925, 0.928, 0.043 | CONFIRMED |
| S17 | Differences S4-S0, S3-S0, S2-S0, S2-S1 | +0.097 [0.00, 0.23], +0.094 [0.00, 0.21], -0.067 [-0.30, 0.12], -0.071 [-0.28, 0.13] | +0.097 [-0.00, 0.23], +0.094 [0.00, 0.22], -0.067 [-0.30, 0.12], -0.071 [-0.28, 0.12] | CONFIRMED |
| S18 | rho_50 inside / below / above the ladder | 19/13/0; 3/0/28 | 19/13/0; 3/0/28 | CONFIRMED |
| S19 | Ranking under N = 1000, drift x 0.1, x 10, off (S0, S2, S4) | 0.84, 0.58, 0.82; 0.82, 0.55, 0.77; 0.66, 0.84, 0.87; 0.56, 0.91, 0.87 | the same; S4-S0 with the drift test off +0.303 [0.05, 0.58] | CONFIRMED |
| S20 | `roadmap_case1` and pooled correlations | 0.513 ... ; pooled 0.255, 0.280, 0.910, 0.940, 0.944, 0.822; pooled S4-S0 +0.689 | the same | CONFIRMED |
| S21 | Mean share as target; S0 against S1 | 0.80, 0.82, 0.73, 0.86, 0.86; S4-S0 +0.06 [-0.14, 0.26]; 0.92 and 1.00 | 0.804, 0.817, 0.726, 0.860, 0.863; +0.059 [-0.14, 0.27]; 0.923 and 1.000 | CONFIRMED |
| S22 | Calibration slope of log A_50 on log S4: I1, I2, M | 0.92 [0.54, 1.30] (19); 0.42 [0.31, 0.83] (27); 1.69 [0.60, 2.33] (8) | 0.92 [0.53, 1.30] (19); 0.42 [0.31, 0.81] (27); 1.69 [0.61, 2.36] (8) | CONFIRMED |
| S23 | S2 slopes; S3 slopes | 0.28, 0.33, 0.24; 0.85, 0.43, 1.44 | 0.28, 0.33, 0.24; 0.85, 0.43, 1.44 | CONFIRMED |
| S24 | kappa: 95th over 5th percentile (median over orbits); range of kappa_tot | 26 and 4.6; 12 to 1,090; 0.37 to 2.8 | 26.1 and 4.57; 12.3 to 1,090; 0.365 to 2.80 | CONFIRMED |
| S25 | Flips 1000 to 2000: all; st2; by rho | 608 (58, 550); 286 of 1,280 = 22.3 %; 17.0, 20.7, 12.6, 6.5, 0.9 % | the same | CONFIRMED |
| S26 | Y changes for 4 orbits, all 0 to 1 | (15.3, 1.0), (11.8, 1.0), (16.5, 1.0), (22.2, 1.7) | the same four | CONFIRMED |
| S27 | Outcome counts, isotropic and mode-wise | 1,851 + 26 + 2,846 + 3,720 + 3,071 + 6; 1,440 + 4 + 975 + 253 + 208; 4,944 + 176; 2,829 + 51 | the same | CONFIRMED |
| S28 | rho_50 at the two horizons, Spearman | 0.93, 0.83 | 0.929, 0.830 | CONFIRMED |
| S29 | Section 6.1: populations, verdict counts, closure, refinement | see pilot | the same (`small_checks.json`, `sample_check.json`) | CONFIRMED |
| S30 | Binomial statements of section 7 (0.60; half-widths 0.105, 0.073; Wilson bounds 0.68, 0.89, 0.84, 0.90; 1.9 %) | see pilot | 0.600; 0.105, 0.073; 0.676, 0.893, 0.839, 0.901; 1.85 % | CONFIRMED |
| S31 | Bootstrap resamples orbits, not neighbours | - | - | CONFIRMED by reading (`boot_indices` resamples orbit indices inside strata, families when pooled) and by reproducing the intervals with an orbit-level bootstrap written here |

Not recomputed: the cost tables (6.7), the conversion checks of 6.4 (residuals, read-back
errors), the direction test, the figures, the per-neighbour 113-bit drift agreement.

### 4.4 Interpretation

| # | Pilot statement | Verdict | Evidence |
|---|---|---|---|
| I1 | The outcome definition (regular and not departed, smallest rho, share at least 0.9) is applied as written | CONFIRMED | `summarise_orbit`: share = regular / 32 with departed, chaotic, escape, close, unreliable, failed all counted as not regular; Y = share at ladder index 0 >= 0.9. Recomputed with an independent label function: same Y for 104 of 104 orbits |
| I2 | "S_bin is one-sided: no linearly unstable orbit has Y = 1" | CONFIRMED for the pilot's label, with limits | 0 of 40 under every combination of rho (5), horizon (2), level 0.7 to 1.0 and departed switch with the drift test on (`stats_recompute.json`, key `sensitivity`). With the drift test off and `departed` off, (9.9, 3.2) (margin -7.6e-5) has Y = 1 (section 7). Bounds on "0 of 40": 7.2 % unweighted, 25 % weighted |
| I3 | "13 of 32 linearly stable orbits have Y = 0" | CONFIRMED at N = 2000 with the drift test; NOT a property of the orbits | the same neighbours at N = 8000: 6 of the 13 have share >= 0.9 (section 6.2). Under the drift-off label at N = 2000: 8 of 32 |
| I4 | "For 3 the neighbours escape or have close approaches at rho = 1e-4; the graded scores put the regular radius of exactly these orbits far below the ladder" | WRONG as worded | 6 of the 13 lose neighbours (the pilot's own section 6.2 says six); "3" is the number that the rule of `diagnose` files under "neighbours leave". S4 converted to rho is below 1e-4 for 5 orbits: (8.3, 8.7) 3.0e-7, (7.6, 10.4) 2.7e-6, (7.9, 9.7) 4.3e-6, (7.3, 11.3) 2.7e-5, (7.7, 10.3) 3.7e-5. Two of the five are not among the three |
| I5 | "For 8 the neighbours are flagged by the drift indicator while the run holds fewer than 4 periods of the slow angle; 5 of the 8 reach the level when the drift test is switched off" | CONFIRMED, and now tested | counts recomputed: 8 orbits, 5 reach 0.97 to 1.00 with the drift test off. Direct test at N = 8000 (half window 4 times longer): 6 of the 8 reach 0.94 to 1.00 with the drift test ON (the five and (10.1, 0.9)); (7.6, 10.4) stays at 0.66 (10 neighbours leave); (18.2, 0.8) stays at 0.06 (its half window still holds only 1.8 slow periods) |
| I6 | "The remaining 2 are flagged although the slow angle is resolved" | CONFIRMED as a count; the implied cause is NOT CONFIRMED | (7.3, 11.3) and (10.2, 7.0): at N = 8000 their median drift has fallen from 1e-7 and 7e-8 to 1.4e-9 and 2.6e-10 and no neighbour is flagged by drift; the shares (0.78, 0.62) equal the drift-off shares at N = 2000. So "at least 4 slow periods in the half window" does not mark where the drift test has converged |
| I7 | "Y at N = 2000 is not converged for margins below about 1e-3" | CONFIRMED | 6 of 13 orbits change Y between 2000 and 8000 (all 0 to 1). Four orbits with Y = 1 picked by seed (st2, st3, st4 of `roadmap_case2`, st1 of `roadmap_case1`) keep it at 8000: shares 1.00, 0.91, 1.00, 1.00 |
| I8 | "`departed` with amplification 10 changed no Y and 26 of 11,520 labels" | CONFIRMED with the drift test on; WRONG as a guide for the drift-off label | drift on: 26 labels, no Y. Drift off: 370 labels, Y of (18.2, 0.8), (7.3, 11.3) and (9.9, 3.2) (section 7) |
| I9 | "(7.4, 10.6) is the only orbit where the `departed` label changes a share by more than 0.06" | WRONG by a hair | with the drift test on, (7.3, 11.3) changes by 2/32 = 0.0625 (0.406 to 0.469); (7.4, 10.6) by 0.31. With the drift test off 12 orbits change by more than 0.06 (`small_checks.json`) |
| I10 | Linearly unstable (7.4, 10.6): "Y = 0 either way" | CONFIRMED, and it persists | at N = 8000: 25 of 32 neighbours pass both indicators (median drift 1.5e-10, MEGNO 1.98) although the linear growth over the run is exp(228); their excursion does not grow after N = 1000; 12 count as regular and near, 13 as departed (amplification 6 to 25, median 10.1). Shares 0.38 (primary) and 0.78 (plain), both below 0.9 |
| I11 | Wording: no novelty words, no "proves", no "forever", no unqualified "stable", accuracy with class balance | CONFIRMED | searched the README; every "stable" is "linearly stable" or a verdict code; accuracies are printed beside the 2 x 2 tables |
| I12 | "A pipeline that runs ... unchanged from family to family" | NOT CONFIRMED | it starts and ends without an error on two other families, but see section 8 |
| I13 | Class counts against the proposed "uninformative" minima (section 7.5 of the pilot) | NOT SAID in the pilot's brief | `roadmap_case2`: 19 orbits with Y = 1, minimum 20: uninformative for H-regular by its own rule. Baselines: 3 of 6 blocks hold at least 8 orbits (rule: all), 3 hold both classes (rule: 4). H-graded: 13 of 32 censored (41 %, rule: at most one third). The table of 7.5 lists these counts; the "Result in brief" quotes the scores without the caveat |
| I14 | Library change 1 of section 8 (`rfi/jobs.py` should flush every result) | out of date | the current `rfi/jobs.py` already flushes after every write |

## 5. Recomputed headline numbers (`stats_recompute.json`)

`roadmap_case2`, 72 orbits (32 with S_bin = 1, 40 with S_bin = 0), rho = 1e-4, N = 2000,
level 0.9. Table order: S=1,Y=1 / S=1,Y=0 / S=0,Y=1 / S=0,Y=0.

| label | table | balanced accuracy [95 %, orbits resampled inside strata] | weighted to the family | Y = 1 in st1 / st2 / st3 / st4 |
|---|---|---|---|---|
| pilot primary: drift 1e-7, MEGNO 3, departed (amplification 10) | 19 / 13 / 0 / 40 | 0.877 [0.86, 0.90] | 0.966 [0.93, 0.99] | 0 / 4 / 7 / 8 |
| the same, `departed` off | 19 / 13 / 0 / 40 | 0.877 [0.86, 0.90] | 0.966 [0.93, 0.99] | 0 / 4 / 7 / 8 |
| drift test off, departed on (label of PROTOCOL.md version 1.0) | 24 / 8 / 0 / 40 | 0.917 [0.88, 0.95] | 0.971 [0.93, 1.00] | 3 / 6 / 7 / 8 |
| drift test off, departed off | 26 / 6 / 1 / 39 | 0.915 | not computed | 4 / 7 / 7 / 8 |
| pilot primary at N = 1000 | 15 / 17 / 0 / 40 | 0.851 [0.83, 0.87] | 0.940 [0.90, 0.98] | 0 / 1 / 6 / 8 |
| pilot primary at rho = 3e-4 | 10 / 22 / 0 / 40 | 0.823 [0.80, 0.84] | 0.847 [0.80, 0.90] | 0 / 2 / 3 / 5 |

Class counts under the pilot's primary label: 19 with Y = 1, 53 with Y = 0.
Baselines (leave one mass block out): logistic 0.864 (accuracy 0.875), 3 nearest neighbours
0.735 (0.833), majority 0.500 (0.736). S_bin minus logistic: +0.013 [-0.07, 0.09], weighted
+0.094 [0.02, 0.17]; with the baseline refitted in each bootstrap replicate [-0.08, 0.23]
(unweighted).

`roadmap_case1`, 32 orbits: 32 / 0 / 0 / 0 under every label. One class: no balanced accuracy.

H-graded, `roadmap_case2`, 32 linearly stable orbits with a computed twist, Spearman with rho_50:

| label | S0 | S1 | S2 | S3 | S4 | S4 - S0 | S2 - S0 | rho_50 inside / below / above |
|---|---|---|---|---|---|---|---|---|
| pilot primary | 0.831 | 0.834 | 0.763 | 0.925 | 0.928 | +0.097 [-0.00, 0.23] | -0.067 [-0.30, 0.12] | 19 / 13 / 0 |
| drift test off | 0.563 | 0.616 | 0.909 | 0.825 | 0.866 | +0.303 [0.05, 0.58] | +0.346 [0.06, 0.67] | 28 / 2 / 2 |
| pilot primary, N = 1000 | 0.841 | 0.839 | 0.585 | 0.830 | 0.818 | -0.023 [-0.19, 0.14] | -0.256 [-0.56, 0.01] | 16 / 16 / 0 |

Added here, pilot primary label: among the 19 uncensored orbits the correlations are 0.62 (S0)
and 0.84 (S4); the correlation of a score with the censoring indicator alone (below the ladder
or not) is 0.77 (S0) and 0.84 (S4); Kendall tau-b 0.65 and 0.79. So the ranking of 32 is to a
large part "below the ladder or inside it", and S4 is ahead of S0 in each part.

Calibration slope of log10 A_50 on log10 S4: 0.92 [0.53, 1.30] (I1, n = 19), 0.42 [0.31, 0.81]
(I2, n = 27), 1.69 [0.61, 2.36] (M, n = 8).

## 6. Re-measurements

### 6.1 Ten orbits, seed 71000001, 48 neighbours (`recompute_tables.md`)

Pilot's primary label, share at N = 2000 (regular / n):

| orbit (m1, m2) | stratum | rho = 1e-4: pilot | here | rho = 1e-3: pilot | here |
|---|---|---|---|---|---|
| (18.2, 0.8) | st1 | 0/32 | 0/48 | 0/32 | 0/48 |
| (7.3, 11.3) | st2 | 13/32 = 0.41 | 15/48 = 0.31 | 3/32 = 0.09 | 1/48 = 0.02 |
| (14.3, 2.8) | st3 | 32/32 | 48/48 | 31/32 = 0.97 | 47/48 = 0.98 |
| (17.6, 4.5) | st4 | 32/32 | 48/48 | 30/32 = 0.94 | 44/48 = 0.92 |
| (5.4, 0.1), (10, 1.7), (7.9, 6), (6.8, 3.1), (2.1, 29.4) | un1 to un5 | 0/32 each | 0/48 each | 0/32 each | 0/48 each |
| `roadmap_case1` (1.05, 2.26) | st1 | 32/32 | 48/48 | 32/32 | 48/48 |

All 20 differences are inside the binomial intervals (Wilson intervals overlap; smallest Fisher
p 0.30 with the pilot's label, 0.05 with the drift test off for (7.3, 11.3) at 1e-3: 6/32
against 2/48). Margins: section 4.2.

### 6.2 The pilot's own neighbours at rho = 1e-4 run to N = 8000 (`long_compare.json`)

The 13 orbits with S_bin = 1 and Y = 0, and the linearly unstable (7.4, 10.6). Selected from the
pilot's outcomes on purpose: this is a test of its readings, not a sample. Share of 32.

| orbit | margin | slow periods in the half window, N = 2000 / 8000 | pilot label: N = 1000 | 2000 | 4000 | 8000 | drift off: 2000 | 8000 | at N = 8000 |
|---|---|---|---|---|---|---|---|---|---|
| (9.4, 0.4) | 6.4e-5 | 1.3 / 5.1 | 0.00 | 0.06 | 0.53 | **1.00** | 1.00 | 1.00 | 32 regular |
| (9.6, 0.4) | 7.0e-5 | 1.3 / 5.3 | 0.03 | 0.03 | 0.12 | **1.00** | 1.00 | 1.00 | 32 regular |
| (9.6, 0.5) | 8.4e-5 | 1.5 / 5.8 | 0.00 | 0.00 | 0.72 | **1.00** | 0.97 | 1.00 | 32 regular |
| (10.1, 0.9) | 6.2e-5 | 1.3 / 5.0 | 0.00 | 0.00 | 0.25 | **0.94** | 0.81 | 0.94 | 30 regular, 1 flagged, 1 escape |
| (10.3, 0.7) | 2.0e-4 | 2.3 / 9.0 | 0.00 | 0.22 | 1.00 | **1.00** | 1.00 | 1.00 | 32 regular |
| (10.4, 0.6) | 2.1e-4 | 2.3 / 9.1 | 0.00 | 0.44 | 1.00 | **1.00** | 1.00 | 1.00 | 32 regular |
| (18.2, 0.8) | 8.4e-6 | 0.5 / 1.8 | 0.00 | 0.00 | 0.06 | 0.06 | 0.41 | 0.41 | 30 flagged by drift, 2 regular; with drift off 13 regular, 19 departed |
| (7.6, 10.4) | 5.3e-5 | 1.2 / 4.6 | 0.00 | 0.38 | 0.59 | 0.66 | 0.66 | 0.66 | 21 regular, 7 escape, 3 close, 1 departed |
| (7.9, 9.7) | 6.4e-5 | 1.3 / 5.1 | 0.03 | 0.28 | 0.47 | 0.50 | 0.50 | 0.50 | 16 regular, 9 escape, 5 close, 2 departed |
| (8.3, 8.7) | 9.0e-6 | 0.5 / 1.9 | 0.06 | 0.28 | 0.47 | 0.44 | 0.47 | 0.47 | 14 regular, 11 close, 6 escape, 1 flagged |
| (7.7, 10.3) | 4.8e-4 | 3.5 / 13.9 | 0.06 | 0.41 | 0.59 | 0.62 | 0.62 | 0.62 | 20 regular, 8 close, 3 escape, 1 departed |
| (7.3, 11.3) | 7.6e-4 | 4.4 / 17.6 | 0.25 | 0.41 | 0.69 | 0.78 | 0.78 | 0.78 | 25 regular, 4 departed, 2 close, 1 escape |
| (10.2, 7.0) | 6.8e-3 | 13.2 / 52.6 | 0.34 | 0.44 | 0.62 | 0.62 | 0.62 | 0.62 | 20 regular, 7 close, 5 escape |
| (7.4, 10.6), linearly unstable | -8.2e-4 | - | 0.06 | 0.31 | 0.38 | 0.38 | 0.38 | 0.38 | 12 regular, 13 departed, 6 escape, 1 close |

Agreement of single-neighbour labels with the pilot label at N = 8000, on these 448 neighbours:

| label at N = 2000 | regular at both | regular at 2000 only | regular at 8000 only | neither | disagreement |
|---|---|---|---|---|---|
| pilot label (drift + MEGNO) | 104 | 0 | 216 | 128 | 48.2 % |
| drift test off | 315 | 12 | 5 | 116 | 3.8 % |
| drift test off, against drift test off at 8000 | 327 | 0 | 5 | 116 | 1.1 % |

Reading, with its limits:

- On these orbits the drift test at N = 2000 mostly flags neighbours that the same test passes
  at N = 8000. The drift-off label at N = 2000 agrees with the pilot label at N = 8000 for
  96 % of them. 11 of the 12 "regular at 2000 only" belong to (18.2, 0.8), whose slow angle is
  still unresolved at N = 8000. This supports the choice PROTOCOL.md version 1.0 makes, on 14
  orbits chosen because they were the pilot's disagreements. It is not a measurement on a sample.
- For the six linearly stable orbits with m2 of at least 7, and for the linearly unstable one,
  the share at N = 8000 equals the drift-off share at N = 2000 to 0.03. Their Y = 0 is carried by neighbours that escape or have close approaches,
  not by indicator flags.
- If the 19 orbits with Y = 1 keep it at N = 8000 (4 of them were run and do: 1.00, 0.91, 1.00,
  1.00), the table at N = 8000 with the pilot label would be 25 / 7 / 0 / 40. 15 of the 19 were
  not run.

## 7. Sensitivity of the conclusions

All from the pilot's stored runs (`stats_recompute.json`, keys `sensitivity`,
`amp_sensitivity`; 240 combinations of label, horizon, rho and level).

**Level.** With the pilot label the table is 19 / 13 / 0 / 40 for every level from 0.5 to 0.9;
17 / 15 at 0.95; 14 / 18 at 1.0. With the drift test off: 30 / 2 at 0.5, 26 / 6 at 0.7, 25 / 7
at 0.8, 24 / 8 at 0.9 and 0.95, 23 / 9 at 1.0. No linearly unstable orbit has Y = 1 at any
level while `departed` is on.

**rho.** Pilot label: 19, 10, 5, 0, 0 orbits with Y = 1 along the ladder. Drift off: 24, 24,
15, 5, 0. The choice of rho changes the count of linearly stable orbits with Y = 0 from 8 to
32; it never produces a linearly unstable orbit with Y = 1 while `departed` is on.

**Horizon.** Pilot label: 15 / 17 at N = 1000, 19 / 13 at 2000, and 25 / 7 at 8000 if the
untested orbits hold (section 6.2). Drift off: 24 / 8 at both 1000 and 2000.

**The `departed` switch and its bound** (rho = 1e-4, N = 2000, level 0.9):

| drift test | amplification bound | table | labels "departed" (of 11,520) | linearly unstable with Y = 1 |
|---|---|---|---|---|
| on | off, 10, 20, 30, 50, 100 | 19 / 13 / 0 / 40 | 0, 26, 2, 1, 1, 1 | none |
| on | 5 | 18 / 14 / 0 / 40 | 115 | none |
| off | off | 26 / 6 / 1 / 39 | 0 | (9.9, 3.2) |
| off | 5 or 10 | 24 / 8 / 0 / 40 | 570, 370 | none |
| off | 20 | 25 / 7 / 0 / 40 | 259 | none |
| off | 30, 50 or 100 | 26 / 6 / 0 / 40 | 206, 156, 95 | none |

With the drift test off, the label "departed" does the work that the drift flag did for weakly
unstable orbits, and the bound 10 sits inside the distributions it has to separate:

| orbit | S_bin | neighbours passing MEGNO at N = 2000 (of 32) | amplification of the neighbours alive: median, max | their excursion: median, max (units of ell; rho = 1e-4) | drift-off share with / without `departed` |
|---|---|---|---|---|---|
| (18.2, 0.8), margin 8.4e-6 | 1 | 32 | 12.7, 29.3 | 7.1e-3, 1.7e-2 | 0.41 / 1.00 |
| (7.3, 11.3), margin 7.6e-4 | 1 | 29 | 6.3, 13.4 | 4.9e-3, 1.6e-2 | 0.78 / 0.91 |
| (7.4, 10.6), margin -8.2e-4 | 0 | 25 | 10.1, 24.6 | 9.8e-3, 1.8e-2 | 0.38 / 0.78 |
| (9.8, 3.7), margin -3.1e-5 | 0 | 26 | 40, 131 | 2.8e-2, 3.5e-2 | 0.00 / 0.81 |
| (9.9, 3.2), margin -7.6e-5 | 0 | 30 | 121, 405 | 8.7e-2, 9.0e-2 | 0.00 / 0.94 |

For (18.2, 0.8) the N = 8000 runs show all 32 neighbours alive, MEGNO at most 1.4 (median 0.13),
and an excursion that is the same at N = 1000 and at N = 8000 to the digits printed: bounded
motion whose amplitude is 70 to 170 times rho. The rule calls 19 of them departed. A linearly
stable orbit (18.2, 0.8) and a linearly unstable one (7.4, 10.6) show the same kind of
neighbour, and the bound 10 falls at the median of both. The bound was chosen in experiment 050
"after seeing these controls" with "thin" margin [read, 050 section 7.2], with the drift test
on. Whether such neighbours count as "near" is a definition the protocol has to own; the 2 x 2
table moves between 24 / 8 / 0 / 40 and 26 / 6 / 1 / 39 with it.

**Slow instabilities against the horizon.** Of the 19,156 linearly unstable orbits of
`roadmap_case2`, 2 have a largest multiplier so close to 1 that linear growth over 2,000 periods
is below a factor 10, and 9 below a factor 1,000 (`sample_check.json`). For those, no label
at N = 2000 can show the instability. None is in the pilot's sample (smallest sampled growth:
exp(5.5)).

## 8. Portability

### 8.1 What was run (`05_portability.py`; pilot scripts unchanged, SHA-256 `ddfa262f...` and `86fc0a9d...`, config changed in size only)

| family | what happened |
|---|---|
| `benchmarks` (21 orbits: relative equilibria, figure-eight, hierarchical; m3 not 1; not the collinear convention) | every stage exit 0; 10 orbits sampled, 400 neighbour runs. `FullStateProblem` refinement, never exercised in the pilot, attempted for 3, accepted for 2 (figure-eight: closure 3.9e-8, shift 3.3e-9). Twist: ok 5, failed 1 (rigid orbit), near_resonance 1. Second start ran 0 jobs and reproduced `sample.json` and `orbits.jsonl`. Analysis script exit 0. `--subset` is required but ignored by this source (any string is accepted) |
| `liliao_planar/equal695` (695 orbits periodic in the inertial frame, masses 1, 1, 1) | every stage exit 0, and nothing usable comes out: 559 of 695 labels are "undecided" at rung 0, yet all 695 are put into margin strata by sign and the 18 sampled orbits (all undecided) get S_bin from that sign, in table rows headed "linearly stable"; refinement "diverging" for 18 of 18 (catalogue state used, closure bound not met, flagged); twist not_elliptic 10, ill_conditioned 8, so no S2 to S5; the block rule gives one block for the whole family (edges 1.0, 1.0 and 1.0), so the baselines have no training fold; 329 of 360 neighbours end in a close approach. No stage stops or warns |
| settings of PROTOCOL.md version 1.0 (`units`, no integration) | a nine-rung ladder from 1e-5: Y is the share at 1e-5 (a constructed example with no regular neighbour at 1e-4 gets Y = 1). 64 neighbours at one rung: `int(o3["n_neighbours"])` rejects a per-rung list. Drift test off: only through the non-standard JSON token `Infinity`; the sensitivity rows then all equal the primary |

### 8.2 Where the development family is built into the code

`run_regular_test.py`:

1. `pilot_lib.summarise_orbit`: `Y = shares[0]`, `Y_next = shares[1]`: the smallest rung is the
   rung of Y. Also `diagnose`, `o1_o3`, `fig_o1_o3` and S_reg in the analysis (index 0).
2. `stage_neighbours`, `conversion_work`, `stage_assemble`: one `n_neighbours` for all rungs;
   `n_expected = len(ladder) * n`.
3. `pilot_lib.thresholds`: the drift test is always on in "primary" and "plain".
4. `stage_sample`: strata by sign of the margin whatever the verdict; no stratum for undecided
   orbits; `S_bin = [margin > 0]` in `prep_work` for undecided orbits too.
5. `stage_labels` and `prep_work`: one `labels.max_rung` for the family and for sampled orbits;
   `slim_rec` drops `ic_strings`, so a multiprecision rung would start from the doubles.
6. `block_of`, `block_edges`, analysis `features`: mass ratios to body 3 (m1/m3, m2/m3). Fine
   for a family with m3 = 1 on a mass grid; degenerate for one mass point.
7. `_refine`: `CollinearProblem` in mode "half" (config `refine.collinear_mode`) assumes that
   the half-period point is again a collinear configuration with perpendicular velocities, a
   symmetry of the two development families. It was never run with theta = 0. If it fails the
   identity check the catalogue state is used and flagged, so the failure is safe but silent
   in the tables. `FullStateProblem` holds T and theta.
8. Planar only: `reshape(3, 2)`, `closure_error(..., 2, ...)`, `metric_diagonal(masses, 2, ...)`,
   `_to_reduced_tangent`; a spatial record gets `not_attempted_not_planar` and no refinement.
9. Config, tuned to these families: strata edges (the largest margin of `roadmap_case2` is
   0.031; "above 1e-2" is open-ended, so no orbit falls outside); `labels.compare_file` (keyed
   by family name); `recheck_mp.rho_indices` and `modewise.rho_ladder` (indices and values of
   the 5-rung ladder); `workers.neighbours = 9`.

`analyse_regular_test.py`: `BANDS` names the strata st1 ... un5 and prints the edges 1e-4, 1e-3,
1e-2 as text; `diagnose` prints "experiment 050 asks for at least 4"; variants "primary" /
"plain" only; no statistic for the share of linearly unstable orbits with Y = 1.

Nothing in the code holds a mass range or a rotation angle as a number: theta comes from the
record (0 for an inertial family; `rot_back` in `conversion_work` then is the identity).

## 9. Defects, ranked, with fixes

Severity: A = changes a number the frozen protocol would report; B = changes how a pilot
conclusion should be read; C = housekeeping. `src/rfi` and the pilot's folder were not edited;
the patches are descriptions.

| # | Sev. | Defect | Fix |
|---|---|---|---|
| D1 | A | Y is read at ladder index 0. With the protocol's ladder (1e-5 to 1e-1) Y would be measured at 1e-5 | config key `o3.y_rho`; in `summarise_orbit` find the one rung with `abs(rho / y_rho - 1) < 1e-9` (error if none), `Y = shares[j] >= level`, `Y_next = shares[j + 1]`; use the same index in `diagnose`, `o1_o3`, `fig_o1_o3`, S_reg |
| D2 | A | One neighbour count for all rungs; the protocol asks for 64 at 1e-4 and 32 elsewhere | accept `o3.n_neighbours` as an integer or a list per rung; build jobs per rung with its own count; `n_expected = sum`; loop the conversion over the same counts. Seeds depend on (rho index, k), so the first 32 of 64 are the draws a 32-run would make |
| D3 | A | A primary label without the drift test cannot be configured; no "with drift" companion | `o3.labels = {"primary": {"drift": null, "megno": 3.0, "energy": 1e-9, "amplification": 10.0}, "with_drift": {"drift": 1e-7, ...}}`; `thresholds(cfg, name)` maps `null` to `math.inf`; assemble and analyse both |
| D4 | A | With the drift test off, the bound 10 of `departed` decides 370 labels and Y of 3 orbits, and it was fixed under the other label (section 7) | a protocol decision. At least: write the bound into PROTOCOL section 7 as a fixed number, report the table at bounds 10, 30, 100 and off beside the primary, and state in advance that for margins of size 1e-4 and below Y is decided by this bound. `01_stats_recompute.py`, function `amp_sensitivity`, is a worked example |
| D5 | A | Bar (ii) of PROTOCOL version 1.0 (weighted share of linearly unstable orbits with Y = 1, 95 % upper bound at most 0.05) is not computed anywhere; with "bootstrap over orbits within strata" a sample with no such orbit returns the bound 0 whatever its size; an exact bound with 32 per stratum and the stratum weights of `roadmap_case2` (the largest holds 81 % of the linearly unstable orbits) is 7.3 %, so the bar could not be met. The pilot's "1.9 % with 160" is the unweighted bound | compute the exact stratified bound: maximise sum w_i p_i subject to prod_i P(Bin(n_i, p_i) <= k_i) >= 0.05 (for all-zero counts: w_max (1 - 0.05^(1/n)) when the heaviest stratum dominates). Sample the linearly unstable strata so that it can be met: n >= ln 0.05 / ln(1 - 0.05 / w_max) in the heaviest stratum, 48 for w_max = 0.81, 59 for w_max = 1; 64 covers both. The same zero-cell blindness affects the lower end of the weighted balanced accuracy (bar (i)): report it also with the unstable-with-Y = 1 share set to its upper bound |
| D6 | A | Undecided orbits are sampled, labelled S_bin and tabulated as if decided (`equal695`: all 18 sampled). The protocol asks for their own stratum, a ladder to 113 bits for sampled ones, and labeller B on every sampled orbit; none exists in the pilot scripts | `stage_sample`: stratum "undecided" for `verdict not in ("stable", "unstable")`; sampled undecided orbits relabelled with `max_rung = 2` from the full record (keep `ic_strings` in `slim_rec`); S_bin only for decided verdicts; a `labeller_b` stage. (A copy doing this was being written in `experiments/080_lockbox/`; not checked here) |
| D7 | B | Headline "13 of 32 linearly stable orbits have Y = 0" depends on N through the drift test: 7 of 13 remain at N = 8000. Brief point 3 miscounts (I4) and the "4 slow periods" rule does not mark convergence of the drift test (I6) | quote the 13 only with "at N = 2000 with the drift test"; replace "3 ... exactly these" by "6 lose neighbours; S4 is below the ladder for 5 of them"; drop the slow-period rule as an explanation of the two remaining orbits |
| D8 | B | `roadmap_case2` is below the pilot's own minima (19 orbits with Y = 1; blocks; censoring) and the brief does not say it | one sentence in "Result in brief"; with 32 per stratum the minimum of 20 per class should be met if the lock-box family resembles this one (19 of 72 here) |
| D9 | B | Interval of "S_bin minus baseline" keeps the baseline's predictions fixed | refit the baseline inside each bootstrap replicate (`01_stats_recompute.py`, `S_bin_minus_ci_refit`): [-0.08, 0.23] instead of [-0.07, 0.09] for the logistic baseline, unweighted. The weighted version was not recomputed here |
| D10 | B | H-graded at pilot size is to a large part "below the ladder or inside"; the registered candidate S4 was chosen under the drift-on label, and under the label the protocol now uses S2 ranks above S4 (0.91 against 0.87) | say so where S4 is registered; the nine-rung ladder should reduce censoring (28 of 32 inside under the drift-off label even with five rungs) |
| D11 | B | The neighbour draw is not a continuous function of the reference state (L9): `normal_basis` returns `vt[rank:]` of an SVD | `rfi/neighbourhood.py`, `normal_basis`: build a canonical basis instead, for example P = I - A_r^T A_r with A_r = `vt[:rank]`, then Gram-Schmidt over the columns of P in index order, keeping a column when its remainder has norm above 1e-6, until `nd` vectors, each with its largest component made positive. Changes every draw, so it must be done before a freeze or not at all; otherwise state that neighbour-by-neighbour reproduction needs the stored `prep.jsonl` |
| D12 | C | `equal695`: refinement diverges for 18 of 18, twist fails for 18 of 18, one block; the run ends with exit 0 | print a warning and write a `usable` flag when fewer than half of the sampled orbits meet the closure bound, have a decided verdict, or (for S_bin = 1) a twist; refuse the baselines with fewer than two populated blocks |
| D13 | C | A code change after a folder was started only prints a warning; `config_used.json` of the pilot does not record that `rfi/labels.py` was replaced, because no stage ran afterwards (the README records it by hand) | compare the checksums in the analysis script too and print them in `tables.md` |
| D14 | C | README section 8, item 1 is out of date (I14); I9 | edit |
| D15 | C | Running the pilot's scripts leaves `__pycache__` in the experiment folder | start them with `PYTHONDONTWRITEBYTECODE=1` (done in `05_portability.py`; the one folder this experiment created there was removed) |

## 10. Limits and things not verified

- One machine, one library build. Reproduction of stored runs was shown here only.
- `run_all.sh` was not executed end to end. Each step was run by itself and not in the order
  of `run_all.sh`; 01 and 06 were extended and run again; 04b was interrupted and resumed. The
  outputs in the results folder are those of the last run of each script.
- The N = 8000 runs cover 18 orbits at one rho; 14 were chosen from the pilot's outcomes. The
  statement "25 / 7 / 0 / 40 at N = 8000" assumes 15 untested orbits keep Y = 1.
- N = 8000 is not the truth either: (18.2, 0.8) is unresolved there. No run longer than 8,000
  periods was made.
- The re-measurement covers 10 of 104 orbits and two of five rho.
- The bootstrap intervals here use another random stream than the pilot's; agreement is to
  about 0.01.
- Not recomputed: cost tables, conversion residuals and read-back checks, the direction test,
  figures, the 113-bit drift agreement, the pilot's `check_conversion.py` and
  `check_labels_version.py` outputs for all 104 orbits.
- The lock-box refusal was read, not executed.
- The portability runs are smoke tests with 40 to 200 periods. They show what the scripts do,
  not anything about those families.
- The copy of the pipeline in `experiments/080_lockbox/` appeared while this was being written
  and was not verified. PROTOCOL.md section 5 names the `070` scripts as the pipeline.
- PROTOCOL.md version 1.0 lists this experiment among its sources; its text was written before
  these results existed. Sections 7 and 9 (D4, D5) concern numbers it fixes.

## 11. Files

Scripts (`experiments/071_regular_pilot_verify/`):

| File | Content |
|---|---|
| `v_common.py` | paths, seeds, worker limit, the independent label function `my_label`, Wilson interval |
| `01_stats_recompute.py` | every statistic of section 4.3, 5 and 7 from the pilot's raw outputs |
| `02_sample_and_provenance.py` | sample re-draw, populations, block edges, run consistency, file times, checksums |
| `03_recompute_orbits.py` | 10 orbits: margins by labellers A and B; shares with another seed; exact reproduction |
| `04_long_horizon.py`, `04b_long_horizon_y1.py` | the pilot's neighbours at rho = 1e-4 to N = 8000 |
| `05_portability.py` | pilot scripts unchanged on `benchmarks` and `equal695`; protocol settings |
| `06_compare_recompute.py`, `07_small_checks.py` | tables of 03 and 04; small numbers |
| `run_all.sh` | everything in order |

Outputs (`results/071_regular_pilot_verify/`): `stats_recompute.json`, `sample_check.json`,
`small_checks.json`, `recompute_pick.json`, `recompute_margins.json`,
`recompute_neighbours.jsonl` (2,000 runs), `recompute_compare.json`, `recompute_tables.md`,
`long_orbits.json`, `long_neighbours.jsonl` (448 runs), `long_compare.json`,
`long_y1_neighbours.jsonl` (128 runs), `long_y1_compare.json`, `portability/` (configs, run
folders, analysis folders, one log per stage, `summary_*.json`), `log_*.txt`.
