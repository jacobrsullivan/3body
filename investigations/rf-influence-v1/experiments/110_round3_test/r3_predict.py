"""Experiment 110, stage 1b: every prediction for ONE prepared orbit, from the orbit alone.

STATUS ON 26 DECEMBER 2026: DEVELOPMENT PHASE. Nothing here is frozen. Extended on 26 December
2026 to the decisions of LOGBOOK.md entry 17: the primary is PE = min(rho_geo, 1.41 / E_perp).

Input: one row of prep.jsonl as the frozen worker `run_regular_test.prep_work` writes it (reference
state and scales `orb`, the twist record `twist` of `rfi.normal_form.analyse`), the verdict of the
orbit, the horizon of the measurement and a seed index. No neighbour run is read or made.

What is computed
    omega, sigma, tau, U      stability angles (turns per period, omega_1 <= omega_2), Krein signs,
                              twist matrix and U = T |H|: read from the twist record
    c_j(phi), w               mode projections on 2,048 phases equally spaced in the stretched time,
                              with phase weights (`mode_projections`: copy of
                              experiments/105_refine_geometry/g01_cmodes.py)
    kappa_1, kappa_2, kappa_exact   phase averages of |c_j|^2 / 4 and their sum
    L                         median linear transient amplification (`linear_L`: copy of step E of
                              experiments/104_dev_master/m02_linear.py), at the horizon N
    mu                        largest modulus of the multipliers of the reduced monodromy matrix
                              (`label_v2.orbit_context`); label v2 needs it
    K, m                      number of circuits of the primitive orbit in the record and the whole
                              numbers m_j with omega_j = K omega'_j - m_j, by THREE calculations:
                                A  `primitive_state_return`: copy of
                                   experiments/105_refine_geometry/g06_primitive.py (state at T/K
                                   against the starting state; Rayleigh quotients of the record's
                                   mode vectors under the map of T/K)
                                B  `primitive_fourier`: Fourier content of the orbit in the inertial
                                   frame gives K and the rotation per circuit; the spectrum of the
                                   monodromy matrix of T/K gives m. No state is compared and no
                                   eigenvector of the record is used.
                                C  `r3_caps.cover_of_record`: copy of the second calculation of
                                   experiment 118 (the map of T/K is diagonalised and matched to
                                   the record's mode through the eigenvector).
                              If the three do not agree the primary candidate abstains and the
                              orbit is counted (`km_agree` = 0).
    E_perp, h3_max, N3        the excursion of the shape per unit displacement (r3_caps.py, copy of
                              experiment 118) and the stored cubic coefficient of the normalising
                              change of variables (field twist.h3_max of the frozen preparation)
    scope flags               decision 3 of the round-3 design (`scope_flags`)
    candidate radii           P = PE = min(rho_geo, 1.41 / E_perp) (primary); C1 = rho_S2;
                              C2 = rho_geo; C3 = one radius per set fixed from development data
                              (passed in); secondary readings with no bar: PN, PEN, rho_cov x 0.637
                              with and without the cap, rho_self, a L^b, rho_geo and P with the
                              dense cloud, rho_geo with every record as one circuit and with no
                              fraction: functions of r3_candidates.py and r3_caps.py
    strata                    computed here, before any neighbour run: the median level shift of
                              the draws of the frozen sampler at the rung nearest P (`level_shift`)

Terms: "linearly stable" is the verdict of labeller A (src/rfi/labels.py) for displacements in the
plane. The code words `stable`, `unstable`, `undecided` are that labeller's codes.
"""
from __future__ import annotations

import math
import time

import numpy as np

import r3_lib as RL  # noqa: F401  (paths, guard, one thread per process)
import r3_candidates as C
import r3_caps as CAP

G = 2048                 # phases of the mode projections
N_FINE = 32768           # fine grid that defines the stretched time
G_LIN = 32               # phases of the linear amplification L (experiment 084)
N_FRESH = 512            # fresh draws behind L
SEED_084 = 20261226      # seed of L (experiment 084); the second key is the orbit's seed index
PAIRS = ((0, 1), (0, 2), (1, 2))

KMAX = 6                 # largest number of circuits looked for
TOL_RETURN = 1e-4        # method A: mismatch of the state at T / K (threshold of experiments 012 and 105)
TOL_FOURIER = 1e-4       # method B: amplitude outside one residue class of harmonics, relative
TOL_EIGEN = 1e-6         # method B: distance of exp(2 pi i (omega_j + m) / K) to the spectrum
N_FOURIER = 4096         # method B: samples of the orbit over one period

#: scope numbers of decision 3 (the config repeats them; `scope_flags` takes them as arguments)
SCOPE_DEFAULT = {"min_angle_distance_from_0_and_half": 0.003, "min_turns_in_horizon": 20.0, "max_line_order": 4}

#: every column that holds a predicted radius; a linearly unstable orbit gets 0 in each of them
RADIUS_COLUMNS = ("P", "PE", "rho_geo", "rho_S2", "C3", "PN", "PEN", "rho_cov_c", "rho_cov_c_PE", "rho_cov_c_PN",
                  "rho_cov", "rho_self", "aLb", "rho_geo_dense", "P_dense", "rho_geo_K1", "rho_first_prim")
#: the radii that need K and m of the primitive orbit
KM_COLUMNS = ("P", "PE", "rho_geo", "PN", "PEN", "rho_geo_dense", "P_dense", "rho_first_prim")
LEVEL_SHIFT_DEFAULT = 0.05       # a median level shift above this at the rung nearest P: "large displacement"


# ---------------------------------------------------------------------------------------------
# linearised flow along the orbit: copies of experiments 104 and 105
# ---------------------------------------------------------------------------------------------
def omega_matrix(masses):
    w = np.diag(np.repeat(np.asarray(masses, dtype=float), 2))
    z = np.zeros((6, 6))
    return np.block([[z, w], [-w, z]])


def stretch_weight(q):
    r2 = np.stack([np.sum((q[..., j, :] - q[..., i, :]) ** 2, axis=-1) for i, j in PAIRS], axis=-1)
    return np.sum(1.0 / r2, axis=-1) ** (-0.75)


def _variational_grid(x0, masses, times):
    """x(t) and Phi(t) at the given increasing times (first-order variational equations)."""
    from rfi import dynamics as dyn
    ta = dyn.integrator(2, 1, 0, 1e-18)
    ta.time = 0.0
    ta.pars[:] = masses
    ta.state[:12] = x0
    ta.state[12:] = np.eye(12).ravel()
    return np.asarray(ta.propagate_grid(np.asarray(times, dtype=float))[-1])


def _record_modes(Mm, omega, J=None):
    """Eigenvectors of M = R(-theta) Phi(T) nearest to exp(2 pi i omega_j), j = 1, 2. With J: also
    normalised to Omega(a_j, b_j) = sigma_j / 2 and the Krein signs."""
    ev, Vv = np.linalg.eig(Mm)
    modes, sig, used = [], [], set()
    _record_modes.eig_miss = 0.0          # largest |eigenvalue - exp(2 pi i omega_j)| of the last call
    for jm in range(2):
        target = np.exp(2j * np.pi * omega[jm])
        i = min((i_ for i_ in range(12) if i_ not in used), key=lambda i_: abs(ev[i_] - target))
        used.add(i)
        _record_modes.eig_miss = max(_record_modes.eig_miss, float(abs(ev[i] - target)))
        v = Vv[:, i]
        if J is None:
            modes.append(v)
            continue
        s = float(v.real @ J @ v.imag)
        modes.append(v / math.sqrt(2.0 * abs(s)))
        sig.append(1 if s > 0 else -1)
    return modes, sig


def mode_projections(orb, omega, with_shape=False):
    """c (G, 2, 4) complex, phase weights w (G,), Krein signs from the monodromy matrix, kappa_1,
    kappa_2 of one orbit. Copy of experiments/105_refine_geometry/g01_cmodes.py::mode_projections.
    orb: the field `orb` of a prep row; omega: the stored stability angles.
    Added for round 3 (the copied arithmetic is unchanged): `eig_miss`, the largest distance
    between a chosen eigenvalue and exp(2 pi i omega_j); with_shape: `shape`, the points of the
    shape functional of E_perp (r3_caps.shape_points) from the same states, flow and modes."""
    from rfi import dynamics as dyn
    from rfi import neighbourhood as nb
    masses = np.asarray(orb["masses"], dtype=float)
    x0 = np.asarray(orb["state0"], dtype=float)
    T, theta, ell, u = float(orb["period"]), float(orb["relative_rotation"]), orb["ell"], orb["u"]
    J = omega_matrix(masses)
    fine = dyn.propagate(x0, masses, T, 2, grid=T * np.arange(N_FINE + 1) / N_FINE)
    gf = stretch_weight(fine[:, :6].reshape(-1, 3, 2))
    sf = np.concatenate([[0.0], np.cumsum(0.5 * (1.0 / gf[1:] + 1.0 / gf[:-1]))]) / N_FINE
    treg = np.interp(np.arange(G) * sf[-1] / G, sf, np.arange(N_FINE + 1) / N_FINE)
    times = np.concatenate([treg, [1.0]])
    tu, inv = np.unique(times, return_inverse=True)
    res = _variational_grid(x0, masses, tu * T)
    full = res[inv]
    X, Phi = full[:, :12], full[:, 12:].reshape(-1, 12, 12)
    Xg, Pg = X[:G], Phi[:G]
    wg = stretch_weight(Xg[:, :6].reshape(-1, 3, 2)) * sf[-1] / G
    wg = wg / wg.sum()
    Mm = dyn.rotation_matrix(-theta, 2) @ Phi[G]
    modes, sig = _record_modes(Mm, omega, J)
    eig_miss = float(_record_modes.eig_miss)
    c = np.empty((G, 2, 4), dtype=complex)
    for i in range(G):
        Bn = nb.normal_basis(Xg[i], masses, 2, ell, u)
        if Bn.shape[1] != 4:
            raise RuntimeError(f"normal space of dimension {Bn.shape[1]} at grid point {i}")
        for m in range(2):
            c[i, m] = Bn.T @ (J @ (Pg[i] @ modes[m]))
    k1 = float(((np.abs(c[:, 0]) ** 2).sum(axis=1) / 4.0) @ wg)
    k2 = float(((np.abs(c[:, 1]) ** 2).sum(axis=1) / 4.0) @ wg)
    out = {"c": c, "w": wg, "sigma": sig, "kappa_1": k1, "kappa_2": k2, "eig_miss": eig_miss}
    if with_shape:
        out["shape"] = CAP.shape_points(Xg, Pg, np.array(modes), masses, float(ell))
    return out


def shape_jac(x, ell):
    q = x[:6].reshape(3, 2)
    S = np.zeros((3, 12))
    for a, (i, j) in enumerate(PAIRS):
        d = q[i] - q[j]
        r = np.linalg.norm(d)
        S[a, 2 * i:2 * i + 2] = d / r
        S[a, 2 * j:2 * j + 2] = -d / r
    return S / ell


def lin_amplification(w0, phase, Mm, A, n_half, n_per):
    """Experiment 084, d01_linear_departure.amplification, at two horizons. Returns (D, 2).
    Copy of experiments/104_dev_master/m02_linear.py::lin_amplification."""
    D = len(w0)
    first, run_h, run_f = np.zeros(D), np.zeros(D), np.zeros(D)
    gi = np.arange(G_LIN) / G_LIN
    w = w0.T.copy()
    for n in range(n_per + 2):
        e = np.linalg.norm(np.einsum("gak,kd->gad", A, w), axis=1)
        t = n + gi[:, None] - phase[None, :]
        ok = t >= 0
        m1, mh, mf = ok & (t < 1.0), ok & (t <= n_half), ok & (t <= n_per)
        if m1.any():
            first = np.maximum(first, np.where(m1, e, 0.0).max(axis=0))
        if mh.any():
            run_h = np.maximum(run_h, np.where(mh, e, 0.0).max(axis=0))
        if mf.any():
            run_f = np.maximum(run_f, np.where(mf, e, 0.0).max(axis=0))
        w = Mm @ w
    return np.column_stack([run_h / first, run_f / first])


def linear_L(orb, seed_index, n_final, n_half):
    """L of experiment 084 at the horizon n_final (and at n_half): the median, over 512 fresh draws
    from numpy.random.default_rng([20261226, seed_index]), of the largest first-order shape
    excursion over the horizon divided by the largest over the first period. Copy of steps A (the
    grid of 32 phases) and E of experiments/104_dev_master/m02_linear.py::work."""
    from rfi import dynamics as dyn
    from rfi import neighbourhood as nb
    masses = np.asarray(orb["masses"], dtype=float)
    x0 = np.asarray(orb["state0"], dtype=float)
    T, theta, ell, u = float(orb["period"]), float(orb["relative_rotation"]), orb["ell"], orb["u"]
    tl = np.arange(G_LIN + 1) / G_LIN
    res = _variational_grid(x0, masses, tl * T)
    Xl, Pl = res[:, :12], res[:, 12:].reshape(-1, 12, 12)
    Mm = dyn.rotation_matrix(-theta, 2) @ Pl[G_LIN]
    A = np.zeros((G_LIN, 3, 12))
    for i in range(G_LIN):
        xg = Xl[i]
        S = shape_jac(xg, ell)
        q_, v_ = xg[:6].reshape(3, 2), xg[6:].reshape(3, 2)
        fld = np.concatenate([v_.ravel(), nb.accelerations(q_, masses).ravel()])
        cc = S @ fld
        nc = np.linalg.norm(cc)
        Q = np.eye(3) - (np.outer(cc, cc) / nc ** 2 if nc > 0 else 0.0)
        A[i] = Q @ S @ Pl[i]
    rngl = np.random.default_rng([SEED_084, int(seed_index)])
    gidx = rngl.integers(0, G_LIN, N_FRESH)
    xil = rngl.standard_normal((N_FRESH, 4))
    xil /= np.linalg.norm(xil, axis=1)[:, None]
    bases = {i: nb.normal_basis(Xl[i], masses, 2, ell, u) for i in set(gidx.tolist())}
    w0 = np.array([np.linalg.solve(Pl[i], bases[i] @ v) for i, v in zip(gidx, xil)])
    n_per, n_half = int(n_final), int(n_half)
    amps = np.concatenate([lin_amplification(w0[b:b + 128], gidx[b:b + 128] / G_LIN, Mm, A, n_half, n_per)
                           for b in range(0, N_FRESH, 128)])
    return {"L_final": float(np.median(amps[:, 1])), "L_half": float(np.median(amps[:, 0]))}


# ---------------------------------------------------------------------------------------------
# K and m of the primitive orbit, two calculations
# ---------------------------------------------------------------------------------------------
def primitive_state_return(orb, omega):
    """Method A. Copy of experiments/105_refine_geometry/g06_primitive.py::work.

    Integrates the first-order variational equations to T / K for K = 1 .. 6. For each K it fits
    the rotation angle a_K that brings x(T / K) back to x(0) and takes the mismatch
    max(|dq| / ell, |dv| / u) with the same body labels. For K > 1 with a mismatch below 1e-4 it
    forms M_K = R(-a_K) Phi(T / K), applies it to the two mode vectors of the record (eigenvectors
    of M_1) and reads omega'_j = arg(<v_j, M_K v_j> / <v_j, v_j>) / (2 pi) and
    m_j = round(K omega'_j - omega_j). K = the largest accepted number of circuits."""
    from rfi import dynamics as dyn
    masses = np.asarray(orb["masses"], dtype=float)
    x0 = np.asarray(orb["state0"], dtype=float)
    T, theta, ell, u = float(orb["period"]), float(orb["relative_rotation"]), float(orb["ell"]), float(orb["u"])
    times = sorted(set(1.0 / K for K in range(1, KMAX + 1)))
    res = _variational_grid(x0, masses, np.array([0.0] + times) * T)[1:]
    at = {round(1.0 / t): (r[:12], r[12:].reshape(12, 12)) for t, r in zip(times, res)}
    scale = np.concatenate([np.full(6, ell), np.full(6, u)])
    zc0 = (x0 / scale).reshape(6, 2) @ np.array([1.0, 1j])
    M1 = dyn.rotation_matrix(-theta, 2) @ at[1][1]
    modes, _ = _record_modes(M1, omega)
    out = {"K": 1, "m": (0, 0), "omega_prim": (float(omega[0]), float(omega[1])), "mode_residual": 0.0,
           "angle_defect": 0.0, "rotation": float(theta), "mismatch": {}}
    for K in range(1, KMAX + 1):
        xk, Pk = at[K]
        zc = (xk / scale).reshape(6, 2) @ np.array([1.0, 1j])
        a = float(np.angle(np.sum(np.conj(zc0) * zc)))
        d = (dyn.rotation_matrix(-a, 2) @ xk - x0) / scale
        mis = float(np.abs(d).max())
        out["mismatch"][K] = mis
        if K > 1 and mis < TOL_RETURN:
            MK = dyn.rotation_matrix(-a, 2) @ Pk
            om_p, m, resid, defect = [], [], 0.0, 0.0
            for jm in range(2):
                v = modes[jm]
                mu = (np.conj(v) @ (MK @ v)) / (np.conj(v) @ v)
                resid = max(resid, float(np.linalg.norm(MK @ v - mu * v) / np.linalg.norm(v)))
                w = (np.angle(mu) / (2 * math.pi)) % 1.0
                mj = int(round(K * w - omega[jm]))
                defect = max(defect, abs(K * w - omega[jm] - mj))
                om_p.append(float(w))
                m.append(mj)
            out.update(K=K, m=(m[0], m[1]), omega_prim=(om_p[0], om_p[1]), mode_residual=resid,
                       angle_defect=float(defect), rotation=a)
    return out


def _wrap(a):
    return float((a + math.pi) % (2.0 * math.pi) - math.pi)


def primitive_fourier(orb, omega):
    """Method B, written for this pipeline; it shares no step with method A except the equations
    of motion and the stored angles omega.

    K and the rotation per circuit from the Fourier content of the orbit. The record satisfies
    z_b(t + T) = exp(i theta) z_b(t) for the complex position z_b = x_b + i y_b of each body in
    the centre-of-mass frame, so w_b(t) = z_b(t) exp(-i theta t / T) has period T and harmonics
    p = 0, +-1, ... If the record is K circuits of a shorter orbit, z_b(t + T / K) = exp(i a) z_b(t)
    and only harmonics with (theta + 2 pi p) / K = a (mod 2 pi) occur: one residue class r of p
    modulo K, the same for the three bodies. The orbit is sampled on 4,096 equal steps of one
    period; P_p = sum_b m_b |Fourier coefficient p of w_b|^2. K = the largest K from 1 to 6 for
    which sqrt(1 - (largest class sum of P) / (sum of P)) < 1e-4, and a = (theta + 2 pi r) / K.

    m from the spectrum of M_K = R(-a) Phi(T / K). Since M = R(-theta) Phi(T) = M_K^K, the
    multiplier of M_K that belongs to mode j is exp(2 pi i (omega_j + m_j) / K) for one m_j of
    0 .. K - 1. m_j = the m whose candidate lies nearest to an eigenvalue of M_K; it is accepted
    when that distance is below 1e-6 and the next candidate is at least ten times farther. If it is
    not accepted, m is None (the pipeline then abstains)."""
    from rfi import dynamics as dyn
    masses = np.asarray(orb["masses"], dtype=float)
    x0 = np.asarray(orb["state0"], dtype=float)
    T, theta = float(orb["period"]), float(orb["relative_rotation"])
    n = N_FOURIER
    arr = dyn.propagate(x0, masses, T, 2, grid=T * np.arange(n + 1) / n)[:n]
    q = arr[:, :6].reshape(n, 3, 2)
    z = q[..., 0] + 1j * q[..., 1]
    w = z * np.exp(-1j * theta * np.arange(n) / n)[:, None]
    coef = np.fft.fft(w, axis=0) / n
    p = np.rint(np.fft.fftfreq(n, 1.0 / n)).astype(int)
    P = (np.abs(coef) ** 2) @ masses
    total = float(P.sum())
    out = {"K": 1, "m": (0, 0), "rotation": _wrap(theta), "off_class": {}, "eigen_distance": 0.0, "residue": 0}
    for K in range(KMAX, 0, -1):
        cls = np.bincount(p % K, weights=P, minlength=K)
        r = int(np.argmax(cls))
        off = math.sqrt(max(0.0, 1.0 - float(cls[r]) / total))
        out["off_class"][K] = off
        if off < TOL_FOURIER and out["K"] == 1 and K > 1:
            out["K"], out["residue"] = K, r
    K = out["K"]
    if K == 1:
        return out
    a = _wrap((theta + 2.0 * math.pi * out["residue"]) / K)
    out["rotation"] = a
    _, Pk = dyn.flow_and_jacobian(x0, masses, T / K, 2)
    ev = np.linalg.eigvals(dyn.rotation_matrix(-a, 2) @ Pk)
    m, worst = [], 0.0
    for jm in range(2):
        dist = sorted((float(np.min(np.abs(ev - np.exp(2j * np.pi * (omega[jm] + mm) / K)))), mm) for mm in range(K))
        ok = dist[0][0] < TOL_EIGEN and dist[1][0] >= 10.0 * max(dist[0][0], 1e-12)
        m.append(dist[0][1] if ok else None)
        worst = max(worst, dist[0][0])
    out["m"] = (m[0], m[1])
    out["eigen_distance"] = worst
    return out


def primitive(orb, omega):
    """The three calculations and their verdict. Returns a flat dict: K_A, m1_A, m2_A, K_B, m1_B,
    m2_B, K_C, m1_C, m2_C, km_agree, K, m_1, m_2 (the agreed values; None when the calculations
    disagree) and quality numbers. Agreement: the same K, and the same m modulo K (only m modulo K
    enters a radius)."""
    A = primitive_state_return(orb, omega)
    B = primitive_fourier(orb, omega)
    Cc = CAP.cover_of_record(orb, omega)
    K = int(A["K"])
    agree = bool(A["K"] == B["K"] == Cc["K"]
                 and all(mb is not None and (int(ma) - int(mb)) % K == 0 and (int(ma) - int(mc)) % K == 0
                         for ma, mb, mc in zip(A["m"], B["m"], Cc["m"])))
    return {"K_A": int(A["K"]), "m1_A": int(A["m"][0]), "m2_A": int(A["m"][1]),
            "K_B": int(B["K"]), "m1_B": B["m"][0], "m2_B": B["m"][1],
            "K_C": int(Cc["K"]), "m1_C": int(Cc["m"][0]), "m2_C": int(Cc["m"][1]),
            "alignment_C": float(Cc["alignment"]), "angle_defect_C": float(Cc["angle_defect"]),
            "km_agree": int(agree), "K": K if agree else None,
            "m_1": int(A["m"][0]) if agree else None, "m_2": int(A["m"][1]) if agree else None,
            "mismatch_A_at_K": float(A["mismatch"][K]),
            "smallest_mismatch_A_other_K": float(min((v for k, v in A["mismatch"].items() if k > K), default=math.nan)),
            "mode_residual_A": float(A["mode_residual"]), "angle_defect_A": float(A["angle_defect"]),
            "off_class_B_at_K": float(B["off_class"][B["K"]]),
            "smallest_off_class_B_other_K": float(min((v for k, v in B["off_class"].items() if k > B["K"]), default=math.nan)),
            "eigen_distance_B": float(B["eigen_distance"]),
            "rotation_A": float(A["rotation"]), "rotation_B": float(B["rotation"]),
            "rotation_difference": abs(_wrap(A["rotation"] - B["rotation"]))}


# ---------------------------------------------------------------------------------------------
# scope (decision 3)
# ---------------------------------------------------------------------------------------------
def angle_distance(omega):
    """Smallest distance of a stability angle, as stored, from a multiple of 1/2 (from 0 and from 1/2)."""
    return float(min(abs(float(w) - round(2.0 * float(w)) / 2.0) for w in omega))


def turns(omega, n_periods):
    """N x min(omega_j, 1 - omega_j), the smaller of the two modes: turns of the slower stability
    angle within the horizon."""
    return float(min(int(n_periods) * min(float(w), 1.0 - float(w)) for w in omega))


def scope_flags(linearly_stable, twist_ok, omega, K, m, n_periods, scope=None, readings=None):
    """The five conditions of decision 3 and their conjunction. All are computed from the orbit
    alone. A condition that cannot be evaluated (no twist) is None, and the orbit is then not in
    scope. readings: when the calculations of K and m disagree (K is None), the list of the (K, m)
    that each calculation gave; the orbit then counts as "not on a line" only if it sits on a line
    under none of them (decision U5: the primary abstains for such an orbit and the abstention is
    counted; the orbit does not leave the scope because a calculation of the pipeline failed).
        scope_linearly_stable   verdict "linearly stable"
        scope_twist_ok          twist status "ok"
        scope_off_line          the orbit does not sit on a line of order <= 4 (r3_candidates.sits_on_a_line)
        scope_angle_margin      both angles at least 0.003 from 0 and from 1/2
        scope_turns             N x min(omega_j, 1 - omega_j) >= 20 for both j
    out_of_scope_only_turns: the first four hold and the fifth does not."""
    s = dict(SCOPE_DEFAULT)
    s.update(scope or {})
    f = {"scope_linearly_stable": None if linearly_stable is None else int(bool(linearly_stable)),
         "scope_twist_ok": int(bool(twist_ok)), "scope_off_line": None, "scope_angle_margin": None,
         "scope_turns": None, "angle_distance_min": None, "turns_min": None}
    if twist_ok and omega is not None:
        f["angle_distance_min"] = angle_distance(omega)
        f["turns_min"] = turns(omega, n_periods)
        f["scope_angle_margin"] = int(f["angle_distance_min"] >= float(s["min_angle_distance_from_0_and_half"]))
        f["scope_turns"] = int(f["turns_min"] >= float(s["min_turns_in_horizon"]))
        if K is not None:
            f["scope_off_line"] = int(not C.sits_on_a_line(omega, K, m, int(s["max_line_order"])))
        elif readings:
            f["scope_off_line"] = int(not any(C.sits_on_a_line(omega, k_, m_, int(s["max_line_order"])) for k_, m_ in readings))
    first4 = [f["scope_linearly_stable"], f["scope_twist_ok"], f["scope_off_line"], f["scope_angle_margin"]]
    f["in_scope"] = int(all(v == 1 for v in first4) and f["scope_turns"] == 1)
    f["out_of_scope_only_turns"] = int(all(v == 1 for v in first4) and f["scope_turns"] == 0)
    return f


# ---------------------------------------------------------------------------------------------
# one orbit
# ---------------------------------------------------------------------------------------------
def verdict_of(prep_row, stored=None, stored_is_verdict=False):
    """(code, source). The verdict of the state that is used (labeller A at rung 0 inside the
    frozen prep worker) when the labeller gave one. For an orbit of the opened family the function
    `rfi.labels.label_record` refuses while RFI_UNSEAL_LOCKBOX is unset (code `sealed`). The
    verdict is then the field `label_direct` of the prep row (the rung-0 runs and the rung-0
    decision of the same labeller, called function by function in r3_workers.label_direct, after
    the freeze).
    The stored rung-0 label of opening 1 for the catalogue state (`stored`) is the verdict ONLY
    when the set says label_source = stored_opened_family (`stored_is_verdict`; the rehearsal of
    the earlier rule). With any other label source a stored label is carried beside the computed
    one and never replaces it: an orbit without a computed verdict has no verdict and counts as
    undecided (review finding leakage-6; PROTOCOL_ROUND3.md section 8.5)."""
    lab = (prep_row.get("label") or {}).get("verdict")
    if lab in ("stable", "unstable", "undecided"):
        return lab, "labeller A, rung 0, state used (frozen prep worker)"
    direct = (prep_row.get("label_direct") or {}).get("verdict")
    if direct in ("stable", "unstable", "undecided"):
        return direct, "labeller A, rung 0, state used (its rung-0 functions called by r3_workers.label_direct)"
    if stored_is_verdict and stored is not None and stored.get("verdict") in ("stable", "unstable", "undecided"):
        return stored["verdict"], "stored rung-0 label of opening 1, catalogue state (labels.jsonl)"
    return None, "none"


def candidate_radii(omega, sigma, tau, U, c, w, kappa_exact, L, K, m, cov_const=C.COV_C_TUNED):
    """The radii of experiment 106 of one linearly stable orbit with twist status ok. K None (the
    calculations of K and m disagree): the three radii that use K and m are NaN."""
    cov = C.rho_cov(omega, sigma, tau, c, w, 1.0)
    out = {"rho_S2": C.rho_S2(omega, sigma, tau, U, kappa_exact),
           "rho_cov": cov, "rho_cov_c": cov_const * cov,
           "rho_self": C.rho_self(omega, sigma, tau, U, kappa_exact),
           "aLb": C.rho_aLb(L),
           "rho_geo_K1": C.rho_geo(omega, sigma, tau, U, c, w, 1, (0, 0))}
    if K is None:
        out.update(rho_geo=math.nan, rho_geo_dense=math.nan, rho_first_prim=math.nan)
    else:
        out["rho_geo"] = C.rho_geo(omega, sigma, tau, U, c, w, K, m)
        out["rho_geo_dense"] = C.rho_geo(omega, sigma, tau, U, c, w, K, m, seed=C.COV_SEED, ndir=C.COV_NDIR, phase_step=1)
        out["rho_first_prim"] = C.rho_geo(omega, sigma, tau, U, c, w, K, m, 1.0, 1.0, 1.0)
    return out


def capped_radii(rad, mp, omega, h3_max, kappa_exact, rigid=False, c_e=CAP.C_E, c_n=CAP.C_N, which=CAP.PRIMARY):
    """The caps of experiment 118 and every capped radius, from the radii of `candidate_radii` and
    the mode projections with their shape points (`mode_projections(..., with_shape=True)`).
    Returns a flat dict: E_perp, E_perp_dense, h3_max, N3, cap_E, cap_N, PE, PN, PEN, rho_cov_c_PE,
    rho_cov_c_PN, PE_binds, PN_binds, P (the primary: `which`, named in primary_name), P_dense, and
    what r3_caps.e_perp_checked reports of E_perp."""
    e, info = CAP.e_perp_checked(mp["c"], mp["w"], mp["shape"], mp["eig_miss"], rigid=rigid, omega=omega)
    hull = dict(mp["shape"], shape_points=CAP.hull_vertices(mp["shape"]["shape_points"]))     # dense reading only
    e_dense, _ = CAP.e_perp_checked(mp["c"], mp["w"], hull, mp["eig_miss"], rigid=rigid, omega=omega,
                                    seed=CAP.COV_SEED, ndir=CAP.COV_NDIR, phase_step=1, chunk=8)
    n3 = CAP.N3(h3_max, kappa_exact)
    r = CAP.radii_of_orbit(rad["rho_geo"], rad["rho_S2"], rad["rho_cov_c"], e, n3, c_e, c_n)
    out = {"E_perp": e, "E_perp_dense": e_dense, "h3_max": None if h3_max is None else float(h3_max), "N3": n3,
           "cap_E": r["cap_E"], "cap_N": r["cap_N"], "PE": r["PE"], "PN": r["PN"], "PEN": r["PEN"],
           "rho_cov_c_PE": r["rho_cov_c_PE"], "rho_cov_c_PN": r["rho_cov_c_PN"],
           "PE_binds": int(r["PE_binds"]), "PN_binds": int(r["PN_binds"]),
           "P": CAP.primary(rad["rho_geo"], e, n3, which, c_e, c_n), "primary_name": which,
           "P_dense": CAP.capped(rad["rho_geo_dense"], CAP.cap_E(e_dense, c_e)) if which == "PE" else math.nan,
           "E_perp_turning_points": info["turning_points"], "E_perp_eig_miss": info["eig_miss"],
           "E_perp_report_apart": int(bool(info["report_apart"])), "E_perp_reason": info["reason"]}
    return out


def level_shift_at(orb, radius, ladder, n_neighbours, base_seed, phase_mode="uniform"):
    """The median level shift of the draws of the frozen sampler at the rung of `ladder` nearest
    to `radius` in log distance (the lower rung on a tie; the top rung for an infinite radius).
    Level shift of a draw: the size of the correction that puts the drawn neighbour back on the
    energy and angular-momentum level of the orbit, divided by rho
    (rfi.neighbourhood.sample_neighbour, field `level_shift`). The draws are those of the
    neighbour runs of the rung: the same base seed, orbit id, rung index and draw index. Nothing
    is integrated except the orbit itself up to each base point. None when the radius is not a
    positive number."""
    from rfi import neighbourhood as nb
    if radius is None or not (float(radius) > 0.0):
        return None
    ladder = [float(r) for r in ladder]
    j = len(ladder) - 1 if math.isinf(float(radius)) else int(np.argmin([abs(math.log(r / float(radius))) for r in ladder]))
    shifts = [float(nb.sample_neighbour(orb, ladder[j], j, k, int(base_seed), phase_mode)[1]["level_shift"])
              for k in range(int(n_neighbours))]
    return {"rung_index": j, "rung": ladder[j], "median": float(np.median(shifts)), "max": float(np.max(shifts)),
            "n_draws": len(shifts)}


def predict_orbit(item):
    """Worker entry point (rfi.jobs.run). item:
        id, set, prep (a row of prep.jsonl with status ok), stored_label (or None),
        stored_is_verdict (true only for label_source = stored_opened_family),
        n_periods, mid, long ({"n_periods", "mid"} or None), lin_seed_index, scope (numbers),
        numbers ({"rho_cov_constant", "C_E", "C_N", "primary", "C3"}; C3 is the one radius of the
        set fixed from development data, or None),
        level_shift ({"ladder", "n_neighbours", "base_seed", "phase_mode", "threshold"} or None),
        extra (dict copied into the row: stratum, family parameters, ...).
    Returns one flat JSON row. Nothing of a neighbour run is read."""
    import label_v2 as V2
    t0 = time.process_time()
    p, orb = item["prep"], item["prep"]["orb"]
    num = item.get("numbers") or {}
    row = {"id": item["id"], "set": item["set"], "orbit_id": item["id"], "lin_seed_index": int(item["lin_seed_index"]),
           "n_periods": int(item["n_periods"]), "mid": int(item["mid"]),
           "n_periods_long": int(item["long"]["n_periods"]) if item.get("long") else None}
    row.update(item.get("extra") or {})
    try:
        verdict, vsrc = verdict_of(p, item.get("stored_label"), bool(item.get("stored_is_verdict")))
        tw = p.get("twist") or {}
        twist_ok = tw.get("status") == "ok"
        stable = None if verdict in (None, "undecided") else (verdict == "stable")
        lab_used = p.get("label_direct") if (p.get("label") or {}).get("verdict") == "sealed" else p.get("label")
        row.update({"verdict": verdict, "verdict_source": vsrc, "linearly_stable": None if stable is None else int(stable),
                    "margin_state_used": (lab_used or {}).get("margin"),
                    "margin_stored": (item.get("stored_label") or {}).get("margin"),
                    "verdict_stored": (item.get("stored_label") or {}).get("verdict"),
                    "margin_reduced_map": tw.get("margin_reduced_map"),
                    "twist_status": tw.get("status"), "twist_first_pass_status": tw.get("first_pass_status"),
                    "twist_shifted_start": int((tw.get("multi") or {}).get("chosen_shift") is not None),
                    "twist_after_the_label_of_the_state_used": int(bool(p.get("twist_attempted_after_label_direct"))),
                    "m1": orb["masses"][0], "m2": orb["masses"][1], "m3": orb["masses"][2],
                    "T": orb["period"], "relative_rotation": orb["relative_rotation"],
                    "steps_per_period": orb["steps_per_period"], "samples_per_period": orb["samples_per_period"],
                    "closure_used": (p.get("refine") or {}).get("closure_used"),
                    "refine_accepted": (p.get("refine") or {}).get("accepted")})
        if row["verdict_stored"] is not None:
            row["verdict_equals_stored"] = int(row["verdict_stored"] == verdict)
        row["mu"] = float(V2.orbit_context(orb)["mu"])
        for k in RADIUS_COLUMNS:
            row[k] = math.nan
        omega = K = m = readings = None
        if twist_ok:
            omega = [float(x) for x in tw["omega"]]
            sigma = [int(s) for s in tw["sigma"]]
            tau = np.asarray(tw["tau"], dtype=float)
            U = float(tw["action_unit"])
            row.update({"omega_1": omega[0], "omega_2": omega[1], "sigma_1": sigma[0], "sigma_2": sigma[1],
                        "tau_11": tau[0, 0], "tau_12": tau[0, 1], "tau_21": tau[1, 0], "tau_22": tau[1, 1], "U": U})
            mp = mode_projections(orb, omega, with_shape=True)
            row.update({"kappa_1": mp["kappa_1"], "kappa_2": mp["kappa_2"], "kappa_exact": mp["kappa_1"] + mp["kappa_2"],
                        "sigma_from_monodromy_equals_stored": int(list(mp["sigma"]) == sigma)})
            lin = linear_L(orb, item["lin_seed_index"], item["n_periods"], item["mid"])
            row.update({"L": lin["L_final"], "L_half": lin["L_half"]})
            pr = primitive(orb, omega)
            row.update(pr)
            if pr["km_agree"]:
                K, m = pr["K"], (pr["m_1"], pr["m_2"])
            else:
                readings = [(pr["K_A"], (pr["m1_A"], pr["m2_A"])), (pr["K_C"], (pr["m1_C"], pr["m2_C"]))]
                if pr["m1_B"] is not None and pr["m2_B"] is not None:
                    readings.append((pr["K_B"], (pr["m1_B"], pr["m2_B"])))
        row.update(scope_flags(stable, twist_ok, omega, K, m, item["n_periods"], item.get("scope"), readings))
        if item.get("long") and omega is not None:
            row["turns_min_long"] = turns(omega, item["long"]["n_periods"])
        # ---- the prediction
        if stable is None:
            row.update(prediction_kind="abstain", abstain_reason="no decided verdict")
        elif not stable:
            for k in RADIUS_COLUMNS:
                row[k] = 0.0            # "not regular at any rung"
            if "NN" in row:
                row["NN"] = 0.0         # the reported comparator NN follows the same rule for a linearly unstable orbit
            row.update(prediction_kind="not_regular", abstain_reason="")
        elif not twist_ok:
            row.update(prediction_kind="abstain", abstain_reason=f"twist status {tw.get('status')}")
        else:
            rad = candidate_radii(omega, sigma, tau, U, mp["c"], mp["w"], row["kappa_exact"], row["L"], K, m,
                                  float(num.get("rho_cov_constant", C.COV_C_TUNED)))
            row.update(rad)
            row.update(capped_radii(rad, mp, omega, tw.get("h3_max"), row["kappa_exact"], rigid=bool(orb.get("rigid")),
                                    c_e=float(num.get("C_E", CAP.C_E)), c_n=float(num.get("C_N", CAP.C_N)),
                                    which=str(num.get("primary", CAP.PRIMARY))))
            row["C3"] = math.nan if num.get("C3") is None else float(num["C3"])
            s2, pair = C.twist_reach(omega, sigma, tau, U, False)
            row["S2"], row["S2_pair"] = s2, "" if pair is None else "%d,%d,%d,%d" % pair
            if item.get("long"):
                row["L_long"] = linear_L(orb, item["lin_seed_index"], item["long"]["n_periods"], item["long"]["mid"])["L_final"]
                row["aLb_long"] = C.rho_aLb(row["L_long"])
            reason = ""
            if K is None:
                reason = "K and m: the calculations disagree"
            elif row["scope_off_line"] == 0:
                reason = "the orbit sits on a line of order <= 4"
                for k in KM_COLUMNS:
                    row[k] = math.nan
            elif math.isnan(row["rho_geo"]):
                reason = "rho_geo undefined (non-finite input)"
            elif math.isnan(row["P"]):
                reason = "the cap of the primary is undefined: " + (row["E_perp_reason"] or "cap not a positive finite number")
            row.update(prediction_kind="radius", abstain_reason=reason,
                       P_abstains=int(bool(reason)), P_infinite=int(math.isinf(row["rho_geo"])))
            ls = item.get("level_shift")
            if ls:
                got = level_shift_at(orb, row["P"], ls["ladder"], ls["n_neighbours"], ls["base_seed"], ls.get("phase_mode", "uniform"))
                thr = float(ls.get("threshold", LEVEL_SHIFT_DEFAULT))
                row.update({"level_shift_rung_index": None if got is None else got["rung_index"],
                            "level_shift_rung": None if got is None else got["rung"],
                            "level_shift_median_at_rung_nearest_P": None if got is None else got["median"],
                            "level_shift_max_at_rung_nearest_P": None if got is None else got["max"],
                            "large_displacement": None if got is None else int(got["median"] > thr)})
        row["status"] = "ok"
    except Exception as exc:  # noqa: BLE001
        row["status"] = "error"
        row["error"] = repr(exc)[:400]
    row["cpu_predict"] = time.process_time() - t0
    return RL.jsonable(row)
