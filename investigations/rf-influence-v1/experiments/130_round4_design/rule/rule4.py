"""Round 4 design, scout "rule": a predicted radius whose number the text fixes.

STATUS ON 27 DECEMBER 2026: DESIGN PHASE of round 4. Nothing here is frozen and nothing here is a
test result. Written by a research agent for the coordinator. This file is a library: a later
pipeline can import it. It reads no file and runs no neighbour.

What it defines
    The round-3 radius P = min(rho_geo, 1.41 / E_perp) is built from a cloud of displacement
    directions. In round 3 the 128 directions were fixed as coordinate lists in a basis of the
    reduced normal space that a linear-algebra routine returned, so rounding decided the cloud
    (LOGBOOK.md entry 22, point 1). Here every direction is defined WITHOUT a basis:

        direction of ray (g, k) = the orthogonal projection, in the scale-free norm, of a fixed
        12-vector n(g, k) onto the reduced normal space at phase g, divided by its length.

    The 12-vectors n(g, k) are standard normal numbers from a counter-based generator that the
    text fixes with integer arithmetic (`normals`). The projection of an isotropic normal vector
    onto a subspace is isotropic in that subspace, so the direction is uniform on the unit sphere
    of the reduced normal space, as the neighbour sampler of the campaign draws it. The orthogonal
    projector of a subspace is unique: any correct code gets the same direction up to rounding,
    whatever basis it uses inside.

    Every phase has its own directions (round 3 used the same 128 at every phase). The rays are
    then independent draws of (phase, direction), and the sampling error falls with the number of
    rays, not with the number of directions per phase.

Terms
    orbit, record, period T, relative rotation theta, scale-free norm, ell, u: PROTOCOL_ROUND3.md
        section 2.
    reduced normal space N(x): the 4-dimensional space of displacements at a point x of the orbit
        that keep the centre of mass, the mean velocity, the energy and the angular momentum to
        lowest order and are orthogonal, in the scale-free norm, to the flow direction and to the
        direction of a rotation of the whole system.
    phase g: one of G = 2,048 points of the orbit, equally spaced in the stretched time.
    ray: one (phase, direction) pair with the weight w_g of its phase.
    mode squares s_j = |d . J Phi v_j|^2, j = 1, 2: the squared lowest-order amplitudes of the two
        modes for a unit displacement d at the phase.

Two radii are built on this cloud
    `primary`   the radius recommended as the primary of round 4:
                P = min(rho_res, 1.41 / E_perp), rho_res from the resonance lines of order <= 4
                that are not sign-definite (`line_class`), one fraction 1/4 for every order
    `radii`     the round-3 form on the same rays (rho_geo with all lines and the fractions
                0.25, 0.5, 1; P = min(rho_geo, 1.41 / E_perp)), recommended as a comparator, and
                the secondary readings rho_first and rho_cov
Functions for a pipeline: `phase_data`, `shape_hull`, `mode_squares`, `primary`, `radii`, `kappas`,
`predict` (all of them for one orbit). Checks: test_rule4.py. A second code written from the
words of the definition: second_code.py. The definition in words: REPORT.md section 5, in
results/130_round4_design/rule/.
"""
from __future__ import annotations

import math
import os
import pathlib
import sys

os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
sys.dont_write_bytecode = True
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
if os.environ.get("RFI_UNSEAL_LOCKBOX"):
    raise SystemExit("REFUSED: RFI_UNSEAL_LOCKBOX is set. Round 4 opens no sealed subset. Nothing was read.")

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

import numpy as np  # noqa: E402

# ------------------------------------------------------------------------------------------------
# numbers of the definition
# ------------------------------------------------------------------------------------------------
G = 2048                    # phases, equally spaced in the stretched time
N_FINE = 32768              # equal time steps that define the stretched time
TOL = 1e-18                 # integrator tolerance (rfi.dynamics, heyoka Taylor method)
N_DIR = 256                 # directions per phase used in the design study of 27 December 2026 (every table of REPORT.md)
N_DIR_RECOMMENDED = 1024    # directions per phase recommended for the registered cloud of round 4 (REPORT.md section 4);
                            # the first 256 directions of every phase are the same in both clouds; a pipeline passes n_dir itself
SEED = 1                    # seed of the counter-based generator (proposal; any whole number below 2^24)
SHARE = 0.5                 # the share that defines rho_50
ORDER_CAP = 4               # resonance lines of order at most 4
F12, F3, F4 = 0.25, 0.5, 1.0  # line fractions of round 3 (tuned on the opened family; unchanged)
C_E = 1.41                  # cap constant of round 3 (tuned on 24 Lagrange orbits; unchanged)
F_ONE = 0.25                # the one fraction of the recommended primary: every line a quarter of the way
                            # (the round-3 value of f_1 = f_2, tuned on the opened family, now used for every order)
N_ANGLE = 180               # directions orthogonal to the tangent of the shape curve
TANGENT_FLOOR = 1e-6        # turning-point floor of the shape curve
PAIRS = ((0, 1), (0, 2), (1, 2))
_MASK = (1 << 64) - 1
_GOLDEN = 0x9E3779B97F4A7C15
_M1, _M2 = 0xBF58476D1CE4E5B9, 0x94D049BB133111EB


# ------------------------------------------------------------------------------------------------
# the fixed sequence of 12-vectors
# ------------------------------------------------------------------------------------------------
def _splitmix(c):
    """The output function of the SplitMix64 generator applied to the 64-bit counter array c
    (unsigned, arithmetic modulo 2^64)."""
    with np.errstate(over="ignore"):
        z = c * np.uint64(_GOLDEN)
        z = (z ^ (z >> np.uint64(30))) * np.uint64(_M1)
        z = (z ^ (z >> np.uint64(27))) * np.uint64(_M2)
        return z ^ (z >> np.uint64(31))


def uniforms(phases, n_dir, seed=SEED):
    """u(g, k, a) in (0, 1) for the phases g given, k = 0 .. n_dir - 1, a = 0 .. 11.

    counter = seed * 2^40 + g * 2^24 + k * 2^4 + a + 1           (64-bit unsigned)
    z       = SplitMix64 output function of counter (three multiply-xor-shift steps)
    u       = (floor(z / 2^11) + 1/2) / 2^53
    The first n directions of a phase are the same for every n_dir >= n."""
    g = np.asarray(phases, dtype=np.uint64)[:, None, None]
    k = np.arange(int(n_dir), dtype=np.uint64)[None, :, None]
    a = np.arange(12, dtype=np.uint64)[None, None, :]
    with np.errstate(over="ignore"):
        c = (np.uint64(int(seed)) << np.uint64(40)) + (g << np.uint64(24)) + (k << np.uint64(4)) + a + np.uint64(1)
    z = _splitmix(c)
    return ((z >> np.uint64(11)).astype(np.float64) + 0.5) * (1.0 / 9007199254740992.0)


def normals(phases, n_dir, seed=SEED):
    """Standard normal 12-vectors n(g, k): array (len(phases), n_dir, 12). Box-Muller on the six
    pairs (u_0, u_1), (u_2, u_3), ...: n_2p = sqrt(-2 ln u_2p) cos(2 pi u_2p+1),
    n_2p+1 = sqrt(-2 ln u_2p) sin(2 pi u_2p+1)."""
    u = uniforms(phases, n_dir, seed)
    r = np.sqrt(-2.0 * np.log(u[..., 0::2]))
    t = 2.0 * math.pi * u[..., 1::2]
    out = np.empty_like(u)
    out[..., 0::2] = r * np.cos(t)
    out[..., 1::2] = r * np.sin(t)
    return out


# ------------------------------------------------------------------------------------------------
# one period of the orbit: phases, weights, states, modes carried along the orbit
# ------------------------------------------------------------------------------------------------
def omega_matrix(masses):
    """Matrix of the symplectic form Omega(a, b) = sum_i m_i (a_q,i . b_v,i - a_v,i . b_q,i)."""
    w = np.diag(np.repeat(np.asarray(masses, dtype=float), 2))
    z = np.zeros((6, 6))
    return np.block([[z, w], [-w, z]])


def stretch_weight(q):
    """g = (sum over the three pairs of r_ij^-2)^(-3/4); q: (..., 3, 2)."""
    r2 = np.stack([np.sum((q[..., j, :] - q[..., i, :]) ** 2, axis=-1) for i, j in PAIRS], axis=-1)
    return np.sum(1.0 / r2, axis=-1) ** (-0.75)


def phase_times(x0, masses, T, time_units=False, tol=TOL):
    """Fractions f_g of the period of the G phases, and the stretched length of the period.

    The arithmetic, fixed in words:
      1. the orbit is integrated from the starting state to the times T * i / N, i = 0 .. N,
         N = 32,768 (the product T * i is formed first, then divided by N);
      2. g_i = (sum over the three pairs of r_ij^-2)^(-3/4) at step i;
      3. sigma_0 = 0 and sigma_i = sigma_(i-1) + (1 / g_i + 1 / g_(i-1)) / 2, then s_i = sigma_i / N:
         the stretched time in units in which a time step counts 1 / N;
      4. phase g, g = 0 .. G - 1, has the stretched time g * s_N / G; its fraction of the period
         f_g is read by linear interpolation of the pairs (s_i, i / N);
      5. the time of phase g is f_g * T.
    `time_units=True` does step 4 on the pairs (s_i, T * i / N) instead (a second reading of
    "linear interpolation" that differs in the last digits; used to measure that this does not
    matter for the round-4 radius)."""
    from rfi import dynamics as dyn
    fine = dyn.propagate(x0, masses, T, 2, grid=T * np.arange(N_FINE + 1) / N_FINE, tol=tol)
    gf = stretch_weight(fine[:, :6].reshape(-1, 3, 2))
    sf = np.concatenate([[0.0], np.cumsum(0.5 * (1.0 / gf[1:] + 1.0 / gf[:-1]))]) / N_FINE
    target = np.arange(G) * sf[-1] / G
    if time_units:
        return np.interp(target, sf, T * np.arange(N_FINE + 1) / N_FINE) / T, float(sf[-1])
    return np.interp(target, sf, np.arange(N_FINE + 1) / N_FINE), float(sf[-1])


def record_modes(M, omega, J):
    """For j = 1, then j = 2: the eigenvector of M whose eigenvalue is nearest exp(2 pi i omega_j)
    among those not yet taken, scaled so that |Omega(Re v, Im v)| = 1/2. Returns (V (2, 12)
    complex, Krein signs, largest distance between a chosen eigenvalue and its target)."""
    ev, vec = np.linalg.eig(M)
    used, V, sig, miss = set(), [], [], 0.0
    for j in range(2):
        target = np.exp(2j * np.pi * float(omega[j]))
        i = min((i_ for i_ in range(12) if i_ not in used), key=lambda i_: abs(ev[i_] - target))
        used.add(i)
        miss = max(miss, float(abs(ev[i] - target)))
        v = vec[:, i]
        s = float(v.real @ J @ v.imag)
        V.append(v / math.sqrt(2.0 * abs(s)))
        sig.append(1 if s > 0 else -1)
    return np.array(V), sig, miss


def phase_data(orb, omega, time_units=False, tol=TOL):
    """Everything of one period that the radii need.

    orb: dict with masses, state0, period, relative_rotation, ell, u (the field `orb` of a
    preparation row). omega: the two stored stability angles.
    Returns a dict:
        X (G, 12)            state at each phase
        PV (G, 2, 12)        Phi(phase) v_j, complex: mode j carried from the start to the phase
        w (G,)               weight of each phase, proportional to g at its state, sum 1
        f (G,)               fraction of the period of each phase
        sigma, eig_miss      Krein signs from the return map; largest eigenvalue miss
    """
    from rfi import dynamics as dyn
    masses = np.asarray(orb["masses"], dtype=float)
    x0 = np.asarray(orb["state0"], dtype=float)
    T, theta = float(orb["period"]), float(orb.get("relative_rotation") or 0.0)
    f, s_total = phase_times(x0, masses, T, time_units, tol)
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
    return {"X": X[:G].copy(), "PV": PV, "w": w, "f": f, "sigma": sig, "eig_miss": miss,
            "masses": masses, "ell": float(orb["ell"]), "u": float(orb["u"]), "T": T, "theta": theta}


# ------------------------------------------------------------------------------------------------
# the reduced normal space, without a basis and with three bases
# ------------------------------------------------------------------------------------------------
def metric_sqrt(masses, ell, u):
    """sg (12,): the scale-free norm is |d|^2 = sum (sg * d)^2."""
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
    """A (G, 8, 12): the eight conditions that define N(x), in coordinates y = sg * d in which the
    scale-free norm is the Euclidean one. A displacement is in N(x) exactly when A y = 0.
    Rows 0 to 5: gradients of the centre of mass (2), the mean velocity (2), the energy and the
    angular momentum, each divided by sg. Rows 6 and 7: the flow direction and the rotation
    direction, each multiplied by sg. Every row is divided by its length."""
    X = np.atleast_2d(np.asarray(X, dtype=float))
    m = np.asarray(masses, dtype=float)
    sg = metric_sqrt(m, ell, u)
    n = len(X)
    q, v = X[:, :6].reshape(n, 3, 2), X[:, 6:].reshape(n, 3, 2)
    a = _acc(q, m)
    A = np.zeros((n, 8, 12))
    mt = m.sum()
    for c in range(2):
        A[:, c, c:6:2] = m / mt
        A[:, 2 + c, 6 + c::2] = m / mt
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


def basis_frozen(pd):
    """Bt (G, 12, 4): the basis of round 3 (rfi.neighbourhood.normal_basis, last four right
    singular vectors of the conditions), in the coordinates y = sg * d (orthonormal columns)."""
    from rfi import neighbourhood as nb
    sg = metric_sqrt(pd["masses"], pd["ell"], pd["u"])
    out = np.empty((len(pd["X"]), 12, 4))
    for g, x in enumerate(pd["X"]):
        B = nb.normal_basis(x, pd["masses"], 2, pd["ell"], pd["u"])
        if B.shape[1] != 4:
            raise RuntimeError("normal space of dimension %d at phase %d" % (B.shape[1], g))
        out[g] = B * sg[:, None]
    return out


def basis_qr(pd):
    """Bt (G, 12, 4): the last four columns of the complete QR factor of A^T (Householder)."""
    A = condition_rows(pd["X"], pd["masses"], pd["ell"], pd["u"])
    Q, _ = np.linalg.qr(A.transpose(0, 2, 1), mode="complete")
    return Q[:, :, 8:].copy()


_FIXED = {}


def basis_fixed(pd, seed=(130, 7)):
    """Bt (G, 12, 4): a fixed 12 x 4 matrix (standard normal numbers of numpy's default generator
    with the seed given) projected onto N(x) and made orthonormal by a reduced QR step. This
    basis changes smoothly along the orbit, unlike the two others."""
    key = tuple(seed)
    if key not in _FIXED:
        _FIXED[key] = np.random.default_rng(list(seed)).standard_normal((12, 4))
    A = condition_rows(pd["X"], pd["masses"], pd["ell"], pd["u"])
    Q, _ = np.linalg.qr(A.transpose(0, 2, 1))                       # (G, 12, 8): the complement of N
    F = _FIXED[key][None, :, :]
    P = F - Q @ (Q.transpose(0, 2, 1) @ F)
    B, _ = np.linalg.qr(P)
    return B


BASES = {"frozen_svd": basis_frozen, "qr_complete": basis_qr, "fixed_projected": basis_fixed}


def mode_vectors(pd):
    """qv (G, 2, 12) complex: with y = sg * d, the amplitude of mode j for the displacement d at
    phase g is  y . qv[g, j]  (= d . J Phi v_j)."""
    sg = metric_sqrt(pd["masses"], pd["ell"], pd["u"])
    J = omega_matrix(pd["masses"])
    return np.einsum("ab,gjb->gja", J, pd["PV"]) / sg[None, None, :]


def mode_squares(pd, n_dir=N_DIR, seed=SEED, route="projector", chunk=256):
    """s (G * n_dir, 2) and ray weights (G * n_dir,), sum 1. Ray order: phase by phase, inside a
    phase direction by direction.

    route "projector": no basis. y = n - Q Q^T n with Q an orthonormal basis of the row space of
        the conditions (reduced QR of A^T); d = y / |y|.
    route = a name of BASES: xi = Bt^T n / |Bt^T n| (the coordinates of the same projection in
        the basis), s_j = |xi . c_j|^2 with c_j = Bt^T qv_j. Mathematically equal to "projector".
    """
    Gp = len(pd["X"])
    qv = mode_vectors(pd)
    out = np.empty((Gp, int(n_dir), 2))
    if route == "projector":
        A = condition_rows(pd["X"], pd["masses"], pd["ell"], pd["u"])
        Q, _ = np.linalg.qr(A.transpose(0, 2, 1))
    else:
        Bt = BASES[route](pd)
    for a in range(0, Gp, chunk):
        sl = slice(a, min(a + chunk, Gp))
        nrm = normals(np.arange(sl.start, sl.stop), n_dir, seed)                # (g, n, 12)
        if route == "projector":
            y = nrm - (nrm @ Q[sl]) @ Q[sl].transpose(0, 2, 1)
            y /= np.linalg.norm(y, axis=2)[:, :, None]
            p = y @ qv[sl].transpose(0, 2, 1)                                   # (g, n, 2) complex
        else:
            xi = nrm @ Bt[sl]                                                   # (g, n, 4)
            xi /= np.linalg.norm(xi, axis=2)[:, :, None]
            c = Bt[sl].transpose(0, 2, 1) @ qv[sl].transpose(0, 2, 1)           # (g, 4, 2) complex
            p = xi @ c
        out[sl] = p.real ** 2 + p.imag ** 2
    wt = np.repeat(pd["w"], int(n_dir))
    return out.reshape(-1, 2), wt / wt.sum()


def mode_squares_in_basis(pd, xi, route, phase_step=1):
    """The round-3 construction, for comparison: the SAME unit 4-vectors xi (D, 4) at every kept
    phase, read as coordinates in the basis `route`. Returns (s, weights) like `mode_squares`."""
    Bt = BASES[route](pd)[::phase_step]
    qv = mode_vectors(pd)[::phase_step]
    c = Bt.transpose(0, 2, 1) @ qv.transpose(0, 2, 1)                           # (g, 4, 2)
    p = np.einsum("dk,gkj->gdj", xi, c)
    s = (p.real ** 2 + p.imag ** 2).reshape(-1, 2)
    wt = np.repeat(pd["w"][::phase_step], len(xi))
    return s, wt / wt.sum()


def kappas(pd):
    """kappa_j = phase average of the mean of s_j over the unit sphere of N(x) = sum_g w_g
    |Pi qv_j|^2 / 4, Pi the projector onto N. Closed form, no cloud. kappa_exact = kappa_1 + kappa_2."""
    A = condition_rows(pd["X"], pd["masses"], pd["ell"], pd["u"])
    Q, _ = np.linalg.qr(A.transpose(0, 2, 1))
    qv = mode_vectors(pd)                                                       # (G, 2, 12)
    pq = qv - (qv @ Q) @ Q.transpose(0, 2, 1)
    n2 = (pq.real ** 2 + pq.imag ** 2).sum(axis=2)                              # (G, 2)
    k = (pd["w"][:, None] * n2).sum(axis=0) / 4.0
    return float(k[0]), float(k[1])


# ------------------------------------------------------------------------------------------------
# resonance lines
# ------------------------------------------------------------------------------------------------
def resonance_vectors(cap=ORDER_CAP):
    out = []
    for k1 in range(0, cap + 1):
        for k2 in range(-cap, cap + 1):
            o = abs(k1) + abs(k2)
            if o == 0 or o > cap or (k1 == 0 and k2 < 0):
                continue
            out.append((k1, k2))
    return out


def primitive_lines(omega, K=1, m=(0, 0), cap=ORDER_CAP):
    """Lines of the primitive orbit on both sides of k . omega (PROTOCOL_ROUND3.md 3.3, step 1).
    List of (k1, k2, n, d, order)."""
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


def nearest_lines(omega, cap=ORDER_CAP):
    """Lines k . nu = n with n the whole number nearest to k . omega (the lines of rho_cov)."""
    seen, out = set(), []
    for k in resonance_vectors(cap):
        x = k[0] * omega[0] + k[1] * omega[1]
        n = int(np.round(x))
        gcd = math.gcd(math.gcd(abs(k[0]), abs(k[1])), abs(n))
        key = (k[0] // gcd, k[1] // gcd, n // gcd)
        if key in seen:
            continue
        seen.add(key)
        out.append((key[0], key[1], key[2], key[2] - (key[0] * omega[0] + key[1] * omega[1]), abs(k[0]) + abs(k[1])))
    return out


def line_class(k1, k2, sigma):
    """Class of the resonance vector k = (k1, k2) for the Krein signs sigma:
        "single"      k1 = 0 or k2 = 0: one mode alone
        "definite"    sigma_1 k_1 sigma_2 k_2 < 0: in the lowest-order resonant exchange |z_1|^2
                      changes in proportion to sigma_1 k_1 and |z_2|^2 to sigma_2 k_2, so one
                      amplitude falls when the other rises and |z_1|^2 / |k_1| + |z_2|^2 / |k_2|
                      stays fixed
        "indefinite"  sigma_1 k_1 sigma_2 k_2 > 0: both amplitudes can rise together
    The class does not change when k is replaced by -k, or when an angle omega_j is read as
    1 - omega_j (then sigma_j and k_j both change sign)."""
    if k1 == 0 or k2 == 0:
        return "single"
    return "indefinite" if int(sigma[0]) * k1 * int(sigma[1]) * k2 > 0 else "definite"


# ------------------------------------------------------------------------------------------------
# levels and radii
# ------------------------------------------------------------------------------------------------
def weighted_levels(values, weights, shares):
    """For each share: the value that rays of weight `share` reach or exceed. Values in decreasing
    order (a sort that keeps the order of equal values); the earliest position at which the
    cumulated weight reaches share * total * (1 - 1e-12). One sort serves every share."""
    v = np.asarray(values, dtype=float)
    order = np.argsort(-v, kind="stable")
    cum = np.cumsum(np.asarray(weights, dtype=float)[order])
    out = []
    for share in shares:
        pos = int(np.searchsorted(cum, share * cum[-1] * (1.0 - 1e-12), side="left"))
        out.append(float(v[order[min(pos, len(v) - 1)]]))
    return out


def weighted_level(values, weights, share=SHARE):
    return weighted_levels(values, weights, (share,))[0]


def line_levels(s, omega, sigma, tau, U, lines, frac):
    """Level of every ray: the largest, over the lines, of (g . a) / f_order, with
    a_j = 2 pi sigma_j s_j / U and g = (tau U)^T k / d. Also the index of the line that gives it."""
    tau_hat = np.asarray(tau, dtype=float) * float(U)
    a = 2.0 * math.pi * s * np.asarray(sigma, dtype=float)[None, :] / float(U)
    level = np.full(len(a), -np.inf)
    which = np.full(len(a), -1, dtype=int)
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
    """The points (h_1, h_2) of PROTOCOL_ROUND3.md 3.4, steps 1 to 3, reduced to the vertices of
    their upper convex hull (for a_1, a_2 >= 0 the largest a_1 h_1 + a_2 h_2 over all points is
    attained at one of them). Returns (vertices (P, 2), number of turning points)."""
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
        # keep the extreme points of this phase only (cheap pre-filter): Pareto front
        o = np.lexsort((-h[:, 1], -h[:, 0]))
        h = h[o]
        run = np.maximum.accumulate(h[:, 1])
        keep = np.ones(len(h), dtype=bool)
        keep[1:] = h[1:, 1] > run[:-1]
        pts.append(h[keep])
    if not pts:
        return np.zeros((0, 2)), int(turning.sum())
    return _upper_hull(np.concatenate(pts)), int(turning.sum())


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
    The vertices of the upper hull are sorted by h_1; from the vertex of largest h_2 onwards h_2
    falls, and the vertex that is best for a ray changes monotonically with the angle
    atan2(sqrt(s_2), sqrt(s_1)) of the ray. The best vertex is found by a search in the sorted edge
    angles and checked against its two neighbours; `brute=True` takes the maximum over all
    vertices instead (the same value; test_rule4.py compares the two)."""
    amp = np.sqrt(s)
    if brute or len(hull) < 8:
        out = np.empty(len(amp))
        for a in range(0, len(amp), chunk):
            out[a:a + chunk] = (amp[a:a + chunk] @ hull.T).max(axis=1)
        return 2.0 * out
    i0 = int(np.argmax(hull[:, 1]))
    ch = hull[i0:]                                              # h_1 rising, h_2 falling
    dx, dy = np.diff(ch[:, 0]), -np.diff(ch[:, 1])
    phi = np.arctan2(dx, dy)                                    # falls along the chain
    th = np.arctan2(amp[:, 1], amp[:, 0])
    idx = len(phi) - np.searchsorted(phi[::-1], th, side="right")
    best = np.full(len(amp), -np.inf)
    for off in (-1, 0, 1):
        j = np.clip(idx + off, 0, len(ch) - 1)
        best = np.maximum(best, amp[:, 0] * ch[j, 0] + amp[:, 1] * ch[j, 1])
    return 2.0 * best


def radii(s, wt, omega, sigma, tau, U, K=1, m=(0, 0), hull=None, c_e=C_E, frac=(F12, F3, F4), share=SHARE,
          bands=(0.45, 0.55)):
    """Every cloud radius of one orbit from the mode squares of its rays.

    rho_geo      level of the lines of the primitive orbit with the fractions `frac`
    rho_first    the same with every fraction 1
    rho_cov      lines nearest to k . omega only, every record one circuit, every fraction 1
    E_perp       the excursion that rays of weight `share` reach or exceed
    P            min(rho_geo, c_e / E_perp)
    The entries *_lo and *_hi give the same radius read at the shares bands[1] and bands[0]: how
    much the radius moves when the share that defines it moves by 0.05 (its conditioning)."""
    fr = {1: frac[0], 2: frac[0], 3: frac[1], 4: frac[2]}
    one = {1: 1.0, 2: 1.0, 3: 1.0, 4: 1.0}
    out = {}
    pl = primitive_lines(omega, K, m)
    lev, which = line_levels(s, omega, sigma, tau, U, pl, fr)
    lam, hi_l, lo_l = weighted_levels(lev, wt, (share, bands[0], bands[1]))
    out["rho_geo"] = radius_of_level(lam)
    out["rho_geo_lo"] = radius_of_level(lo_l)
    out["rho_geo_hi"] = radius_of_level(hi_l)
    out["weight_positive_level"] = float(wt[lev > 0].sum())
    # the line that carries the rays next to the level (weight within 0.05 of the share)
    near = (lev >= lo_l) & (lev <= hi_l)
    if near.any():
        cnt = np.bincount(which[near], weights=wt[near], minlength=len(pl))
        i = int(np.argmax(cnt))
        out["main_line"] = "%d,%d,%d" % pl[i][:3]
        out["main_line_order"] = int(pl[i][4])
        out["main_line_weight"] = float(cnt[i] / cnt.sum())
    lev1, _ = line_levels(s, omega, sigma, tau, U, pl, one)
    out["rho_first"] = radius_of_level(weighted_level(lev1, wt, share))
    levc, _ = line_levels(s, omega, sigma, tau, U, nearest_lines(omega), one)
    out["rho_cov"] = radius_of_level(weighted_level(levc, wt, share))
    if hull is not None and len(hull):
        exc = excursions(s, hull)
        out["E_perp"], out["E_perp_hi"], out["E_perp_lo"] = weighted_levels(exc, wt, (share, bands[0], bands[1]))
        cap = c_e / out["E_perp"] if out["E_perp"] > 0 else math.nan
        out["cap_E"] = cap
        out["P"] = min(out["rho_geo"], cap) if math.isfinite(cap) else math.nan
        out["cap_binds"] = int(cap < out["rho_geo"])
        out["P_lo"] = min(out["rho_geo_lo"], c_e / out["E_perp_hi"])
        out["P_hi"] = min(out["rho_geo_hi"], c_e / out["E_perp_lo"])
    return out


def primary(s, wt, omega, sigma, tau, U, K=1, m=(0, 0), hull=None, c_e=C_E, f_one=F_ONE, share=SHARE):
    """The radius recommended as the primary of round 4 (REPORT.md of this scout, section 5):

        P = min(rho_res, c_e / E_perp)

    rho_res: the lines of order <= 4 of the primitive orbit that are NOT sign-definite
    (`line_class`); level of a ray = the largest (g . a) / f_one over these lines, the same
    fraction f_one = 1/4 for every order; rho_res = (level that rays of weight 1/2 reach or
    exceed)^(-1/2), +infinity when rays of weight less than 1/2 reach any line.
    E_perp: as in round 3, on the rays of this cloud.
    Returns a dict: rho_res, E_perp, cap, P, cap_binds, P_share_045, P_share_055 (P with every
    level read at the share 0.45 or 0.55 in place of 0.50), weight_reaching_a_line."""
    lines = [l for l in primitive_lines(omega, K, m) if line_class(l[0], l[1], sigma) != "definite"]
    fr = {1: f_one, 2: f_one, 3: f_one, 4: f_one}
    if lines:
        lev, _ = line_levels(s, omega, sigma, tau, U, lines, fr)
        lam, lam45, lam55 = weighted_levels(lev, wt, (share, share - 0.05, share + 0.05))
        reach = float(wt[lev > 0].sum())
    else:
        lam = lam45 = lam55 = -math.inf
        reach = 0.0
    out = {"rho_res": radius_of_level(lam), "weight_reaching_a_line": reach}
    if hull is None or not len(hull):
        out.update({"E_perp": math.nan, "cap": math.nan, "P": math.nan, "cap_binds": 0})
        return out
    e, e45, e55 = weighted_levels(excursions(s, hull), wt, (share, share - 0.05, share + 0.05))
    out.update({"E_perp": e, "cap": c_e / e, "P": min(out["rho_res"], c_e / e), "cap_binds": int(c_e / e < out["rho_res"]),
                "P_share_045": min(radius_of_level(lam45), c_e / e45), "P_share_055": min(radius_of_level(lam55), c_e / e55)})
    return out


def closed_forms(pd, omega, sigma, tau, U, K=1, m=(0, 0), hull=None, frac=(F12, F3, F4)):
    """Radii that need no cloud at all: every ray is replaced by the mean ray, s_j = kappa_j.
        rho_geo_mean    (largest (g . a) / f over the lines)^(-1/2) at a_j = 2 pi sigma_j kappa_j / U
        E_rms           2 x the largest sqrt(kappa_1) h_1 + sqrt(kappa_2) h_2 over the shape points
    Returned with kappa_1, kappa_2."""
    k1, k2 = kappas(pd)
    s = np.array([[k1, k2]])
    fr = {1: frac[0], 2: frac[0], 3: frac[1], 4: frac[2]}
    lev, _ = line_levels(s, omega, sigma, tau, U, primitive_lines(omega, K, m), fr)
    out = {"kappa_1": k1, "kappa_2": k2, "rho_geo_mean": radius_of_level(float(lev[0]))}
    if hull is not None and len(hull):
        out["E_rms"] = float(excursions(s, hull)[0])
    return out


def predict(orb, twist, K=1, m=(0, 0), n_dir=N_DIR, seed=SEED, route="projector"):
    """The round-4 radii of one linearly stable orbit with twist status "ok", from the orbit alone.
    orb: field `orb` of a preparation row; twist: its field `twist` (omega, sigma, tau,
    action_unit). Returns the dict of `radii` (the round-3 form on the basis-free cloud: key "P")
    and `closed_forms`, plus eig_miss and turning points, plus under the key "primary" the dict of
    `primary` (the radius recommended for round 4)."""
    omega = [float(x) for x in twist["omega"]]
    sigma = [int(x) for x in twist["sigma"]]
    tau = np.asarray(twist["tau"], dtype=float)
    U = float(twist["action_unit"])
    pd = phase_data(orb, omega)
    hull, n_turn = shape_hull(pd)
    s, wt = mode_squares(pd, n_dir, seed, route)
    out = radii(s, wt, omega, sigma, tau, U, K, m, hull)
    out.update(closed_forms(pd, omega, sigma, tau, U, K, m, hull))
    out["primary"] = primary(s, wt, omega, sigma, tau, U, K, m, hull)
    out.update({"eig_miss": pd["eig_miss"], "turning_points": n_turn, "n_dir": int(n_dir), "seed": int(seed),
                "sigma_equals_stored": int(list(pd["sigma"]) == sigma)})
    return out
