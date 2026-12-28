"""Experiment 111: the family "elliptic Lagrange" (equilateral homographic solutions), in closed form.

DEVELOPMENT PHASE (round 3 rehearsal). Nothing here is frozen until a protocol says so.

The family
----------
Three masses m1 >= m2 >= m3 sit at the corners of an equilateral triangle that rotates and
pulses: every body moves on a Kepler ellipse of eccentricity e about the common centre of mass,
all with one period. The motion repeats exactly in the inertial frame (relative rotation 0).
Units: G = 1, total mass M = m1 + m2 + m3 = 1, semi-major axis of the triangle's side a = 1, so
the period is T = 2 pi for every member.

Parameters of one member: (beta, q, e)
    beta = 27 (m1 m2 + m2 m3 + m3 m1) / M^2      the mass parameter that, with e, decides linear
                                                 stability (Gascheau 1843, Routh 1875 for e = 0)
    q    = m3 / m2, 0 < q <= 1                   the ratio of the two small masses
    e                                            eccentricity, 0 < e < 1
`masses_from(beta, q)` returns the triple with m1 the dominant mass (the smaller root s = m2 + m3).

Record format: the campaign format of data/*/loader.py (keys id, source, dim, masses, q0, v0,
period, relative_rotation, ic_strings, given), which experiments/080_lockbox/run_regular_test.py
(slim_rec, label_work, prep_work) and rfi.neighbourhood.prepare_orbit accept. The record starts
at pericentre: body 1 on the negative x side of the centre of mass, bodies 1, 2, 3
counter-clockwise, rotation counter-clockwise.

The two lists (seed 20261230, rule in `_draw`)
----------------------------------------------
pilot_list()   8 members, used by this experiment (now SEEN: excluded from any test).
test_list()    480 candidates in draw order. Nothing is computed on them here beyond their
               parameters, masses and starting states.
Both come from one stream of numpy.random.default_rng(20261230): draw i gives
(beta_i, log10 q_i, e_i) uniform in the box REGION. Draws 0 .. 479 are the test candidates;
draws 480 .. 20479 form the pilot pool, from which the 8 pilot members are picked by the rule in
`pilot_list` (the pool draw nearest to each of 8 fixed targets). The two index ranges do not
overlap, so the lists are disjoint by construction; `check_disjoint` also checks distances.

This module needs numpy only. It never computes a stability quantity of a list member.
"""
from __future__ import annotations

import math

import numpy as np

SOURCE = "lagrange111"
SEED = 20261230

#: the parameter box of the family (see README.md section 5 for why these limits)
REGION = {
    "beta": (0.08, 1.25),       # uniform
    "log10_q": (-1.5, 0.0),     # uniform in log10(m3 / m2): q from 0.0316 to 1
    "e": (0.10, 0.60),          # uniform
}
N_TEST = 480
N_POOL = 20000

#: pilot targets (beta, q, e): eight points chosen by hand from the stability chart of the family
#: (data/benchmarks/PROVENANCE.md, table D2, and the grid of step 2) BEFORE any neighbour run: six
#: in the main linearly stable window (small, middle and large e; two kinds of mass ratio; one
#: near the period-doubling border), one in the thin second window below the border where the two
#: pairs of multipliers meet, and one linearly unstable beyond that border (a negative control).
PILOT_TARGETS = (
    (0.15, 0.10, 0.12),
    (0.30, 0.50, 0.12),
    (0.50, 0.10, 0.12),
    (0.20, 0.50, 0.30),
    (0.30, 0.05, 0.25),
    (0.12, 0.30, 0.45),
    (0.97, 0.30, 0.12),
    (1.15, 0.30, 0.12),
)


# ------------------------------------------------------------------------------------------------
# masses
# ------------------------------------------------------------------------------------------------
def beta_of(masses) -> float:
    m1, m2, m3 = (float(x) for x in masses)
    return 27.0 * (m1 * m2 + m2 * m3 + m3 * m1) / (m1 + m2 + m3) ** 2


def masses_from(beta: float, q: float):
    """(m1, m2, m3) with sum 1, m3 = q m2, the given beta and m1 the dominant mass.
    With s = m2 + m3: beta / 27 = s - c s^2, c = 1 - q / (1 + q)^2; s is the smaller root."""
    if not (0.0 < beta < 27.0 / 4.0 and 0.0 < q <= 1.0):
        raise ValueError("need 0 < beta < 6.75 and 0 < q <= 1")
    c = 1.0 - q / (1.0 + q) ** 2
    s = 2.0 * (beta / 27.0) / (1.0 + math.sqrt(1.0 - 4.0 * c * beta / 27.0))
    m2 = s / (1.0 + q)
    m3 = q * m2
    return (1.0 - m2 - m3, m2, m3)


# ------------------------------------------------------------------------------------------------
# closed-form states
# ------------------------------------------------------------------------------------------------
def _triangle(masses):
    """Unit-side equilateral triangle, bodies 1, 2, 3 counter-clockwise, centre of mass at 0."""
    m = np.asarray(masses, dtype=float)
    q = np.array([[0.0, 0.0], [1.0, 0.0], [0.5, 0.5 * math.sqrt(3.0)]])
    return q - (m[:, None] * q).sum(axis=0) / m.sum()


def kepler_E(mean_anomaly: float, e: float) -> float:
    """Eccentric anomaly from Kepler's equation E - e sin E = mean anomaly (Newton iteration)."""
    mm = math.remainder(mean_anomaly, 2.0 * math.pi)
    E = mm + e * math.sin(mm) if e < 0.8 else math.pi
    for _ in range(60):
        d = (E - e * math.sin(E) - mm) / (1.0 - e * math.cos(E))
        E -= d
        if abs(d) < 1e-16:
            break
    return E


def state_at(masses, e: float, t: float, a: float = 1.0):
    """Closed-form inertial state (q (3, 2), v (3, 2)) at time t after pericentre.
    Every position is q_i(t) = r(t) R(f(t)) c_i with c_i the unit-side triangle about the centre of
    mass, r = a (1 - e cos E) the side and f the true anomaly of a Kepler ellipse with
    gravitational parameter M."""
    m = np.asarray(masses, dtype=float)
    M = float(m.sum())
    n = math.sqrt(M / a ** 3)
    E = kepler_E(n * t, e)
    cE, sE = math.cos(E), math.sin(E)
    b = math.sqrt(1.0 - e * e)
    # side vector in the orbital plane: (x, y) = a (cos E - e, b sin E); r = a (1 - e cos E)
    x, y = a * (cE - e), a * b * sE
    Edot = n / (1.0 - e * cE)
    xd, yd = -a * sE * Edot, a * b * cE * Edot
    c = _triangle(m)
    # q_i = x c_i + y J c_i with J the rotation by +90 degrees (so that q_i = r R(f) c_i)
    Jc = np.column_stack([-c[:, 1], c[:, 0]])
    return x * c + y * Jc, xd * c + yd * Jc


def period_of(masses, a: float = 1.0) -> float:
    return 2.0 * math.pi * math.sqrt(a ** 3 / float(np.sum(masses)))


def energy_closed_form(masses, a: float = 1.0) -> float:
    """H = -(m1 m2 + m2 m3 + m3 m1) / (2 a): each pair is a Kepler motion with parameter M."""
    m1, m2, m3 = masses
    return -(m1 * m2 + m2 * m3 + m3 * m1) / (2.0 * a)


def angular_momentum_closed_form(masses, e: float, a: float = 1.0) -> float:
    """L = (m1 m2 + m2 m3 + m3 m1) / M x sqrt(M a (1 - e^2))."""
    m1, m2, m3 = masses
    M = m1 + m2 + m3
    return (m1 * m2 + m2 * m3 + m3 * m1) / M * math.sqrt(M * a * (1.0 - e * e))


def routh_angles(beta: float):
    """Stability angles of the CIRCULAR solution (e = 0), in turns per period, folded into
    [0, 1/2] as rfi.normal_form stores them: the non-trivial exponents in units of the mean motion
    are +- i w with w^2 = (1 +- sqrt(1 - beta)) / 2 (Gascheau 1843, Routh 1875), and the angle
    of the multiplier exp(2 pi i w) is w modulo 1. Returns (smaller, larger) or None when
    beta >= 1."""
    if not 0.0 < beta < 1.0:
        return None
    d = math.sqrt(1.0 - beta)
    out = []
    for w2 in ((1.0 + d) / 2.0, (1.0 - d) / 2.0):
        w = math.sqrt(w2) % 1.0
        out.append(min(w, 1.0 - w))
    return tuple(sorted(out))


def record(beta: float, q: float, e: float, rid: str | None = None):
    """One member of the family as a campaign record (started at pericentre)."""
    if not 0.0 < e < 0.95:
        raise ValueError("eccentricity must lie in (0, 0.95); e = 0 is a relative equilibrium and is excluded")
    masses = masses_from(beta, q)
    q0, v0 = state_at(masses, e, 0.0)
    rid = rid or "lag111-b%.6f-q%.6f-e%.6f" % (beta, q, e)
    return {
        "id": rid, "source": SOURCE, "dim": 2, "masses": [float(x) for x in masses],
        "q0": q0.tolist(), "v0": v0.tolist(), "period": period_of(masses), "relative_rotation": 0.0,
        "ic_strings": {},
        "given": {"family": "elliptic Lagrange (equilateral homographic)", "beta": float(beta),
                  "q_m3_over_m2": float(q), "eccentricity": float(e),
                  "beta_recomputed": beta_of(masses), "construction": "experiments/111_lagrange_rehearsal/lagrange_family.py",
                  "energy_closed_form": energy_closed_form(masses),
                  "angular_momentum_closed_form": angular_momentum_closed_form(masses, e)},
    }


# ------------------------------------------------------------------------------------------------
# the seeded lists
# ------------------------------------------------------------------------------------------------
def _draw():
    """All N_TEST + N_POOL draws (beta, q, e) of the one seeded stream, as an array (n, 3)."""
    rng = np.random.default_rng(SEED)
    u = rng.random((N_TEST + N_POOL, 3))
    lo = np.array([REGION["beta"][0], REGION["log10_q"][0], REGION["e"][0]])
    hi = np.array([REGION["beta"][1], REGION["log10_q"][1], REGION["e"][1]])
    p = lo + u * (hi - lo)
    p[:, 1] = 10.0 ** p[:, 1]
    return p


def _scaled(p):
    """Parameters mapped to the unit box (beta, log10 q, e), for distances."""
    p = np.atleast_2d(np.asarray(p, dtype=float))
    lo = np.array([REGION["beta"][0], REGION["log10_q"][0], REGION["e"][0]])
    hi = np.array([REGION["beta"][1], REGION["log10_q"][1], REGION["e"][1]])
    x = np.column_stack([p[:, 0], np.log10(p[:, 1]), p[:, 2]])
    return (x - lo) / (hi - lo)


def test_params():
    """(beta, q, e) of the 480 test candidates, in draw order. Parameters only."""
    return _draw()[:N_TEST]


test_params.__test__ = False       # not a pytest test


def test_list():
    """The 480 test candidates as records, in draw order (ids lag111-T000 .. T479).
    The frozen pipeline of round 3 takes, in this order, the 64 earliest that are linearly stable and
    in scope and the 16 earliest that are linearly unstable. NOTHING is computed on them here."""
    return [record(b, q, e, rid="lag111-T%03d" % i) for i, (b, q, e) in enumerate(test_params())]


test_list.__test__ = False


def pilot_params():
    """(pool index, beta, q, e) of the 8 pilot members: for each target of PILOT_TARGETS, in
    order, the not yet taken draw of the pilot pool (draws N_TEST ..) nearest to it in the unit
    box of (beta, log10 q, e)."""
    pool = _draw()[N_TEST:]
    xs = _scaled(pool)
    taken, out = set(), []
    for t in PILOT_TARGETS:
        d = np.linalg.norm(xs - _scaled(t), axis=1)
        for i in np.argsort(d, kind="mergesort"):
            if int(i) not in taken:
                taken.add(int(i))
                out.append((int(i), float(pool[i, 0]), float(pool[i, 1]), float(pool[i, 2])))
                break
    return out


def pilot_list():
    """The 8 pilot members as records (ids lag111-P0 .. P7). SEEN by experiment 111."""
    return [record(b, q, e, rid="lag111-P%d" % j) for j, (_, b, q, e) in enumerate(pilot_params())]


def grid_points(betas, qs, es):
    """Records on a rectangular grid (ids lag111-G-...). Grid points are never list members."""
    return [record(b, q, e, rid="lag111-G-b%.4f-q%.4f-e%.4f" % (b, q, e)) for e in es for b in betas for q in qs]


def check_disjoint(extra_params=()):
    """Smallest distance, in the unit box, between a test candidate and (a) any pilot member,
    (b) any of `extra_params` (grid points). Raises if a test candidate coincides with one."""
    xt = _scaled(test_params())
    out = {}
    for name, pts in (("pilot", [p[1:] for p in pilot_params()]), ("extra", list(extra_params))):
        if not len(pts):
            continue
        xp = _scaled(np.asarray(pts, dtype=float))
        d = np.sqrt(((xt[:, None, :] - xp[None, :, :]) ** 2).sum(axis=2))
        out[name] = float(d.min())
        if d.min() <= 0.0:
            raise AssertionError(f"a test candidate coincides with a {name} point")
    return out


if __name__ == "__main__":
    print("DEVELOPMENT PHASE. Parameters only; nothing is computed on a list member here.")
    print("region:", REGION, "seed:", SEED, "test candidates:", N_TEST)
    for j, (i, b, q, e) in enumerate(pilot_params()):
        print("pilot P%d: pool draw %4d  beta %.4f  q %.4f  e %.4f  masses %s" % (j, i, b, q, e, masses_from(b, q)))
    print("smallest distance test-pilot in the unit box:", check_disjoint())
