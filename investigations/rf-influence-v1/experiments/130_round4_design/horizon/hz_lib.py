"""Experiment 130 (round-4 design), scout "horizon": shared code.

STATUS: DEVELOPMENT PHASE of round 4 (27 December 2026). Exploratory. Nothing here is frozen,
nothing here is a test result, and nothing here changes a verdict of round 3.

What this file does
    - reads the run folders of the round-3 test (results/110_round3_test/test_run/<set>/),
      READ-ONLY: orbit_table.csv, neighbours.jsonl, neighbours_long.jsonl, prep.jsonl;
    - applies label v2 (experiments/100_label_repair/label_v2.py, imported as a library) at any
      horizon that a neighbour record stores, and reads the measured radius rho_50 with the frozen
      rule (r3_tables.rho50_coded -> rfi.neighbourhood.regular_radius);
    - names an orbit by its set and its row number in orbit_table.csv ("D#017" = data row 17 of
      the table of set D, counted from 1). No id of a round-3 test orbit is written by any script
      of this folder: ids are used in memory only (the frozen sampler seeds its draws with them).

Terms (PROTOCOL_ROUND3.md sections 2 and 5)
    horizon        the number of periods N of the orbit after which a neighbour is read
    label v2       a neighbour is "regular" at N periods when it reaches N periods without close
                   approach, escape or step limit, its relative energy error is at most 1e-9, its
                   MEGNO (a chaos indicator) is finite and at most 3, and its stored excursion
                   over the N periods is at most 3 times the excursion of its linearised motion
                   over the same N periods (for a linearly stable orbit)
    share          regular neighbours of a rung divided by the 32 sampled neighbours of the rung
    rho_50         the lowest distance at which the share falls through 1/2, read between two
                   rungs; code 0 inside the ladder, -1 below it, +1 above it
"""
from __future__ import annotations

import collections
import csv
import json
import math
import os
import pathlib
import sys

os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
sys.dont_write_bytecode = True
if os.environ.get("RFI_UNSEAL_LOCKBOX"):
    raise SystemExit("REFUSED: RFI_UNSEAL_LOCKBOX is set. Nothing was read.")

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DIR110 = ROOT / "experiments" / "110_round3_test"
if str(DIR110) not in sys.path:
    sys.path.insert(0, str(DIR110))

import r3_lib as RL  # noqa: E402,F401  (frozen; sets the paths to src/rfi, 080 and 100; one thread per process)
import r3_tables as T  # noqa: E402  (frozen; share_curve, rho50_coded, rungs_around_fall)
import label_v2 as V2  # noqa: E402  (frozen label)
import numpy as np  # noqa: E402

TEST_RUN = ROOT / "results" / "110_round3_test" / "test_run"
OUT = ROOT / "results" / "130_round4_design" / "horizon"
SETS = ("A", "D", "C2", "L", "H", "U")
BANNER = ("DEVELOPMENT PHASE of round 4 (experiment 130, scout 'horizon'): exploratory; nothing here is a test result, "
          "nothing is frozen, no verdict of round 3 is changed.")


def read_jsonl(path):
    with open(path) as f:
        for line in f:
            line = line.strip()
            if line:
                yield json.loads(line)


def write_json(path, obj):
    pathlib.Path(path).write_text(json.dumps(obj, indent=1, default=_default) + "\n")


def _default(o):
    if isinstance(o, (np.floating,)):
        return float(o)
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    raise TypeError(type(o))


def table_rows(set_name):
    """Rows of orbit_table.csv of one set, each with `row` (1-based data row) and `label`."""
    with open(TEST_RUN / set_name / "orbit_table.csv") as f:
        rows = list(csv.DictReader(f))
    for i, r in enumerate(rows, 1):
        r["row"] = i
        r["label"] = f"{set_name}#{i:03d}"
    return rows


def ladder_of(set_name):
    cfg = json.loads((TEST_RUN / set_name / "config_used.json").read_text())
    return [float(x) for x in cfg["config"]["sets"][set_name]["rho_ladder"]]


def neighbours_by_orbit(set_name, which="main"):
    """{orbit id: [records]} of neighbours.jsonl (tag iso) or neighbours_long.jsonl (tag long)."""
    path = TEST_RUN / set_name / {"main": "neighbours.jsonl", "long": "neighbours_long.jsonl"}[which]
    by = collections.defaultdict(list)
    if not path.exists():
        return by
    tag = {"main": "iso", "long": "long"}[which]
    for r in read_jsonl(path):
        if r.get("status") == "error" or r["id"].split("|")[1] != tag:
            continue
        by[r["orbit"]].append(r)
    return by


def label_of(rec, horizon, mu):
    return V2.label(rec, int(horizon), {"mu": float(mu)})


def shares_at(recs, horizon, mu, rung_indices):
    """Share of regular neighbours (label v2) per rung index in `rung_indices`; None where the
    rung has no record."""
    cnt, tot = collections.Counter(), collections.Counter()
    for r in recs:
        j = int(r["rho_index"])
        tot[j] += 1
        cnt[j] += label_of(r, horizon, mu) == "regular_near"
    return [cnt[j] / tot[j] if tot[j] else None for j in rung_indices]


def rho50(ladder, rung_indices, shares):
    """(value, code) of rho_50 on the listed rungs with the frozen rule."""
    rr = [ladder[j] for j, s in zip(rung_indices, shares) if s is not None]
    ss = [s for s in shares if s is not None]
    return T.rho50_coded(rr, ss)


def dlog(a, b):
    """log10(b / a)."""
    return math.log10(b / a)


def describe(values):
    """Counts and percentiles (numpy default rule, as protocol section 2) of a list of numbers."""
    v = np.asarray([x for x in values if x is not None], float)
    if not len(v):
        return {"n": 0}
    return {"n": int(len(v)), "n_negative": int((v < 0).sum()), "n_zero": int((v == 0).sum()),
            "n_positive": int((v > 0).sum()), "median": float(np.median(v)), "mean": float(v.mean()),
            "p16": float(np.percentile(v, 16)), "p84": float(np.percentile(v, 84)),
            "min": float(v.min()), "max": float(v.max())}


def fmt(x, nd=4):
    if x is None or (isinstance(x, float) and not math.isfinite(x)):
        return "-"
    return f"{x:+.{nd}f}" if isinstance(x, float) else str(x)
