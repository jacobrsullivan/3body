#!/usr/bin/env python3
"""Comparison of one pass of recompute_b1.py with the tables and reports of the script.

Reads (never writes) under <root>/results/110_round3_test/test_run/:
    <set>/orbit_table.csv, <set>/share_curves.csv, <set>/analysis/r3_analysis_<set>.json/.md,
    r3_conclusion.json, and <root>/LOGBOOK.md (for the logged checksums).
Reads one pass folder written by recompute_b1.py (radii_<set>.csv, share_curves_<set>.csv,
bars_<set>.json, summary.json).
Writes comparison.json and comparison.md into --out.

The shares at the horizons other than 2,000 periods (1,000 in the main file; 4,000 and
8,000 in the long file) are not part of the pass files; they are computed here from the raw
records with the label function of recompute_b1.py, unchanged.

Usage:
    python -B compare_b1.py --root <campaign folder> --pass-dir <pass folder> --out <folder>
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
import recompute_b1 as rb  # noqa: E402  (my own module; no module of the campaign)

SETS = ["U", "A", "D", "C2", "L", "H"]
TOL = 1e-9


def rel(a, b):
    if a == b:
        return 0.0
    return abs(a - b) / max(abs(a), abs(b))


def fl(t):
    t = (t or "").strip()
    return None if t == "" else float(t)


def read_csv(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def raw_counts(path, horizons):
    """(orbit, rung, horizon) -> dict of my label reasons, split by status for the dead."""
    out = {}
    with open(path) as f:
        for line in f:
            if not line.strip():
                continue
            rec = json.loads(line)
            for h in horizons:
                reg, why, tech = rb.label_v2(rec, h)
                d = out.setdefault((rec["orbit"], int(rec["rho_index"]), h), {"n": 0})
                d["n"] += 1
                if why == "not_alive":
                    why = "dead_" + str(rec["status"])
                d[why] = d.get(why, 0) + 1
    return out


def compare_set(name, root, pdir):
    run = os.path.join(root, "results", "110_round3_test", "test_run", name)
    rungs = rb.LADDER[name]
    nr = len(rungs)
    mine = {r["orbit_id"]: r for r in read_csv(os.path.join(pdir, "radii_%s.csv" % name))}
    bars = json.load(open(os.path.join(pdir, "bars_%s.json" % name)))
    table = read_csv(os.path.join(run, "orbit_table.csv"))
    curves = read_csv(os.path.join(run, "share_curves.csv"))
    js = json.load(open(os.path.join(run, "analysis", "r3_analysis_%s.json" % name)))
    md = open(os.path.join(run, "analysis", "r3_analysis_%s.md" % name)).read()
    out = {"set": name, "differences": []}
    diffs = out["differences"]

    # ---------------- orbit_table.csv: radii, codes, shares, counts ----------------
    t = {"orbits_in_table": len(table), "orbits_in_mine": len(mine),
         "ids_equal_and_same_order": [r["orbit_id"] for r in table] == list(mine.keys()),
         "rho50_compared": 0, "rho50_max_rel": 0.0, "rho50_max_rel_orbit": None,
         "rho50_bitwise_equal": 0, "codes_compared": 0, "codes_differ": 0,
         "shares_compared": 0, "shares_differ": 0, "n_compared": 0, "n_differ": 0,
         "complete_flag_differs": 0, "rung_values_checked": True}
    for row in table:
        m = mine.get(row["orbit_id"])
        if m is None:
            diffs.append({"item": "orbit %s in orbit_table.csv, not in mine" % row["orbit_id"]})
            continue
        tech_mine = m["technical_failure"] == "1"
        if (row.get("complete", "1").strip() == "1") == tech_mine:
            t["complete_flag_differs"] += 1
            diffs.append({"item": "complete flag %s" % row["orbit_id"],
                          "script": row.get("complete"), "mine_technical_failure": tech_mine})
        if int(row["n_neighbours_found"]) != int(m["n_records"]):
            diffs.append({"item": "n_neighbours_found %s" % row["orbit_id"],
                          "script": row["n_neighbours_found"], "mine": m["n_records"]})
        rs, cs = fl(row["rho50_v2_final"]), row["rho50_code_v2_final"].strip()
        if rs is not None and m["rho50"] != "":
            rm = float(m["rho50"])
            d = rel(rs, rm)
            t["rho50_compared"] += 1
            t["rho50_bitwise_equal"] += int(rs == rm)
            if d > t["rho50_max_rel"]:
                t["rho50_max_rel"], t["rho50_max_rel_orbit"] = d, row["orbit_id"]
            if d > TOL:
                diffs.append({"item": "rho50 %s" % row["orbit_id"], "script": rs, "mine": rm, "relative": d})
            t["codes_compared"] += 1
            if int(float(cs)) != int(m["code"]):
                t["codes_differ"] += 1
                diffs.append({"item": "code %s" % row["orbit_id"], "script": cs, "mine": m["code"]})
        elif (rs is None) != (m["rho50"] == ""):
            diffs.append({"item": "rho50 present/absent %s" % row["orbit_id"],
                          "script": row["rho50_v2_final"], "mine": m["rho50"]})
        nreg = [int(v) for v in m["n_regular_by_rung"].split()]
        for j in range(nr):
            sv = fl(row.get("share_v2_final_r%02d" % j))
            nv = fl(row.get("n_r%02d" % j))
            if nv is not None:
                t["n_compared"] += 1
                if int(nv) != rb.N_PER_RUNG:
                    t["n_differ"] += 1
            if sv is not None:
                t["shares_compared"] += 1
                if sv != nreg[j] / rb.N_PER_RUNG:
                    t["shares_differ"] += 1
                    diffs.append({"item": "share %s rung %d" % (row["orbit_id"], j),
                                  "script": sv, "mine": nreg[j] / rb.N_PER_RUNG})
    out["orbit_table"] = t

    # ---------------- share_curves.csv ----------------
    main = raw_counts(os.path.join(run, "neighbours.jsonl"), [1000, 2000])
    longc = {}
    lp = os.path.join(run, "neighbours_long.jsonl")
    if os.path.exists(lp):
        longc = raw_counts(lp, [4000, 8000] if name == "D" else [2000, 4000, 8000])
    which_src = {"final": (main, 2000), "half": (main, 1000),
                 "long": (longc, 8000), "long_half": (longc, 4000)}
    sc = {}
    for row in curves:
        w = row["which"]
        s = sc.setdefault(w, {"rows": 0, "n_differ": 0, "n_regular_differ": 0, "share_differ": 0,
                              "rho_differ": 0, "category_rows_differ": 0, "horizon": row["horizon"]})
        s["rows"] += 1
        src, h = which_src[w]
        if int(row["horizon"]) != h:
            diffs.append({"item": "share_curves horizon of %s" % w, "script": row["horizon"], "mine": h})
        j = int(row["rho_index"])
        c = src.get((row["orbit_id"], j, h), {"n": 0})
        if float(row["rho"]) != rungs[j]:
            s["rho_differ"] += 1
        if int(row["n"]) != c["n"]:
            s["n_differ"] += 1
        if int(row["n_regular_v2"]) != c.get("regular", 0):
            s["n_regular_differ"] += 1
            if len(diffs) < 200:
                diffs.append({"item": "share_curves n_regular_v2 %s %s rung %d" % (w, row["orbit_id"], j),
                              "script": row["n_regular_v2"], "mine": c.get("regular", 0)})
        if c["n"] and float(row["share_v2"]) != c.get("regular", 0) / c["n"]:
            s["share_differ"] += 1
        # the other categories (information; they do not enter a share)
        cat_s = (int(row["n_regular_not_near"]), int(row["n_chaotic"]), int(row["n_unreliable"]),
                 int(row["n_escape"]), int(row["n_close"]), int(row["n_steplimit"]), int(row["n_fail"]))
        cat_m = (c.get("not_near", 0), c.get("megno", 0), c.get("energy", 0),
                 c.get("dead_escape", 0), c.get("dead_close", 0),
                 sum(v for k, v in c.items() if k.startswith("dead_") and k not in ("dead_escape", "dead_close")),
                 sum(v for k, v in c.items() if k in ("no_linear_excursion", "no_horizon_entry", "excursion_not_finite") or k.startswith("status_")))
        if cat_s != cat_m:
            s["category_rows_differ"] += 1
            s.setdefault("category_examples", [])
            if len(s["category_examples"]) < 3:
                s["category_examples"].append({"orbit": row["orbit_id"], "rung": j,
                                               "script[not_near,chaotic,unreliable,escape,close,steplimit,fail]": cat_s,
                                               "mine[not_near,megno,energy,escape,close,other_dead,technical]": cat_m})
    # rows that I have and the script has not
    keys_script = {(r["orbit_id"], int(r["rho_index"]), r["which"]) for r in curves}
    missing = [(o, j) for (o, j, h) in main if h == 2000 and (o, j, "final") not in keys_script]
    sc["rows_of_mine_missing_in_script_final"] = len(missing)
    if longc:
        ml = [(o, j) for (o, j, h) in longc if h == 8000 and (o, j, "long") not in keys_script]
        sc["rows_of_mine_missing_in_script_long"] = len(ml)
    out["share_curves"] = sc

    # technical labels as the script's report counts them (unreliable, step limit, failed)
    scope_ids = {o for o, r in mine.items() if r["in_scope"] == "1"}
    tl = 0
    n_scope_nb = 0
    for (o, j, h), c in main.items():
        if h == 2000 and o in scope_ids:
            n_scope_nb += c["n"]
            tl += c.get("energy", 0) + sum(v for k, v in c.items()
                                            if k in ("no_linear_excursion", "no_horizon_entry", "excursion_not_finite")
                                            or k.startswith("status_")
                                            or (k.startswith("dead_") and k not in ("dead_escape", "dead_close")))
    out["technical_label_as_the_script_counts_it"] = {
        "mine_energy_unreliable_or_steplimit_or_failed_in_scope": tl,
        "script": js["counts"].get("neighbours_in_scope_with_a_technical_label"),
        "neighbours_in_scope_mine": n_scope_nb, "neighbours_in_scope_script": js["counts"].get("neighbours_in_scope")}
    if tl != js["counts"].get("neighbours_in_scope_with_a_technical_label"):
        diffs.append({"item": "count of neighbours with a technical label (in scope)", "mine": tl,
                      "script": js["counts"].get("neighbours_in_scope_with_a_technical_label")})

    # ---------------- long columns of the orbit table (D, U) ----------------
    if name in ("D", "U"):
        sec = bars["secondary_7_8"]
        byo = {r["orbit"]: r for r in sec["orbits"]}
        lc = {"orbits_compared": 0, "max_rel_8000": 0.0, "max_rel_4000": 0.0, "max_rel_2000_on_long_rungs": 0.0,
              "codes_differ": 0, "rungs_long_differ": 0}
        for row in table:
            r8 = fl(row.get("rho50_v2_long"))
            if r8 is None:
                continue
            m = byo.get(row["orbit_id"])
            if m is None:
                diffs.append({"item": "long radius in table, not in mine: %s" % row["orbit_id"]})
                continue
            lc["orbits_compared"] += 1
            k8, k4 = ("rho50_8000", "rho50_4000") if name == "D" else ("rho50_8000_long", "rho50_4000_long")
            c8 = "code_8000" if name == "D" else "code_8000_long"
            d8 = rel(r8, m[k8]); lc["max_rel_8000"] = max(lc["max_rel_8000"], d8)
            d4 = rel(fl(row["rho50_v2_long_half"]), m[k4]); lc["max_rel_4000"] = max(lc["max_rel_4000"], d4)
            if int(float(row["rho50_code_v2_long"])) != m[c8]:
                lc["codes_differ"] += 1
            if d8 > TOL or d4 > TOL:
                diffs.append({"item": "long radius %s" % row["orbit_id"], "script": [r8, row["rho50_v2_long_half"]],
                              "mine": [m[k8], m[k4]]})
            if name == "U":
                d2 = rel(fl(row["rho50_v2_final_on_long_rungs"]), m["rho50_2000_long"])
                lc["max_rel_2000_on_long_rungs"] = max(lc["max_rel_2000_on_long_rungs"], d2)
                if d2 > TOL:
                    diffs.append({"item": "2000-period radius on the long rungs %s" % row["orbit_id"],
                                  "script": row["rho50_v2_final_on_long_rungs"], "mine": m["rho50_2000_long"]})
                if [int(v) for v in row["rungs_long"].split()] != m["rungs_in_long_file"] or \
                        m["rungs_in_long_file"] != m["plan_by_my_reading"]:
                    lc["rungs_long_differ"] += 1
        out["orbit_table_long"] = lc
        if name == "U":
            plan = json.load(open(os.path.join(run, "second_plan.json")))
            pd = 0
            for o, v in plan["orbits"].items():
                if byo.get(o, {}).get("plan_by_my_reading") != v["rungs"]:
                    pd += 1
                    diffs.append({"item": "second_plan rungs %s" % o, "script": v["rungs"],
                                  "mine": byo.get(o, {}).get("plan_by_my_reading")})
            out["second_plan"] = {"orbits_in_plan": len(plan["orbits"]), "plans_differ": pd,
                                  "keys_other_than_orbits": {k: v for k, v in plan.items() if k != "orbits"}}

    # ---------------- bar statistics: analysis JSON ----------------
    st = bars["statistics"]
    bs = js["bar_statistics"]
    pe, c0 = js["candidates"]["PE"], js["candidates"]["C0"]
    pairs = [
        ("near_P (share of near pairs right, P)", bs.get("near_P"), st["share_near_right_P"]),
        ("near_C0 (share of near pairs right, C0)", bs.get("near_C0"), st["share_near_right_C0"]),
        ("diff_P_C0", bs.get("diff_P_C0"), st["diff_P_C0"]),
        ("median_x_P", bs.get("median_x_P"), st["median_x_P"]),
        ("abs_median_x_P", bs.get("abs_median_x_P"), st["abs_median_x_P"]),
        ("half_width_x_P", bs.get("half_width_x_P"), st["half_width_x_P"]),
        ("half_width_log10_rho50_same_orbits", bs.get("half_width_log10_rho50_same_orbits"),
         st["half_width_log10_rho50_same_orbits"]),
        ("ratio_half_width_x_P_to_radii", bs.get("ratio_half_width_x_P_to_radii"),
         st["ratio_half_width_x_P_to_radii"]),
        ("spread_log10_rho50", bs.get("spread_log10_rho50"), st["spread_log10_rho50"]),
        ("near pairs (count)", js["counts"]["near_pairs_in_scope"], st["near_pairs"]),
        ("near pairs right, P (count)", pe["near_right"], st["near_pairs_right_P"]),
        ("near pairs right, C0 (count)", c0["near_right"], st["near_pairs_right_C0"]),
        ("C0 cut", c0["cut"], st["C0_cut"]),
        ("n_x of P", pe["n_x"], st["n_x"]),
        ("median x of P with coded radii", pe.get("median_x_with_coded_radii"), st["median_x_P_with_coded_radii"]),
        ("share of near pairs right, P, orbit-weighted", js["orbit_weighted_near_pairs"]["share"].get("PE"),
         st["share_near_right_P_orbit_weighted"]),
        ("in-scope orbits scored", js["counts"]["in_scope_scored"], bars["counts"]["in_scope_scored"]),
        ("in-scope orbits", js["counts"]["in_scope"], bars["counts"]["in_scope"]),
        ("orbits in table", js["counts"]["orbits_in_table"], bars["counts"]["orbits_in_predictions"]),
        ("negative controls scored", js["counts"]["negative_controls_scored"], bars["counts"]["negative_controls_measured"]),
        ("technical failures in scope", js["counts"]["technical_failures_in_scope"], bars["counts"]["in_scope_technical_failure"]),
        ("radii below ladder", js["counts"]["in_scope_radius_below_ladder"], st["n_censored_below"]),
        ("radii inside ladder", js["counts"]["in_scope_radius_inside_ladder"], st["n_inside_ladder"]),
        ("radii above ladder", js["counts"]["in_scope_radius_above_ladder"], st["n_censored_above"]),
        ("share of radii outside ladder", js["informative"]["share_radii_outside_ladder"],
         bars["conditions_7_6"]["censored_fraction"]),
        ("share of technical failures", js["informative"]["share_technical_failures"],
         bars["conditions_7_6"]["technical_fraction"]),
        ("share in scope without a finite P", js["informative"]["share_in_scope_without_a_finite_radius_of_P"],
         bars["conditions_7_6"]["no_finite_P_fraction"]),
    ]
    if name in rb.REF_DISTANCE:
        ol = st["orbit_level"]
        ref_key = "%g" % rb.REF_DISTANCE[name]
        so = pe["orbit_level"].get(ref_key) or pe["orbit_level"].get(str(rb.REF_DISTANCE[name]))
        pairs += [
            ("ba_ref_P (balanced accuracy at the reference distance)", bs.get("ba_ref_P"), st["ba_ref_P"]),
            ("orbit-level sensitivity", so["sensitivity"], ol["with_negative_controls"]["sensitivity"]),
            ("orbit-level specificity", so["specificity"], ol["with_negative_controls"]["specificity"]),
            ("balanced accuracy, in-scope orbits alone", so["in_scope_only"]["balanced_accuracy"],
             ol["in_scope_only"]["balanced_accuracy"]),
            ("in-scope measured yes at the reference rung", js["orbit_level"]["in_scope_measured_yes"], ol["in_scope_measured_yes"]),
            ("in-scope measured no at the reference rung", js["orbit_level"]["in_scope_measured_no"], ol["in_scope_measured_no"]),
            ("controls measured yes at the reference rung", js["orbit_level"]["negative_controls_measured_yes"], ol["controls_measured_yes"]),
        ]
    if name == "U":
        tr = js["informative"]["top_rung"]
        sm = js["second_measurement"]
        sec = bars["secondary_7_8"]
        pairs += [
            ("in-scope orbits with share above 0.1 at the top rung", tr["in_scope_orbits_with_share_above"],
             bars["conditions_7_6"]["share_above_0.1_at_top_rung"]),
            ("share of orbits above 0.1 at the top rung", tr["share_of_orbits"],
             bars["conditions_7_6"]["share_above_0.1_at_top_rung_fraction"]),
            ("second measurement: orbits scored", sm["orbits_scored"], sec["scored"]),
            ("second measurement: median change of log10 rho_50", sm["median_change_log10_rho50"],
             sec["median_log10_ratio_8000_2000"]),
            ("second measurement: passed", sm["passed"], sec["passed"]),
        ]
        ch = sm["changes"]
        mx = 0.0
        for r in sec["orbits"]:
            if r.get("scored"):
                mx = max(mx, abs(ch[r["orbit"]] - r["log10_ratio_8000_2000"]))
        pairs.append(("second measurement: per-orbit change, largest absolute difference (12 orbits)", 0.0, mx))
    if name == "D":
        hz = js["horizon"]["by_candidate"]["PE"]
        sec = bars["secondary_7_8"]
        pairs += [
            ("horizon: scored short-horizon orbits", hz["n_scored"], sec["scored"]),
            ("horizon: median x in scope at 2,000", hz["median_x_in_scope_main"], sec["median_x_in_scope_2000"]),
            ("horizon: median x short at 2,000", hz["median_x_short_main"], sec["median_x_short_2000"]),
            ("horizon: median x short at 8,000", hz["median_x_short_long"], sec["median_x_short_8000"]),
            ("horizon: d_2000", hz["distance_main"], sec["d_2000"]),
            ("horizon: d_8000", hz["distance_long"], sec["d_8000"]),
            ("horizon: d_2000 - d_8000", hz["distance_main_minus_long"], sec["d_2000_minus_d_8000"]),
            ("horizon: share of the distance closed", hz["share_of_the_distance_closed"], sec["share_of_distance_closed"]),
            ("horizon: outcome", js["horizon"]["verdict"], sec["outcome"]),
        ]
    rows = []
    for label, s, m in pairs:
        if isinstance(s, (bool, str)) or isinstance(m, (bool, str)) or s is None or m is None:
            d = 0.0 if s == m else float("nan")
            same = (s == m)
        else:
            d = abs(float(s) - float(m))
            same = d <= TOL
        rows.append({"statistic": label, "script": s, "mine": m, "abs_difference": d, "within_1e-9": bool(same)})
        if not same:
            diffs.append({"item": label, "script": s, "mine": m, "abs_difference": d})
    out["statistics"] = rows

    # ---------------- bars: JSON and md ----------------
    sbars = {b["id"]: b for b in js["bars"]}
    if js.get("orbit_level", {}).get("bar"):
        b = js["orbit_level"]["bar"]
        sbars[b["id"]] = b
    md_rows = {}
    for mm in re.finditer(r"^\| ([A-Z][0-9A-Z-]*) \| [^|]* \| [^|]* \| ([<>]= [-+0-9.e]+) \| ([-+0-9.]+|[a-z ]+) \| (yes|no)[^|]* \|$",
                          md, flags=re.M):
        md_rows.setdefault(mm.group(1), (mm.group(2), mm.group(3), mm.group(4)))
    brows = []
    for b, d in bars["bars"].items():
        s = sbars.get(b)
        mdr = md_rows.get(b)
        row = {"bar": b, "relation": d["relation"], "bar_value": d["bar"],
               "script_observed": None if s is None else s["observed"], "mine": d["value"],
               "abs_difference": None if (s is None or d["value"] is None) else abs(s["observed"] - d["value"]),
               "script_met": None if s is None else s["met"], "mine_met": d["met"],
               "mine_distance_to_bar": d["distance_to_bar"], "within_1e-9_of_bar": d["within_1e-9_of_bar"],
               "md_printed": None if mdr is None else mdr[1], "md_met": None if mdr is None else mdr[2]}
        if mdr is not None and d["value"] is not None:
            dec = len(mdr[1].split(".")[1]) if "." in mdr[1] else 0
            row["md_equals_mine_rounded"] = (abs(float(mdr[1]) - round(d["value"], dec)) < 0.5 * 10 ** (-dec - 3))
        if b == "U2":
            row["mine_spread"] = d["spread"]
            row["mine_diff_condition_met"] = d["diff_condition_met"]
        brows.append(row)
        if s is None:
            diffs.append({"item": "bar %s not found in the JSON of the script" % b})
        else:
            if row["abs_difference"] is None or row["abs_difference"] > TOL:
                diffs.append({"item": "bar %s observed" % b, "script": s["observed"], "mine": d["value"]})
            if bool(s["met"]) != bool(d["met"]):
                diffs.append({"item": "bar %s met" % b, "script": s["met"], "mine": d["met"]})
        if mdr is None:
            diffs.append({"item": "bar %s not found in the md of the script" % b})
        else:
            if (mdr[2] == "yes") != bool(d["met"]) or not row.get("md_equals_mine_rounded", False):
                diffs.append({"item": "bar %s in the md" % b, "script": mdr, "mine": [d["value"], d["met"]]})
    out["bars"] = brows

    # ---------------- informative and verdict ----------------
    vm = bars["verdict"]
    mv = re.search(r"\*\*Verdict of the set: ([a-z ]+)\.\*\*", md)
    v = {"script_json": js["verdict"]["set"], "script_md": mv.group(1) if mv else None, "mine": vm["set"],
         "script_informative": js["informative"]["set"], "mine_informative": not vm["uninformative_reasons"],
         "script_why_not": js["informative"]["why_not"], "mine_why_not": vm["uninformative_reasons"],
         "script_number_of_reasons": len(js["informative"]["why_not"]),
         "mine_number_of_reasons": len(vm["uninformative_reasons"])}
    if js["verdict"]["set"] != vm["set"] or (mv and mv.group(1) != vm["set"]):
        diffs.append({"item": "verdict of the set", "script": [js["verdict"]["set"], v["script_md"]], "mine": vm["set"]})
    if v["script_number_of_reasons"] != v["mine_number_of_reasons"]:
        diffs.append({"item": "number of reasons for uninformative", "script": js["informative"]["why_not"],
                      "mine": vm["uninformative_reasons"]})
    if name == "A":
        v["orbit_level_script"] = js["orbit_level"].get("verdict")
        v["orbit_level_script_informative"] = js["orbit_level"].get("informative")
        v["orbit_level_mine"] = vm["orbit_level"]
        if v["orbit_level_script"] != v["orbit_level_mine"]:
            diffs.append({"item": "orbit-level verdict of A", "script": v["orbit_level_script"], "mine": v["orbit_level_mine"]})
    out["verdict"] = v

    # ---------------- checksums of the script's inputs as its report prints them ----------------
    out["checksums"] = {
        "predictions.csv_mine": bars["files"]["predictions.csv"],
        "predictions.csv_in_report_json": js["inputs"]["predictions_sha256"],
        "orbit_table.csv_now": rb.sha256_of(os.path.join(run, "orbit_table.csv")),
        "orbit_table.csv_in_report_json": js["inputs"]["orbit_table_sha256"],
        "share_curves.csv_now": rb.sha256_of(os.path.join(run, "share_curves.csv")),
        "share_curves.csv_in_report_json": js["inputs"]["share_curves_sha256"],
        "analysis_md_now": rb.sha256_of(os.path.join(run, "analysis", "r3_analysis_%s.md" % name)),
        "analysis_json_now": rb.sha256_of(os.path.join(run, "analysis", "r3_analysis_%s.json" % name)),
        "neighbours.jsonl_mine": bars["files"]["neighbours.jsonl"],
        "neighbours_long.jsonl_mine": bars["files"].get("neighbours_long.jsonl"),
    }
    return out


def logbook_entries(root):
    text = open(os.path.join(root, "LOGBOOK.md")).read()
    i20 = text.find("entry 20:")
    i21 = text.find("entry 21:")
    i22 = text.find("entry 22:")
    e20 = text[i20:i21]
    e21 = text[i21:(i22 if i22 > 0 else len(text))]
    return e20, e21


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--pass-dir", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    root = os.path.abspath(a.root)
    os.makedirs(a.out, exist_ok=True)
    res = {"pass_dir": os.path.abspath(a.pass_dir), "sets": {}}
    e20, e21 = logbook_entries(root)
    for s in SETS:
        r = compare_set(s, root, a.pass_dir)
        c = r["checksums"]
        c["predictions.csv_in_LOGBOOK_entry_20"] = c["predictions.csv_mine"] in e20
        c["predictions.csv_equals_report"] = c["predictions.csv_mine"] == c["predictions.csv_in_report_json"]
        c["neighbours.jsonl_in_LOGBOOK_entry_21"] = c["neighbours.jsonl_mine"] in e21
        if c["neighbours_long.jsonl_mine"]:
            c["neighbours_long.jsonl_in_LOGBOOK_entry_21"] = c["neighbours_long.jsonl_mine"] in e21
        c["orbit_table.csv_in_LOGBOOK_entry_21"] = c["orbit_table.csv_now"] in e21
        c["orbit_table.csv_equals_report"] = c["orbit_table.csv_now"] == c["orbit_table.csv_in_report_json"]
        c["share_curves.csv_equals_report"] = c["share_curves.csv_now"] == c["share_curves.csv_in_report_json"]
        c["analysis_md_in_LOGBOOK_entry_21"] = c["analysis_md_now"] in e21
        c["analysis_json_in_LOGBOOK_entry_21"] = c["analysis_json_now"] in e21
        for k, v in c.items():
            if isinstance(v, bool) and not v:
                r["differences"].append({"item": "checksum check " + k, "value": v})
        res["sets"][s] = r
    # overall conclusion
    con = json.load(open(os.path.join(root, "results", "110_round3_test", "test_run", "r3_conclusion.json")))
    summ = json.load(open(os.path.join(a.pass_dir, "summary.json")))
    mine_v = {"A": summ["A"]["verdict"]["set"], "A-orbit": summ["A"]["verdict"]["orbit_level"],
              "D": summ["D"]["verdict"]["set"], "C2": summ["C2"]["verdict"]["set"],
              "L": summ["L"]["verdict"]["set"], "H": summ["H"]["verdict"]["set"], "U": summ["U"]["verdict"]["set"]}
    res["conclusion"] = {"script_verdicts": con["verdicts"], "mine_verdicts": mine_v,
                         "verdicts_equal": con["verdicts"] == mine_v,
                         "script_pattern": con["pattern"], "mine_pattern": summ.get("pattern"),
                         "pattern_equal": con["pattern"] == summ.get("pattern"),
                         "r3_conclusion.json_sha256_in_LOGBOOK_entry_21":
                             rb.sha256_of(os.path.join(root, "results", "110_round3_test", "test_run", "r3_conclusion.json")) in e21,
                         "r3_conclusion.md_sha256_in_LOGBOOK_entry_21":
                             rb.sha256_of(os.path.join(root, "results", "110_round3_test", "test_run", "r3_conclusion.md")) in e21}
    res["total_differences"] = sum(len(r["differences"]) for r in res["sets"].values()) + \
        (0 if res["conclusion"]["verdicts_equal"] and res["conclusion"]["pattern_equal"] else 1)
    with open(os.path.join(a.out, "comparison.json"), "w") as f:
        json.dump(res, f, indent=1)
        f.write("\n")

    # ---------------- markdown ----------------
    L = []
    w = L.append
    w("# Comparison of pass `%s` with the script's tables and reports" % os.path.basename(os.path.abspath(a.pass_dir)))
    w("")
    w("Written by `experiments/119_round3_recompute/b1_radii_bars/compare_b1.py`. Tolerance 1e-9 (relative for a radius, absolute for a statistic); counts and shares exact.")
    w("")
    w("Total number of differences found: **%d**." % res["total_differences"])
    w("")
    w("## Verdicts")
    w("")
    w("| verdict | script | recomputed | equal |")
    w("|---|---|---|---|")
    for k in ["A", "A-orbit", "D", "C2", "L", "H", "U"]:
        w("| %s | %s | %s | %s |" % (k, con["verdicts"][k], mine_v[k], "yes" if con["verdicts"][k] == mine_v[k] else "NO"))
    w("| pattern | %s | %s | %s |" % (con["pattern"], summ.get("pattern"), "yes" if res["conclusion"]["pattern_equal"] else "NO"))
    w("")
    for s in SETS:
        r = res["sets"][s]
        t = r["orbit_table"]
        w("## Set %s" % s)
        w("")
        w("Radii against `orbit_table.csv`: %d orbits in the table, %d radii compared, largest relative difference %.3g%s, %d bitwise equal; codes compared %d, differ %d; shares compared %d, differ %d; rung counts compared %d, not 32: %d; same orbits in the same order: %s." % (
            t["orbits_in_table"], t["rho50_compared"], t["rho50_max_rel"],
            (" (%s)" % t["rho50_max_rel_orbit"]) if t["rho50_max_rel_orbit"] else "", t["rho50_bitwise_equal"],
            t["codes_compared"], t["codes_differ"], t["shares_compared"], t["shares_differ"],
            t["n_compared"], t["n_differ"], "yes" if t["ids_equal_and_same_order"] else "NO"))
        w("")
        w("Shares against `share_curves.csv`:")
        w("")
        w("| curve | horizon | rows | n differs | regular count differs | share differs | rung value differs | rows whose other categories differ |")
        w("|---|---|---|---|---|---|---|---|")
        for wh in ["final", "half", "long", "long_half"]:
            if wh in r["share_curves"]:
                c = r["share_curves"][wh]
                w("| %s | %s | %d | %d | %d | %d | %d | %d |" % (wh, c["horizon"], c["rows"], c["n_differ"],
                                                               c["n_regular_differ"], c["share_differ"], c["rho_differ"], c["category_rows_differ"]))
        w("")
        if "orbit_table_long" in r:
            lc = r["orbit_table_long"]
            w("Long columns of `orbit_table.csv`: %d orbits; largest relative difference of rho_50 at 8,000 periods %.3g, at 4,000 periods %.3g%s; codes that differ %d." % (
                lc["orbits_compared"], lc["max_rel_8000"], lc["max_rel_4000"],
                (", at 2,000 periods on the long rungs %.3g; orbits whose rungs differ from my plan or from the long file %d" % (lc["max_rel_2000_on_long_rungs"], lc["rungs_long_differ"])) if s == "U" else "",
                lc["codes_differ"]))
            w("")
        tl = r["technical_label_as_the_script_counts_it"]
        w("Neighbours of in-scope orbits: script %s, mine %s. With a technical label as the report of the script counts it (unreliable energy, step limit, failed): script %s, mine %s." % (
            tl["neighbours_in_scope_script"], tl["neighbours_in_scope_mine"], tl["script"],
            tl["mine_energy_unreliable_or_steplimit_or_failed_in_scope"]))
        w("")
        w("| bar | relation | bar value | script (JSON) | recomputed | abs. difference | script met | recomputed met | printed in the md | recomputed minus bar | within 1e-9 of the bar |")
        w("|---|---|---|---|---|---|---|---|---|---|---|")
        for b in r["bars"]:
            w("| %s | %s | %s | %s | %s | %s | %s | %s | %s (%s) | %s | %s |" % (
                b["bar"], b["relation"], b["bar_value"], repr(b["script_observed"]), repr(b["mine"]),
                "%.3g" % b["abs_difference"] if b["abs_difference"] is not None else "-",
                b["script_met"], b["mine_met"], b["md_printed"], b["md_met"],
                "%+.6f" % b["mine_distance_to_bar"] if b["mine_distance_to_bar"] is not None else "-",
                "yes" if b["within_1e-9_of_bar"] else "no"))
        w("")
        w("| statistic or count | script | recomputed | abs. difference | within 1e-9 |")
        w("|---|---|---|---|---|")
        for x in r["statistics"]:
            w("| %s | %s | %s | %s | %s |" % (x["statistic"], repr(x["script"]), repr(x["mine"]),
                                             "%.3g" % x["abs_difference"], "yes" if x["within_1e-9"] else "NO"))
        w("")
        v = r["verdict"]
        w("Verdict of the set: script `%s` (md: `%s`), recomputed `%s`. Informative: script %s, recomputed %s." % (
            v["script_json"], v["script_md"], v["mine"], v["script_informative"], v["mine_informative"]))
        if v["script_why_not"] or v["mine_why_not"]:
            w("Reasons, script: %s. Reasons, recomputed: %s." % ("; ".join(v["script_why_not"]), "; ".join(v["mine_why_not"])))
        if s == "A":
            w("Orbit-level verdict: script `%s`, recomputed `%s`." % (v["orbit_level_script"], v["orbit_level_mine"]))
        w("")
        c = r["checksums"]
        w("Checksums: `neighbours.jsonl` %s (in LOGBOOK entry 21: %s)%s; `predictions.csv` %s (in LOGBOOK entry 20: %s; equals the report: %s); `orbit_table.csv` %s (in entry 21: %s; equals the report: %s); `share_curves.csv` equals the report: %s; report md and JSON checksums in entry 21: %s, %s." % (
            c["neighbours.jsonl_mine"], "yes" if c["neighbours.jsonl_in_LOGBOOK_entry_21"] else "NO",
            ("; `neighbours_long.jsonl` %s (in entry 21: %s)" % (c["neighbours_long.jsonl_mine"], "yes" if c["neighbours_long.jsonl_in_LOGBOOK_entry_21"] else "NO")) if c["neighbours_long.jsonl_mine"] else "",
            c["predictions.csv_mine"], "yes" if c["predictions.csv_in_LOGBOOK_entry_20"] else "NO",
            "yes" if c["predictions.csv_equals_report"] else "NO",
            c["orbit_table.csv_now"], "yes" if c["orbit_table.csv_in_LOGBOOK_entry_21"] else "NO",
            "yes" if c["orbit_table.csv_equals_report"] else "NO", "yes" if c["share_curves.csv_equals_report"] else "NO",
            "yes" if c["analysis_md_in_LOGBOOK_entry_21"] else "NO", "yes" if c["analysis_json_in_LOGBOOK_entry_21"] else "NO"))
        w("")
        if r["differences"]:
            w("Differences in set %s (%d):" % (s, len(r["differences"])))
            w("")
            for d in r["differences"][:40]:
                w("- " + json.dumps(d))
            w("")
        else:
            w("No difference in set %s." % s)
            w("")
    with open(os.path.join(a.out, "comparison.md"), "w") as f:
        f.write("\n".join(L) + "\n")
    print("total differences:", res["total_differences"])
    for s in SETS:
        r = res["sets"][s]
        print(s, "rho50 max rel", r["orbit_table"]["rho50_max_rel"], "differences", len(r["differences"]))


if __name__ == "__main__":
    main()
