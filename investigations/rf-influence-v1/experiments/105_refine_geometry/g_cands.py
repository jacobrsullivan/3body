"""The candidates of experiment 105, each a predicted radius from one orbit. DEVELOPMENT, exploratory.

Every candidate takes the stored quantities of ONE linearly stable orbit (omega, sigma, tau, U,
the mode projections c_j(phi) with their phase weights; for the references also kappa_exact, L,
and for the horizon-aware variant the horizon N) and returns a distance. Nothing measured on
neighbours enters. The cloud is the set of rays of g_geom.cloud on every second phase of the
2,048-phase grid and the fixed design of 128 directions (131,072 rays).

Numbers tuned on data (on the opened family only; g02_tune.py writes them to tuned.json):
  frac        f12, f3      a line of order 1 or 2 counts as met at f12 times the action of the
                           line, a line of order 3 at f3 times; order 4 at the line itself (1)
  *_cal       c            one multiplier that sets the median of log10(measured / predicted)
                           on the opened family to zero (applied in g04_score.py)
Fixed numbers from the derivation: 2 pi, the order cap 4, the quantile 1/2 ("half of the
neighbours"), the count 2 of "second distinct line".
"""
from __future__ import annotations

import math

import numpy as np

import g_geom as GG

PHASE_STEP = 2
L_COEF = (-1.848417029456494, -1.68)   # log10 a and b of a * L^b, experiment 101 (results/101_predictor_dev/assess.json,
#                                        labels / departure_off / fits_opened / Z / "(iv) a * L^b"), fitted on the opened family
RAW = ("ref_S2", "ref_L", "ray_mean", "first", "first_near", "first_o3", "first_o2", "second",
       "o2_or_second", "open", "first_beat", "frac", "frac_or_second", "frac_open",
       "S2_prim", "first_prim", "second_prim", "frac_prim")

DESCRIPTION = {
    "ref_S2": "reference: rho_S2 = sqrt(S2 U / (2 pi kappa_exact)), c = 1",
    "ref_L": "reference: a L^b with a, b of experiment 101 (fitted on the opened family)",
    "ray_mean": "one ray along the mean actions (sigma_1 kappa_1, sigma_2 kappa_2): where it meets its first line",
    "first": "cloud: distance at which half of the rays have met their first line (orders 1 to 4, both sides)",
    "first_near": "as `first`, only the nearer whole number of each k (the lines S2 uses)",
    "first_o3": "as `first`, orders 1 to 3",
    "first_o2": "as `first`, orders 1 and 2",
    "second": "cloud: half of the rays have met their second distinct line",
    "o2_or_second": "cloud: half of the rays have met a line of order 1 or 2, or two distinct lines of any order up to 4",
    "open": "as `first` without exchange lines (k1 k2 sigma_1 sigma_2 < 0)",
    "first_beat": "as `first`, only lines with |d| N >= 1 (at least one beat within the horizon N)",
    "frac": "cloud: half of the rays have reached f12 x a line of order 1 or 2, f3 x a line of order 3, or a line of order 4 (f12, f3 tuned on the opened family)",
    "frac_or_second": "as `frac`, or two distinct lines",
    "frac_open": "as `frac` without exchange lines",
    "S2_prim": "rho_S2 with the lines of the primitive orbit only (differs from ref_S2 only for records that are several circuits of a shorter orbit)",
    "first_prim": "as `first`, lines of the primitive orbit only",
    "second_prim": "as `second`, lines of the primitive orbit only",
    "frac_prim": "as `frac`, lines of the primitive orbit only, each with its order on the primitive orbit",
}


def orbit_inputs(row, cm):
    """Inputs of one orbit from a row of dev_orbits and its cmodes file."""
    return {"omega": (float(row["omega_1"]), float(row["omega_2"])),
            "sigma": (int(row["sigma_1"]), int(row["sigma_2"])),
            "tau": np.array([[row["tau_11"], row["tau_12"]], [row["tau_21"], row["tau_22"]]], dtype=float),
            "U": float(row["U"]), "c": cm["c"], "w": cm["w"],
            "kappa_1": float(row["kappa_1"]), "kappa_2": float(row["kappa_2"]), "kappa_exact": float(row["kappa_exact"]),
            "L": float(row["L"]), "N": float(row["n_final"]),
            "mult": int(row["prim_mult"]) if "prim_mult" in row else 1,
            "m": (int(row["m_1"]), int(row["m_2"])) if "m_1" in row else (0, 0)}


def frac_table(tuned):
    return {1: tuned["f12"], 2: tuned["f12"], 3: tuned["f3"], 4: 1.0}


def compute_all(inp, tuned, xi=None, phase_step=PHASE_STEP, names=RAW):
    """All raw candidates of one orbit. Returns {name: radius} (+inf: no finite radius)."""
    om, sg, U = inp["omega"], inp["sigma"], inp["U"]
    tau_hat = inp["tau"] * U
    out = {}
    if "ref_S2" in names:
        out["ref_S2"] = GG.rho_S2(om, sg, inp["tau"], U, inp["kappa_exact"])[0]
    if "ref_L" in names:
        out["ref_L"] = 10.0 ** L_COEF[0] * inp["L"] ** L_COEF[1]
    a, wt = GG.cloud(inp["c"], inp["w"], sg, U, xi, phase_step)
    both = GG.resonance_lines(om, sg, tau_hat, 4, "both")
    near = GG.resonance_lines(om, sg, tau_hat, 4, "near")
    sel = lambda **kw: GG.select(both, **kw)          # noqa: E731
    opn = ("single", "joint")
    F = frac_table(tuned) if tuned else None
    rules = {
        "first": (both, [(sel(), 1, None)]),
        "first_near": (near, [(GG.select(near), 1, None)]),
        "first_o3": (both, [(sel(max_order=3), 1, None)]),
        "first_o2": (both, [(sel(max_order=2), 1, None)]),
        "second": (both, [(sel(), 2, None)]),
        "o2_or_second": (both, [(sel(max_order=2), 1, None), (sel(), 2, None)]),
        "open": (both, [(sel(types=opn), 1, None)]),
    }
    if F:
        rules["frac"] = (both, [(sel(), 1, F)])
        rules["frac_or_second"] = (both, [(sel(), 1, F), (sel(), 2, None)])
        rules["frac_open"] = (both, [(sel(types=opn), 1, F)])
    for name, (lines, rl) in rules.items():
        if name in names:
            out[name] = GG.radius_rules(a, wt, lines, rl, 0.5)
    if "first_beat" in names:
        lb = [ln for ln in both if abs(ln["d"]) * inp["N"] >= 1.0]
        out["first_beat"] = GG.radius_rules(a, wt, lb, [(GG.select(lb), 1, None)], 0.5)
    mult, m = inp.get("mult", 1), inp.get("m", (0, 0))
    if any(n.endswith("_prim") for n in names):
        pb = GG.resonance_lines(om, sg, tau_hat, 4, "both", mult, m)
        pn = GG.resonance_lines(om, sg, tau_hat, 4, "near", mult, m)
        allp = GG.select(pb)
        prules = {"first_prim": [(allp, 1, None)], "second_prim": [(allp, 2, None)]}
        if F:
            prules["frac_prim"] = [(allp, 1, F)]
        for name, rl in prules.items():
            if name in names:
                out[name] = GG.radius_rules(a, wt, pb, rl, 0.5)
        if "S2_prim" in names:
            axes = [2.0 * math.pi * inp["kappa_exact"] * np.array([sg[0], 0.0]) / U,
                    2.0 * math.pi * inp["kappa_exact"] * np.array([0.0, sg[1]]) / U]
            out["S2_prim"] = min(GG.radius_ray(av, pn, GG.select(pn)) for av in axes)
    if "ray_mean" in names:
        amean = 2.0 * math.pi * np.array([sg[0] * inp["kappa_1"], sg[1] * inp["kappa_2"]]) / U
        out["ray_mean"] = GG.radius_ray(amean, both, sel())
    return out
