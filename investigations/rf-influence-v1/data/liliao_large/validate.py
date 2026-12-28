"""Numerical confirmation of the starting-state conventions of the source "liliao_large".

What it does
------------
Pass A (double precision, the specified check). For every subset of loader.py it integrates a
sample of records (the first 5, the last 5 and N_RANDOM random ones, fixed seed) over ONE stated
period with heyoka's adaptive Taylor integrator (tol 1e-18, double precision) and records

* the closure error  max_i |z_i(T)' - z_i(0)|  over all position and velocity components,
  where ' means "rotated back by relative_rotation about the centre of mass" (a no-op when
  relative_rotation = 0);
* energy and angular momentum at t = 0 and their drift over the period;
* the monodromy matrix from the first-order variational equations, its spectral radius, its
  2-norm and the stability indices T_k = lambda_k + 1/lambda_k of the non-trivial multiplier
  pairs. For relative periodic orbits the matrix used is R(-theta) M.
* a test that T is not a multiple of a shorter period: the rotation-invariant mismatch between
  the states at T/k (k = 2..6) and at 0;
* for the relative periodic subsets, the closure error under the alternative conventions
  (rotation by -theta, no rotation, rotation about the source's origin instead of the centre of
  mass), to show that the adopted convention is the only one that closes.

Pass B (multiprecision; skipped with --no-mp). The same sample is integrated again with heyoka
in 128-bit reals (tol 1e-26), the state being rebuilt from the ORIGINAL decimal strings
(loader.rebuild_state). This separates "the published digits do not define a closed orbit" from
"double-precision round-off was amplified along the orbit": the long three-dimensional orbits
amplify round-off by many orders of magnitude inside one period, so their double-precision
closure error and, above all, their double-precision monodromy matrix are not trustworthy.
Pass B recomputes the closure error (every sampled record) and the stability indices (power
sums and polynomial roots in mpmath; every planar record, and of the 3-D records every 6th
sampled one plus every one whose double-precision result contradicts the source's flag) and
compares "all indices real and inside (-2, 2)" with the source's flag ("undecided" when an
index is within 1e-7 of the boundary, which the published digits cannot resolve).
THIS IS A SPOT CHECK of what the flag means, not a ground-truth labeller.

``--all`` additionally integrates EVERY record of every subset in double precision (closure,
energy, angular momentum; no variational equations), re-integrates in 128-bit reals every record
whose double-precision closure error exceeds the threshold, lists records of the spatial
catalogue that coincide in both scale-invariant numbers T|E|^(3/2) and |L||E|^(1/2) (same
orbit, different starting phase and scale), and writes validation_full.json.

Usage (from anywhere; no network):
    python validate.py                # passes A and B -> validation.json  (B: tens of minutes
                                      #   on 12 cores, nearly all for 3-D monodromy matrices)
    python validate.py --no-mp        # pass A only (about 2 min)
    python validate.py --only-all     # full sweep  -> validation_full.json (a few minutes)

"Small" closure error: see PROVENANCE.md. In short the source gives 15 significant digits, so
the starting state and T carry a rounding error of about 5e-16 ... 5e-15; the closure error is
that times the gain ||M|| of the linearised period map (plus the authors' own Newton tolerance,
1e-10 ... 1e-12 on the return distance). A wrong convention gives errors of order 1e-2 ... 1.
The pass threshold used here is 1e-6.
"""
from __future__ import annotations

import argparse
import datetime
import json
import math
import os
import random
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import loader  # noqa: E402

SEED = 20261224
N_RANDOM = 40
TOL = 1e-18
THRESHOLD = 1e-6
MP_PREC = 128          # bits (about 38 significant digits)
MP_TOL_EXP = -26       # Taylor tolerance 1e-26 in pass B
MP_VAR_3D_STRIDE = 6   # pass B: 3-D monodromy matrices only for every 6th sampled record (cost)
MARGIN_TOL = 1e-7      # |2 - |T_k|| below this cannot be decided from the published digits
# Only development-tier subsets are validated here (notes/11_completeness_review.md, finding 2b).
# This script stores each record's source flag and recomputes its stability indices, so it must
# not run over a lock-box subset (tier "lockbox" in rfi.catalog.TIERS) before that subset is
# opened. Until 25 December 2026 this line was `SUBSETS = loader.SUBSETS`; the outputs of that
# run for the lock-box subsets lie in sealed/ (data/SEALED_FILES.md).
sys.path.insert(0, os.path.join(HERE, "..", "..", "src"))
from rfi import catalog as _catalog  # noqa: E402   (only the tier table is used)

SUBSETS = tuple(s for s in loader.SUBSETS if _catalog.tier(loader.SOURCE, s) == "dev")

_INTEGRATORS = {}


def _system(dim):
    import heyoka as hy

    q = [[hy.expression(f"q{i}{k}") for k in range(dim)] for i in range(3)]
    v = [[hy.expression(f"v{i}{k}") for k in range(dim)] for i in range(3)]
    m = [hy.par[i] for i in range(3)]
    eqs = []
    for i in range(3):
        for k in range(dim):
            eqs.append((q[i][k], v[i][k]))
    for i in range(3):
        terms = [[] for _ in range(dim)]
        for j in range(3):
            if j == i:
                continue
            d = [q[j][k] - q[i][k] for k in range(dim)]
            inv = hy.sum([dk * dk for dk in d]) ** (-1.5)
            for k in range(dim):
                terms[k].append(m[j] * d[k] * inv)
        for k in range(dim):
            eqs.append((v[i][k], hy.sum(terms[k])))
    return eqs


def integrator(dim, variational=False):
    """State ordering: q1, q2, q3, v1, v2, v3 (each of length dim); masses are parameters."""
    import heyoka as hy

    key = (dim, variational)
    if key not in _INTEGRATORS:
        sysm = _system(dim)
        n = 6 * dim
        if variational:
            sysm = hy.var_ode_sys(sysm, hy.var_args.vars, order=1)
            ta = hy.taylor_adaptive(sysm, [0.0] * n, tol=TOL, pars=[1.0, 1.0, 1.0],
                                    compact_mode=True)
        else:
            ta = hy.taylor_adaptive(sysm, [0.0] * n, tol=TOL, pars=[1.0, 1.0, 1.0])
        _INTEGRATORS[key] = ta
    return _INTEGRATORS[key]


def flatten(rec):
    return np.array([c for b in rec["q0"] for c in b] + [c for b in rec["v0"] for c in b])


def rot_block(angle, dim):
    """Rotation by +angle (counter-clockwise in x-y) acting on one body's dim-vector."""
    c, s = math.cos(angle), math.sin(angle)
    r = np.eye(dim)
    r[0, 0], r[0, 1], r[1, 0], r[1, 1] = c, -s, s, c
    return r


def rot_state(angle, dim):
    return np.kron(np.eye(6), rot_block(angle, dim))


def energy_L(z, masses, dim):
    q = z[: 3 * dim].reshape(3, dim)
    v = z[3 * dim:].reshape(3, dim)
    m = np.asarray(masses)
    kin = 0.5 * float(np.sum(m[:, None] * v * v))
    pot = 0.0
    for i in range(3):
        for j in range(i + 1, 3):
            pot -= m[i] * m[j] / float(np.linalg.norm(q[i] - q[j]))
    if dim == 2:
        L = [0.0, 0.0, float(np.sum(m * (q[:, 0] * v[:, 1] - q[:, 1] * v[:, 0])))]
    else:
        L = [float(x) for x in np.sum(m[:, None] * np.cross(q, v), axis=0)]
    return kin + pot, L


def propagate(z0, masses, period, dim, variational=False):
    ta = integrator(dim, variational)
    n = 6 * dim
    ta.time = 0.0
    ta.pars[:] = masses
    ta.state[:n] = z0
    if variational:
        ta.state[n:] = np.eye(n).ravel()
    res = ta.propagate_until(float(period))
    outcome = str(res[0])
    nsteps = int(res[3])
    zT = np.array(ta.state[:n])
    M = np.array(ta.state[n:]).reshape(n, n) if variational else None
    return zT, M, outcome, nsteps


def closure(z0, zT, angle, dim):
    back = rot_state(-angle, dim) @ zT if angle != 0.0 else zT
    d = np.abs(back - z0)
    return float(d.max()), float(d[: 3 * dim].max()), float(d[3 * dim:].max())


def trivial_power_sums(dim, angle, kmax=3):
    """Sum of lambda^k over the TRIVIAL multipliers of R(-angle) M.

    Planar (12 x 12): centre-of-mass translations and boosts give exp(+-i angle), each twice;
    time/energy and rotation/angular momentum give 1 four times.  -> 4 cos(k angle) + 4.
    Spatial (18 x 18), periodic in the inertial frame, L != 0: 6 (centre of mass) + 2
    (time/energy) + 4 (rotations) unit multipliers -> 12.
    """
    if dim == 2:
        return [4.0 * math.cos(k * angle) + 4.0 for k in range(1, kmax + 1)]
    if angle != 0.0:
        raise NotImplementedError("spatial relative periodic orbits are not in this source")
    return [12.0] * kmax


def stability_indices(Mrel, dim, angle=0.0):
    """Indices T_k = lambda_k + 1/lambda_k of the non-trivial multiplier pairs, from power sums
    of the full matrix (robust against the Jordan blocks of the trivial multipliers).
    Planar: 2 pairs. Spatial: 3 pairs. Double precision; see mp_check for the accurate one."""
    npairs = 2 if dim == 2 else 3
    triv = trivial_power_sums(dim, angle)
    M2 = Mrel @ Mrel
    p1 = np.trace(Mrel) - triv[0]
    p2 = np.trace(M2) - triv[1]
    S1 = p1
    S2 = p2 + 2 * npairs
    e1 = S1
    e2 = (e1 * S1 - S2) / 2.0
    if npairs == 2:
        coeffs = [1.0, -e1, e2]
    else:
        p3 = np.trace(M2 @ Mrel) - triv[2]
        S3 = p3 + 3 * S1
        e3 = (e2 * S1 - e1 * S2 + S3) / 3.0
        coeffs = [1.0, -e1, e2, -e3]
    return np.roots(coeffs)


def classify_indices(re, im):
    """(stable, margin): stable iff every index is real and strictly inside (-2, 2).
    margin = min_k (2 - |Re T_k|) when all are real, else minus the largest |Im|; negative
    means unstable, a value near 0 means the decision is delicate."""
    scale = max(1.0, max(abs(x) for x in re))
    max_im = max(abs(x) for x in im)
    if max_im > 1e-9 * scale:
        return False, -max_im
    margin = min(2.0 - abs(x) for x in re)
    return margin > 0.0, margin


# ---------------------------------------------------------------------------------------------
# pass B: multiprecision
# ---------------------------------------------------------------------------------------------
_MP_INTEGRATORS = {}


def _mp_integrator(dim):
    import heyoka as hy

    if dim not in _MP_INTEGRATORS:
        real = hy.real
        n = 6 * dim
        sysm = hy.var_ode_sys(_system(dim), hy.var_args.vars, order=1)
        _MP_INTEGRATORS[dim] = hy.taylor_adaptive(
            sysm, [real(0, MP_PREC)] * n, tol=real(10, MP_PREC) ** MP_TOL_EXP,
            pars=[real(1, MP_PREC)] * 3, fp_type=real, prec=MP_PREC, compact_mode=True)
    return _MP_INTEGRATORS[dim]


def _mp_plain_integrator(dim):
    import heyoka as hy

    key = ("plain", dim)
    if key not in _MP_INTEGRATORS:
        real = hy.real
        _MP_INTEGRATORS[key] = hy.taylor_adaptive(
            _system(dim), [real(0, MP_PREC)] * (6 * dim), tol=real(10, MP_PREC) ** MP_TOL_EXP,
            pars=[real(1, MP_PREC)] * 3, fp_type=real, prec=MP_PREC)
    return _MP_INTEGRATORS[key]


def mp_check(job):
    """job = dict(id, dim, ic_strings, variational). Returns closure error and (optionally)
    stability indices computed with 128-bit reals from the original decimal strings."""
    import heyoka as hy
    import mpmath

    real = hy.real
    dim = job["dim"]
    n = 6 * dim
    t0 = time.time()
    out = {"id": job["id"]}
    try:
        m, q, v, T, rot = loader.rebuild_state(job["ic_strings"], lambda s: real(s, MP_PREC))
        z0 = np.array([c for b in q for c in b] + [c for b in v for c in b], dtype=real)
        var = job.get("variational", True)
        ta = _mp_integrator(dim) if var else _mp_plain_integrator(dim)
        ta.time = real(0, MP_PREC)
        ta.pars[:] = np.array(m, dtype=real)
        ta.state[:n] = z0
        if var:
            ta.state[n:] = np.array([real(int(x), MP_PREC) for x in np.eye(n, dtype=int).ravel()],
                                    dtype=real)
        res = ta.propagate_until(T)
        out["outcome"] = str(res[0])
        out["n_steps"] = int(res[3])
        mpmath.mp.prec = MP_PREC
        to_mp = lambda x: mpmath.mpf(str(x))  # noqa: E731
        ang = to_mp(rot)
        c, s_ = mpmath.cos(ang), mpmath.sin(ang)
        blk = mpmath.eye(dim)
        blk[0, 0], blk[0, 1], blk[1, 0], blk[1, 1] = c, s_, -s_, c      # R(-angle)
        Rm = mpmath.zeros(n)
        for b in range(6):
            for i in range(dim):
                for j in range(dim):
                    Rm[b * dim + i, b * dim + j] = blk[i, j]
        zT = mpmath.matrix([to_mp(x) for x in ta.state[:n]])
        z0m = mpmath.matrix([to_mp(x) for x in z0])
        d = Rm * zT - z0m
        out["closure_error"] = float(max(abs(x) for x in d))
        if var:
            M = mpmath.matrix(n, n)
            st = ta.state[n:]
            for i in range(n):
                for j in range(n):
                    M[i, j] = to_mp(st[i * n + j])
            Mrel = Rm * M
            npairs = 2 if dim == 2 else 3
            if dim == 2:
                triv = [4 * mpmath.cos(k * ang) + 4 for k in (1, 2, 3)]
            else:
                triv = [mpmath.mpf(12)] * 3
            M2 = Mrel * Mrel
            tr = lambda A: sum(A[i, i] for i in range(n))  # noqa: E731
            S1 = tr(Mrel) - triv[0]
            S2 = tr(M2) - triv[1] + 2 * npairs
            e1 = S1
            e2 = (e1 * S1 - S2) / 2
            if npairs == 2:
                coeffs = [mpmath.mpf(1), -e1, e2]
            else:
                S3 = tr(M2 * Mrel) - triv[2] + 3 * S1
                e3 = (e2 * S1 - e1 * S2 + S3) / 3
                coeffs = [mpmath.mpf(1), -e1, e2, -e3]
            roots = mpmath.polyroots(coeffs, maxsteps=200, extraprec=200)
            re = [float(mpmath.re(r)) for r in roots]
            im = [float(mpmath.im(r)) for r in roots]
            stable, margin = classify_indices(re, im)
            Mf = np.array([[float(Mrel[i, j]) for j in range(n)] for i in range(n)])
            out.update({
                "stability_indices_re": re,
                "stability_indices_im": im,
                "computed_linearly_stable": stable,
                "margin": margin,
                "norm2": float(np.linalg.norm(Mf, 2)),
                "spectral_radius_double_eig": float(np.max(np.abs(np.linalg.eigvals(Mf)))),
            })
    except Exception as exc:
        out["error"] = repr(exc)
    out["seconds"] = time.time() - t0
    return out


def _invariants(z, dim):
    """Rotation- and translation-invariant description of a state: the three distances, the
    three r_ij . v_ij and the three relative speeds squared."""
    q = z[: 3 * dim].reshape(3, dim)
    v = z[3 * dim:].reshape(3, dim)
    out = []
    for i, j in ((0, 1), (0, 2), (1, 2)):
        dq, dv = q[i] - q[j], v[i] - v[j]
        out += [float(np.linalg.norm(dq)), float(dq @ dv), float(dv @ dv)]
    return np.array(out)


def subharmonic_mismatch(rec, kmax=6):
    """Is the stated T a multiple of a shorter (relative) period? For k = 2..kmax compare the
    rotation-invariant description of the state at t = T/k with that at t = 0 (max abs
    difference). Values of order 1e-2 ... 1 for every k mean that T is not k times a shorter
    period, whatever the rotation angle. Double precision."""
    dim = rec["dim"]
    z0 = flatten(rec)
    ta = integrator(dim)
    ta.time = 0.0
    ta.pars[:] = rec["masses"]
    ta.state[:] = z0
    i0 = _invariants(z0, dim)
    res = {}
    for k in range(kmax, 1, -1):
        ta.propagate_until(rec["period"] / k)
        res[str(k)] = float(np.max(np.abs(_invariants(np.array(ta.state), dim) - i0)))
    return res


def check_record(rec, variational=True, alternatives=True):
    dim = rec["dim"]
    z0 = flatten(rec)
    masses = rec["masses"]
    T = rec["period"]
    ang = rec["relative_rotation"]
    out = {
        "id": rec["id"],
        "subset": rec["given"]["subset"],
        "row": rec["given"]["row"],
        "masses": masses,
        "period": T,
        "relative_rotation": ang,
        "flag_linearly_stable": rec["given"].get("linearly_stable"),
    }
    t0 = time.time()
    zT, M, outcome, nsteps = propagate(z0, masses, T, dim, variational)
    out["outcome"] = outcome
    out["n_steps"] = nsteps
    if not np.all(np.isfinite(zT)):
        out["closure_error"] = None
        out["error"] = "non-finite state at t = T"
        return out
    ce, cp, cv = closure(z0, zT, ang, dim)
    out["closure_error"] = ce
    out["closure_pos"] = cp
    out["closure_vel"] = cv
    E0, L0 = energy_L(z0, masses, dim)
    E1, L1 = energy_L(zT, masses, dim)
    out["energy"] = E0
    out["energy_drift"] = E1 - E0
    out["angular_momentum"] = L0
    out["angular_momentum_drift"] = float(np.max(np.abs(np.array(L1) - np.array(L0))))
    mt = sum(masses)
    out["com_drift"] = float(np.max(np.abs(
        (np.asarray(masses)[:, None] * zT[: 3 * dim].reshape(3, dim)).sum(axis=0) / mt)))
    if alternatives:
        sub = subharmonic_mismatch(rec)
        out["subharmonic_mismatch"] = sub
        out["subharmonic_mismatch_min"] = min(sub.values())
    if alternatives and ang != 0.0:
        # alternative conventions (must NOT close if the adopted one is the right one)
        c_src = np.array(loader.rebuild_state(rec, float, com_frame=False)[1]).ravel()
        shift = c_src - z0[: 3 * dim]          # = centre of mass in source coordinates, per body
        zs0 = z0.copy()
        zs0[: 3 * dim] += shift
        zsT = zT.copy()
        zsT[: 3 * dim] += shift
        out["alternatives"] = {
            "minus_theta_about_com": closure(z0, zT, -ang, dim)[0],
            "no_rotation": closure(z0, zT, 0.0, dim)[0],
            "plus_theta_about_source_origin": closure(zs0, zsT, ang, dim)[0],
        }
    if variational and M is not None and np.all(np.isfinite(M)):
        Mrel = rot_state(-ang, dim) @ M if ang != 0.0 else M
        ev = np.linalg.eigvals(Mrel)
        Tk = stability_indices(Mrel, dim, ang)
        re = [float(x.real) for x in Tk]
        im = [float(x.imag) for x in Tk]
        norm2 = float(np.linalg.norm(Mrel, 2))
        # loose tolerance on the imaginary parts: double precision
        scale = max(1.0, max(abs(x) for x in re))
        stable = bool(max(abs(x) for x in im) < 1e-6 * scale and max(abs(x) for x in re) < 2.0)
        flag = out["flag_linearly_stable"]
        out["monodromy_double"] = {
            "spectral_radius": float(np.max(np.abs(ev))),
            "norm2": norm2,
            "stability_indices_re": re,
            "stability_indices_im": im,
            "computed_linearly_stable": stable,
            "agrees_with_flag": None if flag is None else (stable == flag),
        }
        # expected closure error from 15-digit rounding of the starting state and of T
        out["expected_rounding_closure"] = 5e-15 * (norm2 + 1.0)
    out["seconds"] = time.time() - t0
    return out


def sample_indices(n, rng):
    if n <= 10 + N_RANDOM:
        return list(range(n))
    idx = list(range(5)) + list(range(n - 5, n))
    idx += sorted(rng.sample(range(5, n - 5), N_RANDOM))
    return idx


def distribution(vals):
    a = np.array([v for v in vals if v is not None], dtype=float)
    if a.size == 0:
        return {}
    q = np.quantile(a, [0.0, 0.1, 0.5, 0.9, 0.99, 1.0])
    edges = [0.0, 1e-13, 1e-12, 1e-11, 1e-10, 1e-9, 1e-8, 1e-7, 1e-6, 1e-4, 1e-2, float("inf")]
    hist = {}
    for lo, hi in zip(edges[:-1], edges[1:]):
        hist[f"[{lo:g}, {hi:g})"] = int(np.sum((a >= lo) & (a < hi)))
    return {"n": int(a.size), "min": q[0], "p10": q[1], "median": q[2], "p90": q[3],
            "p99": q[4], "max": q[5], "n_above_threshold": int(np.sum(a > THRESHOLD)),
            "n_failed_integration": len(vals) - int(a.size), "histogram": hist}


def fd_check_variational(rec):
    """Finite-difference check of the layout of heyoka's variational state: column j of the
    reshaped matrix must be d z(T) / d z_j(0)."""
    dim = rec["dim"]
    z0 = flatten(rec)
    _, M, _, _ = propagate(z0, rec["masses"], rec["period"], dim, True)
    h = 1e-6
    worst = 0.0
    for j in (0, 1, 3 * dim + 1):
        zp = z0.copy()
        zp[j] += h
        zm = z0.copy()
        zm[j] -= h
        fp = propagate(zp, rec["masses"], rec["period"], dim)[0]
        fm = propagate(zm, rec["masses"], rec["period"], dim)[0]
        col = (fp - fm) / (2 * h)
        worst = max(worst, float(np.max(np.abs(col - M[:, j])) / max(1.0, np.max(np.abs(col)))))
    return worst


# ---------------------------------------------------------------------------------------------
def flag_verdict(flag, margin):
    """Compare the source's flag with the multiprecision margin min_k(2 - |T_k|) (or minus the
    largest imaginary part). 'undecided' when |margin| <= MARGIN_TOL: the published digits
    (15 or 16, and a Newton tolerance of 1e-10 ... 1e-12) do not fix the indices better."""
    if flag is None or margin is None:
        return None
    if abs(margin) <= MARGIN_TOL:
        return "undecided"
    return "agree" if (margin > 0) == bool(flag) else "disagree"


def summarise_flags(rows):
    """Summary of pass B stability results for one subset (rows carry r["multiprecision"])."""
    have = [r for r in rows if "margin" in r.get("multiprecision", {})]
    for r in have:
        r["multiprecision"]["verdict"] = flag_verdict(r["flag_linearly_stable"],
                                                      r["multiprecision"]["margin"])
    verd = [r["multiprecision"]["verdict"] for r in have]
    st = [r["multiprecision"]["margin"] for r in have if r["flag_linearly_stable"] is True]
    un = [r["multiprecision"]["margin"] for r in have if r["flag_linearly_stable"] is False]
    near2 = [min(abs(2.0 - x) for x in r["multiprecision"]["stability_indices_re"])
             for r in have]

    def rng(v):
        return ({"n": len(v), "min": float(min(v)), "median": float(np.median(v)),
                 "max": float(max(v))} if v else {"n": 0})

    return {
        "margin_tolerance": MARGIN_TOL,
        "n_with_multiprecision_monodromy": len(have),
        "agree": verd.count("agree"),
        "disagree": verd.count("disagree"),
        "undecided": verd.count("undecided"),
        "margin_of_records_flagged_stable": rng(st),
        "margin_of_records_flagged_unstable": rng(un),
        "n_flagged_stable_with_margin_below_1e-3": int(sum(1 for x in st if x < 1e-3)),
        "distance_of_nearest_index_to_plus_2": rng(near2),
        "n_with_an_index_within_1e-3_of_plus_2": int(sum(1 for x in near2 if x < 1e-3)),
        "disagreements": [
            {"id": r["id"], "flag": r["flag_linearly_stable"],
             "indices_re": r["multiprecision"]["stability_indices_re"],
             "indices_im": r["multiprecision"]["stability_indices_im"],
             "margin": r["multiprecision"]["margin"]}
            for r in have if r["multiprecision"]["verdict"] == "disagree"],
        "undecided_records": [
            {"id": r["id"], "flag": r["flag_linearly_stable"],
             "margin": r["multiprecision"]["margin"]}
            for r in have if r["multiprecision"]["verdict"] == "undecided"],
    }


def resummarise():
    """Recompute the flag summaries of an existing validation.json (no integration)."""
    path = os.path.join(HERE, "validation.json")
    result = json.load(open(path))
    # "_stripped_copy" marks a copy written by data/strip_sealed_copies.py; the file rewritten
    # below is a new output of this script and must not carry the mark
    result.pop("_stripped_copy", None)
    for s, sub in result["subsets"].items():
        for r in sub["records"]:
            r.get("multiprecision", {}).pop("agrees_with_flag", None)
        sub["summary"]["flags_multiprecision"] = summarise_flags(sub["records"])
        for k in ("flag_agreement_multiprecision", "flag_disagreements_multiprecision",
                  "n_with_abs_margin_below_1e-3"):
            sub["summary"].pop(k, None)
        f = sub["summary"]["flags_multiprecision"]
        print(f"{s:15s} monodromy(mp) n={f['n_with_multiprecision_monodromy']:3d}  agree "
              f"{f['agree']}  disagree {f['disagree']}  undecided {f['undecided']}")
    json.dump(result, open(path, "w"), indent=1)


def _now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def _pool(nproc):
    import multiprocessing as mp

    return mp.get_context("spawn").Pool(nproc)


def run_sample(nproc, do_mp=True):
    import heyoka

    rng = random.Random(SEED)
    result = {
        "source": loader.SOURCE,
        "created_utc": _now(),
        "pass_A": f"heyoka {heyoka.__version__} taylor_adaptive, tol={TOL:g}, double precision",
        "pass_B": (f"heyoka {heyoka.__version__} taylor_adaptive, {MP_PREC}-bit reals, "
                   f"tol=1e{MP_TOL_EXP}, state rebuilt from the original decimal strings; "
                   "stability indices by power sums and polynomial roots in mpmath")
                  if do_mp else "not run",
        "seed": SEED,
        "sampling": f"first 5, last 5 and {N_RANDOM} random records per subset",
        "closure_definition": "max abs difference over all position and velocity components "
                              "between R(-relative_rotation) z(T) and z(0), centre-of-mass frame",
        "threshold": THRESHOLD,
        "stability_rule": "computed stable iff every index T_k = lambda_k + 1/lambda_k of the "
                          "non-trivial multiplier pairs is real and strictly inside (-2, 2); "
                          "margin = min(2 - |T_k|), or minus the largest imaginary part; the "
                          f"comparison with the flag is 'undecided' when |margin| <= {MARGIN_TOL:g}",
        "subsets": {},
    }
    sampled = {}
    for s in SUBSETS:
        recs = loader.load(s)
        idx = sample_indices(len(recs), rng)
        rows = [check_record(recs[i]) for i in idx]
        fd = fd_check_variational(recs[idx[len(idx) // 2]])
        sampled[s] = (len(recs), [recs[i] for i in idx], rows, fd)
        ce = distribution([r.get("closure_error") for r in rows])
        print(f"A {s:15s} sampled {len(rows):3d}  closure median {ce['median']:.2e}  "
              f"max {ce['max']:.2e}", flush=True)
    if do_mp:
        # Multiprecision jobs, one per distinct record id ("pianotrio" shares ids with
        # "spatial10059"). Closure for every sampled record. Monodromy matrix for every planar
        # record; for the 3-D records (about 100 times dearer) only for every
        # MP_VAR_3D_STRIDE-th sampled record of a subset and for every record whose
        # double-precision stability result contradicts the source's flag.
        jobs = {}
        for s in SUBSETS:
            for pos, (rec, row) in enumerate(zip(sampled[s][1], sampled[s][2])):
                dis = row.get("monodromy_double", {}).get("agrees_with_flag") is False
                var = rec["dim"] == 2 or pos % MP_VAR_3D_STRIDE == 0 or dis
                j = jobs.setdefault(rec["id"], {"id": rec["id"], "dim": rec["dim"],
                                                "ic_strings": rec["ic_strings"],
                                                "variational": False, "period": rec["period"]})
                j["variational"] = j["variational"] or var
        jobs = list(jobs.values())
        for j in jobs:
            j["cost"] = j["period"] * (1.0 if j["dim"] == 2 else 2.0) * (25.0 if j["variational"]
                                                                        else 1.0)
        jobs.sort(key=lambda j: -j["cost"])
        t0 = time.time()
        with _pool(nproc) as pool:
            mp_rows = pool.map(mp_check, jobs, chunksize=1)
        result["pass_B_jobs"] = {
            "n": len(jobs), "n_with_monodromy": sum(1 for j in jobs if j["variational"]),
            "n_3d_with_monodromy": sum(1 for j in jobs if j["variational"] and j["dim"] == 3),
            "seconds_wall": time.time() - t0}
        print(f"B multiprecision pass: {len(jobs)} integrations in {time.time() - t0:.0f} s",
              flush=True)
        mp_by = {j["id"]: r for j, r in zip(jobs, mp_rows)}
    for s in SUBSETS:
        n_all, recs, rows, fd = sampled[s]
        if do_mp:
            for r in rows:
                m = dict(mp_by[r["id"]])
                m.pop("id", None)
                r["multiprecision"] = m
        ce = [r.get("closure_error") for r in rows]
        ratio = [r["closure_error"] / r["expected_rounding_closure"] for r in rows
                 if r.get("closure_error") is not None and "expected_rounding_closure" in r]
        Ls = [float(np.linalg.norm(r["angular_momentum"])) for r in rows
              if "angular_momentum" in r]
        summ = {
            "n_records_in_subset": n_all,
            "n_sampled": len(rows),
            "closure_error_double": distribution(ce),
            "energy_drift_max_abs_double": float(max(abs(r["energy_drift"]) for r in rows
                                                     if "energy_drift" in r)),
            "angular_momentum_drift_max_abs_double": float(
                max(r["angular_momentum_drift"] for r in rows if "angular_momentum_drift" in r)),
            "angular_momentum_abs_range": [min(Ls), max(Ls)],
            "energy_range": [float(min(r["energy"] for r in rows if "energy" in r)),
                             float(max(r["energy"] for r in rows if "energy" in r))],
            "closure_double_over_expected_rounding_median": float(np.median(ratio)),
            "closure_double_over_expected_rounding_max": float(np.max(ratio)),
            "variational_layout_fd_check_rel_err": fd,
            "subharmonic_mismatch_min_over_sample": float(
                min(r["subharmonic_mismatch_min"] for r in rows
                    if "subharmonic_mismatch_min" in r)),
        }
        agree_d = [r["monodromy_double"]["agrees_with_flag"] for r in rows
                   if "monodromy_double" in r]
        summ["flag_agreement_double"] = {"agree": agree_d.count(True),
                                         "disagree": agree_d.count(False)}
        if any("alternatives" in r for r in rows):
            alt = {}
            for k in ("minus_theta_about_com", "no_rotation", "plus_theta_about_source_origin"):
                vals = [r["alternatives"][k] for r in rows if "alternatives" in r]
                alt[k] = {"min": float(min(vals)), "median": float(np.median(vals)),
                          "max": float(max(vals))}
            summ["alternative_conventions_closure_double"] = alt
        ok_double = (summ["closure_error_double"].get("n_above_threshold", 1) == 0
                     and summ["closure_error_double"].get("n_failed_integration", 1) == 0)
        summ["confirmed_double"] = bool(ok_double)
        if do_mp:
            mrows = [r["multiprecision"] for r in rows]
            cm = distribution([m.get("closure_error") for m in mrows])
            summ["closure_error_multiprecision"] = cm
            ratio_mp = [m["closure_error"] / (5e-15 * (m["norm2"] + 1.0)) for m in mrows
                        if m.get("closure_error") is not None and "norm2" in m]
            summ["closure_mp_over_expected_rounding_median"] = float(np.median(ratio_mp))
            summ["closure_mp_over_expected_rounding_max"] = float(np.max(ratio_mp))
            summ["flags_multiprecision"] = summarise_flags(rows)
            summ["mp_errors"] = [m["error"] for m in mrows if "error" in m]
            summ["confirmed_multiprecision"] = bool(
                cm.get("n_above_threshold", 1) == 0 and cm.get("n_failed_integration", 1) == 0)
        summ["confirmed"] = bool(summ.get("confirmed_multiprecision", False)
                                 or summ["confirmed_double"])
        result["subsets"][s] = {"summary": summ, "records": rows}
        line = (f"{s:15s} n={len(rows):3d} closure(double) median "
                f"{summ['closure_error_double']['median']:.2e} max "
                f"{summ['closure_error_double']['max']:.2e}")
        if do_mp:
            fa = summ["flags_multiprecision"]
            line += (f" | closure(mp) median {cm['median']:.2e} max {cm['max']:.2e} | flag "
                     f"agree/disagree/undecided {fa['agree']}/{fa['disagree']}/{fa['undecided']}")
        print(line + f" | confirmed={summ['confirmed']}", flush=True)
    with open(os.path.join(HERE, "validation.json"), "w") as fh:
        json.dump(result, fh, indent=1)
    return result


def _sweep_one(rec):
    try:
        r = check_record(rec, variational=False, alternatives=False)
    except Exception as exc:  # keep the sweep going, report the failure
        return {"id": rec["id"], "closure_error": None, "error": repr(exc)}
    return {k: r.get(k) for k in ("id", "row", "masses", "period", "flag_linearly_stable",
                                  "closure_error", "energy", "energy_drift", "angular_momentum",
                                  "angular_momentum_drift", "n_steps", "outcome", "error")}


def scale_invariant_duplicates(rows, rtol=1e-8):
    """Groups of records with equal masses whose scale-invariant period T|E|^(3/2) and
    scale-invariant angular momentum |L||E|^(1/2) both coincide to rtol: candidates for
    "the same orbit listed twice" (other starting phase and scale, or mirror image)."""
    by_mass = {}
    for r in rows:
        if r.get("energy") is None:
            continue
        e = abs(r["energy"])
        key = tuple(r["masses"])
        by_mass.setdefault(key, []).append(
            (r["period"] * e ** 1.5, float(np.linalg.norm(r["angular_momentum"])) * e ** 0.5,
             r["id"]))
    groups = []
    for key, lst in by_mass.items():
        lst.sort()
        cur = [lst[0]]
        for item in lst[1:]:
            a = cur[-1]
            if (abs(item[0] - a[0]) <= rtol * abs(a[0])
                    and abs(item[1] - a[1]) <= rtol * max(abs(a[1]), 1e-12)):
                cur.append(item)
            else:
                if len(cur) > 1:
                    groups.append(cur)
                cur = [item]
        if len(cur) > 1:
            groups.append(cur)
    return [{"ids": [g[2] for g in grp], "T_absE_1p5": grp[0][0], "absL_absE_0p5": grp[0][1]}
            for grp in groups]


def run_all(nproc):
    import heyoka

    result = {
        "source": loader.SOURCE,
        "created_utc": _now(),
        "integrator": f"heyoka {heyoka.__version__} taylor_adaptive, tol={TOL:g}, double precision",
        "recheck": f"records above the threshold re-integrated with {MP_PREC}-bit reals, "
                   f"tol=1e{MP_TOL_EXP}",
        "threshold": THRESHOLD,
        "note": "every record of every subset integrated for one period; closure only",
        "subsets": {},
    }
    with _pool(nproc) as pool:
        for s in SUBSETS:
            t0 = time.time()
            recs = loader.load(s)
            rows = pool.map(_sweep_one, recs, chunksize=100)
            ce = [r.get("closure_error") for r in rows]
            ok = [r for r in rows if r.get("closure_error") is not None]
            worst = sorted(ok, key=lambda r: -r["closure_error"])[:25]
            above = [r for r in ok if r["closure_error"] > THRESHOLD]
            failed = [r for r in rows if r.get("closure_error") is None]
            # multiprecision re-check of everything that did not close in double precision
            by_id = {r["id"]: r for r in recs}
            todo = above + failed
            jobs = [{"id": r["id"], "dim": by_id[r["id"]]["dim"],
                     "ic_strings": by_id[r["id"]]["ic_strings"], "variational": False}
                    for r in todo]
            jobs.sort(key=lambda j: -float(j["ic_strings"]["T"]))
            mp_rows = pool.map(mp_check, jobs, chunksize=1) if jobs else []
            mp_by = {m["id"]: m for m in mp_rows}
            for r in todo:
                m = mp_by[r["id"]]
                r["closure_error_multiprecision"] = m.get("closure_error")
                if "error" in m:
                    r["multiprecision_error"] = m["error"]
            mp_ce = [m.get("closure_error") for m in mp_rows]
            by_flag = {}
            for flag in (True, False):
                vals = [r["closure_error"] for r in ok if r.get("flag_linearly_stable") is flag]
                if vals:
                    by_flag["stable" if flag else "unstable"] = distribution(vals)
            Ls = [float(np.linalg.norm(r["angular_momentum"])) for r in ok]
            sub = {
                "n_records": len(rows),
                "closure_error_double": distribution(ce),
                "closure_error_double_by_flag": by_flag,
                "energy_drift_max_abs": float(max(abs(r["energy_drift"]) for r in ok)),
                "energy_range": [float(min(r["energy"] for r in ok)),
                                 float(max(r["energy"] for r in ok))],
                "angular_momentum_abs_range": [min(Ls), max(Ls)],
                "n_positive_energy": int(sum(1 for r in ok if r["energy"] >= 0)),
                "n_rechecked_multiprecision": len(jobs),
                "recheck_closure_error_multiprecision": distribution(mp_ce) if jobs else {},
                "n_not_closing_after_recheck": int(sum(
                    1 for m in mp_rows
                    if m.get("closure_error") is None or m["closure_error"] > THRESHOLD)),
                "worst_25_double": worst,
                "above_threshold_double": above,
                "failed_double": failed,
            }
            if s == "spatial10059":   # not reached while that subset is outside SUBSETS
                sub["scale_invariant_duplicate_groups"] = scale_invariant_duplicates(ok)
                sub["n_records_in_duplicate_groups"] = int(
                    sum(len(g["ids"]) for g in sub["scale_invariant_duplicate_groups"]))
            sub["seconds"] = time.time() - t0
            result["subsets"][s] = sub
            d = sub["closure_error_double"]
            print(f"{s:15s} n={len(rows):6d}  median {d['median']:.2e}  p99 {d['p99']:.2e}  "
                  f"max {d['max']:.2e}  above {THRESHOLD:g}: {d['n_above_threshold']}  "
                  f"failed: {len(failed)}  not closing after mp re-check: "
                  f"{sub['n_not_closing_after_recheck']}  ({time.time() - t0:.0f} s)", flush=True)
    with open(os.path.join(HERE, "validation_full.json"), "w") as fh:
        json.dump(result, fh, indent=1)
    return result


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true", help="also integrate every record")
    ap.add_argument("--only-all", action="store_true", help="skip the sample, do the full sweep")
    ap.add_argument("--no-mp", action="store_true", help="skip the multiprecision pass B")
    ap.add_argument("--resummarise", action="store_true",
                    help="recompute the flag summaries of validation.json without integrating")
    ap.add_argument("--nproc", type=int, default=max(1, (os.cpu_count() or 2) - 2))
    args = ap.parse_args()
    if args.resummarise:
        resummarise()
        sys.exit(0)
    if not args.only_all:
        run_sample(args.nproc, do_mp=not args.no_mp)
    if args.all or args.only_all:
        run_all(args.nproc)
