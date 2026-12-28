"""T08 to T12: the share curves. Steepness of the fall of the share, the sampling noise of rho_50
from 16 or 32 neighbours per distance, which kind of neighbour takes the share below one half,
what the "near" condition of label v2 changes, the level shift of the draws at the crossing, and
the change from 1,000 to 2,000 periods. DEVELOPMENT DATA; nothing here is a test result."""
import numpy as np
import pandas as pd
from scipy.optimize import minimize
from ra_common import (load_orbits, analysis_sample, load_curves, write, q3, rho50_coded, rng,
                       v1_path, test_run_dir, ROUND3_TEST, ROUND4_TEST)

d = load_orbits()
u = analysis_sample(d, hierarchical=True)
c = load_curves()
c = c[(c.measurement == "main") & (c.horizon == 2000) & c.uid.isin(u.uid)]
curves = {k: g.sort_values("rho") for k, g in c.groupby("uid")}


def logistic_width(lrho, n, k):
    """Maximum-likelihood logistic in log10 rho; returns the 75 % to 25 % width in decades."""
    def nll(p):
        z = np.clip(p[1] * (lrho - p[0]), -40, 40)
        pr = np.clip(1 / (1 + np.exp(z)), 1e-9, 1 - 1e-9)
        return -(k * np.log(pr) + (n - k) * np.log(1 - pr)).sum()
    best = None
    for s0 in (2.0, 8.0, 30.0):
        r = minimize(nll, [np.median(lrho), s0], method="Nelder-Mead", options=dict(xatol=1e-4, fatol=1e-6, maxiter=2000))
        if best is None or r.fun < best.fun:
            best = r
    slope = abs(best.x[1])
    return 2 * np.log(3) / slope if slope > 0 else np.nan


g1 = rng(41)
rows = []
for _, o in u.iterrows():
    cv = curves.get(o.uid)
    if cv is None:
        continue
    rho, n, k = cv.rho.to_numpy(), cv.n.to_numpy(), cv.n_regular.to_numpy()
    sh = k / n
    r50, code = rho50_coded(rho, sh)
    r75, c75 = rho50_coded(rho, sh, 0.75)
    r25, c25 = rho50_coded(rho, sh, 0.25)
    lrho = np.log10(rho)
    i_up = int(np.argmax(sh < 0.5))                      # upper rung of the crossing pair
    below = sh[lrho <= np.log10(r50) - 0.5]
    # sampling noise of rho_50: binomial resampling of the counts
    sd = {}
    for name, p in (("plugin", sh), ("smoothed", (k + 0.5) / (n + 1))):
        vals = []
        for _b in range(200):
            kk = g1.binomial(n, p)
            rr, cc = rho50_coded(rho, kk / n)
            if cc == 0:
                vals.append(np.log10(rr))
        sd[name] = np.std(vals, ddof=1) if len(vals) > 20 else np.nan
    rows.append(dict(uid=o.uid, set=o.set, family_group=o.family_group, role=o.role, rho50=o.rho50,
                     rho50_recomputed=r50, n_per_rung=int(np.median(n)),
                     ladder_spacing_decades=float(np.median(np.diff(lrho))),
                     width_75_to_25_decades=np.log10(r25 / r75) if (c75 == 0 and c25 == 0) else np.nan,
                     width_logistic_decades=logistic_width(lrho, n, k),
                     share_lower_rung_of_crossing=sh[i_up - 1], share_upper_rung_of_crossing=sh[i_up],
                     mean_share_half_decade_and_more_below=float(below.mean()) if len(below) else np.nan,
                     n_rungs_half_decade_and_more_below=len(below),
                     rungs_at_least_half_above_crossing=int((sh[i_up:] >= 0.5).sum()),
                     share_top_rung=sh[-1],
                     sd_log10_rho50_binomial_plugin=sd["plugin"], sd_log10_rho50_binomial_smoothed=sd["smoothed"],
                     log10_rho50_over_rho50_at_1000=np.log10(o.rho50 / o.rho50_half) if (o.rho50_half_code == 0) else np.nan,
                     x_R=o.x_R, x_V=o.x_V, lr=o.lr))
per = pd.DataFrame(rows)
assert np.allclose(per.rho50, per.rho50_recomputed, rtol=1e-9), "rho_50 from the counts differs from the stored value"
write(per, "T08_curve_shape_per_orbit.csv")

main = per[per.role == "in_scope"]
rows = []
for (g, s), t in main.groupby(["family_group", "set"]):
    r = dict(family_group=g, set=s, n=len(t), n_per_rung=int(t.n_per_rung.median()),
             ladder_spacing_decades=float(t.ladder_spacing_decades.median()))
    for col in ("width_75_to_25_decades", "width_logistic_decades", "share_lower_rung_of_crossing",
                "share_upper_rung_of_crossing", "mean_share_half_decade_and_more_below",
                "sd_log10_rho50_binomial_plugin", "sd_log10_rho50_binomial_smoothed", "log10_rho50_over_rho50_at_1000"):
        n, lo, med, hi = q3(t[col])
        r[col + "_median"] = med
        r[col + "_p16"] = lo
        r[col + "_p84"] = hi
    r["width_in_units_of_ladder_spacing_median"] = r["width_75_to_25_decades_median"] / r["ladder_spacing_decades"]
    r["share_orbits_with_a_rung_at_least_half_above_crossing"] = float((t.rungs_at_least_half_above_crossing > 0).mean())
    r["share_orbits_with_mean_share_below_0p9_under_the_radius"] = float((t.mean_share_half_decade_and_more_below < 0.9).mean())
    r["sd_log10_rho50_over_orbits"] = float(t.lr.std())
    r["sd_x_R_over_orbits"] = float(t.x_R.std())
    r["sd_x_V_over_orbits"] = float(t.x_V.std())
    r["noise_variance_share_of_x_R_variance_smoothed"] = float((t.sd_log10_rho50_binomial_smoothed ** 2).mean() / t.x_R.var())
    r["noise_variance_share_of_log_rho50_variance_smoothed"] = float((t.sd_log10_rho50_binomial_smoothed ** 2).mean() / t.lr.var())
    rows.append(r)
t9 = pd.DataFrame(rows)
write(t9, "T09_curve_shape_and_noise_by_set.csv")
pd.set_option("display.width", 250)
print(t9[["set", "n", "n_per_rung", "ladder_spacing_decades", "width_75_to_25_decades_median", "width_logistic_decades_median",
          "share_lower_rung_of_crossing_median", "share_upper_rung_of_crossing_median", "mean_share_half_decade_and_more_below_median",
          "sd_log10_rho50_binomial_plugin_median", "sd_log10_rho50_binomial_smoothed_median", "sd_x_R_over_orbits",
          "noise_variance_share_of_x_R_variance_smoothed", "log10_rho50_over_rho50_at_1000_median"]].round(3).to_string())

# ------------------------------------------------- what kind of neighbour takes the share below 1/2
KINDS = ["n_regular_near", "n_regular_not_near", "n_chaotic", "n_unreliable", "n_escape", "n_close", "n_steplimit", "n_fail"]
rows, orows = [], []
for s in ROUND3_TEST + ROUND4_TEST:
    sc = pd.read_csv(v1_path(test_run_dir(s) + "/share_curves.csv"))
    sc = sc[sc.which == "final"]
    ids = u[(u.set == s) & (u.role == "in_scope")].set_index("orbit_id")
    for oid, cv in sc.groupby("orbit_id"):
        if oid not in ids.index:
            continue
        cv = cv.sort_values("rho")
        sh = (cv.n_regular_v2 / cv.n).to_numpy()
        r50, code = rho50_coded(cv.rho.to_numpy(), sh)
        assert code == 0 and abs(r50 / ids.loc[oid, "rho50"] - 1) < 1e-9, (s, oid)
        roff, coff = rho50_coded(cv.rho.to_numpy(), (cv.n_regular_off / cv.n).to_numpy())
        i_up = int(np.argmax(sh < 0.5))
        up = cv.iloc[i_up]
        two = cv.iloc[i_up:i_up + 2]
        notreg = up.n - up.n_regular_near
        o = dict(set=s, orbit_id=oid, rho50=r50, rho50_near_condition_off=roff, code_near_condition_off=coff,
                 log10_off_over_v2=np.log10(roff / r50) if coff == 0 else np.nan,
                 rho_upper_rung=up.rho, level_shift_median_upper_rung=up.level_shift_median,
                 level_shift_median_lower_rung=cv.iloc[i_up - 1].level_shift_median,
                 n_upper_rung=up.n, n_not_regular_upper_rung=notreg)
        for kcol in KINDS:
            o[kcol + "_upper_rung"] = up[kcol]
            o[kcol + "_two_rungs_above"] = two[kcol].sum()
        o["n_two_rungs_above"] = two.n.sum()
        orows.append(o)
po = pd.DataFrame(orows)
write(po, "T10_crossing_rung_per_orbit.csv")
for s, t in po.groupby("set", sort=False):
    nr = t.n_not_regular_upper_rung.sum()
    r = dict(set=s, n_orbits=len(t), neighbours_upper_rung=int(t.n_upper_rung.sum()), not_regular_upper_rung=int(nr))
    for kcol in KINDS[1:]:
        r["share_of_not_regular_" + kcol[2:]] = t[kcol + "_upper_rung"].sum() / nr
    nr2 = (t.n_two_rungs_above - t.n_regular_near_two_rungs_above).sum()
    for kcol in KINDS[1:]:
        r["two_rungs_share_" + kcol[2:]] = t[kcol + "_two_rungs_above"].sum() / nr2
    r["orbits_where_radius_changes_with_near_off"] = int((t.rho50_near_condition_off != t.rho50).sum())
    r["orbits_near_off_above_ladder"] = int((t.code_near_condition_off == 1).sum())
    r["median_log10_rho50_near_off_over_v2"] = float(t.log10_off_over_v2.median())
    r["p84_log10_rho50_near_off_over_v2"] = float(t.log10_off_over_v2.quantile(0.84))
    r["max_log10_rho50_near_off_over_v2"] = float(t.log10_off_over_v2.max())
    r["median_level_shift_upper_rung"] = float(t.level_shift_median_upper_rung.median())
    r["orbits_level_shift_above_0p05_upper_rung"] = int((t.level_shift_median_upper_rung > 0.05).sum())
    r["orbits_level_shift_above_0p05_lower_rung"] = int((t.level_shift_median_lower_rung > 0.05).sum())
    rows.append(r)
t11 = pd.DataFrame(rows)
write(t11, "T11_failure_kinds_and_near_condition_by_set.csv")
print(t11.round(3).T.to_string())
