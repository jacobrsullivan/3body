"""Experiment 112, step 2: the analysis script against the development numbers of two judges.

DEVELOPMENT PHASE, EXPLORATORY. Four things:
 1. Against experiment 118 (results/118_cap_judge/rule.json, the numbers behind table.md): on the
    seven development sets (opened, R4, pilot2, R3 on its merged ladder, R2b with at least 20
    turns, Lagrange scoring half, hier114) and beside them the Lagrange tuning half, pilot and
    all 55, `r3_analyse.analyse` must give the judge's median x, half width of x, number and
    share of near pairs right for P = PE, comparator C2 = rho_geo, C1 = rho_S2, C0 and PN (and
    for the smaller of both caps, rho_cov x 0.637 and its capped form). Every orbit of a set
    counts, as in the judge's table. The script stops with an error above 1e-9.
 2. Against experiment 106 (results/106_refine_judge/scores.json): the earlier check for
    rho_geo, rho_S2 and four readings on the opened family, R3 and R4.
 3. With the registered scope condition, the full report of each of the six stand-ins (A, D, C2,
    L, H, U) is written to results/112_round3_stats/dev_reports/ (marked as development-phase).
    Set U is rehearsed on the hier114 development orbits, with the 8,000-period second
    measurement of experiment 116 as its registered second measurement. These are development
    values, not test results.
 4. The horizon hypothesis of set D is rehearsed on R3 with 1,000 periods in the place of the
    main horizon and 2,000 in the place of the long one.
Run from the campaign folder (about 1 minute):
    .env/bin/python experiments/112_round3_stats/st02_reproduce.py
"""
from __future__ import annotations

import json
import sys
import time

import st_lib as L

R = L.R
JUDGE_SETS = {"A": "opened", "D": "R3", "C2": "R4"}
QUOTED = {"A": (0.845, 0.799), "D": (0.885, 0.738), "C2": (0.823, 0.885)}     # rho_geo, rho_S2 (experiment 106)
SEVEN = {"opened": ("A", None), "R4": ("C2", None), "pilot2": ("C2p", None), "R3": ("D", None), "R2b": ("R2b", None),
         "lagrange_scoring": ("L", "scoring"), "hier114": ("H", None),
         "lagrange_tuning": ("L", "tuning"), "lagrange_pilot": ("L", "pilot"), "lagrange_all": ("L", "all")}
SEVEN_TITLES = {"opened": "opened", "R4": "R4", "pilot2": "pilot2", "R3": "R3 (merged ladder)", "R2b": "R2b (at least 20 turns)",
                "lagrange_scoring": "Lagrange, scoring half", "hier114": "hier114", "lagrange_tuning": "Lagrange, tuning half (beside the seven)",
                "lagrange_pilot": "Lagrange, pilot (beside the seven)", "lagrange_all": "Lagrange, all 55 (beside the seven)"}
RADII = ["PE", "rho_geo", "rho_S2", "C0", "PN", "PEN", "rho_cov_c", "rho_cov_c_PE"]


def judge118_set(name):
    """(orbits, shares, design key) of one set of the judge's table, every orbit counted."""
    key, half = SEVEN[name]
    o, s = L.stand_in(key, with_unstable=False)
    if half and half != "all":
        o = o[o["half"] == half].reset_index(drop=True)
        s = s[s["orbit"].isin(o["orbit"])].reset_index(drop=True)
    dkey = "C2" if key == "C2p" else "D" if key == "R2b" else key
    d = L.dev_design(key if key in ("L", "H") else key, min_neighbours_share=0.0, min_in_scope=3, c3=None)
    d.pop("second_measurement", None)
    return L.all_stable_as_scope(o), s, dkey, d


def main():
    t0 = time.time()
    print("DEVELOPMENT PHASE, EXPLORATORY: the analysis script on development stand-ins; nothing here is a test.")
    out = {"status": "DEVELOPMENT PHASE, exploratory", "sets": {}}
    rep = L.OUT / "dev_reports"
    md = ["# Experiment 112: the analysis script against the judges' development numbers (DEVELOPMENT PHASE, EXPLORATORY)", "",
          "Written by `experiments/112_round3_stats/st02_reproduce.py`. Nothing here is a test result.", "",
          "## 1. Against experiment 118 (`results/118_cap_judge/rule.json`, the numbers behind `table.md`)", "",
          "Every orbit of a set counts, as in the judge's table. Each cell: median x / half width of x / near pairs right (share), from `experiments/110_round3_test/r3_analyse.py`. "
          "x = log10(measured rho_50 / predicted radius). P = PE = min(rho_geo, 1.41 / E_perp); comparator C2 = rho_geo; C1 = rho_S2; C0 = one refitted radius; PN = min(rho_geo, 5.12 x N3).", "",
          "| set | orbits | near pairs | P = PE | comparator C2 = rho_geo | C1 = rho_S2 | C0 | PN | largest difference to the judge over the eight radii |", "|---|---|---|---|---|---|---|---|---|"]
    rule = json.loads((L.R118 / "rule.json").read_text())["table"]
    worst118, n118 = 0.0, 0
    out["against_experiment_118"] = {}
    for name in SEVEN:
        o, s, dkey, d = judge118_set(name)
        res = R.analyse(o, s, dkey, design=d, n_boot=200, n_perm=20, horizon_periods=2000)
        c = res["candidates"]
        e, wset = {}, 0.0
        for cand in RADII:
            j = rule[name][cand]
            got = {"median_x": c[cand]["median_x"], "half_width": c[cand]["half_width_x"], "near_right": c[cand]["near_right"], "share_right": c[cand]["near_accuracy"]}
            diff = {k: abs(float(got[k]) - float(j[k])) for k in got}
            assert res["counts"]["near_pairs_in_scope"] == j["near_pairs"] and res["counts"]["in_scope_scored"] == j["orbits"]
            wset = max(wset, max(diff.values()))
            n118 += len(diff)
            e[cand] = {"r3_analyse": got, "judge": {k: j[k] for k in got}, "largest_difference": max(diff.values())}
        worst118 = max(worst118, wset)
        out["against_experiment_118"][name] = e

        def cell(cand):
            v = c[cand]
            return f"{L.fmt(v['median_x'], 2, True)} / {L.fmt(v['half_width_x'], 2)} / {v['near_right']} of {res['counts']['near_pairs_in_scope']} ({L.fmt(v['near_accuracy'])})"
        md.append(f"| {SEVEN_TITLES[name]} | {res['counts']['in_scope_scored']} | {res['counts']['near_pairs_in_scope']} | " + " | ".join(cell(k) for k in ["PE", "rho_geo", "rho_S2", "C0", "PN"]) + f" | {wset:.1e} |")
    out["against_experiment_118"]["numbers_compared"] = n118
    out["against_experiment_118"]["largest_absolute_difference"] = worst118
    seven = ["opened", "R4", "pilot2", "R3", "R2b", "lagrange_scoring", "hier114"]
    means = {cand: sum(out["against_experiment_118"][n][cand]["r3_analyse"]["share_right"] for n in seven) / 7 for cand in RADII}
    out["against_experiment_118"]["mean_share_over_the_seven_sets"] = means
    md += ["", f"{n118} numbers compared (ten sets, eight radii, four quantities): largest absolute difference {worst118:.1e}. "
           f"Mean share of near pairs right over the seven sets: PE {means['PE']:.3f}, PN {means['PN']:.3f}, rho_geo {means['rho_geo']:.3f}, rho_S2 {means['rho_S2']:.3f} (judge: 0.820, 0.814, 0.805, 0.776).", ""]
    assert worst118 < 1e-9, worst118

    # ---- 2. against experiment 106 -------------------------------------------------------------
    scores = json.loads((L.JUDGE / "scores.json").read_text())["labels"]["v2"]
    md += ["## 2. Against experiment 106 (`results/106_refine_judge/scores.json`, label v2)", "",
           "| stand-in for | development set | quantity | r3_analyse | judge | difference |", "|---|---|---|---|---|---|"]
    worst, n106 = 0.0, 0
    for name, dev in JUDGE_SETS.items():
        o, s = L.stand_in(name, with_unstable=False)
        res = R.analyse(L.all_stable_as_scope(o), s, name, design=L.dev_design(name), n_boot=2000, n_perm=200, horizon_periods=2000)
        c = res["candidates"]
        rows = []
        for cand in ["rho_geo", "rho_S2", "rho_cov_c", "rho_self", "aLb", "rho_geo_K1", "rho_first_prim"]:
            j = scores[cand]["sets"][dev]
            rows += [(f"share of near pairs right, {cand}", c[cand]["near_accuracy"], j["near_acc"]),
                     (f"median x, {cand}", c[cand]["median_x"], j["median"]),
                     (f"half width of x, {cand}", c[cand]["half_width_x"], j["half_width"]),
                     (f"rank correlation over all orbits, {cand}", c[cand]["spearman_all"], j["spearman_all"])]
        rows.append(("near pairs", res["counts"]["near_pairs_in_scope"], scores["rho_geo"]["sets"][dev]["near_pairs"]))
        rows.append(("near pairs right, rho_geo", c["rho_geo"]["near_right"], scores["rho_geo"]["sets"][dev]["near_right"]))
        rows.append(("share of near pairs right, one refitted radius", c["C0"]["near_accuracy"], scores["single_radius_refit_per_set"][dev]["near_acc"]))
        e = {}
        for what, a, b in rows:
            dd = float(a) - float(b)
            worst = max(worst, abs(dd))
            n106 += 1
            e[what] = {"r3_analyse": float(a), "judge": float(b), "difference": dd}
            if "rho_geo" in what or "rho_S2" in what or "one refitted" in what or what == "near pairs":
                md.append(f"| {name} | {dev} | {what} | {L.fmt(float(a), 4)} | {L.fmt(float(b), 4)} | {dd:+.1e} |")
        assert round(c["rho_geo"]["near_accuracy"], 3) == QUOTED[name][0] and round(c["rho_S2"]["near_accuracy"], 3) == QUOTED[name][1]
        assert c["PE"]["near_right"] == c["rho_geo"]["near_right"] and c["PE"]["median_x"] == c["rho_geo"]["median_x"]      # the cap binds on no catalogue development orbit
        out["sets"][name] = e
        R.write_report(res, rep, development=True, tag="dev_all_linearly_stable")
    out["against_experiment_106"] = {"numbers_compared": n106, "largest_absolute_difference": worst}
    md += ["", f"{n106} numbers compared (the table shows those of rho_geo, rho_S2 and the refitted radius): largest absolute difference {worst:.1e}. On these three sets P = PE gives the numbers of rho_geo: the cap binds on no catalogue development orbit.", ""]
    assert worst < 5e-4, worst

    # ---- 3. registered scope: the development values of every registered statistic --------------
    md += ["## 3. With the registered scope condition: the six stand-ins (development values; not test results)", "",
           "| stand-in for | development orbits | in scope | share of near pairs right P / C1 / comparator C2 / C0 / C3 | P minus C0 [95 %, orbits] | median x of P [95 %, orbits] | half width of x of P | spread of the radii (decades) | bars of the set on development data | verdict line printed |", "|---|---|---|---|---|---|---|---|---|---|"]
    half = L.share_table("R3", "half")
    names = {"A": "opened family (417 sampled orbits)", "D": "R3", "C2": "R4", "L": "Lagrange development set", "H": "hier114 development set", "U": "hier114 development set standing in for hpro114"}
    for name in ["A", "D", "C2", "L", "H", "U"]:
        o, s = L.stand_in(name)
        kw, extra = {}, {}
        if name in ("L", "H", "U"):
            extra = dict(min_neighbours_share=0.0)
        if name == "U":
            kw = dict(shares_long=L.hier_long())
            extra["second_measurement"] = dict(R.REGISTERED["U"]["second_measurement"], planned_orbits=8)
        if name == "D":
            # rehearsal of the horizon code path: 1,000 periods as "main", 2,000 as "long"
            res_h = R.analyse(o, half, name, shares_long=s, design=L.dev_design(name, horizon={"main": 1000, "long": 2000, "min_pairs": 10}), n_boot=2000, n_perm=200)
            out["horizon_rehearsal_R3_1000_to_2000"] = res_h["horizon"]
            R.write_report(res_h, rep, development=True, tag="dev_horizon_rehearsal_1000_as_main")
        res = R.analyse(o, s, name, design=L.dev_design(name, **extra), horizon_periods=2000, **kw)
        pj, pm = R.write_report(res, rep, development=True, tag="dev_in_scope")
        c, p = res["candidates"], res["paired"]
        bars = "; ".join(f"{b['id']} {'met' if b['met'] else 'not met'} ({L.fmt(b['observed'], 3, b['statistic'].startswith('diff'))})" for b in res["bars"])
        if res.get("orbit_level", {}).get("bar"):
            b = res["orbit_level"]["bar"]
            bars += f"; {b['id']} {'met' if b['met'] else 'not met'} ({L.fmt(b['observed'], 3)})"
        md.append(f"| {name} | {names[name]} | {res['counts']['in_scope_scored']} | " + " / ".join(L.fmt(c[k]["near_accuracy"]) for k in ["PE", "rho_S2", "rho_geo", "C0", "C3"]) + " | "
                  f"{L.fmt(p['P_minus_C0']['difference'], 3, True)} {R._ci(p['P_minus_C0']['ci_orbits'], 3, True)} | "
                  f"{L.fmt(c['PE']['median_x'], 3, True)} {R._ci(c['PE']['median_x_ci_orbits'], 3, True)} | {L.fmt(c['PE']['half_width_x'])} | {L.fmt(res['bar_statistics']['spread_log10_rho50'], 2)} | {bars} | {res['verdict']['set']} |")
        out["sets"].setdefault(name, {})["in_scope"] = {"n": res["counts"]["in_scope_scored"], "bar_statistics": res["bar_statistics"], "paired": p,
                                                        "verdict": res["verdict"]["set"], "sentence": res["verdict"]["sentence"], "strata": res.get("strata"),
                                                        "second_measurement": res.get("second_measurement"), "report": str(pm.relative_to(L.ROOT))}
    md += ["", "The stand-ins have fewer in-scope orbits than the registered minimum (R3: 26, R4: 42, Lagrange 55, hier114 53 against a planned 64 to 96); for these development runs the minimum was lowered so that the script prints every table. "
           "The verdict words are what the script prints on development orbits; they are not test results. Full reports: `results/112_round3_stats/dev_reports/`.", ""]
    h = out["horizon_rehearsal_R3_1000_to_2000"]
    md += ["## 4. Rehearsal of the horizon hypothesis (R3; 1,000 periods as the main horizon, 2,000 as the long one)", "", f"Verdict printed: {h['verdict']}. {h.get('sentence', '')}", ""]
    sm = out["sets"]["U"]["in_scope"]["second_measurement"]
    md += ["## 5. Rehearsal of the second measurement of set U (hier114 development orbits, experiment 116)", "",
           f"{sm['in_scope_orbits_with_a_long_curve']} orbits with a curve at 8,000 periods, {sm['orbits_scored']} scored; median change of log10 rho_50 {sm['median_change_log10_rho50']:+.4f} (experiment 116 reports -0.0248); passed: {sm['passed']}.", ""]
    assert abs(sm["median_change_log10_rho50"] - (-0.02478797037447454)) < 1e-9

    # ---- command line on the stand-in files ------------------------------------------------------
    si = L.OUT / "standins"
    if (si / "C2_orbits.parquet").exists():
        import contextlib
        import io
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = R.main(["--set", "A", "--orbits", str(si / "A_orbits.parquet"), "--shares", str(si / "A_shares.parquet"),
                         "--out", str(rep / "command_line_check"), "--development", "--boot", "2000"])
        got = json.loads((rep / "command_line_check" / "r3_analysis_A.json").read_text())
        out["command_line_check"] = {"returncode": rc, "verdict": got["verdict"]["set"], "in_scope_scored": got["counts"]["in_scope_scored"], "console": buf.getvalue().strip().splitlines()}
        md += ["## 6. Command line", "", f"`r3_analyse.py --set A --orbits standins/A_orbits.parquet --shares standins/A_shares.parquet --out dev_reports/command_line_check --development` returned {rc}; "
               f"{got['counts']['in_scope_scored']} in-scope orbits scored (registered minimum 90), verdict line on development data: {got['verdict']['set']}. The run through the pipeline's own tables is step 6 (`st06_end_to_end.py`).", ""]
    out["seconds"] = round(time.time() - t0, 1)
    L.dump(out, L.OUT / "reproduce.json")
    (L.OUT / "reproduce.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    print("seconds", out["seconds"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
