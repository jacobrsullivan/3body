"""Round 4 design, scout "families": shooting from symmetric starting states.
DEVELOPMENT PHASE, BLIND (see f_lib.py). Only the orbit is built here.

A symmetric starting state (bodies on the x axis, velocities along y; f_lib.start_state) is
integrated; every later instant at which the three bodies are on one line (a syzygy) is located;
at each the "defect" is the largest velocity component along the line, in units of the speed
scale. A relative periodic orbit that is symmetric in the sense of f_lib has defect 0 at the
syzygy that ends its half period. The syzygy with the smallest defect gives the guess
(T = 2 t, theta = 2 x angle of the line) for f_lib.solve_sym.
"""
from __future__ import annotations

import math

import numpy as np

import f_lib as F
from f_lib import dyn


def from_relative(masses, x1, w1, w2):
    """(x1, v1, v2) of the centre-of-mass frame from the velocities w1, w2 (along y) of bodies 1
    and 2 relative to body 3."""
    m1, m2, m3 = masses
    v3 = -(m1 * w1 + m2 * w2) / (m1 + m2 + m3)
    return np.array([x1, w1 + v3, w2 + v3])


def path(state, masses, tmax, dt, step_cap=400000):
    """States on a time grid (n, 12), or None when the integration is given up."""
    import heyoka as hy
    ta = dyn.integrator(2, 0, 0, 1e-18)
    ta.time = 0.0
    ta.pars[:] = masses
    ta.state[:] = state
    grid = np.arange(0.0, tmax + 0.5 * dt, dt)
    res = ta.propagate_grid(grid, max_steps=step_cap)
    oc, arr = res[0], np.asarray(res[-1])
    if oc != hy.taylor_outcome.time_limit or len(arr) != len(grid) or not np.all(np.isfinite(arr)):
        return None, None
    return grid, arr


def syzygies(grid, arr, masses, t_min=0.0):
    """[(t, defect, angle, configuration)] of the syzygies after t_min, located by linear
    interpolation of the signed area of the triangle between grid points. `configuration` is the
    index (0, 1, 2) of the body in the middle."""
    m = np.asarray(masses, dtype=float)
    q = arr[:, :6].reshape(-1, 3, 2)
    v = arr[:, 6:].reshape(-1, 3, 2)
    a, b = q[:, 1] - q[:, 2], q[:, 0] - q[:, 2]
    s = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]
    kin = 0.5 * float(np.sum(m[:, None] * v[0] ** 2))
    pot = -sum(m[i] * m[j] / np.linalg.norm(q[0, i] - q[0, j]) for i, j in ((0, 1), (0, 2), (1, 2)))
    vscale = math.sqrt(2.0 * abs(kin + pot) / m.sum())
    out = []
    idx = np.nonzero(s[:-1] * s[1:] < 0.0)[0]
    for i in idx:
        f = s[i] / (s[i] - s[i + 1])
        t = grid[i] + f * (grid[i + 1] - grid[i])
        if t <= t_min:
            continue
        qq = q[i] + f * (q[i + 1] - q[i])
        vv = v[i] + f * (v[i + 1] - v[i])
        d = [(np.linalg.norm(qq[i_] - qq[j_]), i_, j_) for i_, j_ in ((0, 1), (0, 2), (1, 2))]
        _, i_, j_ = max(d)
        u = (qq[i_] - qq[j_]) / np.linalg.norm(qq[i_] - qq[j_])
        k_ = 3 - i_ - j_
        defect = float(np.max(np.abs(vv @ u))) / vscale
        ang = math.atan2(u[1], u[0])
        out.append((float(t), defect, ang, k_))
    return out


def shoot(masses, y3, tmax, dt=0.02, t_min=0.5, max_defect=0.15, n_best=2, want_middle=None):
    """Newton from the syzygies of smallest defect. Returns (list of converged solve results, info)."""
    state = F.start_state(np.array([y3[0], y3[1], y3[2], 1.0]), masses)
    grid, arr = path(state, masses, tmax, dt)
    info = {"integrated": grid is not None, "n_syzygies": 0, "best_defect": None}
    if grid is None:
        return [], info
    sz = [z for z in syzygies(grid, arr, masses, t_min) if want_middle is None or z[3] == want_middle]
    info["n_syzygies"] = len(sz)
    if not sz:
        return [], info
    sz.sort(key=lambda z: z[1])
    info["best_defect"] = sz[0][1]
    sols = []
    for (t, defect, ang, _k) in sz[:n_best]:
        if defect > max_defect:
            break
        y0 = np.array([y3[0], y3[1], y3[2], 2.0 * t, 2.0 * ang])
        r = F.solve_sym(y0, masses, [F.pin(4, 2.0 * ang)], max_iter=25)
        r["guess_defect"], r["guess_T"] = defect, 2.0 * t
        if r["converged"]:
            sols.append(r)
    return sols, info
