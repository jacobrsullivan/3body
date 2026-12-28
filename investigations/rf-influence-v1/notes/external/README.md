# Copies of material outside the campaign folder that the record cites

Copied on 25 December 2026 at 12:48 GMT (`notes/11_completeness_review.md`, finding 13). The
campaign's logbook and one note cite two items that lie in the parent repository and not in the
campaign folder `investigations/rf-influence-v1`. A reader who receives the campaign folder
alone would not have them. They are copied here unchanged, byte for byte (`cp -p`, SHA-256
compared after the copy).

| Copy in this folder | Copied from (path from the campaign folder) | Cited in | Used for |
| --- | --- | --- | --- |
| `Three body regularity hypothesis.md` (48,189 bytes, 568 lines, file time 24 December 2026 14:59) | `../../reports/Three body regularity hypothesis.md` | `LOGBOOK.md` entry 0; `notes/04_red_team_design_review.md` | the page the campaign started from; its statement "154 of 154 and 971 of 971" is the starting point of the design |
| `Three body figure eight tables/figure_eight_tables.py` (9,567 bytes) and `Three body figure eight tables/figure_eight_tables.json` (16,203 bytes), both with file time 24 December 2026 14:58 | `../../research_notes/Three body figure eight tables/` (the whole folder: these two files) | `LOGBOOK.md` entry 2 | Fourier tables of the figure-eight orbit; the logbook's "14 terms for 1e-6" refers to them |

SHA-256 of the copies, equal to the originals at the time of the copy:

```
f308b67512ee7fe690d9729315eb140ead3aea410c1c062655905618430d37b5  Three body regularity hypothesis.md
4b8b242276e693dfa0da2f35f220812321c6ca81218c8efec8fa6e3ac5eabc2f  Three body figure eight tables/figure_eight_tables.py
a4a08fe727e5aed3dc2b40fa76a562d6f47504ba9ad5bf138cbdf5681423c333  Three body figure eight tables/figure_eight_tables.json
```

Things to know.

- **State of the originals.** At the time of the copy both originals were untracked files of
  the parent repository's worktree (branch `demo/wp1-wp4-efficacy-v1`, commit `5835f650`;
  read with `git status`, which changes nothing). No commit holds them, so these copies and the
  checksums above are the only fixed record of the versions the campaign cites.
- **The copies are records, not campaign text.** They were written before the campaign and
  outside its wording rules. The first file uses "stable" without qualification, "regular
  forever" and "proven" in places; the campaign's own documents do not
  (`PROTOCOL.md` section 8, "Wording"). Nothing in them is a result of this campaign.
- **Do not run the script from here without need.** `figure_eight_tables.py` writes
  `figure_eight_tables.json` beside itself, so a run would replace the copied table. It was not
  run for this copy.
- **Not copied.** `../../pytest.ini` (the campaign folder now has its own `pytest.ini`) and
  Julia with its packages, which the README of experiment 031 needs and which lie outside the
  folder and outside `.env/` (`notes/11_completeness_review.md`, findings 9 and 13).
