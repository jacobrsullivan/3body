#!/usr/bin/env python3
"""Experiment 082, second pass: quantities added AFTER the pipeline's summary.json and tables.md
had been opened (their numbers, not the pipeline's code), so that every auxiliary number printed
there has a counterpart computed here from the stage files.

Nothing in recompute.py was changed after that point; this script adds, with its own code:
 E1 the neighbour classes of the O1 x O3 table (regular / departed / chaotic / escape / close /
    unreliable) at the rung of Y, by final stratum. My reading of the docstring of
    rfi.neighbourhood plus PROTOCOL section 2: a run that stopped before the horizon has the class
    of its stop; otherwise "unreliable" when the energy error is >= 1e-9, else "chaotic" when
    MEGNO >= 3.0, else "departed" when the excursion exceeds 10 x that of the first period, else
    "regular".
 E2 horizon flips of the primary neighbour label, N = 1,000 against 2,000, by final stratum; the
    rank agreement of rho_50 between the two horizons; H-graded at the check horizon.
 E3 the number of neighbours whose class (E1) changes in the two re-checks.
 E4 labeller B against A: |difference of min(2 - |rho_j|)| over all 417 sampled orbits (the first
    pass used the 385 decided at rung 0).
 E5 the mean boundary error (t2p_mean) of P1, from the stored P1 predictions: distance in the
    (m1, m2) plane from the midpoint of each grid edge whose two decided ends have different true
    verdicts to the nearest midpoint of a grid edge whose two ends have different predicted
    verdicts. Definition inferred from PROTOCOL section 6, 080 README section 4 readings 8 and 9,
    and the field names of hboundary.json; bs_lib.py was not read.
 E6 Monte-Carlo spread of the bootstrap ends: 20 seeds x 2,000 replicates for the lower end of
    S4 - S0 and of the weighted balanced accuracy.
 E7 per-stratum weights of the P1 errors (protocol strata) at 1,000 anchors.

Usage: .env/bin/python experiments/082_opening1_recompute/recompute_extras.py
Output: results/082_opening1_recompute/extras.json
"""
import json
import math
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import recompute as rc  # noqa: E402  (this folder's own script)

RUN, OUT = rc.RUN, rc.OUT


def nb_class(d, horizon, bound=10.0):
    h = d["horizons"].get(horizon)
    if not h or not h.get("alive"):
        return {"close": "close", "escape": "escape"}.get(d["status"], d["status"])
    if not (h["energy_err"] < rc.ENERGY_MAX):
        return "unreliable"
    if not (h["megno"] < rc.MEGNO_MAX):
        return "chaotic"
    if bound is not None and not (h["excursion"] <= bound * d["excursion_first_period"]):
        return "departed"
    return "regular"


def main():
    t0 = time.time()
    E = {"script": "experiments/082_opening1_recompute/recompute_extras.py",
         "note": "second pass, written after the pipeline's summary.json and tables.md were opened; "
                 "the pipeline's code had still not been read when this ran"}
    sample = json.load(open(RUN / "sample.json"))["sample"]
    S = {o["id"]: o for o in sample}
    pop = Counter()
    labels = {}
    for d in rc.jl(RUN / "labels.jsonl"):
        labels[d["id"]] = d
        pop["undecided" if d["verdict"] == "undecided" else rc.stratum_of_margin(d["margin"])] += 1
    n_samp = Counter(o["stratum_sampling"] for o in sample)

    # ---- E1, E2
    nbs = defaultdict(list)
    for d in rc.jl(RUN / "neighbours.jsonl"):
        nbs[d["orbit"]].append(d)
    cls_y = defaultdict(Counter)
    flips = defaultdict(Counter)
    cls_all = Counter()
    for i, v in nbs.items():
        s = S[i]["stratum"]
        for d in v:
            c = nb_class(d, "2000")
            cls_all[c] += 1
            if d["rho_index"] == rc.Y_RUNG:
                cls_y[s][c] += 1
            a = rc.is_regular_near(d, "1000", False, 10.0)
            b = rc.is_regular_near(d, "2000", False, 10.0)
            flips[s]["n"] += 1
            if a and not b:
                flips[s]["regular_to_not"] += 1
            if b and not a:
                flips[s]["not_to_regular"] += 1
    E["E1_classes_at_y_rung_by_final_stratum"] = {s: dict(c) for s, c in cls_y.items()}
    E["E1_classes_all_neighbours"] = dict(cls_all)
    E["E2_horizon_flips_primary_by_final_stratum"] = {s: dict(c) for s, c in flips.items()}
    E["E2_horizon_flips_primary_all"] = {k: int(sum(c[k] for c in flips.values())) for k in ("n", "regular_to_not", "not_to_regular")}

    R = json.load(open(OUT / "recompute.json"))
    prep = {d["id"]: d for d in rc.jl(RUN / "prep.jsonl")}
    # rho50 at both horizons (recomputed here from the neighbours)
    def shares_of(i, hz):
        per = defaultdict(list)
        for d in nbs[i]:
            per[d["rho_index"]].append(rc.is_regular_near(d, hz, False, 10.0))
        return [sum(per[j]) / len(per[j]) for j in range(9)]
    st_ids = [o["id"] for o in sample if o["verdict"] == "stable" and (prep[o["id"]].get("twist") or {}).get("status") == "ok"]
    r2000 = [rc.rho50(shares_of(i, "2000"))[2] for i in st_ids]
    r1000 = [rc.rho50(shares_of(i, "1000"))[2] for i in st_ids]
    kinds1000 = Counter(rc.rho50(shares_of(i, "1000"))[0] for i in st_ids)
    E["E2_rho50_rank_agreement_1000_vs_2000"] = {"n": len(st_ids), "spearman": rc.spearman(r1000, r2000)}
    sp1000 = {k: rc.spearman([prep[i]["scores"][k] for i in st_ids], r1000)
              for k in ("S0_margin", "S1_resdist", "S2_twist_reach", "S3_nf_radius", "S4_combined", "S5_twist_cond")}
    E["E2_h_graded_check_horizon_1000"] = {"n": len(st_ids), "spearman": sp1000, "kinds": dict(kinds1000),
                                           "S4_minus_S0": sp1000["S4_combined"] - sp1000["S0_margin"]}

    # ---- E3
    main_by = {(d["orbit"], d["rho_index"], d["k"]): d for v in nbs.values() for d in v}
    ch = 0; n = 0; pairs = Counter()
    for d in rc.jl(RUN / "recheck_tol.jsonl"):
        m = main_by[(d["orbit"], d["rho_index"], d["k"])]
        n += 1
        a, b = nb_class(m, "2000"), nb_class(d, "2000")
        if a != b:
            ch += 1; pairs[f"{a}->{b}"] += 1
    E["E3_recheck_tol_class_changes"] = {"n": n, "changed": ch, "pairs": dict(pairs)}
    mp = defaultdict(dict)
    for d in rc.jl(RUN / "recheck_mp.jsonl"):
        mp[(d["orbit"], d["rho_index"], d["k"])][d["id"].split("|")[1]] = d
    chm = 0; pm = Counter()
    for pr in mp.values():
        a, b = nb_class(pr["mpref"], "500"), nb_class(pr["mp"], "500")
        if a != b:
            chm += 1; pm[f"{a}->{b}"] += 1
    E["E3_recheck_mp_class_changes"] = {"n": len(mp), "changed": chm, "pairs": dict(pm)}

    # ---- E4
    lb = {d["id"]: d for d in rc.jl(RUN / "labeller_b.jsonl")}
    diffs = []; diffs_m = []
    for o in sample:
        b = lb[o["id"]]
        if b.get("s1") is not None and b.get("s2") is not None and o.get("margin_rho") is not None:
            diffs.append(abs(min(b["s1"], b["s2"]) - o["margin_rho"]))
        diffs_m.append(abs(b["margin"] - o["margin"]))
    E["E4_labeller_b_abs_diff_min_2_minus_abs_rho_all_sampled"] = {"n": len(diffs), "median": float(np.median(diffs)), "max": float(np.max(diffs))}
    E["E4_labeller_b_abs_diff_margin_all_sampled"] = {"n": len(diffs_m), "median": float(np.median(diffs_m)), "max": float(np.max(diffs_m))}
    # cause of the large differences of the stored 'margin' fields: the discriminant term
    k1 = k2 = 0; nst = 0
    for o in sample:
        b = lb[o["id"]]
        if o["verdict"] == "stable" and b.get("D") is not None and b["D"] >= 0:
            nst += 1
            k1 += abs(min(b["s1"], b["s2"], b["sD"]) - b["margin"]) < 1e-12 and abs(b["sD"] - b["D"] / 4) < 1e-12 * max(1, b["D"])
            k2 += abs(min(b["s1"], b["s2"], math.sqrt(b["D"])) - o["margin"]) < 1e-5 * max(1.0, abs(o["margin"]))
    E["E4_margin_definition"] = {"n_linearly_stable": nst, "B_margin_is_min_s1_s2_D_over_4": int(k1),
                                 "A_margin_is_min_s1_s2_sqrt_D_within_1e-5": int(k2)}

    # ---- E5 boundary error of P1
    z = np.load(RUN / "hboundary_predictions.npz", allow_pickle=False)
    ids = [str(x) for x in z["id"]]
    ij = np.array([[int(round(float(a) * 1000)), int(round(float(b) * 1000))] for a, b in (i.rsplit(":", 1)[1].split("_") for i in ids)])
    idx = {(int(a), int(b)): k for k, (a, b) in enumerate(ij)}
    verd = np.array([labels[i]["verdict"] for i in ids])
    dec = verd != "undecided"
    tru = verd == "stable"
    e_a, e_b, mids = [], [], []
    for k, (a, b) in enumerate(ij):
        for da, db in ((1, 0), (0, 1)):
            j = idx.get((int(a) + da, int(b) + db))
            if j is not None:
                e_a.append(k); e_b.append(j); mids.append(((a + 0.5 * da) * 1e-3, (b + 0.5 * db) * 1e-3))
    e_a, e_b, mids = np.array(e_a), np.array(e_b), np.array(mids)
    both = dec[e_a] & dec[e_b]
    tb = both & (tru[e_a] != tru[e_b])
    E["E5_boundary"] = {"grid_edges": int(len(e_a)), "edges_with_an_undecided_end": int(np.sum(~both)),
                        "true_boundary_edges": int(tb.sum()), "sizes": {}}
    from scipy.spatial import cKDTree
    for n_anchor in (30, 100, 300, 1000):
        pr = z[f"margin_hat_{n_anchor}"] > 0
        out = {}
        for name, mask in (("predicted_edges_both_ends_decided", both & (pr[e_a] != pr[e_b])),
                           ("predicted_edges_all", pr[e_a] != pr[e_b])):
            if mask.sum() == 0:
                out[name] = {"n_pred": 0}
                continue
            d_t2p = cKDTree(mids[mask]).query(mids[tb])[0]
            d_p2t = cKDTree(mids[tb]).query(mids[mask])[0]
            out[name] = {"n_pred": int(mask.sum()), "t2p_mean": float(d_t2p.mean()), "p2t_mean": float(d_p2t.mean()),
                         "sym_mean": float(0.5 * (d_t2p.mean() + d_p2t.mean())),
                         "t2p_p95": float(np.percentile(d_t2p, 95)), "t2p_max": float(d_t2p.max())}
        E["E5_boundary"]["sizes"][str(n_anchor)] = out

    # ---- E7 P1 errors at 1,000 anchors by protocol stratum
    anc = set(z["anchors_1000"].tolist())
    pr = z["margin_hat_1000"] > 0
    wrong = Counter(); ntest = Counter()
    for k, i in enumerate(ids):
        if k in anc or not dec[k]:
            continue
        s = rc.stratum_of_margin(labels[i]["margin"])
        ntest[s] += 1
        if pr[k] != tru[k]:
            wrong[s] += 1
    E["E7_P1_1000_by_protocol_stratum"] = {s: {"n": ntest[s], "wrong": wrong[s]} for s in rc.STRATA[:9]}

    # ---- E6 Monte-Carlo spread of bootstrap ends
    orb = R["orbits"]
    y = np.array([orb[i]["primary"]["rho50_coded"] for i in st_ids])
    x4 = np.array([prep[i]["scores"]["S4_combined"] for i in st_ids]); x0 = np.array([prep[i]["scores"]["S0_margin"] for i in st_ids])
    strat = np.array([S[i]["stratum_sampling"] for i in st_ids])
    groups = [np.where(strat == s)[0] for s in sorted(set(strat))]
    lows, highs = [], []
    for seed in range(1, 21):
        rng = np.random.default_rng(1000 + seed)
        dd = []
        for _ in range(rc.N_BOOT):
            ix = np.concatenate([g[rng.integers(0, len(g), len(g))] for g in groups])
            dd.append(rc.spearman(x4[ix], y[ix]) - rc.spearman(x0[ix], y[ix]))
        lo, hi, _ = rc.pct(dd); lows.append(lo); highs.append(hi)
    E["E6_S4_minus_S0_bootstrap_ends_over_20_seeds"] = {"lower_min": min(lows), "lower_max": max(lows), "lower_mean": float(np.mean(lows)), "lower_sd": float(np.std(lows, ddof=1)),
                                                        "upper_min": min(highs), "upper_max": max(highs), "upper_mean": float(np.mean(highs)), "upper_sd": float(np.std(highs, ddof=1))}
    dec_s = [o for o in sample]
    Sb = {o["id"]: o["S_bin"] for o in dec_s}; Y = {o["id"]: orb[o["id"]]["primary"]["Y"] for o in dec_s}
    gr = defaultdict(list)
    for o in dec_s:
        gr[o["stratum_sampling"]].append(o["id"])
    arr = {s: (np.array([Sb[i] for i in v]), np.array([Y[i] for i in v]), pop[s] / n_samp[s]) for s, v in gr.items()}
    lows, highs = [], []
    for seed in range(1, 21):
        rng = np.random.default_rng(2000 + seed)
        bas = []
        for _ in range(rc.N_BOOT):
            c = {"s1y1": 0.0, "s1y0": 0.0, "s0y1": 0.0, "s0y0": 0.0}
            for s, (sa, ya, w) in arr.items():
                ix = rng.integers(0, len(sa), len(sa)); a, b = sa[ix], ya[ix]
                c["s1y1"] += w * np.sum((a == 1) & (b == 1)); c["s1y0"] += w * np.sum((a == 1) & (b == 0))
                c["s0y1"] += w * np.sum((a == 0) & (b == 1)); c["s0y0"] += w * np.sum((a == 0) & (b == 0))
            bas.append(rc.bal_acc_table(c)[0])
        lo, hi, _ = rc.pct(bas); lows.append(lo); highs.append(hi)
    E["E6_weighted_bal_acc_bootstrap_ends_over_20_seeds"] = {"lower_min": min(lows), "lower_max": max(lows), "lower_sd": float(np.std(lows, ddof=1)),
                                                             "upper_min": min(highs), "upper_max": max(highs), "upper_sd": float(np.std(highs, ddof=1))}
    E["seconds"] = time.time() - t0
    json.dump(E, open(OUT / "extras.json", "w"), indent=1)
    print(json.dumps(E, indent=1))


if __name__ == "__main__":
    main()
