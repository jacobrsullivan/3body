"""(4) Generator of "post-freeze" orbits: refined orbits with margins at mass points that a
catalogue does not cover, obtained by continuation from one catalogue orbit of the family.

Usage (from the investigation root):
    .env/bin/python experiments/040_continuation/e_generate_postfreeze.py \
        --source liliao_large --subset roadmap_case2 \
        --seed-id liliao_large:roadmap_case2:10.0000_5.0000 \
        --targets-file experiments/040_continuation/postfreeze_test_targets.csv --tag test_case2

Targets: a CSV with a header line "m1,m2" (m3 is taken from the seed), or --targets "m1,m2;m1,m2".
A target is REFUSED when a catalogue row lies within --coverage-radius of it in the (m1, m2)
plane (default 2 x the catalogue's grid step), so that only uncovered mass points are produced.

What is written to results/040_continuation/postfreeze_<tag>/ :
  orbits.jsonl    one record per generated orbit in the campaign record layout (id, masses, q0,
                  v0, period, relative_rotation, ic_strings) with tier "post-freeze", the label
                  (margin, error estimate, verdict from two integrator tolerances, coefficients
                  a, b, indices), closure, fingerprint and how it was reached
  MANIFEST.json   exactly what was asked and what was generated: command line, seed, every
                  target with its status, counts, SHA-256 of orbits.jsonl and of the code files
                  used, package versions, settings

Data tiers. The seed is loaded through rfi.catalog.load. For a seed outside the development
tier the script stops unless --authorised-by "<logbook entry>" is given (it is recorded in the
manifest); for such a seed no stability quantity is computed for the seed orbit or for any orbit
on the way: only the generated orbits at the uncovered targets are labelled.
"""
import argparse
import datetime
import json
import platform
import sys

import numpy as np

import common
from rfi import catalog
from rfi import continuation as co
from rfi import jobs, labels

SETTINGS = {"ds": 0.05, "ds_max": 0.25, "max_steps": 1500, "turn_back_limit": 0.1, "tol_pair": [1e-15, 1e-18],
            "parametrisation": "planar_collinear_x1_v1_v2 (CollinearProblem, half-period equations)"}


def label(z0, masses, T, theta):
    lo = labels.analyse_double(z0, masses, T, 2, theta, tol=SETTINGS["tol_pair"][0])
    hi = labels.analyse_double(z0, masses, T, 2, theta, zero_L=lo["zero_L"], tol=SETTINGS["tol_pair"][1])
    v, m, e = labels.verdict_from_ladder([lo, hi])
    if v == "undecided" and min(lo["spectral_radius"], hi["spectral_radius"]) > 10.0:
        v = "unstable"
    return {"verdict": v, "margin": m, "margin_err": e, "a": hi["coeffs"][0], "b": hi["coeffs"][1],
            "rho": hi["rho"], "types": co.pair_types(*hi["coeffs"]), "closure": hi["closure"],
            "spectral_radius": hi["spectral_radius"], "precision": "double, tolerances 1e-15 and 1e-18"}


def work(item):
    seed, mt, dev = item["seed"], np.asarray(item["target"], float), item["dev"]
    out = {"id": item["id"], "target": [float(v) for v in mt]}
    try:
        y0, theta = co.CollinearProblem.from_record(seed)
        pb = co.CollinearProblem(theta, "half")
        ms = np.asarray(seed["masses"], float)
        routes = {"straight": [mt],
                  "L_m1_first": [np.array([mt[0], ms[1], ms[2]]), mt],
                  "L_m2_first": [np.array([ms[0], mt[1], ms[2]]), mt]}
        attempts, final = [], None
        for name, legs in routes.items():
            y, m, npts, keys, ok = y0, ms, 0, set(), True
            for leg in legs:
                top = {"lam": 0.0}

                def stop(pt, top=top):
                    # the branch folded and is moving away from the target: the target is not on
                    # this sheet along this line
                    top["lam"] = max(top["lam"], pt["lam"])
                    if pt["lam"] < top["lam"] - SETTINGS["turn_back_limit"] or pt["lam"] < -SETTINGS["turn_back_limit"]:
                        return "turned_back"
                    return None
                res = co.continue_path(pb, co.MassPath.between(m, leg), y, 0.0, 1.0, ds=SETTINGS["ds"],
                                       ds_max=SETTINGS["ds_max"], max_steps=SETTINGS["max_steps"],
                                       with_stability=dev, stop=stop)
                npts += len(res["points"])
                keys |= {p["fp"]["key"] for p in res["points"] if p.get("fp")}
                if res["status"] != "reached":
                    ok = False
                    attempts.append({"route": name, "status": res["status"], "points": npts,
                                     "stopped_at": res["points"][-1]["masses"] if res["points"] else None})
                    break
                y, m = np.array(res["points"][-1]["y"]), leg
            if ok:
                attempts.append({"route": name, "status": "reached", "points": npts})
                final = {"route": name, "y": y, "fingerprints": sorted(keys)}
                break
        out["attempts"] = attempts
        if final is None:
            out["status"] = "not_reached"
            return out
        r = co.refine(pb, final["y"], mt)
        y = np.asarray(r["y"], float)
        rf = co.refine(co.CollinearProblem(theta, "full"), y, mt)
        z0 = pb.state(y, mt)
        fp = co.fingerprint(z0, mt, y[3], theta)
        half = co.half_period_test(z0, mt, y[3], theta)
        tag = "%s_%s" % (repr(float(mt[0])), repr(float(mt[1])))
        out.update({
            "status": "generated",
            "record": {
                "id": f"postfreeze:{item['source']}:{item['subset']}:{tag}",
                "source": "continuation", "dim": 2, "masses": [float(v) for v in mt],
                "q0": z0[:6].reshape(3, 2).tolist(), "v0": z0[6:].reshape(3, 2).tolist(),
                "period": float(y[3]), "relative_rotation": float(theta), "tier": "post-freeze",
                "ic_strings": {"convention": "planar_collinear_x1_v1_v2", "m1": repr(float(mt[0])),
                               "m2": repr(float(mt[1])), "m3": repr(float(mt[2])), "x1": repr(float(y[0])),
                               "v1": repr(float(y[1])), "v2": repr(float(y[2])), "T": repr(float(y[3])),
                               "theta": repr(float(theta))},
                "given": {"generated_by": "experiments/040_continuation/e_generate_postfreeze.py",
                          "family_seed": seed["id"], "route": final["route"]},
            },
            "label": label(z0, mt, y[3], theta),
            "newton": {"residual": r["residual"], "iters": r["iters"],
                       "full_closure_check_moved_by": float(np.max(np.abs(np.asarray(rf["y"], float) - y)))},
            "fingerprint": fp["key"], "fingerprints_on_path": final["fingerprints"],
            "dmin": fp["dmin"], "half_ratio": half["ratio"],
        })
    except Exception as exc:  # noqa: BLE001
        out["status"] = "error"
        out["error"] = repr(exc)[:300]
    return out


def read_targets(args):
    pts = []
    if args.targets:
        pts += [tuple(float(v) for v in t.split(",")) for t in args.targets.split(";") if t.strip()]
    if args.targets_file:
        lines = [ln.strip() for ln in open(args.targets_file) if ln.strip() and not ln.startswith("#")]
        for ln in lines[1:]:
            pts.append(tuple(float(v) for v in ln.split(",")[:2]))
    return pts


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", required=True)
    ap.add_argument("--subset", required=True)
    ap.add_argument("--seed-id", required=True)
    ap.add_argument("--targets", default="")
    ap.add_argument("--targets-file", default="")
    ap.add_argument("--tag", required=True)
    ap.add_argument("--coverage-radius", type=float, default=None)
    ap.add_argument("--authorised-by", default="")
    args = ap.parse_args()

    tier = catalog.tier(args.source, args.subset)
    if tier != "dev" and not args.authorised_by:
        sys.exit(f"{args.source}/{args.subset} is tier '{tier}': refusing without --authorised-by "
                 "\"<logbook entry that authorises post-freeze generation from this family>\"")
    recs = catalog.load(args.source, args.subset)          # sealed for lock-box tiers
    byid = {r["id"]: r for r in recs}
    if args.seed_id not in byid:
        sys.exit("seed id not found in the subset")
    seed = common.slim(byid[args.seed_id])
    if (byid[args.seed_id].get("ic_strings") or {}).get("convention") != "planar_collinear_x1_v1_v2":
        sys.exit("this generator handles the planar collinear parametrisation only")
    mcat = np.array([r["masses"][:2] for r in recs], float)
    steps = np.diff(np.unique(np.round(mcat[:, 0], 9)))
    grid = float(np.min(steps[steps > 1e-9]))
    radius = args.coverage_radius if args.coverage_radius is not None else 2.0 * grid
    targets = read_targets(args)
    items, refused = [], []
    for k, (m1, m2) in enumerate(targets):
        d = float(np.min(np.hypot(mcat[:, 0] - m1, mcat[:, 1] - m2)))
        entry = {"target": [m1, m2, float(seed["masses"][2])], "nearest_catalogue_row_distance": d,
                 "inside_catalogue_bounding_box": bool(mcat[:, 0].min() <= m1 <= mcat[:, 0].max()
                                                       and mcat[:, 1].min() <= m2 <= mcat[:, 1].max())}
        if d <= radius or m1 <= 0 or m2 <= 0:
            refused.append(dict(entry, status="refused_covered" if d <= radius else "refused_invalid"))
            continue
        items.append(dict(entry, id=f"t{k:04d}", seed=seed, dev=(tier == "dev"),
                          source=args.source, subset=args.subset))
    outdir = common.OUT / f"postfreeze_{args.tag}"
    outdir.mkdir(parents=True, exist_ok=True)
    raw = outdir / "runs.jsonl"
    if raw.exists():
        raw.unlink()
    info = jobs.run(work, items, raw, workers=common.WORKERS, chunksize=1, log_every=20) if items else {}
    rows = {r["id"]: r for r in jobs.read(raw)} if items else {}
    orbits = outdir / "orbits.jsonl"
    listing = []
    with orbits.open("w") as fh:
        for it in items:
            r = rows[it["id"]]
            ent = {"target": it["target"], "status": r["status"],
                   "nearest_catalogue_row_distance": it["nearest_catalogue_row_distance"],
                   "inside_catalogue_bounding_box": it["inside_catalogue_bounding_box"],
                   "attempts": r.get("attempts"), "error": r.get("error")}
            if r["status"] == "generated":
                rec = dict(r["record"])
                rec.update({"label": r["label"], "newton": r["newton"], "fingerprint": r["fingerprint"],
                            "fingerprints_on_path": r["fingerprints_on_path"], "dmin": r["dmin"],
                            "half_ratio": r["half_ratio"]})
                fh.write(json.dumps(rec) + "\n")
                ent.update({"orbit_id": rec["id"], "verdict": r["label"]["verdict"],
                            "margin": r["label"]["margin"], "margin_err": r["label"]["margin_err"],
                            "closure": r["label"]["closure"], "fingerprint": r["fingerprint"]})
            listing.append(ent)
    raw.unlink(missing_ok=True)
    import collections
    import heyoka
    src = common.ROOT / "src" / "rfi"
    manifest = {
        "what": "post-freeze orbits generated by continuation in the masses",
        "tag": args.tag, "written_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "command": " ".join(sys.argv), "source": args.source, "subset": args.subset, "tier_of_seed": tier,
        "authorised_by": args.authorised_by or None, "seed_id": args.seed_id,
        "seed_masses": seed["masses"], "relative_rotation": seed["relative_rotation"],
        "catalogue_grid_step": grid, "coverage_radius": radius, "settings": SETTINGS,
        "n_targets_requested": len(targets), "n_refused": len(refused), "n_attempted": len(items),
        "status_counts": dict(collections.Counter(e["status"] for e in listing + refused)),
        "verdict_counts": dict(collections.Counter(e.get("verdict") for e in listing if e["status"] == "generated")),
        "targets": listing, "refused": refused,
        "orbits_file": "orbits.jsonl", "orbits_sha256": common.sha256(orbits),
        "code_sha256": {"experiments/040_continuation/e_generate_postfreeze.py": common.sha256(__file__),
                        **{f"src/rfi/{n}": common.sha256(src / n)
                           for n in ("continuation.py", "labels.py", "stability.py", "dynamics.py", "catalog.py")}},
        "versions": {"python": platform.python_version(), "heyoka": heyoka.__version__, "numpy": np.__version__},
        "runtime_seconds": info.get("seconds"),
        "notes": ["labels are double precision at two integrator tolerances (rung 0 of rfi.labels)",
                  "stability refers to perturbations in the plane",
                  "ids are built from repr() of the target masses"],
    }
    (outdir / "MANIFEST.json").write_text(json.dumps(manifest, indent=1) + "\n")
    print(json.dumps({k: manifest[k] for k in ("tag", "n_targets_requested", "n_refused", "n_attempted",
                                               "status_counts", "verdict_counts", "orbits_sha256")}, indent=1))
