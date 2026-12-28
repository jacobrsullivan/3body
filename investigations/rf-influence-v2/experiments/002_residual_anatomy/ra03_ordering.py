"""T06 to T08: does any stored ingredient of the rule order the orbits within a family group?
Rank correlations with rho_50 (and with x) with 95 % intervals from resampled orbits; the fit on
the family's own labels, in-sample, leaving one orbit out, and across the two groups that share
labels (N2 and N3) and from the pilot orbits. DEVELOPMENT DATA; nothing here is a test result."""
import numpy as np
import pandas as pd
from ra_common import load_orbits, analysis_sample, write, GROUPS, spearman_ci, spearman, ols

d = load_orbits()
u = analysis_sample(d)

RULE = ["P_R", "P_V", "rho_geo", "rho_res", "cap", "E_perp", "rho_S2", "kappa_1", "kappa_2", "kappa_exact",
        "carrier_R_order", "carrier_V_order", "carrier_R_weight", "carrier_V_weight", "definite_carrier_R",
        "weight_reaching_a_line_R", "weight_reaching_a_line_V", "n_lines_R", "n_lines_V", "n_lines_definite",
        "conditioning_factor_R", "conditioning_factor_V", "s_total", "rank_ratio_min", "turning_points", "hull_vertices"]
LINEAR = ["omega_1", "omega_2", "angle_min", "angle_distance_min", "turns_min_2000", "margin", "mu",
          "stab_index_1", "stab_index_2", "tau_11", "tau_12", "tau_22", "det_tau_hat", "action_unit",
          "h2_max", "h3_max", "delta4", "S1_resdist", "S2_twist_reach", "S3_nf_radius", "S4_combined", "S5_twist_cond"]
ORBIT = ["T", "Tstar", "relative_rotation", "energy", "angular_momentum", "ell", "u_scale", "d_min", "r_max",
         "heavy_share", "mid_share", "light_share", "steps_per_period"]
LABELS = ["lab_m_in", "lab_m_out", "lab_eps_in", "lab_beta", "lab_q", "lab_e", "lab_X", "lab_q_in", "lab_q_out",
          "lab_sign_out", "lab_side", "lab_h_min_outer_over_inner", "lab_light_pair_turns_rot",
          "level_shift_median_R", "level_shift_median_V"]
ALL = [("rule ingredient", c) for c in RULE] + [("linear stability / twist", c) for c in LINEAR] + \
      [("orbit", c) for c in ORBIT] + [("family label or sampler", c) for c in LABELS]

rows = []
tag = 100
for g in GROUPS:
    s = u[u.family_group == g]
    for kind, c in ALL:
        if c not in s or s[c].notna().sum() < 12 or s[c].nunique() < 3:
            continue
        v = pd.to_numeric(s[c], errors="coerce").to_numpy()
        tag += 1
        n, r, lo, hi = spearman_ci(s.rho50.to_numpy(), v, tag)
        n2, rx, lox, hix = spearman_ci(s.x_R.to_numpy(), v, tag + 5000)
        n3, rv, lov, hiv = spearman_ci(s.x_V.to_numpy(), v, tag + 9000)
        rows.append(dict(family_group=g, kind=kind, feature=c, n=n,
                         spearman_with_rho50=r, ci_lo=lo, ci_hi=hi, abs_spearman_with_rho50=abs(r),
                         spearman_with_x_R=rx, x_R_ci_lo=lox, x_R_ci_hi=hix,
                         spearman_with_x_V=rv, x_V_ci_lo=lov, x_V_ci_hi=hiv))
t6 = pd.DataFrame(rows)
write(t6, "T06_rank_correlations_by_group.csv")
print("features tried per group (at most):", len(ALL))

key = t6[t6.feature.isin(["P_R", "P_V", "rho_geo", "rho_res", "cap", "rho_S2"])]
piv = key.pivot(index="family_group", columns="feature", values="spearman_with_rho50")[["P_R", "P_V", "rho_geo", "rho_res", "cap", "rho_S2"]]
print(piv.round(2).to_string())
for g in ("G08_quasi_satellite", "G09_resonant"):
    s = t6[t6.family_group == g].sort_values("abs_spearman_with_rho50", ascending=False)
    print(g)
    print(s[["kind", "feature", "n", "spearman_with_rho50", "ci_lo", "ci_hi", "spearman_with_x_R", "x_R_ci_lo", "x_R_ci_hi"]].head(16).round(2).to_string())

# ---------------------------------------------------------------- the family's own labels
lab = d[d.set.isin(["N2", "N3", "pN2", "pN3"]) & (d.role == "in_scope") & (d.rho50_code == 0) & (d.n_periods == 2000)].copy()
lab["lr"] = np.log10(lab.rho50)
lab["lmin"] = np.log10(lab.lab_m_in)
lab["lmout"] = np.log10(lab.lab_m_out)
lab["eps"] = lab.lab_eps_in
lab["aeps"] = lab.lab_eps_in.abs()
MODELS = {"linear in log m_in, log m_out, eps_in": ["lmin", "lmout", "eps"],
          "linear in log m_in, log m_out, abs(eps_in)": ["lmin", "lmout", "aeps"],
          "linear in log m_in, log m_out": ["lmin", "lmout"]}


def fit_predict(tr, te, cols):
    b, r2, sd = ols(tr.lr, [tr[c] for c in cols])
    X = np.column_stack([np.ones(len(te))] + [te[c].to_numpy() for c in cols])
    return X @ b


def score(y, p):
    r = y - p
    return dict(n=len(y), median_residual=float(np.median(r)), median_abs_residual=float(np.median(np.abs(r))),
                R2_against_own_mean=float(1 - (r ** 2).sum() / ((y - y.mean()) ** 2).sum()), spearman=spearman(y, p))


rows = []
for name, cols in MODELS.items():
    for te_set, tr_sets, how in (("N2", ["N2"], "in-sample"), ("N3", ["N3"], "in-sample"),
                                 ("N2", ["N2"], "leaving one orbit out (within the set)"),
                                 ("N3", ["N3"], "leaving one orbit out (within the set)"),
                                 ("N2", ["pN2"], "fitted on the 16 pilot orbits of the family"),
                                 ("N3", ["pN3"], "fitted on the 16 pilot orbits of the family"),
                                 ("N2", ["N3", "pN3"], "LEAVING THE GROUP OUT: fitted on the resonant group G09"),
                                 ("N3", ["N2", "pN2"], "LEAVING THE GROUP OUT: fitted on the quasi-satellite group G08")):
        te = lab[lab.set == te_set]
        tr = lab[lab.set.isin(tr_sets)]
        y = te.lr.to_numpy()
        if how.startswith("leaving one"):
            p = np.array([fit_predict(te.drop(i), te.loc[[i]], cols)[0] for i in te.index])
        else:
            p = fit_predict(tr, te, cols)
        rows.append(dict(model=name, scored_on=te_set, how=how, n_fitted=len(tr), **score(y, p)))
# the registered forms and the base radii on the same orbits, for comparison (no fit)
for te_set in ("N2", "N3"):
    te = u[u.set == te_set]
    for name, col in (("form R (registered)", "P_R"), ("form V (registered)", "P_V"), ("rho_geo alone", "rho_geo"),
                      ("rho_res alone", "rho_res"), ("rho_S2", "rho_S2"), ("the cap 1.41 / E_perp alone", "cap")):
        rows.append(dict(model=name, scored_on=te_set, how="no fit on any orbit of the set", n_fitted=0,
                         **score(te.lr.to_numpy(), np.log10(te[col].to_numpy()))))
t7 = pd.DataFrame(rows)
write(t7, "T07_label_fit_and_forms_on_N2_N3.csv")
print(t7.round(3).to_string())
