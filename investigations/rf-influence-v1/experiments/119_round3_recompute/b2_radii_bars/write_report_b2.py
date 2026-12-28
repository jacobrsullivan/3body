#!/usr/bin/env python
"""Writes <out>/REPORT.md of b2_radii_bars from the first-pass files, the comparison files and
the supplementary checks.  Every number in the tables is read from those files."""
import argparse
import json
import os

SETS = ["A", "D", "C2", "L", "H", "U"]


def g(x):
    if x is None:
        return "-"
    if isinstance(x, bool):
        return "yes" if x else "no"
    if isinstance(x, int):
        return str(x)
    return repr(x)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    O = a.out
    fp = {s: json.load(open(os.path.join(O, "first_pass", "stats_%s.json" % s))) for s in SETS}
    cp = {s: json.load(open(os.path.join(O, "comparison", "compare_%s.json" % s))) for s in SETS}
    sup = json.load(open(os.path.join(O, "supplement", "supplement.json")))
    sums = open(os.path.join(O, "first_pass_SHA256SUMS.txt")).read().rstrip("\n")
    L = []
    w = L.append
    w(TEXT_HEAD)
    w("```\n" + sums + "\n```\n")
    w(TEXT_METHOD)

    # ---- overview table ---------------------------------------------------------------------
    w("\n## 4. Result in one table\n\n")
    w("| set | verdict by the script | verdict by my numbers | largest relative difference of rho_50 (orbits compared) "
      "| (orbit, rung) pairs with a different count of regular neighbours | largest difference of a bar statistic |\n|---|---|---|---|---|---|\n")
    for s in SETS:
        c = cp[s]
        v = c["verdict"]
        vs, vm = v["script_json"], v["mine"]
        if s == "A":
            vs += "; orbit-level " + c["verdict_orbit_level"]["script_json"]
            vm += "; orbit-level " + c["verdict_orbit_level"]["mine"]
        bmax = max(b["abs_difference"] for b in c["bars"])
        w("| %s | %s | %s | %.3g (%d) | %d of %d | %.3g |\n" % (
            s, vs, vm, c["orbit_table"]["largest_relative_difference_rho50"], c["orbit_table"]["radii_compared"],
            c["share_curves_final"]["regular_count_differ"], c["share_curves_final"]["compared"], bmax))
    w("\nEvery verdict of the script is reproduced. No measured radius differs by more than a relative 1e-9 "
      "(the largest difference is 1.6e-15, the size of rounding in double precision). No count differs. "
      "No bar statistic differs by more than 1e-9 (largest 7.8e-16; over all 193 statistics and counts compared, section 7, the largest difference is 1.3e-15). **No bar statistic lies within 1e-9 of its bar**; "
      "the nearest is U2 (0.0161 against 0.03, distance 0.0139, not met, and no verdict in an uninformative set), "
      "then A2 (0.0757 against 0.10, distance 0.0243).\n")

    # ---- thirteen bars ------------------------------------------------------------------------
    w("\n## 5. The thirteen deciding bar statistics\n\n")
    w("| bar | set | statistic | bar | script (JSON) | mine (first pass) | abs difference | script: met | mine: met | script's markdown prints | distance of my value from the bar | within 1e-9 of the bar |\n"
      "|---|---|---|---|---|---|---|---|---|---|---|---|\n")
    for s in SETS:
        for b in cp[s]["bars"]:
            w("| %s | %s | %s | %s %s | %s | %s | %.3g | %s | %s | %s, %s | %.4g | %s |\n" % (
                b["bar"], s, b["statistic"], b["op"], g(b["bar_value"]), g(b["script_observed"]),
                g(b["mine_observed"]), b["abs_difference"], g(b["script_met"]), g(b["mine_met"]),
                b["md_observed"], b["md_met"], b["distance_to_bar"], "YES" if b["within_1e_9_of_bar"] else "no"))
    u = fp["U"]["bars"]
    w("\nBar U2 has two parts. The difference of the shares is %s (bar >= 0.03): not met. The spread condition "
      "(16 %% to 84 %% range of log10 rho_50 of the in-scope orbits with a radius inside the ladder at least 0.5 decades) "
      "is met: my value %s, script %s. U2 as a whole: not met, in the script and here. "
      "The four bars on a difference of two shares were also decided here with exact fractions "
      "(A1 %s, C2-2 %s, L2 %s, U2 %s of the near pairs); the exact and the double-precision comparison give the same answer for all four.\n" % (
          g(u["U2_difference_alone"]["value"]), g(u["U2_spread_condition"]["value"]),
          g([r for r in cp["U"]["statistics"] if r["item"] == "spread_log10_rho50"][0]["script"]),
          fp["A"]["statistics"]["diff_P_C0_exact"], fp["C2"]["statistics"]["diff_P_C0_exact"],
          fp["L"]["statistics"]["diff_P_C0_exact"], fp["U"]["statistics"]["diff_P_C0_exact"]))

    # ---- uninformative conditions ---------------------------------------------------------------
    w("\n## 6. The conditions of section 7.6, every one evaluated for every set\n\n")
    w("| set | condition | my value | holds (set uninformative) | script |\n|---|---|---|---|---|\n")
    for s in SETS:
        inf = cp[s]["informative"]
        for k, v in fp[s]["uninformative_conditions"].items():
            w("| %s | %s | %s | %s | %s |\n" % (
                s, k.replace("_", " "), v["value"], "YES" if v["holds"] else "no",
                "set informative: %s%s" % (g(inf["script_set_informative"]),
                                           ("; reason printed: " + "; ".join(inf["script_why_not"])) if inf["script_why_not"] else "")))
    w("\nSecond measurement of U (section 7.8), which is one of the conditions: script passed = %s, mine passed = %s.\n" % (
        g(cp["U"]["U_second_passed"]["script"]), g(cp["U"]["U_second_passed"]["mine"])))
    w("\nOrbit-level outcome (section 7.6, second bullet). It decides a verdict in set A only (bar A3).\n\n")
    w("| set | reference distance | rung used | in-scope orbits measured yes / no (mine) | smallest class allowed | reference is a rung | my reading: informative | script: informative |\n|---|---|---|---|---|---|---|---|\n")
    cmin = {"A": 20, "D": 20, "C2": 20, "L": 15, "H": 15, "U": 15}
    for s in SETS:
        ol = fp[s]["statistics"]["orbit_level"]
        c = fp[s]["orbit_level_uninformative_conditions"]
        mine_inf = not (c["set_uninformative"] or c["in_scope_class_below_minimum"] or c["reference_not_a_rung"])
        w("| %s | %s%s | %s | %d / %d | %d | %s | %s | %s |\n" % (
            s, "%.6g" % ol["reference_distance"], " (from the outcomes; descriptive)" if ol["descriptive_only"] else "",
            g(ol["rung"]), ol["in_scope_measured_yes"], ol["in_scope_measured_no"], cmin[s],
            g(ol["reference_is_a_rung"]), g(mine_inf), g(cp[s]["informative"]["script_orbit_level_informative"])))

    # ---- per set ---------------------------------------------------------------------------------
    w("\n## 7. Per set: counts, checksums, every compared statistic\n")
    for s in SETS:
        c, m = cp[s], fp[s]
        w("\n### Set %s\n\n" % s)
        cn = m["counts"]
        nb = m["neighbour_file"]
        w("| count | value |\n|---|---|\n")
        w("| orbits in `predictions.csv` (all measured) | %d |\n" % cn["orbits"])
        w("| by group | %s |\n" % ", ".join("%s %d" % kv for kv in cn["other_groups"].items()))
        w("| in-scope orbits | %d |\n| in-scope orbits scored | %d |\n" % (cn["in_scope"], cn["in_scope_scored"]))
        w("| negative controls scored | %d |\n" % cn["negative_controls_scored"])
        w("| near pairs (in-scope orbits) | %d |\n" % m["statistics"]["near_pairs"])
        w("| in-scope radii below / inside / above the ladder | %d / %d / %d |\n" % (
            m["statistics"]["n_below_ladder"], m["statistics"]["n_inside_ladder"], m["statistics"]["n_above_ladder"]))
        w("| neighbour records read from `neighbours.jsonl` | %d (planned: %d orbits x %d rungs x 32 = %d) |\n" % (
            nb["records"], cn["orbits"], LADDER_N[s],
            cn["orbits"] * LADDER_N[s] * 32))
        w("| records twice / with a rung value off the ladder / of an orbit not in the predictions | %d / %d / %d |\n" % (
            nb["duplicates"], nb["rho_mismatch"], nb["unknown_orbit"]))
        w("| by end status | %s |\n" % ", ".join("%s %d" % kv for kv in sorted(nb["status"].items())))
        w("| by my label at 2,000 periods | %s |\n" % ", ".join("%s: %d" % kv for kv in sorted(nb["reasons"]["2000"].items())))
        w("| neighbours with no usable result (missing, error, or without the linear excursion that the label needs): the technical failures of section 7.7 | %d (orbits concerned: %d) |\n" % (
            cn["neighbours_technical"], cn["orbits_technical"]))
        ni = c["neighbours_in_scope"]
        w("| neighbours of in-scope orbits | mine %d, script %d |\n" % (ni["mine"], ni["script"]))
        w("| of these with what the script's report calls a technical label (unreliable energy, step limit, failed; all counted as not regular) | mine %d, script %d |\n" % (
            ni["mine_with_technical_label_unreliable_steplimit_failed"], ni["script_with_technical_label"]))
        w("| stored span of the linear excursion against P* of section 5.2 computed from mu of `predictions.csv` | %d checked, %d differ |\n" % (
            nb["span_checked"], nb["span_mismatch"]))
        if "neighbour_long_file" in m:
            nl = m["neighbour_long_file"]
            w("| records read from `neighbours_long.jsonl` | %d of %d orbits; twice %d; off the ladder %d |\n" % (
                nl["records"], nl["orbits"], nl["duplicates"], nl["rho_mismatch"]))
        w("\nSHA-256 of the files read, and whether the same value stands in `LOGBOOK.md` (entry 20 for `predictions.csv`, entry 21 for the record files):\n\n")
        for k, v in c["checksums"].items():
            w("- `%s` `%s`: %s\n" % (k, v["sha256"], "equal to the logbook" if v["found_in_LOGBOOK"] else "NOT FOUND IN THE LOGBOOK"))
        sf, otb = c["share_curves_final"], c["orbit_table"]
        w("\nAgainst `share_curves.csv` (rows `final`, 2,000 periods): %d (orbit, rung) pairs here, %d there, %d compared; number of neighbours differs in %d; number regular differs in %d; share differs in %d.  "
          "Rows `half` (1,000 periods; not part of the first pass, recomputed in the comparison step): %d pairs, number regular differs in %d.  "
          "The categories of the share curves (chaotic by MEGNO, unreliable energy, escape, close approach, regular but for the 'near' condition) were also recounted from the raw records: pairs that differ %s.\n" % (
              sf["pairs_mine"], sf["pairs_script"], sf["compared"], sf["n_differ"], sf["regular_count_differ"], sf["share_differ"],
              c["share_curves_half_horizon"]["pairs"], c["share_curves_half_horizon"]["regular_count_differ"],
              sum(c["share_curve_categories_pairs_that_differ"].values())))
        w("\nAgainst `orbit_table.csv`: %d radii compared; **largest relative difference of rho_50: %.3g** (orbit `%s`: mine %s, table %s); censoring codes that differ: %d; shares that differ: %d; orbits whose flag `complete` contradicts my technical-failure flag: %d.\n" % (
            otb["radii_compared"], otb["largest_relative_difference_rho50"], otb["worst"][0], otb["worst"][1], otb["worst"][2],
            otb["codes_that_differ"], otb["shares_that_differ"], otb["complete_flag_differs"]))
        if "long_measurement" in c:
            lm = c["long_measurement"]
            w("\nSecond measurement against the rows `long` and `long_half` of `share_curves.csv` and the columns `rho50_v2_long`, `rho50_v2_long_half`%s of `orbit_table.csv`: %d (orbit, horizon, rung) pairs compared, number regular differs in %d, pairs only in the script's table %d; %d radii compared, largest relative difference %.3g, codes that differ %d; orbits whose list of rungs differs %d.\n" % (
                ", `rho50_v2_final_on_long_rungs`" if s == "U" else "", lm["rung_pairs_compared"], lm["regular_count_differ"], lm["pairs_only_in_script"],
                lm["radii_compared"], lm["largest_relative_difference_rho50"], lm["codes_that_differ"], lm["orbits_whose_rung_list_differs"]))
        w("\n| statistic or count | script (JSON) | mine (first pass) | abs difference | agrees (1e-9; counts exact) |\n|---|---|---|---|---|\n")
        for r in c["statistics"]:
            if not r.get("compared", True):
                continue
            w("| %s | %s | %s | %s | %s |\n" % (r["item"], g(r["script"]), g(r["mine"]),
                                               "%.3g" % r["abs_difference"], "yes" if r["agrees"] else "NO"))
        v = c["verdict"]
        w("\nVerdict of the set: script JSON **%s**, script markdown **%s**, `r3_conclusion.json` **%s**, mine **%s**.\n" % (
            v["script_json"], v["script_md"], v["conclusion_json"], v["mine"]))
        if s == "A":
            v = c["verdict_orbit_level"]
            w("Orbit-level verdict (bar A3): script JSON **%s**, script markdown **%s**, `r3_conclusion.json` **%s**, mine **%s**.\n" % (
                v["script_json"], v["script_md"], v["conclusion_json"], v["mine"]))
        if s == "D":
            h = m["statistics"]["horizon_hypothesis"]
            w("\nHorizon hypothesis (section 7.8; no bar): %d short-horizon orbits, %d scored (both radii inside the ladder, finite positive P). Median x of the in-scope orbits at 2,000 periods %s; of the scored short-horizon orbits %s at 2,000 and %s at 8,000 (at 4,000, reported only: %s). d_2000 = %s, d_8000 = %s, difference %s, share of the distance closed %s. Outcome by my numbers: **%s**; by the script: **%s**. The 95 %% interval was not recomputed.\n" % (
                h["short_horizon_orbits"], h["scored"], g(h["median_x_in_scope_2000"]), g(h["median_x_short_2000"]), g(h["median_x_short_8000"]),
                g(h["median_x_short_4000_where_inside"]), g(h["d_2000"]), g(h["d_8000"]), g(h["d_2000_minus_d_8000"]), g(h["share_closed"]),
                h["outcome"], c["D_horizon_outcome"]["script"]))
        if s == "U":
            sm = m["statistics"]["second_measurement_U"]
            pl = sup["U"]["second_measurement_plan"]
            w("\nSecond measurement (section 7.8): %d orbits planned, %d with both radii inside their rungs; median of log10(rho_50 at 8,000 / rho_50 at 2,000) = %s (limit 0.1 in size; at least 8 orbits): **passed** by my numbers and by the script. "
              "The 2,000-period labels of the long records equal those of the main records for all %d neighbours compared (%d differ). "
              "The 12 orbits are the 12 earliest in-scope orbits of `predictions.csv`: %s. Their rungs, chosen again here from my main-run shares by the rule of section 6.7, equal the rungs found in `neighbours_long.jsonl` for all 12 (orbits that differ: %d; orbits on the fallback 'within half a decade of rho_50': %d).\n" % (
                sm["orbits_planned"], sm["orbits_scored"], g(sm["median_log10_rho50_8000_over_2000"]),
                sm["labels_2000_long_vs_main_compared"], sm["labels_2000_long_vs_main_differ"],
                g(pl["flagged_are_the_12_earliest_in_scope_orbits_of_predictions_csv"]), len(pl["orbits_whose_rungs_differ"]), pl["orbits_on_the_fallback_rule"]))
            top = sup["U"]["U_top_rung_regular_counts_of_in_scope_orbits_sorted"]
            w("\nThe condition that makes set U uninformative: the number of regular neighbours (of 32) at the top rung 0.562, for the 64 in-scope orbits, sorted: %s. A share above 0.1 needs at least 4 of 32. **%d orbits** have 4 or more; the registered limit is 10 %% of 64 orbits, that is at most %d. The count is not near its limit, and it does not depend on whether 'above' is read as '>' or '>=' (no share equals 0.1).\n" % (
                top, sup["U"]["U_top_rung_orbits_with_share_above_0.1"], sup["U"]["U_top_rung_largest_number_of_orbits_allowed"]))
            w("\nWhat the two bar statistics of U would give if the set were informative (not a verdict): U1 met, U2 not met, that is 'level only'.\n")

    # ---- supplementary --------------------------------------------------------------------------
    w(TEXT_DIFF)
    w("\n| set | file | alive neighbours without a linear excursion (all fail condition 2 or 3) | of them passing conditions 1 to 3 (would be technical) | orbits that the stricter reading would call technical | nearest MEGNO to 3 | nearest energy error to 1e-9 (relative) | nearest excursion to 3 x linear (relative) |\n|---|---|---|---|---|---|---|---|\n")
    for s in SETS:
        for fn in ("neighbours.jsonl", "neighbours_long.jsonl"):
            if fn in sup[s]:
                d = sup[s][fn]
                w("| %s | %s | %d | %d | %d | %.3g | %.3g | %.3g |\n" % (
                    s, fn, d["alive_without_linear"], d["alive_passing_1_to_3_without_linear"],
                    d["orbits_with_an_alive_neighbour_without_linear"], d["nearest_megno_to_3"],
                    d["nearest_energy_to_1e_9_relative"], d["nearest_excursion_ratio_to_3_relative"]))
    w("\n| set | (orbit, rung) pairs with a share of exactly 1/2 | orbits with more than one downward crossing | near pairs with the slack 1e-12 / without it | nearest abs(log10(rung / rho_50)) to 0.5 | cuts of C0 that share the largest count |\n|---|---|---|---|---|---|\n")
    for s in SETS:
        d = sup[s]["first_pass_tables"]
        w("| %s | %d | %d | %d / %d | %.3g | %d |\n" % (
            s, d["orbit_rung_pairs_with_share_exactly_one_half"], d["orbits_with_more_than_one_downward_crossing"],
            d["near_pairs_with_slack_1e_12"], d["near_pairs_with_slack_0"],
            d["smallest_distance_of_abs_log10_rung_over_rho50_from_one_half"], d["cuts_of_C0_with_the_largest_count"]))
    w(TEXT_TAIL)
    with open(os.path.join(O, "REPORT.md"), "w") as f:
        f.write("".join(L))
    print("written", os.path.join(O, "REPORT.md"), sum(len(x) for x in L), "characters")


LADDER_N = {"A": 9, "D": 8, "C2": 9, "L": 17, "H": 22, "U": 25}

TEXT_HEAD = """# Independent recomputation, step 5 (b) of protocol section 8.4: measured radii and bar statistics

Label `b2_radii_bars`. Written 27 December 2026 by an AI research agent (Claude) that wrote neither the pipeline nor the analysis script of round 3. Campaign folder: `investigations/rf-influence-v1`; paths below are relative to it. Not reviewed by a human.

## 1. Result

**The recomputation agrees with the frozen script.** With my own code, written from the text of `PROTOCOL_ROUND3.md` alone, the first pass gave:

- the same number of regular neighbours as `share_curves.csv` on every one of the 8,550 (orbit, rung) pairs of the six sets at 2,000 periods (273,600 neighbour records), and on all 692 (orbit, horizon, rung) pairs of the two second measurements (11,072 records);
- the same measured radius rho_50 as `orbit_table.csv` for all 657 orbits, to a relative 1.6e-15 at worst (tolerance 1e-9), and the same censoring code for every orbit;
- the same value of every one of the thirteen deciding bar statistics, to 7.8e-16 at worst (tolerance 1e-9), and the same "met" or "not met" for every bar;
- the same answer for every condition of section 7.6, and the same verdicts: **A met; A orbit-level met; D met; C2 met; L met; H met; U uninformative** (for 11 of 64 in-scope orbits the share at the top rung is above 0.1; at most 6 are allowed);
- the same two secondary measurements at 8,000 periods: horizon hypothesis of set D "closer"; second measurement of set U passed.

There was no first-pass difference, so there is no second pass. No bar statistic lies within 1e-9 of its bar. Section 8 lists the places where the protocol text left me a choice; none of them changes a number on these data, and I found no difference between the text and what the script printed.

## 2. What was and was not recomputed

Recomputed, from `neighbours.jsonl` (and `neighbours_long.jsonl` for D and U) and `predictions.csv` of each of the six sets:

1. the label v2 of every neighbour record (section 5.2), from the stored fields of the record;
2. the share regular at every rung of every measured orbit (5.3), the measured radius rho_50 and its code (5.4), for the in-scope orbits, the negative controls and the short-horizon orbits of D;
3. the near pairs, the share of near pairs right of P, the refitted single radius C0, the difference P minus C0 (also as an exact fraction), x and its median and half width, the half width of log10 rho_50 over the same orbits and the ratio of bar D3, the orbit-level outcome and its balanced accuracy at the reference distance, the spread of the radii (sections 2, 3.5, 3.6, 7.2);
4. the thirteen bars of section 7.3, the 5 % rule of section 7.7, every condition of section 7.6 for every set, the verdict of every set and the orbit-level verdict of A (7.10);
5. the two secondary measurements of section 7.8: the horizon hypothesis of D (point values) and the second measurement of U, and the choice of the 12 orbits and of their rungs (6.7).

Not recomputed:

- **Anything that needs an integration.** The fields of a neighbour record (survival to the horizon, energy error, MEGNO, stored excursion, linear excursion and its span) are taken as stored. Only one of them was checked: the stored span of the linear excursion equals P* of section 5.2, computed from the column `mu` of `predictions.csv`, for all 159,703 linear entries of the eight files (0 differ).
- **The predictions.** Column `P` of `predictions.csv` is taken as fixed (it equals column `PE` textually on every row; no orbit has `P_abstains` or `P_infinite` set). Scope, group and linear stability are read from the same file. Recomputing predicted radii is part (c) of step 5, not this part.
- **Bootstrap intervals, shuffles, strata, the comparators C1, comparator C2, C3, NN, the secondary readings, the share with every orbit weighted alike, the all-pairs balanced accuracy, the re-check at tolerance 1e-15, the fixed sentences.** None of them decides a bar.
- **Branches that the data never reach.** No orbit is a technical failure, no P abstains or is infinite, no prediction failed, no near-pair or bar value sits on a threshold. My code has these branches, written from the text, but this run does not test them against the script.

## 3. Independence, in the order asked

(i) The code `experiments/119_round3_recompute/b2_radii_bars/recompute_b2.py` was written from `PROTOCOL_ROUND3.md` (sections 2 to 8, Appendix A and C) and uses numpy and the standard library only. The registered numbers (ladders, thresholds, bars) are typed from Appendix A, not read from the campaign's config. I did not open `r3_analyse.py`, `r3_tables.py`, `r3_lib.py`, `r3_run.py`, `r3_workers.py`, `label_v2.py`, anything in `experiments/112_round3_stats/` or `src/rfi_r3/`, or any file of another recomputation agent, **at any time**: since nothing differed, there was no reason to read the frozen code afterwards either. So this report can say that the script's printed numbers follow from the protocol text as I read it; it cannot say anything about lines of the code.

What I did read before the first pass, besides the protocol: the raw inputs (`neighbours.jsonl`, `neighbours_long.jsonl`, `predictions.csv`, `selection.json`, `predictions.sha256`) to learn their field names, and `second_plan.json` of D and U. Two things a reader should know: (1) `second_plan.json` of U holds the pipeline's own rho_50 of 12 orbits; I saw those 12 numbers before my first pass and did not use them. (2) The task text that started this work named the script's verdicts. Neither enters the code.

(ii) The first pass was written to `results/110_round3_test/recompute/b2_radii_bars/first_pass/` and its checksums to `first_pass_SHA256SUMS.txt` before I opened `orbit_table.csv`, `share_curves.csv`, `tables_meta.json`, an analysis report or `r3_conclusion.*`. (The same code had been run once into a scratch folder to see that it ran; that output is byte-identical to the first pass.) The checksums, which still hold:

"""

TEXT_METHOD = """
(iii) Then the comparison (`compare_b2.py`), and after it the supplementary checks of section 8 (`supplement_b2.py`). The first-pass files were not touched again.

## 3a. Method, in my own words

**Inputs.** For each set: the ladder of Appendix A; `predictions.csv` (one row per measured orbit: `orbit_id`, `group`, `in_scope`, `linearly_stable`, `P`, `P_abstains`, `P_infinite`, `second_measurement`, `mu`); `neighbours.jsonl` (one JSON record per neighbour run: `orbit`, `rho_index`, `rho`, `k`, `status`, and per horizon N the block `horizons[N]` with `alive`, `energy_err`, `megno`, `excursion`, and the block `linear[N]` with `excursion` and `span`).

**Label v2 of one record at horizon N (5.2).** Regular when all four hold, tested in this order: (1) `horizons[N].alive` is true; (2) `horizons[N].energy_err` is finite and at most 1e-9; (3) `horizons[N].megno` is finite and at most 3; (4) `horizons[N].excursion` <= 3 x `linear[N].excursion`. A record that fails 1, 2 or 3 is "not regular" and needs no linear excursion. A record that passes 1 to 3 and has no `linear[N].excursion`, a record with an unknown status, and a missing record (an index k from 0 to 31 absent at a rung) are "no usable result": the orbit is then a technical failure (7.7) and gets no share and no radius.

**Share (5.3).** Regular neighbours of the rung divided by 32, kept as a whole-number count; comparisons with 1/2 and 0.1 are made on exact fractions.

**rho_50 (5.4).** Share below 1/2 at the smallest rung: smallest rung / 3, code -1. Otherwise the lowest pair of consecutive rungs (a, b) with share >= 1/2 at a and < 1/2 at b: a (b / a)^t with t = (share(a) - 1/2) / (share(a) - share(b)), code 0. No such pair: largest rung x 3, code +1.

**Near pairs and "right" (section 2, 3.5, 7.2 a).** Over the scored in-scope orbits (in scope and not a technical failure): the pair (orbit, rung) is near when abs(log10(rung / rho_50)) <= 0.5 + 1e-12, a coded radius entering with its coded value. P is right for the pair when [rung <= P] equals [share >= 1/2] (an abstention would be wrong on every pair, an infinite P "yes" at every rung). **C0 (3.6):** cuts at smallest rung / 2, the geometric means of consecutive rungs, and 2 x largest rung; a cut c predicts "yes" when rung <= c; C0 is the cut with the most near pairs right, the smallest on a tie. diff_P_C0 = (right of P - right of C0) / near pairs.

**x (7.2 b).** log10(rho_50 / P) over the scored in-scope orbits with code 0 and a finite positive P. Median by `numpy.median`; half width = (84 % point - 16 % point) / 2 with `numpy.percentile` (linear interpolation). Ratio of D3: that half width divided by the half width of log10 rho_50 over the same orbits. Spread of the radii (U2): 84 % point minus 16 % point of log10 rho_50 over the scored in-scope orbits with code 0.

**Orbit-level outcome (7.2 c).** At the rung nearest the registered distance in log distance: measured yes = share >= 1/2; predicted yes = linearly stable and rung <= P; the negative controls are predicted "no". Sensitivity = predicted yes among the measured yes; specificity = predicted no among the measured no; balanced accuracy = their mean. Orbits: scored in-scope orbits and scored negative controls.

**Uninformative (7.6), bars (7.3), verdicts (7.10).** As the tables of the protocol say; the fractions 1/3, 10 % and 5 % are compared exactly. Orbit-level outcome uninformative when the set is, when fewer than 20 (15 in L, H, U) in-scope orbits fall in the smaller measured class, or when the reference distance is not a rung.

**Second measurement of U (7.8, 6.7).** For each orbit with `second_measurement` = 1 the rungs are those found in `neighbours_long.jsonl`; rho_50 is read on those rungs alone, from the labels of the long records at 2,000 and at 8,000 periods; an orbit is scored when both codes are 0; passed when at least 8 are scored and abs(median of log10(rho_50 at 8,000 / rho_50 at 2,000)) <= 0.1. **Horizon hypothesis of D (7.8).** For the 32 short-horizon orbits: rho_50 at 2,000 from `neighbours.jsonl` and at 8,000 from `neighbours_long.jsonl`, both on the whole ladder; scored when both codes are 0 and P is finite and positive; d_2000 and d_8000 are the distances of their median x from the in-scope median x at 2,000; "closer" when d_8000 < d_2000, "uninformative" below 20 scored orbits.
"""

TEXT_DIFF = """
## 8. Differences, and places where the text left a choice

**Differences between my first pass and the script: none** beyond rounding in the last digits (rho_50: 1.6e-15 relative at most; bar statistics: 7.8e-16 at most; every count equal; every "met" and every verdict equal). There is therefore no deviation in the sense of section 8.6 to report from this part, and no second pass was made.

**Places where I had to choose a reading.** Each is listed with what I chose, how I know the script's printed numbers correspond to the same choice, and whether the other reading would change anything on these data. None is a difference between the text and the script that changes a number.

1. *Which neighbours need a linear excursion (5.2 against 7.7).* Section 5.2 says "A record without a linear excursion raises an error; no default is given"; section 7.7 says a technical failure is a neighbour that "lacks the linear excursion that the label needs". In the records, a linear excursion exists at a horizon only where the neighbour passes conditions 1 to 3: every alive neighbour without one fails the energy or the MEGNO condition (table below, column 4 is 0 everywhere). I read 7.7: such a neighbour is "not regular" and its orbit is not a technical failure. The table's flag `complete` and all counts agree with that reading. Under the other reading (every surviving neighbour must carry a linear excursion) nearly every orbit would be a technical failure (column 5) and every set uninformative; the sentence of 5.2 would be clearer if it said "a record that passes conditions 1 to 3 without a linear excursion". This is a remark on wording, not a deviation.
2. *Which orbits count for the smallest class of the orbit-level outcome (7.6).* The text says "fewer than 20 in-scope orbits (15 in L, H and U) fall in either measured class". I counted in-scope orbits only, not the negative controls. The script's report of D says "15 in-scope orbits in the smaller outcome class, fewer than 20", the same reading. For set A, the only set where this decides a verdict, both readings give "informative" (65 and 63 in-scope orbits; with controls 65 and 143).
3. *Sensitivity and specificity (7.2 c)* are not defined in the text. I took the measured outcome as the truth. The script's value of A3 is equal to mine to the last digit, so it uses the same definition.
4. *The 2,000-period radius of the second measurement of U (7.8).* The text does not say whether it is read from the long records or from the main records on the same rungs. The labels are equal for all 2,880 neighbours, so the radii are equal; both were compared with the column `rho50_v2_final_on_long_rungs`.
5. *"Lowest downward crossing" (5.4).* One in-scope orbit of H and one of U have more than one downward crossing of 1/2; the lowest is taken, as the text says. All other share curves cross once or not at all.
6. *Thresholds.* No neighbour is close to a label threshold in a way that rounding could move (nearest MEGNO to 3: 6.4e-4; nearest energy error to 1e-9: 0.7 % relative; nearest excursion to 3 times the linear one: 0.25 % relative). No near pair depends on the slack 1e-12 (nearest case 0.4997 decades, as the protocol says). C0 has a single best cut in every set. Shares of exactly 1/2 occur on 37 (orbit, rung) pairs; the text says "at least 1/2" counts as regular at that rung and the script's radii agree.

**Observations that are not differences.**

- D: the orbit-level outcome at 0.1 is uninformative by the class rule (15 in-scope orbits measured "no"); D has no orbit-level bar, so no verdict depends on it.
- U: with the set informative, the two bar statistics would read "level only" (U1 met, U2 not met). This is not a verdict; the set is uninformative by the top-rung condition alone, and the five other conditions of 7.6 do not hold for U.
- The script's report counts "neighbours with a technical label" (unreliable energy, step limit, failed) among the in-scope neighbours: 2, 3, 0, 0, 1 and 49 for A, D, C2, L, H, U. My recount gives the same six numbers; all are neighbours that reached the horizon with an energy error above 1e-9, and they count as "not regular". They are not technical failures of section 7.7, of which there are none.
"""

TEXT_TAIL = """
## 9. Files

- Code: `experiments/119_round3_recompute/b2_radii_bars/recompute_b2.py` (first pass), `compare_b2.py`, `supplement_b2.py`, `write_report_b2.py`.
- `results/110_round3_test/recompute/b2_radii_bars/first_pass/`: `rungs_<set>.csv` (one line per orbit and rung: neighbours planned, records found, regular by my label, without a usable result, share), `radii_<set>.csv` (one line per orbit: group, in scope, technical, rho_50, code, near pairs, near pairs right of P, x), `stats_<set>.json` (counts, checksums of the inputs, every statistic, the conditions of 7.6, bars, verdicts), and for D and U `long_rungs_<set>.csv`, `long_radii_<set>.csv`.
- `first_pass_SHA256SUMS.txt`, `first_pass_console.txt`.
- `comparison/compare_<set>.json`, `comparison/comparison.md`, `comparison/console.txt`.
- `supplement/supplement.json`, `supplement/console.txt`.

## 10. Commands to run it again

From the campaign folder. The first-pass program refuses to write into a folder that already holds its files, so give a new output folder (or compare the new files with `first_pass_SHA256SUMS.txt`).

```
export PYTHONDONTWRITEBYTECODE=1; unset RFI_UNSEAL_LOCKBOX
PY=.env/bin/python; C=experiments/119_round3_recompute/b2_radii_bars; R=results/110_round3_test/recompute/b2_radii_bars
$PY -B $C/recompute_b2.py --root "$PWD" --out /some/new/folder/first_pass      # about 4 seconds, one process
( cd /some/new/folder/first_pass && shasum -a 256 -c "$OLDPWD/$R/first_pass_SHA256SUMS.txt" )   # the last line (the code file) is relative to the campaign folder
$PY -B $C/compare_b2.py    --root "$PWD" --out "$PWD/$R"     # rewrites comparison/
$PY -B $C/supplement_b2.py --root "$PWD" --out "$PWD/$R"     # rewrites supplement/
$PY -B $C/write_report_b2.py --out "$PWD/$R"                 # rewrites this report
```

Nothing in these programs integrates an orbit, imports a module of the campaign, opens a file under `data/`, or writes outside the output folder given.
"""

if __name__ == "__main__":
    main()
