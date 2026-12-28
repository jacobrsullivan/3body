"""Experiment 105, step 3: small closed forms with fitted numbers, scored by leave-one-set-out.
DEVELOPMENT PHASE, EXPLORATORY.

    nice -n 5 .env/bin/python experiments/105_refine_empirical/e03_power_forms.py

Forms: (a) c * (one candidate radius), one fitted number; (b) a product of powers of at most
three quantities, log10 rho = a + sum b_i log10 x_i, least squares on the orbits of the fitting
set whose measured radius lies inside the ladder; (c) min and harmonic mean of two candidate
radii, each with its constant fitted first.  Every form is fitted on ONE set and scored on every
set with lib105.score; the leave-one-set-out summary is the mean, over the fitting sets and the
OTHER transfer sets, of the 68 % point of |x| and of |median x|.

Reads results/104_dev_master/dev_orbits.parquet.  Writes results/105_refine_empirical/
power_forms.md, power_forms_loso.csv, power_forms.json.
"""
from __future__ import annotations

import itertools
import time

import numpy as np
import pandas as pd

import lib105 as L
import forms105 as F

FITS = ("opened", "R4", "pilot2", "R3", "R2b_t20")       # fitting sets of the summary
MAXK = 3


def loso(d, y, logX, masks_fit, names, label):
    """Fit on each set of FITS, score everywhere.  Returns the summary record and the cells."""
    cells = []
    for fs in FITS:
        m = masks_fit[fs]
        coef = F.fit_power(logX[m], y[m]) if logX.shape[1] else np.array([np.median(y[m])])
        pred = F.predict_power(coef, logX) if logX.shape[1] else np.full(len(y), 10.0 ** coef[0])
        sc = L.score(d, pred, n_boot=0)
        for s in L.SCORE_SETS:
            cells.append({"form": label, "fit": fs, "score": s, "med": sc[s]["med"], "abs_p68": sc[s]["abs_p68"],
                          "half_width": sc[s]["half_width"], "spearman": sc[s]["spearman"], "near_acc": sc[s]["near_acc"],
                          "coef": [float(c) for c in coef]})
    C = pd.DataFrame(cells)
    off = C[(C.fit != C.score) & C.score.isin(FITS)]
    on = C[C.fit == C.score]
    rec = {"form": label, "n_terms": len(names),
           "loso_abs_p68": float(off.abs_p68.mean()), "loso_abs_med": float(off.med.abs().mean()),
           "loso_worst_abs_med": float(off.med.abs().max()), "loso_near": float(off.near_acc.mean()),
           "loso_spearman": float(off.spearman.mean()),
           "insample_abs_p68": float(on.abs_p68.mean()), "insample_near": float(on.near_acc.mean())}
    o = C[(C.fit == "opened")]
    for s in L.SCORE_SETS:
        rec[f"fit opened -> {s}: med"] = float(o[o.score == s].med.iloc[0])
    rec["fit opened: off-set abs_p68"] = float(o[(o.score != "opened") & o.score.isin(FITS)].abs_p68.mean())
    rec["fit opened: coef"] = o.coef.iloc[0]
    return rec, C


def main():
    t0 = time.time()
    d = L.load_orbits()
    P = F.Pairs(d, 6)
    X, grp = F.features(d)
    X["rself"] = P.radius(mask=P.t.self)
    grp["rself"] = "twist"
    y = np.log10(d.rho50.to_numpy())
    inside = (d.code == 0).to_numpy()
    masks_fit = {fs: L.set_mask(d, fs) & inside for fs in L.FIT_SETS}
    lX = np.log10(X)
    md = ["# Experiment 105, step 3: small fitted forms, leave-one-set-out (DEVELOPMENT, exploratory)", ""]
    out = {}

    # reference: no fitted number
    refs = []
    for name, pred in (("rho_S2, c = 1", d.rho_S2.to_numpy()), ("SELF, c = 1", X.rself.to_numpy())):
        sc = L.score(d, pred, n_boot=0)
        refs.append({"form": name, "loso_abs_p68": np.mean([sc[s]["abs_p68"] for s in FITS]),
                     "loso_abs_med": np.mean([abs(sc[s]["med"]) for s in FITS]),
                     "loso_worst_abs_med": np.max([abs(sc[s]["med"]) for s in FITS]),
                     "loso_near": np.mean([sc[s]["near_acc"] for s in FITS]),
                     "loso_spearman": np.mean([sc[s]["spearman"] for s in FITS])})
    md += ["## Reference rows (no fitted number; the same value whatever the fitting set)", "",
           "Mean over the five transfer sets of the per-set 68 % point of |x|, of |median x|, of the near accuracy and "
           "of the Spearman correlation.", "", L.to_md(pd.DataFrame(refs).round(3), index=False), ""]
    out["references"] = refs

    # (a) + (b): all products of powers of up to three quantities
    names_all = list(X.columns)
    lin = [n for n in names_all if grp[n] == "lin"]
    recs = []
    allcells = []
    # slope fixed at 1: c * radius
    for n in ("rhoS2", "rself", "rkap", "rtw"):
        yy = y - lX[n].to_numpy()
        cells = []
        for fs in FITS:
            m = masks_fit[fs]
            c = np.median(yy[m])
            pred = 10.0 ** (c + lX[n].to_numpy())
            sc = L.score(d, pred, n_boot=0)
            for s in L.SCORE_SETS:
                cells.append({"form": f"c * {n}", "fit": fs, "score": s, "med": sc[s]["med"], "abs_p68": sc[s]["abs_p68"],
                              "half_width": sc[s]["half_width"], "spearman": sc[s]["spearman"],
                              "near_acc": sc[s]["near_acc"], "coef": [float(c)]})
        C = pd.DataFrame(cells)
        off = C[(C.fit != C.score) & C.score.isin(FITS)]
        on = C[C.fit == C.score]
        o = C[C.fit == "opened"]
        rec = {"form": f"c * {n}", "n_terms": 0, "loso_abs_p68": off.abs_p68.mean(), "loso_abs_med": off.med.abs().mean(),
               "loso_worst_abs_med": off.med.abs().max(), "loso_near": off.near_acc.mean(),
               "loso_spearman": off.spearman.mean(), "insample_abs_p68": on.abs_p68.mean(),
               "insample_near": on.near_acc.mean(),
               "fit opened: off-set abs_p68": o[(o.score != "opened") & o.score.isin(FITS)].abs_p68.mean(),
               "fit opened: coef": o.coef.iloc[0], "group": "one constant"}
        for s in L.SCORE_SETS:
            rec[f"fit opened -> {s}: med"] = float(o[o.score == s].med.iloc[0])
        recs.append(rec)
        allcells.append(C)
    n_forms = 0
    for k in range(1, MAXK + 1):
        for names in itertools.combinations(names_all, k):
            # skip sets of nearly collinear by construction (rhoS2 with S2 and kap and U is fine: least squares decides)
            rec, C = loso(d, y, lX[list(names)].to_numpy(), masks_fit, names, " * ".join(names))
            rec["group"] = "linearised flow only" if all(grp[n] == "lin" for n in names) else \
                ("uses the horizon" if any(grp[n] == "hor" for n in names) else "uses the twist")
            if any(grp[n] == "hor" for n in names) and any(grp[n] == "twist" for n in names):
                rec["group"] = "uses the twist and the horizon"
            recs.append(rec)
            n_forms += 1
            if k <= 2:
                allcells.append(C)
    R = pd.DataFrame(recs)
    R.to_csv(L.OUT / "power_forms_loso.csv", index=False)
    show = ["form", "group", "loso_abs_p68", "loso_abs_med", "loso_worst_abs_med", "loso_near", "loso_spearman",
            "insample_abs_p68", "fit opened: off-set abs_p68"] + [f"fit opened -> {s}: med" for s in L.SCORE_SETS]
    md += [f"## Products of powers of at most {MAXK} quantities: {n_forms} forms, each fitted on each of {len(FITS)} sets", "",
           "Quantities: " + ", ".join(f"`{n}` ({grp[n]})" for n in names_all) + ".", "",
           "`loso_abs_p68`: mean over (fitting set, other set) of the 68 % point of |x| on the other set. "
           "`loso_abs_med`: the same for |median x|; `loso_worst_abs_med`: its largest value. "
           "`insample_abs_p68`: mean over the fitting sets of the 68 % point of |x| on the fitting set itself.", ""]
    for gname in ("one constant", "linearised flow only", "uses the twist", "uses the horizon", "uses the twist and the horizon"):
        g = R[R.group == gname].sort_values("loso_abs_p68")
        md += [f"**{gname}: the 10 best of {len(g)} by leave-one-set-out error**", "", L.to_md(g[show].head(10).round(3), index=False), ""]
        out[f"best_{gname}"] = g.head(10).to_dict("records")
    # distribution: how good is the best in-sample form on transfer?
    g = R[R.n_terms > 0]
    md += ["**In-sample fit against transfer, all fitted products**", "",
           f"Rank correlation between `insample_abs_p68` and `loso_abs_p68` over the {len(g)} forms: "
           f"{L.spearman(g.insample_abs_p68, g.loso_abs_p68):+.2f}. Forms with `loso_abs_p68` below that of rho_S2 at c = 1 "
           f"({refs[0]['loso_abs_p68']:.3f}): {(g.loso_abs_p68 < refs[0]['loso_abs_p68']).sum()} of {len(g)}; below that of "
           f"the SELF rule ({refs[1]['loso_abs_p68']:.3f}): {(g.loso_abs_p68 < refs[1]['loso_abs_p68']).sum()}.", "",
           "The 10 forms with the best in-sample fit and what they do on transfer:", "",
           L.to_md(g.sort_values("insample_abs_p68")[show].head(10).round(3), index=False), ""]
    for gname in ("linearised flow only", "uses the twist"):
        gg = R[(R.group == gname) & (R.n_terms > 0)]
        md += [f"{gname}: smallest `loso_abs_p68` {gg.loso_abs_p68.min():.3f}, median {gg.loso_abs_p68.median():.3f}; "
               f"smallest `loso_worst_abs_med` {gg.loso_worst_abs_med.min():.3f}.", ""]
    out["n_forms"] = n_forms

    # (c) min and harmonic mean of two radii with constants fitted on the fitting set
    base = {"rhoS2": X.rhoS2.to_numpy(), "rself": X.rself.to_numpy(), "rtw": X.rtw.to_numpy(), "rkap": X.rkap.to_numpy(),
            "rS3": L.to_radius(d.S3, d.U, d.kap), "rline2": L.to_radius(d.line2_action_hat.abs(), d.U, d.kap),
            "rL": d.L.to_numpy() ** -1.68}
    crecs = []
    for (na, ra), (nb, rb) in itertools.combinations(base.items(), 2):
        for op in ("min", "harmonic"):
            cells = []
            for fs in FITS:
                m = masks_fit[fs]
                ca = 10 ** np.median(y[m] - np.log10(ra[m]))
                cb = 10 ** np.median(y[m] - np.log10(rb[m]))
                # constants fitted one after the other so that the combination has median x = 0 on the fitting set
                comb = np.minimum(ca * ra, cb * rb) if op == "min" else 1.0 / np.sqrt(1 / (ca * ra) ** 2 + 1 / (cb * rb) ** 2)
                cc = 10 ** np.median(y[m] - np.log10(comb[m]))
                pred = cc * comb
                sc = L.score(d, pred, n_boot=0)
                for s in L.SCORE_SETS:
                    cells.append({"fit": fs, "score": s, "med": sc[s]["med"], "abs_p68": sc[s]["abs_p68"],
                                  "near_acc": sc[s]["near_acc"], "spearman": sc[s]["spearman"]})
            C = pd.DataFrame(cells)
            off = C[(C.fit != C.score) & C.score.isin(FITS)]
            on = C[C.fit == C.score]
            crecs.append({"form": f"{op}(c1 {na}, c2 {nb})", "loso_abs_p68": off.abs_p68.mean(),
                          "loso_abs_med": off.med.abs().mean(), "loso_worst_abs_med": off.med.abs().max(),
                          "loso_near": off.near_acc.mean(), "loso_spearman": off.spearman.mean(),
                          "insample_abs_p68": on.abs_p68.mean()})
    CR = pd.DataFrame(crecs).sort_values("loso_abs_p68")
    md += ["## Min and harmonic mean of two radii (three fitted constants each)", "",
           "`rS3` = sqrt(S3 U / (2 pi kappa)), `rline2` = the same with the action of the second resonance line, "
           "`rL` = L^-1.68. harmonic: (r1^-2 + r2^-2)^(-1/2).", "", L.to_md(CR.head(12).round(3), index=False), ""]
    out["combos"] = CR.head(12).to_dict("records")
    out["seconds"] = time.time() - t0
    L.write_json(L.OUT / "power_forms.json", out)
    (L.OUT / "power_forms.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    print("seconds", round(time.time() - t0, 1))


if __name__ == "__main__":
    main()
