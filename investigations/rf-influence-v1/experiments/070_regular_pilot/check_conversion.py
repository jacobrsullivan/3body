"""Check of the conversion used in experiment 070 between a displacement and normal-form
amplitudes (pilot_lib.mode_amplitudes): place a point on the slice of rfi.normal_form at known
amplitudes (z_1, z_2), read the amplitudes back by symplectic projection of the inertial
displacement on the stored mode vectors, and compare.

    .env/bin/python experiments/070_regular_pilot/check_conversion.py RUN_DIR [RUN_DIR ...]

Reads prep.jsonl of each run folder (every linearly stable orbit with a computable twist); writes
results/070_regular_pilot/conversion_check.json. No long integration; a few seconds.
"""
import json
import pathlib
import sys

import pilot_lib as pl
import run_regular_test as rr

import numpy as np  # noqa: E402

from rfi import normal_form as nf  # noqa: E402

AMPLITUDES = (1e-6, 1e-4, 1e-2)      # |z_1|; |z_2| = |z_1| / 2
TRIALS = 4                           # random angles, seeds 0..3

if __name__ == "__main__":
    out = {"amplitudes": AMPLITUDES, "trials": TRIALS, "runs": {}}
    for d in sys.argv[1:]:
        rows = []
        for p in pl.read_jsonl(pathlib.Path(d) / "prep.jsonl"):
            tw = p.get("twist") or {}
            if p.get("status") != "ok" or tw.get("status") != "ok":
                continue
            masses = np.array(p["orb"]["masses"])
            fr = nf.Frame(np.array(tw["x0"]), masses)
            modes = rr._modes(tw)
            s_modes = [fr.Pi @ rr._to_reduced_tangent(m, masses) for m in modes]
            base = nf.from_reduced(np.array(tw["x0"]), masses)
            worst = []
            for zabs in AMPLITUDES:
                err = 0.0
                for trial in range(TRIALS):
                    rng = np.random.default_rng(trial)
                    z = [zabs * np.exp(2j * np.pi * rng.random()), 0.5 * zabs * np.exp(2j * np.pi * rng.random())]
                    s = 2 * np.real(z[0] * s_modes[0] + z[1] * s_modes[1])
                    state = nf.from_reduced(fr.slice_point(s), masses)
                    zr = pl.mode_amplitudes(state - base, modes, tw["sigma"], masses)
                    err = max(err, abs(zr[0] - z[0]) / zabs, abs(zr[1] - z[1]) / zabs)
                worst.append(err)
            rows.append({"id": p["id"], "relative_error_by_amplitude": worst})
        a = np.array([r["relative_error_by_amplitude"] for r in rows])
        out["runs"][pathlib.Path(d).name] = {"n_orbits": len(rows), "max_relative_error_by_amplitude": a.max(axis=0).tolist(),
                                             "median_relative_error_by_amplitude": np.median(a, axis=0).tolist(),
                                             "orbits": rows}
        print(pathlib.Path(d).name, len(rows), "orbits; largest relative error of the recovered amplitudes at |z_1| =",
              dict(zip(AMPLITUDES, a.max(axis=0).tolist())))
    pl.write_json(pl.ROOT / "results" / "070_regular_pilot" / "conversion_check.json", out)
