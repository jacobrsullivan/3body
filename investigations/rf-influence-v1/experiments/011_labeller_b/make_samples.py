"""Fixed-seed samples for the comparison of labeller B with labeller A.

roadmap_case2 (2,000 orbits): the 300 orbits with the smallest |margin_A| are all included; the
other 1,700 are drawn from the remaining 35,595 orbits in 17 strata of equal size by the rank of
margin_A (100 per stratum).  roadmap_case1 (500 orbits): simple random sample (labeller A has
no results for this family in results/ at the time of writing).

Run:  .env/bin/python experiments/011_labeller_b/make_samples.py
Output: results/011_labeller_b/sample_case2.json, sample_case1.json
"""
import json

import numpy as np

from common import A_CASE2, OUT, SEED, read_jsonl

if __name__ == "__main__":
    from rfi import catalog
    OUT.mkdir(parents=True, exist_ok=True)
    A = read_jsonl(A_CASE2)
    ids = np.array([r["id"] for r in A])
    mA = np.array([r["margin"] for r in A])
    order = np.argsort(np.abs(mA), kind="stable")
    near = order[:300]
    rest = order[300:]
    rest = rest[np.argsort(mA[rest], kind="stable")]          # by signed margin
    rng = np.random.default_rng(SEED)
    strata = np.array_split(rest, 17)
    picked = []
    for k, st in enumerate(strata):
        ch = rng.choice(len(st), 100, replace=False)
        for i in sorted(ch):
            picked.append({"id": str(ids[st[i]]), "stratum": k, "margin_A": float(mA[st[i]])})
    sample = [{"id": str(ids[i]), "stratum": "near300", "margin_A": float(mA[i])} for i in near] + picked
    assert len({s["id"] for s in sample}) == 2000
    meta = {"seed": SEED, "n": len(sample), "near300_max_abs_margin_A": float(np.abs(mA[near]).max()),
            "strata_edges_margin_A": [[float(mA[st].min()), float(mA[st].max())] for st in strata]}
    (OUT / "sample_case2.json").write_text(json.dumps({"meta": meta, "sample": sample}, indent=1))
    print("case2:", meta["n"], "orbits; near300 |margin_A| <=", meta["near300_max_abs_margin_A"])

    recs = catalog.load("liliao_large", "roadmap_case1")
    rng = np.random.default_rng(SEED + 1)
    ch = sorted(rng.choice(len(recs), 500, replace=False).tolist())
    (OUT / "sample_case1.json").write_text(json.dumps(
        {"meta": {"seed": SEED + 1, "n": 500, "population": len(recs)}, "sample": [{"id": recs[i]["id"]} for i in ch]}, indent=1))
    print("case1: 500 of", len(recs))
