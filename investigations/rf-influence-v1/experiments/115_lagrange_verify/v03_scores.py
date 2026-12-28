"""Experiment 115, step 3: the combined radius of experiment 113 and its headline scores,
recomputed, and every disagreement with experiment 113 listed.

DEVELOPMENT PHASE, exploratory. Reads the outputs of v01_radii.py and v02_frames.py, the master
table of experiment 104, and (for the comparison only) results/113_lagrange_dev/dev_orbit_table.csv,
catalogue_linear.csv, repair.json, split_check.json. Runs no orbit and no neighbour.

Run from the campaign folder (about 5 seconds, one process):
    .env/bin/python -B experiments/115_lagrange_verify/v03_scores.py
Writes results/115_lagrange_verify/scores.json and scores.md.
"""
from __future__ import annotations

import json
import math

import v_data as D
import v_lib as V
from v_lib import np

E_VARIANTS = {
    "E_perp_all": "as experiment 113 codes it (every evaluated phase kept; at a phase where the tangent of the shape curve vanishes the direction comes from rounding)",
    "E_perp": "tangent part removed; the phases where the tangent vanishes are left out (the tangent direction taken by continuity)",
    "E_turn": "as E_perp, and at the phases where the tangent vanishes the whole linear-order change of the shape",
    "E_full": "the whole linear-order change of the shape at every phase (no tangent removed)",
}
BASES = {"rho_geo": "rho_geo", "rho_S2": "rho_S2", "rho_cov x 0.637": "rho_cov_c"}
MAP113 = {"rho_geo": "rho_geo as registered", "rho_S2": "rho_S2", "rho_cov x 0.637": "rho_cov x 0.637"}
MAP113_CAP = {"rho_geo": "min(geo, c / E_lin)", "rho_S2": "min(S2, c / E_lin)", "rho_cov x 0.637": "min(cov_c, c / E_lin)"}
GROUPS113 = {"tuning": "tuning half", "scoring": "scoring half", "pilot": "pilot of experiment 111", "all": "all Lagrange development orbits"}


def tune_median_zero(S, fn, mask, lo=1e-3, hi=1e3):
    """c with median of x = 0 on the masked orbits, for a prediction that does not decrease with c."""
    for _ in range(80):
        mid = math.sqrt(lo * hi)
        if S.stats(fn(mid), mask)["median_x"] > 0:
            lo = mid
        else:
            hi = mid
    return math.sqrt(lo * hi)


def main():
    import pandas as pd
    print(V.BANNER, flush=True)
    df, S = D.lagrange()
    t113 = pd.read_csv(V.R113 / "dev_orbit_table.csv").set_index("id").loc[df.id]
    rep = json.loads((V.R113 / "repair.json").read_text())
    masks = {h: (df.half == h).to_numpy() for h in ("tuning", "scoring", "pilot")}
    masks["all"] = np.ones(len(df), bool)
    out = {"status": V.BANNER, "disagreements": [], "agreements": []}
    dis, agr = out["disagreements"], out["agreements"]

    def cmp(what, mine, theirs, tol=5e-4, source=""):
        ok = (mine == theirs) if isinstance(mine, (int, np.integer)) and isinstance(theirs, (int, np.integer)) else abs(mine - theirs) <= tol * max(1.0, abs(theirs))
        (agr if ok else dis).append({"quantity": what, "here": mine, "experiment_113": theirs, "source": source})
        return ok

    # ---------- per-orbit inputs ----------
    inp = {}
    for a, b in (("rho_geo", "rho_geo"), ("rho_geo_rewritten", "rho_geo"), ("rho_S2", "rho_S2"), ("rho_cov_c", "rho_cov_c"),
                 ("kappa_exact_here", "kappa_exact"), ("E_perp_all", "E_lin"), ("E_perp", "E_lin"), ("E_turn", "E_lin"), ("E_full", "E_lin")):
        r = df[a].to_numpy() / t113[b].to_numpy()
        inp[f"{a} / {b} of 113"] = {"min": float(r.min()), "median": float(np.median(r)), "max": float(r.max()),
                                     "orbits_differing_by_more_than_1_percent": int((np.abs(r - 1) > 0.01).sum())}
    inp["E_noise_max / E_noise_min"] = {"min": float((df.E_noise_max / df.E_noise_min).min()), "median": float((df.E_noise_max / df.E_noise_min).median()),
                                        "max": float((df.E_noise_max / df.E_noise_min).max())}
    inp["Krein signs equal to stored"] = int(df.sigma_equals_stored.sum())
    inp["phases where the tangent vanishes (grid index)"] = df.degenerate_index.value_counts().to_dict()
    # the stored linear excursion of label v2 per unit rho (median over the neighbours of the three lowest main rungs)
    rt = pd.read_parquet(V.OUT / "neighbour_ratios.parquet")
    low = rt[rt.rho <= 3.2e-4].groupby("id").lin_over_rho.median().loc[df.id].to_numpy()
    for a in E_VARIANTS:
        r = low / df[a].to_numpy()
        inp[f"stored linear excursion per unit rho / {a}"] = {"p16": float(np.percentile(r, 16)), "median": float(np.median(r)), "p84": float(np.percentile(r, 84)),
                                                              "sd_log10": float(np.std(np.log10(r), ddof=1))}
    out["lagrange_inputs"] = inp
    for k in ("rho_geo / rho_geo of 113", "rho_S2 / rho_S2 of 113", "rho_cov_c / rho_cov_c of 113", "E_perp_all / E_lin of 113"):
        v = inp[k]
        (agr if max(abs(v["min"] - 1), abs(v["max"] - 1)) < 5e-3 else dis).append({"quantity": k + " (55 orbits; min, max)", "here": [v["min"], v["max"]], "experiment_113": 1.0,
                                                                                   "source": "dev_orbit_table.csv"})

    # ---------- Lagrange scores ----------
    lag = {}
    for name, col in BASES.items():
        lag[name] = {g: S.stats(df[col].to_numpy(), m) for g, m in masks.items()}
        for g, m in masks.items():
            th = rep["forms"][MAP113[name]][GROUPS113[g]]
            cmp(f"{name}, {g}: median x", lag[name][g]["median_x"], th["median"], source="repair.json")
            cmp(f"{name}, {g}: near pairs right", lag[name][g]["near_right"], th["near_right"], source="repair.json")
            cmp(f"{name}, {g}: half width", lag[name][g]["half_width"], th["half_width"], source="repair.json")
    c0 = S.best_single_radius(masks["tuning"])
    lag["one radius, fitted on the tuning half"] = {"c": c0, **{g: S.stats(c0, m) for g, m in masks.items()}}
    c0_all = S.best_single_radius(masks["all"])
    lag["one radius, refitted on all 55"] = {"c": c0_all, "all": S.stats(c0_all, masks["all"])}
    cap = {}
    for ev in E_VARIANTS:
        E = df[ev].to_numpy()
        cap[ev] = {"definition": E_VARIANTS[ev]}
        for name, col in BASES.items():
            R = df[col].to_numpy()
            fn = lambda c, R=R, E=E: np.minimum(R, c / E)  # noqa: E731
            tuned = {g: tune_median_zero(S, fn, m) for g, m in masks.items()}
            entry = {"c_median_zero": tuned}
            for label, c in (("c tuned on the tuning half", tuned["tuning"]), ("c = 1", 1.0), ("c = 1.585", 1.585), ("c = 2", 2.0)):
                entry[label] = {"c": c, "binds_of_55": int((R > c / E).sum()), **{g: S.stats(fn(c), m) for g, m in masks.items()}}
            cap[ev][name] = entry
        fn = lambda c, E=E: c / E  # noqa: E731
        ca = tune_median_zero(S, fn, masks["tuning"])
        cap[ev]["c / E alone"] = {"c": ca, **{g: S.stats(fn(ca), m) for g, m in masks.items()}}
        prod = df.rho50.to_numpy() * E
        cap[ev]["rho50 x E"] = {"median": float(np.median(prod)), "p16": float(np.percentile(prod, 16)), "p84": float(np.percentile(prod, 84)),
                                "max": float(prod.max()), "sd_log10": float(np.std(np.log10(prod), ddof=1))}
    lag["cap"] = cap
    for c in (1, 1.585, 2):
        lag[f"ray by ray, E_perp, c = {c}"] = {g: S.stats(df[f"rho_ray_{c:g}"].to_numpy(), m) for g, m in masks.items()}
    out["lagrange"] = lag
    # comparison of the capped scores (experiment 113's own definition of E) with repair.json
    for name in BASES:
        th = rep["forms"][MAP113_CAP[name]]
        mine = cap["E_perp_all"][name]
        cmp(f"min({name}, c / E_lin): c with median x = 0 on the tuning half", mine["c_median_zero"]["tuning"], rep["tuned"][MAP113_CAP[name]]["c_median_zero_on_tuning_half"],
            tol=2e-3, source="repair.json")
        if name == "rho_geo":
            for label, key in (("c = 1", "c_1"), ("c = 2", "c_2")):
                for g in masks:
                    cmp(f"min(rho_geo, {label[4:]} / E_lin), {g}: near pairs right", mine[label][g]["near_right"], th[key][GROUPS113[g]]["near_right"], source="repair.json")
            for g in masks:
                # their tuned value 1.58475 against this experiment's 1.585
                cmp(f"min(rho_geo, 1.585 / E_lin), {g}: near pairs right", mine["c = 1.585"][g]["near_right"], th["c_tuned"][GROUPS113[g]]["near_right"], source="repair.json")
                cmp(f"min(rho_geo, 1.585 / E_lin), {g}: median x", mine["c = 1.585"][g]["median_x"], th["c_tuned"][GROUPS113[g]]["median"], tol=2e-3, source="repair.json")
                cmp(f"min(rho_geo, 1.585 / E_lin), {g}: within a factor 2", mine["c = 1.585"][g]["within_factor_2"], th["c_tuned"][GROUPS113[g]]["within_factor_2"], source="repair.json")
            cmp("min(rho_geo, 1.585 / E_lin): orbits on which the cap binds", mine["c = 1.585"]["binds_of_55"],
                sum(th["c_tuned"][GROUPS113[g]]["new_term_binds"] for g in ("tuning", "scoring", "pilot")), source="repair.json")
    out["repair_json_keys_of_the_capped_form"] = list(rep["forms"]["min(geo, c / E_lin)"].keys())

    # ---------- catalogue sets ----------
    cat, sets = D.catalogue()
    cl = pd.read_csv(V.R113 / "catalogue_linear.csv")
    catres = {"inputs": {}}
    m = cat.merge(cl[["set", "orbit_id", "E_lin"]], on=["set", "orbit_id"], how="left")
    for a, b in (("rho_geo", "rho_geo_106"), ("rho_S2", "rho_S2_106"), ("rho_cov_c", "rho_cov_c_106"), ("kappa_exact_here", "kappa_exact")):
        catres["inputs"][f"largest relative difference of {a} from the stored value"] = float((cat[a] / cat[b] - 1).abs().max())
    for ev in E_VARIANTS:
        r = m[ev] / m["E_lin"]
        catres["inputs"][f"{ev} / E_lin of 113"] = {name: {"min": float(r[m["set"] == name].min()), "median": float(r[m["set"] == name].median()),
                                                           "max": float(r[m["set"] == name].max())} for name in V.SET_ORDER}
    catres["inputs"]["Krein signs equal to stored"] = [int(cat.sigma_equals_stored.sum()), int(len(cat))]
    rr = m["E_perp"] / m["E_lin"]
    catres["inputs"]["orbits whose E_lin of 113 is more than 1 % above E_perp (rounding at a turning phase)"] = {
        name: [int((rr[m["set"] == name] < 0.99).sum()), int((m["set"] == name).sum())] for name in V.SET_ORDER}
    catres["inputs"]["orbits whose E_lin of 113 is more than 1 % below E_perp (coarser phase grid)"] = {
        name: [int((rr[m["set"] == name] > 1.01).sum()), int((m["set"] == name).sum())] for name in V.SET_ORDER}
    tot = {name: [0, 0] for name in BASES}
    med = {name: [] for name in BASES}
    for sname in V.SET_ORDER:
        d, Sc = sets[sname]
        entry = {"orbits": int(len(d)), "inside_the_ladder": int((d.code == 0).sum())}
        for name, col in BASES.items():
            st = Sc.stats(d[col].to_numpy())
            entry[name] = st
            tot[name][0] += st["near_right"]
            tot[name][1] += st["near_pairs"]
            med[name].append(st["median_x"])
            th = rep["catalogue"][MAP113_CAP[name]]["c_tuned"]["R2b_t20" if sname == "R2b" else sname]["before"]
            cmp(f"catalogue {sname}, {name}: near pairs right", st["near_right"], th["near_right"], source="repair.json")
            cmp(f"catalogue {sname}, {name}: median x", st["median_x"], th["median"], source="repair.json")
            cmp(f"catalogue {sname}, {name}: half width", st["half_width"], th["half_width"], source="repair.json")
        inside = (d.code == 0).to_numpy()
        for ev in E_VARIANTS:
            E = d[ev].to_numpy()
            e2 = {"largest rho_geo x E": float((d.rho_geo * E).max()), "largest rho_S2 x E": float((d.rho_S2 * E).max()),
                  "largest rho_cov_c x E": float((d.rho_cov_c * E).max()),
                  "rho50 x E, median (inside the ladder)": float(np.median((d.rho50 * E)[inside])), "rho50 x E, largest (inside the ladder)": float((d.rho50 * E)[inside].max()),
                  "E median": float(np.median(E))}
            for c in (1.0, 1.41, 1.585, 2.0):
                e2[f"cap binds, c = {c:g}"] = {name: int((d[col].to_numpy() > c / E).sum()) for name, col in BASES.items()}
            entry[ev] = e2
        catres[sname] = entry
    catres["pooled near pairs right"] = {name: {"right": tot[name][0], "pairs": tot[name][1], "share": tot[name][0] / tot[name][1]} for name in BASES}
    catres["sd of the five set medians of x"] = {name: float(np.std(med[name], ddof=1)) for name in BASES}
    cmp("catalogue: pooled near pairs right, rho_geo", catres["pooled near pairs right"]["rho_geo"]["share"], 0.837, tol=1e-3, source="README of 113, section 8")
    cmp("catalogue: sd of the five set medians, rho_geo", catres["sd of the five set medians of x"]["rho_geo"], 0.057, tol=1e-3, source="README of 113, section 8")
    out["catalogue"] = catres

    # ---------- six sets: sd of the set medians with and without the cap ----------
    six = {}
    for ev, c in (("E_perp_all", 1.585), ("E_perp", 1.41), ("E_perp", 1.585)):
        for name, col in BASES.items():
            m_un = med[name] + [lag[name]["scoring"]["median_x"]]
            key = "c tuned on the tuning half" if (ev, c) == ("E_perp", 1.41) else "c = 1.585"
            if name != "rho_geo" and key == "c tuned on the tuning half":
                # the same constant for every base: the one tuned for rho_geo
                E = df[ev].to_numpy()
                mc = S.stats(np.minimum(df[col].to_numpy(), cap[ev]["rho_geo"]["c tuned on the tuning half"]["c"] / E), masks["scoring"])["median_x"]
            else:
                mc = cap[ev][name][key]["scoring"]["median_x"]
            six[f"{name}; {ev}; c = {c}"] = {"sd of six set medians without the cap": float(np.std(m_un, ddof=1)),
                                           "sd of six set medians with the cap": float(np.std(med[name] + [mc], ddof=1)),
                                           "sixth median with the cap": mc}
    out["six_sets"] = six
    for name, v113 in (("rho_geo", (0.121, 0.051)), ("rho_cov x 0.637", (0.112, 0.084)), ("rho_S2", (0.171, 0.139))):
        cmp(f"sd of six set medians, {name}, without the cap", six[f"{name}; E_perp_all; c = 1.585"]["sd of six set medians without the cap"], v113[0], tol=1.5e-3, source="README of 113, section 8")
        cmp(f"sd of six set medians, {name}, with the cap 1.585", six[f"{name}; E_perp_all; c = 1.585"]["sd of six set medians with the cap"], v113[1], tol=1.5e-3, source="README of 113, section 8")

    # ---------- statements of experiment 113 checked against its own files ----------
    sc = json.loads((V.R113 / "split_check.json").read_text())
    out["statement_checks"] = {
        "README of 113: 'the gain is positive in every split' (rho_geo)": {"split_check.json share_of_splits_with_a_gain": sc["rho_geo"]["gain"]["share_of_splits_with_a_gain"]},
    }
    if sc["rho_geo"]["gain"]["share_of_splits_with_a_gain"] < 1.0:
        dis.append({"quantity": "share of the 500 splits with a gain (rho_geo)", "here": sc["rho_geo"]["gain"]["share_of_splits_with_a_gain"], "experiment_113": 1.0,
                    "source": "split_check.json against the wording 'positive in every split' of the README (rounding of 0.998 to 100 %)"})
    V.write_json(V.OUT / "scores.json", out)

    # ---------- a readable table ----------
    L = ["# Experiment 115: scores recomputed", "", "**" + V.BANNER + "** Written by `experiments/115_lagrange_verify/v03_scores.py`. "
         "x = log10(measured rho_50 / predicted radius); x < 0: the prediction is too generous. Half width: half of the 16 % to 84 % range of x. "
         "Near pair: an (orbit, rung) pair within half a decade of the measured rho_50.", "",
         "## Lagrange development orbits (48 draws of experiment 113, 7 pilot orbits of experiment 111)", "",
         "| radius | E_lin as | c | group | median x | half width | near pairs right | within a factor 2 | rank correlation | cap binds (of 55) |", "|---|---|---|---|---|---|---|---|---|---|"]

    def row(name, ev, c, g, s, b=""):
        return "| %s | %s | %s | %s | %+.2f | %.2f | %d of %d (%.3f) | %d of %d | %s | %s |" % (
            name, ev, c, g, s["median_x"], s["half_width"], s["near_right"], s["near_pairs"], s["near_acc"], s["within_factor_2"], s["scored"],
            ("%+.2f" % s["rank_corr"]) if "rank_corr" in s else "-", b)
    for name in BASES:
        for g in masks:
            L.append(row(name, "-", "-", g, lag[name][g]))
    for g in masks:
        L.append(row("one radius for every orbit, fitted on the tuning half", "-", "%.4g" % c0, g, lag["one radius, fitted on the tuning half"][g]))
    for ev in E_VARIANTS:
        for name in BASES:
            for label in ("c tuned on the tuning half", "c = 1", "c = 1.585", "c = 2"):
                e = cap[ev][name][label]
                for g in masks:
                    L.append(row(f"min({name}, c / E)", ev, "%.3f" % e["c"], g, e[g], str(e["binds_of_55"])))
    L += ["", "## Catalogue development sets (measured radii and share curves of the master table, experiment 104)", "",
          "| set | orbits (inside the ladder) | radius | median x | half width | near pairs right | largest radius x E_perp | cap binds at c = 1 / 1.41 / 1.585 / 2 (E_perp) | the same with E_full |", "|---|---|---|---|---|---|---|---|---|"]
    for sname in V.SET_ORDER:
        e = catres[sname]
        for name, col in BASES.items():
            s = e[name]
            key = {"rho_geo": "largest rho_geo x E", "rho_S2": "largest rho_S2 x E", "rho_cov x 0.637": "largest rho_cov_c x E"}[name]
            L.append("| %s | %d (%d) | %s | %+.2f | %.2f | %d of %d (%.3f) | %.3f | %s | %s |" % (
                sname, e["orbits"], e["inside_the_ladder"], name, s["median_x"], s["half_width"], s["near_right"], s["near_pairs"], s["near_acc"], e["E_perp"][key],
                " / ".join(str(e["E_perp"][f"cap binds, c = {c:g}"][name]) for c in (1.0, 1.41, 1.585, 2.0)),
                " / ".join(str(e["E_full"][f"cap binds, c = {c:g}"][name]) for c in (1.0, 1.41, 1.585, 2.0))))
    L += ["", "Pooled near pairs right over the five sets: " + "; ".join("%s %d of %d (%.3f)" % (n, v["right"], v["pairs"], v["share"]) for n, v in catres["pooled near pairs right"].items()) + ".",
          "", "## Disagreements with experiment 113 (%d; %d compared quantities agree)" % (len(dis), len(agr)), ""]
    if dis:
        L += ["| quantity | here | experiment 113 | source |", "|---|---|---|---|"]
        for d_ in dis:
            L.append("| %s | %s | %s | %s |" % (d_["quantity"], d_["here"], d_["experiment_113"], d_["source"]))
    (V.OUT / "scores.md").write_text("\n".join(L) + "\n")
    print("compared quantities that agree:", len(agr), "; disagreements:", len(dis))
    for d_ in dis:
        print("  DISAGREE", d_)
    print(json.dumps(out["lagrange_inputs"], indent=1))
    print(json.dumps(out["six_sets"], indent=1))
    print("keys of the capped form in repair.json:", out["repair_json_keys_of_the_capped_form"])


if __name__ == "__main__":
    main()
