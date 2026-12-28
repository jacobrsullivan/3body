"""Simplest symbolic candidates rho = c x (mass ratio)^p x f^s, scored by leaving whole family groups out.

DEVELOPMENT DATA of campaign 1; nothing here is a test result. Every candidate is
    log10 rho = log10 c + p log10(mass ratio) + s log10(f),
fitted by least squares on the orbits of the TRAINING groups with a radius inside the ladder (each
group weighted 1 / its number of orbits, so that large groups do not decide), and scored on the group
left out: median x = median log10(rho_50 / prediction), median abs x, and the share of near pairs
right as in PROTOCOL_ROUND4 of campaign 1 (sections 2 and 8.3). Schemes:
  group       leave one of the eight family groups out
  supergroup  leave one of the five supergroups out (G02, G06, G07, G09 leave together)
  class       train only on the other groups of the same class (one heavy and two light: G05, G08, G09;
              hierarchical: G02, G06, G07, G09)
  in_sample   fit on all eight groups, score each
Writes candidates_scores.csv, candidates_summary.csv, candidates_list.csv.
"""
import os, warnings
import numpy as np
import pandas as pd
from sl_common import (load, scoring_sample, load_curves, near_pairs, right_count, best_single_radius, wls,
                       OUT, GROUPS8, HEAVY_LIGHT, HIER, FEATURES)

warnings.simplefilter("ignore")
TB = {"+1/3": 1 / 3, "+2/7": 2 / 7, "+1/2": 0.5, "-1/3": -1 / 3, "-2/7": -2 / 7, "-1/2": -0.5}


def candidates():
    c = []
    for mass in ("mu_L", "mu_min"):
        for name, p in TB.items():
            c.append({"id": f"I:{mass}^{name}", "family": "I mass only", "mass": mass, "p": p, "feat": None, "s": None, "free": 1})
        c.append({"id": f"I:{mass}^p", "family": "I mass only", "mass": mass, "p": "free", "feat": None, "s": None, "free": 2})
    for f in FEATURES:
        c.append({"id": f"II:{f}^s", "family": "II orbit quantity only", "mass": None, "p": None, "feat": f, "s": "free", "free": 2})
    for f in FEATURES:
        c.append({"id": f"III:mu_L^p x {f}^s", "family": "III mass and orbit quantity, both exponents free", "mass": "mu_L", "p": "free", "feat": f, "s": "free", "free": 3})
    for name in ("-1/3", "+1/3"):
        for f in FEATURES:
            c.append({"id": f"III:mu_L^{name} x {f}^s", "family": "III mass exponent fixed", "mass": "mu_L", "p": TB[name], "feat": f, "s": "free", "free": 2})
    c.append({"id": "IV:Hill displacement", "family": "IV fixed form", "mass": None, "p": None, "feat": "hill_disp", "s": 1.0, "free": 1})
    c.append({"id": "IV:(hier / (1+q_out)^(2/5))^s", "family": "IV fixed form", "mass": None, "p": None, "feat": "hier_q", "s": "free", "free": 2})
    c.append({"id": "IV:c / E_perp", "family": "IV fixed form", "mass": None, "p": None, "feat": "inv_Eperp", "s": 1.0, "free": 1})
    c.append({"id": "IV:(Y_peri / Y_crit)^s", "family": "IV fixed form", "mass": None, "p": None, "feat": "Y_margin", "s": "free", "free": 2})
    # the radius of rule R of campaign 1 as the orbit-derived quantity, with a correction in the mass ratio
    c.append({"id": "V:c x P_R", "family": "V rule R of campaign 1 with a correction", "mass": None, "p": None, "feat": "P_R", "s": 1.0, "free": 1})
    c.append({"id": "V:c x mu_L^-1/2 x P_R", "family": "V rule R of campaign 1 with a correction", "mass": "mu_L", "p": -0.5, "feat": "P_R", "s": 1.0, "free": 1})
    c.append({"id": "V:c x mu_L^p x P_R", "family": "V rule R of campaign 1 with a correction", "mass": "mu_L", "p": "free", "feat": "P_R", "s": 1.0, "free": 2})
    return c


def design(g, cand):
    """Returns (columns to fit, offset)."""
    cols = [np.ones(len(g))]; off = np.zeros(len(g))
    if cand["mass"]:
        lm = np.log10(g[cand["mass"]].values)
        if cand["p"] == "free":
            cols.append(lm)
        else:
            off = off + cand["p"] * lm
    if cand["feat"]:
        lf = np.log10(g[cand["feat"]].values)
        if cand["s"] == "free":
            cols.append(lf)
        else:
            off = off + cand["s"] * lf
    return np.column_stack(cols), off


def fit_predict(train, test, cand):
    Xt, ot = design(train, cand)
    ok = (train.rho50_code.values == 0) & np.all(np.isfinite(Xt), axis=1) & np.isfinite(ot)
    w = 1.0 / train.groupby("family_group").uid.transform("size").values
    b = wls(Xt[ok], train.y.values[ok] - ot[ok], w[ok])
    Xs, os_ = design(test, cand)
    return Xs @ b + os_, b


def score(test, logp, npf_by_uid, tag):
    pred = pd.Series(10 ** logp, index=test.uid.values)
    c0 = test.rho50_code.values == 0
    x = test.y.values[c0] - logp[c0]
    x = x[np.isfinite(x)]
    npf = npf_by_uid[npf_by_uid.uid.isin(set(test.uid))]
    r, n = right_count(npf, pred)
    return {"n_orbits": len(test), "n_inside_ladder": int(c0.sum()), "n_no_prediction": int((~np.isfinite(logp)).sum()),
            "median_x": float(np.median(x)) if len(x) else np.nan, "median_abs_x": float(np.median(np.abs(x))) if len(x) else np.nan,
            "near_right": r, "near_pairs": n, "share_right": r / n if n else np.nan}


def per_orbit(npf, pred, uids):
    q = npf[npf.uid.isin(set(uids))]
    p = q.uid.map(pred).values
    r = ((q.rho.values <= p) == q.good.values) & np.isfinite(p)
    d = pd.DataFrame({"uid": q.uid.values, "r": r.astype(int), "n": 1}).groupby("uid").sum()
    return d.reindex(list(uids)).fillna(0)


def main():
    s = load()
    s["hill_disp"] = np.sqrt(s.mu_min) * s.dmin_ell * (s.mu_L / 3) ** (1 / 3)
    s["hier_q"] = s.hier / (1 + s.m_outer / s.m_inner_pair) ** 0.4
    # outer pericentre / inner semi-major axis over the critical value of the remembered criterion; the factor 0.7
    # for a retrograde outer orbit is also from memory (1 - 0.3 i / 180 degrees at i = 180 degrees)
    s["Y_margin"] = s.Y_peri / (s.Y_crit_MA * np.where(s.sense < 0, 0.7, 1.0))
    S = scoring_sample(s)
    S["dec"] = S.role == "in_scope"
    main_rows = S[S.dec].copy()               # training and scoring rows of the eight groups
    extra = S[~S.dec].copy()                  # the 12 hierarchical members of N2: scored only
    cur = load_curves(S.uid)
    npf = near_pairs(cur, S.set_index("uid").rho50)
    rungs = {u: g.rho.values for u, g in cur.groupby("uid")}
    sg = dict(zip(main_rows.family_group, main_rows.family_supergroup))
    cands = candidates()
    rows = []

    def add(cid, scheme, grp, sc, b=None):
        r = {"candidate": cid, "scheme": scheme, "left_out": grp}; r.update(sc)
        if b is not None:
            r["fitted"] = " ".join(f"{v:.4g}" for v in b)
        rows.append(r)

    # baselines
    for grp in GROUPS8 + ["G08h_hier_members_of_N2"]:
        te = extra if grp.startswith("G08h") else main_rows[main_rows.family_group == grp]
        for nm, col in (("rule R of campaign 1", "P_R"), ("rule V of campaign 1", "P_V")):
            add(nm, "no fit here", grp, score(te, np.log10(te[col].values), npf, nm))
        allr = np.unique(np.concatenate([rungs[u] for u in te.uid]))
        cut, _ = best_single_radius(npf[npf.uid.isin(set(te.uid))], allr)
        add("C0: best single radius of the group itself", "fitted on the scored group", grp, score(te, np.full(len(te), np.log10(cut)), npf, "C0"), [np.log10(cut)])
    const = {"id": "one radius (constant)", "family": "baseline", "mass": None, "p": None, "feat": None, "s": None, "free": 1}
    for cand in [const] + cands:
        # in sample
        for grp in GROUPS8:
            te = main_rows[main_rows.family_group == grp]
            lp, b = fit_predict(main_rows, te, cand)
            add(cand["id"], "in_sample", grp, score(te, lp, npf, ""), b)
        # leave one group out
        for grp in GROUPS8:
            tr = main_rows[main_rows.family_group != grp]; te = main_rows[main_rows.family_group == grp]
            lp, b = fit_predict(tr, te, cand)
            add(cand["id"], "group", grp, score(te, lp, npf, ""), b)
            if grp == "G08_quasi_satellite":
                lp, _ = fit_predict(tr, extra, cand)
                add(cand["id"], "group", "G08h_hier_members_of_N2", score(extra, lp, npf, ""), b)
        # leave one supergroup out
        for grp in GROUPS8:
            tr = main_rows[main_rows.family_supergroup != sg[grp]]; te = main_rows[main_rows.family_group == grp]
            lp, b = fit_predict(tr, te, cand)
            add(cand["id"], "supergroup", grp, score(te, lp, npf, ""), b)
        # same class only
        for cls_name, cls in (("class_heavy_light", HEAVY_LIGHT), ("class_hierarchical", HIER)):
            for grp in cls:
                tr = main_rows[main_rows.family_group.isin(cls) & (main_rows.family_group != grp)]
                te = main_rows[main_rows.family_group == grp]
                lp, b = fit_predict(tr, te, cand)
                add(cand["id"], cls_name, grp, score(te, lp, npf, ""), b)
        # the 12 hierarchical members of N2, scored with a fit on the four hierarchical groups (none of them holds N2)
        lp, b = fit_predict(main_rows[main_rows.family_group.isin(HIER)], extra, cand)
        add(cand["id"], "fit_on_four_hierarchical_groups", "G08h_hier_members_of_N2", score(extra, lp, npf, ""), b)
    # intervals, by resampling the orbits of the left-out group (fitted numbers held fixed), of the
    # difference to rule R of campaign 1 on left-out N2 and N3 (scheme "group")
    rng = np.random.default_rng(20261228); Bn = 2000
    boot = []
    for grp in ("G08_quasi_satellite", "G09_resonant"):
        tr = main_rows[main_rows.family_group != grp]; te = main_rows[main_rows.family_group == grp]
        uids = list(te.uid); n = len(uids)
        ref = per_orbit(npf, pd.Series(te.P_R.values, index=te.uid.values), uids)
        xr = (te.y.values - np.log10(te.P_R.values)); c0 = te.rho50_code.values == 0
        draws = rng.integers(0, n, (Bn, n))
        for cand in [const] + cands:
            lp, _ = fit_predict(tr, te, cand)
            po = per_orbit(npf, pd.Series(10 ** lp, index=te.uid.values), uids)
            xc = te.y.values - lp
            dsh = np.empty(Bn); dax = np.empty(Bn)
            for k in range(Bn):
                i = draws[k]
                dsh[k] = (po.r.values[i].sum() - ref.r.values[i].sum()) / ref.n.values[i].sum()
                j = i[c0[i]]
                dax[k] = abs(np.nanmedian(xc[j])) - abs(np.median(xr[j]))
            boot.append({"candidate": cand["id"], "left_out": grp,
                         "share_minus_rule_R": (po.r.sum() - ref.r.sum()) / ref.n.sum(),
                         "share_diff_lo95": np.percentile(dsh, 2.5), "share_diff_hi95": np.percentile(dsh, 97.5),
                         "abs_median_x_minus_rule_R": abs(np.nanmedian(xc[c0])) - abs(np.median(xr[c0])),
                         "absx_diff_lo95": np.percentile(dax, 2.5), "absx_diff_hi95": np.percentile(dax, 97.5)})
    pd.DataFrame(boot).to_csv(os.path.join(OUT, "candidates_vs_rule_intervals.csv"), index=False, float_format="%.4g")
    sc = pd.DataFrame(rows)
    sc.to_csv(os.path.join(OUT, "candidates_scores.csv"), index=False, float_format="%.6g")
    pd.DataFrame([{k: v for k, v in c.items()} for c in [const] + cands]).rename(columns={"free": "free_numbers"}).to_csv(
        os.path.join(OUT, "candidates_list.csv"), index=False)

    # summary: one row per candidate
    base = sc[sc.scheme == "no fit here"].set_index(["candidate", "left_out"])
    def b(c, g, k):
        return base.loc[(c, g), k]
    out = []
    free = {c["id"]: c["free"] for c in [const] + cands}
    for cid, g in sc[~sc.scheme.isin(["no fit here", "fitted on the scored group", "fit_on_four_hierarchical_groups"])].groupby("candidate", sort=False):
        r = {"candidate": cid, "free_numbers": free[cid]}
        for scheme, tag in (("in_sample", "in"), ("group", "LOGO"), ("supergroup", "LOSO"), ("class_heavy_light", "HL")):
            for grp, gt in (("G08_quasi_satellite", "N2"), ("G09_resonant", "N3")):
                q = g[(g.scheme == scheme) & (g.left_out == grp)]
                if len(q):
                    r[f"{gt} {tag} median x"] = q.median_x.iloc[0]; r[f"{gt} {tag} share right"] = q.share_right.iloc[0]
        q = g[g.scheme == "class_hierarchical"]
        r["mean share right, 4 hierarchical groups, class scheme"] = q.share_right.mean()
        r["largest abs median x, 4 hierarchical groups, class scheme"] = q.median_x.abs().max()
        q = g[g.scheme == "class_heavy_light"]
        r["mean share right, 3 heavy-light groups, class scheme"] = q.share_right.mean()
        r["largest abs median x, 3 heavy-light groups, class scheme"] = q.median_x.abs().max()
        for scheme, tag in (("in_sample", "in"), ("group", "LOGO"), ("supergroup", "LOSO")):
            q = g[(g.scheme == scheme) & g.left_out.isin(GROUPS8)]
            r[f"mean share right, 8 groups, {tag}"] = q.share_right.mean()
            r[f"mean abs median x, 8 groups, {tag}"] = q.median_x.abs().mean()
            r[f"groups ahead of rule R in share, {tag}"] = int(sum(q.share_right.values > [b("rule R of campaign 1", x, "share_right") for x in q.left_out]))
        for grp, gt in (("G08_quasi_satellite", "N2"), ("G09_resonant", "N3")):
            for scheme, tag in (("group", "LOGO"), ("supergroup", "LOSO"), ("in_sample", "in")):
                q = g[(g.scheme == scheme) & (g.left_out == grp)].iloc[0]
                r[f"beats rule R on {gt}, {tag} (share and abs median x)"] = int(
                    q.share_right > b("rule R of campaign 1", grp, "share_right") and abs(q.median_x) < abs(b("rule R of campaign 1", grp, "median_x")))
        out.append(r)
    su = pd.DataFrame(out)
    su.to_csv(os.path.join(OUT, "candidates_summary.csv"), index=False, float_format="%.4g")
    pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500); pd.set_option("display.max_colwidth", 46)
    print(base.reset_index()[["candidate", "left_out", "n_orbits", "median_x", "median_abs_x", "near_right", "near_pairs", "share_right"]].round(3).to_string())
    print(sc[sc.scheme == "fitted on the scored group"][["left_out", "share_right", "fitted"]].to_string())
    cols = ["candidate", "free_numbers", "N2 in median x", "N2 in share right", "N2 LOGO median x", "N2 LOGO share right", "N2 LOSO share right",
            "N3 in median x", "N3 in share right", "N3 LOGO median x", "N3 LOGO share right", "N3 LOSO median x", "N3 LOSO share right",
            "mean share right, 8 groups, in", "mean share right, 8 groups, LOGO", "mean share right, 8 groups, LOSO"]
    v = su[cols].copy(); v.columns = ["cand", "k", "N2in x", "N2in sh", "N2lo x", "N2lo sh", "N2so sh", "N3in x", "N3in sh", "N3lo x", "N3lo sh", "N3so x", "N3so sh", "8in", "8lo", "8so"]
    print(v.round(3).to_string())
    print("candidates scored:", len(cands), "+ the constant")


if __name__ == "__main__":
    main()
