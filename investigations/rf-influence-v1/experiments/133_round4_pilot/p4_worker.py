"""Round 4, experiment 133: the pilot worker (one call per orbit or per neighbour).

STATUS ON 27 DECEMBER 2026: DEVELOPMENT PHASE of round 4, before the round-4 freeze. Nothing here
is frozen; nothing here is a test result. Run on development orbits only so far.

Label A and label B (first lock, section 8.3, criterion b; LOGBOOK.md entry 25, decision 6)
------------------------------------------------------------------------------------------
Label A is label v2 as frozen. `neighbour_pilot` calls the frozen worker of round 3
(experiments/110_round3_test/r3_workers.neighbour_work, which calls the frozen
run_regular_test.neighbour_work and adds the linear excursion) with the job that round 3 would
give it, and changes nothing in the record that comes back. Label A is `label_v2.label` of that
record.

Label B is a diagnostic of the pilot: the same label with the excursion of the neighbour and its
linear excursion taken over n = 16 x ceil(R) equally spaced sample times per period in place of
16 (R: revolutions per period, the record's given.build.revolutions_per_period). Thresholds, P*
and the reference shape curve are those of label A. It is formed from a SECOND RUN of the same
neighbour (same base seed, orbit id, rung number and neighbour index, so the same starting state
and the same tangent vector), not from the first run:
  - the frozen run keeps its samples inside the frozen function, at s per period (s a power of
    two from 32 to 512), and n is in general no divisor of s; label A must come from the frozen
    worker unchanged, so the first run cannot be asked for other sample times;
  - `second_run` is a copy of the integration loop of the frozen rfi.neighbourhood.run_state. It
    asks the integrator for output at the union of the frozen grid and the n-per-period grid.
    The integrator's steps do not depend on the output times (heyoka evaluates dense output
    inside its own steps), so the second run is the first run again. This is CHECKED FOR EVERY
    NEIGHBOUR: status, end time, number of steps, largest energy error, and the excursion at 16
    samples per period at every horizon must equal those of the frozen record exactly; the result
    is stored (label_b.second_run_equals_first). If it does not hold, no label B is formed.
  - a second run is made only where the frozen record is "regular" before the excursion
    condition at some horizon (conditions 1 to 3 of the label hold). Elsewhere label B equals
    label A by definition: the label word is then decided by conditions that do not read an
    excursion.
The sample times of label A (j T / 16) are among those of label B (i T / n, i = j ceil(R)). With
n = 16 the union grid is the frozen grid and label B is label A (tested).

For gate criterion d as LOGBOOK.md entry 26, decision 4, replaced it, the worker also stores, for
a neighbour that reaches the horizon with a relative energy error above 1e-9, whether it meets
the other conditions of "regular" (MEGNO, and the excursion condition with the frozen linear
excursion, which the frozen worker does not compute for such a neighbour): block `energy_only`.

What a worker here never computes: a candidate radius, a score built on the twist, a comparison
with a prediction (first lock, section 8.2).
"""
from __future__ import annotations

import math
import time
import zlib

import p4_lib as PL  # noqa: F401  (paths; one thread per process; seal guard)

import numpy as np

MAX_BYTES_LINEAR_B = 6e9          # refuse a linear-excursion table above this size (two arrays of P* x n x 12 doubles)


# ---------------------------------------------------------------------------------------------
# preparation of one orbit: blind quantities only
# ---------------------------------------------------------------------------------------------
def prep_pilot(item):
    """The blind chain of experiments 114 and 131 for one record: the frozen label worker and the
    frozen preparation worker (run_regular_test.label_work, prep_work) through
    experiments/114_unseen_family/u_lib.prepare_blind, in a process in which the two functions
    that turn the twist into scores are replaced by stubs; then mu by label_v2.orbit_context.
    Kept: closure and refinement record, the labeller's verdict and margin, the twist STATUS, the
    reference orbit `orb` (state used, scales, steps per period), mu. No twist matrix, no score,
    no radius leaves this function."""
    import sys
    for p in (PL.DIR114,):
        if str(p) not in sys.path:
            sys.path.insert(0, str(p))
    import u_lib as U
    rec = item["rec"]
    out = {"id": rec["id"], "role": item.get("role"), "group": item.get("group"), "what_this_is": item.get("what_this_is")}
    t0 = time.process_time()
    try:
        if not U.stubs_active():
            raise RuntimeError("the score stubs are not active in this process")
        cfg, _ = U.frozen_config()
        p = U.prepare_blind(rec, cfg)
        if p.get("status") != "ok":
            raise RuntimeError("frozen preparation: " + str(p.get("error")))
        ref, lab, labp, orb = p["refine"], p["label_record"], p["label"], p["orb"]
        out.update({
            "closure_of_the_record": ref.get("closure_catalogue"), "closure_used": ref.get("closure_used"),
            "refine_attempted": ref.get("attempted"), "refine_accepted": ref.get("accepted"),
            "meets_closure_bound": ref.get("meets_bound"),
            "verdict": lab.get("verdict"), "margin": lab.get("margin"), "verdict_of_state_used": labp.get("verdict"),
            "twist_status": (p.get("twist") or {}).get("status"),
            "orb": orb, "mu": float(U.label_context(orb)["mu"]),
            "steps_per_period": orb["steps_per_period"], "samples_per_period": orb["samples_per_period"],
            "period": orb["period"]})
        if ref.get("meets_bound") is not True:
            raise RuntimeError("the state used does not close to the bound of the frozen preparation; the orbit is not used")
        out["status"] = "ok"
    except Exception as exc:  # noqa: BLE001
        out["status"] = "error"
        out["error"] = repr(exc)[:400]
        out.pop("orb", None)
    out["cpu_prep"] = time.process_time() - t0
    return PL.jsonable(out)


# ---------------------------------------------------------------------------------------------
# the second run: the frozen integration loop with output at more sample times
# ---------------------------------------------------------------------------------------------
def union_grid(period, chunk, s, n_b):
    """Output times of one chunk of the second run.
    grid_a: the frozen grid, formed exactly as rfi.neighbourhood.run_state forms it
            (period * arange(chunk * s + 1) / s).
    The n-per-period times i / n_b (i = 0 .. chunk * n_b) are added. A time of the second kind
    that coincides with a frozen grid time (i * s divisible by n_b) is not added again: the frozen
    value is used for it. Returns (union, index of each frozen time in the union, index of each
    n-per-period time in the union)."""
    grid_a = period * np.arange(chunk * s + 1) / s
    i_b = np.arange(chunk * n_b + 1)
    on_a = (i_b * s) % n_b == 0
    extra = period * i_b[~on_a] / n_b
    union = np.concatenate([grid_a, extra])
    order = np.argsort(union, kind="stable")
    union = union[order]
    if np.any(np.diff(union) <= 0.0):
        raise RuntimeError("the union of the two sample grids is not strictly increasing")
    pos = np.empty(len(order), dtype=int)
    pos[order] = np.arange(len(order))
    idx_a = pos[:len(grid_a)]
    idx_b = np.empty(len(i_b), dtype=int)
    idx_b[on_a] = idx_a[(i_b[on_a] * s) // n_b]
    idx_b[~on_a] = pos[len(grid_a):]
    return union, idx_a, idx_b, grid_a


def second_run(orb, x, cfg, n_b):
    """The neighbour run of rfi.neighbourhood.run_state again, with the pair distances kept at the
    n-per-period sample times as well. A COPY of the integration loop of the frozen function
    (state, tangent vector, close-approach events, escape test on the frozen grid, step limit,
    energy error and renormalisation of the tangent vector at every chunk end); the indicators
    (MEGNO, spectral lines) are not formed. Returns the quantities that the caller compares with
    the frozen record, and the two excursion series."""
    from rfi import neighbourhood as nb
    c = dict(nb.DEFAULT_CONFIG)
    c.update(cfg or {})
    dim, masses, period = orb["dim"], orb["masses"], orb["period"]
    ell, u = orb["ell"], orb["u"]
    n = nb.NB * dim
    s = int(c["samples_per_period"] or orb["samples_per_period"])
    npd, chunk = int(c["n_periods"]), int(c["chunk_periods"])
    prec = int(c["prec"])
    if prec:
        raise NotImplementedError("the second run is written for double precision")
    n_b = int(n_b)
    if n_b < 1:
        raise ValueError("n must be at least 1")
    g = nb.metric_diagonal(masses, dim, ell, u)
    d_close = c["close_factor"] * orb["d_min"]
    r_esc = c["escape_factor"] * orb["r_max"]
    x = np.asarray(x, dtype=float)
    rng = nb._rng(c["base_seed"], orb["id"], 987654321, int(c["tangent_seed"]), zlib.crc32(np.asarray(x).tobytes()))
    tangent = rng.standard_normal(2 * n) / np.sqrt(g)
    tangent = nb.tangent_projection(tangent, x, masses, dim, ell, u)
    tangent = tangent / nb.norm(tangent, g)
    e0 = nb.energy(x, masses, dim)
    ta = nb.tangent_integrator(dim, float(c["tol"]), prec)
    nb._set(ta, masses, d_close, x, tangent, prec)
    ugrid, idx_a, idx_b, grid_a = union_grid(period, chunk, s, n_b)
    max_steps = int(c["max_steps_factor"] * max(1, orb["steps_per_period"]) * chunk)
    rs_a, rs_b = [], []
    status, t_end = "completed", float(npd)
    e_err = 0.0
    e_hist = []
    steps = 0
    for ic in range(int(math.ceil(npd / chunk))):
        ev, st, arr_u, limit = nb._grid(ta, ugrid, prec, max_steps)
        steps += st
        if len(arr_u) == 0:
            status, t_end = "fail", ic * chunk
            break
        ka = int(np.searchsorted(idx_a, len(arr_u)))          # frozen grid times reached
        kb = int(np.searchsorted(idx_b, len(arr_u)))          # n-per-period times reached
        arr = arr_u[idx_a[:ka]]
        r = nb.pair_distances(arr[:, :n].reshape(-1, nb.NB, dim))
        r_b = nb.pair_distances(arr_u[idx_b[:kb], :n].reshape(-1, nb.NB, dim))
        iesc = nb._escape_time_index(arr, masses, dim, r_esc)
        complete = ev is None and not limit and len(arr) == len(grid_a)
        if iesc >= 0:
            status, t_end = "escape", ic * chunk + iesc / s
            rs_a.append(r[:iesc])
            rs_b.append(r_b[:int(np.searchsorted(idx_b[:kb], idx_a[iesc]))])   # the samples before the escape time
            break
        if not complete:
            status = "close" if ev is not None else ("steplimit" if limit else "fail")
            t_end = ic * chunk + float(ta.time) / period
            rs_a.append(r)
            rs_b.append(r_b)
            break
        rs_a.append(r[:-1])
        rs_b.append(r_b[:-1])
        xe = np.array([float(a) for a in ta.state[:2 * n]])
        e_err = max(e_err, abs(nb.energy(xe, masses, dim) - e0) / abs(e0))
        e_hist.append(e_err)
        de = np.array([float(a) for a in ta.state[2 * n:]])
        nrm = nb.norm(de, g)
        ta.state[2 * n:] = de / nrm
    rs_a = np.concatenate(rs_a) if rs_a else np.zeros((0, 3))
    rs_b = np.concatenate(rs_b) if rs_b else np.zeros((0, 3))
    stride = max(1, s // 16)
    curve = nb.reference_shape_curve(orb)
    exc_a = np.maximum.accumulate(nb.shape_excursion(rs_a[::stride] / ell, curve)) if len(rs_a) else np.zeros(1)
    exc_b = np.maximum.accumulate(nb.shape_excursion(rs_b / ell, curve)) if len(rs_b) else np.zeros(1)
    hz = {}
    for nh in c["horizons"]:
        nh = int(nh)
        if nh > npd:
            continue
        m = nh * s
        if len(rs_a) < m:
            hz[str(nh)] = {"alive": False}
            continue
        if len(rs_b) < nh * n_b:
            raise RuntimeError("the second run holds fewer n-per-period samples than the horizon needs")
        hz[str(nh)] = {"alive": True, "excursion_16_per_period": float(exc_a[(m - 1) // stride]),
                       "excursion_n_per_period": float(exc_b[nh * n_b - 1]),
                       "energy_err": float(e_hist[min(len(e_hist), int(math.ceil(nh / chunk))) - 1]) if e_hist else 0.0}
    return {"status": status, "t_end": float(t_end), "steps": int(steps), "energy_err": float(e_err), "horizons": hz,
            "samples_per_period_frozen": s, "union_grid_points_per_chunk": int(len(ugrid))}


def equals_first_run(rec, second):
    """True when the second run reproduced the frozen record: status, end time, number of steps,
    largest energy error, which horizons were reached, and at every reached horizon the excursion
    at 16 samples per period and the energy error, all exactly equal. Returns (bool, list of the
    fields that differ)."""
    diff = []
    for k in ("status", "t_end", "steps", "energy_err"):
        if rec.get(k) != second.get(k):
            diff.append(k)
    for key, h2 in second["horizons"].items():
        h1 = (rec.get("horizons") or {}).get(key)
        if h1 is None or bool(h1.get("alive")) != bool(h2.get("alive")):
            diff.append(f"horizons[{key}].alive")
            continue
        if h2["alive"]:
            if h1.get("excursion") != h2["excursion_16_per_period"]:
                diff.append(f"horizons[{key}].excursion")
            if h1.get("energy_err") != h2["energy_err"]:
                diff.append(f"horizons[{key}].energy_err")
    return (not diff), diff


# ---------------------------------------------------------------------------------------------
# the linear excursion at n samples per period
# ---------------------------------------------------------------------------------------------
def linear_excursion_n(orb, x, phase, spans, n_b):
    """`label_v2.linear_excursion` with n_b equally spaced sample times per period in place of the
    16 of the frozen function. A COPY of the frozen function and of `label_v2.reduced_monodromy`,
    with one change: the sample fractions are arange(n_b) / n_b. With n_b = 16 the fractions are
    those of the frozen function (j / 16) and every operation is the frozen one. Returns
    {P: L_P} for the spans P (whole numbers of periods)."""
    import label_v2 as V2
    from rfi import dynamics as dyn
    from rfi import neighbourhood as nb
    if int(orb["dim"]) != 2:
        raise NotImplementedError("label_v2 is written for planar orbits")
    spans = sorted(int(p) for p in spans)
    if not spans or spans[0] < 1:
        raise ValueError("spans must be whole numbers of periods, at least 1")
    n_b = int(n_b)
    if 2.0 * spans[-1] * n_b * 12 * 8 > MAX_BYTES_LINEAR_B:
        raise MemoryError(f"linear excursion at {n_b} samples per period over {spans[-1]} periods is above the size limit")
    masses = np.asarray(orb["masses"], float)
    xb = nb.base_point(orb, float(phase))
    frac = np.arange(n_b) / n_b
    X, Phi = V2._variational_grid(xb, masses, orb["period"] * np.concatenate([frac, [1.0]]))
    g = nb.metric_diagonal(masses, 2, orb["ell"], orb["u"])
    B = nb.normal_basis(xb, masses, 2, orb["ell"], orb["u"])
    theta = float(orb.get("relative_rotation") or 0.0)
    Mred = B.T @ (g[:, None] * (dyn.rotation_matrix(-theta, 2) @ Phi[-1] @ B))
    X, Phi = X[:-1], Phi[:-1]
    n_max, m = spans[-1], len(X)
    c = np.empty((n_max, B.shape[1]))
    c[0] = B.T @ (g * (np.asarray(x, float) - xb))
    with np.errstate(over="ignore", invalid="ignore"):
        for k in range(1, n_max):
            c[k] = Mred @ c[k - 1]
        c = np.nan_to_num(np.clip(c, -1e150, 1e150), nan=1e150)
        pts = X[None, :, :] + np.einsum("jab,nb->nja", Phi @ B, c)
        shape = nb.pair_distances(pts[..., :6].reshape(n_max, m, 3, 2)) / orb["ell"]
        shape = np.nan_to_num(shape, nan=1e150, posinf=1e150)
    del pts
    exc = nb.shape_excursion(shape.reshape(-1, 3), nb.reference_shape_curve(orb)).reshape(n_max, m)
    run = np.maximum.accumulate(exc.max(axis=1))
    return {p: float(run[p - 1]) for p in spans}


# ---------------------------------------------------------------------------------------------
# label B and the block for gate criterion d
# ---------------------------------------------------------------------------------------------
def label_b_block(job, rec, n_b):
    """The block `label_b` of a pilot record: label B at every horizon of the job."""
    import label_v2 as V2
    from rfi import neighbourhood as nb
    orb, cfg, mu = job["orb"], job["cfg"], float(job["mu"])
    hs = [int(h) for h in cfg["horizons"]]
    base = {str(h): V2.base_label(rec, h) for h in hs}
    out = {"n": int(n_b), "samples_per_period_of_label_a": PL.SAMPLES_A,
           "revolutions_per_period": (job.get("pilot") or {}).get("revolutions_per_period")}
    need = [h for h in hs if base[str(h)] == "regular"]
    if not need:
        out.update({"second_run": False, "second_run_equals_first": None,
                    "why_no_second_run": "conditions 1 to 3 of the label do not all hold at any horizon: the label word "
                                         "reads no excursion, and label B equals label A by definition",
                    "labels": dict(base), "cpu_label_b": 0.0})
        return out
    t0 = time.process_time()
    x, info = nb.sample_neighbour(orb, job["rho"], job["rho_index"], job["k"], int(cfg["base_seed"]), cfg["phase_mode"])
    if info["phase"] != rec.get("phase"):
        raise RuntimeError(f"the neighbour is not drawn again: phase {info['phase']} != {rec.get('phase')}")
    sec = second_run(orb, x, cfg, n_b)
    t1 = time.process_time()
    same, diff = equals_first_run(rec, sec)
    out.update({"second_run": True, "second_run_equals_first": bool(same), "fields_that_differ": diff,
                "union_grid_points_per_chunk": sec["union_grid_points_per_chunk"], "cpu_second_run": t1 - t0})
    if not same:
        out.update({"labels": {}, "cpu_label_b": time.process_time() - t0,
                    "why_no_label_b": "the second run did not reproduce the frozen record"})
        return out
    spans = {h: V2.span_periods(mu, h, V2.G_GROWTH) for h in need}
    lin = linear_excursion_n(orb, x, info["phase"], set(spans.values()), n_b)
    labels, detail = dict(base), {}
    for h in need:
        exc_b, lin_b = sec["horizons"][str(h)]["excursion_n_per_period"], lin[spans[h]]
        near = bool(exc_b <= V2.C_LINEAR * lin_b)
        labels[str(h)] = "regular_near" if near else "regular_not_near"
        detail[str(h)] = {"excursion": exc_b, "linear_span": spans[h], "linear_excursion": lin_b, "near": near}
    out.update({"labels": labels, "horizons": detail, "cpu_linear_b": time.process_time() - t1,
                "cpu_label_b": time.process_time() - t0})
    return out


def energy_only_block(job, rec):
    """For gate criterion d (LOGBOOK.md entry 26, decision 4): at every horizon at which the
    neighbour reached the horizon with a relative energy error above the label's limit, whether it
    meets the other conditions of "regular" (MEGNO finite and at most 3; excursion at most 3 times
    the linear excursion). The linear excursion is that of the frozen `label_v2.neighbour_linear`;
    the frozen worker does not store it for such a neighbour, so it is computed here and kept in
    this block (the frozen field `linear` is left as it came). Returns {} when no horizon is of
    this kind."""
    import label_v2 as V2
    orb, cfg, mu = job["orb"], job["cfg"], float(job["mu"])
    out = {}
    for h in [int(x) for x in cfg["horizons"]]:
        if V2.base_label(rec, h) != "unreliable":
            continue
        hz = rec["horizons"][str(h)]
        megno = hz.get("megno")
        megno_ok = bool(isinstance(megno, (int, float)) and math.isfinite(megno) and megno <= V2.MEGNO_MAX)
        row = {"energy_err": hz.get("energy_err"), "megno_ok": megno_ok, "near": None,
               "meets_every_other_condition_of_regular": False}
        if megno_ok:
            lin = V2.neighbour_linear(orb, rec, int(cfg["base_seed"]), [h], mu)[str(h)]
            near = bool(hz["excursion"] <= V2.C_LINEAR * float(lin["excursion"]))
            row.update({"linear_span": lin["span"], "linear_excursion": lin["excursion"], "near": near,
                        "meets_every_other_condition_of_regular": near})
        out[str(h)] = row
    return out


# ---------------------------------------------------------------------------------------------
# one neighbour of a pilot
# ---------------------------------------------------------------------------------------------
FROZEN_JOB_KEYS = ("id", "orb", "rho", "rho_index", "k", "cfg", "mu")


def neighbour_pilot(job):
    """job: a job of rfi.neighbourhood.make_jobs with the key "mu" (as round 3 gives it to its
    worker) and the key "pilot": {"family", "role", "label_b_n" (None: no label B),
    "revolutions_per_period", "what_this_is"}.

    1. The frozen worker r3_workers.neighbour_work on the frozen keys of the job; its record is
       kept as it comes.
    2. Added to the record, each under a key of its own: label_a and base_label per horizon;
       label_b (when asked for); energy_only (gate criterion d); end_reason, relative_energy_error
       and cpu_seconds (copies under plain names); the words of the mode."""
    import label_v2 as V2
    import r3_workers as W
    t_cpu = time.process_time()
    frozen_job = {k: job[k] for k in FROZEN_JOB_KEYS}
    res = W.neighbour_work(frozen_job)
    pilot = job.get("pilot") or {}
    cpu_frozen = time.process_time() - t_cpu
    hs = [int(h) for h in job["cfg"]["horizons"]]
    mu = float(job["mu"])
    add = {"family": pilot.get("family"), "role": pilot.get("role"), "mu": mu,
           "end_reason": res.get("status"), "relative_energy_error": res.get("energy_err")}
    if res.get("status") != "error":
        add["base_label"] = {str(h): V2.base_label(res, h) for h in hs}
        add["label_a"] = {str(h): PL.label_a(res, mu, h) for h in hs}
        try:
            eo = energy_only_block(job, res)
            if eo:
                add["energy_only"] = eo
        except Exception as exc:  # noqa: BLE001
            add["energy_only_error"] = repr(exc)[:300]
        if pilot.get("label_b_n"):
            try:
                add["label_b"] = label_b_block(job, res, int(pilot["label_b_n"]))
            except Exception as exc:  # noqa: BLE001
                add["label_b"] = {"n": int(pilot["label_b_n"]), "labels": {}, "error": repr(exc)[:300]}
    add["cpu_frozen_worker"] = cpu_frozen
    add["cpu_seconds"] = time.process_time() - t_cpu
    add["what_this_is"] = pilot.get("what_this_is")
    clash = [k for k in add if k in res]
    if clash:
        raise RuntimeError(f"the pilot worker would overwrite fields of the frozen record: {clash}")
    res.update(add)
    return PL.jsonable(res)


def frozen_only(job):
    """The frozen worker alone, for the identity test: r3_workers.neighbour_work on the frozen
    keys of the job, nothing added."""
    import r3_workers as W
    return W.neighbour_work({k: job[k] for k in FROZEN_JOB_KEYS})


#: fields of a record that hold a run time; they are left out when two records are compared
TIMING_KEYS = ("cpu_integrate", "cpu_indicators", "cpu_linear", "wall_seconds", "cpu_total")
#: fields that the pilot worker adds to the frozen record
ADDED_KEYS = ("family", "role", "mu", "end_reason", "relative_energy_error", "base_label", "label_a", "energy_only",
              "energy_only_error", "label_b", "cpu_frozen_worker", "cpu_seconds", "what_this_is")


def frozen_part(rec):
    """The record as the frozen worker wrote it: the pilot record without the added fields and
    without run times."""
    return {k: v for k, v in rec.items() if k not in ADDED_KEYS and k not in TIMING_KEYS}
