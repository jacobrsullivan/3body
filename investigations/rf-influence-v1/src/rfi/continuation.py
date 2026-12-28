"""Newton refinement and continuation in the masses for planar periodic orbits (G = 1).

Scope: the planar three-body problem, orbits periodic in the inertial frame or periodic up to
a rotation by a fixed angle theta about the centre of mass (z(T) = R(+theta) z(0), the
convention of data/liliao_large). Three dimensions are NOT implemented.

How the singular Newton system is made regular
----------------------------------------------
The closure equation R(-theta) phi_T(z) - z = 0 has a kernel along every symmetry direction
(time shift, rotation, translations; boosts, scaling and the energy / angular-momentum family
directions enter through T and theta). Three formulations are provided; each says which gauge
it uses.

``CollinearProblem``   the Shanghai parametrisation (data/liliao_large/PROVENANCE.md): bodies
    start on the x axis with velocities along y, r_2 - r_3 = (1, 0). Unknowns (x1, v1, v2, T),
    theta fixed. The start lies on the fixed set of the reversing symmetry "mirror in the x
    axis and reverse time", which fixes the PHASE and the ORIENTATION; r_2 - r_3 = 1 fixes the
    SCALE; the loader convention "centre of mass at rest at the origin" fixes translations and
    boosts; fixing theta picks one member of the angular-momentum family. Equations, mode
    "half": after T/2, in the frame turned by theta/2, all bodies are again on the x axis with
    velocities along y (6 equations, 4 independent, solved in the least-squares sense).
    Mode "full": the 12 closure equations at T (least squares; 4 unknowns).
``EightSymmetricProblem``   figure-eight type orbits with m1 = m2: start at the collinear
    configuration q1 = (a, 0) = -q2, q3 = 0, v1 = v2 = (c, d), v3 = -(m1 + m2)/m3 (c, d).
    Unknowns (a, c, d), period T held fixed (SCALE), theta = 0 and L = 0 by construction. The
    start is on the fixed set of the reversing symmetry "point reflection, exchange of bodies 1
    and 2, time reversal" (PHASE; ORIENTATION by q1 on the x axis). Equations at T/2:
    q3 = 0 and v1 = v2 (4 equations, 3 independent, least squares). Symmetry-breaking
    directions are excluded by the parametrisation, so the system stays regular at a
    symmetry-breaking (pitchfork) point.
``FullStateProblem``   no symmetry assumed. Unknowns (z in R^12, T, theta). Equations: 12
    closure equations, bordered by 4 rows fixing the centre of mass and total momentum, one
    PHASE row f(z_ref).(z - z_ref) = 0, one ORIENTATION row (J z_ref).(z - z_ref) = 0, and two
    user-chosen constraints from {T = value, theta = value, L = value} that fix the scale and
    select the member of the angular-momentum family. 20 equations, 14 unknowns, consistent at
    a solution (the first integrals make the closure rows dependent); solved by least squares.

All linear solves are least-squares solves (numpy.linalg.lstsq in double precision;
mpmath.qr_solve in multiprecision). Flow and derivatives come from heyoka variational equations:
rfi.dynamics.flow_and_jacobian(_mp) when only state derivatives are needed, and an integrator
built here from rfi.dynamics.system with derivatives with respect to the masses as well
(hy.var_args.vars | hy.var_args.params) when the tangent in the masses is needed.

Continuation
------------
``MassPath`` is a straight line in mass space, masses(lam) = m0 + lam * dm.
``continue_path`` follows a branch in lam by pseudo-arclength (default) or natural-parameter
continuation with step control, fold detection, a branch-point indicator, family monitors
(predictor-corrector distance, tangent angle, topological fingerprint) and, for every accepted
orbit, the stability coefficients (a, b), the indices and the margin from
rfi.labels.analyse_double. ``locate_root`` finds the zero of a scalar function (the margin, the
lam-component of the tangent, ...) between two consecutive points of a branch.

Two facts about the collinear (Shanghai) families that users of this module need
----------------------------------------------------------------------------------
* Every such orbit has TWO collinear instants per period (t = 0 and t = T/2), so it has two
  starting states in the parametrisation (same orbit, other phase and scale).
  ``half_period_test`` constructs the second one. A branch followed by pseudo-arclength
  continuation can pass from one representation to the other at a point where the two coincide;
  there the orbit is two traversals of an orbit of period T/2 (a period-doubling point of that
  shorter orbit), the larger stability index equals 2 and the Jacobian has a two-dimensional
  kernel (sv_gap -> 0).
* theta is held fixed, so a fold of the branch in the masses is a fold of the fixed-theta
  slice of the angular-momentum family. It is NOT in general a point where a stability index
  reaches 2 (measured: indices 1.99979 and 1.99884 at two such folds of roadmap_case2).
  For families with L = 0 imposed (the figure-eight problems here) fold and index = 2 coincide.

Wording: "stable" below always means linearly stable for perturbations in the plane.
"""
from __future__ import annotations

import functools
import math

import heyoka as hy
import mpmath as mp
import numpy as np

from . import dynamics as dyn
from . import labels

DIM = 2
N = 12          # phase-space dimension
NM = 3          # number of masses
_PAIRS = ((0, 1), (1, 2), (2, 0))


# ------------------------------------------------------------------------------------------
# arithmetic backends
# ------------------------------------------------------------------------------------------
class Arith:
    """prec = 0: floats and numpy float arrays. prec > 0: mpmath.mpf in numpy object arrays.
    Multiprecision code must run inside ``with mp.workprec(prec + 16)`` (the solvers do this)."""

    def __init__(self, prec: int = 0):
        self.prec = int(prec)
        self.mp = self.prec > 0
        self.dtype = object if self.mp else float

    def c(self, x):
        if not self.mp:
            return float(x)
        if isinstance(x, mp.mpf):
            return x
        if isinstance(x, hy.real):
            return mp.mpf(str(x))
        if isinstance(x, (float, int, np.floating, np.integer)):
            return mp.mpf(float(x))
        return mp.mpf(x)

    def vec(self, xs):
        return np.array([self.c(x) for x in np.asarray(xs, dtype=object).ravel()], dtype=self.dtype)

    def zeros(self, *shape):
        a = np.empty(shape, dtype=self.dtype)
        a[...] = self.c(0)
        return a

    def eye(self, n):
        a = self.zeros(n, n)
        for i in range(n):
            a[i, i] = self.c(1)
        return a

    def cos(self, x):
        return mp.cos(x) if self.mp else math.cos(x)

    def sin(self, x):
        return mp.sin(x) if self.mp else math.sin(x)

    def lstsq(self, A, b):
        if not self.mp:
            return np.linalg.lstsq(A, b, rcond=None)[0]
        x, _ = mp.qr_solve(mp.matrix(A.tolist()), mp.matrix([[v] for v in b]))
        return np.array([x[i] for i in range(len(x))], dtype=object)

    @staticmethod
    def fl(a):
        """float copy of a scalar or array."""
        if isinstance(a, np.ndarray):
            return np.array([float(v) for v in a.ravel()], dtype=float).reshape(a.shape)
        return float(a)

    def maxabs(self, a) -> float:
        return float(max(abs(v) for v in np.asarray(a, dtype=object).ravel()))

    def digits(self) -> int:
        return int(self.prec * 0.30103) + 8 if self.mp else 17

    def s(self, x) -> str:
        """decimal string that round-trips at this precision."""
        return mp.nstr(mp.mpf(x), self.digits(), strip_zeros=False) if self.mp else repr(float(x))


# ------------------------------------------------------------------------------------------
# flow with derivatives
# ------------------------------------------------------------------------------------------
class IntegrationError(RuntimeError):
    pass


@functools.lru_cache(maxsize=None)
def _var_integrator(prec: int = 0, tol: float = 1e-18):
    """Planar three-body integrator with first-order variational equations with respect to the
    12 initial-state components AND the 3 masses. Variational state: 12 x 15, row-major."""
    vsys = hy.var_ode_sys(dyn.system(DIM), hy.var_args.vars | hy.var_args.params, order=1)
    if prec:
        z, one = hy.real(0, prec), hy.real(1, prec)
        return hy.taylor_adaptive(vsys, [z] * N, pars=[one] * NM, fp_type=hy.real, prec=prec,
                                  tol=hy.real(2, prec) ** (-prec), compact_mode=True)
    return hy.taylor_adaptive(vsys, [0.0] * N, pars=[1.0] * NM, tol=tol, compact_mode=True)


_EYE_EXT = np.hstack([np.eye(N), np.zeros((N, NM))])
MAX_STEPS = 400000


def flow(z0, masses, t, prec: int = 0, mass_deriv: bool = False, tol: float = 1e-18):
    """(z(t), dz(t)/dz(0) [12 x 12], dz(t)/dmasses [12 x 3] or None).
    Double precision returns float arrays; prec > 0 returns object arrays of mpmath.mpf (call
    inside mp.workprec). Raises IntegrationError when the integrator does not reach t."""
    ar = Arith(prec)
    if not prec:
        z0 = np.asarray(z0, dtype=float)
        masses = np.asarray(masses, dtype=float)
        if not mass_deriv:
            zT, Phi = dyn.flow_and_jacobian(z0, masses, float(t), DIM, tol)
            if not np.all(np.isfinite(Phi)):
                raise IntegrationError("non-finite flow")
            return zT, Phi, None
        ta = _var_integrator(0, tol)
        ta.time = 0.0
        ta.pars[:] = masses
        ta.state[:N] = z0
        ta.state[N:] = _EYE_EXT.ravel()
        oc = ta.propagate_until(float(t), max_steps=MAX_STEPS)[0]
        st = ta.state.copy()
        if oc != hy.taylor_outcome.time_limit or not np.all(np.isfinite(st)):
            raise IntegrationError(f"integrator outcome {oc}")
        V = st[N:].reshape(N, N + NM)
        return st[:N], V[:, :N].copy(), V[:, N:].copy()
    zs = [ar.s(x) for x in z0]
    ms = [ar.s(x) for x in masses]
    ts = ar.s(t)
    if not mass_deriv:
        sT, J = dyn.flow_and_jacobian_mp(zs, ms, ts, DIM, prec)
        return (ar.vec(sT), np.array([[ar.c(x) for x in row] for row in J], dtype=object), None)
    R = lambda x: hy.real(x, prec)  # noqa: E731
    ta = _var_integrator(prec)
    ta.time = R("0")
    ta.pars[:] = [R(m) for m in ms]
    ext = [R("1") if (i // (N + NM)) == (i % (N + NM)) else R("0") for i in range(N * (N + NM))]
    ta.state[:] = [R(x) for x in zs] + ext
    oc = ta.propagate_until(R(ts), max_steps=MAX_STEPS)[0]
    if oc != hy.taylor_outcome.time_limit:
        raise IntegrationError(f"integrator outcome {oc}")
    st = [ar.c(x) for x in ta.state]
    V = np.array(st[N:], dtype=object).reshape(N, N + NM)
    return np.array(st[:N], dtype=object), V[:, :N].copy(), V[:, N:].copy()


def vfield(z, masses):
    """Vector field f(z); works for floats and for mpmath numbers."""
    out = np.empty(N, dtype=z.dtype)
    out[:6] = z[6:]
    for i in range(3):
        ax = ay = z[0] * 0
        for j in range(3):
            if j == i:
                continue
            dx, dy = z[2 * j] - z[2 * i], z[2 * j + 1] - z[2 * i + 1]
            r2 = dx * dx + dy * dy
            r3 = r2 * (mp.sqrt(r2) if isinstance(r2, mp.mpf) else math.sqrt(r2))
            ax, ay = ax + masses[j] * dx / r3, ay + masses[j] * dy / r3
        out[6 + 2 * i], out[7 + 2 * i] = ax, ay
    return out


def rot(theta, ar: Arith):
    """12 x 12 rotation of all positions and velocities, counter-clockwise by theta."""
    c, s = ar.cos(theta), ar.sin(theta)
    Rm = ar.zeros(N, N)
    for k in range(6):
        Rm[2 * k, 2 * k], Rm[2 * k, 2 * k + 1] = c, -s
        Rm[2 * k + 1, 2 * k], Rm[2 * k + 1, 2 * k + 1] = s, c
    return Rm


def _jgen(z):
    """Generator of rotations applied to a state: (x, y) -> (-y, x) for every body, q and v."""
    out = np.empty_like(z)
    out[0::2] = -z[1::2]
    out[1::2] = z[0::2]
    return out


# ------------------------------------------------------------------------------------------
# problems
# ------------------------------------------------------------------------------------------
class CollinearProblem:
    """Shanghai collinear parametrisation; unknowns y = (x1, v1, v2, T); theta fixed.
    Source frame: r1 = (x1, 0), r2 = (1, 0), r3 = (0, 0), velocities (0, v1), (0, v2),
    (0, -(m1 v1 + m2 v2)/m3); the state is returned in the centre-of-mass frame, as the loader
    does. mode "half" or "full" (see the module docstring)."""

    names = ("x1", "v1", "v2", "T")
    n = 4
    _HALF_ROWS = [1, 3, 5, 6, 8, 10]      # y1, y2, y3, vx1, vx2, vx3

    def __init__(self, theta, mode: str = "half"):
        if mode not in ("half", "full"):
            raise ValueError("mode must be 'half' or 'full'")
        self.theta_value = theta
        self.mode = mode

    # -- parametrisation ---------------------------------------------------------------
    def state_and_derivs(self, y, masses, ar: Arith):
        x1, v1, v2 = y[0], y[1], y[2]
        m1, m2, m3 = masses
        M = m1 + m2 + m3
        X = (m1 * x1 + m2) / M
        v3 = -(m1 * v1 + m2 * v2) / m3
        z = ar.zeros(N)
        z[0], z[2], z[4] = x1 - X, 1 - X, -X
        z[7], z[9], z[11] = v1, v2, v3
        du = ar.zeros(N, 3)
        for k in (0, 2, 4):
            du[k, 0] = -m1 / M
        du[0, 0] = du[0, 0] + 1
        du[7, 1], du[9, 2] = ar.c(1), ar.c(1)
        du[11, 1], du[11, 2] = -m1 / m3, -m2 / m3
        dm = ar.zeros(N, NM)
        dX = ((x1 - X) / M, (1 - X) / M, -X / M)
        for k in (0, 2, 4):
            for j in range(3):
                dm[k, j] = -dX[j]
        dm[11, 0], dm[11, 1], dm[11, 2] = -v1 / m3, -v2 / m3, (m1 * v1 + m2 * v2) / (m3 * m3)
        return z, du, dm

    def state(self, y, masses):
        ar = Arith(0)
        return self.state_and_derivs(ar.vec(y), ar.vec(masses), ar)[0]

    def period(self, y):
        return y[3]

    def theta(self, y):
        return self.theta_value

    def reanchor(self, y, masses):
        pass

    @staticmethod
    def from_record(rec):
        """Unknown vector (x1, v1, v2, T) and theta from a catalogue record (floats)."""
        q = np.asarray(rec["q0"], dtype=float)
        v = np.asarray(rec["v0"], dtype=float)
        scale = q[1, 0] - q[2, 0]
        if abs(scale - 1.0) > 1e-9 or np.max(np.abs(q[:, 1])) > 1e-12 or np.max(np.abs(v[:, 0])) > 1e-12:
            raise ValueError("record is not in the collinear convention with r2 - r3 = (1, 0)")
        y = np.array([q[0, 0] - q[2, 0], v[0, 1], v[1, 1], float(rec["period"])])
        return y, float(rec.get("relative_rotation", 0.0) or 0.0)

    # -- equations ---------------------------------------------------------------------
    def eval(self, y, masses, prec: int = 0, mass_deriv: bool = False):
        ar = Arith(prec)
        y, masses = ar.vec(y), ar.vec(masses)
        th = ar.c(self.theta_value)
        z0, du, dm = self.state_and_derivs(y, masses, ar)
        T = y[3]
        if self.mode == "half":
            zT, Phi, Zm = flow(z0, masses, T / 2, prec, mass_deriv)
            Rm = rot(-th / 2, ar)
            rows = self._HALF_ROWS
            F = (Rm @ zT)[rows]
            Jy = ar.zeros(len(rows), 4)
            Jy[:, :3] = (Rm @ (Phi @ du))[rows]
            Jy[:, 3] = (Rm @ vfield(zT, masses))[rows] / 2
            Jm = (Rm @ (Phi @ dm + Zm))[rows] if mass_deriv else None
            return F, Jy, Jm
        zT, Phi, Zm = flow(z0, masses, T, prec, mass_deriv)
        Rm = rot(-th, ar)
        F = Rm @ zT - z0
        Jy = ar.zeros(N, 4)
        Jy[:, :3] = Rm @ (Phi @ du) - du
        Jy[:, 3] = Rm @ vfield(zT, masses)
        Jm = (Rm @ (Phi @ dm + Zm) - dm) if mass_deriv else None
        return F, Jy, Jm


class EightSymmetricProblem:
    """Figure-eight type orbits with m1 = m2 (see the module docstring).
    Unknowns y = (a, c, d); T held fixed; theta = 0."""

    names = ("a", "c", "d")
    n = 3

    def __init__(self, T):
        self.T = T

    def state_and_derivs(self, y, masses, ar: Arith):
        a, c, d = y
        m1, m2, m3 = masses
        if abs(float(m1) - float(m2)) > 0:
            raise ValueError("EightSymmetricProblem needs m1 == m2")
        k = (m1 + m2) / m3
        z = ar.zeros(N)
        z[0], z[2] = a, -a
        z[6], z[7], z[8], z[9] = c, d, c, d
        z[10], z[11] = -k * c, -k * d
        du = ar.zeros(N, 3)
        du[0, 0], du[2, 0] = ar.c(1), ar.c(-1)
        du[6, 1], du[8, 1], du[10, 1] = ar.c(1), ar.c(1), -k
        du[7, 2], du[9, 2], du[11, 2] = ar.c(1), ar.c(1), -k
        dm = ar.zeros(N, NM)
        dk = (1 / m3, 1 / m3, -(m1 + m2) / (m3 * m3))
        for j in range(3):
            dm[10, j], dm[11, j] = -dk[j] * c, -dk[j] * d
        return z, du, dm

    def state(self, y, masses):
        ar = Arith(0)
        return self.state_and_derivs(ar.vec(y), ar.vec(masses), ar)[0]

    def period(self, y):
        return self.T

    def theta(self, y):
        return 0.0

    def reanchor(self, y, masses):
        pass

    def eval(self, y, masses, prec: int = 0, mass_deriv: bool = False):
        ar = Arith(prec)
        y, masses = ar.vec(y), ar.vec(masses)
        z0, du, dm = self.state_and_derivs(y, masses, ar)
        zT, Phi, Zm = flow(z0, masses, ar.c(self.T) / 2, prec, mass_deriv)
        P = ar.zeros(4, N)          # q3x, q3y, v1x - v2x, v1y - v2y
        P[0, 4], P[1, 5] = ar.c(1), ar.c(1)
        P[2, 6], P[2, 8] = ar.c(1), ar.c(-1)
        P[3, 7], P[3, 9] = ar.c(1), ar.c(-1)
        F = P @ zT
        Jy = P @ (Phi @ du)
        Jm = P @ (Phi @ dm + Zm) if mass_deriv else None
        return F, Jy, Jm


class FullStateProblem:
    """No symmetry assumed. Unknowns y = (z[12], T, theta). ``constraints`` is a sequence of
    two (name, value) pairs with name in {"T", "theta", "L"}. The phase and orientation rows
    are anchored at ``z_ref`` (use reanchor after each accepted continuation step)."""

    n = N + 2
    names = tuple(f"z{i}" for i in range(N)) + ("T", "theta")
    anchored = True

    def __init__(self, constraints, z_ref, masses_ref):
        self.constraints = tuple((str(k), v) for k, v in constraints)
        if len(self.constraints) != 2 or any(k not in ("T", "theta", "L") for k, _ in self.constraints):
            raise ValueError("need two constraints from T, theta, L")
        self.reanchor(np.concatenate([np.asarray(z_ref, dtype=float), [0.0, 0.0]]), masses_ref)

    def reanchor(self, y, masses):
        z = np.array([float(v) for v in y[:N]])
        m = np.array([float(v) for v in masses])
        self.z_ref = z
        nt = vfield(z, m)
        nr = _jgen(z)
        self.n_t = nt / np.linalg.norm(nt)
        self.n_r = nr / np.linalg.norm(nr)

    def state(self, y, masses):
        return np.array([float(v) for v in y[:N]])

    def period(self, y):
        return y[N]

    def theta(self, y):
        return y[N + 1]

    def eval(self, y, masses, prec: int = 0, mass_deriv: bool = False):
        ar = Arith(prec)
        y, masses = ar.vec(y), ar.vec(masses)
        z, T, th = y[:N], y[N], y[N + 1]
        zT, Phi, Zm = flow(z, masses, T, prec, mass_deriv)
        Rm = rot(-th, ar)
        w = Rm @ zT
        nrow = N + 8
        F = ar.zeros(nrow)
        Jy = ar.zeros(nrow, self.n)
        Jm = ar.zeros(nrow, NM) if mass_deriv else None
        F[:N] = w - z
        Jy[:N, :N] = Rm @ Phi - ar.eye(N)
        Jy[:N, N] = Rm @ vfield(zT, masses)
        Jy[:N, N + 1] = -_jgen(w)
        if mass_deriv:
            Jm[:N] = Rm @ Zm
        for comp in range(2):                       # centre of mass and momentum
            for blk, row in ((0, N + comp), (6, N + 2 + comp)):
                for i in range(3):
                    F[row] = F[row] + masses[i] * z[blk + 2 * i + comp]
                    Jy[row, blk + 2 * i + comp] = masses[i]
                    if mass_deriv:
                        Jm[row, i] = z[blk + 2 * i + comp]
        zr, nt, nr = ar.vec(self.z_ref), ar.vec(self.n_t), ar.vec(self.n_r)
        F[N + 4] = nt @ (z - zr)
        Jy[N + 4, :N] = nt
        F[N + 5] = nr @ (z - zr)
        Jy[N + 5, :N] = nr
        for k, (name, val) in enumerate(self.constraints):
            row = N + 6 + k
            if name == "T":
                F[row] = T - ar.c(val)
                Jy[row, N] = ar.c(1)
            elif name == "theta":
                F[row] = th - ar.c(val)
                Jy[row, N + 1] = ar.c(1)
            else:   # angular momentum
                L = ar.c(0)
                for i in range(3):
                    x, yy, vx, vy = z[2 * i], z[2 * i + 1], z[6 + 2 * i], z[7 + 2 * i]
                    L = L + masses[i] * (x * vy - yy * vx)
                    Jy[row, 2 * i], Jy[row, 2 * i + 1] = masses[i] * vy, -masses[i] * vx
                    Jy[row, 6 + 2 * i], Jy[row, 7 + 2 * i] = -masses[i] * yy, masses[i] * x
                    if mass_deriv:
                        Jm[row, i] = x * vy - yy * vx
                F[row] = L - ar.c(val)
        return F, Jy, Jm


class MassPath:
    """Straight line in mass space: masses(lam) = m0 + lam * dm."""

    def __init__(self, m0, dm):
        self.m0 = np.asarray(m0, dtype=float)
        self.dm = np.asarray(dm, dtype=float)

    @classmethod
    def between(cls, m_start, m_end):
        m_start, m_end = np.asarray(m_start, dtype=float), np.asarray(m_end, dtype=float)
        return cls(m_start, m_end - m_start)

    def masses(self, lam, ar: Arith | None = None):
        if ar is None or not ar.mp:
            return self.m0 + float(lam) * self.dm
        return np.array([ar.c(repr(float(a))) + ar.c(lam) * ar.c(repr(float(b)))
                         for a, b in zip(self.m0, self.dm)], dtype=object)


# ------------------------------------------------------------------------------------------
# Newton / Gauss-Newton corrector
# ------------------------------------------------------------------------------------------
def solve(problem, path: MassPath, x0, c=None, cval=None, prec: int = 0, max_iter: int = 12,
          res_tol: float | None = None, max_step: float | None = None):
    """Gauss-Newton solution of F(y, lam) = 0 together with one scalar row c . x = cval, where
    x = (y, lam). c = None means "lam held at x0[-1]" (plain Newton at fixed masses).

    Stops when the step is at round-off size or the residual stops decreasing; returns the
    iterate with the smallest residual. ``converged`` is True when that residual (max norm) is
    below res_tol (default 1e-10 in double; 2^(-prec/2) in multiprecision).
    Returns a dict: x (float array, or object array of mpmath.mpf when prec > 0), residual,
    step (size of the last accepted step), iters, converged, history [(residual, step)]."""
    if prec:
        with mp.workprec(prec + 16):
            return _solve(problem, path, x0, c, cval, prec, max_iter, res_tol, max_step)
    return _solve(problem, path, x0, c, cval, 0, max_iter, res_tol, max_step)


def _solve(problem, path, x0, c, cval, prec, max_iter, res_tol, max_step):
    ar = Arith(prec)
    n = problem.n
    x = ar.vec(x0)
    natural = c is None
    if not natural:
        c = ar.vec(c)
        cval = ar.c(cval)
    if res_tol is None:
        res_tol = 2.0 ** (-prec / 2) if prec else 1e-10
    step_floor = 2.0 ** (-prec + 12) if prec else 4e-15
    best = None
    hist = []
    prev_res = None
    last_step = float("inf")
    info = {"error": None}
    for it in range(max_iter + 1):
        try:
            F, Jy, Jm = problem.eval(x[:n], path.masses(x[n], ar), prec, mass_deriv=not natural)
        except (IntegrationError, ZeroDivisionError, ValueError, FloatingPointError) as exc:
            info["error"] = repr(exc)[:200]
            break
        res = ar.maxabs(F) if natural else max(ar.maxabs(F), abs(float(c @ x - cval)))
        if not math.isfinite(res):
            info["error"] = "non-finite residual"
            break
        hist.append((res, last_step))
        if best is None or res < best[0]:
            best = (res, x.copy(), it, last_step)
        scale = 1.0 + ar.maxabs(x)
        if it == max_iter:
            break
        if last_step < step_floor * scale:
            break
        if prev_res is not None and res > 0.5 * prev_res and res < res_tol:
            break                        # stagnation at the round-off floor
        if prev_res is not None and res > 1e3 * max(prev_res, res_tol) and it >= 2:
            info["error"] = "diverging"
            break
        prev_res = res
        if natural:
            A, b = Jy, -F
        else:
            A = ar.zeros(Jy.shape[0] + 1, n + 1)
            A[:-1, :n] = Jy
            A[:-1, n] = Jm @ ar.vec(path.dm)
            A[-1, :] = c
            b = ar.zeros(Jy.shape[0] + 1)
            b[:-1] = -F
            b[-1] = -(c @ x - cval)
        try:
            d = ar.lstsq(A, b)
        except Exception as exc:  # noqa: BLE001
            info["error"] = "linear solve: " + repr(exc)[:150]
            break
        last_step = ar.maxabs(d)
        if not math.isfinite(last_step) or (max_step is not None and last_step > max_step):
            info["error"] = "step too large"
            break
        if natural:
            x[:n] = x[:n] + d
        else:
            x = x + d
    if best is None:
        return {"x": x, "residual": float("inf"), "step": float("inf"), "iters": 0,
                "converged": False, "history": hist, "error": info["error"]}
    res, xb, it, stp = best
    return {"x": xb, "residual": res, "step": stp, "iters": it, "converged": bool(res < res_tol),
            "history": hist, "error": info["error"]}


def refine(problem, y0, masses, prec: int = 0, **kw):
    """Newton refinement at fixed masses. Returns the dict of ``solve`` with x replaced by y."""
    path = MassPath(np.array([float(m) for m in masses]), np.zeros(NM))
    out = solve(problem, path, list(y0) + [0.0], prec=prec, **kw)
    out["y"] = out.pop("x")[:problem.n]
    return out


# ------------------------------------------------------------------------------------------
# per-orbit diagnostics
# ------------------------------------------------------------------------------------------
def pair_types(a: float, b: float, eps: float = 0.0) -> str:
    """Types of the two non-trivial multiplier pairs from the reduced coefficients:
    E elliptic, H real with rho > 2 (multipliers on the positive real axis), I real with
    rho < -2 (negative real axis), C complex quadruplet. Sorted string, e.g. 'EE', 'EH'."""
    disc = a * a - 4.0 * (b - 2.0)
    if disc < -eps:
        return "CC"
    s = math.sqrt(max(disc, 0.0))
    out = []
    for r in ((a + s) / 2.0, (a - s) / 2.0):
        out.append("E" if abs(r) < 2.0 else ("H" if r > 0 else "I"))
    return "".join(sorted(out))


def stability(z0, masses, T, theta, tol: float = 1e-18):
    """Stability record of one orbit through rfi.labels.analyse_double: coefficients (a, b),
    indices rho_1 >= rho_2 (real parts and imaginary part), discriminant, margin, pair types,
    closure error, spectral radius of the monodromy matrix, symplectic defect."""
    r = labels.analyse_double(np.asarray(z0, dtype=float), [float(m) for m in masses], float(T),
                              DIM, float(theta), tol=tol)
    a, b = r["coeffs"]
    disc = a * a - 4.0 * (b - 2.0)
    if disc >= 0:
        s = math.sqrt(disc)
        rho, im = [(a + s) / 2.0, (a - s) / 2.0], 0.0
    else:
        rho, im = [a / 2.0, a / 2.0], math.sqrt(-disc) / 2.0
    return {"a": a, "b": b, "disc": disc, "rho": rho, "rho_imag": im, "margin": r["margin"],
            "types": pair_types(a, b), "closure": r["closure"],
            "spectral_radius": r["spectral_radius"], "symplectic_defect": r["symplectic_defect"]}


def index_functions(st):
    """Scalar functions of a stability record whose zeros are the possible changes of type:
    "2-rho1"  the larger index reaches +2 (a multiplier pair at +1)
    "2+rho2"  the smaller index reaches -2 (a multiplier pair at -1, period doubling)
    "2+rho1", "2-rho2"  the same for the other index
    "disc"    the two indices coincide (collision of the pairs; beyond it a complex quadruplet)."""
    r1, r2 = st["rho"]
    return {"2-rho1": 2.0 - r1, "2+rho2": 2.0 + r2, "2+rho1": 2.0 + r1, "2-rho2": 2.0 - r2,
            "disc": st["disc"]}


def which_crossing(sa, sb):
    """Name of the index function that changes sign between two stability records (the one
    with the largest change relative to its size), or None."""
    fa, fb = index_functions(sa), index_functions(sb)
    best = None
    for k in fa:
        if fa[k] * fb[k] < 0:
            score = min(abs(fa[k]), abs(fb[k]))
            if best is None or score > best[1]:
                best = (k, score)
    return best[0] if best else None


def stability_mp(z0, masses, T, theta, prec: int):
    """Multiprecision stability record through rfi.labels.analyse_mp. Inputs are numbers or
    mpmath values; they are passed on as decimal strings."""
    ar = Arith(prec)
    with mp.workprec(prec + 16):
        zs = [ar.s(v) for v in z0]
        ms = [ar.s(v) for v in masses]
        r = labels.analyse_mp(zs, ms, ar.s(T), DIM, prec, ar.s(theta))
    a, b = r["coeffs"]
    return {"a": a, "b": b, "disc": a * a - 4.0 * (b - 2.0), "rho": [x[0] for x in r["rho"]],
            "margin": r["margin"], "closure": r["closure"], "prec": prec}


def _reduce_cyclic(seq: str) -> str:
    """Cancel equal neighbours (cyclically, repeatedly) and return the lexicographically
    smallest rotation: the reduced cyclic syzygy word."""
    s = list(seq)
    changed = True
    while changed and len(s) > 1:
        changed = False
        out = []
        for ch in s:
            if out and out[-1] == ch:
                out.pop()
                changed = True
            else:
                out.append(ch)
        while len(out) > 1 and out[0] == out[-1]:
            out = out[1:-1]
            changed = True
        s = out
    if len(s) == 2 and s[0] == s[1]:
        s = []
    w = "".join(s)
    return min(w[i:] + w[:i] for i in range(len(w))) if w else ""


def fingerprint(z0, masses, T, theta: float = 0.0, n: int = 2048):
    """Geometric / topological fingerprint of one (relative) period, from n samples:
    syz          sequence of the middle body (1, 2, 3) at each collinear configuration
    syz_reduced  the same with cancelling repeats removed, as a canonical cyclic word
    wind         net number of turns of r2 - r1, r3 - r2, r1 - r3 minus theta / 2 pi (integers
                 for a relative periodic orbit that avoids collisions)
    dmin, dmax   smallest and largest mutual distance; key = (syz_reduced, rounded wind).
    The reduced word and the winding numbers can change along a family only through a
    collision, so a change between neighbouring orbits signals a jump to another family (or a
    passage too close to a collision for the sampling)."""
    z0 = np.asarray(z0, dtype=float)
    h = float(T) / n
    grid = np.concatenate([[0.0], (np.arange(n) + 0.5) * h, [float(T)]])
    ta = dyn.integrator(DIM, 0, 0, 1e-15)
    ta.time = 0.0
    ta.pars[:] = masses
    ta.state[:] = z0
    S = np.asarray(ta.propagate_grid(grid)[-1])
    if S.shape[0] != len(grid) or not np.all(np.isfinite(S)):
        raise IntegrationError("fingerprint integration failed")
    q = S[:, :6].reshape(-1, 3, 2)
    d = {p: q[:, p[1]] - q[:, p[0]] for p in _PAIRS}
    dist = np.stack([np.linalg.norm(d[p], axis=1) for p in _PAIRS], axis=1)
    wind = []
    for p in _PAIRS:
        ang = np.unwrap(np.arctan2(d[p][:, 1], d[p][:, 0]))
        wind.append((ang[-1] - ang[0] - theta) / (2 * np.pi))
    qm = q[1:-1]                                  # the n interior samples
    area = (qm[:, 1, 0] - qm[:, 0, 0]) * (qm[:, 2, 1] - qm[:, 0, 1]) \
        - (qm[:, 1, 1] - qm[:, 0, 1]) * (qm[:, 2, 0] - qm[:, 0, 0])
    sg = np.sign(area)
    syz = []
    for k in range(n):
        kn = (k + 1) % n
        if sg[k] * sg[kn] < 0:
            # middle body at the crossing: linear interpolation of the two samples (the wrap
            # from the last to the first sample uses the first sample turned back by theta,
            # which leaves "who is in the middle" unchanged, so the sample itself is used)
            w0, w1 = abs(area[kn]), abs(area[k])
            if kn == 0:
                qq = qm[k]
            else:
                qq = (w0 * qm[k] + w1 * qm[kn]) / (w0 + w1)
            for body in range(3):
                i, j = [x for x in range(3) if x != body]
                if np.dot(qq[i] - qq[body], qq[j] - qq[body]) < 0:
                    syz.append(str(body + 1))
                    break
    syz = "".join(syz)
    red = _reduce_cyclic(syz)
    wr = [int(round(w)) for w in wind]
    return {"syz": syz, "syz_reduced": red, "n_syz": len(syz), "wind": [float(w) for w in wind],
            "dmin": float(dist.min()), "dmax": float(dist.max()),
            "key": red + "|" + ",".join(str(w) for w in wr)}


def scale_invariants(z0, masses, T):
    """Quantities unchanged by the scaling symmetry (and by rotation, time shift, relabelling):
    T |E|^(3/2), L |E|^(1/2), and E, L themselves. Two starting states at the same masses that
    describe the same orbit at different scale or phase agree in the first two."""
    E = dyn.energy(z0, masses, DIM)
    L = float(dyn.angular_momentum(z0, masses, DIM)[2])
    return {"E": E, "L": L, "T_E32": float(T) * abs(E) ** 1.5, "L_E12": L * abs(E) ** 0.5}


def half_period_test(z0, masses, T, theta):
    """For an orbit that starts on the x axis with velocities along y (collinear convention):
    state at T/2 turned back by theta/2 (and by pi if needed so that x2 - x3 > 0), compared with
    the start. Returns
      ratio     (x2 - x3)(T/2) / (x2 - x3)(0) after the turn (the scale factor between the two
                collinear instants of the period); ratio = 1 exactly when they coincide
      mismatch  max |state(T/2) turned - state(0)|: zero when the orbit is two traversals of an
                orbit with period T/2 and rotation theta/2 + k pi
      k         0 or 1
      second    the unknown vector (x1, v1, v2, T) of the SAME orbit started at its other
                collinear instant and rescaled to x2 - x3 = 1 (its second representation in
                the Shanghai parametrisation)."""
    z0 = np.asarray(z0, dtype=float)
    masses = np.asarray(masses, dtype=float)
    zh = dyn.propagate(z0, masses, float(T) / 2, DIM)
    w = dyn.rotation_matrix(-float(theta) / 2, DIM) @ zh
    k = 0
    if w[2] - w[4] < 0:
        w, k = -w, 1
    s = (w[2] - w[4]) / (z0[2] - z0[4])
    lam = 1.0 / (w[2] - w[4])                 # rescale so that x2 - x3 = 1
    second = [float(lam * (w[0] - w[4])), float(w[7] / math.sqrt(lam)), float(w[9] / math.sqrt(lam)),
              float(T) * lam ** 1.5]
    return {"ratio": float(s), "mismatch": float(np.max(np.abs(w - z0))), "k": k, "second": second,
            "offaxis": float(max(np.max(np.abs(w[1:6:2])), np.max(np.abs(w[6::2]))))}


# ------------------------------------------------------------------------------------------
# continuation driver
# ------------------------------------------------------------------------------------------
def tangent(problem, path, x, scales, prev=None):
    """Unit tangent (in scaled coordinates xi = x / scales) of the solution branch at x, from
    the null vector of the Jacobian [F_y, F_lam] diag(scales). Returns (t, sv_gap) where sv_gap
    is the smallest singular value that should stay away from zero divided by the largest: it
    tends to zero at a branch point (and not at a fold)."""
    n = problem.n
    F, Jy, Jm = problem.eval(x[:n], path.masses(x[n]), 0, mass_deriv=True)
    A = np.hstack([Jy, (Jm @ path.dm)[:, None]]) * scales[None, :]
    _, sv, Vt = np.linalg.svd(A, full_matrices=True)
    t = Vt[n]
    if prev is not None and t @ prev < 0:
        t = -t
    svn = sv[n - 1] / sv[0] if len(sv) >= n else 0.0
    return t, float(svn)


def make_point(problem, path, x, with_stability=True, with_fingerprint=True, extra=None):
    """Record of one accepted orbit."""
    n = problem.n
    y, lam = np.asarray(x[:n], dtype=float), float(x[n])
    masses = path.masses(lam)
    z0 = problem.state(y, masses)
    T, th = float(problem.period(y)), float(problem.theta(y))
    pt = {"lam": lam, "masses": [float(m) for m in masses], "y": [float(v) for v in y],
          "state": [float(v) for v in z0], "T": T, "theta": th}
    if with_stability:
        try:
            pt["stab"] = stability(z0, masses, T, th)
        except Exception as exc:  # noqa: BLE001
            pt["stab"] = None
            pt["stab_error"] = repr(exc)[:200]
    if with_fingerprint:
        try:
            pt["fp"] = fingerprint(z0, masses, T, th)
        except Exception as exc:  # noqa: BLE001
            pt["fp"] = None
            pt["fp_error"] = repr(exc)[:200]
    if extra:
        pt.update(extra)
    return pt


def continue_path(problem, path: MassPath, y0, lam0: float = 0.0, lam1: float = 1.0, *,
                  ds: float = 0.02, ds_min: float = 1e-8, ds_max: float = 0.25,
                  max_steps: int = 2000, method: str = "arclength", lam_scale: float = 1.0,
                  y_scales=None, with_stability: bool = True, with_fingerprint: bool = True,
                  max_corr_ratio: float = 0.5, cos_min: float = 0.85, dmin_stop: float = 1e-3,
                  stop=None, res_tol: float = 1e-10, check_fingerprint: bool = True,
                  max_lam_step: float | None = None):
    """Follow a branch of F(y, lam) = 0 from lam0 until lam reaches lam1.

    method "arclength": pseudo-arclength (tangent predictor; corrector orthogonal to the
    tangent in scaled coordinates); passes folds in lam. method "natural": lam is the
    continuation parameter (tangent predictor at fixed lam step); fails at a fold by design.

    Step control: the step is rejected and halved when Newton does not converge, when the
    corrector moved more than max_corr_ratio * ds from the predictor, when the tangent turned
    by more than acos(cos_min), or when the topological fingerprint changed (possible jump to
    another family). It grows by 1.5 after a step that needed at most 3 Newton iterations.

    Returns {"points": [...], "status": str, "events": [...], "rejections": {...}}. status:
    "reached" (lam1 reached), "collision" (smallest distance below dmin_stop), "stopped:<why>"
    (user stop function returned a string), "failed:<last rejection reason>" (step below
    ds_min), "max_steps". Events: {"type": "fold" | "stability_change" | "types_change",
    "i": index of the first of the two points}. Each point carries t_lam (lam-component of
    the unit tangent) and sv_gap (branch-point indicator)."""
    n = problem.n
    scales = np.ones(n + 1)
    if y_scales is not None:
        scales[:n] = y_scales
    scales[n] = lam_scale
    direction = 1.0 if lam1 >= lam0 else -1.0
    rej = {"newton": 0, "corr_dist": 0, "angle": 0, "fingerprint": 0}
    out = {"points": [], "events": [], "rejections": rej, "status": None}

    r0 = solve(problem, path, list(y0) + [lam0], res_tol=res_tol)
    if not r0["converged"]:
        out["status"] = "failed:start_not_converged"
        out["start"] = {k: r0[k] for k in ("residual", "iters", "error")}
        return out
    x = np.asarray(r0["x"], dtype=float)
    problem.reanchor(x[:n], path.masses(x[n]))
    t, svg = tangent(problem, path, x, scales)
    if t[n] * direction < 0:
        t = -t
    if method == "natural" and abs(t[n]) < 1e-12:
        out["status"] = "failed:fold_at_start"
        return out
    pt = make_point(problem, path, x, with_stability, with_fingerprint,
                    {"t_lam": float(t[n]), "sv_gap": svg, "iters": r0["iters"],
                     "residual": r0["residual"], "ds": 0.0})
    out["points"].append(pt)
    last_reason = "none"
    steps = 0
    while True:
        if steps >= max_steps:
            out["status"] = "max_steps"
            break
        if ds < ds_min:
            out["status"] = "failed:" + last_reason
            break
        steps += 1
        final = False
        if method == "natural":
            dlam = direction * ds * lam_scale
            if (x[n] + dlam - lam1) * direction >= 0:
                dlam, final = lam1 - x[n], True
            x_pred = x + (dlam / (t[n] * scales[n])) * (t * scales)
            c = np.zeros(n + 1)
            c[n] = 1.0
            cval = x[n] + dlam
            step_len = float(np.linalg.norm((x_pred - x) / scales))
        else:
            step = ds
            if max_lam_step is not None and abs(t[n] * scales[n] * step) > max_lam_step:
                step = max_lam_step / abs(t[n] * scales[n])
            x_pred = x + step * (t * scales)
            # the target is passed only when moving in the requested direction
            if (x_pred[n] - lam1) * direction >= 0 and t[n] * direction > 0:
                dlam, final = lam1 - x[n], True
                x_pred = x + (dlam / (t[n] * scales[n])) * (t * scales)
                c = np.zeros(n + 1)
                c[n] = 1.0
                cval = lam1
            else:
                c = t / scales
                cval = float(c @ x_pred)
            step_len = float(np.linalg.norm((x_pred - x) / scales))
        r = solve(problem, path, x_pred, c, cval, res_tol=res_tol, max_step=10.0 * max(step_len, 1e-6) * float(np.max(scales)) + 1e-3)
        ok = r["converged"]
        reason = "newton" if not ok else None
        if ok:
            x_new = np.asarray(r["x"], dtype=float)
            corr = float(np.linalg.norm((x_new - x_pred) / scales))
            if corr > max_corr_ratio * step_len:
                ok, reason = False, "corr_dist"
        if ok:
            try:
                t_new, svg_new = tangent(problem, path, x_new, scales, prev=t)
            except IntegrationError:
                ok, reason = False, "newton"
        if ok and float(t_new @ t) < cos_min:
            ok, reason = False, "angle"
        if ok:
            pt_new = make_point(problem, path, x_new, with_stability, with_fingerprint,
                                {"t_lam": float(t_new[n]), "sv_gap": svg_new, "iters": r["iters"],
                                 "residual": r["residual"], "ds": step_len})
            fp0, fp1 = out["points"][-1].get("fp"), pt_new.get("fp")
            if check_fingerprint and with_fingerprint and fp0 and fp1 and fp0["key"] != fp1["key"] \
                    and min(fp0["dmin"], fp1["dmin"]) > dmin_stop:
                ok, reason = False, "fingerprint"
        if not ok:
            rej[reason] += 1
            last_reason = reason
            ds *= 0.5
            continue
        # accept
        i = len(out["points"]) - 1
        prev_pt = out["points"][-1]
        if prev_pt["t_lam"] * pt_new["t_lam"] < 0:
            out["events"].append({"type": "fold", "i": i})
        sa, sb = prev_pt.get("stab"), pt_new.get("stab")
        if sa and sb:
            if (sa["margin"] > 0) != (sb["margin"] > 0):
                out["events"].append({"type": "stability_change", "i": i,
                                      "types": [sa["types"], sb["types"]]})
            elif sa["types"] != sb["types"]:
                out["events"].append({"type": "types_change", "i": i,
                                      "types": [sa["types"], sb["types"]]})
        out["points"].append(pt_new)
        x, t = x_new, t_new
        problem.reanchor(x[:n], path.masses(x[n]))
        if getattr(problem, "anchored", False):
            t, _ = tangent(problem, path, x, scales, prev=t)
        if final:
            out["status"] = "reached"
            break
        fp1 = pt_new.get("fp")
        if fp1 and fp1["dmin"] < dmin_stop:
            out["status"] = "collision"
            break
        if stop is not None:
            why = stop(pt_new)
            if why:
                out["status"] = "stopped:" + str(why)
                break
        if r["iters"] <= 3:
            ds = min(ds * 1.5, ds_max)
        elif r["iters"] >= 6:
            ds *= 0.5
    return out


def locate_root(problem, path: MassPath, pt_a, pt_b, g, *, prec: int = 0, lam_scale: float = 1.0,
                y_scales=None, xtol: float = 1e-13, max_iter: int = 60, res_tol=None):
    """Zero of a scalar function between two consecutive branch points pt_a, pt_b (records of
    continue_path), by bracketing (Illinois variant of regula falsi; the function must change
    sign between the two points).

    The branch between the two points is parametrised by the projection on the secant:
    x(s) solves F = 0 with c . x = c . x_a + s, c the scaled secant direction, s in [0, s_b].
    g(sol) receives a dict {"x", "y", "lam", "masses", "state", "T", "theta", "prec"} (floats
    in double precision; mpmath values in multiprecision, where the corrector runs at prec
    bits) and returns a number. Returns {"s", "lam", "masses", "y", "g", "evals", "bracket_lam",
    "sol"}.
    With prec > 0 the starting guesses come from double-precision solutions."""
    n = problem.n
    scales = np.ones(n + 1)
    if y_scales is not None:
        scales[:n] = y_scales
    scales[n] = lam_scale
    xa = np.array(list(pt_a["y"]) + [pt_a["lam"]])
    xb = np.array(list(pt_b["y"]) + [pt_b["lam"]])
    sec = (xb - xa) / scales
    sb = float(np.linalg.norm(sec))
    c = sec / sb / scales
    ca = float(c @ xa)
    ar = Arith(prec)
    evals = []

    def point(s):
        guess = xa + (s / sb) * (xb - xa)
        r = solve(problem, path, guess, c, ca + s, res_tol=None)
        if not r["converged"]:
            raise RuntimeError(f"locate_root: corrector failed at s = {s}: {r['error']} res {r['residual']}")
        if prec:
            r = solve(problem, path, r["x"], c, ca + s, prec=prec, res_tol=res_tol)
            if not r["converged"]:
                raise RuntimeError(f"locate_root: multiprecision corrector failed at s = {s}")
        return r

    def gval(s):
        r = point(s)
        x = r["x"]
        if prec:
            with mp.workprec(prec + 16):
                masses = path.masses(x[n], ar)
                yv = x[:n]
                z0 = problem.state_and_derivs(yv, masses, ar)[0] if hasattr(problem, "state_and_derivs") else yv[:N]
                sol = {"x": x, "y": yv, "lam": x[n], "masses": masses, "state": z0,
                       "T": problem.period(yv), "theta": problem.theta(yv), "prec": prec,
                       "residual": r["residual"]}
                val = float(g(sol))
        else:
            masses = path.masses(x[n])
            sol = {"x": x, "y": x[:n], "lam": float(x[n]), "masses": masses,
                   "state": problem.state(x[:n], masses), "T": float(problem.period(x[:n])),
                   "theta": float(problem.theta(x[:n])), "prec": 0, "residual": r["residual"]}
            val = float(g(sol))
        evals.append((float(s), float(x[n]), val))
        return val, sol

    s0, s1 = 0.0, sb
    g0, sol0 = gval(s0)
    g1, sol1 = gval(s1)
    if g0 == 0.0:
        return _root_out(s0, sol0, g0, evals, (s0, s0), n)
    if g0 * g1 > 0:
        raise ValueError(f"locate_root: no sign change (g = {g0:.3e}, {g1:.3e})")
    best = (s1, sol1, g1) if abs(g1) < abs(g0) else (s0, sol0, g0)
    for _ in range(max_iter):
        s = (s0 * g1 - s1 * g0) / (g1 - g0)
        if not (min(s0, s1) < s < max(s0, s1)):
            s = 0.5 * (s0 + s1)
        gs, sol = gval(s)
        if abs(gs) < abs(best[2]):
            best = (s, sol, gs)
        if gs == 0.0:
            break
        if gs * g1 < 0:
            s0, g0 = s1, g1
        else:
            g0 *= 0.5                      # Illinois: halve the retained end
        s1, g1 = s, gs
        if abs(s1 - s0) < xtol * max(1.0, sb):
            break
    return _root_out(best[0], best[1], best[2], evals, (s0, s1), n)


def _root_out(s, sol, gv, evals, bracket, n):
    lams = [e[1] for e in evals if min(bracket) <= e[0] <= max(bracket)]
    return {"s": float(s), "lam": float(sol["lam"]), "masses": [float(m) for m in sol["masses"]],
            "y": [float(v) for v in sol["y"]], "g": float(gv), "evals": evals,
            "bracket_lam": [min(lams), max(lams)] if lams else None, "sol": sol,
            "lam_str": (mp.nstr(sol["lam"], 25) if sol["prec"] else repr(float(sol["lam"]))),
            "n_evals": len(evals)}
