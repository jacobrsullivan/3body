#!/usr/bin/env python3
"""Experiment 082: comparison of the independent recomputation with the frozen pipeline's analysis.

Reads  results/082_opening1_recompute/recompute.json, extras.json, sample_draw_check.json
and    results/080_lockbox/liliao_large__nonhier135445/analysis_before_postfreeze/
           summary.json, verdicts.json, orbit_table.csv
Writes results/082_opening1_recompute/comparison.md and comparison.json.

Status of a row:
  CONFIRMED            counts equal; deterministic real numbers equal to 1e-9 relative (or 1e-12
                       absolute)
  CONFIRMED (MC)       an end of a bootstrap interval: the pipeline's value lies inside the range
                       of this script's 20 seeds widened by 3 standard deviations (the random
                       streams differ by construction)
  DIFFERS              anything else; the cause is given where it was found
  NO COUNTERPART       computed here, not in the pipeline's summary (or the reverse)

Usage: .env/bin/python experiments/082_opening1_recompute/compare.py
"""
import csv
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "results" / "082_opening1_recompute"
AN = ROOT / "results" / "080_lockbox" / "liliao_large__nonhier135445" / "analysis_before_postfreeze"

R = json.load(open(OUT / "recompute.json"))
E = json.load(open(OUT / "extras.json"))
D = json.load(open(OUT / "sample_draw_check.json"))
P = json.load(open(AN / "summary.json"))
V = json.load(open(AN / "verdicts.json"))["verdicts"]

rows = []   # section, quantity, pipeline, mine, status, note


def fmt(x):
    if isinstance(x, float):
        return f"{x:.6g}" if (abs(x) >= 1e-4 or x == 0) else f"{x:.4e}"
    return str(x)


def add(section, name, pipe, mine, kind="exact", note="", mc=None, confirmatory=True):
    if pipe is None and kind != "none":
        status = "NO COUNTERPART"
    elif kind == "none":
        status = "NO COUNTERPART"
    elif kind == "exact":
        status = "CONFIRMED" if pipe == mine else "DIFFERS"
    elif kind == "float":
        ok = (pipe == mine) or (isinstance(pipe, (int, float)) and isinstance(mine, (int, float))
                                and abs(pipe - mine) <= max(1e-12, 1e-9 * max(abs(pipe), abs(mine))))
        status = "CONFIRMED" if ok else "DIFFERS"
    elif kind == "mc":
        lo, hi, sd = mc
        status = "CONFIRMED (MC)" if (lo - 3 * sd <= pipe <= hi + 3 * sd) else "DIFFERS"
        note = (note + " " if note else "") + f"range of 20 seeds here [{lo:.4f}, {hi:.4f}], sd {sd:.4f}"
    else:
        raise ValueError(kind)
    rows.append({"section": section, "quantity": name, "pipeline": pipe, "mine": mine, "status": status,
                 "note": note, "kind": "confirmatory" if confirmatory else "reported beside / descriptive"})


# ------------------------------------------------------------------ (a)
ps = P["sample"]
for s, n in ps["population"].items():
    add("a", f"population of stratum {s}", n, R["a_labels"]["population"][s])
for v, n in ps["verdicts_family"].items():
    add("a", f"orbits with rung-0 verdict {v}", n, R["a_labels"]["verdicts"][v])
add("a", "decided orbits outside every stratum", ps["not_in_any_stratum"]["n"], len(R["a_labels"]["decided_not_in_any_stratum"]))
add("a", "undecided orbits by margin stratum", ps["undecided_margin_strata"], R["a_labels"]["undecided_by_margin_stratum"])
add("a", "sampled orbits", 417, R["a_sample"]["n_sample"])
add("a", "ladder: sent / decided / still undecided",
    [ps["ladder"]["sent"], ps["ladder"]["decided"], ps["ladder"]["still_undecided"]],
    [R["a_sample"]["ladder"]["records"], sum(v for k, v in R["a_sample"]["ladder"]["verdicts"].items() if k != "undecided"),
     R["a_sample"]["ladder"]["verdicts"].get("undecided", 0)])
add("a", "the 417 sampled ids and their draw order re-drawn with the rule read in the code (seed 20261224)",
    True, D["sample_reproduced_exactly"],
    note="not reproducible from README/CHANGES/PROTOCOL alone: the stream is SeedSequence([seed, crc32('source:subset'), stratum index]); "
         "14 documented-looking guesses failed; rule then read in run_regular_test.py and re-implemented in check_sample_draw.py")
add("a", "label of record, final stratum and S_bin of every sampled orbit recomputed from labels.jsonl / ladder.jsonl: mismatches",
    0, len(R["a_sample"]["label_of_record_mismatch"]) + len(R["a_sample"]["final_stratum_mismatch"]) + len(R["a_sample"]["S_bin_mismatch"]))

# ------------------------------------------------------------------ (b) per orbit
orb = R["orbits"]
mism = {"share_primary": 0, "share_with_drift": 0, "Y_primary": 0, "Y_with_drift": 0, "rho50_code": 0, "rho50_value": 0,
        "rho50_code_drift": 0, "rho50_value_drift": 0, "S_bin": 0, "stratum": 0}
n_orb = 0
kind_code = {"inside": 0, "below": -1, "above": 1}
with open(AN / "orbit_table.csv") as f:
    for r in csv.DictReader(f):
        o = orb[r["id"]]; n_orb += 1
        for lab, key in (("primary", "share_primary"), ("with_drift", "share_with_drift")):
            mine = [c / (64 if j == 2 else 32) for j, c in enumerate(o[lab]["n_regular"])]
            theirs = [float(r[f"{key}_rho{j}"]) for j in range(9)]
            if any(abs(a - b) > 1e-12 for a, b in zip(mine, theirs)):
                mism[key] += 1
        mism["Y_primary"] += int(r["Y_primary"]) != o["primary"]["Y"]
        mism["Y_with_drift"] += int(r["Y_with_drift"]) != o["with_drift"]["Y"]
        mism["S_bin"] += int(r["S_bin"]) != o["S_bin"]
        mism["stratum"] += r["stratum"] != o["stratum"]
        for lab, ck, vk, mc_, mv in (("primary", "rho50_code_primary", "rho50_primary", "rho50_code", "rho50_value"),
                                     ("with_drift", "rho50_code_with_drift", "rho50_with_drift", "rho50_code_drift", "rho50_value_drift")):
            mism[mc_] += int(r[ck]) != kind_code[o[lab]["rho50_kind"]]
            a, b = float(r[vk]), o[lab]["rho50_coded"]
            mism[mv] += abs(a - b) > 1e-9 * max(abs(a), abs(b))
add("b", "orbits in the pipeline's orbit table", n_orb, len(orb))
add("b", "orbits whose nine shares (primary label, N = 2,000) differ", 0, mism["share_primary"])
add("b", "orbits whose nine shares (with the drift test) differ", 0, mism["share_with_drift"], confirmatory=False)
add("b", "orbits whose Y (primary; 64 neighbours at rho = 1e-4) differs", 0, mism["Y_primary"])
add("b", "orbits whose Y (with the drift test) differs", 0, mism["Y_with_drift"], confirmatory=False)
add("b", "orbits whose rho_50 censoring code (primary) differs", 0, mism["rho50_code"])
add("b", "orbits whose rho_50 value (primary; censored coded rho_min/3, rho_max x 3) differs", 0, mism["rho50_value"])
add("b", "orbits whose rho_50 code / value (with the drift test) differs", [0, 0], [mism["rho50_code_drift"], mism["rho50_value_drift"]], confirmatory=False)
for row in P["o1_o3"]["rows"]:
    s = row["stratum"]
    if s == "undecided":
        continue
    mine_y = {lab: R["c_h_regular"]["labels"][lab]["per_final_stratum"][s]["Y1"] for lab in R["c_h_regular"]["labels"]}
    add("b", f"{s}: orbits with Y = 1 by label (primary, drift, dep 30, dep 100, dep off)",
        [row["Y1_by_label"][k] for k in ("primary", "with_drift", "departure_30", "departure_100", "departure_off")],
        [mine_y[k] for k in ("primary", "with_drift", "departure_30", "departure_100", "departure_off")])
    cls_p = {k: v for k, v in row["neighbour_labels_at_y_rho"].items() if v}
    cls_m = {k: v for k, v in E["E1_classes_at_y_rung_by_final_stratum"].get(s, {}).items() if v}
    add("b", f"{s}: neighbour classes at the rung of Y", cls_p, cls_m, confirmatory=False,
        note="second pass (written after the summary was opened)")
    add("b", f"{s}: Y = 1 at the check horizon N = 1,000", row["Y1_primary_check_horizon"],
        R["c_h_regular"]["extra_horizon_1000_primary"]["per_final_stratum"][s]["Y1"], confirmatory=False)

# ------------------------------------------------------------------ (c)
mcb = E["E6_weighted_bal_acc_bootstrap_ends_over_20_seeds"]
for lab in ("primary", "with_drift", "departure_30", "departure_100", "departure_off"):
    p = P["h_regular"][lab]["stats"]; pv = P["h_regular"][lab]["verdict"]; m = R["c_h_regular"]["labels"][lab]
    conf = lab == "primary"
    t = p["table"]; mt = m["table_counts"]
    add("c", f"[{lab}] 2 x 2 table S1Y1 / S1Y0 / S0Y1 / S0Y0", [t["S1_Y1"], t["S1_Y0"], t["S0_Y1"], t["S0_Y0"]],
        [mt["s1y1"], mt["s1y0"], mt["s0y1"], mt["s0y0"]], confirmatory=conf)
    wt = p["weighted_table_family_scaled"]; mw = m["table_weighted"]
    add("c", f"[{lab}] weighted table (family-scaled)", [round(wt[k], 6) for k in ("S1_Y1", "S1_Y0", "S0_Y1", "S0_Y0")],
        [round(mw[k], 6) for k in ("s1y1", "s1y0", "s0y1", "s0y0")], confirmatory=conf)
    hs = p["healthy_stable_with_Y1"]
    add("c", f"[{lab}] bar (i): Y = 1 among linearly stable, margin > 1e-2 (count, n)", [hs["count_Y1"], hs["n"]],
        [m["bar_i"]["Y1"], m["bar_i"]["n_orbits"]], confirmatory=conf)
    add("c", f"[{lab}] bar (i): exact 95 % lower bound (needs >= 0.85)", hs["exact_lower_bound"], m["bar_i"]["exact_lower_95"], "float", confirmatory=conf)
    u = p["unstable_with_Y1"]
    add("c", f"[{lab}] bar (ii): Y = 1 among linearly unstable (count, n)", [u["count"], u["n_unstable"]],
        [m["bar_ii"]["Y1"], m["bar_ii"]["n_orbits"]], confirmatory=conf)
    add("c", f"[{lab}] bar (ii): counts per stratum k_i", [x["k"] for x in u["strata"]], m["bar_ii"]["k"], confirmatory=conf)
    add("c", f"[{lab}] bar (ii): weighted share", u["share_weighted"], m["bar_ii"]["weighted_share"], "float", confirmatory=conf)
    add("c", f"[{lab}] bar (ii): exact 95 % upper bound (needs <= 0.05)", u["exact_upper_bound"], m["bar_ii"]["exact_upper_95"], "float", confirmatory=conf)
    add("c", f"[{lab}] weighted balanced accuracy", p["balanced_accuracy_weighted"], m["bal_acc_weighted"], "float", confirmatory=False)
    if lab == "primary":
        add("c", f"[{lab}] weighted balanced accuracy, bootstrap lower end", p["balanced_accuracy_weighted_ci"][0], m["bal_acc_weighted_bootstrap_95"][0],
            "mc", mc=(mcb["lower_min"], mcb["lower_max"], mcb["lower_sd"]), confirmatory=False)
        add("c", f"[{lab}] weighted balanced accuracy, bootstrap upper end", p["balanced_accuracy_weighted_ci"][1], m["bal_acc_weighted_bootstrap_95"][1],
            "mc", mc=(mcb["upper_min"], mcb["upper_max"], mcb["upper_sd"]), confirmatory=False)
    add("c", f"[{lab}] weighted balanced accuracy with the unstable share at its upper bound",
        p["balanced_accuracy_weighted_with_unstable_share_at_its_upper_bound"], m["bal_acc_weighted_with_unstable_share_at_upper_bound"], "float", confirmatory=False)
    add("c", f"[{lab}] balanced accuracy on the sample, unweighted (the pipeline's key 'balanced_accuracy_equal_strata')",
        p["balanced_accuracy_equal_strata"], m["bal_acc_sample_unweighted"], "float", confirmatory=False,
        note=f"naming: this is the unweighted sample value; with every stratum given equal weight the value here is {m['bal_acc_equal_strata']:.4f}")
    add("c", f"[{lab}] H-regular verdict by the bar", pv["verdict"], m["verdict"], confirmatory=conf)
add("c", "H-regular verdict (verdicts.json)", V["h_regular"]["verdict"], R["c_h_regular"]["labels"]["primary"]["verdict"])
add("c", "undecided sampled orbits left after the ladder (three ways coincide when 0)", P["h_regular"]["primary"]["undecided_in_sample"], R["c_h_regular"]["n_still_undecided"])

# ------------------------------------------------------------------ (d)
mcd = E["E6_S4_minus_S0_bootstrap_ends_over_20_seeds"]
kmap = {"S0": "S0_margin", "S1": "S1_resdist", "S2": "S2_twist_reach", "S3": "S3_nf_radius", "S4": "S4_combined", "S5": "S5_twist_cond"}
for lab in ("primary", "with_drift"):
    p = P["h_graded"][lab]; m = R["d_h_graded"]["labels"][lab]
    conf = lab == "primary"
    add("d", f"[{lab}] linearly stable sampled orbits with a computable twist", p["n"], m["n"], confirmatory=conf)
    add("d", f"[{lab}] rho_50 inside / below / above the ladder", [p["rho50_inside_ladder"], p["rho50_below_ladder"], p["rho50_above_ladder"]],
        [m["rho50_inside"], m["rho50_below"], m["rho50_above"]], confirmatory=conf)
    add("d", f"[{lab}] censored share (uninformative above 1/3)", p["censored_share"], m["censored_share"], "float", confirmatory=conf)
    for k, kk in kmap.items():
        add("d", f"[{lab}] Spearman({k}, rho_50)", p["spearman"][k]["rho"], m["spearman"][kk], "float", confirmatory=conf and k in ("S0", "S4"))
    add("d", f"[{lab}] Spearman(S4) - Spearman(S0) (needs >= 0.10)", p["difference"]["S4-S0"]["value"], m["S4_minus_S0"], "float", confirmatory=conf)
    add("d", f"[{lab}] S2 - S0, S3 - S0, S4 - S1", [round(p["difference"][k]["value"], 10) for k in ("S2-S0", "S3-S0", "S4-S1")],
        [round(m[k], 10) for k in ("S2_minus_S0", "S3_minus_S0", "S4_minus_S1")], confirmatory=False)
    if lab == "primary":
        add("d", f"[{lab}] S4 - S0: bootstrap 95 % lower end, resampling inside strata (needs > 0)", p["difference"]["S4-S0"]["ci"][0],
            m["bootstrap_within_strata_95"]["S4_minus_S0"][0], "mc", mc=(mcd["lower_min"], mcd["lower_max"], mcd["lower_sd"]))
        add("d", f"[{lab}] S4 - S0: bootstrap 95 % upper end", p["difference"]["S4-S0"]["ci"][1],
            m["bootstrap_within_strata_95"]["S4_minus_S0"][1], "mc", mc=(mcd["upper_min"], mcd["upper_max"], mcd["upper_sd"]), confirmatory=False)
        og = p["difference"]["S4-S0"]["ci_one_group_not_used_by_the_bar"]; mg = m["bootstrap_one_group_95_S4_minus_S0"]
        add("d", f"[{lab}] S4 - S0: one-group bootstrap interval (not used by the bar)", [round(og[0], 3), round(og[1], 3)], [round(mg[0], 3), round(mg[1], 3)],
            "none", note="different random streams; ends agree to about 0.01", confirmatory=False)
    add("d", f"[{lab}] H-graded verdict by the bar", p["verdict"]["verdict"], m["verdict"], confirmatory=conf)
    # per-orbit rho50 of the graded rows
    bad = 0
    for row in p["rows"]:
        a, b = row["rho50"], R["orbits"][row["id"]][lab]["rho50_coded"]
        bad += abs(a - b) > 1e-9 * max(abs(a), abs(b))
    add("d", f"[{lab}] graded rows whose rho_50 differs (of {len(p['rows'])})", 0, bad, confirmatory=conf)
pc = P["h_graded"]["primary_check"]; mc_ = E["E2_h_graded_check_horizon_1000"]
add("d", "[check horizon N = 1,000] Spearman(S4) - Spearman(S0)", pc["difference"]["S4-S0"]["value"], mc_["S4_minus_S0"], "float", confirmatory=False,
    note="second pass")
add("d", "rank agreement of rho_50 between N = 1,000 and N = 2,000", P["convergence"]["primary"]["rho50_rank_agreement"]["spearman"],
    E["E2_rho50_rank_agreement_1000_vs_2000"]["spearman"], "float", confirmatory=False, note="second pass")
for lab in ("departure_30", "departure_100", "departure_off"):
    m = R["d_h_graded"]["labels"][lab]
    add("d", f"[{lab}] S4 - S0 with within-strata interval; censored share", None,
        [round(m["S4_minus_S0"], 4), [round(x, 3) for x in m["bootstrap_within_strata_95"]["S4_minus_S0"][:2]], round(m["censored_share"], 4)],
        "none", note="post-hoc here: the pipeline's summary has H-graded for the primary label and the drift label only", confirmatory=False)
add("d", "H-graded verdict (verdicts.json)", V["h_graded"]["verdict"], R["d_h_graded"]["labels"]["primary"]["verdict"])

# ------------------------------------------------------------------ (e)
pe = P["h_compress"]; me = R["e_h_compress"]
add("e", "sampled orbits with a decided verdict: linearly stable / unstable", [pe["n_linearly_stable"], pe["n_linearly_unstable"]], [me["n_stable"], me["n_unstable"]])
for K in ("0", "4", "8", "16", "32", "64"):
    t = pe["by_K"][K]["table"]; m = me["K"][K]
    add("e", f"C1-K, K = {K}: predicted stable & stable / predicted stable & unstable / predicted unstable & stable / predicted unstable & unstable",
        [t["S1_Y1"], t["S1_Y0"], t["S0_Y1"], t["S0_Y0"]], [m["TP"], m["FP"], m["FN"], m["TN"]], confirmatory=K == "16")
    add("e", f"C1-K, K = {K}: balanced accuracy" + (" (needs >= 0.90)" if K == "16" else ""), pe["by_K"][K]["balanced_accuracy"], m["bal_acc"], "float", confirmatory=K == "16")
    add("e", f"C1-K, K = {K}: balanced accuracy weighted to the family", pe["by_K"][K]["balanced_accuracy_weighted"], m["bal_acc_weighted"], "float", confirmatory=False)
add("e", "H-compress verdict", V["h_compress"]["verdict"], me["verdict"])

# ------------------------------------------------------------------ (f)
pb = P["h_boundary"]; mb = R["f_h_boundary"]
add("f", "orbits with a decided rung-0 verdict", pb["n_decided"], mb["n_decided"])
add("f", "true boundary edges on the 0.001 mass grid", pb["true_boundary_edges"], E["E5_boundary"]["true_boundary_edges"], confirmatory=False, note="second pass")
for n in ("30", "100", "300", "1000"):
    p = pb["sizes"][n]; m = mb["sizes"][n]
    conf = n == "1000"
    add("f", f"{n} anchors: non-anchor decided orbits (all / linearly stable / linearly unstable)",
        [p["n_test"], p["test_linearly_stable"], p["test_linearly_unstable"]], [m["n_test"], m["test_stable"], m["test_unstable"]], confirmatory=conf)
    add("f", f"{n} anchors: P1 confusion TP / FN / FP / TN", [p["P1"][k] for k in ("TP", "FN", "FP", "TN")], [m["P1"][k] for k in ("TP", "FN", "FP", "TN")], confirmatory=conf)
    add("f", f"{n} anchors: P1 balanced accuracy", p["P1"]["bal_acc"], m["P1"]["bal_acc"], "float", confirmatory=conf)
    best_p = max(((k, v["bal_acc"]) for k, v in p["baselines"].items() if isinstance(v.get("bal_acc"), (int, float))), key=lambda kv: kv[1])
    add("f", f"{n} anchors: best label-only baseline (name, balanced accuracy), as stored in hboundary.json", [best_p[0], best_p[1]],
        [m["best_baseline_recomputed_from_stored_scores"], m["best_baseline_bal_acc_from_stored_scores"]], confirmatory=conf,
        note="the baselines' predictions are not stored, so their scores are read, not recomputed; the maximum over the stored scores was re-taken here")
    add("f", f"{n} anchors: P1 mean boundary error t2p_mean (recomputed here from the stored P1 predictions)", p["P1"]["boundary"]["t2p_mean"],
        E["E5_boundary"]["sizes"][n]["predicted_edges_both_ends_decided"]["t2p_mean"], "float", confirmatory=conf, note="second pass")
    add("f", f"{n} anchors: P1 predicted boundary edges", p["P1"]["boundary"]["n_pred"], E["E5_boundary"]["sizes"][n]["predicted_edges_both_ends_decided"]["n_pred"],
        confirmatory=False, note="second pass")
vb = V["h_boundary"]["parts"]
add("f", "bar, catalogue part 1: gain of P1 over the best baseline at 1,000 anchors (needs >= 0.005)", vb["balanced_accuracy_gain"]["gain"],
    mb["bar_catalogue_part_1000"]["gain"], "float")
bb = mb["sizes"]["1000"]["stored_boundary_error_best_baseline"]["scores/nonanchor/boundary/t2p_mean"]
add("f", "bar, catalogue part 2: P1 boundary error / best baseline's (needs <= 0.5); baseline's error as stored",
    vb["boundary_error"]["P1"] / vb["boundary_error"]["best_baseline"],
    E["E5_boundary"]["sizes"]["1000"]["predicted_edges_both_ends_decided"]["t2p_mean"] / bb, "float")
add("f", "P1 at 1,000 anchors: wrong verdicts by protocol stratum (st1..st4, un1..un5)",
    [x["wrong"] for x in pb["sizes"]["1000"]["P1"]["protocol_strata"]], [E["E7_P1_1000_by_protocol_stratum"][s]["wrong"] for s in ("st1", "st2", "st3", "st4", "un1", "un2", "un3", "un4", "un5")],
    confirmatory=False, note="second pass")
add("f", "H-boundary verdict (post-freeze part pending)", V["h_boundary"]["verdict"], "uninformative (no post-freeze scores read here)", "none",
    note="the post-freeze folder was not touched; catalogue parts recomputed above")

# ------------------------------------------------------------------ (g)
pf = P["flag_audit"]; mf = R["g_flag_audit"]
add("g", "flags compared", pf["n_compared"], mf["n"], confirmatory=False)
add("g", "flag stable & A stable / flag not stable & A unstable / flag not stable & A undecided",
    [pf["table_flag_verdict"].get("S / stable", 0), pf["table_flag_verdict"].get("U / unstable", 0), pf["table_flag_verdict"].get("U / undecided", 0)],
    [mf["table"].get("flag_stable__A_stable", 0), mf["table"].get("flag_not_stable__A_unstable", 0), mf["table"].get("flag_not_stable__A_undecided", 0)], confirmatory=False)
add("g", "flag stable & A unstable / flag not stable & A stable / flag stable & A undecided",
    [pf["table_flag_verdict"].get("S / unstable", 0), pf["table_flag_verdict"].get("U / stable", 0), pf["table_flag_verdict"].get("S / undecided", 0)],
    [mf["table"].get("flag_stable__A_unstable", 0), mf["table"].get("flag_not_stable__A_stable", 0), mf["table"].get("flag_stable__A_undecided", 0)], confirmatory=False)
add("g", "disagreements among decided orbits", pf["n_disagreements"], mf["n_disagree_decided"], confirmatory=False)
add("g", "undecided orbits: count; margin min / median / max", None, [mf["n_undecided"]] + [round(x, 3) for x in mf["undecided_margin_min_median_max"]], "none",
    note="list in flag_undecided.csv; all flagged 'not stable' by the catalogue; the 32 sampled ones are linearly unstable at 80 bits", confirmatory=False)

# ------------------------------------------------------------------ (h)
pl_ = P["labeller_b"]; mh = R["h_labeller_b"]
add("h", "A / B verdict pairs: stable-stable, unstable-unstable", [pl_["verdict_pairs_A_B"].get("stable / stable", 0), pl_["verdict_pairs_A_B"].get("unstable / unstable", 0)],
    [mh["table_A_of_record_vs_B"].get("A_stable__B_stable", 0), mh["table_A_of_record_vs_B"].get("A_unstable__B_unstable", 0)], confirmatory=False)
add("h", "opposite verdicts; one decided and one not", [len(pl_["opposite_verdicts"]), len(pl_["one_decided_one_not"])], [len(mh["disagreements"]), 0], confirmatory=False)
e4 = E["E4_labeller_b_abs_diff_min_2_minus_abs_rho_all_sampled"]
add("h", "|difference of min(2 - |rho_j|)| over the 417 sampled orbits: median", pl_["abs_difference_of_margin_rho_median_max"][0], e4["median"], "float", confirmatory=False, note="second pass")
add("h", "the same: largest", pl_["abs_difference_of_margin_rho_median_max"][1], e4["max"], "float", confirmatory=False,
    note=f"the largest value belongs to the undecided pool (margins of -13 to -21); over the 385 orbits decided at rung 0 the largest is {mh['abs_diff_min_2_minus_abs_rho']['max']:.2e}")

# ------------------------------------------------------------------ (i)
cv = P["convergence"]["primary"]; mi = R["i_rechecks"]
add("i", "tolerance re-check (1e-15 against 1e-18): neighbours re-run", cv["recheck_tol"]["n"], mi["tolerance"]["n_reruns"], confirmatory=False)
add("i", "tolerance re-check: primary labels changed (N = 2,000)", cv["recheck_tol"]["flips"], mi["tolerance"]["labels_changed_horizon_2000"]["primary"], confirmatory=False)
add("i", "tolerance re-check: neighbour class changed (any of regular / departed / chaotic / escape / close / unreliable)",
    cv["recheck_tol"]["label_changes_any"], E["E3_recheck_tol_class_changes"]["changed"], confirmatory=False,
    note="second pass; 730 of them are escape <-> close among runs that stopped either way")
cw = P["convergence"]["with_drift"]
add("i", "tolerance re-check: labels with the drift test changed", cw["recheck_tol"]["flips"], mi["tolerance"]["labels_changed_horizon_2000"]["with_drift"], confirmatory=False)
add("i", "113-bit re-check (500 periods): pairs, primary labels changed, class changed", [cv["recheck_mp"]["n"], cv["recheck_mp"]["flips"], cv["recheck_mp"]["label_changes_any"]],
    [mi["bits113"]["n_pairs"], mi["bits113"]["labels_changed_horizon_500"]["primary"], E["E3_recheck_mp_class_changes"]["changed"]], confirmatory=False)
add("i", "113-bit re-check: orbits", cv["recheck_mp"]["orbits"], mi["bits113"]["orbits"], confirmatory=False)
add("i", "horizon flips of the primary neighbour label, N = 1,000 -> 2,000: regular to not / not to regular (of 133,440)",
    [cv["all"]["regular_to_not"], cv["all"]["not_to_regular"]], [E["E2_horizon_flips_primary_all"]["regular_to_not"], E["E2_horizon_flips_primary_all"]["not_to_regular"]],
    confirmatory=False, note="second pass")
add("i", "orbits whose Y differs between N = 1,000 and 2,000", cv["orbit_Y_flips"]["1_to_0"] + cv["orbit_Y_flips"]["0_to_1"], R["b_neighbours"]["horizon_flips_Y_primary_1000_vs_2000"], confirmatory=False)

# ------------------------------------------------------------------ write
counts = {}
for r in rows:
    counts[r["status"]] = counts.get(r["status"], 0) + 1
json.dump({"counts": counts, "rows": rows}, open(OUT / "comparison.json", "w"), indent=1, default=str)
titles = {"a": "(a) labels, strata, sample", "b": "(b) neighbour labels, shares, Y, rho_50", "c": "(c) H-regular", "d": "(d) H-graded",
          "e": "(e) H-compress", "f": "(f) H-boundary (catalogue part)", "g": "(g) flag audit (descriptive)",
          "h": "(h) labeller B against A", "i": "(i) re-checks and horizon"}
with open(OUT / "comparison.md", "w") as f:
    f.write("# Experiment 082: pipeline value against independent recomputation\n\n")
    f.write("Written by `experiments/082_opening1_recompute/compare.py`. Pipeline values: "
            "`results/080_lockbox/liliao_large__nonhier135445/analysis_before_postfreeze/summary.json`, `orbit_table.csv`, `verdicts.json`. "
            "Values here: `recompute.json`, `extras.json`, `sample_draw_check.json` of this folder.\n\n")
    f.write("Row counts by status: " + ", ".join(f"{k}: {v}" for k, v in sorted(counts.items())) + ".\n\n")
    dif = [r for r in rows if r["status"] == "DIFFERS"]
    f.write(f"Rows with status DIFFERS: {len(dif)}.\n\n")
    for r in dif:
        f.write(f"- **{r['quantity']}**: pipeline {fmt(r['pipeline'])}, here {fmt(r['mine'])}. {r['note']}\n")
    for sec, title in titles.items():
        f.write(f"\n## {title}\n\n| quantity | kind | pipeline | here | status | note |\n|---|---|---|---|---|---|\n")
        for r in rows:
            if r["section"] == sec:
                f.write(f"| {r['quantity']} | {r['kind']} | {fmt(r['pipeline'])} | {fmt(r['mine'])} | {r['status']} | {r['note']} |\n")
print(json.dumps(counts))
for r in rows:
    if r["status"] not in ("CONFIRMED",):
        print(r["status"], "|", r["quantity"], "|", fmt(r["pipeline"]), "|", fmt(r["mine"]), "|", r["note"])
