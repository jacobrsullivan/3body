"""Newtonian three-body dynamics with G = 1, in 2 or 3 dimensions.

State layout (length 6*dim): positions body by body, then velocities body by body.
Masses are runtime parameters, so one compiled integrator serves every mass set.
Integrator: heyoka adaptive Taylor method. Optional multiprecision via prec (bits).
"""
from __future__ import annotations

import functools

import heyoka as hy
import numpy as np

NB = 3


def _vars(dim):
    n = NB * dim
    return hy.make_vars(*[f"q{i}" for i in range(n)]), hy.make_vars(*[f"v{i}" for i in range(n)])


def system(dim: int):
    """heyoka ODE system for three bodies in `dim` dimensions; masses are hy.par[0..2]."""
    q, v = _vars(dim)
    n = NB * dim
    sys = [(q[i], v[i]) for i in range(n)]
    for i in range(NB):
        acc = [hy.expression(0.0)] * dim
        for j in range(NB):
            if j == i:
                continue
            d = [q[dim * j + c] - q[dim * i + c] for c in range(dim)]
            r2 = d[0] * d[0]
            for c in range(1, dim):
                r2 = r2 + d[c] * d[c]
            r3 = r2 ** -1.5
            acc = [acc[c] + hy.par[j] * d[c] * r3 for c in range(dim)]
        sys += [(v[dim * i + c], acc[c]) for c in range(dim)]
    return sys


@functools.lru_cache(maxsize=None)
def integrator(dim: int, order: int = 0, prec: int = 0, tol: float = 1e-18):
    """Cached integrator. order = 0: flow only; order >= 1: with variational equations
    of that order with respect to the initial state. prec = 0: double; else bits (hy.real)."""
    sys = system(dim)
    if order > 0:
        sys = hy.var_ode_sys(sys, hy.var_args.vars, order=order)
    n = 2 * NB * dim
    if prec:
        z, one = hy.real(0, prec), hy.real(1, prec)
        return hy.taylor_adaptive(sys, [z] * n, pars=[one] * NB, fp_type=hy.real, prec=prec,
                                  tol=hy.real(2, prec) ** (-prec), compact_mode=True)
    return hy.taylor_adaptive(sys, [0.0] * n, pars=[1.0] * NB, tol=tol, compact_mode=True)


def flatten(q0, v0):
    return np.concatenate([np.asarray(q0, dtype=float).ravel(), np.asarray(v0, dtype=float).ravel()])


def propagate(state0, masses, t, dim: int, grid=None, tol: float = 1e-18):
    """State at time t (or on an increasing time grid starting at 0). Double precision."""
    ta = integrator(dim, 0, 0, tol)
    ta.time = 0.0
    ta.pars[:] = masses
    ta.state[:] = state0
    if grid is not None:
        return np.asarray(ta.propagate_grid(np.asarray(grid, dtype=float))[-1])
    ta.propagate_until(float(t))
    return ta.state.copy()


def flow_and_jacobian(state0, masses, t, dim: int, tol: float = 1e-18):
    """(state at t, d state(t) / d state(0)) in double precision."""
    n = 2 * NB * dim
    ta = integrator(dim, 1, 0, tol)
    ta.time = 0.0
    ta.pars[:] = masses
    ta.state[:n] = state0
    ta.state[n:] = np.eye(n).ravel()
    ta.propagate_until(float(t))
    return ta.state[:n].copy(), ta.state[n:].reshape(n, n).copy()


def flow_and_jacobian_mp(state0_str, masses_str, t_str, dim: int, prec: int = 113):
    """Multiprecision version. Inputs are decimal strings (or numbers); returns hy.real arrays
    converted to Python objects: (state list, jacobian n x n nested list)."""
    n = 2 * NB * dim
    R = lambda x: hy.real(str(x), prec)  # noqa: E731
    ta = integrator(dim, 1, prec)
    ta.time = R(0)
    ta.pars[:] = [R(m) for m in masses_str]
    ta.state[:] = [R(x) for x in state0_str] + [R(1) if i // n == i % n else R(0) for i in range(n * n)]
    ta.propagate_until(R(t_str))
    st = list(ta.state)
    return st[:n], [st[n + i * n: n + (i + 1) * n] for i in range(n)]


def rotation_matrix(theta: float, dim: int):
    """Rotation by theta about the z axis acting on a full state (positions and velocities)."""
    c, s = np.cos(theta), np.sin(theta)
    blk = np.eye(dim)
    blk[0, 0], blk[0, 1], blk[1, 0], blk[1, 1] = c, -s, s, c
    return np.kron(np.eye(2 * NB), blk)


def energy(state, masses, dim: int):
    m = np.asarray(masses, dtype=float)
    q = np.asarray(state[:NB * dim], dtype=float).reshape(NB, dim)
    v = np.asarray(state[NB * dim:], dtype=float).reshape(NB, dim)
    kin = 0.5 * np.sum(m[:, None] * v * v)
    pot = -sum(m[i] * m[j] / np.linalg.norm(q[i] - q[j]) for i, j in ((0, 1), (0, 2), (1, 2)))
    return float(kin + pot)


def angular_momentum(state, masses, dim: int):
    m = np.asarray(masses, dtype=float)
    q = np.asarray(state[:NB * dim], dtype=float).reshape(NB, dim)
    v = np.asarray(state[NB * dim:], dtype=float).reshape(NB, dim)
    if dim == 2:
        return np.array([0.0, 0.0, float(np.sum(m * (q[:, 0] * v[:, 1] - q[:, 1] * v[:, 0])))])
    return np.sum(m[:, None] * np.cross(q, v), axis=0)


def closure_error(state0, masses, period, dim: int, relative_rotation: float = 0.0):
    """Max abs difference between the state after one period (rotated back by the relative
    rotation, if any) and the initial state."""
    sT = propagate(state0, masses, period, dim)
    if relative_rotation:
        sT = rotation_matrix(-relative_rotation, dim) @ sT
    return float(np.max(np.abs(sT - np.asarray(state0, dtype=float))))
