"""Round 4, set N3: planetary-type prograde resonant orbits (2:1, 3:1, 3:2) of one heavy and two
light bodies. The generator. DEVELOPMENT PHASE, before the round-4 freeze. Only the orbit is
built here (Newton correction, closure, identity check); no stability quantity, no neighbour, no
radius.

The family
----------
A heavy body of mass 1 (body 3) and two light bodies: body 2 (mass m_in) on the inner ellipse
and body 1 (mass m_out) on the outer ellipse, turning in the same sense, with period ratio
p : q (the inner body makes p revolutions while the outer makes q): 2:1, 3:1 or 3:2. G = 1.

Labels of a member: the resonance p:q, m_in, m_out, the signed eccentricity eps_in of the
starting ellipse of body 2 about body 3 (eps > 0: the start is the pericentre; eps < 0: the
apocentre), and two more signs: the sign of the outer eccentricity of the starting guess
("sign_out") and the side of the heavy body on which body 1 starts ("side": +1 the side of body
2, -1 the other side).

Construction (that of the scout "families", `g_probe.pmr_build`, copied without a change of
arithmetic)
1. Guess: two Kepler ellipses with period ratio p : q, all three bodies on the x axis at t = 0,
   each light body at an apse; outer signed eccentricity sign_out x (0.02, 0.1, 0.2, 0.35), tried
   in this order.
2. Newton correction (r4f_lib.solve_sym): the half-period equations of
   rfi.continuation.CollinearProblem with theta as an unknown and one extra row that holds the
   relative speed of bodies 2 and 3 at t = 0, that is, eps_in. Accepted when the half-period
   residual is at most 1e-12 and, over one period and up to the common rotation theta, the
   inner body makes p turns and the outer body q turns (r4f_kepler.winding_ok).
3. Routes, tried in this order, the first member found is taken: Newton at the target eps_in
   itself ("direct"); then a member at |eps_in| = 0.1, 0.2, 0.3, 0.05 (sign of the target),
   followed to the target in steps of at most 0.02 in eps_in, a step being accepted only when
   body 1 stays on its side (r4f_kepler.follow).
4. Closure over the full period, as for N1.

Region (that of the scout's blind probe, unchanged): 2:1 and 3:1: m_in, m_out log-uniform in
[0.003, 0.03]; 3:2: log-uniform in [0.001, 0.006]; |eps_in| uniform in [0.02, 0.45]; the three
signs at random with probability 1/2 each.

Lists (r4f_lib.stream, r4f_lib.draws): test list = rows 0 .. N_TEST - 1 of stream 13, six
uniform numbers per row (m_in, m_out, |eps_in|, sign of eps_in, sign_out, side; a sign is plus
when its number is below 1/2); draw i has the resonance number i modulo 3 of (2:1, 3:1, 3:2).
Pilot list = rows 0 .. 2 N_PILOT - 1 of stream 23, in this order: row 2 j is plain draw j
(resonance number j modulo 3), row 2 j + 1 is edge draw j; in edge draw j one label, taken in
turn (m_in, m_out, |eps_in|), is replaced by the value at 5 % (j even) or 95 % (j odd) of its
range (of the logarithmic range for a mass); edge draw j has the resonance number
(j + j div 6) modulo 3, so that over 18 edge draws every one of the six edge kinds meets every
resonance once.
"""
from __future__ import annotations

import sys

import r4f_kepler as G
import r4f_lib as F

FAMILY = "N3"
PREFIX = "r4n3"
SOURCE = "r4_n3_resonant"
TEXT = "planetary-type prograde resonant orbits (2:1, 3:1, 3:2) of one heavy and two light bodies"
RESONANCES = ((2, 1), (3, 1), (3, 2))
REGION = {"mass": {"2:1": (0.003, 0.03), "3:1": (0.003, 0.03), "3:2": (0.001, 0.006)},
          "abs_eps_in": (0.02, 0.45)}
STREAM_TEST, STREAM_PILOT = 13, 23
WIDTH = 6
LABELS = ("m_in", "m_out", "abs_eps_in")
PARAM_KEYS = ("p", "q", "m_in", "m_out", "eps_in", "sign_out", "side")
N_TEST = 1500
N_PILOT = 120               # plain draws of the pilot list; as many edge draws
DESCRIBE_N = 1536
OUTER_SIZES = (0.02, 0.1, 0.2, 0.35)
FOLLOW_FROM = (0.1, 0.2, 0.3, 0.05)


def resonance_index(j, edge=False):
    """Number (0, 1, 2 for 2:1, 3:1, 3:2) of the resonance of draw j: j modulo 3 in the test list
    and for the plain draws of the pilot; (j + j div 6) modulo 3 for the edge draws."""
    return (j + j // 6) % 3 if edge else j % 3


def params_of(u, j=0, edge=False):
    """Labels of draw j from its row u of uniform numbers."""
    p, q = RESONANCES[resonance_index(j, edge)]
    lo, hi = REGION["mass"]["%d:%d" % (p, q)]
    m_in = F.log_uniform(lo, hi, u[0])
    m_out = F.log_uniform(lo, hi, u[1])
    e = F.uniform(*REGION["abs_eps_in"], u[2])
    s_in, s_out, side = (1 if u[3] < 0.5 else -1), (1 if u[4] < 0.5 else -1), (1 if u[5] < 0.5 else -1)
    return {"p": p, "q": q, "m_in": m_in, "m_out": m_out, "eps_in": float(s_in * e), "sign_out": s_out, "side": side}


def draws(kind, n=None):
    """The draws of one list, in draw order. kind: "test" or "pilot" (r4f_lib.draws)."""
    return F.draws(sys.modules[__name__], kind, n)


def masses_of(d):
    """(m1, m2, m3) = (m_out, m_in, 1): body 3 is the heavy body."""
    return (d["m_out"], d["m_in"], 1.0)


def solve(d):
    """(masses, y or None, info)."""
    masses = masses_of(d)
    starts = tuple(d["sign_out"] * v for v in OUTER_SIZES)
    sgn = 1.0 if d["eps_in"] > 0 else -1.0
    tried = []
    for e0 in (abs(d["eps_in"]),) + FOLLOW_FROM:
        y, info = G.follow(masses, d["p"], d["q"], d["side"], +1, d["eps_in"], eps_start=sgn * e0, starts=starts)
        tried.append((e0, info["error"]))
        if y is not None:
            info["route"] = "direct" if e0 == abs(d["eps_in"]) else "followed from |eps_in| = %g" % e0
            info["tried"] = tried
            ds = F.describe(F.start_state(y, masses), masses, y[3], y[4], n=DESCRIBE_N)
            info["eps_in_found"], info["eps_out_found"] = G.eps_in_of(y, masses), G.eps_out_of(y, masses)
            info["pair_distance_range"] = ds["pair_distance_range"]
            info["turns_pair23_minus_theta"] = ds["winding"]["pair23"]["inner_turns"] - ds["theta_turns"]
            info["turns_body1_minus_theta"] = ds["winding"]["pair23"]["outer_turns"] - ds["theta_turns"]
            return masses, y, info
    return masses, None, {"route": None, "error": "no member: " + "; ".join("%g: %s" % t for t in tried)}


def given_of(d, info):
    return {"family": TEXT, "set": FAMILY, **F.list_fields(d),
            "resonance": "%d:%d" % (d["p"], d["q"]), "m_in": d["m_in"], "m_out": d["m_out"], "eps_in": d["eps_in"],
            "sign_out": d["sign_out"], "side": d["side"],
            "heavy_body": 2, "light_bodies": [0, 1],
            "convention": "planar_collinear_x1_v1_v2 (r2 - r3 = (1, 0) at t = 0; centre of mass at the origin)",
            "construction": "experiments/131_round4_families/fam_n3_resonant.py",
            "periodic_in_inertial_frame": False, "build": info}
