"""Is double precision the limit near the boundary of roadmap_case2?  (It is not.)

    .env/bin/python experiments/011_labeller_b/mp_confirm_case2.py [N=40]

The N sampled orbits with the smallest |margin_B| are re-run with the fixed-point Taylor
integrator (p = 160 bits, tol = 1e-24) and compared with labeller B's double-precision result.
Output: results/011_labeller_b/mp_confirm_case2.jsonl
"""
import sys

from common import OUT, WORKERS, read_jsonl, slim


def work(item):
    from rfi_b import labeller
    o = labeller.run_mp(item["rec"], 160, 1e-24)
    return {"id": item["id"], "margin_mp": o["margin"], "margin_dp": item["margin_dp"], "abs_diff": abs(o["margin"] - item["margin_dp"]),
            "rho_mp": o["rho"], "closure_mp": o["closure_cart"], "closure_dp": item["closure_dp"], "sympl4_mp": o["sympl4"],
            "recip_c3_mp": o["recip_c3"], "leak_mp": o["leak"], "trace_sub_margin_mp": o["trace_sub_margin"],
            "steps": o["steps"], "seconds": o["seconds"]}


if __name__ == "__main__":
    import numpy as np
    from rfi import catalog, jobs
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 40
    lab = sorted(read_jsonl(OUT / "case2.jsonl"), key=lambda r: abs(r["margin"]))[:n]
    recs = {r["id"]: r for r in catalog.load("liliao_large", "roadmap_case2")}
    items = [{"id": r["id"], "rec": slim(recs[r["id"]]), "margin_dp": r["margin"], "closure_dp": r["closure_cart"]} for r in lab]
    print(jobs.run(work, items, OUT / "mp_confirm_case2.jsonl", workers=WORKERS, chunksize=1))
    res = read_jsonl(OUT / "mp_confirm_case2.jsonl")
    d = np.array([r["abs_diff"] for r in res])
    print("n", len(res), "|margin_dp - margin_mp| median %.2e max %.2e" % (np.median(d), d.max()))
    print("closure mp: median %.2e max %.2e" % (np.median([r["closure_mp"] for r in res]), max(r["closure_mp"] for r in res)))
    print("sympl4 mp: median %.2e; |margin_mp(reduced) - margin_mp(trace subtraction)| median %.2e max %.2e" % (
        np.median([r["sympl4_mp"] for r in res]), np.median([abs(r["margin_mp"] - r["trace_sub_margin_mp"]) for r in res]),
        max(abs(r["margin_mp"] - r["trace_sub_margin_mp"]) for r in res)))
    print("sign changes:", sum(1 for r in res if r["margin_mp"] * r["margin_dp"] <= 0))
