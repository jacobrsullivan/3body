"""Shared pieces of the label audit (experiment 010).

- audit_set(): the records audited, with fixed seeds for the two sampled subsets.
- published_reference(rec): stability indices and signed margin computed with mpmath from the
  multipliers / stability angles PUBLISHED by the Sofia group (an audit reference, not a label).
- latest_state(subset): the most advanced labeller output per record from the stage files.

Data tiers used: hristov stab971 (validation), euler12431 (validation; 408 records), and the
development subsets fig8sat821, chor462, chor164_triv259, chor164_nontriv, sym4860_euler.
No lock-box subset is touched.
"""
from __future__ import annotations

import json
import pathlib
import sys

import mpmath as mp
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))

from rfi import catalog  # noqa: E402

OUT = ROOT / "results" / "010_label_audit"
RUNS = OUT / "runs"
SEED = 20261224
SUBSETS = ("stab971", "fig8sat821", "chor462", "chor164_triv259", "chor164_nontriv",
           "euler12431", "sym4860_euler")
SAMPLE = {"euler12431": 400, "sym4860_euler": 200}
SLIM = ("id", "source", "subset", "dim", "masses", "q0", "v0", "period", "relative_rotation",
        "ic_strings", "tier")
REF_DPS = 60


def audit_records(subset):
    """Records of one audited subset (all of them, or the fixed-seed sample)."""
    recs = catalog.load("hristov", subset)
    if subset in SAMPLE:
        rng = np.random.default_rng(SEED)
        pick = set(int(i) for i in rng.choice(len(recs), SAMPLE[subset], replace=False))
        if subset == "euler12431":
            pick |= {i for i, r in enumerate(recs) if r["given"].get("in_100_stable")}
        recs = [recs[i] for i in sorted(pick)]
    return recs


def slim(rec):
    return {k: rec[k] for k in SLIM if k in rec}


# ------------------------------------------------------------------------------------------------
# published reference
# ------------------------------------------------------------------------------------------------
def _pair_up(lams):
    """Split four multipliers into two reciprocal pairs (lambda, 1/lambda)."""
    rest = list(lams)
    pairs = []
    while rest:
        a = rest.pop(0)
        j = min(range(len(rest)), key=lambda k: abs(a * rest[k] - 1))
        pairs.append((a, rest.pop(j)))
    return pairs


def _index_from_pair(a, b, digits):
    """(rho, gap = 2 - |rho|, relative uncertainty of the gap, kind) for one reciprocal pair
    printed with `digits` significant digits. Elliptic pairs use the angle from atan2 so that a
    pair close to +1 or -1 keeps the relative accuracy of its printed imaginary part."""
    eps = mp.mpf(10) ** (-digits)
    big = a if abs(a) >= abs(b) else b
    if mp.im(big) != 0 and abs(abs(big) - 1) < mp.mpf(10) ** (-(digits - 3)):
        th = mp.atan2(abs(mp.im(big)), mp.re(big))          # in (0, pi)
        rho = 2 * mp.cos(th)
        gap = 4 * mp.sin(th / 2) ** 2 if mp.re(big) >= 0 else 4 * mp.cos(th / 2) ** 2
        return rho, gap, 4 * eps, "E", th / (2 * mp.pi)
    if mp.im(big) == 0:
        rho = big + 1 / big
        mod = abs(big)
        gap = -(mod - 1) ** 2 / mod
        rel = 2 * eps * mod / abs(mod - 1) if mod != 1 else mp.inf
        return rho, gap, rel, "H" if big > 0 else "I", None
    rho = big + 1 / big                                       # complex quadruplet
    return rho, 2 - abs(rho), 2 * eps, "C", None


def published_reference(rec, use_special_pairs=True):
    """Reference from the published numbers of ONE record. Returns None when the source gives
    neither multipliers nor angles for it. Sources, in this order: the four multipliers
    (stab971, chor164_*, euler12431, sym4860); the two stability angles (stab971, and the stable
    rows of fig8sat821 and chor462); for the hyperbolic-elliptic members of the "special pairs"
    of fig8sat821 and chor462 the published angle of the elliptic pair and the published real
    multiplier of the other pair (skipped with use_special_pairs=False).
    Keys: origin, digits, rho (list of [re, im] strings),
    gaps, margin (float), margin_str, margin_rel_unc (relative uncertainty implied by the printed
    digits), kinds (E/H/I/C per pair), stable (margin > 0), angles (turns, strings; elliptic pairs),
    lam_max (float)."""
    g = rec["given"]
    with mp.workdps(REF_DPS):
        entries = []      # (rho, gap, rel, kind, angle)
        if g.get("eigenvalues"):
            digits = int(g.get("eigenvalues_digits", 20))
            lams = [mp.mpc(mp.mpf(re), mp.mpf(im)) for re, im in g["eigenvalues"]]
            lams = [mp.re(z) if mp.im(z) == 0 else z for z in lams]
            for a, b in _pair_up(lams):
                entries.append(_index_from_pair(a, b, digits))
            origin = "eigenvalues"
            lam_max = max(abs(z) for z in lams)
            angles_pub = g.get("stability_angles")
            if angles_pub:
                # stab971: the 40-digit angles are the better source for elliptic pairs
                ent2 = []
                for w in angles_pub:
                    th = 2 * mp.pi * mp.mpf(w)
                    ent2.append((2 * mp.cos(th), 4 * mp.sin(th / 2) ** 2 if mp.cos(th) >= 0
                                 else 4 * mp.cos(th / 2) ** 2, 4 * mp.mpf(10) ** (-digits), "E", mp.mpf(w)))
                if all(e[3] == "E" for e in entries) and len(ent2) == len(entries):
                    entries = ent2
                    origin = "angles"
        elif g.get("stability_angles"):
            digits = 30
            for w in g["stability_angles"]:
                th = 2 * mp.pi * mp.mpf(w)
                entries.append((2 * mp.cos(th), 4 * mp.sin(th / 2) ** 2 if mp.cos(th) >= 0
                                else 4 * mp.cos(th / 2) ** 2, 4 * mp.mpf(10) ** (-digits), "E", mp.mpf(w)))
            origin = "angles"
            lam_max = mp.mpf(1)
        elif (use_special_pairs and (g.get("special_pair") or {}).get("second_value_kind", "").startswith("hyperbolic")):
            sp = g["special_pair"]
            digits = 30
            th = 2 * mp.pi * mp.mpf(sp["nu1"])
            entries.append((2 * mp.cos(th), 4 * mp.sin(th / 2) ** 2 if mp.cos(th) >= 0
                            else 4 * mp.cos(th / 2) ** 2, 4 * mp.mpf(10) ** (-digits), "E", mp.mpf(sp["nu1"])))
            lam = mp.mpf(sp["second_value"])
            entries.append(_index_from_pair(lam, 1 / lam, digits))
            origin = "special pair (angle and real multiplier)"
            lam_max = lam
        else:
            return None
        kinds = [e[3] for e in entries]
        if "C" in kinds:
            rho_c = entries[0][0]
            margin = min(2 - abs(rho_c), -2 * abs(mp.im(rho_c)))
            rel = entries[0][2]
        else:
            rr = [mp.re(e[0]) for e in entries]
            cands = [(e[1], e[2]) for e in entries]
            if len(rr) == 2:
                d = abs(rr[0] - rr[1])
                d_rel = mp.mpf(10) ** (-digits) * (abs(rr[0]) + abs(rr[1])) / d if d != 0 else mp.inf
                cands.append((d, d_rel))
            margin, rel = min(cands, key=lambda t: t[0])
        return {
            "origin": origin, "digits": digits, "kinds": "".join(sorted(kinds)),
            "rho": [[mp.nstr(mp.re(e[0]), 45), mp.nstr(mp.im(e[0]), 45)] for e in entries],
            "gaps": [float(e[1]) for e in entries],
            "margin": float(margin), "margin_str": mp.nstr(margin, 45),
            "margin_rel_unc": float(min(rel, mp.mpf("1e300"))),
            "stable": bool(margin > 0),
            "angles": [mp.nstr(e[4], 45) for e in entries if e[4] is not None],
            "lam_max": float(min(lam_max, mp.mpf("1e300"))),
        }


# ------------------------------------------------------------------------------------------------
# stage files
# ------------------------------------------------------------------------------------------------
def double_runs(st):
    """The double-precision runs of a labeller result (rung 0); the last one carries the margin."""
    return [r for r in st.get("runs", []) if r.get("prec") == 0]


def pair_diff_double(st):
    """Largest pairwise difference of the rung-0 margins (None if a run failed)."""
    d = double_runs(st)
    if len(d) < 2 or not all(r.get("ok", True) for r in d):
        return None
    m = [r["margin"] for r in d]
    return max(m) - min(m)


def stage_file(subset, rung, tag=""):
    """Stage file of one subset and rung. A tag gives a separate file (two jobs must not append
    to the same file at the same time); latest_state reads all tags."""
    return RUNS / (f"{subset}.rung{rung}.{tag}.jsonl" if tag else f"{subset}.rung{rung}.jsonl")


def latest_state(subset, upto=99):
    """id -> most advanced labeller output found in the stage files of a subset (all tags)."""
    state = {}
    for rung in range(0, upto + 1):
        files = sorted(RUNS.glob(f"{subset}.rung{rung}.jsonl")) + sorted(RUNS.glob(f"{subset}.rung{rung}.*.jsonl"))
        for f in files:
            for line in f.read_text().splitlines():
                if not line.strip():
                    continue
                try:
                    r = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if r.get("verdict") == "error" and r["id"] in state:
                    continue
                state[r["id"]] = r
    return state
