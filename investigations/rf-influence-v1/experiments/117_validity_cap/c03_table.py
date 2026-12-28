"""Experiment 117, step 3: one table of the 362 development orbits with every form of the
normal-form distance.

DEVELOPMENT PHASE, exploratory. Reads the section files of step 1, the stored quantities of the
orbits (h2_max, h3_max of the stored twist; kappa_exact of experiments 104 and 113; rho_geo, E_perp
and the measured radius as assembled by experiment 115) and the stored mode projections of
experiment 113 (for the cloud form). Integrates nothing.

Run from the campaign folder (about 1 minute, one process):
    .env/bin/python -B experiments/117_validity_cap/c03_table.py
Writes results/117_validity_cap/orbit_table.csv and table_checks.json.
"""
from __future__ import annotations

import math

import c_lib as CL
import validity_cap as VC
from c_lib import V, np


def main():
    import pandas as pd
    import v_data as D
    print(CL.BANNER, flush=True)
    lag, _ = D.lagrange()
    cat, _ = D.catalogue()
    dev = pd.read_csv(V.R113 / "dev_orbit_table.csv").set_index("id")
    master = pd.read_parquet(V.R104 / "dev_orbits.parquet").set_index(["set", "orbit_id"])
    rows = []
    for _, r in lag.iterrows():
        rows.append({"set": "lagrange", "id": r.id, "half": r.half, "beta": r.beta, "q": r.q, "e": r.e, "m1": r.m1, "m2": r.m2, "m3": r.m3,
                     "omega_1": r.omega_1, "omega_2": r.omega_2, "rho50": r.rho50, "code": int(r.code), "rho_geo": r.rho_geo, "rho_S2": r.rho_S2,
                     "E_perp": r.E_perp, "kappa_exact": float(dev.loc[r.id, "kappa_exact"]), "kappa_exact_115": r.kappa_exact_here,
                     "kappa_1": float(dev.loc[r.id, "kappa_1"]), "kappa_2": float(dev.loc[r.id, "kappa_2"]),
                     "rho_geo_main_line": str(dev.loc[r.id, "rho_geo_main_line"]), "K": 1})
    for _, r in cat.iterrows():
        mr = master.loc[(r["set"], r.orbit_id)]
        rows.append({"set": r["set"], "id": r.orbit_id, "half": "", "beta": math.nan, "q": math.nan, "e": math.nan, "m1": r.m1, "m2": r.m2, "m3": r.m3,
                     "omega_1": r.omega_1, "omega_2": r.omega_2, "rho50": r.rho50, "code": int(r.code), "rho_geo": r.rho_geo, "rho_S2": r.rho_S2,
                     "E_perp": r.E_perp, "kappa_exact": float(mr.kappa_exact), "kappa_exact_115": r.kappa_exact_here,
                     "kappa_1": float(mr.kappa_1), "kappa_2": float(mr.kappa_2), "rho_geo_main_line": "", "K": 3 if r["set"] == "R3" else 1})
    its = CL.items()
    stored = {(it["set"], it["id"]): it["twist"] for it in its}
    km = {(it["set"], it["id"]): (int(it["K"]), tuple(int(x) for x in it["m"])) for it in its}
    out = []
    partial = "--partial" in __import__("sys").argv            # trial runs while step 1 is unfinished
    for row in rows:
        if partial and not (CL.SECT / f"{row['set']}__{CL.safe_name(row['id'])}.npz").exists():
            continue
        z = CL.load_section_file(row["set"], row["id"])
        kap = row["kappa_exact"]
        n = len(z["wsec"])
        assert n == CL.P_SECTIONS
        d = dict(row)
        d["h2_rec"], d["h3_rec"] = float(z["h2_stored"]), float(z["h3_stored"])
        d["h2_rec_again"], d["h3_rec_again"] = float(z["default_h2"][0]), float(z["default_h3"][0])
        d["N3"], d["N2"] = VC.N3(d["h3_rec"], kap), VC.N2(d["h2_rec"], kap)
        d["N23"] = VC.N23(d["h2_rec"], d["h3_rec"], kap)
        # cloud form at the record's section, default chart, with the stored mode projections
        c, w = CL.stored_frame(row["set"], row["id"])
        a, wt = VC.geo_cloud(c, w)
        lam = VC.level_at_half_weight(VC.cubic_levels(z["default_cub_pow"][0], a), wt)
        d["N3c"] = 1.0 / math.sqrt(lam) if lam > 0 else math.nan
        d["kappa_from_stored_c"] = float((((np.abs(c) ** 2).sum(axis=(1, 2))) / 4.0) @ w)
        tau_ref = np.array(stored[(row["set"], row["id"])]["tau"], float)
        d["tau_start_vs_stored"] = float(np.abs(z["default_tau"][0] - tau_ref).max() / np.abs(tau_ref).max())
        for ch in ("default", "norm"):
            ok = VC.reliable_sections(z[f"{ch}_tau"], tau_ref, z[f"{ch}_omega"], z["omega_stored"])
            d[f"reliable_{ch}"] = int(ok.sum())
            d[f"reliable_weight_{ch}"] = float(z["wsec"][ok].sum())
            d[f"start_reliable_{ch}"] = bool(ok[0])
            if not ok.any():
                continue
            h3, h2, ws = z[f"{ch}_h3"], z[f"{ch}_h2"], z["wsec"]
            idx = np.flatnonzero(ok)
            g = int(idx[np.argmax(h3[ok])])
            d[f"h3_{ch}_start"], d[f"h3_{ch}_worst"], d[f"h3_{ch}_typ"] = float(h3[0]), float(h3[ok].max()), CL.weighted_median(h3[ok], ws[ok])
            d[f"h3_{ch}_best"] = float(h3[ok].min())
            d[f"h2_{ch}_start"], d[f"h2_{ch}_worst"], d[f"h2_{ch}_typ"] = float(h2[0]), float(h2[ok].max()), CL.weighted_median(h2[ok], ws[ok])
            d[f"h2_{ch}_best"] = float(h2[ok].min())
            d[f"worst_section_{ch}"] = g
            d[f"worst_tfrac_{ch}"] = float(z["tfrac"][g])
            # which resonance vector gives h3_max, at the starting section and at the worst reliable one
            for tag, gg in (("start", 0), ("worst", g)):
                ch_h, ch_d = z[f"{ch}_cub_h"][gg], z[f"{ch}_cub_div"][gg]
                j = int(np.argmax(ch_h))
                others = np.delete(ch_h, j)
                d[f"k3_{ch}_{tag}"] = "%d,%d" % CL.K_CUB[j]
                d[f"div3_{ch}_{tag}"] = float(ch_d[j])
                d[f"runner_up_ratio_{ch}_{tag}"] = float(ch_h[j] / others.max())
                d[f"is_min_divisor_{ch}_{tag}"] = bool(j == int(np.argmin(ch_d)))
                d[f"kmin3_{ch}_{tag}"] = "%d,%d" % CL.K_CUB[int(np.argmin(ch_d))]
                d[f"min_div3_{ch}_{tag}"] = float(ch_d.min())
                d[f"numerator_max_{ch}_{tag}"] = float((ch_h * ch_d).max())
            d[f"h3_{ch}_tol15_rel"] = float(abs(float(z[f"{ch}_h3_tol15"]) / h3[0] - 1.0)) if f"{ch}_h3_tol15" in z else math.nan
            d[f"h2_{ch}_tol15_rel"] = float(abs(float(z[f"{ch}_h2_tol15"]) / h2[0] - 1.0)) if f"{ch}_h2_tol15" in z else math.nan
            tau = z[f"{ch}_tau"]
            d[f"tau_spread_reliable_{ch}"] = float(np.abs(tau[ok] - tau_ref).max() / np.abs(tau_ref).max())
            d[f"omega_spread_reliable_{ch}"] = float(np.abs(z[f"{ch}_omega"][ok] - z["omega_stored"]).max())
        d["tau_norm_vs_default"] = float(np.abs(z["norm_tau"][0] - z["default_tau"][0]).max() / np.abs(z["default_tau"][0]).max())
        d["N3_worst"], d["N3_typ"], info = VC.N3_orbit_from_sections(z["norm_h3"], z["wsec"], kap, z["norm_tau"], tau_ref, z["norm_omega"], z["omega_stored"])
        d["report_apart"] = bool(info["report_apart"])
        # the form added after the scores: the nearest resonance line left out (validity_cap.h3_off_nearest_line)
        K_, m_ = km[(row["set"], row["id"])]
        d["K"], d["m_1"], d["m_2"] = K_, m_[0], m_[1]
        hx = np.array([VC.h3_off_nearest_line(z["norm_cub_h"][g], z["omega_stored"], K_, m_)[0] for g in range(n)])
        i0 = VC.h3_off_nearest_line(z["norm_cub_h"][0], z["omega_stored"], K_, m_)[1]
        d["N3x_worst"], d["N3x_typ"], _ = VC.N3_orbit_from_sections(hx, z["wsec"], kap, z["norm_tau"], tau_ref, z["norm_omega"], z["omega_stored"])
        d["nearest_line_vector"], d["nearest_line_divisor"] = "%d,%d" % i0["nearest_vector"], i0["divisor"]
        d["nearest_line_vectors_left_out"] = len(i0["left_out"])
        d["N3_norm_start"] = VC.N3(d["h3_norm_start"], kap)
        d["N2_norm_worst"] = VC.N2(d["h2_norm_worst"], kap)
        d["N2_norm_typ"] = VC.N2(d["h2_norm_typ"], kap)
        d["cpu_sections"] = float(z["cpu"])
        d["state_diff"] = float(z["state_diff"])
        out.append(d)
    df = pd.DataFrame(out)
    df.to_csv(CL.OUT / "orbit_table.csv", index=False)
    rel = lambda a, b: float(np.nanmax(np.abs(np.asarray(a, float) / np.asarray(b, float) - 1.0)))
    chk = {"banner": CL.BANNER, "orbits": int(len(df)), "by set": df.groupby("set").size().to_dict(),
           "h3_max recomputed at the record's start (default chart) / stored: largest relative difference": rel(df.h3_rec_again, df.h3_rec),
           "h2_max recomputed / stored: largest relative difference": rel(df.h2_rec_again, df.h2_rec),
           "kappa_exact stored / kappa of experiment 115: largest relative difference": rel(df.kappa_exact, df.kappa_exact_115),
           "kappa_exact stored / from the stored mode projections of experiment 113: largest relative difference": rel(df.kappa_exact, df.kappa_from_stored_c),
           "twist matrix recomputed at the record's start (default chart) / stored: largest relative difference": float(df.tau_start_vs_stored.max()),
           "twist matrix, chart of the neighbour draw against default chart, record's start: largest relative difference": float(df.tau_norm_vs_default.max()),
           "reliable sections (twist within 1e-3 of the stored twist, angles within 1e-6 turns), chart of the neighbour draw, by set: smallest, median, orbits with all 16, orbits below 8":
               {s_: [int(g_.reliable_norm.min()), float(g_.reliable_norm.median()), int((g_.reliable_norm == 16).sum()), int((g_.reliable_norm < 8).sum())] for s_, g_ in df.groupby("set")},
           "the same, default chart": {s_: [int(g_.reliable_default.min()), float(g_.reliable_default.median()), int((g_.reliable_default == 16).sum()),
                                             int((g_.reliable_default < 8).sum())] for s_, g_ in df.groupby("set")},
           "time weight of the reliable sections, chart of the neighbour draw, by set: smallest, median":
               {s_: [float(g_.reliable_weight_norm.min()), float(g_.reliable_weight_norm.median())] for s_, g_ in df.groupby("set")},
           "record's starting section not reliable (orbits): default chart, chart of the neighbour draw": [int((~df.start_reliable_default).sum()), int((~df.start_reliable_norm).sum())],
           "orbits reported apart (4 to 7 reliable sections)": int(df.report_apart.sum()),
           "undefined N (NaN) by form": {k: int(df[k].isna().sum()) for k in ("N3", "N2", "N23", "N3c", "N3_worst", "N3_typ", "N3x_worst", "N3x_typ")},
           "CPU seconds of step 1": float(df.cpu_sections.sum())}
    CL.write_json(CL.OUT / "table_checks.json", chk)
    import json
    print(json.dumps(chk, indent=1))


if __name__ == "__main__":
    main()
