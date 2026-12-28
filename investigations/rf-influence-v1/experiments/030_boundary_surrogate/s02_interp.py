"""Step 2: INTERPOLATION study. Anchors spread over the whole family by a label-free rule; every
other catalogue orbit is a test point.

Run:  .env/bin/python experiments/030_boundary_surrogate/s02_interp.py     (3 workers, see README)
Output: results/030_boundary_surrogate/interp.jsonl  (one line per anchor design; resumable)

Anchor designs: farthest-point ordering in each variable set (nested in n), and uniformly random
subsets (seeds 0, 1, 2) for the variable sets m and logm.
"""
import os
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))
import bs_lib as L  # noqa: E402
import bs_run as R  # noqa: E402

N_LIST = (10, 20, 30, 50, 75, 100, 150, 200, 300, 500, 750, 1000)
_ORD = {}


def anchors(varset, rule, seed, n):
    t, _ = R.table()
    X = L.Normaliser(varset, t["m1"], t["m2"])(t["m1"], t["m2"])
    key = (varset, rule, seed)
    if key not in _ORD:
        _ORD[key] = L.fps_order(X, max(N_LIST)) if rule == "fps" else L.random_order(len(X), max(N_LIST), seed)
    return X, _ORD[key][:n]


def work(job):
    os.environ["OMP_NUM_THREADS"] = "1"
    t, grid = R.table()
    X, anc = anchors(job["varset"], job["rule"], job["seed"], job["n"])
    test = np.setdiff1d(np.arange(len(X)), anc)
    tests = {"all": test}
    rows = R.surrogate_rows(X, anc, tests, specs=R.specs_for(job["n"]))
    rows += R.baseline_rows(X, anc, tests)
    y = t["stable"][anc]
    return {**job, "anchors_stable": int(y.sum()), "anchors_unstable": int((~y).sum()), "rows": rows}


def jobs_list():
    out = []
    for vs in ("m", "sqrtm", "logm", "frac"):
        for n in N_LIST:
            out.append({"id": f"{vs}|fps|0|{n}", "varset": vs, "rule": "fps", "seed": 0, "n": n})
    for vs in ("m", "logm"):
        for seed in (0, 1, 2):
            for n in N_LIST:
                out.append({"id": f"{vs}|random|{seed}|{n}", "varset": vs, "rule": "random", "seed": seed, "n": n})
    return out


if __name__ == "__main__":
    from rfi import jobs
    print(jobs.run(work, jobs_list(), L.RES / "interp.jsonl", workers=3, chunksize=1, log_every=10))
