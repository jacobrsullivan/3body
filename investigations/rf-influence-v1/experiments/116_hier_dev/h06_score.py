"""Experiment 116, step 6: scores of the candidate radii on the development set of hier114.

DEVELOPMENT PHASE. NOTHING IS TUNED ON THIS SET: every radius is read from the hashed file
dev_predictions.json (h02_predict.py), the constants are those of the task (C_E = 1.41 of
experiment 115; c_N in {3, 4, 5.25, 6.5, 8, 12}; the coordinator fixes c_N from Lagrange data
elsewhere). The one exception is the comparator "one radius for every orbit", which is refitted
on the orbits it is scored on, by its definition.

Run from the campaign folder after h05_tables.py (one process, about 20 seconds):
    .env/bin/python -B experiments/116_hier_dev/h06_score.py
Writes results/116_hier_dev/scores.json and scores.md.
"""
from __future__ import annotations

import json
import math

import pandas as pd

import h_lib as H
import h_score as S
from h_lib import np

CANDS = (["rho_geo", "rho_S2", "rho_cov_c", "PE"] + ["PN_%g" % c for c in H.C_N_LIST])
NAMES = {"rho_geo": "rho_geo", "rho_S2": "rho_S2", "rho_cov_c": "rho_cov x 0.637", "PE": "PE = min(rho_geo, 1.41 / E_perp)",
         "rho_self": "rho_self (reading)", "rho_geo_no_fraction": "rho_geo with no line fraction (reading)",
         "rho_tw": "twist-only radius rho_tw, no resonance (reading)",
         "C0": "one radius for every orbit, refitted on the orbits scored"}
#: readings of results/106_refine_judge/frozen_candidates.md that are reported beside the candidates, with no bar
READINGS = ["rho_self", "rho_geo_no_fraction", "rho_tw"]
for _c in H.C_N_LIST:
    NAMES["PN_%g" % _c] = "PN = min(rho_geo, %g x N3)" % _c


def fmt(v, f="%+.2f"):
    return "-" if v is None or (isinstance(v, float) and math.isnan(v)) else f % v


def main():
    print(H.BANNER, flush=True)
    rec = (H.OUT / "dev_predictions.sha256").read_text().split()
    if H.sha256_file(H.OUT / "dev_predictions.json") != rec[0]:
        raise SystemExit("REFUSED: dev_predictions.json does not have the recorded SHA-256")
    ot = pd.read_csv(H.OUT / "dev_orbit_table.csv")
    sc = pd.read_csv(H.OUT / "dev_share_curves.csv")
    ins = ot[ot["group"] == "in_scope"].reset_index(drop=True)
    pos = {o: i for i, o in enumerate(ins["id"])}
    sh = sc[sc["id"].isin(pos)]
    st = S.Set(list(ins["id"]), ins["rho50"], ins["code"], [pos[o] for o in sh["id"]], sh["rho"], sh["share"])
    pred = {c: ins[c].to_numpy(float) for c in CANDS + READINGS}
    X = ins["X"].to_numpy(float)
    draws = (ins["origin"] == "main").to_numpy()
    groups = {"all in-scope orbits": np.ones(len(ins), bool), "draws of this experiment (predictions written before their runs)": draws,
              "pilot orbits of experiment 114 (radii known before)": ~draws}
    for lo, hi in H.X_BANDS:
        groups["X from %g to %g" % (lo, hi)] = np.array([H.x_band(x) == "%g to %g" % (lo, hi) for x in X])
    binds = {"PE": ins["PE_binds"].to_numpy(bool), **{"PN_%g" % c: ins["PN_%g_binds" % c].to_numpy(bool) for c in H.C_N_LIST}}

    out = {"status": H.BANNER, "predictions_sha256": rec[0], "predictions_written": " ".join(rec[2:]),
           "n_in_scope": int(len(ins)), "n_code0": int((ins["code"] == 0).sum()), "groups": {}}
    for gname, m in groups.items():
        g = {"orbits": int(m.sum()), "candidates": {}}
        if m.sum() == 0:
            out["groups"][gname] = g
            continue
        for c in CANDS + READINGS:
            s = st.stats(pred[c], m)
            if c in binds:
                s["cap_binds_on"] = int((binds[c] & m).sum())
            if c != "rho_geo":
                s["near_share_minus_rho_geo"] = st.paired_difference(pred[c], pred["rho_geo"], m)
            g["candidates"][c] = s
        c0 = st.best_single_radius(m)
        s = st.stats(c0, m)
        s["radius"] = c0
        s["near_share_minus_rho_geo"] = st.paired_difference(np.full(len(ins), c0), pred["rho_geo"], m)
        g["candidates"]["C0"] = s
        c0_all = st.best_single_radius(None)
        s = st.stats(c0_all, m)
        s["radius"] = c0_all
        g["candidates"]["C0_fitted_on_all_in_scope"] = s
        out["groups"][gname] = g

    # ---- the two caps: where they would bind ----
    okp = np.isfinite(pred["rho_geo"])
    r1 = (ins["rho_geo_times_E_perp_over_1p41"]).to_numpy(float)
    r2 = (ins["rho_geo_over_N3"]).to_numpy(float)
    i1, i2 = int(np.nanargmax(r1)), int(np.nanargmax(r2))
    out["caps"] = {
        "largest_rho_geo_times_E_perp_over_1p41": {"value": float(r1[i1]), "orbit": ins["id"][i1], "X": float(X[i1])},
        "largest_rho_geo_over_N3": {"value": float(r2[i2]), "orbit": ins["id"][i2], "X": float(X[i2])},
        "PE_binds_on": int(binds["PE"].sum()), "PE_binds_ids": [o for o, b in zip(ins["id"], binds["PE"]) if b],
        "PN_binds_on": {"%g" % c: int(binds["PN_%g" % c].sum()) for c in H.C_N_LIST},
        "PN_binds_ids": {"%g" % c: [o for o, b in zip(ins["id"], binds["PN_%g" % c]) if b] for c in H.C_N_LIST},
        "c_N_below_which_PN_binds_on_some_orbit": float(np.nanmax(r2)),
        "C_E_below_which_PE_binds_on_some_orbit": float(np.nanmax(r1) * 1.41),
        "quantiles_of_rho_geo_times_E_perp_over_1p41": [float(v) for v in np.nanpercentile(r1, [16, 50, 84, 100])],
        "quantiles_of_rho_geo_over_N3": [float(v) for v in np.nanpercentile(r2, [16, 50, 84, 100])],
        "by_band": {}}
    for lo, hi in H.X_BANDS:
        m = groups["X from %g to %g" % (lo, hi)]
        if m.sum():
            out["caps"]["by_band"]["%g to %g" % (lo, hi)] = {
                "orbits": int(m.sum()), "largest_rho_geo_times_E_perp_over_1p41": float(np.nanmax(r1[m])),
                "largest_rho_geo_over_N3": float(np.nanmax(r2[m])), "median_E_perp": float(np.nanmedian(ins["E_perp"][m])),
                "median_N3": float(np.nanmedian(ins["N3"][m])), "median_rho_geo": float(np.nanmedian(pred["rho_geo"][m])),
                "median_rho50": float(np.nanmedian(ins["rho50"][m]))}
    # rule 3(a) of LOGBOOK entry 16: a cap is set aside if it lowers the share of near pairs right by more than 0.02
    allg = out["groups"]["all in-scope orbits"]["candidates"]
    out["rule_3a_on_this_set"] = {c: {"near_share": allg[c]["near_share"], "rho_geo_near_share": allg["rho_geo"]["near_share"],
                                      "difference": allg[c]["near_share_minus_rho_geo"]["difference"],
                                      "lowers_by_more_than_0.02": bool(allg[c]["near_share_minus_rho_geo"]["difference"] < -0.02)}
                                  for c in ["PE"] + ["PN_%g" % c for c in H.C_N_LIST]}

    # ---- can the set inform ranking? ----
    c0m = (ins["code"] == 0).to_numpy()
    lr = np.log10(ins["rho50"].to_numpy(float))
    samp = ins["sampling_sd_log10_rho50"].to_numpy(float)
    ha, hb = ins["rho50_k_0_15"].to_numpy(float), ins["rho50_k_16_31"].to_numpy(float)
    okh = c0m & (ins["code_k_0_15"] == 0).to_numpy() & (ins["code_k_16_31"] == 0).to_numpy()
    dh = np.log10(ha[okh] / hb[okh])
    sd_total = float(np.std(lr[c0m], ddof=1))
    sd_samp_boot = float(np.sqrt(np.nanmean(samp[c0m] ** 2)))
    sd_samp_half = float(np.sqrt(np.mean(dh ** 2)) / 2.0)          # sd of a 32-neighbour radius from two 16-neighbour halves
    sd_samp = max(sd_samp_boot, sd_samp_half)
    p16, p50, p84 = np.percentile(lr[c0m], [16, 50, 84])
    rng = np.random.default_rng([20270102, 11])
    shuf = []
    for _ in range(2000):
        perm = rng.permutation(len(ins))
        n_, k_ = st.near_counts(pred["rho_geo"][perm])
        shuf.append(k_ / n_)
    rank = {"sd_log10_rho50": sd_total, "range_16_84_log10_rho50": float(p84 - p16), "median_rho50": float(10 ** p50),
            "min_rho50": float(ins["rho50"][c0m].min()), "max_rho50": float(ins["rho50"][c0m].max()),
            "sampling_sd_log10_rho50_resampled_neighbours_rms": sd_samp_boot,
            "sampling_sd_log10_rho50_from_two_halves_of_16": sd_samp_half,
            "rms_difference_of_the_two_halves_log10": float(np.sqrt(np.mean(dh ** 2))), "orbits_in_the_half_comparison": int(okh.sum()),
            "share_of_variance_of_log10_rho50_that_is_not_sampling_error": float(1.0 - sd_samp ** 2 / sd_total ** 2),
            "spread_over_sampling_error": float(sd_total / sd_samp),
            "rank_corr_rho50_with_X": S.spearman(X[c0m], ins["rho50"][c0m]),
            "rank_corr_rho50_with_X_draws_only": S.spearman(X[c0m & draws], ins["rho50"][c0m & draws]),
            "partial_rank_corr_with_rho50_after_removing_X": {c: S.partial_spearman(pred[c][c0m], ins["rho50"][c0m], X[c0m])
                                                              for c in CANDS + READINGS},
            "rank_corr_inside_bands": {}, "sd_log10_rho50_inside_bands": {},
            "rho_geo_shuffled_among_orbits_near_share": {"mean": float(np.mean(shuf)), "p2.5": float(np.percentile(shuf, 2.5)),
                                                           "p97.5": float(np.percentile(shuf, 97.5))}}
    for lo, hi in H.X_BANDS:
        m = groups["X from %g to %g" % (lo, hi)] & c0m
        if m.sum() > 2:
            rank["rank_corr_inside_bands"]["%g to %g" % (lo, hi)] = {c: S.spearman(pred[c][m], ins["rho50"][m]) for c in CANDS}
            rank["sd_log10_rho50_inside_bands"]["%g to %g" % (lo, hi)] = float(np.std(lr[m], ddof=1))
    out["ranking"] = rank

    # ---- trend of x with X ----
    trend = {}
    lx = np.log10(X)
    for c in CANDS:
        x = st.x(pred[c])
        ok = ~np.isnan(x)
        A = np.column_stack([np.ones(ok.sum()), lx[ok]])
        coef = np.linalg.lstsq(A, x[ok], rcond=None)[0]
        rng = np.random.default_rng([20270102, 13])
        idx = np.nonzero(ok)[0]
        bs = []
        for _ in range(2000):
            pick = idx[rng.integers(0, len(idx), len(idx))]
            bs.append(np.linalg.lstsq(np.column_stack([np.ones(len(pick)), lx[pick]]), x[pick], rcond=None)[0][1])
        resid = x[ok] - A @ coef
        trend[c] = {"rank_corr_x_with_X": S.spearman(X[ok], x[ok]), "slope_of_x_per_decade_of_X": float(coef[1]),
                    "slope_95": [float(v) for v in np.percentile(bs, [2.5, 97.5])], "intercept_at_X_1": float(coef[0]),
                    "sd_x": float(np.std(x[ok], ddof=1)), "sd_x_after_the_line": float(np.std(resid, ddof=2)),
                    "median_x_by_band": {"%g to %g" % b: (float(np.nanmedian(x[groups["X from %g to %g" % b]]))
                                                         if groups["X from %g to %g" % b].sum() else None) for b in H.X_BANDS}}
    out["trend_with_X"] = trend

    # ---- linearly unstable orbits: the rule says 'not regular' at every rung ----
    un = ot[ot["group"] == "linearly_unstable"]
    urows, right, total = [], 0, 0
    for _, o in un.iterrows():
        c = sc[sc["id"] == o["id"]]
        wrong = c[c["share"] >= 0.5]
        right += int((c["share"] < 0.5).sum())
        total += len(c)
        urows.append({"id": o["id"], "origin": o["origin"], "X": float(o["X"]), "q_in": float(o["q_in"]), "q_out": float(o["q_out"]),
                      "mu": float(o["mu"]), "max_share": float(c["share"].max()), "rung_of_max_share": float(c["rho"][c["share"].idxmax()]),
                      "rungs_with_share_at_least_half": [float(v) for v in wrong["rho"]],
                      "share_by_rung": [float(v) for v in c["share"]]})
    out["linearly_unstable"] = {"orbits": urows, "pairs_right": right, "pairs": total}
    oos = ot[ot["group"] == "linearly_stable_out_of_scope"]
    out["linearly_stable_out_of_scope"] = [{"id": o["id"], "X": float(o["X"]), "twist_status": o["twist_status"], "rho50": float(o["rho50"]),
                                            "code": int(o["code"])} for _, o in oos.iterrows()]
    out["ladder"] = {"rho50_inside": int((ins["code"] == 0).sum()), "below": int((ins["code"] == -1).sum()),
                     "above": int((ins["code"] == 1).sum()),
                     "share_at_top_rung_above_0.1": int((ins["share_at_top_rung"] > 0.1).sum()),
                     "median_level_shift_at_rung_nearest_rho50": float(ins["level_shift_median_at_rung_nearest_rho50"].median()),
                     "orbits_with_level_shift_above_0.1_at_rung_nearest_rho50": int((ins["level_shift_median_at_rung_nearest_rho50"] > 0.1).sum()),
                     "near_regular_not_near": int(ins["near_regular_not_near"].sum()), "near_neighbours": int(ins["near_neighbours"].sum())}
    H.write_json(H.OUT / "scores.json", out)

    # ---------------------------------------------------------------- scores.md
    Lm = ["# Experiment 116: scores of the candidate radii on the development set of the retrograde hierarchical family hier114", "",
          "**" + H.BANNER + "** Written by `experiments/116_hier_dev/h06_score.py`. No number was tuned on this set: every radius comes "
          "from `dev_predictions.json` (SHA-256 `%s`, %s, before the neighbour runs of the 48 + 6 draws of this experiment). "
          "The 5 linearly stable pilot orbits of experiment 114 had been measured before (16 neighbours per rung)." % (rec[0], " ".join(rec[2:])), "",
          "Terms. *Linearly stable*: verdict \"stable\" of labeller A. *rho_50*: the distance at which the share of regular-and-near "
          "neighbours (label v2, 2,000 periods, 32 neighbours per rung) falls through 1/2, interpolated in log rho. "
          "*x* = log10(measured rho_50 / predicted radius); x < 0: the prediction is too generous, x > 0: too strict. "
          "*Half width*: half of the 16 % to 84 % range of x. *Near pair*: an (orbit, rung) pair with the rung within half a decade "
          "of the measured rho_50; the rule is right for it when [rung <= predicted radius] equals [share at the rung >= 1/2]. "
          "*Within a factor 2*: |x| <= log10 2. *Rank correlation*: Spearman's, predicted against measured radius. "
          "*X*: nominal period ratio of the member (outer over inner revolution time of the two-circle starting guess). "
          "*rho_geo, rho_S2, rho_cov x 0.637*: `results/106_refine_judge/frozen_candidates.md`. "
          "*PE* = min(rho_geo, 1.41 / E_perp), E_perp the first-order excursion of the shape per unit displacement "
          "(`experiments/115_lagrange_verify/capped_radius.py`). *PN* = min(rho_geo, c_N x N3), N3 = 1 / sqrt(h3_max x kappa_exact): "
          "the distance at which the cubic part of the change of variables of the normal form equals the linear part. "
          "*A cap binds* on an orbit when it gives a radius strictly below rho_geo.", ""]
    for gname, g in out["groups"].items():
        if not g["orbits"]:
            Lm += ["## %s: no orbit" % gname, ""]
            continue
        Lm += ["## %s (%d orbits)" % (gname, g["orbits"]), "",
               "| candidate | scored | median x | 16 % | 84 % | half width | near pairs right | within a factor 2 | rank correlation | cap binds on | near-pair share minus that of rho_geo (95 % interval, orbits resampled) |",
               "|---|---|---|---|---|---|---|---|---|---|---|"]
        for c in CANDS + READINGS + ["C0", "C0_fitted_on_all_in_scope"]:
            s = g["candidates"][c]
            nm = NAMES.get(c, c)
            if c == "C0":
                nm = "one radius for every orbit, refitted on these orbits (%.4g)" % s["radius"]
            if c == "C0_fitted_on_all_in_scope":
                nm = "one radius, refitted on all in-scope orbits (%.4g)" % s["radius"]
            d = s.get("near_share_minus_rho_geo")
            Lm.append("| %s | %d | %s | %s | %s | %s | %d of %d (%.3f) | %s | %s | %s | %s |" % (
                nm, s["scored"], fmt(s.get("median_x")), fmt(s.get("p16")), fmt(s.get("p84")), fmt(s.get("half_width"), "%.2f"),
                s["near_right"], s["near_pairs"], s["near_share"],
                "-" if "within_factor_2" not in s else "%d of %d (%.2f)" % (s["within_factor_2"], s["scored"], s["share_within_factor_2"]),
                fmt(s.get("rank_corr")), s["cap_binds_on"] if "cap_binds_on" in s else "-",
                "-" if not d else "%+.3f (%+.3f to %+.3f)" % (d["difference"], d["lo"], d["hi"])))
        Lm.append("")
    cp = out["caps"]
    Lm += ["## Where the two caps stand on this set", "",
           "- Largest rho_geo x E_perp / 1.41 over the %d in-scope orbits: **%.3f** (orbit `%s`, X = %.2f). PE binds on %d orbits (%s). "
           "It would bind on no orbit for a constant above %.3f." % (
               len(ins), cp["largest_rho_geo_times_E_perp_over_1p41"]["value"], cp["largest_rho_geo_times_E_perp_over_1p41"]["orbit"],
               cp["largest_rho_geo_times_E_perp_over_1p41"]["X"], cp["PE_binds_on"],
               ", ".join("`%s`" % o for o in cp["PE_binds_ids"]) or "none", cp["C_E_below_which_PE_binds_on_some_orbit"]),
           "- Largest rho_geo / N3: **%.3f** (orbit `%s`, X = %.2f). PN binds on %s orbits for c_N = %s; it binds on some orbit only for "
           "c_N below %.3f." % (
               cp["largest_rho_geo_over_N3"]["value"], cp["largest_rho_geo_over_N3"]["orbit"], cp["largest_rho_geo_over_N3"]["X"],
               " / ".join(str(cp["PN_binds_on"]["%g" % c]) for c in H.C_N_LIST), " / ".join("%g" % c for c in H.C_N_LIST),
               cp["c_N_below_which_PN_binds_on_some_orbit"]),
           "- Quantiles (16 %%, 50 %%, 84 %%, largest) of rho_geo x E_perp / 1.41: %s; of rho_geo / N3: %s." % (
               ", ".join("%.3f" % v for v in cp["quantiles_of_rho_geo_times_E_perp_over_1p41"]),
               ", ".join("%.3f" % v for v in cp["quantiles_of_rho_geo_over_N3"])), "",
           "| band of X | orbits | median rho_50 | median rho_geo | median E_perp | largest rho_geo x E_perp / 1.41 | median N3 | largest rho_geo / N3 |",
           "|---|---|---|---|---|---|---|---|"]
    for b, v in cp["by_band"].items():
        Lm.append("| %s | %d | %.3g | %.3g | %.2f | %.3f | %.3f | %.3f |" % (
            b, v["orbits"], v["median_rho50"], v["median_rho_geo"], v["median_E_perp"], v["largest_rho_geo_times_E_perp_over_1p41"],
            v["median_N3"], v["largest_rho_geo_over_N3"]))
    Lm += ["", "Rule 3(a) of `LOGBOOK.md` entry 16 on this set (a cap is set aside if it lowers the share of near pairs right by more "
           "than 0.02 against rho_geo unchanged):", "", "| cap | near pairs right | rho_geo | difference | lowers by more than 0.02 |", "|---|---|---|---|---|"]
    for c, v in out["rule_3a_on_this_set"].items():
        Lm.append("| %s | %.3f | %.3f | %+.3f | %s |" % (NAMES[c], v["near_share"], v["rho_geo_near_share"], v["difference"],
                                                        "yes" if v["lowers_by_more_than_0.02"] else "no"))
    Lm += ["", "## Trend of x with the period ratio X", "",
           "| candidate | rank correlation of x with X | slope of x per decade of X (95 % interval, orbits resampled) | x at X = 1 from the line | sd of x | sd of x about the line | median x by band: "
           + " / ".join("%g to %g" % b for b in H.X_BANDS) + " |", "|---|---|---|---|---|---|---|"]
    for c in CANDS:
        t = trend[c]
        Lm.append("| %s | %s | %+.2f (%+.2f to %+.2f) | %+.2f | %.2f | %.2f | %s |" % (
            NAMES[c], fmt(t["rank_corr_x_with_X"]), t["slope_of_x_per_decade_of_X"], t["slope_95"][0], t["slope_95"][1],
            t["intercept_at_X_1"], t["sd_x"], t["sd_x_after_the_line"],
            " / ".join(fmt(t["median_x_by_band"]["%g to %g" % b]) for b in H.X_BANDS)))
    Lm += ["", "## Can this set inform ranking?", "",
           "- Measured radii of the %d in-scope orbits with rho_50 inside the ladder: %.3g to %.3g, median %.3g; standard deviation of "
           "log10 rho_50 **%.3f**, 16 %% to 84 %% range %.3f decades." % (
               int(c0m.sum()), rank["min_rho50"], rank["max_rho50"], rank["median_rho50"], sd_total, rank["range_16_84_log10_rho50"]),
           "- Sampling error of one radius (32 neighbours per rung): %.3f decades from resampling the neighbours of each rung (root mean "
           "square over orbits); %.3f from the difference of the two halves of 16 neighbours (root mean square difference %.3f over %d "
           "orbits, divided by 2)." % (sd_samp_boot, sd_samp_half, rank["rms_difference_of_the_two_halves_log10"], rank["orbits_in_the_half_comparison"]),
           "- Spread over sampling error: %.1f; share of the variance of log10 rho_50 that is not sampling error: %.3f." % (
               rank["spread_over_sampling_error"], rank["share_of_variance_of_log10_rho50_that_is_not_sampling_error"]),
           "- Rank correlation of rho_50 with X alone: %s (draws of this experiment only: %s)." % (
               fmt(rank["rank_corr_rho50_with_X"]), fmt(rank["rank_corr_rho50_with_X_draws_only"])),
           "- rho_geo shuffled among the orbits: share of near pairs right %.3f on average (95 %% of shuffles %.3f to %.3f); unshuffled %.3f; "
           "one refitted radius %.3f." % (rank["rho_geo_shuffled_among_orbits_near_share"]["mean"], rank["rho_geo_shuffled_among_orbits_near_share"]["p2.5"],
                                         rank["rho_geo_shuffled_among_orbits_near_share"]["p97.5"], allg["rho_geo"]["near_share"], allg["C0"]["near_share"]),
           "", "| candidate | rank correlation with rho_50 | the same after removing X (partial, on ranks) | inside the bands of X: "
           + " / ".join("%g to %g" % b for b in H.X_BANDS) + " |", "|---|---|---|---|"]
    for c in CANDS:
        Lm.append("| %s | %s | %s | %s |" % (NAMES[c], fmt(allg[c].get("rank_corr")), fmt(rank["partial_rank_corr_with_rho50_after_removing_X"][c]),
                                            " / ".join(fmt((rank["rank_corr_inside_bands"].get("%g to %g" % b) or {}).get(c)) for b in H.X_BANDS)))
    Lm += ["", "Standard deviation of log10 rho_50 inside the bands of X: " + ", ".join(
        "%s: %.3f" % (b, v) for b, v in rank["sd_log10_rho50_inside_bands"].items()) + ".", "",
           "## Linearly unstable orbits (the rule says \"not regular\" at every rung)", "",
           "| orbit | origin | X | q_in | q_out | mu (largest multiplier modulus) | largest share of regular-and-near neighbours at any rung | at rung | rungs with a share of at least 1/2 |",
           "|---|---|---|---|---|---|---|---|---|"]
    for u in urows:
        Lm.append("| `%s` | %s | %.3f | %.3f | %.3f | %.5f | %.3f | %.3g | %s |" % (
            u["id"], u["origin"], u["X"], u["q_in"], u["q_out"], u["mu"], u["max_share"], u["rung_of_max_share"],
            ", ".join("%.3g" % v for v in u["rungs_with_share_at_least_half"]) or "none"))
    Lm += ["", "The rule is right for %d of %d (orbit, rung) pairs of the linearly unstable orbits." % (right, total), "",
           "## The ladder on this set", "",
           "- rho_50 inside the ladder for %d of %d in-scope orbits (below: %d, above: %d). Share above 0.1 at the top rung (rho = 1): %d orbits." % (
               out["ladder"]["rho50_inside"], len(ins), out["ladder"]["below"], out["ladder"]["above"], out["ladder"]["share_at_top_rung_above_0.1"]),
           "- Level shift of the draw (size of the sampler's correction onto the energy and angular-momentum level, divided by rho) at the "
           "rung nearest rho_50: median over orbits %.3f; above 0.1 for %d orbits." % (
               out["ladder"]["median_level_shift_at_rung_nearest_rho50"], out["ladder"]["orbits_with_level_shift_above_0.1_at_rung_nearest_rho50"]),
           "- \"Regular but not near\" among the neighbours of the near rungs: %d of %d." % (
               out["ladder"]["near_regular_not_near"], out["ladder"]["near_neighbours"]), ""]
    (H.OUT / "scores.md").write_text("\n".join(Lm) + "\n")
    print("in scope %d; rho_50 inside the ladder %d" % (len(ins), int(c0m.sum())))
    print("%-36s %8s %8s %12s %10s %8s %6s" % ("candidate (all in-scope orbits)", "median x", "half w.", "near right", "factor 2", "rank c.", "binds"))
    for c in CANDS + ["C0"]:
        s = allg[c]
        print("%-36s %8s %8s %5d/%-4d %.3f %7s %8s %6s" % (
            NAMES[c][:36], fmt(s.get("median_x")), fmt(s.get("half_width"), "%.2f"), s["near_right"], s["near_pairs"], s["near_share"],
            "-" if "within_factor_2" not in s else "%d" % s["within_factor_2"], fmt(s.get("rank_corr")), s.get("cap_binds_on", "-")))
    print("median x of rho_geo by band:", trend["rho_geo"]["median_x_by_band"])
    print("largest rho_geo x E_perp / 1.41: %.3f; largest rho_geo / N3: %.3f" % (
        cp["largest_rho_geo_times_E_perp_over_1p41"]["value"], cp["largest_rho_geo_over_N3"]["value"]))
    print("sd of log10 rho_50 %.3f; sampling sd %.3f (resampled), %.3f (halves)" % (sd_total, sd_samp_boot, sd_samp_half))


if __name__ == "__main__":
    main()
