"""Shared pieces of experiment 020: orbit samples (fixed seeds), the per-orbit worker.

Development tier only. Catalogues are read through rfi.catalog.load.
"""
from __future__ import annotations

import json
import pathlib
import sys
import time

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from rfi import catalog, dynamics as dyn, hill, labels  # noqa: E402

OUT = ROOT / "results" / "020_hill_dev"
KLIST = (0, 1, 2, 3, 4, 6, 8, 12, 16, 24, 32, 48, 64)       # the list fixed by the task
KEXT = (96, 128, 192, 256)                                   # supplementary, reported separately
CLOCKS = (0.0, 1.0, 1.5)
SEED = 20261224
CASE2_STRATA = (-np.inf, -10.0, -1.0, -1e-1, -1e-2, 0.0, 1e-3, 3e-3, 1e-2, np.inf)   # margin edges

HRISTOV_LONG = {"fig8sat821": 100, "chor462": 60}       # number of period > 100 orbits sampled

SUBSETS = {
    "benchmarks": ("benchmarks", None),
    "case2": ("liliao_large", "roadmap_case2"),
    "case1": ("liliao_large", "roadmap_case1"),
    "fig8sat821": ("hristov", "fig8sat821"),
    "chor462": ("hristov", "chor462"),
    "equal695": ("liliao_planar", "equal695"),
}


def slim(rec, subset, **extra):
    g = rec.get("given") or {}
    out = {k: rec[k] for k in ("id", "dim", "masses", "q0", "v0", "period")}
    out["relative_rotation"] = float(rec.get("relative_rotation") or 0.0)
    out["subset"] = subset
    out["given_stable"] = g.get("linearly_stable")        # catalogue flag: comparison only, never a label
    out["word"] = g.get("free_group_word")
    out.update(extra)
    return out


def case2_sample(n_total=1500):
    """Fixed-seed sample of roadmap_case2 stratified by the rung-0 margin (9 strata, equal
    allocation, shortfalls redistributed). Returns (ids -> (stratum, weight))."""
    path = ROOT / "results" / "labels_rung0" / "liliao_large__roadmap_case2.jsonl"
    ids, mg = [], []
    for line in path.read_text().splitlines():
        r = json.loads(line)
        ids.append(r["id"])
        mg.append(r["margin"])
    ids, mg = np.array(ids), np.array(mg)
    order = np.argsort(ids)
    ids, mg = ids[order], mg[order]
    strat = np.digitize(mg, CASE2_STRATA[1:-1])           # 0..8
    rng = np.random.default_rng(SEED)
    nstr = len(CASE2_STRATA) - 1
    pop = np.array([np.sum(strat == s) for s in range(nstr)])
    alloc = np.minimum(pop, n_total // nstr)
    while alloc.sum() < n_total:                          # hand the remainder to strata with room
        room = np.where(alloc < pop)[0]
        add = max(1, (n_total - alloc.sum()) // len(room))
        for s in room:
            alloc[s] = min(pop[s], alloc[s] + add)
            if alloc.sum() >= n_total:
                break
    chosen = {}
    for s in range(nstr):
        idx = np.where(strat == s)[0]
        pick = rng.choice(idx, int(alloc[s]), replace=False)
        for i in pick:
            chosen[str(ids[i])] = (int(s), float(pop[s] / alloc[s]))
    return chosen


def items(subset):
    src, sub = SUBSETS[subset]
    recs = catalog.load(src, sub)
    assert all(r["tier"] == "dev" for r in recs)
    if subset == "case2":
        chosen = case2_sample()
        return [slim(r, subset, stratum=chosen[r["id"]][0], weight=chosen[r["id"]][1])
                for r in recs if r["id"] in chosen]
    if subset == "case1":
        rng = np.random.default_rng(SEED + 1)
        pick = set(rng.choice(len(recs), 300, replace=False).tolist())
        return [slim(r, subset) for i, r in enumerate(recs) if i in pick]
    if subset == "equal695":
        rng = np.random.default_rng(SEED + 2)
        pick = set(rng.choice(len(recs), 100, replace=False).tolist())
        return [slim(r, subset) for i, r in enumerate(recs) if i in pick]
    if subset in HRISTOV_LONG:
        # every orbit with period <= 100 (where K <= 256 can say something) and a fixed-seed
        # sample of the longer ones (the machine was too loaded to run all of them)
        rng = np.random.default_rng(SEED + 3 + list(HRISTOV_LONG).index(subset))
        long_idx = [i for i, r in enumerate(recs) if r["period"] > 100.0]
        pick = set(rng.choice(long_idx, min(HRISTOV_LONG[subset], len(long_idx)), replace=False).tolist())
        return [slim(r, subset) for i, r in enumerate(recs) if r["period"] <= 100.0 or i in pick]
    return [slim(r, subset) for r in recs]


def reference(rec):
    """Label by the monodromy route in double precision at two integrator tolerances
    (rfi.labels.label_record, rung 0)."""
    lab = labels.label_record(rec, max_rung=0)
    if lab.get("verdict") == "error":
        return {"verdict": "error", "error": lab.get("error")}
    hi = lab["runs"][-1]
    return {"verdict": lab["verdict"], "margin": lab["margin"], "margin_err": lab["margin_err"],
            "coeffs": hi["coeffs"], "closure": hi["closure"], "spectral_radius": hi["spectral_radius"],
            "decided_by": lab.get("decided_by", "margin")}


def work(rec):
    """Everything recorded for one orbit: label, descriptors, census of the averaged field, and
    for each clock and each K the exact Floquet result of the K-truncated field."""
    t0 = time.time()
    out = {k: rec.get(k) for k in ("id", "subset", "masses", "period", "relative_rotation", "given_stable",
                                   "word", "stratum", "weight")}
    try:
        dim = rec["dim"]
        s0 = dyn.flatten(rec["q0"], rec["v0"])
        m = [float(x) for x in rec["masses"]]
        T, th = float(rec["period"]), float(rec["relative_rotation"])
        E = dyn.energy(s0, m, dim)
        out["energy"] = E
        out["Lz"] = float(dyn.angular_momentum(s0, m, dim)[2])
        out["T_star"] = T * abs(E) ** 1.5                           # scale-free period, catalogue form
        mm = m[0] * m[1] + m[0] * m[2] + m[1] * m[2]
        out["T_star_mass"] = T * abs(E) ** 1.5 * (sum(m) ** 0.5) / mm ** 1.5   # also mass-scale-free
        out["label"] = reference(rec)
        out["clocks"] = {}
        for p in CLOCKS:
            ck = {}
            try:
                tab = hill.table_auto(s0, m, T, dim, th, p)
                ck.update({"ns": tab.ns, "Ttau": tab.Ttau, "table_err": tab.meta["table_err"],
                           "table_converged": tab.meta["table_converged"], "closure": tab.meta["closure"],
                           "time_closure": tab.meta["time_closure"], "H_path": tab.meta["H_path"],
                           "H_tidal": tab.meta["H_tidal"],
                           "norms": [float(x) for x in tab.norms(64)],
                           "gnorms": [float(abs(tab.gk[k])) for k in range(65)]})
                if p == 0.0:
                    out["rmin"] = tab.meta["rmin_sampled"]
                    out["rmin_hat"] = tab.meta["rmin_sampled"] * abs(E) / mm      # scale-free closest approach
                    out["census"] = hill.averaged_field(tab)
                    out["census"]["G0_eigs_scaled"] = [x * (T / (2 * np.pi)) ** 2 for x in out["census"]["G0_eigs"]]
                elif "rmin" not in out:
                    out["rmin"] = tab.meta["rmin_sampled"]
                    out["rmin_hat"] = tab.meta["rmin_sampled"] * abs(E) / mm
                res = {}
                for K in KLIST + KEXT:
                    r = hill.floquet_ode(tab, K)
                    res[str(K)] = {"c": r["coeffs"], "m": r["margin"], "v": r["verdict"],
                                   "o": bool(r["overflow"]), "ln": r["log_norm"]}
                ck["K"] = res
            except Exception as exc:  # noqa: BLE001
                ck["error"] = repr(exc)[:300]
            out["clocks"][str(p)] = ck
    except Exception as exc:  # noqa: BLE001
        out["error"] = repr(exc)[:300]
    out["seconds"] = time.time() - t0
    return json.loads(json.dumps(out, default=float).replace("NaN", "null").replace("-Infinity", '"-inf"')
                      .replace("Infinity", '"inf"'))
