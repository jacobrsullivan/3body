"""Experiment 105, step 5: what limits the transfer to R3 and to R2b: the coarse measured radii,
the horizon, the conversion from action to distance, or the size estimate.
DEVELOPMENT PHASE, EXPLORATORY.

    nice -n 5 .env/bin/python experiments/105_refine_empirical/e05_limits.py [--reps 300]

Reads results/104_dev_master/dev_orbits.parquet and dev_neighbours.parquet (stored outcomes of
development orbits only; nothing is integrated).  Writes results/105_refine_empirical/limits.md,
limits.json.
"""
from __future__ import annotations

import argparse
import math
import time

import numpy as np
import pandas as pd

import lib105 as L
import forms105 as F


def rho50_coded(rhos, shares, censor_factor=3.0):
    """Re-implementation of the campaign's reading of rho_50 (m_lib.rho50_coded of experiment 104,
    i.e. rfi.neighbourhood.regular_radius followed by lockbox_lib.rho50_coded)."""
    if shares[0] < 0.5:
        return rhos[0] / censor_factor, -1
    for i in range(len(rhos) - 1):
        a, b = shares[i], shares[i + 1]
        if a >= 0.5 > b:
            w = (a - 0.5) / (a - b)
            return math.exp(math.log(rhos[i]) + w * (math.log(rhos[i + 1]) - math.log(rhos[i]))), 0
    return rhos[-1] * censor_factor, 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=300)
    a = ap.parse_args()
    t0 = time.time()
    d = L.load_orbits()
    nb = pd.read_parquet(L.MASTER / "dev_neighbours.parquet")
    nb = nb[nb.in_share_curve].copy()
    nb["reg"] = nb["regnear_v2_final"].fillna(False).astype(bool)
    key = {(s, o): i for i, (s, o) in enumerate(zip(d["set"], d.orbit_id))}
    nb["row"] = [key.get((s, o), -1) for s, o in zip(nb["set"], nb.orbit_id)]
    nb = nb[nb.row >= 0]
    md = ["# Experiment 105, step 5: what limits the transfer to R3 and R2b (DEVELOPMENT, exploratory)", ""]
    out = {}

    # per orbit: rungs and outcome arrays
    per = {}
    for row, g in nb.groupby("row"):
        rungs = sorted(g.rung.unique())
        per[row] = ([L.RUNGS[r] for r in rungs], [g.reg[g.rung == r].to_numpy() for r in rungs])
    # check: the radius re-read from the neighbour table equals the stored one
    r0 = np.full(len(d), np.nan)
    c0 = np.zeros(len(d), int)
    for row, (rh, arrs) in per.items():
        r0[row], c0[row] = rho50_coded(rh, [x.mean() for x in arrs])
    chk = {"orbits": int(len(per)), "max_rel_diff_rho50_reread": float(np.nanmax(np.abs(r0 / d.rho50.to_numpy() - 1))),
           "codes_that_differ": int((c0 != d.code.to_numpy()).sum())}
    out["check"] = chk
    md += ["## Check", "", f"rho_50 (label v2) read again from the neighbour table equals the stored value for {chk['orbits']} "
           f"orbits: largest relative difference {chk['max_rel_diff_rho50_reread']:.1e}, {chk['codes_that_differ']} codes differ.", ""]

    # ---- 1. coarseness of the measured radius: bootstrap over the neighbours of each rung ------
    rng = np.random.default_rng([L.SEED, 5])
    R = np.full((a.reps, len(d)), np.nan)
    C = np.zeros((a.reps, len(d)), int)
    for row, (rh, arrs) in per.items():
        for b in range(a.reps):
            sh = [x[rng.integers(0, len(x), len(x))].mean() for x in arrs]
            R[b, row], C[b, row] = rho50_coded(rh, sh)
    rows = []
    P = F.Pairs(d, 6)
    rself = P.radius(mask=P.t.self)
    for s in L.SCORE_SETS:
        m = L.set_mask(d, s)
        ins = m & (d.code.to_numpy() == 0)
        lr = np.log10(d.rho50.to_numpy())
        sd_orb = []
        for i in np.flatnonzero(ins):
            ok = C[:, i] == 0
            if ok.sum() > 10:
                sd_orb.append(np.std(np.log10(R[ok, i])))
        spread = (np.percentile(lr[ins], 84) - np.percentile(lr[ins], 16)) / 2
        sp = [L.spearman(R[b, m], d.rho50.to_numpy()[m]) for b in range(a.reps)]
        sp2 = [L.spearman(R[b, m], R[(b + 1) % a.reps, m]) for b in range(a.reps)]
        near, abs68 = [], []
        for b in range(min(a.reps, 100)):
            sc = L.score(d, R[b], n_boot=0, sets=(s,))
            near.append(sc[s]["near_acc"])
            abs68.append(sc[s]["abs_p68"])
        sc_s2 = L.score(d, d.rho_S2.to_numpy(), n_boot=0, sets=(s,))[s]
        sc_self = L.score(d, rself, n_boot=0, sets=(s,))[s]
        rows.append({"set": s, "orbits": int(m.sum()), "inside": int(ins.sum()),
                     "distinct measured values (inside)": int(len(np.unique(np.round(lr[ins], 6)))),
                     "half-width of log10 rho_50 over the set": spread,
                     "median resampling sd of log10 rho_50": float(np.median(sd_orb)) if sd_orb else float("nan"),
                     "sd / half-width": float(np.median(sd_orb) / spread) if sd_orb else float("nan"),
                     "Spearman, re-drawn radius against measured: median": float(np.median(sp)),
                     "2.5 %": float(np.percentile(sp, 2.5)), "97.5 %": float(np.percentile(sp, 97.5)),
                     "Spearman between two re-draws: median": float(np.median(sp2)),
                     "near accuracy of a re-drawn radius: median": float(np.median(near)),
                     "68 % of |x| of a re-drawn radius: median": float(np.median(abs68)),
                     "rho_S2: Spearman": sc_s2["spearman"], "rho_S2: near": sc_s2["near_acc"], "rho_S2: abs68": sc_s2["abs_p68"],
                     "SELF: Spearman": sc_self["spearman"], "SELF: near": sc_self["near_acc"], "SELF: abs68": sc_self["abs_p68"]})
    T = pd.DataFrame(rows)
    out["coarseness"] = rows
    md += ["## 1. How coarse is the measured radius?", "",
           f"The neighbours of every rung are resampled with replacement ({a.reps} times; seed [{L.SEED}, 5]) and rho_50 is "
           "read again. A re-drawn radius is the best any predictor could do: it has the truth's share curve and only the "
           "sampling noise of 16 to 64 neighbours per rung. The resampling understates the noise where a rung has share 0 "
           "or 1 (it cannot move), and it does not include the spacing of the rungs.", "", L.to_md(T.round(3), index=False), ""]

    # ---- 2. the horizon ---------------------------------------------------------------------
    dd = d.copy()
    dd["x_s2"] = np.log10(dd.rho50 / dd.rho_S2)
    dd["x_self"] = np.log10(dd.rho50 / rself)
    dd["hx"] = np.log10(dd.rho50_half / dd.rho50)
    rr, pr = P.radius(mask=P.t.self, return_pair=True)
    dd["beats_self"] = pr.beats.to_numpy()
    dd["tb"] = pd.cut(dd.turns, [0, 4, 20, 100, 1e9], labels=["< 4", "4 to 20", "20 to 100", ">= 100"]).astype(str)
    ins = (dd.code == 0)
    tab = dd[ins & dd.set.isin(["opened", "R4", "pilot2", "R3", "R2b"])].groupby(["set", "tb"]).agg(
        orbits=("x_s2", "size"), median_x_rho_S2=("x_s2", "median"), median_x_SELF=("x_self", "median")).round(2)
    md += ["## 2. The horizon", "", "x by the number of turns of the slower stability angle within the horizon (omega_1 N), "
           "orbits inside the ladder:", "", L.to_md(tab), ""]
    both = ins & (dd.code_half == 0)
    tab2 = dd[both].groupby("set").hx.agg(["size", "median", "mean", lambda v: (v > 0.05).mean()]).round(3)
    tab2.columns = ["orbits", "median", "mean", "share above +0.05"]
    md += ["log10(rho_50 at the half horizon / rho_50 at the final horizon):", "", L.to_md(tab2), ""]
    out["half_horizon"] = tab2.reset_index().to_dict("records")
    # partial: within R3 and within R2b, rank correlation of x with turns and with beats
    rows = []
    for s in ("opened", "R4", "pilot2", "R3", "R2b"):
        g = dd[ins & (dd.set == s)]
        rows.append({"set": s, "Spearman(x_rho_S2, turns)": L.spearman(g.x_s2, g.turns),
                     "Spearman(x_SELF, turns)": L.spearman(g.x_self, g.turns),
                     "Spearman(x_SELF, beats of its resonance)": L.spearman(g.x_self, g.beats_self),
                     "Spearman(half-horizon shift, turns)": L.spearman(g.hx[g.code_half == 0], g.turns[g.code_half == 0])})
    md += [L.to_md(pd.DataFrame(rows).round(2), index=False), ""]
    out["turns"] = rows

    # ---- 3. the conversion from action to distance --------------------------------------------
    nb["tot1"] = nb.I1_hat.abs() + nb.I2_hat.abs()
    nb["totf"] = nb.I1_hat_full.abs() + nb.I2_hat_full.abs()
    nb["kap_first"] = nb.tot1 * d.U.to_numpy()[nb.row.to_numpy()] / (2 * math.pi * nb.rho ** 2) / d.kap.to_numpy()[nb.row.to_numpy()]
    nb["kap_full"] = nb.totf * d.U.to_numpy()[nb.row.to_numpy()] / (2 * math.pi * nb.rho ** 2) / d.kap.to_numpy()[nb.row.to_numpy()]
    g = nb[nb.set.isin(["opened", "R4", "R3", "R2b"])]
    tab3 = g.groupby(["set", "rho"]).agg(runs=("kap_first", "size"),
                                         mean_first_order=("kap_first", "mean"), median_first_order=("kap_first", "median"),
                                         mean_full=("kap_full", "mean"), median_full=("kap_full", "median"),
                                         median_level_shift=("level_shift", "median")).round(3)
    md += ["## 3. The conversion from action to distance", "",
           "Per stored neighbour: total first-order action |I1| + |I2| divided by what the conversion assumes "
           "(2 pi kappa_exact rho^2 / U). `first_order`: the draw before the level-set correction; `full`: the displacement "
           "the run started from. A mean of 1 says the conversion describes the draw. The median is below the mean because "
           "the action of a random direction is skewed (experiment 101: kappa_exact / kappa_q50 about 2.6).", "",
           L.to_md(tab3), ""]
    # rung nearest to each orbit's measured radius
    rows = []
    for s in ("opened", "R4", "pilot2", "R3", "R2b"):
        m = L.set_mask(d, s) & (d.code.to_numpy() == 0)
        vals_f, vals_1 = [], []
        for i in np.flatnonzero(m):
            gi = nb[nb.row == i]
            rung = gi.rho.unique()
            near = rung[np.argmin(np.abs(np.log(rung / d.rho50.to_numpy()[i])))]
            vals_f.append(gi.kap_full[gi.rho == near].mean())
            vals_1.append(gi.kap_first[gi.rho == near].mean())
        rows.append({"set": s, "orbits": int(m.sum()),
                     "kappa of the draw / kappa_exact at the rung nearest the radius, first order: median over orbits": float(np.median(vals_1)),
                     "16 %": float(np.percentile(vals_1, 16)), "84 %": float(np.percentile(vals_1, 84)),
                     "full displacement: median": float(np.median(vals_f)), "16 % ": float(np.percentile(vals_f, 16)),
                     "84 % ": float(np.percentile(vals_f, 84)),
                     "implied shift of x (0.5 log10 of the full median)": float(0.5 * np.log10(np.median(vals_f)))})
    md += ["At the rung nearest to each orbit's measured radius:", "", L.to_md(pd.DataFrame(rows).round(3), index=False), ""]
    out["conversion"] = rows

    # ---- 4. the size estimate -----------------------------------------------------------------
    X, _ = F.features(d)
    cand = {"rho_S2": d.rho_S2.to_numpy(), "SELF": rself, "SELF, drop |d| N < 30": P.radius(mask=P.t.self, beats_min=30),
            "twist only, 0.257 * rtw": 0.257 * X.rtw.to_numpy()}
    rows = []
    for n, p in cand.items():
        sc = L.score(d, p, n_boot=0)
        r = {"candidate": n}
        for s in ("opened", "R4", "pilot2", "R3", "R2b", "R2b_t20"):
            r[f"{s}: median x"] = sc[s]["med"]
            r[f"{s}: Spearman"] = sc[s]["spearman"]
        rows.append(r)
    md += ["## 4. The size estimate", "", L.to_md(pd.DataFrame(rows).round(2), index=False), ""]
    out["size_estimate"] = rows
    out["seconds"] = time.time() - t0
    L.write_json(L.OUT / "limits.json", out)
    (L.OUT / "limits.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    print("seconds", round(time.time() - t0, 1))


if __name__ == "__main__":
    main()
