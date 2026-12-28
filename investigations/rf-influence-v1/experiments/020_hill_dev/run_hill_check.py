"""Experiment 020, part 1b: is N numerics? Hill's matrix against the N -> infinity limit.

For a sub-sample of the study orbits and for K in (0, 2, 4, 8, 16, 32, 64, all), the Hill matrix
is solved on the ladder N = 16, 24, 36, 54, 81, 122. Recorded per N: the change of the
characteristic coefficients against the previous N (a diagnostic that needs no reference), the
window weight defect, and the distance to the direct integration of the same K-truncated field
(route 'ode', which has no N). The ladder stops once the change is below 1e-9.

    .env/bin/python experiments/020_hill_dev/run_hill_check.py [--workers=N]

Output: results/020_hill_dev/hill_check.jsonl (one line per orbit; resumable).
"""
import pathlib
import sys
import time

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common  # noqa: E402
from rfi import dynamics as dyn, hill, jobs  # noqa: E402

LADDER = (16, 24, 36, 54, 81, 122)
KS = (0, 2, 4, 8, 16, 32, 64, None)
STOP = 1e-9


def sub_sample():
    out = list(common.items("benchmarks"))
    rng = np.random.default_rng(common.SEED + 10)
    c2 = common.items("case2")
    for s in range(9):                                   # 1 per margin stratum, 9 in all
        grp = [r for r in c2 if r["stratum"] == s]
        out += [grp[i] for i in sorted(rng.choice(len(grp), 3, replace=False))][:1]
    c1 = common.items("case1")
    out += [c1[i] for i in sorted(rng.choice(len(c1), 12, replace=False))][:4]
    sat = sorted(common.items("fig8sat821"), key=lambda r: r["period"])
    out += sat[2:5]                                      # three short satellites (after the two copies of the figure-eight)
    return out


def work(rec):
    t0 = time.time()
    s0 = dyn.flatten(rec["q0"], rec["v0"])
    m, T, th = [float(x) for x in rec["masses"]], float(rec["period"]), float(rec["relative_rotation"])
    out = {"id": rec["id"], "subset": rec["subset"], "clocks": {}}
    for p in (0.0, 1.5):
        tab = hill.table_auto(s0, m, T, rec["dim"], th, p)
        ck = {"ns": tab.ns, "H_tidal": tab.meta["H_tidal"], "K": {}}
        for K in KS:
            ode = hill.floquet_ode(tab, 256 if K is None else K)
            rows, prev = [], None
            for N in LADDER:
                vec = (N == 36)
                h = hill.floquet_hill(tab, N, K, vectors=vec)
                row = {"N": N, "to_ode": hill.index_change(h, ode), "weight_defect": h["weight_defect"],
                       "verdict": h["verdict"], "margin": h["margin"],
                       "dN": None if prev is None else hill.index_change(prev, h)}
                if vec:
                    row["tail_weight"], row["centroid"] = h["tail_weight"], h["centroid"]
                rows.append(row)
                if prev is not None and row["dN"] <= STOP:
                    break
                prev = h
            ck["K"]["all" if K is None else str(K)] = {
                "ode_verdict": ode["verdict"], "ode_margin": ode["margin"], "ode_overflow": ode["overflow"],
                "rows": rows}
        out["clocks"][str(p)] = ck
    out["seconds"] = time.time() - t0
    import json
    return json.loads(json.dumps(out, default=float).replace("NaN", "null").replace("-Infinity", '"-inf"')
                      .replace("Infinity", '"inf"'))


if __name__ == "__main__":
    workers = min(4, int(next((a.split("=")[1] for a in sys.argv[1:] if a.startswith("--workers=")), 4)))
    its = sub_sample()
    print(len(its), "orbits", flush=True)
    print(jobs.run(work, its, common.OUT / "hill_check.jsonl", workers=workers, chunksize=1, log_every=5))
