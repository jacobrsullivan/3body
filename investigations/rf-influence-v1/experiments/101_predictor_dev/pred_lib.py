"""Shared helpers of experiment 101 (DEVELOPMENT, EXPLORATORY: design work for round 3).

Everything in this folder is development-phase work on orbits that were already measured:
the 417 sampled orbits of the opened family liliao_large/nonhier135445, the replication sets
R4 and R2b, and the pilot (experiment 070). No sealed subset is loaded, the catalogue loader
is not used, RFI_UNSEAL_LOCKBOX is never set, and nothing is written outside
results/101_predictor_dev/ (the one appended row of results/registry.csv apart).

Frozen modules (src/rfi, experiments/080_lockbox/lockbox_lib.py) are imported read-only and no
bytecode is written into their folders.

Contents: paths and the list of data sets; the per-neighbour label functions (a registry that
takes any further label function); the conversion of the twist reach S2 to a distance; the
rule P and its baselines; balanced accuracy, bootstrap helpers; small table writers.
"""
from __future__ import annotations

import json
import math
import os
import pathlib
import sys

os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
sys.dont_write_bytecode = True          # never leave __pycache__ in the frozen folders
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[_k] = "1"                # one thread per process; the machine is shared
if os.environ.get("RFI_UNSEAL_LOCKBOX"):
    sys.exit("REFUSED: RFI_UNSEAL_LOCKBOX is set. Experiment 101 is development work and never unseals.")

import numpy as np  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "results" / "101_predictor_dev"
for _p in (str(ROOT / "src"), str(ROOT / "experiments" / "080_lockbox")):
    if _p not in sys.path:
        sys.path.insert(0, _p)

SEED = 20261227                 # every random step of this experiment
MAX_WORKERS = 6                 # ceiling set by the task: the machine is shared
LADDER9 = [1e-05, 3e-05, 0.0001, 0.0003, 0.001, 0.003, 0.01, 0.03, 0.1]
Y_RHO = 1e-4
Y_LEVEL = 0.9
Z_LEVEL = 0.5

#: The data sets. "folder": run folder; "kind": how the list of orbits is read.
SETS = {
    "opened": {"folder": ROOT / "results/080_lockbox/liliao_large__nonhier135445", "kind": "sample",
               "text": "opened family liliao_large/nonhier135445, the 417 orbits sampled by opening 1"},
    "R4": {"folder": ROOT / "results/090_replication/R4", "kind": "set",
           "text": "replication set R4 (48 fresh orbits of the development family liliao_large/roadmap_case2)"},
    "R2b": {"folder": ROOT / "results/090_replication/R2b", "kind": "set",
            "text": "replication set R2b (101 distinct equal-mass orbits of hristov/stab971)"},
    "pilot1": {"folder": ROOT / "results/070_regular_pilot/liliao_large__roadmap_case1", "kind": "sample",
               "text": "pilot, liliao_large/roadmap_case1 (32 orbits)"},
    "pilot2": {"folder": ROOT / "results/070_regular_pilot/liliao_large__roadmap_case2", "kind": "sample",
               "text": "pilot, liliao_large/roadmap_case2 (72 orbits)"},
}
SET_ORDER = ("opened", "R4", "R2b", "pilot1", "pilot2")
STATUS_CODES = {"completed": 0, "escape": 1, "close": 2, "steplimit": 3, "error": 4}


# ---------------------------------------------------------------------------------------------
# files
# ---------------------------------------------------------------------------------------------
def read_jsonl(path):
    out = []
    with open(path) as fh:
        for line in fh:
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
    if isinstance(o, np.bool_):
        return bool(o)
    return str(o)


def write_json(path, obj):
    pathlib.Path(path).write_text(json.dumps(obj, indent=1, default=_default) + "\n")


def load_orbits():
    """The per-orbit table of p00_build_dataset.py merged with the per-orbit quantities of
    p01_orbit_quantities.py when that file exists. Returns a list of dicts."""
    orbits = json.loads((OUT / "orbits.json").read_text())
    qfile = OUT / "orbit_quantities.json"
    if qfile.exists():
        q = {r["id"]: r for r in json.loads(qfile.read_text())["orbits"]}
        for o in orbits:
            if o["id"] in q:
                o["q"] = q[o["id"]]
    return orbits


def load_neigh(set_name):
    return dict(np.load(OUT / f"neighbours_{set_name}.npz", allow_pickle=False))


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
    if abs(x) < 1:
        return f"{x:#.{nd}g}"            # nd significant digits, trailing zeros kept
    return f"{x:.{nd}f}"


def wording(text):
    """Campaign wording rule for written tables: never an unqualified 'stable' / 'unstable'.
    The population codes of the JSON files ('stable', 'unstable', 'stable_weighted', ...) are
    spelled out when a table is written."""
    import re
    text = text.replace("stable_weighted", "stable, weighted").replace("all_weighted", "all, weighted")
    text = re.sub(r"(?<!linearly )\bunstable\b", "linearly unstable", text)
    text = re.sub(r"(?<!linearly )\bstable\b", "linearly stable", text)
    return text


def ci(v, lo, hi, nd=3):
    return f"{fmt(v, nd)} [{fmt(lo, nd)}, {fmt(hi, nd)}]"


# ---------------------------------------------------------------------------------------------
# per-neighbour label functions
# ---------------------------------------------------------------------------------------------
# A label function takes the dict of per-neighbour columns of one data set (arrays of equal
# length, written by p00_build_dataset.py: alive, megno, energy_err, drift, excursion,
# excursion_first, status, t_end, ...; all at the FINAL horizon of the orbit) and returns a
# boolean array: True = the neighbour counts as regular. To add a label, write such a function
# and enter it in LABELS; every script of this folder then reports it beside the two below.
MEGNO_MAX = 3.0
ENERGY_MAX = 1e-9
DEPARTURE_BOUND = 10.0


def _indicators_ok(c):
    """Reaches the final horizon, energy error at most 1e-9, MEGNO finite and at most 3.0
    (PROTOCOL.md section 2; the frequency-drift test is not part of either label)."""
    with np.errstate(invalid="ignore"):
        return c["alive"] & (c["energy_err"] <= ENERGY_MAX) & np.isfinite(c["megno"]) & (c["megno"] <= MEGNO_MAX)


def label_primary(c):
    """The frozen primary label, 'regular and near': indicators below their thresholds and the
    amplification (largest shape excursion up to the horizon divided by that of the first
    period) at most 10. Equal to rfi.neighbourhood.classify(...) == 'regular' with the
    thresholds of lockbox_lib.label_thresholds(cfg, 'primary') (checked in p00)."""
    with np.errstate(invalid="ignore", divide="ignore"):
        amp = c["excursion"] / np.maximum(c["excursion_first"], 1e-300)
        return _indicators_ok(c) & ~(amp > DEPARTURE_BOUND)


def label_departure_off(c):
    """The pre-registered variant 'departure bound off': the same without the amplification
    test (lockbox_lib.label_thresholds(cfg, 'departure_off'))."""
    return _indicators_ok(c)


LABELS = {"primary": label_primary, "departure_off": label_departure_off}
LABEL_TEXT = {"primary": "frozen primary label (regular and near, departure bound 10)",
              "departure_off": "pre-registered variant, departure bound off"}


def shares(cols, label_fn, n_orbits, n_rungs):
    """Regular share and neighbour count per (orbit, rung). cols must hold 'orbit' and
    'rho_index'. Returns (share, n), arrays of shape (n_orbits, n_rungs); share is NaN where
    no neighbour was run."""
    reg = np.asarray(label_fn(cols), dtype=bool)
    idx = cols["orbit"].astype(np.int64) * n_rungs + cols["rho_index"].astype(np.int64)
    n = np.bincount(idx, minlength=n_orbits * n_rungs).reshape(n_orbits, n_rungs)
    k = np.bincount(idx, weights=reg.astype(float), minlength=n_orbits * n_rungs).reshape(n_orbits, n_rungs)
    with np.errstate(invalid="ignore", divide="ignore"):
        return np.where(n > 0, k / n, np.nan), n


def rho50_coded(share, ladder, censor_factor=3.0):
    """rho_50 of one share curve by the frozen rule (rfi.neighbourhood.regular_radius and
    lockbox_lib.rho50_coded): the log-interpolated distance at which the share first falls
    through 1/2; code -1 (value smallest rung / factor) when the share is below 1/2 at the
    smallest rung, +1 (largest rung * factor) when it never falls through 1/2."""
    if share[0] < 0.5:
        return ladder[0] / censor_factor, -1
    for j in range(len(ladder) - 1):
        a, b = share[j], share[j + 1]
        if a >= 0.5 > b:
            w = (a - 0.5) / (a - b)
            return float(math.exp(math.log(ladder[j]) + w * (math.log(ladder[j + 1]) - math.log(ladder[j])))), 0
    return ladder[-1] * censor_factor, 1


# ---------------------------------------------------------------------------------------------
# the twist reach S2 and its conversion to a distance
# ---------------------------------------------------------------------------------------------
def s2_from_twist(omega, sigma, tau, action_unit, q_twist=4):
    """S2 recomputed from stored twist data, written out without rfi.normal_form:

        S2 = (1 / U) * min over k, j of | d_k / (tau k)_j |,
             k = (k1, k2) with 0 < |k1| + |k2| <= q_twist (one of each pair +-k),
             d_k = k0 - (k1 omega_1 + k2 omega_2), k0 the integer nearest to k.omega,
             (tau k)_j = sum_l tau_lj k_l, j = 1, 2,
             only pairs (k, j) with d_k / (tau k)_j of the sign sigma_j (or zero),
             U = T |H| (the stored `action_unit`).

    Returns (S2, detail) with detail = k, k0, order, mode j (0 or 1), dist |d_k|; S2 is None
    when no pair is admissible."""
    tau = np.asarray(tau, dtype=float)
    best = None
    for k1 in range(0, q_twist + 1):
        for k2 in range(-q_twist, q_twist + 1):
            order = abs(k1) + abs(k2)
            if order == 0 or order > q_twist or (k1 == 0 and k2 < 0):
                continue
            x = k1 * omega[0] + k2 * omega[1]
            k0 = round(x)
            d = k0 - x
            a = tau.T @ np.array([k1, k2], dtype=float)
            for j in range(2):
                if a[j] == 0.0:
                    continue
                act = d / a[j]
                if act * sigma[j] >= 0 and (best is None or abs(act) < best["action"]):
                    best = {"action": abs(act), "mode": j, "k": [k1, k2], "k0": int(k0), "order": order,
                            "dist": abs(d)}
    if best is None:
        return None, None
    return best["action"] / action_unit, best


def rho_from_action(s, action_unit, kappa):
    """Distance, in the norm of the neighbour draws, at which the scale-free action of a
    neighbour equals s:   rho = sqrt( s * T|H| / (2 pi kappa) ),
    kappa being a per-orbit summary of (|z_1|^2 + |z_2|^2) / rho^2 over the draw (see
    README.md section 3 for the variants)."""
    return math.sqrt(s * action_unit / (2.0 * math.pi * kappa))


# ---------------------------------------------------------------------------------------------
# metrics
# ---------------------------------------------------------------------------------------------
def confusion(pred, truth, w=None):
    """TP, FP, FN, TN (weighted sums when w is given). pred, truth: boolean arrays."""
    pred = np.asarray(pred, dtype=bool)
    truth = np.asarray(truth, dtype=bool)
    w = np.ones(pred.shape, dtype=float) if w is None else np.asarray(w, dtype=float)
    return (float(w[pred & truth].sum()), float(w[pred & ~truth].sum()),
            float(w[~pred & truth].sum()), float(w[~pred & ~truth].sum()))


def bal_acc(tp, fp, fn, tn):
    """Balanced accuracy = (TP / (TP + FN) + TN / (TN + FP)) / 2; NaN when a class is empty."""
    if tp + fn <= 0 or tn + fp <= 0:
        return float("nan")
    return 0.5 * (tp / (tp + fn) + tn / (tn + fp))


def ba_from_cells(cells):
    """Vectorised balanced accuracy from an array (..., 4) of TP, FP, FN, TN."""
    tp, fp, fn, tn = (cells[..., i] for i in range(4))
    with np.errstate(invalid="ignore", divide="ignore"):
        return 0.5 * (tp / (tp + fn) + tn / (tn + fp))


def boot_indices(rng, groups, n_boot):
    """Bootstrap over orbits: resample with replacement INSIDE each group (sampling stratum),
    as the frozen analysis does. groups: integer array, one entry per orbit. Returns an array
    (n_boot, n_orbits) of counts (how often each orbit is drawn)."""
    groups = np.asarray(groups)
    n = len(groups)
    counts = np.zeros((n_boot, n), dtype=np.int32)
    for g in np.unique(groups):
        idx = np.flatnonzero(groups == g)
        draw = rng.integers(0, len(idx), size=(n_boot, len(idx)))
        for b in range(n_boot):
            counts[b, idx] = np.bincount(draw[b], minlength=len(idx))
    return counts


def pct(a, q=(2.5, 97.5)):
    a = np.asarray(a, dtype=float)
    a = a[np.isfinite(a)]
    if len(a) == 0:
        return float("nan"), float("nan")
    lo, hi = np.percentile(a, q)
    return float(lo), float(hi)
