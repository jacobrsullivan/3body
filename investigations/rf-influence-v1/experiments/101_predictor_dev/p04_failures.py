"""DEVELOPMENT, EXPLORATORY. Step 4: where the rule fails.

For every linearly stable orbit of each set: the predicted radius c * rho_S2 (conversion
'exact', c = 1), the measured radius rho_50 under each label, their ratio, the number of rungs
on which the rule and the outcome Z disagree, and what determines S2 for that orbit: the
resonance (k1, k2) = k0, its order, the mode j, the distance d_k, the Krein signs, the twist
conditioning (ratio of the eigenvalues of tau; condition number of the normalising
transformation), the margin band, kappa, and the linear transient amplification L.

Then: the orbits with the largest disagreement in both directions; the share of orbits off by
more than a factor 3 in groups (by resonance, order, mode, Krein signs, margin band, twist
conditioning, linear amplification); and a sensitivity check of the order cap of S2 (the
registered S2 keeps resonances of order <= 4).

Writes results/101_predictor_dev/failures.md, failures.json and failures_<set>.csv.
"""
import collections
import csv
import math

import numpy as np
from scipy import stats

import pred_lib as pl
import rules_lib as rl

SETS = ("opened", "R4", "R2b", "pilot2")
FEAT = "rho_S2_exact"
FACTOR = 3.0


def kname(d):
    return f"({d['k'][0]}, {d['k'][1]}) = {d['k0']}"


def main():
    orbits = pl.load_orbits()
    byid = {o["id"]: o for o in orbits}
    out = {"conversion": FEAT, "c": 1.0, "factor": FACTOR, "sets": {}}
    md = ["# Experiment 101, step 4: where the rule fails (DEVELOPMENT, EXPLORATORY)\n",
          "Written by `experiments/101_predictor_dev/p04_failures.py`; numbers in `failures.json`, one row per linearly "
          "stable orbit in `failures_<set>.csv`. Rule: conversion 'exact', c = 1. 'ratio' = measured rho_50 divided by the "
          "predicted radius rho_S2; a ratio above 1 means the rule is too strict (it says no where the neighbours are "
          "regular), below 1 too generous. Where rho_50 lies below the ladder the value 3.3e-6 is used (code -1), above it "
          "0.3 (code +1), so the ratio of a censored orbit is a bound. All of this was read after the outcomes were seen.\n"]
    for name in SETS:
        res = out["sets"][name] = {}
        D = {lab: rl.load(name, lab, orbits) for lab in pl.LABELS}
        D0 = D["departure_off"]
        st = D0["stable"]
        ids = np.array(D0["ids"])[st]
        rho = D0["F"][FEAT][st]
        rows = []
        for i, oid in enumerate(ids):
            o = byid[oid]
            q, d = o["q"], o["S2_detail"]
            r = {"orbit": oid.split(":")[-1], "stratum": o["stratum"], "margin": o["margin"], "n_periods": o["n_periods"],
                 "Tstar": o["Tstar"], "omega1": o["omega"][0], "omega2": o["omega"][1],
                 "sigma": "/".join(f"{s:+d}" for s in o["sigma"]), "same_krein_sign": int(o["sigma"][0] == o["sigma"][1]),
                 "S2": o["S2"], "S2_resonance": kname(d), "S2_order": d["order"], "S2_mode": d["mode"] + 1, "S2_dist": d["dist"],
                 "single_mode_resonance": int(d["k"][0] == 0 or d["k"][1] == 0),
                 "tau_hat_max": o["tau_hat_max"], "tau_eigen_ratio": o["tau_cond_inv"], "cond_V": o.get("cond_V"),
                 "det_tau_hat": o.get("det_tau_hat"), "kappa_exact": q["exact"]["kappa_tot"],
                 "kappa_exact_over_q50": q["exact"]["kappa_tot"] / q["exact"]["kappa_q50"],
                 "L": q["lin"]["amp_median"], "lin_departure_share": q["lin"]["share_above_10"], "rho_S2": rho[i],
                 # how many turns the slower stability angle makes within the measurement horizon, and how
                 # many beats of the resonance that gives S2 fit into it
                 "slow_angle_turns_in_horizon": o["omega"][0] * o["n_periods"],
                 "resonance_beats_in_horizon": d["dist"] * o["n_periods"]}
            # second candidate: the next smallest admissible action over another resonance
            cands = []
            tau = np.asarray(o["tau"], dtype=float)
            for k1 in range(0, 5):
                for k2 in range(-4, 5):
                    if not 0 < abs(k1) + abs(k2) <= 4 or (k1 == 0 and k2 < 0):
                        continue
                    x = k1 * o["omega"][0] + k2 * o["omega"][1]
                    dd = round(x) - x
                    a = tau.T @ np.array([k1, k2], dtype=float)
                    best = min([abs(dd / a[j]) for j in range(2) if a[j] != 0 and (dd / a[j]) * o["sigma"][j] >= 0], default=math.inf)
                    cands.append(best)
            cands = sorted(cands)
            r["second_resonance_action_over_first"] = cands[1] / cands[0] if len(cands) > 1 and math.isfinite(cands[1]) else float("inf")
            for lab in pl.LABELS:
                Dl = D[lab]
                j = np.flatnonzero(st)[i]
                r[f"rho50_{lab}"] = Dl["rho50"][j]
                r[f"code_{lab}"] = int(Dl["rho50_code"][j])
                r[f"log10_ratio_{lab}"] = math.log10(Dl["rho50"][j] / rho[i])
                pred = Dl["logrho"] <= math.log10(rho[i])
                r[f"rungs_wrong_{lab}"] = int((pred != Dl["Z"][j]).sum())
                r[f"rungs_false_yes_{lab}"] = int((pred & ~Dl["Z"][j]).sum())
                r[f"rungs_false_no_{lab}"] = int((~pred & Dl["Z"][j]).sum())
            rows.append(r)
        with open(pl.OUT / f"failures_{name}.csv", "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
        md.append(f"\n# {name}: {pl.SETS[name]['text']} ({len(rows)} linearly stable orbits)\n")
        for lab in pl.LABELS:
            lr = np.array([r[f"log10_ratio_{lab}"] for r in rows])
            code = np.array([r[f"code_{lab}"] for r in rows])
            ins = code == 0
            big = np.abs(lr) > math.log10(FACTOR)
            summ = {"n": len(rows), "inside_ladder": int(ins.sum()), "below": int((code == -1).sum()), "above": int((code == 1).sum()),
                    "median_ratio_inside": float(10 ** np.median(lr[ins])), "sd_log10_inside": float(lr[ins].std(ddof=1)),
                    "ratio_p05_p95_inside": [float(10 ** np.percentile(lr[ins], 5)), float(10 ** np.percentile(lr[ins], 95))],
                    "off_by_more_than_factor": int(big.sum()), "too_strict": int((lr > math.log10(FACTOR)).sum()),
                    "too_generous": int((lr < -math.log10(FACTOR)).sum()),
                    "too_generous_censored_below": int(((lr < -math.log10(FACTOR)) & (code == -1)).sum()),
                    "rungs_wrong_total": int(sum(r[f"rungs_wrong_{lab}"] for r in rows)),
                    "rungs_false_yes_total": int(sum(r[f"rungs_false_yes_{lab}"] for r in rows)),
                    "rungs_false_no_total": int(sum(r[f"rungs_false_no_{lab}"] for r in rows)),
                    "orbits_with_all_rungs_right": int(sum(r[f"rungs_wrong_{lab}"] == 0 for r in rows)),
                    "orbits_with_one_rung_wrong": int(sum(r[f"rungs_wrong_{lab}"] == 1 for r in rows)),
                    "orbits_with_two_or_more_rungs_wrong": int(sum(r[f"rungs_wrong_{lab}"] >= 2 for r in rows))}
            # Spearman of the log ratio with per-orbit quantities
            sp = {}
            for k in ("margin", "S2_dist", "S2_order", "tau_hat_max", "tau_eigen_ratio", "cond_V", "kappa_exact", "L",
                      "lin_departure_share", "Tstar", "rho_S2", "second_resonance_action_over_first",
                      "slow_angle_turns_in_horizon", "resonance_beats_in_horizon"):
                v = np.array([r[k] if r[k] is not None else np.nan for r in rows], dtype=float)
                ok = np.isfinite(v)
                sp[k] = float(stats.spearmanr(lr[ok], v[ok])[0]) if ok.sum() > 5 and np.ptp(v[ok]) > 0 else None
            summ["spearman_of_log_ratio_with"] = sp
            # groups
            groups = {}

            def grp(title, key):
                t = collections.defaultdict(list)
                for r, l in zip(rows, lr):
                    t[key(r)].append(l)
                groups[title] = {str(k): {"n": len(v), "too_strict": int(sum(x > math.log10(FACTOR) for x in v)),
                                          "too_generous": int(sum(x < -math.log10(FACTOR) for x in v)),
                                          "median_ratio": float(10 ** np.median(v))} for k, v in sorted(t.items(), key=lambda kv: -len(kv[1]))}
            grp("resonance that gives S2", lambda r: r["S2_resonance"])
            grp("order of that resonance", lambda r: r["S2_order"])
            grp("resonance involves one mode / both modes", lambda r: "one mode" if r["single_mode_resonance"] else "both modes")
            grp("mode j that gives S2", lambda r: r["S2_mode"])
            grp("Krein signs", lambda r: r["sigma"])
            grp("margin band", lambda r: r["stratum"])
            grp("ratio of the eigenvalues of tau (near-degenerate twist: below 0.01)",
                lambda r: "below 0.01" if r["tau_eigen_ratio"] < 0.01 else "0.01 to 0.1" if r["tau_eigen_ratio"] < 0.1 else "above 0.1")
            grp("condition number of the normalising transformation", lambda r: "no value stored" if r["cond_V"] is None else
                "above 100" if r["cond_V"] > 100 else "30 to 100" if r["cond_V"] > 30 else "below 30")
            grp("linear departure share (084)", lambda r: "above 0.5" if r["lin_departure_share"] > 0.5 else
                "0.1 to 0.5" if r["lin_departure_share"] > 0.1 else "at most 0.1")
            grp("next resonance within a factor 2 of S2", lambda r: "yes" if r["second_resonance_action_over_first"] < 2 else "no")
            tgrp = lambda r: ("fewer than 4" if r["slow_angle_turns_in_horizon"] < 4 else "4 to 20"  # noqa: E731
                              if r["slow_angle_turns_in_horizon"] < 20 else "20 or more")
            grp("turns of the slower stability angle within the horizon (omega_1 x N)", tgrp)
            # balanced accuracy of the rule inside those groups (pooled rungs)
            Dl = D[lab]
            jj = np.flatnonzero(st)
            pred_all = Dl["logrho"][None, :] <= np.log10(rho)[:, None]
            cc = rl.cells(pred_all, Dl["Z"][jj])
            tg = np.array([tgrp(r) for r in rows])
            groups["balanced accuracy of the rule by turns of the slower angle"] = {
                g: {"n": int((tg == g).sum()), "ba": rl.score(cc, None, tg == g)["ba"],
                    "cells": [rl.score(cc, None, tg == g)[k] for k in ("TP", "FP", "FN", "TN")]}
                for g in ("fewer than 4", "4 to 20", "20 or more") if (tg == g).any()}
            summ["groups"] = groups
            res[lab] = summ
            md.append(f"\n## {name}, label {lab}\n")
            md.append(f"Radius inside the ladder for {summ['inside_ladder']} of {summ['n']} orbits (below: {summ['below']}, above: {summ['above']}). "
                      f"Median ratio on those inside: {pl.fmt(summ['median_ratio_inside'])}; spread {pl.fmt(summ['sd_log10_inside'])} dex "
                      f"(5 % to 95 %: {pl.fmt(summ['ratio_p05_p95_inside'][0])} to {pl.fmt(summ['ratio_p05_p95_inside'][1])}). "
                      f"Off by more than a factor {FACTOR:g}: {summ['off_by_more_than_factor']} orbits, of which {summ['too_strict']} too strict "
                      f"and {summ['too_generous']} too generous ({summ['too_generous_censored_below']} of these with the radius below the ladder). "
                      f"Rungs on which rule and Z disagree: {summ['rungs_wrong_total']} of {len(rows) * D0['R']} "
                      f"({summ['rungs_false_no_total']} false no, {summ['rungs_false_yes_total']} false yes); orbits with every rung right: "
                      f"{summ['orbits_with_all_rungs_right']}, one rung wrong: {summ['orbits_with_one_rung_wrong']}, two or more: "
                      f"{summ['orbits_with_two_or_more_rungs_wrong']}.\n")
            md.append("\nRank correlation of log(ratio) with per-orbit quantities: "
                      + "; ".join(f"{k} {v:+.2f}" for k, v in sp.items() if v is not None) + ".\n")
            bag = groups.pop("balanced accuracy of the rule by turns of the slower angle")
            summ["ba_by_slow_angle_turns"] = bag
            md.append("\nBalanced accuracy of the rule (Z, pooled rungs) by the number of turns that the slower stability angle makes "
                      "within the measurement horizon:\n")
            md.append(pl.md_table(["turns (omega_1 x N)", "orbits", "TP / FP / FN / TN", "balanced accuracy"],
                                  [[g, v["n"], " / ".join(f"{x:.0f}" for x in v["cells"]),
                                    pl.fmt(v["ba"]) if np.isfinite(v["ba"]) else "undefined (one class)"] for g, v in bag.items()]))
            for title, g in groups.items():
                md.append(f"\n{title}:\n")
                md.append(pl.md_table(["group", "orbits", f"too strict (ratio > {FACTOR:g})", f"too generous (ratio < 1/{FACTOR:g})", "median ratio"],
                                      [[k, v["n"], v["too_strict"], v["too_generous"], pl.fmt(v["median_ratio"])] for k, v in list(g.items())[:14]]))
            order = np.argsort(lr)
            hdr = ["orbit", "band", "margin", "ratio", "rho_50 (code)", "rho_S2", "resonance of S2", "order", "mode", "d_k", "Krein signs",
                   "omega_1, omega_2", "eigenvalue ratio of tau", "cond. of transformation", "kappa_exact", "L", "linear departure share",
                   "rungs wrong"]

            def line(i):
                r = rows[i]
                return [r["orbit"], r["stratum"], pl.fmt(r["margin"], 2), pl.fmt(10 ** lr[i], 2), f"{pl.fmt(r[f'rho50_{lab}'], 2)} ({r[f'code_{lab}']:+d})",
                        pl.fmt(r["rho_S2"], 2), r["S2_resonance"], r["S2_order"], r["S2_mode"], pl.fmt(r["S2_dist"], 2), r["sigma"],
                        f"{r['omega1']:.4f}, {r['omega2']:.4f}", pl.fmt(r["tau_eigen_ratio"], 2), pl.fmt(r["cond_V"], 2),
                        pl.fmt(r["kappa_exact"], 2), pl.fmt(r["L"], 2), pl.fmt(r["lin_departure_share"], 2), r[f"rungs_wrong_{lab}"]]
            md.append("\nThe ten orbits where the rule is most too strict (measured radius far above the prediction):\n")
            md.append(pl.md_table(hdr, [line(i) for i in order[::-1][:10]]))
            md.append("\nThe ten orbits where the rule is most too generous (measured radius far below the prediction):\n")
            md.append(pl.md_table(hdr, [line(i) for i in order[:10]]))
            res[lab]["worst_too_strict"] = [rows[i]["orbit"] for i in order[::-1][:10]]
            res[lab]["worst_too_generous"] = [rows[i]["orbit"] for i in order[:10]]
        # sensitivity: order cap of S2
        cap = {}
        tb = []
        for lab in pl.LABELS:
            Ds = rl.subset(D[lab], st)
            cap[lab] = {}
            for qcap in (1, 2, 3, 4, 5, 6, 8):
                rr = []
                for oid in ids:
                    o = byid[oid]
                    s2, _ = pl.s2_from_twist(o["omega"], o["sigma"], o["tau"], o["action_unit"], q_twist=qcap)
                    rr.append(pl.rho_from_action(s2, o["action_unit"], o["q"]["exact"]["kappa_tot"]) if s2 else 1e3)
                rr = np.array(rr)
                Ds["F"]["tmp"] = rr
                c1 = rl.score(rl.cells(rl.predict_thr(Ds, "tmp", 0.0, 1.0), Ds["Z"]))
                f = rl.fit_thr(Ds, "tmp", b=1.0)
                ins = Ds["rho50_code"] == 0
                l_ = np.log10(Ds["rho50"] / rr)
                cap[lab][str(qcap)] = {"ba_c1": c1["ba"], "cells_c1": [c1[k] for k in ("TP", "FP", "FN", "TN")], "c_fitted": 10 ** f["A"],
                                       "ba_c_fitted": f["ba_fit"], "spearman": float(stats.spearmanr(rr, Ds["rho50"])[0]),
                                       "median_ratio_inside": float(10 ** np.median(l_[ins])), "sd_log10_inside": float(l_[ins].std(ddof=1))}
                e = cap[lab][str(qcap)]
                tb.append([lab, qcap, pl.fmt(e["ba_c1"]), " / ".join(f"{x:.0f}" for x in e["cells_c1"]), pl.fmt(e["c_fitted"], 2),
                           pl.fmt(e["ba_c_fitted"]), pl.fmt(e["spearman"]), pl.fmt(e["median_ratio_inside"], 2), pl.fmt(e["sd_log10_inside"], 2)])
        res["order_cap_sensitivity"] = cap
        md.append(f"\n## {name}: what if S2 kept resonances up to another order (sensitivity; the registered S2 keeps order <= 4)\n")
        md.append(pl.md_table(["label", "orders kept", "balanced accuracy of Z at c = 1 (stable, pooled rungs)", "TP / FP / FN / TN",
                               "c fitted on this set", "balanced accuracy at that c", "Spearman with rho_50", "median ratio", "spread (dex)"], tb))
    pl.write_json(pl.OUT / "failures.json", out)
    (pl.OUT / "failures.md").write_text(pl.wording("\n".join(md)))
    print("written", pl.OUT / "failures.md")


if __name__ == "__main__":
    main()
