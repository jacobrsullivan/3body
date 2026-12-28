"""T03 to T05: the cap c / E_perp family by family. What constant c each family group would need,
how much of the variance of log rho_50 within a group E_perp explains, and the trend of the miss
with the mass share of the two lighter bodies. DEVELOPMENT DATA; nothing here is a test result."""
import numpy as np
import pandas as pd
from ra_common import analysis_sample, q3, write, GROUPS, boot_ci, spearman_ci, ols, CAP_CONSTANT

u = analysis_sample()


def c_for_zero_median(lr, lbase, lE):
    """log10 c with median log10(rho50 / min(base, c / E_perp)) = 0; nan when the base radius alone
    already gives a median above 0 (then no c does)."""
    f = lambda lc: np.median(lr - np.minimum(lbase, lc - lE))
    if np.median(lr - lbase) > 0:
        return np.nan
    lo, hi = -6.0, 6.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if f(mid) > 0:
            lo = mid
        else:
            hi = mid
    return 0.5 * (lo + hi)


rows = []
for level, key in (("group", "family_group"), ("set", "set")):
    for g, s in u.groupby(key):
        lr, lE, lc = s.lr.to_numpy(), s.lE.to_numpy(), s.lc.to_numpy()
        n, p16, med, p84 = q3(s.lc)
        ci = boot_ci(lambda i: np.median(lc[i]), n, tag=1)
        r = dict(level=level, name=g, n=n,
                 c_all_median=10 ** med, c_all_p16=10 ** p16, c_all_p84=10 ** p84,
                 c_all_ci_lo=10 ** ci[0], c_all_ci_hi=10 ** ci[1], log10_c_all_median=med)
        for form, lb in (("R", s.lgeo.to_numpy()), ("V", s.lres.to_numpy())):
            cb = s["cap_binds_" + form].to_numpy() == 1
            r["n_cap_binds_" + form] = int(cb.sum())
            r["c_capbinding_median_" + form] = 10 ** np.median(lc[cb]) if cb.sum() >= 5 else np.nan
            if cb.sum() >= 8:
                lcb = lc[cb]
                cib = boot_ci(lambda i: np.median(lcb[i]), len(lcb), tag=2)
                r["c_capbinding_ci_lo_" + form] = 10 ** cib[0]
                r["c_capbinding_ci_hi_" + form] = 10 ** cib[1]
            z = c_for_zero_median(lr, lb, lE)
            r["c_for_median_x_zero_" + form] = 10 ** z if np.isfinite(z) else np.nan
            if np.isfinite(z):
                ciz = boot_ci(lambda i: c_for_zero_median(lr[i], lb[i], lE[i]), n, tag=3)
                r["c_zero_ci_lo_" + form] = 10 ** ciz[0] if np.isfinite(ciz[0]) else np.nan
                r["c_zero_ci_hi_" + form] = 10 ** ciz[1] if np.isfinite(ciz[1]) else np.nan
                # share of orbits on which the cap would bind at that constant
                r["share_cap_binds_at_c_zero_" + form] = float(np.mean(z - lE < lb))
            r["median_x_base_alone_" + form] = float(np.median(lr - lb))
            r["median_x_registered_" + form] = float(s["x_" + form].median())
        rows.append(r)
t3 = pd.DataFrame(rows)
write(t3, "T03_cap_constant_needed.csv")

rows = []
for g in GROUPS:
    s0 = u[u.family_group == g]
    for sub, s in (("all in-scope orbits", s0), ("orbits on which the cap binds (form R)", s0[s0.cap_binds_R == 1])):
        if len(s) < 10:
            continue
        lr, lE = s.lr.to_numpy(), s.lE.to_numpy()
        n, rs, lo, hi = spearman_ci(lr, -lE, tag=4)
        b, r2, sd = ols(lr, [lE])
        cib = boot_ci(lambda i: ols(lr[i], [lE[i]])[0][1], n, tag=5)
        r2_fixed = 1 - np.var(lr + lE) / np.var(lr)
        cif = boot_ci(lambda i: 1 - np.var(lr[i] + lE[i]) / np.var(lr[i]), n, tag=6)
        rows.append(dict(family_group=g, subset=sub, n=n, sd_log10_rho50=float(np.std(lr, ddof=1)),
                         sd_log10_E_perp=float(np.std(lE, ddof=1)), sd_log10_rho50_times_E_perp=float(np.std(lr + lE, ddof=1)),
                         spearman_rho50_vs_inverse_E_perp=rs, spearman_ci_lo=lo, spearman_ci_hi=hi,
                         variance_explained_by_c_over_E_perp_one_c_per_group=r2_fixed,
                         variance_explained_ci_lo=cif[0], variance_explained_ci_hi=cif[1],
                         free_slope_of_log_rho50_on_log_E_perp=b[1], free_slope_ci_lo=cib[0], free_slope_ci_hi=cib[1],
                         R2_free_slope=r2))
t4 = pd.DataFrame(rows)
write(t4, "T04_Eperp_variance_explained.csv")

rows = []
for g in GROUPS:
    s0 = u[u.family_group == g]
    for sub, s in (("all in-scope orbits", s0), ("orbits on which the cap binds (form R)", s0[s0.cap_binds_R == 1])):
        if len(s) < 10:
            continue
        lmu = s.lmu.to_numpy()
        for y in ("x_R", "x_V", "lr", "lE", "lc", "xbase_R", "xbase_V"):
            yy = s[y].to_numpy()
            b, r2, sd = ols(yy, [lmu])
            ci = boot_ci(lambda i: ols(yy[i], [lmu[i]])[0][1], len(yy), tag=7)
            n, rs, lo, hi = spearman_ci(yy, lmu, tag=8)
            rows.append(dict(family_group=g, subset=sub, n=len(s), y=y, x="log10(1 - heavy_share)",
                             x_min=float(lmu.min()), x_max=float(lmu.max()),
                             slope=b[1], slope_ci_lo=ci[0], slope_ci_hi=ci[1], intercept=b[0], R2=r2, residual_sd=sd,
                             value_at_light_share_0p03=b[0] + b[1] * np.log10(0.03),
                             spearman=rs, spearman_ci_lo=lo, spearman_ci_hi=hi))
t5 = pd.DataFrame(rows)
write(t5, "T05_trend_with_light_mass_share.csv")

pd.set_option("display.width", 250)
print(t3[t3.level == "group"][["name", "n", "c_all_median", "n_cap_binds_R", "c_capbinding_median_R", "c_capbinding_ci_lo_R", "c_capbinding_ci_hi_R", "c_for_median_x_zero_R", "c_zero_ci_lo_R", "c_zero_ci_hi_R", "c_for_median_x_zero_V", "c_zero_ci_lo_V", "c_zero_ci_hi_V", "median_x_base_alone_R", "median_x_base_alone_V"]].round(3).to_string())
print(t4.round(3).to_string())
print(t5[t5.y.isin(["x_R", "lr", "lE"]) & t5.family_group.isin(["G05_lagrange", "G08_quasi_satellite", "G09_resonant"])][["family_group", "subset", "n", "y", "slope", "slope_ci_lo", "slope_ci_hi", "R2", "residual_sd", "value_at_light_share_0p03"]].round(3).to_string())

# ---------------------------------------------------------------- T18: other normalisations of the cap (tried, kept as a record)
u["turns_log"] = np.log10(u.turns_min_2000)
NORMS = {"c0: rho50 x E_perp (the registered cap)": u.lc,
         "c1: rho50 x E_perp x ell / d_min": u.lc + np.log10(u.ell / u.d_min),
         "c2: rho50 x E_perp x ell / r_max": u.lc + np.log10(u.ell / u.r_max),
         "c3: rho50 x E_perp x sqrt(1 - heavy_share)": u.lc + 0.5 * u.lmu}
rows = []
for name, v in NORMS.items():
    for g in GROUPS:
        s = u.family_group == g
        cbm = s & (u.cap_binds_R == 1)
        rows.append(dict(normalisation=name, family_group=g, n=int(s.sum()), log10_median=float(v[s].median()), sd_log10=float(v[s].std()),
                         n_cap_binds_R=int(cbm.sum()),
                         log10_median_cap_binding=float(v[cbm].median()) if cbm.sum() >= 5 else np.nan,
                         sd_log10_cap_binding=float(v[cbm].std()) if cbm.sum() >= 5 else np.nan))
t18 = pd.DataFrame(rows)
write(t18, "T18_cap_normalisations_tried.csv")
three = t18[t18.family_group.isin(["G05_lagrange", "G08_quasi_satellite", "G09_resonant"])]
print(three.pivot(index="normalisation", columns="family_group", values="log10_median_cap_binding").assign(
    spread=lambda t: t.max(axis=1) - t.min(axis=1)).round(3).to_string())

# ---------------------------------------------------------------- T19: what x follows within N2 and N3 (fits within one set)
rows = []
FITS = {"log10 light mass share": ["lmu"], "log10 turns of the slower rhythm in 2,000 periods": ["turns_log"],
        "omega_2": ["omega_2"], "log10 E_perp": ["lE"],
        "log10 light mass share + log10 turns": ["lmu", "turns_log"], "log10 light mass share + omega_2": ["lmu", "omega_2"]}
for st in ("N2", "N3"):
    s = u[u.set == st].reset_index(drop=True)
    for y in ("x_R", "x_V", "lr"):
        yy = s[y].to_numpy()
        for name, cols in FITS.items():
            X = [s[c].to_numpy() for c in cols]
            b, r2, sd = ols(yy, X)
            # leaving one orbit out, within the set
            pred = np.empty(len(s))
            for i in range(len(s)):
                k = np.arange(len(s)) != i
                bi = ols(yy[k], [x[k] for x in X])[0]
                pred[i] = bi[0] + sum(bi[j + 1] * X[j][i] for j in range(len(X)))
            r2_loo = 1 - ((yy - pred) ** 2).sum() / ((yy - yy.mean()) ** 2).sum()
            rows.append(dict(set=st, y=y, regressors=name, n=len(s), coefficients=" ".join("%.3f" % v for v in b),
                             R2_in_sample=r2, R2_leaving_one_orbit_out=r2_loo, residual_sd=sd))
t19 = pd.DataFrame(rows)
write(t19, "T19_fits_of_x_within_N2_N3.csv")
print(t19[t19.y != "x_V"].round(3).to_string())
