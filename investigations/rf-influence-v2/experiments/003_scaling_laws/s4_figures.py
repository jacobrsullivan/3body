"""Figures of experiment 003 (PNG, matplotlib). DEVELOPMENT DATA of campaign 1; nothing shown is a test result."""
import os, warnings
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.ticker import NullFormatter
from sl_common import load, scoring_sample, OUT, GROUPS8, SHORT

warnings.simplefilter("ignore")
BLUE, ORANGE, AQUA = "#257de0", "#f47230", "#00b894"
INK, INK2, GRID, MUTED = "#191919", "#666666", "#e6e6e6", "#c9c9c9"
plt.rcParams.update({"font.size": 10, "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2,
                     "text.color": INK, "axes.spines.top": False, "axes.spines.right": False, "axes.grid": True,
                     "grid.color": GRID, "grid.linewidth": 0.6, "axes.axisbelow": True, "figure.facecolor": "white",
                     "savefig.facecolor": "white", "legend.frameon": False})
YL = "measured radius rho_50\n(half of the neighbours regular over 2,000 periods)"
NOTE = "Development data of campaign 1; not a test result."


def loglog(ax):
    ax.set_xscale("log"); ax.set_yscale("log")
    ax.xaxis.set_minor_formatter(NullFormatter()); ax.yaxis.set_minor_formatter(NullFormatter())


def xticks(ax, cands):
    lo, hi = ax.get_xlim()
    tk = [c for c in cands if lo <= c <= hi]
    ax.set_xticks(tk); ax.set_xticklabels([f"{c:g}" for c in tk])


MASS_TICKS = [0.002, 0.005, 0.01, 0.02, 0.05, 0.1]


def slope_row(e, sample, model, term="log10 mu_L"):
    r = e[(e["sample"] == sample) & (e.model == model) & (e.term == term)]
    return r.iloc[0] if len(r) else None


def line(ax, x, y, slope, color, ls, lw=1.6, label=None):
    xs = np.array([x.min(), x.max()]); x0 = np.exp(np.mean(np.log(x))); y0 = np.exp(np.mean(np.log(y)))
    ax.plot(xs, y0 * (xs / x0) ** slope, color=color, ls=ls, lw=lw, label=label, zorder=3)
    return xs[-1], y0 * (xs[-1] / x0) ** slope


def fig1(s, e):
    b = s[s.role.eq("in_scope") & (s.n_periods == 2000) & (s.rho50_code == 0)]
    fig, axs = plt.subplots(1, 3, figsize=(15, 5.2), sharey=False)
    panels = [("G05 Lagrange: L + devL + K", b[b.family_group == "G05_lagrange"], "elliptic Lagrange orbits (L, devL, K)"),
              ("G08 quasi-satellite: N2 deciding", b[b.set == "N2"], "quasi-satellite type, set N2"),
              ("G09 resonant: N3", b[b.set == "N3"], "resonant orbits, set N3 (black: pooled)")]
    for ax, (key, g, title) in zip(axs, panels):
        if key.startswith("G09"):
            for res, c, mk in (("2:1", BLUE, "o"), ("3:1", ORANGE, "s"), ("3:2", AQUA, "^")):
                q = g[g.lab_resonance == res]
                ax.scatter(q.mu_L, q.rho50, s=26, color=c, marker=mk, edgecolor="white", linewidth=0.6, label=f"resonance {res}", zorder=4)
                sl = np.polyfit(np.log10(q.mu_L), np.log10(q.rho50), 1)[0]
                line(ax, q.mu_L.values, q.rho50.values, sl, c, "-", 1.2)
            ax.legend(loc="lower right", fontsize=9)
        else:
            ax.scatter(g.mu_L, g.rho50, s=26, color=BLUE, edgecolor="white", linewidth=0.6, zorder=4)
        r = slope_row(e, key, "A: mu")
        line(ax, g.mu_L.values, g.rho50.values, r.slope, INK, "-", 1.8)
        for p, lab in ((1 / 3, "+1/3"), (-1 / 3, "-1/3")):
            xe, ye = line(ax, g.mu_L.values, g.rho50.values, p, INK2, "--", 1.0)
            ax.annotate(lab, (xe, ye), xytext=(4, 0), textcoords="offset points", color=INK2, fontsize=9, va="center")
        loglog(ax)
        xticks(ax, MASS_TICKS)
        ax.set_title(f"{title}\nexponent {r.slope:+.2f} ({r.lo95:+.2f} to {r.hi95:+.2f}), R2 = {r.R2:.2f}", fontsize=10, loc="left")
        ax.set_xlabel("mass of the two light bodies / total mass")
    axs[0].set_ylabel(YL)
    fig.suptitle("Measured radius against the mass ratio. Black: least-squares power law with 95 % interval of its exponent; dashed: exponents +1/3 and -1/3. " + NOTE, fontsize=9.5, x=0.01, ha="left", color=INK2)
    fig.tight_layout(rect=(0, 0, 1, 0.95)); fig.savefig(os.path.join(OUT, "fig1_radius_vs_mass_ratio.png"), dpi=130); plt.close(fig)


def fig2(e):
    rows = [("G05 Lagrange: L + devL + K", "A: mu", "Lagrange: L + devL + K (150)"), ("  set L", "A: mu", "   set L (63)"), ("  set devL", "A: mu", "   set devL (55)"),
            ("  set K", "A: mu", "   set K (32)"), ("G08 quasi-satellite: N2 deciding", "A: mu", "quasi-satellite: N2 (64)"),
            ("  N2 deciding + pilot pN2", "A: mu", "   N2 + pilot (80)"), ("G09 resonant: N3", "A: mu", "resonant: N3, resonances pooled (64)"),
            ("G09 resonant: N3", "E: mu + family labels", "   N3, resonance and eps_in in the fit (64)"), ("  N3 + pN3, 2:1", "A: mu", "   2:1 only, N3 + pilot (36)"),
            ("  N3 + pN3, 3:1", "A: mu", "   3:1 only (20)"), ("  N3 + pN3, 3:2", "A: mu", "   3:2 only (24)"),
            ("POOLED one heavy, two light (G05, G08 deciding, G09), own intercept per group", "A: mu", "one heavy, two light: pooled, own level per group (310)"),
            ("POOLED one heavy, two light, ONE intercept", "A: mu", "one heavy, two light: pooled, one level (310)"),
            ("G02 case1: D + devD", "A: mu", "case1 (122)"), ("G06 hier. retrograde: H + devH", "A: mu", "hierarchical retrograde (117)"),
            ("G07 hier. prograde: U + U4 + devUp", "A: mu", "hierarchical prograde (101)"),
            ("POOLED hierarchical supergroup (G02, G06, G07, G09), own intercept per group", "A: mu", "hierarchical supergroup: pooled, own level per group (420)")]
    fig, ax = plt.subplots(figsize=(11, 7.2))
    for p in (-0.5, -1 / 3, -2 / 7, 2 / 7, 1 / 3, 0.5):
        ax.axvline(p, color=MUTED, lw=1.0, zorder=1)
    ax.text(-0.53, -1.0, "-1/2, -1/3, -2/7", ha="right", va="center", fontsize=9, color=INK2)
    ax.text(0.53, -1.0, "+2/7, +1/3, +1/2", ha="left", va="center", fontsize=9, color=INK2)
    ax.axvline(0, color=INK2, lw=0.8, zorder=1)
    names = []
    for i, (smp, model, lab) in enumerate(rows):
        r = slope_row(e, smp, model)
        lo, hi = max(r.lo95, -2.7), min(r.hi95, 2.7)
        ax.plot([lo, hi], [i, i], color=BLUE, lw=2, solid_capstyle="round", zorder=3)
        ax.scatter([r.slope], [i], s=46, color=BLUE, edgecolor="white", linewidth=1.2, zorder=4)
        ax.text(2.78, i, f"{r.slope:+.2f}  ({r.lo95:+.2f} to {r.hi95:+.2f})", va="center", fontsize=9, color=INK)
        names.append(lab)
    ax.set_yticks(range(len(rows))); ax.set_yticklabels(names); ax.invert_yaxis(); ax.set_ylim(len(rows) - 0.4, -1.9)
    ax.set_xlim(-2.75, 2.75); ax.grid(axis="y", visible=False)
    ax.set_xlabel("exponent p in  rho_50 proportional to (mass of the two lighter bodies / total mass)^p\nleast squares; bar = 95 % interval by resampling orbits (4,000 resamples); number of orbits in brackets")
    fig.suptitle("Which power of the mass ratio do the measured radii give? Grey lines: textbook exponents and their negatives.\n" + NOTE, fontsize=10, x=0.01, ha="left", color=INK2)
    fig.tight_layout(rect=(0, 0, 1, 0.94)); fig.subplots_adjust(right=0.80); fig.savefig(os.path.join(OUT, "fig2_exponents.png"), dpi=130); plt.close(fig)


def fig3(S):
    S = S[(S.rho50_code == 0) & S.role.eq("in_scope")]
    fig, axs = plt.subplots(2, 4, figsize=(16, 8), sharex=True, sharey=True)
    for ax, g in zip(axs.ravel(), GROUPS8):
        o = S[S.family_group != g]; q = S[S.family_group == g]
        ax.scatter(o.hier, o.rho50, s=7, color=MUTED, zorder=2)
        ax.scatter(q.hier, q.rho50, s=18, color=BLUE, edgecolor="white", linewidth=0.4, zorder=3)
        rs = pd.Series(np.log(q.hier)).rank().corr(pd.Series(np.log(q.rho50.values), index=q.index).rank())
        ax.set_title(f"{SHORT[g]}  ({len(q)} orbits; rank correlation {rs:+.2f})", fontsize=10, loc="left")
        loglog(ax)
    xticks(axs[0, 0], [0.2, 0.5, 1, 2, 5])
    fig.supxlabel("hierarchy ratio: smallest distance of the third body from the closest pair / largest separation of that pair", fontsize=10.5)
    fig.supylabel("measured radius rho_50 (half of the neighbours regular over 2,000 periods)", fontsize=10.5)
    fig.suptitle("Measured radius against a classical hierarchy ratio, one family group per panel (blue) over all other groups (grey). " + NOTE, fontsize=10, x=0.01, ha="left", color=INK2)
    fig.tight_layout(rect=(0.01, 0.01, 1, 0.96)); fig.savefig(os.path.join(OUT, "fig3_radius_vs_hierarchy_ratio.png"), dpi=120); plt.close(fig)


def fig4(sc):
    fig, axs = plt.subplots(1, 2, figsize=(14, 6.2), sharex=True, sharey=True)
    label_fit = {"G08_quasi_satellite": 214 / 255, "G09_resonant": 221 / 256}   # REPORT_round4.md of campaign 1, section 1 item 3
    for ax, grp, name in zip(axs, ("G08_quasi_satellite", "G09_resonant"), ("set N2 (quasi-satellite type)", "set N3 (resonant)")):
        q = sc[sc.left_out == grp]
        ins = q[q.scheme == "in_sample"].set_index("candidate").share_right
        lg = q[q.scheme == "group"].set_index("candidate").share_right
        ls = q[q.scheme == "supergroup"].set_index("candidate").share_right
        ax.plot([0.3, 0.95], [0.3, 0.95], color=MUTED, lw=1, zorder=1)
        ax.scatter(ins, lg.reindex(ins.index), s=36, color=BLUE, edgecolor="white", linewidth=0.8, zorder=4, label="group left out")
        if grp == "G09_resonant":
            ax.scatter(ins, ls.reindex(ins.index), s=34, facecolor="none", edgecolor=ORANGE, linewidth=1.4, marker="s", zorder=3,
                       label="whole hierarchical supergroup left out")
        refs = [("rule R of campaign 1 (no fit here)", q[(q.candidate == "rule R of campaign 1")].share_right.iloc[0]),
                ("best single radius of the set itself", q[q.scheme == "fitted on the scored group"].share_right.iloc[0]),
                ("fit on the family's own labels (campaign 1)", label_fit[grp])]
        for k, (lab, v) in enumerate(refs):
            ax.axhline(v, color=INK2, lw=1, ls="--", zorder=2)
            below = (k == 2 and v < refs[1][1])
            ax.text(0.305, v - 0.005 if below else v + 0.004, lab, fontsize=8.5, color=INK2, va="top" if below else "bottom")
        notes = (("V:c x mu_L^-1/2 x P_R", -8, -14), ("IV:(Y_peri / Y_crit)^s", 8, -4)) if grp == "G08_quasi_satellite" else (("V:c x mu_L^-1/2 x P_R", -8, 8), ("IV:(Y_peri / Y_crit)^s", -8, 10))
        for cid, dx, dy in notes:
            if cid in ins.index:
                ax.annotate(cid.split(":", 1)[1], (ins[cid], lg[cid]), xytext=(dx, dy), textcoords="offset points", fontsize=8.5, ha="right" if dx < 0 else "left", color=INK)
        ax.set_title(name, loc="left", fontsize=11)
        ax.set_xlabel("share of near pairs right when the group is in the fit (in sample)")
        ax.legend(loc="lower right", fontsize=9)
    axs[0].set_ylabel("share of near pairs right when the group is left out of the fit")
    fig.suptitle("61 candidates rho = c x (mass ratio)^p x f^s and one constant: in-sample score against left-out score. " + NOTE, fontsize=10, x=0.01, ha="left", color=INK2)
    fig.tight_layout(rect=(0, 0, 1, 0.95)); fig.savefig(os.path.join(OUT, "fig4_left_out_scores.png"), dpi=130); plt.close(fig)


def fig5(s, e):
    b = s[s.role.eq("in_scope") & (s.n_periods == 2000) & (s.rho50_code == 0) & s.P_R.notna()]
    fig, axs = plt.subplots(1, 3, figsize=(15, 5.2))
    for ax, key, st, title in zip(axs, ("G08 quasi-satellite: N2 deciding", "G09 resonant: N3", "G05 Lagrange: L + devL + K"), ("N2", "N3", None),
                                  ("set N2 (quasi-satellite type)", "set N3 (resonant, resonances pooled)", "elliptic Lagrange orbits")):
        g = b[b.set == st] if st else b[b.family_group == "G05_lagrange"]
        ax.scatter(g.mu_L, g.rho50, s=24, color=BLUE, edgecolor="white", linewidth=0.6, zorder=4, label="measured radius rho_50")
        ax.scatter(g.mu_L, g.P_R, s=24, color=ORANGE, marker="s", edgecolor="white", linewidth=0.6, zorder=3, label="radius predicted by rule R of campaign 1")
        rm = slope_row(e, key, "A: mu"); rp = slope_row(e, key, "K: log10 P_R (predicted radius of rule R) on mu")
        line(ax, g.mu_L.values, g.rho50.values, rm.slope, BLUE, "-"); line(ax, g.mu_L.values, g.P_R.values, rp.slope, ORANGE, "-")
        loglog(ax); xticks(ax, MASS_TICKS); ax.set_xlabel("mass of the two light bodies / total mass")
        ax.set_title(f"{title}\nexponent of the measured radius {rm.slope:+.2f} ({rm.lo95:+.2f} to {rm.hi95:+.2f})\nexponent of the predicted radius {rp.slope:+.2f} ({rp.lo95:+.2f} to {rp.hi95:+.2f})", fontsize=9.5, loc="left")
    axs[0].set_ylabel("radius in the scale-free distance rho"); axs[0].legend(loc="lower left", fontsize=9)
    fig.suptitle("Measured and predicted radius against the mass ratio. " + NOTE, fontsize=10, x=0.01, ha="left", color=INK2)
    fig.tight_layout(rect=(0, 0, 1, 0.94)); fig.savefig(os.path.join(OUT, "fig5_rule_and_measured_vs_mass_ratio.png"), dpi=130); plt.close(fig)


if __name__ == "__main__":
    s = load(); S = scoring_sample(s)
    e = pd.read_csv(os.path.join(OUT, "exponents.csv")); sc = pd.read_csv(os.path.join(OUT, "candidates_scores.csv"))
    fig1(s, e); fig2(e); fig3(S); fig4(sc); fig5(s, e)
    print("figures written to", OUT)
