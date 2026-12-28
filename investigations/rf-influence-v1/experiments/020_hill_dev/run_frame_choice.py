"""Experiment 020, supplementary: does the choice of rotating frame change K_min?

An orbit periodic up to a rotation by theta is periodic in every frame turning at
w_n = (theta + 2 pi n) / T. With every harmonic read all frames give the same multipliers; with a
truncated table they need not. For a fixed-seed sub-sample of the relative periodic development
orbits (90 of the case2 sample, 10 per margin stratum; 30 of the case1 sample; the 4 hierarchical
benchmarks) and n = -2..3, clock p = 1.5, the K list of the study (to 64) is run by the direct
route. Recorded per frame: verdicts, margins, H_tidal and H_path of that frame.

    .env/bin/python experiments/020_hill_dev/run_frame_choice.py [--workers=N]

Output: results/020_hill_dev/frame_choice.jsonl
"""
import json
import pathlib
import sys
import time

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common  # noqa: E402
from rfi import dynamics as dyn, hill, jobs  # noqa: E402

FRAMES = (-2, -1, 0, 1, 2, 3)
P = 1.5


def sub_sample():
    rng = np.random.default_rng(common.SEED + 20)
    out = [r for r in common.items("benchmarks") if r["relative_rotation"] != 0.0]
    c2 = common.items("case2")
    for s in range(9):
        grp = [r for r in c2 if r["stratum"] == s]
        out += [grp[i] for i in sorted(rng.choice(len(grp), 10, replace=False))]
    c1 = common.items("case1")
    out += [c1[i] for i in sorted(rng.choice(len(c1), 30, replace=False))]
    return out


def work(rec):
    t0 = time.time()
    s0 = dyn.flatten(rec["q0"], rec["v0"])
    m, T, th = [float(x) for x in rec["masses"]], float(rec["period"]), float(rec["relative_rotation"])
    out = {"id": rec["id"], "subset": rec["subset"], "stratum": rec.get("stratum"),
           "label": common.reference(rec), "frames": {}}
    for n in FRAMES:
        tab = hill.table_auto(s0, m, T, rec["dim"], th, P, kcheck=64, frame_turns=n)
        res = {}
        for K in common.KLIST:
            r = hill.floquet_ode(tab, K)
            res[str(K)] = {"m": r["margin"], "o": bool(r["overflow"])}
        out["frames"][str(n)] = {"H_tidal": tab.meta["H_tidal"], "H_path": tab.meta["H_path"],
                                 "w_T": tab.w * T, "K": res}
    out["seconds"] = time.time() - t0
    return json.loads(json.dumps(out, default=float).replace("NaN", "null").replace("-Infinity", '"-inf"')
                      .replace("Infinity", '"inf"'))


if __name__ == "__main__":
    workers = min(4, int(next((a.split("=")[1] for a in sys.argv[1:] if a.startswith("--workers=")), 4)))
    its = sub_sample()
    print(len(its), "orbits", flush=True)
    print(jobs.run(work, its, common.OUT / "frame_choice.jsonl", workers=workers, chunksize=1, log_every=20))
