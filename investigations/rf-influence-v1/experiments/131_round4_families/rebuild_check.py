"""Round 4, experiment 131 (families): every list built a second time from nothing and compared
with the stored file, byte for byte. DEVELOPMENT PHASE, before the round-4 freeze. Only orbits
are built (r4f_lists.py); nothing is written except the record of the comparison.

Run from the campaign folder, with PYTHONDONTWRITEBYTECODE=1 exported:
    .env/bin/python -B experiments/131_round4_families/rebuild_check.py --workers 5 [<set> ...]
Writes results/131_round4_families/rebuild_check.json (one entry per list; entries of lists that
are not rebuilt in this call are kept). Exit status 1 when a rebuilt list differs.
"""
from __future__ import annotations

import argparse
import json
import sys
import time

import r4f_lib as F
import r4f_lists as L


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("sets", nargs="*", default=list(L.SETS))
    ap.add_argument("--workers", type=int, default=1)
    a = ap.parse_args()
    print(F.BANNER, flush=True)
    f = F.OUT / "rebuild_check.json"
    res = json.loads(f.read_text()) if f.exists() else {"status": F.BANNER, "lists": {}}
    ok = True
    for key, kind in L.all_lists():
        if key not in a.sets:
            continue
        t0 = time.time()
        text, rows = L.build(key, kind, a.workers, progress=200)
        stored = F.sha256_file(L.list_path(key, kind))
        again = F.sha256_text(text)
        res["lists"]["%s_%s" % (key, kind)] = {
            "stored_sha256": stored, "rebuilt_sha256": again, "byte_equal": stored == again, "n_candidates": len(rows),
            "cpu_build_seconds_total": float(sum(r["cpu_build"] for r in rows)), "wall_seconds": time.time() - t0,
            "workers": a.workers}
        ok = ok and stored == again
        print("%s %s: rebuilt %s the stored file (%s)" % (key, kind, "EQUALS" if stored == again else "DIFFERS FROM", stored), flush=True)
        F.write_json(f, res)
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
