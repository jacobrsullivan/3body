"""Small job runner: bounded worker pool, single-threaded linear algebra, resumable JSONL output."""
from __future__ import annotations

import json
import multiprocessing as mp
import os
import pathlib
import time


def _init():
    for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
        os.environ[k] = "1"


def run(func, items, out_path, key=lambda it: it["id"], workers=8, chunksize=4, log_every=2000):
    """Apply func to each item in a process pool; append one JSON line per result to out_path.
    Items whose key is already present in out_path are skipped (resume). Every result is flushed
    to disk as it arrives. If a worker process dies the pool is rebuilt and the unfinished items
    are retried once; items that fail again are reported in the return value and left for a
    later resume. `chunksize` is kept for compatibility and ignored."""
    import concurrent.futures as cf
    out_path = pathlib.Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    done = set()
    if out_path.exists():
        for line in out_path.read_text().splitlines():
            try:
                done.add(json.loads(line)["id"])
            except Exception:  # noqa: BLE001
                pass
    todo = [it for it in items if key(it) not in done]
    t0 = time.time()
    _init()
    ctx = mp.get_context("spawn")
    n, lost = 0, []
    with out_path.open("a") as fh:
        for attempt in (1, 2):
            if not todo:
                break
            retry = []
            try:
                with cf.ProcessPoolExecutor(workers, mp_context=ctx, initializer=_init) as pool:
                    futs = {pool.submit(func, it): it for it in todo}
                    for fut in cf.as_completed(futs):
                        try:
                            res = fut.result()
                        except Exception:  # noqa: BLE001  (worker died or job raised)
                            retry.append(futs[fut])
                            continue
                        fh.write(json.dumps(res) + "\n")
                        fh.flush()
                        n += 1
                        if n % log_every == 0:
                            print(f"  {n}/{len(todo)} done, {time.time() - t0:.0f} s", flush=True)
            except Exception:  # noqa: BLE001  (pool broken beyond recovery)
                finished = set()
                for line in out_path.read_text().splitlines():
                    try:
                        finished.add(json.loads(line)["id"])
                    except Exception:  # noqa: BLE001
                        pass
                retry = [it for it in todo if key(it) not in finished]
            todo, lost = retry, retry
    return {"skipped": len(done), "ran": n, "seconds": time.time() - t0,
            "failed_ids": [key(it) for it in lost]}


def read(out_path):
    return [json.loads(l) for l in pathlib.Path(out_path).read_text().splitlines() if l.strip()]
