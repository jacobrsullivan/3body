"""Step 3: EXTRAPOLATION study. Anchors only inside a training block of the mass plane; a gap; the
test block is on the other side. The nine layouts below were written down before any
extrapolation score was computed.

Run:  .env/bin/python experiments/030_boundary_surrogate/s03_extrap.py      (3 workers)
      .env/bin/python experiments/030_boundary_surrogate/s03_extrap.py layouts   (table only)
Outputs: results/030_boundary_surrogate/extrap.jsonl, extrap_layouts.json

Layouts. For a coordinate c in {m1, m2, m1/m2, m1 + m2} and its quantiles q over the catalogue:
  <c>_up   : train c <= q40, gap q40 < c <= q50, test c > q50
  <c>_down : train c >= q60, gap q50 <= c < q60, test c < q50
  centre_out : with (u, v) the logarithms of the masses mapped to [-1, 1]^2 and r = max(|u|, |v|):
               train r <= 0.4, gap 0.4 < r <= 0.5, test r > 0.5
Test bands (distance from the training block): the test block cut in three at the quantiles
q67 and q83 of c (q33 and q17 for the 'down' layouts); for centre_out at r = 0.67 and 0.83.
Anchors: farthest-point ordering inside the training block, in the model's own variables.
"""
import json
import os
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))
import bs_lib as L  # noqa: E402
import bs_run as R  # noqa: E402

N_LIST = (30, 100, 300)
VARSETS = ("m", "sqrtm", "logm", "frac")
COORDS = {"m1": lambda m1, m2: m1, "m2": lambda m1, m2: m2,
          "ratio": lambda m1, m2: m1 / m2, "sum": lambda m1, m2: m1 + m2}
LAYOUTS = [f"{c}_{d}" for c in COORDS for d in ("up", "down")] + ["centre_out"]


def layout(name):
    """Returns boolean arrays train, test and the three test bands (near, mid, far)."""
    t, _ = R.table()
    m1, m2 = t["m1"], t["m2"]
    if name == "centre_out":
        U = L.Normaliser("logm", m1, m2)(m1, m2)
        r = np.abs(U).max(1)
        train, test = r <= 0.4, r > 0.5
        bands = [test & (r <= 0.67), (r > 0.67) & (r <= 0.83), r > 0.83]
        return train, test, bands
    cname, direction = name.rsplit("_", 1)
    c = COORDS[cname](m1, m2)
    q = lambda p: np.quantile(c, p)  # noqa: E731
    if direction == "up":
        train, test = c <= q(0.4), c > q(0.5)
        bands = [test & (c <= q(0.67)), (c > q(0.67)) & (c <= q(0.83)), c > q(0.83)]
    else:
        train, test = c >= q(0.6), c < q(0.5)
        bands = [test & (c >= q(0.33)), (c < q(0.33)) & (c >= q(0.17)), c < q(0.17)]
    return train, test, bands


def layout_table():
    t, grid = R.table()
    st = t["stable"]
    out = {}
    for name in LAYOUTS:
        train, test, bands = layout(name)
        out[name] = {
            "train": int(train.sum()), "train_stable": int((train & st).sum()),
            "train_boundary_edges": int(len(grid.boundary(st, train))),
            "test": int(test.sum()), "test_stable": int((test & st).sum()),
            "test_boundary_edges": int(len(grid.boundary(st, test))),
            "bands": [{"n": int(b.sum()), "stable": int((b & st).sum())} for b in bands],
        }
    return out


def work(job):
    os.environ["OMP_NUM_THREADS"] = "1"
    t, grid = R.table()
    m1, m2 = t["m1"], t["m2"]
    X = L.Normaliser(job["varset"], m1, m2)(m1, m2)
    train, test, bands = layout(job["layout"])
    tr_idx = np.nonzero(train)[0]
    anc = tr_idx[L.fps_order(X[tr_idx], job["n"])]
    tests = {"test": np.nonzero(test)[0], "near": np.nonzero(bands[0])[0],
             "mid": np.nonzero(bands[1])[0], "far": np.nonzero(bands[2])[0],
             "train_rest": np.setdiff1d(tr_idx, anc)}
    rows = R.surrogate_rows(X, anc, tests, mask=test, specs=R.specs_for(job["n"]))
    rows += R.baseline_rows(X, anc, tests, mask=test)
    y = t["stable"][anc]
    return {**job, "anchors_stable": int(y.sum()), "anchors_unstable": int((~y).sum()), "rows": rows}


def jobs_list():
    return [{"id": f"{lay}|{vs}|{n}", "layout": lay, "varset": vs, "n": n}
            for lay in LAYOUTS for vs in VARSETS for n in N_LIST]


if __name__ == "__main__":
    tab = layout_table()
    (L.RES / "extrap_layouts.json").write_text(json.dumps(tab, indent=1))
    for k, v in tab.items():
        print(k, {a: b for a, b in v.items() if a != "bands"}, [(b["n"], b["stable"]) for b in v["bands"]])
    if len(sys.argv) > 1 and sys.argv[1] == "layouts":
        sys.exit(0)
    from rfi import jobs
    print(jobs.run(work, jobs_list(), L.RES / "extrap.jsonl", workers=3, chunksize=1, log_every=10))
