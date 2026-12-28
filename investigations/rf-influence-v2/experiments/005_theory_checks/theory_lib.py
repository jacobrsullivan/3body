"""Shared functions of experiment 005 (campaign 2, phase 0, lens "theory").

DEVELOPMENT work on development data. Nothing computed here is a test result.
Everything is formed from columns of data/dev_table/dev_orbits.csv (campaign 2), which copies
stored numbers of campaign 1. No neighbour is integrated.

Notation (that of RULE_TEXT_ROUND4.md of campaign 1, steps R4-7 and R4-8):
  omega_j   stability angles, turns per period          sigma_j  Krein signs
  tau       2 x 2 twist matrix (turns per period per unit action); the normal form is
            theta -> theta + omega + tau I
  kappa_j   mean over phases and directions of the mode square s_j of a unit displacement,
            so that a typical neighbour at scale-free distance rho has the signed actions
            I_j = 2 pi sigma_j kappa_j rho^2
  line      k1 omega1 + k2 omega2 = n, admitted n by the primitive-orbit rule (K, m)
"""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
V2 = HERE.parents[1]
TABLE = V2 / "data" / "dev_table" / "dev_orbits.csv"
CURVES = V2 / "data" / "dev_table" / "dev_share_curves.csv"
HORIZON = V2 / "data" / "dev_table" / "dev_horizon.csv"
OUT = V2 / "results" / "005_theory_checks"
FIG = OUT / "figures"

GROUP = "family_group"
SUPER = "family_supergroup"


def load_main():
    """In-scope orbits measured over 2,000 periods, rho_50 inside the ladder, with the stored
    round-4 rule columns: the 1,020 rows on which every formula here is scored."""
    d = pd.read_csv(TABLE, low_memory=False)
    m = d[d.P_R.notna() & (d.rho50_code == 0) & (d.n_periods == 2000)].copy()
    m["log_rho50"] = np.log10(m.rho50)
    m["mu_light"] = 1.0 - m.heavy_share
    return d, m


def vectors(qmax):
    """Whole-number vectors with 0 < |k1| + |k2| <= qmax, leading non-zero component positive,
    in the order of step R4-7 (k1 = 0 first)."""
    out = []
    for k1 in range(0, qmax + 1):
        for k2 in range(-qmax, qmax + 1):
            o = abs(k1) + abs(k2)
            if o == 0 or o > qmax or (k1 == 0 and k2 <= 0):
                continue
            out.append((k1, k2))
    return out


def lines(omega, K, mm, qmax):
    """Lines (k1, k2, n, d, order) of step R4-7: for each vector the largest admitted n at or
    below k.omega and the next one; a line already named (after division by the common divisor)
    is not repeated."""
    seen, out = set(), []
    for k1, k2 in vectors(qmax):
        y = k1 * omega[0] + k2 * omega[1]
        r = (-(k1 * mm[0] + k2 * mm[1])) % K
        n_low = r + K * math.floor((y - r) / K)
        for n in (n_low, n_low + K):
            d = n - y
            if d == 0.0:
                continue
            c = 0
            for v in (abs(k1), abs(k2), abs(n)):
                if v:
                    c = math.gcd(c, v)
            name = (k1 // c, k2 // c, n // c)
            if name in seen:
                continue
            seen.add(name)
            out.append((k1, k2, n, d, abs(k1) + abs(k2)))
    return out


def line_class(k1, k2, sigma):
    if k1 == 0 or k2 == 0:
        return "single"
    return "definite" if sigma[0] * k1 * sigma[1] * k2 < 0 else "indefinite"


def reach_table(row, qmax=8):
    """For one orbit: per line, the closed-form distance rho_k at which a TYPICAL neighbour
    (mode squares equal to their means kappa_j) is carried by the twist onto the line:

        rho_k^2 = d_k / (2 pi sum_l (tau^T k)_l sigma_l kappa_l),   infinite if not positive.

    This is the level of step R4-8 with the fraction 1 and the ray replaced by the mean ray."""
    omega = (row.omega_1, row.omega_2)
    sigma = (row.sigma_1, row.sigma_2)
    tau = np.array([[row.tau_11, row.tau_12], [row.tau_12, row.tau_22]])
    kap = np.array([row.kappa_1, row.kappa_2])
    K = int(row.K)
    mm = (int(row.m_1), int(row.m_2))
    out = []
    for k1, k2, n, d, order in lines(omega, K, mm, qmax):
        tk = tau.T @ np.array([k1, k2], dtype=float)
        denom = 2 * math.pi * (tk[0] * sigma[0] * kap[0] + tk[1] * sigma[1] * kap[1])
        c = denom / d
        rho = 1.0 / math.sqrt(c) if c > 0 else math.inf
        out.append({"k1": k1, "k2": k2, "n": n, "d": d, "order": order,
                    "cls": line_class(k1, k2, sigma), "rho_k": rho,
                    "shift_per_rho2": denom})
    return out


def reach_min(tab, qmax, classes=("single", "indefinite", "definite"), orders=None):
    best = None
    for t in tab:
        if t["order"] > qmax or t["cls"] not in classes:
            continue
        if orders is not None and t["order"] not in orders:
            continue
        if best is None or t["rho_k"] < best["rho_k"]:
            best = t
    return best


# --------------------------------------------------------------------------------------------
# scoring by leaving whole family groups out
# --------------------------------------------------------------------------------------------
def spearman(a, b):
    a, b = pd.Series(a), pd.Series(b)
    ok = a.notna() & b.notna() & np.isfinite(a) & np.isfinite(b)
    if ok.sum() < 5:
        return float("nan")
    return float(a[ok].rank().corr(b[ok].rank()))


def group_stats(m, q, group):
    """Per group: n scored, median of x = log10(rho50 / Q), half 16-84 range of x, Spearman."""
    rows = []
    for g, sub in m.groupby(group):
        Q = sub[q]
        ok = Q.notna() & np.isfinite(Q) & (Q > 0)
        x = np.log10(sub.rho50[ok] / Q[ok])
        rows.append({"group": g, "n": int(len(sub)), "n_scored": int(ok.sum()),
                     "median_x": float(x.median()) if ok.sum() else float("nan"),
                     "half_width_x": float((x.quantile(0.84) - x.quantile(0.16)) / 2) if ok.sum() else float("nan"),
                     "spearman": spearman(sub.rho50[ok], Q[ok])})
    return pd.DataFrame(rows)


def score_offset(m, q, group):
    """One multiplicative constant per formula. In-sample: the constant is the mean of the group
    medians of x over all groups. Left out: for each group the constant is the mean of the
    medians of the OTHER groups. Returns per-group table and summary. Equal weight per group."""
    gs = group_stats(m, q, group)
    med = gs.median_x.values
    G = len(med)
    c_in = np.nanmean(med)
    gs["bias_in_sample"] = med - c_in
    c_out = np.array([np.nanmean(np.delete(med, i)) for i in range(G)])
    gs["offset_from_other_groups"] = c_out
    gs["bias_left_out"] = med - c_out
    # per-orbit absolute residual, median within the group
    abs_in, abs_out = [], []
    for i, (g, sub) in enumerate(m.groupby(group)):
        Q = sub[q]
        ok = Q.notna() & np.isfinite(Q) & (Q > 0)
        x = np.log10(sub.rho50[ok] / Q[ok])
        abs_in.append(float((x - c_in).abs().median()) if ok.sum() else float("nan"))
        abs_out.append(float((x - c_out[i]).abs().median()) if ok.sum() else float("nan"))
    gs["median_abs_resid_in_sample"] = abs_in
    gs["median_abs_resid_left_out"] = abs_out
    summ = {"formula": q, "grouping": group, "groups": G,
            "n_scored": int(gs.n_scored.sum()), "n": int(gs.n.sum()),
            "offset_in_sample": float(c_in),
            "mean_abs_resid_in_sample": float(np.nanmean(abs_in)),
            "mean_abs_resid_left_out": float(np.nanmean(abs_out)),
            "max_abs_bias_in_sample": float(np.nanmax(np.abs(gs.bias_in_sample))),
            "max_abs_bias_left_out": float(np.nanmax(np.abs(gs.bias_left_out))),
            "groups_within_0.25_left_out": int((np.abs(gs.bias_left_out) <= 0.25).sum()),
            "max_abs_median_x_as_stored": float(np.nanmax(np.abs(med))),
            "groups_within_0.25_as_stored": int((np.abs(med) <= 0.25).sum()),
            "mean_spearman_within_group": float(np.nanmean(gs.spearman)),
            "min_spearman_within_group": float(np.nanmin(gs.spearman))}
    return gs, summ


def fit_inner_constant(m, base, capq, group, train_groups, grid=None):
    """min(base, c x capq): c that minimises the mean over the training groups of the median
    absolute x. Grid of 121 values of log10 c from -1.5 to 1.5."""
    if grid is None:
        grid = np.linspace(-1.5, 1.5, 121)
    best = (math.inf, None)
    tr = m[m[group].isin(train_groups)]
    for lc in grid:
        Q = np.minimum(tr[base], (10 ** lc) * tr[capq])
        x = np.log10(tr.rho50 / Q)
        loss = x.abs().groupby(tr[group]).median().mean()
        if loss < best[0]:
            best = (loss, lc)
    return best[1], best[0]
