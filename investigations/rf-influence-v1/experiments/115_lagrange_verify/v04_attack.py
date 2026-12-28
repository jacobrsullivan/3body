"""Experiment 115, step 4: attacks on the mechanism behind the proposed cap c_e / E_lin.

DEVELOPMENT PHASE, exploratory; every analysis here was chosen with the development outcomes in
view. Reads the outputs of v01_radii.py and v02_frames.py, the master table of experiment 104 and
(two columns, named below) results/113_lagrange_dev/dev_orbit_table.csv. Runs no orbit.

E_lin here is E_perp of v_lib.linear_frame (tangent part removed, the phases where the tangent of
the shape curve vanishes left out) unless another version is named.

Questions
  A  Is the excursion term a proxy for something simpler? Rank correlations of the measured radius
     with 1 / E_lin before and after removing each simpler quantity.
  B  Do rules with one tuned number and no mechanism do as well on the held-out half? The fixed
     split of experiment 113 and 500 other splits (seed [20270101, 1]).
  C  Is the tuned constant stable (between halves, over splits, under resampling, across beta)?
  D  Does the cap bind where rho_geo is wrong? Orbit by orbit.
  E  Transfer: the excursion-only estimate c / E_lin and the frozen a L^b across the six sets; the
     quantity L of the master table.

Run from the campaign folder (about 1 minute, one process):
    .env/bin/python -B experiments/115_lagrange_verify/v04_attack.py
Writes results/115_lagrange_verify/attack.json.
"""
from __future__ import annotations

import math

import v_data as D
import v_lib as V
from v_lib import np

N_SPLITS = 500
N_BOOT = 2000


def tune(r50, fn, mask, lo=1e-8, hi=1e8):
    """c with median of log10(rho_50 / fn(c)) = 0 on the masked orbits (fn not decreasing in c)."""
    for _ in range(90):
        mid = math.sqrt(lo * hi)
        if np.median(np.log10(r50[mask] / fn(mid)[mask])) > 0:
            lo = mid
        else:
            hi = mid
    return math.sqrt(lo * hi)


def q3(v):
    return [float(x) for x in np.percentile(v, [2.5, 50, 97.5])]


def main():
    import pandas as pd
    print(V.BANNER, flush=True)
    df, S = D.lagrange()
    n = len(df)
    df["m23"] = df.m2 + df.m3
    E = df.E_perp.to_numpy()
    geo, r50 = df.rho_geo.to_numpy(), df.rho50.to_numpy()
    x_geo = np.log10(r50 / geo)
    kap = df.kappa_exact_here.to_numpy()
    allm = np.ones(n, bool)
    tune_m, score_m, pilot_m = [(df.half == h).to_numpy() for h in ("tuning", "scoring", "pilot")]
    dev_idx = np.flatnonzero(df.group == "dev")
    out = {"status": V.BANNER, "E_lin_version": "E_perp", "orbits": n}

    # ---------------- A: proxy ----------------
    A = {"rank correlation of rho_50 with 1 / E_lin": V.spearman(r50, 1 / E),
         "rank correlation of rho_50 with rho_geo": V.spearman(r50, geo),
         "rank correlation of x(rho_geo) with E_lin": V.spearman(x_geo, E),
         "rank correlation of rho_50 with 1 / E_lin after removing rho_geo": V.partial_spearman(r50, 1 / E, geo[:, None]),
         "rank correlation of rho_50 with rho_geo after removing E_lin": V.partial_spearman(r50, geo, E[:, None]),
         "rank correlation of rho_50 with 1 / E_lin after removing beta, q and e together": V.partial_spearman(r50, 1 / E, df[["beta", "q", "e"]].to_numpy()),
         "rank correlation of rho_50 with 1 / E_lin after removing beta, q, e, omega_1 and kappa_exact together":
             V.partial_spearman(r50, 1 / E, df[["beta", "q", "e", "omega_1", "kappa_exact_here"]].to_numpy())}
    simple = {"beta": "beta", "q = m3 / m2": "q", "e": "e", "m2 + m3": "m23", "m3 (smallest mass)": "m3", "ell": "ell",
              "omega_1 (slow angle)": "omega_1", "omega_2": "omega_2", "kappa_exact": "kappa_exact_here"}
    rows = {}
    rng = np.random.default_rng([V.SEED, 3])
    boots = [rng.integers(0, n, n) for _ in range(1000)]
    for name, col in simple.items():
        c = df[col].to_numpy()
        ps = [V.partial_spearman(r50[b], 1 / E[b], c[b][:, None]) for b in boots]
        rows[name] = {"rank correlation with rho_50": V.spearman(r50, c), "with E_lin": V.spearman(E, c), "with x(rho_geo)": V.spearman(x_geo, c),
                      "rho_50 with 1 / E_lin after removing it": V.partial_spearman(r50, 1 / E, c[:, None]),
                      "the same, 95 % interval over 1,000 resamples of the orbits": [float(np.nanpercentile(ps, 2.5)), float(np.nanpercentile(ps, 97.5))],
                      "rho_50 with it after removing E_lin": V.partial_spearman(r50, c, E[:, None]),
                      "x(rho_geo) with it after removing E_lin": V.partial_spearman(x_geo, c, E[:, None])}
    A["simpler quantities"] = rows
    # how much of E_lin do the masses and the eccentricity explain?
    y = np.log10(E)
    fits = {}
    for label, cols in (("log10 m3", ["m3"]), ("log10 (m2 + m3)", ["m23"]), ("log10 m3, log10 (m2 + m3)", ["m3", "m23"]),
                        ("log10 m3, log10 (m2 + m3), e", ["m3", "m23", "e"]), ("log10 kappa_exact", ["kappa_exact_here"])):
        X = np.column_stack([np.ones(n)] + [df[c].to_numpy() if c == "e" else np.log10(df[c].to_numpy()) for c in cols])
        b = np.linalg.lstsq(X, y, rcond=None)[0]
        r = y - X @ b
        fits[label] = {"coefficients": b.tolist(), "share of the variance of log10 E_lin explained": float(1 - r.var() / y.var()), "residual sd": float(r.std(ddof=len(b)))}
    A["least-squares fits of log10 E_lin"] = fits
    A["sd of log10 E_lin"] = float(y.std(ddof=1))
    prod = r50 * E
    A["rho_50 x E_lin"] = {"median": float(np.median(prod)), "p16": float(np.percentile(prod, 16)), "p84": float(np.percentile(prod, 84)), "min": float(prod.min()),
                           "max": float(prod.max()), "sd of log10": float(np.std(np.log10(prod), ddof=1)), "sd of x(rho_geo) for comparison": float(np.std(x_geo, ddof=1)),
                           "sd of log10 rho_50 for comparison": float(np.std(np.log10(r50), ddof=1))}
    A["orbits with rho_50 x E_lin above 1.41, above 2.82 (twice the cap), above 2.82 and beta below 0.2"] = [
        int((prod > 1.41).sum()), int((prod > 2.82).sum()), int(((prod > 2.82) & (df.beta.to_numpy() < 0.2)).sum())]
    A["rank correlation of x(rho_geo) with beta, omega_2, kappa_exact"] = [V.spearman(x_geo, df.beta), V.spearman(x_geo, df.omega_2), V.spearman(x_geo, kap)]
    bands = []
    for lo, hi in ((0.08, 0.12), (0.12, 0.20), (0.20, 0.35), (0.35, 0.62), (0.90, 1.10)):
        m = ((df.beta >= lo) & (df.beta < hi)).to_numpy()
        bands.append({"beta": [lo, hi], "orbits": int(m.sum()), "median rho_50 x E_lin": float(np.median(prod[m])), "median x(rho_geo)": float(np.median(x_geo[m]))})
    A["by beta band"] = bands
    out["A_proxy"] = A

    # ---------------- B: rules with one number and no mechanism ----------------
    m3, q = df.m3.to_numpy(), df.q.to_numpy()
    forms = {
        "min(rho_geo, c / E_lin)  [the proposal]": lambda c: np.minimum(geo, c / E),
        "c x rho_geo  [one factor for the family]": lambda c: c * geo,
        "min(rho_geo, c)  [one radius as a cap]": lambda c: np.minimum(geo, c),
        "c  [one radius for every orbit]": lambda c: np.full(n, c),
        "c / E_lin  [excursion alone]": lambda c: c / E,
        "min(rho_geo, c sqrt(m3 / M))  [smallest mass alone]": lambda c: np.minimum(geo, c * np.sqrt(m3)),
        "min(rho_geo, c sqrt(q))  [mass ratio alone]": lambda c: np.minimum(geo, c * np.sqrt(q)),
        "min(rho_geo, c / sqrt(kappa_exact))  [the conversion number alone]": lambda c: np.minimum(geo, c / np.sqrt(kap)),
        "min(rho_geo, c / (E_lin ell))  [excursion in units of the triangle side]": lambda c: np.minimum(geo, c / (E * df.ell.to_numpy())),
        "min(rho_geo, c / E_full)": lambda c: np.minimum(geo, c / df.E_full.to_numpy()),
        "min(rho_geo, c / E_turn)": lambda c: np.minimum(geo, c / df.E_turn.to_numpy()),
        "min(rho_geo, c / E_lin as coded in 113)": lambda c: np.minimum(geo, c / df.E_perp_all.to_numpy()),
        "min(rho_S2, c / E_lin)": lambda c: np.minimum(df.rho_S2.to_numpy(), c / E),
        "min(rho_cov x 0.637, c / E_lin)": lambda c: np.minimum(df.rho_cov_c.to_numpy(), c / E),
    }

    def brief(pred, mask):
        s = S.stats(pred, mask)
        return {"median_x": s["median_x"], "half_width": s["half_width"], "near_right": s["near_right"], "near_pairs": s["near_pairs"], "near_acc": s["near_acc"],
                "within_factor_2": s["within_factor_2"], "scored": s["scored"]}

    B = {"fixed split of experiment 113": {"rho_geo unchanged": {"scoring half": brief(geo, score_m), "pilot": brief(geo, pilot_m), "all 55": brief(geo, allm)}}}
    for name, fn in forms.items():
        c = tune(r50, fn, tune_m)
        B["fixed split of experiment 113"][name] = {"c tuned on the tuning half": c, "scoring half": brief(fn(c), score_m), "pilot": brief(fn(c), pilot_m), "all 55": brief(fn(c), allm)}
    # a power of E_lin with two fitted numbers
    X = np.column_stack([np.ones(tune_m.sum()), np.log10(E[tune_m])])
    b = np.linalg.lstsq(X, np.log10(r50[tune_m]), rcond=None)[0]
    p = 10 ** (b[0] + b[1] * np.log10(E))
    B["fixed split of experiment 113"]["a E_lin^b  [two numbers fitted on the tuning half]"] = {"a": float(10 ** b[0]), "b": float(b[1]), "scoring half": brief(p, score_m),
                                                                                              "pilot": brief(p, pilot_m), "all 55": brief(p, allm)}
    p2 = np.minimum(geo, p)
    B["fixed split of experiment 113"]["min(rho_geo, a E_lin^b)"] = {"a": float(10 ** b[0]), "b": float(b[1]), "scoring half": brief(p2, score_m), "pilot": brief(p2, pilot_m),
                                                                   "all 55": brief(p2, allm)}
    rng = np.random.default_rng([V.SEED, 1])
    gain = {k: [] for k in forms}
    cs = {k: [] for k in forms}
    medx = {k: [] for k in forms}
    for _ in range(N_SPLITS):
        perm = rng.permutation(dev_idx)
        tm, sm = np.zeros(n, bool), np.zeros(n, bool)
        tm[perm[:len(perm) // 2]] = True
        sm[perm[len(perm) // 2:]] = True
        k0, r0 = S.near_counts(geo, sm)
        for name, fn in forms.items():
            c = tune(r50, fn, tm)
            pred = fn(c)
            k, r = S.near_counts(pred, sm)
            gain[name].append(r / k - r0 / k0)
            cs[name].append(c)
            medx[name].append(float(np.median(np.log10(r50[sm] / pred[sm]))))
    ref = np.array(gain["min(rho_geo, c / E_lin)  [the proposal]"])
    sp = {}
    for name in forms:
        g, c = np.array(gain[name]), np.array(cs[name])
        d = ref - g
        sp[name] = {"gain in near pairs right over rho_geo, scoring half: mean": float(g.mean()), "2.5 %, 50 %, 97.5 %": q3(g), "share of splits with a gain": float((g > 0).mean()),
                    "tuned c: 2.5 %, 50 %, 97.5 %": q3(c), "tuned c: ratio of the 97.5 % to the 2.5 % point": float(np.percentile(c, 97.5) / np.percentile(c, 2.5)),
                    "median x on the scoring half: 2.5 %, 50 %, 97.5 %": q3(medx[name]),
                    "proposal minus this rule: mean": float(d.mean()), "proposal minus this rule: 2.5 %, 50 %, 97.5 %": q3(d),
                    "share of splits in which the proposal is better": float((d > 0).mean()), "share in which it is worse": float((d < 0).mean())}
    B["%d other splits of the 48 draws" % N_SPLITS] = sp
    out["B_rules_without_mechanism"] = B

    # ---------------- C: the constant ----------------
    fn = forms["min(rho_geo, c / E_lin)  [the proposal]"]
    C = {"c with median x = 0": {"tuning half": tune(r50, fn, tune_m), "scoring half": tune(r50, fn, score_m), "pilot (7)": tune(r50, fn, pilot_m),
                                 "48 draws": tune(r50, fn, tune_m | score_m), "all 55": tune(r50, fn, allm)}}
    rng = np.random.default_rng([V.SEED, 2])
    bc = []
    for _ in range(N_BOOT):
        b_ = rng.integers(0, n, n)
        lo, hi = 1e-3, 1e3
        for _i in range(60):
            mid = math.sqrt(lo * hi)
            if np.median(np.log10(r50[b_] / np.minimum(geo[b_], mid / E[b_]))) > 0:
                lo = mid
            else:
                hi = mid
        bc.append(math.sqrt(lo * hi))
    C["c with median x = 0, %d resamples of the 55 orbits: 2.5 %%, 50 %%, 97.5 %%" % N_BOOT] = q3(bc)
    grid = [0.5, 0.7, 0.85, 1.0, 1.2, 1.41, 1.585, 1.8, 2.0, 2.5, 3.0, 4.0, 6.0, 10.0]
    C["near pairs right on all 55 orbits (of %d) against c" % S.near_counts(geo)[0]] = {("%g" % c): S.near_counts(fn(c))[1] for c in grid}
    C["median x on all 55 orbits against c"] = {("%g" % c): float(np.median(np.log10(r50 / fn(c)))) for c in grid}
    C["orbits on which the cap binds against c"] = {("%g" % c): int((geo > c / E).sum()) for c in grid}
    bb = []
    for lo, hi in ((0.08, 0.12), (0.12, 0.20), (0.20, 0.35), (0.35, 0.62), (0.90, 1.10)):
        m = ((df.beta >= lo) & (df.beta < hi)).to_numpy()
        x141 = np.log10(r50 / fn(1.41))[m]
        bb.append({"beta": [lo, hi], "orbits": int(m.sum()), "c with median x = 0 in the band": tune(r50, fn, m), "cap binds at c = 1.41": int((geo[m] > 1.41 / E[m]).sum()),
                   "median x at c = 1.41": float(np.median(x141)), "strict by more than a factor 3 at c = 1.41": int((x141 > math.log10(3)).sum()),
                   "generous by more than a factor 3 at c = 1.41": int((x141 < -math.log10(3)).sum()), "median x of rho_geo": float(np.median(x_geo[m]))})
    C["by beta band"] = bb
    out["C_constant"] = C

    # ---------------- D: where the cap binds ----------------
    capped = fn(1.41)
    xb = np.log10(r50 / capped)
    binds = geo > 1.41 / E
    Dd = {"c": 1.41, "cap binds": int(binds.sum()), "does not bind": int((~binds).sum()),
          "binding orbits: rho_geo generous by more than a factor 2": int((x_geo[binds] < -math.log10(2)).sum()),
          "binding orbits: rho_geo within a factor 2": int((np.abs(x_geo[binds]) <= math.log10(2)).sum()),
          "non-binding orbits: rho_geo generous by more than a factor 2": int((x_geo[~binds] < -math.log10(2)).sum()),
          "non-binding orbits: rho_geo within a factor 2": int((np.abs(x_geo[~binds]) <= math.log10(2)).sum()),
          "binding orbits whose |x| falls": int((np.abs(xb[binds]) < np.abs(x_geo[binds])).sum()),
          "binding orbits whose |x| rises": int((np.abs(xb[binds]) > np.abs(x_geo[binds])).sum()),
          "binding orbits: median x before, after": [float(np.median(x_geo[binds])), float(np.median(xb[binds]))],
          "binding orbits: sd of x before, after": [float(np.std(x_geo[binds], ddof=1)), float(np.std(xb[binds], ddof=1))],
          "non-binding orbits: median x": float(np.median(x_geo[~binds])),
          "binding orbits: rank correlation of rho_50 with rho_geo, with 1 / E_lin": [V.spearman(r50[binds], geo[binds]), V.spearman(r50[binds], 1 / E[binds])],
          "non-binding orbits: rank correlation of rho_50 with rho_geo": V.spearman(r50[~binds], geo[~binds]),
          "all 55: rank correlation of rho_50 with rho_geo, with the capped radius": [V.spearman(r50, geo), V.spearman(r50, capped)],
          "sampling sd of log10 rho_50 (from odd against even neighbours, 32 per rung)": float(np.std(np.log10(df.rho50_odd_k / df.rho50_even_k), ddof=1) / 2)}
    out["D_where_the_cap_binds"] = Dd

    # ---------------- E: transfer ----------------
    cat, sets = D.catalogue()
    t113 = pd.read_csv(V.R113 / "dev_orbit_table.csv").set_index("id").loc[df.id]
    L_lag = t113["L"].to_numpy()                      # computed by experiment 113 with experiment 104's function; not recomputed here
    Et = {"medians of log10(rho_50 x E_lin) per set": {"Lagrange (55)": float(np.median(np.log10(prod)))},
          "largest rho_50 x E_lin per set": {"Lagrange (55)": float(prod.max())},
          "medians of log10(rho_50 x L), L the growth ratio of the master table": {"Lagrange (55; L from dev_orbit_table.csv of 113)": float(np.median(np.log10(r50 * L_lag)))},
          "median L per set": {"Lagrange (55; from 113)": float(np.median(L_lag))},
          "median E_lin per set": {"Lagrange (55)": float(np.median(E))},
          "median x of the frozen a L^b per set": {"Lagrange (55; L from 113)": float(np.median(np.log10(r50 / (10 ** -1.848417029456494 * L_lag ** -1.68))))}}
    for name in V.SET_ORDER:
        d, Sc = sets[name]
        ins = (d.code == 0).to_numpy()
        pe = (d.rho50 * d.E_perp).to_numpy()[ins]
        Et["medians of log10(rho_50 x E_lin) per set"][name] = float(np.median(np.log10(pe)))
        Et["largest rho_50 x E_lin per set"][name] = float(pe.max())
        Et["medians of log10(rho_50 x L), L the growth ratio of the master table"][name] = float(np.median(np.log10((d.rho50 * d.L).to_numpy()[ins])))
        Et["median L per set"][name] = float(d.L.median())
        Et["median E_lin per set"][name] = float(d.E_perp.median())
        Et["median x of the frozen a L^b per set"][name] = float(np.median(np.log10((d.rho50 / d.aLb).to_numpy()[ins])))
    for k in ("medians of log10(rho_50 x E_lin) per set", "medians of log10(rho_50 x L), L the growth ratio of the master table", "median x of the frozen a L^b per set"):
        v = list(Et[k].values())
        Et[k + ": sd over the six sets"] = float(np.std(v, ddof=1))
    # the coordinator's products for the pilot orbits (pilot_orbits.csv of experiment 111)
    po = pd.read_csv(V.R111 / "pilot_orbits.csv")
    po = po[po.verdict == "stable"]
    Et["pilot orbits P0..P6: rho_50 x stored linear excursion per unit rho (pilot_orbits.csv)"] = [float(a * b) for a, b in zip(po.rho50, po.linear_excursion_over_rho_median)]
    Et["catalogue orbits on which the cap binds (rho_geo; c = 1, 1.41, 1.585, 2)"] = {
        ("%g" % c): int((cat.rho_geo * cat.E_perp > c).sum()) for c in (1.0, 1.41, 1.585, 2.0)}
    Et["catalogue: largest rho_geo x E_lin"] = float((cat.rho_geo * cat.E_perp).max())
    Et["catalogue orbits"] = int(len(cat))
    out["E_transfer"] = Et
    V.write_json(V.OUT / "attack.json", out)

    # console summary
    print("A. rho_50 with 1/E_lin: %.2f; with rho_geo: %.2f; x(rho_geo) with E_lin: %+.2f" % (A["rank correlation of rho_50 with 1 / E_lin"], A["rank correlation of rho_50 with rho_geo"],
                                                                                         A["rank correlation of x(rho_geo) with E_lin"]))
    for k, v in rows.items():
        print("   %-22s E~it %+.2f | rho_50~1/E after removing it %+.2f [%+.2f, %+.2f] | x_geo~it after removing E %+.2f" % (
            k, v["with E_lin"], v["rho_50 with 1 / E_lin after removing it"], *v["the same, 95 % interval over 1,000 resamples of the orbits"], v["x(rho_geo) with it after removing E_lin"]))
    for k, v in fits.items():
        print("   log10 E_lin ~ %-32s explained %.2f" % (k, v["share of the variance of log10 E_lin explained"]))
    print("B. fixed split")
    for k, v in B["fixed split of experiment 113"].items():
        s, p_, a_ = v["scoring half"], v["pilot"], v["all 55"]
        print("   %-70s c %-9s scoring %+.2f / %.2f / %d of %d | pilot %d of %d | all %d of %d" % (
            k, ("%.4g" % v["c tuned on the tuning half"]) if "c tuned on the tuning half" in v else "-", s["median_x"], s["half_width"], s["near_right"], s["near_pairs"],
            p_["near_right"], p_["near_pairs"], a_["near_right"], a_["near_pairs"]))
    print("B. %d splits" % N_SPLITS)
    for k, v in sp.items():
        print("   %-70s gain %+.3f [%+.3f, %+.3f] | c %.4g [%.4g, %.4g] | proposal minus this %+.3f [%+.3f, %+.3f], better %.0f %%, worse %.0f %%" % (
            k, v["gain in near pairs right over rho_geo, scoring half: mean"], v["2.5 %, 50 %, 97.5 %"][0], v["2.5 %, 50 %, 97.5 %"][2], v["tuned c: 2.5 %, 50 %, 97.5 %"][1],
            v["tuned c: 2.5 %, 50 %, 97.5 %"][0], v["tuned c: 2.5 %, 50 %, 97.5 %"][2], v["proposal minus this rule: mean"], v["proposal minus this rule: 2.5 %, 50 %, 97.5 %"][0],
            v["proposal minus this rule: 2.5 %, 50 %, 97.5 %"][2], 100 * v["share of splits in which the proposal is better"], 100 * v["share in which it is worse"]))
    import json
    print("C.", json.dumps(C, indent=1))
    print("D.", json.dumps(Dd, indent=1))
    print("E.", json.dumps(Et, indent=1))


if __name__ == "__main__":
    main()
