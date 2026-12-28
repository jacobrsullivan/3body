"""Round 4, before the freeze: the fixed reading "one radius fitted on all development families".

STATUS: written on 27 December 2026 by an AI research agent (task label `one-radius`) for the
coordinator, as LOGBOOK.md entry 33, decision 6, asks: "A second agent forms it with a script of
its own before it is entered; script and output go on the manifest." Not reviewed by a
mathematician or a statistician. It becomes binding when the round-4 freeze manifest lists its
checksum and that of its output. It has no verdict and decides no bar.

What it forms. PREPILOT_LOCK_ROUND4.md, section 5 (4.6): "One radius fitted on all development
families: the single radius with the most near pairs right over the 855 in-scope development
orbits, fixed on the manifest. It says what 'size only' is worth." The lock does not say how the
single radius is searched. Entry 33, decision 6, fixes it: "the C0 construction of the lock on
the union of the rungs of all development ladders". The definitions, each quoted from the lock
(this script checks that the three sentences stand in the lock file letter for letter):

    near pair, right   "A near pair is an (orbit, rung) pair with abs(log10(rung / rho_50)) at
                       most 0.5 (the script allows 1e-12 on the 0.5); a censored radius enters
                       with its coded value. A rule is right on a near pair when 'rung at most
                       the predicted radius' and 'share at least 1/2' are both true or both
                       false."   (rho_50 is the measured radius of an orbit; a rung is one
                       measured distance; the share of a rung is the number of its regular
                       neighbours divided by the number sampled)
    C0                 "With the rungs r_1 < ... < r_n the cuts are r_1 / 2, the geometric means
                       of consecutive rungs, and 2 r_n; C0 is the cut with the most near pairs
                       right over the deciding orbits, the smallest such cut on a tie."

Readings taken here, where the two texts leave a choice (each is stated in the output file):
    1. The rungs r_1 < ... < r_n are the distinct rung values of all 855 orbits (38 values; the
       thirteen development sets were measured on ladders that differ, and some values of
       different ladders lie close together, for example 0.0178 and 0.018).
    2. The near pairs of an orbit are formed on the rungs on which that orbit was measured, with
       the rho_50 stored for it.
    3. "The deciding orbits" are all 855 in-scope development orbits.
    4. The share is the one stored with the orbit, at the number of periods stored with it.

Data. The 855 in-scope development orbits of rounds 1 to 3, through the development loader of
experiment 132 (experiments/132_round4_rule/r4_dev.py, `all_records`), which reads the stored
orbit tables and share curves. Every file that the loader opens is recorded by an audit hook and
listed in the output with its SHA-256. The rows are compared with
results/132_round4_rule/dev_per_orbit.csv (key, set, family, rho_50, code). No neighbour is
integrated, no predicted radius of a form is computed, no orbit of a round-4 test family and no
sealed file is read; the script refuses to write if a file with such a path was opened.

Three counts, which must agree in every cut and in every count or nothing is written:
    A  with experiments/137_round4_test/r4_stats.py (near_pairs, c0_cuts, c0_table, c0_cut,
       pairs_right), every orbit entered on the union ladder with "not a near pair" at the rungs
       it was not measured on;
    B  with the functions `own_*` below, which use the Python standard library only (no numpy,
       no pipeline module), read the share on whole numbers and work orbit by orbit;
    C  with `best_cut` of experiments/132_round4_rule/r4_stats.py (the scout's statistics).
Before the development orbits are counted, counts A and B are both made on a made-up table of two
orbits whose answer was worked by hand (`MADE_UP`: a pair exactly at the limit 0.5, a radius
below the ladder, three cuts with the same count), and must give that answer.

Run, from the campaign folder, with RFI_UNSEAL_LOCKBOX not set (one command; a few seconds):

    PYTHONDONTWRITEBYTECODE=1 .env/bin/python -B experiments/139_round4_freeze/one_radius.py

It writes results/139_round4_freeze/one_radius.json. The file holds no date and no machine path,
so that a second run writes the same bytes. `--out PATH` writes to another place; `--check`
writes nothing and compares what it would write with the file that exists (exit status 1 if they
differ).
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import importlib.util
import json
import math
import os
import pathlib
import sys

os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
sys.dont_write_bytecode = True
if os.environ.get("RFI_UNSEAL_LOCKBOX"):
    raise SystemExit("REFUSED: RFI_UNSEAL_LOCKBOX is set. Nothing was read.")

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "results" / "139_round4_freeze" / "one_radius.json"
LOADER_DIR = ROOT / "experiments" / "132_round4_rule"
LOADER = LOADER_DIR / "r4_dev.py"
STATS_PIPELINE = ROOT / "experiments" / "137_round4_test" / "r4_stats.py"
STATS_SCOUT = LOADER_DIR / "r4_stats.py"
DEV_TABLE = ROOT / "results" / "132_round4_rule" / "dev_per_orbit.csv"
LOCK = ROOT / "PREPILOT_LOCK_ROUND4.md"
COMMAND = "PYTHONDONTWRITEBYTECODE=1 .env/bin/python -B experiments/139_round4_freeze/one_radius.py"

# the thirteen development sets and their numbers of in-scope orbits (docstring of r4_dev.py)
EXPECTED_SETS = {"A": 128, "D": 96, "C2": 96, "L": 64, "H": 64, "U": 64, "devA": 117, "devD": 26, "devC2": 42,
                 "devC2p": 13, "devR2b": 37, "devL": 55, "devH": 53}
N_ORBITS = 855

LOCK_NEAR = ('A near pair is an (orbit, rung) pair with abs(log10(rung / rho_50)) at most 0.5 (the script allows 1e-12 '
             'on the 0.5); a censored radius enters with its coded value. A rule is right on a near pair when "rung at '
             'most the predicted radius" and "share at least 1/2" are both true or both false.')
LOCK_C0 = ("With the rungs r_1 < ... < r_n the cuts are r_1 / 2, the geometric means of consecutive rungs, and 2 r_n; "
           "C0 is the cut with the most near pairs right over the deciding orbits, the smallest such cut on a tie.")
LOCK_READING = ('**One radius fitted on all development families:** the single radius with the most near pairs right '
                'over the 855 in-scope development orbits, fixed on the manifest. It says what "size only" is worth.')

# a path with one of these parts belongs to a round-4 test family, to a test run or to sealed data
FORBIDDEN_PARTS = ("sealed", "131_round4_families", "133_round4_pilot", "138_round4_pilot_runs", "test_run_round4")
FORBIDDEN_PIECES = ("137_round4_test/test_run", "r4n1", "r4n2", "r4n3", "r4k", "r4u4")

_OPENED: list[str] = []
_RECORD = [False]


def _hook(event, args):
    if _RECORD[0] and event == "open" and args and isinstance(args[0], (str, bytes, os.PathLike)):
        _OPENED.append(os.fsdecode(args[0]))


sys.addaudithook(_hook)


def fail(text):
    raise SystemExit("one_radius.py: STOPPED, nothing written. " + text)


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for block in iter(lambda: fh.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def load_by_path(name, path):
    """A module from one named file, under a name of its own (two files are called r4_stats.py)."""
    spec = importlib.util.spec_from_file_location(name, str(path))
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return mod


# ---------------------------------------------------------------------------------------------
# count B: code of this script, standard library only
# ---------------------------------------------------------------------------------------------
OWN_HALF_WIDTH = 0.5
OWN_TOLERANCE = 1e-12


def own_rho50(rungs, n, n_regular):
    """Lock section 3.4: the lowest pair of consecutive rungs (a, b) with a share of at least 1/2
    at a and below 1/2 at b gives exp(log a + t (log b - log a)), t = (share(a) - 1/2) /
    (share(a) - share(b)), code 0; a share below 1/2 at the smallest rung: smallest rung / 3, code
    -1; a share that never falls through 1/2: largest rung x 3, code +1. Used as a check of the
    stored radius only."""
    share = [k / m for k, m in zip(n_regular, n)]
    if 2 * n_regular[0] < n[0]:
        return rungs[0] / 3.0, -1
    for i in range(len(rungs) - 1):
        if 2 * n_regular[i] >= n[i] and 2 * n_regular[i + 1] < n[i + 1]:
            t = (share[i] - 0.5) / (share[i] - share[i + 1])
            return math.exp(math.log(rungs[i]) + t * (math.log(rungs[i + 1]) - math.log(rungs[i]))), 0
    return rungs[-1] * 3.0, 1


def own_near_pairs(orbit):
    """[(rung, yes, distance)] of the near pairs of one orbit: yes is "share at least 1/2", read
    on whole numbers; distance is abs(log10(rung / rho_50))."""
    out = []
    for r, m, k in zip(orbit["rungs"], orbit["n"], orbit["n_regular"]):
        d = abs(math.log10(r / orbit["rho50"]))
        if d <= OWN_HALF_WIDTH + OWN_TOLERANCE:
            out.append((r, 2 * k >= m, d))
    return out


def own_union(orbits):
    return sorted({r for o in orbits for r in o["rungs"]})


def own_cuts(union):
    return [union[0] / 2.0] + [math.sqrt(a * b) for a, b in zip(union[:-1], union[1:])] + [union[-1] * 2.0]


def own_right(pairs, radius):
    """Near pairs of one orbit on which the radius is right: "rung at most the predicted radius"
    and "share at least 1/2" both true or both false."""
    return sum(1 for r, yes, _ in pairs if (r <= radius) == yes)


def own_count(orbits):
    union = own_union(orbits)
    cuts = own_cuts(union)
    pairs = [own_near_pairs(o) for o in orbits]
    totals = [sum(own_right(p, c) for p in pairs) for c in cuts]
    best = max(totals)
    index = totals.index(best)                 # the first index with the highest count: the smallest such cut
    return {"union": union, "cuts": cuts, "totals": totals, "index": index, "cut": cuts[index], "right": best,
            "near": sum(len(p) for p in pairs), "pairs": pairs}


# ---------------------------------------------------------------------------------------------
# count A: the statistics of the test pipeline (experiments/137_round4_test/r4_stats.py)
# ---------------------------------------------------------------------------------------------
def pipeline_count(S, orbits):
    """C0 of the lock with the pipeline's functions: every orbit is entered on the union ladder,
    with "not a near pair" at the rungs it was not measured on; then the chosen cut is counted
    again orbit by orbit, on the ladder of each orbit, with `pairs_right`."""
    import numpy as np
    union = np.unique(np.concatenate([np.asarray(o["rungs"], float) for o in orbits]))
    yes = np.zeros((len(orbits), len(union)), bool)
    near = np.zeros((len(orbits), len(union)), bool)
    where = []
    for i, o in enumerate(orbits):
        rungs = np.asarray(o["rungs"], float)
        idx = np.searchsorted(union, rungs)
        if not (union[idx] == rungs).all():
            fail("a rung of %s is not on the union ladder." % o["key"])
        share = np.asarray(o["n_regular"], float) / np.asarray(o["n"], float)
        yes[i, idx] = share >= S.LEVEL
        near[i, idx] = S.near_pairs(rungs, o["rho50"])
        v, c = S.rho50_coded(rungs, share)
        if c != o["code"] or abs(v / o["rho50"] - 1.0) > 1e-12:
            fail("r4_stats.rho50_coded and the stored radius differ on %s." % o["key"])
        where.append((rungs, idx))
    res = S.c0_cut(union, yes, near)
    right_own_ladder = sum(int(S.pairs_right(rungs, yes[i, idx][None, :], near[i, idx][None, :], [res["cut"]])[0])
                           for i, (rungs, idx) in enumerate(where))
    return {"union": [float(x) for x in union], "cuts": [float(c) for c in S.c0_cuts(union)],
            "totals": [int(x) for x in S.c0_table(union, yes, near).sum(axis=0)], "index": int(res["index"]),
            "cut": float(res["cut"]), "right": int(res["right"]), "near": int(near.sum()),
            "right_own_ladder": right_own_ladder}


# A made-up table with a hand answer (no orbit of any family). Orbit m1: shares 1, 1, 0 on the rungs
# 0.01, 0.1, 1: the share falls through 1/2 between 0.1 and 1 with t = 1/2, so rho_50 = sqrt(0.1);
# the rungs 0.1 and 1 lie exactly 0.5 decades from it (near pairs within the allowed 1e-12), 0.01
# lies 1.5 decades away. Orbit m2: shares 0, 0 on the rungs 0.1, 1: rho_50 = 0.1 / 3, code -1; the
# rung 0.1 is a near pair (log10 3 = 0.477), the rung 1 is not. Cuts 0.005, sqrt(0.001), sqrt(0.1),
# 2. Pairs right: m1 gives 1, 1, 2, 1 and m2 gives 1, 1, 0, 0: totals 2, 2, 2, 1. Three cuts have
# the highest count; the smallest, 0.005, is C0. 3 near pairs.
MADE_UP = [
    {"key": "m1", "rungs": [0.01, 0.1, 1.0], "n": [4, 4, 4], "n_regular": [4, 4, 0], "rho50": math.sqrt(0.1), "code": 0},
    {"key": "m2", "rungs": [0.1, 1.0], "n": [4, 4], "n_regular": [0, 0], "rho50": 0.1 / 3.0, "code": -1},
]
MADE_UP_ANSWER = {"totals": [2, 2, 2, 1], "index": 0, "cut": 0.005, "right": 2, "near": 3}


def made_up_check(S):
    for o in MADE_UP:
        v, c = own_rho50(o["rungs"], o["n"], o["n_regular"])
        if c != o["code"] or abs(v / o["rho50"] - 1.0) > 1e-15:
            fail("made-up table: own_rho50 gives %r, code %d for %s." % (v, c, o["key"]))
    for name, got in (("B", own_count(MADE_UP)), ("A", pipeline_count(S, MADE_UP))):
        for k, want in MADE_UP_ANSWER.items():
            if got[k] != want:
                fail("made-up table, count %s: %s is %r, the hand answer is %r." % (name, k, got[k], want))
    return "counts A and B give the hand answer on the made-up table of two orbits (totals %r, C0 %r, %d near pairs)" % (
        MADE_UP_ANSWER["totals"], MADE_UP_ANSWER["cut"], MADE_UP_ANSWER["near"])


# ---------------------------------------------------------------------------------------------
def load_records():
    """The 855 records of the development loader of experiment 132, and the files it opened."""
    if str(LOADER_DIR) not in sys.path:
        sys.path.insert(0, str(LOADER_DIR))
    _RECORD[0] = True
    try:
        import r4_dev as D                     # noqa: E402  (inserts its own folders in sys.path)
        recs = D.all_records()
    finally:
        _RECORD[0] = False
    return D, recs


def opened_files():
    """(data files, code files) under the campaign folder that the loader opened, as relative
    paths; the Python environment and bytecode folders are left out. Stops on a forbidden path."""
    data, code = set(), set()
    for raw in _OPENED:
        p = pathlib.Path(raw)
        if not p.is_absolute():
            p = pathlib.Path.cwd() / p
        try:
            p = p.resolve()
            rel = p.relative_to(ROOT)
        except (OSError, ValueError):
            continue
        text = rel.as_posix()
        if any(part in FORBIDDEN_PARTS for part in rel.parts) or any(piece in text for piece in FORBIDDEN_PIECES):
            fail("the loader opened %s, which this script must not read." % text)
        if rel.parts[0] in (".env", "env") or "__pycache__" in rel.parts or not p.is_file():
            continue
        (code if p.suffix == ".py" else data).add(text)
    return sorted(data), sorted(code)


def build():
    lock_text = LOCK.read_text()
    for name, sentence in (("near pair", LOCK_NEAR), ("C0", LOCK_C0), ("the reading", LOCK_READING)):
        if lock_text.count(sentence) != 1:
            fail("the sentence of the lock on %s does not stand once in %s." % (name, LOCK.name))

    D, recs = load_records()
    data_files, code_files = opened_files()

    # ---- the records ----------------------------------------------------------------------
    if len(recs) != N_ORBITS:
        fail("the loader gave %d orbits, not %d." % (len(recs), N_ORBITS))
    per_set = {}
    for r in recs:
        per_set[r["set"]] = per_set.get(r["set"], 0) + 1
    if per_set != EXPECTED_SETS:
        fail("orbits per set are %r, expected %r." % (per_set, EXPECTED_SETS))
    with open(DEV_TABLE, newline="") as fh:
        table = list(csv.DictReader(fh))
    if [t["key"] for t in table] != [r["key"] for r in recs]:
        fail("the keys of dev_per_orbit.csv are not those of the loader, in order.")
    for t, r in zip(table, recs):
        if t["set"] != r["set"] or t["family"] != r["family"] or float(t["rho50"]) != r["rho50"] or int(t["code"]) != r["code"]:
            fail("dev_per_orbit.csv and the loader differ on %s." % r["key"])

    orbits = []
    for r in recs:
        o = {"key": r["key"], "set": r["set"], "rho50": float(r["rho50"]), "code": int(r["code"]),
             "rungs": [float(x) for x in r["rungs"]], "n": [int(x) for x in r["n"]],
             "n_regular": [int(x) for x in r["n_regular"]], "n_periods": int(r["n_periods"])}
        if not o["rungs"] or len(o["rungs"]) != len(o["n"]) or len(o["rungs"]) != len(o["n_regular"]):
            fail("orbit %s has no share curve or one of unequal lengths." % o["key"])
        if any(a >= b for a, b in zip(o["rungs"][:-1], o["rungs"][1:])) or min(o["n"]) <= 0:
            fail("orbit %s: rungs not increasing, or a rung without neighbours." % o["key"])
        if not (math.isfinite(o["rho50"]) and o["rho50"] > 0):
            fail("orbit %s has no positive finite rho_50." % o["key"])
        orbits.append(o)

    # the stored radius against lock 3.4 on the stored share curve (a check; the stored one is used)
    worst_rel, codes_differ = 0.0, 0
    recomputed = []
    for o in orbits:
        v, c = own_rho50(o["rungs"], o["n"], o["n_regular"])
        codes_differ += int(c != o["code"])
        worst_rel = max(worst_rel, abs(v / o["rho50"] - 1.0))
        recomputed.append(dict(o, rho50=v))

    # ---- count B: this script ---------------------------------------------------------------
    own = own_count(orbits)
    own_again = own_count(recomputed)
    margin = min(abs(d - OWN_HALF_WIDTH) for p in own["pairs"] for _, _, d in p)
    all_distances = [abs(abs(math.log10(r / o["rho50"])) - OWN_HALF_WIDTH) for o in orbits for r in o["rungs"]]
    margin_all = min(all_distances)

    # ---- count A: the pipeline's statistics -------------------------------------------------
    import numpy as np
    S = load_by_path("r4_stats_of_137", STATS_PIPELINE)
    made_up = made_up_check(S)
    pipe = pipeline_count(S, orbits)

    # ---- count C: the scout's statistics of experiment 132 ----------------------------------
    S132 = load_by_path("r4_stats_of_132", STATS_SCOUT)
    scout_cut, scout_right = S132.best_cut(recs)

    # ---- the three counts must agree ----------------------------------------------------------
    checks = {
        "union_ladder_equal_A_B": pipe["union"] == own["union"],
        "cuts_equal_to_the_last_bit_A_B": pipe["cuts"] == own["cuts"],
        "pairs_right_equal_at_every_cut_A_B": pipe["totals"] == own["totals"],
        "near_pairs_equal_A_B": pipe["near"] == own["near"],
        "chosen_cut_equal_A_B": pipe["cut"] == own["cut"] and pipe["index"] == own["index"],
        "pairs_right_equal_A_B": pipe["right"] == own["right"] == pipe["right_own_ladder"],
        "chosen_cut_and_pairs_right_equal_C": float(scout_cut) == own["cut"] and int(scout_right) == own["right"],
        "same_counts_with_rho50_recomputed_from_the_share_curves": own_again["totals"] == own["totals"]
        and own_again["near"] == own["near"] and own_again["cuts"] == own["cuts"],
        "stored_codes_equal_recomputed": codes_differ == 0,
    }
    if not all(checks.values()):
        fail("the counts do not agree: %r" % {k: v for k, v in checks.items() if not v})

    # ---- the plateau --------------------------------------------------------------------------
    totals, cuts, u = own["totals"], own["cuts"], own["union"]
    best = own["right"]
    at_best = [j for j, t in enumerate(totals) if t == best]
    j_lo, j_hi = at_best[0], at_best[-1]
    contiguous = at_best == list(range(j_lo, j_hi + 1))
    # a radius c is right or wrong on a pair through "rung <= c" alone, so the count of c is that of
    # the cut that has the same number of union rungs at or below it: cut j stands for the radii
    # from u[j-1] (included) to u[j] (not included).
    radius_from = u[j_lo - 1] if j_lo >= 1 else None
    radius_to = u[j_hi] if j_hi < len(u) else None
    direct = {}
    if radius_from is not None and radius_to is not None:
        for name, c in (("at_the_lower_end", radius_from), ("just_below_the_upper_end", math.nextafter(radius_to, 0.0)),
                        ("just_below_the_lower_end", math.nextafter(radius_from, 0.0)), ("at_the_upper_end", radius_to)):
            direct[name] = {"radius": c, "pairs_right": sum(own_right(p, c) for p in own["pairs"])}
        if contiguous and (direct["at_the_lower_end"]["pairs_right"] != best
                           or direct["just_below_the_upper_end"]["pairs_right"] != best):
            fail("a radius inside the plateau does not give the highest count.")

    sets = {}
    for o, p in zip(orbits, own["pairs"]):
        s = sets.setdefault(o["set"], {"orbits": 0, "near_pairs": 0, "pairs_right": 0, "rho50_outside_the_ladder": 0})
        s["orbits"] += 1
        s["near_pairs"] += len(p)
        s["pairs_right"] += own_right(p, own["cut"])
        s["rho50_outside_the_ladder"] += int(o["code"] != 0)
    periods = {}
    for o in orbits:
        k = "%s: %d periods" % (o["set"], o["n_periods"])
        periods[k] = periods.get(k, 0) + 1

    script = pathlib.Path(__file__).resolve()
    inputs = sorted(set(data_files) | {DEV_TABLE.relative_to(ROOT).as_posix(), LOCK.relative_to(ROOT).as_posix()})
    code = sorted(set(code_files) | {LOADER.relative_to(ROOT).as_posix(), STATS_PIPELINE.relative_to(ROOT).as_posix(),
                                     STATS_SCOUT.relative_to(ROOT).as_posix()})
    n_at_best = len(at_best)
    tie = ("the smallest such cut on a tie (lock section 5, C0). Applied: %d of the %d cuts %s the highest count, so the "
           "rule %s." % (n_at_best, len(cuts), "has" if n_at_best == 1 else "have",
                         "had no tie to break" if n_at_best == 1 else "took the smallest of them"))
    return {
        "what_this_is": ("The fixed reading 'one radius fitted on all development families' of PREPILOT_LOCK_ROUND4.md, "
                         "section 5 (4.6), formed as LOGBOOK.md entry 33, decision 6, reads it: the C0 construction of the "
                         "lock on the union of the rungs of all development ladders, over the 855 in-scope development "
                         "orbits of rounds 1 to 3. It is one number, the same for every orbit; it says what 'size only' is "
                         "worth; it has no verdict."),
        "status": ("Fitted on development data only. No neighbour was integrated, no predicted radius of a registered form "
                   "was computed, no orbit of a round-4 test family and no sealed file was read. Not binding before the "
                   "round-4 freeze manifest lists this file and the script."),
        "value": own["cut"],
        "value_hex": float(own["cut"]).hex(),
        "value_is": "the geometric mean of the union rungs %r and %r" % (u[own["index"] - 1], u[own["index"]])
                    if 1 <= own["index"] < len(u) else "an end cut of the union ladder",
        "near_pairs": own["near"],
        "pairs_right": own["right"],
        "share_of_near_pairs_right": own["right"] / own["near"],
        "orbits": len(orbits),
        "orbits_per_development_set": {k: sets[k]["orbits"] for k in EXPECTED_SETS},
        "per_development_set_at_the_value": {k: sets[k] for k in EXPECTED_SETS},
        "plateau": {
            "what": ("the cuts with the highest count, and the radii that give that count: a radius enters a pair only "
                     "through 'rung at most the radius', so every radius from one union rung (included) to the next (not "
                     "included) gives the count of the cut between them"),
            "cuts_with_the_highest_count": n_at_best,
            "lowest_cut": cuts[j_lo],
            "highest_cut": cuts[j_hi],
            "cut_indices": at_best,
            "contiguous": contiguous,
            "radius_from_included": radius_from,
            "radius_to_not_included": radius_to,
            "counted_directly": direct,
            "next_cut_below": {"cut": cuts[j_lo - 1], "pairs_right": totals[j_lo - 1]} if j_lo >= 1 else None,
            "next_cut_above": {"cut": cuts[j_hi + 1], "pairs_right": totals[j_hi + 1]} if j_hi + 1 < len(cuts) else None,
        },
        "tie_rule": tie,
        "definitions_from_the_lock": {"near_pair_and_right": LOCK_NEAR, "C0": LOCK_C0, "the_reading": LOCK_READING.replace("**", "")},
        "readings_taken": [
            "The rungs r_1 < ... < r_n are the %d distinct rung values of all %d orbits; values of different ladders that lie "
            "close together (smallest ratio of consecutive values %.6f) are kept apart." % (len(u), len(orbits), min(b / a for a, b in zip(u[:-1], u[1:]))),
            "The near pairs of an orbit are formed on the rungs on which that orbit was measured, with the rho_50 stored for it "
            "(a radius outside the ladder with its coded value).",
            "'The deciding orbits' are all %d in-scope development orbits." % len(orbits),
            "The share of a rung is the one stored with the orbit, at the number of periods stored with it "
            "(see periods_of_the_stored_outcomes).",
        ],
        "union_ladder": u,
        "cuts": [{"index": j, "cut": c, "pairs_right": t} for j, (c, t) in enumerate(zip(cuts, totals))],
        "periods_of_the_stored_outcomes": {k: periods[k] for k in sorted(periods)},
        "checks": {
            "three_counts": checks,
            "made_up_table": made_up,
            "count_A": "experiments/137_round4_test/r4_stats.py (%s): near_pairs, c0_cuts, c0_table, c0_cut on the union ladder; pairs_right orbit by orbit" % S.VERSION,
            "count_B": "functions own_* of this script, Python standard library only, the share read on whole numbers",
            "count_C": "best_cut of experiments/132_round4_rule/r4_stats.py",
            "rows_equal_dev_per_orbit_csv": "key, set, family, rho50 and code of all %d rows" % len(orbits),
            "largest_relative_difference_stored_rho50_to_recomputed": worst_rel,
            "smallest_distance_of_a_near_pair_from_the_limit_0.5": margin,
            "smallest_distance_of_any_orbit_rung_pair_from_the_limit_0.5": margin_all,
            "orbits_with_rho50_outside_the_ladder": sum(int(o["code"] != 0) for o in orbits),
            "lock_sentences_found_letter_for_letter": 3,
        },
        "input_files_sha256": {p: sha256(ROOT / p) for p in inputs},
        "code_files_imported_sha256": {p: sha256(ROOT / p) for p in code},
        "script": {"path": script.relative_to(ROOT).as_posix(), "sha256": sha256(script)},
        "command": COMMAND,
        "software": {"python": "%d.%d.%d" % sys.version_info[:3], "numpy": np.__version__,
                     "pandas": sys.modules["pandas"].__version__ if "pandas" in sys.modules else None},
    }


def main():
    ap = argparse.ArgumentParser(description="The fixed reading 'one radius fitted on all development families' of round 4.")
    ap.add_argument("--out", default=str(OUT), help="where to write (default: results/139_round4_freeze/one_radius.json)")
    ap.add_argument("--check", action="store_true", help="write nothing; compare with the file that exists")
    a = ap.parse_args()
    text = json.dumps(build(), indent=1, ensure_ascii=True, allow_nan=False) + "\n"
    out = pathlib.Path(a.out)
    if a.check:
        same = out.is_file() and out.read_text() == text
        print("one_radius.py --check: %s %s" % (out, "is what this run would write" if same else "DIFFERS from what this run would write"))
        raise SystemExit(0 if same else 1)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(text)
    d = json.loads(text)
    print("one radius: %r; %d of %d near pairs right; the same count for every radius from %r to below %r; written to %s"
          % (d["value"], d["pairs_right"], d["near_pairs"], d["plateau"]["radius_from_included"],
             d["plateau"]["radius_to_not_included"], out))


if __name__ == "__main__":
    main()
