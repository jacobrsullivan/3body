"""Candidate radii of experiment 105 (DEVELOPMENT, exploratory): variants of the twist reach and
small closed forms.  Every function returns a predicted radius per row of the master table
(NaN where undefined).  Nothing here uses a neighbour, a share or a measured radius.
"""
from __future__ import annotations

import itertools
import math

import numpy as np
import pandas as pd

import lib105 as L

TWO_PI = 2.0 * math.pi


class Pairs:
    """Resonance pairs of all orbits up to order kmax, with per-row orbit quantities attached."""

    def __init__(self, d, kmax=6):
        self.d = d
        self.n = len(d)
        t = L.pair_table(d, kmax)
        r = t.row.to_numpy()
        for c in ("kappa_exact", "kappa_1", "kappa_2", "n_final", "sigma_1", "sigma_2"):
            t[c] = d[c].to_numpy()[r]
        t["kappa_mode"] = np.where(t["mode"] == 1, t.kappa_1, t.kappa_2)
        t["both"] = (t.k1 != 0) & (t.k2 != 0)
        t["self"] = np.where(t["mode"] == 1, t.k1 != 0, t.k2 != 0)     # the action mode takes part in k
        t["beats"] = t.d.abs() * t.n_final
        self.t = t

    def radius(self, kmax=4, sign=True, kappa="total", mask=None, d_floor=0.0, beats_floor=0.0,
               d_min=0.0, beats_min=0.0, d_power=1.0, return_pair=False):
        """min over pairs (k, j) of sqrt(A_kj / (2 pi kappa)), A_kj = |d_k|_eff / |(tau^T k)_j|.

        kmax         order cap (the stored S2 has 4)
        sign         True: only pairs admitted by the sign rule; False: all pairs with tau^T k != 0
        kappa        "total": kappa_exact (the stored rho_S2); "mode": kappa_j of the action mode
        mask         optional boolean array over the rows of self.t
        d_floor      |d|_eff = |d| + d_floor (0: as stored)
        beats_floor  |d|_eff = |d| + beats_floor / N  (N = horizon in periods)
        d_min, beats_min   pairs with |d| < d_min or |d| N < beats_min are left out
        d_power      |d|_eff = |d| ** d_power (1: as stored)
        """
        t = self.t
        m = (t.order.to_numpy() <= kmax) & (t.tauk.to_numpy() != 0)
        if sign:
            m &= t.adm.to_numpy()
        if mask is not None:
            m &= np.asarray(mask)
        if d_min:
            m &= t.d.abs().to_numpy() >= d_min
        if beats_min:
            m &= t.beats.to_numpy() >= beats_min
        de = t.d.abs().to_numpy() ** d_power + d_floor + beats_floor / t.n_final.to_numpy()
        kap = t.kappa_exact.to_numpy() if kappa == "total" else t.kappa_mode.to_numpy()
        with np.errstate(divide="ignore", invalid="ignore"):
            r2 = de / np.abs(t.tauk.to_numpy()) / (TWO_PI * kap)
        r2 = np.where(m, r2, np.inf)
        s = pd.Series(r2).groupby(t.row.to_numpy())
        mn = s.min()
        out = np.full(self.n, np.nan)
        v = mn.to_numpy()
        out[mn.index.to_numpy()] = np.where(np.isfinite(v), np.sqrt(v), np.nan)
        if return_pair:
            idx = s.idxmin()
            return out, t.loc[idx.to_numpy()].reset_index(drop=True)
        return out

    def ray_radius(self, kmax=4, d_floor=0.0):
        """Mean-neighbour rule: the resonance k is reached along the ray of mean actions
        I_j = 2 pi sigma_j kappa_j rho^2, i.e. rho^2 = d_k / (2 pi sum_j (tau^T k)_j sigma_j kappa_j)
        where that is positive; the minimum over k of order <= kmax."""
        t = self.t
        a = t[t["mode"] == 1].reset_index(drop=True)
        b = t[t["mode"] == 2].reset_index(drop=True)
        den = TWO_PI * (a.tauk * a.sigma_1 * a.kappa_1 + b.tauk * b.sigma_2 * b.kappa_2).to_numpy()
        dd = a.d.to_numpy()
        with np.errstate(divide="ignore", invalid="ignore"):
            r2 = (np.abs(dd) + d_floor) / np.abs(den)
        ok = (a.order.to_numpy() <= kmax) & (dd * den > 0)
        r2 = np.where(ok, r2, np.inf)
        mn = pd.Series(r2).groupby(a.row.to_numpy()).min()
        out = np.full(self.n, np.nan)
        v = mn.to_numpy()
        out[mn.index.to_numpy()] = np.where(np.isfinite(v), np.sqrt(v), np.nan)
        return out


# ----------------------------------------------------------------------------------------------
# features for power-law forms and symbolic regression (all positive, computed without neighbours)
# ----------------------------------------------------------------------------------------------
def features(d):
    """Positive per-orbit quantities.  Group "lin": from the linearised flow and the orbit alone.
    Group "twist": need the twist matrix (third-order jet).  Group "hor": the horizon."""
    f = {}
    g = {}

    def add(name, v, group):
        f[name] = np.asarray(v, dtype=float)
        g[name] = group

    tmax = np.max(np.abs(d[["tau_hat_11", "tau_hat_12", "tau_hat_22"]].to_numpy()), axis=1)
    add("L", d.L, "lin")
    add("Lm1", np.maximum(d.L - 1.0, 1e-3), "lin")
    add("condV", d.cond_V, "lin")
    add("margin", d.margin.abs(), "lin")
    add("om1", d.omega_1, "lin")
    add("om2", d.omega_2, "lin")
    add("gap2", np.maximum(0.5 - d.omega_2, 1e-6), "lin")          # distance of the fast angle from 1/2
    add("dom", (d.omega_2 - d.omega_1).abs().clip(lower=1e-6), "lin")
    add("delta4", d.delta4, "lin")
    add("kap", d.kappa_exact, "lin")
    add("kap1", d.kappa_1, "lin")
    add("kap2", d.kappa_2, "lin")
    add("rkap", 1.0 / np.sqrt(TWO_PI * d.kappa_exact / d.U), "lin")  # distance of unit scale-free action
    add("Tstar", d.Tstar_scale_free, "lin")
    add("U", d.U, "lin")
    add("dmin", d.d_min_over_r_max, "lin")
    ms = d[["m1", "m2", "m3"]].to_numpy()
    add("mratio", ms.min(axis=1) / ms.max(axis=1), "lin")
    add("N", d.n_final, "hor")
    add("turns", d.turns.clip(lower=1e-3), "hor")
    add("S2", d.S2, "twist")
    add("rhoS2", d.rho_S2, "twist")
    add("tmax", tmax, "twist")
    add("dettau", d.det_tau_hat.abs(), "twist")
    add("teig", d.tau_eig_ratio_S5.abs().clip(lower=1e-12), "twist")
    add("S3", d.S3.clip(lower=1e-300), "twist")
    add("dS2", d.adm1_d.abs().clip(lower=1e-12), "twist")           # |d_k| of the resonance that gives S2
    add("line2", d.line2_action_hat.abs(), "twist")
    add("rtw", np.sqrt(d.U / (TWO_PI * d.kappa_exact * tmax)), "twist")   # distance at which the largest twist entry shifts an angle by one turn
    return pd.DataFrame(f, index=d.index), g


def fit_power(logX, y):
    """Least squares y = a + sum_i b_i logX_i.  Returns the coefficient vector (a, b_1, ...)."""
    A = np.column_stack([np.ones(len(y)), logX])
    coef, *_ = np.linalg.lstsq(A, y, rcond=None)
    return coef


def predict_power(coef, logX):
    return 10.0 ** (coef[0] + logX @ coef[1:])


def all_subsets(names, kmax):
    for k in range(1, kmax + 1):
        yield from itertools.combinations(names, k)
