"""Experiment 116: scoring of a predicted radius on a set of measured orbits. DEVELOPMENT PHASE.

Definitions of results/106_refine_judge/frozen_candidates.md section 1, written again here from
the text (not copied from experiments 106, 113 or 115; a test compares this module with
experiments/115_lagrange_verify/v_lib.Scored on made-up data):
  x            log10(measured rho_50 / predicted radius), over orbits whose rho_50 lies inside the
               ladder (code 0); x < 0: the prediction is too generous, x > 0: too strict
  half width   (84 % point - 16 % point) / 2 of x
  near pair    an (orbit, rung) pair with |log10(rung / measured rho_50)| <= 0.5 (a censored radius
               enters with its coded value: smallest rung / 3 or largest rung x 3); the rule
               "regular at rho when rho <= predicted" is right for the pair when
               [rung <= predicted] equals [share of regular-and-near neighbours at the rung >= 1/2]
  one radius   comparator C0: the cut among (smallest rung / 2, geometric means of consecutive
               rungs, 2 x largest rung) with the most near pairs right on the orbits scored
  rank correlation   Spearman's, between the predicted and the measured radius (code 0 only)
Needs numpy only.
"""
from __future__ import annotations

import math

import numpy as np


def ranks(a):
    """Ranks from 0, ties given their mean rank."""
    a = np.asarray(a, dtype=float)
    order = np.argsort(a, kind="mergesort")
    r = np.empty(len(a))
    r[order] = np.arange(len(a), dtype=float)
    for v in np.unique(a):
        m = a == v
        if m.sum() > 1:
            r[m] = r[m].mean()
    return r


def spearman(a, b):
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    if len(a) < 3:
        return math.nan
    ra, rb = ranks(a), ranks(b)
    if ra.std() == 0.0 or rb.std() == 0.0:
        return math.nan
    return float(np.corrcoef(ra, rb)[0, 1])


def partial_spearman(a, b, control):
    """Rank correlation of a and b after removing from both, by least squares on ranks, the ranks
    of `control`."""
    ra, rb, rc = ranks(a), ranks(b), ranks(control)
    Z = np.column_stack([np.ones(len(ra)), rc])
    ea = ra - Z @ np.linalg.lstsq(Z, ra, rcond=None)[0]
    eb = rb - Z @ np.linalg.lstsq(Z, rb, rcond=None)[0]
    if ea.std() < 1e-12 or eb.std() < 1e-12:
        return math.nan
    return float(np.corrcoef(ea, eb)[0, 1])


class Set:
    """A set of measured orbits. ids; rho50 and code per orbit; pairs as three arrays
    (index of the orbit, rung, share at the rung)."""

    def __init__(self, ids, rho50, code, pair_orbit, pair_rho, pair_share):
        self.ids = list(ids)
        self.n = len(self.ids)
        self.rho50 = np.asarray(rho50, dtype=float)
        self.code = np.asarray(code, dtype=int)
        self.po = np.asarray(pair_orbit, dtype=int)
        self.pr = np.asarray(pair_rho, dtype=float)
        self.ps = np.asarray(pair_share, dtype=float)
        self.near = np.abs(np.log10(self.pr / self.rho50[self.po])) <= 0.5 + 1e-12

    def vec(self, pred):
        if isinstance(pred, dict):
            return np.array([np.nan if pred[o] is None else pred[o] for o in self.ids], dtype=float)
        return np.broadcast_to(np.asarray(pred, dtype=float), (self.n,)).copy()

    def x(self, pred):
        p = self.vec(pred)
        ok = (self.code == 0) & np.isfinite(p) & (p > 0)
        out = np.full(self.n, np.nan)
        out[ok] = np.log10(self.rho50[ok] / p[ok])
        return out

    def near_counts(self, pred, mask=None):
        """(number of near pairs, number for which the rule is right)."""
        p = self.vec(pred)[self.po]
        ok = self.near & ~np.isnan(p)
        if mask is not None:
            ok = ok & np.asarray(mask, dtype=bool)[self.po]
        right = ok & ((self.pr <= p) == (self.ps >= 0.5))
        return int(ok.sum()), int(right.sum())

    def near_right_by_orbit(self, pred):
        """Per orbit: (near pairs, near pairs right), for resampling over orbits."""
        p = self.vec(pred)[self.po]
        ok = self.near & ~np.isnan(p)
        right = ok & ((self.pr <= p) == (self.ps >= 0.5))
        return (np.bincount(self.po[ok], minlength=self.n).astype(float),
                np.bincount(self.po[right], minlength=self.n).astype(float))

    def stats(self, pred, mask=None):
        m = np.ones(self.n, dtype=bool) if mask is None else np.asarray(mask, dtype=bool)
        x = self.x(pred)[m]
        x = x[~np.isnan(x)]
        n, k = self.near_counts(pred, m)
        out = {"orbits": int(m.sum()), "scored": int(len(x)), "near_pairs": n, "near_right": k,
               "near_share": k / n if n else math.nan}
        if len(x):
            p16, med, p84 = np.percentile(x, [16, 50, 84])
            out.update(median_x=float(med), p16=float(p16), p84=float(p84), half_width=float((p84 - p16) / 2),
                       sd_x=float(np.std(x, ddof=1)) if len(x) > 1 else math.nan,
                       within_factor_2=int((np.abs(x) <= math.log10(2.0)).sum()),
                       share_within_factor_2=float((np.abs(x) <= math.log10(2.0)).mean()),
                       generous_factor_3=int((x < -math.log10(3.0)).sum()), strict_factor_3=int((x > math.log10(3.0)).sum()))
        p = self.vec(pred)[m]
        ok = np.isfinite(p) & (self.code[m] == 0)
        out["rank_corr"] = spearman(p[ok], self.rho50[m][ok]) if ok.sum() > 2 and np.ptp(p[ok]) > 0 else math.nan
        return out

    def best_single_radius(self, mask=None):
        """Comparator C0: the cut with the most near pairs right (the first such cut going up)."""
        r = np.unique(self.pr)
        cuts = np.concatenate([[r[0] / 2.0], np.sqrt(r[:-1] * r[1:]), [2.0 * r[-1]]])
        return float(max(cuts, key=lambda c: self.near_counts(float(c), mask)[1]))

    def paired_difference(self, pred_a, pred_b, mask=None, n_boot=4000, seed=(20270102, 9)):
        """Share of near pairs right of a minus that of b, with a 95 % interval from resampling
        the orbits with replacement (both radii scored on the same resample)."""
        m = np.ones(self.n, dtype=bool) if mask is None else np.asarray(mask, dtype=bool)
        na, ka = self.near_right_by_orbit(pred_a)
        nb_, kb = self.near_right_by_orbit(pred_b)
        idx = np.nonzero(m)[0]
        if not len(idx) or na[idx].sum() == 0 or nb_[idx].sum() == 0:
            return {"difference": math.nan, "lo": math.nan, "hi": math.nan}
        d0 = ka[idx].sum() / na[idx].sum() - kb[idx].sum() / nb_[idx].sum()
        rng = np.random.default_rng(list(seed))
        pick = idx[rng.integers(0, len(idx), size=(n_boot, len(idx)))]
        with np.errstate(invalid="ignore", divide="ignore"):
            d = ka[pick].sum(axis=1) / na[pick].sum(axis=1) - kb[pick].sum(axis=1) / nb_[pick].sum(axis=1)
        d = d[np.isfinite(d)]
        lo, hi = np.percentile(d, [2.5, 97.5])
        return {"difference": float(d0), "lo": float(lo), "hi": float(hi)}


def rho50_from_curve(rhos, shares, censor=3.0):
    """Measured radius by the campaign's rule, written again (the tables use
    rfi.neighbourhood.regular_radius through l_lib.rho50_of; a test compares the two): going up the
    ladder, the lowest pair of consecutive rungs (a, b) with share(a) >= 1/2 > share(b);
    rho_50 = exp(ln a + w (ln b - ln a)), w = (s_a - 1/2) / (s_a - s_b). Code 0 inside the ladder;
    -1 (value smallest rung / 3) when the share is below 1/2 at the smallest rung; +1 (value largest
    rung x 3) when it never falls through 1/2."""
    o = np.argsort(rhos)
    r, s = np.asarray(rhos, dtype=float)[o], np.asarray(shares, dtype=float)[o]
    if s[0] < 0.5:
        return float(r[0] / censor), -1
    for i in range(len(r) - 1):
        if s[i] >= 0.5 > s[i + 1]:
            w = (s[i] - 0.5) / (s[i] - s[i + 1])
            return float(math.exp(math.log(r[i]) + w * (math.log(r[i + 1]) - math.log(r[i])))), 0
    return float(r[-1] * censor), 1


def sampling_sd_log10_rho50(regular, rhos, n_boot=400, seed=(20270102, 5)):
    """Sampling error of one measured radius from its own neighbours: the neighbours of each rung
    are resampled with replacement (independently per rung), rho_50 is read again, and the
    standard deviation of log10 rho_50 over the resamples with code 0 is returned, with the share
    of resamples whose code is 0. regular: list (one entry per rung, in ladder order) of 0/1
    arrays, 1 = regular and near."""
    rng = np.random.default_rng(list(seed))
    vals, n_ok = [], 0
    for _ in range(n_boot):
        sh = [float(np.asarray(a)[rng.integers(0, len(a), len(a))].mean()) for a in regular]
        r, code = rho50_from_curve(rhos, sh)
        if code == 0:
            vals.append(math.log10(r))
            n_ok += 1
    sd = float(np.std(vals, ddof=1)) if len(vals) > 1 else math.nan
    return sd, n_ok / n_boot
