"""Step 1: double-precision fingerprints (flow and quadratures only; no variational equations).

Run from the investigation root:   .env/bin/python experiments/012_canonical/01_fingerprints.py
Output: results/012_canonical/fp/<source>__<subset>.jsonl  (one JSON line per record; resumable).

Subsets integrated: every Shanghai subset, the benchmarks, and the Sofia subsets whose orbits
mostly close in double precision (used to test the T*-string rule, see 03_validate_rules.py).
The other Sofia subsets are NOT integrated: most of their orbits cannot be followed for one
period in double precision (data/hristov/PROVENANCE.md); their identities come from the
published T* strings.
Workers: 4.  Stability fields are never touched (records pass through canonical.identity_view).
"""
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from rfi import canonical as cn  # noqa: E402
from rfi import catalog, jobs  # noqa: E402

OUT = ROOT / "results" / "012_canonical" / "fp"
SUBSETS = [
    ("benchmarks", None),
    ("liliao_planar", "equal695"), ("liliao_planar", "freefall316"), ("liliao_planar", "unequal1349"),
    ("hristov", "fig8sat821"), ("hristov", "chor462"), ("hristov", "chor164_triv259"),
    ("hristov", "chor164_nontriv"), ("hristov", "new123"), ("hristov", "stab971"),
    ("liliao_large", "roadmap_case1"), ("liliao_large", "roadmap_case2"),
    ("liliao_large", "spatial10059"), ("liliao_large", "nonhier135445"),
]

if __name__ == "__main__":
    only = sys.argv[1:]
    for source, subset in SUBSETS:
        name = f"{source}__{subset or 'all'}"
        if only and name not in only:
            continue
        t0 = time.time()
        items = [cn.fingerprint_item(cn.identity_view(r)) for r in catalog.load(source, subset)]
        info = jobs.run(cn.fingerprint_job, items, OUT / f"{name}.jsonl", workers=4, chunksize=16,
                        log_every=20000)
        print(f"{name}: {len(items)} records, ran {info['ran']}, skipped {info['skipped']}, "
              f"{time.time() - t0:.0f} s", flush=True)
