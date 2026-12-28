"""Experiment 060, part 3 (second pass): orbits reported "ill_conditioned" by the single run.

The conditioning of the order-3 jet depends on where the orbit is cut. For every orbit of
twist_job.py whose status with the default thresholds is "ill_conditioned", this job repeats
the analysis from four starting points (rfi.normal_form.analyse_multi, shifts 0, 0.19, 0.43,
0.71 of the period) and keeps the best-conditioned run, with the disagreement between the two
best runs as the error measure.

Run from the investigation root after twist_job.py (4 workers; about four times the single-run
cost of the selected orbits):
    .env/bin/python experiments/060_twist_dev/rescue_job.py
Output: results/060_twist_dev/rescue.jsonl (one line per orbit; "twist" as in the main job, with
the default thresholds already applied and a "multi" record). summarise.py merges it.
"""
import json
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
from rfi import jobs, normal_form as nf  # noqa: E402

OUT = ROOT / "results" / "060_twist_dev"
WORKERS = 4


def work(item):
    t0 = time.time()
    res = nf.analyse_multi(item["state0"], item["masses"], item["period"], item["relative_rotation"])
    return nf.jsonable({"id": item["id"], "subset": item["subset"], "twist": res, "seconds": time.time() - t0})


if __name__ == "__main__":
    items = []
    for name in ("roadmap_case2", "fig8sat821", "chor462"):
        path = OUT / f"{name}.jsonl"
        if not path.exists():
            continue
        for line in path.read_text().splitlines():
            r = json.loads(line)
            t = r.get("twist")
            if not t or nf.apply_thresholds(dict(t))["status"] != "ill_conditioned":
                continue
            items.append({"id": r["id"], "subset": name, "state0": t["state0"], "masses": t["masses"],
                          "period": t["period"], "relative_rotation": t["relative_rotation"]})
    items.sort(key=lambda it: it["period"])
    print("orbits to redo:", len(items), flush=True)
    print(jobs.run(work, items, OUT / "rescue.jsonl", workers=WORKERS, chunksize=1, log_every=5), flush=True)
    rows = jobs.read(OUT / "rescue.jsonl")
    for r in sorted(rows, key=lambda r: r["id"]):
        t = r["twist"]
        m = t.get("multi", {})
        print(r["id"], t["status"], "estimates", ["%.0e" % e if e is not None else None for e in m.get("estimates", [])],
              "spread", m.get("spread_rel"), "chosen", m.get("chosen_shift"), "%.0f s" % r["seconds"])
