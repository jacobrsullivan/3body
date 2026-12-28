"""Experiment 080: the frozen pipeline of PROTOCOL.md (version 1.0) on one family of orbits.

Copy of experiments/070_regular_pilot/run_regular_test.py; every difference is listed in
CHANGES.md of this folder. Run through run_all.sh, or stage by stage:

    .env/bin/python experiments/080_lockbox/run_regular_test.py \
        --source liliao_large --subset roadmap_case2 \
        --config experiments/080_lockbox/config_smoke.json --out results/080_lockbox_smoke/run

Arguments: source and subset (loaded only through rfi.catalog), JSON config (every numeric
choice; no constant of the test is set in this file), output folder.
Sample rules: `stratified_margin` (PROTOCOL section 7; the rule of the test) and `ids:<file>`
(one orbit id per line; for re-runs only).

Stages (each resumable; `--stages a,b,...` runs a subset, default all, in this order). The
letters are those of the task that defined this pipeline:
  labels      A  labeller A at rung 0 for EVERY orbit of the family (rfi.labels.label_record,
                 max_rung = 0): margin, margin_rho, error, verdict, (a, b), closure -> labels.jsonl
  sample      B  PROTOCOL section 7 strata plus the stratum "undecided"; sampled undecided
                 orbits go up the ladder to 113 bits and are re-assigned if decided; blocks of
                 the mass plane                                    -> ladder.jsonl, sample.json
  labeller_b  C  labeller B (src/rfi_b) on every sampled orbit       -> labeller_b.jsonl
  prep        D  per sampled orbit: closure, refinement, margin of the refined state, twist
                 and scores S0..S5 with their statuses, orbit scales -> prep.jsonl
  neighbours  E  outcome O3: rho ladder x n neighbours, plus the extra neighbours at the rho
                 that defines Y from a second seed stream            -> neighbours.jsonl
  recheck     E  every k-th neighbour index again at tolerance 1e-15; a few neighbours of 2 %
                 of the orbits in 113-bit arithmetic        -> recheck_tol.jsonl, recheck_mp.jsonl
  conversion     normal-form amplitudes of the isotropic neighbours (kept from the pilot; not
                 used by any bar)                                    -> conversion.jsonl
  modewise    E  neighbours placed along normal modes (calibration)  -> modewise.jsonl
  hcompress   F  C1-K verdicts (stage_hcompress.py)                  -> hcompress.jsonl
  hboundary   G  P1 and the label-only baselines on the same anchors (stage_hboundary.py)
                                                 -> hboundary.json, hboundary_predictions.npz
  flags          catalogue stability flags, read here and nowhere else, for the flag audit
                 (available only when the loader is not sealed)      -> flags.json
The post-freeze orbits (postfreeze.py) and the analysis (analyse_lockbox.py) are separate scripts.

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

import lockbox_lib as pl
from lockbox_lib import ROOT

import numpy as np  # noqa: E402  (after pilot_lib: thread variables are set there)

from rfi import catalog, continuation as co, dynamics as dyn, jobs, labels  # noqa: E402
from rfi import neighbourhood as nb, normal_form as nf  # noqa: E402

import stage_hboundary as hbmod  # noqa: E402
import stage_hcompress as hcmod  # noqa: E402

STAGES = ("labels", "sample", "labeller_b", "prep", "neighbours", "recheck", "conversion", "modewise",
          "hcompress", "hboundary", "flags")
REC_KEYS = ("id", "dim", "masses", "q0", "v0", "period", "relative_rotation")
UNDECIDED = "undecided"


def full_rec(r):
    """slim_rec plus the catalogue's full-precision strings (needed by the multiprecision rungs)."""
    out = slim_rec(r)
    out["ic_strings"] = r.get("ic_strings")
    return out


def inputs_sha(paths, extra=""):
    """One SHA-256 over the contents of the given files and a text: the key of a finished stage."""
    import hashlib
    h = hashlib.sha256(extra.encode())
    for q in paths:
        h.update(pl.sha256(q).encode())
    return h.hexdigest()


def stage_is_done(out, name, key):
    f = out / "stage_done" / f"{name}.json"
    return f.exists() and json.loads(f.read_text()).get("key") == key


def mark_done(out, name, key, info=None):
    (out / "stage_done").mkdir(exist_ok=True)
    pl.write_json(out / "stage_done" / f"{name}.json", {"key": key, "info": info})


def slim_rec(r):
    out = {k: r.get(k) for k in REC_KEYS}
    out["relative_rotation"] = float(out.get("relative_rotation") or 0.0)
    return out


# ---------------------------------------------------------------------------------------------
# stage: labels (every orbit of the family)
# ---------------------------------------------------------------------------------------------
def margin_rho_of(rho):
    """min over the pairs of 2 - |rho_j| (modulus for a complex index): the margin without its
    discriminant term (PROTOCOL section 2). None when the indices are not available."""
    if not rho:
        return None
    return float(min(2.0 - abs(complex(r[0], r[1])) for r in rho))


def slim_label(lab):
    """What is kept of one result of rfi.labels.label_record. `coeffs`, `coeffs_prev` and
    `closure_last` are the fields that experiments/030_boundary_surrogate/p1_procedure.py reads
    through its adapter from_rfi_label (last run and the run before it, whatever their state)."""
    all_runs = lab.get("runs", [])
    runs = [r for r in all_runs if r.get("ok", True)]
    last = runs[-1] if runs else {}
    return {"id": lab["id"], "verdict": lab.get("verdict"), "margin": lab.get("margin"),
            "margin_err": lab.get("margin_err"), "decided_by": lab.get("decided_by"),
            "margin_rho": margin_rho_of(last.get("rho")),
            "closure": max((r.get("closure", float("inf")) for r in all_runs), default=None),
            "closure_last": all_runs[-1].get("closure") if all_runs else None,
            "coeffs": all_runs[-1].get("coeffs") if all_runs else None,
            "coeffs_prev": all_runs[-2].get("coeffs") if len(all_runs) > 1 else None,
            "rung": lab.get("rung"), "prec": lab.get("prec"), "n_runs": len(all_runs),
            "ic_origin": lab.get("ic_origin"),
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


def sampling_stratum(row, strata):
    """Stratum of an orbit at the time of sampling, from its rung-0 label (stage A): the margin
    stratum when the verdict is decided, UNDECIDED when it is "undecided", None otherwise
    (label failed or sealed, or a margin that is exactly zero)."""
    v = row.get("verdict")
    if v == UNDECIDED:
        return UNDECIDED
    if v not in ("stable", "unstable"):
        return None
    return pl.stratum_of(row.get("margin"), strata)


def ladder_work(item):
    lc = item["cfg"]
    lab = labels.label_record(item["rec"], max_rung=int(item["max_rung"]), tol_pair=tuple(lc["tol_pair"]))
    return nf.jsonable(slim_label(lab))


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
        s = sampling_stratum(lab[r["id"]], sc["strata"])
        (by[s] if s else unassigned).append(r["id"])
    edges = block_edges(ctx["recs"], cfg["analysis"]["blocks"])
    recs = {r["id"]: r for r in ctx["recs"]}
    masses = {i: r["masses"] for i, r in recs.items()}
    rule = ctx["rule"]
    names = [s["name"] for s in sc["strata"]] + [UNDECIDED]       # stream index i: position in this list
    kind = {s["name"]: ("stable" if (s["lo"] is not None and s["lo"] >= 0) else "unstable") for s in sc["strata"]}
    kind[UNDECIDED] = UNDECIDED

    def n_for(name):
        """Orbits to draw from a stratum: sample.n_per_stratum by kind of stratum (linearly
        stable, linearly unstable, undecided), PROTOCOL section 7."""
        over = sc.get("n_per_stratum_override") or {}      # per-stratum count, PROTOCOL section 7
        return int(over[name]) if name in over else int(sc["n_per_stratum"][kind[name]])
    pop = {n: len(by[n]) for n in names}
    picks = []                                                    # (id, sampling stratum, draw)
    if rule == "stratified_margin":
        for i, name in enumerate(names):
            ids = sorted(by[name])
            take = min(n_for(name), len(ids))
            rng = pl.stable_rng(cfg["seed"], f"{ctx['source']}:{ctx['subset']}", i)
            pick = [ids[j] for j in rng.choice(len(ids), take, replace=False)] if take else []
            picks += [(oid, name, order) for order, oid in enumerate(pick)]
    elif rule.startswith("ids:"):
        want = [ln.strip() for ln in pathlib.Path(rule[4:]).read_text().splitlines() if ln.strip()]
        picks = [(oid, sampling_stratum(lab[oid], sc["strata"]), order) for order, oid in enumerate(want)]
    else:
        raise ValueError(f"unknown sample rule {rule}")
    # sampled orbits that are undecided at rung 0 go up the ladder (PROTOCOL section 3, item 2)
    todo = [{"id": oid, "rec": full_rec(recs[oid]), "cfg": cfg["labels"], "max_rung": sc["undecided_max_rung"]}
            for oid, name, _ in picks if name == UNDECIDED]
    pl.drop_error_lines(out / "ladder.jsonl", key="verdict")
    info = jobs.run(ladder_work, todo, out / "ladder.jsonl", workers=cfg["workers"]["other"], chunksize=1,
                    log_every=8)
    ladder = {r["id"]: r for r in pl.read_jsonl(out / "ladder.jsonl")}
    sample = []
    for oid, name, order in picks:
        first = lab[oid]
        final = ladder.get(oid, first) if name == UNDECIDED else first
        stratum = name
        if name == UNDECIDED and final.get("verdict") in ("stable", "unstable"):
            stratum = pl.stratum_of(final.get("margin"), sc["strata"]) or UNDECIDED
        m = final.get("margin")
        sample.append({"id": oid, "stratum_sampling": name, "stratum": stratum, "draw": order,
                       "margin_family": first.get("margin"), "verdict_family": first.get("verdict"),
                       "margin": m, "verdict": final.get("verdict"), "margin_err": final.get("margin_err"),
                       "margin_rho": final.get("margin_rho"), "label_prec": final.get("prec"),
                       "label_rung": final.get("rung"), "label_ic_origin": final.get("ic_origin"),
                       "S_bin": int(m is not None and math.isfinite(m) and m > 0),
                       "block": block_of(masses[oid], edges)})
    blocks_family = collections.Counter(block_of(masses[r["id"]], edges) for r in ctx["recs"])
    res = {"source": ctx["source"], "subset": ctx["subset"], "rule": rule, "seed": cfg["seed"],
           "n_per_stratum": sc["n_per_stratum"], "population": pop, "n_family": len(ctx["recs"]),
           "not_in_any_stratum": {"n": len(unassigned), "verdicts": dict(collections.Counter(
               str(lab[i].get("verdict")) for i in unassigned)), "ids": unassigned[:50]},
           "verdicts_family": dict(collections.Counter(str(r.get("verdict")) for r in lab.values())),
           "undecided_margin_strata": dict(collections.Counter(
               pl.stratum_of(r.get("margin"), sc["strata"]) or "none" for r in lab.values()
               if r.get("verdict") == UNDECIDED)),
           "ladder": {"max_rung": sc["undecided_max_rung"], "sent": len(todo),
                      "decided": int(sum(s["stratum_sampling"] == UNDECIDED and s["verdict"] in ("stable", "unstable")
                                         for s in sample)),
                      "still_undecided": int(sum(s["stratum_sampling"] == UNDECIDED
                                                 and s["verdict"] not in ("stable", "unstable") for s in sample))},
           "block_edges": edges, "block_population": dict(blocks_family), "sample": sample}
    pl.write_json(out / "sample.json", res)
    return {"n_sample": len(sample), "population": pop, "ladder": {k: res["ladder"][k] for k in
                                                                   ("sent", "decided", "still_undecided")},
            "skipped": info["skipped"], "ran": info["ran"]}


# ---------------------------------------------------------------------------------------------
# stage: labeller B on every sampled orbit (PROTOCOL section 3, item 3)
# ---------------------------------------------------------------------------------------------
def labeller_b_work(item):
    from rfi_b import labeller as lb
    bc = item["cfg"]
    t0 = time.process_time()
    try:
        r = lb.label_record(item["rec"], max_rung=int(bc["max_rung"]), mp_time_budget=bc["mp_time_budget"],
                            keep_runs=False)
        out = {k: r.get(k) for k in ("id", "verdict", "reason", "rung", "margin", "margin_err", "err_terms", "rho",
                                     "closure_cart", "active_term", "A", "B", "D", "s1", "s2", "sD",
                                     "dp_margin", "dp_closure_cart", "stopped", "error", "seconds")}
        out["status"] = "ok"
    except Exception as exc:  # noqa: BLE001
        out = {"id": item["id"], "status": "error", "verdict": None, "error": repr(exc)[:300]}
    out["cpu_seconds"] = time.process_time() - t0
    return nf.jsonable(out)


def stage_labeller_b(ctx):
    cfg, out = ctx["cfg"], ctx["out"]
    sample = json.loads((out / "sample.json").read_text())["sample"]
    recs = {r["id"]: r for r in ctx["recs"]}
    pl.drop_error_lines(out / "labeller_b.jsonl")
    items = [{"id": s["id"], "rec": full_rec(recs[s["id"]]), "cfg": cfg["labeller_b"]} for s in sample]
    return jobs.run(labeller_b_work, items, out / "labeller_b.jsonl", workers=cfg["workers"]["other"],
                    chunksize=1, log_every=50)


# ---------------------------------------------------------------------------------------------
# stage: prep (per sampled orbit)
# ---------------------------------------------------------------------------------------------
def _refine(rec, rc, mode=None):
    """Refinement with rfi.continuation at fixed masses. Collinear (Shanghai) parametrisation
    when the record is in that convention (equations `mode`, default refine.collinear_mode),
    else the full-state problem with the period and the rotation angle held.
    Returns (state, period, theta, info)."""
    mode = mode or rc["collinear_mode"]
    masses = np.asarray(rec["masses"], dtype=float)
    s0 = dyn.flatten(rec["q0"], rec["v0"])
    T, th = float(rec["period"]), float(rec["relative_rotation"])
    info = {"method": None, "converged": False, "iters": None, "residual": None, "error": None}
    try:
        try:
            y0, theta = co.CollinearProblem.from_record(rec)
            prob = co.CollinearProblem(theta, mode)
            info["method"] = "collinear_" + mode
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
            ref["tries"] = []
            # the configured equations first; if the result is not accepted, the full-period
            # equations (a family whose half-period symmetry differs is then still refined)
            for mode in dict.fromkeys([rc["collinear_mode"], "full"]):
                s1, T1, th1, info = _refine(rec, rc, mode)
                clo1 = dyn.closure_error(s1, masses, T1, 2, th1)
                shift = float(np.max(np.abs(s1 - s_cat)))
                # identity check: the refined orbit must be the catalogue orbit (small shift) and
                # close better over the FULL period
                ok = bool(info["converged"] and clo1 < clo_cat and shift <= rc["max_state_shift"])
                ref["tries"].append({"method": info["method"], "converged": info["converged"], "closure_refined": clo1,
                                     "state_shift": shift, "accepted": ok})
                ref.update({**info, "closure_refined": clo1, "state_shift": shift, "period_shift": T1 - T,
                            "theta_shift": th1 - th})
                if ok:
                    state, Tw, thw = s1, T1, th1
                    ref["accepted"] = True
                    break
                if not info["method"].startswith("collinear"):
                    break                      # the full-state problem has one formulation only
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
        out["S_bin_refined"] = int(margin is not None and math.isfinite(margin) and margin > 0)
        # S_bin of record: sign of labeller A's margin for the catalogue record (stage A, or the
        # ladder of stage B for orbits undecided at rung 0); the refined-state value is a check
        out["S_bin"] = int(item["S_bin"])
        # scores
        t0 = time.process_time()
        scores = {"S0_margin": margin, "S1_resdist": None, "S2_twist_reach": None, "S3_nf_radius": None,
                  "S4_combined": None, "S5_twist_cond": None}
        tw = {"status": "not_attempted_linearly_unstable"}
        if rec["dim"] != 2:
            tw = {"status": "not_attempted_not_planar"}
        elif out["S_bin"] == 1 or out["S_bin_refined"] == 1 or out["label"]["verdict"] == "undecided":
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
    items = [{"id": s["id"], "rec": slim_rec(recs[s["id"]]), "cfg": cfg, "S_bin": s["S_bin"]} for s in sample]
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


def extra_jobs(orb, cfg, run_cfg, tag, k_filter=None):
    """The extra neighbours at the rho that defines Y: numbers k = n_neighbours ... n_neighbours +
    extra.n - 1 at that rung, drawn from the SECOND seed stream (o3.extra.base_seed), so that
    the neighbours k < n_neighbours of every rung are exactly those of a run without extras."""
    o3 = cfg["o3"]
    ex = o3.get("extra") or {}
    if not ex.get("n"):
        return []
    j = pl.y_index(cfg)
    c = dict(run_cfg)
    c["base_seed"] = int(ex["base_seed"])
    if c["base_seed"] == int(o3["run"]["base_seed"]):
        raise RuntimeError("o3.extra.base_seed must differ from o3.run.base_seed")
    n0 = int(o3["n_neighbours"])
    return [{"id": f"{orb['id']}|{tag}|r{j}|k{k}", "orb": orb, "rho": float(o3["rho_ladder"][j]), "rho_index": j,
             "k": k, "cfg": dict(c)} for k in range(n0, n0 + int(ex["n"])) if k_filter is None or k_filter(k)]


def expected_neighbours(cfg):
    """Number of isotropic neighbours per orbit: per rung, plus the extras."""
    o3 = cfg["o3"]
    return len(o3["rho_ladder"]) * int(o3["n_neighbours"]) + int((o3.get("extra") or {}).get("n") or 0)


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
            orb = prep[s["id"]]["orb"]
            todo += nb.make_jobs(orb, o3["rho_ladder"], int(o3["n_neighbours"]), _run_cfg(cfg), tag="iso")
            todo += extra_jobs(orb, cfg, _run_cfg(cfg), "isox")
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
        step = int(rt["k_step"])                 # PROTOCOL section 7: every fourth neighbour index
        for s in sample:
            if s["id"] in prep:
                orb = prep[s["id"]]["orb"]
                js = nb.make_jobs(orb, o3["rho_ladder"], int(o3["n_neighbours"]), _run_cfg(cfg, tol=rt["tol"]), tag="tol")
                todo += [j for j in js if j["k"] % step == 0]
                todo += extra_jobs(orb, cfg, _run_cfg(cfg, tol=rt["tol"]), "tolx", k_filter=lambda k: k % step == 0)
        pl.drop_error_lines(out / "recheck_tol.jsonl")
        info["tol"] = jobs.run(neighbour_work, todo, out / "recheck_tol.jsonl", workers=cfg["workers"]["neighbours"],
                               chunksize=int(o3["chunksize"]), log_every=500)
    rm = cfg["recheck_mp"]
    if rm["enabled"]:
        stable = [s["id"] for s in sample if s["id"] in prep and prep[s["id"]]["S_bin"] == 1]
        n_orb = min(len(stable), max(1, int(math.ceil(rm["orbit_fraction"] * len(sample))))) if stable else 0
        rng = pl.stable_rng(cfg["seed"], f"{ctx['source']}:{ctx['subset']}:mp", 0)
        ladder = [float(r) for r in o3["rho_ladder"]]
        rho_idx = [min(range(len(ladder)), key=lambda j: abs(math.log(ladder[j] / float(v)))) for v in rm["rho_values"]]
        if any(abs(ladder[j] - float(v)) > 1e-9 * float(v) for j, v in zip(rho_idx, rm["rho_values"])):
            raise RuntimeError("recheck_mp.rho_values must be rungs of the ladder")
        chosen = [stable[i] for i in sorted(rng.choice(len(stable), n_orb, replace=False))] if n_orb else []
        todo = []
        for oid in chosen:
            for tag, over in (("mpref", {"n_periods": rm["n_periods"], "horizons": rm["horizons"]}),
                              ("mp", {"n_periods": rm["n_periods"], "horizons": rm["horizons"], "prec": rm["prec"],
                                      "tol": rm["tol"]})):
                js = nb.make_jobs(prep[oid]["orb"], o3["rho_ladder"], int(rm["k_below"]), _run_cfg(cfg, **over), tag=tag)
                todo += [j for j in js if j["rho_index"] in rho_idx]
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
    stable_strata = {s["name"] for s in cfg["sample"]["strata"] if s["lo"] is not None and s["lo"] >= 0}
    for s in sorted(sample, key=lambda s: (s["stratum"] or "", s["stratum_sampling"] or "", s["draw"])):
        if s["stratum"] not in stable_strata:
            continue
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
# stage: hcompress (F), hboundary (G), flags
# ---------------------------------------------------------------------------------------------
def stage_hcompress(ctx):
    cfg, out = ctx["cfg"], ctx["out"]
    sample = json.loads((out / "sample.json").read_text())["sample"]
    recs = {r["id"]: r for r in ctx["recs"]}
    pl.drop_error_lines(out / "hcompress.jsonl")
    items = [{"id": s["id"], "rec": slim_rec(recs[s["id"]]), "cfg": cfg["hcompress"]} for s in sample]
    return jobs.run(hcmod.work, items, out / "hcompress.jsonl", workers=cfg["workers"]["other"],
                    chunksize=1, log_every=50)


def stage_hboundary(ctx):
    cfg, out = ctx["cfg"], ctx["out"]
    key = inputs_sha([out / "labels.jsonl"], json.dumps(cfg["hboundary"], sort_keys=True)
                     + "".join(pl.sha256(q) for q in hbmod.CODE_FILES))
    if stage_is_done(out, "hboundary", key) and (out / "hboundary.json").exists():
        return {"skipped": 1, "ran": 0}
    lab = {r["id"]: r for r in pl.read_jsonl(out / "labels.jsonl")}
    rows = hbmod.family_rows(ctx["recs"], lab)
    res, pred = hbmod.evaluate(rows, cfg["hboundary"], cfg["sample"]["strata"])
    res["source"], res["subset"] = ctx["source"], ctx["subset"]
    pl.write_json(out / "hboundary.json", res)
    np.savez_compressed(out / "hboundary_predictions.npz", **pred)
    mark_done(out, "hboundary", key, {"sizes": list(res["sizes"])})
    return {"skipped": 0, "ran": 1, "sizes": list(res["sizes"]), "seconds": res["seconds"]}


def stage_flags(ctx):
    """Catalogue stability flags for the flag audit (descriptive result of PROTOCOL section 1).
    They are read here and nowhere else in this pipeline; no stage after this one reads the
    file except the analysis. Under the seal the loader strips them and the file says so."""
    out = ctx["out"]
    key = f"{ctx['source']}/{ctx['subset']}:{len(ctx['recs'])}:{bool(os.environ.get('RFI_UNSEAL_LOCKBOX'))}"
    if stage_is_done(out, "flags", key) and (out / "flags.json").exists():
        return {"skipped": 1, "ran": 0}
    flags, kinds = {}, collections.Counter()
    for r in ctx["recs"]:
        g = r.get("given") or {}
        v = g.get("linearly_stable")
        if isinstance(v, bool):
            flags[r["id"]] = v
        kinds[str(g.get("stability_kind"))] += 1
    res = {"source": ctx["source"], "subset": ctx["subset"], "n_records": len(ctx["recs"]),
           "field": "given.linearly_stable", "available": len(flags) > 0, "n_flags": len(flags),
           "sealed_records": int(sum(bool(r.get("sealed")) for r in ctx["recs"])),
           "stability_kind": dict(kinds), "flags": flags}
    pl.write_json(out / "flags.json", res)
    mark_done(out, "flags", key)
    return {"available": res["available"], "n_flags": len(flags), "skipped": 0, "ran": 1}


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
                 "(PROTOCOL.md section 4; RFI_UNSEAL_LOCKBOX is set by the coordinator, never here). "
                 "Nothing was loaded or computed.")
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
            "unsealed": bool(os.environ.get("RFI_UNSEAL_LOCKBOX")),
            "code_sha256": {**{f: pl.sha256(here / f) for f in ("run_regular_test.py", "lockbox_lib.py",
                                                                "stage_hcompress.py", "stage_hboundary.py")},
                            **{f"rfi/{q.name}": pl.sha256(q) for q in sorted((ROOT / "src" / "rfi").glob("*.py"))},
                            **{f"rfi_b/{q.name}": pl.sha256(q) for q in sorted((ROOT / "src" / "rfi_b").glob("*.py"))},
                            **{f"030/{q.name}": pl.sha256(q) for q in hbmod.CODE_FILES}},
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
    funcs = {"labels": stage_labels, "sample": stage_sample, "labeller_b": stage_labeller_b, "prep": stage_prep,
             "neighbours": stage_neighbours, "recheck": stage_recheck, "conversion": stage_conversion,
             "modewise": stage_modewise, "hcompress": stage_hcompress, "hboundary": stage_hboundary,
             "flags": stage_flags}
    log_path = out / "stages.jsonl"

    def tally(info, name):
        """Sum of the `name` counts of a stage's job reports (nested dicts)."""
        if not isinstance(info, dict):
            return 0
        v = info.get(name)
        own = int(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else 0
        return own + sum(tally(x, name) for x in info.values() if isinstance(x, dict))
    total = {"ran": 0, "skipped": 0, "failed": 0}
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
        ran, skipped = tally(info, "ran"), tally(info, "skipped")
        failed = len(info.get("failed_ids") or []) + sum(len(v.get("failed_ids") or []) for v in info.values()
                                                         if isinstance(v, dict))
        total["ran"] += ran
        total["skipped"] += skipped
        total["failed"] += failed
        print(f"[{time.strftime('%H:%M:%S')}] stage {st} done in {time.time() - t0:.0f} s: ran {ran}, "
              f"skipped {skipped}, failed {failed}: {json.dumps(nf.jsonable(info), default=str)[:300]}", flush=True)
    print(f"RESUME SUMMARY {a.source}/{a.subset}: jobs run now {total['ran']}, already done and skipped "
          f"{total['skipped']}, failed {total['failed']}", flush=True)
    if total["failed"]:
        sys.exit("some jobs failed twice; start the same command again to retry them")


if __name__ == "__main__":
    main()
