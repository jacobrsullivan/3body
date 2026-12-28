#!/usr/bin/env python
"""E3. How far the predicted radius P depends on the basis of the reduced normal space.

EXPLORATORY.  Nothing here was registered before the test; nothing here is a verdict or
changes one.  The registered P is the number of the frozen code; the verdicts are those of
the frozen script.

Background (LOGBOOK.md entry 22, point 1; recompute/v_check/REPORT.md section 6): the 128
directions of the cloud behind rho_geo and E_perp are fixed in the coordinates of a basis
of a four-dimensional space, and the frozen basis function returns a basis that rounding
decides.  Another basis of the same space is another cloud of directions.

Input: the checker's file (agent c's unchanged first-pass code run on all 512 in-scope
orbits), which holds per orbit two variants:
  "own"     another basis of the same space, everything else from the protocol text
  "frozen"  the frozen basis function, phase times computed from the protocol text
and the orbit tables (registered P, rho_geo, E_perp, the cap flag, and the registered
dense-cloud readings P_dense, rho_geo_dense, E_perp_dense).  Nothing is integrated here.

The bar statistics are recomputed with the other radii in the place of column P, as the
checker did (measured radii unchanged); xcommon.set_statistics reproduces the frozen
report's bar statistics and the checker's own numbers (asserted below).

Writes, under results/110_round3_test/exploratory/:
  e3_basis_per_orbit.csv   one row per in-scope orbit (holds orbit ids)
  e3_summary.json          every number of the tables
  e3_tables.md             the tables, without orbit ids
"""
import json
import math

import numpy as np
import pandas as pd

import xcommon as xc


def dist(d):
    d = np.asarray(d, dtype=float)
    rel = np.abs(10.0 ** d - 1.0)
    k = int(np.argmax(np.abs(d)))
    return {"n": int(len(d)), "median_log10_ratio": float(np.median(d)),
            "p16_log10_ratio": float(np.percentile(d, 16)), "p84_log10_ratio": float(np.percentile(d, 84)),
            "half_width_log10_ratio": float(xc.half_width(d)),
            "largest_log10_ratio_in_size": float(d[k]), "largest_relative_difference": float(10.0 ** d[k] - 1.0),
            "median_abs_log10_ratio": float(np.median(np.abs(d))),
            "orbits_outside_1_percent": int((rel > 0.01).sum()), "orbits_outside_5_percent": int((rel > 0.05).sum()),
            "orbits_outside_10_percent": int((rel > 0.10).sum())}


def cell(e):
    return "%s; %s to %s; %s (%+.1f %%)" % (xc.sgn(e["median_log10_ratio"], 4), xc.sgn(e["p16_log10_ratio"], 4),
                                           xc.sgn(e["p84_log10_ratio"], 4), xc.sgn(e["largest_log10_ratio_in_size"], 4),
                                           100.0 * e["largest_relative_difference"])


def main():
    vals = xc.checker_values()
    with open(xc.CHECKER_BARS) as f:
        chk = json.load(f)
    summ = {"what": "EXPLORATORY; decides nothing and changes no verdict. Basis dependence of P.",
            "source_of_the_other_basis": "results/110_round3_test/recompute/v_check/first_pass_code_of_agent_c_on_all_in_scope_orbits.jsonl",
            "sets": {}}
    per_orbit = []
    stats = {"registered": {}, "other_basis": {}, "frozen_basis_function_text_times": {}, "registered_dense_reading": {}}
    flips = {}
    for s in xc.SETS:
        tab = xc.orbit_table(s)
        rep = xc.report_json(s)
        ins = tab[(tab["in_scope"] == 1) & (tab["complete"] == 1)].reset_index(drop=True)
        assert set(ins["orbit_id"]) == set(vals[s].keys()), s
        own = {o: vals[s][o]["variants"]["own"] for o in ins["orbit_id"]}
        fro = {o: vals[s][o]["variants"]["frozen"] for o in ins["orbit_id"]}
        g = lambda dd, k: np.array([dd[o][k] for o in ins["orbit_id"]], dtype=float)  # noqa: E731
        reg = {k: ins[k].to_numpy(float) for k in ("P", "rho_geo", "E_perp", "P_dense", "rho_geo_dense", "E_perp_dense")}
        blk = {"in_scope_orbits": int(len(ins))}
        for q in ("P", "rho_geo", "E_perp"):
            blk["other_basis_over_registered_" + q] = dist(np.log10(g(own, q) / reg[q]))
            blk["frozen_basis_function_text_times_over_registered_" + q] = dist(np.log10(g(fro, q) / reg[q]))
            blk["registered_dense_over_registered_" + q] = dist(np.log10(reg[q + "_dense"] / reg[q]))
            blk["other_basis_over_registered_dense_" + q] = dist(np.log10(g(own, q) / reg[q + "_dense"]))
        cap_reg = ins["PE_binds"].to_numpy(int) == 1
        cap_own = np.array([bool(own[o]["cap_binds"]) for o in ins["orbit_id"]])
        cap_dense = (1.41 / reg["E_perp_dense"]) < reg["rho_geo_dense"]
        blk["cap_binds"] = {"registered": int(cap_reg.sum()), "other_basis": int(cap_own.sum()),
                            "flag_changes_other_basis": int((cap_reg != cap_own).sum()),
                            "registered_dense_reading": int(cap_dense.sum()),
                            "flag_changes_dense_reading": int((cap_reg != cap_dense).sum())}
        a = np.log10(g(own, "P") / reg["P"]); b = np.log10(reg["P_dense"] / reg["P"])
        blk["P_three_way"] = {
            "rms_log10_other_basis_over_registered": float(np.sqrt(np.mean(a ** 2))),
            "rms_log10_dense_over_registered": float(np.sqrt(np.mean(b ** 2))),
            "rms_log10_other_basis_over_dense": float(np.sqrt(np.mean((a - b) ** 2))),
            "correlation_of_the_two_differences_from_the_registered_P": float(np.corrcoef(a, b)[0, 1]) if np.std(a) > 0 and np.std(b) > 0 else None,
            "orbits_where_other_basis_is_nearer_the_dense_reading_than_the_registered_P_is": int((np.abs(a - b) < np.abs(b)).sum())}
        # the basis-free quantities, as a check that the space is the same
        blk["basis_free_check"] = {
            "kappa_exact_largest_relative_difference": float(np.max(np.abs(g(own, "kappa_exact") / ins["kappa_exact"].to_numpy(float) - 1))),
            "rho_S2_largest_relative_difference": float(np.max(np.abs(g(own, "rho_S2") / ins["rho_S2"].to_numpy(float) - 1)))}
        summ["sets"][s] = blk

        st_reg = xc.set_statistics(s, None, tab, rep)
        st_own = xc.set_statistics(s, {o: own[o]["P"] for o in own}, tab, rep)
        st_fro = xc.set_statistics(s, {o: fro[o]["P"] for o in fro}, tab, rep)
        st_den = xc.set_statistics(s, dict(zip(ins["orbit_id"], reg["P_dense"])), tab, rep)
        stats["registered"][s] = st_reg; stats["other_basis"][s] = st_own
        stats["frozen_basis_function_text_times"][s] = st_fro; stats["registered_dense_reading"][s] = st_den
        # near pairs whose decision changes with the basis
        rungs = np.asarray(rep["rungs"], float)[None, :]
        near = xc.near_mask(rep["rungs"], ins["rho50_v2_final"].to_numpy(float))
        dec_reg = rungs <= reg["P"][:, None]; dec_own = rungs <= g(own, "P")[:, None]
        flips[s] = {"near_pairs": int(near.sum()), "near_pairs_with_another_decision": int(((dec_reg != dec_own) & near).sum()),
                    "orbits_with_such_a_pair": int((((dec_reg != dec_own) & near).sum(axis=1) > 0).sum()),
                    "near_right_registered": st_reg["near_right_P"], "near_right_other_basis": st_own["near_right_P"]}
        for i, o in enumerate(ins["orbit_id"]):
            per_orbit.append({
                "set": s, "orbit_id": o, "rho50": ins.loc[i, "rho50_v2_final"], "rho50_code": int(ins.loc[i, "rho50_code_v2_final"]),
                "P_registered": reg["P"][i], "P_other_basis": own[o]["P"], "P_frozen_basis_function_text_times": fro[o]["P"],
                "P_dense_registered_reading": reg["P_dense"][i],
                "rho_geo_registered": reg["rho_geo"][i], "rho_geo_other_basis": own[o]["rho_geo"], "rho_geo_dense_registered_reading": reg["rho_geo_dense"][i],
                "E_perp_registered": reg["E_perp"][i], "E_perp_other_basis": own[o]["E_perp"], "E_perp_dense_registered_reading": reg["E_perp_dense"][i],
                "cap_binds_registered": int(cap_reg[i]), "cap_binds_other_basis": int(cap_own[i]),
                "log10_P_other_basis_over_registered": float(a[i]), "log10_P_dense_over_registered": float(b[i]),
                "x_registered": (math.log10(ins.loc[i, "rho50_v2_final"] / reg["P"][i]) if ins.loc[i, "rho50_code_v2_final"] == 0 else ""),
                "x_other_basis": (math.log10(ins.loc[i, "rho50_v2_final"] / own[o]["P"]) if ins.loc[i, "rho50_code_v2_final"] == 0 else "")})
    pd.DataFrame(per_orbit).to_csv(xc.OUT + "/e3_basis_per_orbit.csv", index=False)

    # checks against the frozen report and against the checker
    bars = {k: xc.bars_of(v) for k, v in stats.items()}
    for r_, o_ in zip(bars["registered"], bars["other_basis"]):
        s, name = r_["set"], r_["bar"]
        assert abs(r_["value"] - chk["sets"][s]["registered_P"]["bars"][name]) < 1e-12, name
        assert abs(o_["value"] - chk["sets"][s]["P_of_variant_own"]["bars"][name]) < 1e-12, name
        assert r_["on_the_side_met"] == chk["sets"][s]["registered_P"]["met"][name]
        assert o_["on_the_side_met"] == chk["sets"][s]["P_of_variant_own"]["met"][name]
    for s in xc.SETS:
        bs = xc.report_json(s)["bar_statistics"]
        assert abs(stats["registered"][s]["median_x"] - bs["median_x_P"]) < 1e-12
        assert abs(stats["registered"][s]["diff_P_C0"] - bs["diff_P_C0"]) < 1e-12
        oc = xc.report_json(s)["other_candidates_against_the_same_bars"]["PE_dense"]
        for d_ in bars["registered_dense_reading"]:
            if d_["set"] == s:
                assert abs(d_["value"] - oc[d_["bar"]]["observed"]) < 1e-12, (s, d_["bar"])
    summ["checks"] = "bar statistics with the registered P equal those of the frozen reports; with the other basis those of the checker (v6_other_basis.json); with the dense reading those of the frozen reports (block other_candidates_against_the_same_bars); all to 1e-12"

    verd = xc.load_verdicts()["verdicts"]
    md = []
    # table 1: distributions
    for q, tag in (("P", "e3_dist_P"), ("rho_geo", "e3_dist_rho_geo"), ("E_perp", "e3_dist_E_perp")):
        t = []
        for s in xc.SETS:
            b = summ["sets"][s]; e = b["other_basis_over_registered_" + q]
            t.append(["%s%s" % (s, " (uninformative; no verdict attaches)" if s == "U" else ""), b["in_scope_orbits"],
                      xc.sgn(e["median_log10_ratio"], 4), "%s to %s" % (xc.sgn(e["p16_log10_ratio"], 4), xc.sgn(e["p84_log10_ratio"], 4)),
                      "%s (%+.1f %%)" % (xc.sgn(e["largest_log10_ratio_in_size"], 4), 100 * e["largest_relative_difference"]),
                      e["orbits_outside_5_percent"], e["orbits_outside_10_percent"]])
        md.append("<!-- %s -->\n" % tag + xc.md_table(
            ["Set", "In-scope orbits", "log10(%s with another basis / registered %s): median" % (q, q), "16 % to 84 % range",
             "largest in size (as a relative difference)", "Orbits outside 5 %", "Orbits outside 10 %"], t))
    # table 2: cap flags
    t = []
    for s in xc.SETS:
        c = summ["sets"][s]["cap_binds"]
        t.append([s, summ["sets"][s]["in_scope_orbits"], c["registered"], c["other_basis"], c["flag_changes_other_basis"],
                  c["registered_dense_reading"], c["flag_changes_dense_reading"]])
    md.append("<!-- e3_cap -->\n" + xc.md_table(
        ["Set", "In-scope orbits", "Cap binds, registered", "Cap binds, another basis", "Orbits where the flag changes",
         "Cap binds, registered dense reading", "Orbits where that flag differs from the registered one"], t))
    # table 3: against the dense reading
    t = []
    for s in xc.SETS:
        b = summ["sets"][s]; w = b["P_three_way"]
        d1 = b["registered_dense_over_registered_P"]; d2 = b["other_basis_over_registered_dense_P"]; d0 = b["other_basis_over_registered_P"]
        t.append([s, "%.4f" % d0["median_abs_log10_ratio"], "%.4f" % d1["median_abs_log10_ratio"], "%.4f" % d2["median_abs_log10_ratio"],
                  "%.4f" % w["rms_log10_other_basis_over_registered"], "%.4f" % w["rms_log10_dense_over_registered"],
                  "%.4f" % w["rms_log10_other_basis_over_dense"],
                  "%+.1f %%" % (100 * d1["largest_relative_difference"]),
                  "%d of %d" % (w["orbits_where_other_basis_is_nearer_the_dense_reading_than_the_registered_P_is"], b["in_scope_orbits"]),
                  ("%+.2f" % w["correlation_of_the_two_differences_from_the_registered_P"]) if w["correlation_of_the_two_differences_from_the_registered_P"] is not None else "-"])
    md.append("<!-- e3_dense -->\n" + xc.md_table(
        ["Set", "Median size of log10(P other basis / registered P)", "of log10(P_dense / registered P)", "of log10(P other basis / P_dense)",
         "Root mean square: other basis against registered", "dense against registered", "other basis against dense",
         "Largest relative difference of P_dense from the registered P",
         "Orbits where the other-basis P is nearer P_dense than the registered P is",
         "Correlation, over the orbits, of the two differences from the registered P"], t))
    # table 4: bars
    t = []
    summ["bars"] = []
    for r_, o_, d_, f_ in zip(bars["registered"], bars["other_basis"], bars["registered_dense_reading"], bars["frozen_basis_function_text_times"]):
        # Wording.  Registered column: "met" / "not met" is the outcome of the bar in the test.
        # Exploratory column: no verdict word; it says only on which side of the bar value the
        # number lies, relative to the registered one.  Set U is uninformative: its two numbers
        # are printed with the words "no verdict attaches" and nothing else, and no distance
        # from the bar value is printed for them.
        is_u = r_["set"] == "U"
        same = r_["on_the_side_met"] == o_["on_the_side_met"]
        if is_u:
            reg_cell = "%.4f; no verdict attaches" % r_["value"]
            own_cell = "%.4f; no verdict attaches" % o_["value"]
        else:
            reg_cell = "%.4f (%s)" % (r_["value"], "met" if r_["on_the_side_met"] else "not met")
            own_cell = "%.4f (%s)" % (o_["value"], "same side of the bar value as the registered value" if same
                                      else "other side of the bar value")
        margin = (r_["value"] - r_["threshold"]) if r_["sense"] == ">=" else (r_["threshold"] - r_["value"])
        e = {"bar": r_["bar"], "set": r_["set"], "verdict_of_the_set": verd[r_["set"]], "statistic": r_["statistic"],
             "sense": r_["sense"], "threshold": r_["threshold"],
             "registered_P": r_["value"], "other_basis_P": o_["value"], "registered_dense_reading": d_["value"],
             "frozen_basis_function_text_times": f_["value"],
             "change_other_basis_minus_registered": o_["value"] - r_["value"],
             "distance_of_the_registered_value_inside_its_bar": None if is_u else margin,
             "same_side_of_the_bar_with_the_other_basis": r_["on_the_side_met"] == o_["on_the_side_met"],
             "same_side_of_the_bar_with_the_dense_reading": r_["on_the_side_met"] == d_["on_the_side_met"]}
        summ["bars"].append(e)
        t.append([r_["bar"], r_["set"], "%s %s %g" % (r_["statistic"], "at least" if r_["sense"] == ">=" else "at most", r_["threshold"]),
                  reg_cell, own_cell,
                  xc.sgn(o_["value"] - r_["value"], 4), "%.4f" % d_["value"], "-" if is_u else xc.sgn(margin, 4)])
    md.append("<!-- e3_bars -->\n" + xc.md_table(
        ["Bar", "Set", "Statistic and threshold", "With the registered P (the test)", "With P of another basis (exploratory)",
         "Change", "With the registered dense reading P_dense (frozen report; no bar)",
         "Distance of the registered value from its bar value, on the side where the bar is met (not given for set U)"], t))
    # table 5: near pairs that change
    t = []
    for s in xc.SETS:
        f = flips[s]
        t.append([s, f["near_pairs"], f["near_pairs_with_another_decision"], f["orbits_with_such_a_pair"],
                  f["near_right_registered"], f["near_right_other_basis"],
                  stats["registered"][s]["near_right_C0"]])
    md.append("<!-- e3_pairs -->\n" + xc.md_table(
        ["Set", "Near pairs", "Near pairs on which the rule says something else with the other basis", "Orbits that hold such a pair",
         "Near pairs right, registered P", "Near pairs right, P of another basis", "Near pairs right, one refitted radius (C0)"], t))
    summ["near_pairs"] = flips
    allP = pd.DataFrame(per_orbit)
    summ["all_512"] = {"other_basis_over_registered_P": dist(allP["log10_P_other_basis_over_registered"]),
                       "registered_dense_over_registered_P": dist(allP["log10_P_dense_over_registered"])}
    # rough size of a cloud for 0.5 % (0.00217 decades), IF the two clouds of the frozen code
    # differ by sampling alone and IF the error falls with the square root of the number of
    # directions; neither was checked.  error(128)^2 + error(512)^2 = rms^2, error(512) = error(128) / 2.
    target = math.log10(1.005)
    summ["rough_cloud_size_for_half_a_percent_unchecked_assumptions"] = {
        s: int(round(128 * ((summ["sets"][s]["P_three_way"]["rms_log10_dense_over_registered"] / math.sqrt(1.25)) / target) ** 2))
        for s in xc.SETS}
    summ["same_orbit_has_the_largest_difference_of_both_kinds"] = bool(
        allP["log10_P_other_basis_over_registered"].abs().idxmax() == allP["log10_P_dense_over_registered"].abs().idxmax())
    summ["statistics"] = stats
    xc.write_json("e3_summary.json", summ)
    xc.write_text("e3_tables.md", xc.TABLES_HEAD + "\n".join(md))
    print("E3 written;", summ["all_512"]["other_basis_over_registered_P"])


if __name__ == "__main__":
    main()
