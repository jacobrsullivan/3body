#!/usr/bin/env python
"""Independent test of the WP4 claims (WP4-MR-REPL-v1 and WP4-LIFT-NI-v3).

What is claimed
    The planar three-body problem with positive masses and fixed nonzero angular
    momentum is not completely integrable by meromorphic integrals near the
    parabolic Lagrange solution, and this obstruction carries over to the spatial
    problem and to its Kustaanheimo-Stiefel (KS) lift.

How it is tested here (no project code is used on the reference side)
    1. Start from the UNREDUCED Newtonian problem in inertial Cartesian
       coordinates.  Body j moves as z_j = c_j*zeta, with c_j an equilateral
       triangle about the centre of mass and zeta = qp*(1+i*s)^2 a parabola;
       dt = T*(1+s^2) ds and T^2 = 2*qp^3/M.  Every quantity on this solution is
       rational in s, and the only finite singularities are s=+i and s=-i.
    2. Differentiate the Hamiltonian twice by automatic differentiation, giving
       the variational equation along the solution.  Continue its fundamental
       matrix around s=+i, s=-i and infinity by high-order Taylor series in
       50-digit arithmetic.  These are the monodromy matrices M+, M-, Minf.
    3. A written derivation (docstring of `scalar_nve`) splits off
       (1+s^2)a'' + (2s+4i)a' = 3a + 2*mu*b
       (1+s^2)b'' + (2s-4i)b' = 3b + 2*mu*a,     mu^2 = (9/4)(1-3*sigma).
       mu=3/2 (sigma=0) is exactly the Kepler two-body block.  The mass law for mu
       is proved symbolically for all masses.  The splitting itself is a derivation
       on paper; the program checks it numerically, at the listed masses only.
    4. M+ and M- are unipotent, hence lie in the identity component of the Galois
       group.  If that component were Abelian they would commute and M-*M+ would be
       unipotent with trace 4.  We measure the commutator and that trace.

What this does not show: the Morales-Ramis theorem is taken from the literature,
numerical errors are estimates and not rigorous bounds, and the 18-dimensional
computations cover two mass triples in one KS chart.

The original pass criteria were written before the first run.  Later changes, and
checks added after an outside review, are listed in CRITERIA_CHANGES.  In the
output post_hoc is true for every such check, and post_hoc_change says whether the
check was "added" or its test was "altered".  Project code is imported only in the two functions whose
names start with `object_under_test_`; checks that say "as printed in the proof
document" test formulas copied from that document, not project code.

The parts run in separate worker processes under one time limit.  The JSON is
always written: a check that could not be evaluated is recorded as failed.
"""

from __future__ import annotations

import os

for _name in (
    "OMP_NUM_THREADS",
    "OPENBLAS_NUM_THREADS",
    "VECLIB_MAXIMUM_THREADS",
    "MKL_NUM_THREADS",
):
    os.environ.setdefault(_name, "1")

import argparse
from collections import defaultdict
from fractions import Fraction
from functools import lru_cache
import json
import math
import multiprocessing
from multiprocessing.connection import wait
from pathlib import Path
import random
import re
import sys
import time

import gmpy2
from gmpy2 import mpc, mpfr
import numpy as np
import sympy as sp

sys.dont_write_bytecode = True
BITS = 176  # about 53 decimal digits
gmpy2.get_context().precision = BITS
# A NaN or a division by zero raises at once instead of travelling through max() or "<".
gmpy2.get_context().trap_invalid = True
gmpy2.get_context().trap_divzero = True
gmpy2.get_context().trap_overflow = True
I = mpc(0, 1)
ONE = mpc(1)
PI = gmpy2.const_pi()


def point(re, im="0"):
    """Complex number from exact decimal strings."""
    return mpc(mpfr(re), mpfr(im))


CRITERIA = {
    "identity": 1e-35,  # exact identities evaluated in 50-digit arithmetic
    "monodromy": 1e-30,  # agreement of two routes to one monodromy quantity
    "lift_monodromy": 1e-20,  # same, for the 18-dimensional systems
    "margin": 1e15,  # commutator size / its numerical error, at least
    "control_reject": 1e-3,  # a wrong statement must miss by more than this
    "float_model": 1e-11,  # relative agreement with the binary64 project model
}
CRITERIA_CHANGES = [
    "nve-finite-unipotent: the first run FAILED because the rank test for the Jordan form used an "
    "absolute threshold (2x2 minor > 1e-6). For Sun-Earth-Moon-like masses (sigma=3e-6) the matrices are "
    "within 3e-4 of the identity and the minor is 1.3e-9, against a numerical error of about 1e-45. The test "
    "is now minor > 1e15 * error. The unipotency part (5e-45 < 1e-30) passed unchanged.",
    "literature-boucher-weil: the first run FAILED (trace mismatch 2.3e4) for the matrix exactly as printed. "
    "Entry-by-entry comparison shows that all printed entries equal the project's equation except s8, which "
    "is low by exactly the factor (m1+1): an apparent misprint in Annex 1 of the author-hosted manuscript. The "
    "printed form is kept as the check literature-boucher-weil-as-printed, which records the disagreement; the "
    "equality test now uses s8 times (m1+1).",
    "lift-rank-lemma: after the first run (which passed) the random generator was corrected, because it "
    "produced almost only full-rank families; the criterion is unchanged and now also requires all ranks 0-6.",
    "Post-hoc changes of 23 December 2026, made after an outside review of the version that passed 33 of 33. Every "
    "check added then, and every check whose test was altered at any time after the first run, carries post_hoc=true in "
    "the output; post_hoc_change says which of the two. The remaining entries describe those changes.",
    "words (used by unreduced-monodromy-planar, both lift-monodromy checks, project-nve-monodromy and "
    "literature-boucher-weil): the seventh trace invariant was the trace of the identity matrix because of a coding "
    "slip, so only six were compared. It is now the trace of the group commutator M+ M- M+^-1 M-^-1. Before: those "
    "checks passed with six real invariants. After: they pass with seven. control-trace-words was added to detect "
    "such a slip.",
    "lift-monodromy-spatial and lift-monodromy-ks: before, they tested trace agreement, commutator size and the "
    "orbit residual, and passed, but did not test unipotency in 18 dimensions, which the conclusion needs. Added for "
    "both mass triples: |(M+-1)^3| and |(M--1)^3| < 1e-20, charpoly(M+) and charpoly(M-) equal to (x-1)^18, and "
    "charpoly(M-M+) equal to (x-1)^14 times the 4x4 one, all to 1e-20. They passed on the first run. '14 trivial "
    "directions' is corrected to '14 further unipotent directions'. control-lift-tests-can-fail was added.",
    "unreduced-monodromy-planar: the 12-dimensional characteristic polynomial was added (passed on the first run), "
    "and the claim is reduced to 'same monodromy invariants', because some wrong equations share these invariants.",
    "nve-solves-unreduced and control-wrong-nve: added to test the hand-derived equation directly. In the first run "
    "nve-solves-unreduced passed (6.7e-36) but control-wrong-nve FAILED (smallest defect 2.2e-24, limit 1e-3): the "
    "defect was divided by the largest entry of the whole matrix, which hid the momentum rows when their units are "
    "tiny. Both now measure every row against its own largest term, which is stricter; the pairing with dP, dL, dH is "
    "likewise measured against its own largest term. The numerical limits did not change. A fault-injection run then "
    "showed that the test built its own copy of the equation and so missed an error placed in the shared function; it "
    "now tests exactly the function used everywhere else.",
    "lift-integrable-positive-control was renamed lift-on-shell-commuting-family and is no longer called a positive "
    "control. Its numbers and criterion are unchanged, but the family commutes on K=0 only and does not meet the "
    "literal WP4-LIFT-NI-v3 definition, so it never showed that the class in the claim is non-empty.",
    "control-planar-inverse-square: added as a stronger integrable control (commutator < 1e-30, |M+-1| and |M--1| > 1); "
    "passed on the first run. The texts of the two older integrable controls now state why each is weak.",
    "Harness: a NaN, an infinity or an empty measurement now raises or fails (harness-rejects-nan was added); an "
    "exception or timeout in a part is recorded as failed checks and the JSON is still written. Before, a crash left "
    "no JSON. No limit was relaxed.",
    "exact-finite-exponents, altered after a second outside review (made stricter): before, the hand-typed indicial "
    "equation only had to have integer roots, and it passed (exponents -2, 0, 0, 2). The review showed that it also passed with 4i "
    "replaced by 2i. Now the exact list is required, and the same equation is derived from the poles of the shared "
    "function scalar_nve at s=+i and s=-i. control-exponent-test-can-fail was added.",
    "post_hoc flags, corrected after the same review: before, only the added checks carried post_hoc=true, although the "
    "text above the code said that altered ones did too. No result changed.",
]
POST_HOC = {
    # checks that did not exist in the first run (the as-printed one was split off right after it, the others are later)
    **dict.fromkeys(
        (
            "nve-solves-unreduced",
            "control-wrong-nve",
            "control-trace-words",
            "control-planar-inverse-square",
            "control-lift-tests-can-fail",
            "harness-rejects-nan",
            "control-exponent-test-can-fail",
            "literature-boucher-weil-as-printed",
        ),
        "added",
    ),
    # checks whose test or criterion was changed after the first run
    **dict.fromkeys(
        (
            "nve-finite-unipotent",
            "literature-boucher-weil",
            "lift-rank-lemma",
            "unreduced-monodromy-planar",
            "lift-monodromy-spatial",
            "lift-monodromy-ks",
            "project-nve-monodromy",
            "exact-finite-exponents",
        ),
        "altered",
    ),
}


# ---------------------------------------------------------------- basic algebra
def obj(shape):
    a = np.empty(shape, dtype=object)
    a[...] = mpc(0)
    return a


def eye(n):
    a = obj((n, n))
    for k in range(n):
        a[k, k] = ONE
    return a


def finite(x):
    """x as a float; NaN and infinity are errors, never a silent pass."""
    x = float(x)
    if not math.isfinite(x):
        raise ArithmeticError(f"non-finite value {x}")
    return x


def largest(items):
    """max() that rejects NaN, infinity and an empty list."""
    return max([finite(x) for x in items])


class Track(defaultdict):
    """Named lists of measured values; hi/lo give the worst case and reject NaN and 'nothing measured'."""

    def __init__(self):
        super().__init__(list)

    def put(self, **values):
        for name, value in values.items():
            self[name].append(finite(value))

    def hi(self, name):
        return largest(self[name])

    def lo(self, name):
        return -largest([-x for x in self[name]])


def size(a):
    """Largest absolute entry, as a float."""
    return largest(abs(x) for x in np.asarray(a, dtype=object).ravel())


def solve(a, b):
    """Gaussian elimination with partial pivoting; a is square."""
    a, b = a.copy(), b.copy()
    n = len(a)
    for k in range(n):
        p = max(range(k, n), key=lambda r: abs(a[r, k]))
        if p != k:
            a[[k, p]] = a[[p, k]]
            b[[k, p]] = b[[p, k]]
        b[k] = b[k] / a[k, k]
        a[k] = a[k] / a[k, k]
        for r in range(n):
            if r != k and a[r, k] != 0:
                b[r] = b[r] - a[r, k] * b[k]
                a[r] = a[r] - a[r, k] * a[k]
    return b


def inv(a):
    return solve(a, eye(len(a)))


def tr(a):
    return sum((a[k, k] for k in range(len(a))), mpc(0))


def charpoly(a):
    """Coefficients of det(x-a), highest power first (Faddeev-LeVerrier)."""
    n, m, out = len(a), eye(len(a)), [ONE]
    for k in range(1, n + 1):
        am = a.dot(m)
        out.append(-tr(am) / k)
        m = am + out[-1] * eye(n)
    return out


def polymul(a, b):
    out = [mpc(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return out


def unipotent_poly(n):
    out = [ONE]
    for _ in range(n):
        out = polymul(out, [ONE, -ONE])
    return out


def dist(a, b):
    return largest(abs(x - y) for x, y in zip(a, b, strict=True))


def nilpotent_sizes(a, kmax=3):
    """|(a-1)^k| for k=1..kmax; a is unipotent of order k where this first vanishes."""
    n = a - eye(len(a))
    out, power = [], n
    for _ in range(kmax):
        out.append(size(power))
        power = power.dot(n)
    return out


def symplectic(n):
    j = obj((2 * n, 2 * n))
    for k in range(n):
        j[k, n + k], j[n + k, k] = ONE, -ONE
    return j


# ------------------------------- second-order automatic differentiation ("jets")
class Jet:
    """Value, gradient and Hessian of a function of n variables."""

    __slots__ = ("v", "g", "h")

    def __init__(self, v, g, h):
        self.v, self.g, self.h = v, g, h

    def _lift(self, o):
        if isinstance(o, Jet):
            return o
        return Jet(mpc(o), 0 * self.g, 0 * self.h)

    def __add__(self, o):
        o = self._lift(o)
        return Jet(self.v + o.v, self.g + o.g, self.h + o.h)

    __radd__ = __add__

    def __neg__(self):
        return Jet(-self.v, -self.g, -self.h)

    def __sub__(self, o):
        return self + (-self._lift(o))

    def __rsub__(self, o):
        return self._lift(o) - self

    def __mul__(self, o):
        if not isinstance(o, Jet):
            return Jet(self.v * o, self.g * o, self.h * o)
        cross = np.outer(self.g, o.g)
        return Jet(
            self.v * o.v,
            self.v * o.g + o.v * self.g,
            self.v * o.h + o.v * self.h + cross + cross.T,
        )

    __rmul__ = __mul__

    def compose(self, f, f1, f2):
        return Jet(f, f1 * self.g, f1 * self.h + f2 * np.outer(self.g, self.g))

    def inverse(self):
        w = 1 / self.v
        return self.compose(w, -w * w, 2 * w**3)

    def __truediv__(self, o):
        return self * (o.inverse() if isinstance(o, Jet) else 1 / mpc(o))

    def root(self, branch):
        """Square root on the branch whose value is `branch`."""
        if abs(branch * branch - self.v) > 1e-30 * (1 + abs(self.v)):
            raise ValueError("wrong branch value supplied for a distance")
        return self.compose(branch, 1 / (2 * branch), -1 / (4 * branch**3))


def variables(point):
    n = len(point)
    out = []
    for k, value in enumerate(point):
        g = obj(n)
        g[k] = ONE
        out.append(Jet(mpc(value), g, obj((n, n))))
    return out


# ------------------------------------------ analytic continuation of linear ODEs
class LinearODE:
    """X'(s) = A(s) X with A = P(s)/D(s), D = s^a (1+s^2)^b, P polynomial.

    P is recovered from values of A by exact interpolation and then verified at
    points that were not used for the interpolation.
    """

    def __init__(self, func, zero_pole=0, bmax=9):
        self.func, self.a = func, zero_pole
        tests = [point("0.31", "0.17"), point("-1.3", "0.45")]
        truth = [func(s) for s in tests]
        self.n = len(truth[0])
        for b in range(0, bmax + 1):
            self.b = b
            nodes = zero_pole + 2 * b + 6
            radius = mpfr("1.9")
            w = [gmpy2.exp(2 * PI * I * k / nodes) for k in range(nodes)]
            vals = [func(radius * x) * self.den(radius * x) for x in w]
            coef = []
            for j in range(nodes):
                c = sum(
                    (vals[k] * w[(-j * k) % nodes] for k in range(nodes)),
                    obj((self.n, self.n)),
                )
                coef.append(c / (nodes * radius**j))
            self.p = coef
            self.fit_error = max(
                size(self.eval_p(s) / self.den(s) - t) / (1 + size(t))
                for s, t in zip(tests, truth)
            )
            if self.fit_error < 1e-38:
                break
        else:
            raise RuntimeError(f"not rational with expected poles: {self.fit_error}")
        big = max(size(c) for c in self.p)
        for c in self.p:
            for idx in np.ndindex(c.shape):
                if abs(c[idx]) < 1e-42 * big:
                    c[idx] = mpc(0)
        while len(self.p) > 1 and size(self.p[-1]) == 0:
            self.p.pop()
        d = [ONE]
        for _ in range(self.b):
            d = polymul(d, [ONE, mpc(0), ONE])
        self.d = [mpc(0)] * self.a + d

    def den(self, s):
        return s**self.a * (1 + s * s) ** self.b

    def eval_p(self, s):
        out = obj((self.n, self.n))
        for c in reversed(self.p):
            out = out * s + c
        return out

    def step(self, s0, s1, digits):
        """Propagator from s0 to s1 by one Taylor series about s0."""
        h = s1 - s0
        sing = [I, -I] + ([mpc(0)] if self.a else [])
        ratio = float(abs(h) / min(abs(s0 - x) for x in sing))
        if not ratio < 0.75:
            raise RuntimeError(f"path passes too close to a singular point: {ratio}")
        order = int(digits / -math.log10(ratio)) + 14

        # Shift polynomials to s0 and rescale the variable by h.
        def shift(c, scale=ONE):
            out = []
            for k in range(len(c)):
                t = 0 * c[0]
                for j in range(len(c) - 1, k - 1, -1):
                    t = t * s0 + c[j] * math.comb(j, k)
                out.append(t * h**k * scale)
            return out

        d = shift(self.d)
        entries = []
        for j, c in enumerate(shift(self.p, h)):
            entries += [
                (j, r, q, c[r, q]) for r, q in np.ndindex(c.shape) if c[r, q] != 0
            ]
        x = [eye(self.n)]
        for m in range(order):
            y = obj((self.n, self.n))
            for j, r, q, v in entries:
                if j <= m:
                    y[r] += v * x[m - j][q]
            for k in range(1, min(len(d), m + 1)):
                y -= d[k] * (m + 1 - k) * x[m + 1 - k]
            x.append(y / (d[0] * (m + 1)))
        out = obj((self.n, self.n))
        for c in reversed(x):
            out = out + c
        return out

    def along(self, path, digits=44):
        out = eye(self.n)
        for s0, s1 in zip(path, path[1:]):
            out = self.step(s0, s1, digits).dot(out)
        return out


def circle(center, start, steps, turns=1):
    return [
        center + (start - center) * gmpy2.exp(2 * PI * I * turns * k / steps)
        for k in range(steps + 1)
    ]


def line(a, b, steps):
    return [a + (b - a) * mpfr(k) / steps for k in range(steps + 1)]


def loop_path(center, base=mpc(0), variant=0):
    """Counterclockwise loop from `base` round `center` (= +i or -i).

    variant 0: circle through 0.  variant 1: keyhole of radius 0.6 (a different,
    homotopic path, used to measure the error).  variant 2: from base 1, keeping
    away from s=0 where the project's equation has an apparent singularity.
    """
    if variant == 0:
        return circle(center, base, 16)
    if variant == 1:
        entry = center * mpfr("0.4")
        out, ring = line(base, entry, 2), circle(center, entry, 14)
    else:
        entry = center + (base - center) / abs(base - center) * mpfr("0.5")
        out, ring = line(base, entry, 4), circle(center, entry, 14)
    return out + ring[1:] + out[::-1][1:]


def loop_infinity():
    """Large counterclockwise loop enclosing both +i and -i, from base 0."""
    ray = line(mpc(0), point("2.4"), 6)
    return ray + circle(mpc(0), ray[-1], 28)[1:] + ray[::-1][1:]


def words(p, m):
    """Seven conjugation-invariant traces of a pair of matrices.

    The first two only restate unipotency; the other five involve both matrices.
    The last is the trace of the group commutator M+ M- M+^-1 M-^-1.
    """
    pi, mi = inv(p), inv(m)
    pm = m.dot(p)
    return [
        tr(p),
        tr(m),
        tr(pm),
        tr(mi.dot(p)),
        tr(pm.dot(pm)),
        tr(pm.dot(mi.dot(p))),
        tr(p.dot(m).dot(pi).dot(mi)),
    ]


def commutator(p, m):
    return p.dot(m) - m.dot(p)


# --------------------------------------------------- the parabolic Lagrange orbit
class Lagrange:
    """Parabolic equilateral solution, body 1->2 counterclockwise about body 3."""

    def __init__(self, masses, qp=None):
        self.m = [
            (
                mpfr(x)
                if not isinstance(x, Fraction)
                else mpfr(x.numerator) / x.denominator
            )
            for x in masses
        ]
        m1, m2, m3 = self.m
        self.M = m1 + m2 + m3
        self.s2 = m1 * m2 + m2 * m3 + m3 * m1
        self.sigma = self.s2 / self.M**2
        # qp chosen so that the total angular momentum is +1 (see `kinematics`).
        self.qp = self.M / (2 * self.s2**2) if qp is None else mpfr(qp)
        self.T = gmpy2.sqrt(2 * self.qp**3 / self.M)
        w = mpc(mpfr(1) / 2, gmpy2.sqrt(mpfr(3)) / 2)
        raw = [ONE, w, mpc(0)]
        com = sum(a * b for a, b in zip(self.m, raw)) / self.M
        self.c = [x - com for x in raw]

    def plane(self, s):
        """(z, zbar) positions and momenta; zbar is independent for complex s."""
        u, v = 1 + I * s, 1 - I * s
        z, zb = self.qp * u * u, self.qp * v * v
        clock = self.T * (1 + s * s)
        dz, dzb = 2 * I * self.qp * u / clock, -2 * I * self.qp * v / clock
        pos = [(c * z, c.conjugate() * zb) for c in self.c]
        mom = [(m * c * dz, m * c.conjugate() * dzb) for m, c in zip(self.m, self.c)]
        return pos, mom

    @staticmethod
    def xy(pair):
        return (pair[0] + pair[1]) / 2, (pair[0] - pair[1]) / (2 * I)

    def state(self, s, dim=2):
        """Inertial Cartesian phase point (x1,y1[,z1],x2,...; p1x,...)."""
        pos, mom = self.plane(s)
        pad = [mpc(0)] * (dim - 2)
        q, p = [], []
        for a in pos:
            q += list(self.xy(a)) + pad
        for a in mom:
            p += list(self.xy(a)) + pad
        return q + p

    def radius(self, s):
        """Common mutual distance."""
        return self.qp * (1 + s * s)

    def clock(self, s):
        return self.T * (1 + s * s)


def newton(x, m, dim, branch, law="newton"):
    """Unreduced n-body Hamiltonian in inertial coordinates; three bodies."""
    q, p = x[: 3 * dim], x[3 * dim :]
    h = 0
    for j in range(3):
        for k in range(dim):
            h = p[j * dim + k] * p[j * dim + k] / (2 * m[j]) + h
    for a, b in ((0, 1), (1, 2), (0, 2)):
        d2 = 0
        for k in range(dim):
            d = q[a * dim + k] - q[b * dim + k]
            d2 = d * d + d2
        if law == "newton":
            h = h - m[a] * m[b] * d2.root(branch).inverse()
        else:  # harmonic
            h = h + m[a] * m[b] * d2 / 2
    return h


def flow_matrix(h, clock):
    """clock * J * Hess(H) and clock * J * grad(H)."""
    n = len(h.g) // 2
    a = np.concatenate([h.h[n:], -h.h[:n]]) * clock
    f = np.concatenate([h.g[n:], -h.g[:n]]) * clock
    return a, f


def cartesian_system(orbit, dim):
    def func(s):
        h = newton(variables(orbit.state(s, dim)), orbit.m, dim, orbit.radius(s))
        return flow_matrix(h, orbit.clock(s))[0]

    return func


def curve_residual(state, field):
    """max |d state/ds - field| at complex test points (central differences)."""
    out, h = [], mpfr("1e-17")
    for s in (point("0.37", "0.21"), point("-0.8", "0.33"), point("1.9", "-0.4")):
        num = [
            (8 * (a - b) - (c - d)) / (12 * h)
            for a, b, c, d in zip(
                state(s + h), state(s - h), state(s + 2 * h), state(s - 2 * h)
            )
        ]
        ref = field(s)
        out.append(dist(num, ref) / (1 + size(ref)))
    return largest(out)


def scalar_nve(mu, damping=4):
    """Hand-derived normal variational equation (damping=4; other values are wrong on purpose).

    Write dz_j = zeta*u_j, dzbar_j = zetabar*v_j.  Since
    d(z/|z|^3) = |z|^-3 * (-dz/2 - (3/2)(z/zbar) dzbar), Newton's equations give
      u_j'' + 2(zeta'/zeta) u_j' = |zeta|^-3 [ (3/2)M u_j - (3/2) sum_k m_k d_jk^2 (v_k-v_j) ]
    (time derivatives, d_jk = c_k-c_j, sum m_j u_j = 0) and the conjugate one for v.
    The mass-weighted complement of {translations, c} is one-dimensional, spanned by
    a unit vector e; u=a*e, v=b*conj(e).  It is symplectically orthogonal to the
    translation and Kepler (u=c, v=conj c) blocks, which carry P, L and H, so it is
    the normal variational equation.  Replacing t by s gives the pair of equations in
    the module docstring with mu = |coupling|/M.  `nve_embedding` checks this numerically.
    """

    def func(s):
        d = 1 + s * s
        a = obj((4, 4))
        a[0, 2] = a[1, 3] = ONE
        a[2, 0] = a[3, 1] = 3 / d
        a[2, 1] = a[3, 0] = 2 * mu / d
        a[2, 2], a[3, 3] = -(2 * s + damping * I) / d, -(2 * s - damping * I) / d
        return a

    return func


def indicial_coefficients(func, center, radius="0.5", nodes=120):
    """(P, Q) such that x ~ (s-center)^e requires det(e(e-1) - e P - Q) = 0, for the system x'' = R x' + S x.

    P is the residue of R and Q the coefficient of (s-center)^-2 in S, both by contour integration of the lower
    half of the first-order matrix `func`.  The last value is the largest pole coefficient that would make the
    point irregular; it must vanish.
    """
    second, first, deeper = obj((2, 4)), obj((2, 4)), obj((2, 4))
    for k in range(nodes):
        e = mpfr(radius) * gmpy2.exp(2 * PI * I * k / nodes)
        low = func(center + e)[2:, :] / nodes
        first, second, deeper = (
            first + low * e,
            second + low * e * e,
            deeper + low * e * e * e,
        )
    return first[:, 2:], second[:, :2], max(size(second[:, 2:]), size(deeper))


def nve_embedding(orb):
    """E(s): (a,b,a',b') -> (dx1,dy1,...; dp1x,...) of the inertial problem, u=a*e, v=b*conj(e).

    e spans the mass-weighted complement of {translations, c}, sum m|e|^2 = 1, with its
    phase chosen so that the coupling is real and positive.
    """
    m, c = orb.m, orb.c
    e = [
        m[(j + 1) % 3] * m[(j + 2) % 3] * (c[(j + 2) % 3] - c[(j + 1) % 3]).conjugate()
        for j in range(3)
    ]
    norm = gmpy2.sqrt(sum(m[j] * abs(e[j]) ** 2 for j in range(3)))
    e = [x / norm for x in e]
    tide = [
        -mpfr(3)
        / 2
        * sum(
            m[k] * (c[k] - c[j]) ** 2 * (e[k] - e[j]).conjugate()
            for k in range(3)
            if k != j
        )
        for j in range(3)
    ]
    kappa = sum(m[j] * e[j].conjugate() * tide[j] for j in range(3))
    if abs(kappa) > 1e-20 * orb.M:
        turn = gmpy2.sqrt(kappa / abs(kappa))
        e = [x * turn for x in e]

    def embed(s):
        u, v = 1 + I * s, 1 - I * s
        z, zb, dz, dzb = (
            orb.qp * u * u,
            orb.qp * v * v,
            2 * I * orb.qp * u,
            -2 * I * orb.qp * v,
        )
        out = obj((12, 4))
        for col in range(4):
            a, b, a1, b1 = eye(4)[col]
            for j in range(3):
                f = e[j].conjugate()
                pos = (z * a * e[j], zb * b * f)
                mom = tuple(
                    m[j] * x / orb.clock(s)
                    for x in ((dz * a + z * a1) * e[j], (dzb * b + zb * b1) * f)
                )
                out[2 * j : 2 * j + 2, col] = orb.xy(pos)
                out[6 + 2 * j : 8 + 2 * j, col] = orb.xy(mom)
        return out

    return embed


def nve_defect(orb, embed, small):
    """Size of E' + E*N - A*E (N = `small`), zero iff E maps solutions of N to solutions of A.

    Each of the 12 rows is measured against its own largest term, because positions and
    momenta (and light and heavy bodies) differ by many orders of magnitude.
    """
    full, h, out = cartesian_system(orb, 2), mpfr("1e-17"), []
    for s in (point("0.37", "0.21"), point("-0.8", "0.33"), point("1.9", "-0.4")):
        slope = (
            8 * (embed(s + h) - embed(s - h)) - (embed(s + 2 * h) - embed(s - 2 * h))
        ) / (12 * h)
        want = full(s).dot(embed(s))
        carried = embed(s).dot(small(s))
        out += [
            size(slope[r] + carried[r] - want[r])
            / size([*slope[r], *carried[r], *want[r]])
            for r in range(12)
        ]
    return largest(out)


def integral_gradients(orb, s):
    """Gradients of Px, Py, L and H on the orbit."""
    x = variables(orb.state(s))
    h = newton(x, orb.m, 2, orb.radius(s))
    px, py = x[6] + x[8] + x[10], x[7] + x[9] + x[11]
    ang = total(x[2 * j] * x[7 + 2 * j] - x[2 * j + 1] * x[6 + 2 * j] for j in range(3))
    return np.array([f.g for f in (px, py, ang, h)])


def predicted_minf(sigma):
    """Characteristic polynomial of M-*M+ implied by the claimed exponents."""
    r = gmpy2.sqrt(abs(1 - 3 * sigma))
    out = [ONE]
    for sign in (1, -1):
        x = gmpy2.sqrt(13 + 12 * sign * r)
        out = polymul(
            out, [ONE, mpc(2 * gmpy2.cos(PI * x)), ONE]
        )  # exp(2 pi i L), L=(3+x)/2
    return out


# ------------------------------------------------------------------ KS lift
def ks_map(q):
    a, b, c, d = q
    return [2 * (a * c + b * d), 2 * (a * d - b * c), a * a + b * b - c * c - d * d]


def ks_jac(q):
    a, b, c, d = q
    return [
        [2 * c, 2 * d, 2 * a, 2 * b],
        [2 * d, -2 * c, -2 * b, 2 * a],
        [2 * a, 2 * b, -2 * c, -2 * d],
    ]


def total(items):
    items = list(items)
    out = items[0]
    for x in items[1:]:
        out = out + x
    return out


def lifted_K(x, m, r3_branch, coupled=True):
    """K = r1 r2 r3 (H+p_t) in the chart whose two spinors join a-c and b-c.

    Coordinates (q1[4], q2[4], t, P1[4], P2[4], p_t).  coupled=False drops the a-b
    attraction and the recoil term: two uncoupled Kepler problems, integrable.
    """
    ma, mb, mc = m
    q1, q2, P1, P2, pt = x[0:4], x[4:8], x[9:13], x[13:17], x[17]
    mu1, mu2 = ma * mc / (ma + mc), mb * mc / (mb + mc)
    r1, r2 = total(a * a for a in q1), total(a * a for a in q2)
    d = [a - b for a, b in zip(ks_map(q1), ks_map(q2))]
    r3 = total(a * a for a in d).root(r3_branch)
    first = total(a * a for a in P1) / (8 * mu1) - ma * mc
    second = total(a * a for a in P2) / (8 * mu2) - mb * mc
    inner = r2 * first + r1 * second + pt * r1 * r2
    if coupled:
        a1 = [total(u * v for u, v in zip(row, P1)) for row in ks_jac(q1)]
        a2 = [total(u * v for u, v in zip(row, P2)) for row in ks_jac(q2)]
        inner = inner + total(u * v for u, v in zip(a1, a2)) / (16 * mc)
    k = r3 * inner
    return k - ma * mb * r1 * r2 if coupled else k


def lifted_state(orbit, s):
    """The Lagrange orbit lifted to Xi1=Xi2=0, K=0 (orbit plane = KS z,x plane)."""
    pos, mom = orbit.plane(s)
    qs, ps = [], []
    for body in (0, 1):
        chi = gmpy2.sqrt(orbit.c[body] - orbit.c[2]) * gmpy2.sqrt(orbit.qp)
        up, um = chi * (1 + I * s), chi.conjugate() * (1 - I * s)
        q = [(up + um) / 2, mpc(0), (up - um) / (2 * I), mpc(0)]
        re, im = orbit.xy(mom[body])
        w = [im, mpc(0), re]
        qs += q
        ps += [
            sum((row[k] * wi for row, wi in zip(ks_jac(q), w)), mpc(0))
            for k in range(4)
        ]
    return qs + [orbit.T * (s + s**3 / 3)] + ps + [mpc(0)]


def lifted_system(orbit, field=False):
    def func(s):
        k = lifted_K(variables(lifted_state(orbit, s)), orbit.m, orbit.radius(s))
        a, f = flow_matrix(k, orbit.clock(s) / orbit.radius(s) ** 3)
        return f if field else a

    return func


# --------------------------------------------- objects under test (project side)
def declared_reduced_H(x, m1, m2, r2_branch, r3_branch):
    """Reduced Hamiltonian exactly as declared in proof section R1 (m3=k=1)."""
    q1, q2, q3, p1, p2, p3 = x
    big = p3 * q2 - p2 * q3 - 1
    iq1 = q1.inverse()
    return (
        (1 + 1 / m1) / 2 * (p1 * p1 + big * big * iq1 * iq1)
        + (1 + 1 / m2) / 2 * (p2 * p2 + p3 * p3)
        + p1 * p2
        - p3 * big * iq1
        - m1 * iq1
        - m2 * (q2 * q2 + q3 * q3).root(r2_branch).inverse()
        - m1 * m2 * ((q1 - q2) * (q1 - q2) + q3 * q3).root(r3_branch).inverse()
    )


def declared_curve(m1, m2):
    """Proof section R2: phase curve and singular points as printed."""
    r3 = gmpy2.sqrt(mpfr(3))
    S1, S2, S3 = m1 + m2 + 1, m1 * m2 + m1 + m2, m2 + 2
    A, B = m2 * (1 - m1) / (m1 * S3), -r3 * S1 * m2 / (S2 * S3)
    C, D = r3 * m2 * (m1 + 1) / (m1 * S3), -m2 * (S2 + m1 * m2 - 1) / (S2 * S3)
    a, b = 2 * S1 * S2 / (m1**2 * S3**2), -2 * r3 * m2 * S1 / (m1 * S3**2)
    c, d = -S2, 2 * S1 * (m2**2 + m2 + 1) / (S3**2 * S2)
    t0 = r3 * m1 * m2 / (2 * S2)
    rho = m1 * S3 / (2 * S2)  # t1,t2 = t0 +- i*rho

    def state(w):
        q = -(a * w * w + b * w + d) / c
        return [q, q / 2, r3 * q / 2, w / q, (A * w + B) / q, (C * w + D) / q]

    def dq(w):
        return -(2 * a * w + b) / c

    return state, dq, t0, rho, S2


def whittaker_nve(m1, m2):
    """Proof section R3: J4*(dq/dw)*Hess(K), K=-p1(H=0), as a function of s."""
    state, dq, t0, rho, _ = declared_curve(m1, m2)

    def func(s):
        w = t0 + rho * s
        pt = state(w)
        h = declared_reduced_H(variables(pt), m1, m2, pt[0], pt[0])
        idx = [1, 2, 4, 5]
        g, hh, gp, hpp = h.g, h.h, h.g[3], h.h[3, 3]
        k = obj((4, 4))
        for r, i in enumerate(idx):
            for c, j in enumerate(idx):
                k[r, c] = (
                    hh[i, j] / gp
                    - hh[i, 3] * g[j] / gp**2
                    - g[i] * hh[3, j] / gp**2
                    + g[i] * hpp * g[j] / gp**3
                )
        return symplectic(2).dot(k) * dq(w) * rho

    return func


def boucher_weil_annex1(m1, m2, corrected):
    """4x4 normal system of Boucher-Weil, Annex 1 (published anchor).

    corrected=True restores the factor (m1+1) that is missing from the printed s8.
    """
    r3 = gmpy2.sqrt(mpfr(3))
    S, E = m1 + m2 + 1, (m1 - 1) * (m1 + 1)
    delta = m2 * (m1 * m2 + m1 + m2) ** 3 / (2 * m1 * S**3)

    def func(x):
        n1 = 4 * S * m1 * x * (x * x + 1)
        n2 = (1 + x * x) ** 2 * x * x
        s1 = (
            m2
            * ((-5 * m1**2 - 5 - 14 * m1) * x**2 + 4 * r3 * E * x - (m1 - 1) ** 2)
            / n1
        )
        s2 = (
            -3 * r3 * E * m2 * x**2
            - 4 * (m1 + 1) * (m1 * m2 - 2 * m1 + m2) * x
            + r3 * E * m2
        ) / n1
        s3 = (
            -3 * r3 * E * m2 * x**2
            + (-4 * m1**2 * m2 - 8 * m1 - 4 * m2 - 24 * m1 * m2 - 8 * m1**2) * x
            + r3 * E * m2
        ) / n1
        s4 = (
            m2
            * ((m1**2 + 1 + 10 * m1) * x**2 - 4 * r3 * E * x - 3 * (m1 + 1) ** 2)
            / n1
        )
        s5 = S * (x * x + 1) / (2 * m1 * m2 * (m1 + m2 + m1 * m2) ** 2)
        s6 = (
            delta
            * (m1 + 1)
            * (
                (-13 * m1**2 * m2 - 2 * m1**2 - 24 * m1 * m2 - 2 * m1 - 13 * m2) * x**2
                + 4 * r3 * E * m2 * x
                - m2 * (m1 - 1) ** 2
            )
            / n2
        )
        s7 = (
            delta
            * (
                -3
                * r3
                * (m1**2 * m2 + 2 * m1**2 + 4 * m1 * m2 + 2 * m1 + m2)
                * (m1 - 1)
                * x**2
                - 4 * m2 * (m1 + 1) * (m1**2 + 4 * m1 + 1) * x
                + r3 * (m1 - 1) * m2 * (m1 + 1) ** 2
            )
            / n2
        )
        s8 = (
            delta
            * (
                (-7 * m1**2 * m2 + 10 * m1**2 + 12 * m1 * m2 + 10 * m1 - 7 * m2) * x**2
                - 4 * r3 * E * m2 * x
                - 3 * m2 * (m1 + 1) ** 2
            )
            / n2
        )
        if corrected:
            s8 = s8 * (m1 + 1)
        z = mpc(0)
        return np.array(
            [[s1, s2, s5, z], [s3, s4, z, s5], [s6, s7, -s1, -s3], [s7, s8, -s2, -s4]],
            dtype=object,
        ) + obj((4, 4))

    return func


def object_under_test_project_K(repo, states, masses):
    """Evaluate the project's frozen KS Hamiltonian at given 18-vectors."""
    sys.path.insert(0, str(repo))
    from src.python.n3bp_qualification import SystemParameters
    from src.python.wp2_multi_v1 import MultiKSState, regularized_hamiltonian

    par = SystemParameters(
        masses=np.array(masses, dtype=float), gravitational_constant=1.0
    )
    out = []
    for x in states:
        x = np.array(x, dtype=float)
        st = MultiKSState(
            chart="central-3",
            q1=x[0:4],
            q2=x[4:8],
            physical_time=x[8],
            P1=x[9:13],
            P2=x[13:17],
            p_t=x[17],
        )
        out.append(regularized_hamiltonian(st, par))
    return out


def object_under_test_project_sigma(repo, triples):
    """Ask the project's production certificate for its infinity polynomial."""
    sys.path.insert(0, str(repo))
    from src.python.wp4_mr_repl_v1 import reproduce

    return [
        [Fraction(c) for c in reproduce(t).as_payload()["infinity_charpoly"]]
        for t in triples
    ]


# ------------------------------------------------------------------- the checks
class Report:
    """Collects checks; `sink` receives each one at once, so a later crash loses nothing."""

    def __init__(self, sink=None):
        self.checks, self.sink = [], sink

    def add(self, cid, claim, method, observed, criterion, passed, kind="reference"):
        if re.search(r"(?<![A-Za-z])(nan|inf)(?![A-Za-z])", observed, re.IGNORECASE):
            passed, observed = False, observed + " [rejected: non-finite value]"
        self.checks.append(
            dict(
                id=cid,
                claim_tested=claim,
                method=method,
                observed=observed,
                criterion=criterion,
                passed=bool(passed),
                kind=kind,
                post_hoc=cid in POST_HOC,
                post_hoc_change=POST_HOC.get(cid),
            )
        )
        if self.sink:
            self.sink(self.checks[-1])


LIFT_MASSES = ("generic 2:3:1", "equal (sigma=1/3)")


def mass_table():
    F = Fraction
    root3 = gmpy2.sqrt(mpfr(3))
    return [
        ("equal (sigma=1/3)", (F(1), F(1), F(1))),
        ("generic 2:3:1", (F(2), F(3), F(1))),
        ("sigma=8/27, 1:1:5/2", (F(1), F(1), F(5, 2))),
        ("sigma=8/27, 1:1:1/4", (F(1), F(1), F(1, 4))),
        ("sigma=2/9, 1:1:(5+3*sqrt3)/2", (mpfr(1), mpfr(1), (5 + 3 * root3) / 2)),
        ("sigma=7/48 (Tsygvintsev 2007)", solve_sigma(F(7, 48))),
        ("sigma=5/24 (Tsygvintsev 2007)", solve_sigma(F(5, 24))),
        ("one light body 1:1:1e-6", (F(1), F(1), F(1, 10**6))),
        ("one heavy body 1e-3:1:1e-3", (F(1, 1000), F(1), F(1, 1000))),
        ("Sun-Earth-Moon-like", (F(3, 10**6), F(37, 10**9), F(1))),
    ]


def solve_sigma(sigma):
    """Masses (1,1,m) with the requested sigma: (1+2m) = sigma (2+m)^2, larger root."""
    s = mpfr(sigma.numerator) / sigma.denominator
    b, c = 4 - 2 / s, 4 - 1 / s
    return (mpfr(1), mpfr(1), (-b + gmpy2.sqrt(b * b - 4 * c)) / 2)


def mu_of(sigma):
    return mpfr(3) / 2 * gmpy2.sqrt(abs(1 - 3 * sigma))


@lru_cache(maxsize=None)
def reference_pair(name):
    """Orbit and the 4x4 monodromy pair (M+, M-) for one row of the mass table."""
    orb = Lagrange(dict(mass_table())[name])
    _, p, m = pair_monodromy(scalar_nve(mu_of(orb.sigma)))
    return orb, p, m


def pair_monodromy(func, zero_pole=0, base=mpc(0), variant=0, digits=44):
    ode = LinearODE(func, zero_pole)
    return (
        ode,
        ode.along(loop_path(I, base, variant), digits),
        ode.along(loop_path(-I, base, variant), digits),
    )


def part_exact(rep, repo):
    """Exact symbolic statements, for all masses at once."""
    m = sp.symbols("m1 m2 m3", positive=True)
    L, sig, lam, s = sp.symbols("L sigma lambda s")
    w = sp.Rational(1, 2) + sp.sqrt(3) / 2 * sp.I
    raw = [sp.Integer(1), w, sp.Integer(0)]
    M = sum(m)
    d2 = [[sp.expand((raw[k] - raw[j]) ** 2) for k in range(3)] for j in range(3)]
    b = sp.zeros(3)
    for j in range(3):
        for k in range(3):
            if j != k:
                b[j, k] += -sp.Rational(3, 2) * m[k] * d2[j][k]
                b[j, j] += sp.Rational(3, 2) * m[k] * d2[j][k]
    bbar = b.applyfunc(sp.conjugate)
    sigma = (m[0] * m[1] + m[1] * m[2] + m[2] * m[0]) / M**2
    # B*conj(B) has eigenvalues 0 (translation), (3M/2)^2 (Kepler) and coupling^2.
    prod = (b * bbar).applyfunc(sp.expand)
    x = sp.Symbol("x")
    target = (
        x
        * (x - sp.Rational(9, 4) * M**2)
        * (x - sp.Rational(9, 4) * M**2 * (1 - 3 * sigma))
    )
    residual = sp.simplify(sp.expand(prod.charpoly(x).as_expr() - target))
    rep.add(
        "exact-coupling",
        "The coupling strength depends on the masses only through sigma: mu^2=(9/4)(1-3 sigma)",
        "Spectrum of the tidal coupling B*conj(B) of the unreduced problem, symbolic masses. This proves the "
        "mass law only; the reduction to the scalar pair is a written derivation, see nve-solves-unreduced",
        f"charpoly - x(x-9M^2/4)(x-9M^2(1-3sigma)/4) = {residual}",
        "== 0 identically",
        residual == 0,
    )

    # Indicial equations of the scalar pair: typed in by hand, and derived from the poles of scalar_nve.
    fin = [
        sp.factor(2 * sp.I * lam * (lam - 1) + (2 * sp.I + sgn * 4 * sp.I) * lam)
        for sgn in (1, -1)
    ]
    roots = sorted(r for f in fin for r in sp.solve(f, lam))
    expected, tol, t = [-2, 0, 0, 2], CRITERIA["identity"], Track()

    def miss(damping, mu, center, sides):
        """Largest coefficient error of the two indicial polynomials e(e-1) - e*p, which must have roots {0, 1+p}."""
        first, second, irregular = indicial_coefficients(
            scalar_nve(mu, damping), center
        )
        return max(
            irregular,
            size(second),
            abs(first[0, 1]),
            abs(first[1, 0]),
            largest(abs(first[k, k] + 1 - want) for k, want in enumerate(sides)),
        )

    for _, masses in mass_table():
        mu = mu_of(Lagrange(masses).sigma)
        for center, sides in ((I, (-2, 2)), (-I, (2, -2))):
            t.put(right=miss(4, mu, center, sides), wrong=miss(2, mu, center, sides))
    rep.add(
        "exact-finite-exponents",
        "(a) exponents at the finite singularities are integers",
        "Indicial equation at s=+i, typed in by hand and solved exactly; and the indicial equations at s=+i and "
        "s=-i derived from the poles of the shared normal equation by contour integration, "
        f"{len(mass_table())} mass triples",
        f"exponents at s=i: {roots}; the equations derived from the shared function have the same exponents to "
        f"{t.hi('right'):.1e}",
        f"exactly {expected} (integers, so all monodromy eigenvalues are 1), and the same from the shared function "
        f"to {tol:g}",
        roots == expected and t.hi("right") < tol,
    )
    rep.add(
        "control-exponent-test-can-fail",
        "The exponent test rejects a wrong normal equation",
        "Same derivation from the shared function with 4i replaced by 2i, whose exponents are integers too",
        f"smallest error of an exponent {t.lo('wrong'):.3g}",
        f"> {CRITERIA['control_reject']:g}",
        t.lo("wrong") > CRITERIA["control_reject"],
        "negative_control",
    )
    # At infinity a ~ s^e: e(e-1)+2e = 3 +- 2mu. L = e+2 in the published gauge.
    e = L - 2
    quartic = (e * (e + 1) - 3) ** 2 - 4 * sp.Rational(9, 4) * (1 - 3 * sig)
    claim = ((2 * L - 3) ** 2 - 13) ** 2 - 144 * (1 - 3 * sig)
    published = L**4 - 6 * L**3 + 7 * L**2 + 6 * L + 27 * sig - 8
    ok = sp.expand(16 * quartic - claim) == 0 and sp.expand(16 * published - claim) == 0
    rep.add(
        "exact-infinity-exponents",
        "(b) ((2L-3)^2-13)^2 = 144(1-3 sigma)",
        "Indicial polynomial at infinity, read off by hand from the hand-derived equation, L = exponent + 2",
        f"identical to the claimed relation and to the quartic printed in the proof document: {ok}",
        "polynomial identity",
        ok,
    )
    wrong = sp.expand(
        16 * quartic - (((2 * L - 3) ** 2 - 13) ** 2 - 144 * (1 - 4 * sig))
    )
    rep.add(
        "control-wrong-exponent-law",
        "A wrong mass law must be rejected",
        "Same identity with 1-4 sigma",
        f"residual {wrong}",
        "!= 0",
        wrong != 0,
        "negative_control",
    )

    # sigma range, and a proof that Minf is never unipotent on it.
    gap = (
        sp.Rational(1, 3)
        - sigma
        - ((m[0] - m[1]) ** 2 + (m[1] - m[2]) ** 2 + (m[2] - m[0]) ** 2) / (6 * M**2)
    )
    odd_squares = [k * k for k in range(1, 30, 2)]
    no_odd = not [k for k in odd_squares if 13 <= k < 25]
    pairs = [(a, 26 - a) for a in odd_squares if 26 - a in odd_squares]
    forced = {
        sp.Rational(1, 3) * (1 - sp.Rational((a - 13) ** 2, 144)) for a, _ in pairs
    }
    ok = (
        sp.simplify(gap) == 0
        and no_odd
        and sorted(pairs) == [(1, 25), (25, 1)]
        and forced == {0}
    )
    rep.add(
        "exact-sigma-and-odd-squares",
        "0<sigma<=1/3 and infinity is never unipotent there",
        "Sum-of-squares identity; the project's x^2+y^2=26 argument; and a shorter second proof: "
        "x^2=13+12*sqrt(1-3 sigma) lies in [13,25), which contains no odd square",
        f"odd-square pairs {pairs}, sigma forced to {forced}; odd squares in [13,25): "
        f"{[k for k in odd_squares if 13 <= k < 25]}",
        "identity holds, only sigma=0 is unipotent",
        ok,
    )


def part_scalar(rep, repo):
    """Monodromy of the 4x4 normal equation for many masses."""
    rows, t, tol = [], Track(), CRITERIA["monodromy"]
    for name, _ in mass_table():
        orb, p, m = reference_pair(name)
        ode = LinearODE(scalar_nve(mu_of(orb.sigma)))
        p2 = ode.along(loop_path(I, variant=1), 48)
        m2 = ode.along(loop_path(-I, variant=1), 48)
        big = ode.along(loop_infinity())
        c = commutator(p, m)
        err = largest([size(p - p2), size(m - m2), size(c - commutator(p2, m2))])
        n = p - eye(4)
        rank2 = largest(
            abs(n[a, b] * n[c_, d] - n[a, d] * n[c_, b])
            for a in range(4)
            for c_ in range(4)
            for b in range(4)
            for d in range(4)
        )
        t.put(
            err=err,
            margin=size(c) / max(err, 1e-50),
            unipotent=dist(charpoly(p), unipotent_poly(4)),
            unipotent_m=dist(charpoly(m), unipotent_poly(4)),
            square=size(n.dot(n)),
            minor_over_error=float(rank2) / max(err, 1e-50),
            infinity=dist(charpoly(m.dot(p)), predicted_minf(orb.sigma)),
            product=size(big - m.dot(p)),
            wrong_order=size(big - p.dot(m)) / size(c),
        )
        rows.append(
            f"{name}: sigma={float(orb.sigma):.6g}, |[M+,M-]|={size(c):.3g}, "
            f"4-tr(M-M+)={finite((4 - tr(m.dot(p))).real):.3g}, error={err:.1e}"
        )
    worst_fin = max(t.hi("unipotent"), t.hi("unipotent_m"))
    jordan_ok = t.hi("square") < tol and t.lo("minor_over_error") > CRITERIA["margin"]
    rep.add(
        "nve-finite-unipotent",
        "(a) both finite monodromies are unipotent",
        f"4x4 monodromy, 50 digits, {len(rows)} mass triples; charpoly against (x-1)^4",
        f"largest deviation {worst_fin:.1e}; Jordan form of M+ two 2x2 blocks in every case: {jordan_ok}",
        f"< {tol:g} and two 2x2 Jordan blocks",
        worst_fin < tol and jordan_ok,
    )
    rep.add(
        "nve-infinity-spectrum",
        "(b) exponents at infinity",
        "Charpoly of the numerical product M-*M+ against exp(2 pi i L) from the claimed relation",
        f"largest coefficient deviation {t.hi('infinity'):.1e}",
        f"< {tol:g}",
        t.hi("infinity") < tol,
    )
    rep.add(
        "nve-product-relation",
        "Loop round infinity equals the product of the finite loops",
        "Separate continuation along a radius-2.4 loop enclosing both singularities",
        f"|Minf - M-*M+| <= {t.hi('product'):.1e}",
        f"< {tol:g}",
        t.hi("product") < tol,
    )
    rep.add(
        "control-wrong-product-order",
        "The product check can fail",
        "Same comparison with the factors in the wrong order, relative to the commutator",
        f"|Minf - M+*M-| / |commutator| >= {t.lo('wrong_order'):.3g}",
        "> 0.5",
        t.lo("wrong_order") > 0.5,
        "negative_control",
    )
    rep.add(
        "nve-noncommuting",
        "Identity component is non-Abelian for every tested mass triple",
        "Commutator of the two unipotent matrices; error estimated from a second homotopic path at higher order. "
        + " | ".join(rows),
        f"smallest commutator/error ratio {t.lo('margin'):.1e}, largest error {t.hi('err'):.1e}",
        f"ratio > {CRITERIA['margin']:g}",
        t.lo("margin") > CRITERIA["margin"],
    )

    # The five two-matrix traces must carry information, or comparing them proves nothing.
    first, second = (words(*reference_pair(name)[1:])[2:] for name in LIFT_MASSES)
    off_trivial = min(finite(abs(x - 4)) for x in first + second)
    apart = min(finite(abs(x - y)) for x, y in zip(first, second, strict=True))
    rep.add(
        "control-trace-words",
        "Each trace invariant that involves both matrices can tell systems apart",
        "The last five of the seven invariants for masses 2:3:1 and 1:1:1: distance from the trivial value 4, "
        "and from each other",
        f"smallest distance from 4: {off_trivial:.3g}; smallest difference between the two mass triples: {apart:.3g}; "
        f"trace of the group commutator minus 4 for 2:3:1: {finite((first[-1] - 4).real):.4g}",
        f"both > {CRITERIA['control_reject']:g}",
        min(off_trivial, apart) > CRITERIA["control_reject"],
        "negative_control",
    )

    # All catalogue masses, one path each, tested by the trace (basis independent).
    catalogue = catalogue_masses(repo)
    sigmas = {}
    for masses in catalogue:
        orb = Lagrange(masses)
        sigmas.setdefault(float(orb.sigma), orb.sigma)
    for sig in sigmas.values():
        _, p, m = pair_monodromy(scalar_nve(mu_of(sig)), digits=30)
        trace = tr(m.dot(p))
        t.put(cat_dev=abs(trace + predicted_minf(sig)[1]), cat_deficit=(4 - trace).real)
    worst, low = t.hi("cat_dev"), t.lo("cat_deficit")
    lightest, heaviest = (float(f(f(x) for x in catalogue)) for f in (min, max))
    rep.add(
        "nve-wp1-catalogue",
        "The obstruction covers the masses of the WP1 orbit catalogue",
        f"trace of M-*M+ for {len(sigmas)} distinct sigma values, covering {len(catalogue)} near-equal mass "
        f"triples (all masses between {lightest:.3f} and {heaviest:.3f}, so little is added beyond equal masses)",
        f"smallest 4-trace {low:.4g}; largest deviation from the exponent formula {worst:.1e}",
        "4-trace > 1 and deviation < 1e-20",
        low > 1 and worst < 1e-20 and len(catalogue) == 169,
    )

    # sigma = 0.
    _, p, m = pair_monodromy(scalar_nve(mpfr(3) / 2))
    err = largest([size(p - eye(4)), size(m - eye(4))])
    exps = [(3 + sgn * math.isqrt(13 + t * 12)) / 2 for t in (1, -1) for sgn in (1, -1)]
    rep.add(
        "control-sigma-zero",
        "sigma=0 (two-body limit) must show no obstruction",
        "Same 4x4 code with mu=3/2, which is the Kepler block",
        f"|M+-1|,|M--1| <= {err:.1e}; exponents L = {sorted(exps)}",
        f"< {CRITERIA['monodromy']:g} and all L integral",
        err < CRITERIA["monodromy"] and all(x == int(x) for x in exps),
        "negative_control",
    )
    seq = []
    for k in (1, 2, 3, 4):
        orb = Lagrange((Fraction(1), Fraction(1, 10**k), Fraction(1, 10**k)))
        _, p, m = pair_monodromy(scalar_nve(mu_of(orb.sigma)))
        seq.append(finite((4 - tr(m.dot(p))).real) / float(orb.sigma) ** 2)
    limit = math.pi**2 * (1.8**2 + 81)
    rep.add(
        "control-two-body-limit",
        "The obstruction vanishes continuously as two masses go to zero",
        "(4-trace)/sigma^2 for masses 1:e:e, e=1e-1..1e-4, against the analytic limit pi^2(1.8^2+81)",
        f"{[round(v, 3) for v in seq]} -> {limit:.3f}",
        "last value within 1% of the limit and nonzero",
        abs(seq[-1] / limit - 1) < 0.01,
        "negative_control",
    )

    # The project's own polynomial.
    trip = [
        masses
        for _, masses in mass_table()
        if all(isinstance(x, Fraction) for x in masses)
    ]
    got = object_under_test_project_sigma(repo, trip)
    want = [
        [1, -6, 7, 6, 27 * (a * b + b * c + c * a) / (a + b + c) ** 2 - 8]
        for a, b, c in trip
    ]
    rep.add(
        "project-certificate",
        "Project production certificate gives the polynomial derived here",
        f"Project code called as object under test (it returns stated coefficients, it does not derive them); "
        f"exact rational comparison for {len(trip)} triples",
        f"equal: {got == want}",
        "exact equality",
        got == want,
    )


def part_unreduced(rep, repo):
    """Direct variational equations of the unreduced problem, and integrable systems."""
    t, tol = Track(), CRITERIA["monodromy"]
    for name, masses in mass_table():
        orb = Lagrange(masses)
        embed, s = nve_embedding(orb), point("0.37", "0.21")
        e, g = embed(s), integral_gradients(orb, s)
        form = e.T.dot(symplectic(6)).dot(e)
        mu = mu_of(orb.sigma)
        t.put(
            defect=nve_defect(orb, embed, scalar_nve(mu)),
            wrong=nve_defect(orb, embed, scalar_nve(mu, damping=2)),
            in_kernel=largest(
                abs(sum(row * e[:, k])) / size(row * e[:, k])
                for row in g
                for k in range(4)
            ),
            area=abs(charpoly(form)[-1]) / size(form) ** 4,
        )
    count = len(mass_table())
    rep.add(
        "nve-solves-unreduced",
        "The hand-derived 4x4 equation is the normal equation of the unreduced problem",
        f"Explicit embedding (a,b,a',b') -> 12 inertial coordinates at three complex points, {count} mass triples: it "
        "must carry solutions to solutions of the 12x12 variational equation, lie in ker(dP,dL,dH), and carry a "
        "nondegenerate symplectic form. Numerical check at listed masses, not a proof for all masses",
        f"equation defect (row by row) {t.hi('defect'):.1e}; pairing with dP,dL,dH {t.hi('in_kernel'):.1e}; "
        f"determinant of the form / size^4 >= {t.lo('area'):.2g}",
        f"defect < {CRITERIA['identity'] * 1e5:g} (finite differences), pairing < {CRITERIA['identity']:g}, "
        f"determinant > {CRITERIA['control_reject']:g}",
        t.hi("defect") < CRITERIA["identity"] * 1e5
        and t.hi("in_kernel") < CRITERIA["identity"]
        and t.lo("area") > CRITERIA["control_reject"],
    )
    rep.add(
        "control-wrong-nve",
        "A wrong normal equation with the same trace invariants must be rejected",
        "Same embedding test with 4i replaced by 2i; the trace comparison alone does not detect this error",
        f"smallest relative defect {t.lo('wrong'):.3g}",
        f"> {CRITERIA['control_reject']:g}",
        t.lo("wrong") > CRITERIA["control_reject"],
        "negative_control",
    )

    names = [
        "generic 2:3:1",
        "equal (sigma=1/3)",
        "sigma=8/27, 1:1:1/4",
        "sigma=2/9, 1:1:(5+3*sqrt3)/2",
        "one heavy body 1e-3:1:1e-3",
    ]
    for name in names:
        orb, p4, m4 = reference_pair(name)
        t.put(
            res=curve_residual(
                lambda s: orb.state(s),
                lambda s: flow_matrix(
                    newton(variables(orb.state(s)), orb.m, 2, orb.radius(s)),
                    orb.clock(s),
                )[1],
            )
        )
        _, p, m = pair_monodromy(cartesian_system(orb, 2))
        ref = words(p4, m4)
        # Reduction using nothing but the classical integrals: ker(dP,dL,dH)/flows.
        rp, rm = reduce_by_integrals(orb, p, m)
        t.put(
            traces=dist([x - 8 for x in words(p, m)], ref),
            reduced=dist(words(rp, rm), ref),
            unipotent=dist(charpoly(rp), unipotent_poly(4)),
            unipotent_m=dist(charpoly(rm), unipotent_poly(4)),
            full_poly=dist(
                charpoly(m.dot(p)), polymul(unipotent_poly(8), charpoly(m4.dot(p4)))
            ),
        )
    res, uni = t.hi("res"), max(t.hi("unipotent"), t.hi("unipotent_m"))
    rep.add(
        "unreduced-solution",
        "The curve solves the unreduced Newtonian equations",
        "Hamilton's equations of the inertial planar problem at complex points, five mass triples",
        f"largest relative residual {res:.1e}",
        f"< {CRITERIA['identity'] * 1e5:g} (finite differences)",
        res < CRITERIA["identity"] * 1e5,
    )
    rep.add(
        "unreduced-monodromy-planar",
        "The hand-derived normal equation has the same monodromy invariants as the unreduced problem",
        "12x12 variational equation from automatic differentiation of the inertial Hamiltonian; reduced by "
        "ker(dP,dL,dH) modulo the flows of P,L,H; seven trace invariants compared with the 4x4 system, and "
        "charpoly(M-M+) in 12 dimensions with (x-1)^8 times the 4x4 one. Equal invariants alone do not identify "
        "the equation; nve-solves-unreduced does that. " + ", ".join(names),
        f"trace mismatch: reduced {t.hi('reduced'):.1e}, unreduced minus 8 {t.hi('traces'):.1e}; "
        f"reduced matrices unipotent to {uni:.1e}; 12-dimensional charpoly mismatch {t.hi('full_poly'):.1e}",
        f"traces and unipotency < {tol:g}; 12-dimensional charpoly < {CRITERIA['lift_monodromy']:g}",
        max(t.hi("reduced"), t.hi("traces"), uni) < tol
        and t.hi("full_poly") < CRITERIA["lift_monodromy"],
    )

    # A deliberately wrong curve: isosceles instead of equilateral.
    bad = Lagrange((Fraction(2), Fraction(3), Fraction(1)))
    bad.c[0] = bad.c[0] * mpfr("1.01")

    def field(s):
        x = variables(bad.state(s))
        d = 0
        h = 0
        for j in range(6):
            h = x[6 + j] * x[6 + j] / (2 * bad.m[j // 2]) + h
        for a, b in ((0, 1), (1, 2), (0, 2)):
            d = (x[2 * a] - x[2 * b]) * (x[2 * a] - x[2 * b]) + (
                x[2 * a + 1] - x[2 * b + 1]
            ) * (x[2 * a + 1] - x[2 * b + 1])
            r = gmpy2.sqrt(
                (bad.c[a] - bad.c[b]) * (bad.c[a] - bad.c[b]).conjugate()
            ) * bad.radius(s)
            h = h - bad.m[a] * bad.m[b] * d.root(r).inverse()
        return flow_matrix(h, bad.clock(s))[1]

    miss = curve_residual(lambda s: bad.state(s), field)
    rep.add(
        "control-non-equilateral",
        "A triangle 1% away from equilateral must be rejected",
        "Same residual test",
        f"relative residual {miss:.2e}",
        f"> {CRITERIA['control_reject']:g}",
        miss > CRITERIA["control_reject"],
        "negative_control",
    )

    # Integrable systems on the same or an analogous curve, same code.
    orb = Lagrange(dict(mass_table())["generic 2:3:1"])

    def uncoupled(s):
        x = variables(orb.state(s))
        h = 0
        for j in range(3):
            size_c = gmpy2.sqrt((orb.c[j] * orb.c[j].conjugate()).real)
            r = (x[2 * j] * x[2 * j] + x[2 * j + 1] * x[2 * j + 1]).root(
                size_c * orb.radius(s)
            )
            h = (x[6 + 2 * j] * x[6 + 2 * j] + x[7 + 2 * j] * x[7 + 2 * j]) / (
                2 * orb.m[j]
            ) + h
            h = h - orb.m[j] * orb.M * size_c**3 * r.inverse()
        return flow_matrix(h, orb.clock(s))

    r0 = curve_residual(lambda s: orb.state(s), lambda s: uncoupled(s)[1])
    _, p, m = pair_monodromy(lambda s: uncoupled(s)[0])
    c, near = size(commutator(p, m)), largest([size(p - eye(12)), size(m - eye(12))])
    rep.add(
        "control-uncoupled-kepler",
        "Three uncoupled Kepler problems (integrable) must show no obstruction",
        "Same orbit, same singularities, same 12x12 code; only the force law differs. Weak control: both "
        "monodromies are the identity, so the commutator vanishes trivially",
        f"orbit residual {r0:.1e}; |M+-1|,|M--1| <= {near:.1e}; commutator {c:.1e}",
        f"commutator < {CRITERIA['monodromy']:g}",
        c < CRITERIA["monodromy"] and r0 < 1e-29,
        "negative_control",
    )

    freq = gmpy2.sqrt(orb.M)

    def harmonic_state(s):
        cs, sn = (1 - s * s) / (1 + s * s), 2 * s / (1 + s * s)
        q, pm = [], []
        for cj, mj in zip(orb.c, orb.m):
            b = mpfr("0.6")
            z, zb = cj * (cs + I * b * sn), cj.conjugate() * (cs - I * b * sn)
            v, vb = cj * freq * (-sn + I * b * cs), cj.conjugate() * freq * (
                -sn - I * b * cs
            )
            q += list(orb.xy((z, zb)))
            pm += list(orb.xy((mj * v, mj * vb)))
        return q + pm

    def harmonic(s):
        h = newton(variables(harmonic_state(s)), orb.m, 2, None, "harmonic")
        return flow_matrix(h, 2 / (freq * (1 + s * s)))

    r0 = curve_residual(harmonic_state, lambda s: harmonic(s)[1])
    _, p, m = pair_monodromy(lambda s: harmonic(s)[0])
    c, nontrivial, inverse = (
        size(commutator(p, m)),
        size(p - eye(12)),
        size(m.dot(p) - eye(12)),
    )
    rep.add(
        "control-harmonic-three-body",
        "Three bodies with harmonic attraction (integrable) must show no obstruction",
        "1/r replaced by r^2, homographic elliptic solution, same 12x12 code. Limited control: infinity is an "
        "ordinary point here, so M- is the inverse of M+ and the two must commute whatever the force law",
        f"orbit residual {r0:.1e}; |M+-1|={nontrivial:.3g}; |M-M+-1|={inverse:.1e}; commutator {c:.1e}",
        f"commutator < {CRITERIA['monodromy']:g} while |M+-1| > 0.1",
        c < CRITERIA["monodromy"] and nontrivial > 0.1 and r0 < 1e-29,
        "negative_control",
    )

    # Planar motion in U=-1/r-1.5/r^2 with L=2 at zero energy: r=(1+s^2)/2, dt=r ds, angle 4*atan(s).
    half = lambda s: (1 + s * s) / 2

    def square_state(s):
        turn, back = ((1 + I * s) / (1 - I * s)) ** 2, ((1 - I * s) / (1 + I * s)) ** 2
        r, pr, pt = half(s), s / half(s), 2 / half(s)
        return [
            x
            for pair in (
                (r * turn, r * back),
                ((pr + I * pt) * turn, (pr - I * pt) * back),
            )
            for x in Lagrange.xy(pair)
        ]

    def square(s):
        x = variables(square_state(s))
        w = (x[0] * x[0] + x[1] * x[1]).root(half(s)).inverse()
        h = (x[2] * x[2] + x[3] * x[3]) / 2 - w - w * w * mpfr("1.5")
        return h, x[0] * x[3] - x[1] * x[2], flow_matrix(h, half(s))

    r0 = curve_residual(square_state, lambda s: square(s)[2][1])
    h, ang, _ = square(point("0.37", "0.21"))
    exact = largest([abs(h.v), abs(ang.v - 2), abs(poisson(h, ang))])
    _, p, m = pair_monodromy(lambda s: square(s)[2][0])
    c, inverse = size(commutator(p, m)), size(m.dot(p) - eye(4))
    big = min(size(p - eye(4)), size(m - eye(4)))
    rep.add(
        "control-planar-inverse-square",
        "An integrable system with a large monodromy must raise no false alarm",
        "Planar motion in U=-1/r-1.5/r^2, L=2, zero energy (integrable: H and L), variational equation continued "
        "by the same code. Limited control: here too M- is the inverse of M+, so it shows a nontrivial monodromy "
        "without a false alarm and no more",
        f"orbit residual {r0:.1e}; H, L-2 and {{H,L}} on the orbit <= {exact:.1e}; |M+-1|,|M--1| >= {big:.4g}; "
        f"|M-M+-1|={inverse:.1e}; commutator {c:.1e}",
        f"commutator < {CRITERIA['monodromy']:g} while |M+-1|,|M--1| > 1; orbit residual < 1e-29; integrals < "
        f"{CRITERIA['identity']:g}",
        c < CRITERIA["monodromy"]
        and big > 1
        and r0 < 1e-29
        and exact < CRITERIA["identity"],
        "negative_control",
    )

    # Known non-Abelian answer: Legendre/elliptic-integral equation moved to +-i.
    def legendre(s):
        z = (1 + s / I) / 2  # singular points 0,1 <-> s=-i,+i
        a = obj((2, 2))
        dz = 1 / (2 * I)
        a[0, 1] = dz
        a[1, 0] = dz / (4 * z * (1 - z))
        a[1, 1] = -dz * (1 - 2 * z) / (z * (1 - z))
        return a

    _, p, m = pair_monodromy(legendre)
    e = largest([abs(tr(p) - 2), abs(tr(m) - 2), abs(tr(m.dot(p)) + 2)])
    rep.add(
        "control-elliptic-known-group",
        "The code finds a known non-Abelian monodromy group",
        "Equation of the complete elliptic integrals: Gamma(2), traces 2, 2, -2",
        f"trace error {e:.1e}; commutator {size(commutator(p, m)):.3g}",
        f"< {CRITERIA['monodromy']:g} and commutator > 1",
        e < CRITERIA["monodromy"] and size(commutator(p, m)) > 1,
        "positive_control",
    )


def reduce_by_integrals(orb, p, m):
    """Induced 4x4 action on ker(dPx,dPy,dL,dH) / span of their Hamiltonian flows at s=0."""
    grads = integral_gradients(orb, mpc(0))
    flows = [symplectic(6).dot(g) for g in grads]
    # Extend the flows to a basis of the kernel by projecting unit vectors into it.
    gram = grads.dot(grads.T)
    basis = list(flows)
    for k in range(12):
        v = eye(12)[k]
        v = v - grads.T.dot(solve(gram, grads.dot(v).reshape(4, 1)).ravel())
        basis.append(v)
    # Pick four of the twelve candidates greedily (largest residual first).
    chosen = list(flows)

    def residual(v):
        a = np.array(chosen)
        ah = np.vectorize(lambda z: z.conjugate(), otypes=[object])(a)
        co = solve(ah.dot(a.T), ah.dot(v).reshape(len(chosen), 1)).ravel()
        return v - a.T.dot(co)

    for _ in range(4):
        best = max(basis[4:], key=lambda v: size(residual(v)))
        chosen.append(best)
    b = np.array(chosen).T
    bh = np.vectorize(lambda z: z.conjugate(), otypes=[object])(b).T
    out = []
    for mat in (p, m):
        coords = solve(bh.dot(b), bh.dot(mat.dot(b)))
        leak = size(mat.dot(b) - b.dot(coords)) + size(coords[4:, :4])
        if leak > 1e-30 * (1 + size(mat)):
            raise RuntimeError(f"reduction is not invariant: {leak}")
        out.append(coords[4:, 4:])
    return out


def part_lift_monodromy(rep, repo):
    """18-dimensional spatial problem and 18-dimensional KS lift, directly."""
    tol, tracks, notes = (
        CRITERIA["lift_monodromy"],
        {"spatial": Track(), "KS": Track()},
        defaultdict(list),
    )
    small = {
        name: charpoly(reference_pair(name)[2].dot(reference_pair(name)[1]))
        for name in LIFT_MASSES
    }
    can_fail = Track()
    for name in LIFT_MASSES:
        orb, p4, m4 = reference_pair(name)
        other = small[next(x for x in LIFT_MASSES if x != name)]
        spatial_field = lambda s: flow_matrix(
            newton(variables(orb.state(s, 3)), orb.m, 3, orb.radius(s)), orb.clock(s)
        )[1]
        jobs = {
            "spatial": (
                cartesian_system(orb, 3),
                lambda s: orb.state(s, 3),
                spatial_field,
            ),
            "KS": (
                lifted_system(orb),
                lambda s: lifted_state(orb, s),
                lifted_system(orb, True),
            ),
        }
        for key, (func, state, field) in jobs.items():
            _, p, m = pair_monodromy(func, digits=32)
            pm = m.dot(p)
            poly, np_, nm = charpoly(pm), nilpotent_sizes(p), nilpotent_sizes(m)
            order = next(
                (k + 1 for k in range(3) if max(np_[k], nm[k]) < tol), "above 3"
            )
            tracks[key].put(
                traces=dist([x - 14 for x in words(p, m)], words(p4, m4)),
                commutator=size(commutator(p, m)),
                orbit=curve_residual(state, field),
                cube=np_[2],
                cube_m=nm[2],
                poly_p=dist(charpoly(p), unipotent_poly(18)),
                poly_m=dist(charpoly(m), unipotent_poly(18)),
                poly_product=dist(poly, polymul(unipotent_poly(14), small[name])),
            )
            can_fail.put(
                cube=nilpotent_sizes(pm)[2],
                wrong_masses=dist(poly, polymul(unipotent_poly(14), other)),
            )
            notes[key].append(
                f"{name}: (M-1)^{order}=0, |(M+-1)^k| k=1..3 = "
                + "/".join(f"{x:.2g}" for x in np_)
                + f", 18-tr(M-M+)={finite((18 - tr(pm)).real):.4g}"
            )
    for key, claim in (
        (
            "spatial",
            "T8: the spatial variational equation contains the planar obstruction",
        ),
        (
            "KS",
            "The obstruction is present in the lifted 18-dimensional KS variational equation itself "
            "(one chart, two mass triples)",
        ),
    ):
        t = tracks[key]
        cube, poly = max(t.hi("cube"), t.hi("cube_m")), max(
            t.hi("poly_p"), t.hi("poly_m")
        )
        rep.add(
            f"lift-monodromy-{key.lower()}",
            claim,
            "18x18 variational equation along the actual Lagrange curve (masses 2:3:1 and 1:1:1). M+ and M- must be "
            "unipotent, so both lie in the identity component; they must not commute; and M-M+ must have the "
            "characteristic polynomial of the 4x4 normal equation times (x-1)^14, that is 14 further unipotent "
            "directions. Seven trace invariants are compared as well. "
            + " | ".join(notes[key]),
            f"|(M+-1)^3|,|(M--1)^3| <= {cube:.1e}; charpoly of M+ and M- against (x-1)^18 {poly:.1e}; charpoly of "
            f"M-M+ against (x-1)^14 * 4x4 {t.hi('poly_product'):.1e}; trace mismatch {t.hi('traces'):.1e}; "
            f"commutator size {t.lo('commutator'):.3g}; orbit residual {t.hi('orbit'):.1e}",
            f"cubes, characteristic polynomials and traces < {tol:g}, commutator > 1, residual < 1e-29",
            max(cube, poly, t.hi("poly_product"), t.hi("traces")) < tol
            and t.lo("commutator") > 1
            and t.hi("orbit") < 1e-29,
        )
    rep.add(
        "control-lift-tests-can-fail",
        "The 18-dimensional unipotency and polynomial tests can fail",
        "Same two tests, both systems and mass triples: cube test applied to M-M+, which is not unipotent; and "
        "polynomial test against the 4x4 system of the other mass triple",
        f"|(M-M+-1)^3| >= {can_fail.lo('cube'):.3g}; polynomial mismatch >= {can_fail.lo('wrong_masses'):.3g}",
        f"both > {CRITERIA['control_reject']:g}",
        min(can_fail.lo("cube"), can_fail.lo("wrong_masses"))
        > CRITERIA["control_reject"],
        "negative_control",
    )


def part_project_objects(rep, repo):
    """Reduced Hamiltonian, curve and normal equation as printed in the project's proof document.

    The formulas are typed in from the document; the project's derivation code is not run.
    """
    t = Track()
    rng = random.Random(20261223)
    # R1: reduced H from the unreduced problem, a step the project says it does not do.
    for _ in range(6):
        m1, m2 = mpfr(rng.randint(1, 40)) / 7, mpfr(rng.randint(1, 40)) / 9
        z1, z2 = mpc(rng.uniform(1, 2), rng.uniform(-1, 1)), mpc(
            rng.uniform(-2, -1), rng.uniform(0.5, 1)
        )
        g1, g2 = (mpc(rng.uniform(-1, 1), rng.uniform(-1, 1)) for _ in range(2))
        ang = (z1.conjugate() * g1 + z2.conjugate() * g2).imag
        g1 += (
            I * z1 * (1 - ang) / (z1 * z1.conjugate())
        )  # now total angular momentum = 1
        g3, m3 = -g1 - g2, mpfr(1)
        com = (m1 * z1 + m2 * z2) / (m1 + m2 + m3)
        pos = [z1 - com, z2 - com, -com]
        full = [
            f(z) for z in pos for f in (lambda t: mpc(t.real), lambda t: mpc(t.imag))
        ]
        full += [
            f(z)
            for z in (g1, g2, g3)
            for f in (lambda t: mpc(t.real), lambda t: mpc(t.imag))
        ]
        x = variables(full)
        h = 0
        for j, mj in enumerate((m1, m2, m3)):
            h = (x[6 + 2 * j] * x[6 + 2 * j] + x[7 + 2 * j] * x[7 + 2 * j]) / (
                2 * mj
            ) + h
        mm, r = (m1, m2, m3), {}
        for a, b in ((0, 1), (1, 2), (0, 2)):
            d2 = (x[2 * a] - x[2 * b]) * (x[2 * a] - x[2 * b]) + (
                x[2 * a + 1] - x[2 * b + 1]
            ) * (x[2 * a + 1] - x[2 * b + 1])
            r[a, b] = d2.root(mpc(abs(pos[a] - pos[b])))
            h = h - mm[a] * mm[b] * r[a, b].inverse()
        flow = flow_matrix(h, ONE)[1]
        # Whittaker variables as jets of the inertial state.
        rx, ry, sx, sy = x[0] - x[4], x[1] - x[5], x[2] - x[4], x[3] - x[5]
        q1 = r[0, 2]
        ex, ey = rx / q1, ry / q1
        red = [
            q1,
            sx * ex + sy * ey,
            sy * ex - sx * ey,
            x[6] * ex + x[7] * ey,
            x[8] * ex + x[9] * ey,
            x[9] * ex - x[8] * ey,
        ]
        pushed = [sum(f.g * flow) for f in red]
        hr = declared_reduced_H(
            variables([f.v for f in red]), m1, m2, r[1, 2].v, r[0, 1].v
        )
        t.put(reduced=dist(pushed, flow_matrix(hr, ONE)[1]), energy=abs(hr.v - h.v))
    worst = max(t.hi("reduced"), t.hi("energy"))
    rep.add(
        "project-reduced-hamiltonian",
        "R1: the reduced Hamiltonian as printed in the proof document is the "
        "unreduced problem at P=0, L=1",
        "Energy and push-forward of the inertial Hamiltonian vector field at six random states and masses "
        "(closes the reduction step the project lists as not rederived)",
        f"largest difference {worst:.1e}",
        f"< {CRITERIA['identity']:g}",
        worst < CRITERIA["identity"],
    )

    names = ["generic 2:3:1", "equal (sigma=1/3)", "sigma=8/27, 1:1:1/4"]
    for name in names:
        orb, p4, m4 = reference_pair(name)
        m1, m2 = orb.m[0] / orb.m[2], orb.m[1] / orb.m[2]
        unit = Lagrange((m1, m2, mpfr(1)))
        state, _, t0, rho, S2 = declared_curve(m1, m2)
        for s in (point("0.3"), point("-1.7")):
            x = unit.state(s)
            z = [mpc(x[2 * j].real, x[2 * j + 1].real) for j in range(3)]
            g = [mpc(x[6 + 2 * j].real, x[7 + 2 * j].real) for j in range(3)]
            e = (z[0] - z[2]) / abs(z[0] - z[2])
            a, b, c = (z[1] - z[2]) / e, g[0] / e, g[1] / e
            mine = [abs(z[0] - z[2]), a.real, a.imag, b.real, c.real, c.imag]
            t.put(curve=dist(mine, state(t0 + rho * s)))
        f = whittaker_nve(m1, m2)
        ode, p, m = pair_monodromy(f, zero_pole=4, base=ONE, variant=2, digits=36)
        t.put(
            mono=dist(words(p, m), words(p4, m4)),
            resid=residue_error(f, orb.sigma, t0, rho, S2),
            t0dev=size(ode.along(circle(mpc(0), point("0.45"), 14), 36) - eye(4)),
        )
    curve, mono, resid, t0dev = (t.hi(k) for k in ("curve", "mono", "resid", "t0dev"))
    rep.add(
        "project-phase-curve",
        "R2: the phase curve as printed in the proof document is the unreduced "
        "parabolic Lagrange orbit",
        "Unreduced orbit mapped to Whittaker variables, w = t0 + s*Im(t1)",
        f"largest difference {curve:.1e}",
        f"< {CRITERIA['identity']:g}",
        curve < CRITERIA["identity"],
    )
    rep.add(
        "project-nve-monodromy",
        "R3: the 4x4 normal equation as printed in the proof document has the same "
        "monodromy invariants as the one derived here",
        "Whittaker energy-shell formula evaluated by automatic differentiation; seven trace invariants; "
        + ", ".join(names),
        f"mismatch {mono:.1e}; loop round t0 differs from identity by {t0dev:.1e} "
        "(t0 is only an artefact of using q1 as clock)",
        "both < 1e-25",
        mono < 1e-25 and t0dev < 1e-25,
    )
    rep.add(
        "project-residues",
        "R5-R6: residue spectra at t0, t1, t2 and infinity as printed in the proof document",
        "Residues of the gauged system by contour integration, charpolys against the stated ones",
        f"largest coefficient error {resid:.1e}",
        "< 1e-25",
        resid < 1e-25,
    )

    ratio_ok = True
    for name in names:
        orb, p4, m4 = reference_pair(name)
        m1, m2 = orb.m[0] / orb.m[2], orb.m[1] / orb.m[2]
        good, raw, ours = (
            boucher_weil_annex1(m1, m2, True),
            boucher_weil_annex1(m1, m2, False),
            whittaker_nve(m1, m2),
        )
        for s in (point("0.7"), point("-1.3", "0.4"), point("2.1", "-0.6")):
            t.put(entry=size(good(s) - ours(s)) / size(ours(s)))
            diff = raw(s) - ours(s)
            wrong = [
                idx
                for idx in np.ndindex(4, 4)
                if abs(diff[idx]) > 1e-35 * size(ours(s))
            ]
            ratio_ok &= (
                wrong == [(3, 1)]
                and abs(ours(s)[3, 1] / raw(s)[3, 1] - (m1 + 1)) < 1e-35
            )
        _, p, m = pair_monodromy(good, zero_pole=2, base=ONE, variant=2, digits=36)
        t.put(bw=dist(words(p, m), words(p4, m4)))
        _, p, m = pair_monodromy(raw, zero_pole=2, base=ONE, variant=2, digits=36)
        t.put(printed=dist(words(p, m), words(p4, m4)))
    entry, bw, printed = t.hi("entry"), t.hi("bw"), t.lo("printed")
    rep.add(
        "literature-boucher-weil",
        "The published 4x4 normal system is the one computed here",
        "Annex 1 of the author-hosted Boucher-Weil manuscript (SHA-256 cf2e115a...b236) with the missing factor "
        "(m1+1) restored in s8, compared entry by entry with the equation in the project's proof document and by "
        "trace invariants with the derivation used here",
        f"entries {entry:.1e}, trace invariants {bw:.1e}",
        "both < 1e-25",
        bw < 1e-25 and entry < 1e-25,
    )
    rep.add(
        "literature-boucher-weil-as-printed",
        "The comparison detects a single wrong matrix entry",
        "Annex 1 exactly as printed in that manuscript (apparent misprint in s8; no other version was checked)",
        f"trace mismatch >= {printed:.2g}; only entry (4,2) differs, by exactly the factor m1+1: {ratio_ok}",
        f"mismatch > {CRITERIA['control_reject']:g}, single entry, exact factor",
        printed > CRITERIA["control_reject"] and ratio_ok,
        "negative_control",
    )


def residue_error(func, sigma, t0, rho, S2):
    """Charpoly errors of the residues of C^-1 A C - C^-1 C', C=diag(LZ,LZ,1,1)."""

    def gauged(s):
        a = func(s).copy()  # d/ds system; L ~ s, Z ~ (1+s^2) up to constants
        w_l = 2 * S2 * rho * s
        w_z = S2**2 * rho**2 * (1 + s * s)
        g = [w_l * w_z, w_l * w_z, ONE, ONE]
        for r in range(4):
            for c in range(4):
                a[r, c] = a[r, c] * g[c] / g[r]
        for r in range(2):
            a[r, r] -= 1 / s + 2 * s / (1 + s * s)
        return a

    def residue(center, radius, nodes=360):
        out = obj((4, 4))
        for k in range(nodes):
            e = radius * gmpy2.exp(2 * PI * I * k / nodes)
            out = out + gauged(center + e) * e
        return out / nodes

    want0 = [1, 2, 1, 0, 0]
    want1 = [1, 2, -1, -2, 0]
    want_inf = [1, -6, 7, 6, 27 * sigma - 8]
    err = dist(charpoly(residue(mpc(0), mpfr("0.6"))), want0)
    for c in (I, -I):
        err = max(err, dist(charpoly(residue(c, mpfr("0.6"))), want1))
    return max(err, dist(charpoly(-residue(mpc(0), mpfr("1.6"))), want_inf))


def poisson(f, g):
    n = len(f.g) // 2
    return sum(f.g[:n] * g.g[n:] - f.g[n:] * g.g[:n])


def rank(rows, tol=1e-25):
    a = np.array(rows, dtype=object).copy()
    r = 0
    for c in range(a.shape[1]):
        if r == len(a):
            break
        p = max(range(r, len(a)), key=lambda k: abs(a[k, c]))
        if abs(a[p, c]) < tol:
            continue
        a[[r, p]] = a[[p, r]]
        for k in range(r + 1, len(a)):
            a[k] = a[k] - a[r] * (a[k, c] / a[r, c])
        r += 1
    return r


def spin(q, P):
    """SU(2) rotation generators on T*R^4; equal to X x W on Xi=0."""
    a, b, c, d = q
    e, f, g, h = P
    # dz = -(i/2) sigma_k z for z = (a+ib, c+id)
    l1 = (d * e - c * f + b * g - a * h) / 2
    l2 = (-c * e - d * f + a * g + b * h) / 2
    l3 = (b * e - a * f - d * g + c * h) / 2
    return l1, l2, l3


def part_lift_logic(rep, repo):
    """KS reduction identities, model identity, rank lemma, and a system that IS integrable."""
    q = sp.symbols("q1:5")
    P = sp.symbols("P1:5")
    r = sum(a * a for a in q)
    X = ks_map(q)
    jac = ks_jac(q)
    W = [sum(jac[i][k] * P[k] for k in range(4)) / (4 * r) for i in range(3)]
    Y = lambda v: (-v[1], v[0], -v[3], v[2])
    xi = sum(a * b for a, b in zip(Y(q), P))
    pb = lambda f, g: sp.cancel(
        sp.together(
            sum(
                sp.diff(f, a) * sp.diff(g, b) - sp.diff(f, b) * sp.diff(g, a)
                for a, b in zip(q, P)
            )
        )
    )
    ok = sp.expand(sum(x * x for x in X) - r**2) == 0
    ok &= all(pb(X[i], W[j]) == int(i == j) for i in range(3) for j in range(3))
    ok &= all(
        sp.cancel(pb(W[i], W[j]) - sgn * xi * X[k] / (2 * r**3)) == 0
        for i, j, k, sgn in ((0, 1, 2, 1), (0, 2, 1, -1), (1, 2, 0, 1))
    )
    ok &= all(pb(f, xi) == 0 for f in X + W)
    # Complexified fibres: with u=(q1+iq2, q3+iq4) and v=(q1-iq2, q3-iq4),
    # x and r determine every product u_i*v_j, so the fibre is one orbit (c*u, v/c) of C*, connected.
    u, v = (q[0] + sp.I * q[1], q[2] + sp.I * q[3]), (
        q[0] - sp.I * q[1],
        q[2] - sp.I * q[3],
    )
    fibre = [
        v[0] * u[1] - (X[0] + sp.I * X[1]) / 2,
        u[0] * v[1] - (X[0] - sp.I * X[1]) / 2,
        u[0] * v[0] - (r + X[2]) / 2,
        u[1] * v[1] - (r - X[2]) / 2,
    ]
    fib = all(sp.expand(f) == 0 for f in fibre)
    rep.add(
        "lift-ks-reduction",
        "T1: KS projection is canonical on Xi=0 with connected fibres, also over C",
        "Symbolic identities in all eight variables (the project evaluates them at fixed sample points)",
        f"Poisson and gauge identities {bool(ok)}; fibre products fixed by (x,r) {fib}",
        "all exact",
        bool(ok) and fib,
    )

    rng = random.Random(41)

    def on_level(masses, p_t=None, coupled=True):
        """Random real point with Xi1=Xi2=0; p_t=None puts it on K=0."""
        qs, ps = [], []
        for _ in range(2):
            a = [mpfr(rng.uniform(-1, 1)) for _ in range(4)]
            b = [mpfr(rng.uniform(-1, 1)) for _ in range(4)]
            y = Y(a)
            c = sum(s * t for s, t in zip(y, b)) / sum(s * s for s in y)
            qs += a
            ps += [t - c * s for s, t in zip(y, b)]
        x1, x2 = ks_map(qs[:4]), ks_map(qs[4:])
        r3 = gmpy2.sqrt(sum((a - b) ** 2 for a, b in zip(x1, x2)))
        base = qs + [mpfr("0.3")] + ps
        if p_t is None:
            k0 = lifted_K(variables(base + [mpfr(0)]), masses, mpc(r3), coupled).v
            k1 = lifted_K(variables(base + [mpfr(1)]), masses, mpc(r3), coupled).v
            p_t = (-k0 / (k1 - k0)).real
        return base + [mpfr(p_t)], mpc(r3)

    masses = [mpfr(2), mpfr(3), mpfr(5)]
    pts = [on_level(masses, rng.uniform(-1, 1)) for _ in range(5)]
    mine = [float(lifted_K(variables(x), masses, r3).v.real) for x, r3 in pts]
    theirs = object_under_test_project_K(repo, [x for x, _ in pts], [2, 3, 5])
    e = largest(abs(a - b) / (1 + abs(a)) for a, b in zip(mine, theirs, strict=True))
    rep.add(
        "lift-model-identity",
        "T2: KS Hamiltonian used here is the project's qualified WP2-MULTI model",
        "Five random zero-Xi states, project code called as object under test",
        f"relative difference {e:.1e}",
        f"< {CRITERIA['float_model']:g}",
        e < CRITERIA["float_model"],
    )

    # T6: pointwise rank(up) = rank(down) + 3 in adapted coordinates.
    bad, seen = 0, set()
    for trial in range(200):
        gens = [[rng.randint(-3, 3) for _ in range(12)] for _ in range(trial % 7)]
        rows = []
        for _ in range(6):
            mix = [rng.randint(-3, 3) for _ in gens]
            rows.append([sum(c * g[k] for c, g in zip(mix, gens)) for k in range(12)])
        dh, a = rows[0], rows[1:]
        up = [
            [3 * x for x in dh] + [3, rng.randint(-3, 3), rng.randint(-3, 3)],
            [0] * 12 + [1, 0, 0],
            [0] * 12 + [0, 1, 0],
            [0] * 12 + [0, 0, 1],
        ]
        down = [dh]
        for row in a:
            b = rng.randint(-3, 3)
            up.append(row + [b, rng.randint(-3, 3), rng.randint(-3, 3)])
            down.append([x - b * y for x, y in zip(row, dh)])
        low = sp.Matrix(down).rank()
        seen.add(low)
        bad += sp.Matrix(up).rank() != low + 3
    # The project's counterexample: F5 = I1*p6 adds nothing at I1=0.
    e12 = lambda k: [int(j == k) for j in range(12)]
    fam = lambda i1: sp.Matrix(
        [
            e12(6) + [1, 0, 0],
            [0] * 12 + [1, 0, 0],
            [0] * 12 + [0, 1, 0],
            [0] * 12 + [0, 0, 1],
        ]
        + [e12(k) + [0, 0, 0] for k in (7, 8, 9, 10)]
        + [[i1 * t for t in e12(11)] + [0, 2, 0]]
    ).rank()
    rep.add(
        "lift-rank-lemma",
        "T6: rank nine on the shell is equivalent to rank six downstairs",
        "200 random exact integer families of every rank, plus the ambient-only counterexample I1*p6",
        f"violations {bad}, ranks seen {sorted(seen)}; counterexample rank off/on shell {fam(1)}/{fam(0)}",
        "0 violations over ranks 0-6; 9/8",
        bad == 0 and (fam(1), fam(0)) == (9, 8) and seen == set(range(7)),
    )

    # For an integrable system the natural lifted family commutes on the shell K=0 but not off it.
    # It is therefore NOT admissible under the literal WP4-LIFT-NI-v3 definition.
    def family(x, r3):
        v = variables(x)
        k = lifted_K(v, masses, r3, coupled=False)
        q1, q2, P1, P2 = v[0:4], v[4:8], v[9:13], v[13:17]
        xi1 = q1[0] * P1[1] - q1[1] * P1[0] + q1[2] * P1[3] - q1[3] * P1[2]
        xi2 = q2[0] * P2[1] - q2[1] * P2[0] + q2[2] * P2[3] - q2[3] * P2[2]
        la, lb = spin(q1, P1), spin(q2, P2)
        mu1 = masses[0] * masses[2] / (masses[0] + masses[2])
        r1 = total(a * a for a in q1)
        h1 = (total(a * a for a in P1) / (8 * mu1) - masses[0] * masses[2]) / r1
        fam5 = [h1, total(a * a for a in la), la[2], total(a * a for a in lb), lb[2]]
        return [k, v[17], xi1, xi2] + fam5

    on = [family(*on_level(masses, None, False)) for _ in range(3)]
    off = [family(*on_level(masses, 0.7, False)) for _ in range(3)]
    worst_on = largest((abs(poisson(f, g))) for fs in on for f in fs for g in fs)
    with_k = largest((abs(poisson(fs[0], g))) for fs in off for g in fs)
    without_k = largest(
        (abs(poisson(f, g))) for fs in off for f in fs[1:] for g in fs[1:]
    )
    ranks = {rank([f.g for f in fs]) for fs in on}
    rep.add(
        "lift-on-shell-commuting-family",
        "For an integrable system the natural lifted family commutes, with rank nine, on the shell K=0 only. It does "
        "NOT meet the literal admissible-family definition of WP4-LIFT-NI-v3, which asks for commutation on an open "
        "neighbourhood; whether any system meets that definition is not shown here",
        "Two uncoupled spatial Kepler problems, lifted with the same clock r12*r23*r31; family H1, |L1|^2, L1z, "
        "|L2|^2, L2z together with K, p_t, Xi1, Xi2. Not a positive control of the lift claim as worded; see "
        "lift-family-only-commutes-on-shell for the failure off the shell",
        f"at three points of the shell K=0: brackets <= {worst_on:.1e}, rank {sorted(ranks)}",
        f"brackets < {CRITERIA['identity']:g} and rank 9",
        worst_on < CRITERIA["identity"] and ranks == {9},
    )
    rep.add(
        "lift-family-only-commutes-on-shell",
        "T4: conservation transfers on K=0 only, as the proof says",
        "Same family at points with K != 0: brackets with K, and brackets among the other eight",
        f"max bracket with K {with_k:.3g}; among the others {without_k:.1e}",
        "bracket with K > 1e-3 (not conserved off shell); others < 1e-35",
        with_k > CRITERIA["control_reject"] and without_k < CRITERIA["identity"],
        "negative_control",
    )


def catalogue_masses(repo):
    path = (
        repo
        / "validation-external/wp1-catalogue-n3bp-validation/data/native_catalogue.json"
    )
    rows = json.loads(path.read_text(encoding="utf-8"))["candidates"]
    return [
        tuple(Fraction(float.fromhex(r["parameters"][k])) for k in ("m1", "m2", "m3"))
        for r in rows
    ]


def part_harness(rep, repo):
    """The harness itself must not let a NaN through."""
    caught, probe = [], Report()
    bad = float("nan")
    for label, attempt in (
        ("size", lambda: size(np.array([ONE, bad], dtype=object))),
        ("largest", lambda: largest([0.0, bad])),
        ("empty", lambda: Track().hi("nothing measured")),
        ("arithmetic", lambda: ONE * bad),
    ):
        try:
            attempt()
        except (ArithmeticError, ValueError):
            caught.append(label)
    probe.add("probe", "", "", f"value {bad}", "", True)
    ok = (
        caught == ["size", "largest", "empty", "arithmetic"]
        and not probe.checks[0]["passed"]
    )
    rep.add(
        "harness-rejects-nan",
        "A NaN or an empty measurement cannot pass a check",
        "Not-a-number fed to the norm, the maximum, the arithmetic and the report; maximum of an empty list",
        f"rejected by: {', '.join(caught)}; report line refused: {not probe.checks[0]['passed']}",
        "all five rejected",
        ok,
        "negative_control",
    )


# Every check a part must deliver.  Any that is missing at the end is recorded as failed.
PARTS = {
    "unreduced": (
        part_unreduced,
        (
            "nve-solves-unreduced",
            "control-wrong-nve",
            "unreduced-solution",
            "unreduced-monodromy-planar",
            "control-non-equilateral",
            "control-uncoupled-kepler",
            "control-harmonic-three-body",
            "control-planar-inverse-square",
            "control-elliptic-known-group",
        ),
    ),
    "lift_monodromy": (
        part_lift_monodromy,
        ("lift-monodromy-spatial", "lift-monodromy-ks", "control-lift-tests-can-fail"),
    ),
    "normal_equation": (
        part_scalar,
        (
            "nve-finite-unipotent",
            "nve-infinity-spectrum",
            "nve-product-relation",
            "control-wrong-product-order",
            "nve-noncommuting",
            "control-trace-words",
            "nve-wp1-catalogue",
            "control-sigma-zero",
            "control-two-body-limit",
            "project-certificate",
        ),
    ),
    "project_objects": (
        part_project_objects,
        (
            "project-reduced-hamiltonian",
            "project-phase-curve",
            "project-nve-monodromy",
            "project-residues",
            "literature-boucher-weil",
            "literature-boucher-weil-as-printed",
        ),
    ),
    "lift_logic": (
        part_lift_logic,
        (
            "lift-ks-reduction",
            "lift-model-identity",
            "lift-rank-lemma",
            "lift-on-shell-commuting-family",
            "lift-family-only-commutes-on-shell",
        ),
    ),
    "exact": (
        part_exact,
        (
            "exact-coupling",
            "exact-finite-exponents",
            "control-exponent-test-can-fail",
            "exact-infinity-exponents",
            "control-wrong-exponent-law",
            "exact-sigma-and-odd-squares",
        ),
    ),
    "harness": (part_harness, ("harness-rejects-nan",)),
}


def worker(name, repo, pipe):
    """Run one part, sending each check as soon as it exists."""
    started, error = time.monotonic(), None
    try:
        PARTS[name][0](Report(lambda check: pipe.send(("check", check))), Path(repo))
    except BaseException as exc:  # recorded as failed checks by the parent
        text = f"{type(exc).__name__}: {exc}"
        for path, label in ((str(repo), "<repo>"), (str(Path.home()), "<home>")):
            text = text.replace(path, label)
        error = text[:400]
    pipe.send(("done", (error, round(time.monotonic() - started, 1))))
    pipe.close()


def close_part(name, checks, error):
    """Turn whatever a part left undone into failed checks."""
    have = [c["id"] for c in checks]
    missing = [cid for cid in PARTS[name][1] if cid not in have]
    wrong = sorted(set(have) - set(PARTS[name][1])) + sorted(
        {c for c in have if have.count(c) > 1}
    )
    why = error or "the part ended without reporting this check"
    rep = Report()
    for cid in missing:
        rep.add(
            cid,
            "not evaluated",
            f"part {name}",
            f"not evaluated: {why}",
            "must be evaluated",
            False,
        )
    if wrong or (error and not missing):
        rep.add(
            f"part-{name}",
            "The part runs to its end",
            f"part {name}",
            f"error: {error}; unexpected or repeated checks: {wrong}",
            "no error",
            False,
            "harness",
        )
    return checks + rep.checks


def run_parts(repo, workers, time_limit):
    """Run all parts in separate processes; returns checks and seconds per part."""
    spawn, deadline = (
        multiprocessing.get_context("spawn"),
        time.monotonic() + time_limit,
    )
    waiting, active, results, seconds = (
        list(PARTS),
        {},
        {name: [] for name in PARTS},
        {},
    )

    def finish(name, error):
        process, pipe, begun = active.pop(name)
        if process.is_alive() and error:
            process.kill()
        process.join(10)
        pipe.close()
        seconds.setdefault(name, round(time.monotonic() - begun, 1))
        results[name] = close_part(name, results[name], error)
        for c in results[name]:
            print(
                f"[{'PASS' if c['passed'] else 'FAIL'}] {c['id']}: {c['observed']}",
                flush=True,
            )

    while waiting or active:
        while waiting and len(active) < workers and time.monotonic() < deadline:
            name = waiting.pop(0)
            mine, theirs = spawn.Pipe(duplex=False)
            process = spawn.Process(
                target=worker, args=(name, str(repo), theirs), daemon=True
            )
            process.start()
            theirs.close()
            active[name] = (process, mine, time.monotonic())
        left = deadline - time.monotonic()
        if left <= 0:
            for name in list(active):
                finish(name, f"stopped at the time limit of {time_limit:g} s")
            for name in waiting:
                results[name] = close_part(
                    name, [], f"not started before the time limit of {time_limit:g} s"
                )
            break
        ready = wait([pipe for _, pipe, _ in active.values()], timeout=left)
        for name in [n for n, (_, pipe, _) in active.items() if pipe in ready]:
            try:
                kind, body = active[name][1].recv()
            except EOFError:
                active[name][0].join(10)
                finish(
                    name,
                    f"worker process died with exit code {active[name][0].exitcode}",
                )
                continue
            if kind == "check":
                results[name].append(body)
            else:
                seconds[name] = body[1]
                finish(name, body[0])
    return [c for name in PARTS for c in results[name]], seconds


def main():
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        "--repo", type=Path, default=Path(__file__).resolve().parents[3]
    )
    parser.add_argument("--output", type=Path)
    parser.add_argument(
        "--workers",
        type=int,
        default=2,
        choices=(1, 2, 3, 4),
        help="worker processes (default 2)",
    )
    parser.add_argument(
        "--time-limit",
        type=float,
        default=600,
        help="seconds for the whole run (default 600)",
    )
    args = parser.parse_args()
    started = time.monotonic()
    checks, seconds = run_parts(args.repo.resolve(), args.workers, args.time_limit)
    payload = {
        "work_package": "WP4",
        "claims": ["WP4-MR-REPL-v1", "WP4-LIFT-NI-v3"],
        "criteria": CRITERIA,
        "criteria_changes": CRITERIA_CHANGES,
        "checks": checks,
        "checks_passed": sum(c["passed"] for c in checks),
        "checks_total": len(checks),
        "checks_added_post_hoc": sum(c["post_hoc_change"] == "added" for c in checks),
        "checks_altered_post_hoc": sum(
            c["post_hoc_change"] == "altered" for c in checks
        ),
        "all_passed": all(c["passed"] for c in checks),
        "seconds": round(time.monotonic() - started, 1),
        "seconds_by_part": seconds,
        "worker_processes": args.workers,
        "not_tested": [
            "The Morales-Ramis theorem itself (Theorem 7 of the 2001 paper) is taken from the literature.",
            "Monodromy is computed for listed masses only. For every positive mass triple the mass law and the "
            "exponent and odd-square arguments are exact, but the reduction to the 4x4 equation is a written "
            "derivation, checked numerically at ten mass triples.",
            "The 18-dimensional spatial and KS computations cover masses 2:3:1 and 1:1:1 in one KS chart; chart "
            "gluing is not examined.",
            "The literal admissible-family definition of WP4-LIFT-NI-v3 requires commutation on an open neighbourhood. "
            "No example of such a family is given here, not even for an integrable system.",
            "Numerical errors are estimates from second paths and independent comparisons, not interval bounds.",
            "The project's own derivation code is not run; its printed formulas are tested. Project code is called "
            "only for project-certificate and lift-model-identity.",
        ],
    }
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(
            json.dumps(payload, indent=2, allow_nan=False) + "\n", encoding="utf-8"
        )
    print(
        f"{payload['checks_passed']}/{payload['checks_total']} checks passed in {payload['seconds']} s {seconds}"
    )
    return 0 if payload["all_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
