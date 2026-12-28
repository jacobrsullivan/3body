"""Round 4, control set U4: prograde hierarchical orbits (the family of set U of round 3). The
generator. DEVELOPMENT PHASE, before the round-4 freeze. Only the orbit is built here (Newton
correction, closure, identity check); no stability quantity, no neighbour, no radius.

The family (a family SEEN in development since round 3 ended; control only)
----------
An inner pair (bodies 2 and 3, m2 + m3 = 1) and an outer body 1 that turns in the same sense as
the pair. Labels of a member: q_in = m3 / m2, q_out = m1 / (m2 + m3), and the nominal period
ratio X (outer over inner revolution time of the starting guess), which fixes the rotation
theta = 2 pi / (X - 1).

Construction: that of round 3, `try_record(q_in, q_out, X)` of
experiments/114_unseen_family/unseen_family_pro.py (frozen; imported, never edited): Newton from
two circular Kepler motions with rfi.continuation.CollinearProblem(theta, "half"), theta held;
when that is not accepted, the orbit of the same masses at X = 12 is followed in X; identity
check by turning angles and by the distance of body 1 from the pair.

Region (that of set U of round 3, PROTOCOL_ROUND3.md section 6.7, unchanged): q_in uniform in
[0.20, 0.60]; q_out uniform in [0.20, 0.80]; X uniform in log X in [3, 9].

List (r4f_lib.stream): test list = rows 0 .. N_TEST - 1 of stream 15, three uniform numbers per
row (q_in, q_out, log X). The stream is new and independent: no candidate has the mass ratios of
a candidate of another list (in round 3, candidate i of set U had the mass ratios of candidate i
of set H). Set U4 has no pilot list: it uses the ladder of set U of round 3.
"""
from __future__ import annotations

import math
import sys

import r4f_lib as F

_D = F.ROOT / "experiments" / "114_unseen_family"
if str(_D) not in sys.path:
    sys.path.insert(0, str(_D))
import unseen_family_pro as UP  # noqa: E402  (frozen; imported, never edited)

FAMILY = "U4"
PREFIX = "r4u4"
SOURCE = "r4_u4_prograde"
TEXT = "prograde hierarchical relative periodic orbits (inner pair 2-3, outer body 1), control set"
REGION = {"q_in": (0.20, 0.60), "q_out": (0.20, 0.80), "X": (3.0, 9.0)}
STREAM_TEST, STREAM_PILOT = 15, None
WIDTH = 3
PARAM_KEYS = ("q_in", "q_out", "X")
N_TEST = 200
N_PILOT = 0
if dict(UP.REGION) != REGION:
    raise RuntimeError("the region of unseen_family_pro.py is not the region of set U that this module states")


def params_of(u, j=0, edge=False):
    return {"q_in": F.uniform(*REGION["q_in"], u[0]), "q_out": F.uniform(*REGION["q_out"], u[1]),
            "X": float(math.exp(F.uniform(math.log(REGION["X"][0]), math.log(REGION["X"][1]), u[2])))}


def draws(kind, n=None):
    """The draws of the test list, in draw order (r4f_lib.draws). There is no pilot list."""
    return F.draws(sys.modules[__name__], kind, n)


def masses_of(d):
    return UP.masses_from(d["q_in"], d["q_out"])


def record_of(d):
    """(record or None, info): the record of unseen_family_pro.try_record with the id and the
    source of round 4. None when the frozen generator does not accept the candidate."""
    rec, info = UP.try_record(d["q_in"], d["q_out"], d["X"], d["id"])
    if rec is None:
        return None, {"route": info.get("route"), "error": info.get("error") or "not accepted", "refinement": info}
    rec["source"] = SOURCE
    rec["given"] = dict(rec["given"], set=FAMILY, **F.list_fields(d),
                        generator_round4="experiments/131_round4_families/fam_u4_prograde.py")
    return rec, {"route": info.get("route"), "error": None}
