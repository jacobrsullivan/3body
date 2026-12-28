"""EXPLORATORY (post hoc). Question 4: what separates the graded scores.

Partial rank correlations (ranks, then partial Pearson correlation of the ranks) of S2, S3, S4
with rho_50, controlling for S0 and for each other; the same within margin strata; and, added
post hoc, a quantity of the LINEARISED flow alone: L = median linear transient amplification of
the shape excursion (d01_linear_departure.py) and kappa_tot. The orbits where S4 misses the
measured radius by the largest factor, with the numbers behind a diagnosis of each.
Writes results/084_opening1_diagnosis/q4_*.{json,md}.
"""
import json
import math

import numpy as np
from scipy import stats

import diag_lib as dl
from rfi import normal_form as nf

NB = 2000


def prank(x, y, controls):
    """Partial Spearman correlation of x and y given the columns of `controls`."""
    rx, ry = stats.rankdata(x), stats.rankdata(y)
    if len(controls):
        C = np.column_stack([np.ones(len(x))] + [stats.rankdata(c) for c in controls])
        rx = rx - C @ np.linalg.lstsq(C, rx, rcond=None)[0]
        ry = ry - C @ np.linalg.lstsq(C, ry, rcond=None)[0]
    if np.ptp(rx) == 0 or np.ptp(ry) == 0:
        return float("nan")
    return float(np.corrcoef(rx, ry)[0, 1])


def with_ci(x, y, controls, rng, groups=None):
    x, y = np.asarray(x, float), np.asarray(y, float)
    controls = [np.asarray(c, float) for c in controls]
    v = prank(x, y, controls)
    bs = []
    n = len(x)
    for _ in range(NB):
        ix = rng.integers(0, n, n)
        b = prank(x[ix], y[ix], [c[ix] for c in controls])
        if np.isfinite(b):
            bs.append(b)
    lo, hi = np.percentile(bs, [2.5, 97.5])
    return {"value": v, "ci95": [float(lo), float(hi)], "n": n}


def main():
    T = dl.load_table()
    lin = {r["id"]: r for r in json.loads((dl.OUT / "linear_departure.json").read_text())["orbits"]}
    st = [o for o in T if o["verdict"] == "stable"]
    rng = np.random.default_rng(dl.SEED)
    F = {"S0": [o["margin"] for o in st], "S1": [o["scores"]["S1_resdist"] for o in st],
         "S2": [o["scores"]["S2_twist_reach"] for o in st], "S3": [o["scores"]["S3_nf_radius"] for o in st],
         "S4": [o["scores"]["S4_combined"] for o in st], "S5": [o["scores"]["S5_twist_cond"] for o in st],
         "L": [-lin[o["id"]]["fresh"]["amp_lin_2000_quantiles_5_25_50_75_95"][2] for o in st],
         "kappa": [-o["kappa"]["kappa_tot"] for o in st],
         "margin_rho": [o["margin_rho"] for o in st],
         "delta4": [o["delta4"] for o in st],
         "tau_max": [-float(np.abs(o["tau_hat"]).max()) for o in st]}
    F = {k: np.array(v, float) for k, v in F.items()}
    strat = np.array([o["stratum"] for o in st])
    out = {"note": "L, kappa and tau_max enter with a minus sign so that 'larger = larger predicted radius' for every column"}
    specs = [("S0", []), ("S1", []), ("S2", []), ("S3", []), ("S4", []), ("L", []), ("kappa", []), ("tau_max", []),
             ("delta4", []), ("margin_rho", []),
             ("S2", ["S0"]), ("S3", ["S0"]), ("S4", ["S0"]), ("S2", ["S3"]), ("S3", ["S2"]), ("S2", ["S0", "S3"]),
             ("S3", ["S0", "S2"]), ("S2", ["S0", "S1"]), ("S4", ["S0", "S1"]),
             ("S2", ["L"]), ("S3", ["L"]), ("S4", ["L"]), ("L", ["S2"]), ("L", ["S4"]), ("L", ["S0"]),
             ("S2", ["L", "kappa"]), ("S4", ["L", "kappa"]), ("S2", ["tau_max"]), ("tau_max", ["S2"]),
             ("S2", ["delta4"]), ("delta4", ["tau_max"])]
    for v in ("primary", "departure_off"):
        y = np.array([o["o3"][v]["rho50"] for o in st])
        res = {}
        for x, c in specs:
            res[x + (" | " + ", ".join(c) if c else "")] = with_ci(F[x], y, [F[k] for k in c], rng)
        # differences of plain Spearman correlations, paired bootstrap
        diffs = {}
        for a, b in (("S4", "S0"), ("S2", "S0"), ("S4", "L"), ("S2", "L"), ("S2", "S4"), ("S2", "S3")):
            bs = []
            for _ in range(NB):
                ix = rng.integers(0, len(y), len(y))
                bs.append(prank(F[a][ix], y[ix], []) - prank(F[b][ix], y[ix], []))
            diffs[f"{a} - {b}"] = {"value": prank(F[a], y, []) - prank(F[b], y, []),
                                   "ci95_one_resampling_group": np.percentile(bs, [2.5, 97.5]).tolist()}
        within = {}
        for s in ("st1", "st2", "st3", "st4"):
            m = strat == s
            within[s] = {"n": int(m.sum()), "censored_below": int(sum(o["o3"][v]["rho50_code"] == -1 for o in st if o["stratum"] == s))}
            for x in ("S0", "S1", "S2", "S3", "S4", "L"):
                within[s][x] = with_ci(F[x][m], y[m], [], rng)
            within[s]["S2 | S0"] = with_ci(F["S2"][m], y[m], [F["S0"][m]], rng)
            within[s]["S2 | L"] = with_ci(F["S2"][m], y[m], [F["L"][m]], rng)
        out[v] = {"all_141": res, "differences_of_spearman": diffs, "within_strata": within}
    # correlations among the scores themselves
    names = ["S0", "S1", "S2", "S3", "S4", "L", "kappa", "tau_max", "delta4"]
    out["spearman_among_scores"] = {a: {b: prank(F[a], F[b], []) for b in names} for a in names}
    out["S4_equals"] = {"S2": int(sum(o["scores"]["S4_combined"] == o["scores"]["S2_twist_reach"] for o in st)),
                        "S3": int(sum(o["scores"]["S4_combined"] == o["scores"]["S3_nf_radius"] for o in st))}
    sub = [o for o in st if o["scores"]["S4_combined"] == o["scores"]["S3_nf_radius"]]
    for v in ("primary", "departure_off"):
        y = np.array([o["o3"][v]["rho50"] for o in sub])
        out["S4_equals"][v + "_where_S4_is_S3"] = {
            "n": len(sub), "spearman_S2": prank([o["scores"]["S2_twist_reach"] for o in sub], y, []),
            "spearman_S3": prank([o["scores"]["S3_nf_radius"] for o in sub], y, [])}
        sub2 = [o for o in st if o["scores"]["S4_combined"] == o["scores"]["S2_twist_reach"]]
        y2 = np.array([o["o3"][v]["rho50"] for o in sub2])
        out["S4_equals"][v + "_where_S4_is_S2"] = {
            "n": len(sub2), "spearman_S2": prank([o["scores"]["S2_twist_reach"] for o in sub2], y2, []),
            "spearman_S3": prank([o["scores"]["S3_nf_radius"] for o in sub2], y2, [])}

    # ---- worst misses of S4
    def rho_of(o, s):
        return math.sqrt(s * o["action_unit"] / (2 * math.pi * o["kappa"]["kappa_tot"]))
    worst = {}
    for v in ("departure_off", "primary"):
        rows = []
        for o in st:
            code = o["o3"][v]["rho50_code"]
            r4, r2, r3 = (rho_of(o, o["scores"][k]) for k in ("S4_combined", "S2_twist_reach", "S3_nf_radius"))
            r50 = o["o3"][v]["rho50"]
            # for an orbit censored below the ladder the ratio is an upper bound
            rows.append({"short": o["short"], "stratum": o["stratum"], "margin": o["margin"], "omega": o["omega"],
                         "sigma": o["sigma"], "rho50": r50, "code": code, "rho_S4": r4, "rho_S2": r2, "rho_S3": r3,
                         "log10_ratio_S4": math.log10(r50 / r4), "log10_ratio_S2": math.log10(r50 / r2),
                         "S4_is": "S3" if o["scores"]["S4_combined"] == o["scores"]["S3_nf_radius"] else "S2",
                         "S3_limited_by": ("cubic" if 1.0 / o["h3_max"] < 1.0 / o["h2_max"] ** 2 else "quadratic"),
                         "min_divisor_cubic": o["min_divisor_cubic"], "min_divisor_quadratic": o["min_divisor_quadratic"],
                         "s2_detail": o["s2_detail"], "lin_dep": lin[o["id"]]["fresh"]["share_above_10"],
                         "kappa_tot": o["kappa"]["kappa_tot"], "cond_V": o["cond_V"], "tau_err_rel": o["tau_err_rel"],
                         "delta4": o["delta4"], "share": o["o3"][v]["share"],
                         "share_off": o["o3"]["departure_off"]["share"],
                         "counts_first_fail": None,
                         "nearest": [{"k": r["k"] + [r["k0"]], "order": r["order"], "dist": r["dist"],
                                      "kind": nf.resonance_kind(r["k"], o["sigma"])} for r in nf.resonances(o["omega"], 8)[:3]]})
        rr = np.array([r["log10_ratio_S4"] for r in rows])
        med = float(np.median([r["log10_ratio_S4"] for r in rows if r["code"] == 0]))
        order = np.argsort(rr)
        worst[v] = {"median_log10_ratio_uncensored": med,
                    "S4_too_large": [rows[i] for i in order[:8]],
                    "S4_too_small": [rows[i] for i in order[::-1][:8]]}
    out["worst_S4"] = worst
    dl.write_json(dl.OUT / "q4_summary.json", out)

    md = ["# Question 4 tables (EXPLORATORY, post hoc; written by d06_graded_scores.py)\n"]
    md.append("L = minus the median linear transient amplification (linearised flow only; post-hoc addition); kappa = minus "
              "kappa_tot; tau_max = minus the largest entry of |tau_hat|; delta4 = distance to the nearest resonance of order <= 4. "
              "Intervals: 95 % bootstrap over orbits, one resampling group, 2,000 replicates, seed 20261226.\n")
    md.append("\n## (Partial) Spearman correlation with rho_50, 141 linearly stable orbits\n")
    keys = list(out["primary"]["all_141"].keys())
    md.append(dl.md_table(["score (given = controlling for)", "primary label", "departure bound off"],
                          [[k.replace(" | ", " given "), *[f"{out[v]['all_141'][k]['value']:.3f} [{out[v]['all_141'][k]['ci95'][0]:.3f}, "
                                                           f"{out[v]['all_141'][k]['ci95'][1]:.3f}]" for v in ("primary", "departure_off")]]
                           for k in keys]))
    md.append("\n## Differences of Spearman correlations with rho_50 (paired bootstrap)\n")
    md.append(dl.md_table(["difference", "primary label", "departure bound off"],
                          [[k, *[f"{out[v]['differences_of_spearman'][k]['value']:.3f} "
                                 f"[{out[v]['differences_of_spearman'][k]['ci95_one_resampling_group'][0]:.3f}, "
                                 f"{out[v]['differences_of_spearman'][k]['ci95_one_resampling_group'][1]:.3f}]"
                                 for v in ("primary", "departure_off")]] for k in out["primary"]["differences_of_spearman"]]))
    for v in ("primary", "departure_off"):
        md.append(f"\n## Within margin strata, label: {v}\n")
        cols = ["S0", "S1", "S2", "S3", "S4", "L", "S2 | S0", "S2 | L"]
        rws = []
        for s in ("st1", "st2", "st3", "st4"):
            w = out[v]["within_strata"][s]
            rws.append([s, w["n"], w["censored_below"]] + [f"{w[c]['value']:.2f} [{w[c]['ci95'][0]:.2f}, {w[c]['ci95'][1]:.2f}]" for c in cols])
        md.append(dl.md_table(["stratum", "n", "rho_50 below the ladder"] + [c.replace(" | ", " given ") for c in cols], rws))
    md.append("\n## Spearman correlations among the scores\n")
    md.append(dl.md_table([""] + names, [[a] + ["%.2f" % out["spearman_among_scores"][a][b] for b in names] for a in names]))
    for v in ("departure_off", "primary"):
        for side, title in (("S4_too_large", "S4 predicts too large a radius"), ("S4_too_small", "S4 predicts too small a radius")):
            md.append(f"\n## Worst misses, label {v}: {title} (median log10(rho_50 / rho_S4) of the uncensored orbits: "
                      f"{worst[v]['median_log10_ratio_uncensored']:.2f})\n")
            rws = []
            for r in worst[v][side]:
                sd = r["s2_detail"]
                dv = r["min_divisor_cubic"] if r["S3_limited_by"] == "cubic" else r["min_divisor_quadratic"]
                rws.append([r["short"], r["stratum"], dl.fmt(r["margin"], 2), "%.4f, %.4f" % tuple(r["omega"]),
                            "/".join("%+d" % s for s in r["sigma"]),
                            dl.fmt(r["rho50"], 2) + (" (below ladder)" if r["code"] == -1 else ""), dl.fmt(r["rho_S4"], 2),
                            dl.fmt(r["rho_S2"], 2), dl.fmt(r["rho_S3"], 2), "%.2f" % r["log10_ratio_S4"], "%.2f" % r["log10_ratio_S2"],
                            f"{r['S4_is']}; S3 from {r['S3_limited_by']} term, smallest divisor {dl.fmt(dv['min_divisor'], 2)} at k={tuple(dv['k'])}",
                            f"{tuple(sd['k'])}={sd['k0']} d={dl.fmt(sd['dist'], 2)} mode {sd['mode'] + 1}",
                            "; ".join(f"{tuple(n['k'][:2])}={n['k'][2]} o{n['order']} {n['kind'][:3]} d={dl.fmt(n['dist'], 2)}" for n in r["nearest"]),
                            "%.2f" % r["lin_dep"], dl.fmt(r["kappa_tot"], 3), " ".join("%.2f" % x for x in r["share"][:7])])
            md.append(dl.md_table(["orbit", "stratum", "margin", "omega1, omega2", "Krein", "rho_50", "rho_S4", "rho_S2", "rho_S3",
                                   "log10(rho_50 / rho_S4)", "log10(rho_50 / rho_S2)", "what S4 is", "resonance of S2",
                                   "nearest resonances to order 8", "linear departure share", "kappa_tot",
                                   "share at rho = 1e-5 ... 1e-2"], rws))
    (dl.OUT / "q4_tables.md").write_text("\n".join(md))
    print("\n".join(md))
    print(json.dumps(out["S4_equals"], indent=1))


if __name__ == "__main__":
    main()
