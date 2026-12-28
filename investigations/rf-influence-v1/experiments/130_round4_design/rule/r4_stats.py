"""Round 4 design, scout "rule": the statistics of PROTOCOL_ROUND3.md section 2 for any candidate.

DESIGN PHASE of round 4. Definitions (copied from the protocol text, checked against the frozen
reports of round 3 by r4_forms.py):
    x            log10(measured rho_50 / predicted radius), for an orbit with a radius inside the
                 ladder (code 0) and a finite positive prediction
    half width   half of the 16 % to 84 % range of x (numpy's default percentile rule)
    near pair    an (orbit, rung) pair with |log10(rung / rho_50)| <= 0.5 (1e-12 allowed); a
                 radius outside the ladder enters with its coded value
    right        [rung <= predicted radius] equals [share >= 1/2]
    C0           one radius for every orbit: the cut (half the lowest rung, the geometric means of
                 consecutive rungs, twice the highest rung) with the most near pairs right
"""
from __future__ import annotations

import math

import numpy as np

NEAR = 0.5


def near_pairs(rec):
    """(rungs, yes) of the near pairs of one record: yes = share >= 1/2."""
    r = np.asarray(rec["rungs"], dtype=float)
    share = np.asarray(rec["n_regular"], dtype=float) / np.asarray(rec["n"], dtype=float)
    keep = np.abs(np.log10(r / rec["rho50"])) <= NEAR + 1e-12
    return r[keep], share[keep] >= 0.5


def x_of(rec, pred):
    if rec["code"] != 0 or not (pred is not None and math.isfinite(pred) and pred > 0):
        return math.nan
    return math.log10(rec["rho50"] / pred)


def score(recs, preds):
    """Statistics of one candidate on a list of records. preds: one radius per record."""
    xs = np.array([x_of(r, p) for r, p in zip(recs, preds)])
    ok = np.isfinite(xs)
    n_near = n_right = 0
    per_orbit = []
    for r, p in zip(recs, preds):
        rr, yes = near_pairs(r)
        if not len(rr):
            continue
        if p is None or not math.isfinite(p):
            right = np.zeros(len(rr), dtype=bool) if (p is None or math.isnan(p)) else (yes == True)  # noqa: E712
        else:
            right = (rr <= p) == yes
        n_near += len(rr)
        n_right += int(right.sum())
        per_orbit.append(right.mean())
    out = {"orbits": len(recs), "with_x": int(ok.sum()), "near_pairs": n_near, "near_right": n_right,
           "share_near_right": n_right / n_near if n_near else math.nan,
           "share_near_right_orbit_weighted": float(np.mean(per_orbit)) if per_orbit else math.nan}
    if ok.any():
        q16, q50, q84 = np.percentile(xs[ok], [16, 50, 84])
        out.update({"median_x": float(q50), "half_width_x": float((q84 - q16) / 2), "mean_abs_x": float(np.mean(np.abs(xs[ok]))),
                    "rms_x": float(np.sqrt(np.mean(xs[ok] ** 2))),
                    "within_factor_2": int((np.abs(xs[ok]) <= math.log10(2.0)).sum())})
    return out


def best_cut(recs):
    """C0 of a set: (cut, near pairs right). All records must share one ladder."""
    rungs = np.unique(np.concatenate([np.asarray(r["rungs"], dtype=float) for r in recs]))
    cuts = np.concatenate([[rungs[0] / 2], np.sqrt(rungs[1:] * rungs[:-1]), [rungs[-1] * 2]])
    best = (None, -1)
    for c in cuts:
        k = 0
        for r in recs:
            rr, yes = near_pairs(r)
            k += int(((rr <= c) == yes).sum())
        if k > best[1]:
            best = (float(c), k)
    return best


def fit_factor(recs, preds, by="family"):
    """The factor c for which c * pred has median x = 0 in every group on average: log10 c is the
    mean, over the groups (`by`: "family" or "set"), of the group's median x. Returns c."""
    groups = {}
    for r, p in zip(recs, preds):
        v = x_of(r, p)
        if math.isfinite(v):
            groups.setdefault(r[by], []).append(v)
    return float(10.0 ** np.mean([np.median(v) for v in groups.values()]))


def spearman(a, b):
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    ok = np.isfinite(a) & np.isfinite(b)
    if ok.sum() < 3:
        return math.nan
    ra, rb = np.argsort(np.argsort(a[ok])), np.argsort(np.argsort(b[ok]))
    return float(np.corrcoef(ra, rb)[0, 1])
