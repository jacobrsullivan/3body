"""Round 4, experiment 131 (families), step 3: counts of the lists, the quota check, the pilot
selection by rule. DEVELOPMENT PHASE, before the round-4 freeze.

Reads the list files and the label files of this experiment and computes NOTHING on an orbit
except, for candidates whose record is used, the number of revolutions per period (turning
numbers over one period: the orbit alone). It counts groups, says where a walk in draw order
would reach each quota, and checks every test list against the rule "counted orbits >= 1.5 x
quota" (LOGBOOK.md entry 25, decision 8: allowed before the freeze; the selection is then not
blind in its length). No neighbour, no radius.

Closure (LOGBOOK.md entry 26, decision 1): a record is used if it closes to 1e-12 AFTER the
frozen preparation. Every count of labels here is over the used records: closed as generated, or
closed by the frozen preparation's own refinement (label_lists.py). The counts say, for every
list, how many records closed before the preparation, after it, and how many stay not closed.

Two walks are stated for every test list. (1) The reach of each quota by itself, with the
quotas of this folder's README (QUOTAS). (2) The walk of the first pre-pilot lock,
PREPILOT_LOCK_ROUND4.md section 4 (LOCK_WALK): its quotas, its search limits and its stopping
rule. They differ in set N3 (16 linearly unstable orbits among the earliest 100 candidates).

Run from the campaign folder, with PYTHONDONTWRITEBYTECODE=1 exported:
    .env/bin/python -B experiments/131_round4_families/counts.py
Writes results/131_round4_families/counts.json, COUNTS.md and pilot_selection.json.
"""
from __future__ import annotations

import collections
import json
import math

import numpy as np

import r4f_lib as F
import r4f_lists as L
from label_lists import labels_path

MARGIN = 1.5
#: quotas of the test sets (design "transfer first", section 3.0; LOGBOOK.md entry 25, decision 3)
QUOTAS = {"N1": {"deciding": 64, "unstable": 8}, "N2": {"deciding": 64, "unstable": 8, "hierarchical": 16},
          "N3": {"deciding": 64, "unstable": 8}, "K": {"deciding": 32, "unstable": 8}, "U4": {"deciding": 32, "unstable": 8}}
#: quotas of a pilot (design, section 3.4): 8 in scope from plain draws, 8 from edge draws, the first 2 linearly unstable met
PILOT_QUOTAS = {"plain": 8, "edge": 8, "unstable": 2}
#: the walk of the first pre-pilot lock (PREPILOT_LOCK_ROUND4.md, sections 4.1 and 4.2): deciding quota (waited for to
#: the end of the list), quota of linearly unstable orbits and its search limit (waited for only among the earliest
#: `unstable_limit` candidates), and for N2 the number of in-scope hierarchical orbits taken when met (never waited for)
LOCK_WALK = {"N1": {"deciding": 64, "unstable": 8, "unstable_limit": 320},
             "N2": {"deciding": 64, "unstable": 8, "unstable_limit": 400, "hierarchical": 16},
             "N3": {"deciding": 64, "unstable": 16, "unstable_limit": 100},
             "K": {"deciding": 32, "unstable": 8, "unstable_limit": 40},
             "U4": {"deciding": 32, "unstable": 8, "unstable_limit": 160}}
#: N2 pilot: in-scope hierarchical orbits met before the pilot walk stops are measured as well, at most this many
PILOT_HIERARCHICAL_MAX = 4
#: the two gate orbits of N1 and the orbits of the horizon readings of a pilot (PREPILOT_LOCK_ROUND4.md, section 8.1)
N_GATE, N_PILOT_HORIZON = 2, 4
USED = ("closed_as_generated", "closed_by_preparation")
#: bands of the N1 closure table: c, and the period in time units
C_BANDS = (("c below 0.30", 0.0, 0.30), ("c from 0.30 to 0.45", 0.30, 0.45), ("c above 0.45", 0.45, 9.0))
T_BANDS = (("period below 250", 0.0, 250.0), ("period from 250 to 450", 250.0, 450.0), ("period above 450", 450.0, 1e9))
CPU_PER_STEP_PER_PERIOD = 0.0224     # CPU s of one neighbour run of 2,000 periods per integration step per period (scout "families", section 9: an estimate, not measured here)


def deciding(key, row):
    """Is the candidate one of the deciding orbits of its set: in scope, and for N2 not hierarchical."""
    if row.get("group") != "in_scope":
        return False
    return not (key == "N2" and row["hierarchy"]["hierarchical"])


def hier_in_scope(key, row):
    return bool(key == "N2" and row.get("group") == "in_scope" and row["hierarchy"]["hierarchical"])


def revolutions(rec, n=4096):
    """Largest number of turns, over one period and in the inertial frame, of the line that joins
    two of the bodies: the number of revolutions of the fastest pair. The orbit alone."""
    m = np.asarray(rec["masses"], dtype=float)
    T = float(rec["period"])
    arr = np.asarray(F.dyn.propagate(F.dyn.flatten(rec["q0"], rec["v0"]), list(m), T, 2, grid=np.linspace(0.0, T, n + 1)))
    q = arr[:, :6].reshape(-1, 3, 2)
    best = 0.0
    for i, j in ((0, 1), (0, 2), (1, 2)):
        r = q[:, i] - q[:, j]
        a = np.unwrap(np.arctan2(r[:, 1], r[:, 0]))
        best = max(best, abs(float(a[-1] - a[0])) / (2 * math.pi))
    return best


def stat(v):
    v = [float(x) for x in v if x is not None]
    if not v:
        return None
    return {"n": len(v), "min": float(np.min(v)), "median": float(np.median(v)), "max": float(np.max(v))}


def reach(flags, k):
    """Number of candidates walked, in list order, when the k-th True of `flags` is met; None when
    the list holds fewer than k."""
    c = 0
    for i, f in enumerate(flags):
        c += bool(f)
        if c == k:
            return i + 1
    return None


def wilson(k, n, z=1.96):
    if n == 0:
        return None
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [c - h, c + h]


def table_of(key, kind):
    snap = L.load(key, kind)
    rows = F.read_jsonl(labels_path(key, kind))
    if [r["id"] for r in rows] != [c["id"] for c in snap["candidates"]]:
        raise RuntimeError("labels of %s %s do not match the list file" % (key, kind))
    recs = {r["id"]: r for r in snap["records"] + snap["not_closed"]}
    for r, c in zip(rows, snap["candidates"]):
        if r["state"] != c["state"] or "closure_state" not in r:
            raise RuntimeError("label row of %s does not carry the state of the list file; run label_lists.py" % r["id"])
        if r["state"] != "not_built" and r.get("record_sha256") != F.sha256_text(F.dump_compact(recs[r["id"]])):
            raise RuntimeError("label row of %s is not of the stored record" % r["id"])
    return snap, rows, recs


def used(row):
    """Is the record of the candidate used: it closes to 1e-12 after the frozen preparation."""
    return row["closure_state"] in USED


def lock_walk(key, rows, quotas=None):
    """The walk of PREPILOT_LOCK_ROUND4.md section 4.1 on the label rows of a test list, in draw
    order: an orbit is taken into a group that has a quota while that group is not full; the walk
    stops at the earliest candidate at which every quota that is waited for is full; the linearly
    unstable quota is waited for only among the earliest `unstable_limit` candidates; in N2 the
    in-scope hierarchical orbits met before the walk stops are taken, up to their number, and
    never waited for. If the list ends first, the set consists of the orbits taken."""
    q = dict(LOCK_WALK[key] if quotas is None else quotas)
    take = {"deciding": [], "unstable": [], "hierarchical": []}
    met = {"deciding": 0, "unstable": 0, "hierarchical": 0}
    full_at = {"deciding": None, "unstable": None}
    stop = None
    for i, r in enumerate(rows, start=1):
        for name, flag in (("deciding", deciding(key, r)), ("unstable", r["group"] == "unstable"), ("hierarchical", hier_in_scope(key, r))):
            if flag:
                met[name] += 1
                if len(take[name]) < q.get(name, 0):
                    take[name].append(r["id"])
                    if name in full_at and len(take[name]) == q[name]:
                        full_at[name] = i
        if len(take["deciding"]) >= q["deciding"] and (len(take["unstable"]) >= q["unstable"] or i >= q["unstable_limit"]):
            stop = i
            break
    by_prep = {r["id"] for r in rows if r.get("closed_by_preparation")}
    walked = rows[:stop] if stop else rows
    out = {"quotas": q, "candidate_at_which_the_walk_stops": stop, "list_ended_first": stop is None,
           "candidates_walked": len(walked),
           "candidate_at_which_the_deciding_quota_is_full": full_at["deciding"],
           "candidate_at_which_the_unstable_quota_is_full": full_at["unstable"],
           "deciding_taken": len(take["deciding"]), "unstable_taken": len(take["unstable"]),
           "unstable_met_before_the_walk_stops": met["unstable"],
           "deciding_taken_closed_by_preparation": int(sum(1 for i in take["deciding"] if i in by_prep)),
           "unstable_taken_closed_by_preparation": int(sum(1 for i in take["unstable"] if i in by_prep)),
           "walked_by_closure_state": dict(collections.Counter(r["closure_state"] for r in walked)),
           "walked_by_group": dict(collections.Counter(r["group"] for r in walked)),
           "taken": {"deciding": take["deciding"], "unstable": take["unstable"]}}
    if key == "N2":
        out["hierarchical_in_scope_taken"] = len(take["hierarchical"])
        out["hierarchical_in_scope_met_before_the_walk_stops"] = met["hierarchical"]
        out["taken"]["hierarchical"] = take["hierarchical"]
    return out


def closure_table(snap, rows, upto=None):
    """Closure of the built candidates before and after the frozen preparation, by band of c (set
    N1) and by band of the period. `upto`: only the earliest `upto` candidates."""
    cand = {c["id"]: c for c in snap["candidates"]}
    rows = rows[:upto] if upto else rows

    def line(sel):
        cs = collections.Counter(r["closure_state"] for r in sel)
        built = len(sel)
        return {"built": built, "closed_as_generated": cs.get("closed_as_generated", 0),
                "closed_by_preparation": cs.get("closed_by_preparation", 0),
                "closed_after_preparation": cs.get("closed_as_generated", 0) + cs.get("closed_by_preparation", 0),
                "not_closed_after_preparation": cs.get("not_closed_after_preparation", 0)}

    built = [r for r in rows if r["closure_state"] != "not_built"]
    out = {"all": line(built), "by_period": {}}
    for name, lo, hi in T_BANDS:
        out["by_period"][name] = line([r for r in built if lo <= cand[r["id"]]["period"] < hi])
    if "c" in snap["candidates"][0]:
        out["by_c"] = {}
        for name, lo, hi in C_BANDS:
            out["by_c"][name] = line([r for r in built if lo <= cand[r["id"]]["c"] < hi])
    return out


def summarise(key, kind):
    snap, rows, recs = table_of(key, kind)
    n = len(rows)
    states = collections.Counter(r["closure_state"] for r in rows)
    cand = {c["id"]: c for c in snap["candidates"]}
    groups = collections.Counter(r["group"] for r in rows)
    dec = [deciding(key, r) for r in rows]
    uns = [r["group"] == "unstable" for r in rows]
    hie = [hier_in_scope(key, r) for r in rows]
    stable = [r.get("verdict") == "stable" for r in rows]
    out = {"set": key, "list": kind, "n_candidates": n, "list_file_sha256": F.sha256_file(L.list_path(key, kind)),
           "labels_file_sha256": F.sha256_file(labels_path(key, kind)),
           "built": n - states.get("not_built", 0),
           "closed_as_generated": states.get("closed_as_generated", 0),
           "closed_by_preparation": states.get("closed_by_preparation", 0),
           "closed_after_preparation": states.get("closed_as_generated", 0) + states.get("closed_by_preparation", 0),
           "not_closed_after_preparation": states.get("not_closed_after_preparation", 0),
           "not_closed_as_generated": states.get("closed_by_preparation", 0) + states.get("not_closed_after_preparation", 0),
           "not_built": states.get("not_built", 0),
           "linearly_stable": int(sum(stable)), "linearly_unstable": int(sum(uns)),
           "undecided": groups.get("undecided", 0), "prep_failed": groups.get("prep_failed", 0),
           "in_scope": groups.get("in_scope", 0), "short_horizon": groups.get("short_horizon", 0),
           "stable_out_of_scope_other": groups.get("stable_out_of_scope", 0),
           "deciding": int(sum(dec)), "in_scope_hierarchical": int(sum(hie)) if key == "N2" else None,
           "share_deciding_of_candidates": sum(dec) / n, "share_deciding_wilson95": wilson(int(sum(dec)), n),
           "refine_attempted_by_frozen_prep": int(sum(bool(r.get("refine_attempted_by_prep")) for r in rows)),
           "refine_accepted_by_frozen_prep": int(sum(bool(r.get("refine_accepted_by_prep")) for r in rows)),
           "verdict_of_record_differs_from_verdict_of_prepared_state": [
               r["id"] for r in rows if used(r) and r.get("status") == "ok" and r.get("verdict") != r.get("verdict_prep_state")],
           "twist_not_ok_among_stable": int(sum(1 for r in rows if r.get("verdict") == "stable" and r.get("twist_status") != "ok"))}
    if key == "N2":
        out["hierarchical_all_closed"] = int(sum(1 for r in rows if used(r) and r["hierarchy"]["hierarchical"]))
        out["linearly_unstable_hierarchical"] = int(sum(1 for r in rows if r["group"] == "unstable" and r["hierarchy"]["hierarchical"]))
        out["closed_by_preparation_near_threshold"] = [r["id"] for r in rows if r.get("closed_by_preparation") and r["hierarchy"]["near_threshold"]]
        out["near_threshold_in_scope"] = int(sum(1 for r in rows if r.get("group") == "in_scope" and r["hierarchy"]["near_threshold"]))
        out["strict_reading_differs"] = int(sum(1 for r in rows if used(r) and r["hierarchy"]["light_pair_is_close_pair"]
                                                and (r["hierarchy"]["min_outer_over_max_inner"] > 1.0) != r["hierarchy"]["hierarchical"]))
        out["in_scope_light_pair_revolves"] = int(sum(1 for r in rows if r.get("group") == "in_scope"
                                                      and not r["hierarchy"]["light_pair_swings_only"]))
    if key == "N3":
        res = {c["id"]: "%d:%d" % (c["p"], c["q"]) for c in snap["candidates"]}
        out["by_resonance"] = {k: {"candidates": sum(1 for c in snap["candidates"] if res[c["id"]] == k),
                                   "closed_after_preparation": sum(1 for r in rows if res[r["id"]] == k and used(r)),
                                   "in_scope": sum(1 for r in rows if res[r["id"]] == k and r["group"] == "in_scope"),
                                   "unstable": sum(1 for r in rows if res[r["id"]] == k and r["group"] == "unstable")}
                               for k in ("2:1", "3:1", "3:2")}
    if kind == "test":
        qd, qu = QUOTAS[key]["deciding"], QUOTAS[key]["unstable"]
        p_dec = reach(dec, qd)
        out["quota"] = {
            "deciding_quota": qd, "unstable_quota": qu, "margin_rule": MARGIN,
            "deciding_needed_in_list": int(math.ceil(MARGIN * qd)), "unstable_needed_in_list": int(math.ceil(MARGIN * qu)),
            "deciding_in_list": int(sum(dec)), "unstable_in_list": int(sum(uns)),
            "deciding_ratio_to_quota": sum(dec) / qd, "unstable_ratio_to_quota": sum(uns) / qu,
            "deciding_long_enough": bool(sum(dec) >= MARGIN * qd), "unstable_long_enough": bool(sum(uns) >= MARGIN * qu),
            "walked_when_deciding_quota_full": p_dec, "walked_when_unstable_quota_full": reach(uns, qu),
            "unstable_met_before_deciding_quota_full": int(sum(uns[:p_dec])) if p_dec else None,
            "walked_when_48_deciding": reach(dec, 48) if qd == 64 else None}
        if key == "N2":
            out["quota"]["hierarchical_in_scope_met_before_deciding_quota_full"] = int(sum(hie[:p_dec])) if p_dec else None
            out["quota"]["walked_when_16_hierarchical_in_scope"] = reach(hie, 16)
        walk_end = max(x for x in (p_dec, reach(uns, qu)) if x) if (p_dec or reach(uns, qu)) else n
        out["walk_of_the_first_lock"] = lock_walk(key, rows)
        if key in ("N1", "N3"):
            out["walk_of_the_first_lock_with_deciding_quota_48"] = {
                k: v for k, v in lock_walk(key, rows, dict(LOCK_WALK[key], deciding=48)).items() if k != "taken"}
    else:
        walk_end = n
    out["closure_table"] = closure_table(snap, rows)
    if kind == "test":
        w = out["walk_of_the_first_lock"]["candidates_walked"]
        out["closure_table_of_the_candidates_walked_by_the_first_lock"] = closure_table(snap, rows, w)
    # by what was each record closed by the preparation, and how far did its state move
    rp = [r for r in rows if r.get("closed_by_preparation")]
    out["records_closed_by_preparation"] = {
        "n": len(rp), "ids": [r["id"] for r in rp], "groups": dict(collections.Counter(r["group"] for r in rp)),
        "closure_generated": stat(r["closure_prep"] for r in rp), "closure_after_preparation": stat(r["closure_used"] for r in rp),
        "largest_state_shift": max((r["refine_by_prep"]["state_shift"] for r in rp), default=None),
        "largest_period_shift": max((abs(r["refine_by_prep"]["period_shift"]) for r in rp), default=None),
        "methods": dict(collections.Counter(r["refine_by_prep"]["method"] for r in rp))}
    nc = [r for r in rows if r["closure_state"] == "not_closed_after_preparation"]
    out["records_not_closed_after_preparation"] = {
        "n": len(nc), "closure_generated": stat(r["closure_prep"] for r in nc),
        "closure_after_preparation": stat(r["closure_used"] for r in nc),
        "refinement_attempted": int(sum(bool(r.get("refine_attempted_by_prep")) for r in nc)),
        "refinement_accepted_and_still_above_the_bound": int(sum(bool(r.get("refine_accepted_by_prep")) for r in nc)),
        "refinement_not_accepted": int(sum(1 for r in nc if r.get("refine_attempted_by_prep") and not r.get("refine_accepted_by_prep"))),
        "rows_that_hold_a_label": int(sum(1 for r in nc if "verdict" in r or "omega" in r or "scope" in r))}
    # weakly linearly unstable candidates, and why a linearly stable candidate is out of scope (labels only)
    un = [r for r in rows if r["group"] == "unstable"]
    out["linearly_unstable_with_mu_below_1.03"] = int(sum(1 for r in un if r.get("mu") is not None and r["mu"] < 1.03))
    out["mu_of_the_earliest_8_linearly_unstable"] = [r.get("mu") for r in un[:8]]
    out["earliest_8_linearly_unstable"] = [{"id": r["id"], "mu": r.get("mu"), "margin": r.get("margin"), "margin_err": r.get("margin_err"),
                                            "closure_state": r["closure_state"]} for r in un[:8]]
    out["linearly_stable_out_of_scope"] = int(sum(1 for r in rows if r.get("verdict") == "stable" and r["group"] != "in_scope"))
    oos = [r for r in rows if r["group"] == "stable_out_of_scope"]
    out["stable_out_of_scope_other_by_reason"] = dict(collections.Counter(
        ("twist " + str(r["scope"].get("twist_status"))) if not r["scope"].get("twist_ok") else
        ("on a line" if r["scope"].get("on_a_line") else
         ("angle near 0 or 1/2" + ("" if r["scope"].get("enough_turns") else " and too few turns")) if not r["scope"].get("away_from_0_and_half")
         else "other") for r in oos))
    # strata of the earliest deciding orbits (labels of the draw only)
    if kind == "test":
        first_d = [r for r, f in zip(rows, dec) if f][:QUOTAS[key]["deciding"]]
        if key == "N1":
            out["strata_of_the_earliest_deciding"] = {name: int(sum(1 for r in first_d if lo <= cand[r["id"]]["c"] < hi)) for name, lo, hi in C_BANDS}
        elif key == "N2":
            out["strata_of_the_earliest_deciding"] = {
                "%s sign, abs(eps_in) %s 0.40" % (sg, bd): int(sum(1 for r in first_d if (cand[r["id"]]["eps_in"] > 0) == (sg == "plus")
                                                                    and (abs(cand[r["id"]]["eps_in"]) < 0.40) == (bd == "below")))
                for sg in ("plus", "minus") for bd in ("below", "at least")}
            sh = [r for r in rows if r["group"] == "short_horizon"]
            out["short_horizon_with_abs_eps_in_at_least_0.40"] = int(sum(1 for r in sh if abs(cand[r["id"]]["eps_in"]) >= 0.40))
        elif key == "N3":
            out["strata_of_the_earliest_deciding"] = dict(collections.Counter("%d:%d" % (cand[r["id"]]["p"], cand[r["id"]]["q"]) for r in first_d))
    # cost figures of the deciding orbits (orbit-only quantities)
    d_rows = [r for r, f in zip(rows, dec) if f]
    first = d_rows[:QUOTAS[key]["deciding"]] if kind == "test" else d_rows
    revs = [revolutions(recs[r["id"]]) for r in first]
    steps = [r["steps_per_period"] for r in first]
    out["cost_figures_of_the_earliest_deciding_orbits"] = {
        "n": len(first), "period_time_units": stat(recs[r["id"]]["period"] for r in first),
        "revolutions_per_period": stat(revs), "integration_steps_per_period": stat(steps),
        "turns_of_slower_rhythm_in_2000_periods": stat(min(r["scope"]["turns"]) for r in first),
        "n_with_fewer_than_40_turns": int(sum(1 for r in first if min(r["scope"]["turns"]) < 40.0)),
        "estimated_cpu_s_per_neighbour_run_of_2000_periods_at_the_median": (
            CPU_PER_STEP_PER_PERIOD * float(np.median(steps)) if steps else None)}
    u_rows = [r for r, f in zip(rows, uns) if f][:QUOTAS[key]["unstable"]]
    out["cost_figures_of_the_earliest_unstable_orbits"] = {
        "n": len(u_rows), "integration_steps_per_period": stat(r["steps_per_period"] for r in u_rows),
        "margin": stat(r["margin"] for r in u_rows)}
    out["closure_after_preparation_of_used"] = stat(r.get("closure_used") for r in rows if used(r))
    out["margin_of_linearly_stable_smallest"] = min((r["margin"] for r in rows if r.get("verdict") == "stable"), default=None)
    out["margin_of_linearly_unstable_closest_to_zero"] = max((r["margin"] for r in rows if r.get("verdict") == "unstable"), default=None)
    out["walk_end_for_both_quotas"] = walk_end if kind == "test" else None
    for name in ("build", "label"):
        f = F.LOGS / ("%s_%s_%s.json" % (name, key, kind))
        if f.exists():
            lg = json.loads(f.read_text())
            out["cpu_%s_seconds_last_run" % name] = lg.get("cpu_build_seconds_total", lg.get("cpu_blind_seconds_total"))
            out["%s_run_covered" % name] = lg.get("built_now", lg.get("labelled_now"))
    return out, rows, recs


def pilot_selection(key, rows, recs=None):
    """The pilot orbits by the rule of the design (section 3.4), read on the pilot list in list
    order (plain draw 0, edge draw 0, plain draw 1, ...): the first 8 deciding orbits from plain
    draws, the first 8 from edge draws, the first 2 linearly unstable orbits met; the walk stops at
    the earliest candidate at which all three groups are full."""
    take = {"plain": [], "edge": [], "unstable": []}
    order, hier = [], []
    walked = 0
    for r in rows:
        if all(len(take[k]) >= PILOT_QUOTAS[k] for k in take):
            break
        walked += 1
        if r["group"] == "unstable" and len(take["unstable"]) < PILOT_QUOTAS["unstable"]:
            take["unstable"].append(r["id"])
        elif deciding(key, r) and len(take[r["pilot_kind"]]) < PILOT_QUOTAS[r["pilot_kind"]]:
            take[r["pilot_kind"]].append(r["id"])
            order.append(r["id"])
        elif hier_in_scope(key, r) and len(hier) < PILOT_HIERARCHICAL_MAX:
            hier.append(r["id"])
    by_id = {r["id"]: r for r in rows}
    taken_all = take["plain"] + take["edge"] + take["unstable"] + hier

    def rev(i):
        if recs is None:
            return None
        b = (recs[i].get("given") or {}).get("build") or {}
        return b.get("revolutions_per_period")
    avail = {"plain": sum(1 for r in rows if deciding(key, r) and r["pilot_kind"] == "plain"),
             "edge": sum(1 for r in rows if deciding(key, r) and r["pilot_kind"] == "edge"),
             "unstable": sum(1 for r in rows if r["group"] == "unstable")}
    out = {"set": key, "rule": pilot_selection.__doc__.strip(), "quotas": PILOT_QUOTAS, "candidates_walked": walked,
           "n_candidates": len(rows), "taken": take, "full": {k: len(take[k]) >= PILOT_QUOTAS[k] for k in take},
           "deciding_orbits_taken_in_walk_order": order,
           "taken_closed_by_preparation": [i for i in taken_all if by_id[i].get("closed_by_preparation")],
           "walked_by_closure_state": dict(collections.Counter(r["closure_state"] for r in rows[:walked])),
           "horizon_reading_orbits": {"rule": "the %d in-scope pilot orbits taken earliest in walk order" % N_PILOT_HORIZON,
                                      "ids": order[:N_PILOT_HORIZON]},
           "available_in_list": avail,
           "long_enough_by_margin_1.5": {k: bool(avail[k] >= MARGIN * PILOT_QUOTAS[k]) for k in avail}}
    if key == "N1":
        out["gate_orbits_rule"] = "the first two in-scope pilot orbits of N1 in the pilot walk order"
        out["gate_orbits"] = [{"id": i, "pilot_kind": by_id[i]["pilot_kind"], "closure_state": by_id[i]["closure_state"],
                               "revolutions_per_period_as_stored_in_the_record": rev(i)} for i in order[:N_GATE]]
    if key == "N2":
        # measured as well and in no rule (PREPILOT_LOCK_ROUND4.md, section 8.1): a fourth group of `taken`, without a quota
        out["taken"] = dict(take, hierarchical_in_scope=hier)
        out["hierarchical_in_scope_met_before_the_stop"] = {"at_most": PILOT_HIERARCHICAL_MAX, "ids": hier}
    # what the list would have given at each shorter length (the lengthening rule of the README, section 5):
    # the smallest number of plain + edge draws at which the margin rule holds
    need = None
    for npairs in range(1, len(rows) // 2 + 1):
        sub = rows[:2 * npairs]
        a = {"plain": sum(1 for r in sub if deciding(key, r) and r["pilot_kind"] == "plain"),
             "edge": sum(1 for r in sub if deciding(key, r) and r["pilot_kind"] == "edge"),
             "unstable": sum(1 for r in sub if r["group"] == "unstable")}
        if all(a[k] >= MARGIN * PILOT_QUOTAS[k] for k in a):
            need = npairs
            break
    out["smallest_number_of_plain_and_edge_draws_that_meets_the_margin_rule"] = need
    return out


def main():
    print(F.BANNER)
    res, pil = {}, {}
    for key, kind in L.all_lists():
        if not (L.list_path(key, kind).exists() and labels_path(key, kind).exists()):
            print("missing: %s %s" % (key, kind))
            continue
        s, rows, recs = summarise(key, kind)
        res["%s_%s" % (key, kind)] = s
        if kind == "pilot":
            pil[key] = pilot_selection(key, rows, recs)
    F.write_json(F.OUT / "counts.json", {"status": F.BANNER, "margin_rule": MARGIN, "quotas": QUOTAS,
                                         "walk_of_the_first_lock": LOCK_WALK, "closure_bound": F.CLOSURE_MAX, "lists": res})
    F.write_json(F.OUT / "pilot_selection.json", {"status": F.BANNER, "sets": pil})
    lines = ["# Counts of the round-4 candidate lists (experiment 131)", "",
             "*" + F.BANNER + " Written by `counts.py`; every number is a count of labels and scope flags, or a figure "
             "of the orbit alone. The lengths of the test lists were set with counts of this kind in view "
             "(`SELECTION_NOT_BLIND.md`). Formed again on 27 December 2026 after `LOGBOOK.md` entry 26, decision 1: a record "
             "is used if it closes to 1e-12 after the frozen preparation.*", "",
             "Terms: *built* = the generator found a member; *closed as generated* = closure error of the stored record over "
             "the full period at most 1e-12; *closed by the preparation* = closure error of the stored record above 1e-12, "
             "and at most 1e-12 after the frozen preparation's own refinement; *closed after the preparation* = the sum of "
             "the two, the records that are used; *still not closed* = above 1e-12 after the frozen preparation: counted, "
             "no label, never measured; *linearly stable / unstable* = verdict of the frozen labeller A; *in scope* = the "
             "five conditions of `PROTOCOL_ROUND3.md` section 4 at 2,000 periods; *short horizon* = conditions 1 to 4 hold "
             "and the slower rhythm makes fewer than 20 turns; *deciding* = in scope (for N2: in scope and not hierarchical "
             "by `N2_HIERARCHY_RULE.md`); *walked* = number of candidates covered in draw order.", "",
             "## Closure before and after the frozen preparation, all eight lists", "",
             "| List | Candidates | Built | Closed as generated | Closed by the preparation | Closed after the preparation | Still not closed | Not built |",
             "|---|---|---|---|---|---|---|---|"]
    for key, kind in L.all_lists():
        s = res.get("%s_%s" % (key, kind))
        if s:
            lines.append("| %s %s | %d | %d | %d | %d | %d | %d | %d |" % (
                key, kind, s["n_candidates"], s["built"], s["closed_as_generated"], s["closed_by_preparation"],
                s["closed_after_preparation"], s["not_closed_after_preparation"], s["not_built"]))
    lines += ["", "## Test lists (labels of the records closed after the preparation)", "",
              "| Set | Candidates | Closed after the preparation | Still not closed | Not built | Linearly stable | In scope | Short horizon | Linearly stable, out of scope for another reason | Linearly unstable | Undecided | Deciding | In scope and hierarchical |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for key in L.SETS:
        s = res.get(key + "_test")
        if s:
            lines.append("| %s | %d | %d | %d | %d | %d | %d | %d | %d | %d | %d | %d | %s |" % (
                key, s["n_candidates"], s["closed_after_preparation"], s["not_closed_after_preparation"], s["not_built"],
                s["linearly_stable"], s["in_scope"],
                s["short_horizon"], s["stable_out_of_scope_other"], s["linearly_unstable"], s["undecided"], s["deciding"],
                s["in_scope_hierarchical"] if s["in_scope_hierarchical"] is not None else "-"))
    lines += ["", "## Quota check of the test lists (rule of the README: counted orbits at least 1.5 times the quota; 8 linearly unstable orbits for every set)", "",
              "| Set | Deciding quota | Deciding in list | Ratio | Long enough | Walked when the quota is full | Walked at 48 deciding | Linearly unstable quota | Linearly unstable in list | Ratio | Long enough | Walked when 8 linearly unstable are met | Linearly unstable met before the deciding quota is full |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for key in L.SETS:
        s = res.get(key + "_test")
        if s:
            q = s["quota"]
            lines.append("| %s | %d | %d | %.2f | %s | %s | %s | %d | %d | %.2f | %s | %s | %s |" % (
                key, q["deciding_quota"], q["deciding_in_list"], q["deciding_ratio_to_quota"],
                "yes" if q["deciding_long_enough"] else "NO", q["walked_when_deciding_quota_full"], q["walked_when_48_deciding"] or "-",
                q["unstable_quota"], q["unstable_in_list"], q["unstable_ratio_to_quota"],
                "yes" if q["unstable_long_enough"] else "NO", q["walked_when_unstable_quota_full"],
                q["unstable_met_before_deciding_quota_full"]))
    lines += ["", "## The walks under the quotas and search limits of the first pre-pilot lock (`PREPILOT_LOCK_ROUND4.md`, section 4)", "",
              "The walk takes an orbit into a group while the group is not full and stops at the earliest candidate at which "
              "every quota that is waited for is full; the linearly unstable quota is waited for only among the earliest "
              "candidates up to its search limit. The positions hold if stage 1 after the freeze gives the labels stored now.", "",
              "| Set | Deciding quota | Linearly unstable: quota; search limit | Candidate at which the deciding quota is full | Candidate at which the linearly unstable quota is full | Candidate at which the walk stops | Deciding taken | Linearly unstable taken (met before the stop) | In scope and hierarchical taken (met before the stop) | Deciding taken that were closed by the preparation | Walked: still not closed; not built |",
              "|---|---|---|---|---|---|---|---|---|---|---|"]
    for key in L.SETS:
        s = res.get(key + "_test")
        if s:
            w = s["walk_of_the_first_lock"]
            q = w["quotas"]
            lines.append("| %s | %d | %d; %d | %s | %s | %s | %d | %d (%d) | %s | %d | %d; %d |" % (
                key, q["deciding"], q["unstable"], q["unstable_limit"],
                w["candidate_at_which_the_deciding_quota_is_full"] or "not reached",
                w["candidate_at_which_the_unstable_quota_is_full"] or "not reached",
                w["candidate_at_which_the_walk_stops"] or "the list ends first",
                w["deciding_taken"], w["unstable_taken"], w["unstable_met_before_the_walk_stops"],
                ("%d (%d)" % (w["hierarchical_in_scope_taken"], w["hierarchical_in_scope_met_before_the_walk_stops"])) if key == "N2" else "-",
                w["deciding_taken_closed_by_preparation"],
                w["walked_by_closure_state"].get("not_closed_after_preparation", 0), w["walked_by_closure_state"].get("not_built", 0)))
    for key in ("N1", "N3"):
        s = res.get(key + "_test")
        if s:
            w = s["walk_of_the_first_lock_with_deciding_quota_48"]
            lines += ["", "With the deciding quota of %s cut to 48 the walk stops at candidate %s (48th deciding orbit at candidate %s)." % (
                key, w["candidate_at_which_the_walk_stops"], w["candidate_at_which_the_deciding_quota_is_full"])]
    for name, title in (("N1_test", "Set N1, test list"), ("N1_pilot", "Set N1, pilot list")):
        s = res.get(name)
        if not s:
            continue
        t = s["closure_table"]
        lines += ["", "## %s: closure before and after the frozen preparation, by band of c and by period" % title, "",
                  "| Band | Built | Closed as generated | Closed by the preparation | Closed after the preparation | Still not closed |",
                  "|---|---|---|---|---|---|"]
        for band, v in [("all built candidates", t["all"])] + list(t["by_c"].items()) + list(t["by_period"].items()):
            lines.append("| %s | %d | %d | %d | %d | %d |" % (band, v["built"], v["closed_as_generated"], v["closed_by_preparation"],
                                                             v["closed_after_preparation"], v["not_closed_after_preparation"]))
        if name == "N1_test":
            t = s["closure_table_of_the_candidates_walked_by_the_first_lock"]
            v = t["all"]
            lines += ["", "Among the %d candidates that the walk of the first lock covers: %d built, %d closed as generated, %d closed "
                      "by the preparation, %d still not closed." % (s["walk_of_the_first_lock"]["candidates_walked"], v["built"],
                                                                    v["closed_as_generated"], v["closed_by_preparation"],
                                                                    v["not_closed_after_preparation"])]
    lines += ["", "## Cost figures of the earliest deciding orbits of each test list (the orbit alone)", "",
              "| Set | Orbits | Period in revolutions of the fastest pair: median (range) | Integration steps per period: median (range) | Turns of the slower rhythm in 2,000 periods: median (smallest) | Orbits with fewer than 40 turns | Estimated CPU s per neighbour run of 2,000 periods at the median (0.0224 s per step per period; the scout's estimate, not measured) |",
              "|---|---|---|---|---|---|---|"]
    for key in L.SETS:
        s = res.get(key + "_test")
        if s and s["cost_figures_of_the_earliest_deciding_orbits"]["n"]:
            c = s["cost_figures_of_the_earliest_deciding_orbits"]
            rv, st, tu = c["revolutions_per_period"], c["integration_steps_per_period"], c["turns_of_slower_rhythm_in_2000_periods"]
            lines.append("| %s | %d | %.1f (%.1f to %.1f) | %.0f (%.0f to %.0f) | %.0f (%.1f) | %d | %.1f |" % (
                key, c["n"], rv["median"], rv["min"], rv["max"], st["median"], st["min"], st["max"], tu["median"], tu["min"],
                c["n_with_fewer_than_40_turns"], c["estimated_cpu_s_per_neighbour_run_of_2000_periods_at_the_median"]))
    lines += ["", "## Pilot lists", "",
              "| Set | Candidates (plain and edge) | Closed after the preparation | Still not closed | Not built | Linearly stable | In scope | Linearly unstable | Deciding, plain draws | Deciding, edge draws | Walked for 8 + 8 + 2 | All three groups full |",
              "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for key in ("N1", "N2", "N3"):
        s = res.get(key + "_pilot")
        if s:
            p = pil[key]
            lines.append("| %s | %d | %d | %d | %d | %d | %d | %d | %d | %d | %d | %s |" % (
                key, s["n_candidates"], s["closed_after_preparation"], s["not_closed_after_preparation"], s["not_built"],
                s["linearly_stable"], s["in_scope"],
                s["linearly_unstable"], p["available_in_list"]["plain"], p["available_in_list"]["edge"], p["candidates_walked"],
                "yes" if all(p["full"].values()) else "NO: " + ", ".join(k for k, v in p["full"].items() if not v)))
    lines += ["", "## The pilot orbits by rule (`pilot_selection.json`)", ""]
    for key in ("N1", "N2", "N3"):
        if key not in pil:
            continue
        p = pil[key]
        cp = set(p["taken_closed_by_preparation"])
        mark = lambda ids: ", ".join("`%s`%s" % (i, " (closed by the preparation)" if i in cp else "") for i in ids) or "none"  # noqa: E731
        lines.append("- **%s** (walk stops after %d candidates). Plain draws: %s. Edge draws: %s. Linearly unstable: %s.%s%s" % (
            key, p["candidates_walked"], mark(p["taken"]["plain"]), mark(p["taken"]["edge"]), mark(p["taken"]["unstable"]),
            (" In scope and hierarchical, met before the stop: %s." % mark(p["hierarchical_in_scope_met_before_the_stop"]["ids"])) if key == "N2" else "",
            (" Gate orbits (the first two in-scope pilot orbits in walk order): %s." % ", ".join(
                "`%s` (%s draw, %s, %.2f revolutions per period)" % (
                    g["id"], g["pilot_kind"], g["closure_state"].replace("_", " "), g["revolutions_per_period_as_stored_in_the_record"])
                for g in p["gate_orbits"])) if key == "N1" else ""))
        lines.append("  Smallest pilot list that meets the margin rule of the README (12 deciding plain, 12 deciding edge, 3 linearly "
                     "unstable): %s plain and as many edge draws; the list holds %d and %d." % (
                         p["smallest_number_of_plain_and_edge_draws_that_meets_the_margin_rule"] or "more than the list has;",
                         p["n_candidates"] // 2, p["n_candidates"] // 2))
    if "N3_test" in res:
        lines += ["", "## Set N3 by resonance (test list)", "", "| Resonance | Candidates | Closed after the preparation | In scope | Linearly unstable |", "|---|---|---|---|---|"]
        for k, v in res["N3_test"]["by_resonance"].items():
            lines.append("| %s | %d | %d | %d | %d |" % (k, v["candidates"], v["closed_after_preparation"], v["in_scope"], v["unstable"]))
    if "N2_test" in res:
        s = res["N2_test"]
        lines += ["", "## Set N2, the hierarchy flag (test list)", "",
                  "Candidates closed after the preparation and flagged hierarchical: %d. In scope and hierarchical: %d. Linearly "
                  "unstable and hierarchical: %d of %d linearly unstable. In-scope candidates within 0.05 of "
                  "the threshold h = 1: %d. Candidates on which the stricter reading of the design text (the heavy body "
                  "farther than the largest separation of the light pair) gives another flag: %d. In-scope candidates whose light "
                  "pair revolves (turning number other than 0 in the rotating frame): %d." % (
                      s["hierarchical_all_closed"], s["in_scope_hierarchical"], s["linearly_unstable_hierarchical"], s["linearly_unstable"],
                      s["near_threshold_in_scope"], s["strict_reading_differs"], s["in_scope_light_pair_revolves"])]
    F.write_text(F.OUT / "COUNTS.md", "\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
