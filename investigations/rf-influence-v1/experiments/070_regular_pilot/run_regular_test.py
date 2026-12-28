"""Experiment 070: the campaign's main test (H-regular, H-graded) on one family of orbits.

    .env/bin/python experiments/070_regular_pilot/run_regular_test.py \
        --source liliao_large --subset roadmap_case2 --sample-rule stratified_margin \
        --config experiments/070_regular_pilot/config_pilot.json \
        --out results/070_regular_pilot/liliao_large__roadmap_case2

Arguments: source and subset (loaded only through rfi.catalog), sample rule, JSON config (every
numeric choice; no constant of the test is set in this file), output folder.
Sample rules: `stratified_margin` (fixed strata of the signed margin, fixed seed; the rule of
the test) and `ids:<file>` (one orbit id per line; for re-runs and smoke tests).

Stages (each resumable; `--stages a,b,...` runs a subset, default all, in this order):
  labels      labeller-A margin of EVERY orbit of the family (rfi.labels.label_record, rung 0:
              double precision, two integrator tolerances)            -> labels.jsonl
  sample      stratified sample by signed margin; blocks of the mass plane -> sample.json
  prep        per sampled orbit: closure, refinement (rfi.continuation) if the closure error
              exceeds the bound, margin of the refined state, twist and scores S0..S5
              (rfi.normal_form), orbit scales (rfi.neighbourhood.prepare_orbit) -> prep.jsonl
  neighbours  outcome O3: rho ladder x n neighbours, N periods (rfi.neighbourhood)
                                                                      -> neighbours.jsonl
  recheck     the neighbours with k < k_below again at a looser tolerance; a few neighbours of
              a few orbits in 113-bit arithmetic                      -> recheck_tol.jsonl, recheck_mp.jsonl
  conversion  normal-form amplitudes of every isotropic neighbour of the orbits with a
              computable twist                                        -> conversion.jsonl
  modewise    neighbours placed along normal modes (subset of orbits)  -> modewise.jsonl
  assemble    one JSON line per orbit with everything                 -> orbits.jsonl

Lock-box rule: the script refuses a subset whose tier is not "dev" unless RFI_UNSEAL_LOCKBOX is
set in the environment by an authorised opening (it never sets it), and it checks the tier
BEFORE loading anything. rfi.labels refuses lock-box records on its own as well.
"""
from __future__ import annotations

import argparse
import collections
import json
import math
import os
import pathlib
import platform
import sys
import time

import pilot_lib as pl
from pilot_lib import ROOT

import numpy as np  # noqa: E402  (after pilot_lib: thread variables are set there)

from rfi import catalog, continuation as co, dynamics as dyn, jobs, labels  # noqa: E402
from rfi import neighbourhood as nb, normal_form as nf  # noqa: E402

STAGES = ("labels", "sample", "prep", "neighbours", "recheck", "conversion", "modewise", "assemble")
REC_KEYS = ("id", "dim", "masses", "q0", "v0", "period", "relative_rotation")


def slim_rec(r):
    out = {k: r.get(k) for k in REC_KEYS}
    out["relative_rotation"] = float(out.get("relative_rotation") or 0.0)
    return out


# ---------------------------------------------------------------------------------------------
# stage: labels (every orbit of the family)
# ---------------------------------------------------------------------------------------------
def slim_label(lab):
    runs = [r for r in lab.get("runs", []) if r.get("ok", True)]
    last = runs[-1] if runs else {}
    return {"id": lab["id"], "verdict": lab.get("verdict"), "margin": lab.get("margin"),
            "margin_err": lab.get("margin_err"), "decided_by": lab.get("decided_by"),
            "closure": max((r.get("closure", float("inf")) for r in lab.get("runs", [])), default=None),
            "rho": last.get("rho"), "lam_max": last.get("lam_max"), "angles_turns": last.get("angles_turns"),
            "nsteps": last.get("nsteps"), "cpu_seconds": lab.get("cpu_seconds"), "error": lab.get("error")}


def label_work(item):
    lc = item["cfg"]
    lab = labels.label_record(item["rec"], max_rung=int(lc["max_rung"]), tol_pair=tuple(lc["tol_pair"]))
    return nf.jsonable(slim_label(lab))


def stage_labels(ctx):
    cfg, out = ctx["cfg"], ctx["out"]
    items = [{"id": r["id"], "rec": slim_rec(r), "cfg": cfg["labels"]} for r in ctx["recs"]]
    info = jobs.run(label_work, items, out / "labels.jsonl", workers=cfg["workers"]["other"],
                    chunksize=cfg["labels"]["chunksize"], log_every=5000)
    rows = pl.read_jsonl(out / "labels.jsonl")
    summ = {"n_records": len(ctx["recs"]), "n_labelled": len(rows),
            "verdicts": dict(collections.Counter(r["verdict"] for r in rows)),
            "cpu_seconds_total": float(sum(r.get("cpu_seconds") or 0.0 for r in rows)), "job": info}
    cmp_file = (cfg["labels"].get("compare_file") or {}).get(f"{ctx['source']}/{ctx['subset']}")
    if cmp_file and (ROOT / cmp_file).exists():
        old = {r["id"]: r for r in pl.read_jsonl(ROOT / cmp_file)}
        both = [(r, old[r["id"]]) for r in rows if r["id"] in old and r.get("margin") is not None]
        dm = np.array([abs(a["margin"] - b["margin"]) for a, b in both])
        rel = np.array([abs(a["margin"] - b["margin"]) / max(abs(a["margin"]), 1e-300) for a, b in both])
        summ["compare"] = {
            "file": cmp_file, "sha256": pl.sha256(ROOT / cmp_file), "n_matched": len(both),
            "margin_sign_differs": [a["id"] for a, b in both if (a["margin"] > 0) != (b["margin"] > 0)],
            "verdict_differs": int(sum(a["verdict"] != b["verdict"] for a, b in both)),
            "verdict_pairs": {f"{k[0]}->{k[1]}": v for k, v in collections.Counter(
                (b["verdict"], a["verdict"]) for a, b in both).items()},
            "abs_diff_median": float(np.median(dm)), "abs_diff_max": float(dm.max()),
            "rel_diff_median": float(np.median(rel)), "rel_diff_max": float(rel.max()),
            "stratum_differs": int(sum(pl.stratum_of(a["margin"], cfg["sample"]["strata"])
                                       != pl.stratum_of(b["margin"], cfg["sample"]["strata"]) for a, b in both)),
        }
    pl.write_json(out / "labels_summary.json", summ)
    return summ


# ---------------------------------------------------------------------------------------------
# stage: sample
# ---------------------------------------------------------------------------------------------
def block_edges(recs, bc):
    """Edges of the mass-plane blocks. Rule `family_quantile_grid`: quantiles of m1 / m3 and of
    m2 / m3 over ALL orbits of the family (masses only; no label, no outcome). Rule `explicit`:
    edges given in the config."""
    if bc["rule"] == "explicit":
        return {"m1": list(bc["m1_edges"]), "m2": list(bc["m2_edges"])}
    if bc["rule"] != "family_quantile_grid":
        raise ValueError(f"unknown block rule {bc['rule']}")
    m = np.array([r["masses"] for r in recs], dtype=float)
    x1, x2 = m[:, 0] / m[:, 2], m[:, 1] / m[:, 2]
    q1 = np.quantile(x1, np.arange(1, bc["n_m1"]) / bc["n_m1"]).tolist()
    q2 = np.quantile(x2, np.arange(1, bc["n_m2"]) / bc["n_m2"]).tolist()
    return {"m1": q1, "m2": q2}


def block_of(masses, edges):
    x1, x2 = masses[0] / masses[2], masses[1] / masses[2]
    i = int(np.searchsorted(edges["m1"], x1, side="right"))
    j = int(np.searchsorted(edges["m2"], x2, side="right"))
    return f"b{i}{j}"


def stage_sample(ctx):
    cfg, out = ctx["cfg"], ctx["out"]
    sc = cfg["sample"]
    lab = {r["id"]: r for r in pl.read_jsonl(out / "labels.jsonl")}
    missing = [r["id"] for r in ctx["recs"] if r["id"] not in lab]
    if missing:
        raise RuntimeError(f"{len(missing)} orbits have no label yet; run the labels stage first")
    by = collections.defaultdict(list)
    unassigned = []
    for r in ctx["recs"]:
        s = pl.stratum_of(lab[r["id"]].get("margin"), sc["strata"])
        (by[s] if s else unassigned).append(r["id"])
    edges = block_edges(ctx["recs"], cfg["analysis"]["blocks"])
    masses = {r["id"]: r["masses"] for r in ctx["recs"]}
    rule = ctx["rule"]
    sample, pop = [], {}
    if rule == "stratified_margin":
        for i, s in enumerate(sc["strata"]):
            ids = sorted(by[s["name"]])
            pop[s["name"]] = len(ids)
            take = min(int(sc["n_per_stratum"]), len(ids))
            rng = pl.stable_rng(cfg["seed"], f"{ctx['source']}:{ctx['subset']}", i)
            pick = [ids[j] for j in rng.choice(len(ids), take, replace=False)] if take else []
            for order, oid in enumerate(pick):
                sample.append({"id": oid, "stratum": s["name"], "draw": order,
                               "margin_family": lab[oid]["margin"], "verdict_family": lab[oid]["verdict"],
                               "block": block_of(masses[oid], edges)})
    elif rule.startswith("ids:"):
        want = [ln.strip() for ln in pathlib.Path(rule[4:]).read_text().splitlines() if ln.strip()]
        for s in sc["strata"]:
            pop[s["name"]] = len(by[s["name"]])
        for order, oid in enumerate(want):
            sample.append({"id": oid, "stratum": pl.stratum_of(lab[oid].get("margin"), sc["strata"]), "draw": order,
                           "margin_family": lab[oid]["margin"], "verdict_family": lab[oid]["verdict"],
                           "block": block_of(masses[oid], edges)})
    else:
        raise ValueError(f"unknown sample rule {rule}")
    blocks_family = collections.Counter(block_of(masses[r["id"]], edges) for r in ctx["recs"])
    res = {"source": ctx["source"], "subset": ctx["subset"], "rule": rule, "seed": cfg["seed"],
           "n_per_stratum": sc["n_per_stratum"], "population": pop, "n_family": len(ctx["recs"]),
           "not_in_any_stratum": {"n": len(unassigned), "verdicts": dict(collections.Counter(
               lab[i]["verdict"] for i in unassigned)), "ids": unassigned[:50]},
           "verdicts_family": dict(collections.Counter(r["verdict"] for r in lab.values())),
           "undecided_by_stratum": dict(collections.Counter(
               pl.stratum_of(r.get("margin"), sc["strata"]) or "none" for r in lab.values()
               if r["verdict"] == "undecided")),
           "block_edges": edges, "block_population": dict(blocks_family), "sample": sample}
    pl.write_json(out / "sample.json", res)
    return {"n_sample": len(sample), "population": pop}


# ---------------------------------------------------------------------------------------------
# stage: prep (per sampled orbit)
# ---------------------------------------------------------------------------------------------
def _refine(rec, rc):
    """Refinement with rfi.continuation at fixed masses. Collinear (Shanghai) parametrisation
    when the record is in that convention, else the full-state problem with the period and the
    rotation angle held. Returns (state, period, theta, info)."""
    masses = np.asarray(rec["masses"], dtype=float)
    s0 = dyn.flatten(rec["q0"], rec["v0"])
    T, th = float(rec["period"]), float(rec["relative_rotation"])
    info = {"method": None, "converged": False, "iters": None, "residual": None, "error": None}
    try:
        try:
            y0, theta = co.CollinearProblem.from_record(rec)
            prob = co.CollinearProblem(theta, rc["collinear_mode"])
            info["method"] = "collinear_" + rc["collinear_mode"]
        except ValueError:
            prob = co.FullStateProblem((("T", T), ("theta", th)), s0, masses)
            y0 = np.concatenate([s0, [T, th]])
            info["method"] = "full_state_T_theta"
        r = co.refine(prob, y0, masses, max_iter=int(rc["max_iter"]))
        y1 = np.asarray(r["y"], dtype=float)
        info.update({"converged": bool(r["converged"]), "iters": int(r["iters"]), "residual": float(r["residual"]),
                     "error": r.get("error")})
        return np.asarray(prob.state(y1, masses), dtype=float), float(prob.period(y1)), float(prob.theta(y1)), info
    except Exception as exc:  # noqa: BLE001
        info["error"] = repr(exc)[:300]
        return s0, T, th, info


def _s2_detail(res, q_twist):
    """Which resonance and which mode give S2 (same loop as rfi.normal_form.scores)."""
    om, sig, tau = res["omega"], res["sigma"], np.array(res["tau"])
    best = None
    for r in nf.resonances(om, q_twist):
        a, mode = nf.resonance_action(r["k"], r["k0"], om, sig, tau)
        if math.isfinite(a) and (best is None or a < best["action"]):
            best = {"action": a, "mode": mode, "k": r["k"], "k0": r["k0"], "order": r["order"], "dist": r["dist"]}
    if best:
        best["action_hat"] = best["action"] / res["action_unit"]
    return best


def prep_work(item):
    rec, cfg = item["rec"], item["cfg"]
    rc, sc = cfg["refine"], cfg["scores"]
    out = {"id": rec["id"], "masses": [float(m) for m in rec["masses"]], "dim": int(rec["dim"])}
    t_all = time.process_time()
    try:
        masses = out["masses"]
        s_cat = dyn.flatten(rec["q0"], rec["v0"])
        T, th = float(rec["period"]), float(rec["relative_rotation"])
        clo_cat = dyn.closure_error(s_cat, masses, T, rec["dim"], th)
        ref = {"closure_catalogue": clo_cat, "bound": rc["closure_bound"], "attempted": False, "accepted": False}
        state, Tw, thw = s_cat, T, th
        if clo_cat > rc["closure_bound"] and rec["dim"] == 2:
            ref["attempted"] = True
            s1, T1, th1, info = _refine(rec, rc)
            clo1 = dyn.closure_error(s1, masses, T1, 2, th1)
            shift = float(np.max(np.abs(s1 - s_cat)))
            ref.update({**info, "closure_refined": clo1, "state_shift": shift, "period_shift": T1 - T,
                        "theta_shift": th1 - th})
            # identity check: the refined orbit must be the catalogue orbit (small shift) and close better
            if info["converged"] and clo1 < clo_cat and shift <= rc["max_state_shift"]:
                state, Tw, thw = s1, T1, th1
                ref["accepted"] = True
        ref["closure_used"] = dyn.closure_error(state, masses, Tw, rec["dim"], thw)
        ref["meets_bound"] = bool(ref["closure_used"] <= rc["closure_bound"])
        out["refine"] = ref
        work = {"id": rec["id"], "dim": rec["dim"], "masses": masses,
                "q0": state[:6].reshape(3, 2).tolist() if rec["dim"] == 2 else state[:9].reshape(3, 3).tolist(),
                "v0": state[6:].reshape(3, 2).tolist() if rec["dim"] == 2 else state[9:].reshape(3, 3).tolist(),
                "period": Tw, "relative_rotation": thw}
        out["work"] = work
        # O1: margin of the state that is used from here on
        lab = labels.label_record(work, max_rung=int(cfg["labels"]["max_rung"]), tol_pair=tuple(cfg["labels"]["tol_pair"]))
        out["label"] = slim_label(lab)
        margin = out["label"]["margin"]
        out["S_bin"] = int(margin is not None and math.isfinite(margin) and margin > 0)
        # scores
        t0 = time.process_time()
        scores = {"S0_margin": margin, "S1_resdist": None, "S2_twist_reach": None, "S3_nf_radius": None,
                  "S4_combined": None, "S5_twist_cond": None}
        tw = {"status": "not_attempted_linearly_unstable"}
        if rec["dim"] != 2:
            tw = {"status": "not_attempted_not_planar"}
        elif out["S_bin"] == 1 or out["label"]["verdict"] == "undecided":
            res = nf.analyse(state, masses, Tw, thw, tols=tuple(sc["tols"]), max_order=int(sc["q"]),
                             res_tol=sc["res_tol"], err_tol=sc["err_tol"])
            first_status = res.get("status")
            if first_status == "ill_conditioned" and sc["multi_on_ill_conditioned"]:
                res = nf.analyse_multi(state, masses, Tw, thw, shifts=tuple(sc["multi_shifts"]),
                                       res_tol=sc["res_tol"], err_tol=sc["err_tol"], tols=tuple(sc["tols"]),
                                       max_order=int(sc["q"]))
            s = nf.scores(res, q=int(sc["q"]), nu=float(sc["nu"]), q_twist=int(sc["q_twist"]))
            s["S0_margin"] = margin          # the labeller's margin, not the reduced map's
            scores = s
            tw = nf.jsonable(res)
            tw["first_pass_status"] = first_status
            tw["margin_reduced_map"] = res.get("margin")
            if res.get("status") == "ok":
                tw["s2_detail"] = _s2_detail(res, int(sc["q_twist"]))
        out["scores"] = scores
        out["twist"] = tw
        out["cpu_twist"] = time.process_time() - t0
        # scales for O3 and the features of the baselines (no linearised equations)
        orb = nb.prepare_orbit(work, tol=cfg["o3"]["run"]["tol"])
        out["orb"] = orb
        out["features"] = {"Tstar": orb["scale_free_period"], "dmin_over_rmax": orb["d_min"] / orb["r_max"],
                           "m1_over_m3": masses[0] / masses[2], "m2_over_m3": masses[1] / masses[2],
                           "steps_per_period": orb["steps_per_period"]}
        out["status"] = "ok"
    except Exception as exc:  # noqa: BLE001
        out["status"] = "error"
        out["error"] = repr(exc)[:400]
    out["cpu_prep"] = time.process_time() - t_all
    return nf.jsonable(out)


def stage_prep(ctx):
    cfg, out = ctx["cfg"], ctx["out"]
    sample = json.loads((out / "sample.json").read_text())["sample"]
    recs = {r["id"]: r for r in ctx["recs"]}
    pl.drop_error_lines(out / "prep.jsonl")
    items = [{"id": s["id"], "rec": slim_rec(recs[s["id"]]), "cfg": cfg} for s in sample]
    return jobs.run(prep_work, items, out / "prep.jsonl", workers=cfg["workers"]["other"], chunksize=1,
                    log_every=20)


# ---------------------------------------------------------------------------------------------
# stage: neighbours (O3) and rechecks
# ---------------------------------------------------------------------------------------------
_DROP = ("fa", "fb", "aa", "ab", "ok")


def slim_run(res):
    """Keep everything of a neighbour result except the tables of spectral lines; of those keep
    the leading line of each signal in both halves (cycles per period)."""
    for h in (res.get("horizons") or {}).values():
        if h.get("alive") and "fa" in h:
            h["lead_a"] = [x[0] for x in h["fa"]]
            h["lead_b"] = [x[0] for x in h["fb"]]
        for k in _DROP:
            h.pop(k, None)
    return res


def neighbour_work(job):
    return slim_run(nb.run_job(job))


def _run_cfg(cfg, **over):
    c = dict(cfg["o3"]["run"])
    c.update(over)
    return c


def _prep_ok(out):
    rows = [r for r in pl.read_jsonl(out / "prep.jsonl") if r.get("status") == "ok"]
    return {r["id"]: r for r in rows}


def stage_neighbours(ctx):
    cfg, out = ctx["cfg"], ctx["out"]
    o3 = cfg["o3"]
    missing = set(nb.DEFAULT_CONFIG) - set(o3["run"])
    if missing:
        raise RuntimeError(f"config o3.run lacks {sorted(missing)}: no value of the O3 tool may be left to a default")
    prep = _prep_ok(out)
    sample = json.loads((out / "sample.json").read_text())["sample"]
    todo = []
    for s in sample:
        if s["id"] in prep:
            todo += nb.make_jobs(prep[s["id"]]["orb"], o3["rho_ladder"], int(o3["n_neighbours"]), _run_cfg(cfg), tag="iso")
    n_err = pl.drop_error_lines(out / "neighbours.jsonl")
    info = jobs.run(neighbour_work, todo, out / "neighbours.jsonl", workers=cfg["workers"]["neighbours"],
                    chunksize=int(o3["chunksize"]), log_every=500)
    info["retried_errors"] = n_err
    return info


def stage_recheck(ctx):
    cfg, out = ctx["cfg"], ctx["out"]
    o3 = cfg["o3"]
    prep = _prep_ok(out)
    sample = json.loads((out / "sample.json").read_text())["sample"]
    info = {}
    rt = cfg["recheck_tol"]
    if rt["enabled"]:
        todo = []
        for s in sample:
            if s["id"] in prep:
                todo += nb.make_jobs(prep[s["id"]]["orb"], o3["rho_ladder"], int(rt["k_below"]),
                                     _run_cfg(cfg, tol=rt["tol"]), tag="tol")
        pl.drop_error_lines(out / "recheck_tol.jsonl")
        info["tol"] = jobs.run(neighbour_work, todo, out / "recheck_tol.jsonl", workers=cfg["workers"]["neighbours"],
                               chunksize=int(o3["chunksize"]), log_every=500)
    rm = cfg["recheck_mp"]
    if rm["enabled"]:
        stable = [s["id"] for s in sample if s["id"] in prep and prep[s["id"]]["S_bin"] == 1]
        n_orb = min(len(stable), max(1, int(math.ceil(rm["orbit_fraction"] * len(sample))))) if stable else 0
        rng = pl.stable_rng(cfg["seed"], f"{ctx['source']}:{ctx['subset']}:mp", 0)
        chosen = [stable[i] for i in sorted(rng.choice(len(stable), n_orb, replace=False))] if n_orb else []
        todo = []
        for oid in chosen:
            for tag, over in (("mpref", {"n_periods": rm["n_periods"], "horizons": rm["horizons"]}),
                              ("mp", {"n_periods": rm["n_periods"], "horizons": rm["horizons"], "prec": rm["prec"],
                                      "tol": rm["tol"]})):
                js = nb.make_jobs(prep[oid]["orb"], o3["rho_ladder"], int(rm["k_below"]), _run_cfg(cfg, **over), tag=tag)
                todo += [j for j in js if j["rho_index"] in rm["rho_indices"]]
        pl.drop_error_lines(out / "recheck_mp.jsonl")
        info["mp"] = jobs.run(neighbour_work, todo, out / "recheck_mp.jsonl", workers=cfg["workers"]["neighbours"],
                              chunksize=1, log_every=8)
        info["mp"]["orbits"] = chosen
    return info


# ---------------------------------------------------------------------------------------------
# stage: conversion of the isotropic O3 draw into normal-form amplitudes
# ---------------------------------------------------------------------------------------------
def _modes(tw):
    return [np.array([complex(c[0], c[1]) for c in v]) for v in tw["mode_vectors_inertial"]]


def _twist_shift(tw):
    return float((tw.get("multi") or {}).get("chosen_shift") or 0.0)


def conversion_work(item):
    """For every isotropic neighbour of one orbit (re-drawn from its seed; nothing is integrated
    for long): amplitudes |z_1|^2, |z_2|^2 of its displacement in the normal modes, to first
    order. The mode vectors are carried from the twist's starting point to the neighbour's base
    point with the linearised flow, which preserves the symplectic form and therefore the
    amplitudes."""
    orb, tw, cfg = item["orb"], item["twist"], item["cfg"]
    out = {"id": orb["id"]}
    t0 = time.process_time()
    try:
        masses = np.asarray(orb["masses"], dtype=float)
        T, theta = float(tw["period"]), float(tw["relative_rotation"])
        modes0, sigma, unit = _modes(tw), tw["sigma"], float(tw["action_unit"])
        shift = _twist_shift(tw)
        z_start = np.asarray(tw["state0"], dtype=float)
        g = nb.metric_diagonal(masses, 2, orb["ell"], orb["u"])
        sg = np.sqrt(g)
        rot_back = dyn.rotation_matrix(-theta, 2)
        out["norm_check"] = [2.0 * sigma[j] * pl.inertial_symplectic(modes0[j].real, modes0[j].imag, masses)
                             for j in range(2)]
        out["cross_check"] = float(max(abs(pl.inertial_symplectic(a, b, masses))
                                       for a in (modes0[0].real, modes0[0].imag)
                                       for b in (modes0[1].real, modes0[1].imag)))
        rows = []
        o3 = cfg["o3"]
        for j, rho in enumerate(o3["rho_ladder"]):
            for k in range(int(o3["n_neighbours"])):
                x, info = nb.sample_neighbour(orb, rho, j, k, o3["run"]["base_seed"], o3["run"]["phase_mode"])
                ph = info["phase"]
                xb = nb.base_point(orb, ph, o3["run"]["tol"])
                tau_t = ((ph - shift) % 1.0) * T
                if tau_t > 0:
                    _, jac = dyn.flow_and_jacobian(z_start, masses, tau_t, 2, o3["run"]["tol"])
                    modes = [jac @ m for m in modes0]
                else:
                    modes = list(modes0)
                if ph < shift:            # passed the end of the period: undo the relative rotation
                    modes = [rot_back @ m for m in modes]
                d = x - xb
                z = pl.mode_amplitudes(d, modes, sigma, masses)
                rem = d - 2.0 * np.real(z[0] * modes[0] + z[1] * modes[1])
                sym = (nb.symmetry_directions(xb, masses, 2) * sg[None, :]).T
                coef, *_ = np.linalg.lstsq(sym, rem * sg, rcond=None)
                resid = float(np.linalg.norm(rem * sg - sym @ coef) / rho)
                rows.append([j, k, ph, abs(z[0]) ** 2, abs(z[1]) ** 2, resid])
        a = np.array(rows)
        rho_of = np.array(o3["rho_ladder"])[a[:, 0].astype(int)]
        out.update({
            "status": "ok", "action_unit": unit, "sigma": sigma, "twist_shift": shift,
            "columns": ["rho_index", "k", "phase", "z1_sq", "z2_sq", "residual_over_rho"],
            "rows": rows,
            # kappa_j = mean of |z_j|^2 / rho^2 over the draw; kappa_tot = kappa_1 + kappa_2
            "kappa_1": float(np.mean(a[:, 3] / rho_of ** 2)), "kappa_2": float(np.mean(a[:, 4] / rho_of ** 2)),
            "kappa_tot": float(np.mean((a[:, 3] + a[:, 4]) / rho_of ** 2)),
            "kappa_tot_p05_p50_p95": [float(v) for v in np.percentile((a[:, 3] + a[:, 4]) / rho_of ** 2, [5, 50, 95])],
            "residual_max_by_rho": [float(a[a[:, 0] == j, 5].max()) for j in range(len(o3["rho_ladder"]))],
            "residual_median_by_rho": [float(np.median(a[a[:, 0] == j, 5])) for j in range(len(o3["rho_ladder"]))],
        })
    except Exception as exc:  # noqa: BLE001
        out["status"] = "error"
        out["error"] = repr(exc)[:400]
    out["cpu_seconds"] = time.process_time() - t0
    return nf.jsonable(out)


def _twist_ok(prep):
    return {i: p for i, p in prep.items() if p["S_bin"] == 1 and (p.get("twist") or {}).get("status") == "ok"}


def stage_conversion(ctx):
    cfg, out = ctx["cfg"], ctx["out"]
    prep = _twist_ok(_prep_ok(out))
    pl.drop_error_lines(out / "conversion.jsonl")
    items = [{"id": i, "orb": p["orb"], "twist": p["twist"], "cfg": cfg} for i, p in prep.items()]
    return jobs.run(conversion_work, items, out / "conversion.jsonl", workers=cfg["workers"]["other"], chunksize=1,
                    log_every=10)


# ---------------------------------------------------------------------------------------------
# stage: mode-wise neighbours (subset)
# ---------------------------------------------------------------------------------------------
def _to_reduced_tangent(v, masses):
    dq, dv = v[:6].reshape(3, 2), v[6:].reshape(3, 2)
    return np.concatenate([dq[0] - dq[2], dq[1] - dq[2], masses[0] * dv[0], masses[1] * dv[1]])


def modewise_scales(orb, tw):
    """For each mode j: N_j = |a_j|_G^2 + |b_j|_G^2 in the O3 norm, so that the displacement
    2 Re(z_j v_j) of amplitude |z_j| has root-mean-square O3 norm |z_j| sqrt(2 N_j) over the
    mode's angle."""
    g = nb.metric_diagonal(orb["masses"], 2, orb["ell"], orb["u"])
    return [float(np.sum(g * (m.real ** 2 + m.imag ** 2))) for m in _modes(tw)]


def modewise_work(job):
    orb, tw, c = job["orb"], job["twist"], job["cfg"]
    out = {"id": job["id"], "orbit": orb["id"], "type": job["type"], "rung": job["rung"], "k": job["k"],
           "rho_nominal": job["rho_nominal"], "z_abs": job["z_abs"]}
    try:
        masses = np.asarray(orb["masses"], dtype=float)
        fr = nf.Frame(np.asarray(tw["x0"], dtype=float), masses)
        s_modes = [fr.Pi @ _to_reduced_tangent(m, masses) for m in _modes(tw)]
        z = [job["z_abs"][j] * np.exp(2j * np.pi * job["angle"][j]) for j in range(2)]
        s = 2.0 * np.real(z[0] * s_modes[0] + z[1] * s_modes[1])
        x = fr.slice_point(s)
        state = nf.from_reduced(x, masses)
        base = nf.from_reduced(np.asarray(tw["x0"], dtype=float), masses)
        g = nb.metric_diagonal(masses, 2, orb["ell"], orb["u"])
        res = slim_run(nb.run_state(orb, state, c))
        res.update(out)
        unit = float(tw["action_unit"])
        res.update({"o3_norm": nb.norm(state - base, g), "A1": 2 * math.pi * job["z_abs"][0] ** 2 / unit,
                    "A2": 2 * math.pi * job["z_abs"][1] ** 2 / unit, "rho": job["rho_nominal"], "rho_index": job["rung"]})
        return nf.jsonable(res)
    except Exception as exc:  # noqa: BLE001
        out.update({"status": "error", "error": repr(exc)[:300], "horizons": {}})
        return out


def stage_modewise(ctx):
    cfg, out = ctx["cfg"], ctx["out"]
    mw = cfg["modewise"]
    if not mw["enabled"]:
        return {"enabled": False}
    prep = _twist_ok(_prep_ok(out))
    sample = json.loads((out / "sample.json").read_text())["sample"]
    count = collections.Counter()
    chosen = []
    for s in sorted(sample, key=lambda s: (s["stratum"] or "", s["draw"])):
        if s["id"] in prep and count[s["stratum"]] < int(mw["n_per_stratum"]):
            chosen.append(s["id"])
            count[s["stratum"]] += 1
    todo = []
    for oid in chosen:
        p = prep[oid]
        nrm = modewise_scales(p["orb"], p["twist"])
        for ti, typ in enumerate(mw["types"]):
            for i, rho in enumerate(mw["rho_ladder"]):
                if typ == "mode1":
                    zab = [rho / math.sqrt(2 * nrm[0]), 0.0]
                elif typ == "mode2":
                    zab = [0.0, rho / math.sqrt(2 * nrm[1])]
                elif typ == "mixed":            # equal amplitudes in the two modes
                    zz = rho / math.sqrt(2 * (nrm[0] + nrm[1]))
                    zab = [zz, zz]
                else:
                    raise ValueError(f"unknown mode-wise type {typ}")
                for k in range(int(mw["n_per_rung"])):
                    rng = pl.stable_rng(cfg["seed"], f"{oid}:modewise", ti, i, k)
                    todo.append({"id": f"{oid}|mw|{typ}|r{i}|k{k}", "orb": p["orb"], "twist": {
                        key: p["twist"][key] for key in ("x0", "mode_vectors_inertial", "action_unit")},
                        "type": typ, "rung": i, "k": k, "rho_nominal": float(rho), "z_abs": zab,
                        "angle": [float(a) for a in rng.random(2)], "cfg": _run_cfg(cfg)})
    pl.drop_error_lines(out / "modewise.jsonl")
    info = jobs.run(modewise_work, todo, out / "modewise.jsonl", workers=cfg["workers"]["neighbours"],
                    chunksize=int(cfg["o3"]["chunksize"]), log_every=500)
    info["orbits"] = chosen
    return info


# ---------------------------------------------------------------------------------------------
# stage: assemble (one line per orbit)
# ---------------------------------------------------------------------------------------------
def stage_assemble(ctx):
    cfg, out = ctx["cfg"], ctx["out"]
    o3 = cfg["o3"]
    samp = json.loads((out / "sample.json").read_text())
    prep = {r["id"]: r for r in pl.read_jsonl(out / "prep.jsonl")}
    by_orbit = collections.defaultdict(list)
    for r in pl.read_jsonl(out / "neighbours.jsonl"):
        by_orbit[r["orbit"]].append(r)
    conv = {r["id"]: r for r in pl.read_jsonl(out / "conversion.jsonl")}
    mw_orbits = {r["orbit"] for r in pl.read_jsonl(out / "modewise.jsonl")}
    hp, hc = int(o3["primary_horizon"]), int(o3["check_horizon"])
    lines = []
    for s in samp["sample"]:
        p = prep.get(s["id"]) or {"id": s["id"], "status": "missing"}
        line = {"id": s["id"], "source": ctx["source"], "subset": ctx["subset"], "stratum": s["stratum"],
                "draw": s["draw"], "block": s["block"], "margin_family": s["margin_family"],
                "verdict_family": s["verdict_family"], "population_stratum": samp["population"].get(s["stratum"]),
                "prep_status": p.get("status"), "prep_error": p.get("error")}
        if p.get("status") == "ok":
            tw = p["twist"]
            line.update({
                "masses": p["masses"], "refine": p["refine"], "label": p["label"], "S_bin": p["S_bin"],
                "stratum_refined": pl.stratum_of(p["label"]["margin"], cfg["sample"]["strata"]),
                "scores": p["scores"], "features": p["features"],
                "twist": {k: tw.get(k) for k in (
                    "status", "first_pass_status", "error", "omega", "sigma", "tau", "det_tau_hat", "tau_cond_inv",
                    "action_unit", "tau_err_rel", "h2_max", "h3_max", "delta4", "delta4_k", "delta_by_order",
                    "margin_reduced_map", "s2_detail", "closure", "sympl_defect_rel", "multi")},
                "orb": {k: p["orb"][k] for k in ("period", "relative_rotation", "ell", "u", "d_min", "r_max", "energy",
                                                 "angular_momentum", "scale_free_period", "closure",
                                                 "steps_per_period", "samples_per_period", "k_lead", "k_tail", "rigid")},
            })
            res = by_orbit.get(s["id"], [])
            expect = len(o3["rho_ladder"]) * int(o3["n_neighbours"])
            block = {"n_results": len(res), "n_expected": expect, "complete": len(res) == expect}
            if res:
                for name, dep in (("primary", True), ("plain", False)):
                    block[name] = pl.summarise_orbit(res, hp, pl.thresholds(cfg, dep), cfg)
                    block[name + "_check_horizon"] = pl.summarise_orbit(res, hc, pl.thresholds(cfg, dep), cfg)
                block["flips_primary"] = nb.flip_rate(res, hc, hp, pl.thresholds(cfg, True))
                block["flips_plain"] = nb.flip_rate(res, hc, hp, pl.thresholds(cfg, False))
                block["max_energy_err"] = float(max(r.get("energy_err", 0.0) for r in res))
                block["n_error"] = int(sum(r.get("status") == "error" for r in res))
                block["cpu_seconds"] = float(sum(r.get("cpu_integrate", 0.0) + r.get("cpu_indicators", 0.0) for r in res))
                block["mean_fraction_integrated"] = float(np.mean([r.get("t_end", 0.0) for r in res])
                                                          / o3["run"]["n_periods"])
            line["o3"] = block
            c = conv.get(s["id"])
            if c and c.get("status") == "ok":
                line["conversion"] = {k: c[k] for k in ("kappa_1", "kappa_2", "kappa_tot", "kappa_tot_p05_p50_p95",
                                                        "residual_max_by_rho", "residual_median_by_rho",
                                                        "norm_check", "cross_check",
                                                        "action_unit", "twist_shift")}
            elif c:
                line["conversion"] = {"status": "error", "error": c.get("error")}
            line["modewise_run"] = s["id"] in mw_orbits
            line["cost"] = {"cpu_label_family": None, "cpu_prep": p.get("cpu_prep"), "cpu_twist": p.get("cpu_twist"),
                            "cpu_label_refined": p["label"].get("cpu_seconds"),
                            "cpu_o3": block.get("cpu_seconds"), "cpu_conversion": (c or {}).get("cpu_seconds")}
        lines.append(nf.jsonable(line))
    (out / "orbits.jsonl").write_text("".join(json.dumps(x) + "\n" for x in lines))
    return {"orbits": len(lines), "complete": int(sum(bool((x.get("o3") or {}).get("complete")) for x in lines))}


# ---------------------------------------------------------------------------------------------
# main
# ---------------------------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--source", required=True)
    ap.add_argument("--subset", required=True)
    ap.add_argument("--sample-rule", default="stratified_margin")
    ap.add_argument("--config", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--stages", default=",".join(STAGES))
    a = ap.parse_args()

    tier = catalog.tier(a.source, a.subset)
    if tier != "dev" and not os.environ.get("RFI_UNSEAL_LOCKBOX"):
        sys.exit(f"REFUSED before loading: {a.source}/{a.subset} has tier '{tier}'. This script runs on "
                 "development subsets, or on a sealed family only after an authorised opening "
                 "(PROTOCOL.md section 4). Nothing was loaded or computed.")
    cfg_path = pathlib.Path(a.config).resolve()
    cfg = json.loads(cfg_path.read_text())
    out = pathlib.Path(a.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    stages = [s for s in a.stages.split(",") if s]
    bad = [s for s in stages if s not in STAGES]
    if bad:
        sys.exit(f"unknown stages {bad}; known: {STAGES}")

    here = pathlib.Path(__file__).resolve().parent
    used = {"config": cfg, "config_file": str(cfg_path), "config_sha256": pl.sha256(cfg_path),
            "source": a.source, "subset": a.subset, "tier": tier, "sample_rule": a.sample_rule,
            "code_sha256": {**{f: pl.sha256(here / f) for f in ("run_regular_test.py", "pilot_lib.py")},
                            **{f"rfi/{m}.py": pl.sha256(ROOT / "src" / "rfi" / f"{m}.py")
                               for m in ("labels", "neighbourhood", "normal_form", "continuation", "catalog",
                                         "jobs", "dynamics", "stability")}},
            "python": sys.version.split()[0], "platform": platform.platform()}
    prev = out / "config_used.json"
    if prev.exists():
        old = json.loads(prev.read_text())
        if old.get("config_sha256") != used["config_sha256"]:
            sys.exit(f"REFUSED: {out} holds results made with another config "
                     f"({old.get('config_sha256', '?')[:12]}); use a new output folder.")
        changed = [k for k, v in used["code_sha256"].items() if old.get("code_sha256", {}).get(k) != v]
        if changed:
            print(f"WARNING: code changed since this folder was started: {changed}", flush=True)
            used["code_changed_during_run"] = sorted(set(old.get("code_changed_during_run", []) + changed))
    pl.write_json(prev, used)

    recs = catalog.load(a.source, a.subset)
    if any(r.get("tier") != tier for r in recs):
        sys.exit("tier mismatch between catalogue records and rfi.catalog.tier")
    ctx = {"cfg": cfg, "out": out, "recs": recs, "source": a.source, "subset": a.subset, "rule": a.sample_rule}
    funcs = {"labels": stage_labels, "sample": stage_sample, "prep": stage_prep, "neighbours": stage_neighbours,
             "recheck": stage_recheck, "conversion": stage_conversion, "modewise": stage_modewise,
             "assemble": stage_assemble}
    log_path = out / "stages.jsonl"
    for st in STAGES:
        if st not in stages:
            continue
        t0, c0 = time.time(), time.process_time()
        print(f"[{time.strftime('%H:%M:%S')}] stage {st} ...", flush=True)
        info = funcs[st](ctx)
        entry = {"stage": st, "wall_seconds": time.time() - t0, "started": time.strftime("%Y-%m-%d %H:%M:%S",
                 time.localtime(t0)), "load_average": list(os.getloadavg()), "info": info}
        with log_path.open("a") as fh:
            fh.write(json.dumps(nf.jsonable(entry), default=str) + "\n")
        print(f"[{time.strftime('%H:%M:%S')}] stage {st} done in {time.time() - t0:.0f} s: "
              f"{json.dumps(nf.jsonable(info), default=str)[:400]}", flush=True)


if __name__ == "__main__":
    main()
