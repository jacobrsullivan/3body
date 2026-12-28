"""Step 6: tables and figures from the JSONL outputs of steps 2 to 5.

Run:  .env/bin/python experiments/030_boundary_surrogate/s06_report.py      (about 1 minute)
Outputs: results/030_boundary_surrogate/tables.md, summary.json;
         experiments/030_boundary_surrogate/fig_learning_curves.png, fig_p1_map.png,
         fig_extrap_distance.png, fig_candidates.png, fig_windows.png
"""
import json
import pathlib
import sys

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1] / "src"))
import bs_lib as L  # noqa: E402
import p1_procedure as P1  # noqa: E402

RES = L.RES
OUT = []


def emit(s=""):
    OUT.append(s)


def md(df, floatfmt=None):
    df = df.copy()
    cols = [str(c) for c in df.columns]
    lines = ["| " + " | ".join(cols) + " |", "|" + "|".join(["---"] * len(cols)) + "|"]
    for rec in df.to_dict("records"):
        cells = []
        for c, v in rec.items():
            if v is None:
                cells.append("")
            elif isinstance(v, (float, np.floating)):
                f = (floatfmt or {}).get(c, "{:.4f}")
                cells.append("" if np.isnan(v) else ("inf" if np.isinf(v) else f.format(v)))
            else:
                cells.append(str(v))
        lines.append("| " + " | ".join(cells) + " |")
    return "\n".join(lines)


def name_of(model, varset=None):
    m = model
    if m[0] == "poly":
        s = f"ls_poly{m[1]}"
    elif m[0] == "tensor":
        s = f"ls_tensor{m[1]}"
    elif m[0] == "rat":
        s = f"ls_rat{m[1]}_{m[2]}"
    elif m[0] == "rbf":
        s = "spline_" + {"thin_plate_spline": "tps", "cubic": "cubic", "quintic": "quintic"}[m[1]]
    elif m[0] in ("P1C", "polyfit"):
        s = f"{m[0]}_{m[1]}"
    else:
        s = m[0]
    return s


def ba_from(c):
    tp, fn, fp, tn = c
    if tp + fn == 0 or tn + fp == 0:
        return float("nan")
    return 0.5 * (tp / (tp + fn) + tn / (tn + fp))


def load(fname):
    return [json.loads(l) for l in open(RES / fname)]


def main():
    S = {}
    t = L.load_table()
    grid = L.Grid(t["m1"], t["m2"])
    M = np.column_stack([t["m1"], t["m2"], t["m3"]])
    N = len(M)

    # ------------------------------------------------------------------ candidates (step 2)
    rows = []
    for j in load("interp.jsonl"):
        for r in j["rows"]:
            if "scores" not in r:
                continue
            s = r["scores"]["all"]
            rows.append(dict(vs=j["varset"], rule=j["rule"], seed=j["seed"], n=j["n"], kind=r["kind"],
                             cls=r["model"][0], name=name_of(r["model"]), target=r["target"],
                             ba=s["bal_acc"], wrong=s["FN"] + s["FP"], ntest=s["TP"] + s["FN"] + s["FP"] + s["TN"],
                             bsym=s["boundary"]["sym_mean"], size=r.get("size")))
    I = pd.DataFrame(rows)
    f = I[I.rule == "fps"]
    emit("## T2. Candidate function classes, interpolation split, farthest-point anchors (s02)\n")
    emit("Wrong verdicts out of about 35,000 test orbits; minimum over the sizes allowed at that n "
         "(terms <= n / 2 for least-squares classes) and over the variable sets m, sqrtm, logm, frac. "
         "Choosing the minimum uses the test labels, so each cell is an optimistic bound for its class.\n")
    ns = [30, 100, 300, 1000]
    tab = []
    for target, tn in (("ab", "(a, b)"), ("rho", "sorted indices"), ("g_asinh", "asinh of p(+2), p(-2)"),
                       ("margin", "signed margin"), ("label", "yes/no label (+1/-1)")):
        for cls, cn in (("rbf", "polyharmonic spline (n + 3 or n + 6 terms)"), ("poly", "polynomial, total degree d"),
                        ("tensor", "Chebyshev tensor, degree d x d"), ("rat", "rational P_d / Q_e")):
            g = f[(f.target == target) & (f.cls == cls)]
            if g.empty:
                continue
            row = {"fitted target": tn, "function class": cn}
            for n in ns:
                gg = g[g.n == n]
                row[f"n={n}"] = "-" if gg.empty else int(gg.wrong.min())
            tab.append(row)
    emit(md(pd.DataFrame(tab)))
    emit()
    emit("Spline surrogate of (a, b): wrong verdicts by variable set and kernel (farthest-point anchors in that variable set).\n")
    g = f[(f.cls == "rbf") & (f.target == "ab") & f.n.isin([30, 100, 300, 1000])]
    pv = g.pivot_table(index=["vs", "name"], columns="n", values="wrong").astype(int).reset_index()
    pv.columns = [str(c) if not isinstance(c, str) else c for c in pv.columns]
    emit(md(pv.rename(columns={"vs": "variables", "name": "kernel"})))
    emit()
    emit("Same, uniformly random anchors (mean of 3 seeds) against farthest-point anchors; spline_quintic, target (a, b).\n")
    rr = I[(I.cls == "rbf") & (I.name == "spline_quintic") & (I.target == "ab") & I.vs.isin(["m", "logm"])]
    pv = rr.groupby(["vs", "rule", "n"]).wrong.mean().unstack("n")[[30, 100, 300, 1000]].round(0).astype(int).reset_index()
    pv.columns = [str(c) for c in pv.columns]
    emit(md(pv))
    emit()

    # figure: candidates
    fig, ax = plt.subplots(1, 2, figsize=(13, 4.8))
    for (cls, target, ls, col, lab) in (("rbf", "ab", "-", "C0", "spline, target (a, b)"), ("rbf", "rho", "--", "C0", "spline, target indices"),
                                        ("rbf", "margin", ":", "C0", "spline, target margin"), ("rbf", "label", "-", "C3", "spline, target label"),
                                        ("poly", "ab", "-", "C2", "polynomial, target (a, b)"), ("poly", "rho", "--", "C2", "polynomial, target indices"),
                                        ("poly", "label", "-", "C1", "polynomial, target label"), ("rat", "ab", "-", "C4", "rational, target (a, b)")):
        g = f[(f.cls == cls) & (f.target == target)]
        e = (g.wrong / g.ntest).groupby(g.n).min()
        ax[0].loglog(e.index, np.maximum(e.values, 1e-5), ls, color=col, marker="o", ms=3, label=lab)
    ax[0].set_xlabel("number of anchors n")
    ax[0].set_ylabel("share of wrong verdicts on non-anchor orbits (best size and variables per class)")
    ax[0].set_title("Function classes and targets (interpolation split)")
    ax[0].legend(fontsize=7)
    ax[0].grid(alpha=0.3, which="both")
    for vs, col in (("m", "C0"), ("sqrtm", "C1"), ("logm", "C2"), ("frac", "C3")):
        for kern, ls in (("spline_tps", ":"), ("spline_cubic", "--"), ("spline_quintic", "-")):
            g = f[(f.name == kern) & (f.target == "ab") & (f.vs == vs)].sort_values("n")
            ax[1].loglog(g.n, np.maximum(g.wrong / g.ntest, 1e-5), ls, color=col, marker="o", ms=3, label=f"{vs}, {kern[7:]}")
    ax[1].set_xlabel("number of anchors n")
    ax[1].set_ylabel("share of wrong verdicts")
    ax[1].set_title("Spline surrogate of (a, b): variables and kernel")
    ax[1].legend(fontsize=6, ncol=2)
    ax[1].grid(alpha=0.3, which="both")
    plt.tight_layout()
    plt.savefig(HERE / "fig_candidates.png", dpi=110)
    plt.close()

    # ------------------------------------------------------------------ P1 ladder (step 5)
    E = load("p1_eval.jsonl")
    lad = sorted([j for j in E if j["part"] == "ladder"], key=lambda j: j["n"])
    emit("## T3. Procedure P1 on the whole development family (interpolation split), by number of anchors\n")
    emit("Positive class = linearly stable. Test set = all non-anchor orbits. Boundary errors in mass units "
         "(grid step 0.1): mean distance from the true boundary to the predicted one (t2p), from the predicted to the "
         "true one (p2t), and the largest of all those distances (max). `LOO mism.` = anchors whose leave-one-out "
         "verdict is wrong (P1's own diagnostic, no test label used).\n")
    tab, curves = [], {}
    for j in lad:
        r = j["rows"][0]
        s = r["scores"]["all"]
        b = s["boundary"]
        tab.append({"n": j["n"], "terms": r["size"], "bal. acc.": s["bal_acc"], "TP": s["TP"], "FN": s["FN"], "FP": s["FP"], "TN": s["TN"],
                    "wrong": s["FN"] + s["FP"], "t2p": b["t2p_mean"], "p2t": b["p2t_mean"],
                    "max": max(b["t2p_max"], b["p2t_max"]), "rms a": r["rms_a"], "LOO mism.": r["diagnostics"]["loo_verdict_mismatches"]})
        for rr_ in j["rows"]:
            nm = name_of(rr_["model"]) + ("|" + rr_["varset"] if "varset" in rr_ else "")
            ss = rr_["scores"]["all"]
            curves.setdefault(nm, {})[j["n"]] = {"ba": ss["bal_acc"], "wrong": ss["FN"] + ss["FP"], "strata": ss["strata"],
                                                 "boundary": ss["boundary"], "kind": rr_["kind"],
                                                 "conf": [ss["TP"], ss["FN"], ss["FP"], ss["TN"]]}
    emit(md(pd.DataFrame(tab), {"bal. acc.": "{:.5f}", "t2p": "{:.3f}", "p2t": "{:.3f}", "max": "{:.2f}", "rms a": "{:.1e}"}))
    emit()
    S["p1_ladder"] = tab

    base_names = [k for k, v in curves.items() if next(iter(v.values()))["kind"] == "baseline"]
    emit("## T4. P1 against label-only baselines fitted to the yes/no labels of the same anchors\n")
    emit("Balanced accuracy on the non-anchor orbits. Baselines use the variables of P1 (`logm_iso`) unless marked `m_iso` "
         "(mass ratios). `*_cv`, `mlp`, `svm_rbf`: hyper-parameters by cross-validation on the anchors. "
         "`best baseline` = the best of all baseline rows at that n, chosen with the test labels (optimistic for the baselines).\n")
    show = ["logit_cv|logm_iso", "knn_cv|logm_iso", "gbt|logm_iso", "mlp|logm_iso", "svm_rbf|logm_iso", "mlp|m_iso", "svm_rbf|m_iso",
            "spline_quintic|logm_iso", "spline_tps|logm_iso"]
    tab = []
    lc = {}
    for n in [j["n"] for j in lad]:
        row = {"n": n, "P1": curves["P1"][n]["ba"]}
        for k in show:
            row[k.replace("|logm_iso", "").replace("spline_", "label spline ")] = curves[k].get(n, {}).get("ba", float("nan"))
        ls_best = max((curves[k][n]["ba"], k) for k in base_names if k.startswith("ls_poly") and n in curves[k])
        lg_best = max((curves[k][n]["ba"], k) for k in base_names if k.startswith("logit_poly") and n in curves[k])
        allb = max((curves[k][n]["ba"], k) for k in base_names if n in curves[k])
        row["best label poly (LS)"] = ls_best[0]
        row["best logit poly"] = lg_best[0]
        row["best baseline"] = allb[0]
        row["which"] = allb[1]
        row["wrong: P1 / best baseline"] = f"{curves['P1'][n]['wrong']} / {curves[allb[1]][n]['wrong']}"
        tab.append(row)
        lc[n] = {"P1": curves["P1"][n]["wrong"], "best_baseline": curves[allb[1]][n]["wrong"], "best_baseline_name": allb[1],
                 "P1_ba": curves["P1"][n]["ba"], "best_baseline_ba": allb[0]}
    emit(md(pd.DataFrame(tab)))
    emit()
    S["p1_vs_baselines"] = lc

    emit("Polynomial surrogates of (a, b) on the same anchors (least squares, variables of P1; `P1C` is degree 12). Wrong verdicts.\n")
    tab = []
    for n in [j["n"] for j in lad]:
        row = {"n": n, "P1 (spline)": curves["P1"][n]["wrong"]}
        for d in (2, 4, 6, 8, 12, 16, 20):
            k = f"P1C_{d}" if d == 12 else f"polyfit_{d}"
            row[f"degree {d} ({(d + 1) * (d + 2) // 2} terms)"] = curves.get(k, {}).get(n, {}).get("wrong", "-")
        tab.append(row)
    emit(md(pd.DataFrame(tab)))
    emit()

    # stratified
    emit("## T5. P1 and the best baseline, stratified by |margin| (labeller's margin), n = 100, 300, 1000\n")
    emit("Cells: wrong / orbits in the stratum (linearly stable ones wrong + linearly unstable ones wrong). Strata fixed in advance. Every linearly stable orbit of this family has margin < 0.032.\n")
    tab = []
    for n in (100, 300, 1000):
        bn = lc[n]["best_baseline_name"]
        for who, key in (("P1", "P1"), (f"best baseline ({bn})", bn), ("mlp", "mlp|logm_iso"), ("svm_rbf", "svm_rbf|logm_iso")):
            row = {"n": n, "model": who}
            for (lo, hi), c in zip(zip(L.MARGIN_BINS[:-1], L.MARGIN_BINS[1:]), curves[key][n]["strata"]):
                tot = sum(c)
                row[f"{lo:g}-{hi:g}"] = f"{c[1] + c[2]} / {tot} ({c[1]}+{c[2]})"
            tab.append(row)
    emit(md(pd.DataFrame(tab)))
    emit()
    emit("Balanced accuracy inside each stratum that holds both classes.\n")
    tab = []
    for n in (100, 300, 1000):
        bn = lc[n]["best_baseline_name"]
        for who, key in (("P1", "P1"), (f"best baseline ({bn})", bn)):
            row = {"n": n, "model": who}
            for (lo, hi), c in zip(zip(L.MARGIN_BINS[:-1], L.MARGIN_BINS[1:]), curves[key][n]["strata"]):
                row[f"{lo:g}-{hi:g}"] = ba_from(c)
            tab.append(row)
    emit(md(pd.DataFrame(tab)))
    emit()

    emit("Boundary location error (mass units; grid step 0.1) of P1 and of the baselines at the same anchors.\n")
    tab = []
    for n in (30, 100, 300, 1000):
        for who, key in (("P1", "P1"), ("best baseline", lc[n]["best_baseline_name"]), ("mlp", "mlp|logm_iso"),
                         ("svm_rbf", "svm_rbf|logm_iso"), ("knn_cv", "knn_cv|logm_iso"), ("gbt", "gbt|logm_iso")):
            b = curves[key][n]["boundary"]
            tab.append({"n": n, "model": who if who != "best baseline" else f"best baseline ({key})", "true edges": b["n_true"], "predicted edges": b["n_pred"],
                        "t2p mean": b["t2p_mean"], "t2p 95%": b["t2p_p95"], "t2p max": b["t2p_max"],
                        "p2t mean": b["p2t_mean"], "p2t max": b["p2t_max"], "symmetric mean": b["sym_mean"]})
    emit(md(pd.DataFrame(tab), {c: "{:.3f}" for c in ("t2p mean", "t2p 95%", "t2p max", "p2t mean", "p2t max", "symmetric mean")}))
    emit()

    # learning-curve figure
    fig, ax = plt.subplots(1, 2, figsize=(13, 5))
    ns_all = [j["n"] for j in lad]
    ntest = {n: sum(curves["P1"][n]["conf"]) for n in ns_all}

    def curve(key):
        xs = [n for n in ns_all if n in curves.get(key, {})]
        return xs, [max(curves[key][n]["wrong"] / ntest[n], 2e-5) for n in xs], [max(1 - curves[key][n]["ba"], 2e-5) for n in xs]
    styles = (("P1", "P1: quintic spline of (a, b)", "k", "-", 2.2), ("P1C_12", "P1C: degree-12 polynomial of (a, b)", "0.5", "--", 1.5),
              ("polyfit_20", "degree-20 polynomial of (a, b)", "0.5", ":", 1.5),
              ("logit_cv|logm_iso", "logistic regression, polynomial basis (CV)", "C0", "-", 1), ("knn_cv|logm_iso", "k nearest neighbours (CV)", "C1", "-", 1),
              ("gbt|logm_iso", "gradient-boosted trees", "C2", "-", 1), ("mlp|logm_iso", "neural network 32x32", "C3", "-", 1),
              ("svm_rbf|logm_iso", "SVM, radial kernel (CV)", "C4", "-", 1), ("spline_quintic|logm_iso", "same spline fitted to the label", "C5", "-", 1),
              ("ls_poly8|m_iso", "degree-8 polynomial fitted to the label (m)", "C6", "-", 1))
    for key, lab, col, ls, lw in styles:
        xs, e, e2 = curve(key)
        ax[0].loglog(xs, e, ls, color=col, lw=lw, marker="o", ms=3, label=lab)
        ax[1].loglog(xs, e2, ls, color=col, lw=lw, marker="o", ms=3, label=lab)
    xs = ns_all
    ax[0].loglog(xs, [max(lc[n]["best_baseline"] / ntest[n], 2e-5) for n in xs], "r--", lw=1.5, label="best baseline with hindsight")
    ax[1].loglog(xs, [max(1 - lc[n]["best_baseline_ba"], 2e-5) for n in xs], "r--", lw=1.5, label="best baseline with hindsight")
    ax[0].set_ylabel("share of wrong verdicts on non-anchor orbits")
    ax[1].set_ylabel("1 - balanced accuracy")
    for a_ in ax:
        a_.set_xlabel("number of anchors n")
        a_.grid(alpha=0.3, which="both")
    ax[0].legend(fontsize=7)
    fig.suptitle("Learning curves on the development family, same anchors for every model (values below 2e-5 drawn at 2e-5)")
    plt.tight_layout()
    plt.savefig(HERE / "fig_learning_curves.png", dpi=110)
    plt.close()

    # ------------------------------------------------------------------ anchor-set sensitivity, noise
    emit("## T6. Dependence of P1 on the anchor set, and on noise in the anchors' (a, b)\n")
    emit("Wrong verdicts on non-anchor orbits. `fps, other start`: the ordering started from 5 random starting anchors. "
         "`random`: 5 uniformly random anchor sets (not P1's rule). Cells: minimum / median / maximum over the 5.\n")
    tab = []
    for rule, lab in (("fps_start", "fps, other start"), ("random", "random")):
        js = [j for j in E if j["part"] == "starts" and j["rule"] == rule]
        row = {"anchor sets": lab}
        for n in (30, 100, 300, 1000):
            w = sorted(r["scores"]["all"]["FN"] + r["scores"]["all"]["FP"] for j in js for r in j["rows"] if r["n"] == n)
            row[f"n={n}"] = f"{w[0]} / {int(np.median(w))} / {w[-1]}"
        tab.append(row)
    row = {"anchor sets": "P1 (as defined)"}
    for n in (30, 100, 300, 1000):
        row[f"n={n}"] = str(curves["P1"][n]["wrong"])
    tab.insert(0, row)
    emit(md(pd.DataFrame(tab)))
    emit()
    emit("Noise: each anchor value replaced by value + sigma (1 + |value|) xi, xi standard normal; mean wrong verdicts over 3 seeds.\n")
    nz = pd.DataFrame([j for j in E if j["part"] == "noise"][0]["rows"])
    pv = nz.groupby(["n", "sigma"]).wrong.mean().unstack("sigma").round(1).reset_index()
    pv.columns = [str(c) if isinstance(c, str) else f"sigma={c:g}" for c in pv.columns]
    emit(md(pv, {c: "{:.1f}" for c in pv.columns}))
    emit()
    S["noise"] = nz.groupby(["n", "sigma"]).wrong.mean().reset_index().to_dict("records")

    # ------------------------------------------------------------------ extrapolation
    X = [j for j in E if j["part"] == "extrap"]
    emit("## T7. Extrapolation: anchors only inside a training block, test block beyond a gap\n")
    emit("Balanced accuracy on the test block. P1 is applied unchanged to the training block (its anchors are the "
         "farthest-point ordering of the block). Baselines see the same anchors. `best baseline` is chosen per cell with the test labels. "
         "`stable anchors` = number of linearly stable anchors.\n")
    tab = []
    xr = []
    for j in X:
        rows_ = j["rows"]
        p = rows_[0]["scores"]["test"]
        bl = [(r["scores"]["test"]["bal_acc"], name_of(r["model"])) for r in rows_[1:] if "scores" in r]
        bb = max(bl)
        named = {nm: v for v, nm in bl}
        b = p["boundary"]
        tab.append({"layout": j["layout"], "n": j["n"], "stable anchors": j["anchors_stable"], "P1": p["bal_acc"],
                    "P1 boundary sym. mean": b["sym_mean"], "mlp": named.get("mlp"), "svm_rbf": named.get("svm_rbf"),
                    "logit_cv": named.get("logit_cv"), "knn_cv": named.get("knn_cv"), "gbt": named.get("gbt"),
                    "best baseline": bb[0], "which": bb[1]})
        for r in rows_:
            if "scores" not in r:
                continue
            for k, v in r["scores"].items():
                xr.append(dict(layout=j["layout"], n=j["n"], model=name_of(r["model"]), sub=k, TP=v["TP"], FN=v["FN"], FP=v["FP"], TN=v["TN"]))
    T7 = pd.DataFrame(tab).sort_values(["n", "layout"])
    emit(md(T7, {"P1 boundary sym. mean": "{:.2f}", "P1": "{:.3f}", "mlp": "{:.3f}", "svm_rbf": "{:.3f}", "logit_cv": "{:.3f}", "knn_cv": "{:.3f}", "gbt": "{:.3f}", "best baseline": "{:.3f}"}))
    emit()
    g = T7.groupby("n")[["P1", "mlp", "svm_rbf", "logit_cv", "knn_cv", "gbt", "best baseline"]].mean().reset_index()
    emit("Mean over the nine layouts:\n")
    emit(md(g, {c: "{:.3f}" for c in g.columns}))
    emit()
    w = T7.assign(win=T7["P1"] > T7["best baseline"]).groupby("n").win.sum()
    w2 = T7.assign(win=T7["P1"] > T7[["mlp", "svm_rbf", "logit_cv", "knn_cv", "gbt"]].max(axis=1)).groupby("n").win.sum()
    emit(f"Layouts (of 9) where P1 beats the hindsight-best baseline: " + ", ".join(f"n={n}: {int(v)}" for n, v in w.items())
         + ". Where it beats all five cross-validated baselines: " + ", ".join(f"n={n}: {int(v)}" for n, v in w2.items()) + ".\n")
    S["extrap_mean"] = g.to_dict("records")
    S["extrap_wins_vs_hindsight_best"] = {int(n): int(v) for n, v in w.items()}

    XR = pd.DataFrame(xr)
    emit("## T8. Extrapolation by distance from the training block\n")
    emit("All orbits outside the training block (gap included), binned by distance to the nearest training-block orbit in "
         "(ln m1, ln m2); a distance of 0.1 is about a 10% change of one mass. Confusion tables pooled over the nine layouts. "
         "Cells: balanced accuracy (pooled), then share of wrong verdicts.\n")
    bins = [f"d>{lo}" for lo in (0.0, 0.1, 0.2, 0.4, 0.8, 1.6)]
    binlab = ["0-0.1", "0.1-0.2", "0.2-0.4", "0.4-0.8", "0.8-1.6", ">1.6"]
    tab = []
    dist_curves = {}
    for n in (30, 100, 300):
        for model in ("P1", "mlp", "svm_rbf", "logit_cv", "knn_cv", "gbt", "spline_quintic"):
            row = {"n": n, "model": model if model != "spline_quintic" else "label spline quintic"}
            for bname, bl_ in zip(bins, binlab):
                g = XR[(XR.n == n) & (XR.model == model) & (XR["sub"] == bname)][["TP", "FN", "FP", "TN"]].sum()
                tot = g.sum()
                ba = ba_from(tuple(g))
                row[bl_] = f"{ba:.3f}, {(g.FN + g.FP) / tot:.3f}"
                dist_curves.setdefault((n, model), []).append((ba, (g.FN + g.FP) / tot, int(tot)))
            tab.append(row)
    emit(md(pd.DataFrame(tab)))
    emit()
    g = XR[(XR.n == 100) & (XR.model == "P1") & XR["sub"].isin(bins)].groupby("sub")[["TP", "FN", "FP", "TN"]].sum().sum(axis=1)
    emit("Orbits per bin (pooled over layouts): " + ", ".join(f"{bl_}: {int(g[b])}" for b, bl_ in zip(bins, binlab)) + ".\n")
    S["extrap_distance"] = {f"{k[0]}|{k[1]}": v for k, v in dist_curves.items()}

    fig, ax = plt.subplots(1, 3, figsize=(15, 4.4), sharey=True)
    for a_, n in zip(ax, (30, 100, 300)):
        for model, col in (("P1", "k"), ("mlp", "C3"), ("svm_rbf", "C4"), ("logit_cv", "C0"), ("knn_cv", "C1"), ("gbt", "C2"), ("spline_quintic", "C5")):
            v = dist_curves[(n, model)]
            a_.plot(range(6), [x[0] for x in v], "-o", color=col, lw=2.2 if model == "P1" else 1, ms=3, label=model if model != "spline_quintic" else "label spline")
        a_.set_xticks(range(6))
        a_.set_xticklabels(binlab)
        a_.set_title(f"n = {n} anchors in the training block")
        a_.set_xlabel("distance from the training block in (ln m1, ln m2)")
        a_.grid(alpha=0.3)
        a_.axhline(0.5, color="0.6", lw=0.8)
    ax[0].set_ylabel("balanced accuracy, pooled over 9 layouts")
    ax[0].legend(fontsize=7)
    plt.tight_layout()
    plt.savefig(HERE / "fig_extrap_distance.png", dpi=110)
    plt.close()

    # ------------------------------------------------------------------ windows
    W = [j for j in E if j["part"] == "windows"]
    emit("## T9. Transfer check: P1 applied unchanged inside sub-windows of the development family\n")
    emit("Windows have the shape of the sealed family's mass box in log masses (0.318 x 0.539) times the scale, "
         "centred on five points near the boundary (15 windows, 248 to 14,130 orbits). Cells: mean share of wrong verdicts over the windows "
         "of that scale, in percent (worst window in brackets). Baselines: best of all label-only models per window, chosen with the test labels.\n")
    wr = []
    for j in W:
        for r in j["rows"]:
            if "scores" not in r:
                continue
            s = r["scores"]["test"]
            wr.append(dict(window=j["window"], s=j["s"], n=j["n"], model=name_of(r["model"]), kind=r["kind"],
                           err=(s["FN"] + s["FP"]) / (s["TP"] + s["FN"] + s["FP"] + s["TN"]), ba=s["bal_acc"]))
    WR = pd.DataFrame(wr)
    tab = []
    for s_ in (1, 2, 4):
        for who in ("P1", "P1C_12", "polyfit_8", "polyfit_4", "best baseline", "mlp", "svm_rbf"):
            row = {"scale": s_, "model": who}
            for n in (10, 20, 30, 50, 100, 200):
                g = WR[(WR.s == s_) & (WR.n == n)]
                if who == "best baseline":
                    e = g[g.kind == "baseline"].groupby("window").err.min()
                else:
                    e = g[g.model == who].groupby("window").err.min()
                row[f"n={n}"] = "-" if e.empty else f"{100 * e.mean():.3f} ({100 * e.max():.2f})"
            tab.append(row)
    emit(md(pd.DataFrame(tab)))
    emit()
    cnt = WR[WR.model == "P1"].groupby(["s", "n"]).window.nunique().unstack("n")
    emit("Windows per cell: " + "; ".join(f"scale {s_}: " + ", ".join(f"n={n}: {int(cnt.loc[s_, n])}" for n in cnt.columns if not np.isnan(cnt.loc[s_, n])) for s_ in cnt.index) + ".\n")
    S["windows_p1_err_pct"] = {f"s{s_}|n{n}": float(100 * WR[(WR.s == s_) & (WR.n == n) & (WR.model == "P1")].err.mean())
                               for s_ in (1, 2, 4) for n in (10, 20, 30, 50, 100, 200) if not WR[(WR.s == s_) & (WR.n == n) & (WR.model == "P1")].empty}

    fig, ax = plt.subplots(1, 3, figsize=(15, 4.4), sharey=True)
    for a_, s_ in zip(ax, (1, 2, 4)):
        for who, col, lw in (("P1", "k", 2.2), ("polyfit_8", "0.5", 1.2), ("mlp", "C3", 1), ("svm_rbf", "C4", 1), ("logit_cv", "C0", 1), ("knn_cv", "C1", 1), ("gbt", "C2", 1)):
            g = WR[(WR.s == s_) & (WR.model == who)].groupby("n").err.mean()
            a_.loglog(g.index, np.maximum(g.values, 2e-5), "-o", color=col, lw=lw, ms=3, label=who)
        a_.set_title(f"windows of scale {s_} (5 windows)")
        a_.set_xlabel("number of anchors n")
        a_.grid(alpha=0.3, which="both")
    ax[0].set_ylabel("mean share of wrong verdicts (floor 2e-5)")
    ax[0].legend(fontsize=7)
    plt.tight_layout()
    plt.savefig(HERE / "fig_windows.png", dpi=110)
    plt.close()

    # ------------------------------------------------------------------ P1 map figure
    order = P1.anchor_order(M, 1000)
    fig, ax = plt.subplots(1, 3, figsize=(18, 5.6))
    Bt = grid.boundary(t["stable"])
    for a_, n in zip(ax, (100, 300, 1000)):
        anc = order[:n]
        pr = P1.predict(P1.fit(M, anc, t["a"][anc], t["b"][anc]), M)
        wrong = pr["stable"] != t["stable"]
        wrong[anc] = False
        a_.scatter(t["m2"], t["m1"], c=np.where(t["stable"], "#cfe0f5", "#f3d9c9"), s=1.2, marker="s", linewidths=0)
        Bp = grid.boundary(pr["stable"])
        a_.plot(Bt[:, 1], Bt[:, 0], ".", color="k", ms=1.5, label="boundary by the labeller (grid edges)")
        a_.plot(Bp[:, 1], Bp[:, 0], ".", color="C2", ms=1.0, label="boundary predicted by P1")
        a_.plot(t["m2"][anc], t["m1"][anc], "+", color="0.35", ms=3, mew=0.5, label="anchors")
        a_.plot(t["m2"][wrong], t["m1"][wrong], "x", color="r", ms=4, label=f"wrong verdicts ({int(wrong.sum())})")
        a_.set_title(f"P1 with n = {n} anchors")
        a_.set_xlabel("m2")
        a_.set_ylabel("m1")
        a_.legend(fontsize=7, loc="upper right")
    plt.tight_layout()
    plt.savefig(HERE / "fig_p1_map.png", dpi=110)
    plt.close()

    (RES / "tables.md").write_text("\n".join(OUT) + "\n")
    (RES / "summary.json").write_text(json.dumps(S, indent=1, default=float))
    print("wrote tables.md, summary.json and figures")


if __name__ == "__main__":
    main()
