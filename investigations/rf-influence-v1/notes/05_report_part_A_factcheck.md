# Fact-check of `REPORT_part_A.md` and `REPLICATION.md`

Written 25 December 2026 by an agent that wrote neither document. Units: G = 1. Paths are
relative to the campaign folder `investigations/rf-influence-v1`.

## 1. What was done

Each number, count, percentage, path, command and citation in the two documents was compared
with the file it cites. Where a script-written table exists under `results/`, that table was
used in place of README prose. Where a per-record file exists, the number was computed again
from it with a short script (marked "recomputed" below).

Nothing under `results/080_lockbox/` was opened, no lock-box subset was loaded, and
`RFI_UNSEAL_LOCKBOX` was not set. Neither document was edited. No file other than this note
was written.

Verdict words used in the tables:

| Verdict | Meaning |
| --- | --- |
| OK | the text agrees with its source |
| WRONG | the text contradicts its source |
| UNSUPPORTED | the cited file does not hold the statement, or two files disagree and the text does not say so |
| OVERSTATED | the text is stronger than its source, or a limit or qualifier is missing |
| WORDING | a breach of the wording rules of `PROTOCOL.md` section 8 |

## 2. Totals

| Quantity | Count |
| --- | --- |
| Items checked (rows of the three tables below) | 121 |
| Single values compared inside those items (tally of the "Values" column) | 1,345 |
| Items in `REPORT_part_A.md` / in `REPLICATION.md` | 84 / 37 |
| OK | 102 |
| WRONG | 2 |
| UNSUPPORTED | 4 |
| OVERSTATED | 13 |
| WORDING | 0 |
| Numbers that trace to `results/080_lockbox/` | 0 |

No wrong number was found in any table of `REPORT_part_A.md`: every table cell equals its
source. Its 13 findings are ten sentences or cells that say more than their source, two
disagreements between files that the report does not state, and one wrong source path.
`REPLICATION.md` has six findings: two wrong values, three statements with a missing limit,
and one command line that is not in the README it cites.

## 3. Commands run during this check

Times in this table were observed in this check and are not stored in the folder. The
machine was loaded (load average 14 to 20 by `uptime`) because the sealed-data run was in
progress.

| Command | Result |
| --- | --- |
| `.env/bin/python -m pytest tests -q -p no:cacheprovider` | 295 passed in 686 s wall. Per file: `test_hill.py` 105, `test_labels.py` 70, `test_canonical.py` 64, `test_continuation.py` 9, `test_neighbourhood.py` 23, `test_normal_form.py` 24, as `REPLICATION.md` section 3 says |
| `.env/bin/python data/liliao_large/fetch.py --verify` | 23 lines "ok", then "all data files verified"; no network, nothing written |
| `.env/bin/python experiments/002_routh_symbolic/routh_from_tidal_table.py` | 7 s; prints the factorised polynomial of `LOGBOOK.md` entry 1 with remainder 0, and K_0 eigenvalues 1/2 and 0 |
| `.env/bin/python experiments/000_prototype_figure8/check_lib.py` | 49 s; prints only; figure-eight and Lagrange verdicts as `LOGBOOK.md` entry 1 describes |
| `.env/bin/python experiments/001_clock/clock_proto.py` | stopped by this check after 80 s without output; not judged |

Not run: every job that writes into `data/` or `results/`, and every job longer than a
minute (for example `data/benchmarks/validate.py`, which rewrites three files).

A scripted check found that all 176 script names in the commands of `REPLICATION.md` exist
in the folder of their experiment, and that every full path cited in backticks exists (50
distinct paths in `REPORT_part_A.md`, 80 in `REPLICATION.md`; paths under
`results/080_lockbox/` were not tested).

## 4. Items that need a change

"Values" is the number of single values compared in the row.

| # | Location | What it says | What the source says | Source path | Verdict | Values | Exact replacement text |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A1 | REPORT section 2, paragraph after the table "The time-averaged tide repels", sentence 2 | "and alone it never gives linear stability" | The tide cut at K = 0 is linearly unstable for 2,248 of 2,248 orbits of a census of samples. The source gives a general argument for the repelling direction (positive trace), none for the K = 0 verdict | `results/020_hill_dev/tables.md` table Td; `experiments/020_hill_dev/README.md` section 5.5 | OVERSTATED | 1 | "and alone it gave linear stability for none of the 2,248 orbits of the census (`results/020_hill_dev/tables.md`, table Td)" |
| A2 | REPORT section 2, table "Software check", row 2, cell 2 | "index error 9e-3 at K = 16, 8e-6 at K = 24" | These are the plain-time values. With clock exponent 1.5 the same table gives 6e-4 and 4e-8 | `LOGBOOK.md` entry 2 | OVERSTATED (qualifier missing) | 2 | "index error in plain time 9e-3 at K = 16 and 8e-6 at K = 24 (6e-4 and 4e-8 with the clock of section 3)" |
| A3 | REPORT section 3, opening paragraph, sentence 2 | "The verdict needs about as many harmonics as the orbit's own motion contains; with few harmonics the cut tide calls every orbit linearly unstable." | Median K_min / K_90 is 1.50, 1.60 and 2.00 in the three subsets where it can be measured; median K_min / H_path (harmonics of the path) is 0.83, 0.40 and 0.36 with the clock. The benchmarks score 0.850 at K = 4, so "every orbit" holds only at K = 0 and 1, and up to K = 8 in `roadmap_case2` | `results/020_hill_dev/tables.md` tables Ta and Tb | OVERSTATED | 7 | "The number of harmonics the verdict needs grows with the orbit's own content: the median K_min is 1.5 to 2.0 times K_90 in the three subsets where the ratio can be measured (terms below; `results/020_hill_dev/tables.md`, table Tb). At K = 0 and K = 1 the cut tide calls every orbit linearly unstable, and in the development mass family it does so up to K = 8 (same file, table Ta)." |
| A4 | REPORT section 3, opening paragraph, sentence 3 | "A slowed clock halves the number needed in one family and changes nothing elsewhere." | Median K_min: 32 to 16 in `roadmap_case2`; unchanged medians elsewhere. Single orbits do change: 121 lower and 125 higher of 300 in `roadmap_case1`, 4 lower of 12 in `fig8sat821` | `results/020_hill_dev/tables.md` table Tc | OVERSTATED | 5 | "A slowed clock halves the median number needed in one family and leaves the median unchanged elsewhere." |
| A5 | REPORT section 4, opening paragraph, last sentence | "an independently written labeller B agrees with the corrected rule wherever both decide" | Agreement was measured on 2,000 sampled development orbits, 21 benchmarks and 1,283 Sofia records | `results/011_labeller_b/tables.md` | OVERSTATED (scope) | 3 | "an independently written labeller B gives no opposite verdict on any compared record where both decide (2,000 sampled development orbits, 21 benchmarks and 1,283 Sofia records; sources in the table below)" |
| A6 | REPORT section 5, table "Two mechanisms", row A, last cell | "A test built on this agrees with the label for 35,895 of 35,895 orbits" | The sign of the test equals the side of +2 on which index 1 lies (`n_disagree` 0 of 35,895). That is one part of the label; the verdict also needs index 2 above -2 | `results/032_boundary_physics/score_summary.json` key `fold_vs_rho1`; `experiments/032_boundary_physics/README.md` "Result in brief" item 3 | OVERSTATED | 1 | "The sign of a test built on this equals the side of +2 on which index 1 lies for 35,895 of 35,895 orbits (`results/032_boundary_physics/score_summary.json`, key `fold_vs_rho1`): an identity of mechanics that recomputes this part of the label, not a prediction" |
| A7 | REPORT section 5, table "Two mechanisms", row B, last cell | "orbits of twice the period branch off (18 computed)" | "18 converged solutions (some may be the same orbit reached twice)"; their linear stability was not computed | `experiments/032_boundary_physics/README.md` section 2 | OVERSTATED (limit missing) | 1 | "orbits of twice the period branch off (18 converged solutions, some possibly the same orbit reached twice; their linear stability was not computed). No quantity of the orbit itself was found that marks the event" |
| A8 | REPORT section 5, sentence after the figure-eight table | "The values agree with Simó's to the digits he prints" | Computed -2.3266e-5 and +0.77557e-5 against printed -2.32e-5 and +0.77e-5: equal only if his digits are truncated, not rounded. The README says "his values look truncated to three digits" | `results/040_continuation/tables.md` section 3; `experiments/040_continuation/README.md` section 3; `data/benchmarks/PROVENANCE.md` | OVERSTATED (qualifier missing) | 4 | "The values agree with Simó's to the digits he prints if his digits are truncated and not rounded (differences 6.6e-8 and 5.6e-8 in dnu; `results/040_continuation/tables.md`, section 3); runs at 113 bits differ from the double-precision values by 8.6e-16 and 8.8e-16." |
| A9 | REPORT section 7, opening paragraph, last sentence | "finds that in the development family the twist is degenerate along a curve of linearly stable orbits" | A sign change of the determinant between neighbouring grid points on two grid lines; the curve is an inference by continuity (the report says so later in the section) | `results/060_twist_dev/degenerate_scan.json` | OVERSTATED (limit not beside the result) | 1 | "The tool reproduces published twist values, supplies graded scores, and finds on two grid lines of the development family a sign change of the twist determinant between neighbouring linearly stable orbits; by continuity the twist is degenerate somewhere between them." |
| A10 | REPORT section 8, table "H-graded", column "S4 minus S0 [95%]", both rows | "+0.097 [0.00, 0.23]" and "+0.303 [0.05, 0.58]", sources "same sources" | The two cited files disagree on the intervals. `stats_recompute.json`: [0.00, 0.23] and [0.05, 0.58] (one resampling group). `pilot_comparison.md`: pilot [0.00, 0.23] and [0.06, 0.59]; frozen pipeline, resampling inside strata as `PROTOCOL.md` section 6 asks, [0.01, 0.17] and [0.14, 0.46]. Point values agree | `results/071_regular_pilot_verify/stats_recompute.json` key `h_graded`; `results/080_lockbox_smoke/pilot_reanalysis/pilot_comparison.md`; `experiments/080_lockbox/README.md` section 6 | UNSUPPORTED (files disagree, not stated) | 8 | Cells: "+0.097 [0.00, 0.23]; inside strata [0.01, 0.17]" and "+0.303 [0.05, 0.58]; inside strata [0.14, 0.46]". Add under the table: "The intervals depend on the resampling. `results/071_regular_pilot_verify/stats_recompute.json` resamples the 32 orbits as one group; `results/080_lockbox_smoke/pilot_reanalysis/pilot_comparison.md` resamples inside strata of S0, which is the protocol's rule, and also lists the pilot's own [0.06, 0.59] for the label without the drift test." |
| A11 | REPORT section 9, line "**Unresolved** (`results/012_canonical/unresolved_cases.json`)" and table row 3 | The JSON is given as the source of all five rows; row 3 says "Three doubtful pairs ... kept as different orbits" | The JSON holds four pairs only. Three have a fingerprint distance between the tolerance and 1e-3; one of these (`freefall316` F12 / F13, masses 1, 1, 1) is one orbit in the index (same `orbit_id`). The fourth has equal fingerprints and different words. The other rows of the table are in the README only | `results/012_canonical/unresolved_cases.json`; `experiments/012_canonical/README.md` section "Unresolved cases"; `data/derived/orbit_index.parquet` (development rows) | UNSUPPORTED (source path; count ambiguous) | 5 | Source line: "**Unresolved** (`experiments/012_canonical/README.md`, section "Unresolved cases"; the doubtful pairs are listed in `results/012_canonical/unresolved_cases.json`)." Row 3: "Two pairs with a fingerprint distance between 1e-5 and 1e-3 and one pair with equal fingerprints and different words; five twin pairs in different families. Kept as different orbits; listed" |
| A12 | REPORT section 10, "Known weak points", bullet 3 | "At margins of 1e-4 and below, Y is decided by the departure bound" | "without the drift test the departure bound decided 370 labels and the Y of 3 of 72 development orbits, all with margins of size 1e-4 or below" | `PROTOCOL.md` section 7 | OVERSTATED | 3 | "Without the drift test, the departure bound decided the Y of 3 of 72 development orbits, all with margins of size 1e-4 or below (`PROTOCOL.md` section 7)." |
| A13 | REPORT section 10, table "Disagreements between files" | Five rows | Two more disagreements touch numbers the report uses: the S4 minus S0 intervals (A10), and the count of spatial-catalogue orbits listed more than once ("383 spatial orbits" in the logbook; 381 orbits and 383 redundant records in the provenance note; 378 listed twice in experiment 012) | `LOGBOOK.md` entry 3; `data/liliao_large/PROVENANCE.md` caveat 5; `experiments/012_canonical/README.md`; `results/012_canonical/readme_tables.md` | UNSUPPORTED (disagreements not listed) | 6 | Add two rows. Row: "S4 minus S0, interval without the drift test / [0.05, 0.58], `results/071_regular_pilot_verify/stats_recompute.json` / [0.06, 0.59] (pilot) and [0.14, 0.46] (inside strata), `results/080_lockbox_smoke/pilot_reanalysis/pilot_comparison.md` / both shown in section 8". Row: "Spatial-catalogue orbits listed more than once / 383, `LOGBOOK.md` entry 3; 381, `data/liliao_large/PROVENANCE.md` / 378 listed twice, `experiments/012_canonical/README.md` / `results/012_canonical/readme_tables.md` (10,059 records, 9,681 distinct orbits)" |
| A14 | REPLICATION section 4.4, table row `notes/01_hill_floquet_effective_field.md`, column "Run time" | "not recorded" | "one run of checks 1-5 took 4.4 minutes and a later run of checks 5-6 took 13.7 minutes, both on a machine with load average about 50" | `notes/01_hill_floquet_effective_field.md` section "Not verified" | WRONG | 1 | "4.4 minutes for checks 1 to 5 and 13.7 minutes for checks 5 and 6, at load average about 50 (the note's section "Not verified")" |
| A15 | REPLICATION section 5, "Timing", sentence 2 | "They are upper bounds and were not re-measured on a free machine." | The READMEs call them upper bounds. In this check the whole test suite took longer under load than the sum of the per-file times of section 3 (see section 3 of this note; observed here, not stored in the folder) | `experiments/020_hill_dev/README.md` section 3 and the other READMEs | OVERSTATED | 1 | "The READMEs call them upper bounds; they were not re-measured on a free machine, and under a heavier load a run can take longer (the test suite did in the fact-check recorded in `notes/05_report_part_A_factcheck.md`)." |
| A16 | REPLICATION section 3, whole section | Six pytest commands, presented as self-contained | pytest takes its settings from the parent repository: root directory `wp1-wp4-demo-v1`, configuration file `pytest.ini` there (verbose output, import mode `importlib`, strict markers). The campaign folder has no pytest settings. Five of the six commands lack `-p no:cacheprovider` and so write a cache folder | header printed by pytest in this check; `../../pytest.ini` | OVERSTATED (limit missing) | 1 | Add after the table: "pytest reads its settings from `pytest.ini` of the parent repository, two folders above the campaign folder; the campaign folder has none of its own. With a copy of the campaign folder alone the tests run under pytest's defaults; this was not tried. Add `-p no:cacheprovider` to each command, as in the `test_labels.py` row, so that no `.pytest_cache` folder is written." |
| A17 | REPLICATION section 4.1, row `020_hill_dev`, column "Claim it supports" | "the verdict needs as many harmonics as the orbit holds" | As A3: median K_min is 1.5 to 2.0 times K_90 | `results/020_hill_dev/tables.md` table Tb | OVERSTATED | 1 | "the number of harmonics the verdict needs grows with the orbit's own content (median K_min 1.5 to 2.0 times K_90); census of the averaged tide" |
| A18 | REPLICATION section 5, "Worker counts and seeds", sentence 1 | "Scripts fix their worker counts (3 to 9)" | One worker for the closure calibration and the targeted ladder of experiment 010; 10 for neighbour runs in the frozen configuration (the same paragraph says so) | `experiments/010_label_audit/README.md` "How to run"; `experiments/010_label_audit/run_ladder_targeted.sh`; `experiments/080_lockbox/config_lockbox.json` key `workers` | WRONG | 2 | "Scripts fix their worker counts (1 to 10)" |
| A19 | REPLICATION section 4.3, table "080_lockbox, development part", row 2, column "Command" | A full command line for `analyse_lockbox.py` with `--config`, `--run`, `--out` | The README describes this step in words and gives no command line. The three options exist in the script and the same form is step 3 of `run_all.sh`. Not run in this check (it writes into `results/`) | `experiments/080_lockbox/README.md` section 6; `experiments/080_lockbox/analyse_lockbox.py`; `experiments/080_lockbox/run_all.sh` | UNSUPPORTED (not in the cited README; form is valid) | 1 | Append to the cell: "(the README gives this step in words; the command line follows step 3 of `experiments/080_lockbox/run_all.sh`)" |

## 5. Items checked and found to agree: `REPORT_part_A.md`

"Recomputed" means computed again in this check from the per-record file named.

| # | Location | What it says | What the source says | Source path | Verdict | Values | Exact replacement text |
| --- | --- | --- | --- | --- | --- | --- | --- |
| B1 | Opening, lines 3 to 4 | No result of the sealed-data run | Every number traced to a development or validation file; no path under `results/080_lockbox/` is cited | this check | OK | 1 | none |
| B2 | Section 1, quoted goal | Five quoted lines | Identical | `CHARTER.md` | OK | 1 | none |
| B3 | Section 1, objection 1 | Floquet plus KAM; existence claim | Same | `PROTOCOL.md` section 1 | OK | 1 | none |
| B4 | Section 1, objection 2 | 50 candidates, 40 units, median AUC 0.73 | Note: 0.73; script output: 0.725 | `notes/04_red_team_design_review.md` section 0.3; `notes/04_red_team_checks_output.json` | OK (rounded) | 3 | none |
| B5 | Section 1, objection 3 | 0.997 and 0.51 | 0.99715 and 0.51065 | `notes/04_red_team_checks_output.json` key `D_leakage_synthetic` | OK | 2 | none |
| B6 | Section 1, hypotheses table | Four statements, threshold 1e-2 | Same | `PROTOCOL.md` section 1 | OK | 5 | none |
| B7 | Section 1, outcomes | 0.9 of 64 neighbours, rho = 1e-4, 2,000 periods | Same | `PROTOCOL.md` section 2 | OK | 4 | none |
| B8 | Section 1, tiers table | 17 subset names in four tiers | Same | `PROTOCOL.md` section 4 | OK | 17 | none |
| B9 | Section 1, limits | Three openings, four rounds | Same | `PROTOCOL.md` section 8 | OK | 2 | none |
| B10 | Section 2, terms | Four definitions | Same | `experiments/020_hill_dev/README.md` section 2 | OK | 4 | none |
| B11 | Section 2, software check, row 1 | 2.1e-4, 1.6e-6, 8.3e-11, 4.0e-14 at 14, 20, 30, 40 harmonics | 2.057e-4, 1.568e-6, 8.320e-11, 3.961e-14 | `experiments/000_prototype_figure8/proto_results.json` | OK | 8 | none |
| B12 | Section 2, software check, row 2 | Wrong for K = 0 to 8, right from K = 10 | Same (K = 0, 2, 4, 6, 8 tested) | `LOGBOOK.md` entry 2 | OK | 2 | none |
| B13 | Section 2, software check, row 3 | 21 of 21; 1,500 of 1,500; 300 of 300 | Same, clock 1.5, K = 256 | `results/020_hill_dev/tables.md` table Tsw | OK | 6 | none |
| B14 | Section 2, Routh | Factorised polynomial; beta | Same; script run again, remainder 0 | `LOGBOOK.md` entry 1; `experiments/002_routh_symbolic/routh_from_tidal_table.py` | OK | 3 | none |
| B15 | Section 2, Routh citation | Hu, Long and Sun 2014 [FT]; Gascheau 1843, Routh 1875 [REC] | Same tags | `data/benchmarks/PROVENANCE.md` | OK | 3 | none |
| B16 | Section 2, averaged tide, row 1 | 0, 0, 1.2565 twice, 1.5020 twice | Same; second script 1.25647, 1.50204 | `LOGBOOK.md` entry 1; `notes/04_red_team_checks_output.json` | OK | 4 | none |
| B17 | Section 2, averaged tide, rows 2 and 3 | 2,248 of 2,248; 2,244 of 2,248 | Recomputed: 2,248 with positive trace, 2,244 with four repelling directions; 6,744 of 6,744 orbit-clock cases linearly unstable at K = 0 | `results/020_hill_dev/census.jsonl`; `results/020_hill_dev/study__*.jsonl` | OK | 3 | none |
| B18 | Section 2, averaged tide, row 4 | Four hierarchical benchmarks, -0.002 to -0.010 | Recomputed: -0.0016, -0.0023, -0.0068, -0.0098 | `results/020_hill_dev/census.jsonl` | OK | 3 | none |
| B19 | Section 2, limits | Six subsets; harmonics 2 to 9 | Same | `results/020_hill_dev/tables.md` table Td; `LOGBOOK.md` entry 1 | OK | 2 | none |
| B20 | Section 3, terms | K_min, K_90, balanced accuracy, clock | Same | `experiments/020_hill_dev/README.md` section 2 | OK | 4 | none |
| B21 | Section 3, accuracy table, three rows | 18 accuracies; 10 / 11, 665 / 835, 12 / 233; 35,895 | Same (clock 1.5; `roadmap_case2` re-weighted) | `results/020_hill_dev/tables.md` table Ta | OK | 25 | none |
| B22 | Section 3, harmonics table, rows 1 to 3 | Orbits, three quantiles, plain-time median, ratio | Same | `results/020_hill_dev/tables.md` tables Tb, Tc | OK | 18 | none |
| B23 | Section 3, harmonics table, row `fig8sat821` | 128, above 256, above 256; "not measurable" | Same quantiles; the table prints a ratio 1.50 from the one orbit that has a K_90 | `results/020_hill_dev/tables.md` table Tb | OK (see note) | 5 | optional: "1.50 (one orbit only has a K_90)" |
| B24 | Section 3, further facts | 6,744 of 6,744 at K = 0 and K = 1; 664 of 665; 121, 54, 125 | Recomputed 6,744 at each K; table Tc | `results/020_hill_dev/study__*.jsonl`; `results/020_hill_dev/tables.md` | OK | 7 | none |
| B25 | Section 3, conclusion | Bar at K = 16, 0.90; 0.768; factor 1.3 to 2 | Same | `PROTOCOL.md` section 7; `results/020_hill_dev/tables.md`; `experiments/020_hill_dev/README.md` section 7 | OK | 4 | none |
| B26 | Section 4, margin and labeller A | Eight forced multipliers; three runs; 10 times; 80, 113, 160, 224 bits | Same | `PROTOCOL.md` section 2 | OK | 8 | none |
| B27 | Section 4, audit table | 3,285; 1,697; 1,210; 1,210 | Recomputed: same four values | `results/010_label_audit/audit_records.csv` | OK | 4 | none |
| B28 | Section 4, rule table and opening | 562, 281, 210, 0; 281 of 971 | Table; recomputed 281 + 281 decided by the original rule, 281 against the published verdict | `results/010_label_audit/tables.md`; `results/010_label_audit/audit_records.csv` column `legacy_v0` | OK | 6 | none |
| B29 | Section 4, cause | Rounding to 16 digits | Same | `experiments/010_label_audit/README.md` section 2 | OK | 1 | none |
| B30 | Section 4, labeller B, row 1 | 2,000; 2.8e-10; 1.3e-09; 7.1e-11 | Recomputed: 2,000 of 2,000, median 2.81e-10, largest 1.33e-09; closure median 7.07e-11 | `results/011_labeller_b/case2.jsonl` against `results/labels_rung0/liliao_large__roadmap_case2.jsonl`; `results/011_labeller_b/tables.md` | OK | 4 | none |
| B31 | Section 4, labeller B, row 2 | 21; 1,283; 0 opposite; sections 6.1, 6.6 | 21 of 21; 821 + 462 records; 0 at rung 0 and 0 final | `results/011_labeller_b/tables.md` | OK | 5 | none |
| B32 | Section 4, marginal orbits | 1e-6; 1.6e-4; 441 of 971; 0 of 530; 7; 1.98e-55 to 2.22e-34; 224 to 320 bits | Recomputed 441 and 0 of 530; table of disagreements | `results/010_label_audit/audit_records.csv`; `results/010_label_audit/tables.md`; `experiments/010_label_audit/README.md` | OK | 10 | none |
| B33 | Section 4, Krein caveat | 47 of 47; 3 of 4; tag "recalled" | Recomputed 47 of 47 and 3 of 4 | `results/011_labeller_b/krein_check.json`; `experiments/011_labeller_b/README.md` section 7.2 | OK | 3 | none |
| B34 | Section 4, limits | Sample; equal masses; 21 benchmarks | Same | `experiments/010_label_audit/README.md` "Limits" | OK | 2 | none |
| B35 | Section 5, family | 35,895; 27.4; 37.9; 16,739; 19,156; three turns backwards | Recomputed 35,895 = 16,739 + 19,156; winding -2.998 | `results/labels_rung0/liliao_large__roadmap_case2.jsonl`; `experiments/030_boundary_surrogate/README.md`; `results/032_boundary_physics/score_summary.json` | OK | 6 | none |
| B36 | Section 5, P1 table | 16 cells; 1 of 34,895 | Same | `results/030_boundary_surrogate/tables.md` tables T3, T4 | OK | 17 | none |
| B37 | Section 5, limits of P1 | 0.68 to 0.73; nine layouts; 0.83 to 0.85; 0.2; 0.98 to 0.999; about 75 anchors | 0.683, 0.688, 0.728; 0.846, 0.828, 0.830; 0.979 to 0.999. P1 is also ahead at 50 anchors (0.9668 against 0.9631); the README says "from about 75" and "fails below about 50" | `results/030_boundary_surrogate/tables.md` tables T4, T7, T8 | OK | 8 | none |
| B38 | Section 5, formula search | 8,000; 4 of 5; 22 nodes; 0.957; 0.972; 0.504; 0.967; m1 + 0.25 m2; 0.979 | 0.9569, 0.9715, 0.5043, 0.9668; angle 14 degrees, 0.9789 | `results/031_boundary_symbolic/p2_summary.csv`; `results/031_boundary_symbolic/collapse_scan.csv`; `experiments/031_boundary_symbolic/README.md` | OK | 10 | none |
| B39 | Section 5, two mechanisms | No complex indices; 112 of 375; 263 of 375 | Smallest discriminant 0.102; 112 and 263 boundary rows | `results/032_boundary_physics/score_summary.json` | OK | 4 | none |
| B40 | Section 5, published criteria | 0 of 35,895 five times; AUC 0.894, 0.805, 0.842, 0.824, 0.474; tags | 0.8937, 0.8051, 0.8424, 0.8240, 0.4745; tags [read] with the same arXiv numbers | `results/032_boundary_physics/score_summary.json` key `published_criteria`; `experiments/032_boundary_physics/README.md` section 4 | OK | 14 | none |
| B41 | Section 5, continuation table | 500; 300; 0; 200 of 200; 1.3 to 7.6; 97.386; 10.9 | Same (97.38618) | `results/040_continuation/tables.md`; `experiments/040_continuation/README.md` section 2c | OK | 8 | none |
| B42 | Section 5, figure-eight table | Six values; tag [FT preprint]; 8.6e-16, 8.8e-16 | Same | `results/040_continuation/tables.md` section 3; `results/040_continuation/figure8_summary.json` | OK | 9 | none |
| B43 | Section 5, limits | One family; rung 0; low-mass ends | Same | `experiments/040_continuation/README.md` | OK | 3 | none |
| B44 | Section 6, measurement table | 0.01; 10; 1e-9; 3.0; 1e-7 | Same | `experiments/050_o3_dev/README.md` sections 3, 4 | OK | 5 | none |
| B45 | Section 6, controls table | 18 shares; margins +0.0307, -0.0032, -1.265; beta 1.006 and 9; growth 0.17; 64; 2,000 | Counts 64, 64, 21; 52, 45, 5; 64, 36, 0; zeros elsewhere | `results/050_o3_dev/share_table.csv`; `experiments/050_o3_dev/README.md` section 5 | OK | 26 | none |
| B46 | Section 6, paragraph on the Lagrange control | 0.8; 10 to 80 times; 0.00 at rho = 1e-4; factor 10 | Same. At rho = 1e-3 the share with the "departed" label is 0.36, which the report does not quote | `results/050_o3_dev/tables.md`; `experiments/050_o3_dev/README.md` section 7.2 | OK | 4 | none |
| B47 | Section 6, sensitivity table | 3,584; 3.3%; 2.5%; 0.56, 0.59, 0.91; 0.22, 0.56, 0.88, 0.91; 576; 14.2%; 5.6%; four periods; five section numbers | Same | `results/050_o3_dev/tables.md`; `experiments/050_o3_dev/README.md` sections 6.3, 6.4, 7.3, 8 | OK | 20 | none |
| B48 | Section 6, limits | Two orbits; nine cells | Same | `experiments/050_o3_dev/README.md` section 12 | OK | 2 | none |
| B49 | Section 7, terms and citations | arXiv:2612.37210v1 [FT]; arXiv:1105.3235 [FT] | Same tags | `notes/03_kam_normal_form_and_regularity_tests.md` | OK | 4 | none |
| B50 | Section 7, validation table and paragraph | Two intervals, two computed values, M; one sign exception | -15.37237977280 and -15.49629851732; every "inside" flag true except the sign of the off-diagonal entry at that M | `results/060_twist_dev/validation.json` | OK | 9 | none |
| B51 | Section 7, scores table | S0 to S5 | Same | `PROTOCOL.md` section 5; `experiments/060_twist_dev/README.md` part 4 | OK | 6 | none |
| B52 | Section 7, degenerate-twist table | 300; 102; 198; 3.5e-3; 4.1e-6; +58.4; -632; 3.308; 0.010; 10.4; 10.5; 10.497 | Same (58.435, -632.32, 3.30846, 10.49668) | `results/060_twist_dev/part3_tables.md`; `results/060_twist_dev/degenerate_scan.json` | OK | 14 | none |
| B53 | Section 7, the 971 published orbits | 210; 160; 25.7 (the figure-eight); 4.7e-5; 811 | 160 + 50 = 210; 761 + 50 = 811; recomputed smallest determinant 25.699 at record `hristov-stab971-0001` | `results/061_twist_stab971/summary.json`; `results/061_twist_stab971/stab971.jsonl` | OK | 6 | none |
| B54 | Section 7, limits | 2e-4; 9.1; one calibration point | Same | `experiments/060_twist_dev/README.md` | OK | 3 | none |
| B55 | Section 8, opening | 104 orbits; 16,640 runs; 2,000 periods; 15 defects | Recounted 11,520 + 5,120 lines; defects D1 to D15 | `results/070_regular_pilot/*/neighbours.jsonl`; `experiments/071_regular_pilot_verify/README.md` section 9 | OK | 4 | none |
| B56 | Section 8, H-regular table, row 1 | 19 / 13 / 0 / 40; 0.877; 0.966; 0, 4, 7, 8 of 8 | Recomputed table and strata counts | `results/070_regular_pilot/analysis/orbit_table.csv`; `results/071_regular_pilot_verify/stats_recompute.json` | OK | 12 | none |
| B57 | Section 8, H-regular table, row 2 | 24 / 8 / 0 / 40; 0.917; 0.971; 3, 6, 7, 8 of 8 | Same | `results/071_regular_pilot_verify/stats_recompute.json`; `results/080_lockbox_smoke/pilot_reanalysis/pilot_comparison.md` | OK | 10 | none |
| B58 | Section 8, H-graded table, point values | 0.831, 0.763, 0.928, +0.097; 0.563, 0.909, 0.866, +0.303; 19 / 13 / 0; 28 / 2 / 2; 32 | Same in both files | same two files | OK | 15 | none |
| B59 | Section 8, paragraph after the table | 32 of 32; 0.864 | Same (0.8644) | `results/071_regular_pilot_verify/stats_recompute.json` | OK | 3 | none |
| B60 | Section 8, verifier table | 656 of 656; 13 of 32; 6 of the 13; 20; 19; 370; 3 | Same | `experiments/071_regular_pilot_verify/README.md` sections 2, 4; `results/071_regular_pilot_verify/stats_recompute.json` key `amp_sensitivity` | OK | 8 | none |
| B61 | Section 8, design changes | Bound 10; nine distances; 64; 0.85; 5%; 0.254; 64, 32, 64, 32 | Same | `PROTOCOL.md` sections 2, 7; `results/080_lockbox_smoke/pilot_reanalysis/pilot_comparison.md` | OK | 11 | none |
| B62 | Section 8, limits | "met"; "not evidence" | Same | `experiments/080_lockbox/README.md` section 6 | OK | 2 | none |
| B63 | Section 9, counts table | 21 values | Same | `results/012_canonical/readme_tables.md` | OK | 21 | none |
| B64 | Section 9, rules and findings | 1e-5; 1e-6; 3; 135,445; 85; 378; 54; 93; 79; 69 | Same | `experiments/012_canonical/README.md`; `results/012_canonical/readme_tables.md` | OK | 10 | none |
| B65 | Section 9, unresolved table, numbers | 1,106; 2,792; 9,681; five; 95 | Same (source path: see A11) | `experiments/012_canonical/README.md` | OK | 5 | none |
| B66 | Section 9, limits | 5 of 922; 1 of 684 | Same | `experiments/012_canonical/README.md` "Limits" | OK | 4 | none |
| B67 | Section 10, not run | 187 CPU hours, section 5; four validation uses | Model estimate 187 for the 971 orbits; four validation rows, none with a scored candidate | `experiments/010_label_audit/README.md` section 5; `results/registry.csv` | OK | 3 | none |
| B68 | Section 10, weak points | 2 of 19,156; section 7; experiments 020, 060, 070; one row of 060 | Same | `experiments/071_regular_pilot_verify/README.md` section 7; READMEs of 020, 060, 070 | OK | 6 | none |
| B69 | Section 10, disagreement table, five rows | "1.3 to 3"; "roughly 1 to 3"; 32; 16; 3; 6 and the paths | Same | `LOGBOOK.md` entry 4; READMEs of 020, 031, 032, 070, 071, 080; `PROTOCOL.md` | OK | 10 | none |
| B70 | Whole document, wording rules | - | Scan for the word kinds named in `PROTOCOL.md` section 8: the only hits are inside the owner's quoted goal. Every other use of the adjective carries "linearly"; the noun appears only in term names such as "stability index" | this check | OK | 1 | optional: heading of section 5 could read "Linear-stability boundaries in the masses" |
| B71 | Whole document, paths | 50 distinct full paths | All exist | this check | OK | 50 | none |

## 6. Items checked and found to agree: `REPLICATION.md`

| # | Location | What it says | What the source says | Source path | Verdict | Values | Exact replacement text |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C1 | Section 1, table | M4 Pro, 14 cores, 64 GB; `.env/`; conda-forge, Python 3.12, `pysr` by pip; `exit=0` | Same | `LOGBOOK.md` entries 0, 1; `env/environment.yml`; `env/create.log` | OK | 8 | none |
| C2 | Section 1, versions | 15 version numbers | Same | `env/lock.yml` | OK | 15 | none |
| C3 | Section 1, steps 3 to 5 | `heyoka.real`; 206 s; `curl`, `shasum`, `python3`; poppler 26.07.0; `bash` | Same | `data/liliao_large/PROVENANCE.md`; `experiments/031_boundary_symbolic/README.md`; `data/liliao_planar/PROVENANCE.md`; `data/hristov/PROVENANCE.md`; `experiments/080_lockbox/README.md` section 12 | OK | 6 | none |
| C4 | Section 1, last sentence | `.env/` and `data/raw/` not under version control | Same | `.gitignore` | OK | 2 | none |
| C5 | Section 2, catalogues table | 21 records; 1,695 files; 156,621,284 bytes; 23 files; commit; 14 files; four licence statements; five commands | Same | `data/*/MANIFEST.json`; `data/*/PROVENANCE.md` | OK | 18 | none |
| C6 | Section 2, check table | Seven commands; 21 records, 0 failed; 59.5 s against "about 50 s"; 105 CPU-minutes; 120 records | Same; `fetch.py --verify` run here | `data/benchmarks/validation_stdout.txt`; `data/benchmarks/PROVENANCE.md`; `data/liliao_planar/PROVENANCE.md` | OK | 13 | none |
| C7 | Section 2, "Things to know" | Logs and manifests are rewritten; three scripts touch sealed information; `free24582` in the Sofia checks; the missing supplement | Confirmed by reading the scripts (not by running them) | `data/hristov/download.sh`; `data/hristov/build_manifest.py`; `data/liliao_planar/fetch.sh`; `data/liliao_large/loader.py`; `data/hristov/crosscheck.py`; `data/hristov/validate.py`; `LOGBOOK.md` entry 5 | OK | 8 | none |
| C8 | Section 3, table | Six commands; 105, 70, 64, 9, 23, 24; 295; six run times | Counts confirmed by running the suite; times as in the READMEs | READMEs of 010, 012, 020, 040, 050, 060; `LOGBOOK.md` entries 5, 6 | OK | 19 | none |
| C9 | Section 4, opening paragraph | Labels of 003 are read by 011, 020, 030, 031, 032, 040, 050, 070; 071 and 080 read 070 | Same eight and two folders by text search | `experiments/*/*.py`, `*.sh` | OK | 10 | none |
| C10 | Section 4.1, summary table | 19 rows: about 45 script names and 35 output files | All exist; claims match the READMEs (one claim: see A17) | this check | OK | 80 | none |
| C11 | Section 4.2, table and paragraph | 5 ms, 1 s, 6 s; 3.3e-15; 4.0e-14; 1e-5; 2e-7; 83 s; 9 and 6 workers; 35,895; 16,739; 19,156; 18 minutes | Same; `label_dev.py` asks for 6 workers and uses the source's own loader | `LOGBOOK.md` entries 1, 2, 3, 5; `experiments/000_prototype_figure8/proto_results.json`; `experiments/003_dev_labels/label_dev.py` | OK | 15 | none |
| C12 | Section 4.3, `010_label_audit` | Nine steps, their arguments and times; 6 workers; seed; 3,285; 1,697; 562, 281, 210, 0 | Same | `experiments/010_label_audit/README.md` "How to run"; `results/010_label_audit/tables.md` | OK | 24 | none |
| C13 | Section 4.3, `011_labeller_b` | 15 commands and times; 4 workers; 2,000 of 2,000 | Same | `experiments/011_labeller_b/README.md` section 2 | OK | 32 | none |
| C14 | Section 4.3, `012_canonical` | Eight steps and times; load 60 to 120; 684,357; 442,572; 2,374 | Same | `experiments/012_canonical/README.md` "How to run"; `results/012_canonical/readme_tables.md` | OK | 21 | none |
| C15 | Section 4.3, `020_hill_dev` | Nine commands; 1.5 hours; 135 s; 55 s; 2,700 s; 438 s; 222 s; 0.768; 0.999 | Same | `experiments/020_hill_dev/README.md` section 3; `results/020_hill_dev/tables.md` | OK | 18 | none |
| C16 | Section 4.3, `030_boundary_surrogate` | Nine commands; eight times; 34,895 | Same | `experiments/030_boundary_surrogate/README.md` "How to run" | OK | 18 | none |
| C17 | Section 4.3, `031_boundary_symbolic` | 15 commands; ten times; load 60 to 110; 0.957; 12 | Same; 12 rows, all identical | `experiments/031_boundary_symbolic/README.md` "How to run"; `results/031_boundary_symbolic/determinism_check.csv` | OK | 29 | none |
| C18 | Section 4.3, `032_boundary_physics` | Seven commands and times; 4 workers | Same | `experiments/032_boundary_physics/README.md` "How to run" | OK | 15 | none |
| C19 | Section 4.3, `040_continuation` | Eight commands; times; load about 50; `a_refine.py all` not completed | Same | `experiments/040_continuation/README.md` "How to run" | OK | 18 | none |
| C20 | Section 4.3, `050_o3_dev` | Eight commands; CPU times; outputs; 5 workers; 55 minutes | Same | `experiments/050_o3_dev/README.md` section 2 | OK | 24 | none |
| C21 | Section 4.3, `060_twist_dev` and `061_twist_stab971` | Nine commands; times; 4 workers; 35 minutes; 160 | Same | `experiments/060_twist_dev/README.md` "How to run"; `experiments/061_twist_stab971/README.md` | OK | 20 | none |
| C22 | Section 4.3, `070_regular_pilot` | Five commands; 73 + 2 minutes; 41 and 31 minutes; 97 s; 5 s; 9 and 4 workers; 19 / 13 / 0 / 40 | Same; options exist in the scripts | `experiments/070_regular_pilot/README.md` section 3; `experiments/070_regular_pilot/run_pilot.sh` | OK | 16 | none |
| C23 | Section 4.3, `071_regular_pilot_verify` | Nine commands; times; 6 workers; load 3 to 8; not executed end to end | Same | `experiments/071_regular_pilot_verify/README.md` sections 3, 10 | OK | 19 | none |
| C24 | Section 4.3, `080_lockbox`, rows 1 and 3 and closing lines | Two commands; 43 minutes; 6 workers; load 9 to 12; 0 jobs and 51,990 skipped; four verdicts "uninformative"; 3 orbits per stratum | Same (51,990 is the count for stages A to G; the README adds 32 and 1 for the later steps) | `experiments/080_lockbox/README.md` sections 5, 7, 12 | OK | 10 | none |
| C25 | Section 4.4, rows 2 to 4 | Under ten minutes; about 90 s; output paths | Same | `notes/02_index_topology_twins.md`; `notes/04_red_team_design_review.md`; `notes/03_support/` | OK | 6 | none |
| C26 | Section 5, limits of double precision | Six rows: 1,697 of 3,285; 530; 86 of 100; 2e-8 to 4e-8; 2e-4; 7e-11; 1e-9 | Same | the six files named in the table | OK | 10 | none |
| C27 | Section 5, neighbour draw | 7e-11; items L9, L5; defect D11; 656 of 656 | Same | `experiments/071_regular_pilot_verify/README.md` | OK | 5 | none |
| C28 | Section 5, last four paragraphs | Fields with CPU times; unsaved checks of 031, 032, 011; seed 20261224; README 6 workers against 10 in the configuration; item 14 | Same; `workers.neighbours` is 10 | `experiments/080_lockbox/README.md` sections 1, 4, 12; `experiments/080_lockbox/config_lockbox.json`; READMEs of 011, 031, 032 | OK | 9 | none |
| C29 | Section 6, all bullets | Seal by environment variable; refusal before loading; four validation uses; three hashes in the logbook; three openings, four rounds; form of the opening command; 79 records | Same. The loader lifts the seal for any non-empty value of the variable (see section 7 of this note) | `src/rfi/catalog.py`; `experiments/080_lockbox/README.md` sections 1, 2; `results/registry.csv`; `LOGBOOK.md` entry 6; `results/012_canonical/readme_tables.md` | OK | 12 | none |
| C30 | Whole document, wording rules and sealed data | - | No hit for the word kinds of `PROTOCOL.md` section 8; `results/080_lockbox/` is named once, as not read; the token is not printed | this check | OK | 2 | none |
| C31 | Whole document, paths and script names | 80 distinct full paths; 176 script names in commands | All exist | this check | OK | 256 | none |

## 7. Notes for the coordinator (outside the two documents)

These were met while checking and are not errors of the two documents.

| Point | Detail | Source |
| --- | --- | --- |
| The seal does not check the token | `PROTOCOL.md` section 4 says the loader strips fields unless the variable "is set to the token". The code lifts the seal for any non-empty value | `src/rfi/catalog.py` line 75 |
| Logbook count of repeated spatial orbits | "383 spatial orbits listed more than once" in the logbook; the provenance note says 381 orbits and 383 redundant records | `LOGBOOK.md` entry 3; `data/liliao_large/PROVENANCE.md` caveat 5 |
| Which interval the protocol's rule gives | For S4 minus S0 the frozen pipeline (resampling inside strata) gives [0.14, 0.46] on the pilot data, narrower than the interval quoted in the report | `results/080_lockbox_smoke/pilot_reanalysis/pilot_comparison.md` |
| Test settings come from outside the campaign folder | See A16 | `../../pytest.ini` |

## 8. Limits of this check

- README prose was read in the sections the two documents cite, and by text search elsewhere;
  the READMEs were not read line by line.
- Run times in `REPLICATION.md` were compared with the READMEs; only the test suite and four
  short scripts were run.
- Literature citations were compared with the notes and READMEs only. No paper was opened.
- The "Values" tallies were counted by hand while reading and may be off by a few; the row
  counts are exact.
- The sealed folder was not opened, so the statement "no number comes from the sealed run"
  rests on every number having been found in a development or validation file.

## Corrector's dissent

Appended 25 December 2026 by the agent that applied section 4 to the two documents. Each
source was opened again before editing. No verdict of section 4 is disputed: all 19 items
were changed in the documents. On two items the verdict is accepted and the "exact
replacement text" is not, so the text written into the document differs from it.

- **A15 (replacement text only).** The replacement says "under a heavier load a run can take longer". Section 3 of this note records the 686 s run of the test suite at load average 14 to 20, while the largest of the per-file times it is compared with, 70 to 141 s for `tests/test_hill.py`, was measured at load average 50 to 120 (`experiments/020_hill_dev/README.md` section 3). The folder therefore does not show that the load was heavier. Written in `REPLICATION.md` section 5: the suite took 686 s at load average 14 to 20, more than the per-file times of its section 3 add up to, with this note as the source.
- **A3 (replacement text only).** The replacement says "in the development mass family it does so up to K = 8". The report names two development mass families (its section 2), and in `roadmap_case1` the cut tide calls 0.29 of the orbits linearly stable at K = 4 with the clock (`results/020_hill_dev/tables.md`, table Ta, row "1.5 tpr"). The statement holds for the 1,500 sampled orbits of `roadmap_case2` (same table: share predicted stable 0.00 and balanced accuracy 0.500 up to K = 8). Written in `REPORT_part_A.md` section 3: "in the sample of the mass family `roadmap_case2` it does so up to K = 8".
