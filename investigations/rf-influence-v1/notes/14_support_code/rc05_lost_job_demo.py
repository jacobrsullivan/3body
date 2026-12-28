"""DEVELOPMENT PHASE. Red-team demonstration (label redteam-code, 26 December 2026). No orbit is
touched: four made-up jobs. It shows what the frozen job runner rfi.jobs.run returns when the
worker process of one job dies on both attempts: the job has no line in the output file and its
id is in "failed_ids". Stage 1 of experiments/110_round3_test/r3_run.py (lines 321, 332, 347)
does not read that return value; stage 2 does (line 528).

Usage (from the campaign folder; 2 s; 2 worker processes):
    .env/bin/python -B notes/14_support_code/rc05_lost_job_demo.py <a scratch folder>
"""
import json
import os
import pathlib
import sys

sys.dont_write_bytecode = True
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2] / "src"))


def work(item):
    if item["id"] == "made-up-2":
        os._exit(1)                      # the worker process dies (as when the system kills it for lack of memory)
    return {"id": item["id"], "status": "ok"}


if __name__ == "__main__":
    from rfi import jobs
    out = pathlib.Path(sys.argv[1]) / "lost_job_rows.jsonl"
    if out.exists():
        out.unlink()
    info = jobs.run(work, [{"id": f"made-up-{i}"} for i in range(4)], out, workers=2)
    rows = [json.loads(line)["id"] for line in out.read_text().splitlines()]
    print("DEVELOPMENT PHASE (made-up jobs, no orbit): returned", {k: v for k, v in info.items() if k != "seconds"}, "| rows written:", sorted(rows))
