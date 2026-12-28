"""Round 4, experiment 131 (families): the generators of N1, N2 and N3 against the scout's.

DEVELOPMENT PHASE, before the round-4 freeze. The generators of this folder are copies of the
scout's (experiments/130_round4_design/families/g_probe.py: chs_build, coq_build, pmr_build).
This check builds, with the generators of this folder, the orbit of every draw of the scout's
three seeded probes (their labels are read from results/130_round4_design/families/
probe_<name>.jsonl) and compares the result with the scout's stored solution: built or not, and
the five numbers (x1, v1, v2, T, theta). Only orbits are built; the probe orbits are among the
259 orbits excluded from every list.

Run from the campaign folder, with PYTHONDONTWRITEBYTECODE=1 exported:
    .env/bin/python -B experiments/131_round4_families/check_against_scout.py
Writes results/131_round4_families/scout_reproduction.json.
"""
from __future__ import annotations

import json

import numpy as np

import r4f_lib as F
import r4f_lists as L

PAIRS = (("N1", "chs"), ("N2", "coq"), ("N3", "pmr"))


def main():
    print(F.BANNER)
    res = {"status": F.BANNER, "sets": {}}
    for key, name in PAIRS:
        mod = L.module(key)
        rows = F.read_jsonl(F.ROOT / "results" / "130_round4_design" / "families" / ("probe_%s.jsonl" % name))
        same_built = same_bits = 0
        worst = 0.0
        for r in rows:
            d = dict(r["draw"])
            _masses, y, _info = mod.solve(d)
            built = y is not None
            same_built += built == bool(r.get("built"))
            if built and r.get("built"):
                ys = np.asarray(r["y"], dtype=float)
                same_bits += bool(np.array_equal(np.asarray(y, dtype=float), ys))
                worst = max(worst, float(np.max(np.abs(np.asarray(y) - ys) / np.maximum(np.abs(ys), 1e-300))))
        n_built = sum(1 for r in rows if r.get("built"))
        res["sets"][key] = {"scout_probe": name, "draws": len(rows), "built_by_the_scout": n_built,
                            "same_built_flag": same_built, "solutions_equal_bit_for_bit": same_bits,
                            "largest_relative_difference_of_a_solution": worst}
        print(key, res["sets"][key], flush=True)
    F.write_json(F.OUT / "scout_reproduction.json", res)


if __name__ == "__main__":
    main()
