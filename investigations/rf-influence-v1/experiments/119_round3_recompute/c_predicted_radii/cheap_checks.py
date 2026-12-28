#!/usr/bin/env python
"""Round 3, protocol 8.4 step 5 (c): checks on ALL rows of predictions.csv of the six sets.

1. For every in-scope orbit: column P = column PE = min(rho_geo, 1.41 / E_perp) from the columns
   of predictions.csv (relative 1e-12); also column cap_E = 1.41 / E_perp.
2. The number of in-scope orbits on which the cap binds (1.41 / E_perp strictly below rho_geo),
   from the columns and from the column PE_binds.  LOGBOOK.md entry 20 says: 37 of 64 in L,
   4 of 64 in H, none in A, D, C2, U.
3. The scope flags: the five conditions of protocol section 4 recomputed with own code from the
   columns verdict, twist_status, omega_1, omega_2, K, m_1, m_2, n_periods (and, at full
   precision, from the stability angles of the preparation row), compared with the columns
   scope_*, in_scope, out_of_scope_only_turns and group.
4. The same scope check for every walked candidate, selected or not, from predict.jsonl and the
   groups of selection.json (an extra; the rows that are not in predictions.csv).

Reads only.  Writes cheap_checks.json beside the other outputs of this recomputation.

Run:  PYTHONDONTWRITEBYTECODE=1 .env/bin/python -B \
        experiments/119_round3_recompute/c_predicted_radii/cheap_checks.py
"""
from __future__ import annotations

import csv
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TEST = ROOT / "results" / "110_round3_test" / "test_run"
OUT = ROOT / "results" / "110_round3_test" / "recompute" / "c_predicted_radii"
SETS = ["A", "D", "C2", "L", "H", "U"]
C_E = 1.41
ANGLE_MARGIN = 0.003
MIN_TURNS = 20.0
MAX_ORDER = 4
EXPECTED_BINDS = {"A": 0, "D": 0, "C2": 0, "L": 37, "H": 4, "U": 0}
EXPECTED_IN_SCOPE = {"L": 64, "H": 64}


def kvecs():
    out = []
    for k1 in range(-MAX_ORDER, MAX_ORDER + 1):
        for k2 in range(-MAX_ORDER, MAX_ORDER + 1):
            if 0 < abs(k1) + abs(k2) <= MAX_ORDER and (k1 > 0 or (k1 == 0 and k2 > 0)):
                out.append((k1, k2))
    return out


KV = kvecs()


def on_a_line(omega, K, m):
    """k . omega equal to an admitted whole number exactly (double precision) for a vector of
    order <= 4; admitted: n + k . m is a multiple of K."""
    for k1, k2 in KV:
        y = k1 * omega[0] + k2 * omega[1]
        if y == math.floor(y):
            n = int(math.floor(y))
            if (n + k1 * m[0] + k2 * m[1]) % K == 0:
                return True
    return False


def conditions(verdict, twist_status, omega, K, m, n_periods):
    """The five conditions of section 4; None where a condition cannot be evaluated."""
    c1 = None if verdict in (None, "", "undecided") else int(verdict == "stable")
    c2 = int(twist_status == "ok")
    c3 = c4 = c5 = None
    if c2 and omega is not None:
        c4 = int(all(min(abs(w), abs(w - 0.5)) >= ANGLE_MARGIN for w in omega))
        c5 = int(all(n_periods * min(w, 1.0 - w) >= MIN_TURNS for w in omega))
        if K is not None:
            c3 = int(not on_a_line(omega, K, m))
    first4 = [c1, c2, c3, c4]
    in_scope = int(all(v == 1 for v in first4) and c5 == 1)
    short = int(all(v == 1 for v in first4) and c5 == 0)
    return {"scope_linearly_stable": c1, "scope_twist_ok": c2, "scope_off_line": c3,
            "scope_angle_margin": c4, "scope_turns": c5, "in_scope": in_scope,
            "out_of_scope_only_turns": short}


def group_from(cond, verdict):
    if verdict == "unstable":
        return "linearly_unstable"
    if verdict in (None, "", "undecided"):
        return "undecided"
    if cond["in_scope"]:
        return "in_scope"
    if cond["out_of_scope_only_turns"]:
        return "short_horizon"
    return "out_of_scope_other"


def as_int(s):
    return None if s in ("", None) else int(float(s))


def as_float(s):
    return None if s in ("", None) else float(s)


def main():
    res = {}
    for s in SETS:
        with open(TEST / s / "predictions.csv", newline="") as f:
            rows = list(csv.DictReader(f))
        prep = {}
        with open(TEST / s / "prep.jsonl") as f:
            for line in f:
                d = json.loads(line)
                prep[d["id"]] = d
        r = {"n_rows": len(rows)}

        # ---- 1 and 2
        ins = [x for x in rows if x["in_scope"] == "1"]
        worst_P_PE = worst_P_min = worst_cap = 0.0
        n_bad = 0
        binds_cols = binds_flag = n_abst = n_inf = 0
        bind_mismatch = []
        for x in ins:
            P, PE, rg, ep, cap = (as_float(x[k]) for k in ("P", "PE", "rho_geo", "E_perp", "cap_E"))
            if None in (P, PE, rg, ep) or not all(math.isfinite(v) for v in (P, PE, rg, ep)):
                n_bad += 1
                continue
            mine = min(rg, C_E / ep)
            worst_P_PE = max(worst_P_PE, abs(P - PE) / abs(P))
            worst_P_min = max(worst_P_min, abs(P - mine) / abs(mine))
            if cap is not None:
                worst_cap = max(worst_cap, abs(cap - C_E / ep) / abs(cap))
            b = (C_E / ep) < rg
            binds_cols += int(b)
            binds_flag += int(x["PE_binds"] == "1")
            if int(b) != as_int(x["PE_binds"]):
                bind_mismatch.append(x["orbit_id"])
            n_abst += int(x["P_abstains"] == "1")
            n_inf += int(x["P_infinite"] == "1")
        r["primary"] = {
            "n_in_scope": len(ins), "n_in_scope_without_finite_values": n_bad,
            "largest_rel_difference_P_vs_PE": worst_P_PE,
            "largest_rel_difference_P_vs_min_rho_geo_and_1.41_over_E_perp": worst_P_min,
            "largest_rel_difference_cap_E_vs_1.41_over_E_perp": worst_cap,
            "all_within_1e-12": bool(n_bad == 0 and worst_P_PE <= 1e-12 and worst_P_min <= 1e-12),
            "n_P_abstains": n_abst, "n_P_infinite": n_inf,
        }
        r["cap_binds"] = {
            "from_columns_rho_geo_and_E_perp": binds_cols, "from_column_PE_binds": binds_flag,
            "of_in_scope": len(ins), "logbook_entry_20": EXPECTED_BINDS[s],
            "equal_to_logbook": bool(binds_cols == EXPECTED_BINDS[s] == binds_flag),
            "orbits_where_the_two_readings_differ": bind_mismatch,
        }

        # ---- 3: scope flags of predictions.csv
        keys = ("scope_linearly_stable", "scope_twist_ok", "scope_off_line", "scope_angle_margin",
                "scope_turns", "in_scope", "out_of_scope_only_turns")
        mism_csv, mism_prep, mism_group, mism_conj = [], [], [], []
        min_margin = {"angle_margin_minus_0.003": math.inf, "turns_minus_20": math.inf}
        for x in rows:
            om_csv = None if x["omega_1"] == "" else [float(x["omega_1"]), float(x["omega_2"])]
            tw = prep[x["orbit_id"]].get("twist") or {}
            om_prep = [float(a) for a in tw["omega"]] if tw.get("status") == "ok" else None
            K = as_int(x["K"])
            m = None if K is None else (as_int(x["m_1"]), as_int(x["m_2"]))
            N = int(x["n_periods"])
            stored = {k: as_int(x[k]) for k in keys}
            for om, bucket in ((om_csv, mism_csv), (om_prep, mism_prep)):
                c = conditions(x["verdict"], x["twist_status"], om, K, m, N)
                if c != stored:
                    bucket.append({"orbit_id": x["orbit_id"], "stored": stored, "recomputed": c})
            c = conditions(x["verdict"], x["twist_status"], om_prep, K, m, N)
            if group_from(c, x["verdict"]) != x["group"]:
                mism_group.append({"orbit_id": x["orbit_id"], "group": x["group"], "recomputed": group_from(c, x["verdict"])})
            conj = int(all(stored[k] == 1 for k in keys[:5]))
            if conj != stored["in_scope"]:
                mism_conj.append(x["orbit_id"])
            if x["linearly_stable"] != ("" if stored["scope_linearly_stable"] is None else str(stored["scope_linearly_stable"])):
                mism_conj.append(x["orbit_id"] + " (linearly_stable column)")
            if om_prep is not None:
                am = min(min(abs(w), abs(w - 0.5)) for w in om_prep)
                tn = min(N * min(w, 1.0 - w) for w in om_prep)
                if x["in_scope"] == "1":
                    min_margin["angle_margin_minus_0.003"] = min(min_margin["angle_margin_minus_0.003"], am - ANGLE_MARGIN)
                    min_margin["turns_minus_20"] = min(min_margin["turns_minus_20"], tn - MIN_TURNS)
                # the stored helper columns
                if abs(am - float(x["angle_distance_min"])) > 1e-12 * max(am, 1e-300) + 1e-15:
                    mism_csv.append({"orbit_id": x["orbit_id"], "angle_distance_min": x["angle_distance_min"], "recomputed": am})
                if abs(tn - float(x["turns_min"])) > 1e-12 * tn:
                    mism_csv.append({"orbit_id": x["orbit_id"], "turns_min": x["turns_min"], "recomputed": tn})
        r["scope_predictions_csv"] = {
            "n_rows_checked": len(rows),
            "n_rows_where_flags_differ_using_csv_angles": len(mism_csv),
            "n_rows_where_flags_differ_using_prep_angles": len(mism_prep),
            "n_rows_where_in_scope_is_not_the_conjunction_of_the_five_columns": len(mism_conj),
            "n_rows_where_group_differs": len(mism_group),
            "closest_in_scope_orbit_to_a_threshold": min_margin,
            "details": {"csv": mism_csv[:20], "prep": mism_prep[:20], "group": mism_group[:20], "conjunction": mism_conj[:20]},
        }

        # ---- 4: every walked candidate (predict.jsonl, selection.json)
        sel = json.load(open(TEST / s / "selection.json"))
        group_of = {e["id"]: e["group"] for e in sel["entries"]}
        pred = {}
        with open(TEST / s / "predict.jsonl") as f:
            for line in f:
                d = json.loads(line)
                pred[d["id"]] = d
        mism_walk, n_walk, no_row = [], 0, []
        for oid, grp in group_of.items():
            d = pred.get(oid)
            if d is None or d.get("status") != "ok":
                no_row.append(oid)
                continue
            n_walk += 1
            om = None if d.get("omega_1") is None else [float(d["omega_1"]), float(d["omega_2"])]
            K = d.get("K")
            m = None if K is None else (int(d["m_1"]), int(d["m_2"]))
            c = conditions(d.get("verdict"), d.get("twist_status"), om, K, m, int(d["n_periods"]))
            stored = {k: d.get(k) for k in keys}
            g = group_from(c, d.get("verdict"))
            if c != stored or g != grp:
                mism_walk.append({"orbit_id": oid, "stored": stored, "recomputed": c, "group": grp, "group_recomputed": g})
        counts = {}
        for g in group_of.values():
            counts[g] = counts.get(g, 0) + 1
        r["scope_all_walked_candidates"] = {
            "n_walked": len(group_of), "n_checked": n_walk, "walked_without_an_ok_prediction_row": no_row,
            "n_where_flags_or_group_differ": len(mism_walk), "details": mism_walk[:20], "groups": counts,
        }
        res[s] = r

    import sys
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else OUT / "cheap_checks.json"
    if out.exists():
        raise SystemExit(f"{out} exists: refused (nothing is overwritten)")
    with open(out, "w") as f:
        json.dump(res, f, indent=1)
    for s in SETS:
        r = res[s]
        print(s, "| P=PE=min:", r["primary"]["all_within_1e-12"],
              f"(max {r['primary']['largest_rel_difference_P_vs_min_rho_geo_and_1.41_over_E_perp']:.1e},"
              f" P vs PE {r['primary']['largest_rel_difference_P_vs_PE']:.1e}, cap_E {r['primary']['largest_rel_difference_cap_E_vs_1.41_over_E_perp']:.1e})",
              "| cap binds", r["cap_binds"]["from_columns_rho_geo_and_E_perp"], "/", r["cap_binds"]["of_in_scope"],
              "flag", r["cap_binds"]["from_column_PE_binds"], "logbook", r["cap_binds"]["logbook_entry_20"],
              "| scope csv mismatches", r["scope_predictions_csv"]["n_rows_where_flags_differ_using_csv_angles"],
              r["scope_predictions_csv"]["n_rows_where_flags_differ_using_prep_angles"],
              r["scope_predictions_csv"]["n_rows_where_in_scope_is_not_the_conjunction_of_the_five_columns"],
              r["scope_predictions_csv"]["n_rows_where_group_differs"],
              "| walked", r["scope_all_walked_candidates"]["n_walked"], "checked", r["scope_all_walked_candidates"]["n_checked"],
              "mismatches", r["scope_all_walked_candidates"]["n_where_flags_or_group_differ"],
              r["scope_all_walked_candidates"]["groups"])
        print("    closest to a threshold:", r["scope_predictions_csv"]["closest_in_scope_orbit_to_a_threshold"],
              "abstains", r["primary"]["n_P_abstains"], "infinite", r["primary"]["n_P_infinite"])
    print("written", out)


if __name__ == "__main__":
    main()
