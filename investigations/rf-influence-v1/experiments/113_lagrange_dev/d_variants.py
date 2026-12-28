"""Experiment 113: variants of the candidate radius, all computed from a stored linear frame of
one orbit (d04_tables.py, d08_catalogue_frames.py). DEVELOPMENT PHASE; exploratory.

A variant is the distance at which half of the fixed cloud of rays of rho_geo (128 directions of
seed [20261228, 1], every second of the 2,048 phases, phase weights) has been stopped by one of
  (1) a resonance line of a line list: a ray with signed scale-free actions a rho^2 reaches the
      share f of the way to the line (k, n) when (tau_hat^T k . a) rho^2 = f (n - k . omega);
  (2) an excursion limit: the largest first-order value A rho of a functional of the linearised
      motion (d_linear.amplitude) reaches a constant c.
"ray by ray": each ray stops at the smaller of its two distances, and the radius is the distance
at which rays of weight 1/2 have stopped. "orbit level": the smaller of the two radii, each
taken over the cloud separately.
"""
from __future__ import annotations

import math

import numpy as np

import d_linear as DL

FRAC4 = {1: 0.25, 2: 0.25, 3: 0.5, 4: 1.0}       # the fractions of rho_geo (frozen_candidates.md)


def load_frame(path, K=None, m=None):
    z = np.load(path)
    fr = {k: z[k] for k in z.files}
    fr["K"] = int(K if K is not None else (z["K"] if "K" in z.files else 1))
    fr["m"] = tuple(int(x) for x in (m if m is not None else (z["m"] if "m" in z.files else (0, 0))))
    fr["U"] = float(fr["U"])
    return fr


def cloud_actions(fr):
    """a (rays, 2) = |xi . c_j| per unit rho, signed scale-free actions per unit rho^2, weights."""
    a, wt = DL.cloud(fr)
    act = 2.0 * math.pi * a ** 2 * np.asarray(fr["sigma"], dtype=float)[None, :] / fr["U"]
    return a, act, wt


def lines_cap(fr, cap):
    import candidates as C
    return C.primitive_lines(list(fr["omega"]), fr["K"], fr["m"], cap)


def lines_pure(fr, cap, modes=(1, 2)):
    """Lines of one stability angle alone, k_j omega_j = n, for k_j up to cap, both neighbouring
    whole numbers admitted for the primitive orbit (the rule of candidates.primitive_lines)."""
    return [l for l in lines_cap(fr, cap) if (l[0] == 0 and 2 in modes) or (l[1] == 0 and 1 in modes)]


def merge(*lists):
    found = {}
    for ls in lists:
        for k1, k2, n, d, order in ls:
            g = math.gcd(math.gcd(abs(k1), abs(k2)), abs(n))
            key = (k1 // g, k2 // g, n // g)
            if key not in found or order < found[key][4]:
                found[key] = (k1, k2, n, d, order)
    return list(found.values())


def res_level(fr, lines, act, frac=None, f_high=1.0):
    """Per ray: largest over the lines of (tau_hat^T k . act) / d / f_order (f_order from `frac`
    for orders listed there, f_high for the others); and the index of that line."""
    tau_hat = np.asarray(fr["tau"], dtype=float) * fr["U"]
    lev = np.full(len(act), -np.inf)
    arg = np.full(len(act), -1)
    for i, (k1, k2, _n, d, order) in enumerate(lines):
        g = (tau_hat[0, :] * k1 + tau_hat[1, :] * k2) / d
        v = (act @ g) / ((frac or {}).get(order, f_high))
        better = v > lev
        lev[better], arg[better] = v[better], i
    return lev, arg


def radius_of_level(level, wt):
    lam = DL.half_weight_level(level, wt)
    return 1.0 / math.sqrt(lam) if lam > 0 else math.inf


def variant(fr, lines=None, frac=FRAC4, f_high=1.0, exc_hull=None, c_exc=None, ray_by_ray=True, detail=False):
    """Radius of one variant. lines None: no resonance part. exc_hull None: no excursion part."""
    a, act, wt = cloud_actions(fr)
    lev = np.full(len(a), -np.inf)
    arg = np.full(len(a), -1)
    if lines is not None:
        lev, arg = res_level(fr, lines, act, frac, f_high)
    r_res = radius_of_level(lev, wt) if lines is not None else math.inf
    if exc_hull is None:
        out = r_res
        binds = None
    else:
        A = DL.amplitude(fr[exc_hull], a)                    # first-order excursion per unit rho
        lev_e = (A / float(c_exc)) ** 2                      # level 1 at rho = c / A
        r_exc = radius_of_level(lev_e, wt)
        if ray_by_ray:
            both = np.maximum(lev, lev_e)
            out = radius_of_level(both, wt)
            lam = 1.0 / out ** 2
            hit = both >= lam * (1 - 1e-9)
            binds = float(wt[hit & (lev_e >= lev)].sum() / wt[hit].sum())    # weight share of the stopped rays stopped by the excursion
        else:
            out = min(r_res, r_exc)
            binds = float(r_exc < r_res)
    if not detail:
        return out
    return {"radius": out, "r_res": r_res, "r_exc": (radius_of_level((DL.amplitude(fr[exc_hull], a) / float(c_exc)) ** 2, wt)
                                                     if exc_hull is not None else math.inf), "exc_share": binds}
