"""Job runner for the symbolic-regression searches of experiment 031.

Same contract as rfi.jobs.run (bounded number of workers, single-threaded numerics, resumable
JSONL output keyed by "id"), but every job runs in its own fresh Python process and is retried if
that process dies. Reason: with rfi.jobs.run (multiprocessing.Pool) one worker was killed by a
segmentation fault inside Julia's parallel garbage collector (24 Dec 2026, machine load 60) and
the pool then waited for the lost job without end. Here Julia is also started with one thread.

    python runner.py <job.json> <result.json>     (internal: runs one search)
"""
from __future__ import annotations

import json
import os
import pathlib
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

HERE = pathlib.Path(__file__).resolve().parent
ENV = {"OMP_NUM_THREADS": "1", "OPENBLAS_NUM_THREADS": "1", "MKL_NUM_THREADS": "1", "VECLIB_MAXIMUM_THREADS": "1",
       "PYTHON_JULIACALL_THREADS": "1", "JULIA_NUM_THREADS": "1", "PYTHON_JULIACALL_HANDLE_SIGNALS": "yes"}


def _one(job, tmpdir, retries=3):
    tag = job["id"].replace("|", "__").replace("/", "_")
    jpath, rpath = tmpdir / f"{tag}.job.json", tmpdir / f"{tag}.result.json"
    jpath.write_text(json.dumps(job))
    err = ""
    for attempt in range(retries):
        if rpath.exists():
            rpath.unlink()
        p = subprocess.run([sys.executable, str(HERE / "runner.py"), str(jpath), str(rpath)],
                           env={**os.environ, **ENV}, capture_output=True, text=True)
        if rpath.exists():
            res = json.loads(rpath.read_text())
            res["attempts"] = attempt + 1
            jpath.unlink(); rpath.unlink()
            return res
        err = (p.stderr or "")[-2000:]
    raise RuntimeError(f"job {job['id']} failed {retries} times:\n{err}")


def run(jobs, out_path, workers=4):
    out_path = pathlib.Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    tmpdir = out_path.parent / "_jobs"
    tmpdir.mkdir(exist_ok=True)
    done = set()
    if out_path.exists():
        for line in out_path.read_text().splitlines():
            try:
                done.add(json.loads(line)["id"])
            except Exception:  # noqa: BLE001
                pass
    todo = [j for j in jobs if j["id"] not in done]
    t0 = time.time()
    assert workers <= 4, "experiment 031 may use at most 4 workers"
    with ThreadPoolExecutor(workers) as ex, out_path.open("a") as fh:
        futs = [ex.submit(_one, j, tmpdir) for j in todo]
        for n, f in enumerate(as_completed(futs), 1):
            fh.write(json.dumps(f.result()) + "\n")
            fh.flush()
            print(f"  search {n}/{len(todo)} done, {time.time() - t0:.0f} s", flush=True)
    return {"skipped": len(done), "ran": len(todo), "seconds": time.time() - t0}


def read(out_path):
    return [json.loads(l) for l in pathlib.Path(out_path).read_text().splitlines() if l.strip()]


if __name__ == "__main__":
    sys.path.insert(0, str(HERE))
    import p2lib
    job = json.loads(pathlib.Path(sys.argv[1]).read_text())
    res = p2lib.sr_job(job)
    tmp = pathlib.Path(sys.argv[2] + ".tmp")
    tmp.write_text(json.dumps(res))
    tmp.rename(sys.argv[2])
    sys.stdout.flush()
    os._exit(0)          # skip interpreter teardown: Julia's exit hook printed long traces there
