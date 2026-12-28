"""Multiprecision Taylor-series integrator in fixed-point integer arithmetic (written for labeller B).

Numbers are Python integers x_fp = floor(x * 2^p) (p fractional bits, absolute resolution 2^-p);
a product is (a * b) >> p.  Arrays of such integers are NumPy object arrays, so convolutions and
the matrix products of the variational equations run as np.dot calls over exact integers.

Method.  One step of size h uses the scaled time tau = t / h.  With the series
    z(tau) = sum_k z_k tau^k,   PhiQ, PhiP likewise,
the coefficients follow from the equations of motion in Jacobi coordinates (jacobi.py, dp853.py)
by the usual recurrences of automatic differentiation:
    d_kappa   pair vectors (linear in Q)
    e_xx, e_xy, e_yy = products of their components;   s = e_xx + e_yy = r^2
    u = w s^(-3/2),  v = 3 w s^(-5/2)  by   k s_0 u_k = sum_{j=1..k} (a j - (k - j)) s_j u_{k-j},
                                             a = -3/2 resp. -5/2
    g = d u  (forces),    t = u I - (e v)  (tidal 2 x 2 block),   K = sum_kappa c c^T (x) t
    Q_{k+1} = h Minv P_k / (k+1),  P_{k+1} = -h gradU_k / (k+1),
    PhiQ_{k+1} = h Minv PhiP_k / (k+1),  PhiP_{k+1} = -h (K * PhiQ)_k / (k+1).
Order n = ceil(-ln(tol) / 2 + 1) (Jorba & Zou's rule, recalled).  Step control: the largest
sigma with |X_k| sigma^k <= tol * scale for k = n-1 and n, separately for the state (scale
max(1, |z|)) and for the variational matrix (scale |Phi|), capped at SIGMA_MAX; the series is
evaluated at tau = sigma and the next step starts with h * sigma.  The last step lands on T.

No part of this file comes from src/rfi; heyoka is not used.
"""
from __future__ import annotations

import math
from fractions import Fraction

import numpy as np

SIGMA_MAX = 1.5


def _fp(x: Fraction, p: int) -> int:
    x = Fraction(x)
    return (x.numerator << p) // x.denominator


def _isqrt_fp(x: int, p: int) -> int:
    return math.isqrt(x << p)


def _maxabs(arr) -> int:
    return max(abs(int(v)) for v in arr.flat)


def order_for(tol: float) -> int:
    return int(math.ceil(-math.log(tol) / 2 + 1))


def propagate(m, z0, T, p=192, tol=1e-30, order=None, max_steps=2_000_000, h0=None, time_budget=None):
    """Integrate state and 8 x 8 variational matrix from 0 to T.

    m, z0, T: fractions.Fraction (exact inputs).  p: fractional bits.  tol: truncation tolerance.
    Returns (zT, Phi, info) with zT a list of 8 integers and Phi an 8 x 8 list of integers, all
    scaled by 2^p."""
    import time as _time
    t_start = _time.time()
    n = order or order_for(tol)
    one = 1 << p
    m1, m2, m3 = [Fraction(x) for x in m]
    m12 = m1 + m2
    M = m12 + m3
    al, be = _fp(m2 / m12, p), _fp(m1 / m12, p)
    al2, be2 = (al * al) >> p, (be * be) >> p
    w = [_fp(m1 * m2, p), _fp(m1 * m3, p), _fp(m2 * m3, p)]
    im = [_fp(m12 / (m1 * m2), p), _fp(M / (m3 * m12), p)]
    T_fp = _fp(Fraction(T), p)

    Z = np.zeros((n + 1, 8), dtype=object)
    PQ = np.zeros((n + 1, 4, 8), dtype=object)
    PP = np.zeros((n + 1, 4, 8), dtype=object)
    Kc = np.zeros((n + 1, 4, 4), dtype=object)
    dx = np.zeros((3, n + 1), dtype=object)
    dy = np.zeros((3, n + 1), dtype=object)
    exx = np.zeros((3, n + 1), dtype=object)
    exy = np.zeros((3, n + 1), dtype=object)
    eyy = np.zeros((3, n + 1), dtype=object)
    s = np.zeros((3, n + 1), dtype=object)
    u = np.zeros((3, n + 1), dtype=object)
    v = np.zeros((3, n + 1), dtype=object)
    for arr in (Z, PQ, PP, Kc, dx, dy, exx, exy, eyy, s, u, v):
        arr[...] = 0   # Python ints, not numpy ints
    # recurrence weights (integers): (j + 2k) and (3j + 2k), j = 1..k
    W3 = [None] + [np.array([j + 2 * k for j in range(1, k + 1)], dtype=object) for k in range(1, n + 1)]
    W5 = [None] + [np.array([3 * j + 2 * k for j in range(1, k + 1)], dtype=object) for k in range(1, n + 1)]

    z = np.array([_fp(Fraction(x), p) for x in z0], dtype=object)
    phiq = np.zeros((4, 8), dtype=object); phiq[...] = 0
    phip = np.zeros((4, 8), dtype=object); phip[...] = 0
    for i in range(4):
        phiq[i, i] = one
        phip[i, 4 + i] = one

    t = 0
    h = _fp(Fraction(h0), p) if h0 else T_fp // 2000
    steps = 0
    log2tol = math.log2(tol)
    min_sigma = 10.0
    phimax_bits = 0
    dot = np.dot
    while True:
        him = [(h * im[0]) >> p, (h * im[1]) >> p]
        Z[0] = z; PQ[0] = phiq; PP[0] = phip
        for k in range(n):
            q1x, q1y, q2x, q2y = Z[k, 0], Z[k, 1], Z[k, 2], Z[k, 3]
            dx[0, k] = q1x; dy[0, k] = q1y
            dx[1, k] = q2x + ((al * q1x) >> p); dy[1, k] = q2y + ((al * q1y) >> p)
            dx[2, k] = q2x - ((be * q1x) >> p); dy[2, k] = q2y - ((be * q1y) >> p)
            g = []
            tt = []
            for a in range(3):
                X = dx[a, :k + 1]; Y = dy[a, :k + 1]
                Xr = X[::-1]; Yr = Y[::-1]
                cxx = int(dot(X, Xr)) >> p
                cxy = int(dot(X, Yr)) >> p
                cyy = int(dot(Y, Yr)) >> p
                exx[a, k] = cxx; exy[a, k] = cxy; eyy[a, k] = cyy
                s[a, k] = cxx + cyy
                if k == 0:
                    s0 = cxx + cyy
                    r = _isqrt_fp(s0, p)                       # |d|
                    r3 = (s0 * r) >> p
                    u0 = (w[a] << p) // r3                     # w / r^3
                    u[a, 0] = u0
                    v[a, 0] = (3 * u0 << p) // s0              # 3 w / r^5
                else:
                    s0 = s[a, 0]
                    sk = s[a, 1:k + 1]
                    den = 2 * k * s0
                    u[a, k] = -(int(dot(sk * W3[k], u[a, k - 1::-1] if k > 1 else u[a, 0:1]))) // den
                    v[a, k] = -(int(dot(sk * W5[k], v[a, k - 1::-1] if k > 1 else v[a, 0:1]))) // den
                U = u[a, :k + 1][::-1]
                V = v[a, :k + 1][::-1]
                g.append((int(dot(X, U)) >> p, int(dot(Y, U)) >> p))
                uk = u[a, k]
                tt.append((uk - (int(dot(exx[a, :k + 1], V)) >> p),
                           -(int(dot(exy[a, :k + 1], V)) >> p),
                           uk - (int(dot(eyy[a, :k + 1], V)) >> p)))
            # forces: -grad U
            f1x = -(g[0][0] + ((al * g[1][0]) >> p) - ((be * g[2][0]) >> p))
            f1y = -(g[0][1] + ((al * g[1][1]) >> p) - ((be * g[2][1]) >> p))
            f2x = -(g[1][0] + g[2][0])
            f2y = -(g[1][1] + g[2][1])
            # Hessian blocks
            k11 = [tt[0][i] + ((al2 * tt[1][i]) >> p) + ((be2 * tt[2][i]) >> p) for i in range(3)]
            k12 = [((al * tt[1][i]) >> p) - ((be * tt[2][i]) >> p) for i in range(3)]
            k22 = [tt[1][i] + tt[2][i] for i in range(3)]
            Kk = Kc[k]
            Kk[0, 0] = k11[0]; Kk[0, 1] = k11[1]; Kk[0, 2] = k12[0]; Kk[0, 3] = k12[1]
            Kk[1, 0] = k11[1]; Kk[1, 1] = k11[2]; Kk[1, 2] = k12[1]; Kk[1, 3] = k12[2]
            Kk[2, 0] = k12[0]; Kk[2, 1] = k12[1]; Kk[2, 2] = k22[0]; Kk[2, 3] = k22[1]
            Kk[3, 0] = k12[1]; Kk[3, 1] = k12[2]; Kk[3, 2] = k22[1]; Kk[3, 3] = k22[2]
            k1 = k + 1
            Zk = Z[k]
            Zn = Z[k1]
            Zn[0] = ((him[0] * Zk[4]) >> p) // k1
            Zn[1] = ((him[0] * Zk[5]) >> p) // k1
            Zn[2] = ((him[1] * Zk[6]) >> p) // k1
            Zn[3] = ((him[1] * Zk[7]) >> p) // k1
            Zn[4] = ((h * f1x) >> p) // k1
            Zn[5] = ((h * f1y) >> p) // k1
            Zn[6] = ((h * f2x) >> p) // k1
            Zn[7] = ((h * f2y) >> p) // k1
            PPk = PP[k]
            PQ[k1, 0:2] = ((PPk[0:2] * him[0]) >> p) // k1
            PQ[k1, 2:4] = ((PPk[2:4] * him[1]) >> p) // k1
            A = Kc[:k1].transpose(1, 0, 2).reshape(4, 4 * k1)
            Bm = PQ[k::-1].reshape(4 * k1, 8) if k > 0 else PQ[0:1].reshape(4, 8)
            KP = dot(A, Bm) >> p
            PP[k1] = -(((KP * h) >> p) // k1)
        # ---- step size from the last two coefficients
        sig = SIGMA_MAX
        zs = max(one, _maxabs(Z[0]))
        ps = max(_maxabs(PQ[0]), _maxabs(PP[0]))
        phimax_bits = max(phimax_bits, ps.bit_length() - p)
        for kk in (n - 1, n):
            for coef, scale in ((_maxabs(Z[kk]), zs), (max(_maxabs(PQ[kk]), _maxabs(PP[kk])), ps)):
                if coef > 0:
                    lg = (log2tol + math.log2(scale) - math.log2(coef)) / kk
                    if lg < 0.6:
                        sig = min(sig, 2.0 ** lg)
        min_sigma = min(min_sigma, sig)
        remaining = T_fp - t
        hs = (h * int(sig * (1 << 53))) >> 53
        last = hs >= remaining
        if last:
            sfp = (remaining << p) // h
            hs = remaining
        else:
            sfp = int(sig * (1 << 53)) << (p - 53)
        # Horner evaluation at tau = sigma
        accz = Z[n].copy(); accq = PQ[n].copy(); accp = PP[n].copy()
        for k in range(n - 1, -1, -1):
            accz = ((accz * sfp) >> p) + Z[k]
            accq = ((accq * sfp) >> p) + PQ[k]
            accp = ((accp * sfp) >> p) + PP[k]
        z, phiq, phip = accz, accq, accp
        t += hs
        steps += 1
        if last:
            break
        h = hs
        if steps >= max_steps:
            raise RuntimeError(f"taylor_fp: step limit {max_steps} reached at t = {t / one:.6g}")
        if time_budget is not None and (steps & 63) == 0 and _time.time() - t_start > time_budget:
            raise TimeoutError(f"taylor_fp: time budget {time_budget} s exceeded at t = {t / one:.6g} of {T_fp / one:.6g}")
    Phi = [[int(x) for x in row] for row in phiq] + [[int(x) for x in row] for row in phip]
    info = {"integrator": "rfi_b.taylor_fp (fixed-point Taylor)", "p_bits": p, "tol": tol, "order": n,
            "steps": steps, "min_sigma": min_sigma, "phi_max_log2": phimax_bits,
            "seconds": _time.time() - t_start}
    return [int(x) for x in z], Phi, info
