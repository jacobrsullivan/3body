"""Shared helpers of experiment 104 (the development master table). DEVELOPMENT, exploratory.

Reads stage files of runs that are already measured (read-only) and writes only under
results/104_dev_master/ (the one appended row of results/registry.csv apart). No catalogue is
loaded, RFI_UNSEAL_LOCKBOX is never set (this module refuses to run if it is), no file under
data/*/sealed/ is opened, and of the opened family liliao_large/nonhier135445 only the 417
sampled orbits are touched (of these, the 141 linearly stable ones).

Frozen modules (src/rfi, experiments/080_lockbox/lockbox_lib.py) and the label of experiment 100
(experiments/100_label_repair/label_v2.py) are imported read-only; no bytecode is written.
"""
from __future__ import annotations

import json
import math
import os
import pathlib
import re
import sys

os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
sys.dont_write_bytecode = True
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[_k] = "1"                 # one thread per process: the machine is shared
if os.environ.get("RFI_UNSEAL_LOCKBOX"):
    raise SystemExit("REFUSED: RFI_UNSEAL_LOCKBOX is set. Experiment 104 is development work and never unseals.")

import numpy as np  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "results" / "104_dev_master"
PARTS = OUT / "parts"
for _p in (ROOT / "src", ROOT / "experiments" / "080_lockbox", ROOT / "experiments" / "100_label_repair"):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

MAX_WORKERS = 5                 # ceiling set by the task
SEED_DIRECTIONS = [20261227, 1]  # fixed design of 512 directions, the one of experiment 101 (p01)
SEED_084 = 20261226             # seed of the linear amplification of experiment 084

#: Global list of rungs (distances rho). Every set's own ladder is a subset of it.
RUNGS = [1e-05, 3e-05, 0.0001, 0.0003, 0.001, 0.003, 0.01, 0.03, 0.1, 0.178, 0.3, 0.56, 1.0]

#: The measured sets, in the order of the tables. "list": how the list of orbits is read.
SETS = {
    "opened": {"folder": ROOT / "results/080_lockbox/liliao_large__nonhier135445", "list": "sample",
               "source": "liliao_large", "subset": "nonhier135445",
               "text": "opened family liliao_large/nonhier135445: the 141 linearly stable of the 417 orbits sampled by opening 1"},
    "R2": {"folder": ROOT / "results/090_replication/R2", "list": "set", "source": "hristov", "subset": "stab971",
           "text": "replication set R2: 40 records (25 distinct orbits) of hristov/stab971"},
    "R2b": {"folder": ROOT / "results/090_replication/R2b", "list": "set", "source": "hristov", "subset": "stab971",
            "text": "replication set R2b: 101 distinct equal-mass orbits of hristov/stab971"},
    "R3": {"folder": ROOT / "results/090_replication/R3", "list": "set", "source": "liliao_large",
           "subset": "roadmap_case1", "text": "replication set R3: 48 orbits of liliao_large/roadmap_case1"},
    "R4": {"folder": ROOT / "results/090_replication/R4", "list": "set", "source": "liliao_large",
           "subset": "roadmap_case2", "text": "replication set R4: 48 orbits of liliao_large/roadmap_case2"},
    "pilot1": {"folder": ROOT / "results/070_regular_pilot/liliao_large__roadmap_case1", "list": "sample",
               "source": "liliao_large", "subset": "roadmap_case1",
               "text": "pilot (experiment 070), liliao_large/roadmap_case1: 31 linearly stable of 32 orbits"},
    "pilot2": {"folder": ROOT / "results/070_regular_pilot/liliao_large__roadmap_case2", "list": "sample",
               "source": "liliao_large", "subset": "roadmap_case2",
               "text": "pilot (experiment 070), liliao_large/roadmap_case2: 32 linearly stable of 72 orbits"},
}
SET_ORDER = tuple(SETS)
#: order in which experiment 100 concatenated the neighbour files (its orbit and row indices)
ORDER_100 = ("opened", "R2", "R2b", "R3", "R4", "pilot1", "pilot2")
D_PILOT = ROOT / "results/102_round3_sets/D_pilot_neighbours.jsonl"
V071 = ROOT / "results/071_regular_pilot_verify"
TEST_LISTS = (ROOT / "results/102_round3_sets/A_candidates.json", ROOT / "results/102_round3_sets/D_candidates.json")

#: resonance vectors k with 0 < |k1| + |k2| <= 4, one of each pair +-k (first non-zero
#: component positive), in the order of rfi.normal_form.resonances
KLIST = [(k1, k2) for k1 in range(0, 5) for k2 in range(-4, 5)
         if 0 < abs(k1) + abs(k2) <= 4 and not (k1 == 0 and k2 < 0)]


def ktag(k):
    """Column tag of a resonance vector: (1, -2) -> 'k1_m2'."""
    return "k%d_%s%d" % (k[0], "m" if k[1] < 0 else "", abs(k[1]))


def read_jsonl(path):
    out = []
    with open(path) as fh:
        for line in fh:
            line = line.strip()
            if line:
                out.append(json.loads(line))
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


def test_orbit_ids():
    """Ids listed in the candidate files of the coming frozen test (experiment 102). The files
    are searched as text for id strings only; no other field of them is parsed or used."""
    ids = set()
    for p in TEST_LISTS:
        ids |= set(re.findall(r'"((?:liliao_large|hristov)[:\-][A-Za-z0-9_:\-]*[0-9._]+)"', p.read_text()))
    return ids


def set_cfg(name):
    c = json.loads((SETS[name]["folder"] / "config_used.json").read_text())
    return c.get("effective_config_080_layout") or c["config"]


def orbit_list(name):
    """The linearly stable orbits of a set, in the order of its sample.json / set.json, as
    dicts: id, index (position in the FULL list of the set, linearly unstable orbits included:
    this is the index that experiments 084 and 101 used to seed their fresh draws), n_final,
    n_half, and the fields of the list entry."""
    folder = SETS[name]["folder"]
    out = []
    if SETS[name]["list"] == "sample":
        samp = json.loads((folder / "sample.json").read_text())["sample"]
        for i, s in enumerate(samp):
            verdict = s.get("verdict") or s.get("verdict_family")
            if verdict != "stable":
                continue
            out.append({"id": s["id"], "index": i, "n_final": 2000, "n_half": 1000, "entry": s})
    else:
        sel = json.loads((folder / "set.json").read_text())["selected"]
        for i, s in enumerate(sel):
            assert s["verdict"] == "stable"
            out.append({"id": s["id"], "index": i, "n_final": int(s["n_periods"]), "n_half": int(s["mid"]), "entry": s})
    return out


def prep_by_id(name):
    return {r["id"]: r for r in read_jsonl(SETS[name]["folder"] / "prep.jsonl") if r.get("status") == "ok"}


def rung_index(rho):
    for g, r in enumerate(RUNGS):
        if abs(r - rho) <= 1e-9 * r:
            return g
    raise KeyError(rho)


def safe_name(oid):
    return re.sub(r"[^A-Za-z0-9._-]", "_", oid)


def rho50_coded(rhos, shares, censor_factor=3.0):
    """rho_50 as the campaign reads it (rfi.neighbourhood.regular_radius followed by
    lockbox_lib.rho50_coded): the log-interpolated distance at which the share first falls
    through 1/2 between two consecutive measured rungs. Returns (value, code): code 0 inside the
    ladder; -1 when the share is below 1/2 at the smallest rung (value = smallest rung / 3);
    +1 when it never falls through 1/2 (value = largest rung * 3)."""
    from rfi import neighbourhood as nb
    rows = [{"rho": float(r), "share": float(s)} for r, s in zip(rhos, shares)]
    r50 = nb.regular_radius(rows, 0.9)["rho_50"]
    if r50 is None:
        return float(rhos[-1]) * censor_factor, 1
    if r50 == 0.0:
        return float(rhos[0]) / censor_factor, -1
    return float(r50), 0


def admissible_actions(omega, sigma, tau, unit):
    """Every resonance k of KLIST with k0, d_k = k0 - k.omega and, for each mode j, the signed
    single-mode action I = d_k / (tau^T k)_j (raw, and divided by U = unit) and whether the sign
    rule admits it (I * sigma_j >= 0 and (tau^T k)_j != 0, as rfi.normal_form.resonance_action)."""
    tau = np.asarray(tau, dtype=float)
    rows = []
    for k in KLIST:
        x = k[0] * omega[0] + k[1] * omega[1]
        k0 = round(x)
        d = k0 - x
        a = tau.T @ np.array(k, dtype=float)
        row = {"k1": k[0], "k2": k[1], "k0": int(k0), "order": abs(k[0]) + abs(k[1]), "d": d}
        for j in range(2):
            if a[j] == 0.0:
                row[f"I{j + 1}"], row[f"I{j + 1}_hat"], row[f"adm{j + 1}"] = math.nan, math.nan, False
            else:
                act = d / a[j]
                row[f"I{j + 1}"], row[f"I{j + 1}_hat"], row[f"adm{j + 1}"] = act, act / unit, bool(act * sigma[j] >= 0)
            row[f"tauk{j + 1}"] = float(a[j])
        rows.append(row)
    return rows


def ranked_pairs(res_rows):
    """Admissible (k, mode) pairs sorted by |I_hat|; within a tie by resonance order, then by
    the order of KLIST, mode 1 first."""
    pairs = []
    for i, r in enumerate(res_rows):
        for j in (1, 2):
            if r[f"adm{j}"]:
                g = math.gcd(math.gcd(abs(r["k1"]), abs(r["k2"])), abs(r["k0"]))
                pairs.append({"abs_I_hat": abs(r[f"I{j}_hat"]), "k1": r["k1"], "k2": r["k2"], "k0": r["k0"], "mode": j,
                              "order": r["order"], "d": r["d"], "pos": (i, j),
                              "line": (r["k1"] // g, r["k2"] // g, r["k0"] // g)})
    pairs.sort(key=lambda p: (p["abs_I_hat"], p["pos"]))
    # ties: k, 2k, 3k, ... of one resonance line give the same action up to rounding. Pairs whose
    # actions agree to 1e-9 (relative to the first of the group) are ordered by resonance order,
    # so that the pair of LOWEST order comes first.
    out, i = [], 0
    while i < len(pairs):
        j = i + 1
        while j < len(pairs) and abs(pairs[j]["abs_I_hat"] - pairs[i]["abs_I_hat"]) <= 1e-9 * pairs[i]["abs_I_hat"]:
            j += 1
        out += sorted(pairs[i:j], key=lambda p: (p["order"], p["pos"]))
        i = j
    return out
