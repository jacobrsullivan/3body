"""DEVELOPMENT PHASE (26 December 2026). Support script of notes/16_prefreeze_repairs.md.

Every pattern of the seven verdicts that r3_analyse.conclude() can be given (A, A orbit-level, D,
C2, L, H each "met" / "not met" / "uninformative"; U also "level only": 3^6 x 4 = 2,916), the
pattern name it returns, and a search for patterns whose fixed sentence says more than the
verdicts support. Reads no data and no orbit. Run from the campaign folder:
    .env/bin/python -B notes/16_support_repairs/rp03_conclusion_patterns.py
"""
import collections
import itertools
import pathlib
import sys

sys.dont_write_bytecode = True
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments" / "110_round3_test"))
import r3_analyse as AN  # noqa: E402

V3 = ("met", "not met", "uninformative")
VU = ("met", "level only", "not met", "uninformative")
KEYS = AN.CONCLUSION_SETS
count = collections.Counter()
flag = collections.defaultdict(list)
for combo in itertools.product(V3, V3, V3, V3, V3, V3, VU):
    v = dict(zip(KEYS, combo))
    c = AN.conclude(v)
    p = c["pattern"]
    count[p] += 1
    met = {k for k in KEYS if v[k] == "met"}
    unin = {k for k in KEYS if v[k] == "uninformative"}
    # 1. "catalogue families only" ends "... supported ... for the three families ... from the catalogue ..., and not beyond them"
    if p == "catalogue families only":
        if "L" in met or "H" in met:
            flag["catalogue families only, although L or H met its registered bars"].append(combo)
        if v["U"] == "level only":
            flag["catalogue families only, although U is 'level only' (bar U1 met)"].append(combo)
        if not ({"L", "H", "U"} - unin - {k for k in ("L", "H", "U") if v[k] == "not met"}) and ({"L", "H", "U"} & unin):
            flag["catalogue families only, with a generated set uninformative and none met (wording 'not beyond them' rests partly on silence)"].append(combo)
    # 2. "none": "On none of the six sets did the rule meet its registered bars"
    if p == "none" and (met or unin or v["U"] == "level only"):
        flag["none, although a verdict is not 'not met'"].append(combo)
    # 3. "all sets" / "seen families only": every verdict they name must be "met"
    if p == "all sets" and len(met) != 7:
        flag["all sets, although a verdict is not 'met'"].append(combo)
    if p == "seen families only" and not {"A", "A-orbit", "D", "C2", "L", "H"} <= met:
        flag["seen families only, although a seen set is not 'met'"].append(combo)
    # 4. "incomplete" is for a missing report or six silent sets
    if p == "incomplete" and len(unin) != 7:
        flag["incomplete, although a set gave a verdict"].append(combo)
print("patterns of the seven verdicts:", sum(count.values()))
for p, n in sorted(count.items(), key=lambda t: -t[1]):
    print(f"  {p:26s} {n:5d}")
print()
for what, combos in flag.items():
    print(f"FLAG ({len(combos)} patterns): {what}")
    for combo in combos[:6]:
        print("    " + "; ".join(f"{k}: {x}" for k, x in zip(KEYS, combo)))
    if len(combos) > 6:
        print(f"    ... and {len(combos) - 6} more")
print()
ex = dict(zip(KEYS, ("met", "met", "met", "met", "not met", "met", "level only")))
print("example (L not met, H met, U level only):")
print("  " + AN.conclude(ex)["pattern"] + ": " + AN.conclude(ex)["sentence"])
ex = dict(zip(KEYS, ("met", "met", "met", "met", "met", "not met", "not met")))
print("example (L met, H not met, U not met):")
print("  " + AN.conclude(ex)["pattern"] + ": " + AN.conclude(ex)["sentence"])
# a missing report
ex = dict(zip(KEYS, ("met",) * 7)); ex.pop("U")
print("example (report of U missing):", AN.conclude(ex)["pattern"])
