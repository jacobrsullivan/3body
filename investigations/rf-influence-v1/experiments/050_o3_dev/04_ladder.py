"""Main control runs: for each control orbit, 64 neighbours at each rho of the ladder
1e-4, 3e-4, 1e-3, 3e-3, 1e-2, 3e-2, 1e-1, integrated for N = 2000 periods; indicators at the
horizons 500, 1000 and 2000 periods (prefixes of the same run).

Run:  .env/bin/python experiments/050_o3_dev/04_ladder.py [control ...]     (5 workers; resumable)
Out:  results/050_o3_dev/runs.jsonl (one line per neighbour), log printed
"""
import sys
import time

from common import RUNS, WORKERS, ladder_jobs, load_controls
from rfi import jobs
from rfi import neighbourhood as nb

if __name__ == "__main__":
    controls = load_controls()
    if RUNS.exists():                      # runs that ended in a Python error are retried
        lines = RUNS.read_text().splitlines()
        keep = [ln for ln in lines if '"status": "error"' not in ln]
        if len(keep) != len(lines):
            print(f"retrying {len(lines) - len(keep)} errored runs", flush=True)
            RUNS.write_text("\n".join(keep) + "\n")
    keys = sys.argv[1:] or list(controls)
    for key in keys:
        t0 = time.time()
        info = jobs.run(nb.run_job, ladder_jobs(controls, key), RUNS, workers=WORKERS, chunksize=2, log_every=100)
        print(key, {k: (round(v, 1) if isinstance(v, float) else v) for k, v in info.items()},
              f"wall {time.time() - t0:.0f} s", flush=True)
