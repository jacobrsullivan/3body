# Fact-check of `REPORT_part_B.md`

Written 25 December 2026 by an agent that did not write the report. The report was not edited.

Version checked: `REPORT_part_B.md`, 608 lines, file time 10:26:25 GMT, SHA-256
`b9150e90...89702`. Line numbers below refer to that version.

Paths are relative to the campaign folder. Short names: **frozen tables** =
`results/080_lockbox/liliao_large__nonhier135445/analysis/tables.md`; **run folder** =
`results/080_lockbox/liliao_large__nonhier135445`; **082**, **084**, **090** = the README of
that experiment.

Not read, as instructed: `results/090_replication/R2b`, `R4`, `analysis_amendment3`. No sealed
subset was loaded and `RFI_UNSEAL_LOCKBOX` was never set. Nothing under `results/`, `src/`,
`data/` or git was changed.

## 1. Result in brief

- **The confirmatory numbers are right.** Every count, share, interval and verdict of the four
  frozen verdicts and of R2 and R3 equals its source. No number of a pass mark is wrong.
- **37 items are not OK:** 6 WRONG, 7 OVERSTATED, 2 UNSUPPORTED, 6 WORDING (four of them a
  missing EXPLORATORY label on a use of experiment 084), 16 MISSING.
- **The largest gaps are in the deviations list (section 8).** Seven things that the files show
  are not in it: rows 22 to 28 below.
- **Nothing from R2b, R4 or `analysis_amendment3` appears** in the report.

## 2. What was checked, and how many items

| Kind of item | Count | How |
| --- | --- | --- |
| Numeric tokens outside code spans (numbers, counts, percentages, interval ends; the count includes section and list numerals) | 992 | each compared with the cited file; counted with a regular expression, by section: header 8, s1 134, s2 282, s3 139, s4 133, s5 54, s6 65, s7 76, s8 69, s9 32 |
| File paths and code names in backticks | 76 | each opened or listed |
| Statements of a verdict (four frozen verdicts in three places, 082's verdicts, R1 to R3, the overall rule) | 21 | compared with `verdicts.json` and `results/090_replication/analysis/tables.md` |
| Checksums | 7 | recomputed with `shasum -a 256` |
| File times | 9 | read with `stat` |
| **Total** | **1,105** | |

Recomputed with short scripts, not only read:

| Quantity | Recomputed from | Result |
| --- | --- | --- |
| 2 x 2 table, Y = 1 by stratum (primary, drift test, N = 1,000), sample sizes | run folder, `analysis/orbit_table.csv` | 78 / 63 / 0 / 276; 2, 19, 23, 34; equal to the report |
| Weighted balanced accuracy; unweighted; weighted share of linearly stable with Y = 0 | same | 0.97595; 0.90708; 0.4635; equal |
| Spearman of S0 to S5 with rho_50; S4 minus S0; censored share; 113 inside, 28 below | same | -0.0485, 0.2425, 0.8943, 0.7838, 0.8377, 0.2147; 0.88614; 0.1986; equal |
| Exact lower bounds of bar (i) for 34, 52, 54 of 64 | Clopper-Pearson, one-sided 95% | 0.42144, 0.71398, 0.74939; equal |
| Exact upper bound of bar (ii) | (1 - 0.05^(1/64)) x 0.96684 | 0.044213; equal |
| Bound with one event in un5 | beta quantile x 0.96684 | 0.06960; equal |
| C1-K predictions at K = 0 to 64; labeller A against B | same CSV | 0 / 0 / 141 / 276 at each K; 417 of 417; equal |
| Post-freeze counts by status and verdict; CPU seconds; cost per early target | run folder, `postfreeze/generated.jsonl`, `postfreeze/MANIFEST.json` | 139 / 335 / 64; 135 and 4; 35,417; 88.97; equal |
| 113-bit re-check runs by precision | run folder, `recheck_mp.jsonl` | 72 at 113 bits, 72 in double precision (row 2 below) |
| Difference of the two frozen `tables.md` | `diff` | the H-boundary verdict row and the post-freeze block only; equal to the report's item 6 |
| Plan-file checksums and file times | `shasum`, `stat` | equal to the report's item 8 |

## 3. Items that are not OK

Verdicts: WRONG (contradicted by the source), OVERSTATED (stronger than the source),
UNSUPPORTED (the cited source does not hold it), WORDING (a rule of `PROTOCOL.md` section 8 or
a missing EXPLORATORY label), MISSING (the source holds something the report needs and lacks).

| # | Location | What it says | What the source says | Source path | Verdict | Exact replacement text |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | s1, lines 58-59 | "135,445 planar orbits of one family, one per point of a grid of step 0.001" | The grid has more points than orbits: "135,445 of the grid points have an orbit; every (m_1, m_2) pair occurs once" | `data/liliao_large/PROVENANCE.md`, section `nonhier135445` | WRONG | "135,445 planar orbits of one family, at most one per point of a grid of step 0.001 (not every grid point has an orbit) with m1 from 0.8 to 1.1, m2 from 0.7 to 1.2 and m3 = 1;" |
| 2 | s1, line 84 | "Runs at 113 bits for 500 periods, each with a double-precision twin: 144" | 144 jobs = 72 runs at 113 bits + 72 double-precision twins; "72 matched" | run folder, `recheck_mp.jsonl` (field `prec`: 72 x 113, 72 x 0); frozen tables | WRONG | "Runs for 500 periods: 72 at 113 bits and their 72 double-precision twins / 144 / 17,801 / same" |
| 3 | s1, line 85; s3, lines 243-244 | "neighbours displaced along one mode"; "neighbours were displaced along single modes" | The mode-wise draw has three types: mode 1 only, mode 2 only, and mixed | `experiments/080_lockbox/README.md` section 3 ("three types"); `experiments/060_twist_dev/README.md` part 4 ("along mode 1 only, mode 2 only, and mixed") | WRONG | line 85: "Mode-wise runs (neighbours displaced along mode 1, along mode 2, or along both)". Lines 243-244: "For 12 orbits, neighbours were displaced in three ways (along mode 1, along mode 2, along both) and the action A_50 at which half stay regular (N = 2,000) was measured." |
| 4 | s6, line 446 | "Both labellers are double-precision programs agreeing with each other" | Labeller A has rungs at 80, 113, 160 and 224 bits and decided the 32 sampled undecided orbits at 80 bits; labeller B decided 5 of 417 at its higher rung | `PROTOCOL.md` section 2; 082, section 6(h); frozen tables | WRONG | "Both labellers are floating-point programs (double precision, with higher-precision rungs for orbits they cannot decide) that agree with each other; neither is validated numerics." |
| 5 | s7, line 450 | "The protocol asks that a positive result be seen again on orbits not used before." | The frozen text asks for "the same sign of effect on post-freeze orbits". "Orbits not used before" is Amendment 1's wording | `results/080_lockbox/PROTOCOL_as_frozen_v1.0.md` section 8; `notes/06_amendment_1_replication_plan.md` | WRONG | "The frozen protocol asks that a positive result show the same sign of effect on post-freeze orbits (`PROTOCOL.md` section 8). Amendment 1 widened this to orbits not measured before." |
| 6 | s8, line 561 | "Budget: iteration round 2 of 4 is in use; no further opening was made (`LOGBOOK.md` entry 8)." | Entry 8 does not mention the budget. Entry 7: "Iteration round 2 of 4 is in use (replication). Openings used: 1 of 3." Amendment 3: "Still iteration round 2 of 4 ... No lock-box opening is used." | `LOGBOOK.md` entry 7; `notes/08_amendment_3_replication_extension.md` | WRONG (source) | "Budget: iteration round 2 of 4 is in use; openings used: 1 of 3 (`LOGBOOK.md` entry 7; `notes/08_amendment_3_replication_extension.md`)." |
| 7 | s2, lines 181-184 | "Their excursion ratio is reproduced from the linearised equations alone: over 4,337 neighbours ..." ("their" = the 1,134 neighbours labelled departed at rho = 1e-4) | The 4,337 are other neighbours: the 32 at rho = 1e-5 of each orbit that are regular with the bound off | 084, section 4.1; `results/084_opening1_diagnosis/q1_summary.json`, key `linear_departure_check.neighbour_level` | OVERSTATED | "The excursion ratio is reproduced from the linearised equations alone. For 4,337 neighbours at rho = 1e-5 that are regular (N = 2,000) with the bound off, the correlation of the logarithms of the measured and the linear ratio is 0.94, and the two fall on the same side of the bound 10 for 96.2% (084, section 4.1; `results/084_opening1_diagnosis/q1_summary.json`)." |
| 8 | s3, lines 217 and 275; s9, line 595 | "the margin, which did not rank it at all"; "S0 carries no ranking at all in this family"; "a baseline that carried no information here" | S0: -0.048 [-0.213, 0.111]. The interval contains 0; it does not show zero | frozen tables, section H-graded | OVERSTATED | line 217: "far better than the margin, whose rank correlation with it (-0.048 [-0.213, 0.111]) cannot be told from 0." Line 275: "The baseline it beat, S0, shows no detectable ranking in this family (-0.048 [-0.213, 0.111])." Line 595: "S4 beat a baseline whose rank correlation here cannot be told from 0;" |
| 9 | s6, lines 412-413 | "The pipeline's cross-checks found no change of a regular / not-regular label (N = 2,000) and no opposite verdict." | The horizon check, in the same table, found 302 changed labels. The 113-bit check ran at N = 500, not 2,000. The tolerance check found 0 changes under the primary label and 1 with the bound off | frozen tables, section "Horizon flips and re-checks"; 082, section 6(i) | OVERSTATED | "The tolerance and 113-bit re-checks found no change of a regular / not-regular label under the primary label (tolerance at N = 2,000; 113 bits at N = 500), and labeller B gave no opposite verdict. Between N = 1,000 and N = 2,000, 302 of 133,440 neighbour labels changed and no Y." |
| 10 | s6, line 445; s9, line 580 | "re-checks cover every fourth neighbour and 9 orbits"; "9 orbits were re-run at 113 bits for 500 periods" | 72 neighbours were re-run: 4 at rho = 1e-4 and 4 at rho = 1e-3 for each of 9 orbits, all linearly stable | `experiments/080_lockbox/README.md` section 3 (stage recheck); run folder, `recheck_mp.jsonl`; 082, section 6(i) | OVERSTATED | line 445: "The tolerance re-check covers every fourth neighbour. The 113-bit re-check covers 72 neighbours (8 for each of 9 linearly stable orbits, at rho = 1e-4 and 1e-3) for 500 periods." Line 580: "72 neighbours of 9 orbits were re-run at 113 bits for 500 periods." |
| 11 | s9, line 569 | "an outcome label with a known flaw" | The frozen files show a sensitivity (the rows at bounds 30, 100 and off). That the label measures a beat of the linearised motion is from experiment 084 | frozen tables, section H-regular; 084, section 4.1 | OVERSTATED (and unlabelled use of 084) | "and an outcome label that is sensitive to its departure bound (the pre-registered rows of section 2) and that, on EXPLORATORY evidence (084), may measure a beat of the linearised motion." |
| 12 | s4, lines 371-372 | "the linearly stable part of this family mostly does not continue there" | No table tests this. The files give counts only: 4 of 139 generated orbits are linearly stable; 399 of 538 targets gave no orbit. The sentence is the logbook's reading | run folder, `postfreeze/MANIFEST.json`; `LOGBOOK.md` entry 8 | OVERSTATED | "Beyond the box nothing supports it: only 4 of the 139 orbits generated there are linearly stable, and P1 was wrong on each of them. The logbook reads this as the linearly stable part of the family not continuing there (`LOGBOOK.md` entry 8); no table tests that reading." |
| 13 | s8, item 8, lines 550-552 | "The sets, counts, seeds, horizons and bars in both config files agree with the present texts" | True for those five things. But `config_amendment3.json` adds two rules that the plan does not state: a budget of 60 CPU hours for R2b with orbits run in order of increasing T* (batches of at most 8), and the exclusion of records whose closure exceeds 1e-6. The registry row for R2b repeats the budget | `experiments/090_replication/config_amendment3.json`, keys `sets.R2b.budget`, `sets.R2b.closure_exclude_above`; `results/registry.csv`, last row; `notes/08_amendment_3_replication_extension.md` | OVERSTATED | add after that sentence: "The second config file adds two rules that the plan does not state: a budget of 60 CPU hours for R2b, with its orbits run in order of increasing T*, and the exclusion of records whose closure exceeds 1e-6. If the budget binds, R2b is the short-period part of the planned set; the coordinator should state the number of orbits run with the results." |
| 14 | s6, line 425 | "185 of 417 above the bound 1e-12; the largest, 5.95e-7, is in un5", source "frozen tables" | The frozen tables give 185 and 5.95e-7 only. The bound is in the config. The stratum is in 084 (exploratory remark) and 082 section 9 (exploratory) | frozen tables, last section; `experiments/080_lockbox/config_lockbox.json`, key `closure_bound`; `results/084_opening1_diagnosis/q5_summary.json`, key `closure_of_reference_states.un5` | UNSUPPORTED (by the cited source) | Source cell: "frozen tables (185; 5.95e-7); `experiments/080_lockbox/config_lockbox.json` (the bound); stratum from `results/084_opening1_diagnosis/q5_summary.json` (EXPLORATORY remark)" |
| 15 | header, lines 7-8; s2, lines 126-127 and 173-174 | "Every number is copied from the file named beside it, a script-written file where one exists"; bar (i) bounds 0.714 and 0.749 "from 082, section 5(c); the frozen tables give those counts only"; 0.0696 from "082, section 7" | The numbers are right, but a script-written file exists for each and is not the one cited. The frozen `summary.json` holds the bar (i) bounds for every label. 0.0696 is in no output file of 082; it is in 084's summary | run folder, `analysis/summary.json`, keys `h_regular.departure_30.verdict.condition_i.exact_lower_bound` (0.71398), `...departure_100...` and `...departure_off...` (0.74939); `results/084_opening1_diagnosis/q5_summary.json`, key `bar_ii_sensitivity` (0.069602) | UNSUPPORTED (machine-written source not cited) | lines 126-127: "Sources: frozen tables; the lower bounds of bar (i) outside the primary row are in the frozen `analysis/summary.json` (`h_regular.<label>.verdict.condition_i`) and were recomputed in 082, section 5(c)." Line 174: "would have given a bound of 0.0696 (`results/084_opening1_diagnosis/q5_summary.json`, EXPLORATORY; also 082, section 7)." |
| 16 | s6, line 419 | Labeller B: "on a margin of -19.1", source "084, section 8 (remark)" | Correct number (-19.12), from experiment 084; not labelled exploratory | `results/084_opening1_diagnosis/q5_summary.json`, key `labeller_b.largest_abs_differences` | WORDING (label) | Source cell: "frozen tables; margin of that orbit from 084, section 8 (EXPLORATORY, post hoc)" |
| 17 | s6, lines 429-431 | Flag-audit paragraph, "(084, section 8, a post-hoc remark)" | From experiment 084; labelled post hoc but not exploratory | 084, section 8, item 5 | WORDING (label) | "(084, section 8; EXPLORATORY, post hoc)" |
| 18 | s9, lines 581-582 | "A share of 0.86 against 0.90 is 3 neighbours of 64 (084, section 10)." | Cites 084 without the label. It is arithmetic (0.04 x 64 = 2.6) | 084, section 10 | WORDING (label) | "A share of 0.86 against 0.90 is 3 neighbours of 64." (drop the citation), or keep it as "(084, section 10, EXPLORATORY)" |
| 19 | s9, lines 595-596 | "a quantity of the linearised motion, added post hoc, did as well as S4." | From experiment 084 (L: 0.848 against 0.838; S4 minus L = -0.010 [-0.066, 0.046]); no citation and no EXPLORATORY label | `results/084_opening1_diagnosis/q4_tables.md` | WORDING (label) | "EXPLORATORY (084): a quantity of the linearised motion, added post hoc, ranked the radius as well as S4 (section 3)." |
| 20 | s2, lines 186 and 201; s3, line 244 | "the size of the regular region"; "regular-looking neighbours (N = 2,000, bound off)"; "at which half stay regular" | `PROTOCOL.md` section 2: every O3 number is quoted as "regular for N periods at distance rho". These three uses lack N or rho | `PROTOCOL.md` section 2 (Wording) | WORDING | line 186: "This says nothing about the size of the region where neighbours are regular for N = 2,000." Line 201: "(N = 2,000, rho = 1e-4, bound off)". Line 244: see row 3 |
| 21 | s5, line 387 | "C1-K is the exact stability calculation" | "No unqualified stable"; the calculation is of linear stability | `PROTOCOL.md` section 8 | WORDING (minor) | "C1-K is the exact linear-stability calculation" |
| 22 | s8, deviations list | absent | Amendment 2 set a rule for R1: further batches of 250 targets in the shuffled order until 48 linearly stable orbits or 1,500 targets. It was not carried out. Generation stopped at the first 500, and Amendment 3 declared R1 uninformative from a projection ("about 12" at 1,500) | `notes/07_amendment_2_postfreeze_subset.md`; `notes/08_amendment_3_replication_extension.md`; `results/081_postfreeze_subset/` (one file, `subset_0_500.json`) | MISSING | new item: "**Amendment 2's rule for R1 was not carried out.** It asked for further batches of 250 targets until 48 linearly stable orbits were found or 1,500 targets tried. Generation stopped at the first 500; Amendment 3 declared R1 uninformative from a projection ('about 12' at 1,500 targets). Seen: 4 linearly stable orbits among the 139 generated. *Effect:* on the replication verdict only." |
| 23 | s8, item 4; s4, table at lines 353-358 | pooled counts only | Amendment 2 promised: "counts are reported for both groups". Counts by group, computed in this fact-check: the 42 targets finished before the restart (t00000 to t00041): 16 generated, all linearly unstable; 26 not reached. The 500 of the shuffle: 124 generated (4 linearly stable, 120 linearly unstable), 312 not reached, 64 with a starting orbit that could not be refined. 4 targets are in both groups (1 generated, 3 not reached) | computed from run folder, `postfreeze/MANIFEST.json` (list `targets`) and `results/081_postfreeze_subset/subset_0_500.json` | MISSING | add under the table: "By group, as Amendment 2 requires (computed for this report from `postfreeze/MANIFEST.json` and `results/081_postfreeze_subset/subset_0_500.json`): the 42 targets finished before the restart gave 16 orbits, all linearly unstable, and 26 not reached; the 500 of the shuffle gave 124 orbits (4 linearly stable, 120 linearly unstable), 312 not reached and 64 whose starting orbit could not be refined. Four targets are in both groups. All 4 linearly stable orbits come from the shuffle." |
| 24 | s8, deviations list | absent | The frozen section 8 asks for the same sign of effect "on post-freeze orbits". R1 was the only post-freeze set. R2, R3, R2b and R4 are catalogue orbits, so the frozen requirement cannot be met whatever they show | `results/080_lockbox/PROTOCOL_as_frozen_v1.0.md` section 8; `notes/08_amendment_3_replication_extension.md` | MISSING | new item: "**The frozen replication requirement can no longer be met.** Version 1.0 asks for the same sign of effect on post-freeze orbits (section 8). R1 was the only post-freeze set and could not be built; the sets of Amendments 1 and 3 that remain are catalogue orbits. *Effect:* on the replication verdict: 'replicated' under Amendment 3 would not be replication in the frozen sense." |
| 25 | s8, item 5 | "It replaces a rule that could no longer be satisfied and adds condition (b)." | Amendment 3 also raises the shortest horizon of the Sofia set from 100 to 300 periods and counts distinct orbits. Each change answers a weakness already seen in R2. R2b contains R2's 40 records (25 distinct orbits), measured once already, so the plan's "before any orbit of the two sets below was measured" does not hold for them | `notes/08_amendment_3_replication_extension.md`; `notes/06_amendment_1_replication_plan.md`; 090, section 6.2 | MISSING | replace that sentence by: "It replaces a rule that could no longer be satisfied, adds condition (b), raises the shortest horizon of the Sofia set from 100 to 300 periods and counts distinct orbits. Each change answers a weakness already seen in R2 (S4's own interval containing 0; 32 of 40 records at 100 periods; 40 records for 25 orbits). R2b contains R2's 40 records, whose radii at the shorter horizon had been seen, so the plan's sentence 'before any orbit of the two sets below was measured' does not hold for those 25 orbits." |
| 26 | s8, item 8 | "all three plan files carry the file time 09:44:43"; "gives the Amendment 3 plan's time as 10:05 GMT, against 09:26" | Also true and not said: `PROTOCOL.md` has the same file time, 09:44:43, ten minutes after the copy time its own text states (09:34) and after the logbook's last change (09:34:15). `config_replication.json` gives the Amendment 1 plan's time as 06:05 GMT, against 06:00 in the plan | `stat` on `PROTOCOL.md`, `LOGBOOK.md`; `PROTOCOL.md`, head of "Amendments"; `experiments/090_replication/config_replication.json`, key `comment` | MISSING | add: "`PROTOCOL.md` carries the same file time (09:44:43), ten minutes after the copy time that its own text states (09:34) and after the last change of the logbook (09:34:15). The first config file gives the Amendment 1 plan's time as 06:05 GMT, against 06:00 in the plan." |
| 27 | s8, deviations list (item 4) | "with the frozen worker unchanged" | The driver of the restart is not a frozen file. `experiments/081_postfreeze_subset/run_subset.py` is not in `FREEZE_MANIFEST.txt`; it loaded the sealed catalogue again under the opening-1 token (to read the seed orbits) and called the frozen worker. `results/registry.csv` has no row for it; the opening-1 row names `run_all.sh` only | `experiments/081_postfreeze_subset/run_subset.py`; `experiments/080_lockbox/FREEZE_MANIFEST.txt`; `results/registry.csv` | MISSING | add to item 4: "The restart was driven by a script that is not in the freeze manifest (`experiments/081_postfreeze_subset/run_subset.py`). It loaded the sealed catalogue a second time under the opening-1 token, to read the seed orbits, and called the frozen worker. It has no row of its own in `results/registry.csv`. The protocol allows lock-box orbits as continuation seeds after opening 1 (section 4)." |
| 28 | s8, item 5 | "Seen: ... the count of 4 linearly stable post-freeze orbits." | By the plan's stated time (09:26) that count was read before the frozen scoring stage wrote its manifest (09:28:45) and before the final frozen analysis (files of 09:33). The stated time cannot itself be confirmed (item 8) | run folder, `postfreeze/MANIFEST.json`, key `written_utc`; file times of `analysis/`; `notes/08_amendment_3_replication_extension.md` | MISSING (minor) | add: "By the plan's stated time (09:26) this count was read from the generated orbits before the frozen scoring stage (09:28:45) and the final frozen analysis (09:33) had run. No frozen code or rule depends on it." |
| 29 | s4, lines 375-378 | "`LOGBOOK.md` entry 8 counts 38 finished before the stop, 4 of them also in the shuffle; the console log ... reports 42 skipped as done and 496 run. The total of 538 is the same." | The files settle it. 42 targets were finished before the restart (t00000 to t00041, the first 42 lines of `generated.jsonl`); 4 of them are in the shuffle; 42 + 496 = 538. The logbook's own figures (38 + 500 - 4) would give 534. The first 38 lines hold 22 not reached and 16 generated, the counts of `notes/07`; the next 4 are not reached | run folder, `postfreeze/generated.jsonl`; `results/081_postfreeze_subset/subset_0_500.json`; `results/080_lockbox/postfreeze_subset_console.log` | MISSING (the resolution) | "**Limits.** The logbook and the files differ on the early targets. `LOGBOOK.md` entry 8 says 38 were finished before the stop and 4 of the 500 were among them, which would give 534. The files give 42 finished before the restart (the first 42 lines of `postfreeze/generated.jsonl`; the restart's console log reports 42 skipped and 496 run), 4 of them in the shuffle: 42 + 496 = 538. The 38 of Amendment 2 is the count at which the cost was read. The baselines' scores were not recomputed independently (082, section 8)." |
| 30 | s7, lines 490-500 (Amendment 3 stub) | table and rules (a), (b) | The plan also states: uninformative with fewer than 30 orbits or more than one third censored; measurement as Amendment 1 (nine-rung ladder, 16 neighbours per rung, frozen thresholds and primary label, bound-off label beside it); mid horizon N/2; R4 orbits "with a computable twist" | `notes/08_amendment_3_replication_extension.md` | MISSING | R4 cell: "48 linearly stable orbits with a computable twist of ...". After line 500 add: "A set is uninformative with fewer than 30 orbits or more than one third off the ladder. Measurement as in Amendment 1: nine distances, 16 neighbours each, frozen thresholds and primary label, with the bound-off label beside it." |
| 31 | s7, lines 504-505 | "R4 is development-tier data." | R4's family, `liliao_large/roadmap_case2`, is the pilot family on which S4 was chosen and on which H-graded already read "met"; the pipeline's README calls that reading "not evidence" | `PROTOCOL.md` section 5; `experiments/080_lockbox/README.md` section 6 (last paragraph) | MISSING | "R4 is a fresh sample of the development family on which S4 was chosen (`PROTOCOL.md` section 5; `experiments/080_lockbox/README.md` section 6); 'met' there is weaker evidence than on a family not used in development." |
| 32 | s1, lines 44-46 | Balanced accuracy defined only through Y ("orbits with Y = 1 ... orbits with Y = 0") | Sections 4 and 5 use it for the linear-stability verdict, where the two classes are linearly stable and linearly unstable | frozen tables, sections H-compress and H-boundary | MISSING (definition) | "**Balanced accuracy.** The mean of the shares called right in each of the two true classes (Y = 1 and Y = 0 for H-regular; linearly stable and linearly unstable for H-boundary and H-compress); 0.5 is chance." |
| 33 | s3, lines 254-255 | "the modes' actions I (squared amplitudes)" | The actions are signed: I_j = 2 pi sigma_j abs(z_j)^2. Without the sign, the rule "keep the ratios with sigma_j d_k / (tau k)_j >= 0" has no stated reason | `experiments/060_twist_dev/README.md`, "Conventions"; `src/rfi/normal_form.py`, `resonance_action` | MISSING (definition) | "which says how the angles shift with the modes' actions I (I_j = 2 pi sigma_j times the squared amplitude of mode j, so I_j has the sign sigma_j): omega becomes omega + tau I;" and at line 264: "Keep the ratios with sigma_j d_k / (tau k)_j >= 0, the only ones an action of the right sign can reach." |
| 34 | s3, line 262 | "(tau k)_j be component j of tau times k" | Same as the README. The code uses tau transposed times k (`a = tau.T @ k`), which is what "k.(omega + tau I)" needs; the two agree for a symmetric tau, and the tool reports the asymmetry as `tau_asym` | `experiments/060_twist_dev/README.md` part 4; `src/rfi/normal_form.py`, `resonance_action`, `scores` | MISSING (footnote; formula otherwise OK) | add: "(the code takes tau transposed times k, `rfi.normal_form.resonance_action`; the same for a symmetric tau)" |
| 35 | s8, item 9, and s7, lines 477-479 | The overlap of R2 with the opened family is in section 7 only | It is a point about what a replication set contains; section 8 lists the other points of this kind | `results/012_canonical/lockbox_orbits_in_open_tiers.csv` (orbit `orb-202096`) | MISSING (minor) | add to item 9: "One R2 record is the equal-mass member of the opened family (section 7)." |
| 36 | s8, item 3 | "before any radius had been measured on its sets" | True for the orbits. For R3's family the pilot had measured other orbits: "28 of 31 censored" | `notes/06_amendment_1_replication_plan.md`, table of sets; 090, section 6.1 | MISSING (minor) | "before any radius had been measured on the orbits of its sets (the pilot had measured other orbits of R3's family: 28 of 31 off the ladder)." |
| 37 | s7, line 462 | R1 "needed 30 to 48", source `notes/08` only | `notes/08` gives the minimum 30; the 48 and "30 to 48" are in the other two files | `notes/06_amendment_1_replication_plan.md`; `LOGBOOK.md` entry 8 | MISSING (source) | Source cell: "`notes/08_amendment_3_replication_extension.md`; `LOGBOOK.md` entry 8" |

Counts: WRONG 6 (rows 1 to 6), OVERSTATED 7 (7 to 13), UNSUPPORTED 2 (14, 15), WORDING 6 (16 to
21), MISSING 16 (22 to 37).

## 4. Items checked and found OK

| Location | What was compared | Source | Verdict |
| --- | --- | --- | --- |
| s1, freeze table | 295 tests; three SHA-256 values; "no code file differed" | `LOGBOOK.md` entry 6; `shasum` of the three files (the frozen protocol copy hashes to `ee879276...`); `verdicts.json`, key `code_check` | OK |
| s1, sealed family | 13,315 / 121,213 / 917; mass ranges; T = 7.5397; "5 to 9" | run folder, `labels_summary.json`; `data/liliao_large/PROVENANCE.md`; `experiments/080_lockbox/README.md` section 8 | OK (except row 1) |
| s1, terms and hypotheses table | strata, thresholds 3.0, 1e-9, 10, 0.9, 64, 1e-4; every pass mark and "uninformative" rule | `PROTOCOL.md` sections 2 and 7 | OK |
| s1, "What was run" | 135,445; 10,432; 417; 32 / 32; 133,440; 189,405; 33,360; 40,727; 17,801; 5,184; 12; 22,589; 196; 60; 721; 538; 35,417; 8.5 hours; 10 workers | run folder, `labels_summary.json`, `stages.jsonl`, `postfreeze/MANIFEST.json`; frozen tables; `LOGBOOK.md` entry 7 | OK (except rows 2, 3) |
| s1, verdict table | four verdicts and 14 numbers | `verdicts.json` | OK |
| s2, 2 x 2 table | six rows, all cells, intervals, worst-case values | frozen tables, section H-regular; bar (i) bounds also in `analysis/summary.json` | OK |
| s2, stratum table | 9 strata x 6 columns; 96 = 64 + 32 | frozen tables (five "By stratum" tables; "O1 x O3 by stratum") | OK |
| s2, error rates, baselines, neighbour labels of st4 | 0 of 276; 0.044; 63 of 141; 0.464 [0.355, 0.583]; four baseline rows; 3,206 / 648 / 191 / 35 / 15 / 1 | frozen tables | OK |
| s2, limits | 0.907; 0.875; 0.967; 0.0696 | frozen tables; 082, section 7; `results/082_opening1_recompute/recompute.json` (0.87489) | OK (source note in row 15) |
| s2, exploratory | 1,134; 1.61; 98.6%; 4,337; 0.94; 96.2%; class table (30, 20, 12, 1, 10, 7; 63, 37, 26, 1, 25, 11); 10 and 7; 11 and 0.78 to 0.89; 27, 26, -2.00003 to -2.00144; 12 of 12; 1.2e-3 to 3.8e-2; 3 of 11; 23 | `results/084_opening1_diagnosis/q1_summary.json`, `q1_tables.md`, `q2_summary.json`, `q2_second_solution.md`; 084, sections 4, 5, 10 | OK (except row 7); labelled EXPLORATORY |
| s3, measured radius and rank table | 113 inside, 28 below; seven rows with intervals; N = 1,000 column; drift-test and one-group intervals; calibration slope and intercept | frozen tables, section H-graded | OK |
| s3, formulas of S2 and S4 | inputs omega, sigma, tau, U, h2, h3; order limit 4; d_k; sign rule; S2 = (1/U) min; S3 = (2 pi / U) min(1/h2^2, 1/h3); S4 = min(S2, S3); cut-off fixed before the test | `experiments/060_twist_dev/README.md` part 4 and "Method"; `src/rfi/normal_form.py`, functions `scores`, `resonance_action`, `resonances`; `PROTOCOL.md` section 5 | OK (notes in rows 33, 34) |
| s3, exploratory | 1.26 / 1.31; 0.77 / 0.81; 2.24 / 2.01; 1.37; 2.53 / 1.46; 2.43; 113 and 137; 0.707 [0.503, 0.827]; 0.193 [-0.044, 0.416]; 0.848 [0.764, 0.905]; -0.010 [-0.066, 0.046]; 0.728 [0.602, 0.815]; factor 77 | `results/084_opening1_diagnosis/q3_tables.md`, `q4_tables.md`; 084, sections 3, 10 | OK; labelled EXPLORATORY |
| s3, start-state dependence | 15 pairs; 3e-5; 3e-4; 1.2 to 222; median 8.9; 10 pairs | 090, section 6.2; `results/090_replication/R2/set.json`, key `checks.orbit_identity` (largest ratios 1.00003, 1.00025, 222.0; 10 groups) | OK |
| s4, inside the box | four anchor rows x 10 values; two stratum rows x 9 pairs; gain 0.0483 | frozen tables, section H-boundary; `verdicts.json` | OK |
| s4, outside the box | 4,226; 0.2; 0.7 to 5 CPU hours; 38; 89; about 100; 500; 139 / 335 / 64; 135 and 4; 0 of 4; 2 of 135; 0.493; 1 of 52; 5 of 52; 0 of 35; 0.489; 21 baselines; 0.907; precedence rule | `notes/07_amendment_2_postfreeze_subset.md`; run folder, `postfreeze/MANIFEST.json`; `verdicts.json`; frozen tables; `experiments/080_lockbox/README.md` section 4, reading 7 | OK (except rows 12, 23, 29) |
| s5 | 0 / 0 / 141 / 276 and 0.500 at K = 0 to 64; K = 96, 128, 192, 256 rows; -334; 29 to 51, median 34; 128 to 192; 4 to 6 times; 32 to 64 | frozen tables, section H-compress; `results/084_opening1_diagnosis/q5_tables.md`, `q5_summary.json`; 082, section 5(e); 084, section 8 | OK; the larger K are labelled EXPLORATORY |
| s6, checks table | 417 of 417; 1.8e-10; 0.0053; 0 of 134,528; 917; 33,360; 805; 730; 72 pairs; 302 (296); 0 of 417; 0.998; 1.4e-4; 0 of 121,213; 0 orbits | frozen tables; 082, sections 6(g) to 6(i) | OK (except rows 14, 16) |
| s6, experiment 082 | 220 = 210 + 4 + 6 + 0; verdicts; how it was kept independent; what it compared against; what it does not cover | 082, sections 1, 2, 8; `results/082_opening1_recompute/comparison.json` (counts 210 / 4 / 6) | OK |
| s6, experiment 083 | "in progress at the time of writing" | `experiments/083_opening1_remeasure/README.md` does not exist | OK |
| s7, Amendment 1 and its sets | plan rule; R2 0.466 [0.109, 0.771], 0.075, 40 records; R3 33 of 48, 0.852 [0.493, 1.167], 9 distinct values; four caveats (0.219 [-0.112, 0.517]; -0.247 [-0.519, 0.076]; 25 orbits; 0.490 [0.089, 0.919]; 0.441 [0.053, 0.856]; 32 of 40 at 100 periods); "undetermined"; "not replicated under the rule of Amendment 1 (R1 uninformative)" | `results/090_replication/analysis/tables.md`, `orbit_table_R2.csv` (32 records with 100 periods), `check_headline.json`; 090, sections 1, 6, 10; `notes/06`, `notes/08` | OK (except rows 5, 37) |
| s7, overlap with the opened family | `hristov-stab971-0002` is the equal-mass member; not in the sample of opening 1 | `results/012_canonical/lockbox_orbits_in_open_tiers.csv` lines 26-27; no row `1.000_1.000` in the frozen `orbit_table.csv`; the record is in `orbit_table_R2.csv` | OK |
| s7, Amendment 3 stub | sets R2b and R4, 160 records, seed 20261226, horizons, rules (a) and (b), the three outcomes; the line "RESULTS: to be inserted by the coordinator" is present | `notes/08_amendment_3_replication_extension.md` | OK (additions in rows 30, 31) |
| s8, items 1 to 9 | Amendment 0; what the coordinator saw (34, 54, 0 of 276, 27, -0.05, 0.84, 0.89); Amendment 2; 084's file time 09:12; the two analyses; the four checksum fragments; 09:44:43; 10:05 against 09:26; smaller points | `PROTOCOL.md`, Amendments; `notes/06` to `notes/08`; `LOGBOOK.md` entries 7, 8; `stat`; `shasum`; `experiments/090_replication/config_replication.json`, `config_amendment3.json`; 082, sections 5(a), 7; 090, section 10 | OK as far as it goes (rows 6, 13, 22 to 28, 35, 36) |
| s9 | one family; masses 0.7 to 1.2; in-plane displacements; 2,000 periods, nine distances, 32 or 64 neighbours; 9 orbits at 1e-3 or 3e-3; two of six blocks; conditions of the KAM statement | `PROTOCOL.md` sections 2, 4, 7; 084, sections 5.1, 8, 10; `REPORT_part_A.md` section 7 | OK (except rows 8, 10, 11, 18, 19) |
| cross-references to part A | sections 1, 4, 6 (terms); 3 (table length); 5 (P1); 7 (KAM statement) | `REPORT_part_A.md` headings | OK |

## 5. The six questions of the task

| Question | Answer |
| --- | --- |
| (a) No statement stronger than its source | Seven are: rows 7 to 13 |
| (b) Confirmatory and exploratory kept apart; every use of 084 labelled | The sections keep them apart. Five uses of 084 lack the label: rows 11, 16, 17, 18, 19. Row 14 cites a confirmatory file for a fact that comes from an exploratory one |
| (c) Wording rules | No "proves", "forever", or novelty word. "Stable" is always "linearly stable" except in "exact stability calculation" (row 21). Three uses of "regular" lack N or rho (row 20) |
| (d) Deviations list complete against logbook entries 6 to 8 and the amendments, with what had been seen | Not complete. Missing: Amendment 2's rule for R1 not carried out (22); counts by group (23); the frozen replication requirement now unmeetable (24); what Amendment 3 changed after seeing R2, and R2b's overlap with R2 (25); `PROTOCOL.md` file time and the 06:05 time (26); the unfrozen restart script and the registry (27); post-freeze labels read before the frozen scoring (28). One source is wrong (6). One sentence is too wide (13) |
| (e) Formulas of S2 and S4 | They match `experiments/060_twist_dev/README.md` part 4 and `rfi.normal_form.scores`. Two additions are suggested: signed actions (33) and tau transposed in the code (34) |
| (f) Nothing from R2b, R4 or `analysis_amendment3` | Confirmed. The Amendment 3 section holds the plan and the stub line only |

## 6. Limits of this fact-check

- Numbers taken from README prose (082, 084, 090) were compared with a script-written file
  where one exists; where none exists the README is the only source (for example 082's "0.875"
  is in `recompute.json`, but "written without reading labeller A" is logbook prose).
- Nothing was re-integrated. The check is of the report against the files, not of the files.
- The counts by group in row 23 were computed here and are in no file of the folder; if they
  are used they need the tag "computed for this report".
- What was edited in the plan files at 09:44:43 could not be established (row 26). All four
  files contain the words "(file time)" beside their stated times; that is all the files show.
- Line numbers refer to the version named at the top; a later edit of the report shifts them.

## Corrector's dissent

Appended 25 December 2026 by the agent that applied the corrections; the text above is the
checker's and was not changed. Each of the 37 rows was opened at its source and found right
in substance, and each was applied. No row was left unapplied. On three rows the replacement
text was not used as written, for the reasons below.

- Row 27, "under the opening-1 token": not shown by a file. `run_subset.py` and
  `src/rfi/catalog.py` (line 75) only test that `RFI_UNSEAL_LOCKBOX` is not empty, and no
  output of the restart records its value. The report says "refuses to run unless the
  unsealing variable is set".
- Row 24, "can no longer be met": the files show that no planned set is post-freeze, not that
  none could be generated. The report says "is not met by any planned set".
- Row 18: the citation was neither dropped nor kept alone. The share 0.86 is now tied to one
  orbit of the frozen tables (`1.031_1.035`, 55 of 64), with 084 section 10 cited as
  EXPLORATORY for the same arithmetic.

Other departures from the exact replacement texts are of wording only: `PROTOCOL.md` section 8
bars the word "first", so "the first 42 lines", "the first 500" and "the first config file"
were written another way (rows 22, 26, 29); section 8 of the report was renumbered (items 5
and 7 are the additions of rows 22 and 24; the old items 5 to 9 are now 6 and 8 to 11).
`experiments/083_opening1_remeasure/README.md` did not exist when the corrections were made,
so the report's sentence on experiment 083 is unchanged.

## Addendum, 25 December 2026: parts added after the first check

Appended on 25 December 2026 at about 13:00 GMT by an agent that wrote neither the report nor the
replication code. The text above this heading was not changed. This addendum acts on finding 6
of `notes/11_completeness_review.md`.

**Version checked.** `REPORT_part_B.md` with 763 lines, file time 12:38:49, SHA-256
`98e199e9...bdf5`. **Version after the corrections.** 872 lines, SHA-256 `6258204e...7317`.
Line numbers below refer to the corrected version.

**What was checked.** (1) The five replacement sentences and rows 6 and 7 of section 5 of
`notes/11_completeness_review.md`. (2) Everything inserted into the report after the first
check: the block "Results of Amendment 3" of section 7 and its list of caveats. (3) The whole
report, read once from top to bottom, for statements that the Amendment 3 results or the
corrections of `notes/10_report_top_factcheck.md` had made stale.

**Rules kept.** `RFI_UNSEAL_LOCKBOX` was never set and no catalogue was loaded. No file was
changed except `REPORT_part_B.md` and this note; neither is in
`experiments/080_lockbox/FREEZE_MANIFEST.txt`. Git was not run. `LOGBOOK.md` entry 3 and
`data/liliao_large/PROVENANCE.md` hold flag counts of subsets that are still sealed, so they were
not read: they were searched for one exact string each, and only the match and a few words around
it were printed. The orbit index `data/derived/orbit_index.parquet` was read for the columns
`record_id`, `source`, `subset`, `orbit_id` and `family_id` only; its 33 column names include no
stability field.

### Part 1. Result in brief

- **Every number of the Amendment 3 block equals its source.** All values of the results
  table, the values quoted with the departure bound off, the counts and the CPU hours were
  found in `results/090_replication/analysis_amendment3/tables.md` and the logs.
- **The radii, the scores and the point values were recomputed and are equal.** For all 237
  orbits or records of R2b, R4, R2 and R3 the radius rho_50 was recomputed from the raw
  neighbour files with rules typed from sections 1 and 3 of the report: it equals the stored
  value exactly, under the primary label and with the departure bound off. S2, S3 and S4 were
  recomputed from the stored angles, Krein signs, twist matrices and normal-form coefficients
  with the formulas of section 3: S2 equals the stored value exactly, S3 and S4 to 2e-16
  relative. The script is in part 4 of this addendum.
- **Four statements were wrong or too strong and were corrected:** rows B5 and B13 (both in
  the block inserted after the first check), C7 and C11 of the table. Nine further statements
  had gone stale and were brought up to date.
- **Two of the replacement texts of `notes/11` were not used as written** (rows A1 and A7):
  one left out a label that the source requires, the other said "all" where one input is an
  exception.
- **Two things were established that the report had left open:** what was edited in the plan
  files (row C12), and that no orbit of R4 and none of the 76 other orbits of R2b has an
  earlier neighbour run in the folder (row B11).

### Part 2. Table of items

Verdicts as in section 3 of the first check: OK, WRONG, OVERSTATED, UNSUPPORTED, WORDING, MISSING,
and STALE (true when written, no longer true). "T3" is
`results/090_replication/analysis_amendment3/tables.md`; "R090" is
`experiments/090_replication/README.md`; "N11" is `notes/11_completeness_review.md`, section 5.

| # | Location (corrected version) | What it said | What the source says | Source file | Verdict | Change made |
| --- | --- | --- | --- | --- | --- | --- |
| A1 | s6, line 514 (was line 485) | "**Re-measurement (experiment 083):** in progress at the time of writing." | Finished. Part 1: 24 orbits (15 linearly stable, 9 linearly unstable), 48 further neighbours at each of four distances, 4,608 runs, 0 errors; `Y.primary.Y_differs` 0 of 24 (Y = 1 for 7 in both draws); `Y.departure_off.Y_differs` 1 of 24 (42 of 48 against 60 of 64). Part 2: 13 orbits, 832 runs to 8,000 periods; primary label 372 of 832 regular at 2,000, 4,000 and 8,000 periods, 0 flips, `Y_changed_2000_to_8000` empty; bound off: Y changes for one orbit of stratum un1. The README of experiment 083 calls everything beyond 2,000 periods exploratory | `results/083_opening1_remeasure/part1_summary.json`, `part2_summary.json`, `selection.json`; `experiments/083_opening1_remeasure/README.md` sections 0 to 3 | STALE | Replaced by a two-row table with these numbers. The text of N11 was not used as written: it says "48 new neighbours per distance" without saying that four of the nine distances were used, and it gives the 8,000-period result without the EXPLORATORY label that the source requires |
| A2 | s7, line 536 (was line 501) | "An extended plan is running." | Run and analysed: T3 written 12:17:47; both sets "complete" | T3, sections "Set R2b" and "Set R4" | STALE | Replaced by the text of N11, with one sentence added that names the outcome |
| A3 | s7, line 579 (was line 538) | "**Amendment 3: extended replication (planned; ...)**" | as A2 | T3 | STALE | Heading changed to the text of N11; "The plan:" added before the table of sets |
| A4 | s8, item 10, line 794 (was lines 684 to 686) | "If the budget binds, R2b is the short-period part of the planned set ... *Effect:* none visible on the sets already reported; possible on R2b." | `stopped_by_budget` false; `orbits_in_the_list` 101; `cpu_hours_spent` 18.2986; budget 60. Log: "0 not followable in double precision (closure after one period above 1e-06)" | `results/090_replication/R2b/budget.json`; `results/090_replication/logs/prepare_R2b.log` | STALE | Replaced by the text of N11. Added: the logbook says both rules were in the task given to the agent (`LOGBOOK.md` entry 9, disclosure 3) |
| A5 | s9, line 826 (was line 707) | "One result of four was positive, and its replication is not complete." | S2 "replicated", S4 "replicated on one further family set", and "not replicated under the rule of Amendment 1 (R1 uninformative)" | T3, section "Verdicts"; `summary.json` of the same folder, key `overall` | STALE | Replaced by the text of N11, with a clause added: no replication set meets the frozen requirement of post-freeze orbits |
| A6 | s3, line 250 (N11 row 6) | no range of the measured radius | Of the 141 linearly stable sampled orbits 28 have the code "below the ladder" and 113 are inside; largest value 0.010668; smallest value inside the ladder 2.08e-5 (recomputed) | run folder, `analysis/orbit_table.csv`, columns `rho50_primary`, `rho50_code_primary`, `S_bin` | MISSING | Added: "The measured radius lay between below 1e-5 (the 28 orbits) and 0.0107; the smallest value inside the ladder is 2.1e-5", tagged "computed for this report" |
| A7 | s3, line 293 (N11 row 7) | no statement of where the inputs of S2 and S4 come from | "compute the order-3 Taylor expansion of the reduced symplectic return map, the stability angles, the Birkhoff normal form to order 4 (the 2 x 2 twist matrix)"; Method, step 3: "var_ode_sys of order 3"; step 4: the return map; step 6: the normal form. U = T \|H\| needs the period and the energy only | `experiments/060_twist_dev/README.md`, "Purpose" (line 14), "Method" (steps 3, 4, 6), "Conventions" | MISSING | Added. The text of N11 says "All of them come from the Taylor expansion"; U does not, so the sentence reads "All of them except U" |
| B1 | s7, line 596, lead of the results block | "every number from `.../tables.md`" | The list under the table also cites a log, and the paragraph after it cites the frozen tables (0.894) | the block itself | WORDING | "The numbers of the table and of the list under it are from ... unless another file is named" |
| B2 | s7, results table, row R2b | 101; 93 / 8 / 0; S0 -0.281 [-0.448, -0.107]; S2 0.425 [0.227, 0.593]; S2 - S0 0.706 [0.453, 0.940]; met; S4 0.114 [-0.097, 0.309]; S4 - S0 0.395 [0.205, 0.583]; not met, condition (b) fails | The same. Recomputed from `orbit_table_R2b.csv`: 101 orbits; codes 93 / 8 / 0; S0 -0.2807, S2 0.4254, S4 0.1139; differences 0.7061 and 0.3947. Bootstrap repeated here with another random stream (2,000 replicates): S2 [0.223, 0.594], S4 [-0.096, 0.315], S2 - S0 [0.426, 0.931], S4 - S0 [0.198, 0.569]; (a) and (b) read the same | T3, lines 11 and 12; `orbit_table_R2b.csv` of the same folder | OK | none |
| B3 | s7, results table, row R4 | 48; 48 / 0 / 0; S0 -0.209 [-0.541, 0.101]; S2 0.940 [0.879, 0.965]; S2 - S0 1.148 [0.832, 1.454]; met; S4 0.932 [0.864, 0.962]; S4 - S0 1.141 [0.830, 1.444]; met | The same. Recomputed from `orbit_table_R4.csv`: 48 orbits, all inside the ladder; S0 -0.2086, S2 0.9395, S4 0.9324; differences 1.1482 and 1.1410. Another random stream: S2 [0.877, 0.966], S4 [0.864, 0.964], S2 - S0 [0.815, 1.441], S4 - S0 [0.810, 1.430] | T3, lines 13 and 14; `orbit_table_R4.csv` | OK | none |
| B4 | s7, lines 607 to 609 | "S2: replicated"; "S4: replicated on one further family set (R4). On R2b its own correlation has an interval that contains 0." | The same words; `overall.by_score` | T3, lines 18 and 20; `summary.json`, key `overall` | OK | none |
| B5 | s7, line 610 | "Under the rule of Amendment 1: not replicated, because R1 was impossible." | "not replicated under the rule of Amendment 1 (R1 uninformative) (stated by the specification; not computed here)". The files show that R1 was declared uninformative and not built, not that it could not be built (section 8, items 5 and 7 of the report; "Corrector's dissent" above, row 24) | T3, line 22; `notes/08_amendment_3_replication_extension.md` | OVERSTATED | "because R1 was declared uninformative and was not built (section 8, item 5). The analysis script copies this sentence from the plan and computes nothing for it." |
| B6 | s7, line 613 | Departure bound off: "the verdicts are the same (R2b: S2 0.573 [0.404, 0.692], S4 0.154 [-0.051, 0.345]; R4 unchanged)" | The same numbers; all four readings the same. On R4 the point values are the same and no rho_50 differs between the two labels (recomputed: 0 of 48); the intervals differ in the third digit because the two bootstraps use different random streams (R090, section 11.7) | T3, lines 28 to 31; `orbit_table_R4.csv` | WORDING | "R4 unchanged" replaced by "on R4 no rho_50 changes" |
| B7 | s7, line 615 (added) | nothing on how the earlier set R2 reads under the two conditions | R2, primary label: S2 0.257 [-0.086, 0.561], S4 0.219 [-0.112, 0.517]; (b) "does not hold" for both; "not met"; "for reference; not part of the new rule" | T3, lines 33 to 40; R090, section 11.1, last sentence | MISSING | One list item added |
| B8 | s7, line 618 | "R2b run: 101 distinct orbits, 14,544 neighbour runs, 18.3 CPU hours ... All 101 were measured; the 60 CPU-hour budget was not reached." | Log: "101 orbits x 144 neighbours = 14544 jobs"; "101 of 101 orbits measured; CPU spent 18.30 h of 60". Counted here: 14,544 lines in `R2b/neighbours.jsonl` (completed 7,871, close approach 6,575, escape 98); sum of `cpu_seconds` over the 101 orbits 18.2986 hours | `results/090_replication/logs/neighbours_R2b.log`; `results/090_replication/R2b/neighbours.jsonl`, `budget.json` | OK | "18.3" written as "18.30"; the closure rule and its two source files added |
| B9 | s7, line 618 (added); plan table, line 584 | plan table: "the 40 records of R2 are measured again" | The plan says so. As run, R2b has one record for each orbit: `records_of_R2` 40, `distinct_orbits_of_R2` 25, `selected_whose_record_was_measured_in_R2` 25. T3: `common_records` 25 | `results/090_replication/R2b/set.json`, key `checks.earlier_set_R2`; T3, line 173 | MISSING | Added to the list item of the R2b run: 25 of R2's 40 records are in R2b, one for each orbit of R2 |
| B10 | s7, line 625 (added) | no run facts for R4 | 6,912 neighbour results (completed 4,492, close approach 1,023, escape 1,397; counted here); "CPU of these neighbours 2.24 h"; sum of `cpu_seconds` 2.2401 hours | `results/090_replication/logs/neighbours_R4.log`; `R4/neighbours.jsonl`; `orbit_table_R4.csv` | MISSING | One list item added |
| B11 | s7, lines 630 to 641 | "On R4, and on 76 of the 101 orbits of R2b, it was registered before any measurement." | Supported, and now shown from files. (i) `config_amendment3.json` has file time 09:30:30 and holds the checksum `21b21309...483d` of the plan as implemented; the earliest neighbour stage of either set started 09:34:11. (ii) Search made here: the 44 files under `results/` whose records carry the key `rho_index` (neighbour runs, re-checks, mode-wise runs, conversions; the smoke folders of experiment 090 included) hold no record of any of the 225 catalogue records that the orbit index gives for the 48 orbits of R4 and the 76 orbits of R2b, outside each set's own file. The 25 other orbits of R2b are in `R2/neighbours.jsonl`; one of them, the figure-eight, is also in `results/050_o3_dev/` and `results/071_regular_pilot_verify/portability/benchmarks/` | `experiments/090_replication/config_amendment3.json` (`stat`, key `specification.sha256`); `results/090_replication/R4/stages.jsonl`; `data/derived/orbit_index.parquet`; the 44 files | OK (support added) | Sentence rewritten with the two supports and tagged "computed for this report" |
| B12 | s7, lines 636 to 638 | "The correlation is high on the two mass families (0.89 and 0.94) and moderate on the set of long equal-mass orbits (0.43)." | 0.894 (frozen tables, post hoc for S2), 0.940, 0.425. "The two mass families" can be read as R3's family, which the report calls "a second mass family" | frozen tables; T3 | WORDING | "high on the opened family and on the development mass family (0.89 and 0.94) and moderate on the published equal-mass set (0.43)" |
| B13 | s7, line 647, caveat 1 | "25 of the 101 orbits of R2b had been measured in R2, at a shorter horizon" | `common_records` 25; `with_the_same_horizon` 2 (`0001` at 1,000 periods, `0002` at 382); `with_a_longer_horizon_in_R2b` 23 | T3, lines 173 to 176; R090, section 11.8 | WRONG (for 2 of the 25) | "(23 of them for fewer periods, 2 for the same number)" |
| B14 | s7, lines 648 to 650, caveat 1 | "On the 76 orbits with no earlier measurement S2 gives 0.512 [0.316, 0.662] and both conditions hold (descriptive)." | 76 orbits; S2 0.512 [0.316, 0.662]; S2 - S0 0.879 [0.640, 1.064]; S4 0.018 [-0.223, 0.254]; "S2: met; S4: not met". Recomputed from `orbit_table_R2b.csv` without the ids of `orbit_table_R2.csv`: 76 orbits, S2 0.5122, S0 -0.3663, S4 0.0184 | T3, line 149 | OK | The S4 value and its reading added |
| B15 | s7, line 651, caveat 2 | "97 of its 101 orbits belong to the figure-eight family of the orbit index" | Recounted here from the orbit index: `family_id` of the 101 records is `EQ-FIG8` for 97, `EQ-E-r1p2`, `EQ-E-r1p3`, `EQ-E-r1p4` for one each and `LL-NH` for one (`hristov-stab971-0002`). R090: "the figure-eight and its satellites". `notes/10` (limits) had read the 97 and not recomputed it | `data/derived/orbit_index.parquet`; R090, section 11.2, item 3 | OK; WORDING (the family is the figure-eight and its satellites, not one orbit's family name) | Family name `EQ-FIG8` and "the figure-eight and its satellites" written out; tagged as recounted |
| B16 | s7, line 653, caveat 2 | "99 of the 101 were followed for 300 periods, one for 382 and the figure-eight itself for 1,000" | `{"300": 99, "382": 1, "1000": 1}`; recomputed from column `n_periods`: 99, 1, 1; the record with 1,000 is `hristov-stab971-0001`, orbit `orb-202058`, T* 9.2377, the figure-eight | T3, line 185; `R2b/set.json`, key `horizon_counts`; `orbit_table_R2b.csv` | OK | One sentence added: a radius measured on this set is a radius for 300 periods for all but two orbits |
| B17 | s7, line 656 (added) | nothing on the size of the S2 correlation on R2b | "On R2b the rank correlation of S2 is moderate ... Condition (a) is large there (0.71) in part because S0 ranks the measured radius backwards (-0.28 [-0.45, -0.11])" | R090, section 11.2, item 2 | MISSING | One caveat added |
| B18 | s7, line 658, caveat 3 | "R4 is a fresh sample of the development family, on which the scores were chosen. It is not a further family." | "R4 is a fresh sample of the family on which the scores were developed, not a new family"; `tier` "dev"; 48 selected, none in a sample of the pilot or the smoke test | R090, section 11.2, item 1; `results/090_replication/R4/set.json`, keys `tier`, `checks.selected_in_an_excluded_sample` | OK | none |
| B19 | s7, line 662, caveat 4 | "The frozen protocol (section 8) asked for the same effect on post-freeze orbits and for an independent recomputation. No replication set is post-freeze, and the replication numbers were checked only by their author's second script." | Frozen text: "the same sign of effect on post-freeze orbits, and an independent recomputation of its headline numbers by an agent that did not write the pipeline". R090, section 11.12: independent recomputation "has not been done; `check_headline_amendment3.py` is by the same author". Since then: `notes/10` recomputed five point values from the per-orbit tables, and this addendum recomputed radii, scores and point values (part 3 of this addendum) | `results/080_lockbox/PROTOCOL_as_frozen_v1.0.md`, line 226 to 228; R090, section 11.12; `notes/10_report_top_factcheck.md`, "Answers", item 2 | WORDING ("the same effect"); STALE ("checked only") | Rewritten: the frozen words; what the author's script did; what was recomputed for this report and what was not (twist matrices, intervals); "goes part of the way to the frozen requirement and does not meet it in full" |
| B20 | s7, line 660 (added) | nothing on the sample behind a radius of the replication | "16 neighbours per rung ..., double precision at tolerance 1e-18, no re-check at another tolerance or precision"; intervals over "orbits treated as independent" | R090, section 11.2, item 11, and section 11.12 | MISSING | One caveat added |
| B21 | s7, line 627 | "R2 and R3 recomputed by the same script ... agree with `results/090_replication/analysis/summary.json` in all 174 numbers compared" | `numbers_compared` 174; `largest_absolute_difference` 0.0 | `results/090_replication/analysis_amendment3/check_against_stored_R2_R3.json` | OK | none |
| B22 | s7, plan table, line 584 | "N = max(300, round(9,238 / T*)) periods, T* the scale-free period" | The T* of this formula is the catalogue's (`given.T_star`, 9.2377 to 794.41). T3 uses another scale-free period (that of the neighbourhood tool, smaller by the factor 15.59 for three unit masses). Checked: round(9238 / 9.2377) = 1,000; 9238 / (1.5528 x 15.59) = 382 | `results/090_replication/R2b/set.json`, keys `T_star_range`, `horizon_counts`; T3, line 131; R090, section 11.5, item 4 | WORDING | "T* the scale-free period as the catalogue gives it" |
| C1 | header, line 5 | "Written 25 December 2026." with no word on later changes | The report was changed after the first check: 608 lines then, 749 lines at 12:13, 763 lines at 12:38 | head of this note; `notes/11_completeness_review.md`, table of versions; `stat` | MISSING | One sentence added that names this addendum |
| C2 | header, line 21 | "**EXPLORATORY:** everything from experiment 084"; "replication verdicts under rules written before the measurement" | Experiment 083 marks its values beyond 2,000 periods as exploratory; 25 orbits of R2b were measured before the rule (B13) | `experiments/083_opening1_remeasure/README.md`, head; T3 | MISSING | Both qualified |
| C3 | s1, line 77 (added) | "One sealed family ... was opened once"; no statement of what "sealed" covers | `LOGBOOK.md` line 148, in entry 3: "one mass family of 135,445 (13,315 flagged stable)"; entry 6 is the freeze. `data/liliao_large/PROVENANCE.md` line 24 holds the same count. `REPLICATION.md` section 2: the scripts "were run during data acquisition, before the tiers were fixed"; "Three of them touch sealed information". `PROTOCOL.md` lines 116 and 130: all code reads through `rfi.catalog.load`; "the loader strips stability fields unless `RFI_UNSEAL_LOCKBOX` is set" | the four files named (the first two by search for one string) | MISSING (`notes/10`, F14; N11, row 1) | Paragraph added after "The sealed family". The spot check of 50 orbits that F14 mentions was left out: the section of `PROVENANCE.md` that holds it was not read (rules above) |
| C4 | s3, lines 241 to 243 | "The component S2 alone ranked it better than S4." | S2 was registered by Amendment 3, after the outcome of opening 1 was seen (`notes/10`, F31, F69) | `PROTOCOL.md`, Amendment 3, "Candidates and bars" | MISSING (label) | "S2 was not the registered score of this test, so that comparison is a reading made after the outcome was seen." |
| C5 | s3, line 345 (added) | start-state dependence shown on 15 pairs of R2 only | R2b: 59 orbits listed twice; largest ratio within a pair S0 1.00033, S2 1.00089, S3 264.4, S4 222.0; median ratio of S3 4.28; 40 pairs with S4 differing by more than 1%, 0 pairs for S2 | `results/090_replication/R2b/set.json`, key `checks.records_of_one_orbit`; R090, section 11.2, item 5 | MISSING | One sentence added |
| C6 | s4, line 443 | "The logbook and the files differ on the early targets" (entry 8 against the files) | Entry 9, disclosure 4: "42 targets had finished when the first job was stopped (38 at the time the amendment was written)" | `LOGBOOK.md` entry 9 | STALE (in part) | One sentence added in section 4; in section 8, item 11, "the logbook's count" now names entry 8 |
| C7 | s6, line 481 | "An independent recomputation from the raw stage files reproduced every compared number." | 210 equal, 4 equal within the Monte-Carlo spread, 6 with no counterpart; the post-freeze part not examined (the table of the same section; `notes/10`, F82) | 082; `results/082_opening1_recompute/comparison.md` | OVERSTATED | Rewritten with the four counts and the limit; the re-measurement (A1) added to the lead |
| C8 | s7, line 549 | R3: "a second mass family (`liliao_large/roadmap_case1`)" | Right. `REPORT.md` used the same words for `roadmap_case2` (`notes/10`, F40) | `notes/06_amendment_1_replication_plan.md` | OK | "not the development mass family, which is `liliao_large/roadmap_case2`" added, so that the two cannot be confused |
| C9 | s7, line 564 | `hristov-stab971-0002` "was not in the sample of opening 1" | Confirmed again: none of the 417 orbit ids of `neighbours.jsonl` of the run folder is a record of orbit `orb-202096`. The same record is in R2b (382 periods) | run folder, `neighbours.jsonl`; `orbit_table_R2b.csv` | OK | "The same record is one of the 101 orbits of R2b below." added |
| C10 | s7, line 573 | "The 090 numbers have not been recomputed by a second agent (090, section 10)." | True of the README. Recomputed here for R2 and R3 (part 3 of this addendum): rho_50 identical for 40 records and 48 orbits; R2: S0 -0.2467, S4 0.2189, S4 - S0 0.4657; R3: S4 - S0 0.8522, 15 / 0 / 33 | `results/090_replication/R2/neighbours.jsonl`, `R3/neighbours.jsonl`; `orbit_table_R2.csv`, `orbit_table_R3.csv` | STALE | Sentence rewritten: what the README records, what was recomputed for this report, and that the intervals were not |
| C11 | s7, "Limits", line 680; s8, item 6, lines 741 to 743 | "R2b holds R2's records again"; "R2b contains R2's 40 records, whose radii at the shorter horizon had been seen" | 25 of the 40 records, one for each orbit; 23 at a shorter horizon (B9, B13) | as B9, B13 | WRONG (40 for 25) | Both corrected. Item 6 also: "the Sofia set" explained; the reading of the 76 other orbits added; `LOGBOOK.md` entry 9, disclosure 2, cited for the order in which the README of experiment 084 was read, with "no file can show the order of reading" |
| C12 | s8, item 10, line 778 | "What was edited was not established here." | Recomputed here: `notes/06_amendment_1_replication_plan.md` with "06:00 GMT (file time)" replaced by "06:05 GMT" hashes to `0f89ff2b...7315c`; `notes/08_amendment_3_replication_extension.md` with "09:26 GMT (file time)" replaced by "10:05 GMT" hashes to `21b21309...483d`. Both are the checksums that experiment 090 recorded. The files as they are hash to `5468f96c...e187` and `11e985a1...ebd5`, as the report says. `LOGBOOK.md` entry 9, disclosure 1, states the same; N11 (section 10) had left it untested | the two plan files; `experiments/090_replication/config_replication.json`, `config_amendment3.json`, key `specification.sha256` | STALE | Rewritten: the edit is the time in the date line and nothing else; the clock times stay unconfirmed; the file-time bound of B11 added |
| C13 | s8, item 7, line 759 | "'Replicated' under Amendment 3 would not be replication in the frozen sense." | S2 now has that verdict (B4) | T3 | STALE | "The verdict 'replicated' that S2 has under Amendment 3 (section 7) is not replication in the frozen sense." |
| C14 | s8, item 11, line 801 (added) | code changes named for R2 and R3 only; nothing on what was looked at during the Amendment 3 runs | `code_changed_during_run`: `analyse_amendment3.py`, `check_headline_amendment3.py`, `run_neighbours.py`, in both folders. R090: `run_neighbours.py` changed "before any neighbour ran (file time 09:34:10)"; a code test measured `0001`, `0002`, `0004` at 09:35 (all three are ids of `orbit_table_R2.csv`); "A provisional analysis of the first 9 orbits of R4 was made at 09:38 ... No selection, score, threshold or rule was changed after it" | `results/090_replication/R2b/config_used.json`, `R4/config_used.json`; R090, sections 11.10 and 11.12; `results/090_replication/smoke_amendment3/R2b/neighbours.jsonl` | MISSING | Three sentences added |
| C15 | s9, line 858 (added) | "The graded result" paragraph ends before the replication | B4, B15, B16, B18 | as there | MISSING | One sentence added |
| C16 | s8, lead, line 687; s8, budget line 815 | "Four dated amendments"; "iteration round 2 of 4 is in use; openings used: 1 of 3" | Amendments 0, 1, 2, 3; `LOGBOOK.md` entry 10: "Lock-box openings: 1 of 3. Iteration rounds: 2 of 4" | `PROTOCOL.md`, "Amendments"; `LOGBOOK.md` entry 10 | OK | none |

Counts, by the first word of the verdict column: OK 13 (B2, B3, B4, B8, B11, B14, B15, B16, B18,
B21, C8, C9, C16); STALE 9 (A1, A2, A3, A4, A5, C6, C10, C12, C13); MISSING 14 (A6, A7, B7, B9,
B10, B17, B20, C1, C2, C3, C4, C5, C14, C15); WRONG 2 (B13, C11); OVERSTATED 2 (B5, C7); WORDING 5
(B1, B6, B12, B19, B22). Total 45 rows. For some rows with the verdict OK a clarification was
still added; the last column says so.

### Part 3. What was recomputed, and what was not

| Quantity | Recomputed from | Result |
| --- | --- | --- |
| rho_50 and its code (inside, below, above the ladder), primary label and departure bound off, final horizon | `neighbours.jsonl` of `results/090_replication/R2b`, `R4`, `R2`, `R3`; the rule of section 1 of the report (alive at N, MEGNO below 3.0, energy error at most 1e-9, largest excursion at most 10 times that of the opening period) and of section 3 (lowest rung with a share below 1/2, interpolated log-linearly; one third of the smallest rung when below) | equal to `orbit_table_<SET>.csv` for 101 + 48 + 40 + 48 rows: largest absolute difference of log rho_50 0.0; all codes equal |
| S2, S3, S4 | `prep.jsonl` of the same four folders (keys `twist.omega`, `sigma`, `tau`, `action_unit`, `h2_max`, `h3_max`); the formulas of section 3 of the report | S2 equal for all 237 rows (relative difference 0.0); S3 and S4 to 2.2e-16 |
| S0 from the angles (2 - \|2 cos(2 pi omega_j)\|, and the distance of the two) | the same keys | within 2.1e-3 relative of the registered S0, which is the margin stored by the labeller. Rank correlations with it: R2b -0.2807, R4 -0.2086, R3 -0.4906, the registered values; R2 -0.2511 against the registered -0.2467 (the likely reason, not examined further: R2 holds 15 orbits twice, and the order within such a pair turns on small differences of S0) |
| Rank correlations and differences, point values | the recomputed rho_50 and the scores of the per-orbit tables | R2b: -0.2807, 0.4254, 0.1139; 0.7061, 0.3947. Bound off: -0.3842, 0.5726, 0.1537. R4: -0.2086, 0.9395, 0.9324; 1.1482, 1.1410. R2: -0.2467, 0.2573, 0.2189; 0.5041, 0.4657. R3: -0.4906, 0.3616, 0.3616; 0.8522 |
| Intervals | bootstrap over orbits, 2,000 replicates, `numpy.random.default_rng(12345)`, from the per-orbit tables | ends within 0.03 of the stored ones (rows B2, B3); conditions (a) and (b) read the same for both scores on R2b and R4. The stored random stream was not reproduced |
| Counts of neighbour results by status | line count of the two `neighbours.jsonl` | R2b 14,544 (7,871 / 6,575 / 98); R4 6,912 (4,492 / 1,023 / 1,397) |
| Family of the R2b orbits | `data/derived/orbit_index.parquet` | row B15 |
| Earlier neighbour runs of the R4 and R2b orbits | 44 files under `results/` | row B11 |
| Checksums of the two plan files with the earlier date line | `hashlib.sha256` | row C12 |
| Range of the radius on the opened family | run folder, `analysis/orbit_table.csv` | row A6 |

Not recomputed: the twist matrices, angles and normal-form coefficients themselves (they are
read from `prep.jsonl`, which for R2b copies `results/061_twist_stab971/stab971.jsonl`); the
horizon N of each orbit (read from the per-orbit table, column `n_periods`); the stored
bootstrap stream; the mid-horizon column; anything of experiment 083 beyond the keys named in
row A1. Nothing was integrated.

### Part 4. The script of part 3

Run from the campaign folder as
`PYTHONDONTWRITEBYTECODE=1 nice -n 5 .env/bin/python <script> "$PWD" R2b R4 R2 R3`; it reads
four folders of `results/090_replication` and writes nothing. It took under a minute.

```python
import json, math, sys, collections
import numpy as np, pandas as pd
from scipy.stats import spearmanr
ROOT = sys.argv[1]
SETS = tuple(sys.argv[2:]) or ("R2b", "R4")
A = ROOT + "/results/090_replication/analysis_amendment3/"
for S in SETS:                       # part 1: rho_50 from the raw neighbour files
    tab = pd.read_csv(A + f"orbit_table_{S}.csv").set_index("id")
    cnt = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0, 0]))
    rhos = {}
    with open(ROOT + f"/results/090_replication/{S}/neighbours.jsonl") as f:
        for line in f:
            d = json.loads(line)
            N = int(tab.loc[d["orbit"], "n_periods"])
            h = d["horizons"].get(str(N))
            c = cnt[d["orbit"]][d["rho_index"]]          # [runs, regular (primary), regular (bound off)]
            rhos[d["rho_index"]] = d["rho"]
            c[0] += 1
            if h is None or not h["alive"]:
                continue
            if h["energy_err"] > 1e-9 or not (h["megno"] < 3.0):
                continue
            c[2] += 1
            if h["excursion"] / d["excursion_first_period"] <= 10.0:
                c[1] += 1
    ladder = [rhos[j] for j in sorted(rhos)]
    def rho50(sh):
        if sh[0] < 0.5:
            return ladder[0] / 3, -1
        for j in range(1, len(sh)):
            if sh[j] < 0.5:
                a, b = sh[j - 1], sh[j]
                x = math.log(ladder[j - 1]) + (a - 0.5) / (a - b) * (math.log(ladder[j]) - math.log(ladder[j - 1]))
                return math.exp(x), 0
        return ladder[-1] * 3, 1
    rows = []
    for o in tab.index:
        assert [cnt[o][j][0] for j in sorted(rhos)] == [16] * 9
        p = rho50([cnt[o][j][1] / 16 for j in sorted(rhos)])
        q = rho50([cnt[o][j][2] / 16 for j in sorted(rhos)])
        rows.append((o, p[0], p[1], q[0], q[1]))
    j = tab.join(pd.DataFrame(rows, columns=["id", "p", "pc", "q", "qc"]).set_index("id"))
    print(S, len(j), (np.log(j["p"]) - np.log(j["rho50_primary@final"])).abs().max(),
          (np.log(j["q"]) - np.log(j["rho50_departure_off@final"])).abs().max(),
          (j.pc == j["code_primary@final"]).all(), (j.qc == j["code_departure_off@final"]).all())
    for col, cc in (("p", "pc"), ("q", "qc")):
        s = {k: spearmanr(j[k], j[col]).correlation for k in ("S0", "S2", "S4")}
        print("  ", (j[cc] == 0).sum(), (j[cc] == -1).sum(), (j[cc] == 1).sum(),
              {k: round(v, 4) for k, v in s.items()}, round(s["S2"] - s["S0"], 4), round(s["S4"] - s["S0"], 4))

def scores(tw):                      # part 2: the formulas of REPORT_part_B.md section 3
    om, sg, U = tw["omega"], tw["sigma"], tw["action_unit"]
    tau = np.array(tw["tau"], float)
    best = math.inf
    for k1 in range(-4, 5):
        for k2 in range(-4, 5):
            if not (0 < abs(k1) + abs(k2) <= 4):
                continue
            x = k1 * om[0] + k2 * om[1]
            d = round(x) - x
            a = tau.T @ np.array([k1, k2], float)
            for jj in range(2):
                if a[jj] == 0.0:
                    continue
                I = d / a[jj]
                if sg[jj] * I >= 0 and abs(I) < best:
                    best = abs(I)
    S2 = best / U
    S3 = (2 * math.pi / U) * min(1 / tw["h2_max"] ** 2, 1 / tw["h3_max"])
    r = [2 * math.cos(2 * math.pi * w) for w in om]
    return min(2 - abs(r[0]), 2 - abs(r[1]), abs(r[0] - r[1])), S2, S3, min(S2, S3)
for S in SETS:
    tab = pd.read_csv(A + f"orbit_table_{S}.csv").set_index("id")
    mine = {}
    with open(ROOT + f"/results/090_replication/{S}/prep.jsonl") as f:
        for line in f:
            d = json.loads(line)
            if d["id"] in tab.index:
                mine[d["id"]] = scores(d["twist"])
    j = tab.join(pd.DataFrame.from_dict(mine, orient="index", columns=["mS0", "mS2", "mS3", "mS4"]))
    print(S, len(mine), [float((j["m" + k] / j[k] - 1).abs().max()) for k in ("S0", "S2", "S3", "S4")])
```

### Part 5. Limits of this addendum

- The check is of the report against the files. No orbit was integrated and no twist was
  computed.
- The recomputation of part 3 takes the inputs of the scores and the horizon of each orbit
  from files that the replication's author wrote. It is a second computation of the radii, of
  the score formulas and of the rank correlations by another agent, not a recomputation of
  the whole pipeline.
- File times are taken as they are (`stat`). A file time shows the last change of a file, so
  the bound of rows B11 and C12 (the plan's text existed by 09:30:30) holds only if no file
  time was altered.
- `LOGBOOK.md` entry 3 and `data/liliao_large/PROVENANCE.md` were searched for one string each
  and not read (rules above). Row C3 therefore rests on the two matching strings and on
  `REPLICATION.md` section 2.
- Parts of the report that were neither inserted after the first check nor touched by a
  correction were read once and not checked again number by number; section 4 of the first
  check, above, covers them.
- `REPORT.md` and `REPORT_part_A.md` were not edited. Rows 1 to 5 and 8 to 13 of the first
  table of N11 concern `REPORT.md` and are not acted on here.
