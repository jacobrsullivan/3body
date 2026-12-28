"""Experiment 110 (round-3 test pipeline): the two caps on rho_geo, the primary PE and its readings.

STATUS ON 26 DECEMBER 2026: DEVELOPMENT PHASE. Nothing here is frozen.

This file is a COPY of the functions of experiments/118_cap_judge/final_candidates.py (called FC
below) that the decisions of LOGBOOK.md entry 17 add to the test, made so that the round-3 freeze
covers them with the rest of the pipeline. The definitions in words are in
results/118_cap_judge/frozen_candidates_v2.md, sections 2.6, 4, 5, 6, 8 and 13. Copied unchanged:
    half_weight_level, cloud_directions, _mode_squares, pareto_front, E_perp (one argument added,
    see its text), N3, cap_E, cap_N, capped, cap_binds, radii_of_orbit, primary, _rhs,
    _shape_gradient.
Rearranged, with the same arithmetic in the same order:
    shape_points(X, Phi, V, masses, ell)   the part "with_shape" of FC.linear_frame. The states X,
                                            the linearised flow Phi and the mode vectors V are
                                            passed in, because r3_predict.mode_projections has
                                            computed them already.
    e_perp_checked(...)                     FC.E_perp_of_orbit: E_perp with its undefined cases.
    cover_of_record(orb, omega)             FC.cover_of_record: K and m of the primitive orbit by
                                            the calculation that diagonalises the map of T / K.
Not in FC: hull_vertices (used for the dense reading only; see its text).
test_r3_ext.py checks that the copies return the values of the originals.

Terms
    rho_geo     the resonance reach of r3_candidates.rho_geo (comparator C2, base of the primary).
    E_perp      lowest-order excursion of the shape (the three pair distances divided by the
                orbit's size ell) per unit displacement, measured orthogonally to the curve that
                the shape of the orbit traces, reached by half of the cloud of rho_geo.
    PE          min(rho_geo, C_E / E_perp), C_E = 1.41: THE PRIMARY P of round 3 (LOGBOOK.md
                entry 17). C_E was tuned on 24 elliptic Lagrange orbits (experiment 115).
    N3          1 / sqrt(h3_max x kappa_exact), h3_max the stored field twist.h3_max of the frozen
                preparation: a quantity of the record, not of the orbit.
    PN          min(rho_geo, C_N x N3), C_N = 5.12: secondary reading, no bar.
    PEN         min(rho_geo, C_E / E_perp, C_N x N3): secondary reading, no bar.
    A cap binds on an orbit when it is strictly smaller than rho_geo there.

Return values: a float; math.nan means "undefined, abstain"; math.inf means "no limit found".
No function reads a file and none uses a measured neighbour.
"""
from __future__ import annotations

import math

import numpy as np

SHARE = 0.5                      # the share that defines rho_50
GEO_SEED, GEO_NDIR, GEO_PHASE_STEP = (20261228, 1), 128, 2      # cloud of rho_geo and of E_perp
COV_SEED, COV_NDIR = (20261227, 1), 512                         # the dense cloud
C_E = 1.41                       # excursion cap constant (experiment 115; 24 Lagrange tuning orbits)
C_N = 5.12                       # normal-form cap constant (same 24 orbits, same rule; experiment 118)
N_ANGLE = 180                    # directions orthogonal to the tangent of the shape curve
TANGENT_FLOOR = 1e-6             # a phase with |t| below this x max|t| is a turning point and is left out
EIG_TOL = 1e-4                   # largest admitted miss between an eigenvalue and exp(2 pi i omega_j)
TURN_MAX = 8                     # more turning points than this: value returned, orbit reported apart
K_MAX, K_TOL = 6, 1e-4           # a record is K circuits when the state at T / K returns to this accuracy
TOL = 1e-18                      # integrator tolerance (rfi.dynamics.integrator)
PAIRS = ((0, 1), (0, 2), (1, 2))
PRIMARY = "PE"                   # LOGBOOK.md entry 17


# ------------------------------------------------------------------------------------------------
# helpers (copies of FC)
# ------------------------------------------------------------------------------------------------
_DIRS: dict = {}


def cloud_directions(seed, n):
    """n unit vectors of R^4: rows of numpy.random.default_rng(seed).standard_normal((n, 4)),
    each divided by its length."""
    key = (tuple(int(s) for s in seed), int(n))
    if key not in _DIRS:
        z = np.random.default_rng(list(key[0])).standard_normal((key[1], 4))
        _DIRS[key] = z / np.sqrt((z * z).sum(axis=1))[:, None]
    return _DIRS[key]


def half_weight_level(values, weights, share: float = SHARE):
    """The value that rays of weight `share` reach or exceed: values sorted in decreasing order
    (a sort that keeps the order of equal values); the earliest position at which the cumulated
    weight reaches share x total x (1 - 1e-12)."""
    v = np.asarray(values, dtype=float)
    wt = np.asarray(weights, dtype=float)
    order = np.argsort(-v, kind="stable")
    cum = np.cumsum(wt[order])
    pos = int(np.searchsorted(cum, share * cum[-1] * (1.0 - 1e-12), side="left"))
    return float(v[order[min(pos, len(v) - 1)]])


def _finite(*vals):
    try:
        return all(math.isfinite(float(v)) for v in vals)
    except (TypeError, ValueError):
        return False


def _mode_squares(c, w, dirs, phase_step):
    """|xi . c_j(phi)|^2 for every kept phase and direction: (rays, 2), and ray weights summing to 1.
    Ray order: phase by phase, inside a phase direction by direction."""
    cc = np.asarray(c)[::phase_step]                       # (g, 2, 4)
    ww = np.asarray(w, dtype=float)[::phase_step]
    p = np.einsum("gjk,dk->gdj", cc, dirs)                 # (g, d, 2) complex
    sq = (p.real ** 2 + p.imag ** 2).reshape(-1, 2)
    wt = np.repeat(ww, len(dirs))
    return sq, wt / wt.sum()


def pareto_front(points):
    """The points of an (n, 2) array of non-negative numbers that no other point exceeds in both
    coordinates. The largest a_1 h_1 + a_2 h_2 with a_1, a_2 >= 0 is attained on them."""
    p = np.asarray(points, dtype=float)
    p = p[np.lexsort((-p[:, 1], -p[:, 0]))]              # one coordinate falling, then the other
    run = np.maximum.accumulate(p[:, 1])
    keep = np.ones(len(p), dtype=bool)
    keep[1:] = p[1:, 1] > run[:-1]
    return p[keep]


def hull_vertices(points):
    """NOT in FC; used for the dense reading only (512 directions on all phases, about a million
    rays), where the full Pareto front costs tens of seconds per orbit. The vertices of the upper
    convex hull of an (n, 2) array of non-negative points. For a_1, a_2 >= 0 the largest
    a_1 h_1 + a_2 h_2 over all points is attained at one of them, so E_perp computed on these
    vertices equals E_perp computed on all points up to rounding (test_r3_ext.py compares the two
    on development orbits). The primary uses every point, as FC does."""
    p = np.unique(np.asarray(points, dtype=float), axis=0)          # sorted by h_1, then h_2
    if len(p) <= 2:
        return p
    hull = []
    for x, y in p:
        while len(hull) >= 2 and ((hull[-1][0] - hull[-2][0]) * (y - hull[-2][1])
                                  - (hull[-1][1] - hull[-2][1]) * (x - hull[-2][0])) >= 0.0:
            hull.pop()
        hull.append((x, y))
    return np.array(hull)


# ------------------------------------------------------------------------------------------------
# the caps and the capped radii (copies of FC)
# ------------------------------------------------------------------------------------------------
def E_perp(c, w, shape_points, seed=GEO_SEED, ndir=GEO_NDIR, phase_step=GEO_PHASE_STEP, chunk: int = 48):
    """Lowest-order excursion of the shape per unit displacement reached by half of the cloud of
    rho_geo. shape_points: the (h_1, h_2) of `shape_points`. Ray (g, d): a_j = |xi_d . c_j(phi_g)|,
    A = 2 max over the points of (a_1 h_1 + a_2 h_2); E_perp = the A that rays of weight 1/2 reach.
    chunk (not in FC, which uses 48): how many points are multiplied at a time. It bounds the
    memory of the dense cloud and cannot change the value, which is a maximum over all points."""
    pts = np.asarray(shape_points, dtype=float)
    if pts.ndim != 2 or len(pts) == 0:
        return math.nan
    sq, wt = _mode_squares(c, w, cloud_directions(seed, ndir), phase_step)
    amp = np.sqrt(sq)
    best = np.full(len(amp), -math.inf)
    for i in range(0, len(pts), chunk):
        best = np.maximum(best, (amp @ pts[i:i + chunk].T).max(axis=1))
    e = 2.0 * half_weight_level(best, wt)
    return e if (math.isfinite(e) and e > 0.0) else math.nan


def N3(h3_max, kappa_exact):
    """1 / sqrt(h3_max x kappa_exact); NaN when an input is missing, non-finite or not positive."""
    if not _finite(h3_max, kappa_exact) or float(h3_max) <= 0.0 or float(kappa_exact) <= 0.0:
        return math.nan
    return 1.0 / math.sqrt(float(h3_max) * float(kappa_exact))


def cap_E(e_perp, c_e: float = C_E):
    """C_E / E_perp; NaN when E_perp is undefined."""
    if not _finite(e_perp) or float(e_perp) <= 0.0:
        return math.nan
    return float(c_e) / float(e_perp)


def cap_N(n3, c_n: float = C_N):
    """C_N x N3; NaN when N3 is undefined."""
    if not _finite(n3) or float(n3) <= 0.0:
        return math.nan
    return float(c_n) * float(n3)


def capped(radius, *caps):
    """min(radius, caps...). NaN when the radius is NaN or negative or a cap is NaN (abstain).
    A radius of +infinity gives the smallest cap."""
    try:
        vals = [float(radius)] + [float(v) for v in caps]
    except (TypeError, ValueError):
        return math.nan
    if any(math.isnan(v) for v in vals) or vals[0] < 0.0 or any(v <= 0.0 for v in vals[1:]):
        return math.nan
    return min(vals)


def cap_binds(radius, cap) -> bool:
    """True when the cap gives the radius: cap strictly below the base radius."""
    r = capped(radius, cap)
    return bool(not math.isnan(r) and float(cap) < float(radius))


def radii_of_orbit(rg, rs2, rcov_c, e_perp, n3, c_e: float = C_E, c_n: float = C_N):
    """Every radius of the proposal from the five numbers of one orbit."""
    ce, cn = cap_E(e_perp, c_e), cap_N(n3, c_n)
    return {"rho_geo": float(rg), "rho_S2": float(rs2), "rho_cov_c": float(rcov_c),
            "cap_E": ce, "cap_N": cn, "PE": capped(rg, ce), "PN": capped(rg, cn), "PEN": capped(rg, ce, cn),
            "rho_cov_c_PE": capped(rcov_c, ce), "rho_cov_c_PN": capped(rcov_c, cn),
            "PE_binds": cap_binds(rg, ce), "PN_binds": cap_binds(rg, cn)}


def primary(rg, e_perp, n3, which: str, c_e: float = C_E, c_n: float = C_N):
    """The primary radius P. which = "PE": min(rho_geo, C_E / E_perp), the decision of LOGBOOK.md
    entry 17; which = "PN": min(rho_geo, C_N x N3); which = "rho_geo": no cap. There is no
    default: the caller says which radius is meant."""
    if which == "PN":
        return capped(rg, cap_N(n3, c_n))
    if which == "PE":
        return capped(rg, cap_E(e_perp, c_e))
    if which == "rho_geo":
        return float(rg)
    raise ValueError("which must be 'PN', 'PE' or 'rho_geo'")


# ------------------------------------------------------------------------------------------------
# the shape functional (the part "with_shape" of FC.linear_frame)
# ------------------------------------------------------------------------------------------------
def _rhs(x, masses):
    q, v = x[:6].reshape(3, 2), x[6:].reshape(3, 2)
    acc = np.zeros((3, 2))
    for i, j in PAIRS:
        d = q[j] - q[i]
        r3 = float(d @ d) ** 1.5
        acc[i] += masses[j] * d / r3
        acc[j] -= masses[i] * d / r3
    return np.concatenate([v.ravel(), acc.ravel()])


def _shape_gradient(x, ell):
    """d (r12, r13, r23) / d state, divided by ell: (3, 12)."""
    q = x[:6].reshape(3, 2)
    out = np.zeros((3, 12))
    for row, (i, j) in enumerate(PAIRS):
        d = q[j] - q[i]
        d = d / math.sqrt(float(d @ d))
        out[row, 2 * j:2 * j + 2] = d
        out[row, 2 * i:2 * i + 2] = -d
    return out / ell


def shape_points(X, Phi, V, masses, ell):
    """The points (h_1, h_2) = (|n . S Phi v_1|, |n . S Phi v_2|) of frozen_candidates_v2.md
    section 5, steps 1 to 3, reduced to their Pareto front.

    X (G, 12): states of the orbit at the G phases; Phi (G, 12, 12): linearised flow from the
    start to each phase; V (2, 12): the two mode vectors (eigenvectors of R(-theta) Phi(T), scaled
    to |Omega(Re v, Im v)| = 1/2). Returns a dict: shape_points (n, 2), n_turning, n_eval,
    tangent_ratio_min."""
    masses = np.asarray(masses, dtype=float)
    X, Phi, V = np.asarray(X), np.asarray(Phi), np.asarray(V)
    G = len(X)
    tang = np.empty((G, 3))
    SV = np.empty((G, 2, 3), dtype=complex)                   # S Phi v_j
    for g in range(G):
        S = _shape_gradient(X[g], ell)
        tang[g] = S @ _rhs(X[g], masses)
        SV[g] = (S @ (Phi[g] @ V.T)).T
    tn = np.sqrt((tang * tang).sum(axis=1))
    turning = (tn < TANGENT_FLOOR * tn.max()) | (tn == 0.0)
    alpha = math.pi * (np.arange(N_ANGLE) + 0.5) / N_ANGLE
    ca, sa = np.cos(alpha), np.sin(alpha)
    fronts = []
    for g in np.nonzero(~turning)[0]:
        t = tang[g] / tn[g]
        b = np.array([1.0, 0.0, 0.0]) if abs(t[0]) < 0.9 else np.array([0.0, 1.0, 0.0])
        e1 = np.cross(t, b)
        e1 = e1 / math.sqrt(float(e1 @ e1))
        e2 = np.cross(t, e1)
        nvec = ca[:, None] * e1[None, :] + sa[:, None] * e2[None, :]     # (N_ANGLE, 3)
        fronts.append(pareto_front(np.abs(nvec @ SV[g].T)))
    return {"shape_points": pareto_front(np.concatenate(fronts)) if fronts else np.zeros((0, 2)),
            "n_turning": int(turning.sum()), "n_eval": int(G),
            "tangent_ratio_min": float(tn.min() / tn.max()) if tn.max() > 0 else math.nan}


def e_perp_checked(c, w, shape, eig_miss, rigid=False, omega=(0.0, 0.0), seed=GEO_SEED, ndir=GEO_NDIR,
                   phase_step=GEO_PHASE_STEP, chunk: int = 48):
    """E_perp of one orbit with the undefined cases of frozen_candidates_v2.md sections 5 and 6
    (FC.E_perp_of_orbit). shape: the dict of `shape_points`; eig_miss: the largest distance between
    a chosen eigenvalue of the monodromy matrix and exp(2 pi i omega_j). Returns (value or NaN,
    info) with info = {turning_points, eig_miss, report_apart, reason}."""
    info = {"turning_points": None, "eig_miss": None, "report_apart": False, "reason": ""}
    if rigid:
        info["reason"] = "relative equilibrium"
        return math.nan, info
    if not _finite(*omega):
        info["reason"] = "non-finite angle"
        return math.nan, info
    info["turning_points"], info["eig_miss"] = shape["n_turning"], float(eig_miss)
    if eig_miss > EIG_TOL:
        info["reason"] = "the stored angles are not eigenvalue angles of this record"
        return math.nan, info
    if shape["n_turning"] >= shape["n_eval"] or len(shape["shape_points"]) == 0:
        info["reason"] = "relative equilibrium"
        return math.nan, info
    e = E_perp(c, w, shape["shape_points"], seed, ndir, phase_step, chunk)
    if math.isnan(e):
        info["reason"] = "E_perp is not a positive finite number"
        return math.nan, info
    info["report_apart"] = shape["n_turning"] > TURN_MAX
    return e, info


# ------------------------------------------------------------------------------------------------
# K and m of the primitive orbit, the calculation of FC (copy of FC.cover_of_record)
# ------------------------------------------------------------------------------------------------
def cover_of_record(orb, omega):
    """K and m of the primitive orbit (frozen_candidates_v2.md section 2.5): the monodromy matrix
    of one circuit is diagonalised itself, and its eigenvalue is matched to the record's mode
    through the eigenvector.

    For K = 2 .. K_MAX: state and linearised flow at T / K; the rotation angle a that best brings
    the scaled state back; mismatch = largest |q difference| / ell or |v difference| / u. K = the
    largest value with a mismatch below K_TOL (1 if none). For that K: M' = R(-a) Phi(T / K); for
    each mode j of the record (eigenvector v_j of M = R(-theta) Phi(T)) the eigenvalue mu' of M'
    whose eigenvector is most nearly parallel to v_j; omega'_j = arg(mu') / (2 pi) in [0, 1);
    m_j = round(K omega'_j - omega_j).
    Returns a dict: K, m, omega_prim, mismatch {K: value}, angle_defect, alignment, rotation."""
    from rfi import dynamics as dyn
    masses = np.asarray(orb["masses"], dtype=float)
    x0 = np.asarray(orb["state0"], dtype=float)
    T, theta = float(orb["period"]), float(orb.get("relative_rotation") or 0.0)
    scale = np.concatenate([np.full(6, float(orb["ell"])), np.full(6, float(orb["u"]))])
    fracs = sorted({1.0 / k for k in range(1, K_MAX + 1)})
    ta = dyn.integrator(2, 1, 0, TOL)
    ta.time = 0.0
    ta.pars[:] = masses
    ta.state[:12] = x0
    ta.state[12:] = np.eye(12).ravel()
    sol = np.asarray(ta.propagate_grid(np.array([0.0] + fracs) * T)[-1])[1:]
    by_k = {int(round(1.0 / f)): (row[:12], row[12:].reshape(12, 12)) for f, row in zip(fracs, sol)}
    z0 = (x0 / scale).reshape(6, 2) @ np.array([1.0, 1j])
    out = {"K": 1, "m": [0, 0], "omega_prim": [float(omega[0]), float(omega[1])], "mismatch": {}, "angle_defect": 0.0,
           "alignment": 1.0, "rotation": theta}
    accepted = None
    for k in range(2, K_MAX + 1):
        xk, pk = by_k[k]
        zk = (xk / scale).reshape(6, 2) @ np.array([1.0, 1j])
        a = float(np.angle(np.vdot(z0, zk)))
        mis = float(np.abs((dyn.rotation_matrix(-a, 2) @ xk - x0) / scale).max())
        out["mismatch"][k] = mis
        if mis < K_TOL:
            accepted = (k, a, pk)
    if accepted is None:
        return out
    k, a, pk = accepted
    M = dyn.rotation_matrix(-theta, 2) @ by_k[1][1]
    ev, vec = np.linalg.eig(M)
    Mp = dyn.rotation_matrix(-a, 2) @ pk
    evp, vecp = np.linalg.eig(Mp)
    free, m, om_p, defect, align = list(range(12)), [], [], 0.0, 1.0
    for j in range(2):
        i = min(free, key=lambda n: abs(ev[n] - np.exp(2j * math.pi * float(omega[j]))))
        free.remove(i)
        v = vec[:, i] / np.linalg.norm(vec[:, i])
        overlap = np.abs(np.conj(vecp / np.linalg.norm(vecp, axis=0)[None, :]).T @ v)
        ip = int(np.argmax(overlap))
        wj = (float(np.angle(evp[ip])) / (2.0 * math.pi)) % 1.0
        mj = int(round(k * wj - float(omega[j])))
        defect = max(defect, abs(k * wj - float(omega[j]) - mj))
        align = min(align, float(overlap[ip]))
        m.append(mj)
        om_p.append(wj)
    out.update(K=int(k), m=m, omega_prim=om_p, angle_defect=float(defect), alignment=align, rotation=a)
    return out
