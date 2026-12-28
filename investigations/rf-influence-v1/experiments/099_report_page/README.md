# Experiment 099: the owner's report page

`build.py` writes one self-contained HTML page (`index.html` beside the script): first the
result of the round-4 test from `REPORT_round4_result.md`, then the result of the round-3 test
from `REPORT_round3.md`, then the report of 25 December 2026 from `REPORT.md`. The page loads
nothing from outside: no font, script, image or stylesheet. The only address in it is the
hyperlink in the footer.

Run from the investigation root with a Python that has the `markdown` package:

    python -B experiments/099_report_page/build.py

The page of 28 December was built with `markdown` 3.11.4 under Python 3.13; with that version
the script of 27 December, unchanged, gave the page of 27 December, 21:15 GMT, byte for byte.
The script prints the size of the page in
bytes, the number of sections of each part, the number of checks of the round-4 part, the
number of facts of the result file that it compared with the files of the test, and the number
of words of the result. It only writes `index.html`; it sends the page nowhere. It reads, and
never writes, files under `results/137_round4_test/`, `results/141_round4_recompute/` (since
the update of 28 December, 12:24 GMT, also `results/141_round4_recompute/parts_c_d/test_run/`)
and `results/110_round3_test/`, the frozen config of the round-4 test and the freeze manifest.

## What the page holds (version of 28 December 2026, with the result of round 4)

1. **Header.** The title and the note of `REPORT.md`, and the line "Updated 28 December 2026
   with the result of round 4, the last round of the campaign. The test is finished, and an
   independent recomputation agrees. One registered part of that recomputation was run late,
   after the result was known; with it no bar changed its outcome. On the one family tested
   that the rule was not built on,
   the quasi-satellite set, the rule did not meet its registered size bar, in either of its
   two forms; the campaign names no rule. One planned set, N1, was not run; the registered
   sentence in the result says why. For the owner's question: the campaign
   found no quantity that says which orbits stay "regular forever". Nothing measured in any
   round shows "regular forever". What stays the owner's decision is listed in the result. The
   result of the round-3 test and the report of 25 December follow it."
2. **Navigation.** Three rows: the sections of the round-4 result first, then the sections of
   the round-3 part, then the sections of the report of 25 December. A section heading with a
   colon is named in the row by its first half.
3. **The round-4 part**, from `REPORT_round4_result.md`, shown whole and unchanged as the
   first part of the page, in the place where the interim status after the pilots stood. Above
   its heading stands "Result of the round-4 test, 28 December 2026"; under the heading stands
   the result line of the file ("Result of 28 December 2026, HH:MM GMT. The round-4 test is
   finished; an independent recomputation agrees."), then the note of the file, then its nine
   sections (ids that begin with `r4-`), then one line that names the file and says where the
   two earlier statuses are kept. The registered sentences of the file are markdown quotations
   and get the blockquote of the page. The part uses the classes that the page already had;
   the style sheet is unchanged. The interim status after the pilots
   (`REPORT_round4_status_pilots.md`) and the one of 17:57 GMT of 27 December
   (`REPORT_round4_status.md`) are no longer read into the page; both files stay in the
   campaign folder unchanged, and the script only compares their checksums with the recorded
   ones (the first is a line of `ROUND4_FREEZE_MANIFEST.txt`; the second stands in
   `LOGBOOK.md`, entry 28). The full report of round 4, `REPORT_round4.md`, is named in the
   result file and is not shown on the page.
4. **The round-3 part**, from `REPORT_round3.md`. Every sentence of that report is on the
   page and none is changed. Section 1 ("The result") stands first, with its paragraphs in
   this order: what was asked; the fixed sentence of the frozen script; a table of the seven
   verdicts; what the result shows; what it does not show; what it means for the owner's
   question. The two paragraphs that define the words ("What was tested", "Words of this
   sentence") stand beside these on a wide screen, and before the sentence and before the
   table on a narrow one. Then:
   - the exploratory figure `results/110_round3_test/exploratory/fig_predicted_vs_measured_light.svg`
     and `..._dark.svg`, both placed inline; the style sheet shows the one that matches the
     colour scheme. Above it stand the words "Exploratory figure; it decides nothing."; the
     caption is the paragraph "Caption." of section E4 of
     `results/110_round3_test/exploratory/README.md`; the table view is
     `fig_predicted_vs_measured_table.csv` (512 rows, no orbit id), folded;
   - one line that says where the interim status is kept (`REPORT_round3_status.md`, no
     longer shown) and that the order of section 1 differs from the report;
   - the note and the paragraph "How to read this report" of `REPORT_round3.md`;
   - the rest of section 1 (how to read the table, the table of bars, three things the table
     does not show), then "Terms", sections 2 to 7 and the two appendices. The six frozen
     reports of Appendix B are folded, one block per set; a click opens a block.
5. **The report of 25 December**, as `REPORT.md` has it from its heading "Rounds 1 and 2:
   the report of 25 December 2026" on, with the figure of the 141 linearly stable sampled
   orbits of the sealed family (linear margin and twist reach S2 against the measured radius,
   from `results/080_lockbox/liliao_large__nonhier135445/analysis/orbit_table.csv`). The short
   section on round 3 that stands at the head of `REPORT.md` since 27 December is not shown:
   the page gives the full result in its place. Nor is the short section on round 4 that
   stands above it since 28 December: the page gives `REPORT_round4_result.md` in its place.
   The script checks that this section is there once and first, and that it quotes the
   registered combination sentence and gives the registered words of sets N2 and N3.

The table of the seven verdicts is the one thing the page adds to the text of the report. Its
rows (set, orbits counted, verdict) are read from the table of bars in section 1 of
`REPORT_round3.md`. The build stops unless the verdicts equal those of
`results/110_round3_test/test_run/r3_conclusion.json` and the fixed sentence in the report
equals the sentence of that file word for word.

## Rules the script enforces

- The page must not hold a full id of a test orbit of round 3 (such ids may be written only
  under `results/110_round3_test/`). The build stops if a string of the form of such an id is
  found. The figure files and its table hold none.
- The page must load nothing: the build stops on a `<link>`, a `src=`, an `@import` or a
  `url(http...)`, or on any link out of the page other than the footer hyperlink.
- The `<title>` stays "Three-body regular region: campaign report" and the document starts
  with `<!DOCTYPE html>`.
- A table made from markdown sits in its own scrolling container, so a wide table never
  widens the page. On a screen narrower than 600 px a table is shown as one block per row.
- The result file of round 4 (`REPORT_round4_result.md`) must begin with a title that starts
  "Round 4, result", then the result line in the form given above, then a note in italics,
  then the section "In short"; its text after the note must have 900 to 1,400 words. The build
  stops otherwise. It also stops if one of the two earlier status files is missing or differs
  from its recorded checksum.
- The wording rules (function `wording`): the word "forever" only inside "regular forever",
  the owner's words; "stable" and "unstable" only after "linearly"; none of "proves",
  "proved", "proof", "validated", "confirmed", "works", "mostly", "largely", "partly",
  "published", "discover" and words like them; "novelty" only in "no claim of novelty is
  made". For the result a second function, `wording_result`, excludes words that grade a
  missed bar ("nearly", "almost", "narrowly", "barely", "just missed", "only just", "near
  miss", "small margin", "close to", "marginal"): a bar is met, not met, not decided or not
  testable. Both are checked on the result file, on the text of the part as built, on the
  header line and on the first sentences of the description; `wording` also on the navigation
  row.
- **Seventeen facts of the result file against the files of the test** (list `R4FACTS`; the
  build stops if one differs). The four quotation blocks are the registered sentences of
  `results/137_round4_test/test_run/r4_conclusion.json`, letter for letter (the pattern
  sentence of form R, the combination sentence, the end of the trend sentence of the horizon
  part, its closing sentence); form V has the same pattern sentence; the words of the table
  are those of the conclusion file; the factors, medians, differences, counts and bars of the
  sections on the quasi-satellite set, the resonant set, the controls and the longer runs are
  those of the four analysis files, of the conclusion file and of the frozen config
  `experiments/137_round4_test/config_round4.json`, in the rounding of the text; the 375 lines
  of the freeze manifest; the three counts of
  `results/141_round4_recompute/test_run/comparison.md` (894, 1,299 and 611 compared, 0
  differing). Four facts were added with the repair of 28 December: the gloss of the mark for
  transfer (size bar and order bar on the quasi-satellite set, set N1 not run); a fact on the
  recomputation; that the full report named in the result file exists; and the check of the
  round-4 section of `REPORT.md` named above. Two of these four were rewritten with the update
  of 28 December, 12:24 GMT, because the text that they guard changed (`LOGBOOK.md`, entries 43
  and 44). The fact on the recomputation asked for the sentence that one registered part was
  run by neither pass. It now asks for item 6 of "How the result was protected" as it stands
  (two halves; one registered part run late, after the result was known; no bar changed side;
  a recorded departure from the registered order; a pointer to the note), for three statements
  of the note (the late run was made after the result was known; the lines added to its script
  were read by no second agent; 204 orbits and 13 bars), and it compares them with the files of
  parts (c) and (d) of protocol 13.5 under
  `results/141_round4_recompute/parts_c_d/test_run/`: exit code 0 and no finding in
  `parts_c_d_conclusion.json`, no checksum check failed, the same pattern, mark, combination
  and named rule in its four columns, 204 orbits asked with a radius from both codes, none
  with a status that differs and none beyond T_text or T_own, 13 bars read for a verdict with
  each on the registered side, and empty lists of bars on the other side and of changed words
  in the four files `parts_c_d_<set>.json`. Since the repair of 28 December, 12:50 GMT, the
  fact asks for other words of the note, because the note was rewritten: the sentence on the
  204 orbits now gives the largest difference with the second program's own directions and
  its tolerance (0.27 % and 1.11 %, both compared with the files) and says that each of the
  13 bars "had the outcome that the test had given it", in the place of "stayed on its
  registered side", which the fact now excludes; the note must also say that the late step
  formed the bars with the arithmetic of the first recomputation program, name the 40
  linearly unstable orbits (compared with the files) and say that item 4 speaks of the test
  run; and item 4 must read "Every stage was started once; the test run had no deviation."
  The fact on the full report now asks for "the
  record is `LOGBOOK.md`, entries 42 to 44" where it asked for "entry 42". Before the facts
  the script also compares the checksum of `PARTS_C_D_REPORT.md` with the one that
  `LOGBOOK.md`, entry 44, holds. The fact on the table now asks that the word of bar C
  stand in the column of the revised form alone, and the fact on the linearly unstable orbits
  that the 8 such orbits of the quasi-satellite set are those that enter no verdict. Before
  that the script compares the checksum of the conclusion file and of the
  comparison file with the ones that `LOGBOOK.md`, entry 42, holds, and the checksums of the
  analysis files with those in the conclusion file.
- **Twenty-two checks of the round-4 part**, each with its name in the list `R4CHECKS`: the
  part is on the page once; it is the first part; the round-3 part and the report of
  25 December follow it whole; its heading says that it is the result of round 4; the result
  line stands before its first section; the header line says that the test is finished, that
  an independent recomputation agrees, that one registered part of it was run late, after
  the result was known (these words stand once in the header line and once in the
  description), that the rule did not meet its registered size bar on the one family it was
  not built on, that the campaign names no rule, and what this means for
  the owner's question; the part is the result file and the page names its file; neither
  earlier status is shown (not its line, not a heading or a section id of its own), and the
  page says where both are kept; both earlier status files have their recorded checksums; the
  result file is on no freeze manifest; the words of the part are those of the result file,
  all of them and in its order; each registered sentence stands in a quotation block of the
  part, and the part has no other; the seventeen facts; the wording rules; the header line,
  the description and the part say that nothing measured in any round shows "regular
  forever"; the family of set N1 is named in the registered sentence, in the table row of the
  set and in the gloss of N1, and nowhere else in the part, the header line or the first half
  of the description;
  the navigation row; no id of a round-4 orbit (list, pilot or stand-in) anywhere on the page;
  both colour schemes declared and no colour or style of the part's own; every table in a
  scrolling container; no link and nothing loaded; the number of words.

## History

- 25 December 2026: the page created for the project owner was built with this script from
  `REPORT.md` alone.
- 26 December 2026: the script also read `REPORT_round3_status.md` (interim status of round 3,
  development phase) and placed it before the report of 25 December, with two figures drawn
  from `results/118_cap_judge/orbit_radii.csv`, `results/113_lagrange_dev/dev_orbit_table.csv`,
  `results/113_lagrange_dev/repair.json` and `results/116_hier_dev/dev_orbit_table.csv`. The
  page was updated with that version (version `1798269103-8360`).
- 27 December 2026, morning (built locally, then used by the coordinator for the owner's page):
  - the first part of the page is the result of the round-3 test, as described above;
  - the interim status and its two development figures are no longer read or shown; the code
    that drew them is removed from the script;
  - the header line and the description in the `claude:search` meta element name the result
    of the round-3 test;
  - `REPORT.md` changed on 27 December (a section on round 3 at its head, a heading above
    the report of 25 December, and one marked sentence in section 7, item 2). The script
    reads the new layout. The lede of the report of 25 December, until now in the header,
    stands under the heading "Rounds 1 and 2: the report of 25 December 2026", where
    `REPORT.md` has it;
  - the headings of both reports are one level lower than in their files (the two reports are
    parts of one page); the ids of the sections of the report of 25 December are unchanged,
    those of the round-3 part begin with `r3-`;
  - the link to a remote font (Google Fonts) is removed: the page used to ask for the fonts
    Inter and Outfit and now uses them only where they are installed, and the system font
    otherwise;
  - one stray `</div>` that the earlier script wrote after each folded data table is no
    longer written.
- 27 December 2026, evening (this version; built locally; the coordinator decides when the
  owner's page is updated with it):
  - the first part of the page is the interim status of round 4 from
    `REPORT_round4_status.md`, as described above; the round-3 part and the report of
    25 December follow it, byte for byte as the version before had them (compared with the
    page of that version: the two parts, the style sheet, both scripts, the footer and the
    two earlier navigation rows are equal);
  - the header line, the first sentences of the description in the `claude:search` meta
    element and a first navigation row name the interim status;
  - the round-3 part is no longer the first part, so the style sheet gives it the upper
    border and the distance that every later part has; no rule of the style sheet changed;
  - the checks of the round-4 part were added; every earlier check is unchanged.
- 27 December 2026, about 18:00 GMT (built locally; the coordinator decides when the owner's
  page is updated with it):
  - `REPORT_round4_status.md` was rewritten after two checks of it by other agents (one of
    its facts against the record, one of its wording and of what a reader would conclude);
    the page shows the new text. One of its section headings changed, and with it one id
    and one link of the first navigation row;
  - the header line also says that no decision of the owner is needed for the round to go
    on. Nothing else of `build.py` changed: every check and the bound of 1,400 words are as
    they were.
- 27 December 2026, about 20:50 GMT, after the pilots (built locally; the coordinator decides
  when the owner's page is updated with it):
  - the first part of the page is the interim status after the pilots,
    `REPORT_round4_status_pilots.md`, in the place where the interim status of 17:57 GMT
    stood. `REPORT_round4_status.md` is no longer shown; the file is unchanged (its checksum
    stands in `LOGBOOK.md`, entry 28) and the script compares it with that checksum;
  - the header line, the first sentences of the description in the `claude:search` meta
    element, the line above the heading of the part and the line under the part were
    rewritten for the new status; the first navigation row keeps its label and has the
    sections of the new file;
  - three checks were added to `R4CHECKS` (the part is the new file; the earlier status is no
    longer shown; the earlier file has its checksum), and the check of the header line reads
    the new sentence. The wording rules, the bound of 900 to 1,400 words and every other check
    are as they were. `build.py` now imports `hashlib`;
  - from the round-3 part to the end of the file the page is byte for byte the page of
    18:00 GMT (724,565 bytes), and so are the style sheet, both scripts and the two later
    navigation rows.
- 27 December 2026, about 21:15 GMT, repair of the status after the pilots (built locally; the
  coordinator decides when the owner's page is updated with it):
  - `REPORT_round4_status_pilots.md` was rewritten after two checks of it by other agents (one
    of its facts against the record, one of its wording and of what a reader would conclude);
    the page shows the new text. One section heading changed ("What the pilots of the other
    two sets gave"), and with it one id and one link of the first navigation row;
  - the status line, the header line and the description now say "no predicted radius has been
    compared with a measurement on any round-4 orbit" where they said "no prediction": the
    status reports one pilot count on linearly unstable orbits that stands beside what the
    rule expects for such orbits, so the wider sentence did not hold. The pattern `R4LINE`,
    the check of the header line and its name in `R4CHECKS` read the new sentence;
  - the header line gives the reason why the horseshoe set is not run and says that the
    status lists what stays the owner's decision;
  - nothing else of `build.py` changed: the wording rules, the bound of 900 to 1,400 words and
    every other check are as they were. From the round-3 part to the end of the file the page
    is byte for byte the page of 20:50 GMT (724,565 bytes).
- 28 December 2026, 08:30 GMT, the result of round 4 (built locally; the coordinator
  decides when the owner's page is updated with it):
  - the first part of the page is the result of the round-4 test, `REPORT_round4_result.md`,
    a new file, in the place where the interim status after the pilots stood.
    `REPORT_round4_status_pilots.md` is no longer shown; the file is unchanged (it is a line
    of `ROUND4_FREEZE_MANIFEST.txt`) and the script compares it with that checksum, as it
    does `REPORT_round4_status.md` with the checksum of `LOGBOOK.md`, entry 28;
  - the header line, the first sentences of the description in the `claude:search` meta
    element, the line above the heading of the part, the line under the part and the label
    and links of the first navigation row were rewritten for the result. The id of the part
    is `round-4-result` (it was `round-4-status`), the id of its line `r4-result-line`;
  - the checks of the round-4 part were rewritten for the result file (21 in `R4CHECKS`), the
    13 facts of `R4FACTS` and the function `wording_result` were added, as described above.
    The function `wording`, the bound of 900 to 1,400 words and every check of the round-3
    part and of the report of 25 December are as they were;
  - from the round-3 part to the end of the file the page is byte for byte the page of
    27 December, 21:15 GMT (724,565 bytes), and so are the style sheet, both scripts and the
    two later navigation rows;
  - the Python environment that built the earlier pages (a scratch folder) had lost its
    `markdown` package to the clean-up of the temporary folder; the page was built with a new
    environment holding `markdown` 3.11.4, the version of the earlier builds, after the
    unchanged script had given the page of 21:15 GMT byte for byte with it.
- 28 December 2026, 09:06 GMT, repair of the result after three checks (built locally; the
  coordinator decides when the owner's page is updated with it):
  - `REPORT_round4_result.md` was repaired after three checks by other agents (one of the
    facts of the full report, one of the facts of the result file and of the page, one of
    what a reader would conclude and of statements that say more or less than was measured).
    No number of the file changed. The file now has nine sections: the section "What the
    campaign has shown" went into "In short", which now also names the registered result of
    rounds 1 and 2. The table gives the word of bar C in the column of the revised form
    alone. The result names the part of the registered recomputation that was run by neither
    pass, says why the bar on linearly unstable orbits was not testable on the
    quasi-satellite set, and no longer says that the full report is being written;
  - the header line and the description no longer give a reason, in words of their own, why
    set N1 was not run: they point to the registered sentence. The header line says "size
    bar". The description no longer says of round 3 that the owner's question stays open; it
    says that whether the rule carries to other families was not decided in round 3;
  - `REPORT.md` has a short section on round 4 at its head since 08:36 GMT. The script of
    08:30 GMT stopped on it; the script now splits it off, checks it as described above and
    does not show it;
  - `R4FACTS` has 17 facts and `R4CHECKS` 22 checks, as described above. The function
    `wording`, the function `wording_result`, the bound of 900 to 1,400 words and every check
    of the round-3 part and of the report of 25 December are as they were;
  - from the round-3 part to the end of the file the page is byte for byte the page of
    08:30 GMT (724,565 bytes), and so are the style sheet, both scripts and the two later
    navigation rows;
  - built with the scratch environment of 08:30 GMT (`markdown` 3.11.4, Python 3.13).
- 28 December 2026, 12:24 GMT (this entry gave 12:25 until the repair below; the result file was last written at 12:23 and the page built at 12:24), update after `LOGBOOK.md` entries 43 and 44 (built locally; the
  coordinator decides when the owner's page is updated with it):
  - entry 43 records that one registered part of the independent recomputation (parts (c) and
    (d) of protocol 13.5) had been run by neither pass when the result was called final;
    entry 44 records that it was run late, after the result was known, with no bar on the
    other side. `REPORT_round4_result.md` was brought up to date: item 6 of "How the result
    was protected" was rewritten, the note at its head names entries 24 to 44, the late run,
    who ran it and what of its script was read by no second agent, and "Where to read more"
    names entries 42 to 44. No number of the result changed;
  - the result file stood at 1,398 of 1,400 words; the new item 6 is 20 words longer than the
    old one (55 against 35) and "Where to read more" 2 words longer. Two sentences and one
    bracketed term, 21 words in all, were cut to keep the bound: "Round 4
    was the last round; whether anything follows is your decision." at the end of the first
    paragraph of "In short" (the section "What stays your decision" says both); "(the
    freeze)" in item 2 of "How the result was protected"; and "The limit is part of both
    forms." in the third item of "Limits". The result now has 1,399 words. The numbers of the
    late run other than the 204 orbits and the 13 bars are not on the page; they stand in
    `REPORT_round4.md`, section 3.8;
  - two facts of `R4FACTS` were rewritten for the changed text, as described above; the
    script reads the files of parts (c) and (d) and compares the checksum of their report
    with `LOGBOOK.md`, entry 44. `R4FACTS` still has 17 facts and `R4CHECKS` 22 checks. The
    header line, the description, the result line, the functions `wording` and
    `wording_result`, the bound of 900 to 1,400 words and every check of the round-3 part and
    of the report of 25 December are as they were;
  - `REPORT.md` changed in its round-4 section only (the sentences on the recomputation, and
    a paragraph "The campaign in short" at its end); that section is not shown on the page;
  - from the round-3 part to the end of the file the page is byte for byte the page of
    09:06 GMT (724,565 bytes), and so are the style sheet, both scripts, the header and the
    navigation;
  - built with the scratch environment of 08:30 GMT (`markdown` 3.11.4, Python 3.13).
- 28 December 2026, 12:50 GMT, repair after two checks of the update (built locally; the
  coordinator decides when the owner's page is updated with it):
  - two further AI agents checked the update of 12:24 GMT (one the facts against the record,
    one the wording and what a reader would take from it; 31 findings). One more agent read
    each finding against the record and repaired the texts;
  - `REPORT_round4_result.md`: the note at its head was rewritten. It now says what the late
    step compares (the rule's radii with those of a second prediction program with its own
    directions, sealed before the measurements) and gives the largest difference (0.27 %,
    where 1.11 % is allowed); it says "had the outcome that the test had given it" where it
    said "stayed on its registered side"; it says that the late step formed the bars with the
    arithmetic of the first recomputation program, who changed the script of the late run,
    what was changed and that this agent knew the main result; and it says how items 4 and 6
    stand to each other. Item 4 of "How the result was protected" reads "Every stage was
    started once; the test run had no deviation." where it read "Every stage was started
    once, and no deviation occurred." Item 4 gained two words, so one word of the pointer at
    the end of item 6 was cut ("see note above" where it read "see the note above"); the
    script asks for item 6 as it now reads. The time of the result line was set to 12:50 GMT, the
    time of this repair (it was 09:06 GMT). No number of the result changed. The result has
    1,400 words after its note (bound 900 to 1,400); the note, which the script does not
    count, has about 495 words (it had about 290);
  - the header line and the description gained one sentence: "One registered part of that
    recomputation was run late, after the result was known; with it no bar changed its
    outcome." The check of the header line asks for it;
  - the fact on the recomputation was changed as described above. `R4FACTS` still has 17
    facts and `R4CHECKS` 22 checks. The pattern of the result line, the functions `wording`
    and `wording_result`, the bound of 900 to 1,400 words and every check of the round-3 part
    and of the report of 25 December are as they were;
  - `REPORT.md` changed in its round-4 section only (the account of the late step is now a
    paragraph of its own, with the 3,468 cells described as values handed to the second
    program; "The campaign in short" was rewritten); that section is not shown on the page;
  - from the round-3 part to the end of the file the page is byte for byte the page of
    12:24 GMT (724,565 bytes), and so are the style sheet, both scripts and the navigation;
    the header differs by the one sentence, and the description by the same sentence;
  - built with the scratch environment of 08:30 GMT (`markdown` 3.11.4, Python 3.13).
