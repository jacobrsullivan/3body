"""(2a) Newton refinement of roadmap_case2 catalogue orbits and its effect on the margins.

Usage (from the investigation root):
    .env/bin/python experiments/040_continuation/a_refine.py            # 500 fixed-seed orbits
    .env/bin/python experiments/040_continuation/a_refine.py near       # the 300 orbits closest
                                                                        # to the stability boundary
    .env/bin/python experiments/040_continuation/a_refine.py all        # all 35,895 (NOT run here)

"near" takes the 300 catalogue orbits with the smallest |margin| according to the rung-0 labels
of experiment 003 (results/labels_rung0/liliao_large__roadmap_case2.jsonl, read-only input);
these are the orbits whose verdict is most exposed to the 6e-11 convergence of the catalogue.

For every orbit: stability of the catalogue state at two integrator tolerances (1e-15, 1e-18),
Newton refinement in the collinear parametrisation (half-period equations), an independent
check of the refined orbit with the full-period closure equations, stability of the refined
state at the same two tolerances, and the verdict of rfi.labels.verdict_from_ladder for both.
Outputs: results/040_continuation/refine500.jsonl + refine500_summary.json (or refine_all*).
"""
import sys

import numpy as np

import common
from rfi import continuation as co
from rfi import jobs, labels


def _ladder(z0, masses, T, theta):
    lo = labels.analyse_double(z0, masses, T, 2, theta, tol=1e-15)
    hi = labels.analyse_double(z0, masses, T, 2, theta, zero_L=lo["zero_L"], tol=1e-18)
    v, m, e = labels.verdict_from_ladder([lo, hi])
    if v == "undecided" and min(lo["spectral_radius"], hi["spectral_radius"]) > 10.0:
        v = "unstable"
    return {"verdict": v, "margin": m, "margin_err": e, "a": hi["coeffs"][0], "b": hi["coeffs"][1],
            "closure": hi["closure"], "rho": [r[0] for r in hi["rho"]], "rho_imag": hi["rho"][0][1]}


def work(rec):
    out = {"id": rec["id"], "masses": rec["masses"]}
    try:
        y0, theta = co.CollinearProblem.from_record(rec)
        masses = np.asarray(rec["masses"], dtype=float)
        half = co.CollinearProblem(theta, "half")
        full = co.CollinearProblem(theta, "full")
        out["cat"] = _ladder(half.state(y0, masses), masses, y0[3], theta)
        r = co.refine(half, y0, masses)
        y1 = np.asarray(r["y"], dtype=float)
        out["newton"] = {"iters": r["iters"], "residual": r["residual"], "converged": r["converged"]}
        rf = co.refine(full, y0, masses)
        out["full_vs_half"] = float(np.max(np.abs(np.asarray(rf["y"], dtype=float) - y1)))
        out["full_residual"] = rf["residual"]
        out["y_cat"] = [float(v) for v in y0]
        out["y_ref"] = [float(v) for v in y1]
        out["dy"] = [float(v) for v in (y1 - y0)]
        out["ref"] = _ladder(half.state(y1, masses), masses, y1[3], theta)
    except Exception as exc:  # noqa: BLE001
        out["error"] = repr(exc)[:300]
    return out


def summarise(rows):
    ok = [r for r in rows if "error" not in r]
    g = lambda f: np.array([f(r) for r in ok])  # noqa: E731
    clo0, clo1 = g(lambda r: r["cat"]["closure"]), g(lambda r: r["ref"]["closure"])
    m0, m1 = g(lambda r: r["cat"]["margin"]), g(lambda r: r["ref"]["margin"])
    dm = m1 - m0
    rel = np.abs(dm) / np.maximum(np.abs(m1), 1e-300)
    dy = g(lambda r: max(abs(v) for v in r["dy"]))
    pct = lambda a: {"min": float(a.min()), "median": float(np.median(a)), "p95": float(np.percentile(a, 95)),  # noqa: E731
                     "max": float(a.max())}
    changed = [r["id"] for r in ok if r["cat"]["verdict"] != r["ref"]["verdict"]]
    sign = [r["id"] for r in ok if (r["cat"]["margin"] > 0) != (r["ref"]["margin"] > 0)]
    import collections
    return {
        "n": len(rows), "errors": len(rows) - len(ok),
        "newton_not_converged": int(sum(not r["newton"]["converged"] for r in ok)),
        "newton_iters": dict(collections.Counter(int(r["newton"]["iters"]) for r in ok)),
        "closure_catalogue": pct(clo0), "closure_refined": pct(clo1),
        "state_change_max_component": pct(dy),
        "margin_change_abs": pct(np.abs(dm)), "margin_change_rel": pct(rel),
        "smallest_abs_margin_refined": float(np.abs(m1).min()),
        "largest_ratio_change_to_margin": float(rel.max()),
        "verdicts_catalogue": dict(collections.Counter(r["cat"]["verdict"] for r in ok)),
        "verdicts_refined": dict(collections.Counter(r["ref"]["verdict"] for r in ok)),
        "verdict_changed_ids": changed, "margin_sign_changed_ids": sign,
        "full_vs_half_max": float(g(lambda r: r["full_vs_half"]).max()),
        "margin_err_refined": pct(g(lambda r: r["ref"]["margin_err"])),
        "margin_err_catalogue": pct(g(lambda r: r["cat"]["margin_err"])),
    }


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "500"
    recs = common.load_dev()
    if mode == "all":
        tag = "refine_all"
    elif mode == "near":
        lab = jobs.read(common.ROOT / "results" / "labels_rung0" / "liliao_large__roadmap_case2.jsonl")
        order = sorted(lab, key=lambda r: abs(r["margin"]))[:300]
        keep = {r["id"] for r in order}
        recs = [r for r in recs if r["id"] in keep]
        tag = "refine_near300"
    else:
        rng = np.random.default_rng(common.SEED)
        idx = sorted(rng.choice(len(recs), 500, replace=False).tolist())
        recs = [recs[i] for i in idx]
        tag = "refine500"
    items = [common.slim(r) for r in recs]
    out = common.OUT / f"{tag}.jsonl"
    print(jobs.run(work, items, out, workers=common.WORKERS, chunksize=8, log_every=5000))
    rows = jobs.read(out)
    summ = summarise(rows)
    common.dump(summ, f"{tag}_summary.json")
    for k, v in summ.items():
        print(k, v)
