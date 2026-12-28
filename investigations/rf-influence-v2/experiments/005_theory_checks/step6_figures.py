"""Step 6. Figures (PNG, matplotlib, light surface). DEVELOPMENT data in every panel.

One hue per panel where possible; family groups are told apart by panel or by row, never by a
colour alone. Colours: the first slots of a categorical palette checked for colour-vision
deficiency (blue #257de0, orange #f47230, aqua #00b894, yellow #f2a600); text in #191919 / #666666.
"""
from __future__ import annotations

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker
import numpy as np
import pandas as pd

import theory_lib as T
from step2_scores import table
from step2b_two_term import design, wfit
from step4_horizon_laws import HS, LAWS, RUNS

BLUE, ORANGE, AQUA, YELLOW = "#257de0", "#f47230", "#00b894", "#f2a600"
INK, INK2, GRID = "#191919", "#666666", "#e3e3e3"
plt.rcParams.update({"font.size": 9, "axes.edgecolor": INK2, "axes.labelcolor": INK, "text.color": INK,
                     "xtick.color": INK2, "ytick.color": INK2, "axes.spines.top": False,
                     "axes.spines.right": False, "figure.facecolor": "white", "axes.facecolor": "white",
                     "savefig.dpi": 160})
NAMES = {"G01_opened": "G01 opened catalogue family", "G02_case1": "G02 catalogue, case 1",
         "G03_case2": "G03 catalogue, case 2", "G05_lagrange": "G05 elliptic Lagrange",
         "G06_hier_retro": "G06 hierarchical, retrograde", "G07_hier_pro": "G07 hierarchical, prograde",
         "G08_quasi_satellite": "G08 quasi-satellite (N2)", "G09_resonant": "G09 resonant (N3)"}


def fig1(m):
    """x = log10(measured / predicted) by family group, for four radii."""
    groups = sorted(m[T.GROUP].unique())
    lo = {}
    for g in groups:   # two-term model, coefficients from the other groups
        te = m[m[T.GROUP] == g]
        b = wfit(m[m[T.GROUP] != g], ["rho_res", "rho_h3"], T.GROUP)
        lo[g] = te.log_rho50.values - design(te, ["rho_res", "rho_h3"]) @ b
    panels = [("Rule of campaign 1, form V:\nmin(rho_res, 1.41 / E_perp)", lambda s, g: np.log10(s.rho50 / s.P_V)),
              ("Its base radius alone:\nrho_res (no cap)", lambda s, g: np.log10(s.rho50 / s.rho_res)),
              ("Closed form of rounds 1-2:\nrho_S2 (no fitted constant)", lambda s, g: np.log10(s.rho50 / s.rho_S2)),
              ("Two-term power law, coefficients\nfrom the OTHER groups", lambda s, g: lo[g])]
    fig, axes = plt.subplots(1, 4, figsize=(13, 4.6), sharey=True)
    rng = np.random.default_rng(0)
    for ax, (title, fn) in zip(axes, panels):
        ax.axvspan(-0.25, 0.25, color="#f1f1f1", zorder=0)
        ax.axvline(0, color=INK2, lw=0.8, zorder=1)
        for i, g in enumerate(groups):
            s = m[m[T.GROUP] == g]
            x = np.asarray(fn(s, g))
            ax.scatter(x, i + rng.uniform(-0.28, 0.28, len(x)), s=5, color=BLUE, alpha=0.35, lw=0, zorder=2)
            med = np.median(x)
            ax.plot([med, med], [i - 0.38, i + 0.38], color=INK, lw=2, zorder=3)
            ax.text(1.02, i, f"{med:+.2f}", transform=ax.get_yaxis_transform(), va="center", fontsize=8, color=INK)
        ax.set_title(title, fontsize=9, loc="left")
        ax.set_xlim(-1.1, 1.1)
        ax.set_xlabel("log10(measured radius / predicted radius)")
        ax.grid(axis="x", color=GRID, lw=0.6)
        ax.set_axisbelow(True)
    axes[0].set_yticks(range(len(groups)))
    axes[0].set_yticklabels([NAMES[g] for g in groups])
    axes[0].invert_yaxis()
    fig.suptitle("Measured radius rho_50 (regular over 2,000 periods) against four predicted radii, by family group. "
                 "Development data.\nOne dot per orbit; black bar and number: median; grey band: within 0.25 decades.",
                 x=0.01, ha="left", fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.93), w_pad=3.0)
    fig.savefig(T.FIG / "fig1_x_by_group.png")
    plt.close(fig)


def fig2(m):
    """The constant each orbit 'wants' in c / E_perp, against the share of the light masses."""
    groups = ["G05_lagrange", "G08_quasi_satellite", "G09_resonant"]
    fig, axes = plt.subplots(1, 3, figsize=(11.5, 4.0), sharey=True)
    for ax, g in zip(axes, groups):
        s = m[m[T.GROUP] == g]
        c = s.rho50 * s.E_perp
        b = s.cap_binds_V == 1
        ax.scatter(s.mu_light[b], c[b], s=16, color=BLUE, lw=0, label="cap below rho_res (the cap is the prediction)")
        ax.scatter(s.mu_light[~b], c[~b], s=16, facecolors="none", edgecolors=BLUE, lw=0.8,
                   label="cap above rho_res")
        k = np.polyfit(np.log10(s.mu_light), np.log10(c), 1)
        xs = np.array([s.mu_light.min(), s.mu_light.max()])
        ax.plot(xs, 10 ** np.polyval(k, np.log10(xs)), color=INK, lw=1.2)
        ax.text(0.97, 0.95, f"slope {k[0]:+.2f}", transform=ax.transAxes, ha="right", va="top", fontsize=9)
        ax.axhline(1.41, color=ORANGE, lw=1.5)
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.xaxis.set_minor_formatter(matplotlib.ticker.NullFormatter())
        ax.set_xticks([t for t in (0.003, 0.01, 0.03, 0.1) if xs[0] * 0.8 <= t <= xs[1] * 1.25])
        ax.xaxis.set_major_formatter(matplotlib.ticker.FormatStrFormatter("%g"))
        ax.set_title(NAMES[g], fontsize=9, loc="left")
        ax.set_xlabel("share of the two light masses in the total mass")
        ax.grid(color=GRID, lw=0.6)
        ax.set_axisbelow(True)
    axes[0].set_ylabel("measured radius x E_perp\n(the constant the orbit would need)")
    axes[0].legend(fontsize=7.5, frameon=False, loc="lower left")
    fig.suptitle("The constant that c / E_perp would need is not one number: it falls with the light masses in each "
                 "group of one heavy and two light bodies.\nOrange line: 1.41, the constant of campaign 1. Black line: least-squares fit. Development data.", x=0.01, ha="left", fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.90))
    fig.savefig(T.FIG / "fig2_cap_constant_vs_light_mass.png")
    plt.close(fig)


def fig3(m):
    """Size of the next terms at the measured radius, and cap / rho_res, by group."""
    groups = sorted(m[T.GROUP].unique())
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.3), sharey=True)
    rng = np.random.default_rng(1)
    specs = [(m.rho50 * m.h2_max * np.sqrt(m.kappa_exact),
              "measured radius / rho_h2\n(above 1: the quadratic terms of the normalising change of\nvariables exceed the linear ones at the measured radius)"),
             (m.cap / m.rho_res, "cap / rho_res\n(below 1: the cap 1.41 / E_perp is the prediction of form V)")]
    for ax, (v, lab) in zip(axes, specs):
        ax.axvline(1, color=INK2, lw=0.8)
        for i, g in enumerate(groups):
            x = v[m[T.GROUP] == g].values
            ax.scatter(x, i + rng.uniform(-0.28, 0.28, len(x)), s=5, color=BLUE, alpha=0.35, lw=0)
            med = np.median(x)
            ax.plot([med, med], [i - 0.38, i + 0.38], color=INK, lw=2)
            ax.text(1.02, i, f"{med:.3g}", transform=ax.get_yaxis_transform(), va="center", fontsize=8)
        ax.set_xscale("log")
        ax.set_xlabel(lab)
        ax.grid(axis="x", color=GRID, lw=0.6)
        ax.set_axisbelow(True)
    axes[0].set_yticks(range(len(groups)))
    axes[0].set_yticklabels([NAMES[g] for g in groups])
    axes[0].invert_yaxis()
    fig.suptitle("Where N2 and N3 differ from the families the rule was built on: not in the size of the next terms "
                 "(left), but in the cap (right).\nDevelopment data. One dot per orbit; black bar and number: median.",
                 x=0.01, ha="left", fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.9), w_pad=3.0)
    fig.savefig(T.FIG / "fig3_next_terms_and_cap_by_group.png")
    plt.close(fig)


def fig4():
    h = pd.read_csv(T.HORIZON)
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.2))
    cols = {"no limit": ORANGE, "inverse log": BLUE, "inverse log^2": AQUA, "power": YELLOW}
    xs = np.geomspace(2000, 512000, 200)
    for ax, (run, tag) in zip(axes, RUNS.items()):
        s = h[h.run == run]
        n = s[[f"n_regular_{int(x)}" for x in HS]].sum().values.astype(float)
        for law, f in LAWS.items():
            par, fn = f(n, HS)
            y = fn(xs) / n[0]
            ax.plot(xs, y, color=cols[law], lw=2)
            ax.text(xs[-1] * 1.08, y[-1], law, va="center", fontsize=8, color=INK)
        ax.scatter(HS, n / n[0], s=36, color=INK, zorder=5, label="measured (same neighbours followed)")
        ax.axvline(32000, color=INK2, lw=0.8, ls=":")
        ax.text(32000 * 1.08, 0.97, "nothing measured\nbeyond 32,000 periods", fontsize=8, color=INK2, va="top",
                transform=ax.get_xaxis_transform())
        ax.set_xscale("log")
        ax.set_xlim(1700, 512000 * 4.5)
        ax.set_xlabel("horizon N (periods)")
        ax.set_title("Round-4 horizon part: 48 orbits of N2 and N3" if tag.startswith("round4")
                     else "Experiment 130: 16 orbits of round-3 sets", fontsize=9, loc="left")
        ax.grid(color=GRID, lw=0.6)
        ax.set_axisbelow(True)
    axes[0].set_ylabel("neighbours regular over N periods,\nas a share of those regular over 2,000")
    axes[0].legend(fontsize=8, frameon=False, loc="lower left")
    fig.suptitle("Four time laws fitted to the same five horizons agree inside the data and part beyond them: the "
                 "limit is an extrapolation. Development data.", x=0.01, ha="left", fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.93))
    fig.savefig(T.FIG / "fig4_horizon_laws.png")
    plt.close(fig)


def fig5(m):
    groups = sorted(m[T.GROUP].unique())
    fig, axes = plt.subplots(2, 4, figsize=(13, 6.6))
    for ax, g in zip(axes.ravel(), groups):
        s = m[m[T.GROUP] == g]
        lo = min(s.rho50.min(), s.rho_res.min()) / 1.5
        hi = max(s.rho50.max(), s.rho_res.max()) * 1.5
        ax.plot([lo, hi], [lo, hi], color=INK2, lw=0.8)
        ax.scatter(s.rho_res, s.rho50, s=9, color=BLUE, alpha=0.6, lw=0)
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_xlim(lo, hi)
        ax.set_ylim(lo, hi)
        if hi / lo < 30:
            for axis in (ax.xaxis, ax.yaxis):
                axis.set_minor_formatter(matplotlib.ticker.NullFormatter())
                axis.set_major_locator(matplotlib.ticker.FixedLocator([0.03, 0.1, 0.3]))
                axis.set_major_formatter(matplotlib.ticker.FormatStrFormatter("%g"))
        ax.set_title(f"{NAMES[g]}\nrank correlation {T.spearman(s.rho50, s.rho_res):.2f}, n = {len(s)}", fontsize=8.5, loc="left")
        ax.grid(color=GRID, lw=0.6)
        ax.set_axisbelow(True)
    for ax in axes[1]:
        ax.set_xlabel("rho_res: predicted from the twist and the\nresonance lines of order up to 4 (no cap)")
    for ax in axes[:, 0]:
        ax.set_ylabel("measured radius rho_50\n(regular over 2,000 periods)")
    fig.suptitle("Frequency distance over torsion, converted to a distance (rho_res of campaign 1, without the cap), "
                 "against the measured radius. Development data. Line: equality.", x=0.01, ha="left", fontsize=10)
    fig.tight_layout(rect=(0, 0, 1, 0.94))
    fig.savefig(T.FIG / "fig5_rho50_vs_rho_res.png")
    plt.close(fig)


def main():
    m = table()
    fig1(m)
    fig2(m)
    fig3(m)
    fig4()
    fig5(m)
    print("figures written to", T.FIG)


if __name__ == "__main__":
    main()
