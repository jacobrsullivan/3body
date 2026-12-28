"""Round 4, rule library: the stand-in orbits against the candidate list of control set K.

PARAMETERS ONLY. Nothing is computed on any candidate of a round-4 test list: this script reads
the three parameters (beta, q, e) of the 300 candidates of set K from
results/131_round4_families/lists/K_test_records.json (written by another task) and compares them
with the parameters of every stand-in draw that experiment 132 examined (the 24 kept orbits and
the draws walked before them, which got a linear stability label from the frozen preparation).

The stand-ins are elliptic Lagrange solutions, the family of set K. Those of the class "medium"
lie partly inside the region of set K. A candidate of set K that coincided with a stand-in draw
would no longer be an orbit on which nothing was computed before the freeze.

Distance: in the unit box of the region of set K (beta, log10 q, e), as
experiments/111_lagrange_rehearsal/lagrange_family.py measures it.

Run:  ../../.env/bin/python -B r4_standin_exclusion.py
Writes results/132_round4_rule/standin_vs_K_list.json.
"""
from __future__ import annotations

import json
import math
import pathlib

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "results" / "132_round4_rule"
K_LIST = ROOT / "results" / "131_round4_families" / "lists" / "K_test_records.json"
REGION = {"beta": (0.08, 1.25), "log10_q": (-1.5, 0.0), "e": (0.10, 0.60)}


def scaled(beta, q, e):
    return np.array([(beta - REGION["beta"][0]) / (REGION["beta"][1] - REGION["beta"][0]),
                     (math.log10(q) - REGION["log10_q"][0]) / (REGION["log10_q"][1] - REGION["log10_q"][0]),
                     (e - REGION["e"][0]) / (REGION["e"][1] - REGION["e"][0])])


def main():
    mine = json.loads((OUT / "standin_parameters.json").read_text())
    out = {"what": "smallest distance, in the unit box of the region of set K, between a stand-in draw of experiment 132 and a candidate of set K; parameters only",
           "K_list": str(K_LIST.relative_to(ROOT)), "K_list_exists": K_LIST.exists()}
    if K_LIST.exists():
        recs = json.loads(K_LIST.read_text())["records"]
        kp = np.array([scaled(r["given"]["beta"], r["given"]["q_m3_over_m2"], r["given"]["eccentricity"]) for r in recs])
        out["K_candidates"] = len(recs)
        for name, rows in (("kept", mine["kept"]), ("every_draw_examined", mine["every_draw_examined"])):
            sp = np.array([scaled(r["beta"], r["q"], r["e"]) for r in rows])
            inside = np.all((sp >= 0.0) & (sp <= 1.0), axis=1)
            d = np.sqrt(((sp[:, None, :] - kp[None, :, :]) ** 2).sum(axis=2))
            out[name] = {"draws": len(rows), "inside_the_region_of_set_K": int(inside.sum()),
                         "inside_by_class": {c: int(sum(i and r["class"] == c for i, r in zip(inside, rows))) for c in ("light", "medium")},
                         "smallest_distance": float(d.min()), "coincide": int((d.min(axis=1) == 0.0).sum()),
                         "closer_than_0.01": int((d.min(axis=1) < 0.01).sum())}
    (OUT / "standin_vs_K_list.json").write_text(json.dumps(out, indent=1) + "\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
