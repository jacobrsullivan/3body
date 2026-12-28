"""Experiment 106, step 2: the judge's headline table, the comparison with the three attempts'
own numbers, paired bootstrap differences to rho_S2, sensitivity to the label and to dropping a set.

DEVELOPMENT PHASE, EXPLORATORY. Reads results/106_refine_judge/predictions.csv (step 1), the
master table, and for the comparison only: results/105_refine_empirical/final_table.csv,
results/105_refine_geometry/scores.json, results/105_refine_widths/scores.json.
Writes results/106_refine_judge/scores.json, scores.md, disagreements.md.
"""
from __future__ import annotations

import argparse
import json
import sys
import time

import numpy as np
import pandas as pd

import j_lib as J

CANDS = {   # name: (column of predictions.csv, tuned numbers, description)
    "rho_S2": ("rho_S2", 0, "REFERENCE 1: twist reach, c = 1, kappa_exact"),
    "aLb": ("aLb", 2, "REFERENCE 2: a L^b frozen from the opened family"),
    "rho_self": ("rho_self", 0, "empirical attempt: S2 over own-action pairs"),
    "rho_cov": ("rho_cov", 0, "widths attempt at c = 1 (= FM q50 of experiment 101)"),
    "rho_cov_c": ("rho_cov_c", 1, "widths attempt with c = 0.637 tuned on the opened family"),
    "rho_geo": ("rho_geo", 2, "geometry attempt: frac_prim, f12 = 0.25, f3 = 0.5"),
    "rho_geo_K1": ("rho_geo_K1", 2, "geometry: frac (as rho_geo, every record treated as one circuit)"),
    "rho_first_prim": ("rho_first_prim", 0, "geometry: first_prim (f = 1: no tuned number)"),
}
HEAD = ["rho_S2", "aLb", "rho_geo", "rho_cov", "rho_cov_c", "rho_self"]


def best_single_radius(D, name, lab="v2"):
    """Comparator of experiment 101: one radius for every orbit of the set, refitted on the set
    itself to maximise the share of near pairs right (every advantage given to it)."""
    m = D.masks[name]
    pm = m[D.pair_orbit] & D.near[lab]
    rho = D.pair_rho[pm]
    z = D.pair_share[lab][pm] >= 0.5
    rungs = np.unique(D.pair_rho[m[D.pair_orbit]])
    cuts = np.concatenate([[rungs[0] / 2], np.sqrt(rungs[:-1] * rungs[1:]), [rungs[-1] * 2]])
    acc = [float(np.mean((rho <= c) == z)) for c in cuts]
    i = int(np.argmax(acc))
    return float(cuts[i]), acc[i]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--boot", type=int, default=2000)
    a = ap.parse_args()
    t0 = time.time()
    df = J.load_orbits()
    D = J.Data(df, J.load_shares())
    P = pd.read_csv(J.OUT / "predictions.csv")
    assert (P["orbit_id"].values == df["orbit_id"].values).all() and (P["set"].values == df["set"].values).all()
    pred = {k: P[v[0]].to_numpy(float) for k, v in CANDS.items()}
    S = {"labels": {}, "n_boot": a.boot, "seed": [J.SEED, 2], "candidates": {k: {"tuned_numbers": v[1], "what": v[2]} for k, v in CANDS.items()}}

    # ---- point values under the three labels ------------------------------------------------
    for lab in J.LABELS:
        S["labels"][lab] = {}
        for k in CANDS:
            S["labels"][lab][k] = {"sets": {s: J.set_stats(D, pred[k], s, lab) for s in J.SCORE_SETS},
                                   "transfer": J.transfer(D, pred[k], J.TRANSFER_SETS, lab),
                                   "transfer_R2b_all": J.transfer(D, pred[k], J.TRANSFER_SETS_R2B_ALL, lab)}
            st = S["labels"][lab][k]["sets"]
            n = sum(st[s]["near_pairs"] for s in J.TRANSFER_SETS)
            r = sum(st[s]["near_right"] for s in J.TRANSFER_SETS)
            S["labels"][lab][k]["near_pooled_pairs"] = r / n
            S["labels"][lab][k]["near_mean_of_sets"] = float(np.mean([st[s]["near_acc"] for s in J.TRANSFER_SETS]))
            # drop one set in turn
            S["labels"][lab][k]["drop_one"] = {
                s: J.transfer(D, pred[k], [t for t in J.TRANSFER_SETS if t != s], lab) for s in J.TRANSFER_SETS}
        S["labels"][lab]["single_radius_refit_per_set"] = {}
        for s in J.SCORE_SETS:
            r, acc = best_single_radius(D, s, lab)
            S["labels"][lab]["single_radius_refit_per_set"][s] = {"radius": r, "near_acc": acc}

    # ---- bootstrap over orbits (label v2), paired across candidates ---------------------------
    rng = np.random.default_rng([J.SEED, 2])
    reps = J.boot_indices(D, J.SCORE_SETS, a.boot, rng)
    lab = "v2"
    xs = {k: D.x(pred[k], lab) for k in CANDS}
    nk = {k: D.orbit_near_counts(pred[k], lab) for k in CANDS}
    B = {k: {"sp": {s: [] for s in J.SCORE_SETS}, "med": {s: [] for s in J.SCORE_SETS}, "hw": {s: [] for s in J.SCORE_SETS},
             "near": {s: [] for s in J.SCORE_SETS}, "near_pooled": [], "near_mean": [],
             "sd_med": [], "range_med": [], "pooled_hw": [], "pooled_p68": [], "pooled_abs_p68": []} for k in CANDS}
    for rep in reps:
        for k in CANDS:
            xl = []
            tot_n = tot_k = 0.0
            accs = []
            for s in J.SCORE_SETS:
                idx = rep[s]
                x = xs[k][idx]
                x = x[~np.isnan(x)]
                B[k]["med"][s].append(np.median(x))
                p16, p84 = np.percentile(x, [16, 84])
                B[k]["hw"][s].append((p84 - p16) / 2)
                pr = np.where(np.isinf(pred[k][idx]), 1e300, pred[k][idx])
                B[k]["sp"][s].append(J.spearman(pr, D.rho50[lab][idx]))
                n, kk = nk[k][0][idx].sum(), nk[k][1][idx].sum()
                B[k]["near"][s].append(kk / n)
                if s in J.TRANSFER_SETS:
                    xl.append(x)
                    tot_n += n
                    tot_k += kk
                    accs.append(kk / n)
            t = J.transfer_stats(xl)
            B[k]["sd_med"].append(t["sd_med"])
            B[k]["range_med"].append(t["range_med"])
            B[k]["pooled_hw"].append(t["pooled_half_width"])
            B[k]["pooled_p68"].append(t["pooled_p68"])
            B[k]["pooled_abs_p68"].append(t["pooled_abs_p68"])
            B[k]["near_pooled"].append(tot_k / tot_n)
            B[k]["near_mean"].append(float(np.mean(accs)))
    boot = {}
    for k in CANDS:
        b = {"spearman_ci": {s: J.ci(B[k]["sp"][s]) for s in J.SCORE_SETS},
             "median_ci": {s: J.ci(B[k]["med"][s]) for s in J.SCORE_SETS},
             "near_ci": {s: J.ci(B[k]["near"][s]) for s in J.SCORE_SETS}}
        for q in ["sd_med", "range_med", "pooled_hw", "pooled_p68", "pooled_abs_p68", "near_pooled", "near_mean"]:
            b[q + "_ci"] = J.ci(B[k][q])
        # paired differences to rho_S2
        d = {}
        for q in ["sd_med", "range_med", "pooled_hw", "pooled_p68", "pooled_abs_p68", "near_pooled", "near_mean"]:
            diff = np.array(B[k][q]) - np.array(B["rho_S2"][q])
            d[q] = {"ci": J.ci(diff), "share_below_0": float(np.mean(diff < 0)), "share_above_0": float(np.mean(diff > 0))}
        for s in J.SCORE_SETS:
            for q, key in [("near", "near_" + s), ("sp", "spearman_" + s), ("hw", "half_width_" + s)]:
                diff = np.array(B[k][q][s]) - np.array(B["rho_S2"][q][s])
                d[key] = {"ci": J.ci(diff), "share_below_0": float(np.mean(diff < 0)), "share_above_0": float(np.mean(diff > 0))}
            diff = np.abs(np.array(B[k]["med"][s])) - np.abs(np.array(B["rho_S2"]["med"][s]))
            d["abs_median_" + s] = {"ci": J.ci(diff), "share_below_0": float(np.mean(diff < 0))}
        b["minus_rho_S2"] = d
        boot[k] = b
    S["boot_v2"] = boot
    S["seconds"] = round(time.time() - t0, 1)
    J.dump(S, J.OUT / "scores.json")

    # ---- markdown ---------------------------------------------------------------------------
    L = S["labels"]["v2"]
    f = J.fmt
    md = ["# Experiment 106: the judge's scores (DEVELOPMENT PHASE, EXPLORATORY)", "",
          "Written by `experiments/106_refine_judge/j02_score.py`. Label v2 at the final horizon unless a table says",
          f"otherwise. Bootstrap: {a.boot} replicates, orbits resampled inside each set, seed [{J.SEED}, 2]; intervals are 95 %.",
          "x = log10(measured rho_50 / predicted radius); x > 0 means the prediction is too strict.", ""]
    md += ["## T1. Per set: median x [16 %, 84 %] (half width)", "",
           "| candidate | tuned | " + " | ".join(J.SCORE_SETS) + " |", "|---|---|" + "---|" * len(J.SCORE_SETS)]
    for k in CANDS:
        md.append(f"| `{k}` | {CANDS[k][1]} | " + " | ".join(
            f"{f(L[k]['sets'][s]['median'], 2, True)} [{f(L[k]['sets'][s]['p16'], 2, True)}, {f(L[k]['sets'][s]['p84'], 2, True)}] ({f(L[k]['sets'][s]['half_width'], 2)})"
            for s in J.SCORE_SETS) + " |")
    md += ["", "Orbits scored (radius inside the ladder) of orbits in the set: " + ", ".join(
        f"{s} {L['rho_S2']['sets'][s]['n_inside']} of {L['rho_S2']['sets'][s]['n_orbits']}" for s in J.SCORE_SETS) + ".", ""]
    md += ["## T2. Per set: Spearman rank correlation over all orbits (coded value for a censored radius) [95 %]; in brackets after the semicolon the value over the orbits inside the ladder", "",
           "| candidate | " + " | ".join(J.SCORE_SETS) + " |", "|---|" + "---|" * len(J.SCORE_SETS)]
    for k in CANDS:
        md.append(f"| `{k}` | " + " | ".join(
            f"{f(L[k]['sets'][s]['spearman_all'], 2)} [{f(boot[k]['spearman_ci'][s][0], 2)}, {f(boot[k]['spearman_ci'][s][1], 2)}]; {f(L[k]['sets'][s]['spearman_inside'], 2)}"
            for s in J.SCORE_SETS) + " |")
    md += ["", "## T3. Per set: share of near pairs right [95 %]", "",
           "| candidate | " + " | ".join(f"{s} ({L['rho_S2']['sets'][s]['near_pairs']} pairs)" for s in J.SCORE_SETS) + " | pooled pairs of the 5 transfer sets | mean of the 5 sets |",
           "|---|" + "---|" * (len(J.SCORE_SETS) + 2)]
    for k in CANDS:
        md.append(f"| `{k}` | " + " | ".join(
            f"{f(L[k]['sets'][s]['near_acc'])} [{f(boot[k]['near_ci'][s][0])}, {f(boot[k]['near_ci'][s][1])}]" for s in J.SCORE_SETS)
            + f" | {f(L[k]['near_pooled_pairs'])} [{f(boot[k]['near_pooled_ci'][0])}, {f(boot[k]['near_pooled_ci'][1])}]"
            + f" | {f(L[k]['near_mean_of_sets'])} [{f(boot[k]['near_mean_ci'][0])}, {f(boot[k]['near_mean_ci'][1])}] |")
    sr = S["labels"]["v2"]["single_radius_refit_per_set"]
    md.append("| one radius per set, refitted on the set itself (in-sample best cut) | " + " | ".join(
        f"{f(sr[s]['near_acc'])} (r = {sr[s]['radius']:.3g})" for s in J.SCORE_SETS) + " | | "
        + f(float(np.mean([sr[s]['near_acc'] for s in J.TRANSFER_SETS]))) + " |")
    md += ["", "## T4. Transfer over opened, R4, pilot2, R3, R2b_t20 [95 %]", "",
           "| candidate | sd of the 5 set medians | range of the 5 medians | pooled half width (sets weighted equally) | pooled 68 % point of abs(x - common median) | pooled 68 % point of abs(x) | sd with all of R2b | pooled half width, orbits weighted equally |",
           "|---|---|---|---|---|---|---|---|"]
    for k in CANDS:
        t, t2 = L[k]["transfer"], L[k]["transfer_R2b_all"]
        md.append(f"| `{k}` | {f(t['sd_med'])} [{f(boot[k]['sd_med_ci'][0])}, {f(boot[k]['sd_med_ci'][1])}] | "
                  f"{f(t['range_med'])} [{f(boot[k]['range_med_ci'][0])}, {f(boot[k]['range_med_ci'][1])}] | "
                  f"{f(t['pooled_half_width'])} [{f(boot[k]['pooled_hw_ci'][0])}, {f(boot[k]['pooled_hw_ci'][1])}] | "
                  f"{f(t['pooled_p68'])} | {f(t['pooled_abs_p68'])} [{f(boot[k]['pooled_abs_p68_ci'][0])}, {f(boot[k]['pooled_abs_p68_ci'][1])}] | "
                  f"{f(t2['sd_med'])} | {f(t['pooled_half_width_unweighted'])} |")
    md += ["", "The sd, the range and the two spreads about the common median do not change when a candidate is multiplied by a constant;",
           "the 68 % point of abs(x) does.", ""]
    md += ["## T5. Candidate minus rho_S2, paired on the same resamples [95 %] (share of replicates on the better side)", "",
           "Negative is better for the transfer scores; positive is better for the share of near pairs right.", "",
           "| candidate | sd of medians | pooled half width | pooled 68 % of abs(x) | near, pooled pairs | near, mean of sets | " + " | ".join("near " + s for s in J.SCORE_SETS) + " |",
           "|---|---|---|---|---|---|" + "---|" * len(J.SCORE_SETS)]
    for k in CANDS:
        if k == "rho_S2":
            continue
        d = boot[k]["minus_rho_S2"]
        pv = L[k]
        p0 = L["rho_S2"]

        def cell(q, point, better_low):
            c = d[q]["ci"]
            sh = d[q]["share_below_0"] if better_low else d[q]["share_above_0"]
            return f"{f(point, 3, True)} [{f(c[0], 3, True)}, {f(c[1], 3, True)}] ({f(sh, 2)})"
        row = [cell("sd_med", pv["transfer"]["sd_med"] - p0["transfer"]["sd_med"], True),
               cell("pooled_hw", pv["transfer"]["pooled_half_width"] - p0["transfer"]["pooled_half_width"], True),
               cell("pooled_abs_p68", pv["transfer"]["pooled_abs_p68"] - p0["transfer"]["pooled_abs_p68"], True),
               cell("near_pooled", pv["near_pooled_pairs"] - p0["near_pooled_pairs"], False),
               cell("near_mean", pv["near_mean_of_sets"] - p0["near_mean_of_sets"], False)]
        row += [cell("near_" + s, pv["sets"][s]["near_acc"] - p0["sets"][s]["near_acc"], False) for s in J.SCORE_SETS]
        md.append(f"| `{k}` | " + " | ".join(row) + " |")
    md += ["", "## T6. Sensitivity to the label: v2 / departure bound off / frozen primary", "",
           "| candidate | sd of medians | pooled half width | near, mean of the 5 sets | " + " | ".join("median x " + s for s in J.TRANSFER_SETS) + " |",
           "|---|---|---|---|" + "---|" * len(J.TRANSFER_SETS)]
    for k in CANDS:
        row = [" / ".join(f(S["labels"][lab][k]["transfer"]["sd_med"]) for lab in J.LABELS),
               " / ".join(f(S["labels"][lab][k]["transfer"]["pooled_half_width"]) for lab in J.LABELS),
               " / ".join(f(S["labels"][lab][k]["near_mean_of_sets"]) for lab in J.LABELS)]
        row += [" / ".join(f(S["labels"][lab][k]["sets"][s]["median"], 2, True) for lab in J.LABELS) for s in J.TRANSFER_SETS]
        md.append(f"| `{k}` | " + " | ".join(row) + " |")
    md += ["", "Rank of the candidates (1 = best) by sd of medians, by pooled half width and by mean near accuracy under each label:", "",
           "| candidate | " + " | ".join(f"{q}, {lab}" for q in ["sd", "pooled hw", "near"] for lab in J.LABELS) + " |",
           "|---|" + "---|" * 9]
    ranks = {}
    for q, getter, low in [("sd", lambda e: e["transfer"]["sd_med"], True), ("hw", lambda e: e["transfer"]["pooled_half_width"], True),
                           ("near", lambda e: e["near_mean_of_sets"], False)]:
        for lab in J.LABELS:
            vals = {k: getter(S["labels"][lab][k]) for k in CANDS}
            order = sorted(vals, key=lambda k: vals[k] if low else -vals[k])
            ranks[(q, lab)] = {k: order.index(k) + 1 for k in CANDS}
    for k in CANDS:
        md.append(f"| `{k}` | " + " | ".join(str(ranks[(q, lab)][k]) for q in ["sd", "hw", "near"] for lab in J.LABELS) + " |")
    S["ranks_by_label"] = {f"{q}/{lab}": v for (q, lab), v in ranks.items()}
    md += ["", "## T7. Dropping each transfer set in turn (label v2): sd of the remaining four medians / pooled half width", "",
           "| candidate | none dropped | " + " | ".join("without " + s for s in J.TRANSFER_SETS) + " |", "|---|---|" + "---|" * len(J.TRANSFER_SETS)]
    for k in CANDS:
        md.append(f"| `{k}` | {f(L[k]['transfer']['sd_med'])} / {f(L[k]['transfer']['pooled_half_width'])} | " + " | ".join(
            f"{f(L[k]['drop_one'][s]['sd_med'])} / {f(L[k]['drop_one'][s]['pooled_half_width'])}" for s in J.TRANSFER_SETS) + " |")
    md += ["", "Rank by sd of the remaining medians (1 = best):", "",
           "| candidate | none dropped | " + " | ".join("without " + s for s in J.TRANSFER_SETS) + " |", "|---|---|" + "---|" * len(J.TRANSFER_SETS)]
    dr = {}
    for s in [None] + J.TRANSFER_SETS:
        vals = {k: (L[k]["transfer"]["sd_med"] if s is None else L[k]["drop_one"][s]["sd_med"]) for k in CANDS}
        order = sorted(vals, key=lambda k: vals[k])
        dr[s] = {k: order.index(k) + 1 for k in CANDS}
    for k in CANDS:
        md.append(f"| `{k}` | " + " | ".join(str(dr[s][k]) for s in [None] + J.TRANSFER_SETS) + " |")
    md += ["", "## T8. Orbits off by more than a factor 3 (too strict / too generous), and undefined or infinite predictions", "",
           "| candidate | " + " | ".join(J.SCORE_SETS) + " | undefined (NaN) of 441 | infinite of 441 |", "|---|" + "---|" * (len(J.SCORE_SETS) + 2)]
    for k in CANDS:
        md.append(f"| `{k}` | " + " | ".join(
            f"{L[k]['sets'][s]['n_off_factor3_strict']} / {L[k]['sets'][s]['n_off_factor3_generous']}" for s in J.SCORE_SETS)
            + f" | {int(np.isnan(pred[k]).sum())} | {int(np.isinf(pred[k]).sum())} |")
    (J.OUT / "scores.md").write_text("\n".join(md) + "\n")
    J.dump(S, J.OUT / "scores.json")

    # ---- disagreements with the attempts' own numbers -----------------------------------------
    rows = []

    def add(attempt, cand, quantity, theirs, mine, tol=5e-4):
        diff = mine - theirs
        rows.append({"attempt": attempt, "candidate": cand, "quantity": quantity, "theirs": theirs, "judge": mine,
                     "difference": diff, "agree": bool(abs(diff) <= tol)})

    E = pd.read_csv(J.ROOT / "results" / "105_refine_empirical" / "final_table.csv")
    for pre, k in [("REF1", "rho_S2"), ("REF2", "aLb"), ("E1 ", "rho_self")]:
        r = E[E["candidate"].str.startswith(pre)].iloc[0]
        for s in J.SCORE_SETS:
            st = L[k]["sets"][s]
            add("empirical", k, f"{s}: median x", r[f"{s}:med"], st["median"])
            add("empirical", k, f"{s}: 16 % point", r[f"{s}:p16"], st["p16"])
            add("empirical", k, f"{s}: 84 % point", r[f"{s}:p84"], st["p84"])
            add("empirical", k, f"{s}: Spearman (all orbits)", r[f"{s}:spearman"], st["spearman_all"])
            add("empirical", k, f"{s}: near accuracy", r[f"{s}:near_acc"], st["near_acc"])
            add("empirical", k, f"{s}: near pairs", r[f"{s}:near_n"], st["near_pairs"])
        add("empirical", k, "transfer: sd of medians", r["transfer:sd_med"], L[k]["transfer"]["sd_med"])
        add("empirical", k, "transfer: pooled 68 % of abs(x - common median)", r["transfer:pooled_p68"], L[k]["transfer"]["pooled_p68"])
        add("empirical", k, "transfer: pooled 68 % of abs(x)", r["transfer:pooled_abs_p68"], L[k]["transfer"]["pooled_abs_p68"])
    G = json.loads((J.ROOT / "results" / "105_refine_geometry" / "scores.json").read_text())["candidates"]
    for gk, k in [("ref_S2", "rho_S2"), ("ref_L", "aLb"), ("frac_prim", "rho_geo")]:
        for s, gs in zip(J.SCORE_SETS, ["opened", "R4", "pilot2", "R3", "R2b", "R2b_long"]):
            st, g = L[k]["sets"][s], G[gk]["sets"][gs]
            add("geometry", k, f"{s}: median x", g["med"], st["median"])
            add("geometry", k, f"{s}: half width", g["half_width"], st["half_width"])
            add("geometry", k, f"{s}: Spearman as tabulated by the attempt (inside the ladder only)", g["spearman"], st["spearman_inside"])
            add("geometry", k, f"{s}: Spearman, attempt's 'inside' value against the judge's all-orbit value", g["spearman"], st["spearman_all"])
            add("geometry", k, f"{s}: near accuracy", g["near_acc"], st["near_acc"])
        add("geometry", k, "transfer: sd of medians", G[gk]["transfer"]["set_median_sd"], L[k]["transfer"]["sd_med"])
        add("geometry", k, "transfer: pooled half width, orbits weighted equally", G[gk]["transfer"]["pooled_half_width"], L[k]["transfer"]["pooled_half_width_unweighted"])
        add("geometry", k, "transfer: pooled half width, sets weighted equally", G[gk]["transfer"]["balanced_half_width"], L[k]["transfer"]["pooled_half_width"])
    Wj = json.loads((J.ROOT / "results" / "105_refine_widths" / "scores.json").read_text())
    for wk, k in [("rho_S2", "rho_S2"), ("aLb", "aLb"), ("cov_centre", "rho_cov")]:
        for s, ws in zip(J.SCORE_SETS, ["opened", "R4", "pilot2", "R3", "R2b", "R2b_turns20"]):
            st, g = L[k]["sets"][s], Wj["scores"][wk]["sets"][ws]
            add("widths", k, f"{s}: median x", g["med"], st["median"])
            add("widths", k, f"{s}: half width", g["half"], st["half_width"])
            add("widths", k, f"{s}: Spearman (all orbits)", g["spearman"], st["spearman_all"])
            add("widths", k, f"{s}: near accuracy", g["near_acc"], st["near_acc"])
        t = Wj["scores"][wk]["transfer"]
        add("widths", k, "transfer: range of medians", t["med_range"], L[k]["transfer"]["range_med"])
        add("widths", k, "transfer: sd of medians", t["med_sd"], L[k]["transfer"]["sd_med"])
        add("widths", k, "transfer: pooled half width, sets weighted equally", t["pooled_half_w"], L[k]["transfer"]["pooled_half_width"])
    tc = Wj["tuned"]["cov_centre x c"]
    c_exact = tc["c"]
    for s, ws in zip(J.SCORE_SETS, ["opened", "R4", "pilot2", "R3", "R2b", "R2b_turns20"]):
        add("widths", "rho_cov_c (judge: c = 0.637 as declared; attempt: c = %.6f)" % c_exact, f"{s}: near accuracy",
            tc["score"]["sets"][ws]["near_acc"], L["rho_cov_c"]["sets"][s]["near_acc"])
        add("widths", "rho_cov_c", f"{s}: median x", tc["score"]["sets"][ws]["med"], L["rho_cov_c"]["sets"][s]["median"])
    Dg = pd.DataFrame(rows)
    Dg.to_csv(J.OUT / "disagreements.csv", index=False)
    bad = Dg[~Dg["agree"]]
    dm = ["# Experiment 106: the attempts' own numbers against the judge's recomputation (DEVELOPMENT PHASE)", "",
          f"Written by `j02_score.py`. {len(Dg)} numbers compared; {int(Dg['agree'].sum())} agree to 5e-4; {len(bad)} differ.",
          "Full list: `disagreements.csv`. The rows that differ:", "",
          "| attempt | candidate | quantity | theirs | judge | difference |", "|---|---|---|---|---|---|"]
    for _, r in bad.iterrows():
        dm.append(f"| {r['attempt']} | `{r['candidate']}` | {r['quantity']} | {r['theirs']:.4f} | {r['judge']:.4f} | {r['difference']:+.4f} |")
    (J.OUT / "disagreements.md").write_text("\n".join(dm) + "\n")
    print("\n".join(md))
    print("\n".join(dm))
    print("seconds", round(time.time() - t0, 1))


if __name__ == "__main__":
    sys.exit(main())
