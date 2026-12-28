"""Experiment 060, part 3 (accuracy): recompute the twist from another starting point.

For every roadmap_case2 orbit of the job, and for the Hristov orbits of the job with period up
to MAX_PERIOD whose twist status is "ok", the analysis is repeated with the starting point moved
along the orbit by 0.37 T. The twist matrix is invariant, so the difference measures the true
numerical error, to be compared with the internal estimate (tau_err_rel).

Run from the investigation root after twist_job.py (4 workers, a few minutes):
    .env/bin/python experiments/060_twist_dev/shift_check.py
Output: results/060_twist_dev/shift_check.jsonl and shift_check_summary.json.
"""
import json
import math
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from rfi import jobs, normal_form as nf  # noqa: E402

OUT = ROOT / "results" / "060_twist_dev"
SHIFT = 0.37
MAX_PERIOD = 130.0
WORKERS = 4


def work(item):
    r = nf.analyse(item["state0"], item["masses"], item["period"], item["relative_rotation"],
                   start_shift=SHIFT, res_tol=0.0, err_tol=math.inf)
    out = {"id": item["id"], "subset": item["subset"], "status": r["status"], "delta4": item["delta4"],
           "estimate_base": item["tau_err_rel"]}
    if r["status"] == "ok":
        tb, ts = np.array(item["tau"]), np.array(r["tau"])
        out.update({"tau_rel_diff": float(np.abs(tb - ts).max() / np.abs(tb).max()),
                    "det_rel_diff": abs(item["det_tau"] - r["det_tau"]) / abs(item["det_tau"]),
                    "omega_diff": float(np.abs(np.array(item["omega"]) - np.array(r["omega"])).max()),
                    "sigma_equal": r["sigma"] == item["sigma"], "estimate_shifted": r["tau_err_rel"]})
    return nf.jsonable(out)


def pct(v):
    a = np.array([x for x in v if x is not None], dtype=float)
    return {"n": int(len(a)), **{f"p{p}": float(np.percentile(a, p)) for p in (0, 25, 50, 75, 95, 100)}} if len(a) else None


if __name__ == "__main__":
    items = []
    for name in ("roadmap_case2", "fig8sat821", "chor462"):
        path = OUT / f"{name}.jsonl"
        if not path.exists():
            continue
        for line in path.read_text().splitlines():
            r = json.loads(line)
            t = r.get("twist")
            if not t or t["status"] != "ok" or (name != "roadmap_case2" and t["period"] > MAX_PERIOD):
                continue
            if nf.apply_thresholds(dict(t))["status"] != "ok":
                continue
            items.append({"id": r["id"], "subset": name, "state0": t["state0"], "masses": t["masses"], "period": t["period"],
                          "relative_rotation": t["relative_rotation"], "tau": t["tau"], "det_tau": t["det_tau"],
                          "omega": t["omega"], "sigma": t["sigma"], "delta4": t["delta4"], "tau_err_rel": t["tau_err_rel"]})
    print("orbits:", len(items), flush=True)
    print(jobs.run(work, items, OUT / "shift_check.jsonl", workers=WORKERS, chunksize=2, log_every=50), flush=True)
    rows = jobs.read(OUT / "shift_check.jsonl")
    summary = {}
    for name in ("roadmap_case2", "fig8sat821", "chor462"):
        sub = [r for r in rows if r["subset"] == name]
        ok = [r for r in sub if r["status"] == "ok"]
        if not sub:
            continue
        summary[name] = {"n": len(sub), "n_ok": len(ok), "sigma_equal": sum(1 for r in ok if r["sigma_equal"]),
                         "tau_rel_diff": pct([r["tau_rel_diff"] for r in ok]), "det_rel_diff": pct([r["det_rel_diff"] for r in ok]),
                         "omega_diff": pct([r["omega_diff"] for r in ok]),
                         "true_over_estimate": pct([r["tau_rel_diff"] / max(r["estimate_base"], r["estimate_shifted"]) for r in ok]),
                         "worst": sorted(ok, key=lambda r: -r["tau_rel_diff"])[:3]}
        print(name, json.dumps(summary[name], indent=1))
    (OUT / "shift_check_summary.json").write_text(json.dumps(summary, indent=1))
