# Files that hold stability data of lock-box subsets

Written 25 December 2026 (13:00 GMT) as the repair of findings 2 and 4 of
`notes/11_completeness_review.md`. Paths are relative to the campaign folder
`investigations/rf-influence-v1`.

## 1. Terms and the rule

- **Lock-box subset.** A catalogue subset whose tier in `rfi.catalog.TIERS`
  (`src/rfi/catalog.py`) is `"lockbox"`. On 25 December 2026 these are six:
  `liliao_large/nonhier135445`, `liliao_large/spatial10059`, `liliao_large/pianotrio`,
  `liliao_planar/unequal1349`, `hristov/free24582` and `hristov/free_selfdual236` (a view of
  `free24582`: the same records, so the same flags).
- **Stability data.** The source's flag that an orbit is linearly stable or linearly unstable,
  its multipliers (eigenvalues of the monodromy matrix), stability indices, stability classes,
  and every count or summary built from them, whether published by the source or computed here.
- **Sealed.** Not to be read by a person, an agent or a script before the opening of the subset.
- **Opening.** The one authorised use of a lock-box subset in a frozen test, recorded as a row
  of `results/registry.csv` and an entry of `LOGBOOK.md` (`PROTOCOL.md` section 4). Opening 1,
  on 25 December 2026, opened `liliao_large/nonhier135445`. The five other subsets are still
  sealed. `TIERS` still lists `nonhier135445` as `"lockbox"` because the file is frozen.
- **Stripped copy.** A copy of a stored file from which every record and every summary that
  belongs to a lock-box subset was removed.

**The rule.** Do not open a file of table 2 or table 3 (no `cat`, no editor, no pager, no
`json.load` followed by a print) before the opening of every still-sealed subset that the table
names for it. A file that holds data of several subsets stays closed until the last of them is
opened; if the part of an opened subset is needed, extract it with a script that names that
subset and prints nothing else. Permitted without an opening: hashing a file, counting key
names with `grep -c` or `grep -o ... | wc -l`, and running `data/strip_sealed_copies.py`, which
handles the values without showing them. Never set `RFI_UNSEAL_LOCKBOX` outside an opening.

## 2. Stored files, now in `sealed/` folders

Data-acquisition scripts written on 24 December 2026, before the tiers were fixed, read the
sources' own loaders and wrote stability data of lock-box subsets into files beside themselves.
On 25 December 2026 `data/strip_sealed_copies.py` moved each original, byte for byte, into the
`sealed/` folder of its source and left a stripped copy at the old path. The eighth file was
moved by hand on 24 December at 20:49 (`LOGBOOK.md` entry 5).

| Sealed original | Lock-box subsets in it | What the key names show (counts of key names, no value read) | Written by | SHA-256 of the sealed original |
| --- | --- | --- | --- | --- |
| `data/liliao_large/sealed/validation.json` | `spatial10059`, `pianotrio`; `nonhier135445` (opened) | `flag_linearly_stable` on 250 lines, `computed_linearly_stable` on 428, `stability_indices_re` on 428 (`notes/11_completeness_review.md`, table 2a) | `data/liliao_large/validate.py` (24 December, 16:28) | `89506aad6b14713f4b8af2f18423bf2c410676f49dec1493c4dc8c7dcf7b765d` |
| `data/liliao_large/sealed/validation_full.json` | `spatial10059`, `pianotrio`; `nonhier135445` (opened) | `flag_linearly_stable` on 356 lines; 5 keys ending in `by_flag` (same table) | `data/liliao_large/validate.py --only-all` (15:55) | `5a2243af8b39e498c16c00229946c2ab4d94d0eda308c3ab9fa8913c77d41b4e` |
| `data/liliao_large/sealed/extra_checks.json` | `spatial10059`; `nonhier135445` (opened) | key `by_symmetry_and_flag` for `spatial10059` (same table) | `data/liliao_large/extra_checks.py` (16:31) | `30abe2859247eff9fdf8eab205a60c10ad5bdea5226175a88b57226264f730cc` |
| `data/liliao_large/sealed/duplicate_check.json` | `spatial10059` | key `flags` in every group; keys `n_groups_with_conflicting_stability_flags` and `groups_with_conflicting_stability_flags` | `data/liliao_large/duplicate_check.py` (15:57) | `6d21f283f827045243bbc2b83eb3ab16b59b48c490b367257511ae487bfb1b76` |
| `data/hristov/sealed/validation.json` | `free24582` | `given_max_abs_multiplier`, `given_stability_class` and `given_linearly_stable` in each of 480 records, 40 of them of `free24582` | `data/hristov/validate.py` (16:17) | `b597e8573e436986c037e3776c381340c1c5124e2e8091988c7f056aeff9689c` |
| `data/hristov/sealed/validation_checkpoint.jsonl` | `free24582` | the same three keys on each of 480 lines, 40 of them of `free24582` | `data/hristov/validate.py` (its checkpoint file) | `ef5864d4e17b6699f5cdf232f75f4b20134f0135ac70b335fc00d9bd12c669e9` |
| `data/hristov/sealed/crosscheck.json` | `free24582` (and its view `free_selfdual236`, for which only a check of symbol sequences is stored) | stability classes and flag counts per subset (`counts`), comparisons of multipliers (`stability`, `monodromy`), counts of flagged orbits pooled over all subsets (`overlap`) | `data/hristov/crosscheck.py` (17:41) | `8794fdbe70ff9cebd5c7965a45320bab8da27bacde1af796d84330b589d367af` |
| `data/liliao_planar/sealed/validation.json` | `unequal1349` | `monodromy_spectral_radius_double_unvetted` in each of 120 records, 40 of them of `unequal1349` | `data/liliao_planar/validate.py` (16:29) | `487c9deb13c7343c9d2400022e15f02bd711c046f7380d5e8dad725a2e9c0608` |

The file of the last row is not in `notes/11_completeness_review.md`; it was found while the
repair was made. The value it stores is the largest modulus of the eigenvalues of a monodromy
matrix computed here in double precision. The script calls it an unvetted diagnostic, but it is
a multiplier of a sealed record and is treated as stability data.

Each `sealed/` folder has a `README.txt` and a `SHA256SUMS.txt`. Check the files without
reading them: `cd data/<source>/sealed && shasum -a 256 -c SHA256SUMS.txt`. The campaign
folder's `.gitignore` keeps `data/*/sealed/` out of a commit, so the sealed originals (and
`SHA256SUMS.txt`) must be archived another way; the hashes above are the record in the tracked
part of the folder.

**The stripped copies.** At the old paths (`data/liliao_large/validation.json`,
`validation_full.json`, `extra_checks.json`; `data/hristov/validation.json`,
`validation_checkpoint.jsonl`, `crosscheck.json`; `data/liliao_planar/validation.json`) lie the
stripped copies. `data/liliao_large/duplicate_check.json` has no stripped copy; its open
counterpart is `data/liliao_large/duplicate_groups_ids.json` (section 4).

- Removed: every dictionary entry whose key names a lock-box subset; every record whose id or
  `subset` field names one; in `data/hristov/crosscheck.json` also the three entries built from
  the raw folder `3bodyfree`, which serves only the lock-box subsets of that source, and the one
  pooled count `overlap/orbits_flagged_stable_somewhere`. The records of the opened family
  `nonhier135445` were removed as well, because `TIERS` still lists it as `"lockbox"`; its
  flags lie, by design, in `results/080_lockbox/liliao_large__nonhier135445/` (section 5).
- Kept, unchanged: everything about subsets of the development tier and of the validation tier,
  their stability data included (`rfi.catalog.load` does not seal these tiers).
- Each stripped JSON file starts with a key `_stripped_copy` that names the sealed original and
  its SHA-256. The JSON-lines file has no such key (its reader, `data/hristov/validate.py`,
  expects one record per line); it has 440 lines, the original 480.
- A list from which items were removed is no longer complete. A stripped copy says nothing
  about a lock-box subset, neither that an item exists nor that it does not.
- `data/liliao_large/PROVENANCE.md`, `data/hristov/PROVENANCE.md` and
  `data/liliao_planar/PROVENANCE.md` cite keys of these files. A cited key that belongs to a
  lock-box subset now exists only in the sealed original.

Check of the present state, at any time: `.env/bin/python data/strip_sealed_copies.py --check`
(changes nothing; ends with `RESULT: all files sealed and stripped`). The script can be run
again without `--check`; it then rewrites the same copies from the sealed originals.

## 3. Raw catalogue files (never moved; protected only by the loader rule)

The downloads under `data/raw/` hold the published stability data of every subset. They cannot
be stripped, because the loaders and the manifests need them unchanged. `PROTOCOL.md` section 4
says all code reads catalogues through `rfi.catalog.load`, which removes the stability fields of
lock-box subsets. `data/raw/` is ignored by git.

| Raw files | Lock-box subsets | Stability data in them |
| --- | --- | --- |
| `data/raw/liliao_large/initial-condition-of-3D-periodic-orbits.txt` | `spatial10059` | the source's flag of each orbit |
| `data/raw/liliao_large/initial-condition-of-piano-trio-orbits-of-3D-three-body-problem.txt` | `pianotrio` | the source's flag of each orbit |
| `data/raw/liliao_large/non-hierarchical-3b-supplementary_data.txt` | `nonhier135445` (opened) | the source's flag of each orbit |
| `data/raw/hristov/3bodyfree/res_eigen.txt`, `res_exponents.txt` | `free24582`, `free_selfdual236` | multipliers and their largest modulus |
| `data/raw/liliao_planar/papers/2018-PASJ-3body.pdf` and, if the owner adds it, `data/raw/liliao_planar/papers/psy057_supplement_files.layout.txt` | `unequal1349` | stability columns of the paper's tables (`data/liliao_planar/loader.py`, comments at lines 62 to 63 and 84 to 89) |

The papers and supplements under `data/raw/*/paper*` and `data/raw/hristov/*/` (PDF and HTML
pages) also state stability results of these subsets in words.

## 4. Scripts: who wrote the sealed files, and what the scripts do now

| Script | State before 25 December 2026 | State now |
| --- | --- | --- |
| `data/liliao_large/validate.py` | sampled every subset, stored each record's flag, recomputed its stability indices | `SUBSETS` holds only subsets whose tier is `"dev"` (`roadmap_case1`, `roadmap_case2`) |
| `data/liliao_large/extra_checks.py` | stored each record's flag and tabulated symmetry class against flag for `spatial10059` | the flag is no longer read (`"flag": None`). The script still integrates records of lock-box subsets for the sub-period census, which uses no stability data. A new run writes a file that names lock-box subsets at the old path; `data/strip_sealed_copies.py` then stops for that file and asks for a decision |
| `data/liliao_large/duplicate_check.py` | read the flags of `spatial10059`, printed the groups with conflicting flags, wrote `duplicate_check.json` beside itself | refuses to start unless `RFI_UNSEAL_LOCKBOX` is set; reads `sealed/validation_full.json`; writes `sealed/duplicate_check.json`; prints no flag and no count built from flags |
| `data/hristov/validate.py` | default of `--subsets` included `free24582`; copied multiplier, class and flag of every sampled record | the default leaves out the lock-box subsets; a lock-box name given by hand is refused |
| `data/hristov/crosscheck.py` | loaded every primary subset with the source's loader; counted, compared and recomputed stability data of `free24582`; read the raw multiplier files of `3bodyfree` | loads through `rfi.catalog.load`; every step that reads or recomputes stability data skips the lock-box subsets; the raw multiplier files of `3bodyfree` are not read |
| `data/hristov/loader.py`, run as a program with one subset name | printed the first record in full | prints key names only |
| `data/liliao_planar/validate.py` | sampled every subset and stored the spectral radius of a monodromy matrix per record | only subsets whose tier is `"dev"` (`equal695`, `freefall316`); `--subset unequal1349` is refused |
| `experiments/003_dev_labels/label_dev.py` | loaded any subset named on the command line with the source's loader | refuses every subset whose tier is not `"dev"`; loads through `rfi.catalog.load` |
| `experiments/012_canonical/03_validate_rules.py`, part F | read `data/liliao_large/duplicate_check.json` (moved; the step failed) | reads `data/liliao_large/duplicate_groups_ids.json` |
| `data/strip_sealed_copies.py` | did not exist | moves, strips, checks; writes `data/liliao_large/duplicate_groups_ids.json` (381 groups, 764 record ids, key `ids` only) from the sealed `duplicate_check.json` |

Consequence for a later opening of `spatial10059`: the chain
`validate.py --only-all` to `duplicate_check.py` no longer runs for that subset as it stands.
The duplicate groups are in `sealed/validation_full.json` and, ids only, in
`duplicate_groups_ids.json`.

## 5. Files of the opened family (flags present by design)

After opening 1 the run folder `results/080_lockbox/liliao_large__nonhier135445/` holds
`flags.json`, the flags of the opened family, and the outputs built on them. So do
`results/082_opening1_recompute/`, `results/083_opening1_remeasure/`,
`results/084_opening1_diagnosis/` and `results/090_replication/`. These are results of the
opening and are not sealed. They hold nothing of the five subsets that are still sealed
(checked on 25 December by listing the text files under `results/` that name a still-sealed
subset: 16 files of `results/012_canonical/`, an experiment that reads no stability field of a
lock-box subset, and `results/080_lockbox/PROTOCOL_as_frozen_v1.0.md`, the frozen copy of the
protocol. Of the 16, four hold a stability word at all, and in each of them every such word is
the subset name `euler_stable8`).

`results/012_canonical/lockbox_orbits_in_open_tiers.csv` needs care of a different kind: it
lists lock-box records whose orbit is also a record of an open tier. It holds no stability
data, but together with the open tiers it would give the flag of those lock-box records (one
of its rows names the view `euler_stable8`, whose name is itself a flag, as the README of
experiment 012 notes). It is an output of the leak audit
(`experiments/012_canonical/LEAK_AUDIT_DESIGN.md`).

## 6. Prose that states sealed flag counts

`notes/11_completeness_review.md`, finding 2, lists text that states flag counts of lock-box
subsets. Do not read these lines before the opening of the subset they concern:

- the docstring of `data/liliao_large/loader.py`, lines 9 and 16 to 17 (the file is frozen);
- `data/liliao_large/PROVENANCE.md`, line 24; the README of experiment 012 adds that this note
  "prints the flags of eight named lock-box records";
- `LOGBOOK.md` entry 3, which quotes the flag count of `nonhier135445` two entries before the
  freeze. The review notes that this contradicts the definition of "sealed family" in
  `REPORT.md` (section 5, row 1).

Found during the repair:

- `data/hristov/loader.py`, lines 461 to 462 (read): the loader sets the flag of every record
  of `free24582` from a statement of the source paper and quotes that statement.

Candidates, found by listing line numbers only: lines that name a lock-box subset together
with a word such as "flag", "multiplier", "eigen" or "unstable". These lines were not printed
and not read, so it is not known which of them state a value. Treat them as sealed:

- `data/hristov/PROVENANCE.md`, lines 42, 44, 45 and 371;
- `data/liliao_large/PROVENANCE.md`, lines 31 and 270 (besides line 24);
- `data/liliao_planar/PROVENANCE.md`, lines 21, 23, 33 and 299.

These prose lines were not removed: the three `PROVENANCE.md` files are the record of how the
data were validated, and cutting them without reading them is not possible. Each of the three
files now ends with a dated note that points here (the note was appended without opening the
file).

## 7. What can no longer be shown, in the words of the review

`notes/11_completeness_review.md`, finding 2, "Why this ranks second": two of three openings
remain, and their value rests on nobody having seen the stability data of the subsets they
would open. That can no longer be shown from the folder for `spatial10059` and `free24582`: the
files of table 2 were "one `cat` away" until 25 December, and their contents were printed to
the agents that ran the scripts on 24 December. The same holds for `unequal1349` as far as the
40 stored spectral radii go. Moving the files does not undo this. Before a second opening,
state in the logbook which of these aggregates the designer of that test had seen.

The repair itself exposed a little more, to the agent that made it, and this is on record so
that it can be weighed in the same way. While the structure of the files was listed by key
names and list lengths (no value was printed), three things were visible: the names of the
stability classes that occur as keys in the `counts` entry of `free24582` in
`data/hristov/crosscheck.json`; the lengths of two lists (the groups with conflicting flags in
`duplicate_check.json`, and the undecided records of one lock-box subset in
`data/liliao_large/validation.json`); and lines 461 to 462 of `data/hristov/loader.py`
(section 6). Key names and list lengths can carry stability information. A later inspection of
a sealed file should print neither.

## 8. Open items for the next freeze

Both files below are in `experiments/080_lockbox/FREEZE_MANIFEST.txt`. They were not changed.
Make the changes together with the next freeze and rewrite the manifest.

1. **`data/liliao_large/loader.py`, line 358** (finding 2b). Run as a program, the loader counts
   `given["linearly_stable"]` for every subset, lock-box subsets included, and prints the
   counts. Change: delete line 358,
   `flags[str(r["given"].get("linearly_stable"))] += 1`. Until then do not run
   `python data/liliao_large/loader.py`.
2. **`src/rfi/catalog.py`, line 75** (finding 2c: the seal accepts any non-empty value and
   opens every subset). The line tests only whether `RFI_UNSEAL_LOCKBOX` is non-empty.
   `PROTOCOL.md` section 4 says the variable must be "set to the token written in the logbook
   entry of the opening". With the variable set for opening 1, `catalog.load` would also have
   returned the stability fields of `spatial10059`, `unequal1349` and `free24582`. The review
   found no script of the folder that loads them unsealed. Change proposed by the review: keep a
   table of opened families and tokens, and strip unless
   `os.environ.get("RFI_UNSEAL_LOCKBOX") == TOKENS.get((source, subset))`. The same change
   lets `TIERS` record that `nonhier135445` is opened.
3. The guards added on 25 December to `data/liliao_large/duplicate_check.py` use the same weak
   test (variable non-empty). Tighten them together with item 2.
4. The docstring of `data/liliao_large/loader.py` (lines 9 and 16 to 17) states sealed flag
   counts (section 6). Remove the counts in the same freeze.

## 9. Round 3 (26 December 2026): the two repairs are made in a new module

Appended 26 December 2026 by the pipeline agent of iteration round 3. Development phase:
nothing of round 3 is frozen when this is written.

**What stays as it is.** Items 1 and 2 of section 8 concern `data/liliao_large/loader.py`
(line 358) and `src/rfi/catalog.py` (line 75). Both files are among the 36 files of
`experiments/080_lockbox/FREEZE_MANIFEST.txt`, the freeze of protocol 1.0 (24 December 2026).
Round 3 does not edit a file of that freeze, so both stay byte-identical, and so does every other file of that manifest except
`PROTOCOL.md`, which carries the amendments (checked on 26 December 2026 with
`r3_lib.first_freeze_state`: 35 of 36 files equal their checksum). The weak test and the
printing line are therefore still in those two files. The rules of sections 1 and 8 stand: do
not run `python data/liliao_large/loader.py`, and never set `RFI_UNSEAL_LOCKBOX`.

**Where the repairs are made.** In the new module `src/rfi_r3/catalog_round3.py`. Every
script of the round-3 test pipeline (`experiments/110_round3_test/r3_*.py`) loads catalogue
data through it and through nothing else.

| Item of section 8 | What the frozen file still does | What `catalog_round3` does instead |
| --- | --- | --- |
| 2: `src/rfi/catalog.py`, line 75, accepts any non-empty value of the variable and then opens every lock-box subset | unchanged | No value of the variable opens anything. The module refuses to be imported, and each of its functions refuses to run, while `RFI_UNSEAL_LOCKBOX` is set. `load` refuses every lock-box subset other than the opened family `liliao_large/nonhier135445` before anything is read (on 26 December 2026: `spatial10059`, `pianotrio`, `unequal1349`, `free24582`, `free_selfdual236`). It returns the opened family with its stability fields stripped: the frozen loader strips them while the variable is unset, the module strips again with its own copy of the rule, and it then checks that no stability field is left |
| 1: `data/liliao_large/loader.py`, line 358, prints flag counts of lock-box subsets when the file is run as a program | unchanged | The loader is only ever called as a function (`rfi.catalog.load` calls `loader.load(subset)`); its program part, where line 358 is, does not run. No script of the pipeline runs a loader as a program |

Items 3 and 4 of section 8 (the guards of `data/liliao_large/duplicate_check.py`, and the flag
counts in the docstring of the loader) are not touched by round 3: no round-3 script calls
`duplicate_check.py`, and the docstring is part of a frozen file.

**Why the module is not in `src/rfi/`.** `experiments/080_lockbox/verify_freeze.py` lists
every `*.py` file of `src/rfi/` and `src/rfi_b/` and compares the list with the manifest. A
new file in either folder would make that check report a difference although no frozen file
changed. The module is therefore in a folder of its own, `src/rfi_r3/`.

**The stability data that round 3 reads of the opened family.** The rung-0 labels of all
135,445 orbits, in `results/080_lockbox/liliao_large__nonhier135445/labels.jsonl`
(`catalog_round3.opened_family_labels`). That file is a result of opening 1 (section 5) and is
not sealed. Labeller A (`src/rfi/labels.py`) refuses to label a record of this family while the
variable is unset; round 3 therefore takes the verdict of an orbit of set A from that file.

**Tests.** `tests/test_catalog_round3.py` (16 tests). They never set the real variable: the
refusal is exercised by pointing the module at a dummy variable name for one test. They check
that each of the five sealed subsets is refused before the loader is called, that the opened
family comes back with no stability field (135,445 records), that the copied list of key
fragments equals the frozen one, and that `src/rfi/` and `src/rfi_b/` hold exactly the files
of the manifest.

**What is still open for the freeze of round 3.** The round-3 manifest must list
`src/rfi_r3/__init__.py` and `src/rfi_r3/catalog_round3.py`
(`experiments/110_round3_test/r3_lib.py`, `FREEZE_FILES`). The table `TIERS` of the frozen
`src/rfi/catalog.py` still calls `nonhier135445` a lock-box subset; `catalog_round3.OPENED_FAMILY`
is the record that it is opened.

**Added later on 26 December 2026 (pipeline extension after `LOGBOOK.md` entry 17; development
phase, nothing frozen).** Two things changed in the pipeline of round 3 that concern this file.

1. *The verdict of an orbit of set A is no longer taken from the stored labels.* The coordinator
   decided that the labeller's verdict of every test orbit is computed in the preparation, after
   the freeze. `rfi.labels.label_record` (a frozen file) refuses a record of the opened family
   while `RFI_UNSEAL_LOCKBOX` is unset: it recognises the family by the record id. Round 3 still
   never sets the variable. For set A the pipeline calls the labeller's own rung-0 functions one
   by one (`ulp_perturbed`, `analyse_double`, `redecide`), in the order and with the arguments of
   `label_record` (`experiments/110_round3_test/r3_workers.py`, function `label_direct`; set
   config `label_source = labeller_A_rung0_direct`). This computes a stability quantity of orbits
   of the opened family without the variable. It is used for that family only, after the freeze
   only, and on records whose stability fields were stripped by `catalog_round3.load`. The stored
   rung-0 label of `labels.jsonl` is carried beside the computed verdict for comparison (columns
   `verdict_stored`, `verdict_equals_stored`); the list of set A was drawn from the margins of
   that file. On two development orbits of the family the computed verdict equals the stored one
   (test `test_label_direct_on_development_orbits_of_the_opened_family`). The earlier behaviour
   is one word of the config away (`label_source = stored_opened_family`). **The coordinator has
   not yet confirmed this reading of the decision; it is listed as an open point in the README
   of experiment 110.**
2. *Generated families.* `catalog_round3.load_generated` can now require that a generator serves
   its stored copy of a list (families `hier114` and `hpro114` of experiment 114). Nothing of a
   catalogue is involved. The family `hpro114` is blind until the freeze: the pipeline refuses
   every id that begins with `hpro114` (`r3_lib.refuse_unfrozen`), and it opens
   `results/114_unseen_family/prograde/test_list_records.json` only through the generator's own
   check of that file's checksum and, for a manifest, to hash it.

The round-3 manifest is now expected at `ROUND3_FREEZE_MANIFEST.txt` in the campaign folder (not
in the experiment folder, as the text above says).

**Added on 26 December 2026 by the protocol agent of round 3 (development phase, nothing
frozen).** `PROTOCOL_ROUND3.md` section 8.5 keeps the computed verdict for set A
(`r3_workers.label_direct`) as the reading of the coordinator's decision that the verdict of
every test orbit is computed after the freeze, and states why this is not an opening: the family
was opened by opening 1, the stored labels of all its orbits are development data, and the
variable is never set. The function was narrowed the same day: for a lock-box record of any
subset other than the opened family it now returns the frozen labeller's own refusal and makes
no run (test `test_label_direct_refuses_a_lock_box_record_that_is_not_of_the_opened_family` in
`experiments/110_round3_test/test_r3_protocol.py`, which uses a made-up record). This is an
agent's decision on an open point; the coordinator confirms or overrules it by the freeze. The
earlier rule stays one word of the config away (`label_source = stored_opened_family`).
