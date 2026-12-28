"""Experiment 114: shared helpers. DEVELOPMENT PHASE (round 3, BLIND rehearsal of the families
hier114 and, as the fallback, hpro114); nothing is frozen and nothing here is a test result.

The blind rule of this experiment
---------------------------------
For no orbit of the family is a prediction of the size of the regular region computed, stored or
printed here: not rho_geo, rho_S2, rho_cov, rho_self, not a quantity built from the linearised
excursion per unit displacement, not the round-1 scores S1 to S5. No measured radius is compared
with anything computed from the orbit. What IS computed from an orbit: closure, the labeller's
verdict, the stability angles and their Krein signs, the twist status (ok or not, with its error
estimate), the number of circuits K, the orbit scales, the sampler's level shift, and mu (the
largest multiplier modulus, which the outcome label needs).

How the rule is kept in code
----------------------------
- `prepare_blind` calls the frozen preparation worker (experiments/080_lockbox/
  run_regular_test.prep_work) unchanged, in a process in which the two functions that turn the
  twist into scores (rfi.normal_form.scores, run_regular_test._s2_detail) are replaced by stubs
  that return nothing; then it keeps only the fields listed in TWIST_KEEP and drops the rest
  inside the worker. The frozen twist function rfi.normal_form.analyse does form, internally,
  the twist matrix and the action at which each resonance would be reached (the ingredients of
  the score S2); they are needed for the status "ok", cannot be switched off without editing a
  frozen file, and are discarded here before the result leaves the worker. They are never
  written or printed.
- `neighbour_blind` runs the frozen neighbour worker, computes the linearised excursion that
  outcome label v2 needs, applies the label, stores the label, and drops the linearised
  excursion itself from the record (a per-orbit summary of it would be the input of an
  excursion-based prediction).
- No function of experiments/106_refine_judge/candidates.py that returns a radius is called;
  only its scope function `sits_on_a_line` is.
- `guard_not_test` refuses test candidate ids (hier114-T..., hpro114-T...) in every function that computes a
  stability quantity or runs a neighbour.

Nothing sealed: RFI_UNSEAL_LOCKBOX is never set (this module refuses to run if it is), no
catalogue is loaded, no file under data/*/sealed/ is opened, the candidate lists of experiments
102 and 110 and lagrange_family.test_list() are not read. Frozen code and the code of other
experiments are imported read-only with bytecode writing switched off.
"""
from __future__ import annotations

import os
import sys

os.environ["PYTHONDONTWRITEBYTECODE"] = "1"      # inherited by the worker processes
sys.dont_write_bytecode = True
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[_k] = "1"
if os.environ.get("RFI_UNSEAL_LOCKBOX"):
    raise SystemExit("REFUSED: RFI_UNSEAL_LOCKBOX is set. Experiment 114 is development work and never unseals.")

import hashlib  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import pathlib  # noqa: E402
import time  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
#: which family this process works on: "retro" (hier114, unseen_family.py; the default) or "pro"
#: (hpro114, unseen_family_pro.py, the fallback). Set by the environment variable RFI114_FAMILY,
#: which the worker processes inherit.
FAMILY_KEY = os.environ.get("RFI114_FAMILY", "retro")
if FAMILY_KEY not in ("retro", "pro"):
    raise SystemExit("RFI114_FAMILY must be 'retro' or 'pro'")
OUT = ROOT / "results" / "114_unseen_family" / ("prograde" if FAMILY_KEY == "pro" else "")
DIR080 = ROOT / "experiments" / "080_lockbox"
for _p in (ROOT / "src", DIR080, ROOT / "experiments" / "100_label_repair",
           ROOT / "experiments" / "105_refine_geometry", ROOT / "experiments" / "106_refine_judge", HERE):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import lockbox_lib as pl  # noqa: E402  (frozen; sets one thread per process before numpy)

import numpy as np  # noqa: E402

import run_regular_test as rrt  # noqa: E402  (frozen; imported, never edited)
from rfi import dynamics as dyn, jobs, neighbourhood as nb, normal_form as nf  # noqa: E402,F401

if FAMILY_KEY == "pro":
    import unseen_family_pro as uf  # noqa: E402
else:
    import unseen_family as uf  # noqa: E402

MAX_WORKERS = 2                         # ceiling set by the task
HORIZON = 2000                          # periods (decision 4 of round 3)
MID = 1000
BANNER = (f"DEVELOPMENT PHASE (experiment 114, BLIND rehearsal of the family {uf.SOURCE}): no prediction of a radius is "
          "computed or compared here; nothing here is a test result.")
#: ids that no function of this experiment computes a stability quantity or a neighbour on
TEST_PREFIXES = ("hier114-T", "hpro114-T", "lag111-T")

#: scope condition of round 3 (decision 3 of the coordinator, LOGBOOK.md entry 14), numbers only
SCOPE = {"angle_min_distance": 0.003, "min_turns": 20.0, "line_order_cap": 4}

#: the only fields of the frozen twist result that leave the worker
TWIST_KEEP = ("status", "first_pass_status", "error", "omega", "omega_tol_diff", "sigma", "delta4", "delta4_k",
              "delta_by_order", "tau_err_rel", "sympl_defect_rel", "res_tol", "err_tol", "closure", "margin_reduced_map")
#: fields of the block "unreliable" (twist status not ok) that are kept
TWIST_KEEP_UNRELIABLE = ("omega", "sigma", "tau_err_rel")
_SCORE_NAMES = ("S0_margin", "S1_resdist", "S2_twist_reach", "S3_nf_radius", "S4_combined", "S5_twist_cond")


# ---- the two stubs (active in every process that imports this module) --------------------------
def _no_scores(result, **_kw):
    return {k: None for k in _SCORE_NAMES}


def _no_s2_detail(_res, _q):
    return None


_no_scores.blind_stub = True
_no_s2_detail.blind_stub = True
nf.scores = _no_scores
rrt._s2_detail = _no_s2_detail


def stubs_active():
    return bool(getattr(nf.scores, "blind_stub", False) and getattr(rrt._s2_detail, "blind_stub", False))


def workers(n):
    n = int(n)
    if not 1 <= n <= MAX_WORKERS:
        raise SystemExit(f"REFUSED: {n} workers; this experiment runs with 1 to {MAX_WORKERS} worker processes")
    return n


def guard_not_test(rid):
    if str(rid).startswith(TEST_PREFIXES):
        raise RuntimeError(f"REFUSED: {rid} is a test candidate; experiment 114 computes no stability quantity and "
                           "runs no neighbour on test candidates")


def frozen_config():
    """The frozen configuration of experiment 080, refused when it is not the file of the manifest."""
    f = DIR080 / "config_lockbox.json"
    sha = pl.sha256(f)
    if sha not in (DIR080 / "FREEZE_MANIFEST.txt").read_text().split():
        raise SystemExit(f"REFUSED: {f} is not the file listed in FREEZE_MANIFEST.txt")
    return json.loads(f.read_text()), sha


def run_config(cfg, horizon=HORIZON, mid=MID):
    """Frozen run settings (o3.run of config_lockbox.json) with the horizon of round 3."""
    c = dict(cfg["o3"]["run"])
    c["n_periods"] = int(horizon)
    c["horizons"] = [int(mid), int(horizon)]
    return c


def sha256_file(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


def read_jsonl(path):
    out = []
    p = pathlib.Path(path)
    if not p.exists():
        return out
    for line in p.read_text().splitlines():
        line = line.strip()
        if line:
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:
                pass
    return out


def write_json(path, obj):
    pathlib.Path(path).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path(path).write_text(json.dumps(nf.jsonable(obj), indent=1, default=str) + "\n")


# ------------------------------------------------------------------------------------------------
# blind preparation of one orbit with the frozen workers
# ------------------------------------------------------------------------------------------------
def prepare_blind(rec, cfg):
    """Label of the record (labeller A, rung 0) and the frozen preparation, in the order of
    experiments/090_replication/prepare_sets.py (label_work, then prep_work with
    S_bin = [margin of that label > 0]), with the score functions switched off. Returns a row
    that holds: label of the record, label of the state used, closure and refinement record, the
    twist fields of TWIST_KEEP, the reference orbit "orb", and cpu times. No twist matrix, no
    resonance action and no score is in the row."""
    guard_not_test(rec["id"])
    if not stubs_active():
        raise RuntimeError("the score stubs are not active in this process")
    slim = rrt.slim_rec(rec)
    lab = rrt.label_work({"id": rec["id"], "rec": slim, "cfg": cfg["labels"]})
    margin = lab.get("margin")
    s_bin = int(margin is not None and math.isfinite(margin) and margin > 0)
    p = rrt.prep_work({"id": rec["id"], "rec": slim, "cfg": cfg, "S_bin": s_bin})
    out = {k: p.get(k) for k in ("id", "masses", "dim", "status", "error", "refine", "work", "label", "S_bin",
                                 "S_bin_refined", "orb", "features", "cpu_prep", "cpu_twist")}
    tw = p.get("twist") or {}
    kept = {k: tw.get(k) for k in TWIST_KEEP if k in tw}
    un = tw.get("unreliable") or {}
    if un:
        kept["unreliable"] = {k: un.get(k) for k in TWIST_KEEP_UNRELIABLE}
    out["twist"] = kept
    out["label_record"] = lab
    out["given"] = rec.get("given")
    del p, tw, un
    return out


def angles_of(prep):
    """The two stability angles as stored by rfi.normal_form (turns per period, in (0, 1/2)),
    from the twist result when there is one, else from the labeller's angles (folded, sorted)."""
    tw = prep.get("twist") or {}
    om = tw.get("omega") or (tw.get("unreliable") or {}).get("omega")
    if om is None:
        lab = prep.get("label_record") or prep.get("label") or {}
        a = lab.get("angles_turns") or []
        om = sorted(min(x % 1.0, 1.0 - x % 1.0) for x in a) if len(a) == 2 else None
    return [float(w) for w in om] if om is not None and len(om) == 2 else None


def scope_of(prep, K=1, m=(0, 0), horizon=HORIZON):
    """The scope condition of round 3 for one prepared orbit, from the orbit alone: linearly
    stable (verdict of the record's label), twist status ok, not exactly on a line of order <= 4
    (lines counted on the orbit of one circuit), both stability angles at least 0.003 from 0 and
    from 1/2, at least 20 turns of the slower angle within the horizon."""
    import candidates as C          # only sits_on_a_line is used; no radius function is called
    lab = prep.get("label_record") or prep.get("label") or {}
    tw = prep.get("twist") or {}
    verdict = lab.get("verdict")
    out = {"verdict": verdict, "linearly_stable": verdict == "stable", "twist_status": tw.get("status"),
           "twist_ok": tw.get("status") == "ok", "angles": None, "away_from_0_and_half": None,
           "turns": None, "enough_turns": None, "on_a_line": None, "in_scope": False}
    om = angles_of(prep)
    if om is not None:
        fold = [min(w % 1.0, 1.0 - w % 1.0) for w in om]
        out["angles"] = om
        out["distance_from_0_or_half"] = float(min(min(w, 0.5 - w) for w in fold))
        out["away_from_0_and_half"] = bool(all(w >= SCOPE["angle_min_distance"] and 0.5 - w >= SCOPE["angle_min_distance"]
                                               for w in fold))
        out["turns"] = [float(horizon * w) for w in fold]
        out["enough_turns"] = bool(min(out["turns"]) >= SCOPE["min_turns"])
        out["on_a_line"] = bool(C.sits_on_a_line(om, K, m, SCOPE["line_order_cap"]))
    out["in_scope"] = bool(out["linearly_stable"] and out["twist_ok"] and out["away_from_0_and_half"]
                           and out["enough_turns"] and out["on_a_line"] is False)
    return out


def primitive_of(prep):
    """K (number of circuits of a shorter orbit that the record makes), the whole numbers m and
    the mismatches of the state at T / K, by experiments/105_refine_geometry/g06_primitive.work.
    Needs the stability angles and Krein signs only."""
    import g06_primitive as g6
    tw = prep["twist"]
    om = tw.get("omega") or (tw.get("unreliable") or {}).get("omega")
    sg = tw.get("sigma") or (tw.get("unreliable") or {}).get("sigma")
    r = g6.work({"set": uf.SOURCE, "orb": prep["orb"], "twist": {"omega": om, "sigma": sg}})
    return {"K": int(r["prim_mult"]), "m": [int(r["m_1"]), int(r["m_2"])],
            "mismatch_at_T_over_K": {str(k): float(r[f"mismatch_K{k}"]) for k in range(2, 7)}}


def label_context(orb):
    """mu (largest multiplier modulus of the reduced monodromy matrix) and the dimension of the
    normal space, by experiments/100_label_repair/label_v2.orbit_context."""
    import label_v2 as V2
    return V2.orbit_context(orb)


def level_shifts(orb, rhos, n, base_seed):
    """Median and largest level shift of n draws of the frozen sampler at each rho (a draw
    integrates the reference orbit to its base point and nothing else)."""
    out = {}
    for j, rho in enumerate(rhos):
        s = [nb.sample_neighbour(orb, rho, 900 + j, k, int(base_seed), "uniform")[1]["level_shift"] for k in range(n)]
        out["%g" % rho] = {"median": float(np.median(s)), "max": float(np.max(s))}
    return out


# ------------------------------------------------------------------------------------------------
# neighbour run with label v2, the linearised excursion dropped
# ------------------------------------------------------------------------------------------------
def neighbour_blind(job):
    """The frozen neighbour worker (run_regular_test.neighbour_work), then outcome label v2 at
    every horizon of the job (experiments/100_label_repair/label_v2.py, candidate "c", unchanged).
    The record keeps the labels under "label_v2" and the base label under "base_label"; the
    linearised excursion that the label needed is NOT kept."""
    import label_v2 as V2
    guard_not_test(job["orb"]["id"])
    res = rrt.neighbour_work(job)
    hs = [int(h) for h in job["cfg"]["horizons"]]
    if res.get("status") != "error":
        try:
            t0 = time.process_time()
            res["linear"] = V2.neighbour_linear(job["orb"], res, int(job["cfg"]["base_seed"]), hs, mu=float(job["mu"]))
            res["label_v2"] = {str(h): V2.label(res, h, {"mu": float(job["mu"])}) for h in hs}
            res["base_label"] = {str(h): V2.base_label(res, h) for h in hs}
            res["cpu_linear"] = time.process_time() - t0
        except Exception as exc:  # noqa: BLE001
            res["label_error"] = repr(exc)[:300]
        res.pop("linear", None)
    return res


def share_curve(rows, ladder, horizon):
    """Per rung: counts of every label v2 and the share of 'regular_near' (every sampled
    neighbour counts in the denominator)."""
    import label_v2 as V2
    by = {}
    for r in rows:
        by.setdefault(int(r["rho_index"]), []).append(r)
    out = []
    for j, rho in enumerate(ladder):
        rs = by.get(j, [])
        labs = [(r.get("label_v2") or {}).get(str(int(horizon)), "fail") for r in rs]
        cnt = {k: labs.count(k) for k in V2.LABELS}
        out.append({"rho_index": j, "rho": float(rho), "n": len(rs), **cnt,
                    "share": (cnt["regular_near"] / len(rs)) if rs else None,
                    "level_shift_median": float(np.median([r.get("level_shift", np.nan) for r in rs])) if rs else None,
                    "cpu_mean": float(np.mean([r.get("cpu_integrate", 0.0) + r.get("cpu_indicators", 0.0) for r in rs])) if rs else None,
                    "periods_mean": float(np.mean([r.get("t_end", 0.0) for r in rs])) if rs else None})
    return out


def rho50_of(curve, censor_factor=3.0):
    """rho_50 as rfi.neighbourhood.regular_radius reads the share curve (lowest downward crossing
    of 1/2, interpolated in log rho), with the campaign's coding of a censored radius:
    code -1 (below the ladder: value smallest rung / factor), +1 (above: largest rung x factor)."""
    rows = [{"rho": c["rho"], "share": c["share"]} for c in curve if c["share"] is not None]
    r = nb.regular_radius(rows, level=0.9)["rho_50"]
    if r is None:
        return rows[-1]["rho"] * censor_factor, 1
    if r == 0.0:
        return rows[0]["rho"] / censor_factor, -1
    return float(r), 0


def fall_of(curve):
    """The fall of a share curve: (index of the last rung with share >= 0.9 before the first rung
    below 0.9, index of the nearest later rung with share <= 0.1), or None when there is none."""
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
