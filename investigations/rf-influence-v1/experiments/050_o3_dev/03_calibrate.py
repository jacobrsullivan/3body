"""Fix the indicator thresholds from control neighbourhoods whose status is taken as known.

Regular class:   circular Lagrange orbit inside the Routh range (beta = 0.29), rho = 1e-4, 3e-4, 1e-3;
                 figure-eight, rho = 1e-4, 3e-4 (deep inside the region described by Simo).
Chaotic class:   circular Euler orbit and circular Lagrange orbit with equal masses (beta = 9),
                 rho = 1e-4, 1e-3, 1e-2; indicator values of the neighbours still alive at a horizon.
64 neighbours each, N = 2000 periods, horizons 500, 1000, 2000.

Rule, written before the runs were looked at:
  drift threshold = 10 x (largest regular-class drift at N = 1000), rounded up to a half decade;
  MEGNO threshold = 3.0 (upper edge of the literature band 2.01 .. 3 for "regular or slightly
                    unstable"), raised to (largest regular-class value + 0.5, rounded up to 0.5) if
                    that is larger;
  energy bound    = 1e-9 relative, fixed a priori;
  check           = share of chaotic-class neighbours alive at a horizon that exceed neither threshold.

Run:  .env/bin/python experiments/050_o3_dev/03_calibrate.py      (5 workers)
Out:  results/050_o3_dev/runs.jsonl (appended, resumable), calibration.json, thresholds.json
"""
import json
import math

import numpy as np

from common import (CALIB_CHAOTIC, CALIB_REGULAR, HORIZONS_BASE, OUT, RUNS, WORKERS, by_control, ladder_jobs,
                    load_controls, read_jsonl)
from rfi import jobs
from rfi import neighbourhood as nb

if __name__ == "__main__":
    controls = load_controls()
    todo = []
    for key, idx in {**CALIB_REGULAR, **CALIB_CHAOTIC}.items():
        todo += ladder_jobs(controls, key, idx)
    print(jobs.run(nb.run_job, todo, RUNS, workers=WORKERS, chunksize=2, log_every=100))
    res = by_control(controls, read_jsonl(RUNS))

    def values(sets, hz):
        out = []
        for key, idx in sets.items():
            for r in res[key]:
                h = r["horizons"].get(str(hz), {})
                if r["rho_index"] in idx and h.get("alive"):
                    out.append((key, r["rho"], h["drift"], h["megno"], r["energy_err"]))
        return out

    summary = {"regular": {}, "chaotic": {}}
    q = [0, 0.5, 0.9, 0.99, 1.0]
    for hz in HORIZONS_BASE:
        for cls, sets in (("regular", CALIB_REGULAR), ("chaotic", CALIB_CHAOTIC)):
            v = values(sets, hz)
            n_total = sum(1 for key, idx in sets.items() for r in res[key] if r["rho_index"] in idx)
            d = np.array([x[2] for x in v])
            g = np.array([x[3] for x in v])
            summary[cls][str(hz)] = {
                "n_total": n_total, "n_alive": len(v),
                "drift_quantiles_0_50_90_99_100": [float(a) for a in np.quantile(d, q)] if len(v) else None,
                "megno_quantiles_0_50_90_99_100": [float(a) for a in np.quantile(g, q)] if len(v) else None,
                "max_energy_err": float(max((x[4] for x in v), default=0.0)),
                "per_set": {f"{key}@{rho:g}": {"n": sum(1 for x in v if x[0] == key and x[1] == rho),
                                               "drift_max": max((x[2] for x in v if x[0] == key and x[1] == rho), default=None),
                                               "megno_max": max((x[3] for x in v if x[0] == key and x[1] == rho), default=None),
                                               "megno_min": min((x[3] for x in v if x[0] == key and x[1] == rho), default=None)}
                            for key, idx in sets.items() for rho in sorted({r["rho"] for r in res[key] if r["rho_index"] in idx})},
            }
    dmax = summary["regular"]["1000"]["drift_quantiles_0_50_90_99_100"][-1]
    gmax = max(summary["regular"][str(h)]["megno_quantiles_0_50_90_99_100"][-1] for h in HORIZONS_BASE)
    thr = {"drift": float(10 ** (math.ceil(2 * math.log10(10 * dmax)) / 2)),
           "megno": float(max(3.0, math.ceil(2 * (gmax + 0.5)) / 2)), "energy": 1e-9}
    check = {}
    for hz in HORIZONS_BASE:
        v = values(CALIB_CHAOTIC, hz)
        miss = sum(1 for x in v if x[2] <= thr["drift"] and x[3] <= thr["megno"])
        vr = values(CALIB_REGULAR, hz)
        false = sum(1 for x in vr if x[2] > thr["drift"] or x[3] > thr["megno"])
        check[str(hz)] = {"chaotic_alive": len(v), "chaotic_below_both_thresholds": miss,
                          "regular_alive": len(vr), "regular_above_a_threshold": false}
    (OUT / "calibration.json").write_text(json.dumps({"summary": summary, "check": check}, indent=1))
    (OUT / "thresholds.json").write_text(json.dumps({
        "thresholds": thr, "rule": "drift: 10 x max regular-class drift at N=1000, rounded up to a half decade; "
                                   "megno: max(3.0, max regular-class value + 0.5 rounded up to 0.5); energy: 1e-9 a priori",
        "inputs": {"regular_drift_max_N1000": dmax, "regular_megno_max_any_N": gmax}}, indent=1))
    print(json.dumps(summary, indent=1))
    print("thresholds", thr)
    print("check", check)
