"""DEVELOPMENT, exploratory. Step 6: where the best candidate of this experiment is worst.

Candidate: cov_centre (candidate.rho_cov_from_orbit) and its variant with the constant c tuned on
the opened family (scores.json, key tuned / "cov_centre x c").  For every orbit: the resonance line
that removes the largest weight of rays at the predicted radius (the limiting line), its order, its
kind, the number of beats of that line within the horizon (|d| N), the turns of the slower stability
angle, and the size h2_max |z| of the quadratic normalising transformation at the predicted radius.
Tables: the worst orbits of every set in both directions, and the median log ratio by group.

Reads results/105_refine_widths/candidates.csv, scores.json, design/, results/104_dev_master/.
Writes results/105_refine_widths/worst.json, worst.md, worst_orbits.csv.

Run:  nice -n 5 .env/bin/python experiments/105_refine_widths/w06_worst.py
"""
from __future__ import annotations

import json
import math

import numpy as np
import pandas as pd

import candidate as C
import w_lib as W

SETS = ("opened", "R4", "pilot2", "R3", "R2b")


def limiting_line(om, sig, tau, kap, wt, rho):
    e = 2 * math.pi * np.asarray(sig, float)[None, :] * kap
    best = np.full(len(e), -np.inf)
    arg = np.full(len(e), -1)
    lns = W.lines(om)
    for i, ln in enumerate(lns):
        a = e @ (np.asarray(tau, float) @ np.array(ln["k"], float))
        lam = a / ln["d"]
        up = lam > best
        best[up], arg[up] = lam[up], i
    lost = best * rho * rho >= 1 - 1e-9
    if not lost.any():
        return None, 0.0
    wl = np.bincount(arg[lost], weights=wt[lost], minlength=len(lns))
    i = int(np.argmax(wl))
    return lns[i], float(wl[i] / wl.sum())


def main():
    df, jets = W.load()
    cand = pd.read_csv(W.OUT / "candidates.csv")
    sc = json.loads((W.OUT / "scores.json").read_text())
    cfac = sc["tuned"]["cov_centre x c"]["c"]
    des = {}
    for s in W.SETS_ALL:
        z = np.load(W.OUT / "design" / f"{s}.npz")
        for i, oid in enumerate(z["orbit_id"]):
            des[(s, str(oid))] = (z["c"][i], z["w"][i])
    rows = []
    for i, r in enumerate(df.itertuples()):
        if r.set not in SETS:
            continue
        jet = jets[(r.set, r.orbit_id)]
        om, sig, tau = jet["omega"], [int(x) for x in jet["sigma"]], jet["tau"]
        c, w = des[(r.set, r.orbit_id)]
        kap, wt = C.design_rays(c, w, 64)
        rho = float(cand["cov_centre"].iloc[i])
        ln, share = limiting_line(om, sig, tau, kap, wt, rho)
        kind = "one mode" if 0 in ln["k"] else ("both modes, definite" if ln["k"][0] * sig[0] * ln["k"][1] * sig[1] < 0 else "both modes, indefinite")
        inside = r.rho50_code_v2_final == 0
        rows.append({"set": r.set, "orbit_id": r.orbit_id, "rho50_v2": r.rho50_v2_final, "code": int(r.rho50_code_v2_final),
                     "cov_centre": rho, "rho_S2": r.rho_S2,
                     "log_ratio_cov": math.log10(r.rho50_v2_final / rho) if inside else np.nan,
                     "log_ratio_cov_c": math.log10(r.rho50_v2_final / (cfac * rho)) if inside else np.nan,
                     "log_ratio_S2": math.log10(r.rho50_v2_final / r.rho_S2) if inside else np.nan,
                     "line": f"({ln['k'][0]}, {ln['k'][1]}) = {ln['k0']}", "line_order": ln["order"], "line_kind": kind,
                     "line_share_of_lost_rays": share, "d": ln["d"], "beats_in_horizon": abs(ln["d"]) * r.n_final,
                     "turns_slow_angle": r.turns_slow_angle, "n_final": int(r.n_final),
                     "h2_times_amplitude": r.h2_max * math.sqrt(r.kappa_exact) * rho,
                     "omega_1": r.omega_1, "omega_2": r.omega_2, "sigma": f"{int(r.sigma_1):+d}{int(r.sigma_2):+d}",
                     "stratum": r.stratum, "tau_eig_ratio": r.tau_eig_ratio_S5, "cond_V": r.cond_V})
    t = pd.DataFrame(rows)
    t.to_csv(W.OUT / "worst_orbits.csv", index=False)
    f = W.fmt
    md = ["# Experiment 105: where `cov_centre` is worst (DEVELOPMENT PHASE, EXPLORATORY)", "",
          f"Written by `experiments/105_refine_widths/w06_worst.py`; per-orbit table `results/105_refine_widths/worst_orbits.csv`. "
          f"Log ratio = log10(measured rho_50 / (c x cov_centre)) with c = {cfac:.3f} (tuned on the opened family: its median is 0); "
          "above 0 the prediction is too strict. Orbits whose measured radius is inside the ladder.", ""]
    res = {"c": cfac, "groups": {}, "worst": {}}
    ins = t[t.code == 0]

    def group(title, key, col, bins=None, labels=None, sets=("opened", "R4", "pilot2", "R3", "R2b")):
        nonlocal md
        x = ins.copy()
        if bins is not None:
            x[col] = pd.cut(x[col], bins, labels=labels)
        md += ["", f"## {title}", "", "Cell: orbits, median log ratio of c x cov_centre / median log ratio of rho_S2.", "",
               "| group | " + " | ".join(sets) + " |", "|---|" + "---|" * len(sets)]
        res["groups"][key] = {}
        for gname, gg in x.groupby(col, observed=True):
            cells = []
            for s in sets:
                q = gg[gg.set == s]
                cells.append(f"{len(q)}, {f(q.log_ratio_cov_c.median()) if len(q) else '-'} / {f(q.log_ratio_S2.median()) if len(q) else '-'}")
                res["groups"][key].setdefault(str(gname), {})[s] = [int(len(q)), float(q.log_ratio_cov_c.median()) if len(q) else None,
                                                                    float(q.log_ratio_S2.median()) if len(q) else None]
            md.append(f"| {gname} | " + " | ".join(cells) + " |")
    group("W1. By the order of the limiting line", "order", "line_order")
    group("W2. By the kind of the limiting line", "kind", "line_kind")
    group("W3. By the beats of the limiting line within the horizon (|d| N)", "beats", "beats_in_horizon",
          [0, 1, 4, 20, 100, 1e9], ["below 1", "1 to 4", "4 to 20", "20 to 100", "above 100"])
    group("W4. By the turns of the slower stability angle within the horizon", "turns", "turns_slow_angle",
          [0, 4, 20, 60, 1e9], ["below 4", "4 to 20", "20 to 60", "above 60"])
    group("W5. By the size of the quadratic normalising transformation at the predicted radius (h2_max |z|)", "h2", "h2_times_amplitude",
          [0, 0.1, 0.3, 1, 1e9], ["below 0.1", "0.1 to 0.3", "0.3 to 1", "above 1"])
    off = {}
    md += ["", "## W6. Orbits off by more than a factor 3 (|log ratio| > 0.477)", "",
           "| set | inside the ladder | c x cov_centre: too strict / too generous | rho_S2: too strict / too generous |", "|---|---|---|---|"]
    for s in SETS:
        q = ins[ins.set == s]
        a = (int((q.log_ratio_cov_c > 0.477).sum()), int((q.log_ratio_cov_c < -0.477).sum()))
        b = (int((q.log_ratio_S2 > 0.477).sum()), int((q.log_ratio_S2 < -0.477).sum()))
        off[s] = {"n": int(len(q)), "cov_c": a, "S2": b}
        md.append(f"| {s} | {len(q)} | {a[0]} / {a[1]} | {b[0]} / {b[1]} |")
    q = ins[(ins.set == "R2b") & (ins.turns_slow_angle >= W.TURNS_MIN)]
    a = (int((q.log_ratio_cov_c > 0.477).sum()), int((q.log_ratio_cov_c < -0.477).sum()))
    b = (int((q.log_ratio_S2 > 0.477).sum()), int((q.log_ratio_S2 < -0.477).sum()))
    off["R2b_turns20"] = {"n": int(len(q)), "cov_c": a, "S2": b}
    md.append(f"| R2b, at least 20 turns | {len(q)} | {a[0]} / {a[1]} | {b[0]} / {b[1]} |")
    res["off_by_factor_3"] = off
    md += ["", "## W7. The five worst orbits of every set in each direction", "",
           "| set | orbit | measured rho_50 | c x cov_centre | log ratio | log ratio of rho_S2 | limiting line | kind | share of the lost rays | beats | turns | h2_max z |",
           "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for s in SETS:
        q = ins[ins.set == s].sort_values("log_ratio_cov_c")
        pick = pd.concat([q.tail(5).iloc[::-1], q.head(5)])
        res["worst"][s] = pick[["orbit_id", "log_ratio_cov_c", "log_ratio_S2", "line", "beats_in_horizon", "turns_slow_angle"]].to_dict("records")
        for r in pick.itertuples():
            md.append(f"| {s} | {r.orbit_id.split(':')[-1]} | {r.rho50_v2:.3g} | {cfac * r.cov_centre:.3g} | {r.log_ratio_cov_c:+.2f} | {r.log_ratio_S2:+.2f} | "
                      f"{r.line} | {r.line_kind} | {r.line_share_of_lost_rays:.2f} | {r.beats_in_horizon:.3g} | {r.turns_slow_angle:.3g} | {r.h2_times_amplitude:.2g} |")
    # W8: the orbits of the opened family where rho_S2 is too strict by more than a factor 3
    m = ((df["set"] == "opened") & (df["rho50_code_v2_final"] == 0)).to_numpy()
    r50 = df["rho50_v2_final"].to_numpy(float)
    with np.errstate(divide="ignore"):
        lrs = {c: np.log10(r50 / cand[c].to_numpy(float)) for c in cand.columns if c not in ("set", "orbit_id")}
    bad = m & (lrs["rho_S2"] > math.log10(3))
    rest = m & ~bad
    md += ["", f"## W8. Opened family: the {int(bad.sum())} orbits where `rho_S2` is too strict by more than a factor 3, and the other {int(rest.sum())}", "",
           "Log ratio = log10(measured rho_50 / predicted radius), no tuned constant.", "",
           "| candidate | the too-strict orbits: median log ratio | of them still off by more than 3 | the other orbits: median [16 %, 84 %] | of them off by more than 3 (too generous) |",
           "|---|---|---|---|---|"]
    res["opened_too_strict"] = {"n_bad": int(bad.sum()), "n_rest": int(rest.sum()), "candidates": {}}
    for c in ("rho_S2", "axis_le2", "axis_le3", "axis_single34", "ray_inner_all", "ray_outer_first", "ray_overlap", "cov_centre",
              "cov_le2_exact", "covz_zone_cum", "covz_zone_now", "covz_overlap_now", "covz_overlap_cum"):
        x = lrs[c]
        q = np.percentile(x[rest], [16, 50, 84])
        rec = {"bad_median": float(np.median(x[bad])), "bad_off3": int((np.abs(x[bad]) > math.log10(3)).sum()),
               "rest_median": float(q[1]), "rest_p16": float(q[0]), "rest_p84": float(q[2]),
               "rest_off3": int((np.abs(x[rest]) > math.log10(3)).sum()), "rest_too_generous": int((x[rest] < -math.log10(3)).sum())}
        res["opened_too_strict"]["candidates"][c] = rec
        md.append(f"| `{c}` | {f(rec['bad_median'])} | {rec['bad_off3']} | {f(rec['rest_median'])} [{f(rec['rest_p16'])}, {f(rec['rest_p84'])}] | "
                  f"{rec['rest_off3']} ({rec['rest_too_generous']}) |")
    # W9: R3, what ranks the measured radius
    from scipy.stats import spearmanr
    m3 = (df["set"] == "R3").to_numpy()
    md += ["", "## W9. R3: rank correlation with the measured radius (48 orbits)", "", "| quantity | Spearman |", "|---|---|"]
    res["R3_rank_correlation"] = {}
    for name, v in (("omega_2 (the faster stability angle) alone", df["omega_2"]), ("omega_1 alone", df["omega_1"]), ("m1 alone", df["m1"]),
                    ("linear-stability margin", df["margin"]), ("rho_S2", cand["rho_S2"]), ("ray_inner_all", cand["ray_inner_all"]),
                    ("covz_zone_cum", cand["covz_zone_cum"]), ("cov_centre", cand["cov_centre"])):
        rs = float(spearmanr(np.asarray(v, float)[m3], r50[m3]).statistic)
        res["R3_rank_correlation"][name] = rs
        md.append(f"| {name} | {rs:.2f} |")
    # W10: what the zones look like on the mean ray
    zt = pd.read_csv(W.OUT / "zones_mean_ray.csv")
    zt = zt[zt["order"].isin([3, 4])].copy()
    with np.errstate(divide="ignore", invalid="ignore"):
        zt["rel"] = zt.W * zt.rho_c ** (zt.order / 2) / np.abs(zt.a * zt.rho_c ** 2)
    md += ["", "## W10. The zones on the mean ray (`zones_mean_ray.csv`, lines of order 3 and 4)", "",
           "Relative half-width = half-width in frequency at the centre divided by |d| (W rho_c^(n/2) / |a rho_c^2|), lines with a centre. "
           "First zone = the zone with the smallest inner border.", "",
           "| set | lines with a centre | relative half-width: 10 % / median / 90 % | share above 1 | first zone: most frequent lines | first zone without an outer border | first zone without a centre | orbits |",
           "|---|---|---|---|---|---|---|---|"]
    res["zones_mean_ray"] = {}
    for s_ in SETS:
        q = zt[(zt.set == s_) & np.isfinite(zt.rho_c)]
        pc = np.nanpercentile(q.rel, [10, 50, 90])
        fz = zt[(zt.set == s_) & np.isfinite(zt.rho_in)]
        ff = fz.loc[fz.groupby("orbit_id").rho_in.idxmin()]
        names = ("(" + ff.k1.astype(str) + ", " + ff.k2.astype(str) + ") = " + ff.k0.astype(str)).value_counts().head(3)
        rec = {"lines_with_centre": int(len(q)), "rel_p10_p50_p90": [float(x) for x in pc], "share_above_1": float((q.rel > 1).mean()),
               "first_zone_lines": {k: int(v) for k, v in names.items()}, "first_zone_no_outer_border": int(np.isinf(ff.rho_out).sum()),
               "first_zone_no_centre": int(np.isinf(ff.rho_c).sum()), "orbits": int(len(ff))}
        res["zones_mean_ray"][s_] = rec
        md.append(f"| {s_} | {len(q)} | {pc[0]:.2f} / {pc[1]:.2f} / {pc[2]:.2f} | {rec['share_above_1']:.2f} | "
                  + "; ".join(f"{k}: {v}" for k, v in names.items()) + f" | {rec['first_zone_no_outer_border']} | {rec['first_zone_no_centre']} | {len(ff)} |")
    W.dump(res, W.OUT / "worst.json")
    (W.OUT / "worst.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
