"""DEVELOPMENT, EXPLORATORY. Step 3: the yes/no rule from the twist reach S2 against the measured
outcomes Z (per rung) and Y (per orbit at rho = 1e-4), with baselines, on development data.

For every label of pred_lib.LABELS (now: the frozen primary label and 'departure bound off'):
  A. counts of the outcomes in each set;
  B. confusion tables of the rule at c = 1 and at the c that is best on the opened family, pooled
     over rungs and per rung, and for Y; balanced accuracy with bootstrap intervals over orbits;
     weighted to the family where sampling weights exist;
  C. baselines fitted on the same data, differences with paired bootstrap intervals, in-sample
     and with repeated half splits;
  D. transfer between sets without refitting.

Populations: "stable" = the linearly stable orbits on which a rule can say yes (the rule's only
freedom); "all" = these plus the linearly unstable orbits, for which every rule says no.
Fitted numbers maximise the balanced accuracy on the "stable" population of the fitting set,
pooled over rungs (unweighted unless stated). Abstentions (verdict undecided or no twist) are
counted and left out of every score.

Writes results/101_predictor_dev/assess.json and assess.md.
Usage: p03_assess.py [--boot 2000] [--splits 500]
"""
import argparse
import json
import math
import os
import time

import numpy as np

import pred_lib as pl
import rules_lib as rl

EVAL_SETS = ("opened", "R4", "R2b", "pilot2", "pilot1")

# name -> spec.  kind 'thr': threshold rule (feat, b, A; None = fitted).  kind 'logit'.
RULES_Z = {
    "S2 exact, c = 1": {"kind": "thr", "feat": "rho_S2_exact", "b": 1.0, "A": 0.0, "n_fit": 0},
    "S2 exact, c fitted": {"kind": "thr", "feat": "rho_S2_exact", "b": 1.0, "A": None, "n_fit": 1},
    "S2 draw (084), c = 1": {"kind": "thr", "feat": "rho_S2_draw", "b": 1.0, "A": 0.0, "n_fit": 0},
    "S2 draw (084), c fitted": {"kind": "thr", "feat": "rho_S2_draw", "b": 1.0, "A": None, "n_fit": 1},
    "S2 q50, c = 1": {"kind": "thr", "feat": "rho_S2_q50", "b": 1.0, "A": 0.0, "n_fit": 0},
    "S2 q50, c fitted": {"kind": "thr", "feat": "rho_S2_q50", "b": 1.0, "A": None, "n_fit": 1},
    "FM q50, c = 1": {"kind": "thr", "feat": "rho_FM_q50", "b": 1.0, "A": 0.0, "n_fit": 0},
    "FM q50, c fitted": {"kind": "thr", "feat": "rho_FM_q50", "b": 1.0, "A": None, "n_fit": 1},
    "S2 exact, a and b fitted": {"kind": "thr", "feat": "rho_S2_exact", "b": None, "A": None, "n_fit": 2},
    "sqrt(S2), a fitted (no conversion)": {"kind": "thr", "feat": "sqrtS2", "b": 1.0, "A": None, "n_fit": 1},
    "(i) single radius r*": {"kind": "thr", "feat": "one", "b": 0.0, "A": None, "n_fit": 1},
    "(ii) a * margin^b": {"kind": "thr", "feat": "margin", "b": None, "A": None, "n_fit": 2},
    "(iii) a * (largest twist entry)^b": {"kind": "thr", "feat": "tau_hat_max", "b": None, "A": None, "n_fit": 2},
    "(iii) a * delta4^b": {"kind": "thr", "feat": "delta4", "b": None, "A": None, "n_fit": 2},
    "(iv) a * L^b": {"kind": "thr", "feat": "L", "b": None, "A": None, "n_fit": 2},
    "(v) logistic (log rho, log margin, m1, m2, log T*)": {"kind": "logit", "n_fit": 6},
}
MAIN_Z = ("S2 exact, c = 1", "S2 exact, c fitted")
# rules for Y: threshold on s * log10 x >= t.  The S2 rules: c * rho_S2 >= 1e-4  <=>  log10 rho_S2 >= -4 - log10 c
RULES_Y = {
    "S2 exact, c = 1": {"kind": "y", "feat": "rho_S2_exact", "s": 1, "t": -4.0, "n_fit": 0},
    "S2 exact, c fitted": {"kind": "y", "feat": "rho_S2_exact", "s": 1, "t": None, "n_fit": 1},
    "S2 draw (084), c = 1": {"kind": "y", "feat": "rho_S2_draw", "s": 1, "t": -4.0, "n_fit": 0},
    "S2 draw (084), c fitted": {"kind": "y", "feat": "rho_S2_draw", "s": 1, "t": None, "n_fit": 1},
    "S2 q90, c = 1": {"kind": "y", "feat": "rho_S2_q90", "s": 1, "t": -4.0, "n_fit": 0},
    "S2 q90, c fitted": {"kind": "y", "feat": "rho_S2_q90", "s": 1, "t": None, "n_fit": 1},
    "FM q90, c = 1": {"kind": "y", "feat": "rho_FM_q90", "s": 1, "t": -4.0, "n_fit": 0},
    "FM q90, c fitted": {"kind": "y", "feat": "rho_FM_q90", "s": 1, "t": None, "n_fit": 1},
    "sqrt(S2), threshold fitted": {"kind": "y", "feat": "sqrtS2", "s": 1, "t": None, "n_fit": 1},
    "(i) single radius = linear stability alone": {"kind": "sbin", "n_fit": 0},
    "(ii) margin, threshold fitted": {"kind": "y", "feat": "margin", "s": None, "t": None, "n_fit": 2},
    "(iii) largest twist entry, threshold fitted": {"kind": "y", "feat": "tau_hat_max", "s": None, "t": None, "n_fit": 2},
    "(iii) delta4, threshold fitted": {"kind": "y", "feat": "delta4", "s": None, "t": None, "n_fit": 2},
    "(iv) L, threshold fitted": {"kind": "y", "feat": "L", "s": None, "t": None, "n_fit": 2},
    "(v) logistic (log margin, m1, m2, log T*)": {"kind": "logit", "n_fit": 5},
}


# ---------------------------------------------------------------------------------------------
def fit_rule(spec, D, outcome, weighted=False):
    """Fit on the 'stable' population of D. Returns params (dict) or None."""
    Ds = rl.subset(D, D["stable"])
    if Ds["n"] == 0:
        return None
    if spec["kind"] == "thr":
        f = rl.fit_thr(Ds, spec["feat"], b=spec["b"], A=spec["A"], weighted=weighted)
        return {"A": f["A"], "b": f["b"]}
    if spec["kind"] == "y":
        truth = Ds["Y"]
        if spec["t"] is None and truth.min() == truth.max():
            return None
        f = rl.fit_y(Ds, spec["feat"], direction=spec["s"], t=spec["t"], weighted=weighted)
        return {"s": f["s"], "t": f["t"]}
    if spec["kind"] == "sbin":
        return {}
    if spec["kind"] == "logit":
        return rl.fit_logit(Ds, outcome, weighted=weighted)
    raise ValueError(spec["kind"])


def predict_rule(spec, D, params, outcome):
    if spec["kind"] == "thr":
        return rl.predict_thr(D, spec["feat"], params["A"], params["b"])
    if spec["kind"] == "y":
        return rl.predict_y(D, spec["feat"], params["s"], params["t"])
    if spec["kind"] == "sbin":
        return D["stable"].copy()
    if spec["kind"] == "logit":
        return rl.predict_logit(D, params)
    raise ValueError(spec["kind"])


def params_text(spec, p):
    if p is None:
        return "not fitted (one class)"
    if spec["kind"] == "thr":
        return f"a = {pl.fmt(10 ** p['A'])}, b = {p['b']:.2f}" if spec["feat"] != "one" else f"r* = {pl.fmt(10 ** p['A'])}"
    if spec["kind"] == "y":
        if spec["feat"].startswith("rho_"):
            return f"c = {pl.fmt(10 ** (-4.0 - p['t']))}"
        return f"{'x >=' if p['s'] > 0 else 'x <='} {pl.fmt(10 ** (p['s'] * p['t']))}"
    if spec["kind"] == "logit":
        return "coefficients in assess.json"
    return ""


def truth_of(D, outcome):
    return D["Z"] if outcome == "Z" else D["Y"]


def evaluate(c, D, counts, pops):
    """Scores of per-orbit cells c on the populations of D: dict pop -> totals, BA and interval."""
    out = {}
    for pop, (mask, w) in pops.items():
        s = rl.score(c, w, mask)
        if counts is not None:
            s["ba_ci"] = list(pl.pct(rl.boot_ba(c, counts, w, mask)))
            s["acc_ci"] = list(pl.pct(rl.boot_acc(c, counts, w, mask)))
        out[pop] = s
    return out


def populations(D):
    p = {"stable": (D["stable"], None), "all": (D["scored"], None)}
    if D["has_weights"]:
        p["stable_weighted"] = (D["stable"], D["w"])
        p["all_weighted"] = (D["scored"], D["w"])
    return p


def ba_text(s):
    v = s["ba"]
    if not np.isfinite(v):
        return f"undefined (one class); accuracy {pl.fmt(s['accuracy'])}"
    return pl.ci(v, *s["ba_ci"]) if "ba_ci" in s else pl.fmt(v)


def cm_text(s):
    return " / ".join(f"{s[k]:.0f}" for k in ("TP", "FP", "FN", "TN"))


# ---------------------------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--boot", type=int, default=2000)
    ap.add_argument("--splits", type=int, default=500)
    args = ap.parse_args()
    try:
        os.nice(5)
    except OSError:
        pass
    t0 = time.time()
    orbits = pl.load_orbits()
    res = {"boot": args.boot, "splits": args.splits, "seed": pl.SEED, "labels": {}}
    md = ["# Experiment 101, step 3: the S2 rule against Z and Y (DEVELOPMENT, EXPLORATORY)\n",
          "Written by `experiments/101_predictor_dev/p03_assess.py`; every number is in "
          "`results/101_predictor_dev/assess.json`. Nothing here is a test: all of it is fitted or read on data "
          "that had been seen. Confusion tables are TP / FP / FN / TN with 'positive' = the outcome is 1. "
          "Intervals: 95 % bootstrap over orbits (resampled inside sampling strata), "
          f"{args.boot} replicates. 'stable' = the linearly stable orbits; 'all' = these and the linearly "
          "unstable orbits, for which every rule says no.\n"]
    for label in pl.LABELS:
        L = res["labels"][label] = {}
        md.append(f"\n# Label: {pl.LABEL_TEXT[label]}\n")
        data = {s: rl.load(s, label, orbits) for s in EVAL_SETS}
        rng = np.random.default_rng([pl.SEED, 3])
        counts = {s: pl.boot_indices(rng, data[s]["group"], args.boot) for s in EVAL_SETS}
        pops = {s: populations(data[s]) for s in EVAL_SETS}
        # ---------------- A. counts ----------------
        A = {}
        rows = []
        for s in EVAL_SETS:
            D = data[s]
            st, un = D["stable"], D["unstable"]
            A[s] = {"orbits": D["n"], "stable": int(st.sum()), "unstable": int(un.sum()), "abstentions": int(D["abstain"].sum()),
                    "abstaining_ids": [i for i, a in zip(D["ids"], D["abstain"]) if a],
                    "rungs": D["R"], "ladder": D["ladder"].tolist(), "neighbours_per_rung": D["nn"][0].tolist(),
                    "Z1_stable_by_rung": D["Z"][st].sum(0).tolist(), "Z1_unstable_by_rung": D["Z"][un].sum(0).tolist(),
                    "Z1_pairs_stable": int(D["Z"][st].sum()), "Z0_pairs_stable": int((~D["Z"][st]).sum()),
                    "Z1_pairs_unstable": int(D["Z"][un].sum()), "Z0_pairs_unstable": int((~D["Z"][un]).sum()),
                    "Y1_stable": int(D["Y"][st].sum()), "Y0_stable": int((~D["Y"][st]).sum()),
                    "Y1_unstable": int(D["Y"][un].sum()), "Y0_unstable": int((~D["Y"][un]).sum()),
                    "stable_with_non_monotone_Z": int(sum(1 for z in D["Z"][st] if np.any(z[1:] & ~z[:-1])))}
            a = A[s]
            rows.append([s, a["orbits"], a["stable"], a["unstable"], a["abstentions"], f"{a['rungs']} ({D['ladder'][0]:g} to {D['ladder'][-1]:g})",
                         f"{a['Z1_pairs_stable']} / {a['Z0_pairs_stable']}", f"{a['Z1_pairs_unstable']} / {a['Z0_pairs_unstable']}",
                         f"{a['Y1_stable']} / {a['Y0_stable']}", f"{a['Y1_unstable']} / {a['Y0_unstable']}",
                         a["stable_with_non_monotone_Z"]])
        L["A_counts"] = A
        md.append("\n## A. Outcome counts\n")
        md.append(pl.md_table(["set", "orbits", "linearly stable", "linearly unstable", "abstentions", "rungs",
                               "pairs Z = 1 / Z = 0, stable", "pairs Z = 1 / Z = 0, unstable", "Y = 1 / Y = 0, stable",
                               "Y = 1 / Y = 0, unstable", "stable orbits whose Z rises again at a larger rung"], rows))
        md.append("Z = 1 per rung among the linearly stable orbits: "
                  + "; ".join(f"{s}: {A[s]['Z1_stable_by_rung']} of {A[s]['stable']}" for s in EVAL_SETS) + ".\n")
        md.append("\nZ = 1 per rung among the linearly unstable orbits: "
                  + "; ".join(f"{s}: {A[s]['Z1_unstable_by_rung']} of {A[s]['unstable']}" for s in EVAL_SETS if A[s]["unstable"]) + ".\n")

        # ---------------- fits on the opened family ----------------
        Dop = data["opened"]
        fits = {"Z": {}, "Y": {}, "Z_weighted": {}, "Y_weighted": {}, "Z_fit_on_all": {}}
        for name, spec in RULES_Z.items():
            fits["Z"][name] = fit_rule(spec, Dop, "Z")
            fits["Z_weighted"][name] = fit_rule(spec, Dop, "Z", weighted=True)
        for name, spec in RULES_Y.items():
            fits["Y"][name] = fit_rule(spec, Dop, "Y")
            fits["Y_weighted"][name] = fit_rule(spec, Dop, "Y", weighted=True)
        # c fitted on all 417 (stable and unstable together), for the record
        for name in ("S2 exact, c fitted", "S2 draw (084), c fitted", "S2 q50, c fitted", "FM q50, c fitted"):
            f = rl.fit_thr(Dop, RULES_Z[name]["feat"], b=1.0)
            fw = rl.fit_thr(Dop, RULES_Z[name]["feat"], b=1.0, weighted=True)
            fits["Z_fit_on_all"][name] = {"c_unweighted": 10 ** f["A"], "ba_unweighted": f["ba_fit"],
                                          "c_weighted": 10 ** fw["A"], "ba_weighted": fw["ba_fit"]}
        # the curve of balanced accuracy against c (stable population of the opened family)
        cgrid = [0.25, 0.35, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0, 1.1, 1.25, 1.5, 1.75, 2.0, 2.5, 3.0, 4.0]
        curve = {}
        for feat in ("rho_S2_exact", "rho_S2_draw", "rho_S2_q50", "rho_FM_q50"):
            curve[feat] = {}
            for c in cgrid:
                cc = rl.cells(rl.predict_thr(Dop, feat, math.log10(c), 1.0), Dop["Z"])
                curve[feat][str(c)] = {"stable": rl.score(cc, None, Dop["stable"])["ba"],
                                       "stable_weighted": rl.score(cc, Dop["w"], Dop["stable"])["ba"],
                                       "all": rl.score(cc, None, Dop["scored"])["ba"],
                                       "all_weighted": rl.score(cc, Dop["w"], Dop["scored"])["ba"]}
        ycurve = {}
        for feat in ("rho_S2_exact", "rho_S2_draw", "rho_S2_q90", "rho_FM_q90"):
            ycurve[feat] = {}
            for c in cgrid:
                cc = rl.cells(rl.predict_y(Dop, feat, 1, -4.0 - math.log10(c)), Dop["Y"])
                ycurve[feat][str(c)] = {"stable": rl.score(cc, None, Dop["stable"])["ba"],
                                        "stable_weighted": rl.score(cc, Dop["w"], Dop["stable"])["ba"],
                                        "all": rl.score(cc, None, Dop["scored"])["ba"],
                                        "all_weighted": rl.score(cc, Dop["w"], Dop["scored"])["ba"]}
        # bootstrap spread of the fitted c (refitted in every replicate, stable population)
        cboot = {}
        st_idx = np.flatnonzero(Dop["stable"])
        for name in ("S2 exact, c fitted", "S2 draw (084), c fitted", "S2 q50, c fitted", "FM q50, c fitted"):
            vals = []
            for bb in range(min(args.boot, 500)):
                rep = np.repeat(np.arange(Dop["n"]), counts["opened"][bb])
                rep = rep[Dop["stable"][rep]]
                m = np.zeros(Dop["n"], dtype=bool)
                E = dict(Dop)
                for k in ("Z", "stable", "unstable", "w"):
                    E[k] = Dop[k][rep]
                E["F"] = {k: v[rep] for k, v in Dop["F"].items()}
                E["n"] = len(rep)
                vals.append(10 ** rl.fit_thr(E, RULES_Z[name]["feat"], b=1.0)["A"])
            cboot[name] = {"median": float(np.median(vals)), "ci": list(pl.pct(vals))}
        L["fits_opened"] = {k: {n: (None if p is None else {kk: (vv.tolist() if isinstance(vv, np.ndarray) else vv) for kk, vv in p.items()})
                                for n, p in v.items()} for k, v in fits.items()}
        L["c_curve_opened"] = {"Z": curve, "Y": ycurve}
        L["c_fitted_bootstrap"] = cboot

        # ---------------- B. the rule at c = 1 and at the fitted c ----------------
        B = {}
        md.append("\n## B. The rule at c = 1 and at the c fitted on the opened family\n")
        md.append("The conversions: 'exact' uses kappa_exact (orbit alone), 'draw (084)' the kappa_tot of experiment 084, "
                  "'q50' / 'q90' the median / 90th percentile of kappa over phase and direction (orbit alone), 'FM' the "
                  "frequency-map distance (README section 3). c fitted = best balanced accuracy on the 141 linearly stable "
                  "orbits of the opened family, pooled rungs, unweighted.\n")
        md.append("\nFitted c (Z, pooled rungs), with the spread over bootstrap resamples of the 141 orbits (500 refits), and "
                  "the c that would be fitted on all 417 orbits (not used; see section E of the README):\n")
        md.append(pl.md_table(["conversion", "c fitted on the 141", "bootstrap median [95 %]", "c fitted weighted to the family (141)",
                               "c fitted on all 417, unweighted", "c fitted on all 417, weighted"],
                              [[n.replace(", c fitted", ""), pl.fmt(10 ** fits["Z"][n]["A"]), pl.ci(cboot[n]["median"], *cboot[n]["ci"]),
                                pl.fmt(10 ** fits["Z_weighted"][n]["A"]),
                                pl.fmt(fits["Z_fit_on_all"][n]["c_unweighted"]), pl.fmt(fits["Z_fit_on_all"][n]["c_weighted"])]
                               for n in cboot]))
        md.append("\nBalanced accuracy against c on the opened family (Z, pooled rungs; no interval):\n")
        md.append(pl.md_table(["c"] + [str(c) for c in cgrid],
                              [[f"{feat}, {pop}"] + [pl.fmt(curve[feat][str(c)][pop]) for c in cgrid]
                               for feat in curve for pop in ("stable", "stable_weighted", "all", "all_weighted")]))
        md.append("\nThe same for Y (rule: c * rho >= 1e-4):\n")
        md.append(pl.md_table(["c"] + [str(c) for c in cgrid],
                              [[f"{feat}, {pop}"] + [pl.fmt(ycurve[feat][str(c)][pop]) for c in cgrid]
                               for feat in ycurve for pop in ("stable", "stable_weighted", "all", "all_weighted")]))
        zc, yc = {}, {}        # per-orbit cells: [set][rule]
        zpred = {}
        for s in EVAL_SETS:
            D = data[s]
            zc[s], yc[s], zpred[s] = {}, {}, {}
            B[s] = {"Z": {}, "Y": {}, "Z_per_rung": {}}
            for name, spec in RULES_Z.items():
                p = fits["Z"][name]
                if p is None:
                    continue
                pred = predict_rule(spec, D, p, "Z")
                zpred[s][name] = pred
                zc[s][name] = rl.cells(pred, D["Z"])
                B[s]["Z"][name] = evaluate(zc[s][name], D, counts[s], pops[s])
            for name, spec in RULES_Y.items():
                p = fits["Y"][name]
                if p is None:
                    continue
                yc[s][name] = rl.cells(predict_rule(spec, D, p, "Y"), D["Y"])
                B[s]["Y"][name] = evaluate(yc[s][name], D, counts[s], pops[s])
            for name in ("S2 exact, c = 1", "S2 exact, c fitted", "S2 draw (084), c = 1", "(i) single radius r*", "(iv) a * L^b"):
                pr = []
                for j in range(D["R"]):
                    cj = rl.cells(zpred[s][name][:, j], D["Z"][:, j])
                    e = {"stable": rl.score(cj, None, D["stable"]), "unstable": rl.score(cj, None, D["unstable"]),
                         "all": rl.score(cj, None, D["scored"])}
                    if D["has_weights"]:
                        e["all_weighted"] = rl.score(cj, D["w"], D["scored"])
                    pr.append(e)
                B[s]["Z_per_rung"][name] = pr
        L["B_rule"] = B
        zrules_show = [n for n in RULES_Z if n.startswith(("S2", "FM")) and "a and b" not in n]
        for s in EVAL_SETS:
            D = data[s]
            md.append(f"\n### {s}: {pl.SETS[s]['text']}\n")
            if s != "opened":
                md.append("Constants as fitted on the opened family; nothing refitted.\n")
            hdr = ["rule (Z, pooled rungs)", "c", "stable: TP / FP / FN / TN", "balanced accuracy, stable", "all: TP / FP / FN / TN",
                   "balanced accuracy, all"]
            if D["has_weights"]:
                hdr += ["balanced accuracy, stable, weighted", "balanced accuracy, all, weighted"]
            rows = []
            for n in zrules_show:
                e = B[s]["Z"][n]
                r = [n, pl.fmt(10 ** fits["Z"][n]["A"]), cm_text(e["stable"]), ba_text(e["stable"]), cm_text(e["all"]), ba_text(e["all"])]
                if D["has_weights"]:
                    r += [ba_text(e["stable_weighted"]), ba_text(e["all_weighted"])]
                rows.append(r)
            md.append(pl.md_table(hdr, rows))
            for n in ("S2 exact, c = 1", "S2 exact, c fitted"):
                md.append(f"\nPer rung, rule '{n}' (c = {pl.fmt(10 ** fits['Z'][n]['A'])}):\n")
                hdr = ["rung rho", "neighbours", "stable: TP / FP / FN / TN", "balanced accuracy, stable", "unstable: FN / TN", "balanced accuracy, all"]
                if D["has_weights"]:
                    hdr.append("balanced accuracy, all, weighted")
                rows = []
                for j, e in enumerate(B[s]["Z_per_rung"][n]):
                    f = lambda x: pl.fmt(x["ba"]) if np.isfinite(x["ba"]) else f"one class (accuracy {pl.fmt(x['accuracy'])})"  # noqa: E731
                    r = [f"{D['ladder'][j]:g}", int(D["nn"][0, j]), cm_text(e["stable"]), f(e["stable"]),
                         f"{e['unstable']['FN']:.0f} / {e['unstable']['TN']:.0f}", f(e["all"])]
                    if D["has_weights"]:
                        r.append(f(e["all_weighted"]))
                    rows.append(r)
                md.append(pl.md_table(hdr, rows))
            hdr = ["rule (Y at rho = 1e-4)", "constant", "stable: TP / FP / FN / TN", "balanced accuracy, stable", "all: TP / FP / FN / TN",
                   "balanced accuracy, all"]
            if D["has_weights"]:
                hdr += ["balanced accuracy, stable, weighted", "balanced accuracy, all, weighted"]
            rows = []
            for n in [k for k in RULES_Y if k.startswith(("S2", "FM"))]:
                if n not in B[s]["Y"]:
                    continue
                e = B[s]["Y"][n]
                r = [n, params_text(RULES_Y[n], fits["Y"][n]), cm_text(e["stable"]), ba_text(e["stable"]), cm_text(e["all"]), ba_text(e["all"])]
                if D["has_weights"]:
                    r += [ba_text(e["stable_weighted"]), ba_text(e["all_weighted"])]
                rows.append(r)
            md.append("\n" + pl.md_table(hdr, rows))

        # ---------------- C. baselines, in-sample, on the opened family ----------------
        C = {"Z": {}, "Y": {}}
        md.append("\n## C. Baselines on the opened family\n")
        md.append("Every baseline is fitted on the same 141 linearly stable orbits (criterion: balanced accuracy, stable "
                  "population). 'Difference' = balanced accuracy of the S2 rule minus that of the row's rule on the same "
                  "bootstrap resamples (paired), with the fitted numbers held fixed. A positive difference favours the S2 rule.\n")
        D = Dop
        for outcome, rules, cc, ref1, ref2 in (("Z", RULES_Z, zc["opened"], "S2 exact, c = 1", "S2 exact, c fitted"),
                                               ("Y", RULES_Y, yc["opened"], "S2 exact, c = 1", "S2 exact, c fitted")):
            rows = []
            for name, spec in rules.items():
                if name not in cc:
                    continue
                e = B["opened"][outcome][name]
                ent = {"params": params_text(spec, fits[outcome][name]), "n_fitted": spec["n_fit"], "scores": e, "diff": {}}
                for ref in (ref1, ref2):
                    ent["diff"][ref] = {}
                    for pop, (mask, w) in pops["opened"].items():
                        d0 = rl.score(cc[ref], w, mask)["ba"] - rl.score(cc[name], w, mask)["ba"]
                        db = rl.boot_ba(cc[ref], counts["opened"], w, mask) - rl.boot_ba(cc[name], counts["opened"], w, mask)
                        ent["diff"][ref][pop] = {"value": float(d0), "ci": list(pl.pct(db))}
                C[outcome][name] = ent
                d1, d2 = ent["diff"][ref1], ent["diff"][ref2]
                rows.append([name, spec["n_fit"], ent["params"], ba_text(e["stable"]),
                             pl.ci(d1["stable"]["value"], *d1["stable"]["ci"]), pl.ci(d2["stable"]["value"], *d2["stable"]["ci"]),
                             ba_text(e["stable_weighted"]), pl.ci(d1["stable_weighted"]["value"], *d1["stable_weighted"]["ci"]),
                             ba_text(e["all"]), ba_text(e["all_weighted"])])
            md.append(f"\n### Outcome {outcome}{' (pooled rungs)' if outcome == 'Z' else ' (per orbit at rho = 1e-4)'}, in-sample\n")
            md.append(pl.md_table(["rule", "fitted numbers", "values", "balanced accuracy, stable (141)",
                                   f"difference, '{ref1}' minus row (stable)", f"difference, '{ref2}' minus row (stable)",
                                   "balanced accuracy, stable, weighted", f"difference, '{ref1}' minus row (stable, weighted)",
                                   "balanced accuracy, all (417)", "balanced accuracy, all, weighted"], rows))
        # weighted fits, for the record
        Cw = {"Z": {}, "Y": {}}
        rows = []
        for outcome, rules in (("Z", RULES_Z), ("Y", RULES_Y)):
            for name, spec in rules.items():
                p = fits[outcome + "_weighted"][name]
                if p is None:
                    continue
                cc_ = rl.cells(predict_rule(spec, D, p, outcome), truth_of(D, outcome))
                e = evaluate(cc_, D, counts["opened"], pops["opened"])
                Cw[outcome][name] = {"params": params_text(spec, p), "scores": e}
                rows.append([outcome, name, params_text(spec, p), ba_text(e["stable_weighted"]), ba_text(e["all_weighted"]), ba_text(e["stable"])])
        md.append("\n### The same rules with their numbers fitted on the weighted criterion (weights of the sampling strata)\n")
        md.append(pl.md_table(["outcome", "rule", "values", "balanced accuracy, stable, weighted", "balanced accuracy, all, weighted",
                               "balanced accuracy, stable, unweighted"], rows))
        L["C_baselines_in_sample"] = C
        L["C_baselines_weighted_fit"] = Cw

        # ---------------- C2. repeated half splits ----------------
        S = {"Z": {}, "Y": {}}
        rngs = np.random.default_rng([pl.SEED, 4])
        acc = {"Z": {n: [] for n in RULES_Z}, "Y": {n: [] for n in RULES_Y}}
        fitted_c = {"Z": [], "Y": []}
        for rep in range(args.splits):
            train = np.zeros(D["n"], dtype=bool)
            for g in np.unique(D["group"]):
                idx = np.flatnonzero(D["group"] == g)
                perm = rngs.permutation(idx)
                k = len(idx) // 2 + (int(rngs.integers(0, 2)) if len(idx) % 2 else 0)
                train[perm[:k]] = True
            Dtr, Dte = rl.subset(D, train), rl.subset(D, ~train)
            for outcome, rules in (("Z", RULES_Z), ("Y", RULES_Y)):
                for name, spec in rules.items():
                    p = fit_rule(spec, Dtr, outcome)
                    if p is None:
                        acc[outcome][name].append([np.nan, np.nan])
                        continue
                    cc_ = rl.cells(predict_rule(spec, Dte, p, outcome), truth_of(Dte, outcome))
                    acc[outcome][name].append([rl.score(cc_, None, Dte["stable"])["ba"], rl.score(cc_, None, Dte["scored"])["ba"]])
                    if name == "S2 exact, c fitted":
                        fitted_c[outcome].append(10 ** p["A"] if outcome == "Z" else 10 ** (-4.0 - p["t"]))
        md.append(f"\n### Half splits: fitted on one half of the orbits of each sampling stratum, scored on the other half ({args.splits} splits)\n")
        md.append("Mean of the test-half balanced accuracy; 'difference' = S2 rule minus the row's rule on the same test half: mean, "
                  "the 2.5 % and 97.5 % points over the splits (a spread over splits of one sample, not a confidence interval), and "
                  "the share of splits in which the S2 rule is ahead.\n")
        for outcome, rules, ref1, ref2 in (("Z", RULES_Z, "S2 exact, c = 1", "S2 exact, c fitted"), ("Y", RULES_Y, "S2 exact, c = 1", "S2 exact, c fitted")):
            arr = {n: np.array(v) for n, v in acc[outcome].items()}
            rows = []
            for name in rules:
                a = arr[name]
                ent = {"test_ba_stable_mean": float(np.nanmean(a[:, 0])), "test_ba_stable_pct": list(pl.pct(a[:, 0])),
                       "test_ba_all_mean": float(np.nanmean(a[:, 1])), "diff": {}}
                for ref in (ref1, ref2):
                    d = arr[ref][:, 0] - a[:, 0]
                    ent["diff"][ref] = {"mean": float(np.nanmean(d)), "pct": list(pl.pct(d)), "share_positive": float(np.nanmean(d > 0)),
                                        "share_negative": float(np.nanmean(d < 0))}
                S[outcome][name] = ent
                rows.append([name, pl.ci(ent["test_ba_stable_mean"], *ent["test_ba_stable_pct"]),
                             pl.ci(ent["diff"][ref1]["mean"], *ent["diff"][ref1]["pct"]), pl.fmt(ent["diff"][ref1]["share_positive"]),
                             pl.ci(ent["diff"][ref2]["mean"], *ent["diff"][ref2]["pct"]), pl.fmt(ent["diff"][ref2]["share_positive"]),
                             pl.fmt(ent["test_ba_all_mean"])])
            S[outcome]["fitted_c_of_S2_exact"] = {"median": float(np.median(fitted_c[outcome])), "pct": list(pl.pct(fitted_c[outcome]))}
            md.append(f"\nOutcome {outcome} (c of 'S2 exact, c fitted' over the training halves: median "
                      f"{pl.fmt(S[outcome]['fitted_c_of_S2_exact']['median'])}, 2.5 % to 97.5 % {pl.fmt(S[outcome]['fitted_c_of_S2_exact']['pct'][0])} to "
                      f"{pl.fmt(S[outcome]['fitted_c_of_S2_exact']['pct'][1])}):\n")
            md.append(pl.md_table(["rule", "test balanced accuracy, stable: mean [2.5 %, 97.5 %]",
                                   f"difference, '{ref1}' minus row", "share of splits ahead",
                                   f"difference, '{ref2}' minus row", "share of splits ahead", "test balanced accuracy, all: mean"], rows))
        L["C_half_splits"] = S

        # ---------------- D. transfer ----------------
        T = {"Z": {}, "Y": {}}
        md.append("\n## D. Transfer: fitted on one set, scored on another without refitting\n")
        md.append("Balanced accuracy on the linearly stable orbits of the scoring set (pooled rungs for Z), with its bootstrap "
                  "interval; 'acc' = share of correct predictions where the scoring set holds one class only. "
                  "Rules with no fitted number are the same in every column block.\n")
        fit_sets = ("opened", "R4", "R2b", "pilot2")
        for outcome, rules in (("Z", RULES_Z), ("Y", RULES_Y)):
            pf = {fs: {n: fit_rule(spec, data[fs], outcome) for n, spec in rules.items()} for fs in fit_sets}
            for fs in fit_sets:
                T[outcome][fs] = {}
                for n, spec in rules.items():
                    p = pf[fs][n]
                    T[outcome][fs][n] = {"params": params_text(spec, p), "on": {}}
                    if p is None:
                        continue
                    for ts in EVAL_SETS:
                        Dt = data[ts]
                        cc_ = rl.cells(predict_rule(spec, Dt, p, outcome), truth_of(Dt, outcome))
                        e = evaluate(cc_, Dt, counts[ts], {"stable": (Dt["stable"], None), "all": (Dt["scored"], None)})
                        T[outcome][fs][n]["on"][ts] = e
            for fs in fit_sets:
                def cell(n, ts):
                    e = T[outcome][fs][n]["on"].get(ts)
                    if e is None:
                        return "-"
                    s_ = e["stable"]
                    if np.isfinite(s_["ba"]):
                        return pl.ci(s_["ba"], *s_["ba_ci"], nd=2)
                    return f"acc {pl.fmt(s_['accuracy'], 2)}"
                md.append(f"\nOutcome {outcome}, fitted on **{fs}**:\n")
                md.append(pl.md_table(["rule", "fitted values"] + [f"scored on {ts}" for ts in EVAL_SETS],
                                      [[n, T[outcome][fs][n]["params"]] + [cell(n, ts) for ts in EVAL_SETS] for n in rules]))
            # paired differences on the transfer targets (fitted on opened)
            rows = []
            T[outcome]["paired_differences_fitted_on_opened"] = {}
            for ts in ("R4", "R2b", "pilot2"):
                Dt = data[ts]
                T[outcome]["paired_differences_fitted_on_opened"][ts] = {}
                for ref in ("S2 exact, c = 1", "S2 exact, c fitted"):
                    pr = pf["opened"][ref]
                    cr = rl.cells(predict_rule(rules[ref], Dt, pr, outcome), truth_of(Dt, outcome))
                    for n, spec in rules.items():
                        p = pf["opened"][n]
                        if p is None or n == ref:
                            continue
                        cn = rl.cells(predict_rule(spec, Dt, p, outcome), truth_of(Dt, outcome))
                        d0 = rl.score(cr, None, Dt["stable"])["ba"] - rl.score(cn, None, Dt["stable"])["ba"]
                        if not np.isfinite(d0):
                            continue
                        db = rl.boot_ba(cr, counts[ts], None, Dt["stable"]) - rl.boot_ba(cn, counts[ts], None, Dt["stable"])
                        T[outcome]["paired_differences_fitted_on_opened"][ts].setdefault(ref, {})[n] = {"value": float(d0), "ci": list(pl.pct(db))}
            pdx = T[outcome]["paired_differences_fitted_on_opened"]
            for ref in ("S2 exact, c = 1", "S2 exact, c fitted"):
                rows = []
                for n in rules:
                    r = [n]
                    for ts in ("R4", "R2b", "pilot2"):
                        v = pdx[ts].get(ref, {}).get(n)
                        r.append(pl.ci(v["value"], *v["ci"]) if v else "-")
                    if any(x != "-" for x in r[1:]):
                        rows.append(r)
                md.append(f"\nOutcome {outcome}: difference '{ref}' minus the row's rule, everything fitted on the opened family, scored on "
                          "the stable orbits of the other set (paired bootstrap):\n")
                md.append(pl.md_table(["rule", "on R4", "on R2b", "on pilot2"], rows))
        L["D_transfer"] = T
        print(label, "done", round(time.time() - t0), "s", flush=True)
    res["wall_seconds"] = time.time() - t0
    pl.write_json(pl.OUT / "assess.json", res)
    (pl.OUT / "assess.md").write_text(pl.wording("\n".join(md)))
    print("written", pl.OUT / "assess.md", round(time.time() - t0), "s")


if __name__ == "__main__":
    main()
