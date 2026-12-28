"""Experiment 060, part 3: twist matrix and resonance data for development-tier orbits.

Run from the investigation root:
    .env/bin/python experiments/060_twist_dev/twist_job.py            # all three subsets
    .env/bin/python experiments/060_twist_dev/twist_job.py fig8sat821 # one subset

Subsets (development tier only, loaded through rfi.catalog):
    hristov / fig8sat821     the 82 rows the source flags linearly stable
    hristov / chor462        the 150 rows the source flags linearly stable
    liliao_large / roadmap_case2   300 of the 16,739 rows flagged stable, numpy seed 20261224

The source's flag only selects the orbits to try. For each orbit the verdict comes from
rfi.labels.label_record (double precision, two integrator tolerances, rung 0). The twist is
attempted only when that verdict is "stable"; otherwise the reason is recorded.

The job stores the raw computation (thresholds off: res_tol = 0, err_tol = inf); the final
status with the library's default thresholds is assigned by summarise.py through
rfi.normal_form.apply_thresholds, so thresholds can be changed without re-integrating.

Output: results/060_twist_dev/<subset>.jsonl, one JSON object per orbit (resumable).
Workers: 4. OMP_NUM_THREADS = 1 (set by rfi.jobs).
"""
import math
import pathlib
import sys
import time

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from rfi import catalog, dynamics as dyn, jobs, labels, normal_form as nf  # noqa: E402

OUT = ROOT / "results" / "060_twist_dev"
SEED = 20261224
N_SAMPLE = 300
WORKERS = 4
SUBSETS = {"fig8sat821": ("hristov", "fig8sat821"), "chor462": ("hristov", "chor462"),
           "roadmap_case2": ("liliao_large", "roadmap_case2")}


def work(item):
    t0 = time.time()
    out = {"id": item["id"], "subset": item["subset"], "period_in": item["period"],
           "relative_rotation_in": item["relative_rotation"], "masses": item["masses"]}
    lab = labels.label_record(item, max_rung=0)
    out["label"] = {"verdict": lab.get("verdict"), "margin": lab.get("margin"), "margin_err": lab.get("margin_err"),
                    "closure": [r["closure"] for r in lab.get("runs", [])], "error": lab.get("error")}
    out["seconds_label"] = time.time() - t0
    if lab.get("verdict") != "stable":
        out["twist"] = None
        out["not_attempted"] = f"rfi.labels verdict in double precision is '{lab.get('verdict')}'"
        return nf.jsonable(out)
    t1 = time.time()
    s0 = dyn.flatten(item["q0"], item["v0"])
    res = nf.analyse(s0, item["masses"], item["period"], item["relative_rotation"],
                     res_tol=0.0, err_tol=math.inf)
    res["scores_raw"] = nf.scores(res)
    out["twist"] = res
    out["seconds_twist"] = time.time() - t1
    return nf.jsonable(out)


def select(name):
    src, sub = SUBSETS[name]
    recs = catalog.load(src, sub)
    assert all(r["tier"] == "dev" for r in recs)
    flagged = [r for r in recs if (r.get("given") or {}).get("linearly_stable") is True]
    if name == "roadmap_case2":
        rng = np.random.default_rng(SEED)
        idx = sorted(rng.choice(len(flagged), N_SAMPLE, replace=False).tolist())
        flagged = [flagged[i] for i in idx]
    items = [{"id": r["id"], "subset": name, "dim": r["dim"], "masses": r["masses"], "q0": r["q0"], "v0": r["v0"],
              "period": r["period"], "relative_rotation": float(r.get("relative_rotation") or 0.0)}
             for r in flagged]
    items.sort(key=lambda it: it["period"])       # short orbits first
    return items


if __name__ == "__main__":
    names = sys.argv[1:] or list(SUBSETS)
    for name in names:
        items = select(name)
        print(name, "orbits selected:", len(items), flush=True)
        print(jobs.run(work, items, OUT / f"{name}.jsonl", workers=WORKERS, chunksize=1, log_every=20), flush=True)
