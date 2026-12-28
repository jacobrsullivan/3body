#!/usr/bin/env python
"""Round 3, protocol 8.4 step 5 (c): numbers behind the explanation of the differences.

Reads own_values.jsonl (first pass), own_values_pass2.jsonl (second pass), predictions.csv and
predict.jsonl of the test run, and the preparation rows.  Writes explain.json.

  a. the two passes of the variant "frozen basis": largest difference per quantity and set;
  b. how many values of the second pass equal the full-precision values of predict.jsonl bit for
     bit, and the largest difference in units of the last place;
  c. the variant "own basis" with five different own bases (seed [119, 3] and four more): how far
     the own bases lie from each other and from the script;
  d. the own basis turned at random at every phase, against the script's registered reading and
     against its dense reading (columns rho_geo_dense, E_perp_dense, P_dense);
  e. checks of the inputs taken from the preparation rows: the stored angles against the
     eigenvalues of my monodromy matrix, the stored Krein signs against the sign of Omega, the
     stored scales ell and u against my own average over 4,096 samples of one period;
  f. per set, the shift of the own-basis P against the script in decades.

Run:  PYTHONDONTWRITEBYTECODE=1 .env/bin/python -B \
        experiments/119_round3_recompute/c_predicted_radii/explain_c.py
"""
from __future__ import annotations

import csv
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import recompute_c as rc  # noqa: E402

OUT = rc.OUT
TEST = rc.TEST
QS = ("rho_geo", "E_perp", "P")


def rel(a, b):
    return (a - b) / abs(b)


def ulps(a, b):
    return abs(a - b) / math.ulp(abs(b))


def main():
    out_path = Path(sys.argv[1]) if len(sys.argv) > 1 else OUT / "explain.json"
    if out_path.exists():
        raise SystemExit(f"{out_path} exists: refused (nothing is overwritten)")
    p1 = {(o["set"], o["orbit_id"]): o for o in map(json.loads, open(OUT / "own_values.jsonl"))}
    p2 = {(o["set"], o["orbit_id"]): o for o in map(json.loads, open(OUT / "own_values_pass2.jsonl"))}
    assert list(p1) == list(p2) and len(p1) == 60
    csvrow, full, prep = {}, {}, {}
    for s in rc.SETS:
        with open(TEST / s / "predictions.csv", newline="") as f:
            for r in csv.DictReader(f):
                csvrow[(s, r["orbit_id"])] = r
        with open(TEST / s / "predict.jsonl") as f:
            for line in f:
                d = json.loads(line)
                full[(s, d["id"])] = d
        ids = [k[1] for k in p1 if k[0] == s]
        for oid, row in rc.prep_rows(s, ids).items():
            prep[(s, oid)] = row

    res = {}

    # ---- a. first pass and second pass of the variant "frozen basis"
    a = {}
    for q in ("kappa_exact", "rho_S2") + QS:
        for s in rc.SETS:
            d1 = [abs(rel(p1[k]["variants"]["frozen"][q], float(csvrow[k][q]))) for k in p1 if k[0] == s]
            d2 = [abs(rel(p2[k]["variants"]["frozen"][q], float(csvrow[k][q]))) for k in p2 if k[0] == s]
            a[f"{q}|{s}"] = {"first_pass_own_phase_times_max": max(d1), "first_pass_median": float(np.median(d1)),
                             "second_pass_pipeline_phase_times_max": max(d2)}
        d1 = [abs(rel(p1[k]["variants"]["frozen"][q], float(csvrow[k][q]))) for k in p1]
        d2 = [abs(rel(p2[k]["variants"]["frozen"][q], float(csvrow[k][q]))) for k in p2]
        a[f"{q}|all"] = {"first_pass_own_phase_times_max": max(d1), "first_pass_median": float(np.median(d1)),
                         "second_pass_pipeline_phase_times_max": max(d2),
                         "first_pass_n_above_1e-9": int(sum(x > 1e-9 for x in d1)),
                         "second_pass_n_above_1e-9": int(sum(x > 1e-9 for x in d2))}
    a["phase_times"] = {
        "n_phase_times_differing_first_vs_second_pass_min": min(o["phase_times"]["n_times_differing_from_first_pass"] for o in p2.values()),
        "n_phase_times_differing_first_vs_second_pass_max": max(o["phase_times"]["n_times_differing_from_first_pass"] for o in p2.values()),
        "largest_difference_over_T": max(o["phase_times"]["largest_difference_over_T"] for o in p2.values()),
    }
    res["a_frozen_basis_two_passes"] = a

    # ---- b. bit-for-bit against predict.jsonl
    b = {}
    for q in ("kappa_1", "kappa_2", "kappa_exact", "rho_S2", "S2") + QS:
        mine = [p2[k]["variants"]["frozen"][q] for k in p2]
        theirs = [float(full[k][q]) for k in p2]
        b[q] = {"n_equal_bit_for_bit": int(sum(x == y for x, y in zip(mine, theirs))), "of": len(mine),
                "largest_difference_in_units_of_the_last_place": max(ulps(x, y) for x, y in zip(mine, theirs)),
                "largest_relative_difference": max(abs(rel(x, y)) for x, y in zip(mine, theirs))}
    b["csv_equals_predict_jsonl_to_15_digits"] = all(
        abs(rel(float(csvrow[k][q]), float(full[k][q]))) < 5e-15 for k in p2 for q in ("kappa_exact", "rho_S2") + QS)
    b["S2_pair_equal"] = all("%d,%d,%d,%d" % tuple(p2[k]["variants"]["frozen"]["S2_pair"]) == full[k]["S2_pair"] for k in p2)
    res["b_against_full_precision_rows"] = b

    # ---- c. five own bases
    c = {"per_orbit": []}
    n_out = {q: [0] * 5 for q in QS}
    inside_range = {q: 0 for q in QS}
    spread = {q: [] for q in QS}
    for k, o in p2.items():
        row = {"set": k[0], "orbit_id": k[1]}
        for q in QS:
            sv = float(csvrow[k][q])
            vals = [o["variants"]["own"][q]] + [o["diagnostics"][f"own_seed_{i}"][q] for i in range(1, 5)]
            rels = [rel(v, sv) for v in vals]
            for i, r_ in enumerate(rels):
                n_out[q][i] += int(abs(r_) > 0.05)
            inside_range[q] += int(min(vals) <= sv <= max(vals))
            spread[q].append((max(vals) - min(vals)) / sv)
            row[q] = {"script": sv, "own_bases": vals, "rel": rels, "spread_over_script": spread[q][-1],
                      "script_inside_range_of_own_bases": bool(min(vals) <= sv <= max(vals))}
        c["per_orbit"].append(row)
    c["n_values_more_than_5_percent_from_script_per_own_basis"] = n_out
    c["n_orbits_where_script_lies_inside_the_range_of_the_five_own_bases"] = inside_range
    c["spread_of_the_five_own_bases_over_script"] = {q: {"median": float(np.median(spread[q])), "max": float(max(spread[q])),
                                                          "n_above_0.05": int(sum(x > 0.05 for x in spread[q])),
                                                          "n_above_0.10": int(sum(x > 0.10 for x in spread[q]))} for q in QS}
    per_set = {}
    for s in rc.SETS:
        for q in QS:
            allr = [r_ for row in c["per_orbit"] if row["set"] == s for r_ in row[q]["rel"]]
            per_set[f"{s}|{q}"] = {"median_rel": float(np.median(allr)), "max_abs_rel": float(max(abs(x) for x in allr)),
                                   "n_above_0.05": int(sum(abs(x) > 0.05 for x in allr)), "of": len(allr)}
    c["per_set_over_five_own_bases"] = per_set
    res["c_five_own_bases"] = c

    # ---- d. own basis turned at random at every phase
    d = {}
    dense_col = {"rho_geo": "rho_geo_dense", "E_perp": "E_perp_dense", "P": "P_dense"}
    for q in QS:
        to_reg, to_dense, between, reg_vs_dense = [], [], [], []
        for k, o in p2.items():
            v1, v2 = o["diagnostics"]["own_scrambled_1"][q], o["diagnostics"]["own_scrambled_2"][q]
            mean = 0.5 * (v1 + v2)
            to_reg.append(rel(mean, float(csvrow[k][q])))
            to_dense.append(rel(mean, float(csvrow[k][dense_col[q]])))
            between.append(abs(v1 - v2) / mean)
            reg_vs_dense.append(rel(float(csvrow[k][q]), float(csvrow[k][dense_col[q]])))
        d[q] = {"turned_basis_vs_script_registered": {"median_abs": float(np.median(np.abs(to_reg))), "max_abs": float(np.max(np.abs(to_reg)))},
                "turned_basis_vs_script_dense_column": {"median_abs": float(np.median(np.abs(to_dense))), "max_abs": float(np.max(np.abs(to_dense)))},
                "two_turned_bases_against_each_other": {"median": float(np.median(between)), "max": float(max(between))},
                "script_registered_vs_script_dense_column": {"median_abs": float(np.median(np.abs(reg_vs_dense))), "max_abs": float(np.max(np.abs(reg_vs_dense)))}}
    d["own_E_perp_on_hull_vs_on_all_points_max_rel"] = max(
        abs(rel(o["diagnostics"]["own_E_perp_on_hull"], o["variants"]["own"]["E_perp"])) for o in p2.values())
    res["d_own_basis_turned_at_every_phase"] = d

    # ---- e. inputs taken from the preparation rows
    e = {"eigenvalue_distance_max": max(v["eigenvalue_distance"] for o in p2.values() for v in o["common"]["mode_vectors"]),
         "mode_vector_residual_max": max(v["residual"] for o in p2.values() for v in o["common"]["mode_vectors"]),
         "sigma_from_Omega_equals_stored_on": int(sum(all(o["common"]["sigma_from_Omega_equals_stored"]) for o in p1.values())),
         "closure_of_my_integration_max": max(o["common"]["closure_of_my_integration"] for o in p1.values()),
         "K_values": sorted({(k[0], o["common"]["K"], tuple(o["common"]["m_mod_K"])) for k, o in p2.items()}),
         "m_residual_max": max(max(o["common"]["m_residual"]) for o in p2.values()),
         "turning_points": sorted({o["common"]["E_perp_turning_points"] for o in p2.values()}),
         "basis_orthonormality_defect_max": max(o["variants"][v]["basis_orthonormality_defect"] for o in p1.values() for v in ("own", "frozen")),
         "span_defect_frozen_against_own_max": max(o["variants"]["frozen"]["span_defect_against_own_basis"] for o in p1.values())}
    dl, du = [], []
    for k, row in prep.items():
        orb = row["orb"]
        m = np.array(orb["masses"], dtype=float)
        x0 = np.array(orb["state0"], dtype=float)
        T = float(orb["period"])
        arr = rc.dynamics.propagate(x0, m, None, 2, grid=T * np.arange(4097) / 4096, tol=1e-18)[:-1]
        q = arr[:, :6].reshape(-1, 3, 2)
        v = arr[:, 6:].reshape(-1, 3, 2)
        ell = math.sqrt(float(np.mean(np.sum(m[None, :, None] * q * q, axis=(1, 2)))) / m.sum())
        u = math.sqrt(float(np.mean(np.sum(m[None, :, None] * v * v, axis=(1, 2)))) / m.sum())
        dl.append(abs(rel(ell, orb["ell"])))
        du.append(abs(rel(u, orb["u"])))
        tw = row["twist"]
        # the stored tau is symmetric, the stored action unit is T x |energy|
        e.setdefault("tau_asymmetry_max", 0.0)
        e["tau_asymmetry_max"] = max(e["tau_asymmetry_max"], abs(tw["tau"][0][1] - tw["tau"][1][0]))
        e.setdefault("action_unit_vs_T_times_abs_energy_max_rel", 0.0)
        e["action_unit_vs_T_times_abs_energy_max_rel"] = max(
            e["action_unit_vs_T_times_abs_energy_max_rel"], abs(rel(tw["action_unit"], T * abs(orb["energy"]))))
    e["ell_recomputed_vs_stored_max_rel"] = max(dl)
    e["u_recomputed_vs_stored_max_rel"] = max(du)
    res["e_inputs"] = e

    # ---- f. shift of the own-basis P in decades, and the cap flag
    f = {}
    for s in rc.SETS:
        x = [math.log10(p2[k]["variants"]["own"]["P"] / float(csvrow[k]["P"])) for k in p2 if k[0] == s]
        f[s] = {"median_log10_own_over_script": float(np.median(x)), "max_abs_log10": float(max(abs(v) for v in x)),
                "n_own_above_script": int(sum(v > 0 for v in x)), "of": len(x)}
    flips = [{"set": k[0], "orbit_id": k[1], "script_PE_binds": int(csvrow[k]["PE_binds"]),
              "own_basis_cap_binds": o["variants"]["own"]["cap_binds"],
              "script_rho_geo": float(csvrow[k]["rho_geo"]), "script_cap_E": float(csvrow[k]["cap_E"]),
              "own_rho_geo": o["variants"]["own"]["rho_geo"], "own_cap_E": o["variants"]["own"]["cap_E"]}
             for k, o in p2.items() if bool(int(csvrow[k]["PE_binds"])) != o["variants"]["own"]["cap_binds"]]
    res["f_own_basis_P_shift_in_decades"] = f
    res["f_cap_flag_differs_with_own_basis"] = flips

    with open(out_path, "w") as fh:
        json.dump(res, fh, indent=1)
    slim = {k: v for k, v in res.items() if k != "c_five_own_bases"}
    slim["c"] = {k: v for k, v in res["c_five_own_bases"].items() if k != "per_orbit"}
    print(json.dumps(slim, indent=1))
    print("written", out_path)


if __name__ == "__main__":
    main()
