#!/usr/bin/env python3
"""Experiment 082: independent recomputation of the numbers behind the four verdicts of opening 1.

Reads only the raw stage files of
    results/080_lockbox/liliao_large__nonhier135445/
(labels.jsonl, sample.json, ladder.jsonl, labeller_b.jsonl, prep.jsonl, neighbours.jsonl,
recheck_tol.jsonl, recheck_mp.jsonl, hcompress.jsonl, hboundary.json,
hboundary_predictions.npz, flags.json). It does NOT read the pipeline's analysis folder, does
NOT import experiments/080_lockbox/*.py, and does not import rfi or rfi_b: every definition used
here is written out below from PROTOCOL.md sections 2, 6, 7, from the module docstring of
src/rfi/neighbourhood.py and from experiments/080_lockbox/README.md (documentation only).
No sealed catalogue is loaded; the unseal token is never set.

Usage (from anywhere):
    .env/bin/python experiments/082_opening1_recompute/recompute.py
Output: results/082_opening1_recompute/recompute.json, orbit_table.csv, flag_disagreements.csv,
        flag_undecided.csv, neighbour_label_changes_tol.csv
Seed of the bootstraps: 20261224 (numpy default_rng; the stream is this script's own, so
interval ends are not expected to equal the pipeline's digit for digit).

READINGS fixed here before the pipeline's analysis was opened (each is a choice the protocol
text leaves open; variants are computed beside the reading used):
 R1 neighbour label "regular and near" at horizon N: horizons[N].alive is true, MEGNO < 3.0,
    energy error (of that horizon) < 1e-9, excursion (of that horizon) <= bound x
    excursion_first_period. With the drift test: also drift < 1e-7.
 R2 share of a rung = regular-and-near neighbours / all neighbours of the rung (a neighbour
    that stopped or is unreliable counts in the denominator).
 R3 Y = 1 when the share at rho = 1e-4 over the 64 neighbours (32 `iso` + 32 `isox`) >= 0.9.
 R4 rho_50: shares of the nine rungs (the rung 1e-4 with all 64 neighbours). Censored below
    when the share at the smallest rung is < 1/2; otherwise the first rung j whose share is
    < 1/2 gives log rho_50 = linear interpolation in log rho between rungs j-1 and j at share
    1/2; censored above when no rung is below 1/2. Censored values enter rank statistics as
    smallest rho / 3 and largest rho x 3 (080 README section 4 reading 11).
 R5 weights: sampled orbit weight = population of its sampling stratum / sampled orbits of it.
 R6 undecided orbits: every sampled orbit of the `undecided` pool was decided by the ladder
    (checked below), so "removed / counted stable / counted unstable" coincide.
"""
import csv
import json
import math
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from scipy import stats

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RUN = ROOT / "results" / "080_lockbox" / "liliao_large__nonhier135445"
OUT = ROOT / "results" / "082_opening1_recompute"
sys.path.insert(0, str(HERE))
from exact_bound import exact_lower, exact_upper, self_test  # noqa: E402

SEED = 20261224
N_BOOT = 2000
ALPHA = 0.05
LADDER = [1e-5, 3e-5, 1e-4, 3e-4, 1e-3, 3e-3, 1e-2, 3e-2, 1e-1]   # PROTOCOL section 7
Y_RUNG = 2
HORIZON = "2000"
MEGNO_MAX, ENERGY_MAX, DRIFT_MAX = 3.0, 1e-9, 1e-7                 # PROTOCOL section 2
LABELS = {                       # name: (drift test, departure bound); PROTOCOL sections 2, 7
    "primary": (False, 10.0),
    "with_drift": (True, 10.0),
    "departure_30": (False, 30.0),
    "departure_100": (False, 100.0),
    "departure_off": (False, None),
}
STRATA = ["st1", "st2", "st3", "st4", "un1", "un2", "un3", "un4", "un5", "undecided"]
STABLE_STRATA = STRATA[:4]
UNSTABLE_STRATA = STRATA[4:9]
N_PER = {"st1": 32, "st2": 32, "st3": 32, "st4": 64, "un1": 64, "un2": 64, "un3": 64, "un4": 64,
         "un5": 64, "undecided": 32}


def jl(path):
    with open(path) as f:
        for line in f:
            if line.strip():
                yield json.loads(line)


def stratum_of_margin(m):
    """PROTOCOL section 7: strata of the signed margin."""
    if m > 0:
        if m <= 1e-4:
            return "st1"
        if m <= 1e-3:
            return "st2"
        if m <= 1e-2:
            return "st3"
        return "st4"
    if m < 0:
        if m >= -1e-4:
            return "un1"
        if m >= -1e-3:
            return "un2"
        if m >= -1e-2:
            return "un3"
        if m >= -1e-1:
            return "un4"
        return "un5"
    return None


def margin_from_ab(a, b):
    """PROTOCOL section 2, two pairs: margin and margin_rho from the reduced coefficients."""
    disc = a * a - 4.0 * (b - 2.0)
    if disc >= 0:
        s = math.sqrt(disc)
        r1, r2 = 0.5 * (a + s), 0.5 * (a - s)
        mr = min(2 - abs(r1), 2 - abs(r2))
        return min(mr, s), mr
    return min(2 - math.sqrt(b - 2.0), -math.sqrt(-disc)), None


def is_regular_near(nb, horizon, drift_test, bound):
    h = nb["horizons"].get(horizon)
    if not h or not h.get("alive"):
        return False
    megno, en, exc = h.get("megno"), h.get("energy_err"), h.get("excursion")
    if megno is None or en is None or exc is None:
        return False
    if not (megno < MEGNO_MAX) or not (en < ENERGY_MAX):
        return False
    if bound is not None:
        e1 = nb.get("excursion_first_period")
        if e1 is None or not (exc <= bound * e1):
            return False
    if drift_test:
        d = h.get("drift")
        if d is None or not (d < DRIFT_MAX):
            return False
    return True


def rho50(shares, ladder=LADDER):
    """R4. Returns (kind, value, coded)."""
    if shares[0] < 0.5:
        return "below", None, ladder[0] / 3.0
    for j in range(1, len(shares)):
        if shares[j] < 0.5:
            s0, s1 = shares[j - 1], shares[j]
            x0, x1 = math.log(ladder[j - 1]), math.log(ladder[j])
            x = x0 + (s0 - 0.5) / (s0 - s1) * (x1 - x0)
            v = math.exp(x)
            return "inside", v, v
    return "above", None, ladder[-1] * 3.0


def rho50_last(shares, ladder=LADDER):
    """Variant: the LAST downward crossing of 1/2 (differs only for non-monotone shares)."""
    if shares[-1] >= 0.5:
        return "above", None, ladder[-1] * 3.0
    j = len(shares) - 1
    while j > 0 and shares[j - 1] < 0.5:
        j -= 1
    if j == 0:
        return "below", None, ladder[0] / 3.0
    s0, s1 = shares[j - 1], shares[j]
    x0, x1 = math.log(ladder[j - 1]), math.log(ladder[j])
    v = math.exp(x0 + (s0 - 0.5) / (s0 - s1) * (x1 - x0))
    return "inside", v, v


def bal_acc_table(cells):
    """cells: dict with weighted masses s1y1, s1y0, s0y1, s0y0. S_bin predicts Y."""
    tp, fp, fn, tn = cells["s1y1"], cells["s1y0"], cells["s0y1"], cells["s0y0"]
    sens = tp / (tp + fn) if tp + fn > 0 else float("nan")   # P(S=1 | Y=1)
    spec = tn / (tn + fp) if tn + fp > 0 else float("nan")   # P(S=0 | Y=0)
    return 0.5 * (sens + spec), sens, spec


def spearman(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    if len(x) < 3 or np.all(x == x[0]) or np.all(y == y[0]):
        return float("nan")
    rx, ry = stats.rankdata(x), stats.rankdata(y)      # average ranks for ties
    return float(np.corrcoef(rx, ry)[0, 1])


def pct(a, lo=2.5, hi=97.5):
    a = np.asarray(a, float)
    a = a[np.isfinite(a)]
    return [float(np.percentile(a, lo)), float(np.percentile(a, hi)), int(len(a))]


def main():
    t0 = time.time()
    OUT.mkdir(parents=True, exist_ok=True)
    R = {"script": "experiments/082_opening1_recompute/recompute.py",
         "inputs_folder": str(RUN.relative_to(ROOT)),
         "seed": SEED, "n_boot": N_BOOT,
         "tag": "confirmatory quantities are those of the frozen bars (sections c-f under the primary label "
                "and reading R1-R6); everything named 'variant', 'exploratory' or 'extra' is post-hoc"}
    R["exact_bound_self_test"] = "passed" if self_test(verbose=False) else "failed"

    # ---------------------------------------------------------------- (a) labels, strata, sample
    labels = {}
    order = []
    for d in jl(RUN / "labels.jsonl"):
        labels[d["id"]] = d
        order.append(d["id"])
    assert len(labels) == len(order) == 135445
    verd = Counter(d["verdict"] for d in labels.values())
    pop = Counter()
    members = defaultdict(list)
    odd = []
    und_margin_strata = Counter()
    margin_formula_maxdiff = 0.0
    margin_formula_n = 0
    margin_rho_maxdiff = 0.0
    for i in order:
        d = labels[i]
        v, m = d["verdict"], d["margin"]
        if v == "undecided":
            s = "undecided"
            if m is not None and isinstance(m, float) and math.isfinite(m):
                und_margin_strata[stratum_of_margin(m)] += 1
            else:
                und_margin_strata["non-finite"] += 1
        else:
            s = stratum_of_margin(m) if (m is not None and math.isfinite(m)) else None
            if s is None or (v == "stable") != (m > 0):
                odd.append({"id": i, "verdict": v, "margin": m})
                continue
        pop[s] += 1
        members[s].append(i)
        # consistency of the stored margin with the stored coefficients (PROTOCOL section 2)
        c = d.get("coeffs")
        if c and all(x is not None and math.isfinite(x) for x in c) and m is not None and math.isfinite(m):
            mm, mr = margin_from_ab(c[0], c[1])
            if math.isfinite(mm):
                margin_formula_n += 1
                margin_formula_maxdiff = max(margin_formula_maxdiff, abs(mm - m) / max(1.0, abs(m)))
                if mr is not None and d.get("margin_rho") is not None and math.isfinite(d["margin_rho"]):
                    margin_rho_maxdiff = max(margin_rho_maxdiff, abs(mr - d["margin_rho"]) / max(1.0, abs(mr)))
    R["a_labels"] = {
        "n_family": len(labels), "verdicts": dict(verd),
        "population": {s: pop[s] for s in STRATA},
        "decided_not_in_any_stratum": odd,
        "undecided_by_margin_stratum": dict(und_margin_strata),
        "margin_recomputed_from_coeffs": {"n": margin_formula_n,
                                          "max_rel_diff_margin": margin_formula_maxdiff,
                                          "max_rel_diff_margin_rho": margin_rho_maxdiff},
    }

    sj = json.load(open(RUN / "sample.json"))
    sample = sj["sample"]
    ladder_recs = {d["id"]: d for d in jl(RUN / "ladder.jsonl")}
    samp_by = defaultdict(list)
    for o in sample:
        samp_by[o["stratum_sampling"]].append(o)
    chk = {"n_sample": len(sample), "duplicates": len(sample) - len({o["id"] for o in sample}),
           "per_sampling_stratum": {}, "population_equals_sample_json": None,
           "members_outside_their_stratum": [], "label_of_record_mismatch": [],
           "final_stratum_mismatch": [], "S_bin_mismatch": []}
    chk["population_equals_sample_json"] = all(sj["population"].get(s) == pop[s] for s in STRATA)
    for s in STRATA:
        n_exp = min(N_PER[s], pop[s])
        chk["per_sampling_stratum"][s] = {"population": pop[s], "sampled": len(samp_by[s]), "expected": n_exp,
                                          "ok": len(samp_by[s]) == n_exp,
                                          "whole_stratum_taken": len(samp_by[s]) == pop[s]}
    memset = {s: set(v) for s, v in members.items()}
    for o in sample:
        i, s = o["id"], o["stratum_sampling"]
        if i not in memset[s]:
            chk["members_outside_their_stratum"].append(i)
        rec = ladder_recs[i] if s == "undecided" else labels[i]
        if s == "undecided" and i not in ladder_recs:
            chk["label_of_record_mismatch"].append([i, "no ladder record"])
            continue
        if rec["verdict"] != o["verdict"] or rec["margin"] != o["margin"]:
            chk["label_of_record_mismatch"].append([i, rec["verdict"], rec["margin"], o["verdict"], o["margin"]])
        fin = stratum_of_margin(rec["margin"]) if rec["verdict"] in ("stable", "unstable") else "undecided"
        if fin != o["stratum"]:
            chk["final_stratum_mismatch"].append([i, fin, o["stratum"]])
        sb = 1 if rec["margin"] > 0 else 0
        if sb != o["S_bin"]:
            chk["S_bin_mismatch"].append([i, sb, o["S_bin"]])
        o["_rec"] = rec
    chk["ladder"] = {"records": len(ladder_recs),
                     "verdicts": dict(Counter(d["verdict"] for d in ladder_recs.values())),
                     "rung_prec": dict(Counter(f"rung{d['rung']}/prec{d['prec']}" for d in ladder_recs.values())),
                     "all_in_undecided_sample": set(ladder_recs) == {o["id"] for o in samp_by["undecided"]},
                     "margin_min": min(d["margin"] for d in ladder_recs.values()),
                     "margin_max": max(d["margin"] for d in ladder_recs.values())}

    # attempts to reproduce the draw from the documentation alone (README: "seed 20261224", "up to
    # n per stratum"); the rule itself is not written in README/CHANGES/PROTOCOL
    attempts = {}
    drawn = {s: [o["id"] for o in sorted(samp_by[s], key=lambda o: o["draw"])] for s in STRATA}

    def score(pick):
        same_set = all(set(pick[s]) == set(drawn[s]) for s in STRATA)
        same_order = all(list(pick[s]) == drawn[s] for s in STRATA)
        n_match = sum(len(set(pick[s]) & set(drawn[s])) for s in STRATA)
        return {"same_sets": same_set, "same_order": same_order, "ids_in_common": n_match, "of": len(sample)}

    for src_name, src in (("file_order", members), ("sorted_ids", {s: sorted(v) for s, v in members.items()})):
        rng = np.random.default_rng(SEED)
        attempts[f"default_rng(seed).choice per stratum in order, {src_name}"] = score(
            {s: (list(rng.choice(src[s], size=min(N_PER[s], len(src[s])), replace=False)) if src[s] else []) for s in STRATA})
        rng = np.random.default_rng(SEED)
        attempts[f"default_rng(seed).permutation per stratum in order, {src_name}"] = score(
            {s: [src[s][j] for j in rng.permutation(len(src[s]))[:N_PER[s]]] for s in STRATA})
        attempts[f"default_rng(seed) fresh per stratum, permutation, {src_name}"] = score(
            {s: [src[s][j] for j in np.random.default_rng(SEED).permutation(len(src[s]))[:N_PER[s]]] for s in STRATA})
        attempts[f"default_rng(seed) fresh per stratum, choice, {src_name}"] = score(
            {s: (list(np.random.default_rng(SEED).choice(src[s], size=min(N_PER[s], len(src[s])), replace=False)) if src[s] else []) for s in STRATA})
        rs = np.random.RandomState(SEED % (2 ** 32))
        attempts[f"RandomState(seed).permutation per stratum in order, {src_name}"] = score(
            {s: [src[s][j] for j in rs.permutation(len(src[s]))[:N_PER[s]]] for s in STRATA})
        import random as _random
        pr = _random.Random(SEED)
        attempts[f"random.Random(seed).sample per stratum in order, {src_name}"] = score(
            {s: pr.sample(src[s], min(N_PER[s], len(src[s]))) for s in STRATA})
        attempts[f"default_rng([seed, stratum index]) permutation, {src_name}"] = score(
            {s: [src[s][j] for j in np.random.default_rng([SEED, k]).permutation(len(src[s]))[:N_PER[s]]]
             for k, s in enumerate(STRATA)})
    chk["draw_reproduction_attempts_from_documentation"] = attempts
    chk["draw_reproduced_from_documentation"] = any(v["same_sets"] for v in attempts.values())
    R["a_sample"] = chk

    # ---------------------------------------------------------------- (b) neighbours
    nb_by = defaultdict(list)
    n_nb = 0
    for d in jl(RUN / "neighbours.jsonl"):
        nb_by[d["orbit"]].append(d)
        n_nb += 1
    assert set(nb_by) == {o["id"] for o in sample}
    R["b_neighbours"] = {"n_lines": n_nb, "status": dict(Counter(d["status"] for v in nb_by.values() for d in v)),
                         "per_orbit_counts": dict(Counter(len(v) for v in nb_by.values())),
                         "duplicate_ids": n_nb - len({d["id"] for v in nb_by.values() for d in v})}
    lab_counts = {name: 0 for name in LABELS}
    edge = Counter()
    orb = {}
    for o in sample:
        i = o["id"]
        per_rung = defaultdict(list)
        for d in nb_by[i]:
            per_rung[d["rho_index"]].append(d)
            tag = d["id"].split("|")[1]
            assert (tag == "iso" and d["k"] < 32) or (tag == "isox" and d["k"] >= 32 and d["rho_index"] == Y_RUNG)
            assert abs(d["rho"] - LADDER[d["rho_index"]]) < 1e-12 * LADDER[d["rho_index"]] + 1e-18
        assert [len(per_rung[j]) for j in range(9)] == [32, 32, 64, 32, 32, 32, 32, 32, 32]
        e = {"id": i, "stratum_sampling": o["stratum_sampling"], "stratum": o["stratum"],
             "verdict": o["verdict"], "margin": o["margin"], "S_bin": o["S_bin"], "labels": {}}
        for name, (dr, bd) in LABELS.items():
            for hz in ("2000", "1000"):
                n_reg = [sum(is_regular_near(d, hz, dr, bd) for d in per_rung[j]) for j in range(9)]
                n_reg32 = list(n_reg)
                n_reg32[Y_RUNG] = sum(is_regular_near(d, hz, dr, bd) for d in per_rung[Y_RUNG] if d["k"] < 32)
                shares = [n_reg[j] / len(per_rung[j]) for j in range(9)]
                shares32 = [n_reg32[j] / 32 for j in range(9)]
                kind, val, coded = rho50(shares)
                kind_l, val_l, coded_l = rho50_last(shares)
                kind32, val32, coded32 = rho50(shares32)
                rec = {"n_regular": n_reg, "shares": shares, "y_share": shares[Y_RUNG],
                       "Y": int(shares[Y_RUNG] >= 0.9),
                       "Y_first32": int(shares32[Y_RUNG] >= 0.9),
                       "rho50_kind": kind, "rho50": val, "rho50_coded": coded,
                       "rho50_last_kind": kind_l, "rho50_last_coded": coded_l,
                       "rho50_first32_kind": kind32, "rho50_first32_coded": coded32,
                       "monotone": all(shares[j + 1] <= shares[j] + 1e-12 for j in range(8))}
                if hz == "2000":
                    e["labels"][name] = rec
                    lab_counts[name] += sum(n_reg)
                    if name == "primary":
                        if shares[0] == 0.5:
                            edge["share exactly 1/2 at smallest rung"] += 1
                        if shares[-1] == 0.5:
                            edge["share exactly 1/2 at largest rung"] += 1
                        if abs(shares[Y_RUNG] - 0.9) < 1e-12:
                            edge["y share exactly 0.9"] += 1
                        if 57 <= n_reg[Y_RUNG] <= 58:
                            edge["y count 57 or 58 of 64 (threshold is 57.6)"] += 1
                else:
                    e["labels"][name + "@1000"] = rec
        orb[i] = e
    R["b_neighbours"]["regular_and_near_total_by_label"] = lab_counts
    R["b_neighbours"]["edge_cases_primary"] = dict(edge)
    # share per rung, pooled by final stratum (primary label)
    by_str = {}
    for s in STRATA[:9]:
        ids = [o["id"] for o in sample if o["stratum"] == s]
        if ids:
            by_str[s] = {"n_orbits": len(ids),
                         "mean_share_per_rung": [float(np.mean([orb[i]["labels"]["primary"]["shares"][j] for i in ids])) for j in range(9)],
                         "Y1": int(sum(orb[i]["labels"]["primary"]["Y"] for i in ids))}
    R["b_neighbours"]["by_final_stratum_primary"] = by_str
    R["b_neighbours"]["non_monotone_share_orbits_primary"] = int(sum(not orb[i]["labels"]["primary"]["monotone"] for i in orb))
    R["b_neighbours"]["horizon_flips_Y_primary_1000_vs_2000"] = int(sum(
        orb[i]["labels"]["primary"]["Y"] != orb[i]["labels"]["primary@1000"]["Y"] for i in orb))

    # ---------------------------------------------------------------- (c) H-regular
    n_samp = Counter(o["stratum_sampling"] for o in sample)
    weight = {o["id"]: pop[o["stratum_sampling"]] / n_samp[o["stratum_sampling"]] for o in sample}
    decided = [o for o in sample if o["verdict"] in ("stable", "unstable")]
    R["c_h_regular"] = {"n_sampled": len(sample), "n_decided": len(decided),
                        "n_still_undecided": len(sample) - len(decided)}

    def h_regular(name, ykey="Y", boot=True):
        Y = {o["id"]: orb[o["id"]]["labels"][name][ykey] for o in decided}
        S = {o["id"]: o["S_bin"] for o in decided}
        cnt = Counter((S[i], Y[i]) for i in Y)
        cells_n = {"s1y1": cnt[(1, 1)], "s1y0": cnt[(1, 0)], "s0y1": cnt[(0, 1)], "s0y0": cnt[(0, 0)]}
        cells_w = {k: 0.0 for k in cells_n}
        cells_eq = {k: 0.0 for k in cells_n}
        for i in Y:
            key = f"s{S[i]}y{Y[i]}"
            cells_w[key] += weight[i]
            cells_eq[key] += weight[i] / pop[orb[i]["stratum_sampling"]]   # = 1 / n_stratum
        ba_w, sens_w, spec_w = bal_acc_table(cells_w)
        ba_n, sens_n, spec_n = bal_acc_table(cells_n)
        ba_eq, _, _ = bal_acc_table(cells_eq)
        # per final stratum
        per = {}
        for s in STRATA[:9]:
            ids = [o["id"] for o in decided if o["stratum"] == s]
            per[s] = {"n": len(ids), "Y1": int(sum(Y[i] for i in ids))}
        # bar (i): top stratum, exact lower bound, stratified by sampling stratum
        top = [o for o in decided if o["stratum"] == "st4" and o["S_bin"] == 1]
        g = defaultdict(list)
        for o in top:
            g[o["stratum_sampling"]].append(Y[o["id"]])
        ks = [sum(v) for v in g.values()]; ns = [len(v) for v in g.values()]
        ws = [pop[s] * len(g[s]) / n_samp[s] for s in g]
        lb, _ = exact_lower(ks, ns, ws, ALPHA) if ns else (float("nan"), None)
        share_i = float(np.dot(ws, [k / n for k, n in zip(ks, ns)]) / sum(ws)) if ns else float("nan")
        bar_i = {"strata": list(g), "k": ks, "n": ns, "weights": ws, "Y1": int(sum(ks)), "n_orbits": int(sum(ns)),
                 "share": share_i, "exact_lower_95": lb, "needs": 0.85, "met": bool(lb >= 0.85)}
        # bar (ii): linearly unstable, exact upper bound, stratified by sampling stratum
        uns = [o for o in decided if o["S_bin"] == 0]
        g = defaultdict(list)
        for o in uns:
            g[o["stratum_sampling"]].append(Y[o["id"]])
        sl = [s for s in STRATA if s in g]
        ks = [sum(g[s]) for s in sl]; ns = [len(g[s]) for s in sl]
        ws = [pop[s] * len(g[s]) / n_samp[s] for s in sl]
        ub, p_opt = exact_upper(ks, ns, ws, ALPHA)
        share_ii = float(np.dot(ws, [k / n for k, n in zip(ks, ns)]) / sum(ws))
        bar_ii = {"strata": sl, "k": ks, "n": ns, "weights": ws, "Y1": int(sum(ks)), "n_orbits": int(sum(ns)),
                  "weighted_share": share_ii, "exact_upper_95": ub, "p_at_optimum": p_opt,
                  "needs": 0.05, "met": bool(ub <= 0.05)}
        # weighted balanced accuracy with the unstable share at its upper bound
        U = cells_w["s0y1"] + cells_w["s0y0"]
        cells_u = dict(cells_w, s0y1=ub * U, s0y0=(1 - ub) * U)
        ba_at_ub, _, _ = bal_acc_table(cells_u)
        out = {"table_counts": cells_n, "table_weighted": cells_w,
               "bal_acc_weighted": ba_w, "sens_weighted_P(S=1|Y=1)": sens_w, "spec_weighted_P(S=0|Y=0)": spec_w,
               "bal_acc_sample_unweighted": ba_n, "bal_acc_equal_strata": ba_eq,
               "bal_acc_weighted_with_unstable_share_at_upper_bound": ba_at_ub,
               "Y1_total": int(sum(Y.values())), "Y0_total": int(len(Y) - sum(Y.values())),
               "per_final_stratum": per, "bar_i": bar_i, "bar_ii": bar_ii,
               "populated_strata_stable_side": int(sum(per[s]["n"] > 0 for s in STABLE_STRATA)),
               "populated_strata_unstable_side": int(sum(per[s]["n"] > 0 for s in UNSTABLE_STRATA))}
        unin = []
        if min(out["Y1_total"], out["Y0_total"]) < 20:
            unin.append("fewer than 20 sampled orbits in a class of Y")
        if min(out["populated_strata_stable_side"], out["populated_strata_unstable_side"]) < 3:
            unin.append("fewer than 3 populated strata on a side")
        if bar_i["n_orbits"] < 20:
            unin.append("fewer than 20 sampled linearly stable orbits with margin above 1e-2")
        out["uninformative_reasons"] = unin
        out["verdict"] = "uninformative" if unin else ("met" if (bar_i["met"] and bar_ii["met"]) else "not met")
        if boot:
            rng = np.random.default_rng(SEED)
            groups = defaultdict(list)
            for o in decided:
                groups[o["stratum_sampling"]].append(o["id"])
            arr = {s: (np.array([S[i] for i in v]), np.array([Y[i] for i in v]), pop[s] / n_samp[s]) for s, v in groups.items()}
            bas = []
            for _ in range(N_BOOT):
                c = {"s1y1": 0.0, "s1y0": 0.0, "s0y1": 0.0, "s0y0": 0.0}
                for s, (sa, ya, w) in arr.items():
                    idx = rng.integers(0, len(sa), len(sa))
                    a, b = sa[idx], ya[idx]
                    c["s1y1"] += w * np.sum((a == 1) & (b == 1)); c["s1y0"] += w * np.sum((a == 1) & (b == 0))
                    c["s0y1"] += w * np.sum((a == 0) & (b == 1)); c["s0y0"] += w * np.sum((a == 0) & (b == 0))
                bas.append(bal_acc_table(c)[0])
            out["bal_acc_weighted_bootstrap_95"] = pct(bas)
        return out

    R["c_h_regular"]["labels"] = {name: h_regular(name) for name in LABELS}
    R["c_h_regular"]["variant_exploratory_Y_from_first_32_neighbours_primary"] = h_regular("primary", "Y_first32", boot=False)
    R["c_h_regular"]["extra_horizon_1000_primary"] = h_regular("primary@1000", boot=False)

    # ---------------------------------------------------------------- (d) H-graded
    prep = {d["id"]: d for d in jl(RUN / "prep.jsonl")}
    assert set(prep) == set(orb)
    SC = ["S0_margin", "S1_resdist", "S2_twist_reach", "S3_nf_radius", "S4_combined", "S5_twist_cond"]
    tw_status = Counter()
    graded_ids = []
    stable_sampled = [o for o in sample if o["verdict"] == "stable"]
    for o in stable_sampled:
        p = prep[o["id"]]
        stt = (p.get("twist") or {}).get("status")
        tw_status[str(stt)] += 1
        sc = p.get("scores") or {}
        if stt == "ok" and all(sc.get(k) is not None and math.isfinite(sc[k]) for k in SC):
            graded_ids.append(o["id"])
    R["d_h_graded"] = {"n_linearly_stable_sampled": len(stable_sampled), "twist_status": dict(tw_status),
                       "n_used": len(graded_ids),
                       "S0_equals_margin_of_record_max_abs_diff": float(max(
                           abs(prep[i]["scores"]["S0_margin"] - orb[i]["margin"]) for i in graded_ids)),
                       "S4_equals_min_S2_S3": bool(all(
                           prep[i]["scores"]["S4_combined"] == min(prep[i]["scores"]["S2_twist_reach"], prep[i]["scores"]["S3_nf_radius"])
                           for i in graded_ids))}

    def h_graded(name, coded_key="rho50_coded", kind_key="rho50_kind", boot=True):
        ids = graded_ids
        y = np.array([orb[i]["labels"][name][coded_key] for i in ids])
        kinds = Counter(orb[i]["labels"][name][kind_key] for i in ids)
        X = {k: np.array([prep[i]["scores"][k] for i in ids]) for k in SC}
        sp = {k: spearman(X[k], y) for k in SC}
        diff = sp["S4_combined"] - sp["S0_margin"]
        out = {"n": len(ids), "rho50_inside": kinds["inside"], "rho50_below": kinds["below"], "rho50_above": kinds["above"],
               "censored_share": (kinds["below"] + kinds["above"]) / len(ids),
               "spearman": sp, "S4_minus_S0": diff,
               "S2_minus_S0": sp["S2_twist_reach"] - sp["S0_margin"], "S3_minus_S0": sp["S3_nf_radius"] - sp["S0_margin"],
               "S4_minus_S1": sp["S4_combined"] - sp["S1_resdist"]}
        if boot:
            strat = np.array([orb[i]["stratum_sampling"] for i in ids])
            groups = [np.where(strat == s)[0] for s in sorted(set(strat))]
            rng = np.random.default_rng(SEED)
            reps = {k: [] for k in SC}
            d40, d20, d30, d41 = [], [], [], []
            for _ in range(N_BOOT):
                idx = np.concatenate([g[rng.integers(0, len(g), len(g))] for g in groups])
                r = {k: spearman(X[k][idx], y[idx]) for k in SC}
                for k in SC:
                    reps[k].append(r[k])
                d40.append(r["S4_combined"] - r["S0_margin"]); d20.append(r["S2_twist_reach"] - r["S0_margin"])
                d30.append(r["S3_nf_radius"] - r["S0_margin"]); d41.append(r["S4_combined"] - r["S1_resdist"])
            out["bootstrap_within_strata_95"] = {**{k: pct(reps[k]) for k in SC}, "S4_minus_S0": pct(d40),
                                                 "S2_minus_S0": pct(d20), "S3_minus_S0": pct(d30), "S4_minus_S1": pct(d41)}
            rng = np.random.default_rng(SEED + 1)
            d40g = []
            n = len(ids)
            for _ in range(N_BOOT):
                idx = rng.integers(0, n, n)
                d40g.append(spearman(X["S4_combined"][idx], y[idx]) - spearman(X["S0_margin"][idx], y[idx]))
            out["bootstrap_one_group_95_S4_minus_S0"] = pct(d40g)
            lo = out["bootstrap_within_strata_95"]["S4_minus_S0"][0]
            unin = []
            if out["n"] < 30:
                unin.append("fewer than 30 orbits")
            if out["censored_share"] > 1 / 3:
                unin.append("more than one third censored")
            out["uninformative_reasons"] = unin
            out["verdict"] = "uninformative" if unin else ("met" if (diff >= 0.10 and lo > 0) else "not met")
        return out

    R["d_h_graded"]["labels"] = {name: h_graded(name) for name in LABELS}
    R["d_h_graded"]["variant_exploratory_last_crossing_primary"] = h_graded("primary", "rho50_last_coded", "rho50_last_kind", boot=False)
    R["d_h_graded"]["variant_exploratory_first32_at_y_rung_primary"] = h_graded("primary", "rho50_first32_coded", "rho50_first32_kind", boot=False)
    # variant: censored orbits removed
    ids_in = [i for i in graded_ids if orb[i]["labels"]["primary"]["rho50_kind"] == "inside"]
    yv = [orb[i]["labels"]["primary"]["rho50"] for i in ids_in]
    R["d_h_graded"]["variant_exploratory_uncensored_only_primary"] = {
        "n": len(ids_in), "spearman": {k: spearman([prep[i]["scores"][k] for i in ids_in], yv) for k in SC}}

    # ---------------------------------------------------------------- (e) H-compress
    hc = {d["id"]: d for d in jl(RUN / "hcompress.jsonl")}
    assert set(hc) == set(orb)
    R["e_h_compress"] = {"n_records": len(hc), "status": dict(Counter(str(d.get("status")) for d in hc.values())),
                         "table_converged": dict(Counter(str(d.get("table_converged")) for d in hc.values())), "K": {}}
    truth = {o["id"]: o["verdict"] for o in decided}
    for K in ["0", "4", "8", "16", "32", "64"]:
        c = Counter(); cw = Counter(); bad = 0
        for i, v in truth.items():
            d = hc[i]; k = (d.get("K") or {}).get(K)
            usable = d.get("status") == "ok" and d.get("table_converged") and k is not None and k.get("predicted_stable") is not None and not d.get("error")
            if usable:
                pred = "stable" if k["predicted_stable"] else "unstable"
                # definition check: predicted stable exactly when the K-truncated margin is positive
                mk = k.get("margin")
                mk = float(mk) if mk is not None else None      # the stage file writes "-inf" as a string
                if (mk is not None) and ((mk > 0) != bool(k["predicted_stable"])):
                    bad += 1
            else:
                pred = "unstable" if v == "stable" else "stable"       # scored as a wrong prediction
            key = ("TP" if pred == "stable" else "FN") if v == "stable" else ("FP" if pred == "stable" else "TN")
            c[key] += 1; cw[key] += weight[i]
        tpr = c["TP"] / (c["TP"] + c["FN"]); tnr = c["TN"] / (c["TN"] + c["FP"])
        tprw = cw["TP"] / (cw["TP"] + cw["FN"]); tnrw = cw["TN"] / (cw["TN"] + cw["FP"])
        R["e_h_compress"]["K"][K] = {"TP": c["TP"], "FN": c["FN"], "FP": c["FP"], "TN": c["TN"],
                                     "bal_acc": 0.5 * (tpr + tnr), "bal_acc_weighted": 0.5 * (tprw + tnrw),
                                     "predicted_stable_inconsistent_with_margin_sign": bad,
                                     "overflow": int(sum(bool((hc[i]["K"].get(K) or {}).get("overflow")) for i in truth)),
                                     "overflow_by_truth": dict(Counter(truth[i] for i in truth if (hc[i]["K"].get(K) or {}).get("overflow"))),
                                     "predicted_stable_total": int(sum(bool((hc[i]["K"].get(K) or {}).get("predicted_stable")) for i in truth)),
                                     "largest_margin_K": float(max(float((hc[i]["K"].get(K) or {}).get("margin")) for i in truth)),
                                     "largest_margin_K_among_linearly_stable": float(max(float((hc[i]["K"].get(K) or {}).get("margin")) for i in truth if truth[i] == "stable"))}
        # variant (exploratory): an overflow scored as a wrong prediction
        c2 = Counter()
        for i, v in truth.items():
            k = hc[i]["K"][K]
            pred = ("stable" if k["predicted_stable"] else "unstable") if not k.get("overflow") else ("unstable" if v == "stable" else "stable")
            c2[("TP" if pred == "stable" else "FN") if v == "stable" else ("FP" if pred == "stable" else "TN")] += 1
        R["e_h_compress"]["K"][K]["variant_exploratory_overflow_scored_wrong_bal_acc"] = 0.5 * (c2["TP"] / (c2["TP"] + c2["FN"]) + c2["TN"] / (c2["TN"] + c2["FP"]))
    nst = sum(v == "stable" for v in truth.values()); nun = len(truth) - nst
    R["e_h_compress"]["n_stable"] = nst; R["e_h_compress"]["n_unstable"] = nun
    b16 = R["e_h_compress"]["K"]["16"]["bal_acc"]
    R["e_h_compress"]["verdict"] = "uninformative" if min(nst, nun) < 20 else ("met" if b16 >= 0.90 else "not met")

    # ---------------------------------------------------------------- (f) H-boundary
    z = np.load(RUN / "hboundary_predictions.npz", allow_pickle=False)
    hb = json.load(open(RUN / "hboundary.json"))
    ids_npz = [str(x) for x in z["id"]]
    # labels.jsonl is in order of job completion; the npz has its own order: join on the id
    assert set(ids_npz) == set(order) and len(ids_npz) == len(order)
    v_arr = np.array([labels[i]["verdict"] for i in ids_npz])
    dec_mask = v_arr != "undecided"
    R["f_h_boundary"] = {"n_decided": int(dec_mask.sum()), "npz_ids_sorted": ids_npz == sorted(ids_npz),
                         "labels_file_in_npz_order": ids_npz == order, "sizes": {}}
    for n_anchor in (30, 100, 300, 1000):
        anc = z[f"anchors_{n_anchor}"]
        mh = z[f"margin_hat_{n_anchor}"]; ah = z[f"a_hat_{n_anchor}"]; bh = z[f"b_hat_{n_anchor}"]
        test = dec_mask.copy(); test[anc] = False
        pred_st = mh > 0
        tru_st = v_arr == "stable"
        TP = int(np.sum(test & tru_st & pred_st)); FN = int(np.sum(test & tru_st & ~pred_st))
        FP = int(np.sum(test & ~tru_st & pred_st)); TN = int(np.sum(test & ~tru_st & ~pred_st))
        ba = 0.5 * (TP / (TP + FN) + TN / (TN + FP))
        # the exact margin formula applied by this script to the stored fitted (a, b)
        mine = np.array([margin_from_ab(float(a), float(b))[0] for a, b in zip(ah, bh)])
        fin = np.isfinite(mine) & np.isfinite(mh)
        TP2 = int(np.sum(test & tru_st & (mine > 0))); FN2 = int(np.sum(test & tru_st & ~(mine > 0)))
        FP2 = int(np.sum(test & ~tru_st & (mine > 0))); TN2 = int(np.sum(test & ~tru_st & ~(mine > 0)))
        st = hb["sizes"][str(n_anchor)]
        bl = {k: v["scores"]["nonanchor"]["bal_acc"] for k, v in st["baselines"].items()
              if isinstance(v, dict) and "scores" in v and v["scores"].get("nonanchor", {}).get("bal_acc") is not None}
        best = max(bl, key=lambda k: bl[k])
        e = {"n_anchors": int(len(anc)), "anchors_unique": int(len(set(anc.tolist()))),
             "anchors_undecided": int(np.sum(~dec_mask[anc])),
             "n_test": int(test.sum()), "test_stable": int(np.sum(test & tru_st)), "test_unstable": int(np.sum(test & ~tru_st)),
             "P1": {"TP": TP, "FN": FN, "FP": FP, "TN": TN, "bal_acc": ba, "wrong": FN + FP},
             "P1_from_my_margin_formula_on_stored_ab": {"TP": TP2, "FN": FN2, "FP": FP2, "TN": TN2,
                                                        "max_abs_diff_margin_hat": float(np.max(np.abs(mine[fin] - mh[fin]))),
                                                        "sign_differs": int(np.sum((mine > 0) != (mh > 0)))},
             "n_baselines_stored": len(bl), "best_baseline_recomputed_from_stored_scores": best,
             "best_baseline_bal_acc_from_stored_scores": bl[best],
             "stored_best_baseline": st.get("best_baseline"), "stored_best_baseline_bal_acc": st.get("best_baseline_bal_acc"),
             "gain_over_best_baseline": ba - bl[best],
             "baselines_bal_acc_stored": dict(sorted(bl.items(), key=lambda kv: -kv[1]))}
        # stored boundary errors (not recomputed here: the predictions of the baselines are not stored)
        def find_boundary(dct):
            out = {}
            def walk(x, path):
                if isinstance(x, dict):
                    for k, v in x.items():
                        if k in ("t2p_mean", "sym_mean") and isinstance(v, (int, float)):
                            out["/".join(path + [k])] = v
                        else:
                            walk(v, path + [k])
            walk(dct, [])
            return out
        e["stored_boundary_error_P1"] = find_boundary(st["P1"])
        e["stored_boundary_error_best_baseline"] = find_boundary(st["baselines"][best])
        R["f_h_boundary"]["sizes"][str(n_anchor)] = e
    e = R["f_h_boundary"]["sizes"]["1000"]
    R["f_h_boundary"]["bar_catalogue_part_1000"] = {
        "gain": e["gain_over_best_baseline"], "needs_gain": 0.005, "gain_met": bool(e["gain_over_best_baseline"] >= 0.005),
        "min_test_orbits_per_verdict": min(e["test_stable"], e["test_unstable"]), "needs_orbits": 100}

    # ---------------------------------------------------------------- (g) flag audit
    fj = json.load(open(RUN / "flags.json"))
    flags = fj["flags"]
    assert set(flags) == set(labels)
    tab = Counter((bool(flags[i]), labels[i]["verdict"]) for i in order)
    dis = [i for i in order if labels[i]["verdict"] != "undecided" and bool(flags[i]) != (labels[i]["verdict"] == "stable")]
    und = [i for i in order if labels[i]["verdict"] == "undecided"]
    with open(OUT / "flag_disagreements.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["id", "catalogue_flag_stable", "verdict_A_rung0", "margin", "margin_err", "margin_rho", "closure", "lam_max", "in_sample"])
        sset = {o["id"] for o in sample}
        for i in dis:
            d = labels[i]; w.writerow([i, flags[i], d["verdict"], repr(d["margin"]), repr(d["margin_err"]), repr(d.get("margin_rho")), repr(d.get("closure")), repr(d.get("lam_max")), i in sset])
    with open(OUT / "flag_undecided.csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow(["id", "catalogue_flag_stable", "verdict_A_rung0", "margin", "margin_err", "closure", "lam_max", "in_sample", "ladder_verdict", "ladder_margin"])
        for i in und:
            d = labels[i]; lr = ladder_recs.get(i, {})
            w.writerow([i, flags[i], d["verdict"], repr(d["margin"]), repr(d["margin_err"]), repr(d.get("closure")), repr(d.get("lam_max")), i in sset, lr.get("verdict", ""), repr(lr.get("margin", ""))])
    um = np.array([labels[i]["margin"] for i in und], float)
    dm = np.array([labels[i]["margin"] for i in dis], float)
    R["g_flag_audit"] = {
        "n": len(order), "n_flag_true": int(sum(bool(v) for v in flags.values())),
        "table": {f"flag_{'stable' if a else 'not_stable'}__A_{b}": n for (a, b), n in sorted(tab.items(), key=str)},
        "n_decided": int(dec_mask.sum()), "n_agree_decided": int(dec_mask.sum()) - len(dis),
        "n_disagree_decided": len(dis),
        "disagreements": [{"id": i, "flag_stable": bool(flags[i]), "verdict": labels[i]["verdict"], "margin": labels[i]["margin"],
                           "margin_err": labels[i]["margin_err"]} for i in dis[:200]],
        "disagreement_abs_margin_min_median_max": [float(np.min(np.abs(dm))), float(np.median(np.abs(dm))), float(np.max(np.abs(dm)))] if len(dm) else None,
        "disagreements_by_direction": dict(Counter(f"flag_{'stable' if flags[i] else 'not_stable'}__A_{labels[i]['verdict']}" for i in dis)),
        "n_undecided": len(und), "undecided_flag_true": int(sum(bool(flags[i]) for i in und)),
        "undecided_margin_min_median_max": [float(np.nanmin(um)), float(np.nanmedian(um)), float(np.nanmax(um))],
        "undecided_margin_nonfinite": int(np.sum(~np.isfinite(um))),
        "undecided_in_sample_decided_by_ladder": dict(Counter(ladder_recs[i]["verdict"] for i in und if i in ladder_recs)),
        "undecided_in_sample_flag_vs_ladder": dict(Counter(f"flag_{'stable' if flags[i] else 'not_stable'}__ladder_{ladder_recs[i]['verdict']}" for i in und if i in ladder_recs)),
        "files": ["flag_disagreements.csv", "flag_undecided.csv"]}

    # ---------------------------------------------------------------- (h) labeller B against A
    lb = {d["id"]: d for d in jl(RUN / "labeller_b.jsonl")}
    assert set(lb) == set(orb)
    tabB = Counter(); tabB0 = Counter(); dB = []; dmr = []; disB = []
    for o in sample:
        i = o["id"]; b = lb[i]
        tabB[(o["verdict"], b["verdict"])] += 1
        tabB0[(labels[i]["verdict"], b["verdict"])] += 1
        if o["verdict"] != b["verdict"]:
            disB.append({"id": i, "A": o["verdict"], "A_margin": o["margin"], "B": b["verdict"], "B_margin": b.get("margin")})
        if o["stratum_sampling"] != "undecided" and b.get("margin") is not None:
            dB.append(abs(b["margin"] - o["margin"]))
            if o.get("margin_rho") is not None and b.get("s1") is not None and b.get("s2") is not None:
                dmr.append(abs(min(b["s1"], b["s2"]) - o["margin_rho"]))
    R["h_labeller_b"] = {
        "n": len(sample), "status": dict(Counter(str(d.get("status")) for d in lb.values())),
        "B_rung": dict(Counter(str(d.get("rung")) for d in lb.values())),
        "table_A_of_record_vs_B": {f"A_{a}__B_{b}": n for (a, b), n in sorted(tabB.items())},
        "table_A_rung0_vs_B": {f"A0_{a}__B_{b}": n for (a, b), n in sorted(tabB0.items())},
        "n_same_verdict": int(sum(n for (a, b), n in tabB.items() if a == b)), "disagreements": disB,
        "abs_margin_diff_decided_at_rung0": {"n": len(dB), "median": float(np.median(dB)), "max": float(np.max(dB))},
        "abs_diff_min_2_minus_abs_rho": {"n": len(dmr), "median": float(np.median(dmr)), "max": float(np.max(dmr))},
        "abs_margin_diff_by_final_stratum_max": {s: float(max([abs(lb[o["id"]]["margin"] - o["margin"]) for o in sample
                                                            if o["stratum"] == s and o["stratum_sampling"] != "undecided"] or [float("nan")]))
                                                 for s in STRATA[:9]},
        "rel_margin_diff_undecided_pool_max": float(max(abs(lb[o["id"]]["margin"] - o["margin"]) / abs(o["margin"]) for o in sample if o["stratum_sampling"] == "undecided"))}

    # ---------------------------------------------------------------- (i) re-checks
    main_by_key = {}
    for v in nb_by.values():
        for d in v:
            main_by_key[(d["orbit"], d["rho_index"], d["k"])] = d
    n_tol = 0; ch = {name: 0 for name in LABELS}; ch1000 = 0; st_change = Counter(); missing = 0
    per_rung_ch = Counter(); rows = []; tolvals = Counter(); kbad = 0
    ch_dir = Counter()
    for d in jl(RUN / "recheck_tol.jsonl"):
        n_tol += 1
        tolvals[d["tol"]] += 1
        if d["k"] % 4 != 0:
            kbad += 1
        m = main_by_key.get((d["orbit"], d["rho_index"], d["k"]))
        if m is None:
            missing += 1; continue
        if m["status"] != d["status"]:
            st_change[(m["status"], d["status"])] += 1
        for name, (dr, bd) in LABELS.items():
            a, b = is_regular_near(m, "2000", dr, bd), is_regular_near(d, "2000", dr, bd)
            if a != b:
                ch[name] += 1
                if name == "primary":
                    per_rung_ch[d["rho_index"]] += 1
                    ch_dir["regular->not" if a else "not->regular"] += 1
                    hm, hd = m["horizons"]["2000"], d["horizons"]["2000"]
                    rows.append([d["orbit"], d["rho_index"], d["k"], orb[d["orbit"]]["stratum"], int(a), int(b), m["status"], d["status"],
                                 hm.get("megno"), hd.get("megno"), hm.get("excursion"), hd.get("excursion"),
                                 m.get("excursion_first_period"), d.get("excursion_first_period")])
        if is_regular_near(m, "1000", False, 10.0) != is_regular_near(d, "1000", False, 10.0):
            ch1000 += 1
    with open(OUT / "neighbour_label_changes_tol.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["orbit", "rho_index", "k", "final_stratum", "primary_tol1e-18", "primary_tol1e-15", "status_1e-18", "status_1e-15",
                    "megno_1e-18", "megno_1e-15", "excursion_1e-18", "excursion_1e-15", "exc_first_1e-18", "exc_first_1e-15"])
        w.writerows(rows)
    mp = defaultdict(dict)
    for d in jl(RUN / "recheck_mp.jsonl"):
        tag = d["id"].split("|")[1]
        mp[(d["orbit"], d["rho_index"], d["k"])][tag] = d
    n_pairs = 0; mp_ch = {name: 0 for name in LABELS}; mp_st = Counter(); mp_rows = []; megdiff = []
    for key, pr in mp.items():
        if "mp" not in pr or "mpref" not in pr:
            continue
        n_pairs += 1
        a, b = pr["mpref"], pr["mp"]
        if a["status"] != b["status"]:
            mp_st[(a["status"], b["status"])] += 1
        for name, (dr, bd) in LABELS.items():
            la, lb_ = is_regular_near(a, "500", dr, bd), is_regular_near(b, "500", dr, bd)
            if la != lb_:
                mp_ch[name] += 1
                if name == "primary":
                    mp_rows.append({"orbit": key[0], "rho_index": key[1], "k": key[2], "double": int(la), "bits113": int(lb_),
                                    "status_double": a["status"], "status_113": b["status"],
                                    "t_end_double": a["t_end"], "t_end_113": b["t_end"]})
        ha, hb_ = a["horizons"]["500"], b["horizons"]["500"]
        if ha.get("alive") and hb_.get("alive"):
            megdiff.append(abs(ha["megno"] - hb_["megno"]))
    R["i_rechecks"] = {
        "tolerance": {"n_reruns": n_tol, "tol_values": {str(k): v for k, v in tolvals.items()}, "k_not_multiple_of_4": kbad,
                      "twin_missing": missing, "expected_reruns": 417 * (9 * 8 + 8),
                      "labels_changed_horizon_2000": ch, "primary_changed_horizon_1000": ch1000,
                      "primary_changed_by_direction": dict(ch_dir),
                      "primary_changed_by_rung": {str(k): v for k, v in sorted(per_rung_ch.items())},
                      "status_changed": {f"{a}->{b}": n for (a, b), n in st_change.items()},
                      "primary_changed_by_final_stratum": dict(Counter(r[3] for r in rows)),
                      "orbits_with_a_changed_primary_label": len({r[0] for r in rows}),
                      "file": "neighbour_label_changes_tol.csv"},
        "bits113": {"n_records": sum(len(v) for v in mp.values()), "n_pairs": n_pairs,
                    "orbits": sorted({k[0] for k in mp}), "n_orbits": len({k[0] for k in mp}),
                    "orbits_S_bin": dict(Counter(orb[o]["S_bin"] for o in {k[0] for k in mp})),
                    "labels_changed_horizon_500": mp_ch, "status_changed": {f"{a}->{b}": n for (a, b), n in mp_st.items()},
                    "primary_changed": mp_rows,
                    "megno_abs_diff_both_alive": {"n": len(megdiff), "median": float(np.median(megdiff)), "max": float(np.max(megdiff))}}}

    # ---------------------------------------------------------------- orbit table
    with open(OUT / "orbit_table.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["id", "stratum_sampling", "stratum", "verdict", "margin", "S_bin", "weight"]
                   + [f"n_regular_r{j}" for j in range(9)] + ["y_share", "Y", "rho50_kind", "rho50", "rho50_coded"]
                   + [f"Y_{n}" for n in LABELS if n != "primary"] + ["twist_status"] + SC)
        for o in sample:
            e = orb[o["id"]]; p = e["labels"]["primary"]; sc = prep[o["id"]].get("scores") or {}
            w.writerow([o["id"], o["stratum_sampling"], o["stratum"], o["verdict"], repr(o["margin"]), o["S_bin"], repr(weight[o["id"]])]
                       + p["n_regular"] + [repr(p["y_share"]), p["Y"], p["rho50_kind"], repr(p["rho50"]), repr(p["rho50_coded"])]
                       + [e["labels"][n]["Y"] for n in LABELS if n != "primary"]
                       + [(prep[o["id"]].get("twist") or {}).get("status")] + [repr(sc.get(k)) for k in SC])
    R["orbits"] = {i: {"stratum_sampling": e["stratum_sampling"], "stratum": e["stratum"], "S_bin": e["S_bin"],
                       **{n: {"n_regular": e["labels"][n]["n_regular"], "Y": e["labels"][n]["Y"],
                              "rho50_kind": e["labels"][n]["rho50_kind"], "rho50_coded": e["labels"][n]["rho50_coded"]}
                          for n in LABELS}} for i, e in orb.items()}
    R["seconds"] = time.time() - t0
    R["written"] = time.strftime("%Y-%m-%d %H:%M:%S")

    def clean(x):
        if isinstance(x, dict):
            return {str(k): clean(v) for k, v in x.items()}
        if isinstance(x, (list, tuple)):
            return [clean(v) for v in x]
        if isinstance(x, (np.floating, float)):
            x = float(x)
            return x if math.isfinite(x) else None
        if isinstance(x, (np.integer,)):
            return int(x)
        if isinstance(x, np.bool_):
            return bool(x)
        return x

    with open(OUT / "recompute.json", "w") as f:
        json.dump(clean(R), f, indent=1, allow_nan=False)
    brief = {k: v for k, v in clean(R).items() if k != "orbits"}
    print(json.dumps(brief, indent=1)[:60000])


if __name__ == "__main__":
    main()
