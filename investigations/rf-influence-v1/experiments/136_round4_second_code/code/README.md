# Second code for the round-4 predicted radii, written from the rule text alone

*27 December 2026. Written by an AI research agent (label "second-code") for the coordinator of the campaign `investigations/rf-influence-v1/`. Not reviewed by a mathematician or a statistician. Nothing here is a test result. No orbit of a round-4 test family was read or computed on. Paths are relative to the campaign folder.*

This folder holds a code that computes form R, form V, the comparator rho_S2 and the flags of `experiments/132_round4_rule/RULE_TEXT_ROUND4.md` from a preparation row. It was written from that text and from nothing else of the campaign. Its tables for the 855 development orbits and the 24 stand-in orbits are in `results/136_round4_second_code/second/`, with their SHA-256, written before any comparison with the library. This file does not compare the tables with the library; that is the coordinator's step.

**Second version (27 December 2026, agent label "second-code-fix-2").** After the coordinator's comparison one difference was reported to this code, on a made-up row (section 9). The code was changed in one place (`r4second 1.1`: the prediction no longer reads `twist.status`), both tables were written again, and the tables of the first run are kept as `dev_second_round1.csv` and `standin_second_round1.csv`. Sections 1 to 8 are the text of the first version with the changed passages marked "second version"; section 9 states what was done.

**Third version (27 December 2026, agent label "second-code-amend").** The rule text was amended (amendment 1, its section 11). The code was brought to the amended text (`r4second 1.2`), both tables were written again, and the tables of the second run are kept as `dev_second_round2.csv` and `standin_second_round2.csv`. Section 10 states, for every sentence of the amendment, whether the code did it already or what was changed, what was run, how many cells of the tables changed and why, and which text points remain. Section 3 (how to run it, the columns, the exit codes) is rewritten for version 1.2 and is the reference for a pipeline. In sections 1, 2 and 4 to 9 a passage that no longer describes the present code is marked "third version".

## 1. What was read and what was not

Read: the rule text (all of it, sections 0 to 10) and the three files of `results/136_round4_second_code/inputs/` (`README.md`, `dev_prep.jsonl`, `standin_prep.jsonl`).

Not opened, listed, imported or run: anything else under `experiments/132_round4_rule/` or `results/132_round4_rule/`; `experiments/130_round4_design/`, `results/130_round4_design/`; `src/`; the experiments 110, 117, 118, 119; `LOGBOOK.md`, `notes/`, the protocols, the reports, the pre-pilot lock; `experiments/136_round4_second_code/inputs_export/` (its name was seen in one listing of the parent folder; it was not opened). No search across the campaign folder was made. No git command was run.

Two things that a reader should know about this independence:

- Section 6 of the text states summary numbers of the library (flag counts, the spread between the two clouds, ranges on the stand-ins). They are part of the text, so they were read. After the two tables were written and their checksums stored, the corresponding counts of this code were set beside them (section 6 below). No file of the library was opened for this.
- The worked numbers of section 7 of the text were used to check the code step by step, as the task asks. The code was not changed to fit any of them: the first run gave every worked number (section 5).

Third version: the agent read the amended rule text (all of it, sections 0 to 11), the three input files and this folder with its results folder, and nothing else of the campaign (section 10.7). The amended text states, in its sections 6 and 11, what the library does at the amended places and figures of the comparison of round 2; they are part of the text, so they were read.

## 2. Files

| File | What it is |
|---|---|
| `r4second.py` | the code and its command line (version text `r4second 1.2 (27 December 2026)`; the first run used `r4second 1.0` and the second run `r4second 1.1`, kept as `results/136_round4_second_code/second/r4second_v1.0_round1.py.txt` and `r4second_v1.1_round2.py.txt`) |
| `check_worked.py` | reads the worked numbers out of the text file and compares each with this code |
| `test_cases.py` | branches of section 4.2 of the text, run with made-up or altered inputs |
| `cross_check.py` | this code with another integrator (scipy DOP853) against itself with the Taylor integrator |
| `summarise.py` | counts, cloud-to-cloud differences and timing from the two tables |
| `run_all.sh` | the run that wrote the two tables and `SHA256.txt` |

Results, in `results/136_round4_second_code/second/`: `dev_second.csv` (855 rows), `standin_second.csv` (24 rows), `SHA256.txt` and `WRITTEN_AT.txt` (written by `run_all.sh` at the end of the run, 27 December 2026, 13:27:42), the two run logs, `summary.json`, `worked_check.json` and `worked_check.txt`, `case_tests.txt`, `cross_check_dev.json`, `cross_check_standin.json`, `SHA256_checks.txt`. Second version: these names now hold the files of the second run (`WRITTEN_AT.txt`: 27 December 2026, 14:43:30); the files of the first run are beside them with `_round1` in the name (`dev_second_round1.csv`, `standin_second_round1.csv`, the two logs, `SHA256_round1.txt`, `WRITTEN_AT_round1.txt`, `SHA256_checks_round1.txt`, `summary_round1.json`, `case_tests_round1.txt`, `worked_check_round1.json` and `.txt`, `cross_check_dev_round1.json`, `cross_check_standin_round1.json`). Third version: the same names now hold the files of the third run (`r4second 1.2`); the files of the second run are beside them with `_round2` in the name, those of the first run with `_round1`. `summary.json`, `worked_check.*`, `case_tests.txt` and `SHA256_checks.txt` were written again with version 1.2; the cross-check with another integrator was not run again (its files of the second run are `cross_check_dev_round2.json` and `cross_check_standin_round2.json`).

## 3. How to run it (version 1.2; the reference for a pipeline)

### The command

One call computes one orbit set: one file of preparation rows in, one table out.

    cd <campaign folder>/experiments/136_round4_second_code/code
    PYTHONDONTWRITEBYTECODE=1 <campaign folder>/.env/bin/python -B r4second.py \
        --input <set>/prep_with_K_m.jsonl --output <set>/second.csv --workers 3

The script may be called from any working folder by its full path; it imports nothing of the campaign.

- `--input` (required): a text file, one JSON object per line (empty lines are skipped). Each object holds the fields `orb` and `twist` of section 2.1 of the text and, beside them at the top level of the line, the entries `K` and `m` (m as a list of two whole numbers; "no value" is `null`) [A1.6]. A top-level entry `id` is copied to the output; it enters no calculation. Every other entry is ignored; of `orb` and `twist` the code reads the ten entries of the table of section 2.1 and no others (`twist.status` is not read). **The preparation row as the pipeline writes it holds neither `K` nor `m` nor, necessarily, a top-level `id`: the caller adds them to each line.** A line without the entry `K` or `m` is treated like `null` (case 3).
- `--output` (required): the CSV table. It is written line by line to `<output>.part` and renamed to `<output>` when the last row is written. One row per input line, in the order of the input; the header line is always written.
- `--workers n` (default 1): n worker processes, each one core (the thread counts of the linear-algebra libraries are set to 1), beside the parent, which only reads and writes. The numbers do not depend on n. One process needs about 1 GB of memory at its peak (largest resident set 0.98 GB, measured once with version 1.2 on two orbits with one worker; 1.2 GB was measured once with version 1.0).
- `--no-k-check`: leave out the check on K of section 2.1 (column `K_text_check` stays empty). The check is no part of the prediction and changes no radius and no status [A1.7]; it integrates the reference orbit to T / 2, ..., T / 6 and nothing else.
- `--no-timing`: leave the six CPU columns empty; the file is then the same byte for byte on every run.
- `--first i --count c`: a slice of the input lines (counted without the empty lines, from 0).
- `--version`: prints `r4second 1.2 (27 December 2026)` and ends with exit code 0.

Standard output: nothing. Standard error: the version text, one line per finished row (`i/n id status case=... cpu=... wall=...`), and a last line `done: n rows; radius a, abstain b, failed c; wall t s`. (`cpu=` shows the first six characters of the number, so a value below 1e-4 seconds appears without its exponent; the table holds the full number.)

### Exit codes

| Code | Meaning | Files |
|---|---|---|
| 0 | the table is written: the header and one row per input line. Rows with the status `abstain` or `failed` are normal rows and do not change the exit code; the caller reads the column `status` | `<output>` |
| 1 | an unexpected error of the program (a Python traceback on standard error), among them a worker process that died | no file under the name `<output>` is written or replaced; `<output>.part` may be left with the rows finished so far |
| 2 | wrong command line (an option is missing or unknown) | none |
| 3 | the input cannot be read, or a line of it is not JSON or not a JSON object (the message names the line); nothing is computed | none |

Run with made-up files on 27 December 2026 (section 10.3): the codes 0 (three rows; six rows with abstentions and one `failed`; an empty input file, which gives the header alone), 2, 3 (file missing; a broken line; a line that is a list) and 1 (one worker of a test run killed).

### The rows: status and case

- `status` is `radius` (both forms give a number), `abstain` (both forms abstain) or `failed` ("prediction failed", cases 6 and 24: not an abstention [A1.20]).
- `case`: empty for `radius`. For `abstain` the number of section 4.2 under which the orbit is counted, one of 1, 2, 4, 8, 3, 9, 10, 15, 16 (the first that applies, in this order [A1.19]), or the word `non-finite` for the abstention of sentence [A1.23], which has no number in the text. For `failed`: 6 or 24.
- `note`: the reason in words (for `failed` the error message).
- A `failed` row holds `id`, `status`, `case`, `note` and `cpu_total`; every other cell is empty.
- An `abstain` row holds no value in any column of a cloud. It holds `rho_S2` and `kappa_exact` in the cases 3, 9, 10, 15 and 16 and not in the cases 1, 2, 4, 8 and `non-finite` [A1.21].
- A linearly unstable orbit and an orbit whose twist status is not "ok" are not known to this code (the label and `twist.status` are not read): the caller leaves such rows out or overwrites the result (section 2.2 of the text).

### The columns (156)

An empty cell means "no value". Floating-point numbers are written with the shortest text that reads back to the same double; +infinity is written `inf`. The column names and their order are those of version 1.1.

- `id`; `status`; `case`; `note` (above).
- `K`, `m_1`, `m_2`: the whole numbers that were used; empty when case 3 applies or when the row was not read that far (cases 1, 2, `failed`). `K_text_check`: K formed by the check of section 2.1 (not used). `period`.
- Step R4-4: `eig_miss`, `krein_map_1`, `krein_map_2` (signs of Omega(Re v_j, Im v_j)), `flag_krein_differs` (case 7: 1 when they differ from the stored signs).
- Step R4-5: `sv_ratio_min` (smallest ratio of singular values over the phases). Step R4-2: `sum_g_phases`.
- Step R4-7: `n_lines`, `n_lines_signdef`, `n_on_line` (pairs skipped because d = 0).
- Step R4-9: `turning_points`, `flag_turning_above_8` (case 17), `shape_points`, `hull_vertices` (this code's own working count; not the count that section 7 of the text prints), `h1_max`, `h2_max`.
- Step R4-11: `kappa_1`, `kappa_2`, `kappa_exact`, `rho_S2`, and the pair that gives it (`S2_k1`, `S2_k2`, `S2_n0`, `S2_mode`).
- Then 38 columns for each of three clouds, with the endings `_s1` (seed 1, the registered cloud: **`P_R_s1` and `P_V_s1` are the two registered forms**), `_s2` (seed 2, the second cloud) and `_own` (own directions, section 4): `rho_geo`, `rho_res`, `E_perp`, `cap`, `P_R` (form R), `P_V` (form V), `flag_cap_R`, `flag_cap_V` (the cap is the smaller radius), `flag_noline_R`, `flag_noline_V` (base radius infinite, case 12), `lambda_R`, `lambda_R_045`, `lambda_R_055`, `lambda_V`, `lambda_V_045`, `lambda_V_055`, `E_perp_045`, `E_perp_055`, `P_R_045`, `P_R_055`, `ratio_R`, `flag_ill_R`, `P_V_045`, `P_V_055`, `ratio_V`, `flag_ill_V`, `carrier_R` (k_1,k_2,n), `carrier_class_R`, `carrier_share_R`, `flag_signdef_carrier`, `carrier_V`, `carrier_class_V`, `carrier_share_V`, `posweight_R`, `posweight_V` (weight of the rays with a positive level), `mean_s1`, `mean_s2` (weighted means of the mode squares), `cloud_case`.
- **The second cloud (`_s2`), version 1.2.** The flags and the carriers of step R4-12 are not formed for it [A1.18]: the 19 columns `lambda_R_045`, `lambda_R_055`, `lambda_V_045`, `lambda_V_055`, `P_R_045`, `P_R_055`, `ratio_R`, `flag_ill_R`, `P_V_045`, `P_V_055`, `ratio_V`, `flag_ill_V`, `carrier_R`, `carrier_class_R`, `carrier_share_R`, `flag_signdef_carrier`, `carrier_V`, `carrier_class_V`, `carrier_share_V` are always empty with the ending `_s2`. `cloud_case_s2` is empty when the second cloud gives its values; 9 when a ray of the second cloud has no direction (case 22: every other `_s2` cell is empty, the base radii included); 16 when its E_perp is not a positive finite number at one of the three shares ([A1.24]: `rho_geo_s2`, `rho_res_s2` and the levels `lambda_R_s2`, `lambda_V_s2` are written, `E_perp_s2`, `E_perp_045_s2`, `E_perp_055_s2`, `cap_s2`, `P_R_s2`, `P_V_s2`, `flag_cap_R_s2`, `flag_cap_V_s2` are empty). In both the row keeps the status `radius` and its `_s1` values.
- **The cloud of own directions (`_own`)** is no part of the text. It is formed last and changes no status: when it gives no value, `cloud_case_own` holds 9, 16 or, for an error, 24, and the other `_own` cells are empty.
- `revolutions` (largest net number of turns of a pair over the record), `close_approaches` (local minima of the smallest pair distance on the fine grid), `steps_fine`, `steps_flow` (Taylor steps of the two integrations).
- CPU seconds of the worker process: `cpu_integration` (the two integrations), `cpu_geometry` (mode vectors, projectors, kappa, shape points, hull, the check on K, lines), `cpu_s1`, `cpu_s2`, `cpu_own`, `cpu_total`.

### Other ways to run, and the checks

- The run is deterministic: with `--no-timing` the output file is the same byte for byte at 1 and at 2 workers (checked on two orbits with version 1.0 and again with version 1.2), and the third run gave, for all 879 orbits, the text of the second run in every cell that both versions fill (section 10.5).
- The whole run: `sh run_all.sh 3`.
- The checks: `python -B check_worked.py <rule text> <dev_prep.jsonl> out.json out.txt`; `python -B test_cases.py <dev_prep.jsonl>`; `python -B cross_check.py <prep.jsonl> out.json <id> ...`; `python -B summarise.py dev_second.csv standin_second.csv summary.json`.

Libraries: the Python standard library; numpy 2.5.5 (arrays, `linalg.eig`, `linalg.svd`, sorting, the PCG64 generator for the variant "own directions"); heyoka 7.15.0 (Taylor integrator; the equations of motion and the variational equations are written out in this file as expressions, heyoka's own variational tools are not used); scipy 1.18.1 in the cross-check only (`solve_ivp`, method DOP853). mpmath is not used. Python 3.12.16.

## 4. How each step is computed

- **R4-2.** One Taylor integration of the 12 equations of motion with output at the 32,769 times (T x i) / N. g from the pair distances as (r_12^-2 + r_13^-2 + r_23^-2)^(-0.75). The running sum by `numpy.cumsum` (one addition after another, in order). j by a search in the s_i; f_g by the formula of the text with the slope first.
- **R4-3.** A second Taylor integration from time 0, of the 12 + 144 equations (state and flow matrix), with output at the 2,048 phase times and at T. Tolerance parameter 1e-18 in both integrations. d Phi / dt = (d f / d x) Phi is written out: the 2 x 2 blocks m_c (1 / r^3 - 3 d d^T / r^5) for the pairs.
- **R4-4.** `numpy.linalg.eig` of R(-theta) Phi_T; for j = 1 then j = 2 the eigenvalue nearest to exp(2 pi i omega_j) among those not taken, the first listed on a tie.
- **R4-5.** The 8 x 12 matrix A as the text writes it; its rows divided by their lengths; a singular value decomposition at every phase. The rank rule from the singular values; Pi = 1 - (sum of the outer products of the 8 right singular vectors of the row space).
- **R4-6.** The counter, the three multiplications and the shifts in unsigned 64-bit arithmetic of numpy; u_a = (float(floor(z / 2^11)) + 0.5) / 2^53 in double precision; the normal numbers by the formula of point 2; y = Pi n; s_j = |(y / |y|) . (W^-1 J Phi_g v_j)|^2.
- **R4-7.** In whole numbers of Python and doubles, as written.
- **R4-8.** For every ray the values (g_1 a_1 + g_2 a_2) / f of all counted lines, their largest and the first line that gives it. The level rule: an ordering of the negated values that keeps the order of equal values, cumulated weights in that order, the first position at which the cumulated weight reaches share x total x (1 - 1e-12), with the total taken as the last cumulated weight.
- **R4-9.** All shape points of all phases; of these the vertices of the convex hull from the point of largest h_1 to the point of largest h_2 (own code: the points that no other point exceeds in both coordinates, then a monotone chain). The excursion of a ray is twice the largest of sqrt(s_1) h_1 + sqrt(s_2) h_2 over these vertices, found by the angle of the ray among the edge normals with the two neighbours on each side tried as well. Against the largest over all 368,280 shape points, on 2,000 rays of each worked orbit, the difference is 0.
- **R4-10 to R4-13**, section 4: as written. The flags of step R4-12 are computed for all three clouds. (Third version: for the registered cloud and the cloud of own directions; not for the second cloud [A1.18].)
- **Own directions.** The same 2,048 phases and 1,024 directions per phase. For each ray four standard normal numbers c from numpy's `Generator(PCG64(136004))`, drawn phase by phase in one stream, and y = B c with B the 12 x 4 matrix of the four right singular vectors that span the null space of A at that phase. y / |y| is then uniformly distributed over the unit sphere of the reduced normal space, as in the text, but neither the generator of the text nor its projector route is used. Everything after y is the same code.

## 5. Checks

**Worked numbers of section 7** (`check_worked.py`; record in `results/136_round4_second_code/second/worked_check.txt` and `.json`, one line per comparison with the two values and the relative difference |second code / text - 1|). The numbers are read out of the text file by the script, not copied by hand. The inputs of orbits A and B in the text equal the rows `devL#047` and `devH#008` of `dev_prep.jsonl` as doubles.

| Group | Comparisons | Result |
|---|---|---|
| whole-number and exact items (a list counts as one comparison): the counters c and the values z of the four ray tables, 12 each; the numbers u_a of the four ray tables, the two check values of step R4-6 and u_0 of the second cloud, as doubles; step j of 8 phases; the lists of lines with order and class (33 and 32); the lines giving the levels of the four rays; counts of turning points and shape points; the flags; the carriers; the nearest pair of rho_S2; the input tables; section 7.3 (33 lines for K = 3, d to two decimals, 11 sign-definite lines for both sign pairs, 33 lines and the first 8 for K = 1) | 88 | all equal |
| numbers printed with 17 digits, orbit A | 190 | largest relative difference 1.07e-12 (a component d_1 of ray (0, 0)); the radii: rho_geo 1.3e-14, rho_res 5.1e-14, E_perp 1.3e-13, P_R 1.3e-13, P_V 5.1e-14, rho_S2 1.7e-14 |
| numbers printed with 17 digits, orbit B | 190 | largest 1.94e-13; the radii: rho_geo 7.0e-15, rho_res 6.6e-14, E_perp 1.9e-15, P_R 7.0e-15, P_V 6.6e-14, rho_S2 7.8e-16 |
| second cloud (seed 2), both orbits: rho_geo, rho_res, E_perp, P_R, P_V | 10 (among the above) | largest 6.2e-14 (A), 2.1e-14 (B) |
| first 256 directions per phase, both orbits, the same five | 10 (among the above) | largest 1.4e-13 (A), 7.1e-14 (B) |
| numbers printed with fewer digits (M, W, a row of Phi, traces, the tangent t, hull vertices, factors, shares, means of s_j, check values n_0 and n_1 of step R4-6) | 80 | all within half a unit of the last printed digit |
| vectors and lists: mode vectors, eigenvalues chosen, e_1 and e_2 (absolute differences), g_1 and g_2 of all lines | 24 | mode vectors 2.1e-12 of the largest entry at most; eigenvalues 3.9e-13; e_1, e_2 3.6e-11 and g_1, g_2 4.7e-10 (printed with 10 digits) |

Two items of section 7 could not be compared as numbers: the eigenvalue miss (both values are rounding: 1.16e-11 against 1.15e-11 for A, 5.57e-15 against 9.66e-15 for B), and the count of hull vertices (text point 17 below).

These differences of 1e-12 and below are smaller than the text leads one to expect for another integrator (2.6e-06 for another tolerance). The likely reason is that this code and the library use a Taylor integrator at the same tolerance; if it is the same package, the agreement on the worked numbers says little about the integration. For that reason:

**Another integrator** (`cross_check.py`; `cross_check_dev.json`, `cross_check_standin.json`). The registered cloud computed from states and flow matrices of scipy's DOP853 (rtol 1e-13, atol 1e-15, the right-hand side written in numpy) against the same from the Taylor integrator, on 10 development orbits (A#000, A#061, D#000, C2#000, U#000, H#039, devR2b#000, devR2b#017, devL#047, devH#008) and 2 stand-ins (light-00, medium-109). Largest relative difference of P_R and P_V: 1.2e-06 (devR2b#017, period 547, flagged ill-conditioned); the next largest 2.0e-09 (A#000); every other orbit below 7e-10. E_perp: 8.2e-09 at most. All flags and both carriers equal on the 12 orbits. This was not run on the other 867 orbits (DOP853 takes 9 CPU seconds for the period-547 orbit against 0.4 for the Taylor integrator).

**Branches of section 4.2** (`test_cases.py`; `case_tests.txt`), on altered copies of the row of orbit B: case 1 (9 alterations), case 2 (4), case 3 (5; rho_S2 and kappa_exact are returned and equal those of the unaltered row), case 4 (omega_1 moved by 0.001 turns; moved by 1e-6 it gives a radius), case 7 (a stored sign reversed: flag, no abstention), cases 12 and 19 (twist matrix set to 0: both base radii +infinity, both forms equal the cap, both flags "the cap is the smaller radius" 1, the carrier flag without a value, rho_S2 without a value by case 23), case 20 (orbit B itself), `twist.status` altered (second version: set to "failed", removed, set to null, set to 7; in each the status is `radius` and every cell but the CPU columns equals the unaltered row, registered cloud only), case 24 (two bodies at one place). Run on a part only: case 8 (the projector for a circular Lagrange solution), case 10 (the list of lines for omega_1 = 0.25), case 13 (levels for an empty list), cases 14 and 18 (the level rule on four made-up rays). Not run: cases 5, 6, 9, 15, 16, 17, 21, 22.

## 6. The two tables

Second version: written by `run_all.sh 3` (three workers) on 27 December 2026, 14:19 to 14:43, with `r4second 1.1`; `SHA256.txt` in the results folder (written by the run script before anything was compared):

    353d0a609c1185fd07709796a4552641b9f8781535b33ed46c387497bce75596  dev_second.csv
    f5edbdb10567716d5c474c39e3e12b88112e5db36a1e5f0b41660a1c597c34c8  standin_second.csv
    a9af807bcf8094ba1798955c0a92d1d588afb842bb8a83c418a5b261ef570bab  dev_second_round1.csv
    8b8e79bd1cb35406f25aedb0f6858e33a664f1a05548be827e3ed176a4c353e1  standin_second_round1.csv
    e0820152b82b9205ca419e74cd8a801b5b21d9be1c0c9a1496a344b904e2e51e  r4second.py

The two files of the first run (`r4second 1.0`, SHA-256 915e2088...f309, 13:27:42) have the checksums that `SHA256_round1.txt` stored for them under their first names. The new tables differ from those of the first run in the six CPU columns only: all 128,250 other cells of the 855 development rows and all 3,600 other cells of the 24 stand-in rows are equal as text (section 9). Every count and difference of this section is therefore the same for both runs; the CPU seconds below are those of the first run, and those of the second run are in section 9.

| | development (855) | stand-ins (24) |
|---|---|---|
| status `radius` (both forms give a number, all three clouds) | 855 | 24 |
| abstentions, by case | none | none |
| `failed` (cases 6, 24) | 0 | 0 |
| second cloud or own cloud without a value | 0 | 0 |
| case 7 (signs differ from the stored signs) | 0 | 0 |
| case 12 (a base radius infinite) | 0 | 0 |
| case 17 (more than 8 turning points) | 0 (2 turning points on 821, none on 34) | 0 (2 on all) |
| rho_S2 without a value | 0 | 0 |
| K by the check of section 2.1 equals the K of the row | 855 | 24 |
| largest eigenvalue miss | 7.0e-07 | 1.7e-07 |
| smallest ratio of singular values of A | 0.0239 | 0.0156 |
| flag "the cap is the smaller radius": form R; form V | 78; 58 | 19; 17 (all 12 light; 7 and 5 of the medium class) |
| flag "ill-conditioned": form R; form V | 8; 6 | 0; 0 |
| flag "a sign-definite line carries the level of rho_geo" | 276 | 17 |

Orbits with the flag "ill-conditioned", form R: A#032, A#061, A#073, H#017, H#039, devR2b#017, devH#008, devH#010; form V: H#007, H#039, devR2b#017, devH#010, devH#015, devH#035. The text (section 4.2) states 8 and 6 for the library; whether they are the same orbits is for the comparison.

On the 12 light stand-ins rho_geo is 19.9 to 39.4 times the cap and rho_res 20.0 to 39.7 times; E_perp lies between 3,655 and 7,520. These are the ranges that section 6 of the text states.

**Seed 2 against seed 1, and own directions against seed 1** (relative difference |other / seed 1 - 1|).

| Comparison | orbits | quantity | median | 99 % point | largest | above 0.5 % | above 1 % |
|---|---|---|---|---|---|---|---|
| seed 2 against seed 1 | 855 development | P_R | 0.061 % | 0.23 % | 0.48 % | 0 | 0 |
| | | P_V | 0.064 % | 0.25 % | 0.48 % | 0 | 0 |
| | | E_perp | 0.066 % | 0.18 % | 0.20 % | 0 | 0 |
| own directions against seed 1 | 855 development | P_R | 0.065 % | 0.29 % | 1.10 % | 3 | 1 |
| | | P_V | 0.059 % | 0.29 % | 1.10 % | 1 | 1 |
| | | E_perp | 0.049 % | 0.22 % | 0.33 % | 0 | 0 |
| seed 2 against seed 1 | 24 stand-ins | P_R, P_V | 0.13 %, 0.13 % | - | 0.22 % | 0 | 0 |
| own directions against seed 1 | 24 stand-ins | P_R, P_V | 0.11 %, 0.11 % | - | 0.27 % | 0 | 0 |

- The rows "seed 2 against seed 1" are the numbers that section 6 of the text states for the library, to the digits printed there.
- **Own directions exceed 1 % on one orbit.** H#039: P_R and P_V differ by 1.10 % from the registered cloud (seed 2 differs by 0.48 % on the same orbit, the largest of the 855). Above 0.5 % for P_R: H#039, devH#008 (0.64 %) and A#061 (0.59 %). All three carry the flag "ill-conditioned" for the form concerned (H#039 for both forms, with factors 1.84 and 3.32). The tolerance (b) of section 6 of the text, 1 % for a code with its own normal numbers, does not hold on H#039 with this generator and seed. No other seed of the own generator was tried.
- The flags (the cap is the smaller radius, ill-conditioned, the carrier flag) are the same in all three clouds on all 855 development orbits and all 24 stand-ins. The carrying line differs between clouds on two orbits: A#084 (form V: (0,2,1) with seed 1, (1,0,0) with seed 2 and with own directions; shares near 0.49) and H#027 (form R: (1,3,1) with seed 1 and 2, (2,2,1) with own directions; shares near 0.5); in both the class of the carrier is the same.
- The weighted mean of s_1 + s_2 over the cloud against kappa_exact: median difference 0.03 %, largest 0.31 % (seed 1); 0.05 %, 0.29 % (own directions).

**CPU seconds per orbit** (one worker process; three workers ran at once; the machine had other jobs: load average about 13 on 14 cores at the start).

| What | orbits | median | largest |
|---|---|---|---|
| everything in the table: three clouds, all flags, rho_S2, the check on K | 855 development | 5.34 | 6.69 |
| | 24 stand-ins | 5.79 | 5.95 |
| without the own-directions cloud (what a prediction with both text clouds costs) | 855 development | 3.88 | 4.88 |
| | 24 stand-ins | 4.23 | 4.35 |
| the registered cloud only, with integration and geometry | 855 development | 2.00 | 2.49 |
| parts: the two integrations; geometry; cloud seed 1; cloud seed 2; own cloud | 855 development | 0.019; 0.087; 1.88; 1.88; 1.47 | 0.54; 0.12; 2.36; 2.43; 1.82 |

- Wall time of the run: 2,018 seconds for the 855 development orbits on three workers (2.4 seconds per orbit), 59 seconds for the 24 stand-ins. Sum of CPU: 4,762 and 139 seconds.
- **Growth with the length of the record.** Only the two integrations depend on it; the clouds have a fixed number of phases and rays. The integration time is 0.013 s + 2.9e-05 s per Taylor step (both integrations together; largest deviation from this line 0.017 s over the 855 orbits). Medians by period: below 10 time units (808 orbits) 0.018 s; 10 to 100 (14) 0.016 s; 100 to 300 (10) 0.27 s; 300 to 600 (18) 0.41 s; 600 to 858 (5) 0.47 s. The longest record, devR2b#034 (period 857.6, 356 close approaches, 17,882 Taylor steps), takes 0.54 s for the integrations and 5.43 s in all. The largest net number of turns of a pair among the 855 is 17; the largest count of close approaches 516.
- For a record of several hundred time units this gives well under one further CPU second on orbits like those of set devR2b (about 21 Taylor steps per time unit). The Lagrange stand-ins take 58 Taylor steps for their one revolution (median, both integrations); 66 such revolutions would be about 3,800 steps, 0.11 s. No orbit of a round-4 test family was timed.
- Building the two integrators takes 0.4 s once per process (measured once). With `--workers` above 1 it is done when a worker starts and is in no orbit's CPU time; with one worker it is in `cpu_integration` of the first orbit.

## 7. Text points: where the text was silent, ambiguous, or open to two readings

For each: the section, the readings, the one taken. None of them changed a worked number. Third version: this is the list of round 2 that amendment 1 of the text cites as "S n". It is kept as written; section 10.2 says which sentence of the amendment settles each point and what the code does now, and section 10.6 lists the points that remain.

1. **K and m (section 2.1).** The text says they are not in the preparation row. Reading taken: the top-level entries `K` and `m` of the input line (as the inputs README says).
2. **m has no check (section 2.1).** K can be formed from the orbit; m cannot be formed from anything the text gives. Taken from the row.
3. **The check on K (section 2.1): norm and angle.** "Equals to 1e-4" could be the largest entry or the Euclidean length of the scaled 12-vector, and "best-fitting angle" is not defined. Taken: the least-squares angle over the six scaled 2-vectors (positions over ell, velocities over u, no mass weights) and the largest absolute entry. It returns the K of the row on all 855 + 24 orbits. Reported only, never used.
4. **A row whose twist status is not "ok" (sections 2.1, 2.2).** The text says the pipeline does not call the prediction then, not in so many words what the prediction does if it is called. Readings: compute all the same, or refuse. Version 1.0 refused (no number, status `not_asked`, when `twist.status` was present and not "ok"). **Second version: compute all the same.** On reading the text again this is the more literal reading: section 2.1 says the prediction reads of `orb` and `twist` "the following entries and no others", the table does not list `twist.status`, and the paragraph "Entries that are present and are not read" names it; no case of section 4.2 and no status of the text depends on it. A code that refuses must read an entry that the text says is not read. Whether the prediction is asked for is the caller's decision (section 2.2), as for a linearly unstable orbit (point 5). What stays open in the text: it has no sentence for a caller that passes such a row all the same, so the reading rests on the list of entries alone.
5. **A linearly unstable orbit (section 2.2).** The label is not an input, so this code cannot write the 0 of the pipeline. Left to the caller.
6. **Whole numbers given as doubles (cases 2, 3).** A K of 3.0 or a sign of 1.0: Taken: accepted when the value is whole (K, m) or equal to +1 or -1 (signs). A true/false value is rejected.
7. **Order of the cases when two apply (section 4.2).** Not stated. Taken: 1, 2, then the integration and the eigenvectors (24, 6), 4, 8, then 3, 10, 15, then per cloud 9, 16. So a row without K whose angles also miss the eigenvalues is counted under case 4.
8. **When rho_S2 is still computed (section 4.2).** The text says so for case 3 only. Taken: rho_S2 and kappa_exact are computed whenever the projectors exist, that is also in cases 9, 10, 15, 16; not in cases 1, 2, 4, 6, 8, 24.
9. **Step R4-2, the arithmetic of g.** The text says the arithmetic is written out, but not how r^-2 and the power -3/4 are formed, nor whether the integrator steps to each T_i or interpolates. Taken: r = sqrt(dx^2 + dy^2), r^-2 by the power, the sum to the power -0.75; the integrator's grid output. The values g_0, g_1, sigma_1, s_1, s_N of both worked orbits agree to 3e-15.
10. **Step R4-2, point 5.** "The t_g increase strictly and lie below T" is stated as a fact; no case says what is done if it fails. Taken: an error, counted under case 24.
11. **Step R4-3: one integration or two; "relative 1e-9".** Whether the states at the phases continue the fine integration or start again from time 0 is not said; nor relative to what the 1e-9 is meant (per entry or per matrix). Taken: a new integration from time 0 through all phase times to T. The accuracy was not measured per entry; the cross-check with another integrator (section 5) is the evidence.
12. **Step R4-3: what "tolerance 1e-18" means.** It is the parameter of one integrator package and is below the rounding unit of a double. Taken: heyoka's `tol = 1e-18`.
13. **Step R4-6, point 1: "exact in double precision" is not so for half of the numbers.** When floor(z / 2^11) is 2^52 or more (6,197 of the 12,288 numbers of phase 0), floor + 1/2 needs 54 bits and is rounded to the even neighbour. Any correctly rounded evaluation gives the same double (the division by 2^53 is exact), and all values u_a printed in the text (four ray tables, the two check values, u_0 of the second cloud) are met as doubles. Two consequences: the formula is not exact as claimed, and for floor = 2^53 - 1 the result is 1, not "strictly between 0 and 1" (then ln u = 0 and the pair of normal numbers is 0; one counter in 2^53). Taken: (float(floor) + 0.5) / 2^53 in double precision.
14. **Step R4-6, point 2 and point 4: order of the products.** 2 pi u and d^T J Phi v can be formed in several orders that differ in the last bit. Taken: (2 pi) u; (y / |y|) . (W^-1 J Phi_g v_j).
15. **Step R4-8, the level rule: "total weight".** Not said how it is summed: the last cumulated weight in the sorted order, the sum in ray order, or 1. Nor the order of the product share x total x (1 - 1e-12). Taken: the last cumulated weight; (share x total) x (1 - 1e-12). Another reading could move a level by one ray when the threshold falls within rounding of a cumulated weight.
16. **Step R4-7, floor in double precision.** n_low uses floor((y - r) / K) on rounded doubles, and "d = 0 exactly" is a test on the rounded y. Taken as written, in double precision.
17. **Step R4-9, "upper convex hull" and its vertex count.** The term is not defined. The text prints 856 vertices for orbit A and 331 for orbit B. This code finds 854 and 278 for the chain from the point of largest h_1 to the point of largest h_2 (vertices where the boundary turns strictly), and 1,084 and 322 for the hull from the smallest to the largest h_1; keeping points on a straight edge gives 1,084 and 681. None gives the printed counts. The two hull vertices that the text names, the largest h_1 and h_2, every excursion A and every E_perp agree, so the count does not enter a radius; it cannot be reproduced from the text.
18. **Step R4-11: d = 0.** If k . omega is a whole number exactly, (d / a) sigma_j >= 0 holds and Z = 0, so rho_S2 = 0. The text does not say whether that pair is admissible. Taken: the literal reading (rho_S2 = 0). It can occur only together with case 10 for K = 1.
19. **Step R4-12, the share of the carrier.** The worked numbers print "1.0000 of the weight of the rays between the two levels"; the definition gives the rule for the carrier and not this number. Taken: weight of the carrier's rays over the weight of all rays in the band; it agrees with the four printed shares.
20. **Step R4-13: which steps the second cloud repeats.** "R4-6 to R4-10" leaves out the flags of step R4-12. Taken: all flags and carriers are computed for every cloud and written with the cloud's ending.
21. **Case 22 names only case 9 for the second cloud.** A second cloud whose E_perp is not positive (case 16) is not named. Taken: the same as case 22: no value for that cloud, the forms keep their values.
22. **Case 15 and a relative equilibrium.** For an exact relative equilibrium the tangents t_g are rounding noise and not 0, and the floor of 1e-6 is relative to the largest of them, so the turning-point rule would not find "every phase is a turning point". Case 8 comes first for such an orbit, so this does not matter in the order of point 7; in another order it would.
23. **Section 2.1: angles outside (0, 1/2).** "As stored" is all the text says. Taken: used as stored, no reduction.
24. **Section 7, the column "z after the three steps".** The value printed is z after the last xor with the shift by 31, which is the fourth operation after the first multiplication. Taken: that final z; all 48 printed values are met.
25. **The directions of the variant "own directions"** are not fixed by the text (section 6, tolerance (b), speaks of "its own standard normal numbers"). Taken: numpy PCG64 with the seed 136004, four normal numbers per ray in an orthonormal basis of the reduced normal space (section 4).
26. **Cases 6 and 24, "prediction failed".** The text does not say whether these are abstentions of the forms. Taken: status `failed` with the case number, no radius.

## 8. What was not checked

- Nothing was compared with the library's tables or code. Section 6 of the text was the only place where summary numbers of the library were seen.
- The inputs (ell, u, the angles, the signs, the twist matrix, the action unit, m) were used as stored. Only K was formed again.
- The cases 5, 6, 9, 15, 16, 17, 21 and 22 were not run; the cases 8, 10, 13, 14 and 18 on a part of the computation only. Only two pairs (K, m) occur in the inputs: (1, (0, 0)) and (3, (2, 1)); the list of lines for K = 3 was checked against section 7.3, other K were not run.
- The integration was cross-checked with a second method on 12 of the 879 orbits.
- One seed of the own generator was used. The spread over seeds of the own-directions radii was not measured.
- Nothing was run on a second machine or with other versions of the libraries.
- No orbit of a round-4 test family was read, integrated, predicted or timed.
- Second version: see section 9 for what was run again and what was not.
- Third version: see section 10.8.

## 9. Second version: the change after the comparison with the library

*27 December 2026, agent label "second-code-fix-2". The agent read the rule text, the three input files and this folder with its results folder, and nothing else of the campaign (the names `compare` and `inputs_export` were seen in one listing of `experiments/136_round4_second_code/`; neither was opened). No git command was run. No orbit of a round-4 test family was read or computed on.*

**What was reported.** One difference, on a made-up row: a copy of `devH#008` in which `twist.status` is set to "failed" and nothing else is changed. The other code returns the status `radius` with the numbers of the unaltered row (P_R 0.027972651495308164, P_V 0.07119766370893854); version 1.0 of this code returned `not_asked` and no number. No row of the two input files has a status other than "ok" (counted again: 855 and 24 times "ok"), so no number of the 855 + 24 orbits was concerned.

**Reading the text again.** Section 2.1: "The prediction reads two of its fields, `orb` and `twist`, and of those the following entries and no others"; the table that follows has no row for `twist.status`. The paragraph "Entries that are present and are not read" says: "`twist` also holds `status` (the pipeline calls the prediction only when it is "ok")". Section 2.2 says for which orbits the rule uses a radius. Section 4.2 has no case for a twist status, and the text names no status of the prediction that depends on it. The words in brackets say what the pipeline does before it calls the prediction; they do not say that the prediction looks at the entry. The reading "the prediction does not read `twist.status`" is the literal one, and the reading of version 1.0 contradicts the list of section 2.1. The code was changed for this reason and not because of the other value.

**What was changed.**

- `r4second.py`: the five lines of `predict` that returned `not_asked` are removed; the version text is `r4second 1.1 (27 December 2026)`; the head of the file says so. Nothing else. The code now reads from `orb` and `twist` exactly the ten entries of the table of section 2.1, and from the top level of the line `K`, `m` and `id` (`id` is copied to the output and enters no calculation).
- `test_cases.py`: the test "twist status not ok gives `not_asked`" is replaced by four alterations of `twist.status` that must leave every cell but the CPU columns equal to the unaltered row.
- `run_all.sh`: it also writes the checksums of the two tables of the first run into `SHA256.txt`.
- `check_worked.py`, `cross_check.py`, `summarise.py`: not changed.

**What was run, in this order.**

1. The files of the first run were renamed (`_round1`); their checksums were checked against the stored ones before and after.
2. `test_cases.py`: all branches as before; the four alterations of `twist.status` give the status `radius` and 0 differing cells.
3. `sh run_all.sh 3`: 855 development orbits (wall time 1,409 s) and 24 stand-ins (41 s), then `SHA256.txt` and `WRITTEN_AT.txt`. All 879 rows have the status `radius`.
4. After the checksums were stored: the new tables against the tables of the first run of this same code, cell by cell as text. 855 rows x 150 columns and 24 rows x 150 columns (all columns but the six CPU columns): 0 cells differ. This repeats the statement of section 3 that the run is deterministic, now for all 879 orbits; it is not a comparison with the library.
5. The made-up row through the command line (all three clouds, the check on K): status `radius`; every cell but the CPU columns equals the row `devH#008` of `dev_second.csv`; P_R 0.02797265149530797 and P_V 0.0711976637089432 for the registered cloud, which differ from the two values reported for the other code by a relative 7.0e-15 and 6.6e-14. These two numbers are the only values of the other code that this agent saw.
6. `summarise.py`, `check_worked.py` and `cross_check.py` (the same 10 + 2 orbits) again with version 1.1. `summary.json` differs from `summary_round1.json` in 144 entries, all of them CPU seconds or derived from them; `worked_check.json` and `.txt` differ from the first ones in the version text only (88 of 88 exact items equal, largest relative difference of the 17-digit numbers 1.07e-12); the cross-check files differ in the version text and the CPU seconds only.

**CPU seconds of the second run** (three workers; load average about 13 on 14 cores at the start): median per orbit 4.92 (development) and 4.95 (stand-ins) for everything in the table, 3.57 and 3.64 without the own-directions cloud, 1.84 and 1.86 for the registered cloud only; sums 4,207 and 120 CPU seconds. They are 8 % to 15 % below those of the first run; the code path is the same, so this is the state of the machine.

**Not done.** No other text point was reopened: the task named one difference, and the 25 other points of section 7 stand as written. The cases 5, 6, 9, 15, 16, 17, 21 and 22 are still not run. No file of the library and no table of the comparison was opened.

## 10. Third version: the code brought to amendment 1 of the text

*27 December 2026, agent label "second-code-amend" (build run 1c of round 4). Not reviewed by a mathematician or a statistician. Nothing here is a test result. Development orbits and the 24 stand-in orbits only: no orbit of a round-4 test family was read or computed on, and no neighbour of any orbit was integrated. No git command was run.*

### 10.1 The rule followed

Amendment 1 (section 11 of the text) adds sentences marked [A1.1] to [A1.31]. Its sentence [A1.2] says how a sentence on the library is to be read: it fixes the reading for the status of an orbit, and where it concerns arithmetic it names the order that gives the digits of the library, while a second code stays bound by the tolerance of section 6 and not by the last digit. The code was changed where a sentence fixes a status, a case, or which values are formed and returned. It was not changed where a sentence names an order of arithmetic that differs from this code's in the last digit (two places, [A1.8] and [A1.13]); for those two the effect was measured (section 10.4). Nothing else was changed in the prediction. The command line was given defined exit codes for a pipeline (section 3).

### 10.2 Every sentence of amendment 1

"Already" means that version 1.1 did it and no line was changed for it. "S n" is point n of section 7.

| Mark | What the sentence says | This code |
|---|---|---|
| A1.1 | the text was amended | no content for a code |
| A1.2 | how a sentence on the library is to be read | the rule of section 10.1 |
| A1.3 | the two angles are used as stored, not reduced, not put in order | already (S 23) |
| A1.4 | `twist.tau` is read row by row, as a list of the two rows or as one list of four numbers; any other shape is case 1 | **changed.** Version 1.1 read the two rows only and counted one list of four numbers under case 1. Version 1.2 reads both shapes; any other shape is case 1 |
| A1.5 | the prediction does not read `twist.status` | already (version 1.1, section 9; S 4) |
| A1.6 | no value of its own for K or m; null is case 3; a file of rows carries them as the entries `K` and `m` of the line | already (S 1): the code has no default, reads `K` and `m` from the line, and counts null under case 3. A line without the entry is treated like null (text point 1 of section 10.6) |
| A1.7 | the check on K is no part of the prediction; its outcome changes no radius and no status; there is no check for m | the check was reported only and never used (S 2, S 3). **Changed:** an error raised inside the check would have made the row `failed`; it now leaves `K_text_check` empty and changes nothing else |
| A1.8 | the states at the N + 1 times come from one call of the grid output; r_bc^2 is the sum of the two squared differences, then 1 / r_bc^2, the three terms added in the order of the pairs, the sum raised to the power -0.75 | one call of the grid output from time 0, the order of the pairs and the power -0.75: already (S 9). **Not changed:** this code forms r_bc as the root of the sum of squares and r_bc^-2 as a power of it, which differs from 1 / r_bc^2 in the last bit at part of the steps. Effect measured, section 10.4 |
| A1.9 | that the t_g increase strictly and lie below T is not a tested condition; no case belongs to it | **changed.** Version 1.1 tested it and made the row `failed` (case 24) when it did not hold (S 10). The test is removed. No input of the 879 orbits and no made-up row reached it in either version |
| A1.10 | a second integration from time 0 with Phi = 1 through the 2,048 phase times to T in one call; 1e-18 is the parameter `tol` of heyoka in both integrations | already (S 11, S 12) |
| A1.11 | u_a: the sum and the division in double precision as written; u_a lies above 0 and is at most 1 | already (S 13): (float(floor) + 0.5) / 2^53; all printed u_a are met as doubles |
| A1.12 | 2 pi u is formed as (2 x pi) x u; the mode square is the squared modulus of (y / \|y\|) . (W^-1 J Phi_g v_j) | already (S 14). The inner sums of J Phi_g v_j are formed by one numpy call, whose order of additions this code does not fix |
| A1.13 | the library divides w_g by the sum, over all rays, of the w_g of their phases, which is D up to rounding | **not changed:** this code forms w_g / D, as point 5 of step R4-6 says. Effect measured, section 10.4: none |
| A1.14 | step R4-7 in double precision as written; "d = 0 exactly" is a test on the double d | already (S 16) |
| A1.15 | the total weight is the last cumulated weight; the threshold is (s x total weight) x (1 - 1e-12) | already (S 15) |
| A1.16 | a pair with d = 0 exactly is admissible for rho_S2 when a is not 0; then rho_S2 = 0 | already (S 18); now also run for the function alone (omega_1 = 0.25) |
| A1.17 | the share reported with a carrier | already (S 19) |
| A1.18 | the flags and the carriers of step R4-12 are not formed for the second cloud | **changed.** Version 1.1 formed them for every cloud (S 20). Version 1.2 does not form them for the second cloud: 19 columns with the ending `_s2` are empty (section 3). The second cloud returns rho_geo, rho_res, E_perp, P_R, P_V, the two flags "the cap is the smaller radius", and this code's diagnostic columns (text point 6 of section 10.6) |
| A1.19 | an orbit to which more than one case applies is counted under the first of 1, 2, 4, 8, 3, 9, 10, 15, 16 | **changed.** Version 1.1 decided 1, 2, 4, 8, 3, 10, 15 and then, per cloud, 9 and 16 (S 7, S 22). Version 1.2: 1, 2, 4, 8, 3, 9, 10, 15, 16. An orbit with a ray without a direction that also sits on a line or has no shape point is now counted under 9 (before: 10 or 15) |
| A1.20 | where each case is decided; an error raised before the point at which an abstention would be decided makes the orbit "prediction failed"; "prediction failed" is not an abstention and returns no result | **changed.** The shape points are formed before case 3 is decided; the rays of both text clouds are formed before the cases 10, 15 and 16 are decided; a `failed` row holds no number (version 1.1 left in the row what had been computed before the error). The status `failed` with the case 6 or 24 is kept (S 26): a table cannot raise an error for one row |
| A1.21 | rho_S2 and kappa_exact are returned whenever the projectors exist, also in the cases 3, 9, 10, 15, 16; not in 1, 2, 4, 8 | already (S 8); each of the nine cases is now run and checked for it |
| A1.22 | what a number is in the cases 1 to 3 | already for a text, a truth value, null, a list in the place of a number, a list of another length, a whole number given as a floating-point number (S 6). **Changed:** a whole number too large for a double in the place of a number of section 2.1 raised an error (`failed`); it is now case 1 |
| A1.23 | a state X_g or a carried mode vector Phi_g v_j that is not finite at a phase, in an integration that returned without an error: both forms abstain under a reason of its own, decided after case 2 and before case 4 | **changed (new branch).** Version 1.1 made any value that is not finite in the output of the integrator an error (`failed`, case 24). Version 1.2: an integrator that stops before the last time of its grid is an error (case 24), as before; states X_g or vectors Phi_g v_j that are not finite in a grid that was reached give the status `abstain` with the word `non-finite` in the column `case` (text point 2 of section 10.6) |
| A1.24 | a second cloud whose E_perp is not a positive finite number at one of the three shares: its two base radii are returned, E_perp, P_R, P_V and its two flags have no value; in case 22 itself no radius of the second cloud is returned | **changed.** Version 1.1 returned no value of such a cloud (S 21). Version 1.2 returns its two base radii. Case 22 itself: already |
| A1.25 | which branches of the library were run | no content for a code. The branches of this code that were run are in section 10.3 |
| A1.26 to A1.29 | version 1.1 of the library; the measured agreement with this code; the tolerances | no content for a code |
| A1.30 | the printed count of hull vertices is not defined by the text and a second code need not find it; the column "z after the three steps" holds the final z | the final z: already (S 24). The count: not formed (S 17); what the description of the sentence gives is in section 10.6, point 8 |
| A1.31 | a second code was written before the amendment | no content for a code |

Section 11.2 of the text (the repairs of the library), read for this code: items 1 to 3 (a text or a truth value is not a number; a K or an m that is not a whole number is case 3 with rho_S2 returned) were so in version 1.0 of this code. Item 4 (no default for K and m): this code never had one. Item 5 (a second cloud with a ray without a direction returns no radius): already. Item 6 (the entries K, m_1, m_2 of the result hold the whole numbers used and have no value in case 3): already. Item 7 (the shapes of `twist.tau`): sentence [A1.4] above. Item 8 (a Krein sign that is null or not a number is case 2; a whole number too large for a double is case 1): the first already, the second sentence [A1.22] above.

### 10.3 What was run to check the changed branches

`test_cases.py` (record: `results/136_round4_second_code/second/case_tests.txt`), on altered copies of the row of orbit B, through the whole prediction with the registered cloud unless said otherwise. The tests of the second version are kept and give what they gave. Added (the 77 lines of the record after the heading "amendment 1 of the text"):

- [A1.4]: a made-up twist matrix that is not symmetric, as two rows and as one list of four: 0 cells differ between the two shapes (CPU columns apart), and the transposed list gives other numbers. Five other shapes (three numbers, four rows of one number, one row of four, a row and two numbers, one number): case 1.
- [A1.22]: nine alterations that are case 1 (a mass as the text of its number, `orb.u` true, a state entry null, a list in the place of T, four masses, the masses as one number, T a whole number of 401 digits, three signs, no signs); seven that are case 2 (the signs as texts, true, null, NaN, infinite, a list, a whole number of 401 digits); thirteen that are case 3 with rho_S2 and kappa_exact equal to the unaltered row (K a text, true, null, NaN, infinite, a list; m a list of one, of three, one number, with a text, with true, with NaN; the line without `m`). K = 1.0, m = [0.0, -0.0] and the signs [1.0, -1.0]: status `radius`, 0 cells differ from the unaltered row.
- [A1.19], with made-up rows: cases 1 and 2 give 1; 2 and 4 give 2; 2 and 3 give 2; 4 and 3 give 4. **Case 8 through the whole prediction:** a made-up circular Lagrange solution (masses 0.98, 0.012, 0.008; the angles of two eigenvalues of its own return map as stored angles, so that case 4 does not apply) gives case 8; with K null as well, case 8; with omega_1 moved by 0.001 turns, case 4.
- [A1.19], [A1.20], with one function of the code replaced for the test by a made-up one (no made-up row reaches these branches): case 9 (the projector set to 0 at one phase, so that the code's own test finds rays of length 0); case 10 (the function that forms the lines made to report one skipped pair); case 15 (the function that forms the shape points made to return none); case 16 (the excursions of the registered cloud replaced by 0). In pairs: 3 and 9 give 3; 9 and 10 give 9; 9 and 15 give 9; 3 and 10 give 3; 10 and 15 give 10; 10 and 16 give 10; 3 and 15 give 3. In each of these rows rho_S2 and kappa_exact equal those of the unaltered row [A1.21].
- Case 22 (rays of the second cloud without a direction, replaced): status `radius`, the cells of the registered cloud equal to the unaltered row, every `_s2` cell empty, `cloud_case_s2` 9. [A1.24] (excursions of the second cloud replaced by 0): status `radius`, `rho_geo_s2` and `rho_res_s2` equal to the unaltered row, E_perp, the cap, P_R, P_V and the two flags of that cloud empty, `cloud_case_s2` 16. [A1.18] (unaltered row, both text clouds): the 19 columns of step R4-12 empty for the second cloud and filled for the registered one.
- [A1.23] (the function that integrates the flow replaced by one that returns a state with one NaN at phase 11, and by one that returns a row of the flow matrix of phase 11 as infinite): status `abstain`, case `non-finite`, no rho_S2; together with omega_1 moved (case 4): `non-finite`; together with a Krein sign of 0: case 2.
- [A1.20]: two bodies at one place: `failed`, case 24, no cell filled but `id`, `status`, `case`, `note`, `cpu_total`; the same row with K null: `failed` (the error is raised before case 3 is decided). An error made up in the second cloud after the registered cloud was computed: `failed`, no number in the row. Case 6: the row of orbit B with a rotation of 0 in place of the stored one gives `failed` with case 6 (Omega(Re v, Im v) = 0 for mode 2); numpy's eigenvalue routine replaced by one that returns real eigenvectors: `failed`, case 6.
- [A1.7]: the check on K replaced by a function that raises an error: status `radius`, 0 cells differ from the unaltered row, `K_text_check` empty. K = 3 handed over for a record whose check gives 1: the prediction uses 3.
- The cloud of own directions replaced by an error: status `radius`, the registered cloud unchanged, `cloud_case_own` 24.

Outside `test_cases.py`, in a scratch folder: the exit codes of the command line (section 3); K = 7 with m = (3, -2), a whole number of 401 digits for m_1 and the same for K (text point 3 of section 10.6), NaN in the place of T in a line of a file (case 1).

**The worked numbers of section 7** (`check_worked.py`, unchanged but for the wording of one line of its record, which had quoted the sentence that [A1.11] replaced; `worked_check.txt` and `.json`), with the amended text and version 1.2: 88 of 88 whole-number and exact items equal; the 17-digit numbers differ by a relative 1.07e-12 at most (orbit A) and 1.94e-13 (orbit B); all 80 numbers printed with fewer digits agree as printed. The 579 lines of the record hold the same values as in the second run (one line differs in that wording); the summary differs in the version text only. Sections 7.1 to 7.3 of the amended text are therefore read by the script to the same numbers as before the amendment.

**Not run in the third version:** `cross_check.py` (the other integrator). The integration code was not changed but for the two tests named under [A1.9] and [A1.23].

### 10.4 The two orders of arithmetic that were not adopted

Measured in a scratch folder on 17 orbits (A#000, A#025, A#061, D#000, C2#000, U#000, H#039, L#000, devA#000, devD#000, devC2#000, devR2b#000, devR2b#017, devL#047, devH#008, and the stand-ins light-00 and medium-109), registered cloud, this code against this code with one function replaced:

- **[A1.8], 1 / r_bc^2 from the sum of squares.** On the fine grid of orbit B the two ways give another last bit of g at 13,186 of the 32,769 steps (4.4e-16 at most). Largest relative difference over the 17 orbits: E_perp 6.4e-14 (devR2b#017), rho_geo and P_R 1.1e-14 (devA#000), rho_res and P_V 6.2e-15, kappa_exact 1.1e-15, rho_S2 5.6e-16; on 12 of the 17 orbits P_R, P_V and E_perp are equal to the last digit. Every flag, both carriers and the status are equal on all 17.
- **[A1.13], the weight divided by the sum over all rays.** No number and no flag changed on any of the 17 orbits.

The differences of the first are nine orders of magnitude below the tolerance of 1e-4; the second showed none. They were measured on 17 of 879 orbits and with this code on both sides, not against the library. If the coordinator wants the orders of the library, each is a change of one function.

### 10.5 The third run and the cells that changed

`sh run_all.sh 3` (three workers) on 27 December 2026, 16:17:41 to 16:46:22, with `r4second 1.2`. `SHA256.txt` was written by the run script at the end of the run, before the new tables were compared with anything:

    012cfa841e2b833a27e562d7079c63a02b41aac84abb70ee44829b7a535754c6  dev_second.csv
    0c733b5c5e7f818c7bd90f9f4cb33c627db98c6050cd75ec552e40b745c8f329  standin_second.csv
    353d0a609c1185fd07709796a4552641b9f8781535b33ed46c387497bce75596  dev_second_round2.csv
    f5edbdb10567716d5c474c39e3e12b88112e5db36a1e5f0b41660a1c597c34c8  standin_second_round2.csv
    a9af807bcf8094ba1798955c0a92d1d588afb842bb8a83c418a5b261ef570bab  dev_second_round1.csv
    8b8e79bd1cb35406f25aedb0f6858e33a664f1a05548be827e3ed176a4c353e1  standin_second_round1.csv
    94ed0627492536f66c2e7391ce90b5dfcc9becd6bff4cc60473b365f0a7143c1  ../../../experiments/136_round4_second_code/code/r4second.py
    ac008fcbd474d02ff80a1a9714cf8d7170778898017f1604623aa4ff2336cef3  ../inputs/dev_prep.jsonl
    74a5c13cf1f4b6b029166b118a55ba9cd9076508b4726d11a047adf462849ab0  ../inputs/standin_prep.jsonl

The two tables of the second run carry, under their new names, the checksums that `SHA256_round2.txt` stored for them under their first names (`353d0a60...` and `f5edbdb1...`); they were checked before and after the renaming. The code file of the run is the one of this checksum: it was not edited after the run started.

All 879 rows have the status `radius` (855 and 24); no abstention, no `failed`, no second cloud and no cloud of own directions without a value.

**Against the tables of the second run** (`dev_second_round2.csv`, `standin_second_round2.csv`; this code against itself, not a comparison with the library), cell by cell as text, the six CPU columns apart (150 of 156 columns):

| Table | rows | cells compared | cells that differ | of these: filled before and empty now | filled in both and different |
|---|---|---|---|---|---|
| development | 855 | 128,250 | 16,245 | 16,245 | 0 |
| stand-ins | 24 | 3,600 | 456 | 456 | 0 |

**Why.** Every cell that differs is one of the 19 columns of step R4-12 for the second cloud (ending `_s2`), which version 1.2 does not form [A1.18]: 19 cells in each of the 879 rows, 16,245 + 456 = 16,701 cells. Every other cell, among them every radius, level, flag and count of the registered cloud, of the cloud of own directions and of rho_S2, and the six values that the second cloud returns, is the same text as in the second run. No other change of version 1.2 shows on these 879 orbits, because every one of them has the status `radius`: the order of the cases, the branch of [A1.23], the shapes of `twist.tau`, [A1.24] and the removed test of [A1.9] act only on rows that abstain, fail, or hold another shape of an entry.

`summary.json` (written by `summarise.py`, which was changed so that a flag that is not formed for a cloud gets no count) against `summary_round2.json`: 160 entries differ. 144 are CPU seconds or derived from them. The 16 others are the counts of the flags of step R4-12 for the second cloud and the counts "equal between the second cloud and the registered cloud" for those flags and for the two carriers, which now have no value. The lists of carrier classes of the second cloud now hold one entry (empty, 855 and 24 times). Every other count and every difference between clouds of section 6 is the same number as in the second run.

### 10.6 Text points that remain after amendment 1

Of the 26 points of section 7, amendment 1 settles by a sentence: 1 (A1.6), 2 and 3 (A1.7), 4 (A1.5), 6 (A1.22), 7 (A1.19, A1.20), 8 (A1.21), 9 (A1.8), 10 (A1.9), 11 first half and 12 (A1.10), 13 (A1.11), 14 (A1.12), 15 (A1.15), 16 (A1.14), 17 and 24 (A1.30), 18 (A1.16), 19 (A1.17), 20 (A1.18), 21 (A1.24), 22 (A1.19: case 8 stands before case 15), 23 (A1.3), 26 (A1.20). Section 11.3 of the text says why it adds nothing for 5, for the second half of 11 and for 25; this code is unchanged in those three.

What the amended text still leaves open, with the reading taken. None of these was met on the 879 orbits.

1. **A line of a file without the entry `K` or `m`** (sentence A1.6 names null; section 11.2 says that a call of the library without them is an error of the call). Taken: like null, case 3.
2. **Sentence A1.23.** (a) It has no case number; this code writes the word `non-finite` in the column `case`. (b) "Decided after case 2 and before case 4" does not say where the decision stands relative to an error of the eigenvalue routine or to case 6. Taken: the mode vectors are formed first (an error there, or case 6, is `failed`), then the states X_g and the vectors Phi_g v_j are tested, then case 4. A Phi(T) that is not finite makes numpy's eigenvalue routine raise an error: `failed`. (c) The sentence names X_g and Phi_g v_j at the phases. A state of the fine grid of step R4-2 that is not finite is not named. Taken: an error (`failed`, case 24), because the phase times cannot be formed. (d) No input that was tried reached the branch: with two bodies at one place the Taylor integrator stops with an error code before the first time of its grid, which this code counts as case 24. The branch was run only with the integrating function replaced.
3. **A K that is a whole number of at least 1 and too large for a double.** Sentence A1.22 counts under case 3 a K that "is not a number or has no whole value"; such a K is a whole number. In step R4-7 the quotient (y - r) / K cannot be formed in double precision. This code: `failed`, case 24 (run once, K of 401 digits). An m_j of that size raises no error.
4. **Sentence A1.20, "after both clouds".** It is not said how much of the second cloud is formed before the cases 10, 15 and 16 are decided. This matters only for an orbit that would abstain under one of them and for which the second cloud raises an error. Taken: the rays of both text clouds are formed, then 10, 15 and 16 are decided, then the levels are formed.
5. **What an abstaining row holds** besides rho_S2 and kappa_exact (sentence A1.21) is not said. This code: the counts and diagnostic values formed before the decision; no value in any column of a cloud.
6. **Sentence A1.18, "and nothing else".** For the second cloud this code also writes `cap_s2`, `E_perp_045_s2`, `E_perp_055_s2` (sentence A1.24 reads E_perp of the second cloud at all three shares), `lambda_R_s2`, `lambda_V_s2`, the two flags "base radius infinite", the weight of the rays with a positive level and the means of the mode squares. They are parts of the six returned values or diagnostics of this code; none is a flag or a carrier of step R4-12.
7. **The orders of arithmetic of the sentences A1.8 and A1.13** (section 10.4). Sentence A1.2 leaves a second code free; this code kept its own.
8. **The count of hull vertices (sentence A1.30).** The sentence describes the library's working list and says that a second code need not find the count. Formed in a scratch script by that description (per phase, the points that no other point of the phase exceeds in both coordinates; then the upper hull from the smallest to the largest h_1, with exact tests): 856 for orbit A, which is the printed count, and 322 for orbit B, where the text prints 331 (498 if points on a straight edge are kept). The description does not fix how a nearly straight run of points is treated. It enters no radius.
9. **Step R4-2, point 4.** If no step j with s_j <= S_g < s_(j+1) exists (it cannot for finite positive g), this code raises an error. Sentence A1.9 concerns point 5 only.
10. **JSON.** A line that is not a JSON object is no row: the command line ends with exit code 3 and computes nothing. The tokens NaN and Infinity, which are not JSON numbers, are read by the JSON reader of Python as numbers that are not finite (cases 1, 2, 3 as for any such number).
11. **The cloud of own directions** (S 25) is not fixed by the text, by design. In version 1.2 it is formed after the text clouds and changes no status.

### 10.7 What was read

The amended rule text, read twice: section 11 first, then sections 0 to 11 in full. `results/136_round4_second_code/inputs/README.md` and, through the code, the two input files. This folder and `results/136_round4_second_code/second/`. Nothing else under `experiments/132_round4_rule/` or `results/132_round4_rule/` was opened, listed, imported or run; one shell command changed its working folder to `experiments/132_round4_rule/` before reading the headings of the rule text and listed nothing there. Not opened or listed: experiments and results 130; `src/`; experiments 110 and 117 to 119; the `compare` folders and `inputs_export` of experiment 136; `LOGBOOK.md`; `notes/`; the protocols; the pre-pilot lock. No search across the campaign folder. The values of the library that this agent saw are those printed in the amended text (sections 6, 7 and 11).

### 10.8 Timing, and what was not checked

**Timing of the third run** (three workers; load average of the machine about 11 at the start and about 80 after 24 minutes on 14 cores at the start; other jobs ran beside it).

| What | development (855) | stand-ins (24) |
|---|---|---|
| wall time of the call | 1,665 s (1.95 s per orbit) | 56 s (2.3 s per orbit) |
| sum of CPU seconds | 4,663 | 140 |
| CPU per orbit, everything in the table (three clouds, flags, rho_S2, the check on K): median; largest | 5.50; 7.01 | 5.81; 6.26 |
| without the cloud of own directions (both text clouds: what the prediction of the text costs): median; largest | 3.98; 5.16 | 4.29; 4.61 |
| the registered cloud only, with integration and geometry: median | 2.05 | 2.18 |
| parts, medians: the two integrations; geometry; cloud seed 1; cloud seed 2; own cloud | 0.018; 0.085; 1.94; 1.93; 1.51 | 0.014; 0.093; 2.08; 2.06; 1.58 |

The second cloud takes the CPU time of the registered cloud (median ratio 0.998 on the development orbits): the time is spent on the rays, the levels and the excursions, and not on the flags and carriers that are no longer formed for it. The integration time grows with the number of Taylor steps as in the first run (section 6): 0.012 s + 2.9e-05 s per Taylor step (largest deviation from this line 0.014 s). The CPU seconds are 12 % (development) and 17 % (stand-ins) above those of the second run (medians 4.92 and 4.95); for a row with the status `radius` the computation differs from version 1.1 only by the test of [A1.23] and by the flags of the second cloud that are no longer formed, and the load of the machine rose during the run, so this is read as the state of the machine; it was not examined further. The wall time of the second run was 1,409 s and 41 s. Peak memory of one process: 0.98 GB (largest resident set, measured once with version 1.2 on two orbits with one worker).

**Not checked.**

- The new tables were not compared with the library's tables or code; that is the coordinator's step. The comparison of this section is this code against its own second run.
- The branches of the cases 9, 10, 15, 16 and 22 and of the sentences A1.23 and A1.24 were run only with one function of the code replaced by a made-up one. Case 8 was run through the whole prediction on one made-up row. The cases 5, 17 and 21 were not run; the removed test of sentence A1.9 was never reached.
- The two orders of arithmetic of section 10.4 were measured on 17 orbits only.
- The other integrator (`cross_check.py`) was not run again.
- One seed of the own generator; one machine; one environment.
- No orbit of a round-4 test family was read, integrated, predicted or timed. The command line was not run on a preparation file of a test family; that a pipeline's file has the layout of section 3 (with `K`, `m` and `id` added to each line) was not checked against the pipeline, whose code this agent did not read.
