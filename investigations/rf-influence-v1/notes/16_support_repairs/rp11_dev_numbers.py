"""DEVELOPMENT PHASE (26 December 2026). Support script of notes/16_prefreeze_repairs.md.

A few development values that the protocol quotes for the repaired or added statistics,
recomputed with code written here (numpy only; no function of r3_analyse.py), from the stand-in
tables of experiment 112 (results/112_round3_stats/standins/: DEVELOPMENT orbits). No test orbit
is read; no id is printed.
    .env/bin/python -B notes/16_support_repairs/rp11_dev_numbers.py
"""
import math
import pathlib

import numpy as np
import pandas as pd

ROOT = pathlib.Path(__file__).resolve().parents[2]
SI = ROOT / "results/112_round3_stats/standins"


def rho50(rungs, share):
    if share[0] < 0.5:
        return rungs[0] / 3.0, -1
    for a, b, sa, sb in zip(rungs[:-1], rungs[1:], share[:-1], share[1:]):
        if sa >= 0.5 > sb:
            return math.exp(math.log(a) + (sa - 0.5) / (sa - sb) * (math.log(b) - math.log(a))), 0
    return rungs[-1] * 3.0, 1


def load(name):
    o = pd.read_parquet(SI / f"{name}_orbits.parquet")
    s = pd.read_parquet(SI / f"{name}_shares.parquet")
    o = o[o["in_scope"].astype(bool)].reset_index(drop=True)
    out = []
    for _, r in o.iterrows():
        g = s[s["orbit"] == r["orbit"]].sort_values("rho")
        rungs, share = g["rho"].to_numpy(float), (g["n_regular"] / g["n"]).to_numpy(float)
        v, code = rho50(rungs, share)
        near = np.abs(np.log10(rungs / v)) <= 0.5 + 1e-12
        out.append({"rungs": rungs, "z": share >= 0.5, "near": near, "r50": v, "code": code, "P": float(r["PE"]), "X": float(r["X"]) if "X" in o.columns else math.nan,
                    "band": r["X_band"] if "X_band" in o.columns else None})
    return out


def right(orb, radius):
    return int((((orb["rungs"] <= radius) == orb["z"]) & orb["near"]).sum())


def hw(v):
    return float((np.percentile(v, 84) - np.percentile(v, 16)) / 2)


def cuts(rungs):
    return np.concatenate([[rungs[0] / 2], np.sqrt(rungs[:-1] * rungs[1:]), [rungs[-1] * 2]])


def all_rungs(orbs):
    return np.unique(np.concatenate([o["rungs"] for o in orbs]))


def c0(orbs, weight=False):
    best = -1.0
    for c in cuts(all_rungs(orbs)):
        if weight:
            v = float(np.mean([right(o, c) / o["near"].sum() for o in orbs]))
        else:
            v = sum(right(o, c) for o in orbs) / sum(int(o["near"].sum()) for o in orbs)
        best = max(best, v)
    return best


for name, label in (("D", "R3 (stand-in for D)"), ("H", "hier114 (stand-in for H)"), ("A", "opened family (stand-in for A)"), ("C2", "R4 (stand-in for set C2)"), ("L", "Lagrange (stand-in for L)")):
    orbs = load(name)
    ins = [o for o in orbs if o["code"] == 0 and np.isfinite(o["P"]) and o["P"] > 0]
    x = np.array([math.log10(o["r50"] / o["P"]) for o in ins])
    lr = np.array([math.log10(o["r50"]) for o in ins])
    tot = sum(int(o["near"].sum()) for o in orbs)
    nP = sum(right(o, o["P"]) for o in orbs) / tot
    wP = float(np.mean([right(o, o["P"]) / o["near"].sum() for o in orbs]))
    print(f"{label}: {len(orbs)} in scope; abs(median x) {abs(np.median(x)):.3f}; half width of x {hw(x):.3f}; half width of log10 rho_50 of the same orbits {hw(lr):.3f}; "
          f"ratio {hw(x) / hw(lr):.3f}; near pairs right P {nP:.3f}, C0 {c0(orbs):.3f}, P minus C0 pooled {nP - c0(orbs):+.3f}, every orbit weighted alike {wP - c0(orbs, True):+.3f}")
    if name == "H":
        X = np.array([o["X"] for o in ins])
        b, a = np.polyfit(np.log10(X), lr, 1)
        law = sum(right(o, 10 ** (a + b * math.log10(o["X"]))) for o in orbs) / tot
        band = 0
        for lab in sorted({o["band"] for o in orbs}):
            g = [o for o in orbs if o["band"] == lab]
            band += max(sum(right(o, c) for o in g) for c in cuts(all_rungs(orbs)))
        print(f"    rules that know X, refitted on the outcomes: power law {law:.3f} (b = {b:+.2f}), one radius per band {band / tot:.3f}, C0 {c0(orbs):.3f}, P {nP:.3f} ({tot} near pairs)")
