# Investigations

Exploratory research campaigns that sit outside the qualified WP1–WP5 record of this
repository. Nothing here is qualified evidence, nothing was reviewed by a mathematician or a
statistician, and no claim of novelty is made: project policy asks for an independent human
literature review first. All of it was run by an AI coordinator (Claude) directing AI research
agents on one machine.

**Research is paused** (28 December 2026, at the owner's instruction). This file says where
things stand and where to start reading.

| Folder | What it is | State |
|---|---|---|
| [`rf-influence-v1/`](rf-influence-v1/) | Campaign 1: is there a quantity, computed from a repeating planar three-body orbit alone, that predicts the size of the region of regular motion around it? Four registered rounds with hash-locked protocols, sealed predictions and independent recomputation. | **Closed** 28 December 2026. A closed, read-only record. |
| [`rf-influence-v2/`](rf-influence-v2/) | Campaign 2: a post-mortem of campaign 1 and a search for a better quantity, with everything measured in campaign 1 as development data. | **Stopped in phase 0** on 28 December 2026. Only the development table is complete; the rest is unchecked partial draft. |

## Campaign 1 in five lines

- The owner's question: a symbolic quantity that predicts which three-body orbits stay
  "regular forever".
- Rounds 1 and 2: a score computed from the orbit alone met its registered pass mark for
  ranking orbits by measured radius on one sealed family; the primary statement of that test
  was not met.
- Round 3: a rule that predicts the radius within which at least half of an orbit's neighbours
  are regular over 2,000 periods met its registered bars on fresh orbits of the families it
  was built on.
- Round 4: on the one family tested that the rule was not built on, neither registered form
  met its registered size bar. **The campaign names no rule.**
- No quantity that predicts "regular forever" was found, and no measurement bears on all
  time: nothing was measured beyond 32,000 periods. This does not show that no such quantity
  exists.

Start with [`rf-influence-v1/REPORT_round4.md`](rf-influence-v1/REPORT_round4.md) (its
section 11 is a one-page summary of the whole campaign), then
[`rf-influence-v1/REPORT.md`](rf-influence-v1/REPORT.md). To repeat anything:
[`rf-influence-v1/REPLICATION.md`](rf-influence-v1/REPLICATION.md). The full record of every
decision, correction and departure, in order: [`rf-influence-v1/LOGBOOK.md`](rf-influence-v1/LOGBOOK.md)
(45 entries).

## Where the result files are

The result records of both campaigns, the raw catalogue files, the derived orbit index, the
validation outputs computed on catalogue orbits and the sealed copies are **not in this
repository**: they are on the NAS, with a pointer file in the
place of each folder. [`NAS_BACKUP.md`](NAS_BACKUP.md) says what was moved, why, and how to
bring it back; [`NAS_INDEX.sha256`](NAS_INDEX.sha256) lists every moved file with its checksum.
The reports, protocols, logbooks, code and manifests are here.

## Rules for anyone who picks this up

- **Campaign 1 is frozen.** Do not edit, move or rebuild anything under `rf-influence-v1/`. Its
  freeze manifests (`ROUND3_FREEZE_MANIFEST.txt`, `ROUND4_FREEZE_MANIFEST.txt`,
  `experiments/080_lockbox/FREEZE_MANIFEST.txt`) must keep checking with `shasum -a 256 -c`;
  `FOLDER_MANIFEST_round4.sha256` fixes the state of the whole folder at its close.
  (On 28 December 2026 its `results/` folder and its raw, derived and sealed data were
  moved to the NAS at the owner's instruction, and pointer files were added; the manifests
  check in full only after those files are brought back: `NAS_BACKUP.md`.)
- **Sealed data stays sealed.** Five catalogue subsets were set aside as lock-box data and
  never looked at; opening one is the project owner's decision
  (`rf-influence-v1/data/SEALED_FILES.md`).
- **Third-party catalogues are not redistributed.** Raw catalogue files are fetched by the
  scripts under `rf-influence-v1/data/` and are not in version control
  (`rf-influence-v1/REPLICATION.md`, section 2).
- **Everything measured in campaign 1 is development data** for any later work. A new claim
  needs a new registered test on orbits that no part of the work has seen.
- **Campaign 2's drafts are not results.** In `rf-influence-v2/`, only the development table
  (`data/dev_table/`, now on the NAS) was finished, and no second agent verified it. The files
  under its `experiments/` and `notes/`, and its `results/` on the NAS, were cut off mid-work
  and should not be quoted. Its `LOGBOOK.md`,
  entry 2, records the stop.

## What stays the owner's decision

Whether any further work follows; the independent human literature review; any opening of
sealed catalogue data (two openings remain in campaign 1's budget, none planned); a separate
study of the family whose set was not run in round 4.
