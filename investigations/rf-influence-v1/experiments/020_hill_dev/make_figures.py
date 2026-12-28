"""Experiment 020: figures from the study outputs (static PNG, light surface).

    .env/bin/python experiments/020_hill_dev/make_figures.py

Writes experiments/020_hill_dev/fig_accuracy_vs_K.png and fig_kmin_vs_rhythm.png.
Needs results/020_hill_dev/study__*.jsonl; integrates nothing.
"""
import pathlib
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import analyse as an  # noqa: E402

INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
SERIES = {"0.0": ("#257de0", "plain time"), "1.0": ("#f47230", "clock p = 1"), "1.5": ("#00b894", "clock p = 1.5")}
plt.rcParams.update({"font.size": 9, "axes.edgecolor": GRID, "axes.labelcolor": INK2, "xtick.color": INK2,
                     "ytick.color": INK2, "text.color": INK, "axes.spines.top": False, "axes.spines.right": False,
                     "figure.facecolor": "white", "axes.facecolor": "white"})


def accuracy_figure(data, use):
    subs = [s for s in an.ORDER if s in use and sum(an.truth(r) for r in use[s]) >= 5
            and sum(not an.truth(r) for r in use[s]) >= 5]
    fig, axes = plt.subplots(1, len(subs), figsize=(3.3 * len(subs), 3.2), sharey=True, squeeze=False)
    x = np.arange(len(an.KX))
    for ax, sub in zip(axes[0], subs):
        for p, (col, name) in SERIES.items():
            ba = [an.confusion(use[sub], p, K, weighted=(sub == "case2"))["ba"] for K in an.KX]
            ax.plot(x, ba, color=col, lw=2, marker="o", ms=3.5, label=name)
        ax.axhline(0.5, color=INK2, lw=0.8, ls=(0, (2, 2)))
        ax.axvline(an.KX.index("64") + 0.5, color=GRID, lw=1)
        ns = sum(an.truth(r) for r in use[sub])
        ax.set_title(f"{sub}{' (re-weighted)' if sub == 'case2' else ''}\n{ns} stable, {len(use[sub]) - ns} unstable",
                     fontsize=9, color=INK, loc="left")
        ax.set_xticks(x)
        ax.set_xticklabels(an.KX, rotation=90, fontsize=7)
        ax.set_xlabel("K, tidal harmonics read")
        ax.set_ylim(0.4, 1.02)
        ax.grid(axis="y", color=GRID, lw=0.6)
        ax.set_axisbelow(True)
    axes[0][0].set_ylabel("balanced accuracy of the verdict")
    axes[0][0].text(0.2, 0.505, "any constant rule", fontsize=7, color=INK2, va="bottom")
    axes[0][-1].text(an.KX.index("64") + 0.3, 0.42, "K of the task list", fontsize=7, color=INK2, ha="right")
    axes[0][-1].text(an.KX.index("64") + 0.7, 0.42, "extra K", fontsize=7, color=INK2)
    axes[0][0].legend(frameon=False, fontsize=8, loc="lower right")
    fig.suptitle("Verdict of the exact Floquet problem of the K-truncated tidal field, scored against the label\n"
                 "(development tier; label = monodromy route in double precision)", fontsize=10, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.90))
    fig.savefig(HERE / "fig_accuracy_vs_K.png", dpi=160)
    plt.close(fig)


def kmin_figure(data, use):
    def drawable(sub):
        rows = [r for r in use[sub] if an.truth(r) and an.k_min(r, "1.5", an.KX) is not None]
        return sum(1 for r in rows if an.k_min(r, "1.5", an.KX) < an.CENS and np.isfinite(an.k_pow(r, "1.5")))

    subs = [s for s in an.ORDER if s in use and drawable(s) >= 5]      # panels need at least five points
    fig, axes = plt.subplots(1, len(subs), figsize=(3.3 * len(subs), 3.3), squeeze=False)
    rng = np.random.default_rng(0)
    p = "1.5"
    for ax, sub in zip(axes[0], subs):
        rows = [r for r in use[sub] if an.truth(r) and an.k_min(r, p, an.KX) is not None]
        km = np.array([an.k_min(r, p, an.KX) for r in rows], dtype=float)
        k9 = np.array([an.k_pow(r, p) for r in rows])
        good = (km < an.CENS) & np.isfinite(k9)
        jit = np.exp(rng.normal(0, 0.03, good.sum()))
        ax.scatter(k9[good] * jit, np.maximum(km[good], 0.7) * np.exp(rng.normal(0, 0.03, good.sum())), s=14,
                   color="#257de0", alpha=0.45, lw=0)
        lim = (0.6, 400)
        ax.plot(lim, lim, color=INK2, lw=0.8, label="K_min = K_90")
        ax.plot(lim, [2 * v for v in lim], color=INK2, lw=0.8, ls=(0, (2, 2)), label="K_min = 2 K_90")
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_xlim(*lim)
        ax.set_ylim(*lim)
        ncens = int((km >= an.CENS).sum())
        nnok = int(((km < an.CENS) & ~np.isfinite(k9)).sum())
        ax.set_title(f"{sub}: {int(good.sum())} of {len(rows)} label-stable orbits", fontsize=9, color=INK, loc="left")
        ax.text(0.97, 0.04, f"not drawn: {ncens} with K_min > 256,\n{nnok} whose table has not decayed by k = 64",
                transform=ax.transAxes, fontsize=6.5, color=INK2, ha="right", va="bottom")
        ax.set_xlabel("K_90: harmonics holding 90 % of the\ntable's oscillating power (clock 1.5)")
        ax.grid(color=GRID, lw=0.6)
        ax.set_axisbelow(True)
    axes[0][0].set_ylabel("K_min: smallest K from which\nthe verdict stays correct (clock 1.5)")
    axes[0][0].legend(frameon=False, fontsize=7.5, loc="upper left")
    fig.suptitle("Harmonics the verdict needs against the harmonics that carry the table's power", fontsize=10,
                 x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(HERE / "fig_kmin_vs_rhythm.png", dpi=160)
    plt.close(fig)


if __name__ == "__main__":
    data = an.load()
    use = {s: [r for r in rows if an.usable(r)] for s, rows in data.items()}
    accuracy_figure(data, use)
    kmin_figure(data, use)
    print("wrote", HERE / "fig_accuracy_vs_K.png", HERE / "fig_kmin_vs_rhythm.png")
