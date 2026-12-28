"""Geometry of the neighbours' actions and the resonance lines. DEVELOPMENT, exploratory.

Pure functions of one orbit's stored quantities; no file is read here.

Notation (all from the orbit alone):
  omega = (omega_1, omega_2)   stability angles, turns per period
  sigma = (sigma_1, sigma_2)   Krein signs, +1 or -1
  tau                          twist matrix (2 x 2, symmetric), raw units
  U = T |H|                    action unit;  tau_hat = tau * U
  c_j(phi)                     mode projections (experiment 101, section 3.1): a displacement
                               d = rho B(phi) xi, |xi| = 1, has |z_j|^2 = rho^2 |xi . c_j(phi)|^2
Scale-free signed action of a neighbour at distance rho:  Ihat_j = rho^2 a_j,
  a_j = 2 pi sigma_j |xi . c_j(phi)|^2 / U     (the neighbour's "ray" in the action plane).
Normal form theta -> theta + omega + tau I: the angles of a neighbour with actions Ihat are
omega + tau_hat Ihat. Resonance line of k = (k1, k2) and the whole number n:
  k . (omega + tau_hat Ihat) = n   <=>   (tau_hat^T k) . Ihat = d,   d = n - k . omega.
Along a ray the left side is rho^2 * (tau_hat^T k) . a. With lam = (tau_hat^T k) . a / d the ray
meets the line at rho = lam^(-1/2) when lam > 0 and never when lam <= 0. Because a_j carries the
sign sigma_j, every point of the ray lies in the admissible quadrant sigma_j I_j >= 0.
S2 is the special case of the two rays along the axes: S2 = min over lines and axes of d / (tau_hat^T k)_j.
"""
from __future__ import annotations

import math

import numpy as np

#: resonance vectors with 0 < |k1| + |k2| <= 4, one of each pair +-k (order of rfi.normal_form.resonances)
KLIST = [(k1, k2) for k1 in range(0, 5) for k2 in range(-4, 5)
         if 0 < abs(k1) + abs(k2) <= 4 and not (k1 == 0 and k2 < 0)]
N_DIR = 128                    # directions of the fixed design
SEED_DIR = [20261228, 1]       # seed of the fixed design of directions
TYPES = ("single", "joint", "exch")


def directions(n_dir=N_DIR, seed=SEED_DIR):
    """Fixed design of unit vectors of R^4 (isotropic)."""
    rng = np.random.default_rng(seed)
    x = rng.standard_normal((n_dir, 4))
    return x / np.linalg.norm(x, axis=1)[:, None]


def resonance_lines(omega, sigma, tau_hat, max_order=4, sides="near", mult=1, m=(0, 0)):
    """Distinct resonance lines of order <= max_order.

    For each k of KLIST the whole numbers n next to x = k.omega on either side: the nearer one
    is the "near" line (d = n - x), the other the "far" line; sides="near" keeps only the near
    one (the lines S2 uses), sides="both" keeps both. A line with d = 0 is skipped.

    mult, m: for a record that is `mult` circuits of a primitive orbit, with stored angles
    omega_j = mult * omega'_j - m_j (g06_primitive.py), only the whole numbers n with
    n + k.m a multiple of mult are lines of the vector k of the primitive orbit; the others are
    lines of order mult * |k| and are left out. Near and far are then the nearer and the farther
    of the two admitted whole numbers that bracket x. mult = 1 admits every whole number.

    Lines are identified by (k1, k2, n) divided by the greatest common divisor of the three
    moduli; of several admitted vectors on one line the one of lowest order is kept, and that
    order is the order of the line. Type of a line: "single" when k1 = 0 or k2 = 0; otherwise
    "joint" when sigma_1 k1 sigma_2 k2 > 0 (the resonance moves the two squared amplitudes in
    the same direction) and "exch" when it is < 0 (it moves them in opposite directions).
    Returns a list of dicts sorted by (order, k1, k2, n): k, n, d, order, type, side, g (2-vector
    tau_hat^T k / d, so that lam = g . a).
    """
    tau_hat = np.asarray(tau_hat, dtype=float)
    mult = int(mult)
    seen = {}
    for k in KLIST:
        order = abs(k[0]) + abs(k[1])
        if order > max_order:
            continue
        x = k[0] * omega[0] + k[1] * omega[1]
        r = (-(k[0] * int(m[0]) + k[1] * int(m[1]))) % mult
        lo = r + mult * math.floor((x - r) / mult)          # largest admitted whole number <= x
        hi = lo + mult
        pair = sorted([(lo, lo - x), (hi, hi - x)], key=lambda t: abs(t[1]))
        cands = [(pair[0][0], pair[0][1], "near")]
        if sides == "both":
            cands.append((pair[1][0], pair[1][1], "far"))
        for n, d, side in cands:
            if d == 0.0:
                continue
            g = math.gcd(math.gcd(abs(k[0]), abs(k[1])), abs(n))
            key = (k[0] // g, k[1] // g, n // g)
            if key in seen and seen[key]["order"] <= order:
                continue
            if k[0] == 0 or k[1] == 0:
                typ = "single"
            else:
                typ = "joint" if sigma[0] * k[0] * sigma[1] * k[1] > 0 else "exch"
            seen[key] = {"k": k, "n": n, "d": d, "order": order, "type": typ, "side": side,
                         "g": (tau_hat.T @ np.array(k, dtype=float)) / d}
    return sorted(seen.values(), key=lambda r: (r["order"], r["k"], r["n"]))


def cloud(c, w, sigma, U, xi=None, phase_step=1):
    """Rays of the isotropic draw: a (n, 2) and weights (n,), n = phases x directions.
    a_j = 2 pi sigma_j |xi . c_j(phi)|^2 / U."""
    if xi is None:
        xi = directions()
    c = np.asarray(c)[::phase_step]
    w = np.asarray(w, dtype=float)[::phase_step]
    amp = np.abs(np.einsum("gmk,dk->gdm", c, xi)) ** 2            # (G, D, 2)
    a = 2.0 * math.pi * amp * np.asarray(sigma, dtype=float)[None, None, :] / U
    wt = np.repeat(w[:, None], len(xi), axis=1)
    return a.reshape(-1, 2), (wt / wt.sum()).ravel()


def wquantile(v, w, q):
    """Weighted quantile (lower): the smallest v at which the cumulated weight reaches q.
    v may contain +inf. Returns +inf when the weight of finite values is below q."""
    order = np.argsort(v, kind="mergesort")   # order-preserving sort
    v, w = v[order], w[order]
    cw = np.cumsum(w)
    i = int(np.searchsorted(cw, q * cw[-1], side="left"))
    return float(v[min(i, len(v) - 1)])


def lam_table(a, lines):
    """lam (n_rays, n_lines) = (tau_hat^T k) . a / d: a ray meets line l at rho = lam^(-1/2) if lam > 0."""
    if not lines:
        return np.zeros((len(a), 0))
    g = np.array([ln["g"] for ln in lines])
    return a @ g.T


def _radius_from_lam(lam_fatal, wt, q):
    """q-quantile over rays of the distance at which the ray's fatal level lam_fatal is met."""
    with np.errstate(divide="ignore"):
        r = np.where(lam_fatal > 0, 1.0 / np.sqrt(np.where(lam_fatal > 0, lam_fatal, 1.0)), np.inf)
    return wquantile(r, wt, q)


def kth_largest(lam, kth):
    """Per ray the kth-largest lam over the columns (kth = 1: the first line met; 2: the second)."""
    if lam.shape[1] < kth:
        return np.full(lam.shape[0], -np.inf)
    if kth == 1:
        return lam.max(axis=1)
    return np.partition(lam, lam.shape[1] - kth, axis=1)[:, lam.shape[1] - kth]


def select(lines, max_order=4, types=TYPES, min_order=1):
    return [i for i, ln in enumerate(lines) if min_order <= ln["order"] <= max_order and ln["type"] in types]


def radius_first(a, wt, lines, idx, q=0.5, kth=1, frac=None):
    """Distance at which a share q of the rays has met its kth distinct line among lines[idx].
    frac: optional dict order -> f; a line then counts as met at f times the action of the line
    (lam is divided by f). Returns +inf when fewer than a share q of the rays ever meet one."""
    if not idx:
        return math.inf
    lam = lam_table(a, [lines[i] for i in idx])
    if frac is not None:
        f = np.array([frac[lines[i]["order"]] for i in idx], dtype=float)
        lam = lam / f[None, :]
    return _radius_from_lam(kth_largest(lam, kth), wt, q)


def radius_ray(avec, lines, idx):
    """Distance at which ONE ray a meets its first line among lines[idx] (+inf if none)."""
    if not idx:
        return math.inf
    lam = lam_table(np.asarray(avec, dtype=float)[None, :], [lines[i] for i in idx]).max()
    return 1.0 / math.sqrt(lam) if lam > 0 else math.inf


def rho_S2(omega, sigma, tau, U, kappa_exact, max_order=4):
    """Reference: sqrt(S2 U / (2 pi kappa_exact)) with S2 the smallest admissible single-mode
    action over the vectors of KLIST (rfi.normal_form.resonance_action). Returns (rho_S2, S2)."""
    tau = np.asarray(tau, dtype=float)
    best = math.inf
    for k in KLIST:
        if abs(k[0]) + abs(k[1]) > max_order:
            continue
        x = k[0] * omega[0] + k[1] * omega[1]
        d = round(x) - x
        t = tau.T @ np.array(k, dtype=float)
        for j in range(2):
            if t[j] != 0.0:
                act = d / t[j]
                if act * sigma[j] >= 0:
                    best = min(best, abs(act) / U)
    return (math.sqrt(best * U / (2.0 * math.pi * kappa_exact)) if math.isfinite(best) else math.inf), best


def radius_rules(a, wt, lines, rules, q=0.5):
    """General cloud radius. rules: list of (idx, kth, frac). A ray's fatal level is the largest,
    over the rules, of the kth-largest lam / f among lines[idx] (f = frac[order] or 1); the ray is
    lost at rho = level^(-1/2). Returns the q-quantile of that distance over the rays (+inf when
    fewer than a share q of the rays are ever lost)."""
    level = np.full(len(a), -np.inf)
    for idx, kth, frac in rules:
        if not idx:
            continue
        lam = lam_table(a, [lines[i] for i in idx])
        if frac is not None:
            lam = lam / np.array([frac[lines[i]["order"]] for i in idx], dtype=float)[None, :]
        level = np.maximum(level, kth_largest(lam, kth))
    return _radius_from_lam(level, wt, q)
