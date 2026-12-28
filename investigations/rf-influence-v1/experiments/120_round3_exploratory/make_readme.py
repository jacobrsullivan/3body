#!/usr/bin/env python
"""Assembles results/110_round3_test/exploratory/README.md.

EXPLORATORY.  Nothing here was registered before the test; nothing here is a verdict or
changes one.  This script computes no result: it puts the tables that e1 to e3 wrote
(e1_tables.md, e2_tables.md, e3_tables.md) into the text below, and checks a list of the
numbers quoted in the text against the JSON summaries, the frozen report JSONs and (for two
spans of set D quoted in E4) the orbit table, so that the text cannot drift from the files.
Run it after e1, e2, e3 and e4.  The text holds no orbit id.
"""
import json
import math
import os
import re

import xcommon as xc


def fragments(name):
    out = {}
    with open(os.path.join(xc.OUT, name)) as f:
        text = f.read()
    for m in re.finditer(r"<!-- (\w+) -->\n(.*?)(?=\n<!-- |\Z)", text, flags=re.S):
        out[m.group(1)] = m.group(2).strip() + "\n"
    return out


def load(name):
    with open(os.path.join(xc.OUT, name)) as f:
        return json.load(f)


def near(a, b, tol):
    assert abs(a - b) <= tol, (a, b)


def checks():
    """The numbers typed into the text, against the summaries."""
    e1, e2, e3 = load("e1_summary.json"), load("e2_summary.json"), load("e3_summary.json")
    con = xc.load_verdicts()
    assert con["pattern"] == "seen families only"
    assert con["listing"] == "A: met; A-orbit: met; D: met; C2: met; L: met; H: met; U: uninformative"
    # E1
    assert e1["orbits_with_share_above_limit_at_top_rung"] == 11 and e1["in_scope_orbits"] == 64
    b = e1["by_X_band"]
    assert [b[k]["in_scope"] for k in ("3 to 4", "4 to 5.5", "5.5 to 7", "7 to 9")] == [14, 16, 12, 22]
    assert [b[k]["above_limit"] for k in ("3 to 4", "4 to 5.5", "5.5 to 7", "7 to 9")] == [0, 0, 1, 10]
    assert e1["shapes"] == {"not above limit / comes down": 53, "above limit / down and up again": 2, "above limit / never down": 9}
    rc = e1["rank_correlations_over_the_64_in_scope_orbits"]
    near(rc["share_at_top_rung_with_X"], 0.69, 0.005); near(rc["share_at_top_rung_with_q_in"], 0.19, 0.005)
    near(rc["share_at_top_rung_with_q_out"], -0.13, 0.005); near(rc["rho50_with_X"], 0.97, 0.005)
    near(rc["P_with_X"], 0.69, 0.005); near(rc["rho50_with_q_in"], -0.11, 0.005); near(rc["rho50_with_q_out"], 0.05, 0.005)
    rm = e1["room_decades"]
    near(rm["above_limit_min_median_max"][0], 0.24, 0.005); near(rm["above_limit_min_median_max"][1], 0.40, 0.005)
    near(rm["above_limit_min_median_max"][2], 0.59, 0.005); near(rm["not_above_limit_min_median_max"][0], 0.34, 0.005)
    near(rm["not_above_limit_min_median_max"][1], 0.79, 0.005); near(rm["not_above_limit_min_median_max"][2], 2.40, 0.005)
    assert rm["in_scope_orbits_with_room_below_0.6"] == 27 and rm["of_them_above_limit"] == 11
    f = e1["top_rung_fates"]
    assert (f["orbits_above_limit"]["neighbours"], f["orbits_above_limit"]["regular"], f["orbits_above_limit"]["chaos_indicator_above_3"],
            f["orbits_above_limit"]["escape"], f["orbits_above_limit"]["close_approach"]) == (352, 66, 197, 56, 24)
    assert (f["other_in_scope_orbits"]["neighbours"], f["other_in_scope_orbits"]["regular"]) == (1696, 33)
    c4 = "not_regular_by_condition_4_only_strays_more_than_3_times_its_linear_excursion"
    assert (f["orbits_above_limit"][c4], f["other_in_scope_orbits"][c4]) == (9, 14)
    for g in ("orbits_above_limit", "other_in_scope_orbits"):      # the columns of the table add up to the neighbours
        assert f[g]["neighbours"] == (f[g]["regular"] + f[g][c4] + f[g]["chaos_indicator_above_3"] + f[g]["escape"]
                                      + f[g]["close_approach"] + f[g]["unreliable_energy"] + f[g]["step_limit"])
    lv = f["orbits_above_limit"]["level_shift_median_min_median_max"] + f["other_in_scope_orbits"]["level_shift_median_min_median_max"]
    near(min(lv), 0.31, 0.005); near(max(lv), 0.68, 0.005)
    assert e1["negative_controls"]["n"] == 16 and e1["negative_controls"]["regular_neighbours_at_top_rung_total"] == 2
    near(e1["negative_controls"]["X_min_max"][0], 3.01, 0.005); near(e1["negative_controls"]["X_min_max"][1], 3.41, 0.005)
    h = e1["horizon"]
    near(h["from_2000_to_8000_periods_the_12"]["median_change_log10_rho50"], -0.022, 0.0005)
    near(h["from_2000_to_8000_periods_the_12"]["largest_in_size"], 0.110, 0.0005)
    assert h["from_2000_to_8000_periods_the_12"]["orbits_with_a_smaller_radius_at_8000"] == 12
    assert h["from_2000_to_8000_periods_the_12"]["of_the_12_above_limit"] == 4
    near(h["from_1000_to_2000_periods_all_64"]["median_change_log10_rho50"], -0.018, 0.0005)
    near(h["from_1000_to_2000_periods_all_64"]["largest_in_size"], 0.198, 0.0005)
    assert h["from_1000_to_2000_periods_all_64"]["orbits_with_change_above_0.1_in_size"] == 5
    assert [x["regular_of_32_at_1000_2000_4000_8000_periods"] for x in e1["top_rung_at_longer_horizon"]] == [[1, 0, 0, 0], [3, 2, 2, 2], [9, 6, 2, 0], [8, 6, 2, 2]]
    xl = e1["registered_report_rules_that_know_X"]
    near(xl["near_accuracy_power_law_in_X"], 0.851, 0.0005); near(xl["near_accuracy_one_radius_per_band"], 0.877, 0.0005)
    near(xl["near_accuracy_P"], 0.746, 0.0005); near(xl["near_accuracy_C0"], 0.730, 0.0005)
    near(xl["power_law"]["a"], -3.692, 0.0005); near(xl["power_law"]["b"], 3.409, 0.0005)
    near(e1["registered_report"]["spread_log10_rho50"], 1.02, 0.005)
    assert e1["registered_report"]["large_displacement_in_scope_flagged"] == 43 and e1["registered_report"]["cap_binds_in_scope"] == 0
    xcut = {r["X_below"]: (r["in_scope"], r["above_limit"]) for r in e1["by_upper_limit_of_X"]}
    assert xcut[7.0] == (42, 1) and xcut[8.0] == (51, 2) and xcut[8.5] == (57, 6) and xcut[9.0] == (64, 11)
    assert [r["orbits_with_share_above_0.1"] for r in e1["by_rung_read_as_top"]][-3:] == [19, 17, 11]
    assert [r["rung"] for r in e1["by_rung_read_as_top"]][-3:] == [0.316, 0.422, 0.562]
    near({r["X_below"]: r["share"] for r in e1["by_upper_limit_of_X"]}[8.5], 0.105, 0.0005)
    assert {r["at_least_regular_of_32"]: r["orbits"] for r in e1["by_limit_on_the_count"]} == {3: 15, 4: 11, 5: 9, 6: 7, 7: 3, 8: 2}
    t = e1["tail_by_offset_above_rho50"][0]
    assert (t["band_7_to_9"]["pairs"], t["band_7_to_9"]["pairs_with_share_above_0.1"], t["bands_below_7"]["pairs"], t["bands_below_7"]["pairs_with_share_above_0.1"]) == (24, 11, 47, 2)
    hi = e1["inside_band_7_to_9"]
    near(hi["above_limit"]["X_min_median_max"][1], 8.53, 0.005); near(hi["not_above_limit"]["X_min_median_max"][1], 7.75, 0.005)
    assert hi["not_above_limit"]["regular_of_32_at_top_rung"].count(3) == 4
    # E2
    assert e2["candidates_for_which_all_three_hold_on_each_of_A_D_C2_L_H"] == []
    assert e2["radii_at_the_extreme_of_all_three_numbers_on_each_of_A_D_C2_L_H"] == []
    assert e2["candidates_against_which_all_three_hold_for_P_on_each_of_A_D_C2_L_H"] == ["rho_geo", "PEN"]
    assert e2["per_measure_candidates_for_which_the_comparison_holds_on_each_of_A_D_C2_L_H"] == {
        "abs(median x)": ["rho_cov_c_PE"], "half width of x": [], "share of near pairs right": ["PN", "rho_cov_c_PE"]}
    cv = e2["candidates"]["rho_cov_c_PE"]["by_measure"]
    assert cv["half width of x"]["of_A_D_C2_L_H_the_sets_where_it_does_not_hold"] == ["A", "D", "C2"]
    assert set(cv["abs(median x)"]["candidate_against_P_per_set"].values()) == {"smaller"}
    assert set(cv["share of near pairs right"]["candidate_against_P_per_set"].values()) == {"larger"}
    assert cv["half width of x"]["candidate_against_P_per_set"] == {"A": "larger", "D": "larger", "C2": "larger", "L": "smaller", "H": "smaller"}
    assert set(e2["candidates"]["PN"]["by_measure"]["share of near pairs right"]["candidate_against_P_per_set"].values()) == {"equal"}
    assert e2["cap_binds_in_scope"] == {"A": 0, "D": 0, "C2": 0, "L": 37, "H": 4, "U": 0}
    pr = e2["paired_from_the_frozen_reports"]["rho_cov_c_PE"]
    for s in ("A", "D", "C2", "L", "H"):      # the 95 % interval holds 0 on each of the five sets, set C2 included
        assert pr[s]["interval_95_orbits_resampled"][0] < 0 < pr[s]["interval_95_orbits_resampled"][1]
        cm = xc.report_json(s)["paired"]["P_minus_rho_cov_c_PE"]["ci_mass_cells"]
        assert cm[0] < 0 < cm[1]
    near(pr["C2"]["interval_95_orbits_resampled"][1], 0.005, 0.0005); near(pr["C2"]["P_minus_candidate"], -0.042, 0.0005)
    near(min(-pr[s]["P_minus_candidate"] for s in ("A", "D", "C2", "L", "H")), 0.003, 0.0005)
    near(max(-pr[s]["P_minus_candidate"] for s in ("A", "D", "C2", "L", "H")), 0.042, 0.0005)
    # numbers of the frozen reports quoted in "What E2 shows"
    nr = {s: xc.report_json(s)["candidates"] for s in ("A", "D", "C2", "L", "H")}
    for s, c1, p in (("A", 0.801, 0.832), ("D", 0.831, 0.969), ("C2", 0.885, 0.859), ("L", 0.735, 0.826), ("H", 0.832, 0.804)):
        near(nr[s]["rho_S2"]["near_accuracy"], c1, 0.0005); near(nr[s]["PE"]["near_accuracy"], p, 0.0005)
    for s, a_, b_ in (("A", 0.190, 0.172), ("D", 0.072, 0.049), ("C2", 0.161, 0.128)):
        near(nr[s]["rho_cov_c_PE"]["half_width_x"], a_, 0.0005); near(nr[s]["PE"]["half_width_x"], b_, 0.0005)
    # E3
    a = e3["all_512"]["other_basis_over_registered_P"]
    assert (a["n"], a["orbits_outside_1_percent"], a["orbits_outside_5_percent"], a["orbits_outside_10_percent"]) == (512, 317, 48, 5)
    near(a["largest_relative_difference"], 0.415, 0.0005); near(a["median_abs_log10_ratio"], 0.0062, 0.00005)
    d = e3["all_512"]["registered_dense_over_registered_P"]
    assert (d["orbits_outside_5_percent"], d["orbits_outside_10_percent"]) == (12, 2)
    near(d["largest_relative_difference"], 0.206, 0.0005); near(d["median_abs_log10_ratio"], 0.0062, 0.00005)
    u = e3["sets"]["U"]["other_basis_over_registered_P"]
    near(u["median_log10_ratio"], 0.0159, 0.00005); near(u["p16_log10_ratio"], 0.0094, 0.00005); near(u["p84_log10_ratio"], 0.0245, 0.00005)
    assert sum(v["cap_binds"]["flag_changes_other_basis"] for v in e3["sets"].values()) == 1
    assert e3["sets"]["L"]["cap_binds"]["flag_changes_other_basis"] == 1
    bars = {r["bar"]: r for r in e3["bars"]}
    assert all(r["same_side_of_the_bar_with_the_other_basis"] for k, r in bars.items() if k != "U2")
    assert not bars["U2"]["same_side_of_the_bar_with_the_other_basis"]
    near(bars["U2"]["registered_P"], 8 / 496.0, 1e-12); near(bars["U2"]["other_basis_P"], 15 / 496.0, 1e-12)
    near(bars["U1"]["registered_P"], 0.1843, 0.00005); near(bars["U1"]["other_basis_P"], 0.1684, 0.00005)
    ch = {k: abs(r["change_other_basis_minus_registered"]) for k, r in bars.items() if r["set"] != "U"}
    assert max(ch, key=ch.get) == "L2"; near(ch["L2"], 0.0158, 0.00005)
    assert all(r["distance_of_the_registered_value_inside_its_bar"] is None for r in bars.values() if r["set"] == "U")
    room = {k: r["distance_of_the_registered_value_inside_its_bar"] for k, r in bars.items() if r["set"] != "U"}
    assert min(room, key=room.get) == "A2"; near(room["A2"], 0.0243, 0.00005); near(ch["A2"], 0.0020, 0.00005)
    n_pairs = sum(v["near_pairs"] for v in e3["near_pairs"].values())
    n_flip = sum(v["near_pairs_with_another_decision"] for v in e3["near_pairs"].values())
    assert (n_pairs, n_flip) == (2080, 21) and e3["near_pairs"]["U"]["near_pairs_with_another_decision"] == 11
    rms = [v["P_three_way"]["rms_log10_dense_over_registered"] for v in e3["sets"].values()]
    near(min(rms), 0.0054, 0.00005); near(max(rms), 0.0150, 0.00005)
    cor = {s: v["P_three_way"]["correlation_of_the_two_differences_from_the_registered_P"] for s, v in e3["sets"].items()}
    near(cor["A"], 0.85, 0.005); near(cor["L"], 0.84, 0.005); near(cor["H"], 0.95, 0.005); near(cor["U"], 0.92, 0.005)
    near(cor["D"], 0.02, 0.005); near(cor["C2"], 0.25, 0.005)
    nearer = {s: v["P_three_way"]["orbits_where_other_basis_is_nearer_the_dense_reading_than_the_registered_P_is"] for s, v in e3["sets"].items()}
    assert nearer["U"] == 4
    assert e3["same_orbit_has_the_largest_difference_of_both_kinds"]
    nd = e3["rough_cloud_size_for_half_a_percent_unchecked_assumptions"]
    fz = max(abs(v["frozen_basis_function_text_times_over_registered_P"]["largest_relative_difference"]) for v in e3["sets"].values())
    near(fz, 0.0139, 0.00005)
    # the two hierarchical sets, rules that know X (frozen reports)
    xh = xc.report_json("H")["x_law"]
    near(xh["near_accuracy_power_law_in_X"], 0.916, 0.0005); near(xh["near_accuracy_one_radius_per_band"], 0.920, 0.0005)
    near(xh["near_accuracy_P"], 0.804, 0.0005); near(xh["near_accuracy_C0"], 0.826, 0.0005)
    st = xc.report_json("U")["strata"]["X_band"]["levels"]
    obs = [st[k]["candidates"]["PE"]["median_x"] for k in ("3 to 4", "4 to 5.5", "5.5 to 7", "7 to 9")]
    for o, v in zip(obs, (-0.114, -0.042, 0.182, 0.386)):
        near(o, v, 0.0005)
    assert [st[k]["expected_in_advance"]["median_x"] for k in ("3 to 4", "4 to 5.5", "5.5 to 7", "7 to 9")] == [0.02, -0.25, -0.21, -0.26]
    # E4 and E5: numbers of set D quoted in the text
    td = xc.orbit_table("D"); td = td[(td["in_scope"] == 1) & (td["complete"] == 1)]
    assert len(td) == 96
    near(math.log10(td["rho50_v2_final"].max() / td["rho50_v2_final"].min()), 0.55, 0.005)
    near(xc.report_json("D")["bar_statistics"]["spread_log10_rho50"], 0.18, 0.005)
    # the counts 27 / 5 / 0 (radius smaller / equal / larger at 8,000 periods) as the frozen report of D prints them
    with open(os.path.join(xc.TEST, "D", "analysis", "r3_analysis_D.md")) as f:
        assert "| 27 / 5 / 0 |" in f.read()
    with open(os.path.join(xc.OUT, "fig_predicted_vs_measured_light.svg")) as f:
        assert 'viewBox="0 0 900 764"' in f.read()
    return con, min(nd.values()), max(nd.values())


TEXT = r"""Exploratory. Nothing in this folder was registered before the test; nothing here is a verdict or changes one.

# Round 3, exploratory analyses (E1 to E5)

Written 27 December 2026, after the conclusion of the round-3 test became final (`LOGBOOK.md` entry 22). Code: `experiments/120_round3_exploratory/`. Every section below carries the word "Exploratory" and decides nothing.

The result of the test is the one that the frozen script printed and the independent recomputation reproduced. Its fixed wording is in `results/110_round3_test/test_run/r3_conclusion.md`. The line of verdicts there reads: "@@LISTING@@." The sentence of set U there reads: "@@U_SENTENCE@@" The pattern is "seen families only". The test says nothing about transfer to a family not seen in development (the family of set U is the second branch of a construction whose other branch was seen in development).

What is in this folder:

| Part | Question | Files |
|---|---|---|
| E1 | Where are the orbits that made set U uninformative, and what do their measurements look like? | `e1_tables.md`, `e1_summary.json`, `e1_set_u_orbits.csv`, `e1_set_u_top_rung_orbits.csv` |
| E2 | Every candidate radius that the frozen reports print, on all six sets, side by side | `e2_tables.md`, `e2_summary.json`, `e2_candidates_all_sets.csv` |
| E3 | How far does the predicted radius depend on a choice that rounding makes inside the code (the basis)? | `e3_tables.md`, `e3_summary.json`, `e3_basis_per_orbit.csv` |
| E4 | One figure for the owner page: predicted against measured radius | `fig_predicted_vs_measured_light.svg`, `fig_predicted_vs_measured_dark.svg`, `fig_predicted_vs_measured_table.csv` |
| E5 | What the data of this test say a next test of transfer would need (suggestions only) | this file |

**Orbit ids.** This text, the three `*_tables.md` files, the three `*_summary.json` files, `e2_candidates_all_sets.csv`, the two figure files and `fig_predicted_vs_measured_table.csv` hold no id of a test orbit. Three files hold ids and must stay under `results/110_round3_test/`: `e1_set_u_orbits.csv`, `e1_set_u_top_rung_orbits.csv`, `e3_basis_per_orbit.csv`. Where one orbit is meant, this text says "one orbit of set H" or uses a label of its own (U-01 to U-11, the eleven orbits of E1 in the order of their period ratio).

## Terms, as used here

Definitions are those of `PROTOCOL_ROUND3.md`, sections 2 to 7; this is a short reminder for a reader who arrives cold.

- **Repeating orbit.** A motion of three bodies that returns to its starting state after a time, the period.
- **Neighbour; distance rho.** A motion started a little way off the orbit. The distance rho is scale-free: 1 is roughly the size of the orbit itself, 0.01 is one hundredth of it.
- **Regular over 2,000 periods.** A neighbour followed for 2,000 periods of the orbit that reaches the end, keeps its energy, is not chaotic by the chaos indicator and stays near the orbit (protocol 5.2). This is what the test measured. Nothing here speaks of longer times, except twelve orbits of set U and 32 orbits of set D that were also followed to 8,000 periods.
- **Share.** Of the 32 neighbours started at one distance from one orbit, the fraction that is regular over 2,000 periods.
- **Rung; ladder; top rung.** A rung is one distance at which neighbours were run; the ladder is the list of rungs of a set. The ladder of set U has 25 rungs from 0.00001 to 0.562; 0.562 is its top rung.
- **rho_50, the measured radius.** The lowest distance at which the share falls through one half, read between two rungs. It is "outside the ladder" when the share is below one half already at the smallest rung or never falls through one half; it is then entered at a coded value.
- **P, the predicted radius.** A number computed from the orbit alone, before any neighbour is run: P = min(rho_geo, 1.41 / E_perp). rho_geo is the distance at which half of a cloud of small displacements has gone a fixed fraction of the way to the nearest low-order resonance of the orbit; 1.41 / E_perp is a cap; "the cap binds" on an orbit when the cap is the smaller of the two.
- **The rule.** "At least half of a cloud of neighbours at distance rho is regular over 2,000 periods exactly when the orbit is linearly stable and rho <= P."
- **Linearly stable.** No small displacement of the orbit grows exponentially, to lowest order. **Linearly unstable**: one does.
- **In scope.** A linearly stable orbit that meets the four further conditions of protocol section 4 (among them: not on a low-order resonance, and enough turns of its slow rhythm within 2,000 periods). The rule makes no statement about any other orbit. The six sets hold 512 in-scope orbits.
- **x.** log10(rho_50 / P). Above 0: the prediction is too strict; below 0: too generous; 0.30 is a factor 2. **Half width of x**: half of the range that holds the middle 68 % of the orbits. **dex, decade**: one unit of log10.
- **Near pair.** One orbit at one rung that lies within half a decade of that orbit's rho_50. The rule is right on the pair when it says "regular" exactly where the share is at least one half. Near pairs are the hard decisions.
- **Bar.** A threshold on one statistic, written down before the test. There are thirteen. A set "met its registered bars" when every bar of the set was met.
- **Uninformative.** The verdict of a set for which a condition written down before the test says that the measurement cannot decide (protocol 7.6). For set U one such condition is: more than a tenth of the in-scope orbits have a share above 0.1 at the top rung. An uninformative set is counted neither with the sets that met their bars nor with sets that missed them, and no verdict attaches to its statistics.
- **Freeze.** The act, on 26 December 2026, of fixing code, lists and protocol in a list of files with checksums (`ROUND3_FREEZE_MANIFEST.txt`) before anything was computed on a test orbit. **Seal.** The checksum that fixed the predictions of one set before its neighbours were run.
- **Family; seen in development; development data.** A family is a set of repeating orbits of one kind. A family is "seen in development" when orbits of it were measured and looked at while the rule was built. Development data are measurements that existed before a freeze; they cannot serve as a test afterwards. The family of set U (prograde hierarchical orbits, `hpro114`) is the second branch of a construction whose other branch was seen in development.
- **X, q_in, q_out.** The three parameters of the hierarchical families (sets H and U): X is the nominal ratio of the outer to the inner revolution time, q_in the mass ratio of the inner pair, q_out the mass of the outer body over that of the inner pair. **Band of X**: one of four registered ranges of X.
- **Level shift; large displacement.** After a displacement is drawn, the sampler moves it onto the energy and angular momentum of the orbit; the level shift is the size of that correction divided by rho. Where it is large the neighbour is no longer a small displacement of the orbit. The registered flag "large displacement" of an orbit is set when the median level shift at the rung nearest P is above 0.05.
- **Basis (E3).** The four directions in which the code writes a displacement of the orbit. Any four independent directions of the same space would do in principle; the code takes the ones its linear-algebra routine returns.

## E1 (Exploratory). Anatomy of set U

*Exploratory: not registered before the test; it decides nothing and changes no verdict. Set U keeps its registered sentence. With this analysis the measured orbits of set U are development data: they have been looked at, and they cannot serve again as a test of a family not seen (the family of set U is the second branch of a construction whose other branch was seen in development).*

**Method.** From `test_run/U/orbit_table.csv` and `test_run/U/share_curves.csv` (the measurements of the frozen run; nothing integrated again), for the 64 in-scope orbits: the number of regular neighbours of 32 at every rung, the measured radius, the three family parameters, and the fate of the neighbours at the top rung. Three words are defined here and nowhere in the protocol. "Room": the number of decades between an orbit's rho_50 and the top rung 0.562. The shape of a share curve above rho_50 is "comes down" when the share is at most 0.1 at some rung above rho_50 and at the top rung, "down and up again" when it is at most 0.1 at some rung above rho_50 but above 0.1 at the top rung, and "never down" when it is above 0.1 at every rung above rho_50. A share above 0.1 means 4 or more regular neighbours of 32. Code: `e1_set_u_anatomy.py`.

### Where the eleven orbits are

@@e1_where@@
Source of the last-but-one column: `test_run/U/analysis/r3_analysis_U.json`, block `strata`.

Ten of the eleven orbits lie in the band of X from 7 to 9 (22 in-scope orbits), one in the band 5.5 to 7 (at X = 6.69), none in the two lower bands (30 orbits). Over the 64 orbits the share at the top rung goes with X (rank correlation +0.69) and not with the mass ratios (+0.19 with q_in, -0.13 with q_out). The eleven cover nearly the whole registered range of both mass ratios (q_in 0.22 to 0.55, q_out 0.21 to 0.75). Inside the band 7 to 9 the ten orbits have a median X of 8.53 and the other twelve a median X of 7.75; four of those twelve have 3 regular neighbours of 32 at the top rung, one short of the limit.

### What their share curves look like

@@e1_orbits@@
Numbers of all 25 rungs: `e1_set_u_top_rung_orbits.csv`.

- **Nine of the eleven are "never down":** from rho_50 to the top rung the count of regular neighbours never falls to 3 of 32 or fewer; its lowest value is 4 to 9 of 32.
- **Two are "down and up again"** (U-01, U-02): the count falls to 0 and to 2 of 32 at the rung 0.422 and reads 5 and 4 at 0.562. With 32 neighbours a step of 2 is within what the draw of the neighbours can give; a step from 0 to 5 is less easily so. No test of this was made.
- **None of the eleven has a share of one half or more again above rho_50**, so each of them has a single crossing of one half, and that crossing is its rho_50. All 53 other in-scope orbits "come down".
- **The top rung is close to their radius.** For the eleven it lies 0.24 to 0.59 decades above rho_50 (median 0.40); for the other 53 it lies 0.34 to 2.40 decades above (median 0.79). All eleven are among the 27 orbits with less than 0.6 decades of room; none of the 37 orbits with more room has a share above 0.1 at the top rung.

@@e1_room@@
**A slow tail, seen on the orbits of the band 7 to 9.** The next table takes every (orbit, rung) pair by the number of decades between the rung and the orbit's own rho_50. At rungs 0.30 to 0.45 decades above their own radius, the orbits of the band 7 to 9 still have a share above 0.1 on 11 of 24 pairs; the orbits of the three lower bands on 2 of 47.

@@e1_tail@@
### What the neighbours at the top rung are

@@e1_fates@@
Every neighbour is in exactly one column: the counts of a row add up to its number of neighbours. The column on condition 4 holds the neighbours that reach the end, keep their energy and have a chaos indicator of at most 3, and are still not regular because they stray more than 3 times as far from the orbit as their linearised motion does (protocol 5.2).

At the rung 0.562 the median level shift of the draws is between 0.31 and 0.68 for every one of the 64 in-scope orbits (the registered flag "large displacement" is set at 0.05). At that distance no orbit of the set has neighbours that are small displacements of it. The 16 linearly unstable orbits of the set (negative controls; X from 3.01 to 3.41) have 2 regular neighbours among their 512 at the top rung.

**Two measurements, 2,000 and 8,000 periods.** Twelve in-scope orbits (the earliest twelve taken) were followed to 8,000 periods with the same neighbours on the rungs around the fall of their curve. Their rho_50 at 8,000 periods is smaller than at 2,000 on all twelve: median change -0.022 decades, largest 0.110 decades (frozen report; its registered check, a median change of at most 0.1 decades in size, was met). Four of the twelve are among the eleven. For those four, the highest rung that was followed:

@@e1_long@@
On the two orbits whose top rung was followed (U-04 and U-08), the count of regular neighbours at that rung is 6 and 6 over 2,000 periods and 0 and 2 over 8,000. Between 1,000 and 2,000 periods (all 64 orbits; the 1,000-period reading is part of every run) rho_50 changes by a median of -0.018 decades, by 0.198 decades at most, and by more than 0.1 decades on 5 orbits.

### Counts on subsamples, at other rungs and for other limits (hindsight; no verdict attaches)

Counts only, read off the outcomes of the test. A subsample chosen after the fact is not a registered set, and no verdict attaches to any of these counts. They do not show that a set drawn from a smaller region, read at another rung or judged by another limit would have been informative: the condition counted here is one of six registered conditions, the subsamples were chosen with the outcomes in view, and an uninformative set is not measured again and not redrawn (protocol 7.6).

@@e1_xcut@@
@@e1_rungs@@
@@e1_counts@@
- **By X.** Among the orbits of this sample with X below 7 the count is 1 of 42, with X below 8 it is 2 of 51, and with X below 8.5 it is 6 of 57 (0.105 of them).
- **At the two rungs below the top rung** the count is not lower: 17 of the 64 orbits have a share above 0.1 at the rung 0.422 and 19 at the rung 0.316.
- **Above the top rung nothing was measured,** so the test holds no count there. The pilot of the family made before the freeze (six orbits, 16 neighbours per rung; `experiments/114_unseen_family/README.md`, section 13) had a rung at distance 1 and found 2 or 3 regular neighbours of 16 there for three of its five linearly stable orbits and for its linearly unstable one, at a level shift of 0.2 to 0.6.
- **Other limits on the count of regular neighbours.** 15, 11, 9 and 7 of the 64 orbits have at least 3, 4, 5 and 6 regular neighbours of 32 at the top rung (the registered limit, a share above 0.1, is "at least 4"); 3 orbits have at least 7.
- **What was known before the freeze.** The same pilot report records for its orbit with the largest X (8.50) a share of 0.19 to 0.25 from 0.316 to 0.562, that is one of five linearly stable pilot orbits against a limit of one in ten, and names an upper limit of X of about 7 as one option (for another of the conditions it proposed, the one on the level shift). The protocol kept X up to 9 and registered the condition on the top rung (protocol 6.7 and 10.14).

### What the measured radii show

- **In these 64 orbits rho_50 rises with X.** rho_50 runs from 0.0023 to 0.326; the middle 68 % span 1.02 decades (frozen report). Its rank correlation with X is +0.97, with q_in -0.11, with q_out +0.05. This describes the 64 measured orbits; the registered sentence of set U makes no statement about the family. The frozen report prints, with no bar, two rules that know X and are fitted on the outcomes of the set: a power law log10 rho_50 = -3.692 + 3.409 log10 X is right on 0.851 of the near pairs and one radius per band of X on 0.877, beside 0.746 for P and 0.730 for one refitted radius.
- **In these 64 orbits P rises with X less (rank correlation +0.69) and is nearly level in the two upper bands.** In the two upper bands (34 orbits) P lies between 0.079 and 0.099, while rho_50 rises from 0.100 to 0.326. The cap binds on none of the 64 orbits, so P is rho_geo on all of them.
- **Median x of P by band of X, beside the registered expectation** (the expectation is that of the retrograde development orbits at the same X, protocol 7.9; both are printed by the frozen report, with no word of agreement or disagreement): 3 to 4: observed -0.114, expected +0.02; 4 to 5.5: -0.042, expected -0.25; 5.5 to 7: +0.182, expected -0.21; 7 to 9: +0.386, expected -0.26.
- **Where the radius lies.** 43 of the 64 orbits carry the registered flag "large displacement" (frozen report), among them all 34 orbits of the two upper bands.

### What E1 shows, and what it cannot show

It shows where the registered condition was met: at the upper end of the region in X, on orbits whose measured radius lies within 0.6 decades of the top rung, at a distance where the draws are no longer small displacements of the orbit; and that on those orbits the share comes down slowly or not at all inside the ladder. On the two of them that were followed at the top rung, the count of regular neighbours there is lower over 8,000 periods than over 2,000.

It cannot show why. X, the size of the measured radius and the level shift rise together in these 64 orbits, so their effects cannot be told apart with these 64 orbits. It cannot show what a ladder beyond 0.562 would have read. It does not show that a set drawn from a smaller region would have been informative (see the note under the heading of the counts on subsamples). And it gives no verdict "met" or "not met" on set U, whose verdict is "uninformative". Its two bar statistics stand as the frozen report prints them (abs(median x) of P 0.184; share of near pairs right of P minus that of one refitted radius +0.016); no verdict attaches.

## E2 (Exploratory). Every candidate on all six sets, side by side

*Exploratory: not registered as a comparison; it decides nothing and changes no verdict. Picking a candidate from these tables is hindsight.*

**Method.** No number is computed here. For the primary P and for each of the fifteen other radii that the frozen reports print, three numbers were copied from the block `candidates` of `test_run/<set>/analysis/r3_analysis_<set>.json`: the median of x, the half width of x, and the share of near pairs on which the rule with that radius is right. They are the registered "reported with no bar" material (protocol 7.9), put side by side. Only P carries bars. One further table lists, for each candidate, the sets on which its abs(median x) is not larger than that of P, its half width not larger, and its share not smaller, and whether the same three hold the other way round for P against the candidate. **These three comparisons, and the requirement "on each of the sets A, D, C2, L and H", were chosen for this table after the outcomes were known.** They are not registered, they are no verdict on any comparison (protocol 7.10 allows none on the comparison of P with C1 or with comparator C2), and the words used are "smaller", "equal" and "larger" only. Set U is left out of the comparison because it is uninformative: the three tables give its numbers as the frozen report prints them, and no verdict attaches to any number of that column. Code: `e2_candidates_side_by_side.py`.

What the candidates are (protocol 3.6 and 3.7): C1 = rho_S2 is the estimate of rounds 1 and 2; comparator C2 is rho_geo without the cap; PN uses another cap, and "the smaller of both caps" uses both; rho_cov x 0.637 is a simpler member of the same family as rho_geo; rho_self is a variant of C1; a L^b is an estimate from the linearised flow alone; the two dense-cloud readings use 512 directions where P uses 128; "every record one circuit" and "no line fraction" (printed as "rho_geo, no fraction" in the frozen reports) switch off two choices inside rho_geo; NN is the measured radius of the nearest development orbit and exists for sets A, D and C2 only; C3 is one radius per set fixed before the freeze; C0 is one radius per set refitted on the test outcomes themselves, so it is not a prediction.

**Median x** (0: the predicted radius equals the measured one at the median; below 0 the predicted radius is the larger, "too generous"; above 0 it is the smaller, "too strict"):

@@e2_median_x@@
**Half width of x** (a smaller half width means that the error of the radius scatters less from orbit to orbit):

@@e2_half_width@@
**Share of near pairs right** (the share of the hard decisions on which the rule with that radius is right):

@@e2_near@@
**Beside P, number by number (comparisons chosen after the outcomes; no verdict; set U left out).** "(equal)" marks a number equal to that of P; where the cap does not bind (37 of the 64 orbits of L and 4 of the 64 of H are the only ones on which it does), comparator C2 and the capped variants are the same radius as P. The last column asks the same three things the other way round: whether the abs(median x) of P is not larger, its half width not larger and its share not smaller than those of the candidate, on each of the five sets.

@@e2_dominance@@
**The differences in the share of near pairs right, with their 95 % intervals** (P minus the candidate; orbits resampled; copied from the block `paired` of the frozen reports):

@@e2_paired@@
### What E2 shows, and what it cannot show

- Neither P nor any other radius of these tables has the smallest abs(median x), the smallest half width of x and the largest share of near pairs right on each of the sets A, D, C2, L and H. This way of reading the tables was chosen after the outcomes were known, and set U is left out of it.
- For no candidate do the three comparisons of the table hold on each of the five sets (abs(median x) not larger than that of P, half width not larger, share not smaller). The same three, the other way round, hold for P on each of the five sets against two candidates only: comparator C2 and "the smaller of both caps", which are the same radius as P wherever the cap does not bind. Against every other candidate that is supplied on all five sets they do not hold for P either.
- Number by number: the abs(median x) of one candidate, rho_cov x 0.637 with the cap 1.41 / E_perp, is smaller than that of P on each of A, D, C2, L and H, and its share of near pairs right is larger than that of P on each of them; its half width of x is larger than that of P on A, D and C2 (0.190 against 0.172, 0.072 against 0.049, 0.161 against 0.128) and smaller on L and H. The share of near pairs right of PN is equal to that of P on each of the five sets. No candidate has a half width not larger than that of P on each of them.
- For that candidate the difference in the share of near pairs right (P minus the candidate) is -0.003 to -0.042, and the 95 % interval of the difference holds 0 on each of A, D, C2, L and H (on C2 its upper end is +0.005).
- C1, the estimate of rounds 1 and 2: the frozen reports print a share of near pairs right of 0.801 for C1 and 0.832 for P on set A, 0.831 and 0.969 on D, 0.885 and 0.859 on set C2, 0.735 and 0.826 on L, 0.832 and 0.804 on H. No verdict attaches to this comparison (protocol 7.10).
- Set U (uninformative): the three numbers of every candidate stand in the last column of the three tables as the frozen report prints them. No verdict attaches to any of them, and no comparison is drawn from them here.

These tables cannot show that any candidate is a better rule than P, and they cannot show that P is a better rule than any candidate: no bar was registered on any of these comparisons, and no verdict attaches to the comparison of P with C1 or with comparator C2 (protocol 7.10). The tables were read after the outcomes were known; with fifteen candidates, three numbers and six sets, some candidate can lead somewhere by chance alone; the intervals of the difference for the candidate named above hold 0 on each of A, D, C2, L and H; and the orbits are now development data, so a candidate picked here would need fresh orbits and a new freeze.

## E3 (Exploratory). How far P depends on the basis

*Exploratory: not registered before the test; it decides nothing and changes no verdict. The registered P is the number of the frozen code, and the verdicts are those of the frozen script.*

**Background.** P is built from a cloud of 128 directions of displacement. The directions are fixed as lists of four coordinates, and the coordinates refer to a basis of four vectors that the frozen code takes from a linear-algebra routine. The protocol leaves the choice to the code (section 3.2: "The code defines which basis is taken"), and inside the code rounding in that routine decides. Another basis of the same space is another cloud, and gives another P. The recomputation measured how much this matters (`LOGBOOK.md` entry 22, point 1); the coordinator states it there as a limit of the result, not as a deviation.

**Method.** The checker of the recomputation ran the first-pass code of one recomputation agent, unchanged, on all 512 in-scope orbits (`recompute/v_check/first_pass_code_of_agent_c_on_all_in_scope_orbits.jsonl`). That code computes rho_geo, E_perp and P from the protocol text with a basis of its own. Here its values are compared, orbit by orbit, with the registered values of the orbit tables and with the registered dense-cloud reading P_dense (512 directions on all phases, a secondary reading that the frozen run stores for every orbit). Then the thirteen bar statistics are computed with the other-basis P in the place of P, as the checker did, with the measured radii unchanged. Code: `e3_basis_dependence.py`; its statistics equal those of the frozen reports with the registered P and those of the checker with the other basis, to twelve decimals (asserted in the script). Two quantities that do not use the cloud, kappa_exact and rho_S2, agree between the two codes to 1.5e-13 on all 512 orbits, so the space is the same and only the cloud differs.

### The size of the effect

@@e3_dist_P@@
@@e3_dist_rho_geo@@
@@e3_dist_E_perp@@
Over all 512 orbits: the other-basis P differs from the registered P by more than 1 % on 317 orbits, by more than 5 % on 48 and by more than 10 % on 5 (all in set H); the median size of the difference is 0.0062 decades (1.4 %); the largest is +41.5 % (one orbit of set H). In set U the difference has one sign on nearly every orbit: the middle 68 % lie between +0.0094 and +0.0245 decades (median +0.0159, that is +3.7 %).

@@e3_cap@@
The cap-binds flag changes on one orbit (set L), where rho_geo and the cap lie within 2 % of each other.

### Against the registered dense-cloud reading

@@e3_dense@@
- The registered dense reading differs from the registered P by about as much as the other basis does: median size 0.0062 decades over the 512 orbits (other basis: 0.0062), more than 5 % on 12 orbits, more than 10 % on 2, at most +20.6 % (the same orbit of set H that has the +41.5 %). Per set the root mean square of log10(P_dense / P) is 0.0054 to 0.0150 decades.
- On sets A, L, H and U the two differences from the registered P go together (correlation +0.84 to +0.95): where the dense reading lies above the registered P, the other-basis P does too. On D and C2 they do not (+0.02 and +0.25).
- The other-basis P is not simply closer to the dense reading: on set U it is nearer P_dense than the registered P is on 4 of 64 orbits only. Each of the three numbers is one sample of directions; none of them is the value that an unlimited cloud would give, and the dense reading is tied to the frozen basis as well.

### The bar statistics with both radii

@@e3_bars@@
@@e3_pairs@@
- **Every bar of the sets A, D, C2, L and H lies on the same side with either radius.** The largest change of a bar statistic is +0.0158 (L2, 4 near pairs of 253); the bar whose registered value lies nearest its bar value is A2 (0.0243 inside it), and it moves by +0.0020.
- **The two statistics of set U, as printed; no verdict attaches to either column:** abs(median x) 0.1843 with the registered P and 0.1684 with the other basis (bar value 0.30); the difference of shares 8/496 = 0.0161 with the registered P and 15/496 = 0.0302 with the other basis (bar value 0.03), two numbers that lie on either side of that bar value. Set U is uninformative whatever P is: the condition that makes it so uses measured shares only. The table prints no distance from a bar value for set U.
- Of the 2,080 near pairs of the six sets, the rule says something else with the other basis on 21 (A 1, D 1, C2 0, L 4, H 4, U 11).
- With the frozen basis function and phase times computed from the protocol text, P differs from the registered value by at most 1.4 % (checker's report, section 6; file `e3_summary.json`).

### What a successor definition would need (a suggestion, not a decision)

So that the text alone fixes the number, three things, each with its evidence above:

1. **A cloud that does not refer to a basis.** The quantity behind rho_geo and E_perp is a level that half of the displacements, by weight, reach or exceed. Taken over all directions of the unit sphere of the displacement space it is the same for every orthonormal basis; only its estimate from 128 fixed coordinate lists is not. A successor could define the level over all directions and state how accurately it is to be computed (a much larger cloud, or a fixed rule of numerical integration over the sphere), or fix the directions in a frame built from the orbit itself by a stated convention. Evidence on size: two clouds of the frozen code (128 and 512 directions) differ by 0.0054 to 0.0150 decades root mean square per set and by 20.6 % on one orbit; if the two differ by sampling alone and the error falls with the square root of the number of directions, neither of which was checked, a cloud of roughly @@NDIR_LO@@ to @@NDIR_HI@@ directions, depending on the set, would be needed for 0.5 % (`e3_summary.json`).
2. **Arithmetic that the text fixes, or a tolerance that admits what it leaves open.** With the frozen basis function, the phase times alone, computed from the text, move P by up to 1.4 %.
3. **A tolerance tested before the freeze by a second code with its own basis,** and bars placed so that the distance expected between a statistic and its bar value is larger than that tolerance. The registered 5 % was narrower than the dependence that the protocol itself reports for the quantity (protocol 10.8; `LOGBOOK.md` entry 22).

### What E3 shows, and what it cannot show

It shows the size of the dependence on these 512 orbits for one other basis, that it is a shift with one sign inside set U and not only scatter, and that no bar of the sets A, D, C2, L and H changes side under it.

It cannot show the full range: one other basis was run, not many, and the largest difference found (41.5 %) need not be the largest there is. It cannot say which of the readings is nearest the value of an unlimited cloud. It does not test the rule again: the bars with the other-basis P are a sensitivity reading on the same measured orbits, and the verdicts are those of the frozen script.

## E4 (Exploratory). Figure: predicted against measured radius

*Exploratory presentation of registered numbers: the figure shows column P and the measured rho_50 of the frozen run for the 512 in-scope orbits. It decides nothing.*

Files: `fig_predicted_vs_measured_light.svg` (for a light page) and `fig_predicted_vs_measured_dark.svg` (for a dark page); 900 by 764 units, transparent background, system font stack, no script, no external font or image, no `<style>` element and distinct element ids in the two files, so both can be placed in one page. Table view: `fig_predicted_vs_measured_table.csv` (512 rows; no orbit id; rows numbered inside each set by predicted radius). Code: `e4_figure.py`.

![Predicted radius P against measured radius rho_50, six panels](fig_predicted_vs_measured_light.svg)

**Caption.** Each dot is one of the 512 in-scope orbits of the round-3 test (linearly stable orbits about which the rule makes a prediction): across, the radius P predicted from the orbit alone before any neighbour was run; up, the measured radius rho_50, the distance at which the share of neighbours that are regular over 2,000 periods falls through one half. The dashed line is "measured = predicted"; the grey band, a factor 2 either way, is a reading aid and not a bar of the test. The triangle in panel L is one orbit whose measured radius lies below the smallest distance measured; its height is a code, not a measurement, and it is not counted inside the band. On sets A, D, C2, L and H, drawn from families seen in development, the rule met its registered bars (on H the one bar tests the size of the radius at the median and nothing more; on D the bars test its size and the spread of its error). The verdict of set U, drawn from the second branch of a construction whose other branch was seen in development, is "uninformative": a condition registered in advance says that its measurement cannot decide, so no verdict "met" or "not met" attaches to its panel, and the figure says nothing about transfer. The fixed sentences of the test are in `results/110_round3_test/test_run/r3_conclusion.md`.

Notes for whoever places the figure:

- **Form and colour.** Six small panels on common logarithmic axes from 0.000001 to 1; one colour, because there is one series. Blue `#257de0` on the light page and `#338ced` on the dark page are slot 1 of the palette of the `dataviz` skill; the colour check of the skill was run on the page surfaces `#ffffff` and `#0b1726` (lightness band, chroma floor, contrast at least 3:1: all met). Text and hairlines use the inks of the owner page (`experiments/099_report_page/build.py`).
- **Marks.** A measured radius outside the ladder is a hollow triangle at its coded value: there is one, in set L, below the ladder. The grey bar just right of each panel is the ladder of the set on the measured axis; it stands outside the frame so that it covers neither the dashed line nor a mark. The dots are smaller (6.2 units) than the 8 the skill asks for, because up to 128 of them share a panel 262 units wide; each carries a thin ring in the page colour.
- **Numbers and words in the panels.** "111 of 128 orbits inside the band" and its five companions are the counts "within a factor 2" of the frozen reports (A 111 of 128, D 96 of 96, C2 80 of 96, L 54 of 64, H 53 of 64, U 41 of 64). The band is a reading aid; no bar of the test is a count of orbits inside it. The orbit of L below the ladder has no x and is not inside the band, although its triangle is drawn at a coded height that falls on the band; panel L says "(the triangle is not counted)". Under each panel heading stands the verdict of the set in the fixed words: "met its registered bars", with the qualifiers of the pattern sentence for D ("size and spread", that is, of the error of the radius) and H ("size only"), and "verdict: uninformative" for U, whose count carries "(no verdict attaches)".
- **Hover.** Every mark has a `<title>` with its two radii and x, which a browser shows on hover when the SVG is placed inline or opened by itself. It names the set and no orbit.
- **Looked at.** Both files were rendered to PNG with `rsvg-convert` at one and two times their size, on `#ffffff`, `#0b1726` and `#191919`; two label collisions found in the first rendering were removed. After the check of the report (27 December) the ladder bar was moved outside the frame, the words of panels D, L and U and of the legend were changed as described above, and both files were rendered and looked at again at two times their size on `#ffffff` and `#0b1726`.
- **What the common axes cost.** The measured radii of the 96 orbits of set D span 0.55 decades in all (0.18 decades for the middle 68 %, frozen report) and print as one cluster. That is the family, not the drawing: on set D the registered bars test the size and the spread of the error, and the frozen sentence of D says that the share of near pairs right carries no bar there.

## E5 (Exploratory). Input for the design of a possible fourth round

*Exploratory: suggestions only. Nothing here designs a round, decides that one is run, or is a verdict. Who decides the use of the last iteration round is said in `REPORT_round3.md`, section 6. Every suggestion below is read off the outcomes of this test (hindsight).*

**1. Which kind of family counts as not seen.**

- Evidence: the family of set U is the second branch of a construction whose other branch was seen in development; candidate number i of its list has the mass ratios of candidate i of the list of set H (protocol 6.7); its region, its ladder and the conditions under which it is uninformative were set with a grid and six pilot orbits of the family in view (protocol 10.14).
- Evidence (E1): in the 64 measured orbits of set U the measured radius is close to a function of one known parameter (rank correlation with X +0.97). Rules that know only X and are fitted on the outcomes are right on 0.851 and 0.877 of the near pairs of U, beside 0.746 for P; on set H the same two rules are right on 0.916 and 0.920, beside 0.804 for P and 0.826 for one refitted radius (frozen reports, no bar).
- Suggestion: a family built by a construction that is not a branch or a slice of one already measured, with its own random stream and mass region; and, checked on a small pilot that computes no candidate radius, a family whose measured radius is not governed by one known parameter, so that a rule cannot do well merely by rising with that parameter.

**2. How to set a ladder so that the set cannot become uninformative in this way.**

- Evidence (E1): all eleven orbits lie where the top rung is less than 0.6 decades above rho_50; none of the 37 orbits with more room is among them. At the top rung the median level shift of the draws is 0.31 to 0.68 for every orbit of the set, and at the rung 0.133 its median over the orbits is already 0.11. The pilot before the freeze had shown one of five linearly stable orbits, the one with the largest X, with a share of 0.19 to 0.25 at the top of the ladder.
- Suggestion: fix the region from the pilot so that the largest radius expected in it lies at least 0.6 decades below the top rung (in this test no orbit with that much room had a share above 0.1 at the top rung), and so that the top rung lies where the draws are still displacements of the orbit. The orbits of set U are development data now, and their family cannot serve again as a family not seen; the counts of E1 (1 of 42 orbits with X below 7, 2 of 51 below 8) are an illustration of how a pilot could be read, not a proposal for this family.
- Suggestion: pilot the edges of the region with enough orbits to estimate a rate of one in ten; five orbits cannot.
- Suggestion: consider a condition that acts on single orbits and is registered in advance (an orbit whose share has not come down at the top rung is entered as a radius outside the ladder, with a limit on how many such orbits a set may hold), in the place of a condition that voids the whole set. This rule, like the 0.6 decades above, is read off the outcomes of this test (hindsight); a set designed that way would have to be judged on fresh orbits of another family, under a new freeze.
- Open point from the data: on the two orbits followed at the top rung, the counts of regular neighbours there were 6 and 6 over 2,000 periods and 0 and 2 over 8,000. Whether the condition should be read at a longer horizon cannot be settled with two orbits.

**3. What to do about the basis dependence.**

- Evidence (E3): P moves by more than 5 % on 48 of 512 orbits and by up to 41.5 % with another basis; inside set U the shift has one sign (median +3.7 %); the difference of shares of U reads 0.0161 or 0.0302, on either side of the bar value 0.03, with no verdict attaching to either; no bar of A, D, C2, L or H changes side, the largest change being 0.0158 and the smallest distance of a registered value from its bar value 0.0243.
- Suggestion: before any new freeze, a definition of the cloud that does not refer to a basis, with a stated accuracy (E3, "What a successor definition would need"); a tolerance for an independent recomputation that a second code with its own basis has met on development orbits; and a rule that a bar counts as decided only when its statistic keeps its side over that tolerance.

**4. Which bars would be decisive.**

- Evidence: a bar on the size of the radius alone is met by shuffled predictions whenever P meets it (protocol 7.4), and the one bar of set H is of that kind. A bar "P against one refitted radius" can be met by any quantity that rises with the parameter that governs the radius (protocol 10.15), and in both hierarchical families a rule that knows only X, fitted on the outcomes, is right on more near pairs than P (point 1).
- Suggestion: for a family with known parameters, a bar on P against a rule that knows those parameters only and is fitted without the orbit it is scored on. That is the comparison which says whether P adds to what the parameters already tell.
- Evidence (E2; hindsight, no verdict on any comparison): neither P nor any other radius of the frozen tables has the smallest abs(median x), the smallest half width of x and the largest share of near pairs right on each of A, D, C2, L and H. One candidate (rho_cov x 0.637 with the cap) has a smaller abs(median x) and a larger share of near pairs right than P on each of them, and a larger half width on A, D and C2; the 95 % intervals of its difference from P in the share of near pairs right hold 0 on each of them. Suggestion: if a successor wants another primary, it is chosen and frozen before fresh orbits are measured; the 512 orbits of this test are development data now.
- Evidence (E1): the twelve radii of U followed to 8,000 periods are all smaller than at 2,000 (median -0.022 decades), and the campaign measures "regular over 2,000 periods" only. Suggestion: if the owner's question about longer times is to be approached, a registered statistic on how the measured radius changes with the horizon belongs in the design; this test had it as two secondary measurements: twelve in-scope orbits of set U and 32 short-horizon orbits of set D (27 radii smaller, 5 equal, none larger at 8,000 periods; frozen report of D).

**What E5 cannot do.** It does not weigh cost, it does not choose a family, and it does not say that a fourth round should be run. No independent human literature review has been made.

## Files, commands, checks

```
cd <campaign folder>; export PYTHONDONTWRITEBYTECODE=1
cd experiments/120_round3_exploratory
../../.env/bin/python -B e1_set_u_anatomy.py
../../.env/bin/python -B e2_candidates_side_by_side.py
../../.env/bin/python -B e3_basis_dependence.py
../../.env/bin/python -B e4_figure.py
../../.env/bin/python -B make_readme.py
```

Each script takes a few seconds, reads only files under `results/110_round3_test/test_run/` and `results/110_round3_test/recompute/v_check/`, and writes only into this folder. None imports a module of the campaign, integrates an orbit, or starts a stage of the pipeline. `xcommon.py` holds the shared reading and the statistics.

Checks that the scripts make themselves:

- the thirteen bar statistics computed here with the registered P equal those of the frozen reports, and with the other-basis P those of the checker (`recompute/v_check/v6_other_basis.json`), to twelve decimals; with the registered dense reading they equal the values that the frozen reports print for it;
- the counts "within a factor 2" of the figure equal those of the frozen reports;
- the verdicts and the pattern are read from `r3_conclusion.json`, not typed;
- `make_readme.py` compares about one hundred of the numbers quoted in this text with the summary files and stops if one differs.

Not done here: no neighbour and no orbit was integrated; the other-basis radii are those of the checker's run and were not recomputed; no interval was computed for any number of E1 or E3.

Review: on 27 December 2026 three checking agents read this folder together with `REPORT_round3.md` (numbers against the sources, wording against protocol 7.10, a cold reading); the scripts and this text were repaired afterwards (the fate table of E1 now has every category; the interval on set C2 in E2 is described as the table prints it; the words "better" and "worse" and every conditional reading of set U were removed; the figure was redrawn). The repaired text was not read by a further agent.
"""


def main():
    con, nd_lo, nd_hi = checks()
    frag = {}
    for name in ("e1_tables.md", "e2_tables.md", "e3_tables.md"):
        frag.update(fragments(name))
    text = TEXT.replace("@@NDIR_LO@@", "{:,}".format(int(round(nd_lo, -2)))).replace("@@NDIR_HI@@", "{:,}".format(int(round(nd_hi, -2))))
    text = text.replace("@@LISTING@@", con["listing"]).replace("@@U_SENTENCE@@", con["sentences_of_the_sets"]["U"])
    for k, v in frag.items():
        text = text.replace("@@%s@@\n" % k, v + "\n")
    left = re.findall(r"@@\w+@@", text)
    assert not left, left
    assert text.startswith("Exploratory. Nothing in this folder was registered before the test; nothing here is a verdict or changes one.")
    for bad in ("hpro114-T", "hier114-T", "lag111-T", "roadmap_case1:", "roadmap_case2:", "nonhier135445:"):
        assert bad not in text, bad
    xc.write_text("README.md", text)
    print("README.md written,", len(text.split()), "words")


if __name__ == "__main__":
    main()
