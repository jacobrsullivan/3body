"""Experiment 090: shared code of the replication of H-graded (Amendment 1, plan:
notes/06_amendment_1_replication_plan.md).

Nothing here holds a number of the test. The numbers of the specification are in
config_replication.json; thresholds, stops, tolerances, refinement and score settings are read
from the frozen file experiments/080_lockbox/config_lockbox.json (checked against its SHA-256).

The frozen pipeline is imported read-only and its workers are called unchanged:
  run_regular_test.label_work      labeller A, rung 0
  run_regular_test.prep_work       closure, refinement, label of the state used, twist, scores,
                                   orbit scales (stage "prep" of experiment 080)
  run_regular_test.neighbour_work  one neighbour of rfi.neighbourhood (stage "neighbours")
  lockbox_lib.label_thresholds / summarise_orbit / rho50_coded, analyse_lockbox.boot / spearman

No file of experiments/080_lockbox, src/rfi or src/rfi_b is written, and no bytecode cache is
created beside them (PYTHONDONTWRITEBYTECODE is set here before they are imported).
RFI_UNSEAL_LOCKBOX is never set and never read by this folder.
"""
from __future__ import annotations

import os
import sys

os.environ["PYTHONDONTWRITEBYTECODE"] = "1"      # inherited by the worker processes
sys.dont_write_bytecode = True

import copy  # noqa: E402
import json  # noqa: E402
import math  # noqa: E402
import pathlib  # noqa: E402
import platform  # noqa: E402
import time  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DIR080 = ROOT / "experiments" / "080_lockbox"
for _p in (str(ROOT / "src"), str(DIR080)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

import lockbox_lib as pl  # noqa: E402  (sets one thread per process before numpy is imported)

import numpy as np  # noqa: E402

import run_regular_test as rrt  # noqa: E402  (frozen; imported, never edited)
from rfi import catalog, continuation as co, dynamics as dyn, jobs, labels  # noqa: E402,F401
from rfi import neighbourhood as nb, normal_form as nf  # noqa: E402

SETS = ("R1", "R2", "R3")                       # Amendment 1 (config_replication.json)
SETS_AMENDMENT3 = ("R2b", "R4")                 # Amendment 3 (config_amendment3.json)
ALL_SETS = SETS + SETS_AMENDMENT3
MAX_WORKERS = 4                                 # default ceiling (the Amendment 1 runs)
HARD_MAX_WORKERS = 8                            # a config may raise the ceiling to at most this ("max_workers")
SEALED_RUN_DIR = ROOT / "results" / "080_lockbox"      # never opened unless R1 is authorised


# ---------------------------------------------------------------------------------------------
# process rules
# ---------------------------------------------------------------------------------------------
def be_nice(level):
    """Raise the niceness of this process (and of the workers it starts) to at least `level`."""
    try:
        cur = os.nice(0)
        if cur < level:
            os.nice(level - cur)
        return os.nice(0)
    except OSError:
        return None


def default_config(set_name):
    """The config file a set is defined in."""
    return HERE / ("config_amendment3.json" if set_name in SETS_AMENDMENT3 else "config_replication.json")


def n_workers(rcfg, asked=None):
    w = int(asked if asked is not None else rcfg["workers"])
    cap = min(HARD_MAX_WORKERS, int(rcfg.get("max_workers", MAX_WORKERS)))
    if w < 1 or w > cap:
        sys.exit(f"REFUSED: {w} workers; this experiment runs with 1 to {cap} worker processes")
    return w


# ---------------------------------------------------------------------------------------------
# configs
# ---------------------------------------------------------------------------------------------
def load_config(path):
    path = pathlib.Path(path).resolve()
    return json.loads(path.read_text()), path, pl.sha256(path)


def frozen_config(rcfg):
    """The frozen configuration of experiment 080, refused when its SHA-256 differs from the one
    this experiment was written against or from the entry of FREEZE_MANIFEST.txt."""
    f = ROOT / rcfg["frozen_config"]["file"]
    sha = pl.sha256(f)
    if sha != rcfg["frozen_config"]["sha256"]:
        sys.exit(f"REFUSED: {f} has SHA-256 {sha}, not the one in the replication config")
    man = (DIR080 / "FREEZE_MANIFEST.txt").read_text().split()
    if sha not in man:
        sys.exit(f"REFUSED: {f} is not the file listed in FREEZE_MANIFEST.txt")
    return json.loads(f.read_text())


def effective_config(rcfg, frozen):
    """A config in the layout of experiment 080 (so that its functions can be called unchanged):
    the frozen file with the neighbour count of the specification and without the extra
    neighbours, the mode-wise draw and the re-checks. Numbers that the specification repeats are
    asserted equal to the frozen ones."""
    cfg = copy.deepcopy(frozen)
    spec_ladder = [float(r) for r in rcfg["o3"]["rho_ladder"]]
    if spec_ladder != [float(r) for r in frozen["o3"]["rho_ladder"]] or len(spec_ladder) != 9:
        sys.exit("REFUSED: the ladder of the replication config is not the frozen nine-rung ladder")
    if float(rcfg["analysis"]["censor_factor"]) != float(frozen["analysis"]["censor_factor"]):
        sys.exit("REFUSED: censor_factor differs from the frozen config")
    fb, rb = frozen["analysis"]["bars"]["h_graded"], rcfg["analysis"]["bar"]
    for k in ("min_difference", "lower_bound_above", "min_orbits", "max_censored_share"):
        if float(fb[k]) != float(rb[k]):
            sys.exit(f"REFUSED: bar number {k} differs from the frozen H-graded bar")
    cfg["config_name"] = rcfg["config_name"]
    cfg["o3"]["n_neighbours"] = int(rcfg["o3"]["n_neighbours"])
    cfg["o3"]["extra"] = {"n": int(rcfg["o3"]["extra_neighbours_at_y_rho"]), "base_seed": frozen["o3"]["extra"]["base_seed"]}
    cfg["workers"] = {"neighbours": int(rcfg["workers"]), "other": int(rcfg["workers"])}
    for k in ("recheck_tol", "recheck_mp", "modewise"):
        cfg[k] = dict(cfg[k], enabled=False)
    missing = set(nb.DEFAULT_CONFIG) - set(cfg["o3"]["run"])
    if missing:
        sys.exit(f"REFUSED: frozen o3.run lacks {sorted(missing)}")
    return cfg


def horizon_of(set_cfg, t_star=None):
    """(N, mid) in periods of the orbit. Rule 'fixed': the two numbers of the config. Rule
    'scale_free': N = max(min_periods, round(numerator / T*)), mid = N // 2 (N / 2 for even N;
    the floor for odd N, because a horizon is a whole number of periods)."""
    h = set_cfg["horizon"]
    if h["rule"] == "fixed":
        return int(h["n_periods"]), int(h["mid"])
    if h["rule"] == "scale_free":
        n = max(int(h["min_periods"]), int(round(float(h["numerator"]) / float(t_star))))
        return n, n // 2
    raise ValueError(f"unknown horizon rule {h['rule']}")


def run_cfg_for(cfg, n_periods, mid):
    c = dict(cfg["o3"]["run"])
    c["n_periods"] = int(n_periods)
    c["horizons"] = [int(mid), int(n_periods)]
    return c


# ---------------------------------------------------------------------------------------------
# run folders
# ---------------------------------------------------------------------------------------------
def set_dir(out_root, name):
    return pathlib.Path(out_root).resolve() / name


def open_run_folder(out, rcfg, cfg_path, cfg_sha, set_name, cfg_eff, script):
    """Create the folder of one set, or refuse when it was started with another config."""
    out.mkdir(parents=True, exist_ok=True)
    code = {f.name: pl.sha256(f) for f in sorted(HERE.glob("*.py"))}
    code.update({f"080/{f}": pl.sha256(DIR080 / f) for f in ("run_regular_test.py", "lockbox_lib.py", "analyse_lockbox.py")})
    code.update({f"rfi/{q.name}": pl.sha256(q) for q in sorted((ROOT / "src" / "rfi").glob("*.py"))})
    used = {"set": set_name, "config": rcfg, "config_file": str(cfg_path), "config_sha256": cfg_sha,
            "effective_config_080_layout": cfg_eff, "frozen_config_sha256": rcfg["frozen_config"]["sha256"],
            "specification_sha256_now": pl.sha256(ROOT / rcfg["specification"]["file"]),
            "code_sha256": code, "python": sys.version.split()[0], "platform": platform.platform(),
            "unseal_variable_set": bool(os.environ.get("RFI_UNSEAL_LOCKBOX"))}
    prev = out / "config_used.json"
    if prev.exists():
        old = json.loads(prev.read_text())
        if old.get("config_sha256") != cfg_sha:
            sys.exit(f"REFUSED: {out} holds results made with another config ({old.get('config_sha256', '?')[:12]}); "
                     "use a new output folder.")
        changed = sorted(k for k, v in code.items() if old.get("code_sha256", {}).get(k) != v)
        if changed:
            print(f"WARNING: code changed since this folder was started: {changed}", flush=True)
            used["code_changed_during_run"] = sorted(set(old.get("code_changed_during_run", []) + changed))
        elif old.get("code_changed_during_run"):
            used["code_changed_during_run"] = old["code_changed_during_run"]
    pl.write_json(prev, used)
    return used


def log_stage(out, script, stage, t0, info):
    entry = {"script": script, "stage": stage, "wall_seconds": time.time() - t0,
             "started": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(t0)),
             "load_average": list(os.getloadavg()), "nice": os.nice(0), "info": info}
    with (out / "stages.jsonl").open("a") as fh:
        fh.write(json.dumps(nf.jsonable(entry), default=str) + "\n")
    return entry


# ---------------------------------------------------------------------------------------------
# the seeded walk (R1 and R3)
# ---------------------------------------------------------------------------------------------
def seeded_order(ids, seed):
    """The draw of the specification ('drawn with seed 20261225 from the sorted ids'), made
    explicit: sort the ids as strings, shuffle them with numpy.random.default_rng(seed)
    .permutation, and walk the shuffled list. Returns the shuffled list."""
    ids = sorted(str(i) for i in ids)
    if len(set(ids)) != len(ids):
        raise ValueError("ids are not unique")
    perm = np.random.default_rng(int(seed)).permutation(len(ids))
    return [ids[i] for i in perm]


def twist_ok(prep_row):
    """'Computable twist': the prep job ran, rfi.normal_form reports status 'ok' (frozen
    thresholds res_tol and err_tol) and S4 exists."""
    return bool(prep_row and prep_row.get("status") == "ok"
                and (prep_row.get("twist") or {}).get("status") == "ok"
                and (prep_row.get("scores") or {}).get("S4_combined") is not None)


def label_work(item):
    return rrt.label_work(item)


def prep_work(item):
    return rrt.prep_work(item)


def neighbour_work(job):
    return rrt.neighbour_work(job)


def walk_and_prepare(order, recs_by_id, sbin_of, cfg, out, n_want, pool_initial, pool_step, workers,
                     label_stage=True):
    """Walk the shuffled list: label (optional) and prepare the first `pool` orbits, count those
    with a computable twist, enlarge the pool by pool_step until n_want are found or the list is
    exhausted. The selection is the first n_want orbits of the walk with a computable twist; it
    does not depend on the pool sizes, which only decide how much is computed.
    sbin_of(id, label_row or None) -> 0 / 1 is the S_bin passed to the frozen prep worker."""
    pool = min(int(pool_initial), len(order))
    info = {"pools": []}
    while True:
        ids = order[:pool]
        lab = {}
        if label_stage:
            pl.drop_error_lines(out / "labels.jsonl", key="verdict")
            items = [{"id": i, "rec": rrt.slim_rec(recs_by_id[i]), "cfg": cfg["labels"]} for i in ids]
            li = jobs.run(label_work, items, out / "labels.jsonl", workers=workers, chunksize=1, log_every=20)
            lab = {r["id"]: r for r in pl.read_jsonl(out / "labels.jsonl")}
        else:
            li = None
        pl.drop_error_lines(out / "prep.jsonl")
        items = [{"id": i, "rec": rrt.slim_rec(recs_by_id[i]), "cfg": cfg, "S_bin": int(sbin_of(i, lab.get(i)))}
                 for i in ids]
        pi = jobs.run(prep_work, items, out / "prep.jsonl", workers=workers, chunksize=1, log_every=20)
        prep = {r["id"]: r for r in pl.read_jsonl(out / "prep.jsonl")}
        n_ok = sum(twist_ok(prep.get(i)) for i in ids)
        info["pools"].append({"pool": pool, "labels": li, "prep": pi, "with_computable_twist": n_ok})
        if n_ok >= n_want or pool >= len(order):
            break
        pool = min(pool + int(pool_step), len(order))
    info["pool_final"] = pool
    return lab, prep, info


# ---------------------------------------------------------------------------------------------
# R2: one orbit of hristov/stab971 with its stored twist (experiment 061)
# ---------------------------------------------------------------------------------------------
def stored_twist_final(row, cfg):
    """The stored raw twist of experiment 061 (thresholds off) with the frozen thresholds
    applied through rfi.normal_form.apply_thresholds (a copy; the stored file is not changed)."""
    tw = row.get("twist")
    if not tw:
        return None
    sc = cfg["scores"]
    return nf.apply_thresholds(copy.deepcopy(tw), res_tol=sc["res_tol"], err_tol=sc["err_tol"])


def r2_prep_work(item):
    """Reference state, scores from the STORED twist data, and orbit scales of one R2 orbit.
    Nothing here reads a neighbour result. The reference state is the catalogue state in double
    precision; when its closure in double precision is above set.closure_refine_above it is
    refined with rfi.continuation.FullStateProblem (period and rotation angle held) and the
    refined state is used only if Newton converged, the closure improved and the state moved by
    at most refine.max_state_shift (the identity check of experiment 080); what was done is
    recorded.
    Amendment 3 (set R2b): closure_refine_above is null, so no state is ever refined (the
    reference state is the catalogue state, as it was for all 40 records of R2); the closure
    after one period is recorded, and an orbit whose closure exceeds set.closure_exclude_above
    gets followable = False ("not followable in double precision"): it is reported and no
    neighbour is run for it."""
    rec, cfg, sc_set = item["rec"], item["cfg"], item["set"]
    rc, sc = cfg["refine"], cfg["scores"]
    out = {"id": rec["id"], "masses": [float(m) for m in rec["masses"]], "dim": int(rec["dim"]),
           "T_star_catalogue": float(item["T_star"])}
    t_all = time.process_time()
    try:
        if out["dim"] != 2:
            raise ValueError("planar orbits only")
        masses = out["masses"]
        s_cat = dyn.flatten(rec["q0"], rec["v0"])
        T, th = float(rec["period"]), float(rec.get("relative_rotation") or 0.0)
        clo_cat = dyn.closure_error(s_cat, masses, T, 2, th)
        bound = sc_set.get("closure_refine_above")
        bound = None if bound is None else float(bound)
        ref = {"closure_catalogue": clo_cat, "bound": bound, "attempted": False, "accepted": False,
               "method": None, "tries": []}
        state, Tw, thw = s_cat, T, th
        if bound is not None and clo_cat > bound:
            ref["attempted"] = True
            info = {"method": "full_state_T_theta", "converged": False, "iters": None, "residual": None, "error": None}
            try:
                prob = co.FullStateProblem((("T", T), ("theta", th)), s_cat, np.asarray(masses, dtype=float))
                r = co.refine(prob, np.concatenate([s_cat, [T, th]]), masses, max_iter=int(rc["max_iter"]))
                y1 = np.asarray(r["y"], dtype=float)
                s1, T1, th1 = np.asarray(prob.state(y1, masses), dtype=float), float(prob.period(y1)), float(prob.theta(y1))
                info.update({"converged": bool(r["converged"]), "iters": int(r["iters"]),
                             "residual": float(r["residual"]), "error": r.get("error")})
                clo1 = dyn.closure_error(s1, masses, T1, 2, th1)
                shift = float(np.max(np.abs(s1 - s_cat)))
                ok = bool(info["converged"] and clo1 < clo_cat and shift <= rc["max_state_shift"])
                ref.update({**info, "closure_refined": clo1, "state_shift": shift, "period_shift": T1 - T,
                            "theta_shift": th1 - th})
                ref["tries"].append({"method": info["method"], "converged": info["converged"],
                                     "closure_refined": clo1, "state_shift": shift, "accepted": ok})
                if ok:
                    state, Tw, thw = s1, T1, th1
                    ref["accepted"] = True
            except Exception as exc:  # noqa: BLE001
                info["error"] = repr(exc)[:300]
                ref.update(info)
                ref["tries"].append({"method": info["method"], "converged": False, "error": info["error"],
                                     "accepted": False})
        ref["closure_used"] = dyn.closure_error(state, masses, Tw, 2, thw)
        ref["meets_bound"] = None if bound is None else bool(ref["closure_used"] <= bound)
        ref["state_used"] = "refined" if ref["accepted"] else "catalogue"
        excl = sc_set.get("closure_exclude_above")
        if excl is not None:
            ref["exclude_above"] = float(excl)
            out["followable"] = bool(math.isfinite(ref["closure_used"]) and ref["closure_used"] <= float(excl))
        out["refine"] = ref
        work = {"id": rec["id"], "dim": 2, "masses": masses, "q0": state[:6].reshape(3, 2).tolist(),
                "v0": state[6:].reshape(3, 2).tolist(), "period": Tw, "relative_rotation": thw}
        out["work"] = work
        # label of record: the one stored by experiment 061 (labeller A, rung 0, catalogue state)
        lab = dict(item["stored_label"])
        lab["source"] = "experiment 061 (stored); labeller A at rung 0 on the catalogue state"
        out["label"] = lab
        margin = lab.get("margin")
        out["S_bin"] = int(margin is not None and math.isfinite(margin) and margin > 0)
        # scores from the stored twist (thresholded copy made by the caller)
        tw = item["twist"]
        s = nf.scores(tw, q=int(sc["q"]), nu=float(sc["nu"]), q_twist=int(sc["q_twist"]))
        s["S0_margin_reduced_map"] = s["S0_margin"]
        s["S0_margin"] = margin          # the labeller's margin, as in stage prep of experiment 080
        out["scores"] = s
        raw = item.get("scores_raw_061") or {}
        out["scores_vs_stored_scores_raw"] = {
            k: (None if (s.get(k) is None or raw.get(k) is None) else abs(s[k] - raw[k]) / max(abs(raw[k]), 1e-300))
            for k in ("S1_resdist", "S2_twist_reach", "S3_nf_radius", "S4_combined", "S5_twist_cond")}
        keep = {k: tw.get(k) for k in ("status", "res_tol", "err_tol", "omega", "sigma", "tau", "det_tau_hat",
                                       "tau_err_rel", "tau_cond_inv", "action_unit", "h2_max", "h3_max", "delta4",
                                       "delta4_k", "margin", "period", "relative_rotation", "energy",
                                       "angular_momentum", "closure", "refine", "sympl_defect_rel")}
        keep["source"] = "results/061_twist_stab971/stab971.jsonl (stored; thresholds applied here)"
        out["twist"] = keep
        if tw.get("status") == "ok":
            out["twist"]["s2_detail"] = rrt._s2_detail(tw, int(sc["q_twist"]))
        orb = nb.prepare_orbit(work, tol=cfg["o3"]["run"]["tol"])
        out["orb"] = orb
        m = np.asarray(masses)
        out["features"] = {"Tstar": orb["scale_free_period"],
                           "Tstar_times_M_2p5": orb["scale_free_period"] * float(m.sum()) ** 2.5,
                           "dmin_over_rmax": orb["d_min"] / orb["r_max"],
                           "m1_over_m3": masses[0] / masses[2], "m2_over_m3": masses[1] / masses[2],
                           "steps_per_period": orb["steps_per_period"]}
        n, mid = horizon_of(sc_set, item["T_star"])
        out["horizon"] = {"n_periods": n, "mid": mid}
        out["status"] = "ok"
    except Exception as exc:  # noqa: BLE001
        out["status"] = "error"
        out["error"] = repr(exc)[:400]
    out["cpu_prep"] = time.process_time() - t_all
    return nf.jsonable(out)


# ---------------------------------------------------------------------------------------------
# cost estimate (050 README section 10); used for planning only
# ---------------------------------------------------------------------------------------------
def cost_estimate(orbits, rcfg):
    """Predicted CPU seconds per orbit if every neighbour lives to the end:
    n_rho * n_neighbours * [N * steps_per_period * ratio * k_step + S * (N + mid) * k_sample].
    orbits: list of dicts with id, n_periods, mid, steps_per_period, samples_per_period."""
    cm = rcfg["cost_model"]
    n_nb = len(rcfg["o3"]["rho_ladder"]) * int(rcfg["o3"]["n_neighbours"])
    rows = []
    for o in orbits:
        integ = o["n_periods"] * o["steps_per_period"] * cm["neighbour_steps_over_reference_steps"] * cm["k_step_seconds"]
        ind = o["samples_per_period"] * (o["n_periods"] + o["mid"]) * cm["k_sample_seconds"]
        rows.append({"id": o["id"], "n_periods": o["n_periods"], "steps_per_period": o["steps_per_period"],
                     "samples_per_period": o["samples_per_period"], "cpu_seconds_per_neighbour": integ + ind,
                     "cpu_seconds": n_nb * (integ + ind)})
    tot = float(sum(r["cpu_seconds"] for r in rows))
    return {"model": "experiments/050_o3_dev/README.md section 10 (all neighbours alive to the end)",
            "neighbours_per_orbit": n_nb, "orbits": rows, "cpu_seconds_total": tot, "cpu_hours_total": tot / 3600.0,
            "budget_cpu_hours": cm["budget_cpu_hours"], "over_budget": bool(tot / 3600.0 > cm["budget_cpu_hours"])}


# ---------------------------------------------------------------------------------------------
# reading a prepared set
# ---------------------------------------------------------------------------------------------
def read_set(out):
    f = out / "set.json"
    if not f.exists():
        sys.exit(f"{f} not found: run prepare_sets.py for this set first")
    s = json.loads(f.read_text())
    prep = {r["id"]: r for r in pl.read_jsonl(out / "prep.jsonl")}
    return s, prep


def expected_neighbours(cfg):
    return len(cfg["o3"]["rho_ladder"]) * int(cfg["o3"]["n_neighbours"])


# ---------------------------------------------------------------------------------------------
# Amendment 3: a run under a CPU budget (set R2b)
# ---------------------------------------------------------------------------------------------
def neighbour_cpu_seconds(rows):
    """CPU seconds of neighbour results as the workers measured them (integration + indicators)."""
    return float(sum(r.get("cpu_integrate", 0.0) + r.get("cpu_indicators", 0.0) for r in rows))


def next_batch(order, done, est_seconds, remaining_seconds, max_orbits):
    """The next orbits of `order` (ids, the set order) that are not in `done`: as many
    consecutive ones as the cost estimate says fit into the remaining budget, at least one and
    at most max_orbits. Near the end of the budget the batches therefore shrink to one orbit,
    and the budget is overshot by less than the cost of one orbit plus the error of the estimate
    of the others in the last batch."""
    rest = [i for i in order if i not in done]
    batch, acc = [], 0.0
    for i in rest:
        if batch and (len(batch) >= int(max_orbits) or acc + est_seconds[i] > remaining_seconds):
            break
        batch.append(i)
        acc += est_seconds[i]
    return batch
