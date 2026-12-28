"""Experiment 071: tables from 03_recompute_orbits.py and 04_long_horizon.py (no integration).

    .env/bin/python experiments/071_regular_pilot_verify/06_compare_recompute.py

Outputs (results/071_regular_pilot_verify/): recompute_compare.json, long_compare.json and the
same as markdown in recompute_tables.md.
"""
from __future__ import annotations

import collections
import json
import math

import v_common as V
from v_common import OUT

import numpy as np  # noqa: E402
from scipy import stats  # noqa: E402

RHO = {0: 1e-4, 2: 1e-3}
LAB = {"primary (drift + MEGNO, departed on)": dict(), "MEGNO only, departed on": dict(drift=None)}


def md(headers, rows):
    return "\n".join(["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
                     + ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]) + "\n"


def f2(x):
    return "-" if x is None else f"{x:.2f}"


def recompute():
    pick = json.loads((OUT / "recompute_pick.json").read_text())
    margins = {m["id"]: m for m in json.loads((OUT / "recompute_margins.json").read_text())}
    new = collections.defaultdict(list)
    for r in V.read_jsonl(OUT / "recompute_neighbours.jsonl"):
        new[(r["orbit"], r["id"].split("|")[1])].append(r)
    out = {"margins": [], "shares": [], "reproduction": {}, "summary": {}}
    pilot = {}
    for fam in V.FAMILIES:
        _, _, neigh = V.load_family(fam)
        pilot.update(neigh)
    # ---- margins ----
    for p in pick:
        m = margins[p["id"]]
        a_c, a_r, b_c, b_r = m["A_catalogue"], m["A_refined"], m["B_catalogue"], m["B_refined"]
        row = {"orbit": V.short(p["id"]), "stratum": p["stratum"],
               "pilot_margin_family": m["pilot_margin_family"], "A_catalogue": a_c["margin"],
               "abs_diff_family": abs(a_c["margin"] - m["pilot_margin_family"]),
               "pilot_margin_refined": m["pilot_margin_refined"], "A_refined": a_r["margin"],
               "abs_diff_refined": abs(a_r["margin"] - m["pilot_margin_refined"]),
               "B_catalogue": b_c["margin"], "B_refined": b_r["margin"],
               "B_minus_A_refined": b_r["margin"] - a_r["margin"],
               "B_minus_A_refined_over_err": abs(b_r["margin"] - a_r["margin"]) / max(a_r["margin_err"] or 0, b_r["margin_err"] or 0, 1e-300),
               "B_minus_A_refined_relative": abs(b_r["margin"] - a_r["margin"]) / abs(a_r["margin"]),
               "err_A_refined": a_r["margin_err"], "err_B_refined": b_r["margin_err"],
               "verdicts_A_cat_A_ref_B_cat_B_ref": [a_c["verdict"], a_r["verdict"], b_c["verdict"], b_r["verdict"]],
               "pilot_verdict_refined": m["pilot_verdict_refined"],
               "sign_agrees_everywhere": len({x > 0 for x in (m["pilot_margin_family"], m["pilot_margin_refined"], a_c["margin"],
                                                              a_r["margin"], b_c["margin"], b_r["margin"])}) == 1,
               "scales_rel_diff_R_vs_pilot": max(abs(m["scales"]["R"][k] / m["scales"]["pilot"][k] - 1) for k in ("ell", "u", "d_min", "r_max")),
               "scales_rel_diff_C_vs_pilot": max(abs(m["scales"]["C"][k] / m["scales"]["pilot"][k] - 1) for k in ("ell", "u", "d_min", "r_max"))}
        out["margins"].append(row)
    # ---- shares ----
    n_cells = n_inside = n_p05 = 0
    for lname, kw in LAB.items():
        for p in pick:
            for j, rho in RHO.items():
                old = [r for r in pilot[p["id"]] if r["rho_index"] == j]
                rr = [r for r in new[(p["id"], "R")] if r["rho_index"] == j]
                cc = [r for r in new[(p["id"], "C")] if r["rho_index"] == j]
                k0, n0 = sum(V.my_label(r, 2000, **kw) == "regular" for r in old), len(old)
                k1, n1 = sum(V.my_label(r, 2000, **kw) == "regular" for r in rr), len(rr)
                k2, n2 = sum(V.my_label(r, 2000, **kw) == "regular" for r in cc), len(cc)
                pval = float(stats.fisher_exact([[k0, n0 - k0], [k1, n1 - k1]])[1])
                lo0, hi0 = V.wilson(k0, n0)
                lo1, hi1 = V.wilson(k1, n1)
                # R against C at equal (seed, rho index, k). These turned out NOT to be the same neighbours:
                # rfi.neighbourhood.normal_basis takes its basis from an SVD null space, which changes
                # discontinuously when the reference state changes by 1e-10 (see draw_identity below).
                cmap = {r["k"]: r for r in cc}
                flips = sum((V.my_label(r, 2000, **kw) == "regular") != (V.my_label(cmap[r["k"]], 2000, **kw) == "regular")
                            for r in rr if r["k"] in cmap)
                row = {"label": lname, "orbit": V.short(p["id"]), "stratum": p["stratum"], "rho": rho,
                       "pilot": [k0, n0], "pilot_share": k0 / n0, "pilot_wilson": [lo0, hi0],
                       "new_seed_refined": [k1, n1], "new_share": k1 / n1, "new_wilson": [lo1, hi1],
                       "new_seed_catalogue": [k2, n2], "catalogue_share": k2 / n2 if n2 else None,
                       "fisher_p_pilot_vs_new": pval, "new_share_inside_pilot_wilson": bool(lo0 <= k1 / n1 <= hi0),
                       "wilson_intervals_overlap": bool(lo0 <= hi1 and lo1 <= hi0),
                       "paired_flips_refined_vs_catalogue": int(flips),
                       "Y_pilot": int(k0 / n0 >= 0.9), "Y_new": int(k1 / n1 >= 0.9), "Y_catalogue": int(k2 / n2 >= 0.9) if n2 else None}
                out["shares"].append(row)
                if lname.startswith("primary"):
                    n_cells += 1
                    n_inside += row["wilson_intervals_overlap"]
                    n_p05 += pval < 0.05
    out["summary"] = {"cells_primary": n_cells, "cells_wilson_overlap": n_inside, "cells_fisher_p_below_0.05": n_p05,
                      "expected_p_below_0.05_by_chance": 0.05 * n_cells}
    # ---- exact reproduction (variant P: pilot seed, pilot state, k < 4) ----
    n = same_status = 0
    dmax = mmax = 0.0
    for p in pick:
        old = {(r["rho_index"], r["k"]): r for r in pilot[p["id"]]}
        for r in new[(p["id"], "P")]:
            o = old[(r["rho_index"], r["k"])]
            n += 1
            same_status += (r["status"] == o["status"]) and all(
                V.my_label(r, h) == V.my_label(o, h) for h in (1000, 2000))
            for h in ("1000", "2000"):
                a, b = r["horizons"].get(h, {}), o["horizons"].get(h, {})
                if a.get("alive") and b.get("alive"):
                    dmax = max(dmax, abs(a["drift"] - b["drift"]) / max(abs(b["drift"]), 1e-300))
                    mmax = max(mmax, abs(a["megno"] - b["megno"]))
    out["reproduction"] = {"runs": n, "same_status_and_labels": same_status, "max_relative_drift_difference": dmax,
                           "max_megno_difference": mmax}
    # are the neighbours of variants R and C (same seed, states differing by the refinement) the same?
    ident = []
    for p in pick:
        r_, c_ = ({(r["rho_index"], r["k"]): r for r in new[(p["id"], t)]} for t in ("R", "C"))
        rel = [abs(r_[k]["excursion_first_period"] / c_[k]["excursion_first_period"] - 1) for k in r_ if k in c_]
        ident.append({"orbit": V.short(p["id"]), "phase_difference_max": max(abs(r_[k]["phase"] - c_[k]["phase"]) for k in r_ if k in c_),
                      "first_period_excursion_relative_difference_median": float(np.median(rel)),
                      "first_period_excursion_relative_difference_max": float(max(rel))})
    out["draw_identity_refined_vs_catalogue"] = ident
    V.write_json(OUT / "recompute_compare.json", out)
    return out


def long_horizon():
    path = OUT / "long_neighbours.jsonl"
    if not path.exists():
        return None
    prep, _, neigh = V.load_family("roadmap_case2")
    runs = collections.defaultdict(list)
    for r in V.read_jsonl(path):
        runs[r["orbit"]].append(r)
    out = {"orbits": [], "reproduction": {}, "label_agreement": {}}
    n = same = 0
    dmax = 0.0
    agree = {k: collections.Counter() for k in ("drift+MEGNO at 2000 vs drift+MEGNO at 8000", "MEGNO only at 2000 vs drift+MEGNO at 8000",
                                                "MEGNO only at 2000 vs MEGNO only at 8000")}
    for oid in json.loads((OUT / "long_orbits.json").read_text()):
        rs = runs.get(oid, [])
        if not rs:
            continue
        p = prep[oid]
        om = ((p.get("twist") or {}).get("omega") or p["label"].get("angles_turns") or [None])[0]
        old = {r["k"]: r for r in neigh[oid] if r["rho_index"] == 0}
        row = {"orbit": V.short(oid), "S_bin": p["S_bin"], "margin": p["label"]["margin"], "slow_angle": om,
               "n": len(rs), "slow_periods_half_window": {str(h): (h / 2 * om if om else None) for h in (2000, 8000)}}
        for h in (1000, 2000, 4000, 8000):
            c = collections.Counter(V.my_label(r, h) for r in rs)
            c_off = collections.Counter(V.my_label(r, h, drift=None) for r in rs)
            row[f"share_{h}"] = c.get("regular", 0) / len(rs)
            row[f"share_megno_only_{h}"] = c_off.get("regular", 0) / len(rs)
            row[f"counts_{h}"] = dict(c)
            alive = [r["horizons"][str(h)] for r in rs if r["horizons"].get(str(h), {}).get("alive")]
            row[f"median_drift_{h}"] = float(np.median([a["drift"] for a in alive])) if alive else None
            row[f"median_megno_{h}"] = float(np.median([a["megno"] for a in alive])) if alive else None
        row["pilot_share_2000"] = sum(V.my_label(r, 2000) == "regular" for r in old.values()) / len(old)
        for r in rs:
            o = old[r["k"]]
            n += 1
            ok = all(V.my_label(r, h) == V.my_label(o, h) for h in (1000, 2000))
            same += ok
            a, b = r["horizons"].get("2000", {}), o["horizons"].get("2000", {})
            if a.get("alive") and b.get("alive"):
                dmax = max(dmax, abs(a["drift"] - b["drift"]) / max(abs(b["drift"]), 1e-300))
            l8 = V.my_label(r, 8000) == "regular"
            agree["drift+MEGNO at 2000 vs drift+MEGNO at 8000"][(V.my_label(r, 2000) == "regular", l8)] += 1
            agree["MEGNO only at 2000 vs drift+MEGNO at 8000"][(V.my_label(r, 2000, drift=None) == "regular", l8)] += 1
            agree["MEGNO only at 2000 vs MEGNO only at 8000"][(V.my_label(r, 2000, drift=None) == "regular",
                                                               V.my_label(r, 8000, drift=None) == "regular")] += 1
        out["orbits"].append(row)
    out["reproduction"] = {"runs": n, "labels_at_1000_and_2000_equal_to_pilot": same, "max_relative_drift_difference_at_2000": dmax}
    for k, c in agree.items():
        tot = sum(c.values())
        out["label_agreement"][k] = {"both_regular": c[(True, True)], "regular_at_2000_only": c[(True, False)],
                                     "regular_at_8000_only": c[(False, True)], "neither": c[(False, False)],
                                     "disagreement": (c[(True, False)] + c[(False, True)]) / tot if tot else None}
    V.write_json(OUT / "long_compare.json", out)
    return out


def main():
    a, b = recompute(), long_horizon()
    t = ["# Experiment 071: re-measurement tables (generated by 06_compare_recompute.py)\n"]
    t.append("## Margins of 10 orbits\n")
    t.append(md(["orbit", "stratum", "pilot, family label", "labeller A, catalogue state (here)", "pilot, refined state",
                 "labeller A, refined (here)", "labeller B, refined (here)", "\\|B - A\\| / \\|A\\|", "\\|B - A\\| / larger error estimate", "verdicts A cat / A ref / B cat / B ref"],
                [[r["orbit"], r["stratum"], f"{r['pilot_margin_family']:.6e}", f"{r['A_catalogue']:.6e}", f"{r['pilot_margin_refined']:.6e}",
                  f"{r['A_refined']:.6e}", f"{r['B_refined']:.6e}", f"{r['B_minus_A_refined_relative']:.1e}",
                  f"{r['B_minus_A_refined_over_err']:.2f}", " / ".join(r["verdicts_A_cat_A_ref_B_cat_B_ref"])] for r in a["margins"]]))
    for lname in LAB:
        t.append(f"## Regular share at N = 2000, label: {lname}\n")
        t.append(md(["orbit", "stratum", "rho", "pilot (seed 20261224, 32)", "Wilson 95 %", "here, refined state (seed 71000001, 48)", "Wilson 95 %",
                     "Fisher p", "intervals overlap", "here, catalogue state (seed 71000001, 48)", "labels differing at equal (seed, k), refined vs catalogue state (not the same neighbours: README section 6)", "Y pilot / here"],
                    [[r["orbit"], r["stratum"], f"{r['rho']:g}", f"{r['pilot'][0]}/{r['pilot'][1]} = {r['pilot_share']:.2f}",
                      f"[{r['pilot_wilson'][0]:.2f}, {r['pilot_wilson'][1]:.2f}]", f"{r['new_seed_refined'][0]}/{r['new_seed_refined'][1]} = {r['new_share']:.2f}",
                      f"[{r['new_wilson'][0]:.2f}, {r['new_wilson'][1]:.2f}]", f"{r['fisher_p_pilot_vs_new']:.2f}",
                      "yes" if r["wilson_intervals_overlap"] else "NO",
                      f"{r['new_seed_catalogue'][0]}/{r['new_seed_catalogue'][1]} = {f2(r['catalogue_share'])}", r["paired_flips_refined_vs_catalogue"],
                      (f"{r['Y_pilot']} / {r['Y_new']}" if r["rho"] == 1e-4 else "-")] for r in a["shares"] if r["label"] == lname]))
    t.append(f"Summary: {json.dumps(a['summary'])}\n\nExact reproduction of stored runs (pilot seed, k < 4): {json.dumps(a['reproduction'])}\n")
    if b:
        t.append("## The pilot's own neighbours at rho = 1e-4 run to N = 8000 (14 orbits)\n")
        t.append(md(["orbit", "S_bin", "margin", "slow periods in half window at N = 2000 / 8000", "share N = 1000", "2000", "4000", "8000",
                     "MEGNO only: 2000", "MEGNO only: 8000", "counts at 8000", "median drift 2000 -> 8000", "median MEGNO 2000 -> 8000"],
                    [[r["orbit"], r["S_bin"], f"{r['margin']:.1e}",
                      f"{r['slow_periods_half_window']['2000']:.1f} / {r['slow_periods_half_window']['8000']:.1f}" if r["slow_angle"] else "-",
                      f2(r["share_1000"]), f2(r["share_2000"]), f2(r["share_4000"]), f2(r["share_8000"]), f2(r["share_megno_only_2000"]),
                      f2(r["share_megno_only_8000"]), json.dumps(r["counts_8000"]),
                      (f"{r['median_drift_2000']:.1e} -> {r['median_drift_8000']:.1e}" if r["median_drift_8000"] is not None and r["median_drift_2000"] is not None else "-"),
                      (f"{r['median_megno_2000']:.2f} -> {r['median_megno_8000']:.2f}" if r["median_megno_8000"] is not None and r["median_megno_2000"] is not None else "-")]
                     for r in b["orbits"]]))
        t.append(f"Reproduction of the pilot's stored labels by the prefixes of these runs: {json.dumps(b['reproduction'])}\n")
        t.append(md(["comparison", "regular at both", "regular at 2000 only", "regular at 8000 only", "neither", "disagreement"],
                    [[k, v["both_regular"], v["regular_at_2000_only"], v["regular_at_8000_only"], v["neither"], f"{v['disagreement']:.3f}"]
                     for k, v in b["label_agreement"].items()]))
    t.append("Same (seed, rho index, k) from the refined and from the catalogue state: phase identical, but the first-period "
             "excursion differs by a median of "
             + ", ".join(f"{d['first_period_excursion_relative_difference_median']:.0%}" for d in a["draw_identity_refined_vs_catalogue"])
             + " over the 10 orbits: the direction of the draw is not the same.\n")
    y1 = OUT / "long_y1_compare.json"
    if y1.exists():
        t.append("## Four pilot orbits with Y = 1, the pilot's own neighbours at rho = 1e-4 run to N = 8000\n")
        t.append(md(["orbit", "labels at 1000 and 2000 equal to the pilot's", "share N = 1000", "2000", "4000", "8000", "MEGNO only: 2000", "8000", "counts at 8000"],
                    [[r["orbit"], f"{r['labels_at_1000_2000_equal_to_pilot']} of {r['n']}", f2(r["share_1000"]), f2(r["share_2000"]), f2(r["share_4000"]),
                      f2(r["share_8000"]), f2(r["share_megno_only_2000"]), f2(r["share_megno_only_8000"]), json.dumps(r["counts_8000"])]
                     for r in json.loads(y1.read_text())]))
    (OUT / "recompute_tables.md").write_text("\n".join(t))
    print("\n".join(t))


if __name__ == "__main__":
    main()
