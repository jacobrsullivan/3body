# Note 14. Round 3: adversarial review of the statistics, before the freeze

Written 26 December 2026 for the campaign `investigations/rf-influence-v1` by an AI research agent (label "redteam-statistics"). Paths are relative to the campaign folder.

**Status: DEVELOPMENT PHASE. This is a review. Nothing in it is a test result and nothing in it is frozen.** Every number comes from development orbits (orbits measured before the freeze) or from arithmetic on the registered ladders. No orbit of a test set was prepared, predicted or measured. Of the test lists of sets L and H only the three family parameters of the candidates were read. Nothing of the family hpro114 (set U) was computed; section 4 says what was searched there. `RFI_UNSEAL_LOCKBOX` was never set and no sealed file was read. Not reviewed by a statistician. The review repairs nothing: each finding names the smallest repair and leaves it to the coordinator.

**Task.** Try to show that a deciding bar of `PROTOCOL_ROUND3.md` can be met by a rule with no skill, or missed by a good rule for a reason that has nothing to do with the rule; recompute the headline probabilities with independent code; look for choices that stay open after the freeze; check that the fixed sentences cannot be read more strongly than the evidence.

**Bottom line.**

1. The headline probabilities of the protocol (section 7.3) come out again with independent code, within 0.02, for all five sets from seen families (section 2).
2. **Bar D2 does not do what the protocol says it does (finding F1, major).** The protocol calls D2 a bar "that a rule with no knowledge of the single orbit cannot deliver". On the ladder of the test, one radius for every orbit is likely to meet both bars of set D. The development radii of `roadmap_case1` were read, for 12 of the 26 in-scope orbits, across the half-decade gap from 0.03 to 0.1; the test ladder has a rung at 0.056 inside that gap. The simulation of experiment 112 keeps the coarse reading as if it were the truth. With the centre of each share curve fitted again, the fixed radius C3 meets both D bars with probability 0.91 (0.70 with the uncertainty of the pool carried along), where the protocol's source gives 0.004 to 0.015.
3. **Four more findings would let a claim be read too strongly, or leave a choice open after the freeze** (F2 to F5, major): what "met" on set U can show; an unstated chance that set U is voided; "reported apart" categories with no code behind them; two patterns of the overall conclusion that print a false sentence in edge cases.
4. Ten minor findings (F6 to F15).
5. What could not be broken is listed in section 5.

## 1. Terms

The terms are those of `PROTOCOL_ROUND3.md` section 2. The ones this note leans on:

- **Rung, ladder, share.** A rung is one measured distance rho from the orbit; the ladder is the list of rungs of a set; the share of a rung is the number of regular neighbours divided by the number of sampled neighbours.
- **rho_50.** The measured radius: the lowest distance at which the share falls through 1/2, interpolated linearly in log rho between two neighbouring rungs. **Censored**: the share does not fall through 1/2 inside the ladder; the radius then gets a coded value.
- **P.** The predicted radius of the primary candidate, min(rho_geo, 1.41 / E_perp). **x** = log10(rho_50 / P). **Half width**: half of the 16 % to 84 % range of x over a set. **dex**: one unit of log10.
- **Near pair.** An (orbit, rung) pair with the rung within half a decade of rho_50. The rule is right for the pair when [rung <= P] equals [share >= 1/2].
- **C0.** One radius for every orbit, refitted on the scored sample. **C3.** One radius for every orbit, fixed from development data. **Shuffled predictions.** The values of P permuted among the orbits of the set. These three are the "rules with no skill" of this note: none of them knows anything about the single orbit.
- **Plain draw.** A simulated test sample drawn with replacement from the development orbits of the family. **Two-stage draw.** The development pool is resampled before the sample is drawn, so that the uncertainty of the pool enters.
- **Stand-in.** The development orbits that take the place of a test set in a simulation (`results/112_round3_stats/standins/`).
- **Linearly stable, in scope, negative control, stratum, level shift.** As in the protocol.

## 2. Recomputation with independent code

Code: `notes/14_support/rt.py` (reader of rho_50, near pairs, x, C0; written for this review, sharing no function with `r3_analyse.py`) and `rt01` to `rt06` beside it. Console output: `notes/14_support/console_rt01.log` to `console_rt06.log`. Input: the stand-in tables of experiment 112. The stand-in tables themselves were not rebuilt from the neighbour records (a limit; section 6).

**Point values.** On the in-scope development orbits of A, D, C2, L and H the share of near pairs right of P and of C0, the median x and the half width agree with the reports of `r3_analyse.py` to four decimals (`console_rt06.log`, block 1).

**Probability that P meets every bar of a set** (4,000 simulated samples; protocol values in brackets, from its section 7.3 and 7.11).

| Set | Plain draw | Two-stage draw | Source |
|---|---|---|---|
| A (A1, A2, A3) | 0.997 (0.998) | 0.957 (0.954) | `console_rt02.log` |
| D (D1, D2), stored ladder | 0.998 (0.997) | 0.911 (0.914) | `console_rt01.log` |
| set C2 | 0.994 (0.992) | 0.915 (0.911) | `console_rt01.log` |
| L, all 55 / the 24 not used for tuning | 0.995 / 0.846 (0.996 / 0.865) | 0.958 / 0.694 (0.955 / 0.706) | `console_rt01.log` |
| H (H1) | 1.000 (1.000) | 1.000 (1.000) | `console_rt01.log` |

**Probability that a rule with no skill meets every bar of a set**, plain draw / two-stage draw. The protocol and `notes/13_round3_statistics.md` give these for the plain draw only.

| Set | Shuffled predictions | C0 in the place of P | C3 in the place of P |
|---|---|---|---|
| A | 0.000 / 0.000 | 0 by construction (A1) | 0 by construction (A1) |
| D, stored ladder | 0.000 / 0.026 | 0.005 / 0.104 | 0.005 / 0.104 |
| D, test ladder, model of experiment 112 | 0.000 / 0.025 | 0.012 / 0.129 | 0.010 / 0.102 |
| **D, test ladder, centre of each share curve fitted again** | **0.041 / 0.189** | **0.941 / 0.814** | **0.913 / 0.697** |
| set C2 | 0.012 / 0.007 | 0 by construction | 0 by construction |
| L (all 55) | 0.000 / 0.000 | 0 by construction | 0 by construction |
| H | 1.000 / 0.999 | 1.000 / 1.000 | 1.000 / 1.000 |

Sources: `console_rt01.log`, `console_rt02.log`, `console_rt03.log`. The row in bold is finding F1. The row of H is as the protocol states it (section 7.4).

## 3. Findings

Severity: **blocker** = the test would be invalid or could not be run; **major** = a claim would be overstated or a bar is unsound; **minor** = the rest. No blocker was found.

### F1 (major). On the test ladder, one radius for every orbit can meet both bars of set D; bar D2 is not a bar on skill

**What the protocol says.** Section 7.3: "second" bars ask for something that a rule with no knowledge of the single orbit cannot deliver; shuffled predictions meet D2 with probability at most 0.001. Section 7.4: D2 stands in the place of a skill bar on D; the radii of `roadmap_case1` span 0.31 decades in development. `notes/13_round3_statistics.md` section 5.3: C0 and C3 meet D2 with probability 0.004 to 0.015.

**Evidence.**

1. D2 asks for a half width of x of at most 0.14. For any single radius the half width of x is the half width of log10 rho_50 of the sample. On the 26 in-scope orbits of the development set R3 that is 0.155 (`console_rt03.log`, line 4): the bar sits 0.015 above failure for a constant.
2. The 0.155 is partly made by the development ladder. Set R3 was measured on nine rungs up to 0.1 in half decades; only orbits whose share was still at least 1/2 at 0.1 received four more rungs (0.178, 0.3, 0.56, 1). So 12 of the 26 in-scope orbits have a radius read by straight-line interpolation of the share between the rungs 0.03 and 0.1, with 16 neighbours per rung (typical counts 16, 16, 6 of 16 at 0.01, 0.03, 0.1), and 14 have a radius read between 0.1 and 0.178. Median x of P: -0.152 on the 12, -0.030 on the 14 (`console_rt06.log`, block 8).
3. The test ladder of D is 0.01, 0.018, 0.03, 0.056, 0.1, 0.178, 0.3, 0.56. It has a rung at 0.056, inside the gap. Where the fall of the share is steep, the coarse reading puts the radius too low. A common exponent s for share = 1 / (1 + (rho / centre)^s), fitted to the stored counts with one centre per orbit, gives s = 5.25 (range 4.75 to 5.75); the fitted centres lie a median 0.064 dex above the stored radius for the 12 orbits and 0.003 dex for the 14 (`console_rt03.log`, lines 2 and 3). The half width of log10 of the fitted centres is 0.129, below the bar of 0.14.
4. A check that uses no curve model: 8 hier114 development orbits with a radius between 0.0316 and 0.1, measured on eighth-decade rungs, were read again from the two rungs 0.0316 and 0.1 alone. The two-rung radius is lower by a median 0.061 dex (range -0.141 to +0.100; `console_rt06.log`, block 7). Moving the 12 stored radii up by that amount gives a half width of 0.125, and C3 then meets both D bars with probability 0.965 (plain) and 0.696 (two-stage); with a shift of 0.03 dex the figures are 0.287 and 0.310 (`console_rt06.log`, block 8).
5. The test-ladder model of experiment 112 (`experiments/112_round3_stats/st04_passmarks.py`, lines 14 to 16 and 257 to 268) lets each orbit "keep its measured radius" as the centre of its curve. It therefore carries the coarse reading into the test ladder and returns 0.155 again. With its own assumptions this review reproduces its numbers (C3 0.010, C0 0.012; `console_rt03.log`, line 6).
6. Simulated on the test ladder with the fitted centres (32 neighbours, 96 orbits): C3 meets D1 and D2 with probability 0.913, C0 with 0.941, shuffled predictions with 0.041; in the two-stage draw 0.697, 0.814 and 0.189 (`console_rt03.log`, lines 10 and 12). P meets both with 1.000 and 0.993.
7. Independently of the ladder: with the stored ladder and the two-stage draw, which the protocol uses for the power of P, one radius meets both D bars with probability 0.104 (`console_rt01.log`). The protocol reports the plain draw for the rules with no skill and the two-stage draw for P.

**What this means.** Which of the two models is nearer the truth cannot be settled from the development data; the test ladder will show it. But the claim that a single radius cannot meet D2 rests on the less likely model, and under the other one a "met" on D would be earned by C3 nine times in ten. The sentence of D ("the bars test the size of the predicted radius and its precision") and the pattern sentence "on set D that the error of the radius has a small spread" would then describe something that one fixed number also delivers. The same reading error enters three development values that the protocol quotes for D: the median x of -0.085 (with fitted centres -0.050), the span of 0.31 decades (0.26), and the gap between short-horizon and in-scope orbits (F12).

**Smallest repair.** Replace the threshold of D2 by a paired form that no single radius can meet by construction: "half width of x of P at most 0.80 times the half width of log10 rho_50 of the same orbits" (for one radius the ratio is 1). On development data P meets this with probability 0.992 (plain) and 0.872 (two-stage) under the model of experiment 112 and 0.967 and 0.839 with fitted centres; shuffled predictions with at most 0.002 (`console_rt04.log`). Also: give the two-stage figures for the rules with no skill in section 7.3, and correct "at most 0.001" for D2. If D2 is kept as it is, state in sections 7.4 and 10 that one radius may meet it, and add to the sentence of D what C3 scored.

### F2 (major). "Met" on set U shows that P does better than one constant; on the retrograde sister family a two-number function of the period ratio does better than P

**What the protocol says.** Section 7.10: for U "only the outcome 'met' is called transfer"; the sentence reads "the rule was right on more near pairs than the best single radius fitted to these outcomes". Section 6.1 labels U "transfer of form and numbers".

**Evidence** (`console_rt06.log`, block 4; hier114 development set, 53 orbits, 406 near pairs).

| Rule | Share of near pairs right |
|---|---|
| P | 0.805 |
| C0, one refitted radius | 0.828 |
| power law in the nominal period ratio X (two numbers), fitted with the scored orbit left out | 0.877 |
| one radius refitted in each of the four bands of X | 0.909 |

The measured radius follows X (rank correlation 0.90), P follows X (0.87), and the error x of P still trends with X (-0.71). A power law in X clears "C0 + 0.03" there (+0.049 with the scored orbit left out, +0.054 fitted on all); P does not (-0.022). The experiment 114 README (section 13) reports that the five blind pilot radii of hpro114 span 1.3 decades over X from 3.6 to 8.5. If the radius in U also rises with X, bar U2 is met by any quantity that rises with X, and the registered comparators (C0, C3, shuffles) cannot tell such a quantity from the rule. On the Lagrange development set the same check favours P: a linear fit on (beta, e, log q) with the scored orbit left out gives 0.773, P 0.814, C0 0.705.

**What this means.** A "met" on U would support "P follows the trend of the radius across the family better than one number". It would not show that P adds anything to the family parameter. The report will hold the per-band figures (they are in the strata table), but the fixed sentence and the word "transfer" do not carry them.

**Smallest repair.** Register one more reported comparator with no bar for H and U: log10 rho_50 = a + b log10 X refitted on the scored sample (as C0 is), scored on the same near pairs. Add its share, and the pooled share of "one radius per band of X", to the three sentences of U and to the sentence of H. No bar changes.

### F3 (major). Set U carries an unstated, not small chance of being voided by its top-rung condition

**What the protocol says.** Section 7.6: U is uninformative when more than 10 % of the in-scope orbits have a share above 0.1 at the top rung (0.562). Section 10.13 gives likely outcomes of U and does not mention this condition.

**Evidence.** The protocol's own section 6.7 and the experiment 114 README (section 13 and section 14, item 6) report that the condition held for 1 of the 5 linearly stable blind pilot orbits, the one with X = 8.5 (share 0.25 at 0.562); the pilot orbit at X = 7.0 had its fall end at 0.316. X is drawn uniformly in log X on [3, 9]: 10.7 % of the draws lie above X = 8, 16.6 % above 7.5, 22.9 % above 7 (ln(9 / X) / ln 3). If orbits above some X between 7 and 8.5 behave like that pilot orbit, the expected share of triggering orbits is between 5 % and 23 %, and it passes 10 % when that X is below about 8.07. This review computed nothing on hpro114; the figures are arithmetic on the registered region and on numbers the protocol already prints.

**What this means.** The one set that speaks about a family not seen may well end as "uninformative", in which case round 3 says nothing about transfer. The orbits that trigger the condition are those at large X, where the retrograde family shows the rule at its worst (section 10.5 of the protocol). A reader of section 10.13 is not told.

**Smallest repair.** Add to section 10.13 or 10.14: the condition was met by 1 of 5 pilot orbits; the share of draws above X = 8 is 10.7 %; "uninformative" is therefore a likely outcome of U. Whether to change the condition is the coordinator's decision; changing it now would be a further choice made with the pilot in view and would have to be listed in section 10.14.

### F4 (major). Three "reported apart" categories and the list of changed verdicts of set A have no code in the frozen analysis; "reported apart" is not defined

**Evidence.** `PROTOCOL_ROUND3.md` section 3.8 says an orbit is "reported apart" when rho_geo is infinite (`P_infinite` = 1), when E_perp met more than 8 turning points, and when the stored twist came from a shifted starting point; section 8.5 says every orbit of set A whose computed verdict differs from the stored one "is listed in the report". `r3_predict.py` writes the columns (`P_infinite`, `E_perp_turning_points`, `twist_shifted_start`, `verdict_equals_stored`). `r3_analyse.py` reads none of them (`grep -n "shifted\|turning\|P_infinite\|verdict_equals_stored" experiments/110_round3_test/r3_analyse.py` returns nothing). With P = min(infinity, cap) the primary is finite, so the count `infinite_PE` of the script does not catch `P_infinite` either. In the script these orbits stay in every deciding statistic. The text does not say whether "reported apart" means "also listed" or "left out of the deciding statistics"; in the earlier protocol the same words meant the latter for orbits out of scope.

**What this means.** After the freeze someone has to write the missing tables by hand, and can choose whether the bar statistics are shown with or without those orbits. That is a choice left open.

**Smallest repair.** One sentence in section 3.8: "reported apart means listed and counted; the orbit stays in every deciding statistic". In `r3_analyse.py`, a block that counts and lists the in-scope orbits with each flag and gives the bar statistics with and without them, marked "reported, no bar"; the same for `verdict_equals_stored` = 0 in set A.

### F5 (major). Two patterns of the overall conclusion print a sentence that the verdicts do not support

**Evidence** (`console_rt06.log`, block 9; `r3_analyse.conclude`, lines 873 to 886).

- A, A orbit-level, D and set C2 "met", L "met", H "uninformative", U "met" gives the pattern "catalogue families only", whose fixed sentence says the rule "did not do so on every generated family" and is supported for the three catalogue families "and not beyond them". With L and U met and H merely uninformative that is false. The condition in the code is "at least one of L, H is not 'met'"; an uninformative set satisfies it, against rule 5 of `notes/13_round3_statistics.md` section 8.3 (an uninformative set is never counted with those that missed their bars).
- A "not met" and every other set "uninformative" gives the pattern "none": "On none of the six sets did the rule meet its registered bars". Five of the six sets said nothing.

**Smallest repair.** "catalogue families only" requires L or H "not met" and U not "met"; "none" requires that no set is uninformative, or its sentence starts "No set met its registered bars; {list}". Everything else falls to "mixed", which prints no summary.

### F6 (minor to major, wording). Three fixed texts read more strongly than the bars

1. Pattern "seen families only": "the result shows that the fitted rule holds on fresh orbits of those families". The bars ask for a median within a factor and for a margin over one constant; none asks for a share of near pairs right, and on H (and, by F1, perhaps on D) one fixed radius meets them. Repair: "met its registered bars" in the place of "holds".
2. Section 11, meaning of "all sets": "P is a quantity from the orbit that says ... how far the regular neighbours of a linearly stable orbit extend, on six families". For H the protocol itself says that only the size at the median is tested. Repair: add "on two of them (D and H) only the size at the median, and for D its spread, was tested".
3. The per-set sentences of D, set C2, L, H and U do not name the horizon; only the sentence of A and the pattern sentences carry "over 2,000 periods". A sentence quoted alone ("As a radius the rule did not transfer to this family") has no horizon. Repair: add "over 2,000 periods" to each.

### F7 (minor). A censored orbit has no x and one near pair

On every registered ladder an orbit with a censored radius has exactly one near pair, against 1 or 2 (A, set C2), 3 to 5 (D, L) or up to 8 (H, U) for an orbit with a radius inside the ladder (`console_rt06.log`, block 2). It has no x. A set stays informative with up to one third of its radii censored. A rule that is wrong on every censored orbit therefore loses little on the near-pair bars and nothing on the bars on x. In development no in-scope radius is censored, so this did not show. Repair: decide the size bars on the median of x with censored radii at their coded values (the script already computes it as `median_x_with_coded_radii`; a median does not depend on the coded value while fewer than half of the radii are censored on one side), or lower the limit of one third.

### F8 (minor). On the ladders of H and U the weight of an orbit in the near-pair share depends on its measured radius

The ladders of H and U mix half-decade, quarter-decade and eighth-decade rungs. An orbit has 2 near pairs when its radius lies below 0.001 and 8 when it lies near 0.1 (`console_rt06.log`, block 2). The pooled share therefore weights orbits by the outcome. On the development sets the pooled and the orbit-weighted value of "P minus C0" are +0.045 and +0.003 on R3, -0.022 and -0.008 on hier114, and equal on A, set C2 and L (`console_rt06.log`, block 3). Only bar U2 is exposed. Repair: report the orbit-weighted share beside the pooled one for H and U (no bar), and say in section 7.2 that the pooled share weights an orbit by its number of near pairs.

### F9 (minor). Bar A3: the negative controls lift the balanced accuracy

In the simulated design of A the balanced accuracy of P is 0.951 with the 80 linearly unstable orbits and 0.924 on the in-scope orbits alone; "linearly stable means regular" scores 0.789 (`console_rt02.log`). P with an added random error of 0.3 dex (in-scope balanced accuracy 0.83) still meets the bar of 0.88 in half of the samples. The bar is sound against the rules with no skill (shuffled predictions 0.68, probability 0.000). Repair: print the in-scope balanced accuracy in the sentence of A orbit-level; the script already computes it (`in_scope_only`).

### F10 (minor). A failed prediction removes an orbit before it is measured; a failed neighbour run leaves the count of its rung

`r3_predict.predict_row` wraps every candidate computation in one `try`; any exception gives status "error", `r3_run.group_of` then returns "predict_failed", and the orbit is counted and not measured (in a walk the next candidate takes its place). The protocol counts an abstention of P as wrong (section 7.7) but has no rule for a prediction that crashes on a linearly stable orbit. Likewise `r3_tables._by_orbit` drops neighbour records with status "error", so the share of the rung is taken over fewer neighbours, and `r3_run._run_jobs` stops until a rerun clears them; the protocol has no rule for an error that repeats. Neither case occurred on development orbits. Repair: one sentence in section 7.7: a linearly stable candidate whose prediction fails counts towards the 5 % limit of orbits without a finite P; a neighbour whose run fails twice is a neighbour that is "not regular".

### F11 (minor). Options of the analysis script that stay open

`r3_analyse.py` accepts `--design` (a set can be analysed with the bars of another set: `design_of_config_set` returns the given name before anything else), `--boot`, `--horizon`, `--orbits`/`--shares` and `--out`. `r3_run.py --stage analyse` passes none of them, and section 8.6 makes another command a deviation, so the risk is small. Two further loose ends: the "planned" number of neighbours of a rung is the largest count seen in the table, not the registered 32 (`r3_analyse.py` line 1047); step 5 of section 8.4 lets the independent agent choose "a sample of orbits". Repair: refuse `--design` and `--boot` when the config says `phase: test`; take 32 from the config; name the sample of step 5 (for example the earliest 10 in-scope orbits of each set).

### F12 (minor). The horizon hypothesis is close to decided by its construction

A radius can hardly grow with the horizon (set R3 between 1,000 and 2,000 periods: 5 smaller, 12 unchanged, 0 larger; `notes/13_round3_statistics.md` section 6.1). The short-horizon orbits start above the in-scope median, so any shrinking gives "closer", and no movement of the middle orbits gives a tie, "not closer". The in-scope orbits are read at 2,000 periods only. The development gap of 0.16 dex between the two groups is in part the reading error of F1: 12 of the 26 in-scope orbits but 3 of the 17 short-horizon orbits were measured on the nine-rung ladder. The hypothesis carries no bar, and its sentence gives the difference with an interval. Repair: add the share of the gap that closed, (d_2000 - d_8000) / d_2000, to the sentence.

### F13 (minor). "About a fifth of the draws of set L" should read "of the in-scope orbits"

Section 10.4 of the protocol. Of the 480 test candidates, 4.0 % have beta from 0.08 to 0.12 (`console_rt06.log`, block 6; parameters only). The fifth is the share among in-scope development orbits (12 of 55).

### F14 (minor). The sets are not independent, and section 7.11 multiplies their probabilities

Candidate i of U has the mass ratios of candidate i of H (protocol section 6.7), and the family of D is a slice of the family of H. A feature of the mass plane that moves one of these sets moves the others. The range 0.56 to 0.76 for "all ten bars of the seen families" assumes independence. Repair: say so beside the figure.

### F15 (minor). The two-stage figures of the protocol for L rest on a pool of 24

Known and stated (section 7.3). Recomputed: L2 is met with probability 0.846 (plain) and 0.694 (two-stage) from that pool. A rule as good as the development scores has close to one chance in three of missing L2 by sampling alone. No repair is proposed; the reader of a "not met" on L needs this figure in the report.

## 4. Blindness of set U: what was searched, and what was found

Method: file names and file contents under the campaign folder were searched for the id prefix `hpro114`; in the folder `results/114_unseen_family/prograde/` only key names and counts were printed, never a value, and nothing was computed.

- **Names.** Only `experiments/114_unseen_family/unseen_family_pro.py`, `test_unseen_pro.py` and the folder `results/114_unseen_family/prograde/` carry the family in their name.
- **Full orbit ids outside that folder.** Four ids of the form `hpro114-T0000`, in three test files, one generator, one README and the protocol, as examples of the id form. No table outside the folder holds a row of an hpro114 orbit. The rehearsal folder `dev_U` and the stand-in "U" of experiment 112 hold orbits with the prefixes `hier116` and `hier114` only.
- **Inside the folder.** No file holds a key named `tau`, `h3_max`, `rho_geo`, `E_perp`, `N3`, `rho_S2`, `S2`, `S4`, `kappa`, `rho_cov`, `rho_self`, `PE` or `PN`. The keys that do occur are those the protocol lists in section 6.7: verdict, margin, angles (`omega`), Krein signs (`sigma`), `twist_status`, `tau_err_rel` (the error estimate of the twist, not the twist), `delta4` and `delta_by_order` (distances of the angles from resonance lines, computed from the angles), K, scope flags, level shift per measured rung, and the pilot share curves and radii.
- **No test run exists**: `results/110_round3_test/test_run/` is absent, and `ROUND3_FREEZE_MANIFEST.txt` does not exist.
- **Checksums.** The stored lists of H and U, the three generators, the two exclusion lists, the C3 file and the candidate files of A, D and set C2 have the SHA-256 that Appendix A of the protocol prints (bytes hashed, files of U and of A, D, C2 not parsed).
- **Exclusion lists.** No test candidate of L equals an entry of `results/113_lagrange_dev/dev_exclusion_list.json` (227 entries; smallest distance in the unit box 0.0025), and none of H equals an entry of `results/116_hier_dev/dev_exclusion_list.json` (82 entries; nearest relative distance 0.023) (`console_rt06.log`, blocks 5 and 6).

Limit of this check: a value stored under another key name would not be seen. No file with the ending .parquet, .npz, .npy, .pkl, .h5 or .gz under the campaign folder contains the prefix as plain bytes; a compressed column would hide it.

## 5. What was tried and did not break

- **Rules with no skill against A1, C2-2 and L2.** C0 and C3 cannot meet "P minus C0" by construction (any fixed radius gives the answers of one of the cuts over which C0 is the best). Shuffled predictions meet them with probability at most 0.012, also in the two-stage draw.
- **Bar A3 against rules with no skill.** Probability 0.000 for shuffled predictions, C3 and "linearly stable means regular".
- **The half-decade ladders of A and set C2 do not cost a good rule its bars.** An "oracle" whose prediction is the centre of the fitted share curve with a random error of 0.2 dex meets A1 with probability 0.989 and C2-2 with 0.981; the ladder adds no bias to the median x (at most 0.006 dex) (`console_rt05.log`).
- **Bar H1 with the composition in X of the H test list.** The 66 opening candidates hold 27 orbits with X from 4 to 8 (the development set: 18 of 53). H1 is still met with probability 1.000; the expected median x moves from -0.118 to -0.127 (`console_rt06.log`, block 5).
- **Draw rule of the development sets.** R3 was a seeded uniform draw of its family, as the list of D is (`experiments/090_replication/README.md` section 4), so the stand-in is not skewed by a stratified design.
- **Tests.** `experiments/112_round3_stats/test_r3_analyse.py` and `experiments/110_round3_test/test_r3_protocol.py`: 42 pass in 2 s.
- **The analysis call of the pipeline** passes `--config` and `--set` only; rehearsal overrides are refused when the config says `phase: test`.

## 6. Limits of this review, and its weakest point

- **Weakest point.** F1 rests on an assumption that cannot be checked before the test: that the share curves of the 12 coarsely read orbits fall as steeply as those of the 14 orbits measured on finer rungs. The model-free check uses 8 orbits of another family and scatters widely (-0.14 to +0.10 dex). The direction of the effect is supported twice; its size is not known. The finding is that the protocol's figure of 0.004 to 0.015 cannot be relied on, not that 0.91 is the truth.
- The simulations use the stand-in tables that experiment 112 built; they were not rebuilt from the neighbour records. An error in those tables would pass through both analyses.
- Not reviewed: the numerics of `r3_predict.py`, `r3_candidates.py` and `r3_caps.py`, label v2, the guard that enforces the freeze, the cost table. The 108 pipeline tests were not run.
- F2 and F3 use what the experiment 114 README and the protocol print about the blind pilot of hpro114 (the span of the five radii; the share at the top rung of one orbit). They were used to judge how a sentence and a void condition could be read, for no bar, no prediction and no number of the rule. Acting on F3 would be a further use of the pilot and is the coordinator's call.
- One process was used throughout; total run time of the scripts about 2 minutes.

## 7. Files

| File | Content |
|---|---|
| `notes/14_round3_redteam_statistics.md` | this review |
| `notes/14_support/README.md` | how to run the scripts; run times |
| `notes/14_support/rt.py` | independent reader of rho_50, near pairs, x, C0 |
| `notes/14_support/rt01_bars_D_C2_L_H.py`, `console_rt01.log` | bar probabilities for D, set C2, L, H; P and the rules with no skill; plain and two-stage draw |
| `notes/14_support/rt02_bars_A.py`, `console_rt02.log` | the same for A, with the orbit-level bar |
| `notes/14_support/rt03_D_test_ladder.py`, `console_rt03.log` | set D on the test ladder under two share-curve models (F1) |
| `notes/14_support/rt04_D2_relative_form.py`, `console_rt04.log` | the paired form of D2 proposed as repair |
| `notes/14_support/rt05_oracle_on_half_decade_ladders.py`, `console_rt05.log` | a good rule on the ladders of A and set C2 |
| `notes/14_support/rt06_other_checks.py`, `console_rt06.log` | point values, near pairs per ladder, family-parameter rules (F2), H composition, exclusion lists, two-rung reading, D without a curve model, conclusion patterns |
