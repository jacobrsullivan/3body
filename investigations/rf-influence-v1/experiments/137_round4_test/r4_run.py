"""Experiment 137: the run stages of the round-4 test pipeline (INTERFACE.md section 3).

STATUS ON 27 DECEMBER 2026: DEVELOPMENT PHASE of round 4. Nothing here is frozen, and this script
has been run on development orbits only (config_rehearsal.json). With a config of phase "test"
every stage refuses unless ROUND4_FREEZE_MANIFEST.txt exists, holds, has the SHA-256 given with
--manifest-sha256, that SHA-256 stands in LOGBOOK.md, and the config given with --config is the
file config_round4.json of this folder with the checksum that the manifest lists for it
(r4_lib.check_freeze). A second lock
refuses every round-4 list, every id beginning r4n1, r4n2, r4n3, r4k or r4u4 and every pilot file
whatever the config says (r4_lib.refuse_blind_path, refuse_r4_ids, worker_guard).

    PY=.env/bin/python; E=experiments/137_round4_test
    $PY -B $E/r4_run.py --config $E/config_rehearsal.json --stage predict --set Kdev --workers 4
    $PY -B $E/r4_run.py --config C --stage <stage> [--set S] [--workers n] [--manifest-sha256 M] [--anchor A]

Without --set a stage of a set is run for every set in the order `order_of_sets` of the config.

Stages, in their order
    standins        (rehearsal only) the stand-in list of a set from the round-3 test record
    predict    1a   the walk in draw order over the candidates block: labeller A, the frozen
                    preparation, closure after it, the N2 hierarchy flag, scope, K and m,
                    r4_rule.predict (seed 1 and seed 2), level shifts, strata; quotas and search
                    limits of r4_lib.effective_plan. Writes labels.jsonl, prep.jsonl, predict.jsonl,
                    selection.json, second_input.jsonl
    second_code 1b  the second code as a separate process: second_code.csv, second_code.log
    seal       1c   predictions.csv and predictions.sha256 (nine lines; the SHA-256 of those lines
                    is the SEAL of the set, printed here)
    anchor     1d   (run) seals_anchor.json, after the seal of every set that is run
                    THE COORDINATOR LOGS THE SEALS AND THE SHA-256 OF THE ANCHOR. Every later
                    stage needs --anchor.
    neighbours  2   32 neighbours per rung, 2,000 periods read at 1,000 and 2,000; the frozen worker
    recheck     3   every k that is a multiple of 8 again at tolerance 1e-15
    tables      4   orbit_table.csv, share_curves.csv, tables_meta.json
    horizon_plan 5  (N1, N2, N3) the rung plan of lock section 7
    cost        6   (run) the second decision point of lock section 10: cost_after_main.json
    long        7   (N1, N2, N3) one run per planned neighbour to the long horizon
    recheck_long 8  (N1, N2, N3) every k that is a multiple of 8 of the long runs at 1e-15
    horizon_tables 9  horizon_table.csv, horizon_neighbours.csv, share_curves_long.csv
    analyse    10   hands over to r4_analyse.py --config C --set S --anchor A
    conclude   11   (run) hands over to r4_conclude.py --config C --anchor A

The seal. A start of predict, second_code or seal that finds predictions.sha256 computes nothing:
it assembles the selection and the predictions again from the stored rows, compares them with
the recorded checksums, rewrites nothing when they are equal and stops when they differ. A sealed
prediction is never computed again and never replaced.

Selection (lock section 4.1). Groups, from the orbit alone: in_scope; short_horizon;
out_of_scope_other; linearly_unstable; undecided; not_closed; not_built; prep_failed;
predict_failed. Roles, which are the quota keys: deciding (in scope; N2: and not hierarchical),
hierarchical_in_scope (N2 only), linearly_unstable. The candidates are walked in draw order. An
orbit is taken into a role that has a quota while that role is not full. The walk stops at the
earliest candidate at which every quota that is waited for is full. A role with a search limit L
is waited for only among the earliest L candidates; its orbits met before the walk stops are still
taken. If the list ends first, the set consists of the orbits taken. No filter on labels. The walk
is computed in pools of fixed size; the candidates walked, the orbits selected and every count are
those up to the stop.

Job stages (neighbours, recheck, long, recheck_long). A job that the frozen job runner hands back
as lost is run again in pieces within the same start. A start that ends with a job lost, with
status "error" or without its linear excursion writes its end into stages.jsonl with the mark
`ended_with_jobs_in_error` and exits with code 1; the stage is over after one start without that
mark or after three starts with it (PROTOCOL_ROUND3.md 8.4). Every job stage appends the SHA-256
of its record file to <root>/chain.jsonl when it ends.
"""
from __future__ import annotations

import argparse
import collections
import json
import math
import pathlib
import re
import shlex
import subprocess
import sys
import time

sys.dont_write_bytecode = True
import r4_lib as RL  # noqa: E402
from r4_lib import HERE, ROOT  # noqa: E402

SCRIPT = "r4_run.py"
SET_STAGES = ("standins", "predict", "second_code", "seal", "neighbours", "recheck", "tables", "horizon_plan", "long",
              "recheck_long", "horizon_tables", "analyse")
RUN_STAGES = ("anchor", "cost", "conclude")
STAGES = ("standins", "predict", "second_code", "seal", "anchor", "neighbours", "recheck", "tables", "horizon_plan", "cost",
          "long", "recheck_long", "horizon_tables", "analyse", "conclude")
BEFORE_THE_ANCHOR = ("standins", "predict", "second_code", "seal", "anchor")
HORIZON_STAGES = ("horizon_plan", "long", "recheck_long", "horizon_tables")
POOL_INITIAL, POOL_STEP = 32, 16          # fixed, so that selection.json does not depend on the number of workers
SELECTABLE = ("in_scope", "linearly_unstable")
SELECTION_RULE = __doc__.split("Selection (lock section 4.1).")[1].split("Job stages")[0].strip()

# predictions.csv: the columns of INTERFACE.md 5.1 in their order; the family columns follow
COL_IDENTITY = ["set", "orbit_id", "draw_index", "selection_index", "group", "role", "deciding", "n_periods", "mid",
                "horizon_list", "horizon_rank", "n_periods_long"]
COL_CLOSURE = ["closed_by_preparation", "closure_generated", "closure_used", "refine_accepted", "verdict", "linearly_stable",
               "margin_state_used", "mu", "twist_status"]
COL_SCOPE = ["in_scope", "out_of_scope_only_turns", "scope_linearly_stable", "scope_twist_ok", "scope_off_line",
             "scope_angle_margin", "scope_turns", "angle_distance_min", "turns_min", "turns_band"]
COL_RECORD = ["m1", "m2", "m3", "T", "relative_rotation", "steps_per_period"]
COL_INPUTS = ["omega_1", "omega_2", "sigma_1", "sigma_2", "tau_11", "tau_12", "tau_21", "tau_22", "action_unit", "K", "m_1",
              "m_2", "km_agree", "K_A", "K_B", "K_C"]
COL_LIBRARY = ["prediction_kind", "abstain_reason", "P_R", "P_V", "rho_geo", "rho_res", "E_perp", "cap", "rho_S2", "cap_binds_R",
               "cap_binds_V", "rho_geo_infinite", "rho_res_infinite", "definite_carrier_R", "carrier_R", "carrier_R_order",
               "carrier_R_class", "carrier_V", "carrier_V_order", "carrier_V_class", "ill_conditioned_R", "ill_conditioned_V",
               "conditioning_factor_R", "conditioning_factor_V", "on_a_line", "kappa_exact", "eig_miss", "sigma_equals_stored",
               "turning_points", "turning_points_reported_apart", "library", "library_sha256"]
COL_CLOUD2 = ["P_R_cloud2", "P_V_cloud2", "rho_geo_cloud2", "rho_res_cloud2", "E_perp_cloud2", "cap_binds_R_cloud2",
              "cap_binds_V_cloud2", "cloud2_missing"]
COL_SECOND = ["second_status", "second_case", "P_R_second", "P_V_second", "rho_geo_second", "rho_res_second", "E_perp_second",
              "second_rel_diff", "second_beyond_T_text", "second_only_one_code", "second_version", "second_sha256"]
COL_FLAGS = ["large_displacement_R", "large_displacement_V", "level_shift_median_R", "level_shift_median_V",
             "level_shift_rung_R", "level_shift_rung_V", "krein_signs"]
HIERARCHY_COLUMNS = ["hierarchical", "h_min_outer_over_inner", "near_threshold", "light_pair_turns_in_rotating_frame"]
NOT_IN_CSV = ("id", "status", "error")          # and every key that begins cpu_: run times stay in predict.jsonl
SECOND_FROM = {"second_status": "status", "second_case": "case", "P_R_second": "P_R_s1", "P_V_second": "P_V_s1",
               "rho_geo_second": "rho_geo_s1", "rho_res_second": "rho_res_s1", "E_perp_second": "E_perp_s1"}
SECOND_RADII = ("P_R_second", "P_V_second", "rho_geo_second", "rho_res_second")


def family_column_names(sc):
    cols = list(sc["labels"]["columns"])
    st = sc.get("strata") or {}
    plays = sc["plays"]
    if plays == "N2":
        cols += [n for n in ("eps_sign", "abs_eps_band", "closest_pair") if n in st] + HIERARCHY_COLUMNS
    else:
        cols += [n for n in st if n not in cols]
    return cols


# ---------------------------------------------------------------------------------------------
# numbers of the config against the code
# ---------------------------------------------------------------------------------------------
def check_numbers(cfg, frozen):
    """Every number of the measurement, of the scope and of K and m that the config states must
    be the number that the code uses."""
    import r3_predict as P3
    import r4_rule as R
    import r4_tables as T
    T.check_label_numbers(cfg)
    bad = {}
    k = cfg["rule"]["primitive_orbit"]
    if int(k["K_max"]) != P3.KMAX or float(k["method_A_state_mismatch_below"]) != P3.TOL_RETURN \
            or float(k["method_B_off_class_amplitude_below"]) != P3.TOL_FOURIER \
            or float(k["method_B_eigenvalue_distance_below"]) != P3.TOL_EIGEN or int(k["method_B_samples"]) != P3.N_FOURIER:
        bad["rule.primitive_orbit"] = k
    for k_, v_ in P3.SCOPE_DEFAULT.items():
        if float(cfg["scope"].get(k_, math.nan)) != float(v_):
            bad["scope." + k_] = (cfg["scope"].get(k_), v_)
    if float(cfg["scope"]["closure_bound"]) != float(frozen["refine"]["closure_bound"]):
        bad["scope.closure_bound"] = cfg["scope"]["closure_bound"]
    nbc = cfg["neighbours"]
    if (int(nbc["n_per_rung"]), int(nbc["n_periods"]), int(nbc["mid"])) != (RL.N_NEIGHBOURS, RL.N_PERIODS, RL.MID):
        bad["neighbours"] = nbc
    run = frozen["o3"]["run"]
    if int(run["base_seed"]) != 20261224 or float(run["tol"]) != 1e-18 or run.get("phase_mode") != "uniform":
        bad["frozen o3.run"] = {k_: run.get(k_) for k_ in ("base_seed", "tol", "phase_mode")}
    if int(cfg["recheck_tol"]["k_step"]) != 8 or float(cfg["recheck_tol"]["tol"]) != 1e-15:
        bad["recheck_tol"] = cfg["recheck_tol"]
    if float(cfg["flags"]["large_displacement_threshold"]) != P3.LEVEL_SHIFT_DEFAULT:
        bad["flags.large_displacement_threshold"] = cfg["flags"]["large_displacement_threshold"]
    if (R.N_DIR, R.SEED, R.SEED_SECOND, R.G, R.ORDER_CAP, R.C_E) != (1024, 1, 2, 2048, 4, 1.41):
        bad["r4_rule constants"] = (R.N_DIR, R.SEED, R.SEED_SECOND, R.G, R.ORDER_CAP, R.C_E)
    hz = cfg["horizon"]
    if (float(hz["window_decades_below"]), float(hz["window_decades_above"]), int(hz["max_nearest_rungs"])) != (0.75, 0.5, 6):
        bad["horizon"] = hz
    if bad:
        raise SystemExit(f"REFUSED: numbers of the config differ from the code or from the lock: {bad}")


# ---------------------------------------------------------------------------------------------
# stage standins (rehearsal only): the stand-in list of a set from the round-3 test record
# ---------------------------------------------------------------------------------------------
def _stand_in_value(op, row):
    v = RL.num(row.get(op["from"]))
    if v is None:
        raise SystemExit(f"a stand-in label needs the column {op['from']}, which is empty in the stored predictions.csv")
    kind = op["op"]
    if kind == "copy":
        return v
    if kind == "minus":
        return v - float(op["value"])
    if kind == "sign_minus":
        return 1 if v - float(op["value"]) >= 0 else -1
    if kind == "class_by_edges":
        return op["levels"][sum(1 for x in op["edges"] if v >= float(x))]
    if kind == "at_least":
        return bool(v >= float(op["value"]))
    if kind == "ratio":
        return v / float(op["value"])
    raise SystemExit(f"unknown stand-in operation {kind!r}")


def standin_list(cfg, name):
    """The stand-in list of one set as an object (INTERFACE.md section 8): record = field `work`
    of the stored preparation row, in the order of the stored selection (selected orbits only);
    `given` = the listed columns of the stored predictions.csv under the operations of
    list.stand_in_labels. No catalogue and no generator is called; nothing is computed."""
    sc = cfg["sets"][name]
    ls = sc["list"]
    src = ROOT / ls["source_run"]
    for f in ("selection.json", "prep.jsonl", "predictions.csv"):
        RL.refuse_blind_path(src / f, None)
    ids = [e["id"] for e in RL.read_json(src / "selection.json")["entries"] if e["selected"]]
    RL.refuse_r4_ids(ids, None, "build a stand-in list from")
    prep = {r["id"]: r for r in RL.read_jsonl(src / "prep.jsonl") if r.get("status") == "ok"}
    _, prows = RL.read_csv_rows(src / "predictions.csv")
    prow = {r["orbit_id"]: r for r in prows}
    hs = (sc.get("hierarchy") or {}).get("stand_in")
    cands, recs = [], []
    for n, i in enumerate(ids):
        w = prep[i]["work"]
        given = {"stand_in_for": sc["plays"], "round3_set": ls["round3_set"], "made_up_labels": "REHEARSAL ONLY"}
        for op in ls["stand_in_labels"]:
            given[op["name"]] = _stand_in_value(op, prow[i])
        if hs:
            given["hierarchy_stand_in"] = {k: _stand_in_value(op, prow[i]) for k, op in hs.items()}
        recs.append({"id": i, "source": f"development stand-in: round-3 test set {ls['round3_set']}", "dim": w["dim"],
                     "masses": w["masses"], "q0": w["q0"], "v0": w["v0"], "period": w["period"],
                     "relative_rotation": w["relative_rotation"], "given": given,
                     "closure_of_the_stored_state": prep[i]["refine"]["closure_used"]})
        cands.append({"id": i, "draw_index": n, "state": "closed", "period": w["period"]})
    return {"what_this_is": RL.REHEARSAL_WORDS, "set": name, "plays": sc["plays"], "source": "development_stand_in",
            "source_run": ls["source_run"], "round3_set": ls["round3_set"],
            "sha256_of_the_stored_files": {f: RL.sha256(src / f) for f in ("selection.json", "prep.jsonl", "predictions.csv")},
            "n_candidates": len(cands), "candidates": cands, "records": recs}


def stage_standins(ctx):
    cfg, name = ctx["cfg"], ctx["name"]
    if not RL.is_rehearsal(cfg):
        raise SystemExit("REFUSED: the stage standins belongs to the rehearsal; a test run reads the served lists. Nothing was computed.")
    f = ROOT / cfg["sets"][name]["list"]["file"]
    if RL.REHEARSAL_ROOT.resolve() not in f.resolve().parents:
        raise SystemExit("REFUSED: a stand-in list is written under the rehearsal root only")
    text = RL.json_text(standin_list(cfg, name))
    if f.exists() and f.read_text() != text:
        raise SystemExit(f"REFUSED: {f} exists and differs from the stand-in list built now; remove it by hand to build it again")
    f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(text)
    info = {"file": RL.rel(f), "sha256": RL.sha256(f), "n_candidates": len(json.loads(text)["candidates"])}
    print(f"stand-in list of set {name}: {json.dumps(info)}", flush=True)
    return info


# ---------------------------------------------------------------------------------------------
# the candidates of a set
# ---------------------------------------------------------------------------------------------
def served_list(ctx):
    """(candidates in draw order, {id: served row}, list info). A candidate is a dict with id,
    draw_index, closure_state (closed_as_generated, closed_by_preparation, not_closed, not_built),
    period and the labels of the draw. A served row holds record, closed_by_preparation,
    closure_generated.

    Test run: the list file and the label file through r4f_lists.served_checked, which refuses
    another SHA-256 than the config states and builds no record; the candidates block of the same
    list file gives the draw order and the states. Rehearsal: the stand-in list of stage standins."""
    cfg, sc, name, freeze = ctx["cfg"], ctx["sc"], ctx["name"], ctx["freeze"]
    ls = sc["list"]
    if RL.is_rehearsal(cfg):
        f = ROOT / ls["file"]
        RL.refuse_blind_path(f, None)       # a rehearsal opens no file of a round-4 family, however its path is written
        if RL.REHEARSAL_ROOT.resolve() not in f.resolve().parents:
            raise SystemExit("REFUSED: the list of a rehearsal lies under the rehearsal root only. Nothing was read.")
        if not f.exists():
            raise SystemExit(f"REFUSED: {ls['file']} does not exist; run --stage standins for set {name} first")
        snap = RL.read_json(f)
        if snap.get("source") != "development_stand_in" or snap.get("what_this_is") != RL.REHEARSAL_WORDS:
            raise SystemExit("REFUSED: the list of a rehearsal is not a development stand-in list")
        served = {r["id"]: {"record": r, "closed_by_preparation": False, "closure_generated": r["closure_of_the_stored_state"]}
                  for r in snap["records"]}
        cands = [dict(c, closure_state="closed_as_generated") for c in snap["candidates"]]
        info = {"source": "development_stand_in", "file": ls["file"], "sha256": RL.sha256(f), "source_run": ls["source_run"]}
    else:
        if ls.get("source") != "served_list":
            raise SystemExit("REFUSED: a test run reads served lists only")
        lf, bf = ROOT / ls["file"], ROOT / ls["labels_file"]
        RL.refuse_blind_path(lf, freeze)
        RL.refuse_blind_path(bf, freeze)
        if str(RL.DIR131) not in sys.path:
            sys.path.insert(0, str(RL.DIR131))
        import r4f_lists as FL
        if FL.list_path(ls["key"], ls["kind"]).resolve() != lf.resolve() or FL.labels_file(ls["key"], ls["kind"]).resolve() != bf.resolve():
            raise SystemExit(f"REFUSED: the list of set {name} in the config is not the file that r4f_lists serves for its key")
        try:
            rows = FL.served_checked(ls["key"], ls["kind"], ls["sha256"], ls["labels_sha256"])
        except RuntimeError as exc:
            raise SystemExit(str(exc) + " Nothing was computed.")
        snap = FL.load(ls["key"], ls["kind"])
        served = {r["record"]["id"]: r for r in rows}
        cands = []
        for n, c in enumerate(snap["candidates"]):
            if c["state"] == "not_built":
                cs = "not_built"
            elif c["id"] in served:
                cs = "closed_by_preparation" if served[c["id"]]["closed_by_preparation"] else "closed_as_generated"
            else:
                cs = "not_closed"
            cands.append(dict({k: v for k, v in c.items() if k not in ("state", "closure", "relative_rotation")},
                              draw_index=n, closure_state=cs))
        if len(cands) != int(ls["n_candidates"]) or any(not str(c["id"]).startswith(ls["id_prefix"]) for c in cands):
            raise SystemExit(f"REFUSED: the list of set {name} does not hold the {ls['n_candidates']} candidates {ls['id_prefix']}... "
                             "that the config states. Nothing was computed.")
        info = {"source": "served_list", "file": ls["file"], "sha256": ls["sha256"], "labels_file": ls["labels_file"],
                "labels_sha256": ls["labels_sha256"]}
    if len({c["id"] for c in cands}) != len(cands):
        raise SystemExit("REFUSED: a candidate id stands twice in the list")
    return cands, served, info


# ---------------------------------------------------------------------------------------------
# stage 1a: predict
# ---------------------------------------------------------------------------------------------
def group_of(cand, prep_row, pred_row):
    """The group of one walked candidate, from the orbit alone (lock section 4.1)."""
    if cand["closure_state"] in ("not_built", "not_closed"):
        return cand["closure_state"]
    if not prep_row or prep_row.get("status") != "ok":
        return "prep_failed"
    if (prep_row.get("refine") or {}).get("meets_bound") is not True:
        return "not_closed"                 # a served record whose state misses the closure bound in stage 1
    if not pred_row or pred_row.get("status") != "ok":
        return "predict_failed"
    if pred_row.get("in_scope") == 1:
        return "in_scope"
    if pred_row.get("out_of_scope_only_turns") == 1:
        return "short_horizon"
    if pred_row.get("linearly_stable") == 1:
        return "out_of_scope_other"
    if pred_row.get("linearly_stable") == 0:
        return "linearly_unstable"
    return "undecided"


def hierarchical_of(prep_row):
    h = (prep_row or {}).get("hierarchy")
    return None if not h else bool(h.get("hierarchical"))


def role_of(group, plays, hierarchical):
    """The role of a candidate, which is also its quota key; None for a group that is never taken."""
    if group == "in_scope":
        if plays == "N2":
            if hierarchical is None:
                raise SystemExit("an in-scope candidate of a set that plays N2 has no hierarchy flag")
            return "hierarchical_in_scope" if hierarchical else "deciding"
        return "deciding"
    if group == "linearly_unstable":
        return "linearly_unstable"
    return None


def walk_stop(roles, quota, limits):
    """Where a walk stops (the function of round 3, r3_run.walk_stop). roles: the role of each
    candidate in draw order, as far as computed (None for a candidate that cannot be taken);
    quota: {role: wanted}; limits: {role: L}, the role is waited for only among the earliest L
    candidates. Returns (n_walked or None, taken): n_walked = the smallest n such that after n
    candidates every role of `quota` is full or, for a role with a limit, n >= its limit; None
    when that is not reached within `roles`."""
    taken = collections.Counter()

    def done(n):
        return all(taken[g] >= q or (g in limits and n >= int(limits[g])) for g, q in quota.items())
    if done(0):
        return 0, dict(taken)
    for n, g in enumerate(roles, start=1):
        if g in quota and taken[g] < quota[g]:
            taken[g] += 1
        if done(n):
            return n, dict(taken)
    return None, dict(taken)


def refuse_records_without_a_seal(out):
    """Stage predict and stage seal write a selection or a seal only into a folder that holds no
    record of a neighbour run: not of the main runs, the re-check, the long runs or their
    re-check. A seal that is written "before any neighbour run of the set" must be that."""
    found = [f for f in RL.RECORD_FILE.values() if (pathlib.Path(out) / f).exists()]
    if found and RL.read_sealed(out) is None:
        raise SystemExit(f"REFUSED: {out} holds records of neighbour runs ({', '.join(found)}) and predictions.sha256 does not "
                         "exist. Nothing was written.")


def _stop_on_lost_jobs(info, what, name):
    if info and info.get("failed_ids"):
        raise SystemExit(f"STOPPED: {len(info['failed_ids'])} {what} jobs of set {name} were lost (a worker process ended twice). "
                         "No selection was written. Start the same command again to run them.")


def band_counts(cands, bands, key):
    """Three counts of candidates by band of a label (below the lower edge; between; above)."""
    lo, hi = (float(x) for x in bands)
    out = [0, 0, 0]
    for c in cands:
        v = c.get(key)
        if v is None:
            continue
        out[0 if float(v) < lo else (1 if float(v) <= hi else 2)] += 1
    return out


def assemble_selection(ctx, cands, walked_n, prep, pred, pools, n_beyond, list_info, exhausted):
    """selection.json as an object, and the rows of second_input.jsonl. Deterministic: no time
    and no run time enters."""
    cfg, sc, name, plan, ladder = ctx["cfg"], ctx["sc"], ctx["name"], ctx["plan"], ctx["ladder"]
    ps = plan["sets"][name]
    quota, limits = ps["quota"], ps["search_limits"]
    plays = sc["plays"]
    first_n = int(ps["horizon_first_n"])
    taken = collections.Counter()
    entries, horizon_list = [], []
    n_sel = 0
    for c in cands[:walked_n]:
        i = c["id"]
        p, q = prep.get(i), pred.get(i)
        g = group_of(c, p, q)
        hier = hierarchical_of(p) if plays == "N2" else None
        role = role_of(g, plays, hier)
        take = bool(role in quota and taken[role] < quota[role])
        rank = None
        if take:
            taken[role] += 1
            if role == "deciding" and len(horizon_list) < first_n:
                rank = len(horizon_list)
                horizon_list.append(i)
        entries.append({"id": i, "draw_index": int(c["draw_index"]), "closure_state": c["closure_state"], "group": g,
                        "role": role, "selected": take, "selection_index": n_sel if take else None, "hierarchical": hier,
                        "prep_status": (p or {}).get("status"), "predict_status": (q or {}).get("status"),
                        "twist_status": (q or {}).get("twist_status"), "km_agree": (q or {}).get("km_agree"),
                        "prediction_kind": (q or {}).get("prediction_kind"), "abstain_reason": (q or {}).get("abstain_reason"),
                        "horizon_rank": rank})
        n_sel += take
    by_group = collections.Counter(e["group"] for e in entries)
    quota_state = {g: {"wanted": q, "taken": int(taken.get(g, 0)), "full": bool(taken.get(g, 0) >= q),
                       "search_limit": limits.get(g)} for g, q in quota.items()}
    complete = all(v["full"] for g, v in quota_state.items() if g not in limits)
    failed_not_unstable = int(sum(1 for e in entries if e["group"] == "predict_failed"
                                  and ((prep.get(e["id"]) or {}).get("label") or {}).get("verdict") != "unstable"))
    missed = [e["id"] for e in entries if e["group"] == "not_closed" and e["closure_state"] != "not_closed"]
    walked = {c["id"]: c for c in cands[:walked_n]}
    nc_walked = [walked[e["id"]] for e in entries if e["group"] == "not_closed"]
    nc_list = [c for c in cands if c["closure_state"] == "not_closed"]
    sent = {"linearly_stable_candidates_examined": int(by_group.get("in_scope", 0) + by_group.get("short_horizon", 0)
                                                       + by_group.get("out_of_scope_other", 0)),
            "of_them_out_of_scope": int(by_group.get("short_horizon", 0) + by_group.get("out_of_scope_other", 0)),
            "predict_failed_not_linearly_unstable": failed_not_unstable,
            "served_records_that_missed_the_closure_bound_in_stage_1": len(missed),
            "built_candidates_not_closed": len(nc_walked),
            "built_candidates_not_closed_in_the_whole_list": len(nc_list)}
    ncb = sc.get("not_closed_bands")
    if ncb:
        ckey = sc["labels"]["given_keys"][sc["labels"]["columns"].index("c")] if "c" in sc["labels"]["columns"] else "c"
        sent.update({"not_closed_by_band_of_c": band_counts(nc_walked, ncb["c"], ckey),
                     "not_closed_by_period": band_counts(nc_walked, ncb["period"], "period"),
                     "not_closed_by_band_of_c_in_the_whole_list": band_counts(nc_list, ncb["c"], ckey),
                     "not_closed_by_period_in_the_whole_list": band_counts(nc_list, ncb["period"], "period"),
                     "bands": {"c": ncb["c"], "period": ncb["period"], "counts": "below the lower edge; from the lower to "
                               "the upper edge; above the upper edge"}})
    not_sel = [e for e in entries if not e["selected"]]
    selection = {
        "status": RL.banner(cfg, f"selection of set {name}"), "set": name, "phase": cfg["phase"], "rule": SELECTION_RULE,
        "quota": quota, "search_limits": limits, "n_candidates": len(cands), "n_walked": int(walked_n), "pools": pools,
        "candidates_computed_beyond_the_stop_because_of_the_pool_size": int(n_beyond),
        "n_selected": int(n_sel), "walked_by_group": dict(by_group), "quota_state": quota_state, "complete": bool(complete),
        "exhausted": bool(exhausted),
        "counted_not_measured": {
            "linearly_stable_out_of_scope": int(sum(1 for e in not_sel if e["group"] in ("short_horizon", "out_of_scope_other"))),
            "in_scope_not_taken_quota_full": int(sum(1 for e in not_sel if e["group"] == "in_scope")),
            "linearly_unstable_not_taken_quota_full": int(sum(1 for e in not_sel if e["group"] == "linearly_unstable")),
            "undecided": int(by_group.get("undecided", 0)), "not_closed": int(by_group.get("not_closed", 0)),
            "not_built": int(by_group.get("not_built", 0)), "preparation_failed": int(by_group.get("prep_failed", 0)),
            "prediction_failed": int(by_group.get("predict_failed", 0)),
            "K_and_m_disagree_among_the_walked": int(sum(1 for e in entries if e["km_agree"] == 0)),
            "verdict_of_the_state_used_differs_from_that_of_the_stored_record_among_the_walked":
                int(sum(1 for e in entries if (pred.get(e["id"]) or {}).get("verdict_record_differs") == 1)),
            "abstentions_among_the_walked": int(sum(1 for e in entries if e["prediction_kind"] == "abstain"))},
        "for_the_sentences": sent, "entries": entries,
        "plays": plays, "selected_by_role": {g: int(n) for g, n in taken.items() if n},
        "effective_plan": plan,
        "ladder": {"rho_ladder": [float(r) for r in ladder["rho_ladder"]], "source": ladder["source"], "file": ladder["file"],
                   "sha256": ladder["sha256"]},
        "list": list_info, "horizon_list": horizon_list,
        "served_records_that_missed_the_closure_bound_in_stage_1": missed}
    second = []
    for e in entries:
        if not e["selected"]:
            continue
        p, q = prep[e["id"]], pred[e["id"]]
        tw = p.get("twist") or {}
        if q.get("linearly_stable") == 1 and tw.get("status") == "ok":      # the orbits for which the library was asked
            inp = RL.prediction_input(p, q)
            second.append({"id": e["id"], "orb": {k: inp["orb"][k] for k in ("masses", "state0", "period", "relative_rotation", "ell", "u")},
                           "twist": inp["twist"], "K": inp["K"], "m": inp["m"]})
    return RL.stamp(cfg, selection), second


def stage_predict(ctx):
    import r4_workers as W
    import run_regular_test as rrt
    from rfi import jobs
    cfg, sc, out, name, workers = ctx["cfg"], ctx["sc"], ctx["out"], ctx["name"], ctx["workers"]
    frozen, freeze, plan = ctx["frozen"], ctx["freeze"], ctx["plan"]
    check_numbers(cfg, frozen)
    ps = plan["sets"][name]
    quota, limits = ps["quota"], ps["search_limits"]
    plays = sc["plays"]
    ladder = [float(r) for r in ctx["ladder"]["rho_ladder"]]
    cands, served, list_info = served_list(ctx)
    order = [c["id"] for c in cands]
    by_id = {c["id"]: c for c in cands}
    RL.refuse_r4_ids(order, freeze, "label, prepare or predict")
    sealed = RL.read_sealed(out) is not None
    msha = freeze.get("manifest_sha256")
    hier_mode = None
    if plays == "N2":
        hier_mode = "stand_in" if "stand_in" in (sc.get("hierarchy") or {}) else "rule"
        if hier_mode == "stand_in" and not RL.is_rehearsal(cfg):
            raise SystemExit("REFUSED: a stand-in hierarchy flag in a test run")
    want_close = "closest_pair" in (sc.get("strata") or {})
    level_shift = {"n_neighbours": int(cfg["neighbours"]["n_per_rung"]), "base_seed": int(frozen["o3"]["run"]["base_seed"]),
                   "phase_mode": frozen["o3"]["run"].get("phase_mode", "uniform"),
                   "threshold": float(cfg["flags"]["large_displacement_threshold"])}

    def process(ids):
        """Label, prepare and predict the served records among these candidates; resumable. With a
        seal in the folder nothing is computed: the stored rows are read."""
        ids = [i for i in ids if i in served]
        if not sealed:
            RL.drop_error_lines(out / "labels.jsonl", key="verdict")
            items = [{"id": i, "rec": rrt.slim_rec(served[i]["record"]), "cfg": frozen["labels"], "manifest_sha256": msha} for i in ids]
            _stop_on_lost_jobs(jobs.run(W.label_work, items, out / "labels.jsonl", workers=workers, log_every=50), "label", name)
        lab = {r["id"]: r for r in RL.read_jsonl(out / "labels.jsonl")}

        def sbin(i):
            m = (lab.get(i) or {}).get("margin")
            return int(m is not None and math.isfinite(m) and m > 0)

        if not sealed:
            RL.drop_error_lines(out / "prep.jsonl")
            items = []
            for i in ids:
                rec = served[i]["record"]
                hier = None
                if hier_mode == "rule":
                    hier = "rule"
                elif hier_mode == "stand_in":
                    hier = dict(rec["given"]["hierarchy_stand_in"], stand_in="REHEARSAL ONLY")
                items.append({"id": i, "rec": rrt.slim_rec(rec), "cfg": frozen, "S_bin": sbin(i), "given": rec.get("given"),
                              "closed_by_preparation": served[i]["closed_by_preparation"],
                              "closure_generated": served[i]["closure_generated"], "hierarchy": hier, "close_pair": want_close,
                              "manifest_sha256": msha})
            _stop_on_lost_jobs(jobs.run(W.prep_work, items, out / "prep.jsonl", workers=workers, log_every=50), "preparation", name)
        prep = {r["id"]: r for r in RL.read_jsonl(out / "prep.jsonl")}
        if not sealed:
            RL.drop_error_lines(out / "predict.jsonl")
            items = []
            for i in ids:
                p = prep.get(i)
                if not p or p.get("status") != "ok" or (p.get("refine") or {}).get("meets_bound") is not True:
                    continue                # preparation failed, or the state misses the closure bound: nothing is predicted
                items.append({"id": i, "set": name, "prep": p, "draw_index": by_id[i]["draw_index"],
                              "label_record": {k: (lab.get(i) or {}).get(k) for k in ("verdict", "margin")},
                              "n_periods": RL.N_PERIODS, "mid": RL.MID, "scope": cfg["scope"], "sc": sc, "ladder": ladder,
                              "level_shift": level_shift, "turns_band_edge": cfg["flags"]["turns_band_edge"],
                              "manifest_sha256": msha})
            _stop_on_lost_jobs(jobs.run(W.predict_work, items, out / "predict.jsonl", workers=workers, log_every=50), "prediction", name)
        pred = {r["id"]: r for r in RL.read_jsonl(out / "predict.jsonl")}
        return prep, pred

    pools = []
    pool = min(int(cfg.get("pool_initial", POOL_INITIAL)), len(order))
    while True:
        prep, pred = process(order[:pool])
        roles = []
        for c in cands[:pool]:
            g = group_of(c, prep.get(c["id"]), pred.get(c["id"]))
            roles.append(role_of(g, plays, hierarchical_of(prep.get(c["id"])) if plays == "N2" else None))
        n_stop, _ = walk_stop(roles, quota, limits)
        pools.append({"pool": pool, "stop_found": n_stop is not None})
        if n_stop is not None or pool >= len(order):
            break
        pool = min(pool + int(cfg.get("pool_step", POOL_STEP)), len(order))
    walked_n = n_stop if n_stop is not None else pool
    selection, second = assemble_selection(ctx, cands, walked_n, prep, pred, pools, pool - walked_n, list_info, n_stop is None)
    sel_text = RL.json_text(selection)
    sec_text = "".join(json.dumps(r) + "\n" for r in second)
    if sealed:
        differ = [n for n, t in (("selection.json", sel_text), ("second_input.jsonl", sec_text))
                  if not (out / n).exists() or (out / n).read_text() != t]
        if differ:
            raise SystemExit(f"REFUSED: {out}/predictions.sha256 exists and what stage predict assembles now from the stored rows "
                             f"differs from the sealed files in {differ}. Sealed predictions are never computed again and never "
                             "replaced. Nothing was written.")
        fixed = RL.check_seal(out, name, cfg, freeze, in_logbook=False)
        print(f"predictions.sha256 exists: nothing was computed; the selection and the input of the second code assembled from "
              f"the stored rows equal the sealed files; seal {fixed['seal']}", flush=True)
    else:
        refuse_records_without_a_seal(out)
        if (out / "second_code.csv").exists() and (not (out / "second_input.jsonl").exists()
                                                   or (out / "second_input.jsonl").read_text() != sec_text):
            raise SystemExit(f"REFUSED: {out}/second_code.csv exists and was made from another second_input.jsonl than the one "
                             "assembled now. Nothing was written; the coordinator decides what is removed.")
        (out / "selection.json").write_text(sel_text)
        (out / "second_input.jsonl").write_text(sec_text)
    sel_rows = [e for e in selection["entries"] if e["selected"]]
    labs = RL.read_jsonl(out / "labels.jsonl")
    walked_ids = {c["id"] for c in cands[:pool]}
    cpu = {"orbits_labelled_prepared": int(sum(1 for i in prep if i in walked_ids)),
           "orbits_predicted": int(sum(1 for i in pred if i in walked_ids)),
           "orbits_for_which_the_library_was_called": int(sum(1 for i, r in pred.items() if i in walked_ids and r.get("cpu_library") is not None)),
           "label_seconds": float(sum((r.get("cpu_seconds") or 0.0) for r in labs if r["id"] in walked_ids)),
           "preparation_seconds": float(sum((r.get("cpu_prep") or 0.0) for i, r in prep.items() if i in walked_ids)),
           "hierarchy_and_close_pair_seconds": float(sum((r.get("cpu_hierarchy_and_close_pair") or 0.0) for i, r in prep.items() if i in walked_ids)),
           "mu_seconds": float(sum((r.get("cpu_mu") or 0.0) for i, r in pred.items() if i in walked_ids)),
           "K_and_m_seconds": float(sum((r.get("cpu_primitive") or 0.0) for i, r in pred.items() if i in walked_ids)),
           "library_seconds": float(sum((r.get("cpu_library") or 0.0) for i, r in pred.items() if i in walked_ids)),
           "level_shift_seconds": float(sum((r.get("cpu_level_shift") or 0.0) for i, r in pred.items() if i in walked_ids)),
           "predict_seconds_in_all": float(sum((r.get("cpu_predict") or 0.0) for i, r in pred.items() if i in walked_ids))}
    summary = {"n_candidates": len(order), "n_walked": int(walked_n), "n_selected": len(sel_rows),
               "selected_by_role": selection["selected_by_role"], "walked_by_group": selection["walked_by_group"],
               "quota_state": selection["quota_state"], "complete": selection["complete"], "exhausted": selection["exhausted"],
               "for_the_sentences": selection["for_the_sentences"], "horizon_list": len(selection["horizon_list"]),
               "second_input_rows": len(second), "sealed_before_this_start": bool(sealed),
               "selection_sha256": RL.sha256(out / "selection.json"), "second_input_sha256": RL.sha256(out / "second_input.jsonl"),
               "cpu": cpu}
    print(f"STAGE 1a predict DONE, set {name}: {json.dumps(RL.jsonable(summary))}", flush=True)
    if selection["for_the_sentences"]["served_records_that_missed_the_closure_bound_in_stage_1"]:
        print(f"NOTE: {selection['for_the_sentences']['served_records_that_missed_the_closure_bound_in_stage_1']} served records "
              f"of set {name} missed the closure bound in stage 1 and went to the group not_closed", flush=True)
    if not selection["complete"]:
        print(f"NOTE: set {name}: a quota that is waited for is not full: {selection['quota_state']}", flush=True)
    return summary


# ---------------------------------------------------------------------------------------------
# stage 1b: the second code, as a separate process
# ---------------------------------------------------------------------------------------------
def second_version():
    m = re.search(r'^VERSION = "([^"]+)"', (ROOT / RL.SECOND_CODE).read_text(), re.M)
    return m.group(1) if m else None


def _second_log_input_sha(out):
    f = out / "second_code.log"
    if not f.exists():
        return None
    m = re.search(r"^# sha256\(second_input\.jsonl\) = ([0-9a-f]{64})$", f.read_text(), re.M)
    return m.group(1) if m else None


def second_code_matches(out):
    """True when second_code.csv exists and was made from second_input.jsonl as it is now: the
    log names the checksum of the input, and the ids of the table are those of the input in order."""
    if not (out / "second_code.csv").exists() or not (out / "second_input.jsonl").exists():
        return False
    if _second_log_input_sha(out) != RL.sha256(out / "second_input.jsonl"):
        return False
    _, rows = RL.read_csv_rows(out / "second_code.csv")
    return [r["id"] for r in rows] == [r["id"] for r in RL.read_jsonl(out / "second_input.jsonl")]


def stage_second_code(ctx):
    import resource
    cfg, out, name = ctx["cfg"], ctx["out"], ctx["name"]
    if RL.read_sealed(out) is not None:
        fixed = RL.check_seal(out, name, cfg, ctx["freeze"], in_logbook=False)
        print(f"predictions.sha256 exists: the second code is not run again; seal {fixed['seal']}", flush=True)
        return {"ran": False, "sealed": True, "seal": fixed["seal"]}
    inp = out / "second_input.jsonl"
    if not inp.exists() or not (out / "selection.json").exists():
        raise SystemExit(f"REFUSED: stage second_code needs selection.json and second_input.jsonl of stage predict in {out}")
    ids = [r["id"] for r in RL.read_jsonl(inp)]
    RL.refuse_r4_ids(ids, ctx["freeze"], "hand to the second code")
    if (out / "second_code.csv").exists():
        if second_code_matches(out):
            print("second_code.csv exists and was made from second_input.jsonl as it is now: not run again", flush=True)
            return {"ran": False, "rows": len(ids)}
        raise SystemExit(f"REFUSED: {out}/second_code.csv exists and was not made from second_input.jsonl as it is now. "
                         "Nothing was run; the coordinator decides what is removed.")
    sc2 = cfg["rule"]["second_code"]
    n = max(1, min(int(ctx["workers"]), int(sc2.get("max_workers", 3)), max(1, len(ids))))
    cmd = shlex.split(sc2["command"].replace("<python>", shlex.quote(sys.executable))
                      .replace("<set folder>", shlex.quote(str(out))).replace("<n>", str(n)))
    if cmd[0] != sys.executable or str((ROOT / RL.SECOND_CODE).resolve()) not in (str((ROOT / w).resolve()) for w in cmd[1:4]) \
            or "--no-timing" not in cmd:
        raise SystemExit("REFUSED: the command of the second code in the config does not call r4second.py with --no-timing")
    head = [f"# {SCRIPT}, stage second_code, set {name}", f"# started {RL.utc_now()} UTC", "# command: " + " ".join(cmd),
            f"# sha256(second_input.jsonl) = {RL.sha256(inp)}", f"# sha256(r4second.py) = {RL.sha256(ROOT / RL.SECOND_CODE)}",
            f"# version(r4second.py) = {second_version()}"]
    if RL.is_rehearsal(cfg):
        head.insert(1, "# " + RL.REHEARSAL_WORDS)
    print("STAGE 1b: " + " ".join(cmd), flush=True)
    t0, r0 = time.time(), resource.getrusage(resource.RUSAGE_CHILDREN)
    with open(out / "second_code.log", "w") as fh:
        fh.write("\n".join(head) + "\n")
        fh.flush()
        rc = subprocess.run(cmd, cwd=str(ROOT), stdout=fh, stderr=subprocess.STDOUT).returncode
        r1 = resource.getrusage(resource.RUSAGE_CHILDREN)
        cpu = (r1.ru_utime - r0.ru_utime) + (r1.ru_stime - r0.ru_stime)
        fh.write(f"# ended {RL.utc_now()} UTC, exit code {rc}, CPU seconds of the process and its workers {cpu:.1f}, "
                 f"wall seconds {time.time() - t0:.1f}, workers {n}\n")
    if rc or not (out / "second_code.csv").exists():
        raise SystemExit(f"STOPPED: the second code ended with exit code {rc} for set {name}; see {out / 'second_code.log'}")
    if not second_code_matches(out):
        raise SystemExit("STOPPED: second_code.csv does not list the orbits of second_input.jsonl in their order")
    _, rows = RL.read_csv_rows(out / "second_code.csv")
    info = {"ran": True, "rows": len(rows), "status_counts": dict(collections.Counter(r["status"] for r in rows)),
            "cpu_seconds": cpu, "cpu_seconds_per_orbit": cpu / len(rows) if rows else None, "wall_seconds": time.time() - t0,
            "workers": n, "second_code_sha256": RL.sha256(out / "second_code.csv")}
    print(f"STAGE 1b second_code DONE, set {name}: {json.dumps(info)}", flush=True)
    return info


# ---------------------------------------------------------------------------------------------
# stage 1c: seal
# ---------------------------------------------------------------------------------------------
def second_code_that_ran(out):
    """(version string, SHA-256) of r4second.py as it stood when second_code.csv of the folder was
    computed, from the head of second_code.log."""
    text = (pathlib.Path(out) / "second_code.log").read_text()
    sha = re.search(r"^# sha256\(r4second\.py\) = ([0-9a-f]{64})$", text, re.M)
    ver = re.search(r"^# version\(r4second\.py\) = (.+)$", text, re.M)
    return (ver.group(1) if ver else None), (sha.group(1) if sha else None)


def prediction_rows(ctx):
    """(columns, rows) of predictions.csv: one row per selected orbit, in selection order."""
    cfg, sc, out, name = ctx["cfg"], ctx["sc"], ctx["out"], ctx["name"]
    sel = RL.read_json(out / "selection.json")
    ps = sel["effective_plan"]["sets"][name]
    pred = {r["id"]: r for r in RL.read_jsonl(out / "predict.jsonl") if r.get("status") == "ok"}
    _, srows = RL.read_csv_rows(out / "second_code.csv")
    second = {r["id"]: r for r in srows}
    asked = [r["id"] for r in RL.read_jsonl(out / "second_input.jsonl")]
    if [r["id"] for r in srows] != asked:
        raise SystemExit("REFUSED: second_code.csv does not hold one row per row of second_input.jsonl in its order "
                         "(a second-code prediction is missing for a selected linearly stable orbit). Nothing was written.")
    t_text = float(cfg["tolerance"]["T_text"])
    s_ver, s_sha = second_code_that_ran(out)
    rows = []
    for e in sel["entries"]:
        if not e["selected"]:
            continue
        q = pred.get(e["id"])
        if q is None:
            raise SystemExit(f"REFUSED: the selected orbit {e['id']} has no prediction row with status ok")
        p = {k: v for k, v in q.items() if k not in NOT_IN_CSV and not k.startswith("cpu_")}
        p.update({"selection_index": e["selection_index"], "group": e["group"], "role": e["role"],
                  "deciding": int(e["role"] == "deciding"), "horizon_list": int(e["horizon_rank"] is not None),
                  "horizon_rank": e["horizon_rank"],
                  "n_periods_long": ps["n_periods_long"] if e["horizon_rank"] is not None else None})
        s = second.get(e["id"])
        if s is None:
            p["second_status"] = "not_asked"
            if p.get("prediction_kind") == "not_regular":
                for k in SECOND_RADII:
                    p[k] = 0.0
        else:
            p["second_status"], p["second_case"] = s["status"], s.get("case") or None
            for k in SECOND_RADII + ("E_perp_second",):
                p[k] = RL.num(s.get(SECOND_FROM[k])) if s["status"] == "radius" else None
            lib_has = p.get("prediction_kind") == "radius" and RL.finite(p.get("P_R")) and RL.finite(p.get("P_V"))
            sec_has = s["status"] == "radius" and RL.finite(p["P_R_second"]) and RL.finite(p["P_V_second"])
            if lib_has and sec_has:
                p["second_rel_diff"] = max(abs(p["P_R_second"] / p["P_R"] - 1.0), abs(p["P_V_second"] / p["P_V"] - 1.0))
                p["second_beyond_T_text"] = int(p["second_rel_diff"] > t_text)
            p["second_only_one_code"] = int(lib_has != sec_has)
            p["second_version"], p["second_sha256"] = s_ver, s_sha
        rows.append(p)
    cols = COL_IDENTITY + COL_CLOSURE + COL_SCOPE + COL_RECORD + COL_INPUTS + COL_LIBRARY + COL_CLOUD2 + COL_SECOND + COL_FLAGS
    cols += [c for c in family_column_names(sc) if c not in cols]
    cols += sorted({k for r in rows for k in r} - set(cols))
    return cols, rows


def stage_seal(ctx):
    cfg, out, name, freeze = ctx["cfg"], ctx["out"], ctx["name"], ctx["freeze"]
    for f in ("selection.json", "second_input.jsonl", "second_code.csv", "prep.jsonl", "predict.jsonl"):
        if not (out / f).exists():
            raise SystemExit(f"REFUSED: stage seal needs {f} in {out} (stages predict and second_code). Nothing was written.")
    if not second_code_matches(out):
        raise SystemExit("REFUSED: second_code.csv was not made from second_input.jsonl as it is now. Nothing was written.")
    cols, rows = prediction_rows(ctx)
    text = RL.csv_text(cols, rows)
    sel = RL.read_json(out / "selection.json")
    now = {"predictions.csv": RL.sha256_text(text), "selection.json": RL.sha256(out / "selection.json"),
           "prediction_inputs_of_selected_orbits": RL.prediction_inputs_digest(out, [e["id"] for e in sel["entries"] if e["selected"]]),
           "second_input.jsonl": RL.sha256(out / "second_input.jsonl"), "second_code.csv": RL.sha256(out / "second_code.csv"),
           "ladder": RL.sha256_text(RL.ladder_text(name, sel["ladder"]["rho_ladder"]))}
    now.update(RL.rule_file_checksums())
    recorded = RL.read_sealed(out)
    if recorded is not None:
        differ = [n for n in RL.SEAL_NAMES if recorded.get(n) != now[n]]
        rule_files = {RL.RULE_LIBRARY, RL.SECOND_CODE, RL.RULE_TEXT}
        if differ and not (RL.is_rehearsal(cfg) and set(differ) <= rule_files):
            raise SystemExit(f"REFUSED: {out}/predictions.sha256 exists and what stage seal assembles now differs from it in "
                             f"{differ}. Sealed predictions are never replaced. Nothing was written.")
        print("predictions.sha256 exists; what is assembled now equals the recorded checksums"
              + (f" except the rule files {differ}, which changed since the seal (rehearsal only: a test run refuses)" if differ else "")
              + "; nothing was rewritten", flush=True)
    else:
        libs = {r.get("library_sha256") for r in rows if r.get("library_sha256")}
        if libs - {now[RL.RULE_LIBRARY]}:
            raise SystemExit("REFUSED: prediction rows of this set were computed with another r4_rule.py than the file that "
                             "stands there now. Nothing was written.")
        if second_code_that_ran(out)[1] != now[RL.SECOND_CODE]:
            raise SystemExit("REFUSED: second_code.csv was computed with another r4second.py than the file that stands there "
                             "now. Nothing was written.")
        if not RL.is_rehearsal(cfg):
            bad = [rel for rel in (RL.RULE_LIBRARY, RL.SECOND_CODE, RL.RULE_TEXT) if freeze["entries"].get(rel) != now[rel]]
            if bad:
                raise SystemExit(f"REFUSED: the rule files do not have the checksums of the manifest: {bad}. Nothing was written.")
        refuse_records_without_a_seal(out)
        (out / "predictions.csv").write_text(text)
        assert RL.sha256(out / "predictions.csv") == now["predictions.csv"], "predictions.csv does not have the checksum of its text"
        note = (f"# seal (SHA-256 of the nine lines above): {RL.seal_of(now)}\n"
                f"# written {RL.utc_now()} UTC before any neighbour run of set {name}\n# set {name}\n")
        if RL.is_rehearsal(cfg):
            note += f"# {RL.REHEARSAL_WORDS}\n"
        (out / "predictions.sha256").write_text(RL.seal_lines(now) + note)
    fixed = RL.check_seal(out, name, cfg, freeze, in_logbook=False)
    kinds = dict(collections.Counter(str(r.get("prediction_kind")) for r in rows))
    summary = {"n_selected": len(rows), "prediction_kinds": kinds,
               "second_status": dict(collections.Counter(str(r.get("second_status")) for r in rows)),
               "second_beyond_T_text": int(sum(1 for r in rows if r.get("second_beyond_T_text") == 1)),
               "second_only_one_code": int(sum(1 for r in rows if r.get("second_only_one_code") == 1)),
               "largest_second_rel_diff": max((r["second_rel_diff"] for r in rows if r.get("second_rel_diff") is not None), default=None),
               "cloud2_missing": int(sum(1 for r in rows if r.get("cloud2_missing") == 1)),
               "km_disagree": int(sum(1 for r in rows if r.get("km_agree") == 0)),
               "checksums": {n: fixed[n] for n in RL.SEAL_NAMES}, "seal": fixed["seal"]}
    print(f"STAGE 1c seal DONE, set {name}: {json.dumps(RL.jsonable(summary))}", flush=True)
    print(f"SEAL of set {name} (write this into LOGBOOK.md): {fixed['seal']}", flush=True)
    return summary


# ---------------------------------------------------------------------------------------------
# stage 1d: the anchor of the run
# ---------------------------------------------------------------------------------------------
def stage_anchor(ctx):
    cfg, root, freeze, plan = ctx["cfg"], ctx["root"], ctx["freeze"], ctx["plan"]
    seals, not_run = {}, {}
    for name in RL.sets_in_order(cfg):
        run, why, _ = RL.set_state(cfg, name, freeze, plan)
        if not run:
            RL.write_not_run(cfg, root / name, name, why)
            not_run[name] = why
        else:
            seals[name] = RL.check_seal(root / name, name, cfg, freeze, in_logbook=False)["seal"]
    obj = RL.stamp(cfg, {"manifest_sha256": freeze.get("manifest_sha256"), "config_sha256": ctx["cfg_sha"], "seals": seals,
                         "sets_not_run": not_run, "written": RL.utc_now()})
    f = RL.anchor_file(root)
    if f.exists():
        old = RL.read_json(f)
        if {k: v for k, v in old.items() if k != "written"} != {k: v for k, v in RL.jsonable(obj).items() if k != "written"}:
            raise SystemExit(f"REFUSED: {f} exists and differs from the seals as they are now. The anchor is written once. "
                             "Nothing was written.")
        print("seals_anchor.json exists and equals the seals as they are now; nothing was rewritten", flush=True)
    else:
        for name in seals:
            if any((root / name / RL.RECORD_FILE[s]).exists() for s in RL.JOB_STAGES):
                raise SystemExit(f"REFUSED: a neighbour record of set {name} exists before the anchor. Nothing was written.")
        RL.write_json(f, obj)
    sha = RL.sha256(f)
    info = {"seals": seals, "sets_not_run": not_run, "anchor_sha256": sha}
    print(f"STAGE 1d anchor DONE: {json.dumps(info)}", flush=True)
    print(f"SHA-256 of seals_anchor.json (write this into LOGBOOK.md with the seals; give it to every later stage with "
          f"--anchor): {sha}", flush=True)
    return info


# ---------------------------------------------------------------------------------------------
# stages 2, 3, 7, 8: neighbour runs
# ---------------------------------------------------------------------------------------------
def require_before(ctx, stage):
    """The order of the stages of a set after the anchor. A stage is started only after the stages
    before it are over for the set; a job stage that ended three times with jobs in error is not
    started again in a test run. Returns the seal checksums (checked here, immediately before)."""
    cfg, out, name, root = ctx["cfg"], ctx["out"], ctx["name"], ctx["root"]
    fixed = RL.check_seal(out, name, cfg, ctx["freeze"])
    RL.check_set_in_anchor(ctx["anchor"], name, fixed["seal"])
    for other, seal in (ctx["anchor"].get("seals") or {}).items():       # the predictions of every set are fixed
        got = RL.read_sealed(root / other)
        if got is None or RL.seal_of(got) != seal:
            raise SystemExit(f"REFUSED: the seal of set {other} is not the one in seals_anchor.json. Nothing was computed.")
    need_over = {"neighbours": (), "recheck": ("neighbours",), "tables": ("neighbours", "recheck"),
                 "horizon_plan": ("neighbours", "recheck"), "long": ("neighbours", "recheck"),
                 "recheck_long": ("neighbours", "recheck", "long"),
                 "horizon_tables": ("neighbours", "recheck", "long", "recheck_long"), "analyse": ("neighbours", "recheck")}[stage]
    not_over = [s for s in need_over if not RL.job_stage_state(out, s)["over"]]
    if not_over:
        raise SystemExit(f"REFUSED: stage {stage} of set {name} is started only after the stages {not_over} have ended (a start "
                         f"without a job in error, or {RL.MAX_STARTS_THAT_END_WITH_JOBS_IN_ERROR} starts that ended with jobs "
                         "in error). Nothing was computed.")
    need_files = {"horizon_plan": ("tables_meta.json",), "long": ("horizon_plan.json",), "recheck_long": ("horizon_plan.json",),
                  "horizon_tables": ("horizon_plan.json",), "analyse": ("tables_meta.json",)}.get(stage, ())
    missing = [f for f in need_files if not (out / f).exists()]
    if stage in ("long", "recheck_long", "horizon_tables") and not (root / "cost_after_main.json").exists():
        missing.append("cost_after_main.json (stage cost)")
    if missing:
        raise SystemExit(f"REFUSED: stage {stage} of set {name} needs {missing} first. Nothing was computed.")
    if stage in RL.JOB_STAGES:
        st = RL.job_stage_state(out, stage)
        if not st["ended_without_error"] and st["ended_with_jobs_in_error"] >= RL.MAX_STARTS_THAT_END_WITH_JOBS_IN_ERROR:
            if not RL.is_rehearsal(cfg):
                raise SystemExit(f"REFUSED: stage {stage} of set {name} has ended {st['ended_with_jobs_in_error']} times with jobs "
                                 "in error and is not started again in a test run. An orbit that still lacks a neighbour is a "
                                 "technical failure; the later stages go on. Nothing was computed.")
            print(f"NOTE (rehearsal): stage {stage} has ended {st['ended_with_jobs_in_error']} times with jobs in error; a test "
                  "run would refuse this start", flush=True)
    return fixed


def run_lost_jobs_apart(func, lost, path, workers, log_every=500):
    """Jobs that the frozen job runner handed back as lost are run again in pieces: a piece that
    comes back with lost jobs is halved until a piece runs clean or holds one job (round 3)."""
    from rfi import jobs
    pieces, still = [list(lost)], []
    while pieces:
        piece = pieces.pop(0)
        bad = set(jobs.run(func, piece, path, workers=max(1, min(int(workers), len(piece))), log_every=log_every)["failed_ids"])
        rest = [j for j in piece if j["id"] in bad]
        if len(rest) <= 1:
            still += [j["id"] for j in rest]
        else:
            pieces += [rest[:len(rest) // 2], rest[len(rest) // 2:]]
    return still


def horizon_first_n_in_force(ctx):
    """The number of orbits of the horizon list of the set after the second decision point."""
    cost = RL.read_json(ctx["root"] / "cost_after_main.json")
    return int(cost["horizon_first_n"][ctx["sc"]["plays"]])


def make_jobs(ctx, stage):
    """(jobs, {orbit: number of jobs}) of one job stage. Seeds by the frozen rule: (base seed
    20261224 of the frozen config, orbit id, rung number in the ladder of the set, neighbour
    index), through rfi.neighbourhood.make_jobs on the whole ladder."""
    from rfi import neighbourhood as nb
    cfg, out, frozen = ctx["cfg"], ctx["out"], ctx["frozen"]
    sel = RL.selected_entries(out)
    RL.refuse_r4_ids([e["id"] for e in sel], ctx["freeze"], "run neighbours of")
    prep = {r["id"]: r for r in RL.read_jsonl(out / "prep.jsonl") if r.get("status") == "ok"}
    pred = {r["id"]: r for r in RL.read_jsonl(out / "predict.jsonl") if r.get("status") == "ok"}
    ladder = [float(r) for r in RL.read_json(out / "selection.json")["ladder"]["rho_ladder"]]
    n_nb = int(cfg["neighbours"]["n_per_rung"])
    k_step, tol2 = int(cfg["recheck_tol"]["k_step"]), float(cfg["recheck_tol"]["tol"])
    long = stage in ("long", "recheck_long")
    rungs_of = None
    if long:
        plan = RL.read_json(out / "horizon_plan.json")
        first_n = horizon_first_n_in_force(ctx)
        rungs_of = {o["id"]: set(o["rungs"]) for o in plan["orbits"] if o["planned"] and int(o["rank"]) < first_n}
        run_cfg = RL.run_cfg_for(frozen, plan["n_periods_long"], plan["horizons"]) if rungs_of else None
    else:
        run_cfg = RL.run_cfg_for(frozen, cfg["neighbours"]["n_periods"], [cfg["neighbours"]["mid"], cfg["neighbours"]["n_periods"]])
    if stage in ("recheck", "recheck_long") and run_cfg is not None:
        run_cfg = dict(run_cfg, tol=tol2)
    todo, expect = [], {}
    for e in sel:
        if long and e["id"] not in rungs_of:
            continue
        mu = pred[e["id"]]["mu"]
        if not RL.finite(mu):
            raise SystemExit(f"no finite mu for an orbit of set {ctx['name']}")
        js = nb.make_jobs(prep[e["id"]]["orb"], ladder, n_nb, run_cfg, tag=RL.ID_TAG[stage])
        if long:
            js = [j for j in js if j["rho_index"] in rungs_of[e["id"]]]
        if stage in ("recheck", "recheck_long"):
            js = [j for j in js if j["k"] % k_step == 0]
        for j in js:
            j["mu"] = float(mu)
            j["manifest_sha256"] = ctx["freeze"].get("manifest_sha256")
        expect[e["id"]] = len(js)
        todo += js
    return todo, expect


def reuse_stored_records(ctx, stage, todo, path):
    """Rehearsal only (INTERFACE.md section 8, "Reuse"). A stored round-3 record stands for a job
    only if (1) the digest of the orbit's `orb` without cpu_per_period, from the rehearsal's own
    prep.jsonl, equals that of the stored preparation row; (2) rung number and rho of the record
    are those of the job; (3) the tolerance and the horizons of the record are those of the job
    and the stored run used the same frozen config (base seed); (4) the largest multiplier
    modulus handed to the worker equals the stored one. The record is written with the key
    `reused_from`. Returns a summary."""
    cfg, sc, out = ctx["cfg"], ctx["sc"], ctx["out"]
    ru = sc.get("reuse") or {}
    key = {"neighbours": "neighbours", "recheck": "recheck"}.get(stage)
    if not RL.is_rehearsal(cfg) or key is None or key not in ru:
        return {"reused": 0}
    for rel in (ru[key], ru["prep"], ru["predict"]):
        RL.refuse_blind_path(ROOT / rel, None)
    src_run = ROOT / sc["list"]["source_run"]
    same_frozen = RL.read_json(src_run / "config_used.json").get("frozen_config_sha256") == cfg["frozen_config"]["sha256"]
    have = {r["id"] for r in RL.read_jsonl(path)}
    want = {j["id"]: j for j in todo if j["id"] not in have}
    if not want or not same_frozen:
        return {"reused": 0, "same_frozen_config": bool(same_frozen)}
    mine = {r["id"]: RL.orb_digest(r["orb"]) for r in RL.read_jsonl(out / "prep.jsonl") if r.get("status") == "ok"}
    theirs = {r["id"]: RL.orb_digest(r["orb"]) for r in RL.read_jsonl(ROOT / ru["prep"]) if r.get("status") == "ok"}
    mu_stored = {r["id"]: r.get("mu") for r in RL.read_jsonl(ROOT / ru["predict"]) if r.get("status") == "ok"}
    n = 0
    why = collections.Counter()
    with open(ROOT / ru[key]) as src, open(path, "a") as dst:
        for line in src:
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                continue
            j = want.get(rec.get("id"))
            if j is None:
                continue
            o = rec["orbit"]
            hs = [str(int(h)) for h in j["cfg"]["horizons"]]
            if mine.get(o) is None or mine.get(o) != theirs.get(o):
                why["orb differs"] += 1
            elif int(rec["rho_index"]) != int(j["rho_index"]) or float(rec["rho"]) != float(j["rho"]):
                why["rung differs"] += 1
            elif rec.get("status") == "error" or rec.get("tol") != float(j["cfg"]["tol"]) or sorted(rec.get("horizons") or {}) != sorted(hs):
                why["run settings differ or the stored record is an error"] += 1
            elif mu_stored.get(o) is None or float(mu_stored[o]) != float(j["mu"]):
                why["mu differs"] += 1
            else:
                rec["reused_from"] = ru[key]
                dst.write(json.dumps(rec) + "\n")
                del want[rec["id"]]
                n += 1
    return {"reused": n, "not_reused_because": dict(why), "same_frozen_config": True}


def fresh_check(ctx, todo):
    """Rehearsal only: for the earliest selected orbits named by reuse.fresh_check, the neighbours
    k of every rung are run fresh by the worker of this pipeline and compared with the stored
    round-3 records outside the timing fields. Written to fresh_check.jsonl and fresh_check.json."""
    import r4_workers as W
    from rfi import jobs
    cfg, sc, out = ctx["cfg"], ctx["sc"], ctx["out"]
    fc = (sc.get("reuse") or {}).get("fresh_check")
    if not RL.is_rehearsal(cfg) or not fc:
        return None
    sel = RL.selected_entries(out)
    first = [e["id"] for e in sel[:int(fc["orbits"])]]
    ks = set(int(k) for k in fc["k"])
    mine = [j for j in todo if j["orb"]["id"] in first and j["k"] in ks]
    path = out / "fresh_check.jsonl"
    RL.drop_error_lines(path)
    jobs.run(W.neighbour_work, mine, path, workers=ctx["workers"], log_every=10 ** 9)
    fresh = {r["id"]: r for r in RL.read_jsonl(path)}
    stored = {r["id"]: r for r in RL.read_jsonl(out / "neighbours.jsonl") if r.get("reused_from")}
    both = [i for i in fresh if i in stored]
    differ = [i for i in both if W.without_timing(fresh[i]) != W.without_timing(stored[i], also=("reused_from",))]
    res = {"orbits": first, "k": sorted(ks), "fresh_runs": len(fresh), "compared_with_a_stored_record": len(both),
           "equal_outside_the_timing_fields": len(both) - len(differ), "differ": differ[:20],
           "cpu_seconds_fresh": float(sum(r.get("cpu_total") or 0.0 for r in fresh.values()))}
    RL.write_json(out / "fresh_check.json", res, cfg)
    print(f"fresh check, set {ctx['name']}: {json.dumps(res)}", flush=True)
    return res


def run_jobs(ctx, stage, todo, expect):
    import r4_workers as W
    from rfi import jobs
    cfg, out, workers, name = ctx["cfg"], ctx["out"], ctx["workers"], ctx["name"]
    path = out / RL.RECORD_FILE[stage]
    func = W.long_work if stage in ("long", "recheck_long") else W.neighbour_work
    what = {"neighbours": "main", "recheck": "recheck", "long": "long", "recheck_long": "recheck_long"}[stage]
    t0 = time.time()
    n_err = RL.drop_error_lines(path)
    reuse = reuse_stored_records(ctx, stage, todo, path)
    have = {r["id"] for r in RL.read_jsonl(path)}
    n_fresh = sum(1 for j in todo if j["id"] not in have)
    if RL.is_rehearsal(cfg):
        cap = int(cfg["rehearsal"]["max_fresh_long_jobs" if stage in ("long", "recheck_long") else "max_fresh_main_jobs"])
        if n_fresh > cap:
            raise SystemExit(f"REFUSED (rehearsal): {n_fresh} fresh jobs of stage {stage}, set {name}; the rehearsal config "
                             f"allows {cap}. Nothing was run.")
    log_every = int(cfg.get("log_every", 500))
    info = jobs.run(func, todo, path, workers=workers, log_every=log_every)
    n_lost = len(info["failed_ids"])
    if n_lost:
        lost = set(info["failed_ids"])
        print(f"stage {stage}, set {name}: {n_lost} jobs were handed back as lost; they are run again in pieces", flush=True)
        still = run_lost_jobs_apart(func, [j for j in todo if j["id"] in lost], path, workers, log_every)
        info = dict(info, ran=info["ran"] + n_lost - len(still), failed_ids=still)
    want = {j["id"] for j in todo}
    rows = [r for r in RL.read_jsonl(path) if r["id"] in want]
    per = collections.defaultdict(collections.Counter)
    for r in rows:
        c = per[r["orbit"]]
        c["n"] += 1
        for k in ("cpu_integrate", "cpu_indicators", "cpu_linear", "cpu_total", "wall_seconds"):
            c[k] += float(r.get(k) or 0.0)
        c["linear_errors"] += bool(r.get("linear_error"))
        c["errors"] += r.get("status") == "error"
    tcols = ["orbit_id", "measurement", "n_expected", "n", "cpu_integrate", "cpu_indicators", "cpu_linear", "cpu_total",
             "wall_seconds", "linear_errors", "errors"]
    trows = []
    tf = out / "timing.csv"
    if tf.exists():
        trows = [r for r in RL.read_csv_rows(tf)[1] if r["measurement"] != what]
    order = [o for o in expect if o in per]
    trows += [{"orbit_id": o, "measurement": what, "n_expected": expect[o], **{k: per[o][k] for k in tcols[3:]}} for o in order]
    tf.write_text(RL.csv_text(tcols, trows))
    summary = {"measurement": what, "jobs": len(todo), "orbits": len(expect), "ran_now": info["ran"],
               "skipped_done": info["skipped"], "reuse": reuse, "fresh_jobs_at_the_start": n_fresh,
               "failed": len(info["failed_ids"]), "lost_and_run_again_in_pieces": n_lost,
               "error_lines_dropped_at_the_start": n_err,
               "status_counts": dict(collections.Counter(str(r.get("status")) for r in rows)),
               "linear_errors": int(sum(bool(r.get("linear_error")) for r in rows)),
               "cpu_seconds_total": float(sum(r.get("cpu_total") or 0 for r in rows)),
               "cpu_seconds_run_now": float(sum(r.get("cpu_total") or 0 for r in rows if not r.get("reused_from"))),
               "wall_seconds_now": time.time() - t0, "workers": workers}
    if stage == "neighbours":
        fc = fresh_check(ctx, todo)
        if fc is not None:
            summary["fresh_check"] = {k: fc[k] for k in ("fresh_runs", "compared_with_a_stored_record", "equal_outside_the_timing_fields")}
    summary["chain"] = RL.append_chain(cfg, ctx["root"], name, stage, path)
    print(f"stage {stage} DONE, set {name}: {json.dumps(RL.jsonable(summary))}", flush=True)
    if info["failed_ids"] or summary["status_counts"].get("error") or summary["linear_errors"]:
        summary["ended_with_jobs_in_error"] = True
        RL.log_stage(cfg, out, SCRIPT, stage, ctx["t0"], summary, workers, name)
        n_now = RL.job_stage_state(out, stage)["ended_with_jobs_in_error"]
        raise SystemExit("some jobs were lost, ended with status 'error' or lack a linear excursion "
                         f"(starts of this stage that ended so: {n_now}; at most {RL.MAX_STARTS_THAT_END_WITH_JOBS_IN_ERROR}). "
                         "Start the same command again: lost jobs and jobs with status 'error' are run again; a record "
                         "that lacks its linear excursion is kept and is not run again")
    return summary


def stage_jobs(ctx, stage):
    fixed = require_before(ctx, stage)
    todo, expect = make_jobs(ctx, stage)
    if not todo:
        print(f"stage {stage}: nothing to run for set {ctx['name']}", flush=True)
        path = ctx["out"] / RL.RECORD_FILE[stage]
        if stage in ("long", "recheck_long") and not path.exists():
            path.write_text("")
        return {"measurement": stage, "jobs": 0, "seal": fixed["seal"], "chain": RL.append_chain(ctx["cfg"], ctx["root"], ctx["name"], stage, path)}
    print(f"[{time.strftime('%H:%M:%S')}] stage {stage}, set {ctx['name']}: {len(expect)} orbits, {len(todo)} jobs -> "
          f"{RL.RECORD_FILE[stage]} (workers {ctx['workers']}); seal {fixed['seal']}", flush=True)
    s = run_jobs(ctx, stage, todo, expect)
    s["seal_checked_before_the_runs"] = fixed["seal"]
    return s


# ---------------------------------------------------------------------------------------------
# stages 4, 5, 9: tables and the plan
# ---------------------------------------------------------------------------------------------
def stage_tables(ctx):
    import r4_tables as T
    fixed = require_before(ctx, "tables")
    rows, meta = T.write_tables(ctx["out"], ctx["cfg"], ctx["name"], fixed, ctx["anchor"]["sha256"])
    s = {"n_orbits": meta["n_orbits"], "n_complete": meta["n_complete"], "rho50_code_counts_v2_final": meta["rho50_code_counts_v2_final"],
         "recheck": meta["recheck"], "orbit_table_sha256": meta["sha256"]["orbit_table.csv"],
         "share_curves_sha256": meta["sha256"]["share_curves.csv"], "seal": fixed["seal"]}
    print(f"STAGE 4 tables DONE, set {ctx['name']}: {json.dumps(s)}", flush=True)
    return s


def stage_horizon_plan(ctx):
    import r4_tables as T
    cfg, out, name = ctx["cfg"], ctx["out"], ctx["name"]
    fixed = require_before(ctx, "horizon_plan")
    ps = ctx["plan"]["sets"][name]
    plan = T.horizon_plan(out, cfg, name, ps)
    plan["seal"] = fixed["seal"]
    text = RL.json_text(RL.stamp(cfg, plan))
    f = out / "horizon_plan.json"
    if f.exists():
        if f.read_text() != text:
            raise SystemExit(f"REFUSED: {f} exists and differs from the plan computed now. The plan is written once, before any "
                             "long run of the set. Nothing was written.")
        print("horizon_plan.json exists and equals the plan computed now; nothing was rewritten", flush=True)
    else:
        if (out / "neighbours_long.jsonl").exists():
            raise SystemExit(f"REFUSED: {out}/neighbours_long.jsonl exists and horizon_plan.json does not. Nothing was written.")
        f.write_text(text)
    s = {"orbits": len(plan["orbits"]), "planned": int(sum(o["planned"] for o in plan["orbits"])),
         "no_plan": [{"id": o["id"], "why": o["why_no_plan"]} for o in plan["orbits"] if not o["planned"]],
         "long_runs_planned": int(sum(len(o["rungs"]) for o in plan["orbits"]) * int(cfg["neighbours"]["n_per_rung"])),
         "cpu_main_on_planned_rungs": float(sum(o["cpu_main_on_planned_rungs"] for o in plan["orbits"])),
         "horizon_plan_sha256": RL.sha256(f)}
    print(f"STAGE 5 horizon_plan DONE, set {name}: {json.dumps(s)}", flush=True)
    return s


def stage_horizon_tables(ctx):
    import r4_tables as T
    require_before(ctx, "horizon_tables")
    s = T.write_horizon_tables(ctx["out"], ctx["cfg"], ctx["name"], horizon_first_n_in_force(ctx))
    print(f"STAGE 9 horizon_tables DONE, set {ctx['name']}: {json.dumps(s)}", flush=True)
    return s


# ---------------------------------------------------------------------------------------------
# stage 6: the second decision point of the cost rule (lock section 10, PL-48)
# ---------------------------------------------------------------------------------------------
def cost_after_main(cfg, plan, main_cpu_seconds, plans):
    """The projection after the main runs, as lock section 10 words it (PL-48), and the cuts that
    it applies. main_cpu_seconds: {plays: sum of cpu_total over the main runs of the set, 0 for a
    set that was cut or not run}; plans: {plays: [(rank, cpu_main_on_planned_rungs), ...]} for the
    sets that play N1, N2, N3. Only cuts 1 and 3 can be applied here, in that order, one at a time
    while the projection is above the ceiling. Pure: no file is read."""
    cr = cfg["cost_rule"]
    ceiling = float(cr["ceiling_cpu_hours"])
    before = list(plan["cuts_applied_before_the_freeze"])
    first_n = {}
    for ps in plan["sets"].values():
        if ps["plays"] in ("N1", "N2", "N3"):
            first_n[ps["plays"]] = int(ps["horizon_first_n"]) if ps["run"] else 0
    for p in ("N1", "N2", "N3"):
        first_n.setdefault(p, 0)

    def terms():
        t = {"main_" + p: float(main_cpu_seconds.get(p, 0.0)) / 3600.0 for p in ("N1", "N2", "N3", "K", "U4")}
        t["recheck"] = float(cr["recheck_factor"]) * sum(t.values())
        for p in ("N1", "N2", "N3"):
            f = float(cr["long_factor_N1"] if p == "N1" else cr["long_factor_N2_N3"])
            t["long_" + p] = sum(c for rank, c in plans.get(p, []) if rank < first_n[p]) * f / 3600.0
        t["stage1_and_second_code"] = float(cr["stage1_and_second_code_cpu_hours"])
        t["projection"] = sum(t.values())
        return t

    after, steps = [], []
    t = terms()
    steps.append({"cuts_applied_after_the_main_runs": [], "horizon_first_n": dict(first_n), "terms": dict(t)})
    for cut in (1, 3):
        if not t["projection"] > ceiling:
            break
        if cut in before:
            continue
        if cut == 1:
            first_n["N1"] = 0
        else:
            first_n["N2"], first_n["N3"] = min(first_n["N2"], 16), min(first_n["N3"], 16)
        after.append(cut)
        t = terms()
        steps.append({"cuts_applied_after_the_main_runs": list(after), "horizon_first_n": dict(first_n), "terms": dict(t)})
    return {"terms": t, "ceiling_cpu_hours": ceiling, "steps": steps, "cuts_applied_after_the_main_runs": after,
            "horizon_first_n": first_n, "cuts_applied_before_the_freeze": before,
            "projection_above_the_ceiling_after_every_cut_that_can_still_be_applied": bool(t["projection"] > ceiling)}


def stage_cost(ctx):
    cfg, root, plan, freeze = ctx["cfg"], ctx["root"], ctx["plan"], ctx["freeze"]
    main_cpu, plans = {}, {}
    for name in RL.sets_in_order(cfg):
        run, why, _ = RL.set_state(cfg, name, freeze, plan)
        plays = cfg["sets"][name]["plays"]
        if not run:
            main_cpu[plays] = 0.0
            continue
        out = root / name
        fixed = RL.check_seal(out, name, cfg, freeze)
        RL.check_set_in_anchor(ctx["anchor"], name, fixed["seal"])
        need = ["neighbours", "recheck"]
        not_over = [s for s in need if not RL.job_stage_state(out, s)["over"]]
        if not_over or not (out / "tables_meta.json").exists():
            raise SystemExit(f"REFUSED: stage cost comes after the stages neighbours, recheck and tables of every set that is "
                             f"run; set {name} is not there yet. Nothing was written.")
        _, trows = RL.read_csv_rows(out / "timing.csv")
        main_cpu[plays] = float(sum(float(r["cpu_total"]) for r in trows if r["measurement"] == "main"))
        if plays in ("N1", "N2", "N3"):
            if not (out / "horizon_plan.json").exists():
                raise SystemExit(f"REFUSED: stage cost needs horizon_plan.json of set {name}. Nothing was written.")
            if (out / "neighbours_long.jsonl").exists():
                print(f"NOTE: a long run of set {name} exists already", flush=True)
            plans[plays] = [(int(o["rank"]), float(o["cpu_main_on_planned_rungs"])) for o in RL.read_json(out / "horizon_plan.json")["orbits"]]
    res = cost_after_main(cfg, plan, main_cpu, plans)
    res.update({"anchor_sha256": ctx["anchor"]["sha256"], "written": RL.utc_now()})
    obj = RL.stamp(cfg, res)
    f = root / "cost_after_main.json"
    if f.exists():
        old = RL.read_json(f)
        if {k: v for k, v in old.items() if k != "written"} != {k: v for k, v in RL.jsonable(obj).items() if k != "written"}:
            raise SystemExit(f"REFUSED: {f} exists and differs from the projection formed now. It is written once, before any "
                             "long run. Nothing was written.")
        print("cost_after_main.json exists and equals the projection formed now; nothing was rewritten", flush=True)
    else:
        RL.write_json(f, obj)
    info = {"projection_cpu_hours": res["terms"]["projection"], "ceiling_cpu_hours": res["ceiling_cpu_hours"],
            "cuts_applied_after_the_main_runs": res["cuts_applied_after_the_main_runs"], "horizon_first_n": res["horizon_first_n"],
            "terms": res["terms"], "sha256": RL.sha256(f)}
    print(f"STAGE 6 cost DONE: {json.dumps(info)}", flush=True)
    return info


# ---------------------------------------------------------------------------------------------
# stages 10, 11: the hand-over to the analysis (the only call across the two halves)
# ---------------------------------------------------------------------------------------------
def _hand_over(ctx, script, args, done_prefix):
    f = HERE / script
    if not f.exists():
        raise SystemExit(f"STOPPED: experiments/137_round4_test/{script} does not exist (the agent `analysis` writes it); "
                         "nothing was analysed")
    cmd = [sys.executable, "-B", str(f), "--config", str(ctx["cfg_path"])] + args + ["--anchor", ctx["anchor"]["sha256"]]
    print("hand-over: " + " ".join(cmd), flush=True)
    res = subprocess.run(cmd, cwd=str(ROOT), stdout=subprocess.PIPE, text=True)
    sys.stdout.write(res.stdout)
    sys.stdout.flush()
    lines = [ln for ln in res.stdout.splitlines() if ln.strip()]
    last = lines[-1] if lines else ""
    if res.returncode or not last.startswith(done_prefix):
        raise SystemExit(f"STOPPED: {script} ended with exit code {res.returncode} and the last line {last[:120]!r}; the stage "
                         "is not done (a report of an earlier start, if one exists, is not the report of this start)")
    return {"ran": True, "returncode": res.returncode, "last_line": last}


def stage_analyse(ctx):
    require_before(ctx, "analyse")
    return _hand_over(ctx, "r4_analyse.py", ["--set", ctx["name"]], f"set {ctx['name']}:")


def stage_conclude(ctx):
    return _hand_over(ctx, "r4_conclude.py", [], "conclusion:")


# ---------------------------------------------------------------------------------------------
def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--config", required=True)
    ap.add_argument("--stage", choices=STAGES, required=True)
    ap.add_argument("--set", dest="set_name", default=None, help="one set of the config; without it a stage of a set is run "
                                                                 "for every set in the order of the config")
    ap.add_argument("--workers", type=int, default=None)
    ap.add_argument("--manifest-sha256", default=None, help="the SHA-256 of ROUND4_FREEZE_MANIFEST.txt as it stands in "
                                                            "LOGBOOK.md; needed by every stage of a test run")
    ap.add_argument("--anchor", default=None, help="the SHA-256 of seals_anchor.json; needed by every stage after the anchor")
    a = ap.parse_args(argv)
    RL.require_sealed()
    cfg, cfg_path, cfg_sha = RL.load_config(a.config)
    workers = RL.n_workers(cfg, a.workers)
    # test: stops here unless the freeze holds and this config is the one that the manifest lists; rehearsal: guard 3
    freeze = RL.check_freeze(cfg, a.manifest_sha256, cfg_path, cfg_sha)
    if not RL.is_rehearsal(cfg):
        freeze["entries"] = RL.freeze_state(a.manifest_sha256)["entries"]
    RL.be_nice(int(cfg.get("nice", 5)))
    frozen = RL.frozen_config(cfg)
    root = RL.out_root_of(cfg)
    plan = RL.effective_plan(cfg)
    stage = a.stage
    if a.set_name is not None and a.set_name not in cfg["sets"]:
        raise SystemExit(f"--set must be one of {list(cfg['sets'])}")
    if stage in RUN_STAGES and a.set_name is not None:
        raise SystemExit(f"REFUSED: stage {stage} belongs to the run and takes no --set")
    anchor = None
    if stage not in BEFORE_THE_ANCHOR:
        anchor = RL.check_anchor(cfg, cfg_sha, root, a.anchor, freeze)
    base = {"cfg": cfg, "cfg_path": cfg_path, "cfg_sha": cfg_sha, "workers": workers, "frozen": frozen, "freeze": freeze,
            "root": root, "plan": plan, "anchor": anchor}
    root.mkdir(parents=True, exist_ok=True)
    if stage in RUN_STAGES:
        print(RL.banner(cfg, f"stage {stage}, config {cfg_path.name} ({cfg_sha[:12]}) -> {RL.rel(root)}"), flush=True)
        t0 = time.time()
        RL.log_start(cfg, root, SCRIPT, stage, workers)
        info = {"anchor": stage_anchor, "cost": stage_cost, "conclude": stage_conclude}[stage](dict(base, t0=t0))
        RL.log_stage(cfg, root, SCRIPT, stage, t0, info, workers)
        return 0
    names = [a.set_name] if a.set_name else RL.sets_in_order(cfg)
    for name in names:
        sc = cfg["sets"][name]
        out = root / name
        t0 = time.time()
        if stage == "standins":
            print(RL.banner(cfg, f"set {name}, stage standins"), flush=True)
            RL.log_start(cfg, root, SCRIPT, stage, workers, name)
            info = stage_standins(dict(base, name=name, sc=sc, out=out, t0=t0))
            RL.log_stage(cfg, root, SCRIPT, stage, t0, info, workers, name)
            continue
        run, why, ladder = RL.set_state(cfg, name, freeze, plan)
        if not run:
            RL.log_start(cfg, root, SCRIPT, stage, workers, name)
            RL.write_not_run(cfg, out, name, why)
            if anchor is not None:
                RL.check_set_in_anchor(anchor, name, None)
            print(RL.banner(cfg, f"set {name}, stage {stage}: the set is not run ({why}); nothing was computed"), flush=True)
            RL.log_stage(cfg, root, SCRIPT, stage, t0, {"not_run": why}, workers, name)
            continue
        if stage in HORIZON_STAGES and not sc.get("horizon"):
            print(RL.banner(cfg, f"set {name}, stage {stage}: the set has no horizon list; nothing was computed"), flush=True)
            continue
        print(RL.banner(cfg, f"set {name} (plays {sc['plays']}), stage {stage}, config {cfg_path.name} ({cfg_sha[:12]}), workers "
                             f"{workers} -> {RL.rel(out)}"), flush=True)
        RL.open_run_folder(out, cfg, cfg_path, cfg_sha, name, SCRIPT, freeze, anchor["sha256"] if anchor else None)
        ctx = dict(base, name=name, sc=sc, out=out, ladder=ladder, t0=t0)
        RL.log_start(cfg, out, SCRIPT, stage, workers, name)
        if stage == "predict":
            info = stage_predict(ctx)
        elif stage == "second_code":
            info = stage_second_code(ctx)
        elif stage == "seal":
            info = stage_seal(ctx)
        elif stage in RL.JOB_STAGES:
            info = stage_jobs(ctx, stage)
        elif stage == "tables":
            info = stage_tables(ctx)
        elif stage == "horizon_plan":
            info = stage_horizon_plan(ctx)
        elif stage == "horizon_tables":
            info = stage_horizon_tables(ctx)
        else:
            info = stage_analyse(ctx)
        RL.log_stage(cfg, out, SCRIPT, stage, t0, info, workers, name)
    return 0


if __name__ == "__main__":
    sys.exit(main())
