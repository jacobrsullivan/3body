"""Step 0: join masses (rfi.catalog) with Labeller A rung-0 output into one NPZ table.

Run from the investigation root:  .env/bin/python experiments/030_boundary_surrogate/s00_build_table.py
Output: results/030_boundary_surrogate/dev_table.npz
Development tier only (liliao_large / roadmap_case2).
"""
import json
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from rfi import catalog  # noqa: E402

OUT = ROOT / "results" / "030_boundary_surrogate"


def main():
    assert catalog.tier("liliao_large", "roadmap_case2") == "dev"
    recs = catalog.load("liliao_large", "roadmap_case2")
    by_id = {r["id"]: r for r in recs}
    rows = []
    with open(ROOT / "results" / "labels_rung0" / "liliao_large__roadmap_case2.jsonl") as fh:
        for line in fh:
            d = json.loads(line)
            r = by_id[d["id"]]
            run = d["runs"][-1]
            run0 = d["runs"][0]
            rho = run["rho"]
            given = r.get("given") or {}
            rows.append((
                d["id"], r["masses"][0], r["masses"][1], r["masses"][2],
                run["coeffs"][0], run["coeffs"][1],
                run0["coeffs"][0], run0["coeffs"][1],
                rho[0][0], rho[0][1], rho[1][0], rho[1][1],
                d["margin"], d.get("margin_err", np.nan), d["verdict"],
                run["closure"], float(r["period"]),
                r["q0"][0][0] - r["q0"][2][0],  # x1 relative to body 3 (catalogue convention)
                r["v0"][0][1], r["v0"][1][1],
            ))
    assert len(rows) == len(recs) == 35895, (len(rows), len(recs))
    ids = np.array([x[0] for x in rows])
    order = np.argsort(ids)
    cols = ["m1", "m2", "m3", "a", "b", "a_lo", "b_lo", "rho1_re", "rho1_im", "rho2_re", "rho2_im",
            "margin", "margin_err"]
    arr = {c: np.array([x[i + 1] for x in rows], dtype=float)[order] for i, c in enumerate(cols)}
    arr["id"] = ids[order]
    arr["verdict"] = np.array([x[14] for x in rows])[order]
    for i, c in zip((15, 16, 17, 18, 19), ("closure", "period", "x1", "v1", "v2")):
        arr[c] = np.array([x[i] for x in rows], dtype=float)[order]
    OUT.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(OUT / "dev_table.npz", **arr)
    import collections
    print("rows", len(ids), collections.Counter(arr["verdict"].tolist()))
    print("m1", arr["m1"].min(), arr["m1"].max(), "m2", arr["m2"].min(), arr["m2"].max(),
          "m3 unique", np.unique(arr["m3"]))
    print("max |a - a_lo|", np.abs(arr["a"] - arr["a_lo"]).max(),
          "max |b - b_lo|", np.abs(arr["b"] - arr["b_lo"]).max())


if __name__ == "__main__":
    main()
