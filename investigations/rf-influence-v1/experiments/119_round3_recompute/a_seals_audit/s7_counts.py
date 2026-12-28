"""Item 7: the counts printed in the six reports against selection.json, predictions.csv, my own
recount of the entries, and LOGBOOK entry 20. Read-only, own code."""
import ast
import collections
import csv
import json
import math
import re

from common import SETS, TEST, logbook_entry, write_out

e20 = logbook_entry(20)
log = {}
for s in SETS:
    m = re.search(r"^\| " + re.escape(s) + r" \| [\d:]+ \| [\d:]+ \| (\d+) \| (\d+) \| ([\d,]+) of ([\d,]+) \| (.*?) \| `", e20, re.M)
    sel = {}
    for part in m.group(5).split(", "):
        n, name = part.split(" ", 1)
        sel[{"in scope": "in_scope", "linearly unstable": "linearly_unstable", "short-horizon": "short_horizon"}[name]] = int(n)
    log[s] = {"workers": int(m.group(1)), "exit": int(m.group(2)), "walked": int(m.group(3).replace(",", "")),
              "candidates": int(m.group(4).replace(",", "")), "selected_by_group": sel}
# other counts that entry 20 states in words
log_words = {
    "A": {"linearly_stable_examined": 143, "out_of_scope": 15, "short_horizon": 9, "out_of_scope_other": 6, "in_scope": 128, "cap_binds": 0},
    "D": {"K_3_for_all": 128, "cap_binds": 0},
    "C2": {"named_under_data_reached": 0, "cap_binds": 0},
    "L": {"cap_binds": 37},
    "H": {"cap_binds": 4, "linearly_unstable": 1, "large_displacement": 32},
    "U": {"cap_binds": 0, "large_displacement": 43, "every_candidate_abstains_among_walked": 1},
}
for k, pat in {"A143": "Set A: 143 linearly stable candidates examined, 15 out of scope (9 short-horizon, 6 other)", "D": "Set D: K = 3 for all 128",
               "cap": "binds on 37 of 64 in-scope orbits of L, 4 of 64 of H, and on none of",
               "H": "Set H: 1 linearly unstable orbit", "ld": "32 of 64 in H, 43 of 64 in U",
               "U": "Set U: one walked candidate for which every candidate radius abstains"}.items():
    assert re.sub(r"\s+", " ", pat) in re.sub(r"\s+", " ", e20), pat


def rho50(ladder, shares):
    if shares[0] < 0.5:
        return ladder[0] / 3, -1
    for j in range(len(ladder) - 1):
        if shares[j] >= 0.5 and shares[j + 1] < 0.5:
            t = (shares[j] - 0.5) / (shares[j] - shares[j + 1])
            return ladder[j] * (ladder[j + 1] / ladder[j]) ** t, 0
    return ladder[-1] * 3, 1


rows, mism, out = [], [], {}


def cmp(s, what, got, want, src):
    ok = got == want
    rows.append(f"{s}\t{what}\t{got}\t{want}\t{src}\t{'equal' if ok else 'DIFFERS'}")
    if not ok:
        mism.append({"set": s, "what": what, "report_or_first_value": got, "other_value": want, "other_source": src})


for s in SETS:
    d = TEST / s
    md = (d / "analysis" / f"r3_analysis_{s}.md").read_text()
    rep = json.loads((d / "analysis" / f"r3_analysis_{s}.json").read_text())
    sel = json.loads((d / "selection.json").read_text())
    pred = list(csv.DictReader(open(d / "predictions.csv")))
    table = list(csv.DictReader(open(d / "orbit_table.csv")))
    tm = json.loads((d / "tables_meta.json").read_text())
    ladder = tm["rho_ladder"]
    # --- what the report prints
    sec = md[md.index("## Counts\n"):md.index("## Is the set informative?")]
    printed = {m.group(1): int(m.group(2)) for m in re.finditer(r"^\| ([^|]+?) \| (\d+) \|$", sec, re.M)}
    m1 = re.search(r"Candidates: (\d+); walked: (\d+); by group: (\{.*?\})\. Linearly stable candidates examined: (\d+); of them out of scope: (\d+) "
                   r"\(measured: (\d+)\)\. Predictions that failed on a candidate not found linearly unstable .*?: (\d+)\.", md)
    st1 = {"candidates": int(m1.group(1)), "walked": int(m1.group(2)), "by_group": ast.literal_eval(m1.group(3)),
           "linearly_stable_examined": int(m1.group(4)), "out_of_scope": int(m1.group(5)), "out_of_scope_measured": int(m1.group(6)),
           "predictions_failed": int(m1.group(7))}
    nb = re.search(r"Neighbours of in-scope orbits: (\d+); of these with a technical label .*?: (\d+)\.", md)
    # --- my recount of selection.json entries
    ent = sel["entries"]
    walked_g = dict(collections.Counter(e["group"] for e in ent))
    selected_g = dict(collections.Counter(e["group"] for e in ent if e["selected"]))
    ls_groups = ("in_scope", "short_horizon", "out_of_scope_other")
    ls = sum(v for k, v in walked_g.items() if k in ls_groups)
    oos = sum(v for k, v in walked_g.items() if k in ("short_horizon", "out_of_scope_other"))
    oos_meas = sum(v for k, v in selected_g.items() if k in ("short_horizon", "out_of_scope_other"))
    # walked: stage 1, report, selection.json header, my recount, logbook
    cmp(s, "candidates", st1["candidates"], sel["n_candidates"], "selection.json n_candidates")
    cmp(s, "candidates", st1["candidates"], log[s]["candidates"], "LOGBOOK entry 20")
    cmp(s, "candidates walked", st1["walked"], sel["n_walked"], "selection.json n_walked")
    cmp(s, "candidates walked", st1["walked"], len(ent), "my count of selection.json entries")
    cmp(s, "candidates walked", st1["walked"], log[s]["walked"], "LOGBOOK entry 20")
    cmp(s, "walked by group", st1["by_group"], sel["walked_by_group"], "selection.json walked_by_group")
    cmp(s, "walked by group", st1["by_group"], walked_g, "my count of selection.json entries")
    cmp(s, "walk indices are 0..n-1 in order", [e["walk_index"] for e in ent], list(range(len(ent))), "my check of selection.json entries")
    cmp(s, "linearly stable candidates examined", st1["linearly_stable_examined"], ls, "my count of entries (in scope, short horizon, other out of scope)")
    cmp(s, "linearly stable candidates examined", st1["linearly_stable_examined"], sel["for_the_sentences"]["linearly_stable_candidates_examined"], "selection.json for_the_sentences")
    cmp(s, "of them out of scope", st1["out_of_scope"], oos, "my count of entries")
    cmp(s, "of them out of scope", st1["out_of_scope"], sel["for_the_sentences"]["of_them_out_of_scope"], "selection.json for_the_sentences")
    cmp(s, "out of scope and measured", st1["out_of_scope_measured"], oos_meas, "my count of entries")
    cmp(s, "linearly unstable walked", st1["by_group"].get("linearly_unstable", 0), walked_g.get("linearly_unstable", 0), "my count of entries")
    # selected
    cmp(s, "selected (orbits in table)", printed["orbits in table"], sel["n_selected"], "selection.json n_selected")
    cmp(s, "selected (orbits in table)", printed["orbits in table"], sum(selected_g.values()), "my count of selected entries")
    cmp(s, "selected (orbits in table)", printed["orbits in table"], len(pred), "rows of predictions.csv")
    cmp(s, "selected (orbits in table)", printed["orbits in table"], len(table), "rows of orbit_table.csv")
    cmp(s, "selected (orbits in table)", printed["orbits in table"], sum(log[s]["selected_by_group"].values()), "LOGBOOK entry 20 (sum of the groups named)")
    cmp(s, "selected by group", selected_g, sel["selected_by_group"], "selection.json selected_by_group against my count")
    cmp(s, "selected by group", selected_g, dict(collections.Counter(r["group"] for r in pred)), "predictions.csv column group against my count of entries")
    cmp(s, "selected by group", selected_g, log[s]["selected_by_group"], "LOGBOOK entry 20 against my count of entries")
    # the table of counts of the report against predictions.csv
    p_in = sum(1 for r in pred if r["in_scope"] == "1")
    p_ls = sum(1 for r in pred if r["linearly_stable"] == "1")
    p_lu = sum(1 for r in pred if r["group"] == "linearly_unstable")
    p_sh = sum(1 for r in pred if r["group"] == "short_horizon")
    p_oo = sum(1 for r in pred if r["group"] == "out_of_scope_other")
    cmp(s, "in scope", printed["in scope"], p_in, "predictions.csv in_scope == 1")
    cmp(s, "in scope", printed["in scope"], selected_g.get("in_scope", 0), "my count of selected entries of group in_scope")
    cmp(s, "in scope", printed["in scope"], log[s]["selected_by_group"]["in_scope"], "LOGBOOK entry 20")
    cmp(s, "linearly stable", printed["linearly stable"], p_ls, "predictions.csv linearly_stable == 1")
    cmp(s, "linearly unstable", printed["linearly unstable"], p_lu, "predictions.csv group linearly_unstable")
    cmp(s, "linearly unstable", printed["linearly unstable"], log[s]["selected_by_group"].get("linearly_unstable", 0), "LOGBOOK entry 20")
    cmp(s, "linearly unstable", printed["linearly unstable"], sum(1 for r in pred if r["verdict"] == "unstable"), "predictions.csv verdict == unstable")
    cmp(s, "undecided", printed["undecided"], sum(1 for r in pred if r["verdict"] not in ("stable", "unstable")), "predictions.csv verdict")
    cmp(s, "short horizon only", printed["short horizon only"], p_sh, "predictions.csv group short_horizon")
    cmp(s, "short horizon only", printed["short horizon only"], log[s]["selected_by_group"].get("short_horizon", 0), "LOGBOOK entry 20")
    cmp(s, "other out of scope linearly stable", printed["other out of scope linearly stable"], p_oo, "predictions.csv group out_of_scope_other")
    cmp(s, "negative controls scored", printed["negative controls scored"], p_lu, "predictions.csv group linearly_unstable (all complete)")
    cmp(s, "in scope scored", printed["in scope scored"], sum(1 for r in table if r["in_scope"] == "1" and r["complete"] == "1"), "orbit_table.csv in scope and complete")
    cmp(s, "abstentions PE", printed["abstentions PE"], sum(1 for r in pred if r["in_scope"] == "1" and r["P_abstains"] == "1"), "predictions.csv P_abstains")
    cmp(s, "infinite PE", printed["infinite PE"], sum(1 for r in pred if r["in_scope"] == "1" and r["P_infinite"] == "1"), "predictions.csv P_infinite")
    cap = sum(1 for r in pred if r["in_scope"] == "1" and float(r["PE"]) < float(r["rho_geo"]))
    cmp(s, "cap binds in scope", printed["cap binds in scope"], cap, "predictions.csv PE < rho_geo")
    cmp(s, "cap binds in scope", printed["cap binds in scope"], sum(1 for r in pred if r["in_scope"] == "1" and r["PE_binds"] == "1"), "predictions.csv PE_binds")
    cmp(s, "cap binds in scope", printed["cap binds in scope"], log_words[s]["cap_binds"], "LOGBOOK entry 20 (words)")
    # P = min(rho_geo, 1.41 / E_perp), from the columns of predictions.csv
    worst = 0.0
    for r in pred:
        if r["in_scope"] == "1":
            p_mine = min(float(r["rho_geo"]), 1.41 / float(r["E_perp"]))
            worst = max(worst, abs(p_mine - float(r["PE"])) / p_mine, abs(float(r["P"]) - float(r["PE"])) / p_mine)
    cmp(s, "P equals PE equals min(rho_geo, 1.41/E_perp) to 1e-12 on in-scope orbits", worst < 1e-12, True, f"predictions.csv (largest relative difference {worst:.1e})")
    # near pairs, with my own rho_50 from share_curves.csv
    sh = collections.defaultdict(dict)
    for r in csv.DictReader(open(d / "share_curves.csv")):
        if r["which"] == "final":
            sh[r["orbit_id"]][int(r["rho_index"])] = int(r["n_regular_v2"]) / int(r["n"])
    near = near_yes = 0
    for r in table:
        if r["in_scope"] == "1" and r["complete"] == "1":
            shares = [sh[r["orbit_id"]][j] for j in range(len(ladder))]
            r50, code = rho50(ladder, shares)
            for j, rung in enumerate(ladder):
                if abs(math.log10(rung / r50)) <= 0.5 + 1e-12:
                    near += 1
                    near_yes += shares[j] >= 0.5
    cmp(s, "near pairs in scope", printed["near pairs in scope"], near, "my count (rho_50 from share_curves.csv, protocol section 2)")
    cmp(s, "near pairs in scope", rep["counts"]["near_pairs_in_scope"], near, "report .json against my count")
    cmp(s, "near pairs in scope, measured yes", rep["counts"]["near_pairs_in_scope_measured_yes"], near_yes, "report .json against my count")
    cmp(s, "neighbours of in-scope orbits", int(nb.group(1)), p_in * len(ladder) * 32, "in scope x rungs x 32")
    # the printed table equals the json twin
    for k, v in printed.items():
        kk = k.replace(" ", "_")
        if kk in rep["counts"]:
            cmp(s, f"report .md against .json: {k}", v, rep["counts"][kk], "report .json counts")
    cmp(s, "report .json selection_counts", {k: rep["selection_counts"][k] for k in ("n_candidates", "n_walked", "walked_by_group", "selected_by_group", "for_the_sentences")},
        {k: sel[k] for k in ("n_candidates", "n_walked", "walked_by_group", "selected_by_group", "for_the_sentences")}, "selection.json")
    # what entry 20 says in words
    w = log_words[s]
    if s == "A":
        cmp(s, "entry 20: 143 examined, 15 out of scope (9 short-horizon, 6 other), 128 in scope",
            [w["linearly_stable_examined"], w["out_of_scope"], w["short_horizon"], w["out_of_scope_other"], w["in_scope"]],
            [ls, oos, walked_g.get("short_horizon", 0), walked_g.get("out_of_scope_other", 0), walked_g.get("in_scope", 0)], "my count of entries")
    if s == "D":
        cmp(s, "entry 20: K = 3 for all 128", dict(collections.Counter(r["K"] for r in pred)), {"3": 128}, "predictions.csv column K")
    if s == "C2":
        cmp(s, "entry 20: draw positions 435 and 765 not reached", max(e["walk_index"] for e in ent) < 435, True, "selection.json walk_index")
    if s in ("H", "U"):
        cmp(s, "entry 20: large displacement", w["large_displacement"], sum(1 for r in pred if r["in_scope"] == "1" and r["large_displacement"] == "1"),
            "predictions.csv large_displacement")
    if s == "U":
        cmp(s, "entry 20: one walked candidate for which every candidate radius abstains", w["every_candidate_abstains_among_walked"],
            sel["counted_among_the_walked_orbits"]["every_candidate_abstains"], "selection.json counted_among_the_walked_orbits")
    for k in ("P_abstains", "K_and_m_disagree", "preparation_or_prediction_failed"):
        cmp(s, f"entry 20: none of {k}", sel["counted_among_the_walked_orbits"][k], 0, "selection.json")
    out[s] = {"report_counts_table": printed, "report_stage1_line": st1, "my_walked_by_group": walked_g, "my_selected_by_group": selected_g,
              "logbook_entry20": log[s], "near_pairs_mine": near, "near_pairs_measured_yes_mine": near_yes,
              "counted_not_measured": sel["counted_not_measured"], "counted_among_the_walked_orbits": sel["counted_among_the_walked_orbits"],
              "candidates_computed_beyond_the_stop_because_of_the_pool_size": sel["candidates_computed_beyond_the_stop_because_of_the_pool_size"]}
    print(s, "walked", st1["walked"], "of", st1["candidates"], "| by group", walked_g, "| selected", selected_g, "| near pairs", near, "| in scope", printed["in scope"],
          "| lin. unstable", printed["linearly unstable"], "| ls examined", ls, "out of scope", oos, flush=True)
out["comparisons"] = len(rows)
out["mismatches"] = mism
write_out("s7_counts.json", json.dumps(out, indent=1) + "\n")
write_out("s7_counts_comparisons.tsv", "set\twhat\tvalue\tother_value\tother_source\tresult\n" + "\n".join(rows) + "\n")
print("comparisons", len(rows), "mismatches", len(mism))
for m in mism:
    print("MISMATCH", json.dumps(m)[:500])
