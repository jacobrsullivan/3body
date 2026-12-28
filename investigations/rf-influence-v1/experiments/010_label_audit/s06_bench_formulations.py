"""CPU time of one figure-eight period with variational equations: full 12-dimensional system
(rfi.dynamics.flow_and_jacobian_mp, 156 equations) against the centre-of-mass-reduced system of
rfi.labels (72 equations), at 113 bits; and the reduced system at the first ladder precisions.

    .env/bin/python experiments/010_label_audit/s06_bench_formulations.py

Single process, best of two repetitions, process CPU time. Record: hristov fig8sat821 row 1
(development tier). Output: results/010_label_audit/bench_formulations.json.
"""
import json
import time

import mpmath as mp

import audit_lib as A
from rfi import catalog, dynamics as dyn, labels

if __name__ == "__main__":
    rec = catalog.load("hristov", "fig8sat821")[0]
    out = {"record": rec["id"], "reduced": {}}
    with mp.workprec(600):
        m, q, v, T, th, origin = labels.highprec_inputs(rec)
        flat = [mp.nstr(x, 60) for row in q for x in row] + [mp.nstr(x, 60) for row in v for x in row]
        best = 1e9
        for _ in range(2):
            t0 = time.process_time()
            dyn.flow_and_jacobian_mp(flat, ["1", "1", "1"], mp.nstr(T, 60), 2, 113)
            best = min(best, time.process_time() - t0)
        out["full_113_bits_cpu_s"] = best          # the first call includes building the integrator
        for prec in (80, 113, 160, 224):
            best, steps = 1e9, None
            for _ in range(2):
                r = labels.analyse_reduced(m, q, v, T, 2, prec, th)
                best, steps = min(best, r["cpu_seconds"]), r["nsteps"]
            out["reduced"][prec] = {"cpu_s": best, "steps": steps, "ms_per_step": 1e3 * best / steps,
                                    "margin": r["margin"], "closure": r["closure"]}
    out["full_over_reduced_113_bits"] = out["full_113_bits_cpu_s"] / out["reduced"][113]["cpu_s"]
    (A.OUT / "bench_formulations.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out, indent=1))
