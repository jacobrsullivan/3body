"""Experiment 083, part 3 (EXPLORATORY, post hoc): what the departure bound measures.

Reads the pipeline's stored neighbours of the 141 linearly stable sampled orbits and the linear
predictions of departure_linear.py. Writes part3_summary.json, part3_orbits.csv, part3_tables.md
and fig_part3_*.png into results/083_opening1_remeasure/. Nothing here is a confirmatory result.
"""
import csv
import json
import math

import numpy as np
from scipy.stats import spearmanr

import remeasure_lib as rl
from remeasure_lib import nb, pl
import plot_style as ps
from plot_style import plt

H = 2000
BOUND = 10.0


def q(a, p):
    return float(np.quantile(a, p)) if len(a) else None


def med(a):
    return float(np.median(a)) if len(a) else None


def sp(x, y):
    if len(x) < 3:
        return None
    r = spearmanr(x, y)
    return [float(r.statistic), float(r.pvalue), len(x)]


def md(rows, header):
    def f(v):
        if v is None:
            return "-"
        if isinstance(v, float):
            return f"{v:.3g}"
        return str(v)
    out = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    out += ["| " + " | ".join(f(v) for v in r) + " |" for r in rows]
    return "\n".join(out)


def main():
    cfg = rl.cfg()
    ladder = cfg["o3"]["rho_ladder"]
    samp = {s["id"]: s for s in rl.sample() if s["verdict"] == "stable"}
    prep = rl.prep_ok()
    lin_rows = [r for r in pl.read_jsonl(rl.OUT / "part3_linear.jsonl") if r.get("status") == "ok"]
    lin_orb = {r["id"]: r["orbit"] for r in lin_rows}
    lin = {x["id"]: x for r in lin_rows for x in r["neighbours"]}
    stored = rl.stored_neighbours(set(samp))
    thr_off = pl.label_thresholds(cfg, "departure_off")
    thr_pri = pl.label_thresholds(cfg, "primary")
    S = {"exploratory": True, "n_orbits": len(samp), "n_orbits_with_linear_prediction": len(lin_orb),
         "n_stored_neighbours": len(stored), "horizon": H, "bound": BOUND}

    # ---- per neighbour -----------------------------------------------------------------------
    orb = {}
    for oid, s in samp.items():
        ang = prep[oid]["label"]["angles_turns"]
        nus = min(min(a, 0.5 - a) for a in ang)
        orb[oid] = {"id": oid, "stratum": s["stratum"], "margin": s["margin"], "margin_rho": s.get("margin_rho"),
                    "angles": ang, "nu_slow": nus, "nu_diff": abs(ang[0] - ang[1]) if len(ang) == 2 else None,
                    "hyp": 1.0 / (2 * math.pi * nus), "ell": prep[oid]["orb"]["ell"],
                    "dmin_over_ell": prep[oid]["orb"]["d_min"] / prep[oid]["orb"]["ell"], "nb": []}
    for r in stored:
        lab_off = nb.classify(r, H, thr_off)
        lab_pri = nb.classify(r, H, thr_pri)
        rec = {"id": r["id"], "j": r["rho_index"], "rho": r["rho"], "lab_off": lab_off, "lab_pri": lab_pri}
        if lab_off == "regular":            # regular by MEGNO, reached the horizon, energy error in bound
            h = r["horizons"][str(H)]
            rec.update({"R": nb.amplification(r, H), "exc": h["excursion"], "first": r["excursion_first_period"],
                        "exc_1000": r["horizons"]["1000"]["excursion"], "megno": h["megno"]})
            x = lin.get(r["id"])
            if x:
                rec.update({"R_lin": x["lin_exc_2000"] / x["lin_first"], "lin_first": x["lin_first"],
                            "lin_exc": x["lin_exc_2000"], "lin_norm_2000": x["lin_norm_2000"]})
        orb[r["orbit"]]["nb"].append(rec)
    allnb = [dict(x, orbit=o["id"], nu_slow=o["nu_slow"], hyp=o["hyp"], stratum=o["stratum"])
             for o in orb.values() for x in o["nb"]]
    mreg = [x for x in allnb if x["lab_off"] == "regular"]
    S["n_megno_regular_at_horizon"] = len(mreg)
    S["n_with_linear_prediction"] = sum("R_lin" in x for x in mreg)

    # ---- T1: by rung, measured ratio against the two predictions -------------------------------
    t1 = []
    for j, rho in enumerate(ladder):
        xs = [x for x in mreg if x["j"] == j]
        xl = [x for x in xs if "R_lin" in x]
        if not xs:
            continue
        R = np.array([x["R"] for x in xs])
        row = {"rho": rho, "n": len(xs), "median_R": med(R), "share_departed": float(np.mean(R > BOUND)),
               "spearman_R_vs_hyp": sp(R, [x["hyp"] for x in xs])}
        if xl:
            Rm = np.array([x["R"] for x in xl])
            Rl = np.array([x["R_lin"] for x in xl])
            lg = np.log10(Rm / Rl)
            fl = np.log10(np.array([x["first"] for x in xl]) / np.array([x["lin_first"] for x in xl]))
            row.update({"n_lin": len(xl), "spearman_R_vs_lin": sp(Rm, Rl), "median_abs_log10_R_over_lin": med(np.abs(lg)),
                        "share_within_10pct": float(np.mean(np.abs(lg) < math.log10(1.1))),
                        "share_within_factor_2": float(np.mean(np.abs(lg) < math.log10(2.0))),
                        "median_abs_log10_first_over_lin_first": med(np.abs(fl)),
                        "departed_measured": int(np.sum(Rm > BOUND)), "departed_linear": int(np.sum(Rl > BOUND)),
                        "departed_both": int(np.sum((Rm > BOUND) & (Rl > BOUND))),
                        "departed_measured_only": int(np.sum((Rm > BOUND) & (Rl <= BOUND))),
                        "departed_linear_only": int(np.sum((Rm <= BOUND) & (Rl > BOUND))),
                        "median_log10_R_over_hyp": med(np.log10(Rm / np.array([x["hyp"] for x in xl]))),
                        "n_R_above_2_R_lin": int(np.sum(Rm > 2 * Rl)), "n_R_below_half_R_lin": int(np.sum(Rm < 0.5 * Rl)),
                        "departed_and_R_above_2_R_lin": int(np.sum((Rm > BOUND) & (Rm > 2 * Rl)))})
        gr = np.array([x["exc"] / x["exc_1000"] for x in xs])
        row["departed_still_growing_1000_to_2000_by_5pct"] = int(np.sum((R > BOUND) & (gr > 1.05)))
        t1.append(row)
    S["by_rung"] = t1

    # ---- per orbit at the rung of Y --------------------------------------------------------------
    jy = pl.y_index(cfg)
    rows_csv = []
    for o in orb.values():
        at = [x for x in o["nb"] if x["j"] == jy]
        mr = [x for x in at if x["lab_off"] == "regular"]
        R = np.array([x["R"] for x in mr])
        o["n_y"] = len(at)
        o["n_mreg"] = len(mr)
        o["n_dep"] = int(np.sum(R > BOUND)) if len(mr) else 0
        o["share_dep"] = o["n_dep"] / len(mr) if mr else None
        o["median_R"], o["max_R"] = med(R), (float(R.max()) if len(mr) else None)
        ml = [x for x in mr if "R_lin" in x]
        o["n_dep_lin"] = int(sum(x["R_lin"] > BOUND for x in ml)) if ml else None
        o["share_dep_lin"] = o["n_dep_lin"] / len(ml) if ml else None
        o["median_R_lin"] = med([x["R_lin"] for x in ml])
        o["median_exc"] = med([x["exc"] for x in mr])
        o["median_exc_departed"] = med([x["exc"] for x in mr if x["R"] > BOUND])
        o["n_regular_primary"] = sum(x["lab_pri"] == "regular" for x in at)
        o["Y_primary"] = int(o["n_regular_primary"] / len(at) >= 0.9)
        o["Y_departure_off"] = int(len(mr) / len(at) >= 0.9)
        # Y when "departed" is decided by the LINEAR prediction alone (other labels as measured)
        o["Y_linear_departure"] = (int((len(mr) - sum(x.get("R_lin", 0.0) > BOUND for x in mr)) / len(at) >= 0.9)
                                   if len(ml) == len(mr) else None)
        lo = lin_orb.get(o["id"], {})
        o["amp_O3_2000"], o["amp_O3_first"] = lo.get("amp_O3_2000"), lo.get("amp_O3_first_period")
        o["amp_O3_powers"], o["cond_eigvec"] = lo.get("amp_O3_powers_2000"), lo.get("cond_Mred_eigvec")
        o["angles_Mred"] = lo.get("angles_Mred")
        rows_csv.append(o)
    rows_csv.sort(key=lambda o: o["margin"])
    cols = ["id", "stratum", "margin", "nu_slow", "nu_diff", "hyp", "n_y", "n_mreg", "n_dep", "share_dep", "median_R",
            "max_R", "n_dep_lin", "share_dep_lin", "median_R_lin", "median_exc", "median_exc_departed",
            "n_regular_primary", "Y_primary", "Y_departure_off", "Y_linear_departure", "amp_O3_first", "amp_O3_2000",
            "amp_O3_powers", "cond_eigvec", "dmin_over_ell"]
    with open(rl.OUT / "part3_orbits.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(cols)
        for o in rows_csv:
            w.writerow([o.get(c) for c in cols])

    # check of the shares and Y recomputed here against the pipeline's own analysis table
    tab = {r["id"]: r for r in csv.DictReader(open(rl.RUN / "analysis_before_postfreeze" / "orbit_table.csv"))}
    S["check_against_pipeline_orbit_table"] = {
        "orbits": len(rows_csv),
        "Y_primary_equal": int(sum(int(tab[o["id"]]["Y_primary"]) == o["Y_primary"] for o in rows_csv)),
        "share_primary_at_y_rho_equal": int(sum(abs(float(tab[o["id"]][f"share_primary_rho{jy}"]) - o["n_regular_primary"] / o["n_y"]) < 1e-12
                                                for o in rows_csv))}
    # check of the reduced monodromy against the labeller's angles
    dang = [max(abs(a - b) for a, b in zip(sorted(o["angles"]), sorted(o["angles_Mred"])))
            for o in rows_csv if o.get("angles_Mred") and len(o["angles_Mred"]) == len(o["angles"])]
    S["check_angles_Mred_vs_labeller"] = {"n": len(dang), "max_abs_diff_turns": max(dang) if dang else None,
                                          "n_not_comparable": sum(1 for o in rows_csv if o.get("angles_Mred") is not None
                                                                  and len(o["angles_Mred"]) != len(o["angles"]))}

    # ---- T2: share departed per orbit against nu_slow and against the linear prediction ---------
    ok = [o for o in rows_csv if o["n_mreg"] >= 16]
    S["per_orbit_min_megno_regular"] = 16
    S["per_orbit_n"] = len(ok)
    sd = [o["share_dep"] for o in ok]
    S["per_orbit_spearman"] = {
        "share_departed_vs_nu_slow": sp(sd, [o["nu_slow"] for o in ok]),
        "share_departed_vs_margin": sp(sd, [o["margin"] for o in ok]),
        "share_departed_vs_linear_share": sp([o["share_dep"] for o in ok if o["share_dep_lin"] is not None],
                                             [o["share_dep_lin"] for o in ok if o["share_dep_lin"] is not None]),
        "median_R_vs_hyp": sp([o["median_R"] for o in ok], [o["hyp"] for o in ok]),
        "median_R_vs_median_R_lin": sp([o["median_R"] for o in ok if o["median_R_lin"]],
                                       [o["median_R_lin"] for o in ok if o["median_R_lin"]]),
        "share_departed_vs_cond_eigvec": sp([o["share_dep"] for o in ok if o["cond_eigvec"]],
                                            [o["cond_eigvec"] for o in ok if o["cond_eigvec"]]),
        "share_departed_vs_amp_O3_2000": sp([o["share_dep"] for o in ok if o["amp_O3_2000"]],
                                            [o["amp_O3_2000"] for o in ok if o["amp_O3_2000"]]),
        "share_departed_vs_amp_O3_2000_over_first": sp([o["share_dep"] for o in ok if o["amp_O3_2000"]],
                                                       [o["amp_O3_2000"] / o["amp_O3_first"] for o in ok if o["amp_O3_2000"]]),
        "share_departed_vs_dmin_over_ell": sp(sd, [o["dmin_over_ell"] for o in ok]),
        "share_departed_vs_nu_diff": sp(sd, [o["nu_diff"] for o in ok]),
    }
    cut0 = 1.0 / (2 * math.pi * BOUND)
    al = [o for o in rows_csv if o.get("amp_O3_powers")]
    S["per_orbit_linear_amplification"] = {
        "n_orbits": len(al),
        "spearman_powers_of_Mred_vs_hyp": sp([o["amp_O3_powers"] for o in al], [o["hyp"] for o in al]),
        "spearman_amp_O3_2000_vs_hyp": sp([o["amp_O3_2000"] for o in al], [o["hyp"] for o in al]),
        "spearman_powers_of_Mred_vs_cond_eigvec": sp([o["amp_O3_powers"] for o in al], [o["cond_eigvec"] for o in al]),
        "median_powers_of_Mred": med([o["amp_O3_powers"] for o in al]), "median_amp_O3_first_period": med([o["amp_O3_first"] for o in al]),
        "median_amp_O3_2000": med([o["amp_O3_2000"] for o in al]), "median_hyp": med([o["hyp"] for o in al]),
        "median_powers_over_hyp": med([o["amp_O3_powers"] / o["hyp"] for o in al]),
        "spearman_powers_of_Mred_vs_hyp_nu_below_cut": sp([o["amp_O3_powers"] for o in al if o["nu_slow"] < cut0],
                                                           [o["hyp"] for o in al if o["nu_slow"] < cut0]),
        "spearman_powers_of_Mred_vs_hyp_nu_above_cut": sp([o["amp_O3_powers"] for o in al if o["nu_slow"] >= cut0],
                                                           [o["hyp"] for o in al if o["nu_slow"] >= cut0]),
        "median_powers_over_hyp_nu_below_cut": med([o["amp_O3_powers"] / o["hyp"] for o in al if o["nu_slow"] < cut0]),
        "median_powers_over_hyp_nu_above_cut": med([o["amp_O3_powers"] / o["hyp"] for o in al if o["nu_slow"] >= cut0]),
        "by_stratum": {st: {"n": sum(o["stratum"] == st for o in al),
                            "median_hyp": med([o["hyp"] for o in al if o["stratum"] == st]),
                            "median_powers_of_Mred": med([o["amp_O3_powers"] for o in al if o["stratum"] == st]),
                            "median_amp_O3_first_period": med([o["amp_O3_first"] for o in al if o["stratum"] == st]),
                            "median_amp_O3_2000": med([o["amp_O3_2000"] for o in al if o["stratum"] == st]),
                            "median_cond_eigvec": med([o["cond_eigvec"] for o in al if o["stratum"] == st])}
                       for st in ("st1", "st2", "st3", "st4")},
        "text": "powers_of_Mred = largest singular value of M_red^n, n <= 2,000, O3 norm, phase 0; amp_O3_2000 = the same for the "
                "reduced transition matrix to 64 points of the period; first_period = n = 0 only"}
    dl = [abs(o["share_dep"] - o["share_dep_lin"]) for o in ok if o["share_dep_lin"] is not None]
    S["per_orbit_abs_diff_share_departed_measured_vs_linear"] = {"n": len(dl), "mean": float(np.mean(dl)) if dl else None,
                                                                 "max": max(dl) if dl else None}
    # the hypothesis in its two-sided form: slow angle below / above 0.016
    cut = 1.0 / (2 * math.pi * BOUND)
    S["nu_cut"] = cut
    groups = {}
    for name, sel in (("nu_slow_below_cut", [o for o in ok if o["nu_slow"] < cut]),
                      ("nu_slow_above_cut", [o for o in ok if o["nu_slow"] >= cut])):
        sh = np.array([o["share_dep"] for o in sel])
        groups[name] = {"n_orbits": len(sel), "n_neighbours": int(sum(o["n_mreg"] for o in sel)),
                        "n_departed": int(sum(o["n_dep"] for o in sel)),
                        "pooled_share_departed": float(sum(o["n_dep"] for o in sel) / max(1, sum(o["n_mreg"] for o in sel))),
                        "orbits_with_no_departed": int(np.sum(sh == 0)), "orbits_with_share_above_0.1": int(np.sum(sh > 0.1)),
                        "orbits_with_share_above_0.5": int(np.sum(sh > 0.5)), "median_orbit_share": med(sh),
                        "median_of_orbit_median_R": med([o["median_R"] for o in sel]),
                        "median_hyp": med([o["hyp"] for o in sel])}
    S["hypothesis_groups"] = groups
    by_st = {}
    for st in ("st1", "st2", "st3", "st4"):
        sel = [o for o in rows_csv if o["stratum"] == st]
        sel16 = [o for o in sel if o["n_mreg"] >= 16]
        nd_, nm_ = int(sum(o["n_dep"] for o in sel)), int(sum(o["n_mreg"] for o in sel))
        by_st[st] = {"n_orbits": len(sel), "n_orbits_16": len(sel16), "share_departed": nd_ / max(1, nm_),
                     "share_departed_cp95_neighbours_as_independent": list(rl.clopper_pearson(nd_, nm_)),
                     "orbits_with_share_departed_above_0.1": int(sum((o["share_dep"] or 0) > 0.1 for o in sel16)),
                     "n_megno_regular": int(sum(o["n_mreg"] for o in sel)), "n_departed": int(sum(o["n_dep"] for o in sel)),
                     "n_departed_linear": int(sum(o["n_dep_lin"] or 0 for o in sel)),
                     "Y_primary": int(sum(o["Y_primary"] for o in sel)), "Y_departure_off": int(sum(o["Y_departure_off"] for o in sel)),
                     "Y_linear_departure": int(sum(o["Y_linear_departure"] or 0 for o in sel)),
                     "Y_linear_departure_equals_primary": int(sum(o["Y_linear_departure"] == o["Y_primary"] for o in sel
                                                                  if o["Y_linear_departure"] is not None)),
                     "Y_linear_departure_available": int(sum(o["Y_linear_departure"] is not None for o in sel)),
                     "Y0_only_because_of_departed": int(sum(o["Y_primary"] == 0 and o["Y_departure_off"] == 1 for o in sel))}
    S["by_stratum"] = by_st

    # ---- T3: numerator or denominator? ----------------------------------------------------------
    num, den = [], []
    for o in rows_csv:
        mr = [x for x in o["nb"] if x["j"] == jy and x["lab_off"] == "regular"]
        dep = [x for x in mr if x["R"] > BOUND]
        reg = [x for x in mr if x["R"] <= BOUND]
        if len(dep) >= 5 and len(reg) >= 5:
            num.append(np.median([x["exc"] for x in dep]) / np.median([x["exc"] for x in reg]))
            den.append(np.median([x["first"] for x in dep]) / np.median([x["first"] for x in reg]))
    S["departed_vs_regular_within_orbit"] = {
        "n_orbits": len(num), "median_ratio_of_excursion_at_horizon": med(num),
        "median_ratio_of_first_period_excursion": med(den),
        "text": "orbits with at least 5 neighbours of each kind at rho = 1e-4; ratio = median over departed / median over regular"}

    # ---- T4: how far do departed neighbours end, in units of the orbit size ell ------------------
    t4 = []
    for j, rho in enumerate(ladder):
        for kind, sel in (("departed", [x for x in mreg if x["j"] == j and x["R"] > BOUND]),
                          ("regular and near", [x for x in mreg if x["j"] == j and x["R"] <= BOUND])):
            if not sel:
                continue
            e = np.array([x["exc"] for x in sel])
            g = e / np.array([x["exc_1000"] for x in sel])
            dm = e / np.array([orb[x["orbit"]]["dmin_over_ell"] for x in sel])
            t4.append({"rho": rho, "kind": kind, "n": len(sel), "exc_median": med(e), "exc_q90": q(e, 0.9), "exc_max": float(e.max()),
                       "exc_over_rho_median": med(e / rho), "exc_over_dmin_median": med(dm), "exc_over_dmin_max": float(dm.max()),
                       "growth_1000_to_2000_median": med(g), "share_growth_below_1.05": float(np.mean(g < 1.05)),
                       "share_exc_above_0.1": float(np.mean(e > 0.1))})
    S["absolute_excursion"] = t4

    # ---- T5: does the share of departed depend on rho? (same orbits at the three lowest rungs) --
    keep = [o for o in rows_csv if all(sum(1 for x in o["nb"] if x["j"] == j and x["lab_off"] == "regular") >= 16 for j in (0, 1, 2))]
    t5 = []
    for j in (0, 1, 2):
        xs = [x for o in keep for x in o["nb"] if x["j"] == j and x["lab_off"] == "regular"]
        t5.append({"rho": ladder[j], "n_orbits": len(keep), "n": len(xs), "share_departed": float(np.mean([x["R"] > BOUND for x in xs])),
                   "median_R": med([x["R"] for x in xs])})
    S["rho_dependence_same_orbits"] = t5
    if keep:
        a = [np.mean([x["R"] > BOUND for x in o["nb"] if x["j"] == 0 and x["lab_off"] == "regular"]) for o in keep]
        b = [np.mean([x["R"] > BOUND for x in o["nb"] if x["j"] == 2 and x["lab_off"] == "regular"]) for o in keep]
        S["rho_dependence_spearman_share_1e-5_vs_1e-4"] = sp(a, b)

    # ---- T6: the same label on the linearly UNSTABLE sampled orbits (no linear prediction here) ----
    allsamp = {s_["id"]: s_ for s_ in rl.sample()}
    uns = {i for i, s_ in allsamp.items() if s_["verdict"] == "unstable"}
    t6 = {}
    for r in rl.stored_neighbours(uns):
        if r["rho_index"] != jy:
            continue
        d = t6.setdefault(allsamp[r["orbit"]]["stratum"], {"orbits": set(), "n": 0, "mreg": 0, "dep": 0, "R": [], "exc": [], "exc_dep": [],
                                                            "growth_dep": []})
        d["orbits"].add(r["orbit"])
        d["n"] += 1
        if nb.classify(r, H, thr_off) == "regular":
            d["mreg"] += 1
            R_ = nb.amplification(r, H)
            d["R"].append(R_)
            d["exc"].append(r["horizons"][str(H)]["excursion"])
            if R_ > BOUND:
                d["dep"] += 1
                d["exc_dep"].append(r["horizons"][str(H)]["excursion"])
                d["growth_dep"].append(r["horizons"][str(H)]["excursion"] / r["horizons"]["1000"]["excursion"])
    R_uns = [x for d in t6.values() for x in d["R"]]
    exc_uns = [x for d in t6.values() for x in d["exc"]]
    S["ratio_at_y_rho_stable_vs_unstable"] = {
        "stable": {"n": sum(1 for x in mreg if x["j"] == jy), **{f"share_R_above_{b}": float(np.mean([x["R"] > b for x in mreg if x["j"] == jy]))
                                                                for b in (10, 30, 100)}},
        "unstable": {"n": len(R_uns), **{f"share_R_above_{b}": float(np.mean(np.array(R_uns) > b)) for b in (10, 30, 100)}}}
    S["unstable_strata_at_y_rho"] = {
        st: {"orbits": len(d["orbits"]), "neighbours": d["n"], "megno_regular": d["mreg"], "departed": d["dep"],
             "share_departed": d["dep"] / d["mreg"] if d["mreg"] else None, "median_R": med(d["R"]), "q90_R": q(d["R"], 0.9),
             "median_exc": med(d["exc"]), "median_exc_departed": med(d["exc_dep"]), "max_exc_departed": max(d["exc_dep"]) if d["exc_dep"] else None,
             "median_growth_1000_to_2000_departed": med(d["growth_dep"])}
        for st, d in sorted(t6.items())}
    S["stable_strata_at_y_rho"] = {}
    for st in ("st1", "st2", "st3", "st4"):
        xs = [x for x in mreg if x["j"] == jy and x["stratum"] == st]
        dep = [x for x in xs if x["R"] > BOUND]
        S["stable_strata_at_y_rho"][st] = {
            "megno_regular": len(xs), "departed": len(dep), "share_departed": len(dep) / len(xs) if xs else None,
            "median_R": med([x["R"] for x in xs]), "q90_R": q([x["R"] for x in xs], 0.9), "median_exc": med([x["exc"] for x in xs]),
            "median_exc_departed": med([x["exc"] for x in dep]), "max_exc_departed": max([x["exc"] for x in dep]) if dep else None,
            "median_growth_1000_to_2000_departed": med([x["exc"] / x["exc_1000"] for x in dep])}
    rl.write_json(rl.OUT / "part3_summary.json", S)

    # ---- tables -----------------------------------------------------------------------------------
    T = ["# Experiment 083, part 3: tables (EXPLORATORY, post hoc)", ""]
    T += ["## T1. Neighbours regular by MEGNO at 2,000 periods: measured ratio R = excursion(2,000) / excursion(first period) "
          "against the linear prediction and against 1 / (2 pi nu_slow)", ""]
    T.append(md([[r["rho"], r["n"], r["median_R"], r["share_departed"], r.get("n_lin"),
                  (r.get("spearman_R_vs_lin") or [None])[0], r.get("median_abs_log10_R_over_lin"), r.get("share_within_10pct"),
                  r.get("share_within_factor_2"), r.get("departed_measured"), r.get("departed_linear"), r.get("departed_both"),
                  r.get("departed_measured_only"), r.get("departed_linear_only"), r.get("n_R_above_2_R_lin"),
                  r.get("departed_still_growing_1000_to_2000_by_5pct"), (r["spearman_R_vs_hyp"] or [None])[0]]
                 for r in t1],
                ["rho", "n", "median R", "share R > 10", "n with prediction", "Spearman(R, R_lin)", "median abs log10(R / R_lin)",
                 "share within 10 %", "share within factor 2", "departed measured", "departed linear", "both",
                 "measured only", "linear only", "R > 2 R_lin", "departed and excursion grew > 5 % from 1,000 to 2,000",
                 "Spearman(R, 1/(2 pi nu_slow))"]))
    T += ["", "## T2. Per orbit at rho = 1e-4 (orbits with at least 16 MEGNO-regular neighbours): rank correlations", ""]
    T.append(md([[k, v[0] if v else None, v[1] if v else None, v[2] if v else None] for k, v in S["per_orbit_spearman"].items()],
                ["pair", "Spearman", "p", "n orbits"]))
    T += ["", "## T2b. The slow-angle form of the hypothesis (cut nu_slow = 1 / (20 pi) = %.4f)" % cut, ""]
    T.append(md([[k] + [v[c] for c in ("n_orbits", "n_neighbours", "n_departed", "pooled_share_departed", "orbits_with_no_departed",
                                         "orbits_with_share_above_0.1", "orbits_with_share_above_0.5", "median_orbit_share",
                                         "median_of_orbit_median_R", "median_hyp")] for k, v in groups.items()],
                ["group", "orbits", "MEGNO-regular neighbours", "departed", "pooled share", "orbits with none", "orbits > 0.1",
                 "orbits > 0.5", "median orbit share", "median of orbit median R", "median 1/(2 pi nu_slow)"]))
    T += ["", "## T2c. By stratum (all orbits of the stratum, rho = 1e-4)", ""]
    T.append(md([[k] + [v[c] for c in ("n_orbits", "n_megno_regular", "n_departed", "share_departed", "n_departed_linear", "Y_primary",
                                         "Y_departure_off", "Y0_only_because_of_departed", "Y_linear_departure",
                                         "Y_linear_departure_equals_primary", "Y_linear_departure_available")]
                 for k, v in by_st.items()],
                ["stratum", "orbits", "MEGNO-regular neighbours", "departed (measured)", "share", "departed (linear prediction)",
                 "Y = 1 primary", "Y = 1 bound off", "Y = 0 only because of departed", "Y = 1 with linear departure",
                 "orbits where that Y equals the primary Y", "of orbits"]))
    T += ["", "## T3. Largest growth of the O3 norm allowed by the linearised flow (per orbit, phase 0), by stratum", ""]
    la = S["per_orbit_linear_amplification"]
    T.append(md([[st] + [v[c] for c in ("n", "median_hyp", "median_powers_of_Mred", "median_cond_eigvec", "median_amp_O3_first_period",
                                          "median_amp_O3_2000")] for st, v in la["by_stratum"].items()],
                ["stratum", "orbits", "median 1/(2 pi nu_slow)", "median max sigma(M_red^n), n <= 2,000", "median condition number of the eigenvectors of M_red",
                 "median max sigma within the first period", "median max sigma over 2,000 periods"]))
    T += ["", f"Rank correlation over {la['n_orbits']} orbits: max sigma(M_red^n) with 1/(2 pi nu_slow) "
          f"{(la['spearman_powers_of_Mred_vs_hyp'] or [float('nan')])[0]:.3f}; with the condition number of the eigenvectors "
          f"{(la['spearman_powers_of_Mred_vs_cond_eigvec'] or [float('nan')])[0]:.3f}. Among orbits with nu_slow below 1/(20 pi): "
          f"correlation with 1/(2 pi nu_slow) {(la['spearman_powers_of_Mred_vs_hyp_nu_below_cut'] or [float('nan')])[0]:.3f} "
          f"(n = {(la['spearman_powers_of_Mred_vs_hyp_nu_below_cut'] or [0, 0, 0])[2]}), median of max sigma(M_red^n) x 2 pi nu_slow = "
          f"{la['median_powers_over_hyp_nu_below_cut']:.3g}; above: {(la['spearman_powers_of_Mred_vs_hyp_nu_above_cut'] or [float('nan')])[0]:.3f} "
          f"(n = {(la['spearman_powers_of_Mred_vs_hyp_nu_above_cut'] or [0, 0, 0])[2]}), median {la['median_powers_over_hyp_nu_above_cut']:.3g}.", ""]
    w = S["departed_vs_regular_within_orbit"]
    T += [f"Within-orbit comparison at rho = 1e-4 ({w['n_orbits']} orbits with at least 5 departed and 5 regular-and-near neighbours): "
          f"median over orbits of [median excursion at 2,000 of departed / of regular] = {w['median_ratio_of_excursion_at_horizon']:.3g}; "
          f"of [median first-period excursion of departed / of regular] = {w['median_ratio_of_first_period_excursion']:.3g}.", ""]
    T += ["", "## T4. Largest excursion up to 2,000 periods, in units of the orbit size ell", ""]
    T.append(md([[r[c] for c in ("rho", "kind", "n", "exc_median", "exc_q90", "exc_max", "exc_over_rho_median", "exc_over_dmin_median",
                                 "exc_over_dmin_max", "growth_1000_to_2000_median", "share_growth_below_1.05", "share_exc_above_0.1")]
                 for r in t4],
                ["rho", "label", "n", "median", "90 %", "max", "median / rho", "median / (d_min / ell)", "max / (d_min / ell)",
                 "median growth 1,000 -> 2,000", "share with growth < 1.05", "share above 0.1"]))
    T += ["", "## T5. The same orbits at the three smallest rungs (at least 16 MEGNO-regular neighbours at each)", ""]
    T.append(md([[r[c] for c in ("rho", "n_orbits", "n", "share_departed", "median_R")] for r in t5],
                ["rho", "orbits", "neighbours", "share R > 10", "median R"]))
    T += ["", "## T6. The ratio test by stratum at rho = 1e-4, linearly stable and linearly unstable sampled orbits "
          "(neighbours regular by MEGNO at 2,000 periods)", ""]
    both = {**S["stable_strata_at_y_rho"], **S["unstable_strata_at_y_rho"]}
    T.append(md([[st] + [v.get(c) for c in ("megno_regular", "departed", "share_departed", "median_R", "q90_R", "median_exc",
                                             "median_exc_departed", "max_exc_departed", "median_growth_1000_to_2000_departed")]
                 for st, v in both.items()],
                ["stratum", "MEGNO-regular neighbours", "departed", "share", "median R", "90 % of R", "median excursion",
                 "median excursion of departed", "largest excursion of departed", "median growth 1,000 -> 2,000 of departed"]))
    rs_ = S["ratio_at_y_rho_stable_vs_unstable"]
    T += ["", "Share of MEGNO-regular neighbours with ratio above 10 / 30 / 100: linearly stable orbits "
          + " / ".join(f"{rs_['stable'][f'share_R_above_{b}']:.3f}" for b in (10, 30, 100)) + f" (n = {rs_['stable']['n']}); linearly unstable orbits "
          + " / ".join(f"{rs_['unstable'][f'share_R_above_{b}']:.3f}" for b in (10, 30, 100)) + f" (n = {rs_['unstable']['n']}).", ""]
    (rl.OUT / "part3_tables.md").write_text("\n".join(T) + "\n")

    # ---- figures ----------------------------------------------------------------------------------
    cols3 = {0: ps.BLUE, 1: ps.ORANGE, 2: ps.AQUA}
    fig, axs = plt.subplots(1, 2, figsize=(10.5, 4.6))
    ax = axs[0]
    for j in (0, 1, 2):
        xs = [x for x in mreg if x["j"] == j and "R_lin" in x]
        ax.scatter([x["R_lin"] for x in xs], [x["R"] for x in xs], s=4, alpha=0.35, color=cols3[j], linewidths=0,
                   label=f"rho = {ladder[j]:g} (n = {len(xs):,})", rasterized=True)
    lim = (0.8, 300)
    ax.plot(lim, lim, color=ps.INK2, lw=1, ls="--")
    ax.axhline(BOUND, color=ps.INK, lw=0.8)
    ax.axvline(BOUND, color=ps.INK, lw=0.8)
    ax.text(lim[1] * 0.95, BOUND * 1.08, "frozen bound 10", ha="right", va="bottom", color=ps.INK2, fontsize=8)
    ax.set(xscale="log", yscale="log", xlim=lim, ylim=lim, xlabel="linear prediction of the ratio (Floquet solution)",
           ylabel="measured ratio: excursion(2,000 periods) / excursion(first period)",
           title="Measured against the linearised flow")
    ax.legend(loc="upper left", markerscale=3, fontsize=8)
    ax = axs[1]
    for j in (0, 1, 2):
        xs = [x for x in mreg if x["j"] == j]
        ax.scatter([x["hyp"] for x in xs], [x["R"] for x in xs], s=4, alpha=0.35, color=cols3[j], linewidths=0,
                   label=f"rho = {ladder[j]:g}", rasterized=True)
    limx = (0.6, 600)
    ax.plot(limx, limx, color=ps.INK2, lw=1, ls="--")
    ax.axhline(BOUND, color=ps.INK, lw=0.8)
    ax.set(xscale="log", yscale="log", xlim=limx, ylim=lim, xlabel="1 / (2 pi nu_slow) of the orbit",
           ylabel="measured ratio", title="Measured against the slow-angle formula")
    ax.legend(loc="upper left", markerscale=3, fontsize=8)
    fig.suptitle("Exploratory. Neighbours regular by MEGNO at 2,000 periods, 141 linearly stable orbits; dashed: equality",
                 fontsize=9, color=ps.INK2)
    ps.save(fig, rl.OUT / "fig_part3_ratio_vs_predictions.png")

    fig, axs = plt.subplots(1, 2, figsize=(10.5, 4.4))
    ax = axs[0]
    ax.scatter([o["nu_slow"] for o in ok], [o["share_dep"] for o in ok], s=26, color=ps.BLUE, edgecolors="white", linewidths=0.8)
    ax.axvline(cut, color=ps.INK, lw=0.8)
    ax.text(cut * 1.08, 0.97, "1 / (20 pi)", color=ps.INK2, fontsize=8, va="top")
    ax.set(xscale="log", xlabel="slow stability angle nu_slow (turns per period)", ylim=(-0.03, 1.03),
           ylabel="share with ratio > 10 among MEGNO-regular neighbours", title="Per orbit, against the slow angle")
    ax = axs[1]
    o2 = [o for o in ok if o["share_dep_lin"] is not None]
    ax.scatter([o["share_dep_lin"] for o in o2], [o["share_dep"] for o in o2], s=26, color=ps.BLUE, edgecolors="white", linewidths=0.8)
    ax.plot((0, 1), (0, 1), color=ps.INK2, lw=1, ls="--")
    ax.set(xlabel="share predicted by the linearised flow", ylabel="measured share", xlim=(-0.03, 1.03), ylim=(-0.03, 1.03),
           title="Per orbit, against the linear prediction")
    fig.suptitle(f"Exploratory. rho = 1e-4, 2,000 periods; {len(ok)} linearly stable orbits with at least 16 MEGNO-regular neighbours",
                 fontsize=9, color=ps.INK2)
    ps.save(fig, rl.OUT / "fig_part3_share_departed_per_orbit.png")

    fig, axs = plt.subplots(1, 2, figsize=(10.5, 4.2))
    ax = axs[0]
    xs = [x for x in mreg if x["j"] == jy]
    bins = np.logspace(-4.5, 0, 46)
    ax.hist([x["exc"] for x in xs if x["R"] <= BOUND], bins=bins, color=ps.BLUE, alpha=0.75,
            label=f"regular and near (n = {sum(x['R'] <= BOUND for x in xs):,})")
    ax.hist([x["exc"] for x in xs if x["R"] > BOUND], bins=bins, color=ps.ORANGE, alpha=0.75,
            label=f"departed (n = {sum(x['R'] > BOUND for x in xs):,})")
    ax.set(xscale="log", xlabel="largest shape excursion up to 2,000 periods, in units of the orbit size",
           ylabel="neighbours", title="How far the neighbours go (rho = 1e-4)")
    ax.legend(fontsize=8)
    ax = axs[1]
    ax.hist([x["first"] for x in xs if x["R"] <= BOUND], bins=bins, color=ps.BLUE, alpha=0.75, label="regular and near")
    ax.hist([x["first"] for x in xs if x["R"] > BOUND], bins=bins, color=ps.ORANGE, alpha=0.75, label="departed")
    ax.set(xscale="log", xlabel="shape excursion in the first period, in units of the orbit size", ylabel="neighbours",
           title="The denominator of the ratio (rho = 1e-4)")
    ax.legend(fontsize=8)
    fig.suptitle("Exploratory. Neighbours regular by MEGNO at 2,000 periods, 141 linearly stable orbits", fontsize=9, color=ps.INK2)
    ps.save(fig, rl.OUT / "fig_part3_absolute_excursion.png")
    fig, axs = plt.subplots(1, 2, figsize=(10.5, 4.2))
    xs = [x for x in mreg if x["j"] == jy]
    for ax, a, b, bins, xl in ((axs[0], [x["R"] for x in xs], R_uns, np.logspace(0, 3.5, 50),
                                "ratio: excursion(2,000 periods) / excursion(first period)"),
                               (axs[1], [x["exc"] for x in xs], exc_uns, np.logspace(-4, 0, 50),
                                "largest shape excursion up to 2,000 periods, in units of the orbit size")):
        ax.hist(a, bins=bins, color=ps.BLUE, alpha=0.75, label=f"linearly stable orbits (n = {len(a):,})")
        ax.hist(b, bins=bins, color=ps.ORANGE, alpha=0.75, label=f"linearly unstable orbits (n = {len(b):,})")
        ax.set(xscale="log", xlabel=xl, ylabel="neighbours")
        ax.legend(fontsize=8)
    for b_ in (10, 30, 100):
        axs[0].axvline(b_, color=ps.INK, lw=0.8)
        axs[0].text(b_ * 1.05, axs[0].get_ylim()[1] * 0.80, str(b_), color=ps.INK2, fontsize=8)
    axs[0].set_title("The ratio the departure bound tests (rho = 1e-4)")
    axs[1].set_title("The excursion itself (rho = 1e-4)")
    fig.suptitle("Exploratory. Neighbours regular by MEGNO at 2,000 periods; all sampled orbits of opening 1 with a decided verdict; "
                 "lines: bounds 10 (frozen), 30, 100", fontsize=9, color=ps.INK2)
    ps.save(fig, rl.OUT / "fig_part3_stable_vs_unstable.png")
    print(json.dumps({k: S[k] for k in ("n_megno_regular_at_horizon", "n_with_linear_prediction", "per_orbit_spearman",
                                        "hypothesis_groups", "by_stratum", "check_angles_Mred_vs_labeller",
                                        "check_against_pipeline_orbit_table")}, indent=1))
    print((rl.OUT / "part3_tables.md").read_text())


if __name__ == "__main__":
    main()
