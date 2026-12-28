"""Experiment 118: the seven development sets assembled for scoring. DEVELOPMENT PHASE.

For every orbit: measured rho_50 with its code, the share curve, and five numbers from the orbit
alone (rho_geo, rho_S2, rho_cov x 0.637, E_perp, N3). Where each comes from:

set                 measured radius, share curve                     rho_geo, rho_S2, rho_cov_c         E_perp               N3 = 1 / sqrt(h3_max kappa_exact)
five catalogue sets master table of experiment 104 (label v2,        results/106_refine_judge/          experiment 115       h3_max and kappa_exact of the master
                    final horizon; R3 on its merged ladder)          predictions.csv                    frames.csv           table (the stored preparation)
Lagrange            results/118_cap_judge/lagrange_radii.csv         experiment 115 frames.csv          the same             h3_max of the stored preparation
                    (own code, step 1; equal to experiment 115)                                                              (113, 111), kappa_exact of 115
hier114             results/118_cap_judge/hier_radii.csv             the hashed file of experiment 116                        the same hashed file
                    (own code, step 1; equal to experiment 116)      (dev_predictions.json)

Twelve catalogue orbits, all 55 Lagrange orbits and all 53 hier114 orbits are recomputed with this
experiment's own code in step 2 (recompute.csv); `use_own=True` puts those values in the place of
the stored ones.
"""
from __future__ import annotations

import json

import pandas as pd

import j_lib as J
from j_lib import FC, np

COLS = ["rho_geo", "rho_S2", "rho_cov_c", "E_perp", "N3", "kappa_exact", "h3_max"]


def _own():
    f = J.OUT / "recompute.csv"
    return pd.read_csv(f).set_index("id") if f.exists() else None


def _swap(df, idcol, own):
    """Put the recomputed values of step 2 in the place of the stored ones where they exist."""
    if own is None:
        return df, 0
    df = df.copy()
    hit = df[idcol].isin(own.index)
    for col in COLS:
        df.loc[hit, col] = own.loc[df.loc[hit, idcol], col].to_numpy()
    return df, int(hit.sum())


def catalogue_tables(use_own=False):
    fr = pd.read_csv(J.R115 / "frames.csv")
    fr = fr[fr["set"] != "lagrange"][["set", "id", "E_perp"]].rename(columns={"id": "orbit_id"})
    master = pd.read_parquet(J.R104 / "dev_orbits.parquet")[
        ["set", "orbit_id", "kappa_exact", "h3_max", "rho50_v2_final", "rho50_code_v2_final", "turns_slow_angle", "omega_1", "omega_2"]]
    pred = pd.read_csv(J.R106 / "predictions.csv")[["set", "orbit_id", "rho_geo", "rho_S2", "rho_cov_c", "K"]]
    df = fr.merge(master, on=["set", "orbit_id"], how="left").merge(pred, on=["set", "orbit_id"], how="left")
    df = df.rename(columns={"rho50_v2_final": "rho50", "rho50_code_v2_final": "code"})
    df["N3"] = [FC.N3(h, k) for h, k in zip(df.h3_max, df.kappa_exact)]
    n_own = 0
    if use_own:
        df, n_own = _swap(df, "orbit_id", _own())
    shares = pd.read_parquet(J.R104 / "dev_share_curves.parquet")[["set", "orbit_id", "rho", "share_v2_final", "n"]]
    return df, shares, n_own


def lagrange_table(use_own=False):
    fr = pd.read_csv(J.R115 / "frames.csv")
    fr = fr[fr["set"] == "lagrange"][["id", "kappa_exact_here", "E_perp", "rho_geo", "rho_S2", "rho_cov_c"]].rename(
        columns={"kappa_exact_here": "kappa_exact"})
    prep = {}
    for p in J.read_jsonl(J.R113 / "dev_prep.jsonl") + J.read_jsonl(J.R111 / "pilot_prep.jsonl"):
        if p.get("id") in set(fr.id):
            g = p.get("given") or {}
            prep[p["id"]] = {"h3_max": float(p["twist"]["h3_max"]), "beta": g.get("beta"), "q": g.get("q_m3_over_m2"),
                             "e": g.get("eccentricity"), "omega_1": p["twist"]["omega"][0], "omega_2": p["twist"]["omega"][1]}
    rad = pd.read_csv(J.OUT / "lagrange_radii.csv")[["id", "rho50", "code", "rho50_1000"]]
    df = fr.merge(rad, on="id").merge(pd.DataFrame.from_dict(prep, orient="index").rename_axis("id").reset_index(), on="id")
    df["N3"] = [FC.N3(h, k) for h, k in zip(df.h3_max, df.kappa_exact)]
    tune, score = J.split_halves(df[df.id.str.startswith("lag113")].id)
    df["half"] = ["tuning" if i in tune else "scoring" if i in score else "pilot" for i in df.id]
    n_own = 0
    if use_own:
        df, n_own = _swap(df, "id", _own())
    shares = pd.read_csv(J.OUT / "lagrange_share_curves.csv")
    return df.sort_values("id").reset_index(drop=True), shares, n_own


def hier_table(use_own=False):
    P = json.loads((J.R116 / "dev_predictions.json").read_text())
    orbits = P["orbits"]
    orbits = orbits.values() if isinstance(orbits, dict) else orbits
    rows = []
    for o in orbits:
        J.guard(o["id"])
        pr = o.get("prediction") or {}
        if pr.get("status") != "ok":
            continue
        rows.append({"id": o["id"], "X": o["X"], "q_in": o["q_in"], "q_out": o["q_out"], "origin": o["origin"],
                     "rho_geo": pr["rho_geo"], "rho_S2": pr["rho_S2"], "rho_cov_c": pr["rho_cov_c"], "E_perp": o["E_perp"],
                     "kappa_exact": o["kappa_exact"], "h3_max": o["h3_max"], "N3_116": o["N3"],
                     "omega_1": o["omega"][0], "omega_2": o["omega"][1], "main_line": pr.get("rho_geo_main_line_k1_k2_n"),
                     "main_line_order": pr.get("rho_geo_main_line_order")})
    df = pd.DataFrame(rows)
    df["N3"] = [FC.N3(h, k) for h, k in zip(df.h3_max, df.kappa_exact)]
    rad = pd.read_csv(J.OUT / "hier_radii.csv")
    df = df.merge(rad[rad.in_scope][["id", "rho50", "code", "rho50_1000"]], on="id")
    n_own = 0
    if use_own:
        df, n_own = _swap(df, "id", _own())
    shares = pd.read_csv(J.OUT / "hier_share_curves.csv")
    return df.sort_values("id").reset_index(drop=True), shares, n_own


def _scored(name, df, idcol, shares, share_col, c_e, c_n, extra_cols=()):
    pos = {o: i for i, o in enumerate(df[idcol])}
    s = shares[shares[idcol].isin(pos)]
    s = s[np.isfinite(s[share_col])]
    radii = {k: [] for k in ("rho_geo", "rho_S2", "rho_cov_c", "cap_E", "cap_N", "PE", "PN", "PEN", "rho_cov_c_PE", "rho_cov_c_PN")}
    for rg, rs, rc, e, n3 in zip(df.rho_geo, df.rho_S2, df.rho_cov_c, df.E_perp, df.N3):
        r = FC.radii_of_orbit(rg, rs, rc, e, n3, c_e, c_n)
        for k in radii:
            radii[k].append(r[k])
    extra = {c: df[c].to_numpy() for c in ("E_perp", "N3", "kappa_exact", "h3_max") + tuple(extra_cols) if c in df}
    return J.ScoredSet(name, df[idcol], df.rho50, df.code, [pos[o] for o in s[idcol]], s.rho, s[share_col], radii, extra)


def seven_sets(c_n=FC.C_N, c_e=FC.C_E, use_own=False):
    """Dict name -> ScoredSet for opened, R4, pilot2, R3, R2b, lagrange_scoring, hier114, and
    beside them lagrange_tuning, lagrange_pilot, lagrange_all. Second value: the tables."""
    cat, cshares, n1 = catalogue_tables(use_own)
    lag, lshares, n2 = lagrange_table(use_own)
    hier, hshares, n3 = hier_table(use_own)
    out = {}
    for name in J.CAT_SETS:
        d = cat[cat["set"] == name].reset_index(drop=True)
        out[name] = _scored(name, d, "orbit_id", cshares[cshares["set"] == name], "share_v2_final", c_e, c_n)
    for label, sel in (("lagrange_scoring", lag.half == "scoring"), ("lagrange_tuning", lag.half == "tuning"),
                       ("lagrange_pilot", lag.half == "pilot"), ("lagrange_all", lag.half != "")):
        out[label] = _scored(label, lag[sel].reset_index(drop=True), "id", lshares, "share", c_e, c_n, ("beta", "q", "e"))
    out["hier114"] = _scored("hier114", hier, "id", hshares, "share", c_e, c_n, ("X", "q_in", "q_out"))
    return out, {"catalogue": cat, "lagrange": lag, "hier114": hier, "own_values_used": [n1, n2, n3]}


def tune_constant(rho50, base, cap_unit, lo=1e-6, hi=1e6):
    """c with median of log10(rho_50 / min(base, c x cap_unit)) = 0 (bisection in log c; the median
    does not rise with c)."""
    rho50, base, cap_unit = (np.asarray(a, dtype=float) for a in (rho50, base, cap_unit))
    for _ in range(200):
        mid = (lo * hi) ** 0.5
        if np.median(np.log10(rho50 / np.minimum(base, mid * cap_unit))) > 0:
            lo = mid
        else:
            hi = mid
    return float((lo * hi) ** 0.5)
