"""Experiment 106, step 4: paired comparisons among the finalists and simulated pass marks for
the frozen test of round 3.

DEVELOPMENT PHASE, EXPLORATORY. A fresh test sample is simulated by drawing development orbits
with replacement:
  (i)   set A, fresh sample of the opened family: 15 orbits of margin band st2, 32 of st3, 96 of
        st4 (the 143 linearly stable orbits proposed by experiment 102), drawn from the 32 + 32 + 64
        development orbits of those bands; ladder and neighbours as measured (nine rungs, 32
        neighbours, 64 at 1e-4);
  (ii)  set D, fresh orbits of roadmap_case1: 96 orbits drawn from the 48 of R3.
        (a) "stored ladder": the rungs and shares as measured (half decades to 0.1, then 0.178,
            0.3, 0.56, 1.0; 16 neighbours);
        (b) "test ladder model": each drawn orbit keeps its measured radius as the true one; the
            share of regular neighbours at distance rho is 1 / (1 + (rho / radius)^s), s fitted
            to the stored shares of R3; 32 neighbours are drawn at the eight rungs
            0.01 ... 0.56 in quarter decades; the radius is read again as the campaign reads it;
  (iii) set C2, fresh orbits of roadmap_case2: 48 or 96 orbits drawn from the 48 of R4, ladder and
        neighbours as measured (nine rungs, 16 neighbours).
For each simulated sample: share of near pairs right for the primary and the comparators, the
differences, median and half width of x, and (inner bootstrap over the orbits of the sample) the
2.5 % lower bound of the difference to each comparator. The 20th (or 80th) percentile over the
simulations is the bar that an effect of the size seen in development meets with probability 0.8.

Writes results/106_refine_judge/passmarks.json, passmarks.md, paired.json.
"""
from __future__ import annotations

import argparse
import sys
import time

import numpy as np
import pandas as pd

import j_lib as J

PRIMARY = "rho_geo"
COMPS = ["rho_S2", "rho_cov_c", "rho_self", "aLb"]
ALL = [PRIMARY] + COMPS
TEST_LADDER_D = 10.0 ** (-2.0 + 0.25 * np.arange(8))      # 0.01 ... 0.562
N_NEIGH_D = 32

# Proposed bars (set after a first run of this script; see README section 8). Each entry:
# (statistic, direction, value). Probabilities of meeting them are computed below.
BARS = {
    "A": [("near_primary", ">=", 0.83), ("diff_rho_S2", ">=", 0.04), ("lb_diff_rho_S2", ">", 0.0),
          ("diff_single", ">=", 0.15), ("lb_diff_single", ">", 0.0), ("abs_median_primary", "<=", 0.10), ("half_width_primary", "<=", 0.20)],
    "D_stored": [("near_primary", ">=", 0.83), ("diff_rho_S2", ">=", 0.08), ("lb_diff_rho_S2", ">", 0.0),
                 ("diff_single", ">=", -0.05), ("abs_median_primary", "<=", 0.12), ("half_width_primary", "<=", 0.15)],
    "D_model": [("near_primary", ">=", 0.83), ("diff_rho_S2", ">=", 0.08), ("lb_diff_rho_S2", ">", 0.0),
                ("diff_single", ">=", -0.05), ("abs_median_primary", "<=", 0.12), ("half_width_primary", "<=", 0.15)],
    "C2_48": [("near_primary", ">=", 0.78), ("diff_rho_S2", ">=", -0.10), ("diff_single", ">=", 0.04),
              ("abs_median_primary", "<=", 0.15), ("half_width_primary", "<=", 0.15)],
    "C2_96": [("near_primary", ">=", 0.80), ("diff_rho_S2", ">=", -0.09), ("diff_single", ">=", 0.05),
              ("abs_median_primary", "<=", 0.14), ("half_width_primary", "<=", 0.14)],
}


def read_rho50(rungs, share):
    """The campaign's reading: first pair of consecutive rungs at which the share goes from >= 1/2
    to < 1/2, interpolated linearly in log rho. Returns (value, code)."""
    if share[0] < 0.5:
        return rungs[0] / 3.0, -1
    for i in range(len(rungs) - 1):
        if share[i] >= 0.5 and share[i + 1] < 0.5:
            t = (share[i] - 0.5) / (share[i] - share[i + 1])
            return float(10 ** (np.log10(rungs[i]) + t * (np.log10(rungs[i + 1]) - np.log10(rungs[i])))), 0
    return rungs[-1] * 3.0, 1


class Sample:
    """Arrays for one development set: per orbit x per candidate, near-pair counts per candidate,
    and for the single radius the counts per cut."""

    def __init__(self, D, mask, pred, lab="v2"):
        self.idx = np.flatnonzero(mask)
        self.x = {k: D.x(pred[k], lab)[self.idx] for k in ALL}
        self.pred = {k: pred[k][self.idx] for k in ALL}
        self.rho50 = D.rho50[lab][self.idx]
        self.n = None
        self.k = {}
        for name in ALL:
            n, kk = D.orbit_near_counts(pred[name], lab)
            self.n, self.k[name] = n[self.idx], kk[self.idx]
        pm = np.isin(D.pair_orbit, self.idx) & D.near[lab]
        rungs = np.unique(D.pair_rho[np.isin(D.pair_orbit, self.idx)])
        self.cuts = np.concatenate([[rungs[0] / 2], np.sqrt(rungs[:-1] * rungs[1:]), [rungs[-1] * 2]])
        pos = {o: i for i, o in enumerate(self.idx)}
        self.kcut = np.zeros((len(self.idx), len(self.cuts)))
        po = np.array([pos[o] for o in D.pair_orbit[pm]])
        rho, z = D.pair_rho[pm], D.pair_share[lab][pm] >= 0.5
        for j, c in enumerate(self.cuts):
            np.add.at(self.kcut[:, j], po, ((rho <= c) == z).astype(float))


def stats_from(draw, S, rng, inner):
    """draw: positions (into S arrays) of the simulated sample."""
    out = {}
    n = S.n[draw]
    tot = n.sum()
    acc = {k: S.k[k][draw].sum() / tot for k in ALL}
    single = S.kcut[draw].sum(axis=0).max() / tot
    out["near_primary"] = acc[PRIMARY]
    out["n_pairs"], out["k_primary"], out["k_rho_S2"] = float(tot), float(S.k[PRIMARY][draw].sum()), float(S.k["rho_S2"][draw].sum())
    for k in COMPS:
        out["near_" + k] = acc[k]
        out["diff_" + k] = acc[PRIMARY] - acc[k]
    out["near_single"] = single
    out["diff_single"] = acc[PRIMARY] - single
    for k in [PRIMARY, "rho_S2"]:
        x = S.x[k][draw]
        x = x[~np.isnan(x)]
        tag = "primary" if k == PRIMARY else k
        out["median_" + tag] = float(np.median(x))
        out["abs_median_" + tag] = abs(out["median_" + tag])
        out["half_width_" + tag] = float((np.percentile(x, 84) - np.percentile(x, 16)) / 2)
    out["spearman_primary"] = J.spearman(S.pred[PRIMARY][draw], S.rho50[draw])
    if inner:
        m = len(draw)
        bi = rng.integers(0, m, size=(inner, m))
        nn = n[bi].sum(axis=1)
        ap = S.k[PRIMARY][draw][bi].sum(axis=1) / nn
        for k in ["rho_S2", "aLb"]:
            ak = S.k[k][draw][bi].sum(axis=1) / nn
            out["lb_diff_" + k] = float(np.percentile(ap - ak, 2.5))
        asg = S.kcut[draw][bi].sum(axis=1).max(axis=1) / nn
        out["lb_diff_single"] = float(np.percentile(ap - asg, 2.5))
    return out


def model_sample_D(rho_true, pred, slope, rng, n_orb):
    """Test-ladder model for set D: returns per-candidate arrays for a simulated sample."""
    pick = rng.integers(0, len(rho_true), size=n_orb)
    r = rho_true[pick]
    p = 1.0 / (1.0 + (TEST_LADDER_D[None, :] / r[:, None]) ** slope)
    share = rng.binomial(N_NEIGH_D, p) / N_NEIGH_D
    meas = np.empty(n_orb)
    code = np.empty(n_orb, int)
    for i in range(n_orb):
        meas[i], code[i] = read_rho50(TEST_LADDER_D, share[i])
    near = np.abs(np.log10(TEST_LADDER_D[None, :] / meas[:, None])) <= 0.5 + 1e-12
    z = share >= 0.5
    res = {"n_inside": int((code == 0).sum())}
    tot = near.sum()
    acc = {}
    for k in ALL:
        say = TEST_LADDER_D[None, :] <= pred[k][pick][:, None]
        acc[k] = float(((say == z) & near).sum() / tot)
    cuts = np.concatenate([[TEST_LADDER_D[0] / 2], np.sqrt(TEST_LADDER_D[:-1] * TEST_LADDER_D[1:]), [TEST_LADDER_D[-1] * 2]])
    kc = np.array([(((TEST_LADDER_D[None, :] <= c) == z) & near).sum(axis=1) for c in cuts]).T      # (orbit, cut)
    kp = {k: (((TEST_LADDER_D[None, :] <= pred[k][pick][:, None]) == z) & near).sum(axis=1) for k in ALL}
    nn = near.sum(axis=1)
    return pick, meas, code, acc, kc, kp, nn


def summarise(rows, lows, highs):
    df = pd.DataFrame(rows)
    out = {}
    for c in df.columns:
        v = df[c].to_numpy(float)
        out[c] = {"p05": float(np.percentile(v, 5)), "p20": float(np.percentile(v, 20)), "median": float(np.median(v)),
                  "p80": float(np.percentile(v, 80)), "p95": float(np.percentile(v, 95)), "mean": float(v.mean())}
    return out, df


def bar_probs(df, bars):
    res = []
    for stat, op, val in bars:
        v = df[stat].to_numpy(float)
        p = float(np.mean(v >= val)) if op == ">=" else float(np.mean(v > val)) if op == ">" else float(np.mean(v <= val))
        res.append({"statistic": stat, "bar": f"{op} {val}", "probability": p})
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sims", type=int, default=2000)
    ap.add_argument("--inner", type=int, default=300)
    ap.add_argument("--boot", type=int, default=2000)
    a = ap.parse_args()
    t0 = time.time()
    df = J.load_orbits()
    sh = J.load_shares()
    D = J.Data(df, sh)
    P = pd.read_csv(J.OUT / "predictions.csv")
    pred = {k: P[k].to_numpy(float) for k in ALL}
    f = J.fmt
    md = ["# Experiment 106: paired comparisons and simulated pass marks (DEVELOPMENT PHASE, EXPLORATORY)", "",
          f"Written by `experiments/106_refine_judge/j04_passmarks.py`. Label v2. Primary: `{PRIMARY}`.", ""]

    # ---------------- paired comparisons on the development data --------------------------------
    rng = np.random.default_rng([J.SEED, 4])
    reps = J.boot_indices(D, J.SCORE_SETS, a.boot, rng)
    nk = {k: D.orbit_near_counts(pred[k]) for k in ALL}
    xs = {k: D.x(pred[k]) for k in ALL}
    samples = {s: Sample(D, D.masks[s], pred) for s in J.SCORE_SETS}
    pos_in = {s: {o: i for i, o in enumerate(samples[s].idx)} for s in J.SCORE_SETS}
    paired = {}
    point = {}
    for comp in COMPS + ["single"]:
        dd = {s: [] for s in J.SCORE_SETS}
        dd.update(pooled=[], mean_sets=[], sd_med=[], pooled_hw=[])
        for rep in reps:
            tn = tp = tc = 0.0
            accs = []
            xl_p, xl_c = [], []
            for s in J.SCORE_SETS:
                idx = rep[s]
                n = nk[PRIMARY][0][idx].sum()
                kp = nk[PRIMARY][1][idx].sum()
                if comp == "single":
                    loc = np.array([pos_in[s][o] for o in idx])
                    kc = samples[s].kcut[loc].sum(axis=0).max()
                else:
                    kc = nk[comp][1][idx].sum()
                dd[s].append(kp / n - kc / n)
                if s in J.TRANSFER_SETS:
                    tn, tp, tc = tn + n, tp + kp, tc + kc
                    accs.append(kp / n - kc / n)
                    if comp != "single":
                        xp, xc = xs[PRIMARY][idx], xs[comp][idx]
                        xl_p.append(xp[~np.isnan(xp)])
                        xl_c.append(xc[~np.isnan(xc)])
            dd["pooled"].append(tp / tn - tc / tn)
            dd["mean_sets"].append(float(np.mean(accs)))
            if comp != "single":
                tp_, tc_ = J.transfer_stats(xl_p), J.transfer_stats(xl_c)
                dd["sd_med"].append(tp_["sd_med"] - tc_["sd_med"])
                dd["pooled_hw"].append(tp_["pooled_half_width"] - tc_["pooled_half_width"])
        paired[comp] = {q: {"ci": J.ci(v), "share_above_0": float(np.mean(np.array(v) > 0)), "share_below_0": float(np.mean(np.array(v) < 0))}
                        for q, v in dd.items() if len(v)}
        # point values
        pv = {}
        tn = tp = tc = 0.0
        accs = []
        for s in J.SCORE_SETS:
            S = samples[s]
            n, kp = S.n.sum(), S.k[PRIMARY].sum()
            kc = S.kcut.sum(axis=0).max() if comp == "single" else S.k[comp].sum()
            pv[s] = kp / n - kc / n
            if s in J.TRANSFER_SETS:
                tn, tp, tc = tn + n, tp + kp, tc + kc
                accs.append(pv[s])
        pv["pooled"], pv["mean_sets"] = tp / tn - tc / tn, float(np.mean(accs))
        if comp != "single":
            pv["sd_med"] = J.transfer(D, pred[PRIMARY])["sd_med"] - J.transfer(D, pred[comp])["sd_med"]
            pv["pooled_hw"] = J.transfer(D, pred[PRIMARY])["pooled_half_width"] - J.transfer(D, pred[comp])["pooled_half_width"]
        point[comp] = pv
    J.dump({"primary": PRIMARY, "point": point, "paired_boot": paired, "n_boot": a.boot}, J.OUT / "paired.json")
    md += [f"## P1. `{PRIMARY}` minus each comparator on the development data, paired bootstrap over orbits [95 %]", "",
           "Share of near pairs right (positive: the primary is better); sd of the five set medians and pooled half width (negative: the primary is better).",
           "`single` is one radius per set, refitted on every resample (every advantage given to it).", "",
           "| comparator | " + " | ".join("near " + s for s in J.SCORE_SETS) + " | near, pooled pairs (5 transfer sets) | near, mean of sets | sd of medians | pooled half width |",
           "|---|" + "---|" * (len(J.SCORE_SETS) + 4)]
    for comp in COMPS + ["single"]:
        cells = [f"{f(point[comp][s], 3, True)} [{f(paired[comp][s]['ci'][0], 3, True)}, {f(paired[comp][s]['ci'][1], 3, True)}]" for s in J.SCORE_SETS + ["pooled", "mean_sets"]]
        for q in ["sd_med", "pooled_hw"]:
            cells.append(f"{f(point[comp][q], 3, True)} [{f(paired[comp][q]['ci'][0], 3, True)}, {f(paired[comp][q]['ci'][1], 3, True)}]" if q in point[comp] else "-")
        md.append(f"| `{comp}` | " + " | ".join(cells) + " |")
    md.append("")

    # ---------------- simulations -----------------------------------------------------------------
    rng = np.random.default_rng([J.SEED, 5])
    OUT = {"sims": a.sims, "inner": a.inner, "seed": [J.SEED, 5], "primary": PRIMARY}
    sims_df = {}

    # (i) set A
    SA = Sample(D, D.masks["opened"], pred)
    strat = df["stratum"].to_numpy()[SA.idx]
    quota = {"st2": 15, "st3": 32, "st4": 96}
    posA = {b: np.flatnonzero(strat == b) for b in quota}
    rows = []
    for _ in range(a.sims):
        draw = np.concatenate([rng.choice(posA[b], size=q, replace=True) for b, q in quota.items()])
        rows.append(stats_from(draw, SA, rng, a.inner))
    OUT["A"], sims_df["A"] = summarise(rows, None, None)

    # (iii) set C2
    S4 = Sample(D, D.masks["R4"], pred)
    for n_orb in (48, 96):
        rows = []
        for _ in range(a.sims):
            draw = rng.integers(0, len(S4.idx), size=n_orb)
            rows.append(stats_from(draw, S4, rng, a.inner))
        OUT[f"C2_{n_orb}"], sims_df[f"C2_{n_orb}"] = summarise(rows, None, None)

    # (ii) set D, stored ladder
    S3 = Sample(D, D.masks["R3"], pred)
    rows = []
    for _ in range(a.sims):
        draw = rng.integers(0, len(S3.idx), size=96)
        rows.append(stats_from(draw, S3, rng, a.inner))
    OUT["D_stored"], sims_df["D_stored"] = summarise(rows, None, None)

    # (ii) set D, test-ladder model: slope of the share curve fitted on R3
    s3 = sh[(sh["set"] == "R3")].merge(df[["set", "orbit_id", "rho50_v2_final"]], on=["set", "orbit_id"])
    rr = (s3["rho"] / s3["rho50_v2_final"]).to_numpy(float)
    kk = np.round(s3["share_v2_final"].to_numpy(float) * s3["n"].to_numpy(float))
    nn = s3["n"].to_numpy(float)
    slopes = np.linspace(2.0, 30.0, 281)
    ll = []
    for s in slopes:
        p = np.clip(1.0 / (1.0 + rr ** s), 1e-9, 1 - 1e-9)
        ll.append(float(np.sum(kk * np.log(p) + (nn - kk) * np.log(1 - p))))
    slope = float(slopes[int(np.argmax(ll))])
    OUT["D_model_slope"] = slope
    rho_true = df["rho50_v2_final"].to_numpy(float)[S3.idx]
    predD = {k: pred[k][S3.idx] for k in ALL}
    rows = []
    for _ in range(a.sims):
        pick, meas, code, acc, kc, kp, nn_ = model_sample_D(rho_true, predD, slope, rng, 96)
        o = {"near_primary": acc[PRIMARY], "near_single": float(kc.sum(axis=0).max() / nn_.sum()), "n_inside": float((code == 0).sum())}
        o["diff_single"] = o["near_primary"] - o["near_single"]
        o["n_pairs"], o["k_primary"], o["k_rho_S2"] = float(nn_.sum()), float(kp[PRIMARY].sum()), float(kp["rho_S2"].sum())
        for k in COMPS:
            o["near_" + k] = acc[k]
            o["diff_" + k] = acc[PRIMARY] - acc[k]
        ins = code == 0
        for k, tag in [(PRIMARY, "primary"), ("rho_S2", "rho_S2")]:
            x = np.log10(meas[ins] / predD[k][pick][ins])
            o["median_" + tag] = float(np.median(x))
            o["abs_median_" + tag] = abs(o["median_" + tag])
            o["half_width_" + tag] = float((np.percentile(x, 84) - np.percentile(x, 16)) / 2)
        o["spearman_primary"] = J.spearman(predD[PRIMARY][pick], meas)
        if a.inner:
            bi = rng.integers(0, 96, size=(a.inner, 96))
            tot = nn_[bi].sum(axis=1)
            ap_ = kp[PRIMARY][bi].sum(axis=1) / tot
            o["lb_diff_rho_S2"] = float(np.percentile(ap_ - kp["rho_S2"][bi].sum(axis=1) / tot, 2.5))
            o["lb_diff_aLb"] = float(np.percentile(ap_ - kp["aLb"][bi].sum(axis=1) / tot, 2.5))
            o["lb_diff_single"] = float(np.percentile(ap_ - kc[bi].sum(axis=1).max(axis=1) / tot, 2.5))
        rows.append(o)
    OUT["D_model"], sims_df["D_model"] = summarise(rows, None, None)

    # transfer across the three test sets: range of the three medians of x
    rows = []
    for i in range(a.sims):
        e = {}
        for tag in ["primary", "rho_S2"]:
            med = [sims_df[s]["median_" + tag].to_numpy()[i] for s in ["A", "D_model", "C2_48"]]
            e["range3_" + tag] = float(max(med) - min(med))
            e["max_abs3_" + tag] = float(np.max(np.abs(med)))
        e["range3_diff"] = e["range3_primary"] - e["range3_rho_S2"]
        tn = sum(sims_df[s]["n_pairs"].to_numpy()[i] for s in ["A", "D_model", "C2_48"])
        e["pooled3_near_primary"] = sum(sims_df[s]["k_primary"].to_numpy()[i] for s in ["A", "D_model", "C2_48"]) / tn
        e["pooled3_near_rho_S2"] = sum(sims_df[s]["k_rho_S2"].to_numpy()[i] for s in ["A", "D_model", "C2_48"]) / tn
        e["pooled3_near_diff"] = e["pooled3_near_primary"] - e["pooled3_near_rho_S2"]
        e["mean3_near_diff"] = float(np.mean([sims_df[s]["diff_rho_S2"].to_numpy()[i] for s in ["A", "D_model", "C2_48"]]))
        rows.append(e)
    OUT["three_sets"], sims_df["three_sets"] = summarise(rows, None, None)
    BARS["three_sets"] = [("range3_primary", "<=", 0.15), ("max_abs3_primary", "<=", 0.15), ("range3_diff", "<", 0.0),
                          ("range3_rho_S2", "<=", 0.15), ("max_abs3_rho_S2", "<=", 0.15), ("mean3_near_diff", ">=", 0.04), ("pooled3_near_diff", ">=", 0.05)]

    OUT["bars"] = {}
    for name, bars in BARS.items():
        dfs = sims_df[name]
        if name == "three_sets":
            dfs = dfs.assign(**{"range3_diff": dfs["range3_diff"]})
            res = []
            for stat, op, val in bars:
                v = dfs[stat].to_numpy(float)
                p = float(np.mean(v <= val)) if op == "<=" else float(np.mean(v < val)) if op == "<" else float(np.mean(v >= val))
                res.append({"statistic": stat, "bar": f"{op} {val}", "probability": p})
            OUT["bars"][name] = res
        else:
            OUT["bars"][name] = bar_probs(dfs, bars)
            # all bars of the set together
            ok = np.ones(len(dfs), bool)
            for stat, op, val in bars:
                v = dfs[stat].to_numpy(float)
                ok &= (v >= val) if op == ">=" else (v > val) if op == ">" else (v <= val)
            OUT["bars"][name].append({"statistic": "all bars of this set together", "bar": "", "probability": float(ok.mean())})
    # what rho_S2 would do against the primary's level bars (if rho_S2 were kept as primary)
    OUT["rho_S2_against_level_bars"] = {}
    for name in ["A", "D_stored", "D_model", "C2_48", "C2_96"]:
        dfs = sims_df[name]
        e = {}
        for stat, op, val in BARS[name]:
            if stat == "abs_median_primary":
                e[f"abs median x of rho_S2 <= {val}"] = float(np.mean(dfs["abs_median_rho_S2"] <= val))
            if stat == "half_width_primary":
                e[f"half width of rho_S2 <= {val}"] = float(np.mean(dfs["half_width_rho_S2"] <= val))
            if stat == "near_primary":
                e[f"near accuracy of rho_S2 >= {val}"] = float(np.mean(dfs["near_rho_S2"] >= val))
        OUT["rho_S2_against_level_bars"][name] = e
    OUT["seconds"] = round(time.time() - t0, 1)
    J.dump(OUT, J.OUT / "passmarks.json")

    names = {"A": "(i) set A: 143 orbits of the opened family (15 st2, 32 st3, 96 st4), ladder as measured",
             "D_stored": "(ii) set D: 96 orbits drawn from R3, stored ladder and shares (16 neighbours)",
             "D_model": f"(ii) set D: 96 orbits drawn from R3, test-ladder model (8 rungs in quarter decades, 32 neighbours, slope {slope:.1f})",
             "C2_48": "(iii) set C2: 48 orbits drawn from R4, ladder as measured",
             "C2_96": "(iii) set C2: 96 orbits drawn from R4, ladder as measured"}
    show = ["near_primary", "near_rho_S2", "near_rho_cov_c", "near_rho_self", "near_aLb", "near_single", "diff_rho_S2", "lb_diff_rho_S2", "diff_single", "lb_diff_single",
            "diff_aLb", "lb_diff_aLb", "median_primary", "abs_median_primary", "half_width_primary", "median_rho_S2", "abs_median_rho_S2", "half_width_rho_S2", "spearman_primary"]
    for key, title in names.items():
        md += [f"## S. {title}", "", f"{a.sims} simulated samples; inner bootstrap {a.inner}.", "",
               "| statistic | 5 % | 20 % | median | 80 % | 95 % |", "|---|---|---|---|---|---|"]
        for st in show:
            if st in OUT[key]:
                e = OUT[key][st]
                md.append(f"| {st} | {f(e['p05'], 3, True)} | {f(e['p20'], 3, True)} | {f(e['median'], 3, True)} | {f(e['p80'], 3, True)} | {f(e['p95'], 3, True)} |")
        md += ["", "Proposed bars and the probability that a sample like the development data meets them:", "", "| statistic | bar | probability |", "|---|---|---|"]
        for e in OUT["bars"][key]:
            md.append(f"| {e['statistic']} | {e['bar']} | {f(e['probability'], 3)} |")
        md += ["", "If rho_S2 were scored against the same level bars: " + "; ".join(f"{k}: {f(v, 3)}" for k, v in OUT["rho_S2_against_level_bars"][key].items()) + ".", ""]
    md += ["## S. Across the three test sets (A, D with the test-ladder model, C2 with 48 orbits)", "",
           "| statistic | 5 % | 20 % | median | 80 % | 95 % |", "|---|---|---|---|---|---|"]
    for st, e in OUT["three_sets"].items():
        md.append(f"| {st} | {f(e['p05'], 3, True)} | {f(e['p20'], 3, True)} | {f(e['median'], 3, True)} | {f(e['p80'], 3, True)} | {f(e['p95'], 3, True)} |")
    md += ["", "| statistic | bar | probability |", "|---|---|---|"]
    for e in OUT["bars"]["three_sets"]:
        md.append(f"| {e['statistic']} | {e['bar']} | {f(e['probability'], 3)} |")
    (J.OUT / "passmarks.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    print("seconds", OUT["seconds"])


if __name__ == "__main__":
    sys.exit(main())
