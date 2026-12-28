"""Step 5: development scores of the recommended procedure P1 (p1_procedure.py), with matched
label-only baselines on exactly the same anchors.

Run:  .env/bin/python experiments/030_boundary_surrogate/s05_p1_eval.py      (3 workers)
Output: results/030_boundary_surrogate/p1_eval.jsonl (one line per job; resumable)

Parts (field 'part' of each line):
  ladder    whole family, anchors = first n of P1's ordering, n = 10 ... 1000; P1, P1C, polynomial
            degrees, and every baseline
  starts    P1 only: the ordering started from 5 other first anchors, and 5 uniformly random
            anchor sets (how much the score depends on the anchor set)
  noise     P1 only: Gaussian noise of relative size sigma added to the anchors' (a, b)
  extrap    the nine layouts of s03_extrap.py; P1 applied unchanged to the training block; scores
            on the test block and by distance (in log-mass units) from the training block
  windows   the fifteen windows of s04_windows.py; P1 applied unchanged inside each window
"""
import os
import pathlib
import sys

import numpy as np
from scipy.spatial import cKDTree

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))
import bs_lib as L  # noqa: E402
import bs_run as R  # noqa: E402
import p1_procedure as P1  # noqa: E402
import s03_extrap as S3  # noqa: E402
import s04_windows as S4  # noqa: E402

LADDER = (10, 20, 30, 50, 75, 100, 150, 200, 300, 500, 750, 1000)
DIST_BINS = (0.0, 0.1, 0.2, 0.4, 0.8, 1.6, np.inf)      # distance in (ln m1, ln m2) from the training block
_C = {}


def setup():
    if not _C:
        t, grid = R.table()
        _C["M"] = np.column_stack([t["m1"], t["m2"], t["m3"]])
        _C["order"] = P1.anchor_order(_C["M"], max(LADDER))
    return R.table() + (_C["M"], _C["order"])


def p1_row(M_family, fam_idx, anc, tests, mask, name="P1"):
    """Fit P1 on anchors `anc` (global rows) of the family `fam_idx` (global rows); predict all
    catalogue rows; score."""
    t, grid = R.table()
    M = _C["M"]
    model = P1.fit(M[fam_idx], np.searchsorted(fam_idx, anc), t["a"][anc], t["b"][anc])
    pr = P1.predict(model, M)
    main = next(iter(tests.values()))
    return {"kind": "surrogate", "model": [name], "target": "ab", "size": len(anc) + 6,
            "scores": R.score_all(t, grid, pr["stable"], tests, mask),
            "rms_a": float(np.sqrt(np.mean((pr["a_hat"][main] - t["a"][main]) ** 2))),
            "rms_b": float(np.sqrt(np.mean((pr["b_hat"][main] - t["b"][main]) ** 2))),
            "max_a": float(np.max(np.abs(pr["a_hat"][main] - t["a"][main]))),
            "rms_margin": float(np.sqrt(np.mean((pr["margin_hat"][main] - t["margin"][main]) ** 2))),
            "diagnostics": P1.diagnostics(model)}, pr


def poly_rows(fam_idx, anc, tests, mask, degrees):
    t, grid = R.table()
    M = _C["M"]
    rows = []
    for d in degrees:
        if (d + 1) * (d + 2) // 2 * 2 > len(anc):
            continue
        old = P1.P1C_DEGREE
        P1.P1C_DEGREE = d
        try:
            pr = P1.p1c_fit_predict(M[fam_idx], np.searchsorted(fam_idx, anc), t["a"][anc], t["b"][anc], M)
        finally:
            P1.P1C_DEGREE = old
        rows.append({"kind": "surrogate", "model": ["P1C" if d == old else "polyfit", d], "target": "ab",
                     "size": pr["terms"], "scores": R.score_all(t, grid, pr["stable"], tests, mask)})
    return rows


def label_rows(X, anc, tests, mask):
    rows = R.baseline_rows(X, anc, tests, mask)
    specs = [("poly", d) for d in (1, 2, 3, 4, 6, 8, 12) if L.n_terms(d) * 2 <= len(anc)]
    specs += [("rbf", "quintic"), ("rbf", "thin_plate_spline")]
    rows += R.surrogate_rows(X, anc, tests, mask, specs=specs, targets=("label",))
    return rows


def work(job):
    os.environ["OMP_NUM_THREADS"] = "1"
    t, grid, M, order = setup()
    N = len(M)
    allidx = np.arange(N)
    part = job["part"]
    out = dict(job)
    if part == "ladder":
        anc = order[: job["n"]]
        tests = {"all": np.setdiff1d(allidx, anc)}
        row, _ = p1_row(M, allidx, anc, tests, None)
        rows = [row] + poly_rows(allidx, anc, tests, None, (2, 4, 6, 8, 12, 16, 20))
        for vs in ("logm_iso", "m_iso"):
            X = L.Normaliser(vs, t["m1"], t["m2"])(t["m1"], t["m2"])
            for r in label_rows(X, anc, tests, None):
                r["varset"] = vs
                rows.append(r)
        out["rows"] = rows
    elif part == "starts":
        rng = np.random.default_rng(1000 + job["seed"])
        x, _ = P1.variables(M)
        if job["rule"] == "fps_start":
            first = int(rng.integers(N))
            o = [first]
            dmin = ((x - x[first]) ** 2).sum(1)
            for _ in range(1, max(LADDER)):
                nxt = int(np.argmax(dmin))
                o.append(nxt)
                dmin = np.minimum(dmin, ((x - x[nxt]) ** 2).sum(1))
            o = np.array(o)
        else:
            o = rng.permutation(N)[: max(LADDER)]
        rows = []
        for n in LADDER:
            anc = np.sort(o[:n])
            row, _ = p1_row(M, allidx, anc, {"all": np.setdiff1d(allidx, anc)}, None)
            row["n"] = n
            rows.append(row)
        out["rows"] = rows
    elif part == "noise":
        rows = []
        for n in (100, 300, 1000):
            anc = order[:n]
            test = np.setdiff1d(allidx, anc)
            for sigma in (0.0, 1e-8, 1e-6, 1e-4, 1e-3, 1e-2):
                for seed in range(3 if sigma else 1):
                    rng = np.random.default_rng(seed)
                    a = t["a"][anc] + sigma * (1 + np.abs(t["a"][anc])) * rng.standard_normal(n)
                    b = t["b"][anc] + sigma * (1 + np.abs(t["b"][anc])) * rng.standard_normal(n)
                    pr = P1.predict(P1.fit(M, anc, a, b), M)
                    c = L.confusion(t["stable"][test], pr["stable"][test])
                    rows.append({"n": n, "sigma": sigma, "seed": seed, "bal_acc": c["bal_acc"],
                                 "wrong": c["FN"] + c["FP"]})
        out["rows"] = rows
    elif part == "extrap":
        train, test, bands = S3.layout(job["layout"])
        tr = np.nonzero(train)[0]
        anc = np.sort(tr[P1.anchor_order(M[tr], job["n"])])
        uv = np.column_stack([np.log(t["m1"]), np.log(t["m2"])])
        dist = cKDTree(uv[tr]).query(uv)[0]
        tests = {"test": np.nonzero(test)[0]}
        for lo, hi in zip(DIST_BINS[:-1], DIST_BINS[1:]):
            k = np.nonzero(~train & (dist > lo) & (dist <= hi))[0]
            if len(k):
                tests[f"d>{lo}"] = k
        tests["train_rest"] = np.setdiff1d(tr, anc)
        row, _ = p1_row(M, tr, anc, tests, test)
        rows = [row]
        X = np.zeros((N, 2))
        X[:] = (uv - uv[tr].mean(0)) / np.abs(uv[tr] - uv[tr].mean(0)).max()
        rows += label_rows(X, anc, tests, test)
        out["rows"] = rows
        out["bins"] = {k: int(len(v)) for k, v in tests.items()}
        out["anchors_stable"] = int(t["stable"][anc].sum())
    elif part == "windows":
        w = S4.window(job["ci"], job["s"])
        widx = np.nonzero(w)[0]
        anc = np.sort(widx[P1.anchor_order(M[widx], job["n"])])
        tests = {"test": np.setdiff1d(widx, anc)}
        row, _ = p1_row(M, widx, anc, tests, w)
        rows = [row] + poly_rows(widx, anc, tests, w, (2, 4, 6, 8, 12))
        X = np.zeros((N, 2))
        X[widx] = P1.variables(M[widx])[0]
        rows += label_rows(X, anc, tests, w)
        out["rows"] = rows
        out["window_n"] = int(len(widx))
        out["anchors_stable"] = int(t["stable"][anc].sum())
    return out


def jobs_list():
    out = [{"id": f"ladder|{n}", "part": "ladder", "n": n} for n in LADDER]
    out += [{"id": f"starts|{rule}|{s}", "part": "starts", "rule": rule, "seed": s}
            for rule in ("fps_start", "random") for s in range(5)]
    out += [{"id": "noise", "part": "noise"}]
    out += [{"id": f"extrap|{lay}|{n}", "part": "extrap", "layout": lay, "n": n}
            for lay in S3.LAYOUTS for n in (30, 100, 300)]
    tab = S4.window_table()
    for key, v in tab.items():
        ci, s = int(key[1]), int(key.split("_s")[1])
        for n in S4.N_LIST:
            if n * 4 <= v["n"]:
                out.append({"id": f"windows|{key}|{n}", "part": "windows", "ci": ci, "s": s, "n": n, "window": key})
    return out


if __name__ == "__main__":
    from rfi import jobs
    print(jobs.run(work, jobs_list(), L.RES / "p1_eval.jsonl", workers=3, chunksize=1, log_every=20))
