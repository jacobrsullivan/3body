"""EXPLORATORY (post hoc). Question 2: linearly unstable orbits with regular-looking neighbours.

Share against rho by stratum and label; the kind of instability; linear growth over the horizon;
the size at which the neighbours' excursion saturates; the nearest linearly stable orbit of the
family in the mass plane (labels.jsonl of the frozen run, read-only).
Writes results/084_opening1_diagnosis/q2_*.{json,md} and family_labels.npz.
"""
import collections
import json
import math

import numpy as np
from scipy import stats
from scipy.spatial import cKDTree

import diag_lib as dl

GRID = 0.001


def family():
    """Compact copy of the rung-0 labels of all 135,445 orbits (masses from the id)."""
    path = dl.OUT / "family_labels.npz"
    if path.exists():
        return np.load(path)
    m1, m2, mg, vd, lam, mrho = [], [], [], [], [], []
    code = {"stable": 1, "unstable": 0, "undecided": -1}
    with open(dl.RUN / "labels.jsonl") as fh:
        for line in fh:
            r = json.loads(line)
            a, b = r["id"].split(":")[-1].split("_")
            m1.append(float(a))
            m2.append(float(b))
            mg.append(r["margin"] if r["margin"] is not None else np.nan)
            mrho.append(r["margin_rho"] if r["margin_rho"] is not None else np.nan)
            vd.append(code[r["verdict"]])
            lam.append(r["lam_max"] if r["lam_max"] is not None else np.nan)
    np.savez_compressed(path, m1=np.array(m1), m2=np.array(m2), margin=np.array(mg, float), verdict=np.array(vd),
                        lam_max=np.array(lam, float), margin_rho=np.array(mrho, float))
    return np.load(path)


def kind(o):
    re = [r[0] for r in o["stab_index"]]
    im = [r[1] for r in o["stab_index"]]
    if any(abs(x) > 1e-12 for x in im):
        return "complex"
    k = []
    if min(re) < -2:
        k.append("index below -2")
    if max(re) > 2:
        k.append("index above +2")
    return " and ".join(k)


def main():
    T = dl.load_table()
    N = dl.load_neigh()
    fam = family()
    un = [o for o in T if o["verdict"] == "unstable"]
    cfg = dl.cfg()
    ladder = cfg["o3"]["rho_ladder"]
    out = {}
    # ---- share against rho by stratum and label
    tab = {}
    for s in ("un1", "un2", "un3", "un4", "un5"):
        ss = [o for o in un if o["stratum"] == s]
        tab[s] = {"n": len(ss)}
        for v in ("primary", "departure_30", "departure_100", "departure_off"):
            sh = np.array([o["o3"][v]["share"] for o in ss])
            tab[s][v] = {"mean_share": sh.mean(0).tolist(), "median_share": np.median(sh, 0).tolist(),
                         "orbits_with_share_ge_0.9": (sh >= 0.9).sum(0).tolist(),
                         "orbits_with_share_ge_0.5": (sh >= 0.5).sum(0).tolist(),
                         "Y1": int(sum(o["o3"][v]["Y"] for o in ss))}
    out["share_by_stratum"] = tab
    # ---- labels of all neighbours of linearly unstable orbits by rung (primary), pooled by stratum
    names = [str(x) for x in N["label_names"]]
    lab_tab = {}
    for s in ("un1", "un2", "un3", "un4", "un5"):
        idx = [o["index"] for o in un if o["stratum"] == s]
        m = np.isin(N["orbit"], idx)
        lab_tab[s] = {str(ladder[j]): {names[c]: int(((N["label_primary"] == c) & m & (N["rho_index"] == j)).sum())
                                       for c in range(len(names)) if ((N["label_primary"] == c) & m & (N["rho_index"] == j)).any()}
                      for j in range(9)}
    out["neighbour_labels_primary_by_stratum_and_rho"] = lab_tab
    # ---- per orbit
    tree_st = cKDTree(np.column_stack([fam["m1"], fam["m2"]])[fam["verdict"] == 1])
    amp = N["excursion"] / N["excursion_first"]
    rows = []
    for o in un:
        lam = o["lam_max"]
        o["kind"] = kind(o)
        d, _ = tree_st.query([o["masses"][0], o["masses"][1]])
        n_r3 = len(tree_st.query_ball_point([o["masses"][0], o["masses"][1]], 3.01 * GRID))
        m = N["orbit"] == o["index"]
        reg = m & (N["label_departure_off"] == 0)
        small = reg & (N["rho_index"] <= 2)
        e_sat = float(np.median(N["excursion"][small])) if small.sum() >= 8 else None
        # first-period excursion per unit rho, all neighbours of the two smallest rungs
        base = m & (N["rho_index"] <= 1) & np.isfinite(N["excursion_first"])
        e1_per_rho = float(np.median(N["excursion_first"][base] / np.array(ladder)[N["rho_index"][base]])) if base.any() else None
        sat_ratio = float(np.nanmedian(N["excursion"][small] / N["excursion_1000"][small])) if small.sum() >= 8 else None
        row = {"id": o["id"], "short": o["short"], "stratum": o["stratum"], "margin": o["margin"], "kind": o["kind"],
               "stab_index": [r[0] for r in o["stab_index"]] if o["kind"] != "complex" else o["stab_index"],
               "lam_max": lam, "efold_periods": 1.0 / math.log(lam) if lam and lam > 1 else None,
               "log10_growth_2000": 2000 * math.log10(lam) if lam and lam > 0 else None,
               "nearest_stable_grid_steps": float(d / GRID), "stable_within_3_steps": n_r3,
               "Y": {v: o["o3"][v]["Y"] for v in ("primary", "departure_30", "departure_100", "departure_off")},
               "share_primary": o["o3"]["primary"]["share"], "share_off": o["o3"]["departure_off"]["share"],
               "max_share_primary": max(o["o3"]["primary"]["share"]),
               "rho_of_max_share_primary": ladder[int(np.argmax(o["o3"]["primary"]["share"]))],
               "n_regular_small_rho": int(small.sum()), "saturation_excursion": e_sat,
               "first_period_excursion_per_rho": e1_per_rho,
               "saturation_as_rho": (e_sat / e1_per_rho) if (e_sat and e1_per_rho) else None,
               "excursion_N2000_over_N1000": sat_ratio,
               "megno_median_small_rho": float(np.nanmedian(N["megno"][small])) if small.sum() >= 8 else None,
               "megno_p95_small_rho": float(np.nanpercentile(N["megno"][small], 95)) if small.sum() >= 8 else None,
               "amplification_median_small_rho": float(np.nanmedian(amp[small])) if small.sum() >= 8 else None,
               "rho50_off": o["o3"]["departure_off"]["rho50"], "rho50_code_off": o["o3"]["departure_off"]["rho50_code"]}
        rows.append(row)
    out["orbits"] = rows
    # ---- summaries
    y1 = [r for r in rows if r["Y"]["departure_off"] == 1]
    out["Y1_departure_off"] = {
        "n": len(y1), "by_kind": dict(collections.Counter(r["kind"] for r in y1)),
        "by_stratum": dict(collections.Counter(r["stratum"] for r in y1)),
        "log10_growth_2000_min_median_max": [float(np.min([r["log10_growth_2000"] for r in y1])),
                                             float(np.median([r["log10_growth_2000"] for r in y1])),
                                             float(np.max([r["log10_growth_2000"] for r in y1]))],
        "efold_periods_min_max": [float(np.min([r["efold_periods"] for r in y1])), float(np.max([r["efold_periods"] for r in y1]))],
        "nearest_stable_grid_steps_max": float(max(r["nearest_stable_grid_steps"] for r in y1)),
        "nearest_stable_grid_steps_median": float(np.median([r["nearest_stable_grid_steps"] for r in y1])),
        "megno_median_of_medians": float(np.median([r["megno_median_small_rho"] for r in y1])),
        "excursion_N2000_over_N1000_median": float(np.median([r["excursion_N2000_over_N1000"] for r in y1]))}
    by = collections.defaultdict(lambda: collections.Counter())
    for r in rows:
        by[(r["stratum"], r["kind"])][r["Y"]["departure_off"]] += 1
    out["Y_departure_off_by_stratum_and_kind"] = {f"{k[0]}, {k[1]}": {"Y1": v[1], "Y0": v[0]} for k, v in sorted(by.items())}
    # nearest stable orbit, all unstable sampled orbits, by Y (bound off)
    ns = collections.defaultdict(list)
    for r in rows:
        ns[(r["stratum"], r["Y"]["departure_off"])].append(r["nearest_stable_grid_steps"])
    out["nearest_stable_grid_steps_by_stratum_and_Y_off"] = {
        f"{k[0]}, Y = {k[1]}": {"n": len(v), "median": float(np.median(v)), "min": float(min(v)), "max": float(max(v))}
        for k, v in sorted(ns.items())}
    # saturation excursion against |margin| for the period-doubling kind
    pd_ = [r for r in rows if r["kind"] == "index below -2" and r["saturation_excursion"] and r["n_regular_small_rho"] >= 32]
    x = np.log10([-r["margin"] for r in pd_])
    y = np.log10([r["saturation_excursion"] for r in pd_])
    sl, ic = np.polyfit(x, y, 1)
    rng = np.random.default_rng(dl.SEED)
    bs = []
    for _ in range(2000):
        ix = rng.integers(0, len(x), len(x))
        if np.ptp(x[ix]) > 0:
            bs.append(np.polyfit(x[ix], y[ix], 1)[0])
    out["saturation_vs_margin_index_below_-2"] = {
        "n": len(pd_), "slope_log_excursion_on_log_abs_margin": float(sl), "slope_ci95_bootstrap": np.percentile(bs, [2.5, 97.5]).tolist(),
        "intercept": float(ic), "spearman": float(stats.spearmanr(x, y).statistic),
        "note": "a period-doubling bifurcation of an area-preserving map gives islands at distance proportional "
                "to sqrt(|margin|): expected slope 1/2"}
    y2 = np.log10([r["saturation_as_rho"] for r in pd_])
    sl2, ic2 = np.polyfit(x, y2, 1)
    out["saturation_vs_margin_index_below_-2"]["as_rho"] = {"slope": float(sl2), "intercept": float(ic2)}
    dl.write_json(dl.OUT / "q2_summary.json", out)

    # ---- markdown
    md = ["# Question 2 tables (EXPLORATORY, post hoc; written by d03_unstable_regular.py)\n"]
    md.append("## Mean share of 'regular' neighbours against rho, linearly unstable strata, by label\n")
    hdr = ["stratum", "orbits", "label"] + [f"{r:g}" for r in ladder] + ["orbits with Y = 1", "orbits with share >= 0.9 at any rho"]
    rws = []
    for s, d in tab.items():
        ss = [o for o in un if o["stratum"] == s]
        for v in ("primary", "departure_30", "departure_100", "departure_off"):
            anyr = sum(max(o["o3"][v]["share"]) >= 0.9 for o in ss)
            rws.append([s, d["n"], v] + ["%.3f" % x for x in d[v]["mean_share"]] + [d[v]["Y1"], anyr])
    md.append(dl.md_table(hdr, rws))
    md.append("\n## Number of orbits with share >= 0.9 at each rho\n")
    rws = []
    for s, d in tab.items():
        for v in ("primary", "departure_off"):
            rws.append([s, d["n"], v] + d[v]["orbits_with_share_ge_0.9"])
    md.append(dl.md_table(["stratum", "orbits", "label"] + [f"{r:g}" for r in ladder], rws))
    md.append("\n## The 27 linearly unstable orbits with Y = 1 when the departure bound is off\n")
    hdr = ["orbit", "stratum", "margin", "stability indices", "largest multiplier", "e-folding (periods)",
           "log10 of linear growth over 2,000 periods", "share, primary", "share, bound off",
           "median MEGNO (rho <= 1e-4, regular)", "saturation excursion", "the same as an O3 distance",
           "excursion N=2000 / N=1000", "nearest linearly stable orbit (grid steps of 0.001)"]
    rws = []
    for r in sorted(y1, key=lambda r: r["margin"]):
        si = (", ".join("%.5f" % x for x in r["stab_index"]) if r["kind"] != "complex"
              else "complex: " + ", ".join("%.3f%+.3fi" % tuple(x) for x in r["stab_index"]))
        rws.append([r["short"], r["stratum"], dl.fmt(r["margin"], 3), si, "%.5f" % r["lam_max"], "%.0f" % r["efold_periods"],
                    "%.1f" % r["log10_growth_2000"], " ".join("%.2f" % x for x in r["share_primary"]),
                    " ".join("%.2f" % x for x in r["share_off"]), "%.2f" % r["megno_median_small_rho"],
                    dl.fmt(r["saturation_excursion"], 2), dl.fmt(r["saturation_as_rho"], 2),
                    "%.3f" % r["excursion_N2000_over_N1000"], "%.1f" % r["nearest_stable_grid_steps"]])
    md.append(dl.md_table(hdr, rws))
    md.append("\n## Y (bound off) by stratum and kind of instability\n")
    md.append(dl.md_table(["stratum, kind", "Y = 1", "Y = 0"],
                          [[k, v["Y1"], v["Y0"]] for k, v in out["Y_departure_off_by_stratum_and_kind"].items()]))
    md.append("\n## Distance to the nearest linearly stable orbit of the family (grid steps of 0.001 in the mass plane)\n")
    md.append(dl.md_table(["stratum, Y (bound off)", "orbits", "median", "min", "max"],
                          [[k, v["n"], "%.1f" % v["median"], "%.1f" % v["min"], "%.1f" % v["max"]]
                           for k, v in out["nearest_stable_grid_steps_by_stratum_and_Y_off"].items()]))
    (dl.OUT / "q2_tables.md").write_text("\n".join(md))
    print("\n".join(md))
    print(json.dumps({k: out[k] for k in ("Y1_departure_off", "saturation_vs_margin_index_below_-2")}, indent=1))


if __name__ == "__main__":
    main()
