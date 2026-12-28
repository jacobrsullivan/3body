"""DEVELOPMENT, exploratory. Step 3: every candidate radius for every development orbit.

Reads results/104_dev_master/ (dev_orbits.parquet, jets/, dev_neighbours.parquet: the columns set,
orbit_id, in_share_curve, rho, I1_hat, I2_hat only, i.e. the first-order actions of the stored
draws and no outcome) and results/105_refine_widths/design/.  Writes
results/105_refine_widths/candidates.csv (one row per (set, orbit), one column per candidate),
zones_mean_ray.csv (one row per (set, orbit, resonance line)) and coefficients.csv.

Run:  nice -n 5 .env/bin/python experiments/105_refine_widths/w03_candidates.py --workers 5
"""
from __future__ import annotations

import argparse
import math
import multiprocessing as mp
import time

import numpy as np
import pandas as pd

import candidate as C
import w_lib as W

QS = (0.1, 0.16, 0.2, 0.25, 0.3, 0.4, 0.5)


def work(item):
    r, jet, c, w, E_draw = item
    om, sig, tau = jet["omega"], [int(s) for s in jet["sigma"]], jet["tau"]
    A = W.ham_coeffs(jet)
    kap = (r["kappa_1"], r["kappa_2"])
    out = {"set": r["set"], "orbit_id": r["orbit_id"]}
    # references
    out["rho_S2"] = r["rho_S2"]
    out["aLb"] = 10 ** W.L_LOG10_A * r["L"] ** W.L_B
    # axis frame
    U, ke = r["U"], r["kappa_exact"]
    out["axis_S2_check"] = C.s2_axis(om, sig, tau, U, ke)
    out["axis_le2"] = C.s2_axis(om, sig, tau, U, ke, lambda ln: ln["order"] <= 2)
    out["axis_le3"] = C.s2_axis(om, sig, tau, U, ke, lambda ln: ln["order"] <= 3)
    out["axis_single34"] = C.s2_axis(om, sig, tau, U, ke,
                                     lambda ln: ln["order"] <= 2 or ln["k"][0] == 0 or ln["k"][1] == 0)
    # mean ray
    mr = C.mean_ray(om, sig, tau, A, kap)
    for k in ("centre_all", "centre_le2", "inner_all", "inner_3", "inner_4", "outer_first", "overlap"):
        out["ray_" + k] = mr[k]
    tk = {ln["k"]: W.tau_without(jet, [ln["k"]]) for ln in W.lines(om) if ln["order"] == 3}
    for tag, kw in (("tauk", {"tau_k": tk}), ("x", {"xterm": True}), ("tauk_x", {"tau_k": tk, "xterm": True})):
        m2 = C.mean_ray(om, sig, tau, A, kap, **kw)
        for k in ("inner_all", "overlap"):
            out[f"ray_{k}_{tag}"] = m2[k]
    zrows = []
    for z in mr["_zones"]:
        zrows.append({"set": r["set"], "orbit_id": r["orbit_id"], "k1": z["k"][0], "k2": z["k"][1], "k0": z["k0"],
                      "order": z["order"], "d": z["d"], "a": z["a"], "M": z["M"], "A_k": z["A"], "F_per_rho_n": z["F1"],
                      "W": z["W"], "rho_c": z["rho_c"], "rho_in": z["rho_in"], "rho_out": z["rho_out"],
                      "kind": "single" if 0 in z["k"] else ("definite" if z["k"][0] * sig[0] * z["k"][1] * sig[1] < 0 else "indefinite")})
    crows = [{"set": r["set"], "orbit_id": r["orbit_id"], "k1": k[0], "k2": k[1], "order": abs(k[0]) + abs(k[1]),
              "A_k": v["A"], "spread": v["spread"], "n_estimates": len(v["est"])} for k, v in A.items()]
    # coverage on the fixed design (orbit alone)
    kapd, wtd = C.design_rays(c, w, C.N_DIR)
    for q in QS:
        out[f"cov_centre_q{int(round(q * 100)):02d}"] = C.rho_cov(om, sig, tau, kapd, wtd, share=q)
    out["cov_centre"] = out["cov_centre_q50"]
    out["cov_le2_exact"] = C.rho_cov(om, sig, tau, kapd, wtd, max_line_order=2)
    out["cov_le3_exact"] = C.rho_cov(om, sig, tau, kapd, wtd, max_line_order=3)
    kapz, wtz = C.design_rays(c, w, C.N_DIR_ZONE)
    cz = C.coverage_zone(om, sig, tau, A, kapz, wtz)
    for k, v in cz.items():
        out["covz_" + k] = v
    for q in (0.25,):
        cz = C.coverage_zone(om, sig, tau, A, kapz, wtz, share=q)
        for k in ("zone_now", "zone_cum", "overlap_cum"):
            out[f"covz_{k}_q25"] = cz[k]
    # the same rules on the stored draws of the measurement (cross-check; needs the draw)
    wte = np.full(len(E_draw), 1.0 / len(E_draw))
    kape = np.abs(E_draw) / (2 * math.pi)
    out["draw_centre"] = C.rho_cov(om, sig, tau, kape, wte)
    cz = C.coverage_zone(om, sig, tau, A, kape, wte)
    for k in ("zone_now", "zone_cum", "overlap_cum"):
        out["draw_" + k] = cz[k]
    return out, zrows, crows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--workers", type=int, default=5)
    args = ap.parse_args()
    t0 = time.time()
    df, jets = W.load()
    banned = W.test_ids()
    assert not any(o in banned for o in df["orbit_id"])
    des = {}
    for s in W.SETS_ALL:
        z = np.load(W.OUT / "design" / f"{s}.npz")
        for i, oid in enumerate(z["orbit_id"]):
            des[(s, str(oid))] = (z["c"][i], z["w"][i])
    nb = pd.read_parquet(W.MASTER / "dev_neighbours.parquet",
                         columns=["set", "orbit_id", "in_share_curve", "rho", "I1_hat", "I2_hat"])
    nb = nb[nb["in_share_curve"] & nb["I1_hat"].notna()]
    grp = {k: v for k, v in nb.groupby(["set", "orbit_id"])}
    items = []
    cols = ["set", "orbit_id", "kappa_1", "kappa_2", "kappa_exact", "U", "rho_S2", "L"]
    for r in df[cols].to_dict("records"):
        key = (r["set"], r["orbit_id"])
        g = grp[key]
        E = np.column_stack([g.I1_hat.to_numpy(), g.I2_hat.to_numpy()]) * r["U"] / (g.rho.to_numpy() ** 2)[:, None]
        items.append((r, jets[key], des[key][0], des[key][1], E))
    rows, zrows, crows = [], [], []
    with mp.Pool(max(1, min(args.workers, 5))) as pool:
        for i, (o, z, c) in enumerate(pool.imap(work, items, chunksize=2)):
            rows.append(o)
            zrows += z
            crows += c
            if (i + 1) % 50 == 0:
                print(i + 1, "of", len(items), round(time.time() - t0), "s", flush=True)
    cand = pd.DataFrame(rows)
    assert (cand["set"].values == df["set"].values).all() and (cand["orbit_id"].values == df["orbit_id"].values).all()
    rel = np.abs(cand["axis_S2_check"] / cand["rho_S2"] - 1).max()
    print("axis_S2_check against stored rho_S2: largest relative difference", rel)
    cand.to_csv(W.OUT / "candidates.csv", index=False)
    pd.DataFrame(zrows).to_csv(W.OUT / "zones_mean_ray.csv", index=False)
    cf = pd.DataFrame(crows)
    cf.to_csv(W.OUT / "coefficients.csv", index=False)
    chk = {"n_rows": len(cand), "axis_S2_check_max_rel_diff": float(rel),
           "A_spread_order3_median": float(cf[(cf.order == 3) & (cf.n_estimates > 1)].spread.median()),
           "A_spread_order3_max": float(cf[(cf.order == 3) & (cf.n_estimates > 1)].spread.max()),
           "A_spread_order4_median": float(cf[(cf.order == 4) & (cf.n_estimates > 1)].spread.median()),
           "A_spread_order4_p99": float(cf[(cf.order == 4) & (cf.n_estimates > 1)].spread.quantile(0.99)),
           "A_spread_order4_max": float(cf[(cf.order == 4) & (cf.n_estimates > 1)].spread.max()),
           "tau_without_nothing_equals_stored_max_rel": float(max(
               np.abs(W.tau_without(j, []) - j["tau"]).max() / np.abs(j["tau"]).max() for j in jets.values())),
           "seconds": time.time() - t0}
    # the order-4 coefficients without the symplectic completion of the quadratic step, for the record
    sp = []
    for j in jets.values():
        jj = dict(j)
        jj["den3"] = np.zeros_like(j["den3"])
        for k, v in W.ham_coeffs(jj).items():
            if abs(k[0]) + abs(k[1]) == 4 and len(v["est"]) > 1:
                sp.append(v["spread"])
    chk["A_spread_order4_median_without_symplectic_completion"] = float(np.median(sp))
    W.dump(chk, W.OUT / "candidates_check.json")
    print(chk)


if __name__ == "__main__":
    main()
