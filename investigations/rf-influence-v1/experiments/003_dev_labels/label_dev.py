"""Label development-tier subsets in double precision (rung 0 only) to see the lie of the land."""
import sys, pathlib, json, numpy as np
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from rfi import labels, jobs

def work(rec):
    return labels.label_record(rec, max_rung=0)

if __name__ == "__main__":
    src, sub = sys.argv[1], sys.argv[2]
    n = int(sys.argv[3]) if len(sys.argv) > 3 else None
    # Development tier only, and through the sealing loader (notes/11_completeness_review.md,
    # finding 2b). Until 25 December 2026 this script read the source's own loader, whose records
    # carry no tier, so rfi.labels would have labelled a lock-box family without a registry row.
    from rfi import catalog
    if catalog.tier(src, sub) != "dev":
        sys.exit(f"REFUSED: {src}/{sub} has tier '{catalog.tier(src, sub)}'; this script labels "
                 "development-tier subsets only (PROTOCOL.md section 4).")
    recs = catalog.load(src, sub)
    if n:
        rng = np.random.default_rng(1); recs = [recs[i] for i in sorted(rng.choice(len(recs), n, replace=False))]
    slim = [{k: r[k] for k in ("id", "dim", "masses", "q0", "v0", "period", "relative_rotation")} for r in recs]
    out = ROOT / "results" / "labels_rung0" / f"{src}__{sub}.jsonl"
    print(jobs.run(work, slim, out, workers=6))
    res = jobs.read(out)
    import collections
    print(collections.Counter(r["verdict"] for r in res))
