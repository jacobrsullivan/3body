"""Experiment 105, step 6: the final table.  Every reported candidate under the one scoring
function, with bootstrap intervals, paired differences to the reference rho_S2, numbers tuned on
the opened family only, and the orbits where the recommended candidate is worst.
DEVELOPMENT PHASE, EXPLORATORY.

    nice -n 5 .env/bin/python experiments/105_refine_empirical/e06_final.py [--boot 1000] [--pairs 1000]

Reads results/104_dev_master/dev_orbits.parquet (and results/105_refine_empirical/limits.json
for the ceiling rows, if present).  Writes results/105_refine_empirical/final.md, final.json,
final_table.csv, final_orbits.csv, worst_orbits.csv.
"""
from __future__ import annotations

import argparse
import json
import math
import time

import numpy as np
import pandas as pd

import lib105 as L
import forms105 as F
import candidate as C

B_GRID = (0, 1, 2, 3, 5, 7, 10, 15, 20, 30, 50, 70, 100)
D0_GRID = (0, 0.002, 0.005, 0.01, 0.015, 0.02, 0.03, 0.05, 0.07, 0.1)
C_GRID = tuple(np.round(10.0 ** np.arange(-1.0, 0.001, 0.05), 6))


def floor_radius(P, d0=0.0, B=0.0, min_order=1, mask=None):
    """SELF-type radius with |d_k| -> |d_k| + d0 + B / N for resonances of order >= min_order."""
    t = P.t
    m = (t.order.to_numpy() <= 4) & (t.tauk.to_numpy() != 0) & t.adm.to_numpy()
    if mask is not None:
        m &= np.asarray(mask)
    fl = np.where(t.order.to_numpy() >= min_order, d0 + B / t.n_final.to_numpy(), 0.0)
    r2 = (t.d.abs().to_numpy() + fl) / np.abs(t.tauk.to_numpy()) / (F.TWO_PI * t.kappa_exact.to_numpy())
    r2 = np.where(m, r2, np.inf)
    mn = pd.Series(r2).groupby(t.row.to_numpy()).min()
    out = np.full(P.n, np.nan)
    v = mn.to_numpy()
    out[mn.index.to_numpy()] = np.where(np.isfinite(v), np.sqrt(v), np.nan)
    return out


def opened_abs68(d, pred):
    return L.score(d, pred, n_boot=0, sets=("opened",))["opened"]["abs_p68"]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--boot", type=int, default=1000)
    ap.add_argument("--pairs", type=int, default=1000)
    a = ap.parse_args()
    t0 = time.time()
    d = L.load_orbits()
    P = F.Pairs(d, 6)
    t = P.t
    X, _ = F.features(d)
    md = ["# Experiment 105, step 6: final table (DEVELOPMENT, exploratory)", ""]
    out = {}

    # the recommended candidate through the pipeline function (one orbit at a time)
    res = [C.twist_reach_self((r.omega_1, r.omega_2), (r.sigma_1, r.sigma_2), [[r.tau_11, r.tau_12], [r.tau_21, r.tau_22]],
                              r.U, r.kappa_exact) for r in d.itertuples()]
    rself = np.array([o["radius"] for o in res])
    assert np.nanmax(np.abs(rself / P.radius(mask=t.self) - 1)) < 1e-12
    rtw = X.rtw.to_numpy()
    rline2 = L.to_radius(d.line2_action_hat.abs(), d.U, d.kap)
    opened = L.set_mask(d, "opened")
    ins = (d.code == 0).to_numpy()
    y = np.log10(d.rho50.to_numpy())

    # ---- numbers tuned on the opened family only -------------------------------------------
    tuned = {}
    same = (d.sigma_1 == d.sigma_2).to_numpy()
    tuned["c_tw_all_opened"] = float(10 ** np.median((y - np.log10(rtw))[opened & ins]))
    tuned["c_tw_opened_equal_signs"] = float(10 ** np.median((y - np.log10(rtw))[opened & ins & same]))
    tuned["n_opened_equal_signs_inside"] = int((opened & ins & same).sum())
    tuned["c_tw_by_set_equal_signs"] = {s: float(10 ** np.median((y - np.log10(rtw))[L.set_mask(d, s) & ins & same]))
                                        for s in ("opened", "R4", "pilot2", "R3", "R2b_t20")}
    tuned["c_tw_by_set_opposite_signs"] = {s: (float(10 ** np.median((y - np.log10(rtw))[L.set_mask(d, s) & ins & ~same]))
                                               if (L.set_mask(d, s) & ins & ~same).sum() else None)
                                           for s in ("opened", "R2b_t20")}
    sc_c = [(c, opened_abs68(d, np.fmin(rself, c * rtw))) for c in C_GRID]
    tuned["c_tw_cap_scan_opened_abs68"] = [[float(c), float(v)] for c, v in sc_c]
    best = min(v for _, v in sc_c)
    tuned["c_tw_cap_argmin_opened"] = float(max(c for c, v in sc_c if v <= best + 1e-12))   # ties: the least active cap
    sc_b = [(b, opened_abs68(d, floor_radius(P, B=b, mask=t.self))) for b in B_GRID]
    tuned["B_scan_opened_abs68"] = [[float(b), float(v)] for b, v in sc_b]
    tuned["B_opened"] = float(min(sc_b, key=lambda bv: (bv[1], bv[0]))[0])
    sc_d = [(v0, opened_abs68(d, floor_radius(P, d0=v0, min_order=3, mask=t.self))) for v0 in D0_GRID]
    tuned["d0_scan_opened_abs68"] = [[float(b), float(v)] for b, v in sc_d]
    tuned["d0_opened"] = float(min(sc_d, key=lambda bv: (bv[1], bv[0]))[0])
    c_all = tuned["c_tw_all_opened"]
    c_eq = tuned["c_tw_opened_equal_signs"]
    # fitted product of powers and the pysr expression, both fitted on the opened family
    lX = np.log10(X.assign(rself=rself))
    names = ["L", "teig", "rself"]
    coef = F.fit_power(lX.loc[opened & ins, names].to_numpy(), y[opened & ins])
    tuned["power_form_L_teig_rself_coef"] = [float(v) for v in coef]
    pred_power = F.predict_power(coef, lX[names].to_numpy())
    pred_pysr = 10.0 ** np.maximum(lX.rself, np.minimum(-2.1073446, lX.rtw + 0.5543696 * np.maximum(lX.dS2, -2.6908503)))
    out["tuned_on_opened"] = tuned

    cands = [
        ("REF1 rho_S2 (c = 1, kappa_exact; no tuned number)", d.rho_S2.to_numpy(), 0),
        (f"REF2 a L^b, a = {L.L_REF_A:.4f}, b = {L.L_REF_B} (experiment 101, opened family)", L.ref_L(d), 2),
        ("E1 rho_self: S2 with the SELF mode rule (RECOMMENDED; no tuned number)", rself, 0),
        ("E3 rho_line2: second resonance line of S2 (no tuned number)", rline2, 0),
        (f"E2 min(rho_self, c rho_tw), c = {c_eq:.3f} (median over opened orbits with equal Krein signs)", np.fmin(rself, c_eq * rtw), 1),
        (f"E4 min(rho_line2, c rho_tw), c = {c_eq:.3f}", np.fmin(rline2, c_eq * rtw), 1),
        (f"E5 twist only: c rho_tw, c = {c_all:.3f} (median over all opened orbits)", c_all * rtw, 1),
        (f"E5b twist only: c rho_tw, c = {c_eq:.3f} (opened orbits with equal Krein signs)", c_eq * rtw, 1),
        (f"E6 rho_self with |d_k| + B/N, B = {tuned['B_opened']:g} (opened family)", floor_radius(P, B=tuned["B_opened"], mask=t.self), 1),
        (f"E7 rho_self with |d_k| + d0 for orders 3 and 4, d0 = {tuned['d0_opened']:g} (opened family)",
         floor_radius(P, d0=tuned["d0_opened"], min_order=3, mask=t.self), 1),
        ("E8 fitted product a L^b1 teig^b2 rho_self^b3 (least squares on the opened family; 4 numbers)", pred_power, 4),
        ("E9 pysr, fitted on the opened family, complexity 11 (4 numbers)", pred_pysr, 4),
    ]
    recs = []
    for name, pred, ntuned in cands:
        recs.append(L.flat(name, L.score(d, pred, n_boot=a.boot), {"tuned_numbers": ntuned}))
    Rt = pd.DataFrame(recs)
    Rt.to_csv(L.OUT / "final_table.csv", index=False)
    md += ["## 1. Numbers tuned on the opened family only", "", "```", json.dumps(tuned, indent=1), "```", "",
           "## 2. Every candidate under the one scoring function", "",
           "x = log10(measured rho_50 / predicted radius), label v2 (candidate c of experiment 100), final horizon. "
           f"Spearman over all orbits of the set (coded value for a censored radius), 95 % bootstrap over orbits "
           f"({a.boot} replicates, seed {L.SEED}). Near accuracy: (orbit, rung) pairs within half a decade of the measured "
           "radius, rule 'regular at rho when rho <= predicted radius'. Transfer columns over opened, R4, pilot2, R3, "
           "R2b_t20 (R2b restricted to omega_1 N >= 20).", "", L.score_table(recs), "", "Compact:", "", L.short_table(recs), ""]
    extra = Rt[["candidate", "tuned_numbers"] + [f"{s}:abs_p68" for s in L.SCORE_SETS] + [f"{s}:within_f2" for s in L.SCORE_SETS]]
    md += ["68 % point of |x| and share within a factor 2 (c = 1, no common factor removed), per set:", "", L.to_md(extra.round(3), index=False), ""]
    out["table"] = recs

    # ---- paired bootstrap: differences to REF1 ------------------------------------------------
    rng = np.random.default_rng([L.SEED, 6])
    strata = d["set"].astype(str) + "|" + np.where(d["set"] == "opened", d["stratum_sampling"].astype(str), "")
    groups = [np.flatnonzero((strata == s).to_numpy()) for s in strata.unique()]
    keep = np.flatnonzero(d["set"].isin(["opened", "R4", "pilot2", "R3", "R2b"]).to_numpy())
    groups = [g for g in groups if g[0] in set(keep)]
    metrics = [(s, k) for s in L.SCORE_SETS for k in ("near_acc", "abs_p68", "spearman", "med")] + \
              [("transfer", "sd_med"), ("transfer", "pooled_abs_p68"), ("transfer", "pooled_p68")]
    vals = np.full((a.pairs, len(cands), len(metrics)), np.nan)
    for b in range(a.pairs):
        idx = np.concatenate([rng.choice(g, size=len(g), replace=True) for g in groups])
        db = d.iloc[idx].reset_index(drop=True)
        for ci, (name, pred, _) in enumerate(cands):
            sc = L.score(db, pred[idx], n_boot=0)
            vals[b, ci] = [sc[s].get(k, np.nan) for s, k in metrics]
    point = np.array([[L.score(d, pred, n_boot=0)[s].get(k, np.nan) for s, k in metrics] for _, pred, _ in cands])
    diff_rows = []
    for ci, (name, pred, _) in enumerate(cands):
        if ci == 0:
            continue
        r = {"candidate minus REF1": name.split(":")[0].split(" (")[0][:60]}
        for mi, (s, k) in enumerate(metrics):
            if k == "med":
                continue
            dv = vals[:, ci, mi] - vals[:, 0, mi]
            dv = dv[np.isfinite(dv)]
            lo, hi = np.percentile(dv, [2.5, 97.5])
            r[f"{s}:{k}"] = f"{point[ci, mi] - point[0, mi]:+.3f} [{lo:+.3f}, {hi:+.3f}]"
        diff_rows.append(r)
    Dm = pd.DataFrame(diff_rows)
    md += ["## 3. Paired differences to the reference rho_S2", "",
           f"Candidate minus REF1 on the same bootstrap resamples of orbits ({a.pairs} replicates, orbits resampled inside "
           f"each set, and inside the sampling strata of the opened family; seed [{L.SEED}, 6]; tuned numbers held "
           "fixed). For near accuracy and Spearman a positive difference favours the candidate; for abs_p68, sd_med and "
           "the pooled columns a negative one does. The intervals treat orbits as independent, which they are not.", ""]
    for block, cols in (("near accuracy", [f"{s}:near_acc" for s in L.SCORE_SETS]),
                        ("68 % point of |x|", [f"{s}:abs_p68" for s in L.SCORE_SETS]),
                        ("Spearman", [f"{s}:spearman" for s in L.SCORE_SETS]),
                        ("transfer", ["transfer:sd_med", "transfer:pooled_abs_p68", "transfer:pooled_p68"])):
        md += [f"**{block}**", "", L.to_md(Dm[["candidate minus REF1"] + cols], index=False), ""]
    out["paired_differences"] = diff_rows
    # intervals of the transfer scores themselves
    tr = []
    for ci, (name, pred, _) in enumerate(cands):
        r = {"candidate": name.split(":")[0].split(" (")[0][:60]}
        for mi, (s, k) in enumerate(metrics):
            if s == "transfer":
                lo, hi = np.nanpercentile(vals[:, ci, mi], [2.5, 97.5])
                r[k] = f"{point[ci, mi]:.3f} [{lo:.3f}, {hi:.3f}]"
        tr.append(r)
    md += ["**Transfer scores with their own bootstrap intervals**", "", L.to_md(pd.DataFrame(tr), index=False), ""]
    out["transfer_intervals"] = tr

    # ---- censored sets: pilot1 (all radii above its ladder) and the censored orbits elsewhere ----
    rows = []
    for name, pred, _ in cands[:6]:
        r = {"candidate": name.split(":")[0].split(" (")[0][:60]}
        m = (d["set"] == "pilot1").to_numpy()
        r["pilot1: predicted radius >= 0.01 (largest rung; all 31 measured radii lie above it)"] = f"{int((pred[m] >= 0.01).sum())} of {int(m.sum())}"
        r["pilot1: smallest prediction"] = float(np.nanmin(pred[m]))
        for s in ("opened", "R2b", "pilot2"):
            ms = (d["set"] == s).to_numpy()
            lo = ms & (d.code.to_numpy() == -1)
            hi = ms & (d.code.to_numpy() == 1)
            r[f"{s}: below the ladder, prediction below the smallest rung"] = f"{int((pred[lo] < d.ladder_min.to_numpy()[lo]).sum())} of {int(lo.sum())}"
            if hi.sum():
                r[f"{s}: above the ladder, prediction above the largest rung"] = f"{int((pred[hi] > d.ladder_max.to_numpy()[hi]).sum())} of {int(hi.sum())}"
        rows.append(r)
    md += ["## 4. Orbits whose measured radius lies outside the ladder", "", L.to_md(pd.DataFrame(rows), index=False), ""]
    out["censored"] = rows

    # ---- the recommended candidate: where it differs from rho_S2, and its worst orbits ----------
    dd = d[["set", "orbit_id", "stratum", "m1", "m2", "omega_1", "omega_2", "sigma_1", "sigma_2", "n_final", "turns", "L",
            "cond_V", "kappa_exact", "tau_eig_ratio_S5", "rho_S2", "rho50", "code"]].copy()
    dd["rho_self"] = rself
    dd["self_k"] = [f"({o['k'][0]},{o['k'][1]})={o['k0']}" for o in res]
    dd["self_mode"] = [o["mode"] for o in res]
    dd["self_order"] = [o["order"] for o in res]
    dd["self_d"] = [o["d"] for o in res]
    dd["self_beats"] = np.abs(dd.self_d) * dd.n_final
    dd["s2_k"] = [f"({int(k1)},{int(k2)})={int(k0)}" for k1, k2, k0 in zip(d.adm1_k1, d.adm1_k2, d.adm1_k0)]
    dd["s2_mode"] = d.adm1_mode.astype(int)
    dd["x_rho_S2"] = np.log10(dd.rho50 / dd.rho_S2)
    dd["x_self"] = np.log10(dd.rho50 / dd.rho_self)
    dd["x_tw"] = np.log10(dd.rho50 / (c_eq * rtw))
    dd["rho_tw_c"] = c_eq * rtw
    dd["rho_line2"] = rline2
    dd["changed"] = np.abs(dd.rho_self / dd.rho_S2 - 1) > 1e-9
    dd.to_csv(L.OUT / "final_orbits.csv", index=False)
    ch = dd[dd.changed & (dd.code == 0)]
    tab = ch.groupby("set").agg(orbits=("x_self", "size"), median_x_rho_S2=("x_rho_S2", "median"), median_x_self=("x_self", "median"),
                                abs_x_smaller_with_self=("x_self", lambda v: int((np.abs(v) < np.abs(ch.loc[v.index, "x_rho_S2"])).sum()))).round(2)
    allch = dd[dd.changed].groupby("set").size().to_dict()
    md += ["## 5. Where the SELF rule changes the prediction", "",
           f"Orbits whose rho_self differs from rho_S2 (all 441 rows): {allch}. Of those with a measured radius inside the ladder:", "",
           L.to_md(tab), "",
           "Pairs that rho_S2 used on the changed orbits (resonance, action mode): " +
           json.dumps(dd[dd.changed].groupby(["set", "s2_k", "s2_mode"]).size().reset_index().values.tolist()), ""]
    out["changed"] = {"counts": allch, "table": tab.reset_index().to_dict("records")}
    w = dd[(dd.code == 0) & dd.set.isin(["opened", "R4", "pilot2", "R3", "R2b"])].copy()
    w["absx"] = w.x_self.abs()
    worst = pd.concat([w[w.set == s].sort_values("absx", ascending=False).head(8) for s in ("opened", "R4", "pilot2", "R3", "R2b")])
    cols = ["set", "orbit_id", "stratum", "omega_1", "omega_2", "sigma_1", "sigma_2", "self_k", "self_mode", "self_d", "self_beats",
            "turns", "L", "cond_V", "rho_self", "rho50", "x_self", "x_rho_S2", "x_tw"]
    worst[cols].to_csv(L.OUT / "worst_orbits.csv", index=False)
    md += ["## 6. The orbits where rho_self is worst (eight per set, by |x|)", "", L.to_md(worst[cols].round(4), index=False), ""]
    # groups of failures: more than a factor 3 off
    off = w[w.absx > math.log10(3)].copy()
    off["direction"] = np.where(off.x_self > 0, "too strict", "too generous")
    off["few beats (|d| N < 20)"] = off.self_beats < 20
    off["both modes"] = [("0," not in k) and (",0)" not in k) for k in off.self_k]
    off["omega_2 within 0.01 of 1/2"] = off.omega_2 > 0.49
    g = off.groupby(["set", "direction"]).agg(orbits=("absx", "size"), few_beats=("few beats (|d| N < 20)", "sum"),
                                              both_modes=("both modes", "sum"), near_half=("omega_2 within 0.01 of 1/2", "sum"),
                                              turns_below_20=("turns", lambda v: int((v < 20).sum())))
    tot = w.groupby("set").size()
    md += ["Orbits off by more than a factor 3 (of the inside-ladder orbits per set: " + json.dumps(tot.to_dict()) + "):", "", L.to_md(g), ""]
    out["off_by_3"] = g.reset_index().to_dict("records")
    out["seconds"] = time.time() - t0
    L.write_json(L.OUT / "final.json", out)
    (L.OUT / "final.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    print("seconds", round(time.time() - t0, 1))


if __name__ == "__main__":
    main()
