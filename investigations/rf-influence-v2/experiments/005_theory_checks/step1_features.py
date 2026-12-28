"""Step 1. Theory quantities per orbit, from stored numbers only (no integration).

From the development table: omega, sigma, tau, kappa_1, kappa_2, K, m_1, m_2, h2_max, h3_max.
From the preparation rows of campaign 1 (read only): twist.divisor_table, the size of the
monomials of the 3-jet of the reduced return map by resonance vector k (max_coeff).

Radii formed (all pure numbers in the scale-free distance rho; none has a fitted constant):

  T_reach{q}_all, T_reach{q}_V   torsion reach: smallest rho_k over the lines of order <= q
        (all classes; or without the sign-definite lines), rho_k^2 = d_k / S_k,
        S_k = 2 pi sum_l (tau^T k)_l sigma_l kappa_l  (shift of k.omega per unit rho^2)
  T_sep     the same over the single-mode lines of order 1 and 2 only (omega_j -> 0 or 1/2)
  T_str4_V  strength only: rho at which the resonant monomial of the line equals the detuning,
        odd order: rho = 2 pi |d| / (|k| c_k sqrt(kap));  even order: rho^2 = 2 pi |d| / (|k| c_k kap)
  T_rnf4_all, T_rnf4_V   both together (resonant normal form, lowest order): the smallest
        positive root of   S rho^2 + A rho = d  (odd order, A = |k| c_k sqrt(kap) / 2 pi)
        or                (S + B) rho^2 = d    (even order, B = |k| c_k kap / 2 pi),
        with d > 0 after a change of sign of (d, S); infinite when there is no root.
        kap = kappa_j for a single-mode line of mode j, the weighted geometric mean
        kappa_1^(|k1|/|k|) kappa_2^(|k2|/|k|) for a line of both modes.
  rho_h2 = 1 / (h2_max sqrt(kappa_exact)),  rho_h3 = 1 / sqrt(h3_max kappa_exact)
        distance at which the normalising transformation stops being near the identity
  tw_norm  = 2 pi |tau (sigma kappa)|: frequency shift per unit rho^2 of a typical neighbour
  rho_delta4 = sqrt(delta4 / tw_norm): frequency distance over torsion with no line geometry
"""
from __future__ import annotations

import json
import math
import sys

import numpy as np
import pandas as pd

import theory_lib as T

V1 = T.V2.parent / "rf-influence-v1"
V_CLASSES = ("single", "indefinite")


def read_divisor_tables(m):
    need = {}
    for r in m.itertuples():
        prep = [p for p in r.src_orbit.split(";") if p.endswith("prep.jsonl")]
        if "/sealed/" in prep[0]:
            sys.exit("refusing a sealed path")
        need.setdefault(prep[0], {})[r.orbit_id] = r.uid
    out = {}
    for path, ids in sorted(need.items()):
        with open(V1 / path) as fh:
            for line in fh:
                rec = json.loads(line)
                if rec.get("id") in ids:
                    tw = rec.get("twist") or {}
                    tab = tw.get("divisor_table")
                    if tab:
                        out[ids[rec["id"]]] = ({(t["k"][0], t["k"][1]): t for t in tab}, tw)
    return out


def rnf_radius(t, coeff, kap):
    """Resonant-normal-form reach of one line (see the module text)."""
    d, S, order = t["d"], t["shift_per_rho2"], t["order"]
    if d < 0:
        d, S = -d, -S
    if order % 2 == 1:
        A = order * coeff * math.sqrt(kap) / (2 * math.pi)
        disc = A * A + 4 * S * d
        if disc < 0:
            return math.inf, A, None
        return 2 * d / (A + math.sqrt(disc)), A, None
    B = order * coeff * kap / (2 * math.pi)
    if S + B <= 0:
        return math.inf, None, B
    return math.sqrt(d / (S + B)), None, B


def strength_radius(t, coeff, kap):
    d, order = abs(t["d"]), t["order"]
    if coeff <= 0:
        return math.inf
    if order % 2 == 1:
        return 2 * math.pi * d / (order * coeff * math.sqrt(kap))
    return math.sqrt(2 * math.pi * d / (order * coeff * kap))


def main():
    d, m = T.load_main()
    div = read_divisor_tables(m)
    rows = []
    n_tau_check = 0
    for r in m.itertuples():
        tab = T.reach_table(r, 8)
        o = {"uid": r.uid}
        for q in (4, 6, 8):
            for name, cls in (("all", ("single", "indefinite", "definite")), ("V", V_CLASSES)):
                b = T.reach_min(tab, q, cls)
                o[f"T_reach{q}_{name}"] = b["rho_k"]
                if q in (4, 8):
                    o[f"T_reach{q}_{name}_order"] = b["order"]
                    o[f"T_reach{q}_{name}_line"] = f"{b['k1']},{b['k2']},{b['n']}"
                    o[f"T_reach{q}_{name}_class"] = b["cls"]
        sep = [t for t in tab if t["cls"] == "single" and t["order"] <= 2]
        o["T_sep"] = min(t["rho_k"] for t in sep)
        kap = (r.kappa_1, r.kappa_2)
        tau = np.array([[r.tau_11, r.tau_12], [r.tau_12, r.tau_22]])
        sk = np.array([r.sigma_1 * r.kappa_1, r.sigma_2 * r.kappa_2])
        o["tw_norm"] = float(2 * math.pi * np.linalg.norm(tau @ sk))
        o["rho_delta4"] = math.sqrt(r.delta4 / o["tw_norm"])
        o["rho_h2"] = 1.0 / (r.h2_max * math.sqrt(r.kappa_exact))
        o["rho_h3"] = 1.0 / math.sqrt(r.h3_max * r.kappa_exact)
        o["tau_hat_norm"] = float(np.linalg.norm(tau) * r.action_unit)
        if r.uid in div:
            dt, tw = div[r.uid]
            if abs(tw["tau"][0][0] - r.tau_11) <= 1e-9 * abs(r.tau_11):
                n_tau_check += 1
            best = {"all": None, "V": None}
            bstr = math.inf
            for t in tab:
                if t["order"] > 4:
                    continue
                ent = dt.get((t["k1"], t["k2"]))
                if ent is None:
                    continue
                if t["k2"] == 0:
                    kl = kap[0]
                elif t["k1"] == 0:
                    kl = kap[1]
                else:
                    w = abs(t["k1"]) / t["order"]
                    kl = kap[0] ** w * kap[1] ** (1 - w)
                rr, A, B = rnf_radius(t, ent["max_coeff"], kl)
                t2 = dict(t, rnf=rr, coeff=ent["max_coeff"], A=A, B=B, kl=kl)
                for name, cls in (("all", ("single", "indefinite", "definite")), ("V", V_CLASSES)):
                    if t["cls"] in cls and (best[name] is None or rr < best[name]["rnf"]):
                        best[name] = t2
                if t["cls"] in V_CLASSES:
                    bstr = min(bstr, strength_radius(t, ent["max_coeff"], kl))
            for name in ("all", "V"):
                b = best[name]
                o[f"T_rnf4_{name}"] = b["rnf"]
                o[f"T_rnf4_{name}_order"] = b["order"]
                o[f"T_rnf4_{name}_line"] = f"{b['k1']},{b['k2']},{b['n']}"
            b = best["V"]
            # at the binding line of T_rnf4_V: ratio of the strength term to the torsion term at
            # the radius itself (above 1: the monomial, not the twist, sets the radius)
            rr = b["rnf"]
            if math.isfinite(rr):
                strength = (b["A"] * rr) if b["A"] is not None else (b["B"] * rr * rr)
                o["rnf_strength_over_torsion"] = strength / abs(b["shift_per_rho2"] * rr * rr) if b["shift_per_rho2"] else math.inf
            o["T_str4_V"] = bstr
        rows.append(o)
    f = pd.DataFrame(rows).set_index("uid")
    geo = T.OUT / "orbit_geometry.csv"
    if geo.exists():
        g = pd.read_csv(geo).set_index("uid")
        f = f.join(g[["rho_coll", "rho_coll_pair", "D_12", "D_13", "D_23", "rmin_12", "rmin_13", "rmin_23"]])
    f.to_csv(T.OUT / "features.csv", float_format="%.10g")
    print("rows", len(f), "with a divisor table", int(f.T_rnf4_V.notna().sum()),
          "tau of the preparation row equal to the table", n_tau_check)
    print("finite:", {c: int(np.isfinite(f[c]).sum()) for c in f.columns if c.startswith("T_") and f[c].dtype == float})


if __name__ == "__main__":
    main()
