"""Round 4, experiment 131 (families): shared helpers of the generators and of the list stage.
DEVELOPMENT PHASE of round 4, before the round-4 freeze. Written 27 December 2026 by a research
agent (task label `generators`) for the coordinator. Nothing here is a test result.

The blind rule (LOGBOOK.md entry 24, "Rules of the round"; entry 25, decision 8)
------------------------------------------------------------------------------
On an orbit of a round-4 test family (N1 horseshoe, N2 quasi-satellite type, N3 resonant, and
the fresh candidates of the controls K and U4) this folder computes, before the freeze: the
periodic orbit itself (Newton correction, closure, an identity check by turning numbers and pair
distances), its period, its linear stability quantities (verdict and margin of labeller A,
stability angles, Krein signs, largest multiplier modulus), the twist STATUS with its error
estimates, the number of circuits K, and the scope flags of PROTOCOL_ROUND3.md section 4. For
set N2 it also computes the hierarchy flag of N2_HIERARCHY_RULE.md, which reads pair distances
over one period. NOTHING ELSE: no neighbour is integrated, no draw of the neighbour sampler is
made, no candidate radius is computed or stored (no rho_geo, rho_res, E_perp, rho_S2, rho_cov,
P, PU, no score of rounds 1 and 2).

How the rule is kept in code: `blind_row` is the chain of the scout "families"
(experiments/130_round4_design/families/f_lib.blind_row), which calls
experiments/114_unseen_family/u_lib.prepare_blind (imported, never edited): the frozen
preparation worker run_regular_test.prep_work runs unchanged in a process in which the two
functions that turn the twist into scores (rfi.normal_form.scores, run_regular_test._s2_detail)
are replaced by stubs, and only the fields u_lib.TWIST_KEEP leave the worker. Qualification (the
same as in experiment 114 and in the scout's report): the frozen twist function
rfi.normal_form.analyse forms the twist matrix inside itself to set its status; it is discarded
inside the worker and is never stored or printed. `blind_row` here keeps fewer fields than the
scout's: the distance of the stability angles from the nearest resonance line (delta4) is not
kept.

The solver (`solve_sym`, `half_eval`, `flow_capped`, `describe`, `make_record`, `closure`) is
copied from experiments/130_round4_design/families/f_lib.py without a change of arithmetic.

Closure after the frozen preparation (LOGBOOK.md entry 26, decision 1; added 27 December 2026 by
the agent `n1-closure`). A record is used if it closes to 1e-12 AFTER the frozen preparation.
A built record whose generated closure error is above the bound goes through the same blind
chain; the frozen preparation then attempts its own refinement (run_regular_test._refine, at most
12 Newton iterations, accepted only if it converges, the closure improves and no component of the
state moves by more than 1e-6). `blind_row` stores, for such a record, what that refinement did
(`refine_by_prep`). No generator is changed, no list file is changed, the bound is not made
relative to the period.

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
    raise SystemExit("REFUSED: RFI_UNSEAL_LOCKBOX is set. Experiment 131 never unseals.")

import hashlib  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import pathlib  # noqa: E402
import time  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "results" / "131_round4_families"
LISTS = OUT / "lists"
LABELS = OUT / "labels"
LOGS = OUT / "logs"
MAX_WORKERS = 5                       # ceiling set by the task
for _p in (ROOT / "src", ROOT / "experiments" / "114_unseen_family", HERE):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import numpy as np  # noqa: E402

from rfi import continuation as co, dynamics as dyn  # noqa: E402

BANNER = ("DEVELOPMENT PHASE of round 4 (experiment 131, families), before the round-4 freeze: orbits, linear "
          "stability quantities and scope flags only; no neighbour and no candidate radius. Nothing here is a test result.")
SEED = 20270104                       # first word of every stream: numpy.random.default_rng([SEED, k])
ROWS = [1, 3, 5, 6, 8, 10]            # y1, y2, y3, vx1, vx2, vx3 (rows of the half-period equations)
RESIDUAL_MAX = 1e-12                  # largest half-period residual of an accepted orbit
CLOSURE_MAX = 1e-12                   # bound of the frozen preparation (config_lockbox.json, refine.closure_bound)
HORIZON = 2000                        # periods (the horizon of the scope condition)
_PROB = co.CollinearProblem(0.0, "half")
_AR = co.Arith(0)


# ------------------------------------------------------------------------------------------------
# files
# ------------------------------------------------------------------------------------------------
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


def plain(obj):
    """The object with numpy scalars and arrays turned into Python numbers and lists."""
    return json.loads(json.dumps(obj, default=_js))


def dump_compact(obj):
    """The one text form of a list file: keys sorted, no spaces, one trailing newline. Floats are
    written by Python's repr, which gives back the same double when read."""
    return json.dumps(plain(obj), indent=None, separators=(",", ":"), sort_keys=True) + "\n"


def write_text(path, text):
    path = pathlib.Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text)


def write_json(path, obj):
    write_text(path, json.dumps(plain(obj), indent=1, sort_keys=True) + "\n")


def read_jsonl(path):
    p = pathlib.Path(path)
    out = []
    if not p.exists():
        return out
    for line in p.read_text().splitlines():
        line = line.strip()
        if line:
            out.append(json.loads(line))
    return out


def sha256_file(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


def sha256_text(text):
    return hashlib.sha256(text.encode()).hexdigest()


# ------------------------------------------------------------------------------------------------
# seeded streams
# ------------------------------------------------------------------------------------------------
def stream(k, n, width):
    """The first n rows of stream k: row i is the i-th call rng.random(width) of
    numpy.random.default_rng([SEED, k]). A longer list has the shorter list as its beginning."""
    rng = np.random.default_rng([SEED, int(k)])
    return [rng.random(int(width)) for _ in range(int(n))]


def log_uniform(lo, hi, u):
    return float(lo * (hi / lo) ** float(u))


def uniform(lo, hi, u):
    return float(lo + float(u) * (hi - lo))


EDGE_LOW, EDGE_HIGH = 0.05, 0.95


def edge_rule(e, n_labels=3):
    """Edge draw number e of a pilot: which label is replaced (index 0 .. n_labels - 1, taken in
    turn) and by which place of its range (0.05 for e even, 0.95 for e odd): first label low,
    first label high, second label low, and so on."""
    return (e // 2) % n_labels, (EDGE_LOW if e % 2 == 0 else EDGE_HIGH)


def draws(mod, kind, n=None):
    """The draws of one list of the family module `mod`, in draw order.

    kind "test": rows 0 .. n - 1 of stream mod.STREAM_TEST (n = mod.N_TEST); ids <prefix>-T0000 ..
    kind "pilot": rows 0 .. 2 n - 1 of stream mod.STREAM_PILOT (n = mod.N_PILOT), in this order:
    row 2 j is plain draw j (id <prefix>-P000 ..), row 2 j + 1 is edge draw j (id <prefix>-E000 ..),
    in which the uniform number of one label (edge_rule) is replaced by 0.05 or 0.95 before the
    labels are formed. An id encodes the set, the list and the position, never a mass."""
    if kind == "test":
        n = mod.N_TEST if n is None else int(n)
        return [dict(id="%s-T%04d" % (mod.PREFIX, i), list="test", index=i, **mod.params_of(u, i, False))
                for i, u in enumerate(stream(mod.STREAM_TEST, n, mod.WIDTH))]
    if kind != "pilot":
        raise ValueError("kind must be 'test' or 'pilot'")
    if mod.STREAM_PILOT is None:
        raise ValueError("set %s has no pilot list" % mod.FAMILY)
    n = mod.N_PILOT if n is None else int(n)
    rows = stream(mod.STREAM_PILOT, 2 * n, mod.WIDTH)
    out = []
    for j in range(n):
        out.append(dict(id="%s-P%03d" % (mod.PREFIX, j), list="pilot", pilot_kind="plain", index=j,
                        **mod.params_of(rows[2 * j], j, False)))
        u = np.array(rows[2 * j + 1], dtype=float)
        k, place = edge_rule(j, len(mod.LABELS))
        u[k] = place
        out.append(dict(id="%s-E%03d" % (mod.PREFIX, j), list="pilot", pilot_kind="edge", index=j,
                        edge_label=mod.LABELS[k], edge_place=place, **mod.params_of(u, j, True)))
    return out


def list_fields(d):
    """The fields of a draw that say where it stands in its list (for the block "given" of a record)."""
    return {k: d[k] for k in ("list", "pilot_kind", "index", "edge_label", "edge_place") if k in d}


# ------------------------------------------------------------------------------------------------
# the symmetric solver (copied from the scout's f_lib.py)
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
# what kind of orbit is it: turning numbers and distances over one relative period
# ------------------------------------------------------------------------------------------------
def describe(state, masses, T, theta, n=1536):
    """Turning angles and distances over one relative period, for the pair (2, 3) and body 1, and
    for the other two choices of a pair. Returns a dict; all angles in turns. (Copied from the
    scout's f_lib.describe.)"""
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
    """Campaign record (the format of data/*/loader.py, which the frozen preparation takes) of the
    orbit y = (x1, v1, v2, T, theta)."""
    state = start_state(y, masses)
    return {"id": rid, "source": source, "dim": 2, "masses": [float(x) for x in masses],
            "q0": state[:6].reshape(3, 2).tolist(), "v0": state[6:].reshape(3, 2).tolist(),
            "period": float(y[3]), "relative_rotation": float(y[4]), "ic_strings": {}, "given": given}


def closure(rec):
    """Closure error over the full relative period, by the function that the frozen preparation
    uses (rfi.dynamics.closure_error)."""
    return float(dyn.closure_error(dyn.flatten(rec["q0"], rec["v0"]), rec["masses"], rec["period"], 2,
                                   rec["relative_rotation"]))


# ------------------------------------------------------------------------------------------------
# blind labelling of one orbit (the chain of the scout, through experiment 114)
# ------------------------------------------------------------------------------------------------
#: the fields of a blind row that are stored (in this order of meaning): the label, the linear
#: stability quantities, the twist status with its error estimates, K, the scope flags, the cost
#: figures of the orbit. No field is a radius or a score.
#: what is kept of the frozen preparation's refinement record when it attempted a refinement
REFINE_KEEP = ("method", "converged", "iters", "residual", "error", "closure_refined", "state_shift", "period_shift",
               "theta_shift", "tries")
#: the fields that are kept of a record that does not meet the closure bound after the frozen
#: preparation: its closure before and after, and what the refinement did. No label.
NOT_CLOSED_KEEP = ("id", "period", "relative_rotation", "status", "closure_prep", "closure_used",
                   "refine_attempted_by_prep", "refine_accepted_by_prep", "meets_closure_bound", "refine_by_prep")


def blind_row(rec):
    """Verdict, margin, stability angles, Krein signs, twist status, K, scope flags, mu, steps per
    period and cpu time of one orbit, by experiments/114_unseen_family/u_lib.prepare_blind (frozen
    workers, score functions switched off). No neighbour, no sampler draw, no candidate radius."""
    import u_lib as U                      # sets the stubs; refuses RFI_UNSEAL_LOCKBOX
    if not U.stubs_active():
        raise RuntimeError("the score stubs are not active")
    cfg, _ = U.frozen_config()
    t0 = time.process_time()
    out = {"id": rec["id"], "period": rec["period"], "relative_rotation": rec["relative_rotation"]}
    cpu = {}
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
            "d_min_over_r_max": orb["d_min"] / orb["r_max"],
            "steps_per_period": orb["steps_per_period"], "scale_free_period": orb["scale_free_period"]})
        if p["refine"]["attempted"]:
            # what the frozen preparation's own refinement did (the orbit alone; present only for a
            # record whose generated closure error is above the bound)
            rf = p["refine"]
            out["refine_by_prep"] = {k: rf.get(k) for k in REFINE_KEEP}
        cpu = {"cpu_prep": p["cpu_prep"], "cpu_twist": p["cpu_twist"]}
        K, m = 1, (0, 0)
        if out["omega"] is not None:
            try:
                pr = U.primitive_of(p)
                K, m = pr["K"], tuple(pr["m"])
                out.update({"K": K, "m": list(m)})
            except Exception as exc:  # noqa: BLE001
                out["primitive_error"] = repr(exc)[:200]
        out["scope"] = U.scope_of(p, K, m, HORIZON)
        try:
            out["mu"] = U.label_context(orb)["mu"]
        except Exception as exc:  # noqa: BLE001
            out["mu_error"] = repr(exc)[:200]
        out["status"] = "ok"
    except Exception as exc:  # noqa: BLE001
        out["status"] = "error"
        out["error"] = repr(exc)[:400]
    cpu["cpu_blind"] = time.process_time() - t0
    return plain(out), plain(cpu)


def group_of(row):
    """The group of one labelled candidate, from the orbit alone (the groups of stage 1 of the
    design, section 3.0): in_scope; short_horizon (conditions 1 to 4 of the scope hold, condition
    5 does not); stable_out_of_scope (linearly stable, out of scope for another reason);
    unstable; undecided; prep_failed."""
    if row.get("status") != "ok":
        return "prep_failed"
    v = row.get("verdict")
    if v == "unstable":
        return "unstable"
    if v != "stable":
        return "undecided"
    sc = row.get("scope") or {}
    if sc.get("in_scope"):
        return "in_scope"
    if sc.get("twist_ok") and sc.get("away_from_0_and_half") and sc.get("on_a_line") is False and sc.get("enough_turns") is False:
        return "short_horizon"
    return "stable_out_of_scope"


# ------------------------------------------------------------------------------------------------
# pool
# ------------------------------------------------------------------------------------------------
def run_pool(func, items, workers, progress=None):
    """Map with at most MAX_WORKERS processes (spawn), results in input order."""
    workers = int(workers)
    if not 1 <= workers <= MAX_WORKERS:
        raise SystemExit(f"REFUSED: {workers} workers; the task allows 1 to {MAX_WORKERS}")
    items = list(items)
    out = []
    t0 = time.time()
    if workers == 1:
        for k, it in enumerate(items):
            out.append(func(it))
            if progress and (k + 1) % progress == 0:
                print("  %d of %d, %.0f s" % (k + 1, len(items), time.time() - t0), flush=True)
        return out
    import multiprocessing as mp
    with mp.get_context("spawn").Pool(workers) as pool:
        for k, r in enumerate(pool.imap(func, items, chunksize=1)):
            out.append(r)
            if progress and (k + 1) % progress == 0:
                print("  %d of %d, %.0f s" % (k + 1, len(items), time.time() - t0), flush=True)
    return out


# ------------------------------------------------------------------------------------------------
# exclusions
# ------------------------------------------------------------------------------------------------
REL_TOL = 1e-9                         # relative tolerance of every comparison of parameters


def same_params(a, b, rel=REL_TOL):
    """True when every entry of a equals the same entry of b to the relative tolerance."""
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    return bool(np.all(np.abs(a - b) <= rel * np.maximum(np.abs(a), np.abs(b))))


def nearest_rel(a, table):
    """Smallest over the rows b of `table` of max_k |a_k - b_k| / max(|a_k|, |b_k|)."""
    a = np.asarray(a, dtype=float)[None, :]
    t = np.asarray(table, dtype=float)
    d = np.abs(t - a) / np.maximum(np.maximum(np.abs(t), np.abs(a)), 1e-300)
    return float(d.max(axis=1).min())


def scout_exclusion_masses():
    """Mass triples (m1, m2, m3) of the 259 orbits on which the scout "families" computed a
    stability quantity (results/130_round4_design/families/all_orbits_with_stability_computed.csv).
    Read, never edited."""
    import csv
    f = ROOT / "results" / "130_round4_design" / "families" / "all_orbits_with_stability_computed.csv"
    with open(f, newline="") as fh:
        rows = list(csv.DictReader(fh))
    return [[float(r["m1"]), float(r["m2"]), float(r["m3"])] for r in rows], [float(r["period"]) for r in rows]
