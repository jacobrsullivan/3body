"""DEVELOPMENT PHASE check (label prefreeze-confirm): made-up inputs only, no orbit."""
import sys, itertools, importlib.util, pathlib
from fractions import Fraction
sys.dont_write_bytecode = True
import numpy as np
ROOT = pathlib.Path("/Users/bob/Developer/3body/wp1-wp4-demo-v1/investigations/rf-influence-v1")
S = pathlib.Path("/private/tmp/claude-501/s/728465154207/scratchpad/prefreeze-confirm")
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); sys.modules[name] = m; spec.loader.exec_module(m); return m
NEW = load("r3_analyse_new", ROOT / "experiments/110_round3_test/r3_analyse.py")
OLD = load("r3_analyse_old", S / "oldcode/r3_analyse_old.py")
print("versions:", NEW.VERSION, "|", OLD.VERSION)
# ---- registered numbers unchanged between snapshot and now
for name in ("SEED", "N_BOOT", "N_PERM", "MAX_SHARE_OUTSIDE_LADDER", "MAX_SHARE_TECHNICAL", "MAX_SHARE_NO_RADIUS", "MIN_NEIGHBOURS_SHARE", "NEIGHBOURS_PER_RUNG", "NEAR_HALF_DECADE", "CELLS_PER_SIDE", "PRIMARY", "SINGLE", "COMPARATOR"):
    a, b = getattr(OLD, name, "absent"), getattr(NEW, name, "absent")
    print(f"  {name}: old {a!r} new {b!r} equal {a == b}")
import json
print("REGISTERED designs equal (old vs new):", json.dumps(OLD.REGISTERED, sort_keys=True, default=str) == json.dumps(NEW.REGISTERED, sort_keys=True, default=str))
bars_new = {s: [(b["id"], b["statistic"], b["op"], b["value"]) for b in d.get("bars", [])] for s, d in NEW.REGISTERED.items()}
print("bars:", sum(len(v) for v in bars_new.values()), bars_new)
# ---- R1: all combinations of verdicts
vals = {k: ["met", "not met", "uninformative"] + (["level only"] if k == "U" else []) for k in NEW.CONCLUSION_SETS}
combos = [dict(zip(NEW.CONCLUSION_SETS, c)) for c in itertools.product(*[vals[k] for k in NEW.CONCLUSION_SETS])]
import collections
pn = collections.Counter(NEW.conclude(v)["pattern"] for v in combos); po = collections.Counter(OLD.conclude(v)["pattern"] for v in combos)
print("combinations:", len(combos)); print("patterns new:", dict(pn)); print("patterns old:", dict(po))
old_cat = [v for v in combos if OLD.conclude(v)["pattern"] == "catalogue families only"]
a = sum(1 for v in old_cat if "met" in (v["L"], v["H"]) or v["U"] == "level only")
b = sum(1 for v in old_cat if "met" in (v["L"], v["H"]) or v["U"] in ("level only", "uninformative"))
c = sum(1 for v in old_cat if NEW.conclude(v)["pattern"] != "catalogue families only")
print(f"old 'catalogue families only': {len(old_cat)}; with L or H met or U level only: {a}; with L or H met or U level only or U uninformative: {b}; moved to another pattern now: {c}", collections.Counter(NEW.conclude(v)["pattern"] for v in old_cat))
moved = [(OLD.conclude(v)["pattern"], NEW.conclude(v)["pattern"]) for v in combos if OLD.conclude(v)["pattern"] != NEW.conclude(v)["pattern"]]
print("pattern changes old -> new:", collections.Counter(moved))
only = [v for v in combos if NEW.conclude(v)["pattern"] == "catalogue families only"]
print("the one remaining combination:", only)
for pat in ("all sets", "seen families only", "catalogue families only", "none"):
    v = next(v for v in combos if NEW.conclude(v)["pattern"] == pat)
    t = NEW.conclude(v)["sentence"]
    print(f"  [{pat}] 'at least half' {('at least half of a cloud of neighbours' in t)}; braces left {('{' in t)}")
# ---- F2: exact ties through the Scorer, old against new against exact fractions
rng = np.random.default_rng(20261226)
ties = {0.10: [0, 0, 0], 0.03: [0, 0, 0]}     # ties found, old says met, new says met
mism_new, n_cases, maxdiff = 0, 0, 0.0
rungs = 10.0 ** (-3 + 0.25 * np.arange(7))
for it in range(6000):
    n_orb = int(rng.integers(8, 60))
    share = rng.integers(0, 33, size=(n_orb, 7)) / 32.0
    share = np.sort(share, axis=1)[:, ::-1] if it % 2 else share
    scope = rng.random(n_orb) < 0.85
    E_new, E_old = NEW.Engine(rungs, share), OLD.Engine(rungs, share)
    if not (E_new.n_near * scope).sum():
        continue
    p = E_new.rho50 * 10 ** rng.normal(0, 0.4, n_orb)
    Sn, So = NEW.Scorer(E_new, {NEW.PRIMARY: p}, scope), OLD.Scorer(E_old, {OLD.PRIMARY: p}, scope)
    W = np.vstack([np.ones(n_orb)] + [rng.integers(0, 4, n_orb).astype(float) for _ in range(6)])
    sn, so = Sn.bar_statistics(W), So.bar_statistics(W)
    for b in range(W.shape[0]):
        n = float((W[b] * scope) @ E_new.n_near)
        if n == 0: continue
        rp = float((W[b] * scope) @ Sn.k[NEW.PRIMARY]); rc = float(((W[b] * scope) @ E_new.kcut).max())
        assert rp == int(rp) and rc == int(rc) and n == int(n)
        exact = Fraction(int(rp) - int(rc), int(n))
        n_cases += 1
        maxdiff = max(maxdiff, abs(float(sn["diff_P_C0"][b]) - float(so["diff_P_C0"][b])))
        for bar, frac in ((0.10, Fraction(1, 10)), (0.03, Fraction(3, 100))):
            m_new, m_old, m_exact = NEW._met(sn["diff_P_C0"][b], ">=", bar), OLD._met(so["diff_P_C0"][b], ">=", bar), exact >= frac
            if m_new != m_exact: mism_new += 1
            if exact == frac:
                ties[bar][0] += 1; ties[bar][1] += int(m_old); ties[bar][2] += int(m_new)
        # every other bar statistic must be the same bits in old and new
        for k in sn:
            if k != "diff_P_C0":
                x, y = sn[k][b], so[k][b]
                assert (np.isnan(x) and np.isnan(y)) or x == y, k
print(f"F2: {n_cases} made-up weight vectors; new verdict differs from exact fractions in {mism_new} cases; largest |new - old| of diff_P_C0 {maxdiff:.3g}; every other bar statistic identical bit for bit")
for bar, (t, o, n_) in ties.items():
    print(f"  exact ties of the bar {bar}: {t}; counted as met by the old code {o}, by the new code {n_}")
print("the case of the finding (12, 2, 100): old formula", 12 / 100 - 2 / 100 >= 0.10, "new formula", (12 - 2) / 100 >= 0.10)
