"""Round 4, set N1: co-orbital horseshoe orbits of one heavy and two light bodies. The generator.
DEVELOPMENT PHASE, before the round-4 freeze. Only the orbit is built here (Newton correction,
closure, identity check); no stability quantity, no neighbour, no radius.

The family
----------
A heavy body of mass 1 (body 3) and two light bodies (body 2, "inner", mass mu_in; body 1,
"outer", mass mu_out) that share one orbit and never pass each other: seen from the heavy body
the angle between them swings between a small value and a full turn minus that value. G = 1.

Labels of a member: mu_in, mu_out and c = delta / (mu_in + mu_out)^(1/3), where delta is the
difference of the two starting distances from the heavy body.

Construction (that of the scout "families", `g_probe.chs_build`, copied without a change of
arithmetic)
1. Start: the three bodies on the x axis, the heavy body between the light ones; body 2 at
   distance 1 from the heavy body, body 1 at distance 1 + delta on the other side; each light
   body has the speed of a circular orbit about the heavy body at its distance, along y, both in
   the same sense of rotation.
2. This start is integrated to t = 1500 and stored every 0.05. The first later instant
   (after t = 3) at which the three bodies are again on one line with the heavy body in the
   middle gives the guess: half period = that instant, rotation theta = twice the angle of that
   line.
3. Newton correction (r4f_lib.solve_sym, damped, at most 120 iterations, steps limited to 2 %):
   the half-period equations of rfi.continuation.CollinearProblem with theta as an unknown and
   one extra row that holds the position x1 of body 1 at its starting value -(1 + delta). The
   orbit is accepted when the half-period residual is at most 1e-12.
4. Identity: over one period the turning numbers of the two light bodies about the heavy body
   differ by less than half a turn (the two do not pass each other). Otherwise: not built.
5. Closure: the closure error over the full period (rfi.dynamics.closure_error). A member with a
   closure error above 1e-12 (the bound of the frozen preparation) is recorded as "not closed":
   it is counted and takes no further part.

Region (that of the scout's blind probe, unchanged): mu_in, mu_out log-uniform in [3e-5, 3e-4];
c uniform in [0.15, 0.60].

Lists (r4f_lib.stream, r4f_lib.draws): test list = rows 0 .. N_TEST - 1 of stream 11, three
uniform numbers per row (mu_in, mu_out, c). Pilot list = rows 0 .. 2 N_PILOT - 1 of stream 21, in
this order: row 2 j is plain draw j, row 2 j + 1 is edge draw j; in edge draw j one label, taken
in turn (mu_in, mu_out, c), is replaced by the value at 5 % (j even) or 95 % (j odd) of its range
(of the logarithmic range for a mass).
"""
from __future__ import annotations

import math
import sys

import numpy as np

import r4f_lib as F
import r4f_shoot as S

FAMILY = "N1"
PREFIX = "r4n1"
SOURCE = "r4_n1_horseshoe"
TEXT = "co-orbital horseshoe orbits of one heavy and two light bodies"
REGION = {"mu_in": (3e-5, 3e-4), "mu_out": (3e-5, 3e-4), "c": (0.15, 0.60)}
STREAM_TEST, STREAM_PILOT = 11, 21
WIDTH = 3
LABELS = ("mu_in", "mu_out", "c")       # the order in which the edge draws take the labels
PARAM_KEYS = ("mu_in", "mu_out", "c")
N_TEST = 320
N_PILOT = 56                # plain draws of the pilot list; as many edge draws (lengthened from 32 on 27 December 2026 with the counts in view: README.md)
DESCRIBE_N = 4096


def params_of(u, j=0, edge=False):
    """Labels of one draw from its row u of uniform numbers (j and edge are not used here)."""
    a = F.log_uniform(*REGION["mu_in"], u[0])
    b = F.log_uniform(*REGION["mu_out"], u[1])
    c = F.uniform(*REGION["c"], u[2])
    return {"mu_in": a, "mu_out": b, "c": c, "delta": float(c * (a + b) ** (1.0 / 3.0))}


def draws(kind, n=None):
    """The draws of one list, in draw order. kind: "test" or "pilot" (r4f_lib.draws)."""
    return F.draws(sys.modules[__name__], kind, n)


def masses_of(d):
    """(m1, m2, m3) = (mu_out, mu_in, 1): body 3 is the heavy body."""
    return (d["mu_out"], d["mu_in"], 1.0)


def solve(d):
    """(masses, y or None, info): y = (x1, v1, v2, T, theta) of the member, or None with the
    reason in info["error"]."""
    masses = masses_of(d)
    x1 = -(1.0 + d["delta"])
    w2 = math.sqrt(1.0 + d["mu_in"])
    w1 = -math.sqrt((1.0 + d["mu_out"]) / abs(x1))
    y3 = S.from_relative(masses, x1, w1, w2)
    info = {"route": "shooting", "error": None}
    state = F.start_state(np.array([y3[0], y3[1], y3[2], 1.0]), masses)
    grid, arr = S.path(state, masses, 1500.0, 0.05)
    if grid is None:
        info["error"] = "integration given up"
        return masses, None, info
    sz = [z for z in S.syzygies(grid, arr, masses, 3.0) if z[3] == 2]
    info["first_syzygies"] = [(round(z[0], 2), round(z[1], 4)) for z in sz[:3]]
    if not sz:
        info["error"] = "no syzygy with the heavy body in the middle before t = 1500"
        return masses, None, info
    t, _defect, ang, _ = sz[0]
    r = F.solve_sym(np.array([y3[0], y3[1], y3[2], 2.0 * t, 2.0 * ang]), masses, [F.pin(0, x1)], max_iter=120,
                    max_rel_step=0.02)
    info["newton_iters"], info["newton_residual"] = r["iters"], r["residual"]
    if not r["converged"]:
        info["error"] = "Newton: residual %.1e after %d iterations" % (r["residual"], r["iters"])
        return masses, None, info
    y = r["y"]
    ds = F.describe(F.start_state(y, masses), masses, y[3], y[4], n=DESCRIBE_N)
    w = ds["winding"]["pair12"]                 # pair (1, 2): the two light bodies; third body: the heavy one
    info["light_pair_turns"], info["heavy_body_turns"] = w["inner_turns"], w["outer_turns"]
    # a horseshoe: the two light bodies never pass each other (their relative angle swings and
    # does not circulate)
    rel = abs(ds["winding"]["pair13"]["inner_turns"] - ds["winding"]["pair23"]["inner_turns"])
    info["relative_circulation_turns"] = rel
    info["revolutions_per_period"] = abs(ds["winding"]["pair23"]["inner_turns"])
    info["pair_distance_range"] = ds["pair_distance_range"]
    if rel > 0.5:
        info["error"] = "not a horseshoe: the light bodies circulate past each other (%.2f turns)" % rel
        return masses, None, info
    return masses, y, info


def given_of(d, info):
    return {"family": TEXT, "set": FAMILY, **F.list_fields(d),
            "mu_in": d["mu_in"], "mu_out": d["mu_out"], "c": d["c"], "delta": d["delta"],
            "heavy_body": 2, "light_bodies": [0, 1],
            "convention": "planar_collinear_x1_v1_v2 (r2 - r3 = (1, 0) at t = 0; centre of mass at the origin)",
            "construction": "experiments/131_round4_families/fam_n1_horseshoe.py",
            "periodic_in_inertial_frame": False, "build": info}
