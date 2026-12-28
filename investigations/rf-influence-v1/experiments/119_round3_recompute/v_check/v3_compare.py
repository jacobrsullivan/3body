#!/usr/bin/env python
"""v_check, part 3: value-by-value comparison of four sources:
    own   v2_own.py (this agent)                         <out>/own/
    b1    first pass of agent b1_radii_bars              recompute/b1_radii_bars/first_pass/
    b2    first pass of agent b2_radii_bars              recompute/b2_radii_bars/first_pass/
    scr   the frozen script: orbit_table.csv, share_curves.csv, analysis/r3_analysis_<set>.json,
          r3_conclusion.json
Reads only; writes <out>/v3_compare.json and <out>/v3_radii_four_sources.csv.
  .env/bin/python -B v3_compare.py --root ROOT --out results/110_round3_test/recompute/v_check
"""
import argparse
import csv
import itertools
import json
import os

SETS = ["A", "D", "C2", "L", "H", "U"]
BAR_KEY = {"A1": "diff_P_C0", "A2": "abs_median_x_P", "A3": "ba_ref_P", "D1": "abs_median_x_P",
           "D2": "half_width_x_P", "D3": "ratio_half_width_x_P_to_radii", "C2-1": "abs_median_x_P",
           "C2-2": "diff_P_C0", "L1": "abs_median_x_P", "L2": "diff_P_C0", "H1": "abs_median_x_P",
           "U1": "abs_median_x_P", "U2": "diff_P_C0"}
BAR_SET = {b: (b.split("-")[0] if b.startswith("C2") else b[0]) for b in BAR_KEY}


def rows(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def rel(a, b):
    return abs(a - b) / max(abs(a), abs(b)) if (a or b) else 0.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    root = os.path.abspath(a.root)
    T = os.path.join(root, "results", "110_round3_test", "test_run")
    R = os.path.join(root, "results", "110_round3_test", "recompute")
    own_bars = json.load(open(os.path.join(a.out, "own", "own_bars.json")))
    res = {"radii": {}, "regular_counts": {}, "bars": {}, "verdicts": {}, "other_statistics": {}}
    four = [["set", "orbit_id", "rho50_own", "rho50_b1", "rho50_b2", "rho50_script", "code_own", "code_b1",
             "code_b2", "code_script", "largest_relative_difference"]]
    pairs = list(itertools.combinations(["own", "b1", "b2", "scr"], 2))
    worst = {"%s-%s" % p: 0.0 for p in pairs}
    worst_x_b1_b2 = 0.0
    n_orb = n_code_diff = n_cells = n_cell_diff = n_near_diff = 0
    for s in SETS:
        own = {r["orbit_id"]: r for r in rows(os.path.join(a.out, "own", "own_radii_%s.csv" % s))}
        b1 = {r["orbit_id"]: r for r in rows(os.path.join(R, "b1_radii_bars", "first_pass", "radii_%s.csv" % s))}
        b2 = {r["orbit_id"]: r for r in rows(os.path.join(R, "b2_radii_bars", "first_pass", "radii_%s.csv" % s))}
        b2r = {}
        for r in rows(os.path.join(R, "b2_radii_bars", "first_pass", "rungs_%s.csv" % s)):
            b2r.setdefault(r["orbit_id"], {})[int(r["rung_index"])] = int(r["regular"])
        tab = {r["orbit_id"]: r for r in rows(os.path.join(T, s, "orbit_table.csv"))}
        sc = {}
        for r in rows(os.path.join(T, s, "share_curves.csv")):
            if r["which"] == "final":
                sc.setdefault(r["orbit_id"], {})[int(r["rho_index"])] = (int(r["n"]), int(r["n_regular_v2"]))
        assert set(own) == set(b1) == set(b2) == set(tab) == set(sc), s
        w = {"%s-%s" % p: 0.0 for p in pairs}
        for o in own:
            v = {"own": float(own[o]["rho50"]), "b1": float(b1[o]["rho50"]), "b2": float(b2[o]["rho50"]),
                 "scr": float(tab[o]["rho50_v2_final"])}
            c = {"own": int(own[o]["code"]), "b1": int(b1[o]["code"]), "b2": int(b2[o]["code"]),
                 "scr": int(float(tab[o]["rho50_code_v2_final"]))}
            n_orb += 1
            n_code_diff += len(set(c.values())) > 1
            m = 0.0
            for p in pairs:
                d = rel(v[p[0]], v[p[1]])
                w["%s-%s" % p] = max(w["%s-%s" % p], d)
                m = max(m, d)
            four.append([s, o, repr(v["own"]), repr(v["b1"]), repr(v["b2"]), repr(v["scr"]),
                         c["own"], c["b1"], c["b2"], c["scr"], "%.3g" % m])
            # regular counts per rung
            ro = [int(t) for t in own[o]["regular_per_rung"].split()]
            r1 = [int(t) for t in b1[o]["n_regular_by_rung"].split()]
            r2 = [b2r[o][j] for j in range(len(ro))]
            rs = [sc[o][j][1] for j in range(len(ro))]
            # the table's share columns as well
            rt = [round(float(tab[o]["share_v2_final_r%02d" % j]) * 32) for j in range(len(ro))]
            for j in range(len(ro)):
                n_cells += 1
                n_cell_diff += not (ro[j] == r1[j] == r2[j] == rs[j] == rt[j] and sc[o][j][0] == 32)
            # near pairs and x, b1 against b2 against own (in-scope orbits)
            if own[o]["in_scope"] == "1":
                n_near_diff += not (own[o]["near_pairs"] == b1[o]["n_near"] == b2[o]["near_pairs"]
                                    and own[o]["near_right_P"] == b1[o]["near_right_P"] == b2[o]["near_pairs_right_P"])
                if b1[o]["x_P"] or b2[o]["x_P"] or own[o]["x"]:
                    x1, x2, x0 = float(b1[o]["x_P"]), float(b2[o]["x_P"]), float(own[o]["x"])
                    worst_x_b1_b2 = max(worst_x_b1_b2, abs(x1 - x2), abs(x1 - x0))
        res["radii"][s] = {"orbits": len(own), "largest_relative_difference": w}
        for k in w:
            worst[k] = max(worst[k], w[k])

        # ---- bars ----
        j1 = json.load(open(os.path.join(R, "b1_radii_bars", "first_pass", "bars_%s.json" % s)))
        j2 = json.load(open(os.path.join(R, "b2_radii_bars", "first_pass", "stats_%s.json" % s)))
        js = json.load(open(os.path.join(T, s, "analysis", "r3_analysis_%s.json" % s)))
        scr_bars = {b["id"]: b for b in js["bars"]}
        if js["orbit_level"].get("bar"):
            scr_bars[js["orbit_level"]["bar"]["id"]] = js["orbit_level"]["bar"]
        for b, key in BAR_KEY.items():
            if BAR_SET[b] != s:
                continue
            v = {"own": own_bars[s]["bars"][b]["value"], "b1": j1["bars"][b]["value"], "b2": j2["bars"][b]["value"],
                 "scr": scr_bars[b]["observed"], "scr_bar_statistics": js["bar_statistics"][key]}
            met = {"own": own_bars[s]["bars"][b]["met"], "b1": j1["bars"][b]["met"], "b2": j2["bars"][b]["met"],
                   "scr": scr_bars[b]["met"]}
            vals = list(v.values())
            res["bars"][b] = {"values": v, "met": met,
                              "largest_absolute_difference_all_sources": max(vals) - min(vals),
                              "b1_minus_b2": v["b1"] - v["b2"], "own_minus_script": v["own"] - v["scr"],
                              "decisions_equal": len(set(met.values())) == 1,
                              "bar": scr_bars[b]["value"], "distance_of_script_value_from_bar": abs(v["scr"] - scr_bars[b]["value"])}
        # ---- other statistics present in all four ----
        st1, st2 = j1["statistics"], j2["statistics"]
        o_ = own_bars[s]
        other = {
            "near_pairs": (o_["near_pairs"], st1["near_pairs"], st2["near_pairs"], js["counts"]["near_pairs_in_scope"]),
            "near_right_P": (o_["near_right_P"], st1["near_pairs_right_P"], st2["near_pairs_right_P"], js["candidates"]["PE"]["near_right"]),
            "near_right_C0": (o_["near_right_C0"], st1["near_pairs_right_C0"], st2["near_pairs_right_C0"], js["candidates"]["C0"]["near_right"]),
            "C0_cut": (o_["C0_cut"], st1["C0_cut"], st2["C0"], js["candidates"]["C0"]["cut"]),
            "median_x_P": (o_["median_x"], st1["median_x_P"], st2["median_x_P"], js["bar_statistics"]["median_x_P"]),
            "half_width_x_P": (o_["half_width_x"], st1["half_width_x_P"], st2["half_width_x_P"], js["bar_statistics"]["half_width_x_P"]),
            "half_width_log10_rho50_same_orbits": (o_["half_width_log10_rho50_same_orbits"], st1["half_width_log10_rho50_same_orbits"],
                                                   st2["half_width_log10_rho50_same_orbits"], js["bar_statistics"]["half_width_log10_rho50_same_orbits"]),
            "ratio": (o_["ratio"], st1["ratio_half_width_x_P_to_radii"], st2["ratio_half_width_x_P_to_radii"],
                      js["bar_statistics"]["ratio_half_width_x_P_to_radii"]),
            "spread": (o_["spread"], st1["spread_log10_rho50"], st2["spread_radii_16_84"], js["bar_statistics"]["spread_log10_rho50"]),
            "in_scope_scored": (o_["in_scope_scored"], j1["counts"]["in_scope_scored"], j2["counts"]["in_scope_scored"], js["counts"]["in_scope_scored"]),
            "radii_inside_ladder": (o_["inside"], st1["n_inside_ladder"], st2["n_inside_ladder"], js["counts"]["in_scope_radius_inside_ladder"]),
            "radii_below_ladder": (o_["below"], st1["n_censored_below"], st2["n_below_ladder"], js["counts"]["in_scope_radius_below_ladder"]),
            "radii_above_ladder": (o_["above"], st1["n_censored_above"], st2["n_above_ladder"], js["counts"]["in_scope_radius_above_ladder"]),
        }
        if s == "U":
            other["top_rung_orbits_above_0.1"] = (
                o_["top_rung"]["orbits_with_share_above_0.1"], j1["conditions_7_6"]["share_above_0.1_at_top_rung"],
                int(j2["uninformative_conditions"]["share_above_0.1_at_top_rung_more_than_10%"]["value"].split("/")[0]),
                js["informative"]["top_rung"]["in_scope_orbits_with_share_above"])
            other["second_measurement_median_change"] = (
                o_["second_measurement"]["median_change"], j1["secondary_7_8"]["median_log10_ratio_8000_2000"],
                st2["second_measurement_U"]["median_log10_rho50_8000_over_2000"],
                js["second_measurement"]["median_change_log10_rho50"])
        res["other_statistics"][s] = {k: {"own_b1_b2_script": list(v), "spread_of_the_four": max(v) - min(v)}
                                      for k, v in other.items()}
        v1 = j1["verdict"]["set"]
        res["verdicts"][s] = {"own": own_bars[s]["verdict"], "b1": v1, "b2": j2["verdict"], "scr": js["verdict"]["set"]}
        if s == "A":
            res["verdicts"]["A-orbit"] = {"own": own_bars[s]["verdict_orbit_level"], "b1": j1["verdict"]["orbit_level"],
                                          "b2": j2["verdict_orbit_level"], "scr": js["orbit_level"]["verdict"]}
    concl = json.load(open(os.path.join(T, "r3_conclusion.json")))
    res["verdicts_of_r3_conclusion_json"] = concl["verdicts"]
    res["pattern_of_r3_conclusion_json"] = concl["pattern"]
    res["summary"] = {
        "orbits": n_orb, "orbits_with_a_code_that_differs_between_sources": n_code_diff,
        "largest_relative_difference_of_rho50_by_pair_of_sources": worst,
        "orbit_rung_cells": n_cells, "cells_where_the_regular_count_differs_between_own_b1_b2_share_curves_orbit_table": n_cell_diff,
        "in_scope_orbits_where_near_pairs_or_near_pairs_right_differ_own_b1_b2": n_near_diff,
        "largest_difference_of_x_between_b1_b2_own": worst_x_b1_b2,
        "bars": len(res["bars"]),
        "largest_absolute_difference_of_a_bar_statistic_all_sources": max(b["largest_absolute_difference_all_sources"] for b in res["bars"].values()),
        "largest_absolute_difference_of_a_bar_statistic_b1_b2": max(abs(b["b1_minus_b2"]) for b in res["bars"].values()),
        "bar_decisions_equal_in_all_sources": all(b["decisions_equal"] for b in res["bars"].values()),
        "verdicts_equal_in_all_sources": all(len(set(v.values())) == 1 for v in res["verdicts"].values()),
        "largest_spread_of_another_statistic": max(x["spread_of_the_four"] for s in SETS for x in res["other_statistics"][s].values()),
    }
    with open(os.path.join(a.out, "v3_compare.json"), "w") as f:
        json.dump(res, f, indent=1)
        f.write("\n")
    with open(os.path.join(a.out, "v3_radii_four_sources.csv"), "w", newline="") as f:
        csv.writer(f, lineterminator="\n").writerows(four)
    print(json.dumps(res["summary"], indent=1))
    for b, d in res["bars"].items():
        print(b, d["values"], d["met"])
    print(res["verdicts"])


if __name__ == "__main__":
    main()
