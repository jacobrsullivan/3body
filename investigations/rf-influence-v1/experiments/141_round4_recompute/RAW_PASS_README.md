# The raw-record pass of the independent recomputation of round 4 (`raw_pass.py`)

*Written 28 December 2026 by an AI research agent (task label `raw-pass-build`) for the coordinator, while the long runs of the round-4 test were under way and before step 3 (the analysis) existed. Not reviewed by a person. This file and `raw_pass.py` are not on `ROUND4_FREEZE_MANIFEST.txt`. Paths are relative to the campaign folder.*

## 1. What it is

`PROTOCOL_ROUND4.md` section 13.5 asks for an independent recomputation: (a) seals, anchor, chain and manifest against the logbook; (b) the measured radii and what follows from them "from the raw records and the sealed files". The first pass, `recompute.py` (another agent), starts from the stage tables. This pass is the other half: it starts from the record lines of the neighbour runs and forms the stage tables again. It stops where `recompute.py` starts. The two passes together are two halves by two agents; they are not two full recomputations.

**No prediction enters.** The pass parses no predicted radius and compares nothing with one. It hashes `predictions.csv`, `second_code.csv`, `second_input.jsonl` and `selection.json` for the seal. Of `predictions.csv` it parses the columns `set`, `orbit_id`, `selection_index`, `role`, `deciding` and `mu` and drops every other cell unread (`mu`, the largest multiplier modulus of the orbit, is an input of label v2). Of `orbit_table.csv` and `horizon_table.csv` it parses the columns of counts, shares, measured radii and flags; a reader that is asked for a column of predicted radii refuses. For line 3 of the seal the rows of `prep.jsonl` and `predict.jsonl` are loaded as JSON, so their values pass through the process; of `predict.jsonl` the keys `id`, `K`, `m_1`, `m_2` and `mu` are used and no other. No analysis file is opened.

## 2. Command

```
.env/bin/python -B experiments/141_round4_recompute/raw_pass.py --run-folder <folder> --config <config> --out <folder> [--manifest ROUND4_FREEZE_MANIFEST.txt] [--logbook LOGBOOK.md] [--sets A,B] [--main-only]
```

With `PYTHONDONTWRITEBYTECODE=1` exported and `RFI_UNSEAL_LOCKBOX` unset (the script stops if it is set). One process; the record files are read line by line; the whole rehearsal record (203,616 record lines, 315 MB) takes about 4 seconds.

- `--manifest`: adds the comparisons of `manifest_sha256` and `config_sha256` of `seals_anchor.json` with the manifest file and its line of the config, of lines 7 to 9 of each seal with the manifest, and of `label_v2.py` with its line. It does not check the manifest as a whole (`shasum -a 256 -c` does that).
- `--logbook`: adds, as text searches in the logbook: every checksum of `chain.jsonl`; the registering lines `ROUND4 SEAL <set>: ...`, `ROUND4 ANCHOR SHA-256: ...` and, with `--manifest`, `ROUND4 FREEZE MANIFEST SHA-256: ...`; the checksums of `cost_after_main.json` and of each `horizon_plan.json` (protocol 13.3).
- `--main-only`: opens no long-run file, plan or horizon table (for a run whose long runs have not ended). Not part of the command for the test.
- `--sets`: a subset of the sets of the config.

**The command for the test run** (one line; to be run after the long runs, their re-check and the horizon tables of N2 and N3 have ended and after the coordinator has logged the four further checksums of `chain.jsonl`):

```
PYTHONDONTWRITEBYTECODE=1 .env/bin/python -B experiments/141_round4_recompute/raw_pass.py --run-folder results/137_round4_test/test_run --config experiments/137_round4_test/config_round4.json --manifest ROUND4_FREEZE_MANIFEST.txt --logbook LOGBOOK.md --out results/141_round4_recompute/raw_pass/test_run > results/141_round4_recompute/raw_pass/test_run.console.txt 2>&1; echo "exit code $?" >> results/141_round4_recompute/raw_pass/test_run.console.txt
```

**Exit codes:** 0, no cell differs, no checksum check fails, no record or file is out of place; 1, at least one of these (the report and the JSON files are written and list each); 2, refused before anything was read (the output folder lies inside the run folder or anywhere under `results/137_round4_test/`, the run folder lies inside the output folder or does not exist, a set of `--sets` is not in the config, or `RFI_UNSEAL_LOCKBOX` is set). An exception while one set is read is caught: the set is listed as "not read to the end", the other sets are read, and the exit code is 1.

**Written:** `RAW_PASS_REPORT.md`, `raw_pass_run.json` and one `raw_pass_<set>.json` per set, in `--out` and nowhere else. The JSON of a set holds every count: per record file the lines, statuses and labels per horizon; per orbit and rung the neighbours planned, with a record and regular at 1,000 and at 2,000 periods; rho_50, codes and flags; the re-check counts; per horizon orbit the planned rungs, the regular neighbours per rung and horizon and rho_50 per horizon; every cell count per part and sub-part; every difference with orbit, rung and neighbour; every note. The Markdown report lists up to 400 differences per set and says how many more the JSON holds. In the Markdown report a checksum of a seal, an anchor or a manifest is given by its first 12 digits (`LOGBOOK.md` entry 33, decision 16); the JSON files hold them in full, as the files of the pipeline do.

## 3. The seven parts

| Part | What is formed again | Compared with |
|---|---|---|
| 1 | Label v2 of every record of `neighbours.jsonl`, `recheck_tol.jsonl`, `neighbours_long.jsonl`, `recheck_long.jsonl`, at every horizon the record holds, by the frozen `experiments/100_label_repair/label_v2.py` (imported; its SHA-256 and four constants are compared with the config). Each record line is also read for its id, orbit, rung number, rung value, draw index, tolerance, horizons held and the marker `reused_from`. | No table cell of its own: the labels feed parts 2 to 5. Lines out of place (a neighbour that is not planned, a repeated id, a field that does not fit, a reused record in a test run) are listed and give exit code 1. |
| 2 | Per orbit, rung and horizon: neighbours planned, with a record, per label word; shares; complete; the ladder and the number of neighbours per rung; the rung plan of the horizon orbits by protocol 10.1; the rungs that hold long records. | `share_curves.csv`, `share_curves_long.csv` (every whole-number cell, the two shares, the median level shift as an extra); `orbit_table.csv` (`n_neighbours_expected`, `n_neighbours_found`, `n_linear_errors`, `complete`, the four columns per rung); `horizon_table.csv` (plan and count columns, `scored`); `horizon_plan.json`; the ladder of the config, of `selection.json`, of `tables_meta.json`, and in a test run of protocol section 4.5; the counts of `stages.jsonl` and `tables_meta.json`. |
| 3 | rho_50 and its code by protocol 4.4, written again in this file from the text; tail and re-crossing. | `orbit_table.csv` (2,000 and 1,000 periods, flags), `horizon_table.csv` (each horizon, and `rho50_main`), `horizon_plan.json`, the code counts of the stage. Equal: equal codes and a relative difference of at most 1e-9; the report prints how many values are not equal to the last digit. |
| 4 | Per orbit the neighbours re-checked at tolerance 1e-15 and the labels that change between regular and not regular, at 2,000 periods. | `orbit_table.csv` (`n_recheck`, `n_recheck_label_changed`), `tables_meta.json`, `stages.jsonl` (stage `tables`). |
| 5 | For every planned long run: its label at each horizon, the label of the main run of the same neighbour at 2,000 periods, the energy value at the final horizon, the re-check. | Every row of `horizon_neighbours.csv`; `labels_2000_compared`, `labels_2000_differ`, `label_words_2000_differ` of `horizon_table.csv`; the counts of stage `horizon_tables`. |
| 6 | SHA-256 and number of lines of every record file; the nine lines of each `predictions.sha256` (1, 2, 4, 5 and 7 to 9 against the files; 6 and 3 formed again by the recipes of `INTERFACE.md` section 4); the seal; the anchor. | `chain.jsonl`; the seal's own comment line; `seals_anchor.json`; `tables_meta.json`; the table checksums of the stage log; with the two options the manifest and the logbook. |
| 7 | Nothing: the statement of section 1, printed on the console and in the report. | |

## 4. What the texts did not determine, and what was taken

The report prints the full list (C1 to C19) each time. In short:

- **mu** is taken from `predictions.csv` (line 1 of the seal) and handed to the label function, so that the frozen function also compares the stored span of the linear excursion with the span of the rule.
- **A record with a result** is a line whose status is not `error`. **The linear excursion that the label needs** is the entry `linear[N]` when the first three conditions of protocol 4.2 hold at N; a record that lacks it, or whose stored span is not that of the rule, has no label there. It is taken from the record itself only.
- **Complete** is read on every horizon that the tables of the stage read (main runs: 1,000 and 2,000 periods; long runs: every horizon). The reading "2,000 periods only" is formed beside it; on the rehearsal the two give the same orbits.
- **The word `fail`** on a record with a result counts as a result that is not regular; the number of such labels is printed (rehearsal: 0).
- **`n_regular_off`, `share_off`**: the first three conditions of protocol 4.2 without the fourth.
- **The re-check** is read at 2,000 periods (long runs: at the final horizon) on pairs in which both labels can be formed.
- **rho_50** is written again from the text of protocol 4.4 and not taken from the frozen `rfi.neighbourhood.regular_radius`; tolerance as protocol 4.4 gives it for the analysis.
- **The horizon list in force** is the first `horizon_first_n` (cost file, key of the set that is played) orbits of `horizon_list` of `selection.json`.
- **Several lines of `chain.jsonl` for one file:** the last must equal the file; an earlier one with another checksum is printed as superseded.
- **The ladder of N2 and N3 in the test:** the config names the pilot's ladder file, which this pass does not open. The ladder of `selection.json` (lines 2 and 6 of the seal) is compared with the row of the set in the table of protocol section 4.5, equal to a relative 1e-12, with a note if a rung is not the same double. Not tried on a real case: no development set has a ladder from a file (a made-up config was used, section 6).

## 5. The first version, and what changed after `r4_tables.py` was read

- **Version 1** was fixed on 28 December 2026 at 06:31:28 GMT: `results/141_round4_recompute/raw_pass/frozen_v1/raw_pass_v1.py`, SHA-256 `4a48acdf2bf5e106e7710d681883a8b77965e25305336c04ca31263e4ea94358`. Until then its author had read the protocol, `INTERFACE.md`, the config files, `label_v2.py`, the logbook entries 39 and 40, and the files of the development rehearsal record (records, tables, logs); not `r4_tables.py`, `r4_lib.py`, `r4_workers.py`, `r4_run.py`, `recompute.py`, `rc_compare.py` or the README of this folder. `recompute.py`, `rc_compare.py` and that README have not been read at all.
- **Version 1 on the rehearsal record:** 0 cells differing in every part and set, nothing out of place, exit code 0 (output kept in `frozen_v1/rehearsal_dev/`). No difference had to be explained.
- **Then** `r4_tables.py` was read, and the lines of `r4_workers.py` and `r4_lib.py` that it uses. Five changes were made (version 2; the report prints them): (1) the column `label_words_2000_differ`, which `INTERFACE.md` does not list, holds every neighbour whose two label words differ, not only those of protocol 10.2 (d), and is now compared with that count; (2) a planned long run without a result has the status `missing` and empty cells after it; (3) `energy_err_final` follows the sentence of `INTERFACE.md` 5.6 to the letter, a fault of version 1; (4) the records with a field `linear_error` are counted and compared with the stage log; (5) the re-check cells of an orbit that is not complete are expected empty, and the stage totals are compared with the sums over complete orbits. Three more changes touch no comparison: the 12-digit form of seal and anchor checksums in the Markdown report; an exception while a set or the chain is read is caught and reported, and the other sets are still read; an orbit without a positive finite mu in `predictions.csv` is listed as out of place instead of stopping the pass. None of the changes alters a count on the rehearsal record: the per-orbit numbers, record counts and horizon numbers of version 1 and of the final version are equal there (compared key by key). An intermediate state of version 2 gave 6 differences on the rehearsal; each came from a fault of that state (change 1 looked the column up under a wrong name) and none from the records or the tables; it was corrected before the final version.
- **Kept, not removed** (differences that are known in advance; the report prints them): where a record with a result has no label, the pipeline and this pass can give different numbers. The pipeline reads completeness from the worker's field `linear_error`, this pass from forming the label. For a re-check record that lacks its linear excursion the pipeline takes that of the main (or long) record; this pass does not. **One of these is a place where the pipeline's count is not the sum that the protocol describes:** `labels_2000_compared` and `labels_2000_differ` of `horizon_table.csv` count a planned long run for which both records exist also when one label cannot be formed, and count such a pair as differing; protocol 10.2 says "A neighbour without a label at a horizon is left out of these sums". This pass leaves it out, so the difference would show. It arises only if a long record or a main record has no label; the report prints that number per file, and it is 0 on the rehearsal.
- **Read in `r4_tables.py`, for the record:** a record that needs a linear excursion, lacks it and does not carry the field `linear_error` makes the pipeline's table function stop with an error (seen in the differential trial below); the tables then do not exist.

## 6. Trials (development records and made-up changes only)

All in the scratch folder; the scripts and their console outputs are kept in `results/141_round4_recompute/raw_pass/trials/`. Nothing under `results/137_round4_test/test_run/` or `manifest_checks/` was opened, listed in detail or hashed, by the author or by any trial.

1. **The rehearsal record** `results/137_round4_test/rehearsal_dev/` with `config_rehearsal.json`: output in `results/141_round4_recompute/raw_pass/rehearsal_dev/`, console in `rehearsal_dev.console.txt` beside it. 0 differing, exit code 0 (section 7).
2. **Mutation trial** (`trials/mutate.py`): 17 scratch copies of set N1dev: one unchanged, 14 with one change each (a label of a main, re-check or long record; a record dropped, turned into an error line, repeated, or without its linear excursion; a wrong span; one cell of each table; one byte of `predictions.csv`; a rung taken out of the plan), and two unchanged ones run with `--manifest --logbook` and with `--main-only`. The tables and logs of the copies are the unchanged ones of the rehearsal. Each change was reported in the part where it belongs, with exit code 1; the unchanged copy differs in one cell (the run folder is not the `out_root` of the config).
3. **Differential trial** (`trials/differential.py`, `trials/pipeline_tables.py`): 18 scratch copies of N1dev, one unchanged and 17 with one change in the records; the pipeline's table functions (`r4_tables.orbit_table` and `horizon_tables`, called in memory with the rehearsal config; no stage started, nothing written outside the scratch folder) formed the five tables of the changed records, and this pass was run against them. The comparisons with the stage logs, the table checksums, the chain and the config line are left out of the count there, because those files are the unchanged ones. 14 cases: 0 cells differing. 3 cases (a re-check record and a long re-check record without their linear excursion; a long record with the field `linear_error`) differ in the places of section 5 that are known in advance, and nowhere else. In 1 case (a main record without its linear excursion and without the field) the pipeline's function stops with an error.
4. **Made-up test phase:** a scratch copy of the rehearsal config with `phase` set to `test`, a ladder named by a file, a set with `not_run.json` alone, and the real manifest and logbook: every branch ran; the differences reported were the expected ones (reused records in a test run, seals and checksums that the logbook does not hold, the development ladder of N3dev against the N3 row of protocol 4.5).
5. **Refusals:** output inside the run folder; output under `results/137_round4_test/`; `RFI_UNSEAL_LOCKBOX` set; run folder inside the output folder. Each gave exit code 2 and wrote nothing.

**Disclosed.** After the final version was fixed, the author ran `shasum -a 256 -c ROUND4_FREEZE_MANIFEST.txt` once, to see that no listed file had changed during this work. That command hashes every listed file, the files under `results/133_round4_pilot/pilot/` and `results/131_round4_families/` among them, which the task had told the author not to open. Their bytes were hashed by `shasum`; no content and no output line of those files was shown to the author (the lines of the two folders were filtered out), and every other line was OK. The author also ran `shasum -a 256 -c` on `results/141_round4_recompute/SHA256.txt` by mistake, which hashes `recompute.py`, `rc_compare.py`, the README of this folder and the first pass's development outputs; none of them was read.

**Not tried:** a real run of phase `test`; a set whose ladder comes from the pilot's file; a run with a record in error, an orbit that is not complete or a re-check label that changes, other than in the made-up copies (the rehearsal record has none; `LOGBOOK.md` entry 39 reports one changed re-check label in set N3 of the test); more than two horizon orbits per set; a `chain.jsonl` with a superseded line; a cut at the second decision point.

## 7. Result on the rehearsal record (final version)

Cells compared / differing, per part and set; nothing out of place in any set.

| Part | Kdev | U4dev | N2dev | N3dev | N1dev | run |
|---|---|---|---|---|---|---|
| 1, record lines read and labelled | 24,480 | 36,000 | 51,912 | 72,432 | 18,792 | |
| 2, shares, counts, completeness, ladder, plan | 24,658 / 0 | 36,178 / 0 | 52,765 / 0 | 73,345 / 0 | 19,233 / 0 | |
| 3, rho_50, codes, flags | 242 / 0 | 242 / 0 | 420 / 0 | 510 / 0 | 406 / 0 | |
| 4, the re-check | 84 / 0 | 84 / 0 | 134 / 0 | 164 / 0 | 132 / 0 | |
| 5, long runs | 1 / 0 | 1 / 0 | 5,005 / 0 | 5,005 / 0 | 3,533 / 0 | |
| 6, checksums | 21 / 0 | 21 / 0 | 25 / 0 | 25 / 0 | 25 / 0 | 56 / 0 |

All 179,904 main records and 22,488 re-check records of the rehearsal carry the marker `reused_from` (stored round-3 records); the 1,088 long records and 136 long re-check records are fresh. Every rho_50 compared (616 values, of the tables and the plan files) is equal to the last digit. All 16 lines of `chain.jsonl` equal their files. Lines 3 and 6 of all five seals were formed again by the recipes of `INTERFACE.md` and are equal; the anchor holds the five seals and the checksum of the config.

**What this does and does not show.** On the rehearsal record the stage tables are what this pass forms from the record lines, cell by cell. The rehearsal has no orbit that is not complete, no record in error, no label without its linear excursion and no re-check label that changes, so on that record the readings of section 4 were not put to a choice. The pass does not integrate a neighbour again and does not form a starting state again: a record line is taken as it stands.

## 8. Reading the output after the test run

1. The last line of the console file: `exit code 0` or `1`.
2. `RAW_PASS_REPORT.md`, section 1 (the table of cells compared and differing) and section 2 (per record file: lines, error lines, records with the marker `reused_from`, which must be 0 in a test run, labels that could not be formed, the word `fail`, the field `linear_error`). If "Without a label" is 0 in every row, none of the differences known in advance (section 5) can arise.
3. Each "Differences" and "Out of place" list. A difference is reported, not explained away, by this pass; section 5 says which ones have a cause that is known in advance.
4. A warning for the checksums: a difference in `chain: lines against the record files` or in a seal line means a file changed after its stage ended; the logbook comparisons fail when a checksum has not been entered yet.

## 9. Checksums

`results/141_round4_recompute/raw_pass/SHA256.txt` holds the SHA-256 of the final `raw_pass.py`, of this file and of version 1. The final `raw_pass.py`: see that file (this README is written before the last run and does not repeat the number, so that the two cannot disagree).
