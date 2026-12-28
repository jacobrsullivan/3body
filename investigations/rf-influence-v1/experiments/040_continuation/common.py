"""Shared helpers for experiments/040_continuation (paths, catalogue access, small utilities)."""
import hashlib
import json
import os
import pathlib
import sys

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[_k] = "1"

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
OUT = ROOT / "results" / "040_continuation"
OUT.mkdir(parents=True, exist_ok=True)
WORKERS = min(4, int(os.environ.get("RFI_040_WORKERS", "4")))   # never more than 4
SEED = 20261224
DEV_SOURCE, DEV_SUBSET = "liliao_large", "roadmap_case2"


def load_dev():
    """roadmap_case2 through the tier-enforcing loader (development tier)."""
    from rfi import catalog
    if catalog.tier(DEV_SOURCE, DEV_SUBSET) != "dev":
        raise RuntimeError("development tier expected")
    return catalog.load(DEV_SOURCE, DEV_SUBSET)


def slim(rec):
    return {k: rec[k] for k in ("id", "dim", "masses", "q0", "v0", "period", "relative_rotation")}


def dump(obj, name):
    path = OUT / name
    path.write_text(json.dumps(obj, indent=1, default=_default) + "\n")
    return path


def _default(o):
    import numpy as np
    if isinstance(o, (np.floating, np.integer)):
        return o.item()
    if isinstance(o, np.ndarray):
        return o.tolist()
    return str(o)


def sha256(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


def strip_point(p):
    """Compact form of a continuation point for JSONL output."""
    q = {k: p[k] for k in ("lam", "masses", "y", "T", "theta", "t_lam", "sv_gap", "iters", "residual", "ds")}
    if p.get("stab"):
        q["stab"] = {k: p["stab"][k] for k in ("a", "b", "rho", "rho_imag", "margin", "types", "closure",
                                                "spectral_radius")}
    if p.get("fp"):
        q["fp"] = {k: p["fp"][k] for k in ("key", "n_syz", "dmin", "dmax")}
    return q
