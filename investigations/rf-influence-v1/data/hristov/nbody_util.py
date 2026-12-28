"""Small planar three-body helpers shared by validate.py and crosscheck.py (G = 1, masses 1).

State order everywhere: x0, y0, x1, y1, x2, y2, vx0, vy0, vx1, vy1, vx2, vy2.
Integrator: heyoka Taylor (double, or MPFR multiprecision via heyoka.real).
"""
from __future__ import annotations

import numpy as np
import heyoka as hy

_X = hy.make_vars(*[f"x{i}" for i in range(3)])
_Y = hy.make_vars(*[f"y{i}" for i in range(3)])
_VX = hy.make_vars(*[f"vx{i}" for i in range(3)])
_VY = hy.make_vars(*[f"vy{i}" for i in range(3)])


def equations():
    """Newton's equations for three unit masses in the plane, G = 1."""
    eqs = []
    for i in range(3):
        eqs.append((_X[i], _VX[i]))
        eqs.append((_Y[i], _VY[i]))
    acc = []
    for i in range(3):
        ax = ay = 0.0
        for j in range(3):
            if j == i:
                continue
            dx, dy = _X[j] - _X[i], _Y[j] - _Y[i]
            r2 = dx * dx + dy * dy
            ax = ax + dx * r2 ** (-1.5)
            ay = ay + dy * r2 ** (-1.5)
        acc.append((ax, ay))
    for i in range(3):
        eqs.append((_VX[i], acc[i][0]))
        eqs.append((_VY[i], acc[i][1]))
    return eqs


def signed_area_expr():
    """Twice the signed area of the triangle; zero exactly at a syzygy (collinear bodies)."""
    return (_X[1] - _X[0]) * (_Y[2] - _Y[0]) - (_X[2] - _X[0]) * (_Y[1] - _Y[0])


def state_from_record(rec):
    q, v = rec["q0"], rec["v0"]
    return np.array([c for b in q for c in b] + [c for b in v for c in b], dtype=float)


def energy(s):
    """Total energy of a 12-vector state (works for float or multiprecision entries)."""
    kin = sum(s[6 + k] * s[6 + k] for k in range(6)) / 2
    pot = 0
    for i in range(3):
        for j in range(i + 1, 3):
            dx, dy = s[2 * i] - s[2 * j], s[2 * i + 1] - s[2 * j + 1]
            pot = pot - 1 / (dx * dx + dy * dy) ** 0.5
    return kin + pot


def energy_real(s, prec):
    kin = sum(s[6 + k] * s[6 + k] for k in range(6)) / hy.real(2, prec)
    pot = hy.real(0, prec)
    for i in range(3):
        for j in range(i + 1, 3):
            dx, dy = s[2 * i] - s[2 * j], s[2 * i + 1] - s[2 * j + 1]
            pot = pot - 1 / np.sqrt(dx * dx + dy * dy)
    return kin + pot


def angular_momentum(s):
    """z-component of the total angular momentum about the origin."""
    return sum(s[2 * i] * s[6 + 2 * i + 1] - s[2 * i + 1] * s[6 + 2 * i] for i in range(3))


def linear_momentum(s):
    return (sum(s[6 + 2 * i] for i in range(3)), sum(s[7 + 2 * i] for i in range(3)))


def min_distance(s):
    d = []
    for i in range(3):
        for j in range(i + 1, 3):
            d.append(float(((s[2 * i] - s[2 * j]) ** 2 + (s[2 * i + 1] - s[2 * j + 1]) ** 2) ** 0.5))
    return min(d)


def integrate_double(state0, T, tol=1e-18):
    """One period in double precision.  Returns (final state, number of steps)."""
    ta = hy.taylor_adaptive(equations(), list(map(float, state0)), tol=tol)
    res = ta.propagate_until(float(T))
    return ta.state.copy(), int(res[3]), str(res[0])


def integrate_real(state_strs, T_str, prec, tol_digits, max_steps=0):
    """One period with MPFR reals of `prec` bits from exact decimal strings.

    Returns (state0, final state) as numpy object arrays of heyoka.real, steps, Taylor order,
    outcome string ("taylor_outcome.time_limit" means the end time was reached).
    max_steps = 0 means no limit.
    """
    r = lambda s: hy.real(s, prec)
    st0 = np.array([r(s) for s in state_strs])
    ta = hy.taylor_adaptive(
        equations(), st0.copy(), tol=r(f"1e-{tol_digits}"), fp_type=hy.real, prec=prec
    )
    res = ta.propagate_until(r(T_str), max_steps=max_steps)
    return st0, ta.state.copy(), int(res[3]), int(ta.order), str(res[0])


def middle_body(s):
    """Index of the body lying between the other two (assumes near-collinear configuration)."""
    best, arg = None, None
    for k in range(3):
        i, j = [m for m in range(3) if m != k]
        dot = (s[2 * i] - s[2 * k]) * (s[2 * j] - s[2 * k]) + (s[2 * i + 1] - s[2 * k + 1]) * (
            s[2 * j + 1] - s[2 * k + 1]
        )
        if best is None or dot < best:
            best, arg = dot, k
    return arg


def syzygy_sequence(state0, T, tol=1e-18, edge=1e-7):
    """Middle-body indices (0,1,2) at every collinear configuration strictly inside (0, T).

    Events closer than edge*T to t=0 or t=T are dropped (the caller adds start/end syzygies).
    Double precision: only trustworthy for orbits that double precision can follow.
    """
    hits = []

    def cb(ta, t, d_sgn):
        ta.update_d_output(t)
        hits.append((t, middle_body(ta.d_output)))

    ev = hy.nt_event(signed_area_expr(), cb)
    ta = hy.taylor_adaptive(equations(), list(map(float, state0)), tol=tol, nt_events=[ev])
    ta.propagate_until(float(T))
    hits.sort()
    return [k for (t, k) in hits if edge * T < t < T * (1 - edge)], ta.state.copy()


def monodromy_double(state0, T, tol=1e-18):
    """12x12 monodromy matrix d state(T) / d state(0) from first-order variational equations."""
    vsys = hy.var_ode_sys(equations(), hy.var_args.vars, order=1)
    ta = hy.taylor_adaptive(vsys, list(map(float, state0)), tol=tol, compact_mode=True)
    ta.propagate_until(float(T))
    return ta.state[12:].reshape(12, 12).copy(), ta.state[:12].copy()


def syzygy_sequence_real(state_strs, T_str, prec=168, tol_digits=40, t_end_fraction=None, edge=1e-7):
    """Multiprecision version of syzygy_sequence (for orbits double precision cannot follow).

    Returns (middle-body indices inside (0, t_end), final state, initial state);
    t_end = T, or t_end_fraction * T when given.
    """
    r = lambda s: hy.real(s, prec)
    hits = []

    def cb(ta, t, d_sgn):
        ta.update_d_output(t)
        hits.append((float(t), middle_body(ta.d_output)))

    ev = hy.nt_event(signed_area_expr(), cb, fp_type=hy.real)
    st0 = np.array([r(s) for s in state_strs])
    ta = hy.taylor_adaptive(
        equations(), st0.copy(), tol=r(f"1e-{tol_digits}"), fp_type=hy.real, prec=prec, nt_events=[ev]
    )
    T = r(T_str)
    t_end = T if t_end_fraction is None else T * r(str(t_end_fraction))
    ta.propagate_until(t_end)
    hits.sort()
    te = float(t_end)
    return [k for (t, k) in hits if edge * te < t < te * (1 - edge)], ta.state.copy(), st0


def monodromy_real(state_strs, T_str, prec=168, tol_digits=40):
    """Monodromy matrix in multiprecision; returns (12x12 nested list of decimal strings, closure)."""
    r = lambda s: hy.real(s, prec)
    st0 = np.array([r(s) for s in state_strs])
    vsys = hy.var_ode_sys(equations(), hy.var_args.vars, order=1)
    ta = hy.taylor_adaptive(
        vsys, st0.copy(), tol=r(f"1e-{tol_digits}"), fp_type=hy.real, prec=prec, compact_mode=True
    )
    ta.propagate_until(r(T_str))
    s = ta.state
    closure = float(max(abs(v) for v in s[:12] - st0))
    return [[str(s[12 + 12 * i + j]) for j in range(12)] for i in range(12)], closure
