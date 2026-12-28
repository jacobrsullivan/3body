#!/usr/bin/env python
"""E2. Every candidate that the six frozen reports print, side by side.

EXPLORATORY.  Nothing here was registered before the test; nothing here is a verdict or
changes one.  The numbers are copied from the report JSONs of the frozen script
(test_run/<set>/analysis/r3_analysis_<set>.json, block "candidates"); nothing is recomputed.
They are the registered "reported with no bar" material (protocol 7.9).  Only P carries
bars.  Picking a candidate from this table is hindsight.

Three numbers per candidate and set:
  median x          log10(measured rho_50 / predicted radius) at the median; 0 means equal at the median
  half width of x   half of the 16 % to 84 % range of x; smaller means less scatter of the error
  share right       share of near pairs on which the rule with this radius is right
One table lists, per candidate, the sets on which its abs(median x) is not larger than that of P,
its half width not larger and its share not smaller.  These comparisons were chosen after the
outcomes were known.  The words used are "smaller", "equal", "larger"; no comparison is a verdict
(protocol 7.10: no verdict on the comparison with C1 or comparator C2), and set U, which is
uninformative, is left out of the comparison (its numbers are printed and nothing more).

Writes, under results/110_round3_test/exploratory/:
  e2_candidates_all_sets.csv   one row per candidate and set
  e2_summary.json              the comparison with P, per candidate and measure
  e2_tables.md                 the tables
"""
import csv

import xcommon as xc

ORDER = ["PE", "rho_S2", "rho_geo", "PN", "PEN", "rho_cov_c", "rho_cov_c_PE", "rho_self", "aLb",
         "rho_geo_dense", "PE_dense", "rho_geo_K1", "rho_first_prim", "NN", "C3", "C0"]
SHORT = {
    "PE": "P = min(rho_geo, 1.41 / E_perp), the primary",
    "rho_S2": "C1 = rho_S2",
    "rho_geo": "comparator C2 = rho_geo without the cap",
    "PN": "PN = min(rho_geo, 5.12 x N3)",
    "PEN": "the smaller of both caps",
    "rho_cov_c": "rho_cov x 0.637",
    "rho_cov_c_PE": "rho_cov x 0.637 with the cap 1.41 / E_perp",
    "rho_self": "rho_self",
    "aLb": "a L^b",
    "rho_geo_dense": "rho_geo, dense cloud of 512 directions",
    "PE_dense": "P, dense cloud of 512 directions",
    "rho_geo_K1": "rho_geo, every record one circuit",
    "rho_first_prim": "rho_geo, no line fraction",
    "NN": "NN, nearest development orbit (sets A, D, C2 only)",
    "C3": "C3, one radius fixed from development data",
    "C0": "C0, one radius refitted on the test outcomes",
}
KIND = {
    "PE": "primary", "rho_S2": "comparator", "rho_geo": "comparator", "C3": "comparator",
    "C0": "comparator, fitted on the outcomes it is scored on", "NN": "secondary reading; uses the two masses only",
}
MET_SETS = ["A", "D", "C2", "L", "H"]    # the sets whose verdict is "met"; the verdict of U is "uninformative"
EPS = 1e-12


def pair(rep, k, key, idx=None):
    """Entry of the block "paired" of a frozen report: P minus the candidate, share of near pairs right."""
    name = "P_minus_" + k
    if k == "PE" or name not in rep["paired"]:
        return ""
    v = rep["paired"][name][key]
    return v if idx is None else v[idx]


def main():
    reps = {s: xc.report_json(s) for s in xc.SETS}
    verd = xc.load_verdicts()["verdicts"]
    assert all(verd[s] == "met" for s in MET_SETS) and verd["U"] == "uninformative"
    rows, val = [], {}
    for s in xc.SETS:
        for k in ORDER:
            c = reps[s]["candidates"].get(k)
            if c is None:
                assert k in reps[s]["candidates_not_supplied"], (s, k)
                continue
            val[(s, k)] = c
            rows.append({"set": s, "verdict_of_the_set": verd[s], "candidate_key": k, "candidate": SHORT[k],
                         "label_in_the_frozen_report": c["label"],
                         "kind": KIND.get(k, "secondary reading"), "median_x": c["median_x"],
                         "abs_median_x": abs(c["median_x"]), "half_width_x": c["half_width_x"], "orbits_in_x": c["n_x"],
                         "share_of_near_pairs_right": c["near_accuracy"], "near_pairs_right": c["near_right"],
                         "near_pairs": reps[s]["counts"]["near_pairs_in_scope"],
                         "abstentions": c["n_abstain"], "infinite": c["n_infinite"],
                         "P_minus_candidate_share_right": pair(reps[s], k, "difference"),
                         "P_minus_candidate_95_interval_orbits_low": pair(reps[s], k, "ci_orbits", 0),
                         "P_minus_candidate_95_interval_orbits_high": pair(reps[s], k, "ci_orbits", 1),
                         "equal_to_P_on_every_orbit_by_these_three_numbers":
                             int(k != "PE" and all(abs(c[q] - reps[s]["candidates"]["PE"][q]) <= EPS
                                                  for q in ("median_x", "half_width_x", "near_accuracy")))})
    with open(xc.OUT + "/e2_candidates_all_sets.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader(); w.writerows(rows)

    md = []
    head = ["Candidate"] + ["Set %s" % s for s in MET_SETS] + ["Set U (uninformative; no verdict attaches)"]

    def table(tag, fmt, key):
        t = []
        for k in ORDER:
            r = [SHORT[k]]
            for s in xc.SETS:
                c = val.get((s, k))
                r.append("not supplied" if c is None else fmt(c[key]))
            t.append(r)
        md.append("<!-- %s -->\n" % tag + xc.md_table(head, t))
    table("e2_median_x", lambda v: xc.sgn(v), "median_x")
    table("e2_half_width", lambda v: "%.3f" % v, "half_width_x")
    table("e2_near", lambda v: "%.3f" % v, "near_accuracy")

    # comparison with P, number by number.  Neutral words only: "smaller", "equal", "larger".
    # The three comparisons listed (abs(median x) not larger than that of P, half width not
    # larger, share not smaller) and the requirement "on each of A, D, C2, L and H" were chosen
    # for this table after the outcomes were known; nothing here is a verdict, and set U
    # (uninformative) is left out of the comparison.
    def number(s, k, measure):
        c = val[(s, k)]
        return {"median": abs(c["median_x"]), "width": c["half_width_x"], "near": c["near_accuracy"]}[measure]

    def cmp(s, k, measure):
        a, b = number(s, k, measure), number(s, "PE", measure)
        return "equal" if abs(a - b) <= EPS else ("smaller" if a < b else "larger")

    names = {"median": "abs(median x)", "width": "half width of x", "near": "share of near pairs right"}
    listed = {"median": "not larger than that of P", "width": "not larger than that of P", "near": "not smaller than that of P"}
    other_way = {"median": "larger", "width": "larger", "near": "smaller"}     # the word for "the comparison does not hold"
    summ = {"what": "EXPLORATORY; hindsight; decides nothing and is no verdict on any comparison. Candidates beside P by three numbers "
                    "of the frozen reports; the comparisons were chosen after the outcomes were known; set U (uninformative) is left out of them.",
            "candidates": {}}
    t = []
    for k in ORDER[1:]:
        e = {"label": SHORT[k], "by_measure": {}}
        row = [SHORT[k]]
        supplied = [s for s in MET_SETS if (s, k) in val]
        all_three, p_holds = [], []
        for m in ("median", "width", "near"):
            res = {s: cmp(s, k, m) for s in supplied}
            ok = [s for s in supplied if res[s] != other_way[m]]
            no = [s for s in supplied if res[s] == other_way[m]]
            # the same comparison the other way round: the number of P against that of the candidate
            p_ok = [s for s in supplied if res[s] in ("equal", other_way[m])]
            e["by_measure"][names[m]] = {"candidate_against_P_per_set": res, "comparison_listed": listed[m],
                                         "of_A_D_C2_L_H_the_sets_where_it_holds": ok,
                                         "of_A_D_C2_L_H_the_sets_where_it_does_not_hold": no,
                                         "of_A_D_C2_L_H_the_sets_where_the_same_comparison_holds_for_P_against_the_candidate": p_ok}
            all_three.append(set(ok)); p_holds.append(set(p_ok))
            cell = ", ".join("%s%s" % (s, " (equal)" if res[s] == "equal" else "") for s in ok) or "none"
            if len(supplied) < len(MET_SETS):
                cell += "; not supplied on " + ", ".join(s for s in MET_SETS if s not in supplied)
            row.append(cell)
        full = len(supplied) == len(MET_SETS)
        e["of_A_D_C2_L_H_the_sets_where_all_three_hold"] = [s for s in supplied if all(s in a for a in all_three)]
        e["all_three_hold_on_each_of_A_D_C2_L_H"] = full and len(e["of_A_D_C2_L_H_the_sets_where_all_three_hold"]) == len(MET_SETS)
        e["equal_to_P_in_all_three_numbers_on_each_of_A_D_C2_L_H"] = (
            full and all(e["by_measure"][names[m]]["candidate_against_P_per_set"][s] == "equal" for m in names for s in MET_SETS))
        e["for_P_against_the_candidate_all_three_hold_on_each_of_A_D_C2_L_H"] = (
            full and all(all(s in a for a in p_holds) for s in MET_SETS))
        row.append(("yes" + (" (equal to P in all three)" if e["equal_to_P_in_all_three_numbers_on_each_of_A_D_C2_L_H"] else ""))
                   if e["all_three_hold_on_each_of_A_D_C2_L_H"] else "no")
        row.append("not supplied on every set" if not full else
                   ("yes" if e["for_P_against_the_candidate_all_three_hold_on_each_of_A_D_C2_L_H"] else "no"))
        summ["candidates"][k] = e
        t.append(row)
    md.append("<!-- e2_dominance -->\n" + xc.md_table(
        ["Candidate", "abs(median x) not larger than that of P on the sets", "Half width of x not larger than that of P on the sets",
         "Share of near pairs right not smaller than that of P on the sets",
         "All three hold for the candidate on each of A, D, C2, L and H",
         "The same three, the other way round, hold for P against the candidate on each of A, D, C2, L and H"], t))
    summ["per_measure_candidates_for_which_the_comparison_holds_on_each_of_A_D_C2_L_H"] = {
        n: [k for k in ORDER[1:] if all((s, k) in val for s in MET_SETS)
            and not summ["candidates"][k]["by_measure"][n]["of_A_D_C2_L_H_the_sets_where_it_does_not_hold"]]
        for n in names.values()}
    # Is any one radius (P included) at the extreme of all three numbers on each of the five sets?
    # (smallest abs(median x), smallest half width, largest share; ties count; C0 is refitted on the outcomes)
    radii = [k for k in ORDER if all((s, k) in val for s in MET_SETS)]
    extreme = {}
    for k in radii:
        cells = []
        for s in MET_SETS:
            for m in ("median", "width", "near"):
                vals_ = [number(s, q, m) for q in ORDER if (s, q) in val]
                best = max(vals_) if m == "near" else min(vals_)
                cells.append(abs(number(s, k, m) - best) <= EPS)
        extreme[k] = int(sum(cells))
    summ["radii_at_the_extreme_of_all_three_numbers_on_each_of_A_D_C2_L_H"] = [k for k in radii if extreme[k] == 15]
    summ["number_of_the_15_cells_set_times_number_in_which_a_radius_is_at_the_extreme"] = extreme
    t = []
    summ["paired_from_the_frozen_reports"] = {}
    for k in ("rho_S2", "rho_geo", "rho_cov_c_PE", "PN", "NN"):
        row = [SHORT[k]]
        summ["paired_from_the_frozen_reports"][k] = {}
        for s in xc.SETS:
            if pair(reps[s], k, "difference") == "":
                row.append("not supplied"); continue
            d_, lo, hi = pair(reps[s], k, "difference"), pair(reps[s], k, "ci_orbits", 0), pair(reps[s], k, "ci_orbits", 1)
            summ["paired_from_the_frozen_reports"][k][s] = {"P_minus_candidate": d_, "interval_95_orbits_resampled": [lo, hi]}
            row.append("%s [%s, %s]" % (xc.sgn(d_), xc.sgn(lo), xc.sgn(hi)))
        t.append(row)
    md.append("<!-- e2_paired -->\n" + xc.md_table(["P minus"] + head[1:], t))
    summ["candidates_for_which_all_three_hold_on_each_of_A_D_C2_L_H"] = [
        k for k in ORDER[1:] if summ["candidates"][k]["all_three_hold_on_each_of_A_D_C2_L_H"]]
    summ["candidates_against_which_all_three_hold_for_P_on_each_of_A_D_C2_L_H"] = [
        k for k in ORDER[1:] if summ["candidates"][k]["for_P_against_the_candidate_all_three_hold_on_each_of_A_D_C2_L_H"]]
    summ["cap_binds_in_scope"] = {s: reps[s]["counts"].get("cap_binds_in_scope") for s in xc.SETS}
    xc.write_json("e2_summary.json", summ)
    xc.write_text("e2_tables.md", xc.TABLES_HEAD + "\n".join(md))
    print("E2 written; all three hold for the candidate on each of A, D, C2, L, H:",
          summ["candidates_for_which_all_three_hold_on_each_of_A_D_C2_L_H"],
          "| at the extreme of all three on each:", summ["radii_at_the_extreme_of_all_three_numbers_on_each_of_A_D_C2_L_H"])


if __name__ == "__main__":
    main()
