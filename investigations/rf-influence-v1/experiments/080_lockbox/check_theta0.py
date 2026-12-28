"""Experiment 080, development check: the pipeline's code paths on an orbit with theta = 0.

The sealed family is periodic in the inertial frame (theta = 0); the two development families
of the collinear convention are not. This check builds a theta = 0 orbit of the collinear
convention WITHOUT touching any lock-box subset: one development orbit of
liliao_large/roadmap_case2 (theta = 0.0105 rad, masses far outside the sealed box) is followed
in theta to theta = 0 at fixed masses with rfi.continuation.CollinearProblem (Newton at a
ladder of fixed theta values). The result is a development-tier orbit generated here.

It then runs, on that orbit: the half-period and the full-period equations (do they agree, and
does the half-period solution close after the full period?), prep_work (refinement, label,
twist, scales), labeller B, C1-K, two short neighbour runs, and the post-freeze generator to
two nearby mass points with the theta = 0 orbit as seed.

    .env/bin/python experiments/080_lockbox/check_theta0.py
Output: results/080_lockbox_smoke/theta0_check.json. Not part of the frozen run.
"""
from __future__ import annotations

import json
import pathlib

import lockbox_lib as pl
from lockbox_lib import ROOT

import numpy as np  # noqa: E402

from rfi import catalog, continuation as co, dynamics as dyn  # noqa: E402
from rfi import neighbourhood as nb  # noqa: E402

import postfreeze as PF  # noqa: E402
import run_regular_test as RT  # noqa: E402
import stage_hcompress  # noqa: E402

SEED_ID = "liliao_large:roadmap_case2:10.0000_5.0000"
THETA_STEPS = 8
OUT = ROOT / "results" / "080_lockbox_smoke" / "theta0_check.json"


def main():
    assert catalog.tier("liliao_large", "roadmap_case2") == "dev"
    cfg = json.loads((pathlib.Path(__file__).resolve().parent / "config_smoke.json").read_text())
    rec = next(r for r in catalog.load("liliao_large", "roadmap_case2") if r["id"] == SEED_ID)
    masses = np.asarray(rec["masses"], dtype=float)
    y, theta0 = co.CollinearProblem.from_record(rec)
    out = {"seed": SEED_ID, "theta_of_seed": theta0, "steps": []}
    for th in np.linspace(theta0, 0.0, THETA_STEPS + 1):
        r = co.refine(co.CollinearProblem(float(th), "half"), y, masses)
        y = np.asarray(r["y"], dtype=float)
        out["steps"].append({"theta": float(th), "converged": bool(r["converged"]), "residual": float(r["residual"]),
                             "y": y.tolist()})
    pb_h, pb_f = co.CollinearProblem(0.0, "half"), co.CollinearProblem(0.0, "full")
    z = np.asarray(pb_h.state(y, masses), dtype=float)
    rf = co.refine(pb_f, y, masses)
    hp = co.half_period_test(z, masses, float(y[3]), 0.0)
    out["theta0_orbit"] = {
        "masses": masses.tolist(), "y": y.tolist(),
        "closure_full_period_of_the_half_period_solution": float(dyn.closure_error(z, masses, float(y[3]), 2, 0.0)),
        "full_period_equations_converged": bool(rf["converged"]),
        "full_period_solution_differs_by": float(np.max(np.abs(np.asarray(rf["y"], dtype=float) - y))),
        "half_period_offaxis": hp["offaxis"], "half_period_ratio": hp["ratio"],
        "angular_momentum": float(dyn.angular_momentum(z, masses, 2)[2]), "energy": float(dyn.energy(z, masses, 2)),
        "fingerprint": co.fingerprint(z, masses, float(y[3]), 0.0)["key"]}
    rec0 = {"id": "dev:theta0_from_roadmap_case2:10.0000_5.0000", "dim": 2, "masses": masses.tolist(),
            "q0": z[:6].reshape(3, 2).tolist(), "v0": z[6:].reshape(3, 2).tolist(), "period": float(y[3]),
            "relative_rotation": 0.0}
    # the catalogue prints 15 to 16 digits: perturb the state as a catalogue would, so that prep refines it
    rec_cat = dict(rec0, q0=np.round(z[:6], 10).reshape(3, 2).tolist(), v0=np.round(z[6:], 10).reshape(3, 2).tolist(),
                   period=float(round(y[3], 10)))
    prep = RT.prep_work({"id": rec0["id"], "rec": rec_cat, "cfg": cfg, "S_bin": 1})
    out["prep"] = {k: prep.get(k) for k in ("status", "error", "refine", "label", "S_bin_refined", "scores")}
    out["prep"]["twist_status"] = (prep.get("twist") or {}).get("status")
    lb = RT.labeller_b_work({"id": rec0["id"], "rec": rec0, "cfg": cfg["labeller_b"]})
    out["labeller_b"] = {k: lb.get(k) for k in ("status", "verdict", "margin", "margin_err", "error")}
    hc = stage_hcompress.work({"id": rec0["id"], "rec": rec0, "cfg": cfg["hcompress"]})
    out["hcompress"] = {"status": hc["status"], "error": hc.get("error"), "table_converged": hc.get("table_converged"),
                        "predicted_stable_by_K": {k: v["predicted_stable"] for k, v in (hc.get("K") or {}).items()}}
    if prep.get("status") == "ok":
        run_cfg = dict(cfg["o3"]["run"], n_periods=40, horizons=[20, 40])
        jobs_ = nb.make_jobs(prep["orb"], cfg["o3"]["rho_ladder"][2:3], 2, run_cfg, tag="iso")
        res = [RT.neighbour_work(j) for j in jobs_]
        out["neighbours"] = [{k: r.get(k) for k in ("id", "status", "error", "t_end", "energy_err", "level_residual")} for r in res]
    # post-freeze generator from the theta = 0 orbit to two nearby mass points
    out["postfreeze"] = []
    for mt in ([10.05, 5.0, 1.0], [10.0, 5.05, 1.0]):
        g = PF.generate_work({"id": f"t_{mt[0]}_{mt[1]}", "target": mt, "seeds": [rec_cat],
                              "cfg": {"postfreeze": cfg["postfreeze"], "labels": cfg["labels"]},
                              "source": "dev", "subset": "theta0_check"})
        out["postfreeze"].append({k: g.get(k) for k in ("id", "status", "error", "mode", "route", "closure_full_period",
                                                        "same_fingerprint", "newton", "half_offaxis")}
                                 | {"label": {k: (g.get("label") or {}).get(k) for k in ("verdict", "margin", "margin_err", "closure")},
                                    "seed": g["seeds_tried"][0]["seed"] if g.get("seeds_tried") else None,
                                    "relative_rotation": (g.get("record") or {}).get("relative_rotation")})
    OUT.parent.mkdir(parents=True, exist_ok=True)
    pl.write_json(OUT, out)
    print(json.dumps({k: out[k] for k in ("theta0_orbit", "labeller_b", "hcompress")}, indent=1, default=str))
    print("prep:", out["prep"]["status"], out["prep"]["error"], out["prep"]["refine"].get("tries") if out["prep"].get("refine") else None,
          out["prep"]["label"]["verdict"] if out["prep"].get("label") else None, out["prep"]["twist_status"])
    print("neighbours:", out.get("neighbours"))
    print("postfreeze:", json.dumps(out["postfreeze"], indent=1, default=str))
    print("wrote", OUT)


if __name__ == "__main__":
    main()
