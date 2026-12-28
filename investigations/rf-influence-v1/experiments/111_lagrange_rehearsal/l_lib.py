"""Experiment 111: shared helpers. DEVELOPMENT PHASE (round 3 rehearsal); nothing is frozen.

What this module touches
------------------------
- Orbits of the family built by lagrange_family.py only: grid points and the 8 pilot members.
  It refuses (function `guard_not_test`) to prepare, predict or run any record whose id is a test
  candidate id (lag111-T...). No catalogue is loaded, RFI_UNSEAL_LOCKBOX is never set (this module
  refuses to run if it is), no file under data/*/sealed/ is opened, the candidate lists A and D of
  experiment 102 are not read.
- Frozen code is imported read-only and called unchanged (no bytecode is written beside it):
    experiments/080_lockbox/run_regular_test.py   label_work (labeller A, rung 0), prep_work
                                                  (closure, label of the state used, twist with the
                                                  frozen thresholds, orbit scales), neighbour_work
    src/rfi                                       neighbourhood, normal_form, dynamics, jobs
- Development code of round 3, imported read-only:
    experiments/100_label_repair/label_v2.py      outcome label v2 (candidate "c": c_l = 3, g = 3)
    experiments/105_refine_geometry/g01_cmodes.py mode projections c_j(phi), weights
    experiments/105_refine_geometry/g06_primitive.py   number of circuits K and the whole numbers m
    experiments/106_refine_judge/candidates.py    the candidate radii (rho_geo = P, rho_S2 = C1, ...)
"""
from __future__ import annotations

import os
import sys

os.environ["PYTHONDONTWRITEBYTECODE"] = "1"      # inherited by the worker processes
sys.dont_write_bytecode = True
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[_k] = "1"
if os.environ.get("RFI_UNSEAL_LOCKBOX"):
    raise SystemExit("REFUSED: RFI_UNSEAL_LOCKBOX is set. Experiment 111 is development work and never unseals.")

import hashlib  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import pathlib  # noqa: E402
import time  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "results" / "111_lagrange_rehearsal"
DIR080 = ROOT / "experiments" / "080_lockbox"
for _p in (ROOT / "src", DIR080, ROOT / "experiments" / "100_label_repair",
           ROOT / "experiments" / "105_refine_geometry", ROOT / "experiments" / "106_refine_judge", HERE):
    if str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

import lockbox_lib as pl  # noqa: E402  (frozen; sets one thread per process before numpy)

import numpy as np  # noqa: E402

import run_regular_test as rrt  # noqa: E402  (frozen; imported, never edited)
from rfi import dynamics as dyn, jobs, neighbourhood as nb, normal_form as nf  # noqa: E402,F401

import lagrange_family as lf  # noqa: E402

MAX_WORKERS = 4                         # ceiling set by the task
HORIZON = 2000                          # periods (decision 4 of round 3)
MID = 1000
BANNER = "DEVELOPMENT PHASE (experiment 111, rehearsal of the Lagrange family); nothing here is a test result."

#: scope condition of round 3 (decision 3 of the coordinator), numbers only
SCOPE = {"angle_min_distance": 0.003, "min_turns": 20.0, "line_order_cap": 4}


def workers(n):
    n = int(n)
    if not 1 <= n <= MAX_WORKERS:
        raise SystemExit(f"REFUSED: {n} workers; this experiment runs with 1 to {MAX_WORKERS} worker processes")
    return n


def guard_not_test(rid):
    if str(rid).startswith("lag111-T"):
        raise RuntimeError(f"REFUSED: {rid} is a test candidate; experiment 111 computes nothing on test candidates")


def frozen_config():
    """The frozen configuration of experiment 080, refused when it is not the file of the manifest."""
    f = DIR080 / "config_lockbox.json"
    sha = pl.sha256(f)
    if sha not in (DIR080 / "FREEZE_MANIFEST.txt").read_text().split():
        raise SystemExit(f"REFUSED: {f} is not the file listed in FREEZE_MANIFEST.txt")
    return json.loads(f.read_text()), sha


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
# preparation of one orbit with the frozen workers
# ------------------------------------------------------------------------------------------------
def prepare(rec, cfg):
    """Label of the record (labeller A, rung 0) and the frozen preparation, as
    experiments/090_replication/prepare_sets.py does for a record of liliao_large/roadmap_case2:
    label_work, then prep_work with S_bin = [margin of that label > 0]. Returns the prep row with
    the record label under "label_record"."""
    guard_not_test(rec["id"])
    slim = rrt.slim_rec(rec)
    lab = rrt.label_work({"id": rec["id"], "rec": slim, "cfg": cfg["labels"]})
    margin = lab.get("margin")
    s_bin = int(margin is not None and math.isfinite(margin) and margin > 0)
    out = rrt.prep_work({"id": rec["id"], "rec": slim, "cfg": cfg, "S_bin": s_bin})
    out["label_record"] = lab
    out["given"] = rec.get("given")
    return out


def scope_of(prep, K=1, m=(0, 0), horizon=HORIZON):
    """The scope condition of round 3 for one prepared orbit, from the orbit alone.
    Returns a dict of flags; "in_scope" is their conjunction. Angles are the stored ones of
    rfi.normal_form (turns per period, in (0, 1/2))."""
    import candidates as C
    lab = prep.get("label_record") or prep.get("label") or {}
    tw = prep.get("twist") or {}
    verdict = lab.get("verdict")
    out = {"verdict": verdict, "linearly_stable": verdict == "stable", "twist_status": tw.get("status"),
           "twist_ok": tw.get("status") == "ok", "angles": None, "away_from_0_and_half": None,
           "turns": None, "enough_turns": None, "on_a_line": None, "in_scope": False}
    om = tw.get("omega") or (tw.get("unreliable") or {}).get("omega")
    if om is None and lab.get("angles_turns"):
        om = sorted(min(a % 1.0, 1.0 - a % 1.0) for a in lab["angles_turns"])
    if om is not None and len(om) == 2:
        fold = [min(w % 1.0, 1.0 - w % 1.0) for w in om]
        out["angles"] = [float(w) for w in om]
        out["away_from_0_and_half"] = bool(all(w >= SCOPE["angle_min_distance"] and 0.5 - w >= SCOPE["angle_min_distance"]
                                               for w in fold))
        out["turns"] = [float(horizon * w) for w in fold]
        out["enough_turns"] = bool(min(out["turns"]) >= SCOPE["min_turns"])
        out["on_a_line"] = bool(C.sits_on_a_line(om, K, m, SCOPE["line_order_cap"]))
    out["in_scope"] = bool(out["linearly_stable"] and out["twist_ok"] and out["away_from_0_and_half"]
                           and out["enough_turns"] and out["on_a_line"] is False)
    out["short_horizon_only"] = bool(out["linearly_stable"] and out["twist_ok"] and out["away_from_0_and_half"]
                                     and out["on_a_line"] is False and out["enough_turns"] is False)
    return out


def primitive_of(prep):
    """K, m and the mismatches at T / K of experiments/105_refine_geometry/g06_primitive.py."""
    import g06_primitive as g6
    tw = prep["twist"]
    r = g6.work({"set": "lagrange111", "orb": prep["orb"], "twist": {"omega": tw["omega"], "sigma": tw["sigma"]}})
    return r


def predict(prep):
    """Every candidate radius of results/106_refine_judge/frozen_candidates.md for one prepared
    orbit whose twist status is "ok" (a L^b apart: it needs the 512-draw quantity L of experiment
    104, which this rehearsal does not compute). Returns a dict; no neighbour is used."""
    import candidates as C
    import g01_cmodes as g1
    guard_not_test(prep["id"])
    tw, orb = prep["twist"], prep["orb"]
    if tw.get("status") != "ok":
        return {"status": "abstain: twist status " + str(tw.get("status"))}
    om, sg = tw["omega"], [int(s) for s in tw["sigma"]]
    tau, U = np.asarray(tw["tau"], dtype=float), float(tw["action_unit"])
    t0 = time.process_time()
    pr = primitive_of(prep)
    K, m = int(pr["prim_mult"]), (int(pr["m_1"]), int(pr["m_2"]))
    mp_ = g1.mode_projections(orb, om)
    c, w = mp_["c"], mp_["w"]
    kap = mp_["kappa_1"] + mp_["kappa_2"]
    s2, pair = C.twist_reach(om, sg, tau, U, False)
    out = {
        "status": "ok", "K": K, "m": list(m),
        "mismatch_at_T_over_K": {str(k): pr[f"mismatch_K{k}"] for k in range(2, 7)},
        "kappa_1": mp_["kappa_1"], "kappa_2": mp_["kappa_2"], "kappa_exact": kap,
        "sigma_from_monodromy": mp_["sigma"], "sigma_equals_stored": bool(list(mp_["sigma"]) == sg),
        "on_a_line": bool(C.sits_on_a_line(om, K, m)),
        "rho_geo": C.rho_geo(om, sg, tau, U, c, w, K, m),                       # P
        "rho_S2": C.rho_S2(om, sg, tau, U, kap),                                # C1
        "rho_cov_c": C.rho_cov(om, sg, tau, c, w, C.COV_C_TUNED),
        "rho_self": C.rho_self(om, sg, tau, U, kap),
        "rho_geo_K1": C.rho_geo(om, sg, tau, U, c, w, 1, (0, 0)),               # reading: one circuit
        "rho_geo_no_fraction": C.rho_geo(om, sg, tau, U, c, w, K, m, 1.0, 1.0, 1.0),
        "rho_tw": C.rho_tw(tau, kap),
        "S2": s2, "S2_pair_k1_k2_k0_mode": list(pair) if pair else None,
    }
    # which line limits P for most rays (diagnostic only; nothing is tuned with it)
    tau_hat = tau * U
    amp, wt = C.ray_amplitudes(c, w, C.fixed_directions(C.GEO_SEED, C.GEO_NDIR), C.GEO_PHASE_STEP)
    a = 2.0 * math.pi * amp * np.asarray(sg, dtype=float)[None, :] / U
    frac = {1: C.GEO_F12, 2: C.GEO_F12, 3: C.GEO_F3, 4: C.GEO_F4}
    lines = C.primitive_lines(om, K, m)
    lev = np.array([(a @ ((tau_hat[0, :] * k1 + tau_hat[1, :] * k2) / d)) / frac[o] for k1, k2, _n, d, o in lines])
    best = lev.argmax(axis=0)
    lam = 1.0 / out["rho_geo"] ** 2 if math.isfinite(out["rho_geo"]) and out["rho_geo"] > 0 else math.nan
    hit = lev.max(axis=0) >= lam * (1 - 1e-9)
    share = {}
    for i in np.unique(best[hit]):
        k1, k2, n, d, o = lines[int(i)]
        share["%d,%d,%d" % (k1, k2, n)] = {"weight": float(wt[hit][best[hit] == i].sum()), "d": float(d), "order": int(o)}
    out["lines_reached_by_the_first_half_of_the_rays"] = dict(sorted(share.items(), key=lambda kv: -kv[1]["weight"]))
    out["cpu_seconds"] = time.process_time() - t0
    return out


# ------------------------------------------------------------------------------------------------
# label v2 on stored neighbour rows
# ------------------------------------------------------------------------------------------------
def neighbour_with_linear(job):
    """The frozen neighbour worker, then the linear excursion that label v2 needs, stored in the
    record as record["linear"] (experiments/100_label_repair/label_v2.py, 'What the label needs')."""
    import label_v2 as V2
    guard_not_test(job["orb"]["id"])
    res = rrt.neighbour_work(job)
    if res.get("status") != "error":
        try:
            t0 = time.process_time()
            res["linear"] = V2.neighbour_linear(job["orb"], res, int(job["cfg"]["base_seed"]),
                                                [int(h) for h in job["cfg"]["horizons"]], mu=float(job["mu"]))
            res["cpu_linear"] = time.process_time() - t0
        except Exception as exc:  # noqa: BLE001
            res["linear_error"] = repr(exc)[:300]
    return res


def share_curve(rows, ladder, horizon, mu):
    """Per rung: counts of every label v2 and the share of 'regular_near' (every sampled neighbour
    counts in the denominator)."""
    import label_v2 as V2
    by = {}
    for r in rows:
        by.setdefault(int(r["rho_index"]), []).append(r)
    out = []
    for j, rho in enumerate(ladder):
        rs = by.get(j, [])
        labs = [V2.label(r, horizon, {"mu": mu}) for r in rs]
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
