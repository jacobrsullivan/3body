#!/usr/bin/env python
"""Supplementary checks of b2_radii_bars, made AFTER the first pass and the comparison.
They change no first-pass number.  They ask how close the data come to the places where the
protocol text leaves a choice or where a threshold is applied, so that a reader can see whether
another reading of the text could have changed a count.
Writes <out>/supplement/supplement.json.
"""
import argparse
import csv
import json
import math
import os
import sys
from fractions import Fraction

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import recompute_b2 as R  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    run = os.path.join(a.root, "results", "110_round3_test", "test_run")
    fp = os.path.join(a.out, "first_pass")
    sdir = os.path.join(a.out, "supplement")
    os.makedirs(sdir, exist_ok=True)
    res = {}
    for s in ["A", "D", "C2", "L", "H", "U"]:
        ladder = R.LADDERS[s]
        nr = len(ladder)
        with open(os.path.join(run, s, "predictions.csv"), newline="") as f:
            preds = list(csv.DictReader(f))
        group = {r["orbit_id"]: r["group"] for r in preds}
        out = {}
        files = [("neighbours.jsonl", [2000])]
        if s == "D":
            files.append(("neighbours_long.jsonl", [4000, 8000]))
        if s == "U":
            files.append(("neighbours_long.jsonl", [2000, 4000, 8000]))
        for fn, Ns in files:
            d = dict(records=0, alive_megno_not_finite=0, alive_energy_not_finite=0,
                     nearest_megno_to_3=None, nearest_energy_to_1e_9_relative=None,
                     nearest_excursion_ratio_to_3_relative=None, energy_negative=0,
                     top_level_energy_differs_from_final_horizon=0,
                     alive_without_linear=0, alive_passing_1_to_3_without_linear=0,
                     orbits_with_an_alive_neighbour_without_linear=0,
                     megno_within_1e_6_of_3=0, energy_within_1e_6_relative=0, excursion_within_1e_9_relative=0,
                     linear_excursion_not_positive=0)
            orbs_strict = set()
            best_m = best_e = best_x = math.inf
            for _, rec in R.read_jsonl(os.path.join(run, s, fn)):
                d["records"] += 1
                Nmax = max(Ns)
                hmax = rec["horizons"][str(Nmax)]
                if hmax.get("alive") is True and rec.get("energy_err") != hmax.get("energy_err"):
                    d["top_level_energy_differs_from_final_horizon"] += 1
                for N in Ns:
                    h = rec["horizons"][str(N)]
                    if h.get("alive") is not True:
                        continue
                    m, e, ex = h.get("megno"), h.get("energy_err"), h.get("excursion")
                    ln = (rec.get("linear") or {}).get(str(N))
                    if not R.is_finite_number(m):
                        d["alive_megno_not_finite"] += 1
                    else:
                        best_m = min(best_m, abs(m - 3.0))
                        d["megno_within_1e_6_of_3"] += abs(m - 3.0) <= 1e-6
                    if not R.is_finite_number(e):
                        d["alive_energy_not_finite"] += 1
                    else:
                        d["energy_negative"] += e < 0
                        best_e = min(best_e, abs(abs(e) / 1e-9 - 1.0))
                        d["energy_within_1e_6_relative"] += abs(abs(e) / 1e-9 - 1.0) <= 1e-6
                    if ln is None:
                        d["alive_without_linear"] += 1
                        orbs_strict.add(rec["orbit"])
                        code, reason = R.label_v2(rec, N)
                        d["alive_passing_1_to_3_without_linear"] += (code == "T")
                    else:
                        le = ln.get("excursion")
                        if not (R.is_finite_number(le) and le > 0):
                            d["linear_excursion_not_positive"] += 1
                        elif R.is_finite_number(ex):
                            q = abs(ex / (3.0 * le) - 1.0)
                            best_x = min(best_x, q)
                            d["excursion_within_1e_9_relative"] += q <= 1e-9
            d["nearest_megno_to_3"] = best_m
            d["nearest_energy_to_1e_9_relative"] = best_e
            d["nearest_excursion_ratio_to_3_relative"] = best_x
            d["orbits_with_an_alive_neighbour_without_linear"] = len(orbs_strict)
            out[fn] = d
        # first-pass tables: shares at exactly 1/2, several crossings, near-pair margin, C0 ties
        with open(os.path.join(fp, "rungs_%s.csv" % s), newline="") as f:
            rungs = list(csv.DictReader(f))
        with open(os.path.join(fp, "radii_%s.csv" % s), newline="") as f:
            radii = {r["orbit_id"]: r for r in csv.DictReader(f)}
        reg = {}
        for r in rungs:
            reg.setdefault(r["orbit_id"], [None] * nr)[int(r["rung_index"])] = int(r["regular"])
        half_exact = sum(1 for o, v in reg.items() for x in v if x == 16)
        half_exact_in = sum(1 for o, v in reg.items() if group[o] == "in_scope" for x in v if x == 16)
        multi = 0
        multi_in = 0
        for o, v in reg.items():
            c = sum(1 for i in range(nr - 1) if v[i] >= 16 and v[i + 1] < 16)
            if c > 1:
                multi += 1
                multi_in += group[o] == "in_scope"
        margin = math.inf
        n0 = n12 = 0
        right = {}
        cuts = [ladder[0] / 2.0] + [math.sqrt(ladder[i] * ladder[i + 1]) for i in range(nr - 1)] + [2.0 * ladder[-1]]
        for o, r in radii.items():
            if r["in_scope"] != "1" or r["rho50"] == "":
                continue
            r50 = float(r["rho50"])
            for j, x in enumerate(ladder):
                dd = abs(math.log10(x / r50))
                margin = min(margin, abs(dd - 0.5))
                n0 += dd <= 0.5
                n12 += dd <= 0.5 + 1e-12
                if dd <= 0.5 + 1e-12:
                    meas = reg[o][j] >= 16
                    for c, cut in enumerate(cuts):
                        right[c] = right.get(c, 0) + ((x <= cut) == meas)
        best = max(right.values())
        out["first_pass_tables"] = dict(
            orbit_rung_pairs_with_share_exactly_one_half=half_exact,
            of_them_in_scope=half_exact_in,
            orbits_with_more_than_one_downward_crossing=multi, of_those_in_scope=multi_in,
            near_pairs_with_slack_0=n0, near_pairs_with_slack_1e_12=n12,
            smallest_distance_of_abs_log10_rung_over_rho50_from_one_half=margin,
            cuts_of_C0_with_the_largest_count=sum(1 for v in right.values() if v == best),
            near_pairs_right_per_cut=[right[c] for c in range(len(cuts))])
        if s == "U":
            top = sorted(reg[o][-1] for o in reg if group[o] == "in_scope")
            out["U_top_rung_regular_counts_of_in_scope_orbits_sorted"] = top
            out["U_top_rung_orbits_with_share_above_0.1"] = sum(1 for x in top if Fraction(x, 32) > Fraction(1, 10))
            out["U_top_rung_orbits_with_share_at_least_0.1_would_be"] = sum(1 for x in top if x >= 3.2)
            out["U_top_rung_largest_number_of_orbits_allowed"] = int(math.floor(len(top) / 10))
        if s in ("D", "U"):
            # which orbits carry the second measurement, and (set U) on which rungs: section 6.7
            flagged = [r["orbit_id"] for r in preds if r["second_measurement"] == "1"]
            if s == "U":
                first12 = [r["orbit_id"] for r in preds if r["in_scope"] == "1"][:12]
                with open(os.path.join(fp, "long_radii_U.csv"), newline="") as f:
                    lrad = {r["orbit_id"]: [int(x) for x in r["rungs"].split()] for r in csv.DictReader(f)}
                plan_diff = []
                fallback = 0
                for o in flagged:
                    v = reg[o]
                    sh = [Fraction(x, 32) for x in v]
                    mine_plan = None
                    if sh[0] >= Fraction(9, 10):
                        last = 0
                        while last + 1 < nr and sh[last + 1] >= Fraction(9, 10):
                            last += 1
                        later = [j for j in range(last + 1, nr) if sh[j] <= Fraction(1, 10)]
                        if later:
                            mine_plan = list(range(max(0, last - 1), min(nr - 1, later[0] + 1) + 1))
                    if mine_plan is None:
                        fallback += 1
                        r50 = float(radii[o]["rho50"])
                        mine_plan = [j for j, x in enumerate(ladder) if abs(math.log10(x / r50)) <= 0.5 + 1e-12]
                    if mine_plan != lrad[o]:
                        plan_diff.append(dict(orbit=o, rungs_in_long_file=lrad[o], rungs_by_my_reading_of_6_7=mine_plan))
                out["second_measurement_plan"] = dict(
                    orbits_flagged=len(flagged),
                    flagged_are_the_12_earliest_in_scope_orbits_of_predictions_csv=flagged == first12,
                    orbits_on_the_fallback_rule=fallback, orbits_whose_rungs_differ=plan_diff)
            else:
                out["second_measurement_plan"] = dict(
                    orbits_flagged=len(flagged),
                    flagged_are_exactly_the_short_horizon_orbits=flagged == [r["orbit_id"] for r in preds if r["group"] == "short_horizon"])
        res[s] = out
        print(s, json.dumps(out))
    with open(os.path.join(sdir, "supplement.json"), "w") as f:
        json.dump(res, f, indent=1)
        f.write("\n")


if __name__ == "__main__":
    main()
