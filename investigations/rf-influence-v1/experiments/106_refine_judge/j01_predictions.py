"""Experiment 106, step 1: every candidate radius for every development orbit, from the judge's
own functions (candidates.py), and a comparison with the values the three attempts stored.

DEVELOPMENT PHASE, EXPLORATORY. Reads:
  results/104_dev_master/dev_orbits.parquet                    omega, sigma, tau, U, kappa_exact, L
  results/105_refine_geometry/cmodes/<set>__<id>.npz           c_j(phi), weights (complex128; 401 orbits)
  results/105_refine_widths/design/<set>.npz                   the same, stored independently (complex64; 441)
  results/105_refine_geometry/primitive.csv                    K and m per orbit
  the per-orbit candidate tables of the three attempts         (comparison only)
Writes results/106_refine_judge/predictions.csv, predictions_check.json.

No orbit of the coming frozen test is computed on (asserted in j_lib.load_orbits). Nothing is
integrated: the mode projections are read as the attempts stored them and cross-checked between
the two attempts that stored them and against kappa_1, kappa_2 of experiment 104.
"""
from __future__ import annotations

import argparse
import sys
import time
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import pandas as pd

import j_lib as J
import candidates as C

GEO = J.ROOT / "results" / "105_refine_geometry"
WID = J.ROOT / "results" / "105_refine_widths"
EMP = J.ROOT / "results" / "105_refine_empirical"

_W = {}


def widths_design(set_name):
    if set_name not in _W:
        z = np.load(WID / "design" / f"{set_name}.npz")
        _W[set_name] = ({str(o): i for i, o in enumerate(z["orbit_id"])}, z["c"], z["w"])
    return _W[set_name]


def mode_projections(set_name, orbit_id):
    """c (G, 2, 4), w (G,), source, and the largest relative difference between the two stored copies."""
    ids, cw, ww = widths_design(set_name)
    i = ids[orbit_id]
    c2, w2 = cw[i].astype(np.complex128), ww[i].astype(float)
    p = GEO / "cmodes" / f"{set_name}__{orbit_id.replace(':', '_')}.npz"
    if p.exists():
        z = np.load(p)
        c1, w1 = z["c"], z["w"]
        rel = float(np.max(np.abs(c1 - c2)) / np.max(np.abs(c1)))
        relw = float(np.max(np.abs(w1 / w1.sum() - w2 / w2.sum())) / np.max(w1 / w1.sum()))
        return c1, w1, "geometry", rel, relw
    return c2, w2, "widths", np.nan, np.nan


def work(row):
    om = (row["omega_1"], row["omega_2"])
    sg = (int(row["sigma_1"]), int(row["sigma_2"]))
    tau = np.array([[row["tau_11"], row["tau_12"]], [row["tau_21"], row["tau_22"]]])
    U, kap = float(row["U"]), float(row["kappa_exact"])
    c, w, src, rel, relw = mode_projections(row["set"], row["orbit_id"])
    wn = w / w.sum()
    k1 = float(np.sum(wn * np.sum(np.abs(c[:, 0, :]) ** 2, axis=1)) / 4)
    k2 = float(np.sum(wn * np.sum(np.abs(c[:, 1, :]) ** 2, axis=1)) / 4)
    K, m = int(row["K"]), (int(row["m_1"]), int(row["m_2"]))
    s2, arg = C.twist_reach(om, sg, tau, U, False)
    s2s, args = C.twist_reach(om, sg, tau, U, True)
    cov = C.rho_cov(om, sg, tau, c, w, 1.0)
    out = {
        "set": row["set"], "orbit_id": row["orbit_id"],
        "rho_S2": C.rho_S2(om, sg, tau, U, kap),
        "aLb": C.rho_aLb(float(row["L"])),
        "rho_self": C.rho_self(om, sg, tau, U, kap),
        "rho_cov": cov,
        "rho_cov_c": C.COV_C_TUNED * cov,
        "rho_geo": C.rho_geo(om, sg, tau, U, c, w, K, m),
        "rho_geo_K1": C.rho_geo(om, sg, tau, U, c, w, 1, (0, 0)),
        "rho_first_prim": C.rho_geo(om, sg, tau, U, c, w, K, m, 1.0, 1.0, 1.0),
        "rho_first": C.rho_geo(om, sg, tau, U, c, w, 1, (0, 0), 1.0, 1.0, 1.0),
        "rho_tw": C.rho_tw(tau, kap),
        "S2_judge": s2, "S2_pair": "" if arg is None else "%d,%d,%d,%d" % arg,
        "S2self_judge": s2s, "S2self_pair": "" if args is None else "%d,%d,%d,%d" % args,
        "K": K, "m_1": m[0], "m_2": m[1],
        "cmodes_source": src, "cmodes_rel_diff_between_attempts": rel, "weights_rel_diff_between_attempts": relw,
        "kappa_1_from_c": k1, "kappa_2_from_c": k2,
    }
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    t0 = time.time()
    df = J.load_orbits()
    prim = pd.read_csv(GEO / "primitive.csv")[["set", "orbit_id", "prim_mult", "m_1", "m_2"]]
    df = df.merge(prim, on=["set", "orbit_id"], how="left")
    # R2 is not in the geometry attempt's files; its 40 records are records of R2b orbits (K = 1 there)
    df["K"] = df["prim_mult"].fillna(1).astype(int)
    df["m_1"] = df["m_1"].fillna(0).astype(int)
    df["m_2"] = df["m_2"].fillna(0).astype(int)
    rows = [r for _, r in df.iterrows()]
    with ProcessPoolExecutor(a.workers) as ex:
        res = list(ex.map(work, rows, chunksize=8))
    P = pd.DataFrame(res)
    J.OUT.mkdir(parents=True, exist_ok=True)
    P.to_csv(J.OUT / "predictions.csv", index=False, float_format="%.12g")

    # ---- comparison with the attempts' stored values ------------------------------------------
    chk = {"n_rows": len(P)}

    def rel(a, b):
        a, b = np.asarray(a, float), np.asarray(b, float)
        ok = np.isfinite(a) & np.isfinite(b)
        return {"n_compared": int(ok.sum()), "max_rel_diff": float(np.max(np.abs(a[ok] / b[ok] - 1))) if ok.any() else None,
                "n_rel_diff_above_1e-6": int((np.abs(a[ok] / b[ok] - 1) > 1e-6).sum()),
                "n_rel_diff_above_1e-3": int((np.abs(a[ok] / b[ok] - 1) > 1e-3).sum())}

    chk["rho_S2_vs_master"] = rel(P["rho_S2"], df["rho_S2"])
    chk["S2_vs_master"] = rel(P["S2_judge"], df["S2"])
    g = pd.read_parquet(GEO / "candidates.parquet")
    mg = P.merge(g, on=["set", "orbit_id"], how="inner", suffixes=("", "_g"))
    chk["rho_geo_vs_geometry_frac_prim"] = rel(mg["rho_geo"], mg["frac_prim"])
    chk["rho_geo_K1_vs_geometry_frac"] = rel(mg["rho_geo_K1"], mg["frac"])
    chk["rho_first_vs_geometry_first"] = rel(mg["rho_first"], mg["first"])
    chk["rho_first_prim_vs_geometry_first_prim"] = rel(mg["rho_first_prim"], mg["first_prim"])
    chk["aLb_vs_geometry_ref_L"] = rel(mg["aLb"], mg["ref_L"])
    w = pd.read_csv(WID / "candidates.csv")
    mw = P.merge(w, on=["set", "orbit_id"], how="inner", suffixes=("", "_w"))
    chk["rho_cov_vs_widths_cov_centre"] = rel(mw["rho_cov"], mw["cov_centre"])
    e = pd.read_csv(EMP / "final_orbits.csv")
    me = P.merge(e, on=["set", "orbit_id"], how="inner", suffixes=("", "_e"))
    chk["rho_self_vs_empirical"] = rel(me["rho_self"], me["rho_self_e"])
    chk["n_rho_self_differs_from_rho_S2"] = int((np.abs(P["rho_self"] / P["rho_S2"] - 1) > 1e-9).sum())
    chk["cov_vs_geometry_first_near_on_other_design"] = rel(mg["rho_cov"], mg["first_near"])
    # the stored mode projections
    chk["cmodes_between_attempts_max_rel_diff"] = float(np.nanmax(P["cmodes_rel_diff_between_attempts"]))
    chk["weights_between_attempts_max_rel_diff"] = float(np.nanmax(P["weights_rel_diff_between_attempts"]))
    chk["n_cmodes_from_geometry"] = int((P["cmodes_source"] == "geometry").sum())
    chk["kappa_1_from_c_vs_master"] = rel(P["kappa_1_from_c"], df["kappa_1"])
    chk["kappa_2_from_c_vs_master"] = rel(P["kappa_2_from_c"], df["kappa_2"])
    # undefined / infinite
    und = {}
    for col in ["rho_S2", "aLb", "rho_self", "rho_cov", "rho_cov_c", "rho_geo", "rho_first_prim", "rho_first", "rho_tw"]:
        v = P[col].to_numpy(float)
        und[col] = {"nan": int(np.isnan(v).sum()), "inf": int(np.isinf(v).sum()), "zero": int((v == 0).sum())}
    chk["undefined_or_infinite_of_441"] = und
    chk["seconds"] = round(time.time() - t0, 1)
    J.dump(chk, J.OUT / "predictions_check.json")
    import json
    print(json.dumps(chk, indent=1))


if __name__ == "__main__":
    sys.exit(main())
