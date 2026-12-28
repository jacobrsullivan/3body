"""Experiment 060, part 3 (labels): one consistent set of verdicts from the current rfi.labels.

Why this exists: the shared labeller src/rfi/labels.py was replaced by its owner while
twist_job.py was running (rung 0 went from two double-precision runs to three, two of them from
states moved by one unit in the last place). The verdicts stored in the job output therefore come
from two versions. This script recomputes the rung-0 verdict (double precision, max_rung = 0)
of every selected orbit with the labeller as it is now, records the SHA-256 of labels.py, and
runs the twist for orbits that are "stable" now but were not attempted before.

Run from the investigation root after twist_job.py (4 workers, a few minutes):
    .env/bin/python experiments/060_twist_dev/relabel.py
Output: results/060_twist_dev/labels_final.jsonl, twist_extra.jsonl. summarise.py uses both.
A fresh run of twist_job.py labels with whatever rfi.labels is current, so after such a run this
script only confirms the verdicts.
"""
import hashlib
import json
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from rfi import jobs, labels  # noqa: E402
import twist_job  # noqa: E402

OUT = ROOT / "results" / "060_twist_dev"
SHA = hashlib.sha256((ROOT / "src" / "rfi" / "labels.py").read_bytes()).hexdigest()


def work_label(item):
    t0 = time.time()
    lab = labels.label_record(item, max_rung=0)
    return {"id": item["id"], "subset": item["subset"], "verdict": lab.get("verdict"), "margin": lab.get("margin"),
            "margin_err": lab.get("margin_err"), "decided_by": lab.get("decided_by"),
            "closure": [r.get("closure") for r in lab.get("runs", [])], "n_runs": len(lab.get("runs", [])),
            "error": lab.get("error"), "labels_sha256": SHA, "seconds": time.time() - t0}


if __name__ == "__main__":
    items = [it for name in twist_job.SUBSETS for it in twist_job.select(name)]
    print("orbits:", len(items), "labels.py sha256:", SHA, flush=True)
    print(jobs.run(work_label, items, OUT / "labels_final.jsonl", workers=twist_job.WORKERS, chunksize=4, log_every=100), flush=True)
    final = {r["id"]: r for r in jobs.read(OUT / "labels_final.jsonl")}
    have = set()
    for name in twist_job.SUBSETS:
        path = OUT / f"{name}.jsonl"
        if path.exists():
            have |= {r["id"] for r in jobs.read(path) if r.get("twist")}
    todo = [it for it in items if final[it["id"]]["verdict"] == "stable" and it["id"] not in have]
    print("stable now, twist missing:", len(todo), [it["id"] for it in todo], flush=True)
    if todo:
        print(jobs.run(twist_job.work, todo, OUT / "twist_extra.jsonl", workers=twist_job.WORKERS, chunksize=1, log_every=5), flush=True)
    import collections
    old = {}
    for name in twist_job.SUBSETS:
        path = OUT / f"{name}.jsonl"
        if path.exists():
            old.update({r["id"]: r["label"]["verdict"] for r in jobs.read(path)})
    print("verdict in job output -> verdict now:")
    for (sub, a, b), n in sorted(collections.Counter((final[i]["subset"], old.get(i), final[i]["verdict"]) for i in final).items()):
        print(f"  {sub}: {a} -> {b}: {n}")
