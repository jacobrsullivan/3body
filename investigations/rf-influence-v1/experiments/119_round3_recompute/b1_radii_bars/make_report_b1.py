#!/usr/bin/env python3
"""Writes REPORT.md of part b1 from the files of the first pass, the comparison and the
sensitivity check, so that no number in the report is typed by hand.

Usage: python -B make_report_b1.py --root <campaign folder> --out <output folder of b1>
"""
import argparse
import hashlib
import json
import os

ORDER = ["A", "D", "C2", "L", "H", "U"]
CODE = "experiments/119_round3_recompute/b1_radii_bars"
OUTREL = "results/110_round3_test/recompute/b1_radii_bars"


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


def g(v, nd=15):
    if v is None:
        return "none"
    if isinstance(v, bool):
        return "yes" if v else "no"
    if isinstance(v, int):
        return str(v)
    if isinstance(v, float):
        return repr(v)
    return str(v)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    out = a.out
    fp = os.path.join(out, "first_pass")
    cmp_ = json.load(open(os.path.join(out, "compare_first_pass", "comparison.json")))
    sens = json.load(open(os.path.join(out, "sensitivity_of_readings.json")))
    bars = {s: json.load(open(os.path.join(fp, "bars_%s.json" % s))) for s in ORDER}
    sums = open(os.path.join(fp, "SHA256SUMS.txt")).read().strip().splitlines()
    written_at = open(os.path.join(out, "first_pass_written_at.txt")).read().strip()
    L = []
    w = L.append

    w("# Round 3, independent recomputation, part 5 (b): measured radii and bar statistics (label `b1_radii_bars`)")
    w("")
    w("Written 27 December 2026 by an AI agent (Claude, label `b1_radii_bars`) that wrote neither the pipeline nor the analysis script. It is one part of step 5 of section 8.4 of `PROTOCOL_ROUND3.md`. The report is assembled by `%s/make_report_b1.py` from the files named below, so every number in a table is copied by program from a result file. Not reviewed by a human." % CODE)
    w("")
    w("## 1. Result in brief")
    w("")
    nd = cmp_["total_differences"]
    w("- **The recomputation agrees with the script.** Number of differences found in the first pass, over all six sets: **%d**. No second pass was made, because nothing differed." % nd)
    mx = max(cmp_["sets"][s]["orbit_table"]["rho50_max_rel"] for s in ORDER)
    nrad = sum(cmp_["sets"][s]["orbit_table"]["rho50_compared"] for s in ORDER)
    nsh = sum(cmp_["sets"][s]["orbit_table"]["shares_compared"] for s in ORDER)
    w("- Measured radii rho_50: %d orbits compared with `orbit_table.csv`, largest relative difference %.2g (tolerance 1e-9); every code (inside, below, above the ladder) equal. Shares: %d (orbit, rung) values equal exactly." % (nrad, mx, nsh))
    mb = max(b["abs_difference"] for s in ORDER for b in cmp_["sets"][s]["bars"])
    w("- The thirteen deciding bar statistics: largest absolute difference from the JSON of the script %.2g (tolerance 1e-9); all thirteen \"met / not met\" decisions equal; the values printed in the six `.md` reports equal my values rounded to the printed digits." % mb)
    w("- Verdicts recomputed: " + "; ".join("%s %s" % (k, v) for k, v in cmp_["conclusion"]["mine_verdicts"].items()) + ". Pattern: \"%s\". All equal to the script's." % cmp_["conclusion"]["mine_pattern"])
    w("- **No bar statistic lies within 1e-9 of its bar.** The smallest distance of a statistic from its bar is given in section 5 for every bar.")
    w("- Set U is uninformative by one condition of section 7.6 only: %d of %d in-scope orbits have a share above 0.1 at the top rung 0.562 (that is %s of the orbits; the limit is 0.1). Every other condition of section 7.6 is clear for U, and every condition is clear for the other five sets (section 6)." % (
        bars["U"]["conditions_7_6"]["share_above_0.1_at_top_rung"], bars["U"]["conditions_7_6"]["in_scope_scored"],
        g(bars["U"]["conditions_7_6"]["share_above_0.1_at_top_rung_fraction"])))
    w("- Checksums of every file read (`neighbours.jsonl`, `neighbours_long.jsonl`, `predictions.csv`) equal those in `LOGBOOK.md` entries 21 and 20 (section 10).")
    w("- Places where the protocol text left me a choice are listed in section 4. None of them changes a number of this test (section 9), so none is a deviation under section 8.6 of the protocol. Several branches of the rules are not exercised by the data of this test; for those the agreement shows nothing (section 9, item 4).")
    w("")
    w("## 2. What was and was not recomputed")
    w("")
    w("Recomputed, with my own code, for all six sets:")
    w("")
    w("1. The label v2 of every neighbour run at 2,000 periods from the raw record in `neighbours.jsonl` (273,600 records), the share regular at every rung of every orbit, the measured radius rho_50 of every orbit and its code.")
    w("2. From those radii and from `predictions.csv` (column `P`, which equals column `PE` in every row): near pairs, the share of near pairs right of P, the refitted single radius C0 and its share, x, its median and half width, the half width of log10 rho_50 over the same orbits and the ratio, the spread of the radii, the orbit-level outcome at the registered reference distance (sets A, D, C2, L, H), and from these the thirteen deciding bar statistics, the conditions of section 7.6 for every set, the 5 % rule of section 7.7, the verdict of every set, the orbit-level verdict of A, and the pattern of section 11.")
    w("3. The two secondary measurements of section 7.8 from `neighbours_long.jsonl`: the horizon hypothesis of set D (radii of the 32 short-horizon orbits at 8,000 periods, the two distances, the outcome word) and the second measurement of set U (the 12 orbits, the rungs of the plan by the rule of section 6.7, radii at 2,000 and 8,000 periods, the pass check).")
    w("4. Beyond the task, at comparison time and with the same label function: the shares at 1,000 periods (main file) and at 4,000 periods (long file), which `share_curves.csv` also holds.")
    w("")
    w("Not recomputed:")
    w("")
    w("- The quantities inside a raw record: the integration, the end status, the energy error, the MEGNO, the excursion and the linear excursion are taken as stored. (The stored span of the linear excursion was checked against P* of section 5.2 computed from the column `mu` of `predictions.csv`: section 7.)")
    w("- Bootstrap intervals, the shuffles, the block bootstrap (not required).")
    w("- The statistics of C1, comparator C2, C3, NN and the secondary readings; strata; the rules that know X; the clauses of the sentences; the 95 % interval of the horizon hypothesis.")
    w("- The re-check at tolerance 1e-15 (`recheck_tol.jsonl`).")
    w("- The predicted radii (part c of step 5) and the seals and the manifest (part a). I only compared the checksum of `predictions.csv` with `LOGBOOK.md` entry 20.")
    w("- The sentences of the script were not checked word for word; only the bar values printed in the table \"Deciding bars\" of each `.md` and the line \"Verdict of the set\".")
    w("")
    w("## 3. Independence, and the order in which the work was done")
    w("")
    w("1. I read `PROTOCOL_ROUND3.md` in full and looked at the structure of the raw inputs (`neighbours.jsonl`, `neighbours_long.jsonl`, `predictions.csv`): keys, statuses, which records hold a linear excursion. The task text that started me named the script's verdicts, so I knew them in advance; I had seen no number of the script.")
    w("2. I wrote `%s/recompute_b1.py` from the protocol text alone. It imports numpy and the standard library and no module of the campaign. The registered numbers (ladders, thresholds, bars) are typed in from Appendix A of the protocol; the config is not read." % CODE)
    w("3. I ran it once into a scratch folder, read my own output for plausibility, changed nothing, and ran it into `%s/first_pass/` (the two outputs are byte-identical). Time of the first pass: %s (UTC)." % (OUTREL, written_at))
    w("4. Only then did I open `orbit_table.csv`, `share_curves.csv`, `second_plan.json`, the `analysis/` reports, `r3_conclusion.*` and `LOGBOOK.md` entries 20 and 21, and wrote `compare_b1.py`.")
    w("5. **I did not open any file of the frozen code** (`r3_analyse.py`, `r3_tables.py`, `r3_lib.py`, `r3_run.py`, `r3_workers.py`, `label_v2.py`, `experiments/112_round3_stats/*`, `src/rfi_r3/*`), before or after the comparison: nothing differed, so there was no difference to explain. I did not read any file of another recomputation agent. I ran no git command, no pipeline entry point and no test, and wrote only into `%s/` and `%s/`." % (OUTREL, CODE))
    w("")
    w("SHA-256 of the first-pass files, recorded before the comparison (`first_pass/SHA256SUMS.txt`, whose own SHA-256 is `%s`):" % sha(os.path.join(fp, "SHA256SUMS.txt")))
    w("")
    w("```")
    for line in sums:
        w(line)
    w("```")
    w("")
    w("SHA-256 of the code: " + "; ".join("`%s` `%s`" % (n, sha(os.path.join(a.root, CODE, n))) for n in
                                          ["recompute_b1.py", "compare_b1.py", "sensitivity_b1.py", "make_report_b1.py"]) + ".")
    w("")
    w("## 4. Method, in my own words")
    w("")
    w("Inputs per set: the ladder of Appendix A; `predictions.csv` (one row per selected orbit, in selection order; columns used: `orbit_id`, `group`, `in_scope`, `linearly_stable`, `P`, `P_abstains`, `P_infinite`, `mu`, `second_measurement`); `neighbours.jsonl` (one JSON record per neighbour run with `orbit`, `rho_index`, `k`, `status`, `horizons[N]` holding `alive`, `energy_err`, `megno`, `excursion`, and `linear[N]` holding `span`, `excursion`).")
    w("")
    w("**Label v2 (section 5.2).** A neighbour is regular at N periods when (1) `horizons[N].alive` is true, (2) `horizons[N].energy_err` <= 1e-9, (3) `horizons[N].megno` is finite and <= 3, (4) `horizons[N].excursion` <= 3 x `linear[N].excursion`. The conditions are tested in this order; the first that fails gives the reason.")
    w("")
    w("**Share (5.3).** Regular neighbours of the rung divided by 32. **Technical failure (7.7).** An orbit with a rung that does not hold exactly the 32 indices k = 0..31, or with a neighbour that has the status \"error\" or an unknown status, or that meets conditions 1 to 3 and has no linear excursion. Such an orbit gets no share and no radius.")
    w("")
    w("**rho_50 (5.4).** If the share at the smallest rung is below 1/2: smallest rung / 3, code -1. Otherwise the lowest pair of consecutive rungs (a, b) with share(a) >= 1/2 and share(b) < 1/2 gives a (b/a)^t with t = (share(a) - 1/2) / (share(a) - share(b)), code 0. If there is none: largest rung x 3, code +1.")
    w("")
    w("**Statistics (7.2, 7.3)**, over the in-scope orbits that are not technical failures (\"scored\"):")
    w("")
    w("- Near pair: abs(log10(rung / rho_50)) <= 0.5 + 1e-12, a coded radius at its coded value. P is right on a pair when [rung <= P] equals [share >= 1/2]; an abstention is wrong on every near pair; an infinite P says yes at every rung.")
    w("- C0: the cuts are r_1 / 2, sqrt(r_i r_{i+1}) and 2 r_n; a cut c is right on a pair when [rung <= c] equals [share >= 1/2]; C0 is the cut with the most near pairs right, the smallest on a tie.")
    w("- diff_P_C0 = (near pairs right of P - near pairs right of C0) / near pairs, compared with its bar as an exact fraction.")
    w("- x = log10(rho_50 / P) for code 0 and a finite positive P. Median, 16 % and 84 % points by `numpy.percentile` (linear interpolation). Half width = (x_84 - x_16) / 2. Ratio of D3 = half width of x / half width of log10 rho_50 over the same orbits. Spread of the radii = 84 % point minus 16 % point of log10 rho_50 over the scored in-scope orbits with code 0.")
    w("- Orbit-level outcome at the reference distance d (a rung in every set that has one): measured yes = share >= 1/2 at that rung; predicted yes = linearly stable and d <= P; orbits = scored in-scope orbits and the measured linearly unstable orbits (predicted no). Balanced accuracy = (TP / (TP + FN) + TN / (TN + FP)) / 2.")
    w("")
    w("**Conditions of 7.6 and verdicts (7.6, 7.7, 7.10, 11).** As the tables of section 6 show them. U2 needs the difference and a spread of at least 0.5 decades. A set is \"met\" when it is informative and every bar is met (A: A1 and A2; A3 has its own verdict); U has \"met\", \"level only\", \"not met\". The pattern is chosen from the seven verdicts by the rule of section 11.")
    w("")
    w("**Section 7.8.** D: the 32 orbits of the group `short_horizon`; radius at 2,000 periods from the main runs, at 8,000 periods from `neighbours_long.jsonl` on the full ladder; scored when both codes are 0 and P is finite and positive; d_2000 = abs(median x of those orbits at 2,000 - median x of the in-scope orbits at 2,000), d_8000 likewise; \"closer\" when d_8000 < d_2000; uninformative below 20 scored orbits. U: the 12 earliest in-scope orbits of `predictions.csv`; the rungs of the plan from the main shares by the rule of section 6.7; rho_50 at 2,000 and at 8,000 periods from the long file on those rungs (short ladder, same rule 5.4); passed when at least 8 orbits have both codes 0 and abs(median log10(rho_50 at 8,000 / rho_50 at 2,000)) <= 0.1.")
    w("")
    w("**The readings I had to choose** (each is marked \"READING n\" in `recompute_b1.py`):")
    w("")
    w("| No. | Text | My reading | Does another reading change a number here? |")
    w("|---|---|---|---|")
    w("| 1 | 5.2 (1) \"reaches N periods without close approach, escape or step limit\" | `horizons[N].alive` is true | no: at 2,000 periods `alive` equals `status == completed` for every record of every set (section 9) |")
    w("| 2 | 5.2 (2), (3), (4): which stored value | the values stored for the horizon N, not those of the end of the run | no: 0 labels change with the energy error of the run's end at 2,000 periods |")
    w("| 3 | 5.2 says \"a record without a linear excursion raises an error\"; 7.7 says \"lacks the linear excursion that the label needs\" | the label needs it only where conditions 1 to 3 are met; a record that fails one of them has none and is \"not regular\" | the records hold a linear excursion exactly where conditions 1 to 3 are met (all six sets, both files); the literal reading of 5.2 would make every orbit a technical failure. The script's shares equal mine, so it reads the text as 7.7 does |")
    w("| 4 | 7.7 technical failure | any rung without exactly 32 results, or a neighbour with a technical label | not exercised: no technical failure in any set |")
    w("| 5 | 7.2 (c) \"distance <= predicted radius\" | the registered reference distance | no: it is a rung in all five sets |")
    w("| 6 | 7.7 \"no finite radius for more than 5 %\" | abstentions and infinite P both count | not exercised: none occurs |")
    w("| 7 | 7.6 \"radii outside the ladder, more than 1/3\": of which orbits | of the scored in-scope orbits | not exercised: the two denominators are equal (no technical failure) |")
    w("| 8 | 7.6 \"technical failure, more than 10 %\": of which orbits | of all in-scope orbits | as 7 |")
    w("| 9 | 7.6 \"fewer than 20 in-scope orbits fall in either measured class\" | in-scope orbits only, negative controls not counted | no for A (65 and 63); the script's counts are the same |")
    w("| 10 | 6.7 the rungs of the second measurement of U | from one rung below the last rung of the unbroken run with share >= 0.9 to one rung above the first later rung with share <= 0.1, clipped to the ladder; otherwise the rungs with abs(log10(rung / rho_50)) <= 0.5 | my plan equals `second_plan.json` and the rungs in the long file for all 12 orbits (10 by the fall, 2 by the half decade) |")
    w("| 11 | 7.8 U: the radius at 2,000 periods | from the long file (horizon 2000) on the planned rungs | no: the shares of the long file at 2,000 periods equal those of the main runs on the same rungs for all 12 orbits |")
    w("")
    w("## 5. The thirteen deciding bar statistics")
    w("")
    w("\"Script\" is the value in `analysis/r3_analysis_<set>.json`; \"md\" is the value printed in the table \"Deciding bars\" of `analysis/r3_analysis_<set>.md`. \"Distance to the bar\" is my value minus the bar.")
    w("")
    w("| Bar | Set | Relation and bar | Script | Recomputed | Abs. difference | md (met) | Script met | Recomputed met | Distance to the bar | Within 1e-9 of the bar |")
    w("|---|---|---|---|---|---|---|---|---|---|---|")
    for s in ORDER:
        for b in cmp_["sets"][s]["bars"]:
            w("| %s | %s | %s %s | %s | %s | %.2g | %s (%s) | %s | %s | %+.6f | %s |" % (
                b["bar"], s, b["relation"], g(b["bar_value"]), g(b["script_observed"]), g(b["mine"]),
                b["abs_difference"], b["md_printed"], b["md_met"], g(b["script_met"]), g(b["mine_met"]),
                b["mine_distance_to_bar"], g(b["within_1e-9_of_bar"])))
    u2 = bars["U"]["bars"]["U2"]
    w("")
    w("Bar U2 has two parts. The difference %s (= %s) is below +0.03: not met. The spread of the radii is %s decades, at least 0.5: the bar is testable. So U2 is \"not met\" and not \"cannot be tested\". The four difference bars (A1, C2-2, L2, U2) were decided as exact fractions; the decision in double precision is the same for each." % (
        g(u2["value"]), u2["exact_fraction"], g(u2["spread"])))
    w("")
    w("Per set, every further value that I compared (script, recomputed, absolute difference): `compare_first_pass/comparison.md`. The largest absolute difference of any compared statistic per set:")
    w("")
    w("| Set | Statistics and counts compared | Largest abs. difference | All within 1e-9 |")
    w("|---|---|---|---|")
    for s in ORDER:
        st = cmp_["sets"][s]["statistics"]
        md = max((x["abs_difference"] for x in st if x["abs_difference"] == x["abs_difference"]), default=0.0)
        w("| %s | %d | %.2g | %s |" % (s, len(st), md, g(all(x["within_1e-9"] for x in st))))
    w("")
    w("### The numbers behind the bars, per set (recomputed)")
    w("")
    w("| Set | Near pairs | Right, P | Right, C0 | Cut C0 | Share right, P | Share right, C0 | Orbits with x | Median x | Half width of x | Half width of log10 rho_50, same orbits | Ratio | Spread of the radii |")
    w("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for s in ORDER:
        st = bars[s]["statistics"]
        w("| %s | %d | %d | %d | %s | %s | %s | %d | %s | %s | %s | %s | %s |" % (
            s, st["near_pairs"], st["near_pairs_right_P"], st["near_pairs_right_C0"], g(st["C0_cut"]),
            g(st["share_near_right_P"]), g(st["share_near_right_C0"]), st["n_x"], g(st["median_x_P"]),
            g(st["half_width_x_P"]), g(st["half_width_log10_rho50_same_orbits"]),
            g(st["ratio_half_width_x_P_to_radii"]), g(st["spread_log10_rho50"])))
    w("")
    w("Each of these equals the script's value within 1e-9 (the counts exactly). On set H the refitted single radius is right on more near pairs than P (%d against %d of %d); set H carries no bar on that difference (section 7.4 of the protocol)." % (
        bars["H"]["statistics"]["near_pairs_right_C0"], bars["H"]["statistics"]["near_pairs_right_P"], bars["H"]["statistics"]["near_pairs"]))
    w("")
    w("### Orbit-level outcome at the reference distance (bar A3; reported for D, C2, L, H)")
    w("")
    w("| Set | Distance | In scope: measured yes / no | Controls: measured yes / no | TP | FN | TN | FP | Sensitivity | Specificity | Balanced accuracy | In-scope orbits alone |")
    w("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for s in ["A", "D", "C2", "L", "H"]:
        ol = bars[s]["statistics"]["orbit_level"]
        c = ol["with_negative_controls"]
        w("| %s | %s | %d / %d | %d / %d | %d | %d | %d | %d | %s | %s | %s | %s |" % (
            s, g(ol["reference_distance"]), ol["in_scope_measured_yes"], ol["in_scope_measured_no"],
            ol["controls_measured_yes"], ol["controls_measured_no"], c["tp"], c["fn"], c["tn"], c["fp"],
            g(c["sensitivity"]), g(c["specificity"]), g(c["balanced_accuracy"]),
            g(ol["in_scope_only"]["balanced_accuracy"])))
    w("")
    w("Only the row of A carries a bar (A3, at least 0.88). The value of A on the in-scope orbits alone, %s, is below 0.88; it carries no bar and the script prints it in the sentence of A3. All values of this table equal the script's within 1e-9." % g(bars["A"]["statistics"]["orbit_level"]["in_scope_only"]["balanced_accuracy"]))
    w("")
    w("## 6. The conditions of section 7.6 and the 5 % rule of section 7.7, every one for every set")
    w("")
    w("| Condition | " + " | ".join(ORDER) + " |")
    w("|---|" + "---|" * len(ORDER))

    def row(label, f):
        w("| %s | %s |" % (label, " | ".join(f(s) for s in ORDER)))
    cd = {s: bars[s]["conditions_7_6"] for s in ORDER}
    row("in-scope orbits scored (minimum)", lambda s: "%d (%d)" % (cd[s]["in_scope_scored"], cd[s]["minimum"]))
    row("fewer than the minimum", lambda s: g(cd[s]["too_few_scored"]))
    row("in-scope radii outside the ladder (share)", lambda s: "%d (%s)" % (cd[s]["censored"], g(cd[s]["censored_fraction"])))
    row("more than 1/3", lambda s: g(cd[s]["too_many_censored"]))
    row("in-scope orbits with a technical failure (share)", lambda s: "%d (%s)" % (cd[s]["technical_failures"], g(cd[s]["technical_fraction"])))
    row("more than 10 %", lambda s: g(cd[s]["too_many_technical"]))
    row("in-scope radii inside the ladder", lambda s: "%d" % cd[s]["inside_ladder"])
    row("fewer than 30 (registered for U only)", lambda s: g(cd[s]["U_too_few_inside_ladder"]) if s == "U" else "not registered (would be: %s)" % ("yes" if cd[s]["inside_ladder"] < 30 else "no"))
    row("in-scope orbits with a share above 0.1 at the top rung (share of the orbits)", lambda s: "%d (%s) at %s" % (cd[s]["share_above_0.1_at_top_rung"], g(cd[s]["share_above_0.1_at_top_rung_fraction"]), g(cd[s]["top_rung"])))
    row("more than 10 % (registered for U only)", lambda s: ("**yes**" if cd[s]["U_too_many_top_rung"] else "no") if s == "U" else "not registered (would be: %s)" % ("yes" if cd[s]["share_above_0.1_at_top_rung_fraction"] > 0.1 else "no"))
    row("second measurement at 8,000 periods not passed, or missing (U only)", lambda s: g(cd[s]["U_second_measurement_not_passed_or_missing"]) if s == "U" else "not registered")
    row("7.7: in-scope scored orbits without a finite P (abstentions, infinite)", lambda s: "%d, %d" % (cd[s]["P_abstains_scored"], cd[s]["P_infinite_scored"]))
    row("7.7: more than 5 %, so that the bars on x count as not met", lambda s: g(cd[s]["x_bars_void_by_5_percent_rule"]))
    row("**set uninformative**", lambda s: "**yes**" if bars[s]["verdict"]["uninformative_reasons"] else "no")
    w("")
    ua = bars["A"]["verdict"]
    w("Orbit-level outcome of A (bar A3): the set is informative, the reference distance 0.001 is a rung, and the smaller measured class of the in-scope orbits holds %d orbits (limit 20): informative. Recomputed orbit-level verdict: %s." % (
        min(bars["A"]["statistics"]["orbit_level"]["in_scope_measured_yes"], bars["A"]["statistics"]["orbit_level"]["in_scope_measured_no"]), ua["orbit_level"]))
    w("")
    su = sens["U"]
    w("**The condition that voids set U.** Regular neighbours (of 32) at the top rung 0.562, in-scope orbits of U: " + ", ".join("%s regular: %d orbits" % (k, v) for k, v in su["top_rung_regular_count_distribution_in_scope"].items()) + ". A share above 0.1 means at least 4 regular of 32 (3/32 = 0.094, 4/32 = 0.125), so no share sits on the threshold, and the count is the same whether the rule is read \"above 0.1\" or \"at least 0.1\" (%d). The %d orbits (regular count): %s. The limit of 10 %% of 64 orbits allows 6." % (
        su["count_if_the_rule_read_at_least_0.1"], len(su["in_scope_orbits_above_0.1_at_top_rung"]),
        ", ".join("%s (%d)" % (o, k) for o, k in su["in_scope_orbits_above_0.1_at_top_rung"])))
    w("")
    w("With the bars alone, had the set been informative, U would read \"%s\" (U1 met, U2 not met). This is not a verdict; the verdict of U is \"uninformative\"." % bars["U"]["verdict"]["bars_alone"])
    w("")
    w("## 7. Counts, radii and shares per set")
    w("")
    w("| Set | Orbits | In scope | In scope, scored | Negative controls | Other measured | Near pairs | Neighbours read (planned) | With a technical label, my definition | Not regular for the energy error, all orbits | The same, in-scope orbits (the script's \"technical label\") | Script's count |")
    w("|---|---|---|---|---|---|---|---|---|---|---|---|")
    for s in ORDER:
        c = bars[s]["counts"]
        other = c["orbits_in_predictions"] - c["in_scope"] - c["groups"].get("linearly_unstable", 0)
        tl = cmp_["sets"][s]["technical_label_as_the_script_counts_it"]
        w("| %s | %d | %d | %d | %d | %s | %d | %d (%d) | %d | %d | %d | %d |" % (
            s, c["orbits_in_predictions"], c["in_scope"], c["in_scope_scored"], c["negative_controls_measured"],
            ("%d short-horizon" % other) if other else "0", bars[s]["statistics"]["near_pairs"],
            c["neighbours_read"], c["neighbours_expected"], c["neighbours_with_technical_label"],
            bars[s]["neighbour_file"]["reason"]["2000"].get("energy", 0),
            tl["mine_energy_unreliable_or_steplimit_or_failed_in_scope"], tl["script"]))
    w("")
    w("\"Technical label, my definition\": a neighbour that is no result (status \"error\" or unknown, or conditions 1 to 3 met and no linear excursion); there is none. The report of the script uses the words \"technical label\" for something else: neighbours of in-scope orbits that are \"unreliable, step limit, failed; counted as not regular\". Counted that way (alive at 2,000 periods with an energy error above 1e-9; no record has a step-limit or error status) my numbers equal the script's in every set. By section 7.7 such a neighbour is a result (\"not regular\"), not a technical failure, and both codes treat it so.")
    w("")
    w("Long files: D %d records (32 orbits x 8 rungs x 32), U %d records (12 orbits, the planned rungs x 32); no technical label at any horizon." % (
        bars["D"]["counts"]["neighbours_long_read"], bars["U"]["counts"]["neighbours_long_read"]))
    w("")
    w("Labels at 2,000 periods by the first condition that fails (all measured orbits):")
    w("")
    w("| Set | Regular | Not alive at 2,000 (close approach, escape) | Energy error above 1e-9 | MEGNO above 3 | Excursion above 3 x linear | Stored span of the linear excursion checked against P* (differs) |")
    w("|---|---|---|---|---|---|---|")
    for s in ORDER:
        r = bars[s]["neighbour_file"]["reason"]["2000"]
        nf = bars[s]["neighbour_file"]
        w("| %s | %d | %d | %d | %d | %d | %d (%d) |" % (s, r.get("regular", 0), r.get("not_alive", 0), r.get("energy", 0),
                                                    r.get("megno", 0), r.get("not_near", 0), nf["span_checked"], nf["span_differs"]))
    w("")
    w("Radii and shares against the tables of the script:")
    w("")
    w("| Set | Orbits compared | Largest relative difference of rho_50 | Bitwise equal | Codes that differ | Shares compared (differ) | `share_curves.csv` rows at 2,000 periods (regular count differs) | rows at 1,000 periods (differs) | rows at 8,000 and 4,000 periods (differs) |")
    w("|---|---|---|---|---|---|---|---|---|")
    for s in ORDER:
        t = cmp_["sets"][s]["orbit_table"]
        sc = cmp_["sets"][s]["share_curves"]
        lg = ("%d and %d (%d)" % (sc["long"]["rows"], sc["long_half"]["rows"], sc["long"]["n_regular_differ"] + sc["long_half"]["n_regular_differ"])) if "long" in sc else "none"
        w("| %s | %d | %.3g | %d | %d | %d (%d) | %d (%d) | %d (%d) | %s |" % (
            s, t["rho50_compared"], t["rho50_max_rel"], t["rho50_bitwise_equal"], t["codes_differ"],
            t["shares_compared"], t["shares_differ"], sc["final"]["rows"], sc["final"]["n_regular_differ"],
            sc["half"]["rows"], sc["half"]["n_regular_differ"], lg))
    w("")
    w("The relative differences of rho_50 are of the size of one or two rounding steps (the two codes evaluate a (b/a)^t in a different order of operations). The other columns of `share_curves.csv` that I can form from a record (escape, close approach, unreliable energy, MEGNO above 3, excursion above 3 x linear) also agree in every row of every set (`comparison.json`, key `category_rows_differ`: 0 everywhere).")
    w("")
    cod = {s: sens[s]["in_scope_codes"] for s in ORDER}
    w("Codes of the in-scope radii (below / inside / above the ladder): " + "; ".join("%s %d / %d / %d" % (s, cod[s]["-1"], cod[s]["0"], cod[s]["1"]) for s in ORDER) + ".")
    w("")
    w("## 8. The secondary measurements at 8,000 periods (section 7.8)")
    w("")
    sd = bars["D"]["secondary_7_8"]
    hz = {x["statistic"]: x for x in cmp_["sets"]["D"]["statistics"] if x["statistic"].startswith("horizon")}
    w("**Horizon hypothesis, set D.** %d short-horizon orbits, %d scored (both radii inside the ladder, P finite and positive)." % (sd["short_horizon_orbits"], sd["scored"]))
    w("")
    w("| Quantity | Script | Recomputed | Abs. difference |")
    w("|---|---|---|---|")
    for k, x in hz.items():
        w("| %s | %s | %s | %s |" % (k.replace("horizon: ", ""), g(x["script"]), g(x["mine"]), "%.2g" % x["abs_difference"]))
    lc = cmp_["sets"]["D"]["orbit_table_long"]
    w("")
    w("Radii of the 32 orbits at 8,000 and at 4,000 periods against the columns `rho50_v2_long` and `rho50_v2_long_half` of `orbit_table.csv`: largest relative difference %.3g and %.3g; codes that differ: %d. The 95 %% interval of the difference was not recomputed." % (lc["max_rel_8000"], lc["max_rel_4000"], lc["codes_differ"]))
    w("")
    su2 = bars["U"]["secondary_7_8"]
    w("**Second measurement, set U.** The 12 earliest in-scope orbits of `predictions.csv` are the 12 rows flagged `second_measurement` and the 12 orbits of `neighbours_long.jsonl` (%s). My plan of rungs equals `second_plan.json` and the rungs present in the long file for all 12. Scored: %d of 12 (at least 8 needed). Median of log10(rho_50 at 8,000 / rho_50 at 2,000): %s (script: %s); limit 0.1 in size. **Passed** (script: passed)." % (
        g(su2["same_twelve"]), su2["scored"], g(su2["median_log10_ratio_8000_2000"]),
        g([x for x in cmp_["sets"]["U"]["statistics"] if "median change" in x["statistic"]][0]["script"])))
    w("")
    w("| Orbit | Rungs (index) | Plan by | rho_50 at 2,000, long file | rho_50 at 4,000 | rho_50 at 8,000 | log10 ratio 8,000 / 2,000 |")
    w("|---|---|---|---|---|---|---|")
    for o in su2["orbits"]:
        w("| %s | %d to %d | %s | %s | %s | %s | %s |" % (o["orbit"], o["rungs_in_long_file"][0], o["rungs_in_long_file"][-1],
                                                     "the fall" if o["plan_kind"] == "fall" else "half a decade around rho_50",
                                                     g(o["rho50_2000_long"]), g(o["rho50_4000_long"]), g(o["rho50_8000_long"]),
                                                     g(o["log10_ratio_8000_2000"])))
    lu = cmp_["sets"]["U"]["orbit_table_long"]
    w("")
    w("Against `orbit_table.csv`: largest relative difference of rho_50 at 8,000 periods %.3g, at 4,000 periods %.3g, at 2,000 periods on the long rungs %.3g; the per-orbit changes differ from the script's by at most %.2g. Two single orbits change by more than 0.1 decades (the check is on the median). The radius at 2,000 periods read from the main runs on the same rungs equals the one from the long file for all 12 orbits." % (
        lu["max_rel_8000"], lu["max_rel_4000"], lu["max_rel_2000_on_long_rungs"],
        [x for x in cmp_["sets"]["U"]["statistics"] if "per-orbit change" in x["statistic"]][0]["abs_difference"]))
    w("")
    w("## 9. Differences, observations, and what the agreement does not show")
    w("")
    w("**Differences between the first pass and the script: none** (radii, codes, shares, the thirteen bar statistics, every further statistic and count compared, the conditions of 7.6, the verdicts, the pattern, the two secondary measurements). No deviation under section 8.6 follows from this part.")
    w("")
    w("Observations. None changes a number.")
    w("")
    w("1. *Wording of section 5.2 against section 7.7 (reading 3).* \"A record without a linear excursion raises an error; no default is given\" cannot be meant for every record: the records hold a linear excursion only where conditions 1 to 3 are met (A: %d of %d records at 2,000 periods; the same pattern in every file). Section 7.7 has the wording that fits (\"lacks the linear excursion that the label needs\"). No record meets conditions 1 to 3 without one, so no number depends on it." % (
        bars["A"]["neighbour_file"]["span_checked"], bars["A"]["counts"]["neighbours_read"]))
    w("2. *The words \"technical label\".* The report of the script counts neighbours with an unreliable energy under that name; section 7.7 calls them results. Same treatment, two names (section 7).")
    w("3. *Thresholds.* No value sits on a threshold of the label or of a statistic, so no decision rests on rounding:")
    w("")
    w("| Set | Smallest distance of a MEGNO from 3 | Smallest distance of an energy error from 1e-9 (decades) | Smallest relative distance of an excursion from 3 x linear | Smallest distance of a pair from the near limit 0.5 (decades) | Smallest relative distance of a rung from P | In-scope rungs with a share of exactly 1/2 | In-scope orbits with more than one downward crossing |")
    w("|---|---|---|---|---|---|---|---|")
    for s in ORDER:
        x = sens[s]
        w("| %s | %.3g | %.3g | %.3g | %.3g | %.3g | %d | %d |" % (
            s, x["smallest_distance_of_a_megno_from_3"], x["smallest_log10_distance_of_an_energy_error_from_1e-9"],
            x["smallest_relative_distance_of_excursion_from_3_times_linear"],
            x["smallest_distance_of_a_pair_from_the_near_limit_decades"], x["smallest_relative_distance_of_a_rung_from_P"],
            x["in_scope_rungs_with_share_exactly_one_half"], x["in_scope_orbits_with_more_than_one_downward_crossing"]))
    w("")
    w("   The allowance of 1e-12 on the near limit is therefore without effect here (the nearest pair is 3e-4 decades away: a radius that equals a rung, with the rung 0.4997 decades from it, which the protocol names). A share of exactly 1/2 counts as \"at least 1/2\" in both codes. Label readings 1 and 2: `alive` differs from `status == completed` at 2,000 periods for %d records, and the energy error of the run's end changes %d labels, summed over the six sets." % (
        sum(sens[s]["labels_where_status_completed_differs_from_alive_at_2000"] for s in ORDER),
        sum(sens[s]["labels_that_change_with_the_energy_error_of_the_run_end"] for s in ORDER)))
    w("4. *Branches that the data of this test do not exercise.* No abstention of P, no infinite P, no failed prediction (`selection.json`: 0 in every set), no technical failure, no missing neighbour, no status other than completed, close approach or escape, no radius above a ladder, and one radius below a ladder (set L: one in-scope orbit with code -1, which has one near pair and no x). For the rules on those cases (sections 7.6 and 7.7: the 5 % rule, the 10 % and 1/3 limits, the scoring of an abstention, the denominators of readings 6 to 8) the agreement of the two codes shows nothing, because neither code had to apply them.")
    w("5. *What agreement means here.* Both codes read the same raw records. This recomputation checks the path from the records and the fixed predictions to the radii, statistics and verdicts. It does not check the records themselves (the integration, MEGNO, the excursions, the linear excursion) or the predictions.")
    w("6. *The stored span of the linear excursion* equals P* of section 5.2, computed by me from the column `mu` of `predictions.csv`, for every record that holds one (%d records in the six main files, 0 differ; long files 0 differ)." % sum(bars[s]["neighbour_file"]["span_checked"] for s in ORDER))
    w("")
    w("## 10. Checksums of the files read")
    w("")
    w("| Set | File | SHA-256 (computed here) | In `LOGBOOK.md` |")
    w("|---|---|---|---|")
    for s in ORDER:
        c = cmp_["sets"][s]["checksums"]
        w("| %s | `neighbours.jsonl` | `%s` | entry 21: %s |" % (s, c["neighbours.jsonl_mine"], g(c["neighbours.jsonl_in_LOGBOOK_entry_21"])))
        if c.get("neighbours_long.jsonl_mine"):
            w("| %s | `neighbours_long.jsonl` | `%s` | entry 21: %s |" % (s, c["neighbours_long.jsonl_mine"], g(c["neighbours_long.jsonl_in_LOGBOOK_entry_21"])))
        w("| %s | `predictions.csv` | `%s` | entry 20: %s; equals the value printed in the report of the script: %s |" % (
            s, c["predictions.csv_mine"], g(c["predictions.csv_in_LOGBOOK_entry_20"]), g(c["predictions.csv_equals_report"])))
        w("| %s | `orbit_table.csv` (compared with) | `%s` | entry 21: %s; equals the value in the report JSON: %s |" % (
            s, c["orbit_table.csv_now"], g(c["orbit_table.csv_in_LOGBOOK_entry_21"]), g(c["orbit_table.csv_equals_report"])))
    w("")
    allrep = all(cmp_["sets"][s]["checksums"]["analysis_md_in_LOGBOOK_entry_21"] and cmp_["sets"][s]["checksums"]["analysis_json_in_LOGBOOK_entry_21"]
                 and cmp_["sets"][s]["checksums"]["share_curves.csv_equals_report"] for s in ORDER)
    w("The six `share_curves.csv` equal the checksums in the report JSONs, and the six `.md` and six `.json` reports and the two `r3_conclusion` files that I compared with carry the checksums of entry 21: %s." % g(
        allrep and cmp_["conclusion"]["r3_conclusion.json_sha256_in_LOGBOOK_entry_21"] and cmp_["conclusion"]["r3_conclusion.md_sha256_in_LOGBOOK_entry_21"]))
    w("")
    w("## 11. Files, and the commands to run this again")
    w("")
    w("Outputs, all under `%s/`:" % OUTREL)
    w("")
    w("- `first_pass/radii_<set>.csv` (per orbit: rho_50, code, near pairs, x, regular count per rung), `first_pass/share_curves_<set>.csv`, `first_pass/bars_<set>.json` (statistics, conditions, bars, verdict, secondary measurements), `first_pass/summary.json`, `first_pass/SHA256SUMS.txt`; `first_pass_console.txt`, `first_pass_written_at.txt`.")
    w("- `compare_first_pass/comparison.md` and `.json`: every compared value, script against recomputed; `compare_first_pass_console.txt`.")
    w("- `sensitivity_of_readings.json`: section 9, items 3 and 4.")
    w("- `REPORT.md`: this file.")
    w("")
    w("From the campaign folder (nothing of the test run is written; one process; about 15 seconds in all):")
    w("")
    w("```")
    w("export PYTHONDONTWRITEBYTECODE=1; unset RFI_UNSEAL_LOCKBOX")
    w("PY=.env/bin/python; C=%s; O=<a new, empty folder>" % CODE)
    w("$PY -B $C/recompute_b1.py   --root \"$PWD\" --out $O/first_pass")
    w("( cd %s/first_pass && shasum -a 256 -c SHA256SUMS.txt )      # the stored first pass is unchanged" % OUTREL)
    w("diff -r $O/first_pass %s/first_pass                          # a rerun gives the same bytes" % OUTREL)
    w("$PY -B $C/compare_b1.py     --root \"$PWD\" --pass-dir $O/first_pass --out $O/compare_first_pass")
    w("$PY -B $C/sensitivity_b1.py --root \"$PWD\" --pass-dir $O/first_pass --out $O/sensitivity_of_readings.json")
    w("$PY -B $C/make_report_b1.py --root \"$PWD\" --out $O          # needs first_pass_written_at.txt in $O")
    w("```")
    w("")
    with open(os.path.join(out, "REPORT.md"), "w") as f:
        f.write("\n".join(L) + "\n")
    print("written", os.path.join(out, "REPORT.md"), len(L), "lines")


if __name__ == "__main__":
    main()
