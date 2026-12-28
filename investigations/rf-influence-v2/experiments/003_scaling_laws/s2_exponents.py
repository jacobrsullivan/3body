"""Which power of the mass ratio do the measured radii give, within and across families?

DEVELOPMENT DATA of campaign 1; nothing here is a test result. Least squares of log10 rho_50 (radius
at which half of the neighbours are regular over 2,000 periods) on log10 of mass ratios; 95 % intervals
by resampling orbits (4,000 resamples, within family group for pooled fits; seed 20261228).
Writes results/003_scaling_laws/exponents.csv and scale_check.csv.
"""
import os, warnings
import numpy as np
import pandas as pd
from sl_common import load, OUT, HEAVY_LIGHT, HIER, GROUPS8

warnings.simplefilter("ignore")
B = 4000
TEXTBOOK = {"1/3": 1 / 3, "2/7": 2 / 7, "1/2": 1 / 2}
rng = np.random.default_rng(20261228)


def fit(X, y):
    A = np.column_stack([np.ones(len(y))] + X)
    b, *_ = np.linalg.lstsq(A, y, rcond=None)
    r = y - A @ b
    return b, 1 - r.var() / y.var(), r.std(ddof=A.shape[1]) if len(y) > A.shape[1] else np.nan


def run(sample, g, model, terms, ycol="y", strata=None, ratio=None):
    """terms: list of (name, array). strata: group labels for intercepts and stratified resampling."""
    y = g[ycol].values
    X = [np.asarray(v, float) for _, v in terms]
    if strata is not None:
        lev = sorted(set(strata))
        dummies = [(np.asarray(strata) == l).astype(float) for l in lev[1:]]
    else:
        dummies = []
    ok = np.isfinite(y) & np.all([np.isfinite(x) for x in X], axis=0)
    y = y[ok]; X = [x[ok] for x in X]; D = [x[ok] for x in dummies]
    st = np.asarray(strata)[ok] if strata is not None else None
    n = len(y)
    if n < len(X) + len(D) + 4 or any(np.std(x) == 0 for x in X):
        return []
    b, r2, sd = fit(X + D, y)
    idx_by = [np.where(st == l)[0] for l in sorted(set(st))] if st is not None else [np.arange(n)]
    bs = np.empty((B, len(X))); rat = np.empty(B)
    for k in range(B):
        i = np.concatenate([rng.choice(ix, len(ix)) for ix in idx_by])
        try:
            bb = fit([x[i] for x in X + D], y[i])[0]
        except Exception:
            bb = np.full(len(X) + len(D) + 1, np.nan)
        bs[k] = bb[1:1 + len(X)]
        if ratio:
            rat[k] = bb[1 + ratio[0]] / bb[1 + ratio[1]]
    rows = []
    for j, (name, _) in enumerate(terms):
        lo, hi = np.nanpercentile(bs[:, j], [2.5, 97.5])
        row = {"sample": sample, "n": n, "model": model, "term": name, "slope": b[1 + j], "lo95": lo, "hi95": hi,
               "R2": r2, "resid_sd_dex": sd, "sd_y_dex": y.std(ddof=1), "range_of_term_decades": float(np.ptp(X[j]))}
        if name.startswith("log10 mu") or name.startswith("log10 m_"):
            for k_, v in TEXTBOOK.items():
                row[f"+{k_} inside"] = int(lo <= v <= hi); row[f"-{k_} inside"] = int(lo <= -v <= hi)
            row["0 inside"] = int(lo <= 0 <= hi)
        rows.append(row)
    if ratio:
        lo, hi = np.nanpercentile(rat, [2.5, 97.5])
        row = {"sample": sample, "n": n, "model": model, "term": f"ratio {terms[ratio[0]][0]} / {terms[ratio[1]][0]}",
               "slope": b[1 + ratio[0]] / b[1 + ratio[1]], "lo95": lo, "hi95": hi, "R2": r2, "resid_sd_dex": sd,
               "sd_y_dex": y.std(ddof=1)}
        for k_, v in TEXTBOOK.items():
            row[f"+{k_} inside"] = int(lo <= v <= hi); row[f"-{k_} inside"] = int(lo <= -v <= hi)
        row["0 inside"] = int(lo <= 0 <= hi)
        rows.append(row)
    return rows


def main():
    s = load()
    base = s[s.role.isin(["in_scope", "hierarchical_in_scope"]) & (s.n_periods == 2000) & (s.rho50_code == 0)].copy()
    base["lmu"] = np.log10(base.mu_L); base["lf"] = np.log10(base.f_light)
    base["lmmin"] = np.log10(base.mu_min); base["lmmid"] = np.log10(base.mu_mid)
    # displacement of the lightest body, in units of the largest pair distance, that rho_50 corresponds to
    base["y_phys"] = np.log10(base.rho50 * base.ell * np.sqrt(base.m_total / base.m_l) / base.r_max)
    abar = 0.5 * (base.a_hm + base.a_hl)
    base["ldLL"] = np.log10(base.r_ml_min / abar)
    base["lhier"] = np.log10(base.hier)
    dec = base.role == "in_scope"
    samples = {
        "G05 Lagrange: L + devL + K": base[base.family_group == "G05_lagrange"],
        "  set L": base[base.set == "L"], "  set devL": base[base.set == "devL"], "  set K": base[base.set == "K"],
        "G08 quasi-satellite: N2 deciding": base[(base.set == "N2") & dec],
        "  N2 deciding + pilot pN2": base[(base.family_group == "G08_quasi_satellite") & dec],
        "G09 resonant: N3": base[base.set == "N3"],
        "  N3 + pilot pN3": base[base.family_group == "G09_resonant"],
        "  N3 + pN3, 2:1": base[(base.family_group == "G09_resonant") & (base.lab_resonance == "2:1")],
        "  N3 + pN3, 3:1": base[(base.family_group == "G09_resonant") & (base.lab_resonance == "3:1")],
        "  N3 + pN3, 3:2": base[(base.family_group == "G09_resonant") & (base.lab_resonance == "3:2")],
        "G02 case1: D + devD": base[base.family_group == "G02_case1"],
        "G06 hier. retrograde: H + devH": base[base.family_group == "G06_hier_retro"],
        "G07 hier. prograde: U + U4 + devUp": base[base.family_group == "G07_hier_pro"],
        "G08 hierarchical members of N2 + pN2": base[(base.family_group == "G08_quasi_satellite") & ~dec],
        "G03 case2": base[base.family_group == "G03_case2"],
        "G01 opened": base[base.family_group == "G01_opened"],
    }
    rows = []
    for name, g in samples.items():
        rows += run(name, g, "A: mu", [("log10 mu_L", g.lmu)])
        rows += run(name, g, "B: mu + share of lightest", [("log10 mu_L", g.lmu), ("log10 f_light", g.lf)])
        rows += run(name, g, "C: two masses", [("log10 mu_mid", g.lmmid), ("log10 mu_min", g.lmmin)])
        rows += run(name, g, "D: mu, physical displacement of the lightest body", [("log10 mu_L", g.lmu)], ycol="y_phys")
        fam = g.family_group.iloc[0] if len(g) else ""
        if fam == "G05_lagrange":
            rows += run(name, g, "E: mu + family labels", [("log10 mu_L", g.lmu), ("e", g.lab_e)])
        if fam == "G08_quasi_satellite" and g.lab_eps_in.notna().all():
            rows += run(name, g, "E: mu + family labels", [("log10 mu_L", g.lmu), ("abs eps_in", g.lab_eps_in.abs()), ("sign eps_in", np.sign(g.lab_eps_in))])
            rows += run(name, g, "E2: labels m_in, m_out", [("log10 m_in", np.log10(g.lab_m_in)), ("log10 m_out", np.log10(g.lab_m_out))])
        if fam == "G09_resonant":
            terms = [("log10 mu_L", g.lmu), ("abs eps_in", g.lab_eps_in.abs())]
            if g.lab_resonance.nunique() > 1:
                terms += [("is 3:1", (g.lab_resonance == "3:1").astype(float)), ("is 3:2", (g.lab_resonance == "3:2").astype(float))]
            rows += run(name, g, "E: mu + family labels", terms)
            rows += run(name, g, "E2: labels m_in, m_out", [("log10 m_in", np.log10(g.lab_m_in)), ("log10 m_out", np.log10(g.lab_m_out))])
        if fam in ("G06_hier_retro", "G07_hier_pro"):
            rows += run(name, g, "E: mu + family labels", [("log10 mu_L", g.lmu), ("log10 X", np.log10(g.lab_X))])
        rows += run(name, g, "F: mu + light-pair distance (Hill test: ratio = -1/3)",
                    [("log10 mu_L", g.lmu), ("log10 (d_LL / a)", g.ldLL)], ratio=(0, 1))
        rows += run(name, g, "G: mu + hierarchy ratio", [("log10 mu_L", g.lmu), ("log10 hier", g.lhier)])
        if g.x_R.notna().sum() > 8:
            rows += run(name, g, "H: residual x_R of rule R of campaign 1 on mu", [("log10 mu_L", g.lmu)], ycol="x_R")
            g2 = g.assign(lcap=np.log10(g.rho50 * g.E_perp))
            rows += run(name, g2, "I: log10(rho_50 x E_perp) on mu (the cap constant the data would need)", [("log10 mu_L", g2.lmu)], ycol="lcap")
            g3 = g.assign(lE=np.log10(g.E_perp), lP=np.log10(g.P_R))
            rows += run(name, g3, "J: log10 E_perp on mu", [("log10 mu_L", g3.lmu)], ycol="lE")
            rows += run(name, g3, "K: log10 P_R (predicted radius of rule R) on mu", [("log10 mu_L", g3.lmu)], ycol="lP")
    pools = {
        "POOLED one heavy, two light (G05, G08 deciding, G09), own intercept per group": (base[base.family_group.isin(HEAVY_LIGHT) & dec], True),
        "POOLED one heavy, two light, ONE intercept": (base[base.family_group.isin(HEAVY_LIGHT) & dec], False),
        "POOLED hierarchical supergroup (G02, G06, G07, G09), own intercept per group": (base[base.family_group.isin(HIER)], True),
        "POOLED hierarchical supergroup, ONE intercept": (base[base.family_group.isin(HIER)], False),
        "POOLED all eight groups, own intercept per group": (base[(base.P_R.notna() | base.stage.eq("pilot")) & base.family_group.isin(GROUPS8)], True),
        "POOLED all eight groups, ONE intercept": (base[(base.P_R.notna() | base.stage.eq("pilot")) & base.family_group.isin(GROUPS8)], False),
    }
    for name, (g, own) in pools.items():
        st = g.family_group.values
        if own:
            rows += run(name, g, "A: mu", [("log10 mu_L", g.lmu)], strata=st)
            rows += run(name, g, "C: two masses", [("log10 mu_mid", g.lmmid), ("log10 mu_min", g.lmmin)], strata=st)
            rows += run(name, g, "D: mu, physical displacement of the lightest body", [("log10 mu_L", g.lmu)], ycol="y_phys", strata=st)
            rows += run(name, g, "F: mu + light-pair distance (Hill test: ratio = -1/3)", [("log10 mu_L", g.lmu), ("log10 (d_LL / a)", g.ldLL)], strata=st, ratio=(0, 1))
            rows += run(name, g, "G: mu + hierarchy ratio", [("log10 mu_L", g.lmu), ("log10 hier", g.lhier)], strata=st)
            rows += run(name, g, "H: residual x_R of rule R of campaign 1 on mu", [("log10 mu_L", g.lmu)], ycol="x_R", strata=st)
        else:
            # one intercept, but resampling still within groups (the interval ignores that groups are few)
            y = g.copy(); y["_st"] = st
            rr = []
            for model, terms, yc in [("A: mu", [("log10 mu_L", g.lmu)], "y"),
                                     ("D: mu, physical displacement of the lightest body", [("log10 mu_L", g.lmu)], "y_phys"),
                                     ("G: mu + hierarchy ratio", [("log10 mu_L", g.lmu), ("log10 hier", g.lhier)], "y"),
                                     ("H: residual x_R of rule R of campaign 1 on mu", [("log10 mu_L", g.lmu)], "x_R")]:
                rr += run(name, g, model, terms, ycol=yc)
            rows += rr
    out = pd.DataFrame(rows)
    out.to_csv(os.path.join(OUT, "exponents.csv"), index=False, float_format="%.6g")
    # scale check: ell^2 against the Kepler estimate sum m_i a_i^2 (1 + 1.5 e_i^2) / M for the two lighter bodies
    hl = s[s.family_group.isin(HEAVY_LIGHT) & s.a_hm.notna()].copy()
    est = np.sqrt((hl.m_m * hl.a_hm ** 2 * (1 + 1.5 * hl.e_hm ** 2) + hl.m_l * hl.a_hl ** 2 * (1 + 1.5 * hl.e_hl ** 2)) / hl.m_total)
    hl["ell_over_kepler_estimate"] = hl.ell / est
    hl["ell_here_over_ell"] = hl.ell_here / hl.ell
    chk = hl.groupby("set").agg(n=("uid", "size"), ratio_min=("ell_over_kepler_estimate", "min"),
                                ratio_median=("ell_over_kepler_estimate", "median"), ratio_max=("ell_over_kepler_estimate", "max"),
                                ell_recomputed_over_stored_min=("ell_here_over_ell", "min"),
                                ell_recomputed_over_stored_max=("ell_here_over_ell", "max"))
    chk.to_csv(os.path.join(OUT, "scale_check.csv"), float_format="%.6g")
    pd.set_option("display.width", 250); pd.set_option("display.max_rows", 500); pd.set_option("display.max_colwidth", 70)
    q = out[out.model.str.startswith(("J:", "K:"))]
    print(q[["sample", "n", "model", "slope", "lo95", "hi95", "R2"]].round(3).to_string())
    print(chk)


if __name__ == "__main__":
    main()
