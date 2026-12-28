"""Campaign 2, phase 0, experiment 004: figures (PNG) from the result files.

DEVELOPMENT work; nothing here is a test result.

  env -u RFI_UNSEAL_LOCKBOX PYTHONDONTWRITEBYTECODE=1 MPLCONFIGDIR=<scratch> <V1>/.env/bin/python -B figures.py
"""
import json
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

import sslib as S

R = S.OUT
BLUE, ORANGE, AQUA, GREY, INK, INK2 = "#257de0", "#f47230", "#00b894", "#9c9c9c", "#191919", "#666666"
plt.rcParams.update({"font.size": 9, "axes.edgecolor": "#bbbbbb", "axes.labelcolor": INK, "xtick.color": INK2,
                     "ytick.color": INK2, "axes.spines.top": False, "axes.spines.right": False,
                     "grid.color": "#e6e6e6", "grid.linewidth": 0.6, "figure.dpi": 150, "savefig.dpi": 150,
                     "legend.frameon": False})
NOTE = "Development data of campaign 1; not a test result."
MAIN = [("family_group", "all 29 inputs, 8 family groups"), ("family_group_orbit_inputs", "27 inputs of the orbit, 8 family groups"),
        ("family_supergroup", "all 29 inputs, 5 supergroups"), ("family_supergroup_orbit_inputs", "27 inputs of the orbit, 5 supergroups")]


def have(n):
    return os.path.exists(os.path.join(R, n))


def fig_null():
    rows = [(tag, lab, how) for tag, lab in MAIN for how in ("within", "global") if have("null_%s_%s.csv" % (tag, how))]
    fig, ax = plt.subplots(figsize=(8.2, 0.55 * len(rows) + 1.6))
    rng = np.random.default_rng(1)
    for k, (tag, lab, how) in enumerate(rows):
        n = pd.read_csv(os.path.join(R, "null_%s_%s.csv" % (tag, how)))
        a, n = n[n.run == "actual"].iloc[0], n[n.run != "actual"]
        yy = len(rows) - 1 - k
        ax.scatter(n.best_loss_lgo, yy + rng.uniform(-0.16, 0.16, len(n)), s=16, color=GREY, edgecolor="white", linewidth=0.5,
                   label="rho_50 shuffled (one dot per shuffle)" if k == 0 else None, zorder=2)
        ax.scatter([a.best_loss_lgo], [yy], s=60, marker="D", color=BLUE, edgecolor="white", linewidth=0.8,
                   label="rho_50 as measured" if k == 0 else None, zorder=3)
        ax.text(a.best_loss_lgo, yy + 0.27, "%.3f" % a.best_loss_lgo, ha="center", va="bottom", fontsize=7.5, color=INK)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels(["%s\nshuffled %s" % (lab, "inside each family group" if how == "within" else "among all orbits")
                        for tag, lab, how in rows][::-1], fontsize=8)
    ax.set_xscale("log")
    ax.set_ylim(-0.6, len(rows) - 0.3)
    ax.grid(axis="x")
    ax.set_xlabel("Smallest leave-group-out loss found by the search\n(mean square of log10(measured rho_50 / predicted radius), dex squared; log scale)")
    ax.legend(loc="lower center", bbox_to_anchor=(0.5, 1.0), ncol=2)
    fig.text(0.99, 0.005, NOTE, ha="right", va="bottom", fontsize=7, color=INK2)
    fig.tight_layout()
    fig.savefig(os.path.join(R, "fig1_null.png"))
    plt.close(fig)


def fig_units():
    tags = [t for t in ("family_group", "family_group_orbit_inputs") if have("top_%s.csv" % t)]
    B = pd.read_csv(os.path.join(R, "baselines_family_group.csv"))
    s = json.load(open(os.path.join(R, "summary_family_group.json")))
    units = s["units"]
    series = []
    q = B[B.formula.str.startswith("one best radius") & (B.read_on == B.fold_left_out)].set_index("read_on").rms_x
    series.append(("one radius fitted on the other groups", q, GREY, "o"))
    q = B[B.formula.str.startswith("form V of campaign 1")].set_index("read_on").rms_x
    series.append(("form V of campaign 1 (no number refitted)", q, ORANGE, "s"))
    for tag, col, mk, lab in zip(tags, (BLUE, AQUA), ("D", "^"), ("best formula, all 29 inputs", "best formula, 27 inputs of the orbit")):
        T = pd.read_csv(os.path.join(R, "top_%s.csv" % tag))
        T = T[(T.formula == T.formula.iloc[0]) & (T.read_on == T.fold_left_out)]
        series.append(("%s:\n%s" % (lab, T.formula.iloc[0]), T.set_index("read_on").rms_x, col, mk))
    fig, ax = plt.subplots(figsize=(8.2, 4.6))
    for name, q, col, mk in series:
        ax.scatter([q[u] for u in units], range(len(units))[::-1], s=46, color=col, marker=mk, edgecolor="white", linewidth=0.8,
                   label=name, zorder=3)
    ax.set_yticks(range(len(units)))
    ax.set_yticklabels(units[::-1])
    ax.set_xscale("log")
    ax.set_xticks([0.1, 0.2, 0.3, 0.5, 1.0, 1.5])
    ax.set_xticklabels(["0.1", "0.2", "0.3", "0.5", "1", "1.5"])
    ax.grid(axis="both")
    ax.set_xlabel("Root mean square of log10(measured rho_50 / predicted radius) on the left-out family group (dex; log scale)")
    ax.set_ylabel("Family group left out of the fit")
    ax.legend(loc="lower center", bbox_to_anchor=(0.45, 1.0), ncol=2, fontsize=7.5)
    fig.text(0.99, 0.005, NOTE, ha="right", va="bottom", fontsize=7, color=INK2)
    fig.tight_layout()
    fig.savefig(os.path.join(R, "fig2_left_out_groups.png"))
    plt.close(fig)


def fig_scatter(tag, inputs, fname):
    S.set_inputs(inputs)
    d, X, y, unit, units = S.load("family_group")
    F = S.formula_table()
    T = pd.read_csv(os.path.join(R, "top_%s.csv" % tag))
    name = T.formula.iloc[0]
    row = None
    for _, r in F.iterrows():  # find the formula by its text
        if S.text(r) == name:
            row = r
            break
    pv = np.log10(d.P_V.to_numpy())
    fig, axs = plt.subplots(2, 4, figsize=(11, 6.0), sharex=True, sharey=True)
    lo, hi = -5.3, 0.0
    for g, ax in enumerate(axs.ravel()):
        _, pred = S.fit_predict(row, X, y, unit, [u for u in range(len(units)) if u != g])
        m = unit == g
        ax.plot([lo, hi], [lo, hi], color="#bbbbbb", lw=1, zorder=1)
        ax.scatter(pv[m], y[m], s=9, color=GREY, marker="s", linewidth=0, alpha=0.8, zorder=2,
                   label="form V of campaign 1 (no number refitted)" if g == 0 else None)
        ax.scatter(pred[m], y[m], s=9, color=BLUE, linewidth=0, alpha=0.9, zorder=3,
                   label="the formula, free numbers from the other seven groups" if g == 0 else None)
        ax.set_title("%s left out (%d orbits)" % (units[g], m.sum()), fontsize=8.5, color=INK)
        ax.set_xlim(lo, hi)
        ax.set_ylim(lo, hi)
        ax.grid(True)
        ax.set_aspect("equal")
    for ax in axs[1]:
        ax.set_xlabel("log10 of the predicted radius")
    for ax in axs[:, 0]:
        ax.set_ylabel("log10 of the measured rho_50\n(regular over 2,000 periods)")
    fig.legend(loc="upper center", ncol=2, bbox_to_anchor=(0.5, 0.955))
    fig.suptitle("Measured against predicted radius, each family group predicted without its own orbits: %s" % name, fontsize=9.5, y=0.995)
    fig.text(0.99, 0.005, NOTE + " The grey line is equality.", ha="right", va="bottom", fontsize=7, color=INK2)
    fig.tight_layout(rect=(0, 0.015, 1, 0.93))
    fig.savefig(os.path.join(R, fname))
    plt.close(fig)
    S.set_inputs("all")


def fig_free_numbers(tag, fname):
    T = pd.read_csv(os.path.join(R, "top_%s.csv" % tag))
    T = T[(T.read_on == T.fold_left_out) | (T.fold_left_out == "none (in sample)")]
    names = T.formula.unique()[:5]
    fig, axs = plt.subplots(1, len(names), figsize=(2.75 * len(names), 3.9), sharey=True)
    for ax, name in zip(np.atleast_1d(axs), names):
        g = T[T.formula == name]
        xs = np.arange(len(g))
        for c, lab, col, mk in (("par_log10_A", "log10 A", BLUE, "o"), ("par_a", "a", ORANGE, "s"), ("par_b", "b", AQUA, "^"),
                                ("par_log10_B", "log10 B", AQUA, "^")):
            if c in g and g[c].notna().any():
                ax.plot(xs, g[c], color=col, lw=1.5, marker=mk, ms=5, markeredgecolor="white", label=lab)
                ax.text(xs[-1] + 0.25, g[c].iloc[-1], lab, color=INK, fontsize=7.5, va="center")
        ax.axhline(0, color="#bbbbbb", lw=0.8)
        ax.set_xticks(xs)
        ax.set_xticklabels(["none"] + [u[:3] for u in g.fold_left_out.iloc[1:]], rotation=90, fontsize=7)
        ax.set_xlim(-0.5, len(g) + 0.9)
        ax.set_title(name.replace("P = ", "").replace(" * ", " "), fontsize=7.2, color=INK)
        ax.grid(axis="y")
        ax.set_xlabel("Family group left out of the fit")
    np.atleast_1d(axs)[0].set_ylabel("Value of the free number")
    fig.suptitle("Free numbers of the five best formulas, fold by fold (%s)" % tag, fontsize=9.5)
    fig.text(0.99, 0.005, NOTE, ha="right", va="bottom", fontsize=7, color=INK2)
    fig.tight_layout(rect=(0, 0.015, 1, 0.96))
    fig.savefig(os.path.join(R, fname))
    plt.close(fig)


def fig_record():
    if not have("phase_check_h3.csv"):
        return
    d, X, y, unit, units = S.load("family_group")
    t = pd.read_csv(os.path.join(R, "phase_check_h3.csv"))
    t = t[(t.status == "ok") & t.h3_max.notna()]
    w = t.pivot(index="uid", columns="variant", values="h3_max").join(d.set_index("uid").family_group)
    ph = [c for c in w.columns if str(c).startswith("phase_")]
    bo = [c for c in w.columns if str(c).startswith("bodies_")]
    w["fp"] = np.sqrt(w[ph].max(1, skipna=False) / w[ph].min(1, skipna=False))
    w["fb"] = np.sqrt(w[["phase_0.00"] + bo].max(1, skipna=False) / w[["phase_0.00"] + bo].min(1, skipna=False))
    fig, ax = plt.subplots(figsize=(8.2, 4.4))
    rng = np.random.default_rng(2)
    for k, u in enumerate(units):
        q = w[w.family_group == u]
        yy = len(units) - 1 - k
        v = q.fp.dropna()
        ax.scatter(v, yy + 0.16 + rng.uniform(-0.1, 0.1, len(v)), s=10, color=BLUE, linewidth=0,
                   label="four starting phases of the record" if k == 0 else None)
        v = q.fb.dropna()
        if len(v):
            ax.scatter(v, yy - 0.2 + rng.uniform(-0.1, 0.1, len(v)), s=10, color=ORANGE, marker="s", linewidth=0,
                       label="three numberings of the bodies (G05, G08, G09 only)" if u == "G05_lagrange" else None)
    ax.set_yticks(range(len(units)))
    ax.set_yticklabels(units[::-1])
    ax.set_xscale("log")
    ax.grid(axis="x")
    ax.set_xlabel("Largest N3c divided by smallest N3c of one orbit, over records of the same orbit (log scale; 1 = a property of the orbit)")
    ax.set_ylabel("Family group")
    ax.legend(loc="lower center", bbox_to_anchor=(0.45, 1.0), ncol=2)
    fig.text(0.99, 0.005, NOTE, ha="right", va="bottom", fontsize=7, color=INK2)
    fig.tight_layout()
    fig.savefig(os.path.join(R, "fig5_record_dependence_of_N3c.png"))
    plt.close(fig)


if __name__ == "__main__":
    fig_null()
    fig_units()
    fig_scatter("family_group", "all", "fig3a_measured_vs_predicted_all_inputs.png")
    if have("top_family_group_orbit_inputs.csv"):
        fig_scatter("family_group_orbit_inputs", "orbit", "fig3b_measured_vs_predicted_orbit_inputs.png")
        fig_free_numbers("family_group_orbit_inputs", "fig4b_free_numbers_orbit_inputs.png")
    fig_free_numbers("family_group", "fig4a_free_numbers_all_inputs.png")
    fig_record()
    print("figures written")
