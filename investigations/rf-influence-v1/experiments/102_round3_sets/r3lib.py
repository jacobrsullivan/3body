"""Helpers of experiments/102_round3_sets (DEVELOPMENT-PHASE design work for round 3).

Nothing here reads a stability field of a still-sealed subset. The environment variable
RFI_UNSEAL_LOCKBOX must be unset: every script of this folder calls `require_sealed()` first.

`stratum_of` and `stable_rng` are copies of the functions of the same names in the frozen file
experiments/080_lockbox/lockbox_lib.py (which is not imported, so that no bytecode is written
into the frozen folder). s01_A_sampling.py checks the copies by reproducing the frozen draw of
the 417 orbits of opening 1 from the stored labels.
"""
from __future__ import annotations

import json
import math
import os
import pathlib
import sys
import zlib

sys.dont_write_bytecode = True

import numpy as np  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
OUT = ROOT / "results" / "102_round3_sets"
RUN080 = ROOT / "results" / "080_lockbox" / "liliao_large__nonhier135445"
FAMILY = "liliao_large:nonhier135445"
SEALED_SUBSETS = ("spatial10059", "pianotrio", "unequal1349", "free24582", "free_selfdual236")

# Proposal for candidate (A); used by s01_A_sampling.py and s06_design.py. Not frozen.
PROPOSED_A = {"st2": 15, "st3": 32, "st4": 96, "un3": 16, "un4": 32, "un5": 32}
GUARD_A = 3                     # grid steps (0.001 in m1 or m2, the larger of the two) to the nearest orbit of the 417
SPACING_A = 3                   # the same distance to every orbit already taken into the proposed sample
GUARD_EXEMPT_A = ("st2",)       # too few orbits are left in this stratum for the guard and the spacing

if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))


def require_sealed():
    if os.environ.get("RFI_UNSEAL_LOCKBOX"):
        raise SystemExit("RFI_UNSEAL_LOCKBOX is set: refusing to run (development-phase work, no opening)")


def read_jsonl(path):
    out = []
    with open(path) as f:
        for line in f:
            line = line.strip()
            if line:
                try:
                    out.append(json.loads(line))
                except json.JSONDecodeError:
                    pass
    return out


def _default(o):
    if isinstance(o, (np.floating, np.integer)):
        return o.item()
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, (np.bool_,)):
        return bool(o)
    return str(o)


def write_json(path, obj):
    pathlib.Path(path).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path(path).write_text(json.dumps(obj, indent=1, default=_default) + "\n")


def stratum_of(margin, strata):
    """Copy of lockbox_lib.stratum_of."""
    if margin is None or not math.isfinite(margin) or margin == 0.0:
        return None
    for s in strata:
        lo, hi = s["lo"], s["hi"]
        ok_lo = True if lo is None else (margin >= lo if s["lo_closed"] else margin > lo)
        ok_hi = True if hi is None else (margin <= hi if s["hi_closed"] else margin < hi)
        if ok_lo and ok_hi:
            return s["name"]
    return None


def stable_rng(seed, text, *ints):
    """Copy of lockbox_lib.stable_rng: a generator that depends only on (seed, text, ints)."""
    return np.random.default_rng(np.random.SeedSequence([int(seed), zlib.crc32(str(text).encode())]
                                                        + [int(i) for i in ints]))


def quantiles(x, qs=(0.0, 0.05, 0.25, 0.5, 0.75, 0.95, 1.0)):
    x = np.asarray([v for v in x if v is not None and math.isfinite(v)], dtype=float)
    if x.size == 0:
        return None
    return {("q%02d" % round(100 * q)): float(np.quantile(x, q)) for q in qs} | {"n": int(x.size)}


def g3(x):
    return "-" if x is None else f"{x:.3g}"
