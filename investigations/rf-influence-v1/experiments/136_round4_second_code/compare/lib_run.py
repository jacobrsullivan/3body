"""Round 4, comparison of the second code with the library (agent label compare-1, 27 December 2026).

Runs the library experiments/132_round4_rule/r4_rule.py (entry point `predict`, registered cloud
seed 1 and second cloud seed 2, every default of the library) on the input rows that the second
code was given: results/136_round4_second_code/inputs/dev_prep.jsonl and standin_prep.jsonl.
Writes one CSV row per input line with every key of r4_rule.KEYS.

Development orbits of rounds 1 to 3 and the Lagrange stand-ins only. No neighbour is integrated.
The library is imported read-only and without bytecode; no file of the library folder is written.

    python -B lib_run.py --input <prep.jsonl> --output <out.csv> --workers 3 [--first i --count c]
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import multiprocessing as mp
import os
import pathlib
import sys
import time

os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
sys.dont_write_bytecode = True
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LIB = ROOT / "experiments" / "132_round4_rule"
if str(LIB) not in sys.path:
    sys.path.insert(0, str(LIB))


def fmt(v):
    if v is None:
        return ""
    if isinstance(v, float):
        if math.isnan(v):
            return "nan"
        return repr(v)
    return str(v)


def work(line):
    import r4_rule as R
    rec = json.loads(line)
    rid = rec["id"]
    assert not str(rid).startswith("r4") or str(rid).startswith("r4standin-"), rid   # blind rule
    try:
        o = R.predict(rec["orb"], rec["twist"], rec["K"], rec["m"])
        o["run_status"] = "ok"
    except Exception as exc:  # the pipeline counts such an orbit as "prediction failed"
        o = dict.fromkeys(R.KEYS)
        o["run_status"] = "error: %s: %s" % (type(exc).__name__, exc)
    o["id"] = rid
    return o


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--output", required=True)
    ap.add_argument("--workers", type=int, default=3)
    ap.add_argument("--first", type=int, default=0)
    ap.add_argument("--count", type=int, default=None)
    a = ap.parse_args()
    if a.workers > 3:
        raise SystemExit("at most 3 workers beside the parent")
    import r4_rule as R
    lines = [l for l in pathlib.Path(a.input).read_text().splitlines() if l.strip()]
    lines = lines[a.first:(None if a.count is None else a.first + a.count)]
    header = ["id"] + list(R.KEYS) + ["run_status"]
    t0 = time.time()
    part = pathlib.Path(a.output + ".part")
    with mp.get_context("spawn").Pool(a.workers) as pool, part.open("w", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(header)
        for i, o in enumerate(pool.imap(work, lines, chunksize=1)):
            w.writerow([fmt(o.get(k)) for k in header])
            fh.flush()
            if (i + 1) % 50 == 0:
                print("%d of %d, %.0f s" % (i + 1, len(lines), time.time() - t0), flush=True)
    part.replace(a.output)
    sha = hashlib.sha256(pathlib.Path(R.__file__).read_bytes()).hexdigest()
    print("done: %d rows, %.0f s wall, library %s, r4_rule.py sha256 %s" % (len(lines), time.time() - t0, R.VERSION, sha), flush=True)


if __name__ == "__main__":
    main()
