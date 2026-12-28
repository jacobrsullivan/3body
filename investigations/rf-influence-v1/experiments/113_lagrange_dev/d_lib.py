"""Experiment 113: shared helpers of the Lagrange DEVELOPMENT set. DEVELOPMENT PHASE; nothing is frozen.

What this module touches
------------------------
- Elliptic Lagrange orbits drawn HERE with the seed 20261231 (ids lag113-D...), and the 8 pilot
  orbits of experiment 111 (ids lag111-P0 .. P7, stored files read, never rewritten).
- It refuses to compute on a test candidate of experiment 111 (ids lag111-T..., and any
  parameter triple equal to a member of lagrange_family.test_params()).
- No catalogue is loaded, RFI_UNSEAL_LOCKBOX is never set (this module refuses to run if it is),
  no file under data/*/sealed/ is opened, the candidate lists of experiments 102 and 110 are not
  read.
- Code of other experiments is imported read-only, with bytecode writing switched off:
    experiments/111_lagrange_rehearsal/lagrange_family.py, l_lib.py   generator, frozen workers
    experiments/100_label_repair/label_v2.py                          outcome label v2
    experiments/105_refine_geometry/g01_cmodes.py, g06_primitive.py   mode projections, circuits
    experiments/106_refine_judge/candidates.py                        candidate radii
    experiments/080_lockbox, src/rfi                                  frozen code of round 1
"""
from __future__ import annotations

import os
import sys

os.environ["PYTHONDONTWRITEBYTECODE"] = "1"      # inherited by the worker processes
sys.dont_write_bytecode = True
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[_k] = "1"
if os.environ.get("RFI_UNSEAL_LOCKBOX"):
    raise SystemExit("REFUSED: RFI_UNSEAL_LOCKBOX is set. Experiment 113 is development work and never unseals.")

import hashlib  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import pathlib  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "results" / "113_lagrange_dev"
DIR111 = ROOT / "experiments" / "111_lagrange_rehearsal"
OUT111 = ROOT / "results" / "111_lagrange_rehearsal"
for _p in (DIR111, HERE):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import l_lib as L  # noqa: E402  (experiment 111; read-only; sets the other import paths)
from l_lib import dyn, jobs, lf, nb, nf, np, rrt  # noqa: E402,F401

MAX_WORKERS = 3                         # ceiling set by the task
SEED = 20261231                         # seed of the development draws (the test list uses 20261230)
HORIZON, MID = 2000, 1000
N_NEIGHBOURS = 32
N_STABLE_WANTED = 48                    # linearly stable development orbits kept (the task asks for at least 44)
N_UNSTABLE_MAX = 8                      # linearly unstable development orbits kept
N_BLOCK = 4096                          # size of the seeded block of draws that is walked in order
BANNER = ("DEVELOPMENT PHASE (experiment 113, Lagrange development set); exploratory; nothing here is a test "
          "result and nothing is frozen.")

#: main ladder: quarter decades from 1e-4 to 0.1, the first 13 rungs of the pilot ladder of
#: experiment 111 (same values, same rung indices, so the same seeded draws)
LADDER = [1e-4, 1.78e-4, 3.16e-4, 5.62e-4, 1e-3, 1.78e-3, 3.16e-3, 5.62e-3, 1e-2, 1.78e-2, 3.16e-2, 5.62e-2, 0.1]
#: rungs above 0.1 carry the pilot's indices 13 .. 16; rungs below 1e-4 carry indices 20 .. 23
LADDER_UP = {13: 0.178, 14: 0.316, 15: 0.562, 16: 1.0}
LADDER_DOWN = {20: 1e-5, 21: 1.78e-5, 22: 3.16e-5, 23: 5.62e-5}
RHO_OF_INDEX = {**{j: r for j, r in enumerate(LADDER)}, **LADDER_UP, **LADDER_DOWN}


def workers(n):
    n = int(n)
    if not 1 <= n <= MAX_WORKERS:
        raise SystemExit(f"REFUSED: {n} workers; this experiment runs with 1 to {MAX_WORKERS} worker processes")
    return n


def sha256_file(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


def imported_files_sha():
    """SHA-256 of the files of other experiments that this experiment imports (they may still change)."""
    fs = [DIR111 / "lagrange_family.py", DIR111 / "l_lib.py", ROOT / "experiments/100_label_repair/label_v2.py",
          ROOT / "experiments/105_refine_geometry/g01_cmodes.py", ROOT / "experiments/105_refine_geometry/g06_primitive.py",
          ROOT / "experiments/106_refine_judge/candidates.py", ROOT / "experiments/080_lockbox/run_regular_test.py",
          ROOT / "src/rfi/neighbourhood.py", ROOT / "src/rfi/normal_form.py"]
    return {str(f.relative_to(ROOT)): sha256_file(f) for f in fs}


def read_jsonl(path):
    return L.read_jsonl(path)


def write_json(path, obj):
    L.write_json(path, obj)


# ------------------------------------------------------------------------------------------------
# the seeded development draws
# ------------------------------------------------------------------------------------------------
def dev_draws(n=N_BLOCK):
    """(beta, q, e) of the first n draws of numpy.random.default_rng(20261231): uniform in the box
    lagrange_family.REGION (beta, log10 q, e), the rule of lagrange_family._draw with another seed."""
    rng = np.random.default_rng(SEED)
    u = rng.random((N_BLOCK, 3))[:n]
    lo = np.array([lf.REGION["beta"][0], lf.REGION["log10_q"][0], lf.REGION["e"][0]])
    hi = np.array([lf.REGION["beta"][1], lf.REGION["log10_q"][1], lf.REGION["e"][1]])
    p = lo + u * (hi - lo)
    p[:, 1] = 10.0 ** p[:, 1]
    return p


def dev_id(i):
    return "lag113-D%03d" % int(i)


def reserved_params():
    """Parameters (beta, q, e) of the 480 test candidates and of the 8 pilot orbits of experiment
    111. PARAMETERS ONLY: nothing is computed on a test candidate."""
    return lf.test_params(), np.array([p[1:] for p in lf.pilot_params()], dtype=float)


def m_e_vector(p):
    """(m1, m2, m3, e) of parameter rows (beta, q, e)."""
    p = np.atleast_2d(np.asarray(p, dtype=float))
    return np.array([list(lf.masses_from(b, q)) + [e] for b, q, e in p])


def guard_not_reserved(rid, params=None):
    """Refuse a test candidate: by id, and (when parameters are given) by parameters."""
    L.guard_not_test(rid)
    if params is not None:
        t = lf.test_params()
        if (np.abs(t - np.asarray(params, dtype=float)[None, :]).max(axis=1) == 0.0).any():
            raise RuntimeError(f"REFUSED: {rid} has the parameters of a test candidate")


def all_prep():
    """Preparation rows of every development orbit: the kept draws of this experiment and the 8
    pilot orbits of experiment 111 (stored file, read-only). Dict id -> row."""
    out = {}
    for p in read_jsonl(OUT / "dev_prep.jsonl"):
        out[p["id"]] = p
    for p in read_jsonl(OUT111 / "pilot_prep.jsonl"):
        p = dict(p)
        p["dev"] = {"beta": p["pilot"]["beta"], "q": p["pilot"]["q"], "e": p["pilot"]["e"], "draw": None}
        out[p["id"]] = p
    return out


def is_stable(p):
    return (p.get("label_record") or {}).get("verdict") == "stable"
