"""Experiment 105, step 2: the two references, and the twist reach S2 with its rules changed one
at a time and in a grid.  DEVELOPMENT PHASE, EXPLORATORY.

    nice -n 5 .env/bin/python experiments/105_refine_empirical/e02_s2_variants.py [--boot 1000]

Reads results/104_dev_master/dev_orbits.parquet.  Writes results/105_refine_empirical/
s2_variants.md, s2_variants.csv, s2_grid.csv, s2_variants.json.
"""
from __future__ import annotations

import argparse
import itertools
import math
import time

import numpy as np
import pandas as pd

import lib105 as L
import forms105 as F


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--boot", type=int, default=1000)
    a = ap.parse_args()
    t0 = time.time()
    L.OUT.mkdir(parents=True, exist_ok=True)
    d = L.load_orbits()
    P = F.Pairs(d, 6)
    t = P.t
    md = ["# Experiment 105, step 2: references and variants of the twist reach (DEVELOPMENT, exploratory)", ""]
    out = {}

    # ---- checks ---------------------------------------------------------------------------
    r4 = P.radius()
    chk = {"rho_S2_recomputed_vs_stored_max_rel_diff": float(np.nanmax(np.abs(r4 / d.rho_S2 - 1))),
           "orbits": int(len(d)), "per_set": d["set"].value_counts().to_dict(),
           "inside_ladder_v2": {s: int(((d["set"] == s) & (d.code == 0)).sum()) for s in d["set"].unique()}}
    x = np.log10(d.rho50 / d.rho_S2)
    chk["median_ratio_rho50_over_rho_S2_inside"] = {s: float(10 ** np.median(x[(d["set"] == s) & (d.code == 0)]))
                                                    for s in ("opened", "R4", "pilot2", "R3", "R2b")}
    out["checks"] = chk
    md += ["## Checks", "", "```", pd.Series(chk).to_string(), "```", ""]

    # ---- A. references ----------------------------------------------------------------------
    recs = []

    def add(name, pred, boot=a.boot, **extra):
        r = L.flat(name, L.score(d, pred, n_boot=boot), extra or None)
        recs.append(r)
        return r

    add("REF rho_S2 (stored; cap 4, sign rule, any mode, kappa_exact)", d.rho_S2.to_numpy())
    add("REF a*L^b, a = 10^-1.8484, b = -1.68 (frozen from the opened family, experiment 101)", L.ref_L(d))

    # ---- B. one change at a time -------------------------------------------------------------
    for k in (1, 2, 3, 5, 6):
        add(f"order cap {k}", P.radius(kmax=k))
    add("sign rule off", P.radius(sign=False))
    add("mode rule: kappa of the action mode", P.radius(kappa="mode"))
    add("mode rule: mean-neighbour ray", P.ray_radius())
    add("mode rule: only resonances of one mode (k1 k2 = 0)", P.radius(mask=~t.both))
    add("mode rule SELF: only pairs (k, j) with k_j != 0", P.radius(mask=t.self))
    add("mode rule: self and one mode (k = n e_j, action in j)", P.radius(mask=t.self & ~t.both))
    add("only the lowest-order vector of each line (no effect expected)", P.radius(mask=t.prim))
    for b in (1, 3, 10, 30):
        add(f"horizon: drop resonances with |d_k| N < {b}", P.radius(beats_min=b))
    for b in (3, 10, 30):
        add(f"horizon: |d_k| -> |d_k| + {b}/N", P.radius(beats_floor=b))
    for b in (0.01, 0.03, 0.1):
        add(f"detuning: drop resonances with |d_k| < {b}", P.radius(d_min=b))
    for b in (0.01, 0.03, 0.1):
        add(f"detuning: |d_k| -> |d_k| + {b}", P.radius(d_floor=b))
    for p in (0.75, 0.5):
        add(f"detuning: |d_k| -> |d_k|^{p}", P.radius(d_power=p))
    # second line, geometric mean
    add("second resonance line: sqrt(line2 U / (2 pi kappa))", L.to_radius(d.line2_action_hat.abs(), d.U, d.kap))
    add("geometric mean of the first two lines", L.to_radius(np.sqrt(d.line1_action_hat.abs() * d.line2_action_hat.abs()), d.U, d.kap))
    add("normal-form radius S3: sqrt(S3 U / (2 pi kappa))", L.to_radius(d.S3, d.U, d.kap))
    add("S4 = min(S2, S3)", L.to_radius(np.minimum(d.S2, d.S3), d.U, d.kap))
    # combinations around the self rule
    add("SELF + order cap 3", P.radius(mask=t.self, kmax=3))
    add("SELF + order cap 5", P.radius(mask=t.self, kmax=5))
    add("SELF + sign rule off", P.radius(mask=t.self, sign=False))
    add("SELF + kappa of the action mode", P.radius(mask=t.self, kappa="mode"))
    for b in (3, 10, 30):
        add(f"SELF + drop |d_k| N < {b}", P.radius(mask=t.self, beats_min=b))
    for b in (3, 10, 30):
        add(f"SELF + |d_k| + {b}/N", P.radius(mask=t.self, beats_floor=b))
    add("min(self-and-one-mode, mean-neighbour ray)", np.fmin(P.radius(mask=t.self & ~t.both), P.ray_radius()))
    # ceiling: the measured radius itself as predictor
    add("CEILING: the measured radius itself as the prediction", d.rho50.to_numpy())
    pd.DataFrame(recs).to_csv(L.OUT / "s2_variants.csv", index=False)
    md += ["## A, B. References and one change at a time", "",
           "x = log10(measured rho_50 / predicted radius), label v2, final horizon. Spearman with a 95 % bootstrap "
           f"interval over orbits ({a.boot} replicates). Near accuracy: (orbit, rung) pairs within half a decade of the "
           "measured radius. Transfer columns over opened, R4, pilot2, R3, R2b_t20.", "", L.score_table(recs), "",
           "Compact:", "", L.short_table(recs), ""]
    out["variants"] = recs

    # ---- C. which pair types the measured radii contradict -----------------------------------
    tt = t[t.adm & t.prim & (t.order <= 6)].copy()
    for c in ("set", "rho50", "code", "turns"):
        tt[c] = d[c].to_numpy()[tt.row.to_numpy()]
    tt["r"] = np.sqrt(tt.I.abs() / (F.TWO_PI * tt.kappa_exact))
    tt["x"] = np.log10(tt.rho50 / tt.r)
    tt = tt[tt.code >= 0]
    tt["type"] = np.where(tt.both, "both modes", np.where(tt.self, "one mode, own action", "one mode, other mode's action"))
    tt["bb"] = pd.cut(tt.beats, [0, 1, 3, 10, 30, 100, 300, 1e9]).astype(str)

    def summ(g):
        return pd.Series({"pairs": len(g), "share x > 0.3": (g.x > 0.3).mean(), "share x > 0.5": (g.x > 0.5).mean(),
                          "90 % point of x": g.x.quantile(0.9), "max x": g.x.max()})
    md += ["## C. Pairs (k, j) that the measured radii contradict", "",
           "For every admissible pair (lowest-order vector of its line), r_kj = sqrt(|I_kj| / (2 pi kappa_exact)) and "
           "x = log10(measured rho_50 / r_kj). A pair that really limits the regular region has x at most about 0; a "
           "pair with x > 0.3 is passed by a factor 2 with half of the neighbours still regular. Orbits with a radius "
           "below the ladder are left out.", ""]
    ctab = {}
    for s in ("opened", "R4", "pilot2", "R3", "R2b"):
        g = tt[(tt.set == s) & (tt.order <= 4)]
        tab = g.groupby(["order", "type"]).apply(summ).round(2)
        ctab[s] = tab.reset_index().to_dict("records")
        md += [f"**{s}, orders 1 to 4, by order and type**", "", L.to_md(tab), ""]
    g = tt[tt.order <= 4]
    tab = g.groupby(["set", "bb"]).apply(summ).round(2)
    md += ["**By the number of beats |d_k| N of the resonance within the horizon (orders 1 to 4)**", "", L.to_md(tab), ""]
    out["pair_types"] = ctab

    # the pair that gives S2: x against beats
    r_all, pr = P.radius(return_pair=True)
    dd = d.copy()
    dd["x"] = np.log10(dd.rho50 / dd.rho_S2)
    dd["beats"] = pr.beats.to_numpy()
    dd["type"] = np.where(pr.both, "both modes", np.where(pr.self, "one mode, own action", "one mode, other mode's action"))
    dd["bb"] = pd.cut(dd.beats, [0, 1, 3, 10, 30, 100, 300, 1e9]).astype(str)
    ins = dd.code == 0
    tab = dd[ins].groupby(["set", "bb"]).x.agg(["size", "median"]).round(2)
    md += ["**The pair that gives S2: median x by beats (orbits inside the ladder)**", "", L.to_md(tab), ""]
    tab = dd[ins].groupby(["set", "type"]).x.agg(["size", "median", lambda v: (v > 0.3).mean()]).round(2)
    tab.columns = ["orbits", "median x", "share x > 0.3"]
    md += ["**The pair that gives S2: by type**", "", L.to_md(tab), ""]

    # ---- E. horizon evidence ------------------------------------------------------------------
    dd["hx"] = np.log10(dd.rho50_half / dd.rho50)
    both_in = (dd.code == 0) & (dd.code_half == 0)
    tab = dd[both_in].groupby("set").hx.agg(["size", "median", "mean", lambda v: (v > 0.05).mean(), lambda v: (v < -0.05).mean()]).round(3)
    tab.columns = ["orbits", "median", "mean", "share > +0.05", "share < -0.05"]
    md += ["## E. Does the measured radius still move with the horizon?", "",
           "log10(rho_50 at the half horizon / rho_50 at the final horizon), label v2, orbits inside the ladder at both.", "",
           L.to_md(tab), ""]
    out["half_horizon"] = tab.reset_index().to_dict("records")
    a2 = dd[dd.set == "R2"][["orbit_id", "n_final", "rho50", "code", "x"]]
    b2 = dd[dd.set == "R2b"][["orbit_id", "n_final", "rho50", "code", "x", "turns"]]
    m = a2.merge(b2, on="orbit_id", suffixes=("_R2", "_R2b"))
    m = m[(m.code_R2 == 0) & (m.code_R2b == 0) & (m.n_final_R2 < m.n_final_R2b)].drop_duplicates("orbit_id")
    m["dx"] = np.log10(m.rho50_R2 / m.rho50_R2b)
    out["R2_vs_R2b"] = {"orbits": int(len(m)), "median_log10_rho50_R2_over_R2b": float(m.dx.median()),
                        "mean": float(m.dx.mean()), "share_above_0.05": float((m.dx > 0.05).mean()),
                        "max": float(m.dx.max())}
    md += [f"The same orbit in R2 (shorter horizon) and R2b (longer): {len(m)} orbits inside both ladders; "
           f"log10(rho_50 in R2 / rho_50 in R2b) median {m.dx.median():+.3f}, mean {m.dx.mean():+.3f}, "
           f"above +0.05 for {(m.dx > 0.05).mean():.2f} of them, largest {m.dx.max():+.2f}.", ""]

    # ---- F. twist-only radii: one constant per set and per class of Krein signs -----------------
    tau = np.stack([d.tau_hat_11, d.tau_hat_12, d.tau_hat_12, d.tau_hat_22], axis=1).reshape(-1, 2, 2)
    ev = np.linalg.eigvalsh(tau)
    U, kap = d.U.to_numpy(), d.kap.to_numpy()
    tw = {"largest entry of |tau_hat| (rho_tw)": np.abs(tau).max(axis=(1, 2)),
          "largest eigenvalue modulus of tau_hat": np.abs(ev).max(axis=1),
          "Frobenius norm of tau_hat": np.sqrt((tau ** 2).sum(axis=(1, 2)))}
    same = (d.sigma_1 == d.sigma_2).to_numpy()
    insd = (d.code == 0).to_numpy()
    frows = []
    for n, v in tw.items():
        r = np.sqrt(U / (F.TWO_PI * kap * v))
        row = {"norm": n}
        for sname in ("opened", "R4", "pilot2", "R3", "R2b_t20", "R2b"):
            ms = L.set_mask(d, sname) & insd
            for lab, mm in (("equal signs", ms & same), ("opposite signs", ms & ~same)):
                if mm.sum() >= 5:
                    xx = np.log10(d.rho50.to_numpy()[mm] / r[mm])
                    row[f"{sname}, {lab}: n / median c / half-width (dex)"] = (
                        f"{int(mm.sum())} / {10 ** np.median(xx):.3f} / {(np.percentile(xx, 84) - np.percentile(xx, 16)) / 2:.2f}")
            row[f"{sname}: Spearman"] = round(L.spearman(r[L.set_mask(d, sname)], d.rho50.to_numpy()[L.set_mask(d, sname)]), 2)
        frows.append(row)
    md += ["## F. Twist-only radii", "",
           "r = sqrt(U / (2 pi kappa_exact ||tau_hat||)): the distance at which the twist, applied to the mean action of "
           "a displacement, shifts an angle by one turn. No resonance and no stability angle enters. `median c` is the "
           "median of measured rho_50 / r, i.e. the constant a rule c r would need in that set; orbits are split by "
           "whether their two Krein signs are equal.", "", L.to_md(pd.DataFrame(frows), index=False), ""]
    out["twist_only"] = frows

    # ---- D. grid and leave-one-set-out choice of the variant -----------------------------------
    masks = {"any": None, "self": t.self, "one-mode": ~t.both, "self & one-mode": t.self & ~t.both}
    hz = [("none", 0)] + [("drop", b) for b in (3, 10, 30)] + [("floor", b) for b in (3, 10, 30)]
    grid = []
    preds = {}
    for cap, sign, mk, kap, (hk, hv) in itertools.product((3, 4, 5), (True, False), masks, ("total", "mode"), hz):
        kw = dict(kmax=cap, sign=sign, mask=masks[mk], kappa=kap)
        if hk == "drop":
            kw["beats_min"] = hv
        if hk == "floor":
            kw["beats_floor"] = hv
        name = f"cap {cap} | sign {'on' if sign else 'off'} | pairs {mk} | kappa {kap} | horizon {hk} {hv if hv else ''}".strip()
        pred = P.radius(**kw)
        preds[name] = pred
        r = L.flat(name, L.score(d, pred, n_boot=0), dict(cap=cap, sign=sign, pairs=mk, kappa=kap, horizon=hk, B=hv))
        grid.append(r)
    G = pd.DataFrame(grid)
    G["undef"] = sum(G[f"{s}:n_undef"] for s in L.TRANSFER_SETS)
    G["mean_spearman"] = np.mean([G[f"{s}:spearman"] for s in L.TRANSFER_SETS], axis=0)
    G["mean_near"] = np.mean([G[f"{s}:near_acc"] for s in L.TRANSFER_SETS], axis=0)
    G.to_csv(L.OUT / "s2_grid.csv", index=False)
    ok = G[G.undef == 0]
    cols = ["candidate"] + [f"{s}:med" for s in L.SCORE_SETS] + ["transfer:sd_med", "transfer:pooled_p68",
                                                               "transfer:pooled_abs_p68", "mean_spearman", "mean_near"]
    md += ["## D. Grid of rule combinations", "",
           f"{len(G)} combinations (order cap 3/4/5, sign rule on/off, four pair rules, two kappa rules, seven horizon "
           f"rules); {len(ok)} leave no orbit of the transfer sets undefined. The 15 with the smallest pooled 68 % point "
           "of |x| (no bootstrap; chosen on all sets at once, so in-sample):", "",
           L.to_md(ok.sort_values("transfer:pooled_abs_p68")[cols].head(15).round(3), index=False), "",
           "Marginal means over the grid (combinations with no undefined orbit):", ""]
    for fac in ("cap", "sign", "pairs", "kappa", "horizon"):
        tab = ok.groupby(fac)[["transfer:sd_med", "transfer:pooled_p68", "transfer:pooled_abs_p68", "mean_spearman", "mean_near"]].mean().round(3)
        md += [L.to_md(tab), ""]
    # leave-one-set-out choice: the variant with the smallest abs_p68 on the fitting set
    md += ["**Leave-one-set-out choice of the combination.** For each fitting set, the combination with the smallest "
           "68 % point of |x| on that set alone (ties: higher near accuracy), then its scores on the other sets.", ""]
    rows = []
    for fs in L.FIT_SETS:
        okf = ok[ok[f"{fs}:n_undef"] == 0]
        best = okf.sort_values([f"{fs}:abs_p68", f"{fs}:near_acc"], ascending=[True, False]).iloc[0]
        row = {"fitted on": fs, "chosen": best["candidate"]}
        for s in L.SCORE_SETS:
            row[f"{s}: med / abs68 / near"] = f"{best[f'{s}:med']:+.2f} / {best[f'{s}:abs_p68']:.2f} / {best[f'{s}:near_acc']:.2f}"
        row["sd of medians"] = round(best["transfer:sd_med"], 3)
        row["pooled abs68"] = round(best["transfer:pooled_abs_p68"], 3)
        rows.append(row)
    md += [L.to_md(pd.DataFrame(rows), index=False), ""]
    out["loso_choice"] = rows

    out["seconds"] = time.time() - t0
    L.write_json(L.OUT / "s2_variants.json", out)
    (L.OUT / "s2_variants.md").write_text("\n".join(md) + "\n")
    print("\n".join(md[:8]))
    print(L.short_table(recs))
    print(pd.DataFrame(rows).to_string())
    print("seconds", round(time.time() - t0, 1))


if __name__ == "__main__":
    main()
