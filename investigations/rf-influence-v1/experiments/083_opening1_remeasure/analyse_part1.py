"""Experiment 083, part 1: 48 new neighbours (base seed 83000001) per orbit and distance for 24
sampled orbits, against the pipeline's neighbours of the same orbits (64 at rho = 1e-4, 32 at
the other rungs). Same thresholds, stops, tolerance and horizon as the frozen config.

A re-measurement of the frozen quantity with other draws: it does not change any verdict of
opening 1. Writes part1_summary.json, part1_tables.md, part1_shares.csv, fig_part1_shares.png.
"""
import csv
import json

import numpy as np
from scipy.stats import fisher_exact

import remeasure_lib as rl
from remeasure_lib import nb, pl
import plot_style as ps
from plot_style import plt

H = 2000
VARIANTS = ("primary", "departure_off", "departure_30", "departure_100", "with_drift")


def md(rows, header):
    def f(v):
        if v is None:
            return "-"
        if isinstance(v, float):
            return f"{v:.3g}"
        return str(v)
    return "\n".join(["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
                     + ["| " + " | ".join(f(v) for v in r) + " |" for r in rows])


def main():
    cfg = rl.cfg()
    ladder = [float(r) for r in cfg["o3"]["rho_ladder"]]
    jy = pl.y_index(cfg)
    level = cfg["o3"]["y_share_level"]
    sel = json.loads((rl.OUT / "selection.json").read_text())
    order = [(name, i) for name in sel["part1"] for i in sel["part1"][name]]
    ids = [i for _, i in order]
    new = [r for r in pl.read_jsonl(rl.OUT / "part1_neighbours.jsonl")]
    n_err = sum(r.get("status") == "error" for r in new)
    new = [r for r in new if r.get("status") != "error"]
    old = rl.stored_neighbours(ids)
    rungs = sorted({r["rho_index"] for r in new})
    gn, go = {}, {}
    for r in new:
        gn.setdefault((r["orbit"], r["rho_index"]), []).append(r)
    for r in old:
        go.setdefault((r["orbit"], r["rho_index"]), []).append(r)
    S = {"n_new_runs": len(new), "n_expected": len(ids) * len(rl.PART1_RHO) * rl.PART1_N, "n_errors": n_err, "horizon": H,
         "rows": [], "Y": {}}
    rows = []
    for v in VARIANTS:
        thr = pl.label_thresholds(cfg, v)
        for name, oid in order:
            for j in rungs:
                a, b = gn.get((oid, j), []), go.get((oid, j), [])
                if not a:
                    continue
                la, lb = [nb.classify(r, H, thr) for r in a], [nb.classify(r, H, thr) for r in b]
                ka, kb = la.count("regular"), lb.count("regular")
                p = float(fisher_exact([[ka, len(a) - ka], [kb, len(b) - kb]])[1])
                ca, cb = rl.clopper_pearson(ka, len(a)), rl.clopper_pearson(kb, len(b))
                rows.append({"label": v, "stratum": name, "orbit": oid, "margin": sel["orbits"][oid]["margin"], "rho_index": j,
                             "rho": ladder[j], "new_regular": ka, "new_n": len(a), "new_share": ka / len(a), "new_cp95": list(ca),
                             "pipe_regular": kb, "pipe_n": len(b), "pipe_share": kb / len(b), "pipe_cp95": list(cb),
                             "difference": ka / len(a) - kb / len(b), "fisher_p": p,
                             "intervals_disjoint": bool(ca[0] > cb[1] or cb[0] > ca[1]),
                             "new_counts": {x: la.count(x) for x in pl.LABELS if la.count(x)},
                             "pipe_counts": {x: lb.count(x) for x in pl.LABELS if lb.count(x)}})
    S["rows"] = rows
    # check: the pipeline shares recomputed here equal the pipeline's own analysis table
    tab = {r["id"]: r for r in csv.DictReader(open(rl.RUN / "analysis_before_postfreeze" / "orbit_table.csv"))}
    chk = [abs(float(tab[r["orbit"]][f"share_primary_rho{r['rho_index']}"]) - r["pipe_share"]) < 1e-12 for r in rows if r["label"] == "primary"]
    S["check_pipeline_shares_against_orbit_table"] = {"compared": len(chk), "equal": int(sum(chk))}
    for v in VARIANTS:
        rv = [r for r in rows if r["label"] == v]
        ry = [r for r in rv if r["rho_index"] == jy]
        ylist = []
        for r in ry:
            pooled = (r["new_regular"] + r["pipe_regular"]) / (r["new_n"] + r["pipe_n"])
            ylist.append({"orbit": r["orbit"], "stratum": r["stratum"], "Y_new": int(r["new_share"] >= level),
                          "Y_pipeline": int(r["pipe_share"] >= level), "Y_pooled_112": int(pooled >= level),
                          "new": f"{r['new_regular']}/{r['new_n']}", "pipeline": f"{r['pipe_regular']}/{r['pipe_n']}"})
        diff = [y for y in ylist if y["Y_new"] != y["Y_pipeline"]]
        p = np.array([r["fisher_p"] for r in rv])
        d = np.array([r["difference"] for r in rv])
        S["Y"][v] = {"orbits": len(ylist), "Y_differs": len(diff), "orbits_where_Y_differs": diff,
                     "Y1_new": sum(y["Y_new"] for y in ylist), "Y1_pipeline": sum(y["Y_pipeline"] for y in ylist),
                     "Y_pooled_differs_from_pipeline": sum(y["Y_pooled_112"] != y["Y_pipeline"] for y in ylist),
                     "comparisons": len(rv), "fisher_p_below_0.05": int(np.sum(p < 0.05)),
                     "fisher_p_below_bonferroni": int(np.sum(p < 0.05 / max(1, len(rv)))),
                     "intervals_disjoint": int(sum(r["intervals_disjoint"] for r in rv)),
                     "mean_difference_new_minus_pipeline": float(d.mean()) if len(d) else None,
                     "mean_abs_difference": float(np.abs(d).mean()) if len(d) else None,
                     "max_abs_difference": float(np.abs(d).max()) if len(d) else None,
                     "pooled_new": [int(sum(r["new_regular"] for r in rv)), int(sum(r["new_n"] for r in rv))],
                     "pooled_pipeline": [int(sum(r["pipe_regular"] for r in rv)), int(sum(r["pipe_n"] for r in rv))],
                     "by_rung": {str(ladder[j]): {
                         "new": [int(sum(r["new_regular"] for r in rv if r["rho_index"] == j)), int(sum(r["new_n"] for r in rv if r["rho_index"] == j))],
                         "pipeline": [int(sum(r["pipe_regular"] for r in rv if r["rho_index"] == j)), int(sum(r["pipe_n"] for r in rv if r["rho_index"] == j))],
                         "fisher_p_below_0.05": int(sum(r["fisher_p"] < 0.05 for r in rv if r["rho_index"] == j))} for j in rungs},
                     "Y_table": ylist}
    rl.write_json(rl.OUT / "part1_summary.json", S)
    with open(rl.OUT / "part1_shares.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        cols = ["label", "stratum", "orbit", "margin", "rho", "new_regular", "new_n", "new_share", "pipe_regular", "pipe_n",
                "pipe_share", "difference", "fisher_p", "intervals_disjoint"]
        w.writerow(cols + ["new_lo", "new_hi", "pipe_lo", "pipe_hi"])
        for r in rows:
            w.writerow([r[c] for c in cols] + r["new_cp95"] + r["pipe_cp95"])

    T = ["# Experiment 083, part 1: tables", "",
         f"{len(new)} new runs of {S['n_expected']} expected; errors: {n_err}. Horizon {H} periods. Intervals: exact (Clopper-Pearson) 95 %.", ""]
    for v, text in (("primary", "PRIMARY label (no drift test, departure bound 10)"), ("departure_off", "departure bound off")):
        rv = [r for r in rows if r["label"] == v]
        T += [f"## {text}: regular neighbours, new draw (of 48) against the pipeline (of 64 at rho = 1e-4, of 32 elsewhere)", ""]
        body = []
        for name, oid in order:
            line = [name, oid.split(":")[-1], f"{sel['orbits'][oid]['margin']:+.2e}"]
            for j in rungs:
                r = [x for x in rv if x["orbit"] == oid and x["rho_index"] == j]
                if not r:
                    line.append("-")
                    continue
                r = r[0]
                mark = " **" if r["fisher_p"] < 0.05 else ""
                line.append(f"{r['new_regular']}/{r['new_n']} [{r['new_cp95'][0]:.2f}, {r['new_cp95'][1]:.2f}] vs "
                            f"{r['pipe_regular']}/{r['pipe_n']} [{r['pipe_cp95'][0]:.2f}, {r['pipe_cp95'][1]:.2f}]{mark}")
            y = [x for x in S["Y"][v]["Y_table"] if x["orbit"] == oid]
            line.append(f"{y[0]['Y_new']} / {y[0]['Y_pipeline']}" + (" DIFFERS" if y and y[0]["Y_new"] != y[0]["Y_pipeline"] else "") if y else "-")
            body.append(line)
        T.append(md(body, ["stratum", "orbit", "margin"] + [f"rho = {ladder[j]:g}: new vs pipeline" for j in rungs] + ["Y new / pipeline"]))
        y = S["Y"][v]
        T += ["", f"`**`: Fisher exact p < 0.05 (two-sided, not corrected). {y['fisher_p_below_0.05']} of {y['comparisons']} comparisons have "
              f"p < 0.05 ({y['fisher_p_below_bonferroni']} below 0.05 / {y['comparisons']}); exact intervals disjoint in {y['intervals_disjoint']}. "
              f"Y differs for {y['Y_differs']} of {y['orbits']} orbits (Y = 1: {y['Y1_new']} new, {y['Y1_pipeline']} pipeline). "
              f"Mean difference of shares (new minus pipeline) {y['mean_difference_new_minus_pipeline']:+.4f}, mean absolute {y['mean_abs_difference']:.4f}, "
              f"largest {y['max_abs_difference']:.3f}.", ""]
    T += ["## All label variants", ""]
    T.append(md([[v, S["Y"][v]["Y_differs"], S["Y"][v]["Y1_new"], S["Y"][v]["Y1_pipeline"], S["Y"][v]["fisher_p_below_0.05"],
                  S["Y"][v]["comparisons"], S["Y"][v]["intervals_disjoint"], S["Y"][v]["mean_difference_new_minus_pipeline"],
                  S["Y"][v]["mean_abs_difference"]] for v in VARIANTS],
                ["label", "orbits where Y differs", "Y = 1 new", "Y = 1 pipeline", "comparisons with p < 0.05", "of", "intervals disjoint",
                 "mean difference", "mean absolute difference"]))
    (rl.OUT / "part1_tables.md").write_text("\n".join(T) + "\n")

    fig, axs = plt.subplots(2, len(rungs), figsize=(2.7 * len(rungs) + 0.4, 5.6), sharex=True, sharey=True, squeeze=False)
    for rrow, (v, title) in enumerate((("primary", "primary label"), ("departure_off", "departure bound off"))):
        for c, j in enumerate(rungs):
            ax = axs[rrow, c]
            rv = [r for r in rows if r["label"] == v and r["rho_index"] == j]
            for stable, col, lab in ((True, ps.BLUE, "linearly stable"), (False, ps.ORANGE, "linearly unstable")):
                rr = [r for r in rv if (r["margin"] > 0) == stable]
                if not rr:
                    continue
                x = np.array([r["pipe_share"] for r in rr])
                y = np.array([r["new_share"] for r in rr])
                xe = np.array([[r["pipe_share"] - r["pipe_cp95"][0], r["pipe_cp95"][1] - r["pipe_share"]] for r in rr]).T
                ye = np.array([[r["new_share"] - r["new_cp95"][0], r["new_cp95"][1] - r["new_share"]] for r in rr]).T
                ax.errorbar(x, y, xerr=xe, yerr=ye, fmt="o", ms=4.5, color=col, ecolor=col, elinewidth=0.7, alpha=0.85, mec="white",
                            mew=0.6, label=lab)
            ax.plot((0, 1), (0, 1), color=ps.INK2, lw=1, ls="--")
            ax.set(xlim=(-0.04, 1.04), ylim=(-0.04, 1.04))
            if rrow == 0:
                ax.set_title(f"rho = {ladder[j]:g}")
            if rrow == 1:
                ax.set_xlabel("pipeline share")
            if c == 0:
                ax.set_ylabel(f"{title}\nnew share (48 neighbours)")
            if rrow == 0 and c == 0:
                ax.legend(fontsize=7.5, loc="upper left")
    fig.suptitle("Share of regular neighbours at 2,000 periods: new draw (seed 83000001) against the pipeline's draw; 24 orbits; "
                 "bars: exact 95 % intervals", fontsize=8.5, color=ps.INK2)
    ps.save(fig, rl.OUT / "fig_part1_shares.png")
    print((rl.OUT / "part1_tables.md").read_text())


if __name__ == "__main__":
    main()
