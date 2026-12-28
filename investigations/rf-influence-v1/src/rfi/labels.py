"""Outcome O1 (labeller A): signed linear-stability margin and verdict, with precision escalation.

Definitions
-----------
The non-trivial Floquet multipliers of a periodic orbit come in reciprocal pairs
(lambda, 1/lambda); the stability index of a pair is rho = lambda + 1/lambda. The indices are the
roots of a real polynomial whose coefficients follow from traces of powers of the monodromy
matrix after the symmetry-forced multipliers have been subtracted (for an orbit periodic only up
to a rotation by theta these are 1 and exp(+-i theta), see rfi.stability.trivial_power_sum).

Signed margin (the orbit is spectrally/linearly stable exactly when margin > 0):

  two pairs, rho_1, rho_2 = roots of rho^2 - a rho + (b - 2), disc = a^2 - 4 (b - 2):
      disc >= 0 : margin = min(2 - |rho_1|, 2 - |rho_2|, sqrt(disc))        (sqrt(disc) = |rho_1 - rho_2|)
      disc <  0 : margin = min(2 - |rho|, -sqrt(-disc))                      (complex quadruplet;
                  |rho| = sqrt(b - 2) is the modulus of the complex index, sqrt(-disc) = 2 |Im rho|)
  one pair   : margin = 2 - |rho|.
  three pairs, cubic rho^3 - e1 rho^2 + (e2 - 3) rho - (e3 - 2 e1) with discriminant D:
      D >= 0 : margin = min over j of (2 - |rho_j|) and over j < k of |rho_j - rho_k|
      D <  0 : margin = min(2 - |rho_real|, 2 - |rho_c|, -2 |Im rho_c|).
  In words: the smallest of the slacks 2 - |rho_j| (modulus, for a complex index) and of the
  signed discriminant slack. The original version of this module used -sqrt(-disc) alone for
  disc < 0. That is discontinuous: two real indices far outside [-2, 2] that nearly coincide
  (the equal-mass Lagrange orbits have an exactly double hyperbolic pair) got a margin near
  zero on one side of disc = 0 and 2 - |rho| on the other. The sign is the same in both versions.

The gap term makes the margin shrink to zero at every collision of two pairs on the unit circle
(a Krein collision), whether or not that collision can lead to instability; it is a conservative
distance to the nearest place where stability can be lost. Note that for a pair close to +1 with
stability angle omega (turns) the margin is 2 - rho = 4 sin^2(pi omega), about (2 pi omega)^2.

Verdict codes: "stable" (margin > 0; means linearly/spectrally stable, nothing more), "unstable"
(margin < 0), "undecided", "error", "sealed".

Precision ladder
----------------
Rung 0: double precision, full 6*dim-dimensional variational system, at two integrator
tolerances (default 1e-15 and 1e-18), three runs:
    "lo"     tolerance 1e-15 from the record's state,
    "lo_p2"  tolerance 1e-15 from the state moved by one unit in the last place per component,
    "hi_p1"  tolerance 1e-18 from the state moved by one unit in the last place, other signs
(fixed pseudo-random signs, centre of mass and momentum restored). Runs from the same rounded
state share the error made by rounding the catalogue state to double precision, and on orbits
with close approaches that shared error is far larger than the difference between two
tolerances (experiments/010_label_audit: 11 wrong "decided" verdicts among the 971 published
linearly stable Sofia orbits with two runs from the same state, none with this scheme). Two
differently moved states are used because one difference of two runs is a single sample of the
error (with one moved state the true error exceeded ten times the estimate for 0.5 % of those
orbits, with two for none). Rungs 1..: multiprecision (heyoka real / MPFR) at
LADDER[rung] bits, from the catalogue's full-precision decimal strings (highprec_inputs), in the
centre-of-mass-reduced system (two bodies kept, the heaviest one eliminated), which has the same
non-trivial multipliers and 6 or 4 fewer trivial ones. The two formulations are independent pieces
of code and are compared in tests/test_labels.py.

Decision rule (decide)
----------------------
A verdict is "decided" from successive runs: the three runs of rung 0 (b = "hi_p1", a = each of
the other two), or the last finite run so far (a) and the run of the next rung (b), when

  1. all runs are finite and the later one closes: closure_b <= CLOSURE_OK;
  2. the margins have the same sign and |margin_b| > DECIDE_FACTOR * err, where

         err = |margin_a - margin_b| * max(1, closure_b / (jac_max_b * eps_a))

     (at rung 0 the largest of the three pairwise differences is used).

     eps_a is the size of the state change that separates the two runs: 2^-52 (the one-unit
     move) for rung 0, 2^-(bits of the lower rung) otherwise; jac_max is the largest entry of
     the monodromy matrix in absolute value. The difference is the measured response of the
     margin to a state change of size eps_a. The factor scales it to the state error implied by
     the closure error (about closure / jac_max) when that is larger than eps_a, which is the
     case when the catalogue state itself is not converged: two precisions then agree with each
     other on the multipliers of a trajectory that is not the periodic orbit. Calibrated in
     experiments/010_label_audit (truncated starting states).

A strongly unstable orbit is decided "unstable" (decided_by = "large_multiplier") when rule 2
fails but both margins are negative, in both runs the largest multiplier modulus exceeds
BIG_MULT, the logarithms of the two values differ by less than ln(BIG_CONSISTENCY) after the same
scaling, and the later run closes to CLOSURE_LOOSE. (Without the closure condition the shortcut
is unsafe: for 41 of the 971 published linearly stable Sofia orbits two double-precision runs
show a "multiplier" above 100 and agree on it within a factor 2. The original version of this
module called an orbit unstable when the spectral radius exceeded 10 in two runs; that rule
contradicts the published verdict for 270 of the 971.)
Everything else is "undecided" and carries the margin of its highest finite run and the error
err above (inf if there is only one finite run).

Lock-box guard: label_record refuses records of lock-box subsets (PROTOCOL.md section 4) unless
the environment variable RFI_UNSEAL_LOCKBOX is set by an authorised opening.
"""
from __future__ import annotations

import functools
import math
import os
import time

import heyoka as hy
import mpmath as mp
import numpy as np

from . import dynamics as dyn
from . import stability as stab

DECIDE_FACTOR = 10.0
#: bits per rung; 0 = double precision (two tolerances)
LADDER = (0, 80, 113, 160, 224, 320, 448)
#: default highest rung used by label_record (index into LADDER)
MAX_RUNG_DEFAULT = 4
#: absolute closure bound for a decision (max abs state difference after one period)
CLOSURE_OK = 1e-6
#: scale the pair difference by closure / (jac_max * eps) when that exceeds 1 (rule 2)
CLOSURE_SCALING = True
#: strong-instability shortcut
BIG_MULT = 100.0
BIG_CONSISTENCY = 2.0
CLOSURE_LOOSE = 1e-9
#: step budgets (a diverged double-precision trajectory can run into a near-collision)
MAX_STEPS_DOUBLE = 2_000_000
MAX_STEPS_MP = 300_000

LOCKBOX_TOKENS = ("nonhier135445", "spatial10059", "pianotrio", "unequal1349", "free24582",
                  "free_selfdual236")

NB = 3


# ------------------------------------------------------------------------------------------------
# margin from indices or reduced coefficients
# ------------------------------------------------------------------------------------------------
def margin_two_pairs(a, b):
    """Margin from the reduced characteristic coefficients of two pairs (double precision).
    rho_1 + rho_2 = a, rho_1 rho_2 = b - 2. See the module docstring for the definition."""
    disc = a * a - 4.0 * (b - 2.0)
    if disc < 0:
        return min(-math.sqrt(-disc), 2.0 - math.sqrt(b - 2.0))
    s = math.sqrt(disc)
    r1, r2 = (a + s) / 2.0, (a - s) / 2.0
    return min(2.0 - abs(r1), 2.0 - abs(r2), s)


def cubic_discriminant(e1, e2, e3):
    """Discriminant of rho^3 - e1 rho^2 + (e2 - 3) rho - (e3 - 2 e1) (three pairs)."""
    b, c, d = -e1, e2 - 3, -(e3 - 2 * e1)
    return 18 * b * c * d - 4 * b ** 3 * d + b * b * c * c - 4 * c ** 3 - 27 * d * d


def margin_from_rho(rho, imag_tol: float = 1e-13) -> float:
    """Margin from a list of stability indices (any number of pairs), double precision.
    An index counts as complex when |Im| > imag_tol * max(1, max |rho|)."""
    rho = np.atleast_1d(np.asarray(rho, dtype=complex))
    scale = max(1.0, float(np.max(np.abs(rho))))
    is_c = np.abs(rho.imag) > imag_tol * scale
    parts = [-2.0 * float(abs(r.imag)) for r in rho[is_c]] + [2.0 - float(abs(r)) for r in rho[is_c]]
    real = np.sort(rho[~is_c].real)
    parts += [2.0 - abs(float(x)) for x in real]
    if len(real) > 1:
        parts.append(float(np.min(np.diff(real))))
    return float(min(parts))


def _mp_margin(coeffs):
    """(margin, rho list) in the current mpmath precision from reduced coefficients
    (e1,), (a, b) or (e1, e2, e3). rho entries are mpf or mpc."""
    n = len(coeffs)
    if n == 1:
        rho = [coeffs[0]]
        return 2 - abs(rho[0]), rho
    if n == 2:
        a, b = coeffs
        disc = a * a - 4 * (b - 2)
        if disc < 0:
            s = mp.sqrt(-disc)
            return min(-s, 2 - mp.sqrt(b - 2)), [mp.mpc(a / 2, s / 2), mp.mpc(a / 2, -s / 2)]
        s = mp.sqrt(disc)
        r1, r2 = (a + s) / 2, (a - s) / 2
        return min(2 - abs(r1), 2 - abs(r2), s), [r1, r2]
    if n == 3:
        e1, e2, e3 = coeffs
        D = cubic_discriminant(e1, e2, e3)
        roots = mp.polyroots([-(e3 - 2 * e1), e2 - 3, -e1, mp.mpf(1)], maxsteps=500,
                             extraprec=2 * mp.mp.prec, asc=True)
        if D < 0:
            roots = sorted(roots, key=lambda z: abs(mp.im(z)))
            rr, rc = mp.re(roots[0]), roots[1]
            return min(-2 * abs(mp.im(rc)), 2 - abs(rc), 2 - abs(rr)), [rr, rc, mp.conj(rc)]
        r = sorted(mp.re(z) for z in roots)
        parts = [2 - abs(x) for x in r] + [r[1] - r[0], r[2] - r[1]]
        return min(parts), r
    raise ValueError("1, 2 or 3 pairs")


def _coeffs(p):
    """Elementary symmetric functions e_1..e_n of the non-trivial multipliers from their power
    sums p_1..p_n (n = number of pairs; the polynomial is reciprocal, so these are enough)."""
    if len(p) == 1:
        return (p[0],)
    e1 = p[0]
    e2 = (e1 * p[0] - p[1]) / 2
    if len(p) == 2:
        return (e1, e2)
    e3 = (e2 * p[0] - e1 * p[1] + p[2]) / 3
    return (e1, e2, e3)


def _rho_from_coeffs(c):
    if len(c) == 1:
        return np.array([c[0]], dtype=complex)
    if len(c) == 2:
        return np.roots([1.0, -c[0], c[1] - 2.0]).astype(complex)
    return np.roots([1.0, -c[0], c[1] - 3.0, -(c[2] - 2.0 * c[0])]).astype(complex)


def _pair_power_sum(rho, k):
    """lambda^k + lambda^-k for a pair with index rho (Chebyshev recurrence)."""
    s0, s1 = 2, rho
    if k == 0:
        return s0
    for _ in range(k - 1):
        s0, s1 = s1, rho * s1 - s0
    return s1


def _lam_max(rho_list):
    """Largest multiplier modulus implied by the indices (mpmath numbers)."""
    best = mp.mpf(1)
    for r in rho_list:
        root = mp.sqrt(mp.mpc(r) ** 2 - 4)
        best = max(best, abs((r + root) / 2), abs((r - root) / 2))
    return best


def _summarise(p, extra_p, npairs, prec_bits):
    """Shared algebra: power sums (mpf) -> coefficients, indices, margin and diagnostics.
    extra_p is the measured power sum number npairs + 1 (reciprocity check) or None."""
    c = _coeffs(p)
    mg, rho = _mp_margin(c)
    out = {"coeffs": [float(x) for x in c],
           "rho": [[float(mp.re(r)), float(mp.im(r))] for r in rho],
           "margin": float(mg)}
    digits = max(17, int(prec_bits * 0.30103) + 3)
    out["coeffs_str"] = [mp.nstr(x, digits) for x in c]
    out["margin_str"] = mp.nstr(mg, digits)
    real = [r for r in rho if mp.im(r) == 0]
    out["gaps"] = [float(2 - abs(mp.re(r))) for r in real]
    out["angles_turns"] = [float(mp.acos(mp.re(r) / 2) / (2 * mp.pi)) for r in real if abs(mp.re(r)) <= 2]
    lam = _lam_max(rho)
    out["lam_max"] = float(lam) if lam < mp.mpf("1e300") else float("inf")
    out["rho_max"] = float(min(max(abs(r) for r in rho), mp.mpf("1e300")))
    if extra_p is not None:
        pred = sum(_pair_power_sum(r, npairs + 1) for r in rho)
        out["recip_defect"] = float(abs(extra_p - mp.re(pred)) / max(1, abs(mp.re(pred))))
    return out


def _fail(prec, tol, why, seconds=0.0, cpu=0.0, **extra):
    d = {"prec": prec, "tol": tol, "ok": False, "why": str(why)[:200], "closure": float("inf"),
         "margin": float("nan"), "seconds": seconds, "cpu_seconds": cpu}
    d.update(extra)
    return d


# ------------------------------------------------------------------------------------------------
# rung 0: double precision, full variational system
# ------------------------------------------------------------------------------------------------
def ulp_perturbed(state0, masses, dim, seed: int = 0):
    """The state moved by one unit in the last place per component (signs from a fixed
    generator selected by seed), then shifted back so that the centre of mass and the total
    momentum are what they were. Used for two of the three runs of rung 0."""
    s = np.asarray(state0, dtype=float)
    rng = np.random.default_rng(1_000_003 + int(seed))
    sign = rng.choice([-1.0, 1.0], size=s.shape)
    p = s + sign * np.spacing(np.maximum(np.abs(s), 1e-3))
    m = np.asarray(masses, dtype=float)
    k = NB * dim
    for blk in (slice(0, k), slice(k, 2 * k)):
        d = (p[blk] - s[blk]).reshape(NB, dim)
        p[blk] = (p[blk].reshape(NB, dim) - (m @ d) / m.sum()).ravel()
    return p


def _zero_L(state0, masses, dim):
    L = dyn.angular_momentum(state0, masses, dim)
    return bool(np.linalg.norm(L) < 1e-9 * np.sum(np.abs(masses)) * (1 + np.max(np.abs(state0))))


def _monodromy_double(state0, masses, period, dim, theta, tol, max_steps):
    n = 2 * NB * dim
    ta = dyn.integrator(dim, 1, 0, tol)
    ta.time = 0.0
    ta.pars[:] = masses
    ta.state[:n] = state0
    ta.state[n:] = np.eye(n).ravel()
    res = ta.propagate_until(float(period), max_steps=max_steps)
    if res[0] != hy.taylor_outcome.time_limit:
        raise ArithmeticError(f"integration stopped: {res[0]}")
    sT, jac = ta.state[:n].copy(), ta.state[n:].reshape(n, n).copy()
    if theta:
        rot = dyn.rotation_matrix(-theta, dim)
        sT, jac = rot @ sT, rot @ jac
    return jac, sT, int(res[3])


def analyse_double(state0, masses, period, dim, relative_rotation=0.0, zero_L=None, tol=1e-18,
                   max_steps=MAX_STEPS_DOUBLE):
    """One double-precision analysis in the full system. Returns a dict; 'ok' is False (and
    'margin' NaN) when the trajectory could not be followed to a finite result."""
    t0, c0 = time.time(), time.process_time()
    state0 = np.asarray(state0, dtype=float)
    masses = [float(m) for m in masses]
    theta = float(relative_rotation or 0.0)
    if zero_L is None:
        zero_L = _zero_L(state0, masses, dim)
    nt = stab.n_trivial(dim, zero_L)
    try:
        with np.errstate(all="ignore"):
            M, sT, nsteps = _monodromy_double(state0, masses, float(period), dim, theta, tol, max_steps)
            if not (np.all(np.isfinite(M)) and np.all(np.isfinite(sT))):
                raise ArithmeticError("non-finite state or Jacobian")
            n = M.shape[0]
            npairs = (n - nt) // 2
            clo = float(np.max(np.abs(sT - state0)))
            p, Mk = [], np.eye(n)
            for k in range(1, npairs + 2):
                Mk = Mk @ M
                p.append(float(np.trace(Mk) - stab.trivial_power_sum(dim, zero_L, theta, k)))
            if not np.all(np.isfinite(p[:npairs])):
                raise ArithmeticError("non-finite traces")
            with mp.workprec(120):
                out = _summarise([mp.mpf(x) for x in p[:npairs]],
                                 mp.mpf(p[npairs]) if math.isfinite(p[npairs]) else None, npairs, 53)
            c = out["coeffs"]
            if npairs == 2:
                out["margin"] = margin_two_pairs(*c)
            e0 = dyn.energy(state0, masses, dim)
            out.update({"prec": 0, "tol": tol, "ok": True, "closure": clo, "nsteps": nsteps,
                        "spectral_radius": stab.spectral_radius(M), "jac_max": float(np.max(np.abs(M))),
                        "n_trivial": nt, "zero_L": zero_L,
                        "symplectic_defect": stab.symplectic_defect(M, masses, dim),
                        "energy_drift": float(abs(dyn.energy(sT, masses, dim) - e0) / max(abs(e0), 1e-300)),
                        "seconds": time.time() - t0, "cpu_seconds": time.process_time() - c0})
            return out
    except (ArithmeticError, FloatingPointError, np.linalg.LinAlgError, ValueError, ZeroDivisionError) as exc:
        return _fail(0, tol, exc, time.time() - t0, time.process_time() - c0, n_trivial=nt, zero_L=zero_L,
                     spectral_radius=float("nan"))


# ------------------------------------------------------------------------------------------------
# rungs 1..: centre-of-mass-reduced system, multiprecision
# ------------------------------------------------------------------------------------------------
def reduced_system(dim: int):
    """Two bodies kept (state q_a, q_b, v_a, v_b in the centre-of-mass frame), the third at
    -(m_a q_a + m_b q_b) / m_c. Parameters: par[0] = m_a, par[1] = m_b, par[2] = m_c."""
    nk = 2 * dim
    q = hy.make_vars(*[f"q{i}" for i in range(nk)])
    v = hy.make_vars(*[f"v{i}" for i in range(nk)])
    ma, mb, mc = hy.par[0], hy.par[1], hy.par[2]
    pa = [q[c] for c in range(dim)]
    pb = [q[dim + c] for c in range(dim)]
    pc = [-(ma * pa[c] + mb * pb[c]) / mc for c in range(dim)]

    def pair(x, y):
        d = [y[c] - x[c] for c in range(dim)]
        r2 = d[0] * d[0]
        for c in range(1, dim):
            r2 = r2 + d[c] * d[c]
        return d, r2 ** -1.5

    dab, wab = pair(pa, pb)
    dac, wac = pair(pa, pc)
    dbc, wbc = pair(pb, pc)
    sys = [(q[i], v[i]) for i in range(nk)]
    sys += [(v[c], mb * dab[c] * wab + mc * dac[c] * wac) for c in range(dim)]
    sys += [(v[dim + c], -ma * dab[c] * wab + mc * dbc[c] * wbc) for c in range(dim)]
    return sys


@functools.lru_cache(maxsize=None)
def reduced_integrator(dim: int, prec: int = 0, tol_bits: int = 0):
    """Cached variational integrator of the reduced system. prec = 0: double (tolerance
    2^-tol_bits, default 1e-18); else heyoka real with prec bits (tolerance 2^-(tol_bits or prec))."""
    sys = hy.var_ode_sys(reduced_system(dim), hy.var_args.vars, order=1)
    n = 4 * dim
    if prec:
        z, one = hy.real(0, prec), hy.real(1, prec)
        return hy.taylor_adaptive(sys, [z] * (n + n * n), pars=[one] * NB, fp_type=hy.real, prec=prec,
                                  tol=hy.real(2, prec) ** (-(tol_bits or prec)), compact_mode=True)
    return hy.taylor_adaptive(sys, [0.0] * (n + n * n), pars=[1.0] * NB,
                              tol=2.0 ** (-tol_bits) if tol_bits else 1e-18, compact_mode=True)


def reduced_trivial_power_sum(dim: int, zero_L: bool, theta, k: int):
    """Sum of lambda^k over the symmetry-forced multipliers that remain after the centre of mass
    is removed. Plane: 4 at 1 (rotation, angular momentum, time, energy). Space: 4 at 1 plus the
    tilts at exp(+-i theta): 2 if the angular momentum is not zero, 4 if it is zero."""
    if dim == 2:
        return mp.mpf(4)
    return 4 + (4 if zero_L else 2) * mp.cos(k * theta)


def reduced_n_trivial(dim: int, zero_L: bool) -> int:
    return 4 if dim == 2 else (8 if zero_L else 6)


def _mpf(x):
    if isinstance(x, mp.mpf):
        return x
    if isinstance(x, (float, np.floating)):
        return mp.mpf(float(x))            # exact binary value of the double
    if isinstance(x, (int, np.integer)):
        return mp.mpf(int(x))
    return mp.mpf(str(x))


def analyse_reduced(masses, q0, v0, period, dim, prec, relative_rotation=0, zero_L=False,
                    tol_bits=0, max_steps=MAX_STEPS_MP):
    """Analysis in the centre-of-mass-reduced system at prec bits (0 = double arithmetic).

    masses: 3 numbers; q0, v0: 3 x dim (mpmath numbers, strings or floats; any frame: the centre
    of mass position and velocity are subtracted here at working precision); period and
    relative_rotation likewise. Returns the same fields as analyse_double."""
    t0, c0 = time.time(), time.process_time()
    hp = prec if prec else 53
    wp = hp + 64
    tol_label = f"2^-{tol_bits or prec}" if prec else (2.0 ** (-tol_bits) if tol_bits else 1e-18)
    nt = reduced_n_trivial(dim, zero_L)
    try:
        with mp.workprec(wp):
            m = [_mpf(x) for x in masses]
            q = [[_mpf(x) for x in row] for row in q0]
            v = [[_mpf(x) for x in row] for row in v0]
            T, th = _mpf(period), _mpf(relative_rotation or 0)
            mt = m[0] + m[1] + m[2]
            for arr in (q, v):
                for c in range(dim):
                    com = (m[0] * arr[0][c] + m[1] * arr[1][c] + m[2] * arr[2][c]) / mt
                    for i in range(NB):
                        arr[i][c] -= com
            elim = max(range(NB), key=lambda i: m[i])
            ka, kb = [i for i in range(NB) if i != elim]
            s0 = q[ka] + q[kb] + v[ka] + v[kb]
            n = 4 * dim
            digits = int(hp * 0.30103) + 12

            if prec:
                R = lambda x: hy.real(mp.nstr(x, digits, strip_zeros=False), prec)  # noqa: E731
                ta = reduced_integrator(dim, prec, tol_bits)
                ta.time = hy.real(0, prec)
                ta.pars[:] = [R(m[ka]), R(m[kb]), R(m[elim])]
                ta.state[:] = [R(x) for x in s0] + [hy.real(1 if i // n == i % n else 0, prec)
                                                    for i in range(n * n)]
                res = ta.propagate_until(R(T), max_steps=max_steps)
                raw = [mp.mpf(str(x)) for x in ta.state]
            else:
                ta = reduced_integrator(dim, 0, tol_bits)
                ta.time = 0.0
                ta.pars[:] = [float(m[ka]), float(m[kb]), float(m[elim])]
                ta.state[:n] = [float(x) for x in s0]
                ta.state[n:] = np.eye(n).ravel()
                res = ta.propagate_until(float(T), max_steps=max_steps)
                if not np.all(np.isfinite(ta.state)):
                    raise ArithmeticError("non-finite state or Jacobian")
                raw = [mp.mpf(float(x)) for x in ta.state]
            if res[0] != hy.taylor_outcome.time_limit:
                raise ArithmeticError(f"integration stopped: {res[0]}")
            if not all(mp.isfinite(x) for x in raw):
                raise ArithmeticError("non-finite state or Jacobian")
            sT = raw[:n]
            M = mp.matrix(n, n)
            for i in range(n):
                for j in range(n):
                    M[i, j] = raw[n + i * n + j]
            if th != 0:
                # monodromy of a relative periodic orbit: R(-theta) dPhi_T
                c, s = mp.cos(th), mp.sin(th)
                Rm = mp.eye(n)
                for blk in range(4):
                    i = blk * dim
                    Rm[i, i], Rm[i, i + 1], Rm[i + 1, i], Rm[i + 1, i + 1] = c, s, -s, c
                M = Rm * M
                sT = list(Rm * mp.matrix(sT))
            clo = max(abs(sT[i] - s0[i]) for i in range(n))
            npairs = (n - nt) // 2
            p, Mk = [], mp.eye(n)
            for k in range(1, npairs + 2):
                Mk = Mk * M
                p.append(sum(Mk[i, i] for i in range(n)) - reduced_trivial_power_sum(dim, zero_L, th, k))
            out = _summarise(p[:npairs], p[npairs], npairs, hp)
            # symplectic form on the reduced space: sum_i m_i dq_i ^ dv_i with body c eliminated
            G = [[m[ka] + m[ka] * m[ka] / m[elim], m[ka] * m[kb] / m[elim]],
                 [m[ka] * m[kb] / m[elim], m[kb] + m[kb] * m[kb] / m[elim]]]
            W = mp.zeros(n, n)
            for a in range(2):
                for b in range(2):
                    for cc in range(dim):
                        W[a * dim + cc, 2 * dim + b * dim + cc] = G[a][b]
                        W[2 * dim + a * dim + cc, b * dim + cc] = -G[a][b]
            D = M.T * W * M - W
            wmax = max(abs(W[i, j]) for i in range(n) for j in range(n))
            out.update({"prec": prec, "tol": tol_label, "ok": True, "closure": float(clo),
                        "nsteps": int(res[3]),
                        "jac_max": float(max(abs(M[i, j]) for i in range(n) for j in range(n))),
                        "n_trivial": nt, "zero_L": bool(zero_L), "formulation": "reduced",
                        "symplectic_defect": float(max(abs(D[i, j]) for i in range(n) for j in range(n)) / wmax),
                        "seconds": time.time() - t0, "cpu_seconds": time.process_time() - c0})
            out["spectral_radius"] = out["lam_max"]
            return out
    except (ArithmeticError, FloatingPointError, ValueError, ZeroDivisionError, RuntimeError) as exc:
        return _fail(prec, tol_label, exc, time.time() - t0, time.process_time() - c0, n_trivial=nt, zero_L=bool(zero_L),
                     formulation="reduced")


def analyse_mp(state_strs, mass_strs, period_str, dim, prec, relative_rotation_str="0", zero_L=False,
               tol_bits=0, max_steps=MAX_STEPS_MP):
    """Multiprecision analysis from a flat state (positions body by body, then velocities) given
    as decimal strings or numbers. Kept for callers of the original version of this module."""
    k = NB * dim
    q = [list(state_strs[i * dim:(i + 1) * dim]) for i in range(NB)]
    v = [list(state_strs[k + i * dim:k + (i + 1) * dim]) for i in range(NB)]
    return analyse_reduced(mass_strs, q, v, period_str, dim, prec, relative_rotation_str, zero_L,
                           tol_bits, max_steps)


# ------------------------------------------------------------------------------------------------
# full-precision starting states from catalogue records
# ------------------------------------------------------------------------------------------------
def highprec_inputs(rec):
    """(masses, q0, v0, period, theta, origin) as mpmath numbers at the CURRENT mpmath precision,
    rebuilt from rec['ic_strings'] where the layout is known, else from the record's floats.

    Layouts (see data/<source>/PROVENANCE.md and loader.py):
      hristov        parametrisation = euler_half_twist (vx, vy, T) or free_fall (x, y, T,
                     free_vertex_body_index); masses 1
      liliao_large   convention planar_collinear_x1_v1_v2 or spatial_isosceles_z0_vx_vy_vz
      liliao_planar  isosceles (m3, v1, v2, T) or free-fall (m1..m3, x, y, T)
      benchmarks     figure-eight (x1, y1, v3x, v3y, T), hierarchical Jacobi syzygy start
      generic        q0, v0, period (and optionally masses, relative_rotation) as strings
    The centre of mass is NOT removed here (analyse_reduced does that). origin says which branch
    was used; 'floats' means the state has only double precision."""
    s = rec.get("ic_strings") or {}
    f = mp.mpf
    zero, one = f(0), f(1)
    dim = rec["dim"]
    conv = str(s.get("convention", ""))

    def from_floats(why):
        return ([_mpf(x) for x in rec["masses"]], [[_mpf(x) for x in row] for row in rec["q0"]],
                [[_mpf(x) for x in row] for row in rec["v0"]], _mpf(rec["period"]),
                _mpf(rec.get("relative_rotation", 0.0) or 0.0), why)

    if not s:
        return from_floats("floats")
    par = s.get("parametrisation")
    if par == "euler_half_twist":
        vx, vy = f(s["vx"]), f(s["vy"])
        return ([one, one, one], [[-one, zero], [one, zero], [zero, zero]],
                [[vx, vy], [vx, vy], [-2 * vx, -2 * vy]], f(s["T"]), zero, "hristov:euler_half_twist")
    if par == "free_fall":
        x, y = f(s["x"]), f(s["y"])
        fixed = [[-one / 2, zero], [one / 2, zero]]
        q = [[x, y]] + fixed if str(s.get("free_vertex_body_index")) == "0" else fixed + [[x, y]]
        return ([one, one, one], q, [[zero, zero] for _ in range(3)], f(s["T"]), zero, "hristov:free_fall")
    if conv == "planar_collinear_x1_v1_v2":
        m = [f(s["m1"]), f(s["m2"]), f(s["m3"])]
        x1, v1, v2 = f(s["x1"]), f(s["v1"]), f(s["v2"])
        return (m, [[x1, zero], [one, zero], [zero, zero]],
                [[zero, v1], [zero, v2], [zero, -(m[0] * v1 + m[1] * v2) / m[2]]],
                f(s["T"]), f(s["theta"]) if "theta" in s else zero, "liliao_large:planar_collinear")
    if conv == "spatial_isosceles_z0_vx_vy_vz":
        m = [f(s["m1"]), f(s["m2"]), f(s["m3"])]
        z0, vx, vy, vz = f(s["z0"]), f(s["vx"]), f(s["vy"]), f(s["vz"])
        return (m, [[-one, zero, zero], [one, zero, zero], [zero, zero, z0]],
                [[vx, vy, vz], [vx, vy, -vz], [-(m[0] + m[1]) * vx / m[2], -(m[0] + m[1]) * vy / m[2], zero]],
                f(s["T"]), f(s["theta"]) if "theta" in s else zero, "liliao_large:spatial_isosceles")
    if conv.startswith("r1=(-1,0), r2=(1,0), r3=(0,0); v_body1=v_body2=(v1,v2)"):
        m = [f(s["m1"]), f(s["m2"]), f(s["m3"])]
        v1, v2 = f(s["v1"]), f(s["v2"])
        return (m, [[-one, zero], [one, zero], [zero, zero]],
                [[v1, v2], [v1, v2], [-2 * v1 / m[2], -2 * v2 / m[2]]], f(s["T"]), zero,
                "liliao_planar:isosceles")
    if conv.startswith("source frame: r1=(-0.5,0), r2=(0.5,0), r3=(x,y)"):
        m = [f(s["m1"]), f(s["m2"]), f(s["m3"])]
        return (m, [[-one / 2, zero], [one / 2, zero], [f(s["x"]), f(s["y"])]],
                [[zero, zero] for _ in range(3)], f(s["T"]), zero, "liliao_planar:free_fall")
    if conv.startswith("q1 = (x1, y1), q2 = -q1, q3 = (0, 0)"):
        x1, y1, ax, ay = f(s["x1"]), f(s["y1"]), f(s["v3x"]), f(s["v3y"])
        return ([one, one, one], [[x1, y1], [-x1, -y1], [zero, zero]],
                [[-ax / 2, -ay / 2], [-ax / 2, -ay / 2], [ax, ay]], f(s["T"]), zero, "benchmarks:figure8")
    if conv.startswith("Jacobi syzygy start"):
        m = [f(s["m1"]), f(s["m2"]), f(s["m3"])]
        m12 = m[0] + m[1]
        mt = m12 + m[2]
        r, rd, Rr, Rd = [f(s["a_in"]), zero], [zero, f(s["u"])], [f(s["a_out"]), zero], [zero, f(s["w"])]

        def build(rv, Rv):
            c12 = [-(m[2] / mt) * Rv[c] for c in range(2)]
            return [[c12[c] - (m[1] / m12) * rv[c] for c in range(2)],
                    [c12[c] + (m[0] / m12) * rv[c] for c in range(2)],
                    [(m12 / mt) * Rv[c] for c in range(2)]]
        return (m, build(r, Rr), build(rd, Rd), f(s["T"]), f(s["theta"]), "benchmarks:hierarchical")
    if all(k in s for k in ("q0", "v0", "period")):
        m = [f(str(x)) for x in s.get("masses", rec["masses"])]
        th = s.get("relative_rotation", None)
        return (m, [[f(str(x)) for x in row] for row in s["q0"]], [[f(str(x)) for x in row] for row in s["v0"]],
                f(str(s["period"])), f(str(th)) if th is not None else _mpf(rec.get("relative_rotation", 0.0) or 0.0),
                "generic:q0_v0_period")
    return from_floats("floats(unknown ic_strings layout)")


def _checked_inputs(rec):
    """highprec_inputs, verified against the record's own floats (shape of the triangle and
    velocities relative to the centre of mass, masses, period, rotation). On a mismatch the
    floats are used and the origin says so."""
    m, q, v, T, th, origin = highprec_inputs(rec)
    if origin.startswith("floats"):
        return m, q, v, T, th, origin
    dim = rec["dim"]

    def com_free(masses, arr):
        a = np.array([[float(x) for x in row] for row in arr], dtype=float)
        mm = np.array([float(x) for x in masses])
        return a - (mm @ a) / mm.sum()

    ok = (len(q) == 3 and len(q[0]) == dim
          and np.allclose([float(x) for x in m], rec["masses"], rtol=1e-12, atol=0)
          and np.allclose(com_free(m, q), com_free(rec["masses"], rec["q0"]), rtol=1e-11, atol=1e-11)
          and np.allclose(com_free(m, v), com_free(rec["masses"], rec["v0"]), rtol=1e-11, atol=1e-11)
          and abs(float(T) - float(rec["period"])) <= 1e-12 * abs(float(rec["period"]))
          and abs(float(th) - float(rec.get("relative_rotation", 0.0) or 0.0)) <= 1e-12)
    if ok:
        return m, q, v, T, th, origin
    m, q, v, T, th, _ = highprec_inputs({**rec, "ic_strings": {}})
    return m, q, v, T, th, f"floats(rebuild from {origin} does not match the record)"


# ------------------------------------------------------------------------------------------------
# decision
# ------------------------------------------------------------------------------------------------
def _run_eps(run) -> float:
    return 2.0 ** -(run.get("prec") or 52)


def pair_error(a, b, closure_scaling: bool = CLOSURE_SCALING):
    """(err, raw difference, scale) for two successive finite runs; see the module docstring."""
    if a.get("margin_str") and b.get("margin_str"):
        with mp.workprec(max(a.get("prec") or 53, b.get("prec") or 53) + 64):
            raw = float(abs(mp.mpf(a["margin_str"]) - mp.mpf(b["margin_str"])))
    else:
        raw = abs(a["margin"] - b["margin"])
    scale = 1.0
    if closure_scaling:
        scale = max(1.0, b["closure"] / (max(b.get("jac_max", 1.0), 1.0) * _run_eps(a)))
    return raw * scale, raw, scale


def decide(a, b, closure_ok: float = CLOSURE_OK, decide_factor: float = DECIDE_FACTOR,
           closure_scaling: bool = CLOSURE_SCALING):
    """Decision from two successive runs a (lower) and b (higher).
    Returns (verdict, margin, error, decided_by)."""
    if not b.get("ok", True):
        if a.get("ok", True):
            return "undecided", a["margin"], float("inf"), None
        return "undecided", float("nan"), float("inf"), None
    m = b["margin"]
    if not a.get("ok", True):
        return "undecided", m, float("inf"), None
    err, _, scale = pair_error(a, b, closure_scaling)
    clo = b["closure"]
    if clo <= closure_ok and (a["margin"] > 0) == (m > 0) and m != 0 and abs(m) > decide_factor * err:
        return ("stable" if m > 0 else "unstable"), m, err, "margin"
    la, lb = a.get("lam_max", 0.0), b.get("lam_max", 0.0)
    if (m < 0 and a["margin"] < 0 and clo <= CLOSURE_LOOSE and min(la, lb) > BIG_MULT
            and math.isfinite(la) and math.isfinite(lb)
            and abs(math.log(la / lb)) * scale <= math.log(BIG_CONSISTENCY)):
        return "unstable", m, err, "large_multiplier"
    return "undecided", m, err, None


def decide_rung0(runs, closure_ok: float = CLOSURE_OK, decide_factor: float = DECIDE_FACTOR,
                 closure_scaling: bool = CLOSURE_SCALING):
    """Decision from the double-precision runs of rung 0 (two or three; the last one carries the
    margin). Every pair must agree; the error is the largest pairwise difference, scaled."""
    b = runs[-1]
    if len(runs) == 2:
        return decide(runs[0], b, closure_ok, decide_factor, closure_scaling)
    res = [decide(a, b, closure_ok, decide_factor, closure_scaling) for a in runs[:-1]]
    if not all(r.get("ok", True) for r in runs):
        bad = next(x for x in res if x[2] == float("inf"))
        return bad
    m = b["margin"]
    err = max(x[2] for x in res)
    scale = pair_error(runs[0], b, closure_scaling)[2]
    for i in range(len(runs) - 1):                       # differences among the lower runs
        for j in range(i + 1, len(runs) - 1):
            err = max(err, abs(runs[i]["margin"] - runs[j]["margin"]) * scale)
    verdicts = {x[0] for x in res}
    if verdicts == {"stable"} or verdicts == {"unstable"}:
        if abs(m) > decide_factor * err or all(x[3] == "large_multiplier" for x in res):
            by = "margin" if all(x[3] == "margin" for x in res) and abs(m) > decide_factor * err else "large_multiplier"
            lams = [r.get("lam_max", 0.0) for r in runs]
            if by == "margin" or max(lams) <= BIG_CONSISTENCY * min(lams):
                return res[0][0], m, err, by
    return "undecided", m, err, None


def redecide(out, closure_ok: float = CLOSURE_OK, ladder=None):
    """Recompute decisions, verdict, margin and error of a label_record result from its stored
    runs with the current constants (no integration). label_record itself ends with this call,
    so stored results can be brought in line with changed constants exactly."""
    ladder = tuple(ladder) if ladder is not None else LADDER
    runs = out["runs"]
    r0 = [r for r in runs if r.get("prec") == 0]
    v, m, e, by = decide_rung0(r0, closure_ok)
    decisions = [[0, v, m, e, by]]
    last_rung = 0
    for i, run in enumerate(runs):
        if run.get("prec") == 0:
            continue
        rung = ladder.index(run["prec"])
        prev = next((r for r in reversed(runs[:i]) if r.get("ok", True)), runs[i - 1])
        v2, m2, e2, by2 = decide(prev, run, closure_ok)
        decisions.append([rung, v2, m2, e2, by2])
        if v == "undecided" or v2 != "undecided":
            v, m, e, by = v2, m2, e2, by2
        last_rung = rung
    good = [r for r in runs if r.get("ok", True)]
    out.update({"decisions": decisions, "verdict": v, "margin": m, "margin_err": e, "decided_by": by,
                "rung": last_rung, "prec": ladder[last_rung],
                "closure": good[-1]["closure"] if good else float("inf")})
    return out


def verdict_from_ladder(runs, closure_ok: float = CLOSURE_OK):
    """Decision from the last two runs of a list. Returns (verdict, margin, err)."""
    if len(runs) < 2:
        r = runs[-1]
        return "undecided", r["margin"], float("inf")
    return decide(runs[-2], runs[-1], closure_ok)[:3]


def is_lockbox(rec) -> bool:
    rid = str(rec.get("id", ""))
    return (rec.get("tier") == "lockbox" or bool(rec.get("sealed"))
            or any(tok in rid for tok in LOCKBOX_TOKENS)
            or any(tok == rec.get("subset") or tok == (rec.get("given") or {}).get("subset")
                   for tok in LOCKBOX_TOKENS))


#: role, index into tol_pair, seed of the one-unit move (None = the record's own state)
RUNG0_ROLES = (("lo", 0, None), ("lo_p2", 0, 1), ("hi_p1", 1, 0))


def label_record(rec, max_rung: int = MAX_RUNG_DEFAULT, tol_pair=(1e-15, 1e-18),
                 closure_ok: float = CLOSURE_OK, min_rung: int = 0, ladder=None, prior=None,
                 perturb_ulp: bool = True):
    """Label one catalogue record.

    Rung 0: three double-precision runs at the two tolerances of tol_pair (module docstring);
    with perturb_ulp=False two runs from the record's own state, as in the original version.
    Rungs 1..max_rung: multiprecision at LADDER[rung] bits from the record's full-precision
    strings. Stops as soon as a rung decides; with min_rung > 0 it keeps going at least to that rung
    (used by audits). prior: an earlier result of this function for the same record and ladder;
    its runs are reused, missing rung-0 runs are added, and the ladder continues above its last
    rung (escalation without recomputation). Returns a dict:
      id, runs (one dict per run), decisions (one [rung, verdict, margin, error, decided_by] per
      rung reached), verdict, margin, margin_err, decided_by, rung, prec (bits of the last run;
      0 = double), closure (last finite run), seconds, cpu_seconds, ic_origin (multiprecision
      rungs only)."""
    ladder = tuple(ladder) if ladder is not None else LADDER
    out = {"id": rec["id"], "runs": []}
    if is_lockbox(rec) and not os.environ.get("RFI_UNSEAL_LOCKBOX"):
        out.update({"verdict": "sealed", "margin": float("nan"), "margin_err": float("inf"),
                    "error": "lock-box record: no stability quantity is computed before an authorised opening"})
        return out
    t0 = time.time()
    try:
        dim = rec["dim"]
        s0 = dyn.flatten(rec["q0"], rec["v0"])
        masses = [float(x) for x in rec["masses"]]
        T = float(rec["period"])
        th = float(rec.get("relative_rotation", 0.0) or 0.0)
        zero_L = _zero_L(s0, masses, dim)
        old = []
        if prior and prior.get("runs") and prior.get("verdict") not in ("error", "sealed"):
            if prior["id"] != rec["id"]:
                raise ValueError("prior belongs to another record")
            old = list(prior["runs"])
            t0 -= float(prior.get("seconds", 0.0))
        roles = RUNG0_ROLES if perturb_ulp else (("lo", 0, None), ("hi", 1, None))
        r0 = []
        for role, ti, seed in roles:
            run = next((r for r in old if r.get("prec") == 0 and r.get("role") == role), None)
            if run is None:
                start = ulp_perturbed(s0, masses, dim, seed) if seed is not None else s0
                run = analyse_double(start, masses, T, dim, th, zero_L=zero_L, tol=tol_pair[ti])
                run["role"], run["ulp_seed"] = role, seed
            r0.append(run)
        out["runs"] = r0 + [r for r in old if r.get("prec") != 0]
        redecide(out, closure_ok, ladder)
        rung = out["rung"] + 1
        inputs = None
        while (out["verdict"] == "undecided" or rung <= min_rung) and rung <= max_rung and rung < len(ladder):
            if inputs is None:
                # precision of the rebuilt state: enough for the highest rung that may be used
                with mp.workprec(ladder[min(max_rung, len(ladder) - 1)] + 64):
                    inputs = _checked_inputs(rec)
                out["ic_origin"] = inputs[5]
            mm, q, vv, Tm, thm, _ = inputs
            # step budget: a multiprecision run that leaves the orbit (precision too low for a
            # strongly unstable orbit) must not crawl through a near-collision for hours
            n_ref = max((r.get("nsteps", 0) for r in out["runs"] if r.get("ok", True)), default=0)
            cap = min(MAX_STEPS_MP, max(20_000, 10 * n_ref)) if n_ref else MAX_STEPS_MP
            out["runs"].append(analyse_reduced(mm, q, vv, Tm, dim, ladder[rung], thm, zero_L, max_steps=cap))
            redecide(out, closure_ok, ladder)
            rung += 1
        if prior and prior.get("ic_origin") and "ic_origin" not in out:
            out["ic_origin"] = prior["ic_origin"]
        out["seconds"] = time.time() - t0
        out["cpu_seconds"] = sum(r.get("cpu_seconds", 0.0) for r in out["runs"])
    except Exception as exc:  # noqa: BLE001
        out.update({"verdict": "error", "error": repr(exc)[:300], "seconds": time.time() - t0})
    return out
