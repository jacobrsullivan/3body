"""Experiment 020: re-label every studied orbit with one stated version of rfi.labels.

rfi.labels (owned by another task) was being revised while run_study.py ran, so the labels stored
in study__*.jsonl come from whatever version was on disk when each subset started. This script
labels all studied orbits again at rung 0 (double precision) with the version on disk now and
records its SHA-256, so that the comparison in analyse.py (table T0b) ties the scores to one
labeller.

    .env/bin/python experiments/020_hill_dev/run_relabel.py [--workers=N]

Output: results/020_hill_dev/relabel.jsonl
"""
import hashlib
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common  # noqa: E402
from rfi import jobs, labels  # noqa: E402

SHA = hashlib.sha256(pathlib.Path(labels.__file__).read_bytes()).hexdigest()


def work(rec):
    lab = labels.label_record(rec, max_rung=0)
    out = {"id": rec["id"], "subset": rec["subset"], "labels_sha256": SHA,
           "verdict": lab.get("verdict"), "margin": lab.get("margin"), "margin_err": lab.get("margin_err"),
           "decided_by": lab.get("decided_by"), "closure": lab.get("closure"), "error": lab.get("error")}
    runs = [r for r in lab.get("runs", []) if r.get("coeffs")]
    if runs:
        out["coeffs"] = runs[-1]["coeffs"]
    import json
    return json.loads(json.dumps(out, default=float).replace("NaN", "null").replace("-Infinity", '"-inf"')
                      .replace("Infinity", '"inf"'))


if __name__ == "__main__":
    workers = min(4, int(next((a.split("=")[1] for a in sys.argv[1:] if a.startswith("--workers=")), 4)))
    its = [it for sub in common.SUBSETS for it in common.items(sub)]
    print(len(its), "orbits; rfi.labels sha256", SHA, flush=True)
    print(jobs.run(work, its, common.OUT / "relabel.jsonl", workers=workers, chunksize=4, log_every=500))
