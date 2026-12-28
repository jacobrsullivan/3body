"""Shared helpers of experiment 105 (geometry of the neighbours' actions and the resonance
lines). DEVELOPMENT phase, exploratory.

Reads results/104_dev_master/ (read-only) and the stored prep.jsonl of finished runs, writes only
under results/105_refine_geometry/ (and one appended row of results/registry.csv). No catalogue is
loaded, RFI_UNSEAL_LOCKBOX is never set (this module refuses to run if it is), no file under
data/*/sealed/ is opened. Of the opened family only the 141 linearly stable of its 417 sampled
orbits are touched. The orbits of results/102_round3_sets/A_candidates.json and D_candidates.json
(test orbits of the coming frozen test) are never computed on: every script asserts it.
"""
from __future__ import annotations

import os
import pathlib
import sys

os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
sys.dont_write_bytecode = True
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[_k] = "1"
if os.environ.get("RFI_UNSEAL_LOCKBOX"):
    raise SystemExit("REFUSED: RFI_UNSEAL_LOCKBOX is set. Experiment 105 is development work and never unseals.")

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "results" / "105_refine_geometry"
MASTER = ROOT / "results" / "104_dev_master"
CMODES = OUT / "cmodes"
MAX_WORKERS = 5
for _p in (ROOT / "src", ROOT / "experiments" / "104_dev_master"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import m_lib as M  # noqa: E402  (experiment 104, imported read-only; no bytecode written)

#: sets on which this experiment computes; R2 is left out (its 25 orbits are all in R2b)
SETS_USED = ("opened", "R2b", "R3", "R4", "pilot1", "pilot2")
SEED = 20261228
