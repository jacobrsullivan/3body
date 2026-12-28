"""EXPLORATORY (post hoc, on the test data of opening 1). Question 1: the linearly stable orbits
with Y = 0, and yes/no rules built from the graded scores.

Everything here was chosen after the outcomes were seen. The rule scores are hypotheses for a
future test on fresh orbits; they are not results of the campaign and change no verdict.

Conversion between the scores' action units and the O3 norm (exact statement in the README):
    rho_S = sqrt( S * T|H| / (2 pi kappa_tot) ),
kappa_tot = mean over the frozen isotropic draw of (|z_1|^2 + |z_2|^2) / rho^2 (conversion.jsonl).

Writes results/084_opening1_diagnosis/q1_*.{json,md,csv}.
"""
import collections
import csv
import json
import math

import numpy as np
from scipy import stats
from sklearn.model_selection import RepeatedStratifiedKFold

import diag_lib as dl
from d03_unstable_regular import family
from rfi import normal_form as nf
from scipy.spatial import cKDTree

RHO_Y = 1e-4
LABELS = ("primary", "departure_30", "departure_100", "departure_off")


def rho_of(o, s, kappa="kappa_tot"):
    return math.sqrt(s * o["action_unit"] / (2 * math.pi * o["kappa"][kappa]))


def bal_acc(y, p, w=None):
    y, p = np.asarray(y), np.asarray(p)
    w = np.ones(len(y)) if w is None else np.asarray(w, float)
    out = []
    for c in (1, 0):
        m = y == c
        if w[m].sum() == 0:
            return float("nan")
        out.append(w[m & (p == c)].sum() / w[m].sum())
    return float(np.mean(out))


def cp_lower(k, n, conf=0.95):
    return 0.0 if k == 0 else float(stats.beta.ppf(1 - conf, k, n - k + 1))


def best_threshold(x, y):
    """Threshold t on x (predict 1 when x > t) with the largest balanced accuracy on (x, y);
    ties: the middle one."""
    xs = np.unique(x)
    cands = np.concatenate([[xs[0] - 1.0], (xs[:-1] + xs[1:]) / 2.0, [xs[-1] + 1.0]])
    ba = np.array([bal_acc(y, (x > t).astype(int)) for t in cands])
    best = np.nonzero(ba >= ba.max() - 1e-12)[0]
    return float(cands[best[len(best) // 2]])


def best_two(x1, x2, y):
    """Thresholds (t1, t2) for the rule x1 > t1 and x2 < t2, grid search on training data."""
    c1 = np.quantile(x1, np.linspace(0, 1, 25))
    c2 = np.quantile(x2, np.linspace(0, 1, 25))
    best, arg = -1.0, (c1[0], c2[-1])
    for a in c1:
        for b in c2:
            v = bal_acc(y, ((x1 > a) & (x2 < b)).astype(int))
            if v > best + 1e-12:
                best, arg = v, (a, b)
    return arg


def main():
    T = dl.load_table()
    lin = {r["id"]: r for r in json.loads((dl.OUT / "linear_departure.json").read_text())["orbits"]}
    conv = {r["id"]: r for r in dl.read_jsonl(dl.RUN / "conversion.jsonl")}
    N = dl.load_neigh()
    amp = N["excursion"] / N["excursion_first"]
    st = [o for o in T if o["verdict"] == "stable"]
    cfg = dl.cfg()
    ladder = np.array(cfg["o3"]["rho_ladder"])
    for o in st:
        sc = o["scores"]
        o["rho_S2"], o["rho_S3"], o["rho_S4"] = (rho_of(o, sc[k]) for k in ("S2_twist_reach", "S3_nf_radius", "S4_combined"))
        jm = o["s2_detail"]["mode"]
        o["rho_S2_mode"] = rho_of(o, sc["S2_twist_reach"], f"kappa_{jm + 1}")
        o["lin_dep"] = lin[o["id"]]["fresh"]["share_above_10"]
        o["lin_dep_30"] = lin[o["id"]]["fresh"]["share_above_30"]
        o["lin_amp_median"] = lin[o["id"]]["fresh"]["amp_lin_2000_quantiles_5_25_50_75_95"][2]
        m = (N["orbit"] == o["index"]) & (N["rho_index"] <= 1) & (N["label_departure_off"] == 0)
        o["meas_dep_small_rho"] = float((amp[m] > 10).mean()) if m.sum() >= 16 else None
        o["meas_dep_n"] = int(m.sum())
        # share of the isotropic draw whose first-order scale-free action at rho = 1e-4 is below S
        a = np.array(conv[o["id"]]["rows"])
        act = 2 * math.pi * (a[:, 3] + a[:, 4]) / ladder[a[:, 0].astype(int)] ** 2 * RHO_Y ** 2 / o["action_unit"]
        o["share_below_S4"] = float((act < sc["S4_combined"]).mean())
        o["share_below_S2"] = float((act < sc["S2_twist_reach"]).mean())
        res = nf.resonances(o["omega"], 8)
        o["res_nearest3"] = [{"k": r["k"] + [r["k0"]], "order": r["order"], "dist": r["dist"],
                              "kind": nf.resonance_kind(r["k"], o["sigma"])} for r in res[:3]]
        low = [r for r in res if r["order"] <= 4][0]
        o["res_nearest_le4"] = {"k": low["k"] + [low["k0"]], "order": low["order"], "dist": low["dist"],
                                "kind": nf.resonance_kind(low["k"], o["sigma"])}
        o["S3_limited_by"] = "cubic h3" if 1.0 / o["h3_max"] < 1.0 / o["h2_max"] ** 2 else "quadratic h2^2"

    # ---------------------------------------------------------------- A. characterisation
    def res_txt(r):
        return f"{tuple(r['k'][:2])}={r['k'][2]} o{r['order']} {r['kind'][:3]} d={dl.fmt(r['dist'], 2)}"
    cols = ["orbit", "m1", "m2", "stratum", "margin", "margin_rho", "omega1", "omega2", "sigma", "nearest_res_1",
            "nearest_res_2", "nearest_res_3", "nearest_res_order_le4", "tau_hat_11", "tau_hat_12", "tau_hat_22",
            "det_tau_hat", "det_tau", "cond_V", "S2", "S2_resonance", "S2_mode", "S3", "S3_limited_by", "S4", "kappa_tot",
            "T|H|", "rho_S2", "rho_S3", "rho_S4", "rho50_primary", "rho50_code_primary", "rho50_departure_off",
            "rho50_code_departure_off", "Y_primary", "Y_departure_30", "Y_departure_100", "Y_departure_off",
            "lin_departure_share_pred", "departed_share_measured_rho<=3e-5", "share_primary", "share_departure_off",
            "counts_at_1e-4_primary"]
    rows = []
    for o in st:
        sd = o["s2_detail"]
        th = o["tau_hat"]
        cy = o["o3"]["primary"]["counts"][2]
        rows.append([o["short"], o["masses"][0], o["masses"][1], o["stratum"], o["margin"], o["margin_rho"],
                     o["omega"][0], o["omega"][1], "/".join("%+d" % s for s in o["sigma"]),
                     *[res_txt(r) for r in o["res_nearest3"]], res_txt(o["res_nearest_le4"]),
                     th[0][0], th[0][1], th[1][1], o["det_tau_hat"], o["det_tau"], o["cond_V"],
                     o["scores"]["S2_twist_reach"], f"{tuple(sd['k'])}={sd['k0']} o{sd['order']} d={dl.fmt(sd['dist'], 2)}",
                     sd["mode"] + 1, o["scores"]["S3_nf_radius"], o["S3_limited_by"], o["scores"]["S4_combined"],
                     o["kappa"]["kappa_tot"], o["action_unit"], o["rho_S2"], o["rho_S3"], o["rho_S4"],
                     o["o3"]["primary"]["rho50"], o["o3"]["primary"]["rho50_code"], o["o3"]["departure_off"]["rho50"],
                     o["o3"]["departure_off"]["rho50_code"], *[o["o3"][v]["Y"] for v in LABELS], o["lin_dep"],
                     o["meas_dep_small_rho"], " ".join("%.2f" % s for s in o["o3"]["primary"]["share"]),
                     " ".join("%.2f" % s for s in o["o3"]["departure_off"]["share"]),
                     "/".join(str(cy[k]) for k in ("regular", "departed", "chaotic", "escape", "close", "unreliable"))])
    with open(dl.OUT / "q1_linearly_stable_orbits.csv", "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(cols)
        w.writerows(rows)

    # ---------------------------------------------------------------- B. classes of failure
    def cls(o):
        """Why Y = 0 under the primary label (post-hoc reading, definitions in the README)."""
        r = o["rho_S4"] < RHO_Y
        l_ = o["lin_dep"] > 0.1
        return ("R+L" if (r and l_) else "R" if r else "L" if l_ else "neither")
    out = {"n_linearly_stable": len(st)}
    cls_tab = {}
    for s in ("st1", "st2", "st3", "st4", "all"):
        ss = [o for o in st if s in (o["stratum"], "all")]
        d = {"n": len(ss), "Y0_primary": sum(o["o3"]["primary"]["Y"] == 0 for o in ss),
             "Y0_departure_off": sum(o["o3"]["departure_off"]["Y"] == 0 for o in ss)}
        f = [o for o in ss if o["o3"]["primary"]["Y"] == 0]
        d["Y0_primary_but_Y1_departure_off"] = sum(o["o3"]["departure_off"]["Y"] == 1 for o in f)
        d["class_of_Y0_primary"] = dict(collections.Counter(cls(o) for o in f))
        d["class_of_Y1_primary"] = dict(collections.Counter(cls(o) for o in ss if o["o3"]["primary"]["Y"] == 1))
        g = [o for o in ss if o["o3"]["departure_off"]["Y"] == 0]
        d["Y0_departure_off_with_rho_S4_below_1e-4"] = sum(o["rho_S4"] < RHO_Y for o in g)
        d["Y0_departure_off_with_rho_S2_below_1e-4"] = sum(o["rho_S2"] < RHO_Y for o in g)
        d["Y1_departure_off_with_rho_S4_below_1e-4"] = sum(o["rho_S4"] < RHO_Y for o in ss if o["o3"]["departure_off"]["Y"] == 1)
        d["Y1_departure_off_with_rho_S2_below_1e-4"] = sum(o["rho_S2"] < RHO_Y for o in ss if o["o3"]["departure_off"]["Y"] == 1)
        # share of 'departed' labels at the Y rung that sit in the linear regime
        cls_tab[s] = d
    out["classes"] = cls_tab
    # linear departure against measured, orbit level
    pr = [(o["lin_dep"], o["meas_dep_small_rho"]) for o in st if o["meas_dep_small_rho"] is not None]
    a = np.array(pr)
    out["linear_departure_check"] = {
        "n_orbits": len(a), "pearson": float(np.corrcoef(a[:, 0], a[:, 1])[0, 1]),
        "spearman": float(stats.spearmanr(a[:, 0], a[:, 1]).statistic),
        "mean_abs_difference": float(np.abs(a[:, 0] - a[:, 1]).mean()), "max_abs_difference": float(np.abs(a[:, 0] - a[:, 1]).max()),
        "spearman_lin_dep_with_cond_V": float(stats.spearmanr([o["lin_dep"] for o in st], [o["cond_V"] for o in st]).statistic),
        "spearman_lin_dep_with_omega1": float(stats.spearmanr([o["lin_dep"] for o in st], [o["omega"][0] for o in st]).statistic),
        "spearman_lin_dep_with_margin": float(stats.spearmanr([o["lin_dep"] for o in st], [o["margin"] for o in st]).statistic)}
    # neighbour level, rung 0
    mm, ll = [], []
    for o in st:
        m = (N["orbit"] == o["index"]) & (N["rho_index"] == 0)
        order = np.argsort(N["k"][m])
        meas, lab = amp[m][order], N["label_departure_off"][m][order]
        ln = np.array(lin[o["id"]]["actual"]["amp_lin_2000"])
        ok = np.isfinite(meas) & (lab == 0)
        mm += list(meas[ok])
        ll += list(ln[ok])
    mm, ll = np.array(mm), np.array(ll)
    out["linear_departure_check"]["neighbour_level"] = {
        "n": len(mm), "pearson_log": float(np.corrcoef(np.log(mm), np.log(ll))[0, 1]),
        "median_ratio_measured_over_linear": float(np.median(mm / ll)),
        "ratio_quantiles_5_25_75_95": np.percentile(mm / ll, [5, 25, 75, 95]).tolist(),
        "agreement_on_amp_above_10": float(((mm > 10) == (ll > 10)).mean()),
        "share_measured_above_10": float((mm > 10).mean()), "share_linear_above_10": float((ll > 10).mean())}
    # 'departed' labels of the linearly stable orbits at the Y rung: bounded or drifting?
    ms = np.isin(N["orbit"], [o["index"] for o in st]) & (N["rho_index"] == 2) & (N["label_primary"] == 1)
    out["departed_at_Y_rung_linearly_stable"] = {
        "n": int(ms.sum()), "megno_median": float(np.nanmedian(N["megno"][ms])),
        "megno_quantiles_5_95": np.nanpercentile(N["megno"][ms], [5, 95]).tolist(),
        "share_megno_below_2.5": float((N["megno"][ms] < 2.5).mean()),
        "excursion_N2000_over_N1000_median": float(np.nanmedian(N["excursion"][ms] / N["excursion_1000"][ms])),
        "share_with_excursion_unchanged_after_N1000": float((N["excursion"][ms] / N["excursion_1000"][ms] < 1.01).mean()),
        "amplification_quantiles_5_50_95": np.nanpercentile(amp[ms], [5, 50, 95]).tolist()}

    # ---------------------------------------------------------------- B2. where they sit in the mass plane
    fam = family()
    tree_un = cKDTree(np.column_stack([fam["m1"], fam["m2"]])[fam["verdict"] != 1])
    for o in st:
        d, _ = tree_un.query([o["masses"][0], o["masses"][1]])
        o["grid_steps_to_nearest_not_stable"] = float(d / 0.001)
    mp_tab = {}
    for s in ("st1", "st2", "st3", "st4"):
        for v in ("primary", "departure_off"):
            for yv in (1, 0):
                g = [o for o in st if o["stratum"] == s and o["o3"][v]["Y"] == yv]
                if not g:
                    continue
                dd = np.array([o["grid_steps_to_nearest_not_stable"] for o in g])
                mp_tab[f"{s}, {v}, Y = {yv}"] = {
                    "n": len(g), "m1_min_max": [min(o["masses"][0] for o in g), max(o["masses"][0] for o in g)],
                    "m2_min_max": [min(o["masses"][1] for o in g), max(o["masses"][1] for o in g)],
                    "blocks": dict(collections.Counter(o["block"] for o in g)),
                    "grid_steps_to_nearest_linearly_unstable_or_undecided_orbit_median": float(np.median(dd)),
                    "the_same_quartiles": np.percentile(dd, [25, 75]).tolist(),
                    "within_2_grid_steps_of_the_boundary": int((dd <= 2.0).sum()),
                    "m1_below_0.9": int(sum(o["masses"][0] < 0.9 for o in g))}
    out["mass_plane"] = mp_tab
    out["mass_plane_spearman_boundary_distance_with_rho50"] = {
        v: float(stats.spearmanr([o["grid_steps_to_nearest_not_stable"] for o in st], [o["o3"][v]["rho50"] for o in st]).statistic)
        for v in ("primary", "departure_off")}

    # ---------------------------------------------------------------- C. rules
    ids_all = [o["id"] for o in T]
    w_all = np.array([o["weight"] for o in T])
    is_st = np.array([o["verdict"] == "stable" for o in T])
    by_id = {o["id"]: o for o in st}
    feats = {
        "S0 margin": np.log10([o["margin"] for o in st]),
        "S1": np.log10([o["scores"]["S1_resdist"] for o in st]),
        "S2": np.log10([o["scores"]["S2_twist_reach"] for o in st]),
        "S3": np.log10([o["scores"]["S3_nf_radius"] for o in st]),
        "S4": np.log10([o["scores"]["S4_combined"] for o in st]),
        "rho_S2": np.log10([o["rho_S2"] for o in st]),
        "rho_S4": np.log10([o["rho_S4"] for o in st]),
    }
    lin_dep = np.array([o["lin_dep"] for o in st])
    w_st = np.array([o["weight"] for o in st])
    strat = np.array([o["stratum"] for o in st])

    def evaluate(pred_st, y_st, y_all):
        """Metrics of a rule given its predictions on the 141 linearly stable orbits (linearly
        unstable orbits are predicted 0)."""
        pred_st = np.asarray(pred_st).astype(int)
        p_all = np.zeros(len(T), dtype=int)
        p_all[is_st] = pred_st
        tp = int(((pred_st == 1) & (y_st == 1)).sum())
        fp = int(((pred_st == 1) & (y_st == 0)).sum())
        fn = int(((pred_st == 0) & (y_st == 1)).sum())
        tn = int(((pred_st == 0) & (y_st == 0)).sum())
        m4 = strat == "st4"
        return {"TP": tp, "FP": fp, "FN": fn, "TN": tn, "accuracy_141": float((pred_st == y_st).mean()),
                "bal_acc_141": bal_acc(y_st, pred_st), "bal_acc_141_weighted": bal_acc(y_st, pred_st, w_st),
                "bal_acc_417": bal_acc(y_all, p_all), "bal_acc_417_weighted": bal_acc(y_all, p_all, w_all),
                "accuracy_417": float((p_all == y_all).mean()),
                "precision": tp / (tp + fp) if tp + fp else None,
                "precision_exact_lower_95": cp_lower(tp, tp + fp) if tp + fp else None,
                "recall": tp / (tp + fn) if tp + fn else None,
                "st4_predicted_1": int((pred_st[m4] == 1).sum()),
                "st4_predicted_1_with_Y1": int(((pred_st[m4] == 1) & (y_st[m4] == 1)).sum()),
                "unstable_Y1_missed": int(((~is_st) & (y_all == 1)).sum())}

    rules = {}
    for v in LABELS:
        y_st = np.array([o["o3"][v]["Y"] for o in st])
        y_all = np.array([o["o3"][v]["Y"] for o in T])
        rv = {"n_Y1_linearly_stable": int(y_st.sum()), "n_Y1_all": int(y_all.sum())}
        apriori = {
            "S_bin (frozen)": np.ones(len(st), int),
            "S_bin and margin > 1e-2 (the threshold of bar (i))": (feats["S0 margin"] > -2).astype(int),
            "S_bin and rho_S4 >= 1e-4": (feats["rho_S4"] >= -4).astype(int),
            "S_bin and rho_S2 >= 1e-4": (feats["rho_S2"] >= -4).astype(int),
            "S_bin and rho_S4 >= 1e-4 and linear departure share <= 0.1": ((feats["rho_S4"] >= -4) & (lin_dep <= 0.1)).astype(int),
            "S_bin and rho_S2 >= 1e-4 and linear departure share <= 0.1": ((feats["rho_S2"] >= -4) & (lin_dep <= 0.1)).astype(int),
            "S_bin and linear departure share <= 0.1 (no graded score)": (lin_dep <= 0.1).astype(int),
            "S_bin and share of the draw with action below S4 at 1e-4 >= 0.9": np.array([int(o["share_below_S4"] >= 0.9) for o in st]),
            "S_bin and (share with action below S4) x (1 - linear departure share) >= 0.9":
                np.array([int(o["share_below_S4"] * (1 - o["lin_dep"]) >= 0.9) for o in st]),
        }
        rv["no_fit"] = {k: evaluate(p, y_st, y_all) for k, p in apriori.items()}
        # cross-validated thresholds
        rskf = RepeatedStratifiedKFold(n_splits=5, n_repeats=20, random_state=dl.SEED)
        cvr = {}
        specs = [(k, "one") for k in feats] + [("rho_S4 & linear departure", "two"), ("rho_S2 & linear departure", "two"),
                                               ("linear departure alone", "dep")]
        for name, kind in specs:
            mets, thr_all = [], []
            preds = np.zeros((20, len(st)), int)
            for it, (tr, te) in enumerate(rskf.split(np.zeros(len(st)), y_st)):
                rep = it // 5
                if kind == "one":
                    t = best_threshold(feats[name][tr], y_st[tr])
                    preds[rep, te] = feats[name][te] > t
                    thr_all.append(t)
                elif kind == "dep":
                    t = best_threshold(-lin_dep[tr], y_st[tr])
                    preds[rep, te] = -lin_dep[te] > t
                    thr_all.append(-t)
                else:
                    x1 = feats[name.split(" ")[0]]
                    t1, t2 = best_two(x1[tr], lin_dep[tr], y_st[tr])
                    preds[rep, te] = (x1[te] > t1) & (lin_dep[te] < t2)
                    thr_all.append([t1, t2])
            mets = [evaluate(preds[r], y_st, y_all) for r in range(20)]
            agg = {}
            for key in ("accuracy_141", "bal_acc_141", "bal_acc_141_weighted", "bal_acc_417", "bal_acc_417_weighted",
                        "precision", "recall"):
                vals = np.array([m[key] for m in mets if m[key] is not None], float)
                agg[key] = {"mean": float(vals.mean()), "min": float(vals.min()), "max": float(vals.max())}
            ta = np.array(thr_all, float)
            agg["threshold_median"] = np.median(ta, axis=0).tolist() if ta.ndim > 1 else float(np.median(ta))
            agg["threshold_min_max"] = ([ta.min(axis=0).tolist(), ta.max(axis=0).tolist()] if ta.ndim > 1
                                        else [float(ta.min()), float(ta.max())])
            cvr["S_bin and " + name + (" > t" if kind == "one" else " (thresholds by CV)")] = agg
        rv["cross_validated"] = cvr
        rules[v] = rv
    out["rules"] = rules
    dl.write_json(dl.OUT / "q1_summary.json", out)

    # ---------------------------------------------------------------- markdown
    md = ["# Question 1 tables (EXPLORATORY, post hoc; written by d02_regular_failures.py)\n"]
    md.append("## Classes of the linearly stable orbits with Y = 0\n")
    md.append("R: rho_S4 < 1e-4 (graded score predicts a regular radius below the Y distance). L: predicted linear "
              "departure share > 0.1 (the linearised flow alone labels more than a tenth of the neighbours 'departed' at bound 10).\n")
    hdr = ["stratum", "orbits", "Y = 0 primary", "of these Y = 1 with the bound off", "class R only", "class L only",
           "R and L", "neither", "Y = 0 with the bound off", "of these rho_S4 < 1e-4", "of these rho_S2 < 1e-4",
           "Y = 1 (bound off) with rho_S4 < 1e-4"]
    rws = []
    for s, d in cls_tab.items():
        c = d["class_of_Y0_primary"]
        rws.append([s, d["n"], d["Y0_primary"], d["Y0_primary_but_Y1_departure_off"], c.get("R", 0), c.get("L", 0),
                    c.get("R+L", 0), c.get("neither", 0), d["Y0_departure_off"], d["Y0_departure_off_with_rho_S4_below_1e-4"],
                    d["Y0_departure_off_with_rho_S2_below_1e-4"], d["Y1_departure_off_with_rho_S4_below_1e-4"]])
    md.append(dl.md_table(hdr, rws))
    md.append("\n## The 30 orbits of the top stratum (margin above 1e-2) with Y = 0 under the primary label\n")
    hdr = ["orbit (m1_m2)", "margin", "margin_rho", "omega1, omega2 (turns)", "Krein", "nearest resonances to order 8",
           "tau_hat (11, 12, 22)", "det tau_hat", "S2 (resonance, mode)", "S3", "S4", "rho_S2", "rho_S4",
           "rho_50 primary", "rho_50 bound off", "lin. dep. share pred / meas", "Y bound off", "class"]
    rws = []
    for o in sorted([o for o in st if o["stratum"] == "st4" and o["o3"]["primary"]["Y"] == 0],
                    key=lambda o: (o["o3"]["departure_off"]["Y"], o["rho_S4"])):
        sd, th = o["s2_detail"], o["tau_hat"]
        c0 = "below ladder" if o["o3"]["primary"]["rho50_code"] == -1 else dl.fmt(o["o3"]["primary"]["rho50"], 2)
        rws.append([o["short"], dl.fmt(o["margin"], 2), dl.fmt(o["margin_rho"], 2), "%.4f, %.4f" % tuple(o["omega"]),
                    "/".join("%+d" % s for s in o["sigma"]), "; ".join(res_txt(r) for r in o["res_nearest3"]),
                    ", ".join(dl.fmt(x, 2) for x in (th[0][0], th[0][1], th[1][1])), dl.fmt(o["det_tau_hat"], 2),
                    f"{dl.fmt(o['scores']['S2_twist_reach'], 2)} ({tuple(sd['k'])}={sd['k0']}, mode {sd['mode'] + 1})",
                    dl.fmt(o["scores"]["S3_nf_radius"], 2), dl.fmt(o["scores"]["S4_combined"], 2), dl.fmt(o["rho_S2"], 2),
                    dl.fmt(o["rho_S4"], 2), c0, dl.fmt(o["o3"]["departure_off"]["rho50"], 2),
                    f"{o['lin_dep']:.2f} / " + ("-" if o["meas_dep_small_rho"] is None else f"{o['meas_dep_small_rho']:.2f}"),
                    o["o3"]["departure_off"]["Y"], cls(o)])
    md.append(dl.md_table(hdr, rws))
    md.append("\n## Share curves of those 30 orbits (rho = 1e-5 ... 1e-1; primary | departure bound off)\n")
    md.append(dl.md_table(["orbit", "primary", "bound off", "labels at 1e-4: regular/departed/chaotic/escape/close/unreliable"],
                          [[o["short"], " ".join("%.2f" % s for s in o["o3"]["primary"]["share"]),
                            " ".join("%.2f" % s for s in o["o3"]["departure_off"]["share"]),
                            "/".join(str(o["o3"]["primary"]["counts"][2][k]) for k in
                                     ("regular", "departed", "chaotic", "escape", "close", "unreliable"))]
                           for o in sorted([o for o in st if o["stratum"] == "st4" and o["o3"]["primary"]["Y"] == 0],
                                           key=lambda o: (o["o3"]["departure_off"]["Y"], o["rho_S4"]))]))
    md.append("\n## Where the linearly stable orbits sit in the mass plane, by Y\n")
    md.append(dl.md_table(["stratum, label, Y", "orbits", "m1 range", "m2 range", "blocks",
                           "grid steps (0.001) to the nearest orbit that is not linearly stable: median [quartiles]",
                           "within 2 grid steps of the boundary", "m1 below 0.9"],
                          [[k, d["n"], "%.3f to %.3f" % tuple(d["m1_min_max"]), "%.3f to %.3f" % tuple(d["m2_min_max"]),
                            ", ".join(f"{b}: {c}" for b, c in sorted(d["blocks"].items())),
                            "%.1f [%.1f, %.1f]" % (d["grid_steps_to_nearest_linearly_unstable_or_undecided_orbit_median"], *d["the_same_quartiles"]),
                            d["within_2_grid_steps_of_the_boundary"], d["m1_below_0.9"]] for k, d in mp_tab.items()]))
    md.append("\n## Yes/no rules (hypotheses for future tests; every number is post hoc)\n")
    for v in LABELS:
        rv = rules[v]
        md.append(f"\n### Label of Y: {v} (Y = 1 for {rv['n_Y1_linearly_stable']} of 141 linearly stable orbits, "
                  f"{rv['n_Y1_all']} of 417)\n")
        md.append("Rules with no fitted number (thresholds are the Y distance 1e-4, the Y level 0.9, the bound 10):\n")
        hdr = ["rule", "TP", "FP", "FN", "TN", "accuracy (141)", "bal. acc. (141)", "bal. acc. (417)",
               "bal. acc. (417, weighted to family)", "precision [exact 95 % lower]", "recall"]
        rws = []
        for k, m in rv["no_fit"].items():
            rws.append([k, m["TP"], m["FP"], m["FN"], m["TN"], f"{m['accuracy_141']:.3f}", f"{m['bal_acc_141']:.3f}",
                        f"{m['bal_acc_417']:.3f}", f"{m['bal_acc_417_weighted']:.3f}",
                        "-" if m["precision"] is None else f"{m['precision']:.3f} [{m['precision_exact_lower_95']:.3f}]",
                        "-" if m["recall"] is None else f"{m['recall']:.3f}"])
        md.append(dl.md_table(hdr, rws))
        md.append("\nThresholds chosen by cross-validation (5 folds over the 141 orbits, stratified by Y, 20 repeats, "
                  "seed 20261226; mean [min, max] over the repeats of the out-of-fold scores):\n")
        hdr = ["rule", "accuracy (141)", "bal. acc. (141)", "bal. acc. (417)", "bal. acc. (417, weighted)", "precision",
               "recall", "threshold: median [min, max] (log10 units for scores)"]
        rws = []
        for k, m in rv["cross_validated"].items():
            f3 = lambda d: f"{d['mean']:.3f} [{d['min']:.3f}, {d['max']:.3f}]"  # noqa: E731
            rws.append([k, f3(m["accuracy_141"]), f3(m["bal_acc_141"]), f3(m["bal_acc_417"]), f3(m["bal_acc_417_weighted"]),
                        f3(m["precision"]), f3(m["recall"]),
                        f"{np.round(m['threshold_median'], 2).tolist()} {np.round(m['threshold_min_max'], 2).tolist()}"])
        md.append(dl.md_table(hdr, rws))
    (dl.OUT / "q1_tables.md").write_text("\n".join(md))
    print(json.dumps(out["classes"], indent=1))
    print(json.dumps(out["linear_departure_check"], indent=1))
    print(json.dumps(out["departed_at_Y_rung_linearly_stable"], indent=1))
    print("\n".join(md[md.index("\n## Yes/no rules (hypotheses for future tests; every number is post hoc)\n"):]))


if __name__ == "__main__":
    main()
