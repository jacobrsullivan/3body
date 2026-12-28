"""h06: figures of the horizon lens (PNG, axes named in words).

DEVELOPMENT DATA ONLY; no integration. Reads the tables written by h01 to h05.
Colours: the reference palette of the session's chart guidance (categorical slots in fixed
order; one-hue blue ramp for ordered bands); every series is labelled in words on the figure.
"""
from __future__ import annotations

import os

os.environ.setdefault("MPLBACKEND", "Agg")

import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import hlib as H  # noqa: E402
import h03_laws as L  # noqa: E402

INK, INK2, GRID = "#191919", "#666666", "#e4e4e4"
CAT = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17"]
RAMP = ["#84b9f3", "#519ced", "#257de0", "#1757ac", "#0e3d7e"]
HZ = np.array(H.HORIZONS, float)
NOTE = "Development data of campaign 1 (not a test result). No new integration."

plt.rcParams.update({
    "font.size": 9, "axes.edgecolor": INK2, "axes.labelcolor": INK, "text.color": INK, "xtick.color": INK2,
    "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True, "grid.color": GRID,
    "grid.linewidth": 0.6, "axes.axisbelow": True, "lines.linewidth": 1.6, "figure.dpi": 150, "savefig.dpi": 150,
    "axes.titlesize": 9.5, "axes.titleweight": "bold", "axes.titlelocation": "left", "legend.frameon": False})


def hz_axis(ax, upto=32000):
    ax.set_xscale("log")
    t = [1000, 2000, 4000, 8000, 16000, 32000]
    if upto > 32000:
        t += [128000, 512000] + ([1000000] if upto >= 1e6 else [])
    ax.set_xticks(t)
    ax.set_xticklabels([f"{int(v):,}" for v in t], rotation=45 if upto > 32000 else 0, ha="right" if upto > 32000 else "center")
    ax.minorticks_off()


def fig_share():
    ps = pd.read_csv(H.OUT / "pooled_share_by_place.csv")
    ps = ps[ps.band.str.startswith("log10")].copy()
    ps["lo"] = ps.band.str.extract(r"\(([-+0-9.]+),")[0].astype(float)
    wide = [(-0.75, -0.5), (-0.5, -0.25), (-0.25, 0.0), (0.0, 0.25), (0.25, 0.5)]
    names = ["0.18 to 0.32", "0.32 to 0.56", "0.56 to 1", "1 to 1.8", "1.8 to 3.2"]
    fig, axes = plt.subplots(1, 3, figsize=(11.5, 4.2), sharey=True)
    for ax, (pool, title) in zip(axes, (("pool32", "67 orbits of eight family groups"), ("R4_N2", "N2: 24 quasi-satellite-type orbits"),
                                        ("R4_N3", "N3: 24 resonant orbits"))):
        x = ps[ps.pool == pool]
        for (lo, hi), nm, col in zip(wide, names, RAMP):
            g = x[(x.lo >= lo - 1e-9) & (x.lo < hi - 1e-9)]
            if not len(g):
                continue
            sh = [g[f"n_regular_{int(h)}"].sum() / g[f"n_at_{int(h)}"].sum() for h in HZ]
            ax.plot(HZ, sh, "-o", color=col, ms=4.5)
            ax.annotate(f"{nm}", (HZ[-1], sh[-1]), xytext=(5, 0), textcoords="offset points", va="center", fontsize=8, color=INK)
        hz_axis(ax)
        ax.set_xlim(900, 90000)
        ax.set_title(title)
        ax.set_xlabel("horizon N (periods of the orbit), log scale")
    axes[0].set_ylabel("share of neighbours regular\nover N periods (label v2)")
    axes[0].set_ylim(0, 1.02)
    fig.suptitle("Share of regular neighbours against the horizon, by distance from the orbit\n"
                 "(line labels: distance divided by the orbit's radius rho_50 at 2,000 periods)", x=0.01, ha="left", fontsize=10.5)
    fig.text(0.01, 0.005, NOTE, fontsize=7.5, color=INK2)
    fig.tight_layout(rect=(0, 0.02, 1, 0.92))
    fig.savefig(H.OUT / "fig1_share_against_horizon.png")
    plt.close(fig)


def fig_laws():
    oh = L.load()
    C = oh[[f"n_regular_{int(h)}" for h in HZ]].to_numpy(float)
    n = len(oh)
    tot = C.sum(0)
    d = tot[1:-1] - tot[2:]
    Ns = HZ[1:]
    dl = np.array([oh[f"dl_{h}"].mean() for h in (4000, 8000, 16000, 32000)])
    s = dl[-1] / ((tot[1] - tot[5]) / n)
    grid = 2000.0 * 2 ** np.arange(0, 10)           # doubling starts up to 1,024,000
    fig, axes = plt.subplots(1, 2, figsize=(12.5, 5.4))
    ax = axes[0]
    right_ends = []
    labels = {"A constant per decade": "constant per decade (no limit)", "D log-log": "log-log (no limit)",
              "C1 inverse logarithm": "inverse logarithm (limit)", "Ck inverse power of ln N": "inverse power of ln N (limit)",
              "B power of N (geometric)": "power of N (limit)"}
    ends = []
    for (name, lab), col in zip(labels.items(), CAT):
        f = L.fit_law(name, d, Ns)
        Ffun = L.LAWS[name][0]
        per = f["c"] * (Ffun(2 * grid[:-1], f["shape"]) - Ffun(grid[:-1], f["shape"])) / n
        ax.plot(grid[:-1], per, color=col)
        ends.append((per[-1], lab, col))
        cum = f["c"] * (Ffun(grid, f["shape"]) - Ffun(np.array([2000.0]), f["shape"])[0]) / n * s
        axes[1].plot(grid, cum, color=col)
        right_ends.append((cum[-1], lab))
    for v, lab, col in ends:
        ax.annotate(lab, (grid[-2], v), xytext=(8, 0), textcoords="offset points", va="center", fontsize=8)
    right_ends.sort()
    for i, (v, lab) in enumerate(right_ends):
        dy = -5 if (i + 1 < len(right_ends) and right_ends[i + 1][0] - v < 0.003) else (5 if (i > 0 and v - right_ends[i - 1][0] < 0.003) else 0)
        axes[1].annotate(lab, (grid[-1], v), xytext=(6, dy), textcoords="offset points", va="center", fontsize=8)
    full = tot[:-1] - tot[1:]
    ax.errorbar(HZ[:-1], full / n, yerr=np.sqrt(full) / n, fmt="o", color=INK, ms=5.5, capsize=2, lw=1, zorder=5)
    ax.annotate("measured (bars: square root of the count)", (HZ[0], full[0] / n), xytext=(9, -3), textcoords="offset points", fontsize=8)
    ax.set_yscale("log")
    hz_axis(ax, 512000)
    ax.set_xlim(900, 4e7)
    ax.set_xlabel("start of the doubling of the horizon (periods), log scale")
    ax.set_ylabel("net loss of regular neighbours per orbit\nin one doubling of the horizon, log scale")
    ax.set_title("Losses per doubling: measured to 32,000 periods;\nlaws fitted to the four doublings from 2,000")
    ax2 = axes[1]
    ax2.errorbar([2000, 4000, 8000, 16000, 32000], np.concatenate([[0], dl]), fmt="o", color=INK, ms=5.5, zorder=5)
    ax2.text(0.03, 0.06, "black points: measured mean of 67 orbits", transform=ax2.transAxes, fontsize=8)
    hz_axis(ax2, 1e6)
    ax2.set_xlim(1800, 6e7)
    ax2.set_xlabel("horizon N (periods), log scale")
    ax2.set_ylabel("mean change of log10 rho_50\nsince 2,000 periods (dex)")
    ax2.set_title("The radius under each law\n(extrapolation beyond 32,000 periods)")
    fig.text(0.01, 0.005, NOTE + " Curves beyond 32,000 periods are extrapolations under assumed laws, not measurements.",
             fontsize=7.5, color=INK2)
    fig.tight_layout(rect=(0, 0.025, 1, 1))
    fig.savefig(H.OUT / "fig2_laws.png")
    plt.close(fig)


def fig_place():
    pr = pd.read_csv(H.OUT / "place_rates.csv")
    pr = pr[(pr.pool == "pool32") & pr.place.str[0].isin(list("abcd")) & ~pr.place.str.startswith("all")]
    fig, ax = plt.subplots(figsize=(6.8, 4.4))
    steps = [(1000, 2000), (2000, 4000), (4000, 8000), (8000, 16000), (16000, 32000)]
    names = {"a": "at most 0.5 x rho_50", "b": "0.5 to 1 x rho_50", "c": "1 to 2 x rho_50", "d": "above 2 x rho_50"}
    for (_, r), col in zip(pr.sort_values("place").iterrows(), [RAMP[0], RAMP[2], RAMP[3], RAMP[4]]):
        y = np.array([max(r[f"rate_{a}_{b}"], 1e-5) for a, b in steps])
        ax.plot([a for a, _ in steps], y, "-o", color=col, ms=5)
        ax.annotate(names[r.place[0]], (16000, y[-1]), xytext=(6, 0), textcoords="offset points", va="center", fontsize=8)
    ax.set_yscale("log")
    hz_axis(ax)
    ax.set_xlim(900, 60000)
    ax.set_xlabel("start of the doubling of the horizon (periods), log scale")
    ax.set_ylabel("net loss in the doubling divided by the\nregular neighbours at its start, log scale")
    ax.set_title("Rate of loss per doubling by distance from the orbit (67 orbits)")
    fig.text(0.01, 0.005, NOTE, fontsize=7.5, color=INK2)
    fig.tight_layout(rect=(0, 0.025, 1, 1))
    fig.savefig(H.OUT / "fig3_loss_rate_by_place.png")
    plt.close(fig)


def fig_who():
    per = pd.read_csv(H.OUT / "orbit_losses.csv")
    per = per[per.has_32000 & (per.reg_2000 > 0)]
    x = per["f14 share of the edge neighbours regular at 1,000 and not at 2,000 (measured)"]
    y = per.net_2000_32000 / per.reg_2000
    grp = np.where(per.set == "N2", "N2 (24 orbits)", np.where(per.set == "N3", "N3 (24 orbits)", "round-3 families (19 orbits)"))
    fig, ax = plt.subplots(figsize=(6.4, 4.6))
    for g, col, mk in zip(["N2 (24 orbits)", "N3 (24 orbits)", "round-3 families (19 orbits)"], CAT, ["o", "s", "^"]):
        m = grp == g
        ax.scatter(x[m], y[m], s=34, color=col, marker=mk, edgecolor="white", linewidth=0.8, label=g, zorder=3)
    ax.legend(loc="upper left", fontsize=8)
    ax.set_xlabel("share of the edge neighbours lost between 1,000 and 2,000 periods")
    ax.set_ylabel("share of the edge neighbours lost\nbetween 2,000 and 32,000 periods")
    ax.set_title("Orbits that lost neighbours early went on losing them\n(edge: distances 0.5 to 2 x rho_50; one point per orbit)")
    fig.text(0.01, 0.005, NOTE, fontsize=7.5, color=INK2)
    fig.tight_layout(rect=(0, 0.025, 1, 1))
    fig.savefig(H.OUT / "fig4_who_loses.png")
    plt.close(fig)


def fig_design():
    pw = pd.read_csv(H.OUT / "design_power.csv")
    truths = ["B power of N (geometric)", "Ck inverse power of ln N", "F power of N plus a floor (best fit)", "C1 inverse logarithm",
              "T constant per decade at the rate of 8,000 to 32,000", "D log-log"]
    tl = ["power of N (limit)", "inverse power of ln N (limit)", "power of N plus a floor (no limit)", "inverse logarithm (limit)",
          "constant per decade at the last rate (no limit)", "log-log (no limit)"]
    designs = [("R4 (48 orbits)", "the same orbits", 48, "the 48 orbits of N2 and N3, same neighbours"),
               ("pool32 (67 orbits)", "the same orbits", 67, "the 67 orbits, same neighbours"),
               ("pool32 (67 orbits)", "new orbits", 134, "134 new orbits like the 67")]
    fig, ax = plt.subplots(figsize=(10.5, 5.6))
    for j, ((pool, dn, m, lab), col, mk) in enumerate(zip(designs, CAT, ["o", "s", "^"])):
        for i, t in enumerate(truths):
            r = pw[(pw.pool == pool) & pw.design.str.startswith(dn) & (pw.orbits == m) & (pw.truth == t)].iloc[0]
            yy = i + (j - 1) * 0.22
            ax.plot([r.median_interval_low, r.median_interval_high], [yy, yy], color=col, lw=2, solid_capstyle="round")
            ax.plot([r.median_q3], [yy], mk, color=col, ms=6, mec="white", mew=0.8, label=lab if i == 0 else None)
    ax.axvline(1.0, color=INK2, lw=1, ls="--")
    ax.annotate("losses stay at\ntheir last rate", (1.0, len(truths) - 0.45), xytext=(4, 0), textcoords="offset points", fontsize=8, color=INK2)
    ax.set_yticks(range(len(truths)))
    ax.set_yticklabels(tl)
    ax.invert_yaxis()
    ax.set_xlabel("ratio of successive losses:\nnet loss from 32,000 to 128,000 periods / net loss from 8,000 to 32,000 periods\n"
                  "(marker: median of 400 simulated measurements; bar: median 95 % interval, orbits resampled)")
    ax.set_ylabel("law assumed true in the simulation")
    ax.set_title("What one more fourfold step of the horizon would show\n(SIMULATED; no run was made)", pad=30)
    ax.legend(loc="lower left", bbox_to_anchor=(0.0, 1.0), ncol=3, fontsize=8, handletextpad=0.3, columnspacing=1.2)
    ax.grid(axis="y", visible=False)
    fig.text(0.01, 0.005, NOTE + " Simulated counts drawn from laws fitted to the development data.", fontsize=7.5, color=INK2)
    fig.tight_layout(rect=(0, 0.025, 1, 1))
    fig.savefig(H.OUT / "fig5_design_ratio.png")
    plt.close(fig)


def fig_lyapunov():
    ly = pd.read_csv(H.OUT / "lyapunov_times.csv")
    ly = ly[ly.pool == "pool32"]
    fig, ax = plt.subplots(figsize=(6.4, 4.6))
    rng = np.random.default_rng(1)
    hs = [4000, 8000, 16000, 32000]
    for i, h in enumerate(hs):
        g = ly[ly.detected_at == h]
        ax.scatter(i + rng.uniform(-0.18, 0.18, len(g)), g.lyapunov_time_periods, s=14, color=RAMP[1], alpha=0.8, linewidth=0, zorder=2)
        ax.plot([i - 0.28, i + 0.28], [g.lyapunov_time_periods.median()] * 2, color=INK, lw=2, zorder=3)
        ax.text(i, 4.2, f"median {g.lyapunov_time_periods.median():,.0f}\n({len(g)} neighbours)", ha="center", va="bottom", fontsize=8)
    ax.plot(range(4), [h / 9.0 for h in hs], "--", color=CAT[1], lw=1.4)
    ax.annotate("dashed: horizon / 9", (3, hs[3] / 9.0), xytext=(22, -4), textcoords="offset points", fontsize=8, color=INK)
    ax.set_ylim(3.5, 1.2e4)
    ax.set_yscale("log")
    ax.set_xticks(range(4))
    ax.set_xticklabels([f"{h:,}" for h in hs])
    ax.set_xlim(-0.6, 4.3)
    ax.set_xlabel("horizon at which the neighbour was first labelled chaotic (periods)")
    ax.set_ylabel("Lyapunov time read from MEGNO at the last horizon stored\n(periods, log scale)")
    ax.set_title("Neighbours lost later have longer Lyapunov times\n(253 neighbours regular at 2,000 periods and chaotic later; 67 orbits)")
    fig.text(0.01, 0.005, NOTE, fontsize=7.5, color=INK2)
    fig.tight_layout(rect=(0, 0.025, 1, 1))
    fig.savefig(H.OUT / "fig6_lyapunov_time_of_the_lost.png")
    plt.close(fig)


if __name__ == "__main__":
    fig_share()
    fig_laws()
    fig_place()
    fig_who()
    fig_design()
    fig_lyapunov()
    print("figures written to", H.OUT)
