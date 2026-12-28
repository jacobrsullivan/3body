"""Experiment 105, step 4: symbolic regression (pysr) with leave-one-set-out scoring.
DEVELOPMENT PHASE, EXPLORATORY.

    nice -n 5 .env/bin/python experiments/105_refine_empirical/e04_pysr.py --workers 5     # all jobs, then the tables
    nice -n 5 .env/bin/python experiments/105_refine_empirical/e04_pysr.py --collect        # tables only

One job = one (fitting set, feature group).  Target: log10 of the measured radius rho_50 (label
v2) of the orbits of the fitting set whose radius lies inside the ladder.  Inputs: log10 of the
quantities of the feature group.  Operators + - * / min max, constants free, complexity at most
12.  Each job runs pysr serially with a fixed seed (deterministic=True), so a job repeats exactly;
jobs run side by side as separate processes (at most --workers).  Every member of every Pareto
front is then evaluated on all orbits and scored with lib105.score.

Writes results/105_refine_empirical/pysr/<fit>__<group>.json, pysr_fronts.csv, pysr.md.
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time

import numpy as np
import pandas as pd

import lib105 as L
import forms105 as F

GROUPS = {
    # linearised flow and orbit only
    "lin": ["L", "condV", "margin", "om1", "om2", "gap2", "delta4", "kap", "kap1", "kap2", "rkap", "Tstar", "dmin", "mratio"],
    # the same plus quantities that need the twist
    "twist": ["L", "condV", "margin", "om1", "om2", "kap", "rkap", "rhoS2", "rself", "rtw", "dS2", "rline2", "rS3", "teig"],
}
FITSETS = ("opened", "R4", "pilot2", "R3", "R2b_t20", "pooled5")
MAXSIZE = 12
NITER = 400
SEED = 20261228


def table(d):
    P = F.Pairs(d, 6)
    X, _ = F.features(d)
    X["rself"] = P.radius(mask=P.t.self)
    X["rline2"] = L.to_radius(d.line2_action_hat.abs(), d.U, d.kap)
    X["rS3"] = L.to_radius(d.S3, d.U, d.kap)
    return np.log10(X)


def fit_mask(d, fs):
    inside = (d.code == 0).to_numpy()
    if fs == "pooled5":
        m = np.zeros(len(d), bool)
        for s in L.TRANSFER_SETS:
            m |= L.set_mask(d, s)
        return m & inside
    return L.set_mask(d, fs) & inside


def run_job(fs, group):
    from pysr import PySRRegressor
    d = L.load_orbits()
    lX = table(d)
    names = GROUPS[group]
    m = fit_mask(d, fs)
    Xf = lX.loc[m, names].to_numpy()
    yf = np.log10(d.rho50.to_numpy()[m])
    w = None
    if fs == "pooled5":                      # every set the same total weight
        w = np.zeros(len(d))
        for s in L.TRANSFER_SETS:
            ms = L.set_mask(d, s) & (d.code == 0).to_numpy()
            w[ms] = 1.0 / ms.sum()
        w = w[m] * m.sum() / len(L.TRANSFER_SETS)
    t0 = time.time()
    model = PySRRegressor(niterations=NITER, populations=20, population_size=33, maxsize=MAXSIZE,
                          binary_operators=["+", "-", "*", "/", "min", "max"], unary_operators=[],
                          elementwise_loss="L1DistLoss()", model_selection="best",
                          deterministic=True, parallelism="serial", random_state=SEED,
                          verbosity=0, progress=False, temp_equation_file=True)
    model.fit(Xf, yf, weights=w, variable_names=names)
    eq = model.equations_
    Xall = lX[names].to_numpy()
    rows = []
    for i in range(len(eq)):
        try:
            pred_log = np.asarray(model.predict(Xall, index=i), dtype=float)
        except Exception as e:      # an expression that cannot be evaluated on some orbit
            pred_log = np.full(len(d), np.nan)
        rows.append({"fit": fs, "group": group, "complexity": int(eq.complexity.iloc[i]), "loss_L1_insample": float(eq.loss.iloc[i]),
                     "equation": str(eq.equation.iloc[i]), "pred_log10": pred_log.tolist()})
    (L.OUT / "pysr").mkdir(parents=True, exist_ok=True)
    L.write_json(L.OUT / "pysr" / f"{fs}__{group}.json", {"fit": fs, "group": group, "features": names, "n_fit": int(m.sum()),
                                                         "seconds": time.time() - t0, "niterations": NITER, "seed": SEED,
                                                         "front": rows})
    print(fs, group, "done", round(time.time() - t0, 1), "s", flush=True)


def collect():
    d = L.load_orbits()
    recs = []
    for fs in FITSETS:
        for group in GROUPS:
            p = L.OUT / "pysr" / f"{fs}__{group}.json"
            if not p.exists():
                continue
            J = json.loads(p.read_text())
            for r in J["front"]:
                pred = 10.0 ** np.array([np.nan if v is None else v for v in r["pred_log10"]], dtype=float)
                sc = L.score(d, pred, n_boot=0)
                others = [s for s in L.TRANSFER_SETS if s != fs]
                rec = {"fit": fs, "group": group, "complexity": r["complexity"], "loss_L1_insample": r["loss_L1_insample"],
                       "equation": r["equation"],
                       "other_abs_p68": float(np.mean([sc[s]["abs_p68"] for s in others])),
                       "other_abs_med": float(np.mean([abs(sc[s]["med"]) for s in others])),
                       "other_worst_abs_med": float(np.max([abs(sc[s]["med"]) for s in others])),
                       "other_near": float(np.mean([sc[s]["near_acc"] for s in others])),
                       "other_spearman": float(np.nanmean([sc[s]["spearman"] for s in others])),
                       "sd_med": sc["transfer"]["sd_med"], "pooled_abs_p68": sc["transfer"]["pooled_abs_p68"]}
                for s in L.SCORE_SETS:
                    rec[f"{s}:med"] = sc[s]["med"]
                    rec[f"{s}:abs_p68"] = sc[s]["abs_p68"]
                    rec[f"{s}:near"] = sc[s]["near_acc"]
                recs.append(rec)
    R = pd.DataFrame(recs)
    R.to_csv(L.OUT / "pysr_fronts.csv", index=False)
    ref = {}
    P = F.Pairs(d, 6)
    for name, pred in (("rho_S2, c = 1", d.rho_S2.to_numpy()), ("SELF, c = 1", P.radius(mask=P.t.self))):
        sc = L.score(d, pred, n_boot=0)
        ref[name] = {"mean abs_p68 over the five transfer sets": float(np.mean([sc[s]["abs_p68"] for s in L.TRANSFER_SETS])),
                     "pooled_abs_p68": sc["transfer"]["pooled_abs_p68"], "sd_med": sc["transfer"]["sd_med"]}
    md = ["# Experiment 105, step 4: symbolic regression, leave-one-set-out (DEVELOPMENT, exploratory)", "",
          f"pysr, operators + - * / min max on log10 inputs, L1 loss, complexity at most {MAXSIZE}, {NITER} iterations, "
          f"20 populations of 33, serial and deterministic with seed {SEED}. Target: log10 rho_50 (label v2), orbits "
          "inside the ladder. `other_*`: mean over the transfer sets other than the fitting set (for `pooled5`, which is "
          "fitted on all five with equal weight per set, there is no other set: its columns are in-sample and are a "
          "ceiling, not a transfer score).", "",
          "Reference, no fitted number: " + "; ".join(f"{k}: " + ", ".join(f"{a} {b:.3f}" for a, b in v.items()) for k, v in ref.items()), ""]
    show = ["complexity", "loss_L1_insample", "other_abs_p68", "other_abs_med", "other_worst_abs_med", "other_near",
            "other_spearman", "sd_med", "pooled_abs_p68", "equation"]
    for group in GROUPS:
        md += [f"## Feature group `{group}`: " + ", ".join(GROUPS[group]), ""]
        for fs in FITSETS:
            g = R[(R.fit == fs) & (R.group == group)]
            if not len(g):
                continue
            md += [f"**Pareto front, fitted on {fs}**", "", L.to_md(g[show].round(3), index=False), ""]
    # summary: per (fit, group) the member with the best in-sample loss, and the member with the best transfer
    rows = []
    for (fs, group), g in R.groupby(["fit", "group"], sort=False):
        a = g.sort_values("loss_L1_insample").iloc[0]
        b = g.sort_values("other_abs_p68").iloc[0]
        rows.append({"fit": fs, "group": group, "front size": len(g),
                     "most accurate in-sample: complexity": a.complexity, "its in-sample L1": a.loss_L1_insample,
                     "its other_abs_p68": a.other_abs_p68, "best on the other sets (chosen with hindsight): complexity": b.complexity,
                     "its other_abs_p68 ": b.other_abs_p68, "its equation": b.equation})
    S = pd.DataFrame(rows)
    md += ["## Summary", "", L.to_md(S.round(3), index=False), ""]
    for group in GROUPS:
        g = R[(R.group == group) & (R.fit != "pooled5")]
        md += [f"Group `{group}`: {len(g)} front members over the five fitting sets; `other_abs_p68` smallest "
               f"{g.other_abs_p68.min():.3f}, median {g.other_abs_p68.median():.3f}; members below the rho_S2 reference "
               f"({ref['rho_S2, c = 1']['mean abs_p68 over the five transfer sets']:.3f}): "
               f"{(g.other_abs_p68 < ref['rho_S2, c = 1']['mean abs_p68 over the five transfer sets']).sum()}.", ""]
    (L.OUT / "pysr.md").write_text("\n".join(md) + "\n")
    L.write_json(L.OUT / "pysr_summary.json", {"reference": ref, "summary": rows})
    print("\n".join(md[-12:]))
    print(S.round(3).to_string())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--job", nargs=2, metavar=("FIT", "GROUP"))
    ap.add_argument("--collect", action="store_true")
    ap.add_argument("--workers", type=int, default=5)
    a = ap.parse_args()
    if a.job:
        run_job(*a.job)
        return
    if not a.collect:
        assert a.workers <= 5
        jobs = [(fs, g) for g in GROUPS for fs in FITSETS]
        running = []
        t0 = time.time()
        while jobs or running:
            running = [p for p in running if p.poll() is None]
            while jobs and len(running) < a.workers:
                fs, g = jobs.pop(0)
                running.append(subprocess.Popen([sys.executable, __file__, "--job", fs, g]))
            time.sleep(2)
        print("all jobs done", round(time.time() - t0, 1), "s")
    collect()


if __name__ == "__main__":
    main()
