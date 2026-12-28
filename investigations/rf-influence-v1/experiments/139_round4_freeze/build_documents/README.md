# The sources from which `PROTOCOL_ROUND4.md` and `ROUND4_FREEZE_NOTES.md` are built

*28 December 2026. Put here by an AI research agent (task label `freeze-repair`) for the coordinator. Not reviewed. Nothing here is a test result, and no stage of the pipeline reads this folder. Paths are relative to the campaign folder `investigations/rf-influence-v1/`.*

Both documents were written as parts and assembled by a script, in the scratch folders of their writers (tasks `protocol-writer` and `notes-writer`, 27 December 2026). The repair after the four reviews edited the parts and copied them here, so that a restart of the machine does not clear them. The two documents in the campaign folder are the outputs of the two scripts of this folder.

| File | What it is |
|---|---|
| `protocol/part1.md` to `part4.md` | sections 1 to 16 of the protocol, written by hand |
| `protocol/part5.md` | Appendix B of the protocol, written by hand |
| `protocol/build_protocol.py` | assembles the protocol; generates Appendix A from `experiments/137_round4_test/config_round4.json` and Appendix C from `r4_sentences.py`, from the constant `N1_VOID` of `r4_conclude.py` and from two entries of the config |
| `notes/part0.md`, `part2a.md`, `part2b.md`, `part3.md` to `part7.md` | the freeze notes, written by hand; text between the marks of a quotation is compared with the lock or the design by the script, letter for letter |
| `notes/additional.json` | the files of section 6.2 and of section 6.3 of the notes, by group |
| `notes/build.py` | assembles the notes; fills the checksums of files as they stand on disk; checks the quotations, the identifiers that the text names, the words that the campaign does not use, and every 64-digit string |
| `open_points.md` | the 18 points that were open at the build of the repair (00:17 GMT on 28 December 2026), each with the decision of `LOGBOOK.md` entry 34 that closed it; both scripts put it into their document (protocol section 13.7; the header of the notes) |
| `check_repair.py` | the scan that the repair ran on both documents (excluded words, sentences with "regular" and without a horizon, section references, 64-digit strings, number tokens that the first builds did not hold); it compares with the first builds of both documents in the folder `before/` |
| `before/PROTOCOL_ROUND4.md`, `before/ROUND4_FREEZE_NOTES.md` | the first builds of both documents, as the four reviews read them (SHA-256 beginning `fe057c5b8429` and `647f2d73fee1`); kept so that a paragraph that the repair replaced (protocol section 5.2, the gate table with the counts of all five criteria; section 16, three paragraphs on pattern F) can be read and restored if the coordinator decides so |

**To build again**, from the campaign folder, with `RFI_UNSEAL_LOCKBOX` not set:

```
export PYTHONDONTWRITEBYTECODE=1
.env/bin/python -B experiments/139_round4_freeze/build_documents/protocol/build_protocol.py            # add --check to compare without writing
.env/bin/python -B experiments/139_round4_freeze/build_documents/notes/build.py ROUND4_FREEZE_NOTES.md   # exit code 1 and a list if a check fails
```

Neither script opens a list, a label file, a pilot record or a ladder file, and neither starts a stage. The notes script forms the SHA-256 of the files that sections 6.1 to 6.3 of the notes list, among them the five test lists, their label files and six pilot result files: it reads their bytes for the checksum and parses and prints nothing of them. It also prints the time of the build into the notes, so two builds differ in that time.

**When to build again before the freeze.** After any change of `config_round4.json` (Appendix A; the checksums in the notes), of `r4_sentences.py` or of `N1_VOID` (Appendix C; the test `test_the_fixed_sentences_stand_in_appendix_c_of_the_protocol_letter_for_letter` fails until then), of a file that the notes list with its checksum, of a part file, or of `open_points.md`. The protocol is built first: the notes give no checksum for it, and it gives none for the notes.

**After `LOGBOOK.md` entry 34** (28 December 2026, 00:21 GMT), which closed the 18 points: an AI research agent (task label `close-points`) replaced `open_points.md` by the 18 points with their decisions, brought the sentences of the parts that named an open point to the decisions (the rules of points 7, 10 and 12 stand in protocol sections 4.4, 13.3, 13.4 and 13.6), added the rows of entry 34 to Appendix B and to section 2.5 of the notes, rewrote section 6.3 of the notes (the files of entry 34, point 17; one file added to `notes/additional.json` and to `notes/build.py`), wrote the outcome of the three repeated trials into protocol section 13.1 and notes row D1, and built both documents again. The copies of both documents as they stood before these edits (SHA-256 beginning `afb85e226a14` and `8e6623f9d3f7`) are in the scratch folder of that task and not in this folder; `check_repair.py` still compares with the first builds in `before/`.

**After `LOGBOOK.md` entry 35** (28 December 2026, 01:03 GMT), which decided the 12 findings of an agent that read those edits (task label `final-read`): an AI research agent (task label `close-points-2`) wrote the 11 decisions into the parts (protocol `part1.md`, `part4.md` and `part5.md`; notes `part0.md`, `part2a.md`, `part2b.md`, `part6.md` and `part7.md`), added one sentence to `open_points.md`, corrected one figure in `notes/build.py` (the 155 lines of the config-check output), and built both documents again. `notes/additional.json` and `protocol/build_protocol.py` were not changed. The copies of both documents as they stood before these edits (SHA-256 beginning `ee587f5e3d4a` and `02513558ebf6`) are in the scratch folder of that task and not in this folder. By entry 35, decision 10, no builder is run after the freeze: the notes script prints the time of its build, so a build after the freeze would change a file of the manifest.
