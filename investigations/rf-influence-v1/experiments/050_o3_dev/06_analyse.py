"""Tables and figures of experiment 050 from the stored runs and the frozen thresholds.

Run:  .env/bin/python experiments/050_o3_dev/06_analyse.py        (about 10 s, one core)
In:   results/050_o3_dev/runs.jsonl, recheck_*.jsonl, thresholds.json, controls.json
Out:  results/050_o3_dev/share_table.csv, summary.json, tables.md, fig_share.png, fig_outcomes.png,
      fig_indicators.png
"""
import csv
import json

import numpy as np

from common import (CALIB_CHAOTIC, CALIB_REGULAR, HORIZONS_BASE, HORIZONS_LONG, OUT, RHOS, RUNS, RUNS_LONG, by_control,
                    load_controls, load_thresholds, read_jsonl)
from rfi import neighbourhood as nb

ORDER = ["figure8", "lagrange_inside", "lagrange_just_outside", "lagrange_far_outside", "euler",
         "roadmap2_stable", "roadmap2_weakly_unstable", "roadmap2_unstable"]
TITLE = {"figure8": "Figure-eight", "lagrange_inside": "Lagrange, beta = 0.29 (inside Routh range)",
         "lagrange_just_outside": "Lagrange, beta = 1.006 (just outside)", "lagrange_far_outside": "Lagrange, beta = 9 (far outside)",
         "euler": "Euler, equal masses", "roadmap2_stable": "Dev. family, lin. stable (margin 0.031)",
         "roadmap2_weakly_unstable": "Dev. family, lin. unstable (margin -0.0032)",
         "roadmap2_unstable": "Dev. family, lin. unstable (margin -1.27)"}

controls = load_controls()
thr = load_thresholds()
res = by_control(controls, read_jsonl(RUNS))
keys = [k for k in ORDER if res.get(k)]
md = []


def fmt(x, nd=2):
    return "-" if x is None else (f"{x:.{nd}f}" if abs(x) >= 1e-2 or x == 0 else f"{x:.1e}")


# ---------------------------------------------------------------- share tables
tables = {k: {h: nb.share_table(res[k], h, thr) for h in HORIZONS_BASE} for k in keys}
with (OUT / "share_table.csv").open("w", newline="") as fh:
    cols = ["control", "orbit", "rho", "horizon", "n", "regular", "chaotic", "escape", "close", "steplimit", "unreliable", "fail",
            "share", "lo", "hi", "flag_both", "flag_drift_only", "flag_megno_only", "max_energy_err"]
    wr = csv.DictWriter(fh, cols, extrasaction="ignore")
    wr.writeheader()
    for k in keys:
        for h in HORIZONS_BASE:
            for row in tables[k][h]:
                wr.writerow({"control": k, **row})

md.append("### Regular share (regular for N periods at distance rho), 64 neighbours per cell, Wilson 95 % interval\n")
for h in HORIZONS_BASE:
    md.append(f"\n**N = {h} periods**\n")
    md.append("| control | " + " | ".join(f"rho = {r:g}" for r in RHOS) + " |")
    md.append("|---|" + "---|" * len(RHOS))
    for k in keys:
        cells = {row["rho_index"]: f"{row['share']:.2f} [{row['lo']:.2f}, {row['hi']:.2f}]" for row in tables[k][h]}
        md.append(f"| {k} | " + " | ".join(cells.get(j, "-") for j in range(len(RHOS))) + " |")

md.append("\n### Outcome counts at N = 2000 (regular / chaotic / escape / close approach / step limit / unreliable / failed), of 64\n")
md.append("| control | " + " | ".join(f"rho = {r:g}" for r in RHOS) + " |")
md.append("|---|" + "---|" * len(RHOS))
for k in keys:
    cells = {row["rho_index"]: "/".join(str(row[c]) for c in ("regular", "chaotic", "escape", "close", "steplimit", "unreliable", "fail"))
             for row in tables[k][HORIZONS_BASE[-1]]}
    md.append(f"| {k} | " + " | ".join(cells.get(j, "-") for j in range(len(RHOS))) + " |")

md.append("\n### Which indicator flags the neighbours alive at N = 2000 (both / drift only / MEGNO only)\n")
md.append("| control | " + " | ".join(f"rho = {r:g}" for r in RHOS) + " |")
md.append("|---|" + "---|" * len(RHOS))
for k in keys:
    cells = {row["rho_index"]: f"{row['flag_both']}/{row['flag_drift_only']}/{row['flag_megno_only']}" for row in tables[k][HORIZONS_BASE[-1]]}
    md.append(f"| {k} | " + " | ".join(cells.get(j, "-") for j in range(len(RHOS))) + " |")

# ---------------------------------------------------------------- confined regular share
AMP_MAX = 10.0


amplification = nb.amplification


md.append(f"\n### Regular AND confined share at N = 2000: regular, and largest shape excursion over the run at most {AMP_MAX:g} times that of the first period\n")
md.append("| control | " + " | ".join(f"rho = {r:g}" for r in RHOS) + " |")
md.append("|---|" + "---|" * len(RHOS))
confined = {}
for k in keys:
    cells, confined[k] = [], {}
    for j, rho in enumerate(RHOS):
        rs_ = [r for r in res[k] if r["rho_index"] == j]
        if not rs_:
            cells.append("-")
            continue
        reg = [r for r in rs_ if nb.classify(r, HORIZONS_BASE[-1], thr) == "regular"]
        conf = [r for r in reg if amplification(r, HORIZONS_BASE[-1]) <= AMP_MAX]
        amps = [amplification(r, HORIZONS_BASE[-1]) for r in reg]
        lo, hi = nb.wilson(len(conf), len(rs_))
        confined[k][f"{rho:g}"] = {"n": len(rs_), "regular": len(reg), "regular_and_confined": len(conf), "lo": lo, "hi": hi,
                                  "amplification_median_regular": float(np.median(amps)) if amps else None,
                                  "amplification_max_regular": float(max(amps)) if amps else None}
        cells.append(f"{len(conf) / len(rs_):.2f} (amp. med {np.median(amps):.3g}, max {max(amps):.3g})" if amps else "0.00")
    md.append(f"| {k} | " + " | ".join(cells) + " |")

# ---------------------------------------------------------------- regular radius and its sensitivity
summary = {"thresholds": thr, "regular_radius": {}, "flips": {}, "recheck": {}, "indicator_quantiles": {}, "energy": {},
           "confined": confined, "amplification_max_for_confined": AMP_MAX, "long": {}}
variants = {"frozen": thr, "drift/10": {**thr, "drift": thr["drift"] / 10}, "drift x10": {**thr, "drift": thr["drift"] * 10},
            "megno 2.5": {**thr, "megno": 2.5}, "megno 5": {**thr, "megno": 5.0}, "megno 10": {**thr, "megno": 10.0},
            "drift only": {**thr, "megno": float("inf")}, "megno only": {**thr, "drift": float("inf")}}
md.append("\n### Regular radius (largest rho of the ladder with share >= 0.9 at it and at every smaller rho; 0 = not even at 1e-4) and rho_50\n")
md.append("| control | " + " | ".join(f"N = {h}" for h in HORIZONS_BASE) + " | rho_50 at N = 2000 | level 0.8 / 0.95 at N = 2000 |")
md.append("|---|" + "---|" * (len(HORIZONS_BASE) + 2))
for k in keys:
    rr = {h: nb.regular_radius(tables[k][h], 0.9) for h in HORIZONS_BASE}
    hl = HORIZONS_BASE[-1]
    lv = [nb.regular_radius(tables[k][hl], lev)["regular_radius"] for lev in (0.8, 0.95)]
    summary["regular_radius"][k] = {"by_horizon": {str(h): rr[h] for h in HORIZONS_BASE}, "level_0.8": lv[0], "level_0.95": lv[1], "by_threshold_variant": {}}
    md.append(f"| {k} | " + " | ".join(f"{rr[h]['regular_radius']:g}" for h in HORIZONS_BASE)
              + f" | {'-' if rr[hl]['rho_50'] is None else format(rr[hl]['rho_50'], '.2g')} | {lv[0]:g} / {lv[1]:g} |")
md.append("\n### Sensitivity of the regular radius (N = 2000, level 0.9) to the thresholds\n")
md.append("| control | " + " | ".join(variants) + " |")
md.append("|---|" + "---|" * len(variants))
for k in keys:
    vals = []
    for name, t in variants.items():
        v = nb.regular_radius(nb.share_table(res[k], HORIZONS_BASE[-1], t), 0.9)["regular_radius"]
        summary["regular_radius"][k]["by_threshold_variant"][name] = v
        vals.append(f"{v:g}")
    md.append(f"| {k} | " + " | ".join(vals) + " |")

md.append("\n### Regular share at N = 2000 under other thresholds, for the controls where it matters\n")
md.append("| control | variant | " + " | ".join(f"rho = {r:g}" for r in RHOS) + " |")
md.append("|---|---|" + "---|" * len(RHOS))
summary["share_by_threshold_variant"] = {}
for k in keys:
    base = [row["share"] for row in tables[k][HORIZONS_BASE[-1]]]
    summary["share_by_threshold_variant"][k] = {}
    for name, t in variants.items():
        sh = [row["share"] for row in nb.share_table(res[k], HORIZONS_BASE[-1], t)]
        summary["share_by_threshold_variant"][k][name] = sh
        if name in ("frozen", "drift/10", "drift x10", "megno only") and (name == "frozen" or sh != base) and max(base) > 0:
            md.append(f"| {k} | {name} | " + " | ".join(f"{v:.2f}" for v in sh) + " |")

# ---------------------------------------------------------------- flips when N is doubled
md.append("\n### Label flips when N is doubled (same runs; a flip = regular <-> not regular)\n")
md.append("| control | n | 500 -> 1000: flips (reg->not, not->reg) | 1000 -> 2000: flips (reg->not, not->reg) |")
md.append("|---|---|---|---|")
tot = {(a, b): [0, 0, 0, 0] for a, b in zip(HORIZONS_BASE[:-1], HORIZONS_BASE[1:])}
for k in keys:
    cells = []
    summary["flips"][k] = {}
    for a, b in zip(HORIZONS_BASE[:-1], HORIZONS_BASE[1:]):
        f = nb.flip_rate(res[k], a, b, thr)
        summary["flips"][k][f"{a}->{b}"] = f
        summary["flips"][k][f"{a}->{b} by rho"] = {f"{RHOS[j]:g}": nb.flip_rate([r for r in res[k] if r["rho_index"] == j], a, b, thr)
                                                    for j in range(len(RHOS))}
        for i, key in enumerate(("n", "flips", "regular_to_not", "not_to_regular")):
            tot[(a, b)][i] += f[key]
        cells.append(f"{f['flips']} ({f['regular_to_not']}, {f['not_to_regular']}) = {100 * f['rate']:.1f} %")
    md.append(f"| {k} | {len(res[k])} | " + " | ".join(cells) + " |")
md.append("| **all** | " + str(tot[(500, 1000)][0]) + " | " + " | ".join(
    f"{t[1]} ({t[2]}, {t[3]}) = {100 * t[1] / max(t[0], 1):.1f} %" for t in tot.values()) + " |")
summary["flips"]["all"] = {f"{a}->{b}": dict(zip(("n", "flips", "regular_to_not", "not_to_regular"), t)) for (a, b), t in tot.items()}

# ---------------------------------------------------------------- rechecks
all_runs = [r for k in keys for r in res[k]]
md.append("\n### Flips on re-run subsets (same neighbours)\n")
md.append("| check | horizon | n matched | flips (ladder regular -> re-run not, the reverse) | any label change |")
md.append("|---|---|---|---|---|")
for name, fn, hzs in (("tolerance 1e-15 (double)", "recheck_tol.jsonl", HORIZONS_BASE), ("other tangent vector (MEGNO flag only)", "recheck_tangent.jsonl", HORIZONS_BASE),
                      ("113-bit, tolerance 1e-30", "recheck_mp.jsonl", [500, 1000])):
    rr = read_jsonl(OUT / fn)
    if not rr:
        continue
    summary["recheck"][name] = {}
    for h in hzs:
        sub = [r for r in rr if str(h) in r.get("horizons", {})]
        t = thr if "tangent" not in name else {**thr, "drift": float("inf")}
        f = nb.paired_flip_rate(all_runs, sub, h, t)
        summary["recheck"][name][str(h)] = f
        md.append(f"| {name} | {h} | {f['n']} | {f['flips']} ({f['a_regular_b_not']}, {f['a_not_b_regular']}) | {f['label_changes_any']} |")

# ---------------------------------------------------------------- longer runs
long_res = by_control(controls, read_jsonl(RUNS_LONG))
if any(long_res.values()):
    md.append("\n### Longer runs (same neighbours as the ladder, N = 8000): share at each horizon, flips when N is doubled\n")
    md.append("| control | rho | n | share N = 2000 | N = 4000 | N = 8000 | flips 2000 -> 4000 (reg->not, not->reg) | flips 4000 -> 8000 | differs from ladder label at 2000 |")
    md.append("|---|---|---|---|---|---|---|---|---|")
    for k in keys:
        for j, rho in enumerate(RHOS):
            rs_ = [r for r in long_res.get(k, []) if r["rho_index"] == j]
            if not rs_:
                continue
            sh = [sum(nb.classify(r, h, thr) == "regular" for r in rs_) / len(rs_) for h in HORIZONS_LONG]
            f1, f2 = nb.flip_rate(rs_, HORIZONS_LONG[0], HORIZONS_LONG[1], thr), nb.flip_rate(rs_, HORIZONS_LONG[1], HORIZONS_LONG[2], thr)
            same = nb.paired_flip_rate([r for r in res[k] if r["rho_index"] == j], rs_, HORIZONS_LONG[0], thr)
            summary["long"][f"{k}@{rho:g}"] = {"n": len(rs_), "share": dict(zip(map(str, HORIZONS_LONG), sh)), "flips_2000_4000": f1,
                                               "flips_4000_8000": f2, "vs_ladder_2000": same}
            md.append(f"| {k} | {rho:g} | {len(rs_)} | {sh[0]:.2f} | {sh[1]:.2f} | {sh[2]:.2f} | {f1['flips']} ({f1['regular_to_not']}, {f1['not_to_regular']}) | "
                      f"{f2['flips']} ({f2['regular_to_not']}, {f2['not_to_regular']}) | {same['label_changes_any']} of {same['n']} |")

# ---------------------------------------------------------------- indicator values on the controls
md.append("\n### Indicator values of the neighbours alive at N = 2000: median and maximum of the drift, median and maximum of MEGNO, median excursion / rho\n")
md.append("| control | rho | alive | drift median | drift max | MEGNO median | MEGNO max | excursion / rho median | max energy error |")
md.append("|---|---|---|---|---|---|---|---|---|")
hl = str(HORIZONS_BASE[-1])
for k in keys:
    summary["indicator_quantiles"][k] = {}
    for j, rho in enumerate(RHOS):
        hs = [(r["horizons"][hl], r) for r in res[k] if r["rho_index"] == j and r["horizons"].get(hl, {}).get("alive")]
        if not hs:
            md.append(f"| {k} | {rho:g} | 0 | - | - | - | - | - | - |")
            continue
        d = np.array([h["drift"] for h, _ in hs])
        g = np.array([h["megno"] for h, _ in hs])
        e = np.array([h["excursion"] / rho for h, _ in hs])
        en = max(h.get("energy_err", 0.0) for h, _ in hs)
        summary["indicator_quantiles"][k][f"{rho:g}"] = {"alive": len(hs), "drift_median": float(np.median(d)), "drift_max": float(d.max()),
                                                          "megno_median": float(np.median(g)), "megno_max": float(g.max()),
                                                          "excursion_over_rho_median": float(np.median(e)), "max_energy_err": en}
        md.append(f"| {k} | {rho:g} | {len(hs)} | {np.median(d):.1e} | {d.max():.1e} | {np.median(g):.2f} | {g.max():.2f} | {np.median(e):.3g} | {en:.1e} |")
    summary["energy"][k] = {"max_energy_err_all_runs": float(max((r.get("energy_err", 0.0) for r in res[k]), default=0.0)),
                            "max_angmom_err_all_runs": float(max((r.get("angmom_err", 0.0) for r in res[k]), default=0.0)),
                            "max_level_residual": float(max((r.get("level_residual", 0.0) for r in res[k]), default=0.0)),
                            "max_sym_overlap": float(max((r.get("sym_overlap", 0.0) for r in res[k]), default=0.0)),
                            "max_norm_error": float(max((abs(r.get("norm", r["rho"]) / r["rho"] - 1) for r in res[k]), default=0.0))}

# time to escape / close approach
md.append("\n### Time of escape or close approach (periods): median [min, max] over the neighbours that ended that way, all rho pooled\n")
md.append("| control | escapes | escape time | close approaches | close-approach time |")
md.append("|---|---|---|---|---|")
for k in keys:
    te = [r["t_end"] for r in res[k] if r.get("status") == "escape"]
    tc = [r["t_end"] for r in res[k] if r.get("status") == "close"]
    q = lambda v: "-" if not v else f"{np.median(v):.0f} [{min(v):.0f}, {max(v):.0f}]"  # noqa: E731
    md.append(f"| {k} | {len(te)} | {q(te)} | {len(tc)} | {q(tc)} |")

(OUT / "summary.json").write_text(json.dumps(summary, indent=1))
(OUT / "tables.md").write_text("\n".join(md) + "\n")
print("\n".join(md))

# ---------------------------------------------------------------- figures (static PNG)
import matplotlib  # noqa: E402

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

INK, INK2, GRID = "#191919", "#666666", "#e6e6e6"
C = ["#257de0", "#f47230", "#00b894", "#f2a600"]      # categorical slots 1-4, fixed order
plt.rcParams.update({"font.size": 9, "axes.edgecolor": GRID, "axes.labelcolor": INK2, "xtick.color": INK2, "ytick.color": INK2,
                     "text.color": INK, "axes.titlesize": 9.5, "axes.titleweight": "bold", "axes.titlelocation": "left",
                     "axes.spines.top": False, "axes.spines.right": False, "figure.facecolor": "white"})

# fig 1: share against rho, small multiples per control, one line per horizon
n = len(keys)
fig, axes = plt.subplots(2, (n + 1) // 2, figsize=(3.3 * ((n + 1) // 2), 5.6), sharex=True, sharey=True)
for ax, k in zip(axes.ravel(), keys):
    for i, h in enumerate(HORIZONS_BASE):
        rows = tables[k][h]
        x = [r["rho"] for r in rows]
        y = [r["share"] for r in rows]
        ax.plot(x, y, color=C[i], lw=2, marker="o", ms=4.5, mec="white", mew=1, label=f"N = {h}", zorder=3 + i)
        if h == HORIZONS_BASE[-1]:
            ax.vlines(x, [r["lo"] for r in rows], [r["hi"] for r in rows], color=C[i], lw=1, alpha=0.7, zorder=2)
    ax.axhline(0.9, color=INK2, lw=0.8, ls=(0, (4, 3)), zorder=1)
    ax.set_xscale("log")
    ax.set_ylim(-0.04, 1.04)
    ax.set_title(TITLE[k], fontsize=8.5)
    ax.grid(axis="y", color=GRID, lw=0.6)
    ax.tick_params(length=0)
for ax in axes.ravel()[n:]:
    ax.axis("off")
for ax in axes[-1]:
    ax.set_xlabel("distance rho (scale-free norm)")
for ax in axes[:, 0]:
    ax.set_ylabel("share regular for N periods")
axes[0, 0].legend(frameon=False, loc="lower left", fontsize=8)
axes[0, 0].text(1.1e-4, 0.92, "0.9 level", color=INK2, fontsize=7.5, va="bottom")
fig.suptitle("Share of 64 neighbours that look regular for N periods, against distance rho (bars: Wilson 95 % interval at N = 2000)",
             x=0.01, ha="left", fontsize=10.5, fontweight="bold")
fig.tight_layout(rect=(0, 0, 1, 0.95))
fig.savefig(OUT / "fig_share.png", dpi=160)
plt.close(fig)

# fig 2: outcome composition at N = 2000, stacked bars per rho, small multiples per control
fig, axes = plt.subplots(2, (n + 1) // 2, figsize=(3.3 * ((n + 1) // 2), 5.6), sharex=True, sharey=True)
cats = [("regular", "regular", C[0]), ("chaotic", "chaotic (indicator)", C[1]), ("escape", "escape", C[2]), ("close", "close approach", C[3]),
        ("other", "step limit / unreliable", "#9c9c9c")]
for ax, k in zip(axes.ravel(), keys):
    rows = tables[k][HORIZONS_BASE[-1]]
    bottom = np.zeros(len(rows))
    xs = np.arange(len(rows))
    for name, label, col in cats:
        v = np.array([(r["steplimit"] + r["unreliable"] + r["fail"]) if name == "other" else r[name] for r in rows], dtype=float)
        ax.bar(xs, v, bottom=bottom, width=0.72, color=col, edgecolor="white", linewidth=1.2, label=label)
        bottom += v
    ax.set_xticks(xs)
    ax.set_xticklabels([f"{r['rho']:g}" for r in rows], rotation=45, fontsize=7.5)
    ax.set_title(TITLE[k], fontsize=8.5)
    ax.grid(axis="y", color=GRID, lw=0.6)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)
for ax in axes.ravel()[n:]:
    ax.axis("off")
for ax in axes[-1]:
    ax.set_xlabel("distance rho")
for ax in axes[:, 0]:
    ax.set_ylabel("neighbours (of 64)")
fig.legend(*axes[0, 0].get_legend_handles_labels(), frameon=False, loc="upper right", ncol=5, fontsize=8.5, bbox_to_anchor=(0.995, 0.935))
fig.suptitle("Outcome of each neighbour after N = 2000 periods", x=0.01, ha="left", fontsize=10.5, fontweight="bold")
fig.tight_layout(rect=(0, 0, 1, 0.9))
fig.savefig(OUT / "fig_outcomes.png", dpi=160)
plt.close(fig)

# fig 3: the two indicators on the calibration classes, N = 1000
fig, ax = plt.subplots(figsize=(6.4, 4.4))
for i, (cls, sets) in enumerate((("regular class (Lagrange inside, figure-eight; small rho)", CALIB_REGULAR),
                                 ("chaotic class (Euler, Lagrange far outside)", CALIB_CHAOTIC))):
    pts = [(max(r["horizons"]["1000"]["drift"], 1e-14), r["horizons"]["1000"]["megno"]) for key, idx in sets.items()
           for r in res.get(key, []) if r["rho_index"] in idx and r["horizons"].get("1000", {}).get("alive")]
    if pts:
        d, g = np.array(pts).T
        ax.scatter(d, np.clip(g, 1e-3, None), s=22, color=C[i], edgecolor="white", linewidth=0.6, label=f"{cls}, n = {len(pts)}", zorder=3)
ax.axvline(thr["drift"], color=INK2, lw=0.9, ls=(0, (4, 3)))
ax.axhline(thr["megno"], color=INK2, lw=0.9, ls=(0, (4, 3)))
ax.text(thr["drift"] * 1.3, 1.2e-3, f"drift threshold {thr['drift']:g}", color=INK2, fontsize=8, rotation=90, va="bottom")
ax.text(thr["drift"] * 4, thr["megno"] * 1.15, f"MEGNO threshold {thr['megno']:g}", color=INK2, fontsize=8)
ax.set_xscale("log")
ax.set_yscale("log")
ax.set_xlabel("frequency drift between the two halves (relative, leading line)")
ax.set_ylabel("MEGNO, time-averaged")
ax.set_title("Indicator values of calibration neighbours alive at N = 1000 periods\n(MEGNO values below 0.001 are drawn at 0.001)", fontsize=9)
ax.grid(color=GRID, lw=0.6)
ax.set_axisbelow(True)
ax.tick_params(length=0)
ax.legend(frameon=False, fontsize=8, loc="upper left")
fig.tight_layout()
fig.savefig(OUT / "fig_indicators.png", dpi=160)
plt.close(fig)
print("figures written")

# ---------------------------------------------------------------- N = 2000 labels under other drift thresholds against N = 8000 labels
long_all = [r for k in keys for r in long_res.get(k, [])]
if long_all:
    rows_md = ["\n### How well N = 2000 labels under other drift thresholds match the N = 8000 labels at the frozen thresholds (long-run neighbours)\n",
               "| drift threshold at N = 2000 | n | regular at both | regular at 2000 only | regular at 8000 only | regular at neither | disagreement |",
               "|---|---|---|---|---|---|---|"]
    ref = [nb.classify(r, HORIZONS_LONG[-1], thr) == "regular" for r in long_all]
    summary["n2000_variants_vs_n8000"] = {}
    for name, t in (("1e-8", {**thr, "drift": 1e-8}), ("1e-7 (frozen)", thr), ("3e-7", {**thr, "drift": 3e-7}), ("1e-6", {**thr, "drift": 1e-6}),
                    ("3e-6", {**thr, "drift": 3e-6}), ("none (MEGNO only)", {**thr, "drift": float("inf")})):
        lab = [nb.classify(r, HORIZONS_LONG[0], t) == "regular" for r in long_all]
        a = sum(p and q for p, q in zip(lab, ref))
        b = sum(p and not q for p, q in zip(lab, ref))
        c = sum(q and not p for p, q in zip(lab, ref))
        d = len(ref) - a - b - c
        summary["n2000_variants_vs_n8000"][name] = {"n": len(ref), "both": a, "only_2000": b, "only_8000": c, "neither": d}
        rows_md.append(f"| {name} | {len(ref)} | {a} | {b} | {c} | {d} | {100 * (b + c) / len(ref):.1f} % |")
    (OUT / "summary.json").write_text(json.dumps(summary, indent=1))
    with (OUT / "tables.md").open("a") as fh:
        fh.write("\n".join(rows_md) + "\n")
    print("\n".join(rows_md))
