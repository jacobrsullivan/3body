"""Experiment 106, step 5: further checks behind the decision.

DEVELOPMENT PHASE, EXPLORATORY. Arithmetic on results/106_refine_judge/predictions.csv, geo_grid.npz
and the master table; nothing is integrated.

X1. Scores by turns of the slower stability angle within the horizon (below 4, 4 to 20, 20 and more).
X2. The transfer scores when the orbits of R2b are restricted at another number of turns, and
    when the 20-turn condition is applied to every set.
X3. Half splits of the opened family: the two fractions of rho_geo tuned on one half, scored on
    the other.
X4. One constant per candidate tuned on four transfer sets, scored on the fifth.
X5. Orbits with a radius outside the ladder, and the 31 orbits of pilot1.

Writes results/106_refine_judge/extra.json, extra.md.
"""
from __future__ import annotations

import sys

import numpy as np
import pandas as pd

import j_lib as J

FOUR = ["rho_S2", "rho_self", "rho_cov_c", "rho_geo"]


def main():
    df = J.load_orbits()
    D = J.Data(df, J.load_shares())
    P = pd.read_csv(J.OUT / "predictions.csv")
    turns = df["turns_slow_angle"].to_numpy(float)
    f = J.fmt
    X = {}
    md = ["# Experiment 106: further checks (DEVELOPMENT PHASE, EXPLORATORY)", "",
          "Written by `experiments/106_refine_judge/j05_extra.py`. Label v2. x = log10(measured rho_50 / predicted radius).", ""]

    # X1
    md += ["## X1. By turns of the slower stability angle within the horizon", "",
           "| set | turns | orbits | inside the ladder | median x: " + " / ".join(FOUR) + " | near accuracy: the same four |", "|---|---|---|---|---|---|"]
    X["by_turns"] = {}
    for s in ["opened", "R4", "pilot2", "R3", "R2b"]:
        for lo, hi, name in [(0, 4, "below 4"), (4, 20, "4 to 20"), (20, np.inf, "20 and more")]:
            m = (df["set"] == s).to_numpy() & (turns >= lo) & (turns < hi)
            if not m.any():
                continue
            e = {"n": int(m.sum()), "n_inside": int((D.code["v2"][m] == 0).sum())}
            for k in FOUR:
                x = D.x(P[k].to_numpy(float))[m]
                x = x[~np.isnan(x)]
                n, kk = D.orbit_near_counts(P[k].to_numpy(float))
                e[k] = {"median": float(np.median(x)) if len(x) else np.nan, "near": float(kk[m].sum() / n[m].sum()) if n[m].sum() else np.nan}
            X["by_turns"][f"{s}|{name}"] = e
            md.append(f"| {s} | {name} | {e['n']} | {e['n_inside']} | " + " / ".join(f(e[k]['median'], 2, True) for k in FOUR) + " | " + " / ".join(f(e[k]['near']) for k in FOUR) + " |")

    # X2
    md += ["", "## X2. The restriction of R2b, and the same condition on every set", "",
           "| orbits of R2b kept | orbits | sd of the five medians: " + " / ".join(FOUR) + " | pooled half width: the same four | median x of the restricted R2b: the same four |", "|---|---|---|---|---|"]
    X["R2b_threshold"] = {}
    keep = D.masks["R2b_t20"].copy()
    for thr in [0, 4, 10, 20, 30, 50]:
        D.masks["R2b_t20"] = ((df["set"] == "R2b") & (turns >= thr)).to_numpy()
        e = {"n": int(D.masks["R2b_t20"].sum())}
        for k in FOUR:
            t = J.transfer(D, P[k].to_numpy(float))
            e[k] = {"sd_med": t["sd_med"], "pooled_half_width": t["pooled_half_width"], "median": J.set_stats(D, P[k].to_numpy(float), "R2b_t20")["median"]}
        X["R2b_threshold"][str(thr)] = e
        md.append(f"| at least {thr} turns | {e['n']} | " + " / ".join(f(e[k]['sd_med']) for k in FOUR) + " | " + " / ".join(f(e[k]['pooled_half_width']) for k in FOUR)
                  + " | " + " / ".join(f(e[k]['median'], 2, True) for k in FOUR) + " |")
    D.masks["R2b_t20"] = keep
    md += ["", "With at least 20 turns required in every set (orbits inside the ladder: " , ""]
    X["all_sets_20_turns"] = {}
    rows = []
    for k in FOUR:
        x = D.x(P[k].to_numpy(float))
        L = []
        for s in ["opened", "R4", "pilot2", "R3", "R2b"]:
            v = x[(df["set"] == s).to_numpy() & (turns >= 20)]
            L.append(v[~np.isnan(v)])
        t = J.transfer_stats(L)
        X["all_sets_20_turns"][k] = {"medians": [float(np.median(v)) for v in L], "n": [len(v) for v in L], "sd_med": t["sd_med"], "pooled_half_width": t["pooled_half_width"]}
        rows.append(f"| `{k}` | " + " / ".join(f(float(np.median(v)), 2, True) for v in L) + f" | {f(t['sd_med'])} | {f(t['pooled_half_width'])} |")
    md[-2] = "With at least 20 turns required in every set (orbits inside the ladder: " + ", ".join(
        f"{s} {n}" for s, n in zip(["opened", "R4", "pilot2", "R3", "R2b"], X["all_sets_20_turns"]["rho_S2"]["n"])) + "):"
    md += ["| candidate | median x: opened / R4 / pilot2 / R3 / R2b | sd of medians | pooled half width |", "|---|---|---|---|"] + rows

    # X3
    g = np.load(J.OUT / "geo_grid.npz")
    grid, F12, F3, F4 = g["grid"], list(g["f12"]), list(g["f3"]), list(g["f4"])
    l0 = F4.index(1.0)
    rng = np.random.default_rng([J.SEED, 9])
    idx = np.flatnonzero(D.masks["opened"])
    n2, k2 = D.orbit_near_counts(P["rho_S2"].to_numpy(float))
    x2 = D.x(P["rho_S2"].to_numpy(float))
    res = []
    for _ in range(200):
        perm = rng.permutation(idx)
        a, b = perm[:len(idx) // 2], perm[len(idx) // 2:]
        ok = a[D.code["v2"][a] == 0]
        loss = np.mean(np.abs(np.log10(D.rho50["v2"][ok][:, None, None] / grid[ok][:, :, :, l0])), axis=0)
        i, j = np.unravel_index(np.argmin(loss), loss.shape)
        pred = grid[:, i, j, l0]
        n, k = D.orbit_near_counts(pred)
        x = D.x(pred)[b]
        x = x[~np.isnan(x)]
        xs = x2[b]
        xs = xs[~np.isnan(xs)]
        res.append((F12[i], F3[j], k[b].sum() / n[b].sum(), k2[b].sum() / n2[b].sum(), np.percentile(np.abs(x), 68), np.percentile(np.abs(xs), 68), np.median(x)))
    res = np.array(res)
    X["opened_half_splits"] = {
        "n_splits": 200, "f12_median": float(np.median(res[:, 0])), "f12_p05_p95": [float(v) for v in np.percentile(res[:, 0], [5, 95])],
        "f3_median": float(np.median(res[:, 1])), "f3_p05_p95": [float(v) for v in np.percentile(res[:, 1], [5, 95])],
        "near_geo_other_half": float(res[:, 2].mean()), "near_rho_S2_other_half": float(res[:, 3].mean()),
        "near_diff_mean": float((res[:, 2] - res[:, 3]).mean()), "near_diff_p05_p95": [float(v) for v in np.percentile(res[:, 2] - res[:, 3], [5, 95])],
        "abs_p68_geo": float(res[:, 4].mean()), "abs_p68_rho_S2": float(res[:, 5].mean()), "median_x_geo": float(res[:, 6].mean())}
    e = X["opened_half_splits"]
    md += ["", "## X3. Half splits of the opened family (200 splits; f4 = 1)", "",
           f"Fractions tuned on one half: f12 median {e['f12_median']:.2f} (5 % to 95 %: {e['f12_p05_p95'][0]:.2f} to {e['f12_p05_p95'][1]:.2f}), f3 median {e['f3_median']:.2f} ({e['f3_p05_p95'][0]:.2f} to {e['f3_p05_p95'][1]:.2f}).",
           f"On the other half: near accuracy {f(e['near_geo_other_half'])} against {f(e['near_rho_S2_other_half'])} for rho_S2, difference {f(e['near_diff_mean'], 3, True)} (5 % to 95 % of the splits: {f(e['near_diff_p05_p95'][0], 3, True)} to {f(e['near_diff_p05_p95'][1], 3, True)});",
           f"68 % point of abs(x) {f(e['abs_p68_geo'])} against {f(e['abs_p68_rho_S2'])}; median x {f(e['median_x_geo'], 3, True)}. The spread over splits is not a confidence interval.", ""]

    # X4
    md += ["## X4. One constant tuned on four transfer sets, scored on the fifth", "",
           "The constant sets the common median of x of the four other sets (every set weighted equally) to zero. Cells: constant; abs(median x); 68 % point of abs(x); near accuracy on the held-out set.", "",
           "| candidate | " + " | ".join("held out: " + s for s in J.TRANSFER_SETS) + " | mean of the five: abs(median) / 68 % point / near |", "|---|" + "---|" * (len(J.TRANSFER_SETS) + 1)]
    X["held_out_constant"] = {}
    for k in ["rho_S2", "rho_self", "rho_cov", "rho_first_prim", "rho_geo"]:
        rows = []
        for s in J.TRANSFER_SETS:
            rest = [t for t in J.TRANSFER_SETS if t != s]
            c = 10 ** J.transfer(D, P[k].to_numpy(float), rest)["common_median"]
            st = J.set_stats(D, P[k].to_numpy(float) * c, s)
            rows.append({"set": s, "constant": c, "abs_median": abs(st["median"]), "abs_p68": st["abs_p68"], "near": st["near_acc"]})
        mean = [float(np.mean([r[q] for r in rows])) for q in ["abs_median", "abs_p68", "near"]]
        X["held_out_constant"][k] = {"rows": rows, "mean": mean}
        md.append(f"| `{k}` | " + " | ".join(f"{r['constant']:.3f}; {f(r['abs_median'])}; {f(r['abs_p68'])}; {f(r['near'])}" for r in rows) + " | " + " / ".join(f(v) for v in mean) + " |")
    md += ["", "As declared (no constant refitted), mean over the five transfer sets, and in brackets over the four sets other than the opened family:", "",
           "| candidate | abs(median x) | 68 % point of abs(x) | near accuracy |", "|---|---|---|---|"]
    X["declared_means"] = {}
    for k in ["rho_S2", "rho_self", "rho_cov_c", "rho_geo", "aLb"]:
        v = np.array([[abs(J.set_stats(D, P[k].to_numpy(float), s)["median"]), J.set_stats(D, P[k].to_numpy(float), s)["abs_p68"],
                       J.set_stats(D, P[k].to_numpy(float), s)["near_acc"]] for s in J.TRANSFER_SETS])
        X["declared_means"][k] = {"all5": v.mean(axis=0).tolist(), "without_opened": v[1:].mean(axis=0).tolist()}
        md.append(f"| `{k}` | " + " | ".join(f"{f(v[:, i].mean())} ({f(v[1:, i].mean())})" for i in range(3)) + " |")

    # X5
    md += ["", "## X5. Radii outside the ladder, and pilot1", "",
           "| set | candidate | radius below the ladder: predicted below the smallest rung | radius above the ladder: predicted above the largest rung |", "|---|---|---|---|"]
    X["censored"] = {}
    for s in ["opened", "R2b", "pilot2", "pilot1"]:
        mm = (df["set"] == s).to_numpy()
        lo = mm & (df["rho50_code_v2_final"].to_numpy() == -1)
        hi = mm & (df["rho50_code_v2_final"].to_numpy() == 1)
        for k in ["rho_S2", "rho_self", "rho_cov_c", "rho_geo", "aLb"]:
            p = P[k].to_numpy(float)
            e = {"below_n": int(lo.sum()), "below_predicted": int((p[lo] < df["ladder_min"].to_numpy()[lo]).sum()),
                 "above_n": int(hi.sum()), "above_predicted": int((p[hi] > df["ladder_max"].to_numpy()[hi]).sum())}
            X["censored"][f"{s}|{k}"] = e
            md.append(f"| {s} | `{k}` | {e['below_predicted']} of {e['below_n']} | {e['above_predicted']} of {e['above_n']} |")
    # X6: scores of the cloud candidates on other fixed designs
    ds = pd.read_csv(J.OUT / "design_sensitivity.csv")
    mg = df[["set", "orbit_id"]].merge(ds, on=["set", "orbit_id"], how="left")
    md += ["", "## X6. The cloud candidates on other fixed designs (values of `design_sensitivity.csv`)", "",
           "Cells: median x / near accuracy / Spearman (all orbits).", "",
           "| candidate and design | " + " | ".join(J.TRANSFER_SETS) + " | sd of medians | pooled half width |", "|---|" + "---|" * (len(J.TRANSFER_SETS) + 2)]
    X["designs"] = {}
    for name, col, const, base in [("rho_geo, registered design (128 directions, seed [20261228, 1], every second phase)", "rho_geo", 1.0, "rho_geo"),
                                   ("rho_geo, 128 directions, seed [20261229, 11]", "geo_alt0", 1.0, "rho_geo"),
                                   ("rho_geo, 128 directions, seed [20261229, 12]", "geo_alt1", 1.0, "rho_geo"),
                                   ("rho_geo, 128 directions, seed [20261229, 13]", "geo_alt2", 1.0, "rho_geo"),
                                   ("rho_geo, 512 directions of seed [20261227, 1], all phases", "geo_512dir_all_phases", 1.0, "rho_geo"),
                                   ("rho_cov_c, registered design (512 directions, seed [20261227, 1])", "rho_cov", 0.637, "rho_cov_c"),
                                   ("rho_cov_c, 512 directions, seed [20261229, 11]", "cov_alt0", 0.637, "rho_cov_c"),
                                   ("rho_cov_c, 512 directions, seed [20261229, 12]", "cov_alt1", 0.637, "rho_cov_c"),
                                   ("rho_cov_c, 512 directions, seed [20261229, 13]", "cov_alt2", 0.637, "rho_cov_c")]:
        pred = mg[col].to_numpy(float) * const
        pred = np.where(np.isnan(pred), P[base].to_numpy(float), pred)      # R2 rows are not scored
        st = {s_: J.set_stats(D, pred, s_) for s_ in J.TRANSFER_SETS}
        t = J.transfer(D, pred)
        X["designs"][name] = {"sets": {s_: {"median": st[s_]["median"], "near": st[s_]["near_acc"], "spearman": st[s_]["spearman_all"]} for s_ in J.TRANSFER_SETS},
                              "sd_med": t["sd_med"], "pooled_half_width": t["pooled_half_width"]}
        md.append(f"| {name} | " + " | ".join(f"{f(st[s_]['median'], 3, True)} / {f(st[s_]['near_acc'])} / {f(st[s_]['spearman_all'], 2)}" for s_ in J.TRANSFER_SETS)
                  + f" | {f(t['sd_med'])} | {f(t['pooled_half_width'])} |")
    J.dump(X, J.OUT / "extra.json")
    (J.OUT / "extra.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    sys.exit(main())
