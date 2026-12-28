"""DEVELOPMENT, exploratory. Predicted radii of the regular region of one linearly stable orbit.

Every function takes quantities of ONE orbit and returns radii in the scale-free distance rho of
rfi.neighbourhood.  No number in this file was fitted to a measured radius; the fixed numbers are
2 pi, the order cap 4, the share 1/2 that defines rho_50, and the sizes of the fixed design.

Inputs (all from the orbit alone)
  omega (2,), sigma (2,), tau (2, 2)   stability angles (turns per period), Krein signs, twist
                                       matrix in raw units (rfi.normal_form.analyse)
  jet                                  dict with lam, sigma, B, C, den2, H2, R, den3 (order-3 jet in
                                       eigen-coordinates; results/104_dev_master/jets/<set>.npz):
                                       only for the candidates that use widths
  c (G, 2, 4) complex, w (G,)          mode projections c_j(phi_g) on G phases and their weights
                                       (experiments/105_refine_widths/w01_design.py): a displacement
                                       rho B(phi) xi has |z_j|^2 = rho^2 |xi . c_j(phi)|^2
  kappa_1, kappa_2                     phase-and-direction means of |xi . c_j|^2 (the mean ray)

Conventions
  action of mode j           I_j = 2 pi sigma_j |z_j|^2 (raw units)
  ray of a neighbour         I_j(rho) = 2 pi sigma_j kap_j rho^2, kap_j = |xi . c_j(phi)|^2
  resonance line (k, k0)     reduced by the greatest common divisor; d = k0 - k.omega; order |k1|+|k2|
  centre on a ray            rho_c = sqrt(d / a), a = k . tau (2 pi sigma kap), defined when d / a > 0
  zone of a line of order n = 3, 4 on a ray
                             |d - a rho^2| <= 2 sqrt(F |M|),  F = 2 |A_k| kap_1^(|k1|/2) kap_2^(|k2|/2) rho^n,
                             M = k . tau k   (pendulum approximation; README section 3)

Tie rules and undefined terms
  d = 0 for a line of order <= 4      the orbit is on the resonance: radius 0
  a = 0, or d / a < 0                 the ray never reaches the centre of that line: rho_c = inf
  M = 0 or A_k = 0                    the zone has zero width: only its centre counts, and for the
                                      zone rules a zero-width zone is never "inside"
  fewer than half of the rays lost at every rho    radius = inf ("no limit found below the grid end")
  ties between lines                  the minimum is taken; the line of lowest order is named
"""
from __future__ import annotations

import math

import numpy as np

import w_lib as W

SEED_DIRECTIONS = [20261227, 1]     # the fixed design of 512 directions of experiment 101
N_DIR = 512
N_DIR_ZONE = 16                     # directions used by the rules that need a grid in rho
ZGRID = np.logspace(-7, 1, 401)     # 0.02 dex per step
SHARE = 0.5                         # rho_50: half of the neighbours


def directions(n=N_DIR):
    rng = np.random.default_rng(SEED_DIRECTIONS)
    x = rng.standard_normal((N_DIR, 4))
    x /= np.linalg.norm(x, axis=1)[:, None]
    return x[:n]


def design_rays(c, w, n_dir=N_DIR):
    """kap (G * n_dir, 2) and weights (G * n_dir,) of the fixed design: every phase of the grid with
    its weight, combined with the first n_dir directions of the fixed design."""
    amp = np.abs(np.einsum("gmk,dk->gdm", np.asarray(c, dtype=complex), directions(n_dir))) ** 2
    kap = amp.reshape(-1, 2)
    wt = np.repeat(np.asarray(w, float) / n_dir, n_dir)
    return kap, wt / wt.sum()


def _upper_quantile(v, wt, share):
    """Largest x such that the weight of {v >= x} is at least `share`."""
    o = np.argsort(-v)
    cw = np.cumsum(wt[o])
    i = int(np.searchsorted(cw, share * cw[-1] * (1 - 1e-12)))
    return float(v[o][min(i, len(v) - 1)])


# ------------------------------------------------------------------------------------------------
# RECOMMENDED: coverage radius without widths
# ------------------------------------------------------------------------------------------------
def rho_cov(omega, sigma, tau, kap, wt, share=SHARE, max_line_order=4):
    """Smallest rho at which at least `share` (by weight) of the rays have reached the centre of a
    resonance line of order <= max_line_order:  ray r reaches a line when rho^2 lam_r >= 1 with
    lam_r = max over lines of (k . tau e_r) / d_k, e_r = 2 pi sigma kap_r.
    rho_cov = (upper share-quantile of lam)^(-1/2); inf when that quantile is <= 0; 0 when d_k = 0."""
    e = 2 * math.pi * np.asarray(sigma, float)[None, :] * np.asarray(kap, float)
    lam = np.full(len(e), -np.inf)
    for ln in W.lines(omega):
        if ln["order"] > max_line_order:
            continue
        if ln["d"] == 0.0:
            return 0.0
        a = e @ (np.asarray(tau, float) @ np.array(ln["k"], float))
        lam = np.maximum(lam, a / ln["d"])
    q = _upper_quantile(lam, wt, share)
    return 1.0 / math.sqrt(q) if q > 0 else math.inf


def rho_cov_from_orbit(omega, sigma, tau, c, w, share=SHARE, max_line_order=4):
    """rho_cov on the fixed design (G phases x 512 directions).  This is the pipeline function."""
    kap, wt = design_rays(c, w, N_DIR)
    return rho_cov(omega, sigma, tau, kap, wt, share, max_line_order)


# ------------------------------------------------------------------------------------------------
# coverage radii with widths (rules on a grid of rho)
# ------------------------------------------------------------------------------------------------
ZONE_RULES = ("centre", "le2", "zone_now", "zone_cum", "zone_pass", "overlap_now", "overlap_cum")


def coverage_zone(omega, sigma, tau, A, kap, wt, share=SHARE):
    """Radii of the grid rules.  A ray is lost at rho when
      centre       it has passed the centre of a line of order <= 4
      le2          it has passed the centre of a line of order 1 or 2
      zone_now     le2, or it is inside the zone of a line of order 3 or 4 at rho
      zone_cum     le2, or it has entered such a zone at some smaller rho (inner border)
      zone_pass    centre, or zone_now
      overlap_now  le2, or it is inside two zones at rho
      overlap_cum  le2, or it has been inside two zones at once at some smaller rho
    Radius = first point of ZGRID at which the lost weight is at least `share`; inf when never."""
    kap = np.asarray(kap, float)
    e = 2 * math.pi * np.asarray(sigma, float)[None, :] * kap
    g = ZGRID.astype(np.float32)
    g2 = g * g
    n = len(kap)
    p12 = np.zeros((n, len(g)), bool)
    p34 = np.zeros_like(p12)
    nin = np.zeros((n, len(g)), np.int8)
    tau = np.asarray(tau, float)
    for ln in W.lines(omega):
        k = np.array(ln["k"], float)
        d = ln["d"]
        a = (e @ (tau @ k)).astype(np.float32)
        passed = (a[:, None] * g2[None, :] / np.float32(d)) >= 1
        if ln["order"] <= 2:
            p12 |= passed
            continue
        p34 |= passed
        Ak = A[ln["k"]]["A"]
        M = abs(float(k @ tau @ k))
        if Ak == 0 or M == 0:
            continue
        f = 2 * Ak * kap[:, 0] ** (abs(k[0]) / 2) * kap[:, 1] ** (abs(k[1]) / 2)
        wd = (2 * np.sqrt(f * M)).astype(np.float32)
        nin += np.abs(np.float32(d) - a[:, None] * g2[None, :]) <= wd[:, None] * g[None, :] ** (ln["order"] / 2)
    lost = {"centre": p12 | p34, "le2": p12, "zone_now": p12 | (nin >= 1),
            "zone_cum": p12 | np.maximum.accumulate(nin >= 1, axis=1), "zone_pass": p12 | p34 | (nin >= 1),
            "overlap_now": p12 | (nin >= 2), "overlap_cum": p12 | np.maximum.accumulate(nin >= 2, axis=1)}
    out = {}
    for name, L in lost.items():
        frac = wt @ L
        b = frac >= share * (1 - 1e-12)
        out[name] = float(ZGRID[int(np.argmax(b))]) if b.any() else math.inf
    return out


# ------------------------------------------------------------------------------------------------
# radii on the mean ray (kappa_1, kappa_2)
# ------------------------------------------------------------------------------------------------
def mean_ray(omega, sigma, tau, A, kap, tau_k=None, xterm=False):
    """Radii on the mean ray.  Lines of order 1 and 2 act at their centre in every rule.
      centre_all    first centre of any line of order <= 4
      inner_all     first inner border of a zone of order 3 or 4
      inner_3       the same with zones of order 3 only
      inner_4       the same with zones of order 4 only
      outer_first   outer border of the zone that is entered first
      overlap       first rho inside two zones at once (start of the first intersection of two zones)
    """
    zs = W.zones(omega, sigma, tau, kap, A, tau_k=tau_k, xterm=xterm)
    lo = [z for z in zs if z["order"] <= 2]
    hi = [z for z in zs if z["order"] >= 3]
    c12 = min([z["rho_c"] for z in lo], default=math.inf)
    out = {"centre_all": min(z["rho_c"] for z in zs), "centre_le2": c12,
           "inner_all": min(c12, min([z["rho_in"] for z in hi], default=math.inf)),
           "inner_3": min(c12, min([z["rho_in"] for z in hi if z["order"] == 3], default=math.inf)),
           "inner_4": min(c12, min([z["rho_in"] for z in hi if z["order"] == 4], default=math.inf))}
    ent = [z for z in hi if math.isfinite(z["rho_in"])]
    first = min(ent, key=lambda z: (z["rho_in"], z["order"])) if ent else None
    out["outer_first"] = min(c12, first["rho_out"] if first else math.inf)
    ov = math.inf
    for i in range(len(ent)):
        for j in range(i + 1, len(ent)):
            a, b = ent[i], ent[j]
            if a["rho_in"] <= b["rho_out"] and b["rho_in"] <= a["rho_out"]:
                ov = min(ov, max(a["rho_in"], b["rho_in"]))
    out["overlap"] = min(c12, ov)
    out["_first"] = first
    out["_zones"] = zs
    return out


# ------------------------------------------------------------------------------------------------
# S2 on the axes, restricted by order (the frame of rho_S2: all action in one mode)
# ------------------------------------------------------------------------------------------------
def s2_axis(omega, sigma, tau, U, kappa_exact, keep=lambda ln: True):
    """sqrt(S U / (2 pi kappa_exact)) with S = (1/U) min over lines kept and modes j of
    |d / (tau k)_j| among pairs whose d / (tau k)_j has the sign sigma_j (the rule of S2)."""
    best = math.inf
    tau = np.asarray(tau, float)
    for ln in W.lines(omega):
        if not keep(ln):
            continue
        a = tau.T @ np.array(ln["k"], float)
        for j in range(2):
            if a[j] == 0.0:
                continue
            Ij = ln["d"] / a[j]
            if Ij * sigma[j] >= 0:
                best = min(best, abs(Ij))
    return math.sqrt(best / (2 * math.pi * kappa_exact)) if math.isfinite(best) else math.inf
