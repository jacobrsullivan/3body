"""Experiment 115: assembled tables for the scoring and attack steps. DEVELOPMENT PHASE.

lagrange()   the 55 linearly stable Lagrange development orbits: parameters, the measured radius
             recomputed by v01_radii.py, this experiment's own E_lin and candidate radii
             (v02_frames.py), and a v_lib.Scored object over the share curves of v01_radii.py.
catalogue()  the 307 orbits of the five catalogue development sets: measured radius and share
             curves of the master table (experiment 104, label v2, final horizon), this
             experiment's own E_lin and candidate radii, and one Scored object per set.
"""
from __future__ import annotations

import v_lib as V
from v_lib import np


def split_halves(dev_ids):
    """Tuning and scoring half as experiment 113 defines them: the 48 linearly stable draws sorted
    by id, permuted with numpy.random.default_rng([20261231, 2]); the opening 24 and the other 24."""
    ids = sorted(dev_ids)
    perm = np.random.default_rng([20261231, 2]).permutation(len(ids))
    tune = {ids[i] for i in perm[:len(ids) // 2]}
    return tune, set(ids) - tune


def lagrange():
    import pandas as pd
    fr = pd.read_csv(V.OUT / "frames.csv")
    fr = fr[fr["set"] == "lagrange"].set_index("id")
    rad = pd.read_csv(V.OUT / "radii.csv").set_index("id")
    sh = pd.read_csv(V.OUT / "share_curves.csv")
    prep = {p["id"]: p for p in V.read_jsonl(V.R113 / "dev_prep.jsonl")}
    prep.update({p["id"]: p for p in V.read_jsonl(V.R111 / "pilot_prep.jsonl")})
    rows = []
    for oid in fr.index:
        p = prep[oid]
        g, tw, orb = p["given"], p["twist"], p["orb"]
        m = orb["masses"]
        rows.append({"id": oid, "group": "pilot" if oid.startswith("lag111") else "dev", "beta": g["beta"], "q": g["q_m3_over_m2"],
                     "e": g["eccentricity"], "m1": m[0], "m2": m[1], "m3": m[2], "ell": orb["ell"], "u": orb["u"], "r_max": orb["r_max"],
                     "omega_1": tw["omega"][0], "omega_2": tw["omega"][1], "sigma_1": int(tw["sigma"][0]), "sigma_2": int(tw["sigma"][1]),
                     "U": tw["action_unit"], "tau_hat_11": tw["tau_hat"][0][0], "tau_hat_12": tw["tau_hat"][0][1], "tau_hat_22": tw["tau_hat"][1][1],
                     "margin": tw["margin"]})
    df = pd.DataFrame(rows).set_index("id").join(fr.drop(columns=["set"])).join(rad[["rho50", "code", "rho50_1000", "rho50_odd_k", "rho50_even_k"]])
    df = df.reset_index()
    tune, score = split_halves(df[df.group == "dev"].id)
    df["half"] = ["tuning" if i in tune else "scoring" if i in score else "pilot" for i in df.id]
    pos = {o: i for i, o in enumerate(df.id)}
    s = sh[sh.id.isin(pos)]
    S = V.Scored(df.id, df.rho50, df.code, [pos[o] for o in s.id], s.rho, s.share)
    return df, S


def catalogue():
    import pandas as pd
    fr = pd.read_csv(V.OUT / "frames.csv")
    fr = fr[fr["set"] != "lagrange"].rename(columns={"id": "orbit_id"})
    master = pd.read_parquet(V.R104 / "dev_orbits.parquet")
    shares = pd.read_parquet(V.R104 / "dev_share_curves.parquet")
    pred = pd.read_csv(V.R106 / "predictions.csv")
    keep = ["set", "orbit_id", "m1", "m2", "m3", "ell", "omega_1", "omega_2", "kappa_exact", "L", "turns_slow_angle",
            "rho50_v2_final", "rho50_code_v2_final", "rho50_v2_half", "n_final"]
    df = fr.merge(master[keep], on=["set", "orbit_id"], how="left").merge(
        pred[["set", "orbit_id", "rho_geo", "rho_S2", "rho_cov_c", "aLb"]].rename(
            columns={"rho_geo": "rho_geo_106", "rho_S2": "rho_S2_106", "rho_cov_c": "rho_cov_c_106"}), on=["set", "orbit_id"], how="left")
    df = df.rename(columns={"rho50_v2_final": "rho50", "rho50_code_v2_final": "code"})
    out = {}
    for name in V.SET_ORDER:
        d = df[df["set"] == name].reset_index(drop=True)
        pos = {o: i for i, o in enumerate(d.orbit_id)}
        s = shares[(shares["set"] == name) & shares.orbit_id.isin(pos)]
        out[name] = (d, V.Scored(d.orbit_id, d.rho50, d.code, [pos[o] for o in s.orbit_id], s.rho, s.share_v2_final))
    return df, out
