
## 6. What the manifest must hold

`ROUND4_FREEZE_MANIFEST.txt` holds lines of the form "SHA-256, two spaces, path" and nothing else (row D4). The freeze guard (`r4_lib.freeze_state`) refuses every stage unless every path of `r4_lib.FREEZE_FILES` is listed, and before every stage it compares **every** listed file, the additional ones too, with its checksum. A listed file must therefore not change until the test is over. `LOGBOOK.md` changes with every entry and is not listed.

**The checksums of this section are the first 12 digits of the SHA-256 as the files stood at {{time}} GMT on 28 December 2026. The manifest, not this file, fixes the checksums.** A file that changes before the freeze has the checksum of the manifest. "L" marks a file that the lock's checksum list `PREPILOT_LOCK_ROUND4.sha256` covers (136 of 136 OK when this file was last built, so each such file is as the lock states it). "R3" marks a file that `ROUND3_FREEZE_MANIFEST.txt` lists as well.

### 6.1 The 80 paths of `r4_lib.FREEZE_FILES`

Printed by importing `r4_lib` in a scratch process (the import reads the manifest of the first freeze and no file of a test family); each file was then hashed, and nothing of it was parsed or printed. The list holds 43 files of round 4 (`ROUND4_FILES`), the 2 files that `REQUIRED_AT_THE_FREEZE` names, and 35 files of the first freeze (the files of `experiments/080_lockbox/FREEZE_MANIFEST.txt` without `PROTOCOL.md`, which differs since round 3). `PROTOCOL_ROUND4.md` (path 44) and this file (path 45) are built side by side and name each other; the table gives no checksum for either, and the manifest gives both.

{{table:freeze_files}}

### 6.2 The additional files of entry 33, decision 17

Decision 17 names them by group. Each path below existed when this file was written (checked file by file).

{{table:additional}}

Remarks. (1) The outputs `one_radius.json` and `label_rule.json` store the checksum of their script; an edit of a script, even of a comment, means that the script is run again before the manifest is written. `one_radius.json` also stores the checksums of its 38 input files and of 7 imported code files. (2) `SIMS_SHA256.txt` lists 48 files of the simulation run (48 of 48 OK between 23:00 and 23:25 GMT on 27 December), among them every simulation file of this table but the two files of S9 and the list itself. `S3/s3_cases_a_b.md` was added to this table by the repair of 28 December 2026, because the protocol now gives its figures (section 11). (3) `SHA256_round3.txt` of the second-code comparison lists 38 files; by the count of the note two of its lines no longer hold, those of `LOGBOOK.md` and `notes/19_round4_design.md`, which changed after it was written. (4) `SHA256.txt` of the pipeline folder was written again on 28 December 2026, after the last change of a file of the folder, and its header gives the test counts of that time; if a file of the folder changes, it is written again.

### 6.3 The additional files of entry 34, point 17, and of entry 35, decision 9

Entry 34, point 17, names what the manifest lists beyond entry 33, decision 17: "the config check with its output and the config before filling; the README of experiment 139; the second computations; the two mix files; notes 20 and 21 with their support folders; the two returns files; the builders of the protocol and of the notes with their parts; `experiments/138_round4_pilot_runs/start.sh` and the kept start records of the pilots. Not this logbook." Each path below existed when this file was built (checked with `ls`, path by path, at {{time}} GMT on 28 December 2026).

**Single files** (15). The five files under `results/139_round4_freeze/second_computations/` are every file of that folder. `experiments/138_round4_pilot_runs/start.sh`, the one file of its folder, stands in the table of section 6.2.

{{table:open}}

**Single files of entry 35, decision 9** (3): "the three trial records". Each existed when this file was built (checked with `ls` at {{time}} GMT on 28 December 2026); none was opened or hashed for this file, and by the same decision nothing of the trial records is copied into the logbook.

- `results/137_round4_test/rehearsal_dev/made_up_outcomes/BRANCHES.json`
- `results/137_round4_test/rehearsal_dev/_guard_trial/guard_trial.json`
- `results/137_round4_test/rehearsal_dev/_test_path_trial/test_path_trial.json`

**Folders.** The coordinator lists the folders file by file as they stand when the manifest is written. This file gives each folder with the number of files that it held when this file was built ({{time}} GMT on 28 December 2026), counted again for this build by listing names; it gives no checksum of a file in them. A file that is added to a folder after the manifest is written is not on the manifest, and a listed file that is changed makes every stage refuse.

| Folder | Files | What it is |
|---|---|---|
| `notes/20_support_audit_seen/` | 70 | the scripts and outputs of the audit, the support folder of note 20 |
| `notes/21_support_freeze_prep/` | 52 | the support folder of note 21: the two returns files of the table above; the returns file `returns_wf_a6bedc35-d58.json` of the two agents of the run that entry 35 reports (the count was 51 before it was put there, and it rises by one with each returns file that is put there before the manifest is written); a file `prefreeze_config_check.py` and a file `one_radius.py`, each with another checksum than the file of that name in `experiments/139_round4_freeze/`; and the folder `rule_amend_scratch_of_build_1c/` (47 files, row E12) |
| `experiments/139_round4_freeze/build_documents/` | 21 | the builders of `PROTOCOL_ROUND4.md` and of this file with their parts: the two scripts, the 13 part files, the list of the 18 points, the list of the files of sections 6.2 and 6.3, a scan script, a `README.md`, and the first builds of both documents in `before/`. If `config_round4.json`, `r4_sentences.py` or `r4_conclude.N1_VOID` changed before the freeze, Appendices A and C of the protocol would be generated again with them |
| `results/133_round4_pilot/pilot/` | 64 | entry 35, decision 9: "every file under `results/133_round4_pilot/pilot/` (the pilot records, results and kept start records)". 4 files in the folder itself, 9 each in `N1/`, `N2/` and `N3/`, and 33 in `_starts/`, the kept start records that entry 34, point 17, names (entries 29 to 31 name that folder). **This line includes the six pilot result files that the table of section 6.2 lists** (`ladder_result.json`, `LADDER_RESULT.md`, `cost_result.json`, `COST_RESULT.md`, `N1/gate_result.json` and `N1/GATE_RESULT.md`), **so the coordinator lists no path twice:** the folder adds 58 paths to those of section 6.2. Counted by listing names; no file of the folder was opened for the count, and the builder of this file hashes the six files of section 6.2 and no other file of the folder |

**`LOGBOOK.md` is not listed** (entry 34, point 17: "Not this logbook."); it changes with every entry.

**Named by no decision and not listed above:** those of the 38 input files and 7 code files of `one_radius.py` that no list above holds (their checksums stand in `one_radius.json`, which is listed). The pilot record files `neighbours.jsonl` and `recheck_tol.jsonl` of N1, N2 and N3, which stood in this place before entry 35, are lines of the manifest by its decision 9 (the folder `results/133_round4_pilot/pilot/` above; their checksums stand in entries 30 and 31; not hashed for this file).
