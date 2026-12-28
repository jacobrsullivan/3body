"""EXPLORATORY (post hoc). Question 3: size of the regular region against the scores in absolute
units.

(a) Mode-wise draw (modewise.jsonl; 12 orbits, 3 per linearly stable stratum; types mode1, mode2,
    mixed; 9 rungs x 16 neighbours): A_50 = scale-free action at which the share of regular
    neighbours falls through 1/2 (the frozen recipe of analyse_lockbox.modewise_summary), against
    S2, S3, S4 and against the twist reach of the same mode.
(b) Isotropic draw (all 141 linearly stable orbits): rho_50 against the predicted radius
    rho_S = sqrt(S T|H| / (2 pi kappa_tot)), kappa_tot from conversion.jsonl.
Writes results/084_opening1_diagnosis/q3_*.{json,md}.
"""
import collections
import json
import math

import numpy as np
from scipy import stats

import diag_lib as dl
import lockbox_lib as pl
from rfi import neighbourhood as nb
from rfi import normal_form as nf

NB = 2000


def boot_fit(x, y, rng):
    x, y = np.asarray(x), np.asarray(y)
    sl, ic = np.polyfit(x, y, 1)
    bs = []
    for _ in range(NB):
        ix = rng.integers(0, len(x), len(x))
        if np.ptp(x[ix]) > 0:
            bs.append(np.polyfit(x[ix], y[ix], 1))
    bs = np.array(bs)
    r = y - x
    return {"n": len(x), "slope": float(sl), "slope_ci95": np.percentile(bs[:, 0], [2.5, 97.5]).tolist(),
            "intercept": float(ic), "intercept_ci95": np.percentile(bs[:, 1], [2.5, 97.5]).tolist(),
            "rms_residual_dex": float(np.sqrt(np.mean((y - (sl * x + ic)) ** 2))),
            "log10_ratio_median": float(np.median(r)), "log10_ratio_min": float(r.min()), "log10_ratio_max": float(r.max()),
            "log10_ratio_sd": float(r.std(ddof=1)), "log10_ratio_quantiles_5_25_75_95": np.percentile(r, [5, 25, 75, 95]).tolist(),
            "share_within_factor_2_of_median_ratio": float((np.abs(r - np.median(r)) <= math.log10(2)).mean()),
            "share_within_factor_3_of_median_ratio": float((np.abs(r - np.median(r)) <= math.log10(3)).mean()),
            "share_within_factor_2_raw": float((np.abs(r) <= math.log10(2)).mean()),
            "share_within_factor_3_raw": float((np.abs(r) <= math.log10(3)).mean()),
            "spearman": float(stats.spearmanr(x, y).statistic)}


def reach(o, which):
    """Twist reach (scale-free action) along one direction of the action quadrant: 'mode1',
    'mode2' (single-mode action) or 'mixed' (equal |z| in both modes; total action). Resonances
    of order <= 4, admissible sign only. Same formula as rfi.normal_form.resonance_action,
    restricted to one ray."""
    om, sig, tau = o["omega"], o["sigma"], np.array(o["tau"])
    best, arg = math.inf, None
    for r in nf.resonances(om, 4):
        k = np.array(r["k"], float)
        d = r["k0"] - k @ np.array(om)
        if which == "mixed":
            a = k @ tau @ np.array(sig, float)
            t = d / a if a != 0 else math.inf
            val = 2 * t if t > 0 else math.inf
        else:
            j = 0 if which == "mode1" else 1
            a = (tau.T @ k)[j]
            ij = d / a if a != 0 else math.inf
            val = abs(ij) if ij * sig[j] >= 0 else math.inf
        if val < best:
            best, arg = val, r["k"] + [r["k0"]]
    return best / o["action_unit"], arg


def main():
    cfg = dl.cfg()
    T = dl.load_table()
    by = {o["id"]: o for o in T}
    rng = np.random.default_rng(dl.SEED)
    out = {}
    # ------------------------------------------------------------------ (a) mode-wise
    mw = collections.defaultdict(list)
    for r in dl.read_jsonl(dl.RUN / "modewise.jsonl"):
        mw[r["orbit"]].append(r)
    per = []
    for oid, rs in mw.items():
        o = by[oid]
        row = {"id": oid, "short": o["short"], "stratum": o["stratum"], "margin": o["margin"],
               "S2": o["scores"]["S2_twist_reach"], "S3": o["scores"]["S3_nf_radius"], "S4": o["scores"]["S4_combined"],
               "s2_mode": o["s2_detail"]["mode"] + 1, "types": {}}
        for v in ("primary", "departure_off"):
            thr = pl.label_thresholds(cfg, v)
            for typ in cfg["modewise"]["types"]:
                sel = [r for r in rs if r["type"] == typ and r.get("status") != "error"]
                rows = sorted(nb.share_table(sel, 2000, thr), key=lambda r: r["rho_index"])
                acts = [float(np.mean([r["A1"] + r["A2"] for r in sel if r["rho_index"] == rw["rho_index"]])) for rw in rows]
                o3n = [float(np.mean([r["o3_norm"] for r in sel if r["rho_index"] == rw["rho_index"]])) for rw in rows]
                r50 = nb.regular_radius(rows, cfg["o3"]["regular_radius_level"])["rho_50"]
                if r50 is None:
                    a50, code = acts[-1], 1
                elif r50 == 0.0:
                    a50, code = acts[0], -1
                else:
                    a50, code = acts[0] * (r50 / rows[0]["rho"]) ** 2, 0
                rc, ra = reach(o, typ)
                row["types"].setdefault(typ, {})[v] = {"share": [r["share"] for r in rows], "A_50": a50, "code": code,
                                                       "action_rung0": acts[0], "o3_norm_rung0": o3n[0]}
                row["types"][typ]["reach"] = rc if math.isfinite(rc) else None
                row["types"][typ]["reach_resonance"] = ra
            ok = {t: row["types"][t][v]["A_50"] for t in row["types"] if row["types"][t][v]["code"] == 0}
            row["A_50_min_" + v] = min(ok.values()) if ok else None
            row["A_50_min_type_" + v] = min(ok, key=ok.get) if ok else None
        per.append(row)
    out["modewise_orbits"] = per
    fits = {}
    for v in ("primary", "departure_off"):
        fits[v] = {}
        for key in ("S2", "S3", "S4"):
            pts = [(math.log10(r[key]), math.log10(r["A_50_min_" + v])) for r in per if r["A_50_min_" + v]]
            fits[v][key] = boot_fit([p[0] for p in pts], [p[1] for p in pts], rng)
        # each type against the reach along its own direction
        for typ in cfg["modewise"]["types"]:
            pts = [(math.log10(r["types"][typ]["reach"]), math.log10(r["types"][typ][v]["A_50"])) for r in per
                   if r["types"][typ]["reach"] and r["types"][typ][v]["code"] == 0]
            if len(pts) >= 4:
                fits[v]["reach_" + typ] = boot_fit([p[0] for p in pts], [p[1] for p in pts], rng)
        pts = [(math.log10(r["types"][t]["reach"]), math.log10(r["types"][t][v]["A_50"])) for r in per
               for t in cfg["modewise"]["types"] if r["types"][t]["reach"] and r["types"][t][v]["code"] == 0]
        fits[v]["reach_all_types_pooled"] = boot_fit([p[0] for p in pts], [p[1] for p in pts], rng)
    out["modewise_fits_log10_A50_on_log10_score"] = fits
    out["frozen_calibration_tables_md"] = {"slope": 1.08, "slope_ci": [0.67, 1.27], "intercept": 0.38, "intercept_ci": [-1.46, 1.55]}

    # ------------------------------------------------------------------ (b) isotropic draw
    st = [o for o in T if o["verdict"] == "stable"]
    iso = {}
    for v in ("primary", "departure_off"):
        iso[v] = {"n_censored_below": sum(o["o3"][v]["rho50_code"] == -1 for o in st),
                  "n_inside": sum(o["o3"][v]["rho50_code"] == 0 for o in st)}
        un = [o for o in st if o["o3"][v]["rho50_code"] == 0]
        y = np.log10([o["o3"][v]["rho50"] for o in un])
        for key, sk in (("S2", "S2_twist_reach"), ("S3", "S3_nf_radius"), ("S4", "S4_combined")):
            x = np.log10([math.sqrt(o["scores"][sk] * o["action_unit"] / (2 * math.pi * o["kappa"]["kappa_tot"])) for o in un])
            iso[v]["rho50_on_rho_" + key] = boot_fit(x, y, rng)
            # the same in action units: A_50 = 2 pi kappa_tot rho_50^2 / (T|H|) against S
            xa = np.log10([o["scores"][sk] for o in un])
            ya = np.log10([2 * math.pi * o["kappa"]["kappa_tot"] * o["o3"][v]["rho50"] ** 2 / o["action_unit"] for o in un])
            iso[v]["A50_iso_on_" + key] = boot_fit(xa, ya, rng)
            # without the conversion: rho_50 against sqrt(S) alone
            iso[v]["rho50_on_sqrt_" + key + "_no_kappa"] = boot_fit(0.5 * xa, y, rng)
            # by stratum: median ratio
            iso[v]["ratio_by_stratum_" + key] = {
                s: {"n": int(sum(o["stratum"] == s for o in un)),
                    "median_ratio": float(10 ** np.median((y - x)[[o["stratum"] == s for o in un]]))
                    if any(o["stratum"] == s for o in un) else None}
                for s in ("st1", "st2", "st3", "st4")}
        # S2 with the kappa of its own mode
        x = np.log10([math.sqrt(o["scores"]["S2_twist_reach"] * o["action_unit"] /
                                (2 * math.pi * o["kappa"][f"kappa_{o['s2_detail']['mode'] + 1}"])) for o in un])
        iso[v]["rho50_on_rho_S2_kappa_of_its_mode"] = boot_fit(x, y, rng)
        # S2 with the MEDIAN over the draw of (|z_1|^2 + |z_2|^2) / rho^2 in place of the mean
        x = np.log10([math.sqrt(o["scores"]["S2_twist_reach"] * o["action_unit"] /
                                (2 * math.pi * o["kappa"]["kappa_tot_p05_p50_p95"][1])) for o in un])
        iso[v]["rho50_on_rho_S2_kappa_median"] = boot_fit(x, y, rng)
        # are the censored orbits consistent with the prediction? rho_S of orbits censored below
        cen = [o for o in st if o["o3"][v]["rho50_code"] == -1]
        iso[v]["censored_below_rho_S2_quantiles_0_50_100"] = (np.percentile(
            [math.sqrt(o["scores"]["S2_twist_reach"] * o["action_unit"] / (2 * math.pi * o["kappa"]["kappa_tot"])) for o in cen],
            [0, 50, 100]).tolist() if cen else None)
    out["isotropic"] = iso
    kt = np.array([o["kappa"]["kappa_tot"] for o in st])
    out["kappa_tot_quantiles_0_5_50_95_100"] = np.percentile(kt, [0, 5, 50, 95, 100]).tolist()
    out["action_unit_min_median_max"] = np.percentile([o["action_unit"] for o in st], [0, 50, 100]).tolist()
    out["kappa_mean_over_median_quantiles_0_50_95_100"] = np.percentile(
        [o["kappa"]["kappa_tot"] / o["kappa"]["kappa_tot_p05_p50_p95"][1] for o in st], [0, 50, 95, 100]).tolist()
    out["kappa_spread_within_orbit_p95_over_p05_median"] = float(np.median(
        [o["kappa"]["kappa_tot_p05_p50_p95"][2] / o["kappa"]["kappa_tot_p05_p50_p95"][0] for o in st]))
    dl.write_json(dl.OUT / "q3_summary.json", out)

    # ------------------------------------------------------------------ markdown
    def fitrow(name, f):
        return [name, f["n"], f"{f['slope']:.2f} [{f['slope_ci95'][0]:.2f}, {f['slope_ci95'][1]:.2f}]",
                f"{f['intercept']:.2f} [{f['intercept_ci95'][0]:.2f}, {f['intercept_ci95'][1]:.2f}]",
                f"{f['rms_residual_dex']:.2f}", f"{10 ** f['log10_ratio_median']:.2f}",
                f"{10 ** f['log10_ratio_min']:.2g} to {10 ** f['log10_ratio_max']:.2g}",
                f"{10 ** f['log10_ratio_quantiles_5_25_75_95'][0]:.2g} to {10 ** f['log10_ratio_quantiles_5_25_75_95'][3]:.2g}",
                f"{10 ** f['log10_ratio_sd']:.2f}", f"{f['share_within_factor_2_of_median_ratio']:.2f}",
                f"{f['share_within_factor_3_of_median_ratio']:.2f}", f"{f['spearman']:.3f}"]
    hdr = ["fit (log10 y on log10 x)", "n", "slope [95 %]", "intercept [95 %]", "rms residual (dex)", "median of y / x",
           "min to max of y / x", "5 % to 95 % of y / x", "geometric sd of y / x (factor)",
           "share within a factor 2 of the median ratio", "within a factor 3", "Spearman"]
    md = ["# Question 3 tables (EXPLORATORY, post hoc; written by d05_calibration.py)\n"]
    for v in ("primary", "departure_off"):
        md.append(f"\n## Mode-wise draw, 12 orbits, label: {v}\n")
        rws = [fitrow(f"A_50 (smallest of the three types) on {k}", fits[v][k]) for k in ("S2", "S3", "S4")]
        rws += [fitrow(f"A_50 of type {t} on the twist reach along that direction", fits[v]["reach_" + t])
                for t in cfg["modewise"]["types"] if "reach_" + t in fits[v]]
        rws.append(fitrow("the three types pooled (36 points less the missing)", fits[v]["reach_all_types_pooled"]))
        md.append(dl.md_table(hdr, rws))
        md.append("\nPer orbit (scale-free actions):\n")
        h2 = ["orbit", "stratum", "margin", "S2", "S3", "S4", "A_50 mode1", "reach mode1", "A_50 mode2", "reach mode2",
              "A_50 mixed", "reach mixed", "A_50 min (type)", "A_50 min / S2", "A_50 min / S4"]
        rws = []
        for r in per:
            t = r["types"]

            def a(typ):
                d = t[typ][v]
                return dl.fmt(d["A_50"], 2) + ("" if d["code"] == 0 else (" (below ladder)" if d["code"] == -1 else " (above ladder)"))
            am = r["A_50_min_" + v]
            rws.append([r["short"], r["stratum"], dl.fmt(r["margin"], 2), dl.fmt(r["S2"], 2), dl.fmt(r["S3"], 2), dl.fmt(r["S4"], 2),
                        a("mode1"), dl.fmt(t["mode1"]["reach"], 2), a("mode2"), dl.fmt(t["mode2"]["reach"], 2), a("mixed"),
                        dl.fmt(t["mixed"]["reach"], 2), f"{dl.fmt(am, 2)} ({r['A_50_min_type_' + v]})",
                        dl.fmt(am / r["S2"], 2) if am else "-", dl.fmt(am / r["S4"], 2) if am else "-"])
        md.append(dl.md_table(h2, rws))
    for v in ("primary", "departure_off"):
        md.append(f"\n## Isotropic draw, linearly stable orbits with rho_50 inside the ladder, label: {v} "
                  f"({iso[v]['n_inside']} inside, {iso[v]['n_censored_below']} below the ladder and left out)\n")
        rws = []
        for k in ("S2", "S3", "S4"):
            rws.append(fitrow(f"rho_50 on rho_{k} (O3 norm)", iso[v]["rho50_on_rho_" + k]))
        rws.append(fitrow("rho_50 on rho_S2 with kappa of the mode that gives S2", iso[v]["rho50_on_rho_S2_kappa_of_its_mode"]))
        rws.append(fitrow("rho_50 on rho_S2 with the median of kappa over the draw in place of its mean", iso[v]["rho50_on_rho_S2_kappa_median"]))
        for k in ("S2", "S4"):
            rws.append(fitrow(f"rho_50 on sqrt({k}) (no conversion; intercept carries the units)", iso[v]["rho50_on_sqrt_" + k + "_no_kappa"]))
        for k in ("S2", "S3", "S4"):
            rws.append(fitrow(f"A_50,iso = 2 pi kappa_tot rho_50^2 / T|H| on {k} (actions)", iso[v]["A50_iso_on_" + k]))
        md.append(dl.md_table(hdr, rws))
        md.append("\nMedian of rho_50 / rho_S by stratum:\n")
        md.append(dl.md_table(["score", "st1 (n)", "st2 (n)", "st3 (n)", "st4 (n)"],
                              [[k] + [f"{dl.fmt(d['median_ratio'], 3)} ({d['n']})" for d in iso[v]["ratio_by_stratum_" + k].values()]
                               for k in ("S2", "S3", "S4")]))
    (dl.OUT / "q3_tables.md").write_text("\n".join(md))
    print("\n".join(md))


if __name__ == "__main__":
    main()
