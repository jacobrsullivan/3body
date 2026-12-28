"""Experiment 137: the tables of one set (INTERFACE.md sections 5.5 and 5.6).

STATUS ON 27 DECEMBER 2026: DEVELOPMENT PHASE of round 4. Nothing here is frozen. Run on
development orbits only.

    orbit_table.csv, share_curves.csv, tables_meta.json     stage `tables` (main runs)
    horizon_plan.json                                       stage `horizon_plan` (lock section 7)
    horizon_table.csv, horizon_neighbours.csv,
    share_curves_long.csv                                   stage `horizon_tables`

Terms
    Label v2      experiments/100_label_repair/label_v2.py, unchanged: `label_v2.label` returns
                  `regular_near` for a neighbour that is regular at the horizon.
    Share         regular neighbours of a rung divided by the neighbours sampled at the rung.
    rho_50        the frozen rfi.neighbourhood.regular_radius: the lowest pair of consecutive
                  rungs at which the share goes from at least 1/2 to below 1/2, interpolated in
                  log rho; code 0. Code -1: the share is below 1/2 at the smallest rung (value =
                  smallest rung / 3). Code +1: the share never falls through 1/2 (value = largest
                  rung x 3). The coding is that of round 3 (r3_tables.rho50_coded).
    Complete      an orbit is complete when every planned neighbour has a result and, where the
                  label needs it, a linear excursion. For an orbit that is not complete no share
                  and no rho_50 is written: it is a technical failure (lock section 5, 4.8).
"""
from __future__ import annotations

import collections
import math
import pathlib

import numpy as np

import r4_lib as RL

CENSOR_FACTOR = 3.0
LEVEL = 0.5
REGULAR = "regular_near"


def check_label_numbers(cfg):
    """The label constants and the rho_50 numbers of the config must be those of the code."""
    import label_v2 as V2
    lab = cfg["label"]
    want = {"c_linear": V2.C_LINEAR, "g_growth": V2.G_GROWTH, "megno_max": V2.MEGNO_MAX, "energy_max": V2.ENERGY_MAX}
    bad = {k: (lab.get(k), v) for k, v in want.items() if float(lab.get(k, math.nan)) != float(v)}
    if bad:
        raise SystemExit(f"REFUSED: label constants of the config differ from label_v2.py: {bad}")
    if RL.sha256(RL.ROOT / lab["file"]) != lab["sha256"]:
        raise SystemExit("REFUSED: label_v2.py does not have the SHA-256 written in the config")
    if float(cfg["rho50"]["censor_factor"]) != CENSOR_FACTOR or float(cfg["rho50"]["level"]) != LEVEL:
        raise SystemExit("REFUSED: rho50 numbers of the config differ from r4_tables.py")


def rho50_coded(rhos, shares, censor_factor=CENSOR_FACTOR):
    """(value, code) of rho_50 for one share curve; rhos going up. The radius is that of the
    frozen rfi.neighbourhood.regular_radius; censored radii are coded as round 3 coded them."""
    from rfi import neighbourhood as nb
    rows = [{"rho": float(r), "share": float(s)} for r, s in zip(rhos, shares)]
    r50 = nb.regular_radius(rows, 0.9)["rho_50"]
    if r50 is None:
        return float(rhos[-1]) * censor_factor, 1
    if r50 == 0.0:
        return float(rhos[0]) / censor_factor, -1
    return float(r50), 0


def crossing_pair(shares):
    """Index i of the lowest pair (i, i + 1) with a share of at least 1/2 at i and below 1/2 at
    i + 1; None when the share is below 1/2 at the lowest rung or never falls through 1/2."""
    if not shares or shares[0] < LEVEL:
        return None
    for i in range(len(shares) - 1):
        if shares[i] >= LEVEL > shares[i + 1]:
            return i
    return None


def share_curve(recs, horizon, mu):
    """Share curve of ONE orbit at one horizon (the function of round 3). recs: its neighbour
    records, any order. A list of dicts sorted by rho: rho, rho_index, n, n_regular_v2,
    n_regular_off, share_v2, share_off, the count of each label of label v2, level_shift_median."""
    import label_v2 as V2
    ctx = {"mu": float(mu)}
    groups = collections.defaultdict(list)
    for r in recs:
        groups[int(r["rho_index"])].append(r)
    out = []
    for j in sorted(groups):
        rs = groups[j]
        cnt = collections.Counter(V2.label(r, horizon, ctx) for r in rs)
        n = len(rs)
        n_v2 = cnt.get(REGULAR, 0)
        n_off = n_v2 + cnt.get("regular_not_near", 0)
        shifts = [float(r["level_shift"]) for r in rs if r.get("level_shift") is not None]
        out.append({"rho": float(rs[0]["rho"]), "rho_index": j, "n": n, "n_regular_v2": n_v2, "n_regular_off": n_off,
                    "share_v2": n_v2 / n, "share_off": n_off / n, **{f"n_{k}": cnt.get(k, 0) for k in V2.LABELS},
                    "level_shift_median": float(np.median(shifts)) if shifts else None})
    return out


CURVE_COLUMNS = ["set", "orbit_id", "which", "horizon", "rho", "rho_index", "n", "n_regular_v2", "n_regular_off", "share_v2",
                 "share_off", "n_regular_near", "n_regular_not_near", "n_chaotic", "n_unreliable", "n_escape", "n_close",
                 "n_steplimit", "n_fail", "level_shift_median"]


def records_by_orbit(path, tag):
    """{orbit: {(rung number, k): record}} of the records with the id tag; records with the
    status "error" are left out (they are no result)."""
    by = collections.defaultdict(dict)
    for r in RL.read_jsonl(path):
        if r.get("status") == "error" or r["id"].split("|")[-3] != tag:
            continue
        by[r["orbit"]][(int(r["rho_index"]), int(r["k"]))] = r
    return by


def is_complete(recs, rungs, ladder, n_nb):
    """Every planned neighbour of the rungs has a result on the rung of the ladder and, where the
    label needs one, a linear excursion."""
    want = {(j, k) for j in rungs for k in range(n_nb)}
    return bool(set(recs) == want and not any(r.get("linear_error") for r in recs.values())
                and all(float(r["rho"]) == float(ladder[j]) for (j, _), r in recs.items()))


def regular_flag(rec, horizon, mu):
    """1 or 0: is the neighbour regular at the horizon under label v2. None when the label cannot
    be formed (a record that is regular before the "near" condition and holds no linear excursion)."""
    import label_v2 as V2
    try:
        return int(V2.label(rec, horizon, {"mu": float(mu)}) == REGULAR)
    except (KeyError, ValueError):
        return None


def recheck_counts(main, rechk, horizon, mu):
    """(neighbours re-checked, labels changed between regular and not regular) of one orbit: the
    record at tolerance 1e-15 against the main record of the same neighbour, at the horizon."""
    n = changed = 0
    for key, b in rechk.items():
        a = main.get(key)
        if a is None:
            continue
        b = dict(b)
        if str(int(horizon)) not in (b.get("linear") or {}):
            b["linear"] = a.get("linear") or {}
        ra, rb = regular_flag(a, horizon, mu), regular_flag(b, horizon, mu)
        n += 1
        changed += int(ra != rb)
    return n, changed


def orbit_table(run_dir, cfg, set_name):
    """(columns, rows, curve rows) of one set. Every column of predictions.csv is copied as text."""
    run_dir = pathlib.Path(run_dir)
    check_label_numbers(cfg)
    sel_file = RL.read_json(run_dir / "selection.json")
    ladder = [float(r) for r in sel_file["ladder"]["rho_ladder"]]
    n_nb = int(cfg["neighbours"]["n_per_rung"])
    N, mid = int(cfg["neighbours"]["n_periods"]), int(cfg["neighbours"]["mid"])
    sel = [e for e in sel_file["entries"] if e["selected"]]
    pcols, prows = RL.read_csv_rows(run_dir / "predictions.csv")
    if [r["orbit_id"] for r in prows] != [e["id"] for e in sel]:
        raise SystemExit("predictions.csv and selection.json do not list the same orbits in the same order")
    main = records_by_orbit(run_dir / "neighbours.jsonl", "iso")
    rechk = records_by_orbit(run_dir / "recheck_tol.jsonl", "tol")
    tail_above = float(cfg["flags"]["tail_share_at_top_rung_above"])
    rung_cols = []
    for j in range(len(ladder)):
        rung_cols += [f"share_v2_final_r{j:02d}", f"share_v2_half_r{j:02d}", f"n_regular_v2_final_r{j:02d}", f"n_r{j:02d}"]
    cols = list(pcols) + ["n_neighbours_expected", "n_neighbours_found", "n_linear_errors", "complete"] + rung_cols + [
        "rho50_v2_final", "rho50_code_v2_final", "rho50_v2_half", "rho50_code_v2_half", "tail", "recrossing",
        "n_recheck", "n_recheck_label_changed"]
    rows, curves = [], []
    for p in prows:
        oid = p["orbit_id"]
        row = dict(p)
        mu = RL.num(p.get("mu"))
        recs = main.get(oid, {})
        row["n_neighbours_expected"] = len(ladder) * n_nb
        row["n_neighbours_found"] = len(recs)
        row["n_linear_errors"] = int(sum(1 for r in recs.values() if r.get("linear_error")))
        complete = bool(is_complete(recs, range(len(ladder)), ladder, n_nb) and mu is not None and math.isfinite(mu))
        row["complete"] = int(complete)
        if complete:
            for which, horizon in (("final", N), ("half", mid)):
                curve = share_curve(list(recs.values()), horizon, mu)
                for c in curve:
                    curves.append({"set": set_name, "orbit_id": oid, "which": which, "horizon": horizon, **c})
                    row[f"share_v2_{which}_r{c['rho_index']:02d}"] = c["share_v2"]
                    if which == "final":
                        row[f"n_regular_v2_final_r{c['rho_index']:02d}"] = c["n_regular_v2"]
                        row[f"n_r{c['rho_index']:02d}"] = c["n"]
                shares = [c["share_v2"] for c in curve]
                v, code = rho50_coded([c["rho"] for c in curve], shares, float(cfg["rho50"]["censor_factor"]))
                row[f"rho50_v2_{which}"], row[f"rho50_code_v2_{which}"] = v, code
                if which == "final":
                    row["tail"] = int(shares[-1] > tail_above)
                    i = crossing_pair(shares)
                    if code == 0:
                        row["recrossing"] = int(any(s >= LEVEL for s in shares[i + 2:]))
                    elif code == -1:        # the crossing lies below the ladder: every rung is above it
                        row["recrossing"] = int(any(s >= LEVEL for s in shares))
                    else:
                        row["recrossing"] = 0
            row["n_recheck"], row["n_recheck_label_changed"] = recheck_counts(recs, rechk.get(oid, {}), N, mu)
        rows.append(row)
    return cols, rows, curves


TABLE_COLUMN_TEXT = {
    "share_v2_final_rJJ": "share of regular neighbours (label v2) at rung JJ of the ladder, at 2,000 periods",
    "share_v2_half_rJJ": "the same at 1,000 periods",
    "n_regular_v2_final_rJJ, n_rJJ": "regular neighbours and neighbours sampled at rung JJ, at 2,000 periods",
    "rho50_v2_final, rho50_code_v2_final": "rho_50 under label v2 at 2,000 periods and its code (0 inside, -1 below, +1 above the ladder)",
    "rho50_v2_half, rho50_code_v2_half": "the same at 1,000 periods",
    "tail": "1 when the share at the top rung is above 0.1",
    "recrossing": "1 when the share is at least 1/2 again above the crossing pair (code -1: at any rung; code +1: 0)",
    "n_recheck, n_recheck_label_changed": "neighbours run again at tolerance 1e-15 and those whose label changes between regular and not regular",
    "complete": "1 when every planned neighbour of the orbit has a result and a linear excursion where the label needs one; "
                "shares and rho_50 are empty otherwise, and the orbit is a technical failure"}


def write_tables(run_dir, cfg, set_name, fixed, anchor_sha):
    """orbit_table.csv, share_curves.csv and tables_meta.json of one set. `fixed` is the result of
    r4_lib.check_seal, made immediately before."""
    run_dir = pathlib.Path(run_dir)
    cols, rows, curves = orbit_table(run_dir, cfg, set_name)
    (run_dir / "orbit_table.csv").write_text(RL.csv_text(cols, rows))
    (run_dir / "share_curves.csv").write_text(RL.csv_text(CURVE_COLUMNS, curves))
    sel = RL.read_json(run_dir / "selection.json")
    codes = collections.Counter(str(r.get("rho50_code_v2_final")) for r in rows if r.get("complete"))
    meta = {"status": RL.banner(cfg, f"tables of set {set_name}"), "set": set_name, "plays": cfg["sets"][set_name]["plays"],
            "rho_ladder": sel["ladder"]["rho_ladder"], "n_neighbours_per_rung": int(cfg["neighbours"]["n_per_rung"]),
            "columns": TABLE_COLUMN_TEXT,
            "seal_checksums": {n: fixed[n] for n in RL.SEAL_NAMES}, "seal": fixed["seal"], "anchor_sha256": anchor_sha,
            "sha256": {"orbit_table.csv": RL.sha256(run_dir / "orbit_table.csv"),
                       "share_curves.csv": RL.sha256(run_dir / "share_curves.csv")},
            "selection_counts": {k: sel.get(k) for k in ("n_candidates", "n_walked", "walked_by_group", "selected_by_role",
                                                         "for_the_sentences")},
            "n_orbits": len(rows), "n_complete": int(sum(r["complete"] for r in rows)),
            "rho50_code_counts_v2_final": dict(codes),
            "recheck": {"neighbours": int(sum(r.get("n_recheck") or 0 for r in rows)),
                        "labels_changed": int(sum(r.get("n_recheck_label_changed") or 0 for r in rows))}}
    RL.write_json(run_dir / "tables_meta.json", meta, cfg)
    return rows, meta


# ---------------------------------------------------------------------------------------------
# the horizon part (lock section 7)
# ---------------------------------------------------------------------------------------------
PLAN_RULE = ("Lock section 7. Orbits: the earliest selected deciding orbits of the set in the order of the sealed selection "
             "(horizon_rank). Rungs: those within -0.75 to +0.5 decades of rho_50 at 2,000 periods (log10(rung / rho_50) "
             "compared in double precision, both ends included); if more than six, the six nearest by "
             "abs(log10(rung / rho_50)), the lower rung on a tie; and always both rungs of the crossing pair. An orbit whose "
             "rho_50 at 2,000 periods is censored, or whose main runs are not complete, gets no plan and no long run and "
             "counts as planned and not scored.")


def plan_rungs(ladder, r50, pair_low, below=0.75, above=0.5, max_n=6):
    """Rung numbers of the plan of one orbit with an uncensored rho_50; pair_low is the lower
    rung number of the crossing pair."""
    d = [math.log10(float(r) / float(r50)) for r in ladder]
    win = [j for j in range(len(ladder)) if -float(below) <= d[j] <= float(above)]
    if len(win) > int(max_n):
        win = sorted(win, key=lambda j: (abs(d[j]), j))[:int(max_n)]
    return sorted(set(win) | {int(pair_low), int(pair_low) + 1})


def sealed_rows(run_dir):
    """{orbit id: row of the sealed predictions.csv}, every cell as text. The horizon stages take
    mu, the predicted radii and the band of turns from this file, whose checksum is line 1 of
    the seal, and not from predict.jsonl, of which the seal covers only the inputs of the
    prediction (line 3)."""
    _, prows = RL.read_csv_rows(pathlib.Path(run_dir) / "predictions.csv")
    return {r["orbit_id"]: r for r in prows}


def horizon_plan(run_dir, cfg, set_name, plan_set):
    """The plan of one set, from the main runs alone. plan_set: the entry of the set in
    r4_lib.effective_plan. Nothing of a long run is read."""
    run_dir = pathlib.Path(run_dir)
    sel_file = RL.read_json(run_dir / "selection.json")
    ladder = [float(r) for r in sel_file["ladder"]["rho_ladder"]]
    n_nb, N = int(cfg["neighbours"]["n_per_rung"]), int(cfg["neighbours"]["n_periods"])
    hz = cfg["horizon"]
    chosen = sorted((e for e in sel_file["entries"] if e["selected"] and e.get("horizon_rank") is not None),
                    key=lambda e: e["horizon_rank"])
    pred = sealed_rows(run_dir)
    main = records_by_orbit(run_dir / "neighbours.jsonl", "iso")
    orbits = []
    for e in chosen:
        recs = main.get(e["id"], {})
        mu = RL.num(pred[e["id"]]["mu"])
        o = {"id": e["id"], "rank": int(e["horizon_rank"]), "rho50_main": None, "code_main": None, "planned": False,
             "why_no_plan": None, "rungs": [], "lowest_planned_rho": None, "top_planned_rho": None, "crossing_pair": None,
             "cpu_main_on_planned_rungs": 0.0}
        if not is_complete(recs, range(len(ladder)), ladder, n_nb):
            o["why_no_plan"] = "the main runs of the orbit are not complete (technical failure)"
        else:
            curve = share_curve(list(recs.values()), N, mu)
            shares = [c["share_v2"] for c in curve]
            r50, code = rho50_coded(ladder, shares, float(cfg["rho50"]["censor_factor"]))
            o["rho50_main"], o["code_main"] = r50, code
            if code != 0:
                o["why_no_plan"] = "rho_50 at 2,000 periods is censored " + ("below" if code < 0 else "above") + " the ladder"
            else:
                i = crossing_pair(shares)
                rungs = plan_rungs(ladder, r50, i, hz["window_decades_below"], hz["window_decades_above"], hz["max_nearest_rungs"])
                o.update({"planned": True, "rungs": rungs, "lowest_planned_rho": ladder[rungs[0]],
                          "top_planned_rho": ladder[rungs[-1]], "crossing_pair": [i, i + 1],
                          "cpu_main_on_planned_rungs": float(sum(float(r.get("cpu_total") or 0.0)
                                                                 for (j, _), r in recs.items() if j in set(rungs)))})
        orbits.append(o)
    return {"set": set_name, "rule": PLAN_RULE, "n_periods_long": plan_set["n_periods_long"], "horizons": plan_set["horizons"],
            "orbits": orbits}


def bound_of(row, read_at, final, n_main=2000):
    """LOGBOOK.md entry 27, decision 4, with the readings (ii) and (iii) of lock section 7, for
    one scored orbit: {"left_planned_rungs": "below", "above" or None, "change_or_bound_dex"}.
    An orbit whose radius lies below its lowest planned rung at one of the horizons `read_at`
    enters with log10(lowest planned rung / radius at 2,000 periods), also when it lies inside or
    above its planned rungs at the other; otherwise one that lies above its top planned rung at
    one of them enters with log10(top planned rung / radius at 2,000 periods); every other orbit
    enters with log10(radius at the final horizon / radius at 2,000 periods). The radius at
    2,000 periods is the one read from the long runs on the planned rungs. The analysis forms
    these numbers again from the other columns; they stand here so that the table shows them."""
    r0 = row.get(f"rho50_{n_main}")
    codes = [row.get(f"rho50_code_{h}") for h in read_at]
    if r0 is None or row.get(f"rho50_code_{n_main}") != 0 or any(c is None for c in codes):
        return {"left_planned_rungs": None, "change_or_bound_dex": None}
    if -1 in codes:
        return {"left_planned_rungs": "below", "change_or_bound_dex": math.log10(row["lowest_planned_rho"] / r0)}
    if 1 in codes:
        return {"left_planned_rungs": "above", "change_or_bound_dex": math.log10(row["top_planned_rho"] / r0)}
    return {"left_planned_rungs": None, "change_or_bound_dex": math.log10(row[f"rho50_{final}"] / r0)}


def horizon_tables(run_dir, cfg, set_name, first_n):
    """(table columns, table rows, neighbour columns, neighbour rows, curve rows) of the horizon
    part of one set, for the plan rows with rank below `first_n` (the horizon list in force)."""
    run_dir = pathlib.Path(run_dir)
    plan = RL.read_json(run_dir / "horizon_plan.json")
    ladder = [float(r) for r in RL.read_json(run_dir / "selection.json")["ladder"]["rho_ladder"]]
    n_nb, N = int(cfg["neighbours"]["n_per_rung"]), int(cfg["neighbours"]["n_periods"])
    k_step = int(cfg["recheck_tol"]["k_step"])
    horizons = [int(h) for h in (plan["horizons"] or [])]
    final = horizons[-1] if horizons else None
    pred = sealed_rows(run_dir)
    main = records_by_orbit(run_dir / "neighbours.jsonl", "iso")
    long = records_by_orbit(run_dir / "neighbours_long.jsonl", "long")
    rechk = records_by_orbit(run_dir / "recheck_long.jsonl", "longtol")
    tcols = ["set", "orbit_id", "rank", "planned", "n_long_expected", "n_long_found", "complete_long", "labels_2000_compared",
             "labels_2000_differ", "lowest_planned_rho", "top_planned_rho", "n_rungs"]
    for h in horizons:
        tcols += [f"rho50_{h}", f"rho50_code_{h}"]
    tcols += ["rho50_main", "code_main", "turns_band", "P_R", "P_V", "label_words_2000_differ", "scored", "left_planned_rungs",
              "change_or_bound_dex"]
    # the horizons at which an orbit can leave its planned rungs (lock section 7, reading i): the
    # ends of the two steps of H2 that the set reaches (N2, N3: 8,000 and 32,000; N1: 8,000)
    read_at = sorted({int(b) for _, b in cfg["horizon"]["h2_steps"]} & set(horizons)) or horizons[-1:]
    ncols = ["set", "orbit_id", "rho_index", "rho", "k", "status", "regular_main_2000"] + [f"regular_{h}" for h in horizons] + [
        "energy_err_final", "energy_miss_final", "rechecked", "regular_final_recheck"]
    import label_v2 as V2
    trows, nrows, curves = [], [], []
    for o in plan["orbits"]:
        if int(o["rank"]) >= int(first_n):
            continue
        oid = o["id"]
        p = pred[oid]
        mu = RL.num(p["mu"])
        row = {"set": set_name, "orbit_id": oid, "rank": o["rank"], "planned": int(bool(o["planned"])),
               "n_long_expected": len(o["rungs"]) * n_nb, "n_long_found": 0, "complete_long": 0, "labels_2000_compared": 0,
               "labels_2000_differ": 0, "label_words_2000_differ": 0, "lowest_planned_rho": o["lowest_planned_rho"],
               "top_planned_rho": o["top_planned_rho"], "n_rungs": len(o["rungs"]), "rho50_main": o["rho50_main"],
               "code_main": o["code_main"], "turns_band": p.get("turns_band") or None, "P_R": RL.num(p.get("P_R")),
               "P_V": RL.num(p.get("P_V"))}
        if o["planned"]:
            rungs = [int(j) for j in o["rungs"]]
            lrecs = {key: r for key, r in long.get(oid, {}).items() if key[0] in set(rungs)}
            mrecs = main.get(oid, {})
            row["n_long_found"] = len(lrecs)
            complete = is_complete(lrecs, rungs, ladder, n_nb)
            row["complete_long"] = int(complete)
            for j in rungs:
                for k in range(n_nb):
                    r, a = lrecs.get((j, k)), mrecs.get((j, k))
                    nr = {"set": set_name, "orbit_id": oid, "rho_index": j, "rho": ladder[j], "k": k,
                          "status": "missing" if r is None else r.get("status"),
                          "regular_main_2000": None if a is None else regular_flag(a, N, mu)}
                    if r is not None:
                        for h in horizons:
                            nr[f"regular_{h}"] = regular_flag(r, h, mu)
                        hb = (r.get("horizons") or {}).get(str(final)) or {}
                        # the value that label v2 reads at the final horizon; the record's own energy
                        # error when the run ended before it (INTERFACE.md section 9, point 8)
                        e_fin = hb.get("energy_err", r.get("energy_err")) if hb.get("alive") else r.get("energy_err")
                        nr["energy_err_final"] = e_fin
                        nr["energy_miss_final"] = None if e_fin is None else int(float(e_fin) > V2.ENERGY_MAX)
                        if a is not None and N in horizons:
                            row["labels_2000_compared"] += 1
                            row["labels_2000_differ"] += int(nr[f"regular_{N}"] != nr["regular_main_2000"])
                            try:
                                row["label_words_2000_differ"] += int(V2.label(r, N, {"mu": mu}) != V2.label(a, N, {"mu": mu}))
                            except (KeyError, ValueError):
                                row["label_words_2000_differ"] += 1
                        nr["rechecked"] = 0
                        if k % k_step == 0:
                            b = rechk.get(oid, {}).get((j, k))
                            if b is not None:
                                b = dict(b)
                                if str(final) not in (b.get("linear") or {}):
                                    b["linear"] = r.get("linear") or {}
                                nr["rechecked"] = 1
                                nr["regular_final_recheck"] = regular_flag(b, final, mu)
                    nrows.append(nr)
            if complete:
                for h in horizons:
                    curve = share_curve(list(lrecs.values()), h, mu)
                    for c in curve:
                        curves.append({"set": set_name, "orbit_id": oid, "which": "long", "horizon": h, **c})
                    v, code = rho50_coded([c["rho"] for c in curve], [c["share_v2"] for c in curve],
                                          float(cfg["rho50"]["censor_factor"]))
                    row[f"rho50_{h}"], row[f"rho50_code_{h}"] = v, code
                row.update(bound_of(row, read_at, final, N))
        row["scored"] = int(bool(o["planned"]) and row["complete_long"] == 1)
        trows.append(row)
    return tcols, trows, ncols, nrows, curves


def write_horizon_tables(run_dir, cfg, set_name, first_n):
    run_dir = pathlib.Path(run_dir)
    tcols, trows, ncols, nrows, curves = horizon_tables(run_dir, cfg, set_name, first_n)
    (run_dir / "horizon_table.csv").write_text(RL.csv_text(tcols, trows))
    (run_dir / "horizon_neighbours.csv").write_text(RL.csv_text(ncols, nrows))
    (run_dir / "share_curves_long.csv").write_text(RL.csv_text(CURVE_COLUMNS, curves))
    return {"orbits": len(trows), "planned": int(sum(r["planned"] for r in trows)),
            "complete_long": int(sum(r["complete_long"] for r in trows)), "long_runs_listed": len(nrows),
            "labels_2000_compared": int(sum(r["labels_2000_compared"] for r in trows)),
            "labels_2000_differ": int(sum(r["labels_2000_differ"] for r in trows)),
            "sha256": {n: RL.sha256(run_dir / n) for n in ("horizon_table.csv", "horizon_neighbours.csv", "share_curves_long.csv")}}
