"""Step 4: TRANSFER check on sub-windows of the development family.

The sealed family spans m1 in [0.8, 1.1], m2 in [0.7, 1.2]: a box of 0.318 x 0.539 in the
logarithms of the masses. Here the same procedures are applied, unchanged, inside windows of the
development family that have that shape (scale 1) or 2 and 4 times its sides, centred on five
points near the stability boundary. Each window is treated as a family of its own: anchors by
farthest-point ordering inside the window, test on the window's other orbits. The window list
was written down before any window score was computed.

Run:  .env/bin/python experiments/030_boundary_surrogate/s04_windows.py     (3 workers)
Outputs: results/030_boundary_surrogate/windows.jsonl, windows_table.json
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

CENTRES = ((9.6, 1.5), (9.0, 5.0), (7.2, 11.3), (5.5, 18.0), (3.6, 27.0))     # (m1, m2)
SCALES = (1, 2, 4)
SIDE = (np.log(1.1 / 0.8), np.log(1.2 / 0.7))                               # sealed family's box
N_LIST = (10, 20, 30, 50, 100, 200)
VARSETS = ("logm_iso", "logm", "m_iso")


def window(ci, s):
    t, _ = R.table()
    c1, c2 = CENTRES[ci]
    return (np.abs(np.log(t["m1"] / c1)) <= s * SIDE[0] / 2) & (np.abs(np.log(t["m2"] / c2)) <= s * SIDE[1] / 2)


def window_table():
    t, grid = R.table()
    st = t["stable"]
    out = {}
    for ci in range(len(CENTRES)):
        for s in SCALES:
            w = window(ci, s)
            out[f"c{ci}_s{s}"] = {"centre": CENTRES[ci], "scale": s, "n": int(w.sum()), "stable": int((w & st).sum()),
                                  "boundary_edges": int(len(grid.boundary(st, w))),
                                  "abs_margin_median": float(np.median(np.abs(t["margin"][w])))}
    return out


def work(job):
    os.environ["OMP_NUM_THREADS"] = "1"
    t, grid = R.table()
    w = window(job["ci"], job["s"])
    widx = np.nonzero(w)[0]
    X = np.zeros((len(w), 2))
    X[widx] = L.Normaliser(job["varset"], t["m1"][widx], t["m2"][widx])(t["m1"][widx], t["m2"][widx])
    anc = widx[L.fps_order(X[widx], job["n"])]
    tests = {"test": np.setdiff1d(widx, anc)}
    # predictions are needed only inside the window; restrict the arrays to it for speed
    rows = _rows_in_window(X, widx, anc, tests, w, job["n"])
    y = t["stable"][anc]
    return {**job, "window_n": int(len(widx)), "anchors_stable": int(y.sum()),
            "anchors_unstable": int((~y).sum()), "rows": rows}


def _rows_in_window(X, widx, anc, tests, w, n):
    rows = R.surrogate_rows(X, anc, tests, mask=w, specs=R.specs_for(n, light=True),
                            targets=("ab", "rho", "label"))
    rows += R.baseline_rows(X, anc, tests, mask=w)
    return rows


def jobs_list():
    tab = window_table()
    out = []
    for key, v in tab.items():
        ci, s = int(key[1]), int(key.split("_s")[1])
        for vs in VARSETS:
            for n in N_LIST:
                if n * 4 <= v["n"]:
                    out.append({"id": f"{key}|{vs}|{n}", "ci": ci, "s": s, "varset": vs, "n": n})
    return out


if __name__ == "__main__":
    tab = window_table()
    (L.RES / "windows_table.json").write_text(json.dumps(tab, indent=1))
    for k, v in tab.items():
        print(k, v)
    if len(sys.argv) > 1 and sys.argv[1] == "table":
        sys.exit(0)
    from rfi import jobs
    print(jobs.run(work, jobs_list(), L.RES / "windows.jsonl", workers=3, chunksize=1, log_every=20))
