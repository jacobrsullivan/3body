#!/usr/bin/env python
"""Independent recomputation, PROTOCOL_ROUND3.md section 8.4 step 5 (b).  Label: b2_radii_bars.

Written from the protocol text alone (sections 2, 3.5, 4, 5.2-5.4, 7.2, 7.3, 7.6-7.8, 7.10,
Appendix A).  It imports no module of the campaign and reads only:
  results/110_round3_test/test_run/<set>/neighbours.jsonl       (raw neighbour records)
  results/110_round3_test/test_run/<set>/neighbours_long.jsonl  (sets D and U)
  results/110_round3_test/test_run/<set>/predictions.csv        (fixed predictions)
  results/110_round3_test/test_run/<set>/selection.json         (group counts of stage 1 only)
It writes into the output folder given with --out (which must not exist yet or be empty).

Usage:
  ROOT/.env/bin/python -B recompute_b2.py --root ROOT --out OUTDIR [--sets A D C2 L H U]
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

# ----------------------------------------------------------------------------------------------
# Registered numbers, typed from Appendix A of the protocol (not read from the campaign's config).
# ----------------------------------------------------------------------------------------------
LADDERS = {
    "A": [1e-05, 3e-05, 0.0001, 0.0003, 0.001, 0.003, 0.01, 0.03, 0.1],
    "D": [0.01, 0.018, 0.03, 0.056, 0.1, 0.178, 0.3, 0.56],
    "C2": [1e-05, 3e-05, 0.0001, 0.0003, 0.001, 0.003, 0.01, 0.03, 0.1],
    "L": [1e-05, 1.78e-05, 3.16e-05, 5.62e-05, 0.0001, 0.000178, 0.000316, 0.000562, 0.001,
          0.00178, 0.00316, 0.00562, 0.01, 0.0178, 0.0316, 0.0562, 0.1],
    "H": [1e-05, 3.16e-05, 0.0001, 0.000316, 0.001, 0.00178, 0.00316, 0.00562, 0.01, 0.0178,
          0.0316, 0.0422, 0.0562, 0.075, 0.1, 0.133, 0.178, 0.237, 0.316, 0.422, 0.562, 1],
    "U": [1e-05, 3.16e-05, 0.0001, 0.000316, 0.001, 0.00178, 0.00316, 0.00422, 0.00562, 0.0075,
          0.01, 0.0133, 0.0178, 0.0237, 0.0316, 0.0422, 0.0562, 0.075, 0.1, 0.133, 0.178, 0.237,
          0.316, 0.422, 0.562],
}
NEIGHBOURS_PER_RUNG = 32
N_MAIN = 2000
N_LONG = 8000
# label v2 (Appendix A: c_linear = 3; g_growth = 3; MEGNO at most 3; energy error at most 1e-09)
C_LINEAR = 3.0
G_GROWTH = 3.0
MEGNO_MAX = 3.0
ENERGY_MAX = 1e-09
# rho_50 (Appendix A: level 0.5; censor factor 3)
LEVEL = Fraction(1, 2)
CENSOR = 3.0
NEAR_HALF_DECADE = 0.5
NEAR_SLACK = 1e-12
SET_REG = {
    "A": dict(min_scored=90, class_min=20, ref=0.001,
              bars=[("A1", "diff_P_C0", ">=", 0.1), ("A2", "abs_median_x_P", "<=", 0.1)],
              orbit_bar=("A3", "ba_ref_P", ">=", 0.88)),
    "D": dict(min_scored=64, class_min=20, ref=0.1,
              bars=[("D1", "abs_median_x_P", "<=", 0.15), ("D2", "half_width_x_P", "<=", 0.14),
                    ("D3", "ratio_half_width_x_P_to_radii", "<=", 0.8)]),
    "C2": dict(min_scored=64, class_min=20, ref=0.003,
               bars=[("C2-1", "abs_median_x_P", "<=", 0.2), ("C2-2", "diff_P_C0", ">=", 0.03)]),
    "L": dict(min_scored=40, class_min=15, ref=0.00316,
              bars=[("L1", "abs_median_x_P", "<=", 0.2), ("L2", "diff_P_C0", ">=", 0.03)]),
    "H": dict(min_scored=40, class_min=15, ref=0.133,
              bars=[("H1", "abs_median_x_P", "<=", 0.25)]),
    "U": dict(min_scored=40, class_min=15, ref=None,
              bars=[("U1", "abs_median_x_P", "<=", 0.3), ("U2", "diff_P_C0", ">=", 0.03)],
              min_inside=30, spread_min=0.5, top_share=Fraction(1, 10), top_fraction=Fraction(1, 10),
              second_min_scored=8, second_max_change=0.1),
}
X_BARS = {"abs_median_x_P", "half_width_x_P", "ratio_half_width_x_P_to_radii"}
OUTSIDE_MAX = Fraction(1, 3)
TECH_MAX = Fraction(1, 10)
NOFINITE_MAX = Fraction(1, 20)
HORIZON_MIN_SCORED = 20


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def is_finite_number(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


# ----------------------------------------------------------------------------------------------
# Label v2 (section 5.2) of one neighbour record at a horizon of N periods.
# Returns (code, reason): code "R" regular, "N" not regular, "T" technical (no usable result).
# ----------------------------------------------------------------------------------------------
def label_v2(rec, N):
    if rec.get("status") not in ("completed", "close", "escape", "step_limit", "steps"):
        return "T", "status " + repr(rec.get("status"))
    hz = rec.get("horizons")
    h = hz.get(str(N)) if isinstance(hz, dict) else None
    if not isinstance(h, dict) or "alive" not in h:
        return "T", "no reading at this horizon"
    # condition 1: reaches N periods without close approach, escape or step limit
    if h["alive"] is not True:
        return "N", "1 ended early"
    # condition 2: relative energy error at most 1e-9
    e = h.get("energy_err")
    if e is None:
        return "T", "alive without energy error"
    if not (is_finite_number(e) and abs(e) <= ENERGY_MAX):
        return "N", "2 energy"
    # condition 3: MEGNO finite and at most 3
    m = h.get("megno")
    if not (is_finite_number(m) and m <= MEGNO_MAX):
        return "N", "3 megno"
    # condition 4 ("near"): stored excursion at most 3 times the linear excursion
    ex = h.get("excursion")
    lin = rec.get("linear")
    ln = lin.get(str(N)) if isinstance(lin, dict) else None
    if not isinstance(ln, dict) or ln.get("excursion") is None:
        return "T", "lacks the linear excursion that the label needs"
    if ex is None:
        return "T", "alive without excursion"
    le = ln["excursion"]
    if not (is_finite_number(ex) and is_finite_number(le)):
        return "N", "4 excursion not finite"
    if ex <= C_LINEAR * le:
        return "R", "regular"
    return "N", "4 excursion"


def expected_span(mu, N):
    """P* of section 5.2: N if mu^N <= 3, otherwise floor(ln 3 / ln mu), at least 1."""
    if not (mu > 1.0):
        return N
    if N * math.log(mu) <= math.log(G_GROWTH):
        return N
    return max(1, int(math.floor(math.log(G_GROWTH) / math.log(mu))))


# ----------------------------------------------------------------------------------------------
# rho_50 (section 5.4): the lowest downward crossing.  counts: regular per rung; n per rung.
# ----------------------------------------------------------------------------------------------
def rho50(rungs, n_reg, n_tot):
    shares = [Fraction(a, b) for a, b in zip(n_reg, n_tot)]
    if shares[0] < LEVEL:
        return rungs[0] / CENSOR, -1
    for i in range(len(rungs) - 1):
        if shares[i] >= LEVEL and shares[i + 1] < LEVEL:
            a, b = rungs[i], rungs[i + 1]
            sa, sb = n_reg[i] / n_tot[i], n_reg[i + 1] / n_tot[i + 1]
            t = (sa - 0.5) / (sa - sb)
            return a * (b / a) ** t, 0
    return rungs[-1] * CENSOR, +1


def pct(values, q):
    return float(np.percentile(np.asarray(values, dtype=float), q))


def half_width(values):
    return 0.5 * (pct(values, 84) - pct(values, 16))


def read_jsonl(path):
    with open(path, "r") as f:
        for ln, line in enumerate(f, 1):
            line = line.strip()
            if line:
                yield ln, json.loads(line)


def fnum(text):
    if text is None or text == "":
        return None
    return float(text)


def collect(path, N_list, valid_rung, mu_of):
    """Read a file of neighbour records.  Returns
    table[orbit][rung_index][k] = {N: (code, reason)}, plus counters."""
    table = {}
    info = dict(records=0, duplicates=0, rho_mismatch=0, span_checked=0, span_mismatch=0,
                unknown_orbit=0, status={}, reasons={str(N): {} for N in N_list},
                alive_not_regular_without_linear={str(N): 0 for N in N_list},
                final_status_vs_alive_mismatch=0)
    for _, rec in read_jsonl(path):
        info["records"] += 1
        st = rec.get("status")
        info["status"][st] = info["status"].get(st, 0) + 1
        orb, j, k = rec.get("orbit"), rec.get("rho_index"), rec.get("k")
        if orb not in mu_of:
            info["unknown_orbit"] += 1
        if not valid_rung(j, rec.get("rho")):
            info["rho_mismatch"] += 1
        slot = table.setdefault(orb, {}).setdefault(j, {})
        if k in slot:
            info["duplicates"] += 1
        lab = {}
        for N in N_list:
            code, reason = label_v2(rec, N)
            lab[N] = (code, reason)
            rs = info["reasons"][str(N)]
            rs[reason] = rs.get(reason, 0) + 1
            h = (rec.get("horizons") or {}).get(str(N)) or {}
            ln = (rec.get("linear") or {}).get(str(N))
            if h.get("alive") is True and code == "N" and ln is None:
                info["alive_not_regular_without_linear"][str(N)] += 1
            if isinstance(ln, dict) and "span" in ln and orb in mu_of and mu_of[orb] is not None:
                info["span_checked"] += 1
                if ln["span"] != expected_span(mu_of[orb], N):
                    info["span_mismatch"] += 1
        Nmax = max(N_list)
        hmax = (rec.get("horizons") or {}).get(str(Nmax)) or {}
        if (st == "completed") != (hmax.get("alive") is True):
            info["final_status_vs_alive_mismatch"] += 1
        slot[k] = lab
    return table, info


def rung_counts(table, orbit, rung_indices, N):
    """Per rung: (records, regular, technical-or-missing).  A missing neighbour counts as technical."""
    out = []
    for j in rung_indices:
        slot = table.get(orbit, {}).get(j, {})
        n_rec = n_reg = n_tech = 0
        for k in range(NEIGHBOURS_PER_RUNG):
            if k not in slot:
                n_tech += 1
                continue
            n_rec += 1
            code = slot[k][N][0]
            if code == "R":
                n_reg += 1
            elif code == "T":
                n_tech += 1
        extra = len([k for k in slot if not (isinstance(k, int) and 0 <= k < NEIGHBOURS_PER_RUNG)])
        out.append((n_rec, n_reg, n_tech, extra))
    return out


def decide(op, value, bar):
    if value is None or (isinstance(value, float) and not math.isfinite(value)):
        return False
    return value >= bar if op == ">=" else value <= bar


def near_rungs(ladder, r50):
    return [j for j, r in enumerate(ladder)
            if abs(math.log10(r / r50)) <= NEAR_HALF_DECADE + NEAR_SLACK]


def analyse_set(name, root, out):
    reg = SET_REG[name]
    ladder = LADDERS[name]
    nr = len(ladder)
    base = os.path.join(root, "results", "110_round3_test", "test_run", name)
    p_pred = os.path.join(base, "predictions.csv")
    p_nb = os.path.join(base, "neighbours.jsonl")
    p_long = os.path.join(base, "neighbours_long.jsonl")
    p_sel = os.path.join(base, "selection.json")
    res = {"set": name, "inputs": {"predictions.csv": sha256_of(p_pred), "neighbours.jsonl": sha256_of(p_nb)}}
    with open(p_pred, newline="") as f:
        preds = list(csv.DictReader(f))
    order = [r["orbit_id"] for r in preds]
    P = {r["orbit_id"]: r for r in preds}
    assert len(P) == len(order), "an orbit twice in predictions.csv"
    mu_of = {o: fnum(P[o].get("mu")) for o in order}
    res["primary_column_checks"] = {
        "rows": len(preds),
        "P_equals_PE_textually_on_every_row": all(r["P"] == r["PE"] for r in preds),
        "primary_name_values": sorted({r["primary_name"] for r in preds}),
    }

    def valid_rung(j, rho):
        return isinstance(j, int) and 0 <= j < nr and rho == ladder[j]

    table, info = collect(p_nb, [N_MAIN], valid_rung, mu_of)
    res["neighbour_file"] = info

    # ---- per (orbit, rung) counts, shares, radii -------------------------------------------
    rows_rung, rows_rad = [], []
    orb = {}
    for o in order:
        rc = rung_counts(table, o, range(nr), N_MAIN)
        n_rec = [c[0] for c in rc]
        n_reg = [c[1] for c in rc]
        n_tech = sum(c[2] for c in rc)
        technical = n_tech > 0 or any(c[3] for c in rc)
        d = dict(group=P[o]["group"], in_scope=P[o]["in_scope"] == "1", technical=technical,
                 n_reg=n_reg, n_tech=n_tech)
        if not technical:
            d["rho50"], d["code"] = rho50(ladder, n_reg, [NEIGHBOURS_PER_RUNG] * nr)
        else:
            d["rho50"], d["code"] = None, None
        orb[o] = d
        for j in range(nr):
            rows_rung.append([o, P[o]["group"], j, repr(ladder[j]), NEIGHBOURS_PER_RUNG, rc[j][0],
                              rc[j][1], rc[j][2],
                              "" if technical else repr(rc[j][1] / NEIGHBOURS_PER_RUNG)])
    res["orbits_in_neighbour_file_not_in_predictions"] = sorted(set(table) - set(order))

    # ---- predictions -----------------------------------------------------------------------
    def pred_P(o):
        """('abstain', None) | ('inf', inf) | ('radius', value)"""
        r = P[o]
        if r["P_abstains"] == "1" or r["P"] in ("", "nan", "NaN"):
            return "abstain", None
        v = float(r["P"])
        if r["P_infinite"] == "1" or math.isinf(v):
            return "inf", math.inf
        return "radius", v

    in_scope_all = [o for o in order if orb[o]["in_scope"]]
    scored = [o for o in in_scope_all if not orb[o]["technical"]]
    controls_all = [o for o in order if P[o]["group"] == "linearly_unstable"]
    controls = [o for o in controls_all if not orb[o]["technical"]]
    counts = dict(orbits=len(order), in_scope=len(in_scope_all), in_scope_scored=len(scored),
                  in_scope_technical=len(in_scope_all) - len(scored),
                  negative_controls=len(controls_all), negative_controls_scored=len(controls),
                  other_groups={g: sum(1 for o in order if P[o]["group"] == g)
                                for g in sorted({P[o]["group"] for o in order})},
                  neighbours_read=info["records"],
                  neighbours_technical=sum(orb[o]["n_tech"] for o in order),
                  orbits_technical=sum(1 for o in order if orb[o]["technical"]))
    res["counts"] = counts

    # ---- (a) near pairs ---------------------------------------------------------------------
    cuts = [ladder[0] / 2.0] + [math.sqrt(ladder[i] * ladder[i + 1]) for i in range(nr - 1)] \
        + [2.0 * ladder[-1]]
    n_near = 0
    right_P = 0
    right_cut = [0] * len(cuts)
    per_orbit_near = {}
    for o in scored:
        d = orb[o]
        kind, pv = pred_P(o)
        nj = near_rungs(ladder, d["rho50"])
        rp = 0
        for j in nj:
            measured = Fraction(d["n_reg"][j], NEIGHBOURS_PER_RUNG) >= LEVEL
            if kind != "abstain":
                predicted = ladder[j] <= pv
                if predicted == measured:
                    rp += 1
            for c, cut in enumerate(cuts):
                if (ladder[j] <= cut) == measured:
                    right_cut[c] += 1
        n_near += len(nj)
        right_P += rp
        per_orbit_near[o] = (len(nj), rp)
    best = max(right_cut) if cuts else 0
    c0_index = right_cut.index(best)
    stats = {}
    stats["near_pairs"] = n_near
    stats["near_pairs_right_P"] = right_P
    stats["near_pairs_right_C0"] = best
    stats["C0"] = cuts[c0_index]
    stats["share_near_right_P"] = right_P / n_near if n_near else None
    stats["share_near_right_C0"] = best / n_near if n_near else None
    stats["diff_P_C0"] = (right_P - best) / n_near if n_near else None
    stats["diff_P_C0_exact"] = str(Fraction(right_P - best, n_near)) if n_near else None

    # ---- (b) x ------------------------------------------------------------------------------
    xs, lr, x_of = [], [], {}
    n_nofinite = 0
    for o in scored:
        kind, pv = pred_P(o)
        if kind != "radius":
            n_nofinite += 1
        if orb[o]["code"] == 0 and kind == "radius" and pv > 0:
            x = math.log10(orb[o]["rho50"] / pv)
            xs.append(x)
            lr.append(math.log10(orb[o]["rho50"]))
            x_of[o] = x
    stats["n_x"] = len(xs)
    if xs:
        stats["median_x_P"] = float(np.median(xs))
        stats["abs_median_x_P"] = abs(stats["median_x_P"])
        stats["half_width_x_P"] = half_width(xs)
        stats["half_width_log10_rho50_same_orbits"] = half_width(lr)
        hw = stats["half_width_log10_rho50_same_orbits"]
        stats["ratio_half_width_x_P_to_radii"] = (stats["half_width_x_P"] / hw) if hw > 0 else None
    else:
        for k in ("median_x_P", "abs_median_x_P", "half_width_x_P",
                  "half_width_log10_rho50_same_orbits", "ratio_half_width_x_P_to_radii"):
            stats[k] = None
    inside = [o for o in scored if orb[o]["code"] == 0]
    stats["n_inside_ladder"] = len(inside)
    stats["n_below_ladder"] = sum(1 for o in scored if orb[o]["code"] == -1)
    stats["n_above_ladder"] = sum(1 for o in scored if orb[o]["code"] == 1)
    if inside:
        li = [math.log10(orb[o]["rho50"]) for o in inside]
        stats["spread_radii_16_84"] = pct(li, 84) - pct(li, 16)
        stats["median_rho50_inside"] = float(np.median([orb[o]["rho50"] for o in inside]))
    else:
        stats["spread_radii_16_84"] = None
        stats["median_rho50_inside"] = None
    stats["in_scope_without_finite_P"] = n_nofinite

    # ---- (c) orbit-level outcome at the reference distance ----------------------------------
    ref = reg["ref"]
    ref_descriptive = False
    if ref is None:  # set U: rung nearest, in log distance, the median in-scope radius inside the ladder
        ref_descriptive = True
        ref = stats["median_rho50_inside"]
    ol = {"reference_distance": ref, "descriptive_only": ref_descriptive}
    if ref is not None:
        dist = [abs(math.log10(r / ref)) for r in ladder]
        jref = dist.index(min(dist))
        ol["rung_index"] = jref
        ol["rung"] = ladder[jref]
        ol["reference_is_a_rung"] = bool(ref_descriptive or abs(ladder[jref] / ref - 1.0) <= 1e-9)
        tp = fn = tn = fp = 0
        tp_i = fn_i = tn_i = fp_i = 0
        for o in scored + controls:
            measured = Fraction(orb[o]["n_reg"][jref], NEIGHBOURS_PER_RUNG) >= LEVEL
            if orb[o]["in_scope"]:
                kind, pv = pred_P(o)
                if kind == "abstain":
                    predicted = not measured      # an abstention counts as wrong (7.7)
                else:
                    predicted = (P[o]["linearly_stable"] == "1") and (ladder[jref] <= pv)
            else:
                predicted = False
            if measured and predicted:
                tp += 1; tp_i += orb[o]["in_scope"]
            elif measured and not predicted:
                fn += 1; fn_i += orb[o]["in_scope"]
            elif not measured and not predicted:
                tn += 1; tn_i += orb[o]["in_scope"]
            else:
                fp += 1; fp_i += orb[o]["in_scope"]

        def ba(tp, fn, tn, fp):
            sens = tp / (tp + fn) if tp + fn else None
            spec = tn / (tn + fp) if tn + fp else None
            b = None if sens is None or spec is None else 0.5 * (sens + spec)
            return sens, spec, b
        s, sp, b = ba(tp, fn, tn, fp)
        ol.update(tp=tp, fn=fn, tn=tn, fp=fp, sensitivity=s, specificity=sp, ba_ref_P=b)
        s, sp, b = ba(tp_i, fn_i, tn_i, fp_i)
        ol.update(in_scope_only=dict(tp=tp_i, fn=fn_i, tn=tn_i, fp=fp_i, sensitivity=s,
                                     specificity=sp, ba=b))
        ol["in_scope_measured_yes"] = tp_i + fn_i
        ol["in_scope_measured_no"] = tn_i + fp_i
        ol["all_measured_yes"] = tp + fn
        ol["all_measured_no"] = tn + fp
    stats["orbit_level"] = ol
    stats["ba_ref_P"] = ol.get("ba_ref_P")

    # ---- section 7.6: conditions that make the set uninformative ---------------------------
    sel = json.load(open(p_sel))
    failed_pred = sel.get("for_the_sentences", {}).get(
        "predictions_failed_on_a_candidate_not_found_linearly_unstable", 0)
    n_sc = len(scored)
    n_out = stats["n_below_ladder"] + stats["n_above_ladder"]
    cond = {}
    cond["in_scope_scored_fewer_than_%d" % reg["min_scored"]] = dict(value=n_sc, holds=n_sc < reg["min_scored"])
    cond["radii_outside_ladder_more_than_1/3"] = dict(
        value="%d/%d" % (n_out, n_sc), holds=bool(n_sc and Fraction(n_out, n_sc) > OUTSIDE_MAX))
    n_tech_in = len(in_scope_all) - n_sc
    cond["technical_failures_more_than_10%"] = dict(
        value="%d/%d" % (n_tech_in, len(in_scope_all)),
        holds=bool(in_scope_all and Fraction(n_tech_in, len(in_scope_all)) > TECH_MAX))
    second = None
    if name == "U":
        cond["radii_inside_ladder_fewer_than_30"] = dict(value=len(inside), holds=len(inside) < reg["min_inside"])
        n_top = sum(1 for o in scored if Fraction(orb[o]["n_reg"][-1], NEIGHBOURS_PER_RUNG) > reg["top_share"])
        cond["share_above_0.1_at_top_rung_more_than_10%"] = dict(
            value="%d/%d" % (n_top, n_sc), holds=bool(n_sc and Fraction(n_top, n_sc) > reg["top_fraction"]))
    # ---- 7.8 secondary measurements ----------------------------------------------------------
    long_rows_rung, long_rows_rad = [], []
    if name in ("D", "U") and os.path.exists(p_long):
        res["inputs"]["neighbours_long.jsonl"] = sha256_of(p_long)
        N_list = [4000, 8000] if name == "D" else [2000, 4000, 8000]
        ltab, linfo = collect(p_long, N_list, valid_rung, mu_of)
        res["neighbour_long_file"] = linfo
        long_orbits = [o for o in order if o in ltab]
        res["neighbour_long_file"]["orbits"] = len(long_orbits)
        res["neighbour_long_file"]["orbits_not_in_predictions"] = sorted(set(ltab) - set(order))
        flagged = [o for o in order if P[o]["second_measurement"] == "1"]
        res["neighbour_long_file"]["orbits_flagged_second_measurement_in_predictions"] = len(flagged)
        res["neighbour_long_file"]["flagged_equals_orbits_in_file"] = flagged == long_orbits
        lrad = {}
        for o in flagged:
            rungs_j = sorted(ltab.get(o, {}).keys())
            if name == "D":
                rungs_j = list(range(nr))      # registered: rungs all
            sub = [ladder[j] for j in rungs_j]
            entry = {"rungs": rungs_j}
            for N in N_list:
                rc = rung_counts(ltab, o, rungs_j, N)
                tech = (not rungs_j) or any(c[2] or c[3] for c in rc)
                if tech:
                    entry[N] = (None, None)
                else:
                    entry[N] = rho50(sub, [c[1] for c in rc], [NEIGHBOURS_PER_RUNG] * len(sub))
                for j, c in zip(rungs_j, rc):
                    long_rows_rung.append([o, P[o]["group"], N, j, repr(ladder[j]), NEIGHBOURS_PER_RUNG,
                                           c[0], c[1], c[2]])
            lrad[o] = entry
        if name == "U":
            # same neighbours: do the 2,000-period labels of the long file equal those of the main file?
            n_cmp = n_diff = 0
            for o in flagged:
                for j, slot in ltab.get(o, {}).items():
                    for k, lab in slot.items():
                        m = table.get(o, {}).get(j, {}).get(k)
                        if m is not None:
                            n_cmp += 1
                            n_diff += (m[N_MAIN][0] != lab[2000][0])
            # reading by the text: both radii from the rungs of the second measurement
            logs = []
            for o in flagged:
                e = lrad[o]
                r2, c2 = e[2000]
                r8, c8 = e[8000]
                # variant: 2,000-period radius from the MAIN records on the same rungs
                rcm = rung_counts(table, o, e["rungs"], N_MAIN)
                rm, cm = rho50([ladder[j] for j in e["rungs"]], [c[1] for c in rcm],
                               [NEIGHBOURS_PER_RUNG] * len(e["rungs"])) if e["rungs"] else (None, None)
                scored_o = (c2 == 0 and c8 == 0)
                long_rows_rad.append([o, P[o]["group"], " ".join(str(j) for j in e["rungs"]),
                                      "" if r2 is None else repr(r2), "" if c2 is None else c2,
                                      "" if e[4000][0] is None else repr(e[4000][0]),
                                      "" if e[4000][1] is None else e[4000][1],
                                      "" if r8 is None else repr(r8), "" if c8 is None else c8,
                                      "" if rm is None else repr(rm), "" if cm is None else cm,
                                      int(scored_o),
                                      repr(math.log10(r8 / r2)) if scored_o else ""])
                if scored_o:
                    logs.append(math.log10(r8 / r2))
            med = float(np.median(logs)) if logs else None
            passed = bool(len(logs) >= reg["second_min_scored"] and med is not None
                          and abs(med) <= reg["second_max_change"])
            second = dict(orbits_planned=len(flagged), orbits_scored=len(logs),
                          median_log10_rho50_8000_over_2000=med, passed=passed,
                          labels_2000_long_vs_main_compared=n_cmp, labels_2000_long_vs_main_differ=n_diff)
            cond["second_measurement_not_passed_or_missing"] = dict(
                value="scored %d, median %r" % (len(logs), med), holds=not passed)
        else:
            # horizon hypothesis, set D
            m_in = stats["median_x_P"]
            x2, x8, x4 = [], [], []
            for o in flagged:
                e = lrad[o]
                r2, c2 = orb[o]["rho50"], orb[o]["code"]
                r8, c8 = e[8000]
                r4, c4 = e[4000]
                kind, pv = pred_P(o)
                ok = (c2 == 0 and c8 == 0 and kind == "radius" and pv > 0)
                long_rows_rad.append([o, P[o]["group"], " ".join(str(j) for j in e["rungs"]),
                                      "" if r2 is None else repr(r2), "" if c2 is None else c2,
                                      "" if r4 is None else repr(r4), "" if c4 is None else c4,
                                      "" if r8 is None else repr(r8), "" if c8 is None else c8,
                                      "", "", int(ok),
                                      repr(math.log10(r8 / r2)) if ok else ""])
                if ok:
                    x2.append(math.log10(r2 / pv))
                    x8.append(math.log10(r8 / pv))
                    if c4 == 0:
                        x4.append(math.log10(r4 / pv))
            hz = dict(short_horizon_orbits=len(flagged), scored=len(x2), median_x_in_scope_2000=m_in)
            if x2 and m_in is not None:
                hz["median_x_short_2000"] = float(np.median(x2))
                hz["median_x_short_8000"] = float(np.median(x8))
                hz["d_2000"] = abs(hz["median_x_short_2000"] - m_in)
                hz["d_8000"] = abs(hz["median_x_short_8000"] - m_in)
                hz["d_2000_minus_d_8000"] = hz["d_2000"] - hz["d_8000"]
                hz["share_closed"] = (hz["d_2000_minus_d_8000"] / hz["d_2000"]) if hz["d_2000"] != 0 else None
                hz["median_x_short_4000_where_inside"] = float(np.median(x4)) if x4 else None
                hz["n_x_4000"] = len(x4)
            if len(x2) < HORIZON_MIN_SCORED:
                hz["outcome"] = "uninformative"
            else:
                hz["outcome"] = "closer" if hz["d_8000"] < hz["d_2000"] else "not closer"
            stats["horizon_hypothesis"] = hz
    elif name == "U":
        cond["second_measurement_not_passed_or_missing"] = dict(value="file missing", holds=True)
    if second is not None:
        stats["second_measurement_U"] = second
    res["uninformative_conditions"] = cond
    uninformative = any(c["holds"] for c in cond.values())

    # ---- bars and verdicts -------------------------------------------------------------------
    x_void = bool(n_sc + failed_pred) and Fraction(n_nofinite + failed_pred, n_sc + failed_pred) > NOFINITE_MAX
    res["five_percent_rule"] = dict(without_finite_P=n_nofinite, failed_predictions=failed_pred,
                                    of=n_sc + failed_pred, x_bars_count_as_not_met=x_void)
    bars = {}
    for bar, key, op, thr in reg["bars"]:
        val = stats.get(key)
        met = decide(op, val, thr)
        note = ""
        if key == "diff_P_C0" and n_near:
            exact = Fraction(right_P - best, n_near)
            met_exact = exact >= Fraction(str(thr))
            if met_exact != met:
                note = "double-precision and exact-fraction comparison differ; exact used"
            met = met_exact
        if key in X_BARS and x_void:
            met = False
            note = "5 % rule: counts as not met"
        if bar == "U2":
            sp = stats["spread_radii_16_84"]
            spread_ok = sp is not None and sp >= reg["spread_min"]
            bars["U2_spread_condition"] = dict(statistic="spread_radii_16_84", value=sp, op=">=",
                                               bar=reg["spread_min"], met=bool(spread_ok),
                                               within_1e_9_of_bar=bool(sp is not None and abs(sp - reg["spread_min"]) <= 1e-9))
            bars["U2_difference_alone"] = dict(statistic=key, value=val, op=op, bar=thr, met=bool(met))
            met = bool(met and spread_ok)
        bars[bar] = dict(statistic=key, value=val, op=op, bar=thr, met=bool(met), note=note,
                         within_1e_9_of_bar=bool(val is not None and abs(val - thr) <= 1e-9))
    if "orbit_bar" in reg:
        bar, key, op, thr = reg["orbit_bar"]
        val = stats.get(key)
        bars[bar] = dict(statistic=key, value=val, op=op, bar=thr, met=decide(op, val, thr), note="",
                         within_1e_9_of_bar=bool(val is not None and abs(val - thr) <= 1e-9))
    res["bars"] = bars
    set_bars = [b for b, _, _, _ in reg["bars"]]
    if uninformative:
        verdict = "uninformative"
    elif name == "U":
        if not bars["U1"]["met"]:
            verdict = "not met"
        elif bars["U2"]["met"]:
            verdict = "met"
        else:
            verdict = "level only"
    else:
        verdict = "met" if all(bars[b]["met"] for b in set_bars) else "not met"
    res["verdict"] = verdict
    if "orbit_bar" in reg:
        cm = reg["class_min"]
        ol_cond = dict(
            set_uninformative=uninformative,
            in_scope_class_below_minimum=min(ol["in_scope_measured_yes"], ol["in_scope_measured_no"]) < cm,
            class_below_minimum_if_negative_controls_are_counted=min(ol["all_measured_yes"], ol["all_measured_no"]) < cm,
            reference_not_a_rung=not ol["reference_is_a_rung"])
        res["orbit_level_uninformative_conditions"] = ol_cond
        if ol_cond["set_uninformative"] or ol_cond["in_scope_class_below_minimum"] or ol_cond["reference_not_a_rung"]:
            res["verdict_orbit_level"] = "uninformative"
        else:
            res["verdict_orbit_level"] = "met" if bars[reg["orbit_bar"][0]]["met"] else "not met"
    else:
        cm = reg["class_min"]
        if "in_scope_measured_yes" in ol:
            res["orbit_level_uninformative_conditions"] = dict(
                set_uninformative=uninformative,
                in_scope_class_below_minimum=min(ol["in_scope_measured_yes"], ol["in_scope_measured_no"]) < cm,
                class_below_minimum_if_negative_controls_are_counted=min(ol["all_measured_yes"], ol["all_measured_no"]) < cm,
                reference_not_a_rung=not ol["reference_is_a_rung"])
    res["statistics"] = stats

    # ---- write ---------------------------------------------------------------------------------
    for o in order:
        d = orb[o]
        nn, rp = per_orbit_near.get(o, ("", ""))
        rows_rad.append([o, d["group"], int(d["in_scope"]), int(d["technical"]),
                         "" if d["rho50"] is None else repr(d["rho50"]),
                         "" if d["code"] is None else d["code"], nn, rp,
                         repr(x_of[o]) if o in x_of else "", P[o]["P"]])

    def wcsv(fn, header, rows):
        with open(os.path.join(out, fn), "w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(header)
            w.writerows(rows)
    wcsv("rungs_%s.csv" % name, ["orbit_id", "group", "rung_index", "rho", "neighbours_planned",
                                 "neighbour_records", "regular", "technical_or_missing", "share"], rows_rung)
    wcsv("radii_%s.csv" % name, ["orbit_id", "group", "in_scope", "technical", "rho50", "code",
                                 "near_pairs", "near_pairs_right_P", "x_P", "P_as_in_predictions"], rows_rad)
    if long_rows_rung:
        wcsv("long_rungs_%s.csv" % name, ["orbit_id", "group", "horizon", "rung_index", "rho",
                                          "neighbours_planned", "neighbour_records", "regular",
                                          "technical_or_missing"], long_rows_rung)
        wcsv("long_radii_%s.csv" % name, ["orbit_id", "group", "rungs", "rho50_2000", "code_2000",
                                          "rho50_4000", "code_4000", "rho50_8000", "code_8000",
                                          "rho50_2000_from_main_records_same_rungs", "code_same",
                                          "scored", "log10_rho50_8000_over_2000"], long_rows_rad)
    with open(os.path.join(out, "stats_%s.json" % name), "w") as f:
        json.dump(res, f, indent=1, sort_keys=True)
        f.write("\n")
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--sets", nargs="+", default=["A", "D", "C2", "L", "H", "U"])
    a = ap.parse_args()
    if os.environ.get("RFI_UNSEAL_LOCKBOX"):
        sys.exit("RFI_UNSEAL_LOCKBOX is set; refusing")
    out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)
    for s in a.sets:
        for fn in ("rungs_%s.csv" % s, "radii_%s.csv" % s, "stats_%s.json" % s):
            if os.path.exists(os.path.join(out, fn)):
                sys.exit("output %s exists in %s; refusing to overwrite" % (fn, out))
    for s in a.sets:
        r = analyse_set(s, a.root, out)
        print("set %s: verdict %s%s" % (s, r["verdict"],
              ("; orbit-level " + r["verdict_orbit_level"]) if "verdict_orbit_level" in r else ""))
        for b, v in r["bars"].items():
            print("   %-22s %-34s %r %s %r -> %s" % (b, v["statistic"], v["value"], v["op"], v["bar"],
                                                    "met" if v["met"] else "not met"))
        print("   counts", json.dumps(r["counts"]))
        print("   uninformative conditions", json.dumps(r["uninformative_conditions"]))
        sys.stdout.flush()


if __name__ == "__main__":
    main()
