"""Experiment 112, step 7: pass marks after the adversarial reviews of 26 December 2026.

DEVELOPMENT PHASE, EXPLORATORY. Nothing here touches a test orbit and nothing of the family
hpro114 is read. Every simulated sample is drawn from DEVELOPMENT orbits (the stand-in tables of
step 1), and every statistic is computed by the functions of the analysis script
experiments/110_round3_test/r3_analyse.py (version 2.1), so the simulation and the analysis
cannot drift apart.

Why this step exists (notes/15_round3_review_response.md; notes/14_round3_redteam_statistics.md)
  1. Review finding statistics-1: on the ladder of the test, one radius for every orbit may meet
     bars D1 and D2 of set D. The repair keeps D1 and D2 unchanged and adds bar D3: the half width
     of x of P at most 0.80 times the half width of log10 rho_50 of the same orbits. For a single
     radius that ratio is 1. This step gives the probability that P meets D1, D2, D3 and all
     three, and the same for shuffled predictions, for one refitted radius (C0) and for the fixed
     radius C3, on
        (a) the stored rungs and shares of set R3 (16 neighbours);
        (b) the test ladder (eight rungs 0.01 to 0.562, 32 neighbours) with the share-curve model
            of step 4: share = 1 / (1 + (rho / centre)^s), centre = the stored radius;
        (c) the same ladder with the centre of every orbit refitted by maximum likelihood on its
            stored counts under one common exponent (the reviewer's model: the stored radius of
            12 of the 26 orbits was read across a half-decade gap and lies too low).
     Each with the plain draw and with the two-stage draw (the development pool is resampled
     before the sample is drawn).
  2. The same review asks for two-stage figures of the rules with no skill for every set, where
     the protocol had quoted the plain draw only. This step gives them for A, D, C2, L and H.

Designs: A 143 linearly stable and 80 linearly unstable orbits by band; D and C2 96 in-scope
orbits; L and H 64. Seeds: sequence [20261232, 200 + k]. Nothing of experiment 112 written
before is overwritten.

Writes results/112_round3_stats/passmarks_v3.json, passmarks_v3.md.
Run from the campaign folder (15 seconds on the campaign's machine, one process):
    .env/bin/python experiments/112_round3_stats/st07_repair_passmarks.py
"""
from __future__ import annotations

import argparse
import sys
import time

import numpy as np
import pandas as pd

import st_lib as L
import st04_passmarks as S4
import st05_passmarks_generated as S5

R = L.R
PRIMARY, COMP, SINGLE = R.PRIMARY, R.COMPARATOR, R.SINGLE
VERSIONS = ("P", "P shuffled", "C0 in the place of P", "C3 in the place of P")


def bars_of(name):
    return [(b["id"], b["statistic"], b["op"], b["value"]) for b in R.REGISTERED[name]["bars"]] + \
        ([(R.REGISTERED[name]["orbit_level_bar"]["id"], R.REGISTERED[name]["orbit_level_bar"]["statistic"],
           R.REGISTERED[name]["orbit_level_bar"]["op"], R.REGISTERED[name]["orbit_level_bar"]["value"])] if R.REGISTERED[name].get("orbit_level_bar") else [])


def met(values, op, bar):
    v = np.asarray(values, float)
    with np.errstate(invalid="ignore"):
        return (v >= bar) if op == ">=" else (v <= bar)


def table(frames, bars):
    """{version: {bar id: probability, "all": probability}}; a statistic without a value counts as not met."""
    out = {}
    for v, df in frames.items():
        ok = np.ones(len(df), bool)
        e = {}
        for bid, stat, op, val in bars:
            m = met(df[stat].to_numpy(float), op, val)
            e[bid] = float(m.mean())
            ok &= m
        e["all"] = float(ok.mean())
        out[v] = e
    return out


# ----------------------------------------------------------------------------------------------
# samples given explicitly (set D: the ratio statistic of bar D3 is needed for every version)
# ----------------------------------------------------------------------------------------------
def one_sample(E, pp, pc, c3, ref, rng):
    """Bar statistics of one sample for the four versions."""
    n = E.n_orb
    sc = np.ones(n, bool)
    W1 = np.ones((1, n))
    out = {}
    S = R.Scorer(E, {PRIMARY: pp, COMP: pc}, sc, None, ref)
    out["P"] = {k: float(v[0]) for k, v in S.bar_statistics(W1).items()}
    out["P shuffled"] = {k: float(v[0]) for k, v in R.Scorer(E, {PRIMARY: pp[rng.permutation(n)], COMP: pc}, sc, None, ref).bar_statistics(W1).items()}
    cut = float(S.best_cut(W1)[0])
    out["C0 in the place of P"] = {k: float(v[0]) for k, v in R.Scorer(E, {PRIMARY: np.full(n, cut), COMP: pc}, sc, None, ref).bar_statistics(W1).items()}
    out["C3 in the place of P"] = {k: float(v[0]) for k, v in R.Scorer(E, {PRIMARY: np.full(n, float(c3)), COMP: pc}, sc, None, ref).bar_statistics(W1).items()}
    return out


def explicit(pool, members, n, sims, rng, two_stage, ladder=None, centres=None, slope=None, n_neigh=32):
    """Simulated samples of n orbits drawn from `members` of the pool. ladder None: the stored
    rungs and shares of the drawn orbits. Otherwise the share-curve model on `ladder` with the
    given centre per orbit of the pool and exponent `slope`."""
    E0 = pool["E"]
    members = np.asarray(members)
    c3 = float(R.REGISTERED["D"]["c3"])
    rows = {v: [] for v in VERSIONS}
    for _ in range(sims):
        src = rng.choice(members, size=len(members), replace=True) if two_stage else members
        pick = rng.choice(src, size=n, replace=True)
        if ladder is None:
            E = R.Engine(E0.rungs, E0.share[pick])
        else:
            p = 1.0 / (1.0 + (ladder[None, :] / centres[pick][:, None]) ** slope)
            E = R.Engine(ladder, rng.binomial(n_neigh, p) / n_neigh)
        st = one_sample(E, pool["preds"][PRIMARY][pick], pool["preds"][COMP][pick], c3, None, rng)
        for v in VERSIONS:
            rows[v].append(st[v])
    return {v: pd.DataFrame(r) for v, r in rows.items()}


def refit_centres(pool, members):
    """One common exponent s and one centre per orbit of share = 1 / (1 + (rho / centre)^s), by
    maximum likelihood on the stored counts of the member orbits (centres on a grid of 600 points
    in log rho from 0.02 to 0.4, exponents from 2 to 20 in steps of 0.25). Returns (s, the range of
    s within 1.92 log-likelihood units, centres as an array over the pool with NaN elsewhere)."""
    E = pool["E"]
    lg = np.linspace(np.log(0.02), np.log(0.4), 600)
    data = []
    for i in members:
        mk = E.meas[i]
        nn = pool["ncount"][i, mk]
        data.append((np.log(E.rungs[mk]), np.round(E.share[i, mk] * nn), nn))

    def profile(s):
        tot, cen = 0.0, []
        for lr, k, nn in data:
            p = np.clip(1.0 / (1.0 + np.exp(s * (lr[None, :] - lg[:, None]))), 1e-9, 1 - 1e-9)
            ll = (k * np.log(p) + (nn - k) * np.log(1 - p)).sum(axis=1)
            j = int(ll.argmax())
            tot += float(ll[j])
            cen.append(float(np.exp(lg[j])))
        return tot, np.array(cen)
    grid = np.arange(2.0, 20.01, 0.25)
    ll = np.array([profile(s)[0] for s in grid])
    s_best = float(grid[int(ll.argmax())])
    inside = grid[ll >= ll.max() - 1.92]
    centres = np.full(E.n_orb, np.nan)
    centres[np.asarray(members)] = profile(s_best)[1]
    return s_best, [float(inside.min()), float(inside.max())], centres


# ----------------------------------------------------------------------------------------------
# samples given as weights (sets A, C2, L, H: the bars there need no ratio statistic)
# ----------------------------------------------------------------------------------------------
def weight_versions(pool, W, Wx, c3, rng):
    S = R.Scorer(pool["E"], {PRIMARY: pool["preds"][PRIMARY], COMP: pool["preds"][COMP]}, pool["scope"], pool.get("extra"), pool.get("ref"))
    stable = ~pool["extra"] if pool.get("extra") is not None else np.ones(pool["E"].n_orb, bool)
    p3 = np.where(stable, float(c3), 0.0)
    S3 = R.Scorer(pool["E"], {PRIMARY: p3, COMP: pool["preds"][COMP]}, pool["scope"], pool.get("extra"), pool.get("ref"))
    return {"P": S4.all_stats(S, W, Wx), "P shuffled": S4.shuffled_stats(pool, S, W, Wx, rng),
            "C0 in the place of P": S4.c0_as_primary_stats(S, W, Wx), "C3 in the place of P": S4.all_stats(S3, W, Wx)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sims", type=int, default=4000)
    ap.add_argument("--model-sims", type=int, default=2000)
    a = ap.parse_args()
    t0 = time.time()
    f = L.fmt
    print("DEVELOPMENT PHASE, EXPLORATORY: pass marks after the reviews; development orbits only; nothing here is a test; nothing of hpro114 is read.")
    OUT = {"status": "DEVELOPMENT PHASE, exploratory", "sims": a.sims, "model_sims": a.model_sims, "seed": L.SEED,
           "analysis_script": R.VERSION, "registered_bars": {k: [list(b) for b in bars_of(k)] for k in R.REGISTERED}}
    md = ["# Experiment 112: pass marks after the adversarial reviews (DEVELOPMENT PHASE, EXPLORATORY)", "",
          f"Written by `experiments/112_round3_stats/st07_repair_passmarks.py` with `r3_analyse.py` ({R.VERSION}). Label v2. P = PE = min(rho_geo, 1.41 / E_perp); "
          "C0 = one radius refitted on every simulated sample; C3 = one radius fixed from development data; 'P shuffled' = the predictions of P permuted among the orbits of the sample.",
          "Every simulated sample is drawn from development orbits, so every probability assumes that fresh orbits behave like the development orbits of the family. "
          "'Two-stage draw': the development pool is resampled with replacement before the sample is drawn, so that the uncertainty of the development estimate enters.", ""]

    # ------------------------------ set D: three bars -----------------------------------------
    pD = S4.make_pool("D")
    memD = np.flatnonzero(pD["scope"])
    barsD = bars_of("D")
    slope4 = S4.fit_slope(pD, memD)
    s_fit, s_range, cen_fit = refit_centres(pD, memD)
    cen_stored = pD["E"].rho50.copy()
    lr_st, lr_fit = np.log10(cen_stored[memD]), np.log10(cen_fit[memD])
    hw = lambda v: float((np.percentile(v, 84) - np.percentile(v, 16)) / 2)      # noqa: E731
    xP_st = lr_st - np.log10(pD["preds"][PRIMARY][memD])
    xP_fit = lr_fit - np.log10(pD["preds"][PRIMARY][memD])
    OUT["D_development_values"] = {
        "in_scope_orbits": int(len(memD)), "exponent_step_4_model": slope4, "exponent_refitted": s_fit, "exponent_refitted_range": s_range,
        "half_width_log10_radius_stored": hw(lr_st), "half_width_log10_radius_refitted_centres": hw(lr_fit),
        "median_log10_refitted_over_stored": float(np.median(lr_fit - lr_st)),
        "x_of_P_stored": {"median": float(np.median(xP_st)), "half_width": hw(xP_st), "ratio_to_the_half_width_of_the_radii": hw(xP_st) / hw(lr_st)},
        "x_of_P_refitted_centres": {"median": float(np.median(xP_fit)), "half_width": hw(xP_fit), "ratio_to_the_half_width_of_the_radii": hw(xP_fit) / hw(lr_fit)}}
    d = OUT["D_development_values"]
    md += ["## Set D: the three bars D1, D2 and D3", "",
           f"Development values on the {len(memD)} in-scope orbits of R3. Stored radii: half width of log10 rho_50 {f(d['half_width_log10_radius_stored'])}; x of P: median {f(d['x_of_P_stored']['median'], 3, True)}, "
           f"half width {f(d['x_of_P_stored']['half_width'])}, ratio {f(d['x_of_P_stored']['ratio_to_the_half_width_of_the_radii'])}. "
           f"Centres refitted (common exponent {s_fit:g}, range {s_range[0]:g} to {s_range[1]:g}; median shift {f(d['median_log10_refitted_over_stored'], 3, True)} dex): half width of log10 radius {f(d['half_width_log10_radius_refitted_centres'])}; "
           f"x of P: median {f(d['x_of_P_refitted_centres']['median'], 3, True)}, half width {f(d['x_of_P_refitted_centres']['half_width'])}, ratio {f(d['x_of_P_refitted_centres']['ratio_to_the_half_width_of_the_radii'])}.", "",
           "Bars: D1 abs(median x) of P at most 0.15; D2 half width of x of P at most 0.14; D3 half width of x of P at most 0.80 times the half width of log10 rho_50 of the same orbits. "
           "Probability that the bar is met, 96 in-scope orbits per sample:", "",
           "| ladder and model | draw | in the place of P | D1 | D2 | D3 | D1 and D2 (the bars before the repair) | all three | median of the ratio of D3 |", "|---|---|---|---|---|---|---|---|---|"]
    OUT["D"] = {}
    plan = [("stored rungs and shares (16 neighbours)", None, None, None, a.sims),
            (f"test ladder, model of step 4: centre = stored radius, exponent {slope4:g}", S4.LADDER_D, cen_stored, slope4, a.model_sims),
            (f"test ladder, centres refitted, common exponent {s_fit:g}", S4.LADDER_D, cen_fit, s_fit, a.model_sims)]
    k = 0
    for title, ladder, cen, slope, sims in plan:
        for two in (False, True):
            rng = np.random.default_rng([L.SEED, 200 + k])
            k += 1
            fr = explicit(pD, memD, 96, sims, rng, two, ladder, cen, slope)
            tb = table(fr, barsD)
            key = f"{title} | {'two-stage draw' if two else 'plain draw'}"
            OUT["D"][key] = {"sims": sims, "probabilities": tb,
                             "D1_and_D2": {v: float((met(fr[v]["abs_median_x_P"], "<=", 0.15) & met(fr[v]["half_width_x_P"], "<=", 0.14)).mean()) for v in fr},
                             "median_ratio": {v: float(np.nanmedian(fr[v]["ratio_half_width_x_P_to_radii"])) for v in fr},
                             "median_half_width_log10_rho50": float(np.nanmedian(fr["P"]["half_width_log10_rho50_same_orbits"]))}
            for v in VERSIONS:
                md.append(f"| {title} | {'two-stage' if two else 'plain'} | {v} | {f(tb[v]['D1'])} | {f(tb[v]['D2'])} | {f(tb[v]['D3'])} | {f(OUT['D'][key]['D1_and_D2'][v])} | {f(tb[v]['all'])} | {f(OUT['D'][key]['median_ratio'][v])} |")
            print(f"D | {key}: all three bars: " + "; ".join(f"{v} {tb[v]['all']:.3f}" for v in VERSIONS) + " | D1 and D2 only: " + "; ".join(f"{v} {OUT['D'][key]['D1_and_D2'][v]:.3f}" for v in VERSIONS))
    md += ["", "For C0 and C3 the ratio of D3 is 1 on every sample, by construction: no single radius can meet D3.", ""]

    # ------------------------------ two-stage figures for the rules with no skill ---------------
    md += ["## Rules with no skill, plain and two-stage draw (sets A, C2, L, H)", "",
           "Probability that each bar, and every bar of the set, is met when something else stands in the place of P.", "",
           "| set and pool | draw | in the place of P | " + "bars | all bars of the set |", "|---|---|---|---|---|"]
    OUT["no_skill"] = {}
    # A
    pA = S4.make_pool("A")
    n = pA["E"].n_orb
    st = pA["stratum"]
    for two in (False, True):
        rng = np.random.default_rng([L.SEED, 220 + int(two)])
        dr = S4.draw_two_stage if two else S4.draw
        W = sum(dr(rng, np.flatnonzero((st == b) & ~pA["extra"]), q, n, a.sims) for b, q in S4.QUOTA_A.items())
        Wx = sum(dr(rng, np.flatnonzero((st == b) & pA["extra"]), q, n, a.sims) for b, q in S4.QUOTA_A_UNSTABLE.items())
        fr = weight_versions(pA, W, Wx, R.REGISTERED["A"]["c3"], rng)
        tb = table(fr, bars_of("A"))
        OUT["no_skill"][f"A | {'two-stage' if two else 'plain'}"] = tb
        for v in VERSIONS:
            md.append(f"| A (opened family, by band) | {'two-stage' if two else 'plain'} | {v} | " + "; ".join(f"{b[0]} {f(tb[v][b[0]])}" for b in bars_of("A")) + f" | {f(tb[v]['all'])} |")
    # C2
    pC = S4.make_pool("C2")
    memC = np.flatnonzero(pC["scope"])
    for two in (False, True):
        rng = np.random.default_rng([L.SEED, 230 + int(two)])
        W = (S4.draw_two_stage if two else S4.draw)(rng, memC, 96, pC["E"].n_orb, a.sims)
        fr = weight_versions(dict(pC, extra=None), W, None, R.REGISTERED["C2"]["c3"], rng)
        tb = table(fr, bars_of("C2"))
        OUT["no_skill"][f"C2 | {'two-stage' if two else 'plain'}"] = tb
        for v in VERSIONS:
            md.append(f"| C2 (R4, 42 in scope, stored ladder) | {'two-stage' if two else 'plain'} | {v} | " + "; ".join(f"{b[0]} {f(tb[v][b[0]])}" for b in bars_of("C2")) + f" | {f(tb[v]['all'])} |")
    # L and H
    pL, pH = S5.make_pool("L"), S5.make_pool("H")
    memL = np.flatnonzero(pL["scope"])
    memLs = np.flatnonzero(pL["scope"] & (pL["o"]["half"] == "scoring").to_numpy())
    memH = np.flatnonzero(pH["scope"])
    kk = 0
    for label, des, pool, mem in (("L (all 55 Lagrange development orbits)", "L", pL, memL), ("L (the 24 not used for tuning)", "L", pL, memLs),
                                  ("H (53 hier114 development orbits)", "H", pH, memH)):
        sc = np.zeros(pool["E"].n_orb, bool)
        sc[mem] = True
        pl = dict(pool, scope=sc, extra=None)
        for two in (False, True):
            rng = np.random.default_rng([L.SEED, 240 + kk])
            kk += 1
            W = (S4.draw_two_stage if two else S4.draw)(rng, mem, 64, pool["E"].n_orb, a.sims)
            fr = weight_versions(pl, W, None, R.REGISTERED[des]["c3"], rng)
            tb = table(fr, bars_of(des))
            OUT["no_skill"][f"{label} | {'two-stage' if two else 'plain'}"] = tb
            for v in VERSIONS:
                md.append(f"| {label} | {'two-stage' if two else 'plain'} | {v} | " + "; ".join(f"{b[0]} {f(tb[v][b[0]])}" for b in bars_of(des)) + f" | {f(tb[v]['all'])} |")
    md.append("")

    # ------------------------------ multiplicity with thirteen bars -------------------------------
    two = {"A": OUT["no_skill"]["A | two-stage"]["P"]["all"],
           "D (stored ladder)": OUT["D"]["stored rungs and shares (16 neighbours) | two-stage draw"]["probabilities"]["P"]["all"],
           "D (test ladder, model of step 4)": [v for k_, v in OUT["D"].items() if "model of step 4" in k_ and "two-stage" in k_][0]["probabilities"]["P"]["all"],
           "D (test ladder, centres refitted)": [v for k_, v in OUT["D"].items() if "centres refitted" in k_ and "two-stage" in k_][0]["probabilities"]["P"]["all"],
           "C2": OUT["no_skill"]["C2 | two-stage"]["P"]["all"],
           "L (all 55)": OUT["no_skill"]["L (all 55 Lagrange development orbits) | two-stage"]["P"]["all"],
           "L (the 24)": OUT["no_skill"]["L (the 24 not used for tuning) | two-stage"]["P"]["all"],
           "H": OUT["no_skill"]["H (53 hier114 development orbits) | two-stage"]["P"]["all"]}
    dvals = [two["D (stored ladder)"], two["D (test ladder, model of step 4)"], two["D (test ladder, centres refitted)"]]
    lo = two["A"] * min(dvals) * two["C2"] * two["L (the 24)"] * two["H"]
    hi = two["A"] * max(dvals) * two["C2"] * two["L (all 55)"] * two["H"]
    OUT["multiplicity"] = {"deciding_bars": {"A": 3, "D": 3, "C2": 2, "L": 2, "H": 1, "U": 2, "total": 13}, "two_stage_all_bars_of_a_set": two,
                           "all_eleven_bars_of_the_seen_families_two_stage": [lo, hi],
                           "note": "product over the sets: it assumes that the outcomes of the sets are independent, which they are not (the family of D is a slice of the family of H; candidate i of U has the mass ratios of candidate i of H)"}
    md += ["## All bars of a set, and of the five sets from seen families (two-stage draw)", "",
           "| set | probability that P meets every bar of the set |", "|---|---|"] + [f"| {k_} | {f(v)} |" for k_, v in two.items()] + \
          ["", f"All eleven bars of the five sets A, D, C2, L and H: {f(lo)} to {f(hi)} (the range is over the three models of D and the two pools of L). The product assumes independent sets; "
               "the sets are not independent (the family of D is a slice of the family of H), so the figure is a guide and not a probability with a known error.", ""]
    OUT["seconds"] = round(time.time() - t0, 1)
    L.dump(OUT, L.OUT / "passmarks_v3.json")
    (L.OUT / "passmarks_v3.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    print("seconds", OUT["seconds"])


if __name__ == "__main__":
    sys.exit(main())
