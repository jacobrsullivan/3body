"""Experiment 116, step 7: diagnosis of the misfit of rho_geo along the period ratio X.

DEVELOPMENT PHASE, exploratory. Run only because rho_geo misses on this set (scores.md: a trend
of x with X). It follows the list of experiment 113 and proposes NO new tuned number. Everything
here is read from the stored tables of h05_tables.py, the hashed predictions and the 8,000-period
check; no neighbour is run and nothing is integrated.

  (1) what ends the lost neighbours on the rungs near rho_50, by band of X
  (2) horizon: rho_50 at 1,000 against 2,000 periods (all orbits) and at 8,000 against 2,000 (8 orbits)
  (3) size of the neglected normal-form terms at the predicted and at the measured radius
  (4) beats of the two nearly equal stability angles within the horizon
  (5) the level shift of the sampler at the measured and at the predicted radius
  (6) how far the predicted radius extrapolates the linear change of the stability angles
  (7) quantities of the orbit against which the measured radius is nearly constant

Run from the campaign folder after h06_score.py (one process, about 10 seconds):
    .env/bin/python -B experiments/116_hier_dev/h07_diagnose.py
Writes results/116_hier_dev/diagnosis.json and diagnosis.md.
"""
from __future__ import annotations

import json
import math

import pandas as pd

import h_lib as H
import h_score as S
from h_lib import np

F_ORDER = {1: 0.25, 2: 0.25, 3: 0.5, 4: 1.0}          # the line fractions of rho_geo (frozen_candidates.md), read only


def auc(score_lost, score_reg):
    """Area under the ROC curve: probability that a lost neighbour has the larger score."""
    a, b = np.asarray(score_lost, float), np.asarray(score_reg, float)
    if not len(a) or not len(b):
        return math.nan
    r = S.ranks(np.concatenate([a, b]))
    return float((r[:len(a)].sum() - len(a) * (len(a) - 1) / 2.0) / (len(a) * len(b)))


def q3(v):
    v = np.asarray(v, float)
    v = v[np.isfinite(v)]
    return [float(x) for x in np.percentile(v, [16, 50, 84])] if len(v) else [math.nan] * 3


def main():
    print(H.BANNER, flush=True)
    ot = pd.read_csv(H.OUT / "dev_orbit_table.csv")
    nt = pd.read_parquet(H.OUT / "dev_neighbour_table.parquet")
    pred = {o["id"]: o for o in json.loads((H.OUT / "dev_predictions.json").read_text())["orbits"]}
    hz = json.loads((H.OUT / "dev_horizon.json").read_text())
    ins = ot[(ot["group"] == "in_scope") & (ot["code"] == 0)].reset_index(drop=True)
    ins = ins.copy()
    ins["rho_geo_main_line_order"] = ins["rho_geo_main_line_order"].astype(int)
    X, x = ins["X"].to_numpy(float), ins["x_rho_geo"].to_numpy(float)
    bands = ["%g to %g" % b for b in H.X_BANDS]
    out = {"status": H.BANNER, "orbits": int(len(ins))}

    # the line that gives rho_geo its value: how far the linear change of the angles is extrapolated
    shift, rel_shift, order, dline = [], [], [], []
    for oid in ins["id"]:
        o = pred[oid]
        lines = o["prediction"]["lines_reached_by_the_first_half_of_the_rays"]
        k, v = next(iter(lines.items()))
        s = F_ORDER[int(v["order"])] * abs(float(v["d"]))
        shift.append(s)
        rel_shift.append(s / min(o["omega"]))
        order.append(int(v["order"]))
        dline.append(abs(float(v["d"])))
    ins["assumed_shift"], ins["assumed_shift_over_slower_angle"] = shift, rel_shift
    ins["main_line_distance"] = dline
    ins["rho_tw_ratio"] = ins["rho50"] / ins["rho_tw"]

    # ---- (1) what ends the lost neighbours near rho_50
    near = []
    for _, o in ins.iterrows():
        t = nt[(nt["orbit"] == o["id"]) & (np.abs(np.log10(nt["rho"] / o["rho50"])) <= 0.5 + 1e-12)]
        near.append(t.assign(X_band=o["X_band"], rho50=o["rho50"], rho_geo=o["rho_geo"]))
    near = pd.concat(near, ignore_index=True)
    lost = near[near["label_2000"] != "regular_near"]
    ends = {}
    for b in bands + ["all"]:
        nb_ = near if b == "all" else near[near["X_band"] == b]
        lb = nb_[nb_["label_2000"] != "regular_near"]
        if not len(nb_):
            continue
        cl = lb[lb["label_2000"] == "close"]
        te = lb[lb["label_2000"].isin(["close", "escape", "steplimit"])]["t_end_periods"]
        ends[b] = {"near_neighbours": int(len(nb_)), "lost": int(len(lb)),
                   "close": int(len(cl)), "close_inner_pair": int((cl["event_pair"] == 2).sum()),
                   "close_outer_with_heavier_inner": int((cl["event_pair"] == 0).sum()),
                   "close_outer_with_lighter_inner": int((cl["event_pair"] == 1).sum()),
                   "escape": int((lb["label_2000"] == "escape").sum()), "chaotic": int((lb["label_2000"] == "chaotic").sum()),
                   "regular_not_near": int((lb["label_2000"] == "regular_not_near").sum()),
                   "unreliable_or_steplimit_or_fail": int(lb["label_2000"].isin(["unreliable", "steplimit", "fail"]).sum()),
                   "end_time_periods_16_50_84": q3(te), "ended_within_10_periods": int((te < 10).sum()),
                   "ended_within_100_periods": int((te < 100).sum()), "ended_before_the_horizon": int(len(te))}
    out["how_lost_neighbours_end"] = ends
    # between the measured and the predicted radius (where rho_geo says 'regular' and the neighbours are lost)
    gap = nt.merge(ins[["id", "rho50", "rho_geo", "X_band"]], left_on="orbit", right_on="id")
    gap = gap[(gap["rho"] > gap["rho50"]) & (gap["rho"] <= gap["rho_geo"])]
    out["between_measured_and_predicted_radius"] = {}
    for b in bands:
        g = gap[gap["X_band"] == b]
        if len(g):
            te = g[g["label_2000"].isin(["close", "escape", "steplimit"])]["t_end_periods"]
            out["between_measured_and_predicted_radius"][b] = {
                "neighbours": int(len(g)), "labels": {k: int(v) for k, v in g["label_2000"].value_counts().items()},
                "end_time_periods_16_50_84": q3(te), "orbits": int(g["orbit"].nunique())}

    # ---- (2) horizon
    r12 = np.log10(ins["rho50"] / ins["rho50_1000"])[(ins["code_1000"] == 0).to_numpy()]
    out["horizon"] = {"log10_rho50_2000_over_1000": {"n": int(len(r12)), "median": float(np.median(r12)), "16_50_84": q3(r12),
                                                     "min": float(r12.min()), "max": float(r12.max()),
                                                     "rank_corr_with_X": S.spearman(X[(ins["code_1000"] == 0).to_numpy()], r12)},
                      "check_8000": {"orbits": [{k: o.get(k) for k in ("id", "X", "beats_of_the_two_angles_in_2000_periods",
                                                                         "rho50_2000", "rho50_4000", "rho50_8000",
                                                                         "log10_rho50_4000_over_2000", "log10_rho50_8000_over_2000",
                                                                         "neighbours_regular_near_at_2000",
                                                                         "neighbours_regular_near_at_2000_lost_by_8000",
                                                                         "labels_at_8000_of_those_lost_between_2000_and_8000")}
                                                    for o in hz["orbits"]],
                                     "summary": hz["log10_rho50_8000_over_2000"],
                                     "labels_at_2000_reproduced": hz["labels_at_2000_equal_to_the_2000_period_runs"]}}
    xs = {o["id"]: float(ins[ins["id"] == o["id"]]["x_rho_geo"].iloc[0]) for o in hz["orbits"] if (ins["id"] == o["id"]).any()}
    for o in out["horizon"]["check_8000"]["orbits"]:
        o["x_rho_geo_at_2000"] = xs.get(o["id"])
        o["x_rho_geo_at_8000"] = (xs[o["id"]] + o["log10_rho50_8000_over_2000"]
                                  if o["id"] in xs and o["log10_rho50_8000_over_2000"] is not None else None)

    # ---- (3) to (7): per band and rank correlations with x
    cols = {"eps2_at_rho_geo": "eps2 at rho_geo", "eps3_at_rho_geo": "eps3 at rho_geo", "eps2_at_rho50": "eps2 at rho_50",
            "eps3_at_rho50": "eps3 at rho_50", "beats_of_the_two_angles": "beats of the two angles in 2,000 periods",
            "turns_of_slower_angle": "turns of the slower angle in 2,000 periods",
            "level_shift_median_at_rung_nearest_rho50": "level shift at the rung nearest rho_50",
            "level_shift_median_at_0p1": "level shift at rho = 0.1", "level_shift_median_at_0p316": "level shift at rho = 0.316",
            "assumed_shift": "change of the angle that rho_geo assumes (fraction x distance of its main line), turns",
            "assumed_shift_over_slower_angle": "the same, divided by the slower angle",
            "rho50_times_E_perp": "rho_50 x E_perp", "rho50_over_N3": "rho_50 / N3", "rho_tw_ratio": "rho_50 / rho_tw",
            "rho50": "rho_50", "rho_geo": "rho_geo", "E_perp": "E_perp", "N3": "N3", "kappa_exact": "kappa_exact", "h3_max": "h3_max"}
    table = {}
    for c, nm in cols.items():
        v = ins[c].to_numpy(float)
        row = {"name": nm, "rank_corr_with_x_rho_geo": S.spearman(v, x), "rank_corr_with_X": S.spearman(v, X),
               "partial_rank_corr_with_x_after_removing_X": S.partial_spearman(v, x, X),
               "sd_log10": float(np.std(np.log10(v[v > 0]), ddof=1)), "by_band": {}}
        for b in bands:
            m = (ins["X_band"] == b).to_numpy()
            if m.sum():
                row["by_band"][b] = {"n": int(m.sum()), "16_50_84": q3(v[m])}
        table[c] = row
    out["quantities"] = table
    out["x_rho_geo_by_band"] = {b: {"n": int((ins["X_band"] == b).sum()), "16_50_84": q3(x[(ins["X_band"] == b).to_numpy()])} for b in bands}
    out["main_line_order_by_band"] = {b: {str(k): int(v) for k, v in ins[ins["X_band"] == b]["rho_geo_main_line_order"].value_counts().sort_index().items()}
                                      for b in bands}
    out["x_by_main_line_order"] = {str(k): {"n": int((ins["rho_geo_main_line_order"] == k).sum()),
                                            "16_50_84": q3(x[(ins["rho_geo_main_line_order"] == k).to_numpy()])}
                                   for k in sorted(ins["rho_geo_main_line_order"].unique())}
    by_line = {}
    for ln, g in ins.groupby("rho_geo_main_line"):
        by_line[str(ln)] = {"order": int(g["rho_geo_main_line_order"].iloc[0]), "n": int(len(g)), "X_range": [float(g["X"].min()), float(g["X"].max())],
                            "x_16_50_84": q3(g["x_rho_geo"]), "distance_of_the_line_16_50_84": q3(g["main_line_distance"]),
                            "assumed_shift_over_slower_angle_16_50_84": q3(g["assumed_shift_over_slower_angle"]),
                            "x_with_no_fraction_16_50_84": q3(np.log10(g["rho50"] / g["rho_geo_no_fraction"]))}
    out["x_by_main_line"] = dict(sorted(by_line.items(), key=lambda kv: kv[1]["X_range"][0]))
    # the level shift inside one rung: does it tell lost from regular neighbours?
    aucs = []
    for _, o in ins.iterrows():
        t = nt[nt["orbit"] == o["id"]]
        j = int(np.argmin([abs(math.log(r / o["rho50"])) for r in H.LADDER]))
        t = t[t["rho_index"] == j]
        a = auc(t[t["label_2000"] != "regular_near"]["level_shift"], t[t["label_2000"] == "regular_near"]["level_shift"])
        if math.isfinite(a) and min((t["label_2000"] != "regular_near").sum(), (t["label_2000"] == "regular_near").sum()) >= 4:
            aucs.append(a)
    out["level_shift_inside_the_rung_nearest_rho50"] = {"orbits": len(aucs), "auc_16_50_84": q3(aucs)}
    lo_ls = (ins["level_shift_median_at_rung_nearest_rho50"] <= 0.05).to_numpy()
    out["x_rho_geo_where_level_shift_at_most_0.05"] = {"n": int(lo_ls.sum()), "16_50_84": q3(x[lo_ls])}
    out["x_rho_geo_where_level_shift_above_0.05"] = {"n": int((~lo_ls).sum()), "16_50_84": q3(x[~lo_ls])}
    # how well would one line in log X describe log10 rho_50 and x (no number is proposed; a description)
    lx = np.log10(X)
    for nm, y in (("log10_rho50", np.log10(ins["rho50"].to_numpy(float))), ("x_rho_geo", x)):
        A = np.column_stack([np.ones(len(lx)), lx])
        coef = np.linalg.lstsq(A, y, rcond=None)[0]
        out["line_in_log10_X_" + nm] = {"intercept": float(coef[0]), "slope": float(coef[1]), "sd": float(np.std(y, ddof=1)),
                                        "sd_about_the_line": float(np.std(y - A @ coef, ddof=2))}
    hi = (X >= 4.0)
    out["band_4_to_8"] = {"n": int(hi.sum()), "rho50_16_50_84": q3(ins["rho50"][hi]), "rho_geo_16_50_84": q3(ins["rho_geo"][hi]),
                          "sd_log10_rho50": float(np.std(np.log10(ins["rho50"][hi]), ddof=1)) if hi.sum() > 1 else None,
                          "sd_log10_rho_geo": float(np.std(np.log10(ins["rho_geo"][hi]), ddof=1)) if hi.sum() > 1 else None}
    H.write_json(H.OUT / "diagnosis.json", out)

    # ---------------------------------------------------------------- diagnosis.md
    def f3(v, f="%.3g"):
        return " / ".join("-" if not math.isfinite(a) else f % a for a in v)

    Lm = ["# Experiment 116: why rho_geo misses along the period ratio X (diagnosis)", "",
          "**" + H.BANNER + "** Exploratory. Written by `experiments/116_hier_dev/h07_diagnose.py` from `dev_orbit_table.csv`, "
          "`dev_neighbour_table.parquet`, `dev_predictions.json` and `dev_horizon.json`. No number is tuned or proposed here. "
          "Orbits: the %d in-scope orbits with rho_50 inside the ladder. x = log10(measured rho_50 / rho_geo); x < 0: rho_geo is too "
          "generous. Cells with three numbers are the 16 %%, 50 %% and 84 %% points. X: nominal period ratio." % len(ins), "",
          "## x of rho_geo by band of X", "", "| band of X | orbits | x: 16 % / 50 % / 84 % | order of the line that gives rho_geo its value (order: orbits) |", "|---|---|---|---|"]
    for b in bands:
        v = out["x_rho_geo_by_band"][b]
        Lm.append("| %s | %d | %s | %s |" % (b, v["n"], f3(v["16_50_84"], "%+.2f"),
                                            ", ".join("%s: %d" % kv for kv in out["main_line_order_by_band"][b].items())))
    Lm += ["", "x by the order of that line: " + "; ".join("order %s: %s (%d orbits)" % (k, f3(v["16_50_84"], "%+.2f"), v["n"])
                                                         for k, v in out["x_by_main_line_order"].items()) + ".", "",
           "By the line that stops most of the first half of the rays of rho_geo (k1, k2, n: the line k1 omega_1 + k2 omega_2 = n). "
           "\"No fraction\": the reading of rho_geo in which a ray counts only when it reaches the line itself (f = 1 for every order).", "",
           "| line | order | orbits | X from / to | x of rho_geo: 16 % / 50 % / 84 % | x with no fraction | distance of the line from the orbit, turns | change of the angle assumed, over the slower angle |",
           "|---|---|---|---|---|---|---|---|"]
    for ln, v in out["x_by_main_line"].items():
        Lm.append("| %s | %d | %d | %.2f / %.2f | %s | %s | %s | %s |" % (
            ln, v["order"], v["n"], v["X_range"][0], v["X_range"][1], f3(v["x_16_50_84"], "%+.2f"), f3(v["x_with_no_fraction_16_50_84"], "%+.2f"),
            f3(v["distance_of_the_line_16_50_84"]), f3(v["assumed_shift_over_slower_angle_16_50_84"])))
    Lm += ["",
           "Lines in log10 X, as a description: log10 rho_50 = %.2f %+.2f log10 X (sd %.2f, about the line %.2f); "
           "x = %+.2f %+.2f log10 X (sd %.2f, about the line %.2f)." % (
               out["line_in_log10_X_log10_rho50"]["intercept"], out["line_in_log10_X_log10_rho50"]["slope"],
               out["line_in_log10_X_log10_rho50"]["sd"], out["line_in_log10_X_log10_rho50"]["sd_about_the_line"],
               out["line_in_log10_X_x_rho_geo"]["intercept"], out["line_in_log10_X_x_rho_geo"]["slope"],
               out["line_in_log10_X_x_rho_geo"]["sd"], out["line_in_log10_X_x_rho_geo"]["sd_about_the_line"]), "",
           "## (1) What ends the lost neighbours on the rungs within half a decade of rho_50", "",
           "| band of X | neighbours | lost | close approach: inner pair | outer body with the heavier / lighter inner body | escape | chaotic by MEGNO | regular, not near | other | end time of those that end early, periods: 16 % / 50 % / 84 % | ended within 10 / 100 periods |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]
    for b, v in ends.items():
        Lm.append("| %s | %d | %d | %d | %d / %d | %d | %d | %d | %d | %s | %d / %d of %d |" % (
            b, v["near_neighbours"], v["lost"], v["close_inner_pair"], v["close_outer_with_heavier_inner"], v["close_outer_with_lighter_inner"],
            v["escape"], v["chaotic"], v["regular_not_near"], v["unreliable_or_steplimit_or_fail"], f3(v["end_time_periods_16_50_84"]),
            v["ended_within_10_periods"], v["ended_within_100_periods"], v["ended_before_the_horizon"]))
    Lm += ["", "Neighbours on rungs above the measured rho_50 and at or below rho_geo (rho_geo says \"regular\" there):", "",
           "| band of X | orbits with such rungs | neighbours | labels | end time of those that end early, periods: 16 % / 50 % / 84 % |", "|---|---|---|---|---|"]
    for b, v in out["between_measured_and_predicted_radius"].items():
        Lm.append("| %s | %d | %d | %s | %s |" % (b, v["orbits"], v["neighbours"], ", ".join("%s %d" % kv for kv in v["labels"].items()),
                                                 f3(v["end_time_periods_16_50_84"])))
    h = out["horizon"]
    Lm += ["", "## (2) Horizon", "",
           "- rho_50 at 2,000 against 1,000 periods, %d orbits: log10 ratio median %+.3f, 16 %% to 84 %% %+.3f to %+.3f, smallest %+.3f, largest %+.3f; "
           "rank correlation with X %s." % (h["log10_rho50_2000_over_1000"]["n"], h["log10_rho50_2000_over_1000"]["median"],
                                           h["log10_rho50_2000_over_1000"]["16_50_84"][0], h["log10_rho50_2000_over_1000"]["16_50_84"][2],
                                           h["log10_rho50_2000_over_1000"]["min"], h["log10_rho50_2000_over_1000"]["max"],
                                           "%+.2f" % h["log10_rho50_2000_over_1000"]["rank_corr_with_X"]),
           "- The same neighbours of 8 orbits followed for 8,000 periods (`dev_horizon.json`; labels at 2,000 periods reproduce the "
           "2,000-period runs for %d of %d):" % tuple(h["check_8000"]["labels_at_2000_reproduced"]), "",
           "| orbit | X | beats of the two angles in 2,000 periods | rho_50 at 2,000 / 4,000 / 8,000 periods | log10(8,000 / 2,000) | regular and near at 2,000, lost by 8,000 | x of rho_geo at 2,000 -> at 8,000 |",
           "|---|---|---|---|---|---|---|"]
    for o in h["check_8000"]["orbits"]:
        Lm.append("| `%s` | %.2f | %.1f | %.4g / %.4g / %.4g | %s | %d of %d | %s -> %s |" % (
            o["id"], o["X"], o["beats_of_the_two_angles_in_2000_periods"], o["rho50_2000"], o["rho50_4000"], o["rho50_8000"],
            "-" if o["log10_rho50_8000_over_2000"] is None else "%+.3f" % o["log10_rho50_8000_over_2000"],
            o["neighbours_regular_near_at_2000_lost_by_8000"], o["neighbours_regular_near_at_2000"],
            "-" if o["x_rho_geo_at_2000"] is None else "%+.2f" % o["x_rho_geo_at_2000"],
            "-" if o["x_rho_geo_at_8000"] is None else "%+.2f" % o["x_rho_geo_at_8000"]))
    Lm += ["", "## (3) to (7) Quantities by band of X, and their rank correlation with x of rho_geo", "",
           "eps2 = h2_max sqrt(kappa_exact) rho and eps3 = h3_max kappa_exact rho^2: sizes, relative to the linear part, of the quadratic "
           "and cubic parts of the change of variables of the normal form at distance rho (eps3 at rho_geo is (rho_geo / N3)^2). "
           "Beats: turns of omega_2 - omega_1 within 2,000 periods. Level shift: size of the sampler's correction onto the energy and "
           "angular-momentum level divided by rho (median of the rung's 32 draws). \"Change of the angle that rho_geo assumes\": for the "
           "line that stops most of the first half of the rays, its fraction (0.25 for orders 1 and 2, 0.5 for order 3, 1 for order 4) "
           "times its distance |n - k . omega|, i.e. how far the linear change of the angles with action is extrapolated. "
           "rho_tw = 1 / sqrt(2 pi kappa_exact max|tau|), the twist-only radius of experiment 106.", "",
           "| quantity | " + " | ".join("X %s" % b for b in bands) + " | rank correlation with x | with X | with x after removing X | sd of log10 |",
           "|---|" + "---|" * (len(bands) + 4)]
    for c, row in table.items():
        Lm.append("| %s | %s | %+.2f | %+.2f | %+.2f | %.2f |" % (
            row["name"], " | ".join(f3(row["by_band"][b]["16_50_84"]) if b in row["by_band"] else "-" for b in bands),
            row["rank_corr_with_x_rho_geo"], row["rank_corr_with_X"], row["partial_rank_corr_with_x_after_removing_X"], row["sd_log10"]))
    a = out["level_shift_inside_the_rung_nearest_rho50"]
    Lm += ["", "- Inside the rung nearest rho_50, does a larger level shift go with being lost? Area under the ROC curve (0.5: no relation) "
           "over %d orbits with at least 4 lost and 4 regular neighbours there: %s." % (a["orbits"], f3(a["auc_16_50_84"], "%.2f")),
           "- x of rho_geo for the %d orbits whose level shift at the rung nearest rho_50 is at most 0.05: %s; for the other %d: %s." % (
               out["x_rho_geo_where_level_shift_at_most_0.05"]["n"], f3(out["x_rho_geo_where_level_shift_at_most_0.05"]["16_50_84"], "%+.2f"),
               out["x_rho_geo_where_level_shift_above_0.05"]["n"], f3(out["x_rho_geo_where_level_shift_above_0.05"]["16_50_84"], "%+.2f")),
           "- Band X from 4 to 8 (%d orbits): rho_50 %s (sd of log10 %.3f); rho_geo %s (sd of log10 %.3f)." % (
               out["band_4_to_8"]["n"], f3(out["band_4_to_8"]["rho50_16_50_84"]), out["band_4_to_8"]["sd_log10_rho50"] or float("nan"),
               f3(out["band_4_to_8"]["rho_geo_16_50_84"]), out["band_4_to_8"]["sd_log10_rho_geo"] or float("nan")), ""]
    # ---- what the data support (every number below is computed above)
    sc_ = json.loads((H.OUT / "scores.json").read_text())
    tr = sc_["trend_with_X"]["rho_geo"]
    allc = sc_["groups"]["all in-scope orbits"]["candidates"]
    xb = out["x_rho_geo_by_band"]
    tb = table
    lo_band, hi_band = bands[0], bands[-1]
    sum4 = ins[ins["rho_geo_main_line"].isin(["2,2,1", "1,3,1"])]
    l021 = ins[(ins["rho_geo_main_line"] == "0,2,1") & (ins["X"] < 1.5)]
    e_hi = ends[hi_band]
    Lm += ["## What the data support", "",
           "1. **Level.** Over the whole set rho_geo does not miss by the bar of the task: median x %+.2f, half width %.2f, %d of %d orbits "
           "within a factor 2 (`scores.md`). **Trend.** x falls with X: %+.2f per decade of X (95 %% interval %+.2f to %+.2f), rank "
           "correlation %+.2f; median x %+.2f for X from 1 to 1.5 and %+.2f for X from 4 to 8. The misfit has three parts." % (
               allc["rho_geo"]["median_x"], allc["rho_geo"]["half_width"], allc["rho_geo"]["within_factor_2"], allc["rho_geo"]["scored"],
               tr["slope_of_x_per_decade_of_X"], tr["slope_95"][0], tr["slope_95"][1], tr["rank_corr_x_with_X"],
               xb[lo_band]["16_50_84"][1], xb[hi_band]["16_50_84"][1]),
           "2. **Too strict close to the line 2 omega_2 = 1 (X below 1.5).** For the %d orbits there whose rho_geo comes from that line "
           "(order 2, distance %.3g to %.3g turns), x is %s; with no line fraction it is %s. The neighbours stay regular out to about the "
           "distance at which the linear change of the angle reaches the line itself, not a quarter of the way." % (
               len(l021), l021["main_line_distance"].min(), l021["main_line_distance"].max(), f3(q3(l021["x_rho_geo"]), "%+.2f"),
               f3(q3(np.log10(l021["rho50"] / l021["rho_geo_no_fraction"])), "%+.2f")),
           "3. **Too strict close to two lines of order 4 that combine both angles with the same sign (X near 3.1).** The %d orbits whose "
           "rho_geo comes from 2 omega_1 + 2 omega_2 = 1 or omega_1 + 3 omega_2 = 1 have x from %+.2f to %+.2f; their measured radii "
           "(%.3g to %.3g) are those of their neighbours in X. The Krein signs of the family are (+1, -1); rho_geo does not use the signs "
           "when it decides which lines count. This is an observation on %d orbits, not a tested rule." % (
               len(sum4), sum4["x_rho_geo"].min(), sum4["x_rho_geo"].max(), sum4["rho50"].min(), sum4["rho50"].max(), len(sum4)),
           "4. **Too generous for X from 4 to 8, by a nearly constant factor.** x is %s over %d orbits (rho_50 %s, rho_geo %s). No line of "
           "order 4 or less is near: rho_geo takes its value from a line at %s turns, and reaching its fraction of that distance means a "
           "change of the stability angle of %s times the slower angle itself. The first-order change of the angles with action is "
           "extrapolated there far beyond a small correction." % (
               f3(xb[hi_band]["16_50_84"], "%+.2f"), xb[hi_band]["n"], f3(out["band_4_to_8"]["rho50_16_50_84"]),
               f3(out["band_4_to_8"]["rho_geo_16_50_84"]),
               f3(q3(ins[ins["X"] >= 4]["main_line_distance"])), f3(tb["assumed_shift_over_slower_angle"]["by_band"][hi_band]["16_50_84"])),
           "5. **Neither cap sees part 4.** For X from 4 to 8 the sizes of the neglected terms at rho_geo are below 1 (eps2 %s, eps3 %s), "
           "E_perp is %s and N3 is %s. PE binds on %d orbits and PN on none for c_N of 3 or more (`scores.md`); neither changes a near pair." % (
               f3(tb["eps2_at_rho_geo"]["by_band"][hi_band]["16_50_84"]), f3(tb["eps3_at_rho_geo"]["by_band"][hi_band]["16_50_84"]),
               f3(tb["E_perp"]["by_band"][hi_band]["16_50_84"]), f3(tb["N3"]["by_band"][hi_band]["16_50_84"]), sc_["caps"]["PE_binds_on"]),
           "6. **Not the horizon.** rho_50 at 8,000 against 2,000 periods changes by %+.3f to %+.3f decades on 8 orbits, by no more for the "
           "orbits with about 10 beats of the two angles than for those with more than 100. **The beats cannot be separated from X** on "
           "this family (rank correlation of the beats with X %+.2f; with x after removing X %+.2f)." % (
               hz["log10_rho50_8000_over_2000"]["most_negative"], hz["log10_rho50_8000_over_2000"]["most_positive"],
               tb["beats_of_the_two_angles"]["rank_corr_with_X"], tb["beats_of_the_two_angles"]["partial_rank_corr_with_x_after_removing_X"]),
           "7. **How the neighbours are lost.** Of %d lost neighbours near rho_50, %d end in a close approach (%d of the inner pair, %d of "
           "the outer body with an inner body), %d escape, %d reach 2,000 periods and are chaotic by MEGNO; those that end early do so "
           "after %s periods. For X from 4 to 8: %d of %d close approaches are of the inner pair." % (
               ends["all"]["lost"], ends["all"]["close"], ends["all"]["close_inner_pair"],
               ends["all"]["close_outer_with_heavier_inner"] + ends["all"]["close_outer_with_lighter_inner"], ends["all"]["escape"],
               ends["all"]["chaotic"], f3(ends["all"]["end_time_periods_16_50_84"]), e_hi["close_inner_pair"], e_hi["close"]),
           "8. **A limit of the measurement in the upper bands.** At the rung nearest rho_50 the level shift of the draw is %s for X from 4 "
           "to 8 (%s for X from 1 to 1.5), and inside that rung the draws with the larger level shift tend to be the ones that are lost (area "
           "under the ROC curve, 16 %% / 50 %% / 84 %% over orbits: %s). At distances of 0.2 the draw is no longer a small isotropic displacement, so part of the measured "
           "radius there may describe the sampler." % (
               f3(tb["level_shift_median_at_rung_nearest_rho50"]["by_band"][hi_band]["16_50_84"]),
               f3(tb["level_shift_median_at_rung_nearest_rho50"]["by_band"][lo_band]["16_50_84"]),
               f3(out["level_shift_inside_the_rung_nearest_rho50"]["auc_16_50_84"], "%.2f")),
           "9. **Readings, not proposals.** The measured radius divided by the twist-only radius rho_tw (no resonance, no tuned number) has "
           "a standard deviation of log10 of %.2f over the set, against %.2f for x of rho_geo and %.2f for log10 rho_50 itself; rho_50 x "
           "E_perp has %.2f and rho_50 / N3 has %.2f. None of these is constant along X (table above)." % (
               tb["rho_tw_ratio"]["sd_log10"], out["line_in_log10_X_x_rho_geo"]["sd"], tb["rho50"]["sd_log10"],
               tb["rho50_times_E_perp"]["sd_log10"], tb["rho50_over_N3"]["sd_log10"]), ""]
    out["what_the_data_support"] = Lm[Lm.index("## What the data support") + 2:-1]
    H.write_json(H.OUT / "diagnosis.json", out)
    (H.OUT / "diagnosis.md").write_text("\n".join(Lm) + "\n")
    print("x of rho_geo by band:", {b: [round(v, 2) for v in out["x_rho_geo_by_band"][b]["16_50_84"]] for b in bands})
    for c in ("eps3_at_rho_geo", "beats_of_the_two_angles", "level_shift_median_at_rung_nearest_rho50", "assumed_shift_over_slower_angle",
              "rho50_times_E_perp", "rho50_over_N3"):
        r = table[c]
        print("%-45s corr with x %+.2f, with X %+.2f, partial %+.2f; by band %s" % (
            c, r["rank_corr_with_x_rho_geo"], r["rank_corr_with_X"], r["partial_rank_corr_with_x_after_removing_X"],
            {b: round(v["16_50_84"][1], 3) for b, v in r["by_band"].items()}))
    print("how the lost neighbours end (all):", ends["all"])


if __name__ == "__main__":
    main()
