"""Experiment 112, step 5: simulated pass marks for the three generated sets L, H and U.

DEVELOPMENT PHASE, EXPLORATORY. Nothing here touches a test orbit, and nothing of the family
hpro114 (set U) is read, computed or printed: set U is simulated with DEVELOPMENT orbits of other
families standing in for it. A fresh test sample is simulated by drawing development orbits with
replacement; every statistic is computed by the functions of the analysis script
experiments/110_round3_test/r3_analyse.py.

Pools (in-scope development orbits; label v2, 2,000 periods, 32 neighbours per rung)
  L, all 55        the Lagrange development set (48 draws of experiment 113, 7 pilot orbits of
                   experiment 111). The cap constant 1.41 was tuned on 24 of them and the form of
                   the cap was chosen with all of them in view: not out of sample.
  L, scoring half  the 24 draws on which 1.41 was not tuned (out of sample for the constant).
  H                the 53 orbits of the hier114 development set (experiment 116; nothing tuned).
  U stand-ins      (a) hier114, all 53; (b) hier114 with X at least 2.5 (33 orbits; set U has X
                   from 3 to 9); (c) hier114 with X from 4 to 8 (18 orbits; rho_geo too generous
                   by a factor of about 1.7 on every one); (d) Lagrange, all 55 (a family with a
                   wide spread of radii, on which the rule beats one radius).

Design simulated: 64 in-scope orbits per set (the quota of the selection rule), stored rungs and
shares. Versions scored on the same samples: P as computed; the development pool resampled before
the sample is drawn (two-stage draw); P shuffled among the orbits of the sample; one refitted
radius (C0) in the place of P; the fixed radius C3 of the set in the place of P; C1 and rho_geo
without the cap in the place of P; P multiplied by 10^delta (a wrong level: delta = +0.2 and +0.3
bracket "too generous by a factor 1.7").

Writes results/112_round3_stats/passmarks_v2.json, passmarks_v2.md. Seeds: [20261232, 100 + k].
Run from the campaign folder (about 2 minutes, one process):
    .env/bin/python experiments/112_round3_stats/st05_passmarks_generated.py
"""
from __future__ import annotations

import argparse
import json
import sys
import time

import numpy as np
import pandas as pd

import st_lib as L
import st04_passmarks as S4

R = L.R
PRIMARY, COMP, UNC = R.PRIMARY, R.COMPARATOR, R.UNCAPPED
SHIFTS = [-0.3, -0.2, -0.1, 0.1, 0.2, 0.3]
N_TEST = 64
TWO = "two-stage draw"
# bars looked at besides the registered ones (not registered)
ALT = {
    "L": [("abs_median_x_P", "<=", 0.10), ("abs_median_x_P", "<=", 0.15), ("abs_median_x_P", "<=", 0.25), ("abs_median_x_P", "<=", 0.30),
          ("diff_P_C0", ">", 0.0), ("diff_P_C0", ">=", 0.01), ("diff_P_C0", ">=", 0.02), ("diff_P_C0", ">=", 0.05), ("diff_P_C0", ">=", 0.08), ("half_width_x_P", "<=", 0.30), ("half_width_x_P", "<=", 0.35), ("diff_P_C1", ">=", 0.0)],
    "H": [("abs_median_x_P", "<=", 0.15), ("abs_median_x_P", "<=", 0.20), ("abs_median_x_P", "<=", 0.30), ("diff_P_C0", ">", 0.0), ("diff_P_C0", ">=", 0.03),
          ("diff_P_C0", ">=", -0.05), ("half_width_x_P", "<=", 0.25), ("half_width_x_P", "<=", 0.30)],
    "U": [("abs_median_x_P", "<=", 0.20), ("abs_median_x_P", "<=", 0.25), ("abs_median_x_P", "<=", 0.35), ("diff_P_C0", ">", 0.0), ("diff_P_C0", ">=", 0.05),
          ("half_width_x_P", "<=", 0.25), ("half_width_x_P", "<=", 0.30), ("spread_log10_rho50", ">=", 0.5)],
}


def make_pool(name):
    o, s = L.stand_in(name)
    o, s = R.normalise_tables(o, s)
    ids = o["orbit"].tolist()
    rungs, share, ncount = R.share_matrix(ids, s)
    E = R.Engine(rungs, share)
    stable = o["linearly_stable"].to_numpy()
    preds = {}
    for c in [PRIMARY, COMP, UNC]:
        p = o[c].to_numpy(float).copy()
        p[~stable] = 0.0
        preds[c] = p
    return {"name": name, "o": o, "E": E, "ncount": ncount, "scope": o["in_scope"].to_numpy(), "extra": ~stable, "preds": preds, "ref": None}


def stats(S, W):
    st = S4.all_stats(S, W, None)
    st["spread_log10_rho50"] = S.radius_spread(W)
    return st


def frames(pool, members, c3, sims, rng):
    """Every version on the same simulated samples (members: indices of the pool that are drawn)."""
    E, n = pool["E"], pool["E"].n_orb
    pp, pc = pool["preds"][PRIMARY], pool["preds"][COMP]
    sc = np.zeros(n, bool)
    sc[members] = True
    pl = dict(pool, scope=sc)

    def scorer(p):
        return R.Scorer(E, {PRIMARY: p, COMP: pc}, sc, None, None)
    S = scorer(pp)
    W = S4.draw(rng, members, N_TEST, n, sims)
    fr = {"as designed": stats(S, W), TWO: stats(S, S4.draw_two_stage(rng, members, N_TEST, n, sims))}
    sh = S4.shuffled_stats(pl, S, W, None, rng)
    sh["spread_log10_rho50"] = fr["as designed"]["spread_log10_rho50"].to_numpy()
    fr["P shuffled"] = sh
    c0 = S4.c0_as_primary_stats(S, W, None)
    c0["spread_log10_rho50"] = fr["as designed"]["spread_log10_rho50"].to_numpy()
    fr["C0 in the place of P"] = c0
    fr["C3 in the place of P"] = stats(scorer(np.full(n, float(c3))), W)
    fr["C1 in the place of P"] = stats(scorer(pc), W)
    fr["rho_geo without the cap in the place of P"] = stats(scorer(pool["preds"][UNC]), W)
    for d in SHIFTS:
        fr[f"P x 10^{d:+.1f}"] = stats(scorer(pp * 10.0 ** d), W)
    return fr


def bars_of(design):
    return [(b["statistic"], b["op"], b["value"], b.get("role")) for b in design["bars"]]


def met(df, bar, min_spread=None):
    ok = S4.met(df, bar[:3])
    if min_spread is not None and len(bar) > 3 and bar[3] == "second":
        ok = ok & (df["spread_log10_rho50"].to_numpy(float) >= min_spread)
    return ok


def outcome(df, bars, min_spread=None, level_only=False):
    """Shares of simulated samples by verdict of the set: met / level only / not met."""
    lev = np.ones(len(df), bool)
    al = np.ones(len(df), bool)
    for b in bars:
        m = met(df, b, min_spread)
        al &= m
        if b[3] == "level":
            lev &= m
    out = {"met": float(al.mean())}
    if level_only:
        out["level only"] = float((lev & ~al).mean())
        out["not met"] = float((~lev).mean())
    else:
        out["not met"] = float((~al).mean())
    return out


def report(key, title, fr, design, alt, md, OUT, note=""):
    f = L.fmt
    bars = bars_of(design)
    ms = design.get("min_spread_for_second_bar")
    lo = bool(design.get("level_only_outcome"))
    sm = S4.summarise(fr["as designed"])
    vers = list(fr)
    OUT[key] = {"title": title, "sims": int(len(fr["as designed"])), "distribution": sm, "distribution_two_stage": S4.summarise(fr[TWO]),
                "bars": [{"bar": f"{b[0]} {b[1]} {b[2]}", "role": b[3], **{v: float(met(fr[v], b, ms).mean()) for v in vers if b[0] in fr[v].columns}} for b in bars],
                "outcome": {v: outcome(fr[v], bars, ms, lo) for v in vers},
                "alternative_bars": [{"bar": f"{b[0]} {b[1]} {b[2]}", **{v: float(S4.met(fr[v], b).mean()) for v in vers[:7] if b[0] in fr[v].columns}} for b in alt]}
    md += [f"## {title}", "", f"{len(fr['as designed'])} simulated samples of {N_TEST} in-scope orbits." + (" " + note if note else ""), "",
           "| statistic | 5 % | 15 % | median | 85 % | 95 % | median, two-stage draw | 5 %, two-stage draw | 95 %, two-stage draw |", "|---|---|---|---|---|---|---|---|---|"]
    s2 = OUT[key]["distribution_two_stage"]
    for st in ["near_pairs", "near_P", "near_C1", "near_C0", "diff_P_C1", "diff_P_C0", "median_x_P", "abs_median_x_P", "half_width_x_P", "median_x_C1", "spread_log10_rho50"]:
        if st in sm:
            e, e2 = sm[st], s2[st]
            sg = st.startswith(("diff", "median"))
            md.append(f"| {st} | {f(e['p05'], 3, sg)} | {f(e['p15'], 3, sg)} | {f(e['median'], 3, sg)} | {f(e['p85'], 3, sg)} | {f(e['p95'], 3, sg)} | {f(e2['median'], 3, sg)} | {f(e2['p05'], 3, sg)} | {f(e2['p95'], 3, sg)} |")
    md += ["", "Probability of meeting each registered bar. Columns: the design as simulated; then the same samples with something else in the place of P.", "",
           "| bar | " + " | ".join(vers) + " |", "|---|" + "---|" * len(vers)]
    for e in OUT[key]["bars"]:
        md.append(f"| {e['bar']} ({e['role']})" + (f", and a spread of the radii of at least {ms} decades" if ms is not None and e["role"] == "second" else "") + " | " + " | ".join(f(e.get(v), 3) for v in vers) + " |")
    for oc in (["met", "level only", "not met"] if lo else ["met", "not met"]):
        md.append(f"| verdict of the set: {oc} | " + " | ".join(f(OUT[key]["outcome"][v][oc], 3) for v in vers) + " |")
    md += ["", "Other bars that were looked at (not registered):", "", "| bar | " + " | ".join(vers[:7]) + " |", "|---|" + "---|" * 7]
    for e in OUT[key]["alternative_bars"]:
        md.append(f"| {e['bar']} | " + " | ".join(f(e.get(v), 3) for v in vers[:7]) + " |")
    md.append("")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sims", type=int, default=4000)
    a = ap.parse_args()
    t0 = time.time()
    f = L.fmt
    print("DEVELOPMENT PHASE, EXPLORATORY: simulated pass marks for the generated sets; nothing here is a test; nothing of hpro114 is read.")
    REG = R.REGISTERED
    OUT = {"status": "DEVELOPMENT PHASE, exploratory", "sims": a.sims, "seed": L.SEED, "n_test": N_TEST,
           "registered_bars": {k: [list(b) for b in bars_of(REG[k])] for k in ("L", "H", "U")},
           "c3": {k: REG[k]["c3"] for k in REG}}
    md = ["# Experiment 112: simulated pass marks for the generated sets L, H and U (DEVELOPMENT PHASE, EXPLORATORY)", "",
          "Written by `experiments/112_round3_stats/st05_passmarks_generated.py`. Label v2. Primary P = PE = min(rho_geo, 1.41 / E_perp); C1 = rho_S2; C0 = one radius refitted on every simulated sample; C3 = one radius fixed from development data.",
          "Every simulated sample is drawn from development orbits, so every probability assumes that fresh orbits behave like the development orbits named in the heading. **Nothing of the family hpro114 (set U) was read or computed: set U is simulated with development orbits of other families.**",
          "Statistic names: `near_*` share of near pairs right; `diff_P_C1`, `diff_P_C0` differences of those shares; `median_x_P` median of x = log10(measured rho_50 / P); `half_width_x_P` half of the 16 % to 84 % range of x; `spread_log10_rho50` the 16 % to 84 % range of log10 of the measured radii.",
          "'Two-stage draw': the development pool is resampled with replacement before the sample is drawn, so that the uncertainty of the development estimate enters.", ""]
    pL, pH = make_pool("L"), make_pool("H")
    oL, oH = pL["o"], pH["o"]
    memL = np.flatnonzero(pL["scope"])
    memLs = np.flatnonzero(pL["scope"] & (oL["half"] == "scoring").to_numpy())
    memH = np.flatnonzero(pH["scope"])
    X = oH["X"].to_numpy(float)
    memH25 = np.flatnonzero(pH["scope"] & (X >= 2.5))
    memH48 = np.flatnonzero(pH["scope"] & (X >= 4.0))
    plan = [
        ("L_all", "L", pL, memL, REG["L"], "Set L: drawn from all 55 Lagrange development orbits", "Not out of sample: 1.41 was tuned on 24 of these orbits."),
        ("L_scoring", "L", pL, memLs, REG["L"], "Set L: drawn from the 24 Lagrange orbits of the scoring half", "Out of sample for the constant 1.41; a pool of 24."),
        ("H", "H", pH, memH, REG["H"], "Set H: drawn from the 53 orbits of the hier114 development set", "Nothing was tuned on these orbits."),
        ("U_like_H", "U", pH, memH, REG["U"], "Set U, stand-in (a): the 53 hier114 development orbits", "A stand-in, not the family."),
        ("U_like_H_X_from_2.5", "U", pH, memH25, REG["U"], f"Set U, stand-in (b): the {len(memH25)} hier114 development orbits with X at least 2.5", "A stand-in, not the family."),
        ("U_like_H_X_from_4", "U", pH, memH48, REG["U"], f"Set U, stand-in (c): the {len(memH48)} hier114 development orbits with X from 4 to 8 (rho_geo too generous by a factor of about 1.7)", "A stand-in, not the family."),
        ("U_like_L", "U", pL, memL, REG["U"], "Set U, stand-in (d): the 55 Lagrange development orbits", "A stand-in, not the family. The cap was tuned on this family; on a family not seen the cap constant has no such advantage."),
    ]
    for k, (key, des, pool, mem, design, title, note) in enumerate(plan):
        rng = np.random.default_rng([L.SEED, 100 + k])
        fr = frames(pool, mem, design["c3"], a.sims, rng)
        report(key, title, fr, design, ALT[des], md, OUT, note)
        OUT[key]["pool"] = int(len(mem))
        OUT[key]["design"] = des
        print(f"{key}: pool {len(mem)}; outcome as designed {OUT[key]['outcome']['as designed']}; two-stage {OUT[key]['outcome'][TWO]}")

    # ---- summary for set U: what each outcome means, and what the three no-skill rules score ------
    md += ["## Set U: summary over the stand-ins", "",
           "Verdict of set U: 'met' = U1 and U2 met (\"the rule transfers to a family not seen\"); 'level only' = U1 met, U2 not met or not testable; 'not met' = U1 not met (\"does not transfer\").", "",
           "| stand-in | version | met | level only | not met |", "|---|---|---|---|---|"]
    for key in ["U_like_H", "U_like_H_X_from_2.5", "U_like_H_X_from_4", "U_like_L"]:
        for v in ["as designed", TWO, "C3 in the place of P", "P shuffled", "C0 in the place of P", "P x 10^+0.2", "P x 10^+0.3", "rho_geo without the cap in the place of P"]:
            e = OUT[key]["outcome"][v]
            md.append(f"| {key} | {v} | {f(e['met'])} | {f(e['level only'])} | {f(e['not met'])} |")
    md.append("")

    # ---- multiplicity ---------------------------------------------------------------------------
    old = json.loads((L.OUT / "passmarks.json").read_text())
    two = old["multiplicity"]["joint_two_stage_by_set"]
    plain = old["multiplicity"]["joint_by_set"]
    pa, pd_, pc = two["A (three bars)"], two["D (stored ladder)"], two["C2 (stored ladder)"]
    seen2 = {k: pa * pd_ * pc * OUT[lk]["outcome"][TWO]["met"] * OUT["H"]["outcome"][TWO]["met"] for k, lk in (("L from all 55", "L_all"), ("L from the scoring half", "L_scoring"))}
    seen1 = {k: plain["A (three bars)"] * min(plain["D (stored ladder)"], plain["D (model)"]) * min(plain["C2 (stored ladder)"], plain["C2 (model, half decades)"]) *
             OUT[lk]["outcome"]["as designed"]["met"] * OUT["H"]["outcome"]["as designed"]["met"] for k, lk in (("L from all 55", "L_all"), ("L from the scoring half", "L_scoring"))}
    OUT["multiplicity"] = {
        "deciding_bars": {"A": 3, "D": 2, "C2": 2, "L": 2, "H": 1, "U": 2, "total": 12},
        "two_stage_by_set": {"A (three bars)": pa, "D": pd_, "C2": pc, "L (all 55)": OUT["L_all"]["outcome"][TWO]["met"], "L (scoring half)": OUT["L_scoring"]["outcome"][TWO]["met"], "H": OUT["H"]["outcome"][TWO]["met"]},
        "all_ten_bars_of_the_seen_families_two_stage": seen2, "all_ten_bars_of_the_seen_families_plain_draw_lowest_ladder_model": seen1,
        "with_U_two_stage": {f"{k} | {u}": seen2[k] * OUT[u]["outcome"][TWO]["met"] for k in seen2 for u in ["U_like_H", "U_like_H_X_from_2.5", "U_like_H_X_from_4", "U_like_L"]},
        "catalogue_sets_two_stage": pa * pd_ * pc,
        "note": "the sets are measured on different orbits, so in the simulation their outcomes are independent and the probabilities multiply; A, D and C2 from results/112_round3_stats/passmarks.json (unchanged: P equals rho_geo on every catalogue development orbit)"}
    m = OUT["multiplicity"]
    md += ["## Multiplicity", "", "Twelve deciding bars: A three (two of the primary, one orbit-level), D two, C2 two, L two, H one, U two. The sets are simulated independently, so the probabilities multiply.", "",
           "| set | probability that all its deciding bars are met (two-stage draw) |", "|---|---|"]
    for k, v in m["two_stage_by_set"].items():
        md.append(f"| {k} | {f(v)} |")
    md += ["", f"The seven bars of the catalogue sets A, D and C2: {f(m['catalogue_sets_two_stage'])} (two-stage draw; `passmarks.json`).",
           "All ten bars of the five sets of seen families (two-stage draw): " + "; ".join(f"{k}: {f(v)}" for k, v in seen2.items()) + ". With the plain draw and the less favourable ladder model of D and C2: " + "; ".join(f"{k}: {f(v)}" for k, v in seen1.items()) + ".",
           "All twelve bars, set U included (two-stage draw): " + "; ".join(f"{k}: {f(v)}" for k, v in m["with_U_two_stage"].items()) + ".", ""]
    OUT["seconds"] = round(time.time() - t0, 1)
    L.dump(OUT, L.OUT / "passmarks_v2.json")
    (L.OUT / "passmarks_v2.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    print("seconds", OUT["seconds"])


if __name__ == "__main__":
    sys.exit(main())
