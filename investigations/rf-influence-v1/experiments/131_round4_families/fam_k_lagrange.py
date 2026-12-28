"""Round 4, control set K: elliptic Lagrange solutions. The generator. DEVELOPMENT PHASE, before
the round-4 freeze. Only the orbit is built here (closed form, closure); no stability quantity,
no neighbour, no radius.

The family (a family SEEN in development; a number of the rule was tuned on it; control only)
----------
Three bodies at the corners of an equilateral triangle that changes size and turns; every body
moves on a Kepler ellipse of eccentricity e about the centre of mass. Total mass 1, period 2 pi,
relative rotation 0. Labels of a member: beta = 27 (m1 m2 + m2 m3 + m3 m1) / M^2 with m1 the
dominant mass, q = m3 / m2, and e.

Construction: the closed form of round 3, `record(beta, q, e)` of
experiments/111_lagrange_rehearsal/lagrange_family.py (frozen; imported, never edited): additions,
multiplications, divisions and square roots, no iteration. The record starts at pericentre.

Region (that of set L of round 3, PROTOCOL_ROUND3.md section 6.5, unchanged): beta uniform in
[0.08, 1.25]; log10 q uniform in [-1.5, 0]; e uniform in [0.10, 0.60].

List (r4f_lib.stream): test list = rows 0 .. N_TEST - 1 of stream 14 (a stream that round 3 did
not use), three uniform numbers per row (beta, log10 q, e). Set K has no pilot list: it uses the
ladder of set L of round 3.
"""
from __future__ import annotations

import sys

import r4f_lib as F

_D = F.ROOT / "experiments" / "111_lagrange_rehearsal"
if str(_D) not in sys.path:
    sys.path.insert(0, str(_D))
import lagrange_family as LF  # noqa: E402  (frozen; imported, never edited)

FAMILY = "K"
PREFIX = "r4k"
SOURCE = "r4_k_lagrange"
TEXT = "elliptic Lagrange solutions (equilateral homographic), control set"
REGION = {"beta": (0.08, 1.25), "log10_q": (-1.5, 0.0), "e": (0.10, 0.60)}
STREAM_TEST, STREAM_PILOT = 14, None
WIDTH = 3
PARAM_KEYS = ("beta", "q", "e")
N_TEST = 300
N_PILOT = 0
if dict(LF.REGION) != REGION:
    raise RuntimeError("the region of lagrange_family.py is not the region of set L that this module states")


def params_of(u, j=0, edge=False):
    return {"beta": F.uniform(*REGION["beta"], u[0]), "q": float(10.0 ** F.uniform(*REGION["log10_q"], u[1])),
            "e": F.uniform(*REGION["e"], u[2])}


def draws(kind, n=None):
    """The draws of the test list, in draw order (r4f_lib.draws). There is no pilot list."""
    return F.draws(sys.modules[__name__], kind, n)


def masses_of(d):
    return LF.masses_from(d["beta"], d["q"])


def record_of(d):
    """(record or None, info): the closed-form record of lagrange_family.record with the id and the
    source of round 4."""
    rec = LF.record(d["beta"], d["q"], d["e"], rid=d["id"])
    rec["source"] = SOURCE
    rec["given"] = dict(rec["given"], set=FAMILY, **F.list_fields(d),
                        generator_round4="experiments/131_round4_families/fam_k_lagrange.py")
    return rec, {"route": "closed form", "error": None}
