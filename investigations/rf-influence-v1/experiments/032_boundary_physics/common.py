"""Shared helpers for experiment 032 (boundary physics). Development tier only.

Body roles in the development family liliao_large/roadmap_case2 (established by
01_orbit_table.py, column wind_*): bodies 2 and 3 form the close pair ("inner"), body 1 is the
outer body. Units G = 1.
"""
from __future__ import annotations

import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

EXP = ROOT / "experiments" / "032_boundary_physics"
RES = ROOT / "results" / "032_boundary_physics"
RES.mkdir(parents=True, exist_ok=True)
LABELS_CASE2 = ROOT / "results" / "labels_rung0" / "liliao_large__roadmap_case2.jsonl"
DEV_SUBSETS = ("roadmap_case1", "roadmap_case2")   # the only subsets this experiment may load


def load_dev(subset):
    """Load a development subset through rfi.catalog (tier-checked)."""
    from rfi import catalog
    if subset not in DEV_SUBSETS:
        raise ValueError(f"experiment 032 is restricted to {DEV_SUBSETS}")
    assert catalog.tier("liliao_large", subset) == "dev"
    return catalog.load("liliao_large", subset)


def cross(a, b):
    return a[..., 0] * b[..., 1] - a[..., 1] * b[..., 0]


def kepler_elements(r, v, mu):
    """Osculating planar two-body elements from relative position r, velocity v (arrays (..., 2))
    and gravitational parameter mu. Returns a, e, pomega (direction of periapsis), h (signed)."""
    rn = np.hypot(r[..., 0], r[..., 1])
    v2 = np.sum(v * v, axis=-1)
    eps = 0.5 * v2 - mu / rn
    a = -mu / (2.0 * eps)
    h = cross(r, v)
    rv = np.sum(r * v, axis=-1)
    ex = ((v2 - mu / rn) * r[..., 0] - rv * v[..., 0]) / mu
    ey = ((v2 - mu / rn) * r[..., 1] - rv * v[..., 1]) / mu
    return a, np.hypot(ex, ey), np.arctan2(ey, ex), h


def euler_collinear(mL, mM, mR):
    """Euler collinear central configuration with mM between mL and mR.
    Positions 0, 1, 1 + lam with lam the positive root of Euler's quintic [MEM, verified in
    01_orbit_table.py by the central-configuration residual]. Returns (lam, I, U) with I the
    moment of inertia about the centre of mass and U = sum m_i m_j / r_ij for unit r(L, M)."""
    c = [mL + mM, 3 * mL + 2 * mM, 3 * mL + mM, -(mM + 3 * mR), -(2 * mM + 3 * mR), -(mM + mR)]
    roots = np.roots(c)
    lam = [float(z.real) for z in roots if abs(z.imag) < 1e-9 and z.real > 0]
    assert len(lam) == 1, (roots, mL, mM, mR)
    lam = lam[0]
    x = np.array([0.0, 1.0, 1.0 + lam])
    m = np.array([mL, mM, mR], float)
    xc = x - np.sum(m * x) / m.sum()
    I = float(np.sum(m * xc * xc))
    U = mL * mM / 1.0 + mM * mR / lam + mL * mR / (1.0 + lam)
    # central-configuration residual: acceleration_i = -omega^2 * xc_i with one omega^2
    acc = np.array([sum(m[j] * (x[j] - x[i]) / abs(x[j] - x[i]) ** 3 for j in range(3) if j != i)
                    for i in range(3)])
    w2 = U / I                                  # omega^2 of the relative equilibrium
    resid = float(np.max(np.abs(acc + w2 * xc)) / np.max(np.abs(acc)))
    return lam, I, U, resid


def hill_critical(m1, m2, m3):
    """(L^2 |E|) at the three Euler collinear relative equilibria, G = 1: for a relative
    equilibrium omega^2 I = U, E = -U/2, L = I omega, hence L^2 |E| = I U^2 / 2 (scale-free).
    Returned in the order: body 1 in the middle, body 2 in the middle, body 3 in the middle;
    plus the largest central-configuration residual."""
    out, res = [], 0.0
    for (L, M, R) in ((m2, m1, m3), (m1, m2, m3), (m1, m3, m2)):
        lam, I, U, r = euler_collinear(L, M, R)
        out.append(0.5 * I * U * U)
        res = max(res, r)
    return out, res


def lagrange_L2E(m1, m2, m3):
    """L^2 |E| of the circular equilateral (Lagrange) relative equilibrium: I U^2 / 2."""
    M = m1 + m2 + m3
    I = (m1 * m2 + m2 * m3 + m3 * m1) / M      # unit side
    U = m1 * m2 + m2 * m3 + m3 * m1
    return 0.5 * I * U * U


# ---------------------------------------------------------------------------------------------
# Symmetric relative periodic orbits in the catalogue's collinear convention, and a corrector
# that does not use variational equations (finite-difference Jacobian of the half-period map
# restricted to the 4 unknowns).
# ---------------------------------------------------------------------------------------------
def state_from_params(u, masses):
    """u = (x1, v1, v2, T). r1 = (x1, 0), r2 = (1, 0), r3 = (0, 0); velocities (0, v1), (0, v2),
    (0, -(m1 v1 + m2 v2)/m3); centre of mass moved to the origin. Returns the 12-vector."""
    m1, m2, m3 = masses
    x1, v1, v2 = u[0], u[1], u[2]
    q = np.array([[x1, 0.0], [1.0, 0.0], [0.0, 0.0]])
    v = np.array([[0.0, v1], [0.0, v2], [0.0, -(m1 * v1 + m2 * v2) / m3]])
    q = q - (np.array(masses)[:, None] * q).sum(0) / sum(masses)
    return np.concatenate([q.ravel(), v.ravel()])


def half_residual(u, masses, theta, tol=1e-18):
    """Reversing-symmetry condition at T/2: in the frame rotated by theta/2 every body is on the
    x axis with velocity along y. Returns the 6 numbers (y_i, vx_i) that must vanish."""
    from rfi import dynamics as dyn
    s = dyn.propagate(state_from_params(u, masses), masses, 0.5 * u[3], 2, tol=tol)
    c, sn = np.cos(-theta / 2), np.sin(-theta / 2)
    q, v = s[:6].reshape(3, 2), s[6:].reshape(3, 2)
    y = sn * q[:, 0] + c * q[:, 1]
    vx = c * v[:, 0] - sn * v[:, 1]
    return np.concatenate([y, vx])


def correct(u0, masses, theta, maxit=15, ftol=5e-12, xtol=2e-12, h=1e-7):
    """Newton iteration (least squares, 6 equations, 4 unknowns) on half_residual with a
    forward-difference Jacobian in (x1, v1, v2, T). Converged when the residual, with the
    velocity rows divided by the largest starting speed, is below ftol, or when the Newton
    step is below xtol (relative) with a residual below 1e-9.
    Returns (u, scaled residual, iterations, converged)."""
    u = np.array(u0, float)
    vs = max(1.0, float(np.max(np.abs(state_from_params(u, masses)[6:]))))
    scale = np.array([1.0, 1.0, 1.0, vs, vs, vs])
    F = half_residual(u, masses, theta)
    nF = float(np.max(np.abs(F / scale)))
    for it in range(maxit):
        if nF < ftol:
            return u, nF, it, True
        J = np.empty((6, 4))
        for k in range(4):
            du = np.zeros(4)
            du[k] = h * max(1.0, abs(u[k]))
            J[:, k] = (half_residual(u + du, masses, theta) - F) / du[k]
        step = np.linalg.lstsq(J, -F, rcond=None)[0]
        if not np.all(np.isfinite(step)) or np.max(np.abs(step)) > 0.3:
            return u, nF, it, False
        u = u + step
        F = half_residual(u, masses, theta)
        nF = float(np.max(np.abs(F / scale)))
        if np.max(np.abs(step) / np.maximum(1.0, np.abs(u))) < xtol and nF < 1e-9:
            return u, nF, it + 1, True
    return u, nF, maxit, nF < ftol


def invariants(u, masses):
    """Energy, angular momentum and scale-free combinations of the orbit with parameters u."""
    from rfi import dynamics as dyn
    s0 = state_from_params(u, masses)
    E = dyn.energy(s0, masses, 2)
    L = dyn.angular_momentum(s0, masses, 2)[2]
    return {"E": E, "L": L, "L2E": L * L * abs(E), "tau": u[3] * abs(E) ** 1.5}
