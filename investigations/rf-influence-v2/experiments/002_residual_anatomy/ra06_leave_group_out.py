"""T15, T16: a short, fixed list of variants of the rule of campaign 1, each scored on every family
group with the group left out of the fit, next to the in-sample score. The list is a diagnosis of
where the rule fails (the cap or the base radius), not a search for a new rule.
DEVELOPMENT DATA; nothing here is a test result."""
import numpy as np
import pandas as pd
from ra_common import load_orbits, analysis_sample, load_curves, write, GROUPS, spearman

d = load_orbits()
u = analysis_sample(d).reset_index(drop=True)
c = load_curves()
c = c[(c.measurement == "main") & (c.horizon == 2000) & c.uid.isin(u.uid)]

# near pairs: (orbit, rung) with abs(log10(rung / rho_50)) at most 0.5 (protocol of round 4, section 2)
near = c.merge(u[["uid", "rho50"]], on="uid")
near = near[np.abs(np.log10(near.rho / near.rho50)) <= 0.5 + 1e-12].copy()
near["half"] = (near.n_regular / near.n) >= 0.5
near_by_uid = {k: (g.rho.to_numpy(), g.half.to_numpy()) for k, g in near.groupby("uid")}


def near_right(uids, lp):
    right = tot = 0
    for uid, p in zip(uids, lp):
        rho, half = near_by_uid[uid]
        right += int(((rho <= 10 ** p) == half).sum())
        tot += len(rho)
    return right, tot


def best_single(uids):
    cands = np.unique(np.concatenate([near_by_uid[k][0] for k in uids]))
    best = 0
    for cut in list(cands * 1.0001) + [cands.min() * 0.5]:
        r, t = near_right(uids, np.full(len(uids), np.log10(cut)))
        best = max(best, r)
    return best


# check of the near-pair arithmetic against REPORT_round4.md section 4 (185 and 181 of 255; 185 and 183 of 256)
chk = {}
for s in ("N2", "N3"):
    t = u[u.set == s]
    chk[s] = (near_right(t.uid, np.log10(t.P_R)), near_right(t.uid, np.log10(t.P_V)), best_single(list(t.uid)))
print("near pairs right, form R / form V / best single radius:", chk)
assert chk["N2"][0] == (185, 255) and chk["N2"][1] == (181, 255) and chk["N2"][2] == 218
assert chk["N3"][0] == (185, 256) and chk["N3"][1] == (183, 256) and chk["N3"][2] == 201

LC_GRID = np.concatenate([np.arange(-2.0, 2.5001, 0.01), [np.inf]])


def group_medians(t, lp, unit):
    return np.array([np.median((t.lr - lp)[t[unit] == g]) for g in sorted(t[unit].unique())])


def fit_shift(t, lbase, unit):
    """log10 k with median over the units of the unit medians of log10(rho50 / (k base)) = 0."""
    return float(np.median(group_medians(t, lbase, unit)))


def fit_cap(t, lbase, unit):
    best, arg = None, None
    for lc in LC_GRID:
        lp = np.minimum(lbase, lc - t.lE) if np.isfinite(lc) else lbase
        v = np.mean(np.abs(group_medians(t, lp, unit)))
        if best is None or v < best - 1e-12:
            best, arg = v, lc
    return arg


VARIANTS = {
    "F0R: form R as registered, min(rho_geo, 1.41 / E_perp)": ("none", lambda t, p: np.log10(t.P_R)),
    "F0V: form V as registered, min(rho_res, 1.41 / E_perp)": ("none", lambda t, p: np.log10(t.P_V)),
    "F1R: rho_geo alone (the cap left out)": ("none", lambda t, p: t.lgeo),
    "F1V: rho_res alone (the cap left out)": ("none", lambda t, p: t.lres),
    "F2: rho_S2 (closed form of rounds 1 and 2)": ("none", lambda t, p: t.lS2),
    "F3R: min(rho_geo, c / E_perp), c fitted": ("capR", lambda t, p: np.minimum(t.lgeo, p - t.lE) if np.isfinite(p) else t.lgeo),
    "F3V: min(rho_res, c / E_perp), c fitted": ("capV", lambda t, p: np.minimum(t.lres, p - t.lE) if np.isfinite(p) else t.lres),
    "F4: one radius for every orbit, fitted": ("const", lambda t, p: np.full(len(t), p)),
    "F5: c / E_perp alone, c fitted": ("capalone", lambda t, p: p - t.lE),
    "F6R: k x form R, k fitted": ("kR", lambda t, p: np.log10(t.P_R) + p),
    "F6V: k x form V, k fitted": ("kV", lambda t, p: np.log10(t.P_V) + p),
}


def fit(kind, t, unit):
    if kind == "none":
        return 0.0
    if kind == "capR":
        return fit_cap(t, t.lgeo, unit)
    if kind == "capV":
        return fit_cap(t, t.lres, unit)
    if kind == "const":
        return fit_shift(t, np.zeros(len(t)), unit)
    if kind == "capalone":
        return fit_shift(t, -t.lE, unit)
    if kind == "kR":
        return fit_shift(t, np.log10(t.P_R), unit)
    if kind == "kV":
        return fit_shift(t, np.log10(t.P_V), unit)


def score(t, lp):
    x = (t.lr - lp).to_numpy()
    r, tot = near_right(t.uid, np.asarray(lp))
    b = best_single(list(t.uid))
    return dict(n=len(t), median_x=float(np.median(x)), x_p16=float(np.percentile(x, 16)), x_p84=float(np.percentile(x, 84)),
                median_abs_x=float(np.median(np.abs(x))), spearman_with_rho50=spearman(t.lr, lp) if np.std(lp) > 0 else np.nan,
                near_pairs=tot, near_pairs_right=r, share_near_pairs_right=r / tot,
                share_minus_best_single_radius_of_the_group=(r - b) / tot)


rows = []
for unit in ("family_group", "family_supergroup"):
    units = sorted(u[unit].unique())
    for name, (kind, pred) in VARIANTS.items():
        p_all = fit(kind, u, unit)
        for g in units:
            te = u[u[unit] == g]
            tr = u[u[unit] != g]
            p_out = fit(kind, tr, unit)
            so = score(te, pred(te, p_out))
            si = score(te, pred(te, p_all))
            rows.append(dict(grouping=unit, variant=name, fitted_constants=0 if kind == "none" else 1, left_out=g,
                             constant_fitted_without_the_group=(10 ** p_out if kind != "none" else np.nan),
                             constant_fitted_on_all_groups=(10 ** p_all if kind != "none" else np.nan),
                             **{"out_" + k: v for k, v in so.items()},
                             **{"in_" + k: v for k, v in si.items() if k not in ("n", "near_pairs")}))
t15 = pd.DataFrame(rows)
write(t15, "T15_variants_leave_group_out_per_group.csv")

rows = []
for (unit, name), t in t15.groupby(["grouping", "variant"], sort=False):
    r = dict(grouping=unit, variant=name, fitted_constants=int(t.fitted_constants.iloc[0]), groups=len(t))
    for side in ("out", "in"):
        r[side + "_groups_with_abs_median_x_at_most_0p25"] = int((t[side + "_median_x"].abs() <= 0.25).sum())
        r[side + "_largest_abs_median_x"] = float(t[side + "_median_x"].abs().max())
        r[side + "_mean_abs_median_x"] = float(t[side + "_median_x"].abs().mean())
        r[side + "_mean_share_near_pairs_right"] = float(t[side + "_share_near_pairs_right"].mean())
        r[side + "_lowest_share_near_pairs_right"] = float(t[side + "_share_near_pairs_right"].min())
        r[side + "_mean_spearman"] = float(t[side + "_spearman_with_rho50"].mean())
        r[side + "_lowest_spearman"] = float(t[side + "_spearman_with_rho50"].min())
        r[side + "_groups_at_least_0p03_above_best_single_radius"] = int((t[side + "_share_minus_best_single_radius_of_the_group"] >= 0.03).sum())
    rows.append(r)
t16 = pd.DataFrame(rows)
write(t16, "T16_variants_leave_group_out_summary.csv")
pd.set_option("display.width", 280)
print("variants:", len(VARIANTS), "groupings: 2")
print(t16[t16.grouping == "family_group"].drop(columns=["grouping", "groups"]).round(3).T.to_string())
s = t15[(t15.grouping == "family_group")]
print(s.pivot(index="variant", columns="left_out", values="out_median_x").round(3).to_string())
print(s.pivot(index="variant", columns="left_out", values="out_share_near_pairs_right").round(3).to_string())
print(s.pivot(index="variant", columns="left_out", values="constant_fitted_without_the_group").round(3).to_string())
s = t15[(t15.grouping == "family_supergroup")]
print(s.pivot(index="variant", columns="left_out", values="out_median_x").round(3).to_string())
