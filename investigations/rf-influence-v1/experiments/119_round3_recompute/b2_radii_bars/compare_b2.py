#!/usr/bin/env python
"""Step (iii) of b2_radii_bars: compare the first-pass files with the tables and reports of the
frozen script.  Run only after the first-pass files and their checksums are on disk.

Reads  <out>/first_pass/*            (this agent's numbers; never changed here)
       test_run/<set>/orbit_table.csv, share_curves.csv, analysis/r3_analysis_<set>.json/.md,
       test_run/r3_conclusion.json, LOGBOOK.md (checksums of entries 20 and 21, by text search)
and, for three supplementary counts that the first pass did not store (neighbours by label
reason inside the in-scope orbits; labels at the half horizon; the categories of the share
curves), the raw neighbour records once more through the functions of recompute_b2.py.
Writes <out>/comparison/compare_<set>.json and <out>/comparison/comparison.md.
"""
import argparse
import csv
import json
import math
import os
import re
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import recompute_b2 as R  # this agent's own module  # noqa: E402

SETS = ["A", "D", "C2", "L", "H", "U"]


def rel(a, b):
    if a == b:
        return 0.0
    return abs(a - b) / max(abs(a), abs(b))


def read_csv(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    fp = os.path.join(a.out, "first_pass")
    cdir = os.path.join(a.out, "comparison")
    os.makedirs(cdir, exist_ok=True)
    run = os.path.join(a.root, "results", "110_round3_test", "test_run")
    logbook = open(os.path.join(a.root, "LOGBOOK.md")).read()
    concl = json.load(open(os.path.join(run, "r3_conclusion.json")))
    concl_verdicts = concl["verdicts"]
    if isinstance(concl_verdicts, str):
        concl_verdicts = json.loads(concl_verdicts)
    md = ["# Comparison of the first pass of b2_radii_bars with the frozen script's tables\n"]
    summary = {}
    for s in SETS:
        mine = json.load(open(os.path.join(fp, "stats_%s.json" % s)))
        st = mine["statistics"]
        rj = json.load(open(os.path.join(run, s, "analysis", "r3_analysis_%s.json" % s)))
        rmd = open(os.path.join(run, s, "analysis", "r3_analysis_%s.md" % s)).read()
        ot = {r["orbit_id"]: r for r in read_csv(os.path.join(run, s, "orbit_table.csv"))}
        sc = read_csv(os.path.join(run, s, "share_curves.csv"))
        my_rungs = read_csv(os.path.join(fp, "rungs_%s.csv" % s))
        my_rad = read_csv(os.path.join(fp, "radii_%s.csv" % s))
        out = {"set": s}
        ladder = R.LADDERS[s]

        # ---- checksums against the logbook ----------------------------------------------------
        out["checksums"] = {k: {"sha256": v, "found_in_LOGBOOK": v in logbook}
                            for k, v in mine["inputs"].items()}
        out["ladder_equals_script_rungs"] = [float(x) for x in rj["rungs"]] == ladder

        # ---- share curves, main horizon -------------------------------------------------------
        sc_final = {(r["orbit_id"], int(r["rho_index"])): r for r in sc
                    if r["which"] == "final" and int(r["horizon"]) == 2000}
        n_cmp = n_cnt_diff = n_n_diff = n_share_diff = n_rho_diff = 0
        diffs = []
        for r in my_rungs:
            key = (r["orbit_id"], int(r["rung_index"]))
            t = sc_final.get(key)
            if t is None:
                diffs.append(("missing in share_curves", key))
                continue
            n_cmp += 1
            if int(t["n"]) != int(r["neighbour_records"]):
                n_n_diff += 1
            if int(t["n_regular_v2"]) != int(r["regular"]):
                n_cnt_diff += 1
                diffs.append((key, "script", t["n_regular_v2"], "mine", r["regular"]))
            if r["share"] != "" and float(t["share_v2"]) != float(r["share"]):
                n_share_diff += 1
            if float(t["rho"]) != float(r["rho"]):
                n_rho_diff += 1
        out["share_curves_final"] = dict(pairs_mine=len(my_rungs), pairs_script=len(sc_final),
                                         compared=n_cmp, n_differ=n_n_diff,
                                         regular_count_differ=n_cnt_diff, share_differ=n_share_diff,
                                         rho_differ=n_rho_diff, examples=diffs[:10])

        # ---- orbit table: shares, radii, codes -------------------------------------------------
        big = 0.0
        n_r = code_diff = share_tab_diff = complete_diff = 0
        worst = None
        for r in my_rad:
            t = ot.get(r["orbit_id"])
            if t is None:
                continue
            if (t.get("complete", "1") in ("1", "True", "1.0")) != (r["technical"] == "0"):
                complete_diff += 1
            if r["rho50"] == "" or t["rho50_v2_final"] == "":
                if r["rho50"] != t["rho50_v2_final"]:
                    code_diff += 1
                continue
            n_r += 1
            d = rel(float(r["rho50"]), float(t["rho50_v2_final"]))
            if d > big:
                big, worst = d, (r["orbit_id"], r["rho50"], t["rho50_v2_final"])
            if int(float(t["rho50_code_v2_final"])) != int(r["code"]):
                code_diff += 1
        for r in my_rungs:
            t = ot.get(r["orbit_id"])
            col = "share_v2_final_r%02d" % int(r["rung_index"])
            if t is None or r["share"] == "":
                continue
            if float(t[col]) != float(r["share"]):
                share_tab_diff += 1
        out["orbit_table"] = dict(orbits_mine=len(my_rad), orbits_script=len(ot), radii_compared=n_r,
                                  largest_relative_difference_rho50=big, worst=worst,
                                  codes_that_differ=code_diff, shares_that_differ=share_tab_diff,
                                  complete_flag_differs=complete_diff,
                                  within_1e_9=big <= 1e-9)

        # ---- supplementary: reasons inside the in-scope orbits, half horizon, categories -------
        preds = read_csv(os.path.join(run, s, "predictions.csv"))
        group = {r["orbit_id"]: r["group"] for r in preds}
        mu_of = {r["orbit_id"]: R.fnum(r.get("mu")) for r in preds}
        nr = len(ladder)
        cats = {}
        half = {}
        n_in = n_tech_label = 0
        for _, rec in R.read_jsonl(os.path.join(run, s, "neighbours.jsonl")):
            o, j = rec["orbit"], rec["rho_index"]
            code, reason = R.label_v2(rec, 2000)
            c = cats.setdefault((o, j), dict(regular=0, megno=0, energy=0, escape=0, close=0, other=0,
                                             exc=0))
            if code == "R":
                c["regular"] += 1
            elif reason == "3 megno":
                c["megno"] += 1
            elif reason == "2 energy":
                c["energy"] += 1
            elif reason == "4 excursion":
                c["exc"] += 1
            elif reason == "1 ended early" and rec["status"] == "escape":
                c["escape"] += 1
            elif reason == "1 ended early" and rec["status"] == "close":
                c["close"] += 1
            else:
                c["other"] += 1
            if group.get(o) == "in_scope":
                n_in += 1
                if reason == "2 energy" or code == "T" or c["other"]:
                    n_tech_label += (reason == "2 energy" or code == "T")
            ch, _ = R.label_v2(rec, 1000)
            h = half.setdefault((o, j), [0, 0])
            h[0] += 1
            h[1] += (ch == "R")
        cat_diff = {"n_chaotic_vs_megno": 0, "n_unreliable_vs_energy": 0, "n_escape": 0, "n_close": 0,
                    "n_regular_not_near_vs_excursion": 0, "n_steplimit_nonzero": 0, "n_fail_nonzero": 0}
        for key, t in sc_final.items():
            c = cats.get(key)
            if c is None:
                continue
            cat_diff["n_chaotic_vs_megno"] += int(t["n_chaotic"]) != c["megno"]
            cat_diff["n_unreliable_vs_energy"] += int(t["n_unreliable"]) != c["energy"]
            cat_diff["n_escape"] += int(t["n_escape"]) != c["escape"]
            cat_diff["n_close"] += int(t["n_close"]) != c["close"]
            cat_diff["n_regular_not_near_vs_excursion"] += int(t["n_regular_not_near"]) != c["exc"]
            cat_diff["n_steplimit_nonzero"] += int(t["n_steplimit"]) != 0
            cat_diff["n_fail_nonzero"] += int(t["n_fail"]) != 0
        out["share_curve_categories_pairs_that_differ"] = cat_diff
        sc_half = {(r["orbit_id"], int(r["rho_index"])): r for r in sc
                   if r["which"] == "half" and int(r["horizon"]) == 1000}
        hd = sum(1 for k, t in sc_half.items() if k in half and int(t["n_regular_v2"]) != half[k][1])
        out["share_curves_half_horizon"] = dict(pairs=len(sc_half), regular_count_differ=hd)
        out["neighbours_in_scope"] = dict(
            mine=n_in, script=rj["counts"].get("neighbours_in_scope"),
            mine_with_technical_label_unreliable_steplimit_failed=n_tech_label,
            script_with_technical_label=rj["counts"].get("neighbours_in_scope_with_a_technical_label"))

        # ---- long measurement -----------------------------------------------------------------
        if s in ("D", "U"):
            my_lr = read_csv(os.path.join(fp, "long_rungs_%s.csv" % s))
            my_lrad = read_csv(os.path.join(fp, "long_radii_%s.csv" % s))
            sc_long = {(r["orbit_id"], int(r["horizon"]), int(r["rho_index"])): r for r in sc
                       if r["which"] in ("long", "long_half")}
            cmpn = dn = 0
            for r in my_lr:
                key = (r["orbit_id"], int(r["horizon"]), int(r["rung_index"]))
                if key in sc_long:
                    cmpn += 1
                    dn += int(sc_long[key]["n_regular_v2"]) != int(r["regular"])
            only_script = len([k for k in sc_long if k not in
                               {(r["orbit_id"], int(r["horizon"]), int(r["rung_index"])) for r in my_lr}])
            bigl = 0.0
            cd = 0
            nl = 0
            rung_set_diff = 0
            for r in my_lrad:
                t = ot[r["orbit_id"]]
                pairs = [("rho50_8000", "code_8000", "rho50_v2_long", "rho50_code_v2_long"),
                         ("rho50_4000", "code_4000", "rho50_v2_long_half", "rho50_code_v2_long_half")]
                if s == "U":
                    pairs.append(("rho50_2000", "code_2000", "rho50_v2_final_on_long_rungs",
                                  "rho50_code_v2_final_on_long_rungs"))
                    pairs.append(("rho50_2000_from_main_records_same_rungs", "code_same",
                                  "rho50_v2_final_on_long_rungs", "rho50_code_v2_final_on_long_rungs"))
                for mk, mc, tk, tc in pairs:
                    if r[mk] == "" or t.get(tk, "") == "":
                        cd += (r[mk] != t.get(tk, ""))
                        continue
                    nl += 1
                    bigl = max(bigl, rel(float(r[mk]), float(t[tk])))
                    cd += int(float(t[tc])) != int(r[mc])
                tr = t.get("rungs_long", "")
                mine_r = [int(x) for x in r["rungs"].split()]
                theirs = [int(x) for x in re.findall(r"\d+", tr)] if tr else []
                if theirs and theirs != mine_r:
                    rung_set_diff += 1
            out["long_measurement"] = dict(rung_pairs_compared=cmpn, regular_count_differ=dn,
                                           pairs_only_in_script=only_script, radii_compared=nl,
                                           largest_relative_difference_rho50=bigl, codes_that_differ=cd,
                                           orbits_whose_rung_list_differs=rung_set_diff)

        # ---- bar statistics --------------------------------------------------------------------
        bs = rj["bar_statistics"]
        rows = []

        def cmpv(label, script, mine_v, exact=False):
            if script is None:
                # the script's JSON holds no value under this key for this set: nothing to compare
                rows.append(dict(item=label + " [not in the script's JSON for this set]", script=None,
                                 mine=mine_v, abs_difference=None, agrees=True, compared=False))
                return
            d = float("inf") if mine_v is None else abs(script - mine_v)
            ok = (d == 0 if exact else d <= 1e-9)
            rows.append(dict(item=label, script=script, mine=mine_v, abs_difference=d, agrees=ok,
                             compared=True))
        cmpv("near pairs (count)", rj["counts"]["near_pairs_in_scope"], st["near_pairs"], True)
        cmpv("near pairs right, P (count)", rj["candidates"]["PE"]["near_right"], st["near_pairs_right_P"], True)
        cmpv("near pairs right, C0 (count)", rj["candidates"]["C0"]["near_right"], st["near_pairs_right_C0"], True)
        cmpv("C0 cut", rj["candidates"]["C0"]["cut"], st["C0"])
        cmpv("share of near pairs right, P", bs["near_P"], st["share_near_right_P"])
        cmpv("share of near pairs right, C0", bs["near_C0"], st["share_near_right_C0"])
        cmpv("diff_P_C0", bs["diff_P_C0"], st["diff_P_C0"])
        cmpv("orbits in x (count)", rj["candidates"]["PE"].get("n_x"), st["n_x"], True)
        cmpv("median_x_P", bs["median_x_P"], st["median_x_P"])
        cmpv("abs_median_x_P", bs["abs_median_x_P"], st["abs_median_x_P"])
        cmpv("half_width_x_P", bs["half_width_x_P"], st["half_width_x_P"])
        cmpv("half_width_log10_rho50_same_orbits", bs["half_width_log10_rho50_same_orbits"],
             st["half_width_log10_rho50_same_orbits"])
        cmpv("ratio_half_width_x_P_to_radii", bs["ratio_half_width_x_P_to_radii"],
             st["ratio_half_width_x_P_to_radii"])
        cmpv("ba_ref_P", bs["ba_ref_P"], st["ba_ref_P"])
        cmpv("ba in scope only", rj["orbit_level"].get("in_scope_only_balanced_accuracy_P"),
             st["orbit_level"]["in_scope_only"]["ba"])
        cmpv("spread_log10_rho50", bs["spread_log10_rho50"], st["spread_radii_16_84"])
        cmpv("orbit-level rung used", rj["orbit_level"]["rung_used"], st["orbit_level"]["rung"])
        cmpv("orbit-level in-scope measured yes (count)", rj["orbit_level"]["in_scope_measured_yes"],
             st["orbit_level"]["in_scope_measured_yes"], True)
        cmpv("orbit-level in-scope measured no (count)", rj["orbit_level"]["in_scope_measured_no"],
             st["orbit_level"]["in_scope_measured_no"], True)
        c = rj["counts"]
        cmpv("orbits in table (count)", c["orbits_in_table"], mine["counts"]["orbits"], True)
        cmpv("in scope (count)", c["in_scope"], mine["counts"]["in_scope"], True)
        cmpv("in scope scored (count)", c["in_scope_scored"], mine["counts"]["in_scope_scored"], True)
        cmpv("negative controls scored (count)", c["negative_controls_scored"],
             mine["counts"]["negative_controls_scored"], True)
        cmpv("technical failures in scope (count)", c["technical_failures_in_scope"],
             mine["counts"]["in_scope_technical"], True)
        cmpv("technical failures all (count)", c["technical_failures_all"],
             mine["counts"]["orbits_technical"], True)
        cmpv("radius below ladder (count)", c["in_scope_radius_below_ladder"], st["n_below_ladder"], True)
        cmpv("radius inside ladder (count)", c["in_scope_radius_inside_ladder"], st["n_inside_ladder"], True)
        cmpv("radius above ladder (count)", c["in_scope_radius_above_ladder"], st["n_above_ladder"], True)
        inf = rj["informative"]
        n_sc = mine["counts"]["in_scope_scored"]
        cmpv("share radii outside ladder", inf["share_radii_outside_ladder"],
             (st["n_below_ladder"] + st["n_above_ladder"]) / n_sc)
        cmpv("share technical failures", inf["share_technical_failures"],
             mine["counts"]["in_scope_technical"] / mine["counts"]["in_scope"])
        cmpv("share without a finite P", inf["share_in_scope_without_a_finite_radius_of_P"],
             mine["five_percent_rule"]["without_finite_P"] / max(1, mine["five_percent_rule"]["of"]))
        if s == "U":
            sm = rj["second_measurement"]
            m2 = st["second_measurement_U"]
            cmpv("U second: orbits scored (count)", sm["orbits_scored"], m2["orbits_scored"], True)
            cmpv("U second: median change", sm["median_change_log10_rho50"],
                 m2["median_log10_rho50_8000_over_2000"])
            cmpv("U top rung: orbits with share above 0.1 (count)",
                 inf["top_rung"]["in_scope_orbits_with_share_above"],
                 int(mine["uninformative_conditions"]["share_above_0.1_at_top_rung_more_than_10%"]["value"].split("/")[0]), True)
            my_l = {r["orbit_id"]: r for r in read_csv(os.path.join(fp, "long_radii_U.csv"))}
            dmax = 0.0
            for o, v in sm["changes"].items():
                dmax = max(dmax, abs(v - float(my_l[o]["log10_rho50_8000_over_2000"])))
            rows.append(dict(item="U second: per-orbit change, largest abs difference over 12", script=None,
                             mine=None, abs_difference=dmax, agrees=dmax <= 1e-9, compared=True))
            out["U_second_passed"] = dict(script=sm["passed"], mine=m2["passed"])
        if s == "D":
            hz = rj["horizon"]["by_candidate"]["PE"]
            mh = st["horizon_hypothesis"]
            cmpv("D horizon: scored (count)", hz["n_scored"], mh["scored"], True)
            cmpv("D horizon: median x in scope 2000", hz["median_x_in_scope_main"], mh["median_x_in_scope_2000"])
            cmpv("D horizon: median x short 2000", hz["median_x_short_main"], mh["median_x_short_2000"])
            cmpv("D horizon: median x short 8000", hz["median_x_short_long"], mh["median_x_short_8000"])
            cmpv("D horizon: d_2000", hz["distance_main"], mh["d_2000"])
            cmpv("D horizon: d_8000", hz["distance_long"], mh["d_8000"])
            cmpv("D horizon: d_2000 - d_8000", hz["distance_main_minus_long"], mh["d_2000_minus_d_8000"])
            cmpv("D horizon: share closed", hz["share_of_the_distance_closed"], mh["share_closed"])
            out["D_horizon_outcome"] = dict(script=rj["horizon"]["verdict"], mine=mh["outcome"])
        out["statistics"] = rows

        # ---- bars and verdicts -----------------------------------------------------------------
        bars = []
        sbars = {b["id"]: b for b in rj["bars"]}
        ob = rj["orbit_level"].get("bar")
        if ob:
            sbars[ob["id"]] = ob
        for bid, b in sbars.items():
            m = mine["bars"][bid]
            # markdown row of the bar
            mrow = re.search(r"^\| %s \|.*$" % re.escape(bid), rmd, re.M)
            md_obs = md_met = None
            if mrow:
                cells = [x.strip() for x in mrow.group(0).strip("|").split("|")]
                md_obs, md_met = cells[-2], cells[-1]
            md_agrees = None
            if md_obs is not None:
                try:
                    dec = len(md_obs.split(".")[1]) if "." in md_obs else 0
                    md_agrees = (abs(float(md_obs) - m["value"]) <= 0.5 * 10 ** (-dec) + 1e-12)
                except ValueError:
                    md_agrees = False
            bars.append(dict(bar=bid, statistic=b["statistic"], op=b["op"], bar_value=b["value"],
                             bar_value_mine=m["bar"], script_observed=b.get("observed"),
                             mine_observed=m["value"],
                             abs_difference=None if b.get("observed") is None or m["value"] is None
                             else abs(b["observed"] - m["value"]),
                             script_met=b.get("met"), mine_met=m["met"],
                             md_observed=md_obs, md_met=md_met, md_agrees_at_printed_precision=md_agrees,
                             distance_to_bar=None if m["value"] is None else abs(m["value"] - m["bar"]),
                             within_1e_9_of_bar=m["within_1e_9_of_bar"]))
        out["bars"] = bars
        mv = re.search(r"\*\*Verdict of the set: ([a-z ]+)\.\*\*", rmd)
        out["verdict"] = dict(script_json=rj["verdict"]["set"], script_md=mv.group(1) if mv else None,
                              conclusion_json=concl_verdicts.get(s), mine=mine["verdict"])
        if s == "A":
            mo = re.search(r"\*\*Verdict of the orbit-level outcome: ([a-z ]+)\.\*\*", rmd)
            out["verdict_orbit_level"] = dict(script_json=rj["orbit_level"]["verdict"],
                                              script_md=mo.group(1) if mo else None,
                                              conclusion_json=concl_verdicts.get("A-orbit"),
                                              mine=mine["verdict_orbit_level"])
        out["informative"] = dict(script_set_informative=inf["set"], script_why_not=inf["why_not"],
                                  mine_conditions_that_hold=[k for k, v in mine["uninformative_conditions"].items() if v["holds"]],
                                  script_orbit_level_informative=rj["orbit_level"].get("informative"),
                                  script_orbit_level_why_not=rj["orbit_level"].get("why_not"),
                                  mine_orbit_level_conditions=mine.get("orbit_level_uninformative_conditions"))
        summary[s] = out
        with open(os.path.join(cdir, "compare_%s.json" % s), "w") as f:
            json.dump(out, f, indent=1)
            f.write("\n")

        # ---- markdown ----------------------------------------------------------------------------
        md.append("\n## Set %s\n" % s)
        md.append("Checksums of the inputs read, and whether the same string stands in LOGBOOK.md: "
                  + "; ".join("%s `%s` (%s)" % (k, v["sha256"], "found" if v["found_in_LOGBOOK"] else "NOT FOUND")
                              for k, v in out["checksums"].items()) + ".\n")
        md.append("Share curves at 2,000 periods: %(compared)d (orbit, rung) pairs compared; regular counts that differ: %(regular_count_differ)d; neighbour counts that differ: %(n_differ)d.\n" % out["share_curves_final"])
        md.append("Orbit table: %(radii_compared)d radii compared; largest relative difference of rho_50: %(largest_relative_difference_rho50).3g; codes that differ: %(codes_that_differ)d; shares that differ: %(shares_that_differ)d.\n" % out["orbit_table"])
        if "long_measurement" in out:
            md.append("Second measurement: %(rung_pairs_compared)d (orbit, horizon, rung) pairs compared, regular counts that differ: %(regular_count_differ)d; %(radii_compared)d radii compared, largest relative difference %(largest_relative_difference_rho50).3g, codes that differ: %(codes_that_differ)d.\n" % out["long_measurement"])
        md.append("\n| bar | statistic | bar | script | mine | abs difference | script met | mine met | distance to bar | within 1e-9 of bar |\n|---|---|---|---|---|---|---|---|---|---|\n")
        for b in bars:
            md.append("| %s | %s | %s %r | %r | %r | %s | %s | %s | %.6g | %s |\n" % (
                b["bar"], b["statistic"], b["op"], b["bar_value"], b["script_observed"], b["mine_observed"],
                "%.3g" % b["abs_difference"] if b["abs_difference"] is not None else "-",
                b["script_met"], b["mine_met"], b["distance_to_bar"], "YES" if b["within_1e_9_of_bar"] else "no"))
        md.append("\n| statistic or count | script | mine | abs difference | agrees |\n|---|---|---|---|---|\n")
        for r in rows:
            md.append("| %s | %r | %r | %s | %s |\n" % (
                r["item"], r["script"], r["mine"],
                "-" if r["abs_difference"] is None else "%.3g" % r["abs_difference"],
                "yes" if r["agrees"] else "NO"))
        md.append("\nVerdict: script (JSON) %(script_json)s; script (markdown) %(script_md)s; conclusion file %(conclusion_json)s; mine %(mine)s.\n" % out["verdict"])
        if s == "A":
            md.append("Orbit-level verdict: script (JSON) %(script_json)s; script (markdown) %(script_md)s; conclusion file %(conclusion_json)s; mine %(mine)s.\n" % out["verdict_orbit_level"])
    with open(os.path.join(cdir, "comparison.md"), "w") as f:
        f.write("".join(md))
    # console digest
    for s in SETS:
        o = summary[s]
        print("==", s, "verdict", o["verdict"], o.get("verdict_orbit_level", ""))
        print("   checksums", {k: v["found_in_LOGBOOK"] for k, v in o["checksums"].items()}, "ladder", o["ladder_equals_script_rungs"])
        print("   share curves", o["share_curves_final"])
        print("   orbit table", o["orbit_table"])
        print("   categories", o["share_curve_categories_pairs_that_differ"], "half", o["share_curves_half_horizon"])
        print("   neighbours in scope", o["neighbours_in_scope"])
        if "long_measurement" in o:
            print("   long", o["long_measurement"])
        for b in o["bars"]:
            print("   bar", b["bar"], "script", b["script_observed"], "mine", b["mine_observed"], "diff", b["abs_difference"],
                  "met", b["script_met"], b["mine_met"], "md", b["md_observed"], b["md_met"], b["md_agrees_at_printed_precision"])
        bad = [r for r in o["statistics"] if not r["agrees"]]
        print("   statistics compared", sum(1 for r in o["statistics"] if r["compared"]), "not agreeing", bad)
        print("   max abs diff", max([r["abs_difference"] or 0 for r in o["statistics"]]))
        print("   informative", o["informative"])
        for k in ("U_second_passed", "D_horizon_outcome"):
            if k in o:
                print("  ", k, o[k])


if __name__ == "__main__":
    main()
