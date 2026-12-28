"""Item 5: the sentences. Each sentence of a set (report .json, report .md, r3_conclusion.md,
r3_conclusion.json) against the fixed templates of PROTOCOL_ROUND3.md Appendix C; the pattern
against the rule of section 11, written here from the protocol text. Read-only; the templates are
parsed from the protocol, not taken from r3_analyse.py."""
import csv
import json
import re

from common import ROOT, SETS, TEST, write_out

proto = (ROOT / "PROTOCOL_ROUND3.md").read_text()
app = proto[proto.index("## Appendix C. The fixed sentences as the code holds them"):]
block = app[app.index("```\n") + 4:]
block = block[:block.index("\n```")]
T = {}
for ln in block.split("\n"):
    k, v = ln.split(": ", 1)
    assert k not in T, k
    T[k] = v
assert len(T) == 43, len(T)   # 1 rule, 22 set sentences, 3 horizon, 1 qualification, 7 clauses, 6 patterns, 3 words for U

# the bars as Appendix A registers them (name of the statistic, operator, threshold)
appA = proto[proto.index("## Appendix A."):proto.index("## Appendix B.")]
BAR_A = {m.group(1): (m.group(2), m.group(3), float(m.group(4))) for m in re.finditer(r"^bar (\S+): (\S+) (<=|>=) (\S+)$", appA, re.M)}
assert len(BAR_A) == 13, BAR_A
# the words of a bar as they stand in the sentences, read against Appendix A and section 7.3
WORDS = {
    "diff_P_C0": (r"share of near pairs right of P minus that of one refitted radius at least \+(\d\.\d+)", ">="),
    "abs_median_x_P": (r"abs\(median x\) of P at most (\d\.\d+)", "<="),
    "half_width_x_P": (r"half width of x of P at most (\d\.\d+)", "<="),
    "ratio_half_width_x_P_to_radii": (r"half width of x of P at most (\d\.\d+) times the half width of log10 rho_50 of the same orbits", "<="),
}
BARS_OF = {"A": ["A1", "A2"], "D": ["D1", "D2", "D3"], "C2": ["C2-1", "C2-2"], "L": ["L1", "L2"], "H": ["H1"], "U": ["U1", "U2"]}


def rx(template):
    """A regular expression that matches the template with any text in its {slots}."""
    out, pos, names = "", 0, []
    for m in re.finditer(r"\{([a-zA-Z0-9_]+)(?::[a-z])?\}", template):
        out += re.escape(template[pos:m.start()])
        name = m.group(1)
        if name in names:
            out += f"(?P={name})"
        else:
            names.append(name)
            out += f"(?P<{name}>.+?)"
        pos = m.end()
    return out + re.escape(template[pos:])


def fmt(v, sign=False):
    return f"{v:+.3f}" if sign else f"{v:.3f}"


concl_md = (TEST / "r3_conclusion.md").read_text()
concl = json.loads((TEST / "r3_conclusion.json").read_text())
md_bullets = dict(re.findall(r"^- \*\*([A-Za-z0-9-]+)\.\*\* (.*)$", concl_md, re.M))
res, problems = {}, []


def problem(**kw):
    problems.append(kw)


CLAUSE_ORDER = ["clause scope", "clause censored", "clause without_stratum", "clause c3_D", "clause nn", "clause x_law",
                "qualification for large displacements", "clause L_power"]
CLAUSE_SETS = {"clause scope": SETS, "clause censored": SETS, "clause without_stratum": ["A"], "clause c3_D": ["D"], "clause nn": ["A", "D", "C2"],
               "clause x_law": ["H", "U"], "qualification for large displacements": ["H", "U"], "clause L_power": ["L"]}

for s in SETS:
    d = TEST / s
    rep = json.loads((d / "analysis" / f"r3_analysis_{s}.json").read_text())
    rep_md = (d / "analysis" / f"r3_analysis_{s}.md").read_text()
    verdict = rep["verdict"]["set"]
    sent = rep["verdict"]["sentence"]
    r = {"verdict_report_json": verdict, "verdict_conclusion_json": concl["verdicts"][s]}
    # the same string in the four places
    r["same_in_conclusion_json"] = concl["sentences_of_the_sets"].get(s) == sent
    r["same_in_conclusion_md"] = md_bullets.get(s) == sent
    r["occurrences_in_report_md"] = rep_md.count(sent)
    if not (r["same_in_conclusion_json"] and r["same_in_conclusion_md"] and r["occurrences_in_report_md"] >= 1):
        problem(set=s, what="the sentence is not the same string in report .json, report .md, r3_conclusion.md and .json", detail=r)
    if verdict != concl["verdicts"][s]:
        problem(set=s, what="verdict differs between report and conclusion", report=verdict, conclusion=concl["verdicts"][s])
    key = f"set {s}, {verdict}"
    # base template + the clauses of 7.10 in their registered order, each optional, joined by one space
    pattern = "^" + rx(T[key]).replace("(?P<", "(?P<b_")
    pattern = re.sub(r"\(\?P=(\w+)\)", r"(?P=b_\1)", pattern)
    used = []
    for i, c in enumerate(CLAUSE_ORDER):
        if s in CLAUSE_SETS[c] and verdict != "uninformative":
            p = rx(T[c]).replace("(?P<", f"(?P<c{i}_")
            p = re.sub(r"\(\?P=(\w+)\)", rf"(?P=c{i}_\1)", p)
            pattern += f"(?P<has{i}> {p})?"
            used.append((i, c))
    m = re.match(pattern + "$", sent)
    r["is_the_template_with_only_its_slots_filled"] = bool(m)
    if not m:
        problem(set=s, what="sentence does not match its template plus the registered clauses", template=key)
        res[s] = r
        continue
    g = m.groupdict()
    r["template"] = key
    r["clauses_present_in_order"] = [c for i, c in used if g[f"has{i}"]]
    r["slots"] = {k: v for k, v in g.items() if not k.startswith("has") and v is not None}
    # no slot may swallow a sentence boundary of the template: a slot value holds no ". " followed by a capital
    for k, v in r["slots"].items():
        if re.search(r"\. [A-Z]", v) and not k.endswith(("_why", "_bars")):
            problem(set=s, what="a slot holds more than one sentence", slot=k, value=v)
    # ---- the slot values against the numbers of the report and my own counts
    table = list(csv.DictReader(open(d / "orbit_table.csv")))
    sel = json.loads((d / "selection.json").read_text())
    n_scope_mine = sum(1 for t in table if t["in_scope"] == "1" and t["complete"] == "1")
    chk = {}
    if verdict != "uninformative":
        chk["n"] = (g["b_n"], str(n_scope_mine))
        chk["N"] = (g["b_N"], "2,000")
        bars_txt = g["b_bars"].split("; ")
        chk["number_of_bars"] = (len(bars_txt), len(BARS_OF[s]))
        for bid, bt, bj in zip(BARS_OF[s], bars_txt, rep["bars"]):
            stat, op, thr = BAR_A[bid]
            wre, wop = WORDS[stat]
            mm = re.fullmatch(wre + r": observed ([+-]?\d\.\d{3})", bt)
            chk[f"bar {bid} words are those of {stat} {op} {thr:g}"] = (bool(mm) and wop == op and abs(float(mm.group(1)) - thr) < 1e-12, True)
            if mm:
                chk[f"bar {bid} observed"] = (mm.group(2), fmt(bj["observed"], stat.startswith("diff")))
                chk[f"bar {bid} id, statistic, threshold in report json"] = ((bj["id"], bj["statistic"], bj["op"], bj["value"]), (bid, stat, op, thr))
                # "met" as the registered operator gives it from the observed value of the report
                met = bj["observed"] >= thr if op == ">=" else bj["observed"] <= thr
                chk[f"bar {bid} met"] = (bj["met"], met)
        chk["verdict from the bars (7.10)"] = (verdict, "met" if all(b["met"] for b in rep["bars"]) else "not met")
        fs = sel["for_the_sentences"]
        walked = [e for e in sel["entries"]]
        ls_mine = sum(1 for e in walked if e["group"] in ("in_scope", "short_horizon", "out_of_scope_other"))
        oos_mine = sum(1 for e in walked if e["group"] in ("short_horizon", "out_of_scope_other"))
        i_sc = CLAUSE_ORDER.index("clause scope")
        chk["clause scope w"] = (g[f"c{i_sc}_w"], str(ls_mine))
        chk["clause scope k"] = (g[f"c{i_sc}_k"], str(oos_mine))
        chk["clause scope w, selection.json"] = (g[f"c{i_sc}_w"], str(fs["linearly_stable_candidates_examined"]))
        chk["clause scope k, selection.json"] = (g[f"c{i_sc}_k"], str(fs["of_them_out_of_scope"]))
        i_c = CLAUSE_ORDER.index("clause censored")
        cens_mine = sum(1 for t in table if t["in_scope"] == "1" and t["complete"] == "1" and t["rho50_code_v2_final"] not in ("0", "0.0"))
        chk["clause censored n"] = (g[f"c{i_c}_n"], str(n_scope_mine))
        chk["clause censored c"] = (g[f"c{i_c}_c"], str(cens_mine))
        chk["clause censored xc"] = (g[f"c{i_c}_xc"], fmt(rep["candidates"]["PE"]["median_x_with_coded_radii"], True))
        if s in ("A", "D", "C2"):
            i_n = CLAUSE_ORDER.index("clause nn")
            nd = rep["nearest_development_orbit"]
            # version 1 counted NN_band == "far" and found 0 in every set: the column holds the label
            # "far (more than 10 grid steps)". The registered definition (section 3.7, Appendix A:
            # "far: more than 10 grid steps") is applied here to the column NN_grid_steps instead.
            far_mine = sum(1 for t in table if t["in_scope"] == "1" and t["complete"] == "1" and float(t["NN_grid_steps"]) > 10)
            chk["clause nn"] = ([g[f"c{i_n}_{k}"] for k in ("s_nn", "s_p", "h_nn", "h_p", "far", "n", "x_far")],
                                [fmt(nd["near_accuracy_NN"]), fmt(nd["near_accuracy_P"]), fmt(nd["half_width_x_NN"]), fmt(nd["half_width_x_P"]),
                                 str(nd["in_scope_orbits_more_than_10_grid_steps_away"]), str(n_scope_mine), fmt(nd["median_x_P_on_them"], True)])
            chk["clause nn far, my count of NN_grid_steps above 10"] = (g[f"c{i_n}_far"], str(far_mine))
        if s == "A":
            i_w = CLAUSE_ORDER.index("clause without_stratum")
            st2_mine = sum(1 for t in table if t["in_scope"] == "1" and t["complete"] == "1" and t["stratum"] == "st2")
            bw = rep["without_stratum"]["bars_without_them"]
            chk["clause without_stratum"] = ([g[f"c{i_w}_m"], g[f"c{i_w}_level"], g[f"c{i_w}_bars"]],
                                             [str(st2_mine), "st2", "; ".join(f"bar {k}: observed {fmt(v['observed'], k == 'A1')}" for k, v in bw.items())])
        if s == "D":
            i_3 = CLAUSE_ORDER.index("clause c3_D")
            c3 = rep["c3_against_the_bars_on_x"]
            chk["clause c3_D"] = ([g[f"c{i_3}_{k}"] for k in ("c3", "a", "h", "verb")],
                                  [f"{rep['design']['c3']:g}", fmt(c3["abs_median_x"]), fmt(c3["half_width_x"]),
                                   "would have met" if (c3["abs_median_x"] <= 0.15 and c3["half_width_x"] <= 0.14) else "would not have met"])
        if s in ("H", "U"):
            i_x = CLAUSE_ORDER.index("clause x_law")
            xl = rep["x_law"]
            chk["clause x_law"] = ([g[f"c{i_x}_{k}"] for k in ("s_x", "s_b", "s_0", "s_p")],
                                   [fmt(xl["near_accuracy_power_law_in_X"]), fmt(xl["near_accuracy_one_radius_per_band"]), fmt(xl["near_accuracy_C0"]),
                                    fmt(xl["near_accuracy_P"])])
            i_q = CLAUSE_ORDER.index("qualification for large displacements")
            if g[f"has{i_q}"]:
                k, n = int(g[f"c{i_q}_k"]), int(g[f"c{i_q}_n"])
                chk["qualification is printed only above a quarter"] = (k / n > 0.25, True)
                chk["qualification n, m"] = ((n, int(g[f"c{i_q}_m"])), (n_scope_mine, n_scope_mine - k))
                ld_mine = sum(1 for t in table if t["in_scope"] == "1" and t["complete"] == "1" and t["large_displacement"] in ("1", "1.0", "True"))
                chk["qualification k, my count of the column large_displacement"] = (k, ld_mine)
            else:
                ld_mine = sum(1 for t in table if t["in_scope"] == "1" and t["complete"] == "1" and t["large_displacement"] in ("1", "1.0", "True"))
                chk["no qualification: at most a quarter flagged"] = (ld_mine / n_scope_mine <= 0.25, True)
        if s == "L":
            i_l = CLAUSE_ORDER.index("clause L_power")
            chk["clause L_power absent when the verdict is met"] = (bool(g[f"has{i_l}"]), False)
    else:
        chk["why"] = (g["b_why"], "; ".join(rep["informative"]["why_not"]))
    r["checks"] = {k: {"in_sentence": a, "expected": b, "equal": a == b} for k, (a, b) in chk.items()}
    for k, (a, b) in chk.items():
        if a != b:
            problem(set=s, what=f"slot check: {k}", in_sentence=a, expected=b)
    res[s] = r

# ---- A orbit-level and the horizon sentence of D
repA = json.loads((TEST / "A" / "analysis" / "r3_analysis_A.json").read_text())
ol = repA["orbit_level"]
m = re.fullmatch(rx(T[f"set A, orbit-level, {ol['verdict']}"]), ol["sentence"])
res["A-orbit"] = {"verdict": ol["verdict"], "template": f"set A, orbit-level, {ol['verdict']}", "is_the_template_with_only_its_slots_filled": bool(m),
                  "slots": m.groupdict() if m else None,
                  "same_in_conclusion_json": concl["sentences_of_the_sets"].get("A-orbit") == ol["sentence"],
                  "same_in_conclusion_md": md_bullets.get("A-orbit") == ol["sentence"],
                  "occurrences_in_report_md": (TEST / "A" / "analysis" / "r3_analysis_A.md").read_text().count(ol["sentence"])}
if m:
    exp = {"ref": "0.001", "N": "2,000", "ba": fmt(ol["bar"]["observed"]), "bar": "0.88", "ba_in": fmt(ol["in_scope_only_balanced_accuracy_P"])}
    res["A-orbit"]["checks"] = {k: {"in_sentence": m.group(k), "expected": v, "equal": m.group(k) == v} for k, v in exp.items()}
    for k, v in exp.items():
        if m.group(k) != v:
            problem(set="A-orbit", what=f"slot check: {k}", in_sentence=m.group(k), expected=v)
    if (ol["verdict"] == "met") != (ol["bar"]["observed"] >= 0.88) or BAR_A["A3"] != ("ba_ref_P", ">=", 0.88):
        problem(set="A-orbit", what="verdict against bar A3")
else:
    problem(set="A-orbit", what="sentence does not match its template")
if not (res["A-orbit"]["same_in_conclusion_json"] and res["A-orbit"]["same_in_conclusion_md"] and res["A-orbit"]["occurrences_in_report_md"] >= 1):
    problem(set="A-orbit", what="the sentence is not the same string in the four places", detail=res["A-orbit"])
hz_sent = concl["sentences_of_the_sets"].get("D-horizon")
hz_key = None
for k in ("closer", "not closer", "uninformative"):
    mm = re.fullmatch(rx(T[f"horizon hypothesis, {k}"]), hz_sent or "")
    if mm:
        hz_key = k
        res["D-horizon"] = {"template": f"horizon hypothesis, {k}", "is_the_template_with_only_its_slots_filled": True, "slots": mm.groupdict(),
                            "same_in_conclusion_md": md_bullets.get("D-horizon") == hz_sent,
                            "occurrences_in_report_md_of_D": (TEST / "D" / "analysis" / "r3_analysis_D.md").read_text().count(hz_sent)}
if hz_key is None:
    problem(set="D-horizon", what="sentence does not match a horizon template", sentence=hz_sent)
elif not res["D-horizon"]["same_in_conclusion_md"] or res["D-horizon"]["occurrences_in_report_md_of_D"] < 1:
    problem(set="D-horizon", what="the horizon sentence is not the same string in report and conclusion")

# ---- the pattern: the rule of section 11, written from the protocol text
def pattern_of(v):
    seven = ["A", "A-orbit", "D", "C2", "L", "H", "U"]
    if any(v.get(k) is None for k in seven) or all(v[k] == "uninformative" for k in seven):
        return "incomplete"            # "a report is missing, or every set is uninformative"
    if all(v[k] == "met" for k in seven):
        return "all sets"              # "all seven verdicts met"
    if all(v[k] == "met" for k in seven[:6]):
        return "seen families only"    # "A, A orbit-level, D, set C2, L and H met; U anything else"
    if all(v[k] == "met" for k in seven[:4]) and all(v[k] == "not met" for k in ("L", "H", "U")):
        return "catalogue families only"
    if all(v[k] == "not met" for k in seven):
        return "none"
    return "mixed"


v_reports = {s: res[s]["verdict_report_json"] for s in SETS}
v_reports["A-orbit"] = ol["verdict"]
pat = pattern_of(v_reports)
U_words = T.get(f"words for set U, {v_reports['U']}")
sent_mine = T[f"pattern {pat}"].replace("{N}", "2,000").replace("{U}", U_words or "?")
res["pattern"] = {"verdicts_from_the_six_reports": v_reports, "verdicts_in_conclusion_json": concl["verdicts"],
                  "pattern_by_my_reading_of_section_11": pat, "pattern_in_conclusion_json": concl["pattern"],
                  "pattern_line_in_conclusion_md": re.search(r"^\*\*Pattern: (.*?)\.\*\* (.*)$", concl_md, re.M).group(1),
                  "sentence_equals_template_with_N_and_U_filled": concl["sentence"] == sent_mine,
                  "sentence_in_md_equals_json": re.search(r"^\*\*Pattern: (.*?)\.\*\* (.*)$", concl_md, re.M).group(2) == concl["sentence"],
                  "listing_line_in_md": re.search(r"^Verdicts: (.*)\.$", concl_md, re.M).group(1), "listing_in_json": concl["listing"]}
p_ = res["pattern"]
if not (pat == concl["pattern"] == p_["pattern_line_in_conclusion_md"] and p_["sentence_equals_template_with_N_and_U_filled"]
        and p_["sentence_in_md_equals_json"] and v_reports == concl["verdicts"] and p_["listing_line_in_md"] == concl["listing"]):
    problem(set="all", what="pattern or its sentence", detail=p_)
# every line of r3_conclusion.md is one I can name
lines = [l for l in concl_md.split("\n") if l.strip()]
kinds = []
for l in lines:
    if l == "# Round 3: the overall conclusion": kinds.append("title")
    elif l.startswith("Written by `experiments/110_round3_test/r3_analyse.py --conclude`"): kinds.append("header")
    elif l.startswith("**Pattern: "): kinds.append("pattern")
    elif l.startswith("Verdicts: "): kinds.append("verdicts")
    elif l.startswith("Checksum of the freeze manifest"): kinds.append("manifest")
    elif l.startswith("Seal of the fixed predictions"): kinds.append("seals")
    elif l == "## The sets, each by its own sentence": kinds.append("heading")
    elif re.match(r"- \*\*(A|A-orbit|D|D-horizon|C2|L|H|U)\.\*\* ", l): kinds.append("bullet")
    else:
        kinds.append("OTHER")
        problem(set="all", what="a line of r3_conclusion.md that I cannot name", line=l[:200])
res["conclusion_md_lines"] = {k: kinds.count(k) for k in dict.fromkeys(kinds)}
res["bullets_in_conclusion_md"] = list(md_bullets)
res["problems"] = problems
write_out("s5_sentences.json", json.dumps(res, indent=1) + "\n")
for k, v in res.items():
    if k in SETS or k in ("A-orbit", "D-horizon"):
        print(k, "| template:", v.get("template"), "| matches:", v.get("is_the_template_with_only_its_slots_filled"), "| clauses:", v.get("clauses_present_in_order"),
              "| same in conclusion md/json:", v.get("same_in_conclusion_md"), v.get("same_in_conclusion_json"),
              "| in report md:", v.get("occurrences_in_report_md", v.get("occurrences_in_report_md_of_D")),
              "| slot checks:", sum(c["equal"] for c in v.get("checks", {}).values()), "of", len(v.get("checks", {})))
print("pattern:", json.dumps(res["pattern"], indent=1)[:1500])
print("conclusion md lines:", res["conclusion_md_lines"], res["bullets_in_conclusion_md"])
print("PROBLEMS", len(problems))
for p in problems:
    print("  ", json.dumps(p)[:900])
