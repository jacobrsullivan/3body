"""Figures F1 to F7 (PNG) from the tables of this experiment and the development table.
DEVELOPMENT DATA of campaign 1; nothing shown is a test result."""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from ra_common import load_orbits, analysis_sample, load_curves, GROUPS, TAB, FIG, spearman, ols, CAP_CONSTANT

BLUE, ORANGE, AQUA, YELLOW, MAGENTA = "#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac"
INK, INK2, GRID, AXIS = "#191919", "#666666", "#e7e7e7", "#c2c2c2"
plt.rcParams.update({"font.size": 9, "axes.edgecolor": AXIS, "axes.labelcolor": INK2, "xtick.color": INK2,
                     "ytick.color": INK2, "text.color": INK, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.6,
                     "axes.spines.top": False, "axes.spines.right": False, "legend.frameon": False,
                     "figure.dpi": 150, "savefig.dpi": 150, "axes.titlesize": 10, "axes.titleweight": "bold",
                     "axes.titlelocation": "left"})
NOTE = "Development data of campaign 1 (orbits already measured); regular over 2,000 periods under label v2. Not a test result."
NAMES = {"G01_opened": "opened\ncatalogue family", "G02_case1": "catalogue\ncase 1", "G03_case2": "catalogue\ncase 2",
         "G05_lagrange": "elliptic\nLagrange", "G06_hier_retro": "hierarchical\nretrograde", "G07_hier_pro": "hierarchical\nprograde",
         "G08_quasi_satellite": "quasi-satellite\n(set N2)", "G09_resonant": "resonant\n(set N3)"}

u = analysis_sample(load_orbits())
g0 = np.random.default_rng(7)


def save(fig, name):
    fig.text(0.01, -0.035, NOTE, fontsize=6.5, color=INK2, ha="left", va="bottom")
    p = os.path.join(FIG, name)
    fig.savefig(p, bbox_inches="tight")
    plt.close(fig)
    print("wrote", p)


# ------------------------------------------------------------------ F1
fig, axes = plt.subplots(2, 1, figsize=(10, 7.2), sharex=True)
for ax, form, base in zip(axes, ("R", "V"), ("rho_geo", "rho_res")):
    for i, g in enumerate(GROUPS):
        s = u[u.family_group == g]
        cb = s["cap_binds_" + form] == 1
        jit = g0.uniform(-0.28, 0.28, len(s))
        ax.scatter(i + jit[~cb.to_numpy()], s["x_" + form][~cb], s=9, color=BLUE, alpha=0.55, linewidths=0, marker="o",
                   label="the base radius %s is the predicted radius" % base if i == 0 else None)
        ax.scatter(i + jit[cb.to_numpy()], s["x_" + form][cb], s=13, color=ORANGE, alpha=0.7, linewidths=0, marker="^",
                   label="the cap 1.41 / E_perp is the predicted radius" if i == 3 else None)
        med, lo, hi = s["x_" + form].median(), s["x_" + form].quantile(0.16), s["x_" + form].quantile(0.84)
        ax.plot([i - 0.36, i + 0.36], [med, med], color=INK, lw=2)
        ax.plot([i, i], [lo, hi], color=INK, lw=1)
        ax.text(i + 0.38, med, "%+.2f" % med, va="center", fontsize=8, color=INK)
    ax.axhline(0, color=AXIS, lw=1)
    for y in (-0.25, 0.25):
        ax.axhline(y, color=INK2, lw=0.7, ls=(0, (4, 3)))
    ax.set_ylim(-0.9, 1.0)
    ax.set_ylabel("x = log10(rho_50 / predicted radius)")
    ax.set_title("Form %s of the rule of campaign 1, min(%s, 1.41 / E_perp): measured radius rho_50 over predicted radius (above 0: prediction too small)" % (form, base), fontsize=9)
    ax.legend(loc="upper left", fontsize=8, ncol=2)
axes[1].set_xticks(range(len(GROUPS)))
axes[1].set_xticklabels(["%s\n(%d orbits)" % (NAMES[g], (u.family_group == g).sum()) for g in GROUPS])
axes[1].set_xlabel("family group (black bar: median; black line: 16 % to 84 % range; dashed: the size bar of campaign 1, 0.25 dex)")
save(fig, "F1_x_by_family_group_and_binding_term.png")

# ------------------------------------------------------------------ F2
fig, ax = plt.subplots(figsize=(10, 4.4))
for i, g in enumerate(GROUPS):
    s = u[u.family_group == g]
    cb = (s.cap_binds_R == 1).to_numpy()
    jit = g0.uniform(-0.28, 0.28, len(s))
    ax.scatter(i + jit[~cb], s.lc[~cb], s=9, color=BLUE, alpha=0.55, linewidths=0, label="orbits on which rho_geo is the smaller radius (form R)" if i == 0 else None)
    ax.scatter(i + jit[cb], s.lc[cb], s=13, color=ORANGE, alpha=0.7, linewidths=0, marker="^", label="orbits on which the cap is the smaller radius (form R)" if i == 3 else None)
    med = s.lc.median()
    ax.plot([i - 0.36, i + 0.36], [med, med], color=INK, lw=2)
    ax.text(i + 0.38, med, "%.2g" % 10 ** med, va="center", fontsize=8)
ax.axhline(np.log10(CAP_CONSTANT), color=INK2, lw=0.9, ls=(0, (4, 3)))
ax.text(len(GROUPS) - 0.45, np.log10(CAP_CONSTANT) + 0.04, "registered constant 1.41", fontsize=8, color=INK2, ha="right")
ax.set_xticks(range(len(GROUPS)))
ax.set_xticklabels([NAMES[g] for g in GROUPS])
ax.set_ylabel("log10(rho_50 x E_perp): the constant c that\nwould make c / E_perp equal the measured radius")
ax.set_xlabel("family group (black bar and number: median c of the group)")
ax.set_title("The cap constant that each orbit would need, by family group")
ax.legend(loc="lower right", fontsize=8)
save(fig, "F2_cap_constant_needed_by_family_group.png")

# ------------------------------------------------------------------ F3
fig, axes = plt.subplots(1, 3, figsize=(11, 4), sharey=True, sharex=True)
for ax, g in zip(axes, ("G05_lagrange", "G08_quasi_satellite", "G09_resonant")):
    s = u[u.family_group == g]
    cb = s.cap_binds_R == 1
    ax.scatter(s.lmu[~cb], s.x_R[~cb], s=12, color=BLUE, alpha=0.7, linewidths=0, label="rho_geo is the predicted radius")
    ax.scatter(s.lmu[cb], s.x_R[cb], s=16, color=ORANGE, alpha=0.8, linewidths=0, marker="^", label="the cap is the predicted radius")
    b, r2, sd = ols(s.x_R[cb], [s.lmu[cb]])
    xx = np.array([s.lmu[cb].min(), s.lmu[cb].max()])
    ax.plot(xx, b[0] + b[1] * xx, color=INK, lw=1.2)
    ax.text(0.03, 0.04, "orbits with the cap: slope %.2f, R2 %.2f (n = %d)" % (b[1], r2, cb.sum()), transform=ax.transAxes, fontsize=8)
    ax.axhline(0, color=AXIS, lw=1)
    ax.set_title(NAMES[g].replace("\n", " "))
axes[1].set_xlabel("log10 of the mass share of the two lighter bodies, log10(1 - largest mass / total mass)")
axes[0].set_ylabel("x_R = log10(rho_50 / predicted radius of form R)")
axes[0].legend(loc="upper right", fontsize=8)
save(fig, "F3_x_against_light_mass_share.png")

# ------------------------------------------------------------------ F4
fig, axes = plt.subplots(2, 3, figsize=(11, 7))
for r, st in enumerate(("N2", "N3")):
    s = u[u.set == st]
    cb = s.cap_binds_R == 1
    for cidx, (col, nm) in enumerate((("rho_geo", "base radius rho_geo (form R)"), ("rho_res", "base radius rho_res (form V)"), ("cap", "the cap 1.41 / E_perp"))):
        ax = axes[r, cidx]
        ax.scatter(np.log10(s[col][~cb]), s.lr[~cb], s=14, color=BLUE, alpha=0.75, linewidths=0, label="rho_geo is the smaller radius")
        ax.scatter(np.log10(s[col][cb]), s.lr[cb], s=18, color=ORANGE, alpha=0.8, linewidths=0, marker="^", label="the cap is the smaller radius")
        lo, hi = min(np.log10(s[col]).min(), s.lr.min()) - 0.1, max(np.log10(s[col]).max(), s.lr.max()) + 0.1
        ax.plot([lo, hi], [lo, hi], color=INK2, lw=0.8, ls=(0, (4, 3)))
        ax.set_xlim(lo, hi)
        ax.set_ylim(lo, hi)
        ax.set_title("Set %s: rank correlation %+.2f" % (st, spearman(s.rho50, s[col])))
        ax.set_xlabel("log10 of " + nm)
        if cidx == 0:
            ax.set_ylabel("log10 of the measured radius rho_50")
        if r == 0 and cidx == 0:
            ax.legend(loc="upper left", fontsize=7.5)
fig.suptitle("Sets N2 and N3: measured radius against the three ingredients of the rule (dashed: equal)", x=0.01, ha="left", fontsize=10, fontweight="bold")
fig.tight_layout()
save(fig, "F4_N2_N3_measured_radius_against_rule_ingredients.png")

# ------------------------------------------------------------------ F5
c = load_curves()
c = c[(c.measurement == "main") & (c.horizon == 2000)].merge(u[["uid", "rho50", "family_group"]], on="uid")
c["z"] = np.log10(c.rho / c.rho50)
fig, ax = plt.subplots(figsize=(8.5, 4.6))
edges = np.arange(-1.25, 1.2501, 0.25)
for (lab, sets, col, mk) in (("elliptic Lagrange (L, K)", ["L", "K"], BLUE, "o"), ("hierarchical retrograde (H)", ["H"], AQUA, "s"),
                             ("hierarchical prograde (U, U4)", ["U", "U4"], YELLOW, "D"), ("quasi-satellite (N2)", ["N2"], ORANGE, "^"),
                             ("resonant (N3)", ["N3"], MAGENTA, "v")):
    t = c[c.set.isin(sets)]
    mid, val = [], []
    for a, b in zip(edges[:-1], edges[1:]):
        w = t[(t.z >= a) & (t.z < b)]
        if w.n.sum() > 200:
            mid.append(0.5 * (a + b))
            val.append(w.n_regular.sum() / w.n.sum())
    ax.plot(mid, val, color=col, lw=2, marker=mk, ms=5, label=lab)
ax.axhline(0.5, color=AXIS, lw=1)
ax.axvline(0, color=AXIS, lw=1)
ax.set_xlabel("log10(distance of the neighbours / measured radius rho_50 of the orbit), in bins of a quarter decade")
ax.set_ylabel("share of neighbours regular over 2,000 periods\n(all orbits of the sets pooled)")
ax.set_title("Share curves of the test sets, aligned at the measured radius")
ax.legend(loc="upper right", fontsize=8)
save(fig, "F5_share_curves_aligned_at_the_radius.png")

# ------------------------------------------------------------------ F6
t11 = pd.read_csv(os.path.join(TAB, "T11_failure_kinds_and_near_condition_by_set.csv"))
order = ["A", "C2", "D", "L", "K", "H", "U", "U4", "N2", "N3"]
t11 = t11.set_index("set").loc[order]
kinds = [("share_of_not_regular_close", "close approach of two bodies", BLUE), ("share_of_not_regular_escape", "escape", ORANGE),
         ("share_of_not_regular_chaotic", "reached 2,000 periods, MEGNO above 3", AQUA),
         ("share_of_not_regular_regular_not_near", "regular but not near (the excursion condition of label v2)", YELLOW)]
fig, ax = plt.subplots(figsize=(9, 4.6))
left = np.zeros(len(order))
for col, lab, colr in kinds:
    v = t11[col].to_numpy()
    ax.barh(range(len(order)), v, left=left, color=colr, edgecolor="white", linewidth=1.5, height=0.62, label=lab, zorder=3)
    for i, (x0, w) in enumerate(zip(left, v)):
        if w >= 0.08:
            ax.text(x0 + w / 2, i, "%.0f %%" % (100 * w), ha="center", va="center", fontsize=8, color="#0b0b0b" if colr == YELLOW else "white", zorder=4)
    left += v
ax.set_yticks(range(len(order)))
ax.set_yticklabels(["%s (%d orbits)" % (s, t11.loc[s, "n_orbits"]) for s in order])
ax.invert_yaxis()
ax.set_xlim(0, 1)
ax.set_xlabel("share of the neighbours that are not regular, at the first distance where fewer than half are regular")
ax.set_title("How the neighbours just above the measured radius fail, by test set")
ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.08), ncol=2, fontsize=8)
ax.grid(axis="y", visible=False)
save(fig, "F6_how_neighbours_fail_at_the_radius.png")

# ------------------------------------------------------------------ F7
t6 = pd.read_csv(os.path.join(TAB, "T06_rank_correlations_by_group.csv"))
fig, axes = plt.subplots(1, 2, figsize=(11.5, 5.6))
for ax, g, st in zip(axes, ("G08_quasi_satellite", "G09_resonant"), ("N2", "N3")):
    s = t6[t6.family_group == g]
    keep = ["P_R", "P_V", "cap", "rho_geo", "rho_res", "rho_S2", "lab_m_in", "lab_m_out", "lab_eps_in", "omega_1", "omega_2",
            "S4_combined", "det_tau_hat", "h3_max", "heavy_share", "Tstar"]
    s = s[s.feature.isin(keep)].set_index("feature").loc[keep][::-1]
    y = np.arange(len(s))
    kindcol = [ORANGE if f in ("P_R", "P_V", "cap") else AQUA if f.startswith("lab_") else BLUE for f in s.index]
    ax.barh(y, s.spearman_with_rho50, color=kindcol, height=0.55)
    ax.errorbar(s.spearman_with_rho50, y, xerr=[s.spearman_with_rho50 - s.ci_lo, s.ci_hi - s.spearman_with_rho50], fmt="none", ecolor=INK, elinewidth=1, capsize=2)
    ax.axvline(0, color=AXIS, lw=1)
    ax.set_yticks(y)
    ax.set_yticklabels(s.index)
    ax.set_xlim(-1, 1)
    ax.set_xlabel("rank correlation with the measured radius rho_50\n(line: 95 % interval from resampled orbits)")
    ax.set_title("Set %s, 64 in-scope orbits" % st)
    ax.grid(axis="y", visible=False)
from matplotlib.patches import Patch
fig.legend(handles=[Patch(color=ORANGE, label="the registered forms and the cap"), Patch(color=BLUE, label="other quantities computed from the orbit"),
                    Patch(color=AQUA, label="the family's own labels")], loc="upper center", ncol=3, fontsize=8, bbox_to_anchor=(0.5, 1.04))
fig.tight_layout()
save(fig, "F7_rank_correlations_N2_N3.png")
