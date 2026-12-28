#!/usr/bin/env python
"""E1. Anatomy of set U (the set that the frozen script found uninformative).

EXPLORATORY.  Nothing here was registered before the test; nothing here is a verdict or
changes one.  Set U keeps its registered sentence.  After this analysis the measured orbits of
set U are development data: they cannot serve again as a test of a family not seen.

Reads the orbit table and the share curves of set U and its report JSON.  Integrates nothing.
Writes, under results/110_round3_test/exploratory/:
  e1_set_u_orbits.csv            one row per in-scope orbit (holds orbit ids)
  e1_set_u_top_rung_orbits.csv   the orbits with a share above 0.1 at the top rung, regular
                                 neighbours of 32 at every rung (holds orbit ids)
  e1_summary.json                every number of the tables
  e1_tables.md                   the tables, without orbit ids

Terms used here and nowhere in the protocol (defined in the README): "room" = decades between
the measured radius and the top rung; shape of a share curve above the measured radius:
  "comes down"        share at most 0.1 at some rung above rho_50 and at the top rung
  "down and up again" share at most 0.1 at some rung above rho_50, above 0.1 at the top rung
  "never down"        share above 0.1 at every rung above rho_50
"""
import math

import numpy as np
import pandas as pd

import xcommon as xc

LIMIT = 0.1          # the registered share at the top rung (protocol 7.6)
TOP = 0.562          # the registered top rung of set U


def spearman(a, b):
    ra = pd.Series(a).rank().to_numpy(); rb = pd.Series(b).rank().to_numpy()
    return float(np.corrcoef(ra, rb)[0, 1])


def main():
    rep = xc.report_json("U")
    rungs = rep["rungs"]
    n_r = len(rungs)
    assert abs(rungs[-1] - TOP) < 1e-12
    tab = xc.orbit_table("U")
    cur = xc.share_curves("U")
    ins = tab[(tab["in_scope"] == 1) & (tab["complete"] == 1)].reset_index(drop=True)
    S = xc.share_matrix(ins, n_r)
    N = np.rint(S * 32).astype(int)
    rho50 = ins["rho50_v2_final"].to_numpy(float)
    top_cur = cur[(cur["which"] == "final") & (cur["rho_index"] == n_r - 1)].set_index("orbit_id")

    rows = []
    for i in range(len(ins)):
        above = [j for j in range(n_r) if rungs[j] > rho50[i]]
        lo = min(N[i, j] for j in above)
        j_lo = [j for j in above if N[i, j] == lo][0]
        down = [j for j in above if S[i, j] <= LIMIT]
        flagged = S[i, -1] > LIMIT
        shape = "never down" if not down else ("down and up again" if flagged else "comes down")
        o = ins.loc[i, "orbit_id"]
        tc = top_cur.loc[o]
        rows.append({
            "orbit_id": o, "X": ins.loc[i, "X"], "q_in": ins.loc[i, "q_in"], "q_out": ins.loc[i, "q_out"],
            "X_band": ins.loc[i, "X_band"], "P": ins.loc[i, "P"], "rho50_2000": rho50[i],
            "x": math.log10(rho50[i] / ins.loc[i, "P"]),
            "room_decades_rho50_to_top_rung": math.log10(TOP / rho50[i]),
            "regular_of_32_at_top_rung": int(N[i, -1]), "share_at_top_rung": S[i, -1],
            "share_above_0.1_at_top_rung": int(flagged),
            "lowest_regular_of_32_above_rho50": int(lo), "rung_of_that_lowest": rungs[j_lo],
            "lowest_rung_above_rho50_with_share_at_most_0.1": rungs[down[0]] if down else "",
            "share_at_least_0.5_again_above_rho50": int(any(S[i, j] >= 0.5 for j in above)),
            "shape_above_rho50": shape,
            "large_displacement": int(ins.loc[i, "large_displacement"]),
            "level_shift_median_at_top_rung": float(tc["level_shift_median"]),
            "top_rung_chaos_indicator": int(tc["n_chaotic"]), "top_rung_escape": int(tc["n_escape"]),
            "top_rung_close_approach": int(tc["n_close"]), "top_rung_unreliable": int(tc["n_unreliable"]),
            "rho50_1000": ins.loc[i, "rho50_v2_half"], "rho50_code_1000": int(ins.loc[i, "rho50_code_v2_half"]),
            "second_measurement": int(ins.loc[i, "second_measurement"]),
            "rho50_2000_on_long_rungs": ins.loc[i, "rho50_v2_final_on_long_rungs"],
            "rho50_8000_on_long_rungs": ins.loc[i, "rho50_v2_long"],
        })
    d = pd.DataFrame(rows)
    d.to_csv(xc.OUT + "/e1_set_u_orbits.csv", index=False)
    fl = d[d["share_above_0.1_at_top_rung"] == 1].sort_values("X").reset_index(drop=True)
    fl_label = {o: "U-%02d" % (k + 1) for k, o in enumerate(fl["orbit_id"])}

    wide = []
    for o in fl["orbit_id"]:
        i = int(ins.index[ins["orbit_id"] == o][0])
        r = {"label_in_the_README": fl_label[o], "orbit_id": o}
        r.update({"regular_of_32_at_%g" % rungs[j]: int(N[i, j]) for j in range(n_r)})
        wide.append(r)
    pd.DataFrame(wide).to_csv(xc.OUT + "/e1_set_u_top_rung_orbits.csv", index=False)

    summ = {"what": "EXPLORATORY; decides nothing and changes no verdict. Set U as development data.",
            "in_scope_orbits": int(len(d)), "top_rung": TOP, "limit_share": LIMIT,
            "orbits_with_share_above_limit_at_top_rung": int(len(fl)),
            "registered_count_in_the_report": rep["informative"]["top_rung"]}
    md = []

    # --- where in the family -------------------------------------------------------------
    bands = ["3 to 4", "4 to 5.5", "5.5 to 7", "7 to 9"]
    t = []
    summ["by_X_band"] = {}
    for b in bands:
        g = d[d["X_band"] == b]
        gf = g[g["share_above_0.1_at_top_rung"] == 1]
        st = rep["strata"]["X_band"]["levels"][b]
        summ["by_X_band"][b] = {
            "in_scope": int(len(g)), "above_limit": int(len(gf)),
            "regular_of_32_at_top_rung_median_max": [float(g["regular_of_32_at_top_rung"].median()), int(g["regular_of_32_at_top_rung"].max())],
            "P_min_median_max": [float(g["P"].min()), float(g["P"].median()), float(g["P"].max())],
            "rho50_min_median_max": [float(g["rho50_2000"].min()), float(g["rho50_2000"].median()), float(g["rho50_2000"].max())],
            "large_displacement": int(g["large_displacement"].sum()),
            "median_x_of_P_registered_report": st["candidates"]["PE"]["median_x"]}
        t.append([b, len(g), len(gf), "%g, %d" % (g["regular_of_32_at_top_rung"].median(), g["regular_of_32_at_top_rung"].max()),
                  "%.3f to %.3f (%.3f)" % (g["P"].min(), g["P"].max(), g["P"].median()),
                  "%.3f to %.3f (%.3f)" % (g["rho50_2000"].min(), g["rho50_2000"].max(), g["rho50_2000"].median()),
                  xc.sgn(st["candidates"]["PE"]["median_x"]), int(g["large_displacement"].sum())])
    md.append("<!-- e1_where -->\n" + xc.md_table(
        ["Band of X", "In-scope orbits", "Of them with a share above 0.1 at the top rung 0.562",
         "Regular neighbours of 32 at the top rung: median, largest", "Predicted radius P: range (median)",
         "Measured radius rho_50: range (median)", "Median x of P (frozen report)", "Flagged large displacement"], t))

    summ["rank_correlations_over_the_64_in_scope_orbits"] = {
        "share_at_top_rung_with_X": spearman(d["X"], d["share_at_top_rung"]),
        "share_at_top_rung_with_q_in": spearman(d["q_in"], d["share_at_top_rung"]),
        "share_at_top_rung_with_q_out": spearman(d["q_out"], d["share_at_top_rung"]),
        "rho50_with_X": spearman(d["X"], d["rho50_2000"]),
        "P_with_X": spearman(d["X"], d["P"]),
        "rho50_with_q_in": spearman(d["q_in"], d["rho50_2000"]),
        "rho50_with_q_out": spearman(d["q_out"], d["rho50_2000"]),
    }
    hi = d[d["X_band"] == "7 to 9"]
    a = hi[hi["share_above_0.1_at_top_rung"] == 1]; b_ = hi[hi["share_above_0.1_at_top_rung"] == 0]
    summ["inside_band_7_to_9"] = {
        "above_limit": {"n": int(len(a)), "X_min_median_max": [float(a["X"].min()), float(a["X"].median()), float(a["X"].max())],
                        "q_in_min_median_max": [float(a["q_in"].min()), float(a["q_in"].median()), float(a["q_in"].max())],
                        "q_out_min_median_max": [float(a["q_out"].min()), float(a["q_out"].median()), float(a["q_out"].max())],
                        "rho50_median": float(a["rho50_2000"].median())},
        "not_above_limit": {"n": int(len(b_)), "X_min_median_max": [float(b_["X"].min()), float(b_["X"].median()), float(b_["X"].max())],
                            "q_in_min_median_max": [float(b_["q_in"].min()), float(b_["q_in"].median()), float(b_["q_in"].max())],
                            "q_out_min_median_max": [float(b_["q_out"].min()), float(b_["q_out"].median()), float(b_["q_out"].max())],
                            "rho50_median": float(b_["rho50_2000"].median()),
                            "regular_of_32_at_top_rung": sorted(int(v) for v in b_["regular_of_32_at_top_rung"])}}
    summ["all_in_scope"] = {k: [float(d[k].min()), float(d[k].median()), float(d[k].max())] for k in ("X", "q_in", "q_out")}

    # --- the orbits above the limit -----------------------------------------------------------
    last6 = list(range(n_r - 6, n_r))
    t = []
    summ["orbits_above_limit"] = []
    for _, r in fl.iterrows():
        i = int(ins.index[ins["orbit_id"] == r["orbit_id"]][0])
        cnt = [int(N[i, j]) for j in last6]
        summ["orbits_above_limit"].append({
            "label": fl_label[r["orbit_id"]], "X": float(r["X"]), "q_in": float(r["q_in"]), "q_out": float(r["q_out"]),
            "X_band": r["X_band"], "P": float(r["P"]), "rho50": float(r["rho50_2000"]),
            "room_decades": float(r["room_decades_rho50_to_top_rung"]),
            "regular_of_32_at_last_six_rungs": cnt, "lowest_above_rho50": int(r["lowest_regular_of_32_above_rho50"]),
            "rung_of_lowest": float(r["rung_of_that_lowest"]), "shape": r["shape_above_rho50"],
            "level_shift_median_at_top_rung": float(r["level_shift_median_at_top_rung"])})
        t.append([fl_label[r["orbit_id"]], "%.2f" % r["X"], "%.2f" % r["q_in"], "%.2f" % r["q_out"], "%.3f" % r["P"],
                  "%.3f" % r["rho50_2000"], "%.2f" % r["room_decades_rho50_to_top_rung"],
                  ", ".join(str(c) for c in cnt),
                  "%d (at %g)" % (r["lowest_regular_of_32_above_rho50"], r["rung_of_that_lowest"]), r["shape_above_rho50"],
                  "%.2f" % r["level_shift_median_at_top_rung"]])
    md.append("<!-- e1_orbits -->\n" + xc.md_table(
        ["Orbit (label of this note)", "X", "q_in", "q_out", "P", "rho_50", "Room: decades from rho_50 to the top rung",
         "Regular neighbours of 32 at the rungs " + ", ".join("%g" % rungs[j] for j in last6),
         "Lowest count above rho_50 (rung)", "Shape above rho_50", "Median level shift of the draws at the top rung"], t))

    shapes = d.groupby(["share_above_0.1_at_top_rung", "shape_above_rho50"]).size()
    summ["shapes"] = {"%s / %s" % ("above limit" if k[0] else "not above limit", k[1]): int(v) for k, v in shapes.items()}
    summ["orbits_with_share_at_least_0.5_again_above_rho50"] = {
        "all_in_scope": int(d["share_at_least_0.5_again_above_rho50"].sum()),
        "of_them_above_limit": int(fl["share_at_least_0.5_again_above_rho50"].sum())}
    summ["room_decades"] = {
        "above_limit_min_median_max": [float(fl["room_decades_rho50_to_top_rung"].min()), float(fl["room_decades_rho50_to_top_rung"].median()), float(fl["room_decades_rho50_to_top_rung"].max())],
        "not_above_limit_min_median_max": [float(d[d["share_above_0.1_at_top_rung"] == 0]["room_decades_rho50_to_top_rung"].min()),
                                           float(d[d["share_above_0.1_at_top_rung"] == 0]["room_decades_rho50_to_top_rung"].median()),
                                           float(d[d["share_above_0.1_at_top_rung"] == 0]["room_decades_rho50_to_top_rung"].max())],
        "in_scope_orbits_with_room_below_0.6": int((d["room_decades_rho50_to_top_rung"] < 0.6).sum()),
        "of_them_above_limit": int((fl["room_decades_rho50_to_top_rung"] < 0.6).sum())}
    t = []
    summ["by_room"] = []
    for lo, hi_ in [(0.0, 0.3), (0.3, 0.45), (0.45, 0.6), (0.6, 1.0), (1.0, 9.9)]:
        g = d[(d["room_decades_rho50_to_top_rung"] >= lo) & (d["room_decades_rho50_to_top_rung"] < hi_)]
        gf = g[g["share_above_0.1_at_top_rung"] == 1]
        name = ("%.2f to %.2f" % (lo, hi_)) if hi_ < 9 else "1.00 and more"
        summ["by_room"].append({"room_decades": name, "in_scope": int(len(g)), "above_limit": int(len(gf))})
        t.append([name, len(g), len(gf)])
    md.append("<!-- e1_room -->\n" + xc.md_table(
        ["Room: decades from rho_50 to the top rung", "In-scope orbits", "Of them with a share above 0.1 at the top rung"], t))

    # --- the tail of the share curve at equal distance above the measured radius ---------------
    # every (orbit, rung) pair by the decades between the rung and the orbit's own rho_50
    t = []
    summ["tail_by_offset_above_rho50"] = []
    off = np.log10(np.asarray(rungs)[None, :] / rho50[:, None])
    is_hi = (ins["X_band"] == "7 to 9").to_numpy()
    for lo, hi_ in [(0.30, 0.45), (0.45, 0.60), (0.60, 0.80), (0.80, 1.20)]:
        row = ["%.2f to %.2f" % (lo, hi_)]
        e = {"decades_above_rho50": row[0]}
        for name, m in [("bands_below_7", ~is_hi), ("band_7_to_9", is_hi)]:
            sel = (off >= lo) & (off < hi_) & m[:, None]
            n = int(sel.sum()); k = int((N[sel] >= 4).sum())
            e[name] = {"pairs": n, "pairs_with_share_above_0.1": k, "median_regular_of_32": float(np.median(N[sel])) if n else None}
            row += [n, k, ("%g" % np.median(N[sel])) if n else "-"]
        summ["tail_by_offset_above_rho50"].append(e)
        t.append(row)
    md.append("<!-- e1_tail -->\n" + xc.md_table(
        ["Rung lies this many decades above the orbit's own rho_50", "Bands of X below 7: (orbit, rung) pairs",
         "of them with a share above 0.1", "median regular of 32", "Band of X 7 to 9: (orbit, rung) pairs",
         "of them with a share above 0.1", "median regular of 32"], t))

    # --- what region, what ladder -------------------------------------------------------------
    t = []
    summ["by_upper_limit_of_X"] = []
    for xm in [5.5, 6.0, 6.5, 7.0, 7.5, 8.0, 8.5, 9.0]:
        g = d[d["X"] < xm]
        k = int(g["share_above_0.1_at_top_rung"].sum())
        summ["by_upper_limit_of_X"].append({"X_below": xm, "in_scope": int(len(g)), "above_limit": k,
                                            "share": k / len(g)})
        t.append(["%g" % xm, len(g), k, "%.3f" % (k / len(g))])
    md.append("<!-- e1_xcut -->\n" + xc.md_table(
        ["Orbits with X below (subsample chosen after the fact)", "In-scope orbits of the subsample",
         "Of them with a share above 0.1 at the rung 0.562", "Share of the orbits of the subsample"], t))
    t = []
    summ["by_rung_read_as_top"] = []
    for j in last6:
        k4 = int((S[:, j] > LIMIT).sum())
        summ["by_rung_read_as_top"].append({"rung": rungs[j], "orbits_with_share_above_0.1": k4,
                                            "median_level_shift_of_the_draws_median_over_orbits":
                                            float(cur[(cur["which"] == "final") & (cur["rho_index"] == j) & (cur["orbit_id"].isin(ins["orbit_id"]))]["level_shift_median"].median())})
        t.append(["%g" % rungs[j], k4, "%.2f" % summ["by_rung_read_as_top"][-1]["median_level_shift_of_the_draws_median_over_orbits"]])
    md.append("<!-- e1_rungs -->\n" + xc.md_table(
        ["Rung", "In-scope orbits (of 64) with a share above 0.1 at this rung", "Median level shift of the draws at this rung (median over the 64 orbits)"], t))
    t = []
    summ["by_limit_on_the_count"] = []
    for k in range(3, 9):
        n = int((N[:, -1] >= k).sum())
        summ["by_limit_on_the_count"].append({"at_least_regular_of_32": k, "orbits": n, "share_of_the_64_orbits": n / len(d)})
        t.append([k, "%.3f" % (k / 32.0), n, "%.3f" % (n / len(d))])
    md.append("<!-- e1_counts -->\n" + xc.md_table(
        ["At least this many regular neighbours of 32 at the top rung", "As a share of the 32 neighbours", "In-scope orbits (of 64)",
         "Share of the 64 orbits"], t))

    # --- what the neighbours at the top rung do -----------------------------------------------
    def fates(g):
        ids = list(g["orbit_id"])
        c = top_cur.loc[ids]
        # every neighbour has exactly one of these fates (the columns of share_curves.csv add up to n)
        assert int(c["n"].sum()) == int((c["n_regular_v2"] + c["n_regular_not_near"] + c["n_chaotic"] + c["n_escape"] + c["n_close"]
                                         + c["n_unreliable"] + c["n_steplimit"] + c["n_fail"]).sum())
        assert int((c["n_regular_off"] - c["n_regular_v2"] - c["n_regular_not_near"]).abs().sum()) == 0
        assert int(c["n_steplimit"].sum()) == 0 and int(c["n_fail"].sum()) == 0
        return {"neighbours": int(c["n"].sum()), "regular": int(c["n_regular_v2"].sum()),
                "not_regular_by_condition_4_only_strays_more_than_3_times_its_linear_excursion": int(c["n_regular_not_near"].sum()),
                "regular_with_condition_4_switched_off": int(c["n_regular_off"].sum()),
                "chaos_indicator_above_3": int(c["n_chaotic"].sum()), "escape": int(c["n_escape"].sum()),
                "close_approach": int(c["n_close"].sum()), "unreliable_energy": int(c["n_unreliable"].sum()),
                "step_limit": int(c["n_steplimit"].sum()),
                "level_shift_median_min_median_max": [float(c["level_shift_median"].min()), float(c["level_shift_median"].median()), float(c["level_shift_median"].max())]}
    summ["top_rung_fates"] = {"orbits_above_limit": fates(fl), "other_in_scope_orbits": fates(d[d["share_above_0.1_at_top_rung"] == 0])}
    neg = tab[tab["group"] == "linearly_unstable"]
    summ["negative_controls"] = {"n": int(len(neg)), "X_min_max": [float(neg["X"].min()), float(neg["X"].max())],
                                 "regular_neighbours_at_top_rung_total": int(np.rint(xc.share_matrix(neg, n_r)[:, -1] * 32).sum())}
    t = []
    for name, key in [("the 11 orbits with a share above 0.1 at the top rung", "orbits_above_limit"), ("the other 53 in-scope orbits", "other_in_scope_orbits")]:
        f = summ["top_rung_fates"][key]
        t.append([name, f["neighbours"], f["regular"], f["not_regular_by_condition_4_only_strays_more_than_3_times_its_linear_excursion"],
                  f["chaos_indicator_above_3"], f["escape"], f["close_approach"], f["unreliable_energy"],
                  "%.2f to %.2f (%.2f)" % (f["level_shift_median_min_median_max"][0], f["level_shift_median_min_median_max"][2], f["level_shift_median_min_median_max"][1])])
    md.append("<!-- e1_fates -->\n" + xc.md_table(
        ["Orbits", "Neighbours at the rung 0.562", "Regular (label v2)",
         "Not regular: strays more than 3 times its linear excursion (condition 4 of the label; the other conditions hold)",
         "Not regular: chaos indicator above 3", "escape", "close approach", "unreliable energy",
         "Median level shift of the draws per orbit: range (median)"], t))

    # --- horizons ------------------------------------------------------------------------------
    ch = np.log10(d["rho50_2000"] / d["rho50_1000"])
    sm = d[d["second_measurement"] == 1]
    c8 = np.log10(sm["rho50_8000_on_long_rungs"] / sm["rho50_2000_on_long_rungs"])
    summ["horizon"] = {
        "from_1000_to_2000_periods_all_64": {"median_change_log10_rho50": float(ch.median()), "largest_in_size": float(ch.abs().max()),
                                              "orbits_with_change_above_0.1_in_size": int((ch.abs() > 0.1).sum()),
                                              "radii_at_1000_inside_the_ladder": int((d["rho50_code_1000"] == 0).sum())},
        "from_2000_to_8000_periods_the_12": {"median_change_log10_rho50": float(c8.median()), "largest_in_size": float(c8.abs().max()),
                                              "orbits": int(len(sm)), "orbits_with_a_smaller_radius_at_8000": int((c8 < 0).sum()),
                                              "of_the_12_above_limit": int(sm["share_above_0.1_at_top_rung"].sum()),
                                              "registered_report": rep["second_measurement"]["median_change_log10_rho50"]}}
    t = []
    summ["top_rung_at_longer_horizon"] = []
    for _, r in fl[fl["second_measurement"] == 1].iterrows():
        c = cur[cur["orbit_id"] == r["orbit_id"]]
        jmax = int(c[c["which"] == "long"]["rho_index"].max())
        g = c[c["rho_index"] == jmax].set_index("horizon")["n_regular_v2"]
        e = {"label": fl_label[r["orbit_id"]], "highest_rung_of_the_second_measurement": rungs[jmax],
             "regular_of_32_at_1000_2000_4000_8000_periods": [int(g[1000]), int(g[2000]), int(g[4000]), int(g[8000])]}
        summ["top_rung_at_longer_horizon"].append(e)
        t.append([e["label"], "%g" % rungs[jmax]] + e["regular_of_32_at_1000_2000_4000_8000_periods"])
    md.append("<!-- e1_long -->\n" + xc.md_table(
        ["Orbit (label of this note)", "Highest rung followed to 8,000 periods", "Regular neighbours of 32 at 1,000 periods", "at 2,000", "at 4,000", "at 8,000"], t))

    xl = rep["x_law"]
    summ["registered_report_rules_that_know_X"] = {
        "power_law": xl["log10_rho50_equals_a_plus_b_log10_X"], "near_accuracy_power_law_in_X": xl["near_accuracy_power_law_in_X"],
        "near_accuracy_one_radius_per_band": xl["near_accuracy_one_radius_per_band"],
        "near_accuracy_P": xl["near_accuracy_P"], "near_accuracy_C0": xl["near_accuracy_C0"]}
    summ["registered_report"] = {"spread_log10_rho50": rep["bar_statistics"]["spread_log10_rho50"],
                                 "large_displacement_in_scope_flagged": rep["large_displacement"]["in_scope_flagged"],
                                 "cap_binds_in_scope": int(ins["PE_binds"].sum())}
    xc.write_json("e1_summary.json", summ)
    xc.write_text("e1_tables.md", xc.TABLES_HEAD + "\n".join(md))
    print("E1 written;", len(fl), "orbits above the limit;", summ["shapes"])


if __name__ == "__main__":
    main()
