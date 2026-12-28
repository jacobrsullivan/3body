# Experiment 136, inputs export: the rows that an independent second code reads

*27 December 2026. Written by an AI research agent (label "inputs-export") for the coordinator. Not reviewed by a mathematician or a statistician. Nothing here is a test result. Paths are relative to the campaign folder `investigations/rf-influence-v1/`.*

**The author of the second code does not need this folder and should not open it:** `library_check.json` here is a record of a comparison with the library. The inputs and their description are in `results/136_round4_second_code/inputs/`.

## 1. Files

| File | What it is |
|---|---|
| `export_dev_inputs.py` | writes `results/136_round4_second_code/inputs/dev_prep.jsonl` (855 lines) from the loader of the library's run (`experiments/132_round4_rule/r4_dev.py`, imported read-only) and copies `standin_prep.jsonl` byte for byte; asserts order, K and m against four columns of `results/132_round4_rule/dev_per_orbit.csv` (`key`, `K`, `m_1`, `m_2`) and that every number reads back as the same double; writes `inputs_facts.json` |
| `inputs_facts.json` | counts, SHA-256, key listing and ranges of the inputs (no number of the library) |
| `check_no_library_output.py`, `no_output_check.json` | every key of every line of both files; key names against the column names of the library's tables; every number that is not whole looked for in the library's table row of the same orbit |
| `check_K_from_text.py`, `K_check.json` | K of each of the 855 rows formed by the check of section 2.1 of the rule text, with a code of its own (numpy and scipy; reference orbit only) |
| `check_against_library.py`, `library_check.json` | 26 rows of `dev_prep.jsonl` (two per set) handed to the library's `predict`; every key of the result except CPU times and the version string against `dev_per_orbit.csv`. The record holds relative differences and counts, no radius |

## 2. What was found

- **Export.** 855 lines, in the order of `dev_per_orbit.csv`; K and m equal to that table on every line; every number equal as a double to the one the loader hands to the library. SHA-256 of `dev_prep.jsonl`: `ac008fcbd474d02ff80a1a9714cf8d7170778898017f1604623aa4ff2336cef3`. SHA-256 of `standin_prep.jsonl` (24 lines; equal to that of the source): `74a5c13cf1f4b6b029166b118a55ba9cd9076508b4726d11a047adf462849ab0`.
- **No output of the library in the files.** `dev_prep.jsonl`: 16 keys per line, one layout; of 16,754 numbers that are not whole, none is found in the library's row of the same orbit. `standin_prep.jsonl`: 39 keys per line, one layout; of 935 such numbers, those found lie only in columns that repeat an input (`m2`, `m3`, `e`, `beta`, `q`, `period`, `omega_1`, `omega_2`). One key name, `status`, equals a column name of the tables that is not such a column; the two mean different things (twist status against the status of the prediction).
- **K from the text.** The check of the text returns the K of the row on all 855 lines, by both readings of "equals to 1e-4" (largest entry; Euclidean length). At the K of the row (122 lines with K = 3): 3.9e-12 at most. At another K: 0.0118 or more, except `devR2b#029` at T / 2 with 0.0013 (largest entry) and 0.0019 (Euclidean length).
- **The rows give the library's stored numbers.** 26 orbits, two per set (the rows at one third and two thirds of each set). On all 26, each of the 63 keys compared is equal to the cell of `dev_per_orbit.csv` as written (30 of the 63 are numbers with a fractional part; largest relative difference 0). No error, no abstention.

## 3. The library file differs from the checksum of the lock

`dev_per_orbit.csv` (SHA-256 `ad2c4c7c...`, as in `experiments/132_round4_rule/SHA256.txt`) was written with `r4_rule.py` of SHA-256 `8ea50edb83583ab2c49b16a8fe6e087acefab3379d3ef41f66c6762bd3f5c793`, the checksum that `SHA256.txt` and `PREPILOT_LOCK_ROUND4.sha256` list. On 27 December 2026 at 12:27 the file `r4_rule.py` was changed by another task; the check of section 2 ran the bytes of SHA-256 `52fc9363a9b28b1fb09b9caf454e3c99a16af40be70256bd165c4eea74f0b7b6` (read once; the same bytes in both processes; the file had that checksum before and after the run). In that file `phase_data` reads `orb["relative_rotation"]` without a default. The earlier file was not available to this task, so the two were not compared line by line. What the check shows is that the changed file returns the stored numbers of the earlier one on these 26 orbits. Whoever writes the freeze manifest has to list the new checksum.

## 4. How to repeat it

```
cd <campaign folder>/experiments/136_round4_second_code/inputs_export; export PYTHONDONTWRITEBYTECODE=1
PY=../../../.env/bin/python
$PY -B export_dev_inputs.py                  # seconds; integrates nothing
$PY -B check_no_library_output.py            # seconds
$PY -B check_K_from_text.py --workers 2      # about 35 seconds
$PY -B check_against_library.py --workers 2  # about 50 seconds
```

At no time did more than 2 processes of this task compute at once.

## 5. Rules kept

- No git command. No file named in `ROUND3_FREEZE_MANIFEST.txt` or `experiments/080_lockbox/FREEZE_MANIFEST.txt` was edited; nothing under `results/110_round3_test/` was changed (its preparation rows and tables were read through the loader); no protocol, report, logbook, lock, design note or rule text was edited. `r3_run.py`, `r3_analyse.py` and the round-3 pytest files were not run as programs. One point to know: the loader `r4_dev.py` imports `experiments/112_round3_stats/st_lib.py`, and that module has the line `import r3_analyse`; so `r3_analyse.py` was loaded as a module in the processes of `export_dev_inputs.py` (as in every run of experiment 132 that used the loader). Its `main` was not called, and no file under `results/110_round3_test/` or `experiments/110_round3_test/` has a change time after the start of this task.
- No sealed file was opened; `RFI_UNSEAL_LOCKBOX` was never set; no loader file under `data/` was run. The scripts of this folder open nothing under `data/`; the preparation rows are read from folders under `results/` (the loader's paths).
- Blind rule: nothing under `results/131_round4_families/` or `results/130_round4_design/families/` was opened. The only ids beginning with `r4` that were handled are the 24 stand-ins of experiment 132, which were copied and parsed and on which nothing was computed. The library was run on 26 development orbits of rounds 1 to 3; it integrates the reference orbit and its first-order variational equations and no neighbour.
- Modules imported read-only and without bytecode: `experiments/132_round4_rule/r4_dev.py` and through it `experiments/112_round3_stats/st_lib.py` (which imports `experiments/110_round3_test/r3_analyse.py` as a module) and `experiments/104_dev_master/m_lib.py`; the library `r4_rule.py` (as bytes, see section 3) and through it `rfi.dynamics`.

## 6. What was not checked

- The library on the 829 other rows, and on the stand-ins.
- The scales `ell` and `u`, the angles, the signs, the twist matrix and the action unit: copied, not recomputed.
- m against any calculation (compared with the library's table only).
- The check on K on the 24 stand-ins.
- Whether the changed `r4_rule.py` differs from the earlier one anywhere but in the reading of `relative_rotation`.
