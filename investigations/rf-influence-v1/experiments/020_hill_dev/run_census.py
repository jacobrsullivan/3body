"""Experiment 020, part 2d: census of the time-averaged field from the regularised clock.

The plain-time average G_0 = (1/T) int G dt is poorly sampled on a uniform time grid when the
orbit has close approaches (the equal695 orbits). The clock table gives the same matrix without
that problem:  G_0 = (g G)_0 / g_0  (both sides are int G dt divided by T). This script computes
it from the p = 1.5 table for every orbit of the study samples.

    .env/bin/python experiments/020_hill_dev/run_census.py [--workers=N]

Output: results/020_hill_dev/census.jsonl
"""
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common  # noqa: E402
from rfi import dynamics as dyn, hill, jobs  # noqa: E402


def work(rec):
    out = {"id": rec["id"], "subset": rec["subset"]}
    try:
        s0 = dyn.flatten(rec["q0"], rec["v0"])
        m, T, th = [float(x) for x in rec["masses"]], float(rec["period"]), float(rec["relative_rotation"])
        tab = hill.table_auto(s0, m, T, rec["dim"], th, 1.5, kcheck=8, rtol=1e-10, ns0=4096)
        G0 = (tab.gG[0] / tab.gk[0]).real
        ev = np.sort(np.linalg.eigvalsh(0.5 * (G0 + G0.T)))
        sc = (T / (2 * np.pi)) ** 2
        mu = np.linalg.eigvals(np.block([[-tab.w * tab.J, np.eye(tab.d)], [G0, -tab.w * tab.J]]))
        out.update({"eigs_scaled": [float(x * sc) for x in ev], "trace_scaled": float(np.trace(G0) * sc),
                    "n_repelling": int(np.sum(ev > 1e-12 * np.max(np.abs(ev)))),
                    "K0_max_re_T": float(np.max(mu.real) * T), "table_err": tab.meta["table_err"],
                    "table_converged": tab.meta["table_converged"], "ns": tab.ns,
                    "rmin": tab.meta["rmin_sampled"], "closure": tab.meta["closure"]})
    except Exception as exc:  # noqa: BLE001
        out["error"] = repr(exc)[:300]
    return out


if __name__ == "__main__":
    workers = min(4, int(next((a.split("=")[1] for a in sys.argv[1:] if a.startswith("--workers=")), 4)))
    its = [it for sub in common.SUBSETS for it in common.items(sub)]
    print(len(its), "orbits", flush=True)
    print(jobs.run(work, its, common.OUT / "census.jsonl", workers=workers, chunksize=8, log_every=500))
