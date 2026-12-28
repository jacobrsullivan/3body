#!/usr/bin/env python3
"""Independent recomputation, part b1 (measured radii and bar statistics), round 3.

Written from the text of PROTOCOL_ROUND3.md alone (sections 2, 3.5, 3.6, 4, 5.2-5.4,
6.7, 7.2, 7.3, 7.6, 7.7, 7.8, 7.10, 11 and Appendix A). It imports no module of the
campaign: standard library and numpy only. It reads, and never writes, these files
of a finished test run:

    <root>/results/110_round3_test/test_run/<set>/neighbours.jsonl
    <root>/results/110_round3_test/test_run/<set>/neighbours_long.jsonl   (D and U)
    <root>/results/110_round3_test/test_run/<set>/predictions.csv

and writes its own tables into --out (one folder per pass).

Usage:
    python -B recompute_b1.py --root <campaign folder> --out <folder> [--reading first|...]

Every place where the protocol text left me a choice is marked "READING n" below and
listed in the REPORT.
"""
import argparse
import csv
import hashlib
import json
import math
import os
import sys
from fractions import Fraction

import numpy as np

# --------------------------------------------------------------------------------------
# Registered numbers, typed in from Appendix A of the protocol (not read from the config).
# --------------------------------------------------------------------------------------
LADDER = {
    "A": [1e-05, 3e-05, 0.0001, 0.0003, 0.001, 0.003, 0.01, 0.03, 0.1],
    "D": [0.01, 0.018, 0.03, 0.056, 0.1, 0.178, 0.3, 0.56],
    "C2": [1e-05, 3e-05, 0.0001, 0.0003, 0.001, 0.003, 0.01, 0.03, 0.1],
    "L": [1e-05, 1.78e-05, 3.16e-05, 5.62e-05, 0.0001, 0.000178, 0.000316, 0.000562,
          0.001, 0.00178, 0.00316, 0.00562, 0.01, 0.0178, 0.0316, 0.0562, 0.1],
    "H": [1e-05, 3.16e-05, 0.0001, 0.000316, 0.001, 0.00178, 0.00316, 0.00562, 0.01,
          0.0178, 0.0316, 0.0422, 0.0562, 0.075, 0.1, 0.133, 0.178, 0.237, 0.316, 0.422,
          0.562, 1],
    "U": [1e-05, 3.16e-05, 0.0001, 0.000316, 0.001, 0.00178, 0.00316, 0.00422, 0.00562,
          0.0075, 0.01, 0.0133, 0.0178, 0.0237, 0.0316, 0.0422, 0.0562, 0.075, 0.1,
          0.133, 0.178, 0.237, 0.316, 0.422, 0.562],
}
SETS = ["U", "A", "D", "C2", "L", "H"]
N_PER_RUNG = 32
HORIZON = 2000
HORIZON_LONG = 8000
MEGNO_MAX = 3.0
ENERGY_MAX = 1e-9
C_LINEAR = 3.0
G_GROWTH = 3.0
LEVEL = 0.5
CENSOR = 3.0
NEAR = 0.5
NEAR_SLACK = 1e-12

# bars: name -> (set, statistic, relation, threshold as an exact fraction)
BARS = {
    "A1": ("A", "diff_P_C0", ">=", Fraction(1, 10)),
    "A2": ("A", "abs_median_x_P", "<=", Fraction(1, 10)),
    "A3": ("A", "ba_ref_P", ">=", Fraction(88, 100)),
    "D1": ("D", "abs_median_x_P", "<=", Fraction(15, 100)),
    "D2": ("D", "half_width_x_P", "<=", Fraction(14, 100)),
    "D3": ("D", "ratio_half_width_x_P_to_radii", "<=", Fraction(8, 10)),
    "C2-1": ("C2", "abs_median_x_P", "<=", Fraction(2, 10)),
    "C2-2": ("C2", "diff_P_C0", ">=", Fraction(3, 100)),
    "L1": ("L", "abs_median_x_P", "<=", Fraction(2, 10)),
    "L2": ("L", "diff_P_C0", ">=", Fraction(3, 100)),
    "H1": ("H", "abs_median_x_P", "<=", Fraction(25, 100)),
    "U1": ("U", "abs_median_x_P", "<=", Fraction(3, 10)),
    "U2": ("U", "diff_P_C0", ">=", Fraction(3, 100)),
}
X_BARS = {"A2", "D1", "D2", "D3", "C2-1", "L1", "H1", "U1"}
MIN_SCORED = {"A": 90, "D": 64, "C2": 64, "L": 40, "H": 40, "U": 40}
MIN_CLASS = {"A": 20, "D": 20, "C2": 20, "L": 15, "H": 15, "U": 15}
REF_DISTANCE = {"A": 0.001, "D": 0.1, "C2": 0.003, "L": 0.00316, "H": 0.133}
MAX_CENSORED = Fraction(1, 3)
MAX_TECH = Fraction(1, 10)
MAX_NO_FINITE_P = Fraction(5, 100)
U_MIN_INSIDE = 30
U_MIN_SPREAD = 0.5
U_TOP_SHARE = 0.1
U_TOP_FRACTION = Fraction(1, 10)
U_SECOND_ORBITS = 12
U_SECOND_MIN_SCORED = 8
U_SECOND_MAX_CHANGE = 0.1
D_HORIZON_MIN_SCORED = 20
KNOWN_STATUS = {"completed", "close", "escape", "step_limit", "steps", "step"}


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def fnum(text):
    """A cell of predictions.csv as a float; empty -> nan."""
    if text is None:
        return float("nan")
    t = text.strip()
    if t == "":
        return float("nan")
    return float(t)


def read_predictions(path):
    with open(path, newline="") as f:
        rows = list(csv.DictReader(f))
    out = []
    for r in rows:
        out.append({
            "orbit": r["orbit_id"],
            "group": r["group"],
            "in_scope": r["in_scope"].strip() == "1",
            "linearly_stable": r["linearly_stable"].strip() == "1",
            "P": fnum(r["P"]),
            "P_abstains": r["P_abstains"].strip() == "1",
            "P_infinite": r["P_infinite"].strip() == "1",
            "mu": fnum(r.get("mu")),
            "second_measurement": r.get("second_measurement", "").strip() == "1",
            "C3": fnum(r.get("C3")),
        })
    return out


# --------------------------------------------------------------------------------------
# Label v2 (section 5.2), from one raw record
# --------------------------------------------------------------------------------------
def label_v2(rec, horizon):
    """Returns (regular: bool, reason: str, technical: bool).

    READING 1. "reaches N periods without close approach, escape or step limit" is read
    from the record as horizons[N].alive == True.
    READING 2. The energy error, the MEGNO and the excursion "over the N periods" are the
    entries of horizons[N] (not the top-level values of the run's end).
    READING 3. The linear excursion is the stored value linear[N].excursion. The records
    hold it only where conditions 1 to 3 are met, which is where "the label needs" it
    (section 7.7); a record that meets 1 to 3 and has none is a technical label.
    """
    key = str(horizon)
    status = rec.get("status")
    if status == "error" or status not in KNOWN_STATUS:
        return False, "status_" + str(status), True
    hz = (rec.get("horizons") or {}).get(key)
    if hz is None:
        return False, "no_horizon_entry", True
    if hz.get("alive") is not True:
        return False, "not_alive", False
    e = hz.get("energy_err")
    if e is None or not math.isfinite(e) or not (e <= ENERGY_MAX):
        return False, "energy", False
    m = hz.get("megno")
    if m is None or not math.isfinite(m) or not (m <= MEGNO_MAX):
        return False, "megno", False
    lin = (rec.get("linear") or {}).get(key)
    if lin is None or lin.get("excursion") is None:
        return False, "no_linear_excursion", True
    exc = hz.get("excursion")
    le = lin["excursion"]
    if exc is None or not math.isfinite(exc) or not math.isfinite(le):
        return False, "excursion_not_finite", True
    if exc <= C_LINEAR * le:
        return True, "regular", False
    return False, "not_near", False


def expected_span(mu, horizon):
    """P* of section 5.2: N if mu^N <= 3, otherwise floor(ln 3 / ln mu), at least 1."""
    if not math.isfinite(mu) or mu <= 1.0:
        return horizon
    if horizon * math.log(mu) <= math.log(G_GROWTH):
        return horizon
    return max(1, int(math.floor(math.log(G_GROWTH) / math.log(mu))))


def read_neighbours(path, horizons, mu_of):
    """orbit -> rung index -> k -> {horizon: (regular, reason, technical)}; plus counters."""
    table = {}
    stats = {"records": 0, "duplicates": 0, "status": {}, "technical_label": {},
             "reason": {}, "span_checked": 0, "span_differs": 0, "rho_mismatch": 0}
    for h in horizons:
        stats["technical_label"][str(h)] = 0
        stats["reason"][str(h)] = {}
    rho_seen = {}
    with open(path) as f:
        for line in f:
            if not line.strip():
                continue
            rec = json.loads(line)
            stats["records"] += 1
            stats["status"][rec["status"]] = stats["status"].get(rec["status"], 0) + 1
            orb, ri, k = rec["orbit"], int(rec["rho_index"]), int(rec["k"])
            rho_seen.setdefault(ri, set()).add(rec["rho"])
            cell = table.setdefault(orb, {}).setdefault(ri, {})
            if k in cell:
                stats["duplicates"] += 1
            res = {}
            for h in horizons:
                reg, why, tech = label_v2(rec, h)
                res[h] = (reg, why, tech)
                rs = stats["reason"][str(h)]
                rs[why] = rs.get(why, 0) + 1
                if tech:
                    stats["technical_label"][str(h)] += 1
                lin = (rec.get("linear") or {}).get(str(h))
                if lin is not None and orb in mu_of:
                    stats["span_checked"] += 1
                    if int(lin.get("span", -1)) != expected_span(mu_of[orb], h):
                        stats["span_differs"] += 1
            cell[k] = res
    stats["rho_by_index"] = {str(i): sorted(v) for i, v in sorted(rho_seen.items())}
    return table, stats


# --------------------------------------------------------------------------------------
# Share (5.3) and measured radius (5.4)
# --------------------------------------------------------------------------------------
def shares_of(orbit_cells, rung_indices, horizon):
    """Per rung: (n records, n regular, n technical). Share only if every rung is complete."""
    out = []
    for ri in rung_indices:
        cell = orbit_cells.get(ri, {})
        ks = [k for k in cell if 0 <= k < N_PER_RUNG]
        nreg = sum(1 for k in ks if cell[k][horizon][0])
        ntech = sum(1 for k in ks if cell[k][horizon][2])
        out.append((len(ks), nreg, ntech))
    return out


def rho50_of(rungs, shares):
    """Lowest downward crossing of 1/2 (section 5.4). Returns (rho_50, code)."""
    if shares[0] < LEVEL:
        return rungs[0] / CENSOR, -1
    for i in range(len(rungs) - 1):
        a, b = rungs[i], rungs[i + 1]
        sa, sb = shares[i], shares[i + 1]
        if sa >= LEVEL and sb < LEVEL:
            t = (sa - LEVEL) / (sa - sb)
            return a * (b / a) ** t, 0
    return rungs[-1] * CENSOR, 1


def pct(values, q):
    return float(np.percentile(np.asarray(values, dtype=float), q))


def half_width(values):
    return 0.5 * (pct(values, 84) - pct(values, 16))


def near_rungs(rungs, rho50):
    return [j for j, r in enumerate(rungs)
            if abs(math.log10(r / rho50)) <= NEAR + NEAR_SLACK]


def cuts_of(rungs):
    c = [rungs[0] / 2.0]
    for i in range(len(rungs) - 1):
        c.append(math.sqrt(rungs[i] * rungs[i + 1]))
    c.append(2.0 * rungs[-1])
    return c


def decide(value, rel, bar):
    """Decision in double precision, as section 7.3 says for bars that are not quotients."""
    if value is None or (isinstance(value, float) and not math.isfinite(value)):
        return False
    b = float(bar)
    return value >= b if rel == ">=" else value <= b


def balanced_accuracy(pairs):
    """pairs: list of (measured_yes, predicted_yes)."""
    tp = sum(1 for m, p in pairs if m and p)
    fn = sum(1 for m, p in pairs if m and not p)
    tn = sum(1 for m, p in pairs if (not m) and (not p))
    fp = sum(1 for m, p in pairs if (not m) and p)
    sens = tp / (tp + fn) if (tp + fn) else None
    spec = tn / (tn + fp) if (tn + fp) else None
    ba = None if (sens is None or spec is None) else 0.5 * (sens + spec)
    return {"tp": tp, "fn": fn, "tn": tn, "fp": fp, "sensitivity": sens,
            "specificity": spec, "balanced_accuracy": ba}


# --------------------------------------------------------------------------------------
# One set
# --------------------------------------------------------------------------------------
def analyse_set(name, root, out):
    run = os.path.join(root, "results", "110_round3_test", "test_run", name)
    rungs = LADDER[name]
    nr = len(rungs)
    pred_path = os.path.join(run, "predictions.csv")
    nb_path = os.path.join(run, "neighbours.jsonl")
    preds = read_predictions(pred_path)
    mu_of = {p["orbit"]: p["mu"] for p in preds}
    table, nstats = read_neighbours(nb_path, [HORIZON], mu_of)

    res = {"set": name, "files": {
        "predictions.csv": sha256_of(pred_path), "neighbours.jsonl": sha256_of(nb_path)},
        "ladder": rungs, "neighbour_file": nstats}

    # ladder check against the records
    for i, r in enumerate(rungs):
        seen = nstats["rho_by_index"].get(str(i), [])
        if seen != [r]:
            nstats["rho_mismatch"] += 1

    orbits = []
    curve_rows = []
    for p in preds:
        cells = table.get(p["orbit"], {})
        per = shares_of(cells, range(nr), HORIZON)
        n_rec = sum(x[0] for x in per)
        # READING 4 (section 7.7): technical failure = any rung with fewer than 32 results,
        # or any neighbour with a technical label (error status, or the linear excursion
        # missing where the label needs it).
        tech = any(x[0] != N_PER_RUNG for x in per) or any(x[2] > 0 for x in per)
        o = dict(p)
        o["n_records"] = n_rec
        o["technical_failure"] = tech
        o["n_regular"] = [x[1] for x in per]
        if tech:
            o["share"] = None
            o["rho50"], o["code"] = float("nan"), None
        else:
            sh = [x[1] / N_PER_RUNG for x in per]
            o["share"] = sh
            o["rho50"], o["code"] = rho50_of(rungs, sh)
        for j in range(nr):
            curve_rows.append([name, p["orbit"], p["group"], j, repr(rungs[j]), per[j][0],
                               per[j][1], "" if tech else repr(per[j][1] / N_PER_RUNG)])
        orbits.append(o)
    extra = sorted(set(table) - {p["orbit"] for p in preds})
    res["orbits_in_records_not_in_predictions"] = extra

    scope_all = [o for o in orbits if o["in_scope"]]
    scored = [o for o in scope_all if not o["technical_failure"]]
    controls = [o for o in orbits if o["group"] == "linearly_unstable"
                and not o["technical_failure"]]
    n = len(scored)
    res["counts"] = {
        "orbits_in_predictions": len(preds),
        "orbits_with_records": len(table),
        "groups": {g: sum(1 for o in orbits if o["group"] == g)
                   for g in sorted({o["group"] for o in orbits})},
        "in_scope": len(scope_all),
        "in_scope_scored": n,
        "in_scope_technical_failure": len(scope_all) - n,
        "technical_failure_any_group": sum(1 for o in orbits if o["technical_failure"]),
        "negative_controls_measured": len(controls),
        "neighbours_read": nstats["records"],
        "neighbours_expected": len(preds) * nr * N_PER_RUNG,
        "neighbours_with_technical_label": nstats["technical_label"][str(HORIZON)],
    }

    # ---- near pairs and the share of near pairs right (7.2 a) ----
    for o in scored:
        o["near"] = near_rungs(rungs, o["rho50"])
        o["measured_yes"] = [s >= LEVEL for s in o["share"]]
        finite_p = (not o["P_abstains"]) and math.isfinite(o["P"])
        o["P_finite"] = finite_p and o["P"] > 0
        # rule of 3.5 with P: "regular" when rung <= P; infinite P: yes at every rung;
        # abstention: wrong on every near pair (7.7)
        if o["P_abstains"] or math.isnan(o["P"]):
            o["right_P"] = 0
        else:
            o["right_P"] = sum(1 for j in o["near"]
                               if (rungs[j] <= o["P"]) == o["measured_yes"][j])
    n_near = sum(len(o["near"]) for o in scored)
    right_P = sum(o["right_P"] for o in scored)
    cuts = cuts_of(rungs)
    right_by_cut = []
    for c in cuts:
        right_by_cut.append(sum(1 for o in scored for j in o["near"]
                                if (rungs[j] <= c) == o["measured_yes"][j]))
    best = max(right_by_cut) if right_by_cut else 0
    i_best = right_by_cut.index(best) if right_by_cut else None  # smallest cut on a tie
    right_C0 = best
    st = {}
    st["near_pairs"] = n_near
    st["near_pairs_right_P"] = right_P
    st["near_pairs_right_C0"] = right_C0
    st["C0_cut"] = cuts[i_best] if i_best is not None else None
    st["C0_cut_index"] = i_best
    st["near_right_by_cut"] = right_by_cut
    st["share_near_right_P"] = right_P / n_near if n_near else None
    st["share_near_right_C0"] = right_C0 / n_near if n_near else None
    st["diff_P_C0"] = (right_P - right_C0) / n_near if n_near else None
    diff_exact = Fraction(right_P - right_C0, n_near) if n_near else None
    per_orbit = [o["right_P"] / len(o["near"]) for o in scored if o["near"]]
    st["share_near_right_P_orbit_weighted"] = float(np.mean(per_orbit)) if per_orbit else None
    st["near_pairs_per_orbit_min_max"] = [min(len(o["near"]) for o in scored),
                                          max(len(o["near"]) for o in scored)] if scored else None

    # ---- x (7.2 b) ----
    xo = [o for o in scored if o["code"] == 0 and o["P_finite"] and math.isfinite(o["P"])]
    for o in scored:
        o["x"] = (math.log10(o["rho50"] / o["P"])
                  if (o["code"] == 0 and o["P_finite"] and math.isfinite(o["P"])) else None)
    xs = [o["x"] for o in xo]
    lr = [math.log10(o["rho50"]) for o in xo]
    st["n_x"] = len(xs)
    if xs:
        st["median_x_P"] = pct(xs, 50)
        st["abs_median_x_P"] = abs(st["median_x_P"])
        st["x16_P"], st["x84_P"] = pct(xs, 16), pct(xs, 84)
        st["half_width_x_P"] = half_width(xs)
        st["half_width_log10_rho50_same_orbits"] = half_width(lr)
        hw_r = st["half_width_log10_rho50_same_orbits"]
        all_equal = (max(lr) == min(lr))
        st["ratio_half_width_x_P_to_radii"] = (None if (all_equal or hw_r == 0)
                                                 else st["half_width_x_P"] / hw_r)
    else:
        for k in ("median_x_P", "abs_median_x_P", "x16_P", "x84_P", "half_width_x_P",
                  "half_width_log10_rho50_same_orbits", "ratio_half_width_x_P_to_radii"):
            st[k] = None
    # median x with censored radii at their coded values (reported, no bar)
    xc = [math.log10(o["rho50"] / o["P"]) for o in scored
          if o["P_finite"] and math.isfinite(o["P"])]
    st["median_x_P_with_coded_radii"] = pct(xc, 50) if xc else None

    # ---- spread of the radii (7.3): in-scope orbits with a radius inside the ladder ----
    inside = [o for o in scored if o["code"] == 0]
    lr_in = [math.log10(o["rho50"]) for o in inside]
    st["n_inside_ladder"] = len(inside)
    st["n_censored_below"] = sum(1 for o in scored if o["code"] == -1)
    st["n_censored_above"] = sum(1 for o in scored if o["code"] == 1)
    st["spread_log10_rho50"] = (pct(lr_in, 84) - pct(lr_in, 16)) if lr_in else None
    st["median_rho50_inside_ladder"] = pct([o["rho50"] for o in inside], 50) if inside else None

    # ---- orbit-level outcome at the reference distance (7.2 c) ----
    if name in REF_DISTANCE:
        ref = REF_DISTANCE[name]
        logs = [abs(math.log10(r / ref)) for r in rungs]
        jref = logs.index(min(logs))
        is_rung = any(r == ref for r in rungs)

        def pred_yes(o, measured):
            if not o["linearly_stable"]:
                return False
            if o["P_abstains"] or math.isnan(o["P"]):
                return not measured  # abstention counts as wrong (7.7)
            # READING 5: "distance <= predicted radius" uses the registered reference
            # distance (equal to the rung when the distance is a rung).
            return ref <= o["P"]
        pin = [(o["measured_yes"][jref], pred_yes(o, o["measured_yes"][jref])) for o in scored]
        pct_ = []
        for o in controls:
            m = o["share"][jref] >= LEVEL
            pct_.append((m, False))
        ol = {"reference_distance": ref, "rung_index": jref, "rung": rungs[jref],
              "reference_distance_is_a_rung": is_rung,
              "with_negative_controls": balanced_accuracy(pin + pct_),
              "in_scope_only": balanced_accuracy(pin),
              "in_scope_measured_yes": sum(1 for m, _ in pin if m),
              "in_scope_measured_no": sum(1 for m, _ in pin if not m),
              "controls_measured_yes": sum(1 for m, _ in pct_ if m),
              "controls_measured_no": sum(1 for m, _ in pct_ if not m)}
        st["orbit_level"] = ol
        st["ba_ref_P"] = ol["with_negative_controls"]["balanced_accuracy"]
        st["ba_ref_P_in_scope_only"] = ol["in_scope_only"]["balanced_accuracy"]
    else:
        st["orbit_level"] = None
        st["ba_ref_P"] = None

    # ---- negative controls: pairs with share >= 1/2 (reported) ----
    st["negative_control_pairs_share_at_least_half"] = sum(
        1 for o in controls for s in o["share"] if s >= LEVEL)

    res["statistics"] = st

    # ---- conditions of section 7.6 and the 5 % rule of 7.7 ----
    n_all = len(scope_all)
    n_cens = st["n_censored_below"] + st["n_censored_above"]
    n_tech = n_all - n
    n_no_finite = sum(1 for o in scored if not (o["P_finite"] and math.isfinite(o["P"]))
                      and not o["P_infinite"])
    n_abstain = sum(1 for o in scored if o["P_abstains"] or math.isnan(o["P"]))
    # READING 6: an infinite P is "no finite radius" for the 5 % rule (the text says "no
    # finite radius"); listed separately so that either reading can be read off.
    n_infinite = sum(1 for o in scored if o["P_infinite"] or math.isinf(o["P"]))
    n_no_finite_total = n_abstain + n_infinite
    top = sum(1 for o in scored if o["share"][-1] > U_TOP_SHARE)
    cond = {
        "in_scope_scored": n, "minimum": MIN_SCORED[name],
        "too_few_scored": n < MIN_SCORED[name],
        "censored": n_cens,
        "censored_fraction": (n_cens / n) if n else None,
        # READING 7: the fraction of radii outside the ladder is taken over the scored
        # in-scope orbits (those that have a radius).
        "too_many_censored": (Fraction(n_cens, n) > MAX_CENSORED) if n else None,
        "technical_failures": n_tech,
        "technical_fraction": (n_tech / n_all) if n_all else None,
        # READING 8: the fraction of technical failures is taken over all in-scope orbits.
        "too_many_technical": (Fraction(n_tech, n_all) > MAX_TECH) if n_all else None,
        "inside_ladder": len(inside),
        "top_rung": rungs[-1],
        "share_above_0.1_at_top_rung": top,
        "share_above_0.1_at_top_rung_fraction": (top / n) if n else None,
        "P_abstains_scored": n_abstain, "P_infinite_scored": n_infinite,
        "no_finite_P_fraction": (n_no_finite_total / n) if n else None,
        "x_bars_void_by_5_percent_rule": (Fraction(n_no_finite_total, n) > MAX_NO_FINITE_P) if n else None,
    }
    if name == "U":
        cond["U_too_few_inside_ladder"] = len(inside) < U_MIN_INSIDE
        cond["U_too_many_top_rung"] = (Fraction(top, n) > U_TOP_FRACTION) if n else None
    else:
        cond["U_too_few_inside_ladder"] = "not registered for this set (value: %s)" % (len(inside) < U_MIN_INSIDE)
        cond["U_too_many_top_rung"] = "not registered for this set (value: %s)" % ((Fraction(top, n) > U_TOP_FRACTION) if n else None)
    res["conditions_7_6"] = cond

    # ---- secondary measurements at 8,000 periods (7.8) ----
    sec = None
    if name in ("D", "U"):
        long_path = os.path.join(run, "neighbours_long.jsonl")
        res["files"]["neighbours_long.jsonl"] = sha256_of(long_path)
        hz = [4000, 8000] if name == "D" else [2000, 4000, 8000]
        ltable, lstats = read_neighbours(long_path, hz, mu_of)
        res["neighbour_long_file"] = lstats
        res["counts"]["neighbours_long_read"] = lstats["records"]
        res["counts"]["neighbours_long_with_technical_label"] = lstats["technical_label"]
        if name == "D":
            sec = secondary_D(orbits, scored, ltable, rungs, st)
        else:
            sec = secondary_U(orbits, scored, ltable, rungs)
        res["secondary_7_8"] = sec
    if name == "U":
        cond["U_second_measurement_passed"] = sec["passed"]
        cond["U_second_measurement_not_passed_or_missing"] = not sec["passed"]

    # ---- bars and verdicts (7.3, 7.6, 7.7, 7.10) ----
    bars = {}
    for b, (s, stat, rel, thr) in BARS.items():
        if s != name:
            continue
        v = st.get(stat)
        if stat == "diff_P_C0":
            met = (diff_exact is not None) and (diff_exact >= thr)   # one quotient of whole numbers
            met_double = decide(v, rel, thr)
        else:
            met = decide(v, rel, thr)
            met_double = met
        note = []
        if b in X_BARS and cond["x_bars_void_by_5_percent_rule"]:
            met = False
            note.append("5 % rule: counts as not met")
        if b == "D3" and v is None:
            met = False
            note.append("ratio has no value: counts as not met")
        if b == "U2":
            sp = st["spread_log10_rho50"]
            testable = (sp is not None) and (sp >= U_MIN_SPREAD)
            bars_extra = {"spread": sp, "spread_at_least_0.5": testable,
                          "diff_condition_met": met}
            met = met and testable
        else:
            bars_extra = {}
        d = {"statistic": stat, "value": v, "relation": rel, "bar": float(thr),
             "met": bool(met), "met_in_double_precision": bool(met_double),
             "distance_to_bar": (None if v is None else v - float(thr)),
             "within_1e-9_of_bar": (None if v is None else abs(v - float(thr)) <= 1e-9),
             "notes": note}
        d.update(bars_extra)
        if stat == "diff_P_C0":
            d["exact_fraction"] = (None if diff_exact is None else
                                   "%d/%d" % (diff_exact.numerator, diff_exact.denominator))
        bars[b] = d
    res["bars"] = bars

    reasons = []
    if cond["too_few_scored"]:
        reasons.append("fewer than %d in-scope orbits scored" % MIN_SCORED[name])
    if cond["too_many_censored"]:
        reasons.append("more than 1/3 of the in-scope radii outside the ladder")
    if cond["too_many_technical"]:
        reasons.append("more than 10 % technical failures")
    if name == "U":
        if cond["U_too_few_inside_ladder"]:
            reasons.append("fewer than 30 radii inside the ladder")
        if cond["U_too_many_top_rung"]:
            reasons.append("share above 0.1 at the top rung for more than 10 % of the in-scope orbits")
        if cond["U_second_measurement_not_passed_or_missing"]:
            reasons.append("second measurement at 8,000 periods not passed")
    uninformative = bool(reasons)
    verd = {"uninformative_reasons": reasons}
    if name == "A":
        set_bars = ["A1", "A2"]
    else:
        set_bars = [b for b in bars]
    if uninformative:
        verd["set"] = "uninformative"
    elif name == "U":
        if bars["U1"]["met"] and bars["U2"]["met"]:
            verd["set"] = "met"
        elif bars["U1"]["met"]:
            verd["set"] = "level only"
        else:
            verd["set"] = "not met"
    else:
        verd["set"] = "met" if all(bars[b]["met"] for b in set_bars) else "not met"
    # what the bars alone would give, whatever section 7.6 says (information only)
    if name == "U":
        verd["bars_alone"] = ("met" if (bars["U1"]["met"] and bars["U2"]["met"]) else
                              "level only" if bars["U1"]["met"] else "not met")
    else:
        verd["bars_alone"] = "met" if all(bars[b]["met"] for b in set_bars) else "not met"
    if name == "A":
        ol = st["orbit_level"]
        ol_reasons = []
        if uninformative:
            ol_reasons.append("the set is uninformative")
        # READING 9: "fewer than 20 in-scope orbits fall in either measured class" counts
        # in-scope orbits only (negative controls not counted).
        if min(ol["in_scope_measured_yes"], ol["in_scope_measured_no"]) < MIN_CLASS[name]:
            ol_reasons.append("fewer than %d in-scope orbits in a measured class" % MIN_CLASS[name])
        if not ol["reference_distance_is_a_rung"]:
            ol_reasons.append("the reference distance is not a rung")
        verd["orbit_level_reasons"] = ol_reasons
        verd["orbit_level"] = ("uninformative" if ol_reasons else
                               ("met" if bars["A3"]["met"] else "not met"))
    res["verdict"] = verd

    # ---- write tables ----
    os.makedirs(out, exist_ok=True)
    with open(os.path.join(out, "radii_%s.csv" % name), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["set", "orbit_id", "group", "in_scope", "n_records", "technical_failure",
                    "rho50", "code", "n_near", "near_right_P", "x_P", "P", "n_regular_by_rung"])
        for o in orbits:
            w.writerow([name, o["orbit"], o["group"], int(o["in_scope"]), o["n_records"],
                        int(o["technical_failure"]),
                        "" if o["code"] is None else repr(o["rho50"]),
                        "" if o["code"] is None else o["code"],
                        len(o["near"]) if "near" in o else "",
                        o.get("right_P", ""),
                        "" if o.get("x") is None else repr(o["x"]),
                        repr(o["P"]),
                        " ".join(str(v) for v in o["n_regular"])])
    with open(os.path.join(out, "share_curves_%s.csv" % name), "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["set", "orbit_id", "group", "rung_index", "rho", "n_sampled",
                    "n_regular", "share"])
        w.writerows(curve_rows)
    with open(os.path.join(out, "bars_%s.json" % name), "w") as f:
        json.dump(res, f, indent=1, sort_keys=True)
        f.write("\n")
    return res


# --------------------------------------------------------------------------------------
# Section 7.8
# --------------------------------------------------------------------------------------
def radius_on(cells, idx, rungs, horizon):
    """rho_50 on the rungs idx (indices of the set's ladder) at one horizon.
    Returns (rho50, code, shares) or (None, None, None) when a rung is incomplete."""
    per = shares_of(cells, idx, horizon)
    if any(x[0] != N_PER_RUNG for x in per) or any(x[2] > 0 for x in per) or not per:
        return None, None, None
    sh = [x[1] / N_PER_RUNG for x in per]
    r, c = rho50_of([rungs[i] for i in idx], sh)
    return r, c, sh


def secondary_D(orbits, scored, ltable, rungs, st):
    """Horizon hypothesis: short-horizon orbits at 2,000 (main runs) and 8,000 (long runs)."""
    m_in = st["median_x_P"]
    rows = []
    for o in orbits:
        if o["group"] != "short_horizon":
            continue
        cells = ltable.get(o["orbit"], {})
        r8, c8, _ = radius_on(cells, list(range(len(rungs))), rungs, 8000)
        r4, c4, _ = radius_on(cells, list(range(len(rungs))), rungs, 4000)
        finite_p = (not o["P_abstains"]) and math.isfinite(o["P"]) and o["P"] > 0
        ok = (not o["technical_failure"]) and o["code"] == 0 and c8 == 0 and finite_p
        rows.append({"orbit": o["orbit"], "P": o["P"], "rho50_2000": None if o["code"] is None else o["rho50"],
                     "code_2000": o["code"], "rho50_4000": r4, "code_4000": c4,
                     "rho50_8000": r8, "code_8000": c8, "scored": bool(ok),
                     "x_2000": math.log10(o["rho50"] / o["P"]) if ok else None,
                     "x_8000": math.log10(r8 / o["P"]) if ok else None})
    sc = [r for r in rows if r["scored"]]
    out = {"short_horizon_orbits": len(rows), "scored": len(sc), "median_x_in_scope_2000": m_in,
           "orbits": rows}
    if len(sc) < D_HORIZON_MIN_SCORED or m_in is None:
        out["outcome"] = "uninformative"
    if sc and m_in is not None:
        med2 = pct([r["x_2000"] for r in sc], 50)
        med8 = pct([r["x_8000"] for r in sc], 50)
        d2, d8 = abs(med2 - m_in), abs(med8 - m_in)
        out.update({"median_x_short_2000": med2, "median_x_short_8000": med8,
                    "d_2000": d2, "d_8000": d8, "d_2000_minus_d_8000": d2 - d8,
                    "share_of_distance_closed": ((d2 - d8) / d2) if d2 != 0 else None})
        if len(sc) >= D_HORIZON_MIN_SCORED:
            out["outcome"] = "closer" if d8 < d2 else "not closer"
    return out


def plan_rungs(rungs, shares, rho50):
    """Rungs of the second measurement of U (section 6.7), from the main shares.

    READING 10. i0 = last rung of the unbroken run, from the smallest rung, with share
    >= 0.9; j = the nearest later rung with share <= 0.1. Plan = rungs i0-1 ... j+1,
    clipped to the ladder. Without such a fall (share at the smallest rung below 0.9, or
    no later rung at or below 0.1): the rungs with abs(log10(rung / rho_50)) <= 0.5.
    """
    n = len(rungs)
    if shares[0] >= 0.9:
        i0 = 0
        while i0 + 1 < n and shares[i0 + 1] >= 0.9:
            i0 += 1
        j = None
        for q in range(i0 + 1, n):
            if shares[q] <= 0.1:
                j = q
                break
        if j is not None:
            return list(range(max(i0 - 1, 0), min(j + 1, n - 1) + 1)), "fall"
    return [q for q, r in enumerate(rungs)
            if abs(math.log10(r / rho50)) <= NEAR + NEAR_SLACK], "half_decade"


def secondary_U(orbits, scored, ltable, rungs):
    """Second measurement of U: the 12 earliest in-scope orbits, rho_50 at 2,000 and 8,000
    periods on the planned rungs.

    READING 11. Both radii are read from the long runs (neighbours_long.jsonl, horizons
    "2000" and "8000") on the rungs that the long file holds for the orbit. The radius
    from the main runs restricted to the same rungs is given beside it.
    """
    first12 = [o for o in orbits if o["in_scope"]][:U_SECOND_ORBITS]
    flagged = [o["orbit"] for o in orbits if o["second_measurement"]]
    rows = []
    for o in first12:
        cells = ltable.get(o["orbit"], {})
        have = sorted(cells.keys())
        if o["technical_failure"]:
            rows.append({"orbit": o["orbit"], "scored": False, "why": "main runs incomplete"})
            continue
        plan, kind = plan_rungs(rungs, o["share"], o["rho50"])
        r2, c2, s2 = radius_on(cells, have, rungs, 2000)
        r4, c4, s4 = radius_on(cells, have, rungs, 4000)
        r8, c8, s8 = radius_on(cells, have, rungs, 8000)
        # the main runs on the same rungs
        shm = [o["share"][i] for i in have]
        rm, cm = rho50_of([rungs[i] for i in have], shm) if have else (None, None)
        ok = (c2 == 0 and c8 == 0)
        rows.append({"orbit": o["orbit"], "plan_by_my_reading": plan, "plan_kind": kind,
                     "rungs_in_long_file": have, "plan_equals_long_file": plan == have,
                     "rho50_2000_long": r2, "code_2000_long": c2,
                     "rho50_4000_long": r4, "code_4000_long": c4,
                     "rho50_8000_long": r8, "code_8000_long": c8,
                     "rho50_2000_main_same_rungs": rm, "code_2000_main_same_rungs": cm,
                     "shares_2000_long_equal_main": (s2 == shm) if s2 is not None else None,
                     "rho50_2000_main_full_ladder": o["rho50"], "code_main_full_ladder": o["code"],
                     "scored": bool(ok),
                     "log10_ratio_8000_2000": math.log10(r8 / r2) if ok else None})
    sc = [r for r in rows if r["scored"]]
    out = {"orbits_by_selection_order": [o["orbit"] for o in first12],
           "orbits_flagged_second_measurement_in_predictions": flagged,
           "same_twelve": [o["orbit"] for o in first12] == flagged,
           "orbits_in_long_file": sorted(ltable.keys()),
           "scored": len(sc), "orbits": rows}
    if sc:
        med = pct([r["log10_ratio_8000_2000"] for r in sc], 50)
        out["median_log10_ratio_8000_2000"] = med
        out["passed"] = (len(sc) >= U_SECOND_MIN_SCORED) and (abs(med) <= U_SECOND_MAX_CHANGE)
    else:
        out["median_log10_ratio_8000_2000"] = None
        out["passed"] = False
    # variant: the 2,000-period radius from the main runs on the same rungs
    sc2 = [r for r in rows if r.get("code_2000_main_same_rungs") == 0 and r.get("code_8000_long") == 0]
    if sc2:
        med2 = pct([math.log10(r["rho50_8000_long"] / r["rho50_2000_main_same_rungs"]) for r in sc2], 50)
        out["variant_main_runs_at_2000"] = {"scored": len(sc2), "median_log10_ratio": med2,
                                            "passed": (len(sc2) >= U_SECOND_MIN_SCORED) and abs(med2) <= U_SECOND_MAX_CHANGE}
    return out


def pattern_of(v):
    """Section 11, from the seven verdicts."""
    seven = [v["A"]["set"], v["A"]["orbit_level"], v["D"]["set"], v["C2"]["set"],
             v["L"]["set"], v["H"]["set"], v["U"]["set"]]
    if all(x == "uninformative" for x in seven):
        return "incomplete"
    if all(x == "met" for x in seven):
        return "all sets"
    if all(x == "met" for x in seven[:6]):
        return "seen families only"
    if all(x == "met" for x in seven[:4]) and all(x == "not met" for x in seven[4:]):
        return "catalogue families only"
    if all(x == "not met" for x in seven):
        return "none"
    return "mixed"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--sets", default=",".join(SETS))
    a = ap.parse_args()
    if os.environ.get("RFI_UNSEAL_LOCKBOX"):
        sys.exit("RFI_UNSEAL_LOCKBOX is set; refusing")
    out = os.path.abspath(a.out)
    verdicts = {}
    summary = {}
    for s in a.sets.split(","):
        r = analyse_set(s, os.path.abspath(a.root), out)
        verdicts[s] = r["verdict"]
        summary[s] = {"counts": r["counts"], "bars": {b: [d["value"], d["met"]] for b, d in r["bars"].items()},
                      "verdict": r["verdict"]}
        print("set %-2s scored %3d near %4d  %s  -> %s%s" % (
            s, r["counts"]["in_scope_scored"], r["statistics"]["near_pairs"],
            "  ".join("%s=%s(%s)" % (b, ("%.6f" % d["value"]) if d["value"] is not None else "none",
                                     "met" if d["met"] else "NOT") for b, d in r["bars"].items()),
            r["verdict"]["set"],
            (" ; orbit-level " + r["verdict"]["orbit_level"]) if s == "A" else ""))
    if all(s in verdicts for s in SETS):
        summary["pattern"] = pattern_of(verdicts)
        print("pattern:", summary["pattern"])
    with open(os.path.join(out, "summary.json"), "w") as f:
        json.dump(summary, f, indent=1, sort_keys=True)
        f.write("\n")
    # checksums of everything written in this pass
    names = sorted(n for n in os.listdir(out) if n != "SHA256SUMS.txt")
    with open(os.path.join(out, "SHA256SUMS.txt"), "w") as f:
        for n in names:
            f.write("%s  %s\n" % (sha256_of(os.path.join(out, n)), n))


if __name__ == "__main__":
    main()
