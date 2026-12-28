# Support scripts of note 16 (check of the repairs before the freeze of round 3)

**DEVELOPMENT PHASE (26 December 2026).** Nothing here is a test result and nothing is frozen by it. Every script runs on development orbits (orbits measured before the freeze) or on made-up inputs, or reads documents, code and lists. No orbit of a test set (A, D, C2, L, H, U) is labelled, prepared, predicted or measured. No script opens a file under `results/114_unseen_family/prograde/` (the folder of the blind family hpro114) by itself; the registered tests do, through the pipeline's own search for ids (note 16, finding R2). No script writes `ROUND3_FREEZE_MANIFEST.txt`, and none writes into the campaign folder except the output files named below (written by redirecting the console).

Paths are relative to the campaign folder `investigations/rf-influence-v1`. Run from there with

```
export PYTHONDONTWRITEBYTECODE=1; unset RFI_UNSEAL_LOCKBOX
PY=.env/bin/python; N=notes/16_support_repairs; S=<a scratch folder outside the campaign folder>
```

Terms. **Clone**: a throw-away copy of the campaign folder in a scratch folder, made of symbolic links except for the files that a check alters. **Mutation**: one piece of a repair taken out of a copy of a pipeline file, to see whether a test then fails. **Seal**: the SHA-256 (a checksum) of the three checksums that fix the predictions of one set. **Manifest**: the list of frozen files with their checksums that the coordinator writes at the freeze; it does not exist.

| Script | What it does | Command | Run time here | Output kept |
|---|---|---|---|---|
| `rp01_make_scratch_root.sh` | builds a clone: experiments 110 and 112, the protocol, `results/110_round3_test/sets` and `dev_checks` are copied, the rest is linked; no manifest is written | `sh $N/rp01_make_scratch_root.sh $PWD $S/root` | 1 s | none |
| `rp02_mutations.py` | 56 mutations, one at a time, in a clone; after each the registered tests are run and the copy is restored | `$PY -B $N/rp02_mutations.py $PWD $S/root $S/mut.json` (ids may be given; three clones side by side were used) | 70 s per mutation; 25 minutes with three clones | `out_rp02_mutations.json` |
| `rp03_conclusion_patterns.py` | all 2,916 patterns of the seven verdicts through `r3_analyse.conclude()`; flags patterns whose sentence says more than the verdicts | `$PY -B $N/rp03_conclusion_patterns.py` | 1 s | `out_rp03_conclusion_patterns.txt` |
| `rp04_rehearsal_on_record.py` | the rehearsal on record against the stored draws, against the run before it, its seals, its P against experiment 118, its code checksums; own code | `$PY -B $N/rp04_rehearsal_on_record.py` | under 1 minute | `out_rp04_rehearsal_on_record.txt` |
| `rp05_blindness_scan.py` | every file that holds the prefix hpro114 (outside the blind folder, which is not opened), and every file that names a candidate of A, D, C2 or an id of the test lists of L and H; counts and file names only | `$PY -B $N/rp05_blindness_scan.py` | about 2 minutes | `out_rp05_blindness_scan.txt` |
| `rp06_nn_reference_cover.py` | measured development orbits that the reference table of comparator NN leaves out | `$PY -B $N/rp06_nn_reference_cover.py` | 2 s | `out_rp06_nn_reference_cover.txt` |
| `rp07_audit/sitecustomize.py`, `rp07_summarise.py` | logs the path of every file a Python process opens (set `RP07_LOG` and put the folder on `PYTHONPATH`); the summary compares the paths with the freeze list | used with the tests and with `rp08` in a clone; `$PY -B $N/rp07_summarise.py $PWD $S/root <log prefix>` | adds a few seconds | `out_rp07_audit.txt` |
| `rp08_behaviour.py` | the repaired behaviours run and watched in a clone, parts A to F (39 checks): stage 1 twice, a changed prediction, a changed table, a missing neighbour, a lost job, the second measurement with an incomplete orbit, a missing label, the rules of a test run through `main()` with a made-up answer of the freeze check, the mark of set C2, a failed prediction | `$PY -B $N/rp08_behaviour.py $S/root A B C D E F` | 4 minutes, at most 2 worker processes | `out_rp08_behaviour.txt` |
| `rp09_text_against_code.py` | 71 comparisons of numbers of the protocol outside its Appendices A and C with the code, the config, the C3 file, the NN table and `passmarks_v3.md` | `$PY -B $N/rp09_text_against_code.py` | 1 s | `out_rp09_text_against_code.txt` |
| `rp10_freeze_list.py` | the freeze list against the paths of the config, the modules in memory, path constants of the pipeline; dry run of the manifest command into a scratch file | `$PY -B $N/rp10_freeze_list.py $S/manifest_dry_run.txt` | 3 s | `out_rp10_freeze_list.txt` |
| `rp11_dev_numbers.py` | development values of the repaired or added statistics, recomputed with own code from the stand-in tables of experiment 112 | `$PY -B $N/rp11_dev_numbers.py` | 1 s | `out_rp11_dev_numbers.txt` |

Notes for a reader who runs them again.

- `rp08` part E replaces, in memory and in the clone only, the function `r3_lib.check_freeze` by one that returns a made-up answer, and uses a config that holds development sets only. The second lock (`r3_lib.refuse_unfrozen`) is untouched, so no test orbit can be reached. Reports written there say "phase test" although they hold development orbits; they exist in the clone only and were deleted with it.
- `rp02` leaves out the test `test_rehearsal_on_record_was_made_by_the_present_code`, which fails for any change of a pipeline file.
- The registered tests write and remove one file, `results/110_round3_test/dev_checks/made_up_manifest_of_a_test.txt`. In a clone made by `rp01` that folder is a copy, so runs side by side do not meet there.
- The clones and every scratch file were deleted at the end of the check. No `__pycache__` folder was left under the campaign folder.
