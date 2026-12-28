"""EXPLORATORY (post hoc). Figures of experiment 084 (PNG, written to figures/ beside this script).

fig1_share_curves_linearly_stable.png    share of regular neighbours against rho, strata st1..st4,
                                         primary label (top) and departure bound off (bottom)
fig2_share_curves_linearly_unstable.png  the same for un1..un5
fig3_scores_vs_rho50.png                 S0, S2, S4 against rho_50 (two labels)
fig4_mass_plane.png                      mass-plane maps of rho_50 and of S4 (sampled linearly stable orbits)
fig5_linear_departure.png                the 'departed' label against the linearised flow
fig6_predicted_radius.png                rho_50 against the predicted radius rho_S2, rho_S4
Colours: categorical slots 1 and 2 of the validated default palette (blue #257de0 = primary
label, orange #f47230 = departure bound off); one-hue blue ramp for magnitudes.
"""
import json
import math

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.colors import LinearSegmentedColormap, LogNorm  # noqa: E402

import diag_lib as dl  # noqa: E402

BLUE, ORANGE = "#257de0", "#f47230"
INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
SEQ = LinearSegmentedColormap.from_list("blue_seq", ["#cce3fd", "#84b9f3", "#338ced", "#1b64be", "#0e3d7e"])
plt.rcParams.update({"font.family": "sans-serif", "font.size": 9, "axes.edgecolor": AXIS, "axes.labelcolor": INK2,
                     "xtick.color": INK2, "ytick.color": INK2, "text.color": INK, "axes.titlesize": 9.5,
                     "axes.titlecolor": INK, "axes.spines.top": False, "axes.spines.right": False,
                     "grid.color": GRID, "grid.linewidth": 0.6, "figure.dpi": 150, "savefig.dpi": 150,
                     "legend.frameon": False})
NOTE = "Exploratory, post-hoc analysis of opening 1 (experiment 084)"


def finish(fig, name, top=0.90):
    fig.text(0.995, 0.005, NOTE, ha="right", va="bottom", fontsize=7, color=INK2)
    dl.FIG.mkdir(exist_ok=True)
    fig.savefig(dl.FIG / name, bbox_inches="tight", facecolor="white")
    plt.close(fig)
    print("wrote", name)


def share_fig(T, strata, ladder, name, title):
    fig, axes = plt.subplots(2, len(strata), figsize=(3.0 * len(strata), 5.4), sharex=True, sharey=True)
    for i, (v, col, lab) in enumerate((("primary", BLUE, "primary label (departure bound 10)"),
                                       ("departure_off", ORANGE, "departure bound off"))):
        for j, s in enumerate(strata):
            ax = axes[i, j]
            ss = [o for o in T if o["stratum"] == s]
            sh = np.array([o["o3"][v]["share"] for o in ss])
            for row in sh:
                ax.plot(ladder, row, color=col, lw=0.6, alpha=0.22)
            ax.plot(ladder, sh.mean(0), color=col, lw=2.0)
            ax.axhline(0.9, color=AXIS, lw=0.8, ls=(0, (4, 3)))
            ax.axvline(1e-4, color=AXIS, lw=0.8, ls=(0, (1, 2)))
            ax.set_xscale("log")
            ax.set_ylim(-0.03, 1.03)
            ax.grid(True, axis="y")
            ny = sum(o["o3"][v]["Y"] for o in ss)
            ax.set_title(f"{dl.STRATUM_TEXT[s]}\n{len(ss)} orbits, Y = 1 for {ny}" if i == 0 else f"Y = 1 for {ny}", loc="left")
            if j == 0:
                ax.set_ylabel(f"{lab}\nshare of 'regular' neighbours")
            if i == 1:
                ax.set_xlabel("distance rho (O3 norm)")
    axes[0, 0].text(1.15e-4, 0.03, "Y distance", fontsize=7, color=INK2, rotation=90, va="bottom")
    axes[0, -1].text(0.09, 0.915, "Y level 0.9", fontsize=7, color=INK2, ha="right", va="bottom")
    fig.suptitle(title + "  (thin: one orbit; thick: mean over the orbits of the stratum; N = 2,000 periods)", x=0.01, ha="left",
                 fontsize=10.5)
    fig.tight_layout(rect=(0, 0.01, 1, 0.95))
    finish(fig, name)


def main():
    T = dl.load_table()
    cfg = dl.cfg()
    ladder = np.array(cfg["o3"]["rho_ladder"])
    st = [o for o in T if o["verdict"] == "stable"]
    lin = {r["id"]: r for r in json.loads((dl.OUT / "linear_departure.json").read_text())["orbits"]}
    N = dl.load_neigh()
    share_fig(T, ("st1", "st2", "st3", "st4"), ladder, "fig1_share_curves_linearly_stable.png",
              "Linearly stable strata: share of regular neighbours against distance")
    share_fig(T, ("un1", "un2", "un3", "un4", "un5"), ladder, "fig2_share_curves_linearly_unstable.png",
              "Linearly unstable strata: share of regular neighbours against distance")

    # ---- fig 3: S0, S2, S4 against rho_50
    from scipy import stats
    fig, axes = plt.subplots(2, 3, figsize=(11.5, 7.0), sharey=True)
    for i, (v, col, lab) in enumerate((("primary", BLUE, "primary label"), ("departure_off", ORANGE, "departure bound off"))):
        y = np.array([o["o3"][v]["rho50"] for o in st])
        cen = np.array([o["o3"][v]["rho50_code"] == -1 for o in st])
        for j, (key, nm) in enumerate((("S0_margin", "S0 (linear margin)"), ("S2_twist_reach", "S2 (twist reach)"),
                                       ("S4_combined", "S4 = min(S2, S3), registered candidate"))):
            ax = axes[i, j]
            x = np.array([o["scores"][key] for o in st])
            ax.scatter(x[~cen], y[~cen], s=16, color=col, edgecolor="white", linewidth=0.5, label="rho_50 inside the ladder")
            ax.scatter(x[cen], y[cen], s=22, marker="v", facecolor="white", edgecolor=col, linewidth=1.0,
                       label="share below 1/2 already at 1e-5 (censored)")
            ax.set_xscale("log")
            ax.set_yscale("log")
            ax.grid(True)
            r = stats.spearmanr(x, y).statistic
            ax.set_title(f"{nm}\nSpearman {r:.3f}, n = {len(x)}, censored {int(cen.sum())}" if i == 0
                         else f"Spearman {r:.3f}, censored {int(cen.sum())}", loc="left")
            if j == 0:
                ax.set_ylabel(f"{lab}\nmeasured rho_50 (O3 norm)")
            if i == 1:
                ax.set_xlabel(nm.split(" (")[0].split(" =")[0] + (" (scale-free action)" if j else " (stability-index units)"))
        axes[i, 1].legend(loc="lower right", fontsize=7.5, handletextpad=0.3)
    fig.suptitle("Graded scores against the measured regular radius rho_50, 141 linearly stable sampled orbits", x=0.01, ha="left",
                 fontsize=10.5)
    fig.tight_layout(rect=(0, 0.01, 1, 0.95))
    finish(fig, "fig3_scores_vs_rho50.png")

    # ---- fig 4: mass plane
    fam = np.load(dl.OUT / "family_labels.npz")
    fig, axes = plt.subplots(1, 3, figsize=(14.5, 5.2), sharex=True, sharey=True)
    m1 = np.array([o["masses"][0] for o in st])
    m2 = np.array([o["masses"][1] for o in st])
    panels = (("rho_50, primary label", np.array([o["o3"]["primary"]["rho50"] for o in st]),
               np.array([o["o3"]["primary"]["rho50_code"] == -1 for o in st])),
              ("rho_50, departure bound off", np.array([o["o3"]["departure_off"]["rho50"] for o in st]),
               np.array([o["o3"]["departure_off"]["rho50_code"] == -1 for o in st])),
              ("S4 (scale-free action)", np.array([o["scores"]["S4_combined"] for o in st]), np.zeros(len(st), bool)))
    stab = fam["verdict"] == 1
    for ax, (nm, val, cen) in zip(axes, panels):
        ax.scatter(fam["m1"][stab], fam["m2"][stab], s=0.3, color="#efefef", marker="s", rasterized=True, linewidths=0)
        norm = LogNorm(vmin=np.percentile(val[~cen], 2), vmax=val[~cen].max())
        sc = ax.scatter(m1[~cen], m2[~cen], c=val[~cen], cmap=SEQ, norm=norm, s=26, edgecolor="white", linewidth=0.5)
        if cen.any():
            ax.scatter(m1[cen], m2[cen], s=26, marker="v", facecolor="white", edgecolor=INK2, linewidth=0.9,
                       label="rho_50 below the ladder (censored)")
            ax.legend(loc="upper left", fontsize=7.5, handletextpad=0.2)
        cb = fig.colorbar(sc, ax=ax, shrink=0.85, pad=0.02)
        cb.outline.set_visible(False)
        ax.set_title(nm, loc="left")
        ax.set_xlabel("m1  (m3 = 1)")
        ax.set_xlim(0.795, 1.105)
        ax.set_ylim(0.695, 1.205)
    axes[0].set_ylabel("m2")
    axes[0].text(0.90, 0.705, "grey: linearly stable orbits of the family (13,315 of 135,445)", fontsize=7.5, color=INK2, va="bottom")
    fig.suptitle("Mass plane: measured regular radius and S4 of the 141 sampled linearly stable orbits", x=0.01, ha="left", fontsize=10.5)
    fig.tight_layout(rect=(0, 0.01, 1, 0.95))
    finish(fig, "fig4_mass_plane.png")

    # ---- fig 5: linear departure
    amp = N["excursion"] / N["excursion_first"]
    mm, ll = [], []
    px, py = [], []
    for o in st:
        m = (N["orbit"] == o["index"]) & (N["rho_index"] == 0)
        order = np.argsort(N["k"][m])
        meas, lab = amp[m][order], N["label_departure_off"][m][order]
        ln = np.array(lin[o["id"]]["actual"]["amp_lin_2000"])
        ok = np.isfinite(meas) & (lab == 0)
        mm += list(meas[ok])
        ll += list(ln[ok])
        m2_ = (N["orbit"] == o["index"]) & (N["rho_index"] <= 1) & (N["label_departure_off"] == 0)
        if m2_.sum() >= 16:
            px.append(lin[o["id"]]["fresh"]["share_above_10"])
            py.append(float((amp[m2_] > 10).mean()))
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.8))
    ax = axes[0]
    ax.scatter(ll, mm, s=5, color=BLUE, alpha=0.35, linewidths=0, rasterized=True)
    lim = [1, 400]
    ax.plot(lim, lim, color=INK2, lw=0.8)
    ax.axhline(10, color=AXIS, lw=0.8, ls=(0, (4, 3)))
    ax.axvline(10, color=AXIS, lw=0.8, ls=(0, (4, 3)))
    ax.text(11, 1.15, "departure bound 10", fontsize=7, color=INK2, rotation=90, va="bottom")
    ax.set_xscale("log")
    ax.set_yscale("log")
    ax.set_xlim(lim)
    ax.set_ylim(lim)
    ax.grid(True)
    ax.set_xlabel("amplification predicted by the linearised flow")
    ax.set_ylabel("measured amplification (frozen run, rho = 1e-5)")
    ax.set_title(f"One point per neighbour ({len(mm)} neighbours of 141 orbits)\nline: equality", loc="left")
    ax = axes[1]
    ax.scatter(px, py, s=18, color=BLUE, edgecolor="white", linewidth=0.5)
    ax.plot([0, 1], [0, 1], color=INK2, lw=0.8)
    ax.axvline(0.1, color=AXIS, lw=0.8, ls=(0, (4, 3)))
    ax.text(0.11, 0.97, "0.1: Y = 1 impossible beyond", fontsize=7, color=INK2, va="top")
    ax.grid(True)
    ax.set_xlabel("share of draws with linear amplification above 10 (512 fresh draws)")
    ax.set_ylabel("measured share labelled 'departed' (rho <= 3e-5)")
    ax.set_title(f"One point per orbit ({len(px)} orbits)\nline: equality", loc="left")
    fig.suptitle("The label 'departed' at small distance is reproduced by the linearised flow (linearly stable orbits)", x=0.01,
                 ha="left", fontsize=10.5)
    fig.tight_layout(rect=(0, 0.01, 1, 0.94))
    finish(fig, "fig5_linear_departure.png")

    # ---- fig 6: predicted radius
    fig, axes = plt.subplots(2, 2, figsize=(9.5, 8.6), sharex=True, sharey=True)
    for i, (v, col, lab) in enumerate((("primary", BLUE, "primary label"), ("departure_off", ORANGE, "departure bound off"))):
        for j, (key, nm) in enumerate((("S2_twist_reach", "rho_S2"), ("S4_combined", "rho_S4"))):
            ax = axes[i, j]
            x = np.array([math.sqrt(o["scores"][key] * o["action_unit"] / (2 * math.pi * o["kappa"]["kappa_tot"])) for o in st])
            y = np.array([o["o3"][v]["rho50"] for o in st])
            cen = np.array([o["o3"][v]["rho50_code"] == -1 for o in st])
            ax.scatter(x[~cen], y[~cen], s=16, color=col, edgecolor="white", linewidth=0.5, label="rho_50 inside the ladder")
            ax.scatter(x[cen], y[cen], s=22, marker="v", facecolor="white", edgecolor=col, linewidth=1.0, label="censored below the ladder")
            lim = [3e-7, 3e-2]
            ax.plot(lim, lim, color=INK2, lw=0.8)
            ax.plot(lim, [2 * t for t in lim], color=AXIS, lw=0.7, ls=(0, (4, 3)))
            ax.plot(lim, [0.5 * t for t in lim], color=AXIS, lw=0.7, ls=(0, (4, 3)))
            ax.axhline(1e-4, color=AXIS, lw=0.8, ls=(0, (1, 2)))
            ax.axvline(1e-4, color=AXIS, lw=0.8, ls=(0, (1, 2)))
            ax.set_xscale("log")
            ax.set_yscale("log")
            ax.set_xlim(lim)
            ax.set_ylim(lim)
            ax.grid(True)
            r = np.log10(y[~cen] / x[~cen])
            ax.set_title(f"{nm}: median rho_50 / {nm} = {10 ** np.median(r):.2f}, scatter x{10 ** r.std(ddof=1):.2f} (1 sd)", loc="left")
            if j == 0:
                ax.set_ylabel(f"{lab}\nmeasured rho_50 (O3 norm)")
            if i == 1:
                ax.set_xlabel(f"predicted radius {nm} = sqrt(S T|H| / (2 pi kappa_tot))")
        axes[i, 0].legend(loc="upper left", fontsize=7.5, handletextpad=0.3)
    axes[0, 1].text(2.5e-2, 4.5e-7, "solid: equality; dashed: factor 2; dotted: Y distance 1e-4", fontsize=7, color=INK2, ha="right", va="bottom")
    fig.suptitle("Measured regular radius against the radius predicted in absolute units (no fitted number)", x=0.01, ha="left",
                 fontsize=10.5)
    fig.tight_layout(rect=(0, 0.01, 1, 0.95))
    finish(fig, "fig6_predicted_radius.png")


if __name__ == "__main__":
    main()
