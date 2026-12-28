"""Experiment 080, post-freeze part of H-boundary (PROTOCOL.md sections 1, 4 and 7).

    .env/bin/python experiments/080_lockbox/postfreeze.py --source S --subset U \
        --config experiments/080_lockbox/config_lockbox.json --run RUN_DIR --out RUN_DIR/postfreeze

Three stages (each resumable; `--stages targets,generate,score`):

  targets   From the family's MASS POINTS only (no label, no flag): the lattice of mass points
            (m1, m2) = (i L, j L), L = postfreeze.lattice_step, that lie OUTSIDE the bounding box
            of the catalogue's mass points, within postfreeze.max_log_distance of that box in
            (ln m1, ln m2) (Euclidean distance to the rectangle), and farther than
            postfreeze.skip_radius_grid_steps catalogue grid steps from every catalogue row
            (Euclidean distance in (m1, m2)). A point on the edge of the box counts as inside.
            m3 is the family's (it must be the same for every row). With postfreeze.max_targets
            set (smoke test only) the targets nearest to a catalogue row are kept.
            Seeds: for each target the catalogue rows nearest to it in (ln m1, ln m2).
                                                                           -> targets.json
  generate  Per target: refine the seed at its own masses (rfi.continuation.CollinearProblem,
            theta of the record; half-period equations first, accepted only if the refined
            state also closes after the FULL period and stays within the identity bound of the
            catalogue state; otherwise the full-period equations; otherwise the next seed),
            follow the family along a straight segment of the mass plane to the target (then
            two L-shaped routes, as experiments/040_continuation/e_generate_postfreeze.py),
            refine at the target, check the full-period closure and the fingerprint, and label
            the orbit with labeller A (rfi.labels.label_record).
            No stability quantity is computed for a seed or for an orbit on the way.
                                                         -> generated.jsonl, orbits.jsonl
  score     P1 and the label-only baselines, fitted to the catalogue anchors exactly as in
            stage G (stage_hboundary.evaluate), scored on the generated orbits with a decided
            verdict and the family's fingerprint.       -> postfreeze_scores.json, MANIFEST.json

The collinear convention of data/liliao_large/PROVENANCE.md (r1 = (x1, 0), r2 = (1, 0),
r3 = (0, 0), velocities along y) is the one rfi.continuation.CollinearProblem implements; theta
is read from the record, so theta = 0 needs no special case. A start on the x axis with
velocities along y lies on the fixed set of the reversing symmetry (mirror in the x axis,
reverse time). If the orbit closes after T up to a rotation by theta, the state at T/2 turned
back by theta/2 lies on that set again, and the converse holds: so the half-period equations
are equivalent to closure for such a start whatever theta is. The code does not rely on this
argument: a half-period refinement is accepted only when the full-period closure confirms it.

Lock-box rule: refuses a subset whose tier is not "dev" unless RFI_UNSEAL_LOCKBOX is set by an
authorised opening, before loading anything (PROTOCOL section 4 allows lock-box orbits as
continuation seeds after opening 1).
"""
from __future__ import annotations

import argparse
import collections
import datetime
import json
import math
import os
import pathlib
import platform
import sys
import time

import lockbox_lib as pl
from lockbox_lib import ROOT

import numpy as np  # noqa: E402

from rfi import catalog, continuation as co, dynamics as dyn, jobs, labels  # noqa: E402
from rfi import normal_form as nf  # noqa: E402

import run_regular_test as RT  # noqa: E402
import stage_hboundary  # noqa: E402

STAGES = ("targets", "generate", "score")
EPS = 1e-9


# ---------------------------------------------------------------------------------------------
# targets (masses only)
# ---------------------------------------------------------------------------------------------
def build_targets(recs, cfg):
    from scipy.spatial import cKDTree
    pf, h = cfg["postfreeze"], float(cfg["hboundary"]["grid_step"])
    recs = sorted(recs, key=lambda r: r["id"])
    m = np.array([r["masses"] for r in recs], dtype=float)
    m3 = float(m[0, 2])
    if np.max(np.abs(m[:, 2] - m3)) > 1e-12:
        raise RuntimeError("the family does not have one value of m3; the lattice rule does not apply")
    lo, hi = m[:, :2].min(0), m[:, :2].max(0)
    L, D = float(pf["lattice_step"]), float(pf["max_log_distance"])
    radius = float(pf["skip_radius_grid_steps"]) * h
    tree_m, tree_l = cKDTree(m[:, :2]), cKDTree(np.log(m[:, :2]))
    nseed = int(pf["n_seed_candidates"])
    cand, counts = [], collections.Counter()
    i_lo, i_hi = int(math.floor(lo[0] * math.exp(-D) / L)), int(math.ceil(hi[0] * math.exp(D) / L))
    j_lo, j_hi = int(math.floor(lo[1] * math.exp(-D) / L)), int(math.ceil(hi[1] * math.exp(D) / L))
    for i in range(max(i_lo, 1), i_hi + 1):
        for j in range(max(j_lo, 1), j_hi + 1):
            m1, m2 = round(i * L, 12), round(j * L, 12)
            counts["lattice_points_examined"] += 1
            if lo[0] - EPS <= m1 <= hi[0] + EPS and lo[1] - EPS <= m2 <= hi[1] + EPS:
                counts["inside_box"] += 1
                continue
            du = max(math.log(lo[0] / m1), 0.0, math.log(m1 / hi[0]))
            dv = max(math.log(lo[1] / m2), 0.0, math.log(m2 / hi[1]))
            dbox = math.hypot(du, dv)
            if dbox > D + EPS:
                counts["beyond_log_distance"] += 1
                continue
            drow = float(tree_m.query([m1, m2])[0])
            if drow <= radius + EPS:
                counts["within_skip_radius_of_a_row"] += 1
                continue
            dl, il = tree_l.query(np.log([m1, m2]), k=min(nseed, len(recs)))
            dl, il = np.atleast_1d(dl), np.atleast_1d(il)
            order = sorted(range(len(il)), key=lambda q: (round(float(dl[q]), 12), recs[int(il[q])]["id"]))
            cand.append({"masses": [m1, m2, m3], "log_distance_to_box": dbox, "distance_to_nearest_row": drow,
                         "log_distance_to_nearest_row": float(dl[order[0]]),
                         "seed_ids": [recs[int(il[q])]["id"] for q in order]})
    counts["candidates"] = len(cand)
    if pf.get("max_targets"):
        cand.sort(key=lambda c: (round(c["log_distance_to_nearest_row"], 12), c["masses"][0], c["masses"][1]))
        cand = cand[: int(pf["max_targets"])]
    cand.sort(key=lambda c: (c["masses"][0], c["masses"][1]))
    for k, c in enumerate(cand):
        c["id"] = f"t{k:05d}"
    return {"n_family": len(recs), "m3": m3, "box": {"m1": [float(lo[0]), float(hi[0])], "m2": [float(lo[1]), float(hi[1])]},
            "lattice_step": L, "max_log_distance": D, "catalogue_grid_step": h, "skip_radius": radius,
            "max_targets": pf.get("max_targets"), "counts": dict(counts), "n_targets": len(cand), "targets": cand}


# ---------------------------------------------------------------------------------------------
# generate (one target)
# ---------------------------------------------------------------------------------------------
def refine_seed(seed, pf):
    """Refined unknown vector of a seed at its own masses, with the equations that were used.
    Half-period equations first; they are accepted only if Newton converged, the refined state
    closes after the full period, and it is the catalogue orbit (identity bound). Otherwise the
    full-period equations under the same conditions. Returns (y, theta, mode, info) or
    (None, theta, None, info)."""
    y0, theta = co.CollinearProblem.from_record(seed)
    ms = np.asarray(seed["masses"], dtype=float)
    z_cat = dyn.flatten(seed["q0"], seed["v0"])
    hp = co.half_period_test(z_cat, ms, y0[3], theta)
    info = {"closure_catalogue": float(dyn.closure_error(z_cat, ms, y0[3], 2, theta)),
            "half_period_offaxis": hp["offaxis"], "half_period_ratio": hp["ratio"], "tries": []}
    for mode in ("half", "full"):
        pb = co.CollinearProblem(theta, mode)
        try:
            r = co.refine(pb, y0, ms)
            y = np.asarray(r["y"], dtype=float)
            z = np.asarray(pb.state(y, ms), dtype=float)
            clo = float(dyn.closure_error(z, ms, float(y[3]), 2, theta))
            shift = float(max(np.max(np.abs(z - z_cat)), abs(y[3] - y0[3])))
            ok = bool(r["converged"]) and clo <= float(pf["seed_closure_max"]) and shift <= float(pf["seed_max_state_shift"])
            info["tries"].append({"mode": mode, "converged": bool(r["converged"]), "residual": float(r["residual"]),
                                  "closure_full_period": clo, "shift": shift, "accepted": ok})
            if ok:
                return y, theta, mode, info
        except Exception as exc:  # noqa: BLE001
            info["tries"].append({"mode": mode, "error": repr(exc)[:200], "accepted": False})
    return None, theta, None, info


def generate_work(item):
    pf, mt = item["cfg"]["postfreeze"], np.asarray(item["target"], dtype=float)
    cc = pf["continuation"]
    out = {"id": item["id"], "target": [float(v) for v in mt], "seeds_tried": []}
    t0 = time.process_time()
    try:
        final = None
        for seed in item["seeds"]:
            y0, theta, mode, sinfo = refine_seed(seed, pf)
            entry = {"seed_id": seed["id"], "seed": sinfo, "mode": mode, "attempts": []}
            out["seeds_tried"].append(entry)
            if y0 is None:
                continue
            pb = co.CollinearProblem(theta, mode)
            ms = np.asarray(seed["masses"], dtype=float)
            fp_seed = co.fingerprint(pb.state(y0, ms), ms, float(y0[3]), theta)["key"]
            entry["fingerprint_seed"] = fp_seed
            routes = {"straight": [mt], "L_m1_first": [np.array([mt[0], ms[1], ms[2]]), mt],
                      "L_m2_first": [np.array([ms[0], mt[1], ms[2]]), mt]}
            for name, legs in routes.items():
                y, m, npts, keys, ok = y0, ms, 0, set(), True
                for leg in legs:
                    if np.max(np.abs(np.asarray(leg) - m)) == 0.0:
                        continue                     # an L-shaped route with one empty leg
                    top = {"lam": 0.0}

                    def stop(pt, top=top):
                        # the branch folded and moves away from the target (as in experiment 040)
                        top["lam"] = max(top["lam"], pt["lam"])
                        if pt["lam"] < top["lam"] - cc["turn_back_limit"] or pt["lam"] < -cc["turn_back_limit"]:
                            return "turned_back"
                        return None
                    res = co.continue_path(pb, co.MassPath.between(m, leg), y, 0.0, 1.0, ds=cc["ds"],
                                           ds_max=cc["ds_max"], max_steps=int(cc["max_steps"]),
                                           with_stability=False, stop=stop)
                    npts += len(res["points"])
                    keys |= {p["fp"]["key"] for p in res["points"] if p.get("fp")}
                    if res["status"] != "reached":
                        ok = False
                        entry["attempts"].append({"route": name, "status": res["status"], "points": npts,
                                                  "stopped_at": res["points"][-1]["masses"] if res["points"] else None})
                        break
                    y, m = np.array(res["points"][-1]["y"]), np.asarray(leg, dtype=float)
                if ok:
                    entry["attempts"].append({"route": name, "status": "reached", "points": npts})
                    final = {"route": name, "y": y, "fingerprints": sorted(keys), "seed": seed, "theta": theta,
                             "mode": mode, "pb": pb, "fp_seed": fp_seed}
                    break
            if final is not None:
                break
        if final is None:
            out["status"] = "not_reached" if any(e["mode"] for e in out["seeds_tried"]) else "seed_failed"
            out["cpu_seconds"] = time.process_time() - t0
            return nf.jsonable(out)
        pb, theta, seed = final["pb"], final["theta"], final["seed"]
        r = co.refine(pb, final["y"], mt)
        y = np.asarray(r["y"], dtype=float)
        z0 = np.asarray(pb.state(y, mt), dtype=float)
        clo = float(dyn.closure_error(z0, mt, float(y[3]), 2, theta))
        other = "full" if final["mode"] == "half" else "half"
        try:
            ro = co.refine(co.CollinearProblem(theta, other), y, mt)
            moved = float(np.max(np.abs(np.asarray(ro["y"], dtype=float) - y)))
        except Exception as exc:  # noqa: BLE001
            moved = None
            out["other_mode_error"] = repr(exc)[:200]
        fp = co.fingerprint(z0, mt, float(y[3]), theta)
        hp = co.half_period_test(z0, mt, float(y[3]), theta)
        out.update({"mode": final["mode"], "route": final["route"], "seed_id": seed["id"],
                    "newton": {"converged": bool(r["converged"]), "residual": float(r["residual"]), "iters": int(r["iters"]),
                               "other_equations": other, "other_equations_moved_by": moved},
                    "closure_full_period": clo, "fingerprint": fp["key"], "fingerprint_seed": final["fp_seed"],
                    "same_fingerprint": bool(fp["key"] == final["fp_seed"]),
                    "fingerprints_on_path": final["fingerprints"], "dmin": fp["dmin"],
                    "half_ratio": hp["ratio"], "half_offaxis": hp["offaxis"]})
        if not (bool(r["converged"]) and clo <= float(pf["generated_closure_max"])):
            out["status"] = "not_converged"
            out["cpu_seconds"] = time.process_time() - t0
            return nf.jsonable(out)
        tag = "%s_%s" % (repr(float(mt[0])), repr(float(mt[1])))
        rec = {"id": f"postfreeze:{item['source']}:{item['subset']}:{tag}", "source": "continuation", "dim": 2,
               "masses": [float(v) for v in mt], "q0": z0[:6].reshape(3, 2).tolist(), "v0": z0[6:].reshape(3, 2).tolist(),
               "period": float(y[3]), "relative_rotation": float(theta), "tier": "post-freeze",
               "ic_strings": {"convention": "planar_collinear_x1_v1_v2", "m1": repr(float(mt[0])),
                              "m2": repr(float(mt[1])), "m3": repr(float(mt[2])), "x1": repr(float(y[0])),
                              "v1": repr(float(y[1])), "v2": repr(float(y[2])), "T": repr(float(y[3])),
                              "theta": repr(float(theta))},
               "given": {"generated_by": "experiments/080_lockbox/postfreeze.py", "family_seed": seed["id"],
                         "route": final["route"], "equations": final["mode"]}}
        lab = labels.label_record(rec, max_rung=int(pf["label_max_rung"]), tol_pair=tuple(item["cfg"]["labels"]["tol_pair"]))
        out["record"] = rec
        out["label"] = RT.slim_label(lab)
        out["status"] = "generated"
    except Exception as exc:  # noqa: BLE001
        out["status"] = "error"
        out["error"] = repr(exc)[:300]
    out["cpu_seconds"] = time.process_time() - t0
    return nf.jsonable(out)


# ---------------------------------------------------------------------------------------------
# score
# ---------------------------------------------------------------------------------------------
DIST_BINS = (0.0, 0.05, 0.1, 0.2)     # log distance to the box, for the breakdown only


def score(recs, run_dir, out, cfg, gen):
    lab = {r["id"]: r for r in pl.read_jsonl(run_dir / "labels.jsonl")}
    if len(lab) < len(recs):
        raise RuntimeError("labels.jsonl of the run folder does not cover the family; run stage A first")
    rows = stage_hboundary.family_rows(recs, lab)
    good = [g for g in gen if g["status"] == "generated"]
    use = [g for g in good if g.get("same_fingerprint")]
    res = {"n_generated": len(good), "n_other_fingerprint_excluded": len(good) - len(use),
           "verdicts_generated": dict(collections.Counter(str(g["label"]["verdict"]) for g in use))}
    if not use:
        res["note"] = "no generated orbit to score"
        return res
    mg = np.array([g["label"]["margin"] if g["label"]["margin"] is not None else np.nan for g in use], dtype=float)
    ab = np.array([(g["label"]["coeffs"] or [np.nan, np.nan]) for g in use], dtype=float)
    decided = np.array([g["label"]["verdict"] in ("stable", "unstable") for g in use])
    extra = {"masses": np.array([g["target"] for g in use], dtype=float), "stable": mg > 0, "decided": decided,
             "margin": mg, "a": ab[:, 0], "b": ab[:, 1]}
    ev, pred = stage_hboundary.evaluate(rows, cfg["hboundary"], cfg["sample"]["strata"], extra)
    res["evaluation"] = ev
    # consistency with stage G: the catalogue scores must be the ones already written
    hbf = run_dir / "hboundary.json"
    if hbf.exists():
        old = json.loads(hbf.read_text())
        same = {}
        for n, s in ev["sizes"].items():
            o = (old.get("sizes") or {}).get(n)
            same[n] = None if o is None else bool(
                o["P1"]["scores"]["nonanchor"] == json.loads(json.dumps(s["P1"]["scores"]["nonanchor"], default=pl._default))
                and o["best_baseline"] == s["best_baseline"])
        res["catalogue_scores_equal_stage_G"] = same
    # P1 by distance from the box, and with the undecided orbits counted three ways
    N = len(rows["id"])
    dist = np.array([next(t["log_distance_to_box"] for t in [g["target_info"]]) for g in use])
    res["p1_breakdown"] = {}
    for n in ev["sizes"]:
        ph = pred[f"margin_hat_{n}"][N:] > 0
        y = mg > 0
        b = {"decided_only": _conf(y[decided], ph[decided]),
             "undecided_counted_stable": _conf(np.where(decided, y, True), ph),
             "undecided_counted_unstable": _conf(np.where(decided, y, False), ph), "by_log_distance_to_box": []}
        for lo, hi in zip(DIST_BINS[:-1], DIST_BINS[1:]):
            k = decided & (dist > lo) & (dist <= hi + EPS)
            b["by_log_distance_to_box"].append({"lo": lo, "hi": hi, **_conf(y[k], ph[k])})
        res["p1_breakdown"][n] = b
    np.savez_compressed(out / "postfreeze_predictions.npz", target=extra["masses"], margin=mg, decided=decided,
                        **{k: v[N:] for k, v in pred.items() if k.startswith(("a_hat", "b_hat", "margin_hat"))})
    return res


def _conf(y, p):
    import bs_lib
    c = bs_lib.confusion(np.asarray(y, bool), np.asarray(p, bool))
    return {k: (None if isinstance(v, float) and not math.isfinite(v) else v) for k, v in c.items()}


# ---------------------------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--source", required=True)
    ap.add_argument("--subset", required=True)
    ap.add_argument("--config", required=True)
    ap.add_argument("--run", required=True, help="output folder of run_regular_test.py (stage A labels)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--stages", default=",".join(STAGES))
    a = ap.parse_args()

    tier = catalog.tier(a.source, a.subset)
    if tier != "dev" and not os.environ.get("RFI_UNSEAL_LOCKBOX"):
        sys.exit(f"REFUSED before loading: {a.source}/{a.subset} has tier '{tier}'. Post-freeze orbits are generated "
                 "from a sealed family only after an authorised opening (PROTOCOL.md section 4; RFI_UNSEAL_LOCKBOX "
                 "is set by the coordinator, never here). Nothing was loaded or computed.")
    cfg_path = pathlib.Path(a.config).resolve()
    cfg = json.loads(cfg_path.read_text())
    run_dir, out = pathlib.Path(a.run).resolve(), pathlib.Path(a.out).resolve()
    used = json.loads((run_dir / "config_used.json").read_text())
    if used["config_sha256"] != pl.sha256(cfg_path) or (used["source"], used["subset"]) != (a.source, a.subset):
        sys.exit("REFUSED: the run folder was made with another config or another family")
    out.mkdir(parents=True, exist_ok=True)
    stages = [s for s in a.stages.split(",") if s]
    bad = [s for s in stages if s not in STAGES]
    if bad:
        sys.exit(f"unknown stages {bad}; known: {STAGES}")
    recs = catalog.load(a.source, a.subset)
    by = {r["id"]: r for r in recs}
    total = {"ran": 0, "skipped": 0}
    here = pathlib.Path(__file__).resolve().parent

    if "targets" in stages:
        key = f"{pl.sha256(cfg_path)}:{len(recs)}"
        if RT.stage_is_done(out, "targets", key) and (out / "targets.json").exists():
            total["skipped"] += 1
        else:
            tg = build_targets(recs, cfg)
            pl.write_json(out / "targets.json", tg)
            RT.mark_done(out, "targets", key)
            total["ran"] += 1
            print(f"targets: {tg['n_targets']} ({tg['counts']})", flush=True)
    tg = json.loads((out / "targets.json").read_text())

    if "generate" in stages:
        pl.drop_error_lines(out / "generated.jsonl")
        items = [{"id": t["id"], "target": t["masses"], "seeds": [RT.slim_rec(by[i]) for i in t["seed_ids"]],
                  "cfg": {"postfreeze": cfg["postfreeze"], "labels": cfg["labels"]}, "source": a.source,
                  "subset": a.subset} for t in tg["targets"]]
        info = jobs.run(generate_work, items, out / "generated.jsonl", workers=cfg["workers"]["other"], chunksize=1,
                        log_every=100)
        total["ran"] += info["ran"]
        total["skipped"] += info["skipped"]
        print(f"generate: {json.dumps(info)[:300]}", flush=True)
    tinfo = {t["id"]: t for t in tg["targets"]}
    gen = sorted(pl.read_jsonl(out / "generated.jsonl"), key=lambda g: g["id"])
    for g in gen:
        g["target_info"] = tinfo[g["id"]]

    if "score" in stages:
        with (out / "orbits.jsonl").open("w") as fh:
            for g in gen:
                if g["status"] == "generated":
                    rec = dict(g["record"])
                    rec.update({"label": g["label"], "fingerprint": g["fingerprint"],
                                "same_fingerprint": g["same_fingerprint"], "closure_full_period": g["closure_full_period"],
                                "log_distance_to_box": g["target_info"]["log_distance_to_box"]})
                    fh.write(json.dumps(rec) + "\n")
        key = RT.inputs_sha([out / "orbits.jsonl", run_dir / "labels.jsonl"], pl.sha256(cfg_path)
                            + "".join(pl.sha256(q) for q in stage_hboundary.CODE_FILES))
        if RT.stage_is_done(out, "score", key) and (out / "postfreeze_scores.json").exists():
            total["skipped"] += 1
        else:
            t0 = time.time()
            res = score(recs, run_dir, out, cfg, gen)
            res["seconds"] = time.time() - t0
            pl.write_json(out / "postfreeze_scores.json", res)
            import heyoka
            status = collections.Counter(g["status"] for g in gen)
            manifest = {
                "what": "post-freeze orbits generated by continuation in the masses, outside the catalogue's mass box",
                "written_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
                "command": " ".join(sys.argv), "source": a.source, "subset": a.subset, "tier_of_family": tier,
                "unsealed": bool(os.environ.get("RFI_UNSEAL_LOCKBOX")),
                "config_file": str(cfg_path), "config_sha256": pl.sha256(cfg_path), "settings": cfg["postfreeze"],
                "box": tg["box"], "m3": tg["m3"], "lattice_step": tg["lattice_step"],
                "max_log_distance": tg["max_log_distance"], "catalogue_grid_step": tg["catalogue_grid_step"],
                "skip_radius": tg["skip_radius"], "lattice_counts": tg["counts"], "n_targets": tg["n_targets"],
                "status_counts": dict(status),
                "equations_used": dict(collections.Counter(str(g.get("mode")) for g in gen if g["status"] == "generated")),
                "verdict_counts": dict(collections.Counter(str(g["label"]["verdict"]) for g in gen if g["status"] == "generated")),
                "same_fingerprint_counts": dict(collections.Counter(str(g.get("same_fingerprint")) for g in gen
                                                                    if g["status"] == "generated")),
                "targets": [{"id": g["id"], "masses": g["target"], "status": g["status"],
                             "log_distance_to_box": g["target_info"]["log_distance_to_box"],
                             "distance_to_nearest_row": g["target_info"]["distance_to_nearest_row"],
                             "seed_id": g.get("seed_id"), "route": g.get("route"), "equations": g.get("mode"),
                             "verdict": (g.get("label") or {}).get("verdict"), "margin": (g.get("label") or {}).get("margin"),
                             "closure_full_period": g.get("closure_full_period"),
                             "same_fingerprint": g.get("same_fingerprint"), "error": g.get("error")} for g in gen],
                "files_sha256": {f: pl.sha256(out / f) for f in ("targets.json", "generated.jsonl", "orbits.jsonl",
                                                                 "postfreeze_scores.json")},
                "code_sha256": {**{f: pl.sha256(here / f) for f in ("postfreeze.py", "stage_hboundary.py",
                                                                    "run_regular_test.py", "lockbox_lib.py")},
                                **{f"src/rfi/{n}": pl.sha256(ROOT / "src" / "rfi" / n)
                                   for n in ("continuation.py", "labels.py", "stability.py", "dynamics.py", "catalog.py")},
                                **{f"030/{q.name}": pl.sha256(q) for q in stage_hboundary.CODE_FILES}},
                "versions": {"python": platform.python_version(), "heyoka": heyoka.__version__, "numpy": np.__version__},
                "cpu_seconds_generate": float(sum(g.get("cpu_seconds") or 0.0 for g in gen)),
                "notes": ["labels: labeller A, rfi.labels.label_record, rung set by postfreeze.label_max_rung",
                          "stability refers to perturbations in the plane",
                          "no stability quantity was computed for seeds or for orbits on the continuation paths",
                          "ids are built from repr() of the target masses"]}
            pl.write_json(out / "MANIFEST.json", manifest)
            RT.mark_done(out, "score", key)
            total["ran"] += 1
            print(f"score: status {dict(status)}; verdicts {manifest['verdict_counts']}", flush=True)
    print(f"RESUME SUMMARY postfreeze {a.source}/{a.subset}: jobs run now {total['ran']}, already done and skipped "
          f"{total['skipped']}", flush=True)


if __name__ == "__main__":
    main()
