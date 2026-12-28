"""Shared helpers of experiment 084 (EXPLORATORY, post-hoc diagnosis of opening 1).

Reads the stage files of the frozen run read-only. Nothing here writes outside
results/084_opening1_diagnosis/. No sealed subset is loaded: only stage files of the opened
family are read.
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

import numpy as np  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
RUN = ROOT / "results" / "080_lockbox" / "liliao_large__nonhier135445"
OUT = ROOT / "results" / "084_opening1_diagnosis"
FIG = pathlib.Path(__file__).resolve().parent / "figures"
for p in (str(ROOT / "src"), str(ROOT / "experiments" / "080_lockbox")):
    if p not in sys.path:
        sys.path.insert(0, p)

VARIANTS = ("primary", "with_drift", "departure_30", "departure_100", "departure_off")
STRATA = ("st1", "st2", "st3", "st4", "un1", "un2", "un3", "un4", "un5")
STRATUM_TEXT = {"st1": "lin. stable (0, 1e-4]", "st2": "lin. stable (1e-4, 1e-3]", "st3": "lin. stable (1e-3, 1e-2]",
                "st4": "lin. stable > 1e-2", "un1": "lin. unstable [-1e-4, 0)", "un2": "lin. unstable [-1e-3, -1e-4)",
                "un3": "lin. unstable [-1e-2, -1e-3)", "un4": "lin. unstable [-1e-1, -1e-2)",
                "un5": "lin. unstable < -1e-1"}
SEED = 20261226          # every random step of this experiment (cross-validation folds, bootstraps)


def short(oid):
    return oid.split(":")[-1]


def cfg():
    return json.loads((RUN / "config_used.json").read_text())["config"]


def read_jsonl(path):
    out = []
    with open(path) as fh:
        for line in fh:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out


def load_table():
    """The per-orbit table written by d00_build_table.py (list of dicts, order of sample.json)."""
    return json.loads((OUT / "orbits.json").read_text())


def load_neigh():
    return np.load(OUT / "neighbours_compact.npz", allow_pickle=False)


def md_table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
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
    return f"{x:.{nd}g}" if abs(x) < 1 else f"{x:.{nd}f}".rstrip("0").rstrip(".")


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
