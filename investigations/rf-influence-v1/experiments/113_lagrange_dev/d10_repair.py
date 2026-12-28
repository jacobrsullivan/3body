"""Experiment 113, step 10: candidate repairs, tuned on half of the Lagrange development orbits,
scored on the other half and on the pilot orbits, and applied UNCHANGED to the five catalogue
development sets.

DEVELOPMENT PHASE, exploratory. Every choice here is made with the development outcomes in view.

Split: the 48 linearly stable draws of this experiment, sorted by id and permuted with
numpy.random.default_rng([20261231, 2]); the first 24 are the tuning half, the other 24 the
scoring half. The 7 linearly stable pilot orbits of experiment 111 are a third group.

Forms (d_variants.py). R is one of rho_geo, rho_S2, rho_cov x 0.637; Q is an orbit-level
quantity of the linearised motion per unit displacement (E_lin: first-order shape excursion in
units of ell; D_lin: largest first-order relative change of a pair distance):
    orbit level    min(R, c / Q)
    ray by ray     (rho_geo only) each ray of the cloud stops at the smaller of its resonance
                   distance and c / (its own first-order excursion per unit rho)
A third quantity, (E_lin ell / r_max), the first-order change of a pair distance as a share of the
largest pair distance of the orbit, was added AFTER the first results on all six sets had been seen
(README.md); its fixed readings 0.13, 0.16, 0.2 were chosen with every set in view.
c is tuned on the tuning half so that the median of x = log10(measured rho_50 / predicted) is 0
there (bisection on c); the value with the most near pairs right on the tuning half is stored
beside it. Also scored: untuned readings of c, for rho_S2 and rho_cov x 0.637 the value of c
tuned for rho_geo ("common"), the line-list variants of d09_diagnose.py, and c / Q alone.

Catalogue sets: opened, R4, pilot2, R3 (merged ladder), R2b with at least 20 turns of the slower
angle; measured radii, share curves and scoring functions of experiment 106 (j_lib.Data,
set_stats); radii of results/106_refine_judge/predictions.csv; linear frames of
d08_catalogue_frames.py.

Run from the campaign folder (about 4 minutes):
    .env/bin/python -B experiments/113_lagrange_dev/d10_repair.py
Writes results/113_lagrange_dev/repair.json, repair.md, variants_catalogue.csv.
"""
from __future__ import annotations

import math
import sys

import d_lib as D
from d_lib import np

sys.path.insert(0, str(D.ROOT / "experiments" / "104_dev_master"))
import d_score as SC  # noqa: E402
import d_variants as V  # noqa: E402

C_GRID = np.round(10 ** np.arange(-0.7, 1.3001, 0.1), 6)
HULLS = {"E": "hull_shape", "D": "hull_rel_any"}
#: quantities of the limit: E_lin, D_lin and Er = E_lin x ell / r_max (first-order change of a pair distance as a
#: share of the largest pair distance of the orbit)
QS = ("E", "D", "Er")
QNAME = {"E": "E_lin", "D": "D_lin", "Er": "(E_lin ell / r_max)"}
#: untuned readings of c scored beside the tuned value
C_FIXED = {"E": (1.0, 2.0), "D": (1.0,), "Er": (0.13, 0.16, 0.2)}
CAT_SETS = ["opened", "R4", "pilot2", "R3", "R2b_t20"]


def frames_lagrange(ids):
    prep = D.all_prep()
    out = {}
    for i in ids:
        fr = V.load_frame(D.OUT / "linear_frames" / (i + ".npz"))
        fr["ell"], fr["r_max"] = prep[i]["orb"]["ell"], prep[i]["orb"]["r_max"]
        out[i] = fr
    return out


def wmedian_low(v, wt):
    """The value v such that rays with values <= v hold a weight of at least 1/2 (the rule of step 4
    of rho_geo, written for stopping distances instead of levels)."""
    order = np.argsort(v, kind="mergesort")
    cw = np.cumsum(wt[order])
    i = int(np.searchsorted(cw, 0.5 * cw[-1] * (1.0 - 1e-12), side="left"))
    return float(v[order][min(i, len(v) - 1)])


def ray_table(fr, keep_rays=True):
    """Per orbit: rho_geo, the radii with higher order caps, 1 / (median excursion per unit rho) for
    each functional and, when keep_rays, the stopping distances of every ray (resonance part and
    excursion part at c = 1) as float32 arrays, from which any c is a weighted median."""
    l4 = V.lines_cap(fr, 4)
    a, act, wt = V.cloud_actions(fr)
    lev, _ = V.res_level(fr, l4, act, V.FRAC4)
    o = {"geo": V.radius_of_level(lev, wt)}
    for cap in (5, 6, 8, 10, 12):
        o["cap%d" % cap] = V.radius_of_level(V.res_level(fr, V.lines_cap(fr, cap), act, V.FRAC4)[0], wt)
    with np.errstate(divide="ignore", invalid="ignore"):
        r_res = np.where(lev > 0, 1.0 / np.sqrt(np.where(lev > 0, lev, 1.0)), np.inf)
    rays = {"r_res": r_res, "wt": wt}
    for name, hull in HULLS.items():
        A = V.DL.amplitude(fr[hull], a)
        o["unit_" + name] = 1.0 / V.DL.half_weight_level(A, wt)
        rays["r_" + name] = 1.0 / A
    scale = float(fr["r_max"]) / float(fr["ell"])          # c / (E ell / r_max) = (c / E) x r_max / ell
    o["unit_Er"], rays["r_Er"] = o["unit_E"] * scale, rays["r_E"] * scale
    o["rays"] = rays if keep_rays else None
    o["ray_fn"] = None
    return o, rays


def ray_radius(rays, q, c):
    return wmedian_low(np.minimum(rays["r_res"], float(c) * rays["r_" + q]), rays["wt"])


def exc_tables(frames, keep_rays=True, c_values=()):
    """ray_table of every orbit. With keep_rays False the ray-by-ray radii are computed at once for
    the listed (functional, c) pairs and the rays are dropped (catalogue sets)."""
    out = {}
    for oid, fr in frames.items():
        o, rays = ray_table(fr, keep_rays)
        o["ray_at"] = {(q, float(c)): ray_radius(rays, q, c) for q, c in c_values}
        out[oid] = o
    return out


def tune_c(score_fn, lo=0.05, hi=50.0):
    """c with median x = 0: x falls as the predicted radius grows, and the radius grows with c."""
    f = lambda c: score_fn(c)  # noqa: E731
    a, b = lo, hi
    fa, fb = f(a), f(b)
    if not (fa > 0 > fb):
        return math.nan
    for _ in range(60):
        mid = math.sqrt(a * b)
        if f(mid) > 0:
            a = mid
        else:
            b = mid
    return math.sqrt(a * b)


def main():
    import pandas as pd
    print(D.BANNER, flush=True)
    ot = pd.read_csv(D.OUT / "dev_orbit_table.csv")
    sc = pd.read_csv(D.OUT / "dev_share_curves.csv")
    st = ot[ot.verdict == "stable"].reset_index(drop=True)
    S = SC.Set(st, sc[sc.horizon == 2000])
    dev_ids = sorted(st[st.set == "dev113"].id)
    perm = np.random.default_rng([D.SEED, 2]).permutation(len(dev_ids))
    tune_ids = {dev_ids[i] for i in perm[:len(dev_ids) // 2]}
    grp = {"tuning half": st.id.isin(tune_ids).to_numpy(), "scoring half": ((st.set == "dev113") & ~st.id.isin(tune_ids)).to_numpy(),
           "pilot of experiment 111": (st.set == "pilot111").to_numpy(), "all Lagrange development orbits": np.ones(len(st), bool)}
    fr_l = frames_lagrange(st.id)
    T = exc_tables(fr_l)
    base = {"geo": dict(zip(st.id, st.rho_geo)), "S2": dict(zip(st.id, st.rho_S2)), "cov_c": dict(zip(st.id, st.rho_cov_c))}
    for i in st.id:
        assert abs(T[i]["geo"] / base["geo"][i] - 1) < 1e-9

    def pred_orbit(bname, q, c, ids=st.id, tab=T, b=None):
        b = base if b is None else b
        return {i: min(b[bname][i], c * tab[i]["unit_" + q]) for i in ids}

    def pred_ray_exact(q, c, frames=None):
        return {i: ray_radius(T[i]["rays"], q, c) for i in st.id}

    R = {"status": D.BANNER, "split": {"tuning_half": sorted(tune_ids), "scoring_half": sorted(set(dev_ids) - tune_ids)}, "forms": {}}
    md = ["# Candidate repairs on the Lagrange development set and on the catalogue development sets", "",
          "**" + D.BANNER + "** Written by `experiments/113_lagrange_dev/d10_repair.py`. x = log10(measured rho_50 / predicted radius), "
          "x < 0: too generous. Half width: half of the 16 % to 84 % range of x. Near pairs: (orbit, rung) pairs within half a decade of the "
          "measured rho_50.", ""]

    # ---------------- tuning ----------------
    forms = []
    for q in QS:
        for bname in ("geo", "S2", "cov_c"):
            forms.append(("min(%s, c / %s)" % (bname, QNAME[q]), "orbit", bname, q))
        forms.append(("rho_geo with the limit c / (own value of %s) ray by ray" % QNAME[q], "ray", "geo", q))
        forms.append(("c / %s alone" % QNAME[q], "alone", None, q))
    tuned = {}
    for name, kind, bname, q in forms:
        if kind == "orbit":
            fn = lambda c, b=bname, q_=q: pred_orbit(b, q_, c)  # noqa: E731
        elif kind == "ray":
            fn = lambda c, q_=q: pred_ray_exact(q_, c, {i: fr_l[i] for i in st.id})  # noqa: E731
        else:
            fn = lambda c, q_=q: {i: c * T[i]["unit_" + q_] for i in st.id}  # noqa: E731
        med = lambda c, fn_=fn: S.stats(fn_(c), grp["tuning half"])["median"]  # noqa: E731
        c_med = tune_c(med)
        acc = [(S.stats(fn(c), grp["tuning half"])["near_acc"], -abs(math.log(c / (c_med if c_med == c_med else 1.0))), c) for c in C_GRID]
        c_acc = max(acc)[2]
        tuned[name] = {"kind": kind, "base": bname, "Q": q, "c_median_zero_on_tuning_half": c_med, "c_most_near_pairs_right_on_tuning_half": float(c_acc),
                       "fn": fn}
    # ---------------- scores on the Lagrange groups ----------------
    md += ["## 1. Lagrange development orbits", "",
           "c tuned on the tuning half (24 orbits) so that the median of x is 0 there; other values of c are untuned readings. "
           "'Binds': orbits on which the new term gives the radius.", "",
           "| form | c | group | orbits scored | median x | half width | sd | within a factor 2 | near pairs right | rank correlation | share of orbits where the new term binds |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]

    def add_rows(label, cval, pred, binds=None):
        out = {}
        for g, m in grp.items():
            s_ = S.stats(pred, m)
            if binds is not None:
                s_["new_term_binds"] = int(sum(binds[i] for i, mm in zip(st.id, m) if mm))
            out[g] = s_
            md.append("| %s | %s | %s | %d | %+.2f | %.2f | %.2f | %d | %d of %d (%.2f) | %+.2f | %s |" % (
                label, cval, g, s_["n_scored"], s_["median"], s_["half_width"], s_["sd"], s_["within_factor_2"], s_["near_right"],
                s_["near_pairs"], s_["near_acc"], s_.get("spearman_inside", math.nan),
                "-" if binds is None else "%d of %d" % (s_["new_term_binds"], s_["n_orbits"])))
        return out

    for bname, label in (("geo", "rho_geo as registered"), ("S2", "rho_S2"), ("cov_c", "rho_cov x 0.637")):
        R["forms"][label] = add_rows(label, "-", base[bname])
    c0 = S.best_single_radius(grp["tuning half"])
    R["forms"]["one radius, fitted on the tuning half"] = add_rows("one radius for every orbit, fitted on the tuning half", "%.3g" % c0, c0)
    def c_list(t):
        """(tag, c): the form's own tuned value; for the forms on rho_S2 and rho_cov also the value
        tuned for rho_geo with the same quantity ("common"); the fixed readings."""
        out = [("tuned", t["c_median_zero_on_tuning_half"])]
        common = tuned["min(geo, c / %s)" % QNAME[t["Q"]]]["c_median_zero_on_tuning_half"]
        if t["kind"] == "orbit" and t["base"] != "geo":
            out.append(("common", common))
        out += [("%g" % c, c) for c in C_FIXED[t["Q"]]]
        return [(tag, float(c)) for tag, c in out if c == c]

    def ctext(tag, c):
        return {"tuned": "%.3g (tuned for this form)" % c, "common": "%.3g (the value tuned for rho_geo)" % c}.get(tag, tag)

    for name, t in tuned.items():
        for ctag, c in c_list(t):
            pred = t["fn"](c)
            binds = None
            if t["kind"] == "orbit":
                binds = {i: c * T[i]["unit_" + t["Q"]] < base[t["base"]][i] for i in st.id}
            elif t["kind"] == "ray":
                binds = {i: pred[i] < base["geo"][i] * (1 - 1e-9) for i in st.id}
            R["forms"].setdefault(name, {})["c_" + ctag] = {"c": c, **add_rows(name, ctext(ctag, c), pred, binds)}
        R["forms"][name]["c_most_near_pairs_right_on_tuning_half"] = t["c_most_near_pairs_right_on_tuning_half"]
    for cap in (5, 6, 8, 10, 12):
        R["forms"]["order cap %d" % cap] = add_rows("rho_geo with lines up to order %d (f = 1 above order 4), no excursion term" % cap, "-",
                                                   {i: T[i]["cap%d" % cap] for i in st.id})
    md.append("")

    # where in the family the repaired radius is off: bands of the mass parameter beta
    c_geo = tuned["min(geo, c / E_lin)"]["c_median_zero_on_tuning_half"]
    xg = S.x(base["geo"])
    xe = S.x(pred_orbit("geo", "E", c_geo))
    xer = S.x(pred_orbit("geo", "Er", 0.16))
    xd = S.x(pred_orbit("geo", "D", tuned["min(geo, c / D_lin)"]["c_median_zero_on_tuning_half"]))
    md += ["Where in the family the radii are off (all 55 orbits, by band of the mass parameter beta; medians):", "",
           "| beta | orbits | x of rho_geo | x of min(rho_geo, %.3g / E_lin) | largest x of that | strict by more than a factor 3 | x of min(rho_geo, 0.16 r_max / (ell E_lin)) | x of min(rho_geo, c / D_lin), c tuned | rho_50 x E_lin | rho_50 x Theta_lin in degrees |" % c_geo,
           "|---|---|---|---|---|---|---|---|---|---|"]
    R["beta_bands"] = []
    for lo, hi in ((0.08, 0.12), (0.12, 0.2), (0.2, 0.35), (0.35, 0.62), (0.9, 1.1)):
        mk = ((st.beta >= lo) & (st.beta < hi)).to_numpy()
        row = {"beta_from": lo, "beta_to": hi, "n": int(mk.sum()), "x_geo": float(np.median(xg[mk])), "x_geo_E": float(np.median(xe[mk])),
               "x_geo_E_max": float(xe[mk].max()), "n_strict_factor_3": int((xe[mk] > math.log10(3)).sum()), "x_geo_Er_0p16": float(np.median(xer[mk])),
               "x_geo_D": float(np.median(xd[mk])), "rho50_E": float(np.median((st.rho50 * st.E_lin)[mk])),
               "rho50_Theta_deg": float(np.median(np.degrees(st.rho50 * st.Theta_lin)[mk]))}
        R["beta_bands"].append(row)
        md.append("| %.2f to %.2f | %d | %+.2f | %+.2f | %+.2f | %d | %+.2f | %+.2f | %.2f | %.1f |" % (
            lo, hi, row["n"], row["x_geo"], row["x_geo_E"], row["x_geo_E_max"], row["n_strict_factor_3"], row["x_geo_Er_0p16"], row["x_geo_D"],
            row["rho50_E"], row["rho50_Theta_deg"]))
    md.append("")

    # ---------------- catalogue sets ----------------
    sys.path.insert(0, str(D.ROOT / "experiments" / "106_refine_judge"))
    import j_lib as J
    import m_lib as M
    df = J.load_orbits()
    Dj = J.Data(df, J.load_shares())
    pj = pd.read_csv(J.OUT / "predictions.csv")
    prim = pd.read_csv(D.ROOT / "results/105_refine_geometry/primitive.csv")
    key = {(s, o): i for i, (s, o) in enumerate(zip(df["set"], df["orbit_id"]))}
    pred_cols = {c: np.full(len(df), np.nan) for c in ("geo", "S2", "cov_c")}
    for r in pj.itertuples():
        i = key[(r.set, r.orbit_id)]
        pred_cols["geo"][i], pred_cols["S2"][i], pred_cols["cov_c"][i] = r.rho_geo, r.rho_S2, r.rho_cov_c
    in_transfer = np.zeros(len(df), bool)
    for s in CAT_SETS:
        in_transfer |= Dj.masks[s]
    frames_c, Tc_rows = {}, []
    pk = {(r.set, r.orbit_id): (int(r.prim_mult), (int(r.m_1), int(r.m_2))) for r in prim.itertuples()}
    orbs = {}
    for name in ("opened", "R4", "pilot2", "R3", "R2b"):
        for oid, p in M.prep_by_id(name).items():
            orbs[(name, oid)] = p["orb"]
    for i in np.flatnonzero(in_transfer):
        s, o = df["set"].iloc[i], df["orbit_id"].iloc[i]
        K, m = pk[(s, o)]
        frames_c[i] = V.load_frame(D.OUT / "catalogue_frames" / f"{s}__{M.safe_name(o)}.npz", K, m)
        frames_c[i]["ell"], frames_c[i]["r_max"] = orbs[(s, o)]["ell"], orbs[(s, o)]["r_max"]
    c_needed = []
    for name, t in tuned.items():
        if t["kind"] == "ray":
            c_needed += [(t["Q"], c) for _, c in c_list(t)]
    Tc = exc_tables(frames_c, keep_rays=False, c_values=c_needed)
    worst = max(abs(Tc[i]["geo"] / pred_cols["geo"][i] - 1.0) for i in Tc)
    R["catalogue_rho_geo_recomputed_largest_relative_difference"] = worst
    basec = {k: {i: float(v[i]) for i in Tc} for k, v in pred_cols.items()}

    def full(pred_by_i):
        out = np.full(len(df), np.nan)
        for i, v in pred_by_i.items():
            out[i] = v
        return out

    md += ["## 2. The same forms, unchanged, on the catalogue development sets", "",
           "rho_geo recomputed here from the frames of `d08_catalogue_frames.py` equals `results/106_refine_judge/predictions.csv` to a "
           "relative %.1e. 'Binds': orbits on which the new term lowers the radius. Before = the radius as registered." % worst, "",
           "| form | c | set | orbits (inside) | new term binds | median x before | after | half width before | after | near pairs right before | after |",
           "|---|---|---|---|---|---|---|---|---|---|---|"]
    R["catalogue"] = {}

    def cat_rows(label, ctag, before, after):
        out = {}
        for s in CAT_SETS:
            b_, a_ = J.set_stats(Dj, before, s), J.set_stats(Dj, after, s)
            m = Dj.masks[s]
            nb_ = int(np.sum(after[m] < before[m] * (1 - 1e-9)))
            out[s] = {"before": b_, "after": a_, "new_term_binds": nb_}
            md.append("| %s | %s | %s | %d (%d) | %d | %+.3f | %+.3f | %.3f | %.3f | %d of %d (%.3f) | %d of %d (%.3f) |" % (
                label, ctag, s, b_["n_orbits"], b_["n_inside"], nb_, b_["median"], a_["median"], b_["half_width"], a_["half_width"],
                b_["near_right"], b_["near_pairs"], b_["near_acc"], a_["near_right"], a_["near_pairs"], a_["near_acc"]))
        tb, ta = J.transfer(Dj, before), J.transfer(Dj, after)
        nb, kb = Dj.orbit_near_counts(before)
        na, ka = Dj.orbit_near_counts(after)
        out["transfer"] = {"sd_of_set_medians_before": tb["sd_med"], "after": ta["sd_med"], "pooled_half_width_before": tb["pooled_half_width"],
                           "pooled_half_width_after": ta["pooled_half_width"],
                           "near_acc_pooled_before": float(kb[in_transfer].sum() / nb[in_transfer].sum()),
                           "near_acc_pooled_after": float(ka[in_transfer].sum() / na[in_transfer].sum())}
        md.append("| %s | %s | five sets: sd of the set medians / pooled half width / pooled near pairs | | | %.3f | %.3f | %.3f | %.3f | %.3f | %.3f |" % (
            label, ctag, tb["sd_med"], ta["sd_med"], tb["pooled_half_width"], ta["pooled_half_width"],
            out["transfer"]["near_acc_pooled_before"], out["transfer"]["near_acc_pooled_after"]))
        return out

    for name, t in tuned.items():
        if t["kind"] == "alone":
            continue
        for ctag, c in c_list(t):
            if t["kind"] == "orbit":
                after = full({i: min(basec[t["base"]][i], c * Tc[i]["unit_" + t["Q"]]) for i in Tc})
            else:
                after = full({i: Tc[i]["ray_at"][(t["Q"], float(c))] for i in Tc})
            R["catalogue"].setdefault(name, {})["c_" + ctag] = {"c": c, **cat_rows(name, ctext(ctag, c), pred_cols[t["base"]], after)}
    for cap in (5, 6, 8, 12):
        R["catalogue"]["order cap %d" % cap] = cat_rows("rho_geo with lines up to order %d, no excursion term" % cap, "-", pred_cols["geo"],
                                                       full({i: Tc[i]["cap%d" % cap] for i in Tc}))
    md.append("")
    # the products rho_50 x Q on the catalogue sets, with the same Q as on the Lagrange set
    md += ["## 3. rho_50 x Q on every development set, Q computed in one way", "",
           "Orbits with rho_50 inside the ladder. L is the quantity of experiment 101 (largest first-order shape excursion over the horizon "
           "divided by the largest in the first period); E_lin, D_lin and E_lin ell / r_max are per unit displacement.", "",
           "| set | orbits | E_lin: median (16 % to 84 %) | rho_50 x E_lin: median (16 % to 84 %), largest | largest rho_geo x E_lin | rho_50 x D_lin: median (16 % to 84 %), largest | rho_50 x E_lin ell / r_max: median (16 % to 84 %), largest | L: median | rho_50 x L: median, largest |",
           "|---|---|---|---|---|---|---|---|---|"]
    R["products"] = {}

    def prod_row(name, r50, E, Dq, Er, Lq, geo):
        pe, pdq, per, pl = r50 * E, r50 * Dq, r50 * Er, r50 * Lq
        R["products"][name] = {"n": int(len(r50)), "E_lin_median": float(np.median(E)), "rho50_E_median": float(np.median(pe)),
                               "rho50_E_p16": float(np.percentile(pe, 16)), "rho50_E_p84": float(np.percentile(pe, 84)), "rho50_E_max": float(pe.max()),
                               "rho_geo_E_max": float((geo * E).max()), "rho_geo_E_median": float(np.median(geo * E)),
                               "rho50_D_median": float(np.median(pdq)), "rho50_D_max": float(pdq.max()),
                               "rho50_Er_median": float(np.median(per)), "rho50_Er_p16": float(np.percentile(per, 16)),
                               "rho50_Er_p84": float(np.percentile(per, 84)), "rho50_Er_max": float(per.max()), "L_median": float(np.median(Lq)),
                               "rho50_L_median": float(np.median(pl)), "rho50_L_max": float(pl.max()),
                               "sd_log10_rho50_E": float(np.std(np.log10(pe), ddof=1)), "sd_log10_rho50_D": float(np.std(np.log10(pdq), ddof=1)),
                               "sd_log10_rho50_Er": float(np.std(np.log10(per), ddof=1))}
        md.append("| %s | %d | %.3g (%.3g to %.3g) | %.3g (%.3g to %.3g), %.3g | %.3g | %.3g (%.3g to %.3g), %.3g | %.3g (%.3g to %.3g), %.3g | %.3g | %.3g, %.3g |" % (
            name, len(r50), np.median(E), np.percentile(E, 16), np.percentile(E, 84), np.median(pe), np.percentile(pe, 16), np.percentile(pe, 84),
            pe.max(), (geo * E).max(), np.median(pdq), np.percentile(pdq, 16), np.percentile(pdq, 84), pdq.max(), np.median(per),
            np.percentile(per, 16), np.percentile(per, 84), per.max(), np.median(Lq), np.median(pl), pl.max()))

    li = st[st.code == 0]
    prod_row("Lagrange development", li.rho50.to_numpy(), li.E_lin.to_numpy(), li.D_lin.to_numpy(),
             np.array([1.0 / T[i]["unit_Er"] for i in li.id]), li.L.to_numpy(), li.rho_geo.to_numpy())
    for s in CAT_SETS:
        idx = [i for i in np.flatnonzero(Dj.masks[s]) if Dj.code["v2"][i] == 0]
        prod_row(s, Dj.rho50["v2"][idx], np.array([1.0 / Tc[i]["unit_E"] for i in idx]), np.array([1.0 / Tc[i]["unit_D"] for i in idx]),
                 np.array([1.0 / Tc[i]["unit_Er"] for i in idx]), df["L"].to_numpy(float)[idx], pred_cols["geo"][idx])
    md.append("")
    rows = [{"set": df["set"].iloc[i], "orbit_id": df["orbit_id"].iloc[i], "rho50_v2": Dj.rho50["v2"][i], "code": Dj.code["v2"][i],
             "rho_geo": basec["geo"][i], "rho_S2": basec["S2"][i], "rho_cov_c": basec["cov_c"][i], "E_lin": 1.0 / Tc[i]["unit_E"],
             "D_lin": 1.0 / Tc[i]["unit_D"], "E_lin_ell_over_r_max": 1.0 / Tc[i]["unit_Er"],
             **{"rho_geo_cap%d" % c: Tc[i]["cap%d" % c] for c in (5, 6, 8, 10, 12)}} for i in Tc]
    pd.DataFrame(rows).to_csv(D.OUT / "variants_catalogue.csv", index=False)
    for t in tuned.values():
        t.pop("fn")
    R["tuned"] = tuned
    D.write_json(D.OUT / "repair.json", R)
    (D.OUT / "repair.md").write_text("\n".join(md) + "\n")
    print("\n".join(md))


if __name__ == "__main__":
    main()
