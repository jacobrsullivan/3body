# Logbook of campaign 2

Kept by the coordinator (Claude). Times in GMT.

## 2026-12-28 12:55, entry 1: campaign 2 opened

Campaign 1 (`../rf-influence-v1/`) was closed today in its logbook entry 45: four registered
rounds, no rule named, no quantity found that predicts "regular forever". Its entry 45 says that
any further work is the owner's to ask for. The owner's standing goal for this session ("...
iteratively and systematically ... until you have found the solution") was checked against that
close by the session's goal hook, which found the goal not met. I take the standing goal as the
owner's instruction to go on, and open campaign 2 under the rules of `CHARTER.md`. The owner can
end it at any time.

State at the opening: the freeze manifest of round 4 of campaign 1 checks on 375 of 375 lines;
`FOLDER_MANIFEST_round4.sha256` of campaign 1 (7,194 files; SHA-256
`c54a9dd4c5625788f0bb7f8870c2d5ab9287a4617d2a9d7e37b77728d3e0d133`) fixes its closed state, and
this entry is written after it.

What I expect of phase 0, stated before it starts so that it can be held against me: (a) a
single table of every orbit measured in campaign 1 with what was computed from the orbit alone
and what was measured, with its sources; (b) an account of why the rule of campaign 1 was too
strict by a factor near 1.8 on the two test sets of round 4 and did not sort their orbits; (c)
candidate symbolic quantities from theory (among them the classical scalings with the mass
ratio for systems of one heavy and two light bodies) and from a search of the data, each scored
by leaving whole families out; (d) what the runs to 32,000 periods say about a limit as the
horizon grows; (e) an adversarial synthesis that names at most three hypotheses and the test
that would refute each. Nothing of phase 0 is a result. A search on development data across
families that are few (about ten) can fit anything; the scoring by left-out families and the
registered test that follows are the guards.

**Added 12:57 GMT (entry 1, continued).** Phase 0 started: `wf_3b56370d-1e7` (script kept in
`notes/workflow_tasks/`). One agent builds the development table of every orbit measured in
campaign 1 (`data/dev_table/`); five agents then work independently on it (why the rule did not
carry over; classical scalings with the mass ratio; a symbolic search scored by leaving whole
family groups out, with a shuffle null; what theory says sets the size of the regular region
and what "regular forever" can mean as a testable statement; what the runs to 32,000 periods
say about a limit); each analysis is recomputed and attacked by a second agent; a last agent
writes an adversarial synthesis with at most three hypotheses and the test that would refute
each. No agent may write under campaign 1's folder, open sealed data, or run a new neighbour
integration.

## 2026-12-28 13:50, entry 2: campaign 2 stopped by the owner during phase 0

The owner cleared the session goal and asked for the background tasks to be stopped. I stopped
`wf_3b56370d-1e7` at once; no process of it is left running. State at the stop:

- Done: the development table (`data/dev_table/`, built 13:16 GMT by one agent; its checks are
  in that agent's return in the workflow journal, and no second agent has verified it).
- Not finished: the five analyses (residuals, scalings, symbolic search, theory, horizon). Any
  file they left under `experiments/`, `results/` or `notes/` is a partial draft that nobody
  has checked; none of it is a result and none should be quoted.
- Not started: the verifications and the synthesis.

Campaign 2 has made no measurement, registered nothing and claims nothing. Campaign 1's record
is untouched (its round-4 freeze manifest checked on 375 of 375 lines at 13:28 GMT). Whether
campaign 2 is taken up again is the owner's decision.

## 2026-12-28 13:54, entry 3: research paused by the owner; the folder committed

The owner paused the research and asked for notes to be brought up to date and for everything
to be committed, pushed and merged. Nothing was computed after entry 2. `../README.md` (new)
says where both campaigns stand, where to start reading and which rules bind anyone who takes
the work up again.

Asked what should go to the public repository, the owner decided: result files and large files
go to the NAS; raw catalogue files, the derived orbit index and any other file kept only
locally are backed up on the NAS with pointer files left on this machine; everything else is
committed. Done on 28 December 2026 between 14:00 and 14:20 GMT: 8,023 files (about 3.3 GB) of
both campaign folders were indexed with their SHA-256, copied to
`nas:~/backups/3body/investigations-20261228/` as a tar stream over ssh, and verified there with
`sha256sum -c` (every file OK); then the local folders were replaced by pointer files.
Moved: `rf-influence-v1/results/`, `rf-influence-v1/data/raw/`, `data/derived/` and the three
`data/*/sealed/` folders (copied as files, not read; they stay sealed), and this campaign's
`results/` and `data/`; also two scratch folders under campaign 1's notes (the audit's search
outputs, 19 MB, and a scratch copy of per-orbit development tables). `../NAS_BACKUP.md` and `../NAS_INDEX.sha256` say what is where and how
to bring it back. From now on the freeze manifests of campaign 1 check in full only after the
files are restored. The Python environment `rf-influence-v1/.env/` was neither backed up nor
removed.

## 2026-12-28 14:45, entry 4: the validation outputs on catalogue orbits moved to the NAS as well

The first public commit (`fdc6f91`) carried ten small validation and check outputs computed on
orbits of other groups' catalogues (`rf-influence-v1/data/hristov/`, `data/liliao_large/` and
`data/liliao_planar/`: the `validation*` files and the cross-check, duplicate and static-check
outputs), which campaign 1's own replication notes had meant to travel with the folder. I
told the owner; the owner asked for them to be moved to the NAS too. They were copied there,
verified with `sha256sum -c` (the index now lists 8,033 files), removed from the repository by
a new commit, and named in `rf-influence-v1/data/MOVED_TO_NAS.md` and `../NAS_BACKUP.md`. They
remain in the repository's history at commit `fdc6f91`; taking them out of the history would
mean rewriting `main`, which is the owner's decision. Each source's `MANIFEST.json` (addresses,
sizes and checksums of the raw files) and the project's own benchmark orbits stay in the
repository.

