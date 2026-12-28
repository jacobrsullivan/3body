"""Double-precision flow and variational flow in Jacobi coordinates with SciPy's DOP853.

State vector y (72 numbers): z (8), then PhiQ (4 x 8, rows = dQ/dz0), then PhiP (4 x 8).

    dQ/dt   = Minv P                 dP/dt   = -grad U(Q)
    dPhiQ/dt = Minv PhiP             dPhiP/dt = -K(Q) PhiQ
    K = Hessian of U = sum_k w_k c_k c_k^T (x) (I / r_k^3 - 3 d_k d_k^T / r_k^5)

c_k = coefficients of the pair vector d_k in (Q1, Q2): (1, 0), (al, 1), (-be, 1).
"""
from __future__ import annotations

import math

import numpy as np
from scipy.integrate import solve_ivp

from . import jacobi


def make_rhs(m):
    c = jacobi.constants([float(x) for x in m])
    al, be = c["al"], c["be"]
    w0, w1, w2 = c["w"]
    im1, im2 = 1.0 / c["mu1"], 1.0 / c["mu2"]
    minv = np.array([im1, im1, im2, im2])[:, None]
    K = np.empty((4, 4))
    al2, be2 = al * al, be * be
    sqrt = math.sqrt

    def rhs(t, y):
        q1x, q1y, q2x, q2y, p1x, p1y, p2x, p2y = y[:8].tolist()
        ax, ay = q1x, q1y
        bx, by = q2x + al * q1x, q2y + al * q1y
        cx, cy = q2x - be * q1x, q2y - be * q1y
        ra = ax * ax + ay * ay
        rb = bx * bx + by * by
        rc = cx * cx + cy * cy
        ua = w0 / (ra * sqrt(ra)); va = 3.0 * ua / ra
        ub = w1 / (rb * sqrt(rb)); vb = 3.0 * ub / rb
        uc = w2 / (rc * sqrt(rc)); vc = 3.0 * uc / rc
        # tidal 2 x 2 blocks T_k = w_k (I / r^3 - 3 d d^T / r^5)
        axx = ua - va * ax * ax; axy = -va * ax * ay; ayy = ua - va * ay * ay
        bxx = ub - vb * bx * bx; bxy = -vb * bx * by; byy = ub - vb * by * by
        cxx = uc - vc * cx * cx; cxy = -vc * cx * cy; cyy = uc - vc * cy * cy
        k11xx = axx + al2 * bxx + be2 * cxx
        k11xy = axy + al2 * bxy + be2 * cxy
        k11yy = ayy + al2 * byy + be2 * cyy
        k12xx = al * bxx - be * cxx
        k12xy = al * bxy - be * cxy
        k12yy = al * byy - be * cyy
        k22xx = bxx + cxx; k22xy = bxy + cxy; k22yy = byy + cyy
        K[0, 0] = k11xx; K[0, 1] = k11xy; K[0, 2] = k12xx; K[0, 3] = k12xy
        K[1, 0] = k11xy; K[1, 1] = k11yy; K[1, 2] = k12xy; K[1, 3] = k12yy
        K[2, 0] = k12xx; K[2, 1] = k12xy; K[2, 2] = k22xx; K[2, 3] = k22xy
        K[3, 0] = k12xy; K[3, 1] = k12yy; K[3, 2] = k22xy; K[3, 3] = k22yy
        out = np.empty(72)
        out[0] = p1x * im1; out[1] = p1y * im1; out[2] = p2x * im2; out[3] = p2y * im2
        gax, gay = ua * ax, ua * ay
        gbx, gby = ub * bx, ub * by
        gcx, gcy = uc * cx, uc * cy
        out[4] = -(gax + al * gbx - be * gcx)
        out[5] = -(gay + al * gby - be * gcy)
        out[6] = -(gbx + gcx)
        out[7] = -(gby + gcy)
        out[8:40] = (minv * y[40:72].reshape(4, 8)).ravel()
        out[40:72] = -(K @ y[8:40].reshape(4, 8)).ravel()
        return out

    return rhs


def propagate(m, z0, T, rtol=1e-13, atol=1e-13, max_nfev=20_000_000):
    """Integrate state and 8 x 8 variational matrix over [0, T].

    Returns (zT list of 8 floats, Phi as 8 x 8 list of lists, info dict)."""
    rhs = make_rhs(m)
    y0 = np.zeros(72)
    y0[:8] = [float(x) for x in z0]
    y0[8:40] = np.eye(8)[:4].ravel()
    y0[40:72] = np.eye(8)[4:].ravel()
    sol = solve_ivp(rhs, (0.0, float(T)), y0, method="DOP853", rtol=rtol, atol=atol)
    info = {"integrator": "scipy DOP853", "rtol": rtol, "atol": atol, "nfev": int(sol.nfev),
            "ok": bool(sol.success), "message": str(sol.message)}
    y = sol.y[:, -1]
    Phi = np.vstack([y[8:40].reshape(4, 8), y[40:72].reshape(4, 8)])
    return y[:8].tolist(), Phi.tolist(), info
