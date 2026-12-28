"""Round 4 design, scout "families": shared helpers. DEVELOPMENT PHASE, BLIND.

Nothing here is frozen and nothing here is a test result. Written 27 December 2026 by a research
agent (scout-families) for the coordinator.

The blind rule of this scout (LOGBOOK.md entry 24, "Rules of the round")
-----------------------------------------------------------------------
On an orbit of a construction that is proposed as a round-4 TEST family, only this is computed:
the periodic orbit itself (Newton refinement, closure, an identity check of what kind of orbit it
is), its period, its linear stability quantities (verdict and margin of labeller A, stability
angles, Krein signs, largest multiplier modulus), the twist STATUS with its error estimates, the
number of circuits K, and the scope flags of PROTOCOL_ROUND3.md section 4. No neighbour is
integrated, no sampler draw is made, and no candidate radius is computed (no rho_geo, E_perp,
rho_S2, rho_cov, P), no score of rounds 1 and 2.

How the rule is kept in code: the blind preparation is the one of experiment 114
(experiments/114_unseen_family/u_lib.py, imported read-only): the frozen preparation worker
run_regular_test.prep_work is called unchanged in a process in which the two functions that turn
the twist into scores are replaced by stubs; only the fields u_lib.TWIST_KEEP leave the worker.
The frozen twist function rfi.normal_form.analyse forms the twist matrix inside itself to set its
status; it is discarded inside the worker and never stored or printed (the same qualification as
experiments/114_unseen_family/README.md, section 3).

The generator of this scout
---------------------------
`SymSolver`: relative periodic orbits that are symmetric under "mirror in a line and reverse
time": at t = 0 the three bodies are on the x axis with velocities along y (the convention of
rfi.continuation.CollinearProblem: r2 - r3 = (1, 0), body 1 at x1, centre of mass at rest at the
origin), and after T / 2 they are again on a line, turned by theta / 2, with velocities
perpendicular to it. Unknowns y = (x1, v1, v2, T, theta). Equations: the six half-period rows of
CollinearProblem (four independent), plus any number of linear rows c . y = value that pin
unknowns. With theta pinned this is CollinearProblem(theta, "half"); with theta free and one
other row it follows a family by a quantity of the starting state. Damped Gauss-Newton
(Levenberg-Marquardt), flow and Jacobian from rfi.dynamics.flow_and_jacobian (heyoka, tol 1e-18).

Nothing sealed: RFI_UNSEAL_LOCKBOX is never set (refused if it is), no catalogue is loaded, no
file under data/ is opened.
"""
from __future__ import annotations

import os
import sys

os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
sys.dont_write_bytecode = True
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[_k] = "1"
if os.environ.get("RFI_UNSEAL_LOCKBOX"):
    raise SystemExit("REFUSED: RFI_UNSEAL_LOCKBOX is set. This scout never unseals.")

import json  # noqa: E402
import math  # noqa: E402
import pathlib  # noqa: E402
import time  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OUT = ROOT / "results" / "130_round4_design" / "families"
MAX_WORKERS = 4                       # ceiling set by the task
for _p in (ROOT / "src", ROOT / "experiments" / "114_unseen_family"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import numpy as np  # noqa: E402

from rfi import continuation as co, dynamics as dyn  # noqa: E402

ROWS = [1, 3, 5, 6, 8, 10]            # y1, y2, y3, vx1, vx2, vx3 (rows of the half-period equations)
RESIDUAL_MAX = 1e-12                  # largest half-period residual of an accepted orbit
CLOSURE_MAX = 1e-12                   # bound of the frozen preparation (config_lockbox.json, refine.closure_bound)
_PROB = co.CollinearProblem(0.0, "half")
_AR = co.Arith(0)


def write_json(path, obj):
    pathlib.Path(path).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path(path).write_text(json.dumps(obj, indent=1, default=_js) + "\n")


def _js(o):
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.bool_,)):
        return bool(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    return str(o)


def read_jsonl(path):
    p = pathlib.Path(path)
    if not p.exists():
        return []
    out = []
    for line in p.read_text().splitlines():
        line = line.strip()
        if line:
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:
                pass
    return out


# ------------------------------------------------------------------------------------------------
# the symmetric solver
# ------------------------------------------------------------------------------------------------
def start_state(y, masses):
    """State (12,) in the centre-of-mass frame from (x1, v1, v2): r1 = (x1, 0), r2 = (1, 0),
    r3 = (0, 0), velocities along y, total momentum zero."""
    return np.asarray(_PROB.state(np.asarray(y[:4], dtype=float), np.asarray(masses, dtype=float)), dtype=float)


STEP_CAP_PER_UNIT = 400.0             # integration steps allowed per unit of time (a close approach
STEP_CAP_MIN = 20000                  # needs far more and is given up)


def flow_capped(z0, masses, t):
    """State and Jacobian of the flow at time t (rfi.dynamics integrator of order 1, tol 1e-18),
    given up with FloatingPointError when the step count exceeds the cap (near-collision)."""
    import heyoka as hy
    ta = dyn.integrator(2, 1, 0, 1e-18)
    ta.time = 0.0
    ta.pars[:] = masses
    ta.state[:12] = z0
    ta.state[12:] = np.eye(12).ravel()
    cap = int(max(STEP_CAP_MIN, STEP_CAP_PER_UNIT * abs(float(t))))
    oc = ta.propagate_until(float(t), max_steps=cap)[0]
    st = ta.state.copy()
    if oc != hy.taylor_outcome.time_limit or not np.all(np.isfinite(st)):
        raise FloatingPointError("integration given up: %s" % oc)
    return st[:12], st[12:].reshape(12, 12)


def half_eval(y, masses):
    """Half-period residual F (6,) and its Jacobian (6 x 5) with respect to (x1, v1, v2, T, theta)."""
    y = np.asarray(y, dtype=float)
    m = np.asarray(masses, dtype=float)
    z0, du, _ = _PROB.state_and_derivs(_AR.vec(y[:4]), _AR.vec(m), _AR)
    z0 = np.asarray(z0, dtype=float)
    du = np.asarray(du, dtype=float)
    zT, Phi = flow_capped(z0, m, 0.5 * y[3])
    Rm = dyn.rotation_matrix(-0.5 * y[4], 2)
    w = Rm @ zT
    J = np.zeros((6, 5))
    J[:, :3] = (Rm @ (Phi @ du))[ROWS]
    J[:, 3] = (Rm @ co.vfield(zT, m))[ROWS] / 2.0
    g = np.empty(12)                       # d/dphi R(phi) w = generator applied to w
    g[0::2], g[1::2] = -w[1::2], w[0::2]
    J[:, 4] = (-0.5 * g)[ROWS]
    return w[ROWS], J


def solve_sym(y0, masses, pins, max_iter=40, res_tol=RESIDUAL_MAX, max_rel_step=0.3):
    """Damped Gauss-Newton for the half-period equations with linear rows `pins` = [(c (5,), value)].
    Returns dict(y, residual, iters, converged, error). The pin rows are scaled by 1e3 so that they
    hold to rounding. A step is limited to max_rel_step x (1 + |y|) per component."""
    y = np.asarray(y0, dtype=float).copy()
    C = np.array([p[0] for p in pins], dtype=float).reshape(-1, 5)
    cv = np.array([p[1] for p in pins], dtype=float)
    W = 1e3
    out = {"y": y, "residual": math.inf, "iters": 0, "converged": False, "error": None}
    lam = 0.0
    try:
        F, J = half_eval(y, masses)
    except Exception as exc:  # noqa: BLE001
        out["error"] = repr(exc)[:160]
        return out
    def merit(Fv, yv):
        r = float(np.max(np.abs(Fv)))
        return max(r, float(np.max(np.abs(C @ yv - cv)))) if len(cv) else r

    res = merit(F, y)
    for it in range(1, max_iter + 1):
        A = np.vstack([J, W * C])
        b = np.concatenate([-F, -W * (C @ y - cv)])
        if lam > 0.0:
            A = np.vstack([A, math.sqrt(lam) * np.eye(5)])
            b = np.concatenate([b, np.zeros(5)])
        d = np.linalg.lstsq(A, b, rcond=None)[0]
        lim = max_rel_step * (1.0 + np.abs(y))
        s = float(np.max(np.abs(d) / lim))
        if s > 1.0:
            d = d / s
        yn = y + d
        try:
            if yn[3] <= 0.0:
                raise FloatingPointError("non-positive period")
            Fn, Jn = half_eval(yn, masses)
            resn = merit(Fn, yn)
        except Exception:  # noqa: BLE001
            resn = math.inf
        if resn < res or (resn < 10 * res_tol):
            small_step = float(np.max(np.abs(d))) < 4e-15 * (1.0 + float(np.max(np.abs(y))))
            stalled = resn > 0.5 * res and resn < res_tol
            y, F, J, res = yn, Fn, Jn, resn
            lam = lam / 10.0 if lam > 1e-12 else 0.0
            out["iters"] = it
            if small_step or stalled or res < 1e-15:
                break
        else:
            lam = 1e-6 if lam == 0.0 else lam * 10.0
            if lam > 1e6:
                out["error"] = "no descent"
                break
    out.update({"y": y, "residual": res, "converged": bool(res <= res_tol)})
    return out


def pin(index, value):
    c = np.zeros(5)
    c[index] = 1.0
    return (c, float(value))


def pin_inner_speed(masses, w_in):
    """Row that pins the relative speed of body 2 with respect to body 3 at t = 0:
    v2 - v3 = v2 + (m1 v1 + m2 v2) / m3 = w_in."""
    m1, m2, m3 = masses
    c = np.zeros(5)
    c[1], c[2] = m1 / m3, 1.0 + m2 / m3
    return (c, float(w_in))


# ------------------------------------------------------------------------------------------------
# what kind of orbit is it: winding numbers and distances over one relative period
# ------------------------------------------------------------------------------------------------
def describe(state, masses, T, theta, n=1536):
    """Turning angles and distances over one relative period, for the pair (2, 3) and body 1, and
    for the other two choices of a pair. Returns a dict; all angles in turns."""
    m = np.asarray(masses, dtype=float)
    grid = np.linspace(0.0, T, n + 1)
    arr = np.asarray(dyn.propagate(np.asarray(state, dtype=float), list(m), T, 2, grid=grid))
    q = arr[:, :6].reshape(-1, 3, 2)
    out = {"theta_turns": theta / (2 * math.pi)}
    d = {}
    for (i, j) in ((0, 1), (0, 2), (1, 2)):
        r = np.linalg.norm(q[:, i] - q[:, j], axis=1)
        d[f"{i + 1}{j + 1}"] = [float(r.min()), float(r.max())]
    out["pair_distance_range"] = d
    dmin = min(v[0] for v in d.values())
    dmax = max(v[1] for v in d.values())
    out["d_min_over_d_max"] = dmin / dmax
    wind = {}
    for (i, j, k) in ((1, 2, 0), (0, 2, 1), (0, 1, 2)):          # pair (i, j), third body k
        r_in = q[:, i] - q[:, j]
        r_out = q[:, k] - (m[i] * q[:, i] + m[j] * q[:, j]) / (m[i] + m[j])
        a_in = np.unwrap(np.arctan2(r_in[:, 1], r_in[:, 0]))
        a_out = np.unwrap(np.arctan2(r_out[:, 1], r_out[:, 0]))
        di, do = np.linalg.norm(r_in, axis=1), np.linalg.norm(r_out, axis=1)
        wind[f"pair{i + 1}{j + 1}"] = {
            "inner_turns": float((a_in[-1] - a_in[0]) / (2 * math.pi)),
            "outer_turns": float((a_out[-1] - a_out[0]) / (2 * math.pi)),
            "inner_monotone": bool(np.all(np.diff(a_in) > 0) or np.all(np.diff(a_in) < 0)),
            "outer_monotone": bool(np.all(np.diff(a_out) > 0) or np.all(np.diff(a_out) < 0)),
            "inner_distance_range": [float(di.min()), float(di.max())],
            "outer_distance_range": [float(do.min()), float(do.max())],
            "min_outer_over_inner": float((do / di).min()),
        }
    out["winding"] = wind
    # the pair with the smallest largest separation is called "the close pair"
    close = min(d, key=lambda k: d[k][1])
    out["close_pair"] = close
    w = wind["pair" + close]
    out["hierarchical"] = bool(w["min_outer_over_inner"] > 1.0)
    out["inner_separation_max_over_min"] = w["inner_distance_range"][1] / w["inner_distance_range"][0]
    out["outer_distance_max_over_min"] = w["outer_distance_range"][1] / w["outer_distance_range"][0]
    out["inner_turns"], out["outer_turns"] = w["inner_turns"], w["outer_turns"]
    out["prograde"] = bool(w["inner_turns"] * w["outer_turns"] > 0)
    return out


def make_record(rid, source, masses, y, given):
    """Campaign record (the format of data/*/loader.py) of the orbit y = (x1, v1, v2, T, theta)."""
    state = start_state(y, masses)
    return {"id": rid, "source": source, "dim": 2, "masses": [float(x) for x in masses],
            "q0": state[:6].reshape(3, 2).tolist(), "v0": state[6:].reshape(3, 2).tolist(),
            "period": float(y[3]), "relative_rotation": float(y[4]), "ic_strings": {}, "given": given}


def closure(rec):
    return float(dyn.closure_error(dyn.flatten(rec["q0"], rec["v0"]), rec["masses"], rec["period"], 2,
                                   rec["relative_rotation"]))


# ------------------------------------------------------------------------------------------------
# blind preparation of one probe orbit (the worker of experiment 114, imported)
# ------------------------------------------------------------------------------------------------
def blind_row(rec):
    """Verdict, margin, angles, Krein signs, twist status, K, scope flags, mu and cpu time of one
    probe orbit, by experiments/114_unseen_family/u_lib.prepare_blind (frozen workers, score
    functions switched off). No neighbour, no sampler draw, no candidate radius."""
    import u_lib as U                      # sets the stubs; refuses RFI_UNSEAL_LOCKBOX
    if not U.stubs_active():
        raise RuntimeError("the score stubs are not active")
    cfg, _ = U.frozen_config()
    t0 = time.process_time()
    out = {"id": rec["id"], "source": rec["source"], "masses": rec["masses"], "period": rec["period"],
           "relative_rotation": rec["relative_rotation"], "given": rec.get("given")}
    try:
        p = U.prepare_blind(rec, cfg)
        if p.get("status") != "ok":
            raise RuntimeError("prep: " + str(p.get("error")))
        lab, labp, tw, orb = p["label_record"], p["label"], p["twist"], p["orb"]
        un = tw.get("unreliable") or {}
        out.update({
            "verdict": lab.get("verdict"), "margin": lab.get("margin"), "margin_err": lab.get("margin_err"),
            "decided_by": lab.get("decided_by"), "lam_max": lab.get("lam_max"),
            "label_angles": lab.get("angles_turns"), "verdict_prep_state": labp.get("verdict"),
            "closure_prep": p["refine"]["closure_catalogue"], "closure_used": p["refine"]["closure_used"],
            "refine_attempted_by_prep": p["refine"]["attempted"], "refine_accepted_by_prep": p["refine"]["accepted"],
            "meets_closure_bound": p["refine"]["meets_bound"],
            "twist_status": tw.get("status"), "twist_first_pass": tw.get("first_pass_status"),
            "twist_error": tw.get("error"),
            "omega": tw.get("omega") or un.get("omega"), "sigma": tw.get("sigma") or un.get("sigma"),
            "tau_err_rel": tw.get("tau_err_rel") or un.get("tau_err_rel"),
            "sympl_defect_rel": tw.get("sympl_defect_rel"),
            "delta4": tw.get("delta4"), "delta4_k": tw.get("delta4_k"),
            "ell": orb["ell"], "u": orb["u"], "d_min_over_r_max": orb["d_min"] / orb["r_max"],
            "steps_per_period": orb["steps_per_period"], "scale_free_period": orb["scale_free_period"],
            "cpu_prep": p["cpu_prep"], "cpu_twist": p["cpu_twist"]})
        K, m = 1, (0, 0)
        if out["omega"] is not None:
            try:
                pr = U.primitive_of(p)
                K, m = pr["K"], tuple(pr["m"])
                out.update({"K": K, "m": list(m)})
            except Exception as exc:  # noqa: BLE001
                out["primitive_error"] = repr(exc)[:200]
        out["scope"] = U.scope_of(p, K, m)
        try:
            out["mu"] = U.label_context(orb)["mu"]
        except Exception as exc:  # noqa: BLE001
            out["mu_error"] = repr(exc)[:200]
        out["status"] = "ok"
    except Exception as exc:  # noqa: BLE001
        out["status"] = "error"
        out["error"] = repr(exc)[:400]
    out["cpu_blind"] = time.process_time() - t0
    return json.loads(json.dumps(out, default=_js))


def run_pool(func, items, workers):
    """Map with at most MAX_WORKERS processes (spawn), results in input order."""
    workers = int(workers)
    if not 1 <= workers <= MAX_WORKERS:
        raise SystemExit(f"REFUSED: {workers} workers; the task allows 1 to {MAX_WORKERS}")
    if workers == 1:
        return [func(it) for it in items]
    import multiprocessing as mp
    with mp.get_context("spawn").Pool(workers) as pool:
        return pool.map(func, items, chunksize=1)


PROBE_LOG = OUT / "probe_log.jsonl"


def logged_blind(rec, tag):
    """blind_row, with the row appended to results/130_round4_design/families/probe_log.jsonl.
    EVERY orbit on which this scout computed a stability quantity is in that file (exploration
    included), so that all of them can be excluded from a later test set."""
    row = blind_row(rec)
    row["tag"] = tag
    row["q0"], row["v0"] = rec["q0"], rec["v0"]
    OUT.mkdir(parents=True, exist_ok=True)
    with open(PROBE_LOG, "a") as fh:
        fh.write(json.dumps(row, default=_js) + "\n")
    return row


def short(row):
    sc = row.get("scope") or {}
    om = row.get("omega")
    return ("%s | %s margin %s | twist %s | omega %s sigma %s | K %s | in_scope %s (turns %s, away %s, line %s) | mu %s | clo %.1e | cpu %.1fs" % (
        row["id"], row.get("verdict"), ("%.3g" % row["margin"]) if row.get("margin") is not None else None,
        row.get("twist_status"), [round(x, 5) for x in om] if om else None, row.get("sigma"), row.get("K"),
        sc.get("in_scope"), [round(t, 1) for t in sc["turns"]] if sc.get("turns") else None,
        sc.get("away_from_0_and_half"), sc.get("on_a_line"),
        ("%.4g" % row["mu"]) if row.get("mu") is not None else None,
        row.get("closure_used") or float("nan"), row.get("cpu_blind", 0.0))) if row.get("status") == "ok" else (
        "%s | ERROR %s" % (row["id"], row.get("error")))
