"""Experiment 113: quantities of the LINEARISED motion around one orbit. DEVELOPMENT PHASE.

Everything here is computed from the orbit alone (one period of the first-order variational
equations); no neighbour run is used.

Notation (experiment 101, section 3.1; experiments/104_dev_master/README.md section 5.4)
    Phi(phi)      linearised flow from phase 0 to phase phi (12 x 12)
    M             R(-theta) Phi(T), the monodromy matrix with the relative rotation removed
    v_j           mode vector of stability angle omega_j: eigenvector of M, normalised to
                  Omega(Re v_j, Im v_j) = sigma_j / 2
    c_j(phi)      B(phi)^T Jhat Phi(phi) v_j, B the frozen basis of the reduced normal space
    z_j           first-order mode amplitude of a displacement d at phase phi: d^T Jhat Phi(phi) v_j;
                  for d = rho B(phi) xi it is rho xi . c_j(phi)
A displacement with amplitudes (z_1, z_2) moves, to first order, as
    d(n + phi) = Phi(phi) 2 Re sum_j alpha_j lambda_j^n v_j,   |alpha_j| = |z_j|,
so for any real linear functional f(phi) of the displacement the largest value it can reach over
all times (both mode phases free) is
    A_f(|z_1|, |z_2|) = max over phi of 2 (|z_1| |f(phi) Phi(phi) v_1| + |z_2| |f(phi) Phi(phi) v_2|).
Functionals used:
    shape    the first-order shape excursion of experiment 084 / 101 / 104 (the vector
             Q S Phi d, S = d(r12, r13, r23) / d(state) / ell, Q the projection orthogonal to
             the tangent of the reference shape curve); its norm is maximised over unit vectors
             n of R^3 (a fixed set of 512 directions), f = n^T Q S
    theta    the angle between two bodies seen from the third (radians): for the Lagrange family
             the angle between the two smaller bodies seen from the largest
    rel_r    the relative change of one pair distance, delta r_ab / r_ab
    rel_any  the same for whichever of the three pairs gives the largest value
Each functional is reduced to a short list of points (h_1, h_2) (the corners of the upper convex
hull of all (|f Phi v_1|, |f Phi v_2|)); A_f = 2 max over the list of (|z_1| h_1 + |z_2| h_2).
"E_lin" of an orbit = the median over the fixed cloud of rays of rho_geo (128 directions, every
second of the 2,048 phases, phase weights) of A_shape per unit rho: the first-order shape
excursion per unit displacement, free of the horizon and of the polyline of the stored excursion.
"""
from __future__ import annotations

import math

import numpy as np

G = 2048
N_FINE = 32768
EVAL_STEP = 8                # the functionals are evaluated on every 8th of the 2,048 phases
N_SPHERE = 512
PAIRS = ((0, 1), (0, 2), (1, 2))


def omega_matrix(masses):
    w = np.diag(np.repeat(np.asarray(masses, dtype=float), 2))
    z = np.zeros((6, 6))
    return np.block([[z, w], [-w, z]])


def stretch_weight(q):
    r2 = np.stack([np.sum((q[..., j, :] - q[..., i, :]) ** 2, axis=-1) for i, j in PAIRS], axis=-1)
    return np.sum(1.0 / r2, axis=-1) ** (-0.75)


def shape_jac(x, ell):
    q = x[:6].reshape(3, 2)
    S = np.zeros((3, 12))
    for a, (i, j) in enumerate(PAIRS):
        d = q[i] - q[j]
        r = np.linalg.norm(d)
        S[a, 2 * i:2 * i + 2] = d / r
        S[a, 2 * j:2 * j + 2] = -d / r
    return S / ell


def angle_functional(x, apex, b, c):
    """Row f (12,) with f . d = first-order change of the angle at body `apex` from body b to body c."""
    q = x[:6].reshape(3, 2)
    f = np.zeros(12)
    for body, sgn in ((c, 1.0), (b, -1.0)):
        r = q[body] - q[apex]
        g = np.array([-r[1], r[0]]) / (r @ r)          # gradient of arg(r) with respect to r
        f[2 * body:2 * body + 2] += sgn * g
        f[2 * apex:2 * apex + 2] -= sgn * g
    return f


def rel_distance_functional(x, a, b):
    q = x[:6].reshape(3, 2)
    d = q[a] - q[b]
    f = np.zeros(12)
    f[2 * a:2 * a + 2] = d / (d @ d)
    f[2 * b:2 * b + 2] = -d / (d @ d)
    return f


def sphere_points(n=N_SPHERE):
    """n unit vectors of R^3 on a Fibonacci lattice of the upper half sphere (fixed, no seed)."""
    i = np.arange(n) + 0.5
    z = i / n
    r = np.sqrt(1.0 - z * z)
    phi = i * math.pi * (3.0 - math.sqrt(5.0))
    return np.column_stack([r * np.cos(phi), r * np.sin(phi), z])


def upper_hull(h):
    """Points of h (n, 2), all >= 0, that can maximise a1 h1 + a2 h2 for some a1, a2 >= 0."""
    h = np.asarray(h, dtype=float)
    order = np.lexsort((-h[:, 1], -h[:, 0]))             # by h1 descending, then h2 descending
    pts = []
    for p in h[order]:
        if pts and p[1] <= pts[-1][1]:
            continue                                     # dominated: smaller h1 and not larger h2
        while len(pts) >= 2:
            (x1, y1), (x2, y2) = pts[-2], pts[-1]
            if (x2 - x1) * (p[1] - y1) - (y2 - y1) * (p[0] - x1) <= 0:   # middle point on or below the chord
                pts.pop()
            else:
                break
        pts.append((float(p[0]), float(p[1])))
    return np.array(pts)


def amplitude(hull, a):
    """A_f for amplitudes a (n, 2) = (|z_1|, |z_2|): 2 max over the hull points of a . h."""
    return 2.0 * (np.atleast_2d(a) @ np.asarray(hull).T).max(axis=1)


def flow_grid(orb, fractions):
    """States and Jacobians at the given fractions of the period (any order, repeats allowed)."""
    from rfi import dynamics as dyn
    fr = np.asarray(fractions, dtype=float)
    tu, inv = np.unique(np.concatenate([[0.0], fr]), return_inverse=True)
    ta = dyn.integrator(2, 1, 0, 1e-18)
    ta.time = 0.0
    ta.pars[:] = np.asarray(orb["masses"], dtype=float)
    ta.state[:12] = np.asarray(orb["state0"], dtype=float)
    ta.state[12:] = np.eye(12).ravel()
    res = np.asarray(ta.propagate_grid(tu * float(orb["period"]))[-1])[inv][1:]
    return res[:, :12].copy(), res[:, 12:].reshape(-1, 12, 12).copy()


def frame(orb, omega, small_pair=(1, 2), apex=0):
    """Linear data of one orbit. Returns a dict:
    treg (G,) phases of the stretched grid, w (G,) weights, X (G, 12), Phi (G, 12, 12), M (12, 12),
    modes (2, 12) complex, sigma, c (G, 2, 4) complex, kappa_1, kappa_2,
    hull_shape, hull_theta, hull_rel_r (arrays (n, 2)), and the per-phase arrays behind them."""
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
    X, Phi = flow_grid(orb, np.concatenate([treg, [1.0]]))
    Xg, Pg = X[:G], Phi[:G]
    wg = stretch_weight(Xg[:, :6].reshape(-1, 3, 2)) * sf[-1] / G
    wg = wg / wg.sum()
    Mm = dyn.rotation_matrix(-theta, 2) @ Phi[G]
    ev, Vv = np.linalg.eig(Mm)
    modes, sig, used = [], [], set()
    for jm in range(2):
        target = np.exp(2j * np.pi * omega[jm])
        i = min((i_ for i_ in range(12) if i_ not in used), key=lambda i_: abs(ev[i_] - target))
        used.add(i)
        v = Vv[:, i]
        s = float(v.real @ J @ v.imag)
        modes.append(v / math.sqrt(2.0 * abs(s)))
        sig.append(1 if s > 0 else -1)
    modes = np.array(modes)
    c = np.empty((G, 2, 4), dtype=complex)
    for i in range(G):
        Bn = nb.normal_basis(Xg[i], masses, 2, ell, u)
        if Bn.shape[1] != 4:
            raise RuntimeError(f"normal space of dimension {Bn.shape[1]} at grid point {i}")
        c[i] = (Bn.T @ (J @ (Pg[i] @ modes.T))).T
    # ---- functionals on every EVAL_STEP-th phase ----
    idx = np.arange(0, G, EVAL_STEP)
    sph = sphere_points()
    b_, c_ = small_pair
    pair_index = PAIRS.index(tuple(sorted(small_pair)))
    us = np.empty((len(idx), 2, 3), dtype=complex)
    th = np.empty((len(idx), 2), dtype=complex)
    rr = np.empty((len(idx), 2), dtype=complex)
    ra = np.empty((len(idx), 3, 2), dtype=complex)
    for a, i in enumerate(idx):
        xg = Xg[i]
        S = shape_jac(xg, ell)
        q_, v_ = xg[:6].reshape(3, 2), xg[6:].reshape(3, 2)
        fld = np.concatenate([v_.ravel(), nb.accelerations(q_, masses).ravel()])
        cc = S @ fld
        nc = np.linalg.norm(cc)
        Q = np.eye(3) - (np.outer(cc, cc) / nc ** 2 if nc > 0 else 0.0)
        pv = Pg[i] @ modes.T                                # (12, 2)
        us[a] = (Q @ S @ pv).T
        th[a] = angle_functional(xg, apex, b_, c_) @ pv
        rr[a] = rel_distance_functional(xg, b_, c_) @ pv
        for ip, (i1, i2) in enumerate(PAIRS):
            ra[a, ip] = rel_distance_functional(xg, i1, i2) @ pv
    hs = np.abs(np.einsum("nk,gjk->gnj", sph, us)).reshape(-1, 2)      # (phases x directions, 2)
    return {"treg": treg, "w": wg, "X": Xg, "Phi": Pg, "M": Mm, "modes": modes, "sigma": sig, "c": c, "J": J,
            "kappa_1": float(((np.abs(c[:, 0]) ** 2).sum(axis=1) / 4.0) @ wg),
            "kappa_2": float(((np.abs(c[:, 1]) ** 2).sum(axis=1) / 4.0) @ wg),
            "hull_shape": upper_hull(hs), "hull_theta": upper_hull(np.abs(th)), "hull_rel_r": upper_hull(np.abs(rr)),
            "hull_rel_any": upper_hull(np.abs(ra).reshape(-1, 2)),
            "u_shape": us, "t_theta": th, "t_rel_r": rr, "eval_index": idx, "pair_index": pair_index}


def cloud(fr):
    """The fixed cloud of rays of rho_geo: amplitudes a (rays, 2) = |xi . c_j| per unit rho and
    normalised weights (128 directions of seed [20261228, 1], every second phase)."""
    import candidates as C
    amp, wt = C.ray_amplitudes(fr["c"], fr["w"], C.fixed_directions(C.GEO_SEED, C.GEO_NDIR), C.GEO_PHASE_STEP)
    return np.sqrt(amp), wt


def wquantile(v, w, q):
    order = np.argsort(v)
    v, w = np.asarray(v)[order], np.asarray(w)[order]
    cw = np.cumsum(w) - 0.5 * w
    cw /= w.sum()
    return np.interp(q, cw, v)


def half_weight_level(level, wt):
    """The value reached or exceeded by rays of weight 1/2 (the rule of step 4 of rho_geo)."""
    order = np.argsort(-level, kind="mergesort")
    cw = np.cumsum(wt[order])
    i = int(np.searchsorted(cw, 0.5 * cw[-1] * (1.0 - 1e-12), side="left"))
    return float(level[order][min(i, len(level) - 1)])


def orbit_linear_quantities(fr):
    """Orbit-level medians over the cloud, per unit rho: E_lin (shape), Theta_lin (radians),
    R_lin (relative change of the distance of the chosen pair), D_lin (the same for whichever pair
    gives most), with 10 % and 90 % points."""
    a, wt = cloud(fr)
    out = {}
    for name, key in (("E_lin", "hull_shape"), ("Theta_lin", "hull_theta"), ("R_lin", "hull_rel_r"), ("D_lin", "hull_rel_any")):
        v = amplitude(fr[key], a)
        out[name] = half_weight_level(v, wt)
        out[name + "_q10"], out[name + "_q90"] = (float(x) for x in wquantile(v, wt, [0.1, 0.9]))
    # the same with each mode alone (which mode carries the excursion)
    for j in (0, 1):
        aj = np.zeros_like(a)
        aj[:, j] = a[:, j]
        out["E_lin_mode%d_only" % (j + 1)] = half_weight_level(amplitude(fr["hull_shape"], aj), wt)
    return out


def lin_amplification_L(orb, fr_M, index, n_final, n_half, seed_084=20261226):
    """L of experiment 101 / 104 (step E of experiments/104_dev_master/m02_linear.py, whose two
    functions shape_jac and lin_amplification are imported and called unchanged): the median over
    512 fresh draws of (largest first-order shape excursion up to N periods) / (largest in the
    first period). Also returns the median of the numerator per unit displacement."""
    import m02_linear as M2
    from rfi import neighbourhood as nb
    masses = np.asarray(orb["masses"], dtype=float)
    ell, u = orb["ell"], orb["u"]
    Xl, Pl = flow_grid(orb, np.arange(M2.G_LIN + 1) / M2.G_LIN)
    A = np.zeros((M2.G_LIN, 3, 12))
    for i in range(M2.G_LIN):
        xg = Xl[i]
        S = M2.shape_jac(xg, ell)
        q_, v_ = xg[:6].reshape(3, 2), xg[6:].reshape(3, 2)
        fld = np.concatenate([v_.ravel(), nb.accelerations(q_, masses).ravel()])
        cc = S @ fld
        nc = np.linalg.norm(cc)
        Q = np.eye(3) - (np.outer(cc, cc) / nc ** 2 if nc > 0 else 0.0)
        A[i] = Q @ S @ Pl[i]
    rngl = np.random.default_rng([seed_084, int(index)])
    gidx = rngl.integers(0, M2.G_LIN, M2.N_FRESH)
    xil = rngl.standard_normal((M2.N_FRESH, 4))
    xil /= np.linalg.norm(xil, axis=1)[:, None]
    bases = {i: nb.normal_basis(Xl[i], masses, 2, ell, u) for i in set(gidx.tolist())}
    w0 = np.array([np.linalg.solve(Pl[i], bases[i] @ v) for i, v in zip(gidx, xil)])
    amps = np.concatenate([M2.lin_amplification(w0[b:b + 128], gidx[b:b + 128] / M2.G_LIN, fr_M, A, n_half, n_final)
                           for b in range(0, M2.N_FRESH, 128)])
    return {"L": float(np.median(amps[:, 1])), "L_half_horizon": float(np.median(amps[:, 0])),
            "L_q05_q95": np.percentile(amps[:, 1], [5, 95]).tolist()}


def neighbour_amplitudes(orb, fr, draws, base_seed):
    """First-order mode amplitudes of stored neighbours, drawn again from their seeds.
    draws: list of (rho, rho_index, k). Returns phase (n,), a (n, 2) = |z_j| (absolute, includes
    rho), with z_j = d_lin^T Jhat Phi(phase) v_j and d_lin = rho B(phase) xi (the displacement
    before the sampler's level-set correction)."""
    from rfi import neighbourhood as nb
    masses = np.asarray(orb["masses"], dtype=float)
    ph = np.empty(len(draws))
    xi = np.empty((len(draws), 4))
    for i, (_rho, j, k) in enumerate(draws):
        rng = nb._rng(base_seed, orb["id"], int(j), int(k))
        ph[i] = float(rng.random())
        v = rng.standard_normal(16)[:4]
        xi[i] = v / np.linalg.norm(v)
    _, Phi = flow_grid(orb, ph)
    a = np.empty((len(draws), 2))
    for i, (rho, _j, _k) in enumerate(draws):
        # The basis comes from an SVD null space and changes with the last bits of the state, so
        # it must be taken at the base point exactly as the sampler computes it.
        Bb = nb.normal_basis(nb.base_point(orb, float(ph[i])), masses, 2, orb["ell"], orb["u"])
        d_lin = float(rho) * (Bb @ xi[i])
        a[i] = np.abs(d_lin @ (fr["J"] @ (Phi[i] @ fr["modes"].T)))
    return ph, a
