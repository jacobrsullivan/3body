"""Step 0: join masses with labeller A's output, locate index crossings, draw the maps.

Outputs (results/031_boundary_symbolic/):
  dev_table.csv        one row per orbit: masses, period, (a, b), indices, margin, verdict
  boundary_points.csv  linear-interpolated zero crossings of g_hi = 2 - rho_hi and
                       g_lo = 2 + rho_lo between neighbouring grid points (step 0.1), with a
                       flag `active` = the crossing separates verdicts (other index inside (-2, 2))
Figures (experiments/031_boundary_symbolic/figures/): fig00_maps.png
"""
from common import *  # noqa: F401,F403
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def crossings(df, col, other):
    out = []
    d = df.copy()
    d["i1"] = np.round(d.m1 * 10).astype(int)
    d["i2"] = np.round(d.m2 * 10).astype(int)
    for by, along in (("i1", "i2"), ("i2", "i1")):
        for k, g in d.groupby(by):
            g = g.sort_values(along)
            v, idx, o = g[col].values, g[along].values, g[other].values
            for j in range(len(v) - 1):
                if idx[j + 1] - idx[j] == 1 and v[j] * v[j + 1] < 0:
                    t = v[j] / (v[j] - v[j + 1])
                    pos = (idx[j] + t) / 10
                    oth = o[j] + t * (o[j + 1] - o[j])
                    out.append(dict(m1=k / 10 if by == "i1" else pos, m2=pos if by == "i1" else k / 10,
                                    scan_along="m2" if along == "i2" else "m1", index=col,
                                    dindex_dmass=(v[j + 1] - v[j]) / 0.1, other_g=oth, active=bool(oth > 0)))
    return pd.DataFrame(out)


def main():
    df = build_table()
    df.to_csv(TABLE, index=False, float_format="%.17g")
    df["g_hi"] = 2 - df.rho_hi
    df["g_lo"] = 2 + df.rho_lo
    assert np.abs(df.margin - np.minimum(df.g_hi, df.g_lo)).max() < 1e-9  # no complex pairs, gap never binds
    b = pd.concat([crossings(df, "g_hi", "g_lo"), crossings(df, "g_lo", "g_hi")], ignore_index=True)
    b["piece"] = np.where(b["index"] == "g_hi", np.where(b.m1 < 1.5, "T_left", "T"), "PD")
    b.to_csv(RES / "boundary_points.csv", index=False, float_format="%.10g")
    print("orbits", len(df), df.verdict.value_counts().to_dict())
    print("complex pairs:", int((df.rho_im > 0).sum()), " min index gap:", float((df.rho_hi - df.rho_lo).min()))
    print(b.groupby(["piece", "active"]).agg(n=("m1", "size"), m1min=("m1", "min"), m1max=("m1", "max"),
                                              m2min=("m2", "min"), m2max=("m2", "max")).to_string())
    act = b[b.active]
    fig, ax = plt.subplots(1, 3, figsize=(17, 5.6))
    s = ax[0].scatter(df.m1, df.m2, c=df.stable, s=1.2, marker="s", cmap="coolwarm_r", alpha=.5)
    for piece, c in (("T", "k"), ("PD", "g"), ("T_left", "0.5")):
        q = b[b.piece == piece]
        ax[0].plot(q.m1, q.m2, ".", ms=1.5, color=c, label={"T": "rho_hi = +2", "PD": "rho_lo = -2", "T_left": "rho_hi = +2 (inside unstable region)"}[piece])
    ax[0].legend(fontsize=8); ax[0].set_title("verdict (blue: linearly stable in the plane; red: unstable)")
    s = ax[1].scatter(df.m1, df.m2, c=df.g_hi, s=1.2, marker="s", cmap="RdBu", vmin=-.08, vmax=.08)
    plt.colorbar(s, ax=ax[1]); ax[1].set_title("g_hi = 2 - rho_hi")
    s = ax[2].scatter(df.m1, df.m2, c=df.g_lo, s=1.2, marker="s", cmap="RdBu", vmin=-3, vmax=3)
    plt.colorbar(s, ax=ax[2]); ax[2].set_title("g_lo = 2 + rho_lo")
    for a_ in ax:
        a_.set_xlabel("m1 (outer body)"); a_.set_ylabel("m2 (inner pair is 2, 3; m3 = 1)")
    fig.tight_layout(); fig.savefig(FIG / "fig00_maps.png", dpi=110)
    print("corner (active T meets active PD):", act.loc[(act.piece == "T")].m2.max(), act.loc[(act.piece == "PD")].m2.min())


if __name__ == "__main__":
    main()
