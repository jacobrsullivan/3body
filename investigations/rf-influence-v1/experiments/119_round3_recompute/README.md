# Experiment 119: the independent recomputation of the round-3 test (protocol 8.4, step 5)

**Status: code of step 5 of the registered test of round 3. Nothing in this folder is a verdict:
the verdicts of the test are those of the frozen script, and they stand in
`results/110_round3_test/test_run/r3_conclusion.md`.** The code was written on 27 December 2026
between 04:21 and 05:30 GMT by five AI agents of one run (`wf_89c19024-b6b`; their task texts are
in `notes/workflow_tasks/rf-influence-round3-recompute-wf_89c19024-b6b.js`). This README was
written afterwards, on the same day, by another agent (label "records") that wrote none of the
code and ran none of it. Paths are relative to the campaign folder
`investigations/rf-influence-v1`. No file of this folder is on the freeze manifest
`ROUND3_FREEZE_MANIFEST.txt`: the freeze was made a day earlier, and the test does not run this
code.

## 1. What this folder is

Round 3 tested a rule on fresh orbits after a freeze (`PROTOCOL_ROUND3.md`; `LOGBOOK.md` entries
19 to 21). Step 5 of section 8.4 of the protocol says that the conclusion is final only after an
independent recomputation, by an agent that wrote neither the pipeline nor the analysis script.
The step has three parts:

- (a) compare the six seals and the manifest checksum printed in the reports with those in
  `LOGBOOK.md`;
- (b) recompute, with own code, the measured radius of every orbit from the raw neighbour
  records, and the bar statistics from those radii and from the fixed predictions;
- (c) recompute the predicted radii of the earliest 10 in-scope orbits of each set, in selection
  order, from the stored preparation rows.

This folder holds the code of that step: one subfolder for part (a), two for part (b), which was
done twice by agents that did not see each other's work, one for part (c), and one for an
adversarial check of the four. The outputs are not here. Step 5 says that the recomputation
writes its files under `results/110_round3_test/` only, so every output is under
`results/110_round3_test/recompute/<label>/`, with the same label as the subfolder here. The
coordinator placed the code, which holds no output and no orbit table, under `experiments/`,
where the campaign keeps all code (`LOGBOOK.md` entry 22).

The terms used below, each defined in `PROTOCOL_ROUND3.md` section 2:

- **Set.** One of the six lists of test orbits A, D, C2, L, H, U (protocol section 6).
- **Neighbour, rung.** A neighbour is a motion started at a scale-free distance rho from a point
  of a repeating orbit. A rung is one distance at which 32 neighbours of an orbit were run.
- **Regular.** The label of one neighbour run over 2,000 periods (protocol 5.2).
- **rho_50, the measured radius.** The lowest distance at which the share of regular neighbours
  of an orbit falls through one half (protocol 5.4).
- **P, the predicted radius.** P = min(rho_geo, 1.41 / E_perp), computed from the orbit alone
  before any of its neighbours is run (protocol 3.3 and 3.4).
- **In scope.** An orbit about which the rule makes a statement (protocol section 4).
- **Bar.** A threshold for one statistic of one set, written into the protocol before the test;
  there are thirteen deciding bars (protocol 7.3).
- **Uninformative.** The verdict of a set for which a condition of protocol 7.6 holds, so that
  its statistics decide nothing.
- **Manifest, freeze.** `ROUND3_FREEZE_MANIFEST.txt` lists 93 files with their SHA-256 (a
  checksum); writing it was the freeze.
- **Seal.** The SHA-256 of the three checksum lines that fix the predictions of one set before
  its neighbour runs (protocol 8.4, step 1).
- **First pass.** The numbers that a recomputing agent wrote, with their checksums, before it
  opened any number of the frozen script. A second pass is a change made after a comparison.

## 2. The five subfolders at a glance

| Subfolder | Part of step 5 | Code files | Outputs and report |
| --- | --- | --- | --- |
| `a_seals_audit/` | (a), and an audit of the run record against protocol 8.6 | `common.py`, `s1_seals.py` to `s7b_selection_rule.py` (11 scripts), `s9_write_report.py` | `results/110_round3_test/recompute/a_seals_audit/` |
| `b1_radii_bars/` | (b), first time | `recompute_b1.py`, `compare_b1.py`, `sensitivity_b1.py`, `make_report_b1.py` | `results/110_round3_test/recompute/b1_radii_bars/` |
| `b2_radii_bars/` | (b), second time | `recompute_b2.py`, `compare_b2.py`, `supplement_b2.py`, `write_report_b2.py` | `results/110_round3_test/recompute/b2_radii_bars/` |
| `c_predicted_radii/` | (c) | `recompute_c.py`, `recompute_c_pass2.py`, `compare_c.py`, `cheap_checks.py`, `input_checks.py`, `basis_sensitivity.py`, `explain_c.py`, `build_report.py` | `results/110_round3_test/recompute/c_predicted_radii/` |
| `v_check/` | the adversarial check of the four | `v1_rules.py` to `v7_tables.py` (7 scripts) | `results/110_round3_test/recompute/v_check/` |

Each output folder holds a `REPORT.md`. The SHA-256 of the five reports at 05:30 GMT on
27 December 2026 are in `LOGBOOK.md` entry 22. Commands, what they print and where a rerun may
write: `REPLICATION.md` section 9.6 (the three recomputations of part (b)) and section 9.7 (the
rest), and the last section of each report.

## 3. The subfolders, one by one

### 3.1 `a_seals_audit/`: seals, manifest, record files, order, sentences, counts

What it does. Eleven scripts, each for one question, and one that writes the report from their
output. `s1_seals.py` recomputes each seal and the three checksums behind it and compares them
with `LOGBOOK.md` entries 19 and 20 in every place where the test printed them (the reports, the
tables, the stage logs, the conclusion, the coordinator's `seals.txt`): 270 comparisons.
`s2_manifest.py` hashes the 93 listed files and reads their times. `s3_records.py` and
`s3b_recheck.py` compare the checksums of the record files with `LOGBOOK.md` entry 21, check
that each file holds one record per planned job with no id twice and none in error, and count
the label changes of the re-check at another tolerance. `s4_order.py`,
`s4b_prefreeze_id_files.py` and `s4c_logbook_run_record.py` replay the order of the stages from
the pipeline's own logs, compare the run record of the logbook with them, and go through the
list of deviations of protocol 8.6. `s5_sentences.py` compares each printed sentence with its
template in Appendix C of the protocol and derives the pattern from the seven verdicts by the
rule of section 11. `s6_uninformative.py` evaluates every condition of protocol 7.6 for the six
sets, from the tables and again from the raw records with its own label and its own rho_50.
`s7_counts.py` and `s7b_selection_rule.py` compare the counts of the reports with the selection
files and with entry 20, and replay the selection rule on the stored groups.

How it was kept independent. The scripts import the standard library and their own `common.py`
and nothing of the campaign. The frozen files `r3_lib.py`, `r3_run.py`, `r3_workers.py` and
`r3_analyse.py` were read as text where the protocol leaves a byte form or a rule to the code
(for one thing, the byte form of the third checksum behind a seal); none was imported or run.
The agent read no file of another recomputation agent. Four of its own checks were wrong in
their first version; each is described in its report with both values, and none was a
difference in the record.

What it does not do. It recomputes no bar statistic and no predicted radius. For the six
verdicts "met" it shows that the sets are informative by its own counts and that the verdict
follows from the script's own bar values; the verdict "uninformative" of set U it reaches from
its own numbers.

Outputs. One `.json` file per script and `.tsv` tables of every single comparison, in
`results/110_round3_test/recompute/a_seals_audit/`, and `REPORT.md` there. The scripts take no
option for another folder and replace the files that are there: run them again in a copy of the
campaign folder only (`REPLICATION.md` section 9.7).

### 3.2 `b1_radii_bars/`: measured radii and bar statistics, first time

What it does. `recompute_b1.py` reads the raw neighbour records (`neighbours.jsonl`, and
`neighbours_long.jsonl` of sets D and U) and the fixed predictions (`predictions.csv`) of the six
sets, and computes the label of each of the 273,600 neighbour runs at 2,000 periods, the share
of every rung, rho_50 of every orbit, the near pairs, x, the thirteen bar statistics, the
conditions of protocol 7.6, the seven verdicts, the pattern, and the two secondary measurements
at 8,000 periods. `compare_b1.py` compares one pass with the tables and reports of the script.
`sensitivity_b1.py` measures how far the numbers depend on the places where the protocol text
left a choice. `make_report_b1.py` writes the report from those files.

How it was kept independent. The code was written from the protocol text alone and imports
numpy and the standard library; the registered numbers (ladders, thresholds, bars) are typed in
from Appendix A of the protocol, and the config is not read. The first pass was written, with
the checksums of its 19 files, at 04:25 GMT, before the agent opened `orbit_table.csv`,
`share_curves.csv`, a report of the script or the conclusion; `compare_b1.py` did not exist
then. The agent opened no file of the frozen code at any time and no file of another
recomputation agent. Nothing differed, so there was no second pass. One thing it knew in
advance: the task text named the verdicts of the script.

Outputs. `results/110_round3_test/recompute/b1_radii_bars/`: `first_pass/` (per set
`radii_<set>.csv`, `share_curves_<set>.csv`, `bars_<set>.json`; `summary.json`;
`SHA256SUMS.txt`), `first_pass_console.txt`, `first_pass_written_at.txt`,
`compare_first_pass/comparison.md` and `.json`, `sensitivity_of_readings.json`, `REPORT.md`.

### 3.3 `b2_radii_bars/`: measured radii and bar statistics, second time

What it does. The same task as b1, given to a second agent that did not see the first:
`recompute_b2.py` (the first pass), `compare_b2.py` (the comparison with the script),
`supplement_b2.py` (how close the data come to the places where the text leaves a choice or
applies a threshold), `write_report_b2.py`.

How it was kept independent. Written from the protocol text alone, with numpy and the standard
library; the registered numbers are typed from Appendix A. It reads the same three kinds of
file as b1 and, from `selection.json`, one count (the predictions that failed in stage 1, which
is 0). The first pass and the list of its 22 checksums, with the checksum of the code file, were
written at 04:25 GMT before the agent opened a table or a report of the script. The agent
opened no file of the frozen code and no file of another recomputation agent at any time. No
second pass was needed. Two things it had seen before the first pass, and says so: the verdicts,
which the task text named, and `second_plan.json` of D and U, which holds the pipeline's own
rho_50 of 12 orbits of set U; its code reads neither.

Outputs. `results/110_round3_test/recompute/b2_radii_bars/`: `first_pass/` (per set
`rungs_<set>.csv`, `radii_<set>.csv`, `stats_<set>.json`, and for D and U `long_rungs_<set>.csv`
and `long_radii_<set>.csv`), `first_pass_SHA256SUMS.txt`, `first_pass_console.txt`,
`comparison/`, `supplement/`, `REPORT.md`. `recompute_b2.py` refuses to write into a folder that
already holds its files.

### 3.4 `c_predicted_radii/`: the predicted radii of 60 orbits

What it does. For the earliest 10 in-scope orbits of each set in selection order, `recompute_c.py`
takes the stored preparation row of the orbit (`prep.jsonl`: masses, state, period, rotation,
scales, and the stability angles, signs, twist matrix and action unit), integrates the orbit
itself over one period, and computes kappa_exact, rho_S2, rho_geo, E_perp and P in two variants:
with a basis of the reduced normal space that the agent built itself, and with the frozen
function `rfi.neighbourhood.normal_basis`. No neighbour is integrated. `compare_c.py` compares
the values with `predictions.csv`. `recompute_c_pass2.py` is the second pass (below).
`cheap_checks.py` checks on every row of the six `predictions.csv` that P is the smaller of
rho_geo and 1.41 / E_perp, counts where the cap binds, and recomputes the scope flags.
`input_checks.py` checks that the inputs are the sealed files. `basis_sensitivity.py` and
`explain_c.py` give the numbers behind the explanation of the differences; they are diagnostics
and decide nothing. `build_report.py` writes the report.

How it was kept independent, and where it was not. The first pass was written from sections 2,
3.2, 3.3, 3.4 and 3.6 and Appendix A of the protocol before any file of
`experiments/110_round3_test` was opened, and its numbers were on disk with their checksum
(04:27 GMT) before the comparison. It reads no radius column of `predictions.csv`. It imports
three building blocks of the frozen library: the integrator (`rfi.dynamics.propagate` and
`rfi.dynamics.integrator`) and, for the second variant only, `normal_basis`. Step 5 names
`normal_basis` for that variant; it does not name the integrator, so an error of the frozen
integrator would be common to the script and to this recomputation. The own basis uses none of
the frozen functions. One diagnostic script, `basis_sensitivity.py`, imports three more of them
(`conserved_gradients`, `metric_diagonal`, `symmetry_directions` of `rfi.neighbourhood`) to look
at the conditions behind the frozen basis. After the first comparison
the agent read `r3_predict.py`, `r3_candidates.py` and `r3_caps.py` to explain the differences,
and wrote the second pass, which changes one thing: the arithmetic of the phase times is that
of the pipeline (five lines re-typed from the frozen code). The second pass therefore shows
that the stored predictions are what the frozen code gives from the stored preparation rows,
and not more (`LOGBOOK.md` entry 22).

What it found. kappa_exact and rho_S2 agree to 1.5e-14 (tolerance 1e-5). With the frozen basis
function and the pipeline's arithmetic, rho_geo, E_perp and P agree to 3.6e-15 (tolerance 1e-9)
on all 60 orbits. With the own basis the registered tolerance of 5 % is not met: 20 of 180
values on 10 of the 60 orbits lie outside it, the largest by +11.1 %. The agent did not change
its basis to reach agreement. The cause and the consequence are in section 5.

Outputs. `results/110_round3_test/recompute/c_predicted_radii/`: `own_values.jsonl` and
`selection_order.json` (first pass), `comparison_first_pass.json` and `.md`,
`own_values_pass2.jsonl`, `comparison_pass2.json` and `.md`, `cheap_checks.json`,
`input_checks.json`, `basis_sensitivity.json`, `explain.json`, `REPORT.md`. Every script refuses
to overwrite a file that exists.

### 3.5 `v_check/`: the adversarial check

What it does. An agent that wrote none of the four parts was asked to assume that the
recomputation is weaker than it claims. `v1_rules.py` checks that the record of the test was
not touched (the 34 checksums of `LOGBOOK.md` entry 21, the stage logs, the seals, the manifest,
file times) and searches for files outside `results/110_round3_test/` that name a test orbit.
`v2_own.py` is a third, short recomputation of part (b), written from the protocol text, without
numpy and without any code of the other agents; it also lists, for 5 orbits per set, every
neighbour at the two rungs around rho_50. `v3_compare.py` compares four sources value by value:
the script, b1, b2 and `v2_own.py`. `v4_c_check.py` recounts the comparison of part (c) with
`predictions.csv`. `v5_extra.py` recounts the re-check at another tolerance and the secondary
measurement of set D with the checker's own label. `v7_tables.py` prints the tables of the
report. The agent also ran `recompute_b1.py`, `recompute_b2.py` and `recompute_c_pass2.py` again
into a scratch folder, and ran the unchanged first-pass code of part (c) on all 512 in-scope
orbits of the six sets.

Exploratory. `v6_other_basis.py` puts the radii of that last run, computed with another basis
of the same space, in the place of column P and computes the bar statistics again. This was
computed outside the registered analysis: it is exploratory and decides nothing.

How it was kept independent, and where it was not. The scripts import nothing of the campaign;
`v5_extra.py` and `v6_other_basis.py` import the checker's own `v2_own.py`. The checker's own
recomputation is not blind: the agent had the verdicts from the task text and had opened one
report and one orbit table of the script, to learn their layout, before it wrote `v2_own.py`. It
read the frozen label code (`experiments/100_label_repair/label_v2.py`) for one purpose: to check
the names of the stored fields, which the protocol text does not give and which b1, b2 and its
own code had to take from the records.

Outputs. `results/110_round3_test/recompute/v_check/`: `REPORT.md`, `v1_rules.json`, `own/`
(`own_radii_<set>.csv`, `own_bars.json`, `spot_<set>.json`), `v3_compare.json`,
`v3_radii_four_sources.csv`, `v4_c_check.json`, `v5_extra.json`, `v6_other_basis.json`, and
`first_pass_code_of_agent_c_on_all_in_scope_orbits.jsonl`. The scripts replace their own output
files in the folder given with `--out`.

## 4. Independence in one table, and its limits

From `results/110_round3_test/recompute/v_check/REPORT.md`, section 2, where the checker verified
each line from the code and from the file times (GMT, 27 December 2026).

| Part | What its code imports | What its first pass reads | Written before the comparison? |
| --- | --- | --- | --- |
| a | standard library, its own `common.py`; frozen files read as text, none imported | records, logs, reports, `LOGBOOK.md`, the manifest | no first pass in this sense |
| b1 | standard library, numpy | `neighbours.jsonl`, `neighbours_long.jsonl`, `predictions.csv` | code 04:24:46; first pass 04:25:06 to 04:25:09; comparison script created 04:28:13 |
| b2 | standard library, numpy | the same three, and one count of `selection.json` | code 04:24:56; first pass 04:25:17 to 04:25:20; comparison script created 04:27:32 |
| c | standard library, numpy, the frozen integrator and the frozen basis function (one diagnostic script: three more frozen functions) | `selection.json`, `predictions.csv` (the columns `orbit_id` and `in_scope` only), `prep.jsonl` | code 04:25:27; first pass 04:27:01; comparison 04:27:28; second-pass code 04:30:06 |
| v | standard library (two scripts import the checker's own `v2_own.py`) | the same three kinds of file as b1 | not blind (section 3.5) |

Limits that the reports and `LOGBOOK.md` entry 22 state:

- The three recomputations of part (b) were written from one text by the same kind of author.
  Their radii, x values and bar statistics agree with each other in every bit; a reading of the
  text that all three share would not show as a difference among them.
- Every agent knew the verdicts of the script from its task text.
- The file times show the order in which files were written. They cannot show which files an
  agent opened before it wrote its code. The checks that do not rest on times are the reruns
  and the fact that the recomputed numbers differ from the script's in the last one or two bits,
  which a copy would not.
- Nobody integrated a neighbour again beyond the registered re-check at another tolerance. The
  linear-stability verdicts of stage 1, K and m by calculations B and C, the normal form behind
  the stability angles and the twist, the predicted radii of the 452 in-scope orbits beyond the
  registered 60 with the frozen basis, every statistic without a bar and every interval were
  recomputed by no one.

## 5. What the step found, in brief

The authority is `LOGBOOK.md` entry 22; the numbers are in the five reports.

- (a) 270 comparisons of seals and checksums, 0 differ; manifest 93 of 93; the 34 checksums of
  entry 21 hold; 318,872 records, one per planned job, no id twice, none in error; 32 starts and
  32 ends in the registered order.
- (b) Against the script, three codes give 657 measured radii with a largest relative difference
  of 1.6e-15 (tolerance 1e-9), 8,550 shares of which 0 differ, the 13 bar statistics with a
  largest difference of 7.8e-16 (tolerance 1e-9), and the same 7 verdicts and the same pattern.
  No bar statistic lies within 1e-9 of its bar.
- (c) As in section 3.4. The checker's run of the first-pass code on all 512 in-scope orbits put
  P outside 5 % on 48 of them (A 1, D 2, C2 0, L 10, H 14, U 21) and outside 10 % on 5, all of
  set H, the largest by +41.5 %. Cause: the 128 directions of the cloud behind rho_geo are fixed
  in the coordinates of the basis, and the frozen basis function returns a basis of a four-fold
  degenerate space that rounding decides, so another basis is another cloud. The coordinator
  states the consequence as a limit of the result and not as a deviation: the registered P is a
  number of the frozen code, fixed to the last digits only with bit-identical states.
- Exploratory, deciding nothing (`v6_other_basis.py`): with the other-basis radii no bar value
  of A, D, C2, L and H moves by more than 0.016, and every bar keeps its side.
- Set U is uninformative by the count of every part that made it: for 11 of its 64 in-scope
  orbits the share at the top rung is above 0.1. The frozen report of U prints two bar
  statistics; no verdict attaches to them.
- No difference in a measured radius, a bar statistic or a verdict exceeds the registered
  tolerances, and no deviation in the sense of protocol 8.6 was found. On that ground the
  coordinator called the conclusion of the test final as the script printed it.

## 6. Rules for anyone who runs this code

- `RFI_UNSEAL_LOCKBOX` is never set (most scripts stop if it is); nothing under `data/` is
  opened; no loader is run as a program. Call the scripts with `.env/bin/python -B` and
  `PYTHONDONTWRITEBYTECODE=1`, so that no `__pycache__` folder is written.
- Never start `experiments/110_round3_test/r3_run.py` or `r3_analyse.py` to "refresh" an input:
  the folder `results/110_round3_test/test_run/` is the record of the test
  (`REPLICATION.md` section 9.3). No script of this folder writes there.
- The outputs name test orbits. They are written under `results/110_round3_test/` only
  (protocol 8.4, step 6). The console output of `compare_b2.py`, `compare_c.py` and
  `v7_tables.py` names orbits too.
- The stored outputs under `results/110_round3_test/recompute/` are the record of step 5, and
  the checksums of the first passes are in the reports. A rerun goes into a new folder, or into
  a copy of the campaign folder: the scripts of `a_seals_audit/` and of `v_check/` replace
  their files, those of `c_predicted_radii/` and `recompute_b2.py` refuse where a file exists,
  and `recompute_b1.py` writes over what is there.
- This README names no test orbit. One file of this folder does in part: a comment in
  `a_seals_audit/s4_order.py` holds the mass pair of one orbit of set A (not a full id; the
  checker found it, and the coordinator left the file as written, `LOGBOOK.md` entry 22).
- The work was compiled by AI agents and reviewed by no human.
