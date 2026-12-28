"""Experiment 020, part 2: information-truncation study on development-tier orbits.

    .env/bin/python experiments/020_hill_dev/run_study.py [--workers=N] [subset ...]

Subsets: benchmarks case2 case1 fig8sat821 chor462 equal695 (default: all). Output:
results/020_hill_dev/study__<subset>.jsonl, one line per orbit; resumable. At most 4 workers.
"""
import sys
import pathlib

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common  # noqa: E402
from rfi import jobs  # noqa: E402

if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--workers=")]
    workers = min(4, int(next((a.split("=")[1] for a in sys.argv[1:] if a.startswith("--workers=")), 4)))
    subsets = args or list(common.SUBSETS)
    for sub in subsets:
        its = common.items(sub)
        print(sub, len(its), "orbits", flush=True)
        info = jobs.run(common.work, its, common.OUT / f"study__{sub}.jsonl", workers=workers, chunksize=2,
                        log_every=100)
        print(sub, info, flush=True)
