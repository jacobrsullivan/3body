"""Experiment 020, part 2e: which harmonics matter?

For a few orbits, one harmonic j (the pair +j, -j) is removed from the otherwise complete table
and the exact Floquet problem of the damaged field is solved (route 'ode'). "Complete" means
K_ref = 256, a size at which the undamaged field reproduces the monodromy route for the orbits
chosen (the script records that check). Plain time and clock p = 1.5; with the clock, removing
harmonic j removes both g_j and (g G)_j.

    .env/bin/python experiments/020_hill_dev/run_harmonic_removal.py

Output: results/020_hill_dev/harmonic_removal.json
"""
import json
import pathlib
import sys

import numpy as np

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common  # noqa: E402
from rfi import dynamics as dyn, hill, labels  # noqa: E402

KREF = 256
JMAX = 40


def chosen():
    b = {r["id"]: r for r in common.items("benchmarks")}
    out = [b[k] for k in ("bench-figure8-refined", "bench-lagrange-e0.3-m1_0.01_0.001",
                          "bench-hier-pro-ratio5-m1_1_0.01", "bench-hier-retro-ratio5-m1_1_0.01",
                          "bench-hier-pro-ratio10-m1_1_1")]
    c2 = sorted(common.items("case2"), key=lambda r: r["id"])
    for s in (8, 6, 4, 2):                                # two orbits from four margin strata
        out += [r for r in c2 if r["stratum"] == s][:2]
    out += sorted(common.items("case1"), key=lambda r: r["id"])[:2]
    return out


if __name__ == "__main__":
    res = []
    for rec in chosen():
        s0 = dyn.flatten(rec["q0"], rec["v0"])
        m, T, th = [float(x) for x in rec["masses"]], float(rec["period"]), float(rec["relative_rotation"])
        ref = labels.analyse_double(s0, m, T, rec["dim"], th)
        row = {"id": rec["id"], "ref_coeffs": ref["coeffs"], "ref_margin": ref["margin"], "clocks": {}}
        for p in (0.0, 1.5):
            tab = hill.table_auto(s0, m, T, rec["dim"], th, p)
            full = hill.floquet_ode(tab, KREF)
            ck = {"H_tidal": tab.meta["H_tidal"], "norms": [float(x) for x in tab.norms(JMAX)],
                  "full_coeffs": full["coeffs"], "full_margin": full["margin"],
                  "full_vs_ref": float(np.max(np.abs(np.array(full["coeffs"]) - ref["coeffs"])
                                              / (1 + np.abs(ref["coeffs"])))),
                  "removed": []}
            for j in range(0, JMAX + 1):
                r = hill.floquet_ode(tab, KREF, drop=(j,))
                ck["removed"].append({"j": j, "coeffs": r["coeffs"], "margin": r["margin"],
                                      "verdict": r["verdict"], "overflow": r["overflow"],
                                      "change": hill.index_change(r, full)})
            row["clocks"][str(p)] = ck
        res.append(row)
        print(rec["id"], "done", flush=True)
    txt = json.dumps(res, default=float).replace("NaN", "null").replace("-Infinity", '"-inf"').replace("Infinity", '"inf"')
    (common.OUT / "harmonic_removal.json").write_text(txt)
