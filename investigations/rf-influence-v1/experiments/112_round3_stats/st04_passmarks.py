"""Experiment 112, step 4: simulated pass marks for the catalogue sets A, D and C2 of round 3.

DEVELOPMENT PHASE, EXPLORATORY. An extension of experiments/106_refine_judge/j04_passmarks.py
(that file is not edited). A fresh test sample is simulated by drawing DEVELOPMENT orbits with
replacement; every statistic is computed by the functions of the frozen analysis script
experiments/110_round3_test/r3_analyse.py, so the simulation and the analysis cannot drift apart.

Designs simulated
  A    143 linearly stable orbits (15 of band st2, 32 of st3, 96 of st4) drawn from the 32 + 32 +
       64 development orbits of those bands of the opened family, of which the in-scope ones
       count; 80 linearly unstable (16 un3, 32 un4, 32 un5) drawn from the 64 + 64 + 96
       development orbits of those bands; ladder and neighbours as measured.
  D    96 in-scope orbits drawn from the 26 in-scope orbits of R3: (a) stored rungs and shares
       (16 neighbours); (b) test-ladder model: the orbit keeps its measured radius, the share at
       rho is 1 / (1 + (rho / radius)^s) with s fitted to the stored shares of the in-scope
       orbits, 32 neighbours are drawn at each of the eight rungs 0.01 ... 0.56.
  C2   96 in-scope orbits drawn from the 42 in-scope orbits of R4: (a) stored rungs and shares
       (16 neighbours); (b) model with the nine stored rungs and 32 neighbours; (c) model with
       rungs in quarter decades from 1e-4 to 3e-2 and 32 neighbours.
  (The generated sets L, H and U are simulated in st05_passmarks_generated.py.)

Version of 26 December 2026 (second pass): the primary is PE = min(rho_geo, 1.41 / E_perp). On
every catalogue development orbit PE equals rho_geo bit for bit (asserted in st_lib.master), so
the numbers of the designs A, D and C2 are those of the earlier run with P = rho_geo; --check
compares them with a stored copy. New here: the column "C3 in the place of P" (one radius fixed
from development data), and the horizon proxy in the wording of the secondary hypothesis.

For every design: the distribution of each statistic; the probability of meeting each registered
bar and all bars of the set; the same with the predictions of P shuffled among the in-scope
orbits of the simulated sample (level kept, assignment destroyed); with P replaced by one
refitted radius (C0) and by the fixed radius C3; with every prediction of P multiplied by 10^delta (a wrong level); with C1
in the place of P; and with mass cells drawn in place of single orbits (dependence on the mass
grid). Seeds: sequence [20261232, stream].

Writes results/112_round3_stats/passmarks.json, passmarks.md.
"""
from __future__ import annotations

import argparse
import sys
import time

import numpy as np
import pandas as pd

import st_lib as L

R = L.R
PRIMARY, COMP, SINGLE = R.PRIMARY, R.COMPARATOR, R.SINGLE
SHIFTS = [-0.4, -0.3, -0.2, -0.1, 0.0, 0.1, 0.2, 0.3, 0.4]
QUOTA_A = {"st2": 15, "st3": 32, "st4": 96}
QUOTA_A_UNSTABLE = {"un3": 16, "un4": 32, "un5": 32}
TWO = "development pool resampled, then the sample drawn (two-stage draw)"
LADDER_D = 10.0 ** (-2.0 + 0.25 * np.arange(8))                   # 0.01 ... 0.562
LADDER_C2_QUARTER = 10.0 ** (-4.0 + 0.25 * np.arange(11))         # 1e-4 ... 3.2e-2
ALT_BARS = {                                                      # other bars looked at (not registered)
    "A": [("near_P", ">=", 0.82), ("diff_P_C1", ">=", 0.0), ("diff_P_C1", ">=", 0.03), ("diff_P_C0", ">=", 0.05), ("diff_P_C0", ">=", 0.13),
          ("abs_median_x_P", "<=", 0.05), ("abs_median_x_P", "<=", 0.15), ("half_width_x_P", "<=", 0.20), ("ba_ref_P", ">=", 0.85), ("ba_ref_P", ">=", 0.90)],
    "D": [("near_P", ">=", 0.80), ("diff_P_C1", ">=", 0.0), ("diff_P_C0", ">", 0.0), ("diff_P_C0", ">=", 0.03), ("diff_P_C0", ">=", -0.05), ("abs_median_x_P", "<=", 0.12),
          ("abs_median_x_P", "<=", 0.20), ("half_width_x_P", "<=", 0.12), ("half_width_x_P", "<=", 0.13), ("half_width_x_P", "<=", 0.15)],
    "C2": [("near_P", ">=", 0.80), ("diff_P_C1", ">=", -0.10), ("diff_P_C0", ">=", 0.0), ("diff_P_C0", ">=", 0.05), ("diff_P_C0", ">=", 0.08),
           ("abs_median_x_P", "<=", 0.15), ("abs_median_x_P", "<=", 0.25), ("half_width_x_P", "<=", 0.15)],
}


# ----------------------------------------------------------------------------------------------
def make_pool(name):
    """Engine, masks, predictions and strata of the development set standing in for `name`."""
    o, s = L.stand_in(name)
    o, s = R.normalise_tables(o, s)
    ids = o["orbit"].tolist()
    rungs, share, ncount = R.share_matrix(ids, s)
    E = R.Engine(rungs, share)
    stable = o["linearly_stable"].to_numpy()
    preds = {}
    for c in L.CANDS:
        p = o[c].to_numpy(float).copy()
        p[~stable] = 0.0
        preds[c] = p
    key = "C2" if name == "C2p" else name
    c3 = np.where(stable, float(R.REGISTERED[key]["c3"]), 0.0)
    return {"name": name, "o": o, "E": E, "ncount": ncount, "scope": o["in_scope"].to_numpy(), "extra": ~stable,
            "short": o["short_horizon_only"].to_numpy(), "preds": preds, "stratum": o["stratum"].to_numpy(),
            "ref": R.REGISTERED[key]["reference_rho"], "c3": c3}


def draw(rng, members, n, n_orb, sims):
    W = np.zeros((sims, n_orb))
    pick = rng.choice(np.asarray(members), size=(sims, n), replace=True)
    for b in range(sims):
        W[b] = np.bincount(pick[b], minlength=n_orb)
    return W


def draw_two_stage(rng, members, n, n_orb, sims):
    """As `draw`, but the pool itself is resampled with replacement beforehand: the simulated sample
    then also carries the uncertainty of the development estimate."""
    members = np.asarray(members)
    W = np.zeros((sims, n_orb))
    for b in range(sims):
        boot = rng.choice(members, size=len(members), replace=True)
        W[b] = np.bincount(rng.choice(boot, size=n, replace=True), minlength=n_orb)
    return W


def draw_cells(rng, members, cells, n_target, n_orb, sims):
    """Mass cells drawn with replacement until the sample holds about n_target orbits."""
    members = np.asarray(members)
    labs = np.unique(cells[members])
    size = np.array([(cells[members] == c).sum() for c in labs])
    k = max(1, int(round(n_target / size.mean())))
    onehot = np.zeros((len(labs), n_orb))
    for i, c in enumerate(labs):
        onehot[i, members[cells[members] == c]] = 1.0
    pick = rng.integers(0, len(labs), size=(sims, k))
    W = np.zeros((sims, n_orb))
    for b in range(sims):
        W[b] = np.bincount(pick[b], minlength=len(labs)) @ onehot
    return W


def all_stats(S, W, Wx=None):
    """Bar statistics plus the reported ones, as a frame (one row per simulated sample)."""
    st = S.bar_statistics(W, Wx)
    st["n_in_scope"] = (np.atleast_2d(W) * S.scope).sum(axis=1)
    st["near_pairs"] = (np.atleast_2d(W) * S.scope) @ S.E.n_near
    st["median_x_C1"] = S.x_percentile(W, COMP, 50)
    st["abs_median_x_C1"] = np.abs(st["median_x_C1"])
    st["median_x_C0"] = S.x_single(W, 50)
    st["abs_median_x_C0"] = np.abs(st["median_x_C0"])
    if S.ref_rho is not None:
        st["ba_ref_C1"] = S.ba_ref(W, COMP, Wx)[2]
        st["ba_ref_linear_stability_alone"] = S.ba_ref_all_yes(W, Wx)[2]
        c = (np.atleast_2d(W) * S.scope) @ S.conf_ref[PRIMARY]
        st["n_yes_in_scope_ref"] = c[:, 0] + c[:, 3]
        st["n_no_in_scope_ref"] = c[:, 1] + c[:, 2]
    return pd.DataFrame(st)


def shuffled_stats(pool, S, W, Wx, rng):
    """The statistics with the predictions of P permuted among the in-scope orbits of each
    simulated sample. C0 and the comparator are left as they are."""
    E, sc = S.E, pool["scope"]
    p = pool["preds"][PRIMARY]
    n = E.n_orb
    lp = np.log10(np.where(p > 0, p, np.nan))
    K = np.stack([E.near_right(np.full(n, p[j])) for j in range(n)], axis=1)             # K[o, j]
    X = np.where((E.code == 0)[:, None], np.log10(E.rho50)[:, None] - lp[None, :], np.nan)
    ref = S.ref_rho
    Cr = np.stack([E.confusion_at(np.full(n, p[j]), ref) for j in range(n)], axis=1) if ref is not None else None
    base = all_stats(S, W, Wx)
    rows = []
    Wi = (W * sc).astype(int)
    for b in range(W.shape[0]):
        idx = np.repeat(np.arange(n), Wi[b])
        j = idx[rng.permutation(len(idx))]
        e = {"near_P": K[idx, j].sum() / E.n_near[idx].sum()}
        x = X[idx, j]
        x = x[~np.isnan(x)]
        e["median_x_P"] = float(np.median(x)) if len(x) else np.nan
        e["half_width_x_P"] = float((np.percentile(x, 84) - np.percentile(x, 16)) / 2) if len(x) else np.nan
        if ref is not None:
            c = Cr[idx, j].sum(axis=0)[None, :]
            if Wx is not None:
                jr = E.rung_index(ref)
                c = c + S._extra_no(Wx[b:b + 1], E.meas[:, jr].astype(float), (E.z[:, jr] & E.meas[:, jr]).astype(float))
            e["ba_ref_P"] = float(R.balanced(c)[2][0])
        rows.append(e)
    d = pd.DataFrame(rows)
    d["abs_median_x_P"] = d["median_x_P"].abs()
    d["near_C0"], d["near_C1"] = base["near_C0"].to_numpy(), base["near_C1"].to_numpy()
    d["diff_P_C0"], d["diff_P_C1"] = d["near_P"] - d["near_C0"], d["near_P"] - d["near_C1"]
    return d


def as_primary(pool, cand, shift=0.0, ref="pool"):
    """A scorer in which `cand` (times 10^shift) stands in the place of P."""
    p = pool["preds"][cand] * 10.0 ** shift
    return R.Scorer(pool["E"], {PRIMARY: p, COMP: pool["preds"][COMP]}, pool["scope"], pool["extra"], pool["ref"] if ref == "pool" else ref)


def c0_as_primary_stats(S, W, Wx):
    """What one refitted radius scores on the statistics of the bars."""
    st = {"near_P": S.near(W, SINGLE), "diff_P_C0": np.zeros(W.shape[0]), "median_x_P": S.x_single(W, 50)}
    st["diff_P_C1"] = st["near_P"] - S.near(W, COMP)
    st["abs_median_x_P"] = np.abs(st["median_x_P"])
    st["half_width_x_P"] = (S.x_single(W, 84) - S.x_single(W, 16)) / 2
    if S.ref_rho is not None:
        st["ba_ref_P"] = np.maximum(S.ba_ref_all_yes(W, Wx)[2], 0.5)
    return pd.DataFrame(st)


def met(df, bar):
    stat, op, val = bar
    v = df[stat].to_numpy(float)
    return (v >= val) if op == ">=" else (v > val) if op == ">" else (v <= val) if op == "<=" else (v < val)


def bar_table(frames, bars):
    """frames: dict version -> frame. Returns rows (bar, probability per version) and the joint."""
    out = []
    for b in bars:
        out.append({"bar": f"{b[0]} {b[1]} {b[2]}", **{k: float(np.mean(met(f, b))) for k, f in frames.items() if b[0] in f.columns}})
    return out


def joint(df, bars):
    ok = np.ones(len(df), bool)
    for b in bars:
        ok &= met(df, b)
    return float(ok.mean())


def summarise(df):
    out = {}
    for c in df.columns:
        v = df[c].to_numpy(float)
        v = v[~np.isnan(v)]
        if len(v):
            out[c] = {"p05": float(np.percentile(v, 5)), "p15": float(np.percentile(v, 15)), "p20": float(np.percentile(v, 20)),
                      "median": float(np.median(v)), "p80": float(np.percentile(v, 80)), "p85": float(np.percentile(v, 85)),
                      "p95": float(np.percentile(v, 95)), "mean": float(v.mean())}
    return out


def reg_bars(name, with_orbit_level=True):
    d = R.REGISTERED[name]
    bars = [(b["statistic"], b["op"], b["value"]) for b in d["bars"]]
    if with_orbit_level and d.get("orbit_level_bar"):
        b = d["orbit_level_bar"]
        bars.append((b["statistic"], b["op"], b["value"]))
    return bars


# ----------------------------------------------------------------------------------------------
# model of a share curve, for ladders that were not measured
# ----------------------------------------------------------------------------------------------
def fit_slope(pool, members):
    """Exponent s of share = 1 / (1 + (rho / rho_50)^s), by maximum likelihood on the stored
    counts of the member orbits."""
    E = pool["E"]
    rr, kk, nn = [], [], []
    for i in members:
        mk = E.meas[i]
        rr.append(E.rungs[mk] / E.rho50[i])
        nn.append(pool["ncount"][i, mk])
        kk.append(np.round(E.share[i, mk] * pool["ncount"][i, mk]))
    rr, kk, nn = np.concatenate(rr), np.concatenate(kk), np.concatenate(nn)
    grid = np.linspace(2.0, 30.0, 281)
    ll = []
    for s in grid:
        p = np.clip(1.0 / (1.0 + rr ** s), 1e-9, 1 - 1e-9)
        ll.append(float(np.sum(kk * np.log(p) + (nn - kk) * np.log(1 - p))))
    return float(grid[int(np.argmax(ll))])


def model_frames(pool, members, n_orb, ladder, n_neigh, slope, sims, rng, shifts=SHIFTS, short_members=None):
    """Simulated samples on a ladder that was not measured. Returns frames: as designed,
    shuffled, C0 in the place of P, C1 in the place of P, P times 10^delta."""
    E0 = pool["E"]
    members = np.asarray(members)
    frames = {k: [] for k in ["as designed", "P shuffled", "C0 in the place of P", "C1 in the place of P"] + [f"P x 10^{d:+.1f}" for d in shifts if d != 0.0] + ["C3 in the place of P"]}
    extra = []
    for _ in range(sims):
        pick = rng.choice(members, size=n_orb, replace=True)
        r = E0.rho50[pick]
        p = 1.0 / (1.0 + (ladder[None, :] / r[:, None]) ** slope)
        share = rng.binomial(n_neigh, p) / n_neigh
        E = R.Engine(ladder, share)
        sc = np.ones(n_orb, bool)
        W1 = np.ones((1, n_orb))
        pp, pc = pool["preds"][PRIMARY][pick], pool["preds"][COMP][pick]
        ref = pool["ref"]
        S = R.Scorer(E, {PRIMARY: pp, COMP: pc}, sc, None, ref)
        st = all_stats(S, W1)
        st["n_inside"] = float((E.code == 0).sum())
        frames["as designed"].append(st)
        Ss = R.Scorer(E, {PRIMARY: pp[rng.permutation(n_orb)], COMP: pc}, sc, None, ref)
        frames["P shuffled"].append(all_stats(Ss, W1))
        frames["C0 in the place of P"].append(c0_as_primary_stats(S, W1, None))
        frames["C1 in the place of P"].append(all_stats(R.Scorer(E, {PRIMARY: pc, COMP: pc}, sc, None, ref), W1))
        for d in shifts:
            if d != 0.0:
                frames[f"P x 10^{d:+.1f}"].append(all_stats(R.Scorer(E, {PRIMARY: pp * 10.0 ** d, COMP: pc}, sc, None, ref), W1))
        frames["C3 in the place of P"].append(all_stats(R.Scorer(E, {PRIMARY: pool["c3"][pick], COMP: pc}, sc, None, ref), W1))
    return {k: pd.concat(v, ignore_index=True) for k, v in frames.items()}


def weight_frames(pool, W, Wx, rng, shifts=SHIFTS):
    """The same versions for samples given as weights over the pool (stored rungs and shares)."""
    S = R.Scorer(pool["E"], {PRIMARY: pool["preds"][PRIMARY], COMP: pool["preds"][COMP]}, pool["scope"], pool["extra"], pool["ref"])
    fr = {"as designed": all_stats(S, W, Wx), "P shuffled": shuffled_stats(pool, S, W, Wx, rng),
          "C0 in the place of P": c0_as_primary_stats(S, W, Wx), "C1 in the place of P": all_stats(as_primary(pool, COMP), W, Wx)}
    for d in shifts:
        if d != 0.0:
            fr[f"P x 10^{d:+.1f}"] = all_stats(as_primary(pool, PRIMARY, d), W, Wx)
    for c in ["rho_cov_c", "rho_self", "aLb", "rho_first_prim", "rho_geo_K1"]:
        fr[f"{c} in the place of P"] = all_stats(as_primary(pool, c), W, Wx)
    fr["C3 in the place of P"] = all_stats(R.Scorer(pool["E"], {PRIMARY: pool["c3"], COMP: pool["preds"][COMP]}, pool["scope"], pool["extra"], pool["ref"]), W, Wx)
    return fr


def report_design(key, title, frames, bars, alt, md, OUT, extra_lines=()):
    f = L.fmt
    show = ["n_in_scope", "near_pairs", "near_P", "near_C1", "near_C0", "diff_P_C1", "diff_P_C0", "median_x_P", "abs_median_x_P", "half_width_x_P",
            "median_x_C1", "ba_ref_P", "ba_ref_C1", "ba_ref_linear_stability_alone", "n_yes_in_scope_ref", "n_no_in_scope_ref", "n_inside"]
    sm = summarise(frames["as designed"])
    OUT[key] = {"title": title, "sims": int(len(frames["as designed"])), "distribution": sm,
                "bars": bar_table(frames, bars), "alternative_bars": bar_table(frames, alt),
                "joint": {k: joint(fr, [b for b in bars if b[0] in fr.columns]) for k, fr in frames.items()},
                "joint_primary_pair": {k: joint(fr, [b for b in bars[:2] if b[0] in fr.columns]) for k, fr in frames.items()}}
    md += [f"## {title}", "", f"{len(frames['as designed'])} simulated samples.", "", "| statistic | 5 % | 15 % | median | 85 % | 95 % |", "|---|---|---|---|---|---|"]
    for st in show:
        if st in sm:
            e = sm[st]
            sg = st.startswith(("diff", "median"))
            md.append(f"| {st} | {f(e['p05'], 3, sg)} | {f(e['p15'], 3, sg)} | {f(e['median'], 3, sg)} | {f(e['p85'], 3, sg)} | {f(e['p95'], 3, sg)} |")
    vers = list(frames)
    md += ["", "Probability of meeting each registered bar. Columns: the design as simulated; then the same samples with something else in the place of P.", "",
           "| bar | " + " | ".join(vers) + " |", "|---|" + "---|" * len(vers)]
    for e in OUT[key]["bars"]:
        md.append(f"| {e['bar']} | " + " | ".join(f(e.get(v), 3) for v in vers) + " |")
    md.append("| the two bars of the primary together | " + " | ".join(f(OUT[key]["joint_primary_pair"][v], 3) for v in vers) + " |")
    if len(bars) > 2:
        md.append("| all bars of the set together | " + " | ".join(f(OUT[key]["joint"][v], 3) for v in vers) + " |")
    md += ["", "Other bars that were looked at (not registered):", "", "| bar | " + " | ".join(vers[:4]) + " |", "|---|" + "---|" * 4]
    for e in OUT[key]["alternative_bars"]:
        md.append(f"| {e['bar']} | " + " | ".join(f(e.get(v), 3) for v in vers[:4]) + " |")
    md += list(extra_lines) + [""]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sims", type=int, default=4000)
    ap.add_argument("--model-sims", type=int, default=2000)
    ap.add_argument("--check", help="stored passmarks.json of the earlier run (P = rho_geo): the numbers of A, D and C2 must be equal")
    a = ap.parse_args()
    t0 = time.time()
    f = L.fmt
    OUT = {"status": "DEVELOPMENT PHASE, exploratory", "sims": a.sims, "model_sims": a.model_sims, "seed": L.SEED,
           "registered_bars": {k: reg_bars(k) for k in R.REGISTERED}}
    md = ["# Experiment 112: simulated pass marks for the final designs of round 3 (DEVELOPMENT PHASE, EXPLORATORY)", "",
          "Written by `experiments/112_round3_stats/st04_passmarks.py`. Label v2. Primary P = PE = min(rho_geo, 1.41 / E_perp), which equals `rho_geo` on every catalogue development orbit; comparator C1 = `rho_S2`; C0 = one radius refitted on every simulated sample; C3 = one radius fixed from development data (it is the median of the very orbits that are resampled here, so its columns are upper estimates).",
          "Every simulated sample is drawn from development orbits, so every probability assumes that fresh orbits behave like the development orbits of the same family.",
          "Statistic names: `near_*` share of near pairs right; `diff_P_C1`, `diff_P_C0` differences of those shares; `median_x_P` median of log10(measured rho_50 / P); `ba_ref_*` balanced accuracy of the orbit-level outcome at the reference distance.", ""]

    # ------------------------------ A ---------------------------------------------------------
    pA = make_pool("A")
    n = pA["E"].n_orb
    rng = np.random.default_rng([L.SEED, 1])
    st, sc = pA["stratum"], pA["scope"]
    W = sum(draw(rng, np.flatnonzero((st == b) & ~pA["extra"]), q, n, a.sims) for b, q in QUOTA_A.items())
    Wx = sum(draw(rng, np.flatnonzero((st == b) & pA["extra"]), q, n, a.sims) for b, q in QUOTA_A_UNSTABLE.items())
    frA = weight_frames(pA, W, Wx, rng)
    # mass cells in place of single orbits (in-scope orbits of bands st2 to st4)
    mem = np.flatnonzero(sc & np.isin(st, list(QUOTA_A)))
    cells = np.full(n, -1)
    cells[mem] = R.mass_cells(pA["o"]["m1"].to_numpy(float)[mem], pA["o"]["m2"].to_numpy(float)[mem], pA["o"]["orbit"].to_numpy()[mem])
    n_scope_mean = float((W * sc).sum(axis=1).mean())
    Wc = draw_cells(rng, mem, cells, n_scope_mean, n, a.sims)
    SA = R.Scorer(pA["E"], {PRIMARY: pA["preds"][PRIMARY], COMP: pA["preds"][COMP]}, sc, pA["extra"], pA["ref"])
    frA["mass cells drawn"] = all_stats(SA, Wc, Wx)
    Wi = draw(rng, mem, int(round(n_scope_mean)), n, a.sims)
    frA["orbits drawn without band quotas"] = all_stats(SA, Wi, Wx)
    W2 = sum(draw_two_stage(rng, np.flatnonzero((st == b) & ~pA["extra"]), q, n, a.sims) for b, q in QUOTA_A.items())
    Wx2 = sum(draw_two_stage(rng, np.flatnonzero((st == b) & pA["extra"]), q, n, a.sims) for b, q in QUOTA_A_UNSTABLE.items())
    frA[TWO] = all_stats(SA, W2, Wx2)
    report_design("A", "Set A: 143 linearly stable orbits (15 st2, 32 st3, 96 st4) and 80 linearly unstable (16 un3, 32 un4, 32 un5) drawn from the opened family; ladder as measured",
                  frA, reg_bars("A"), ALT_BARS["A"], md, OUT,
                  ["", f"In-scope orbits per simulated sample: mean {f(n_scope_mean, 1)}. 'mass cells drawn': {int(round(n_scope_mean / (len(mem) / 16)))} draws, with replacement, from the 16 mass cells of the {len(mem)} in-scope development orbits of bands st2 to st4, in place of draws of single orbits (compare with the column 'orbits drawn without band quotas')."])

    # ------------------------------ D ---------------------------------------------------------
    pD = make_pool("D")
    n = pD["E"].n_orb
    memD = np.flatnonzero(pD["scope"])
    rng = np.random.default_rng([L.SEED, 2])
    W = draw(rng, memD, 96, n, a.sims)
    frD = weight_frames(pD, W, None, rng)
    SD = R.Scorer(pD["E"], {PRIMARY: pD["preds"][PRIMARY], COMP: pD["preds"][COMP]}, pD["scope"], None, pD["ref"])
    frD[TWO] = all_stats(SD, draw_two_stage(rng, memD, 96, n, a.sims), None)
    cellsD = np.full(n, -1)
    cellsD[memD] = R.mass_cells(pD["o"]["m1"].to_numpy(float)[memD], pD["o"]["m2"].to_numpy(float)[memD], pD["o"]["orbit"].to_numpy()[memD], 3)
    frD["mass cells drawn (3 x 3)"] = all_stats(SD, draw_cells(rng, memD, cellsD, 96, n, a.sims), None)
    report_design("D_stored", f"Set D: 96 in-scope orbits drawn from the {len(memD)} in-scope orbits of R3; stored rungs and shares (16 neighbours)", frD, reg_bars("D"), ALT_BARS["D"], md, OUT,
                  ["", f"'mass cells drawn (3 x 3)': {int(round(96 / (len(memD) / 9)))} draws, with replacement, from 9 mass cells of the {len(memD)} in-scope orbits of R3 (16 cells would hold fewer than two orbits each)."])
    slopeD = fit_slope(pD, memD)
    rng = np.random.default_rng([L.SEED, 3])
    frDm = model_frames(pD, memD, 96, LADDER_D, 32, slopeD, a.model_sims, rng)
    report_design("D_model", f"Set D: 96 in-scope orbits drawn from the {len(memD)} in-scope orbits of R3; test-ladder model (eight rungs 0.01 to 0.56, 32 neighbours, exponent {slopeD:.1f})",
                  frDm, reg_bars("D"), ALT_BARS["D"], md, OUT)
    OUT["D_model"]["slope"] = slopeD
    # with every linearly stable orbit of R3 as the pool (what the judge simulated), for comparison
    rng = np.random.default_rng([L.SEED, 4])
    pD_all = dict(pD)
    pD_all["scope"] = np.ones(n, bool)
    frDa = weight_frames(pD_all, draw(rng, np.arange(n), 96, n, a.sims), None, rng, shifts=[0.0])
    report_design("D_stored_all48", "For comparison only: 96 orbits drawn from all 48 orbits of R3 (in scope or not), stored rungs and shares", frDa, reg_bars("D"), [], md, OUT)

    # ------------------------------ C2 --------------------------------------------------------
    pC = make_pool("C2")
    n = pC["E"].n_orb
    memC = np.flatnonzero(pC["scope"])
    rng = np.random.default_rng([L.SEED, 5])
    W = draw(rng, memC, 96, n, a.sims)
    frC = weight_frames(pC, W, None, rng)
    cells = np.full(n, -1)
    cells[memC] = R.mass_cells(pC["o"]["m1"].to_numpy(float)[memC], pC["o"]["m2"].to_numpy(float)[memC], pC["o"]["orbit"].to_numpy()[memC])
    SC = R.Scorer(pC["E"], {PRIMARY: pC["preds"][PRIMARY], COMP: pC["preds"][COMP]}, pC["scope"], pC["extra"], pC["ref"])
    frC["mass cells drawn"] = all_stats(SC, draw_cells(rng, memC, cells, 96, n, a.sims), None)
    frC[TWO] = all_stats(SC, draw_two_stage(rng, memC, 96, n, a.sims), None)
    report_design("C2_stored", f"Set C2: 96 in-scope orbits drawn from the {len(memC)} in-scope orbits of R4; stored rungs and shares (nine rungs, 16 neighbours)", frC, reg_bars("C2"), ALT_BARS["C2"], md, OUT,
                  ["", f"'mass cells drawn': {int(round(96 / (len(memC) / 16)))} draws, with replacement, from the 16 mass cells of the {len(memC)} in-scope orbits of R4."])
    slopeC = fit_slope(pC, memC)
    rng = np.random.default_rng([L.SEED, 6])
    frCm = model_frames(pC, memC, 96, pC["E"].rungs, 32, slopeC, a.model_sims, rng)
    report_design("C2_model_half", f"Set C2: the same orbits; model with the nine stored rungs (half decades, 1e-5 to 1e-1), 32 neighbours, exponent {slopeC:.1f}", frCm, reg_bars("C2"), ALT_BARS["C2"], md, OUT)
    rng = np.random.default_rng([L.SEED, 7])
    frCq = model_frames(pC, memC, 96, LADDER_C2_QUARTER, 32, slopeC, a.model_sims, rng)
    report_design("C2_model_quarter", f"Set C2: the same orbits; model with eleven rungs in quarter decades from 1e-4 to 3.2e-2, 32 neighbours, exponent {slopeC:.1f}", frCq, reg_bars("C2"), ALT_BARS["C2"], md, OUT)
    OUT["C2_model_half"]["slope"] = OUT["C2_model_quarter"]["slope"] = slopeC
    # check of the model: the stored design simulated through the model (16 neighbours, stored rungs)
    rng = np.random.default_rng([L.SEED, 8])
    frCk = model_frames(pC, memC, 96, pC["E"].rungs, 16, slopeC, max(400, a.model_sims // 4), rng, shifts=[0.0])
    OUT["C2_model_check"] = {"what": "model with the stored rungs and 16 neighbours, to compare with the resampling of the stored shares",
                             "model": summarise(frCk["as designed"]), "stored": {k: OUT["C2_stored"]["distribution"][k] for k in ["near_P", "near_C1", "near_C0", "diff_P_C0", "median_x_P", "half_width_x_P"]}}
    md += ["## Check of the share-curve model on C2", "", "The stored design (nine rungs, 16 neighbours) simulated through the model, against the resampling of the stored shares. Medians:", "",
           "| statistic | stored shares | model |", "|---|---|---|"]
    for k in ["near_P", "near_C1", "near_C0", "diff_P_C0", "median_x_P", "half_width_x_P"]:
        md.append(f"| {k} | {f(OUT['C2_stored']['distribution'][k]['median'], 3, True)} | {f(OUT['C2_model_check']['model'][k]['median'], 3, True)} |")
    md.append("")

    # ------------------------------ horizon hypothesis: what the stored half horizon says -------
    # Secondary hypothesis of set D: "the median x of the short-horizon orbits is closer to the
    # in-scope median x at 8,000 periods than at 2,000". The only development proxy is one
    # doubling earlier: 1,000 against 2,000 periods (the in-scope median taken at 2,000).
    m = L.master()
    hz = {}
    md += ["## Horizon hypothesis (secondary, no deciding bar): the only development proxy, 1,000 against 2,000 periods", "",
           "Registered wording: the median x of the short-horizon orbits is closer to the in-scope median x at 8,000 periods than at 2,000. No development orbit of roadmap_case1 has a radius at 8,000 periods. The stored half horizon gives the same comparison one doubling earlier: "
           "distance = abs(median x of the short-horizon orbits - median x of the in-scope orbits at 2,000 periods), at 1,000 and at 2,000 periods; x = log10(rho_50 / P).", "",
           "| set | short-horizon orbits with both radii inside the ladder | median x, short, at 1,000 / 2,000 | median x, in scope, at 2,000 | distance at 1,000 / 2,000 | radius smaller / equal / larger at 2,000 | median change (dex) | proxy verdict |", "|---|---|---|---|---|---|---|---|"]
    for s_ in ["R3", "R4"]:
        g = m[(m.set == s_) & m.short_horizon_only]
        gi = m[(m.set == s_) & m.in_scope & (m.rho50_code == 0)]
        ok = (g.rho50_code == 0) & (g.rho50_code_v2_half == 0)
        if ok.sum() == 0:
            continue
        d = np.log10(g.rho50[ok] / g.rho50_v2_half[ok]).to_numpy()
        x1, x2 = np.log10(g.rho50_v2_half[ok] / g.PE[ok]).to_numpy(), np.log10(g.rho50[ok] / g.PE[ok]).to_numpy()
        m_in = float(np.median(np.log10(gi.rho50 / gi.PE)))
        e = {"n": int(ok.sum()), "n_in_scope": int(len(gi)), "median_x_short_1000": float(np.median(x1)), "median_x_short_2000": float(np.median(x2)), "median_x_in_scope_2000": m_in,
             "distance_1000": abs(float(np.median(x1)) - m_in), "distance_2000": abs(float(np.median(x2)) - m_in),
             "smaller_equal_larger": [int((d < 0).sum()), int((d == 0).sum()), int((d > 0).sum())], "median_delta": float(np.median(d)), "mean_delta": float(d.mean())}
        e["proxy_verdict"] = "closer" if e["distance_2000"] < e["distance_1000"] else "not closer"
        hz[s_] = e
        md.append(f"| {s_} | {e['n']} | {f(e['median_x_short_1000'], 3, True)} / {f(e['median_x_short_2000'], 3, True)} | {f(m_in, 3, True)} | {f(e['distance_1000'])} / {f(e['distance_2000'])} | "
                  f"{e['smaller_equal_larger'][0]} / {e['smaller_equal_larger'][1]} / {e['smaller_equal_larger'][2]} | {f(e['median_delta'], 3, True)} | {e['proxy_verdict']} |")
    md += ["", "With fewer than 20 scored short-horizon orbits the registered hypothesis would be uninformative; the rows above are a proxy on 17 (R3) and 5 (R4) orbits and decide nothing.", ""]
    OUT["horizon_proxy"] = hz

    # ------------------------------ multiplicity ------------------------------------------------
    pj = {"A (three bars)": OUT["A"]["joint"]["as designed"], "A (two bars of the primary)": OUT["A"]["joint_primary_pair"]["as designed"],
          "D (stored ladder)": OUT["D_stored"]["joint"]["as designed"], "D (model)": OUT["D_model"]["joint"]["as designed"],
          "C2 (stored ladder)": OUT["C2_stored"]["joint"]["as designed"], "C2 (model, half decades)": OUT["C2_model_half"]["joint"]["as designed"],
          "C2 (model, quarter decades)": OUT["C2_model_quarter"]["joint"]["as designed"]}
    lo = pj["A (three bars)"] * min(pj["D (stored ladder)"], pj["D (model)"]) * min(pj["C2 (stored ladder)"], pj["C2 (model, half decades)"], pj["C2 (model, quarter decades)"])
    hi = pj["A (three bars)"] * max(pj["D (stored ladder)"], pj["D (model)"]) * max(pj["C2 (stored ladder)"], pj["C2 (model, half decades)"], pj["C2 (model, quarter decades)"])
    pc = {"A (three bars)": OUT["A"]["joint"].get("mass cells drawn"), "C2 (stored ladder)": OUT["C2_stored"]["joint"].get("mass cells drawn")}
    p2 = {"A (three bars)": OUT["A"]["joint"][TWO], "D (stored ladder)": OUT["D_stored"]["joint"][TWO], "C2 (stored ladder)": OUT["C2_stored"]["joint"][TWO]}
    two_all = float(np.prod(list(p2.values())))
    OUT["multiplicity"] = {"deciding_bars_of_the_catalogue_sets": 7, "by_set": {"A": 3, "D": 2, "C2": 2}, "joint_by_set": pj,
                           "all_seven_bars_of_A_D_C2": [lo, hi], "at_least_one_of_seven_fails": [1 - hi, 1 - lo],
                           "joint_with_mass_cells_drawn": pc, "joint_two_stage_by_set": p2, "all_seven_two_stage": two_all,
                           "at_least_one_of_seven_fails_two_stage": 1 - two_all, "generated_sets": "L, H and U: results/112_round3_stats/passmarks_v2.json"}
    md += ["## Multiplicity (catalogue sets)", "", "Seven deciding bars: A three (two of the primary, one orbit-level), D two, C2 two. The sets are simulated independently, so the probabilities multiply. The five bars of the generated sets L, H and U and the multiplicity over all twelve are in `passmarks_v2.md`.", "",
           "| set | probability that all its deciding bars are met, if fresh orbits behave like the development orbits |", "|---|---|"]
    for k, v in pj.items():
        md.append(f"| {k} | {f(v)} |")
    md += ["", f"All seven deciding bars of A, D and C2 met: {f(lo)} to {f(hi)} (the range is over the ladder models of D and C2). At least one of the seven not met: {f(1 - hi)} to {f(1 - lo)}.",
           f"With mass cells drawn in place of single orbits: A {f(pc['A (three bars)'])}, C2 {f(pc['C2 (stored ladder)'])}.",
           f"With the development pool resampled before the sample is drawn, so that the uncertainty of the development estimate enters: A {f(p2['A (three bars)'])}, D {f(p2['D (stored ladder)'])}, C2 {f(p2['C2 (stored ladder)'])}; all seven met {f(two_all)}, at least one not met {f(1 - two_all)}.",
           ""]
    if a.check:
        import json
        ref = json.loads(open(a.check).read())
        worst, n = 0.0, 0
        for key in ["A", "D_stored", "D_model", "C2_stored", "C2_model_half", "C2_model_quarter"]:
            for st, e in ref[key]["distribution"].items():
                for q, v in e.items():
                    worst = max(worst, abs(v - OUT[key]["distribution"][st][q]))
                    n += 1
            for b0, b1 in zip(ref[key]["bars"], OUT[key]["bars"]):
                for v, x in b0.items():
                    if v != "bar":
                        worst = max(worst, abs(x - b1[v]))
                        n += 1
            for v, x in ref[key]["joint"].items():
                worst = max(worst, abs(x - OUT[key]["joint"][v]))
                n += 1
        OUT["check_against_the_run_with_P_equal_to_rho_geo"] = {"file": "copy of results/112_round3_stats/passmarks.json as written on 26 December 2026 with r3_analyse 1.0 (P = rho_geo)",
                                                                "numbers_compared": n, "largest_absolute_difference": worst}
        md += ["## Check against the earlier run with P = rho_geo", "", f"{n} numbers of the designs A, D and C2 (distributions, bar probabilities, joint probabilities) compared with the stored output of the earlier run: largest absolute difference {worst:.1e}.", ""]
        assert worst < 1e-12, worst
    OUT["seconds"] = round(time.time() - t0, 1)
    L.dump(OUT, L.OUT / "passmarks.json")
    (L.OUT / "passmarks.md").write_text("\n".join(md) + "\n")
    print("DEVELOPMENT PHASE, EXPLORATORY: simulated pass marks; nothing here is a test.")
    print("\n".join(md))
    print("seconds", OUT["seconds"])


if __name__ == "__main__":
    sys.exit(main())
