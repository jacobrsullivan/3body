# Experiment 139: the two fixed readings of round 4, formed before the freeze

*27 December 2026. Written by an AI research agent (task label `one-radius`) for the coordinator. Not reviewed by a mathematician or a statistician. Nothing here is binding until the round-4 freeze manifest lists the files. Nothing here is a test result. Paths are relative to the campaign folder `investigations/rf-influence-v1/`.*

`PREPILOT_LOCK_ROUND4.md`, section 5 (4.6), registers two readings with no verdict that are "fixed on the manifest". `LOGBOOK.md` entry 33, decisions 6 and 7, say how each is formed. This folder holds one script per reading; the outputs are in `results/139_round4_freeze/`.

| Script | Output | Reading | Written by |
|---|---|---|---|
| `one_radius.py` | `one_radius.json` | "One radius fitted on all development families" (entry 33, decision 6) | task `one-radius`; described below |
| `label_rule_fit.py` | `label_rule.json` | "A label rule fitted on pilot orbits" (entry 33, decision 7) | another task; see the opening text of that script. This README does not describe it |

## `one_radius.py`

**What it forms.** One radius, the same for every orbit: the C0 construction of the lock (the cuts are half the lowest rung, the geometric means of consecutive rungs and twice the highest rung; the cut with the most near pairs right is taken, the smallest such cut on a tie) on the union of the rungs of all development ladders, over the 855 in-scope development orbits of rounds 1 to 3. A rung is one measured distance from an orbit. A near pair is an (orbit, rung) pair whose rung lies within 0.5 decades of the measured radius rho_50 of the orbit. A radius is right on a near pair when "rung at most the radius" and "at least half of the neighbours at that rung are regular" are both true or both false. The script quotes the three sentences of the lock and stops if one of them does not stand in the lock file letter for letter.

**Data.** The development loader of experiment 132 (`experiments/132_round4_rule/r4_dev.py`), compared row by row with `results/132_round4_rule/dev_per_orbit.csv`. Every file that the loader opens is listed in the output with its SHA-256. The script integrates no neighbour, computes no radius of a registered form, and reads no orbit of a round-4 test family and no sealed file; it stops without writing if a file with such a path was opened.

**Three counts that must agree in every cut**, or nothing is written: (A) with the functions of the test pipeline, `experiments/137_round4_test/r4_stats.py`; (B) with functions of the script itself that use the Python standard library only; (C) with `best_cut` of `experiments/132_round4_rule/r4_stats.py`. Counts A and B are first made on a made-up table of two orbits whose answer was worked by hand.

**Result** (development data; no verdict attaches to it).

- The radius is 0.1538635759366069, the geometric mean of the union rungs 0.133 and 0.178.
- It is right on 2,219 of 3,189 near pairs (share 0.696) of 855 orbits in thirteen development sets.
- Every radius from 0.133 up to, and not including, 0.178 gives the same count. One of the 39 cuts has the highest count, so the tie rule had no tie to break. The next cut below (0.1153) gives 2,201 and the next cut above (0.2054) gives 2,078.
- The union ladder has 38 distinct rungs, because the development sets were measured on ladders that differ.
- The stored outcomes are those over 2,000 periods for 818 orbits; the 37 orbits of set devR2b carry outcomes over 300 periods (36 orbits) and 382 periods (1 orbit), as the loader gives them.

**How to repeat it.** From the campaign folder, with `RFI_UNSEAL_LOCKBOX` not set (a few seconds, one process):

```
PYTHONDONTWRITEBYTECODE=1 .env/bin/python -B experiments/139_round4_freeze/one_radius.py
```

The output holds no date and no machine path; a second run writes the same bytes. `--check` writes nothing and compares what a run would write with the file that exists. `--out PATH` writes to another place.

**Not checked.** The loader of experiment 132 and the tables behind it were taken as they are: the script compares key, set, family, rho_50 and code with `dev_per_orbit.csv` and forms each rho_50 again from the stored share curve, and checks nothing else of them. Whether the union of the rungs is the right convention for several ladders is the coordinator's decision (entry 33, decision 6), not a finding of this script.

## `prefreeze_config_check.py`, the config before filling, and the second computations

*This section was added on 28 December 2026 by an AI research agent (task label `freeze-repair`), after the review of the config and of the fixed readings. After `LOGBOOK.md` entry 35 another AI research agent (task label `close-points-2`) added the paragraph on check (c) and the last paragraph. No second agent has read those two paragraphs.*

**`prefreeze_config_check.py`** is the check of the filled `experiments/137_round4_test/config_round4.json` before the freeze (`LOGBOOK.md` entry 33, decision 15). It was written by the task `repair-check`, put here with additions by the task `config-fill`, and extended by the task `freeze-repair`; its opening text says what each added. It is no module of the pipeline and computes nothing on an orbit. It opens the two config files and `r4_lib.py`, and with `--sources` also `LOGBOOK.md`, the summaries of simulations S1, S2, S3 and S5 and the two outputs of the fixed readings in `results/139_round4_freeze/`; it opens no list, label, pilot or ladder file. Its output `results/139_round4_freeze/prefreeze_config_check.out` holds no date and stores the SHA-256 of the script and of both configs, so any edit of the script or of the config means running it again:

```
PYTHONDONTWRITEBYTECODE=1 .env/bin/python -B experiments/139_round4_freeze/prefreeze_config_check.py \
    --filled experiments/137_round4_test/config_round4.json \
    --before results/139_round4_freeze/config_round4.before_fill.json \
    --before-sha256 7be48c452592d85c7ac301993389fb36cfd8420db6bb1089d29ae45b253a486a \
    --ladder-sha256 19187c76ad20de42ad5b93f4fdf57f2d6b06d4f159562c2df3c5fa26cd59facb \
    --criterion "criterion b: 19 of 768, fails from 16" --sources > results/139_round4_freeze/prefreeze_config_check.out
```

Result on the config as it stands (SHA-256 beginning `8907d2e53e57`): exit code 0, "Nothing found."; 28 leaves differ from the config before filling (17 entries filled, 11 texts, 0 others); 33 comparisons with source files, all equal; a second run gave the same bytes. What the check does not do: it shows a changed text in full and does not judge its wording; without `--sources` it does not compare an entry with its source. Of 33 altered configs that the reviewer made, the extended check refuses 30; the 3 that pass are one changed text and two runs without `--sources`.

**Once the manifest is written, the call above is not made as it stands:** it writes over `results/139_round4_freeze/prefreeze_config_check.out`, which is a file of the manifest. Check (c) of the pre-freeze check (`PROTOCOL_ROUND4.md`, section 13.1, step 7) writes its output to a scratch file, which is compared with the stored output (`LOGBOOK.md` entry 35, decision 5): the same call with `> <a scratch file>` as its last part, then `cmp <the scratch file> results/139_round4_freeze/prefreeze_config_check.out`.

**`results/139_round4_freeze/config_round4.before_fill.json`** is the config as it stood before it was filled (26,789 bytes; the checksum above is that of the pipeline's list of 21:45 GMT on 27 December 2026). It was copied here unchanged from the scratch folder of the task `config-fill`, where a restart of the machine could clear it. No stage reads it.

**`results/139_round4_freeze/second_computations/`** holds five files of the review `review-config-and-readings`, copied unchanged from its scratch folder: `my_one_radius.py` with `my_one_radius.out` (the one radius formed again by a second route to the share curves, development data only: all 39 cuts and counts equal `one_radius.json`), and `my_label_rule.py` with `my_label_rule.json` and `my_label_rule.out` (the label rule fitted again with exact rational arithmetic: the eight numbers agree with `label_rule.json` to a relative 1.3e-14). `my_label_rule.py` reads the 32 pilot radii of the ladder file and the labels of the pilot records; its outputs hold the eight numbers and the comparison, and no radius. The scripts hold absolute paths of this machine and were not run again here.

**`experiments/139_round4_freeze/build_documents/`** holds the parts and the two scripts from which `PROTOCOL_ROUND4.md` and `ROUND4_FREEZE_NOTES.md` are built (its own `README.md` gives the commands).

**`tests_before_manifest.out` and `tests_before_manifest.sha256`** (`LOGBOOK.md` entry 35, decision 1; written by the task `close-points-2` after its last edit of any file). The first holds the console output of the three test files of the pipeline, run on the final files before the manifest is written; its first line gives the date, the time in GMT and the three commands. The second lists the SHA-256 of every file of `experiments/137_round4_test/`, of `experiments/132_round4_rule/`, of `experiments/136_round4_second_code/code/` and of `PROTOCOL_ROUND4.md` as they stood after that run, in the form that `shasum -a 256 -c` reads. Check (d) of the pre-freeze check rests on these two files.
