"""Round 4, set N2: co-orbital orbits of the quasi-satellite type of one heavy and two light
bodies. The generator. DEVELOPMENT PHASE, before the round-4 freeze. Only the orbit is built
here (Newton correction, closure, identity check); no stability quantity, no neighbour, no
radius. The hierarchy flag of a member is defined in N2_HIERARCHY_RULE.md and computed by
n2_hierarchy.py.

The family
----------
A heavy body of mass 1 (body 3) and two light bodies (body 2, mass m_in; body 1, mass m_out) on
ellipses of one period about the heavy body, with opposite apses and both on the same side of
the heavy body at t = 0, so that each light body circles the other once per revolution. G = 1.

Labels of a member: m_in, m_out and the signed eccentricity eps_in of the starting ellipse of
body 2 about body 3 (eps > 0: the start is the pericentre; eps < 0: the apocentre; the
separation of bodies 2 and 3 at t = 0 is 1).

Construction (that of the scout "families", `g_probe.coq_build`, copied without a change of
arithmetic)
1. Guess: two Kepler ellipses of one period about the heavy body, body 2 with signed
   eccentricity eps_in, body 1 with signed eccentricity -eps_in + shift (shift tried in the
   order 0, +0.03, -0.03, +0.08, -0.08, +0.15, -0.15, +0.25, -0.25), both started at an apse on
   the positive x axis.
2. Newton correction (r4f_lib.solve_sym): the half-period equations of
   rfi.continuation.CollinearProblem with theta as an unknown and one extra row that holds the
   relative speed of bodies 2 and 3 at t = 0, that is, eps_in. Accepted when the half-period
   residual is at most 1e-12 and the turning numbers over one period are 1 : 1 (r4f_kepler.winding_ok).
3. Routes, tried in this order, the first member found is taken: Newton at the target eps_in
   itself ("direct"); then a member at |eps_in| = 0.4, 0.5, 0.3 (sign of the target), followed
   to the target in steps of at most 0.02 in eps_in (r4f_kepler.follow).
4. Identity: turning numbers 1 : 1; the signed eccentricity of body 1 at t = 0 has the sign
   opposite to eps_in; the smallest pair distance over the period is more than 0.1 of the
   largest. Otherwise the route is refused ("another kind of orbit").
5. Closure over the full period, as for N1.

Region (that of the scout's blind probe, unchanged): m_in, m_out log-uniform in [0.005, 0.05];
|eps_in| uniform in [0.25, 0.60], sign at random with probability 1/2 each.

Lists (r4f_lib.stream, r4f_lib.draws): test list = rows 0 .. N_TEST - 1 of stream 12, four
uniform numbers per row (m_in, m_out, |eps_in|, sign: plus when the fourth number is below 1/2).
Pilot list = rows 0 .. 2 N_PILOT - 1 of stream 22, in this order: row 2 j is plain draw j, row
2 j + 1 is edge draw j; in edge draw j one label, taken in turn (m_in, m_out, |eps_in|), is
replaced by the value at 5 % (j even) or 95 % (j odd) of its range (of the logarithmic range for
a mass); the sign stays as drawn.
"""
from __future__ import annotations

import sys

import r4f_kepler as G
import r4f_lib as F

FAMILY = "N2"
PREFIX = "r4n2"
SOURCE = "r4_n2_quasisatellite"
TEXT = "co-orbital orbits of the quasi-satellite type of one heavy and two light bodies"
REGION = {"m_in": (0.005, 0.05), "m_out": (0.005, 0.05), "abs_eps_in": (0.25, 0.60)}
STREAM_TEST, STREAM_PILOT = 12, 22
WIDTH = 4
LABELS = ("m_in", "m_out", "abs_eps_in")
PARAM_KEYS = ("m_in", "m_out", "eps_in")
N_TEST = 400
N_PILOT = 40                # plain draws of the pilot list; as many edge draws
DESCRIBE_N = 1536
SHIFTS = (0.0, 0.03, -0.03, 0.08, -0.08, 0.15, -0.15, 0.25, -0.25)
FOLLOW_FROM = (0.4, 0.5, 0.3)


def params_of(u, j=0, edge=False):
    """Labels of one draw from its row u of uniform numbers (j and edge are not used here)."""
    m_a = F.log_uniform(*REGION["m_in"], u[0])
    m_b = F.log_uniform(*REGION["m_out"], u[1])
    e = F.uniform(*REGION["abs_eps_in"], u[2])
    sgn = 1 if u[3] < 0.5 else -1
    return {"p": 1, "q": 1, "m_in": m_a, "m_out": m_b, "eps_in": float(sgn * e), "side": 1}


def draws(kind, n=None):
    """The draws of one list, in draw order. kind: "test" or "pilot" (r4f_lib.draws)."""
    return F.draws(sys.modules[__name__], kind, n)


def masses_of(d):
    """(m1, m2, m3) = (m_out, m_in, 1): body 3 is the heavy body."""
    return (d["m_out"], d["m_in"], 1.0)


def _ok(masses, y, eps_in):
    ds = F.describe(F.start_state(y, masses), masses, y[3], y[4], n=768)
    return bool(G.winding_ok(ds, 1, 1, +1) and G.eps_out_of(y, masses) * eps_in < 0 and ds["d_min_over_d_max"] > 0.1)


def solve(d):
    """(masses, y or None, info)."""
    masses = masses_of(d)
    sgn = 1.0 if d["eps_in"] > 0 else -1.0
    tried = []
    for e0 in (abs(d["eps_in"]),) + FOLLOW_FROM:
        starts = tuple(-sgn * e0 + de for de in SHIFTS)
        y, info = G.follow(masses, 1, 1, +1, +1, d["eps_in"], eps_start=sgn * e0, starts=starts)
        tried.append((e0, info["error"]))
        if y is not None and _ok(masses, y, d["eps_in"]):
            info["route"] = "direct" if e0 == abs(d["eps_in"]) else "followed from |eps_in| = %g" % e0
            ds = F.describe(F.start_state(y, masses), masses, y[3], y[4], n=DESCRIBE_N)
            info["eps_in_found"], info["eps_out_found"] = G.eps_in_of(y, masses), G.eps_out_of(y, masses)
            info["pair_distance_range"] = ds["pair_distance_range"]
            info["turns_pair23_minus_theta"] = ds["winding"]["pair23"]["inner_turns"] - ds["theta_turns"]
            info["turns_body1_minus_theta"] = ds["winding"]["pair23"]["outer_turns"] - ds["theta_turns"]
            return masses, y, info
        if y is not None:
            tried[-1] = (e0, "another kind of orbit")
    return masses, None, {"route": None, "error": "no member: " + "; ".join("%g: %s" % t for t in tried)}


def given_of(d, info):
    return {"family": TEXT, "set": FAMILY, **F.list_fields(d),
            "m_in": d["m_in"], "m_out": d["m_out"], "eps_in": d["eps_in"],
            "heavy_body": 2, "light_bodies": [0, 1],
            "convention": "planar_collinear_x1_v1_v2 (r2 - r3 = (1, 0) at t = 0; centre of mass at the origin)",
            "construction": "experiments/131_round4_families/fam_n2_quasisatellite.py",
            "periodic_in_inertial_frame": False, "build": info}
