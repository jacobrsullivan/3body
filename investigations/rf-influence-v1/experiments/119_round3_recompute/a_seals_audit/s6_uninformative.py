"""Item 6: the uninformative rules of protocol 7.6, for all six sets, with my own code.

Two independent routes to the share of a rung:
  (t) from the tables: share_curves.csv (rows which == "final") and orbit_table.csv, as the task asks;
  (r) from the raw records: label v2 of protocol 5.2 applied by my own code to neighbours.jsonl
      (conditions 1 to 3 and "near": stored excursion at most 3 times the linear excursion).
rho_50 is my own implementation of protocol 5.4. Ids are written into the output folder only.
Read-only; nothing of the pipeline is imported."""
import collections
import csv
import json
import math
import statistics

from common import SETS, TEST, write_out

REG = {  # protocol 7.6, the table
    "A": {"min_in_scope": 90}, "D": {"min_in_scope": 64}, "C2": {"min_in_scope": 64}, "L": {"min_in_scope": 40}, "H": {"min_in_scope": 40},
    "U": {"min_in_scope": 40, "min_inside": 30, "top_share_above": 0.1, "top_max_share_of_orbits": 0.1, "second": True}}
MAX_OUTSIDE = 1 / 3
MAX_TECH = 0.10


def regular_v2(rec, N):
    """Label v2 of protocol 5.2 at horizon N (a string key of the record)."""
    h = (rec.get("horizons") or {}).get(N)
    if not h or h.get("alive") is not True:                       # 1
        return False
    en, mg = h.get("energy_err"), h.get("megno")
    if not (isinstance(en, (int, float)) and math.isfinite(en) and abs(en) <= 1e-9):   # 2
        return False
    if not (isinstance(mg, (int, float)) and math.isfinite(mg) and mg <= 3):           # 3
        return False
    lin = ((rec.get("linear") or {}).get(N) or {}).get("excursion")
    if lin is None:
        raise ValueError(f"record {rec['id']} passes conditions 1 to 3 at {N} and has no linear excursion")
    return h["excursion"] <= 3 * lin                               # 4 ("near")


def rho50(ladder, shares):
    """Protocol 5.4: lowest downward crossing of 1/2; codes -1 below, 0 inside, +1 above."""
    if shares[0] < 0.5:
        return ladder[0] / 3, -1
    for j in range(len(ladder) - 1):
        a, b = shares[j], shares[j + 1]
        if a >= 0.5 and b < 0.5:
            t = (a - 0.5) / (a - b)
            return ladder[j] * (ladder[j + 1] / ladder[j]) ** t, 0
    return ladder[-1] * 3, 1


out, lines_ids = {}, []
for s in SETS:
    d = TEST / s
    table = list(csv.DictReader(open(d / "orbit_table.csv")))
    pred = {r["orbit_id"]: r for r in csv.DictReader(open(d / "predictions.csv"))}
    sel = json.loads((d / "selection.json").read_text())
    tm = json.loads((d / "tables_meta.json").read_text())
    ladder = tm["rho_ladder"]
    J = len(ladder)
    in_scope_ids = [e["id"] for e in sel["entries"] if e["selected"] and e["group"] == "in_scope"]
    assert in_scope_ids == [r["orbit_id"] for r in table if r["in_scope"] == "1"] == [i for i, r in pred.items() if r["in_scope"] == "1"]
    nper = {e["id"]: str(e["n_periods"]) for e in sel["entries"] if e["selected"]}

    # (t) shares from share_curves.csv
    sh_t = collections.defaultdict(dict)
    n_t = collections.defaultdict(dict)
    for r in csv.DictReader(open(d / "share_curves.csv")):
        if r["which"] == "final":
            assert r["horizon"] == nper[r["orbit_id"]] and abs(float(r["rho"]) - ladder[int(r["rho_index"])]) < 1e-15
            n_t[r["orbit_id"]][int(r["rho_index"])] = (int(r["n_regular_v2"]), int(r["n"]))
            sh_t[r["orbit_id"]][int(r["rho_index"])] = float(r["share_v2"])
    # (r) shares from the raw records
    cnt = collections.defaultdict(lambda: [0] * J)
    tot = collections.defaultdict(lambda: [0] * J)
    with open(d / "neighbours.jsonl") as fh:
        for line in fh:
            rec = json.loads(line)
            o = rec["orbit"]
            tot[o][rec["rho_index"]] += 1
            cnt[o][rec["rho_index"]] += regular_v2(rec, nper[o])
    # the two routes against each other, every selected orbit, every rung
    diff_counts = sum(1 for o in nper for j in range(J) if n_t[o].get(j) != (cnt[o][j], tot[o][j]))
    diff_share = sum(1 for o in nper for j in range(J) if abs(sh_t[o][j] - cnt[o][j] / tot[o][j]) > 1e-12)
    # technical failures: an orbit with a rung that holds fewer than 32 results (missing linear excursions would have raised above)
    tech = [o for o in in_scope_ids if any(tot[o][j] != 32 for j in range(J))]
    scored = [o for o in in_scope_ids if o not in tech]
    radii = {o: rho50(ladder, [cnt[o][j] / tot[o][j] for j in range(J)]) for o in nper}
    # against the table's own radius
    tab = {r["orbit_id"]: r for r in table}
    rel = [abs(radii[o][0] - float(tab[o]["rho50_v2_final"])) / radii[o][0] for o in nper]
    code_diff = sum(1 for o in nper if int(float(tab[o]["rho50_code_v2_final"])) != radii[o][1])
    outside = [o for o in scored if radii[o][1] != 0]
    inside = [o for o in scored if radii[o][1] == 0]
    reg = REG[s]
    cond = {"in_scope_orbits_scored": len(scored), "registered_minimum": reg["min_in_scope"], "fewer_than_minimum": len(scored) < reg["min_in_scope"],
            "in_scope_radii_outside_ladder": len(outside), "below": sum(1 for o in outside if radii[o][1] == -1),
            "above": sum(1 for o in outside if radii[o][1] == 1),
            "share_outside": len(outside) / len(scored), "more_than_one_third": len(outside) * 3 > len(scored),
            "in_scope_technical_failures": len(tech), "share_technical": len(tech) / len(in_scope_ids),
            "more_than_10_percent": len(tech) * 10 > len(in_scope_ids)}
    why = []
    if cond["fewer_than_minimum"]:
        why.append("in-scope orbits scored")
    if cond["more_than_one_third"]:
        why.append("radii outside the ladder")
    if cond["more_than_10_percent"]:
        why.append("technical failures")
    if s == "U":
        cond["in_scope_radii_inside_ladder"] = len(inside)
        cond["fewer_than_30_inside"] = len(inside) < reg["min_inside"]
        if cond["fewer_than_30_inside"]:
            why.append("radii inside the ladder")
        # the top rung: share above 0.1, decided on whole numbers (n_regular * 10 > n)
        top = J - 1
        assert ladder[top] == 0.562
        hit_r = [o for o in scored if cnt[o][top] * 10 > tot[o][top]]
        hit_t = [o for o in scored if n_t[o][top][0] * 10 > n_t[o][top][1]]
        hit_t_float = [o for o in scored if sh_t[o][top] > 0.1]
        cond["top_rung"] = {"rung": ladder[top], "orbits_with_share_above_0.1 (raw records)": len(hit_r),
                            "orbits_with_share_above_0.1 (share_curves.csv, whole numbers)": len(hit_t),
                            "orbits_with_share_above_0.1 (share_curves.csv, column share_v2 as a float)": len(hit_t_float),
                            "same_orbits_by_the_three_routes": hit_r == hit_t == hit_t_float,
                            "of": len(scored), "share_of_orbits": len(hit_r) / len(scored),
                            "more_than_10_percent_of_the_orbits": len(hit_r) * 10 > len(scored),
                            "largest_count_of_orbits_that_would_not_trigger": max(k for k in range(len(scored) + 1) if not k * 10 > len(scored)),
                            "distribution_of_regular_neighbours_at_the_top_rung (count of 32: orbits)":
                                dict(sorted(collections.Counter(cnt[o][top] for o in scored).items()))}
        if cond["top_rung"]["more_than_10_percent_of_the_orbits"]:
            why.append("top rung")
        for o in hit_r:
            lines_ids.append(f"{o}\t{cnt[o][top]}\t{tot[o][top]}\t{cnt[o][top] / tot[o][top]:.5f}\t{sh_t[o][top]:.5f}\t{radii[o][0]:.6g}\t{radii[o][1]}"
                             f"\t{tab[o]['X'] if 'X' in tab[o] else ''}\t{tab[o].get('large_displacement', '')}")
        # the second measurement (7.8): rho_50 on the rungs of second_plan.json at 2,000 and at 8,000 periods
        plan = json.loads((d / "second_plan.json").read_text())["orbits"]
        cl = collections.defaultdict(lambda: collections.Counter())
        tl = collections.defaultdict(lambda: collections.Counter())
        c2k = collections.defaultdict(lambda: collections.Counter())
        with open(d / "neighbours_long.jsonl") as fh:
            for line in fh:
                rec = json.loads(line)
                tl[rec["orbit"]][rec["rho_index"]] += 1
                cl[rec["orbit"]][rec["rho_index"]] += regular_v2(rec, "8000")
                c2k[rec["orbit"]][rec["rho_index"]] += regular_v2(rec, "2000")
        earliest12 = scored[:12]
        changes, labels_equal, labels_cmp = {}, 0, 0
        for o, v in plan.items():
            rungs = v["rungs"]
            assert all(tl[o][j] == 32 for j in rungs)
            lad = [ladder[j] for j in rungs]
            r_main = rho50(lad, [cnt[o][j] / tot[o][j] for j in rungs])
            r_long = rho50(lad, [cl[o][j] / 32 for j in rungs])
            labels_cmp += len(rungs)
            labels_equal += sum(1 for j in rungs if c2k[o][j] == cnt[o][j])     # the long runs, read at 2,000, against the main runs
            if r_main[1] == 0 and r_long[1] == 0:
                changes[o] = math.log10(r_long[0] / r_main[0])
        med = statistics.median(changes.values()) if changes else None
        cond["second_measurement"] = {"orbits_in_second_plan_json": len(plan), "plan_is_the_12_earliest_in_scope_orbits": list(plan) == earliest12,
                                      "orbits_with_both_radii_inside_their_rungs": len(changes), "needed": 8,
                                      "median_log10_change": med, "limit_in_size": 0.1,
                                      "rungs_on_which_the_long_runs_read_at_2000_give_the_count_of_the_main_runs": f"{labels_equal} of {labels_cmp}",
                                      "passed": len(changes) >= 8 and abs(med) <= 0.1}
        if not cond["second_measurement"]["passed"]:
            why.append("second measurement")
    cond["uninformative_by_my_count"] = bool(why)
    cond["conditions_met"] = why
    rep = json.loads((d / "analysis" / f"r3_analysis_{s}.json").read_text())
    cond["report_says_informative"] = rep["informative"]["set"]
    cond["report_why_not"] = rep["informative"]["why_not"]
    cond["report_counts"] = {k: rep["counts"][k] for k in ("in_scope_scored", "in_scope_radius_below_ladder", "in_scope_radius_inside_ladder",
                                                           "in_scope_radius_above_ladder", "technical_failures_in_scope")}
    cond["agrees_with_report"] = (cond["uninformative_by_my_count"] == (not rep["informative"]["set"])
                                  and rep["counts"]["in_scope_scored"] == len(scored)
                                  and rep["counts"]["in_scope_radius_inside_ladder"] == len(inside)
                                  and rep["counts"]["in_scope_radius_below_ladder"] == cond["below"]
                                  and rep["counts"]["in_scope_radius_above_ladder"] == cond["above"]
                                  and rep["counts"]["technical_failures_in_scope"] == len(tech))
    if s == "U":
        rt = rep["informative"]["top_rung"]
        cond["agrees_with_report"] = cond["agrees_with_report"] and rt["in_scope_orbits_with_share_above"] == len(hit_r) and rt["rung"] == 0.562 \
            and rep["second_measurement"]["passed"] == cond["second_measurement"]["passed"] \
            and rep["second_measurement"]["orbits_scored"] == len(changes) \
            and abs(rep["second_measurement"]["median_change_log10_rho50"] - med) < 1e-9
        cond["second_measurement"]["median_in_report"] = rep["second_measurement"]["median_change_log10_rho50"]
    out[s] = {"orbits_selected": len(nper), "in_scope": len(in_scope_ids), "rungs": J,
              "cells_where_n_regular_and_n_of_share_curves_differ_from_my_label_v2_on_the_raw_records": diff_counts,
              "cells_where_share_v2_differs_by_more_than_1e-12": diff_share, "cells_compared": len(nper) * J,
              "rho50_largest_relative_difference_to_orbit_table": max(rel), "rho50_codes_that_differ_from_orbit_table": code_diff,
              "conditions": cond}
    print(s, json.dumps(out[s])[:3000], flush=True)

proto_line = "| in-scope orbits with a share above 0.1 at the top rung (0.562), more than | | | | | | 10 % |"
from common import ROOT
out["protocol_7_6_row_found_word_for_word"] = proto_line in (ROOT / "PROTOCOL_ROUND3.md").read_text()
out["appendix_A_line_found"] = ("set U: at least 30 radii inside the ladder; spread of at least 0.5 decades for bar U2; top rung: share above 0.1 on at most 0.1 "
                                "of the orbits; second measurement: 12 orbits, at least 8 scored, median change at most 0.1 decades") in (ROOT / "PROTOCOL_ROUND3.md").read_text()
write_out("s6_uninformative.json", json.dumps(out, indent=1) + "\n")
write_out("s6_U_orbits_above_0.1_at_the_top_rung.tsv",
          "orbit_id\tregular_at_0.562\tneighbours\tshare_from_raw_records\tshare_v2_in_share_curves\trho50\tcode\tX\tlarge_displacement\n" + "\n".join(lines_ids) + "\n")
print("protocol row found:", out["protocol_7_6_row_found_word_for_word"], "| appendix A line found:", out["appendix_A_line_found"])
