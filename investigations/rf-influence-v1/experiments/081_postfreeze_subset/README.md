# Experiment 081: post-freeze generation on a seeded random subset of the lattice (Amendment 2)

Written 25 December 2026, after the run, by an agent that did not run it
(`notes/11_completeness_review.md`, finding 3). Sources: the script, its console log, its
output files, `notes/07_amendment_2_postfreeze_subset.md` and `LOGBOOK.md` entries 7 and 8.
Units: G = 1. Paths are relative to the campaign folder `investigations/rf-influence-v1`.
"Run folder" means `results/080_lockbox/liliao_large__nonhier135445`. The script was not run
for this file, and `RFI_UNSEAL_LOCKBOX` was not set.

**This script reads sealed data.** It refuses to start unless `RFI_UNSEAL_LOCKBOX` is set. It
was run once, inside opening 1. Running it again is a further use of lock-box data.
`PROTOCOL.md` section 8 asks for a row in `results/registry.csv` for every such use and limits
the campaign to three openings; ask the owner before running it.

## 1. Purpose

Opening 1 was to follow the opened family `liliao_large/nonhier135445` by continuation in the
masses to 4,226 lattice points outside the mass box of the catalogue ("targets", listed in
`postfreeze/targets.json` of the run folder). Continuation means: start from a catalogue orbit
and change the masses in small steps, correcting the orbit at each step. The frozen driver
`experiments/080_lockbox/postfreeze.py` started this and was stopped by the coordinator,
because the cost per target was far above the estimate. Amendment 2
(`notes/07_amendment_2_postfreeze_subset.md`; the same text is in `PROTOCOL.md`) replaced the
full lattice by a random subset. `run_subset.py` is the script that ran that subset:

1. it sorts the 4,226 target ids and shuffles them with `numpy.random.default_rng(20261225)`;
2. it takes the slice of that order named on the command line (default: positions 0 to 499);
3. it runs the frozen worker `postfreeze.generate_work`, unchanged, on those targets, with the
   settings `postfreeze` and `labels` of `experiments/080_lockbox/config_lockbox.json`;
4. it appends one line per target to `postfreeze/generated.jsonl` of the run folder, the file
   the frozen driver writes.

A target whose id is already in `generated.jsonl` is skipped, so the script can be started
again after an interruption.

## 2. Arguments, as the code takes them

`run_subset.py` reads at most two numbers (lines 25 and 26 of the script). The slice is the
half-open range of positions `lo` to `hi - 1` in the shuffled order.

| Command line | Slice | Output file under `results/081_postfreeze_subset/` |
| --- | --- | --- |
| `run_subset.py` | 0 to 499 | `subset_0_500.json` |
| `run_subset.py N` | 0 to N - 1: one number is the **end** of the slice, not its start | `subset_0_N.json` |
| `run_subset.py A B` | A to B - 1 | `subset_A_B.json` |

Fixed in the code and not arguments: the family, the run folder, the configuration file, the
seed 20261225, 10 worker processes and a progress line every 25 targets. The script does not
call `experiments/080_lockbox/verify_freeze.py`; it imports the frozen files `postfreeze.py`
and `run_regular_test.py` as they are on disk. It loads the catalogue records of the family
through `rfi.catalog.load`, which is why it needs the variable.

## 3. The run of 25 December 2026

**The command line was not recorded.** No log, note or logbook entry holds it. What the folder
shows:

| Evidence | File | What it shows |
| --- | --- | --- |
| Slice 0 to 500, seed 20261225, 4,226 lattice points, 500 target ids | `results/081_postfreeze_subset/subset_0_500.json` (file time 08:22:24) | the script ran with no number, with `500`, or with `0 500`; the three give the same slice and the same file name |
| The stored 500 ids equal the first 500 of the shuffle | recomputed on 25 December 2026 from the sorted ids of `postfreeze/targets.json` | the stored subset is the one the code defines |
| Progress lines and the last line `{"skipped": 42, "ran": 496, "seconds": 3160.9..., "failed_ids": []}` | `results/080_lockbox/postfreeze_subset_console.log` (file time 09:15:06) | the console output was redirected to this file; start near 08:22, end at 09:15 |
| 538 lines | `postfreeze/generated.jsonl` of the run folder (file time 09:15:06) | 42 lines from before, 496 added |

So the command had this form; the token is in `LOGBOOK.md` entry 6 and in
`results/opening1_token.txt`:

```
RFI_UNSEAL_LOCKBOX=<token> .env/bin/python experiments/081_postfreeze_subset/run_subset.py > results/080_lockbox/postfreeze_subset_console.log
```

Whether a number was given, whether `nice` was used and how the output was redirected are not
recorded.

| Item | Value | Source |
| --- | --- | --- |
| Workers | 10 | the script, line 40 |
| Wall time | 3,161 s (53 minutes) | last line of the console log |
| Targets run | 496 of the 500 of the slice. The other 4 were already in `generated.jsonl`. The `skipped: 42` of the log is the number of ids that file already held, not the number of slice members skipped | console log; `src/rfi/jobs.py`; overlap counted on 25 December 2026 |
| Failed jobs | none | console log, `failed_ids` |
| CPU time of all 538 targets | 35,417 s | `postfreeze/MANIFEST.json` of the run folder, key `cpu_seconds_generate` |

## 4. Outputs

| File | Content |
| --- | --- |
| `results/081_postfreeze_subset/subset_0_500.json` | keys `seed`, `slice`, `n_lattice`, `target_ids`; written before any target is run |
| `postfreeze/generated.jsonl` of the run folder, lines 43 to 538 | one line per target of the slice; each line carries `cpu_seconds`, so a second run differs in that field |
| `results/080_lockbox/postfreeze_subset_console.log` | console output |

The script computes no score. The scoring was done next by the frozen driver with
`--stages score`; its command is recorded in `postfreeze/MANIFEST.json` (key `command`) and
given in `REPLICATION.md` section 7.2, step 5. Result for the 538 targets
(`postfreeze/MANIFEST.json`, keys `status_counts` and `verdict_counts`): 139 orbits generated,
335 targets not reached, 64 seed refinements failed; of the 139 orbits, 135 are linearly
unstable and 4 linearly stable.

## 5. The 42 earlier targets cannot be regenerated on purpose

The first 42 lines of `generated.jsonl` are not from this script. They are the targets
`t00000` to `t00041`, the first 42 of the lattice in the order of `targets.json`, which the
frozen driver had finished when the coordinator stopped it (16 generated, 26 not reached). The
stop left no log line. `LOGBOOK.md` entries 7 and 8 and Amendment 2 say 38 targets; the file
holds 42 (`REPORT_part_B.md` section 4, "Limits", explains the difference: 38 was the count
when the cost was read).

No script of the folder selects these 42 targets. Which targets an interrupted run has finished
depends on when it is stopped. A re-run that starts from an empty `generated.jsonl` and uses
this script alone therefore gets 500 targets, not 538, and its post-freeze counts will differ
from the stored ones. The 4 targets that are in both groups were computed by the interrupted
run, not by this script.

## 6. What was not done

- Amendment 2 prescribed further batches of 250 targets in the same shuffled order if the
  subset gave fewer than 48 linearly stable orbits with a computable twist. With this script
  they would be `run_subset.py 500 750`, then `run_subset.py 750 1000`, and so on up to 1,500.
  None was run (`REPORT_part_B.md` section 8, item 5); `results/081_postfreeze_subset/` holds
  one file.
- Do not start `experiments/080_lockbox/run_all.sh` again on the run folder to resume: its
  post-freeze step would continue over the rest of the 4,226 targets (`REPLICATION.md`
  section 7.1).
- The docstring of `run_subset.py` described the arguments as `N_FIRST [N_LAST]` until
  25 December 2026; it was corrected then to match the code. The code was not changed: the
  parsed program without its docstring is identical before and after. SHA-256 of the file as
  it ran: `8191e209b81bb5b3ab275e78091ea394a464c2ba82086639de5d1543622e7351`; the corrected
  file has another checksum. No file of the folder had recorded the first value.
