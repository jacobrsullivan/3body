"""Step 2: the fold functional D = d ln(L^2 |E|) / d theta at fixed masses, for every orbit of a
development family. No variational equations and no monodromy matrix are used: each orbit is
re-converged at theta0 and at theta0 +- DELTA with a corrector whose Jacobian is a finite
difference of the half-period map in the four unknowns (x1, v1, v2, T) (common.correct).

Classical background ([MEM], standard for families of periodic orbits of Hamiltonian systems):
a non-trivial multiplier pair of a relative periodic orbit sits at +1 where the family, at fixed
masses, has an extremum of the energy at fixed angular momentum, i.e. of the scale-free number
L^2 |E|. Whether that is what happens on this family is tested in 05_score.py.

Run:  .env/bin/python experiments/032_boundary_physics/02_fold_functional.py [subset] [n_sample]
Out:  results/032_boundary_physics/fold__<subset>.jsonl / .csv
"""
import sys

import numpy as np

import common as C

DELTA = 2.0e-4


def work(rec):
    m = [float(x) for x in rec["masses"]]
    th0 = float(rec["relative_rotation"])
    ic = rec["ic"]
    u0 = np.array([float(ic["x1"]), float(ic["v1"]), float(ic["v2"]), float(ic["T"])])
    out = {"id": rec["id"], "m1": m[0], "m2": m[1], "theta0": th0}
    try:
        out["resid_catalogue"] = float(np.max(np.abs(C.half_residual(u0, m, th0))))
        uc, r0, it0, ok0 = C.correct(u0, m, th0)
        um, rm, itm, okm = C.correct(uc, m, th0 - DELTA)
        up, rp, itp, okp = C.correct(uc, m, th0 + DELTA)
        i0, im, ip = C.invariants(uc, m), C.invariants(um, m), C.invariants(up, m)
        out.update({
            "ok": bool(ok0 and okm and okp), "resid": float(max(r0, rm, rp)), "iters": int(it0 + itm + itp),
            "du_catalogue": float(np.max(np.abs(uc - u0))),
            "L2E": i0["L2E"], "tau": i0["tau"], "E": i0["E"], "L": i0["L"],
            "dlnL2E_dtheta": (ip["L2E"] - im["L2E"]) / (2 * DELTA) / i0["L2E"],
            "d2lnL2E_dtheta2": (ip["L2E"] - 2 * i0["L2E"] + im["L2E"]) / DELTA ** 2 / i0["L2E"],
            "dlntau_dtheta": (ip["tau"] - im["tau"]) / (2 * DELTA) / i0["tau"],
            "dL_dtheta_fixedE": None,
            "u_minus": [float(x) for x in um], "u_0": [float(x) for x in uc], "u_plus": [float(x) for x in up],
        })
        # derivative of L at fixed energy (scale the neighbours to the energy of the centre orbit:
        # L scales as |E|^(-1/2)), and of E at fixed L
        Lm = im["L"] * np.sqrt(abs(im["E"]) / abs(i0["E"]))
        Lp = ip["L"] * np.sqrt(abs(ip["E"]) / abs(i0["E"]))
        out["dL_dtheta_fixedE"] = float((Lp - Lm) / (2 * DELTA))
    except Exception as exc:  # noqa: BLE001
        out.update({"ok": False, "error": repr(exc)[:200]})
    return out


if __name__ == "__main__":
    import pandas as pd
    from rfi import jobs
    subset = sys.argv[1] if len(sys.argv) > 1 else "roadmap_case2"
    recs = C.load_dev(subset)
    if len(sys.argv) > 2:
        rng = np.random.default_rng(32)
        recs = [recs[i] for i in sorted(rng.choice(len(recs), int(sys.argv[2]), replace=False))]
    slim = [{"id": r["id"], "masses": r["masses"], "relative_rotation": r["relative_rotation"],
             "ic": {k: r["ic_strings"][k] for k in ("x1", "v1", "v2", "T")}} for r in recs]
    outp = C.RES / f"fold__{subset}.jsonl"
    print(jobs.run(work, slim, outp, workers=4, chunksize=16, log_every=5000))
    df = pd.DataFrame(jobs.read(outp)).sort_values(["m1", "m2"]).reset_index(drop=True)
    df.drop(columns=["u_minus", "u_0", "u_plus"], errors="ignore").to_csv(C.RES / f"fold__{subset}.csv", index=False)
    print("converged:", int(df.ok.sum()), "of", len(df))
    print(df[["resid_catalogue", "resid", "iters", "du_catalogue", "dlnL2E_dtheta", "dlntau_dtheta"]].describe().T.to_string())
