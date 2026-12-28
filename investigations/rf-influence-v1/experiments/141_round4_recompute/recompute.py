#!/usr/bin/env python
"""Independent recomputation of the round-4 analysis (PROTOCOL_ROUND4.md section 13.5).

Written from the text of PROTOCOL_ROUND4.md (sections 4, 7, 8, 9, 10, 12, Appendix A) and from
experiments/137_round4_test/INTERFACE.md (file formats), with lock section 6 and 7 for the
patterns A to E and the N1 horizon reading, which the protocol does not carry because set N1
is not run in the test.  It imports nothing from experiments/137_round4_test.

Command:
    recompute.py --run-folder <folder of the stage tables> --config <config> --out <folder>
                 [--manifest <ROUND4_FREEZE_MANIFEST.txt>] [--logbook <LOGBOOK.md>] [--compare]

It reads tables only (predictions.csv, selection.json, orbit_table.csv, share_curves.csv,
tables_meta.json, predictions.sha256, horizon_plan.json, horizon_table.csv,
horizon_neighbours.csv, share_curves_long.csv, cost_after_main.json, seals_anchor.json,
stages.jsonl, not_run.json) and the config.  It writes one JSON per set and one for the
conclusion into --out, which must lie outside the run folder.  With --compare it also reads the
pipeline's r4_analysis_<set>.json and r4_conclusion.json, through rc_compare.py, and writes
comparison.json and comparison.md.

Exit code: 0 no difference and every checksum check passed; 1 a checksum check failed or a set
was refused; 2 the comparison found a difference or a file of the pipeline is missing.

Version 1 (the first pass, written before any analysis file or analysis module of the pipeline
was opened) is kept with its SHA-256 in results/141_round4_recompute/frozen_v1.  README.md lists
every change made since.
"""
import argparse
import csv
import hashlib
import json
import math
import os
import sys

import numpy as np

VERSION = "r4 recompute 2 (28 December 2026)"   # version 1 is kept in results/141_round4_recompute/frozen_v1
FORMS = ("R", "V")
INF = float("inf")


# --------------------------------------------------------------------------------------
# small helpers
# --------------------------------------------------------------------------------------

class Refuse(Exception):
    pass


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def read_csv(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def read_json(path):
    with open(path) as f:
        return json.load(f)


def fnum(cell):
    """A CSV cell as a number; an empty cell is no value."""
    if cell is None:
        return None
    s = str(cell).strip()
    if s == "":
        return None
    try:
        return float(s)
    except ValueError:
        return None


def flag(cell):
    v = fnum(cell)
    return v is not None and v == 1.0


def finite_radius(cell):
    """A radius of a form: a positive finite number, otherwise no radius (protocol 8.7)."""
    v = fnum(cell)
    if v is None or not math.isfinite(v) or not v > 0.0:
        return None
    return v


def percentile(values, q):
    """Protocol 8.1, 'Percentiles and medians'.  None when the percentile has no value."""
    v = sorted(values)
    n = len(v)
    if n == 0:
        return None
    pos = (q / 100.0) * (n - 1)
    lo = int(math.floor(pos))
    hi = int(math.ceil(pos))
    v_lo = v[lo]
    v_hi = v[hi]
    if pos == lo or v_lo == v_hi:
        return v_lo
    lo_inf = math.isinf(v_lo)
    hi_inf = math.isinf(v_hi)
    if lo_inf and hi_inf:
        return None            # infinities of opposite sign (equal ones returned above)
    if lo_inf:
        return v_lo
    if hi_inf:
        return v_hi
    return v_lo + (pos - lo) * (v_hi - v_lo)


def median(values):
    return percentile(values, 50.0)


def jnum(x):
    """Numbers for JSON: infinities as text."""
    if x is None:
        return None
    if isinstance(x, (bool, str)):
        return x
    if isinstance(x, (int,)):
        return x
    if isinstance(x, float):
        if math.isnan(x):
            return "nan"
        if x == INF:
            return "inf"
        if x == -INF:
            return "-inf"
        return x
    return x


def clean(obj):
    if isinstance(obj, dict):
        return {str(k): clean(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [clean(v) for v in obj]
    if isinstance(obj, (np.floating,)):
        return jnum(float(obj))
    if isinstance(obj, (np.integer,)):
        return int(obj)
    if isinstance(obj, (np.bool_,)):
        return bool(obj)
    return jnum(obj)


# --------------------------------------------------------------------------------------
# the measured radius (protocol 4.4)
# --------------------------------------------------------------------------------------

def rho50_of(rungs, counts):
    """rungs going up; counts = [(regular, sampled)].  Returns (rho_50, code, crossing index).

    The share of a rung is regular / sampled; 'at least 1/2' is read on whole numbers.
    """
    n = len(rungs)
    at_least_half = [2 * r >= s for r, s in counts]
    share = [r / s for r, s in counts]
    if not at_least_half[0]:
        return rungs[0] / 3.0, -1, None
    for i in range(n - 1):
        if at_least_half[i] and not at_least_half[i + 1]:
            a, b = rungs[i], rungs[i + 1]
            t = (share[i] - 0.5) / (share[i] - share[i + 1])
            return math.exp(math.log(a) + t * (math.log(b) - math.log(a))), 0, i
    return rungs[-1] * 3.0, 1, None


def flags_of(rungs, counts, code, cross, tail_above):
    share_top = counts[-1][0] / counts[-1][1]
    tail = 1 if share_top > tail_above else 0
    half = [2 * r >= s for r, s in counts]
    if code == 0:
        rec = 1 if any(half[cross + 2:]) else 0
    elif code == -1:
        rec = 1 if any(half) else 0
    else:
        rec = 0
    return tail, rec


class Orbit:
    """One measured orbit with its own ladder (the set ladder, or the planned rungs)."""

    def __init__(self, oid, row, rungs, counts, near_half_width, near_tol):
        self.id = oid
        self.row = row
        self.rungs = list(rungs)
        self.counts = list(counts)
        self.rho50, self.code, self.cross = rho50_of(self.rungs, self.counts)
        self.bottom = self.rungs[0]
        self.top = self.rungs[-1]
        self.near = []
        for r, (reg, smp) in zip(self.rungs, self.counts):
            if abs(math.log10(r / self.rho50)) <= near_half_width + near_tol:
                self.near.append((r, 2 * reg >= smp))
        self.radii = {}

    def right(self, radius):
        """Near pairs on which a rule with this radius is right; no radius: wrong on each."""
        if radius is None:
            return 0
        return sum(1 for r, regular in self.near if (r <= radius) == regular)

    def x_bounds(self, radius):
        """(low entry, high entry) of x for the two medians (protocol 8.2)."""
        if self.code == 0:
            x = math.log10(self.rho50 / radius)
            return x, x
        if self.code == 1:
            return math.log10(self.top / radius), INF
        return -INF, math.log10(self.bottom / radius)


def eval_radii(row, form, t_own):
    """The five evaluations of protocol 7.1 for one orbit and one form."""
    p1 = finite_radius(row.get("P_" + form))
    p2 = finite_radius(row.get("P_" + form + "_second"))
    p5 = finite_radius(row.get("P_" + form + "_cloud2"))
    if flag(row.get("cloud2_missing")):
        p5 = p1
    p3 = None if p1 is None else p1 * (1.0 - t_own)
    p4 = None if p1 is None else p1 * (1.0 + t_own)
    return [p1, p2, p3, p4, p5]


# --------------------------------------------------------------------------------------
# the bars (protocol 8)
# --------------------------------------------------------------------------------------

def five_percent(scored, radii, n_failed):
    k = sum(1 for r in radii if r is None) + n_failed
    n = len(scored) + n_failed
    return {"without_finite_radius": k, "of": n, "holds": 20 * k > n}


def t1_evaluation(scored, radii, n_failed, bar):
    """One evaluation of T1 (protocol 8.2)."""
    low, high = [], []
    n_below = n_above = 0
    for o, p in zip(scored, radii):
        if p is None:
            continue
        lo, hi = o.x_bounds(p)
        low.append(lo)
        high.append(hi)
        if o.code == -1:
            n_below += 1
        elif o.code == 1:
            n_above += 1
    m_low = median(low)
    m_high = median(high)
    inside_x = [math.log10(o.rho50 / p) for o, p in zip(scored, radii) if p is not None and o.code == 0]
    rule = five_percent(scored, radii, n_failed)
    if rule["holds"]:
        outcome = "not met"
    elif not low:
        outcome = "split"
    elif m_low is None or m_high is None:
        outcome = "split"
    elif abs(m_low) <= bar and abs(m_high) <= bar:
        outcome = "met"
    elif (m_low > bar and m_high > bar) or (m_low < -bar and m_high < -bar):
        outcome = "not met"
    else:
        outcome = "split"
    return {"m_low": m_low, "m_high": m_high, "n_x": len(low), "censored_below": n_below,
            "censored_above": n_above, "five_percent_rule": rule, "outcome": outcome,
            "median_x_inside": median(inside_x), "half_width_x": half_width_of_x(scored, radii),
            "n_finite_x": len(inside_x)}


def decide_over_five(flags):
    if all(flags):
        return "met"
    if not any(flags):
        return "not met"
    return "not decided"


def t1_of_form(scored, radii5, n_failed, bar):
    evals = [t1_evaluation(scored, [r[i] for r in radii5], n_failed, bar) for i in range(5)]
    outs = [e["outcome"] for e in evals]
    if all(o == "met" for o in outs):
        word = "met"
    elif all(o == "not met" for o in outs):
        word = "not met"
    elif outs[0] == "split":
        word = "uninformative"          # condition 3 of protocol 8.8
    else:
        word = "not decided"
    e1 = evals[0]
    side = None
    factor = None
    if e1["m_low"] is not None and e1["m_high"] is not None and e1["n_x"] > 0:
        a_low, a_high = abs(e1["m_low"]), abs(e1["m_high"])
        side = "too strict" if e1["m_low"] > 0 else ("too generous" if e1["m_high"] < 0 else None)
        factor = 10.0 ** min(a_low, a_high)
    return {"evaluations": evals, "word": word, "side": side, "factor": factor,
            "factor_at_least": (e1["m_low"] != e1["m_high"]) if factor is not None else None}


def spread_of(scored):
    logs = [math.log10(o.rho50) for o in scored if o.code == 0]
    p16 = percentile(logs, 16.0)
    p84 = percentile(logs, 84.0)
    s = None if p16 is None else p84 - p16
    return {"s": s, "p16": p16, "p84": p84, "inside": len(logs)}


def c0_of(scored, ladder):
    cuts = [ladder[0] / 2.0]
    for a, b in zip(ladder[:-1], ladder[1:]):
        cuts.append(math.sqrt(a * b))
    cuts.append(2.0 * ladder[-1])
    best_cut, best = None, -1
    for c in cuts:
        k = sum(o.right(c) for o in scored)
        if k > best:
            best, best_cut = k, c
    return {"cut": best_cut, "right": best, "near_pairs": sum(len(o.near) for o in scored)}


def half_width(scored, radii):
    logs = [math.log10(o.rho50) for o, p in zip(scored, radii) if p is not None and o.code == 0]
    if not logs:
        return None
    return 0.5 * (percentile(logs, 84.0) - percentile(logs, 16.0))


def half_width_of_x(scored, radii):
    xs = [math.log10(o.rho50 / p) for o, p in zip(scored, radii) if p is not None and o.code == 0]
    if not xs:
        return None
    return 0.5 * (percentile(xs, 84.0) - percentile(xs, 16.0))


def t2_of_form(scored, radii5, c0, spread, bar, min_spread):
    n_pairs = c0["near_pairs"]
    evals = []
    for i in range(5):
        radii = [r[i] for r in radii5]
        right = sum(o.right(p) for o, p in zip(scored, radii))
        if n_pairs > 0:
            d = (right - c0["right"]) / n_pairs
            met = d >= bar
        else:
            d = None
            met = False
        hw_r_i, hw_x_i = half_width(scored, radii), half_width_of_x(scored, radii)
        evals.append({"right_form": right, "right_C0": c0["right"], "near_pairs": n_pairs,
                      "difference": d, "meets": met, "half_width_log10_rho50": hw_r_i,
                      "half_width_ratio": (hw_x_i / hw_r_i) if (hw_x_i is not None and hw_r_i not in (None, 0.0)) else None})
    inside = spread["inside"]
    few = inside < 2 or any(e["half_width_log10_rho50"] is None or e["half_width_log10_rho50"] == 0.0
                             for e in evals)
    if few:
        word, reason, read = "could not be tested", "few radii", "none"
    elif spread["s"] is None or spread["s"] < min_spread:
        word, reason, read = "could not be tested", "narrow set", "none"
    else:
        word, reason, read = decide_over_five([e["meets"] for e in evals]), None, "first form"
    e1 = evals[0]
    window = (n_pairs > 0 and (e1["right_form"] - e1["right_C0"]) >= 0
              and 100 * (e1["right_form"] - e1["right_C0"]) <= 6 * n_pairs)
    hw_x = half_width_of_x(scored, [r[0] for r in radii5])
    hw_r = evals[0]["half_width_log10_rho50"]
    ratio = None
    if hw_x is not None and hw_r not in (None, 0.0):
        ratio = hw_x / hw_r
    return {"evaluations": evals, "word": word, "reason": reason, "read": read,
            "within_0.03_of_the_bar": bool(window and read == "first form"),
            "difference_in_the_window_on_whole_numbers": bool(window), "half_width_ratio_no_verdict": ratio}


# ------------------------------- T3: the two opponents (8.4) --------------------------

def transform(value, how):
    if how == "id":
        return value
    if how == "log10":
        return math.log10(value)
    if how == "abs":
        return abs(value)
    if how == "sign":
        return 1.0 if value > 0 else (-1.0 if value < 0 else 0.0)
    raise Refuse("unknown transform %r" % (how,))


def label_value(o, col, how):
    v = fnum(o.row.get(col))
    if v is None or not math.isfinite(v):
        raise Refuse("label %s of orbit %s is not a finite number" % (col, o.id))
    return transform(v, how)


def standardise(fit_vals, own):
    """Standardise over the fitted orbits (divisor n); a label of deviation 0 becomes 0."""
    arr = np.asarray(fit_vals, dtype=float)
    mean = arr.mean(axis=0)
    sd = arr.std(axis=0)
    zf = np.zeros_like(arr)
    zo = np.zeros(arr.shape[1])
    for j in range(arr.shape[1]):
        if sd[j] > 0:
            zf[:, j] = (arr[:, j] - mean[j]) / sd[j]
            zo[j] = (own[j] - mean[j]) / sd[j]
    return zf, zo


def design_row(z, extra, design):
    """One row of rule Q's design."""
    z = list(z)
    if design in ("quadratic", "quadratic_plus_sign"):
        row = [1.0] + z
        k = len(z)
        for a in range(k):
            for b in range(a, k):
                row.append(z[a] * z[b])
        if design == "quadratic_plus_sign":
            s = extra["sign"]
            row += [s, s * z[2]]
        return row
    if design == "linear_class_signs":
        return [1.0] + z + list(extra["indicators"]) + list(extra["signs"])
    raise Refuse("unknown design %r" % (design,))


def q_extra(o, q):
    design = q["design"]
    if design == "quadratic_plus_sign":
        col, how = q["sign"]
        s = label_value(o, col, how)
        if s not in (1.0, -1.0):
            raise Refuse("sign column %s of orbit %s holds %r" % (col, o.id, s))
        return {"sign": s}
    if design == "linear_class_signs":
        cls = o.row.get(q["class"]["column"])
        if cls not in q["class"]["levels"]:
            raise Refuse("class value %r of orbit %s is not a level of the config" % (cls, o.id))
        ind = [1.0 if cls == lev else 0.0 for lev in q["class"]["indicators_for"]]
        signs = []
        for col, how in q["signs"]:
            s = label_value(o, col, how)
            if s not in (1.0, -1.0):
                raise Refuse("sign column %s of orbit %s holds %r" % (col, o.id, s))
            signs.append(s)
        return {"indicators": ind, "signs": signs}
    return {}


def rule_n_predict(o, fitted, logs, n_cfg):
    cols = n_cfg["x"]
    k = int(n_cfg.get("k", 6))
    fit_vals = [[label_value(f, c, h) for c, h in cols] for f in fitted]
    own = [label_value(o, c, h) for c, h in cols]
    zf, zo = standardise(fit_vals, own)
    pool = list(range(len(fitted)))
    wc = n_cfg.get("within_class")
    if wc:
        same = [i for i in pool if fitted[i].row.get(wc) == o.row.get(wc)]
        if len(same) >= int(n_cfg.get("within_class_min_fitted", 7)):
            pool = same
    dist = [(math.sqrt(float(np.sum((zf[i] - zo) ** 2))), i) for i in pool]
    dist.sort(key=lambda t: t[0])          # stable: equal distances stay in draw order
    take = [i for _, i in dist[:k]]
    return sum(logs[i] for i in take) / len(take)


def rule_q_predict(o, fitted, logs, q_cfg, pred_n):
    cols = q_cfg["x"]
    p = int(q_cfg["n_coefficients"])
    if len(fitted) < p + 1:
        return pred_n, True
    fit_vals = [[label_value(f, c, h) for c, h in cols] for f in fitted]
    own = [label_value(o, c, h) for c, h in cols]
    zf, zo = standardise(fit_vals, own)
    a = np.array([design_row(zf[i], q_extra(fitted[i], q_cfg), q_cfg["design"])
                  for i in range(len(fitted))], dtype=float)
    if a.shape[1] != p:
        raise Refuse("design has %d columns, config says %d coefficients" % (a.shape[1], p))
    if np.linalg.matrix_rank(a) < p:
        return pred_n, True
    coef = np.linalg.lstsq(a, np.asarray(logs, dtype=float), rcond=None)[0]
    row = np.array(design_row(zo, q_extra(o, q_cfg), q_cfg["design"]), dtype=float)
    return float(row @ coef), False


def opponents_of(scored, t3_cfg):
    """Predictions of rule Q and rule N for every scored orbit, each without that orbit."""
    inside = [o for o in scored if o.code == 0]
    if len(inside) < 2:
        return None
    pq, pn, took = [], [], 0
    for o in scored:
        fitted = [f for f in inside if f is not o]
        logs = [math.log10(f.rho50) for f in fitted]
        n_pred = rule_n_predict(o, fitted, logs, t3_cfg["rule_N"])
        q_pred, took_n = rule_q_predict(o, fitted, logs, t3_cfg["rule_Q"], n_pred)
        took += 1 if took_n else 0
        pq.append(q_pred)
        pn.append(n_pred)
    right_q = sum(o.right(10.0 ** v) for o, v in zip(scored, pq))
    right_n = sum(o.right(10.0 ** v) for o, v in zip(scored, pn))
    chosen = "Q" if right_q >= right_n else "N"
    return {"chosen": chosen, "right_Q": right_q, "right_N": right_n,
            "right": right_q if chosen == "Q" else right_n,
            "rule_Q_took_rule_N_on": took, "rule_Q_took_rule_N_on_every_scored_orbit": took == len(scored),
            "fitted_orbits_inside_the_ladder": len(inside),
            "log10_radius_Q": pq, "log10_radius_N": pn}


def t3_of_form(scored, radii5, opp, band, withdrawn):
    if opp is None:
        return {"evaluations": [], "word": "could not be tested"}
    n_pairs = sum(len(o.near) for o in scored)
    evals = []
    for i in range(5):
        right = sum(o.right(r[i]) for o, r in zip(scored, radii5))
        if n_pairs > 0:
            d = (right - opp["right"]) / n_pairs
        else:
            d = None
        if withdrawn or band is None:
            w = "not read"
        elif d is None:
            w = "level"
        elif d >= band:
            w = "ahead"
        elif d <= -band:
            w = "behind"
        else:
            w = "level"
        evals.append({"right_form": right, "right_opponent": opp["right"], "near_pairs": n_pairs,
                      "difference": d, "word": w})
    words = set(e["word"] for e in evals)
    word = evals[0]["word"] if len(words) == 1 else "not decided"
    return {"evaluations": evals, "word": word}


T3_SHORT = {"ahead": "ahead", "level": "level", "behind": "behind", "not decided": "not decided",
            "could not be tested": "not tested", "not read": "not read"}


def word_and_class(t1, t2, t3):
    """The word table of protocol 9.1 (with the row of the withdrawn words of lock section 6)."""
    if t1 == "uninformative":
        return "uninformative", "out"
    if t1 == "not decided":
        return "size not decided", "out"
    if t1 == "not met":
        return "not met", "X"
    if t2 == "not met":
        return "size only: order tested and missed", "O-"
    if t2 == "could not be tested":
        return "size only: order could not be tested", "O?"
    if t2 == "not decided":
        return "size only: order not decided", "O?"
    if t3 == "ahead":
        return "met in full", "O+"
    return "size and order, " + T3_SHORT[t3], "O+"


def bars_of_form(scored, radii5, n_failed, c0, spread, opp, cfg, t3_cfg):
    b = cfg["bars"]
    t1 = t1_of_form(scored, radii5, n_failed, b["T1_abs_median_x_max"])
    t2 = t2_of_form(scored, radii5, c0, spread, b["T2_min_difference"], b["T2_min_spread_decades"])
    out = {"T1": t1, "T2": t2}
    if t3_cfg is not None:
        out["T3"] = t3_of_form(scored, radii5, opp, t3_cfg.get("band"),
                               bool(t3_cfg.get("words_ahead_and_behind_withdrawn")))
    return out


# --------------------------------------------------------------------------------------
# checks of checksums (protocol 13.5)
# --------------------------------------------------------------------------------------

def manifest_lines(path):
    out = {}
    with open(path) as f:
        for line in f:
            line = line.rstrip("\n")
            if not line.strip():
                continue
            sha, name = line[:64], line[66:]
            out[name] = sha
    return out


def last_stage_info(folder, stage):
    path = os.path.join(folder, "stages.jsonl")
    info = None
    if os.path.exists(path):
        with open(path) as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                d = json.loads(line)
                if d.get("stage") == stage and isinstance(d.get("info"), dict):
                    info = d["info"]
    return info


class Checks:
    def __init__(self):
        self.rows = []

    def add(self, what, stated, found):
        ok = (stated == found)
        self.rows.append({"check": what, "stated": stated, "found": found, "equal": ok})
        return ok

    def note(self, what, text):
        self.rows.append({"check": what, "note": text, "equal": None})

    def failed(self):
        return [r for r in self.rows if r["equal"] is False]


def check_set_files(folder, name, cfg, anchor, anchor_sha, manifest, checks):
    """Every table read against the checksum that the run's own record states, where one exists."""
    tag = "set %s: " % name
    seal_path = os.path.join(folder, "predictions.sha256")
    seal = None
    if os.path.exists(seal_path):
        lines = []
        with open(seal_path) as f:
            for line in f:
                if line.startswith("#") or not line.strip():
                    continue
                lines.append(line.rstrip("\n"))
        stated = {ln[66:]: ln[:64] for ln in lines}
        seal = hashlib.sha256("".join(ln + "\n" for ln in lines).encode()).hexdigest()
        for fname in ("predictions.csv", "selection.json"):
            checks.add(tag + fname + " against line of predictions.sha256", stated.get(fname),
                       sha256_file(os.path.join(folder, fname)))
        sel = read_json(os.path.join(folder, "selection.json"))
        nb = cfg["neighbours"]
        text = json.dumps({"set": name, "rho_ladder": sel["ladder"]["rho_ladder"],
                           "n_neighbours": nb["n_per_rung"], "n_periods": nb["n_periods"],
                           "mid": nb["mid"]}, sort_keys=True) + "\n"
        checks.add(tag + "ladder of selection.json against line 'ladder' of predictions.sha256",
                   stated.get("ladder"), hashlib.sha256(text.encode()).hexdigest())
        if manifest is not None:
            for fname in ("experiments/132_round4_rule/r4_rule.py",
                          "experiments/136_round4_second_code/code/r4second.py",
                          "experiments/132_round4_rule/RULE_TEXT_ROUND4.md"):
                checks.add(tag + "seal line of " + fname + " against the manifest",
                           manifest.get(fname), stated.get(fname))
        if anchor is not None:
            checks.add(tag + "seal (SHA-256 of the nine lines) against seals_anchor.json",
                       anchor.get("seals", {}).get(name), seal)
    else:
        checks.note(tag + "predictions.sha256", "no such file: predictions.csv and selection.json have no stated checksum")
    meta_path = os.path.join(folder, "tables_meta.json")
    if os.path.exists(meta_path):
        meta = read_json(meta_path)
        for fname in ("orbit_table.csv", "share_curves.csv"):
            checks.add(tag + fname + " against tables_meta.json", meta.get("sha256", {}).get(fname),
                       sha256_file(os.path.join(folder, fname)))
        if seal is not None:
            checks.add(tag + "seal of tables_meta.json against the seal formed here", meta.get("seal"), seal)
        if anchor_sha is not None:
            checks.add(tag + "anchor_sha256 of tables_meta.json against seals_anchor.json",
                       meta.get("anchor_sha256"), anchor_sha)
    else:
        checks.note(tag + "tables_meta.json", "no such file: orbit_table.csv and share_curves.csv have no stated checksum")
    info = last_stage_info(folder, "tables")
    if info:
        if "orbit_table_sha256" in info:
            checks.add(tag + "orbit_table.csv against the last record of stage tables in stages.jsonl",
                       info["orbit_table_sha256"], sha256_file(os.path.join(folder, "orbit_table.csv")))
        if "share_curves_sha256" in info:
            checks.add(tag + "share_curves.csv against the last record of stage tables in stages.jsonl",
                       info["share_curves_sha256"], sha256_file(os.path.join(folder, "share_curves.csv")))
    return seal


def check_horizon_files(folder, name, checks):
    tag = "set %s: " % name
    info = last_stage_info(folder, "horizon_plan")
    if info and "horizon_plan_sha256" in info:
        checks.add(tag + "horizon_plan.json against the last record of stage horizon_plan",
                   info["horizon_plan_sha256"], sha256_file(os.path.join(folder, "horizon_plan.json")))
    else:
        checks.note(tag + "horizon_plan.json", "no stated checksum found")
    info = last_stage_info(folder, "horizon_tables")
    if info and isinstance(info.get("sha256"), dict):
        for fname, sha in info["sha256"].items():
            checks.add(tag + fname + " against the last record of stage horizon_tables", sha,
                       sha256_file(os.path.join(folder, fname)))
    else:
        checks.note(tag + "horizon tables", "no stated checksum found")


# --------------------------------------------------------------------------------------
# one set
# --------------------------------------------------------------------------------------

def load_main_orbits(folder, name, cfg, warnings):
    """Selected orbits from the sealed predictions, completeness from the orbit table,
    shares from share_curves.csv (which = final)."""
    sel = read_json(os.path.join(folder, "selection.json"))
    ladder = [float(v) for v in sel["ladder"]["rho_ladder"]]
    pred = read_csv(os.path.join(folder, "predictions.csv"))
    table = {r["orbit_id"]: r for r in read_csv(os.path.join(folder, "orbit_table.csv"))}
    curves = {}
    for r in read_csv(os.path.join(folder, "share_curves.csv")):
        if r["which"] != "final":
            continue
        curves.setdefault(r["orbit_id"], {})[int(r["rho_index"])] = r
    n_per = int(cfg["neighbours"]["n_per_rung"])
    b = cfg["bars"]
    out = []
    for row in pred:
        oid = row["orbit_id"]
        trow = table.get(oid)
        if trow is None:
            warnings.append("set %s: orbit %s of predictions.csv has no row in orbit_table.csv" % (name, oid))
            complete = False
        else:
            complete = flag(trow.get("complete"))
            for col in ("P_R", "P_V", "P_R_second", "P_V_second", "P_R_cloud2", "P_V_cloud2", "role",
                        "deciding", "cloud2_missing", "mu"):
                if col in row and col in trow and row[col] != trow[col]:
                    warnings.append("set %s: orbit %s: column %s differs between predictions.csv and orbit_table.csv"
                                    % (name, oid, col))
        rec = {"id": oid, "row": row, "table_row": trow, "complete": complete, "orbit": None,
               "role": row.get("role"), "deciding": flag(row.get("deciding"))}
        cur = curves.get(oid, {})
        full = all(j in cur for j in range(len(ladder)))
        if full:
            counts = []
            for j in range(len(ladder)):
                c = cur[j]
                rho = float(c["rho"])
                if abs(rho - ladder[j]) > 1e-12 * ladder[j]:
                    warnings.append("set %s: orbit %s: rung %d of share_curves.csv is %r, ladder has %r"
                                    % (name, oid, j, rho, ladder[j]))
                counts.append((int(float(c["n_regular_v2"])), int(float(c["n"]))))
                sv = fnum(c.get("share_v2"))
                if sv is not None and counts[-1][1] > 0 and abs(sv - counts[-1][0] / counts[-1][1]) > 1e-12:
                    warnings.append("set %s: orbit %s: share_v2 of rung %d is not n_regular_v2 / n" % (name, oid, j))
            sampled_all = all(c[1] == n_per for c in counts)
            rec["all_rungs_sampled_in_full"] = sampled_all
            if complete:
                if not sampled_all:
                    warnings.append("set %s: orbit %s is complete in orbit_table.csv, and a rung of "
                                    "share_curves.csv has not %d neighbours" % (name, oid, n_per))
                if all(c[1] > 0 for c in counts):
                    rec["orbit"] = Orbit(oid, row, ladder, counts, b["near_pair_half_width_decades"],
                                         b["near_pair_tolerance"])
        else:
            rec["all_rungs_sampled_in_full"] = False
            if complete:
                warnings.append("set %s: orbit %s is complete in orbit_table.csv and has no full share curve"
                                % (name, oid))
        out.append(rec)
    return sel, ladder, out


def rho50_check(recs, name):
    """rho_50 and code formed here against the table of the stages (protocol 4.4)."""
    diffs = []
    n = 0
    for rec in recs:
        o, t = rec["orbit"], rec["table_row"]
        if o is None or t is None:
            continue
        tv = fnum(t.get("rho50_v2_final"))
        tc = fnum(t.get("rho50_code_v2_final"))
        if tv is None or tc is None:
            continue
        n += 1
        if int(tc) != o.code or abs(tv - o.rho50) > 1e-9 * abs(tv):
            diffs.append({"orbit": o.id, "table": [tv, int(tc)], "formed_here": [o.rho50, o.code]})
    return {"orbits_compared": n, "differences": diffs}


def analyse_set(name, cfg, folder, warnings, plan_of_set):
    set_cfg = cfg["sets"][name]
    plays = set_cfg["plays"]
    out = {"version": VERSION, "set": name, "plays": plays}
    nr = os.path.join(folder, "not_run.json")
    if os.path.exists(nr):
        d = read_json(nr)
        out.update({"run": False, "why_not_run": d.get("why")})
        return out, None
    out["run"] = True
    sel, ladder, recs = load_main_orbits(folder, name, cfg, warnings)
    b = cfg["bars"]
    t_own = float(cfg["tolerance"]["T_own"])
    t_text = float(cfg["tolerance"]["T_text"])
    plan = (sel.get("effective_plan") or {}).get("sets", {}).get(name) or plan_of_set or {}
    limit1 = plan.get("condition_1_min_deciding_scored")
    if limit1 is None:
        u = cfg["uninformative"]["condition_1_min_deciding_scored"]
        limit1 = u["K_and_U4"] if plays in ("K", "U4") else u["quota_64"]
        warnings.append("set %s: no effective plan in selection.json; limit of condition 1 taken as %d" % (name, limit1))
    n_failed = int((sel.get("for_the_sentences") or {}).get("predict_failed_not_linearly_unstable", 0) or 0)

    for rec in recs:
        if rec["orbit"] is not None:
            for X in FORMS:
                rec["orbit"].radii[X] = eval_radii(rec["row"], X, t_own)

    deciding = [r for r in recs if r["deciding"]]
    scored = [r["orbit"] for r in deciding if r["complete"] and r["orbit"] is not None]
    tech = [r["id"] for r in deciding if not (r["complete"] and r["orbit"] is not None)]

    # ---- counts
    counts = {
        "selected": len(recs),
        "by_role": {},
        "deciding": len(deciding),
        "deciding_scored": len(scored),
        "technical_failures": len(tech),
        "technical_failure_ids": tech,
        "radii_inside_the_ladder": sum(1 for o in scored if o.code == 0),
        "radii_censored_below": sum(1 for o in scored if o.code == -1),
        "radii_censored_above": sum(1 for o in scored if o.code == 1),
        "near_pairs": sum(len(o.near) for o in scored),
        "failed_predictions_in_the_5_percent_rule": n_failed,
    }
    for r in recs:
        counts["by_role"][r["role"]] = counts["by_role"].get(r["role"], 0) + 1
    tail_above = cfg["flags"]["tail_share_at_top_rung_above"]
    n_tail = n_rec = 0
    n_tail_tab = n_rec_tab = 0
    flag_diff = []
    for r in recs:
        o = r["orbit"]
        if o is None:
            continue
        tl, rc = flags_of(o.rungs, o.counts, o.code, o.cross, tail_above)
        if r["deciding"]:
            n_tail += tl
            n_rec += rc
        t = r["table_row"] or {}
        if r["deciding"] and r["complete"]:
            n_tail_tab += 1 if flag(t.get("tail")) else 0
            n_rec_tab += 1 if flag(t.get("recrossing")) else 0
        if (fnum(t.get("tail")) is not None and int(fnum(t.get("tail"))) != tl) or \
           (fnum(t.get("recrossing")) is not None and int(fnum(t.get("recrossing"))) != rc):
            flag_diff.append({"orbit": o.id, "table": [t.get("tail"), t.get("recrossing")], "formed_here": [tl, rc]})
    counts["flags_deciding_scored"] = {"tail": n_tail, "recrossing": n_rec}
    counts["flags_deciding_scored_as_the_orbit_table_holds_them"] = {"tail": n_tail_tab, "recrossing": n_rec_tab}
    counts["flags_tail_recrossing_differ_from_table"] = flag_diff
    counts["abstentions_per_evaluation"] = {
        X: [sum(1 for o in scored if o.radii[X][i] is None) for i in range(5)] for X in FORMS}
    counts["by_group"] = {}
    for r in recs:
        g = r["row"].get("group")
        counts["by_group"][g] = counts["by_group"].get(g, 0) + 1
    sealed_flags = {}
    for label, col in (("large displacement (form R)", "large_displacement_R"), ("large displacement (form V)", "large_displacement_V"),
                       ("ill-conditioned (form R)", "ill_conditioned_R"), ("ill-conditioned (form V)", "ill_conditioned_V"),
                       ("second code beyond T_text", "second_beyond_T_text"), ("seed-2 cloud without a value", "cloud2_missing")):
        sealed_flags[label] = (sum(1 for o in scored if flag(o.row.get(col)))
                               if all(col in o.row for o in scored) and scored else (0 if not scored else None))
    counts["flags_of_the_sealed_columns_deciding_scored"] = sealed_flags
    counts["infinite_base_radius"] = {
        X: (sum(1 for o in scored if (fnum(o.row.get(base)) is not None and math.isinf(fnum(o.row.get(base)))))
            if all(base in o.row for o in scored) else None)
        for X, base in (("R", "rho_geo"), ("V", "rho_res"))}
    counts["selection_counts"] = sel.get("for_the_sentences") or {}
    out["counts"] = counts
    out["ladder"] = ladder
    out["evaluation_factors"] = [1.0 - t_own, 1.0 + t_own]
    out["files_sha256"] = {f: sha256_file(os.path.join(folder, f)) for f in
                           ("predictions.csv", "selection.json", "orbit_table.csv", "share_curves.csv")}
    out["files_sha256"]["config"] = sha256_file(cfg["__path__"])
    out["rho50_check_against_table"] = rho50_check(recs, name)

    # ---- second code against the library (protocol 7.2)
    asked = beyond = one_code = both_codes = one_form_alone = 0
    rel_diff_differs = []
    largest = None
    for r in recs:
        row = r["row"]
        if row.get("second_status") in (None, "", "not_asked"):
            continue
        asked += 1
        d = None
        gives = [False, False]
        for X in FORMS:
            pl = finite_radius(row.get("P_" + X))
            ps = finite_radius(row.get("P_" + X + "_second"))
            gives[0] = gives[0] or pl is not None
            gives[1] = gives[1] or ps is not None
            if pl is not None and ps is not None:
                dx = abs(ps / pl - 1.0)
                d = dx if d is None else max(d, dx)
        if gives[0] != gives[1]:
            one_code += 1
        if gives[0] and gives[1]:
            both_codes += 1
        if (finite_radius(row.get("P_R")) is None) != (finite_radius(row.get("P_V")) is None) or \
                (finite_radius(row.get("P_R_second")) is None) != (finite_radius(row.get("P_V_second")) is None):
            one_form_alone += 1
        if d is not None:
            largest = d if largest is None else max(largest, d)
            if d > t_text:
                beyond += 1
            stated = fnum(row.get("second_rel_diff"))
            if stated is not None and abs(stated - d) > 1e-9 * max(abs(stated), abs(d)) and abs(stated - d) > 1e-15:
                rel_diff_differs.append({"orbit": r["id"], "column": stated, "formed_here": d})
    out["second_code"] = {"asked": asked, "beyond_T_text": beyond, "only_one_code_gives_a_radius": one_code,
                          "both_codes_give_a_radius": both_codes,
                          "orbits_on_which_one_form_alone_has_a_radius_in_a_code": one_form_alone,
                          "largest_relative_difference": largest,
                          "deviation_more_than_5_percent_beyond_T_text": 20 * beyond > asked,
                          "second_rel_diff_column_differs": rel_diff_differs}

    # ---- uninformative (protocol 8.8)
    cond1 = len(scored) < limit1
    cond2 = 10 * len(tech) > len(deciding)
    unin = {"condition_1": {"holds": cond1, "deciding_scored": len(scored), "limit": limit1},
            "condition_2": {"holds": cond2, "technical_failures": len(tech), "deciding": len(deciding)}}

    # ---- bars read on the set
    spread = spread_of(scored)
    c0 = c0_of(scored, ladder)
    t3_cfg = set_cfg.get("t3")
    opp = None
    if t3_cfg is not None:
        opp = opponents_of(scored, t3_cfg)
    out["spread"] = spread
    out["C0"] = c0
    if t3_cfg is not None:
        out["opponent"] = None if opp is None else dict(opp, band=t3_cfg.get("band"),
                                                        words_withdrawn=bool(t3_cfg.get("words_ahead_and_behind_withdrawn")))
    forms = {}
    for X in FORMS:
        radii5 = [o.radii[X] for o in scored]
        f = bars_of_form(scored, radii5, n_failed, c0, spread, opp, cfg, t3_cfg)
        k_cap = sum(1 for o in scored if flag(o.row.get("cap_binds_" + X)))
        f["cap_binds_orbits"] = k_cap
        f["cap_clause"] = 2 * k_cap > len(scored)
        forms[X] = f
    cond3 = {}
    if plays in ("N1", "N2", "N3"):
        for X in FORMS:
            cond3[X] = forms[X]["T1"]["evaluations"][0]["outcome"] == "split"
        unin["condition_3"] = cond3
    if cond1:
        unin["why"] = "fewer than %d deciding orbits were scored: %d" % (limit1, len(scored))
        unin["first_condition"] = 1
    elif cond2:
        unin["why"] = "more than 10 %% of the deciding orbits were technical failures: %d of %d" % (len(tech), len(deciding))
        unin["first_condition"] = 2
    elif cond3 and all(cond3.values()):
        unin["why"] = "its size bar was split between the low and the high median"
        unin["first_condition"] = 3
    else:
        unin["why"] = None
        unin["first_condition"] = None
    unin["set_uninformative_for_both_forms"] = unin["first_condition"] is not None
    out["uninformative"] = unin
    out["uninformative_first_condition_per_form"] = {
        X: (1 if cond1 else 2 if cond2 else 3 if cond3.get(X) else 0) for X in FORMS}
    out["uninformative_why_per_form"] = {
        X: (unin["why"] if (cond1 or cond2) else
            ("its size bar was split between the low and the high median" if cond3.get(X) else None)) for X in FORMS}

    if plays in ("N1", "N2", "N3"):
        for X in FORMS:
            f = forms[X]
            if cond1 or cond2:
                f["word"], f["class"] = "uninformative", "out"
            else:
                f["word"], f["class"] = word_and_class(f["T1"]["word"], f["T2"]["word"], f["T3"]["word"])
    out["forms"] = forms
    # version 2: two forms that both give no radius on an orbit count as the same there
    out["same_radius_on_every_deciding_orbit"] = bool(deciding) and all(
        finite_radius(r["row"].get("P_R")) == finite_radius(r["row"].get("P_V")) for r in deciding)
    out["same_radius_on_every_deciding_scored_orbit"] = bool(scored) and all(
        o.radii["R"][0] == o.radii["V"][0] for o in scored)
    # cells of the radius columns of the five evaluations that hold a value which is not a positive
    # finite number (0, inf, a text): the file format rules them out for a deciding orbit
    odd = []
    for r in deciding:
        for col in ("P_R", "P_V", "P_R_second", "P_V_second", "P_R_cloud2", "P_V_cloud2"):
            cell = (r["row"].get(col) or "").strip()
            if cell != "" and finite_radius(cell) is None:
                odd.append({"orbit": r["id"], "column": col, "cell": cell})
    out["radius_cells_of_deciding_orbits_that_are_not_empty_and_not_a_positive_finite_number"] = odd

    # ---- W (protocol 8.5)
    unstable = [r for r in recs if r["role"] == "linearly_unstable"]
    if plays == "N2":
        counted = [r for r in unstable if not flag(r["row"].get("hierarchical"))]
        apart = [r for r in unstable if flag(r["row"].get("hierarchical"))]
    else:
        counted, apart = unstable, []

    def w_counts(group):
        meas = [r for r in group if r["complete"] and r["orbit"] is not None]
        n = sum(len(r["orbit"].rungs) for r in meas)
        j = sum(1 for r in meas for reg, smp in r["orbit"].counts if 2 * reg >= smp)
        mus = [fnum(r["row"].get("mu")) for r in meas]
        e = b["W_multiplier_bins"]
        names = ["below %g" % e[0], "%g to %g" % (e[0], e[1]), "%g to %g" % (e[1], e[2]), "above %g" % e[2]]
        bins = {nm: {"orbits": 0, "pairs": 0, "pairs_at_half_or_more": 0} for nm in names}
        for r, mu in zip(meas, mus):
            if mu is None:
                continue
            if mu < e[0]:
                nm = names[0]
            elif mu < e[1]:
                nm = names[1]
            elif mu <= e[2]:
                nm = names[2]
            else:
                nm = names[3]
            bins[nm]["orbits"] += 1
            bins[nm]["pairs"] += len(r["orbit"].rungs)
            bins[nm]["pairs_at_half_or_more"] += sum(1 for reg, smp in r["orbit"].counts if 2 * reg >= smp)
        mus_ok = [m for m in mus if m is not None]
        return {"measured": len(meas), "left_out": len(group) - len(meas), "pairs_n": n, "pairs_j": j,
                "orbits_with_a_rung_at_half_or_more": sum(1 for r in meas if any(2 * reg >= smp for reg, smp in r["orbit"].counts)),
                "share": (j / n) if n > 0 else None,
                "mu_min": min(mus_ok) if mus_ok else None, "mu_max": max(mus_ok) if mus_ok else None,
                "bins": bins}

    w = w_counts(counted)
    if w["measured"] < int(b["W_min_orbits"]):
        w["word"] = "not testable"
    else:
        w["word"] = "met" if 10 * w["pairs_j"] <= w["pairs_n"] else "not met"
    if plays == "N2":
        w["hierarchical_linearly_unstable_reported_apart"] = w_counts(apart)
    out["W"] = w

    # ---- C on U4 (protocol 8.6)
    if plays == "U4":
        n_pairs = counts["near_pairs"]
        evals = []
        for i in range(5):
            rv = sum(o.right(o.radii["V"][i]) for o in scored)
            rr = sum(o.right(o.radii["R"][i]) for o in scored)
            d = (rv - rr) / n_pairs if n_pairs > 0 else None
            evals.append({"right_V": rv, "right_R": rr, "near_pairs": n_pairs,
                          "share_V": rv / n_pairs if n_pairs > 0 else None,
                          "share_R": rr / n_pairs if n_pairs > 0 else None,
                          "difference": d, "meets": d is not None and d >= b["C_min_difference"]})
        if cond1 or cond2:
            word = "uninformative"
        else:
            word = decide_over_five([e["meets"] for e in evals])
        out["C"] = {"evaluations": evals, "word": word}

    # ---- the control check on K (protocol 8.6)
    if plays == "K":
        ctl = {}
        for X in FORMS:
            evals = []
            for i in range(5):
                radii = [o.radii[X][i] for o in scored]
                xs = [math.log10(o.rho50 / p) for o, p in zip(scored, radii) if p is not None and o.code == 0]
                m = median(xs)
                rule = five_percent(scored, radii, n_failed)
                meets = (m is not None) and abs(m) <= b["K_abs_median_x_max"] and not rule["holds"]
                evals.append({"median_x": m, "n_x": len(xs), "five_percent_rule": rule, "meets": meets,
                              "censored": sum(1 for o in scored if o.code != 0)})
            if cond1 or cond2:
                word = "uninformative"
            else:
                word = {"met": "control as expected", "not met": "control not as expected",
                        "not decided": "control not decided"}[decide_over_five([e["meets"] for e in evals])]
            ctl[X] = {"evaluations": evals, "word": word}
        out["control"] = ctl

    # ---- hierarchical members of N2, reported apart (protocol 6.5)
    if plays == "N2":
        hier = [r["orbit"] for r in recs if r["role"] == "hierarchical_in_scope" and r["complete"] and r["orbit"] is not None]
        h = {"measured": len(hier), "radii_inside_the_ladder": sum(1 for o in hier if o.code == 0),
             "selected": sum(1 for r in recs if r["role"] == "hierarchical_in_scope")}
        for X in FORMS:
            low, high, ins = [], [], []
            for o in hier:
                p = o.radii[X][0]
                if p is None:
                    continue
                lo, hi = o.x_bounds(p)
                low.append(lo)
                high.append(hi)
                if o.code == 0:
                    ins.append(lo)
            h[X] = {"median_x_low": median(low), "median_x_high": median(high),
                    "median_x_inside_the_ladder": median(ins), "n_x": len(low), "n_finite_x": len(ins)}
        out["hierarchical_members"] = h

    # ---- readings with no verdict that are fixed without a resampling stream (protocol 8.9)
    nv = {}

    def single(radii):
        radii5 = [[p] * 5 for p in radii]
        f = bars_of_form(scored, radii5, n_failed, c0, spread, opp, cfg, t3_cfg)
        e = f["T1"]["evaluations"][0]
        r = {"T1": {"m_low": e["m_low"], "m_high": e["m_high"], "outcome": e["outcome"], "n_x": e["n_x"],
                    "n_finite_x": e["n_finite_x"], "median_x_inside": e["median_x_inside"], "half_width_x": e["half_width_x"]},
             "T2": {"right": f["T2"]["evaluations"][0]["right_form"],
                    "difference": f["T2"]["evaluations"][0]["difference"]},
             "n": len(scored), "without_a_finite_radius": sum(1 for p in radii if p is None),
             "radius_below_inside_above": [counts["radii_censored_below"], counts["radii_inside_the_ladder"],
                                           counts["radii_censored_above"]],
             "near_pairs": counts["near_pairs"], "right_C0": c0["right"],
             "share_right": (f["T2"]["evaluations"][0]["right_form"] / counts["near_pairs"]) if counts["near_pairs"] else None}
        if opp is not None:
            r["right_opponent"] = opp["right"]
        if "T3" in f and f["T3"]["evaluations"]:
            r["T3"] = {"difference": f["T3"]["evaluations"][0]["difference"], "word": f["T3"]["evaluations"][0]["word"]}
        return r

    if scored and all("rho_S2" in o.row for o in scored):
        nv["rho_S2"] = single([finite_radius(o.row.get("rho_S2")) for o in scored])
    fr = cfg.get("fixed_readings") or {}
    one = fr.get("one_radius_from_all_development_families")
    if one is not None and scored:
        nv["one_radius_from_all_development_families"] = dict(single([float(one)] * len(scored)), radius=float(one))
    lr = (fr.get("label_rule_fitted_on_pilot_orbits") or {}).get(plays)
    if lr is not None and scored:
        radii = []
        for o in scored:
            v = float(lr["intercept"])
            for (col, how), c in zip(lr["x"], lr["coefficients"]):
                v += float(c) * label_value(o, col, how)
            radii.append(10.0 ** v)
        nv["label_rule_fitted_on_pilot_orbits"] = single(radii)
    if scored:
        nv["forms_evaluation_1"] = {X: single([o.radii[X][0] for o in scored]) for X in FORMS}
        if counts["near_pairs"] > 0:
            nv["paired_difference_V_minus_R"] = (sum(o.right(o.radii["V"][0]) for o in scored)
                                                 - sum(o.right(o.radii["R"][0]) for o in scored)) / counts["near_pairs"]
    out["no_verdict"] = nv
    out["recheck"] = {
        "neighbours": sum(int(fnum((r["table_row"] or {}).get("n_recheck")) or 0) for r in recs),
        "labels_changed": sum(int(fnum((r["table_row"] or {}).get("n_recheck_label_changed")) or 0) for r in recs)}
    return out, {"sel": sel, "ladder": ladder, "recs": recs, "scored": scored}


# --------------------------------------------------------------------------------------
# the horizon part (protocol 10)
# --------------------------------------------------------------------------------------

def median_with_words(entries):
    """entries: (value, kind) with kind 'change', 'below' or 'above'.  Reading 6 of protocol 10.3."""
    vals = sorted(v for v, _ in entries)
    n = len(vals)
    if n == 0:
        return {"M": None, "M_words": None, "n": 0}
    m = median(vals)
    if n % 2 == 1:
        low_mid = up_mid = vals[n // 2]
    else:
        low_mid, up_mid = vals[n // 2 - 1], vals[n // 2]
    below = any(k == "below" and v >= low_mid for v, k in entries)
    above = any(k == "above" and v <= up_mid for v, k in entries)
    if below and not above:
        words = "at most"
    elif above and not below:
        words = "at least"
    elif below and above:
        words = "neither side"
    else:
        words = None
    return {"M": m, "M_words": words, "n": n}


def horizon_family(name, plays, folder, main, first_n, cfg, warnings):
    """Everything of one family of the horizon part, from its horizon tables."""
    plan = read_json(os.path.join(folder, "horizon_plan.json"))
    horizons = [int(h) for h in plan["horizons"]]
    final = horizons[-1]
    bound_h = [h for h in (8000, 32000) if h in horizons]
    ladder = main["ladder"]
    b = cfg["bars"]
    n_per = int(cfg["neighbours"]["n_per_rung"])
    main_orbit = {r["id"]: r for r in main["recs"]}
    nb = {}
    for r in read_csv(os.path.join(folder, "horizon_neighbours.csv")):
        nb.setdefault(r["orbit_id"], []).append(r)
    cur = {}
    for r in read_csv(os.path.join(folder, "share_curves_long.csv")):
        cur.setdefault(r["orbit_id"], {}).setdefault(int(float(r["horizon"])), {})[int(r["rho_index"])] = r
    table = {r["orbit_id"]: r for r in read_csv(os.path.join(folder, "horizon_table.csv"))}

    def lab(row, key):
        v = fnum(row.get(key))
        return None if v is None else int(v)

    orbits = []
    cnt = {"L": 0, "E": 0, "R": 0, "C": 0, "labels_2000_differ": 0, "labels_2000_compared": 0}
    plan_differs = []
    for po in plan["orbits"]:
        if int(po["rank"]) >= first_n:
            continue
        oid = po["id"]
        rec = main_orbit.get(oid)
        mo = rec["orbit"] if rec else None
        entry = {"id": oid, "rank": int(po["rank"]), "has_plan": bool(po.get("planned")), "scored": False,
                 "turns_band": (rec["row"].get("turns_band") if rec else None)}
        rows = nb.get(oid, [])
        # conditions b, c, d: sums over the neighbours of every planned orbit of the list in force
        for r in rows:
            r2000, rfin, rmain = lab(r, "regular_2000"), lab(r, "regular_%d" % final), lab(r, "regular_main_2000")
            if r2000 is not None and rfin is not None and r2000 == 1 and rfin == 0:
                cnt["L"] += 1
                if flag(r.get("energy_miss_final")):
                    cnt["E"] += 1
            rre = lab(r, "regular_final_recheck")
            if flag(r.get("rechecked")) and rre is not None and rfin is not None:
                cnt["R"] += 1
                if rre != rfin:
                    cnt["C"] += 1
            if r2000 is not None and rmain is not None:
                cnt["labels_2000_compared"] += 1
                if r2000 != rmain:
                    cnt["labels_2000_differ"] += 1
        if entry["has_plan"] and mo is not None:
            rung_idx = [int(j) for j in po["rungs"]]
            rungs = [ladder[j] for j in rung_idx]
            # the plan formed again by the rule of protocol 10.1, for a check
            if mo.code == 0:
                win = [j for j in range(len(ladder))
                       if -cfg["horizon"]["window_decades_below"] <= math.log10(ladder[j] / mo.rho50) <= cfg["horizon"]["window_decades_above"]]
                win.sort(key=lambda j: (abs(math.log10(ladder[j] / mo.rho50)), j))
                mine = sorted(set(win[:int(cfg["horizon"]["max_nearest_rungs"])]) | {mo.cross, mo.cross + 1})
                if mine != sorted(rung_idx):
                    plan_differs.append({"orbit": oid, "plan": rung_idx, "formed_here": mine})
            else:
                plan_differs.append({"orbit": oid, "plan": rung_idx, "formed_here": "no plan: the radius formed here is censored"})
            with_result = [r for r in rows if r.get("status") not in ("error", "missing", "", None)
                           and lab(r, "regular_%d" % final) is not None]
            per_rung = {}
            for r in with_result:
                per_rung.setdefault(int(r["rho_index"]), []).append(r)
            rows_full = all(len(per_rung.get(j, [])) == n_per for j in rung_idx) and len(with_result) == n_per * len(rung_idx)
            entry["long_runs_expected"] = n_per * len(rung_idx)
            entry["long_runs_with_a_result"] = len(with_result)
            entry["every_planned_long_run_has_a_row_with_a_result"] = rows_full
            # version 2: scored is read from the columns of horizon_table.csv (INTERFACE.md 5.6);
            # the count of rows above stays as a check
            trow0 = table.get(oid)
            if trow0 is not None and fnum(trow0.get("complete_long")) is not None:
                scored = flag(trow0.get("planned")) and flag(trow0.get("complete_long"))
                if scored and not rows_full:
                    warnings.append("set %s: orbit %s: complete_long of horizon_table.csv is 1 and horizon_neighbours.csv "
                                    "has not a row with a result for every planned long run; the orbit cannot be read "
                                    "here and is not scored" % (name, oid))
                    scored = False
            else:
                scored = rows_full
                warnings.append("set %s: orbit %s has no row with complete_long in horizon_table.csv; scored is formed "
                                "from the rows of horizon_neighbours.csv" % (name, oid))
            entry["scored"] = scored
            entry["rho50_2000_main"] = mo.rho50
            entry["lowest_planned_rho"] = rungs[0]
            entry["top_planned_rho"] = rungs[-1]
            if scored:
                at = {}
                for h in horizons:
                    counts = []
                    for j in rung_idx:
                        k = sum(1 for r in per_rung[j] if lab(r, "regular_%d" % h) == 1)
                        counts.append((k, n_per))
                        c = cur.get(oid, {}).get(h, {}).get(j)
                        if c is None or int(float(c["n_regular_v2"])) != k or int(float(c["n"])) != n_per:
                            warnings.append("set %s: orbit %s, horizon %d, rung %d: share_curves_long.csv differs "
                                            "from the count of horizon_neighbours.csv" % (name, oid, h, j))
                    ho = Orbit(oid, rec["row"], rungs, counts, b["near_pair_half_width_decades"], b["near_pair_tolerance"])
                    ho.radii = mo.radii
                    at[h] = ho
                    trow = table.get(oid, {})
                    tv, tc = fnum(trow.get("rho50_%d" % h)), fnum(trow.get("rho50_code_%d" % h))
                    if tv is not None and tc is not None and (int(tc) != ho.code or abs(tv - ho.rho50) > 1e-9 * abs(tv)):
                        warnings.append("set %s: orbit %s, horizon %d: rho_50 of horizon_table.csv (%r, code %d) differs "
                                        "from the one formed here (%r, code %d)" % (name, oid, h, tv, int(tc), ho.rho50, ho.code))
                entry["at"] = at
                entry["rho50_final"] = at[final].rho50
                entry["code_final"] = at[final].code
                # version 2: the radius at 2,000 periods is the one read on the planned rungs from the
                # labels of the long runs at 2,000 periods; the radius of the main runs stays as a check
                r2000 = at[2000].rho50
                entry["rho50_2000"] = r2000
                entry["code_2000"] = at[2000].code
                if at[2000].code != 0:
                    warnings.append("set %s: orbit %s: the radius at 2,000 periods read on the planned rungs is censored "
                                    "(code %d)" % (name, oid, at[2000].code))
                if abs(r2000 - mo.rho50) > 1e-9 * abs(mo.rho50):
                    warnings.append("set %s: orbit %s: the radius at 2,000 periods read on the planned rungs of the long "
                                    "runs (%r) differs from the radius of the main runs formed from share_curves.csv (%r)"
                                    % (name, oid, r2000, mo.rho50))
                codes = [at[h].code for h in bound_h]
                if any(c == -1 for c in codes):
                    entry["kind"] = "below"
                    entry["value"] = math.log10(rungs[0] / r2000)
                elif any(c == 1 for c in codes):
                    entry["kind"] = "above"
                    entry["value"] = math.log10(rungs[-1] / r2000)
                else:
                    entry["kind"] = "change"
                    entry["value"] = math.log10(at[final].rho50 / r2000)
                # H2 and H3 sums of this orbit
                steps = cfg["horizon"]["h2_steps"]
                net = []
                for h_a, h_b in steps:
                    if h_a in horizons and h_b in horizons:
                        lost = sum(1 for r in with_result if lab(r, "regular_%d" % h_a) == 1 and lab(r, "regular_%d" % h_b) == 0)
                        back = sum(1 for r in with_result if lab(r, "regular_%d" % h_a) == 0 and lab(r, "regular_%d" % h_b) == 1)
                        net.append(lost - back)
                    else:
                        net.append(None)
                entry["net_losses"] = net
                frac = cfg["horizon"]["h3_inner_fraction_of_rho50"]
                inner = [r for r in with_result if float(r["rho"]) <= frac * r2000 and lab(r, "regular_2000") == 1]
                entry["h3_n"] = len(inner)
                entry["h3_k"] = sum(1 for r in inner if lab(r, "regular_%d" % final) == 0)
            trow = table.get(oid)
            if trow is not None and fnum(trow.get("complete_long")) is not None \
                    and flag(trow.get("complete_long")) != rows_full:
                warnings.append("set %s: orbit %s: complete_long of horizon_table.csv is %s, and the rows of "
                                "horizon_neighbours.csv with a result are %d of %d planned long runs"
                                % (name, oid, trow.get("complete_long"), len(with_result), n_per * len(rung_idx)))
            if trow is not None and fnum(trow.get("planned")) is not None and flag(trow.get("planned")) != entry["has_plan"]:
                warnings.append("set %s: orbit %s: column planned of horizon_table.csv differs from horizon_plan.json" % (name, oid))
        orbits.append(entry)
    planned = len(orbits)
    n_scored = sum(1 for e in orbits if e["scored"])
    cond = {
        "a": {"holds": 4 * n_scored < 3 * planned, "scored": n_scored, "planned": planned},
        "b": {"holds": cnt["L"] > 0 and 20 * cnt["E"] > cnt["L"], "E": cnt["E"], "L": cnt["L"]},
        "c": {"holds": 50 * cnt["C"] > cnt["R"], "C": cnt["C"], "R": cnt["R"]},
        "d": {"holds": cnt["labels_2000_differ"] > 0, "differ": cnt["labels_2000_differ"],
              "compared": cnt["labels_2000_compared"]},
    }
    letters = [k for k in "abcd" if cond[k]["holds"]]
    return {"set": name, "plays": plays, "final_horizon": final, "horizons": horizons, "first_n": first_n,
            "orbits": orbits, "conditions": cond, "letters": letters, "enters": not letters,
            "plan_differs_from_the_rule_formed_here": plan_differs}


def h1_of(entries, final, limit):
    """entries: scored orbits (dicts with kind, value, set, turns_band)."""
    pairs = [(e["value"], e["kind"]) for e in entries]
    mw = median_with_words(pairs)
    n = len(entries)
    u_low = sum(1 for e in entries if e["kind"] == "below")
    u_high = sum(1 for e in entries if e["kind"] == "above")
    smaller = u_low + sum(1 for e in entries if e["kind"] == "change" and e["value"] < 0)
    larger = u_high + sum(1 for e in entries if e["kind"] == "change" and e["value"] > 0)
    equal = sum(1 for e in entries if e["kind"] == "change" and e["value"] == 0)
    k = u_low + u_high + sum(1 for e in entries if e["kind"] == "change" and abs(e["value"]) > 0.10)
    out = {"n": n, "smaller": smaller, "equal": equal, "larger": larger,
           "entered_with_a_bound": u_low + u_high, "bound_below": u_low, "bound_above": u_high,
           "M": mw["M"], "M_words": mw["M_words"],
           "factor": None if mw["M"] is None else 10.0 ** mw["M"],
           "changed_by_more_than_0.10_dex": k}
    if mw["M"] is None:
        out["word"] = None
    elif mw["M_words"] in ("at most", "neither side"):
        out["word"] = "beyond"
    else:
        out["word"] = "inside" if mw["M"] >= limit else "beyond"
    return out


def horizon_part(fams, cfg, warnings):
    """fams: dict played set -> result of horizon_family (or a dict with 'absent')."""
    out = {}
    main_fams = [p for p in ("N2", "N3") if p in fams]
    entering = [p for p in main_fams if fams[p].get("enters")]
    out["families_entering"] = [fams[p]["set"] for p in entering]
    out["left_out"] = {fams[p]["set"]: {"letters": fams[p]["letters"], "conditions": fams[p]["conditions"]}
                       for p in main_fams if not fams[p].get("enters")}
    out["conditions"] = {fams[p]["set"]: fams[p]["conditions"] for p in main_fams}
    limit = cfg["bars"]["H1_min_median_change_dex"]
    scored = []
    for p in entering:
        for e in fams[p]["orbits"]:
            if e["scored"]:
                scored.append(dict(e, set=fams[p]["set"], plays=p))
    if entering:
        h1 = h1_of(scored, 32000, limit)
        h1["per_set"] = {fams[p]["set"]: median_with_words([(e["value"], e["kind"]) for e in scored if e["plays"] == p])
                         for p in entering}
        h1["per_band_of_turns"] = {band: median_with_words([(e["value"], e["kind"]) for e in scored if e["turns_band"] == band])
                                   for band in ("20 to 40", "more than 40")}
        out["H1"] = h1
        # H2
        n1 = sum(e["net_losses"][0] for e in scored)
        n2 = sum(e["net_losses"][1] for e in scored)
        h2 = {"net_lost_2000_to_8000": n1, "net_lost_8000_to_32000": n2,
              "read": n1 >= int(cfg["horizon"]["h2_min_net_losses_first_step"])}
        if h2["read"]:
            h2["q"] = n2 / n1
            a = cfg["analysis"]
            n = len(scored)
            rng = np.random.default_rng([int(a["seed"]), 4])
            idx = rng.integers(0, n, size=(int(a["n_boot"]), n))
            l1 = np.array([e["net_losses"][0] for e in scored], dtype=np.int64)[idx].sum(axis=1)
            l2 = np.array([e["net_losses"][1] for e in scored], dtype=np.int64)[idx].sum(axis=1)
            qs = [INF if int(x1) <= 0 else int(x2) / int(x1) for x1, x2 in zip(l1, l2)]
            half = (100.0 - float(a["interval_level_percent"])) / 2.0
            lo, hi = percentile(qs, half), percentile(qs, 100.0 - half)
            h2["interval"] = [lo, hi]
            h2["resamples"] = int(a["n_boot"])
            h2["resamples_with_first_step_0_or_less"] = int(sum(1 for x in l1 if int(x) <= 0))
            if hi is not None and hi < 1:
                h2["word"] = "shrinking"
            elif lo is not None and lo >= 1:
                h2["word"] = "not shrinking"
            else:
                h2["word"] = "not decided"
        else:
            h2["q"] = None
            h2["word"] = "not read"
        out["H2"] = h2
        out["H3"] = {"n": sum(e["h3_n"] for e in scored), "k": sum(e["h3_k"] for e in scored)}
        # H4: T1, T2, T3 of both forms, evaluation 1, radii at 2,000 and at the final horizon
        h4 = {}
        for p in entering:
            fam = fams[p]
            t3_cfg = cfg["sets"][fam["set"]].get("t3")
            per_h = {}
            for h in (2000, fam["final_horizon"]):
                orbs = [e["at"][h] for e in fam["orbits"] if e["scored"]]
                spread = spread_of(orbs)
                c0 = c0_of(orbs, fam["ladder"])
                try:
                    opp = opponents_of(orbs, t3_cfg) if t3_cfg is not None else None
                except Refuse as exc:
                    opp = None
                    warnings.append("H4, set %s, horizon %d: %s" % (fam["set"], h, exc))
                fh = {"spread": spread, "C0": c0,
                      "opponent": None if opp is None else {k: opp[k] for k in ("chosen", "right_Q", "right_N", "right")}}
                for X in FORMS:
                    radii5 = [[o.radii[X][0]] * 5 for o in orbs]
                    f = bars_of_form(orbs, radii5, 0, c0, spread, opp, cfg, t3_cfg)
                    e1 = f["T1"]["evaluations"][0]
                    fx = {"T1": {"m_low": e1["m_low"], "m_high": e1["m_high"], "outcome": e1["outcome"], "n_x": e1["n_x"]},
                          "T2": {"right_form": f["T2"]["evaluations"][0]["right_form"],
                                 "difference": f["T2"]["evaluations"][0]["difference"], "word": f["T2"]["word"]}}
                    if "T3" in f and f["T3"]["evaluations"]:
                        fx["T3"] = {"difference": f["T3"]["evaluations"][0]["difference"],
                                    "word": f["T3"]["evaluations"][0]["word"]}
                    fh[X] = fx
                per_h[str(h)] = fh
            h4[fam["set"]] = {"orbits": sum(1 for e in fam["orbits"] if e["scored"]), "horizons": per_h}
        out["H4_no_verdict_per_family"] = h4
    else:
        out["uninformative"] = True
        out["reasons"] = {fams[p]["set"]: (fams[p]["letters"] or ["a"]) for p in main_fams}
    # N1, to 8,000 periods only, reported apart
    if "N1" in fams:
        fam = fams["N1"]
        sc = [dict(e, set=fam["set"], plays="N1") for e in fam["orbits"] if e["scored"]]
        n1 = {"set": fam["set"], "conditions": fam["conditions"], "letters": fam["letters"], "enters": fam["enters"]}
        if fam["enters"]:
            n1.update(h1_of(sc, fam["final_horizon"], limit))
        out["N1"] = n1
    return out


# --------------------------------------------------------------------------------------
# the conclusion (protocol 9.5 to 9.7; lock section 6 for the patterns A to E)
# --------------------------------------------------------------------------------------

PATTERN_NAMES = {"A": "order on both", "B": "size on both, order missed", "C": "size on both, order not settled",
                 "D": "no transfer", "E": "mixed", "F": "one set", "G": "nothing decided"}

COMBINATION = {
    "both": "Both registered forms reached the registered mark for transfer on {sets}. By the rule fixed before the test the campaign names form V as its rule: it also repairs the development misfit on set U and has a stated reason. Form R is the only one of the two that was fixed before set U was measured.",
    "V only": "Form V reached the registered mark for transfer on {sets}; form R did not ({pattern of R}). By the rule fixed before the test the campaign names form V as its rule. Form V was chosen in hindsight on the outcomes of round 3; this is its first prospective result.",
    "R only": "Form R reached the registered mark for transfer on {sets}; form V did not ({pattern of V}). By the rule fixed before the test the campaign names form R as its rule. The two changes of form chosen in hindsight did not reach the mark on these families.",
    "neither": "Neither registered form reached the registered mark for transfer ({pattern of R}; {pattern of V}). The campaign names no rule.",
}
ALWAYS = ("Two forms were read against the same bars on the same orbits; this raises the chance that at least one of them "
          "reaches a word by sampling alone, at most to twice the chance of one form, and not at all where the two forms "
          "give the same radius; no correction was made.")


def set_state(res, form, gate_text):
    """Class, word and the reason of a not-seen set for one form."""
    if res is None:
        return {"class": "out", "word": "not analysed", "run": False, "excused": False, "reason": "was not analysed"}
    if not res.get("run"):
        why = res.get("why_not_run")
        return {"class": "out", "word": "not run", "run": False, "excused": why == "gate",
                "reason": "was not run because the criteria of the horseshoe gate were not met (%s)" % gate_text
                if why == "gate" else "was not run (%s)" % why}
    un = res["uninformative"]
    f = res["forms"][form]
    if un["condition_1"]["holds"] or un["condition_2"]["holds"]:
        return {"class": "out", "word": "uninformative", "run": True, "excused": True,
                "reason": "was uninformative (%s)" % un["why"]}
    if f["class"] == "out":
        if f["T1"]["word"] == "uninformative":
            return {"class": "out", "word": "uninformative", "run": True, "excused": False,
                    "reason": "was uninformative (its size bar was split between the low and the high median)"}
        return {"class": "out", "word": f["word"], "run": True, "excused": False, "reason": "had no decided size bar"}
    return {"class": f["class"], "word": f["word"], "run": True, "excused": False, "reason": None}


def pattern_of(s1, s2):
    c1, c2 = s1["class"], s2["class"]
    lev1, lev2 = c1 != "out", c2 != "out"
    if lev1 and lev2:
        size_both = c1 in ("O-", "O?", "O+") and c2 in ("O-", "O?", "O+")
        if c1 == "O+" and c2 == "O+":
            return "A"
        if size_both and "O-" in (c1, c2):
            return "B"
        if size_both and "O?" in (c1, c2):
            return "C"
        if c1 == "X" and c2 == "X":
            return "D"
        return "E"
    if lev1 or lev2:
        return "F"
    return "G"


def conclude(cfg, results, horizon, cost, warnings):
    by_play = {}
    for name, res in results.items():
        by_play[cfg["sets"][name]["plays"]] = (name, res)
    gate_text = ((cfg["sets"].get(by_play["N1"][0], {}) if "N1" in by_play else {}).get("gate") or {}).get("criterion_text")
    out = {"version": VERSION, "sets": {}}
    for name, res in results.items():
        plays = cfg["sets"][name]["plays"]
        d = {"plays": plays, "run": bool(res.get("run"))}
        if not res.get("run"):
            d["why_not_run"] = res.get("why_not_run")
        else:
            d["uninformative_why"] = res["uninformative"]["why"]
            if plays in ("N1", "N2", "N3"):
                for X in FORMS:
                    st = set_state(res, X, gate_text)
                    d[X] = {"word": st["word"], "class": st["class"]}
        out["sets"][name] = d
    # control clauses
    k = by_play.get("K")
    clauses = {}
    for X in FORMS:
        if k is None or not k[1].get("run"):
            clauses[X] = {"control_word": "not run", "clause": "no decided reading"}
        else:
            w = k[1]["control"][X]["word"]
            clauses[X] = {"control_word": {"control as expected": "met", "control not as expected": "not met",
                                           "control not decided": "not decided", "uninformative": "uninformative"}[w],
                          "clause": {"control as expected": None, "control not as expected": "did not reproduce",
                                     "control not decided": "no decided reading", "uninformative": "no decided reading"}[w]}
    out["control_clauses"] = clauses
    # patterns, mark
    states = {}
    for X in FORMS:
        states[X] = {p: set_state(by_play[p][1] if p in by_play else None, X, gate_text) for p in ("N1", "N2")}
    out["patterns"], out["mark"] = {}, {}
    for X in FORMS:
        s1, s2 = states[X]["N1"], states[X]["N2"]
        letter = pattern_of(s1, s2)
        pat = {"letter": letter, "name": PATTERN_NAMES[letter], "classes": {"N1": s1["class"], "N2": s2["class"]}}
        if letter == "F":
            S, other, so, ss = ("N1", "N2", s2, s1) if s1["class"] != "out" else ("N2", "N1", s1, s2)
            pat["sentence"] = ("Only one set of a family that played no part gave a level for form %s: %s, where it was given "
                               "the word '%s'. Set %s %s; nothing is said about its family. A statement about one family is "
                               "not a statement about families in general." % (X, S, ss["word"], other, so["reason"]))
        elif letter == "G":
            pat["sentence"] = ("For form %s nothing is decided about families that played no part: set N1 %s; set N2 %s."
                               % (X, s1["reason"], s2["reason"]))
        out["patterns"][X] = pat
        counted = [p for p in ("N1", "N2") if not states[X][p]["excused"]]
        excused = {p: states[X][p]["reason"] for p in ("N1", "N2") if states[X][p]["excused"]}
        reached = bool(counted) and all(states[X][p]["class"] == "O+" for p in counted)
        out["mark"][X] = {"reached": reached, "sets_counted": counted, "sets_excused": excused,
                          "one_family_only": reached and letter == "F"}
    r, v = out["mark"]["R"]["reached"], out["mark"]["V"]["reached"]
    case = "both" if (r and v) else ("V only" if v else ("R only" if r else "neither"))
    named = {"both": "V", "V only": "V", "R only": "R", "neither": "none"}[case]

    def on_sets(X):
        if out["patterns"][X]["letter"] == "F":
            return "%s, on one family only" % out["mark"][X]["sets_counted"][0]
        return " and ".join(out["mark"][X]["sets_counted"])

    lead = "V" if case in ("both", "V only") else "R"
    sentence = COMBINATION[case]
    sentence = sentence.replace("{sets}", on_sets(lead) if case != "neither" else "")
    for X in FORMS:
        sentence = sentence.replace("{pattern of %s}" % X, "pattern %s, %s" % (out["patterns"][X]["letter"], out["patterns"][X]["name"]))
    out["combination"] = {"case": case, "sentence": sentence, "always_sentence": ALWAYS}
    out["named_rule"] = named
    out["same_radius_on_every_deciding_orbit"] = {n: r_.get("same_radius_on_every_deciding_orbit")
                                                  for n, r_ in results.items() if r_.get("run")}
    out["W"] = {n: r_["W"]["word"] for n, r_ in results.items() if r_.get("run")}
    out["C"] = {n: (r_["C"]["word"] if r_.get("run") else "not run") for n, r_ in results.items()
                if cfg["sets"][n]["plays"] == "U4"}
    out["K"] = {n: ({X: r_["control"][X]["word"] for X in FORMS} if r_.get("run") else "not run")
                for n, r_ in results.items() if cfg["sets"][n]["plays"] == "K"}
    out["horizon"] = horizon
    before = [int(c["cut"]) for c in (cfg.get("cost_rule") or {}).get("cuts_applied_before_the_freeze") or []]
    after = [int(c) for c in ((cost or {}).get("cuts_applied_after_the_main_runs") or [])]
    out["cuts_in_order"] = before + after
    out["cut_3_applied"] = 3 in before or 3 in after
    if cost is not None:
        out["cost"] = {"cuts_applied_after_the_main_runs": cost.get("cuts_applied_after_the_main_runs"),
                       "cuts_applied_before_the_freeze": cost.get("cuts_applied_before_the_freeze"),
                       "horizon_first_n": cost.get("horizon_first_n"),
                       "projection": (cost.get("terms") or {}).get("projection"),
                       "ceiling_cpu_hours": cost.get("ceiling_cpu_hours")}
    return out


# --------------------------------------------------------------------------------------
# command line
# --------------------------------------------------------------------------------------

def inside(path, folder):
    path = os.path.realpath(path)
    folder = os.path.realpath(folder)
    return path == folder or path.startswith(folder + os.sep)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--run-folder", required=True)
    ap.add_argument("--config", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--manifest", default=None, help="ROUND4_FREEZE_MANIFEST.txt, for a test run")
    ap.add_argument("--logbook", default=None, help="LOGBOOK.md: checks that the SHA-256 of the manifest, of the anchor "
                                                    "and every seal stand in its text (read only)")
    ap.add_argument("--compare", action="store_true")
    args = ap.parse_args(argv)

    if os.environ.get("RFI_UNSEAL_LOCKBOX"):
        raise SystemExit("RFI_UNSEAL_LOCKBOX is set: stop.")
    run = os.path.realpath(args.run_folder)
    outdir = os.path.realpath(args.out)
    if inside(outdir, run):
        raise SystemExit("refused: --out lies inside the run folder")
    if (os.sep + os.path.join("results", "137_round4_test") + os.sep) in (outdir + os.sep):
        raise SystemExit("refused: --out lies under results/137_round4_test")
    for mod in list(sys.modules.values()):
        f = getattr(mod, "__file__", None) or ""
        if "137_round4_test" in f:
            raise SystemExit("refused: a module of experiments/137_round4_test is loaded: %s" % f)

    cfg = read_json(args.config)
    cfg["__path__"] = os.path.realpath(args.config)
    cfg_sha = sha256_file(args.config)
    checks = Checks()
    warnings = []
    manifest = None
    if args.manifest:
        manifest = manifest_lines(args.manifest)
    anchor = None
    anchor_sha = None
    anchor_path = os.path.join(run, "seals_anchor.json")
    if os.path.exists(anchor_path):
        anchor = read_json(anchor_path)
        anchor_sha = sha256_file(anchor_path)
        checks.add("config_sha256 of seals_anchor.json against the config given", anchor.get("config_sha256"), cfg_sha)
        if manifest is not None:
            checks.add("config_sha256 of seals_anchor.json against the manifest line of experiments/137_round4_test/config_round4.json",
                       manifest.get("experiments/137_round4_test/config_round4.json"), anchor.get("config_sha256"))
            checks.add("manifest_sha256 of seals_anchor.json against the manifest given",
                       anchor.get("manifest_sha256"), sha256_file(args.manifest))
    else:
        checks.note("seals_anchor.json", "no such file in the run folder")
        if manifest is not None:
            raise SystemExit("refused: a test run (--manifest) without seals_anchor.json")
    if manifest is not None:
        checks.add("the config given against the manifest line of experiments/137_round4_test/config_round4.json",
                   manifest.get("experiments/137_round4_test/config_round4.json"), cfg_sha)

    logbook_text = None
    if args.logbook:
        with open(args.logbook) as f:
            logbook_text = f.read()
        if manifest is not None:
            checks.add("the SHA-256 of the manifest given stands in the logbook", True, sha256_file(args.manifest) in logbook_text)
        if anchor_sha is not None:
            checks.add("the SHA-256 of seals_anchor.json stands in the logbook", True, anchor_sha in logbook_text)
            for sname, seal_value in (anchor.get("seals") or {}).items():
                checks.add("the seal of set %s of seals_anchor.json stands in the logbook" % sname, True,
                           isinstance(seal_value, str) and seal_value in logbook_text)

    cost = None
    cost_path = os.path.join(run, "cost_after_main.json")
    if os.path.exists(cost_path):
        cost = read_json(cost_path)
        if anchor_sha is not None and "anchor_sha256" in cost:
            checks.add("anchor_sha256 of cost_after_main.json against seals_anchor.json", cost.get("anchor_sha256"), anchor_sha)

    order = cfg.get("order_of_sets") or list(cfg["sets"].keys())
    results, loaded, errors, seals = {}, {}, {}, {}
    for name in order:
        folder = os.path.join(run, name)
        if not os.path.isdir(folder):
            warnings.append("set %s: no folder in the run folder" % name)
            continue
        if not os.path.exists(os.path.join(folder, "not_run.json")):
            seals[name] = check_set_files(folder, name, cfg, anchor, anchor_sha, manifest, checks)
        elif anchor is not None:
            checks.add("set %s: not run, and listed under sets_not_run of seals_anchor.json" % name,
                       True, name in (anchor.get("sets_not_run") or {}))
        try:
            res, ld = analyse_set(name, cfg, folder, warnings, None)
        except Refuse as exc:
            errors[name] = str(exc)
            continue
        results[name] = res
        loaded[name] = ld

    # the horizon part
    fams = {}
    for name in order:
        res = results.get(name)
        if res is None or not res.get("run"):
            continue
        plays = cfg["sets"][name]["plays"]
        folder = os.path.join(run, name)
        if plays not in ("N1", "N2", "N3"):
            continue
        plan = (loaded[name]["sel"].get("effective_plan") or {}).get("sets", {}).get(name) or {}
        first_n = plan.get("horizon_first_n")
        if cost is not None and plays in (cost.get("horizon_first_n") or {}):
            first_n = cost["horizon_first_n"][plays]
        if first_n is None:
            first_n = (cfg["sets"][name].get("horizon") or {}).get("first_n", 0)
        if not first_n:
            continue
        need = ["horizon_plan.json", "horizon_table.csv", "horizon_neighbours.csv", "share_curves_long.csv"]
        if not all(os.path.exists(os.path.join(folder, f)) for f in need):
            warnings.append("set %s: a horizon list of %d orbits is in force and a horizon file is missing; "
                            "no orbit of the family is scored, and condition (a) holds" % (name, first_n))
            hcfg = cfg["sets"][name].get("horizon") or {}
            fams[plays] = {"set": name, "plays": plays, "final_horizon": hcfg.get("n_periods"),
                           "horizons": hcfg.get("horizons"), "first_n": int(first_n), "orbits": [],
                           "conditions": {"a": {"holds": 4 * 0 < 3 * int(first_n), "scored": 0, "planned": int(first_n)},
                                          "b": {"holds": False, "E": 0, "L": 0}, "c": {"holds": False, "C": 0, "R": 0},
                                          "d": {"holds": False, "differ": 0, "compared": 0}},
                           "letters": ["a"] if int(first_n) > 0 else [], "enters": not int(first_n) > 0,
                           "horizon_files_present": False, "plan_differs_from_the_rule_formed_here": [],
                           "ladder": loaded[name]["ladder"]}
            continue
        check_horizon_files(folder, name, checks)
        fam = horizon_family(name, plays, folder, loaded[name], int(first_n), cfg, warnings)
        fam["ladder"] = loaded[name]["ladder"]
        fams[plays] = fam
    horizon = horizon_part(fams, cfg, warnings) if fams else {"no_horizon_family": True}
    horizon["families"] = {fam["set"]: {k: v for k, v in fam.items() if k not in ("orbits", "ladder")} for fam in fams.values()}
    for fam in fams.values():
        horizon["families"][fam["set"]]["orbits"] = [{k: v for k, v in e.items() if k != "at"} for e in fam["orbits"]]

    conclusion = conclude(cfg, results, horizon, cost, warnings)

    failed = checks.failed()
    os.makedirs(outdir, exist_ok=True)
    inputs = {"run_folder": run, "config": os.path.realpath(args.config), "config_sha256": cfg_sha,
              "manifest": os.path.realpath(args.manifest) if args.manifest else None,
              "anchor_sha256": anchor_sha, "recompute_sha256": sha256_file(os.path.realpath(__file__))}
    for name, res in results.items():
        res["inputs"] = inputs
        with open(os.path.join(outdir, "recompute_%s.json" % name), "w") as f:
            json.dump(clean(res), f, indent=1)
            f.write("\n")
    conclusion["inputs"] = inputs
    conclusion["seals"] = seals if any(v is not None for v in seals.values()) else None
    conclusion["checksum_checks"] = checks.rows
    conclusion["checksum_checks_failed"] = len(failed)
    conclusion["warnings"] = warnings
    conclusion["sets_refused"] = errors
    with open(os.path.join(outdir, "recompute_conclusion.json"), "w") as f:
        json.dump(clean(conclusion), f, indent=1)
        f.write("\n")

    for name, res in results.items():
        if not res.get("run"):
            print("set %s: not run (%s)" % (name, res.get("why_not_run")))
            continue
        plays = cfg["sets"][name]["plays"]
        if plays in ("N1", "N2", "N3"):
            print("set %s: form R: %s; form V: %s" % (name, conclusion["sets"][name]["R"]["word"], conclusion["sets"][name]["V"]["word"]))
        elif plays == "K":
            print("set %s: form R: %s; form V: %s" % (name, res["control"]["R"]["word"], res["control"]["V"]["word"]))
        else:
            print("set %s: bar C %s" % (name, res["C"]["word"]))
    print("conclusion: form R: pattern %s; form V: pattern %s; combination: %s; named rule: %s"
          % (conclusion["patterns"]["R"]["letter"], conclusion["patterns"]["V"]["letter"],
             conclusion["combination"]["case"], conclusion["named_rule"]))
    print("checksum checks: %d made, %d failed; warnings: %d; sets refused: %d"
          % (len([r for r in checks.rows if r["equal"] is not None]), len(failed), len(warnings), len(errors)))
    for r in failed:
        print("CHECK FAILED: %s: stated %s, found %s" % (r["check"], r["stated"], r["found"]))
    for w in warnings:
        print("WARNING: " + w)

    code = 0
    if args.compare:
        import rc_compare          # lies beside this file; holds no statistics
        rep = rc_compare.run(run, outdir, cfg, list(results.keys()))
        s = rep["summary"]
        print("comparison with the pipeline's analysis files: numbers %d compared, %d differing; counts %d compared, "
              "%d differing; words %d compared, %d differing; written to %s"
              % (s["number"]["compared"], s["number"]["differing"], s["count"]["compared"], s["count"]["differing"],
                 s["word"]["compared"], s["word"]["differing"], os.path.join(outdir, "comparison.md")))
        for m in rep["pipeline_files_missing"]:
            print("PIPELINE FILE MISSING: " + m)
        if rep["pipeline_files_missing"] or any(v["differing"] for v in s.values()):
            code = 2
    if failed or errors:
        code = 1
    return code


if __name__ == "__main__":
    sys.exit(main())
