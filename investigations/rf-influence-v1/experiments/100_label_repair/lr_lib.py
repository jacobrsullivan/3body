"""Shared helpers of experiment 100 (label repair). DEVELOPMENT work, exploratory.

Reads stage files of runs that are already measured (read-only) and writes only under
results/100_label_repair/. No catalogue is loaded, the sealed loader is not used and
RFI_UNSEAL_LOCKBOX is never set: every orbit comes from the reference state stored in a
prep.jsonl of a finished run.
"""
from __future__ import annotations

import json
import os
import pathlib
import sys

os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
sys.dont_write_bytecode = True          # never leave __pycache__ in the frozen folders
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[_k] = "1"
if os.environ.get("RFI_UNSEAL_LOCKBOX"):
    raise SystemExit("RFI_UNSEAL_LOCKBOX is set: experiment 100 refuses to run")

import numpy as np  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "results" / "100_label_repair"
for _p in (ROOT / "src", ROOT / "experiments" / "080_lockbox", HERE):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

FROZEN_CFG = ROOT / "experiments" / "080_lockbox" / "config_lockbox.json"

#: The measured sets. "open" is the opened family (417 sampled orbits). Nothing else of the
#: lock-box tier is named here.
SETS = {
    "open": ROOT / "results" / "080_lockbox" / "liliao_large__nonhier135445",
    "R2": ROOT / "results" / "090_replication" / "R2",
    "R2b": ROOT / "results" / "090_replication" / "R2b",
    "R3": ROOT / "results" / "090_replication" / "R3",
    "R4": ROOT / "results" / "090_replication" / "R4",
    "pilot1": ROOT / "results" / "070_regular_pilot" / "liliao_large__roadmap_case1",
    "pilot2": ROOT / "results" / "070_regular_pilot" / "liliao_large__roadmap_case2",
}
SET_TEXT = {
    "open": "opened family liliao_large/nonhier135445, 417 sampled orbits (experiment 080)",
    "R2": "replication set R2: hristov/stab971, 40 records (experiment 090)",
    "R2b": "replication set R2b: hristov/stab971, 101 distinct orbits (experiment 090)",
    "R3": "replication set R3: liliao_large/roadmap_case1, 48 orbits (experiment 090)",
    "R4": "replication set R4: liliao_large/roadmap_case2, 48 orbits (experiment 090)",
    "pilot1": "pilot, liliao_large/roadmap_case1, 32 orbits (experiment 070)",
    "pilot2": "pilot, liliao_large/roadmap_case2, 72 orbits (experiment 070)",
}
STRATA = ("st1", "st2", "st3", "st4", "un1", "un2", "un3", "un4", "un5")
Y_RHO = 1e-4
Y_LEVEL = 0.9
Z_LEVEL = 0.5
MEGNO_MAX = 3.0
ENERGY_MAX = 1e-9
DRIFT_MAX = 1e-7
SEED = 20261227          # every random step of this experiment


def stratum_of(margin, verdict):
    """Margin band of PROTOCOL.md section 7 from the signed margin and the verdict."""
    if verdict == "stable":
        m = margin
        return "st1" if m <= 1e-4 else "st2" if m <= 1e-3 else "st3" if m <= 1e-2 else "st4"
    if verdict == "unstable":
        m = -abs(margin)
        return "un1" if m >= -1e-4 else "un2" if m >= -1e-3 else "un3" if m >= -1e-2 else "un4" if m >= -1e-1 else "un5"
    return "undecided"


def read_jsonl(path):
    out = []
    with open(path) as fh:
        for line in fh:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out


def frozen_cfg():
    return json.loads(FROZEN_CFG.read_text())


def set_cfg(name):
    c = json.loads((SETS[name] / "config_used.json").read_text())
    return c.get("config", c)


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


def md_table(headers, rows):
    out = ["| " + " | ".join(str(h) for h in headers) + " |", "|" + "---|" * len(headers)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out) + "\n"


def fmt(x, nd=3):
    if x is None:
        return "-"
    if isinstance(x, str):
        return x
    if isinstance(x, (bool, np.bool_)):
        return str(bool(x))
    if isinstance(x, (int, np.integer)):
        return str(int(x))
    x = float(x)
    if not np.isfinite(x):
        return "nan" if np.isnan(x) else ("inf" if x > 0 else "-inf")
    if x == 0:
        return "0"
    if abs(x) >= 1e4 or abs(x) < 1e-3:
        return f"{x:.{max(nd - 1, 1)}e}"
    return f"{x:.{nd}g}"


def load_orbits():
    return json.loads((OUT / "orbits.json").read_text())


def load_neigh():
    return dict(np.load(OUT / "neighbours_all.npz", allow_pickle=False))


def short(oid):
    return oid.split(":")[-1]
