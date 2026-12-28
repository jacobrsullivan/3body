"""Experiment 110: the round-3 test pipeline, one set at a time.

STATUS ON 26 DECEMBER 2026: DEVELOPMENT PHASE. Nothing here is frozen, and this script has been run
on development orbits only (config_rehearsal.json). With a config of phase "test" every stage
except "sets" refuses to start until ROUND3_FREEZE_MANIFEST.txt exists in the campaign folder and
holds (r3_lib.check_freeze); a second lock refuses any id of a test list whatever the config says
(r3_lib.refuse_unfrozen). Repaired on 26 December 2026 after three adversarial reviews
(notes/15_round3_review_response.md), and once more after the last check before the freeze
(notes/17_prefreeze_response.md).

    PY=.env/bin/python; E=experiments/110_round3_test
    $PY $E/r3_run.py --config $E/config_rehearsal.json --set dev_H --stage all --workers 3
    $PY $E/r3_run.py --config $E/config_round3.json --stage sets          # lists only

The seal. Stage 1 writes predictions.sha256 with three lines: the SHA-256 of predictions.csv, of
selection.json and of the preparation rows of the selected orbits (the reference state and the
scales that every neighbour run starts from). The SHA-256 of those three lines is the SEAL of the
set. Stage 1 prints it; the coordinator writes it into LOGBOOK.md. In a test run
    - stage 1 never replaces fixed predictions: when predictions.sha256 exists and what is
      computed now differs, it stops and writes nothing;
    - every later stage needs the option --seal with the logged value and stops when the files
      do not carry it;
    - a neighbour stage also stops unless the predictions of ALL sets of the config are fixed;
    - `--stage all` is refused (it would leave no pause in which the seal is logged);
    - a stage is started only after the job stages before it in the order neighbours, second,
      recheck, tables have ended for the set, and a job stage that ended three times with jobs
      in error is not started again (require_stages_over; r3_lib.job_stage_state).

Job stages (neighbours, second, recheck). A job that the frozen job runner hands back as lost is
run again in pieces within the same start, so that a job which ends its worker process loses
only itself (run_lost_jobs_apart). A start that ends with a job lost, with status 'error' or
without its linear excursion writes its end into stages.jsonl with the mark
`ended_with_jobs_in_error` and exits with code 1. Every start of every stage writes its number
of worker processes into stage_starts.jsonl, and every end into stages.jsonl. The stage analyse
exits with code 1 when r3_analyse.py did.

Stages, in the order of decision 5 of the round-3 design
    sets        (before the freeze) the lists: set A is rebuilt and compared with its SHA-256, the
                draw of C2 is written, the list of D is checked, the lists of the generated sets
                L, H and U are counted and compared with their exclusion lists. Only ids are read
                (set A: also the stored rung-0 labels of opening 1; generated sets: also the three
                family parameters). Nothing is computed on an orbit.
    predict     STAGE 1. Labeller A at rung 0, preparation (frozen workers of experiment 080:
                closure, refinement, twist, scales), then every prediction and the strata
                (r3_predict.py), then the selection rule of the set. Writes labels.jsonl,
                prep.jsonl, predict.jsonl, selection.json, predictions.csv and predictions.sha256,
                and prints the SHA-256 of predictions.csv.
    neighbours  STAGE 2. Refuses to start unless predictions.sha256 exists and equals the files
                (test run: also the seal given with --seal, and the predictions of every set).
                Neighbour runs with the frozen run settings (o3.run of config_lockbox.json), the
                frozen sampler and the frozen worker, as experiments/090_replication ran R3 and R4;
                one JSON line per neighbour in neighbours.jsonl; resumable.
    second      the second measurement at a longer horizon (same neighbours) for the orbits named
                by the set's `second_measurement`; neighbours_long.jsonl. Set D: every rung of
                the 32 short-horizon orbits. Set U: the rungs around the fall of the share curve
                at the main horizon, for the earliest 12 selected in-scope orbits (second_plan.json).
                An orbit whose main runs are not complete is left out of the plan and named in it.
    recheck     every k-th neighbour again at another tolerance (config key recheck_tol);
                reported, never used to change a label.
    tables      STAGE 3a. r3_tables.py: orbit_table.csv, share_curves.csv, tables_meta.json.
    analyse     STAGE 3b. Hands over to r3_analyse.py (written by the statistics agent):
                `python r3_analyse.py --config <config> --set <set>`.
    all         predict, neighbours, second, recheck, tables, analyse (development rehearsal
                only; refused in a test run).

Selection rules (stage 1)
    Groups, from the orbit alone: in_scope; short_horizon (linearly stable, out of scope only
        because of the 20-turn condition); out_of_scope_other (linearly stable, out of scope for
        another reason); linearly_unstable; undecided; prep_failed; predict_failed.
    fixed list (set A; rehearsal lists)   every listed orbit is labelled, prepared and predicted.
        An orbit is measured when its group is named in `measure_groups` (set A: in_scope and
        linearly_unstable); the other orbits are counted and not measured.
    walk (sets D, C2, L, H, U; rehearsal walks)   the candidates are walked in draw order. An
        orbit is taken into a group named in `quota` while that group is not full. The walk stops
        at the earliest candidate at which every quota is full. A group named in `search_limits`
        is pursued only among the earliest N candidates (N = its limit): once N candidates have
        been walked, the walk no longer waits for that group. Orbits of that group met before the
        walk stops are still taken while the group is not full. Linearly stable orbits that are
        out of scope are counted and not measured, unless their group has a quota (set D:
        short_horizon). The walk is computed in pools; the candidates walked, the orbits selected
        and every count are those up to the stop and do not depend on the pool sizes.
    No selection step reads a stored outcome or a stored label of a test orbit: the verdict of
    every orbit is computed by labeller A in this stage.
"""
from __future__ import annotations

import argparse
import collections
import json
import math
import subprocess
import sys
import time

sys.dont_write_bytecode = True
import r3_lib as RL  # noqa: E402
from r3_lib import ROOT, HERE  # noqa: E402

SCRIPT = "r3_run.py"
STAGES = ("sets", "predict", "neighbours", "second", "recheck", "tables", "analyse", "all")
WALK_KINDS = ("candidate_walk", "generated_walk", "development_walk", "development_generated_walk")
NOT_MEASURABLE = ("prep_failed", "predict_failed", "undecided")
FIRST_COLUMNS = ["set", "orbit_id", "group", "lin_seed_index", "n_periods", "mid", "n_periods_long", "second_measurement",
                 "verdict", "linearly_stable", "twist_status", "in_scope", "out_of_scope_only_turns",
                 "scope_linearly_stable", "scope_twist_ok", "scope_off_line", "scope_angle_margin", "scope_turns",
                 "prediction_kind", "abstain_reason", "P_abstains", "P_infinite", "primary_name",
                 "P", "PE", "rho_geo", "rho_S2", "C3", "PN", "PEN", "cap_E", "cap_N", "E_perp", "N3", "h3_max",
                 "PE_binds", "PN_binds", "rho_cov_c", "rho_cov_c_PE", "rho_cov_c_PN", "rho_cov", "rho_self", "aLb",
                 "rho_geo_dense", "P_dense", "E_perp_dense", "rho_geo_K1", "rho_first_prim", "aLb_long",
                 "stratum", "X_band", "beta_band", "large_displacement", "level_shift_median_at_rung_nearest_P",
                 "level_shift_rung", "level_shift_rung_index", "beta", "q", "e", "q_in", "q_out", "X",
                 "NN", "NN_grid_steps", "NN_band", "named_under_data"]
NOT_IN_CSV = ("id", "cpu_predict", "status", "error")       # timing and bookkeeping stay in predict.jsonl


# ---------------------------------------------------------------------------------------------
# numbers of the config against the code
# ---------------------------------------------------------------------------------------------
def check_numbers(cfg):
    """Every number of the candidates and of the scope that the config states must be the number
    the code uses. The config is the registered statement; the code must not differ from it."""
    import r3_candidates as C
    import r3_predict as P
    import r3_tables as T
    T.check_label_numbers(cfg)
    c = cfg["candidates"]
    import r3_caps as CAP
    p = c["comparator_C2_rho_geo"]
    want = {"f1_f2": C.GEO_F12, "f3": C.GEO_F3, "f4": C.GEO_F4, "order_cap": C.ORDER_CAP, "share": C.SHARE,
            "n_directions": C.GEO_NDIR, "phase_step": C.GEO_PHASE_STEP, "n_phases": P.G}
    bad = {k: (p.get(k), v) for k, v in want.items() if float(p.get(k, math.nan)) != float(v)}
    if list(p["direction_seed"]) != list(C.GEO_SEED) or list(CAP.GEO_SEED) != list(C.GEO_SEED) or CAP.GEO_NDIR != C.GEO_NDIR \
            or CAP.GEO_PHASE_STEP != C.GEO_PHASE_STEP or list(CAP.COV_SEED) != list(C.COV_SEED) or CAP.COV_NDIR != C.COV_NDIR:
        bad["direction_seed"] = (p["direction_seed"], C.GEO_SEED)
    pe = c["primary_P"]
    want_pe = {"C_E": CAP.C_E, "n_shape_directions": CAP.N_ANGLE, "turning_point_floor": CAP.TANGENT_FLOOR,
               "eigenvalue_tolerance": CAP.EIG_TOL, "turning_points_reported_apart_above": CAP.TURN_MAX}
    bad.update({k: (pe.get(k), v) for k, v in want_pe.items() if float(pe.get(k, math.nan)) != float(v)})
    if pe.get("name") != CAP.PRIMARY or pe.get("column") != "P":
        bad["primary"] = (pe.get("name"), CAP.PRIMARY)
    r = c["reported_no_bar"]
    if float(r["PN"]["C_N"]) != CAP.C_N:
        bad["C_N"] = (r["PN"]["C_N"], CAP.C_N)
    if float((cfg.get("strata") or {}).get("large_displacement_threshold", P.LEVEL_SHIFT_DEFAULT)) != P.LEVEL_SHIFT_DEFAULT:
        bad["large_displacement_threshold"] = cfg["strata"]["large_displacement_threshold"]
    if float(r["rho_cov_c"]["constant"]) != C.COV_C_TUNED or list(r["rho_cov_c"]["direction_seed"]) != list(C.COV_SEED) \
            or int(r["rho_cov_c"]["n_directions"]) != C.COV_NDIR:
        bad["rho_cov_c"] = r["rho_cov_c"]
    if float(r["aLb"]["log10_a"]) != C.ALB_LOG10_A or float(r["aLb"]["b"]) != C.ALB_B or int(r["aLb"]["seed"]) != P.SEED_084:
        bad["aLb"] = r["aLb"]
    k = c["primitive_orbit"]
    if int(k["K_max"]) != CAP.K_MAX or float(k["method_A_state_mismatch_below"]) != CAP.K_TOL:
        bad["primitive_orbit_C"] = k
    if int(k["K_max"]) != P.KMAX or float(k["method_A_state_mismatch_below"]) != P.TOL_RETURN \
            or float(k["method_B_off_class_amplitude_below"]) != P.TOL_FOURIER \
            or float(k["method_B_eigenvalue_distance_below"]) != P.TOL_EIGEN or int(k["method_B_samples"]) != P.N_FOURIER:
        bad["primitive_orbit"] = k
    sc_ = cfg["scope"]
    for k_, v_ in P.SCOPE_DEFAULT.items():
        if float(sc_.get(k_, math.nan)) != float(v_):
            bad["scope." + k_] = (sc_.get(k_), v_)
    if bad:
        raise SystemExit(f"REFUSED: numbers of the config differ from the code: {bad}")


def c3_radius(cfg, sc):
    """The one radius of comparator C3 for a set: read from the file named in the config (checked
    against its SHA-256), key `C3_key` of the set. The file is written before the freeze from
    development data only (r3_dev_checks.py c3). None when the set names no key."""
    key = sc.get("C3_key")
    if key is None:
        return None
    c3 = cfg["candidates"]["comparator_C3"]
    f = ROOT / c3["file"]
    if not f.exists():
        raise SystemExit(f"REFUSED: the file of comparator C3, {c3['file']}, does not exist")
    if RL.sha256(f) != c3["sha256"]:
        raise SystemExit(f"REFUSED: {c3['file']} does not have the SHA-256 written in the config")
    return float(json.loads(f.read_text())["radii"][key]["C3"])


# ---------------------------------------------------------------------------------------------
# stage: sets (before the freeze; ids only)
# ---------------------------------------------------------------------------------------------
def stage_sets(cfg, names):
    import r3_sets as S
    out = {"status": "DEVELOPMENT PHASE: lists of the round-3 sets; only ids were read (set A: also the stored "
                     "rung-0 labels of opening 1; generated sets: also the three family parameters); nothing was "
                     "computed on an orbit",
           "written": time.strftime("%Y-%m-%d %H:%M:%S"), "sets": {}}
    for name in names:
        sc = cfg["sets"][name]
        kind = sc["kind"]
        if kind == "opened_family_stratified":
            _, info = S.build_A(sc)
            out["sets"][name] = info
            print(f"set {name}: rerun of the exclusion logic: {info['n_excluded_rerun']} orbits excluded "
                  f"({info['n_excluded_not_among_the_417_rerun']} outside the 417); candidate file SHA-256 of the rerun "
                  f"{info['sha256_of_the_rerun']}; expected {info['sha256_expected']}; unchanged: {info['unchanged']}; "
                  f"entries {info['n_entries']} {info['entries_by_stratum']}", flush=True)
            if not info["unchanged"]:
                print(f"  WHY: {json.dumps(info['why_changed'])}", flush=True)
        elif kind == "candidate_walk":
            f = ROOT / sc["candidates_file"]
            info = {}
            if sc.get("draw"):
                cand, excl = S.draw_C2(dict(sc["draw"], source=sc["source"], subset=sc["subset"],
                                            exclusion_scan=sc.get("exclusion_scan")), write=False)
                text = S.json_text(cand)
                if f.exists() and f.read_text() != text:
                    alt = f.with_name(f.stem + "_rerun.json")
                    alt.write_text(text)
                    RL.write_json(alt.with_name(alt.stem.replace("candidates", "exclusions") + ".json"), excl)
                    info["draw"] = {"unchanged": False, "written_beside": str(alt.relative_to(ROOT))}
                else:
                    if not f.exists():
                        f.parent.mkdir(parents=True, exist_ok=True)
                        f.write_text(text)
                        RL.write_json(f.with_name(f.stem.replace("candidates", "exclusions") + ".json"), excl)
                    info["draw"] = {"unchanged": True}
                info["draw"].update({"n_records": cand["n_records"], "n_ids_named": cand["n_ids_named"],
                                     "n_records_of_the_same_orbit_as_a_named_record": cand["n_records_of_the_same_orbit_as_a_named_record"],
                                     "n_eligible": cand["n_eligible"], "n_listed": cand["n_listed"],
                                     "files_with_ids": len(excl["files_with_ids"]),
                                     "whole_family_files_not_counted": excl["whole_family_files_not_counted"]})
            info["candidates_file"] = sc["candidates_file"]
            info["sha256_now"] = RL.sha256(f) if f.exists() else None
            info["sha256_in_config"] = sc.get("candidates_sha256")
            info["sha256_equal"] = bool(info["sha256_now"] and info["sha256_now"] == sc.get("candidates_sha256"))
            if f.exists():
                ids = json.loads(f.read_text())["candidates_in_draw_order"]
                info["not_named_check"] = S.check_candidates_not_named(sc, f"{sc['source']}/{sc['subset']}", ids)
            out["sets"][name] = info
            print(f"set {name}: {json.dumps(info)}", flush=True)
        elif kind == "generated_walk":
            _, _, info = S.generated_entries(sc)
            info["note"] = ("only the list was read (ids, masses, starting states, the three family parameters); "
                            "nothing was computed on a candidate")
            out["sets"][name] = info
            print(f"set {name}: {json.dumps(info)}", flush=True)
        elif kind in ("development_generated_list", "development_generated_walk"):
            _, _, info = S.development_generated_entries(sc)
            out["sets"][name] = info
            print(f"set {name}: {json.dumps(info)}", flush=True)
        else:
            _, info = S.development_entries(sc)
            out["sets"][name] = info
            print(f"set {name}: {json.dumps(info)}", flush=True)
    return out


# ---------------------------------------------------------------------------------------------
# stage 1: preparation, predictions, selection
# ---------------------------------------------------------------------------------------------
def _stored_labels(sc, ids):
    """{id: {"verdict", "margin"}} of the rung-0 labels that opening 1 stored for the opened family,
    or {} for a set of another family. With label_source = stored_opened_family they are the
    verdict (rehearsal of the earlier rule); with labeller_A_rung0_direct they are carried beside
    the computed verdict for comparison only."""
    from rfi_r3 import catalog_round3 as cat3
    src = sc["label_source"]
    if src == "stored_opened_family" or (src == "labeller_A_rung0_direct" and sc.get("stored_labels_for_comparison")):
        lab = cat3.opened_family_labels()
        return {i: lab[i] for i in ids}
    if src in ("labeller_A_rung0", "labeller_A_rung0_direct"):
        return {}
    raise SystemExit(f"unknown label_source {src}")


def group_of(pred_row, prep_row):
    if not prep_row or prep_row.get("status") != "ok":
        return "prep_failed"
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


def walk_stop(groups, quota, limits):
    """Where a walk stops. groups: the group of each candidate in draw order (as far as computed);
    quota: {group: wanted}; limits: {group: N}, the group is pursued only among the earliest N
    candidates. Returns (n_walked or None, taken): n_walked = the smallest n such that after n
    candidates every group of `quota` is full or, for a group with a limit, n >= its limit; None
    when that is not reached within `groups`. taken[g] = orbits of g taken among those n."""
    taken = collections.Counter()

    def done(n):
        return all(taken[g] >= q or (g in limits and n >= int(limits[g])) for g, q in quota.items())
    if done(0):
        return 0, dict(taken)
    for n, g in enumerate(groups, start=1):
        if g in quota and taken[g] < quota[g]:
            taken[g] += 1
        if done(n):
            return n, dict(taken)
    return None, dict(taken)


def _stop_on_lost_jobs(info, what, name):
    """Stage 1 stops when a job was lost (a worker process died twice): the frozen job runner then
    reports the id and writes no line, and a selection made without that orbit would differ from
    the registered one without notice (review finding code-3). A new start retries the job."""
    if info and info.get("failed_ids"):
        raise SystemExit(f"STOPPED: {len(info['failed_ids'])} {what} jobs of set {name} were lost (a worker process died twice). "
                         "No selection and no predictions were written. Start the same command again to retry them.")


def stage_predict(ctx):
    import r3_sets as S
    import r3_workers as W
    import run_regular_test as rrt
    from rfi import jobs
    cfg, sc, out, name, workers = ctx["cfg"], ctx["sc"], ctx["out"], ctx["name"], ctx["workers"]
    frozen = ctx["frozen"]
    RL.check_freeze(cfg)
    check_numbers(cfg)
    if sc.get("prefilter"):
        raise SystemExit("REFUSED: a prefilter on stored labels is not part of round 3 (decision U5: no selection step "
                         "uses a stored outcome or label of a test orbit)")
    entries, recs, info = S.build_set(cfg, name)
    by_id = {e["id"]: e for e in entries}
    stored = _stored_labels(sc, [e["id"] for e in entries])
    direct = sc["label_source"] == "labeller_A_rung0_direct"
    stored_is_verdict = sc["label_source"] == "stored_opened_family"
    named = sc.get("candidates_named_in_files_under_data")
    named_pos = {int(k) for k in named["draw_positions"]} if named else None
    labeller_runs = sc["label_source"] in ("labeller_A_rung0", "labeller_A_rung0_direct")
    n_p, mid = int(sc["horizon"]["n_periods"]), int(sc["horizon"]["mid"])
    sm = sc.get("second_measurement")
    long = {"n_periods": int(sm["n_periods"]), "mid": int(sm["mid"])} if sm else None
    walk = sc["kind"] in WALK_KINDS
    quota = {k: int(v) for k, v in (sc.get("quota") or {}).items()}
    limits = {k: int(v) for k, v in (sc.get("search_limits") or {}).items()}
    if set(limits) - set(quota):
        raise SystemExit("search_limits names a group that has no quota")
    c3 = c3_radius(cfg, sc)
    numbers = {"rho_cov_constant": cfg["candidates"]["reported_no_bar"]["rho_cov_c"]["constant"],
               "C_E": cfg["candidates"]["primary_P"]["C_E"], "C_N": cfg["candidates"]["reported_no_bar"]["PN"]["C_N"],
               "primary": cfg["candidates"]["primary_P"]["name"], "C3": c3}
    st = sc.get("strata") or {}
    level_shift = None
    if st.get("large_displacement"):
        level_shift = {"ladder": [float(r) for r in sc["rho_ladder"]], "n_neighbours": int(sc["n_neighbours"]),
                       "base_seed": int(frozen["o3"]["run"]["base_seed"]), "phase_mode": frozen["o3"]["run"].get("phase_mode", "uniform"),
                       "threshold": float(cfg["strata"]["large_displacement_threshold"])}

    def process(ids):
        """Label, prepare and predict these orbits; resumable."""
        RL.refuse_unfrozen(ids, "label, prepare or predict")
        lab = {}
        if labeller_runs:
            RL.drop_error_lines(out / "labels.jsonl", key="verdict")
            items = [{"id": i, "rec": rrt.slim_rec(recs[i]), "cfg": frozen["labels"]} for i in ids]
            info_ = jobs.run(W.label_direct_work if direct else W.label_work, items, out / "labels.jsonl", workers=workers, log_every=50)
            _stop_on_lost_jobs(info_, "label", name)
            lab = {r["id"]: r for r in RL.read_jsonl(out / "labels.jsonl")}

        def sbin(i):
            if labeller_runs:
                m = (lab.get(i) or {}).get("margin")
                return int(m is not None and math.isfinite(m) and m > 0)
            return int(stored[i]["verdict"] == "stable")

        RL.drop_error_lines(out / "prep.jsonl")
        items = [{"id": i, "rec": rrt.slim_rec(recs[i]), "cfg": frozen, "S_bin": sbin(i), "direct_label": direct} for i in ids]
        info_ = jobs.run(W.prep_work, items, out / "prep.jsonl", workers=workers, log_every=50)
        _stop_on_lost_jobs(info_, "preparation", name)
        prep = {r["id"]: r for r in RL.read_jsonl(out / "prep.jsonl")}
        RL.drop_error_lines(out / "predict.jsonl")
        items = []
        for i in ids:
            p = prep.get(i)
            if not p or p.get("status") != "ok":
                continue
            e = by_id[i]
            extra = {k: e[k] for k in e if k in ("stratum", "draw_position_in_stratum", "draw_index")}
            extra.update({k[4:]: e[k] for k in e if k.startswith("par_")})       # the family parameters under their own names
            extra.update(S.strata_from_parameters(sc, e))
            extra.update(S.nearest_development_orbit(cfg, sc, i))       # comparator NN: from the id alone
            if named_pos is not None:
                extra["named_under_data"] = int(int(e["lin_seed_index"]) in named_pos)
            items.append({"id": i, "set": name, "prep": p, "stored_label": stored.get(i), "stored_is_verdict": stored_is_verdict,
                          "n_periods": n_p, "mid": mid,
                          "long": long, "lin_seed_index": e["lin_seed_index"], "scope": cfg["scope"],
                          "numbers": numbers, "level_shift": level_shift, "extra": extra})
        info_ = jobs.run(W.predict_work, items, out / "predict.jsonl", workers=workers, log_every=50)
        _stop_on_lost_jobs(info_, "prediction", name)
        pred = {r["id"]: r for r in RL.read_jsonl(out / "predict.jsonl")}
        return prep, pred

    order = [e["id"] for e in entries]
    pools = []
    if not walk:
        prep, pred = process(order)
        walked = order
        measure = set(sc.get("measure_groups") or [])
        n_beyond = 0
    else:
        pool = min(int(sc["pool_initial"]), len(order))
        while True:
            prep, pred = process(order[:pool])
            groups = [group_of(pred.get(i), prep.get(i)) for i in order[:pool]]
            n_stop, _ = walk_stop(groups, quota, limits)
            pools.append({"pool": pool, "stop_found": n_stop is not None})
            if n_stop is not None or pool >= len(order):
                break
            pool = min(pool + int(sc["pool_step"]), len(order))
        walked = order[:n_stop] if n_stop is not None else order[:pool]
        n_beyond = pool - len(walked)

    taken = collections.Counter()
    sel_entries = []
    n_second = collections.Counter()
    for i in walked:
        e = by_id[i]
        g = group_of(pred.get(i), prep.get(i))
        if walk:
            take = g in quota and taken[g] < quota[g]
        else:
            take = (g in measure) if measure else (g not in ("prep_failed", "predict_failed"))
        take = bool(take and g not in ("prep_failed", "predict_failed"))
        taken[g] += take
        second = None
        if take and sm and g in sm["groups"] and (sm.get("first_n") is None or n_second[g] < int(sm["first_n"])):
            second = dict(long)
            n_second[g] += 1
        row = {"id": i, "walk_index": int(e["lin_seed_index"]), "lin_seed_index": int(e["lin_seed_index"]), "group": g,
               "selected": bool(take), "n_periods": n_p, "mid": mid, "second_measurement": second,
               "prep_status": (prep.get(i) or {}).get("status"), "predict_status": (pred.get(i) or {}).get("status"),
               "twist_status": (pred.get(i) or {}).get("twist_status"),
               "km_agree": (pred.get(i) or {}).get("km_agree"), "P_abstains": (pred.get(i) or {}).get("P_abstains"),
               "prediction_kind": (pred.get(i) or {}).get("prediction_kind"),
               "abstain_reason": (pred.get(i) or {}).get("abstain_reason")}
        for k in ("stratum", "draw_position_in_stratum"):
            if k in e:
                row[k] = e[k]
        sel_entries.append(row)
    n_sel = sum(r["selected"] for r in sel_entries)
    if walk:
        quota_state = {g: {"wanted": q, "taken": int(taken.get(g, 0)), "full": bool(taken.get(g, 0) >= q),
                           "search_limit": limits.get(g)} for g, q in quota.items()}
        complete = all(v["full"] for g, v in quota_state.items() if g not in limits)
        exhausted = bool(n_stop is None)
    else:
        quota_state, complete, exhausted = None, True, False
    by_group = collections.Counter(r["group"] for r in sel_entries)
    import r3_predict as P_
    failed_not_unstable = int(sum(1 for r in sel_entries if r["group"] == "predict_failed"
                                  and P_.verdict_of(prep.get(r["id"]) or {}, stored.get(r["id"]), stored_is_verdict)[0] != "unstable"))
    ls_examined = int(by_group.get("in_scope", 0) + by_group.get("short_horizon", 0) + by_group.get("out_of_scope_other", 0))
    selection = {"status": RL.banner(cfg, f"selection of set {name}"), "set": name, "kind": sc["kind"], "phase": cfg["phase"],
                 "rule": __doc__.split("Selection rules (stage 1)")[1].strip(), "quota": quota or None,
                 "search_limits": limits or None, "measure_groups": sc.get("measure_groups"),
                 "label_source": sc["label_source"],
                 "n_candidates": len(order), "n_walked": len(walked), "pools": pools,
                 "candidates_computed_beyond_the_stop_because_of_the_pool_size": int(n_beyond),
                 "n_selected": int(n_sel), "selected_by_group": {g: int(n) for g, n in taken.items() if n},
                 "walked_by_group": dict(by_group), "quota_state": quota_state,
                 "complete": bool(complete), "exhausted": exhausted,
                 "counted_not_measured": {
                     "linearly_stable_out_of_scope": int(sum(1 for r in sel_entries if not r["selected"]
                                                             and r["group"] in ("short_horizon", "out_of_scope_other"))),
                     "in_scope_not_taken_quota_full": int(sum(1 for r in sel_entries if not r["selected"] and r["group"] == "in_scope")),
                     "linearly_unstable_not_taken_no_quota_or_quota_full": int(sum(1 for r in sel_entries if not r["selected"] and r["group"] == "linearly_unstable")),
                     "undecided": int(by_group.get("undecided", 0)),
                     "preparation_or_prediction_failed": int(by_group.get("prep_failed", 0) + by_group.get("predict_failed", 0))},
                 "counted_among_the_walked_orbits": {
                     "K_and_m_disagree": int(sum(1 for r in sel_entries if r["km_agree"] == 0)),
                     "P_abstains": int(sum(1 for r in sel_entries if r["P_abstains"] == 1)),
                     "every_candidate_abstains": int(sum(1 for r in sel_entries if r["prediction_kind"] == "abstain")),
                     "preparation_or_prediction_failed": int(sum(1 for r in sel_entries if r["group"] in ("prep_failed", "predict_failed")))},
                 "for_the_sentences": {
                     "linearly_stable_candidates_examined": ls_examined,
                     "of_them_out_of_scope": int(by_group.get("short_horizon", 0) + by_group.get("out_of_scope_other", 0)),
                     "of_them_out_of_scope_and_measured": int(sum(1 for r in sel_entries if r["selected"]
                                                                  and r["group"] in ("short_horizon", "out_of_scope_other"))),
                     "predictions_failed_on_a_candidate_not_found_linearly_unstable": failed_not_unstable},
                 "candidates_named_in_files_under_data": (
                     {"draw_positions_registered": sorted(named_pos),
                      "of_them_walked": sorted(int(r["lin_seed_index"]) for r in sel_entries if int(r["lin_seed_index"]) in named_pos),
                      "of_them_selected": sorted(int(r["lin_seed_index"]) for r in sel_entries
                                                 if r["selected"] and int(r["lin_seed_index"]) in named_pos)} if named else None),
                 "second_measurement": ({"groups": sm["groups"], "first_n": sm.get("first_n"), "rungs": sm.get("rungs", "all"),
                                         "orbits": int(sum(n_second.values()))} if sm else None),
                 "C3": c3, "set_info": info, "entries": sel_entries}

    # ---- predictions.csv: one row per selected orbit, in selection order; deterministic content only
    import pandas as pd
    rows = []
    for r in sel_entries:
        if not r["selected"]:
            continue
        p = dict(pred[r["id"]])
        for k in NOT_IN_CSV:
            p.pop(k, None)
        p["group"] = r["group"]
        p["second_measurement"] = int(r["second_measurement"] is not None)
        if r["second_measurement"] is None:
            p["n_periods_long"] = None
            p.pop("L_long", None), p.pop("aLb_long", None), p.pop("turns_min_long", None)
        rows.append(p)
    cols = [c for c in FIRST_COLUMNS if any(c in r for r in rows)]
    cols += sorted({k for r in rows for k in r} - set(cols))
    table = pd.DataFrame(rows, columns=cols)
    text = table.to_csv(index=False, float_format="%.15g")
    sel_text = json.dumps(selection, indent=1, default=RL._default) + "\n"
    import hashlib
    now = {"predictions.csv": hashlib.sha256(text.encode()).hexdigest(), "selection.json": hashlib.sha256(sel_text.encode()).hexdigest(),
           "prep_rows_of_selected_orbits": RL.prep_digest(out, [r["id"] for r in sel_entries if r["selected"]])}
    recorded = RL.read_sealed(out)
    started = (out / "neighbours.jsonl").exists() and (out / "neighbours.jsonl").stat().st_size > 0
    if recorded is not None:
        differ = [n for n in RL.SEALED_NAMES if recorded.get(n) != now[n]]
        if differ:
            raise SystemExit(f"REFUSED: {out}/predictions.sha256 exists and what stage 1 computes now differs from it in {differ}. "
                             "Predictions are fixed when they are first written, before any neighbour run of the set, and are "
                             "never replaced by a later start of stage 1. Nothing was written. (In a development rehearsal the "
                             "folder of the set can be emptied by hand; in a test run a changed prediction is a deviation that "
                             "the protocol asks to be recorded, not repaired.)")
        RL.check_predictions_fixed(out)        # the files on disk still carry the recorded checksums
        print("predictions.sha256 exists; the predictions, the selection and the preparation rows of the selected orbits "
              "computed now equal the recorded checksums; nothing was rewritten", flush=True)
    elif started:
        raise SystemExit(f"REFUSED: {out}/neighbours.jsonl exists and predictions.sha256 does not. Neighbour runs without "
                         "fixed predictions are not a state this pipeline produces; nothing was written.")
    else:
        (out / "predictions.csv").write_text(text)
        (out / "selection.json").write_text(sel_text)
        written = {"predictions.csv": RL.sha256(out / "predictions.csv"), "selection.json": RL.sha256(out / "selection.json"),
                   "prep_rows_of_selected_orbits": now["prep_rows_of_selected_orbits"]}
        assert written == now, "a file written by stage 1 does not have the checksum of its text"
        (out / "predictions.sha256").write_text("".join(f"{written[n]}  {n}\n" for n in RL.SEALED_NAMES)
                                                + f"# seal (SHA-256 of the three lines above): {RL.seal_of(written)}\n"
                                                + f"# written {time.strftime('%Y-%m-%d %H:%M:%S')} before any neighbour run of set {name}\n")
    fixed = RL.check_predictions_fixed(out)
    sha_p = fixed["predictions.csv"]
    kinds = dict(collections.Counter(str(r.get("prediction_kind")) for r in rows))
    strata = {c: dict(collections.Counter(str(r.get(c)) for r in rows if r.get("group") == "in_scope"))
              for c in ("X_band", "beta_band", "large_displacement") if any(c in r for r in rows)}
    summary = {"n_candidates": len(order), "n_walked": len(walked), "n_selected": int(n_sel),
               "selected_by_group": selection["selected_by_group"], "walked_by_group": selection["walked_by_group"],
               "quota_state": quota_state, "complete": bool(complete), "exhausted": exhausted,
               "counted_not_measured": selection["counted_not_measured"], "prediction_kinds": kinds,
               "P_abstains": int(sum(1 for r in rows if r.get("P_abstains") == 1)),
               "P_infinite": int(sum(1 for r in rows if r.get("P_infinite") == 1)),
               "PE_binds": int(sum(1 for r in rows if r.get("PE_binds") == 1 and r.get("group") == "in_scope")),
               "km_disagree": int(sum(1 for r in rows if r.get("km_agree") == 0)),
               "verdict_differs_from_the_stored_label": int(sum(1 for r in rows if r.get("verdict_equals_stored") == 0)),
               "counted_among_the_walked_orbits": selection["counted_among_the_walked_orbits"],
               "strata_of_the_selected_in_scope_orbits": strata,
               "K_values": dict(collections.Counter(str(r.get("K")) for r in rows)),
               "cpu_label_seconds": float(sum((r.get("cpu_seconds") or 0.0) for r in RL.read_jsonl(out / "labels.jsonl"))) if labeller_runs else 0.0,
               "cpu_prep_seconds": float(sum((prep.get(i) or {}).get("cpu_prep", 0.0) for i in prep)),
               "cpu_predict_seconds": float(sum((pred.get(i) or {}).get("cpu_predict", 0.0) for i in pred)),
               "for_the_sentences": selection["for_the_sentences"],
               "candidates_named_in_files_under_data": selection["candidates_named_in_files_under_data"],
               "predictions_sha256": sha_p, "selection_sha256": fixed["selection.json"],
               "prep_rows_of_selected_orbits_sha256": fixed["prep_rows_of_selected_orbits"], "seal": fixed["seal"]}
    print(f"STAGE 1 DONE, set {name}: {json.dumps(summary)}", flush=True)
    print(f"SHA-256 of predictions.csv (set {name}), recorded before any neighbour run: {sha_p}", flush=True)
    print(f"SEAL of set {name} (predictions, selection and preparation rows of the selected orbits; write this into "
          f"LOGBOOK.md and give it to every later stage with --seal): {fixed['seal']}", flush=True)
    if not complete:
        print(f"WARNING: set {name} is not complete: {quota_state}", flush=True)
    return summary


# ---------------------------------------------------------------------------------------------
# stage 2: neighbour runs
# ---------------------------------------------------------------------------------------------
def check_predictions_fixed(out, seal=None):
    """Stop unless predictions.sha256 exists and equals predictions.csv, selection.json and the
    preparation rows of the selected orbits (and carries the seal, when one is given).
    The check itself is r3_lib.check_predictions_fixed."""
    return RL.check_predictions_fixed(out, seal)


def require_seal(ctx, stage):
    """In a test run every stage after stage 1 needs the seal that was logged (option --seal)."""
    if ctx["cfg"]["phase"] == RL.PHASE_TEST and not ctx.get("seal"):
        raise SystemExit(f"REFUSED: stage {stage} of a test run needs the option --seal with the seal of set {ctx['name']} that "
                         "stage 1 printed and that was written into LOGBOOK.md. Nothing was computed.")
    return ctx.get("seal")


def _selected(out):
    import pandas as pd
    sel = [e for e in json.loads((out / "selection.json").read_text())["entries"] if e["selected"]]
    prep = {r["id"]: r for r in RL.read_jsonl(out / "prep.jsonl") if r.get("status") == "ok"}
    pred = pd.read_csv(out / "predictions.csv")
    mu = dict(zip(pred["orbit_id"], pred["mu"]))
    return sel, prep, mu


def run_lost_jobs_apart(func, lost, path, workers, log_every=500):
    """Jobs that the frozen job runner (rfi.jobs.run, used as it is) handed back as lost are run
    again in pieces. When a worker process ends, the runner hands back every job of its pool that
    was not finished, and at the next start the job that ends its process stands at the head of
    the queue again (finding testpath-TP-1 of the last check before the freeze). Here a piece that
    comes back with lost jobs is halved, until a piece runs clean or holds one job: a job that
    ends its worker process, or raises, at every attempt then loses only itself. Returns the ids
    of the jobs that are still lost. A job that is not among them has its record in `path`."""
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


def _run_jobs(ctx, todo, path, what, expect_by_orbit, stage=None):
    import r3_workers as W
    from rfi import jobs
    out, workers = ctx["out"], ctx["workers"]
    t0 = time.time()
    n_err = RL.drop_error_lines(path)
    log_every = int(ctx["cfg"].get("log_every", 500))
    info = jobs.run(W.neighbour_work, todo, path, workers=workers, log_every=log_every)
    n_lost = len(info["failed_ids"])
    if n_lost:
        lost = set(info["failed_ids"])
        print(f"{what}, set {ctx['name']}: {n_lost} jobs were handed back as lost (a worker process ended, or a job raised); "
              "they are run again in pieces, so that a job which ends its worker process loses only itself", flush=True)
        still = run_lost_jobs_apart(W.neighbour_work, [j for j in todo if j["id"] in lost], path, workers, log_every)
        info = dict(info, ran=info["ran"] + n_lost - len(still), failed_ids=still)
    want = {j["id"] for j in todo}
    rows = [r for r in RL.read_jsonl(path) if r["id"] in want]
    per = collections.defaultdict(lambda: collections.Counter())
    for r in rows:
        c = per[r["orbit"]]
        c["n"] += 1
        for k in ("cpu_integrate", "cpu_indicators", "cpu_linear", "cpu_total", "wall_seconds"):
            c[k] += float(r.get(k) or 0.0)
        c["linear_errors"] += bool(r.get("linear_error"))
        c["errors"] += r.get("status") == "error"
    import pandas as pd
    timing = pd.DataFrame([{"orbit_id": o, "measurement": what, "n_expected": expect_by_orbit[o], **dict(c)}
                           for o, c in per.items()])
    tf = out / "timing.csv"
    if tf.exists() and tf.stat().st_size > 1:      # a start in which no job finished leaves one empty line (finding testpath-TP-2)
        old = pd.read_csv(tf)
        timing = pd.concat([old[old["measurement"] != what], timing], ignore_index=True)
    timing.to_csv(tf, index=False)
    summary = {"measurement": what, "jobs": len(todo), "ran_now": info["ran"], "skipped_done": info["skipped"],
               "failed": len(info["failed_ids"]), "lost_and_run_again_in_pieces": n_lost, "retried_errors": n_err,
               "status_counts": dict(collections.Counter(str(r.get("status")) for r in rows)),
               "linear_errors": int(sum(bool(r.get("linear_error")) for r in rows)),
               "cpu_seconds_integration_and_indicators": float(sum((r.get("cpu_integrate") or 0) + (r.get("cpu_indicators") or 0) for r in rows)),
               "cpu_seconds_linear_excursions": float(sum(r.get("cpu_linear") or 0 for r in rows)),
               "wall_seconds_now": time.time() - t0, "workers": workers}
    print(f"{what} DONE, set {ctx['name']}: {json.dumps(summary)}", flush=True)
    if info["failed_ids"] or summary["status_counts"].get("error") or summary["linear_errors"]:
        # the end of this start is written into stages.jsonl with a mark, so that the starts that
        # ended with jobs in error can be counted (findings testpath-TP-5, coldread-F3)
        summary["ended_with_jobs_in_error"] = True
        if stage:
            RL.log_stage(out, SCRIPT, stage, ctx.get("t0", t0), summary, workers)
            n_now = RL.job_stage_state(out, stage)["ended_with_jobs_in_error"]
        else:
            n_now = "?"
        raise SystemExit("some jobs were lost, ended with status 'error' or lack a linear excursion "
                         f"(starts of this stage that ended so: {n_now}; at most {RL.MAX_STARTS_THAT_END_WITH_JOBS_IN_ERROR}). "
                         "Start the same command again: lost jobs and jobs with status 'error' are run again; a record "
                         "that lacks its linear excursion is kept and is not run again")
    return summary


def job_stages_of(ctx):
    """The job stages that the set of `ctx` runs, in their registered order."""
    return [s for s in RL.JOB_STAGES
            if s == "neighbours" or (s == "second" and ctx["sc"].get("second_measurement"))
            or (s == "recheck" and (ctx["cfg"].get("recheck_tol") or {}).get("enabled"))]


def require_stages_over(ctx, stage):
    """In a test run a stage is started only after the job stages that precede it in the order
    neighbours, second, recheck, tables have ended for the set (r3_lib.job_stage_state): the rungs
    of a second measurement are chosen from the main runs and the plan cannot be changed later,
    and a table built before the runs have ended is not the table of the set (findings coldread-F1
    and testpath-TP-8 of the last check before the freeze). A job stage whose starts ended
    MAX_STARTS_THAT_END_WITH_JOBS_IN_ERROR times with jobs in error is not started again. A
    development rehearsal is not restricted. Returns the states read."""
    if ctx["cfg"]["phase"] != RL.PHASE_TEST:
        return {}
    out, mine = ctx["out"], job_stages_of(ctx)
    before = mine[:mine.index(stage)] if stage in mine else mine
    states = {s: RL.job_stage_state(out, s) for s in before}
    not_over = [s for s in before if not states[s]["over"]]
    if not_over:
        raise SystemExit(f"REFUSED: stage {stage} of a test run is started only after the stages {not_over} of set {ctx['name']} "
                         "have ended (a start that ended without a job in error, or "
                         f"{RL.MAX_STARTS_THAT_END_WITH_JOBS_IN_ERROR} starts that ended with jobs in error; "
                         "PROTOCOL_ROUND3.md section 8.4). Nothing was computed.")
    if stage in mine:
        st = RL.job_stage_state(out, stage)
        if not st["ended_without_error"] and st["ended_with_jobs_in_error"] >= RL.MAX_STARTS_THAT_END_WITH_JOBS_IN_ERROR:
            raise SystemExit(f"REFUSED: stage {stage} of set {ctx['name']} has ended {st['ended_with_jobs_in_error']} times with "
                             "jobs in error and is not started again in a test run. An orbit that still lacks a neighbour is "
                             "a technical failure (PROTOCOL_ROUND3.md section 7.7); the later stages go on. Nothing was computed.")
    return states


def second_plan(ctx, sel, mu):
    """Which rungs the second measurement follows, per orbit. `rungs` = "all" (set D): every rung.
    `rungs` = "around_the_fall" (set U): from the share curve of the orbit at the main horizon
    (label v2, all neighbours of stage 2 present), the rungs from one below the last rung with a
    share of at least 0.9 to one above the nearest later rung with a share of at most 0.1; without
    such a fall, the rungs within half a decade of rho_50 (r3_tables.rungs_around_fall, the rule
    of experiments/116_hier_dev/h04_horizon.py). The plan is written to second_plan.json before
    the long runs start; when the file exists it must equal the plan computed now."""
    import r3_tables as T
    sc, out = ctx["sc"], ctx["out"]
    sm = sc["second_measurement"]
    ladder, n_nb = [float(r) for r in sc["rho_ladder"]], int(sc["n_neighbours"])
    chosen = [e for e in sel if e.get("second_measurement")]
    plan = {"set": ctx["name"], "rule": sm.get("rungs", "all"), "orbits": {}}
    if sm.get("rungs", "all") == "all":
        for e in chosen:
            plan["orbits"][e["id"]] = {"rungs": list(range(len(ladder)))}
    elif sm["rungs"] == "around_the_fall":
        main = T._by_orbit(out / "neighbours.jsonl", "iso")
        for k_, e in enumerate(chosen):
            recs = main.get(e["id"], [])
            if len(recs) != len(ladder) * n_nb or any(r.get("linear_error") for r in recs):
                # review finding code-2: one orbit with an incomplete main run does not stop the
                # second measurement of the others; it is left out, named, and counts as not scored
                plan.setdefault("left_out_main_runs_incomplete", []).append(
                    {"position_among_the_chosen_orbits": k_, "id": e["id"], "main_records_found": len(recs),
                     "main_records_planned": len(ladder) * n_nb})
                continue
            curve = T.share_curve(recs, int(e["n_periods"]), float(mu[e["id"]]))
            r50, code = T.rho50_coded([c["rho"] for c in curve], [c["share_v2"] for c in curve],
                                      float(ctx["cfg"]["rho50"]["censor_factor"]))
            plan["orbits"][e["id"]] = {"rungs": T.rungs_around_fall(curve, r50, ladder), "rho50_main": r50, "code_main": code}
    else:
        raise SystemExit(f"unknown second_measurement.rungs {sm['rungs']}")
    f = out / "second_plan.json"
    text = json.dumps(plan, indent=1, default=RL._default) + "\n"
    if f.exists() and f.read_text() != text:
        raise SystemExit(f"REFUSED: {f} exists and differs from the plan computed now (the plan is fixed when the second "
                         "measurement is first started; complete the main runs before that)")
    f.write_text(text)
    if plan.get("left_out_main_runs_incomplete"):
        print(f"WARNING: {len(plan['left_out_main_runs_incomplete'])} orbits of set {ctx['name']} are left out of the second "
              "measurement because their main runs are not complete; they are named in second_plan.json", flush=True)
    return plan


def stage_neighbours(ctx, which="main"):
    from rfi import neighbourhood as nb
    cfg, sc, out, frozen = ctx["cfg"], ctx["sc"], ctx["out"], ctx["frozen"]
    RL.check_freeze(cfg)
    stage_name = {"main": "neighbours", "long": "second", "recheck": "recheck"}[which]
    shas = check_predictions_fixed(out, require_seal(ctx, stage_name))
    if cfg["phase"] == RL.PHASE_TEST:
        RL.check_all_sets_predicted(cfg)       # no neighbour of any set before the predictions of all sets are fixed
    require_stages_over(ctx, stage_name)       # test run: the registered order of the stages; no start after three that ended with jobs in error
    sel, prep, mu = _selected(out)
    RL.refuse_unfrozen([e["id"] for e in sel], "run neighbours of")
    ladder, n_nb = [float(r) for r in sc["rho_ladder"]], int(sc["n_neighbours"])
    plan = second_plan(ctx, sel, mu) if which == "long" else None
    todo, expect = [], {}
    for e in sel:
        if which == "long" and not e.get("second_measurement"):
            continue
        orb = prep[e["id"]]["orb"]
        if not math.isfinite(float(mu[e["id"]])):
            raise SystemExit(f"no finite mu for an orbit of set {ctx['name']}")
        if which == "main":
            run_cfg, tag = RL.run_cfg_for(frozen, e["n_periods"], e["mid"]), "iso"
        elif which == "long":
            sm = sc["second_measurement"]
            over = {"horizons": [int(h) for h in sm["horizons"]]} if sm.get("horizons") else {}
            run_cfg, tag = RL.run_cfg_for(frozen, e["second_measurement"]["n_periods"], e["second_measurement"]["mid"], **over), "long"
        else:
            run_cfg, tag = RL.run_cfg_for(frozen, e["n_periods"], e["mid"], tol=float(cfg["recheck_tol"]["tol"])), "tol"
        js = nb.make_jobs(orb, ladder, n_nb, run_cfg, tag=tag)
        if which == "long":
            if e["id"] not in plan["orbits"]:          # left out: its main runs are not complete
                continue
            keep = set(plan["orbits"][e["id"]]["rungs"])
            js = [j for j in js if j["rho_index"] in keep]
        if which == "recheck":
            js = [j for j in js if j["k"] % int(cfg["recheck_tol"]["k_step"]) == 0]
        for j in js:
            j["mu"] = float(mu[e["id"]])
        expect[e["id"]] = len(js)
        todo += js
    path = out / {"main": "neighbours.jsonl", "long": "neighbours_long.jsonl", "recheck": "recheck_tol.jsonl"}[which]
    what = {"main": "STAGE 2 neighbour runs", "long": "STAGE 2 second measurement (longer horizon)",
            "recheck": "re-check at another tolerance"}[which]
    if not todo:
        print(f"{what}: nothing to run for set {ctx['name']}", flush=True)
        return {"measurement": what, "jobs": 0}
    print(f"[{time.strftime('%H:%M:%S')}] {what}, set {ctx['name']}: {len(expect)} orbits, {len(todo)} jobs -> {path.name} "
          f"(workers {ctx['workers']}); predictions.csv SHA-256 {shas['predictions.csv']}; seal {shas['seal']}", flush=True)
    s = _run_jobs(ctx, todo, path, what, expect, stage=stage_name)
    s["predictions_sha256_checked_before_the_runs"] = shas["predictions.csv"]
    s["seal_checked_before_the_runs"] = shas["seal"]
    return s


# ---------------------------------------------------------------------------------------------
# stage 3
# ---------------------------------------------------------------------------------------------
def stage_tables(ctx):
    import r3_tables as T
    fixed = check_predictions_fixed(ctx["out"], require_seal(ctx, "tables"))      # the tables are built from fixed predictions only
    require_stages_over(ctx, "tables")         # test run: the tables are built after the job stages of the set have ended
    table, meta = T.write_tables(ctx["out"], fixed=fixed)
    s = {"n_orbits": meta["n_orbits"], "n_complete": meta["n_complete"],
         "rho50_code_counts_v2_final": meta["rho50_code_counts_v2_final"], "recheck": meta["recheck"],
         "orbit_table_sha256": meta["sha256"]["orbit_table.csv"], "predictions_sha256": fixed["predictions.csv"], "seal": fixed["seal"]}
    print(f"STAGE 3a tables DONE, set {ctx['name']}: {json.dumps(s)}", flush=True)
    return s


def stage_analyse(ctx):
    script = HERE / "r3_analyse.py"
    if not script.exists():
        print("STAGE 3b: experiments/110_round3_test/r3_analyse.py does not exist yet (the statistics agent writes it); "
              "nothing was analysed", flush=True)
        return {"ran": False, "reason": "r3_analyse.py missing"}
    cmd = [sys.executable, str(script), "--config", str(ctx["cfg_path"]), "--set", ctx["name"]]
    if require_seal(ctx, "analyse"):
        cmd += ["--seal", ctx["seal"]]
    print("STAGE 3b: " + " ".join(cmd), flush=True)
    rc = subprocess.run(cmd, cwd=str(ROOT)).returncode
    if rc:
        # findings testpath-TP-4 and repairs-R5: a refusal of the analysis is not the end of the stage
        raise SystemExit(f"STOPPED: r3_analyse.py ended with return code {rc} for set {ctx['name']}; no report of this start "
                         "was written (a report of an earlier analysis, if one exists, is not the report of this start)")
    return {"ran": True, "returncode": rc}


# ---------------------------------------------------------------------------------------------
def rules_of_a_test_run(cfg, stage, seal, name, manifest_given=None, manifest_now=None):
    """What a config of phase 'test' forbids whatever the state of the folders (review findings
    leakage-15, leakage-16 and code-4): `--stage all`, which would run the neighbours of a set
    without a pause in which its seal is logged; every stage after stage 1 without --seal; and
    stage 1 without --manifest-sha256, the checksum of the manifest as LOGBOOK.md records it
    (a manifest that was rewritten after the freeze is then noticed; later stages of the set
    compare the manifest with the one of stage 1 through config_used.json). Nothing is computed
    before this check. A development rehearsal is not restricted."""
    if cfg["phase"] != RL.PHASE_TEST:
        return
    if stage == "predict" and not manifest_given:
        raise SystemExit(f"REFUSED: stage predict of a test run needs --manifest-sha256 with the SHA-256 of {RL.MANIFEST.name} "
                         "as it was written into LOGBOOK.md at the freeze. Nothing was computed.")
    if manifest_given and str(manifest_given).strip().lower() != str(manifest_now):
        raise SystemExit(f"REFUSED: {RL.MANIFEST.name} does not have the SHA-256 given with --manifest-sha256 (the value logged at "
                         "the freeze). Nothing was computed.")
    if stage == "all":
        raise SystemExit("REFUSED: --stage all is not allowed in a test run. Run --stage predict for all six sets, write the "
                         "six seals into LOGBOOK.md, then run the later stages with --seal (PROTOCOL_ROUND3.md section 8.4). "
                         "Nothing was computed.")
    if stage not in ("predict", "sets") and not seal:
        raise SystemExit(f"REFUSED: stage {stage} of a test run needs --seal with the seal of set {name} written into "
                         "LOGBOOK.md after stage 1. Nothing was computed.")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--config", required=True)
    ap.add_argument("--set", dest="set_name", default=None, help="one set of the config (not needed for --stage sets)")
    ap.add_argument("--stage", choices=STAGES, default="all")
    ap.add_argument("--workers", type=int, default=None)
    ap.add_argument("--seal", default=None, help="the seal of the set that stage 1 printed and that was written into LOGBOOK.md; "
                                                 "needed by every later stage of a test run")
    ap.add_argument("--manifest-sha256", default=None, help="the SHA-256 of ROUND3_FREEZE_MANIFEST.txt as written into LOGBOOK.md at "
                                                            "the freeze; needed by stage predict of a test run")
    a = ap.parse_args(argv)
    RL.require_sealed()
    cfg, cfg_path, cfg_sha = RL.load_config(a.config)
    workers = RL.n_workers(cfg, a.workers)
    RL.be_nice(int(cfg.get("nice", 5)))
    if a.stage == "sets":
        names = [a.set_name] if a.set_name else list(cfg["sets"])
        print(f"DEVELOPMENT PHASE (before the round-3 freeze; nothing here is a test result): stage sets of {cfg_path.name}: "
              "the lists of the sets; only ids are read (set A: also the stored rung-0 labels of opening 1; generated sets: "
              "also the three family parameters); nothing is computed on an orbit", flush=True)
        res = stage_sets(cfg, names)
        res["config_file"], res["config_sha256"] = str(cfg_path.relative_to(ROOT)), cfg_sha
        if cfg["phase"] == RL.PHASE_TEST:
            RL.write_json(RL.RESULTS / "sets" / "sets_check.json", res)
        return 0
    if not a.set_name or a.set_name not in cfg["sets"]:
        raise SystemExit(f"--set must be one of {list(cfg['sets'])}")
    if "TO_BE_SET" in json.dumps(cfg["sets"][a.set_name]):
        raise SystemExit(f"REFUSED: set {a.set_name} of {cfg_path.name} holds entries marked TO_BE_SET. Nothing was computed.")
    freeze = RL.check_freeze(cfg)            # phase 'test': stops here unless the round-3 manifest holds
    frozen = RL.frozen_config(cfg)
    name, sc = a.set_name, cfg["sets"][a.set_name]
    out = (ROOT / cfg["out_root"] / name).resolve()
    if ROOT.resolve() not in out.parents:
        raise SystemExit(f"REFUSED: out_root of the config ({cfg['out_root']}) lies outside the campaign folder. Nothing was computed.")
    rules_of_a_test_run(cfg, a.stage, a.seal, name, a.manifest_sha256, freeze.get("manifest_sha256"))
    print(RL.banner(cfg, f"set {name}, stage {a.stage}, config {cfg_path.name} ({cfg_sha[:12]}), workers {workers} -> "
                         f"{out.relative_to(ROOT)}"), flush=True)
    RL.open_run_folder(out, cfg, cfg_path, cfg_sha, name, SCRIPT, freeze)
    ctx = {"cfg": cfg, "cfg_path": cfg_path, "sc": sc, "out": out, "name": name, "workers": workers, "frozen": frozen,
           "seal": a.seal.strip().lower() if a.seal else None}
    todo = ("predict", "neighbours", "second", "recheck", "tables", "analyse") if a.stage == "all" else (a.stage,)
    for st in todo:
        t0 = time.time()
        ctx["t0"] = t0
        RL.log_start(out, SCRIPT, st, workers)   # a stage that is killed leaves this line and no line in stages.jsonl
        if st == "predict":
            info = stage_predict(ctx)
        elif st == "neighbours":
            info = stage_neighbours(ctx, "main")
        elif st == "second":
            info = stage_neighbours(ctx, "long") if sc.get("second_measurement") else {"skipped": "no second measurement in this set"}
        elif st == "recheck":
            info = stage_neighbours(ctx, "recheck") if (cfg.get("recheck_tol") or {}).get("enabled") else {"skipped": "recheck_tol not enabled"}
        elif st == "tables":
            info = stage_tables(ctx)
        else:
            info = stage_analyse(ctx)
        RL.log_stage(out, SCRIPT, st, t0, info, workers)
    return 0


if __name__ == "__main__":
    sys.exit(main())
