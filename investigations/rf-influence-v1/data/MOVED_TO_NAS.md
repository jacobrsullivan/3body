# Moved to the NAS

These files of `investigations/rf-influence-v1/data/` are not on this machine and not in the
public repository. They were moved to the NAS on 28 December 2026, under
`nas:~/backups/3body/investigations-20261228/rf-influence-v1/data/`:

- `raw/` (the raw catalogue files of other groups), `derived/` (the orbit index built from
  them) and the three `*/sealed/` folders (copies of still-sealed stability data; they stay
  sealed);
- the validation and check outputs computed on catalogue orbits:
  `hristov/validation.json`, `hristov/validation_checkpoint.jsonl`, `hristov/crosscheck.json`,
  `liliao_large/validation.json`, `liliao_large/validation_full.json`,
  `liliao_large/duplicate_groups_ids.json`, `liliao_large/extra_checks.json`,
  `liliao_planar/validation.json`, `liliao_planar/crosscheck_arxiv.json`,
  `liliao_planar/static_checks.json`.

Still here: the fetch scripts, loaders, check scripts, `PROVENANCE.md` and `MANIFEST.json` of
each source (addresses, sizes and checksums of the raw files, no orbit data), and
`benchmarks/`, whose 21 orbits are built by this project's own generator.

How to bring the files back, and the checksum of every file: `investigations/NAS_BACKUP.md`
and `investigations/NAS_INDEX.sha256`.
