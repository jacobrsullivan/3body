"""Experiment 071: helpers shared by the verification scripts.

Nothing here imports the pilot's own code (experiments/070_regular_pilot/*.py): the point of the
verification is that the labels, shares, tables and intervals are recomputed by code written
independently, from the pilot's JSONL outputs and from the catalogue.
"""
from __future__ import annotations

import json
import math
import os
import pathlib
import sys
import zlib

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[_k] = "1"

import numpy as np  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

PILOT = ROOT / "results" / "070_regular_pilot"
PILOT_EXP = ROOT / "experiments" / "070_regular_pilot"
OUT = ROOT / "results" / "071_regular_pilot_verify"
OUT.mkdir(parents=True, exist_ok=True)
FAMILIES = {"roadmap_case2": PILOT / "liliao_large__roadmap_case2",
            "roadmap_case1": PILOT / "liliao_large__roadmap_case1"}
WORKERS = 6                     # the limit given to this task
VERIFY_SEED = 71071071          # every random choice of this experiment derives from it
NEW_BASE_SEED = 71000001        # neighbour draws of the re-measurement (the pilot used 20261224)


def read_jsonl(path):
    out = []
    with open(path) as fh:
        for line in fh:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out


def write_json(path, obj):
    def default(o):
        if isinstance(o, (np.floating, np.integer)):
            return o.item()
        if isinstance(o, np.ndarray):
            return o.tolist()
        if isinstance(o, np.bool_):
            return bool(o)
        return str(o)
    pathlib.Path(path).write_text(json.dumps(obj, indent=1, default=default) + "\n")


def rng_for(*parts):
    """Generator that depends only on (VERIFY_SEED, parts)."""
    return np.random.default_rng(np.random.SeedSequence(
        [VERIFY_SEED] + [zlib.crc32(str(p).encode()) for p in parts]))


# ---------------------------------------------------------------------------------------------
# independent re-implementation of the neighbour label (written from the README of experiment
# 050, section 3, and the pilot README, section 4; it does not call rfi.neighbourhood.classify)
# ---------------------------------------------------------------------------------------------
def my_label(r, horizon, drift=1e-7, megno=3.0, energy=1e-9, amplification=10.0):
    """Label of one stored neighbour run at a horizon.
    drift=None switches the drift test off; amplification=None switches 'departed' off."""
    if r.get("status") == "error":
        return "fail"
    h = (r.get("horizons") or {}).get(str(int(horizon)))
    if h is None:
        return "fail"
    if not h["alive"]:
        return r["status"] if r["status"] in ("escape", "close", "steplimit") else "fail"
    e = h["energy_err"] if "energy_err" in h else r.get("energy_err", 0.0)
    if e > energy:
        return "unreliable"
    if (drift is not None and h["drift"] > drift) or h["megno"] > megno or not math.isfinite(h["megno"]):
        return "chaotic"
    if amplification is not None:
        amp = h["excursion"] / max(r.get("excursion_first_period", 0.0), 1e-300)
        if amp > amplification:
            return "departed"
    return "regular"


def wilson(k, n, z=1.959963984540054):
    if n == 0:
        return float("nan"), float("nan")
    p = k / n
    den = 1.0 + z * z / n
    mid = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4.0 * n * n)) / den
    return max(0.0, mid - half), min(1.0, mid + half)


def slim(res):
    """Drop the tables of spectral lines of a neighbour result (keeps every scalar)."""
    for h in (res.get("horizons") or {}).values():
        for k in ("fa", "fb", "aa", "ab", "ok"):
            h.pop(k, None)
    return res


def neighbour_job(job):
    """Worker for rfi.jobs.run: one neighbour through rfi.neighbourhood.run_job."""
    from rfi import neighbourhood as nb
    return slim(nb.run_job(job))


def load_family(name):
    """Pilot outputs of one family: (orbits by id from prep.jsonl, sample.json, neighbours by orbit)."""
    d = FAMILIES[name]
    prep = {r["id"]: r for r in read_jsonl(d / "prep.jsonl")}
    sample = json.loads((d / "sample.json").read_text())
    neigh = {}
    for r in read_jsonl(d / "neighbours.jsonl"):
        neigh.setdefault(r["orbit"], []).append(r)
    return prep, sample, neigh


def short(oid):
    """'liliao_large:roadmap_case2:7.6000_10.4000' -> 'case2 (7.6, 10.4)'."""
    fam, mm = oid.split(":")[1], oid.split(":")[2]
    a, b = mm.split("_")
    return f"{fam.replace('roadmap_', '')} ({float(a):g}, {float(b):g})"
