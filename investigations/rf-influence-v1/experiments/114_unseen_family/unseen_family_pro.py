"""Experiment 114, FALLBACK family "hpro114" - PROGRADE hierarchical relative periodic orbits.

DEVELOPMENT PHASE (round 3 rehearsal). Nothing here is frozen until a protocol says so.

Why a second family
-------------------
The first family of this experiment (unseen_family.py, "hier114", retrograde) turned out NOT to be
unseen by the design of the rule: every record of the catalogue family liliao_large/roadmap_case1
(development sets R3 and pilot1, proposed test set D) is three circuits of a member of hier114 at
the nominal period ratio X = 1.8276 (README.md section 5). This module is the one fallback the
task allows: the same construction with the outer body revolving in the SAME sense as the inner
pair (prograde), at larger period ratios.

The family
----------
Planar three-body problem, G = 1. Bodies 2 and 3 form an inner pair; body 1 moves on a wider
orbit around the pair in the same sense. For every mass triple and every rotation angle theta
there is an orbit that repeats after one relative period T up to a rotation of the whole system
by theta: x(T) = R(theta) x(0). T is the time between two conjunctions of the same kind, which is
LONGER than one revolution of the inner pair.

Parameters of one member: (q_in, q_out, X), as in unseen_family.py:
    q_in  = m3 / m2, q_out = m1 / (m2 + m3), masses m2 + m3 = 1, m1 = q_out;
    X     > 2: NOMINAL period ratio (outer over inner revolution time of the two-circle guess).
          It fixes the rotation angle exactly: theta = +2 pi / (X - 1).

Construction: the Shanghai parametrisation and the campaign's Newton refinement
rfi.continuation.CollinearProblem(theta, "half"), as in unseen_family.py. The two-circle guess
converges directly only for the larger period ratios, so a member is built in two tries
(`refine_member`): (1) Newton from the two-circle guess, each step limited to MAX_STEP; (2) if
that is not accepted, the orbit of the same masses at X_START = 12 (direct) is followed down or
up in X in steps of at most 10 % (the previous solution, shifted by the difference of the two-circle
guesses, is the next starting guess; a refused step is halved). A solution is accepted only if it
is the intended orbit (`_identity`): over T / 2 the inner pair turns by exactly pi + theta / 2 and
body 1 by exactly theta / 2, both counter-clockwise, and body 1 stays farther from the pair's
centre of mass than the pair's own separation.

Record format and the two lists: as in unseen_family.py (seed 20270101, one stream; draws
0 .. N_TEST - 1 are the test candidates, ids hpro114-T0000 ..; the pilot members hpro114-P0 .. are
the pool draws nearest to PILOT_TARGETS).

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

SOURCE = "hpro114"
PREFIX = "hpro114"
FAMILY = "prograde hierarchical relative periodic orbit (inner pair 2-3, outer body 1)"
SEED = 20270101

#: the parameter box of the family (README.md section 12 says why these limits)
REGION = {
    "q_in": (0.20, 0.60),       # uniform: m3 / m2
    "q_out": (0.20, 0.80),      # uniform: m1 / (m2 + m3)
    "X": (3.0, 9.0),            # uniform in log X: nominal period ratio
}
N_TEST = 600
N_POOL = 20000

#: pilot targets (q_in, q_out, X): six points placed by hand from the feasibility grid (verdict,
#: angles and scope only; README.md section 12) BEFORE any neighbour run of a list member: five
#: where the grid is linearly stable and in scope, spread over the period ratio and over both
#: mass ratios (the first just above the linearly unstable window), and one inside the linearly
#: unstable window that the grid found for X from 3.06 to 3.33.
PILOT_TARGETS = (
    (0.45, 0.35, 3.60),
    (0.30, 0.65, 4.40),
    (0.55, 0.50, 5.50),
    (0.25, 0.30, 7.00),
    (0.40, 0.70, 8.60),
    (0.30, 0.35, 3.10),
)

#: the stored copy of test_list() (written by u01_lists.py) and its SHA-256
SNAPSHOT = _ROOT / "results" / "114_unseen_family" / "prograde" / "test_list_records.json"
SNAPSHOT_SHA256 = "6a14214c1ccabdccaf91c36a1da61689bd2a434e3d7e0485339158a930d81dc0"

#: refinement settings and acceptance thresholds
NEWTON_MAX_ITER = 20
MAX_STEP = 1.0                  # largest Newton step in (x1, v1, v2, T) that is followed
RESIDUAL_MAX = 1e-12            # largest half-period residual of an accepted member
SWEEP_TOL = 1e-6                # radians: allowed error of the two turning angles over T / 2
N_SWEEP = 96                    # samples of the half period for the identity check
X_START = 12.0                  # where the continuation in X starts
H_FIRST, H_MIN = 0.10, 1e-3     # first and smallest step of the continuation in log X
JUMP_MAX = 0.15                 # largest relative change of (x1, T) from the shifted guess in one step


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
    body's turn in the two-circle picture, n_out T with T = 2 pi / (n_in - n_out), n_out = +n_in / X."""
    if not X > 2.0:
        raise ValueError("the prograde construction needs X > 2")
    return 2.0 * math.pi / (float(X) - 1.0)


def two_circle_guess(q_in: float, q_out: float, X: float):
    """Starting guess (x1, v1, v2, T) in the Shanghai parametrisation from two circular Kepler
    motions turning counter-clockwise: inner pair at separation 1 with mean motion
    n_in = sqrt(m2 + m3); outer body at distance a_out = (M / n_out^2)^(1/3) with n_out = n_in / X."""
    m1, m2, m3 = masses_from(q_in, q_out)
    m23, M = m2 + m3, m1 + m2 + m3
    n_in = math.sqrt(m23)
    n_out = n_in / float(X)
    a_out = (M / n_out ** 2) ** (1.0 / 3.0)
    u, w = n_in, n_out * a_out
    x1 = a_out + m2 / m23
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


def _newton(masses, theta, y_guess):
    """One Newton refinement; (y or None, record)."""
    from rfi import continuation as co
    prob = co.CollinearProblem(theta, "half")
    try:
        r = co.refine(prob, y_guess, masses, max_iter=NEWTON_MAX_ITER, max_step=MAX_STEP)
    except Exception as exc:  # noqa: BLE001
        return None, {"converged": False, "iters": None, "residual": None, "error": repr(exc)[:200]}
    y = np.asarray(r["y"], dtype=float)
    ok = bool(r["converged"] and r["residual"] <= RESIDUAL_MAX and np.all(np.isfinite(y)) and y[3] > 0.0)
    return (y if ok else None), {"converged": ok, "iters": int(r["iters"]), "residual": float(r["residual"]), "error": r.get("error")}


def _follow(q_in, q_out, X):
    """Continuation in X from X_START to X at fixed masses. (y or None, record)."""
    masses = masses_from(q_in, q_out)
    y0s, _ = two_circle_guess(q_in, q_out, X_START)
    y, nrec = _newton(masses, theta_of(X_START), y0s)
    rec = {"start": X_START, "steps": 0, "halvings": 0, "newton_iters_total": nrec["iters"] or 0, "reached": X_START, "error": None}
    if y is None:
        rec["error"] = "no solution at the starting period ratio: " + str(nrec["error"])
        return None, rec
    xc, h, sign = X_START, H_FIRST, (-1.0 if X < X_START else 1.0)
    while abs(math.log(X / xc)) > 1e-14:
        xn = xc * math.exp(sign * min(h, abs(math.log(X / xc))))
        if abs(math.log(X / xn)) < 1e-12:
            xn = float(X)
        g = y + (two_circle_guess(q_in, q_out, xn)[0] - two_circle_guess(q_in, q_out, xc)[0])
        yn, nrec = _newton(masses, theta_of(xn), g)
        rec["newton_iters_total"] += nrec["iters"] or 0
        if yn is not None and abs(yn[0] / g[0] - 1.0) < JUMP_MAX and abs(yn[3] / g[3] - 1.0) < JUMP_MAX:
            y, xc = yn, xn
            rec["steps"] += 1
            rec["reached"] = xc
            h = min(H_FIRST, h * 1.5)
        else:
            h *= 0.5
            rec["halvings"] += 1
            if h < H_MIN:
                rec["error"] = "continuation stopped at X = %.6g (step below %g)" % (xc, H_MIN)
                return None, rec
    return y, rec


def refine_member(q_in: float, q_out: float, X: float):
    """Returns (state (12,), T, theta, info); info["accepted"] says whether the result is a member
    of the family; info["route"] is "direct" or "continuation"."""
    from rfi import continuation as co, dynamics as dyn
    masses = masses_from(q_in, q_out)
    theta = theta_of(X)
    y0, g = two_circle_guess(q_in, q_out, X)
    info = {"guess": {"x1": float(y0[0]), "v1": float(y0[1]), "v2": float(y0[2]), "T": float(y0[3]), **g},
            "method": "rfi.continuation.CollinearProblem(theta, 'half'), refine at fixed masses; direct, else continuation in X",
            "converged": False, "accepted": False, "iters": None, "residual": None, "error": None, "route": None}
    prob = co.CollinearProblem(theta, "half")

    def check(y):
        state = np.asarray(prob.state(y, masses), dtype=float)
        try:
            idn = _identity(state, masses, float(y[3]), theta)
        except Exception as exc:  # noqa: BLE001
            return state, {"ok": False, "error": repr(exc)[:200]}
        return state, idn

    y, nrec = _newton(masses, theta, y0)
    info["direct"] = nrec
    state = idn = None
    if y is not None:
        state, idn = check(y)
        if idn.get("ok"):
            info["route"] = "direct"
    if info["route"] is None:
        y, crec = _follow(q_in, q_out, X)
        info["continuation"] = crec
        if y is None:
            info["error"] = crec["error"]
            return None, float(y0[3]), theta, info
        # polish at the target and check
        y2, nrec = _newton(masses, theta, y)
        if y2 is None:
            info["error"] = "polish failed: " + str(nrec["error"])
            return None, float(y0[3]), theta, info
        y = y2
        state, idn = check(y)
        info["route"] = "continuation"
    info.update({"converged": True, "iters": nrec["iters"], "residual": nrec["residual"],
                 "solution": {"x1": float(y[0]), "v1": float(y[1]), "v2": float(y[2]), "T": float(y[3])}, "identity": idn})
    T = float(y[3])
    if not idn.get("ok"):
        info["error"] = "identity check failed"
        return None, T, theta, info
    info["closure_full_period"] = float(dyn.closure_error(state, list(masses), T, 2, theta))
    info["accepted"] = True
    return state, T, theta, info


def try_record(q_in: float, q_out: float, X: float, rid: str | None = None):
    """(record or None, info). The record is None when the candidate is not accepted."""
    state, T, theta, info = refine_member(q_in, q_out, X)
    if state is None or not info["accepted"]:
        return None, info
    masses = masses_from(q_in, q_out)
    rid = rid or "hpro114-qi%.6f-qo%.6f-X%.6f" % (q_in, q_out, X)
    rec = {
        "id": rid, "source": SOURCE, "dim": 2, "masses": [float(x) for x in masses],
        "q0": state[:6].reshape(3, 2).tolist(), "v0": state[6:].reshape(3, 2).tolist(),
        "period": T, "relative_rotation": theta, "ic_strings": {},
        "given": {"family": FAMILY, "q_in_m3_over_m2": float(q_in), "q_out_m1_over_pair": float(q_out),
                  "X_nominal_period_ratio": float(X), "inner_pair": [1, 2], "outer_body": 0,
                  "convention": "planar_collinear_x1_v1_v2 (r2 - r3 = (1, 0) at t = 0; centre of mass at the origin)",
                  "construction": "experiments/114_unseen_family/unseen_family_pro.py",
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
    return [("hpro114-T%04d" % i, float(a), float(b), float(c)) for i, (a, b, c) in enumerate(test_params())]


test_candidates.__test__ = False


def _snapshot_ok():
    import hashlib
    return SNAPSHOT.exists() and hashlib.sha256(SNAPSHOT.read_bytes()).hexdigest() == SNAPSHOT_SHA256


def test_list(with_rejected: bool = False, recompute: bool = False):
    """The test candidates as records, in draw order (ids hpro114-T0000 ..; a candidate that is
    not accepted is left out and keeps its number). The frozen pipeline of round 3 takes, in this
    order, the earliest that are linearly stable and in scope and the earliest that are linearly
    unstable. Only the orbit is built here (refinement, closure, identity check).

    The records are read from the stored copy SNAPSHOT when that file has the checksum
    SNAPSHOT_SHA256 (about 0.1 s); otherwise, or with recompute=True, every candidate is refined
    again (run time in README.md; the result agrees with the stored copy to rounding, see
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
    """The pilot members as records (ids hpro114-P0 ..). SEEN by experiment 114 (fallback rehearsal)."""
    return [record(a, b, c, rid="hpro114-P%d" % j) for j, (_, a, b, c) in enumerate(pilot_params())]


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
    print("DEVELOPMENT PHASE (experiment 114, fallback family hpro114). Parameters only; nothing is computed on a list member here.")
    print("region:", REGION, "seed:", SEED, "test candidates:", N_TEST)
    print("SHA-256 of test_params():", params_sha256())
    for j, (i, a, b, c) in enumerate(pilot_params()):
        print("pilot P%d: pool draw %5d  q_in %.4f  q_out %.4f  X %.4f  masses %s" % (j, i, a, b, c, masses_from(a, b)))
    print("smallest distance test-pilot in the unit box:", check_disjoint())
