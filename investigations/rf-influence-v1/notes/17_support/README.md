# Support files of `notes/17_prefreeze_response.md`

**DEVELOPMENT PHASE. Written 26 December 2026, before the freeze of round 3, by an AI research agent (label "prefreeze-fix"). Nothing in this folder is a test result, and nothing here writes a manifest or an output folder of the test in the campaign folder.** Every run used development orbits (orbits measured before the freeze) or made-up inputs. The trials ran in scratch copies ("mirrors") of the campaign folder, which were deleted at the end.

**Read this before any log.** Several logs show lines such as `ROUND 3 TEST RUN (frozen files checked against ROUND3_FREEZE_MANIFEST.txt)` and `set U (design U): verdict of the set: uninformative`. They come from a trial config of phase "test" whose six sets are the six DEVELOPMENT sets of `experiments/110_round3_test/config_rehearsal.json` under the names A, D, C2, L, H, U (`dev_opened`, `dev_R3`, `dev_R4`, `dev_L`, `dev_H`, `dev_U`), built by `notes/16_support_testpath/build_mirror.py`. "Set U" of a log is the rehearsal set `dev_U`: development orbits of the retrograde family `hier114`. No orbit of a test set and no orbit of the family `hpro114` was touched. The manifest named in those lines was a file inside the scratch mirror.

Terms: the *manifest* is the list of frozen files with their SHA-256 (a checksum) that the coordinator writes at the freeze; a *mirror* is a scratch copy of the campaign folder (real copies of `experiments/110_round3_test`, `experiments/112_round3_stats` and `tests`, links for the rest); the *seal* of a set is the SHA-256 of the three checksums that fix its predictions.

| File | What it is |
|---|---|
| `logs/m0_repro.log`, `logs/m0_repro2.log` | the findings testpath-TP-1, -TP-2, -TP-4, -TP-5, -TP-8 and -TP-9 reproduced with the code as it was BEFORE the fixes (mirror m0) |
| `logs/m1_faults.log` | the same commands with the code AFTER the fixes (mirror m1): the order of the stages, a job that ends its worker process (four starts), a fourth start, the later stages, the analysis with the seal of another set, an empty `timing.csv`, a comment line in the manifest |
| `logs/m2_predict.log`, `logs/m2_all.log`, `logs/m2_killed_start.log` | the whole path of a test run with the code after the fixes (mirror m2, 5 worker processes): stage 1 of six sets; a neighbour stage killed after 30 s and resumed; `neighbours`, `second`, `recheck`, `tables`, `analyse` for six sets; `--conclude` |
| `logs/m2_compare_with_rehearsal_v4.json` | the output folders of mirror m2 against the rehearsal on record, made by `notes/16_support_testpath/compare_with_rehearsal.py` |
| `logs/m2_faults_error_and_raise.log` | a job that returns the status "error" (three starts, then a refused fourth) and a job that raises, with the code after the fixes; the analysis script called directly after a file on the mirror's manifest was changed |
| `logs/compare_v4_v3.txt` | the rehearsal on record (`results/110_round3_test/rehearsal_dev_v4/`) against the one before it (`rehearsal_dev_v3/`), made by `scripts/compare_rehearsals.py` |
| `logs/rp08_after_fixes.txt` | `notes/16_support_repairs/rp08_behaviour.py` run again in a scratch clone after the last edit: 39 checks, 37 as the review recorded them; the two others are the intended effect of two fixes (section 7 of the note) |
| `logs/list_stage.log` | console output of the list stage (`--stage sets`) after the last edit; ids only, none printed |
| `logs/tests_final_cmd1.txt`, `logs/tests_final_cmd2.txt` | the last lines of the two registered test commands after the last edit |
| `passmarks_v3_rerun_with_version_2.2.md` | the simulation of `results/112_round3_stats/passmarks_v3.md` run again into a scratch folder with version 2.2 of the analysis script; the file on record was not overwritten |
| `scripts/compare_rehearsals.py` | compares two rehearsal folders: files byte for byte, neighbour records outside the timing fields; prints counts only |
| `scripts/m2_all.sh` | the driver of mirror m2 (it names the scratch folder of this session; a repeat needs another path) |
| `scripts/check_lost.py`, `scripts/made_up_worker_check.py` | `r3_run.run_lost_jobs_apart` on made-up jobs of no duration: they finish before the frozen job runner notices the ended process, which is why the registered test uses jobs that take a quarter of a second |

How the mirrors were made (S a scratch folder, R the campaign folder):

```
export PYTHONDONTWRITEBYTECODE=1; unset RFI_UNSEAL_LOCKBOX
$R/.env/bin/python -B $R/notes/16_support_testpath/build_mirror.py $R $S/m2 trial
rm $S/m2/PROTOCOL_ROUND3.md; cp $R/PROTOCOL_ROUND3.md $S/m2/      # a copy, so that edits of the text do not break the mirror's manifest
sh $R/notes/16_support_testpath/make_manifest.sh $S/m2              # the command of protocol 8.3 inside the mirror: 93 lines
cp $R/notes/16_support_testpath/trial_main_fault.py $S/m2/experiments/110_round3_test/
zsh scripts/m2_all.sh
```

One thing a reader should know: mirror m1 linked the protocol text of the campaign folder. When that text was edited, every stage in m1 was refused (`the round-3 manifest does not hold: ... differ ['PROTOCOL_ROUND3.md']`), which is the lock doing its work; mirror m2 holds its own copy of the text for that reason. In the kept logs the path of the scratch folder is written `<scratch>`.
