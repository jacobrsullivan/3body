"""Experiment 116: shared helpers of the DEVELOPMENT set of the retrograde hierarchical family
hier114. DEVELOPMENT PHASE; nothing here is frozen and nothing here is a test result.

What this module touches
------------------------
- Orbits of the family hier114 (experiments/114_unseen_family/unseen_family.py, retrograde)
  drawn HERE with the seeds 20270102 (main draw, ids hier116-D...) and 20270103 (second draw with
  the nominal period ratio X restricted to [1.05, 1.25], ids hier116-U...), and the 6 pilot orbits
  of experiment 114 (ids hier114-P0 .. P5; stored files are read, never rewritten).
- It refuses to compute on a test candidate of hier114: by id (hier114-T...) and by parameters
  (any triple equal to a row of unseen_family.test_params(); PARAMETERS ONLY are read,
  test_list() is never called).
- The prograde family hpro114 is BLIND: this module never imports unseen_family_pro, never reads
  results/114_unseen_family/prograde/, and refuses every id that starts with "hpro114".
- No catalogue is loaded, RFI_UNSEAL_LOCKBOX is never set (this module refuses to run if it is),
  no file under data/*/sealed/ is opened, the candidate lists of experiments 102 and 110 and
  lagrange_family.test_list() are not read.
- Code of other experiments is imported read-only, with bytecode writing switched off:
    experiments/111_lagrange_rehearsal/l_lib.py     frozen workers (prepare, neighbour run with the
                                                    linear excursion of label v2), predict (the
                                                    candidate radii of experiment 106), scope
    experiments/114_unseen_family/unseen_family.py  generator of the family, region, pilot list
    experiments/115_lagrange_verify/capped_radius.py   E_perp and the excursion cap, unchanged
    experiments/100_label_repair/label_v2.py        outcome label v2
    experiments/105_refine_geometry, 106_refine_judge, 080_lockbox, src/rfi (through l_lib)
  experiments/114_unseen_family/u_lib.py is NOT imported: it switches the score functions off
  for the blind rehearsal, and this experiment needs them.
"""
from __future__ import annotations

import os
import sys

os.environ["PYTHONDONTWRITEBYTECODE"] = "1"      # inherited by the worker processes
sys.dont_write_bytecode = True
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[_k] = "1"
if os.environ.get("RFI_UNSEAL_LOCKBOX"):
    raise SystemExit("REFUSED: RFI_UNSEAL_LOCKBOX is set. Experiment 116 is development work and never unseals.")
if os.environ.get("RFI114_FAMILY", "retro") != "retro":
    raise SystemExit("REFUSED: RFI114_FAMILY is not 'retro'. Experiment 116 works on hier114 only; hpro114 is blind.")

import hashlib  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import pathlib  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "results" / "116_hier_dev"
DIR111 = ROOT / "experiments" / "111_lagrange_rehearsal"
DIR114 = ROOT / "experiments" / "114_unseen_family"
DIR115 = ROOT / "experiments" / "115_lagrange_verify"
OUT114 = ROOT / "results" / "114_unseen_family"          # the retrograde files only; never its folder prograde/
for _p in (DIR111, DIR114, DIR115, HERE):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import l_lib as L  # noqa: E402  (experiment 111; read-only; sets the other import paths)
from l_lib import dyn, jobs, nb, nf, np, rrt  # noqa: E402,F401

import unseen_family as uf  # noqa: E402  (hier114, retrograde; read-only)

if uf.SOURCE != "hier114":
    raise SystemExit("REFUSED: the family module is not hier114")

MAX_WORKERS = 8                         # ceiling set by the task
SEED_MAIN = 20270102                    # main development draw (the test list of hier114 uses 20270101)
SEED_UNSTABLE = 20270103                # second draw, X in [1.05, 1.25], for linearly unstable orbits
X_UNSTABLE = (1.05, 1.25)
HORIZON, MID = 2000, 1000
HORIZONS_LONG = [2000, 4000, 8000]
N_NEIGHBOURS = 32
N_STABLE_WANTED = 48                    # linearly stable in-scope development orbits
N_UNSTABLE_MAX = 8                      # linearly unstable orbits kept from the main draw, at most
N_UNSTABLE_WANTED = 6                   # second draw runs until this many are kept in all
N_SECOND_MAX = 150                      # draws of the second draw examined at most
N_BLOCK = 1024                          # size of the seeded block of the main draw that is walked in order
N_HORIZON_ORBITS = 8
BANNER = ("DEVELOPMENT PHASE (experiment 116, development set of the retrograde hierarchical family hier114); "
          "nothing here is a test result and nothing is frozen.")

#: the 22-rung ladder that experiment 114 recommends for hier114 (its README section 9; the list
#: "proposed" of results/114_unseen_family/pilot_summary.json): half decades 1e-5 to 3.16e-4,
#: quarter decades 1e-3 to 0.0178, eighth decades 0.0316 to 0.562, and 1.
LADDER = [1e-5, 3.16e-5, 1e-4, 3.16e-4, 1e-3, 1.78e-3, 3.16e-3, 5.62e-3, 1e-2, 1.78e-2,
          0.0316, 0.0422, 0.0562, 0.075, 0.1, 0.133, 0.178, 0.237, 0.316, 0.422, 0.562, 1.0]
#: where the 16 stored pilot neighbours of each rung come from: (stage of experiment 114, rung
#: index in that stage). The finest stage that holds the rung; for the rung 1 the stage "quarter".
PILOT_SOURCE = ([("half", j) for j in range(4)] + [("quarter", j) for j in range(6)]
                + [("eighth", j) for j in range(11)] + [("quarter", 12)])
PILOT_STAGE_LADDERS = {
    "half": [1e-5, 3.16e-5, 1e-4, 3.16e-4, 1e-3, 3.16e-3, 1e-2, 3.16e-2, 0.1, 0.316, 1.0],
    "quarter": [1e-3, 1.78e-3, 3.16e-3, 5.62e-3, 1e-2, 1.78e-2, 3.16e-2, 5.62e-2, 0.1, 0.178, 0.316, 0.562, 1.0],
    "eighth": [0.0316, 0.0422, 0.0562, 0.075, 0.1, 0.133, 0.178, 0.237, 0.316, 0.422, 0.562],
}
TAG = "d116"                            # neighbour ids "<orbit id>|d116|r<rung index>|k<k>"
TAG_LONG = "d116x8k"                    # the same neighbours followed for 8,000 periods

#: the second cap of LOGBOOK.md entry 16: PN = min(rho_geo, c_N x N3). The values of c_N are those
#: of the task; none is tuned here.
C_N_LIST = (3.0, 4.0, 5.25, 6.5, 8.0, 12.0)
X_BANDS = ((1.0, 1.5), (1.5, 2.5), (2.5, 4.0), (4.0, 8.0))


def workers(n):
    n = int(n)
    if not 1 <= n <= MAX_WORKERS:
        raise SystemExit(f"REFUSED: {n} workers; this experiment runs with 1 to {MAX_WORKERS} worker processes")
    return n


def sha256_file(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


def imported_files_sha():
    """SHA-256 of the files of other experiments that this experiment imports."""
    fs = [DIR114 / "unseen_family.py", DIR111 / "l_lib.py", DIR115 / "capped_radius.py", DIR115 / "v_lib.py",
          ROOT / "experiments/100_label_repair/label_v2.py",
          ROOT / "experiments/105_refine_geometry/g01_cmodes.py", ROOT / "experiments/105_refine_geometry/g06_primitive.py",
          ROOT / "experiments/106_refine_judge/candidates.py", ROOT / "experiments/080_lockbox/run_regular_test.py",
          ROOT / "experiments/080_lockbox/config_lockbox.json",
          ROOT / "src/rfi/neighbourhood.py", ROOT / "src/rfi/normal_form.py", ROOT / "src/rfi/continuation.py"]
    return {str(f.relative_to(ROOT)): sha256_file(f) for f in fs}


def read_jsonl(path):
    return L.read_jsonl(path)


def write_json(path, obj):
    L.write_json(path, obj)


# ------------------------------------------------------------------------------------------------
# guards
# ------------------------------------------------------------------------------------------------
_TEST_PARAMS = None


def test_params():
    """The (q_in, q_out, X) triples of the reserved test candidates of hier114. PARAMETERS ONLY."""
    global _TEST_PARAMS
    if _TEST_PARAMS is None:
        _TEST_PARAMS = uf.test_params()
    return _TEST_PARAMS


test_params.__test__ = False       # not a pytest test


def guard(rid, params=None):
    """Refuse a reserved or blind orbit: by id, and (when parameters are given) by parameters."""
    rid = str(rid)
    if rid.startswith("hpro114") or "hpro" in rid:
        raise RuntimeError("REFUSED: the family hpro114 is blind; experiment 116 computes nothing on it")
    if rid.startswith(("hier114-T", "lag111-T")):
        raise RuntimeError("REFUSED: a reserved test candidate; experiment 116 computes nothing on test candidates")
    if not rid.startswith(("hier116-D", "hier116-U", "hier114-P")):
        raise RuntimeError("REFUSED: not a development draw of experiment 116 or a pilot orbit of experiment 114")
    if params is not None:
        t = test_params()
        if (np.abs(t - np.asarray(params, dtype=float)[None, :]).max(axis=1) == 0.0).any():
            raise RuntimeError("REFUSED: the parameters of a reserved test candidate")


# ------------------------------------------------------------------------------------------------
# the seeded development draws
# ------------------------------------------------------------------------------------------------
def _map_box(u, x_range):
    lo = np.array([uf.REGION["q_in"][0], uf.REGION["q_out"][0], math.log(x_range[0])])
    hi = np.array([uf.REGION["q_in"][1], uf.REGION["q_out"][1], math.log(x_range[1])])
    p = lo + u * (hi - lo)
    p[:, 2] = np.exp(p[:, 2])
    return p


def main_draws(n=N_BLOCK):
    """(q_in, q_out, X) of the first n draws of numpy.random.default_rng(20270102): uniform in
    (q_in, q_out, log X) over unseen_family.REGION, the rule of unseen_family._draw with another
    seed."""
    u = np.random.default_rng(SEED_MAIN).random((N_BLOCK, 3))[:n]
    return _map_box(u, uf.REGION["X"])


def unstable_draws(n=N_SECOND_MAX):
    """The second draw: numpy.random.default_rng(20270103), the mass ratios as in the region,
    X uniform in log X over [1.05, 1.25] (where the grid of experiment 114 met its linearly
    unstable members)."""
    u = np.random.default_rng(SEED_UNSTABLE).random((N_SECOND_MAX, 3))[:n]
    return _map_box(u, X_UNSTABLE)


def dev_id(i, second=False):
    return ("hier116-U%03d" if second else "hier116-D%03d") % int(i)


def unit_box(p):
    """Parameters mapped to the unit box of unseen_family.REGION (q_in, q_out, log X)."""
    return uf._scaled(p)


def min_distance(a, b):
    """Smallest Euclidean distance between the rows of a and of b."""
    a, b = np.atleast_2d(a), np.atleast_2d(b)
    best = math.inf
    for i in range(0, len(b), 512):
        d = np.sqrt(((a[:, None, :] - b[None, i:i + 512, :]) ** 2).sum(axis=2))
        best = min(best, float(d.min()))
    return best


def x_band(X):
    for lo, hi in X_BANDS:
        if lo <= X < hi or (hi == X_BANDS[-1][1] and X == hi):
            return "%g to %g" % (lo, hi)
    return "outside"


# ------------------------------------------------------------------------------------------------
# stored rows
# ------------------------------------------------------------------------------------------------
def all_prep():
    """Preparation rows of every development orbit of this experiment (kept draws and the 6 pilot
    orbits; file dev_prep.jsonl). Dict id -> row."""
    return {p["id"]: p for p in read_jsonl(OUT / "dev_prep.jsonl")}


def is_stable(p):
    return (p.get("label_record") or {}).get("verdict") == "stable"


def pilot_stored_rows():
    """The stored neighbour rows of the pilot of experiment 114 that serve the 22-rung ladder:
    per rung the 16 neighbours of the stage named in PILOT_SOURCE, re-indexed to the rung index
    of LADDER. The stored rows hold label v2 (field label_v2) and not the linear excursion."""
    want = {(st, j): i for i, (st, j) in enumerate(PILOT_SOURCE)}
    out = []
    for r in read_jsonl(OUT114 / "pilot_neighbours.jsonl"):
        guard(r["orbit"])
        st = r["id"].split("|")[1]
        key = (st, int(r["rho_index"]))
        if key in want and r.get("status") != "error":
            i = want[key]
            if abs(math.log(r["rho"] / LADDER[i])) > 1e-9:
                raise RuntimeError("a stored pilot rung does not have the distance of the ladder")
            r = dict(r)
            r["stage_114"], r["rho_index_114"], r["rho_index"] = st, int(r["rho_index"]), i
            out.append(r)
    return out


def label_of(r, horizon, mu):
    """Label v2 of one neighbour row at a horizon: the stored label of the blind pilot rows of
    experiment 114, or the label computed from the stored linear excursion."""
    import label_v2 as V2
    lv = r.get("label_v2")
    if lv is not None and str(int(horizon)) in lv:
        return lv[str(int(horizon))]
    return V2.label(r, horizon, {"mu": mu})


def share_curve(rows, horizon, mu, ladder=LADDER):
    """Per rung of the ladder: counts of every label v2 and the share of 'regular_near' (every
    sampled neighbour counts in the denominator)."""
    import label_v2 as V2
    by = {}
    for r in rows:
        by.setdefault(int(r["rho_index"]), []).append(r)
    out = []
    for j, rho in enumerate(ladder):
        rs = by.get(j, [])
        labs = [label_of(r, horizon, mu) for r in rs]
        cnt = {k: labs.count(k) for k in V2.LABELS}
        out.append({"rho_index": j, "rho": float(rho), "n": len(rs), **cnt,
                    "share": (cnt["regular_near"] / len(rs)) if rs else None,
                    "level_shift_median": float(np.median([r.get("level_shift", np.nan) for r in rs])) if rs else None})
    return out


def rho50_of(curve, censor_factor=3.0):
    """rho_50 with the campaign's rule and censor codes (l_lib.rho50_of, itself
    rfi.neighbourhood.regular_radius): code 0 inside the ladder, -1 below (value smallest rung / 3),
    +1 above (largest rung x 3)."""
    return L.rho50_of(curve, censor_factor)


def fall_of(curve):
    """(index of the last rung with share >= 0.9 before the first rung below 0.9, index of the
    nearest later rung with share <= 0.1), or None."""
    sh = [c["share"] for c in curve]
    lo = None
    for i, s in enumerate(sh):
        if s is None:
            continue
        if s >= 0.9:
            lo = i
        else:
            break
    if lo is None:
        return None
    for i in range(lo + 1, len(sh)):
        if sh[i] is not None and sh[i] <= 0.1:
            return lo, i
    return None


# ------------------------------------------------------------------------------------------------
# neighbour runs
# ------------------------------------------------------------------------------------------------
#: body pairs of the stored field event_pair (index of the close approach that ended a run):
#: body 1 is the outer body, bodies 2 and 3 the inner pair (2 the heavier)
EVENT_PAIRS = {0: "outer body and heavier inner body (1-2)", 1: "outer body and lighter inner body (1-3)",
               2: "the inner pair (2-3)"}


def neighbour(job):
    """Worker of every neighbour run of this experiment: the runner logic of experiment 114 for
    hier114 (frozen worker run_regular_test.neighbour_work with the frozen run settings, then the
    linear excursion that label v2 needs), through l_lib.neighbour_with_linear of experiment 111.
    Unlike the blind worker of experiment 114 the linear excursion is kept in the record (field
    "linear"), so that the label can be recomputed. The record holds what the label needs
    (horizons: alive, megno, energy_err, excursion; linear), how the run ended (status: completed,
    close, escape, steplimit; event_pair: which pair came close), the end time t_end in periods and
    the level shift of the draw."""
    guard(job["orb"]["id"])
    return L.neighbour_with_linear(job)


def make_job(orb, mu, j, k, run_cfg, tag=TAG):
    return {"id": f"{orb['id']}|{tag}|r{j}|k{k}", "orb": orb, "rho": float(LADDER[j]), "rho_index": int(j), "k": int(k),
            "cfg": dict(run_cfg), "mu": float(mu)}


def run_config(cfg, horizons=(MID, HORIZON)):
    """Frozen run settings (o3.run of experiments/080_lockbox/config_lockbox.json) with the horizons
    of round 3: 2,000 periods, labels at 1,000 and 2,000 (or the long horizons of the 8,000-period check)."""
    c = dict(cfg["o3"]["run"])
    c["n_periods"] = int(max(horizons))
    c["horizons"] = [int(h) for h in horizons]
    return c


def all_rows():
    """Every neighbour row of the development orbits at 2,000 periods on the 22-rung ladder: this
    experiment's file and, for the pilot orbits, the 16 stored neighbours per rung of experiment
    114 (read-only; re-indexed by pilot_stored_rows)."""
    rows = read_jsonl(OUT / "dev_neighbours.jsonl") + pilot_stored_rows()
    seen, out = set(), []
    for r in rows:
        if r["id"] not in seen and r.get("status") != "error":
            seen.add(r["id"])
            out.append(r)
    return out
