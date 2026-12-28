#!/usr/bin/env python3
"""How far the first-pass numbers depend on the readings I had to choose (part b1).

Nothing here changes a first-pass file. For every set it measures, from the raw records
and from the first-pass tables:
  - whether another reading of label v2 would change a label at the main horizon
    (run status instead of the "alive" flag; the energy error of the run's end instead of
    the one stored for the horizon; the order in which the conditions are tested);
  - how close any (orbit, rung) pair comes to the near-pair limit of 0.5 decades, any rung
    to the predicted radius P, any share to exactly 1/2;
  - how many orbits have more than one downward crossing of 1/2 (where "lowest" matters);
  - which branches of the rules the data of this test exercise at all;
  - for set U, the regular counts at the top rung of the in-scope orbits.

Usage: python -B sensitivity_b1.py --root <campaign folder> --pass-dir <first pass> --out <file.json>
"""
import argparse
import csv
import json
import math
import os
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import recompute_b1 as rb  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--pass-dir", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    res = {}
    for s in rb.SETS:
        run = os.path.join(a.root, "results", "110_round3_test", "test_run", s)
        rungs = rb.LADDER[s]
        r = {}
        # ---- label readings ----
        n = 0
        status_vs_alive = 0
        top_energy_changes = 0
        megno_exactly_3 = 0
        energy_near = 0
        ratio_min_margin = float("inf")
        megno_min_margin = float("inf")
        energy_min_margin_log = float("inf")
        megno_none_alive = 0
        megno_nonfinite_alive = 0
        with open(os.path.join(run, "neighbours.jsonl")) as f:
            for line in f:
                rec = json.loads(line)
                n += 1
                hz = rec["horizons"]["2000"]
                alive = hz.get("alive") is True
                if alive != (rec["status"] == "completed"):
                    status_vs_alive += 1
                if not alive:
                    continue
                reg, why, tech = rb.label_v2(rec, 2000)
                # the energy error of the run's end instead of the horizon's
                e_h, e_top = hz.get("energy_err"), rec.get("energy_err")
                if (e_h is not None and e_h <= rb.ENERGY_MAX) != (e_top is not None and e_top <= rb.ENERGY_MAX):
                    top_energy_changes += 1
                if e_h is not None and e_h > 0:
                    energy_min_margin_log = min(energy_min_margin_log, abs(math.log10(e_h / rb.ENERGY_MAX)))
                m = hz.get("megno")
                if m is None:
                    megno_none_alive += 1
                elif not math.isfinite(m):
                    megno_nonfinite_alive += 1
                else:
                    megno_min_margin = min(megno_min_margin, abs(m - rb.MEGNO_MAX))
                    if m == rb.MEGNO_MAX:
                        megno_exactly_3 += 1
                lin = (rec.get("linear") or {}).get("2000")
                if lin is not None and lin["excursion"] > 0:
                    q = hz["excursion"] / (rb.C_LINEAR * lin["excursion"])
                    ratio_min_margin = min(ratio_min_margin, abs(q - 1.0))
        r["records"] = n
        r["labels_where_status_completed_differs_from_alive_at_2000"] = status_vs_alive
        r["labels_that_change_with_the_energy_error_of_the_run_end"] = top_energy_changes
        r["alive_records_with_megno_missing"] = megno_none_alive
        r["alive_records_with_megno_not_finite"] = megno_nonfinite_alive
        r["megno_exactly_3"] = megno_exactly_3
        r["smallest_distance_of_a_megno_from_3"] = megno_min_margin
        r["smallest_log10_distance_of_an_energy_error_from_1e-9"] = energy_min_margin_log
        r["smallest_relative_distance_of_excursion_from_3_times_linear"] = ratio_min_margin

        # ---- radii, near pairs, P ----
        rows = list(csv.DictReader(open(os.path.join(a.pass_dir, "radii_%s.csv" % s))))
        near_margin = float("inf")
        p_margin = float("inf")
        half_shares = 0
        multi_cross = 0
        nonmono = 0
        codes = {"-1": 0, "0": 0, "1": 0}
        for o in rows:
            if o["rho50"] == "":
                continue
            reg = [int(v) for v in o["n_regular_by_rung"].split()]
            sh = [v / rb.N_PER_RUNG for v in reg]
            down = sum(1 for i in range(len(sh) - 1) if sh[i] >= 0.5 and sh[i + 1] < 0.5)
            if o["in_scope"] == "1":
                codes[o["code"]] += 1
                multi_cross += int(down > 1)
                nonmono += int(any(sh[i + 1] > sh[i] for i in range(len(sh) - 1)))
                half_shares += sum(1 for v in reg if v == 16)
                rho = float(o["rho50"])
                P = float(o["P"])
                for x in rungs:
                    near_margin = min(near_margin, abs(abs(math.log10(x / rho)) - 0.5))
                    if P > 0 and math.isfinite(P):
                        p_margin = min(p_margin, abs(x / P - 1.0))
        r["in_scope_codes"] = codes
        r["in_scope_orbits_with_more_than_one_downward_crossing"] = multi_cross
        r["in_scope_orbits_with_a_share_that_rises_somewhere"] = nonmono
        r["in_scope_rungs_with_share_exactly_one_half"] = half_shares
        r["smallest_distance_of_a_pair_from_the_near_limit_decades"] = near_margin
        r["smallest_relative_distance_of_a_rung_from_P"] = p_margin
        if s == "U":
            top = {}
            ids = []
            for o in rows:
                if o["in_scope"] == "1":
                    k = int(o["n_regular_by_rung"].split()[-1])
                    top[k] = top.get(k, 0) + 1
                    if k / rb.N_PER_RUNG > 0.1:
                        ids.append([o["orbit_id"], k])
            r["top_rung_regular_count_distribution_in_scope"] = {str(k): v for k, v in sorted(top.items())}
            r["in_scope_orbits_above_0.1_at_top_rung"] = ids
            r["count_if_the_rule_read_at_least_0.1"] = sum(v for k, v in top.items() if k / rb.N_PER_RUNG >= 0.1)
        # ---- selection.json: groups (for the 5 % rule: failed predictions) ----
        try:
            sel = json.load(open(os.path.join(run, "selection.json")))
            txt = json.dumps(sel)
            r["selection_json_mentions_prediction_failed_count"] = {
                k: v for k, v in _find(sel, "prediction_failed")}
        except Exception as e:  # noqa: BLE001
            r["selection_json"] = "not read: %r" % (e,)
        res[s] = r
    with open(a.out, "w") as f:
        json.dump(res, f, indent=1, sort_keys=True)
        f.write("\n")
    print(json.dumps(res, indent=1, sort_keys=True))


def _find(obj, word, path=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            p = path + "/" + str(k)
            if word in str(k) and isinstance(v, (int, float, str, bool, type(None))):
                yield p, v
            elif isinstance(v, (dict, list)):
                if word in str(k) and isinstance(v, list):
                    yield p + " (length)", len(v)
                yield from _find(v, word, p)
    elif isinstance(obj, list):
        for i, v in enumerate(obj[:2000]):
            if isinstance(v, (dict, list)):
                yield from _find(v, word, path + "[%d]" % i)


if __name__ == "__main__":
    main()
