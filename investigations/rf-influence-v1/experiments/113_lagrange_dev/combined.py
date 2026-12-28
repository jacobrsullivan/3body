"""Experiment 113: a candidate radius with an excursion limit. DEVELOPMENT PHASE; nothing is frozen.

Every function takes quantities of ONE linearly stable planar repeating orbit (twist status "ok")
and returns a predicted radius of the region of regular motion in the scale-free distance of
src/rfi/neighbourhood.py. No function reads a measured neighbour.

Definitions
-----------
c_j(phi), w     mode projections on the 2,048 stretched-time phases and the phase weights
                (results/106_refine_judge/frozen_candidates.md section 1); d_linear.frame computes
                them exactly as experiments/105_refine_geometry/g01_cmodes.py does.
cloud           the fixed cloud of rays of rho_geo: 128 directions xi of
                numpy.random.default_rng([20261228, 1]), every second phase, phase weights. A ray
                has the first-order mode amplitudes a_j = |xi . c_j(phi)| per unit distance rho.
u_j(phi)        Q S Phi(phi) v_j: the first-order change of the shape (r12, r13, r23) / ell caused
                by a unit amplitude of mode j at phase phi, with the part along the tangent of the
                reference shape curve removed (S = d(r12, r13, r23) / d(state) / ell, Q the
                projection, v_j the mode vector normalised to Omega(Re v_j, Im v_j) = sigma_j / 2).
A(a)            largest first-order shape excursion of a motion with mode amplitudes a = (a_1, a_2),
                over all phases of the orbit and of the two modes:
                    A(a) = 2 max over phi and unit vectors n of (a_1 |n . u_1(phi)| + a_2 |n . u_2(phi)|),
                evaluated on every 8th of the 2,048 phases and 512 fixed unit vectors n, and stored
                as the corner points of the upper convex hull of the points (|n.u_1|, |n.u_2|)
                (d_linear.upper_hull; the result is exact for that grid).
E_lin           the value of A reached or exceeded by rays of weight 1/2: the first-order shape
                excursion per unit displacement, in units of the orbit's mass-weighted size ell.

Radii
-----
rho_exc(c_e)                = c_e / E_lin
rho_combined_orbit(R, c_e)  = min(R, c_e / E_lin)          R any radius of frozen_candidates.md
rho_geo_exc(c_e)            "ray by ray": every ray of the cloud stops at the smaller of its
                            resonance distance (step 3 of rho_geo: level Lambda, distance
                            Lambda^(-1/2)) and its excursion distance c_e / A(a); the radius is the
                            distance at which rays of weight 1/2 have stopped (step 4 of rho_geo
                            with the level max(Lambda, (A / c_e)^2)).

rho_combined_orbit_er(R, c)   exploratory second reading: min(R, c r_max / (ell E_lin))

Numbers: see C_E, C_E_PRINCIPLED, C_ER_EXPLORATORY below and README.md section 8.
"""
from __future__ import annotations

import math

import numpy as np

import d_linear as DL
import d_variants as V

#: The one number of the excursion limit: tuned by d10_repair.py on the 24 orbits of the tuning half
#: of the Lagrange development set so that the median of log10(measured rho_50 / min(rho_geo,
#: c_e / E_lin)) is 0 there (bisection; results/113_lagrange_dev/repair.json gives 1.58475).
C_E = 1.585
#: What a principled argument gives with no tuning: "the linearised motion changes the shape by the
#: orbit's own mass-weighted size ell". Scored beside the tuned value; it is too strict on the
#: Lagrange development set (README.md).
C_E_PRINCIPLED = 1.0
#: Exploratory second reading (rho_combined_orbit_er): the limit stated on E_lin ell / r_max, the
#: first-order change of a pair distance as a share of the largest pair distance of the orbit. The
#: value was chosen with all six development sets in view and is NOT the value tuned on the tuning
#: half (0.106, which worsens the catalogue set R3).
C_ER_EXPLORATORY = 0.16


def linear_frame(orb, omega):
    """c, w and the corner points of the shape-excursion functional of one orbit (one period of
    the first-order variational equations). orb: the record `orb` of a prep.jsonl row."""
    fr = DL.frame(orb, omega)
    return {"c": fr["c"], "w": fr["w"], "hull_shape": fr["hull_shape"], "sigma": fr["sigma"]}


def E_lin(c, w, hull_shape):
    """First-order shape excursion per unit displacement (units of ell), median over the cloud."""
    a, wt = DL.cloud({"c": c, "w": w})
    return DL.half_weight_level(DL.amplitude(hull_shape, a), wt)


def rho_exc(c, w, hull_shape, c_e=C_E):
    e = E_lin(c, w, hull_shape)
    return float(c_e) / e if e > 0 else math.inf


def rho_combined_orbit(radius, c, w, hull_shape, c_e=C_E):
    """min(radius, c_e / E_lin). NaN radius stays NaN (abstain)."""
    if radius is None or (isinstance(radius, float) and math.isnan(radius)):
        return math.nan
    return min(float(radius), rho_exc(c, w, hull_shape, c_e))


def rho_geo_exc(omega, sigma, tau, U, c, w, hull_shape, K=1, m=(0, 0), c_e=C_E):
    """rho_geo with the excursion limit applied ray by ray. c_e = inf gives rho_geo itself."""
    import candidates as C
    if not C._check_basic(omega, sigma, tau, U):
        return math.nan
    fr = {"c": c, "w": w, "hull_shape": hull_shape, "omega": np.asarray(omega, dtype=float), "sigma": np.asarray(sigma),
          "tau": np.asarray(tau, dtype=float), "U": float(U), "K": int(K), "m": tuple(int(x) for x in m)}
    lines = V.lines_cap(fr, C.ORDER_CAP)
    if math.isinf(c_e):
        return V.variant(fr, lines)
    return V.variant(fr, lines, exc_hull="hull_shape", c_exc=float(c_e), ray_by_ray=True)


def rho_combined_orbit_er(radius, c, w, hull_shape, ell, r_max, c_er=C_ER_EXPLORATORY):
    """Exploratory second reading: min(radius, c_er r_max / (ell E_lin)). ell and r_max are the
    fields of the orbit record of rfi.neighbourhood.prepare_orbit (mass-weighted size, largest
    pair distance over the period)."""
    if radius is None or (isinstance(radius, float) and math.isnan(radius)):
        return math.nan
    e = E_lin(c, w, hull_shape)
    return min(float(radius), float(c_er) * float(r_max) / (float(ell) * e)) if e > 0 else float(radius)
