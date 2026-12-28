"""Round 4: the library of the two registered forms of the predicted radius.

STATUS ON 27 DECEMBER 2026: written for the round-4 freeze; not frozen until a freeze manifest
lists this file with its SHA-256. Written by an AI research agent for the coordinator. Not
reviewed by a mathematician or a statistician. No claim of novelty is made.

The definition in words and formulas is RULE_TEXT_ROUND4.md of this folder. That text is meant to
be sufficient by itself; this file is one implementation of it. If the two differ, the difference
is an error that has to be repaired before the freeze, in the text or here.

What it computes, for ONE repeating planar three-body orbit that is linearly stable and whose
twist status is "ok" (terms: RULE_TEXT_ROUND4.md, section 1; steps R4-1 to R4-13: its section 3):

    form R    P_R = min(rho_geo, 1.41 / E_perp)
              rho_geo: every resonance line of order at most 4 of the primitive orbit, with the
              fractions 0.25 (orders 1 and 2), 0.5 (order 3) and 1 (order 4). This is the form
              that round 3 registered, with every constant of round 3, on the text-fixed cloud.
    form V    P_V = min(rho_res, 1.41 / E_perp)   (called PU in the design documents)
              rho_res: the same lines with the sign-definite lines left out, and the fraction
              1/4 for every order.
    both on the text-fixed cloud: 2,048 phases, 1,024 directions per phase, seed 1; and a second
    time on the second cloud (seed 2), which the tolerance rule of the protocol uses.
    comparator rho_S2 (closed form, no cloud).
    flags: "the cap is the smaller radius" (per form), "a sign-definite line carries the level of
    rho_geo", the ill-conditioned flag (per form), and the cases reported apart.
    CPU time of every step.

It reads no file, integrates no neighbour, and uses no measured outcome. Inputs are the fields
`orb` and `twist` of a preparation row and the whole numbers K and m of the primitive orbit.

Entry point for a pipeline: `predict(orb, twist, K, m)`. It returns one flat dict (keys listed in
its text). A radius that is "not a number" (NaN) means "the form gives no value" (an abstention);
+infinity means "no limit found". `predict` raises an exception only when the computation itself
fails (for instance the integrator); the pipeline counts such an orbit as "prediction failed".

Version 1.1 (27 December 2026, amendment 1 of the rule text; LOGBOOK.md entry 27, decision 7).
Changed against version 1.0, and nothing else:
  - K and m have no default. `predict`, `primitive_lines` and `sits_on_a_line` must be handed
    both; a pipeline whose calculations give no agreed value hands over None (case 3).
  - An input that is not a number is not read as one. A number is a whole number or a
    floating-point number; a truth value, a text (also one that reads as a number), None and a
    list in the place of one number are not numbers. An entry of section 2.1 of the text that is
    not a number makes both forms abstain under case 1 (a Krein sign: case 2); a K or an m that
    is not a number, an m that is not a pair, or a value that is not whole makes both forms
    abstain under case 3, with rho_S2 and kappa_exact returned. None of these raises an error.
  - The keys K, m_1 and m_2 of the result hold the whole numbers used; they are None when K and m
    have no usable value (version 1.0 wrote int(K) there, also for K = 2.5).
  - `twist.tau` is read as two rows of two numbers or as one list of the four numbers
    tau_11, tau_12, tau_21, tau_22; any other shape is "the wrong length".
  - A second cloud with a ray without a direction returns no radius of that cloud at all (case 22
    of the text; version 1.0 returned its two base radii).
On a row whose entries are numbers of the stated lengths every returned value is that of 1.0.

Needs: numpy, and the campaign module rfi.dynamics (Taylor integrator of the equations of motion
and of their first-order variational equations).
"""
from __future__ import annotations

import math
import numbers
import os
import pathlib
import sys
import time

os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
sys.dont_write_bytecode = True
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
if os.environ.get("RFI_UNSEAL_LOCKBOX"):
    raise SystemExit("REFUSED: RFI_UNSEAL_LOCKBOX is set. Round 4 opens no sealed subset. Nothing was read.")

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

import numpy as np  # noqa: E402

VERSION = "r4_rule 1.1 (27 December 2026)"

# ------------------------------------------------------------------------------------------------
# the numbers of the definition (RULE_TEXT_ROUND4.md, section 5)
# ------------------------------------------------------------------------------------------------
G = 2048                     # phases, equally spaced in the stretched time
N_FINE = 32768               # equal time steps that define the stretched time
TOL = 1e-18                  # tolerance of the Taylor integrator
N_DIR = 1024                 # directions per phase of the registered cloud
SEED = 1                     # seed of the registered cloud
SEED_SECOND = 2              # seed of the second cloud (tolerance rule of the protocol)
SHARE = 0.5                  # the share that defines a level
SHARE_LOW, SHARE_HIGH = 0.45, 0.55      # the two shares of the ill-conditioned flag and of the carrier
ILL_FACTOR = 1.5             # ill-conditioned: P read at share 0.55 over P read at share 0.45 above this
ORDER_CAP = 4                # resonance lines of order at most 4
F_R = {1: 0.25, 2: 0.25, 3: 0.5, 4: 1.0}       # form R: the fractions of round 3
F_V = {1: 0.25, 2: 0.25, 3: 0.25, 4: 0.25}     # form V: one fraction for every order
C_E = 1.41                   # cap constant of round 3
N_ANGLE = 180                # directions orthogonal to the tangent of the shape curve
TANGENT_FLOOR = 1e-6         # a phase with |t| below this x the largest |t| is a turning point
TURN_MAX = 8                 # more turning points than this: value returned, orbit reported apart
EIG_TOL = 1e-4               # largest admitted distance between a chosen eigenvalue and exp(2 pi i omega_j)
RANK_TOL = 1e-9              # conditions of rank below 8: smallest singular value at most this x the largest
PAIRS = ((0, 1), (0, 2), (1, 2))
_GOLDEN = 0x9E3779B97F4A7C15
_M1, _M2 = 0xBF58476D1CE4E5B9, 0x94D049BB133111EB


# ------------------------------------------------------------------------------------------------
# the fixed sequence of 12-vectors (step R4-6 of the text, points 1 and 2)
# ------------------------------------------------------------------------------------------------
def _mix(c):
    """Three multiply-xor-shift steps on the 64-bit unsigned counter array c (arithmetic modulo
    2^64): the output function of the SplitMix64 generator."""
    with np.errstate(over="ignore"):
        z = c * np.uint64(_GOLDEN)
        z = (z ^ (z >> np.uint64(30))) * np.uint64(_M1)
        z = (z ^ (z >> np.uint64(27))) * np.uint64(_M2)
        return z ^ (z >> np.uint64(31))


def uniforms(phases, n_dir, seed):
    """u(g, k, a) in (0, 1) for the phases g given, k = 0 .. n_dir - 1, a = 0 .. 11.
    counter = seed * 2^40 + g * 2^24 + k * 2^4 + a + 1; u = (floor(z / 2^11) + 1/2) / 2^53.
    The first n directions of a phase are the same for every n_dir >= n."""
    seed, n_dir = int(seed), int(n_dir)
    if not (0 <= seed < 2 ** 24 and 1 <= n_dir <= 2 ** 20):
        raise ValueError("seed must lie in [0, 2^24) and n_dir in [1, 2^20]")
    g = np.asarray(phases, dtype=np.uint64)[:, None, None]
    if g.size and int(g.max()) >= 2 ** 16:
        raise ValueError("phase index must be below 2^16")
    k = np.arange(n_dir, dtype=np.uint64)[None, :, None]
    a = np.arange(12, dtype=np.uint64)[None, None, :]
    c = (np.uint64(seed) << np.uint64(40)) + (g << np.uint64(24)) + (k << np.uint64(4)) + a + np.uint64(1)
    z = _mix(c)
    return ((z >> np.uint64(11)).astype(np.float64) + 0.5) * (1.0 / 9007199254740992.0)


def normals(phases, n_dir, seed):
    """Standard normal 12-vectors n(g, k): array (len(phases), n_dir, 12), from the pairs
    (u_0, u_1), (u_2, u_3), ...: n_2p = sqrt(-2 ln u_2p) cos(2 pi u_2p+1),
    n_2p+1 = sqrt(-2 ln u_2p) sin(2 pi u_2p+1)."""
    u = uniforms(phases, n_dir, seed)
    r = np.sqrt(-2.0 * np.log(u[..., 0::2]))
    t = 2.0 * math.pi * u[..., 1::2]
    out = np.empty_like(u)
    out[..., 0::2] = r * np.cos(t)
    out[..., 1::2] = r * np.sin(t)
    return out


# ------------------------------------------------------------------------------------------------
# one period of the orbit (steps R4-2 to R4-4 of the text)
# ------------------------------------------------------------------------------------------------
def omega_matrix(masses):
    """J, the matrix of Omega(a, b) = sum_b m_b (a_q,b . b_v,b - a_v,b . b_q,b) = a^T J b."""
    w = np.diag(np.repeat(np.asarray(masses, dtype=float), 2))
    z = np.zeros((6, 6))
    return np.block([[z, w], [-w, z]])


def stretch_weight(q):
    """g = (r_12^-2 + r_13^-2 + r_23^-2)^(-3/4); q: (..., 3, 2)."""
    r2 = np.stack([np.sum((q[..., j, :] - q[..., i, :]) ** 2, axis=-1) for i, j in PAIRS], axis=-1)
    return np.sum(1.0 / r2, axis=-1) ** (-0.75)


def phase_fractions(x0, masses, T, tol=TOL):
    """The fractions f_g of the period of the G phases (step R4-2 of the text): the orbit at the
    times T i / N (product first), g_i there, sigma_i by the trapezoid sum of 1 / g, s_i =
    sigma_i / N, the stretched time g s_N / G of phase g, and f_g by linear interpolation of the
    pairs (s_i, i / N)."""
    from rfi import dynamics as dyn
    fine = dyn.propagate(x0, masses, T, 2, grid=T * np.arange(N_FINE + 1) / N_FINE, tol=tol)
    gf = stretch_weight(fine[:, :6].reshape(-1, 3, 2))
    sf = np.concatenate([[0.0], np.cumsum(0.5 * (1.0 / gf[1:] + 1.0 / gf[:-1]))]) / N_FINE
    target = np.arange(G) * sf[-1] / G
    return np.interp(target, sf, np.arange(N_FINE + 1) / N_FINE), float(sf[-1])


def record_modes(M, omega, J):
    """For j = 1, then j = 2: the eigenvector of M whose eigenvalue is nearest exp(2 pi i omega_j)
    among those not yet taken, scaled so that |Omega(Re v, Im v)| = 1/2. Returns (V (2, 12)
    complex, the signs of Omega(Re v_j, Im v_j), the largest distance between a chosen eigenvalue
    and its target)."""
    ev, vec = np.linalg.eig(M)
    used, V, sig, miss = set(), [], [], 0.0
    for j in range(2):
        target = np.exp(2j * np.pi * float(omega[j]))
        i = min((i_ for i_ in range(12) if i_ not in used), key=lambda i_: abs(ev[i_] - target))
        used.add(i)
        miss = max(miss, float(abs(ev[i] - target)))
        v = vec[:, i]
        s = float(v.real @ J @ v.imag)
        if s == 0.0 or not math.isfinite(s):
            raise ArithmeticError("a mode vector with Omega(Re v, Im v) = 0 cannot be scaled")
        V.append(v / math.sqrt(2.0 * abs(s)))
        sig.append(1 if s > 0 else -1)
    return np.array(V), sig, miss


def phase_data(orb, omega, tol=TOL):
    """Everything of one period that the radii need (steps R4-2 to R4-4 of the text).

    orb: field `orb` of a preparation row (masses, state0, period, relative_rotation, ell, u).
    omega: the two stored stability angles. Returns a dict:
        X (G, 12)       state at each phase
        PV (G, 2, 12)   Phi(phase) v_j, complex: mode j carried from the start to the phase
        w (G,)          weight of each phase, proportional to g at its state, sum 1
        f (G,)          fraction of the period of each phase
        sigma           signs of Omega(Re v_j, Im v_j) from the return map of this integration
        eig_miss        largest distance between a chosen eigenvalue and exp(2 pi i omega_j)
        s_total         the stretched length s_N of the period
    """
    from rfi import dynamics as dyn
    masses = np.asarray(orb["masses"], dtype=float)
    x0 = np.asarray(orb["state0"], dtype=float)
    T, theta = float(orb["period"]), float(orb["relative_rotation"])
    f, s_total = phase_fractions(x0, masses, T, tol)
    times = np.concatenate([f, [1.0]])
    tu, inv = np.unique(times, return_inverse=True)
    ta = dyn.integrator(2, 1, 0, tol)
    ta.time = 0.0
    ta.pars[:] = masses
    ta.state[:12] = x0
    ta.state[12:] = np.eye(12).ravel()
    full = np.asarray(ta.propagate_grid(tu * T)[-1])[inv]
    X, Phi = full[:, :12], full[:, 12:].reshape(-1, 12, 12)
    w = stretch_weight(X[:G, :6].reshape(-1, 3, 2))
    w = w / w.sum()
    J = omega_matrix(masses)
    V, sig, miss = record_modes(dyn.rotation_matrix(-theta, 2) @ Phi[G], omega, J)
    PV = np.einsum("gab,jb->gja", Phi[:G], V)
    return {"X": X[:G].copy(), "PV": PV, "w": w, "f": f, "sigma": sig, "eig_miss": miss, "s_total": s_total,
            "masses": masses, "ell": float(orb["ell"]), "u": float(orb["u"]), "T": T, "theta": theta, "V": V}


# ------------------------------------------------------------------------------------------------
# the reduced normal space and its projector (step R4-5 of the text)
# ------------------------------------------------------------------------------------------------
def metric_sqrt(masses, ell, u):
    """The diagonal of W (12,): the scale-free size of a displacement d is |W d|."""
    m = np.asarray(masses, dtype=float)
    wq = np.repeat(m / m.sum(), 2)
    return np.sqrt(np.concatenate([wq / ell ** 2, wq / u ** 2]))


def _acc(q, m):
    a = np.zeros_like(q)
    for i, j in PAIRS:
        d = q[:, j] - q[:, i]
        r3 = np.sum(d * d, axis=-1) ** 1.5
        a[:, i] += m[j] * d / r3[:, None]
        a[:, j] -= m[i] * d / r3[:, None]
    return a


def condition_rows(X, masses, ell, u):
    """A (n, 8, 12): the eight conditions of the reduced normal space in the coordinates
    y = W d, every row divided by its Euclidean length. Rows 0 to 5: centre of mass (2), mean
    velocity (2), gradient of the energy, gradient of the angular momentum, each times W^-1.
    Rows 6 and 7: the flow direction and the rotation direction, each times W."""
    X = np.atleast_2d(np.asarray(X, dtype=float))
    m = np.asarray(masses, dtype=float)
    sg = metric_sqrt(m, ell, u)
    n = len(X)
    q, v = X[:, :6].reshape(n, 3, 2), X[:, 6:].reshape(n, 3, 2)
    a = _acc(q, m)
    A = np.zeros((n, 8, 12))
    for c in range(2):
        A[:, c, c:6:2] = m
        A[:, 2 + c, 6 + c::2] = m
    A[:, 4, :6] = (-m[None, :, None] * a).reshape(n, 6)
    A[:, 4, 6:] = (m[None, :, None] * v).reshape(n, 6)
    A[:, 5, 0:6:2] = m * v[:, :, 1]
    A[:, 5, 1:6:2] = -m * v[:, :, 0]
    A[:, 5, 6::2] = -m * q[:, :, 1]
    A[:, 5, 7::2] = m * q[:, :, 0]
    A[:, :6] /= sg
    A[:, 6, :6], A[:, 6, 6:] = v.reshape(n, 6), a.reshape(n, 6)
    A[:, 7, 0:6:2], A[:, 7, 1:6:2] = -q[:, :, 1], q[:, :, 0]
    A[:, 7, 6::2], A[:, 7, 7::2] = -v[:, :, 1], v[:, :, 0]
    A[:, 6:] *= sg
    return A / np.linalg.norm(A, axis=2)[:, :, None]


def complement(pd):
    """Q (G, 12, 8): orthonormal columns that span the row space of the conditions at each phase
    (reduced QR of A^T); the projector onto the reduced normal space is 1 - Q Q^T. Also the
    smallest ratio, over the phases, of the smallest to the largest singular value of A."""
    A = condition_rows(pd["X"], pd["masses"], pd["ell"], pd["u"])
    sv = np.linalg.svd(A, compute_uv=False)
    Q, _ = np.linalg.qr(A.transpose(0, 2, 1))
    return Q, float((sv[:, -1] / sv[:, 0]).min())


def mode_covectors(pd):
    """qv (G, 2, 12) complex: with y = W d, the amplitude of mode j for the displacement d at
    phase g is y . qv[g, j] (= d^T J Phi_g v_j)."""
    sg = metric_sqrt(pd["masses"], pd["ell"], pd["u"])
    J = omega_matrix(pd["masses"])
    return np.einsum("ab,gjb->gja", J, pd["PV"]) / sg[None, None, :]


def rays(pd, Q, n_dir=N_DIR, seed=SEED, basis=None, chunk=128):
    """Mode squares s (G * n_dir, 2) and ray weights (G * n_dir,), sum 1 (step R4-6 of the text).
    Ray order: phase by phase, inside a phase direction by direction.

    basis None (the definition): y = n - Q Q^T n, the projection of the 12-vector; d = W^-1 y / |y|.
    basis = an array (G, 12, 4) whose columns are, at each phase, an orthonormal basis of the
    reduced normal space in the coordinates y (supplied by a caller, for tests): the same
    projection written in that basis. Mathematically equal; used to measure that the radius does
    not depend on a basis."""
    Gp = len(pd["X"])
    qv = mode_covectors(pd)
    out = np.empty((Gp, int(n_dir), 2))
    for a in range(0, Gp, chunk):
        sl = slice(a, min(a + chunk, Gp))
        nrm = normals(np.arange(sl.start, sl.stop), n_dir, seed)                # (g, n, 12)
        if basis is None:
            y = nrm - (nrm @ Q[sl]) @ Q[sl].transpose(0, 2, 1)
            y /= np.linalg.norm(y, axis=2)[:, :, None]
            p = y @ qv[sl].transpose(0, 2, 1)                                   # (g, n, 2) complex
        else:
            Bt = np.asarray(basis)[sl]
            xi = nrm @ Bt                                                       # (g, n, 4)
            xi /= np.linalg.norm(xi, axis=2)[:, :, None]
            p = xi @ (Bt.transpose(0, 2, 1) @ qv[sl].transpose(0, 2, 1))
        out[sl] = p.real ** 2 + p.imag ** 2
    wt = np.repeat(pd["w"], int(n_dir))
    return out.reshape(-1, 2), wt / wt.sum()


def kappas(pd, Q):
    """kappa_j = sum_g w_g |Pi q_j|^2 / 4 (the phase average of the mean of s_j over the unit
    sphere of the reduced normal space). Closed form, no cloud."""
    qv = mode_covectors(pd)
    pq = qv - (qv @ Q) @ Q.transpose(0, 2, 1)
    n2 = (pq.real ** 2 + pq.imag ** 2).sum(axis=2)
    k = (pd["w"][:, None] * n2).sum(axis=0) / 4.0
    return float(k[0]), float(k[1])


# ------------------------------------------------------------------------------------------------
# resonance lines (step R4-7 of the text)
# ------------------------------------------------------------------------------------------------
def resonance_vectors(cap=ORDER_CAP):
    """The 20 vectors k = (k1, k2) with 0 < |k1| + |k2| <= 4 and the leading non-zero component
    positive, in the order of the text: k1 = 0, 1, ..., 4 and, for each k1, k2 rising."""
    out = []
    for k1 in range(0, cap + 1):
        for k2 in range(-cap, cap + 1):
            o = abs(k1) + abs(k2)
            if o == 0 or o > cap or (k1 == 0 and k2 < 0):
                continue
            out.append((k1, k2))
    return out


def primitive_lines(omega, K, m, cap=ORDER_CAP):
    """The lines of the primitive orbit on both sides of k . omega. List of (k1, k2, n, d, order)
    in the order of the text (step R4-7). K and m are inputs and have no default."""
    K = int(K)
    found = {}
    for k in resonance_vectors(cap):
        order = abs(k[0]) + abs(k[1])
        x = k[0] * omega[0] + k[1] * omega[1]
        r = (-(k[0] * int(m[0]) + k[1] * int(m[1]))) % K
        lo = r + K * math.floor((x - r) / K)
        for n in (lo, lo + K):
            d = n - x
            if d == 0.0:
                continue
            gcd = math.gcd(math.gcd(abs(k[0]), abs(k[1])), abs(n))
            key = (k[0] // gcd, k[1] // gcd, n // gcd)
            if key not in found or order < found[key][4]:
                found[key] = (k[0], k[1], n, d, order)
    return list(found.values())


def sits_on_a_line(omega, K, m, cap=ORDER_CAP):
    """True when k . omega equals an admitted whole number exactly for a vector of order <= cap.
    K and m are inputs and have no default."""
    K = int(K)
    for k in resonance_vectors(cap):
        x = k[0] * omega[0] + k[1] * omega[1]
        r = (-(k[0] * int(m[0]) + k[1] * int(m[1]))) % K
        if (r + K * math.floor((x - r) / K)) - x == 0.0:
            return True
    return False


def line_class(k1, k2, sigma):
    """"single" (k1 = 0 or k2 = 0), "definite" (sigma_1 k_1 sigma_2 k_2 < 0: the sign-definite
    lines, left out by form V) or "indefinite" (sigma_1 k_1 sigma_2 k_2 > 0)."""
    if k1 == 0 or k2 == 0:
        return "single"
    return "indefinite" if int(sigma[0]) * k1 * int(sigma[1]) * k2 > 0 else "definite"


# ------------------------------------------------------------------------------------------------
# levels and radii (steps R4-8 to R4-12 of the text)
# ------------------------------------------------------------------------------------------------
def weighted_levels(values, weights, shares):
    """For each share: the value that rays of weight `share` reach or exceed. Values in decreasing
    order (a sort that keeps the order of equal values); the earliest position at which the
    cumulated weight reaches share x total x (1 - 1e-12). One sort serves every share."""
    v = np.asarray(values, dtype=float)
    order = np.argsort(-v, kind="mergesort")
    cum = np.cumsum(np.asarray(weights, dtype=float)[order])
    out = []
    for share in shares:
        pos = int(np.searchsorted(cum, share * cum[-1] * (1.0 - 1e-12), side="left"))
        out.append(float(v[order[min(pos, len(v) - 1)]]))
    return out


def line_levels(s, sigma, tau, U, lines, frac):
    """Level of every ray: the largest, over the lines, of (g . a) / f_order, with
    a_j = 2 pi sigma_j s_j / U and g = (tau U)^T k / d; and the index of the first line of the
    list that gives it. With no line: level -infinity, index -1."""
    tau_hat = np.asarray(tau, dtype=float) * float(U)
    a = 2.0 * math.pi * s * np.asarray(sigma, dtype=float)[None, :] / float(U)
    level = np.full(len(a), -np.inf)
    which = np.full(len(a), -1, dtype=np.int64)
    for i, (k1, k2, _n, d, order) in enumerate(lines):
        gvec = (tau_hat[0, :] * k1 + tau_hat[1, :] * k2) / d
        val = (a @ gvec) / frac[order]
        better = val > level
        level[better] = val[better]
        which[better] = i
    return level, which


def radius_of_level(lam):
    return 1.0 / math.sqrt(lam) if lam > 0 else math.inf


def shape_hull(pd):
    """The points (h_1, h_2) of step R4-9 of the text, reduced to the vertices of their upper
    convex hull (for amplitudes >= 0 the largest a_1 h_1 + a_2 h_2 over all points is attained at
    one of them). Returns (vertices (P, 2), number of turning points, number of points before
    the reduction)."""
    X, PV, m, ell = pd["X"], pd["PV"], pd["masses"], pd["ell"]
    n = len(X)
    q, v = X[:, :6].reshape(n, 3, 2), X[:, 6:].reshape(n, 3, 2)
    f = np.concatenate([v.reshape(n, 6), _acc(q, m).reshape(n, 6)], axis=1)
    S = np.zeros((n, 3, 12))
    for row, (i, j) in enumerate(PAIRS):
        d = q[:, j] - q[:, i]
        d = d / np.linalg.norm(d, axis=1)[:, None]
        S[:, row, 2 * j:2 * j + 2] = d
        S[:, row, 2 * i:2 * i + 2] = -d
    S /= ell
    tang = np.einsum("gab,gb->ga", S, f)                                    # (G, 3)
    SV = np.einsum("gab,gjb->gja", S, PV)                                   # (G, 2, 3) complex
    tn = np.linalg.norm(tang, axis=1)
    turning = (tn < TANGENT_FLOOR * tn.max()) | (tn == 0.0)
    alpha = math.pi * (np.arange(N_ANGLE) + 0.5) / N_ANGLE
    ca, sa = np.cos(alpha), np.sin(alpha)
    pts = []
    for g in np.nonzero(~turning)[0]:
        t = tang[g] / tn[g]
        b = np.array([1.0, 0.0, 0.0]) if abs(t[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
        e1 = np.cross(t, b)
        e1 /= np.linalg.norm(e1)
        e2 = np.cross(t, e1)
        nv = ca[:, None] * e1[None, :] + sa[:, None] * e2[None, :]
        h = np.abs(nv @ SV[g].T)                                            # (N_ANGLE, 2)
        # keep only the points of this phase that no other point of it exceeds in both coordinates
        o = np.lexsort((-h[:, 1], -h[:, 0]))
        h = h[o]
        run = np.maximum.accumulate(h[:, 1])
        keep = np.ones(len(h), dtype=bool)
        keep[1:] = h[1:, 1] > run[:-1]
        pts.append(h[keep])
    n_points = int((~turning).sum()) * N_ANGLE
    if not pts:
        return np.zeros((0, 2)), int(turning.sum()), n_points
    return _upper_hull(np.concatenate(pts)), int(turning.sum()), n_points


def _upper_hull(points):
    p = np.unique(np.asarray(points, dtype=float), axis=0)
    if len(p) <= 2:
        return p
    hull = []
    for x, y in p:
        while len(hull) >= 2 and ((hull[-1][0] - hull[-2][0]) * (y - hull[-2][1])
                                  - (hull[-1][1] - hull[-2][1]) * (x - hull[-2][0])) >= 0.0:
            hull.pop()
        hull.append((x, y))
    return np.array(hull)


def excursions(s, hull, chunk=200000, brute=False):
    """A of every ray: 2 x the largest sqrt(s_1) h_1 + sqrt(s_2) h_2 over the hull vertices.
    From the vertex of largest h_2 onwards h_1 rises and h_2 falls, and the vertex that is best
    for a ray changes monotonically with the angle atan2(sqrt(s_2), sqrt(s_1)) of the ray: the best
    vertex is found by a search in the sorted edge angles and checked against its two neighbours.
    `brute=True` takes the maximum over all vertices (the same value; the tests compare the two)."""
    amp = np.sqrt(s)
    if brute or len(hull) < 8:
        out = np.empty(len(amp))
        for a in range(0, len(amp), chunk):
            out[a:a + chunk] = (amp[a:a + chunk] @ hull.T).max(axis=1)
        return 2.0 * out
    i0 = int(np.argmax(hull[:, 1]))
    ch = hull[i0:]
    if len(ch) < 2:
        return 2.0 * (amp @ ch[0])
    dx, dy = np.diff(ch[:, 0]), -np.diff(ch[:, 1])
    phi = np.arctan2(dx, dy)                                    # falls along the chain
    th = np.arctan2(amp[:, 1], amp[:, 0])
    idx = len(phi) - np.searchsorted(phi[::-1], th, side="right")
    best = np.full(len(amp), -np.inf)
    for off in (-1, 0, 1):
        j = np.clip(idx + off, 0, len(ch) - 1)
        best = np.maximum(best, amp[:, 0] * ch[j, 0] + amp[:, 1] * ch[j, 1])
    return 2.0 * best


def rho_S2(omega, sigma, tau, kappa_exact, cap=ORDER_CAP):
    """The comparator of rounds 1 and 2 (step R4-11 of the text): sqrt(smallest |d / a| over the
    admissible pairs (k, j) / (2 pi kappa_exact)). NaN when no pair is admissible."""
    tau = np.asarray(tau, dtype=float)
    best = math.inf
    for k in resonance_vectors(cap):
        x = k[0] * omega[0] + k[1] * omega[1]
        d = float(np.round(x)) - x                      # an exact half goes to the even whole number
        for j in (0, 1):
            a = tau[0, j] * k[0] + tau[1, j] * k[1]
            if a == 0.0:
                continue
            action = d / a
            if action * sigma[j] < 0:
                continue
            best = min(best, abs(action))
    if not math.isfinite(best) or not (kappa_exact > 0):
        return math.nan
    return math.sqrt(best / (2.0 * math.pi * kappa_exact))


def _carrier(lev, which, wt, lam_hi, lam_lo, lines, sigma):
    """Among the rays whose level lies between the levels read at the shares 0.55 and 0.45 (both
    ends included): the line that gives the level for the largest weight of rays (the earliest
    line of the list on a tie). Returns (text "k1,k2,n", order, class, weight share) or None."""
    near = (lev >= lam_lo) & (lev <= lam_hi) & (which >= 0)
    if not near.any():
        return None
    cnt = np.bincount(which[near], weights=wt[near], minlength=len(lines))
    i = int(np.argmax(cnt))
    k1, k2, n, _d, order = lines[i]
    return "%d,%d,%d" % (k1, k2, n), int(order), line_class(k1, k2, sigma), float(cnt[i] / cnt.sum())


def form_radius(s, wt, sigma, tau, U, lines, frac, e_levels, c_e=C_E, with_carrier=True):
    """One form on one cloud. lines: the lines counted; frac: fraction per order; e_levels: E_perp
    read at the shares 0.5, 0.45, 0.55 (None when E_perp has no value).
    Returns a dict: rho (base radius), P, cap_binds, infinite, P_share_045, P_share_055,
    conditioning_factor, ill_conditioned, weight_reaching_a_line, carrier (or None)."""
    if lines:
        lev, which = line_levels(s, sigma, tau, U, lines, frac)
        lam, lam45, lam55 = weighted_levels(lev, wt, (SHARE, SHARE_LOW, SHARE_HIGH))
        reach = float(wt[lev > 0].sum())
    else:
        lev = which = None
        lam = lam45 = lam55 = -math.inf
        reach = 0.0
    rho = radius_of_level(lam)
    out = {"rho": rho, "infinite": int(math.isinf(rho)), "weight_reaching_a_line": reach,
           "P": math.nan, "cap_binds": None, "P_share_045": math.nan, "P_share_055": math.nan,
           "conditioning_factor": math.nan, "ill_conditioned": None, "carrier": None}
    if with_carrier and lev is not None and math.isfinite(rho):
        out["carrier"] = _carrier(lev, which, wt, lam45, lam55, lines, sigma)
    if e_levels is None:
        return out
    e, e45, e55 = e_levels
    cap = c_e / e
    out["P"] = min(rho, cap)
    out["cap_binds"] = int(cap < rho)
    out["P_share_045"] = min(radius_of_level(lam45), c_e / e45)
    out["P_share_055"] = min(radius_of_level(lam55), c_e / e55)
    out["conditioning_factor"] = out["P_share_055"] / out["P_share_045"]
    out["ill_conditioned"] = int(out["conditioning_factor"] > ILL_FACTOR)
    return out


def e_perp_levels(s, wt, hull):
    """E_perp read at the shares 0.5, 0.45 and 0.55; None when it is not positive and finite."""
    if hull is None or not len(hull):
        return None
    e = weighted_levels(excursions(s, hull), wt, (SHARE, SHARE_LOW, SHARE_HIGH))
    if not all(math.isfinite(x) and x > 0.0 for x in e):
        return None
    return tuple(e)


# ------------------------------------------------------------------------------------------------
# one orbit
# ------------------------------------------------------------------------------------------------
def is_number(x):
    """True when x is a number: a whole number or a floating-point number (of Python or of numpy).
    A truth value, a text (also one that reads as a number), None and a list are not numbers."""
    return isinstance(x, numbers.Real) and not isinstance(x, (bool, np.bool_))


def is_whole(x):
    """True when x is a number with a whole value (3, 3.0); False for 2.5, NaN, an infinite value
    and everything that is not a number."""
    if not is_number(x):
        return False
    if isinstance(x, numbers.Integral):
        return True
    x = float(x)
    return math.isfinite(x) and x == math.floor(x)


def entries(x):
    """The entries of a list (a list, a tuple or a numpy array), as a list; None when x is not a
    list. A text is not a list and is not taken apart."""
    if isinstance(x, np.ndarray):
        x = x.tolist()
    return list(x) if isinstance(x, (list, tuple)) else None


def tau_entries(tau):
    """The four entries (tau_11, tau_12, tau_21, tau_22) of `twist.tau`, given as two rows of two
    or as one list of four. Returns (list of the entries found, shape usable?); None when `tau`
    is not a list."""
    t = entries(tau)
    if t is None:
        return None
    rows = [entries(r) for r in t]
    if t and all(r is not None for r in rows):
        return [v for r in rows for v in r], len(rows) == 2 and all(len(r) == 2 for r in rows)
    return t, len(t) == 4


MISSING = "an input of the prediction is missing or not a number"
WRONG_LENGTH = "an input of the prediction has the wrong length"


def check_km(K, m):
    """"" when K and m are usable, otherwise the reason of the abstention (section 4.2 of the
    text, case 3): K a whole number of at least 1, m two whole numbers. Whole numbers may be
    given as floating-point numbers with a whole value; a truth value or a text is not a number."""
    if K is None or m is None:
        return "K and m: no agreed value"
    mm = entries(m)
    if not (is_whole(K) and K >= 1 and mm is not None and len(mm) == 2 and all(is_whole(x) for x in mm)):
        return "K or m is not a whole number"
    return ""


def check_inputs(orb, twist, K, m):
    """"" when the inputs of the prediction are usable, otherwise the reason of the abstention
    (section 4.2 of the text, cases 1 to 3, decided in this order). No entry is read with a
    default, and nothing that is not a number is read as one."""
    try:
        lists = [entries(orb["masses"]), entries(orb["state0"]), entries(twist["omega"]), tau_entries(twist["tau"]),
                 entries(twist["sigma"])]
        scalars = [orb["period"], orb["relative_rotation"], orb["ell"], orb["u"], twist["action_unit"]]
    except (KeyError, TypeError, IndexError):
        return MISSING
    if any(v is None for v in lists):
        return MISSING
    masses, state, omega, (tau, tau_shape), sigma = lists
    if not all(is_number(v) for v in masses + state + omega + tau + scalars):
        return MISSING
    if len(masses) != 3 or len(state) != 12 or len(omega) != 2 or not tau_shape or len(sigma) != 2:
        return WRONG_LENGTH
    try:
        nums = [float(v) for v in masses + state + omega + tau + scalars]
    except OverflowError:
        return "a non-finite input"
    if not all(math.isfinite(v) for v in nums):
        return "a non-finite input"
    period, ell, u, U = nums[-5], nums[-3], nums[-2], nums[-1]
    if not (min(nums[:3]) > 0 and period > 0 and ell > 0 and u > 0):
        return "a mass, the period or a scale is not positive"
    if not all(is_number(sg) and (sg == 1 or sg == -1) for sg in sigma):
        return "a Krein sign that is not +1 or -1"
    if not U > 0:
        return "a non-positive action unit"
    return check_km(K, m)


#: the keys of the dict that `predict` returns, in a fixed order (a pipeline can use it as a header)
KEYS = (
    "status", "abstain_reason", "P_R", "P_V", "rho_geo", "rho_res", "E_perp", "cap", "rho_S2",
    "cap_binds_R", "cap_binds_V", "rho_geo_infinite", "rho_res_infinite",
    "definite_carrier_R", "carrier_R", "carrier_R_order", "carrier_R_class", "carrier_R_weight",
    "carrier_V", "carrier_V_order", "carrier_V_class", "carrier_V_weight",
    "ill_conditioned_R", "ill_conditioned_V", "conditioning_factor_R", "conditioning_factor_V",
    "P_R_share_045", "P_R_share_055", "P_V_share_045", "P_V_share_055", "E_perp_share_045", "E_perp_share_055",
    "weight_reaching_a_line_R", "weight_reaching_a_line_V", "n_lines_R", "n_lines_V", "n_lines_definite",
    "on_a_line", "kappa_1", "kappa_2", "kappa_exact",
    "eig_miss", "sigma_return_map_1", "sigma_return_map_2", "sigma_equals_stored",
    "turning_points", "turning_points_reported_apart", "hull_vertices", "rank_ratio_min", "s_total",
    "P_R_cloud2", "P_V_cloud2", "rho_geo_cloud2", "rho_res_cloud2", "E_perp_cloud2", "cap_binds_R_cloud2", "cap_binds_V_cloud2",
    "n_dir", "seed", "second_seed", "K", "m_1", "m_2",
    "cpu_phase_data", "cpu_projector_and_hull", "cpu_cloud", "cpu_cloud2", "cpu_total", "library",
)


def predict(orb, twist, K, m, n_dir=N_DIR, seed=SEED, second_seed=SEED_SECOND, basis=None, tol=TOL):
    """Both registered forms of one linearly stable orbit with twist status "ok".

    orb     field `orb` of the preparation row: masses, state0, period, relative_rotation, ell, u
    twist   field `twist` of the preparation row: omega, sigma, tau, action_unit
    K, m    number of circuits of the primitive orbit in the record and the whole numbers m_j
            (omega_j = K omega'_j - m_j); K = None when the pipeline's calculations disagree.
            Both must be handed over: there is no default
    n_dir, seed          the cloud (registered: 1,024 and 1)
    second_seed          the second cloud (registered: 2); None leaves it out
    basis                None (the definition); see `rays` (tests only)

    Returns a flat dict with the keys of KEYS:
      status "radius" or "abstain", abstain_reason
      P_R, P_V             the two forms (NaN: no value; never infinite when E_perp has a value)
      rho_geo, rho_res     their base radii (+infinity: no limit found), E_perp, cap = 1.41 / E_perp
      rho_S2               the comparator (NaN when no pair is admissible)
      cap_binds_R, cap_binds_V       1 when the cap is strictly the smaller radius
      definite_carrier_R   1 when a sign-definite line carries the level of rho_geo; carrier_*
      ill_conditioned_R/V  1 when P read at the share 0.55 exceeds 1.5 x P read at the share 0.45
      *_cloud2             the same radii on the second cloud (NaN when that cloud gives no value;
                           the forms on the registered cloud do not depend on it)
      cpu_*                CPU seconds of the steps of this call
    The two forms abstain together: every reason of an abstention concerns the inputs, the
    period, the lines or the cap, which they share.
    """
    t_start = time.process_time()
    out = dict.fromkeys(KEYS)
    out.update({"status": "abstain", "abstain_reason": "", "n_dir": int(n_dir), "seed": int(seed),
                "second_seed": None if second_seed is None else int(second_seed), "library": VERSION})
    if not check_km(K, m):
        K, m = int(K), tuple(int(x) for x in entries(m))
        out.update({"K": K, "m_1": m[0], "m_2": m[1]})
    for k in ("P_R", "P_V", "rho_geo", "rho_res", "E_perp", "cap", "rho_S2", "P_R_cloud2", "P_V_cloud2", "rho_geo_cloud2",
              "rho_res_cloud2", "E_perp_cloud2"):
        out[k] = math.nan

    def done(reason=""):
        out["abstain_reason"] = reason
        out["status"] = "abstain" if reason else "radius"
        if reason:
            for k in ("P_R", "P_V", "P_R_cloud2", "P_V_cloud2"):
                out[k] = math.nan
        out["cpu_total"] = time.process_time() - t_start
        return out

    reason = check_inputs(orb, twist, K, m)
    km_missing = reason.startswith("K ")
    if reason and not km_missing:
        return done(reason)
    omega = [float(x) for x in entries(twist["omega"])]
    sigma = [int(x) for x in entries(twist["sigma"])]
    tau = np.asarray(tau_entries(twist["tau"])[0], dtype=float).reshape(2, 2)
    U = float(twist["action_unit"])

    # ---- one period: phases, states, flow, mode vectors
    t0 = time.process_time()
    pd = phase_data(orb, omega, tol)
    out["cpu_phase_data"] = time.process_time() - t0
    out.update({"eig_miss": pd["eig_miss"], "sigma_return_map_1": pd["sigma"][0], "sigma_return_map_2": pd["sigma"][1],
                "sigma_equals_stored": int(list(pd["sigma"]) == sigma), "s_total": pd["s_total"]})
    if not (np.isfinite(pd["X"]).all() and np.isfinite(pd["PV"].real).all() and np.isfinite(pd["PV"].imag).all()):
        return done("a non-finite state or flow along the orbit")
    if pd["eig_miss"] > EIG_TOL:
        return done("the stored angles are not eigenvalue angles of this record")

    # ---- projector, closed-form kappa, shape points
    t0 = time.process_time()
    Q, rank_ratio = complement(pd)
    out["rank_ratio_min"] = rank_ratio
    if not rank_ratio > RANK_TOL:
        out["cpu_projector_and_hull"] = time.process_time() - t0
        return done("the conditions of the reduced normal space have rank below 8 at a phase (relative equilibrium)")
    k1, k2 = kappas(pd, Q)
    out.update({"kappa_1": k1, "kappa_2": k2, "kappa_exact": k1 + k2, "rho_S2": rho_S2(omega, sigma, tau, k1 + k2)})
    hull, n_turn, _n_points = shape_hull(pd)
    out.update({"turning_points": n_turn, "turning_points_reported_apart": int(n_turn > TURN_MAX), "hull_vertices": int(len(hull))})
    out["cpu_projector_and_hull"] = time.process_time() - t0
    if km_missing:
        return done(reason)

    # ---- lines
    lines_R = primitive_lines(omega, K, m)
    lines_V = [l for l in lines_R if line_class(l[0], l[1], sigma) != "definite"]
    out.update({"n_lines_R": len(lines_R), "n_lines_V": len(lines_V), "n_lines_definite": len(lines_R) - len(lines_V),
                "on_a_line": int(sits_on_a_line(omega, K, m))})

    # ---- the registered cloud
    t0 = time.process_time()
    s, wt = rays(pd, Q, n_dir, seed, basis)
    if not np.isfinite(s).all():
        out["cpu_cloud"] = time.process_time() - t0
        return done("a ray without a direction (projection of length 0 or a non-finite mode square)")
    e_lev = e_perp_levels(s, wt, hull)
    fr = form_radius(s, wt, sigma, tau, U, lines_R, F_R, e_lev)
    fv = form_radius(s, wt, sigma, tau, U, lines_V, F_V, e_lev)
    out["cpu_cloud"] = time.process_time() - t0
    out.update({"rho_geo": fr["rho"], "rho_res": fv["rho"], "rho_geo_infinite": fr["infinite"], "rho_res_infinite": fv["infinite"],
                "weight_reaching_a_line_R": fr["weight_reaching_a_line"], "weight_reaching_a_line_V": fv["weight_reaching_a_line"]})
    for tag, f in (("R", fr), ("V", fv)):
        if f["carrier"] is not None:
            out["carrier_" + tag], out["carrier_%s_order" % tag], out["carrier_%s_class" % tag], out["carrier_%s_weight" % tag] = f["carrier"]
    if fr["carrier"] is not None:
        out["definite_carrier_R"] = int(fr["carrier"][2] == "definite")
    if e_lev is not None:
        out.update({"E_perp": e_lev[0], "E_perp_share_045": e_lev[1], "E_perp_share_055": e_lev[2], "cap": C_E / e_lev[0]})
        for tag, f in (("R", fr), ("V", fv)):
            out["P_" + tag] = f["P"]
            out["cap_binds_" + tag] = f["cap_binds"]
            out["P_%s_share_045" % tag], out["P_%s_share_055" % tag] = f["P_share_045"], f["P_share_055"]
            out["conditioning_factor_" + tag], out["ill_conditioned_" + tag] = f["conditioning_factor"], f["ill_conditioned"]

    # ---- the second cloud
    if second_seed is not None:
        t0 = time.process_time()
        s2, wt2 = rays(pd, Q, n_dir, second_seed, basis)
        if np.isfinite(s2).all():           # otherwise case 22 of the text: no radius of the second cloud has a value
            e2 = e_perp_levels(s2, wt2, hull)
            fr2 = form_radius(s2, wt2, sigma, tau, U, lines_R, F_R, e2, with_carrier=False)
            fv2 = form_radius(s2, wt2, sigma, tau, U, lines_V, F_V, e2, with_carrier=False)
            out.update({"rho_geo_cloud2": fr2["rho"], "rho_res_cloud2": fv2["rho"]})
            if e2 is not None:
                out.update({"E_perp_cloud2": e2[0], "P_R_cloud2": fr2["P"], "P_V_cloud2": fv2["P"],
                            "cap_binds_R_cloud2": fr2["cap_binds"], "cap_binds_V_cloud2": fv2["cap_binds"]})
        out["cpu_cloud2"] = time.process_time() - t0

    # ---- undefined cases that are decided after the computation
    if out["on_a_line"]:
        return done("the orbit sits on a resonance line of order 4 or less")
    if n_turn >= len(pd["X"]) or not len(hull):
        return done("the cap is not defined: no shape point (relative equilibrium)")
    if e_lev is None:
        return done("the cap is not defined: E_perp is not a positive finite number")
    return done("")
