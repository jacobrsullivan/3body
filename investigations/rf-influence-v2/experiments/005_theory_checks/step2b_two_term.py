"""Step 2b. Five log-linear models, fitted with whole family groups left out. DEVELOPMENT data.

    log10 rho_50 = a + b log10 Q1 (+ c log10 Q2)

Models (fixed list): [rho_res], [rho_res, rho_h3], [rho_S2], [rho_S2, rho_h3], [rho_res, rho_coll].
Fit: weighted least squares, equal total weight per training group. Left out: the group scored
takes no part in the fit. In sample: all groups fit, residuals of the same fit.
Null for the second term: its values are shuffled among the orbits of each group (500 shuffles,
seed 11), which keeps the family level of the term and destroys its link to the orbit; the
left-out score is formed again for each shuffle.
Also per group: the coefficients b and c fitted inside the group alone, with a 95 % bootstrap
interval (1,000 resamples of orbits, seed 7).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

import theory_lib as T
from step2_scores import table

MODELS = [["rho_res"], ["rho_res", "rho_h3"], ["rho_S2"], ["rho_S2", "rho_h3"], ["rho_res", "rho_coll"]]


def design(s, cols):
    return np.column_stack([np.ones(len(s))] + [np.log10(s[c].values) for c in cols])


def wfit(tr, cols, grouping):
    w = 1.0 / tr.groupby(grouping)[grouping].transform("count").values
    W = np.sqrt(w)
    X = design(tr, cols)
    return np.linalg.lstsq(X * W[:, None], tr.log_rho50.values * W, rcond=None)[0]


def logo(m, cols, grouping):
    rows = []
    b_all = wfit(m, cols, grouping)
    for g in sorted(m[grouping].unique()):
        te = m[m[grouping] == g]
        b = wfit(m[m[grouping] != g], cols, grouping)
        r_out = te.log_rho50.values - design(te, cols) @ b
        r_in = te.log_rho50.values - design(te, cols) @ b_all
        rows.append({"group": g, "n": len(te), "bias_left_out": float(np.median(r_out)),
                     "median_abs_resid_left_out": float(np.median(np.abs(r_out))),
                     "bias_in_sample": float(np.median(r_in)),
                     "median_abs_resid_in_sample": float(np.median(np.abs(r_in))),
                     "coefficients_left_out": " ".join(f"{v:.3f}" for v in b)})
    return pd.DataFrame(rows), b_all


def main():
    m = table()
    rng = np.random.default_rng(11)
    out, summ = [], []
    for grouping in (T.GROUP, T.SUPER):
        for cols in MODELS:
            name = "log-linear(" + ", ".join(cols) + ")"
            R, b_all = logo(m, cols, grouping)
            R.insert(0, "model", name)
            R.insert(1, "grouping", grouping)
            out.append(R)
            s = {"model": name, "grouping": grouping, "free_numbers": len(cols) + 1,
                 "coefficients_in_sample": " ".join(f"{v:.3f}" for v in b_all),
                 "mean_abs_resid_in_sample": float(R.median_abs_resid_in_sample.mean()),
                 "mean_abs_resid_left_out": float(R.median_abs_resid_left_out.mean()),
                 "max_abs_bias_in_sample": float(R.bias_in_sample.abs().max()),
                 "max_abs_bias_left_out": float(R.bias_left_out.abs().max()),
                 "groups_within_0.25_left_out": int((R.bias_left_out.abs() <= 0.25).sum()), "groups": len(R)}
            if len(cols) == 2:
                null = []
                for _ in range(500):
                    ms = m.copy()
                    ms[cols[1]] = ms.groupby(grouping)[cols[1]].transform(lambda v: rng.permutation(v.values))
                    Rn, _ = logo(ms, cols, grouping)
                    null.append(Rn.median_abs_resid_left_out.mean())
                null = np.array(null)
                s["null_mean_abs_resid_left_out_median"] = float(np.median(null))
                s["null_mean_abs_resid_left_out_p05"] = float(np.percentile(null, 5))
                s["null_share_at_or_below_observed"] = float((null <= s["mean_abs_resid_left_out"]).mean())
            summ.append(s)
    pd.concat(out, ignore_index=True).to_csv(T.OUT / "two_term_by_group.csv", index=False, float_format="%.4f")
    S = pd.DataFrame(summ)
    S.to_csv(T.OUT / "two_term_summary.csv", index=False, float_format="%.4f")
    rng = np.random.default_rng(7)
    rows = []
    for g, s in m.groupby(T.GROUP):
        X, y = design(s, ["rho_res", "rho_h3"]), s.log_rho50.values
        b = np.linalg.lstsq(X, y, rcond=None)[0]
        bs = np.array([np.linalg.lstsq(X[i], y[i], rcond=None)[0]
                       for i in (rng.integers(0, len(s), len(s)) for _ in range(1000))])
        rows.append({"group": g, "n": len(s), "b_rho_res": b[1], "b_low": np.percentile(bs[:, 1], 2.5),
                     "b_high": np.percentile(bs[:, 1], 97.5), "c_rho_h3": b[2],
                     "c_low": np.percentile(bs[:, 2], 2.5), "c_high": np.percentile(bs[:, 2], 97.5)})
    W = pd.DataFrame(rows)
    W.to_csv(T.OUT / "two_term_within_group.csv", index=False, float_format="%.4f")
    pd.set_option("display.width", 250, "display.max_columns", 30)
    print(S.round(3).to_string(index=False))
    print(W.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
