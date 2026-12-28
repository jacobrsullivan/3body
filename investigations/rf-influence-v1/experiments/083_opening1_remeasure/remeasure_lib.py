"""Helpers of experiment 083 (re-measurement of a subsample of opening 1).

Reads the frozen pipeline's stage files and code; writes nothing outside
experiments/083_opening1_remeasure and results/083_opening1_remeasure. Nothing here loads a
catalogue: orbits come from the reference states stored in prep.jsonl.
"""
from __future__ import annotations

import json
import os
import pathlib
import sys

os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
sys.dont_write_bytecode = True            # never write __pycache__ into the frozen folders
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[_k] = "1"

import numpy as np  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
for _p in (ROOT / "src", ROOT / "experiments" / "080_lockbox"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import lockbox_lib as pl  # noqa: E402  (frozen, read only)
from rfi import neighbourhood as nb  # noqa: E402  (frozen, read only)

RUN = ROOT / "results" / "080_lockbox" / "liliao_large__nonhier135445"      # read only
OUT = ROOT / "results" / "083_opening1_remeasure"
CFG_PATH = ROOT / "experiments" / "080_lockbox" / "config_lockbox.json"

SELECT_SEED = 83083083
NEW_BASE_SEED = 83000001
PART1_STRATA = (("st1", 3), ("st2", 4), ("st3", 4), ("st4", 4), ("un1", 3), ("un2", 3), ("un3", 3))
PART2_STRATA = (("st2", 3), ("st3", 3), ("st4", 3), ("un1", 2), ("un2", 2))
PART1_RHO = (1e-5, 1e-4, 1e-3, 1e-2)       # ladder indices 0, 2, 4, 6 of the frozen ladder
PART1_N = 48
PART2_N_PERIODS = 8000
PART2_HORIZONS = (1000, 2000, 4000, 8000)  # 1000 and 2000 are the pipeline's; 4000 and 8000 new


def cfg():
    return json.loads(CFG_PATH.read_text())


def sample():
    return json.loads((RUN / "sample.json").read_text())["sample"]


def prep_ok():
    return {r["id"]: r for r in pl.read_jsonl(RUN / "prep.jsonl") if r.get("status") == "ok"}


def select(sample_rows):
    """The selection of the task. One numpy generator seeded with SELECT_SEED; strata in the
    order of PART1_STRATA; in each, `rng.choice(sorted ids, size=n, replace=False)`; the order
    of the draw is kept. Part 2 takes the first orbits of that draw."""
    rng = np.random.default_rng(SELECT_SEED)
    by = {}
    for s in sample_rows:
        by.setdefault(s["stratum"], []).append(s["id"])
    part1 = {}
    for name, n in PART1_STRATA:
        ids = sorted(by[name])
        part1[name] = [str(x) for x in rng.choice(ids, size=n, replace=False)]
    part2 = {name: part1[name][:n] for name, n in PART2_STRATA}
    return part1, part2


def stored_neighbours(orbit_ids=None, path=None):
    """Rows of the pipeline's neighbours.jsonl (optionally for some orbits only)."""
    path = path or RUN / "neighbours.jsonl"
    want = None if orbit_ids is None else set(orbit_ids)
    out = []
    with open(path) as fh:
        for line in fh:
            if want is not None:
                # cheap pre-filter on the id text before parsing
                i = line.rfind('"orbit": "')
                j = line.find('"', i + 10)
                if line[i + 10:j] not in want:
                    continue
            out.append(json.loads(line))
    return out


def clopper_pearson(k, n, alpha=0.05):
    """Exact two-sided binomial interval."""
    from scipy.stats import beta
    lo = 0.0 if k == 0 else float(beta.ppf(alpha / 2, k, n - k + 1))
    hi = 1.0 if k == n else float(beta.ppf(1 - alpha / 2, k + 1, n - k))
    return lo, hi


def labels_of(rows, horizon, cfg_, variant):
    thr = pl.label_thresholds(cfg_, variant)
    return [nb.classify(r, horizon, thr) for r in rows]


def write_json(path, obj):
    pl.write_json(path, obj)
