"""Numerical flow helpers for the "benchmarks" source (planar Newtonian three-body, G = 1).

Self-contained on purpose: it does not import the campaign library (src/rfi), so the benchmark
checks are an independent implementation. Needs heyoka + numpy.

State layout (length 12): x1, y1, x2, y2, x3, y3, vx1, vy1, vx2, vy2, vx3, vy3.
Masses are runtime parameters (hy.par[0..2]), so one compiled integrator serves all mass sets.

What is here
------------
propagate, monodromy      flow and first-order variational equations (heyoka Taylor method,
                          hy.var_ode_sys(sys, hy.var_args.vars, order=1)), tolerance 1e-18
                          (double precision: heyoka then works at the rounding-error floor).
energy, angular_momentum  first integrals.
closure                   max-norm of R(-theta) z(T) - z(0).
reduced_monodromy         removes the trivial multipliers (centre of mass, time shift, rotation,
                          energy, angular momentum) by restriction and quotient, leaving the
                          4 x 4 symplectic "essential" map (6 x 6 for a circular relative
                          equilibrium, where time shift and rotation coincide).
classify_sp4              EE / EH / HH / CS class of a 4 x 4 symplectic matrix from its two
                          stability indices rho = mu + 1/mu (no eigenvector computation).
refine_*                  Newton corrections used by generators.py.
"""
from __future__ import annotations

import functools
import math

import numpy as np

TOL = 1e-18
N = 12


# --------------------------------------------------------------------------------------------
# integrators
# --------------------------------------------------------------------------------------------
def _system():
    import heyoka as hy

    q = hy.make_vars(*[f"q{i}" for i in range(6)])
    v = hy.make_vars(*[f"v{i}" for i in range(6)])
    sys = [(q[i], v[i]) for i in range(6)]
    for i in range(3):
        ax = hy.expression(0.0)
        ay = hy.expression(0.0)
        for j in range(3):
            if j == i:
                continue
            dx = q[2 * j] - q[2 * i]
            dy = q[2 * j + 1] - q[2 * i + 1]
            r3 = (dx * dx + dy * dy) ** -1.5
            ax = ax + hy.par[j] * dx * r3
            ay = ay + hy.par[j] * dy * r3
        sys += [(v[2 * i], ax), (v[2 * i + 1], ay)]
    return sys


@functools.lru_cache(maxsize=None)
def _integrator(order: int, tol: float = TOL):
    import heyoka as hy

    sys = _system()
    if order:
        sys = hy.var_ode_sys(sys, hy.var_args.vars, order=order)
    return hy.taylor_adaptive(sys, [0.1 * (i + 1) for i in range(N)], pars=[1.0, 1.0, 1.0],
                              tol=tol, compact_mode=True)


def flatten(q0, v0) -> np.ndarray:
    return np.concatenate([np.asarray(q0, float).ravel(), np.asarray(v0, float).ravel()])


def propagate(masses, z0, t: float, tol: float = TOL) -> np.ndarray:
    """State at time t (t may be negative)."""
    ta = _integrator(0, tol)
    ta.pars[:] = masses
    ta.time = 0.0
    ta.state[:] = z0
    ta.propagate_until(float(t))
    return np.array(ta.state)


def monodromy(masses, z0, t: float, tol: float = TOL):
    """Return (z(t), Phi) with Phi[i, j] = d z_i(t) / d z_j(0), from the variational equations."""
    ta = _integrator(1, tol)
    ta.pars[:] = masses
    ta.time = 0.0
    ta.state[:N] = z0
    ta.state[N:] = np.eye(N).ravel()
    ta.propagate_until(float(t))
    s = np.array(ta.state)
    return s[:N], s[N:].reshape(N, N)


def rhs(masses, z) -> np.ndarray:
    """Vector field f(z) (numpy, independent of heyoka)."""
    q = np.asarray(z[:6], float).reshape(3, 2)
    out = np.empty(N)
    out[:6] = z[6:]
    for i in range(3):
        a = np.zeros(2)
        for j in range(3):
            if j != i:
                d = q[j] - q[i]
                a += masses[j] * d / (d @ d) ** 1.5
        out[6 + 2 * i: 8 + 2 * i] = a
    return out


# --------------------------------------------------------------------------------------------
# integrals, rotations, closure
# --------------------------------------------------------------------------------------------
def energy(masses, z) -> float:
    q = np.asarray(z[:6], float).reshape(3, 2)
    v = np.asarray(z[6:], float).reshape(3, 2)
    kin = 0.5 * sum(masses[i] * (v[i] @ v[i]) for i in range(3))
    pot = -sum(masses[i] * masses[j] / np.linalg.norm(q[i] - q[j])
               for i in range(3) for j in range(i + 1, 3))
    return float(kin + pot)


def angular_momentum(masses, z) -> float:
    q = np.asarray(z[:6], float).reshape(3, 2)
    v = np.asarray(z[6:], float).reshape(3, 2)
    return float(sum(masses[i] * (q[i, 0] * v[i, 1] - q[i, 1] * v[i, 0]) for i in range(3)))


def grad_energy(masses, z) -> np.ndarray:
    f = rhs(masses, z)
    g = np.empty(N)
    for i in range(3):
        g[2 * i: 2 * i + 2] = -masses[i] * f[6 + 2 * i: 8 + 2 * i]   # dE/dq_i = -m_i a_i
        g[6 + 2 * i: 8 + 2 * i] = masses[i] * z[6 + 2 * i: 8 + 2 * i]  # dE/dv_i = m_i v_i
    return g


def grad_angular_momentum(masses, z) -> np.ndarray:
    g = np.empty(N)
    for i in range(3):
        x, y, vx, vy = z[2 * i], z[2 * i + 1], z[6 + 2 * i], z[7 + 2 * i]
        g[2 * i: 2 * i + 2] = masses[i] * np.array([vy, -vx])
        g[6 + 2 * i: 8 + 2 * i] = masses[i] * np.array([-y, x])
    return g


def rot_matrix(theta: float) -> np.ndarray:
    """12 x 12 matrix rotating every position and velocity counter-clockwise by theta."""
    c, s = math.cos(theta), math.sin(theta)
    r = np.array([[c, -s], [s, c]])
    return np.kron(np.eye(6), r)


def rot_generator(z) -> np.ndarray:
    """d/dtheta of rot_matrix(theta) z at theta = 0."""
    return rot_matrix(math.pi / 2) @ np.asarray(z, float)


def closure(z0, zT, theta: float = 0.0):
    """Max-norm of R(-theta) z(T) - z(0), split into position and velocity parts."""
    d = rot_matrix(-theta) @ np.asarray(zT, float) - np.asarray(z0, float)
    return float(np.max(np.abs(d[:6]))), float(np.max(np.abs(d[6:])))


# --------------------------------------------------------------------------------------------
# reduction of the monodromy matrix
# --------------------------------------------------------------------------------------------
def _com_free_basis(masses) -> np.ndarray:
    """Orthonormal basis (12 x 8) of perturbations with zero centre-of-mass shift and zero
    total momentum."""
    c = np.zeros((4, N))
    for i in range(3):
        c[0, 2 * i] = masses[i]
        c[1, 2 * i + 1] = masses[i]
        c[2, 6 + 2 * i] = masses[i]
        c[3, 7 + 2 * i] = masses[i]
    _, _, vt = np.linalg.svd(c)
    return vt[4:].T


def reduced_monodromy(masses, z0, phi, theta: float = 0.0, rank_tol: float = 1e-7):
    """Essential part of the monodromy matrix of a (relative) periodic orbit.

    M = R(-theta) Phi maps perturbations of z(0) to perturbations of z(0) (up to the rotation).
    Steps: (1) restrict to the invariant 8-dimensional subspace of zero centre-of-mass shift
    and zero total momentum; (2) restrict to ker dE and ker dL (left eigen-covectors with
    eigenvalue 1, hence an invariant subspace); (3) quotient by the invariant vectors
    f(z0) (time shift) and G z0 (rotation). The result is the linearised Poincare map on the
    reduced energy/angular-momentum level: 4 x 4 in general. At a circular relative equilibrium
    f(z0) is parallel to G z0 and dE to dL, so only one vector and one covector are removed and
    the result is 6 x 6 (it keeps the semi-simple pair +1, +1 of the homographic family).

    Returns (M_red, info) where info records the dimensions and the invariance defects, which
    measure how well z0 is a (relative) periodic point and Phi its monodromy matrix.
    """
    z0 = np.asarray(z0, float)
    m_full = rot_matrix(-theta) @ phi
    b = _com_free_basis(masses)                      # 12 x 8, orthonormal columns
    m8 = b.T @ m_full @ b
    com_defect = float(np.max(np.abs(m_full @ b - b @ m8)))

    def _span(rows):
        a = np.array(rows)
        u, s, vt = np.linalg.svd(a, full_matrices=False)
        k = int(np.sum(s > rank_tol * s[0]))
        return vt[:k], s

    tvec, s_t = _span([b.T @ rhs(masses, z0), b.T @ rot_generator(z0)])        # k_t x 8
    cvec, s_c = _span([b.T @ grad_energy(masses, z0), b.T @ grad_angular_momentum(masses, z0)])
    # W' = {v : cvec v = 0, tvec v = 0}
    _, _, vt = np.linalg.svd(np.vstack([cvec, tvec]))
    q = vt[len(cvec) + len(tvec):].T                  # 8 x d, orthonormal
    img = m8 @ q
    basis = np.hstack([q, tvec.T])
    coef, *_ = np.linalg.lstsq(basis, img, rcond=None)
    resid = float(np.max(np.abs(basis @ coef - img)))
    m_red = coef[: q.shape[1]]
    info = {
        "reduced_dim": int(q.shape[1]),
        "rank_symmetry_vectors": int(len(tvec)),
        "rank_integral_covectors": int(len(cvec)),
        "com_invariance_defect": com_defect,
        "level_set_invariance_defect": resid,
        "time_shift_eigen_defect": float(np.max(np.abs(m_full @ rhs(masses, z0) - rhs(masses, z0)))),
        "dE_left_eigen_defect": float(np.max(np.abs(grad_energy(masses, z0) @ m_full
                                                      - grad_energy(masses, z0)))),
    }
    return m_red, info


def nontrivial_multipliers(m_red) -> np.ndarray:
    """Eigenvalues of the reduced map; for a 6 x 6 reduced map (circular relative equilibrium)
    the two closest to +1 (homographic pair) are dropped."""
    ev = np.linalg.eigvals(m_red)
    if len(ev) > 4:
        ev = ev[np.argsort(np.abs(ev - 1.0))][len(ev) - 4:]
    return ev


def classify_sp4(m, tol: float = 1e-9):
    """Class of a 4 x 4 symplectic matrix from its characteristic polynomial
    mu^4 - A mu^3 + B mu^2 - A mu + 1, A = tr M, B = (tr^2 M - tr M^2) / 2.
    With rho = mu + 1/mu: rho^2 - A rho + (B - 2) = 0, discriminant D = A^2 - 4 B + 8.
      CS  D < 0                        (complex quadruple off the unit circle)
      EE  D > 0, |rho1| < 2, |rho2| < 2  (all multipliers on the unit circle: spectrally stable)
      EH  D > 0, exactly one |rho| > 2
      HH  D > 0, both |rho| > 2
    Returns (class, dict). 'margin' is the distance to the nearest class boundary in the
    (rho, D) description; values below `tol` (relative) are flagged as 'boundary'.
    """
    m = np.asarray(m, float)
    a = float(np.trace(m))
    b = float(0.5 * (a * a - np.trace(m @ m)))
    return classify_ab(a, b, tol)


def classify_multipliers(mults, tol: float = 1e-9):
    """Same classification from four multipliers (used when the reduced map is 6 x 6)."""
    mu = np.asarray(mults, complex)
    a = float(np.sum(mu).real)
    b = float(sum(mu[i] * mu[j] for i in range(4) for j in range(i + 1, 4)).real)
    return classify_ab(a, b, tol)


def classify_ab(a: float, b: float, tol: float = 1e-9):
    disc = a * a - 4.0 * b + 8.0
    scale = max(1.0, a * a, abs(b))
    out = {"A": a, "B": b, "disc": disc}
    if disc < 0:
        out["rho"] = [complex(a / 2, math.sqrt(-disc) / 2), complex(a / 2, -math.sqrt(-disc) / 2)]
        out["margin"] = -disc / scale
        cls = "CS"
    else:
        s = math.sqrt(disc)
        r1, r2 = (a - s) / 2.0, (a + s) / 2.0
        out["rho"] = [r1, r2]
        n_hyp = int(abs(r1) > 2) + int(abs(r2) > 2)
        cls = ("EE", "EH", "HH")[n_hyp]
        out["margin"] = min(disc / scale, abs(abs(r1) - 2), abs(abs(r2) - 2))
    out["boundary"] = bool(out["margin"] < tol)
    out["spectrally_stable"] = cls == "EE"
    return cls, out


def stability_angles(mults) -> list:
    """For multipliers on the unit circle: the rotation numbers nu in (0, 1/2] with
    mu = exp(+-2 pi i nu), sorted."""
    nus = sorted(abs(math.atan2(m.imag, m.real)) / (2 * math.pi) for m in mults)
    return [nus[0], nus[2]] if len(nus) == 4 else nus


# --------------------------------------------------------------------------------------------
# Newton refinements
# --------------------------------------------------------------------------------------------
def refine_periodic_min_norm(masses, z0, period, embed=None, p0=None, iters=12, verbose=False):
    """Newton iteration for an inertially periodic orbit with the period held FIXED.

    Unknowns p (default: the full state); state z0 = embed(p) (a linear map given as a matrix
    E with z0 = E p). Solves z(T; E p) - E p = 0 by minimum-norm least-squares steps, which
    leaves the symmetry directions (time shift, rotation, translation) untouched.
    Returns (z0, history of closure norms)."""
    e = np.eye(N) if embed is None else np.asarray(embed, float)
    p = np.array(z0 if p0 is None else p0, float)
    hist = []
    for _ in range(iters):
        z = e @ p
        zt, phi = monodromy(masses, z, period)
        res = zt - z
        hist.append(float(np.max(np.abs(res))))
        if verbose:
            print("   newton closure", hist[-1])
        if hist[-1] < 5e-15 or (len(hist) > 2 and hist[-1] >= hist[-2] and hist[-1] < 1e-12):
            break
        jac = (phi - np.eye(N)) @ e
        dp, *_ = np.linalg.lstsq(jac, -res, rcond=1e-9)
        p = p + dp
    return e @ p, hist


def jacobi_to_state(masses, r, rd, big_r, big_rd) -> np.ndarray:
    """Centre-of-mass-frame state from Jacobi vectors r = q2 - q1, R = q3 - com(1, 2)."""
    m1, m2, m3 = masses
    m12, mt = m1 + m2, m1 + m2 + m3
    out = np.empty(N)
    for k, (a, b) in enumerate(((np.asarray(r, float), np.asarray(big_r, float)),
                                (np.asarray(rd, float), np.asarray(big_rd, float)))):
        c12 = -m3 / mt * b
        out[6 * k + 0: 6 * k + 2] = c12 - m2 / m12 * a
        out[6 * k + 2: 6 * k + 4] = c12 + m1 / m12 * a
        out[6 * k + 4: 6 * k + 6] = m12 / mt * b
    return out


def state_to_jacobi(masses, z):
    m1, m2, _ = masses
    q = np.asarray(z[:6], float).reshape(3, 2)
    v = np.asarray(z[6:], float).reshape(3, 2)
    m12 = m1 + m2
    return (q[1] - q[0], v[1] - v[0],
            q[2] - (m1 * q[0] + m2 * q[1]) / m12, v[2] - (m1 * v[0] + m2 * v[1]) / m12)


def refine_symmetric_syzygy(masses, a_in, a_out, u, w, t_half, iters=20, verbose=False):
    """Newton iteration for a symmetric relative periodic orbit of hierarchical type.

    Start (t = 0): all three bodies on the x axis, r = q2 - q1 = (a_in, 0),
    R = q3 - com(1,2) = (a_out, 0), velocities perpendicular to the axis: r' = (0, u),
    R' = (0, w). Unknowns (u, w, t_half); a_in and a_out are held fixed. Conditions at t_half:
    the bodies are collinear again (r x R = 0) with both Jacobi velocities perpendicular to
    their Jacobi vectors (r . r' = 0, R . R' = 0). By the reversing symmetry (reflection in the
    syzygy line combined with time reversal) the orbit then satisfies
    z(2 t_half) = R(theta) z(0) with theta = 2 * (polar angle of R at t_half).
    Returns dict(u, w, t_half, period, theta, residual history)."""
    def cond(zt):
        r, rd, br, brd = state_to_jacobi(masses, zt)
        return np.array([r[0] * br[1] - r[1] * br[0], r @ rd, br @ brd])

    def dstate(du, dw):
        return jacobi_to_state(masses, (0, 0), (0, du), (0, 0), (0, dw))

    hist = []
    for _ in range(iters):
        z0 = jacobi_to_state(masses, (a_in, 0), (0, u), (a_out, 0), (0, w))
        zt, phi = monodromy(masses, z0, t_half)
        g = cond(zt)
        hist.append(float(np.max(np.abs(g))))
        if verbose:
            print("   newton residual", hist[-1])
        if hist[-1] < 2e-15 or (len(hist) > 3 and hist[-1] >= hist[-2] and hist[-1] < 1e-12):
            break
        # numerical gradient of cond w.r.t. the state (cond is quadratic: exact central diff)
        dg = np.empty((3, N))
        for k in range(N):
            e = np.zeros(N)
            e[k] = 1.0
            dg[:, k] = (cond(zt + 0.5 * e) - cond(zt - 0.5 * e))
        jac = np.column_stack([dg @ phi @ dstate(1.0, 0.0), dg @ phi @ dstate(0.0, 1.0),
                               dg @ rhs(masses, zt)])
        d = np.linalg.solve(jac, -g)
        u, w, t_half = u + d[0], w + d[1], t_half + d[2]
    z0 = jacobi_to_state(masses, (a_in, 0), (0, u), (a_out, 0), (0, w))
    zt = propagate(masses, z0, t_half)
    _, _, br, _ = state_to_jacobi(masses, zt)
    theta = 2.0 * math.atan2(br[1], br[0])
    theta = (theta + math.pi) % (2 * math.pi) - math.pi
    return {"u": float(u), "w": float(w), "t_half": float(t_half), "period": float(2 * t_half),
            "theta": float(theta), "history": hist}
