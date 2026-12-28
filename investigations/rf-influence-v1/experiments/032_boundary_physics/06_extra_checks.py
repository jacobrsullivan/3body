"""Step 6: two extra checks.

(i)  Transfer of the fold identity to the second development family, roadmap_case1 (a different
     rotation angle, 0.383 rad; all orbits flagged linearly stable by the source): labeller A at
     rung 0 and the fold functional on a fixed random sample.
(ii) Search for the period-doubled branch next to piece B of the roadmap_case2 boundary: orbits
     that close after 2T and a rotation by 2 theta but not after T, symmetric about the t = 0
     syzygy. Unknowns (x1, v1, v2, T2, m1) with the displacement from the T-periodic orbit along
     the softest direction of the doubled problem held at a chosen amplitude s.

Run:  .env/bin/python experiments/032_boundary_physics/06_extra_checks.py
Out:  results/032_boundary_physics/case1_sample.csv, extra_checks.json
"""
import importlib
import json

import numpy as np

import common as C

N_CASE1 = 1500
SEED = 32


def label_work(rec):
    from rfi import labels
    return labels.label_record(rec, max_rung=0)


def doubled_residual(w, m2, theta):
    """w = (x1, v1, v2, T2, m1): symmetry condition at T2/2 for rotation 2 theta."""
    return C.half_residual(np.array(w[:4]), [w[4], m2, 1.0], 2 * theta)


def fd_jac(fun, w, h=1e-7):
    F = fun(w)
    J = np.empty((len(F), len(w)))
    for k in range(len(w)):
        dw = np.zeros(len(w))
        dw[k] = h * max(1.0, abs(w[k]))
        J[:, k] = (fun(w + dw) - F) / dw[k]
    return F, J


def doubled_branch(rec, s_values):
    m1, m2, _ = rec["masses"]
    th = rec["relative_rotation"]
    ic = rec["ic_strings"]
    u0, _, _, ok = C.correct(np.array([float(ic[k]) for k in ("x1", "v1", "v2", "T")]), [m1, m2, 1.0], th)
    base = np.array([u0[0], u0[1], u0[2], 2 * u0[3], m1])
    F, J = fd_jac(lambda w: doubled_residual(w, m2, th), base)
    sv = np.linalg.svd(J[:, :3], compute_uv=False)          # (x1, v1, v2) only: T2 and m1 held
    U, S4, Vt = np.linalg.svd(J[:, :4])
    out = {"m1": m1, "m2": m2, "base_resid": float(np.max(np.abs(F))), "singular_values_x1v1v2T2": [float(x) for x in S4],
           "branch": []}
    v = np.zeros(5)
    v[:4] = Vt[-1]                                           # softest direction at fixed m1
    for s in s_values:
        w = base + s * v
        ok = False
        for it in range(25):
            Fw, Jw = fd_jac(lambda z: doubled_residual(z, m2, th), w)
            A = np.vstack([Jw, v[None, :]])
            b = np.concatenate([-Fw, [s - v @ (w - base)]])
            step = np.linalg.lstsq(A, b, rcond=None)[0]
            if not np.all(np.isfinite(step)) or np.max(np.abs(step)) > 0.5:
                break
            w = w + step
            if np.max(np.abs(step)) < 1e-11:
                ok = True
                break
        Fw = doubled_residual(w, m2, th)
        # is it a genuine doubled orbit? distance from being T-periodic: residual of the
        # T-problem at the same starting state and masses
        Ft = C.half_residual(np.array([w[0], w[1], w[2], w[3] / 2]), [w[4], m2, 1.0], th)
        out["branch"].append({"s": s, "converged": bool(ok), "resid_2T": float(np.max(np.abs(Fw))),
                              "resid_as_T_orbit": float(np.max(np.abs(Ft))), "m1": float(w[4]),
                              "x1": float(w[0]), "v1": float(w[1]), "v2": float(w[2]), "T2": float(w[3])})
    return out


if __name__ == "__main__":
    import pandas as pd
    from rfi import jobs
    res = {}
    # ---------------- (i) case 1 sample
    recs = C.load_dev("roadmap_case1")
    rng = np.random.default_rng(SEED)
    pick = sorted(rng.choice(len(recs), N_CASE1, replace=False))
    sub = [recs[i] for i in pick]
    slim = [{k: r[k] for k in ("id", "dim", "masses", "q0", "v0", "period", "relative_rotation")} for r in sub]
    jobs.run(label_work, slim, C.RES / "case1_sample_labels.jsonl", workers=4, chunksize=16)
    fold = importlib.import_module("02_fold_functional")
    slim2 = [{"id": r["id"], "masses": r["masses"], "relative_rotation": r["relative_rotation"],
              "ic": {k: r["ic_strings"][k] for k in ("x1", "v1", "v2", "T")}} for r in sub]
    jobs.run(fold.work, slim2, C.RES / "case1_sample_fold.jsonl", workers=4, chunksize=16)
    L = {d["id"]: d for d in jobs.read(C.RES / "case1_sample_labels.jsonl")}
    rows = []
    for d in jobs.read(C.RES / "case1_sample_fold.jsonl"):
        l = L[d["id"]]
        if "runs" not in l or not l["runs"]:
            continue
        a, b = l["runs"][-1]["coeffs"]
        disc = a * a - 4 * (b - 2)
        s = np.sqrt(abs(disc))
        rows.append({"id": d["id"], "m1": d["m1"], "m2": d["m2"], "verdict": l["verdict"], "margin": l["margin"],
                     "margin_err": l.get("margin_err"), "disc": disc,
                     "rho_hi": (a + s) / 2 if disc >= 0 else a / 2, "rho_lo": (a - s) / 2 if disc >= 0 else a / 2,
                     "fold_ok": d.get("ok"), "fold_resid": d.get("resid"), "dL_dtheta_fixedE": d.get("dL_dtheta_fixedE"),
                     "L": d.get("L"), "E": d.get("E")})
    c1 = pd.DataFrame(rows)
    c1.to_csv(C.RES / "case1_sample.csv", index=False)
    ok = c1[c1.fold_ok == True]  # noqa: E712
    res["case1"] = {
        "n_sample": int(len(c1)), "verdicts": {k: int(v) for k, v in c1.verdict.value_counts().items()},
        "rho_hi_minus_2": [float(v) for v in np.quantile(c1.rho_hi - 2, [0, 0.01, 0.5, 0.99, 1])],
        "rho_lo": [float(v) for v in np.quantile(c1.rho_lo, [0, 0.5, 1])],
        "n_complex": int((c1.disc < 0).sum()),
        "margin_quantiles": [float(v) for v in np.quantile(c1.margin, [0, 0.01, 0.5, 0.99, 1])],
        "fold_converged": int(len(ok)),
        "fold_D_positive": int((ok.dL_dtheta_fixedE > 0).sum()), "fold_D_negative": int((ok.dL_dtheta_fixedE < 0).sum()),
        "agree_D_positive_iff_rho_hi_below_2": int(((ok.dL_dtheta_fixedE > 0) == (ok.rho_hi < 2)).sum()),
        "agree_D_positive_iff_rho_lo_below_2": int(((ok.dL_dtheta_fixedE > 0) == (ok.rho_lo < 2)).sum()),
        "n_rho_hi_above_2": int((ok.rho_hi > 2).sum()),
    }
    print(json.dumps(res["case1"], indent=1))
    # ---------------- (ii) period-doubled branch next to piece B (case 2)
    recs2 = C.load_dev("roadmap_case2")
    by = {(round(r["masses"][0], 1), round(r["masses"][1], 1)): r for r in recs2}
    res["doubling"] = []
    for key in ((5.5, 19.6), (5.6, 19.6), (3.5, 27.6), (7.1, 11.6)):
        o = doubled_branch(by[key], [1e-3, 3e-3, 1e-2, 2e-2, -1e-3, -3e-3, -1e-2, -2e-2])
        res["doubling"].append(o)
        print(key, "singular values", np.round(o["singular_values_x1v1v2T2"], 5))
        for b in o["branch"]:
            print("   s %+.0e conv %s resid2T %.1e resid_as_T %.2e m1 %.6f" % (b["s"], b["converged"], b["resid_2T"], b["resid_as_T_orbit"], b["m1"]))
    json.dump(res, open(C.RES / "extra_checks.json", "w"), indent=1)
