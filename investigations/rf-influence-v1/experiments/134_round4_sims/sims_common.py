"""Round 4, simulations S1 to S8: what the scripts of this folder share.

STATUS: DEVELOPMENT PHASE of round 4 (27 December 2026); written by an AI research agent (task
label `simulations`). Development data and made-up tables only. Nothing here opens a list, a
label file or a pilot file of a round-4 family, and no orbit is integrated.

  stats()            the pipeline's own statistics module, experiments/137_round4_test/r4_stats.py,
                     loaded by its path (the folder experiments/132_round4_rule holds another file
                     of the same name, which the development loader puts on the import path)
  stand_in_sets()    the 855 in-scope development orbits of rounds 1 to 3 in their thirteen sets,
                     each with its stored rungs and shares, its labels, and the radii of forms R
                     and V in the five evaluations of lock section 5 (4.8)
  two_stage(...)     a sample drawn in two stages (PROTOCOL_ROUND3.md 7.3: "'Two-stage draw'
                     resamples the development pool before drawing the sample")

Sources (read, never written):
  experiments/132_round4_rule/r4_dev.py        the development loader (imported; it reads the
                                               round-3 test record and the stand-in tables of
                                               experiment 112)
  results/132_round4_rule/dev_per_orbit.csv    forms R and V, seed 1 (P_R, P_V) and the seed-2
                                               cloud (P_R_cloud2, P_V_cloud2)
  results/136_round4_second_code/compare/per_orbit_round3.csv
                                               the second code with the text's directions, seed 1
"""
import csv
import hashlib
import importlib.util
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "results" / "134_round4_sims"
STATS_PATH = ROOT / "experiments" / "137_round4_test" / "r4_stats.py"
DEV_TABLE = ROOT / "results" / "132_round4_rule" / "dev_per_orbit.csv"
SECOND_TABLE = ROOT / "results" / "136_round4_second_code" / "compare" / "per_orbit_round3.csv"
T_OWN = 0.0111            # LOGBOOK.md entry 27, decision 8; lock section 5 (4.8)
FORMS = ("R", "V")
R3_SETS = ("A", "D", "C2", "L", "H", "U")
DEV_SETS = ("devA", "devD", "devC2", "devC2p", "devR2b", "devL", "devH")
FAMILY = {"A": "opened", "devA": "opened", "D": "case1", "devD": "case1", "C2": "case2", "devC2": "case2", "devC2p": "case2",
          "devR2b": "equal_mass", "L": "lagrange", "devL": "lagrange", "H": "hier_retro", "devH": "hier_retro", "U": "hier_pro"}
# the labels of a family, as (column, transform), for the sets that have three stored labels
LABELS = {"L": [("beta", "id"), ("q", "log10"), ("e", "id")],
          "U": [("q_in", "id"), ("q_out", "id"), ("X", "log10")]}

if os.environ.get("RFI_UNSEAL_LOCKBOX"):
    raise SystemExit("RFI_UNSEAL_LOCKBOX is set; refusing to run")

_STATS = None
_STATS_SHA = None


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def stats():
    """The pipeline's statistics module (experiments/137_round4_test/r4_stats.py)."""
    global _STATS, _STATS_SHA
    if _STATS is None:
        _STATS_SHA = sha(STATS_PATH)
        spec = importlib.util.spec_from_file_location("r4_stats_of_the_pipeline", STATS_PATH)
        mod = importlib.util.module_from_spec(spec)
        sys.dont_write_bytecode = True
        spec.loader.exec_module(mod)
        _STATS = mod
    return _STATS


def stats_sha_when_loaded():
    stats()
    return _STATS_SHA


def read_csv(path):
    with open(path, newline="") as fh:
        return list(csv.DictReader(fh))


def table(header, rows):
    out = ["| " + " | ".join(str(h) for h in header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


class StandIn:
    """The in-scope orbits of one development set on its stored ladder.

    rungs (R,); share (O, R); rho50, code as stored; curves: r4_stats.Curves of the shares;
    radii[form]: the five (O,) arrays of r4_stats.evaluation_radii; lab: (O, 3) labels or None."""

    def __init__(self, name, records, table_rows, second_rows):
        st = stats()
        self.name, self.family = name, FAMILY[name]
        self.keys = [r["key"] for r in records]
        rungs = records[0]["rungs"]
        for r in records:
            if not np.array_equal(r["rungs"], rungs):
                raise SystemExit(f"set {name}: orbit {r['key']} is not on the ladder of the set")
            if not np.all(r["n"] > 0):
                raise SystemExit(f"set {name}: orbit {r['key']} has a rung without a neighbour")
        self.rungs = np.asarray(rungs, float)
        self.share = np.stack([r["n_regular"] / r["n"] for r in records])
        self.curves = st.Curves(self.rungs, self.share)
        self.rho50 = np.array([r["rho50"] for r in records], float)
        self.code = np.array([r["code"] for r in records], int)
        # the radius formed again from the shares by the pipeline's function against the stored one
        self.rho50_largest_relative_difference = float(np.max(np.abs(self.curves.rho50 / self.rho50 - 1)))
        self.codes_equal = bool(np.array_equal(self.curves.code, self.code))
        self.n = len(records)
        self.radii, self.P = {}, {}
        for f in FORMS:
            p1 = np.array([float(t["P_" + f]) for t in table_rows])
            p5 = np.array([float(t[f"P_{f}_cloud2"]) for t in table_rows])
            p2 = np.array([float(s[f"P_{f} second seed 1"]) for s in second_rows])
            lib = np.array([float(s[f"P_{f} library seed 1"]) for s in second_rows])
            if not np.array_equal(lib, p1):
                raise SystemExit(f"set {name}: the library radii of the comparison table of experiment 136 are not those of dev_per_orbit.csv")
            self.P[f] = p1
            self.radii[f] = st.evaluation_radii(p1, p2, p5, np.zeros(len(p1)), T_OWN)
        self.lab = None
        if name in LABELS:
            self.lab = np.stack([st.transform([float(r[c]) for r in records], how) for c, how in LABELS[name]], axis=1)

    def subset_curves(self, idx):
        return stats().Curves(self.rungs, self.share[idx])

    def radii_of(self, form, idx):
        return [p[idx] for p in self.radii[form]]


def stand_in_sets(names=None):
    """{set name: StandIn} for the thirteen development sets (or those named)."""
    sys.path.insert(0, str(ROOT / "experiments" / "132_round4_rule"))
    import r4_dev  # noqa: E402  (read-only import of the development loader that the lock covers)
    sys.path.remove(str(ROOT / "experiments" / "132_round4_rule"))
    tab = {}
    for t in read_csv(DEV_TABLE):
        tab[t["key"]] = t
    sec = {s["id"]: s for s in read_csv(SECOND_TABLE)}
    out = {}
    for name in (names or (R3_SETS + DEV_SETS)):
        recs = r4_dev.round3(name) if name in R3_SETS else r4_dev.development(name)
        for r in recs:
            t = tab[r["key"]]
            if abs(float(t["rho50"]) / r["rho50"] - 1) > 1e-12 or int(t["code"]) != r["code"]:
                raise SystemExit(f"{r['key']}: the measured radius of the loader is not that of dev_per_orbit.csv")
        # one ladder per stand-in set: the orbits on the ladder that most orbits of the set share
        # (two sets were measured on more than one ladder: devD on two, devL on three)
        groups = {}
        for r in recs:
            groups.setdefault(tuple(float(v) for v in r["rungs"]), []).append(r)
        kept = max(groups.values(), key=len)
        out[name] = StandIn(name, kept, [tab[r["key"]] for r in kept], [sec[r["key"]] for r in kept])
        out[name].orbits_of_the_set = len(recs)
        out[name].orbits_on_other_ladders = len(recs) - len(kept)
        out[name].all_records = [{"key": r["key"], "rho50": r["rho50"], "code": r["code"],
                                  "lowest_rung": float(r["rungs"][0]), "top_rung": float(r["rungs"][-1]),
                                  "labels": {c: float(r[c]) for c, _ in LABELS.get(name, []) if c in r},
                                  "m1": float(r["m1"]) if "m1" in r else None, "m2": float(r["m2"]) if "m2" in r else None,
                                  "X": float(r["X"]) if "X" in r and r["X"] == r["X"] else None,
                                  "q_in": float(r["q_in"]) if "q_in" in r and r["q_in"] == r["q_in"] else None,
                                  "q_out": float(r["q_out"]) if "q_out" in r and r["q_out"] == r["q_out"] else None,
                                  "beta": float(r["beta"]) if "beta" in r and r["beta"] == r["beta"] else None,
                                  "q": float(r["q"]) if "q" in r and r["q"] == r["q"] else None,
                                  "e": float(r["e"]) if "e" in r and r["e"] == r["e"] else None,
                                  **{"P_" + f: float(tab[r["key"]]["P_" + f]) for f in FORMS},
                                  **{f"P_{f}_cloud2": float(tab[r["key"]][f"P_{f}_cloud2"]) for f in FORMS},
                                  **{f"P_{f}_second": float(sec[r["key"]][f"P_{f} second seed 1"]) for f in FORMS}}
                                 for r in recs]
    return out


def two_stage(rng, m, n):
    """Indices of a sample of n orbits drawn in two stages from a pool of m: the pool is
    resampled with replacement (m of m), and the sample is drawn with replacement from the
    resampled pool. Two calls of the generator: integers(0, m, m), then integers(0, m, n)."""
    base = rng.integers(0, m, m)
    return base[rng.integers(0, m, n)]


def plain(rng, m, n):
    """Indices of a sample of n orbits drawn with replacement from a pool of m (one call)."""
    return rng.integers(0, m, n)


def write_sums(folder, names):
    sums = {n: sha(Path(folder) / n) for n in names}
    (Path(folder) / "SHA256.txt").write_text("".join(f"{v}  {k}\n" for k, v in sums.items()))
    return sums
