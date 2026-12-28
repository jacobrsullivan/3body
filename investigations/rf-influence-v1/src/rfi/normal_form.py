"""Twist (torsion) matrix and resonance data of a linearly stable planar periodic orbit.

What this module computes, from one planar periodic orbit of the three-body problem (G = 1;
zero or non-zero angular momentum; equal or unequal masses; periodic, or periodic up to a
rotation of the whole system):

1. the Taylor expansion to order 3, at the orbit, of the reduced symplectic return map
   (4-dimensional: centre of mass, energy, angular momentum, time shift and rotation removed);
2. the stability angles omega_1 <= omega_2 (turns, in (0, 1/2)) and their Krein signs;
3. the Birkhoff normal form to order 4 in the map's variables (order 2 in the actions), i.e.
   the 2 x 2 twist matrix tau, its determinant and conditioning, when no resonance of order
   4 or less is too close;
4. the list of resonances k1 w1 + k2 w2 = k0 up to a stated order, with distances, and for
   each the action at which the normal-form frequency map omega + tau I reaches it;
5. conditioning diagnostics: symplecticity of the order-3 map, small divisors met, the
   difference between two integrator tolerances.

Method ("route B" of notes/03_kam_normal_form_and_regularity_tests.md, sections 3 and 4.2,
which designed it without running it; the polynomial steps follow that note and its support
script notes/03_support/eight_twist.py, which implements "route A" for unit masses):

* Canonical coordinates with the centre of mass removed: x = (Q1, Q2, P1, P2) in R^8,
  Q_i = r_i - r_3, P_i = m_i (v_i - v_cm), i = 1, 2 (heliocentric positions, barycentric
  momenta). Symplectic form Omega(u, w) = u^T JC w, JC = [[0, I], [-I, 0]].
  H = |P1|^2/2m1 + |P2|^2/2m2 + |P1 + P2|^2/2m3 - m1 m3/|Q1| - m2 m3/|Q2| - m1 m2/|Q1 - Q2|,
  L = Q1 x P1 + Q2 x P2. Vector fields X = JC grad H (time), xi = JC grad L (rotation).
* Slice through the starting point x0: x(s) = x0 + W s + N c(s), s in R^4. W spans the
  directions tangent to the level set {H, L} and annihilated by the two section covectors
  (default: X and xi themselves, so W is orthogonal to X, xi, grad H, grad L); N spans two
  directions inside the section that leave the level set; c(s) = O(s^2) restores H and L.
  With the default section the chart is exactly symplectic: the pulled-back form is the constant
  standard matrix JS = [[0, I], [-I, 0]] (derivation in experiments/060_twist_dev/README.md).
* Jet of Psi(x, t, phi) = R(-theta - phi) Phi_{T + t}(x): the flow part from heyoka's
  var_ode_sys of order 3 in (x, T) (1,760 states), the rotation as a polynomial in phi.
* Return time t(s) and rotation phi(s) solved order by order so that Psi lands on the section;
  P(s) = Pi (Psi - x0), Pi the projector onto the s coordinates.
* Normal form of P in complex eigen-coordinates: quadratic homological equation, corrected
  cubic, resonant coefficients d_jl, tau_jl = sigma_l Im d_jl / (4 pi^2).

Conventions (those of the note, section 3, taken there from Chen et al.): eigenvalues
mu_j = exp(2 pi i omega_j) with Im mu_j > 0; eigenvector v_j = a_j + i b_j normalised to
Omega(a_j, b_j) = sigma_j / 2, sigma_j = +-1 the Krein sign; y = 2 Re(sum_j v_j z_j); signed
actions I_j = 2 pi sigma_j |z_j|^2; angles in turns; the normal form is
theta -> theta + omega + tau I. Kapela-Simo convention: d_KS = -2 pi diag(sigma) tau diag(sigma),
det d_KS = 4 pi^2 det tau.

Scaling: under q -> lambda q the actions scale as lambda^(1/2) and tau as lambda^(-1/2). The
"scale-free" twist reported here is tau_hat = tau * T |H| (T |H| is an action that depends only
on the orbit), so det tau_hat = det tau (T |H|)^2 does not depend on the size or the mass unit.

Nothing here is rigorous: double precision, no interval arithmetic. Status values:
  "ok"               twist computed; internal error estimate within `err_tol`
  "near_resonance"   a resonance of order <= 4 is closer than `res_tol`: the twist is "not
                     computable" here; the twist fields are None (raw numbers, for diagnosis
                     only, under "unreliable")
  "ill_conditioned"  computed, but the internal error estimate of tau or the symplecticity defect
                     of the jet exceeds `err_tol`; twist fields None, raw numbers under "unreliable"
  "not_elliptic"     the reduced linear map has a multiplier pair off the unit circle or the
                     pairs form a complex quadruplet (at this precision)
  "failed"           integration, closure or frame construction failed ("error" says why)
The verdict "linearly stable" is not decided here: use rfi.labels for that.

Main entry points: analyse (one orbit -> dict), apply_thresholds, scores, resonances, birkhoff
(normal form of any 4-dimensional symplectic 3-jet), ReducedMap (the integrated return map),
frequency_check (independent check of tau), jsonable (before json.dumps).
"""
from __future__ import annotations

import functools
import itertools
import math

import heyoka as hy
import numpy as np

ND = 8          # reduced canonical phase space (plane, centre of mass removed)
NS = 4          # dimension of the section = of the reduced return map
I4 = np.eye(4)
JC = np.block([[np.zeros((4, 4)), I4], [-I4, np.zeros((4, 4))]])     # Omega(u, w) = u^T JC w
GROT = np.kron(np.eye(4), np.array([[0.0, -1.0], [1.0, 0.0]]))      # generator of rotations
JS_STD = np.block([[np.zeros((2, 2)), np.eye(2)], [-np.eye(2), np.zeros((2, 2))]])

DEFAULT_TOLS = (1e-15, 1e-18)
# Thresholds (how they were chosen: experiments/060_twist_dev/README.md, "Thresholds").
# res_tol: below a distance of about 1e-4 turns from a resonance of order <= 4 the double-precision
#   error estimate of tau reached 1e-1 or more on the development orbits tried.
# err_tol: bound on the INTERNAL error estimate. On pairs of catalogue rows that are two starting
#   states of one orbit the true difference was up to 9 times the estimate, so 1e-3 keeps the
#   measured error of an "ok" result near or below 1 percent (note 03, recipe step 11).
DEFAULT_RES_TOL = 1e-4
DEFAULT_ERR_TOL = 1e-3
DEFAULT_MAX_ORDER = 8


# ----------------------------------------------------------------------------------------------
# coordinates
# ----------------------------------------------------------------------------------------------
def to_reduced(state, masses):
    """Inertial state (positions body by body, then velocities; length 12) -> canonical reduced
    x = (Q1, Q2, P1, P2). The centre-of-mass position and velocity are removed."""
    s = np.asarray(state, dtype=float)
    m = np.asarray(masses, dtype=float)
    q, v = s[:6].reshape(3, 2), s[6:].reshape(3, 2)
    vcm = (m[:, None] * v).sum(0) / m.sum()
    return np.concatenate([q[0] - q[2], q[1] - q[2], m[0] * (v[0] - vcm), m[1] * (v[1] - vcm)])


def from_reduced(x, masses):
    """Canonical reduced x -> inertial state with the centre of mass at rest at the origin."""
    x = np.asarray(x)
    m = np.asarray(masses, dtype=float)
    Q1, Q2, P1, P2 = x[0:2], x[2:4], x[4:6], x[6:8]
    r3 = -(m[0] * Q1 + m[1] * Q2) / m.sum()
    return np.concatenate([Q1 + r3, Q2 + r3, r3, P1 / m[0], P2 / m[1], -(P1 + P2) / m[2]])


def rot8(angle: float):
    c, s = math.cos(angle), math.sin(angle)
    return np.kron(np.eye(4), np.array([[c, -s], [s, c]]))


def ang_mom(x):
    return float(x[0] * x[5] - x[1] * x[4] + x[2] * x[7] - x[3] * x[6])


def grad_ang_mom(x):
    return np.array([x[5], -x[4], x[7], -x[6], -x[1], x[0], -x[3], x[2]])


# Hessian of L (constant): L = 1/2 x^T L2 x
L2MAT = np.zeros((8, 8))
for _a, _b, _s in ((0, 5, 1.0), (1, 4, -1.0), (2, 7, 1.0), (3, 6, -1.0)):
    L2MAT[_a, _b] = L2MAT[_b, _a] = _s


# ----------------------------------------------------------------------------------------------
# heyoka objects (cached per process). Parameters: par[0] = T (time scale), par[1..3] = masses.
# ----------------------------------------------------------------------------------------------
@functools.lru_cache(maxsize=None)
def _symbols():
    Q = hy.make_vars("Q1x", "Q1y", "Q2x", "Q2y")
    P = hy.make_vars("P1x", "P1y", "P2x", "P2y")
    m1, m2, m3 = hy.par[1], hy.par[2], hy.par[3]
    kin = ((P[0] * P[0] + P[1] * P[1]) / (2.0 * m1) + (P[2] * P[2] + P[3] * P[3]) / (2.0 * m2)
           + ((P[0] + P[2]) ** 2 + (P[1] + P[3]) ** 2) / (2.0 * m3))
    pot = (-m1 * m3 * (Q[0] * Q[0] + Q[1] * Q[1]) ** -0.5
           - m2 * m3 * (Q[2] * Q[2] + Q[3] * Q[3]) ** -0.5
           - m1 * m2 * ((Q[0] - Q[2]) ** 2 + (Q[1] - Q[3]) ** 2) ** -0.5)
    H = kin + pot
    xs = list(Q) + list(P)
    field = [hy.diff(H, p) for p in P] + [-hy.diff(H, q) for q in Q]
    rhs = [(x, hy.par[0] * f) for x, f in zip(xs, field)]       # d x / d s = T X(x), s in [0, 1]
    return xs, H, field, rhs


@functools.lru_cache(maxsize=None)
def _cfuncs():
    """Compiled H, its derivative tensors up to order 3, and the vector field."""
    xs, H, field, _ = _symbols()
    dt = hy.diff_tensors([H], diff_args=xs, diff_order=3)
    keys = [list(k) for k in dt]
    cf_h = hy.cfunc([dt[k] for k in keys], vars=xs)
    cf_x = hy.cfunc(field, vars=xs)
    plan = []          # (order, list of index tuples to fill) for each output
    for k in keys:
        al = k[1:]
        idx = [i for i, a in enumerate(al) for _ in range(a)]
        plan.append((len(idx), sorted(set(itertools.permutations(idx)))))
    return cf_h, cf_x, plan


def _pars(masses, T=1.0):
    return np.array([T, masses[0], masses[1], masses[2]], dtype=float)


def hamiltonian_jet(x, masses):
    """H(x) and its Taylor tensors (H1, H2, H3): H(x + d) = H + H1 d + H2 dd + H3 ddd + O(d^4)."""
    cf_h, _, plan = _cfuncs()
    vals = cf_h(np.asarray(x, dtype=float), pars=_pars(masses))
    h0, d = 0.0, [None, np.zeros(8), np.zeros((8, 8)), np.zeros((8, 8, 8))]
    for v, (order, idxs) in zip(vals, plan):
        if order == 0:
            h0 = float(v)
        else:
            for ix in idxs:
                d[order][ix] = v
    return h0, d[1], d[2] / 2.0, d[3] / 6.0


def hamiltonian(x, masses):
    m = masses
    Q1, Q2, P1, P2 = x[0:2], x[2:4], x[4:6], x[6:8]
    return float(P1 @ P1 / (2 * m[0]) + P2 @ P2 / (2 * m[1]) + (P1 + P2) @ (P1 + P2) / (2 * m[2])
                 - m[0] * m[2] / math.hypot(*Q1) - m[1] * m[2] / math.hypot(*Q2)
                 - m[0] * m[1] / math.hypot(*(Q1 - Q2)))


def vector_field(x, masses):
    """X(x) = JC grad H (unscaled time)."""
    return np.asarray(_cfuncs()[1](np.asarray(x, dtype=float), pars=_pars(masses)))


@functools.lru_cache(maxsize=None)
def _integrator(order: int, tol: float, with_T: bool):
    """Flow integrator in scaled time. order 0: flow only. order >= 1: variational equations of
    that order with respect to the starting state (and to T when with_T)."""
    xs, _, _, rhs = _symbols()
    if order == 0:
        return hy.taylor_adaptive(rhs, [1.0] * 8, pars=[1.0] * 4, tol=tol, compact_mode=True), None
    args = xs + ([hy.par[0]] if with_T else [])
    ta = hy.taylor_adaptive(hy.var_ode_sys(rhs, args, order=order), [1.0] * 8, pars=[1.0] * 4,
                            tol=tol, compact_mode=True)
    na = len(args)
    plan, ident = [], []
    for i in range(8, len(ta.state)):
        mi = ta.get_mindex(i)
        comp, al = mi[0], mi[1:]
        idx = [j for j, a in enumerate(al) for _ in range(a)]
        plan.append((i, comp, len(idx), sorted(set(itertools.permutations(idx)))))
        if len(idx) == 1 and idx[0] == comp:
            ident.append(i)
    return ta, (na, plan, ident)


def flow(x0, masses, T, tol=1e-18):
    """Phi_T(x0) in reduced coordinates."""
    ta, _ = _integrator(0, tol, False)
    ta.time = 0.0
    ta.pars[:] = _pars(masses, T)
    ta.state[:] = x0
    ta.propagate_until(1.0)
    return ta.state.copy()


def flow_jet(x0, masses, T, order=3, tol=1e-18, with_T=True):
    """End state and Taylor tensors (F1, F2, F3) of (x, T) -> Phi_T(x) at (x0, T); tensors of
    order above `order` are None. The last argument index (8) is T when with_T."""
    ta, (na, plan, ident) = _integrator(order, tol, with_T)
    ta.time = 0.0
    ta.pars[:] = _pars(masses, T)
    st = ta.state
    st[:] = 0.0
    st[:8] = x0
    st[ident] = 1.0
    oc, _, _, nsteps, _, _ = ta.propagate_until(1.0)
    if oc != hy.taylor_outcome.time_limit or not np.all(np.isfinite(ta.state)):
        raise RuntimeError(f"integration failed: {oc}")
    d = [None, np.zeros((8, na)), np.zeros((8, na, na)) if order >= 2 else None,
         np.zeros((8, na, na, na)) if order >= 3 else None]
    s = ta.state
    for i, comp, k, idxs in plan:
        v = s[i]
        for ix in idxs:
            d[k][(comp,) + ix] = v
    return (s[:8].copy(), d[1], None if d[2] is None else d[2] / 2.0,
            None if d[3] is None else d[3] / 6.0, int(nsteps))


# ----------------------------------------------------------------------------------------------
# truncated Taylor algebra on symmetric tensors: f(u) = f1 u + f2 uu + f3 uuu
# ----------------------------------------------------------------------------------------------
def sym(t):
    """Symmetrise over all indices but the first."""
    k = t.ndim - 1
    if k < 2:
        return t
    out = np.zeros_like(t)
    for perm in itertools.permutations(range(1, k + 1)):
        out = out + t.transpose((0,) + perm)
    return out / math.factorial(k)


def compose(F, g):
    """Taylor tensors to degree 3 of F o g; F and g have no constant term and F is symmetric."""
    F1, F2, F3 = F
    g1, g2, g3 = g
    h1 = F1 @ g1
    h2 = np.einsum("ca,aij->cij", F1, g2) + np.einsum("cab,ai,bj->cij", F2, g1, g1)
    h3 = (np.einsum("ca,aijk->cijk", F1, g3) + 2.0 * np.einsum("cab,ai,bjk->cijk", F2, g1, g2)
          + np.einsum("cabd,ai,bj,dk->cijk", F3, g1, g1, g1))
    return h1, sym(h2), sym(h3)


def poly_eval(F, u):
    F1, F2, F3 = F
    u = np.asarray(u)
    return F1 @ u + np.einsum("cab,a,b->c", F2, u, u) + np.einsum("cabd,a,b,d->c", F3, u, u, u)


def _mp_mul(A, B):
    """Product of matrix polynomials [M0, M1, M2] (matrix indices first, then variables)."""
    return [A[0] @ B[0],
            np.einsum("rmj,mc->rcj", A[1], B[0]) + np.einsum("rm,mcj->rcj", A[0], B[1]),
            np.einsum("rmjk,mc->rcjk", A[2], B[0]) + np.einsum("rm,mcjk->rcjk", A[0], B[2])
            + np.einsum("rmj,mck->rcjk", A[1], B[1])]


def _mp_T(A):
    return [np.swapaxes(a, 0, 1) for a in A]


# ----------------------------------------------------------------------------------------------
# frame, slice and reduced return map
# ----------------------------------------------------------------------------------------------
class Frame:
    """Local slice data at a point x0 of the orbit (see module docstring)."""

    def __init__(self, x0, masses, section=None):
        self.x0 = np.asarray(x0, dtype=float).copy()
        self.masses = np.asarray(masses, dtype=float)
        self.H0, H1, self.H2, self.H3 = hamiltonian_jet(self.x0, self.masses)
        self.L0 = ang_mom(self.x0)
        self.gH, self.gL = H1, grad_ang_mom(self.x0)
        self.X, self.xi = JC @ self.gH, JC @ self.gL
        n4 = np.column_stack([self.gH, self.gL, self.X, self.xi])
        if np.linalg.matrix_rank(n4, tol=1e-9 * np.linalg.norm(n4)) < 4:
            raise RuntimeError("X, xi, grad H, grad L are dependent (relative equilibrium?)")
        q, _ = np.linalg.qr(n4)
        proj = np.eye(8) - q @ q.T                     # projector onto span(n4)^perp (J-invariant)
        e1 = proj[:, int(np.argmax(np.linalg.norm(proj, axis=0)))]
        e1 = e1 / np.linalg.norm(e1)
        f1 = JC.T @ e1
        proj2 = proj - np.outer(e1, e1) - np.outer(f1, f1)
        e2 = proj2[:, int(np.argmax(np.linalg.norm(proj2, axis=0)))]
        e2 = e2 / np.linalg.norm(e2)
        f2 = JC.T @ e2
        W0 = np.column_stack([e1, e2, f1, f2])
        ker = np.column_stack([self.X, self.xi])
        if section is None:
            self.E = np.vstack([self.X, self.xi])      # section covectors a, b
        else:
            self.E = np.vstack([np.asarray(section[0], float), np.asarray(section[1], float)])
        m2 = self.E @ ker
        if abs(np.linalg.det(m2)) < 1e-10 * np.linalg.norm(m2) ** 2:
            raise RuntimeError("section is not transverse to the symmetry directions")
        shear = ker @ np.linalg.solve(m2, self.E)      # removes the a, b components along X, xi
        self.W = W0 - shear @ W0
        g = np.column_stack([self.gH, self.gL])
        self.N = g - shear @ g
        self.JS = self.W.T @ JC @ self.W
        self.Pi = np.linalg.inv(np.column_stack([self.W, self.N, ker]))[:4]
        self.MN = g.T @ self.N                         # d(H, L)/dc at c = 0
        self.default_section = section is None

    # -- slice x(s) = x0 + W s + N c(s) -----------------------------------------------------
    def slice_tensors(self):
        """(x1, x2, x3): Taylor tensors of s -> x(s) - x0, with H and L constant to degree 3."""
        B = (np.vstack([self.gH, self.gL]), np.stack([self.H2, L2MAT / 2.0]),
             np.stack([self.H3, np.zeros((8, 8, 8))]))
        x1, x2, x3 = self.W.copy(), np.zeros((8, 4, 4)), np.zeros((8, 4, 4, 4))
        for _ in range(4):
            _, b2, b3 = compose(B, (x1, x2, x3))
            x2 = x2 - np.einsum("ac,cij->aij", self.N, np.linalg.solve(self.MN, b2.reshape(2, -1)).reshape(2, 4, 4))
            x3 = x3 - np.einsum("ac,cijk->aijk", self.N,
                                np.linalg.solve(self.MN, b3.reshape(2, -1)).reshape(2, 4, 4, 4))
        b1, b2, b3 = compose(B, (x1, x2, x3))
        resid = max(float(np.abs(b).max()) for b in (b1, b2, b3))
        return (x1, x2, x3), resid

    def slice_point(self, s):
        """Exact point of the slice with coordinates s (H and L restored by Newton)."""
        x = self.x0 + self.W @ np.asarray(s, dtype=float)
        for _ in range(20):
            r = np.array([hamiltonian(x, self.masses) - self.H0, ang_mom(x) - self.L0])
            if np.abs(r).max() < 4e-16 * (1.0 + abs(self.H0) + abs(self.L0)):
                break
            gH = hamiltonian_jet(x, self.masses)[1]
            jac = np.vstack([gH, grad_ang_mom(x)]) @ self.N
            x = x - self.N @ np.linalg.solve(jac, r)
        return x

    def coords(self, x):
        return self.Pi @ (np.asarray(x) - self.x0)


def land(frame, x_start, T, theta, tol=1e-18, max_iter=12):
    """Follow the flow from x_start for a time near T, rotate back by an angle near theta, and
    land on the section of `frame`. Returns (y, t, phi): the landing point, the return time and
    the rotation angle actually used."""
    ta, _ = _integrator(0, tol, False)
    ta.time = 0.0
    ta.pars[:] = _pars(frame.masses, T)
    ta.state[:] = x_start
    ta.propagate_until(1.0)
    t, phi = 0.0, 0.0
    y = rot8(-theta) @ ta.state
    scale = 1.0 + float(np.abs(frame.x0).max())
    for _ in range(max_iter):
        e = frame.E @ (y - frame.x0)
        K = frame.E @ np.column_stack([vector_field(y, frame.masses), -GROT @ y])
        dt, dphi = np.linalg.solve(K, -e)
        t, phi = t + dt, phi + dphi
        ta.propagate_until(1.0 + t / T)
        y = rot8(-theta - phi) @ ta.state
        if abs(dt) + abs(dphi) < 1e-15 * scale:
            break
    if not np.all(np.isfinite(y)):
        raise RuntimeError("landing failed")
    return y, T + t, theta + phi


class ReducedMap:
    """The exact (numerically integrated) reduced return map s -> P(s) on a frame."""

    def __init__(self, frame, T, theta, tol=1e-18):
        self.frame, self.T, self.theta, self.tol = frame, float(T), float(theta), tol

    def __call__(self, s):
        y, _, _ = land(self.frame, self.frame.slice_point(s), self.T, self.theta, self.tol)
        return self.frame.coords(y)


def relative_closure(x0, masses, T, theta=None, tol=1e-18):
    """Best rotation angle between Phi_T(x0) and x0 (Procrustes) and the mismatch after rotating
    back. If theta is given it is used instead of the best angle."""
    xT = flow(x0, masses, T, tol)
    if theta is None:
        num = sum(x0[2 * i] * xT[2 * i + 1] - x0[2 * i + 1] * xT[2 * i] for i in range(4))
        den = sum(x0[2 * i] * xT[2 * i] + x0[2 * i + 1] * xT[2 * i + 1] for i in range(4))
        theta = math.atan2(num, den)
    return theta, float(np.abs(rot8(-theta) @ xT - x0).max())


def refine(x0, masses, T, theta, tol=1e-18, max_iter=8, max_shift=1e-3, section=None):
    """Newton refinement of the periodic orbit as a fixed point of the reduced return map on its
    own level (H0, L0). Returns (x0, T, theta, info). The step is refused (and the input
    returned) if it would move the point by more than max_shift (relative), which happens when a
    multiplier is too close to 1 for the fixed point to be isolated numerically."""
    x = np.asarray(x0, dtype=float).copy()
    info = {"iterations": 0, "residual_in": None, "residual_out": None, "shift": 0.0, "refused": False}
    scale = 1.0 + float(np.abs(x).max())
    best = None
    for it in range(max_iter + 1):
        fr = Frame(x, masses, section)
        y, Tn, thn = land(fr, x, T, theta, tol)
        r = fr.coords(y)
        res = float(np.abs(r).max())
        if it == 0:
            info["residual_in"] = res
        if best is None or res < best[0]:
            best = (res, x.copy(), Tn, thn)
        elif res >= best[0]:
            break                                     # no further improvement
        if res < 2e-15 * scale or it == max_iter:
            break
        xT, F1, _, _, _ = flow_jet(x, masses, Tn, order=1, tol=tol, with_T=False)
        A = fr.Pi @ rot8(-thn) @ F1 @ fr.W
        try:
            ds = np.linalg.solve(np.eye(4) - A, r)
        except np.linalg.LinAlgError:
            info["refused"] = True
            break
        if not np.all(np.isfinite(ds)) or np.abs(ds).max() > max_shift * scale:
            info["refused"] = True
            break
        x = fr.slice_point(ds)
        T, theta = Tn, thn
        info["iterations"] = it + 1
    res, xb, Tb, thb = best
    info["residual_out"] = res
    info["shift"] = float(np.abs(xb - np.asarray(x0, dtype=float)).max())
    return xb, Tb, thb, info


def reduced_map_jet(frame, T, theta, tol=1e-18):
    """Order-3 Taylor expansion of the reduced return map at the frame's base point.

    Returns a dict with the tensors P1 (4x4), P2 (4x4x4), P3 (4x4x4x4) (P(s) = P1 s + P2 ss +
    P3 sss + O(s^4)), the constant residual, the return-time and rotation tensors, and the
    symplecticity defects at degrees 0, 1, 2 of DP^T omega(P) DP - omega."""
    (x1, x2, x3), slice_resid = frame.slice_tensors()
    xT, F1, F2, F3, nsteps = flow_jet(frame.x0, frame.masses, T, 3, tol, True)
    # u = (s1..s4, t, phi); inner map u -> (x(s) - x0, t)
    g1 = np.zeros((9, 6)); g2 = np.zeros((9, 6, 6)); g3 = np.zeros((9, 6, 6, 6))
    g1[:8, :4], g2[:8, :4, :4], g3[:8, :4, :4, :4] = x1, x2, x3
    g1[8, 4] = 1.0
    ph1, ph2, ph3 = compose((F1, F2, F3), (g1, g2, g3))
    # rotation R(-theta) exp(-phi G) applied to xT + ph1 u + ph2 uu + ph3 uuu
    R = rot8(-theta)
    G1, G2, G3 = R @ GROT, R @ GROT @ GROT, R @ GROT @ GROT @ GROT
    psi0 = R @ xT - frame.x0
    psi1 = R @ ph1
    psi1[:, 5] += -(G1 @ xT)
    psi2 = np.einsum("ca,aij->cij", R, ph2)
    psi2[:, :, 5] += -(G1 @ ph1)
    psi2[:, 5, 5] += 0.5 * (G2 @ xT)
    psi3 = np.einsum("ca,aijk->cijk", R, ph3)
    psi3[:, :, :, 5] += -np.einsum("ca,aij->cij", G1, ph2)
    psi3[:, :, 5, 5] += 0.5 * (G2 @ ph1)
    psi3[:, 5, 5, 5] += -(G3 @ xT) / 6.0
    psi = (psi1, sym(psi2), sym(psi3))
    # landing: solve E psi(s, t(s), phi(s)) = 0 order by order
    K = frame.E @ psi1[:, 4:6]
    h1 = np.zeros((6, 4)); h2 = np.zeros((6, 4, 4)); h3 = np.zeros((6, 4, 4, 4))
    h1[:4, :4] = np.eye(4)
    for _ in range(4):
        c1, c2, c3 = compose(psi, (h1, h2, h3))
        h1[4:6] -= np.linalg.solve(K, frame.E @ c1)
        h2[4:6] -= np.linalg.solve(K, (frame.E @ c2.reshape(8, -1))).reshape(2, 4, 4)
        h3[4:6] -= np.linalg.solve(K, (frame.E @ c3.reshape(8, -1))).reshape(2, 4, 4, 4)
    c1, c2, c3 = compose(psi, (h1, h2, h3))
    land_resid = max(float(np.abs(frame.E @ c.reshape(8, -1)).max()) for c in (c1, c2, c3))
    P1 = frame.Pi @ c1
    P2 = np.einsum("ca,aij->cij", frame.Pi, c2)
    P3 = np.einsum("ca,aijk->cijk", frame.Pi, c3)
    # symplecticity of the jet with respect to the pulled-back form omega(s) = E(s)^T JC E(s)
    E0, E1, E2 = x1, 2.0 * x2, 3.0 * x3
    Em = [E0, E1, E2]
    Jm = [JC, np.zeros((8, 8, 4)), np.zeros((8, 8, 4, 4))]
    om = _mp_mul(_mp_mul(_mp_T(Em), Jm), Em)
    D = [P1, 2.0 * P2, 3.0 * P3]
    omP = [om[0], np.einsum("ilm,mj->ilj", om[1], P1),
           np.einsum("ilm,mjk->iljk", om[1], P2) + np.einsum("ilmn,mj,nk->iljk", om[2], P1, P1)]
    S = _mp_mul(_mp_mul(_mp_T(D), omP), D)
    S2 = S[2] - om[2]
    S2 = 0.5 * (S2 + np.swapaxes(S2, 2, 3))
    n1, n2, n3 = (float(np.abs(P1).max()), float(np.abs(P2).max()), float(np.abs(P3).max()))
    defects = [float(np.abs(S[0] - om[0]).max()), float(np.abs(S[1] - om[1]).max()), float(np.abs(S2).max())]
    rel = [defects[0] / max(n1 * n1, 1.0), defects[1] / max(n1 * n2, 1e-300),
           defects[2] / max(n1 * n3 + n2 * n2, 1e-300)]
    return {"P1": P1, "P2": P2, "P3": P3, "const_residual": float(np.abs(frame.Pi @ psi0).max()),
            "closure": float(np.abs(psi0).max()), "t_tensors": (h1[4], h2[4], h3[4]),
            "phi_tensors": (h1[5], h2[5], h3[5]), "slice_residual": slice_resid,
            "landing_residual": land_resid, "sympl_defect": defects, "sympl_defect_rel": rel,
            "form_is_constant": bool(np.abs(om[1]).max() + np.abs(om[2]).max() < 1e-9),
            "jet_norms": [n1, n2, n3], "nsteps": nsteps, "JS": frame.JS}


# ----------------------------------------------------------------------------------------------
# linear part, resonances
# ----------------------------------------------------------------------------------------------
def linear_data(P1):
    """Stability indices rho_j = mu_j + 1/mu_j of a 4x4 symplectic matrix from its traces, the
    signed margin of rfi.labels (min(2-|rho_1|, 2-|rho_2|, sqrt(disc)), negative sqrt(-disc) for
    a complex quadruplet), and the stability angles in turns when elliptic."""
    a = float(np.trace(P1))
    b = (a * a - float(np.trace(P1 @ P1))) / 2.0
    disc = a * a - 4.0 * (b - 2.0)
    if disc < 0:
        return {"a": a, "b": b, "disc": disc, "margin": -math.sqrt(-disc), "rho": None, "omega": None}
    sq = math.sqrt(disc)
    rho = sorted([(a + sq) / 2.0, (a - sq) / 2.0], reverse=True)      # larger rho = smaller angle
    margin = min(2.0 - abs(rho[0]), 2.0 - abs(rho[1]), sq)
    om = [math.acos(r / 2.0) / (2 * math.pi) for r in rho] if margin > 0 else None
    if om is not None:
        # eigenvalue angles are better conditioned than arccos near rho = +-2 (error dA instead
        # of dA / sin(2 pi omega)); use them when the eigenvalues are resolved as two unit pairs
        ev = np.linalg.eigvals(P1)
        up = sorted(float(np.angle(e)) / (2 * math.pi) for e in ev if e.imag > 0)
        if len(up) == 2 and max(abs(abs(e) - 1.0) for e in ev) < 1e-6 and \
                max(abs(up[0] - om[0]), abs(up[1] - om[1])) < 1e-6:
            om = up
    return {"a": a, "b": b, "disc": disc, "margin": margin, "rho": rho, "omega": om}


def resonances(omega, max_order=DEFAULT_MAX_ORDER):
    """All integer relations k1 w1 + k2 w2 = k0 with 0 < |k1| + |k2| <= max_order, one of each
    pair +-k (first non-zero component positive). Each entry: k = [k1, k2], k0 (nearest
    integer), order, dist = |k.omega - k0|. Sorted by distance."""
    out = []
    for k1 in range(0, max_order + 1):
        for k2 in range(-max_order, max_order + 1):
            o = abs(k1) + abs(k2)
            if o == 0 or o > max_order or (k1 == 0 and k2 < 0):
                continue
            x = k1 * omega[0] + k2 * omega[1]
            k0 = round(x)
            out.append({"k": [k1, k2], "k0": int(k0), "order": o, "dist": abs(x - k0)})
    out.sort(key=lambda r: r["dist"])
    return out


def min_dist_by_order(res, max_order):
    """delta_q = smallest distance among resonances of order exactly q, q = 1..max_order."""
    d = [math.inf] * (max_order + 1)
    for r in res:
        d[r["order"]] = min(d[r["order"]], r["dist"])
    return d[1:]


def resonance_kind(k, sigma):
    """'single' (one mode only), 'definite' (the resonance conserves a sign-definite combination
    of the unsigned actions: kappa_1 kappa_2 < 0 with kappa_j = k_j sigma_j) or 'indefinite'
    (kappa_1 kappa_2 > 0: no such bound)."""
    if k[0] == 0 or k[1] == 0:
        return "single"
    return "definite" if k[0] * sigma[0] * k[1] * sigma[1] < 0 else "indefinite"


def resonance_action(k, k0, omega, sigma, tau):
    """Smallest total unsigned action sum_j |I_j| at which the normal-form rotation vector
    omega + tau I satisfies k.(omega + tau I) = k0, over admissible signed actions
    (sigma_j I_j >= 0). On a line in the quadrant the minimum is at an axis point, so this is
    min over j of d / (tau k)_j with d = k0 - k.omega, keeping the j whose sign equals sigma_j.
    Returns (action, mode index) or (inf, None)."""
    a = np.asarray(tau, dtype=float).T @ np.asarray(k, dtype=float)
    d = k0 - (k[0] * omega[0] + k[1] * omega[1])
    best, mode = math.inf, None
    for j in range(2):
        if a[j] == 0.0:
            continue
        Ij = d / a[j]
        if Ij * sigma[j] >= 0 and abs(Ij) < best:
            best, mode = abs(Ij), j
    return best, mode


# ----------------------------------------------------------------------------------------------
# Birkhoff normal form of a 4-dimensional symplectic map from its 3-jet
# ----------------------------------------------------------------------------------------------
def _kvec(comp, idx):
    """Integer vector k with Lambda^alpha / Lambda_comp = exp(2 pi i k.omega); index 2m is z_m,
    2m+1 its conjugate."""
    k = [0, 0]
    for i in idx:
        k[i // 2] += 1 if i % 2 == 0 else -1
    k[comp // 2] -= 1 if comp % 2 == 0 else -1
    return k


def _canon(k):
    if k[0] < 0 or (k[0] == 0 and k[1] < 0):
        return (-k[0], -k[1])
    return (k[0], k[1])


def birkhoff(P1, P2, P3, JS=JS_STD):
    """Normal form to order 3 of the map s -> P1 s + P2 ss + P3 sss, which must be symplectic for
    the constant form JS at s = 0 (u^T JS w) and elliptic with simple multipliers.

    Returns a dict: omega (turns, ascending), sigma (Krein signs), mu, V (columns v1, conj v1,
    v2, conj v2), d (2x2 complex resonant coefficients: z_j -> mu_j z_j (1 + sum_l d_jl |z_l|^2)),
    tau (2x2 real), checks (max |Re d|, asymmetry of tau, cond V) and the divisor tables.
    Raises ValueError if the linear part is not elliptic."""
    lin = linear_data(P1)
    if lin["omega"] is None:
        raise ValueError("not elliptic")
    ev, EV = np.linalg.eig(P1)
    up = [i for i in range(4) if ev[i].imag > 0]
    if len(up) != 2:
        raise ValueError("not elliptic")
    up.sort(key=lambda i: np.angle(ev[i]))
    mus, vecs, sig = [], [], []
    for i in up:
        v = EV[:, i]
        om = float(v.real @ JS @ v.imag)
        if om == 0.0:
            raise ValueError("degenerate eigenvector")
        vecs.append(v / math.sqrt(2.0 * abs(om)))
        sig.append(1 if om > 0 else -1)
        mus.append(ev[i])
    V = np.column_stack([vecs[0], vecs[0].conj(), vecs[1], vecs[1].conj()])
    Vi = np.linalg.inv(V)
    lam = np.array([mus[0], np.conj(mus[0]), mus[1], np.conj(mus[1])])
    lin_err = float(np.abs(Vi @ P1 @ V - np.diag(lam)).max())
    B = sym(np.einsum("ca,aij,ik,jl->ckl", Vi, P2, V, V))
    C = sym(np.einsum("ca,aijm,ik,jl,mn->ckln", Vi, P3, V, V, V))
    den2 = lam[None, :, None] * lam[None, None, :] - lam[:, None, None]
    H2 = B / den2
    R = C + 2.0 * sym(np.einsum("jkb,kcd->jbcd", B, H2))
    d = np.zeros((2, 2), dtype=complex)
    for j in range(2):
        for l in range(2):
            mult = 3.0 if l == j else 6.0
            d[j, l] = mult * R[2 * j, 2 * j, 2 * l, 2 * l + 1] / lam[2 * j]
    tau = np.array([[sig[l] * d[j, l].imag / (4 * math.pi ** 2) for l in range(2)] for j in range(2)])
    # divisor and strength tables, by resonance vector
    table = {}

    def note(k, order_term, div, coef, hcoef):
        key = _canon(k)
        t = table.setdefault(key, {"k": list(key), "order": abs(key[0]) + abs(key[1]), "degree": order_term,
                                   "min_divisor": math.inf, "max_coeff": 0.0, "max_h": 0.0})
        t["min_divisor"] = min(t["min_divisor"], div)
        t["max_coeff"] = max(t["max_coeff"], coef)
        t["max_h"] = max(t["max_h"], hcoef)

    for comp in range(4):
        for i in range(4):
            for k in range(i, 4):
                mult = 1.0 if i == k else 2.0
                note(_kvec(comp, (i, k)), 2, abs(den2[comp, i, k]), mult * abs(B[comp, i, k]),
                     mult * abs(H2[comp, i, k]))
        for idx in itertools.combinations_with_replacement(range(4), 3):
            kv = _kvec(comp, idx)
            if kv == [0, 0]:
                continue
            mult = float(len(set(itertools.permutations(idx))))
            dv = abs(lam[idx[0]] * lam[idx[1]] * lam[idx[2]] - lam[comp])
            cf = mult * abs(R[(comp,) + idx])
            note(kv, 3, dv, cf, cf / dv if dv > 0 else math.inf)
    quad = [t for t in table.values() if t["degree"] == 2]
    cub = [t for t in table.values() if t["degree"] == 3]
    tsym = 0.5 * (tau + tau.T)
    return {"omega": [float(np.angle(m) / (2 * math.pi)) for m in mus], "omega_trace": lin["omega"],
            "sigma": sig, "mu": mus, "V": V, "d": d, "tau": tsym, "tau_raw": tau,
            "re_d_max": float(np.abs(d.real).max()), "tau_asym": float(abs(tau[0, 1] - tau[1, 0])),
            "cond_V": float(np.linalg.cond(V)), "lin_err": lin_err,
            "h2_max": max(t["max_h"] for t in quad), "h3_max": max(t["max_h"] for t in cub),
            "min_divisor_quadratic": min(quad, key=lambda t: t["min_divisor"]),
            "min_divisor_cubic": min(cub, key=lambda t: t["min_divisor"]),
            "divisor_table": sorted(table.values(), key=lambda t: t["min_divisor"]),
            "margin": lin["margin"], "rho": lin["rho"]}


def twist_summary(tau, T, H):
    """Determinant, eigenvalues, inertia and conditioning of a twist matrix, raw and scale-free
    (tau_hat = tau * T |H|)."""
    tau = np.asarray(tau, dtype=float)
    ev = np.linalg.eigvalsh(tau)
    det = float(np.linalg.det(tau))
    s = float(T * abs(H))
    amax = float(np.abs(ev).max())
    try:
        inv_norm = 1.0 / float(np.abs(np.linalg.inv(tau)).sum(axis=1).max())
    except np.linalg.LinAlgError:
        inv_norm = 0.0
    return {"det": det, "eig": [float(e) for e in ev], "inertia": [int((ev > 0).sum()), int((ev < 0).sum())],
            "inv_norm_inf": inv_norm, "cond_inv": float(np.abs(ev).min() / amax) if amax > 0 else 0.0,
            "action_unit": s, "tau_hat": (tau * s).tolist(), "det_hat": det * s * s,
            "d_KS_det": 4 * math.pi ** 2 * det}


# ----------------------------------------------------------------------------------------------
# one-call analysis
# ----------------------------------------------------------------------------------------------
def _one_pass(x0, masses, T, theta, tol, section):
    fr = Frame(x0, masses, section)
    jet = reduced_map_jet(fr, T, theta, tol)
    return fr, jet


def analyse(state0, masses, period, relative_rotation=0.0, *, tols=DEFAULT_TOLS, do_refine=True,
            max_order=DEFAULT_MAX_ORDER, res_tol=DEFAULT_RES_TOL, err_tol=DEFAULT_ERR_TOL,
            section=None, start_shift=0.0, reduced_input=False, n_nearest=12, keep_jet=False):
    """Twist matrix and resonance data of one planar periodic orbit. Returns a JSON-serialisable
    dict (plus numpy arrays under "_jet" when keep_jet).

    state0: inertial state (12 numbers: positions body by body, then velocities), or the reduced
    canonical state (8 numbers) when reduced_input. period: T. relative_rotation: theta with
    x(T) = R(+theta) x(0). tols: two integrator tolerances; results come from the last one and
    the differences are reported as error estimates. start_shift: move the starting point along
    the orbit by this fraction of the period first. section: None, or two covectors (a, b) in
    reduced coordinates defining another section through the starting point."""
    masses = [float(m) for m in masses]
    out = {"status": "failed", "masses": masses, "tols": list(tols), "res_tol": res_tol,
           "err_tol": err_tol, "max_order": max_order}
    try:
        x0 = np.asarray(state0, dtype=float) if reduced_input else to_reduced(state0, masses)
        T, theta = float(period), float(relative_rotation)
        if start_shift:
            x0 = flow(x0, masses, start_shift * T, tols[-1])
        out["closure_in"] = relative_closure(x0, masses, T, theta, tols[-1])[1]
        if do_refine:
            x0, T, theta, info = refine(x0, masses, T, theta, tols[-1], section=None)
            out["refine"] = info
        runs = []
        for tol in tols:
            fr, jet = _one_pass(x0, masses, T, theta, tol, section)
            lin = linear_data(jet["P1"])
            runs.append((fr, jet, lin))
        fr, jet, lin = runs[-1]
        out.update({"x0": x0.tolist(), "state0": from_reduced(x0, masses).tolist(), "period": T,
                    "relative_rotation": theta, "energy": fr.H0, "angular_momentum": fr.L0,
                    "closure": jet["closure"], "const_residual": jet["const_residual"],
                    "nsteps": jet["nsteps"], "sympl_defect": jet["sympl_defect"],
                    "sympl_defect_rel": jet["sympl_defect_rel"], "jet_norms": jet["jet_norms"],
                    "slice_residual": jet["slice_residual"], "landing_residual": jet["landing_residual"],
                    "margin": lin["margin"], "rho": lin["rho"],
                    "margin_tol_diff": abs(lin["margin"] - runs[0][2]["margin"])})
        if keep_jet:
            out["_jet"], out["_frame"] = jet, fr
        if lin["omega"] is None:
            out["status"] = "not_elliptic"
            return out
        om = lin["omega"]
        res = resonances(om, max_order)
        low = [r for r in res if r["order"] <= 4]
        om_lo = runs[0][2]["omega"]
        out.update({"omega": om, "omega_tol_diff": (float(np.abs(np.array(om) - np.array(om_lo)).max())
                                                    if om_lo is not None else None),
                    "delta_by_order": min_dist_by_order(res, max_order),
                    "delta4": low[0]["dist"], "delta4_k": low[0]["k"] + [low[0]["k0"]]})
        nf = birkhoff(jet["P1"], jet["P2"], jet["P3"], jet["JS"])
        tau = nf["tau"]
        tnorm = float(np.abs(tau).max())
        ts = twist_summary(tau, T, fr.H0)
        tol_diff = det_tol = float("nan")
        if len(runs) > 1:
            try:        # the same normal form from the looser tolerance: an error estimate
                j0 = runs[0][1]
                tau_lo = birkhoff(j0["P1"], j0["P2"], j0["P3"], j0["JS"])["tau"]
                tol_diff = float(np.abs(tau - tau_lo).max())
                det_tol = abs(ts["det"] - float(np.linalg.det(tau_lo)))
            except ValueError:
                tol_diff = det_tol = math.inf
        err_abs = max(tol_diff if tol_diff == tol_diff else 0.0, nf["tau_asym"],
                      nf["re_d_max"] / (4 * math.pi ** 2))
        sig = nf["sigma"]
        for r in res:
            r["kind"] = resonance_kind(r["k"], sig)
            a, mode = resonance_action(r["k"], r["k0"], om, sig, tau)
            r["action"] = a if math.isfinite(a) else None
            r["action_mode"] = mode
            kv = np.array(r["k"], dtype=float)
            r["ktk"] = float(kv @ tau @ kv)
        modes = fr.W @ nf["V"][:, [0, 2]]                         # reduced-space mode vectors
        modes12 = [from_reduced_tangent(modes[:, j], masses) for j in range(2)]
        payload = {
            "sigma": sig, "tau": tau.tolist(), "det_tau": ts["det"], "tau_eig": ts["eig"],
            "tau_inertia": ts["inertia"], "tau_inv_norm_inf": ts["inv_norm_inf"],
            "tau_cond_inv": ts["cond_inv"], "action_unit": ts["action_unit"], "tau_hat": ts["tau_hat"],
            "det_tau_hat": ts["det_hat"], "d_KS": (-2 * math.pi * np.diag(sig) @ tau @ np.diag(sig)).tolist(),
            "det_d_KS": ts["d_KS_det"],
            "d": [[[float(z.real), float(z.imag)] for z in row] for row in nf["d"]],
            "tau_err_abs": err_abs, "tau_err_rel": err_abs / tnorm if tnorm > 0 else math.inf,
            "tau_tol_diff": tol_diff, "det_tol_diff": det_tol, "tau_asym": nf["tau_asym"],
            "re_d_max": nf["re_d_max"], "cond_V": nf["cond_V"], "h2_max": nf["h2_max"], "h3_max": nf["h3_max"],
            "min_divisor_quadratic": nf["min_divisor_quadratic"], "min_divisor_cubic": nf["min_divisor_cubic"],
            "divisor_table": nf["divisor_table"][:10],
            "mode_vectors_inertial": [[[float(z.real), float(z.imag)] for z in v] for v in modes12],
        }
        out["resonances"] = res[:n_nearest]
        payload["resonance_actions"] = _resonance_action_summary(res, ts["action_unit"], max_order)
        if keep_jet:
            out["_nf"] = nf
        # the determinant of a 2x2 matrix with entries known to err_abs
        det_err = err_abs * 2.0 * tnorm
        payload["det_err_est"] = max(det_err, det_tol if det_tol == det_tol else 0.0)
        out.update(payload)
        out["status"] = "ok"
        return apply_thresholds(out, res_tol, err_tol)
    except ValueError as exc:
        out["status"] = "not_elliptic" if "elliptic" in str(exc) else "failed"
        out["error"] = repr(exc)[:300]
        return out
    except Exception as exc:  # noqa: BLE001
        out["error"] = repr(exc)[:300]
        return out


DEFAULT_SHIFTS = (0.0, 0.19, 0.43, 0.71)


def analyse_multi(state0, masses, period, relative_rotation=0.0, *, shifts=DEFAULT_SHIFTS,
                  res_tol=DEFAULT_RES_TOL, err_tol=DEFAULT_ERR_TOL, **kw):
    """`analyse` from several starting points on the orbit (fractions of the period), keeping the
    best-conditioned run. The twist matrix does not depend on the starting point, so the
    disagreement between the two best-conditioned runs measures the error directly; it replaces
    the internal estimate when it is larger (the internal value is kept as
    "tau_err_rel_internal"). Costs len(shifts) times `analyse`. The numerical conditioning of
    the jet depends on where the orbit is cut, so this recovers some orbits that one run reports
    as "ill_conditioned". Field "multi" records every run."""
    kw.pop("start_shift", None)
    runs = [analyse(state0, masses, period, relative_rotation, start_shift=sh, res_tol=0.0,
                    err_tol=math.inf, **kw) for sh in shifts]
    good = sorted((r for r in runs if r["status"] == "ok"), key=lambda r: r["tau_err_rel"])
    multi = {"shifts": list(shifts), "statuses": [r["status"] for r in runs],
             "estimates": [r.get("tau_err_rel") for r in runs],
             "det_tau_hat": [r.get("det_tau_hat") for r in runs], "n_ok": len(good), "spread_rel": None}
    if not good:
        out = runs[0]
        out["multi"] = multi
        return apply_thresholds(out, res_tol, err_tol)
    best = good[0]
    multi["chosen_shift"] = shifts[[id(r) for r in runs].index(id(best))]
    best["tau_err_rel_internal"] = best["tau_err_rel"]
    if len(good) > 1:
        a, b = np.array(best["tau"]), np.array(good[1]["tau"])
        multi["spread_rel"] = float(np.abs(a - b).max() / np.abs(a).max())
        multi["sigma_equal"] = best["sigma"] == good[1]["sigma"]
        if multi["spread_rel"] > best["tau_err_rel"]:
            tnorm = float(np.abs(a).max())
            best["tau_err_rel"] = multi["spread_rel"]
            best["tau_err_abs"] = multi["spread_rel"] * tnorm
            best["det_err_est"] = max(best["det_err_est"], 2.0 * tnorm * best["tau_err_abs"])
    else:
        best["tau_err_rel"] = math.inf          # a single usable run cannot be cross-checked
    best["multi"] = multi
    return apply_thresholds(best, res_tol, err_tol)


def jsonable(o):
    """Recursively convert numpy scalars and arrays to plain Python (keys starting with '_' are
    dropped), non-finite floats to None."""
    if isinstance(o, dict):
        return {k: jsonable(v) for k, v in o.items() if not str(k).startswith("_")}
    if isinstance(o, (list, tuple)):
        return [jsonable(v) for v in o]
    if isinstance(o, np.ndarray):
        return jsonable(o.tolist())
    if isinstance(o, (bool, np.bool_)):
        return bool(o)
    if isinstance(o, (int, np.integer)):
        return int(o)
    if isinstance(o, (float, np.floating)):
        return float(o) if math.isfinite(o) else None
    if isinstance(o, (complex, np.complexfloating)):
        return [float(o.real), float(o.imag)]
    return o


TWIST_FIELDS = ("sigma", "tau", "det_tau", "tau_eig", "tau_inertia", "tau_inv_norm_inf", "tau_cond_inv",
                "action_unit", "tau_hat", "det_tau_hat", "d_KS", "det_d_KS", "d", "tau_err_abs", "tau_err_rel",
                "tau_tol_diff", "det_tol_diff", "tau_asym", "re_d_max", "cond_V", "h2_max", "h3_max",
                "min_divisor_quadratic", "min_divisor_cubic", "divisor_table", "mode_vectors_inertial",
                "resonance_actions", "det_err_est")


def apply_thresholds(out, res_tol=DEFAULT_RES_TOL, err_tol=DEFAULT_ERR_TOL):
    """Final status of a computed result (in place). A result whose status is "ok" is demoted to
    "near_resonance" when the nearest resonance of order <= 4 is closer than res_tol, or to
    "ill_conditioned" when the relative error estimate of tau or a relative symplecticity defect
    of the jet exceeds err_tol. In both cases the twist fields are moved under "unreliable" and
    set to None, so that they cannot be used by accident. Idempotent for tighter thresholds."""
    out["res_tol"], out["err_tol"] = res_tol, err_tol
    if out.get("status") != "ok":
        return out
    status = "ok"
    if out["delta4"] < res_tol:
        status = "near_resonance"
    elif out["tau_err_rel"] > err_tol or max(out["sympl_defect_rel"]) > err_tol:
        status = "ill_conditioned"
    if status != "ok":
        out["unreliable"] = {k: out.get(k) for k in TWIST_FIELDS}
        out["unreliable"]["resonances"] = out.get("resonances")
        for k in TWIST_FIELDS:
            out[k] = None
        out["resonances"] = [{k: v for k, v in r.items() if k not in ("action", "action_mode", "ktk")}
                             for r in out.get("resonances") or []]
        out["status"] = status
    return out


def _resonance_action_summary(res, action_unit, max_order):
    """For q = 1..max_order: the smallest admissible action (and the scale-free value, divided by
    T |H|) at which a resonance of order <= q is reached by the normal-form frequency map."""
    out = []
    for q in range(1, max_order + 1):
        cands = [r for r in res if r["order"] <= q and r.get("action") is not None]
        if not cands:
            out.append({"q": q, "action": None, "action_hat": None, "k": None})
            continue
        b = min(cands, key=lambda r: r["action"])
        out.append({"q": q, "action": b["action"], "action_hat": b["action"] / action_unit,
                    "k": b["k"] + [b["k0"]], "mode": b["action_mode"], "kind": b["kind"]})
    return out


def from_reduced_tangent(dx, masses):
    """Tangent vector in reduced coordinates -> inertial (positions, velocities), centre of mass
    fixed. Linear, so it applies to complex mode vectors."""
    m = np.asarray(masses, dtype=float)
    dQ1, dQ2, dP1, dP2 = dx[0:2], dx[2:4], dx[4:6], dx[6:8]
    dr3 = -(m[0] * dQ1 + m[1] * dQ2) / m.sum()
    return np.concatenate([dQ1 + dr3, dQ2 + dr3, dr3, dP1 / m[0], dP2 / m[1], -(dP1 + dP2) / m[2]])


# ----------------------------------------------------------------------------------------------
# graded scores for hypothesis H-graded (definitions in experiments/060_twist_dev/README.md)
# ----------------------------------------------------------------------------------------------
def scores(result, q=DEFAULT_MAX_ORDER, nu=2.0, q_twist=4):
    """Graded scores computed from one `analyse` result. All are "larger = larger predicted
    regular region". Returns None for scores that need the twist when it is not available.

    S0_margin       linear stability margin (baseline of PROTOCOL section 6)
    S1_resdist      min over 0 < |k| <= q of |k|^nu * dist(k.omega, Z) (distance to resonance
                    weighted by order; no strength, no twist: second baseline)
    S2_twist_reach  min over |k| <= q_twist of A_k / (T |H|): scale-free action at which the
                    normal-form frequency map first reaches a resonance of order <= q_twist
    S3_nf_radius    2 pi min(1 / h2_max^2, 1 / h3_max) / (T |H|): scale-free action at which the
                    normalising transformation stops being near the identity (distance divided
                    by strength for the resonances of order <= 4)
    S4_combined     min(S2_twist_reach, S3_nf_radius)
    S5_twist_cond   |smaller eigenvalue of tau| / |larger eigenvalue of tau|"""
    out = {"S0_margin": result.get("margin"), "S1_resdist": None, "S2_twist_reach": None,
           "S3_nf_radius": None, "S4_combined": None, "S5_twist_cond": None}
    om = result.get("omega")
    if om is None:
        return out
    out["S1_resdist"] = min(r["order"] ** nu * r["dist"] for r in resonances(om, q))
    if result.get("status") != "ok":
        return out
    tau, sig, unit = np.array(result["tau"]), result["sigma"], result["action_unit"]
    acts = [resonance_action(r["k"], r["k0"], om, sig, tau)[0] for r in resonances(om, q_twist)]
    s2 = min(acts) / unit
    s3 = 2 * math.pi * min(1.0 / result["h2_max"] ** 2, 1.0 / result["h3_max"]) / unit
    out.update({"S2_twist_reach": s2 if math.isfinite(s2) else None, "S3_nf_radius": s3,
                "S4_combined": min(s2, s3), "S5_twist_cond": result["tau_cond_inv"]})
    return out


# ----------------------------------------------------------------------------------------------
# independent check of the twist: frequency analysis of the exact return map
# ----------------------------------------------------------------------------------------------
def _peak_frequency(z, f0, halfwidth=None):
    """Dominant frequency (turns per iterate) of a complex series within halfwidth of f0 (default
    2 / n): Hann window, coarse scan and bounded refinement. After notes/03_support/eight_fma.py
    (naff1)."""
    from scipy.optimize import minimize_scalar
    n = len(z)
    k = np.arange(n)
    w = 1.0 - np.cos(2 * np.pi * (k + 0.5) / n)
    hw = max(2.0 / n, halfwidth or 0.0)

    def amp(f):
        return -abs(np.sum(z * w * np.exp(-2j * np.pi * f * k)))
    npts = 2 * int(math.ceil(hw * n * 10)) + 1
    fs = f0 + np.linspace(-hw, hw, npts)
    i = int(np.argmin([amp(f) for f in fs]))
    i = min(max(i, 1), npts - 2)
    return float(minimize_scalar(amp, bounds=(fs[i - 1], fs[i + 1]), method="bounded",
                                 options={"xatol": 1e-16}).x)


def frequency_check(result, amplitudes, n_iter=1024, tol=1e-18, iterate=None):
    """Iterate a map from z = amplitudes (complex normal-mode amplitudes, linear coordinates) and
    compare the measured rotation numbers with omega + tau I, I_l = 2 pi sigma_l <|z_l|^2>.
    `result` must come from analyse(..., keep_jet=True). `iterate` defaults to the exact reduced
    return map. Returns measured shifts and predictions (turns per return)."""
    nf, fr = result["_nf"], result["_frame"]
    V = nf["V"]
    Vi = np.linalg.inv(V)
    if iterate is None:
        iterate = ReducedMap(fr, result["period"], result["relative_rotation"], tol)
    s = 2.0 * (V[:, 0] * amplitudes[0] + V[:, 2] * amplitudes[1]).real
    Z = np.zeros((n_iter, 2), dtype=complex)
    for i in range(n_iter):
        u = Vi @ s
        Z[i] = (u[0], u[2])
        s = iterate(s)
    om, sig = result["omega"], result["sigma"]
    I = np.array([2 * math.pi * sig[j] * float(np.mean(np.abs(Z[:, j]) ** 2)) for j in range(2)])
    pred = np.array(result["tau"]) @ I
    meas = [(_peak_frequency(Z[:, j], om[j], 4.0 * abs(pred[j])) - om[j]) if abs(amplitudes[j]) > 0 else None
            for j in range(2)]
    return {"I": I.tolist(), "predicted_shift": pred.tolist(), "measured_shift": meas,
            "rel_diff": [abs(meas[j] - pred[j]) / abs(pred[j]) if meas[j] is not None and pred[j] != 0 else None
                         for j in range(2)]}


# ----------------------------------------------------------------------------------------------
# synthetic maps with known answers (used by tests/test_normal_form.py and experiment 060)
# ----------------------------------------------------------------------------------------------
def _shear_q(coef2, coef3, sign=1.0):
    """Jet of the symplectic shear (q, p) -> (q, p + sign * grad U(q)), U = cubic + quartic form
    given by symmetric tensors coef2 (2x2x2, the gradient's quadratic part) and coef3 (2x2x2x2).
    Coordinates y = (q1, q2, p1, p2)."""
    c1, c2, c3 = np.eye(4), np.zeros((4, 4, 4)), np.zeros((4, 4, 4, 4))
    c2[2:, :2, :2] = sign * coef2
    c3[2:, :2, :2, :2] = sign * coef3
    return c1, c2, c3


def _shear_p(coef2, sign=1.0):
    """Jet of (q, p) -> (q + sign * grad K(p), p), K a cubic form."""
    c1, c2, c3 = np.eye(4), np.zeros((4, 4, 4)), np.zeros((4, 4, 4, 4))
    c2[:2, 2:, 2:] = sign * coef2
    return c1, c2, c3


def _random_symmetric(rng, rank, scale):
    return scale * sym_all(rng.standard_normal((2,) * rank))


def sym_all(t):
    out = np.zeros_like(t)
    for perm in itertools.permutations(range(t.ndim)):
        out = out + t.transpose(perm)
    return out / math.factorial(t.ndim)


def twist_map_jet(omega, sigma, tau):
    """3-jet at the origin of the integrable twist map with stability angles omega (turns), Krein
    signs sigma and twist matrix tau (convention of this module), in y = (q1, q2, p1, p2) with
    the standard form JS_STD: each plane (q_j, p_j) is turned clockwise by the angle
    a_j + sum_l c_jl J_l, J_l = (q_l^2 + p_l^2) / 2, a_j = 2 pi sigma_j omega_j,
    c = 4 pi^2 diag(sigma) tau diag(sigma). It is the time-one map of h = a.J + J^T c J / 2."""
    sg = np.asarray(sigma, dtype=float)
    a = 2 * math.pi * sg * np.asarray(omega, dtype=float)
    c = 4 * math.pi ** 2 * np.diag(sg) @ np.asarray(tau, dtype=float) @ np.diag(sg)
    R = np.zeros((4, 4))
    N3 = np.zeros((4, 4, 4, 4))
    for j in range(2):
        cj, sj = math.cos(a[j]), math.sin(a[j])
        R[j, j], R[j, 2 + j], R[2 + j, j], R[2 + j, 2 + j] = cj, sj, -sj, cj
    for j in range(2):
        S = np.zeros((4, 4))
        S[j, 2 + j], S[2 + j, j] = 1.0, -1.0           # (q_j, p_j) -> (p_j, -q_j)
        RS = R @ S
        for l in range(2):
            D = np.zeros((4, 4))
            D[l, l] = D[2 + l, 2 + l] = 0.5            # J_l = y^T D y
            N3 += c[j, l] * np.einsum("ca,bd->cabd", RS, D)
    return R, np.zeros((4, 4, 4)), sym(N3)


def synthetic_map_jet(omega, sigma, tau, seed=0, strength=0.3):
    """3-jet of P = S o C o N o C^-1 o S^-1: N the twist map above, C a composition of two
    polynomial symplectic shears with random coefficients, S a random linear symplectic map. P is
    symplectic for JS_STD and its Birkhoff invariants are (omega, sigma, tau) by construction."""
    from scipy.linalg import expm
    rng = np.random.default_rng(seed)
    u2, u3, k2 = (_random_symmetric(rng, 3, strength), _random_symmetric(rng, 4, strength),
                  _random_symmetric(rng, 3, strength))
    A = rng.standard_normal((4, 4))
    S = expm(JS_STD @ (0.25 * strength * (A + A.T)))
    Si = np.linalg.inv(S)
    z2, z3 = np.zeros((4, 4, 4)), np.zeros((4, 4, 4, 4))
    chain = [(Si, z2, z3), _shear_p(k2, -1.0), _shear_q(u2, u3, -1.0), twist_map_jet(omega, sigma, tau),
             _shear_q(u2, u3, 1.0), _shear_p(k2, 1.0), (S, z2, z3)]
    P = chain[0]
    for nxt in chain[1:]:
        P = compose(nxt, P)
    return P


def henon4_jet(a1, a2, eps=0.0, quartic=0.0):
    """3-jet (exact: the map is a polynomial of degree <= 3) of the 4-dimensional Henon-type map
    (q, p) -> Rot(a1, a2) (q, p + grad U(q)), U = q1^3/3 + q2^3/3 + eps q1 q2^2 + quartic q1^4/4,
    with Rot turning each plane (q_j, p_j) clockwise by a_j. For eps = quartic = 0 it is two
    uncoupled quadratic Henon maps, whose twist is known in closed form (recalled from the
    accelerator-physics literature, Bazzani et al., not re-read; confirmed numerically here):
    rotation angle = a + Omega2 (q^2 + p^2), Omega2 = -(3 cot(a/2) + cot(3a/2)) / 16, i.e.
    tau_jj = Omega2(a_j) / (2 pi^2) in this module's convention. Returns (P1, P2, P3)."""
    u2 = np.zeros((2, 2, 2)); u3 = np.zeros((2, 2, 2, 2))
    u2[0, 0, 0] = 1.0; u2[1, 1, 1] = 1.0
    u2[0, 1, 1] = eps; u2[1, 0, 1] = u2[1, 1, 0] = eps        # grad(eps q1 q2^2) = eps (q2^2, 2 q1 q2)
    u3[0, 0, 0, 0] = quartic
    R = twist_map_jet([a1 / (2 * math.pi), a2 / (2 * math.pi)], [1, 1], np.zeros((2, 2)))
    return compose(R, _shear_q(u2, u3, 1.0))


def henon_twist(a):
    """Closed-form twist of the quadratic Henon map (see henon4_jet), in this module's units."""
    return -(3.0 / math.tan(a / 2.0) + 1.0 / math.tan(1.5 * a)) / 16.0 / (2 * math.pi ** 2)
