"""Step 1: map of the development family (liliao_large / roadmap_case2).

Run:  .env/bin/python experiments/030_boundary_surrogate/s01_map.py      (about 1 minute)
Outputs (results/030_boundary_surrogate/):
  map_summary.json      counts, boundary pieces, smoothness numbers, all-data fit table
  fig_map.png           verdict, the two indices, a, b, instability type in the (m2, m1) plane
  fig_cuts.png          a, b and the two indices along lines of constant m2 and constant m1
  fig_alldata_fit.png   error of a least-squares polynomial fitted to ALL points (a smoothness
                        measure, not a prediction score) against degree, per variable set
"""
import json
import sys
import pathlib

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))
import bs_lib as L  # noqa: E402
from rfi import labels as rfi_labels  # noqa: E402


def main():
    t = L.load_table()
    m1, m2, a, b, mg, st = t["m1"], t["m2"], t["a"], t["b"], t["margin"], t["stable"]
    rhi, rlo = t["rho_hi"], t["rho_lo"]
    N = len(m1)
    S = {"n_orbits": N, "n_stable": int(st.sum()), "n_unstable": int((~st).sum())}

    # the vectorised margin formula equals the library's, and equals the stored margin
    chk = np.array([rfi_labels.margin_two_pairs(float(x), float(y)) for x, y in zip(a[:2000], b[:2000])])
    S["margin_formula_check"] = {"max_abs_diff_vs_rfi_first2000": float(np.abs(chk - L.margin_two_pairs(a[:2000], b[:2000])).max()),
                                 "max_abs_diff_vs_stored_margin": float(np.abs(L.margin_two_pairs(a, b) - mg).max())}

    # indices
    disc = a * a - 4 * (b - 2)
    S["indices"] = {
        "complex_pairs": int((np.abs(t["rho1_im"]) > 0).sum()),
        "disc_min": float(disc.min()), "disc_max": float(disc.max()),
        "rho_hi_range": [float(rhi.min()), float(rhi.max())],
        "rho_lo_range": [float(rlo.min()), float(rlo.max())],
        "a_range": [float(a.min()), float(a.max())], "b_range": [float(b.min()), float(b.max())],
        "stable_margin_max": float(mg[st].max()),
        "stable_margin_quantiles_5_50_95": [float(q) for q in np.quantile(mg[st], [0.05, 0.5, 0.95])],
        "unstable_margin_quantiles_5_50_95": [float(q) for q in np.quantile(mg[~st], [0.05, 0.5, 0.95])],
        "unstable_only_rho_hi_gt_2": int(((rhi > 2) & (rlo >= -2)).sum()),
        "unstable_only_rho_lo_lt_m2": int(((rhi <= 2) & (rlo < -2)).sum()),
        "unstable_both": int(((rhi > 2) & (rlo < -2)).sum()),
    }
    S["margin_strata_counts"] = [
        {"lo": lo, "hi": hi, "stable": int((st & (np.abs(mg) >= lo) & (np.abs(mg) < hi)).sum()),
         "unstable": int((~st & (np.abs(mg) >= lo) & (np.abs(mg) < hi)).sum())}
        for lo, hi in zip(L.MARGIN_BINS[:-1], L.MARGIN_BINS[1:])]

    # boundary pieces: which index crosses which threshold on each stable/unstable grid edge
    g = L.Grid(m1, m2)
    e = g.edges[st[g.edges[:, 0]] != st[g.edges[:, 1]]]
    s_hi = (rhi[e[:, 0]] < 2) != (rhi[e[:, 1]] < 2)
    s_lo = (rlo[e[:, 0]] > -2) != (rlo[e[:, 1]] > -2)
    mid = np.column_stack([(m1[e[:, 0]] + m1[e[:, 1]]) / 2, (m2[e[:, 0]] + m2[e[:, 1]]) / 2])
    S["boundary"] = {
        "n_edges": int(len(e)),
        "rho_hi_crosses_plus2_only": int((s_hi & ~s_lo).sum()),
        "rho_lo_crosses_minus2_only": int((~s_hi & s_lo).sum()),
        "both_cross_on_the_edge": int((s_hi & s_lo).sum()),
        "neither": int((~s_hi & ~s_lo).sum()),
        "plus2_piece_m2_range": [float(mid[s_hi & ~s_lo, 1].min()), float(mid[s_hi & ~s_lo, 1].max())],
        "plus2_piece_m1_range": [float(mid[s_hi & ~s_lo, 0].min()), float(mid[s_hi & ~s_lo, 0].max())],
        "minus2_piece_m2_range": [float(mid[~s_hi & s_lo, 1].min()), float(mid[~s_hi & s_lo, 1].max())],
        "minus2_piece_m1_range": [float(mid[~s_hi & s_lo, 0].min()), float(mid[~s_hi & s_lo, 0].max())],
        "collision_of_indices_piece": 0 if disc.min() > 0 else None,
    }
    # corner: catalogue point nearest to rho_hi = 2 and rho_lo = -2 together
    k = int(np.argmin(np.abs(rhi - 2) / 0.1 + np.abs(rlo + 2) / 10))
    S["boundary"]["corner_nearest_point"] = {"m1": float(m1[k]), "m2": float(m2[k]),
                                             "rho_hi": float(rhi[k]), "rho_lo": float(rlo[k])}
    # catalogue points that lie on the edge of the region where orbits exist
    nb = sum((g.index[g.i1 + d1, g.i2 + d2] >= 0).astype(int)
             for d1, d2 in ((1, 0), (-1, 0), (0, 1), (0, -1)))
    edge = nb < 4
    S["existence_edge"] = {"n_points": int(edge.sum()), "stable_on_edge": int((edge & st).sum()),
                           "unstable_on_edge": int((edge & ~st).sum())}

    # smoothness: grid differences
    def gridded(v):
        G = np.full(g.index.shape, np.nan)
        G[g.i1, g.i2] = v
        return G
    sm = {}
    for name, v in (("a", a), ("b", b), ("rho_hi", rhi), ("rho_lo", rlo), ("margin", mg)):
        G = gridded(v)
        d2 = np.abs(G[2:, :] - 2 * G[1:-1, :] + G[:-2, :])
        d4 = np.abs(G[4:, :] - 4 * G[3:-1, :] + 6 * G[2:-2, :] - 4 * G[1:-3, :] + G[:-4, :])
        hi = g.i1.max() // 2
        sm[name] = {"range": float(np.nanmax(G) - np.nanmin(G)),
                    "abs_2nd_diff_m1_median": float(np.nanmedian(d2)),
                    "abs_2nd_diff_m1_p99": float(np.nanquantile(d2, 0.99)),
                    "abs_2nd_diff_m1_max": float(np.nanmax(d2)),
                    "abs_4th_diff_m1_median_upper_half": float(np.nanmedian(d4[hi:, :])),
                    "abs_4th_diff_m1_max_upper_half": float(np.nanmax(d4[hi:, :]))}
    S["smoothness_grid_differences"] = sm

    # smoothness: least-squares polynomial fitted to ALL points (not a prediction score)
    fits = []
    idx = np.arange(N)
    for vs in ("m", "sqrtm", "logm", "frac", "sym"):
        X = L.Normaliser(vs, m1, m2)(m1, m2)
        for d in (2, 4, 6, 8, 10, 12, 16, 20, 24):
            for target in ("ab", "rho", "margin"):
                P = L.PolyModel(d).fit(X, L.target_matrix(t, target, idx)).predict(X)
                sc, ah, bh = L.decide(target, P)
                row = {"varset": vs, "degree": d, "terms": L.n_terms(d), "target": target,
                       "wrong_verdicts": int(((sc > 0) != st).sum())}
                if ah is not None:
                    row.update({"rms_a": float(np.sqrt(np.mean((ah - a) ** 2))),
                                "rms_b": float(np.sqrt(np.mean((bh - b) ** 2))),
                                "max_a": float(np.abs(ah - a).max())})
                else:
                    row.update({"rms_margin": float(np.sqrt(np.mean((sc - mg) ** 2)))})
                fits.append(row)
    S["alldata_polynomial_fits"] = fits
    (L.RES / "map_summary.json").write_text(json.dumps(S, indent=1))

    # ---- figures
    fig, ax = plt.subplots(2, 3, figsize=(17, 9.5))

    def sc(ax_, c, title, **kw):
        s = ax_.scatter(m2, m1, c=c, s=1.2, marker="s", linewidths=0, **kw)
        ax_.set_title(title)
        ax_.set_xlabel("m2")
        ax_.set_ylabel("m1")
        return s
    cat = np.where(st, 0, np.where((rhi > 2) & (rlo < -2), 3, np.where(rhi > 2, 1, 2)))
    from matplotlib.colors import ListedColormap
    cm = ListedColormap(["#2a78d6", "#f2a23a", "#3a9a4a", "#b04a4a"])
    s = sc(ax[0, 0], cat, "type: 0 linearly stable; 1 only rho_hi > 2; 2 only rho_lo < -2; 3 both", cmap=cm, vmin=-0.5, vmax=3.5)
    plt.colorbar(s, ax=ax[0, 0], ticks=[0, 1, 2, 3])
    plt.colorbar(sc(ax[0, 1], 2 - rhi, "2 - rho_hi (zero line: rho = +2 boundary)", cmap="RdBu", vmin=-0.05, vmax=0.05), ax=ax[0, 1])
    plt.colorbar(sc(ax[0, 2], rlo + 2, "rho_lo + 2 (zero line: rho = -2 boundary)", cmap="RdBu", vmin=-4, vmax=4), ax=ax[0, 2])
    plt.colorbar(sc(ax[1, 0], a, "a = rho_1 + rho_2", cmap="viridis"), ax=ax[1, 0])
    plt.colorbar(sc(ax[1, 1], b, "b = rho_1 rho_2 + 2", cmap="viridis"), ax=ax[1, 1])
    plt.colorbar(sc(ax[1, 2], np.sign(mg) * np.log10(1 + np.abs(mg) / 1e-3), "signed margin, sign * log10(1 + |margin| / 1e-3)", cmap="RdBu", vmin=-4.5, vmax=4.5), ax=ax[1, 2])
    fig.suptitle("Development family liliao_large/roadmap_case2: 35,895 orbits, m3 = 1 (Labeller A, rung 0)")
    plt.tight_layout()
    plt.savefig(HERE / "fig_map.png", dpi=110)
    plt.close()

    fig, ax = plt.subplots(2, 4, figsize=(19, 8.5))
    for m2v in (0.5, 1, 2, 5, 10, 15, 20, 30):
        k = np.isclose(m2, m2v)
        o = np.argsort(m1[k])
        for j, v in enumerate((a, b, 2 - rhi, rlo)):
            ax[0, j].plot(m1[k][o], v[k][o], label=f"m2 = {m2v}")
    for m1v in (0.2, 0.5, 1, 2, 4, 7, 10, 15):
        k = np.isclose(m1, m1v)
        o = np.argsort(m2[k])
        for j, v in enumerate((a, b, 2 - rhi, rlo)):
            ax[1, j].plot(m2[k][o], v[k][o], label=f"m1 = {m1v}")
    for i in range(2):
        for j, nm in enumerate(("a", "b", "2 - rho_hi", "rho_lo")):
            ax[i, j].set_xscale("log")
            ax[i, j].set_title(nm)
            ax[i, j].set_xlabel("m1" if i == 0 else "m2")
            ax[i, j].grid(alpha=0.3)
        ax[i, 0].legend(fontsize=7)
        ax[i, 2].axhline(0, color="k", lw=0.6)
        ax[i, 3].axhline(-2, color="k", lw=0.6)
    plt.tight_layout()
    plt.savefig(HERE / "fig_cuts.png", dpi=110)
    plt.close()

    fig, ax = plt.subplots(1, 2, figsize=(12, 4.6))
    for vs, col in zip(("m", "sqrtm", "logm", "frac", "sym"), ("C0", "C1", "C2", "C3", "C4")):
        for target, ls in (("ab", "-"), ("rho", "--")):
            rows = [r for r in fits if r["varset"] == vs and r["target"] == target]
            ax[0].semilogy([r["terms"] for r in rows], [r["rms_a"] for r in rows], ls, color=col, marker="o", ms=3, label=f"{vs}, target {target}")
            ax[1].semilogy([r["terms"] for r in rows], [max(r["wrong_verdicts"], 0.5) for r in rows], ls, color=col, marker="o", ms=3)
    ax[0].set_xlabel("terms per coefficient (total degree 2 to 24)")
    ax[0].set_ylabel("RMS error of a over all 35,895 orbits")
    ax[1].set_xlabel("terms per coefficient")
    ax[1].set_ylabel("wrong verdicts out of 35,895")
    ax[0].legend(fontsize=7)
    for x in ax:
        x.grid(alpha=0.3)
    fig.suptitle("Polynomial fitted to ALL points by least squares: a smoothness measure, not a prediction score")
    plt.tight_layout()
    plt.savefig(HERE / "fig_alldata_fit.png", dpi=110)
    plt.close()
    print(json.dumps({k: v for k, v in S.items() if k != "alldata_polynomial_fits"}, indent=1))


if __name__ == "__main__":
    main()
