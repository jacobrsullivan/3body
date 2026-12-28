"""Jacobi coordinates for three bodies in the plane, G = 1.

    Q1 = q2 - q1,                    Q2 = q3 - (m1 q1 + m2 q2) / (m1 + m2)
    P1 = mu1 dQ1/dt,                 P2 = mu2 dQ2/dt
    mu1 = m1 m2 / (m1 + m2),         mu2 = m3 (m1 + m2) / (m1 + m2 + m3)

    H = |P1|^2 / (2 mu1) + |P2|^2 / (2 mu2) - m1 m2 / |d12| - m1 m3 / |d13| - m2 m3 / |d23|
    d12 = Q1,   d13 = Q2 + al Q1,   d23 = Q2 - be Q1,   al = m2 / (m1 + m2),   be = m1 / (m1 + m2)

The state is z = (Q1x, Q1y, Q2x, Q2y, P1x, P1y, P2x, P2y); it is canonical, with the symplectic
form w(x, y) = x_Q . y_P - x_P . y_Q, i.e. w(x, y) = x^T J y with J = [[0, I], [-I, 0]].
The centre of mass and the total momentum are removed exactly by this choice (they do not
appear), so the four multipliers they force never enter the 8 x 8 monodromy matrix.

All functions are written with +, -, *, / only (plus a square root passed in), so they work for
Python floats, fractions.Fraction (where no root is needed) and mpmath.mpf alike.
"""
from __future__ import annotations

import math
from fractions import Fraction


def constants(m):
    m1, m2, m3 = m
    m12 = m1 + m2
    M = m12 + m3
    return {
        "m": (m1, m2, m3), "M": M,
        "mu1": m1 * m2 / m12, "mu2": m3 * m12 / M,
        "al": m2 / m12, "be": m1 / m12,
        "w": (m1 * m2, m1 * m3, m2 * m3),
    }


def to_jacobi(m, q, v):
    """Cartesian positions q[i] = (x, y) and velocities v[i] -> z (8 numbers).  Any frame: the
    centre-of-mass position and velocity drop out."""
    c = constants(m)
    m1, m2, m3 = m
    m12 = m1 + m2
    z = []
    for k in (0, 1):
        z.append(q[1][k] - q[0][k])
    for k in (0, 1):
        z.append(q[2][k] - (m1 * q[0][k] + m2 * q[1][k]) / m12)
    for k in (0, 1):
        z.append(c["mu1"] * (v[1][k] - v[0][k]))
    for k in (0, 1):
        z.append(c["mu2"] * (v[2][k] - (m1 * v[0][k] + m2 * v[1][k]) / m12))
    return z


def from_jacobi(m, z):
    """z -> (q, v) in the centre-of-mass frame."""
    c = constants(m)
    m1, m2, m3 = m
    M = c["M"]
    m12 = m1 + m2
    out = []
    for off, sc in ((0, (1, 1)), (4, (1 / c["mu1"], 1 / c["mu2"]))):
        a = [z[off + 0] * sc[0], z[off + 1] * sc[0]]
        b = [z[off + 2] * sc[1], z[off + 3] * sc[1]]
        r1 = [-(m2 / m12) * a[k] - (m3 / M) * b[k] for k in (0, 1)]
        r2 = [(m1 / m12) * a[k] - (m3 / M) * b[k] for k in (0, 1)]
        r3 = [(m12 / M) * b[k] for k in (0, 1)]
        out.append([r1, r2, r3])
    return out[0], out[1]


def pair_vectors(c, z):
    al, be = c["al"], c["be"]
    return ((z[0], z[1]), (z[2] + al * z[0], z[3] + al * z[1]), (z[2] - be * z[0], z[3] - be * z[1]))


def grad_U(c, z, sqrt=math.sqrt):
    """Gradient of the potential U = - sum w_k / |d_k| with respect to (Q1, Q2): 4 numbers."""
    al, be = c["al"], c["be"]
    d = pair_vectors(c, z)
    g = []
    for k in range(3):
        r2 = d[k][0] * d[k][0] + d[k][1] * d[k][1]
        f = c["w"][k] / (r2 * sqrt(r2))
        g.append((f * d[k][0], f * d[k][1]))
    return [g[0][0] + al * g[1][0] - be * g[2][0], g[0][1] + al * g[1][1] - be * g[2][1],
            g[1][0] + g[2][0], g[1][1] + g[2][1]]


def energy(c, z, sqrt=math.sqrt):
    d = pair_vectors(c, z)
    U = 0
    for k in range(3):
        U = U - c["w"][k] / sqrt(d[k][0] * d[k][0] + d[k][1] * d[k][1])
    return (z[4] * z[4] + z[5] * z[5]) / (2 * c["mu1"]) + (z[6] * z[6] + z[7] * z[7]) / (2 * c["mu2"]) + U


def angular_momentum(z):
    return z[0] * z[5] - z[1] * z[4] + z[2] * z[7] - z[3] * z[6]


def X_H(c, z, sqrt=math.sqrt):
    """Hamiltonian vector field (time-shift direction)."""
    g = grad_U(c, z, sqrt)
    return [z[4] / c["mu1"], z[5] / c["mu1"], z[6] / c["mu2"], z[7] / c["mu2"], -g[0], -g[1], -g[2], -g[3]]


def X_L(z):
    """Generator of rotations (Hamiltonian vector field of the angular momentum)."""
    return [-z[1], z[0], -z[3], z[2], -z[5], z[4], -z[7], z[6]]


def rotate(z, cs, sn):
    """Rotate every 2-vector of z counter-clockwise by the angle with cosine cs and sine sn."""
    out = []
    for k in range(0, 8, 2):
        out.append(cs * z[k] - sn * z[k + 1])
        out.append(sn * z[k] + cs * z[k + 1])
    return out


def exact_state(rec):
    """Exact rational data of a catalogue record: masses, Jacobi state, period, rotation angle.

    Floats are converted exactly (every double is a rational number).  Records of the Sofia
    catalogues carry 150 to 180 digit decimal strings in the "Euler half-twist" parametrisation
        r1 = (-1, 0), r2 = (1, 0), r3 = (0, 0), v1 = v2 = (vx, vy), v3 = -2 (vx, vy), m = (1, 1, 1)
    (data/hristov/PROVENANCE.md); for these the strings are used and checked against the floats.
    """
    ics = rec.get("ic_strings") or {}
    if ics.get("parametrisation") == "euler_half_twist":
        vx, vy, T = Fraction(ics["vx"]), Fraction(ics["vy"]), Fraction(ics["T"])
        m = [Fraction(1)] * 3
        q = [[Fraction(-1), Fraction(0)], [Fraction(1), Fraction(0)], [Fraction(0), Fraction(0)]]
        v = [[vx, vy], [vx, vy], [-2 * vx, -2 * vy]]
        chk = max(abs(float(q[i][k]) - rec["q0"][i][k]) for i in range(3) for k in range(2))
        chk = max(chk, max(abs(float(v[i][k]) - rec["v0"][i][k]) for i in range(3) for k in range(2)))
        chk = max(chk, abs(float(T) - float(rec["period"])) / float(T), max(abs(mm - 1.0) for mm in rec["masses"]))
        if chk > 1e-14:
            raise ValueError(f"{rec['id']}: decimal strings and floats disagree by {chk:.2e}")
        theta = Fraction(0)
        src = "ic_strings (euler_half_twist)"
    else:
        m = [Fraction(float(x)) for x in rec["masses"]]
        q = [[Fraction(float(x)) for x in row] for row in rec["q0"]]
        v = [[Fraction(float(x)) for x in row] for row in rec["v0"]]
        T = Fraction(float(rec["period"]))
        theta = Fraction(float(rec.get("relative_rotation") or 0.0))
        src = "floats"
    if rec.get("dim", 2) != 2:
        raise ValueError("labeller B handles planar orbits only")
    return {"m": m, "z": to_jacobi(m, q, v), "T": T, "theta": theta, "state_source": src}
