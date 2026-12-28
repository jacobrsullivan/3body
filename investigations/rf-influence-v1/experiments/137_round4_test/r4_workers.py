"""Experiment 137: worker functions (one call per orbit or per neighbour) of the round-4 stages.

STATUS ON 27 DECEMBER 2026: DEVELOPMENT PHASE of round 4. Nothing here is frozen. Run on
development orbits only.

Frozen code that is called unchanged
    run_regular_test.label_work, prep_work    labeller A at rung 0; closure, refinement, label of
                                              the state used, twist, scales (experiment 080)
    r3_workers.neighbour_work                 the frozen neighbour run of rfi.neighbourhood plus
                                              the linear excursion that label v2 needs; called on
                                              the frozen keys of the job, as the pilot worker
                                              experiments/133_round4_pilot/p4_worker.py calls it
    r3_predict.primitive, scope_flags,        K and m by the three calculations of round 3, the
    level_shift_at                            scope condition of PROTOCOL_ROUND3.md section 4, the
                                              median level shift at the rung nearest a radius
    label_v2.orbit_context, base_label,       the largest multiplier modulus mu; the label
    neighbour_linear
    r4_rule.predict(orb, twist, K, m)         both registered forms, seed 1 and seed 2
What is written here
    prep_work         the frozen preparation row plus `given`, `closed_by_preparation`,
                      `closure_generated`, for N2 `hierarchy`, and `close_pair` where a set asks
    predict_work      one row of predict.jsonl
    neighbour_work    the frozen worker on the frozen keys
    run_state_no_spectra, long_work
                      the long runs of the horizon part: a COPY of the frozen
                      rfi.neighbourhood.run_state (src/rfi/neighbourhood.py, lines 711 to 823 on
                      27 December 2026) with ONE change: the block that extracts spectral lines at
                      every horizon (frequency_drift; fields fa, fb, aa, ab, ok, drift, and with
                      them lead_a, lead_b) is left out. Label v2 reads none of those fields. The
                      integration, the chunks, the stop conditions, MEGNO, the excursion and the
                      energy error are the frozen code line for line and call the frozen helper
                      functions (lock section 7, "Runs (TF 5)"). The copy was first made for the
                      long development run of experiment 130 (horizon/hz_run.py).

Every worker refuses an id of a round-4 list unless the freeze holds for the manifest checksum
that the job carries (r4_lib.worker_guard).
"""
from __future__ import annotations

import math
import time

import r4_lib as RL

FROZEN_JOB_KEYS = ("id", "orb", "rho", "rho_index", "k", "cfg", "mu")
#: fields of a neighbour record that hold a run time; left out when two records are compared
TIMING_KEYS = ("cpu_integrate", "cpu_indicators", "cpu_linear", "wall_seconds", "cpu_total")
#: fields of a horizon block that the frozen run adds from its block of spectral lines
SPECTRAL_KEYS = ("fa", "fb", "aa", "ab", "ok", "drift", "lead_a", "lead_b")
#: radius columns of the library that are 0 for a linearly unstable orbit ("not regular at every distance")
RADIUS_COLUMNS = ("P_R", "P_V", "rho_geo", "rho_res", "rho_S2", "P_R_cloud2", "P_V_cloud2", "rho_geo_cloud2", "rho_res_cloud2")
#: keys of r4_rule.predict that are run times (kept in predict.jsonl, never in predictions.csv)
LIBRARY_CPU_KEYS = ("cpu_phase_data", "cpu_projector_and_hull", "cpu_cloud", "cpu_cloud2", "cpu_total")
_SHA = {}


def _library_sha():
    if "lib" not in _SHA:
        _SHA["lib"] = RL.sha256(RL.ROOT / RL.RULE_LIBRARY)
    return _SHA["lib"]


# ---------------------------------------------------------------------------------------------
# stage 1
# ---------------------------------------------------------------------------------------------
def label_work(item):
    """Labeller A at rung 0 for the stored record (frozen worker)."""
    import run_regular_test as rrt
    RL.worker_guard(item["id"], item.get("manifest_sha256"))
    return rrt.label_work({"id": item["id"], "rec": item["rec"], "cfg": item["cfg"]})


def close_pair_of(rec):
    """The pair with the smallest largest separation over one period: key `close_pair` of
    experiments/131_round4_families/r4f_lib.describe ("12", "13" or "23"), on the stored record."""
    import sys
    if str(RL.DIR131) not in sys.path:
        sys.path.insert(0, str(RL.DIR131))
    import r4f_lib as F
    state = F.dyn.flatten(rec["q0"], rec["v0"])
    return F.describe(state, rec["masses"], float(rec["period"]), float(rec["relative_rotation"]))["close_pair"]


def hierarchy_of(rec):
    """The N2 criterion "hierarchical member" (experiments/131_round4_families/n2_hierarchy.py,
    lock section 4.4) on the stored record."""
    import sys
    if str(RL.DIR131) not in sys.path:
        sys.path.insert(0, str(RL.DIR131))
    import n2_hierarchy as H
    return H.hierarchy(rec)


def prep_work(item):
    """The frozen preparation worker; the row is kept as it comes. Added: `given` (the labels of
    the record), `closed_by_preparation`, `closure_generated`; with item["hierarchy"] = "rule"
    the hierarchy flag of the N2 rule, with a dict (rehearsal stand-in) that dict; with
    item["close_pair"] true the closest pair."""
    import run_regular_test as rrt
    from rfi import normal_form as nf
    RL.worker_guard(item["id"], item.get("manifest_sha256"))
    out = rrt.prep_work({"id": item["id"], "rec": item["rec"], "cfg": item["cfg"], "S_bin": item["S_bin"]})
    out["given"] = item.get("given")
    out["closed_by_preparation"] = bool(item.get("closed_by_preparation"))
    out["closure_generated"] = item.get("closure_generated")
    if out.get("status") == "ok":
        t0 = time.process_time()
        try:
            if item.get("hierarchy") == "rule":
                out["hierarchy"] = hierarchy_of(item["rec"])
            elif isinstance(item.get("hierarchy"), dict):
                out["hierarchy"] = dict(item["hierarchy"])
            if item.get("close_pair"):
                out["close_pair"] = close_pair_of(item["rec"])
        except Exception as exc:  # noqa: BLE001
            out["status"] = "error"
            out["error"] = "hierarchy flag or closest pair: " + repr(exc)[:300]
        out["cpu_hierarchy_and_close_pair"] = time.process_time() - t0
    return nf.jsonable(out)


def band_of(value, edges, levels):
    """The level of a banded stratum (config key `strata`).
        one level more than edges   below the lowest edge, between the edges, from the top edge on;
                                    a value equal to an edge goes to the band above it
        as many levels as edges     the bands between the edges with both ends included (the
                                    earliest that holds the value), and the last level for a value
                                    in none of them (K: "0.08 to 0.12" against "the rest", as round 3)
        one level fewer than edges  the bands [a, b) between the edges; the top band also holds
                                    its upper edge; None outside (round 3: r3_sets.band_of)"""
    v = float(value)
    e = [float(x) for x in edges]
    if len(levels) == len(e) + 1:
        return levels[sum(1 for x in e if v >= x)]
    if len(levels) == len(e):
        for i in range(len(e) - 1):
            if e[i] <= v <= e[i + 1]:
                return levels[i]
        return levels[-1]
    if len(levels) == len(e) - 1:
        for i in range(len(e) - 1):
            if e[i] <= v < e[i + 1] or (i == len(e) - 2 and v == e[i + 1]):
                return levels[i]
        return None
    raise ValueError("a stratum needs one level more than, as many levels as, or one level fewer than its edges")


def family_columns(sc, prep_row):
    """The family columns of one orbit (INTERFACE.md 5.1): the labels of the record under the
    names of labels.columns, the strata of the config, and for N2 the hierarchy columns."""
    given = prep_row.get("given") or {}
    lab = sc["labels"]
    out = {}
    for col, key in zip(lab["columns"], lab["given_keys"]):
        out[col] = given.get(key)
    for name, st in (sc.get("strata") or {}).items():
        if name == "closest_pair":
            out[name] = prep_row.get("close_pair")
            continue
        v = out.get(st.get("column"))
        if "edges" in st:
            if v is None:
                out[name] = None
                continue
            v = abs(float(v)) if st.get("transform") == "abs" else float(v)
            out[name] = band_of(v, st["edges"], st["levels"])
        elif st.get("levels") == ["negative", "positive"]:
            out[name] = None if v is None else ("negative" if float(v) < 0 else "positive")
        # a stratum that is the column itself (N3: resonance) adds nothing
    if sc.get("hierarchy"):
        h = prep_row.get("hierarchy") or {}
        for col in ("hierarchical", "h_min_outer_over_inner", "near_threshold", "light_pair_turns_in_rotating_frame"):
            v = h.get(col)
            out[col] = int(v) if isinstance(v, bool) else v
    return out


def turns_band(turns_min, min_turns, edge):
    """"20 to 40" or "more than 40" (2,000 x min(omega_j, 1 - omega_j), the smaller j); None below
    the 20 turns of the scope. A value equal to the edge is in the lower band."""
    if turns_min is None or turns_min < float(min_turns):
        return None
    return ("%g to %g" % (float(min_turns), float(edge))) if turns_min <= float(edge) else ("more than %g" % float(edge))


def predict_work(item):
    """One row of predict.jsonl. item: id, set, prep (the row of prep.jsonl, status ok),
    label_record (the row of labels.jsonl: labeller A on the stored record), draw_index, n_periods, mid, scope (numbers), sc (the set of the config), ladder,
    level_shift ({"n_neighbours", "base_seed", "phase_mode", "threshold"}), turns_band_edge.
    Nothing of a neighbour run is read. An error raised by the prediction code gives a row with
    status "error": the candidate then goes to the group "prediction failed"."""
    import label_v2 as V2
    import r3_predict as P3
    import r4_rule as R
    t_all = time.process_time()
    p = item["prep"]
    orb = p["orb"]
    row = {"id": item["id"], "set": item["set"], "orbit_id": item["id"], "draw_index": int(item["draw_index"]),
           "n_periods": int(item["n_periods"]), "mid": int(item["mid"]),
           "closed_by_preparation": int(bool(p.get("closed_by_preparation"))), "closure_generated": p.get("closure_generated")}
    try:
        RL.worker_guard(item["id"], item.get("manifest_sha256"))
        # The verdict is that of the state that the neighbour runs use: the label that the frozen
        # preparation computes for that state (PROTOCOL_ROUND3.md section 4, condition 1, which lock
        # section 3.2 keeps unchanged). The label of the stored record (labels.jsonl) is carried
        # beside it; the two can differ only where the preparation refined the state.
        lab = p.get("label") or {}
        rec_lab = item.get("label_record") or {}
        verdict = lab.get("verdict") if lab.get("verdict") in ("stable", "unstable", "undecided") else None
        tw = p.get("twist") or {}
        twist_ok = tw.get("status") == "ok"
        stable = None if verdict in (None, "undecided") else (verdict == "stable")
        row.update({"closure_used": (p.get("refine") or {}).get("closure_used"),
                    "refine_accepted": int(bool((p.get("refine") or {}).get("accepted"))),
                    "verdict": verdict, "linearly_stable": None if stable is None else int(stable),
                    "margin_state_used": lab.get("margin"), "twist_status": tw.get("status"),
                    "verdict_record": rec_lab.get("verdict"), "margin_record": rec_lab.get("margin"),
                    "verdict_record_differs": None if not rec_lab else int(rec_lab.get("verdict") != verdict),
                    "m1": orb["masses"][0], "m2": orb["masses"][1], "m3": orb["masses"][2],
                    "T": orb["period"], "relative_rotation": orb["relative_rotation"],
                    "steps_per_period": orb["steps_per_period"]})
        t0 = time.process_time()
        row["mu"] = float(V2.orbit_context(orb)["mu"])
        row["cpu_mu"] = time.process_time() - t0
        omega = K = m = readings = None
        sigma = None
        if twist_ok:
            omega = [float(x) for x in tw["omega"]]
            sigma = [int(s) for s in tw["sigma"]]
            tau = tw["tau"]
            row.update({"omega_1": omega[0], "omega_2": omega[1], "sigma_1": sigma[0], "sigma_2": sigma[1],
                        "tau_11": float(tau[0][0]), "tau_12": float(tau[0][1]), "tau_21": float(tau[1][0]),
                        "tau_22": float(tau[1][1]), "action_unit": float(tw["action_unit"]),
                        "krein_signs": "equal" if sigma[0] == sigma[1] else "opposite"})
            t0 = time.process_time()
            pr = P3.primitive(orb, omega)           # the three calculations of K and m of round 3
            row["cpu_primitive"] = time.process_time() - t0
            row.update(pr)
            if pr["km_agree"]:
                K, m = pr["K"], (pr["m_1"], pr["m_2"])
            else:
                readings = [(pr["K_A"], (pr["m1_A"], pr["m2_A"])), (pr["K_C"], (pr["m1_C"], pr["m2_C"]))]
                if pr["m1_B"] is not None and pr["m2_B"] is not None:
                    readings.append((pr["K_B"], (pr["m1_B"], pr["m2_B"])))
        row.update(P3.scope_flags(stable, twist_ok, omega, K, m, item["n_periods"], item.get("scope"), readings))
        row["turns_band"] = turns_band(row.get("turns_min"), (item.get("scope") or {}).get("min_turns_in_horizon", 20),
                                       item.get("turns_band_edge", 40))
        # ---- the prediction
        if stable is None:
            row.update(prediction_kind="abstain", abstain_reason="no decided verdict")
        elif not stable:
            for k in RADIUS_COLUMNS:
                row[k] = 0.0                # "not regular" at every distance
            row.update(prediction_kind="not_regular", abstain_reason="")
        elif not twist_ok:
            row.update(prediction_kind="abstain", abstain_reason=f"twist status {tw.get('status')}")
        else:
            t0 = time.process_time()
            twist_in = {k: tw[k] for k in RL.TWIST_INPUT_KEYS}
            # K is handed in as None when the three calculations disagree (rule text, case 3)
            res = R.predict(orb, twist_in, K, None if K is None else list(m))
            row["cpu_library"] = time.process_time() - t0
            for k, v in res.items():
                if k in ("status", "K", "m_1", "m_2"):
                    continue
                row[("cpu_library_" + k[4:]) if k in LIBRARY_CPU_KEYS else k] = v
            row["prediction_kind"] = res["status"]
            row["library_sha256"] = _library_sha()
            got2 = all(RL.finite(res.get(k)) for k in ("P_R_cloud2", "P_V_cloud2"))
            row["cloud2_missing"] = int(res["status"] == "radius" and not got2)
            ls = item.get("level_shift")
            if ls and res["status"] == "radius":
                t0 = time.process_time()
                done = {}
                for form in ("R", "V"):
                    rad = res.get("P_" + form)
                    got = None
                    if RL.finite(rad) and rad > 0:
                        j = min(range(len(item["ladder"])), key=lambda i: (abs(math.log(item["ladder"][i] / rad)), i))
                        if j not in done:
                            done[j] = P3.level_shift_at(orb, rad, item["ladder"], ls["n_neighbours"], ls["base_seed"],
                                                        ls.get("phase_mode", "uniform"))
                        got = done[j]
                    row["level_shift_median_" + form] = None if got is None else got["median"]
                    row["level_shift_rung_" + form] = None if got is None else got["rung"]
                    row["level_shift_rung_index_" + form] = None if got is None else got["rung_index"]
                    row["large_displacement_" + form] = None if got is None else int(got["median"] > float(ls["threshold"]))
                row["cpu_level_shift"] = time.process_time() - t0
        row.update(family_columns(item["sc"], p))
        row["status"] = "ok"
    except Exception as exc:  # noqa: BLE001
        row["status"] = "error"
        row["error"] = repr(exc)[:400]
    row["cpu_predict"] = time.process_time() - t_all
    return RL.jsonable(row)


# ---------------------------------------------------------------------------------------------
# neighbour runs
# ---------------------------------------------------------------------------------------------
def neighbour_work(job):
    """The frozen worker of round 3 on the frozen keys of the job; its record is kept as it comes."""
    import r3_workers as W3
    try:
        RL.worker_guard(job["id"], job.get("manifest_sha256"))
    except RuntimeError as exc:
        return {"id": job["id"], "orbit": job["orb"]["id"], "rho": job["rho"], "rho_index": job["rho_index"], "k": job["k"],
                "status": "error", "error": str(exc), "horizons": {}}
    return W3.neighbour_work({k: job[k] for k in FROZEN_JOB_KEYS})


def run_state_no_spectra(orb, x, cfg=None, tangent=None):
    """Copy of rfi.neighbourhood.run_state without the block of spectral lines (see module text)."""
    import zlib

    import numpy as np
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
        raise NotImplementedError("the copy is for double precision only")
    g = nb.metric_diagonal(masses, dim, ell, u)
    d_close = c["close_factor"] * orb["d_min"]
    r_esc = c["escape_factor"] * orb["r_max"]
    x = np.asarray(x, dtype=float)
    if tangent is None:
        rng = nb._rng(c["base_seed"], orb["id"], 987654321, int(c["tangent_seed"]),
                      zlib.crc32(np.asarray(x).tobytes()))
        tangent = rng.standard_normal(2 * n) / np.sqrt(g)
    tangent = nb.tangent_projection(tangent, x, masses, dim, ell, u)
    tangent = tangent / nb.norm(tangent, g)
    e0 = nb.energy(x, masses, dim)
    l0 = nb.angular_momentum(x, masses, dim)
    ta = nb.tangent_integrator(dim, float(c["tol"]), prec)
    nb._set(ta, masses, d_close, x, tangent, prec)
    grid = period * np.arange(chunk * s + 1) / s
    max_steps = int(c["max_steps_factor"] * max(1, orb["steps_per_period"]) * chunk)
    rs, lams = [], []
    logacc = 0.0
    status, t_end, ev_pair = "completed", float(npd), None
    e_err = l_err = 0.0
    e_hist = []
    steps = 0
    r_lo, r_hi = np.inf, 0.0
    t_cpu = time.process_time()
    for ic in range(int(math.ceil(npd / chunk))):
        ev, st, arr, limit = nb._grid(ta, grid, prec, max_steps)
        steps += st
        if len(arr) == 0:
            status, t_end = "fail", ic * chunk
            break
        r = nb.pair_distances(arr[:, :n].reshape(-1, nb.NB, dim))
        lam = logacc + 0.5 * np.log(np.sum(g[None, :] * arr[:, 2 * n:] ** 2, axis=1))
        iesc = nb._escape_time_index(arr, masses, dim, r_esc)
        r_lo, r_hi = min(r_lo, float(r.min())), max(r_hi, float(r.max()))
        complete = ev is None and not limit and len(arr) == len(grid)
        if iesc >= 0:
            status, t_end = "escape", ic * chunk + iesc / s
            rs.append(r[:iesc])
            lams.append(lam[:iesc])
            break
        if not complete:
            status = "close" if ev is not None else ("steplimit" if limit else "fail")
            ev_pair = ev
            if ev is not None:
                r_lo = min(r_lo, d_close)
            t_end = ic * chunk + float(ta.time) / period
            rs.append(r)
            lams.append(lam)
            break
        rs.append(r[:-1])
        lams.append(lam[:-1])
        xe = np.array([float(a) for a in ta.state[:2 * n]])
        e_err = max(e_err, abs(nb.energy(xe, masses, dim) - e0) / abs(e0))
        e_hist.append(e_err)
        l_err = max(l_err, float(np.max(np.abs(nb.angular_momentum(xe, masses, dim) - l0))))
        de = np.array([float(a) for a in ta.state[2 * n:]])
        nrm = nb.norm(de, g)
        logacc += math.log(nrm)
        ta.state[2 * n:] = de / nrm
    cpu_int = time.process_time() - t_cpu
    rs = np.concatenate(rs) if rs else np.zeros((0, 3))
    lams = np.concatenate(lams) if lams else np.zeros(0)
    t_cpu = time.process_time()
    hz = {}
    _, ybar = nb.megno_from_lognorm(lams, 1.0 / s) if len(lams) > 1 else (None, np.zeros(1))
    stride = max(1, s // 16)
    exc = (np.maximum.accumulate(nb.shape_excursion(rs[::stride] / ell, nb.reference_shape_curve(orb)))
           if len(rs) else np.zeros(1))
    for nh in c["horizons"]:
        nh = int(nh)
        if nh > npd:
            continue
        m = nh * s
        if len(rs) < m:
            hz[str(nh)] = {"alive": False}
            continue
        hz[str(nh)] = {"alive": True, "megno": float(ybar[m - 1]), "lnd": float(lams[m - 1]),
                       "megno_half": float(ybar[m // 2 - 1]), "excursion": float(exc[(m - 1) // stride]),
                       "energy_err": float(e_hist[min(len(e_hist), int(math.ceil(nh / chunk))) - 1]) if e_hist else 0.0}
    return {
        "status": status, "t_end": float(t_end), "event_pair": ev_pair, "energy_err": float(e_err),
        "angmom_err": float(l_err), "r_min_over_dmin": float(r_lo / orb["d_min"]),
        "r_max_over_rmax": float(r_hi / orb["r_max"]), "steps": int(steps), "cpu_integrate": cpu_int,
        "cpu_indicators": time.process_time() - t_cpu, "samples_per_period": s, "horizons": hz,
        "tol": float(c["tol"]), "prec": prec, "excursion_end": float(exc[-1]),
        "excursion_first_period": float(exc[min(len(exc) - 1, (s - 1) // stride)]),
    }


def long_work(job):
    """One long run of the horizon part. job: a job of rfi.neighbourhood.make_jobs (the seed,
    rung number and draw index of the main run: the same starting state) with the key "mu". The
    neighbour is drawn with the frozen sampler, run by `run_state_no_spectra`, and gets the
    linear excursion of label v2 at every horizon at which the label needs it (as
    r3_workers.neighbour_work does for the main runs). The record has the keys of a main record
    without the fields of the block of spectral lines."""
    import label_v2 as V2
    from rfi import neighbourhood as nb
    t_wall, t_cpu = time.time(), time.process_time()
    orb, c = job["orb"], dict(nb.DEFAULT_CONFIG)
    c.update(job.get("cfg") or {})
    try:
        RL.worker_guard(job["id"], job.get("manifest_sha256"))
        x, info = nb.sample_neighbour(orb, job["rho"], job["rho_index"], job["k"], c["base_seed"], c["phase_mode"])
        out = run_state_no_spectra(orb, x, c)
        out.update(info)
    except Exception as exc:  # noqa: BLE001
        out = {"status": "error", "error": repr(exc)[:300], "horizons": {}}
    out.update({"id": job["id"], "orbit": orb["id"], "rho": job["rho"], "rho_index": job["rho_index"], "k": job["k"]})
    if out["status"] != "error":
        t_lin = time.process_time()
        try:
            need = [int(h) for h in c["horizons"] if V2.base_label(out, h) == "regular"]
            out["linear"] = V2.neighbour_linear(orb, out, int(c["base_seed"]), need, float(job["mu"])) if need else {}
        except Exception as exc:  # noqa: BLE001
            out["linear"] = {}
            out["linear_error"] = repr(exc)[:300]
        out["cpu_linear"] = time.process_time() - t_lin
    out["wall_seconds"] = time.time() - t_wall
    out["cpu_total"] = time.process_time() - t_cpu
    return out


def without_timing(rec, also=()):
    """A neighbour record without its run times (and without `also`), for comparisons."""
    return {k: v for k, v in rec.items() if k not in TIMING_KEYS and k not in also}


def without_spectra(rec):
    """A record of the frozen worker without the fields of its block of spectral lines."""
    out = dict(rec)
    out["horizons"] = {h: {k: v for k, v in b.items() if k not in SPECTRAL_KEYS} for h, b in (rec.get("horizons") or {}).items()}
    return out
