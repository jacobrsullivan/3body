# Experiment 003: labels of the development family

Written 25 December 2026 from the two scripts (`label_dev.py` in its state of 12:58 on that
day) and `LOGBOOK.md` entries 3 and 5 (`notes/11_completeness_review.md`, finding 7). Units:
G = 1. Commands are run from the campaign folder `investigations/rf-influence-v1`. Neither
script was run again for this file.

**Purpose.** To label every orbit of the development family `liliao_large/roadmap_case2` as
linearly stable or linearly unstable with the campaign's own labeller (`src/rfi/labels.py`,
double precision only, called "rung 0"), and to compare the labels with the flags of the
catalogue. An orbit is linearly stable when all multipliers of its one-period map lie on the
unit circle. The verdict codes `stable` and `unstable` in the output file mean linearly stable
and linearly unstable for displacements in the plane.

| Script | Command | Run time | Output |
| --- | --- | --- | --- |
| `label_dev.py SOURCE SUBSET [N]`: labels every record of the subset, or a fixed random sample of N records | `.env/bin/python experiments/003_dev_labels/label_dev.py liliao_large roadmap_case2` | 83 s on 9 workers for the first version of the labeller (`LOGBOOK.md` entry 3); not recorded for the present version; the script asks for 6 workers | `results/labels_rung0/liliao_large__roadmap_case2.jsonl`, one line per orbit; the two last printed lines are the job summary and the count per verdict |
| `peek_sym4860.py`: an early look at nine records of the Sofia free-fall tables (development tier): starting-state convention, and the campaign's multipliers beside the published ones | `.env/bin/python experiments/003_dev_labels/peek_sym4860.py` | not recorded | printed only; no stored copy, and no logbook entry reports its numbers. It reads `data/raw/hristov/3bodysym4860/` directly |

**Numbers to compare.** The stored file has 35,895 lines: 16,739 linearly stable and 19,156
linearly unstable, none undecided (counted on 25 December 2026). `LOGBOOK.md` entry 3 reports
the first run and entry 5 the regeneration with the present labeller; the first version is kept
in `results/labels_rung0/_first_version/`.

**Three things to know before running `label_dev.py`.**

1. *The stored file must stay as it is until experiment 090 has been run.* Experiment 090
   checks its SHA-256 (`experiments/090_replication/config_amendment3.json`, key
   `sets.R4.labels_file_sha256`), and every line carries timing fields (`seconds`,
   `cpu_seconds`), so a regenerated file is refused (`REPLICATION.md` section 7.1).
2. *The script resumes.* A record whose id is already in the output file is skipped
   (`src/rfi/jobs.py`). With the stored file in place the command above should therefore run no
   job and add no line (read in the code; not executed). To recompute, work in a copy of the
   folder, not over the stored file.
3. *Development subsets only.* Since 25 December 2026 the script loads through `rfi.catalog`
   and stops with "REFUSED" for a subset whose tier is not "dev" (read in the code; not
   executed). Until then it read the source's own loader (`data/<SOURCE>/loader.py`), which
   does not check the tier (`notes/11_completeness_review.md`, finding 2b). The stored label
   file was written by the earlier version. `peek_sym4860.py` still reads raw files directly;
   they belong to a development-tier subset.
