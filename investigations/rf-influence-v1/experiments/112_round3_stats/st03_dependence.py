"""Experiment 112, step 3: dependence between orbits on a mass grid, as far as the data allow.

DEVELOPMENT PHASE, EXPLORATORY. Two questions, on the development stand-ins:
 1. Are the errors of neighbouring orbits alike? For each in-scope orbit with a radius inside
    the ladder, x = log10(measured rho_50 / rho_geo) is paired with the x of its nearest
    neighbour in the mass plane (distance in the ranks of m1 and m2, each scaled to 0..1). The
    correlation over the pairs is compared with 5,000 shuffles of x among the orbits. The same for
    log10 rho_50 itself.
 2. How much wider do the intervals get when mass cells are resampled in place of single orbits?
    The registered cells (4 x 4 cells of equal count from m1, then m2: r3_analyse.mass_cells) and,
    for comparison, 3 x 3 and 5 x 5 cells; 10,000 resamples each; statistics: near-pair accuracy
    of P, P minus C1, P minus C0, median x of P, half width of x of P.
The stand-in for D has 26 in-scope orbits; for it the second question is also answered with
every linearly stable orbit of R3 counted (48 orbits).

Writes results/112_round3_stats/dependence.json, dependence.md.
"""
from __future__ import annotations

import sys
import time

import numpy as np

import st_lib as L

R = L.R
STATS = ["near_P", "diff_P_C1", "diff_P_C0", "median_x_P", "half_width_x_P"]


def rank01(v):
    r = np.argsort(np.argsort(v, kind="stable"), kind="stable").astype(float)
    return r / max(len(v) - 1, 1)


def nn_correlation(u, v, x, rng, n_shuffle=5000):
    a, b = rank01(u), rank01(v)
    d = np.hypot(a[:, None] - a[None, :], b[:, None] - b[None, :])
    np.fill_diagonal(d, np.inf)
    nn = d.argmin(axis=1)
    obs = float(np.corrcoef(x, x[nn])[0, 1])
    null = np.empty(n_shuffle)
    for i in range(n_shuffle):
        xs = x[rng.permutation(len(x))]
        null[i] = np.corrcoef(xs, xs[nn])[0, 1]
    return {"correlation_with_nearest_neighbour": obs, "shuffle_mean": float(null.mean()), "shuffle_p95": float(np.percentile(null, 95)),
            "share_of_shuffles_at_least_as_large": float((np.sum(null >= obs) + 1) / (n_shuffle + 1)), "n": int(len(x))}


def widths(o, s, name, scope, n_boot=10000):
    o, s = R.normalise_tables(o, s)
    ids = o["orbit"].tolist()
    rungs, share, _ = R.share_matrix(ids, s)
    E = R.Engine(rungs, share)
    stable = o["linearly_stable"].to_numpy()
    preds = {c: np.where(stable, o[c].to_numpy(float), 0.0) for c in [R.PRIMARY, R.COMPARATOR]}
    S = R.Scorer(E, preds, scope, None, None)
    mem = np.flatnonzero(scope)
    out = {"n": int(len(mem))}
    rng = np.random.default_rng([L.SEED, 30])
    base = S.bar_statistics(R.weights_orbits(rng, mem, E.n_orb, n_boot))
    iv = {k: R.interval(base[k]) for k in STATS}
    out["orbits"] = iv
    for g in (3, 4, 5):
        if len(mem) < 2 * g * g:
            out[f"cells_{g}x{g}"] = None
            continue
        cells = np.full(E.n_orb, -1)
        cells[mem] = R.mass_cells(o["m1"].to_numpy(float)[mem], o["m2"].to_numpy(float)[mem], [ids[i] for i in mem], g)
        rng = np.random.default_rng([L.SEED, 30 + g])
        st = S.bar_statistics(R.weights_cells(rng, mem, cells, E.n_orb, n_boot))
        e = {k: R.interval(st[k]) for k in STATS}
        e["width_ratio"] = {k: float((e[k][1] - e[k][0]) / (iv[k][1] - iv[k][0])) for k in STATS}
        out[f"cells_{g}x{g}"] = e
    return out


def main():
    t0 = time.time()
    print("DEVELOPMENT PHASE, EXPLORATORY: dependence between development orbits on the mass grid; nothing here is a test.")
    out = {"status": "DEVELOPMENT PHASE, exploratory"}
    f = L.fmt
    md = ["# Experiment 112: dependence between orbits on a mass grid (DEVELOPMENT PHASE, EXPLORATORY)", "",
          "Written by `experiments/112_round3_stats/st03_dependence.py`. Development stand-ins, label v2, P = PE = min(rho_geo, 1.41 / E_perp), which equals `rho_geo` on every orbit used here.", "",
          "## 1. Are the errors of neighbouring orbits alike?", "",
          "x = log10(measured rho_50 / P). Each in-scope orbit is paired with its nearest neighbour in the mass plane.", "",
          "| stand-in for | orbits | correlation of x with the nearest neighbour's x | shuffled: mean, 95 % point | share of shuffles at least as large | the same for log10 rho_50 | share of shuffles |", "|---|---|---|---|---|---|---|"]
    rng = np.random.default_rng([L.SEED, 29])
    tabs = {}
    for name in ["A", "D", "C2"]:
        o, s = L.stand_in(name, with_unstable=False)
        tabs[name] = (o, s)
        g = o[o.in_scope & (o.rho50_code == 0)]
        x = np.log10(g.rho50 / g.rho_geo).to_numpy()
        e1 = nn_correlation(g.m1.to_numpy(), g.m2.to_numpy(), x, rng)
        e2 = nn_correlation(g.m1.to_numpy(), g.m2.to_numpy(), np.log10(g.rho50.to_numpy()), rng)
        out[f"nearest_neighbour_{name}"] = {"x": e1, "log10_rho50": e2}
        md.append(f"| {name} ({L.STAND_IN[name]}) | {e1['n']} | {f(e1['correlation_with_nearest_neighbour'], 2, True)} | {f(e1['shuffle_mean'], 2, True)}, {f(e1['shuffle_p95'], 2, True)} | {e1['share_of_shuffles_at_least_as_large']:.4f} | "
                  f"{f(e2['correlation_with_nearest_neighbour'], 2, True)} | {e2['share_of_shuffles_at_least_as_large']:.4f} |")
    md += ["", "## 2. Intervals with mass cells resampled, against single orbits resampled", "",
           "95 % percentile intervals, 10,000 resamples. Ratio = width with cells / width with orbits.", "",
           "| stand-in for | population | orbits | statistic | interval, orbits | 3 x 3 cells: ratio | 4 x 4 cells (registered): interval, ratio | 5 x 5 cells: ratio |", "|---|---|---|---|---|---|---|---|"]
    for name, pop in [("A", "in scope"), ("D", "in scope"), ("D", "all linearly stable"), ("C2", "in scope"), ("C2", "all linearly stable")]:
        o, s = tabs[name]
        scope = o["in_scope"].to_numpy() if pop == "in scope" else o["linearly_stable"].to_numpy()
        w = widths(o, s, name, scope)
        out[f"widths_{name}_{pop.replace(' ', '_')}"] = w
        for k in STATS:
            def cell(g, with_iv=False):
                e = w.get(f"cells_{g}x{g}")
                if e is None:
                    return "too few orbits"
                r = f(e["width_ratio"][k], 2)
                return f"{R._ci(e[k], 3, True)}, {r}" if with_iv else r
            md.append(f"| {name} ({L.STAND_IN[name]}) | {pop} | {w['n']} | {k} | {R._ci(w['orbits'][k], 3, True)} | {cell(3)} | {cell(4, True)} | {cell(5)} |")
    ratios = [e["width_ratio"][k] for key, w in out.items() if key.startswith("widths_") for g in (3, 4, 5) for e in [w.get(f"cells_{g}x{g}")] if e for k in STATS]
    reg = [w["cells_4x4"]["width_ratio"][k] for key, w in out.items() if key.startswith("widths_") and w.get("cells_4x4") for k in STATS]
    out["width_ratio_summary"] = {"all": {"min": float(np.min(ratios)), "median": float(np.median(ratios)), "max": float(np.max(ratios)), "n": len(ratios)},
                                  "registered_4x4": {"min": float(np.min(reg)), "median": float(np.median(reg)), "max": float(np.max(reg)), "n": len(reg)}}
    md += ["", f"Over all rows and cell sizes the ratio runs from {f(np.min(ratios), 2)} to {f(np.max(ratios), 2)} (median {f(np.median(ratios), 2)}); with the registered 4 x 4 cells from {f(np.min(reg), 2)} to {f(np.max(reg), 2)} (median {f(np.median(reg), 2)}).",
           "A block bootstrap with 9 to 25 blocks is itself noisy, and it only sees dependence inside a cell. Dependence across a whole family (all orbits of a family share one orbit type) is not seen by any resampling inside the family.", ""]
    out["seconds"] = round(time.time() - t0, 1)
    L.dump(out, L.OUT / "dependence.json")
    (L.OUT / "dependence.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    print("seconds", out["seconds"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
