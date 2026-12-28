"""Experiment 118 (cap judge): shared helpers. DEVELOPMENT PHASE; nothing here is frozen and
nothing here is a test result.

What this module touches
------------------------
- Stored files of development orbits only, read-only: the hier114 development set (experiment 116
  and, for its 6 pilot orbits, the retrograde pilot files of experiment 114), the Lagrange
  development set (experiments 111, 113, 115), the five catalogue development sets (experiments
  104, 106, 115 and the stored prep.jsonl rows of the 307 orbits), and experiment 117's tables for
  comparison.
- An orbit is computed on only if it is one of the 362 orbits of
  results/115_lagrange_verify/frames.csv or one of the 60 kept orbits of
  results/116_hier_dev/dev_prep.jsonl (function allowed_ids). The reserved candidate files
  (results/102_round3_sets, results/110_round3_test/sets), lagrange_family.test_list() and
  unseen_family.test_list() are never opened or called.
- The family hpro114 is BLIND: this module refuses every id that contains "hpro", never imports
  unseen_family_pro and never opens results/114_unseen_family/prograde/.
- RFI_UNSEAL_LOCKBOX is never set (this module refuses to run if it is); no file under
  data/*/sealed/ is opened; no catalogue is loaded.
- Code of other experiments imported: src/rfi only (dynamics, neighbourhood, normal_form), with
  bytecode writing switched off. The radii, labels, measured radii and scores are this
  experiment's own code (final_candidates.py and this file).
"""
from __future__ import annotations

import os
import sys

os.environ["PYTHONDONTWRITEBYTECODE"] = "1"
sys.dont_write_bytecode = True
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[_k] = "1"
if os.environ.get("RFI_UNSEAL_LOCKBOX"):
    raise SystemExit("REFUSED: RFI_UNSEAL_LOCKBOX is set. Experiment 118 is development work and never unseals.")

import hashlib  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import pathlib  # noqa: E402

import numpy as np  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "results" / "118_cap_judge"
R104 = ROOT / "results" / "104_dev_master"
R106 = ROOT / "results" / "106_refine_judge"
R111 = ROOT / "results" / "111_lagrange_rehearsal"
R113 = ROOT / "results" / "113_lagrange_dev"
R114 = ROOT / "results" / "114_unseen_family"            # top-level (retrograde) files only
R115 = ROOT / "results" / "115_lagrange_verify"
R116 = ROOT / "results" / "116_hier_dev"
R117 = ROOT / "results" / "117_validity_cap"
for _p in (ROOT / "src", HERE):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import final_candidates as FC  # noqa: E402

BANNER = ("DEVELOPMENT PHASE (experiment 118, independent recomputation and the selection rule of LOGBOOK entry 16); "
          "nothing here is a test result and nothing is frozen.")
MAX_WORKERS = 4
SEED = 20270118                       # seed of every random step of this experiment: [SEED, k]
HORIZON, MID = 2000, 1000
MEGNO_MAX, ENERGY_MAX, C_LINEAR = 3.0, 1e-9, 3.0      # label v2 (experiment 100, section 6)
CATALOGUE_PREP = {
    "opened": ROOT / "results/080_lockbox/liliao_large__nonhier135445/prep.jsonl",
    "R4": ROOT / "results/090_replication/R4/prep.jsonl",
    "pilot2": ROOT / "results/070_regular_pilot/liliao_large__roadmap_case2/prep.jsonl",
    "R3": ROOT / "results/090_replication/R3/prep.jsonl",
    "R2b": ROOT / "results/090_replication/R2b/prep.jsonl",
}
CAT_SETS = ("opened", "R4", "pilot2", "R3", "R2b")
SEVEN = CAT_SETS + ("lagrange_scoring", "hier114")
#: the 22-rung ladder of the hier114 development set (results/116_hier_dev/dev_run.json, key "ladder")
#: and the ladders of the three pilot stages of experiment 114 (results/114_unseen_family/pilot_run.json)
X_BANDS = ((1.0, 1.5), (1.5, 2.5), (2.5, 4.0), (4.0, 8.0))


def workers(n):
    n = int(n)
    if not 1 <= n <= MAX_WORKERS:
        raise SystemExit(f"REFUSED: {n} workers; this experiment runs with 1 to {MAX_WORKERS} worker processes")
    return n


def sha256_file(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


def read_jsonl(path):
    out = []
    with open(path) as fh:
        for line in fh:
            line = line.strip()
            if line:
                out.append(json.loads(line))
    return out


def _plain(o):
    if isinstance(o, dict):
        return {str(k): _plain(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [_plain(v) for v in o]
    if isinstance(o, np.ndarray):
        return _plain(o.tolist())
    if isinstance(o, (bool, np.bool_)):
        return bool(o)
    if isinstance(o, (int, np.integer)):
        return int(o)
    if isinstance(o, (float, np.floating)):
        return float(o) if math.isfinite(float(o)) else None
    if isinstance(o, complex):
        return [o.real, o.imag]
    return o


def write_json(path, obj):
    pathlib.Path(path).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path(path).write_text(json.dumps(_plain(obj), indent=1) + "\n")


# ------------------------------------------------------------------------------------------------
# guards
# ------------------------------------------------------------------------------------------------
_ALLOWED = None


def allowed_ids():
    """The only orbits this experiment computes on: the 362 development orbits of experiment 115's
    table and the 60 kept development orbits of experiment 116."""
    global _ALLOWED
    if _ALLOWED is None:
        import csv
        ids = set()
        with open(R115 / "frames.csv") as fh:
            for row in csv.DictReader(fh):
                ids.add(row["id"])
        for p in read_jsonl(R116 / "dev_prep.jsonl"):
            ids.add(p["id"])
        _ALLOWED = ids
    return _ALLOWED


def guard(rid):
    rid = str(rid)
    if "hpro" in rid:
        raise RuntimeError("REFUSED: the family hpro114 is blind; experiment 118 computes nothing on it")
    if rid.startswith(("hier114-T", "lag111-T")):
        raise RuntimeError("REFUSED: a reserved test candidate")
    if rid not in allowed_ids():
        raise RuntimeError("REFUSED: not a development orbit of experiments 115 or 116")


# ------------------------------------------------------------------------------------------------
# label v2 and share curves from stored neighbour records (own code)
# ------------------------------------------------------------------------------------------------
def label_v2(rec, horizon):
    """'regular_near', 'regular_not_near' or 'lost' for one stored neighbour record.
    Regular: reached the horizon (no escape, close approach, step limit or error), relative energy
    error at most 1e-9, MEGNO finite and at most 3. Near: stored excursion at most 3 times the
    stored linear excursion. A record of the blind pilot of experiment 114 holds the label itself
    (field label_v2) and no linear excursion; the stored label is then used."""
    key = str(int(horizon))
    stored = rec.get("label_v2")
    if stored is not None and key in stored and "linear" not in rec:
        return stored[key] if stored[key] in ("regular_near", "regular_not_near") else "lost"
    h = (rec.get("horizons") or {}).get(key)
    if rec.get("status") == "error" or h is None or not h.get("alive"):
        return "lost"
    if h.get("energy_err", rec.get("energy_err", 0.0)) > ENERGY_MAX:
        return "lost"
    megno = h["megno"]
    if not math.isfinite(megno) or megno > MEGNO_MAX:
        return "lost"
    lin = rec["linear"][key]["excursion"]            # a record without it raises: never a default
    return "regular_near" if h["excursion"] <= C_LINEAR * float(lin) else "regular_not_near"


def share_curve(rows, horizon=HORIZON):
    """{rho_index: (rho, n, share of regular-and-near neighbours)} for the rows of one orbit."""
    by = {}
    for r in rows:
        by.setdefault(int(r["rho_index"]), []).append(r)
    out = {}
    for j, rs in sorted(by.items()):
        labs = [label_v2(r, horizon) for r in rs]
        out[j] = (float(rs[0]["rho"]), len(rs), labs.count("regular_near") / len(rs))
    return out


# ------------------------------------------------------------------------------------------------
# scored sets
# ------------------------------------------------------------------------------------------------
class ScoredSet:
    """A development set ready for scoring: per orbit id, rho50, code; per (orbit, rung) pair the
    orbit index, rung and share; any number of predicted radii by name."""

    def __init__(self, name, ids, rho50, code, pair_orbit, pair_rho, pair_share, radii=None, extra=None):
        self.name = name
        self.ids = list(ids)
        self.n = len(self.ids)
        self.rho50 = np.asarray(rho50, dtype=float)
        self.code = np.asarray(code, dtype=int)
        self.po = np.asarray(pair_orbit, dtype=int)
        self.pr = np.asarray(pair_rho, dtype=float)
        self.ps = np.asarray(pair_share, dtype=float)
        self.radii = {k: np.asarray(v, dtype=float) for k, v in (radii or {}).items()}
        self.extra = extra or {}
        self.near = FC.near_pairs(self.rho50, self.po, self.pr)
        self._by_orbit = [np.nonzero(self.po == i)[0] for i in range(self.n)]

    def pred(self, name):
        if isinstance(name, str):
            return self.radii[name]
        return np.broadcast_to(np.asarray(name, dtype=float), (self.n,))

    def score(self, name):
        return FC.score_set(self.rho50, self.code, self.pred(name), self.po, self.pr, self.ps)

    def x(self, name):
        return np.array([FC.x_value(a, b, p) for a, b, p in zip(self.rho50, self.code, self.pred(name))])

    def refit(self):
        return FC.refit_one_radius(self.rho50, self.po, self.pr, self.ps)

    def per_orbit_counts(self, name):
        """(near pairs, near pairs right) per orbit: arrays of length n."""
        p = self.pred(name)[self.po]
        use = self.near & ~np.isnan(p)
        right = use & ((self.pr <= p) == (self.ps >= 0.5))
        return (np.bincount(self.po, weights=use, minlength=self.n), np.bincount(self.po, weights=right, minlength=self.n))

    def subset(self, mask, name=None):
        mask = np.asarray(mask, dtype=bool)
        keep = np.nonzero(mask)[0]
        new = {old: i for i, old in enumerate(keep)}
        sel = mask[self.po]
        return ScoredSet(name or self.name, [self.ids[i] for i in keep], self.rho50[keep], self.code[keep],
                         [new[o] for o in self.po[sel]], self.pr[sel], self.ps[sel],
                         {k: v[keep] for k, v in self.radii.items()},
                         {k: (np.asarray(v)[keep] if hasattr(v, "__len__") and len(v) == self.n else v) for k, v in self.extra.items()})

    def resample(self, idx):
        """The set with orbits drawn (with repeats) by index list idx."""
        idx = np.asarray(idx, dtype=int)
        po, pr, ps = [], [], []
        for new, old in enumerate(idx):
            rows = self._by_orbit[old]
            po.append(np.full(len(rows), new))
            pr.append(self.pr[rows])
            ps.append(self.ps[rows])
        return ScoredSet(self.name, [self.ids[i] for i in idx], self.rho50[idx], self.code[idx], np.concatenate(po),
                         np.concatenate(pr), np.concatenate(ps), {k: v[idx] for k, v in self.radii.items()})


def ranks(a):
    a = np.asarray(a, dtype=float)
    order = np.argsort(a, kind="stable")
    r = np.empty(len(a))
    r[order] = np.arange(len(a), dtype=float)
    for v in np.unique(a):
        sel = a == v
        if sel.sum() > 1:
            r[sel] = r[sel].mean()
    return r


def spearman(a, b):
    ra, rb = ranks(a), ranks(b)
    if ra.std() == 0 or rb.std() == 0:
        return math.nan
    return float(np.corrcoef(ra, rb)[0, 1])


def x_band(X):
    for lo, hi in X_BANDS:
        if lo <= X < hi or (hi == X_BANDS[-1][1] and X == hi):
            return "%g to %g" % (lo, hi)
    return "outside"


def split_halves(dev_ids):
    """Tuning and scoring half of the 48 linearly stable Lagrange draws as experiment 113 defines
    them: ids sorted, permuted with numpy.random.default_rng([20261231, 2]); the opening 24 are the
    tuning half."""
    ids = sorted(dev_ids)
    perm = np.random.default_rng([20261231, 2]).permutation(len(ids))
    tune = {ids[i] for i in perm[:len(ids) // 2]}
    return tune, set(ids) - tune
