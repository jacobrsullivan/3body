# Completeness and replicability review of the campaign folder

Written 25 December 2026, between 12:16 and 12:50 GMT, by a reviewing agent that wrote none of
the reports, scripts or experiments. Units: G = 1. Paths are relative to the campaign folder
`investigations/rf-influence-v1` unless they start with `../`.

**Question.** A future researcher receives this folder and nothing else. What can that person
repeat, what is missing, and what would mislead?

**Rules kept.** No report, protocol, logbook, charter, source, data, result or experiment file
was edited. This note is the only file written in the folder. Git was not run, so every
statement about version control is a reading of the two `.gitignore` files. `RFI_UNSEAL_LOCKBOX`
was never set and no sealed subset was loaded. Files that hold sealed stability values were not
opened: for them only the names of JSON keys were counted with `grep -c`. Every number below
names the file that shows it; a number computed in this review says so.

**The folder changed while it was reviewed.** Five things arrived after the first reading:
`LOGBOOK.md` entry 10 (file time 12:16:06); a rewritten `experiments/090_replication/README.md`
(30,459 bytes at 07:40, 65,876 bytes at 12:22:12, now with a section 11 on Amendment 3);
`notes/10_report_top_factcheck.md` (12:29:57); a rewritten `REPORT.md` (143 lines at 12:15:16,
151 lines at 12:31:32, with the corrections of that fact-check); and a changed
`REPORT_part_B.md` (749 lines at 12:13:43, 763 lines at 12:38:49). Everything below describes
the later state, and line numbers are those of the versions in this table.

Versions reviewed (line count; file time on 25 December; first 16 hex digits of SHA-256):

| File | Lines | File time | SHA-256 begins |
| --- | --- | --- | --- |
| `REPORT.md` | 151 | 12:31:32 | `888607ec3bea2c99` |
| `REPORT_part_A.md` | 604 | 00:27:23 | `70d204a56c07088d` |
| `REPORT_part_B.md` | 763 | 12:38:49 | `98e199e90ab8d9a8` |
| `REPLICATION.md` | 439 | 00:27:23 | `bb29e53b736f1997` |
| `PROTOCOL.md` | 394 | 09:44:43 | not taken |
| `LOGBOOK.md` | 511 | 12:16:06 | `51c6d047d1488fa7` |

## 1. Result in brief

- **The cheap replication steps all pass.** The environment is present and equals the lock file,
  295 tests pass, every raw catalogue file equals its manifest, 35 of the 36 frozen files verify
  (the 36th is `PROTOCOL.md`, changed on purpose), every script that `REPLICATION.md` names
  exists, and the four print-only prototype scripts reproduce the logbook's numbers (section 2).
- **The verdict table of opening 1 reproduces from the stored stage files.** The frozen
  analysis, run again today into a temporary folder without any sealed data being loaded, gives
  the same four verdicts and a byte-identical per-orbit table in 274 s (section 2).
- **Largest risk: the folder would not survive a commit.** The parent repository's ignore rules
  drop `results/`, `data/` and `env/` at any depth. A researcher who receives the folder through
  git would get no output file, no data script, no manifest and no environment file (finding 1).
- **Stability data of two subsets that are still sealed lie in plain files** outside the loader
  that enforces the seal, written by data-acquisition scripts before the tiers were fixed. The
  seal itself opens every sealed subset for any non-empty value of the variable (finding 2).
- **`REPLICATION.md` stops before the sealed run, and opening 1 cannot be re-run from the folder
  as it stands:** the freeze check refuses because `PROTOCOL.md` now carries the amendments
  (finding 3). Text to append is in section 9.
- **One documented command is broken** (step 5 of experiment 012 reads a file that was moved),
  and the replication experiment refuses any regenerated copy of three stored inputs
  (findings 4 and 5).
- **Fifteen statements of `REPORT.md` cannot be followed through parts A and B to a script and
  an output file;** seven of them have a source that only the fact-check note names. Five
  sentences of part B went stale when the Amendment 3 results were inserted (finding 6,
  section 5).
- **Nothing depends on a temporary folder.** The string `/private/tmp/` occurs in no file of the
  folder. Absolute paths (`/Users/`) occur in 79 files, all of them logs, recorded outputs or
  environment records; none is in code (section 8).

### Repairs seen while this note was being finished (state at 12:47 GMT)

A first complete version of this note was on disk at 12:42. Between 12:44 and 12:47 a repair
run (`wf_75f6fc42-67f`, by `notes/workflow_tasks/README.md`) changed the folder on the strength
of it. The findings of section 3 keep their numbers and describe the folder as it stood at
12:42. What had changed by 12:47, as seen in file times and listings; none of it was tested
here:

| Finding | Change seen | What to know |
| --- | --- | --- |
| 1 | `.gitignore` (12:44:46) now re-includes `env/`, `data/` and `results/`, and keeps out `/data/*/sealed/`, `/data/derived/` and the two files above 100 MB | Three side effects. `/data/derived/` holds `orbit_index.parquet`, which `prepare_sets.py R2b` checks by SHA-256 (finding 5): a clone cannot prepare that set until the index is supplied, and a rebuilt index may not hash the same. `neighbours.jsonl` of the run folder is read by the frozen analysis and by experiments 082 to 084: a clone cannot repeat the 274 s check of section 2 without it. The comment names `data/SEALED_FILES.md`, which was not in the folder at 12:47 |
| 6, section 5 | `REPORT.md` was rewritten again at 12:45:30 (153 lines; SHA-256 begins `a3fb72087d298c0e`). Rows 13, 14 and 15 of section 5 are applied; line numbers up to 135 are unchanged | Line 148 now reads "How to reproduce the development phase and the sealed-data run: `REPLICATION.md`". At 12:47 `REPLICATION.md` still had the file time 00:27:23 and no section 7, so the sentence was ahead of the file |
| 7 | Outputs stored at 12:45 to 12:46: `results/002_routh_symbolic/stdout_routh_from_tidal_table.txt`, `results/000_prototype_figure8/stdout_check_lib.txt` and `stdout_proto_mp.txt`, `results/001_clock/stdout_clock_proto.txt`; a folder `results/004_K_truncation/` was being written | The READMEs were not yet there. The stored outputs were not compared with table 6.2 |
| 8 | `notes/workflow_tasks/` (12:45:08): a README and 11 orchestration scripts with the task texts | It names four runs that `LOGBOOK.md` does not: `wf_cacb1aaf-185`, `wf_2b6a2dd6-7cc`, `wf_1ec7b700-bd7`, `wf_75f6fc42-67f` |
| 11 | The seven processes were gone at 12:46 | **Stopping them changed two files of the record of opening 1.** At 12:44:43 each of the two console logs gained the same two lines, a `resource_tracker` warning about leaked semaphores, written through the log pipe that the processes still held: `results/080_lockbox/opening1_console.log` went from 467 to 469 lines and `results/080_lockbox/liliao_large__nonhier135445/logs/run_all.log` from 466 to 468. No other file of the run folder has a later time than before (`postfreeze/generated.jsonl`: 09:15:06). Record the stop and these two lines in `LOGBOOK.md` |

A new folder `experiments/099_report_page/` (12:38) was not reviewed.

## 2. What was run in this review

All commands were started from the campaign folder with `PYTHONDONTWRITEBYTECODE=1` and with
`RFI_UNSEAL_LOCKBOX` unset. Console output went to a temporary folder outside the campaign
folder and is not kept.

| Check | Command or method | Result |
| --- | --- | --- |
| Environment files | listing of `env/` | `environment.yml`, `lock.yml`, `explicit-lock.txt`, `create.log` (last line `exit=0`), `lock.err` (empty) |
| Environment against the lock | `import` of each package in `.env/bin/python` | Python 3.12.16, NumPy 2.5.5, SciPy 1.18.1, SymPy 1.14.0, mpmath 1.4.1, heyoka 7.15.0 (with `heyoka.real`), pandas 3.1.2, scikit-learn 1.10.0, pyarrow 26.0.1, pytest 9.2.0, matplotlib 3.11.2, python-flint 0.9.0, PySR 2.7.3, juliacall 0.9.36: equal to `env/lock.yml` and to `REPLICATION.md` section 1 |
| Test suite, the one-line form | `.env/bin/python -m pytest tests -q -p no:cacheprovider` | **295 passed in 93.92 s** (wall 94 s; load average 2.7 at the start, 7.3 at the end). pytest took its settings from `../../pytest.ini` |
| Test suite as a copy of the folder alone would run it | the same with an empty configuration file and `--rootdir` set to the campaign folder | **295 passed in 74.22 s**. `REPLICATION.md` section 3 says this "was not tried"; it now has been |
| No cache written | search for `.pytest_cache` and for `.pyc` files newer than 12:10 | none |
| Raw catalogue files | `.env/bin/python data/liliao_large/fetch.py --verify`; for the other two sources, SHA-256 of every file listed in `MANIFEST.json` | `liliao_large` 23 of 23 equal (49,717,970 bytes); `liliao_planar` 14 of 14 (7,706,601 bytes); `hristov` 1,695 of 1,695 (156,621,284 bytes). Nothing missing |
| Frozen files | `shasum -a 256 -c experiments/080_lockbox/FREEZE_MANIFEST.txt` | 35 OK; `PROTOCOL.md` FAILED, as `LOGBOOK.md` entry 8 says it must. `results/080_lockbox/PROTOCOL_as_frozen_v1.0.md` hashes to `ee879276...e120`, the manifest's line for `PROTOCOL.md`. The manifest hashes to `c09c1b02...9ed6` and `config_lockbox.json` to `ca2bcb71...2c92`, as in `LOGBOOK.md` entry 6 |
| Scripts named in `REPLICATION.md` | every `E=/...` token resolved against its experiment folder | 152 of 152 exist |
| Paths cited in documents | every path beginning `experiments/`, `results/`, `data/`, `src/`, `notes/`, `tests/` or `env/` in the seven top-level documents, 18 READMEs, the notes and the provenance files | all exist except the two in finding 12 |
| Hard-coded input paths in scripts | every `ROOT / "data" / ...`, `ROOT / "results" / ...`, `ROOT / "notes" / ...` in `experiments/`, `notes/`, `src/`, `tests/` | 67 paths; 1 missing (finding 4) |
| Print-only prototypes | `.env/bin/python experiments/002_routh_symbolic/routh_from_tidal_table.py` (6 s); `experiments/000_prototype_figure8/check_lib.py` (3 s); `experiments/001_clock/clock_proto.py` (5 s); `experiments/004_K_truncation/k_trunc_fig8.py` (54 s) | all four reproduce the values of `LOGBOOK.md` entries 1 and 2 (section 6, table 6.2) |
| Frozen analysis repeated on the stored stage files | `.env/bin/python experiments/080_lockbox/analyse_lockbox.py --config experiments/080_lockbox/config_lockbox.json --run results/080_lockbox/liliao_large__nonhier135445 --out <temporary folder>` (no catalogue is loaded and no variable is needed) | **274 s wall, one process.** The four verdicts are the same. `orbit_table.csv` is byte-identical to the stored `analysis/orbit_table.csv`. `summary.json`, `verdicts.json` and `tables.md` differ from the stored files in 8, 8 and 4 lines, all of them the warning that `PROTOCOL.md` now differs from the freeze manifest; no number differs (`diff`). The stored files list no differing file, so the stored analysis of 09:33 ran on the frozen protocol text, as `LOGBOOK.md` entry 8 says |
| Amendment 3 numbers of part B against their source | the eight rank correlations and four differences of `REPORT_part_B.md` section 7 against `results/090_replication/logs/analysis_amendment3.log` (written 12:17:47) | equal |

Not run: any experiment that writes under `results/` or `experiments/`; anything that loads a
catalogue subset; `experiments/000_prototype_figure8/proto.py` (it overwrites
`proto_results.json`); a rebuild of the environment.

## 3. Findings, ranked by importance

### Finding 1. A commit of the folder would leave out `results/`, `data/` and `env/`

**What.** `REPORT.md` section 7 asks the owner to commit the work. The parent repository's
`../../.gitignore` holds the patterns `env/` (line 7), `data/` (line 53), `results/` (line 54)
and `*.parquet` (line 57). None begins with a slash, so each applies at any depth. The campaign
folder's own `.gitignore` lists `.env/`, `data/raw/`, `__pycache__/`, `*.pyc` and
`.pytest_cache/` and re-includes nothing. The parent file re-includes results folders by hand
for two other parts of the repository (lines 76 to 88), which shows the rule bites.

**Consequence.** A commit would carry the documents, `src/`, `tests/`, `experiments/` and
`notes/`. It would not carry:

- any output: `results/` holds 899 files and 1.32 GB, among them `results/registry.csv`,
  `results/opening1_token.txt`, `results/080_lockbox/PROTOCOL_as_frozen_v1.0.md` and the verdict
  file;
- the fetch scripts, loaders, manifests and provenance notes of every catalogue, the benchmark
  generators (`data/benchmarks/generators.py`) and the orbit index (`data/derived/`);
- the environment definition and both lock files (`env/`).

Four files of the freeze manifest are among them (`data/liliao_large/loader.py`,
`data/liliao_large/MANIFEST.json`, `env/lock.yml`, `env/explicit-lock.txt`), so the freeze check
of a fresh clone would fail. `REPLICATION.md` section 1 says only that `.env/` and `data/raw/`
are outside version control.

**Fix.** Append to the campaign folder's `.gitignore`:

```
!/env/
!/data/
/data/raw/
!/results/
!/data/derived/*.parquet
```

This was not tested (git was not run here). Test it with
`git check-ignore investigations/rf-influence-v1/results/registry.csv investigations/rf-influence-v1/env/lock.yml investigations/rf-influence-v1/data/liliao_large/loader.py`.
The command lists the paths that are ignored: by the reading above it lists all three now, and
it must list none once the lines are in place.

Two further decisions belong with the commit:

- Two files exceed 100 MB, the size above which GitHub refuses a file (general knowledge, not a
  file of the folder): `results/012_canonical/fp/liliao_large__nonhier135445.jsonl` (215.3 MB)
  and `results/080_lockbox/liliao_large__nonhier135445/neighbours.jsonl` (131.2 MB). Compress
  them, store them with a large-file extension, or leave the first one out (it can be
  regenerated, section 8.4).
- `REPLICATION.md` section 2 says the redistribution terms of the catalogues are unsettled and
  asks that the derived index be treated like the raw data "until the owner decides". The
  fingerprint files, the stored reference states (`prep.jsonl`) and `flags.json` of the run
  folder are derived from the same tables. Pushing them to a shared repository is that
  decision.

### Finding 2. Sealed stability data lie outside the loader, and the seal is weaker than the protocol says

**What.** `PROTOCOL.md` section 4 says all code reads catalogues through `rfi.catalog.load`,
which strips stability fields of lock-box subsets. `LOGBOOK.md` entry 10 says the subsets
`spatial10059`, `unequal1349` and `free24582` "were never opened". Six data-acquisition scripts
read the sources' own loaders directly and wrote stability fields of lock-box subsets into
files that sit beside them. `LOGBOOK.md` entry 5 records that one such file was moved to
`data/liliao_large/sealed/`; the others were not. `REPLICATION.md` section 2 warns about three
of the scripts and names none of the stored files.

No file below was opened in this review. The counts are counts of key names
(`grep -c`, `grep -o | wc -l`).

**2a. Stored files that hold stability fields of lock-box subsets, outside `sealed/`.**

| File | What the key names show | Written by |
| --- | --- | --- |
| `data/liliao_large/validation.json` | `flag_linearly_stable` on 250 lines, `computed_linearly_stable` on 428, `stability_indices_re` on 428; ids of `spatial10059` on 161 lines and of `nonhier135445` on 101 | `data/liliao_large/validate.py` (lines 387, 430 to 444, 703) |
| `data/liliao_large/validation_full.json` | `flag_linearly_stable` on 356 lines; 5 keys ending in `by_flag`; `spatial10059` on 1,005 lines | `data/liliao_large/validate.py --only-all` (lines 713, 788 to 797, 823) |
| `data/liliao_large/extra_checks.json` | key `by_symmetry_and_flag`; `spatial10059` on 3,078 lines | `data/liliao_large/extra_checks.py` (lines 91, 159 to 163) |
| `data/hristov/validation.json` | `given_max_abs_multiplier` 480 times, `given_linearly_stable` 480 times; `free24582` 43 times | `data/hristov/validate.py` (lines 121 to 123) |
| `data/hristov/validation_checkpoint.jsonl` | the same two keys 480 times each; `free24582` 40 times | same script (line 307) |
| `data/hristov/crosscheck.json` | `free24582` 13 times; the script writes stability classes per subset and compares multipliers of that subset | `data/hristov/crosscheck.py` (lines 188, 234, 336, 504 to 526) |
| `data/liliao_large/sealed/duplicate_check.json` | inside `sealed/`; protected only by `sealed/README.txt` | `data/liliao_large/duplicate_check.py` |

Prose that states sealed flag counts: the docstring of `data/liliao_large/loader.py` (lines 9
and 16 to 17), `data/liliao_large/PROVENANCE.md` (line 24; the README of experiment 012 adds
that this note "prints the flags of eight named lock-box records"), and `LOGBOOK.md` entry 3.
After opening 1 the run folder holds `flags.json`, the flags of the opened family; that is by
design.

**Fix for the stored files.** Move each file of the first six rows into a `sealed/` folder of
its source, and leave in its place a copy from which the records and summaries of lock-box
subsets are removed. A copy keeps the paths valid that `PROVENANCE.md`, `REPLICATION.md`
section 2 and `data/liliao_large/duplicate_check.py` (line 61) use.

**2b. Scripts that read lock-box stability fields without the loader, with a one-line fix each.**

| Script | What it does | One-line fix |
| --- | --- | --- |
| `data/liliao_large/loader.py`, lines 345 to 361 | run by itself it counts `given["linearly_stable"]` for every subset, lock-box included, and prints the counts | delete line 358 (`flags[str(r["given"].get("linearly_stable"))] += 1`). The file is in the freeze manifest, so make the change with the next freeze and rewrite the manifest |
| `data/liliao_large/validate.py`, line 78 | `SUBSETS = loader.SUBSETS`: samples every subset, stores each record's flag and recomputes its multipliers | `SUBSETS = ("roadmap_case1", "roadmap_case2")` |
| `data/liliao_large/duplicate_check.py`, lines 73 and 106 | reads `given["stability"]` of `spatial10059` and writes `duplicate_check.json` beside itself, so a new run puts the file back outside `sealed/` | line 106: `os.path.join(HERE, "sealed", "duplicate_check.json")` |
| `data/liliao_large/extra_checks.py`, line 91 | stores each record's flag, then tabulates symmetry class against flag for `spatial10059` | line 91: `"flag": None}` |
| `data/hristov/validate.py`, line 237 | the default of `--subsets` is every primary subset, `free24582` included; lines 121 to 123 copy its multiplier, class and flag | line 237: `default=",".join([s for s in L.PRIMARY_SUBSETS if s != "free24582"] + ["euler421562"])` |
| `data/hristov/crosscheck.py`, line 691 | loads every primary subset with the source's loader and compares or recomputes multipliers of `free24582` | line 691: `S = {n: catalog.load("hristov", n) for n in L.PRIMARY_SUBSETS}` with `rfi.catalog` imported, `free24582` dropped from the tuples on lines 234, 336 and 504 and skipped in the loop of line 188 |
| `data/hristov/loader.py`, line 711 onwards | given one subset name it prints the first record in full | print `sorted(recs[0]["given"])` only |
| `experiments/003_dev_labels/label_dev.py`, lines 13 to 15 | loads any subset named on the command line with the source's loader. The records carry no tier, so `rfi.labels` does not refuse them and a lock-box family would be labelled without a registry row | replace the three lines by `from rfi import catalog; assert catalog.tier(src, sub) == "dev"; recs = catalog.load(src, sub)` |

`experiments/003_dev_labels/peek_sym4860.py` also reads raw files directly, but of a
development-tier subset. None of the fixes in this table was tested; each is the smallest
change that stops the read.

**2c. The seal accepts any value and opens every subset.** `src/rfi/catalog.py` line 75 tests
only whether `RFI_UNSEAL_LOCKBOX` is non-empty. `PROTOCOL.md` section 4 says the variable must
be "set to the token written in the logbook entry of the opening". With the variable set for
opening 1, `catalog.load` would also have returned the stability fields of `spatial10059`,
`unequal1349` and `free24582`. No script of the folder was found that loads them unsealed.
*Fix* (the file is frozen, so with the next freeze): keep a table of opened families and
tokens and strip unless `os.environ.get("RFI_UNSEAL_LOCKBOX") == TOKENS.get((source, subset))`.

**Why this ranks second.** Two of three openings remain (`REPORT.md` section 7). Their value
rests on nobody having seen the stability data of the subsets they would open. That can no
longer be shown from the folder for `spatial10059` and `free24582`: the files of table 2a are
one `cat` away, and the scripts print summaries of them when they run (for example
`data/liliao_large/validate.py`, lines 557 to 559 and 699 to 701). The same holds, before the
freeze, for the opened family: `LOGBOOK.md` entry 3 quotes its flag count (13,315) three
entries before the freeze. `REPORT.md` says this about the opened family since its rewrite of
12:31 (line 18). Parts A and B do not say it, and no document says that the same was done to
the subsets that are still sealed, or that the stored files remain. Before a second opening,
state which of these aggregates the designer of that test had seen.

### Finding 3. `REPLICATION.md` stops before the sealed run, and opening 1 cannot be re-run as the folder stands

**What is missing from `REPLICATION.md`.** Its title, its first paragraph and its section 6
("Not covered here") limit it to the development phase, while `REPORT.md` section 8 lists it as
"How to reproduce everything". It has nothing on the sealed stages of experiment 080, on
experiments 081 to 084 and 090, or on notes 06 to 10. Section 9 of this note is text to append.

**What blocks a re-run, beyond missing text.**

1. *The freeze check refuses.* `experiments/080_lockbox/verify_freeze.py` stops a run on a
   subset outside the development tier when any frozen file differs from the manifest
   (the `sys.exit("REFUSED before loading: ... frozen file(s) differ ...")` branch).
   `PROTOCOL.md` differs since the amendments were copied in (`LOGBOOK.md` entry 8; confirmed
   with `shasum` today). So the opening command of `LOGBOOK.md` entry 6 would now be refused.
   This was read in the code and not executed, because executing it needs the unsealing
   variable. *Fix:* keep `PROTOCOL.md` byte-identical to the frozen text and put the amendments
   in a file of their own (`PROTOCOL_AMENDMENTS.md`), or tell the replicator to work in a copy
   of the folder in which `PROTOCOL.md` is replaced by
   `results/080_lockbox/PROTOCOL_as_frozen_v1.0.md`.
2. *"Start the same command again" would not repeat what was done.* The README of experiment
   080 (section 1) gives this as the way to resume. The post-freeze folder marks the stages
   `targets` and `score` as done and not `generate` (`postfreeze/stage_done/`), and
   `postfreeze.py` runs every stage by default (line 329). Started again, `run_all.sh` would
   continue generation over the rest of the 4,226 lattice targets, which Amendment 2 put at
   about 100 CPU hours (`notes/07_amendment_2_postfreeze_subset.md`). Read in the code, not
   executed.
3. *Three command lines were not recorded.* The first analysis (output
   `analysis_before_postfreeze/`, file time 08:31), the final analysis (`analysis/`, 09:33) and
   the start of `experiments/081_postfreeze_subset/run_subset.py` appear in no log. The scoring
   command is recorded (`postfreeze/MANIFEST.json`, key `command`). The stop of the first
   generation run left no trace either: `results/080_lockbox/opening1_console.log` ends with the
   line `targets: 4226`.
4. *The 42 early targets cannot be regenerated on purpose.* They are the first 42 of the lattice
   in file order (`postfreeze/generated.jsonl`), produced by a run that was interrupted. No
   script selects them. A re-run that starts from an empty `generated.jsonl` and runs only
   `run_subset.py` gets 500 targets, not 538.
5. *Experiments 082, 083 and 084 read `analysis_before_postfreeze/`*
   (`experiments/082_opening1_recompute/compare.py` line 27;
   `experiments/083_opening1_remeasure/analyse_part1.py` line 75 and `analyse_part3.py`
   line 164; `experiments/084_opening1_diagnosis/d07_tables_audit.py`). The documented pipeline
   writes only `analysis/`.
6. *Experiment 081 has no README, and its docstring misdescribes its arguments.* It says
   `run_subset.py N_FIRST [N_LAST]`; the code takes a single argument as the end of the slice
   (lines 25 to 26). The further batches that Amendment 2 prescribed would be
   `run_subset.py 500 750`, and so on.

**Fix.** Append the text of section 9. Add a README to experiment 081. Record in
`LOGBOOK.md` the three command lines of item 3.

### Finding 4. One documented command is broken: step 5 of experiment 012

**What.** `experiments/012_canonical/03_validate_rules.py` line 168 reads
`data/liliao_large/duplicate_check.json`. That file was moved to `data/liliao_large/sealed/` on
24 December at 20:49 (`LOGBOOK.md` entry 5; listing of `sealed/`), after the script's last run
(its log is from 18:30). `REPLICATION.md` section 4.3 lists the script as step 5 of experiment
012. It will stop with a missing-file error in its part F. This was read in the code; the
script was not run because it writes under `results/`. The README of experiment 012 (line 370)
and its design note still give the old path.

**Fix.** Write a copy of the file that holds only the key `ids` of each group (the only key the
script reads, by its own comment on line 167) as `data/liliao_large/duplicate_groups_ids.json`,
and point line 168 at it. Reading the sealed file in place would work too, but it keeps a
script of the open pipeline opening a sealed file.

### Finding 5. The replication experiment refuses regenerated inputs

**What.** `experiments/090_replication/prepare_sets.py` stops with "REFUSED: ... is not the file
this experiment was written against" when the SHA-256 of a stored input differs from the value
in its configuration (lines 270 to 271, 372 to 373 and 441 to 444). Three inputs are pinned
(`experiments/090_replication/config_amendment3.json`; the first also in
`config_replication.json`):

| Pinned file | Needed by | Why a regenerated copy differs |
| --- | --- | --- |
| `results/061_twist_stab971/stab971.jsonl` (`9af407f7...`) | R2, R2b | each line carries a field `seconds_label` |
| `results/labels_rung0/liliao_large__roadmap_case2.jsonl` (`1dec8142...`) | R4 | each line carries `seconds` and `cpu_seconds` |
| `data/derived/orbit_index.parquet` (`529e938a...`) | R2b | not tested whether a rebuild is byte-identical |

All three hash to their pinned values today. A researcher who rebuilds experiments 003 or 061
as `REPLICATION.md` section 4 describes cannot then run experiment 090 without editing its
configuration. All three files lie under `results/` or `data/`, so finding 1 removes them from
a commit.

**Fix.** Ship the three files. In the appended text say that they must not be regenerated
before experiment 090 (section 9 does). Better, for a later version: pin a checksum of the
fields that are used (ids, verdicts, margins, scores), not of the bytes.

### Finding 6. Statements of `REPORT.md` that cannot be followed through parts A and B; stale sentences in part B

**What.** `notes/10_report_top_factcheck.md` checked the numbers of the earlier `REPORT.md`
(143 lines) against output files: 113 items, 49 not OK. The report was then rewritten with
that note's replacement texts. This review asked a narrower question of the rewritten version:
can a reader go from a statement of `REPORT.md` through part A or part B to a script and an
output file? For fifteen statements the answer is no (section 5, first table). They fall into
four groups:

- *Seven have a source in an output file, a README or a provenance note, but not in part A
  or B* (rows 2, 5, 6, 7, 8, 10, 11). The rewrite took numbers straight from the fact-check
  note, so the trail now runs from `REPORT.md` to `notes/10` to the file, and parts A and B
  were not brought along.
- *Three have no stored source:* the count 60 for the bar of H-regular (row 3), the 15 orbits
  whose measured radius is at or below the test distance (row 9), and the `git status` check
  (row 14). The first two were computed for the fact-check, whose recomputations are reported
  without a script.
- *Three point to something that is missing or out of date:* the Routh result (print-only,
  row 4), the re-measurement (part B still says "in progress", row 12), and `REPLICATION.md`
  as the place to "reproduce everything" (row 15).
- *Two concern the report's own bookkeeping:* the sentence that every number was checked
  (row 1) and a sum made in the report (row 13).

On row 1: the check was made on the earlier version. The numbers that came in with the rewrite
have named sources in the note; no check of the rewritten text is recorded.

Part B was fact-checked in its version of 10:26 with 608 lines
(`notes/09_report_part_B_factcheck.md`). It now has 763 lines. The Amendment 3 results and
their caveats were inserted afterwards; the numbers of the results table equal the output file
(section 2), but five sentences elsewhere were not updated (section 5, second table).

**Fix.** Apply the replacement texts of section 5: most are additions to part B, so that each
statement of the top-level report has a line in part A or B behind it. Then run the fact-check
of part B once more on the final text, and keep its scripts.

### Finding 7. Experiments 000 to 004 print their results, and six experiment folders have no README

**What.** `experiments/000_prototype_figure8`, `001_clock`, `002_routh_symbolic`,
`003_dev_labels`, `004_K_truncation` and `081_postfreeze_subset` have no README. Of the eight
scripts of experiments 000 to 004 only `proto.py` and `label_dev.py` store an output. The
numbers of the others exist in `LOGBOOK.md` alone. All four that were re-run today reproduce the logbook (section 6,
table 6.2). Part A names the gap in one place ("no stored output", section 2).

**Report statements that rest on print-only output:**

| Statement | Where | Rests on |
| --- | --- | --- |
| Routh's criterion follows exactly from the tidal table | `REPORT.md` section 3, third bullet; `REPORT_part_A.md` section 2 | `experiments/002_routh_symbolic/routh_from_tidal_table.py` |
| On the figure-eight the verdict is wrong up to K = 8 and right from K = 10; index errors at K = 16 and 24 | `REPORT_part_A.md` section 2, second row of the software-check table | `experiments/004_K_truncation/k_trunc_fig8.py` |
| The constant term of the figure-eight's tide has eigenvalues 0, 0, 1.2565 twice, 1.5020 twice | `REPORT_part_A.md` section 2, first row of the averaged-tide table | lines 100 to 101 of `experiments/000_prototype_figure8/proto.py`; the values are printed and are not in `proto_results.json` |
| Clock gain on the figure-eight; timing at 113 and 200 bits | `REPLICATION.md` section 4.2 | `experiments/001_clock/clock_proto.py`; `experiments/000_prototype_figure8/proto_mp.py` |

**Fix.** Run each script once with its output stored, for example
`.env/bin/python experiments/002_routh_symbolic/routh_from_tidal_table.py > results/002_routh_symbolic/stdout.txt`
(the same for `check_lib.py`, `proto_mp.py`, `clock_proto.py`, `k_trunc_fig8.py`), add the
eigenvalues of the constant term to `proto_results.json`, and give each of the six folders a
README of a few lines: purpose, command, run time, output.

### Finding 8. Things the record says were done that the folder does not hold

Fourteen items; table in section 6. No headline number of the reports depends on one of them
alone. The two that weaken the audit trail most:

- The two scripts with which the coordinator looked at the neighbour outputs before the frozen
  analysis ran were not kept (`notes/06_amendment_1_replication_plan.md`; `PROTOCOL.md`,
  Amendment 1). What they showed is known only from the coordinator's own account.
- The task texts given to the agents are not in the folder. `LOGBOOK.md` names seven workflow
  runs (`wf_f5361ba7-8c5`, `wf_f55f39b9-80f`, `wf_3db859eb-ba2`, `wf_7c65610f-dac`,
  `wf_ef384155-d16`, `wf_d6236953-a5c`, `wf_7b1b93a1-fd5`). Entry 9, disclosure 3, says two
  limits of the R2b run "are in the task given to the agent and not in the amendment text".

**Fix.** Export the task text of each workflow run into `notes/workflow_tasks/`. From now on,
keep every script that reads test outputs, however short.

### Finding 9. The environment has never been rebuilt from its lock files

**What.**

- `REPLICATION.md` section 1 says the folder records that the environment was built, "and not
  the command line", and offers a command "not taken from a file of the folder". No rebuild
  from `env/lock.yml` or `env/explicit-lock.txt` is recorded anywhere, and none was made here.
- `env/explicit-lock.txt` begins with the line
  `List of packages in environment: "/Users/bob/.../.env"` and has no `@EXPLICIT` line; its
  182 package lines are URLs without checksums. Whether `mamba create --file` accepts it was
  not tested.
- `env/lock.yml` ends with a `prefix:` line that holds this machine's absolute path (line 196).
- Both lock files are in the freeze manifest, so they cannot be cleaned without changing a
  frozen checksum.
- No Julia version and no version of the Julia packages behind PySR is recorded in `env/` or in
  the README of experiment 031, which says only that the first import "installs Julia". The
  symbolic-regression results of that experiment depend on them.
- pytest takes its settings from `../../pytest.ini`. A copy of the folder alone runs under
  pytest's defaults; that works (section 2).

**Fix.** Rebuild once on a clean account with
`mamba env create -p .env -f env/lock.yml` (the option `-p` overrides the `prefix:` line), run
the 295 tests, and record command, time and result in `REPLICATION.md` section 1. If the
explicit file is wanted, build an installable copy at install time with
`(echo @EXPLICIT; grep '^https' env/explicit-lock.txt) > explicit.txt` and leave the frozen
file as it is. Add the output of `julia --version` and the Julia
`Manifest.toml` that PySR resolved to `env/`. Add a four-line `pytest.ini` to the campaign
folder.

### Finding 10. Nothing fixes the state of the folder

**What.** The folder is not under version control (`REPORT.md` section 7 says it is untracked,
"checked with `git status`"; git was not consulted here). Five files changed during this
review, the two main reports among them (top of this note).
`results/090_replication/R2b/config_used.json` and `R4/config_used.json` record under
`code_changed_during_run` that three scripts changed after those run folders were started
(`analyse_amendment3.py`, `check_headline_amendment3.py`, `run_neighbours.py`); only the final
versions exist. `experiments/090_replication/analyse_amendment3.py` has the file time 12:15:19,
two minutes after part B received its results; the analysis was run again at 12:16 and the
numbers are unchanged (`results/090_replication/logs/analysis_amendment3.log`). The first
labeller, whose failure on 281 of 971 published orbits is a headline of the audit, exists only
through its outputs (section 6, row 4). `REPORT_part_B.md` section 8, item 10, already shows
that stated times of the amendment notes cannot be confirmed.

**Fix.** Commit the folder (after finding 1), or, if that must wait, write a checksum list of
every file outside `.env/` and `data/raw/` into the folder and its SHA-256 into the logbook:
`find . -type f -not -path './.env/*' -not -path './data/raw/*' -print0 | sort -z | xargs -0 shasum -a 256 > FOLDER_MANIFEST.sha256`.

### Finding 11. Seven processes of the stopped generation run are still alive

**What.** Six worker processes and their resource tracker, started at 07:59:29 on 25 December,
were still running at 12:17 with parent process 1 and no CPU use: process ids 90209 to 90215
(`ps`). The start time is that of the first post-freeze generation run, which used the six
workers of `workers.other` (`experiments/080_lockbox/postfreeze.py` line 370;
`results/080_lockbox/liliao_large__nonhier135445/config_used.json`). They were not stopped in
this review, because this review did not start them.

**Fix.** Check that they are idle and stop them: `kill 90209 90210 90211 90212 90213 90214 90215`.
Record in the logbook how the run was stopped.

### Finding 12. Stale or wrong statements in READMEs and notes

| Where | What it says | What holds | Fix |
| --- | --- | --- | --- |
| `experiments/080_lockbox/README.md` line 22 | "**Status: not frozen.**" | frozen by `LOGBOOK.md` entry 6 | "**Status: frozen on 24 December 2026 (`LOGBOOK.md` entry 6).**" The README is not in the freeze manifest, so it can be edited |
| same file, section 1 | "Workers: 6 for neighbour integrations" | 10 (`config_lockbox.json`; `PROTOCOL.md` Amendment 0) | "Workers: 10 for neighbour integrations and 6 for everything else" |
| same file, section 1, "Resuming" | start the same command again | true for stages A to G; for the post-freeze stage see finding 3, item 2 | add: "After Amendment 2 do not restart `run_all.sh`; see `REPLICATION.md` section 7" |
| `experiments/012_canonical/README.md` line 370 | `data/liliao_large/duplicate_check.json` | the file is in `data/liliao_large/sealed/` | correct the path |
| `experiments/060_twist_dev/README.md` line 61 | names an output `twist_extra.jsonl` | not in `results/060_twist_dev/`; the README adds "(none did)" and `summarise.py` accepts its absence (line 53) | none needed; listed because the file name does not resolve |
| `experiments/081_postfreeze_subset/run_subset.py` docstring | `run_subset.py N_FIRST [N_LAST]` | one argument is the end of the slice | `run_subset.py [N_LAST]` or `run_subset.py N_FIRST N_LAST` |
| `experiments/082_opening1_recompute/README.md` section 1 | H-boundary "post-freeze part pending" | the final verdict exists (`analysis/verdicts.json`); experiment 082 did not recompute it | add one line saying so |
| `experiments/084_opening1_diagnosis/README.md` section 2 | set `PY=.env/bin/python`, then `cd experiments/084_opening1_diagnosis` and run `$PY d00_build_table.py` | a relative `PY` does not resolve after the `cd`; the scripts take their paths from their own location (`diag_lib.py`), so they run from the campaign folder | give the commands as `.env/bin/python experiments/084_opening1_diagnosis/d00_build_table.py` |
| `experiments/090_replication/README.md` line 1 | title "(Amendment 1, plan)" | the file now also holds Amendment 3 (section 11) | "(Amendments 1 and 3)" |
| `data/liliao_planar/PROVENANCE.md` line 334 | `data/raw/liliao_planar/papers/psy057_supplement_files.layout.txt` | the file does not exist; the note describes a supplement still to be obtained | none; listed because the path does not resolve |
| `CHARTER.md`, folder map | lists `REPORT.md` only | the folder also holds `REPORT_part_A.md`, `REPORT_part_B.md`, `REPLICATION.md` | add them at the next change of the charter |

### Finding 13. Material outside the folder that the record cites

| Cited | Where | Exists | Used for |
| --- | --- | --- | --- |
| `reports/Three body regularity hypothesis.md` | `LOGBOOK.md` entry 0; `notes/04_red_team_design_review.md` | in the parent repository (`../../reports/`) | "154 of 154; 971 of 971", the starting point of the design |
| `research_notes/Three body figure eight tables/` | `LOGBOOK.md` entry 2 | in the parent repository | "14 terms for 1e-6" |
| `../../pytest.ini` | `REPLICATION.md` section 3 | in the parent repository | test settings |
| Julia and its packages | README of experiment 031 | outside the folder and outside `.env/` | experiment 031 |

**Fix.** Copy the first two into `notes/external/` with a line on where they come from.

### Finding 14. Hygiene

Details in section 8. In short: 12 stray `__pycache__` folders (1.5 MB); figures of six
experiments stored under `experiments/` and not under `results/`; one log kept twice;
1.32 GB of results of which about 0.7 GB can be regenerated from the folder.

## 4. README check, experiment by experiment

Method: every file name in backticks or in a code block of a README was resolved against the
experiment's folder, its results folder and the campaign folder. "Names found" counts names of
scripts and output files that exist; names with a placeholder (`<SET>`, `<subset>`) and bare
extensions were set aside. The counts come from a script of this review and are a guide, not a
census.

| Experiment | README | Names found | Commands that do not exist | Output files named and not found |
| --- | --- | --- | --- | --- |
| `000_prototype_figure8` | none | - | - | - |
| `001_clock` | none | - | - | - |
| `002_routh_symbolic` | none | - | - | - |
| `003_dev_labels` | none | - | - | - |
| `004_K_truncation` | none | - | - | - |
| `010_label_audit` | yes | 41 | none | none |
| `011_labeller_b` | yes | 56 | none | none |
| `012_canonical` | yes | 36 | none, but step 5 fails (finding 4) | `data/liliao_large/duplicate_check.json` (moved) |
| `020_hill_dev` | yes | 36 | none | none |
| `030_boundary_surrogate` | yes | 36 | none | none |
| `031_boundary_symbolic` | yes | 48 | none | none |
| `032_boundary_physics` | yes | 31 | none | none |
| `040_continuation` | yes | 32 | none | none |
| `050_o3_dev` | yes | 52 | none | none |
| `060_twist_dev` | yes | 39 | none | `twist_extra.jsonl` (written only if needed) |
| `061_twist_stab971` | yes | 5 | none | none |
| `070_regular_pilot` | yes | 44 | none | none |
| `071_regular_pilot_verify` | yes | 47 | none | none |
| `080_lockbox` | yes | 63 | none | none |
| `081_postfreeze_subset` | none | - | - | - |
| `082_opening1_recompute` | yes | 23 | none | none |
| `083_opening1_remeasure` | yes | 35 | none | none |
| `084_opening1_diagnosis` | yes | 50 | none; the `cd` form needs an absolute interpreter path (finding 12) | none |
| `090_replication` | yes (version of 12:22) | 77 | none | none |

So no README names a script that is missing, and two name an output that is not where they
say. The READMEs of experiments 031, 032, 040, 070, 080 and 090 also describe checks whose
outputs were not kept; those are in section 6.

## 5. Statements that cannot be followed from `REPORT.md` through parts A and B

Line numbers are those of the versions in the table at the top (`REPORT.md` with 151 lines,
`REPORT_part_B.md` with 763). "F" numbers are rows of `notes/10_report_top_factcheck.md`. Where
the last column proposes an addition to part A or B, the wording of `REPORT.md` can stay.

| # | `REPORT.md` | What it says | Where the trail ends | Fix (exact text) |
| --- | --- | --- | --- | --- |
| 1 | line 3 | "Every number was checked against the result files by a separate agent (`notes/10_report_top_factcheck.md`)." | The note checked the version of 12:15 with 143 lines. The present text has numbers that were not in it, for example 0.51 [0.32, 0.66] (line 44), 1,821 (line 59), 0.87 and 0.74 (line 84), 761 and 50 (line 90), "15" (line 96). Each comes from a replacement text of the note; no check of the rewritten report is recorded | Replace by: "The numbers of the previous version were checked against the result files by a separate agent, and that check's corrections are applied here (`notes/10_report_top_factcheck.md`)." |
| 2 | line 18 | Before the lock, "the acquisition step had read the family's count of stability flags and checked 50 of its orbits against their flags" | Not in part A or B. Sources: `data/liliao_large/PROVENANCE.md` (by way of F14) and `LOGBOOK.md` entry 3. No document says that the same holds for the subsets still sealed (finding 2) | Add to `REPORT_part_A.md` section 1, after the table of tiers: "The tiers were fixed after data acquisition. Before that, the acquisition scripts read the sources' stability fields for every subset, the later lock-box subsets included, and stored samples of them beside the scripts (`REPLICATION.md` section 2; `notes/11_completeness_review.md`, finding 2)." |
| 3 | line 39 | "where the bar needed 60" | Not in part A, part B or an output file. Computed in F29, and again here with `scipy.stats.beta.ppf(0.05, k, 65 - k)`: 59 of 64 gives 0.8427, 60 gives 0.8627 | Add to `REPORT_part_B.md` section 2, after the sentence on why the pass mark was missed: "The exact lower bound reaches 0.85 from 60 of 64 (59 gives 0.843, 60 gives 0.863; computed in `notes/10_report_top_factcheck.md`, row F29)." |
| 4 | line 61 | The calculation "reduces exactly to Routh's classical criterion" | `REPORT_part_A.md` section 2 cites a script and `LOGBOOK.md` entry 1; no output file exists (finding 7). Reproduced today (section 6.2) | Store the script's output and cite it in part A |
| 5 | line 63 | "ranged from below 0.00001 to about 0.01" | Part B gives no range. `results/080_lockbox/liliao_large__nonhier135445/analysis/orbit_table.csv`, column `rho50_primary`: 28 of 141 below the ladder, largest value 0.0107 (read here) | Add to `REPORT_part_B.md` section 3, paragraph "The measured radius": "Its values run from below 1e-5 (the 28 orbits below the ladder) to 0.0107 (`analysis/orbit_table.csv`, column `rho50_primary`)." |
| 6 | line 65 | "the size of the twist alone ranked the radius almost as well (0.84), the distance to resonance alone poorly (0.23)" | Not in part B. `results/084_opening1_diagnosis/q4_tables.md`, lines 17 and 18: 0.836 [0.761, 0.887] and 0.225 [0.055, 0.388] (F61) | Add to `REPORT_part_B.md` section 3, exploratory part, after the partial correlations: "Two ingredients of S2 taken alone (same file): the largest twist entry ranks rho_50 at 0.836 [0.761, 0.887], the distance to the nearest resonance of order at most 4 at 0.225 [0.055, 0.388]." |
| 7 | line 78 | "the derivatives of its return map up to third order" | Not in part A or B. `experiments/060_twist_dev/README.md`, lines 14 and 97, speaks of the order-3 Taylor expansion of the flow | Add to `REPORT_part_B.md` section 3, after the list of inputs: "All of them come from the Taylor expansion of the return map to order 3 (`experiments/060_twist_dev/README.md`, 'Method')." |
| 8 | line 84 | "Two other conversions that were tried give medians of 0.87 and 0.74." | Not in part B, whose table gives 1.26, 1.31, 1.37 and 1.46. `results/084_opening1_diagnosis/q3_tables.md`, lines 73 and 74 (F71) | Add to `REPORT_part_B.md` section 3, under the table of absolute agreement: "With the amplitude factor of the mode that gives S2, or with its median over the draw in place of its mean, the median ratio is 0.87 or 0.74 (same file)." |
| 9 | line 96 | "of the other 26, the measured radius was at or below the test distance for 15" | Not in part B and in no output file. F76 recomputed it from `results/084_opening1_diagnosis/q1_linearly_stable_orbits.csv`; the script was not kept | Store the recomputation as a script with its output, or drop the clause after "37 of them failed only through the flawed condition" |
| 10 | line 97 | "-0.49 on a set that was otherwise uninformative" | Part B section 7 gives only the difference for that set (0.852). `results/090_replication/analysis/tables.md`, line 191: -0.491 [-0.677, -0.271] | Add to `REPORT_part_B.md` section 7, paragraph on R3: "The margin's own rank correlation there is -0.491 [-0.677, -0.271]." |
| 11 | line 98 | "the verdict needs a fixed share, about a fifth to a half, of the harmonics that the orbit's own motion contains" | `REPORT_part_A.md` section 3 gives another measure (the ratio of K_min to K_90, 1.5 to 2.0). The share is in `experiments/020_hill_dev/README.md`, line 253: 0.35 to 0.47 in one family and 0.15 to 0.34 in the other (F78) | Add to `REPORT_part_A.md` section 3, "Further facts": "As a fraction of the number of harmonics that hold the tidal table to 1e-6, K_min has quantiles 0.35, 0.41, 0.47 in `roadmap_case2` and 0.15, 0.21, 0.34 in `roadmap_case1` (`experiments/020_hill_dev/README.md` section 5.3)." The README does not say which quantiles; ask its author or read `results/020_hill_dev/tables.md` before using the sentence |
| 12 | line 105 | "Re-measuring 24 orbits with different random neighbours changed no outcome. Running 13 orbits four times longer changed no outcome." | `REPORT_part_B.md` line 485 says experiment 083 was "in progress at the time of writing". Source: `results/083_opening1_remeasure/part1_summary.json` (key `Y.primary.Y_differs`: 0 of 24) and `part2_summary.json` (key `totals.primary.Y_changed_2000_to_8000`: empty; 13 orbits) | Replace line 485 of part B (next table) |
| 13 | line 118 | "a second independently written program on 2,417 orbits" | A sum made in `REPORT.md`: 2,000 (`REPORT_part_A.md` section 4) and 417 (`REPORT_part_B.md` section 6). It leaves out the 21 benchmarks and the 1,283 Sofia records of part A | "a second independently written program on 2,417 orbits (2,000 of the development family and the 417 sampled ones of the sealed family)" |
| 14 | line 135 | "The campaign folder is untracked in the worktree (checked with `git status` on 25 December 2026)." | No file records the check. It also leaves out what a commit would carry (finding 1) | Add: "The parent repository ignores `results/`, `data/` and `env/`; they must be re-included before the commit (`notes/11_completeness_review.md`, finding 1)." |
| 15 | line 148 | "How to reproduce everything: `REPLICATION.md`" | `REPLICATION.md` covers the development phase only (its lines 3 to 5 and 433 to 434) | Until the text of section 9 is appended: "How to reproduce the development phase" |

**Sentences of `REPORT_part_B.md` that are stale since the Amendment 3 results were inserted.**

| Line | What it says | What the files show | Replacement text |
| --- | --- | --- | --- |
| 485 | "**Re-measurement (experiment 083):** in progress at the time of writing." | finished; README of experiment 083, section 0; the two summary files of row 12 above (under the primary label 0 of 24 and 0 of 13; with the departure bound off, key `Y.departure_off.Y_differs`: 1 of 24) | "**Re-measurement (experiment 083).** 24 orbits were measured again with 48 new neighbours per distance from other seeds: Y differs for 0 of 24 under the primary label (1 of 24 with the departure bound off). The pipeline's own 64 neighbours of 13 orbits were run to 8,000 periods: no neighbour changes its primary label after 2,000 periods, and Y changes for 0 of 13 (`results/083_opening1_remeasure/part1_summary.json`, `part2_summary.json`)." |
| 501 | "An extended plan is running." | its results are at the end of the same section | "An extended plan (Amendment 3) was then run; its results are at the end of this section." |
| 538 | "**Amendment 3: extended replication (planned; ...)**" | run and analysed | "**Amendment 3: extended replication (`notes/08_amendment_3_replication_extension.md`).**" |
| 697 to 700 | "If the budget binds, R2b is the short-period part of the planned set; the number of orbits run should be stated with the results. *Effect:* none visible on the sets already reported; possible on R2b." | `results/090_replication/R2b/budget.json`: `stopped_by_budget` false, 101 orbits in the list, 18.30 CPU hours spent; `results/090_replication/logs/prepare_R2b.log`: 0 records excluded by the closure rule | "The budget did not bind: all 101 orbits were measured in 18.30 of 60 CPU hours, and the closure rule excluded no record (`results/090_replication/R2b/budget.json`; `results/090_replication/logs/prepare_R2b.log`). *Effect:* none." |
| 721 | "One result of four was positive, and its replication is not complete." | section 7 of the same file | "One result of four was positive. It was replicated for S2 under the rule of Amendment 3 and not under the rule of Amendment 1 (section 7)." |

## 6. What the record says was done and the folder does not hold

**6.1 Scripts, outputs and texts that were not kept.**

| # | What | Said in | State in the folder | Report numbers that depend on it |
| --- | --- | --- | --- | --- |
| 1 | Two short scripts with which the coordinator read the neighbour outputs before the frozen analysis | `notes/06_amendment_1_replication_plan.md`; `PROTOCOL.md` Amendment 1; `REPORT_part_B.md` section 8, item 2 | not kept; output "in the session log" | none: the frozen tables hold the same counts |
| 2 | Outputs of `clock_proto.py`, `routh_from_tidal_table.py`, `k_trunc_fig8.py`, `check_lib.py`, `proto_mp.py` | `LOGBOOK.md` entries 1 and 2 | scripts kept, output printed only | finding 7 |
| 3 | Eigenvalues of the constant term of the figure-eight's tide | `LOGBOOK.md` entry 1 | printed by `proto.py`, not stored | `REPORT_part_A.md` section 2, one row |
| 4 | The coordinator's first labeller | `LOGBOOK.md` entries 3 and 5 | code not kept (`src/rfi/labels.py` was rewritten and there is no history); its outputs are in `results/labels_rung0/_first_version/` and `results/010_label_audit/runs/_two_run/` | "281 of 971" (`REPORT.md` section 5; `REPORT_part_A.md` section 4) is in `results/010_label_audit/tables.md`, so the number is covered; the rule that produced it cannot be re-run |
| 5 | The label run before the rotation fix ("113 disagreed") | `LOGBOOK.md` entry 3 | no output | none |
| 6 | "A short calculation" that the first form of the H-regular bar could not be met | `LOGBOOK.md` entry 6 | no script; the argument is prose in `PROTOCOL.md` section 7 | none (design reason) |
| 7 | The stop of the first post-freeze generation run | `LOGBOOK.md` entry 7; `notes/07_amendment_2_postfreeze_subset.md` | no log line; 42 finished targets in `postfreeze/generated.jsonl`; seven processes still alive (finding 11) | the counts 38 and 42 (`REPORT_part_B.md` section 4, "Limits") |
| 8 | Command lines of the two analysis runs and of `run_subset.py` | `LOGBOOK.md` entries 7 and 8 | not recorded (finding 3) | none; the outputs exist |
| 9 | Test of the "undecided" stratum on development orbits | `experiments/080_lockbox/README.md` section 12 | "nothing of that test is kept" | none |
| 10 | Exploratory checks: 12 orbits and 234 mass pairs (experiment 031), two orbits (032), one orbit by hand (070), an exhausted list (090); the partial output of `a_refine.py all` (040) | the READMEs | not kept | `REPORT_part_A.md` section 10, row "hierarchical" of the disagreements table |
| 11 | The short scripts of the three fact-checks | `notes/05_report_part_A_factcheck.md`, `notes/09_report_part_B_factcheck.md`, `notes/10_report_top_factcheck.md` | not kept | the fact-check verdicts |
| 12 | Task texts of seven workflow runs | `LOGBOOK.md` entries 3 to 10 | not in the folder | `REPORT_part_B.md` section 8, item 10 (the two limits are also in `config_amendment3.json`) |
| 13 | The earlier page and the figure-eight tables | `LOGBOOK.md` entries 0 and 2 | parent repository only (finding 13) | none in the reports |
| 14 | The amendment notes as first written, before the time stamps were corrected | `LOGBOOK.md` entry 9, disclosure 1 | originals not kept; the logbook says restoring the time line reproduces the recorded checksums; not tested here | `REPORT_part_B.md` section 8, item 10 |

**6.2 The print-only scripts, re-run today.**

| Script | `LOGBOOK.md` says | Output today |
| --- | --- | --- |
| `experiments/002_routh_symbolic/routh_from_tidal_table.py` | the polynomial factors as s^2 (s^2 + w^2)^3 (s^4 + w^2 s^2 + (beta/4) w^4); the averaged entry has eigenvalues w^2 / 2 and 0 | `s**2*(m1 + m2 + m3 + s**2)**3*(27*m1*m2 + 27*m1*m3 + 4*m1*s**2 + 27*m2*m3 + 4*m2*s**2 + 4*m3*s**2 + 4*s**4)/4`; remainder on division by the quartic 0; eigenvalues over w^2: 1/2 and 0. The same statement with w^2 = m1 + m2 + m3 |
| `experiments/000_prototype_figure8/check_lib.py` | angles 0.0084227247 and 0.2980925290 turns; the two routes differ by 6e-13 at 40 harmonics; Lagrange orbits change verdict between beta = 0.77 and 1.12 | angles 0.008422724708 and 0.298092529005; error 4.7e-13 at 40 harmonics; linearly stable at beta = 0.7686, linearly unstable at 1.1237, by both routes |
| `experiments/001_clock/clock_proto.py` | index error at 20 harmonics: 1e-5 in plain time, 2e-7 with exponent 1 or 1.5, 1e-7 with 2 | 1.2e-5; 2.1e-7; 2.4e-7; 9.7e-8 |
| `experiments/004_K_truncation/k_trunc_fig8.py` | wrong for K = 0 to 8; from K = 10 right, with errors 5e-1, 3e-1, 9e-3, 4e-4, 8e-6 at K = 10, 12, 16, 20, 24 in plain time and 2e-1, 7e-2, 6e-4, 9e-6, 4e-8 with the clock; "seconds on a free machine" | the same verdicts; 5.0e-1, 2.7e-1, 9.2e-3, 4.0e-4, 7.7e-6 and 1.7e-1, 7.1e-2, 5.9e-4, 9.4e-6, 4.1e-8; 54 s at load average about 5 |

The one difference is the 4.7e-13 against the logbook's 6e-13; the library changed after the
logbook entry.

## 7. Data

**7.1 Can the raw catalogues be fetched again?** Yes for all three downloaded sources; the
fourth is generated.

| Source | Fetch script | Manifest | Present today | Weak point |
| --- | --- | --- | --- | --- |
| `benchmarks` | none needed: `data/benchmarks/generators.py` builds the 21 orbits | `data/benchmarks/MANIFEST.json` (generated files, literature read) | yes | - |
| `hristov` | `data/hristov/download.sh`, `extract_pdf_text.sh`, `build_manifest.py` | `data/hristov/MANIFEST.json`, 1,695 files | 1,695 of 1,695 equal | the site is live and not pinned; `build_manifest.py` rewrites the manifest, so the reference checksums are lost unless a copy is kept (`REPLICATION.md` section 2 says so) |
| `liliao_large` | `data/liliao_large/fetch.py` (commit-pinned; `--verify` without network) | `data/liliao_large/MANIFEST.json`, 23 files | 23 of 23 equal | - |
| `liliao_planar` | `data/liliao_planar/fetch.sh` (same pinned commit) | `data/liliao_planar/MANIFEST.json`, 14 files | 14 of 14 equal | the script rebuilds the manifest, as above |

No fetch was made in this review. Each source has a `PROVENANCE.md`. The derived index
(`data/derived/orbit_index.parquet`, 31.8 MB, and the same table as `orbit_index.csv.gz`,
24.3 MB) is rebuilt by experiment 012.

**7.2 What is ignored by git.** By the campaign folder's own `.gitignore`: `.env/` (1.2 GB),
`data/raw/` (210 MB, 1,744 files), `__pycache__/`, `*.pyc`, `.pytest_cache/`. By the parent
repository's `.gitignore`, in addition: all of `env/`, `data/` and `results/`, and every
`*.parquet` (finding 1).

**7.3 Sealed stability data outside the loader.** Finding 2.

## 8. Hygiene

**8.1 `__pycache__` folders outside `.env/`** (12 folders, 1,508 KB, all ignored by git; none
was written by this review):

| Folder | Files | KB |
| --- | --- | --- |
| `tests/__pycache__` | 7 | 556 |
| `src/rfi/__pycache__` | 11 | 472 |
| `experiments/060_twist_dev/__pycache__` | 8 | 116 |
| `src/rfi_b/__pycache__` | 6 | 88 |
| `data/benchmarks/__pycache__` | 2 | 68 |
| `experiments/011_labeller_b/__pycache__` | 2 | 56 |
| `experiments/010_label_audit/__pycache__` | 2 | 48 |
| `data/hristov/__pycache__` | 1 | 44 |
| `data/liliao_planar/__pycache__` | 1 | 24 |
| `data/liliao_large/__pycache__` | 1 | 20 |
| `experiments/001_clock/__pycache__` | 1 | 12 |
| `experiments/040_continuation/__pycache__` | 1 | 4 |

*Fix:* `find . -name __pycache__ -not -path './.env/*' -prune -exec rm -rf {} +`. No `.DS_Store`,
`.pytest_cache` or editor backup file is in the folder. A `.pytest_cache` of 24 December lies
in the parent repository's root, written by test runs without `-p no:cacheprovider`.

**8.2 The string `/private/tmp/`.** No hit in any file of the folder, `.env/` and `data/raw/`
included. A wider search (`/tmp/`, `scratchpad`, `TMPDIR`, `tempfile`, `/var/folders`) also
finds nothing outside `.env/`. The folder depends on no file of a temporary directory. What
did stay outside the folder is listed in section 6.

**8.3 The string `/Users/`.** 79 files outside `.env/`: 76 under `results/` and 3 under `env/`.
None is in `src/`, `experiments/`, `tests/`, `notes/`, `data/` (outside `data/raw/`) or a
top-level document.

| Kind | Files | Where | Breaks on another machine? |
| --- | --- | --- | --- |
| Console logs | 44 | `results/*/` (25 named `log_*.txt`, 17 `*.log`, 2 `*stdout.txt`); 26 of the 79 files are in `results/071_regular_pilot_verify/portability/` | no: records |
| `config_used.json` | 13 | run folders of experiments 070, 071, 080, 090 (key `config_file`) | no: the scripts write the path and compare the SHA-256 beside it; no script was found that reads the path back |
| `summary.json`, `summary_*.json` | 14 | analysis folders of the same experiments (keys `analysis_config_file`, `dir`) | no: records |
| `MANIFEST.json`, `set.json`, `check.json`, `tables.md` | 5 | post-freeze folders of experiment 080 and its smoke test; smoke folders of experiment 090 | no: records |
| `env/lock.yml` (line 196), `env/explicit-lock.txt` (line 1), `env/create.log` (24 lines) | 3 | `env/` | yes for a naive install: finding 9 |

`.env/` itself is a conda environment built at an absolute prefix and must be rebuilt on
another machine, not copied.

**8.4 Size of `results/`: 1.32 GB in 899 files** (`du`). Six files exceed 50 MB; two exceed
100 MB.

| Part | Size | Largest files | Can it be regenerated from the folder? |
| --- | --- | --- | --- |
| `results/012_canonical/fp/` | 349 MB | `liliao_large__nonhier135445.jsonl` 215.3 MB; `..roadmap_case2.jsonl` 58.8; `..roadmap_case1.jsonl` 48.7; `..spatial10059.jsonl` 16.2 | yes: steps 1 and 3 of experiment 012, 31 and 27 minutes on a loaded machine (`REPLICATION.md` section 4.3). They read identity fields of every tier and no stability field |
| `results/080_lockbox/` | 300 MB | `neighbours.jsonl` 131.2 MB; `labels.jsonl` 82.0; `recheck_tol.jsonl` 32.8; `hboundary_predictions.npz` 12.0 | **keep.** It is the record of the one opening; regenerating needs the unsealing variable and 8.5 hours. The `.jsonl` files are text and would compress well |
| `results/032_boundary_physics/` | 175 MB | `orbit_table__roadmap_case2.jsonl` 54.0 and `.csv` 29.8; `merged__roadmap_case2.csv` 47.9; `fold__roadmap_case2.jsonl` 26.6 and `.csv` 10.1 | yes, in under 10 minutes (`REPLICATION.md` section 4.3); the `.csv` files repeat the `.jsonl` files |
| `results/labels_rung0/` | 139 MB | `liliao_large__roadmap_case2.jsonl` 96.7 MB; `_first_version/` 26.4 MB | the first only in content, and **must not be regenerated** before experiment 090 (finding 5); `_first_version/` cannot be regenerated (section 6, row 4) |
| `results/070_regular_pilot/` | 61 MB | two `labels.jsonl`, two `neighbours.jsonl` | yes, 73 minutes |
| `results/090_replication/` | 57 MB | `R2b/neighbours.jsonl` 16.4 MB | yes, about 25.5 CPU hours of neighbour runs in all (README sections 7 and 11.9) |
| `results/080_lockbox_smoke/` | 48 MB | `labels.jsonl` 21.7 MB | yes, 43 minutes |
| `results/020_hill_dev/` | 41 MB | `study__case2.jsonl` 23.3 MB | yes, about 1.5 hours for the main study |
| `results/084_opening1_diagnosis/` | 20 MB | `neighbours_compact.npz` 7.2 MB; `orbits.json` 6.8 MB | yes, 4 seconds: both are compact copies of the stage files (README, section 2, step 1) |
| the other 12 folders | about 160 MB | - | yes |

About 0.7 GB (rows 1, 3, 5, 7, 8 and 9) can be regenerated without the unsealing variable. `results/080_lockbox/opening1_console.log` equals
`results/080_lockbox/liliao_large__nonhier135445/logs/run_all.log` plus one first line
(`diff`).

**8.5 Outputs stored under `experiments/`.** Figures: `experiments/020_hill_dev/` (2 PNG),
`030_boundary_surrogate/` (9), `031_boundary_symbolic/figures/` (6), `032_boundary_physics/` (4),
`070_regular_pilot/figures/` (6), `084_opening1_diagnosis/figures/` (6).
`experiments/000_prototype_figure8/proto_results.json` is an output too. Finding 1's ignore
rules would, by accident, keep these and drop every table. Four files are empty:
`env/lock.err` and three stage files of smoke and portability runs
(`results/080_lockbox_smoke/liliao_large__roadmap_case2/ladder.jsonl`,
`results/071_regular_pilot_verify/portability/equal695/conversion.jsonl` and `modewise.jsonl`).

## 9. Text ready to append to `REPLICATION.md`

The block below is written in the conventions of `REPLICATION.md` and can be appended as it
is. Three sentences of the existing text should change with it:

- lines 3 to 5: replace "It does not describe any result of the sealed-data run." by "Sections
  1 to 6 cover the development phase; section 7 covers the sealed-data run and the replication."
- lines 114 to 115: replace "With a copy of the campaign folder alone the tests run under
  pytest's defaults; this was not tried." by "With a copy of the campaign folder alone the tests
  run under pytest's defaults: 295 passed in 74 s (`notes/11_completeness_review.md`,
  section 2)."
- lines 433 to 434: replace the item "Not covered here." by "The sealed run is described in
  section 7."

Two statements of the block were read in the code and not executed; they are marked.

````markdown
## 7. Sealed-data run and replication (added 25 December 2026)

Sections 1 to 6 were written before the sealed run. This section lists, in order, what was run
on the sealed family and after it (`REPORT_part_B.md`): commands, run times and the files to
compare. Sources: the READMEs of experiments 080 to 090, the logs under `results/`, and
`LOGBOOK.md` entries 6 to 10. Where the folder records no command or no run time, this section
says so. Conventions as in section 4: commands are run from the campaign folder, and `E=`
abbreviates the experiment's folder. "Run folder" means
`results/080_lockbox/liliao_large__nonhier135445`.

### 7.1 Before you start

| Point | What to know | Source |
| --- | --- | --- |
| Which steps need the unsealing variable | only the pipeline of experiment 080 on the sealed family and the script of experiment 081. Experiments 082, 083 and 084 read the stored stage files of the run folder and load no catalogue. Experiment 090 loads validation-tier and development-tier subsets only | docstrings and READMEs of those experiments |
| A second run of opening 1 | it reads sealed data again. It needs the owner's decision and its own row in `results/registry.csv` (section 6) | `PROTOCOL.md` section 8 |
| The freeze check now refuses | `PROTOCOL.md` carries the amendments and no longer equals its line of `experiments/080_lockbox/FREEZE_MANIFEST.txt`; `verify_freeze.py` stops a run on a sealed family when a frozen file differs (read in the code; not executed). Work in a copy of the folder in which `PROTOCOL.md` is replaced by `results/080_lockbox/PROTOCOL_as_frozen_v1.0.md` (SHA-256 `ee879276...e120`). The other 35 frozen files verify with `shasum -a 256 -c experiments/080_lockbox/FREEZE_MANIFEST.txt` | `LOGBOOK.md` entry 8; `experiments/080_lockbox/verify_freeze.py` |
| Do not restart `run_all.sh` to resume | the post-freeze stage "generate" is not marked as done; a restart would continue over the rest of the 4,226 lattice targets, about 100 CPU hours (read in the code; not executed) | `experiments/080_lockbox/postfreeze.py`; `notes/07_amendment_2_postfreeze_subset.md` |
| Stored inputs that must not be regenerated before experiment 090 | `results/061_twist_stab971/stab971.jsonl`, `results/labels_rung0/liliao_large__roadmap_case2.jsonl` and `data/derived/orbit_index.parquet` are checked by SHA-256; the first two carry timing fields, so a regenerated copy is refused | `experiments/090_replication/config_amendment3.json`; `prepare_sets.py` |
| Single neighbours | reproducible only from the stored reference states (`prep.jsonl`), as in section 5 | `PROTOCOL.md` section 7 |
| Machine | as in section 1; other jobs ran throughout (load averages 2.6 to 16 at the starts of the stages of opening 1) | `stages.jsonl` of the run folder |

### 7.2 Opening 1 as it ran (experiments 080 and 081)

| # | Step | Command | Workers | Wall time | Output (in the run folder) | Source |
| --- | --- | --- | --- | --- | --- | --- |
| 1 | Freeze check, stages A to G, flags | `RFI_UNSEAL_LOCKBOX=<token> bash experiments/080_lockbox/run_all.sh liliao_large nonhier135445 results/080_lockbox/liliao_large__nonhier135445` | 10 for neighbour runs, 6 otherwise | 8.5 hours: 24 December 23:27:42 to 25 December 07:59:28 | the stage files of the table below; `logs/run_all.log` | `LOGBOOK.md` entries 6 and 7; `config_used.json`; `stages.jsonl` |
| 2 | Post-freeze targets and generation (step 2 of the same command) | the same process | 6 | stopped by the coordinator after 42 targets; the stop is not logged | `postfreeze/targets.json` (4,226 targets); the first 42 lines of `postfreeze/generated.jsonl` | `notes/07_amendment_2_postfreeze_subset.md`; `REPORT_part_B.md` section 4 |
| 3 | Frozen analysis, first pass | not recorded. Step 3 of `run_all.sh` with another output folder: `.env/bin/python experiments/080_lockbox/analyse_lockbox.py --config experiments/080_lockbox/config_lockbox.json --run results/080_lockbox/liliao_large__nonhier135445 --out results/080_lockbox/liliao_large__nonhier135445/analysis_before_postfreeze` | 1 | not recorded; files of 08:31 | `analysis_before_postfreeze/` | `LOGBOOK.md` entry 7 |
| 4 | Seeded subset of the lattice (Amendment 2) | `RFI_UNSEAL_LOCKBOX=<token> .env/bin/python experiments/081_postfreeze_subset/run_subset.py` (the slice 0 to 500 is the default; the command line that was used is not recorded) | 10 | 3,161 s: 496 targets run, 42 skipped as already done | appended to `postfreeze/generated.jsonl`; `results/081_postfreeze_subset/subset_0_500.json` | `results/080_lockbox/postfreeze_subset_console.log` |
| 5 | Post-freeze scoring | `RFI_UNSEAL_LOCKBOX=<token> .env/bin/python experiments/080_lockbox/postfreeze.py --source liliao_large --subset nonhier135445 --config experiments/080_lockbox/config_lockbox.json --run results/080_lockbox/liliao_large__nonhier135445 --out results/080_lockbox/liliao_large__nonhier135445/postfreeze --stages score` | 1 | not recorded; written 09:28:45 UTC | `postfreeze/orbits.jsonl`, `postfreeze_scores.json`, `postfreeze_predictions.npz`, `MANIFEST.json` | `postfreeze/MANIFEST.json`, keys `command` and `written_utc` |
| 6 | Frozen analysis, final | step 3 of `run_all.sh` as written (`--out results/080_lockbox/liliao_large__nonhier135445/analysis`) | 1 | not recorded for the run of 09:33; 274 s when repeated into another folder on 25 December | `analysis/verdicts.json`, `tables.md`, `summary.json`, `orbit_table.csv` | `LOGBOOK.md` entry 8; `notes/11_completeness_review.md` section 2 |

The token and the full command of step 1 are in `LOGBOOK.md` entry 6. Steps 3 and 6 read stage
files only and need no variable. **The cheapest check of the verdict table is therefore step 6
alone, with `--out` pointing at a new folder:** it must reproduce `analysis/orbit_table.csv`
byte for byte, and the other three files up to one warning that `PROTOCOL.md` differs from the
freeze manifest (done on 25 December; `notes/11_completeness_review.md` section 2).
Experiments 082, 083 and 084 read the folder of step 3, so a re-run must produce it. The two `tables.md` differ only in the post-freeze rows
(`REPORT_part_B.md` section 8, item 8), and the two `orbit_table.csv` are byte-identical
(`experiments/083_opening1_remeasure/README.md` section 7).

The 538 post-freeze targets are the 42 of step 2 and the 500 of step 4, 4 of which are in both
(`postfreeze/MANIFEST.json`, key `targets`). No script selects the 42 early targets: they are
the first of the lattice in file order, produced by the interrupted run. A re-run from an empty
`generated.jsonl` that uses step 4 alone gets 500 targets.

Stages of step 1 (`stages.jsonl` of the run folder; CPU seconds per stage are in
`REPORT_part_B.md` section 1):

| Stage | Jobs | Wall seconds | Writes |
| --- | --- | --- | --- |
| labels | 135,445 | 1,753 | `labels.jsonl`, `labels_summary.json` |
| sample (with the ladder for 32 undecided orbits) | 417 orbits | 15 | `sample.json`, `ladder.jsonl` |
| labeller B | 417 | 40 | `labeller_b.jsonl` |
| prep | 417 | 108 | `prep.jsonl` |
| neighbours | 133,440 | 19,354 | `neighbours.jsonl` |
| re-checks | 33,360 at the looser tolerance, 144 for 500 periods | 6,229 | `recheck_tol.jsonl`, `recheck_mp.jsonl` |
| conversion | 141 | 118 | `conversion.jsonl` |
| mode-wise | 5,184 | 2,357 | `modewise.jsonl` |
| C1-K | 417 | 11 | `hcompress.jsonl` |
| P1 and baselines | one process | 721 | `hboundary.json`, `hboundary_predictions.npz` |
| flags | one read | under 1 | `flags.json` |

Compare:

| Quantity | Value | File |
| --- | --- | --- |
| Labels of the family | 13,315 linearly stable, 121,213 linearly unstable, 917 undecided | `labels_summary.json` of the run folder |
| Post-freeze targets | 139 generated, 335 not reached, 64 seed refinements failed; 135 linearly unstable and 4 linearly stable | `postfreeze/MANIFEST.json`, keys `status_counts`, `verdict_counts` |
| The four verdicts | H-regular not met, H-graded met, H-boundary uninformative, H-compress not met | `analysis/verdicts.json`; `LOGBOOK.md` entry 8 |
| Files with timing fields | `labels.jsonl`, `prep.jsonl`, the neighbour files and `generated.jsonl` differ between runs in those fields | `experiments/080_lockbox/README.md` section 12 |

### 7.3 Checks of opening 1 (experiments 082, 083, 084)

None of the three loads a catalogue or needs the variable. Each sets
`PYTHONDONTWRITEBYTECODE` itself or asks for it.

**082_opening1_recompute** (`experiments/082_opening1_recompute/README.md` section 3).
`bash experiments/082_opening1_recompute/run_all.sh`: six scripts in order, one process,
84 s wall in all (`recompute.py` 35 s, `recompute_extras.py` 25 s, `check_sample_draw.py` 4 s,
`checks_exploratory.py` 10 s, `compare.py` 1 s). Compare
`results/082_opening1_recompute/comparison.md`: 220 quantities, 210 equal, 4 equal within the
noise of the resampling, 6 without a counterpart, none different. It compares with
`analysis_before_postfreeze/` and does not cover the post-freeze part.

**083_opening1_remeasure** (`experiments/083_opening1_remeasure/README.md` section 1; seeds:
selection 83083083, new neighbours 83000001).

| Step | Command | Workers | Wall time |
| --- | --- | --- | --- |
| Selection; check of 4 stored neighbours | `E=/select_orbits.py`; `E=/run_remeasure.py --check` | 1 | not recorded |
| Part 2: 832 runs of 8,000 periods | `nice -n 10 .env/bin/python experiments/083_opening1_remeasure/run_remeasure.py --part 2 --workers 3` | 3 | 4,711 s (3.69 CPU hours) |
| Linear predictions | `nice -n 10 .env/bin/python experiments/083_opening1_remeasure/departure_linear.py --workers 1`; the same with `departure_linear_part2.py` | 1 | 1,788 s; 294 s |
| Part 1: 4,608 runs of 2,000 periods | `nice -n 10 .env/bin/python experiments/083_opening1_remeasure/run_remeasure.py --part 1 --workers 4` | 1, then 4 | about 42 minutes, then 2,827 s (3.76 CPU hours) |
| Tables | `E=/analyse_part1.py`; `E=/analyse_part2.py`; `E=/analyse_part3.py` | 1 | under 1 minute each |

Compare `results/083_opening1_remeasure/part1_summary.json` (key `Y.primary.Y_differs`: 0 of
24 orbits) and `part2_summary.json` (key `totals.primary.Y_changed_2000_to_8000`: empty;
13 orbits). Part 3 is exploratory.

**084_opening1_diagnosis** (`experiments/084_opening1_diagnosis/README.md` section 2;
exploratory and post hoc; seed 20261226). The README gives the commands after a `cd` into the
folder; the scripts take their paths from their own location, so the form below works from the
campaign folder. In this order:

| Step | Command | Workers | Wall time | Writes (in `results/084_opening1_diagnosis/`) |
| --- | --- | --- | --- | --- |
| 1 | `E=/d00_build_table.py` | 1 | 4 s | `orbits.json`, `neighbours_compact.npz`, `d00_check.json` |
| 2 | `E=/d01_linear_departure.py` | 2 | 112 s | `linear_departure.json` |
| 3 | `E=/d03_unstable_regular.py` | 1 | 6 s (16 s at first) | `family_labels.npz`, `q2_summary.json`, `q2_tables.md` |
| 4 | `E=/d02_regular_failures.py` | 1 | 14 s | `q1_summary.json`, `q1_tables.md`, `q1_linearly_stable_orbits.csv` |
| 5 | `E=/d04_second_solution.py` | 2 | 299 s | `q2_second_solution.json`, `q2_second_solution.md` |
| 6 | `E=/d05_calibration.py` | 1 | 3 s | `q3_summary.json`, `q3_tables.md` |
| 7 | `E=/d06_graded_scores.py` | 1 | 42 s | `q4_summary.json`, `q4_tables.md` |
| 8 | `E=/d07a_hcompress_larger_K.py` | 1 | 402 s | `hcompress_larger_K.jsonl` |
| 9 | `E=/d07_tables_audit.py` | 1 | 28 s | `q5_summary.json`, `q5_tables.md` |
| 10 | `E=/d08_figures.py` | 1 | 6 s | `experiments/084_opening1_diagnosis/figures/` (six PNG) |

Compare `d00_check.json`: the 2 x 2 tables of step 1 equal those of the frozen analysis.

### 7.4 Replication of the graded result (experiment 090)

No variable is needed. The use of `hristov/stab971` is a validation-tier use; its two rows are
in `results/registry.csv`, and `prepare_sets.py` refuses without them. A replication logs its
own rows.

**Amendment 1: sets R3 and R2** (`experiments/090_replication/README.md` sections 3 and 7;
4 workers at niceness 10; seed 20261225 for the draw of R3).

| Step | Command | Wall time |
| --- | --- | --- |
| R3 | `nice -n 10 .env/bin/python experiments/090_replication/prepare_sets.py R3`; then `run_neighbours.py R3` in the same form | 15 s; 3,103 s (3.26 CPU hours) |
| R2 | the same two scripts with `R2` | 1 s; 1,592 s (1.66 CPU hours) |
| Analysis | `nice -n 10 .env/bin/python experiments/090_replication/analyse_replication.py` | 23 s |
| Checks | `E=/check_headline_numbers.py`; `E=/check_analysis_against_080_smoke.py` | 1 s; 7 s |

Compare `results/090_replication/analysis/tables.md`: R2 met with S4 minus S0 = 0.466
[0.109, 0.771]; R3 uninformative (33 of 48 above the ladder). R1 was not run.

**Amendment 3: sets R4 and R2b** (same README, sections 11.4 and 11.9; 8 workers at niceness 5;
`config_amendment3.json` is the default configuration of these sets; seed 20261226 for the
draw of R4).

| Step | Command | Wall time |
| --- | --- | --- |
| R4 | `nice -n 5 .env/bin/python experiments/090_replication/prepare_sets.py R4`; then `run_neighbours.py R4` in the same form | 13 s; 43 s for a first start with `--first 2`, then 992 s (2.24 CPU hours) |
| R2b | the same two scripts with `R2b` | 2 s; 8,411 s (18.30 CPU hours; the budget of 60 was not reached) |
| Analysis | `nice -n 5 .env/bin/python experiments/090_replication/analyse_amendment3.py` | 49 to 54 s |
| Check | `nice -n 5 .env/bin/python experiments/090_replication/check_headline_amendment3.py` | 3 s |

Compare `results/090_replication/analysis_amendment3/tables.md`, primary label:

| Set | Orbits | Spearman(S2, rho_50) | Spearman(S4, rho_50) | Spearman(S0, rho_50) | Verdict for S2; for S4 |
| --- | --- | --- | --- | --- | --- |
| R2b | 101 | 0.425 [0.227, 0.593] | 0.114 [-0.097, 0.309] | -0.281 [-0.448, -0.107] | met; not met |
| R4 | 48 | 0.940 [0.879, 0.965] | 0.932 [0.864, 0.962] | -0.209 [-0.541, 0.101] | met; met |

`analysis_amendment3/check_headline.json` must say `equal_to_summary: true` for both sets, and
`check_against_stored_R2_R3.json` a largest difference of 0 over 174 numbers.

### 7.5 Notes 06 to 11

| Note | What it is | To repeat it |
| --- | --- | --- |
| `notes/06_amendment_1_replication_plan.md`, `notes/07_amendment_2_postfreeze_subset.md`, `notes/08_amendment_3_replication_extension.md` | the amendments as files; the same text is in `PROTOCOL.md` | nothing to run. Experiment 090 recorded the SHA-256 of notes 06 and 08 before their time stamps were corrected, so the recorded values differ from the files (`LOGBOOK.md` entry 9, disclosure 1; `REPORT_part_B.md` section 8, item 10) |
| `notes/09_report_part_B_factcheck.md` | fact-check of `REPORT_part_B.md` in its version of 10:26 (608 lines): 1,105 items | its short scripts were not kept; the note names the file behind each number |
| `notes/10_report_top_factcheck.md` | fact-check of `REPORT.md` in its version of 12:15 (143 lines): 113 items, 49 not OK; the report was rewritten afterwards | its recomputations are reported without scripts; the note names the file behind each number |
| `notes/11_completeness_review.md` | review of the folder for completeness and replicability, with the checks that were run | its section 2 lists the commands |
````

## 10. Not checked

- Git status, history and ignore behaviour (git was not run).
- A rebuild of the environment, and whether `env/explicit-lock.txt` installs.
- A fetch of any catalogue from the network.
- Any experiment that writes into the folder: in particular `03_validate_rules.py`
  (finding 4), `run_all.sh` on the sealed family (finding 3) and the replication scripts
  (finding 5) were read, not run.
- The content of files that hold sealed stability fields (finding 2): only key names were
  counted.
- Whether the numbers of part A that are cited from READMEs equal the output files behind
  them. `notes/05_report_part_A_factcheck.md` covers part A.
- The claim of `LOGBOOK.md` entry 9 that restoring the original time lines of notes 06 and 08
  reproduces the recorded checksums.
