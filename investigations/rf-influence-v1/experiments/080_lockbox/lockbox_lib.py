"""Helpers shared by the scripts of experiments/080_lockbox (copy of
experiments/070_regular_pilot/pilot_lib.py; every difference is listed in CHANGES.md).

Nothing here holds a tunable number: every threshold, ladder, level and seed is read from the
JSON config passed to the scripts.
"""
from __future__ import annotations

import hashlib
import json
import math
import os
import pathlib
import sys
import zlib

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[_k] = "1"          # before numpy is imported: one thread per process

import numpy as np  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[2]
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from rfi import neighbourhood as nb  # noqa: E402

LABELS = ("regular", "departed", "chaotic", "escape", "close", "steplimit", "unreliable", "fail")


# ---------------------------------------------------------------------------------------------
# files
# ---------------------------------------------------------------------------------------------
def read_jsonl(path):
    path = pathlib.Path(path)
    if not path.exists():
        return []
    out = []
    for line in path.read_text().splitlines():
        line = line.strip()
        if line:
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:        # a line cut by an interrupted run
                pass
    return out


def write_json(path, obj):
    pathlib.Path(path).write_text(json.dumps(obj, indent=1, default=_default) + "\n")


def _default(o):
    if isinstance(o, (np.floating, np.integer)):
        return o.item()
    if isinstance(o, np.ndarray):
        return o.tolist()
    if isinstance(o, (np.bool_,)):
        return bool(o)
    return str(o)


def sha256(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


def drop_error_lines(path, key="status", bad="error"):
    """Remove lines whose `key` equals `bad` so that a resumed job retries them. Returns the count."""
    path = pathlib.Path(path)
    if not path.exists():
        return 0
    rows = read_jsonl(path)
    keep = [r for r in rows if r.get(key) != bad]
    if len(keep) != len(rows) or len(rows) != len(path.read_text().splitlines()):
        path.write_text("".join(json.dumps(r) + "\n" for r in keep))
    return len(rows) - len(keep)


# ---------------------------------------------------------------------------------------------
# strata
# ---------------------------------------------------------------------------------------------
def stratum_of(margin, strata):
    """Name of the stratum that holds a signed margin, or None (margin 0, NaN, or no stratum)."""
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
    """Generator that depends only on (seed, text, ints): no dependence on call order."""
    return np.random.default_rng(np.random.SeedSequence([int(seed), zlib.crc32(str(text).encode())]
                                                        + [int(i) for i in ints]))


# ---------------------------------------------------------------------------------------------
# O3 summaries of one orbit from its neighbour results
# ---------------------------------------------------------------------------------------------
def y_index(cfg):
    """Index, in the rho ladder, of the distance that defines Y (config o3.y_rho; the smallest
    rho when the key is absent, as in the pilot). The ladder entry must equal y_rho to 1e-9
    relative: nothing is interpolated."""
    ladder = [float(r) for r in cfg["o3"]["rho_ladder"]]
    y_rho = cfg["o3"].get("y_rho")
    if y_rho is None:
        return 0
    hits = [j for j, r in enumerate(ladder) if abs(r - float(y_rho)) <= 1e-9 * abs(float(y_rho))]
    if len(hits) != 1:
        raise ValueError(f"o3.y_rho = {y_rho} is not exactly one rung of the ladder {ladder}")
    return hits[0]


def label_thresholds(cfg, variant: str):
    """Threshold dict (for rfi.neighbourhood.classify) of one regularity label named in the
    config, o3.labels[variant] = {"drift": threshold or null, "amplification": bound or null}:
    null switches that test off. MEGNO and energy thresholds are those of o3.thresholds.
    Registered names (PROTOCOL.md sections 2 and 7): "primary" (regular and near: no drift
    test, departure bound 10), "with_drift", and the departure bounds 30, 100 and off."""
    lab = cfg["o3"]["labels"][variant]
    t = dict(cfg["o3"]["thresholds"])
    t["drift"] = math.inf if lab["drift"] is None else float(lab["drift"])
    t["amplification"] = None if lab["amplification"] is None else float(lab["amplification"])
    return t


def thresholds(cfg, departed: bool, drift_factor: float = 1.0):
    """Threshold dict for rfi.neighbourhood.classify. departed=True switches the 'departed' label
    on with the config's amplification; drift_factor scales the drift threshold (sensitivity)."""
    t = dict(cfg["o3"]["thresholds"])
    t["drift"] = t["drift"] * drift_factor
    t["amplification"] = cfg["o3"]["amplification_primary"] if departed else None
    return t


def summarise_orbit(results, horizon, thr, cfg):
    """Share table and curve summaries of one orbit at one horizon under one threshold set.
    The share is regular / all sampled neighbours (departed, chaotic, escape, close approach,
    step limit, unreliable and failed all count as not regular)."""
    rows = nb.share_table(results, horizon, thr)
    rows = sorted(rows, key=lambda r: r["rho_index"])
    rr = nb.regular_radius(rows, cfg["o3"]["regular_radius_level"])
    shares = [r["share"] for r in rows]
    level = cfg["o3"]["y_share_level"]
    jy = y_index(cfg)
    return {
        "y_rho_index": jy, "y_rho": rows[jy]["rho"] if len(rows) > jy else None,
        "y_n": rows[jy]["n"] if len(rows) > jy else None,
        "y_share": shares[jy] if len(shares) > jy else None,
        "horizon": int(horizon),
        "rho": [r["rho"] for r in rows],
        "n": [r["n"] for r in rows],
        "counts": [{k: r[k] for k in LABELS} for r in rows],
        "share": shares,
        "wilson": [[r["lo"], r["hi"]] for r in rows],
        "flags": [{k: r[k] for k in ("flag_both", "flag_drift_only", "flag_megno_only")} for r in rows],
        "regular_radius": rr["regular_radius"],
        "rho_50": rr["rho_50"],
        "mean_share": float(np.mean(shares)) if shares else None,
        "Y": int(shares[jy] >= level) if len(shares) > jy else None,
        "Y_next": int(shares[jy + 1] >= level) if len(shares) > jy + 1 else None,
    }


def rho50_coded(summary, cfg):
    """rho_50 with censoring made explicit: (value, code). code 0: measured inside the ladder;
    -1: the share is already below 1/2 at the smallest rho (value = smallest rho / censor_factor);
    +1: the share never falls through 1/2 on the ladder (value = largest rho * censor_factor)."""
    f = cfg["analysis"]["censor_factor"]
    r50 = summary["rho_50"]
    if r50 is None:
        return summary["rho"][-1] * f, 1
    if r50 == 0.0:
        return summary["rho"][0] / f, -1
    return float(r50), 0


def inertial_symplectic(a, b, masses, dim=2):
    """Omega(a, b) = sum_i m_i (da_q,i . db_v,i - da_v,i . db_q,i) for inertial displacement
    vectors (positions body by body, then velocities). On displacements that keep the centre of
    mass and the total momentum it equals the canonical form of rfi.normal_form's reduced chart."""
    n = 3 * dim
    w = np.repeat(np.asarray(masses, dtype=float), dim)
    return float(np.sum(w * (a[:n] * b[n:] - a[n:] * b[:n])))


def mode_amplitudes(d, modes, sigma, masses):
    """Normal-form amplitudes z_j (complex) of a displacement d, to first order, by symplectic
    projection on the mode vectors v_j = a_j + i b_j normalised to Omega(a_j, b_j) = sigma_j / 2:
    d = 2 Re(sum_j z_j v_j) + (flow and rotation components)  =>
    z_j = sigma_j (Omega(d, b_j) + i Omega(d, a_j))."""
    z = []
    for j in range(2):
        a, b = modes[j].real, modes[j].imag
        z.append(sigma[j] * complex(inertial_symplectic(d, b, masses), inertial_symplectic(d, a, masses)))
    return z
