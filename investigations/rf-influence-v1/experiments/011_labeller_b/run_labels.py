"""Run labeller B on one of the comparison sets (resumable; at most 4 worker processes).

    .env/bin/python experiments/011_labeller_b/run_labels.py bench
    .env/bin/python experiments/011_labeller_b/run_labels.py case2
    .env/bin/python experiments/011_labeller_b/run_labels.py case1
    .env/bin/python experiments/011_labeller_b/run_labels.py fig8sat821 0        # rung 0 (double precision), all 821
    .env/bin/python experiments/011_labeller_b/run_labels.py chor462 0           # rung 0, all 462
    .env/bin/python experiments/011_labeller_b/run_labels.py fig8sat821 mp TMAX  # ladder for records left undecided
    .env/bin/python experiments/011_labeller_b/run_labels.py chor462 mp TMAX     #   at rung 0 with period <= TMAX
    .env/bin/python experiments/011_labeller_b/run_labels.py chor462 ids ID,ID   # forced multiprecision for named records

Output: results/011_labeller_b/<set>.jsonl (one JSON object per orbit).
Catalogue stability fields are not passed to the labeller (common.slim drops 'given').
"""
import json
import sys

from common import OUT, WORKERS, read_jsonl, slim

MAX_RUNG = {"bench": 3, "case2": 1, "case1": 1}
MP_BUDGET = {"bench": 600.0, "case2": 300.0, "case1": 300.0}


def work(item):
    from rfi_b import labeller
    rec, max_rung, budget, keep = item["rec"], item["max_rung"], item["budget"], item["keep_runs"]
    out = labeller.label_record(rec, max_rung=max_rung, mp_time_budget=budget, keep_runs=keep,
                                force_rung=item.get("force_rung", 0))
    if not keep and "runs" in out:
        del out["runs"]
    return out


if __name__ == "__main__":
    from rfi import catalog, jobs
    which = sys.argv[1]
    if which == "bench":
        recs = catalog.load("benchmarks")
        items = [{"id": r["id"], "rec": slim(r), "max_rung": MAX_RUNG[which], "budget": MP_BUDGET[which], "keep_runs": True} for r in recs]
        out = OUT / "bench.jsonl"
    elif which in ("case1", "case2"):
        sample = json.loads((OUT / f"sample_{which}.json").read_text())["sample"]
        want = {s["id"] for s in sample}
        recs = [r for r in catalog.load("liliao_large", f"roadmap_{which}") if r["id"] in want]
        assert len(recs) == len(want)
        items = [{"id": r["id"], "rec": slim(r), "max_rung": MAX_RUNG[which], "budget": MP_BUDGET[which], "keep_runs": True} for r in recs]
        out = OUT / f"{which}.jsonl"
    elif which in ("fig8sat821", "chor462"):
        recs = catalog.load("hristov", which)
        mode = sys.argv[2]
        if mode == "ids":
            want = set(sys.argv[3].split(","))
            budget = float(sys.argv[4]) if len(sys.argv) > 4 else 2400.0
            todo = [r for r in recs if r["id"] in want]
            items = [{"id": r["id"], "rec": slim(r), "max_rung": 2, "budget": budget, "keep_runs": True, "force_rung": 1} for r in todo]
            out = OUT / f"{which}_diag.jsonl"
        elif mode == "0":
            items = [{"id": r["id"], "rec": slim(r), "max_rung": 0, "budget": None, "keep_runs": True} for r in recs]
            out = OUT / f"{which}_rung0.jsonl"
        else:
            tmax = float(sys.argv[3])
            budget = float(sys.argv[4]) if len(sys.argv) > 4 else 1500.0
            r0 = {r["id"]: r for r in read_jsonl(OUT / f"{which}_rung0.jsonl")}
            todo = [r for r in recs if r0[r["id"]]["verdict"] == "undecided" and float(r["period"]) <= tmax]
            todo.sort(key=lambda r: float(r["period"]))
            items = [{"id": r["id"], "rec": slim(r), "max_rung": 3, "budget": budget, "keep_runs": True} for r in todo]
            out = OUT / f"{which}_mp.jsonl"
            print(f"{which}: {sum(v['verdict'] == 'undecided' for v in r0.values())} undecided at rung 0; "
                  f"{len(items)} with period <= {tmax}")
    else:
        raise SystemExit(__doc__)
    info = jobs.run(work, items, out, workers=WORKERS, chunksize=1, log_every=100)
    print(which, info)
    import collections
    res = read_jsonl(out)
    print(collections.Counter(r["verdict"] for r in res), collections.Counter(r["rung"] for r in res))
