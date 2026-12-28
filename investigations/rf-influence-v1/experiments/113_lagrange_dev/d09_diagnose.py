"""Experiment 113, step 9: why are the candidate radii too generous on the Lagrange family?

DEVELOPMENT PHASE, exploratory. Reads the tables of d04_tables.py and, when present, the outputs
of d05_horizon.py, d06_fates.py and d07_freq_curve.py. Nothing is integrated. Sections:
  A   measured radii and the candidates as they stand
  a   excursion limit: is rho_50 x (linearised excursion per unit displacement) constant?
      orbit level, neighbour level (area under the ROC curve inside one orbit; the threshold of
      each orbit and its spread across orbits), physical quantities
  b   resonance lines of higher order and line lists in one angle
  c   horizon
  d   validity of the normal form (size of neglected terms, error of the twist, the measured
      libration rhythm against the first-order one)
  e   the family: masses, slow angle, eccentricity
  f   how the lost neighbours end

Run from the campaign folder (about 1 minute):
    .env/bin/python -B experiments/113_lagrange_dev/d09_diagnose.py
Writes results/113_lagrange_dev/diagnosis.json, diagnosis.md, variants_lagrange.csv.
"""
from __future__ import annotations

import argparse
import json
import math
import pathlib
import sys

import d_lib as D
from d_lib import np

sys.path.insert(0, str(D.ROOT / "experiments" / "104_dev_master"))
import d_linear as DL  # noqa: E402
import d_score as SC  # noqa: E402
import d_variants as V  # noqa: E402

NEAR = 0.5


def auc(score, lost):
    """Area under the ROC curve of `score` for telling lost (1) from regular (0); ties count 1/2."""
    s, y = np.asarray(score, float), np.asarray(lost, bool)
    n1, n0 = int(y.sum()), int((~y).sum())
    if n1 == 0 or n0 == 0:
        return math.nan
    order = np.argsort(s, kind="mergesort")
    ranks = np.empty(len(s))
    sr = s[order]
    i = 0
    while i < len(s):
        j = i
        while j + 1 < len(s) and sr[j + 1] == sr[i]:
            j += 1
        ranks[order[i:j + 1]] = 0.5 * (i + j) + 1.0
        i = j + 1
    return float((ranks[y].sum() - n1 * (n1 + 1) / 2.0) / (n1 * n0))


def threshold(score, lost):
    """The value t for which (regular with score > t) and (lost with score <= t) are equally many:
    the balanced cut between the two groups of one orbit."""
    s, y = np.asarray(score, float), np.asarray(lost, bool)
    cand = np.sort(s)
    best, bt = None, None
    for t in np.concatenate([[cand[0] * 0.999], np.sqrt(cand[:-1] * cand[1:]), [cand[-1] * 1.001]]):
        diff = abs(int(((~y) & (s > t)).sum()) - int((y & (s <= t)).sum()))
        if best is None or diff < best:
            best, bt = diff, t
    return float(bt)


def q3(v):
    v = np.asarray([x for x in v if x is not None and np.isfinite(x)], float)
    if not len(v):
        return {"n": 0}
    return {"n": int(len(v)), "median": float(np.median(v)), "p16": float(np.percentile(v, 16)), "p84": float(np.percentile(v, 84)),
            "min": float(v.min()), "max": float(v.max()), "sd": float(np.std(v, ddof=1)) if len(v) > 1 else math.nan,
            "half_width": float((np.percentile(v, 84) - np.percentile(v, 16)) / 2)}


def fmt(d, k="median", nd=2, sign=True):
    v = d.get(k) if isinstance(d, dict) else d
    if v is None or (isinstance(v, float) and not np.isfinite(v)):
        return "-"
    return ("%+." + str(nd) + "f") % v if sign else ("%." + str(nd) + "f") % v


def variant_radii(OUT, st):
    """Radii of every variant for every linearly stable orbit: DataFrame indexed by id."""
    import pandas as pd
    rows = []
    for r in st.itertuples():
        fr = V.load_frame(OUT / "linear_frames" / (r.id + ".npz"))
        l4 = V.lines_cap(fr, 4)
        o = {"id": r.id, "geo": V.variant(fr, l4), "S2": r.rho_S2, "cov_c": r.rho_cov_c, "self": r.rho_self,
             "geo_no_fraction": V.variant(fr, l4, frac=None)}
        assert abs(o["geo"] / r.rho_geo - 1.0) < 1e-9
        for cap in range(5, 13):
            o["cap%d" % cap] = V.variant(fr, V.lines_cap(fr, cap))
            o["cap%d_f0p5" % cap] = V.variant(fr, V.lines_cap(fr, cap), f_high=0.5)
        for cap in (5, 6, 8, 12):
            o["geo+lib%d" % cap] = V.variant(fr, V.merge(l4, V.lines_pure(fr, cap, (2,))))
            o["geo+pure%d" % cap] = V.variant(fr, V.merge(l4, V.lines_pure(fr, cap)))
        o["slow_lines"], o["slow_lines_f1"] = r.rho_geo_slow_lines, r.rho_geo_slow_lines_f1
        for name, hull in (("E", "hull_shape"), ("Theta", "hull_theta"), ("D", "hull_rel_any")):
            o["exc_%s_unit" % name] = V.variant(fr, None, exc_hull=hull, c_exc=1.0)       # 1 / (median A per unit rho)
        o["S3"] = math.sqrt(r.S3 * r.U / (2.0 * math.pi * r.kappa_exact))
        o["tw"] = r.rho_tw
        rows.append(o)
    return pd.DataFrame(rows).set_index("id")


def main():
    import pandas as pd
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--out", default=str(D.OUT))
    a = ap.parse_args()
    OUT = pathlib.Path(a.out)
    print(D.BANNER, flush=True)
    ot = pd.read_csv(OUT / "dev_orbit_table.csv")
    nt = pd.read_parquet(OUT / "dev_neighbour_table.parquet")
    sc = pd.read_csv(OUT / "dev_share_curves.csv")
    st = ot[ot.verdict == "stable"].reset_index(drop=True)
    un = ot[ot.verdict == "unstable"]
    S = SC.Set(st, sc[sc.horizon == 2000])
    R = {"status": D.BANNER}
    md = ["# Lagrange development set: diagnosis", "", "**" + D.BANNER + "** Written by `experiments/113_lagrange_dev/d09_diagnose.py`. "
          "Label v2, 2,000 periods, 32 neighbours per rung (pilot orbits above 0.1: 16). x = log10(measured rho_50 / predicted radius); "
          "x < 0: the prediction is too generous. Sources: `dev_orbit_table.csv`, `dev_neighbour_table.parquet`, `dev_share_curves.csv`.", ""]
    is_dev = (st.set == "dev113").to_numpy()
    groups = {"all linearly stable": np.ones(len(st), bool), "draws of this experiment": is_dev, "pilot of experiment 111": ~is_dev}

    # ---------------- A ----------------
    R["A"] = {"n_linearly_stable": int(len(st)), "n_linearly_unstable": int(len(un)),
              "code_counts": {str(k): int(v) for k, v in st.code.value_counts().items()},
              "rho50": q3(st.rho50[st.code == 0]), "log10_rho50": q3(np.log10(st.rho50[st.code == 0])),
              "unstable_share_at_smallest_rung_max": float(sc[sc.id.isin(un.id) & (sc.horizon == 2000)].share.max()) if len(un) else None,
              "n_rungs_in_fall": q3(st.n_rungs_in_fall), "rho50_without_near_differs": int((st.rho50_without_near != st.rho50).sum())}
    var = variant_radii(OUT, st)
    var.to_csv(OUT / "variants_lagrange.csv")
    R["A"]["candidates"] = {}
    md += ["## A. Measured radii and the candidates as they stand", "",
           "Linearly stable orbits: %d (%d draws of this experiment, %d pilot orbits); rho_50 inside the ladder for %d. "
           "log10 rho_50: median %.2f, 16 %% to 84 %% from %.2f to %.2f (sd %.2f)." % (
               len(st), is_dev.sum(), (~is_dev).sum(), (st.code == 0).sum(), R["A"]["log10_rho50"]["median"], R["A"]["log10_rho50"]["p16"],
               R["A"]["log10_rho50"]["p84"], R["A"]["log10_rho50"]["sd"]), "",
           "| candidate | group | orbits scored | median x | 16 % | 84 % | half width | sd | within a factor 2 | near pairs right | rank correlation |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]
    c0 = S.best_single_radius()
    cands = [("rho_geo (primary)", var.geo.to_dict()), ("rho_S2", var.S2.to_dict()), ("rho_cov x 0.637", var.cov_c.to_dict()),
             ("rho_self", var.self.to_dict()), ("one radius for every orbit (%.3g, refitted here)" % c0, c0)]
    for name, pred in cands:
        R["A"]["candidates"][name] = {}
        for gname, m in groups.items():
            s_ = S.stats(pred, m)
            R["A"]["candidates"][name][gname] = s_
            md.append("| %s | %s | %d | %s | %s | %s | %s | %s | %d | %d of %d (%.2f) | %s |" % (
                name, gname, s_["n_scored"], fmt(s_), fmt(s_, "p16"), fmt(s_, "p84"), fmt(s_, "half_width", sign=False), fmt(s_, "sd", sign=False),
                s_.get("within_factor_2", 0), s_["near_right"], s_["near_pairs"], s_["near_acc"], fmt(s_, "spearman_inside")))
    md.append("")

    md += ["Radii that carry a free constant (only the spread of x and the rank correlation are meaningful; the median of x is what the "
           "constant would have to absorb):", "",
           "| radius | orbits scored | median x (= log10 of the constant that centres it) | half width | sd | rank correlation with rho_50 |",
           "|---|---|---|---|---|---|"]
    R["A"]["free_constant"] = {}
    for label, col in (("1 / E_lin (excursion limit alone, shape excursion in units of ell)", "exc_E_unit"),
                       ("1 / Theta_lin (libration angle of the two smaller bodies)", "exc_Theta_unit"),
                       ("1 / D_lin (relative change of a pair distance)", "exc_D_unit"),
                       ("normal-form radius of round 1, sqrt(S3 U / (2 pi kappa_exact))", "S3"),
                       ("twist-only radius rho_tw = 1 / sqrt(2 pi kappa max|tau|)", "tw"),
                       ("rho_geo", "geo"), ("rho_S2", "S2")):
        s_ = S.stats(var[col].to_dict())
        R["A"]["free_constant"][col] = s_
        md.append("| %s | %d | %s | %s | %s | %s |" % (label, s_["n_scored"], fmt(s_), fmt(s_, "half_width", sign=False), fmt(s_, "sd", sign=False),
                                                 fmt(s_, "spearman_inside")))
    md.append("")
    # ---------------- a: excursion limit ----------------
    ins = st[st.code == 0].copy()
    ins["x_geo"] = np.log10(ins.rho50 / ins.rho_geo)
    Ra = {}
    # stored-style linear excursion per unit rho: median over the neighbours of the rungs up to 1e-3
    es = nt[(nt.rho <= 1e-3 * 1.0001) & nt.lin_excursion_2000.notna()].assign(e=lambda d: d.lin_excursion_2000 / d.rho).groupby("orbit").e.median()
    ins["E_stored"] = ins.id.map(es)
    quantities = [("L of experiment 101 (amplification over the horizon / first period)", "L"),
                  ("E_lin (first-order shape excursion per unit rho, units of ell)", "E_lin"),
                  ("E_stored (label's linear excursion / rho, median of the rungs up to 1e-3)", "E_stored"),
                  ("E_lin x ell (change of a pair distance per unit rho, triangle side = 1)", "E_abs"),
                  ("Theta_lin (libration of the angle between the two smaller bodies, radians per unit rho)", "Theta_lin"),
                  ("D_lin (largest relative change of a pair distance per unit rho)", "D_lin")]
    ins["E_abs"] = ins.E_lin * ins.ell
    md += ["## a. Excursion limit", "",
           "Product rho_50 x Q for each orbit-level quantity Q of the linearised motion, over the %d orbits with rho_50 inside the ladder. "
           "'not binding': rho_geo is more than a factor 1.41 above rho_50 (x below -0.15); 'binding': the others. "
           "A limit of the form rho_50 = c / Q needs a small spread of log10(rho_50 x Q); for comparison the spread of log10 rho_50 itself "
           "is %.2f (sd) and that of x(rho_geo) is %.2f." % (len(ins), np.std(np.log10(ins.rho50), ddof=1), np.std(ins.x_geo, ddof=1)), "",
           "| Q | range of Q | median of rho_50 x Q, all | sd of log10, all | half width, all | median, not binding (n) | sd of log10, not binding | median, binding (n) |",
           "|---|---|---|---|---|---|---|---|"]
    nb_mask = (ins.x_geo < -0.15).to_numpy()
    for label, col in quantities:
        p = np.log10(ins.rho50 * ins[col]).to_numpy()
        Ra[col] = {"Q": q3(ins[col]), "log10_product_all": q3(p), "log10_product_not_binding": q3(p[nb_mask]),
                   "log10_product_binding": q3(p[~nb_mask]),
                   "spearman_of_Q_with_rho50": float(pd.Series(ins[col]).rank().corr(pd.Series(ins.rho50).rank()))}
        md.append("| %s | %.3g to %.3g | %.3g | %.2f | %.2f | %.3g (%d) | %.2f | %.3g (%d) |" % (
            label, ins[col].min(), ins[col].max(), 10 ** Ra[col]["log10_product_all"]["median"], Ra[col]["log10_product_all"]["sd"],
            Ra[col]["log10_product_all"]["half_width"], 10 ** Ra[col]["log10_product_not_binding"]["median"], nb_mask.sum(),
            Ra[col]["log10_product_not_binding"]["sd"], 10 ** Ra[col]["log10_product_binding"]["median"] if (~nb_mask).sum() else math.nan,
            (~nb_mask).sum()))
    md.append("")
    # neighbour level
    import combined as CB
    nt["lam_combined"] = np.maximum(nt["lam_geo"], (nt["A_shape"] / CB.C_E) ** 2)
    quant_n = [("distance rho", "rho"), ("own first-order shape excursion A_shape", "A_shape"),
               ("larger of the resonance level of rho_geo and (A_shape / %.3f)^2: the ray-by-ray combined radius" % CB.C_E, "lam_combined"),
               ("own first-order libration of theta A_theta", "A_theta"), ("stored linear excursion of label v2", "lin_excursion_2000"),
               ("resonance level of rho_geo (order <= 4, fractions)", "lam_geo"), ("resonance level, order <= 4, no fraction", "lam_first4"),
               ("resonance level, order <= 12", "lam_geo_cap12"), ("resonance level, lines in the slow angle", "lam_geo_slow"),
               ("amplitude of mode 1 |z_1|", "z1_abs"), ("amplitude of mode 2 |z_2|", "z2_abs")]
    per_orbit = []
    near_rows = []
    for r in ins.itertuples():
        g = nt[(nt.orbit == r.id) & (np.abs(np.log10(nt.rho / r.rho50)) <= NEAR)]
        lost = (g.label_2000 != "regular_near").to_numpy()
        if lost.sum() < 3 or (~lost).sum() < 3:
            continue
        o = {"id": r.id, "n": len(g), "n_lost": int(lost.sum())}
        for _, col in quant_n:
            o["auc_" + col] = auc(g[col], lost)
            o["thr_" + col] = threshold(g[col].to_numpy(), lost)
        per_orbit.append(o)
        near_rows.append(g.assign(lost=lost))
    po = pd.DataFrame(per_orbit)
    po.to_csv(OUT / "neighbour_level_by_orbit.csv", index=False)
    allnear = pd.concat(near_rows)
    rng = np.random.default_rng([D.SEED, 9])
    Ra["neighbour_level"] = {"n_orbits": int(len(po)), "n_neighbours": int(len(allnear))}
    md += ["Single neighbours inside one orbit, on the rungs within half a decade of that orbit's rho_50 (%d orbits with at least 3 lost and "
           "3 regular neighbours there, %d neighbours). AUC: area under the ROC curve for telling lost from regular; 'pooled': one threshold "
           "for all orbits; 'threshold': the balanced cut of each orbit, whose spread across orbits says whether one number serves every orbit." % (
               len(po), len(allnear)), "",
           "| score of the neighbour | AUC inside an orbit, median | 16 % | 84 % | AUC pooled over orbits | sd across orbits of log10 threshold | median threshold |",
           "|---|---|---|---|---|---|---|"]
    for label, col in quant_n:
        v = po["auc_" + col]
        thr = np.log10(po["thr_" + col].clip(lower=1e-300))
        Ra["neighbour_level"][col] = {"auc_within": q3(v), "auc_pooled": auc(allnear[col], allnear.lost), "log10_threshold": q3(thr)}
        md.append("| %s | %.3f | %.3f | %.3f | %.3f | %.2f | %.3g |" % (label, v.median(), v.quantile(0.16), v.quantile(0.84),
                                                                     Ra["neighbour_level"][col]["auc_pooled"], thr.std(ddof=1), 10 ** thr.median()))
    d_auc = (po["auc_A_shape"] - po["auc_lam_geo"]).to_numpy()
    boot = [np.mean(rng.choice(d_auc, len(d_auc))) for _ in range(2000)]
    Ra["neighbour_level"]["auc_A_shape_minus_lam_geo"] = {"mean": float(d_auc.mean()), "ci95": [float(np.percentile(boot, 2.5)), float(np.percentile(boot, 97.5))],
                                                          "n_orbits_excursion_higher": int((d_auc > 0).sum()), "n_orbits_resonance_higher": int((d_auc < 0).sum())}
    md += ["", "AUC of the neighbour's own excursion minus AUC of its resonance level, inside an orbit: mean %+.4f, 95 %% interval of the mean over "
           "orbits [%+.4f, %+.4f]; excursion higher in %d orbits, resonance level higher in %d." % (
               d_auc.mean(), np.percentile(boot, 2.5), np.percentile(boot, 97.5), (d_auc > 0).sum(), (d_auc < 0).sum()), ""]
    R["a"] = Ra

    # ---------------- b: line lists ----------------
    Rb = {}
    md += ["## b. Resonance lines of higher order, with no excursion term", "",
           "rho_geo with other line lists (fractions 0.25, 0.25, 0.5, 1 for orders 1 to 4 as registered; lines of order 5 and above "
           "enter at their centre, f = 1, or half way, f = 0.5).", "",
           "| line list | orbits scored | median x | 16 % | 84 % | half width | sd | near pairs right | rank correlation | generous by more than a factor 3 | strict by more than a factor 3 |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]
    lists = [("order <= 4 (rho_geo)", "geo")] + [("order <= %d" % c, "cap%d" % c) for c in range(5, 13)] + \
            [("order <= %d, f = 0.5 above order 4" % c, "cap%d_f0p5" % c) for c in (5, 6, 8, 12)] + \
            [("order <= 4 plus k2 omega_2 = n up to k2 = %d" % c, "geo+lib%d" % c) for c in (5, 6, 8, 12)] + \
            [("order <= 4 plus lines of one angle alone up to %d" % c, "geo+pure%d" % c) for c in (6, 12)] + \
            [("lines in the slow angle (|k1| <= 12, |k2| <= 4, fraction by |k2|)", "slow_lines"),
             ("lines in the slow angle, no fraction", "slow_lines_f1")]
    for label, col in lists:
        s_ = S.stats(var[col].to_dict())
        Rb[col] = s_
        md.append("| %s | %d | %s | %s | %s | %s | %s | %d of %d (%.2f) | %s | %d | %d |" % (
            label, s_["n_scored"], fmt(s_), fmt(s_, "p16"), fmt(s_, "p84"), fmt(s_, "half_width", sign=False), fmt(s_, "sd", sign=False),
            s_["near_right"], s_["near_pairs"], s_["near_acc"], fmt(s_, "spearman_inside"), s_["n_generous_factor_3"], s_["n_strict_factor_3"]))
    md.append("")
    R["b"] = Rb

    # ---------------- c: horizon ----------------
    Rc = {}
    both = st[(st.code_1000 == 0) & (st.code_2000 == 0)]
    d12 = np.log10(both.rho50_2000 / both.rho50_1000)
    Rc["log10_rho50_2000_over_1000"] = {**q3(d12), "n_smaller_at_2000": int((d12 < 0).sum()), "n_equal": int((d12 == 0).sum()),
                                        "n_larger_at_2000": int((d12 > 0).sum()),
                                        "spearman_with_turns_of_slow_angle": float(pd.Series(d12.to_numpy()).rank().corr(pd.Series(both.turns_slow_angle.to_numpy()).rank()))}
    md += ["## c. Horizon", "",
           "rho_50 at 2,000 against 1,000 periods (%d orbits, same runs): log10 ratio median %+.3f, 16 %% %+.3f, 84 %% %+.3f, smallest %+.3f; "
           "smaller at 2,000 for %d orbits, equal for %d." % (len(d12), d12.median(), d12.quantile(0.16), d12.quantile(0.84), d12.min(),
                                                             (d12 < 0).sum(), (d12 == 0).sum()), ""]
    hz = OUT / "dev_horizon.json"
    if hz.exists():
        H = json.loads(hz.read_text())
        Rc["8000"] = {k: H[k] for k in ("log10_rho50_8000_over_2000", "n_orbits_with_smaller_radius_at_8000", "labels_at_2000_equal_to_the_2000_period_runs")}
        d48 = [o["log10_rho50_4000_over_2000"] for o in H["orbits"] if o["log10_rho50_4000_over_2000"] is not None]
        Rc["8000"]["log10_rho50_4000_over_2000"] = q3(d48)
        x_shift = []
        md += ["The same neighbours of 12 orbits followed for 8,000 periods (`dev_horizon.json`): log10(rho_50 at 8,000 / at 2,000) median %+.3f, "
               "from %+.3f to %+.3f (%d orbits with both radii inside the rungs run); smaller at 8,000 for %d." % (
                   H["log10_rho50_8000_over_2000"]["median"], H["log10_rho50_8000_over_2000"]["min"], H["log10_rho50_8000_over_2000"]["max"],
                   H["log10_rho50_8000_over_2000"]["n"], H["n_orbits_with_smaller_radius_at_8000"]), "",
               "| orbit | chosen by | turns of the slow angle in 2,000 periods | rho_50 at 1,000 | 2,000 | 4,000 | 8,000 | log10 (8,000 / 2,000) | x(rho_geo) at 2,000 |",
               "|---|---|---|---|---|---|---|---|---|"]
        xg = dict(zip(ins.id, ins.x_geo))
        for o in H["orbits"]:
            md.append("| %s | %s | %.0f | %.3g | %.3g | %.3g | %.3g | %s | %s |" % (
                o["id"], o["chosen_by"], o["turns_slow_angle_per_2000_periods"], o["rho50_1000_main_run"], o["rho50_2000"], o["rho50_4000"],
                o["rho50_8000"], "-" if o["log10_rho50_8000_over_2000"] is None else "%+.3f" % o["log10_rho50_8000_over_2000"],
                "%+.2f" % xg[o["id"]] if o["id"] in xg else "-"))
        md.append("")
    R["c"] = Rc

    # ---------------- d: validity of the normal form ----------------
    Rd = {}
    ins["eps2_at_rho50"], ins["eps3_at_rho50"] = ins.eps2_per_rho * ins.rho50, ins.eps3_per_rho2 * ins.rho50 ** 2
    ins["eps2_at_rho_geo"], ins["eps3_at_rho_geo"] = ins.eps2_per_rho * ins.rho_geo, ins.eps3_per_rho2 * ins.rho_geo ** 2
    for c in ("eps2_at_rho50", "eps3_at_rho50", "eps2_at_rho_geo", "eps3_at_rho_geo", "tau_err_rel", "tau_tol_diff", "tau_asym", "cond_V",
              "min_div_quadratic", "min_div_cubic"):
        Rd[c] = q3(ins[c])
    Rd["S3_over_S2"] = q3(ins.S3 / ins.S2)
    Rd["spearman_x_geo_with_log_eps2_at_rho_geo"] = float(ins.x_geo.rank().corr(ins.eps2_at_rho_geo.rank()))
    Rd["spearman_x_geo_with_log_eps3_at_rho_geo"] = float(ins.x_geo.rank().corr(ins.eps3_at_rho_geo.rank()))
    Rd["min_div_quadratic_k_counts"] = {str(k): int(v) for k, v in ins.min_div_quadratic_k.value_counts().items()}
    # the same sizes on the catalogue development sets (master table of experiment 104), for comparison
    mt = pd.read_parquet(D.ROOT / "results/104_dev_master/dev_orbits.parquet")
    pj = pd.read_csv(D.ROOT / "results/106_refine_judge/predictions.csv")[["set", "orbit_id", "rho_geo"]]
    mt = mt.merge(pj, on=["set", "orbit_id"], how="left")
    mt["eps2_at_rho_geo"] = mt.h2_max * np.sqrt(mt.kappa_exact) * mt.rho_geo
    mt["eps3_at_rho_geo"] = mt.h3_max * mt.kappa_exact * mt.rho_geo ** 2
    mt["eps2_at_rho50"] = mt.h2_max * np.sqrt(mt.kappa_exact) * mt.rho50_v2_final
    mt["eps3_at_rho50"] = mt.h3_max * mt.kappa_exact * mt.rho50_v2_final ** 2
    Rd["catalogue_sets"] = {}
    md += ["## d. Validity of the normal form", "",
           "Size of what the first-order normal form neglects at a distance rho: eps2 = h2_max sqrt(kappa_exact) rho (quadratic part of the "
           "normalising change of variables relative to the linear part) and eps3 = h3_max kappa_exact rho^2 (cubic part), with the mean "
           "squared mode amplitude kappa_exact rho^2. Values far above 1 mean that the series is used outside the range where its leading "
           "terms dominate. Catalogue sets from `results/104_dev_master/dev_orbits.parquet` (inside-ladder orbits).", "",
           "| set | orbits | eps2 at rho_geo, median (16 % to 84 %) | eps3 at rho_geo, median (16 % to 84 %) | eps2 at measured rho_50, median | eps3 at measured rho_50, median |",
           "|---|---|---|---|---|---|"]

    def eps_row(name, d):
        q = {c: q3(d[c]) for c in ("eps2_at_rho_geo", "eps3_at_rho_geo", "eps2_at_rho50", "eps3_at_rho50")}
        Rd["catalogue_sets"][name] = q
        return "| %s | %d | %.3g (%.3g to %.3g) | %.3g (%.3g to %.3g) | %.3g | %.3g |" % (
            name, len(d), q["eps2_at_rho_geo"]["median"], q["eps2_at_rho_geo"]["p16"], q["eps2_at_rho_geo"]["p84"], q["eps3_at_rho_geo"]["median"],
            q["eps3_at_rho_geo"]["p16"], q["eps3_at_rho_geo"]["p84"], q["eps2_at_rho50"]["median"], q["eps3_at_rho50"]["median"])

    md.append(eps_row("Lagrange development (this experiment)", ins))
    for name in ("opened", "R4", "pilot2", "R3", "R2b"):
        d = mt[(mt.set == name) & (mt.rho50_code_v2_final == 0)]
        if name == "R2b":
            d = d[d.turns_slow_angle >= 20]
            name = "R2b, at least 20 turns"
        md.append(eps_row(name, d))
    md += ["", "Error estimate of the twist matrix (largest of: difference between two integrator tolerances, asymmetry, real part that should "
           "vanish; relative to the largest entry): median %.1e, largest %.1e. Smallest divisor met at degree 2: median %.3f (resonance vector "
           "counts %s). Rank correlation of x(rho_geo) with eps2 at rho_geo: %+.2f; with eps3 at rho_geo: %+.2f." % (
               Rd["tau_err_rel"]["median"], Rd["tau_err_rel"]["max"], Rd["min_div_quadratic"]["median"], Rd["min_div_quadratic_k_counts"],
               Rd["spearman_x_geo_with_log_eps2_at_rho_geo"], Rd["spearman_x_geo_with_log_eps3_at_rho_geo"]), ""]
    R["d"] = Rd

    # ---------------- e: the family ----------------
    Re = {}
    ins["log10_m3"], ins["log10_q"], ins["log10_turns"] = np.log10(ins.m3), np.log10(ins.q), np.log10(ins.turns_slow_angle)
    ins["m23"] = ins.m2 + ins.m3
    md += ["## e. The family", "", "Rank correlation over the %d orbits with rho_50 inside the ladder." % len(ins), "",
           "| quantity | with x(rho_geo) | with x(rho_S2) | with log10 rho_50 | with log10(rho_50 x E_lin) |", "|---|---|---|---|---|"]
    ins["x_S2"] = np.log10(ins.rho50 / ins.rho_S2)
    ins["lp"] = np.log10(ins.rho50 * ins.E_lin)
    ins["lr"] = np.log10(ins.rho50)
    for label, col in (("beta", "beta"), ("q = m3 / m2", "q"), ("eccentricity e", "e"), ("smallest mass m3", "m3"), ("m2 + m3", "m23"),
                       ("turns of the slow angle in 2,000 periods", "turns_slow_angle"), ("omega_2", "omega_2"), ("ell", "ell"),
                       ("E_lin", "E_lin"), ("L of experiment 101", "L"), ("kappa_exact", "kappa_exact"), ("level shift (n/a)", None)):
        if col is None:
            continue
        Re[col] = {t: float(ins[col].rank().corr(ins[c].rank())) for t, c in (("x_geo", "x_geo"), ("x_S2", "x_S2"), ("log10_rho50", "lr"), ("log10_product_E", "lp"))}
        md.append("| %s | %+.2f | %+.2f | %+.2f | %+.2f |" % (label, Re[col]["x_geo"], Re[col]["x_S2"], Re[col]["log10_rho50"], Re[col]["log10_product_E"]))
    # least squares of x_geo on (beta, e, log10 q)
    Xd = np.column_stack([np.ones(len(ins)), ins.beta, ins.e, ins.log10_q])
    coef, *_ = np.linalg.lstsq(Xd, ins.x_geo.to_numpy(), rcond=None)
    resid = ins.x_geo.to_numpy() - Xd @ coef
    Re["least_squares_x_geo_on_1_beta_e_log10q"] = {"coef": coef.tolist(), "sd_residual": float(resid.std(ddof=4)), "sd_x_geo": float(ins.x_geo.std(ddof=1))}
    main_w = ins[ins.sigma_2 == -1]
    second = ins[ins.sigma_2 == 1]
    Re["windows"] = {"main_window_n": int(len(main_w)), "main_window_x_geo": q3(main_w.x_geo), "second_window_n": int(len(second)),
                     "second_window_x_geo": q3(second.x_geo)}
    md += ["", "Least squares of x(rho_geo) on (1, beta, e, log10 q): coefficients %s; residual sd %.2f against %.2f before. "
           "Main linearly stable window (Krein signs -1, -1): %d orbits, median x(rho_geo) %s; second window (signs -1, +1): %d orbits, median %s." % (
               np.round(coef, 2).tolist(), resid.std(ddof=4), ins.x_geo.std(ddof=1), len(main_w), fmt(q3(main_w.x_geo)), len(second),
               fmt(q3(second.x_geo))), ""]
    R["e"] = Re

    # ---------------- f: how the lost neighbours end ----------------
    Rf = {}
    g = nt[nt.orbit.isin(st.id) & (nt.rho_index <= 12)]
    lost = g[g.label_2000 != "regular_near"]
    Rf["all_rungs_up_to_0p1"] = {"neighbours": int(len(g)), "lost": int(len(lost)), "by_label": {k: int(v) for k, v in lost.label_2000.value_counts().items()},
                                 "close_by_pair": {k: int(v) for k, v in lost[lost.status == "close"].close_pair.value_counts().items()},
                                 "regular_not_near": int((g.label_2000 == "regular_not_near").sum())}
    nr = allnear[allnear.lost]
    Rf["near_rungs"] = {"lost": int(len(nr)), "by_label": {k: int(v) for k, v in nr.label_2000.value_counts().items()},
                        "close_by_pair": {k: int(v) for k, v in nr[nr.status == "close"].close_pair.value_counts().items()},
                        "t_end_of_close_or_escape_periods": q3(nr[nr.status != "completed"].t_end)}
    md += ["## f. How the lost neighbours end", "",
           "All rungs up to 0.1 of the linearly stable orbits: %d neighbours, %d not regular-and-near: %s. Close approaches by pair: %s. "
           "'Regular but not near': %d." % (len(g), len(lost), Rf["all_rungs_up_to_0p1"]["by_label"], Rf["all_rungs_up_to_0p1"]["close_by_pair"],
                                         Rf["all_rungs_up_to_0p1"]["regular_not_near"]), "",
           "On the rungs within half a decade of rho_50: %d lost: %s; close approaches by pair: %s; end of the run (close approach or escape): "
           "median %.0f periods (16 %% %.0f, 84 %% %.0f)." % (len(nr), Rf["near_rungs"]["by_label"], Rf["near_rungs"]["close_by_pair"],
                                                           Rf["near_rungs"]["t_end_of_close_or_escape_periods"].get("median", math.nan),
                                                           Rf["near_rungs"]["t_end_of_close_or_escape_periods"].get("p16", math.nan),
                                                           Rf["near_rungs"]["t_end_of_close_or_escape_periods"].get("p84", math.nan)), ""]
    R["f"] = Rf
    # ---------------- f2: fates from the re-integrated trajectories ----------------
    ff = OUT / "dev_fates.jsonl"
    if ff.exists():
        ft = pd.DataFrame([r for r in D.read_jsonl(ff) if "theta_min" in r])
        ft["neighbour_id"] = ft.id.str.replace("|fate", "", regex=False)
        ft = ft.merge(nt[["neighbour_id", "label_2000", "close_pair_index", "A_theta", "A_shape"]], on="neighbour_id", how="left")
        reg = ft[ft.label_2000 == "regular_near"]
        lostf = ft[ft.label_2000 != "regular_near"].copy()
        h = lostf.t_first_theta_above_180.notna()
        passed = lostf.t_first_theta_outside_0_360.notna()

        def cls(r):
            if r.label_2000 == "chaotic":
                return "reached 2,000 periods, chaotic by MEGNO" + (", after a passage of theta through 180 degrees" if r.t_first_theta_above_180 == r.t_first_theta_above_180 else ", theta always below 180 degrees")
            first180 = r.t_first_theta_above_180 == r.t_first_theta_above_180
            end = {"close": "close approach", "escape": "escape"}.get(r.status, r.status)
            pair = {2.0: " of the two smaller bodies", 1.0: " of the largest and the smallest body", 0.0: " of the largest and the middle body"}.get(r.close_pair_index, "")
            return ("theta passed 180 degrees (exchange to the other triangular side), then " if first180 else "theta never passed 180 degrees; ") + end + pair

        lostf["class"] = [cls(r) for r in lostf.itertuples()]
        Rf2 = {"n_reintegrated": int(len(ft)), "n_regular_near": int(len(reg)), "n_lost": int(len(lostf)),
               "lost_by_class": {k: int(v) for k, v in lostf["class"].value_counts().items()},
               "regular_theta_min": q3(reg.theta_min), "regular_theta_max": q3(reg.theta_max),
               "regular_n_theta_above_180": int((reg.theta_max > 180).sum()), "regular_n_theta_below_30": int((reg.theta_min < 30).sum()),
               "regular_largest_swing_deg": q3(np.maximum(reg.theta_max - 60, 60 - reg.theta_min)),
               "regular_e_max_of_smaller_bodies": q3(np.maximum(reg.e2_max, reg.e3_max)),
               "lost_first50_swing_deg": q3(np.maximum(lostf.theta_max_first50 - 60, 60 - lostf.theta_min_first50)),
               "regular_first50_swing_deg": q3(np.maximum(reg.theta_max_first50 - 60, 60 - reg.theta_min_first50)),
               "lost_time_of_first_passage_through_180_over_time_of_end": q3((lostf.t_first_theta_above_180 / lostf.t_end)[h]),
               "lost_e_max_first50": q3(np.maximum(lostf.e2_first50_max, lostf.e3_first50_max)),
               # actual swing of theta in the first 50 periods against the first-order value of the same neighbour
               "first50_swing_over_first_order_A_theta_regular": q3((np.maximum(reg.theta_max_first50 - 60, 60 - reg.theta_min_first50)) / np.degrees(reg.A_theta)),
               "whole_run_swing_over_first_order_A_theta_regular": q3((np.maximum(reg.theta_max - 60, 60 - reg.theta_min)) / np.degrees(reg.A_theta))}
        R["f"]["trajectories"] = Rf2
        md += ["Trajectories integrated again (`dev_fates.jsonl`; %d neighbours of the rungs within half a decade of rho_50). theta: angle at "
               "the largest body between the two smaller ones, 60 degrees on the orbit." % len(ft), "",
               "| how a lost neighbour ended | neighbours | share |", "|---|---|---|"]
        for k, v in lostf["class"].value_counts().items():
            md.append("| %s | %d | %.2f |" % (k, v, v / len(lostf)))
        md += ["", "Regular-and-near neighbours (%d): theta stayed between %.0f and %.0f degrees (extremes over all of them); largest swing away "
               "from 60 degrees: median %.1f, 84 %% point %.1f, largest %.1f; %d of them ever passed 180 degrees. Largest eccentricity of a smaller "
               "body about the largest: median %.2f, largest %.2f. Swing of theta over the whole run divided by the first-order value of the same "
               "neighbour: median %.2f (16 %% %.2f, 84 %% %.2f)." % (
                   len(reg), reg.theta_min.min(), reg.theta_max.max(), Rf2["regular_largest_swing_deg"]["median"], Rf2["regular_largest_swing_deg"]["p84"],
                   Rf2["regular_largest_swing_deg"]["max"], Rf2["regular_n_theta_above_180"], Rf2["regular_e_max_of_smaller_bodies"]["median"],
                   Rf2["regular_e_max_of_smaller_bodies"]["max"], Rf2["whole_run_swing_over_first_order_A_theta_regular"]["median"],
                   Rf2["whole_run_swing_over_first_order_A_theta_regular"]["p16"], Rf2["whole_run_swing_over_first_order_A_theta_regular"]["p84"]), ""]

    # ---------------- d2: the libration rhythm against amplitude ----------------
    fc = OUT / "dev_freq_curve.jsonl"
    if fc.exists():
        recs = D.read_jsonl(fc)
        rows = []
        for rec in recs:
            orow = st[st.id == rec["id"]]
            if not len(orow):
                continue
            orow = orow.iloc[0]
            for psi in sorted({x["psi"] for x in rec["rows"] if x["mode"] == 2}):
                ray = sorted([x for x in rec["rows"] if x["mode"] == 2 and x["psi"] == psi], key=lambda x: x["theta_lin_deg"])
                om2 = ray[0]["omega"][1]
                ok = [x for x in ray if x["alive"] and x.get("theta_min", -1) > 0 and x.get("theta_max", 999) < 180]
                n_ok = 0
                for x in ray:                     # the unbroken run of surviving tadpole motions from the smallest amplitude up
                    if x["alive"] and x.get("theta_min", -1) > 0 and x.get("theta_max", 999) < 180:
                        n_ok += 1
                    else:
                        break
                last = ray[n_ok - 1] if n_ok else None
                first_lost = ray[n_ok] if n_ok < len(ray) else None
                o = {"id": rec["id"], "psi": psi, "omega_2": om2, "n_surviving_from_below": n_ok,
                     "last_surviving_theta_lin_deg": last["theta_lin_deg"] if last else None,
                     "first_lost_theta_lin_deg": first_lost["theta_lin_deg"] if first_lost else None,
                     "last_surviving_rho": last["rho"] if last else None}
                # first-order twist against the measured shift, at small amplitude (first-order shift at least 2e-5, amplitude at most 6 degrees)
                rat = []
                for x in ray[:n_ok]:
                    nu = x.get("nu_mode_first_half")
                    sh1 = x["nu_first_order"] - om2
                    if nu is not None and x["theta_lin_deg"] <= 6.0 and abs(sh1) >= 2e-5:
                        rat.append((nu - om2) / sh1)
                o["measured_over_first_order_shift_small_amplitude"] = float(np.median(rat)) if rat else None
                # amplitude at which the measured rhythm leaves the first-order one by more than the first-order shift itself
                dev = None
                for x in ray[:n_ok]:
                    nu = x.get("nu_mode_first_half")
                    sh1 = x["nu_first_order"] - om2
                    if nu is not None and abs(nu - x["nu_first_order"]) > max(abs(sh1), 2e-4):
                        dev = x["theta_lin_deg"]
                        break
                o["theta_lin_deg_where_measured_leaves_first_order"] = dev
                if last is not None and last.get("nu_mode_first_half") is not None:
                    nu = last["nu_mode_first_half"]
                    o["nu_measured_at_last_surviving"], o["nu_first_order_at_last_surviving"] = nu, last["nu_first_order"]
                    o["theta_swing_at_last_surviving_deg"] = max(last["theta_max"] - 60, 60 - last["theta_min"])
                    o["relative_drop_of_rhythm_at_last_surviving"] = (om2 - nu) / om2
                    best = min(((abs(k * nu - round(k * nu)), k, int(round(k * nu))) for k in range(1, 13)), key=lambda t: (t[0] > 1.5e-3, t[1] if t[0] <= 1.5e-3 else t[0]))
                    o["lock_k"], o["lock_n"], o["lock_distance"] = (best[1], best[2], best[0]) if best[0] <= 1.5e-3 else (None, None, best[0])
                    # a plateau: measured rhythm within 1e-3 of n / k over the last surviving steps while the first-order one moved on
                    plateau = [x for x in ray[:n_ok] if x.get("nu_mode_first_half") is not None and o["lock_k"]
                               and abs(o["lock_k"] * x["nu_mode_first_half"] - o["lock_n"]) <= 1.5e-3]
                    o["n_ladder_steps_on_the_lock"] = len(plateau)
                # beyond the first loss: surviving tadpole-type motions (islands) and their whole-number locks
                beyond = [x for x in ray[n_ok + 1:] if x["alive"] and x.get("theta_min", -1) > 0 and x.get("theta_max", 999) < 180
                          and x.get("nu_mode_first_half") is not None]
                o["n_surviving_beyond_first_loss"] = len(beyond)
                ks = []
                for x in beyond:
                    nu = x["nu_mode_first_half"]
                    hit = [(k, abs(k * nu - round(k * nu))) for k in range(1, 13) if abs(k * nu - round(k * nu)) <= 1.5e-3]
                    if hit:
                        ks.append(hit[0][0])
                o["n_beyond_on_a_lock"] = len(ks)
                o["beyond_lock_k"] = ",".join(str(k) for k in sorted(set(ks)))
                rows.append(o)
        fq = pd.DataFrame(rows)
        fq.to_csv(OUT / "freq_curve_summary.csv", index=False)
        per = fq.groupby("id").agg(last_min=("last_surviving_theta_lin_deg", "min"), last_max=("last_surviving_theta_lin_deg", "max"),
                                   ratio=("measured_over_first_order_shift_small_amplitude", "median")).reset_index()
        thr = dict(zip(po.id, np.degrees(po["thr_A_theta"])))
        per["neighbour_threshold_deg"] = per.id.map(thr)
        fql = fq[fq.lock_k.notna() & (fq.n_ladder_steps_on_the_lock >= 2)]
        Rq = {"n_orbits": int(per.id.nunique()), "n_rays": int(len(fq)),
              "measured_over_first_order_shift_small_amplitude": q3(fq.measured_over_first_order_shift_small_amplitude.dropna()),
              "last_surviving_theta_lin_deg": q3(fq.last_surviving_theta_lin_deg.dropna()),
              "theta_swing_at_last_surviving_deg": q3(fq.theta_swing_at_last_surviving_deg.dropna()),
              "relative_drop_of_rhythm_at_last_surviving": q3(fq.relative_drop_of_rhythm_at_last_surviving.dropna()),
              "theta_lin_deg_where_measured_leaves_first_order": q3(fq.theta_lin_deg_where_measured_leaves_first_order.dropna()),
              "n_rays_never_leaving_first_order_before_loss": int(fq.theta_lin_deg_where_measured_leaves_first_order.isna().sum()),
              "rays_locked_at_last_surviving_with_plateau": int(len(fql)), "lock_k_counts": {str(int(k)): int(v) for k, v in fql.lock_k.value_counts().sort_index().items()},
              "orbits_with_a_locked_ray": int(fql.id.nunique()),
              "rays_with_surviving_motions_beyond_the_first_loss": int((fq.n_surviving_beyond_first_loss > 0).sum()),
              "orbits_with_surviving_motions_beyond_the_first_loss": int(fq[fq.n_surviving_beyond_first_loss > 0].id.nunique()),
              "surviving_motions_beyond_the_first_loss": int(fq.n_surviving_beyond_first_loss.sum()),
              "of_these_on_a_lock": int(fq.n_beyond_on_a_lock.sum()),
              "beyond_lock_k_by_orbit": {r.id: r.beyond_lock_k for r in fq[fq.n_beyond_on_a_lock > 0].itertuples()},
              "spearman_last_surviving_with_neighbour_threshold": float(per.last_max.rank().corr(per.neighbour_threshold_deg.rank()))}
        R["d"]["libration_rhythm"] = Rq
        md += ["### The libration rhythm measured against amplitude (`dev_freq_curve.jsonl`, `freq_curve_summary.csv`)", "",
               "Motions started along mode 2 alone (the libration of the two smaller bodies), 28 first-order amplitudes of theta from 1 to 75 "
               "degrees, two mode phases, 1,000 periods; %d orbits, %d rays." % (Rq["n_orbits"], Rq["n_rays"]), "",
               "- Small amplitude (up to 6 degrees): measured shift of the libration rhythm divided by the first-order shift tau_22 I_2: "
               "median %.2f (16 %% %.2f, 84 %% %.2f; %d rays)." % (
                   Rq["measured_over_first_order_shift_small_amplitude"].get("median", math.nan), Rq["measured_over_first_order_shift_small_amplitude"].get("p16", math.nan),
                   Rq["measured_over_first_order_shift_small_amplitude"].get("p84", math.nan), Rq["measured_over_first_order_shift_small_amplitude"]["n"]),
               "- Largest first-order amplitude of the unbroken run of surviving tadpole-type motions: median %.0f degrees (16 %% %.0f, 84 %% %.0f); "
               "actual swing of theta there: median %.0f degrees; the rhythm has then dropped by a relative %.3f (median; 84 %% point %.3f)." % (
                   Rq["last_surviving_theta_lin_deg"]["median"], Rq["last_surviving_theta_lin_deg"]["p16"], Rq["last_surviving_theta_lin_deg"]["p84"],
                   Rq["theta_swing_at_last_surviving_deg"]["median"], Rq["relative_drop_of_rhythm_at_last_surviving"]["median"],
                   Rq["relative_drop_of_rhythm_at_last_surviving"]["p84"]),
               "- Whole-number locks k nu = n of the measured rhythm (|k nu - n| <= 0.0015, k <= 12). Inside the unbroken run, on its last two "
               "ladder steps: %d of %d rays. Beyond the first loss: %d surviving tadpole-type motions on %d rays of %d orbits, %d of them on "
               "a lock (k by orbit: %s). The ladder is coarse (28 amplitudes, two phases), so this counts islands that are wide; it does not "
               "exclude narrow ones." % (Rq["rays_locked_at_last_surviving_with_plateau"], Rq["n_rays"], Rq["surviving_motions_beyond_the_first_loss"],
                                         Rq["rays_with_surviving_motions_beyond_the_first_loss"], Rq["orbits_with_surviving_motions_beyond_the_first_loss"],
                                         Rq["of_these_on_a_lock"], Rq["beyond_lock_k_by_orbit"]),
               "- Rank correlation over orbits of that largest amplitude with the neighbour-level threshold of A_theta: %+.2f." % Rq["spearman_last_surviving_with_neighbour_threshold"], ""]
    D.write_json(OUT / "diagnosis.json", R)
    (OUT / "diagnosis.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
