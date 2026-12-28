# What is on the NAS and not in this repository

On 28 December 2026, at the owner's instruction, every file of the two campaign folders that
does not belong in the public repository was moved to the NAS. A pointer file
(`MOVED_TO_NAS.md`) stands in the place of each folder that was moved, and
[`NAS_INDEX.sha256`](NAS_INDEX.sha256) lists every moved file with its SHA-256.

**Where:** `nas:~/backups/3body/investigations-20261228/` (the same folder is
`/Volumes/personal_folder/backups/3body/investigations-20261228/` where the NAS share is
mounted). The folder is private to the NAS user (mode 700). It holds the tree below and a copy
of `NAS_INDEX.sha256`.

**What:** 8,033 files, about 3.3 GB.

| Moved folder (under `investigations/`) | Files | Why it is not in the public repository |
|---|---|---|
| `rf-influence-v1/results/` | 5,993 | Result records of campaign 1: about 3 GB, with files above GitHub's size limit, and results computed on orbits of other groups' catalogues, whose redistribution terms are not settled |
| `rf-influence-v1/data/raw/` | 1,744 | Raw catalogue files of other groups (never in version control; they can also be fetched again with the scripts in `rf-influence-v1/data/`) |
| `rf-influence-v1/data/derived/` | 3 | The orbit index built from the raw catalogues; treated like the raw data |
| Validation and check outputs on catalogue orbits: `validation*.json*`, `crosscheck*.json`, `duplicate_groups_ids.json`, `extra_checks.json`, `static_checks.json` under `rf-influence-v1/data/hristov/`, `data/liliao_large/`, `data/liliao_planar/` | 10 | Computed on orbits of other groups' catalogues. These ten files were in the first public commit (`fdc6f91`) and were taken out by the next one; they remain in the repository's history at that commit |
| `rf-influence-v1/data/hristov/sealed/`, `data/liliao_large/sealed/`, `data/liliao_planar/sealed/` | 14 | Copies of stability data of catalogue subsets that are still sealed. **They stay sealed:** opening one is the project owner's decision (`rf-influence-v1/data/SEALED_FILES.md`). They were copied as files and not read |
| `rf-influence-v2/results/` | 146 | Unchecked partial drafts of campaign 2's stopped phase 0 |
| `rf-influence-v2/data/` | 6 | Campaign 2's development table, built from campaign 1's results |
| `rf-influence-v1/notes/20_support_audit_seen/` | 70 | Scratch files of the round-4 audit (search outputs over files and agent transcripts; 19 MB); the audit itself, `notes/20_round4_audit_seen.md`, is in the repository |
| `rf-influence-v1/notes/21_support_freeze_prep/rule_amend_scratch_of_build_1c/` | 47 | A scratch copy of per-orbit development tables (results on catalogue orbits) |

**Checked:** the index was made on this machine before the copy; on the NAS,
`sha256sum -c NAS_INDEX.sha256` gave OK for every file (28 December 2026: the first 7,906 at
14:05 GMT and once more immediately before their local copies were removed; all 8,023 after
two more folders were added; all 8,033 after the ten validation and check files were added).
The SHA-256 of `NAS_INDEX.sha256` is
`ecc86153d306e4cbb6775e34af194efb954ed839cf8674624592328280ae9065`.

## What this means for a reader of the repository

- The reports, protocols, logbooks, code, lists of generated orbits' sources and manifests
  are here. The result files that the reports cite are not: every path under
  `rf-influence-v1/results/` in a report, in `REPLICATION.md` or in a manifest points to a
  file on the NAS.
- The freeze manifests of campaign 1 (`ROUND3_FREEZE_MANIFEST.txt`,
  `ROUND4_FREEZE_MANIFEST.txt`, `experiments/080_lockbox/FREEZE_MANIFEST.txt`) and
  `FOLDER_MANIFEST_round4.sha256` list files under `results/`, `data/` and the two moved notes
  folders. They check in full only after the files are brought back.
- Not backed up and still on the machine that ran the work: the Python environment
  `rf-influence-v1/.env/` (about 1.2 GB; it is rebuilt from `rf-influence-v1/env/`).

## Bringing the files back

From the folder `investigations/` of a checkout, on a machine that can reach the NAS:

    ssh nas 'tar -C ~/backups/3body/investigations-20261228 -cf - rf-influence-v1 rf-influence-v2' | tar -xf -
    shasum -a 256 -c NAS_INDEX.sha256 | grep -v ': OK$'     # prints nothing when every file is right
    cd rf-influence-v1 && shasum -a 256 -c ROUND4_FREEZE_MANIFEST.txt | grep -v ': OK$'

The NAS has no working `scp`, `sftp` or `rsync`; a tar stream over `ssh` is the way that
works. Do not copy the restored folders into a public repository.
