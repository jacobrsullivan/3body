#!/usr/bin/env python
"""Independent check of the WP3 null result, with planted-truth power tests.

WHAT IS BEING CHECKED
    WP3 searched a finite library of 285 rotation- and permutation-symmetric
    functions on the Newtonian three-body phase space and reports that, once
    the known L^2 (total angular momentum squared) is removed, nothing else in
    the library is conserved.  A null result is only worth something if the
    search could have found an integral.  This script asks four questions.

      A  Is the null true?       Exact arithmetic, code written from the
                                 published library definition only.
      B  Do the numbers agree?   50-digit recomputation of the singular values
                                 on the project's own frozen states.
      C  Do the decision         Conserved quantities are planted, openly and
         functions have power?   in disguise, in the project's per-domain
                                 decision functions, which must flag them;
                                 wrong physics must not be flagged.
      D  Does the campaign as    The frozen campaign's own main() is run on
         a whole have power?     planted truth.  It does NOT name a candidate:
                                 a faulty readiness gate stops it as INVALID.
                                 wp3_corrected_decision.py repairs the rule.
                                 The defect cannot produce a false null.

THE LIBRARY
    With body c as origin and a, b the other two: X1=x_a-x_c, X2=x_b-x_c,
    W1=p_a, W2=p_b (zero total momentum).  Take the ten dot products of these
    four vectors, all monomials of degree 1 or 2 in them times parameters
    {E, s2=m1m2+m2m3+m3m1, s3=m1m2m3} up to combined degree 2, average over the
    six labellings (a,b,c), and divide by 1, r12 r23 r31, or the moment of
    inertia.  95 numerators x 3 denominators = 285.

SEPARATION
    Section A and B's reference side import nothing from the project; B does
    start from the project's data files.  The project's code appears only
    behind the classes ProjectCode and Campaign, as the object under test.
    Frozen files are read, never written.  Nothing is written except --output
    and a temporary folder that is deleted.

RUNNING IT
    Use the environment in ../environment-decision.yml; the project's matrices
    must be rebuilt byte for byte.  Three independent parts run in worker
    processes, each with a time limit.  The JSON is always written: a check
    that could not be completed is recorded as failed, with the reason.
    With NumPy 2.2.6 on Apple silicon (the project's Python 3.11 environment)
    RuntimeWarnings such as "divide by zero encountered in matmul" can appear.
    They are false alarms of that NumPy and Apple's linear algebra library:
    the same warnings appear for ordinary random matrices, whose product agrees
    with exact arithmetic to rounding.  Nothing relies on this: the rebuilt
    matrices are compared with their frozen SHA-256, and a NaN or infinity
    among the observed values fails its check.

Every numerical limit is in the CRITERIA table.  CRITERIA_CHANGES lists what
was altered or added after the first run, and why; those checks carry
"post_hoc": true.
"""

from __future__ import annotations

import argparse
from fractions import Fraction
import contextlib
from dataclasses import replace
import io
from itertools import (
    combinations_with_replacement,
    permutations,
    product as itertools_product,
)
import json
import math
import multiprocessing
import os
from pathlib import Path
import queue
import random
import sys
import tempfile
import time
import traceback

for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_name, "1")  # the parallelism is in the worker processes

import mpmath
import numpy as np
from scipy.integrate import solve_ivp

sys.dont_write_bytecode = True  # leave no cache files in the repository

import wp3_corrected_decision as corrected_rule


CRITERIA = {
    # A: exact arithmetic
    "library_rank": 75,  # 3 x (3 linear x 4 params + 13 quadratic) S3 invariants
    "structural_zeros": 36,
    "conserved_dimension": 1,  # L^2 and nothing else
    "conserved_dimension_with_H": 2,
    "wrong_physics_dimensions": (
        1,
        0,
    ),  # inverse-cube central force, force with a sideways part
    # B: recomputation on frozen states
    "matrix_agreement": 1e-7,  # RMS per column; WP1 states are re-integrated here
    "exact_state_matrix_agreement": 1e-11,
    "sigma_relative_agreement": 1e-6,
    "exact_zero_at_50_digits": 1e-20,
    "fresh_sigma_min": 1e-4,  # a million times the project's 1e-10 threshold
    "l2_identity": 1e-10,
    "gap_over_uncertainty": 1e4,  # frozen values were visible when this was set
    "zero_combinations": 174,  # 249 active columns - 75
    "representative_difference_min": 1e-2,
    "representative_function_agreement": 1e-9,
    "scale_magnitude_agreement": 1e-9,
    "artefact_repaired_agreement": 1e-6,
    "artefact_factor_min": 20,
    # C: project decision functions
    "planted_sigma_max": 1e-10,  # the project's own threshold, before any guard
    "planted_function_residual": 1e-6,
    "disguise_min_drift": 1e-2,  # every disguised column must itself be non-conserved
    "limit_must_detect_at": 1e-11,
    "limit_must_reject_at": 1e-4,
    "v1_planted_count": 12,  # Lx,Ly,Lz each times 1,E,s2,s3
    "v1_raw_value_max": 1e-8,
    "v1_gap_min": 1e-3,
    # D: whole campaign
    "lower_bound_agreement": 1e-9,  # this machine against the frozen file, relative
}

CRITERIA_CHANGES = [
    "C8, changed after the first run. Original criterion: all 12 planted values <= 1e-10 before any guard. It FAILED: "
    "only 8 of 12 were (largest 2.06e-10). The project's actual rule subtracts a rounding guard (5e-5 here) before "
    "comparing with 1e-10, and under that rule all 12 are flagged. C8 now tests the project's actual rule; the "
    "outcome of the original criterion is still computed and printed in its 'observed' field.",
    "B7, extended after the first run (made stricter): v2's own order of operations is now also run with only the "
    "tolerance corrected, to separate the two possible causes. It had passed in its original form.",
    "C8, tightened after independent review. Before: 12 values flagged by the guarded rule as restated in this script, and a "
    "gap after them (passed). That put almost no limit on the size of the planted values and did not identify the "
    "functions. Now the decision is taken by the project's own search_quotient_modes, the 12 raw values must also be "
    "<= 1e-8, all 12 functions must lie in the span of the 12 angular-momentum entries, and the 13th must not. The "
    "1e-8 limit was set knowing the largest value is 2.06e-10.",
    "B6, extended after independent review. Before: the replay-side vector came from an optional external file (passed with and "
    "without it). Now it is recomputed here by running the v2 campaign's own search function, and the sign and size of "
    "the fitted scale are compared for three SVD backends. If the recomputed vector is bit-identical to the frozen one, as it may be "
    "on the original host, there is no coefficient difference to explain and only the function test applies to it.",
    "A1, extended after independent review (made stricter): the symmetry count, which gives the upper bound 75 that A2 relies on, is now "
    "computed and must equal the computed rank. Before, it was only mentioned. A1 and A2 had passed in their original form.",
    "D1 to D5, added after independent review, which found from the code that the whole campaign would report a planted "
    "integral as INVALID. Their expected outcomes were therefore known in advance. The corrected rule was also written then; it "
    "is not preregistered. The earlier 20-check version claimed power for 'the search' without testing the campaign status.",
    "B3, B7, A3, A4 and C8: limits that were written inside the checks (1e-20; 1e-6 and 20; 2; 1 and 0; 1e-10) were moved into "
    "the table. Values unchanged.",
    "All checks, made stricter: any NaN or infinity among the observed values now fails the check. In the earlier version B1 could "
    "have ignored a NaN; none occurred.",
    "D5, extended after a second independent review (made stricter). Before: the enumeration and the main() runs only, all of them "
    "consistent files (passed: 2662 cases, 0 disagreements about a null). The review edited a result file so that its smallest "
    "values were zero to rounding while its null flag still said True: the frozen rule returned INVALID and the corrected rule returned a null, against "
    "its own description. wp3_corrected_decision.py now recomputes the flag, the bound and the spread from the recorded values "
    "and refuses a file that contradicts itself. That file and eight other altered ones are now part of D5 and must be refused under both rules. "
    "The enumeration also contains the next number above the guard, so that a waiver even slightly wider than the guard is "
    "caught (3456 cases). No campaign result was affected.",
    "Not a change, but disclosed: the B4 limit (ratio >= 1e4) was chosen after the frozen values had been seen.",
]
POST_HOC = {
    "A1_library_size",
    "B6_coefficients_not_unique",
    "B7_superseded_v2_spectrum",
    "C8_v1_rediscovers_angular_momentum",
    "D1_campaign_defect",
    "D2_frozen_result_unchanged",
    "D3_corrected_rule_names_candidate",
    "D4_corrected_rule_rejects_wrong_physics",
    "D5_defect_cannot_fake_a_null",
}

DPS = 50
SEED = 20261223


# --------------------------------------------------------------------------
# The library, written from its definition. Works on float64 arrays and on
# object arrays (Fraction, mpf, or integers modulo a prime).
# --------------------------------------------------------------------------

GRAM_PAIRS = list(combinations_with_replacement(range(4), 2))  # X1,X2,W1,W2
PARAM_MONOMIALS = [(), (0,), (1,), (2,)]  # 1, E, s2, s3
NUMERATORS = []  # (gram indices, param indices)
for _g in range(10):
    for _q in PARAM_MONOMIALS:
        NUMERATORS.append(((_g,), _q))
for _pair in combinations_with_replacement(range(10), 2):
    NUMERATORS.append((_pair, ()))
FEATURES = [(d, g, q) for d in range(3) for g, q in NUMERATORS]
PAIRS = ((0, 1), (1, 2), (2, 0))


def dot(u, v):
    return u[:, 0] * v[:, 0] + u[:, 1] * v[:, 1] + u[:, 2] * v[:, 2]


def cross(u, v):
    return np.stack(
        [
            u[:, 1] * v[:, 2] - u[:, 2] * v[:, 1],
            u[:, 2] * v[:, 0] - u[:, 0] * v[:, 2],
            u[:, 0] * v[:, 1] - u[:, 1] * v[:, 0],
        ],
        axis=1,
    )


def accelerations(x, m, r, law="newton"):
    """Acceleration of each body. The non-newton laws are deliberate errors."""
    a = [0 * x[:, 0, :] for _ in range(3)]
    for k, (i, j) in enumerate(PAIRS):
        d = x[:, j, :] - x[:, i, :]
        if law in ("newton", "noncentral"):
            w = 1 / (r[k] * r[k] * r[k])
        elif law == "inverse_cube":  # wrong, but still central
            w = 1 / (r[k] * r[k] * r[k] * r[k])
        else:
            raise ValueError(law)
        if law == "noncentral":  # sideways part: exerts a torque
            turned = np.stack([-d[:, 1], d[:, 0], 0 * d[:, 2]], axis=1)
            d = d + turned / 2
        a[i] = a[i] + (m[:, j] * w)[:, None] * d
        a[j] = a[j] - (m[:, i] * w)[:, None] * d
    return np.stack(a, axis=1)


def energy_parts(x, v, m, r):
    kinetic = sum(m[:, i] * dot(v[:, i, :], v[:, i, :]) for i in range(3)) / 2
    potential = sum(m[:, i] * m[:, j] / r[k] for k, (i, j) in enumerate(PAIRS))
    return kinetic, potential  # H = kinetic - potential


def evaluate(x, v, m, r, E, law="newton", clock=True):
    """Library values and chain-rule time derivatives.

    x, v: (n,3,3); m: (n,3); r: [r12,r23,r31]; E: energy parameter (n,).
    With clock=True, derivatives are per unit of the project's regularised
    time, i.e. multiplied by r12 r23 r31.
    Returns V, D (n,285) and a dict with L^2, H, U and their derivatives.
    """
    a = accelerations(x, m, r, law)
    p, dp = m[:, :, None] * v, m[:, :, None] * a
    s2 = m[:, 0] * m[:, 1] + m[:, 1] * m[:, 2] + m[:, 2] * m[:, 0]
    s3 = m[:, 0] * m[:, 1] * m[:, 2]
    params = [E, s2, s3]

    sums = None
    for first, second, origin in permutations(range(3)):
        vec = [
            x[:, first] - x[:, origin],
            x[:, second] - x[:, origin],
            p[:, first],
            p[:, second],
        ]
        rate = [
            v[:, first] - v[:, origin],
            v[:, second] - v[:, origin],
            dp[:, first],
            dp[:, second],
        ]
        G = [dot(vec[i], vec[j]) for i, j in GRAM_PAIRS]
        dG = [dot(rate[i], vec[j]) + dot(vec[i], rate[j]) for i, j in GRAM_PAIRS]
        linear = [(G[g], dG[g]) for g in range(10)]
        quadratic = [
            (G[g] * G[h], dG[g] * G[h] + G[g] * dG[h])
            for g, h in combinations_with_replacement(range(10), 2)
        ]
        terms = linear + quadratic
        sums = (
            terms
            if sums is None
            else [(s + t, ds + dt) for (s, ds), (t, dt) in zip(sums, terms)]
        )
    means = [(s / 6, ds / 6) for s, ds in sums]
    numerators = []
    for g in range(10):
        for q in PARAM_MONOMIALS:
            factor = params[q[0]] if q else 1
            numerators.append((means[g][0] * factor, means[g][1] * factor))
    numerators += means[10:]

    product = r[0] * r[1] * r[2]
    dproduct = 0 * product
    for k, (i, j) in enumerate(PAIRS):
        dproduct = dproduct + product * dot(x[:, i] - x[:, j], v[:, i] - v[:, j]) / (
            r[k] * r[k]
        )
    M = m[:, 0] + m[:, 1] + m[:, 2]
    # I = sum_{i<j} m_i m_j r_ij^2 / M
    inertia = sum(m[:, i] * m[:, j] * r[k] * r[k] for k, (i, j) in enumerate(PAIRS)) / M
    dinertia = (
        2
        * sum(
            m[:, i] * m[:, j] * dot(x[:, i] - x[:, j], v[:, i] - v[:, j])
            for i, j in PAIRS
        )
        / M
    )
    columns, rates = [], []
    for den, dden in ((None, None), (product, dproduct), (inertia, dinertia)):
        for n, dn in numerators:
            if den is None:
                columns.append(n), rates.append(dn)
            else:
                columns.append(n / den), rates.append(
                    (dn * den - n * dden) / (den * den)
                )

    L = sum(cross(x[:, i], p[:, i]) for i in range(3))
    dL = sum(cross(x[:, i], dp[:, i]) for i in range(3))
    T, U = energy_parts(x, v, m, r)
    dT = sum(dot(p[:, i], a[:, i]) for i in range(3))
    dU = 0 * U
    for k, (i, j) in enumerate(PAIRS):
        dU = dU - m[:, i] * m[:, j] * dot(x[:, i] - x[:, j], v[:, i] - v[:, j]) / (
            r[k] * r[k] * r[k]
        )
    speed = product if clock else product / product
    V = np.stack(columns, axis=1)
    D = np.stack(rates, axis=1) * speed[:, None]
    extra = {
        "L2": dot(L, L),
        "dL2": 2 * dot(L, dL) * speed,
        "H": T - U,
        "dH": (dT - dU) * speed,
        "U": U,
        "dU": dU * speed,
    }
    return V, D, extra


# --------------------------------------------------------------------------
# Exact arithmetic: rank modulo a large prime.
#
# For a matrix of rational numbers, rank modulo a prime never exceeds the true
# rank. So "derivative matrix has rank 74 mod p" is a proof that at most
# 75-74 = 1 independent library function is conserved.
# --------------------------------------------------------------------------

P = 2**61 - 1


class Mod:
    """Integer modulo P, just enough arithmetic for evaluate()."""

    __slots__ = ("n",)

    def __init__(self, n):
        self.n = n % P

    @staticmethod
    def _of(o):
        return o.n if isinstance(o, Mod) else int(o)

    def __add__(self, o):
        return Mod(self.n + self._of(o))

    __radd__ = __add__

    def __sub__(self, o):
        return Mod(self.n - self._of(o))

    def __rsub__(self, o):
        return Mod(self._of(o) - self.n)

    def __mul__(self, o):
        return Mod(self.n * self._of(o))

    __rmul__ = __mul__

    def __neg__(self):
        return Mod(-self.n)

    def __truediv__(self, o):
        return Mod(self.n * pow(self._of(o), -1, P))

    def __rtruediv__(self, o):
        return Mod(self._of(o) * pow(self.n, -1, P))


def residue(q):
    if isinstance(q, Mod):
        return q.n
    q = Fraction(q)
    return q.numerator * pow(q.denominator, -1, P) % P


def echelon(matrix):
    """Row echelon form modulo P. Returns (rank, pivot columns)."""
    rows = [[residue(e) for e in row] for row in matrix]
    pivots, top = [], 0
    for col in range(len(rows[0])):
        hit = next((i for i in range(top, len(rows)) if rows[i][col]), None)
        if hit is None:
            continue
        rows[top], rows[hit] = rows[hit], rows[top]
        inv = pow(rows[top][col], -1, P)
        lead = [e * inv % P for e in rows[top]]
        rows[top] = lead
        for i in range(top + 1, len(rows)):
            f = rows[i][col]
            if f:
                rows[i] = [(e - f * l) % P for e, l in zip(rows[i], lead)]
        pivots.append(col)
        top += 1
        if top == len(rows):
            break
    return top, pivots


def rank(matrix):
    return echelon(matrix)[0]


def rational_states(count, rng):
    """States with rational coordinates AND rational mutual distances.

    Any triangle is, up to rotation, (a,0),(b,0),(0,h); choosing
    a = h(1-t^2)/(2t) makes the slanted sides rational. Velocities are
    arbitrary rational 3-vectors, so the motion is genuinely spatial.
    """

    def q(lo=1, hi=30):
        return Fraction(rng.randint(lo, hi), rng.randint(1, 12))

    xs, vs, ms, rs = [], [], [], []
    while len(xs) < count:
        h, t, u = q(), q(), q()
        a, b = h * (1 - t * t) / (2 * t), -h * (1 - u * u) / (2 * u)
        if a == b:
            continue
        side_a, side_b = h * (1 + t * t) / (2 * t), h * (1 + u * u) / (2 * u)
        m = [q(), q(), q()]
        vel = [[q() - q() for _ in range(3)] for _ in range(2)]
        vel.append([-(m[0] * vel[0][k] + m[1] * vel[1][k]) / m[2] for k in range(3)])
        zero = Fraction(0)
        xs.append([[a, zero, zero], [b, zero, zero], [zero, h, zero]])
        vs.append(vel), ms.append(m)
        rs.append([abs(a - b), side_b, side_a])
    x, v, m = (np.array(z, dtype=object) for z in (xs, vs, ms))
    r = [np.array([row[k] for row in rs], dtype=object) for k in range(3)]
    return x, v, m, r


def level_states(count, masses, energy, rng):
    """Random points modulo P with prescribed masses and prescribed energy.

    A square root mod P gives the distances and the velocity scale. Because P
    is prime and these square roots are nonzero, each point lifts to a genuine
    solution over the P-adic numbers, so the rank bound still applies.
    """

    def root(n):
        s = pow(n, (P + 1) // 4, P)
        return s if s and s * s % P == n % P else None

    m = [residue(k) for k in masses]
    E = residue(energy)
    xs, vs, rs = [], [], []
    while len(xs) < count:
        x = [[rng.randrange(P) for _ in range(3)] for _ in range(3)]
        r = [
            root(sum((x[i][k] - x[j][k]) ** 2 for k in range(3)) % P) for i, j in PAIRS
        ]
        if None in r:
            continue
        v = [[rng.randrange(P) for _ in range(3)] for _ in range(2)]
        inv = pow(m[2], -1, P)
        v.append([-(m[0] * v[0][k] + m[1] * v[1][k]) * inv % P for k in range(3)])
        T = sum(m[i] * sum(c * c for c in v[i]) for i in range(3)) * pow(2, -1, P) % P
        U = sum(m[i] * m[j] * pow(r[k], -1, P) for k, (i, j) in enumerate(PAIRS)) % P
        scale = root((E + U) * pow(T, -1, P) % P) if T else None
        if scale is None:
            continue
        xs.append(x), rs.append(r)
        vs.append([[c * scale % P for c in row] for row in v])
    lift = np.vectorize(Mod, otypes=[object])
    x, v = lift(np.array(xs, dtype=object)), lift(np.array(vs, dtype=object))
    mm = lift(np.array([m] * count, dtype=object))
    return (
        x,
        v,
        mm,
        [lift(np.array([row[k] for row in rs], dtype=object)) for k in range(3)],
    )


def l2_coefficients():
    """|L|^2 in library coordinates, from Lagrange's identity.

    With body c at the origin L = X1 x W1 + X2 x W2, and
    (a x b).(c x d) = (a.c)(b.d) - (a.d)(b.c).
    """
    gram = {pair: k for k, pair in enumerate(GRAM_PAIRS)}

    def g(i, j):
        return gram[(min(i, j), max(i, j))]

    out = np.zeros(len(FEATURES), dtype=object)

    def add(p, q, c):
        out[FEATURES.index((0, (min(p, q), max(p, q)), ()))] += c

    for i in (0, 1):
        for j in (0, 1):
            add(g(i, j), g(2 + i, 2 + j), 1)
            add(g(i, 2 + j), g(2 + i, j), -1)
    return out


# --------------------------------------------------------------------------
# Generalised singular values in 50-digit arithmetic.
#
# sigma = RMS(df/dt) / STD(f), minimised over library functions f. Working in
# 75 explicitly independent columns removes any numerical rank decision. L^2
# is taken as the first column and projected out in the STD inner product.
# --------------------------------------------------------------------------


def to_mp(array):
    return np.vectorize(mpmath.mpf, otypes=[object])(array)


def generalised_spectrum(V, D, weights, keep_first=False):
    """Ascending sigma for columns of V, first column projected out."""
    w = to_mp(np.asarray(weights, dtype=object))
    w = w / w.sum()
    centred = V - (w[:, None] * V).sum(axis=0)
    scale = [mpmath.sqrt(s) for s in (w[:, None] * centred * centred).sum(axis=0)]
    centred, D = centred / scale, D / scale
    B = centred.T.dot(w[:, None] * centred)
    A = D.T.dot(w[:, None] * D)
    n = len(scale)
    # Cholesky B = C C^T; then the matrix C^-1 A C^-T, leading row belongs to L^2
    C = np.array([[mpmath.mpf(0)] * n for _ in range(n)], dtype=object)
    for j in range(n):
        s = B[j, j] - (C[j, :j].dot(C[j, :j]) if j else 0)
        C[j, j] = mpmath.sqrt(s)
        for i in range(j + 1, n):
            C[i, j] = (B[i, j] - (C[i, :j].dot(C[j, :j]) if j else 0)) / C[j, j]

    def forward(R):
        X = R.copy()
        for i in range(n):
            if i:
                X[i] = X[i] - C[i, :i].dot(X[:i])
            X[i] = X[i] / C[i, i]
        return X

    K = forward(forward(A).T)
    start = 0 if keep_first else 1
    K = K[start:, start:]
    K = mpmath.matrix((K + K.T).tolist()) / 2
    values = sorted(mpmath.eigsy(K, eigvals_only=True))
    return [mpmath.sqrt(max(e, 0)) for e in values]


# --------------------------------------------------------------------------
# The project's frozen states, rebuilt here from its data files.
# --------------------------------------------------------------------------


def number(s):
    return float.fromhex(s) if isinstance(s, str) and "0x" in s.lower() else float(s)


def flow(_, y, m):
    x, v = y[:9].reshape(1, 3, 3), y[9:]
    r = [np.sqrt(dot(x[:, i] - x[:, j], x[:, i] - x[:, j])) for i, j in PAIRS]
    return np.concatenate([v, accelerations(x, m[None, :], r)[0].ravel()])


def frozen_states(validation, split):
    """Dimensionless states (G = M = 1, centre of mass at rest at the origin)."""

    def load(path):
        return json.loads((validation / path).read_text())

    spatial = "wp3-spatial-validation-v2/"
    definitions = {
        c["case_id"]: c
        for c in load(spatial + "data/qualification_corpus.json")["cases"]
    }
    trajectories = {
        c["case_id"]: c for c in load(spatial + f"results/{split}.json")["cases"]
    }
    orbits = {
        c["candidate_id"]: c
        for c in load("wp1-catalogue-n3bp-validation/data/native_catalogue.json")[
            "candidates"
        ]
    }
    rows, groups, families = [], [], []
    for case in load("wp3-multi-candidate-v1/data/search_corpus.json")["cases"]:
        if case["split"] != split:
            continue
        kind = case["source_kind"]
        if kind == "qualified_external_trajectory":
            m = np.array(
                [
                    float(z)
                    for z in definitions[case["source_case_id"]]["masses_decimal"]
                ]
            )
            table = trajectories[case["source_case_id"]]["oracle"]["states_decimal"]
            states = [
                np.array(table[k], dtype=float) for k in case["checkpoint_indices"]
            ]
        elif kind == "deterministic_spatial_collocation":
            m = np.array(case["masses"], dtype=float)
            states = [
                np.concatenate(
                    [np.ravel(case["positions"]), np.ravel(case["velocities"])]
                )
            ]
        else:
            orbit = orbits[case["candidate_id"]]
            q = orbit["parameters"]
            m = np.array([number(q[k]) for k in ("m1", "m2", "m3")])
            times = number(q["period"]) * np.array(case["checkpoint_fractions"])
            start = np.array([number(z) for z in orbit["state18"]])
            states = list(
                solve_ivp(
                    flow,
                    (0, times[-1]),
                    start,
                    args=(m,),
                    method="DOP853",
                    t_eval=times,
                    rtol=3e-14,
                    atol=1e-16,
                ).y.T
            )
        M, length = m.sum(), float(case["length_scale"])
        time_unit = np.sqrt(length**3 / M)
        first_energy = None
        for y in states:
            x, v = y[:9].reshape(3, 3), y[9:].reshape(3, 3)
            x = (x - m @ x / M) / length
            v = (v - m @ v / M) * time_unit / length
            mu = m / M
            if first_energy is None:
                r = [np.linalg.norm(x[i] - x[j]) for i, j in PAIRS]
                T, U = energy_parts(
                    x[None], v[None], mu[None], [np.array([k]) for k in r]
                )
                first_energy = float(T[0] - U[0])
            rows.append((x, v, mu, first_energy))
            groups.append(case["case_id"]), families.append(case["source_family"])
    # equal weight per family, per group within family, per point within group
    weights = np.array(
        [
            1.0
            / (
                len(set(families))
                * len({g for g, f in zip(groups, families) if f == fam})
                * groups.count(g)
            )
            for g, fam in zip(groups, families)
        ]
    )
    x, v, m, E = (np.array([row[k] for row in rows]) for k in range(4))
    return x, v, m, E, weights / weights.sum()


def challenge_states(validation):
    cases = json.loads(
        (
            validation / "wp3-multi-candidate-v2-resolution/data/challenge_corpus.json"
        ).read_text()
    )["cases"]
    get = lambda key: np.array(
        [[[Fraction(c) for c in row] for row in case[key]] for case in cases],
        dtype=object,
    )
    m = np.array(
        [[Fraction(c) for c in case["masses"]] for case in cases], dtype=object
    )
    return get("positions"), get("velocities"), m


def fresh_states(count, seed):
    """New random spatial states, never seen by the project; mixed masses."""
    rng = np.random.default_rng(seed)
    m = rng.uniform(0.1, 1.0, (count, 3))
    m[: count // 4] = 1 / 3
    m /= m.sum(axis=1, keepdims=True)
    x = rng.normal(0, 0.8, (count, 3, 3))
    v = rng.normal(0, 0.7, (count, 3, 3))
    return x, v, m


def evaluate_mp(x, v, m, E=None, **options):
    """Same library, 50 digits, with centre-of-mass motion removed exactly."""
    x, v, m = (
        np.vectorize(
            lambda q: (
                mpmath.mpf(q.numerator) / q.denominator
                if isinstance(q, Fraction)
                else mpmath.mpf(q)
            ),
            otypes=[object],
        )(z)
        for z in (x, v, m)
    )
    M = m.sum(axis=1)[:, None]
    x = x - ((m[:, :, None] * x).sum(axis=1) / M)[:, None, :]
    v = v - ((m[:, :, None] * v).sum(axis=1) / M)[:, None, :]
    root = np.vectorize(mpmath.sqrt, otypes=[object])
    r = [root(dot(x[:, i] - x[:, j], x[:, i] - x[:, j])) for i, j in PAIRS]
    if E is None:
        T, U = energy_parts(x, v, m, r)
        E = T - U
    else:
        E = to_mp(E)
    return evaluate(x, v, m, r, E, **options)


def evaluate_float(x, v, m, E, **options):
    r = [np.sqrt(dot(x[:, i] - x[:, j], x[:, i] - x[:, j])) for i, j in PAIRS]
    return evaluate(x, v, m, r, E, **options)


# --------------------------------------------------------------------------
# OBJECT UNDER TEST: the project's own code. Read-only use.
# --------------------------------------------------------------------------

DRIVERS = ("numpy", "gesdd", "gesvd")
SPLITS = ("development", "calibration", "challenge")


class ProjectCode:
    """Drives the project's per-domain decision functions on matrices supplied by us."""

    def __init__(self, repo):
        self.validation = repo / "validation-external"
        sys.path[:0] = [str(repo), str(self.validation)]
        from validation_external_import import campaign_module
        from src.python.wp3_exploration_v3 import search as search_v3

        self.module = campaign_module
        self.search_v3 = search_v3
        self.kq = campaign_module(
            self.validation
            / "wp3-multi-candidate-v2-known-quotient/scripts/run_search.py",
            "_demo_kq",
        )
        self.resolution = self.kq._load_source_runner()
        self.v2 = self.resolution._load_source_runner()
        t = self.load("wp3-multi-candidate-v2-known-quotient/search_spec.json")[
            "thresholds"
        ]
        self.threshold = float(t["candidate_lie_rms_max"])
        self.options = {
            k: float(t[k])
            for k in (
                "value_rank_relative_tolerance",
                "nuisance_derivative_rank_relative_tolerance",
                "singular_cluster_relative_tolerance",
                "singular_cluster_absolute_tolerance",
                "svd_backward_error_factor",
            )
        }

    def load(self, path):
        return json.loads((self.validation / path).read_text())

    def project_matrices(self):
        """Matrices exactly as the project builds them, and whether hashes match."""
        runner = self.resolution
        self.rows = runner._rebuild_source_rows(
            self.load("wp3-multi-candidate-v2-resolution/qualification_spec.json")
        )
        dev, cal = self.rows
        hashes = self.load("wp3-multi-candidate-v2/results/search_results.json")[
            "matrix_hashes"
        ]
        identical = all(
            runner._matrix_sha256(a) == hashes[k]
            for a, k in (
                (dev.values, "training_values_full"),
                (dev.derivatives, "training_derivatives_full"),
                (cal.values, "calibration_values_full"),
                (cal.derivatives, "calibration_derivatives_full"),
            )
        )
        cases = self.load(
            "wp3-multi-candidate-v2-resolution/data/challenge_corpus.json"
        )["cases"]
        self.challenge = [runner._challenge_production(c) for c in cases]
        return {
            "development": (dev.values, dev.derivatives),
            "calibration": (cal.values, cal.derivatives),
            "challenge": tuple(np.stack(z) for z in zip(*self.challenge)),
        }, identical

    def decide(self, V, D, weights, known, scales):
        """Run fit_known_quotient_spectrum + _domain_summary, three SVD backends."""
        fits = [
            self.kq.fit_known_quotient_spectrum(
                V, D, weights, known, driver=d, feature_scales=scales, **self.options
            )
            for d in DRIVERS
        ]
        summary, candidates = self.kq._domain_summary(
            "demo", fits, np.arange(V.shape[1]), V.shape[1], self.threshold
        )
        directions = [
            np.array(c["coefficients"]) for k in candidates for c in k["directions"]
        ]
        return {
            "flagged": len(directions),
            "certified_null": summary["certifies_no_eligible_direction"],
            "sigma_max_backend": worst(
                summary["backend_smallest_generalized_values"].values()
            ),
            "spread": summary["backend_smallest_generalized_relative_spread"],
            "sigma": float(fits[0].generalized_singular_values[0]),
            "guard": worst(f.generalized_spectral_uncertainty for f in fits),
            "directions": directions,
        }

    def replay_v2(self):
        """The superseded v2 campaign's own search, run again here on its own matrices."""
        spec = self.load("wp3-multi-candidate-v2/search_spec.json")
        return self.v2._search_full_library(*self.rows, spec["search"])

    def resolution_directions(self, active, l2_active):
        """The v2 resolution's refit of the same direction with each SVD backend."""
        dev = self.rows[0]
        out = {}
        for driver in DRIVERS:
            fit = self.resolution.generalized_direction(
                dev.values[:, active],
                dev.derivatives[:, active],
                dev.group_ids,
                dev.family_ids,
                l2_active,
                driver=driver,
                value_rank_relative_tolerance=1e-11,
            )
            out[driver] = np.zeros(285)
            out[driver][active] = fit["raw_coefficients"]
        return out

    def v1_rows(self):
        """Development rows of the earlier spinor-chart search (v1)."""
        runner = self.module(
            self.validation / "wp3-multi-candidate-v1/scripts/run_search.py", "_demo_v1"
        )
        s = "wp3-spatial-validation-v2/"
        by = lambda path, table, key: {c[key]: c for c in self.load(path)[table]}
        return runner._combine(
            runner._build_atlas_rows(
                "development",
                self.load("wp3-multi-candidate-v1/data/search_corpus.json"),
                spatial_definitions=by(
                    s + "data/qualification_corpus.json", "cases", "case_id"
                ),
                spatial_results=by(s + "results/development.json", "cases", "case_id"),
                wp1_candidates=by(
                    "wp1-catalogue-n3bp-validation/data/native_catalogue.json",
                    "candidates",
                    "candidate_id",
                ),
            )
        )

    def v1_search(self, rows, known):
        """v1's own search_quotient_modes with a given known list.

        The candidate rule there uses only the singular values, clusters and
        guard of the main fit, which are passed on complete. The rest is
        per-mode diagnostics, cut down to save about 5 minutes: the leave-one-
        family-out refits reuse the main fit, only the first 40 of 1480
        modes are described (more than 40 candidates would raise an error),
        and the calibration arguments receive the development rows.
        """
        from src.python.wp3_multi_v1 import feature_names

        q = self.load("wp3-multi-candidate-v1/search_spec.json")["search"]
        names = {
            "candidate_lie_rms_max": "candidate_combined_constraint_rms_max",
            "candidate_gauge_lie_rms_max": "candidate_combined_constraint_rms_max",
        }
        numbers = {
            k: float(q[names.get(k, k)])
            for k in (
                "value_rank_relative_tolerance",
                "singular_cluster_relative_tolerance",
                "singular_cluster_absolute_tolerance",
                "svd_backward_error_factor",
                "candidate_lie_rms_max",
                "candidate_gauge_lie_rms_max",
                "calibration_ratio_floor",
                "calibration_to_training_max",
                "family_fold_subspace_projection_min",
                "calibration_trajectory_drift_max",
                "gauge_orbit_spread_max",
            )
        }
        groups = {
            f"{split}_{kind}": getattr(rows, kind)
            for split in ("training", "calibration")
            for kind in ("group_ids", "family_ids", "point_ids")
        }
        module, main_fit = self.search_v3, []
        original = module._fit

        def fit_once(*args, **options):
            if not main_fit:
                fit = original(*args, **options)
                main_fit.append(
                    replace(
                        fit,
                        raw_coefficients=fit.raw_coefficients[:40],
                        normalized_coefficients=fit.normalized_coefficients[:40],
                    )
                )
            return main_fit[0]

        module._fit = fit_once
        try:
            result = module.search_quotient_modes(
                *(rows.values, rows.constraints, rows.constraints) * 2,
                feature_names=feature_names(),
                known_module=known,
                mode_count=int(q["mode_count"]),
                fold_mode_count=int(q["fold_mode_count"]),
                **groups,
                **numbers,
            )
        finally:
            module._fit = original
        return result, main_fit[0]


class Campaign:
    """Runs the frozen known-quotient campaign's own main(), start to finish.

    Everything that decides the outcome is the campaign's code: lock and
    prerequisite checks, both domain functions, all readiness gates and the
    final status. Changed in memory only:
      - the rebuilt source matrices are cached between runs;
      - a plant, if given, edits the matrices at the entrance of the fit;
      - outside the declared decision environment the runtime check, which
        would stop main() before any result, is skipped and this is reported.
    """

    def __init__(self, project):
        self.kq, self.root = (
            project.kq,
            project.validation / "wp3-multi-candidate-v2-known-quotient",
        )
        runner = project.resolution
        cases = project.load(
            "wp3-multi-candidate-v2-resolution/data/challenge_corpus.json"
        )["cases"]
        cached = {
            json.dumps(c, sort_keys=True): pair
            for c, pair in zip(cases, project.challenge)
        }
        runner._rebuild_source_rows = lambda spec: project.rows
        runner._challenge_production = lambda case: cached[
            json.dumps(case, sort_keys=True)
        ]
        self.kq._load_source_runner = lambda: runner
        common = self.kq._load_common()
        self.runtime_check_skipped = False
        expected = project.load(
            "wp3-multi-candidate-v2-known-quotient/search_spec.json"
        )["decision_runtime"]
        try:
            common.verify_decision_runtime(expected)
        except RuntimeError:
            self.runtime_check_skipped = True
            common.verify_decision_runtime = lambda declared: {
                "skipped": "not the decision environment"
            }
        self.kq._load_common = lambda: common

    def run(self, plant=None):
        """Returns the dictionary main() writes. plant(split, V, D, known, scales) edits the fit's input."""
        original, split_of = self.kq.fit_known_quotient_spectrum, {
            288: "development",
            144: "calibration",
            192: "challenge",
        }

        def fit(V, D, weights, known, *, feature_scales, **options):
            if plant:
                V, D, known, feature_scales = plant(
                    split_of[len(V)], V, D, known, feature_scales
                )
            return original(
                V, D, weights, known, feature_scales=feature_scales, **options
            )

        argv = sys.argv
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "search_results.json"
            sys.argv = [
                "run_search.py",
                "--spec",
                str(self.root / "search_spec.json"),
                "--lock",
                str(self.root / "reports/wp3_multi_v2_kq_search_lock.json"),
                "--output",
                str(output),
            ]
            self.kq.fit_known_quotient_spectrum = fit
            try:
                with contextlib.redirect_stdout(io.StringIO()):
                    self.kq.main()
            finally:
                sys.argv, self.kq.fit_known_quotient_spectrum = argv, original
            return json.loads(output.read_text())


# --------------------------------------------------------------------------
# Small numerical helpers
# --------------------------------------------------------------------------


def worst(values):
    """Largest value; unlike max(), never hides a NaN."""
    return float(np.max(np.array(list(values), dtype=float)))


def rms(a, w):
    return (
        np.sqrt(np.sum(w[:, None] * a**2, axis=0))
        if a.ndim == 2
        else np.sqrt(np.sum(w * a**2))
    )


def std(f, w):
    return rms(f - np.sum(w * f), w)


def misfit(f, basis, w):
    """Part of f not explained by the given functions plus a constant, relative to STD(f)."""
    A = (
        np.column_stack([np.ones_like(f)] + [b / rms(b, w) for b in basis])
        * np.sqrt(w)[:, None]
    )
    b = f * np.sqrt(w)
    return float(
        np.linalg.norm(b - A @ np.linalg.lstsq(A, b, rcond=None)[0]) / std(f, w)
    )


def symmetric_invariant_counts():
    """Numbers of S3-invariant linear and quadratic forms in the ten dot products.

    Character count (Burnside/Molien). S3 acts on (X1,X2) and on (W1,W2) by its
    2-dimensional representation: traces 2, 0, -1 on the identity, the three
    swaps and the two 3-cycles. For symmetric squares the trace is
    (t(g)^2 + t(g^2)) / 2. No use is made of the computed rank.
    """
    size, square = (1, 3, 2), (0, 0, 2)  # class sizes; class of g^2
    sym2 = lambda t: [Fraction(t[c] ** 2 + t[square[c]], 2) for c in range(3)]
    count = lambda t: sum(n * c for n, c in zip(size, t)) / 6
    gram = sym2([4, 0, -2])  # X's and W's: twice (2,0,-1)
    return int(count(gram)), int(count(sym2(gram)))


# --------------------------------------------------------------------------
# A. exact arithmetic
# --------------------------------------------------------------------------

C = CRITERIA


def exact_library(rng):
    """Library at 120 rational states: values, rates, extras, live columns, basis."""
    x, v, m, r = rational_states(120, rng)
    T, U = energy_parts(x, v, m, r)
    V, D, extra = evaluate(x, v, m, r, T - U)
    zero = [
        j
        for j in range(285)
        if all(e == 0 for e in V[:, j]) and all(e == 0 for e in D[:, j])
    ]
    active = [j for j in range(285) if j not in zero]
    _, pivots = echelon(np.column_stack([extra["L2"], V]))
    basis = [j - 1 for j in pivots if j > 0]  # 74 columns completing L^2 to a basis
    return (x, v, m, r, T - U), V, D, extra, active, basis


def section_a(check, notes, repo):
    rng = random.Random(SEED)
    L2 = l2_coefficients()
    (x, v, m, r, E), V, D, extra, active, _ = exact_library(rng)
    rank_v, zeros = rank(V), 285 - len(active)
    linear, quadratic = symmetric_invariant_counts()
    bound = 3 * (4 * linear + quadratic)
    check(
        "A1_library_size",
        "The 285 declared functions (249 not identically zero) span how many independent functions?",
        "Lower bound: exact rational evaluation at 120 random spatial states with rational distances, rank modulo 2^61-1. Upper bound: character count of the S3 invariants",
        f"declared {V.shape[1]}, identically zero {zeros}, independent {rank_v}; symmetry count 3 x (4 x {linear} + {quadratic}) = {bound}",
        f"{C['structural_zeros']} zero columns, rank {C['library_rank']} and symmetry count {C['library_rank']}",
        zeros == C["structural_zeros"] and rank_v == C["library_rank"] == bound,
        "reference",
    )

    rank_d = rank(D)
    l2_value_exact = all(a == b for a, b in zip(V.dot(L2), extra["L2"]))
    l2_rate_exact = all(a == 0 for a in D.dot(L2))
    check(
        "A2_exact_null",
        "Nothing in the library except L^2 is conserved by the equations of motion used here",
        "Rank of the exact time-derivative matrix at the same states. That rank is a lower bound on the true one, and the function space has dimension at most 75 by the symmetry count in A1 (25 invariant numerators x 3 denominators), so the conserved space has dimension at most 75 - 74 = 1. No numerical threshold. By itself this does not test the force law, since L^2 is conserved for any central force; A3 and B1 tie it to Newton's law",
        f"derivative rank {rank_d} of {bound}: conserved dimension {bound - rank_d}; L^2 in library exactly: {l2_value_exact}; dL^2/dt = 0 exactly: {l2_rate_exact}",
        f"conserved dimension {C['conserved_dimension']}, and L^2 is it",
        bound - rank_d == C["conserved_dimension"] and l2_value_exact and l2_rate_exact,
        "reference",
    )

    with_h, dwith_h = np.column_stack([V, extra["H"]]), np.column_stack(
        [D, extra["dH"]]
    )
    conserved_h = rank(with_h) - rank(dwith_h)
    check(
        "A3_exact_finds_energy",
        "The exact test finds a second integral when one is present",
        "Append the total energy H to the library and repeat A2. H is conserved only if the force law is Newton's",
        f"conserved dimension {conserved_h}",
        f"conserved dimension {C['conserved_dimension_with_H']}",
        conserved_h == C["conserved_dimension_with_H"],
        "positive_control",
    )

    dimensions = []
    for law in ("inverse_cube", "noncentral"):
        Vw, Dw, ew = evaluate(x, v, m, r, E, law=law)
        dimensions.append(
            rank(np.column_stack([Vw, ew["H"]])) - rank(np.column_stack([Dw, ew["dH"]]))
        )
    check(
        "A4_exact_wrong_physics",
        "The exact test rejects integrals that the dynamics does not have",
        "Same library plus Newtonian H, under two wrong force laws: inverse-cube central (keeps L^2, breaks H) and a reciprocal force with a sideways part (breaks both)",
        f"conserved dimension: inverse-cube {dimensions[0]}, sideways {dimensions[1]}",
        "{} and {}".format(*C["wrong_physics_dimensions"]),
        tuple(dimensions) == C["wrong_physics_dimensions"],
        "negative_control",
    )

    levels = {}
    for masses in ((1, 1, 1), (1, 1, 2), (3, 4, 5)):
        for energy in (-1, 0, 1):
            xs, vs, ms, rs = level_states(110, masses, energy, rng)
            Vl, Dl, _ = evaluate(
                xs, vs, ms, rs, np.array([Mod(energy)] * 110, dtype=object)
            )
            ones = np.array([[1]] * 110, dtype=object)
            levels[f"m={masses},E={energy}"] = (
                rank(np.hstack([ones, Vl])) - 1 - rank(Dl)
            )
    check(
        "A5_fixed_energy_and_mass",
        "No integral is hidden by pooling different masses and energies (stricter than the project's claim)",
        "Repeat A2 separately on single energy surfaces for single mass triples: non-constant conserved dimension (points modulo 2^61-1). Here the size of the function space is the computed rank, certain only up to a negligible chance",
        levels,
        f"{C['conserved_dimension']} (L^2) on every one of the nine surfaces",
        len(levels) == 9
        and all(k == C["conserved_dimension"] for k in levels.values()),
        "reference",
    )


# --------------------------------------------------------------------------
# B to D share the project's matrices and the states rebuilt here.
# --------------------------------------------------------------------------


class Shared:
    def __init__(self, repo):
        _, V, _, _, active, basis = exact_library(random.Random(SEED))
        if len(basis) != 74 or len(active) != 249:
            raise ArithmeticError("L^2 plus 74 library columns do not form a basis")
        self.active, self.basis, self.L2 = active, basis, l2_coefficients()
        self.l2_active = self.L2[active].astype(float)
        # a live column that carries no L^2 and whose removal loses no function
        self.spare = next(
            k
            for k in reversed(range(249))
            if self.l2_active[k] == 0 and rank(np.delete(V, active[k], axis=1)) == 75
        )
        self.project = ProjectCode(repo)
        self.matrices, self.identical = self.project.project_matrices()
        validation = self.project.validation
        self.states = {split: frozen_states(validation, split) for split in SPLITS[:2]}
        self.challenge = challenge_states(validation)
        fx, fv, fm = (np.array(z, dtype=float) for z in self.challenge)
        fr = [np.sqrt(dot(fx[:, i] - fx[:, j], fx[:, i] - fx[:, j])) for i, j in PAIRS]
        fT, fU = energy_parts(fx, fv, fm, fr)
        self.states["challenge"] = (fx, fv, fm, fT - fU, np.full(len(fx), 1 / len(fx)))
        self.frozen = self.project.load(
            "wp3-multi-candidate-v2-known-quotient/results/search_results.json"
        )
        self.domains, self.wrong = {}, {}
        for name, (sx, sv, sm, sE, w) in self.states.items():
            e = evaluate_float(sx, sv, sm, sE)[2]
            e["H_times_L2"] = e["H"] * e["L2"]
            e["dH_times_L2"] = e["dH"] * e["L2"] + e["H"] * e["dL2"]
            self.domains[name] = (*[a[:, active] for a in self.matrices[name]], e, w)
            self.wrong[name] = {
                law: evaluate_float(sx, sv, sm, sE, law=law)
                for law in ("inverse_cube", "noncentral")
            }
        self.scale_dev = rms(
            self.domains["development"][0], self.domains["development"][3]
        )

    def dev_rms(self, f):
        return rms(f, self.domains["development"][3])


def section_b(check, notes, s):
    project, matrices, states, active, basis, L2 = (
        s.project,
        s.matrices,
        s.states,
        s.active,
        s.basis,
        s.L2,
    )

    def reduced(Vx, Dx, ex):
        return (
            np.column_stack([ex["L2"], Vx[:, basis]]),
            np.column_stack([ex["dL2"], Dx[:, basis]]),
        )

    own_mp, difference, spectra = {}, {}, {}
    for name, (sx, sv, sm, sE, w) in states.items():
        own_mp[name] = (
            evaluate_mp(*s.challenge)
            if name == "challenge"
            else evaluate_mp(sx, sv, sm, sE)
        )
        Vm, Dm, em = own_mp[name]
        spectra[name] = generalised_spectrum(*reduced(Vm, Dm, em), w)
        difference[name] = worst(
            np.max(
                rms(mine.astype(float)[:, active] - theirs[:, active], w)
                / rms(theirs[:, active], w)
            )
            for mine, theirs in ((Vm, matrices[name][0]), (Dm, matrices[name][1]))
        )
    check(
        "B1_library_matrices",
        "The project evaluates the library and its Newtonian derivatives correctly",
        "Own evaluator (50 digits) on states rebuilt from the project's data files, compared with the project's matrices; worst relative RMS over all 249 columns, values and derivatives",
        {
            **{k: float(f"{d:.3g}") for k, d in difference.items()},
            "project_matrices_match_frozen_sha256": s.identical,
        },
        f"<= {C['matrix_agreement']} (development, calibration), <= {C['exact_state_matrix_agreement']} (challenge, exact states)",
        difference["development"] <= C["matrix_agreement"]
        and difference["calibration"] <= C["matrix_agreement"]
        and difference["challenge"] <= C["exact_state_matrix_agreement"],
        "reference",
    )

    frozen = s.frozen
    table, agree = {}, True
    for name in SPLITS:
        theirs = np.array(
            frozen["search"]["domains"][name]["fits"][0]["generalized_singular_values"]
        )
        mine = np.array([float(k) for k in spectra[name]])
        if len(mine) != len(theirs):
            raise ArithmeticError(
                f"{name}: {len(mine)} own values against {len(theirs)} frozen ones"
            )
        spread = worst(np.abs(mine / theirs - 1))
        table[name] = {
            "independent_smallest": mine[0],
            "frozen_smallest": theirs[0],
            "relative_difference_smallest": abs(mine[0] / theirs[0] - 1),
            "worst_relative_difference_all_74": spread,
        }
        agree &= spread <= C["sigma_relative_agreement"]
    check(
        "B2_singular_values",
        "The frozen generalised singular values (how fast the best remaining function drifts) are correct",
        "Own 50-digit generalised eigenvalue solve in 75 independent columns with L^2 projected out; no rank tolerance involved",
        table,
        f"all 74 values in all three domains within {C['sigma_relative_agreement']} relative",
        agree,
        "reference",
    )

    nx, nv, nm = fresh_states(300, SEED)
    fresh, uniform = {}, np.full(300, 1 / 300)
    for label, clock in (("regularised_time", True), ("physical_time", False)):
        Vf, Df, ef = evaluate_mp(nx, nv, nm, clock=clock)
        everything = generalised_spectrum(
            *reduced(Vf, Df, ef), uniform, keep_first=True
        )
        fresh[label] = {
            "smallest": float(everything[0]),
            "second": float(everything[1]),
        }
    fresh_values, fresh_l2 = Vf, ef["L2"]
    check(
        "B3_fresh_states",
        "The null is not special to the project's chosen states or time variable",
        "300 new random spatial states; full spectrum including L^2, in both time variables",
        fresh,
        f"smallest <= {C['exact_zero_at_50_digits']} (that is L^2, exact to rounding at 50 digits); second >= {C['fresh_sigma_min']}",
        all(
            f["smallest"] <= C["exact_zero_at_50_digits"]
            and f["second"] >= C["fresh_sigma_min"]
            for f in fresh.values()
        ),
        "reference",
    )

    sigma_min = -worst(-float(k[0]) for k in spectra.values())
    guard = worst(
        f["generalized_spectral_uncertainty"]
        for d in frozen["search"]["domains"].values()
        for f in d["fits"]
    )
    check(
        "B4_threshold_robust",
        "The null does not depend on the choice of the 1e-10 threshold",
        "Gap between the smallest drift found and the project's largest stated numerical uncertainty",
        {
            "smallest_sigma": sigma_min,
            "largest_uncertainty": guard,
            "ratio": sigma_min / guard,
            "rounding_noise_of_known_L2": worst(frozen["known_lie_metrics"].values()),
            "meaning": f"any threshold up to {sigma_min:.1e} gives the same null. The per-domain rule subtracts the uncertainty first, so its effective limit is about {guard:.0e} on development, not 1e-10 (see C5)",
        },
        f"ratio >= {C['gap_over_uncertainty']}",
        sigma_min / guard >= C["gap_over_uncertainty"],
        "reference",
    )

    # ---- B5-B7. the superseded v2 candidate --------------------------------
    old = project.load("wp3-multi-candidate-v2/results/search_results.json")["search"]
    c_old = np.array(old["modes"][0]["coefficients"], dtype=float)

    def l2_misfit(coefficients, Vx, l2):
        f = Vx.dot(to_mp(coefficients))
        k = (f * l2).sum() / (l2 * l2).sum()
        return float(k), float(mpmath.sqrt(((f - k * l2) ** 2).sum() / (f * f).sum()))

    s_challenge, e_challenge = l2_misfit(
        c_old, own_mp["challenge"][0], own_mp["challenge"][2]["L2"]
    )
    s_fresh, e_fresh = l2_misfit(c_old, fresh_values, fresh_l2)
    l2_float = L2.astype(float)
    cosine = (
        abs(float(np.dot(c_old, l2_float)))
        / np.linalg.norm(c_old)
        / np.linalg.norm(l2_float)
    )
    check(
        "B5_first_candidate_is_L2",
        "The direction flagged by the first v2 search is L^2 in disguise",
        "Frozen coefficient vector evaluated in 50 digits against |sum x cross p|^2 on the 192 challenge states and on 300 states the project never saw",
        {
            "scale_challenge": s_challenge,
            "scale_fresh": s_fresh,
            "relative_misfit_challenge": e_challenge,
            "relative_misfit_fresh": e_fresh,
            "coefficient_cosine_with_L2": cosine,
        },
        f"both misfits <= {C['l2_identity']}",
        e_challenge <= C["l2_identity"] and e_fresh <= C["l2_identity"],
        "reference",
    )

    # Frozen vector, the same search run again here, and the same fit with columns reordered.
    dev_v, dev_d = (a[:, active] for a in matrices["development"])
    w_dev = states["development"][4]
    order = np.random.default_rng(SEED).permutation(len(active))
    refit = project.search_v3._fit(
        dev_v[:, order],
        dev_d[:, order],
        w_dev,
        {"L2": s.l2_active[order]},
        value_rank_relative_tolerance=1e-11,
        singular_cluster_relative_tolerance=1e-8,
        singular_cluster_absolute_tolerance=1e-12,
        svd_backward_error_factor=16.0,
        return_mode_count=None,
    )
    c_new = np.zeros(285)
    c_new[np.array(active)[order]] = refit.raw_coefficients[0]
    replay = project.replay_v2()
    c_replay = np.array(replay["modes"][0]["coefficients"], dtype=float)
    unit = {
        k: c / l2_misfit(c, fresh_values, fresh_l2)[0]
        for k, c in (
            ("frozen", c_old),
            ("search_run_again_here", c_replay),
            ("columns_reordered", c_new),
        )
    }
    comparison, ok = {}, True
    for k in ("search_run_again_here", "columns_reordered"):
        gap = unit[k] - unit["frozen"]
        coefficient_gap = float(np.linalg.norm(gap) / np.linalg.norm(unit["frozen"]))
        function_gap = float(
            mpmath.sqrt(
                ((fresh_values.dot(to_mp(gap))) ** 2).sum() / (fresh_l2**2).sum()
            )
        )
        same_bits = k == "search_run_again_here" and bool(
            np.array_equal(c_replay, c_old)
        )
        comparison[k] = {
            "coefficient_change": coefficient_gap,
            "function_change": function_gap,
            "bit_identical_to_frozen": same_bits,
        }
        ok &= (
            same_bits or coefficient_gap >= C["representative_difference_min"]
        ) and function_gap <= C["representative_function_agreement"]
    recorded = project.load(
        "wp3-multi-candidate-v2-resolution-v2/results/resolution_results.json"
    )["direction_summaries"]
    scales = {
        k: {
            "frozen": recorded[k]["training_scale"],
            "here": l2_misfit(c, fresh_values, fresh_l2)[0],
        }
        for k, c in project.resolution_directions(active, s.l2_active).items()
    }
    scale_gap = worst(abs(abs(q["here"] / q["frozen"]) - 1) for q in scales.values())
    independent = C["library_rank"]
    check(
        "B6_coefficients_not_unique",
        "Why a replay gives different coefficients, and sometimes the opposite sign, for the same v2 candidate",
        "249 active columns span 75 functions, so 174 coefficient combinations are identically zero and the coefficients are arbitrary along them. The v2 campaign's own search is run again here on its own matrices, and its fit once more with the columns reordered. Each vector is scaled to L^2 and compared with the frozen one, as coefficients and as a function on 300 fresh states. The fitted scale of the v2 resolution is recomputed for each SVD backend: its sign follows the largest coefficient, which is itself arbitrary",
        {
            "identically_zero_combinations": len(active) - independent,
            **comparison,
            "fitted_scale": scales,
            "largest_relative_difference_of_scale_magnitude": scale_gap,
        },
        f"{C['zero_combinations']} zero combinations; coefficients differ by >= {C['representative_difference_min']} (unless bit-identical), functions by <= {C['representative_function_agreement']} (relative); scale magnitudes agree to {C['scale_magnitude_agreement']}",
        len(active) - independent == C["zero_combinations"]
        and ok
        and scale_gap <= C["scale_magnitude_agreement"],
        "reference",
    )

    # Why the superseded v2 spectrum above rank 1 is not physical.
    scale = rms(dev_v, w_dev)
    A = np.sqrt(w_dev)[:, None] * (
        dev_v / scale - np.sum(w_dev[:, None] * dev_v / scale, axis=0)
    )
    Q = np.sqrt(w_dev)[:, None] * dev_d / scale
    _, sv, R = np.linalg.svd(A, full_matrices=True)
    # v2's order of operations: first drop the L^2 coefficient direction, then split off the zero combinations
    direction = scale * s.l2_active
    complement = np.linalg.svd(direction[None, :], full_matrices=True)[2][1:].T
    _, s2, R2 = np.linalg.svd(A @ complement, full_matrices=True)

    def spectrum(derivative, singular, right, drop_noise_directions):
        """75 generalised singular values, optionally projecting out the 'nuisance' directions."""
        seen, unseen = derivative @ right[:75].T, derivative @ right[75:].T
        left, noise, _ = np.linalg.svd(unseen, full_matrices=False)
        if drop_noise_directions:
            seen = seen - left @ (left.T @ seen)
        return np.sort(np.linalg.svd(seen / singular[:75], compute_uv=False)), noise[
            0
        ] / np.linalg.norm(derivative)

    clean_values, noise_level = spectrum(Q, sv, R, False)
    v2_noisy, _ = spectrum(Q @ complement, s2, R2, True)
    v2_fixed, _ = spectrum(Q @ complement, s2, R2, False)
    v2_second = old["generalized_lie_value_singular_values"][1]
    truth = table["development"]["frozen_smallest"]
    near, factor = C["artefact_repaired_agreement"], C["artefact_factor_min"]
    check(
        "B7_superseded_v2_spectrum",
        "The second value 2.905e-4 in the superseded v2 result is a rounding artefact; 5.064e-2 is right",
        "Derivatives of the 174 zero combinations are pure rounding noise. v2 kept them because its tolerance is relative to the noise itself (wp3_exploration_v3/search.py, nuisance_rank); projecting them out deletes that many random directions from 288 rows. Reproduced here with own SVD, with and without that projection. The quotient order is why L^2 itself survived in v2; it is not the cause of the wrong values above rank 1",
        {
            "noise_level_relative_to_signal": float(noise_level),
            "frozen_v2_nuisance_rank": old["value_nuisance_derivative_rank"],
            "frozen_v2_second": v2_second,
            "v2_second_when_run_again_here": replay[
                "generalized_lie_value_singular_values"
            ][1],
            "own_second_v2_order_noise_projected_out": float(v2_noisy[1]),
            "own_second_v2_order_noise_ignored": float(v2_fixed[1]),
            "own_second_no_quotient": float(clean_values[1]),
            "known_quotient_frozen": truth,
        },
        f"ignoring the noise: within {near} of the known-quotient value, also in v2's order; projecting it out: at least {factor}x too small, as in v2",
        abs(clean_values[1] / truth - 1) <= near
        and abs(v2_fixed[1] / truth - 1) <= near
        and v2_noisy[1] < truth / factor
        and v2_second < truth / factor,
        "reference",
    )
    notes["frozen_against_replay"] = {
        "compare": "statuses, gates, the known-quotient values, and the v2 candidate as a function",
        "do_not_compare": "v2 coefficients, every v2 singular value above rank 1, and the sign of the v2 resolution scale: they depend on rounding",
    }


def section_c(check, notes, s):
    project, domains, scale_dev = s.project, s.domains, s.scale_dev

    def augmented(name, key):
        Vx, Dx, e, w = domains[name]
        return np.column_stack([Vx, e[key]]), np.column_stack([Dx, e["d" + key]]), e, w

    def report(result):
        return {
            "flagged_directions": result["flagged"],
            "certified_null": bool(result["certified_null"]),
            "sigma_smallest": result["sigma_max_backend"],
            "guard": result["guard"],
            "backend_relative_spread": result["spread"],
        }

    known_l2, known_last = np.append(s.l2_active, 0.0), np.append(0 * s.l2_active, 1.0)
    baseline = {
        n: report(project.decide(Vx, Dx, w, s.l2_active, scale_dev))
        for n, (Vx, Dx, _, w) in domains.items()
    }
    check(
        "C1_baseline_not_flagged",
        "With only non-conserved functions left the project's domain functions flag nothing",
        "Project functions fit_known_quotient_spectrum and _domain_summary, unmodified library, L^2 removed",
        baseline,
        "0 flagged and null certified in all three domains",
        len(baseline) == 3
        and all(
            b["flagged_directions"] == 0 and b["certified_null"]
            for b in baseline.values()
        ),
        "negative_control",
    )

    def found(result, Vx, truth_basis, w):
        """Exactly one direction, below the raw threshold, and equal to the planted truth."""
        out = report(result)
        fits = [misfit(Vx @ c, truth_basis, w) for c in result["directions"]]
        out["function_misfit"] = worst(fits) if fits else None
        good = (
            result["flagged"] == 1
            and result["sigma_max_backend"] <= C["planted_sigma_max"]
            and out["function_misfit"] <= C["planted_function_residual"]
        )
        return out, good

    scale_h = np.append(scale_dev, s.dev_rms(domains["development"][2]["H"]))
    criterion_found = (
        f"exactly 1 direction flagged in all three domains, sigma <= {C['planted_sigma_max']} in every "
        f"SVD backend, recovered function equals the planted one (modulo the removed one) to {C['planted_function_residual']}. "
        "Per-domain result only: the backend_relative_spread shown would fail the campaign's 1e-6 gate, see D1"
    )

    out, good = {}, True
    for name in domains:
        Vh, Dh, e, w = augmented(name, "H")
        out[name], g = found(
            project.decide(Vh, Dh, w, known_last, scale_h), Vh, [e["H"], e["L2"]], w
        )
        good &= g
    check(
        "C2_rediscover_L2",
        "If L^2 is not removed, the per-domain functions flag it",
        "Append energy H and declare H (not L^2) as the known integral; L^2 stays hidden among the 249 columns",
        out,
        criterion_found,
        good,
        "positive_control",
    )

    out, good = {}, True
    for name in domains:
        Vh, Dh, e, w = augmented(name, "H")
        out[name], g = found(
            project.decide(Vh, Dh, w, known_l2, scale_h), Vh, [e["H"], e["L2"]], w
        )
        good &= g
    check(
        "C3_find_planted_energy",
        "A conserved column outside the library is flagged by the per-domain functions when added",
        "Append H = T - U with chain-rule derivative; remove L^2 as the project does",
        out,
        criterion_found,
        good,
        "positive_control",
    )

    out, good = {}, True
    rng_np = np.random.default_rng(SEED)
    mix = np.linalg.qr(rng_np.normal(size=(250, 250)))[0]
    for label in ("H", "H_times_L2"):
        Vh, _, _, w = augmented("development", label)
        plain_scale = rms(Vh, w)
        mixed_scale = rms(Vh / plain_scale @ mix, w)
        for name in domains:
            Vh, Dh, e, w = augmented(name, label)
            Vq, Dq = Vh / plain_scale @ mix, Dh / plain_scale @ mix
            drift = float(np.min(rms(Dq, w) / np.array([std(c, w) for c in Vq.T])))
            entry, g = found(
                project.decide(
                    Vq, Dq, w, mix.T @ (plain_scale * known_l2), mixed_scale
                ),
                Vq,
                [e[label], e["L2"]],
                w,
            )
            entry["slowest_single_column_drift"] = drift
            out[f"{label}:{name}"] = entry
            good &= g and drift >= C["disguise_min_drift"]
    check(
        "C4_find_disguised",
        "The per-domain functions flag a conserved quantity even when no single column is conserved",
        "Append H, or the product H L^2, then replace all 250 columns by a random orthogonal mixture of them",
        out,
        criterion_found
        + f"; every mixed column drifts at >= {C['disguise_min_drift']} per unit time",
        good,
        "positive_control",
    )

    limit, good = {}, True
    for name in domains:
        e, w = domains[name][2], domains[name][3]
        rows = []
        for eps in (10.0**-k for k in range(0, 14)):
            f = e["H"] / std(e["H"], w) + eps * e["U"] / std(e["U"], w)
            df = e["dH"] / std(e["H"], w) + eps * e["dU"] / std(e["U"], w)
            res = project.decide(
                np.column_stack([domains[name][0], f]),
                np.column_stack([domains[name][1], df]),
                w,
                known_l2,
                np.append(scale_dev, rms(f, w)),
            )
            rows.append(
                {"contamination": eps, "sigma": res["sigma"], "flagged": res["flagged"]}
            )
            if eps <= C["limit_must_detect_at"] * 1.001:
                good &= res["flagged"] >= 1
            if eps >= C["limit_must_reject_at"] * 0.999:
                good &= res["flagged"] == 0
        limit[name] = {
            "largest_sigma_flagged": max(
                (q["sigma"] for q in rows if q["flagged"]), default=None
            ),
            "smallest_sigma_rejected": min(
                (q["sigma"] for q in rows if not q["flagged"]), default=None
            ),
            "scan": rows,
        }
    check(
        "C5_detection_limit",
        "How nearly conserved must a function be for the per-domain functions to flag it?",
        "Append H + eps U (each scaled to unit spread; U = potential, not in the library) for eps = 1 ... 1e-13",
        limit,
        f"flagged for eps <= {C['limit_must_detect_at']}, not flagged for eps >= {C['limit_must_reject_at']}",
        good,
        "positive_control",
    )

    out = {}
    for name in domains:
        Vu, Du, _, w = augmented(name, "U")
        scale_u = np.append(scale_dev, s.dev_rms(domains["development"][2]["U"]))
        out[f"non-conserved U added:{name}"] = report(
            project.decide(Vu, Du, w, known_l2, scale_u)
        )
        for law, known, tag in (
            ("inverse_cube", known_l2, "H under inverse-cube force"),
            ("noncentral", known_last, "L^2 under sideways force"),
        ):
            Vw, Dw, ew = s.wrong[name][law]
            Vd = s.wrong["development"][law]
            sc = np.append(s.dev_rms(Vd[0][:, s.active]), s.dev_rms(Vd[2]["H"]))
            out[f"{tag}:{name}"] = report(
                project.decide(
                    np.column_stack([Vw[:, s.active], ew["H"]]),
                    np.column_stack([Dw[:, s.active], ew["dH"]]),
                    w,
                    known,
                    sc,
                )
            )
    good = len(out) == 9 and all(
        q["flagged_directions"] == 0 and q["certified_null"] for q in out.values()
    )
    check(
        "C6_reject_wrong_physics",
        "The per-domain functions do not flag functions that are not conserved",
        "(i) add the potential U; (ii) H with derivatives from an inverse-cube force; (iii) L^2 with derivatives from a force with a sideways part",
        out,
        "0 flagged and null certified in all nine cases",
        good,
        "negative_control",
    )

    shuffled = {}
    for name in ("development", "calibration"):
        Vh, Dh, _, w = augmented(name, "H")
        Ds = np.column_stack([col[rng_np.permutation(len(col))] for col in Dh.T])
        shuffled[name] = report(project.decide(Vh, Ds, w, known_last, scale_h))
    notes["shuffle_on_calibration"] = {
        "result": shuffled["calibration"],
        "explanation": "Reported, not scored. Calibration has 144 rows but 174 zero combinations; once shuffling makes "
        "their derivatives nonzero they can cancel any derivative, so the fit flags spuriously. With real "
        "data they vanish (B7), and the error direction is a false alarm, never a missed integral.",
    }
    check(
        "C7_shuffled_derivatives",
        "Scrambled derivatives do not produce a detection",
        "Each derivative column permuted independently over the 288 development states, with L^2 left in the library. Development only; see the note on calibration",
        shuffled["development"],
        "0 flagged and null certified",
        shuffled["development"]["flagged_directions"] == 0
        and shuffled["development"]["certified_null"],
        "negative_control",
    )


def section_d(check, notes, s):
    """The frozen campaign's own main() on real, planted and wrong-physics data."""
    campaign, domains, spare = Campaign(s.project), s.domains, s.spare
    unit_spare = np.eye(249)[spare]

    def plant(value, rate, know_plant=False, law=None):
        """Overwrite the redundant column with value(split); optionally use another force law's library."""

        def edit(split, V, D, known, scales):
            if law:
                V, D = (a[:, s.active] for a in s.wrong[split][law][:2])
                scales = s.dev_rms(s.wrong["development"][law][0][:, s.active])
            V, D, scales = V.copy(), D.copy(), scales.copy()
            V[:, spare], D[:, spare] = value(split), rate(split)
            scales[spare] = s.dev_rms(value("development"))
            return V, D, (unit_spare if know_plant else known), scales

        return edit

    def column(key, law=None):
        source = lambda split: s.wrong[split][law][2] if law else domains[split][2]
        return (lambda split: source(split)[key]), (
            lambda split: source(split)["d" + key]
        )

    h_scale, g_scale = (
        std(z, domains["development"][3])
        for z in (domains["development"][2]["H"], domains["development"][0][:, 0])
    )
    blend = lambda k, key: (
        lambda split: domains[split][2][key] / h_scale
        + domains[split][k][:, 0] / g_scale
    )
    disguise = blend(0, "H"), blend(1, "dH")

    def judge(results):
        old, new = corrected_rule.decide(
            results, corrected=False
        ), corrected_rule.decide(results)
        return {
            "campaign_status": results["status"],
            "frozen_rule_reproduces_it": old["status"] == results["status"],
            "corrected_status": new["status"],
            "candidate_subspaces": new["candidate_subspace_count"],
            "failing_gates": old["blocking_gates"],
            "gates_waived_by_corrected_rule": new["waived_gates"],
            "backend_spread": {
                d: q["backend_smallest_generalized_relative_spread"]
                for d, q in results["search"]["domains"].items()
            },
            "guarded_lower_bounds": new["guarded_lower_bounds"],
        }

    real = judge(campaign.run())
    plants = {
        "H planted": (plant(*column("H")), "H", 0),
        "H hidden inside a drifting column": (plant(*disguise), "H", 1),
        "L^2 not removed": (plant(*column("H"), know_plant=True), "L2", 0),
    }
    planted, matches = {}, True
    for label, (edit, truth, _) in plants.items():
        results = campaign.run(edit)
        planted[label] = judge(results)
        fits = {}
        for subspace in results["search"]["candidate_subspaces"]:
            split = subspace["domain"]
            _, _, e, w = domains[split]
            V = edit(split, *domains[split][:2], s.l2_active, s.scale_dev)[0]
            for q in subspace["directions"]:
                fits.setdefault(split, []).append(
                    misfit(
                        V @ np.array(q["coefficients"])[s.active], [e["H"], e["L2"]], w
                    )
                )
        planted[label]["function_misfit"] = fits
        matches &= set(fits) == set(SPLITS) and all(
            len(q) == 1 and q[0] <= C["planted_function_residual"]
            for q in fits.values()
        )
    hidden = disguise[0], disguise[1]
    planted["H hidden inside a drifting column"]["drift_of_that_column"] = drift = {
        d: float(rms(hidden[1](d), q[3]) / std(hidden[0](d), q[3]))
        for d, q in domains.items()
    }
    drifting = all(q >= C["disguise_min_drift"] for q in drift.values())
    spread_gates = [corrected_rule.SPREAD_GATE.format(d) for d in SPLITS]
    where = (
        "The frozen campaign's main() is executed unedited, locks and prerequisites included, writing to a temporary folder. "
        "The plant replaces one redundant library column (no function is lost) at the entrance of the fit"
    )
    skipped = {"runtime_check_skipped": campaign.runtime_check_skipped}
    check(
        "D1_campaign_defect",
        "DEFECT CONFIRMED: the frozen campaign reports a genuine integral as INVALID, not as a candidate",
        where
        + ". Passing means the defect is demonstrated, not that the campaign is right: every domain names the planted function, yet the gate on the relative spread of the three SVD backends compares rounding noise with rounding noise and fails",
        {**planted, **skipped},
        f"for each of three plants: one candidate per domain, equal to the planted function to {C['planted_function_residual']}; status INVALID_SEARCH_NOT_READY; the three relative-spread gates are the only ones that fail; the disguised column drifts at >= {C['disguise_min_drift']}",
        matches
        and drifting
        and all(
            p["campaign_status"] == corrected_rule.INVALID
            and p["candidate_subspaces"] == 3
            and p["failing_gates"] == spread_gates
            for p in planted.values()
        ),
        "defect_demonstration",
    )

    frozen_bounds = corrected_rule.decide(s.frozen)["guarded_lower_bounds"]
    bound_gap = worst(
        abs(real["guarded_lower_bounds"][d] / frozen_bounds[d] - 1) for d in SPLITS
    )
    on_file = judge(s.frozen)
    check(
        "D2_frozen_result_unchanged",
        "On the real data the corrected rule gives the frozen conclusion with the same lower bounds",
        "Corrected rule applied to the frozen result file and to a new run of the campaign's main() without any plant",
        {
            "frozen_file": on_file,
            "run_again_here": real,
            "largest_relative_difference_of_bounds": bound_gap,
            **skipped,
        },
        f"COMPLETE_BOUNDED_NULL_RESULT under both rules in both cases, no gate waived, no gate failing, bounds within {C['lower_bound_agreement']} relative",
        bound_gap <= C["lower_bound_agreement"]
        and all(
            q["campaign_status"] == q["corrected_status"] == corrected_rule.NULL
            and not q["failing_gates"]
            and not q["gates_waived_by_corrected_rule"]
            and q["candidate_subspaces"] == 0
            for q in (on_file, real)
        ),
        "reference",
    )

    check(
        "D3_corrected_rule_names_candidate",
        "With the corrected rule a planted integral ends as a candidate, end to end",
        "wp3_corrected_decision.py applied to the files main() wrote for the three plants of D1",
        {
            k: {
                q: p[q]
                for q in (
                    "corrected_status",
                    "candidate_subspaces",
                    "gates_waived_by_corrected_rule",
                    "function_misfit",
                )
            }
            for k, p in planted.items()
        },
        "CANDIDATE_SUBSPACE_REQUIRES_RESOLUTION for each plant, waiving only the three relative-spread gates",
        matches
        and all(
            p["corrected_status"] == corrected_rule.CANDIDATE
            and p["gates_waived_by_corrected_rule"] == sorted(spread_gates)
            for p in planted.values()
        ),
        "positive_control",
    )

    wrong = {
        label: judge(campaign.run(edit))
        for label, edit in {
            "non-conserved U added": plant(*column("U")),
            "H under inverse-cube force": plant(
                *column("H", "inverse_cube"), law="inverse_cube"
            ),
            "L^2 under sideways force": plant(
                *column("H", "noncentral"), know_plant=True, law="noncentral"
            ),
        }.items()
    }
    check(
        "D4_corrected_rule_rejects_wrong_physics",
        "With the corrected rule functions that are not conserved are still not flagged",
        "The three negative controls of C6 taken through main() and then through the corrected rule",
        {**wrong, **skipped},
        "0 candidates, no gate waived, and COMPLETE_BOUNDED_NULL_RESULT under both rules in all three cases",
        len(wrong) == 3
        and all(
            q["candidate_subspaces"] == 0
            and not q["gates_waived_by_corrected_rule"]
            and q["campaign_status"] == q["corrected_status"] == corrected_rule.NULL
            for q in wrong.values()
        ),
        "negative_control",
    )

    scan = []
    for k in range(0, 14):
        eps = 10.0**-k
        mixed = [
            lambda split, p=p: (
                domains[split][2][p + "H"] / h_scale
                + eps
                * domains[split][2][p + "U"]
                / std(domains["development"][2]["U"], domains["development"][3])
            )
            for p in ("", "d")
        ]
        q = judge(campaign.run(plant(*mixed)))
        scan.append(
            {
                "contamination": eps,
                "campaign_status": q["campaign_status"],
                "corrected_status": q["corrected_status"],
                "candidate_subspaces": q["candidate_subspaces"],
                "frozen_rule_reproduces_it": q["frozen_rule_reproduces_it"],
            }
        )
    notes["campaign_detection_limit"] = {
        "scan": scan,
        "explanation": "Reported, not scored. H + eps U taken through main(), one step per factor 10. The frozen rule can name a candidate "
        "only for a nearly conserved function whose value is small enough to be flagged yet large enough for the backends "
        "to agree to 1e-6; closer to exact conservation it returns INVALID. The corrected rule closes that gap. A value above the "
        "guard on which the backends still disagree would be INVALID under both rules; that means inconclusive, not null.",
    }

    notes["defect_and_correction"] = {
        "frozen_campaign": "Unchanged: its code, specification, locks and result are only read. Its null result stands.",
        "defect": "Its gate on the relative spread of the smallest value across three SVD backends fails for every exactly conserved function planted here, "
        "because the values compared are rounding noise. A real integral of this kind would end as INVALID_SEARCH_NOT_READY, not as a candidate.",
        "why_no_false_null": "A failing gate can only turn a result into INVALID. A null also needs every guarded lower bound above 1e-10, "
        "and every planted conserved function has a guarded lower bound of 0.",
        "correction": "wp3_corrected_decision.py: the gate applies only where a value lies above the rounding guard; everything else is "
        "unchanged. Written after the result was known; not preregistered and not a qualified campaign.",
    }

    check(
        "D5_defect_cannot_fake_a_null",
        "The defect could not have produced a false null",
        "Reason: a readiness gate can only turn a result into INVALID, and a null separately needs every guarded lower bound above 1e-10. Files altered so that they contradict their own singular values must be refused. Tested by enumeration: the campaign's own _domain_summary is fed every combination of three backend values from a list spanning zero, the guard, the threshold and NaN, with other gates passing or failing, and both rules decide; also on every main() run above",
        *no_false_null(s, [real, *planted.values(), *wrong.values()], scan),
        "reference",
    )


def contradictory_files(frozen):
    """Copies of the frozen result file, altered so that they no longer follow from their own singular values.

    The first two are crude edits. In each of the others exactly one of the conditions of
    corrected_rule.check_consistency is violated, so each condition is shown to be needed.
    """
    spread_gate = corrected_rule.SPREAD_GATE.format("development")

    def altered(change, bound=None, spread=None, gate=None, threshold=None):
        """change(fits) edits the development fits; the other arguments overwrite recorded numbers."""
        results = json.loads(json.dumps(frozen))
        domain = results["search"]["domains"]["development"]
        change(domain["fits"])
        if bound is not None:
            domain["backend_guarded_lower_bound"] = bound
        if spread is not None:
            domain["backend_smallest_generalized_relative_spread"] = spread
        if threshold is not None:
            domain["candidate_threshold"] = results["search"]["candidate_threshold"] = (
                threshold
            )
        for entry in results["readiness_gates"]:
            if entry["name"] == spread_gate and gate is not None:
                entry.update(observed=gate, passed=gate <= entry["threshold"])
        return results

    def put(rank, value, guard=None):
        def change(fits):
            for fit in fits:
                fit["generalized_singular_values"][rank] = value
                if guard is not None:
                    fit["generalized_spectral_uncertainty"] = guard

        return change

    first = frozen["search"]["domains"]["development"]["fits"]
    low = 0.99 * min(q["generalized_singular_values"][0] for q in first)
    lower = lambda fits: min(
        q["generalized_singular_values"][0] - q["generalized_spectral_uncertainty"]
        for q in fits
    )
    top = [q["generalized_singular_values"][0] for q in first[:2]]
    two_spread = (max(top) - min(top)) / max(top)
    return {
        "values within the guard, spread gate failed, null flag left True": altered(
            put(0, 1e-12), gate=0.9
        ),
        "the same with the spread gate passing": altered(put(0, 1e-12), gate=0.0),
        "values within the guard, only the null flag wrong": altered(
            put(0, 1e-12), bound=0.0, spread=0.0, gate=0.0
        ),
        "only the guarded lower bound wrong": altered(lambda fits: None, bound=1.0),
        "backends 1% apart, only the spread wrong": altered(
            lambda fits: fits[1]["generalized_singular_values"].__setitem__(0, low),
            bound=low - first[1]["generalized_spectral_uncertainty"],
        ),
        "only the candidate threshold changed": altered(
            lambda fits: None, threshold=1e-30
        ),
        "negative guards, everything else adjusted": altered(
            put(0, 1e-12, -1.0), bound=1e-12 + 1.0, spread=0.0, gate=0.0
        ),
        "a tiny value hidden behind the first": altered(put(1, 1e-12)),
        "one SVD backend missing, everything else adjusted": altered(
            lambda fits: fits.pop(),
            bound=lower(first[:2]),
            spread=two_spread,
            gate=two_spread,
        ),
    }


def refusal(results, corrected):
    """The reason decide() gives for refusing a file, or the status it returned."""
    try:
        return False, corrected_rule.decide(results, corrected=corrected)["status"]
    except ValueError as error:
        return True, str(error)


def no_false_null(s, runs, scan):
    """Compare both rules on synthetic spectra placed into the real result file."""
    kq, guard, threshold = s.project.kq, 7e-8, s.project.threshold
    Vx, Dx, _, w = s.domains["development"]
    template = s.project.kq.fit_known_quotient_spectrum(
        Vx,
        Dx,
        w,
        s.l2_active,
        driver="numpy",
        feature_scales=s.scale_dev,
        **s.project.options,
    )
    values = [
        0.0,
        1e-13,
        guard / 2,
        guard,
        math.nextafter(guard, 1),
        guard + threshold / 2,
        guard + threshold,
        guard + 2 * threshold,
        2 * guard,
        2 * guard * (1 + 1e-7),
        1e-3,
        float("nan"),
    ]
    counts = {
        "cases": 0,
        "null_under_frozen_rule": 0,
        "null_under_corrected_rule": 0,
        "rules_disagree_about_null": 0,
        "null_although_a_value_is_within_guard_plus_threshold": 0,
        "changed_invalid_to_candidate": 0,
        "any_other_change": 0,
    }
    for trio in itertools_product(values, repeat=3):
        fits = [
            replace(
                template,
                driver=d,
                generalized_singular_values=np.array([v, 1.0]),
                generalized_clusters=((0, 1), (1, 2)),
                raw_coefficients=template.raw_coefficients[:2],
                generalized_spectral_uncertainty=guard,
            )
            for d, v in zip(DRIVERS, trio)
        ]
        summary, found = kq._domain_summary(
            "development", fits, np.arange(249), 249, threshold
        )
        for other_gate in (True, False):
            results = dict(
                s.frozen,
                search=dict(
                    s.frozen["search"],
                    candidate_subspace_count=len(found),
                    domains=dict(s.frozen["search"]["domains"], development=summary),
                ),
            )
            gates = []
            for gate in s.frozen["readiness_gates"]:
                if gate["name"] == corrected_rule.SPREAD_GATE.format("development"):
                    gate = kq.make_gate(
                        gate["name"],
                        summary["backend_smallest_generalized_relative_spread"],
                        "<=",
                        gate["threshold"],
                    )
                elif gate["name"] == "spectral_candidate_partition_consistent":
                    gate = kq.make_gate(
                        gate["name"],
                        int((not found) == summary["certifies_no_eligible_direction"]),
                        "==",
                        1,
                    )
                elif gate["name"] == "rotation_spread_max" and not other_gate:
                    gate = kq.make_gate(gate["name"], 1.0, "<=", gate["threshold"])
                gates.append(gate)
            results["readiness_gates"] = gates
            old, new = (
                corrected_rule.decide(results, corrected=k)["status"]
                for k in (False, True)
            )
            counts["cases"] += 1
            counts["null_under_frozen_rule"] += old == corrected_rule.NULL
            counts["null_under_corrected_rule"] += new == corrected_rule.NULL
            counts["rules_disagree_about_null"] += (old == corrected_rule.NULL) != (
                new == corrected_rule.NULL
            )
            close = not all(v > guard + threshold for v in trio)
            counts[
                "null_although_a_value_is_within_guard_plus_threshold"
            ] += close and corrected_rule.NULL in (old, new)
            if old != new:
                expected = (
                    (old, new) == (corrected_rule.INVALID, corrected_rule.CANDIDATE)
                    and other_gate
                    and worst(trio) <= guard
                )
                counts[
                    "changed_invalid_to_candidate" if expected else "any_other_change"
                ] += 1
    reproduced = sum(bool(q["frozen_rule_reproduces_it"]) for q in runs + scan)
    agree = sum(
        (q["campaign_status"] == corrected_rule.NULL)
        == (q["corrected_status"] == corrected_rule.NULL)
        for q in runs + scan
    )
    refused = {
        label: {
            rule: refusal(results, rule == "corrected_rule")
            for rule in ("frozen_rule", "corrected_rule")
        }
        for label, results in contradictory_files(s.frozen).items()
    }
    observed = {
        **counts,
        "contradictory_files": {
            k: {rule: text for rule, (_, text) in q.items()} for k, q in refused.items()
        },
        "contradictory_files_refused_by_both_rules": sum(
            all(ok for ok, _ in q.values()) for q in refused.values()
        ),
        "unaltered_file_refused": refusal(s.frozen, True)[0],
        "main_runs": len(runs) + len(scan),
        "main_runs_whose_status_the_frozen_rule_here_reproduces": reproduced,
        "main_runs_where_both_rules_agree_about_null": agree,
    }
    zero = (
        "rules_disagree_about_null",
        "null_although_a_value_is_within_guard_plus_threshold",
        "any_other_change",
    )
    good = (
        all(counts[k] == 0 for k in zero)
        and counts["null_under_frozen_rule"] > 0
        and counts["changed_invalid_to_candidate"] > 0
        and reproduced == agree == len(runs) + len(scan)
        and len(refused) == 9
        and all(ok for q in refused.values() for ok, _ in q.values())
        and not observed["unaltered_file_refused"]
    )
    return (
        observed,
        "both rules return a null for exactly the same cases, at least one of them; no null when any backend value is within "
        "guard + 1e-10; the only change is INVALID to CANDIDATE when all three values are within the guard and no other gate fails; "
        "the frozen rule as coded in wp3_corrected_decision.py reproduces the status of every main() run; "
        "all nine contradictory files are refused under both rules and the unaltered file is not (extended after review, see criteria_changes)",
        good,
    )


# --------------------------------------------------------------------------
# The earlier 1520-monomial search (v1)
# --------------------------------------------------------------------------


def section_v1(check, notes, repo):
    project = ProjectCode(repo)
    from src.python.wp3_multi_v1 import known_module_coefficients

    rows = project.v1_rows()
    everything = known_module_coefficients()
    angular = [
        np.asarray(c, dtype=float)
        for k, c in everything.items()
        if k.startswith("known:")
    ]
    constraints = {k: c for k, c in everything.items() if not k.startswith("known:")}
    result, fit = project.v1_search(rows, constraints)
    w = project.search_v3.balanced_row_weights(rows.group_ids, rows.family_ids)
    sigma, n, limit = (
        np.array(result["generalized_lie_value_singular_values"]),
        C["v1_planted_count"],
        C["planted_sigma_max"],
    )
    raw_hits = int(np.sum(sigma <= limit))
    truth = [rows.values @ c for c in angular]
    fits = [misfit(rows.values @ c, truth, w) for c in fit.raw_coefficients[: n + 1]]
    flagged, ranks = (
        result["numerical_nullity_at_candidate_threshold"],
        result["candidate_subspace_mode_ranks"],
    )
    check(
        "C8_v1_rediscovers_angular_momentum",
        "The earlier 1520-monomial spinor search (v1) flags angular momentum if it is left out of the known list",
        "The project's own search_quotient_modes on its development data with only the constraint identities removed; its candidate rule decides. Per-mode diagnostics that do not enter that rule are cut short. The status logic of the v1 campaign's main() is not tested",
        {
            "constraints_removed": len(constraints),
            "angular_momentum_entries_left_in": len(angular),
            "value_rank": result["observable_value_rank"],
            "flagged_by_project_rule": flagged,
            "original_criterion": f"all 12 raw values <= {limit}: {raw_hits} of 12, {'met' if raw_hits == 12 else 'NOT met'}",
            "largest_found": float(sigma[n - 1]),
            "next_value": float(sigma[n]),
            "guard": result["generalized_spectral_uncertainty"],
            "largest_misfit_of_the_12_to_angular_momentum": worst(fits[:n]),
            "misfit_of_the_13th": fits[n],
        },
        f"exactly {n} flagged by the project's rule (value minus guard <= {limit}); their raw values <= {C['v1_raw_value_max']}; each lies in the span of the {n} angular-momentum entries to {C['planted_function_residual']} and the next function does not; next value >= {C['v1_gap_min']} (criterion changed after the first run, see criteria_changes)",
        flagged == n == len(angular)
        and ranks == list(range(1, n + 1))
        and sigma[n - 1] <= C["v1_raw_value_max"]
        and worst(fits[:n]) <= C["planted_function_residual"]
        and fits[n] > C["planted_function_residual"]
        and sigma[n] >= C["v1_gap_min"],
        "positive_control",
    )

    # Why one v1 diagnostic (leave synthetic_mass_scan out) changes between machines.
    keep = np.array(rows.family_ids, dtype=object) != "synthetic_mass_scan"
    groups, families = (
        np.array(k, dtype=object)[keep].tolist()
        for k in (rows.group_ids, rows.family_ids)
    )
    wk = project.search_v3.balanced_row_weights(groups, families)
    known = np.column_stack(
        [fit.feature_scales * np.asarray(c) for c in everything.values()]
    )
    outside = np.linalg.svd(known, full_matrices=True)[0][
        :, np.linalg.matrix_rank(known, tol=None) :
    ]
    A = rows.values[keep] / fit.feature_scales
    A = np.sqrt(wk)[:, None] * ((A - np.sum(wk[:, None] * A, axis=0)) @ outside)
    q = np.linalg.svd(np.linalg.qr(A, mode="r"), compute_uv=False)
    q, cut = q / q[0], 1e-11
    notes["v1_fold_not_reproducible"] = {
        "smallest_kept": q[q > cut][-3:],
        "largest_dropped": q[q <= cut][:3],
        "cut_off": cut,
        "explanation": "Reported, not scored. When the family synthetic_mass_scan is left out, v1's rank cut-off falls inside a run of closely "
        "spaced singular values. Rounding decides which side a direction falls on, so the fold projections for that family differ "
        "between machines. They are diagnostics and do not enter the v1 result.",
    }


def section_gates(check, notes, repo):
    """Two project gates compare identical inputs. Measure what they were meant to measure."""
    project = ProjectCode(repo)
    m, legacy = project.v2, project.v2._load_v1_runner()
    spec = project.load("wp3-multi-candidate-v2/search_spec.json")
    corpus = project.load("wp3-multi-candidate-v1/data/search_corpus.json")["cases"]
    path = "wp3-spatial-validation-v2/"
    definitions = {
        c["case_id"]: c
        for c in project.load(path + "data/qualification_corpus.json")["cases"]
    }
    orbits = {
        c["candidate_id"]: c
        for c in project.load(
            "wp1-catalogue-n3bp-validation/data/native_catalogue.json"
        )["candidates"]
    }
    gauge, chart = [], []
    for split in SPLITS[:2]:
        trajectories = {
            c["case_id"]: c
            for c in project.load(path + f"results/{split}.json")["cases"]
        }
        for case in (c for c in corpus if c["split"] == split):
            points = [
                legacy._dimensionless_inertial(p)
                for p in legacy._source_points(
                    case,
                    spatial_definitions=definitions,
                    spatial_results=trajectories,
                    wp1_candidates=orbits,
                )
            ]
            energy = m.total_energy(*points[0])
            for physical, parameters in points:
                clock, means = m._collision_product(physical), []
                for name in spec["library"]["charts"]:
                    pairs = []
                    for angles in spec["library"]["torus_angle_pairs"]:
                        lifted = m.lift_inertial_state(
                            physical,
                            parameters,
                            name,
                            angles=tuple(map(float, angles)),
                            p_t=-energy,
                        )
                        flow = m.vector_field(lifted, parameters)
                        tangent = m.project_derivative(flow, parameters) * (
                            clock / flow.time_rate
                        )
                        e = m.evaluate_multi_features(
                            m.project_state(lifted, parameters),
                            tangent,
                            parameters,
                            fixed_energy=energy,
                        )
                        pairs.append((e.values, e.derivatives))
                    gauge.append([m._relative_spread(z) for z in zip(*pairs)])
                    means.append([np.mean(z, axis=0) for z in zip(*pairs)])
                chart.append([m._relative_spread(z) for z in zip(*means)])
    gauge, chart = np.array(gauge), np.array(chart)
    notes["gates_true_by_construction"] = {
        "frozen_gauge_and_chart_spread": [
            project.load(
                "wp3-multi-candidate-v2-known-quotient/results/search_results.json"
            )["controls"][k]
            for k in ("gauge_orbit_spread_max", "chart_overlap_spread_max")
        ],
        "measured_at_projected_states": {
            "gauge": {"values": worst(gauge[:, 0]), "derivatives": worst(gauge[:, 1])},
            "chart": {"values": worst(chart[:, 0]), "derivatives": worst(chart[:, 1])},
        },
        "points": len(chart),
        "points_above_the_gate_limit_1e-10": int(np.sum(chart.max(axis=1) > 1e-10)),
        "explanation": "Reported, not scored. The campaign evaluates the same physical state for every chart and angle, so its gauge and chart "
        "spreads are zero by construction and those two gates cannot fail. Evaluated at the projected states instead, the "
        "spreads are at rounding level; the largest exceeds the gate limit slightly.",
    }


# --------------------------------------------------------------------------
# Running the parts in worker processes and always writing the JSON.
# --------------------------------------------------------------------------


def part_numeric(check, notes, repo, guarded):
    shared = Shared(repo)
    for section in (section_b, section_c, section_d):
        guarded(section, check, notes, shared)


def part_exact(check, notes, repo, guarded):
    guarded(section_a, check, notes, repo)
    guarded(section_gates, check, notes, repo)


def part_v1(check, notes, repo, guarded):
    guarded(section_v1, check, notes, repo)


# part: (function, time limit in seconds, checks it must deliver). Order = start order.
PARTS = {
    "numeric": (
        part_numeric,
        420,
        [
            "B1_library_matrices",
            "B2_singular_values",
            "B3_fresh_states",
            "B4_threshold_robust",
            "B5_first_candidate_is_L2",
            "B6_coefficients_not_unique",
            "B7_superseded_v2_spectrum",
            "C1_baseline_not_flagged",
            "C2_rediscover_L2",
            "C3_find_planted_energy",
            "C4_find_disguised",
            "C5_detection_limit",
            "C6_reject_wrong_physics",
            "C7_shuffled_derivatives",
            "D1_campaign_defect",
            "D2_frozen_result_unchanged",
            "D3_corrected_rule_names_candidate",
            "D4_corrected_rule_rejects_wrong_physics",
            "D5_defect_cannot_fake_a_null",
        ],
    ),
    "v1": (part_v1, 420, ["C8_v1_rediscovers_angular_momentum"]),
    "exact": (
        part_exact,
        240,
        [
            "A1_library_size",
            "A2_exact_null",
            "A3_exact_finds_energy",
            "A4_exact_wrong_physics",
            "A5_fixed_energy_and_mass",
        ],
    ),
}


def plain(value):
    """JSON-ready copy with numpy types removed. Returns (copy, all numbers finite)."""
    if isinstance(value, dict):
        items = {str(k): plain(v) for k, v in value.items()}
        return {k: v[0] for k, v in items.items()}, all(v[1] for v in items.values())
    if isinstance(value, (list, tuple, np.ndarray)):
        items = [plain(v) for v in value]
        return [v[0] for v in items], all(v[1] for v in items)
    if isinstance(value, np.generic):
        value = value.item()
    if isinstance(value, float) and not math.isfinite(value):
        return str(value), False
    return (
        value
        if value is None or isinstance(value, (bool, int, float, str))
        else str(value)
    ), True


def failure(error, repo):
    """Exception text without machine-specific paths."""
    frame = traceback.extract_tb(error.__traceback__)[-1]
    text = f"{type(error).__name__}: {error} ({Path(frame.filename).name}, line {frame.lineno})"
    for path, name in (
        (str(repo), "<repo>"),
        (tempfile.gettempdir(), "<tmp>"),
        (str(Path.home()), "<home>"),
    ):
        text = text.replace(path, name)
    return text[:600]


def run_part(name, repo, channel):
    """Worker process: send every check, note and error to the parent as it happens."""
    mpmath.mp.dps = DPS

    class Notes(dict):
        def __setitem__(self, key, value):
            channel.put(("note", name, key, plain(value)[0]))

    def check(id_, claim, method, observed, criterion, passed, kind):
        observed, finite = plain(observed)
        passed = isinstance(passed, (bool, np.bool_)) and bool(passed)
        entry = {
            "id": id_,
            "claim_tested": claim,
            "method": method,
            "observed": observed,
            "criterion": criterion,
            "passed": passed and finite,
            "kind": kind,
            "post_hoc": id_ in POST_HOC,
        }
        if not finite:
            entry["error"] = "rejected: NaN or infinity among the observed values"
        channel.put(("check", name, id_, entry))

    def guarded(section, *args):
        try:
            section(*args)
        except Exception as error:
            traceback.print_exc()
            channel.put(("error", name, section.__name__, failure(error, repo)))

    guarded(PARTS[name][0], check, Notes(), repo, guarded)
    channel.put(("done", name, None, None))
    channel.close()
    channel.join_thread()


def collect(repo, workers, began):
    """Run all parts, at most `workers` at a time, each within its time limit."""
    context = multiprocessing.get_context("spawn")
    channel = context.Queue()
    waiting, running, done, checks, notes, errors = list(PARTS), {}, {}, {}, {}, {}
    while waiting or running:
        while waiting and len(running) < workers:
            name = waiting.pop(0)
            process = context.Process(
                target=run_part, args=(name, repo, channel), daemon=True
            )
            process.start()
            running[name] = (process, time.time())
        dead = [
            name for name, (process, _) in running.items() if not process.is_alive()
        ]
        try:
            while True:  # drain everything that has arrived
                what, name, key, value = channel.get(timeout=0.5)
                if what == "check" and key in PARTS[name][2]:
                    checks[key] = value
                    print(
                        f"[{'PASS' if value['passed'] else 'FAIL'}] {key:40s} ({time.time() - began:.0f}s)",
                        flush=True,
                    )
                elif what == "note":
                    notes[key] = value
                elif what in ("error", "check"):
                    errors.setdefault(name, []).append(
                        f"{key}: {value if what == 'error' else 'check not declared in PARTS'}"
                    )
                else:
                    done[name] = round(time.time() - running[name][1], 1)
        except queue.Empty:
            pass
        for name, (process, started) in list(running.items()):
            limit = PARTS[name][1]
            if name in done or name in dead:
                process.join(5)
                if name not in done:
                    errors.setdefault(name, []).append(
                        f"worker ended early, exit code {process.exitcode}"
                    )
            elif time.time() - started > limit:
                errors.setdefault(name, []).append(
                    f"stopped after the time limit of {limit} s"
                )
            else:
                continue
            if process.is_alive():
                process.terminate()
            del running[name]
    ordered = []
    for name in ("exact", "numeric", "v1"):
        for id_ in PARTS[name][2]:
            reason = "; ".join(errors.get(name, ["no result delivered"]))
            ordered.append(
                checks.get(id_)
                or {
                    "id": id_,
                    "claim_tested": "not evaluated",
                    "method": "not completed",
                    "observed": None,
                    "error": reason,
                    "criterion": "the check must complete",
                    "passed": False,
                    "kind": "not_completed",
                    "post_hoc": id_ in POST_HOC,
                }
            )
    return sorted(ordered, key=lambda c: c["id"]), notes, errors, done


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument(
        "--repo", type=Path, default=Path(__file__).resolve().parents[3]
    )
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--workers", type=int, default=2, choices=(1, 2, 3))
    args = parser.parse_args()
    began, checks, notes, errors, seconds = time.time(), [], {}, {}, {}
    try:
        checks, notes, errors, seconds = collect(
            args.repo.resolve(), args.workers, began
        )
    except Exception as error:
        traceback.print_exc()
        errors["supervisor"] = [failure(error, args.repo.resolve())]
    expected = sum(len(part[2]) for part in PARTS.values())
    passed = len(checks) == expected and all(c["passed"] for c in checks) and not errors
    payload = {
        "work_package": "WP3",
        "checks": checks,
        "all_passed": passed,
        "checks_expected": expected,
        "errors": errors,
        "notes": notes,
        "criteria": CRITERIA,
        "criteria_changes": CRITERIA_CHANGES,
        "seconds": round(time.time() - began, 1),
        "seconds_per_part": seconds,
        "workers": args.workers,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(plain(payload)[0], indent=1, allow_nan=False) + "\n"
    )
    print(
        f"{sum(c['passed'] for c in checks)}/{expected} checks passed in {payload['seconds']} s"
    )
    raise SystemExit(0 if passed else 1)


if __name__ == "__main__":
    main()
