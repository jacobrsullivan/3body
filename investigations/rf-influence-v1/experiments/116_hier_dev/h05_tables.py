"""Experiment 116, step 5: tables of the development set of hier114.

DEVELOPMENT PHASE. Reads the neighbour records of this experiment, the 16 stored neighbours per
rung of the pilot orbits of experiment 114, and the hashed predictions. Label v2 (stored labels
for the blind pilot rows of experiment 114, computed from the stored linear excursion for the
rows of this experiment). rho_50 with the campaign's rule and censor codes.

Run from the campaign folder (one process, about 1 minute):
    .env/bin/python -B experiments/116_hier_dev/h05_tables.py
Writes results/116_hier_dev/dev_orbit_table.csv, dev_share_curves.csv, dev_neighbour_table.parquet.
"""
from __future__ import annotations

import collections
import json
import math

import pandas as pd

import h_lib as H
import h_score as S
from h_lib import np


def near_rungs(rho50):
    return [j for j, r in enumerate(H.LADDER) if abs(math.log10(r / rho50)) <= 0.5 + 1e-12]


def main():
    print(H.BANNER, flush=True)
    rec = (H.OUT / "dev_predictions.sha256").read_text().split()
    if H.sha256_file(H.OUT / "dev_predictions.json") != rec[0]:
        raise SystemExit("REFUSED: dev_predictions.json does not have the recorded SHA-256")
    pred = {o["id"]: o for o in json.loads((H.OUT / "dev_predictions.json").read_text())["orbits"]}
    mu = json.loads((H.OUT / "dev_mu.json").read_text())
    rows = H.all_rows()
    by = collections.defaultdict(list)
    for r in rows:
        H.guard(r["orbit"])
        by[r["orbit"]].append(r)
    orbit_rows, curve_rows, nb_rows = [], [], []
    for oid, o in pred.items():
        rs = by[oid]
        cur = H.share_curve(rs, H.HORIZON, mu[oid])
        cur_mid = H.share_curve(rs, H.MID, mu[oid])
        if any(c["n"] != H.N_NEIGHBOURS for c in cur):
            raise SystemExit(f"{oid}: a rung does not have {H.N_NEIGHBOURS} neighbours; the neighbour runs are not complete")
        r50, code = H.rho50_of(cur)
        r50m, codem = H.rho50_of(cur_mid)
        fall = H.fall_of(cur)
        lab = {r["id"]: (H.label_of(r, H.HORIZON, mu[oid]), H.label_of(r, H.MID, mu[oid])) for r in rs}
        regular = [np.array([lab[r["id"]][0] == "regular_near" for r in rs if int(r["rho_index"]) == j], dtype=float)
                   for j in range(len(H.LADDER))]
        sd_boot, boot_ok = S.sampling_sd_log10_rho50(regular, H.LADDER) if code == 0 else (math.nan, math.nan)
        half = {}
        for name, sel in (("k_0_15", lambda r: int(r["k"]) < 16), ("k_16_31", lambda r: int(r["k"]) >= 16)):
            sh = [float(np.mean([lab[r["id"]][0] == "regular_near" for r in rs if int(r["rho_index"]) == j and sel(r)]))
                  for j in range(len(H.LADDER))]
            half[name] = S.rho50_from_curve(H.LADDER, sh)
        near = near_rungs(r50)
        nr = [r for r in rs if int(r["rho_index"]) in near]
        labs = collections.Counter(lab[r["id"]][0] for r in nr)
        close_pair = collections.Counter(r.get("event_pair") for r in nr if lab[r["id"]][0] == "close")
        lost_t = [r["t_end"] for r in nr if lab[r["id"]][0] in ("close", "escape", "steplimit")]
        jn = int(np.argmin([abs(math.log(r / r50)) for r in H.LADDER]))
        lin_rel = [r["linear"][str(H.HORIZON)]["excursion"] / r["rho"] for r in rs
                   if r.get("linear") and r["rho"] <= 1e-3 * (1 + 1e-9)]
        pr = o["prediction"]
        ok = pr.get("status") == "ok"
        row = {"id": oid, "origin": o["origin"], "group": o["group"], "q_in": o["q_in"], "q_out": o["q_out"], "X": o["X"],
               "X_band": H.x_band(o["X"]), "m1": o["masses"][0], "m2": o["masses"][1], "m3": o["masses"][2],
               "verdict": o["verdict"], "mu": o["mu"], "margin": o["margin"], "in_scope": o["scope"]["in_scope"],
               "twist_status": o["twist_status"], "K": o["K"], "ell": o["ell"], "d_min": o["d_min"], "r_max": o["r_max"],
               "steps_per_period": o["steps_per_period"],
               "predictions_written_before_any_neighbour_run_of_this_orbit": not o["radii_measured_before_this_file"]}
        if ok:
            row.update({"omega_1": o["omega"][0], "omega_2": o["omega"][1], "sigma_1": o["sigma"][0], "sigma_2": o["sigma"][1],
                        "tau_err_rel": o["tau_err_rel"], "delta4": o["delta4"], "delta4_k": " ".join(str(v) for v in o["delta4_k"]),
                        "turns_of_slower_angle": o["turns_of_slower_angle"], "beats_of_the_two_angles": o["beats_of_the_two_angles"],
                        "rho_geo": pr["rho_geo"], "rho_S2": pr["rho_S2"], "rho_cov_c": pr["rho_cov_c"], "rho_self": pr["rho_self"],
                        "rho_tw": pr["rho_tw"], "rho_geo_no_fraction": pr["rho_geo_no_fraction"],
                        "rho_geo_main_line": pr["rho_geo_main_line_k1_k2_n"], "rho_geo_main_line_order": pr["rho_geo_main_line_order"],
                        "rho_geo_main_line_weight": pr["rho_geo_main_line_weight"],
                        "S2_pair": " ".join(str(v) for v in pr["S2_pair_k1_k2_k0_mode"]),
                        "E_perp": o["E_perp"], "PE": o["PE"], "PE_binds": o["PE_binds"],
                        "rho_geo_times_E_perp_over_1p41": o["rho_geo_times_E_perp_over_C_E"],
                        "h2_max": o["h2_max"], "h3_max": o["h3_max"],
                        "h2_k": " ".join(str(v) for v in o["nf_terms"]["quadratic"][0]["k"]),
                        "h2_divisor": o["nf_terms"]["quadratic"][0]["divisor"],
                        "h3_k": " ".join(str(v) for v in o["nf_terms"]["cubic"][0]["k"]),
                        "h3_divisor": o["nf_terms"]["cubic"][0]["divisor"],
                        "kappa_exact": o["kappa_exact"], "N3": o["N3"], "rho_geo_over_N3": o["rho_geo_over_N3"],
                        "eps2_at_rho_geo": o["eps2_at_rho_geo"], "eps3_at_rho_geo": o["eps3_at_rho_geo"],
                        "rho_S3_round1": o["rho_S3_round1"]})
            for c in H.C_N_LIST:
                row["PN_%g" % c] = o["PN"]["%g" % c]
                row["PN_%g_binds" % c] = o["PN_binds"]["%g" % c]
        row.update({"rho50": r50, "code": code, "rho50_1000": r50m, "code_1000": codem,
                    "fall_lo": H.LADDER[fall[0]] if fall else None, "fall_hi": H.LADDER[fall[1]] if fall else None,
                    "sampling_sd_log10_rho50": sd_boot, "share_of_resamples_inside_the_ladder": boot_ok,
                    "rho50_k_0_15": half["k_0_15"][0], "code_k_0_15": half["k_0_15"][1],
                    "rho50_k_16_31": half["k_16_31"][0], "code_k_16_31": half["k_16_31"][1],
                    "max_share": max(c["share"] for c in cur),
                    "largest_rung_with_share_at_least_half": max([c["rho"] for c in cur if c["share"] >= 0.5], default=None),
                    "share_at_top_rung": cur[-1]["share"],
                    "near_rungs": len(near), "near_neighbours": len(nr),
                    "near_regular_near": labs.get("regular_near", 0), "near_regular_not_near": labs.get("regular_not_near", 0),
                    "near_chaotic": labs.get("chaotic", 0), "near_unreliable": labs.get("unreliable", 0),
                    "near_escape": labs.get("escape", 0), "near_close": labs.get("close", 0),
                    "near_steplimit": labs.get("steplimit", 0), "near_fail": labs.get("fail", 0),
                    "near_close_outer_heavier_inner": close_pair.get(0, 0), "near_close_outer_lighter_inner": close_pair.get(1, 0),
                    "near_close_inner_pair": close_pair.get(2, 0),
                    "near_lost_end_time_median_periods": float(np.median(lost_t)) if lost_t else None,
                    "level_shift_median_at_rung_nearest_rho50": cur[jn]["level_shift_median"],
                    "level_shift_median_at_0p1": cur[H.LADDER.index(0.1)]["level_shift_median"],
                    "level_shift_median_at_0p316": cur[H.LADDER.index(0.316)]["level_shift_median"],
                    "E_stored_median_up_to_1e-3": float(np.median(lin_rel)) if lin_rel else None})
        if ok and code == 0:
            for name, val in (("rho_geo", pr["rho_geo"]), ("rho_S2", pr["rho_S2"]), ("rho_cov_c", pr["rho_cov_c"]), ("PE", o["PE"]),
                              ("PN_5.25", o["PN"]["5.25"])):
                row["x_" + name] = math.log10(r50 / val)
            kap = o["kappa_exact"]
            row["eps2_at_rho50"] = o["h2_max"] * math.sqrt(kap) * r50
            row["eps3_at_rho50"] = o["h3_max"] * kap * r50 * r50
            row["rho50_times_E_perp"] = r50 * o["E_perp"]
            row["rho50_over_N3"] = r50 / o["N3"]
        orbit_rows.append(row)
        for c, cm in zip(cur, cur_mid):
            curve_rows.append({"id": oid, "group": o["group"], "X": o["X"], **{k: v for k, v in c.items()}, "share_1000": cm["share"]})
        for r in rs:
            h2 = (r.get("horizons") or {}).get(str(H.HORIZON)) or {}
            lin = (r.get("linear") or {}).get(str(H.HORIZON)) or {}
            nb_rows.append({"neighbour": r["id"], "orbit": oid, "group": o["group"], "X": o["X"],
                            "source": "experiment 116" if "|" + H.TAG + "|" in r["id"] else "stored, experiment 114, stage " + r["stage_114"],
                            "rho_index": int(r["rho_index"]), "rho": float(r["rho"]), "k": int(r["k"]),
                            "status": r.get("status"), "event_pair": r.get("event_pair"),
                            "close_pair": H.EVENT_PAIRS.get(r.get("event_pair")) if r.get("status") == "close" else None,
                            "t_end_periods": r.get("t_end"), "label_2000": lab[r["id"]][0], "label_1000": lab[r["id"]][1],
                            "megno_2000": h2.get("megno"), "energy_err": r.get("energy_err"), "excursion_2000": h2.get("excursion"),
                            "excursion_end": r.get("excursion_end"), "linear_excursion_2000": lin.get("excursion"),
                            "linear_span": lin.get("span"), "level_shift": r.get("level_shift"), "phase": r.get("phase"),
                            "r_min_over_dmin": r.get("r_min_over_dmin"), "r_max_over_rmax": r.get("r_max_over_rmax"),
                            "cpu_seconds": (r.get("cpu_integrate") or 0.0) + (r.get("cpu_indicators") or 0.0)})
    ot = pd.DataFrame(orbit_rows)
    ot.to_csv(H.OUT / "dev_orbit_table.csv", index=False)
    pd.DataFrame(curve_rows).to_csv(H.OUT / "dev_share_curves.csv", index=False)
    pd.DataFrame(nb_rows).to_parquet(H.OUT / "dev_neighbour_table.parquet", index=False)
    ins = ot[ot["group"] == "in_scope"]
    print("orbits %d (in scope %d, linearly unstable %d); neighbour rows %d" % (
        len(ot), len(ins), int((ot["group"] == "linearly_unstable").sum()), len(nb_rows)))
    print("in scope: rho_50 inside the ladder for %d of %d; rho_50 from %.4g to %.4g, median %.4g; sd of log10 %.3f" % (
        int((ins["code"] == 0).sum()), len(ins), ins["rho50"].min(), ins["rho50"].max(), ins["rho50"].median(),
        float(np.std(np.log10(ins["rho50"]), ddof=1))))
    print("median sampling sd of log10 rho_50 (resampled neighbours): %.3f" % float(ins["sampling_sd_log10_rho50"].median()))
    un = ot[ot["group"] == "linearly_unstable"]
    print("linearly unstable: largest share at any rung, per orbit:", [round(float(v), 3) for v in un["max_share"]])


if __name__ == "__main__":
    main()
