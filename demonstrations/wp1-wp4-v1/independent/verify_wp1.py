#!/usr/bin/env python
"""Independent check of the project's WP1 data and propagators.

What is tested (the exact claims are in validation-external/wp1-*/reports/*_record.json):
  A  400 pinned NASA/JPL periodic orbits of the circular restricted problem (CR3BP)
  B  159 natively generated Earth-Moon planar Lyapunov orbits
  C  169 natively generated planar periodic orbits of the Newtonian three-body problem
  P  two of the project's own propagators, as objects under test
What is not tested is listed in NOT_TESTED below and in the output.

How: the reference is a Taylor-series integrator written here from the equations of
motion.  It carries tangent vectors through the same recurrences, so it also returns
the monodromy matrix without any hand-written variational equations, and it runs
unchanged in float64 (batched over orbits) or in 34-digit arithmetic.  It is first
tested against closed-form solutions and SciPy DOP853 (group S).  SciPy DOP853 and
REBOUND IAS15 serve as further cross-checks.  No project code is imported except inside
the functions named production_*, where it is the thing being tested.

Pass criteria are in CRITERIA below.  A first set was written before the first run.
Several were changed or added after results were seen: every such change is listed in
CRITERIA_CHANGES.  A check carries "criterion_post_hoc": true if it was added, if its
criterion or the rule it judges by was changed, or (C12) if only its method was changed
after a failure.  A5 is not flagged: its first criterion, all 400 labels, is in force.

Two checks fail in every correct run, so the script ends with exit code 1.  They are real
defects of the labels in the pinned corpus, described in KNOWN_FAILURES; they count as
failures.  "unexpected_failures" in the output lists all others and should be empty.

The parts run in separate worker processes, each with a time limit.  The output file is
always written; a check that did not finish is recorded there as failed.
"""
import argparse
import json
import math
import multiprocessing
import os
import re
import sys
import time
import traceback
from collections import Counter
from fractions import Fraction
from multiprocessing.connection import wait
from pathlib import Path
from types import SimpleNamespace

sys.dont_write_bytecode = True  # leave the repository untouched
for _v in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "MKL_NUM_THREADS",
):
    os.environ.setdefault(_v, "1")  # must be set before NumPy is imported

import mpmath as mp
import numpy as np
import pyarrow.parquet as pq
from scipy.integrate import solve_ivp
from scipy.interpolate import CubicSpline
from scipy.optimize import brentq

try:
    import gmpy2  # the same 34-digit arithmetic, about five times faster than mpmath
except ImportError:
    gmpy2 = None

CRITERIA = {
    # Integrator self-tests against exact solutions
    "exact_solution_error": 1e-11,
    "own_equations_vs_dop853": 1e-10,
    # CR3BP.  JPL states carry a corrector residual of about 1e-12 and 1e-16 rounding;
    # an unstable orbit multiplies it by up to ||M|| (2-norm of the monodromy matrix).
    "cr3bp_closure_over_M": 1e-11,
    "cr3bp_closure_floor": 1e-9,  # always acceptable; 0.4 m in the Earth-Moon system
    "cr3bp_closure_abs": 1e-6,
    "jacobi_vs_catalogue": 1e-12,
    "jacobi_drift": 1e-11,
    "stability_rel_median": 1e-8,
    "stability_rel_p95": 1e-4,  # the project's own gate
    "stability_rel_max": 5e-3,  # the project's own gate
    "stability_outliers": 4,  # orbits with a relative index error above stability_rel_p95
    "native_stability_rel_max": 1e-4,
    "regime_edge_tolerance": 1e-4,  # the project's own classification tolerance (A5c only)
    "regime_disagreements": 6,  # A5c only; A5 itself allows none
    "same_orbit": 1e-6,  # two rows closer than this in every state component and the period
    "branch_disagreements": 20,  # A13a only; A13 itself allows none
    "det_minus_1": 1e-6,
    "symplectic_over_M2": 1e-12,
    # Native Lyapunov catalogue: 1e-8 is the project's own closure gate
    "native_closure": 1e-8,
    "native_vs_jpl_curve": 1e-7,
    # Newtonian family: 2e-8 is the project's own closure gate
    "n3bp_closure": 2e-8,
    "n3bp_drift": 1e-11,
    "integrators_agree": 1e-8,
    "published_parameters": 1e-9,
    "mp_vs_float": 1e-9,
    "second_difference_scaling": (3.5, 4.5),
    "jacobian_sigma_min": 1e-3,
    "regenerated_parameters": 1e-9,
    # Production propagators: the project's own oracle gates (p95, max)
    "production_p95": 1e-9,
    "production_max": 1e-7,
    "production_n3bp": 2e-8,
}
CRITERIA_CHANGES = [
    # changes made after the first run
    "A2/A7: the first version allowed closure up to 1e-11*||M|| with no floor, and 391/400 orbits passed. The 9 others "
    "are halo orbits with a stable start (||M|| about 5 to 30) that pass very close to the secondary half a period later. Their "
    "closure errors, 2.6e-11 to 8.2e-10, are the same in 34-digit arithmetic, so they are residual in the published data. "
    "A floor of 1e-9 was added; the absolute limit 1e-6 is unchanged. (An intermediate version normalised by half-period "
    "transition matrices instead; it was dropped because the negative controls showed it was too lenient: 384/400 in A8, 398/400 in A10.)",
    "A4: the maximum relative index error was first set to 1e-4 and failed (1.8e-3, 4 orbits above 1e-4). These orbits start "
    "1e-4 to 3.4e-3 length units from the secondary with ||M|| of 1e8 to 1e9, so the published start state does not fix the index to "
    "better than about 1e-3. The limit was set to the project's own gate 5e-3. The index is now also computed from two half-period "
    "matrices, at the better-conditioned of the two axis crossings, instead of from one full-period matrix.",
    "A5b was added after the A4 failure. Its first form integrated the catalogue start state in 34-digit arithmetic and expected JPL's index; "
    "it failed: for the worst orbit it gave 72.6206, against 72.5948 in float64 and 72.7275 from JPL. The present form re-corrects the 4 "
    "worst orbits at the opposite, well-conditioned crossing, keeping JPL's period. Its limits 1e-3 and 1e-6 were set after a trial of that "
    "method. The remaining difference from JPL, up to 2.4e-4, would still miss the original 1e-4 and is not explained.",
    "A6: the first version failed twice. The symplectic form had the wrong sign (this script's own mistake, scaled defect 1.1). Separately, the "
    "determinant limit 1e-6 was missed (5.3e-6) on full-period matrices with ||M|| up to 1e9. The check now uses the two half-period "
    "transition matrices, which are better conditioned, and passes there; the limits are unchanged.",
    "A7: the sample was first the 6 orbits with the largest ||M|| plus 6 evenly spread ones, and passed. It became the 4 largest ||M||, the 3 "
    "worst in closure/||M|| and 5 evenly spread, so that 3 of the 9 orbits which had failed A2 are included.",
    "A8: the control first changed vy by a relative 1e-6 and 397/400 were rejected; three orbits have tiny vy, so the "
    "change was below the allowed closure. It is now an absolute change of 1e-6.",
    "C11: the first limit on second differences (1e-3, guessed) was missed at 1.05e-3. It is replaced by a test that does not "
    "need a guessed size: for a smooth sheet, doubling the grid step multiplies second differences by about 4.",
    "C12: three earlier step schedules of this script's own continuation diverged (first mass step too large, or too few corrector "
    "sweeps; the first run crashed with 'too many Taylor steps'). It now starts with a small mass step, extrapolates and uses at least "
    "3 sweeps; the pass limit is unchanged.",
    # changes made after an independent review of this script; all outcomes except S3 were known by then
    "A5: first required all 400 regime labels, and 394 matched. A second version excused any mismatch whose published index lay within 1e-4 of a "
    "bin edge and passed; the review showed it also passed with all 80 'marginal' labels replaced by 'strongly_unstable'. The first "
    "criterion is restored, so A5 fails. A5a, A5c and A5d are new: A5a compares the labels with bins of JPL's published index, "
    "A5c bounds the disagreements (at most 6, neighbouring bins, both indices within 1e-4 of the shared edge), A5d swaps labels.",
    "A4: a limit on the 95th percentile was added, 1e-4 as in the project's own gate; the observed value was already known (6.1e-7).",
    "A5b: the claim said the differences come from rounding of the start state. It now says 'most of the difference', and a condition was "
    "added that re-correction removes more than half of it for each orbit (known to hold).",
    "A11: judged as at first, against 1e-4 per orbit. That is stricter than the A4 maximum, so the count at 5e-3 is now shown too (287/308 = 93%, "
    "which would miss the 95% asked for) and the perturbed set must also fail the A4 criterion as a whole.",
    "A3/C3: conservation was tested only at the end of the period; four interior times were added, limits unchanged.",
    "B3: the stored label is now compared with all four bins; before, only 'strongly_unstable' or not. All 159 passed both ways.",
    "B5: the smaller of the two mismatches (L1, L2) is now tested; before, the larger one was reported as 'smallest'.",
    "All checks: NaN or infinity now fails a check, and does not count as a rejection in a negative control. Before, Python's max() could hide "
    "a NaN, and A5b passed when its 34-digit index was forced to NaN. S4 tests this. S3 (own equations against SciPy DOP853 at mu > 0) is new; its limit was set before its first run.",
    # changes made after a second independent review; 43 of 44 checks passed before (A5 failed)
    "A1: claimed 'no duplicates' but compared only the catalogue IDs; the review copied one orbit onto another row and A1 passed. It now also requires that "
    "no two rows have the same mass ratio, state and period, and that no two rows with the same labels are the same orbit within 1e-6. The outcome was known: "
    "400 different rows, but only 380 different orbits, because 20 rows labelled S repeat rows labelled N. The claim therefore no longer says 'no duplicates'; see A13.",
    "A12, A13, A13a, A14 are new. No check had read the L-point and branch labels. The geometric rules of A12 and A13 were written after a look at the data, "
    "and their outcomes were known: 400/400 L-point labels are right (A12), 300/320 branch labels are right, so A13 fails. The limit 1e-5 on |y| in A12 was set with 3.8e-6 seen. A13a bounds that failure "
    "(at most 20 rows, the number seen). A14 compares every row with the pinned JPL file it was taken from (known to pass).",
    "A4: at most 4 orbits may now exceed 1e-4, the number seen. Before, up to about 4% of the corpus could be wrong by 2e-4 without a failure; the review showed "
    "this with 10 orbits. Smaller changes of the published index in the corpus are now caught by A14, which allows none.",
    "A9, A10, C12: now flagged as post-hoc. A9 and A10 judge by the closure rule of A2, whose floor 1e-9 was added after the first run. For C12 only the method "
    "had changed. Nothing else changed in these three.",
]
POST_HOC = set(
    "S3 S4 A1 A2 A3 A4 A5a A5b A5c A5d A6 A7 A8 A9 A10 A11 A12 A13 A13a A14 B3 B5 C3 C11 C12".split()
)

# failing check: (what is wrong, the check that bounds it).  Excused from "unexpected_failures" only if that check passes.
KNOWN_FAILURES = {
    "A5": (
        "Six corpus orbits are labelled weakly_unstable but are linearly stable: the label follows noise in JPL's published index.",
        "A5c",
    ),
    "A13": (
        "The 20 Saturn-Titan L1 halo rows labelled S (southern) are northern orbits and repeat the 20 rows labelled N. "
        "The pinned JPL file already has the same orbits under both labels.",
        "A13a",
    ),
}

NOT_TESTED = [
    "Everything here is finite-precision evidence over one period. It is not a proof that periodic orbits exist and says nothing about long-term stability.",
    "Of the project's code, only IAS15Integrator (CR3BP) and propagate_dop853 (Newtonian) are run, and only their final states are compared (P1, P2). "
    "The project's own gate also compares intermediate checkpoints.",
    "Not run: the project's high-precision heyoka tier, its STM/Floquet code, its reversibility test, its differential corrector, the Lyapunov and Newtonian "
    "catalogue generators, and the output-schema and lock machinery. A4 and B3 test the published and the stored index values, not that code; "
    "group B tests the catalogue file, not its generation from analytic seeds.",
    "A14 compares the corpus with the JPL files pinned in the repository, not with JPL itself; fetch_check_wp1.py does that for one family. "
    "An error in a published index is found by A4 only above 1e-4 (relative). The L-point and branch labels are tested by geometry (A12, A13), "
    "not by following the families from the L-points.",
    "The project's figure-eight and Lagrange cases (WP1Q-N3BP-v1) and its Linux parity run are not repeated.",
    "34-digit arithmetic covers 12 of the 400 JPL orbits (plus 4 re-corrected ones) and 3 of the 169 Newtonian members; REBOUND covers 13 members.",
    "Smoothness and connectedness of the Newtonian family are sampled on the mass grid, not proven between grid points. C12 starts from the same published "
    "root as the project, so it is not an independent discovery of the orbit.",
    "Only planar linear stability of the Newtonian family is tested, as in the project's claim.",
]

ROT = -1.5  # exponent in |r|^2 -> |r|^-3 (Newtonian gravity)


# ------------------------------------------------------------------ Taylor engine
# A series is an array [order, row, orbit]; row 0 is the value, rows 1.. are tangents.
def mul(f, g, k, w=None):
    """Order-k coefficient of the product f*g (Leibniz rule), with tangents."""
    F, G = f[: k + 1], g[k::-1]
    if w is not None:
        F = F * w[:, None, None]
    out = np.empty(F.shape[1:], dtype=F.dtype)
    out[0] = (F[:, 0] * G[:, 0]).sum(0)
    if F.shape[1] > 1:
        out[1:] = np.einsum("jn,jdn->dn", F[:, 0], G[:, 1:]) + np.einsum(
            "jdn,jn->dn", F[:, 1:], G[:, 0]
        )
    return out


def powr(s, u, k, alpha):
    """Order-k coefficient of u = s**alpha, from s u' = alpha s' u."""
    if k == 0:
        out = np.empty_like(s[0])
        out[0] = s[0, 0] ** alpha
        out[1:] = alpha * out[0] / s[0, 0] * s[0, 1:]
        return out
    j = np.arange(k + 1)
    w = alpha * j - (k - j)
    w[0] = 0
    R = mul(s, u, k, w)
    out = np.empty_like(R)
    out[0] = R[0] / s[0, 0] / k
    out[1:] = (R[1:] / k - out[0] * s[0, 1:]) / s[0, 0]
    return out


def series_cr3bp(y, mu, K, coriolis=2):
    """Taylor coefficients of the rotating-frame CR3BP; y = [6, row, orbit]."""
    X = np.zeros((K + 1,) + y.shape, dtype=y.dtype)
    X[0] = y
    shape = (K + 1,) + y.shape[1:]
    a, b, s1, s2, u1, u2, g, h = (np.zeros(shape, dtype=y.dtype) for _ in range(8))
    for k in range(K):
        a[k] = X[k, 0]
        b[k] = X[k, 0]
        if k == 0:
            a[0, 0] = a[0, 0] + mu
            b[0, 0] = b[0, 0] - 1 + mu
        yz = mul(X[:, 1], X[:, 1], k) + mul(X[:, 2], X[:, 2], k)
        s1[k] = mul(a, a, k) + yz
        s2[k] = mul(b, b, k) + yz
        u1[k] = powr(s1, u1, k, ROT)
        u2[k] = powr(s2, u2, k, ROT)
        g[k] = u1[k] * (1 - mu) + u2[k] * mu
        n = k + 1
        X[n, 0:3] = X[k, 3:6] / n
        X[n, 3] = (
            coriolis * X[k, 4] + X[k, 0] - mul(a, u1, k) * (1 - mu) - mul(b, u2, k) * mu
        ) / n
        X[n, 4] = (-coriolis * X[k, 3] + X[k, 1] - mul(X[:, 1], g, k)) / n
        X[n, 5] = -mul(X[:, 2], g, k) / n
    return X


PAIRS = ((0, 1), (0, 2), (1, 2))
FROM = np.array([3 * i + c for i, _ in PAIRS for c in range(3)])
TO = np.array([3 * j + c for _, j in PAIRS for c in range(3)])


def series_nbody(y, m, K, alpha=ROT):
    """Taylor coefficients of three point masses, G=1; y = [r1 r2 r3 v1 v2 v3], m = [3, orbit].

    The three pairs and three components are packed into the last axis: d = r_j - r_i has
    shape [order, row, pair*component*orbit], s = |d|^2 and u = s^alpha [order, row, pair*orbit].
    """
    row, n = y.shape[1:]
    X = np.zeros((K + 1,) + y.shape, dtype=y.dtype)
    X[0] = y
    d, u3 = (np.zeros((K + 1, row, 9 * n), dtype=y.dtype) for _ in range(2))
    s, u = (np.zeros((K + 1, row, 3 * n), dtype=y.dtype) for _ in range(2))
    for k in range(K):
        d[k] = (X[k, TO] - X[k, FROM]).transpose(1, 0, 2).reshape(row, -1)
        sq = mul(d, d, k).reshape(row, 3, 3, n)
        s[k] = (sq[:, :, 0] + sq[:, :, 1] + sq[:, :, 2]).reshape(row, -1)
        u[k] = powr(s, u, k, alpha)
        u3[k] = np.repeat(u[k].reshape(row, 3, n), 3, axis=1).reshape(row, -1)
        f = mul(d, u3, k).reshape(row, 3, 3, n)
        acc = np.zeros((9, row, n), dtype=y.dtype)
        for p, (i, j) in enumerate(PAIRS):
            g = f[:, p].transpose(1, 0, 2)
            acc[3 * i : 3 * i + 3] += g * m[j]
            acc[3 * j : 3 * j + 3] -= g * m[i]
        X[k + 1, :9] = X[k, 9:] / (k + 1)
        X[k + 1, 9:] = acc / (k + 1)
    return X


def taylor(series, y0, par, T, K=20, tangents=None, on_step=None):
    """Integrate a batch to times T.  y0 = [dim, orbit]; par has orbit as last axis.

    Step size: estimated radius of convergence / e^2, so the first neglected term is
    about e^(-2K) (4e-18 for K=20).  Returns the final states and, if tangents
    [dim, D, orbit] are given, their images under the linearised flow.  An orbit whose
    step size becomes NaN is stopped and returned as NaN.
    """
    D = 0 if tangents is None else tangents.shape[1]
    y = np.empty((y0.shape[0], 1 + D, y0.shape[1]), dtype=y0.dtype)
    y[:, 0] = y0
    if D:
        y[:, 1:] = tangents
    t = np.zeros_like(T)
    active = np.arange(len(T))
    for _ in range(20000):
        if len(active) == 0:
            break
        X = series(y[:, :, active], par[..., active], K)
        size = np.abs(X[:, :, 0]).max(axis=1)
        rho = np.minimum(
            *[(size[0] / size[j]) ** (type(size[0, 0])(1) / j) for j in (K - 1, K)]
        )
        left = T[active] - t[active]
        h = rho * math.exp(-2.0)
        last = (h >= left) | (h != h)
        h = np.where(h >= left, left, h)
        if on_step:
            on_step(X[:, :, 0], h, active)
        z = X[K]
        for j in range(K - 1, -1, -1):
            z = z * h + X[j]
        y[:, :, active] = z
        t[active] = t[active] + h
        active = active[~last]
    else:
        raise RuntimeError("too many Taylor steps")
    return (y[:, 0], y[:, 1:]) if D else y[:, 0]


def identity_tangents(dim, n):
    return np.repeat(np.eye(dim)[:, :, None], n, axis=2)


DIGITS = 34


def to_ext(a):
    """Exact conversion of float64 values to 34-digit numbers (gmpy2 if present, else mpmath)."""
    if gmpy2:
        gmpy2.get_context().precision = 116  # what mpmath uses for 34 digits
        number = lambda v: gmpy2.mpfr(float(v))
    else:
        mp.mp.dps = DIGITS
        number = lambda v: mp.mpf(float(v))
    out = np.empty(np.shape(a), dtype=object)
    for i, v in np.ndenumerate(a):
        out[i] = number(v)
    return out


def taylor_ext(series, y0, par, T, tangents=None):
    """The same integration for one orbit in 34-digit arithmetic (order 40)."""
    out = taylor(
        series,
        to_ext(y0)[:, None],
        to_ext(np.atleast_1d(par))[..., None],
        to_ext([T]),
        K=40,
        tangents=None if tangents is None else to_ext(tangents)[:, :, None],
    )
    return out[:, 0] if tangents is None else (out[0][:, 0], out[1][:, :, 0])


def ext_minus_float(f, y):
    """Difference of a 34-digit state and a float64 state, subtracted before rounding."""
    return (f - to_ext(y)).astype(float)


def top(*values):
    """Largest value.  Unlike Python's max(), returns NaN if any value is NaN."""
    return float(
        np.max(np.concatenate([np.ravel(np.asarray(v, dtype=float)) for v in values]))
    )


def low(*values):
    """Smallest value, NaN if any value is NaN."""
    return -top(*[-np.asarray(v, dtype=float) for v in values])


def beyond(values, limit):
    """Rejected by an upper limit.  NaN is not a rejection: a control must fail for the right reason."""
    return np.isfinite(values) & (np.asarray(values) > limit)


# ------------------------------------------------------------------- mathematics
def jacobi(y, mu):
    x, v = y[:3], y[3:]
    r1 = np.sqrt((x[0] + mu) ** 2 + x[1] ** 2 + x[2] ** 2)
    r2 = np.sqrt((x[0] - 1 + mu) ** 2 + x[1] ** 2 + x[2] ** 2)
    return x[0] ** 2 + x[1] ** 2 + 2 * (1 - mu) / r1 + 2 * mu / r2 - (v**2).sum(0)


def pair_sums(M, trivial):
    """s = lambda + 1/lambda for the two non-trivial reciprocal multiplier pairs.

    `trivial` multipliers equal 1 exactly by symmetry.  Traces of M and M^2 give the
    pair sums directly and avoid splitting the defective eigenvalue 1 numerically.
    """
    t1 = np.trace(M) - trivial
    t2 = np.trace(M @ M) - trivial + 4  # = s1^2 + s2^2
    disc = 2 * t2 - t1**2
    r = np.sqrt(complex(disc))
    return (t1 + r) / 2, (t1 - r) / 2, disc


def stability_index(M):
    """JPL's index (|lambda_max| + 1/|lambda_max|)/2 from a 6x6 CR3BP monodromy matrix."""
    index = [1.0]
    for s in pair_sums(M, 2)[:2]:
        a = abs((s + np.sqrt(s * s - 4)) / 2)
        index.append((a + 1 / a) / 2 if a > 0 else np.nan)
    return top(index)


def cr3bp_symplectic_defect(M):
    """||M^T W M - W|| / ||M||^2 with W the symplectic form in (r, v) coordinates."""
    W = np.zeros((6, 6))
    W[0, 1], W[1, 0] = -2, 2  # from p = (vx - y, vy + x, vz)
    W[:3, 3:], W[3:, :3] = np.eye(3), -np.eye(3)
    return np.linalg.norm(M.T @ W @ M - W, 2) / np.linalg.norm(M, 2) ** 2


def collinear_point(mu, which):
    """x coordinate where the rotating-frame force vanishes."""
    f = (
        lambda x: x
        - (1 - mu) * (x + mu) / abs(x + mu) ** 3
        - mu * (x - 1 + mu) / abs(x - 1 + mu) ** 3
    )
    b = 1 - mu
    return (
        brentq(f, 0.5, b - 1e-6, xtol=1e-16)
        if which == "L1"
        else brentq(f, b + 1e-6, 1.5, xtol=1e-16)
    )


def nbody_energy(y, m):
    r, v = y[:9].reshape(3, 3, -1), y[9:].reshape(3, 3, -1)
    e = 0.5 * (m[:, None] * v**2).sum((0, 1))
    for i, j in PAIRS:
        e = e - m[i] * m[j] / np.sqrt(((r[i] - r[j]) ** 2).sum(0))
    return e


def nbody_angular_momentum(y, m):
    r, v = y[:9].reshape(3, 3, -1), y[9:].reshape(3, 3, -1)
    return (m[:, None] * np.cross(r, v, axis=1)).sum(0)


def rhs_cr3bp(t, y, mu):
    """Ordinary CR3BP right-hand side for the SciPy cross-check."""
    x, yy, z, vx, vy, vz = y
    k1 = (1 - mu) / math.sqrt((x + mu) ** 2 + yy * yy + z * z) ** 3
    k2 = mu / math.sqrt((x - 1 + mu) ** 2 + yy * yy + z * z) ** 3
    return [
        vx,
        vy,
        vz,
        x + 2 * vy - k1 * (x + mu) - k2 * (x - 1 + mu),
        yy - 2 * vx - (k1 + k2) * yy,
        -(k1 + k2) * z,
    ]


def section_state(m, x1, v1, v2):
    """Published convention r1=(x1,0) r2=(1,0) r3=0, v_i along y, zero momentum; barycentred."""
    y = np.zeros((18, len(x1)))
    com = (m[0] * x1 + m[1]) / m.sum(0)
    y[0], y[3], y[6] = x1 - com, 1 - com, -com
    y[10], y[13], y[16] = v1, v2, -(m[0] * v1 + m[1] * v2) / m[2]
    return y


# ---- topology: free-group word of a planar collisionless periodic orbit
class Syzygies:
    """Record every collinear passage: which body is in the middle, and the orientation change."""

    def __init__(self, n, samples=24):
        self.tau = (np.arange(samples) + 0.5) / samples
        self.sign = [[] for _ in range(n)]
        self.middle = [[] for _ in range(n)]

    def __call__(self, X, h, active):
        for tau in self.tau:
            z = X[-1]
            for j in range(len(X) - 2, -1, -1):
                z = z * (h * tau) + X[j]
            r = z[:9].reshape(3, 3, -1)
            a, b = r[1] - r[0], r[2] - r[0]
            area = a[0] * b[1] - a[1] * b[0]
            cosines = []
            for i in range(3):
                p, q = r[(i + 1) % 3] - r[i], r[(i + 2) % 3] - r[i]
                cosines.append((p * q).sum(0) / np.sqrt((p**2).sum(0) * (q**2).sum(0)))
            mid = np.argmin(cosines, axis=0)
            for c, o in enumerate(active):
                self.sign[o].append(area[c] > 0)
                self.middle[o].append(int(mid[c]))

    def crossings(self, o):
        s, m = self.sign[o], self.middle[o]
        return [(m[i], 1 if s[i] else -1) for i in range(len(s)) if s[i] != s[i - 1]]


def group_word(crossings, identity_body):
    """Reduced cyclic word in the fundamental group of the sphere minus three collisions.

    Collinear shapes form the equator, cut into three arcs (one per middle body) by the
    three binary-collision points.  Taking the arc `identity_body` as the reference, a
    down/up crossing pair through two arcs is a loop around the collision between them.
    """
    word = []
    others = [b for b in range(3) if b != identity_body]
    for body, direction in crossings:
        if body != identity_body:
            letter = "ab"[others.index(body)]
            letter = letter if direction > 0 else letter.upper()
            if word and word[-1] == letter.swapcase():
                word.pop()
            else:
                word.append(letter)
    while len(word) > 1 and word[0] == word[-1].swapcase():
        word = word[1:-1]
    return "".join(word)


def word_class(w):
    """Canonical form under start phase, time reversal, reflection and exchange of a and b."""
    swap = str.maketrans("abAB", "baBA")
    forms = [w, w[::-1].swapcase()]
    forms += [f.swapcase() for f in forms]
    forms += [f.translate(swap) for f in forms]
    return min(
        (f[i:] + f[:i] for f in forms for i in range(max(1, len(f)))), default=""
    )


# --------------------------------------------------- project code (object under test)
def production_cr3bp(repo, rows, tol=1e-14):
    """Final states from the project's qualified float64 CR3BP propagator (IAS15Integrator)."""
    import logging

    sys.path.insert(0, str(repo))
    from src.python.integrators.ias15 import IAS15Integrator

    logging.disable(logging.INFO)
    out = []
    for r in rows:
        y0 = np.array([r[k] for k in ("x", "y", "z", "vx", "vy", "vz")])
        res = IAS15Integrator(r["mu"], tolerance=tol).integrate(
            y0, r["period"], r["period"] / 8
        )
        out.append(
            np.asarray(res.states_corotating)[-1] if res.success else np.full(6, np.nan)
        )
    return np.array(out).T


def production_cr3bp_with_failing_force(repo, row):
    """Does the same propagator report a failure if its force function raises an exception?"""
    import logging

    sys.path.insert(0, str(repo))
    import src.python.integrators.ias15 as module

    y0 = np.array([row[k] for k in ("x", "y", "z", "vx", "vy", "vz")])
    original = module.cr3bp_acceleration

    def broken(*args):
        raise ValueError("injected fault")

    logging.disable(logging.CRITICAL)
    module.cr3bp_acceleration = broken
    try:
        res = module.IAS15Integrator(row["mu"], tolerance=1e-14).integrate(
            y0, row["period"], row["period"]
        )
        return bool(res.success)
    except Exception:
        return False
    finally:
        module.cr3bp_acceleration = original


def production_n3bp(repo, y0, m, T):
    """Final states from the project's qualified 18D Newtonian propagator (propagate_dop853)."""
    sys.path.insert(0, str(repo))
    from src.python.n3bp_qualification.contract import SystemParameters
    from src.python.n3bp_qualification.propagation import propagate_dop853

    return np.array(
        [
            propagate_dop853(y0[:, i], [0.0, T[i]], SystemParameters(m[:, i])).states[
                -1
            ]
            for i in range(y0.shape[1])
        ]
    ).T


# -------------------------------------------------------------------- the checks
def clean(text, repo=""):
    """Remove machine-specific paths from messages."""
    for path, name in (
        (str(repo), "<repo>"),
        (sys.prefix, "<python>"),
        (str(Path.home()), "~"),
    ):
        if len(path) > 1:
            text = text.replace(path, name)
    return text


class Report:
    """Sends each finished check to the parent process, so a later crash does not lose it."""

    def __init__(self, send, repo=""):
        self.send, self.repo = send, repo

    def add(self, id, claim, method, observed, criterion, passed, kind="reference"):
        observed, passed = clean(observed, self.repo), bool(passed)
        if re.search(r"\b(nan|inf)\b", observed, re.I) and id != "S4":
            observed, passed = observed + " [not finite: failed]", False
        self.send(
            (
                "check",
                dict(
                    id=id,
                    claim_tested=claim,
                    method=method,
                    observed=observed,
                    criterion=criterion,
                    passed=passed,
                    kind=kind,
                    criterion_post_hoc=id in POST_HOC,
                ),
            )
        )

    def finding(self, title, evidence, consequence):
        """An observation about the project or its sources that is not a pass/fail check."""
        self.send(
            (
                "finding",
                dict(
                    title=title,
                    evidence=clean(evidence, self.repo),
                    consequence=consequence,
                ),
            )
        )


def group_S(R, repo):
    """The reference integrator against closed-form solutions."""
    # Unequal-mass rotating equilateral triangle (Lagrange 1772), tilted into 3D.
    m = np.array([1.0, 2.0, 3.0])
    ang = np.array([0, 2, 4]) * np.pi / 3
    r = np.stack([np.cos(ang), np.sin(ang), 0 * ang]) / np.sqrt(3)  # side 1
    r -= (r * m).sum(1, keepdims=True) / m.sum()
    om = np.sqrt(m.sum())
    tilt = np.array([[1, 0, 0], [0, 0.6, -0.8], [0, 0.8, 0.6]])
    rot = lambda a: np.array(
        [[np.cos(a), -np.sin(a), 0], [np.sin(a), np.cos(a), 0], [0, 0, 1]]
    )

    def exact(t):
        q = rot(om * t) @ r
        v = om * np.stack([-q[1], q[0], q[2] * 0])
        return np.concatenate([(tilt @ q).T.ravel(), (tilt @ v).T.ravel()])

    T = 2.0
    e1 = np.abs(
        taylor(series_nbody, exact(0)[:, None], m[:, None], np.array([T]))[:, 0]
        - exact(T)
    ).max()
    # CR3BP with mu=0 is a Kepler orbit viewed from a rotating frame.
    ecc, a = 0.3, 1.0  # noqa: F841

    def kepler(t):
        E = brentq(lambda E: E - ecc * np.sin(E) - t, t - 1, t + 1, xtol=1e-15)
        X = np.array([np.cos(E) - ecc, np.sqrt(1 - ecc**2) * np.sin(E)])
        V = np.array([-np.sin(E), np.sqrt(1 - ecc**2) * np.cos(E)]) / (
            1 - ecc * np.cos(E)
        )
        c, s = np.cos(t), np.sin(t)
        x = np.array([c * X[0] + s * X[1], -s * X[0] + c * X[1]])
        v = np.array([c * V[0] + s * V[1], -s * V[0] + c * V[1]])
        return np.array([x[0], x[1], 0, v[0] + x[1], v[1] - x[0], 0])

    e2 = np.abs(
        taylor(series_cr3bp, kepler(0.0)[:, None], np.array([0.0]), np.array([5.0]))[
            :, 0
        ]
        - kepler(5.0)
    ).max()
    c, e = CRITERIA["exact_solution_error"], top(e1, e2)
    R.add(
        "S1",
        "The reference integrator used below is itself correct",
        "Lagrange equilateral solution (masses 1:2:3, tilted in 3D) and Kepler e=0.3 in the rotating frame",
        f"max state error {e1:.1e} (Lagrange), {e2:.1e} (Kepler)",
        f"both <= {c:g}",
        e <= c,
    )
    # tangent propagation against central differences of the flow
    rng = np.random.default_rng(1)
    y0 = np.array([0.82, 0.01, 0.05, 0.01, 0.15, 0.02])
    dy = rng.normal(size=6)
    mu, T1 = np.array([0.0121505856]), np.array([1.5])
    lin = taylor(series_cr3bp, y0[:, None], mu, T1, tangents=dy[:, None, None])[1][
        :, 0, 0
    ]
    h = 1e-5
    fd = (
        taylor(series_cr3bp, (y0 + h * dy)[:, None], mu, T1)
        - taylor(series_cr3bp, (y0 - h * dy)[:, None], mu, T1)
    )[:, 0] / (2 * h)
    e = np.abs(fd - lin).max() / np.abs(lin).max()
    R.add(
        "S2",
        "The reference monodromy (tangent recurrences) is correct",
        "compare with central finite differences of the flow",
        f"relative difference {e:.1e}",
        "<= 1e-6",
        e <= 1e-6,
    )
    # mu > 0 with separately written equations; start states are not taken from the corpus
    cases = (
        (0.0121505856, [0.82, 0.01, 0.05, 0.01, 0.15, 0.02]),
        (0.2, [0.3, 0.4, 0.2, 0.1, -0.3, 0.2]),
        (1e-3, [0.9, 0.1, 0.05, 0.0, 0.2, 0.05]),
        (3e-6, [1.01, 0.002, 0.003, 0.0, -0.01, 0.002]),
    )
    ys, mus = np.array([c[1] for c in cases]).T, np.array([c[0] for c in cases])
    own = taylor(series_cr3bp, ys, mus, np.full(len(cases), 2.0))
    dop = np.array(
        [
            solve_ivp(
                rhs_cr3bp,
                (0, 2.0),
                y,
                method="DOP853",
                rtol=3e-14,
                atol=1e-15,
                args=(mu,),
            ).y[:, -1]
            for mu, y in cases
        ]
    ).T
    e, c = top(np.abs(own - dop)), CRITERIA["own_equations_vs_dop853"]
    R.add(
        "S3",
        "The reference CR3BP equations are correct for mu > 0",
        "SciPy DOP853 on separately written equations; 4 mass ratios, spatial start states chosen here, 2 time units",
        f"max state difference {e:.1e}",
        f"<= {c:g}",
        e <= c,
    )
    # a NaN must propagate and must fail
    nan = ys.copy()
    nan[0, 1] = np.nan
    f = taylor(series_cr3bp, nan, mus, np.full(len(cases), 0.5))
    sent = []
    Report(sent.append).add("x", "", "", f"error {np.nan:.1e}", "", True)
    ok = {
        "integration": np.isnan(f[:, 1]).all() and np.isfinite(f[:, [0, 2, 3]]).all(),
        "stability index": math.isnan(stability_index(np.full((6, 6), np.nan))),
        "maximum": math.isnan(top(0.0, np.nan)) and math.isnan(low(0.0, np.nan)),
        "closure test": not closure_ok(np.nan, 1.0),
        "negative controls": not beyond(np.nan, 1e-6),
        "report": not sent[0][1]["passed"],
    }
    R.add(
        "S4",
        "A NaN cannot pass",
        "feed NaN to the integrator, the index, the maximum, the closure test and the report",
        "; ".join(f"{k}: {'rejected' if v else 'MISSED'}" for k, v in ok.items()),
        "rejected everywhere",
        all(ok.values()),
        "negative_control",
    )


def closure_ok(closure, normM):
    allowed = np.maximum(
        CRITERIA["cr3bp_closure_floor"], CRITERIA["cr3bp_closure_over_M"] * normM
    )
    return closure <= np.minimum(allowed, CRITERIA["cr3bp_closure_abs"])


def two_halves(y0, mu, T, on_step=None):
    """One period in two halves, with transition matrices A (first half) and B (second half).

    B A is the monodromy matrix at the start, A B the one at the opposite phase.  Both have
    the same multipliers; the better-conditioned one, M, is used for the stability index nu.
    """
    n = y0.shape[1]
    yh, A = taylor(
        series_cr3bp, y0, mu, T / 2, tangents=identity_tangents(6, n), on_step=on_step
    )
    yT, B = taylor(
        series_cr3bp, yh, mu, T / 2, tangents=identity_tangents(6, n), on_step=on_step
    )
    A, B = A.transpose(2, 0, 1), B.transpose(2, 0, 1)
    norm = lambda m: np.linalg.norm(m, 2, axis=(1, 2))
    M0, M1 = B @ A, A @ B
    M = np.where((norm(M0) < norm(M1))[:, None, None], M0, M1)
    return SimpleNamespace(
        yh=yh,
        yT=yT,
        A=A,
        B=B,
        M=M,
        nu=np.array([stability_index(x) for x in M]),
        normM=norm(M0),
    )


INTERIOR = (
    0.13,
    0.37,
    0.50,
    0.71,
)  # fractions of the period for the conservation checks


def interior_states(series, y0, par, T):
    out, t = [], 0.0
    y = y0
    for f in INTERIOR:
        y, t = taylor(series, y, par, T * (f - t)), f
        out.append(y)
    return out


def recorrect_lyapunov(y0, mu, T):
    """Planar symmetric orbit of the given period near y0, found at the opposite x-axis crossing.

    Newton iteration on (x, vy) there, requiring y = vx = 0 half a period later.
    """
    mu, T = np.array([mu]), np.array([T])
    z = taylor(series_cr3bp, y0[:, None], mu, T / 2)
    z[[1, 2, 3, 5]] = 0
    tan = np.zeros((6, 2, 1))
    tan[0, 0] = tan[4, 1] = 1
    for _ in range(8):
        f, D = taylor(series_cr3bp, z, mu, T / 2, tangents=tan)
        z[[0, 4], 0] -= np.linalg.solve(D[[1, 3], :, 0], f[[1, 3], 0])
    return z[:, 0]


def stability_index_ext(y0, mu, T):
    """The same index with the state and tangents carried in 34-digit arithmetic."""
    M = taylor_ext(series_cr3bp, y0, mu, T, tangents=np.eye(6))[1]
    if not np.isfinite(M.astype(float)).all():
        return math.nan
    mp.mp.dps = DIGITS
    exact = lambda x: (
        mp.mpf(int(x.as_integer_ratio()[0])) / int(x.as_integer_ratio()[1])
        if gmpy2
        else x
    )
    t1 = exact(np.trace(M)) - 2
    t2 = exact(np.trace(M.dot(M))) + 2
    root = mp.sqrt(mp.mpc(2 * t2 - t1**2))
    index = [1.0]
    for s in ((t1 + root) / 2, (t1 - root) / 2):
        a = abs((s + mp.sqrt(s * s - 4)) / 2)
        index.append(float((a + 1 / a) / 2))
    return top(index)


REGIMES = (
    ("marginal", 0, 1.0000001),
    ("weakly_unstable", 1.0000001, 10),
    ("moderately_unstable", 10, 100),
    ("strongly_unstable", 100, 1e100),
)  # the project's declared bins


def regime(index):
    return next((name for name, lo, hi in REGIMES if lo <= index <= hi), "none")


def at_shared_edge(label, own_label, published, own):
    """The two labels are neighbouring bins and both indices lie at the edge between them."""
    names = [r[0] for r in REGIMES]
    if (
        label not in names
        or own_label not in names
        or abs(names.index(label) - names.index(own_label)) != 1
    ):
        return False
    edge = REGIMES[min(names.index(label), names.index(own_label))][2]
    return bool(
        top(abs(published / edge - 1), abs(own / edge - 1))
        <= CRITERIA["regime_edge_tolerance"]
    )


def index_errors_ok(rel):
    return bool(
        np.median(rel) <= CRITERIA["stability_rel_median"]
        and np.percentile(rel, 95) <= CRITERIA["stability_rel_p95"]
        and top(rel) <= CRITERIA["stability_rel_max"]
        and (rel > CRITERIA["stability_rel_p95"]).sum()
        <= CRITERIA["stability_outliers"]
    )


def closure_criterion():
    return (
        f"every orbit: closure <= max({CRITERIA['cr3bp_closure_floor']:g}, {CRITERIA['cr3bp_closure_over_M']:g}*||M||) "
        f"and <= {CRITERIA['cr3bp_closure_abs']:g}"
    )


STATE = ("x", "y", "z", "vx", "vy", "vz")


def load_corpus(repo):
    rows = pq.read_table(
        repo / "validation-external/wp1-validation/data/qualification/corpus.parquet"
    ).to_pylist()
    col = lambda k: np.array([r[k] for r in rows])
    return rows, col, np.array([col(k) for k in STATE]), col("mu"), col("period")


def orbit_distances(y0, mu, T):
    """Largest difference in any state component or the period, for all pairs of rows; infinite between systems and on the diagonal."""
    z = np.vstack([y0, T])
    d = np.abs(z[:, :, None] - z[:, None, :]).max(0)
    d[(mu[:, None] != mu[None, :]) | np.eye(len(T), dtype=bool)] = np.inf
    return d


class ClosestApproach:
    """Smallest distance to the secondary, sampled at 13 points in every integration step."""

    def __init__(self, mu):
        self.mu, self.r = mu, np.full(len(mu), np.inf)

    def __call__(self, X, h, active):
        for tau in np.linspace(0, 1, 13):
            z = X[-1]
            for j in range(len(X) - 2, -1, -1):
                z = z * (h * tau) + X[j]
            r = np.sqrt((z[0] - 1 + self.mu[active]) ** 2 + z[1] ** 2 + z[2] ** 2)
            self.r[active] = np.minimum(self.r[active], r)


def group_A(R, repo):
    rows, col, y0, mu, T = load_corpus(repo)
    n, name = len(rows), lambda i: rows[i]["catalog_id"].removeprefix("jpl-v1-")
    fam, z = col("family"), np.abs(y0[2]) + np.abs(y0[5])
    distinct = len({(r["mu"], *(r[k] for k in STATE), r["period"]) for r in rows})
    labels = [
        tuple(r[k] for k in ("system", "family", "lpoint", "branch")) for r in rows
    ]
    gap = orbit_distances(y0, mu, T)
    alike = np.array([[a == b for b in labels] for a in labels])
    twins = [(i, j) for i, j in np.argwhere(gap <= CRITERIA["same_orbit"]) if i < j]
    good = (
        n == 400
        and len({r["catalog_id"] for r in rows}) == n
        and distinct == n
        and low(gap[alike]) > CRITERIA["same_orbit"]
        and len(set(col("system"))) == 4
        and np.all(z[fam == "lyapunov"] < 1e-15)
        and np.all(z[fam == "halo"] > 1e-6)
    )
    R.add(
        "A1",
        "Corpus covers 4 systems; Lyapunov members planar, Halo members spatial, no row repeated",
        "read the pinned rows; look at z, vz; compare IDs, and mass ratio, state and period of all pairs of rows",
        f"{n} rows, {sum(fam=='halo')} halo, {sum(fam=='lyapunov')} lyapunov; {distinct} different in (mu, state, period); closest pair with the same labels "
        f"{low(gap[alike]):.1e} apart; {len(twins)} pairs with different labels are the same orbit (see A13)",
        f"400 rows, all different in ID and in (mu, state, period); none with the same labels within {CRITERIA['same_orbit']:g}; 4 systems; planar/spatial as labelled",
        good,
    )
    near = ClosestApproach(mu)
    F = two_halves(y0, mu, T, on_step=near)
    yT, nu, normM = F.yT, F.nu, F.normM
    close = np.linalg.norm(yT - y0, axis=0)
    ok = closure_ok(close, normM)
    R.add(
        "A2",
        "Integrated from JPL's state for JPL's period, each orbit returns to its start under the CR3BP equations",
        "integrate all 400 for one period with the independent Taylor code",
        f"{ok.sum()}/{n} close; max closure {top(close):.1e}, median {np.median(close):.1e}, "
        f"||M|| {low(normM):.1e} to {top(normM):.1e}; {(close > CRITERIA['cr3bp_closure_over_M']*normM).sum()} orbits needed the floor",
        closure_criterion(),
        ok.all(),
    )
    J0 = jacobi(y0, mu)
    dc = top(np.abs(J0 - col("jacobi")))
    dr = top(
        *[
            np.abs(jacobi(y, mu) - J0)
            for y in (*interior_states(series_cr3bp, y0, mu, T), yT)
        ]
    )
    R.add(
        "A3",
        "Jacobi constant agrees with the catalogue and is conserved",
        f"own formula at t=0, at {', '.join(f'{f:.0%}' for f in INTERIOR)} of the period and at its end",
        f"max |C - C_JPL| {dc:.1e}; max drift {dr:.1e}",
        f"<= {CRITERIA['jacobi_vs_catalogue']:g} and <= {CRITERIA['jacobi_drift']:g}",
        dc <= CRITERIA["jacobi_vs_catalogue"] and dr <= CRITERIA["jacobi_drift"],
    )
    nuJ = col("stability")
    rel = np.abs(nu - nuJ) / nuJ
    w = int(rel.argmax())
    R.add(
        "A4",
        "Monodromy stability index equals the index published by JPL, within the project's tolerance",
        "traces of own M and M^2 -> multiplier pairs -> (|l|+1/|l|)/2",
        f"relative error median {np.median(rel):.1e}, p95 {np.percentile(rel,95):.1e}, max {top(rel):.1e} "
        f"({name(w)}, JPL {nuJ[w]:.10g}, own {nu[w]:.10g}); {(rel > 1e-4).sum()} orbits above 1e-4; "
        f"index range {low(nuJ):.3g}..{top(nuJ):.4g}",
        f"median <= {CRITERIA['stability_rel_median']:g}, p95 <= {CRITERIA['stability_rel_p95']:g}, max <= {CRITERIA['stability_rel_max']:g}, "
        f"at most {CRITERIA['stability_outliers']} orbits above {CRITERIA['stability_rel_p95']:g}",
        index_errors_ok(rel),
    )

    # regime labels
    label = [r["stability_regime"] for r in rows]
    mine = [regime(v) for v in nu]
    miss = [i for i in range(n) if mine[i] != label[i]]
    R.add(
        "A5",
        "The declared stability-regime labels describe the orbits",
        "classify the own index with the declared bin edges",
        f"{n-len(miss)}/{n} labels reproduced; {len(miss)} not supported: "
        + "; ".join(
            f"{name(i)} labelled {label[i]}, own {mine[i]} (index: JPL {nuJ[i]:.8f}, own {nu[i]:.8f})"
            for i in miss[:12]
        ),
        f"all {n}",
        not miss,
    )
    published = [regime(v) for v in nuJ]
    hit = sum(a == b for a, b in zip(label, published))
    R.add(
        "A5a",
        "The declared labels are the declared bins of the index published by JPL",
        "classify the published index with the same bin edges",
        f"{hit}/{n} labels; "
        + ", ".join(f"{k} {v}" for k, v in sorted(Counter(label).items())),
        f"all {n}",
        hit == n,
    )
    cap = CRITERIA["regime_disagreements"]
    explained = [at_shared_edge(label[i], mine[i], nuJ[i], nu[i]) for i in range(n)]
    sums = [pair_sums(F.M[i], 2) for i in miss]
    stable = [d > 0 and top(abs(a), abs(b)) < 2 for a, b, d in sums]
    largest = f"{top([[abs(a), abs(b)] for a, b, _ in sums]):.3f}" if miss else "none"
    R.add(
        "A5c",
        "The labels not supported in A5 are only noise in the published index at the marginal edge: those orbits are linearly stable",
        "compare declared and own label, both indices and the own multiplier pair sums (|sum| < 2 means on the unit circle)",
        f"{sum(explained[i] for i in miss)} of {len(miss)} are neighbouring bins at their shared edge; {sum(stable)} are linearly stable, largest |pair sum| {largest}",
        f"at most {cap}; all neighbouring bins, both indices within {CRITERIA['regime_edge_tolerance']:g} (relative) of the shared edge; all stable",
        len(miss) <= cap and all(explained[i] for i in miss) and all(stable),
    )
    names = [r[0] for r in REGIMES]
    rule = lambda lab: (
        lambda bad: len(bad) <= cap
        and all(at_shared_edge(lab[i], mine[i], nuJ[i], nu[i]) for i in bad)
    )([i for i in range(n) if lab[i] != mine[i]])
    bulk = {
        "all marginal -> weakly_unstable": [
            "weakly_unstable" if x == "marginal" else x for x in label
        ],
        "all marginal -> strongly_unstable": [
            "strongly_unstable" if x == "marginal" else x for x in label
        ],
        "every label -> next bin": [
            names[(names.index(x) + 1) % 4] if x in names else x for x in label
        ],
    }
    seen = [lab != published and not rule(lab) for lab in bulk.values()]
    caught = corrected = 0
    for i in range(n):
        for wrong in names:
            if wrong != label[i]:
                lab = label[:i] + [wrong] + label[i + 1 :]
                caught += not rule(lab)
                corrected += rule(lab) and wrong == mine[i]
    R.add(
        "A5d",
        "The label tests can fail",
        "swap labels: three bulk changes, then every single label to each of the 3 other values",
        f"bulk changes rejected by both A5a and A5c: {sum(seen)}/3; single changes rejected by A5c: {caught}/{3*n}, "
        f"the other {3*n-caught} include {corrected} that turn a disputed label into the own one",
        "all bulk changes rejected; every single change rejected unless it gives the own label",
        all(seen) and caught + corrected == 3 * n,
        "negative_control",
    )

    group_A_labels(R, repo, rows, y0, F.yh, mu, gap, twins)

    det = top(*[np.abs(np.linalg.det(m) - 1) for m in (F.A, F.B)])
    full = top(np.abs(np.linalg.det(F.B @ F.A) - 1))
    sym = top([cr3bp_symplectic_defect(m) for m in [*F.A, *F.B]])
    R.add(
        "A6",
        "The linearised flow is symplectic",
        "det - 1, and M^T W M - W scaled by ||M||^2, for both half-period transition matrices",
        f"max |det-1| {det:.1e}; max scaled defect {sym:.1e} (for information: |det-1| up to {full:.1e} for the full-period products)",
        f"<= {CRITERIA['det_minus_1']:g} and <= {CRITERIA['symplectic_over_M2']:g}",
        det <= CRITERIA["det_minus_1"] and sym <= CRITERIA["symplectic_over_M2"],
    )

    # negative controls
    pert = y0.copy()
    pert[4] += 1e-6
    for id, what, args in (
        ("A8", "initial vy changed by 1e-6", dict(y0=pert, par=mu)),
        ("A9", "mass ratio mu changed by 1%", dict(y0=y0, par=mu * 1.01)),
        (
            "A10",
            "Coriolis coefficient 2 replaced by 2.001",
            dict(y0=y0, par=mu, series=lambda y, p, K: series_cr3bp(y, p, K, 2.001)),
        ),
    ):
        f = np.linalg.norm(
            taylor(args.get("series", series_cr3bp), args["y0"], args["par"], T)
            - args["y0"],
            axis=0,
        )
        bad = np.isfinite(f) & ~closure_ok(f, normM)
        R.add(
            id,
            "The closure test can fail",
            what,
            f"{bad.sum()}/{n} orbits rejected",
            "all rejected",
            bad.all(),
            "negative_control",
        )
    u = nuJ > 1.01
    rel1, rel2 = (
        np.abs(two_halves(y0, mu * k, T).nu - nuJ) / nuJ for k in (1.01, 1.001)
    )
    bad = beyond(rel1[u], 1e-4)
    loose, tiny = beyond(rel1[u], CRITERIA["stability_rel_max"]), beyond(
        rel2[u], CRITERIA["stability_rel_max"]
    )
    whole = np.isfinite(rel1).all() and not index_errors_ok(rel1)
    R.add(
        "A11",
        "The stability-index test can fail",
        "mu changed by 1%, orbits with index > 1.01",
        f"{bad.sum()}/{u.sum()} rejected at 1e-4; for information {loose.sum()}/{u.sum()} at the A4 maximum {CRITERIA['stability_rel_max']:g} "
        f"({tiny.sum()}/{u.sum()} with mu changed by 0.1%); median error {np.median(rel1):.1e}, A4 as a whole {'rejects' if whole else 'accepts'} the changed set",
        "at least 95% rejected at 1e-4, and A4 as a whole rejects",
        bad.mean() >= 0.95 and whole,
        "negative_control",
    )

    below = near.r < col("secondary_radius_normalized")
    start = col("r_secondary_initial") < col("secondary_radius_normalized")
    R.finding(
        "Some JPL corpus orbits pass below the surface of the secondary body",
        f"{below.sum()} of {n} orbits come closer to the secondary's centre than its physical radius "
        f"({', '.join(f'{k} {v}' for k, v in sorted(Counter(fam[below]).items()))}); {start.sum()} start there.",
        "They are solutions for point masses only. The mathematical checks are not affected.",
    )
    if miss:
        R.finding(
            "Some corpus orbits are labelled weakly_unstable although they are linearly stable",
            f"{len(miss)} orbits, listed in check A5. The label is a bin of JPL's published index, whose noise exceeds the bin edge 1.0000001.",
            "The labels only stratify the corpus, and the project's own classification gate tolerates 1e-4 at a bin edge. No gate result changes.",
        )


def group_A_labels(R, repo, rows, y0, yh, mu, gap, twins):
    """L-point and branch labels against the geometry of the orbits, and every row against its source.

    Each orbit crosses the plane y = 0 at the start and half a period later.  Of the two
    crossings, the one farther from the secondary lies between the primaries for a family
    of L1 and beyond the secondary for L2, and above the orbital plane for a northern halo.
    """
    n = len(rows)
    lpoint, family, branch, system = (
        [r[k] for r in rows] for k in ("lpoint", "family", "branch", "system")
    )
    x, z = np.stack([y0[0], yh[0]]) - 1 + mu, np.stack([y0[2], yh[2]])
    far = np.argmax(np.hypot(x, z), axis=0)
    x, z = x[far, np.arange(n)], z[far, np.arange(n)]
    crossing = top(np.abs(y0[1]), np.abs(yh[1]))
    side = ["L1" if v < 0 else "L2" if v > 0 else "none" for v in x]
    hit = sum(a == b for a, b in zip(side, lpoint))
    R.add(
        "A12",
        "The L-point label of every orbit is right",
        "side of the secondary on which the farther of the two crossings of y=0 lies",
        f"{hit}/{n} labels; |y| at the crossings up to {crossing:.1e}",
        f"all {n}, |y| <= 1e-5",
        hit == n and crossing <= 1e-5,
    )

    own = [
        "" if f == "lyapunov" else "N" if v > 0 else "S" if v < 0 else "none"
        for f, v in zip(family, z)
    ]
    halo = family.count("halo")
    miss = [i for i in range(n) if own[i] != branch[i]]
    where = ", ".join(
        f"{v} {k}"
        for k, v in sorted(
            Counter(
                f"{system[i]} {family[i]} {lpoint[i]} labelled {branch[i] or 'none'}"
                for i in miss
            ).items()
        )
    )
    R.add(
        "A13",
        "Halo orbits labelled N are northern and those labelled S are southern",
        "sign of z at the farther crossing",
        f"{sum(own[i] == branch[i] for i in range(n) if family[i] == 'halo')}/{halo} halo labels; {len(miss)} not supported"
        + (f": {where}" if miss else ""),
        f"all {halo}; no branch label on Lyapunov orbits",
        not miss,
    )

    # every row against the pinned JPL file it cites
    fields = (*STATE, "jacobi", "period", "stability")
    sources = {
        s: json.loads(
            (
                repo
                / f"validation-external/wp1-validation/data/qualification/raw/{s}.json"
            ).read_text()
        )
        for s in sorted(set(system))
    }

    def table(q):
        order = [q["fields"].index(k) for k in fields]
        return lambda row: [float(row[k]) for k in order]

    values = tags = 0
    for r in rows:
        source = sources[r["system"]]
        try:
            q = source["queries"][r["source_query_index"]]
            record = table(q)(q["data"][r["source_row_index"]])
        except IndexError:
            continue  # the cited record does not exist: counts as not equal
        values += (
            record == [r[k] for k in fields]
            and float(source["system"]["mass_ratio"]) == r["mu"]
        )
        tags += (
            q["request"]["sys"],
            q["family"],
            f"L{q['libration_point']}",
            q["branch"],
        ) == (r["system"], r["family"], r["lpoint"], r["branch"])
    used = len(
        {(r["system"], r["source_query_index"], r["source_row_index"]) for r in rows}
    )
    R.add(
        "A14",
        "Every corpus row is the JPL record it cites",
        "look up the cited record in the pinned JPL files; nine numbers, mass ratio, system, family, L-point, branch",
        f"{values}/{n} rows equal in all numbers, {tags}/{n} in all labels; {used} different records",
        f"all {n}, exact equality",
        values == tags == used == n,
    )

    # are the rows not supported in A13 explained by the source?
    copies = {}
    for s, source in sources.items():
        for lp in ("1", "2"):
            N, S = (
                [table(q)(row) for row in q["data"]]
                for b in "NS"
                for q in source["queries"]
                if (q["family"], q["libration_point"], q["branch"]) == ("halo", lp, b)
            )
            copies[s, "L" + lp] = (
                len(N) == len(S)
                and top(np.abs(np.array(N) - np.array(S))) <= CRITERIA["same_orbit"]
            )
    same = gap <= CRITERIA["same_orbit"]
    repeats = [any(same[i, j] and branch[j] == own[i] for j in range(n)) for i in miss]
    from_source = [copies.get((system[i], lpoint[i]), False) for i in miss]
    cap = CRITERIA["branch_disagreements"]
    R.add(
        "A13a",
        "The branch labels not supported in A13 come from the source: JPL's file has the same orbits under N and S",
        "look for the same orbit among the correctly labelled rows; compare all N and S records of the pinned files",
        f"{sum(repeats)} of {len(miss)} repeat a correctly labelled row, {sum(from_source)} belong to a family whose N and S records agree within "
        f"{CRITERIA['same_orbit']:g} ({', '.join(' '.join(k) for k, v in copies.items() if v) or 'none'}); {len(twins)} pairs of rows are the same orbit",
        f"at most {cap}; all of them repeat a correctly labelled row and belong to such a family; no other pair is the same orbit",
        len(miss) <= cap
        and all(repeats)
        and all(from_source)
        and len(twins) == len(miss),
    )
    if twins:
        split = [r["split"] for r in rows]
        unseen = {
            i
            for pair in twins
            for i, j in (pair, pair[::-1])
            if split[i] == "holdout" and split[j] != "holdout"
        }
        R.finding(
            (
                "The corpus holds 380 different orbits, not 400"
                if len(twins) == 20
                else "Some corpus rows are the same orbit"
            ),
            f"{len(twins)} pairs of rows agree within {CRITERIA['same_orbit']:g} in state and period: {where or 'see A13a'}. The pinned JPL file has the same orbits as N and S. "
            f"{sum(split[i] != split[j] for i, j in twins)} pairs lie in different splits; {len(unseen)} of the {split.count('holdout')} holdout rows repeat a development or calibration orbit.",
            "Southern Saturn-Titan L1 halo orbits are not covered. Statements about 400 orbits hold for 400 rows. The integrator and closure results are not "
            "affected, but the holdout set is slightly less independent than stated.",
        )


def group_AX(R, repo):
    """The parts of group A that need 34-digit arithmetic, and the production propagator."""
    rows, col, y0, mu, T = load_corpus(repo)
    n, name = len(rows), lambda i: rows[i]["catalog_id"].removeprefix("jpl-v1-")
    F = two_halves(y0, mu, T)
    yT, nu, normM, nuJ = F.yT, F.nu, F.normM, col("stability")
    close, rel = np.linalg.norm(yT - y0, axis=0), np.abs(F.nu - nuJ) / nuJ
    probe = [int(i) for i in np.argsort(-rel)[:4]]
    dist = np.sqrt((y0[0] - 1 + mu) ** 2 + y0[1] ** 2 + y0[2] ** 2)
    txt, own, ext = [], [], []
    for i in probe:
        zc = recorrect_lyapunov(y0[:, i], mu[i], T[i])
        f, Mc = taylor(
            series_cr3bp, zc[:, None], mu[[i]], T[[i]], tangents=identity_tangents(6, 1)
        )
        own.append(stability_index(Mc[:, :, 0]))
        ext.append(stability_index_ext(zc, mu[i], T[i]))
        txt.append(
            f"{name(i)} (starts {dist[i]:.1e} from the secondary): JPL {nuJ[i]:.7g}, from catalogue state {nu[i]:.7g}, "
            f"re-corrected {own[-1]:.7g} (closure {top(np.abs(f[:, 0]-zc)):.0e})"
        )
    own, ext = np.array(own), np.array(ext)
    left, diff = np.abs(own / nuJ[probe] - 1), top(np.abs(own / ext - 1))
    R.add(
        "A5b",
        "Most of the largest index differences in A4 is explained by the limited precision of the published start state",
        "re-correct the 4 worst orbits (all planar Lyapunov) at the opposite phase with JPL's period; index in float64 and 34 digits",
        f"difference from JPL falls from {top(rel[probe]):.1e} to at most {top(left):.1e} (this remainder is not explained); "
        f"float64 vs 34-digit {diff:.1e}. " + "; ".join(txt),
        "remainder <= 1e-3 and less than half the original difference for each orbit; float64 vs 34-digit <= 1e-6",
        top(left) <= 1e-3
        and (left < 0.5 * rel[probe]).all()
        and diff <= 1e-6
        and (col("family")[probe] == "lyapunov").all(),
    )

    # 34-digit check: 4 worst-conditioned starts, 3 worst closure/||M||, 5 evenly spread
    pick = [
        int(i)
        for i in dict.fromkeys(
            [
                *np.argsort(-normM)[:4],
                *np.argsort(-close / normM)[:3],
                *range(0, n, n // 5),
            ]
        )
    ]
    exact = {i: taylor_ext(series_cr3bp, y0[:, i], mu[i], T[i]) for i in pick}
    cm = np.array([np.linalg.norm(ext_minus_float(exact[i], y0[:, i])) for i in pick])
    dm = np.array([np.linalg.norm(ext_minus_float(exact[i], yT[:, i])) for i in pick])
    R.add(
        "A7",
        "Closure is a property of the orbits, not of float64 rounding (sample)",
        f"34-digit order-40 Taylor on {len(pick)} orbits incl. the 4 with largest ||M|| and the 3 worst in closure/||M||",
        f"max extended-precision closure {top(cm):.1e}; max float64-vs-extended {top(dm):.1e}",
        closure_criterion(),
        closure_ok(cm, normM[pick]).all(),
    )

    # production propagator, judged by the project's own oracle gates, on all 400
    P = production_cr3bp(repo, rows)
    err = np.linalg.norm(P - yT, axis=0)
    for i, f in exact.items():  # where available use the 34-digit answer
        err[i] = np.linalg.norm(ext_minus_float(f, P[:, i]))
    w, p95 = int(np.argmax(err)), np.percentile(err, 95)
    R.add(
        "P1",
        "WP1Q-v1: the final state of the production float64 CR3BP propagator is accurate after one period",
        "project IAS15Integrator (tolerance 1e-14) vs own Taylor on all 400 orbits; final state only "
        "(the project's own oracle used 92 orbits and intermediate checkpoints)",
        f"error p95 {p95:.1e}, max {top(err):.1e} at {name(w)} (||M|| {normM[w]:.1e}); "
        f"{(err > CRITERIA['production_max']).sum()} orbits above {CRITERIA['production_max']:g}",
        f"project oracle gates: p95 <= {CRITERIA['production_p95']:g}, max <= {CRITERIA['production_max']:g}",
        p95 <= CRITERIA["production_p95"] and top(err) <= CRITERIA["production_max"],
    )
    if production_cr3bp_with_failing_force(repo, rows[0]):
        R.finding(
            "The production CR3BP propagator reports success when its force function fails",
            "With cr3bp_acceleration made to raise an exception, IAS15Integrator.integrate still returned success=True: "
            "_cr3bp_forces in src/python/integrators/ias15.py logs a warning and continues without the force.",
            "Robustness defect in the qualified code path. The qualified numbers are not affected: the final states of all 400 orbits agree with an independent reference (P1).",
        )


def group_B(R, repo):
    rows = pq.read_table(
        repo
        / "validation-external/wp1-catalogue-validation/results/native_catalogue.parquet"
    ).to_pylist()
    col = lambda k: np.array([r[k] for r in rows])
    y0 = np.array([col(k) for k in ("x", "y", "z", "vx", "vy", "vz")])
    mu, T, n, lp = col("mu"), col("period"), len(rows), col("lpoint")
    F = two_halves(y0, mu, T)
    nu, close = F.nu, np.linalg.norm(F.yT - y0, axis=0)
    c = CRITERIA["native_closure"]
    R.add(
        "B1",
        "WP1-CAT-v1: every native Lyapunov orbit closes after its period",
        "all members, own Taylor",
        f"{(close <= c).sum()}/{n} close; max {top(close):.1e}",
        f"159 members, all <= {c:g}",
        n == 159 and (close <= c).all(),
    )
    xl = {p: collinear_point(mu[0], p) for p in ("L1", "L2")}
    amp = np.array([xl[p] for p in lp]) - y0[0]
    da = top(np.abs(amp - col("amplitude")))
    lo_hi = {p: (amp[lp == p].min(), amp[lp == p].max()) for p in xl}
    dj = top(np.abs(jacobi(y0, mu) - col("jacobi")))
    ok = (
        da < 1e-12
        and dj < 1e-12
        and np.all(y0[[1, 2, 3, 5]] == 0)
        and np.all(y0[4] > 0)
        and np.allclose(lo_hi["L1"], (0.001, 0.080), atol=1e-12)
        and np.allclose(lo_hi["L2"], (0.001, 0.040), atol=1e-12)
    )
    R.add(
        "B2",
        "Members lie on the declared section and span the declared amplitude windows; Jacobi constants right",
        "own L1/L2 root and Jacobi formula",
        f"max amplitude error {da:.1e}, max Jacobi error {dj:.1e}",
        "windows 0.001-0.080 (L1), 0.001-0.040 (L2); errors < 1e-12",
        ok,
    )
    rel = top(np.abs(nu / col("stability_index") - 1))
    stored = col("stability_label")
    lab = sum(regime(v) == s for v, s in zip(nu, stored))
    R.add(
        "B3",
        "Stored stability index and label are right",
        "own monodromy; label from the bins of group A",
        f"max relative index error {rel:.1e}; {lab}/{n} labels (values present: {', '.join(sorted(set(stored)))}; own index {low(nu):.4g} to {top(nu):.4g})",
        f"<= {CRITERIA['native_stability_rel_max']:g}, all labels",
        rel <= CRITERIA["native_stability_rel_max"] and lab == n,
    )
    # The project matched nearest JPL samples (state tolerance 0.006/0.012). Here the JPL
    # family is interpolated to exactly the native x, which removes the sampling gap.
    raw = json.loads(
        (
            repo
            / "validation-external/wp1-validation/data/qualification/raw/earth-moon.json"
        ).read_text()
    )
    worst, shift = dict(vy=[], period=[], jacobi=[]), []
    for p, q in (("L1", raw["queries"][0]), ("L2", raw["queries"][1])):
        d = np.array([[float(v) for v in r] for r in q["data"]])
        d = d[np.abs(d[:, 0] - xl[p] + 0.04) < 0.045]
        d = d[np.argsort(d[:, 0])]
        d = d[np.concatenate([[True], np.diff(d[:, 0]) > 1e-9])]
        s = lp == p
        for name, c, own in (
            ("vy", 4, y0[4]),
            ("period", 7, T),
            ("jacobi", 6, col("jacobi")),
        ):
            f = CubicSpline(d[:, 0], d[:, c])
            worst[name].append(np.abs(f(y0[0, s]) - own[s]))
            if name == "vy":
                shift.append(np.abs(f(y0[0, s] + 1e-4) - own[s]))
    c, shift = CRITERIA["native_vs_jpl_curve"], low(*shift)
    worst = {k: top(*v) for k, v in worst.items()}
    R.add(
        "B4",
        "Native members lie on NASA/JPL's published Lyapunov families",
        "cubic interpolation of the pinned JPL families at the native x",
        "max |difference|: " + ", ".join(f"{k} {v:.1e}" for k, v in worst.items()),
        f"all <= {c:g}",
        top(list(worst.values())) <= c,
    )
    R.add(
        "B5",
        "The JPL-family test can fail",
        "native x displaced by 1e-4",
        f"smallest vy mismatch over all members {shift:.1e}",
        f"> {c:g}",
        shift > c,
        "negative_control",
    )
    pert = y0.copy()
    pert[4] *= 1 + 1e-6
    bad = beyond(
        np.linalg.norm(taylor(series_cr3bp, pert, mu, T) - pert, axis=0),
        CRITERIA["native_closure"],
    )
    bad2 = beyond(
        np.linalg.norm(taylor(series_cr3bp, y0, mu * 1.001, T) - y0, axis=0),
        CRITERIA["native_closure"],
    )
    R.add(
        "B6",
        "The closure test can fail",
        "vy off by 1e-6 relative; mu off by 0.1%",
        f"{bad.sum()}/{n} and {bad2.sum()}/{n} rejected",
        "all rejected",
        bad.all() and bad2.all(),
        "negative_control",
    )
    record = json.loads(
        (
            repo
            / "validation-external/wp1-catalogue-validation/reports/wp1_cat_v1_qualification_record.json"
        ).read_text()
    )
    gate = {g["name"]: g for g in record["evaluations"]["holdout"]["gates"]}[
        "external.state_error_max"
    ]
    R.finding(
        "The WP1-CAT-v1 comparison with JPL is a weak test, although its result is right",
        f"It compares each JPL row with the nearest native member (holdout state error {gate['observed']:.1e}, limit {gate['threshold']:g}), "
        f"which mostly measures sample spacing. Interpolated to the same x the two agree to {top(list(worst.values())):.1e} (B4).",
        "Cite the interpolated comparison.",
    )


def n3bp_label(M12):
    """Planar linear stability: S if both non-trivial pairs lie on the unit circle."""
    s1, s2, disc = pair_sums(M12, 8)
    if not np.isfinite(disc):
        return "?", s1, s2, math.nan
    stable = disc > 0 and abs(s1.real) < 2 and abs(s2.real) < 2
    margin = (
        min(abs(disc), abs(abs(s1.real) - 2), abs(abs(s2.real) - 2))
        if disc > 0
        else abs(disc)
    )
    return ("S" if stable else "U"), s1, s2, margin


def rhs_plain(t, y, m1, m2, m3):
    """Ordinary Newtonian right-hand side for the SciPy cross-check, in plain floats for speed."""
    y = [float(v) for v in y]
    a = [0.0] * 9
    for i, j, mi, mj in ((0, 3, m1, m2), (0, 6, m1, m3), (3, 6, m2, m3)):
        dx, dy, dz = y[j] - y[i], y[j + 1] - y[i + 1], y[j + 2] - y[i + 2]
        r2 = dx * dx + dy * dy + dz * dz
        w = 1 / (r2 * math.sqrt(r2))
        for c, d in enumerate((dx, dy, dz)):
            a[i + c] += mj * w * d
            a[j + c] -= mi * w * d
    return y[9:] + a


def rebound_final(y, m, T):
    import rebound

    sim = rebound.Simulation()
    sim.integrator = "ias15"
    for i in range(3):
        sim.add(
            m=m[i],
            x=y[3 * i],
            y=y[3 * i + 1],
            z=y[3 * i + 2],
            vx=y[9 + 3 * i],
            vy=y[10 + 3 * i],
            vz=y[11 + 3 * i],
        )
    sim.integrate(T, exact_finish_time=1)
    P = sim.particles
    return np.array(
        [[p.x, p.y, p.z] for p in P] + [[p.vx, p.vy, p.vz] for p in P]
    ).ravel()


N3BP_BASE = "validation-external/wp1-catalogue-n3bp-validation"


def load_family(repo):
    cat = json.loads((repo / N3BP_BASE / "data/native_catalogue.json").read_text())[
        "candidates"
    ]
    hx = float.fromhex
    y0 = np.array([[hx(v) for v in c["state18"]] for c in cat]).T
    par = {
        k: np.array([hx(c["parameters"][k]) for c in cat])
        for k in ("m1", "m2", "m3", "x1", "v1", "v2", "period")
    }
    return cat, par, y0, np.array([par["m1"], par["m2"], par["m3"]]), par["period"]


def group_C(R, repo):
    base, hx = repo / N3BP_BASE, float.fromhex
    cat, par, y0, m, T = load_family(repo)
    n = len(cat)
    grid = sorted({(round(a, 6), round(b, 6)) for a, b in zip(m[0], m[1])})
    want = sorted(
        (round(0.97 + 0.005 * i, 6), round(0.97 + 0.005 * j, 6))
        for i in range(13)
        for j in range(13)
    )
    ds = top(np.abs(section_state(m, par["x1"], par["v1"], par["v2"]) - y0))
    R.add(
        "C1",
        "169 members on the 13x13 mass grid, stored as barycentric 18D states",
        "decode hex floats; rebuild state from parameters",
        f"{n} members; max state difference {ds:.1e}",
        "exact grid, m3=1, difference <= 1e-15",
        grid == want and n == 169 and (m[2] == 1).all() and ds <= 1e-15,
    )

    syz = Syzygies(n)
    yT, M = taylor(
        series_nbody, y0, m, T, tangents=identity_tangents(18, n), on_step=syz
    )
    M = M.transpose(2, 0, 1)
    close = np.abs(yT - y0).max(0)
    c = CRITERIA["n3bp_closure"]
    R.add(
        "C2",
        "WP1-CAT-N3BP-v1: every member closes after its period (all 18 coordinates, inertial frame)",
        "one period, own Taylor, float64",
        f"{(close <= c).sum()}/{n} close; max {top(close):.1e}, median {np.median(close):.1e}",
        f"all <= {c:g} (project gate)",
        (close <= c).all(),
    )
    E0, L0 = nbody_energy(y0, m), nbody_angular_momentum(y0, m)
    states = [*interior_states(series_nbody, y0, m, T), yT]
    dE = top(*[np.abs(nbody_energy(y, m) / E0 - 1) for y in states])
    dL = top(*[np.abs(nbody_angular_momentum(y, m) - L0) for y in states])
    dP = top(*[np.abs((m[:, None] * y[9:].reshape(3, 3, -1)).sum(0)) for y in states])
    d = CRITERIA["n3bp_drift"]
    R.add(
        "C3",
        "Energy, angular and linear momentum are conserved along each orbit",
        f"own formulas at t=0, at {', '.join(f'{f:.0%}' for f in INTERIOR)} of the period and at its end",
        f"relative energy {dE:.1e}, angular momentum {dL:.1e}, linear momentum {dP:.1e}",
        f"all <= {d:g}",
        top(dE, dL, dP) <= d,
    )
    record = json.loads(
        (base / "reports/wp1_cat_n3bp_v1_qualification_record.json").read_text()
    )
    quoted = max(
        g["observed"]
        for e in record["evaluations"].values()
        for g in e["gates"]
        if g["name"] == "closure_velocity_scaled_max"
    )
    scaled = top(np.abs(yT - y0)[9:] / np.sqrt(m.sum(0)))
    R.finding(
        "The qualification record of the Newtonian family understates the closure error",
        f"It gives a maximum scaled velocity closure of {quoted:.1e}; the same quantity from the independent integration is {scaled:.1e}. "
        "The likely cause is that the project corrected and evaluated the orbits with the same integrator, so that its error cancels.",
        f"The project's gate {CRITERIA['n3bp_closure']:g} still holds. Quote the independent value.",
    )

    planar = [3 * b + k for b in range(6) for k in (0, 1)]
    lab = [n3bp_label(Mi[np.ix_(planar, planar)]) for Mi in M]
    mine = [x[0] for x in lab]
    theirs = [c["stability"]["label"] for c in cat]
    ds = top(
        [
            np.minimum(top(abs(a - p), abs(b - q)), top(abs(a - q), abs(b - p)))
            for (_, a, b, _), c in zip(lab, cat)
            for p, q in [
                [
                    complex(hx(v["real"]), hx(v["imag"]))
                    for v in c["stability"]["reduced_traces"]
                ]
            ]
        ]
    )
    margin = low([x[3] for x in lab])
    # published table
    pub = {}
    for line in (base / "sources/sjtu_mass_patch.txt").read_text().splitlines():
        if not line.startswith("#"):
            f = line.split()
            pub[(float(f[1]), float(f[2]))] = ([float(v) for v in f[4:8]], f[8])
    keys = [(round(a, 6), round(b, 6)) for a, b in zip(m[0], m[1])]
    pl = [pub[k][1] for k in keys]
    R.add(
        "C5",
        "Planar linear stability labels S/U",
        "traces of own 12x12 planar monodromy and its square, 8 trivial multipliers removed",
        f"{sum(a == b for a, b in zip(mine, theirs))}/{n} equal the catalogue, {sum(a == b for a, b in zip(mine, pl))}/{n} equal the published table; "
        f"{mine.count('S')} S / {mine.count('U')} U; max trace difference {ds:.1e}, closest approach to a stability boundary {margin:.1e}",
        "all labels equal; boundary margin > 10 x trace difference",
        mine == theirs == pl and margin > 10 * ds,
    )
    # published coordinates: r3 at the origin, r2 at (1,0), G=1, m3=1 -> only a translation is needed
    own = np.array([y0[0] - y0[6], y0[10] - y0[16] - (0 - y0[16]), y0[13], T])
    unit = top(np.abs(y0[3] - y0[6] - 1))
    ref = np.array([pub[k][0] for k in keys]).T
    err = np.abs(own - ref)
    err[3] /= T
    c = CRITERIA["published_parameters"]
    R.add(
        "C6",
        "Members agree with the published Li-Li-Liao table at the same masses",
        "x1 = r1-r3, v1, v2 and period read off the stored states; units G=1, m3=1, |r2-r3|=1 so no rescaling",
        f"max error x1 {err[0].max():.1e}, v1 {err[1].max():.1e}, v2 {err[2].max():.1e}, period (rel) {err[3].max():.1e}",
        f"169 rows, all <= {c:g}",
        len(pub) == n and unit < 1e-14 and top(err) <= c,
    )
    yp = section_state(m, *ref[:3])
    cp = np.abs(taylor(series_nbody, yp, m, ref[3]) - yp).max(0)
    R.add(
        "C7",
        "The published reference rows themselves close after their period",
        "integrate the 169 published rows",
        f"max closure {top(cp):.1e}",
        f"<= {CRITERIA['n3bp_closure']:g}",
        top(cp) <= CRITERIA["n3bp_closure"],
    )

    # 34-digit check on the equal-mass member, the worst conditioned and the one nearest a stability boundary
    norms = np.linalg.norm(M, 2, axis=(1, 2))
    pick = list(
        dict.fromkeys(
            [
                keys.index((1.0, 1.0)),
                int(norms.argmax()),
                int(np.argmin([x[3] for x in lab])),
            ]
        )
    )
    ext = [taylor_ext(series_nbody, y0[:, i], m[:, i], T[i]) for i in pick]
    cm = top(*[np.abs(ext_minus_float(f, y0[:, i])) for f, i in zip(ext, pick)])
    dm = top(*[np.abs(ext_minus_float(f, yT[:, i])) for f, i in zip(ext, pick)])
    R.add(
        "C8",
        "Closure survives extended precision (sample)",
        f"34-digit Taylor on {[cat[i]['candidate_id'] for i in pick]}",
        f"max closure {cm:.1e}; float64-vs-extended {dm:.1e}",
        f"closure <= {CRITERIA['n3bp_closure']:g}, difference <= {CRITERIA['mp_vs_float']:g}",
        cm <= CRITERIA["n3bp_closure"] and dm <= CRITERIA["mp_vs_float"],
    )

    # topology
    target = word_class("bABabaBAba")
    words = {b: [group_word(syz.crossings(i), b) for i in range(n)] for b in range(3)}
    hits = {b: sum(word_class(w) == target for w in ws) for b, ws in words.items()}
    best = max(hits, key=hits.get)
    fig8 = np.zeros((18, 1))
    p = np.array([0.97000436, -0.24308753])
    v = np.array([0.93240737, 0.86473146])
    fig8[[0, 1, 3, 4], 0] = [*p, *-p]
    fig8[[9, 10, 12, 13, 15, 16], 0] = [*v / 2, *v / 2, *-v]
    s8 = Syzygies(1)
    taylor(series_nbody, fig8, np.ones((3, 1)), np.array([6.32591398]), on_step=s8)
    w8 = [group_word(s8.crossings(0), b) for b in range(3)]
    R.add(
        "C9",
        "All members belong to the topological family bABabaBAba",
        "free-group word computed from the sequence of collinear passages (shape sphere minus three collisions)",
        f"{hits[best]}/{n} match with body {best+1}'s arc as reference; e.g. {words[best][0]}",
        "all 169 match for one common reference arc",
        hits[best] == n,
    )
    R.add(
        "C10",
        "The topology test can fail",
        "same code on the figure-eight orbit, whose word is the commutator abAB",
        f"words {w8}",
        "is a commutator word and does not match the family",
        all(word_class(w) == word_class("abAB") for w in w8)
        and word_class("abAB") != target,
        "negative_control",
    )

    # connectedness: smooth on the grid, and locally unique at each member
    order = sorted(range(n), key=lambda i: keys[i])
    G = np.array([par["x1"], par["v1"], par["v2"], T])[:, order].reshape(4, 13, 13)
    second = lambda s: top(
        *[
            np.abs(
                np.take(G, range(2 * s, 13), a)
                - 2 * np.take(G, range(s, 13 - s), a)
                + np.take(G, range(0, 13 - 2 * s), a)
            )
            for a in (1, 2)
        ]
    )
    ratio = second(2) / second(1)
    dstate = section_tangents(m)
    smin = []
    for i in range(n):
        f = rhs_plain(0, yT[:, i], *m[:, i])
        A = np.column_stack([(M[i] - np.eye(18)) @ dstate[:, :, i], f])
        smin.append(np.linalg.svd(A, compute_uv=False)[-1])
    R.add(
        "C11",
        "The 169 members form one smooth sheet over the mass grid (sampled evidence, not a proof)",
        "second differences along all grid lines; rank of the closure Jacobian in (x1,v1,v2,T)",
        f"max second difference {second(1):.2e} at step 0.005, {second(2):.2e} at 0.010, ratio {ratio:.2f}; smallest singular value {low(smin):.2g}",
        f"ratio in {CRITERIA['second_difference_scaling']} and singular value >= {CRITERIA['jacobian_sigma_min']:g}",
        CRITERIA["second_difference_scaling"][0]
        <= ratio
        <= CRITERIA["second_difference_scaling"][1]
        and low(smin) >= CRITERIA["jacobian_sigma_min"],
    )

    # negative controls
    pert = y0.copy()
    pert[10] *= 1 + 1e-6
    wrong = m.copy()
    wrong[0] *= 1.0001
    for id, name, a in (
        ("C13", "v1 changed by one part in 10^6", (series_nbody, pert, m)),
        ("C14", "m1 changed by one part in 10^4", (series_nbody, y0, wrong)),
        (
            "C15",
            "force law r^-2.0001 instead of r^-2",
            (lambda y, p, K: series_nbody(y, p, K, -1.50005), y0, m),
        ),
    ):
        bad = beyond(
            np.abs(taylor(a[0], a[1], a[2], T) - a[1]).max(0), CRITERIA["n3bp_closure"]
        )
        R.add(
            id,
            "The closure test can fail",
            name,
            f"{bad.sum()}/{n} rejected",
            "all rejected",
            bad.all(),
            "negative_control",
        )
    tr = [keys.index((b, a)) for a, b in keys]
    wl = sum(a == mine[j] for a, j in zip(mine, tr))
    we = np.abs(own[:, tr] - ref).max(0)
    off = np.array([a != b for a, b in keys])
    R.add(
        "C16",
        "The table and label comparisons can fail",
        "compare with rows whose m1 and m2 are exchanged",
        f"{(we[off] > CRITERIA['published_parameters']).sum()}/{off.sum()} parameter rows rejected; {n - wl} labels differ",
        "all off-diagonal rows rejected, at least one label differs",
        (we[off] > CRITERIA["published_parameters"]).all() and wl < n,
        "negative_control",
    )

    # residual map bookkeeping: counts and the exact exceptional mass value
    ex = []
    for a, b in zip(m[0], m[1]):
        a, b = Fraction(a), Fraction(b)
        ex.append(
            (a * b + a + b) / (a + b + 1) ** 2
            in (Fraction(1, 3), Fraction(8, 27), Fraction(2, 9))
        )
    cnt = json.loads(
        (
            repo
            / "validation-external/wp1-residual-map-v1/reports/wp1_residual_map_v1_qualification_record.json"
        ).read_text()
    )["counts"]
    ok = (mine.count("S"), mine.count("U"), sum(ex)) == (
        cnt["local_stable_normal_form"],
        cnt["asymptotic_manifold"],
        cnt["higher_variational_exception_overlay"],
    )
    R.add(
        "C17",
        "WP1-RESIDUAL-MAP-v1 track counts",
        "own labels; exact rational test of sum(mi mj)/(sum m)^2 in {1/3, 8/27, 2/9}",
        f"S {mine.count('S')}, U {mine.count('U')}, exceptional {sum(ex)}",
        f"equal the record {cnt}",
        ok,
    )


def group_C4(R, repo):
    """Two other integrators on the Newtonian family."""
    _, _, y0, m, T = load_family(repo)
    n = y0.shape[1]
    yT = taylor(series_nbody, y0, m, T)
    dop = np.array(
        [
            solve_ivp(
                rhs_plain,
                (0, T[i]),
                y0[:, i],
                method="DOP853",
                rtol=3e-14,
                atol=1e-15,
                args=tuple(m[:, i]),
            ).y[:, -1]
            for i in range(n)
        ]
    ).T
    sub = range(0, n, 14)
    reb = top(*[np.abs(rebound_final(y0[:, i], m[:, i], T[i]) - yT[:, i]) for i in sub])
    dd, c = top(np.abs(dop - yT)), CRITERIA["integrators_agree"]
    R.add(
        "C4",
        "Three different integration methods give the same final state",
        f"Taylor vs SciPy DOP853 (all) and REBOUND IAS15 ({len(sub)} members)",
        f"max state difference {dd:.1e} (DOP853), {reb:.1e} (IAS15); DOP853 max closure {top(np.abs(dop-y0)):.1e}",
        f"<= {c:g}",
        top(dd, reb) <= c,
    )


def group_C12(R, repo):
    """Independent regeneration from the one disclosed, rounded, equal-mass root."""
    _, par, _, m, T = load_family(repo)
    q, steps = regenerate(m)
    e = top(np.abs(q - np.array([par["x1"], par["v1"], par["v2"], T])))
    c = CRITERIA["regenerated_parameters"]
    R.add(
        "C12",
        "The family follows from the single disclosed equal-mass root by continuation in the masses",
        f"own Gauss-Newton corrector and straight-line mass homotopy ({steps} corrector sweeps); only the masses are taken from the catalogue",
        f"max parameter difference from the native catalogue {e:.1e}",
        f"<= {c:g}",
        e <= c,
    )


def group_P2(R, repo):
    """Production propagator on the catalogue and on spatial orbits outside the project's corpus."""
    _, _, y0, m, T = load_family(repo)
    ys, ms, Ts = spatial_triples(12)
    e1 = top(np.abs(production_n3bp(repo, y0, m, T) - taylor(series_nbody, y0, m, T)))
    e2 = top(
        np.abs(production_n3bp(repo, ys, ms, Ts) - taylor(series_nbody, ys, ms, Ts))
    )
    c = CRITERIA["production_n3bp"]
    R.add(
        "P2",
        "WP1Q-N3BP-v1: the final state of the production 18D propagator is accurate",
        "project propagate_dop853 vs own Taylor on 169 planar members (one period) and 12 random inclined 3D triples "
        "(10 time units; these go beyond the project's corpus); final state only",
        f"max error {e1:.1e} (planar), {e2:.1e} (3D)",
        f"<= {c:g} (project gate)",
        top(e1, e2) <= c,
    )


def section_tangents(m):
    """d(state)/d(x1, v1, v2) for the barycentred section; exact because the map is affine."""
    zero = np.zeros(m.shape[1])
    b = section_state(m, zero, zero, zero)
    return np.stack(
        [
            section_state(m, zero + (k == 0), zero + (k == 1), zero + (k == 2)) - b
            for k in range(3)
        ],
        axis=1,
    )


def regenerate(m, stages=(0.0, 0.03, 0.1, 0.25, 0.45, 0.7, 1.0)):
    """Follow the orbit from equal masses to every target along m(s) = 1 + s (m - 1).

    Each stage is predicted by polynomial extrapolation of the last three solutions and
    corrected by Gauss-Newton on the closure of all 18 coordinates.
    """
    n = m.shape[1]
    root = np.array(
        [-0.37200864, 1.21800411, 0.45310805, 7.53971451]
    )  # disclosed in the project's specification
    known, sweeps = [], 0
    for k, s in enumerate(stages):
        ms = 1 + (m - 1) * s
        last = known[-3:]
        q = (
            np.repeat(root[:, None], n, axis=1)
            if not last
            else sum(
                v * np.prod([(s - b) / (a - b) for b, _ in last if b != a])
                for a, v in last
            )
        )
        for _ in range(4 if k == len(stages) - 1 else 3):
            y = section_state(ms, *q[:3])
            dy = section_tangents(ms)
            f, D = taylor(series_nbody, y, ms, q[3], tangents=dy)
            for i in range(n):
                A = np.column_stack(
                    [D[:, :, i] - dy[:, :, i], rhs_plain(0, f[:, i], *ms[:, i])]
                )
                q[:, i] -= np.linalg.lstsq(A, (f - y)[:, i], rcond=None)[0]
            sweeps += 1
        known.append((s, q.copy()))
    return q, sweeps


def spatial_triples(n):
    """Random inner binary (separation about 1) plus an inclined outer body at 3 to 4."""
    rng = np.random.default_rng(20260721)
    ys, ms = [], []
    for _ in range(n):
        m = rng.uniform(0.5, 1.5, 3)
        r, v = np.zeros((3, 3)), np.zeros((3, 3))

        def rel(a, M):
            u, w = np.linalg.qr(rng.normal(size=(3, 2)))[0].T
            return a * u, math.sqrt(M / a) * rng.uniform(0.9, 1.1) * w

        d, dv = rel(rng.uniform(0.9, 1.1), m[0] + m[1])
        D, Dv = rel(rng.uniform(3, 4), m.sum())
        r[0], r[1], r[2] = -d * m[1] / (m[0] + m[1]), d * m[0] / (m[0] + m[1]), D
        v[0], v[1], v[2] = -dv * m[1] / (m[0] + m[1]), dv * m[0] / (m[0] + m[1]), Dv
        r -= m @ r / m.sum()
        v -= m @ v / m.sum()
        ys.append(np.concatenate([r.ravel(), v.ravel()]))
        ms.append(m)
    return np.array(ys).T, np.array(ms).T, np.full(n, 10.0)


# ------------------------------------------------------------------------ running
# name: (function, time limit in s, checks it must deliver); longest first
PARTS = {
    "regeneration": (group_C12, 240, "C12"),
    "extended precision and production CR3BP": (group_AX, 240, "A5b A7 P1"),
    "production N3BP": (group_P2, 240, "P2"),
    "other integrators": (group_C4, 240, "C4"),
    "Newtonian family": (
        group_C,
        240,
        "C1 C2 C3 C5 C6 C7 C8 C9 C10 C11 C13 C14 C15 C16 C17",
    ),
    "JPL corpus": (
        group_A,
        240,
        "A1 A2 A3 A4 A5 A5a A5c A5d A6 A8 A9 A10 A11 A12 A13 A13a A14",
    ),
    "native Lyapunov orbits": (group_B, 240, "B1 B2 B3 B4 B5 B6"),
    "reference integrator": (group_S, 240, "S1 S2 S3 S4"),
}
EXPECTED = sorted(
    (id for p in PARTS.values() for id in p[2].split()),
    key=lambda s: ("SABCP".index(s[0]), int(re.sub(r"\D", "", s)), s),
)


def run_part(name, repo, conn):
    """Worker process: run one part and send its checks, then 'done' or the error."""
    try:
        PARTS[name][0](Report(conn.send, repo), Path(repo))
        conn.send(("done", None))
    except BaseException as exc:
        traceback.print_exc()
        conn.send(("error", clean(f"{type(exc).__name__}: {exc}", repo)))


def run_all(repo, jobs, time_limit):
    """Run all parts in `jobs` processes.  Returns checks, findings, errors and times by part."""
    ctx = multiprocessing.get_context("spawn")
    start, todo, running = time.monotonic(), list(PARTS), {}
    checks, findings, errors, seconds = {}, [], {}, {}
    while todo or running:
        while todo and len(running) < jobs:
            name = todo.pop(0)
            recv, send = ctx.Pipe(duplex=False)
            proc = ctx.Process(
                target=run_part, args=(name, str(repo), send), daemon=True
            )
            proc.start()
            send.close()
            running[recv] = (name, proc, time.monotonic())
        for conn in wait(list(running), timeout=0.5):
            name, proc, t = running[conn]
            try:
                kind, data = conn.recv()
            except EOFError:
                proc.join(5)
                kind, data = (
                    "error",
                    f"worker process ended with exit code {proc.exitcode}",
                )
            if kind == "check":
                checks[data["id"]] = data
                print(
                    f"{'PASS' if data['passed'] else 'FAIL'}  {data['id']}  {data['observed']}",
                    flush=True,
                )
            elif kind == "finding":
                findings.append(data)
            else:
                if kind == "error":
                    errors[name] = data
                seconds[name] = round(time.monotonic() - t, 1)
                del running[conn]
                proc.join(5)
        now = time.monotonic()
        for conn, (name, proc, t) in list(running.items()):
            if now - t > PARTS[name][1] or now - start > time_limit:
                proc.kill()
                errors[name] = f"stopped after {now - t:.0f} s (time limit)"
                seconds[name] = round(now - t, 1)
                del running[conn]
        if now - start > time_limit:
            errors.update({name: "not started before the time limit" for name in todo})
            todo = []
    return checks, findings, errors, seconds


def result(checks, findings, errors, seconds, wall, jobs, unfinished="did not finish"):
    """The output record.  Every expected check appears; one without a result is a failure."""
    part = {id: name for name, p in PARTS.items() for id in p[2].split()}
    rows = [
        checks.get(id)
        or dict(
            id=id,
            claim_tested="not evaluated",
            method=f"part '{part[id]}'",
            observed=f"NO RESULT: {errors.get(part[id], unfinished)}",
            criterion="the check must run",
            passed=False,
            kind="not_run",
            criterion_post_hoc=id in POST_HOC,
        )
        for id in EXPECTED
    ]
    failed = [c["id"] for c in rows if not c["passed"]]
    evaluated = {c["id"] for c in rows if c["kind"] != "not_run"}
    known = {
        id: text
        for id, (text, bound) in KNOWN_FAILURES.items()
        if id in failed and id in evaluated and bound not in failed
    }
    versions = dict(
        python=sys.version.split()[0],
        numpy=np.__version__,
        mpmath=mp.__version__,
        gmpy2=gmpy2.version() if gmpy2 else None,
    )
    return dict(
        work_package="WP1",
        all_passed=not failed and not errors,
        checks_total=len(rows),
        checks_passed=len(rows) - len(failed),
        failed=failed,
        known_failures=known,
        unexpected_failures=[id for id in failed if id not in known],
        errors=errors,
        post_hoc_checks=sum(c["criterion_post_hoc"] for c in rows),
        checks=rows,
        findings=sorted(findings, key=lambda f: f["title"]),
        criteria=CRITERIA,
        criteria_changes=CRITERIA_CHANGES,
        not_tested=NOT_TESTED,
        versions=versions,
        processes=jobs,
        seconds=round(wall, 1),
        seconds_by_part=seconds,
    )


def main():
    p = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    p.add_argument("--repo", default=str(Path(__file__).resolve().parents[3]))
    p.add_argument("--output", required=True)
    p.add_argument(
        "--jobs", type=int, default=2, help="worker processes (2 to 4 are useful)"
    )
    p.add_argument(
        "--time-limit", type=float, default=540, help="seconds for the whole run"
    )
    a = p.parse_args()
    t0, output = time.monotonic(), Path(a.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    save = lambda out: output.write_text(json.dumps(out, indent=1) + "\n")
    save(
        result({}, [], {}, {}, 0, a.jobs, "run was interrupted")
    )  # replaces an older result until this run is complete
    try:
        got = run_all(Path(a.repo).resolve(), max(1, a.jobs), a.time_limit)
    except Exception as exc:
        traceback.print_exc()
        got = {}, [], {"scheduler": clean(f"{type(exc).__name__}: {exc}", a.repo)}, {}
    out = result(*got, time.monotonic() - t0, a.jobs)
    save(out)
    print(
        f"{out['checks_passed']}/{out['checks_total']} checks passed in {out['seconds']} s"
        + (f"; failed: {', '.join(out['failed'])}" if out["failed"] else "")
        + (
            f"; unexpected: {', '.join(out['unexpected_failures'])}"
            if out["unexpected_failures"]
            else ""
        )
        + (f"; errors: {out['errors']}" if out["errors"] else "")
    )
    sys.exit(not out["all_passed"])


if __name__ == "__main__":
    main()
