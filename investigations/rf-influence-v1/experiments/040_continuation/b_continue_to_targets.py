"""(2b) From ONE roadmap_case2 catalogue orbit, continue across the mass plane to 200 other
catalogue mass points and compare with the catalogue states.

Usage:  .env/bin/python experiments/040_continuation/b_continue_to_targets.py [n_targets]

Seed: the catalogue orbit at (m1, m2) = (10.0, 5.0). Targets: 200 catalogue rows drawn with a
fixed seed. Path: the straight segment in the (m1, m2) plane from the seed to the target
(pseudo-arclength continuation; m3 = 1). If the straight segment fails, two L-shaped paths are
tried. At the target the continued orbit is compared with (i) the catalogue row as printed and
(ii) the catalogue row after Newton refinement at fixed masses.
Outputs: results/040_continuation/targets200.jsonl, targets200_summary.json.
"""
import sys

import numpy as np

import common
from rfi import continuation as co
from rfi import jobs

SEED_ID = "liliao_large:roadmap_case2:10.0000_5.0000"
SAME_TOL = 1e-9


def _follow(problem, y, m_from, m_to):
    path = co.MassPath.between(m_from, m_to)
    res = co.continue_path(problem, path, y, 0.0, 1.0, ds=0.05, ds_max=0.25, max_steps=1500)
    return res


def work(item):
    seed, tgt = item["seed"], item["target"]
    out = {"id": tgt["id"], "masses": tgt["masses"]}
    try:
        y0, theta = co.CollinearProblem.from_record(seed)
        yt, _ = co.CollinearProblem.from_record(tgt)
        pb = co.CollinearProblem(theta, "half")
        ms, mt = np.asarray(seed["masses"], float), np.asarray(tgt["masses"], float)
        routes = {"straight": [mt],
                  "L_m1_first": [np.array([mt[0], ms[1], 1.0]), mt],
                  "L_m2_first": [np.array([ms[0], mt[1], 1.0]), mt]}
        out["attempts"] = []
        final = None
        for name, legs in routes.items():
            y, m = y0, ms
            ok, npts, rej, events, keys, margins = True, 0, {}, [], set(), []
            for leg in legs:
                res = _follow(pb, y, m, leg)
                npts += len(res["points"])
                for k, v in res["rejections"].items():
                    rej[k] = rej.get(k, 0) + v
                events += [dict(e, masses=res["points"][e["i"]]["masses"]) for e in res["events"]]
                keys |= {p["fp"]["key"] for p in res["points"] if p.get("fp")}
                margins += [[p["masses"][0], p["masses"][1], p["stab"]["margin"]] for p in res["points"] if p.get("stab")]
                if res["status"] != "reached":
                    ok = False
                    out["attempts"].append({"route": name, "status": res["status"], "points": npts})
                    break
                y, m = np.array(res["points"][-1]["y"]), leg
            if ok:
                out["attempts"].append({"route": name, "status": "reached", "points": npts})
                final = {"route": name, "y": [float(v) for v in y], "points": npts, "rejections": rej,
                         "events": events, "fingerprints": sorted(keys), "path_margins": margins,
                         "stab": res["points"][-1]["stab"], "fp": res["points"][-1]["fp"]["key"]}
                break
        if final is None:
            out["status"] = "not_reached"
            return out
        out["status"] = "reached"
        out.update(final)
        rc = co.refine(pb, yt, mt)
        yr = np.asarray(rc["y"], float)
        yc = np.asarray(final["y"])
        out["y_catalogue"] = [float(v) for v in yt]
        out["y_catalogue_refined"] = [float(v) for v in yr]
        out["diff_vs_catalogue"] = [float(v) for v in (yc - yt)]
        out["diff_vs_refined"] = [float(v) for v in (yc - yr)]
        out["same_orbit"] = bool(np.max(np.abs(yc - yr)) < SAME_TOL)
        st_cat = co.stability(pb.state(yt, mt), mt, yt[3], theta)
        out["margin_catalogue_state"] = st_cat["margin"]
        out["margin_continued"] = final["stab"]["margin"]
        out["closure_catalogue_state"] = st_cat["closure"]
        out["closure_continued"] = final["stab"]["closure"]
    except Exception as exc:  # noqa: BLE001
        out["status"] = "error"
        out["error"] = repr(exc)[:300]
    return out


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 200
    recs = common.load_dev()
    byid = {r["id"]: r for r in recs}
    seed = common.slim(byid[SEED_ID])
    rng = np.random.default_rng(common.SEED + 1)
    pool = [r for r in recs if r["id"] != SEED_ID]
    idx = sorted(rng.choice(len(pool), n, replace=False).tolist())
    items = [{"id": pool[i]["id"], "seed": seed, "target": common.slim(pool[i])} for i in idx]
    out = common.OUT / "targets200.jsonl"
    print(jobs.run(work, items, out, workers=common.WORKERS, chunksize=1, log_every=50))
    rows = jobs.read(out)
    ok = [r for r in rows if r["status"] == "reached"]
    import collections
    dcat = np.array([max(abs(v) for v in r["diff_vs_catalogue"]) for r in ok])
    dref = np.array([max(abs(v) for v in r["diff_vs_refined"]) for r in ok])
    dT = np.array([abs(r["diff_vs_refined"][3]) for r in ok])
    dmg = np.array([abs(r["margin_continued"] - r["margin_catalogue_state"]) for r in ok])
    pct = lambda a: {"min": float(a.min()), "median": float(np.median(a)), "p95": float(np.percentile(a, 95)),  # noqa: E731
                     "max": float(a.max())}
    m = np.array([r["masses"][:2] for r in rows])
    summ = {
        "seed": SEED_ID, "n_targets": len(rows),
        "status": dict(collections.Counter(r["status"] for r in rows)),
        "route": dict(collections.Counter(r["route"] for r in ok)),
        "same_orbit": int(sum(r["same_orbit"] for r in ok)), "same_tol": SAME_TOL,
        "diff_vs_catalogue_as_printed": pct(dcat), "diff_vs_refined_catalogue": pct(dref),
        "period_diff_vs_refined": pct(dT),
        "margin_diff_vs_catalogue_state": pct(dmg),
        "margin_sign_differs": [r["id"] for r in ok
                                if (r["margin_continued"] > 0) != (r["margin_catalogue_state"] > 0)],
        "points_per_path": pct(np.array([r["points"] for r in ok], float)),
        "rejections_total": {k: int(sum(r["rejections"].get(k, 0) for r in ok))
                             for k in ("newton", "corr_dist", "angle", "fingerprint")},
        "fingerprints_seen": dict(collections.Counter(k for r in ok for k in r["fingerprints"])),
        "paths_with_stability_change": int(sum(any(e["type"] == "stability_change" for e in r["events"]) for r in ok)),
        "paths_with_fold": int(sum(any(e["type"] == "fold" for e in r["events"]) for r in ok)),
        "target_mass_range": {"m1": [float(m[:, 0].min()), float(m[:, 0].max())],
                              "m2": [float(m[:, 1].min()), float(m[:, 1].max())]},
        "not_reached_ids": [r["id"] for r in rows if r["status"] != "reached"],
        "closure_continued": pct(np.array([r["closure_continued"] for r in ok])),
        "closure_catalogue_state": pct(np.array([r["closure_catalogue_state"] for r in ok])),
    }
    common.dump(summ, "targets200_summary.json")
    for k, v in summ.items():
        print(k, v)
