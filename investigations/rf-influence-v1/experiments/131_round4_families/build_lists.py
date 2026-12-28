"""Round 4, experiment 131 (families), step 1: build and store the candidate lists.

DEVELOPMENT PHASE, before the round-4 freeze, BLIND. For every candidate only the ORBIT is
built (r4f_lists.py). No stability quantity, no scope flag, no neighbour, no radius.

Run from the campaign folder, with PYTHONDONTWRITEBYTECODE=1 exported:
    .env/bin/python -B experiments/131_round4_families/build_lists.py <set> <test|pilot> --workers 5
    <set> is one of N1, N2, N3, K, U4. Option --reuse keeps the candidates of the stored file
    whose labels are unchanged and builds only the new ones (after a list was lengthened).
Writes results/131_round4_families/lists/<set>_<kind>_records.json and
logs/build_<set>_<kind>.json (CPU times; not part of the list).
"""
from __future__ import annotations

import argparse
import collections
import time

import r4f_lib as F
import r4f_lists as L


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("set", choices=L.SETS)
    ap.add_argument("kind", choices=("test", "pilot"))
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--reuse", action="store_true")
    ap.add_argument("--out", default=None, help="another folder for the list file (rebuild checks)")
    a = ap.parse_args()
    import pathlib
    folder = pathlib.Path(a.out) if a.out else None
    print(F.BANNER, flush=True)
    t0 = time.time()
    reuse = L.rows_from_file(a.set, a.kind) if a.reuse else None
    text, rows = L.build(a.set, a.kind, a.workers, progress=50, reuse=reuse)
    path = L.list_path(a.set, a.kind, folder)
    F.write_text(path, text)
    states = collections.Counter(r["state"] for r in rows)
    cpu = [r["cpu_build"] for r in rows if r.get("cpu_build") is not None]
    log = {"set": a.set, "list": a.kind, "n_candidates": len(rows), "states": dict(states),
           "built_now": len(cpu), "reused": len(rows) - len(cpu), "workers": a.workers,
           "cpu_build_seconds_total": float(sum(cpu)), "cpu_build_seconds_max": float(max(cpu)) if cpu else None,
           "wall_seconds": time.time() - t0, "sha256": F.sha256_text(text)}
    if folder is None:
        F.write_json(F.LOGS / ("build_%s_%s.json" % (a.set, a.kind)), log)
    print("%s %s: %d candidates %s; cpu %.0f s, wall %.0f s; sha256 %s" % (
        a.set, a.kind, len(rows), dict(states), log["cpu_build_seconds_total"], log["wall_seconds"], log["sha256"]))


if __name__ == "__main__":
    main()
