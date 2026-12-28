"""Step 7: run the frozen-procedure file p3_procedure.py on roadmap_case2 under the same splits
as 05_score.py and write its scores, fitted constants and SHA-256.

Run:  .env/bin/python experiments/032_boundary_physics/07_p3_check.py
Out:  results/032_boundary_physics/p3_check.json
"""
import hashlib
import importlib
import json

import numpy as np
import pandas as pd

import common as C
from p3_procedure import P3

sc = importlib.import_module("05_score")

if __name__ == "__main__":
    df = pd.read_csv(C.RES / "merged__roadmap_case2.csv")
    out = {"sha256_p3_procedure": hashlib.sha256(open(C.EXP / "p3_procedure.py", "rb").read()).hexdigest(),
           "sha256_common": hashlib.sha256(open(C.EXP / "common.py", "rb").read()).hexdigest(), "splits": {}}
    D = df.dL_dtheta_fixedE.values
    lo = df.m2.values <= 11.35
    splits = {"leave one m2 band out (6 bands)": [(df.band.values != b, df.band.values == b) for b in range(6)],
              "train m2 <= 11.3, test m2 > 11.3": [(lo, ~lo)], "train m2 > 11.3, test m2 <= 11.3": [(~lo, lo)],
              "in-sample": [(np.ones(len(df), bool),) * 2]}
    rng = np.random.default_rng(32)
    small = np.zeros(len(df), bool)
    small[rng.choice(len(df), 500, replace=False)] = True
    splits["train on 500 random orbits (seed 32), test on the rest"] = [(small, ~small)]
    for name, folds in splits.items():
        pred = np.zeros(len(df), bool)
        cov = np.zeros(len(df), bool)
        fits = []
        for tr, te in folds:
            p3 = P3().fit(df.m1[tr], df.m2[tr], D[tr], df.a[tr], df.b[tr])
            pred[te] = p3.predict_stable(df.m1[te], df.m2[te], D[te])
            cov |= te
            fits.append(p3.describe())
        sub = df[cov]
        out["splits"][name] = {**sc.confusion(sub.stable.values, pred[cov]), "strata": sc.strata(sub, pred[cov]),
                               "row_boundary_error": sc.row_boundary_error(sub, pred[cov]), "n_test": int(cov.sum()),
                               "fits": fits}
        r = out["splits"][name]
        print(f"{name:58s} BA {r['bal_acc']:.4f} acc {r['acc']:.4f} fp {r['fp']} fn {r['fn']} row err med {r['row_boundary_error']['median']:.2f} p95 {r['row_boundary_error']['p95']:.2f}"
              f" sigma {[f['sigma'] for f in fits]} fold agreement {[round(f['fold_agreement_on_training'], 4) for f in fits]}")
    # baselines on the same 500-orbit training set
    from sklearn.neighbors import KNeighborsClassifier
    tr, te = small, ~small
    base = {}
    for k in (1, 5):
        p = KNeighborsClassifier(k).fit(df.loc[tr, ["m1", "m2"]], df.stable[tr]).predict(df.loc[te, ["m1", "m2"]])
        base[f"kNN k={k} on (m1, m2)"] = {**sc.confusion(df.stable[te].values, p), "row_boundary_error": sc.row_boundary_error(df[te], p)}
    p = sc.fit_quadratic(df.loc[tr, ["ln_m1", "ln_m2"]].values, df.stable[tr].values).predict(sc.quad_features(df.loc[te, ["ln_m1", "ln_m2"]].values))
    base["verdict ~ one quadratic in (ln m1, ln m2)"] = {**sc.confusion(df.stable[te].values, p), "row_boundary_error": sc.row_boundary_error(df[te], p)}
    p = df.fold_D[te].values > 0
    base["fold functional alone"] = {**sc.confusion(df.stable[te].values, p), "row_boundary_error": sc.row_boundary_error(df[te], p)}
    out["baselines_500"] = base
    for k, r in base.items():
        print(f"   500-orbit training, {k:45s} BA {r['bal_acc']:.4f} fp {r['fp']} fn {r['fn']} row err med {r['row_boundary_error']['median']:.2f} p95 {r['row_boundary_error']['p95']:.2f}")
    json.dump(out, open(C.RES / "p3_check.json", "w"), indent=1)
    print("sha256 p3_procedure.py", out["sha256_p3_procedure"])
