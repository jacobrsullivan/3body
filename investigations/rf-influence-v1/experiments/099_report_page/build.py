import re, markdown, pathlib, sys, html as H, json, math, csv, hashlib
S = pathlib.Path(__file__).parent
ROOT = pathlib.Path(__file__).resolve().parents[2]
md = (ROOT / "REPORT.md").read_text()
title, rest = md.split("\n", 1)
title = title[2:].strip()
rest = rest.lstrip()
note, rest = rest.split("\n", 1)
rest = rest.lstrip()
# every table that comes from markdown is put in its own scrolling container
conv = lambda t: markdown.markdown(t, extensions=["tables", "sane_lists"]).replace("<table>", '<div class="scroll"><table class="stack">').replace("</table>", "</table></div>")
# Since 27 December 2026 REPORT.md opens with a short section on round 3 and then holds the report
# of 25 December under its own heading. The page shows the full result of round 3 from
# REPORT_round3.md in the place of that short section (see "round 3" below), and the report of
# 25 December from its heading on, as REPORT.md has it.
# Since 28 December 2026 REPORT.md opens with a short section on round 4, above the one on round 3. It is not shown
# either: the page gives REPORT_round4_result.md in its place (see "round 4" below). The build only checks that the
# section is there once, that it stands first, and that it gives the same registered combination sentence and the same
# words for sets N2 and N3 as the conclusion file of the frozen test (the check is made further down, with R4FACTS).
H_R4TOP = re.findall(r"(?m)^## Round 4\b.*$", rest)
H_FRONT = re.findall(r"(?m)^## Round 3\b.*$", rest)
H_OLD = re.findall(r"(?m)^## Rounds 1 and 2: the report of 25 December 2026$", rest)
assert len(H_R4TOP) == 1 and len(H_FRONT) == 1 and len(H_OLD) == 1 and rest.startswith(H_R4TOP[0]), (H_R4TOP, H_FRONT, H_OLD)
r4top, rest = rest.split(H_FRONT[0] + "\n", 1)
rest = H_FRONT[0] + "\n" + rest
assert rest.startswith(H_FRONT[0]) and H_OLD[0] not in r4top
front, rest = rest.split(H_OLD[0] + "\n", 1)
old_title = H_OLD[0][3:].strip()
rest = rest.lstrip()

# ---------------------------------------------------------------- round 4: the result of the test (28 December 2026)
# Since 28 December 2026 the first part of the page is REPORT_round4_result.md, shown whole and unchanged above the
# result of round 3. It is the result of the round-4 test: the test is finished and an independent recomputation agrees
# (LOGBOOK.md, entry 42; entries 43 and 44 for the part of the recomputation that was run late, after the result was
# known). It stands in the place of the interim status after the pilots, REPORT_round4_status_pilots.md,
# which is no longer read into the page, as the status of 17:57 GMT of 27 December, REPORT_round4_status.md, has not been
# since the pilots. Both files stay in the campaign folder, and the build stops if one of them differs from its recorded
# checksum (the first stands on ROUND4_FREEZE_MANIFEST.txt, the second in LOGBOOK.md, entry 28). The build also stops
# unless the new file carries the result line, keeps the wording rules of the campaign (functions wording and
# wording_result below), has 900 to 1,400 words after its note, and agrees with the conclusion and analysis files of
# the frozen test in every registered sentence, word and number that the checks further down name. Those files are
# only read.
R4FILE, R4PILOTS, R4OLD = "REPORT_round4_result.md", "REPORT_round4_status_pilots.md", "REPORT_round4_status.md"
R4OLD_SHA = "19fc52c41435fcf540985ef72fe7c2794c09271537e0f5759c59fc4a862c2bb2"
R4PILOTS_SHA = "31335b59491b630d2abdc39c055875b3669ad0a3d630705e86860cd98d95d663"
r4old_md = (ROOT / R4OLD).read_text()
r4pilots_md = (ROOT / R4PILOTS).read_text()
assert hashlib.sha256((ROOT / R4OLD).read_bytes()).hexdigest() == R4OLD_SHA, R4OLD + " is not the file of 17:57 GMT"
assert hashlib.sha256((ROOT / R4PILOTS).read_bytes()).hexdigest() == R4PILOTS_SHA, R4PILOTS + " is not the file on the freeze manifest"
r4md = (ROOT / R4FILE).read_text()
r4title, r4rest = r4md.split("\n", 1)
assert r4title.startswith("# Round 4, result"), r4title
r4title = r4title[2:].strip()
r4parts = r4rest.strip().split("\n\n", 2)
assert len(r4parts) == 3, len(r4parts)
r4line, r4note, r4body = r4parts
R4LINE = r"Result of 28 December 2026, [0-2]\d:[0-5]\d GMT\. The round-4 test is finished; an independent recomputation agrees\."
R4OLDLINE = "Interim: nothing has been measured on a round-4 test family."      # the line of the status of 17:57 GMT, not on the page
R4PILOTSLINE = "Interim: the pilots have ended; no test has been run"            # the line of the status after the pilots, not on the page
assert R4OLDLINE in r4old_md and R4OLDLINE not in r4md and R4PILOTSLINE in r4pilots_md and R4PILOTSLINE not in r4md
assert re.fullmatch(R4LINE, r4line), r4line
assert r4note.startswith("*Written by an AI research agent") and r4note.endswith("*") and "\n" not in r4note, r4note[:60]
assert r4body.startswith("## In short\n"), r4body[:40]
def nwords(s):                                       # words of a markdown text; the rule lines of a table are not counted
    return len([w for w in re.sub(r"\|[-| ]+\|", " ", s).replace("|", " ").split() if re.search(r"[A-Za-z0-9]", w)])
def wording(text):                                   # offences against the wording rules; an empty list when there is none
    low = text.lower().replace("\u201c", '"').replace("\u201d", '"').replace("&quot;", '"')
    bad = []
    # "forever" only as the owner's own words, in quotation marks: nothing measured is called so
    if "forever" in low.replace('"regular forever"', ""): bad.append("forever")
    # "linearly stable" and "linearly unstable", never the bare words; "stability" only as "linear stability"
    bad += re.findall(r"(?<!linearly )\b(?:un)?stable\b", low) + re.findall(r"(?<!linear )\b(?:in)?stability\b", low)
    for w in ("proves", "proved", "proven", "proof", "validat", "confirm", "works", "mostly", "largely", "partly", "publish",
              "discover", "breakthrough", "unprecedented", "pioneer", "groundbreaking", "first-ever", "never before"):
        if re.search(r"\b" + w, low): bad.append(w)
    if re.search(r"\bnovel", low.replace("no claim of novelty is made", "")): bad.append("novel")
    return bad
assert wording('"regular forever"; linearly stable; no claim of novelty is made') == []
assert wording("stable forever") == ["forever", "stable"] and wording("it works, mostly; a novel rule") == ["works", "mostly", "novel"]
def wording_result(text):                            # a bar is met, not met, not decided or not testable: no word that grades a miss
    low = text.lower()
    return [w for w in ("nearly", "almost", "narrowly", "barely", "just missed", "only just", "near miss", "small margin", "close to", "marginal")
            if re.search(r"\b" + w + r"\b", low)]
assert wording_result("missed by a small margin, nearly met") == ["nearly", "small margin"] and wording_result("the radii lay too close together") == []
assert wording(r4md) == [] and wording_result(r4md) == [], (wording(r4md), wording_result(r4md))
assert 900 <= nwords(r4body) <= 1400, nwords(r4body)
# ---------------------------------------------------------------- round 4: the result file against the files of the frozen test
# Every registered sentence, word and number of the result file that is named below is compared with the conclusion
# file of the frozen script, the four analysis files, the frozen config, the freeze manifest and the comparison file of
# the independent recomputation. The files are only read; the build stops if one fact differs, and names it. The number
# of facts is printed with the round-4 checks at the end.
R4T = ROOT / "results/137_round4_test/test_run"
R4C_SHA = "aad4cd18e62116f5a52798aabacb22fca732c6163f12527215a0b2d13aa34504"       # r4_conclusion.json, as LOGBOOK.md, entry 42, holds it
R4CMP_SHA = "203ff01763905bef92b8fb3d8788a90c6abac82e9f831837e958fc2523efe82f"     # comparison.md of the recomputation, as entry 42 holds it
R4PCD_SHA = "b38b1d9e8971490815c1afb37a0eadda4889a498275801bbc5994b0faa05f084"     # PARTS_C_D_REPORT.md, parts (c) and (d) of protocol 13.5, run late; as entry 44 holds it
sha = lambda f: hashlib.sha256(f.read_bytes()).hexdigest()
logbook = (ROOT / "LOGBOOK.md").read_text()
assert sha(R4T / "r4_conclusion.json") == R4C_SHA and R4C_SHA in logbook and R4CMP_SHA in logbook
c4 = json.loads((R4T / "r4_conclusion.json").read_text())
a4 = {}
for k4 in ("K", "U4", "N2", "N3"):
    f4 = R4T / k4 / "analysis" / f"r4_analysis_{k4}.json"
    assert sha(f4) == c4["analysis_files_sha256"][k4] and c4["analysis_files_sha256"][k4] in logbook, k4
    a4[k4] = json.loads(f4.read_text())
cfg4 = json.loads((ROOT / "experiments/137_round4_test/config_round4.json").read_text())["bars"]
cmpfile = ROOT / "results/141_round4_recompute/test_run/comparison.md"
assert sha(cmpfile) == R4CMP_SHA
cmp4 = dict(re.findall(r"(?m)^\| (number|count|word) \| (\d+ \| \d+) \| \d+ \|$", cmpfile.read_text()))
# Parts (c) and (d) of the recomputation (protocol 13.5) were run on 28 December 2026 after the result was known
# (LOGBOOK.md, entries 43 and 44). Their report must have the checksum of entry 44; their JSON files are read for the
# counts that the result file gives.
R4PCD = ROOT / "results/141_round4_recompute/parts_c_d/test_run"
assert sha(R4PCD / "PARTS_C_D_REPORT.md") == R4PCD_SHA and R4PCD_SHA in logbook
pcd = json.loads((R4PCD / "parts_c_d_conclusion.json").read_text())
pcds = {k4: json.loads((R4PCD / f"parts_c_d_{k4}.json").read_text()) for k4 in ("K", "U4", "N2", "N3")}
pcdrows = [r for d4 in pcds.values() for r in d4["d"]["rows"] if r["read_for_a_verdict_on_this_set"] is True]
manifest4 = [l for l in (ROOT / "ROUND4_FREEZE_MANIFEST.txt").read_text().split("\n") if l.strip()]
has = lambda t: r4md.count(t) >= 1
r4quotes = [" ".join(l[2:].strip() for l in q.split("\n")) for q in re.findall(r"(?m)^> .+(?:\n> .+)*", r4md)]
r4rows = {r[0]: r[1:] for r in ([x.strip().strip("*") for x in l.strip().strip("|").split("|")] for l in r4md.split("\n") if l.startswith("| "))}
N2f, N3f, hz = a4["N2"]["forms"], a4["N3"]["forms"], c4["horizon"]
ev = lambda f, bar, key: [e[key] for e in f[bar]["evaluations"]]
rng = lambda v: f"{min(v):+.3f} to {max(v):+.3f}"
pv = lambda k: a4[k]["no_verdict"]["paired_difference_V_minus_R"]["difference"]
wp = lambda w: f'{w["pairs_at_half_or_more"]} of {w["pairs"]}'
T1BAR = f'{10 ** cfg4["T1_abs_median_x_max"]:.2f}'
R4FACTS = [
    ("the four quotation blocks are the registered sentences of r4_conclusion.json, letter for letter: the pattern sentence of form R, the combination, the end of the trend sentence, the closing sentence of the horizon part",
     len(r4quotes) == 4 and r4quotes[0] == c4["patterns"]["R"]["sentence"] and r4quotes[1] == c4["combination"]["sentence"]
     and hz["H2"]["sentence"].endswith(": " + r4quotes[2]) and r4quotes[3] == hz["always_sentence"]),
    ("form V has the same pattern sentence, pattern F for both forms, the mark reached by neither, no rule named",
     c4["patterns"]["V"]["sentence"] == c4["patterns"]["R"]["sentence"].replace("form R", "form V") and [c4["patterns"][f]["letter"] for f in "RV"] == ["F", "F"]
     and not c4["mark"]["R"]["reached"] and not c4["mark"]["V"]["reached"] and c4["named_rule"] == "none" and has("the revised form, V, has the same sentence")),
    ("the table of words: header, five rows, and each word that of the conclusion file",
     list(r4rows) == ["Set", "Quasi-satellite set", "Resonant set", "Lagrange control", "Hierarchical control", "Horseshoe set"]
     and r4rows["Set"][1:] == ["Round-3 form", "Revised form"]
     and r4rows["Quasi-satellite set"][1:] == [c4["sets"]["N2"]["forms"][f]["word"] for f in "RV"] == ["not met", "not met"]
     and r4rows["Resonant set"][1:] == [c4["sets"]["N3"]["forms"][f]["word"] for f in "RV"]
     and r4rows["Lagrange control"][1:] == ["control as expected"] * 2 and c4["K"]["word"] == {"R": "met", "V": "met"} and "control as expected for form R, as expected for form V" in c4["K"]["sentence"]
     and r4rows["Hierarchical control"][1:] == ["(bar C compares the two forms)", "bar C met: right on more cases"] and c4["C"]["word"] == "met" and c4["C"]["set"] == "U4" and a4["U4"]["C"]["evaluations"][0]["difference"] > 0
     and r4rows["Horseshoe set"] == ["not run", "", ""] and c4["sets"]["N1"]["run"] is False and c4["sets"]["N1"]["why_not_run"] == "gate"),
    ("quasi-satellite set, size: the two factors, the bar as a factor, the five evaluations, 64 orbits, not met in all five",
     has(f'too small by a factor of {N2f["R"]["T1"]["factor"]:.2f} (round-3 form) and {N2f["V"]["T1"]["factor"]:.2f} (revised form)') and has(f"a factor of at most {T1BAR}")
     and has(f'(in log10: {rng(ev(N2f["R"], "T1", "m_low"))} and {rng(ev(N2f["V"], "T1", "m_low"))}; bar {cfg4["T1_abs_median_x_max"]})')
     and all(ev(N2f[f], "T1", "m_low") == ev(N2f[f], "T1", "m_high") and N2f[f]["T1"]["word"] == "not met" and N2f[f]["T1"]["side"] == "strict" and len(N2f[f]["T1"]["evaluations"]) == 5 for f in "RV")
     and a4["N2"]["counts"]["deciding_scored"] == 64 and has("the set's 64 orbits")),
    ("quasi-satellite set, order: could not be tested, spread and registered minimum, each with its factor",
     all(N2f[f]["T2"]["word"] == "could not be tested" and N2f[f]["T2"]["reason"] == "narrow" for f in "RV")
     and has(f'spread over {a4["N2"]["spread"]["s"]:.2f} in log10 (a factor of about {10 ** a4["N2"]["spread"]["s"]:.1f}); the registered minimum is {cfg4["T2_min_spread_decades"]} (about {10 ** cfg4["T2_min_spread_decades"]:.0f})')),
    ("quasi-satellite set, against the fit on the family's own parameters: behind, the two differences, the band",
     all(N2f[f]["T3"]["word"] == "behind" for f in "RV") and has(f'by {-ev(N2f["R"], "T3", "difference")[0]:.3f} and {-ev(N2f["V"], "T3", "difference")[0]:.3f} of the cases ("behind" starts at {N2f["R"]["T3"]["band"]})')),
    ("resonant set: size met with its two factors in all five evaluations, order not met with its two differences and the bar, behind with its two differences",
     all(N3f[f]["T1"]["word"] == "met" and N3f[f]["T1"]["side"] == "strict" and N3f[f]["T2"]["word"] == "not met" and N3f[f]["T3"]["word"] == "behind" for f in "RV")
     and has(f'had the registered size in all five evaluations: at the median the predicted radius was too small by a factor of {N3f["R"]["T1"]["factor"]:.2f} and {N3f["V"]["T1"]["factor"]:.2f} (bar {T1BAR})')
     and has(f'by {-ev(N3f["R"], "T2", "difference")[0]:.3f} and {-ev(N3f["V"], "T2", "difference")[0]:.3f} of the cases; the bar asks for at least {cfg4["T2_min_difference"]} more')
     and has(f'"behind" ({-ev(N3f["R"], "T3", "difference")[0]:.3f} and {-ev(N3f["V"], "T3", "difference")[0]:.3f})')),
    ("Lagrange control: the two medians and the bar",
     has(f'differed by {a4["K"]["control"]["R"]["evaluations"][0]["median_x"]:+.3f} and {a4["K"]["control"]["V"]["evaluations"][0]["median_x"]:+.3f} in log10 (bar {cfg4["K_abs_median_x_max"]:.2f})')),
    ("hierarchical control: the difference of bar C and its bar; the same difference on the three other sets, where no bar reads it",
     has(f'by {a4["U4"]["C"]["evaluations"][0]["difference"]:.3f} of the cases (bar C, {cfg4["C_min_difference"]}: met)') and pv("U4") == a4["U4"]["C"]["evaluations"][0]["difference"]
     and has(f'it was {pv("N2"):+.3f} (quasi-satellite), {pv("N3"):+.3f} (resonant) and {pv("K"):+.3f} (Lagrange)')),
    ("linearly unstable orbits: the three counts, the bar of a tenth, not testable on the quasi-satellite set with its printed count",
     [a4[k]["W"]["word"] for k in ("K", "U4", "N3", "N2")] == ["met", "met", "met", "not testable"] and cfg4["W_max_share"] == 0.1
     and has(f'({wp(a4["K"]["W"])}, {wp(a4["U4"]["W"])} and {wp(a4["N3"]["W"])})') and has(f'(printed there with no verdict: {wp(a4["N2"]["W"]["hierarchical"])})')
     and a4["N2"]["W"]["measured_orbits"] == 0 and has(f'all {a4["N2"]["W"]["hierarchical"]["measured_orbits"]} such orbits are of a kind left out of every verdict in advance')
     and "every linearly unstable orbit met in the list is a hierarchical member, and hierarchical members enter no verdict" in c4["W"]["N2"]["sentence"]),
    ("the longer runs: 48 orbits to 32,000 periods, the median change with its limit and its per cent, the two net losses",
     has(f'{hz["H1"]["n"]} orbits of the two test sets') and hz["families_entering"] == ["N2", "N3"] and {hz["conditions"][k]["final_horizon"] for k in ("N2", "N3")} == {32000} and has("to 32,000 periods")
     and has(f'was {hz["H1"]["M"]:+.3f} in log10 (about {round((1 - hz["H1"]["factor"]) * 100)} % smaller), inside the registered limit of {-cfg4["H1_min_median_change_dex"]}') and hz["H1"]["met"] is True
     and has(f'was {hz["H2"]["N1"]} between 2,000 and 8,000 periods and {hz["H2"]["N2"]} between 8,000 and 32,000')),
    ("how the result was protected: 375 lines of the freeze manifest; the three counts of the recomputation, none differing",
     len(manifest4) == 375 and has("375 files") and cmp4 == {"number": "894 | 0", "count": "1299 | 0", "word": "611 | 0"} and has("(894 numbers, 1,299 counts and 611 words compared: none differs)")),
    ("limits: the cap is the predicted radius on more than half of the scored orbits of both test sets, for both forms; its constant was tuned on 24 Lagrange orbits",
     all(2 * a4[k]["forms"][f]["cap_binds_orbits"] > a4[k]["counts"]["deciding_scored"] for k in ("N2", "N3") for f in "RV") and has("more than half of the orbits of both test sets")
     and "tuned on 24 elliptic Lagrange orbits" in c4["sentences_of_the_sets"]["N2"] and has("tuned on 24 Lagrange orbits")),
    ("the mark for transfer as the result file glosses it: size bar and order bar on the quasi-satellite set, with set N1 not run",
     has("the size bar and the order bar both met on the quasi-satellite set") and c4["sets"]["N1"]["run"] is False),
    ("the recomputation: the result file says that the two passes are two halves, that one registered part was run late, after the result was known, that no bar changed side and that this stays a recorded departure; item 4 speaks of the test run and the note says so; the files of that part give no finding, 204 orbits with no radius beyond a tolerance and no status that differs, the largest difference with the second program's own directions and its tolerance as the note gives them, 40 linearly unstable orbits, 13 bars read for a verdict, each with the outcome of the five registered evaluations, and the conclusion of the frozen script under both readings",
     has("These are two halves, not two full recomputations. One registered part of the check was run late, after the result was known: the second prediction program with its own directions, and every bar again with its radii. No bar changed side. This stays a recorded departure from the registered order (see note above).")
     and "run by neither" not in r4md and r4note.count("after the result was known") == 1 and "the lines added by that change were read by no second agent" in r4note
     and "On 204 orbits with a prediction no radius differed beyond its tolerance (with the second program's own directions the largest difference was "
         + f'{max(d4["c2_own_directions"]["largest_relative_difference"] for d4 in pcds.values()) * 100:.2f} %, where {max(d4["c2_own_directions"]["T_own"] for d4 in pcds.values()) * 100:.2f} % is allowed), '
         + "and each of the 13 bars read for a verdict had the outcome that the test had given it" in r4note
     and {d4["c2_own_directions"]["T_own"] for d4 in pcds.values()} == {0.0111} and "stayed on its registered side" not in r4md
     and sum(d4["c2_orbits_not_asked"]["orbits_not_asked"] for d4 in pcds.values()) == sum(d4["c2_orbits_not_asked"]["with_a_multiplier_of_the_second_code"] for d4 in pcds.values()) == 40 and "a comparison for the 40 linearly unstable orbits" in r4note
     and "formed the bars with the arithmetic of the first recomputation program and changed only the radii" in r4note
     and has("4. Every stage was started once; the test run had no deviation.") and "Item 4 speaks of the test run, in which no deviation that the protocol lists occurred" in r4note
     and "Parts (c) and (d) of protocol 13.5" in (ROOT / "experiments/141_round4_recompute/README.md").read_text() and "entry 44: parts (c) and (d) of the independent recomputation, made late" in logbook
     and pcd["exit_code"] == 0 and pcd["findings"] == [] and not [c for c in pcd["checksum_checks"] if not c["equal"]]
     and all(pcd["conclusion"][v] == pcd["conclusion"]["registered_pipeline"] for v in ("registered_formed_here", "own_alone", "own_as_2"))
     and pcd["conclusion"]["own_alone"]["combination"] == "neither" == c4["combination"]["case"] and pcd["conclusion"]["own_alone"]["named rule"] == "none"
     and sum(d4["c1"]["counts"]["asked"] for d4 in pcds.values()) == sum(d4["c1"]["counts"]["both_codes_give_a_radius"] for d4 in pcds.values()) == sum(d4["c2_own_directions"]["counts"]["library_and_own_directions_both_give_a_radius"] for d4 in pcds.values()) == 204
     and all(d4["c1"]["counts"]["status_differs"] == 0 and d4["c1"]["counts"]["beyond_T_text"] == 0 and d4["c2_own_directions"]["counts"]["beyond_T_own"] == 0 for d4 in pcds.values())
     and len(pcdrows) == 13 and all(r["own_directions_on_the_registered_side"] is True for r in pcdrows)
     and all(d4["d"][k] == [] for d4 in pcds.values() for k in ("decided_bars_that_the_own_direction_radii_put_on_the_other_side", "words_that_change_with_the_own_direction_radii_alone", "words_that_change_with_the_own_direction_radii_in_the_place_of_evaluation_2"))),
    ("the result file names the full report and the logbook entries of the result, of its corrections and of the late part of the recomputation, and the report exists", has("The full report is `REPORT_round4.md`; the record is `LOGBOOK.md`, entries 42 to 44.") and (ROOT / "REPORT_round4.md").exists() and "being written" not in r4md),
    ("the section on round 4 at the head of REPORT.md (not shown on the page) quotes the registered combination sentence and gives the registered words of sets N2 and N3",
     c4["combination"]["sentence"] in [" ".join(l[2:].strip() for l in q.split("\n")) for q in re.findall(r"(?m)^> .+(?:\n> .+)*", r4top)]
     and all(f'| **{c4["sets"]["N2"]["forms"][f]["word"]}** |' in r4top and f'| {c4["sets"]["N3"]["forms"][f]["word"]} |' in r4top for f in "RV")),
]
failed = [n for n, ok in R4FACTS if not ok]
assert not failed, failed
# ---------------------------------------------------------------- chart data
rows = []
with open(ROOT / "results/080_lockbox/liliao_large__nonhier135445/analysis/orbit_table.csv") as fh:
    for r in csv.DictReader(fh):
        if r["S_bin"] in ("1", "1.0") and r["S2"] not in ("", "nan"):
            rows.append({"m1": float(r["m1"]), "m2": float(r["m2"]), "margin": float(r["margin"]), "s2": float(r["S2"]),
                         "rho": float(r["rho50_primary"]), "cens": int(float(r["rho50_code_primary"])) != 0})
assert len(rows) == 141, len(rows)
SUP = str.maketrans("-0123456789", "\u207b\u2070\u00b9\u00b2\u00b3\u2074\u2075\u2076\u2077\u2078\u2079")
def p10(e): return "10" + str(e).translate(SUP)
def num(x):
    if x == 0: return "0"
    e = math.floor(math.log10(abs(x))); m = x / 10 ** e
    return f"{m:.1f} \u00d7 {p10(e)}"
W, Hh, L, R, T, B = 360, 300, 58, 12, 12, 44
YLO, YHI = -5.75, -1.75          # log10 of measured radius; censored points sit on the bottom band
def panel(key, xlabel, name):
    xs = [math.log10(r[key]) for r in rows]
    xlo, xhi = math.floor(min(xs)), math.ceil(max(xs))
    X = lambda v: L + (math.log10(v) - xlo) / (xhi - xlo) * (W - L - R)
    Y = lambda lv: T + (YHI - lv) / (YHI - YLO) * (Hh - T - B)
    o = [f'<svg viewBox="0 0 {W} {Hh}" role="img" aria-label="{H.escape(name)}" data-panel="{key}">']
    for e in range(-5, -1):
        y = Y(e); o.append(f'<line class="g" x1="{L}" x2="{W-R}" y1="{y:.1f}" y2="{y:.1f}"/><text class="t" x="{L-8}" y="{y+4:.1f}" text-anchor="end">{p10(e)}</text>')
    yb = Y(-5.5)
    o.append(f'<text class="t" x="{L-8}" y="{yb+4:.1f}" text-anchor="end">below</text>')
    step = 1 if xhi - xlo <= 6 else 2
    for e in range(xlo, xhi + 1, step):
        x = L + (e - xlo) / (xhi - xlo) * (W - L - R)
        o.append(f'<line class="g" x1="{x:.1f}" x2="{x:.1f}" y1="{T}" y2="{Hh-B}"/><text class="t" x="{x:.1f}" y="{Hh-B+16}" text-anchor="middle">{p10(e)}</text>')
    o.append(f'<text class="a" x="{(L+W-R)/2:.1f}" y="{Hh-8}" text-anchor="middle">{H.escape(xlabel)}</text>')
    o.append(f'<text class="a" transform="translate(13 {(T+Hh-B)/2:.1f}) rotate(-90)" text-anchor="middle">Measured radius</text>')
    pts = []
    for i, r in enumerate(rows):
        x = X(r[key]); y = yb if r["cens"] else Y(math.log10(r["rho"]))
        pts.append((x, y))
        o.append(f'<circle class="{"c" if r["cens"] else "d"}" cx="{x:.1f}" cy="{y:.1f}" r="4" data-i="{i}"/>')
    o.append('<circle class="hl" r="6.5" cx="-20" cy="-20"/></svg>')
    return "\n".join(o), pts
svg1, pts1 = panel("margin", "Linear stability margin", "Linear stability margin against measured radius of the regular region, 141 orbits")
svg2, pts2 = panel("s2", "Twist reach S2", "Twist reach S2 against measured radius of the regular region, 141 orbits")
data = [{"m": f'm\u2081 = {r["m1"]:.3f}, m\u2082 = {r["m2"]:.3f}', "g": num(r["margin"]), "s": num(r["s2"]),
         "r": "below 10\u207b\u2075" if r["cens"] else num(r["rho"])} for r in rows]
trs = "".join(f'<tr><td>{r["m1"]:.3f}</td><td>{r["m2"]:.3f}</td><td>{num(r["margin"])}</td><td>{num(r["s2"])}</td><td>{"below 10\u207b\u2075" if r["cens"] else num(r["rho"])}</td></tr>' for r in sorted(rows, key=lambda r: r["s2"]))
ncens = sum(r["cens"] for r in rows)
chart = f'''<figure class="viz-root" id="chart">
<figcaption><strong>On the sealed family's sample the linear margin does not rank the size of the regular region; the twist reach does.</strong> The 141 sampled orbits that are linearly stable, drawn by margin band and not in proportion to the family. Each dot is one orbit. Vertical axis: measured radius of its regular region, for 2,000 periods. Both axes are logarithmic.</figcaption>
<p class="key"><span class="kd"></span> measured radius <span class="kc"></span> radius below the smallest distance tested ({ncens} orbits)</p>
<div class="panels">
<div class="pn"><p class="pt">Linear stability margin <span>rank correlation \u22120.05</span></p>{svg1}</div>
<div class="pn"><p class="pt">Twist reach S2 <span>rank correlation 0.89</span></p>{svg2}</div>
</div>
<div class="tip" hidden></div>
<details><summary>Show the data as a table</summary><div class="scroll"><table class="stack"><thead><tr><th>m\u2081</th><th>m\u2082</th><th>Linear margin</th><th>Twist reach S2</th><th>Measured radius</th></tr></thead><tbody>{trs}</tbody></table></div></details>
<p class="src">Source: frozen analysis of the sealed-data test, file <code>results/080_lockbox/liliao_large__nonhier135445/analysis/orbit_table.csv</code>. S2 was not the registered score for this test; see section 5.</p>
<script type="application/json" id="chart-data">{json.dumps({"d": data, "p": {"margin": pts1, "s2": pts2}})}</script>
</figure>'''
# ---------------------------------------------------------------- round 3: the result of the test (27 December 2026)
# The first part of the page is the report of the round-3 test, REPORT_round3.md. Its section 1
# ("The result") is shown first, with its paragraphs in a different order: what was asked, the fixed
# sentence, a compact table of the seven verdicts, what the result shows, what it does not show and
# what it means for the owner's question; the two paragraphs that define the words stand beside
# them on a wide screen and before the sentence and the table on a narrow one. Then the exploratory
# figure of results/110_round3_test/exploratory/, then the rest of the report. No sentence of the
# report is changed. The fixed sentence and the verdicts are checked here against the conclusion
# file of the frozen script, and the build stops if they differ.
# REPORT_round3_status.md (the interim status shown on the page of 26 December) is no longer read.
R3 = ROOT / "results/110_round3_test"
concl = json.loads((R3 / "test_run/r3_conclusion.json").read_text())
assert concl["pattern"] == "seen families only", concl["pattern"]
assert concl["verdicts"] == {"A": "met", "A-orbit": "met", "D": "met", "C2": "met", "L": "met", "H": "met", "U": "uninformative"}, concl["verdicts"]
r3md = (ROOT / "REPORT_round3.md").read_text()
r3title, r3rest = r3md.split("\n", 1)
assert r3title.startswith("# "); r3title = r3title[2:].strip()
pre, *secs = re.split(r"(?m)^## ", r3rest)
paras = [p.strip() for p in pre.strip().split("\n\n") if p.strip()]
assert len(paras) == 2 and paras[0].startswith("*Report of the round-3 test") and paras[1].startswith("**How to read this report.**"), [p[:60] for p in paras]
r3note, r3howto = paras
assert secs[0].startswith("1. The result\n"), secs[0][:40]
sec1 = secs[0].split("\n", 1)[1].strip()
rest_md = "".join("## " + s for s in secs[1:])
LABELS = [("asked", "What was asked."), ("tested", "What was tested."), ("sentence", "The result, in the fixed sentence of the frozen script"),
          ("words", "Words of this sentence."), ("howtable", "How to read the table."), ("three", "Three things the table does not show."),
          ("shows", "What this shows."), ("notshown", "What this does not show."), ("means", "What it means for the owner's question.")]
chunks = [c.strip() for c in re.split(r"(?m)^(?=\*\*)", sec1) if c.strip()]
assert len(chunks) == len(LABELS), [c[:50] for c in chunks]
blk = {}
for (k, lab), c in zip(LABELS, chunks):
    assert c.startswith("**" + lab + "**"), (lab, c[:80])
    blk[k] = c
quote = " ".join(l[2:].strip() for l in blk["sentence"].split("\n") if l.startswith("> "))
assert quote == concl["sentence"], "the fixed sentence in REPORT_round3.md differs from r3_conclusion.json"
# the short section on round 3 at the head of REPORT.md is not shown (the page shows the full result in its place); it is only compared
if " ".join(l[2:].strip() for l in front.split("\n") if l.startswith("> ")) != concl["sentence"]:
    print("WARNING: the sentence quoted in the round-3 section of REPORT.md differs from r3_conclusion.json (that section is not shown on the page)")
assert f'pattern "{concl["pattern"]}"' in blk["sentence"]
trows = [[c.strip() for c in l.strip().strip("|").split("|")] for l in blk["howtable"].split("\n") if l.startswith("|")]
assert trows[0] == ["Set", "Verdict", "Bar, with its registered value", "Observed"] and all(len(r) == 4 for r in trows), trows[0]
KEY = {"A": "A", "A, orbit-level": "A-orbit", "D": "D", "Set C2": "C2", "L": "L", "H": "H", "U": "U"}
vrows = [tuple(r[0].split(": ", 1)) + (r[1],) for r in trows[2:] if r[0]]
assert [(KEY[n], v) for n, w, v in vrows] == list(concl["verdicts"].items()), vrows
# sentences of the report that the caption of the compact table repeats
INSCOPE = "The orbits counted are those *in scope*: linearly stable, and inside the conditions under which the rule makes a prediction"
UNINF1 = "a condition registered in advance says that the set cannot decide"
UNINF2 = "An uninformative set is counted neither with the sets that met their bars nor with sets that missed them."
assert INSCOPE in blk["howtable"] and UNINF1 in blk["tested"] and UNINF2 in blk["notshown"]
vt = conv("| Set | Orbits counted | Verdict |\n|---|---|---|\n" + "\n".join(f"| {n} | {w} | {v} |" for n, w, v in vrows))
vt = vt.replace('<table class="stack">', '<table class="verdicts">')          # three short columns: a table on a narrow screen too
verdicts = f'''<div id="r3-verdicts"><p class="ct">The seven verdicts <span>pattern &ldquo;{H.escape(concl["pattern"])}&rdquo;</span></p>
{vt}
<p class="src">As the frozen script printed them: <code>results/110_round3_test/test_run/r3_conclusion.md</code>. {INSCOPE.replace("*", "")}. &ldquo;Uninformative&rdquo;: {UNINF1}. {UNINF2} The bars behind each verdict and the observed values are in the table after the figure.</p></div>'''
B_ = lambda k, o: f'<div class="b" style="order:{o}">{conv(blk[k]) if k in blk else k}</div>'
top = ('<div class="top"><div class="tm">' + B_("asked", 1) + B_("sentence", 3) + B_(verdicts, 5) + B_("shows", 6) + B_("notshown", 7) + B_("means", 8)
       + '</div><div class="ts">' + B_("tested", 2) + B_("words", 4) + '</div></div>')
# the exploratory figure: two files, one per colour scheme; the page's CSS shows the one that matches
EX = R3 / "exploratory"
def svg_inline(name, cls):
    s = (EX / name).read_text().strip()
    assert s.startswith("<svg ") and s.endswith("</svg>") and "<script" not in s and "<style" not in s and "href" not in s, name
    s = s.replace(' xmlns="http://www.w3.org/2000/svg"', "", 1)
    assert "http" not in s and "url(#pvm-" + cls in s, name
    return s.replace("<svg ", f'<svg class="f{cls[0]}" ', 1)
exreadme = (EX / "README.md").read_text()
e4 = exreadme.split("\n## E4 (Exploratory). Figure: predicted against measured radius\n", 1)[1].split("\n## ", 1)[0]
cap = re.findall(r"(?m)^\*\*Caption\.\*\* (.+)$", e4)
assert len(cap) == 1 and "decides nothing" in e4
with open(EX / "fig_predicted_vs_measured_table.csv") as fh: frows = list(csv.DictReader(fh))
assert len(frows) == 512 and "id" not in " ".join(frows[0]).lower().split(), list(frows[0])
g3 = lambda v: f"{float(v):.3g}"
def frow(r):
    inside = r["radius_inside_the_ladder"] == "1"
    return (f'<tr><td>{r["set"]}</td><td>{r["verdict_of_the_set"]}</td><td>{r["row_in_set_by_predicted_radius"]}</td><td>{g3(r["predicted_radius_P"])}</td>'
            + (f'<td>{g3(r["measured_radius_rho_50"])}</td><td>{float(r["x_log10_measured_over_predicted"]):+.2f}</td><td>{"yes" if r["within_a_factor_2"] == "1" else "no"}</td>' if inside
               else '<td>outside the ladder (coded value)</td><td>no x</td><td>not counted</td>') + '</tr>')
fig3 = f'''<figure class="pvm" id="r3-figure">
<p class="pt">Exploratory figure; it decides nothing.</p>
<div class="figscroll">{svg_inline("fig_predicted_vs_measured_light.svg", "light")}
{svg_inline("fig_predicted_vs_measured_dark.svg", "dark")}</div>
<p class="src hint">On a narrow screen the figure scrolls sideways.</p>
<figcaption>{conv(cap[0])}
<details><summary>Show the data as a table</summary><div class="scroll"><table class="stack"><thead><tr><th>Set</th><th>Verdict of the set</th><th>Row in the set, by predicted radius</th><th>Predicted radius P</th><th>Measured radius rho_50</th><th>x = log10(rho_50 / P)</th><th>Within a factor 2</th></tr></thead><tbody>{"".join(frow(r) for r in frows)}</tbody></table></div></details>
<p class="src">Exploratory presentation of registered numbers: column P and the measured rho_50 of the frozen run for the 512 in-scope orbits. Files: <code>results/110_round3_test/exploratory/fig_predicted_vs_measured_light.svg</code>, <code>fig_predicted_vs_measured_dark.svg</code> and <code>fig_predicted_vs_measured_table.csv</code> (no orbit id); described in <code>results/110_round3_test/exploratory/README.md</code>, section E4.</p></figcaption>
</figure>'''
pagenote = ('<p class="src pagenote">About this page. Above, section 1 of <code>REPORT_round3.md</code> stands with its paragraphs in a different order, and its table of bars follows below; '
            'no sentence of the report was changed. The table of the seven verdicts and the placing of the figure were added for this page, from the files named beside them. '
            'The interim status of round 3 that stood here on 26 December, written before the freeze and now out of date, is no longer shown; '
            'it is kept in the campaign folder as <code>REPORT_round3_status.md</code>.</p>')
slug = lambda t: re.sub(r"[^a-z0-9]+", "-", re.sub(r"<[^>]+>", "", t).lower()).strip("-")
def shift(html, n=1):                                # h2 -> h3 and so on: the two reports are parts of one page
    return re.sub(r"<(/?)h([2-5])>", lambda m: f"<{m[1]}h{int(m[2]) + n}>", html)
r3ids, seen = [], set()
def r3h(m):
    i = "r3-" + slug(m[2]); assert i not in seen, i; seen.add(i)
    if m[1] == "3": r3ids.append((i, m[2]))
    return f'<h{m[1]} id="{i}">{m[2]}</h{m[1]}>'
r3rest_html = re.sub(r"<h([34])>(.*?)</h\1>", r3h, shift(conv(rest_md)))
# Appendix B (the six frozen reports, about half of the text) is folded: one block per set
ia = r3rest_html.index('<h3 id="r3-appendix-b-')
appb = re.split(r'(?=<h4 id=")', r3rest_html[ia:])
assert len(appb) == 7, len(appb)
def fold(b):
    m = re.match(r'(<h4 id="[^"]+">B\.[1-6] Set (A|D|C2|L|H|U)</h4>)(.*)$', b, re.S); assert m, b[:80]
    return f'{m[1]}<details class="fr"><summary>Show the frozen report of set {m[2]}, reproduced unchanged</summary>{m[3]}</details>'
r3rest_html = r3rest_html[:ia] + appb[0] + "".join(fold(b) for b in appb[1:])
r3html = (f'<section class="part r3" id="round-3"><p class="eye">Result of the round-3 test, 27 December 2026</p><h2>{H.escape(r3title)}</h2>'
          f'<h3 id="r3-1-the-result">1. The result</h3>{top}{fig3}{pagenote}'
          f'<div class="about">{conv(r3note)}{conv(r3howto)}</div>'
          f'<h4 id="r3-bars">The registered bars and the observed values</h4>{conv(blk["howtable"])}{conv(blk["three"])}'
          f'{r3rest_html}</section>')
# an interval "[a, b]" in a table cell is kept on one line; a table too wide for the page then scrolls in its own container
r3html = re.sub(r"<td>(.*?)</td>", lambda m: "<td>" + re.sub(r"\[[-+0-9.,% ]+\]", lambda q: f'<span class="nb">{q[0]}</span>', m[1]) + "</td>", r3html, flags=re.S)
# ---------------------------------------------------------------- round 4: the part of the page
# Headings one level lower than in the file, ids that begin with "r4-". The classes are those the page already has
# (a registered sentence is a markdown quotation and gets the page's blockquote): nothing is styled for this part alone.
r4ids = []
def r4h(m):
    i = "r4-" + slug(m[1]); assert i not in seen, i; seen.add(i); r4ids.append((i, m[1]))
    return f'<h3 id="{i}">{m[1]}</h3>'
R4EYE = "Result of the round-4 test, 28 December 2026"
R4ABOUT = (f'About this part. It is the file <code>{R4FILE}</code> of the campaign folder, shown whole and unchanged. '
           'It is the short result for the owner and not the full report of the test. It stands in the place of the interim status after the pilots, '
           f'which is no longer shown; that status and the one before it are kept in the campaign folder as <code>{R4PILOTS}</code> and <code>{R4OLD}</code>. '
           'The result of the round-3 test follows below.')
r4html = (f'<section class="part r4" id="round-4-result"><p class="eye">{R4EYE}</p><h2>{H.escape(r4title)}</h2>'
          f'<p class="upd" id="r4-result-line">{H.escape(r4line)}</p><div class="about">{conv(r4note)}</div>'
          + re.sub(r"<h3>(.*?)</h3>", r4h, shift(conv(r4body)))
          + f'<p class="src pagenote">{R4ABOUT}</p></section>')
assert len(r4ids) == r4body.count("\n## ") + 1 == 9, r4ids
# ---------------------------------------------------------------- the report of 25 December, as REPORT.md has it
marker = "### What it does not do"
assert rest.count(marker) == 1
before, after = rest.split(marker)
ids = {}
def h3(m):
    i = slug(m[1]); assert i not in ids and i not in seen, i; ids[i] = m[1]; return f'<h3 id="{i}">{m[1]}</h3>'
oldhtml = re.sub(r"<h3>(.*?)</h3>", h3, shift(conv(before))) + chart + re.sub(r"<h3>(.*?)</h3>", h3, shift(conv(marker + after)))
oldhtml = f'<section class="part" id="report-of-25-december"><h2>{H.escape(old_title)}</h2>{oldhtml}</section>'
body = r4html + r3html + oldhtml
short = lambda s: re.sub(r"^(Appendix [A-Z])\..*$", r"\1", re.sub(r"^[0-9]+\. ", "", s))
links = lambda L: " ".join(f'<a href="#{i}">{s}</a>' for i, s in L)
nav4 = links([("round-4-result", "Result")] + [(i, s.split(":")[0]) for i, s in r4ids])          # a heading with a colon is named by its first half
nav3 = links([("round-3", "The result"), ("r3-verdicts", "The seven verdicts"), ("r3-figure", "Figure"), ("r3-bars", "The bars")] + [(i, short(s)) for i, s in r3ids])
nav1 = links([("report-of-25-december", "Summary")] + [(i, short(s)) for i, s in ids.items()])
desc = ('Campaign report on repeating three-body orbits. First part: the result of the round-4 test, 28 December 2026, the last round of the campaign. '
        'The test is finished and an independent recomputation agrees. One registered part of that recomputation was run late, after the result was known; with it no bar changed its outcome. '
        'On the one family tested that the rule was not built on (quasi-satellite orbits), '
        f'neither form of the rule met its registered size bar: the predicted radius was too small by a factor of {N2f["R"]["T1"]["factor"]:.2f} and {N2f["V"]["T1"]["factor"]:.2f} at the median, where the bar allows {T1BAR}. '
        'The campaign names no rule. On the resonant set both forms had the registered size and missed the order bar. '
        'One planned set, N1, was not run; the registered sentence in the result says why. '
        'The campaign found no quantity that says which orbits stay "regular forever". Nothing measured in any round shows "regular forever". '
        'Then the result of the round-3 test (pattern "seen families only"): '
        'on fresh orbits of the five sets drawn from families seen in development (A, D, C2, L and H) the fitted rule for a predicted radius of regular motion '
        'met its registered bars over 2,000 periods; set U was uninformative and has no verdict "met" or "not met"; whether the rule carries to other families was not decided in round 3. '
        'The report of 25 December follows it: the twist reach S2 ranked the measured size of the region of regular motion on a sealed family and two further sets; '
        'linear stability alone failed as a yes/no predictor. Verdicts, bars, limits, decisions.')
UPD = ("Updated 28 December 2026 with the result of round 4, the last round of the campaign. "
       "The test is finished, and an independent recomputation agrees. "
       "One registered part of that recomputation was run late, after the result was known; with it no bar changed its outcome. "
       "On the one family tested that the rule was not built on, the quasi-satellite set, the rule did not meet its registered size bar, in either of its two forms; "
       "the campaign names no rule. "
       "One planned set, N1, was not run; the registered sentence in the result says why. "
       "For the owner's question: the campaign found no quantity that says which orbits stay \"regular forever\". "
       "Nothing measured in any round shows \"regular forever\". "
       "What stays the owner's decision is listed in the result. "
       "The result of the round-3 test and the report of 25 December follow it.")
page = f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Three-body regular region: campaign report</title>
<meta name="claude:search" content="{H.escape(desc)}">
<meta name="viewport" content="width=device-width,initial-scale=1">
<style>
:root{{color-scheme:light dark;--bg:light-dark(#fff,#0b1726);--ink:light-dark(#10223a,#e8f0f8);--ink2:light-dark(#4d5f75,#a9b8c8);--band:light-dark(#4fb3e8,#14507a);--hot:#ff7a1a;--line:light-dark(#d5dfe8,#29405a);--soft:light-dark(#eef3f7,#132436);--series-1:light-dark(#257de0,#338ced)}}
:root[data-theme=light]{{color-scheme:light}}:root[data-theme=dark]{{color-scheme:dark}}
*{{box-sizing:border-box;min-width:0}}
body{{margin:0;background:var(--bg);color:var(--ink);font:16px/1.6 Inter,system-ui,sans-serif;overflow-x:clip}}
.in{{max-width:1080px;margin:auto;padding:0 20px}}
header{{background:var(--band)}}header .in{{padding-block:40px}}
h1,h2,h3,h4,h5{{font-family:Outfit,Inter,system-ui,sans-serif;font-weight:600;line-height:1.12}}h1{{font-size:clamp(30px,4.6vw,46px);margin:0 0 14px;max-width:24ch}}
header p{{margin:0 0 10px;font-size:17px;max-width:78ch}}header p.note{{font-size:14px}}
nav{{border-bottom:1px solid var(--line)}}nav .scroll{{display:flex;gap:22px;padding-block:9px;white-space:nowrap}}nav .scroll+.scroll{{border-top:1px solid var(--line)}}nav a,nav b{{color:inherit;font-size:14px;text-underline-offset:3px}}nav b{{flex:none;font-weight:600}}
.part{{margin-top:64px;padding-top:28px;border-top:4px solid var(--band)}}main>.part:first-child{{margin-top:0;padding-top:36px;border-top:0}}
h2{{font-size:clamp(25px,3.3vw,34px);margin:0 0 8px;max-width:36ch}}.eye{{font-size:14px;font-weight:600;color:var(--ink2);margin:0 0 6px;letter-spacing:.02em}}
h3{{font-size:28px;margin:48px 0 12px;max-width:30ch}}h4{{font-size:20px;margin:30px 0 8px;max-width:44ch}}h5{{font-size:16px;line-height:1.3;margin:24px 0 6px;max-width:72ch}}h2+h3{{margin-top:26px}}
main p,main li{{max-width:72ch;overflow-wrap:anywhere}}
code{{background:var(--soft);padding:1px 5px;border-radius:4px;font-size:.88em;overflow-wrap:anywhere}}
pre{{margin:12px 0;max-width:72ch;white-space:pre-wrap;overflow-wrap:anywhere;font-size:13.5px}}
blockquote{{margin:16px 0;padding:1px 0 1px 16px;border-inline-start:4px solid var(--band)}}
table{{border-collapse:collapse;width:100%;font-size:14.5px;line-height:1.45;margin:16px 0}}th{{text-align:start;border-bottom:2px solid var(--ink);padding:8px 12px 8px 0;vertical-align:bottom}}td{{border-bottom:1px solid var(--line);padding:8px 12px 8px 0;vertical-align:top;overflow-wrap:anywhere}}
.r3 td,.r3 th{{overflow-wrap:break-word}}.nb{{white-space:nowrap}}
footer{{margin-top:56px;background:var(--soft);padding-block:24px}}a{{color:inherit}}a:focus-visible,summary:focus-visible{{outline:3px solid var(--hot)}}
.scroll{{overflow-x:auto}}.scroll a{{flex:none}}html{{scroll-padding-top:20px}}
figure{{margin:28px 0;position:relative}}figcaption{{max-width:72ch;margin-bottom:8px}}
.panels{{display:flex;flex-wrap:wrap;gap:8px 28px}}.pn{{flex:1 1 320px;max-width:480px}}.pt{{font-weight:600;margin:10px 0 2px;max-width:none}}.pt span{{font-weight:400;color:var(--ink2);margin-inline-start:8px;font-size:14px}}
figure svg{{display:block;width:100%;height:auto;touch-action:pan-y}}
.g{{stroke:var(--line);stroke-width:1}}.t{{fill:var(--ink2);font-size:11.5px}}.a{{fill:var(--ink);font-size:12px}}
.d{{fill:var(--series-1);stroke:var(--bg);stroke-width:2}}.c{{fill:var(--bg);stroke:var(--series-1);stroke-width:2}}
.hl{{fill:none;stroke:var(--ink);stroke-width:2;pointer-events:none}}
sub{{font-size:.72em}}.upd{{font-weight:600}}
.key,.src{{font-size:13.5px;color:var(--ink2);margin:6px 0;max-width:none}}.kd,.kc{{display:inline-block;width:10px;height:10px;border-radius:50%;margin-inline:10px 4px;vertical-align:-1px}}.kd{{background:var(--series-1);margin-inline-start:0}}.kc{{border:2px solid var(--series-1)}}
.tip{{position:absolute;z-index:2;background:var(--bg);color:var(--ink);border:1px solid var(--line);border-radius:6px;padding:8px 10px;font-size:13px;line-height:1.4;box-shadow:0 2px 10px rgb(0 0 0/.18);pointer-events:none;max-width:260px}}.tip b{{display:block;margin-bottom:2px}}
details{{margin:10px 0}}summary{{cursor:pointer;font-size:14.5px}}details table{{font-size:13px}}details .scroll{{max-height:340px;overflow:auto}}
.top{{display:flex;flex-direction:column}}.tm,.ts{{display:contents}}.ts .b{{background:var(--soft);border-radius:8px;padding:1px 16px;margin:10px 0;font-size:14px;line-height:1.55}}
.ct{{font-weight:600;margin:22px 0 0}}.ct span{{font-weight:400;color:var(--ink2);margin-inline-start:8px;font-size:14px}}.verdicts{{margin:8px 0}}.verdicts td:last-child{{font-weight:600}}#r3-verdicts .src{{max-width:72ch}}
.pvm .figscroll{{overflow-x:auto}}.pvm svg{{min-width:840px;touch-action:auto}}.pvm figcaption{{margin-top:10px;max-width:none}}.pvm figcaption>p{{max-width:72ch}}
.fd{{display:none}}@media(prefers-color-scheme:dark){{.fl{{display:none}}.fd{{display:block}}}}
:root[data-theme=light] .fl{{display:block}}:root[data-theme=light] .fd{{display:none}}:root[data-theme=dark] .fl{{display:none}}:root[data-theme=dark] .fd{{display:block}}
.hint{{display:none}}.pagenote{{max-width:72ch;border-top:1px solid var(--line);padding-top:12px;margin-top:20px}}.about{{margin-top:18px}}.about em{{font-size:14.5px}}
.fr{{margin:6px 0 22px}}.fr>summary{{font-weight:600}}.fr .scroll{{max-height:none;overflow:visible;overflow-x:auto}}
@media(min-width:960px){{.top{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,23rem);gap:0 44px;align-items:start}}.tm,.ts{{display:block}}.ts{{padding-top:6px}}.ts .b{{margin:0 0 16px}}}}
@media(max-width:820px){{.hint{{display:block}}}}
@media(max-width:600px){{table{{font-size:14px}}.stack thead{{display:none}}.stack tr{{display:grid;padding-block:10px;border-bottom:1px solid var(--line)}}.stack td{{display:flow-root;border:0;padding:2px 0;overflow-wrap:anywhere}}.stack td:empty{{display:none}}.stack td::before{{content:attr(data-l);display:block;font-weight:600;font-size:12.5px}}}}
</style><script>new MutationObserver(()=>{{for(const c of document.querySelectorAll('.stack td:not([data-l])')){{let i=0,p=c;while(p=p.previousElementSibling)i+=p.colSpan;const h=c.closest('table').querySelectorAll('thead th')[i];c.dataset.l=h?h.textContent:''}}}}).observe(document.documentElement,{{childList:true,subtree:true}})</script></head><body>
<header><div class="in"><h1>{H.escape(title)}</h1><p class="upd">{UPD}</p><div class="note">{conv(note).replace("<p>", '<p class="note">')}</div></div></header>
<nav aria-label="Sections"><div class="in"><div class="scroll"><b>Round 4, result</b> {nav4}</div><div class="scroll"><b>Round 3, 27 December</b> {nav3}</div><div class="scroll"><b>Report of 25 December</b> {nav1}</div></div></nav>
<main class="in">{body}</main>
<footer><div class="in">Project code and records: <a href="https://github.com/jacobrsullivan/3body">github.com/jacobrsullivan/3body</a>. The campaign folder named in this report is not yet committed there.</div></footer>
<script>
(()=>{{const fig=document.getElementById('chart');if(!fig)return;const D=JSON.parse(document.getElementById('chart-data').textContent),tip=fig.querySelector('.tip');
const svgs=[...fig.querySelectorAll('svg')];
function hide(){{tip.hidden=true;svgs.forEach(s=>s.querySelector('.hl').setAttribute('cx',-20))}}
svgs.forEach(svg=>{{const P=D.p[svg.dataset.panel];
svg.addEventListener('pointermove',e=>{{const m=svg.getScreenCTM();if(!m)return;const x=(e.clientX-m.e)/m.a,y=(e.clientY-m.f)/m.d;let b=-1,bd=24*24/(m.a*m.a);
for(let i=0;i<P.length;i++){{const dx=P[i][0]-x,dy=P[i][1]-y,d=dx*dx+dy*dy;if(d<bd){{bd=d;b=i}}}}
if(b<0){{hide();return}}
svgs.forEach(s=>{{const q=D.p[s.dataset.panel][b],h=s.querySelector('.hl');h.setAttribute('cx',q[0]);h.setAttribute('cy',q[1])}});
const o=D.d[b];tip.innerHTML='<b>'+o.m+'</b>Measured radius: '+o.r+'<br>Linear margin: '+o.g+'<br>Twist reach S2: '+o.s;tip.hidden=false;
const f=fig.getBoundingClientRect();let L=e.clientX-f.left+14,T=e.clientY-f.top+14;if(L+270>f.width)L=Math.max(0,e.clientX-f.left-270);tip.style.left=L+'px';tip.style.top=T+'px'}});
svg.addEventListener('pointerleave',hide)}})}})();
</script></body></html>'''
# guards: one file, nothing loaded from outside, and no id of a test orbit of round 3 (such ids may be
# written only under results/110_round3_test/)
assert page.startswith("<!DOCTYPE html>") and page.count("<title>Three-body regular region: campaign report</title>") == 1
low = page.lower()
assert "<link" not in low and "@import" not in low and "url(http" not in low and not re.search(r"\ssrc\s*=", low), "the page must load nothing"
assert re.findall(r'href="(?!#)[^"]*"', page) == ['href="https://github.com/jacobrsullivan/3body"'], "only in-page links and the footer link"
TESTID = r"(?:hpro114|hier114|lag111)-T\d|(?:roadmap_case[12]|nonhier135445):\d"
assert not re.search(TESTID, page), "a full id of a test orbit must not stand on the page"
assert "REPORT_round3_status.md" in page and "Round 3 status, 26 December" not in page
# guards for the round-4 part: present once, first, with the result line, in the wording of the campaign, in the
# page's own colours, without an id of a round-4 orbit (list, pilot or stand-in), and with neither earlier status
A4 = '<section class="part r4" id="round-4-result">'
i4, i3, i1 = page.find(A4), page.find('<section class="part r3" id="round-3">'), page.find('<section class="part" id="report-of-25-december">')
text4 = H.unescape(re.sub(r"<[^>]+>", " ", r4html))
toks = lambda s: re.findall(r"[A-Za-z0-9]+", s)
heads = lambda m: re.findall(r"(?m)^## (.+)$", m)
R4CHECKS = [
    ("the round-4 part is on the page once", page.count(A4) == 1 and page.count(r4html) == 1 and 'id="round-4-status"' not in page),
    ("it is the first part of the page", '<main class="in">' + A4 in page and 0 < i4 < i3 < i1),
    ("the round-3 part and the report of 25 December follow it whole", page.count(r3html) == 1 and page.count(oldhtml) == 1 and r4html + r3html + oldhtml + "</main>" in page),
    ("its heading says that it is the result of round 4", r4title.startswith("Round 4, result") and f"<h2>{H.escape(r4title)}</h2>" in r4html and R4EYE.startswith("Result of the round-4 test")
     and r4html.startswith(A4 + f'<p class="eye">{R4EYE}</p><h2>') and "interim" not in (r4title + R4EYE).lower()),
    ("the result line stands before its first section", re.fullmatch(R4LINE, r4line) is not None and 0 < r4html.find(f'<p class="upd" id="r4-result-line">{H.escape(r4line)}</p>') < r4html.find("<h3 ") and page.count(H.escape(r4line)) == 1),
    ("the header line says that the test is finished, that an independent recomputation agrees, that one registered part of it was run late, after the result was known, that the rule did not meet its registered size bar on the one family it was not built on, that the campaign names no rule, and what this means for the owner's question",
     page.count(f'<p class="upd">{UPD}</p>') == 1 and all(t in UPD for t in ("the result of round 4", "The test is finished, and an independent recomputation agrees.", "One registered part of that recomputation was run late, after the result was known; with it no bar changed its outcome.", "did not meet its registered size bar", "the campaign names no rule", "the campaign found no quantity that says which orbits stay")) and "interim" not in UPD.lower() and UPD.count("after the result was known") == 1 == desc.count("after the result was known")),
    ("the part is the result file, and the page names its file", f"<code>{R4FILE}</code>" in R4ABOUT and page.count(f"<code>{R4FILE}</code>") == 1 and r4md not in (r4old_md, r4pilots_md)),
    ("neither earlier status is shown: not its line, not a heading or a section id of its own, and the page says where both are kept",
     R4OLDLINE not in H.unescape(page) and R4PILOTSLINE not in H.unescape(page) and "no predicted radius has been compared with a measurement" not in H.unescape(page)
     and not [h for m in (r4old_md, r4pilots_md) for h in heads(m) if h not in heads(r4md) and f">{H.escape(h)}</h3>" in page]
     and not [h for m in (r4old_md, r4pilots_md) for h in heads(m) if h not in heads(r4md) and f'id="r4-{slug(h)}"' in page]
     and all(page.count(f"<code>{f}</code>") == 1 and f"<code>{f}</code>" in R4ABOUT for f in (R4PILOTS, R4OLD))),
    ("both earlier status files are in the campaign folder with their recorded checksums (the freeze manifest; the logbook)",
     sha(ROOT / R4PILOTS) == R4PILOTS_SHA and f"{R4PILOTS_SHA}  {R4PILOTS}" in manifest4 and sha(ROOT / R4OLD) == R4OLD_SHA and R4OLD_SHA in logbook),
    ("the result file is on no freeze manifest", not [m for m in ("ROUND4_FREEZE_MANIFEST.txt", "ROUND3_FREEZE_MANIFEST.txt", "experiments/080_lockbox/FREEZE_MANIFEST.txt") if R4FILE in (ROOT / m).read_text()]),
    ("the words of the part are those of the result file, all of them and in its order, between the two lines that the page adds",
     toks(text4) == toks(R4EYE) + toks(re.sub(r"(?m)^\d+\. |\|[-| ]+\|", " ", r4md)) + toks(re.sub(r"<[^>]+>", " ", R4ABOUT))),
    ("each registered sentence stands in a quotation block of the part, and the part has no other", [H.unescape(re.sub(r"<[^>]+>", "", p)).strip() for q in re.findall(r"<blockquote>(.*?)</blockquote>", r4html, re.S) for p in re.findall(r"<p>(.*?)</p>", q, re.S)] == r4quotes and len(r4quotes) == 4),
    ("the result file agrees with the conclusion, analysis, config, manifest and comparison files in the %d facts of R4FACTS" % len(R4FACTS), all(ok for _, ok in R4FACTS) and sha(R4T / "r4_conclusion.json") == R4C_SHA),
    ("no word that the wording rules exclude, in the part, the header line, the navigation row and the description; no word that grades a missed bar",
     wording(text4) == [] and wording(UPD) == [] and wording(re.sub(r"<[^>]+>", " ", nav4)) == [] and wording(desc.split("Then the result")[0]) == []
     and wording_result(text4) == [] and wording_result(UPD) == [] and wording_result(desc.split("Then the result")[0]) == []),
    ("the header line, the description and the part call nothing measured \"regular forever\" and say that nothing measured shows it",
     all('Nothing measured in any round shows "regular forever"' in t for t in (UPD, desc, r4md))),
    ("the family of set N1 is named in the registered sentence, in the table row of the set and in the gloss of N1, and nowhere else in the part, the header line or the first half of the description",
     "horseshoe" not in UPD.lower() and "horseshoe" not in desc.split("Then the result")[0].lower() and text4.lower().count("horseshoe") == 3
     and r4quotes[0].count("horseshoe") == 1 and has("| Horseshoe set | not run | | |") and has("N1 the horseshoe set")),
    ("the navigation has a row for the part, first, with a link to each of its sections", page.count('<div class="scroll"><b>Round 4, result</b>') == 1 and page.find("<b>Round 4, result</b>") < page.find("<b>Round 3, 27 December</b>")
     and all(f'href="#{i}"' in nav4 and f'id="{i}"' in r4html for i, _ in r4ids) and 'href="#round-4-result"' in nav4 and "interim status" not in page.split("<main")[0].split("<nav")[1]),
    ("no id of a round-4 orbit on the page", not re.search(r"r4(?:n[123]|k|u4)-[TPE]\d|r4standin-", page)),
    ("light and dark: the page declares both schemes and the part brings no colour or style of its own", "color-scheme:light dark" in page and "light-dark(" in page and not re.search(r"style=|<style|#[0-9a-fA-F]{6}\b|rgb\(", r4html) and ".r4" not in page.split("</style>")[0]),
    ("every table of the part sits in its own scrolling container", r4html.count("<table") == r4html.count('<div class="scroll"><table class="stack">') >= 1),
    ("the part loads nothing and links nowhere", "href=" not in r4html and "src=" not in r4html and "<script" not in r4html),
    ("the result has 900 to 1,400 words after its note", 900 <= nwords(r4body) <= 1400),
]
failed = [n for n, ok in R4CHECKS if not ok]
assert not failed, failed
(S / "index.html").write_text(page)
print(len(page.encode()), "bytes;", len(r4ids), "sections of the round-4 result,", len(r3ids) + 1, "sections of round 3,", len(ids), "of the report of 25 December; censored", ncens)
print(len(R4CHECKS), "checks of the round-4 part hold;", len(R4FACTS), "facts of the result file equal the files of the test;", nwords(r4body), "words in the result")
