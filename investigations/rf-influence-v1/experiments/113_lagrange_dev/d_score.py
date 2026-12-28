"""Experiment 113: scoring of a predicted radius on a set of measured orbits. DEVELOPMENT PHASE.

Definitions of results/106_refine_judge/frozen_candidates.md section 1 and of
experiments/106_refine_judge/j_lib.py (set_stats), written again for tables that are not the
master table:
  x            log10(measured rho_50 / predicted radius), over orbits whose rho_50 lies inside the
               ladder (code 0); x < 0: the prediction is too generous
  half width   (84 % point - 16 % point) / 2 of x
  near pair    an (orbit, rung) pair with |log10(rung / measured rho_50)| <= 0.5 (a censored radius
               enters with its coded value); the rule "regular at rho when rho <= predicted" is
               right for the pair when [rung <= predicted] == [share at the rung >= 1/2]
"""
from __future__ import annotations

import numpy as np
import pandas as pd


class Set:
    """orbits: DataFrame with id, rho50, code; shares: DataFrame with id, rho, share."""

    def __init__(self, orbits, shares):
        self.ids = list(orbits["id"])
        self.pos = {o: i for i, o in enumerate(self.ids)}
        self.rho50 = orbits["rho50"].to_numpy(float)
        self.code = orbits["code"].to_numpy(int)
        sh = shares[shares["id"].isin(self.pos)]
        self.pair_orbit = np.array([self.pos[o] for o in sh["id"]])
        self.pair_rho = sh["rho"].to_numpy(float)
        self.pair_share = sh["share"].to_numpy(float)
        self.near = np.abs(np.log10(self.pair_rho / self.rho50[self.pair_orbit])) <= 0.5 + 1e-12

    def vec(self, pred):
        if isinstance(pred, dict):
            return np.array([pred[o] for o in self.ids], dtype=float)
        if np.isscalar(pred):
            return np.full(len(self.ids), float(pred))
        return np.asarray(pred, dtype=float)

    def x(self, pred):
        p = self.vec(pred)
        ok = (self.code == 0) & np.isfinite(p) & (p > 0)
        out = np.full(len(p), np.nan)
        out[ok] = np.log10(self.rho50[ok] / p[ok])
        return out

    def near_counts(self, pred, mask=None):
        p = self.vec(pred)[self.pair_orbit]
        ok = self.near & ~np.isnan(p)
        if mask is not None:
            ok &= np.asarray(mask)[self.pair_orbit]
        right = ((self.pair_rho <= p) == (self.pair_share >= 0.5)) & ok
        return int(ok.sum()), int(right.sum())

    def stats(self, pred, mask=None):
        m = np.ones(len(self.ids), bool) if mask is None else np.asarray(mask, bool)
        x = self.x(pred)[m]
        xi = x[~np.isnan(x)]
        out = {"n_orbits": int(m.sum()), "n_scored": int(len(xi))}
        if len(xi):
            p16, med, p84 = np.percentile(xi, [16, 50, 84])
            out.update(median=float(med), p16=float(p16), p84=float(p84), half_width=float((p84 - p16) / 2),
                       sd=float(np.std(xi, ddof=1)) if len(xi) > 1 else float("nan"), abs_p68=float(np.percentile(np.abs(xi), 68)),
                       within_factor_2=int((np.abs(xi) <= np.log10(2)).sum()),
                       n_generous_factor_3=int((xi < -np.log10(3)).sum()), n_strict_factor_3=int((xi > np.log10(3)).sum()))
        n, k = self.near_counts(pred, m)
        out.update(near_pairs=n, near_right=k, near_acc=(k / n if n else float("nan")))
        p = self.vec(pred)[m]
        ok = np.isfinite(p) & (self.code[m] == 0)
        if ok.sum() > 2:
            a = pd.Series(p[ok]).rank().to_numpy()
            b = pd.Series(self.rho50[m][ok]).rank().to_numpy()
            out["spearman_inside"] = float(np.corrcoef(a, b)[0, 1]) if a.std() > 0 and b.std() > 0 else float("nan")
        return out

    def best_single_radius(self, mask=None):
        """The trivial comparator C0 of frozen_candidates.md section 4: the cut (r_1 / 2, geometric
        means of consecutive rungs, 2 r_n) with the most near pairs right."""
        r = np.unique(self.pair_rho)
        cuts = np.concatenate([[r[0] / 2], np.sqrt(r[:-1] * r[1:]), [2 * r[-1]]])
        best = max(cuts, key=lambda c: self.near_counts(float(c), mask)[1])
        return float(best)
