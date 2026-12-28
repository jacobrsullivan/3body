"""Experiment 110, stage 3a: the per-orbit table of one run folder.

STATUS ON 26 DECEMBER 2026: DEVELOPMENT PHASE. Nothing here is frozen.

An orbit is COMPLETE when every planned neighbour of every rung has a result and, where label v2
needs it, a linear excursion. For an orbit that is not complete no share and no rho_50 is written:
the analysis counts it as a technical failure and leaves it out of every statistic
(PROTOCOL_ROUND3.md section 7.7; review finding code-1).

`orbit_table(run_dir)` returns one row per selected orbit of a set:
    the orbit, the set, the scope flags and every candidate radius (the columns of predictions.csv,
    copied unchanged), the share of regular neighbours per rung under label v2, and rho_50 with its
    censoring code. `write_tables(run_dir)` writes it as orbit_table.csv with the share curves in
    long form (share_curves.csv) and a short description (tables_meta.json).

Terms
    Neighbour, rung, ladder   a neighbour is a motion started at distance rho from the orbit in the
                              scale-free norm of src/rfi/neighbourhood.py; a rung is one measured
                              distance; the ladder is the list of rungs of the set.
    Label v2                  candidate "c" of experiments/100_label_repair/label_v2.py (c_l = 3,
                              g = 3): a neighbour is regular at a horizon of N periods when it
                              reaches N periods, its relative energy error is at most 1e-9, its
                              MEGNO is finite and at most 3, and its stored excursion is at most 3
                              times the excursion of the linearised motion of the same starting
                              displacement over the first P* periods (P* = N for a linearly stable
                              orbit). `label_v2.label` returns `regular_near` for it.
    Bound off                 the same without the last condition (reported beside, never deciding).
    Share                     neighbours of a rung with the label, divided by all sampled
                              neighbours of the rung.
    rho_50                    rfi.neighbourhood.regular_radius: the first pair of consecutive rungs
                              at which the share goes from at least 1/2 to below 1/2, interpolated
                              linearly in log rho. Censoring code 0: inside the ladder. Code -1: the
                              share is below 1/2 at the smallest rung (value = smallest rung / 3).
                              Code +1: the share never falls through 1/2 (value = largest rung x 3).
                              `rho50_coded` is a copy of experiments/104_dev_master/m_lib.py.

The linear excursion of a neighbour is read from the record (field `linear`, written by
r3_workers.neighbour_work). For stored development runs that have no such field a table
{neighbour id: {"<N>": {"span", "excursion"}}} can be passed (`linear_table`).
"""
from __future__ import annotations

import collections
import json
import math
import pathlib

import numpy as np

import r3_lib as RL

CENSOR_FACTOR = 3.0
LEVEL = 0.5


def rho50_coded(rhos, shares, censor_factor=CENSOR_FACTOR):
    """(value, code) of rho_50 for one share curve; rhos increasing. Copy of
    experiments/104_dev_master/m_lib.py::rho50_coded."""
    from rfi import neighbourhood as nb
    rows = [{"rho": float(r), "share": float(s)} for r, s in zip(rhos, shares)]
    r50 = nb.regular_radius(rows, 0.9)["rho_50"]
    if r50 is None:
        return float(rhos[-1]) * censor_factor, 1
    if r50 == 0.0:
        return float(rhos[0]) / censor_factor, -1
    return float(r50), 0


def fall_of(shares):
    """(index of the last rung with a share of at least 0.9 before the earliest rung below 0.9,
    index of the nearest later rung with a share of at most 0.1), or None. shares: one number per
    rung, going up the ladder. Copy of experiments/116_hier_dev/h_lib.py::fall_of."""
    lo = None
    for i, s in enumerate(shares):
        if s is None:
            continue
        if s >= 0.9:
            lo = i
        else:
            break
    if lo is None:
        return None
    for i in range(lo + 1, len(shares)):
        if shares[i] is not None and shares[i] <= 0.1:
            return lo, i
    return None


def rungs_around_fall(curve, r50, ladder):
    """Rung indices (in `ladder`) that the second measurement of set U follows: from one rung
    below the start of the fall to one rung above its end; without a fall, the rungs within half a
    decade of rho_50. curve: the share curve of `share_curve` on the whole ladder. Copy of
    experiments/116_hier_dev/h04_horizon.py::rungs_around_fall."""
    by_index = {int(c["rho_index"]): c["share_v2"] for c in curve}
    shares = [by_index.get(j) for j in range(len(ladder))]
    fall = fall_of(shares)
    if fall is None:
        return [j for j, r in enumerate(ladder) if abs(math.log10(float(r) / float(r50))) <= 0.5 + 1e-12]
    return list(range(max(fall[0] - 1, 0), min(fall[1] + 1, len(ladder) - 1) + 1))


def check_label_numbers(cfg):
    """The label constants of the config must be those of the imported label module."""
    import label_v2 as V2
    lab = cfg["label"]
    want = {"c_linear": V2.C_LINEAR, "g_growth": V2.G_GROWTH, "megno_max": V2.MEGNO_MAX, "energy_max": V2.ENERGY_MAX}
    bad = {k: (lab.get(k), v) for k, v in want.items() if float(lab.get(k, math.nan)) != float(v)}
    if bad:
        raise SystemExit(f"REFUSED: label constants of the config differ from label_v2.py: {bad}")
    if float(cfg["rho50"]["censor_factor"]) != CENSOR_FACTOR or float(cfg["rho50"]["level"]) != LEVEL:
        raise SystemExit("REFUSED: rho50 numbers of the config differ from r3_tables.py")


def share_curve(recs, horizon, mu, linear_table=None):
    """Share curve of ONE orbit at one horizon. recs: its neighbour records (any order). Returns a
    list of dicts sorted by rho: rho, rho_index, n, n_regular_v2, n_regular_off, share_v2,
    share_off, the count of each label of label v2, and level_shift_median (the median level shift
    of the rung's draws, a property of the sampler; reported, never used for a label)."""
    import label_v2 as V2
    ctx = {"mu": float(mu)}
    if linear_table is not None:
        ctx["linear"] = linear_table
    groups = collections.defaultdict(list)
    for r in recs:
        groups[float(r["rho"])].append(r)
    out = []
    for rho in sorted(groups):
        rs = groups[rho]
        labs = [V2.label(r, horizon, ctx) for r in rs]
        cnt = collections.Counter(labs)
        n = len(rs)
        n_v2 = cnt.get("regular_near", 0)
        n_off = n_v2 + cnt.get("regular_not_near", 0)
        shifts = [float(r["level_shift"]) for r in rs if r.get("level_shift") is not None]
        out.append({"rho": rho, "rho_index": int(rs[0]["rho_index"]), "n": n, "n_regular_v2": n_v2, "n_regular_off": n_off,
                    "share_v2": n_v2 / n, "share_off": n_off / n, **{f"n_{k}": cnt.get(k, 0) for k in V2.LABELS},
                    "level_shift_median": float(np.median(shifts)) if shifts else math.nan})
    return out


def summarise(curve, censor_factor=CENSOR_FACTOR):
    rhos = [c["rho"] for c in curve]
    v, code = rho50_coded(rhos, [c["share_v2"] for c in curve], censor_factor)
    vo, codeo = rho50_coded(rhos, [c["share_off"] for c in curve], censor_factor)
    return {"rho50_v2": v, "rho50_code_v2": code, "rho50_off": vo, "rho50_code_off": codeo}


def _by_orbit(path, tag=None):
    by = collections.defaultdict(list)
    for r in RL.read_jsonl(path):
        if r.get("status") == "error":
            continue
        if tag is not None and r["id"].split("|")[1] != tag:
            continue
        by[r["orbit"]].append(r)
    return by


def orbit_table(run_dir, return_curves=False):
    """The per-orbit table of one run folder (a folder written by r3_run.py for one set)."""
    import pandas as pd
    run_dir = pathlib.Path(run_dir)
    used = json.loads((run_dir / "config_used.json").read_text())
    cfg, name = used["config"], used["set"]
    check_label_numbers(cfg)
    sc = cfg["sets"][name]
    ladder = [float(r) for r in sc["rho_ladder"]]
    n_nb = int(sc["n_neighbours"])
    sel = [e for e in json.loads((run_dir / "selection.json").read_text())["entries"] if e["selected"]]
    pred = pd.read_csv(run_dir / "predictions.csv")
    if list(pred["orbit_id"]) != [e["id"] for e in sel]:
        raise SystemExit("predictions.csv and selection.json do not list the same orbits in the same order")
    main = _by_orbit(run_dir / "neighbours.jsonl", "iso")
    long = _by_orbit(run_dir / "neighbours_long.jsonl", "long")
    plan_file = run_dir / "second_plan.json"
    plan = json.loads(plan_file.read_text())["orbits"] if plan_file.exists() else {}
    sm_horizons = [int(h) for h in ((sc.get("second_measurement") or {}).get("horizons") or [])]
    rows, curves = [], []
    for e, (_, p) in zip(sel, pred.iterrows()):
        row = dict(p)
        mu = float(p["mu"]) if "mu" in p and np.isfinite(p["mu"]) else math.nan
        todo = [("final", main, int(e["n_periods"])), ("half", main, int(e["mid"]))]
        if e.get("second_measurement"):
            todo += [("long", long, int(e["second_measurement"]["n_periods"])),
                     ("long_half", long, int(e["second_measurement"]["mid"]))]
        recs = main.get(e["id"], [])
        row["n_neighbours_expected"] = len(ladder) * n_nb
        row["n_neighbours_found"] = len(recs)
        row["n_linear_errors"] = int(sum(1 for r in recs if r.get("linear_error")))
        row["complete"] = int(len(recs) == len(ladder) * n_nb and row["n_linear_errors"] == 0
                              and sorted({float(r["rho"]) for r in recs}) == sorted(ladder))
        if e.get("second_measurement"):
            lrecs = long.get(e["id"], [])
            lrungs = (plan.get(e["id"]) or {}).get("rungs", list(range(len(ladder))))
            row["n_rungs_long"] = len(lrungs)
            row["rungs_long"] = " ".join(str(j) for j in lrungs)
            row["n_neighbours_found_long"] = len(lrecs)
            row["complete_long"] = int(len(lrecs) == len(lrungs) * n_nb and not any(r.get("linear_error") for r in lrecs)
                                       and sorted({int(r["rho_index"]) for r in lrecs}) == sorted(lrungs))
            if row["complete"] and row["complete_long"] and math.isfinite(mu):
                # the main measurement read on the rungs of the second one, so that like is compared with like
                sub = share_curve([r for r in recs if int(r["rho_index"]) in set(lrungs)], int(e["n_periods"]), mu)
                s_sub = summarise(sub, float(cfg["rho50"]["censor_factor"]))
                row["rho50_v2_final_on_long_rungs"], row["rho50_code_v2_final_on_long_rungs"] = s_sub["rho50_v2"], s_sub["rho50_code_v2"]
                if int(e["n_periods"]) in sm_horizons:
                    # the long run read at the main horizon must give the labels of the main run
                    import label_v2 as V2
                    by_key = {(int(r["rho_index"]), int(r["k"])): r for r in recs}
                    same = sum(V2.label(r, int(e["n_periods"]), {"mu": mu})
                               == V2.label(by_key[(int(r["rho_index"]), int(r["k"]))], int(e["n_periods"]), {"mu": mu}) for r in lrecs)
                    row["long_labels_at_main_horizon_compared"], row["long_labels_at_main_horizon_equal"] = len(lrecs), int(same)
        for which, src, horizon in todo:
            rs = src.get(e["id"], [])
            ok = row["complete_long"] if which.startswith("long") else row["complete"]
            if not rs or not ok or not math.isfinite(mu):
                continue
            curve = share_curve(rs, horizon, mu)
            for c in curve:
                curves.append({"set": name, "orbit_id": e["id"], "which": which, "horizon": horizon, **c})
                row[f"share_v2_{which}_r{c['rho_index']:02d}"] = c["share_v2"]
                if which in ("final", "long"):
                    row[f"share_off_{which}_r{c['rho_index']:02d}"] = c["share_off"]
                if which == "final":
                    row[f"n_r{c['rho_index']:02d}"] = c["n"]
            s = summarise(curve, float(cfg["rho50"]["censor_factor"]))
            row[f"rho50_v2_{which}"], row[f"rho50_code_v2_{which}"] = s["rho50_v2"], s["rho50_code_v2"]
            row[f"rho50_off_{which}"], row[f"rho50_code_off_{which}"] = s["rho50_off"], s["rho50_code_off"]
        rows.append(row)
    table = pd.DataFrame(rows)
    if return_curves:
        return table, pd.DataFrame(curves)
    return table


def recheck_summary(run_dir):
    """Neighbours run a second time at another integrator tolerance (stage "recheck"): how many
    change between regular and not regular under label v2 at the final horizon. The linear
    excursion is that of the main run (it depends on the draw only). None when there is no
    re-check file."""
    import label_v2 as V2
    run_dir = pathlib.Path(run_dir)
    f = run_dir / "recheck_tol.jsonl"
    if not f.exists():
        return None
    import pandas as pd
    sel = {e["id"]: e for e in json.loads((run_dir / "selection.json").read_text())["entries"] if e["selected"]}
    mu = dict(zip(*[pd.read_csv(run_dir / "predictions.csv")[c] for c in ("orbit_id", "mu")]))
    main = {(r["orbit"], r["rho_index"], r["k"]): r for r in RL.read_jsonl(run_dir / "neighbours.jsonl")
            if r.get("status") != "error"}
    n = flips = to_not = to_reg = 0
    for r in RL.read_jsonl(f):
        a = main.get((r["orbit"], r["rho_index"], r["k"]))
        if a is None or r.get("status") == "error" or r["orbit"] not in sel:
            continue
        N = int(sel[r["orbit"]]["n_periods"])
        ctx = {"mu": float(mu[r["orbit"]])}
        la = V2.label(a, N, ctx)
        b = dict(r)
        if "linear" not in b or str(N) not in (b.get("linear") or {}):
            b["linear"] = a.get("linear") or {}
        try:
            lb = V2.label(b, N, ctx)
        except KeyError:            # regular only in the re-check: no linear excursion stored for it
            lb = "regular_without_linear_excursion"
        n += 1
        ra, rb = la == "regular_near", lb == "regular_near"
        if ra != rb:
            flips += 1
            to_not += ra
            to_reg += rb
    return {"neighbours_matched": n, "changes_between_regular_and_not": flips, "regular_in_main_run_only": to_not,
            "regular_in_recheck_only": to_reg, "rate": flips / n if n else math.nan}


def write_tables(run_dir, fixed=None):
    """Write orbit_table.csv, share_curves.csv and tables_meta.json of one run folder. The tables
    are built only from predictions that carry their recorded checksums: `fixed` is the result of
    r3_lib.check_predictions_fixed (the caller may pass it; otherwise the check is made here), and
    its checksums and the seal go into tables_meta.json, where the analysis compares them again
    (review finding leakage-1)."""
    run_dir = pathlib.Path(run_dir)
    if fixed is None:
        fixed = RL.check_predictions_fixed(run_dir)
    table, curves = orbit_table(run_dir, return_curves=True)
    table.to_csv(run_dir / "orbit_table.csv", index=False, float_format="%.17g")
    curves.to_csv(run_dir / "share_curves.csv", index=False, float_format="%.17g")
    used = json.loads((run_dir / "config_used.json").read_text())
    sc = used["config"]["sets"][used["set"]]
    sel = json.loads((run_dir / "selection.json").read_text())
    plan_file = run_dir / "second_plan.json"
    left_out = (json.loads(plan_file.read_text()).get("left_out_main_runs_incomplete") or []) if plan_file.exists() else []
    meta = {"status": "DEVELOPMENT PHASE (rehearsal)" if used["phase"] == RL.PHASE_DEV else "round-3 test run",
            "set": used["set"], "rho_ladder": sc["rho_ladder"], "n_neighbours_per_rung": sc["n_neighbours"],
            "columns": {"share_v2_final_rJJ": "share of regular neighbours (label v2) at rung JJ of the ladder, at the horizon n_periods",
                        "share_v2_half_rJJ": "the same at the half horizon mid",
                        "share_off_final_rJJ": "the same at n_periods without the 'near' condition (bound off)",
                        "rho50_v2_final, rho50_code_v2_final": "rho_50 under label v2 at n_periods and its censoring code (0 inside, -1 below, +1 above the ladder)",
                        "share_v2_long_rJJ, rho50_v2_long": "second measurement at n_periods_long (same neighbours); when it follows only the rungs around the fall (rungs_long), rho50_v2_long is read on those rungs and rho50_v2_final_on_long_rungs is the main measurement read on the same rungs",
                        "complete": "1 when every planned neighbour of the orbit has a result and a linear excursion where the label needs one; shares and rho_50 are empty otherwise, and the analysis then counts the orbit as a technical failure (PROTOCOL_ROUND3.md section 7.7)"},
            "fixed_predictions": {"predictions_sha256": fixed["predictions.csv"], "selection_sha256": fixed["selection.json"],
                                  "prep_rows_of_selected_orbits_sha256": fixed["prep_rows_of_selected_orbits"], "seal": fixed["seal"],
                                  "note": "checked against predictions.sha256 immediately before these tables were built"},
            "selection_counts": {"n_candidates": sel.get("n_candidates"), "n_walked": sel.get("n_walked"),
                                 "walked_by_group": sel.get("walked_by_group"), "selected_by_group": sel.get("selected_by_group"),
                                 "for_the_sentences": sel.get("for_the_sentences"),
                                 "candidates_named_in_files_under_data": sel.get("candidates_named_in_files_under_data")},
            "freeze": used.get("freeze"),
            "second_measurement_orbits_left_out_main_runs_incomplete": len(left_out),
            "n_orbits": int(len(table)), "n_complete": int(table["complete"].sum()) if len(table) else 0,
            "second_measurement": ({"orbits": int(table["complete_long"].notna().sum()), "complete": int(table["complete_long"].fillna(0).sum()),
                                    "labels_at_the_main_horizon_compared": int(table["long_labels_at_main_horizon_compared"].fillna(0).sum())
                                    if "long_labels_at_main_horizon_compared" in table else None,
                                    "labels_at_the_main_horizon_equal": int(table["long_labels_at_main_horizon_equal"].fillna(0).sum())
                                    if "long_labels_at_main_horizon_equal" in table else None}
                                   if "complete_long" in table else None),
            "rho50_code_counts_v2_final": ({str(k): int(v) for k, v in table["rho50_code_v2_final"].value_counts().items()}
                                           if "rho50_code_v2_final" in table else {}),
            "recheck": recheck_summary(run_dir),
            "sha256": {"orbit_table.csv": RL.sha256(run_dir / "orbit_table.csv"),
                       "share_curves.csv": RL.sha256(run_dir / "share_curves.csv")}}
    RL.write_json(run_dir / "tables_meta.json", meta)
    return table, meta
