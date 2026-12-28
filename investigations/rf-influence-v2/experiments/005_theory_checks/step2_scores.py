"""Step 2. Every radius of the fixed list scored against rho_50 (2,000 periods, label v2 of
campaign 1; DEVELOPMENT data), in sample and with whole family groups left out, under the two
groupings of the development table (8 groups, 5 supergroups).

The list was fixed in this file before any score was looked at; nothing was added or removed
afterwards, except the two radii marked "added after" below (README, section "What was tried").
20 radii with at most one multiplicative constant and 6 radii of the form min(base, c x second)
with one inner constant c.

Scores, per formula and grouping (equal weight per group):
  as stored      median x = log10(rho_50 / Q) per group, with no constant at all
  in sample      one constant (mean of the group medians of x); bias of a group = its median x
                 minus the constant; per-orbit residual = |x - constant|, median in the group
  left out       the constant of a group is the mean of the medians of the OTHER groups
  order          Spearman rank correlation of Q and rho_50 inside each group (no constant)
For min(base, c x second): c minimises the mean over the training groups of the median |x|;
in sample all groups train; left out, the group scored does not.
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

import theory_lib as T

PLAIN = ["const", "P_R", "P_V", "rho_geo", "rho_res", "cap", "rho_S2",
         "T_reach4_all", "T_reach4_V", "T_reach6_V", "T_reach8_V", "T_sep",
         "T_str4_V", "T_rnf4_all", "T_rnf4_V", "rho_h2", "rho_h3", "rho_delta4",
         "rho_coll", "sqrt_mu_light"]
INNER = [("rho_res", "cap"), ("rho_res", "rho_h3"), ("rho_res", "rho_coll"), ("T_reach4_V", "rho_h3"),
         ("rho_res", "cap_dmin"), ("rho_res", "cap_rmax")]
# The last two were ADDED AFTER the first 24 had been scored and after step 3 had shown that the
# constant a group "wants" in c / E_perp falls with the share of the light masses: the excursion
# is measured there against a length of the orbit that does not shrink with the light masses
# (d_min or r_max) and not against ell:  cap_dmin = (d_min / ell) / E_perp, cap_rmax likewise.


def table():
    d, m = T.load_main()
    f = pd.read_csv(T.OUT / "features.csv").set_index("uid")
    m = m.join(f, on="uid")
    m["const"] = 1.0
    m["sqrt_mu_light"] = np.sqrt(m.mu_light)
    m["cap_dmin"] = (m.d_min / m.ell) / m.E_perp
    m["cap_rmax"] = (m.r_max / m.ell) / m.E_perp
    return m


def main():
    m = table()
    summaries, per_group = [], []
    for grouping in (T.GROUP, T.SUPER):
        for q in PLAIN:
            gs, s = T.score_offset(m, q, grouping)
            s["kind"] = "one constant"
            summaries.append(s)
            gs.insert(0, "formula", q)
            gs.insert(1, "grouping", grouping)
            per_group.append(gs)
        groups = sorted(m[grouping].unique())
        for base, capq in INNER:
            name = f"min({base}, c x {capq})"
            lc_all, loss_all = T.fit_inner_constant(m, base, capq, grouping, groups)
            rows = []
            for g in groups:
                train = [h for h in groups if h != g]
                lc, _ = T.fit_inner_constant(m, base, capq, grouping, train)
                sub = m[m[grouping] == g]
                x_out = np.log10(sub.rho50 / np.minimum(sub[base], 10 ** lc * sub[capq]))
                Q_in = np.minimum(sub[base], 10 ** lc_all * sub[capq])
                x_in = np.log10(sub.rho50 / Q_in)
                rows.append({"formula": name, "grouping": grouping, "group": g, "n": len(sub), "n_scored": len(sub),
                             "median_x": float(x_in.median()), "half_width_x": float((x_in.quantile(.84) - x_in.quantile(.16)) / 2),
                             "spearman": T.spearman(sub.rho50, Q_in),
                             "bias_in_sample": float(x_in.median()), "offset_from_other_groups": float(lc),
                             "bias_left_out": float(x_out.median()),
                             "median_abs_resid_in_sample": float(x_in.abs().median()),
                             "median_abs_resid_left_out": float(x_out.abs().median()),
                             "second_term_is_the_smaller_share": float((10 ** lc_all * sub[capq] < sub[base]).mean())})
            gs = pd.DataFrame(rows)
            per_group.append(gs)
            summaries.append({"formula": name, "grouping": grouping, "groups": len(groups), "kind": "inner constant",
                              "n_scored": int(gs.n.sum()), "n": int(gs.n.sum()),
                              "offset_in_sample": float(lc_all),
                              "inner_constant_left_out_min": float(10 ** gs.offset_from_other_groups.min()),
                              "inner_constant_left_out_max": float(10 ** gs.offset_from_other_groups.max()),
                              "mean_abs_resid_in_sample": float(gs.median_abs_resid_in_sample.mean()),
                              "mean_abs_resid_left_out": float(gs.median_abs_resid_left_out.mean()),
                              "max_abs_bias_in_sample": float(gs.bias_in_sample.abs().max()),
                              "max_abs_bias_left_out": float(gs.bias_left_out.abs().max()),
                              "groups_within_0.25_left_out": int((gs.bias_left_out.abs() <= 0.25).sum()),
                              "mean_spearman_within_group": float(gs.spearman.mean()),
                              "min_spearman_within_group": float(gs.spearman.min())})
    S = pd.DataFrame(summaries)
    G = pd.concat(per_group, ignore_index=True)
    S.to_csv(T.OUT / "scores_summary.csv", index=False, float_format="%.4f")
    G.to_csv(T.OUT / "scores_by_group.csv", index=False, float_format="%.4f")
    pd.set_option("display.width", 250, "display.max_columns", 30, "display.max_rows", 200)
    cols = ["formula", "kind", "mean_abs_resid_in_sample", "mean_abs_resid_left_out", "max_abs_bias_in_sample",
            "max_abs_bias_left_out", "groups_within_0.25_left_out", "max_abs_median_x_as_stored",
            "mean_spearman_within_group", "min_spearman_within_group"]
    for grouping in (T.GROUP, T.SUPER):
        print(grouping)
        print(S[S.grouping == grouping][cols].round(3).to_string(index=False))
    piv = G[G.grouping == T.GROUP].pivot(index="formula", columns="group", values="median_x").round(3)
    print(piv.to_string())
    piv = G[G.grouping == T.GROUP].pivot(index="formula", columns="group", values="spearman").round(2)
    print(piv.to_string())
    json.dump({"formulas_scored": len(PLAIN) + len(INNER), "plain": PLAIN, "inner": [list(i) for i in INNER],
               "rows": int(len(m))}, open(T.OUT / "scores_meta.json", "w"), indent=1)


if __name__ == "__main__":
    main()
