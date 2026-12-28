"""Canonical descriptions of periodic three-body orbits, without any stability information.

Purpose (PROTOCOL.md section 4, notes/04 section 4): decide whether two catalogue records are
the same orbit, and give every record a description that does not depend on

    scale (length unit, mass unit), body order, starting phase, orientation (rotation),
    mirror image, time direction,

so that features computed from it cannot reveal the catalogue a record came from.

Nothing in this module reads a stability field.  `identity_view(record)` copies a record
through a WHITELIST of identity fields; every other function takes masses, starting state and
period only.  No variational equations are integrated here (flow only), so the module is safe
to run on lock-box records.

Conventions
-----------
G = 1.  mbar = (m1 + m2 + m3) / 3 is the mass unit; E the total energy in the centre-of-mass
frame (E < 0 for every catalogue orbit); L the total angular momentum.

    length unit   ell = mbar^2 / |E|
    time unit     tau = mbar^(5/2) / |E|^(3/2)
    T*  = T / tau = T |E|^(3/2) / mbar^(5/2)        scale-free period
    L*  = |L| |E|^(1/2) / mbar^(5/2)                scale-free angular momentum

With masses (1, 1, 1), mbar = 1 and T* is the number printed by the Sofia databases.  The
Shanghai tables print T |E|^(3/2) with m1 = m2 = 1 and m3 as given, i.e. WITHOUT the mbar
factor; that number is kept separately as `tstar_source_units`.  Both normalisations are
invariant under a change of length unit; only T* above is also invariant under a change of
mass unit (m -> c m, with G = 1, multiplies T |E|^(3/2) by c^(5/2)).

Fingerprint
-----------
For the three pair distances r_p(t), p = (0,1), (0,2), (1,2), over one stated (relative) period:

    moments      <r_p>/ell,  sqrt(<r_p^2>)/ell,  <1/r_p> ell
    amplitudes   a_{p,k} = 2 |c_{p,k}| / ell,  c_{p,k} = (1/T) int_0^T r_p(t) exp(-2 pi i k t / T) dt,
                 k = 1 .. K

The integrals are carried as extra equations of the adaptive Taylor integrator, so they are
obtained to the integration tolerance whatever the time sampling (no aliasing, and close
approaches are resolved by the step-size control).  Moments and amplitudes are invariant under
phase shift, rotation, reflection, time reversal and change of scale; a relabelling of the
bodies permutes the three pairs, which `fp_distance` undoes by minimising over the
permutations that preserve the masses.

Extrema (the phase-sensitive part): the smallest and largest value over the period of each
pair distance (/ell) and of the moment of inertia I = sum_{i<j} m_i m_j r_ij^2 / M (/(mbar ell^2)),
located by event detection on d r_p / dt = 0 and dI/dt = 0.  They are needed because the
time-averaged part does not separate "twin" orbits: pairs of distinct orbits with almost the
same scale-free period (data/hristov/PROVENANCE.md, caveat 4).  Measured here: Sofia
figure-eight satellites 607 and 608 (T* equal to 50 digits, two different orbits) have moments
and amplitudes equal to 2e-14 and extrema different by 1e-4; rows 603 and 604 (two starting
states of one orbit) agree in everything to 3e-14.  A plausible reason, not verified here: the
two orbits of such a pair lie close to one invariant torus of their progenitor and differ by a
shift along it, which a time average of a smooth function hardly sees.

Primitive period: the state at T/k, k = 2 .. kmax, is compared with the starting state up to a
proper rotation about the centre of mass (same body labels).  If it matches, the record is a
k-fold cover of a shorter (relative) periodic orbit: `prim_mult = k`, primitive scale-free
period T*/k, primitive rotation angle the fitted angle at T/k.

Tolerances (defaults; how they were chosen is documented in experiments/012_canonical/README.md)
    TOL_TSTAR   relative difference of primitive T* allowed between copies of one orbit
    TOL_FP      fingerprint distance allowed between copies of one orbit
    TOL_SUB     normalised mismatch at T/k below which a sub-period is accepted
"""
from __future__ import annotations

import functools
import itertools
import math
import re
from decimal import Decimal, localcontext

import numpy as np

NB = 3
PAIRS = ((0, 1), (0, 2), (1, 2))
OPPOSITE = (2, 1, 0)            # body not in pair p
K_HARM = 8
SUB_KMAX = 12
TOL_TSTAR = 1e-6
TOL_FP = 1e-5
TOL_SUB = 1e-4
TOL_MASS = 1e-9

# ---------------------------------------------------------------------------------------------
# 1. Identity view of a record (whitelist; nothing about stability passes)
# ---------------------------------------------------------------------------------------------
_TOP_KEYS = ("id", "source", "subset", "subsite", "dim", "masses", "q0", "v0", "period",
             "relative_rotation", "ic_strings", "tier")
_GIVEN_KEYS = (
    "subset", "row", "name", "number", "table_row", "index_n", "file", "T_star",
    "free_group_word", "free_group_word_length", "word_length_Lf", "word_length_computed",
    "syzygy_sequence", "syzygy_length", "syzygy_half_length", "syzygy_symbol_to_body_index",
    "syzygy_symbol_to_body_index_free_fall", "half_symbolic_sequence", "half_length",
    "permutation", "topological_power", "is_choreography", "choreography_kind",
    "choreography_tableS2", "piano_trio", "view_of", "family", "family_number", "twin_id",
    "self_dual", "self_dual_row", "in_100_free", "row_in_100_free", "old_solution",
    "central_symmetry", "theta", "eccentricity", "beta", "construction",
    "scale_invariant_period_Tstar_str", "symmetry_class", "topological_sequence",
    "reduced_topological_sequence",
)
_DERIVED_KEYS = ("energy", "tstar_key", "ic_key", "same_tstar_ids")
# substrings that must never appear in a key that passes (belt and braces)
_FORBIDDEN = ("stab", "eigen", "multiplier", "linearly", "angle", "lyap", "classification",
              "max_abs", "ln_max", "winding", "exponent", "verdict", "flag")


def identity_view(rec: dict) -> dict:
    """Copy of a catalogue record holding identity fields only (whitelist)."""
    out = {k: rec[k] for k in _TOP_KEYS if k in rec}
    g = rec.get("given") or {}
    og = {k: g[k] for k in _GIVEN_KEYS if k in g}
    # the Shanghai planar tables use the key "class" for the SYMMETRY class of the curve
    # (I.A, II.C, ...; data/liliao_planar/PROVENANCE.md); it is not a stability class.
    if rec.get("source") == "liliao_planar" and "class" in g:
        og["symmetry_class"] = g["class"]
    d = rec.get("derived") or {}
    od = {k: d[k] for k in _DERIVED_KEYS if k in d}
    for dd in (og, od):
        for k in list(dd):
            if any(s in k.lower() for s in _FORBIDDEN):
                del dd[k]
    out["given"], out["derived"] = og, od
    return out


# ---------------------------------------------------------------------------------------------
# 2. Scale-free scalars
# ---------------------------------------------------------------------------------------------
def energy(masses, q, v) -> float:
    m = np.asarray(masses, dtype=float)
    q, v = np.asarray(q, dtype=float), np.asarray(v, dtype=float)
    kin = 0.5 * float(np.sum(m[:, None] * v * v))
    pot = -sum(m[i] * m[j] / float(np.linalg.norm(q[i] - q[j])) for i, j in PAIRS)
    return kin + pot


def angular_momentum(masses, q, v) -> np.ndarray:
    """Angular momentum about the centre of mass, as a 3-vector."""
    m = np.asarray(masses, dtype=float)
    q, v = np.asarray(q, dtype=float), np.asarray(v, dtype=float)
    M = m.sum()
    q = q - (m[:, None] * q).sum(0) / M
    v = v - (m[:, None] * v).sum(0) / M
    if q.shape[1] == 2:
        return np.array([0.0, 0.0, float(np.sum(m * (q[:, 0] * v[:, 1] - q[:, 1] * v[:, 0])))])
    return np.sum(m[:, None] * np.cross(q, v), axis=0)


def mass_fractions(masses) -> tuple:
    """Sorted m_i / (m1 + m2 + m3), ascending."""
    m = np.sort(np.asarray(masses, dtype=float))
    return tuple(float(x) for x in m / m.sum())


def mass_ratios(masses) -> tuple:
    """(m_min / m_max, m_mid / m_max)."""
    m = np.sort(np.asarray(masses, dtype=float))
    return float(m[0] / m[2]), float(m[1] / m[2])


def mass_key(masses, digits: int = 9) -> str:
    """Hashable key of the mass set, independent of body order and mass unit."""
    return "|".join(f"{x:.{digits}f}" for x in mass_fractions(masses))


def units(masses, E: float):
    """(mbar, length unit, time unit) of the canonical scale."""
    mbar = float(np.sum(masses)) / 3.0
    aE = abs(E)
    return mbar, mbar ** 2 / aE, mbar ** 2.5 / aE ** 1.5


def wrap_angle(a: float) -> float:
    """Angle wrapped into (-pi, pi]."""
    a = math.fmod(a, 2 * math.pi)
    if a > math.pi:
        a -= 2 * math.pi
    if a <= -math.pi:
        a += 2 * math.pi
    return a


def scale_free(masses, q0, v0, period, relative_rotation: float = 0.0) -> dict:
    """Scalars that need no integration."""
    E = energy(masses, q0, v0)
    L = angular_momentum(masses, q0, v0)
    mbar, ell, tau = units(masses, E)
    Ln = float(np.linalg.norm(L))
    lstar = Ln * abs(E) ** 0.5 / mbar ** 2.5
    th = wrap_angle(float(relative_rotation or 0.0))
    return {
        "energy": E, "mbar": mbar, "ell": ell, "tau": tau,
        "tstar": float(period) / tau,
        "tstar_source_units": float(period) * abs(E) ** 1.5,
        "lstar": lstar,
        "mass_fractions": mass_fractions(masses),
        "mass_ratios": mass_ratios(masses),
        "theta_canonical": canonical_rotation(th, L, lstar),
    }


def canonical_rotation(theta: float, L, lstar: float, tol_l: float = 1e-9) -> float:
    """Rotation over one period in a form that reflection and time reversal leave unchanged.

    Reflection and time reversal both flip the sign of theta AND of the angular momentum, so
    theta * sign(L_z) is invariant (planar).  When L = 0, or in space, |theta| is used."""
    th = wrap_angle(theta)
    L = np.asarray(L, dtype=float)
    planar = abs(L[0]) + abs(L[1]) == 0.0
    if planar and lstar > tol_l:
        th = th * (1.0 if L[2] > 0 else -1.0)
        return th if th > -math.pi + 1e-12 else math.pi
    return abs(th)


# ---------------------------------------------------------------------------------------------
# 3. Fingerprint integration (flow plus quadratures; no variational equations)
# ---------------------------------------------------------------------------------------------
@functools.lru_cache(maxsize=None)
def _fp_integrator(dim: int, K: int, tol: float, prec: int = 0):
    import heyoka as hy
    n = NB * dim
    q = hy.make_vars(*[f"q{i}" for i in range(n)])
    v = hy.make_vars(*[f"v{i}" for i in range(n)])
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
    w = hy.par[3]
    for p, (i, j) in enumerate(PAIRS):
        d = [q[dim * j + c] - q[dim * i + c] for c in range(dim)]
        r2 = d[0] * d[0]
        for c in range(1, dim):
            r2 = r2 + d[c] * d[c]
        r = r2 ** 0.5
        names = [f"I1_{p}", f"I2_{p}", f"Im_{p}"] + [f"C{p}_{k}" for k in range(1, K + 1)] \
            + [f"S{p}_{k}" for k in range(1, K + 1)]
        xs = hy.make_vars(*names)
        rhs = [r, r2, r2 ** -0.5] + [r * hy.cos(float(k) * w * hy.time) for k in range(1, K + 1)] \
            + [r * hy.sin(float(k) * w * hy.time) for k in range(1, K + 1)]
        sys += list(zip(xs, rhs))
    ntot = 2 * n + 3 * (3 + 2 * K)
    # events: stationary points of each pair distance and of the moment of inertia
    evs, gI = [], hy.expression(0.0)
    for p, (i, j) in enumerate(PAIRS):
        g = hy.expression(0.0)
        for c in range(dim):
            g = g + (q[dim * j + c] - q[dim * i + c]) * (v[dim * j + c] - v[dim * i + c])
        gI = gI + hy.par[i] * hy.par[j] * g
        if prec:
            evs.append(hy.nt_event(g, _ExtremumCallback(p, dim), fp_type=hy.real))
        else:
            evs.append(hy.nt_event(g, _ExtremumCallback(p, dim)))
    if prec:
        evs.append(hy.nt_event(gI, _ExtremumCallback(3, dim), fp_type=hy.real))
        z, one = hy.real(0, prec), hy.real(1, prec)
        return hy.taylor_adaptive(sys, [z] * ntot, pars=[one] * 4, fp_type=hy.real, prec=prec,
                                  tol=hy.real(2, prec) ** (-prec), compact_mode=True, nt_events=evs)
    evs.append(hy.nt_event(gI, _ExtremumCallback(3, dim)))
    return hy.taylor_adaptive(sys, [0.0] * ntot, pars=[1.0] * 4, tol=tol, compact_mode=True,
                              nt_events=evs)


# accumulator shared with the event callbacks (one integration at a time per process)
_EXT = {"lo": np.full(4, np.inf), "hi": np.full(4, -np.inf), "n": np.zeros(4, dtype=int)}


def _ext_values(st, masses, dim):
    """(r_01, r_02, r_12, I) of a state; I = sum_{i<j} m_i m_j r_ij^2 / M."""
    q = np.array([float(x) for x in st[:NB * dim]]).reshape(NB, dim)
    r = [float(np.linalg.norm(q[i] - q[j])) for i, j in PAIRS]
    m = [float(x) for x in masses]
    inertia = sum(m[i] * m[j] * r[p] ** 2 for p, (i, j) in enumerate(PAIRS)) / sum(m)
    return np.array(r + [inertia])


def _ext_reset():
    _EXT["lo"][:], _EXT["hi"][:], _EXT["n"][:] = np.inf, -np.inf, 0


def _ext_point(st, masses, dim):
    val = _ext_values(st, masses, dim)
    np.minimum(_EXT["lo"], val, out=_EXT["lo"])
    np.maximum(_EXT["hi"], val, out=_EXT["hi"])


class _ExtremumCallback:
    """Non-terminal event callback: record the value of quantity idx at its stationary point."""

    def __init__(self, idx: int, dim: int):
        self.idx, self.dim = idx, dim

    def __call__(self, ta, t, d_sgn):
        ta.update_d_output(t)
        val = _ext_values(ta.d_output, ta.pars[:3], self.dim)[self.idx]
        if val < _EXT["lo"][self.idx]:
            _EXT["lo"][self.idx] = val
        if val > _EXT["hi"][self.idx]:
            _EXT["hi"][self.idx] = val
        _EXT["n"][self.idx] += 1


def _time_limit():
    import heyoka as hy
    return hy.taylor_outcome.time_limit


def fit_rotation(masses, q_a, v_a, q_b, v_b, ell: float, tau: float):
    """Proper rotation R about the centre of mass that best maps state a onto state b
    (same labels), and the normalised mismatch that remains:
    max over bodies and components of |R q_a - q_b| / ell and |R v_a - v_b| tau / ell.
    Returns (angle, mismatch); the angle is signed in the plane, in [0, pi] in space."""
    m = np.asarray(masses, dtype=float)
    qa, va = np.asarray(q_a, dtype=float), np.asarray(v_a, dtype=float)
    qb, vb = np.asarray(q_b, dtype=float), np.asarray(v_b, dtype=float)
    dim = qa.shape[1]
    A = np.vstack([qa / ell, va * tau / ell])
    B = np.vstack([qb / ell, vb * tau / ell])
    wgt = np.concatenate([m, m])[:, None]
    if dim == 2:
        cr = float(np.sum(wgt[:, 0] * (A[:, 0] * B[:, 1] - A[:, 1] * B[:, 0])))
        dt = float(np.sum(wgt[:, 0] * (A[:, 0] * B[:, 0] + A[:, 1] * B[:, 1])))
        ang = math.atan2(cr, dt)
        c, s = math.cos(ang), math.sin(ang)
        R = np.array([[c, -s], [s, c]])
    else:
        H = (wgt * A).T @ B
        U, _, Vt = np.linalg.svd(H)
        dsgn = np.sign(np.linalg.det(Vt.T @ U.T))
        R = Vt.T @ np.diag([1.0, 1.0, dsgn]) @ U.T
        ang = math.acos(max(-1.0, min(1.0, (np.trace(R) - 1.0) / 2.0)))
    return ang, float(np.max(np.abs(A @ R.T - B)))


def _rot_apply(theta: float, X):
    """Rotate rows of X by theta about the z axis."""
    X = np.asarray(X, dtype=float)
    c, s = math.cos(theta), math.sin(theta)
    Y = X.copy()
    Y[:, 0] = c * X[:, 0] - s * X[:, 1]
    Y[:, 1] = s * X[:, 0] + c * X[:, 1]
    return Y


def fingerprint(masses, q0, v0, period, relative_rotation: float = 0.0, K: int = K_HARM,
                kmax: int = SUB_KMAX, tol: float = 1e-15, max_steps: int = 400000,
                tol_sub: float = TOL_SUB, prec: int = 0) -> dict:
    """Integrate one stated period and return the canonical description of the record.

    Keys: the scalars of `scale_free`, plus
      moments (3 x 3), amps (3 x K)   in record pair order (0,1), (0,2), (1,2)
      closure        normalised mismatch at T with the STATED relative rotation
      theta_fit, closure_fit   best-fitting rotation at T and its mismatch
      sub            {k: [angle, mismatch]} at T/k, k = 2..kmax
      prim_mult      largest k whose mismatch is below tol_sub (1 if none)
      tstar_prim, theta_prim   primitive scale-free period and canonical rotation angle
      virial         sum m_i m_j <1/r_ij> / (2 |E|) - 1   (zero for an exactly periodic orbit)
      energy_drift   |E(T) - E(0)| / |E(0)|
      ok, nsteps     integration finished within max_steps and stayed finite
    In multiprecision (prec bits) the inputs may be decimal strings."""
    dim = len(q0[0])
    n = NB * dim
    mf = [float(x) for x in masses]
    qf = np.array([[float(x) for x in row] for row in q0])
    vf = np.array([[float(x) for x in row] for row in v0])
    Tf = float(period)
    th = float(relative_rotation or 0.0)
    out = scale_free(mf, qf, vf, Tf, th)
    ell, tau = out["ell"], out["tau"]
    ta = _fp_integrator(dim, K, tol, prec)
    if prec:
        import heyoka as hy
        import mpmath as mp
        mp.mp.prec = prec + 16
        R = lambda x: hy.real(str(x), prec)  # noqa: E731
        Tm = mp.mpf(str(period))
        ta.time = R(0)
        ta.pars[:] = [R(x) for x in masses] + [R(mp.nstr(2 * mp.pi / Tm, prec // 3 + 10))]
        ta.state[:] = [R(x) for row in q0 for x in row] + [R(x) for row in v0 for x in row] \
            + [R(0)] * (3 * (3 + 2 * K))
        stops = [(k, R(mp.nstr(Tm / k, prec // 3 + 10))) for k in range(kmax, 0, -1)]
    else:
        ta.time = 0.0
        ta.pars[:] = mf + [2 * math.pi / Tf]
        ta.state[:] = np.concatenate([qf.ravel(), vf.ravel(), np.zeros(3 * (3 + 2 * K))])
        stops = [(k, Tf / k) for k in range(kmax, 0, -1)]
    sub, nsteps, ok = {}, 0, True
    state_T = None
    _ext_reset()
    _ext_point(ta.state, mf, dim)
    for k, tk in stops:
        res = ta.propagate_until(tk, max_steps=max_steps)
        nsteps += int(res[3])
        st = np.array([float(x) for x in ta.state])
        if res[0] != _time_limit():
            ok = False
        if not np.all(np.isfinite(st)):
            ok = False
        if not ok:
            break
        qk, vk = st[:n].reshape(NB, dim), st[n:2 * n].reshape(NB, dim)
        _ext_point(st, mf, dim)
        if k > 1:
            ang, mis = fit_rotation(mf, qf, vf, qk, vk, ell, tau)
            sub[k] = [ang, mis]
        else:
            state_T = st
    out.update({"ok": ok, "nsteps": nsteps, "K": K, "prec": prec})
    if not ok:
        out.update({"moments": None, "amps": None, "ext": None, "closure": float("nan"), "prim_mult": 1,
                    "tstar_prim": out["tstar"], "theta_prim": out["theta_canonical"], "sub": sub})
        return out
    qT, vT = state_T[:n].reshape(NB, dim), state_T[n:2 * n].reshape(NB, dim)
    ang, mis = fit_rotation(mf, qf, vf, qT, vT, ell, tau)
    qs, vs = (_rot_apply(th, qf), _rot_apply(th, vf)) if th else (qf, vf)
    clo = float(max(np.max(np.abs(qs - qT)) / ell, np.max(np.abs(vs - vT)) * tau / ell))
    quad = state_T[2 * n:].reshape(3, 3 + 2 * K) / Tf
    mom = np.stack([quad[:, 0] / ell, np.sqrt(quad[:, 1]) / ell, quad[:, 2] * ell], axis=1)
    amps = 2.0 * np.hypot(quad[:, 3:3 + K], quad[:, 3 + K:]) / ell
    E1 = energy(mf, qT, vT)
    vir = sum(mf[i] * mf[j] * quad[p, 2] for p, (i, j) in enumerate(PAIRS)) / (2 * abs(out["energy"])) - 1.0
    prim = 1
    for k in sorted(sub):
        if sub[k][1] < tol_sub:
            prim = k
    # a relative equilibrium (rigid rotation) returns at EVERY time up to a rotation: it has no
    # primitive period.  prim_mult = 0 marks it; its T* (the rotation period) is kept as given.
    releq = bool(sub) and all(x[1] < tol_sub for x in sub.values())
    L = angular_momentum(mf, qf, vf)
    th_prim = out["theta_canonical"] if prim == 1 else canonical_rotation(sub[prim][0], L, out["lstar"])
    if releq:
        prim, th_prim = 0, out["theta_canonical"]
    ext = np.concatenate([_EXT["lo"][:3] / ell, _EXT["hi"][:3] / ell,
                          [_EXT["lo"][3] / (out["mbar"] * ell ** 2), _EXT["hi"][3] / (out["mbar"] * ell ** 2)]])
    out.update({
        "ext": ext.tolist(), "n_ext": [int(x) for x in _EXT["n"]],
        "moments": mom.tolist(), "amps": amps.tolist(), "closure": clo, "theta_fit": ang,
        "closure_fit": mis, "sub": {int(k): [float(a), float(b)] for k, (a, b) in sub.items()},
        "prim_mult": int(prim), "tstar_prim": out["tstar"] / max(prim, 1), "theta_prim": float(th_prim),
        "relative_equilibrium": releq,
        "virial": float(vir), "energy_drift": abs(E1 - out["energy"]) / abs(out["energy"]),
    })
    return out


def fingerprint_record(rec: dict, **kw) -> dict:
    """`fingerprint` of a catalogue record (double precision, from the loader's floats)."""
    fp = fingerprint(rec["masses"], rec["q0"], rec["v0"], rec["period"],
                     rec.get("relative_rotation", 0.0) or 0.0, **kw)
    fp["id"] = rec["id"]
    return fp


# ---------------------------------------------------------------------------------------------
# 4. Comparing fingerprints
# ---------------------------------------------------------------------------------------------
def _mass_perms(ma, mb, tol=TOL_MASS):
    """Permutations s with ma[s[i]] / sum = mb[i] / sum for all i (bodies of a mapped onto b)."""
    fa = np.asarray(ma, dtype=float) / float(np.sum(ma))
    fb = np.asarray(mb, dtype=float) / float(np.sum(mb))
    return [s for s in itertools.permutations(range(NB)) if np.all(np.abs(fa[list(s)] - fb) < tol)]


def _pair_perm(s):
    """Pair permutation induced by the body permutation s: pair p of b <- pair of a."""
    idx = []
    for (i, j) in PAIRS:
        a, b = sorted((s[i], s[j]))
        idx.append(PAIRS.index((a, b)))
    return idx


def primitive_features(fp: dict):
    """(moments 3x3, amps 3xJ) of the PRIMITIVE orbit: harmonics k * prim_mult of the record."""
    mom = np.asarray(fp["moments"], dtype=float)
    amps = np.asarray(fp["amps"], dtype=float)
    k = max(int(fp.get("prim_mult", 1)), 1)
    return mom, amps[:, k - 1::k]


def fp_distance(fa: dict, fb: dict, use_extrema: bool = True) -> float:
    """Largest relative difference between two fingerprints after the best mass-preserving
    relabelling.  Moments: relative difference.  Amplitudes and pair-distance extrema: absolute
    difference divided by the mean scale-free pair distance.  Extrema of the moment of inertia:
    relative difference.  Amplitudes are compared on the harmonics both primitive orbits have.
    use_extrema = False compares the time-averaged part only (which cannot separate twin
    orbits, see the module docstring).  Returns inf if a fingerprint is missing."""
    if fa.get("moments") is None or fb.get("moments") is None:
        return float("inf")
    ma, aa = primitive_features(fa)
    mb, ab = primitive_features(fb)
    J = min(aa.shape[1], ab.shape[1])
    scale = 0.5 * (ma[:, 0].mean() + mb[:, 0].mean())
    ea = np.asarray(fa["ext"], dtype=float) if use_extrema and fa.get("ext") is not None else None
    eb = np.asarray(fb["ext"], dtype=float) if use_extrema and fb.get("ext") is not None else None
    best = float("inf")
    for s in _mass_perms(fa["_masses"], fb["_masses"]) if "_masses" in fa and "_masses" in fb \
            else itertools.permutations(range(NB)):
        pp = _pair_perm(s)
        d = np.max(np.abs(ma[pp] - mb) / np.maximum(np.abs(mb), 1e-300))
        if J:
            d = max(d, float(np.max(np.abs(aa[pp][:, :J] - ab[:, :J]))) / scale)
        if ea is not None and eb is not None:
            d = max(d, float(np.max(np.abs(ea[:3][pp] - eb[:3]))) / scale,
                    float(np.max(np.abs(ea[3:6][pp] - eb[3:6]))) / scale,
                    float(np.max(np.abs(ea[6:] - eb[6:]) / np.maximum(np.abs(eb[6:]), 1e-300))))
        best = min(best, float(d))
    return best


def same_orbit(fa: dict, fb: dict, tol_tstar: float = TOL_TSTAR, tol_fp: float = TOL_FP,
               tol_mass: float = TOL_MASS, use_extrema: bool = True) -> bool:
    """True if two fingerprints describe the same primitive orbit up to scale, body order,
    phase, rotation, reflection and time reversal.  Needs `_masses` in both (set by
    `attach_masses`) when the masses are not all equal."""
    fa_m, fb_m = np.asarray(fa["mass_fractions"]), np.asarray(fb["mass_fractions"])
    if np.max(np.abs(fa_m - fb_m)) > tol_mass:
        return False
    if abs(fa["tstar_prim"] - fb["tstar_prim"]) > tol_tstar * max(fa["tstar_prim"], fb["tstar_prim"]):
        return False
    if abs(fa["lstar"] - fb["lstar"]) > 10 * tol_tstar * max(1.0, fa["lstar"], fb["lstar"]):
        return False
    return fp_distance(fa, fb, use_extrema) < tol_fp


def attach_masses(fp: dict, masses) -> dict:
    fp["_masses"] = [float(x) for x in masses]
    return fp


def canonical_vector(fp: dict, masses, digits: int = 6) -> list:
    """One fixed ordering of the fingerprint, for display and hashing: bodies sorted by mass,
    ties broken by the rounded features of the opposite pair.  Use `fp_distance` (not equality
    of this vector) to decide identity: rounding can split a tie differently for two copies."""
    mom, amps = primitive_features(fp)
    m = np.asarray(masses, dtype=float) / float(np.sum(masses))
    feats = {b: tuple(float(f"{x:.{digits}g}") for x in np.concatenate([mom[p], amps[p]]))
             for p, b in enumerate(OPPOSITE)}
    order = sorted(range(NB), key=lambda b: (round(float(m[b]), 9), feats[b]))
    return [list(feats[b]) for b in order]


# ---------------------------------------------------------------------------------------------
# 5. Exact-string scale-free periods (Sofia databases)
# ---------------------------------------------------------------------------------------------
def sig_digits(s: str) -> int:
    """Number of significant digits printed in a decimal string such as 0.1457...e+2."""
    mant = re.split(r"[eE]", s.strip())[0].lstrip("+-").replace(".", "").lstrip("0")
    return len(mant)


def tstar_string_key(tstar_str: str):
    """(Decimal value, significant digits printed) of a published T* string."""
    return Decimal(tstar_str.strip()), sig_digits(tstar_str)


def cluster_tstar_strings(items, guard: int = 4):
    """Group records whose published T* agree to all the digits both of them carry.

    items: list of (key, tstar_string) or (key, tstar_string, digits).  `digits` is the NOMINAL
    number of digits of the file the row comes from (a printed number that ends in zeros shows
    fewer digits than it carries, so the count of printed digits of one row is a lower bound
    only; pass the file's nominal count).  Two records are linked when
        |T*_a - T*_b| <= 10^-(min(d_a, d_b) - guard) * T*.
    Links are made between neighbours in sorted order; the reference of a running cluster is
    its most precise member.  Returns (labels: key -> cluster number, gaps: relative gaps
    between successive DISTINCT clusters, spread: largest relative difference accepted inside
    a cluster)."""
    vals = []
    for it in items:
        key, s = it[0], it[1]
        d, nd = tstar_string_key(s)
        if len(it) > 2 and it[2]:
            nd = int(it[2])
        vals.append((d, nd, key))
    vals.sort(key=lambda t: t[0])
    labels, gaps = {}, []
    cur, spread = -1, 0.0
    with localcontext() as ctx:
        ctx.prec = 220
        prev = None
        for d, nd, key in vals:
            new = True
            if prev is not None:
                pd, pnd = prev
                tol = Decimal(10) ** (-(min(nd, pnd) - guard))
                rel = abs(d - pd) / d
                if rel <= tol:
                    new = False
                    spread = max(spread, float(rel))
                else:
                    gaps.append(float(rel))
            if new:
                cur += 1
            labels[key] = cur
            prev = (d, nd) if (new or nd >= prev[1]) else prev
    return labels, gaps, spread


# ---------------------------------------------------------------------------------------------
# 6. Topological symbols: free-group words and syzygy sequences
# ---------------------------------------------------------------------------------------------
_SWAP = str.maketrans("abAB", "ABab")
_AB = str.maketrans("abAB", "baBA")


def expand_word(w: str) -> str:
    """Expand forms like (abAB)^3 and remove anything that is not a letter a, b, A, B."""
    w = w.strip()

    def rep(mo):
        return mo.group(1) * int(mo.group(2))
    prev = None
    while prev != w:
        prev = w
        w = re.sub(r"\(([abAB]+)\)\^\{?(\d+)\}?", rep, w)
    return re.sub(r"[^abAB]", "", w)


def reduce_word(w: str) -> str:
    """Free and cyclic reduction (cancel xX, also across the ends)."""
    st = []
    for ch in w:
        if st and st[-1] != ch and st[-1].lower() == ch.lower():
            st.pop()
        else:
            st.append(ch)
    while len(st) >= 2 and st[0] != st[-1] and st[0].lower() == st[-1].lower():
        st = st[1:-1]
    return "".join(st)


def _least_rotation(s: str) -> str:
    return min(s[i:] + s[:i] for i in range(len(s))) if s else s


def canonical_word(w: str) -> str:
    """Cyclically reduced word, least under rotation, inversion, a<->A & b<->B, a<->b & A<->B.
    (Only these simple symmetries; a general relabelling of the bodies acts by an automorphism
    that can change the word length and is handled through `word_to_syzygy` instead.)"""
    w = reduce_word(expand_word(w))
    cands = []
    for u in (w, w[::-1].translate(_SWAP)):
        for t in (u, u.translate(_SWAP), u.translate(_AB), u.translate(_SWAP).translate(_AB)):
            cands.append(_least_rotation(t))
    return min(cands) if cands else ""


# A loop on the shape sphere, projected from one collision point, is a loop in the plane with
# two punctures on the real axis; the axis is the set of collinear configurations and its three
# segments are the three syzygy types.  From a base point in the upper half plane:
#   a (clockwise around the right puncture)          crosses segment 3 then segment 2
#   b (counter-clockwise around the left puncture)   crosses segment 1 then segment 2
_LETTER_SYZ = {"a": "32", "A": "23", "b": "12", "B": "21"}


def word_to_syzygy(w: str) -> str:
    """Syzygy symbol sequence (segments 1, 2, 3) crossed by a free-group word."""
    return "".join(_LETTER_SYZ[ch] for ch in expand_word(w))


def reduce_syzygy(seq: str) -> str:
    """Remove stutters (xx) repeatedly, also across the ends: what is left labels the free
    homotopy class of the closed curve on the shape sphere minus the collision points."""
    st = []
    for ch in seq:
        if st and st[-1] == ch:
            st.pop()
        else:
            st.append(ch)
    while len(st) >= 2 and st[0] == st[-1]:
        st = st[1:-1]
    return "".join(st)


def canonical_syzygy(seq: str, reduce: bool = True) -> str:
    """Least representative of a cyclic syzygy sequence under the 6 relabellings of the
    symbols, rotation and reversal (optionally after stutter reduction)."""
    seq = re.sub(r"[^123]", "", seq)
    if reduce:
        seq = reduce_syzygy(seq)
    if not seq:
        return ""
    best = None
    for perm in itertools.permutations("123"):
        t = seq.translate(str.maketrans("123", "".join(perm)))
        for u in (t, t[::-1]):
            r = _least_rotation(u)
            if best is None or r < best:
                best = r
    return best


def primitive_root(s: str):
    """(root, power) with s = root^power as a cyclic string and power maximal."""
    n = len(s)
    for d in range(1, n + 1):
        if n % d == 0 and s[:d] * (n // d) == s:
            return s[:d], n // d
    return s, 1


def topological_class(word: str | None = None, syzygy: str | None = None):
    """Canonical reduced cyclic syzygy class from a free-group word or a syzygy sequence
    (full period, starting syzygy written once).  Returns (class string, root, power) or None.
    The class of the figure-eight and of all its satellites is a power of '123'."""
    if word:
        c = canonical_syzygy(word_to_syzygy(word))
    elif syzygy:
        c = canonical_syzygy(syzygy)
    else:
        return None
    root, power = primitive_root(c)
    return c, root, power


# ---------------------------------------------------------------------------------------------
# 7. Transformations used by the tests (and to build canonical states)
# ---------------------------------------------------------------------------------------------
def transform_record(rec: dict, scale: float = 1.0, mass_scale: float = 1.0, rotate: float = 0.0,
                     reflect: bool = False, perm=None, reverse: bool = False) -> dict:
    """A record of the SAME orbit seen differently.  scale: lengths x scale (times x scale^1.5).
    mass_scale: masses x c (times x c^-0.5 at fixed lengths).  rotate: angle about z.
    reflect: y -> -y.  perm: new body order (new[i] = old[perm[i]]).  reverse: time reversal."""
    m = np.asarray(rec["masses"], dtype=float) * mass_scale
    q = np.asarray(rec["q0"], dtype=float) * scale
    v = np.asarray(rec["v0"], dtype=float) * scale ** -0.5 * mass_scale ** 0.5
    T = float(rec["period"]) * scale ** 1.5 * mass_scale ** -0.5
    th = float(rec.get("relative_rotation", 0.0) or 0.0)
    if reflect:
        q[:, 1], v[:, 1], th = -q[:, 1], -v[:, 1], -th
    if reverse:
        v, th = -v, -th
    if rotate:
        q, v = _rot_apply(rotate, q), _rot_apply(rotate, v)
    if perm is not None:
        perm = list(perm)
        m, q, v = m[perm], q[perm], v[perm]
    out = dict(rec)
    out.update({"masses": m.tolist(), "q0": q.tolist(), "v0": v.tolist(), "period": T,
                "relative_rotation": th})
    return out


def phase_shift_record(rec: dict, fraction: float, tol: float = 1e-15) -> dict:
    """The same orbit started a fraction of the period later (double precision flow)."""
    from . import dynamics as dyn
    dim = len(rec["q0"][0])
    s0 = dyn.flatten(rec["q0"], rec["v0"])
    s1 = dyn.propagate(s0, rec["masses"], fraction * float(rec["period"]), dim, tol=tol)
    out = dict(rec)
    out["q0"] = s1[:NB * dim].reshape(NB, dim).tolist()
    out["v0"] = s1[NB * dim:].reshape(NB, dim).tolist()
    return out


# ---------------------------------------------------------------------------------------------
# 8. Batch job (for rfi.jobs.run): item -> JSON-serialisable fingerprint
# ---------------------------------------------------------------------------------------------
def fingerprint_item(rec: dict) -> dict:
    """The minimal picklable item for `fingerprint_job` (identity fields only)."""
    return {"id": rec["id"], "masses": rec["masses"], "q0": rec["q0"], "v0": rec["v0"],
            "period": rec["period"], "relative_rotation": rec.get("relative_rotation", 0.0) or 0.0}


def fingerprint_job(item: dict) -> dict:
    """Worker: double-precision fingerprint of one item; never raises."""
    try:
        fp = fingerprint(item["masses"], item["q0"], item["v0"], item["period"],
                         item.get("relative_rotation", 0.0), max_steps=item.get("max_steps", 400000))
    except Exception as exc:  # noqa: BLE001
        return {"id": item["id"], "ok": False, "error": repr(exc)[:200]}
    fp["id"] = item["id"]
    for k in ("mass_fractions", "mass_ratios"):
        fp[k] = list(fp[k])
    # compact form of the sub-period table: mismatch at T/k for k = 2..kmax, angle of the best k
    sub = fp.pop("sub", {}) or {}
    fp["sub_mismatch"] = [float(f"{sub[k][1]:.3e}") if k in sub else None for k in range(2, SUB_KMAX + 1)]
    pm = fp.get("prim_mult", 1)
    fp["sub_angle"] = sub[pm][0] if pm in sub else None
    for k in ("ell", "tau", "mbar", "K", "prec"):
        fp.pop(k, None)
    for k, v in list(fp.items()):
        if isinstance(v, float) and not math.isfinite(v):
            fp[k] = None
    return fp
