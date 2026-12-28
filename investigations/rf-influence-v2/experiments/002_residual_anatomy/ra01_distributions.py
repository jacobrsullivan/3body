"""T01, T02: distribution of x_R and x_V per family group and set, split by which term of the
rule binds, by labels, by turns of the slower rhythm, by masses. DEVELOPMENT DATA."""
import numpy as np
import pandas as pd
from ra_common import load_orbits, analysis_sample, q3, write, GROUPS, boot_ci

d = load_orbits()
u = analysis_sample(d, hierarchical=True)
u["member"] = np.where(u.role == "hierarchical_in_scope", "N2 hierarchical member", "in scope")

rows = []


def add(level, group, sset, split, value, s):
    for form in ("R", "V"):
        n, lo, med, hi = q3(s["x_" + form])
        if n == 0:
            continue
        x = s["x_" + form].to_numpy()
        ci = boot_ci(lambda i: np.median(x[i]), n, tag=len(rows)) if n >= 8 else (np.nan, np.nan)
        rows.append(dict(level=level, family_group=group, set=sset, split=split, value=value, form=form,
                         n=n, x_p16=lo, x_median=med, x_p84=hi, x_median_ci_lo=ci[0], x_median_ci_hi=ci[1],
                         factor_at_median=10 ** med,
                         n_cap_binds=int(s["cap_binds_" + form].sum())))


main = u[u.member == "in scope"]
for g in GROUPS:
    s = main[main.family_group == g]
    add("group", g, "all", "all", "all", s)
    for form in ("R", "V"):
        for b, sb in s.groupby("binding_" + form):
            n, lo, med, hi = q3(sb["x_" + form])
            rows.append(dict(level="group", family_group=g, set="all", split="binding term, form " + form,
                             value=b, form=form, n=n, x_p16=lo, x_median=med, x_p84=hi,
                             factor_at_median=10 ** med, n_cap_binds=int(sb["cap_binds_" + form].sum())))
    for st, ss in s.groupby("set"):
        add("set", g, st, "all", "all", ss)
        for form in ("R", "V"):
            for b, sb in ss.groupby("binding_" + form):
                n, lo, med, hi = q3(sb["x_" + form])
                rows.append(dict(level="set", family_group=g, set=st, split="binding term, form " + form,
                                 value=b, form=form, n=n, x_p16=lo, x_median=med, x_p84=hi,
                                 factor_at_median=10 ** med, n_cap_binds=int(sb["cap_binds_" + form].sum())))
h = u[u.member != "in scope"]
add("set", "G08_quasi_satellite", "N2", "hierarchical members (not deciding)", "all", h)
t1 = pd.DataFrame(rows)
write(t1, "T01_x_by_group_set_binding.csv")

# ---------------------------------------------------------------- strata
rows = []


def strata(g, s, col, kind):
    v = s[col]
    if v.notna().sum() < 12:
        return
    if kind == "cat":
        keys = v.astype(str)
    else:
        if v.nunique() < 4:
            keys = v.astype(str)
        else:
            try:
                keys = pd.qcut(v, 3, labels=["low third", "middle third", "high third"], duplicates="drop").astype(str)
            except ValueError:
                return
    for k, sk in s.groupby(keys):
        if k == "nan":
            continue
        rng_txt = "" if kind == "cat" else "%.4g to %.4g" % (sk[col].min(), sk[col].max())
        for form in ("R", "V"):
            n, lo, med, hi = q3(sk["x_" + form])
            rows.append(dict(family_group=g, split=col, value=k, range=rng_txt, form=form, n=n,
                             x_p16=lo, x_median=med, x_p84=hi, n_cap_binds=int(sk["cap_binds_" + form].sum()),
                             log10_rho50_median=float(sk.lr.median())))


main = main.copy()
main["turns_band"] = np.where(main.turns_min_2000 <= 40, "20 to 40 turns", np.where(main.turns_min_2000 <= 100, "40 to 100 turns", "more than 100 turns"))
num = ["heavy_share", "light_share", "mid_share", "turns_min_2000", "omega_1", "omega_2", "Tstar", "E_perp",
       "lab_beta", "lab_q", "lab_e", "lab_X", "lab_q_in", "lab_q_out", "lab_m_in", "lab_m_out", "lab_eps_in"]
cat = ["turns_band", "krein_signs", "definite_carrier_R", "K", "lab_stratum", "lab_resonance", "lab_sign_out",
       "lab_side", "lab_closest_pair", "large_displacement_R", "large_displacement_V", "carrier_R_order", "carrier_V_order"]
for g in GROUPS:
    s = main[main.family_group == g]
    for c in num:
        strata(g, s, c, "num")
    for c in cat:
        strata(g, s, c, "cat")
t2 = pd.DataFrame(rows)
write(t2, "T02_x_by_strata.csv")
print("strata columns tried:", len(num) + len(cat))
print(t1[(t1.level == "group") & (t1.split == "all")][["family_group", "form", "n", "x_p16", "x_median", "x_p84", "n_cap_binds"]].round(3).to_string())
