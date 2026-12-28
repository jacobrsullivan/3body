"""Step 3. Where do the groups on which the rule of campaign 1 was too strict (G08, set N2; G09,
set N3) differ from the groups it was built on? Three tables and one regression. DEVELOPMENT data.

A. family_differences.csv: per family group, medians of
   - which order of line carries rho_res (stored carrier), share of each order;
   - the torsion: tau_hat_norm (Frobenius norm of tau x action unit), tw_norm (shift of the
     angles per unit rho^2 for a typical neighbour), delta4;
   - the size of the next terms at the measured radius: rho50 / rho_h2 and rho50 / rho_h3
     (above 1: the normalising transformation is no longer near the identity at rho_50);
   - the cap: share of orbits on which it is the smaller radius, cap / rho_res,
     E_perp x sqrt(mu_light).
B. cap_constant_by_group.csv: the constant c that each group "wants" in c / E_perp, read as the
   median of rho50 x E_perp over the orbits on which the stored cap is below rho_res, with a
   bootstrap interval (2,000 resamples of orbits, seed 5), and the constant fitted in
   min(rho_res, c / E_perp) on each group alone.
C. mass_scaling.csv: in the three groups of one heavy and two light bodies (G05, G08, G09),
   least-squares slope of log10(quantity) on log10(mu_light), mu_light = 1 - heavy_share, alone
   and with the family's own other labels as further regressors; bootstrap interval of the slope.
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

import theory_lib as T
from step2_scores import table

RNG = np.random.default_rng(5)


def boot_median(x, n=2000):
    x = np.asarray(x, dtype=float)
    if len(x) < 5:
        return float("nan"), float("nan")
    idx = RNG.integers(0, len(x), size=(n, len(x)))
    med = np.median(x[idx], axis=1)
    return float(np.percentile(med, 2.5)), float(np.percentile(med, 97.5))


def slope(y, X, n=2000):
    """Least squares of y on [1, X]; returns the coefficient of the first column of X and its
    95 % bootstrap interval (orbits resampled)."""
    X = np.column_stack([np.ones(len(y))] + list(X))
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    bs = []
    for _ in range(n):
        i = RNG.integers(0, len(y), len(y))
        bs.append(np.linalg.lstsq(X[i], y[i], rcond=None)[0][1])
    return float(b[1]), float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))


def main():
    m = table()
    m["x_res"] = np.log10(m.rho50 / m.rho_res)
    m["x_cap"] = np.log10(m.rho50 / m.cap)
    m["v_h2"] = m.rho50 / m.rho_h2
    m["v_h3"] = m.rho50 / m.rho_h3
    m["v_h2_at_res"] = m.rho_res / m.rho_h2
    m["v_h3_at_res"] = m.rho_res / m.rho_h3
    m["cap_over_res"] = m.cap / m.rho_res
    m["E_sqrt_mu"] = m.E_perp * np.sqrt(m.mu_light)
    m["cap_const"] = m.rho50 * m.E_perp
    rows = []
    for g, s in m.groupby(T.GROUP):
        o = {"group": g, "n": len(s), "median_log10_rho50": s.log_rho50.median(),
             "spread_16_84_log10_rho50": s.log_rho50.quantile(.84) - s.log_rho50.quantile(.16),
             "median_heavy_share": s.heavy_share.median()}
        for q in (1, 2, 3, 4):
            o[f"share_carrier_V_order_{q}"] = float((s.carrier_V_order == q).mean())
        o["share_carrier_V_single_mode"] = float((s.carrier_V_class == "single").mean())
        o["share_Krein_signs_equal"] = float((s.krein_signs == "equal").mean())
        for c in ("omega_1", "omega_2", "delta4", "tau_hat_norm", "tw_norm", "kappa_exact", "h2_max", "h3_max",
                  "v_h2", "v_h3", "v_h2_at_res", "v_h3_at_res", "E_perp", "E_sqrt_mu", "cap_over_res",
                  "x_res", "x_cap", "rnf_strength_over_torsion"):
            o["median_" + c] = float(s[c].median())
        o["share_cap_below_rho_res"] = float(s.cap_binds_V.mean())
        o["spearman_x_res_vs_v_h3_at_res"] = T.spearman(s.x_res, s.v_h3_at_res)
        rows.append(o)
    A = pd.DataFrame(rows)
    A.to_csv(T.OUT / "family_differences.csv", index=False, float_format="%.5g")

    rows = []
    for g, s in m.groupby(T.GROUP):
        b = s[s.cap_binds_V == 1]
        lo, hi = boot_median(b.cap_const)
        lc, loss = T.fit_inner_constant(s.assign(invE=1.0 / s.E_perp), "rho_res", "invE", T.GROUP, [g],
                                        grid=np.linspace(-1, 2, 301))
        Q = np.minimum(s.rho_res, 10 ** lc / s.E_perp)
        rows.append({"group": g, "n": len(s), "n_cap_below_rho_res": len(b),
                     "median_rho50_x_E_perp_on_those": float(b.cap_const.median()) if len(b) else float("nan"),
                     "ci95_low": lo, "ci95_high": hi,
                     "spearman_rho50_vs_cap_on_those": T.spearman(b.rho50, b.cap),
                     "c_fitted_on_the_group_alone": float(10 ** lc),
                     "share_on_which_fitted_cap_is_smaller": float((10 ** lc / s.E_perp < s.rho_res).mean()),
                     "median_abs_x_with_fitted_c": float(loss),
                     "median_abs_x_rho_res_alone": float(s.x_res.abs().median()),
                     "median_abs_x_with_1.41": float(np.log10(s.rho50 / s.P_V).abs().median())})
    B = pd.DataFrame(rows)
    B.to_csv(T.OUT / "cap_constant_by_group.csv", index=False, float_format="%.5g")

    rows = []
    extra = {"G05_lagrange": ["lab_e"], "G08_quasi_satellite": ["abs_eps_in", "log_m_ratio"],
             "G09_resonant": ["abs_eps_in", "log_m_ratio", "res_31", "res_32"]}
    m["abs_eps_in"] = m.lab_eps_in.abs()
    m["log_m_ratio"] = np.log10(m.lab_m_in / m.lab_m_out)
    m["res_31"] = (m.lab_resonance == "3:1").astype(float)
    m["res_32"] = (m.lab_resonance == "3:2").astype(float)
    m["kappa_over_Au"] = m.kappa_exact / m.action_unit
    m["omega_small"] = m[["omega_1", "omega_2"]].min(axis=1)
    m["omega_large"] = m[["omega_1", "omega_2"]].max(axis=1)
    for g, cols in extra.items():
        s = m[m[T.GROUP] == g]
        lm = np.log10(s.mu_light.values)
        for q in ("rho50", "cap_const", "rho_res", "rho_S2", "cap", "E_perp", "omega_small", "omega_large", "tw_norm",
                  "tau_hat_norm", "kappa_over_Au", "rho_h3", "rho_coll"):
            y = np.log10(s[q].values)
            b, lo, hi = slope(y, [lm])
            b2, lo2, hi2 = slope(y, [lm] + [s[c].values for c in cols])
            rows.append({"group": g, "n": len(s), "quantity": q,
                         "log10_mu_light_min": float(lm.min()), "log10_mu_light_max": float(lm.max()),
                         "slope_alone": b, "ci95_low": lo, "ci95_high": hi,
                         "slope_with_family_labels": b2, "ci95_low_with_labels": lo2, "ci95_high_with_labels": hi2,
                         "labels_added": ";".join(cols)})
    C = pd.DataFrame(rows)
    C.to_csv(T.OUT / "mass_scaling.csv", index=False, float_format="%.4f")
    pd.set_option("display.width", 250, "display.max_columns", 40)
    print(A.set_index("group").T.round(3).to_string())
    print(B.round(3).to_string(index=False))
    print(C.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
