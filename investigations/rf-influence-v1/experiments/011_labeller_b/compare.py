"""Compare labeller B with labeller A, with catalogue flags, published angles and benchmark verdicts.

    .env/bin/python experiments/011_labeller_b/compare.py

Reads  results/011_labeller_b/{bench,case2,case1,fig8sat821_rung0,chor462_rung0,*_mp}.jsonl
       results/labels_rung0/liliao_large__roadmap_case2.jsonl   (labeller A)
Writes results/011_labeller_b/compare_case2.csv, compare_hristov.csv, summary.json, tables.md

Catalogue flags and published angles are read here, after labelling, for comparison only.
"""
import collections
import csv
import json
import math

import numpy as np

from common import A_CASE2, OUT, read_jsonl

QS = [0.5, 0.9, 0.99, 1.0]


def q(x, qs=QS):
    x = np.asarray([v for v in x if v is not None and not (isinstance(v, float) and math.isnan(v))], float)
    if len(x) == 0:
        return [None] * len(qs)
    return [float(v) for v in np.quantile(x, qs)]


def fmt(v):
    if v is None:
        return "-"
    if isinstance(v, str):
        return v
    if isinstance(v, (int, np.integer)):
        return str(v)
    return f"{v:.2e}"


def table(header, rows):
    out = ["| " + " | ".join(header) + " |", "|" + "|".join("---" for _ in header) + "|"]
    for r in rows:
        out.append("| " + " | ".join(fmt(v) for v in r) + " |")
    return "\n".join(out)


def rho_sorted(rho):
    return sorted((complex(a, b) for a, b in rho), key=lambda c: (c.real, c.imag))


def rho_diff(r1, r2):
    a, b = rho_sorted(r1), rho_sorted(r2)
    return max(abs(x - y) for x, y in zip(a, b)), max(abs(x - y) / max(1.0, abs(x)) for x, y in zip(a, b))


def margin_B_formula(A, B):
    from rfi_b import reduce
    return reduce.margin_from_AB(A, B)["margin"]


def margin_sqrt_form(s1, s2, D):
    """The margin with the discriminant term scaled as sign(D) sqrt|D| = |rho1 - rho2| (or
    -2 |Im rho|).  This is the form labeller A's OUTPUT follows (inferred from its stored
    coefficients and margins and checked below; A's code was not read)."""
    return min(s1, s2, math.copysign(math.sqrt(abs(D)), D))


def margin_sqrt_from_coeffs(cA, cB):
    from rfi_b import reduce
    d = reduce.margin_from_AB(cA, cB)
    return margin_sqrt_form(d["s1"], d["s2"], d["D"])


def final_results(name):
    """Rung-0 results overridden by ladder results where they exist."""
    r0 = {r["id"]: r for r in read_jsonl(OUT / f"{name}_rung0.jsonl")}
    for r in read_jsonl(OUT / f"{name}_mp.jsonl"):
        r0[r["id"]] = r
    # forced multiprecision runs of named records (chosen after seeing where A and B differ)
    for r in read_jsonl(OUT / f"{name}_diag.jsonl"):
        if r["rung"] > 0:
            r0[r["id"]] = r
    return r0


if __name__ == "__main__":
    from rfi import catalog
    md = []
    summary = {}

    # ------------------------------------------------------------------ benchmarks
    bench = {r["id"]: r for r in read_jsonl(OUT / "bench.jsonl")}
    if bench:
        recs = catalog.load("benchmarks")
        rows, ok = [], 0
        for r in recs:
            b = bench[r["id"]]
            exp = "stable" if r["given"]["linearly_stable_expected"] else "unstable"
            ok += b["verdict"] == exp
            xc = None if b.get("xcheck_margin") is None else abs(b["xcheck_margin"] - b["margin"])
            rows.append([r["id"], r["given"]["stability_class_expected"], exp, b["verdict"], b["rung"], b["branch"],
                         f"{b['rho'][0][0]:.10g}{'' if b['rho'][0][1] == 0 else ' +- %.3gi' % abs(b['rho'][0][1])}",
                         f"{b['rho'][1][0]:.10g}", b["margin"], b["margin_err"], b["active_term"], b["closure_cart"],
                         b["sympl4"], b["recip_c3"], xc])
        md.append("### Benchmarks (21)\n\n" + table(
            ["id", "class expected", "expected", "B verdict", "rung", "branch", "rho_1", "rho_2", "margin", "margin_err",
             "active term", "closure", "sympl. residual 4x4", "reciprocity c3", "two branches: margin diff"], rows))
        summary["bench"] = {"n": len(recs), "agree_with_expected": ok,
                            "verdicts": dict(collections.Counter(b["verdict"] for b in bench.values()))}
        md.append(f"\nB verdict equals the expected verdict for {ok} of {len(recs)} benchmarks.\n")

    # ------------------------------------------------------------------ roadmap_case2: B against A
    B2 = {r["id"]: r for r in read_jsonl(OUT / "case2.jsonl")}
    if B2:
        A = {r["id"]: r for r in read_jsonl(A_CASE2) if r["id"] in B2}
        sample = {s["id"]: s for s in json.loads((OUT / "sample_case2.json").read_text())["sample"]}
        flags = {r["id"]: r["given"]["linearly_stable"] for r in catalog.load("liliao_large", "roadmap_case2") if r["id"] in B2}
        rows = []
        coeff_check = 0.0
        for i, b in B2.items():
            a = A[i]
            ar = a["runs"][-1]
            cA, cB = ar["coeffs"]
            # check the reading of A's two stored coefficients: rho roots of rho^2 - c0 rho + (c1 - 2)
            disc = cA * cA - 4 * (cB - 2)
            if disc >= 0:
                roots = sorted([(cA - math.sqrt(disc)) / 2, (cA + math.sqrt(disc)) / 2])
                coeff_check = max(coeff_check, max(abs(x - y) / max(1, abs(y)) for x, y in zip(roots, sorted(r_[0] for r_ in ar["rho"]))))
            mA_Bformula = margin_B_formula(cA, cB)
            d_abs, d_rel = rho_diff(b["rho"], ar["rho"])
            rows.append({
                "id": i, "stratum": sample[i]["stratum"], "catalogue_flag_stable": flags[i],
                "verdict_A": a["verdict"], "verdict_B": b["verdict"], "rung_B": b["rung"],
                "margin_A": a["margin"], "margin_B": b["margin"], "margin_err_A": a["margin_err"], "margin_err_B": b["margin_err"],
                "dmargin": b["margin"] - a["margin"], "margin_A_with_B_formula": mA_Bformula,
                "drho_abs": d_abs, "drho_rel": d_rel, "active_term_B": b["active_term"],
                "rho1_A": rho_sorted(ar["rho"])[1].real, "rho2_A": rho_sorted(ar["rho"])[0].real,
                "rho1_B": rho_sorted(b["rho"])[1].real, "rho2_B": rho_sorted(b["rho"])[0].real,
                "closure_A": ar["closure"], "closure_B": b["closure_cart"], "sympl4_B": b["sympl4"],
                "recip_c3_B": b["recip_c3"], "recip_det_B": b["recip_det"], "leak_B": b.get("leak"),
                "tol_spread_B": b["err_terms"]["tolerance_spread"], "recip_spread_B": b["err_terms"]["recip_margin_spread"],
                "spectral_radius_B": b["spectral_radius"],
                "margin_B_trace_subtraction": b["trace_sub_margin"],
                "dmargin_trace_subtraction_vs_A": b["trace_sub_margin"] - a["margin"],
                "drho_trace_subtraction_vs_A": rho_diff(b["trace_sub_rho"], ar["rho"])[0],
            })
        with open(OUT / "compare_case2.csv", "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
            w.writeheader()
            w.writerows(rows)
        n = len(rows)
        dm = np.array([abs(r["dmargin"]) for r in rows])
        mA = np.array([r["margin_A"] for r in rows])
        absA = np.abs(mA)
        near = np.array([r["stratum"] == "near300" for r in rows])
        dr = np.array([r["drho_abs"] for r in rows])
        drr = np.array([r["drho_rel"] for r in rows])
        conf = collections.Counter((r["verdict_A"], r["verdict_B"]) for r in rows)
        conf_near = collections.Counter((r["verdict_A"], r["verdict_B"]) for r in rows if r["stratum"] == "near300")
        md.append("### roadmap_case2: B against A (2,000 sampled orbits)\n")
        md.append(table(["A verdict", "B stable", "B unstable", "B undecided"],
                        [[va, conf[(va, "stable")], conf[(va, "unstable")], conf[(va, "undecided")]] for va in ("stable", "unstable", "undecided")]))
        md.append("\nSame table for the 300 orbits closest to the boundary:\n")
        md.append(table(["A verdict", "B stable", "B unstable", "B undecided"],
                        [[va, conf_near[(va, "stable")], conf_near[(va, "unstable")], conf_near[(va, "undecided")]] for va in ("stable", "unstable", "undecided")]))
        bins = [("all", np.ones(n, bool)), ("near300 (|margin_A| <= 1.9e-4)", near),
                ("|margin_A| < 1e-5", absA < 1e-5), ("1e-5 .. 1e-3", (absA >= 1e-5) & (absA < 1e-3)),
                ("1e-3 .. 1e-1", (absA >= 1e-3) & (absA < 1e-1)), ("0.1 .. 1 (unstable)", (absA >= 0.1) & (absA < 1)),
                (">= 1 (unstable)", absA >= 1), ("A stable", mA > 0), ("A unstable", mA < 0)]
        trows = []
        for name, msk in bins:
            if msk.sum() == 0:
                continue
            trows.append([name, int(msk.sum())] + q(dm[msk]) + q(dr[msk]) + q(drr[msk]))
        md.append("\nDistribution of |margin_B - margin_A| and of the index difference (largest over the two indices; "
                  "relative = divided by max(1, |rho|)), by distance from the boundary:\n")
        md.append(table(["subset", "n", "|dmargin| median", "90%", "99%", "max", "|drho| median", "90%", "99%", "max",
                         "rel |drho| median", "90%", "99%", "max"], trows))
        from scipy.stats import spearmanr
        sp = spearmanr(absA, dm)
        sp_rel = spearmanr(absA, drr)
        dis = [r for r in rows if r["verdict_A"] != r["verdict_B"]]
        dts = np.array([abs(r["dmargin_trace_subtraction_vs_A"]) for r in rows])
        drts = np.array([r["drho_trace_subtraction_vs_A"] for r in rows])
        errB = np.array([r["margin_err_B"] for r in rows])
        errA = np.array([r["margin_err_A"] for r in rows])
        md.append("\nDiagnosis of the difference. B also stores, as a diagnostic, the indices it gets from the same 8 x 8 "
                  "matrix WITHOUT reduction (four unit multipliers subtracted from the power sums). Its distance from A:\n")
        md.append(table(["quantity", "median", "90%", "99%", "max"], [
            ["|margin_B(reduced) - margin_A|"] + q(dm),
            ["|margin_B(trace subtraction) - margin_A|"] + q(dts),
            ["|rho_B(trace subtraction) - rho_A|"] + q(drts),
            ["B tolerance spread of the margin"] + q([r["tol_spread_B"] for r in rows]),
            ["B reciprocity spread of the margin"] + q([r["recip_spread_B"] for r in rows])]))
        md.append(f"\nShare of orbits with |margin_B - margin_A| <= margin_err_B: {np.mean(dm <= errB):.3f}; "
                  f"<= 10 margin_err_B: {np.mean(dm <= 10 * errB):.3f}; <= margin_err_A: {np.mean(dm <= errA):.3f}; "
                  f"<= 10 margin_err_A: {np.mean(dm <= 10 * errA):.3f}.\n")
        summary["case2_diagnosis"] = {
            "abs_dmargin_trace_subtraction_vs_A_quantiles": q(dts), "abs_drho_trace_subtraction_vs_A_quantiles": q(drts),
            "tol_spread_B_quantiles": q([r["tol_spread_B"] for r in rows]),
            "recip_spread_B_quantiles": q([r["recip_spread_B"] for r in rows]),
            "share_dmargin_le_errB": float(np.mean(dm <= errB)), "share_dmargin_le_10errB": float(np.mean(dm <= 10 * errB)),
            "share_dmargin_le_errA": float(np.mean(dm <= errA)), "share_dmargin_le_10errA": float(np.mean(dm <= 10 * errA)),
            "min_abs_margin_A_in_sample": float(absA.min()), "max_abs_dmargin_over_abs_margin_A": float((dm / absA).max()),
        }
        summary["case2"] = {
            "n": n, "confusion": {f"{a}->{b}": c for (a, b), c in conf.items()},
            "confusion_near300": {f"{a}->{b}": c for (a, b), c in conf_near.items()},
            "n_verdict_differences": len(dis),
            "n_opposite_signs": sum(1 for r in rows if r["margin_A"] * r["margin_B"] < 0),
            "abs_dmargin_quantiles_50_90_99_100": q(dm), "abs_drho_quantiles": q(dr), "rel_drho_quantiles": q(drr),
            "abs_dmargin_near300": q(dm[near]), "abs_dmargin_rest": q(dm[~near]),
            "spearman_absmarginA_vs_absdmargin": [float(sp.statistic), float(sp.pvalue)],
            "spearman_absmarginA_vs_rel_drho": [float(sp_rel.statistic), float(sp_rel.pvalue)],
            "A_coefficient_reading_check_max_rel": coeff_check,
            "max_abs_margin_A_minus_Bformula_on_A_coeffs": float(max(abs(r["margin_A"] - r["margin_A_with_B_formula"]) for r in rows)),
            "active_term_B": dict(collections.Counter(r["active_term_B"] for r in rows)),
            "B_vs_catalogue_flag": dict(collections.Counter(f"flag {'stable' if r['catalogue_flag_stable'] else 'unstable'} -> B {r['verdict_B']}" for r in rows)),
            "B_rungs": dict(collections.Counter(int(r["rung_B"]) for r in rows)),
            "closure_B_quantiles": q([r["closure_B"] for r in rows]), "closure_A_quantiles": q([r["closure_A"] for r in rows]),
            "sympl4_B_quantiles": q([r["sympl4_B"] for r in rows]), "recip_c3_B_quantiles": q([r["recip_c3_B"] for r in rows]),
            "recip_det_B_quantiles": q([r["recip_det_B"] for r in rows]), "leak_B_quantiles": q([r["leak_B"] for r in rows]),
            "margin_err_B_quantiles": q([r["margin_err_B"] for r in rows]), "margin_err_A_quantiles": q([r["margin_err_A"] for r in rows]),
            "min_abs_margin_over_err_B": float(min(abs(r["margin_B"]) / r["margin_err_B"] for r in rows)),
        }
        md.append(f"\nSpearman rank correlation between |margin_A| and |margin_B - margin_A|: {sp.statistic:.3f}; "
                  f"between |margin_A| and the relative index difference: {sp_rel.statistic:.3f}.\n")
        md.append(f"Verdict differences: {len(dis)} of {n}. Opposite margin signs: {summary['case2']['n_opposite_signs']}.\n")
        if dis:
            md.append(table(["id", "A", "B", "margin_A", "margin_B", "err_A", "err_B", "rung_B", "closure_B", "tol spread B", "recip spread B"],
                            [[r["id"], r["verdict_A"], r["verdict_B"], r["margin_A"], r["margin_B"], r["margin_err_A"], r["margin_err_B"],
                              r["rung_B"], r["closure_B"], r["tol_spread_B"], r["recip_spread_B"]] for r in sorted(dis, key=lambda r: abs(r["margin_A"]))]))
        md.append("\nInvariant checks of B on this sample (quantiles 50%, 90%, 99%, max):\n")
        md.append(table(["quantity", "median", "90%", "99%", "max"], [
            ["closure (Cartesian, max abs)"] + q([r["closure_B"] for r in rows]),
            ["symplectic residual of the reduced 4x4 map"] + q([r["sympl4_B"] for r in rows]),
            ["reciprocity |c3 - c1| / max(1, |A|)"] + q([r["recip_c3_B"] for r in rows]),
            ["reciprocity |det - 1|"] + q([r["recip_det_B"] for r in rows]),
            ["leak out of ker dH, ker dL"] + q([r["leak_B"] for r in rows]),
            ["margin_err (B)"] + q([r["margin_err_B"] for r in rows]),
            ["margin_err (A)"] + q([r["margin_err_A"] for r in rows])]))

    # ------------------------------------------------------------------ roadmap_case1
    B1 = {r["id"]: r for r in read_jsonl(OUT / "case1.jsonl")}
    if B1:
        vals = list(B1.values())
        cnt = collections.Counter(r["verdict"] for r in vals)
        m = np.array([r["margin"] for r in vals])
        e = np.array([r["margin_err"] for r in vals])
        md.append("### roadmap_case1 (500 sampled orbits; catalogue: all linearly stable; no labeller-A file)\n")
        md.append(table(["B verdict", "n", "margin min", "median", "max", "margin_err median", "max"],
                        [[v, c] + q([r["margin"] for r in vals if r["verdict"] == v], [0, 0.5, 1]) + q([r["margin_err"] for r in vals if r["verdict"] == v], [0.5, 1])
                         for v, c in cnt.items()]))
        ms = np.array([margin_sqrt_form(r["s1"], r["s2"], r["D"]) for r in vals])
        md.append(f"\nActive term of B's margin: {dict(collections.Counter(r['active_term'] for r in vals))}. With the discriminant "
                  f"term scaled as |rho1 - rho2| instead of D/4 the margin changes for {int((np.abs(ms - m) > 1e-12).sum())} of {len(vals)} orbits "
                  f"(largest ratio {float((ms / m).max()):.1f}); the sign never changes.\n")
        summary["case1_sqrt_form"] = {"n_changed": int((np.abs(ms - m) > 1e-12).sum()), "max_ratio": float((ms / m).max()),
                                      "margin_sqrt_quantiles_0_10_50_90_100": q(ms, [0, 0.1, 0.5, 0.9, 1])}
        summary["case1"] = {"n": len(vals), "verdicts": dict(cnt), "margin_quantiles_0_10_50_90_100": q(m, [0, 0.1, 0.5, 0.9, 1]),
                            "n_margin_below_1e-6": int((np.abs(m) < 1e-6).sum()), "n_margin_below_1e-3": int((np.abs(m) < 1e-3).sum()),
                            "margin_err_quantiles": q(e), "active_term": dict(collections.Counter(r["active_term"] for r in vals)),
                            "rungs": dict(collections.Counter(r["rung"] for r in vals)),
                            "closure_quantiles": q([r["closure_cart"] for r in vals]),
                            "sympl4_quantiles": q([r["sympl4"] for r in vals]), "recip_c3_quantiles": q([r["recip_c3"] for r in vals])}
        und = sorted((r for r in vals if r["verdict"] != "stable"), key=lambda r: abs(r["margin"]))
        if und:
            md.append("\nOrbits of the sample not returned linearly stable by B:\n")
            md.append(table(["id", "B verdict", "rung", "margin", "margin_err", "rho_1", "rho_2", "active term", "closure", "stopped"],
                            [[r["id"], r["verdict"], r["rung"], r["margin"], r["margin_err"], f"{r['rho'][0][0]:.12g}", f"{r['rho'][1][0]:.12g}",
                              r["active_term"], r["closure_cart"], r.get("stopped", "")[:60]] for r in und[:40]]))

    # ------------------------------------------------------------------ Sofia subsets
    hrows = []
    for name in ("fig8sat821", "chor462"):
        res = final_results(name)
        if not res:
            continue
        recs = catalog.load("hristov", name)
        r0 = {r["id"]: r for r in read_jsonl(OUT / f"{name}_rung0.jsonl")}
        conf = collections.Counter()
        ang = []
        for r in recs:
            b = res.get(r["id"])
            if b is None:
                continue
            flag = "stable" if r["given"]["linearly_stable"] else "unstable"
            conf[(flag, b["verdict"])] += 1
            row = {"subset": name, "id": r["id"], "period": float(r["period"]), "catalogue_flag": flag, "verdict_B": b["verdict"],
                   "rung_B": b["rung"], "margin_B": b.get("margin"), "margin_err_B": b.get("margin_err"), "closure_B": b.get("closure_cart"),
                   "dp_closure": r0[r["id"]].get("closure_cart"), "dp_verdict": r0[r["id"]]["verdict"], "reason": b.get("reason"),
                   "stopped": b.get("stopped", ""), "spectral_radius": b.get("spectral_radius"), "angle_diff": None, "margin_published": None}
            pa = r["given"].get("stability_angles")
            if pa and b.get("rho"):
                import mpmath
                with mpmath.workprec(200):
                    pub = sorted(2 * mpmath.cos(2 * mpmath.pi * mpmath.mpf(s)) for s in pa)
                    if b.get("rho_str"):
                        mine = sorted(mpmath.mpf(s[0]) for s in b["rho_str"])
                    else:
                        mine = sorted(mpmath.mpf(x[0]) for x in b["rho"])
                    row["angle_diff"] = float(max(abs(x - y) for x, y in zip(pub, mine)))
                    row["margin_published"] = float(min(2 - abs(pub[0]), 2 - abs(pub[1]), (pub[0] - pub[1]) ** 2 / 4))
                ang.append(row["angle_diff"])
            hrows.append(row)
        und = [h for h in hrows if h["subset"] == name and h["verdict_B"] == "undecided"]
        dec = [h for h in hrows if h["subset"] == name and h["verdict_B"] != "undecided"]
        md.append(f"### hristov {name} ({len(recs)} records)\n")
        md.append(table(["catalogue flag", "B stable", "B unstable", "B undecided"],
                        [[f, conf[(f, "stable")], conf[(f, "unstable")], conf[(f, "undecided")]] for f in ("stable", "unstable")]))
        summary[name] = {
            "n": len(recs), "confusion_flag_to_B": {f"{a}->{b}": c for (a, b), c in conf.items()},
            "rungs": dict(collections.Counter(h["rung_B"] for h in hrows if h["subset"] == name)),
            "decided_at_rung0": sum(1 for r in r0.values() if r["verdict"] != "undecided"),
            "dp_followed_closure_le_1e-6": sum(1 for r in r0.values() if r.get("closure_cart") is not None and r["closure_cart"] <= 1e-6),
            "n_with_published_angles": len(ang), "index_diff_vs_published_quantiles_50_90_99_100": q(ang),
            "n_ladder_runs": len(read_jsonl(OUT / f"{name}_mp.jsonl")), "n_forced_mp_runs": len(read_jsonl(OUT / f"{name}_diag.jsonl")),
            "final_verdicts": dict(collections.Counter(h["verdict_B"] for h in hrows if h["subset"] == name)),
            "undecided_at_rung0": sum(1 for r in r0.values() if r["verdict"] == "undecided"),
            "undecided_final_period_quantiles_0_50_100": q([h["period"] for h in und], [0, 0.5, 1]),
            "undecided_final_not_attempted_in_mp": sum(1 for h in und if int(h["rung_B"]) == 0),
            "undecided_final_after_mp": [h["id"] for h in und if int(h["rung_B"]) > 0],
            "smallest_decided_abs_margin": min((abs(h["margin_B"]) for h in dec), default=None),
            "undecided": len(und), "undecided_period_min": min((h["period"] for h in und), default=None),
            "decided_period_max": max((h["period"] for h in dec), default=None),
            "undecided_reasons": dict(collections.Counter((h["reason"] or "") + (" / " + h["stopped"][:50] if h["stopped"] else "") for h in und)),
        }
        md.append(f"\nPublished stability angles available for {len(ang)} records; |rho_B - 2 cos(2 pi nu_published)|: "
                  f"median {fmt(q(ang)[0])}, max {fmt(q(ang)[3])}.\n")
    # ------------------------------------------------------------------ Sofia subsets: B against A (audit files)
    # Labeller A's rung-0 results for these subsets were written by the audit task (experiment 010)
    # while this experiment ran.  They are read here as found; checksum and time are recorded.
    import hashlib
    import os
    import time as _time
    AUD = OUT.parent / "010_label_audit" / "runs"
    for name in ("fig8sat821", "chor462"):
        fA = AUD / f"{name}.rung0.jsonl"
        r0 = {r["id"]: r for r in read_jsonl(OUT / f"{name}_rung0.jsonl")}
        if not fA.exists() or not r0:
            continue
        Aa = {r["id"]: r for r in read_jsonl(fA)}
        fin = final_results(name)
        common_ids = [i for i in r0 if i in Aa and Aa[i].get("margin") is not None and r0[i].get("margin") is not None]
        conf0 = collections.Counter((Aa[i]["verdict"], r0[i]["verdict"]) for i in common_ids)
        conff = collections.Counter((Aa[i]["verdict"], fin[i]["verdict"]) for i in common_ids)
        both_dp = [i for i in common_ids if Aa[i].get("rung", 0) == 0]
        # (1) is the sqrt form really what A's output follows?  recompute A's margin from A's coefficients
        infer = np.array([abs(margin_sqrt_from_coeffs(*Aa[i]["runs"][-1]["coeffs"]) - Aa[i]["runs"][-1]["margin"])
                          / max(1.0, abs(Aa[i]["runs"][-1]["margin"])) for i in both_dp])
        # (2) raw difference (two different discriminant scalings), (3) same scaling on both sides
        raw = np.array([abs(Aa[i]["margin"] - r0[i]["margin"]) / max(1.0, abs(Aa[i]["margin"])) for i in both_dp])
        mB_sqrt = {i: margin_sqrt_form(r0[i]["s1"], r0[i]["s2"], r0[i]["D"]) for i in both_dp}
        mA_Bform = {i: margin_B_formula(*Aa[i]["runs"][-1]["coeffs"]) for i in both_dp}
        dmr = np.array([abs(Aa[i]["margin"] - mB_sqrt[i]) for i in both_dp])
        rel = np.array([abs(Aa[i]["margin"] - mB_sqrt[i]) / max(1.0, abs(Aa[i]["margin"])) for i in both_dp])
        relB = np.array([abs(mA_Bform[i] - r0[i]["margin"]) / max(1.0, abs(r0[i]["margin"])) for i in both_dp])
        drho = np.array([rho_diff(r0[i]["rho"], Aa[i]["runs"][-1]["rho"])[1] for i in both_dp])
        errA = np.array([Aa[i]["margin_err"] for i in both_dp])
        errB = np.array([r0[i]["margin_err"] for i in both_dp])
        actB = collections.Counter(r0[i]["active_term"] for i in both_dp)
        dB = np.array([abs(mA_Bform[i] - r0[i]["margin"]) for i in both_dp])     # D/4 form on both sides, absolute
        dec = [i for i in both_dp if Aa[i]["verdict"] != "undecided" and r0[i]["verdict"] != "undecided"]
        opp = [i for i in common_ids if Aa[i]["verdict"] != "undecided" and fin[i]["verdict"] != "undecided" and Aa[i]["verdict"] != fin[i]["verdict"]]
        opp0 = [i for i in dec if Aa[i]["verdict"] != r0[i]["verdict"]]
        md.append(f"### hristov {name}: B against labeller A's audit file `results/010_label_audit/runs/{name}.rung0.jsonl`\n")
        md.append("A (rung 0) against B (rung 0, double precision):\n")
        md.append(table(["A verdict", "B stable", "B unstable", "B undecided"],
                        [[va, conf0[(va, "stable")], conf0[(va, "unstable")], conf0[(va, "undecided")]] for va in ("stable", "unstable", "undecided")]))
        md.append("\nA (rung 0) against B (final, after the multiprecision ladder where it was run):\n")
        md.append(table(["A verdict", "B stable", "B unstable", "B undecided"],
                        [[va, conff[(va, "stable")], conff[(va, "unstable")], conff[(va, "undecided")]] for va in ("stable", "unstable", "undecided")]))
        md.append(f"\nMargins at rung 0 (n = {len(both_dp)}; differences divided by max(1, |margin|)):\n")
        md.append(table(["quantity", "median", "90%", "99%", "max"], [
            ["raw: |margin_B - margin_A| (two discriminant scalings)"] + q(raw),
            ["same scaling, A's form (sqrt) applied to B's indices"] + q(rel),
            ["same scaling, B's form (D/4) applied to A's coefficients"] + q(relB),
            ["index difference, relative"] + q(drho),
            ["check: A's margin recomputed from A's coefficients with the sqrt form"] + q(infer),
            ["margin_err A"] + q(errA), ["margin_err B"] + q(errB)]))
        md.append(f"\nB's active term on this subset: {dict(actB)}. Opposite decided verdicts: {len(opp0)} at rung 0, "
                  f"{len(opp)} against B final. Share of records with |difference| <= 10 margin_err: {np.mean(dmr <= 10 * errA):.3f} "
                  f"(A's scaling, A's error estimate); {np.mean(dB <= 10 * errB):.3f} (B's scaling, B's error estimate).\n")
        diffs = sorted(i for i in common_ids if Aa[i]["verdict"] != r0[i]["verdict"])
        diag = {r["id"]: r for r in read_jsonl(OUT / f"{name}_diag.jsonl")}
        mpres = {r["id"]: r for r in read_jsonl(OUT / f"{name}_mp.jsonl")}
        if diffs:
            drows = []
            for i in diffs:
                mp_ = mpres.get(i) or diag.get(i)
                mpv = "-" if mp_ is None else f"{mp_['verdict']} (rung {mp_['rung']})"
                mps = None if mp_ is None or mp_["rung"] == 0 else margin_sqrt_form(mp_["s1"], mp_["s2"], mp_["D"])
                drows.append([i, f"{r0[i]['period']:.0f}", Aa[i]["verdict"], Aa[i]["margin"], Aa[i]["margin_err"], r0[i]["verdict"],
                              mB_sqrt.get(i), r0[i]["margin"], r0[i]["margin_err"], r0[i]["active_term"], mpv, mps,
                              None if mp_ is None or mp_["rung"] == 0 else mp_["margin"], None if mp_ is None else mp_["margin_err"]])
            md.append("Records where the rung-0 verdicts differ (never opposite; one side undecided):\n")
            md.append(table(["id", "T", "A verdict", "margin_A", "err_A", "B verdict (rung 0)", "margin_B sqrt form", "margin_B (D/4)", "err_B",
                             "B active term", "B multiprecision", "mp margin sqrt form", "mp margin (D/4)", "mp err"], drows))
        summary[name + "_vs_A_audit"] = {
            "A_file": str(fA.relative_to(OUT.parent.parent)), "A_file_sha256": hashlib.sha256(fA.read_bytes()).hexdigest(),
            "A_file_mtime": _time.strftime("%Y-%m-%d %H:%M:%S", _time.localtime(os.path.getmtime(fA))),
            "n_common": len(common_ids), "confusion_A0_to_B0": {f"{a}->{b}": c for (a, b), c in conf0.items()},
            "confusion_A0_to_Bfinal": {f"{a}->{b}": c for (a, b), c in conff.items()},
            "rel_dmargin_raw_quantiles_50_90_99_100": q(raw), "rel_dmargin_same_scaling_sqrt_quantiles": q(rel),
            "rel_dmargin_same_scaling_D4_quantiles": q(relB), "rel_drho_quantiles": q(drho),
            "A_margin_form_inference_check_quantiles": q(infer), "B_active_term": dict(actB),
            "share_same_scaling_diff_le_10errA": float(np.mean(dmr <= 10 * errA)),
            "share_same_scaling_diff_le_10errB": float(np.mean(dB <= 10 * errB)),
            "ids_beyond_10errA": sorted(i for i, d, e in zip(both_dp, dmr, errA) if d > 10 * e),
            "ids_beyond_10errB": sorted(i for i, d, e in zip(both_dp, dB, errB) if d > 10 * e),
            "n_rel_raw_gt_0.1": int((raw > 0.1).sum()), "n_rel_same_scaling_gt_1e-6": int((rel > 1e-6).sum()),
            "opposite_decided_verdicts_rung0": opp0, "opposite_decided_verdicts_vs_B_final": opp,
            "A_decided_B0_undecided": sorted(i for i in common_ids if Aa[i]["verdict"] != "undecided" and r0[i]["verdict"] == "undecided"),
            "A_undecided_B0_decided": sorted(i for i in common_ids if Aa[i]["verdict"] == "undecided" and r0[i]["verdict"] != "undecided"),
        }
        for h in hrows:
            if h["subset"] == name and h["id"] in Aa:
                h["verdict_A_rung0"] = Aa[h["id"]]["verdict"]
                h["margin_A_rung0"] = Aa[h["id"]].get("margin")
                h["margin_err_A_rung0"] = Aa[h["id"]].get("margin_err")
                h["margin_B_rung0"] = r0[h["id"]].get("margin")
                h["margin_err_B_rung0"] = r0[h["id"]].get("margin_err")
    if hrows:
        keys = []
        for h in hrows:
            for k in h:
                if k not in keys:
                    keys.append(k)
        hrows = [{k: h.get(k) for k in keys} for h in hrows]
        with open(OUT / "compare_hristov.csv", "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(hrows[0].keys()))
            w.writeheader()
            w.writerows(hrows)

    (OUT / "summary.json").write_text(json.dumps(summary, indent=1))
    (OUT / "tables.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))
    print(json.dumps(summary, indent=1))
