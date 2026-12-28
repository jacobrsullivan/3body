"""Experiment 114: the family "hier114" - retrograde hierarchical relative periodic orbits.

DEVELOPMENT PHASE (round 3 rehearsal of one more family that the design of the rule has not
seen). Nothing here is frozen until a protocol says so.

The family
----------
Planar three-body problem, G = 1. Bodies 2 and 3 form an inner pair; body 1 moves on a wider
orbit around the pair in the OPPOSITE sense (retrograde). In the limit of large separation the
motion is two circular Kepler motions; at finite separation there is, for every mass triple and
every rotation angle theta, an orbit that repeats after one relative period T up to a rotation of
the whole system by theta: x(T) = R(theta) x(0) (a "relative periodic orbit"; the type named after
Broucke, Hadjidemetriou and Henon in the task text of this experiment - that attribution is
recalled, no paper was opened). T is the time between two successive conjunctions of the same
kind (the synodic period of the pair with respect to body 1), which is SHORTER than one
revolution of the inner pair.

Parameters of one member: (q_in, q_out, X)
    q_in  = m3 / m2, 0 < q_in <= 1       mass ratio of the inner pair (lighter over heavier)
    q_out = m1 / (m2 + m3)               mass of the outer body over the mass of the pair
    X     > 0                            NOMINAL period ratio: outer revolution time over inner
                                         revolution time of the two-circle starting guess. It
                                         fixes the rotation angle exactly, theta = -2 pi / (X + 1);
                                         the period ratio of the converged orbit differs a little.
Masses: m2 + m3 = 1 (m2 = 1 / (1 + q_in), m3 = q_in / (1 + q_in)), m1 = q_out.

Construction (the convention of the catalogue data/liliao_large, "Shanghai parametrisation"):
at t = 0 the three bodies are on the x axis with velocities along y, r2 - r3 = (1, 0), body 1 at
distance x1 > 1 from body 3 on the side of body 2; centre of mass at rest at the origin. The
starting guess is two circular Kepler motions with period ratio X. It is corrected by the
campaign's own Newton refinement rfi.continuation.CollinearProblem(theta, "half") - unknowns
(x1, v1, v2, T), theta held; equations: after T / 2, in the frame turned by theta / 2, the bodies
are again on the x axis with velocities along y - which is the refinement the frozen pipeline
uses for catalogue records of this convention. A converged solution is accepted as a member only
if it is the intended orbit (`_identity`): over T / 2 the inner pair turns by exactly
pi + theta / 2 counter-clockwise, body 1 turns by exactly theta / 2 (clockwise), and body 1 stays
farther from the pair's centre of mass than the pair's own separation.

Record format: the campaign format of data/*/loader.py (keys id, source, dim, masses, q0, v0,
period, relative_rotation, ic_strings, given), which experiments/080_lockbox/run_regular_test.py
(slim_rec, label_work, prep_work) and rfi.neighbourhood.prepare_orbit accept.

The two lists (seed 20270101, rule in `_draw`)
----------------------------------------------
test_list()    the accepted members among N_TEST candidates, in draw order (ids hier114-T0000 ..).
               Only the orbit itself is built (refinement, closure, identity check): no stability
               quantity, no twist, no neighbour is computed here or anywhere in experiment 114.
pilot_list()   6 members used by the blind ladder pilot of experiment 114 (now SEEN: excluded
               from any test).
Both come from one stream of numpy.random.default_rng(20270101): draw i gives
(q_in, q_out, log X) uniform in the box REGION. Draws 0 .. N_TEST - 1 are the test candidates;
draws N_TEST .. N_TEST + N_POOL - 1 form the pilot pool, from which the pilot members are picked
by the rule in `pilot_params` (the pool draw nearest to each of 6 fixed targets). The two index
ranges do not overlap, so the lists are disjoint by construction; `check_disjoint` also checks
distances.

Needs numpy and the campaign package rfi (heyoka) for the refinement.
"""
from __future__ import annotations

import math
import pathlib
import sys

sys.dont_write_bytecode = True          # src/rfi is imported read-only: no bytecode beside it

import numpy as np

_ROOT = pathlib.Path(__file__).resolve().parents[2]
if str(_ROOT / "src") not in sys.path:
    sys.path.insert(0, str(_ROOT / "src"))

SOURCE = "hier114"
PREFIX = "hier114"
FAMILY = "retrograde hierarchical relative periodic orbit (inner pair 2-3, outer body 1)"
SEED = 20270101

#: the parameter box of the family (README.md section 6 says why these limits)
REGION = {
    "q_in": (0.20, 0.60),       # uniform: m3 / m2
    "q_out": (0.20, 0.80),      # uniform: m1 / (m2 + m3)
    "X": (1.0, 8.0),            # uniform in log X: nominal period ratio
}
N_TEST = 1200
N_POOL = 20000

#: pilot targets (q_in, q_out, X): six points placed by hand from the feasibility grid of step 2
#: (verdict, angles and scope only; README.md section 7) BEFORE any neighbour run of a list
#: member: five where the grid is linearly stable and in scope, spread over the period ratio and
#: over both mass ratios, and one inside the linearly unstable window that the grid found for
#: X from 1.08 to 1.20 and a light inner companion (q_in = 0.25).
PILOT_TARGETS = (
    (0.45, 0.35, 1.25),
    (0.30, 0.65, 1.80),
    (0.55, 0.50, 2.60),
    (0.25, 0.30, 4.00),
    (0.40, 0.70, 7.00),
    (0.25, 0.60, 1.14),
)

#: the stored copy of test_list() (written by u01_lists.py) and its SHA-256. test_list() reads the
#: copy when the file has this checksum and builds the records by refinement otherwise.
SNAPSHOT = _ROOT / "results" / "114_unseen_family" / "test_list_records.json"
SNAPSHOT_SHA256 = "11838e618c8caca0fd8e8804be0087979cd857d549f0729ecad4da951be17aec"

#: refinement settings and acceptance thresholds
NEWTON_MAX_ITER = 20
RESIDUAL_MAX = 1e-12            # largest half-period residual of an accepted member
SWEEP_TOL = 1e-6                # radians: allowed error of the two turning angles over T / 2
N_SWEEP = 96                    # samples of the half period for the identity check


class NotAMember(RuntimeError):
    """The refinement did not converge, or converged to an orbit that is not the intended one."""


# ------------------------------------------------------------------------------------------------
# masses and the two-circle guess
# ------------------------------------------------------------------------------------------------
def masses_from(q_in: float, q_out: float):
    """(m1, m2, m3): m1 the outer body, m2 >= m3 the inner pair with m2 + m3 = 1."""
    if not (0.0 < q_in <= 1.0 and q_out > 0.0):
        raise ValueError("need 0 < q_in <= 1 and q_out > 0")
    m2 = 1.0 / (1.0 + q_in)
    return (float(q_out), m2, q_in * m2)


def theta_of(X: float) -> float:
    """Rotation of the whole system over one relative period, x(T) = R(theta) x(0): the outer
    body's turn in the two-circle picture, n_out T with T = 2 pi / (n_in - n_out), n_out = -n_in / X."""
    return -2.0 * math.pi / (float(X) + 1.0)


def two_circle_guess(q_in: float, q_out: float, X: float):
    """Starting guess (x1, v1, v2, T) in the Shanghai parametrisation from two circular Kepler
    motions: inner pair at separation 1 turning counter-clockwise with mean motion
    n_in = sqrt(m2 + m3); outer body at distance a_out = (M / n_out^2)^(1/3) from the pair's centre
    of mass turning clockwise with n_out = -n_in / X."""
    m1, m2, m3 = masses_from(q_in, q_out)
    m23, M = m2 + m3, m1 + m2 + m3
    n_in = math.sqrt(m23)
    n_out = -n_in / float(X)
    a_out = (M / n_out ** 2) ** (1.0 / 3.0)
    u, w = n_in, n_out * a_out                  # relative speeds of the pair and of the outer body
    x1 = a_out + m2 / m23                       # body 3 at 0, body 2 at 1, pair's centre at m2 / m23
    v1 = w * m23 / M
    v2 = -m1 * v1 / m23 + m3 / m23 * u
    T = 2.0 * math.pi / (n_in - n_out)
    return np.array([x1, v1, v2, T]), {"a_out": a_out, "n_in": n_in, "n_out": n_out}


# ------------------------------------------------------------------------------------------------
# refinement and identity check
# ------------------------------------------------------------------------------------------------
def _identity(state, masses, T, theta):
    """Is this the intended orbit? Turning angles of the inner pair (q2 - q3) and of the outer
    body about the pair's centre of mass over T / 2, unwrapped on N_SWEEP samples, against
    pi + theta / 2 and theta / 2; and the smallest ratio of the outer distance to the pair's
    separation. One integration over half a period."""
    from rfi import dynamics as dyn
    m = np.asarray(masses, dtype=float)
    grid = np.linspace(0.0, 0.5 * T, N_SWEEP + 1)
    arr = np.asarray(dyn.propagate(np.asarray(state, dtype=float), list(m), 0.5 * T, 2, grid=grid))
    q = arr[:, :6].reshape(-1, 3, 2)
    r_in = q[:, 1] - q[:, 2]
    r_out = q[:, 0] - (m[1] * q[:, 1] + m[2] * q[:, 2]) / (m[1] + m[2])
    a_in = np.unwrap(np.arctan2(r_in[:, 1], r_in[:, 0]))
    a_out = np.unwrap(np.arctan2(r_out[:, 1], r_out[:, 0]))
    d_in, d_out = np.linalg.norm(r_in, axis=1), np.linalg.norm(r_out, axis=1)
    out = {"inner_turn_error": float(abs((a_in[-1] - a_in[0]) - (math.pi + 0.5 * theta))),
           "outer_turn_error": float(abs((a_out[-1] - a_out[0]) - 0.5 * theta)),
           "min_outer_over_inner_distance": float((d_out / d_in).min()),
           "inner_distance_range": [float(d_in.min()), float(d_in.max())],
           "outer_distance_range": [float(d_out.min()), float(d_out.max())]}
    out["ok"] = bool(out["inner_turn_error"] < SWEEP_TOL and out["outer_turn_error"] < SWEEP_TOL
                     and out["min_outer_over_inner_distance"] > 1.0)
    return out


def refine_member(q_in: float, q_out: float, X: float):
    """Newton refinement of the two-circle guess with rfi.continuation (CollinearProblem, half-
    period equations, theta held). Returns (state (12,), T, theta, info); info["accepted"] says
    whether the result is a member of the family."""
    from rfi import continuation as co, dynamics as dyn
    masses = masses_from(q_in, q_out)
    theta = theta_of(X)
    y0, g = two_circle_guess(q_in, q_out, X)
    info = {"guess": {"x1": float(y0[0]), "v1": float(y0[1]), "v2": float(y0[2]), "T": float(y0[3]), **g},
            "method": "rfi.continuation.CollinearProblem(theta, 'half'), refine at fixed masses",
            "converged": False, "accepted": False, "iters": None, "residual": None, "error": None}
    prob = co.CollinearProblem(theta, "half")
    try:
        r = co.refine(prob, y0, masses, max_iter=NEWTON_MAX_ITER)
    except Exception as exc:  # noqa: BLE001
        info["error"] = repr(exc)[:200]
        return None, float(y0[3]), theta, info
    y = np.asarray(r["y"], dtype=float)
    info.update({"converged": bool(r["converged"] and r["residual"] <= RESIDUAL_MAX), "iters": int(r["iters"]),
                 "residual": float(r["residual"]), "error": r.get("error"),
                 "solution": {"x1": float(y[0]), "v1": float(y[1]), "v2": float(y[2]), "T": float(y[3])}})
    if not info["converged"] or not np.all(np.isfinite(y)) or y[3] <= 0.0:
        return None, float(y0[3]), theta, info
    state = np.asarray(prob.state(y, masses), dtype=float)
    T = float(y[3])
    try:
        info["identity"] = _identity(state, masses, T, theta)
        info["closure_full_period"] = float(dyn.closure_error(state, list(masses), T, 2, theta))
    except Exception as exc:  # noqa: BLE001
        info["error"] = "identity check: " + repr(exc)[:200]
        return None, T, theta, info
    info["accepted"] = bool(info["identity"]["ok"])
    return state, T, theta, info


def try_record(q_in: float, q_out: float, X: float, rid: str | None = None):
    """(record or None, info). The record is None when the candidate is not accepted."""
    state, T, theta, info = refine_member(q_in, q_out, X)
    if state is None or not info["accepted"]:
        return None, info
    masses = masses_from(q_in, q_out)
    rid = rid or "hier114-qi%.6f-qo%.6f-X%.6f" % (q_in, q_out, X)
    rec = {
        "id": rid, "source": SOURCE, "dim": 2, "masses": [float(x) for x in masses],
        "q0": state[:6].reshape(3, 2).tolist(), "v0": state[6:].reshape(3, 2).tolist(),
        "period": T, "relative_rotation": theta, "ic_strings": {},
        "given": {"family": FAMILY, "q_in_m3_over_m2": float(q_in), "q_out_m1_over_pair": float(q_out),
                  "X_nominal_period_ratio": float(X), "inner_pair": [1, 2], "outer_body": 0,
                  "convention": "planar_collinear_x1_v1_v2 (r2 - r3 = (1, 0) at t = 0; centre of mass at the origin)",
                  "construction": "experiments/114_unseen_family/unseen_family.py",
                  "periodic_in_inertial_frame": False,
                  "period_meaning": "relative period: time between two conjunctions of the same kind",
                  "refinement": info},
    }
    return rec, info


def record(q_in: float, q_out: float, X: float, rid: str | None = None):
    """One member of the family as a campaign record. Raises NotAMember when the refinement
    fails or converges to another orbit."""
    rec, info = try_record(q_in, q_out, X, rid)
    if rec is None:
        raise NotAMember("(%g, %g, %g): %s" % (q_in, q_out, X, {k: info.get(k) for k in ("converged", "residual", "error", "identity")}))
    return rec


# ------------------------------------------------------------------------------------------------
# the seeded lists
# ------------------------------------------------------------------------------------------------
def _box():
    lo = np.array([REGION["q_in"][0], REGION["q_out"][0], math.log(REGION["X"][0])])
    hi = np.array([REGION["q_in"][1], REGION["q_out"][1], math.log(REGION["X"][1])])
    return lo, hi


def _draw():
    """All N_TEST + N_POOL draws (q_in, q_out, X) of the one seeded stream, as an array (n, 3)."""
    rng = np.random.default_rng(SEED)
    u = rng.random((N_TEST + N_POOL, 3))
    lo, hi = _box()
    p = lo + u * (hi - lo)
    p[:, 2] = np.exp(p[:, 2])
    return p


def _scaled(p):
    """Parameters mapped to the unit box (q_in, q_out, log X), for distances."""
    p = np.atleast_2d(np.asarray(p, dtype=float))
    lo, hi = _box()
    x = np.column_stack([p[:, 0], p[:, 1], np.log(p[:, 2])])
    return (x - lo) / (hi - lo)


def test_params():
    """(q_in, q_out, X) of the N_TEST test candidates, in draw order. Parameters only."""
    return _draw()[:N_TEST]


test_params.__test__ = False       # not a pytest test


def test_candidates():
    """[(id, q_in, q_out, X)] of the N_TEST candidates in draw order. Parameters only."""
    return [("hier114-T%04d" % i, float(a), float(b), float(c)) for i, (a, b, c) in enumerate(test_params())]


test_candidates.__test__ = False


def _snapshot_ok():
    import hashlib
    return SNAPSHOT.exists() and hashlib.sha256(SNAPSHOT.read_bytes()).hexdigest() == SNAPSHOT_SHA256


def test_list(with_rejected: bool = False, recompute: bool = False):
    """The test candidates as records, in draw order (ids hier114-T0000 ..; a candidate that is
    not accepted is left out and keeps its number). The frozen pipeline of round 3 takes, in this
    order, the earliest that are linearly stable and in scope and the earliest that are linearly
    unstable. Only the orbit is built here (refinement, closure, identity check).

    The records are read from the stored copy SNAPSHOT when that file has the checksum
    SNAPSHOT_SHA256 (about 0.1 s); otherwise, or with recompute=True, every candidate is refined
    again (about 7 seconds; the result agrees with the stored copy to rounding, see
    test_unseen.py). with_rejected=True returns (records, [(id, info) of the candidates left out])."""
    if not recompute and _snapshot_ok():
        import json
        snap = json.loads(SNAPSHOT.read_text())
        return (snap["records"], [(r["id"], r["info"]) for r in snap["rejected"]]) if with_rejected else snap["records"]
    recs, rejected = [], []
    for rid, a, b, c in test_candidates():
        rec, info = try_record(a, b, c, rid)
        if rec is None:
            rejected.append((rid, info))
        else:
            recs.append(rec)
    return (recs, rejected) if with_rejected else recs


test_list.__test__ = False


def pilot_params():
    """(pool index, q_in, q_out, X) of the pilot members: for each target of PILOT_TARGETS, in
    order, the not yet taken draw of the pilot pool (draws N_TEST ..) nearest to it in the unit
    box of (q_in, q_out, log X)."""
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
    """The pilot members as records (ids hier114-P0 ..). SEEN by experiment 114."""
    return [record(a, b, c, rid="hier114-P%d" % j) for j, (_, a, b, c) in enumerate(pilot_params())]


def check_disjoint(extra_params=()):
    """Smallest distance, in the unit box, between a test candidate and (a) any pilot member,
    (b) any of `extra_params` (grid points; points outside the box are compared as they are).
    Raises if a test candidate coincides with one."""
    xt = _scaled(test_params())
    out = {}
    for name, pts in (("pilot", [p[1:] for p in pilot_params()]), ("extra", list(extra_params))):
        if not len(pts):
            continue
        xp = _scaled(np.asarray(pts, dtype=float))
        dmin = math.inf
        for i in range(0, len(xp), 512):
            d = np.sqrt(((xt[:, None, :] - xp[None, i:i + 512, :]) ** 2).sum(axis=2))
            dmin = min(dmin, float(d.min()))
        out[name] = dmin
        if dmin <= 0.0:
            raise AssertionError(f"a test candidate coincides with a {name} point")
    return out


def params_sha256():
    """SHA-256 of the N_TEST x 3 array test_params() (float64, C order)."""
    import hashlib
    return hashlib.sha256(np.ascontiguousarray(test_params(), dtype=np.float64).tobytes()).hexdigest()


if __name__ == "__main__":
    print("DEVELOPMENT PHASE (experiment 114). Parameters only; nothing is computed on a list member here.")
    print("region:", REGION, "seed:", SEED, "test candidates:", N_TEST)
    print("SHA-256 of test_params():", params_sha256())
    for j, (i, a, b, c) in enumerate(pilot_params()):
        print("pilot P%d: pool draw %5d  q_in %.4f  q_out %.4f  X %.4f  masses %s" % (j, i, a, b, c, masses_from(a, b)))
    print("smallest distance test-pilot in the unit box:", check_disjoint())
