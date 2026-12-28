"""DEVELOPMENT, EXPLORATORY. Step 5: material for the frozen test of round 3.

  T. How much of the pooled-rung accuracy is trivial (opened family, both labels).
  P. Pass marks: for a fresh sample of n linearly stable and n linearly unstable orbits
     (n = 48, 64, 100) the distribution of each candidate test statistic, simulated by resampling
     the 141 + 276 measured orbits of the opened family with replacement. Two sampling designs:
       S  "by margin band, as opening 1": the orbits are drawn uniformly from the sample of
          opening 1, which holds 13 / 32 / 32 / 64 linearly stable orbits in the four margin bands
          and 7 / 45 / 64 / 64 / 96 linearly unstable ones;
       W  "proportional to the family": each orbit is drawn with probability proportional to its
          sampling weight (97 % of the linearly stable orbits of the family lie in the top band).
     A pass mark that a real effect of the size seen here passes with probability 0.8 is the
     20th percentile of the simulated statistic.

Rules (all numbers fixed in advance; conversion 'exact' unless stated):
     Z rule:  P(o, rho) = 1 when linearly stable and rho <= c * rho_S2, c = 1
     Y rule:  P_Y(o) = 1 when linearly stable and c_Y * rho_S2 >= 1e-4, c_Y = 1 and c_Y = 0.5
Comparators:
     R  single radius, verdict-gated: Z = 1 when linearly stable and rho <= r*; r* refitted on
        every simulated sample (and inside every bootstrap replicate), so the comparator always
        has the benefit of the fit;
     L  a * L^b with a, b frozen at the values fitted on the 141 orbits (assess.json).

Writes results/101_predictor_dev/proposals.json and proposals.md.
Usage: p05_proposals.py [--sims 2000] [--inner 300]
"""
import argparse
import json
import math
import os
import time

import numpy as np
from scipy import stats

import pred_lib as pl
import rules_lib as rl

NS = (48, 64, 100)
FEAT = "rho_S2_exact"


def cp_lower(k, n, alpha=0.05):
    """Exact (Clopper-Pearson) one-sided lower bound of a share k / n at level 1 - alpha."""
    k = np.asarray(k, dtype=float)
    n = np.asarray(n, dtype=float)
    with np.errstate(invalid="ignore"):
        lo = stats.beta.ppf(alpha, k, n - k + 1)
    return np.where(k <= 0, 0.0, lo)


def cp_upper(k, n, alpha=0.05):
    k = np.asarray(k, dtype=float)
    n = np.asarray(n, dtype=float)
    with np.errstate(invalid="ignore"):
        hi = stats.beta.ppf(1 - alpha, k + 1, n - k)
    return np.where(k >= n, 1.0, hi)


def ba4(t):
    return pl.ba_from_cells(t)


def radius_cells(D):
    """Per-orbit cells of the single-radius rule for every cut t = 0..R (predict 1 on the rungs
    j < t for a linearly stable orbit): array (n, R + 1, 4)."""
    n, R = D["n"], D["R"]
    out = np.zeros((n, R + 1, 4))
    for t in range(R + 1):
        pred = np.zeros((n, R), dtype=bool)
        pred[D["stable"], :t] = True
        out[:, t] = rl.cells(pred, D["Z"])
    return out


def trivial_part(D, zrule, zL, fitsL):
    """Numbers for 'how much of the pooled accuracy is trivial' on one label."""
    st, un = D["stable"], D["unstable"]
    Z = D["Z"]
    R = D["R"]
    out = {"pairs_all": int(D["scored"].sum() * R), "pairs_unstable": int(un.sum() * R), "pairs_stable": int(st.sum() * R),
           "unstable_pairs_Z1": int(Z[un].sum()), "stable_pairs_Z1": int(Z[st].sum()),
           "rungs_where_no_orbit_has_Z1": [float(D["ladder"][j]) for j in range(R) if not Z[D["scored"], j].any()],
           "rungs_where_every_stable_orbit_has_Z1": [float(D["ladder"][j]) for j in range(R) if Z[st, j].all()]}
    # ceiling of any rule that says no for every linearly unstable orbit
    tp_max = Z[st].sum()
    out["ceiling_ba_all_for_any_gated_rule"] = 0.5 * (tp_max / (tp_max + Z[un].sum()) + 1.0)
    rc = radius_cells(D)
    for pop, mask in (("stable", st), ("all", D["scored"])):
        bas = [pl.bal_acc(*rc[mask, t].sum(0)) for t in range(R + 1)]
        tbest = int(np.nanargmax(bas))
        e = {"single_radius_best_cut_below_rung": float(D["ladder"][tbest]) if tbest < R else None,
             "single_radius_ba": float(bas[tbest]), "single_radius_accuracy": float((rc[mask, tbest, 0] + rc[mask, tbest, 3]).sum() / (mask.sum() * R)),
             "rule_ba": rl.score(zrule, None, mask)["ba"], "rule_accuracy": rl.score(zrule, None, mask)["accuracy"],
             "L_ba": rl.score(zL, None, mask)["ba"]}
        e["skill_over_single_radius"] = (e["rule_ba"] - e["single_radius_ba"]) / (1.0 - e["single_radius_ba"])
        out[pop] = e
    # all-no and gate-only rules on all orbits
    allno = rl.cells(np.zeros_like(Z), Z)
    gate = np.zeros_like(Z)
    gate[st] = True
    out["all"]["say_no_everywhere_accuracy"] = rl.score(allno, None, D["scored"])["accuracy"]
    out["all"]["linear_stability_alone_ba"] = rl.score(rl.cells(gate, Z), None, D["scored"])["ba"]
    # near and far rungs of the linearly stable orbits (near: within half a decade of the measured radius)
    logr50 = np.log10(D["rho50"])
    near = np.abs(D["logrho"][None, :] - logr50[:, None]) <= 0.5
    pred = D["logrho"][None, :] <= np.log10(D["F"][FEAT])[:, None]
    pred[~st] = False
    ok = pred == Z
    rcb = np.zeros_like(Z)
    tb = int(np.nanargmax([pl.bal_acc(*rc[st, t].sum(0)) for t in range(R + 1)]))
    rcb[st, :tb] = True
    okr = rcb == Z
    out["stable_near_far"] = {"near_pairs": int(near[st].sum()), "far_pairs": int((~near[st]).sum()),
                              "rule_accuracy_near": float(ok[st][near[st]].mean()), "rule_accuracy_far": float(ok[st][~near[st]].mean()),
                              "single_radius_accuracy_near": float(okr[st][near[st]].mean()),
                              "single_radius_accuracy_far": float(okr[st][~near[st]].mean()),
                              "rule_errors_near": int((~ok[st][near[st]]).sum()), "rule_errors_far": int((~ok[st][~near[st]]).sum())}
    # restricted to the rungs 3e-5 .. 3e-3 (those on which between 10 % and 95 % of the stable orbits have Z = 1)
    frac = Z[st].mean(0)
    mid = (frac >= 0.10) & (frac <= 0.95)
    out["informative_rungs"] = {"rungs": [float(r) for r, m in zip(D["ladder"], mid) if m], "share_Z1_stable_by_rung": frac.tolist()}
    if mid.any():
        cm = rl.cells(pred[:, mid], Z[:, mid])
        cr = [rl.cells(np.where(st[:, None], (np.arange(R) < t)[None, :], False)[:, mid], Z[:, mid]) for t in range(R + 1)]
        br = max(pl.bal_acc(*c[st].sum(0)) for c in cr if np.isfinite(pl.bal_acc(*c[st].sum(0))))
        out["informative_rungs"].update({"rule_ba_stable": rl.score(cm, None, st)["ba"], "single_radius_ba_stable": float(br)})
    return out


def simulate(D, cz, czq, rc, cL, ycells, yp, rng, n, design, sims, inner):
    """Distribution of the candidate statistics for a sample of n stable + n unstable orbits."""
    st_idx, un_idx = np.flatnonzero(D["stable"]), np.flatnonzero(D["unstable"])
    w = D["w"]
    ps = None if design == "S" else w[st_idx] / w[st_idx].sum()
    pu = None if design == "S" else w[un_idx] / w[un_idx].sum()
    keys = ["ba_Z_stable", "ba_Z_stable_q50", "radius_ba_Z_stable", "diff_radius", "lb_diff_radius", "diff_L", "lb_diff_L", "ba_Z_all",
            "diff_radius_all", "acc_Z_stable"]
    for yn in ycells:
        keys += [f"ba_Y_stable[{yn}]", f"acc_Y_stable[{yn}]", f"ba_Y_all[{yn}]", f"precision_yes[{yn}]", f"precision_yes_lb[{yn}]",
                 f"npv_no[{yn}]", f"n_yes[{yn}]", f"n_no[{yn}]"]
    keys += ["unstable_share_Y1", "unstable_share_Y1_ub", "n_Y0_stable", "n_Y1_stable"]
    out = {k: np.full(sims, np.nan) for k in keys}
    Y = D["Y"]
    for s in range(sims):
        a = rng.choice(st_idx, size=n, replace=True, p=ps)
        b = rng.choice(un_idx, size=n, replace=True, p=pu)
        tz = cz[a].sum(0)
        out["ba_Z_stable"][s] = ba4(tz)
        out["acc_Z_stable"][s] = (tz[0] + tz[3]) / tz.sum()
        out["ba_Z_stable_q50"][s] = ba4(czq[a].sum(0))
        tr = rc[a].sum(0)                                   # (R + 1, 4)
        bar = ba4(tr)
        out["radius_ba_Z_stable"][s] = np.nanmax(bar)
        out["diff_radius"][s] = out["ba_Z_stable"][s] - out["radius_ba_Z_stable"][s]
        out["diff_L"][s] = out["ba_Z_stable"][s] - ba4(cL[a].sum(0))
        tza = tz + cz[b].sum(0)
        out["ba_Z_all"][s] = ba4(tza)
        out["diff_radius_all"][s] = out["ba_Z_all"][s] - np.nanmax(ba4(tr + rc[b].sum(0)))
        # inner bootstrap over the n stable orbits: one-sided 97.5 % lower bounds of the differences
        cnt = rng.multinomial(n, np.full(n, 1.0 / n), size=inner).astype(float)       # (inner, n)
        bz = ba4(cnt @ cz[a])
        br = np.nanmax(ba4(np.einsum("bn,ntk->btk", cnt, rc[a])), axis=1)
        bl = ba4(cnt @ cL[a])
        out["lb_diff_radius"][s] = np.nanpercentile(bz - br, 2.5)
        out["lb_diff_L"][s] = np.nanpercentile(bz - bl, 2.5)
        out["n_Y0_stable"][s] = (~Y[a]).sum()
        out["n_Y1_stable"][s] = Y[a].sum()
        for yn, cy in ycells.items():
            ty = cy[a].sum(0)
            out[f"ba_Y_stable[{yn}]"][s] = ba4(ty)
            out[f"acc_Y_stable[{yn}]"][s] = (ty[0] + ty[3]) / n
            out[f"ba_Y_all[{yn}]"][s] = ba4(ty + cy[b].sum(0))
            nyes, nno = ty[0] + ty[1], ty[2] + ty[3]
            out[f"n_yes[{yn}]"][s], out[f"n_no[{yn}]"][s] = nyes, nno
            if nyes > 0:
                out[f"precision_yes[{yn}]"][s] = ty[0] / nyes
                out[f"precision_yes_lb[{yn}]"][s] = float(cp_lower(ty[0], nyes))
            if nno > 0:
                out[f"npv_no[{yn}]"][s] = ty[3] / nno
        ku = Y[b].sum()
        out["unstable_share_Y1"][s] = ku / n
        out["unstable_share_Y1_ub"][s] = float(cp_upper(ku, n))
    return out


def summarise(sim):
    out = {}
    for k, v in sim.items():
        ok = np.isfinite(v)
        if ok.sum() == 0:
            out[k] = {"undefined_share": 1.0}
            continue
        p = np.percentile(v[ok], [5, 10, 20, 50, 80])
        out[k] = {"p05": float(p[0]), "p10": float(p[1]), "p20": float(p[2]), "p50": float(p[3]), "p80": float(p[4]),
                  "mean": float(v[ok].mean()), "undefined_share": float(1 - ok.mean())}
    out["prob_lb_diff_radius_above_0"] = float(np.nanmean(sim["lb_diff_radius"] > 0))
    out["prob_lb_diff_L_above_0"] = float(np.nanmean(sim["lb_diff_L"] > 0))
    pp = {}
    for m in (0.88, 0.90, 0.92, 0.93, 0.94):
        pp[f"Z, stable: balanced accuracy of the S2 rule >= {m}"] = float(np.mean(np.nan_to_num(sim["ba_Z_stable"], nan=-1) >= m))
    for d in (0.02, 0.03, 0.04, 0.05, 0.06):
        pp[f"Z, stable: S2 rule minus best single radius >= {d}"] = float(np.mean(np.nan_to_num(sim["diff_radius"], nan=-1) >= d))
        pp[f"Z, stable: the same and bootstrap lower bound > 0 (d = {d})"] = float(np.mean(
            (np.nan_to_num(sim["diff_radius"], nan=-1) >= d) & (np.nan_to_num(sim["lb_diff_radius"], nan=-1) > 0)))
    pp["Z, stable: bootstrap lower bound of (S2 rule minus best single radius) > 0"] = out["prob_lb_diff_radius_above_0"]
    pp["Z, stable: bootstrap lower bound of (S2 rule minus a * L^b) > 0"] = out["prob_lb_diff_L_above_0"]
    pp["Z, stable: bootstrap lower bound of (S2 rule minus a * L^b) > -0.03 (not worse by 0.03)"] = float(np.nanmean(sim["lb_diff_L"] > -0.03))
    for yn in ("exact, c_Y = 1", "exact, c_Y = 0.5", "q90, c_Y = 1"):
        for m in (0.75, 0.80, 0.85, 0.90):
            pp[f"Y, stable, rule '{yn}': exact 95 % lower bound of the share with Y = 1 among rule-yes orbits >= {m}"] = float(
                np.mean(np.nan_to_num(sim[f"precision_yes_lb[{yn}]"], nan=-1) >= m))
        for m in (0.75, 0.80, 0.85, 0.90):
            pp[f"Y, stable, rule '{yn}': balanced accuracy >= {m}"] = float(np.mean(np.nan_to_num(sim[f"ba_Y_stable[{yn}]"], nan=-1) >= m))
    for m in (0.05, 0.10, 0.15):
        pp[f"linearly unstable: exact 95 % upper bound of the share with Y = 1 <= {m}"] = float(np.mean(sim["unstable_share_Y1_ub"] <= m))
    out["pass_probability"] = pp
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sims", type=int, default=2000)
    ap.add_argument("--inner", type=int, default=300)
    args = ap.parse_args()
    try:
        os.nice(5)
    except OSError:
        pass
    t0 = time.time()
    orbits = pl.load_orbits()
    assess = json.loads((pl.OUT / "assess.json").read_text())
    res = {"sims": args.sims, "inner": args.inner, "seed": [pl.SEED, 5], "labels": {}}
    md = ["# Experiment 101, step 5: material for the frozen test (DEVELOPMENT, EXPLORATORY)\n",
          "Written by `experiments/101_predictor_dev/p05_proposals.py`; numbers in `proposals.json`. Opened family only. "
          "Rule: conversion 'exact', c = 1 (no fitted number). Everything here is simulated from, or read on, the data on "
          "which the rule was chosen.\n"]
    rng = np.random.default_rng([pl.SEED, 5])
    for label in pl.LABELS:
        D = rl.load("opened", label, orbits)
        L = res["labels"][label] = {}
        cz = rl.cells(rl.predict_thr(D, FEAT, 0.0, 1.0), D["Z"])
        czq = rl.cells(rl.predict_thr(D, "rho_S2_q50", 0.0, 1.0), D["Z"])
        pL = assess["labels"][label]["fits_opened"]["Z"]["(iv) a * L^b"]
        cL = rl.cells(rl.predict_thr(D, "L", pL["A"], pL["b"]), D["Z"])
        rc = radius_cells(D)
        yp = {"exact, c_Y = 1": rl.predict_y(D, FEAT, 1, -4.0),
              "exact, c_Y = 0.5": rl.predict_y(D, FEAT, 1, -4.0 - math.log10(0.5)),
              "q90, c_Y = 1": rl.predict_y(D, "rho_S2_q90", 1, -4.0),
              "linear stability alone": D["stable"].copy()}
        ycells = {k: rl.cells(v, D["Y"]) for k, v in yp.items()}
        # ---------------- T. trivial part ----------------
        T = L["trivial"] = trivial_part(D, cz, cL, pL)
        md.append(f"\n# Label: {pl.LABEL_TEXT[label]}\n")
        md.append("\n## T. How much of the pooled-rung accuracy is trivial\n")
        a, s_ = T["all"], T["stable"]
        nf = T["stable_near_far"]
        md.append(pl.md_table(["quantity", "value"], [
            ["(orbit, rung) pairs, all 417 orbits", T["pairs_all"]],
            ["of which from linearly unstable orbits (every rule says no)", f"{T['pairs_unstable']} ({T['pairs_unstable'] / T['pairs_all']:.0%}); Z = 1 on {T['unstable_pairs_Z1']} of them"],
            ["pairs from linearly stable orbits", f"{T['pairs_stable']}; Z = 1 on {T['stable_pairs_Z1']}"],
            ["rungs on which no orbit has Z = 1", ", ".join(f"{r:g}" for r in T["rungs_where_no_orbit_has_Z1"]) or "none"],
            ["accuracy of 'no everywhere', all pairs", pl.fmt(a["say_no_everywhere_accuracy"])],
            ["balanced accuracy of linear stability alone (yes on every rung of a linearly stable orbit), all", pl.fmt(a["linear_stability_alone_ba"])],
            ["balanced accuracy, best single radius with the verdict, all", f"{pl.fmt(a['single_radius_ba'])} (yes below rung {a['single_radius_best_cut_below_rung']:g})"],
            ["balanced accuracy, S2 rule, all", pl.fmt(a["rule_ba"])],
            ["ceiling for any rule that says no for every linearly unstable orbit, all", pl.fmt(T["ceiling_ba_all_for_any_gated_rule"])],
            ["balanced accuracy, best single radius, stable only", f"{pl.fmt(s_['single_radius_ba'])} (yes below rung {s_['single_radius_best_cut_below_rung']:g})"],
            ["balanced accuracy, S2 rule, stable only", pl.fmt(s_["rule_ba"])],
            ["balanced accuracy, a * L^b (fitted), stable only", pl.fmt(s_["L_ba"])],
            ["share of the gap between the single radius and 1 that the S2 rule closes, stable only", pl.fmt(s_["skill_over_single_radius"])],
            ["the same, all orbits", pl.fmt(a["skill_over_single_radius"])],
            ["stable pairs within half a decade of the orbit's measured radius ('near')", f"{nf['near_pairs']} of {T['pairs_stable']}"],
            ["accuracy on near pairs: S2 rule / single radius", f"{pl.fmt(nf['rule_accuracy_near'])} / {pl.fmt(nf['single_radius_accuracy_near'])}"],
            ["accuracy on far pairs: S2 rule / single radius", f"{pl.fmt(nf['rule_accuracy_far'])} / {pl.fmt(nf['single_radius_accuracy_far'])}"],
            ["errors of the S2 rule: near / far", f"{nf['rule_errors_near']} / {nf['rule_errors_far']}"],
            ["rungs on which between 10 % and 95 % of the stable orbits have Z = 1", ", ".join(f"{r:g}" for r in T["informative_rungs"]["rungs"])],
            ["balanced accuracy on those rungs only, stable: S2 rule / best single radius",
             f"{pl.fmt(T['informative_rungs'].get('rule_ba_stable'))} / {pl.fmt(T['informative_rungs'].get('single_radius_ba_stable'))}"],
        ]))
        un = D["unstable"]
        L["unstable_orbits"] = {"n": int(un.sum()), "with_Y1": int(D["Y"][un].sum()),
                                "weighted_share_with_Y1": float(D["w"][un][D["Y"][un]].sum() / D["w"][un].sum()),
                                "with_Y1_by_stratum": {str(k): int(((D["stratum"] == k) & un & D["Y"]).sum()) for k in sorted(set(D["stratum"][un]))},
                                "n_by_stratum": {str(k): int(((D["stratum"] == k) & un).sum()) for k in sorted(set(D["stratum"][un]))},
                                "with_Z1_on_some_rung": int(D["Z"][un].any(1).sum())}
        u = L["unstable_orbits"]
        md.append(f"\nLinearly unstable orbits (the rule says no): {u['with_Y1']} of {u['n']} have Y = 1 (share weighted to the family "
                  f"{pl.fmt(u['weighted_share_with_Y1'])}); by margin band " + ", ".join(f"{k}: {u['with_Y1_by_stratum'][k]} of {u['n_by_stratum'][k]}" for k in u["n_by_stratum"])
                  + f"; {u['with_Z1_on_some_rung']} have Z = 1 on at least one rung.\n")
        # ---------------- P. pass marks ----------------
        P = L["power"] = {}
        md.append("\n## P. Simulated distribution of candidate test statistics on a fresh sample\n")
        md.append(f"{args.sims} simulated samples per row; inside each, {args.inner} bootstrap replicates for the lower bounds. "
                  "Columns give the 5th, 20th and 50th percentile of the statistic; the 20th percentile is the pass mark that "
                  "an effect of the size seen in the development data passes with probability 0.8.\n")
        for design, dtext in (("S", "by margin band, as opening 1"), ("W", "proportional to the family")):
            P[design] = {}
            for n in NS:
                sim = simulate(D, cz, czq, rc, cL, ycells, yp, rng, n, design, args.sims, args.inner)
                P[design][str(n)] = summarise(sim)
            md.append(f"\n### Design {design}: {dtext}\n")
            rows = []

            def add(title, key, prob=None):
                for n in NS:
                    e = P[design][str(n)][key]
                    if "p20" not in e:
                        rows.append([title, n, "-", "-", "-", "always undefined", ""])
                        continue
                    extra = "" if prob is None else pl.fmt(P[design][str(n)][prob])
                    rows.append([title, n, pl.fmt(e["p05"]), pl.fmt(e["p20"]), pl.fmt(e["p50"]),
                                 pl.fmt(e["undefined_share"]) if e["undefined_share"] > 0 else "0", extra])
            add("Z, pooled rungs, stable: balanced accuracy of the S2 rule (exact, c = 1)", "ba_Z_stable")
            add("Z, pooled rungs, stable: balanced accuracy of the S2 rule (q50, c = 1)", "ba_Z_stable_q50")
            add("Z, stable: balanced accuracy of the best single radius (refitted)", "radius_ba_Z_stable")
            add("Z, stable: S2 rule minus best single radius", "diff_radius", "prob_lb_diff_radius_above_0")
            add("Z, stable: bootstrap lower bound (2.5 %) of that difference", "lb_diff_radius")
            add("Z, stable: S2 rule minus a * L^b (frozen a, b)", "diff_L", "prob_lb_diff_L_above_0")
            add("Z, all (n + n): balanced accuracy of the S2 rule", "ba_Z_all")
            add("Z, all (n + n): S2 rule minus best single radius", "diff_radius_all")
            for yn in ycells:
                add(f"Y, stable: balanced accuracy, rule '{yn}'", f"ba_Y_stable[{yn}]")
            for yn in ycells:
                add(f"Y, all (n + n): balanced accuracy, rule '{yn}'", f"ba_Y_all[{yn}]")
            for yn in ("exact, c_Y = 1", "exact, c_Y = 0.5", "q90, c_Y = 1"):
                add(f"Y, stable orbits with rule yes: share with Y = 1, rule '{yn}'", f"precision_yes[{yn}]")
                add(f"the same, exact 95 % lower bound, rule '{yn}'", f"precision_yes_lb[{yn}]")
                add(f"Y, stable orbits with rule no: share with Y = 0, rule '{yn}'", f"npv_no[{yn}]")
                add(f"number of stable orbits with rule no, rule '{yn}'", f"n_no[{yn}]")
            add("linearly stable orbits with Y = 0 in the sample (count)", "n_Y0_stable")
            add("linearly unstable orbits: share with Y = 1", "unstable_share_Y1")
            add("linearly unstable orbits: exact 95 % upper bound of that share", "unstable_share_Y1_ub")
            md.append(pl.md_table(["statistic", "n", "5th percentile", "20th percentile (pass mark at power 0.8)", "median",
                                   "share of samples where undefined", "probability that the bootstrap lower bound of the difference is above 0"], rows))
            md.append(f"\nDesign {design}: probability of meeting candidate pass marks (a sample in which a statistic is undefined counts as a fail):\n")
            pk = list(P[design][str(NS[0])]["pass_probability"].keys())
            md.append(pl.md_table(["candidate pass mark"] + [f"n = {n}" for n in NS],
                                  [[k] + [pl.fmt(P[design][str(n)]["pass_probability"][k]) for n in NS] for k in pk]))
        print(label, "done", round(time.time() - t0), "s", flush=True)
    res["wall_seconds"] = time.time() - t0
    pl.write_json(pl.OUT / "proposals.json", res)
    (pl.OUT / "proposals.md").write_text(pl.wording("\n".join(md)))
    print("written", pl.OUT / "proposals.md", round(time.time() - t0), "s")


if __name__ == "__main__":
    main()
