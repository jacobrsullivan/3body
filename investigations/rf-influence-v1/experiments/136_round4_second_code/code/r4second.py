#!/usr/bin/env python
"""Second code for the round-4 predicted radii, written from the rule text alone.

Source of every formula: experiments/132_round4_rule/RULE_TEXT_ROUND4.md
(sections 2 to 5).  No file of the campaign is imported.  Libraries: the
Python standard library, numpy, heyoka (Taylor integrator).

Written 27 December 2026 by an AI research agent (label "second-code").
Not reviewed by a mathematician or a statistician.

Version 1.1 (label "second-code-fix-2"): the prediction no longer reads
twist.status.  Section 2.1 of the text lists the entries of orb and twist that
the prediction reads "and no others", and names twist.status among the
"entries that are present and are not read".  Version 1.0 returned the status
"not_asked" and no number when twist.status was present and not "ok".  Whether
the prediction is called for a row is the caller's decision (section 2.2).

Version 1.2 (label "second-code-amend"): brought to the text as amended on
27 December 2026 (amendment 1, section 11 of the text).  What changed, with
the mark of the sentence of the text:
  [A1.4]  twist.tau is also read as one list of four numbers;
  [A1.7]  an error inside the check on K changes no status;
  [A1.9]  no test that the phase times increase strictly and lie below T;
  [A1.18] the flags and carriers of step R4-12 are not formed for the second
          cloud;
  [A1.19], [A1.20] the cases are decided in the order 1, 2, 4, 8, 3, 9, 10,
          15, 16 (the rays of both clouds are formed before 10, 15 and 16 are
          decided); a row with the status "failed" holds no number;
  [A1.22] a whole number too large for a double in the place of a number is
          case 1 and no error;
  [A1.23] a state or a carried mode vector that is not finite at a phase is an
          abstention with a reason of its own, decided before case 4;
  [A1.24] a second cloud without E_perp keeps its two base radii.
No formula and no order of the arithmetic was changed.

Command line (README.md, section 3, has the columns and the exit codes):

    python -B r4second.py --input prep.jsonl --output out.csv [--workers 3]

One row of the output per line of the input, in the order of the input.
Exit codes: 0 the table is written, one row per input line; 1 an unexpected
error, no table under the name of --output; 2 wrong command line; 3 the input
cannot be read or a line of it is not a JSON object, nothing is computed.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS",
           "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS"):
    os.environ[_v] = "1"

import argparse
import csv
import json
import math
import sys
import time

import numpy as np

VERSION = "r4second 1.2 (27 December 2026)"

# ----------------------------------------------------------------------------
# Constants of section 5 of the text
# ----------------------------------------------------------------------------
N_FINE = 32768
N_PHASE = 2048
N_DIR = 1024
SEED_FIRST = 1
SEED_SECOND = 2
SHARES = (0.5, 0.45, 0.55)
LEVEL_FACTOR = 1.0 - 1e-12
MAX_ORDER = 4
FRACTION_R = {1: 0.25, 2: 0.25, 3: 0.5, 4: 1.0}
FRACTION_V = {1: 0.25, 2: 0.25, 3: 0.25, 4: 0.25}
CAP_CONSTANT = 1.41
N_SHAPE_DIR = 180
TURNING_FLOOR = 1e-6
TURNING_REPORT = 8
EIG_MISS_MAX = 1e-4
RANK_RATIO = 1e-9
ILL_FACTOR = 1.5
SM_C1 = 0x9E3779B97F4A7C15
SM_C2 = 0xBF58476D1CE4E5B9
SM_C3 = 0x94D049BB133111EB
INTEGRATOR_TOL = 1e-18
# "own directions": numpy Generator(PCG64(OWN_SEED)), four standard normal
# numbers per ray in an orthonormal basis of the reduced normal space.
OWN_SEED = 136004

POS = np.arange(6)
VEL = np.arange(6, 12)
PAIRS = ((0, 1), (0, 2), (1, 2))


# The abstention of sentence [A1.23] has no number in section 4.2; the column
# "case" holds this word for it.
NONFINITE = "non-finite"


class Abstain(Exception):
    """Both forms abstain; .case is the number of section 4.2 (or NONFINITE)."""

    def __init__(self, case, why):
        Exception.__init__(self, why)
        self.case = case
        self.why = why


# ----------------------------------------------------------------------------
# Equations of motion and first-order variational equations (own expressions)
# ----------------------------------------------------------------------------
_INTEGRATORS = {}


def _accel_expr(hy, q, m):
    """Accelerations (6 expressions) and the 6 x 6 matrix d a / d q."""
    acc = [0.0] * 6
    G = [[0.0] * 6 for _ in range(6)]
    for b in range(3):
        for c in range(3):
            if c == b:
                continue
            dx = q[2 * c] - q[2 * b]
            dy = q[2 * c + 1] - q[2 * b + 1]
            r2 = dx * dx + dy * dy
            i3 = r2 ** -1.5
            i5 = r2 ** -2.5
            acc[2 * b] = acc[2 * b] + m[c] * dx * i3
            acc[2 * b + 1] = acc[2 * b + 1] + m[c] * dy * i3
            t = ((i3 - 3.0 * dx * dx * i5, -3.0 * dx * dy * i5),
                 (-3.0 * dx * dy * i5, i3 - 3.0 * dy * dy * i5))
            for al in range(2):
                for be in range(2):
                    G[2 * b + al][2 * c + be] = G[2 * b + al][2 * c + be] + m[c] * t[al][be]
                    G[2 * b + al][2 * b + be] = G[2 * b + al][2 * b + be] - m[c] * t[al][be]
    return acc, G


def get_integrators():
    """Two Taylor integrators, built once per process: states only (12
    equations) and states with the flow matrix (12 + 144 equations).  The
    masses are runtime parameters."""
    if "state" in _INTEGRATORS:
        return _INTEGRATORS["state"], _INTEGRATORS["flow"]
    import heyoka as hy

    x = hy.make_vars(*["x%d" % i for i in range(12)])
    m = [hy.par[0], hy.par[1], hy.par[2]]
    acc, G = _accel_expr(hy, x[:6], m)
    sys_state = [(x[i], x[i + 6]) for i in range(6)] + [(x[i + 6], acc[i]) for i in range(6)]
    ta_s = hy.taylor_adaptive(sys_state, [1.0, 0.0, -1.0, 0.0, 0.0, 1.0] + [0.0] * 6,
                              tol=INTEGRATOR_TOL, pars=[1.0, 1.0, 1.0])
    P = [[hy.expression("p%d_%d" % (i, j)) for j in range(12)] for i in range(12)]
    sys_flow = list(sys_state)
    for i in range(6):
        for j in range(12):
            sys_flow.append((P[i][j], P[i + 6][j]))
    for i in range(6):
        for j in range(12):
            rhs = 0.0
            for l in range(6):
                rhs = rhs + G[i][l] * P[l][j]
            sys_flow.append((P[i + 6][j], rhs))
    st0 = [1.0, 0.0, -1.0, 0.0, 0.0, 1.0] + [0.0] * 6 + list(np.eye(12).ravel())
    ta_f = hy.taylor_adaptive(sys_flow, st0, tol=INTEGRATOR_TOL, pars=[1.0, 1.0, 1.0],
                              compact_mode=True)
    _INTEGRATORS["state"] = ta_s
    _INTEGRATORS["flow"] = ta_f
    return ta_s, ta_f


def _grid(ta, state, masses, times):
    ta.time = 0.0
    ta.pars[:] = masses
    ta.state[:] = state
    res = ta.propagate_grid(np.ascontiguousarray(times, dtype=float))
    out = np.array(res[-1])
    if out.shape[0] != len(times):
        # the integrator stopped before the last time of the grid: an error of
        # the integration (case 24).  Values that are not finite in a grid that
        # was reached are not tested here; see phases() and geometry() [A1.23].
        raise RuntimeError("integration did not reach every time of the grid")
    return out, int(res[3])


# The registered runs use the Taylor integrator.  INTEGRATOR = "dop853" is a
# cross-check with another method (scipy, explicit Runge-Kutta of order 8, own
# right-hand side in numpy); it is slower and is used by cross_check.py only.
INTEGRATOR = "heyoka"
DOP_RTOL = 1e-13
DOP_ATOL = 1e-15


def _rhs_numpy(t, y, masses, with_flow):
    q = y[:6]
    out = np.empty_like(y)
    out[:6] = y[6:12]
    acc = np.zeros(6)
    G = np.zeros((6, 6))
    for b in range(3):
        for c in range(3):
            if c == b:
                continue
            dx = q[2 * c] - q[2 * b]
            dy = q[2 * c + 1] - q[2 * b + 1]
            r2 = dx * dx + dy * dy
            i3 = r2 ** -1.5
            i5 = r2 ** -2.5
            acc[2 * b] += masses[c] * dx * i3
            acc[2 * b + 1] += masses[c] * dy * i3
            if with_flow:
                blk = masses[c] * np.array([[i3 - 3 * dx * dx * i5, -3 * dx * dy * i5],
                                            [-3 * dx * dy * i5, i3 - 3 * dy * dy * i5]])
                G[2 * b:2 * b + 2, 2 * c:2 * c + 2] += blk
                G[2 * b:2 * b + 2, 2 * b:2 * b + 2] -= blk
    out[6:12] = acc
    if with_flow:
        P = y[12:].reshape(12, 12)
        dP = np.empty((12, 12))
        dP[:6] = P[6:]
        dP[6:] = G @ P[:6]
        out[12:] = dP.ravel()
    return out


def _dop853(masses, y0, times, with_flow):
    from scipy.integrate import solve_ivp
    times = np.asarray(times, float)
    sol = solve_ivp(_rhs_numpy, (0.0, float(times[-1])), y0, method="DOP853", t_eval=times,
                    rtol=DOP_RTOL, atol=DOP_ATOL, args=(masses, with_flow))
    if not sol.success or sol.y.shape[1] != len(times):
        raise RuntimeError("DOP853 did not reach every time of the grid")
    return sol.y.T.copy(), int(sol.nfev)


def integrate_states(masses, x0, times):
    if INTEGRATOR == "dop853":
        return _dop853(masses, np.asarray(x0, float), times, False)
    ta_s, _ = get_integrators()
    return _grid(ta_s, np.asarray(x0, float), masses, times)


def integrate_flow(masses, x0, times):
    st = np.concatenate([np.asarray(x0, float), np.eye(12).ravel()])
    if INTEGRATOR == "dop853":
        out, nst = _dop853(masses, st, times, True)
    else:
        _, ta_f = get_integrators()
        out, nst = _grid(ta_f, st, masses, times)
    return out[:, :12], out[:, 12:].reshape(-1, 12, 12), nst


# ----------------------------------------------------------------------------
# Small helpers on states (numpy, vectorised over a leading axis)
# ----------------------------------------------------------------------------
def accelerations(X, masses):
    X = np.atleast_2d(X)
    a = np.zeros((X.shape[0], 6))
    for b in range(3):
        for c in range(3):
            if c == b:
                continue
            d = X[:, 2 * c:2 * c + 2] - X[:, 2 * b:2 * b + 2]
            r2 = d[:, 0] ** 2 + d[:, 1] ** 2
            a[:, 2 * b:2 * b + 2] += masses[c] * d / (r2 * np.sqrt(r2))[:, None]
    return a


def pair_distances(X):
    X = np.atleast_2d(X)
    r = np.empty((X.shape[0], 3))
    for p, (b, c) in enumerate(PAIRS):
        d = X[:, 2 * c:2 * c + 2] - X[:, 2 * b:2 * b + 2]
        r[:, p] = np.sqrt(d[:, 0] ** 2 + d[:, 1] ** 2)
    return r


def g_function(X):
    """g = (r12^-2 + r13^-2 + r23^-2)^(-3/4), step R4-2 point 2."""
    r = pair_distances(X)
    return (r[:, 0] ** -2 + r[:, 1] ** -2 + r[:, 2] ** -2) ** (-0.75)


def rotation12(alpha):
    c, s = math.cos(alpha), math.sin(alpha)
    R = np.zeros((12, 12))
    for i in range(6):
        R[2 * i, 2 * i] = c
        R[2 * i, 2 * i + 1] = -s
        R[2 * i + 1, 2 * i] = s
        R[2 * i + 1, 2 * i + 1] = c
    return R


def w_diagonal(masses, ell, u):
    M = masses[0] + masses[1] + masses[2]
    w = np.empty(12)
    for b in range(3):
        w[2 * b:2 * b + 2] = math.sqrt(masses[b] / M) / ell
        w[6 + 2 * b:8 + 2 * b] = math.sqrt(masses[b] / M) / u
    return w


def j_matrix(masses):
    J = np.zeros((12, 12))
    for b in range(3):
        for al in range(2):
            J[2 * b + al, 6 + 2 * b + al] = masses[b]
            J[6 + 2 * b + al, 2 * b + al] = -masses[b]
    return J


# ----------------------------------------------------------------------------
# R4-2: phases
# ----------------------------------------------------------------------------
def phases(masses, x0, T):
    i = np.arange(N_FINE + 1, dtype=float)
    times = (T * i) / N_FINE
    Xf, nsteps = integrate_states(masses, x0, times)
    if not np.all(np.isfinite(Xf)):
        # the text has no sentence for a state of the fine grid that is not
        # finite; the phase times cannot be formed, so this is an error
        raise RuntimeError("a state on the fine time grid is not finite")
    g = g_function(Xf)
    terms = (1.0 / g[1:] + 1.0 / g[:-1]) / 2.0
    sigma = np.concatenate([[0.0], np.cumsum(terms)])      # running sum, in order
    s = sigma / N_FINE
    gi = np.arange(N_PHASE, dtype=float)
    S = (gi * s[N_FINE]) / N_PHASE
    j = np.searchsorted(s, S, side="right") - 1            # s_j <= S_g < s_(j+1)
    if j.min() < 0 or j.max() > N_FINE - 1:
        raise RuntimeError("phase interpolation out of range")
    f = ((j + 1) / N_FINE - j / N_FINE) / (s[j + 1] - s[j]) * (S - s[j]) + j / N_FINE
    f[0] = 0.0
    t = f * T
    # [A1.9]: that the t_g increase strictly and lie below T is a property of
    # the construction and is not tested.
    # two measures of the length of the record, for the timing table only (not
    # used by the prediction): the largest net number of turns of a pair, and
    # the number of local minima of the smallest pair distance on the fine grid
    rmin = np.min(pair_distances(Xf), axis=1)
    close = int(np.sum((rmin[1:-1] < rmin[:-2]) & (rmin[1:-1] <= rmin[2:])))
    rev = 0.0
    for (b, c) in PAIRS:
        d = Xf[:, 2 * c:2 * c + 2] - Xf[:, 2 * b:2 * b + 2]
        ang = np.unwrap(np.arctan2(d[:, 1], d[:, 0]))
        rev = max(rev, abs(ang[-1] - ang[0]) / (2 * math.pi))
    info = dict(g0=float(g[0]), g1=float(g[1]), sigma1=float(sigma[1]), s1=float(s[1]),
                sN=float(s[N_FINE]), S=S, j=j, f=f, steps_fine=nsteps, revolutions=rev,
                close_approaches=close)
    return t, info


# ----------------------------------------------------------------------------
# R4-4: mode vectors
# ----------------------------------------------------------------------------
def mode_vectors(Phi_T, theta, omega, J):
    MT = rotation12(-theta) @ Phi_T
    lam, vec = np.linalg.eig(MT)
    taken = np.zeros(12, bool)
    v = np.empty((2, 12), complex)
    miss = 0.0
    signs = [0, 0]
    chosen = [0j, 0j]
    for jm in range(2):
        target = complex(math.cos(2 * math.pi * omega[jm]), math.sin(2 * math.pi * omega[jm]))
        dist = np.abs(lam - target)
        dist[taken] = np.inf
        i = int(np.argmin(dist))                      # first listed on a tie (case 5)
        taken[i] = True
        miss = max(miss, float(dist[i]))
        chosen[jm] = complex(lam[i])
        vj = vec[:, i]
        om = float(vj.real @ J @ vj.imag)
        signs[jm] = int(np.sign(om))
        if om == 0.0 or not math.isfinite(om):
            raise RuntimeError("case 6: Omega(Re v, Im v) = 0 for mode %d" % (jm + 1))
        v[jm] = vj / math.sqrt(2.0 * abs(om))
    return MT, v, miss, signs, chosen


# ----------------------------------------------------------------------------
# R4-5: the reduced normal space at every phase
# ----------------------------------------------------------------------------
def constraint_rows(X, masses, wdiag):
    """A (P, 8, 12): rows c1..c6 times W^-1, c7 and c8 times W."""
    P = X.shape[0]
    acc = accelerations(X, masses)
    C = np.zeros((P, 8, 12))
    for b in range(3):
        mb = masses[b]
        qx, qy = X[:, 2 * b], X[:, 2 * b + 1]
        vx, vy = X[:, 6 + 2 * b], X[:, 7 + 2 * b]
        ax, ay = acc[:, 2 * b], acc[:, 2 * b + 1]
        C[:, 0, 2 * b] = mb
        C[:, 1, 2 * b + 1] = mb
        C[:, 2, 6 + 2 * b] = mb
        C[:, 3, 7 + 2 * b] = mb
        C[:, 4, 2 * b] = -mb * ax
        C[:, 4, 2 * b + 1] = -mb * ay
        C[:, 4, 6 + 2 * b] = mb * vx
        C[:, 4, 7 + 2 * b] = mb * vy
        C[:, 5, 2 * b] = mb * vy
        C[:, 5, 2 * b + 1] = -mb * vx
        C[:, 5, 6 + 2 * b] = -mb * qy
        C[:, 5, 7 + 2 * b] = mb * qx
        C[:, 6, 2 * b] = vx
        C[:, 6, 2 * b + 1] = vy
        C[:, 6, 6 + 2 * b] = ax
        C[:, 6, 7 + 2 * b] = ay
        C[:, 7, 2 * b] = -qy
        C[:, 7, 2 * b + 1] = qx
        C[:, 7, 6 + 2 * b] = -vy
        C[:, 7, 7 + 2 * b] = vx
    A = np.empty_like(C)
    A[:, :6, :] = C[:, :6, :] / wdiag
    A[:, 6:, :] = C[:, 6:, :] * wdiag
    return A


def projectors(X, masses, wdiag):
    A = constraint_rows(X, masses, wdiag)
    An = A / np.sqrt(np.sum(A * A, axis=2))[:, :, None]     # rows of unit length
    U, S, Vh = np.linalg.svd(An, full_matrices=True)
    ratio = S[:, -1] / S[:, 0]
    if not np.all(np.isfinite(ratio)) or float(ratio.min()) <= RANK_RATIO:
        raise Abstain(8, "rank below 8 at a phase (relative equilibrium)")
    R = Vh[:, :8, :]
    Pi = np.eye(12)[None, :, :] - np.einsum("pki,pkj->pij", R, R)
    Pi = 0.5 * (Pi + np.transpose(Pi, (0, 2, 1)))
    B = np.transpose(Vh[:, 8:, :], (0, 2, 1))               # (P, 12, 4), own directions
    return Pi, B, float(ratio.min())


# ----------------------------------------------------------------------------
# R4-6: the text's generator
# ----------------------------------------------------------------------------
def uniform_numbers(seed, g, k):
    """u_a, a = 0..11, for arrays g (phases) and k (directions); shape
    (len(g), len(k), 12).  Whole-number arithmetic modulo 2^64."""
    g = np.asarray(g, dtype=np.uint64)[:, None, None]
    k = np.asarray(k, dtype=np.uint64)[None, :, None]
    a = np.arange(12, dtype=np.uint64)[None, None, :]
    with np.errstate(over="ignore"):
        c = (np.uint64(seed) << np.uint64(40)) + (g << np.uint64(24)) + (k << np.uint64(4)) + a + np.uint64(1)
        z = c * np.uint64(SM_C1)
        z = (z ^ (z >> np.uint64(30))) * np.uint64(SM_C2)
        z = (z ^ (z >> np.uint64(27))) * np.uint64(SM_C3)
        z = z ^ (z >> np.uint64(31))
    u = ((z >> np.uint64(11)).astype(np.float64) + 0.5) / 9007199254740992.0
    return c, z, u


def normal_numbers(u):
    r = np.sqrt(-2.0 * np.log(u[..., 0::2]))
    ang = 2.0 * math.pi * u[..., 1::2]
    n = np.empty_like(u)
    n[..., 0::2] = r * np.cos(ang)
    n[..., 1::2] = r * np.sin(ang)
    return n


# ----------------------------------------------------------------------------
# R4-7: resonance lines
# ----------------------------------------------------------------------------
def k_vectors():
    out = [(0, k2) for k2 in (1, 2, 3, 4)]
    out += [(1, k2) for k2 in range(-3, 4)]
    out += [(2, k2) for k2 in range(-2, 3)]
    out += [(3, k2) for k2 in (-1, 0, 1)]
    out += [(4, 0)]
    return out


def line_class(k1, k2, sigma):
    if k1 == 0 or k2 == 0:
        return "single-mode"
    return "sign-definite" if sigma[0] * k1 * sigma[1] * k2 < 0 else "indefinite"


def resonance_lines(omega, K, m, sigma=None, tau=None, A_u=None):
    """List of lines (dicts) in the order of the text, and the count of pairs
    skipped because d = 0 exactly (case 10)."""
    lines = []
    names = set()
    on_line = 0
    for (k1, k2) in k_vectors():
        y = k1 * omega[0] + k2 * omega[1]
        r = (-(k1 * m[0] + k2 * m[1])) % K
        n_low = r + K * math.floor((y - r) / K)
        for n in (n_low, n_low + K):
            d = n - y
            if d == 0.0:
                on_line += 1
                continue
            c = 0
            for val in (abs(k1), abs(k2), abs(n)):
                if val != 0:
                    c = math.gcd(c, val)
            name = (k1 // c, k2 // c, n // c)
            if name in names:
                continue
            names.add(name)
            ln = dict(k1=k1, k2=k2, n=n, d=d, order=abs(k1) + abs(k2))
            if sigma is not None:
                ln["cls"] = line_class(k1, k2, sigma)
            if tau is not None:
                ln["g1"] = A_u * (tau[0][0] * k1 + tau[1][0] * k2) / d
                ln["g2"] = A_u * (tau[0][1] * k1 + tau[1][1] * k2) / d
            lines.append(ln)
    return lines, on_line


# ----------------------------------------------------------------------------
# R4-8: the level rule
# ----------------------------------------------------------------------------
def level_rule(values, weights, shares=SHARES):
    """Value of the ray at the earliest position, in decreasing order of the
    values (stable), at which the cumulated weight reaches
    share x total x (1 - 1e-12).  The total is the last cumulated weight."""
    order = np.argsort(-values, kind="stable")
    cw = np.cumsum(weights[order])
    total = cw[-1]
    out = []
    for sh in shares:
        pos = int(np.searchsorted(cw, sh * total * LEVEL_FACTOR, side="left"))
        pos = min(pos, len(cw) - 1)
        out.append(float(values[order[pos]]))
    return out


# ----------------------------------------------------------------------------
# R4-9: shape points and the upper convex hull
# ----------------------------------------------------------------------------
def shape_points(X, Phi, v, masses, ell):
    """(h1, h2) of every shape point, the count of turning points, and the
    tangents t_g.  When every phase is a turning point the list of shape
    points is empty; case 15 is decided by the caller, after both clouds
    [A1.19], [A1.20]."""
    P = X.shape[0]
    r = pair_distances(X)
    S = np.zeros((P, 3, 12))
    for p, (b, c) in enumerate(PAIRS):
        e = (X[:, 2 * c:2 * c + 2] - X[:, 2 * b:2 * b + 2]) / r[:, p][:, None]
        S[:, p, 2 * c:2 * c + 2] = e / ell
        S[:, p, 2 * b:2 * b + 2] = -e / ell
    f = np.concatenate([X[:, 6:], accelerations(X, masses)], axis=1)
    t = np.einsum("pij,pj->pi", S, f)
    tn = np.sqrt(np.sum(t * t, axis=1))
    tmax = float(tn.max())
    turning = (tn == 0.0) | (tn < TURNING_FLOOR * tmax)
    n_turn = int(turning.sum())
    keep = ~turning
    if keep.sum() == 0:
        return np.zeros((0, 2)), n_turn, dict(t=t, keep=keep)
    tp = t[keep] / tn[keep][:, None]
    bvec = np.where((np.abs(tp[:, 0]) < 0.9)[:, None], np.array([1.0, 0.0, 0.0])[None, :],
                    np.array([0.0, 1.0, 0.0])[None, :])
    e1 = np.cross(tp, bvec)
    e1 = e1 / np.sqrt(np.sum(e1 * e1, axis=1))[:, None]
    e2 = np.cross(tp, e1)
    alpha = math.pi * (np.arange(N_SHAPE_DIR) + 0.5) / N_SHAPE_DIR
    nk = np.cos(alpha)[None, :, None] * e1[:, None, :] + np.sin(alpha)[None, :, None] * e2[:, None, :]
    SPv = np.einsum("pij,pjk,mk->pmi", S[keep], Phi[keep], v)     # (P', 2, 3) complex
    h = np.abs(np.einsum("pki,pmi->pkm", nk, SPv))                # (P', 180, 2)
    detail = dict(t=t, keep=keep, e1=e1, e2=e2, h=h)
    return h.reshape(-1, 2), n_turn, detail


def upper_hull(h1, h2):
    """Vertices of the convex hull of the points (h1, h2) that can carry the
    largest value of c1 h1 + c2 h2 with c1, c2 >= 0: from the point of largest
    h1 to the point of largest h2.  Returns the vertices (V, 2) in that order
    and the angles of the outward normals of the V - 1 edges (increasing)."""
    order = np.lexsort((-h2, -h1))                 # h1 decreasing, then h2 decreasing
    a = h1[order]
    b = h2[order]
    prev = np.concatenate([[-np.inf], np.maximum.accumulate(b)[:-1]])
    front = b > prev                               # not dominated
    a = a[front]
    b = b[front]
    hull = []
    for x, y in zip(a.tolist(), b.tolist()):
        while len(hull) >= 2:
            (x1, y1), (x2, y2) = hull[-2], hull[-1]
            if (x2 - x1) * (y - y1) - (y2 - y1) * (x - x1) <= 0.0:
                hull.pop()
            else:
                break
        hull.append((x, y))
    V = np.array(hull)
    dx = np.diff(V[:, 0])
    dy = np.diff(V[:, 1])
    ang = np.arctan2(-dx, dy)
    return V, ang


def excursions(s1, s2, V, ang):
    r1 = np.sqrt(s1)
    r2 = np.sqrt(s2)
    phi = np.arctan2(r2, r1)
    idx = np.searchsorted(ang, phi)
    best = np.full(s1.shape, -np.inf)
    nV = V.shape[0]
    for off in (-2, -1, 0, 1, 2):
        ii = np.clip(idx + off, 0, nV - 1)
        np.maximum(best, r1 * V[ii, 0] + r2 * V[ii, 1], out=best)
    return 2.0 * best


# ----------------------------------------------------------------------------
# R4-11: the comparator
# ----------------------------------------------------------------------------
def rho_s2(omega, sigma, tau, kappa_exact):
    best = None
    for (k1, k2) in k_vectors():
        y = k1 * omega[0] + k2 * omega[1]
        n0 = round(y)                              # an exact half goes to the even number
        d = n0 - y
        for jm in range(2):
            a = tau[0][jm] * k1 + tau[1][jm] * k2
            if a == 0.0:
                continue
            if (d / a) * sigma[jm] >= 0:
                z = abs(d / a)
                if best is None or z < best[0]:
                    best = (z, k1, k2, n0, jm + 1, d, a)
    if best is None or not (kappa_exact > 0) or not math.isfinite(kappa_exact):
        return None, best
    return math.sqrt(best[0] / (2.0 * math.pi * kappa_exact)), best


# ----------------------------------------------------------------------------
# Input checks: cases 1, 2, 3
# ----------------------------------------------------------------------------
def _num(x):
    """A finite number: a whole number or a floating-point number, no text, no
    truth value, no list, no null [A1.22].  A whole number too large for a
    double is not a finite number (case 1), not an error."""
    if isinstance(x, bool) or not isinstance(x, (int, float)):
        return False
    try:
        return math.isfinite(x)
    except OverflowError:
        return False


def _tau_rows(tau):
    """[A1.4] twist.tau row by row: a list of the two rows, or one list of the
    four numbers tau_11, tau_12, tau_21, tau_22.  None for any other shape."""
    if not isinstance(tau, list):
        return None
    if len(tau) == 2 and all(isinstance(r, list) and len(r) == 2 and all(_num(x) for x in r)
                             for r in tau):
        return [[tau[0][0], tau[0][1]], [tau[1][0], tau[1][1]]]
    if len(tau) == 4 and all(_num(x) for x in tau):
        return [[tau[0], tau[1]], [tau[2], tau[3]]]
    return None


def _whole(x):
    if isinstance(x, bool):
        return False
    if isinstance(x, int):
        return True
    return isinstance(x, float) and math.isfinite(x) and x == math.floor(x)


def read_inputs(row):
    """Returns the inputs as a dict; raises Abstain(1) or Abstain(2)."""
    orb = row.get("orb")
    tw = row.get("twist")
    if not isinstance(orb, dict) or not isinstance(tw, dict):
        raise Abstain(1, "orb or twist is missing")
    try:
        masses = orb["masses"]
        x0 = orb["state0"]
        T = orb["period"]
        theta = orb["relative_rotation"]
        ell = orb["ell"]
        u = orb["u"]
        omega = tw["omega"]
        sigma = tw["sigma"]
        tau = tw["tau"]
        A_u = tw["action_unit"]
    except KeyError as e:
        raise Abstain(1, "entry %s is missing" % e)
    ok = (isinstance(masses, list) and len(masses) == 3 and all(_num(x) for x in masses)
          and isinstance(x0, list) and len(x0) == 12 and all(_num(x) for x in x0)
          and _num(T) and _num(theta) and _num(ell) and _num(u)
          and isinstance(omega, list) and len(omega) == 2 and all(_num(x) for x in omega)
          and _tau_rows(tau) is not None
          and _num(A_u))
    if not ok:
        raise Abstain(1, "an entry is not a finite number or has the wrong length")
    if not (all(x > 0 for x in masses) and T > 0 and ell > 0 and u > 0):
        raise Abstain(1, "a mass, T, ell or u is not positive")
    if not (isinstance(sigma, list) and len(sigma) == 2):
        raise Abstain(1, "sigma is missing or has the wrong length")
    if not all((not isinstance(s, bool)) and isinstance(s, (int, float)) and s in (1, -1)
               for s in sigma):
        raise Abstain(2, "a Krein sign is not +1 or -1")
    if not A_u > 0:
        raise Abstain(2, "the action unit is not positive")
    tau = _tau_rows(tau)
    return dict(masses=np.array(masses, float), x0=np.array(x0, float), T=float(T),
                theta=float(theta), ell=float(ell), u=float(u),
                omega=[float(omega[0]), float(omega[1])],
                sigma=[int(sigma[0]), int(sigma[1])],
                tau=[[float(tau[0][0]), float(tau[0][1])], [float(tau[1][0]), float(tau[1][1])]],
                A_u=float(A_u))


def read_K_m(row):
    """K and m, or None when they have no agreed whole-number value (case 3)."""
    K = row.get("K")
    m = row.get("m")
    if not _whole(K) or K < 1:
        return None
    if not (isinstance(m, (list, tuple)) and len(m) == 2 and all(_whole(x) for x in m)):
        return None
    return int(K), (int(m[0]), int(m[1]))


# ----------------------------------------------------------------------------
# The geometry shared by every cloud (steps R4-1 to R4-5, R4-7, R4-9, R4-11)
# ----------------------------------------------------------------------------
def geometry(inp, keep_detail=False):
    masses, x0, T, theta = inp["masses"], inp["x0"], inp["T"], inp["theta"]
    wdiag = w_diagonal(masses, inp["ell"], inp["u"])
    J = j_matrix(masses)
    tc = time.process_time()
    t, ph = phases(masses, x0, T)
    X, Phi, nst = integrate_flow(masses, x0, np.concatenate([t, [T]]))
    cpu_int = time.process_time() - tc
    Phi_T = Phi[N_PHASE]
    X = X[:N_PHASE]
    Phi = Phi[:N_PHASE]
    gX = g_function(X)
    gsum = float(np.sum(gX))
    w = gX / gsum
    MT, v, miss, signs, chosen = mode_vectors(Phi_T, theta, inp["omega"], J)
    # [A1.23]: a state X_g or a carried mode vector Phi_g v_j that is not finite
    # at a phase, in an integration that returned without an error: both forms
    # abstain under a reason of its own, decided after case 2 and before case 4.
    # (An error of the integration or of the eigenvalue routine, or case 6, is
    # raised above, before this point: "prediction failed".)
    if not (np.all(np.isfinite(X)) and np.all(np.isfinite(np.einsum("pjk,mk->pmj", Phi, v)))):
        raise Abstain(NONFINITE, "a non-finite state or flow along the orbit")
    geo = dict(wdiag=wdiag, J=J, t=t, X=X, Phi=Phi, w=w, gsum=gsum, v=v, eig_miss=miss,
               krein_map=signs, eig_chosen=chosen, trace_MT=float(np.trace(MT)),
               steps_flow=nst, phase_info=ph, cpu_int=cpu_int)
    if miss > EIG_MISS_MAX:
        ab = Abstain(4, "eigenvalue miss %.3g above 1e-4" % miss)
        ab.info = dict(eig_miss=miss, krein_map_1=signs[0], krein_map_2=signs[1])
        raise ab
    Pi, B, ratio = projectors(X, masses, wdiag)
    geo.update(Pi=Pi, B=B, sv_ratio=ratio)
    # q_j,g = W^-1 J Phi_g v_j
    JPv = np.einsum("ij,pjk,mk->pmi", J, Phi, v)            # (P, 2, 12) complex
    Q = JPv / wdiag[None, None, :]
    PQ = np.einsum("pij,pmj->pmi", Pi, Q)
    kap = np.einsum("p,pm->m", w, np.sum(np.abs(PQ) ** 2, axis=2)) / 4.0
    geo.update(Q=Q, kappa=(float(kap[0]), float(kap[1])), kappa_exact=float(kap[0] + kap[1]))
    return geo


def shape_geometry(geo, inp, keep_detail=False):
    pts, n_turn, detail = shape_points(geo["X"], geo["Phi"], geo["v"], inp["masses"], inp["ell"])
    if pts.shape[0] == 0:
        # case 15; decided by the caller after both clouds
        return dict(n_turn=n_turn, n_shape=0, hull=None, hull_ang=None, h1max=None, h2max=None)
    V, ang = upper_hull(pts[:, 0], pts[:, 1])
    out = dict(n_turn=n_turn, n_shape=int(pts.shape[0]), hull=V, hull_ang=ang,
               h1max=float(pts[:, 0].max()), h2max=float(pts[:, 1].max()))
    if keep_detail:
        out["detail"] = detail
        out["points"] = pts
    return out


# ----------------------------------------------------------------------------
# One cloud: steps R4-6, R4-8, R4-9 (points 4, 5), R4-10, R4-12
# ----------------------------------------------------------------------------
def mode_squares(geo, kind, seed, n_dir=N_DIR, chunk=64):
    """s_1, s_2 and the weight of every ray.  kind 'text': the generator of
    step R4-6 with the given seed.  kind 'own': numpy PCG64(seed), four
    normal numbers per ray in an orthonormal basis of the reduced normal
    space."""
    Pi, B, Q, w = geo["Pi"], geo["B"], geo["Q"], geo["w"]
    s = np.empty((N_PHASE, n_dir, 2))
    kk = np.arange(n_dir)
    rng = np.random.Generator(np.random.PCG64(seed)) if kind == "own" else None
    for g0 in range(0, N_PHASE, chunk):
        g1 = min(g0 + chunk, N_PHASE)
        if kind == "text":
            _, _, u = uniform_numbers(seed, np.arange(g0, g1), kk)
            n = normal_numbers(u)
            y = np.matmul(n, np.transpose(Pi[g0:g1], (0, 2, 1)))        # y = Pi n
        else:
            c4 = rng.standard_normal((g1 - g0, n_dir, 4))
            y = np.matmul(c4, np.transpose(B[g0:g1], (0, 2, 1)))        # y = B c
        ny = np.sqrt(np.sum(y * y, axis=2))
        if not np.all(np.isfinite(ny)) or np.any(ny == 0.0):
            raise Abstain(9, "the projection of a ray has the length 0")
        yh = y / ny[:, :, None]
        amp = np.matmul(yh.astype(complex), np.transpose(Q[g0:g1], (0, 2, 1)))   # (P, D, 2)
        s[g0:g1] = amp.real ** 2 + amp.imag ** 2
    if not np.all(np.isfinite(s)):
        raise Abstain(9, "a mode square is not finite")
    wr = np.repeat(w / n_dir, n_dir)
    return s[:, :, 0].ravel(), s[:, :, 1].ravel(), wr


def ray_levels(a1, a2, lines, fractions, counted, chunk=1 << 16):
    """Level of every ray and the index (in the full list) of the line that
    gives it (the first in the list on a tie)."""
    idx = [i for i, ln in enumerate(lines) if counted(ln)]
    n = a1.shape[0]
    if not idx:
        return np.full(n, -np.inf), np.full(n, -1, dtype=np.int64)
    g1 = np.array([lines[i]["g1"] for i in idx])
    g2 = np.array([lines[i]["g2"] for i in idx])
    fr = np.array([fractions[lines[i]["order"]] for i in idx])
    idx = np.array(idx)
    lev = np.empty(n)
    arg = np.empty(n, dtype=np.int64)
    for i0 in range(0, n, chunk):
        i1 = min(i0 + chunk, n)
        val = (g1[None, :] * a1[i0:i1, None] + g2[None, :] * a2[i0:i1, None]) / fr[None, :]
        am = np.argmax(val, axis=1)
        lev[i0:i1] = val[np.arange(i1 - i0), am]
        arg[i0:i1] = idx[am]
    return lev, arg


def carrier(lev, arg, wr, lam45, lam55, lines):
    band = (lev >= lam55) & (lev <= lam45)
    if not np.any(band) or len(lines) == 0:
        return None
    wl = np.bincount(arg[band], weights=wr[band], minlength=len(lines))
    i = int(np.argmax(wl))
    return dict(line=lines[i], share=float(wl[i] / wl.sum()))


def cloud_values(rays, shp, inp, lines, role="registered", keep=False):
    """Steps R4-8 to R4-10 and R4-12 for the rays (s_1, s_2, weight) of one
    cloud.  role "registered": the cloud with seed 1 (also used for the cloud
    of own directions, which stands in its place); every flag is formed, and
    an E_perp that is not a positive finite number at one of the three shares
    is case 16.  role "second": the cloud with seed 2; the flags and the
    carriers of step R4-12 are not formed [A1.18], and without E_perp the two
    base radii are returned and E_perp, P_R, P_V and the two flags "the cap is
    the smaller radius" have no value [A1.24] (out["cloud_case"] is then 16)."""
    s1, s2, wr = rays
    second = (role == "second")
    sig, A_u = inp["sigma"], inp["A_u"]
    a1 = 2.0 * math.pi * sig[0] * s1 / A_u
    a2 = 2.0 * math.pi * sig[1] * s2 / A_u
    out = dict(mean_s1=float(np.sum(wr * s1) / np.sum(wr)), mean_s2=float(np.sum(wr * s2) / np.sum(wr)))
    E = excursions(s1, s2, shp["hull"], shp["hull_ang"])
    E_lv = level_rule(E, wr)
    e_ok = all(math.isfinite(x) and x > 0 for x in E_lv)
    if not e_ok and not second:
        raise Abstain(16, "E_perp is not a positive finite number at a share")
    if e_ok:
        out["E_perp"], out["E_perp_045"], out["E_perp_055"] = E_lv
        caps = [CAP_CONSTANT / x for x in E_lv]
        out["cap"] = caps[0]
    else:
        out["cloud_case"] = 16
    wtot = float(np.sum(wr))
    forms = (("R", FRACTION_R, lambda ln: True),
             ("V", FRACTION_V, lambda ln: ln["cls"] != "sign-definite"))
    for name, fr, counted in forms:
        lev, arg = ray_levels(a1, a2, lines, fr, counted)
        if second:
            lam = level_rule(lev, wr, shares=SHARES[:1])
        else:
            lam = level_rule(lev, wr)
        base = [x ** -0.5 if x > 0 else math.inf for x in lam]
        out["lambda_" + name] = lam[0]
        out["base_" + name] = base[0]
        out["flag_noline_" + name] = 1 if math.isinf(base[0]) else 0
        out["posweight_" + name] = float(np.sum(wr[lev > 0]) / wtot)
        if e_ok:
            P = [min(b, c) for b, c in zip(base, caps)]
            out["P_" + name] = P[0]
            out["flag_cap_" + name] = 1 if caps[0] < base[0] else 0
        if not second:
            out["lambda_%s_045" % name], out["lambda_%s_055" % name] = lam[1], lam[2]
            out["P_%s_045" % name], out["P_%s_055" % name] = P[1], P[2]
            out["ratio_" + name] = P[2] / P[1]
            out["flag_ill_" + name] = 1 if P[2] / P[1] > ILL_FACTOR else 0
            car = carrier(lev, arg, wr, lam[1], lam[2], lines)
            if car is None or math.isinf(base[0]):
                out["carrier_" + name] = ""
                out["carrier_class_" + name] = ""
                out["carrier_share_" + name] = None
                if name == "R":
                    out["flag_signdef_carrier"] = None
            else:
                ln = car["line"]
                out["carrier_" + name] = "%d,%d,%d" % (ln["k1"], ln["k2"], ln["n"])
                out["carrier_class_" + name] = ln["cls"]
                out["carrier_share_" + name] = car["share"]
                if name == "R":
                    out["flag_signdef_carrier"] = 1 if ln["cls"] == "sign-definite" else 0
        if keep:
            out["lev_" + name] = lev
            out["arg_" + name] = arg
    if keep:
        out.update(s1=s1, s2=s2, wr=wr, E=E, a1=a1, a2=a2)
    return out


def cloud(geo, shp, inp, lines, kind, seed, n_dir=N_DIR, keep=False, role="registered"):
    """The rays of one cloud (step R4-6) and its values, in one call."""
    return cloud_values(mode_squares(geo, kind, seed, n_dir), shp, inp, lines, role, keep)


# ----------------------------------------------------------------------------
# The check on K of section 2.1 (reported only; not used by the prediction)
# ----------------------------------------------------------------------------
def k_from_text(inp):
    masses, x0, T, ell, u = inp["masses"], inp["x0"], inp["T"], inp["ell"], inp["u"]
    times = np.array([0.0] + [T / k for k in (6, 5, 4, 3, 2)])
    Xs, _ = integrate_states(masses, x0, times)
    sc = np.concatenate([np.full(6, 1.0 / ell), np.full(6, 1.0 / u)])
    z0 = (x0 * sc).reshape(6, 2)
    found = 1
    for row, k in zip(Xs[1:], (6, 5, 4, 3, 2)):
        z = (row * sc).reshape(6, 2)
        cr = float(np.sum(z0[:, 0] * z[:, 1] - z0[:, 1] * z[:, 0]))
        dt = float(np.sum(z0[:, 0] * z[:, 0] + z0[:, 1] * z[:, 1]))
        al = math.atan2(cr, dt)                       # least-squares angle
        c, s = math.cos(-al), math.sin(-al)
        back = np.stack([c * z[:, 0] - s * z[:, 1], s * z[:, 0] + c * z[:, 1]], axis=1)
        if float(np.max(np.abs(back - z0))) <= 1e-4:
            found = k
            break
    return found


# ----------------------------------------------------------------------------
# One orbit
# ----------------------------------------------------------------------------
CLOUDS = (("s1", "text", SEED_FIRST), ("s2", "text", SEED_SECOND), ("own", "own", OWN_SEED))

CLOUD_COLS = ["rho_geo", "rho_res", "E_perp", "cap", "P_R", "P_V",
              "flag_cap_R", "flag_cap_V", "flag_noline_R", "flag_noline_V",
              "lambda_R", "lambda_R_045", "lambda_R_055",
              "lambda_V", "lambda_V_045", "lambda_V_055",
              "E_perp_045", "E_perp_055",
              "P_R_045", "P_R_055", "ratio_R", "flag_ill_R",
              "P_V_045", "P_V_055", "ratio_V", "flag_ill_V",
              "carrier_R", "carrier_class_R", "carrier_share_R", "flag_signdef_carrier",
              "carrier_V", "carrier_class_V", "carrier_share_V",
              "posweight_R", "posweight_V", "mean_s1", "mean_s2", "cloud_case"]

ORBIT_COLS = ["id", "status", "case", "note", "K", "m_1", "m_2", "K_text_check", "period",
              "eig_miss", "krein_map_1", "krein_map_2", "flag_krein_differs",
              "sv_ratio_min", "sum_g_phases", "n_lines", "n_lines_signdef", "n_on_line",
              "turning_points", "flag_turning_above_8", "shape_points", "hull_vertices",
              "h1_max", "h2_max",
              "kappa_1", "kappa_2", "kappa_exact", "rho_S2", "S2_k1", "S2_k2", "S2_n0", "S2_mode"]

TIME_COLS = ["revolutions", "close_approaches", "steps_fine", "steps_flow",
             "cpu_integration", "cpu_geometry", "cpu_s1", "cpu_s2", "cpu_own", "cpu_total"]


def columns():
    cols = list(ORBIT_COLS)
    for tag, _, _ in CLOUDS:
        cols += ["%s_%s" % (c, tag) for c in CLOUD_COLS]
    return cols + TIME_COLS


def _k_check(inp):
    """[A1.7]: the check on K is no part of the prediction; whatever happens
    in it changes no radius and no status."""
    try:
        return k_from_text(inp)
    except Exception:
        return None


def predict(row, clouds=CLOUDS, with_k_check=True, keep=False):
    """The whole prediction for one preparation row.  Returns a dict with the
    columns of the output table (and, with keep, the working arrays).

    Where each case is decided [A1.19], [A1.20]: 1 and 2 before anything is
    integrated; an error of the integration or of the linear algebra (case 24)
    or case 6 where it is raised; the abstention of [A1.23]; case 4; case 8;
    case 3 after kappa_exact, rho_S2 and the shape points are formed; case 9
    after the rays of the registered cloud; 10, 15 and 16 after the rays of
    both text clouds.  The cloud of own directions is no part of the text: it
    is formed last and changes no status."""
    t_start = time.process_time()
    res = {c: None for c in columns()}
    res["id"] = row.get("id")
    res["status"] = "abstain"
    work = {}
    try:
        # twist.status is not read (section 2.1, [A1.5]): the caller decides
        # whether the prediction is asked for.
        inp = read_inputs(row)                                   # cases 1, 2
        res["period"] = inp["T"]
        Km = read_K_m(row)                                       # case 3 (decided below)
        if Km is not None:
            res["K"], res["m_1"], res["m_2"] = Km[0], Km[1][0], Km[1][1]
        t0 = time.process_time()
        geo = geometry(inp)                      # cases 24, 6, [A1.23], 4, 8
        res["cpu_integration"] = geo["cpu_int"]
        ph = geo["phase_info"]
        res.update(eig_miss=geo["eig_miss"], krein_map_1=geo["krein_map"][0],
                   krein_map_2=geo["krein_map"][1],
                   flag_krein_differs=0 if list(geo["krein_map"]) == list(inp["sigma"]) else 1,
                   sv_ratio_min=geo["sv_ratio"], sum_g_phases=geo["gsum"],
                   kappa_1=geo["kappa"][0], kappa_2=geo["kappa"][1],
                   kappa_exact=geo["kappa_exact"], revolutions=ph["revolutions"],
                   close_approaches=ph["close_approaches"],
                   steps_fine=ph["steps_fine"], steps_flow=geo["steps_flow"])
        r2, best = rho_s2(inp["omega"], inp["sigma"], inp["tau"], geo["kappa_exact"])  # case 23
        res["rho_S2"] = r2
        if best is not None:
            res["S2_k1"], res["S2_k2"], res["S2_n0"], res["S2_mode"] = best[1:5]
        shp = shape_geometry(geo, inp, keep_detail=keep)          # case 15 is decided below
        res.update(turning_points=shp["n_turn"],
                   flag_turning_above_8=1 if shp["n_turn"] > TURNING_REPORT else 0,
                   shape_points=shp["n_shape"],
                   hull_vertices=int(shp["hull"].shape[0]) if shp["hull"] is not None else None,
                   h1_max=shp["h1max"], h2_max=shp["h2max"])
        if with_k_check:
            res["K_text_check"] = _k_check(inp)
        if Km is None:
            raise Abstain(3, "K and m have no agreed whole-number value")
        K, m = Km
        lines, on_line = resonance_lines(inp["omega"], K, m, inp["sigma"], inp["tau"], inp["A_u"])
        res["n_lines"] = len(lines)
        res["n_lines_signdef"] = sum(1 for ln in lines if ln["cls"] == "sign-definite")
        res["n_on_line"] = on_line
        res["cpu_geometry"] = time.process_time() - t0 - res["cpu_integration"]
        if keep:
            work.update(inp=inp, geo=geo, shp=shp, lines=lines)
        text_clouds = [c for c in clouds if c[1] == "text"]
        own_clouds = [c for c in clouds if c[1] != "text"]
        cpu = {tag: 0.0 for tag, _, _ in clouds}
        # the rays of the text clouds, the registered cloud first
        rays = {}
        for n, (tag, kind, seed) in enumerate(text_clouds):
            tc = time.process_time()
            try:
                rays[tag] = mode_squares(geo, kind, seed)
            except Abstain as ab:
                cpu[tag] += time.process_time() - tc
                res["cpu_" + tag] = cpu[tag]
                res["cloud_case_" + tag] = ab.case
                if n == 0:
                    raise                                        # case 9: both forms abstain
                continue                                         # case 22: no radius of this cloud
            cpu[tag] += time.process_time() - tc
        if on_line:
            raise Abstain(10, "k . omega equals an admitted whole number exactly")
        if shp["n_shape"] == 0:
            raise Abstain(15, "every phase is a turning point, or there is no shape point")
        values = {}
        for n, (tag, kind, seed) in enumerate(text_clouds):
            if tag not in rays:
                continue
            tc = time.process_time()
            try:
                values[tag] = cloud_values(rays.pop(tag), shp, inp, lines,
                                           "registered" if n == 0 else "second", keep)
            finally:
                cpu[tag] += time.process_time() - tc
                res["cpu_" + tag] = cpu[tag]                     # case 16 of the registered cloud is raised here
        for tag, kind, seed in own_clouds:
            # the cloud of own directions: an abstention or an error here leaves
            # the status and every number of the text clouds as they are
            tc = time.process_time()
            try:
                values[tag] = cloud(geo, shp, inp, lines, kind, seed, keep=keep)
            except Abstain as ab:
                res["cloud_case_" + tag] = ab.case
            except Exception:
                res["cloud_case_" + tag] = 24
            cpu[tag] += time.process_time() - tc
            res["cpu_" + tag] = cpu[tag]
        for tag, c in values.items():
            c["rho_geo"] = c.pop("base_R")
            c["rho_res"] = c.pop("base_V")
            for col in CLOUD_COLS:
                if col in c:
                    res["%s_%s" % (col, tag)] = c[col]
            if keep:
                work["cloud_" + tag] = c
        res["status"] = "radius"
    except Abstain as ab:
        res["status"] = "abstain"
        res["case"] = ab.case
        res["note"] = ab.why
        res.update(getattr(ab, "info", {}))
    except Exception as e:                                       # cases 6, 24
        # "prediction failed" is not an abstention and returns no result
        # [A1.20]: the row keeps its id, the status, the case and the note
        msg = "%s: %s" % (type(e).__name__, e)
        rid = res["id"]
        res = {c: None for c in columns()}
        res["id"] = rid
        res["status"] = "failed"
        res["case"] = 6 if msg.find("case 6") >= 0 else 24
        res["note"] = msg
    finally:
        res["cpu_total"] = time.process_time() - t_start
    if keep:
        res["_work"] = work
    return res


# ----------------------------------------------------------------------------
# Command line
# ----------------------------------------------------------------------------
def fmt(x):
    if x is None:
        return ""
    if isinstance(x, (bool, np.bool_)):
        return "1" if x else "0"
    if isinstance(x, (int, np.integer)):
        return str(int(x))
    if isinstance(x, (float, np.floating)):
        return repr(float(x))
    return str(x)


def _init_worker():
    get_integrators()


def _job(args):
    row, with_k = args
    return predict(row, with_k_check=with_k)


EXIT_OK = 0          # the table is written, one row per input line
EXIT_ERROR = 1       # an unexpected error; no table under the name of --output
EXIT_USAGE = 2       # wrong command line (set by argparse)
EXIT_INPUT = 3       # the input cannot be read, or a line is not a JSON object


def read_rows(path, first=0, count=None):
    """The lines of the input that are not empty, each parsed as one JSON
    object.  Raises ValueError with the number of the line otherwise."""
    rows = []
    with open(path) as fh:
        for no, ln in enumerate(fh, 1):
            if not ln.strip():
                continue
            try:
                o = json.loads(ln)
            except (ValueError, RecursionError) as e:
                raise ValueError("line %d of %s is not JSON: %s" % (no, path, e))
            if not isinstance(o, dict):
                raise ValueError("line %d of %s is not a JSON object" % (no, path))
            rows.append(o)
    return rows[first:] if count is None else rows[first:first + count]


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--input", required=True, help="JSONL of preparation rows (with K and m)")
    ap.add_argument("--output", required=True, help="CSV, one row per orbit")
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--first", type=int, default=0, help="first line to read (0-based)")
    ap.add_argument("--count", type=int, default=None, help="number of lines to read")
    ap.add_argument("--no-k-check", action="store_true")
    ap.add_argument("--no-timing", action="store_true",
                    help="leave the cpu columns empty (the file is then the same on every run)")
    ap.add_argument("--version", action="version", version=VERSION)
    a = ap.parse_args(argv)
    sys.stderr.write("%s\n" % VERSION)
    try:
        rows = read_rows(a.input, a.first, a.count)
    except (OSError, ValueError) as e:
        sys.stderr.write("input error: %s\n" % e)
        return EXIT_INPUT
    jobs = [(row, not a.no_k_check) for row in rows]
    cols = columns()
    t0 = time.time()
    tmp = a.output + ".part"
    counts = {}
    with open(tmp, "w", newline="") as fo:
        wr = csv.writer(fo, lineterminator="\n")
        wr.writerow(cols)

        def emit(i, r):
            if a.no_timing:
                for c in TIME_COLS:
                    if c.startswith("cpu_"):
                        r[c] = None
            wr.writerow([fmt(r[c]) for c in cols])
            fo.flush()
            counts[r["status"]] = counts.get(r["status"], 0) + 1
            sys.stderr.write("%d/%d %s %s case=%s cpu=%s wall=%.0f\n" % (
                i + 1, len(jobs), r["id"], r["status"], fmt(r["case"]),
                fmt(r["cpu_total"])[:6], time.time() - t0))
            sys.stderr.flush()

        if a.workers <= 1 or len(jobs) == 0:
            for i, jb in enumerate(jobs):
                emit(i, _job(jb))
        else:
            # a pool that raises an error when a worker process dies (a plain
            # multiprocessing.Pool would wait without end)
            import multiprocessing as mp
            from concurrent.futures import ProcessPoolExecutor
            ctx = mp.get_context("spawn")
            with ProcessPoolExecutor(a.workers, mp_context=ctx, initializer=_init_worker) as pool:
                for i, r in enumerate(pool.map(_job, jobs, chunksize=1)):
                    emit(i, r)
    os.replace(tmp, a.output)
    sys.stderr.write("done: %d rows; radius %d, abstain %d, failed %d; wall %.0f s\n" % (
        len(jobs), counts.get("radius", 0), counts.get("abstain", 0), counts.get("failed", 0),
        time.time() - t0))
    return EXIT_OK


if __name__ == "__main__":
    sys.exit(main())
