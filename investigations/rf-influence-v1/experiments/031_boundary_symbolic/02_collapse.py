"""Step 2: does the verdict, the margin or an index collapse onto ONE combination of the masses?

For each candidate one-variable u(m1, m2, m3):
  fvu(Q | u)   fraction of the variance of Q left unexplained by the best function of u alone,
               estimated with 100 equal-count bins of u (0 = perfect collapse, 1 = none)
  acc_1d       balanced accuracy of the best verdict rule that reads u alone (majority per bin;
               an upper bound for any formula in u alone, optimistic because fitted in-sample)
  bnd_spread   spread of u along each active boundary piece divided by the spread of u over the
               family (robust: 16-84 percentile half-widths). 0 = the piece is a level set of u.
Also scans the one-parameter families u = cos(phi) log m1 + sin(phi) log m2 (power products)
and u = cos(phi) mu1 + sin(phi) mu2 (linear in mass fractions), reporting the best angle.
Two-variable structure: additive models Q ~ F(u1) + G(u2) by backfitting (the mass plane is
two-dimensional, so any two independent variables determine Q exactly; additivity is the test).

Outputs: results/031_boundary_symbolic/collapse_one_variable.csv, collapse_scan.csv,
collapse_additive.csv; figures fig02_collapse.png
"""
from common import *  # noqa: F401,F403
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

NB = 100


def bins_of(u):
    r = pd.Series(u).rank(method="first").values
    return np.minimum((r - 1) * NB // len(u), NB - 1).astype(int)


def fvu(q, u):
    b = bins_of(u)
    s = pd.DataFrame(dict(q=q, b=b)).groupby("b").q
    within = float(((q - s.transform("mean")) ** 2).sum())
    return within / float(((q - q.mean()) ** 2).sum())


def acc_1d(y, u):
    b = bins_of(u)
    maj = pd.DataFrame(dict(y=y, b=b)).groupby("b").y.transform("mean") > 0.5
    return balanced_accuracy(y, maj)


def spread(x):
    lo, hi = np.percentile(x, [16, 84])
    return 0.5 * (hi - lo)


def backfit(q, u1, u2, iters=30):
    b1, b2 = bins_of(u1), bins_of(u2)
    f1 = np.zeros(NB); f2 = np.zeros(NB); mu = q.mean()
    for _ in range(iters):
        r = q - mu - f2[b2]
        f1 = np.bincount(b1, r, NB) / np.maximum(np.bincount(b1, minlength=NB), 1)
        r = q - mu - f1[b1]
        f2 = np.bincount(b2, r, NB) / np.maximum(np.bincount(b2, minlength=NB), 1)
    res = q - mu - f1[b1] - f2[b2]
    return float((res ** 2).sum() / ((q - mu) ** 2).sum()), mu + f1[b1] + f2[b2]


def main():
    df = add_features(load_table())
    df["g_hi"] = 2 - df.rho_hi
    df["g_lo"] = 2 + df.rho_lo
    df["q_out"] = df.m1 / (df.m2 + df.m3)
    df["f_in"] = df.m2 / (df.m2 + df.m3)
    df["s3_over_s2"] = df.sigma3 / df.sigma2
    df["m1_times_M"] = df.m1 * df.M                 # the two motifs of the P2 searches (added after step 6)
    df["m1_over_sigma2"] = df.m1 / df.sigma2
    bp = add_features(pd.read_csv(RES / "boundary_points.csv").assign(m3=1.0))
    bp["q_out"] = bp.m1 / (bp.m2 + 1); bp["f_in"] = bp.m2 / (bp.m2 + 1); bp["s3_over_s2"] = bp.sigma3 / bp.sigma2
    bp["m1_times_M"] = bp.m1 * bp.M; bp["m1_over_sigma2"] = bp.m1 / bp.sigma2
    act = bp[bp.active]
    cands = ["m1", "m2", "mu1", "mu2", "mu3", "sigma2", "sigma3", "s3_over_s2", "q12", "q_out", "f_in",
             "s12", "p12", "red12", "m1_times_M", "m1_over_sigma2"]
    Q = ["margin", "g_hi", "g_lo", "a", "b"]
    rows = []
    for c in cands:
        r = dict(variable=c)
        for q in Q:
            r[f"fvu_{q}"] = fvu(df[q].values, df[c].values)
        r["acc_1d"] = acc_1d(df.stable.values, df[c].values)
        fam = spread(df[c].values)
        for piece in ("T", "PD"):
            r[f"bnd_spread_{piece}"] = spread(act[act.piece == piece][c].values) / fam
        r["bnd_spread_all"] = spread(act[c].values) / fam
        rows.append(r)
    one = pd.DataFrame(rows)
    one.to_csv(RES / "collapse_one_variable.csv", index=False, float_format="%.4g")
    print(one.to_string(float_format=lambda x: f"{x:.3f}"))

    # one-parameter scans
    rows = []
    for fam_name, x1, x2, b1, b2 in (("log m1, log m2", df.l1.values, df.l2.values, act.l1.values, act.l2.values),
                                      ("mu1, mu2", df.mu1.values, df.mu2.values, act.mu1.values, act.mu2.values),
                                      ("m1, m2", df.m1.values, df.m2.values, act.m1.values, act.m2.values)):
        for phi in np.deg2rad(np.arange(0, 180, 2.0)):
            u = np.cos(phi) * x1 + np.sin(phi) * x2
            ub = np.cos(phi) * b1 + np.sin(phi) * b2
            r = dict(family=fam_name, phi_deg=float(np.rad2deg(phi)), acc_1d=acc_1d(df.stable.values, u),
                     bnd_spread_all=spread(ub) / spread(u))
            for q in Q:
                r[f"fvu_{q}"] = fvu(df[q].values, u)
            rows.append(r)
    scan = pd.DataFrame(rows)
    scan.to_csv(RES / "collapse_scan.csv", index=False, float_format="%.4g")
    print("\nbest angle per family and criterion")
    for fam_name, g in scan.groupby("family"):
        for crit, asc in (("acc_1d", False), ("fvu_margin", True), ("fvu_g_hi", True), ("fvu_g_lo", True),
                          ("fvu_a", True), ("fvu_b", True), ("bnd_spread_all", True)):
            best = g.sort_values(crit, ascending=asc).iloc[0]
            print(f"  {fam_name:16s} {crit:15s} phi = {best.phi_deg:5.1f} deg  value = {best[crit]:.4f}")

    # additive two-variable models
    rows = []
    pairs = [("m1", "m2"), ("l1", "l2"), ("mu1", "mu2"), ("mu1", "mu3"), ("q_out", "f_in"), ("sigma2", "sigma3"),
             ("s12", "q12"), ("mu1", "f_in")]
    for u1, u2 in pairs:
        r = dict(u1=u1, u2=u2)
        for q in Q:
            f, pred = backfit(df[q].values, df[u1].values, df[u2].values)
            r[f"fvu_{q}"] = f
            if q in ("margin",):
                r["bacc_sign_margin"] = balanced_accuracy(df.stable.values, pred > 0)
            if q == "g_hi":
                phi_ = pred
            if q == "g_lo":
                r["bacc_sign_both"] = balanced_accuracy(df.stable.values, (phi_ > 0) & (pred > 0))
        rows.append(r)
    add = pd.DataFrame(rows)
    add.to_csv(RES / "collapse_additive.csv", index=False, float_format="%.4g")
    print("\nadditive models F(u1) + G(u2), in-sample")
    print(add.to_string(float_format=lambda x: f"{x:.4f}"))

    # figure: margin and indices against the four most promising single variables
    best4 = list(one.sort_values("acc_1d", ascending=False).variable[:4])
    fig, ax = plt.subplots(3, 4, figsize=(18, 11))
    sub = df.sample(12000, random_state=0)
    for j, c in enumerate(best4):
        for i, (q, lim) in enumerate((("margin", (-3, 0.2)), ("g_hi", (-.12, .12)), ("g_lo", (-6, 4)))):
            ax[i, j].scatter(sub[c], sub[q], s=1, c=sub.stable, cmap="coolwarm_r", alpha=.5)
            ax[i, j].axhline(0, color="k", lw=.5); ax[i, j].set_ylim(*lim)
            ax[i, j].set_xlabel(c); ax[i, j].set_ylabel(q)
            ax[i, j].set_title(f"{q} vs {c}: unexplained share {one.set_index('variable').loc[c, 'fvu_' + q]:.2f}", fontsize=9)
    fig.tight_layout(); fig.savefig(FIG / "fig02_collapse.png", dpi=100)


if __name__ == "__main__":
    main()
