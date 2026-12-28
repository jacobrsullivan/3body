"""Experiment 117, step 5: the constant of each form of the normal-form cap, its scores on the
Lagrange development set, the "no harm" check on the five catalogue development sets, and the
comparison with the excursion cap PE = min(rho_geo, 1.41 / E_perp) of experiment 115.

DEVELOPMENT PHASE, exploratory. Reads orbit_table.csv (step 3) and the share curves assembled by
experiment 115 (v_data). Integrates nothing.

Run from the campaign folder (about 1 minute, one process):
    .env/bin/python -B experiments/117_validity_cap/c05_scores.py
Writes results/117_validity_cap/scores.json, disagreements.csv.
"""
from __future__ import annotations

import math

import c_lib as CL
import validity_cap as VC
from c_lib import V, np

FORMS = {"N3": "N3 (record's start, chart of rfi.normal_form; as stored)",
         "N2": "N2 (quadratic analogue; record's start, stored)",
         "N23": "min(N2, N3) (the form of score S3; record's start, stored)",
         "N3c": "N3 cloud (ray by ray; record's start, stored chart)",
         "N3_worst": "N3 worst section (chart of the neighbour draw, 16 sections)",
         "N3_typ": "N3 typical section (chart of the neighbour draw, 16 sections)"}
POST_HOC = {"N3x_worst": "added after the scores: N3 worst section with the nearest resonance line left out",
            "N3x_typ": "added after the scores: N3 typical section with the nearest resonance line left out"}
DIAGNOSTIC = {"N3_norm_start": "diagnostic, not a variant: N3 at the record's start in the chart of the neighbour draw"}
C_E = 1.41
BANDS = ((0.08, 0.12), (0.12, 0.20), (0.20, 0.35), (0.35, 0.62), (0.62, 0.90), (0.90, 1.25))
N_SPLITS, N_BOOT = 500, 2000
HARM = 0.02


def tune(r50, fn, mask, lo=1e-8, hi=1e8):
    """c with median of log10(rho_50 / fn(c)) = 0 on the masked orbits (the rule of experiments 113
    and 115: bisection on a log scale, 90 steps)."""
    for _ in range(90):
        mid = math.sqrt(lo * hi)
        if np.median(np.log10(r50[mask] / fn(mid)[mask])) > 0:
            lo = mid
        else:
            hi = mid
    return math.sqrt(lo * hi)


def q3(v):
    return [float(x) for x in np.percentile(v, [2.5, 50, 97.5])]


def capped(g, cap):
    """min(g, cap) for scoring; where the cap is undefined (NaN: the rule abstains there, see
    validity_cap.py) the orbit is scored with the base radius alone, and counted."""
    cap = np.asarray(cap, float)
    return np.where(np.isnan(cap), g, np.minimum(g, np.where(np.isnan(cap), np.inf, cap)))


def counts_per_orbit(Sc, p):
    pp = np.asarray(p, float)[Sc.po]
    ok = Sc.near & ~np.isnan(pp)
    right = ok & ((Sc.pr <= pp) == (Sc.ps >= 0.5))
    return np.bincount(Sc.po[ok], minlength=Sc.n), np.bincount(Sc.po[right], minlength=Sc.n)


def main():
    import pandas as pd
    import v_data as D
    print(CL.BANNER, flush=True)
    tab = pd.read_csv(CL.OUT / "orbit_table.csv")
    lag, S = D.lagrange()
    cat, sets = D.catalogue()
    T = tab[tab["set"] == "lagrange"].set_index("id").loc[list(lag.id)].reset_index()
    assert np.allclose(T.rho50, lag.rho50) and np.allclose(T.rho_geo, lag.rho_geo)
    n = len(T)
    r50, geo, E = T.rho50.to_numpy(), T.rho_geo.to_numpy(), T.E_perp.to_numpy()
    allm = np.ones(n, bool)
    tune_m, score_m, pilot_m = [(T.half == h).to_numpy() for h in ("tuning", "scoring", "pilot")]
    dev_idx = np.flatnonzero(tune_m | score_m)
    x_geo = np.log10(r50 / geo)
    PE = np.minimum(geo, C_E / E)
    cats = {}
    SETS = [s for s in CL.SET_ORDER if set(sets[s][0].orbit_id) <= set(tab[tab["set"] == s].id)]
    if len(SETS) < len(CL.SET_ORDER):
        if "--partial" not in __import__("sys").argv:
            raise SystemExit("orbit_table.csv is incomplete (step 1 unfinished?); --partial for a trial run")
        print("TRIAL RUN on", SETS, "only; nothing is written", flush=True)
    for s in SETS:
        d, Sc = sets[s]
        t = tab[tab["set"] == s].set_index("id").loc[list(d.orbit_id)].reset_index()
        assert np.allclose(t.rho_geo, d.rho_geo)
        cats[s] = (t, Sc)

    def brief(pred, m, base=geo):
        st = S.stats(pred, m)
        st["cap_binds"] = int((np.asarray(pred)[m] < base[m]).sum())
        return st

    out = {"banner": CL.BANNER, "orbits": {"lagrange": n, "tuning": int(tune_m.sum()), "scoring": int(score_m.sum()), "pilot": int(pilot_m.sum()),
                                           **{s: int(len(cats[s][0])) for s in SETS}}}
    groups = (("tuning half", tune_m), ("scoring half", score_m), ("pilot", pilot_m), ("all 55", allm))
    out["rho_geo"] = {g: brief(geo, m) for g, m in groups}
    out["PE"] = {"c_E": C_E, "c_E tuned again here on the tuning half": tune(r50, lambda c: np.minimum(geo, c / E), tune_m),
                 **{g: brief(PE, m) for g, m in groups}}
    names = dict(FORMS, **POST_HOC, **DIAGNOSTIC)
    Ns = {k: T[k].to_numpy() for k in names}
    consts, preds = {}, {}
    rng = np.random.default_rng([CL.SEED, 1])
    splits = []
    for _ in range(N_SPLITS):
        perm = rng.permutation(dev_idx)
        tm, sm = np.zeros(n, bool), np.zeros(n, bool)
        tm[perm[:len(perm) // 2]] = True
        sm[perm[len(perm) // 2:]] = True
        splits.append((tm, sm))
    pe_split = []
    for tm, sm in splits:
        ce = tune(r50, lambda c: np.minimum(geo, c / E), tm)
        k0, r0 = S.near_counts(geo, sm)
        k, r = S.near_counts(np.minimum(geo, ce / E), sm)
        pe_split.append((ce, r / k - r0 / k0, r / k))
    pe_split = np.array(pe_split)
    out["PE"]["500 other splits"] = {"tuned c_E: 2.5 %, 50 %, 97.5 %": q3(pe_split[:, 0]), "gain over rho_geo: mean": float(pe_split[:, 1].mean()),
                                     "gain: 2.5 %, 50 %, 97.5 %": q3(pe_split[:, 1]), "share of splits with a gain": float((pe_split[:, 1] > 0).mean())}
    out["forms"] = {}
    for key, label in names.items():
        N = Ns[key]
        fn = lambda c, N=N: np.minimum(geo, c * N)                          # noqa: E731
        c = tune(r50, fn, tune_m)
        consts[key] = c
        p = fn(c)
        preds[key] = p
        e = {"label": label, "c_N": c, "log10 c_N (distance from the principled value 1, in decades)": math.log10(c),
             "tuned": {g: brief(p, m) for g, m in groups},
             "at c = 1 (cubic part equal to linear part, no tuning)": {g: brief(fn(1.0), m) for g, m in groups}}
        # other splits
        cs, gain, dpe, medx = [], [], [], []
        for (tm, sm), pe in zip(splits, pe_split):
            cc = tune(r50, fn, tm)
            pp = fn(cc)
            k0, r0 = S.near_counts(geo, sm)
            k, r = S.near_counts(pp, sm)
            cs.append(cc); gain.append(r / k - r0 / k0); dpe.append(r / k - pe[2])
            medx.append(float(np.median(np.log10(r50[sm] / pp[sm]))))
        cs, gain, dpe = np.array(cs), np.array(gain), np.array(dpe)
        e["500 other splits"] = {"tuned c: 2.5 %, 50 %, 97.5 %": q3(cs), "ratio of the 97.5 % to the 2.5 % point": float(np.percentile(cs, 97.5) / np.percentile(cs, 2.5)),
                                 "gain over rho_geo: mean": float(gain.mean()), "gain: 2.5 %, 50 %, 97.5 %": q3(gain),
                                 "share of splits with a gain": float((gain > 0).mean()),
                                 "median x on the scoring half: 2.5 %, 50 %, 97.5 %": q3(medx),
                                 "share of near pairs right minus that of the excursion cap tuned on the same half: mean": float(dpe.mean()),
                                 "the same: 2.5 %, 50 %, 97.5 %": q3(dpe), "share of splits better than the excursion cap": float((dpe > 0).mean()),
                                 "share of splits worse": float((dpe < 0).mean())}
        # bands of beta (all 55 orbits; half of the draws were used for tuning)
        bb = []
        beta = T.beta.to_numpy()
        for lo, hi in BANDS:
            m = (beta >= lo) & (beta < hi)
            if m.sum() == 0:
                continue
            bb.append({"beta": [lo, hi], "orbits": int(m.sum()), "median x, rho_geo": float(np.median(x_geo[m])),
                       "median x, this cap": float(np.median(np.log10(r50[m] / p[m]))), "cap binds": int((p[m] < geo[m]).sum()),
                       "median x, excursion cap": float(np.median(np.log10(r50[m] / PE[m]))), "excursion cap binds": int((PE[m] < geo[m]).sum()),
                       "c with median x = 0 in the band": tune(r50, fn, m)})
        e["by band of beta"] = bb
        # no harm on the catalogue sets
        harm, tot = {}, np.zeros(4)
        for s in SETS:
            t, Sc = cats[s]
            g, Nc = t.rho_geo.to_numpy(), t[key].to_numpy()
            pc = capped(g, c * Nc)
            a, b = Sc.stats(g), Sc.stats(pc)
            binds = int((pc < g).sum())
            harm[s] = {"orbits": int(len(t)), "cap binds": binds, "before": a, "after": b, "change of the share of near pairs right": b["near_acc"] - a["near_acc"],
                       "set aside by the rule (lowered by more than 0.02)": bool(b["near_acc"] - a["near_acc"] < -HARM),
                       "undefined (scored with rho_geo alone)": int(np.isnan(Nc).sum()),
                       "smallest c x N / rho_geo": float(np.nanmin(c * Nc / g))}
            tot += [a["near_pairs"], a["near_right"], b["near_pairs"], b["near_right"]]
        harm["pooled"] = {"cap binds": int(sum(harm[s]["cap binds"] for s in SETS)),
                          "undefined (scored with rho_geo alone)": int(sum(harm[s]["undefined (scored with rho_geo alone)"] for s in SETS)), "before": tot[1] / tot[0], "after": tot[3] / tot[2],
                          "change": tot[3] / tot[2] - tot[1] / tot[0]}
        e["no harm"] = harm
        e["set aside on a catalogue set"] = [s for s in SETS if harm[s]["set aside by the rule (lowered by more than 0.02)"]]
        # the smallest constant that keeps every catalogue set within 0.02
        grid = np.geomspace(c / 100.0, c * 100.0, 801)
        okc = []
        for cc in grid:
            good = True
            for s in SETS:
                t, Sc = cats[s]
                g = t.rho_geo.to_numpy()
                k0, r0 = Sc.near_counts(g)
                k, r = Sc.near_counts(capped(g, cc * t[key].to_numpy()))
                if r / k - r0 / k0 < -HARM:
                    good = False
                    break
            okc.append(good)
        okc = np.array(okc)
        bad = grid[~okc]
        e["largest constant on a grid at which some catalogue set loses more than 0.02"] = float(bad.max()) if len(bad) else None
        e["tuned constant / that constant"] = float(c / bad.max()) if len(bad) else None
        # six sets
        shares = [harm[s]["after"]["near_acc"] for s in SETS] + [e["tuned"]["scoring half"]["near_acc"]]
        meds = [harm[s]["after"]["median_x"] for s in SETS] + [e["tuned"]["scoring half"]["median_x"]]
        e["six sets"] = {"shares": shares, "mean of six shares": float(np.mean(shares)), "smallest": float(np.min(shares)), "sd of six medians of x": float(np.std(meds, ddof=1))}
        out["forms"][key] = e
    for nm, p_l, kf in (("rho_geo", geo, None), ("PE", PE, "E")):
        shares, meds = [], []
        for s in SETS:
            t, Sc = cats[s]
            g = t.rho_geo.to_numpy()
            pc = g if kf is None else np.minimum(g, C_E / t.E_perp.to_numpy())
            st = Sc.stats(pc)
            out[nm][s] = dict(st, cap_binds=int((pc < g).sum()))
            shares.append(st["near_acc"]); meds.append(st["median_x"])
        shares.append(out[nm]["scoring half"]["near_acc"]); meds.append(out[nm]["scoring half"]["median_x"])
        out[nm]["six sets"] = {"shares": shares, "mean of six shares": float(np.mean(shares)), "smallest": float(np.min(shares)), "sd of six medians of x": float(np.std(meds, ddof=1))}
    out["constants"] = consts

    # ------------------------------------------------------------------ head to head with PE
    rng = np.random.default_rng([CL.SEED, 2])
    objs = [(cats[s][0], cats[s][1], np.ones(len(cats[s][0]), bool)) for s in SETS] + [(T, S, score_m)]
    boot_idx = [[rng.choice(np.flatnonzero(m), int(m.sum())) for _, _, m in objs] for _ in range(N_BOOT)]

    def six_preds(key, both=False):
        ps = []
        for (t, _Sc, _m) in objs:
            g = t.rho_geo.to_numpy()
            if key == "rho_geo":
                p = g
            elif key == "PE":
                p = np.minimum(g, C_E / t.E_perp.to_numpy())
            else:
                p = capped(g, consts[key] * t[key].to_numpy())
                if both:
                    p = np.minimum(p, C_E / t.E_perp.to_numpy())
            ps.append(p)
        return ps

    def boot_shares(ps):
        per = [counts_per_orbit(o[1], p) for o, p in zip(objs, ps)]
        vals = np.empty((N_BOOT, len(objs)))
        for b, idxs in enumerate(boot_idx):
            for j, ((nn, kk), ix) in enumerate(zip(per, idxs)):
                vals[b, j] = kk[ix].sum() / max(1, nn[ix].sum())
        point = np.array([kk[m].sum() / max(1, nn[m].sum()) for (nn, kk), (_, _, m) in zip(per, objs)])
        return point, vals

    ref_pt, ref_b = boot_shares(six_preds("PE"))
    geo_pt, geo_b = boot_shares(six_preds("rho_geo"))
    h2h = {}

    def diff(pt, b, pt0, b0):
        d6, dl = b.mean(axis=1) - b0.mean(axis=1), b[:, -1] - b0[:, -1]
        return {"Lagrange scoring half: difference of the share of near pairs right": float(pt[-1] - pt0[-1]),
                "Lagrange scoring half: 95 % interval (orbits resampled, 2,000 times)": [float(np.percentile(dl, 2.5)), float(np.percentile(dl, 97.5))],
                "Lagrange scoring half: share of resamples above 0, equal to 0": [float((dl > 0).mean()), float((dl == 0).mean())],
                "mean of six shares: difference": float(pt.mean() - pt0.mean()),
                "mean of six shares: 95 % interval (orbits resampled inside each set)": [float(np.percentile(d6, 2.5)), float(np.percentile(d6, 97.5))],
                "mean of six shares: share of resamples above 0": float((d6 > 0).mean()),
                "interval contains 0 (six sets)": bool(np.percentile(d6, 2.5) <= 0 <= np.percentile(d6, 97.5)),
                "interval contains 0 (Lagrange scoring half)": bool(np.percentile(dl, 2.5) <= 0 <= np.percentile(dl, 97.5))}

    h2h["PE minus rho_geo"] = diff(ref_pt, ref_b, geo_pt, geo_b)
    rows_dis = []
    x_pe = np.log10(r50 / PE)
    not_binding = x_geo < -0.15                       # experiment 113: rho_geo more than a factor 1.41 above rho_50
    law = {"orbits where rho_geo does not bind (x(rho_geo) below -0.15)": int(not_binding.sum()),
           "1 / E_perp": {"sd of log10(rho_50 x E_perp), rho_geo not binding": float(np.std(np.log10(r50 * E)[not_binding], ddof=1)),
                          "the same, all 55": float(np.std(np.log10(r50 * E), ddof=1)),
                          "rank correlation with rho_50, all 55": V.spearman(r50, 1 / E), "rho_geo not binding": V.spearman(r50[not_binding], 1 / E[not_binding])},
           "rho_geo": {"sd of x, rho_geo not binding": float(np.std(x_geo[not_binding], ddof=1)), "all 55": float(np.std(x_geo, ddof=1)),
                       "rank correlation with rho_50, all 55": V.spearman(r50, geo)},
           "log10 rho_50": {"sd, rho_geo not binding": float(np.std(np.log10(r50)[not_binding], ddof=1)), "all 55": float(np.std(np.log10(r50), ddof=1))}}
    for key in names:
        pt, b = boot_shares(six_preds(key))
        e = {"minus PE": diff(pt, b, ref_pt, ref_b), "minus rho_geo": diff(pt, b, geo_pt, geo_b)}
        # both caps, constants unchanged
        ptb, bb_ = boot_shares(six_preds(key, both=True))
        pb = np.minimum(preds[key], C_E / E)
        e["both caps, constants unchanged"] = {**{g: brief(pb, m) for g, m in groups}, "minus PE": diff(ptb, bb_, ref_pt, ref_b),
                                               "minus this cap alone": diff(ptb, bb_, pt, b), "mean of six shares": float(ptb.mean())}
        # orbit by orbit: the two caps apart by more than a factor 2
        p = preds[key]
        xp = np.log10(r50 / p)
        far = np.abs(np.log10(p / PE)) > math.log10(2.0)
        nearer_n = far & (np.abs(xp) < np.abs(x_pe))
        e["Lagrange orbits where the two capped radii differ by more than a factor 2"] = {
            "all 55": int(far.sum()), "this cap nearer to the measured radius": int(nearer_n.sum()), "excursion cap nearer": int((far & ~nearer_n).sum()),
            "scoring half and pilot only": int((far & (score_m | pilot_m)).sum()),
            "this cap nearer (scoring half and pilot)": int((nearer_n & (score_m | pilot_m)).sum()),
            "of them, this cap the stricter one": int((far & (p < PE)).sum())}
        closer = np.abs(xp) < np.abs(x_pe)
        e["all 55 orbits: this cap nearer / excursion cap nearer / equal"] = [int((closer & (p != PE)).sum()), int((~closer & (p != PE)).sum()), int((p == PE).sum())]
        for i in np.flatnonzero(far):
            rows_dis.append({"form": key, "id": T.id[i], "half": T.half[i], "beta": T.beta[i], "q": T.q[i], "e": T.e[i], "rho50": r50[i], "rho_geo": geo[i],
                             "this_cap": consts[key] * Ns[key][i], "excursion_cap": C_E / E[i], "capped_this": p[i], "capped_excursion": PE[i],
                             "x_this": xp[i], "x_excursion": x_pe[i], "nearer": "this" if nearer_n[i] else "excursion"})
        # catalogue orbits where this cap binds (the excursion cap binds on none)
        cb = []
        for s in SETS:
            t, _ = cats[s]
            g = t.rho_geo.to_numpy()
            pc = capped(g, consts[key] * t[key].to_numpy())
            xb, xa = np.log10(t.rho50.to_numpy() / g), np.log10(t.rho50.to_numpy() / pc)
            m = (pc < g) & (t.code.to_numpy() == 0)
            cb.append({"set": s, "binds": int((pc < g).sum()), "binds, radius inside the ladder": int(m.sum()),
                       "of them nearer to the measured radius after the cap": int((np.abs(xa[m]) < np.abs(xb[m])).sum()),
                       "binds by more than a factor 2": int((pc < g / 2).sum())})
        e["catalogue orbits where the cap binds"] = cb
        # as a law
        N = Ns[key]
        y = np.log10(r50 / N)
        law[key] = {"sd of log10(rho_50 / N), rho_geo not binding": float(np.std(y[not_binding], ddof=1)), "the same, all 55": float(np.std(y, ddof=1)),
                    "median of rho_50 / N, rho_geo not binding": float(np.median(r50[not_binding] / N[not_binding])),
                    "rank correlation with rho_50, all 55": V.spearman(r50, N), "rho_geo not binding": V.spearman(r50[not_binding], N[not_binding]),
                    "rank correlation of N with 1 / E_perp": V.spearman(N, 1 / E), "rank correlation of N with rho_geo": V.spearman(N, geo)}
        h2h[key] = e
    out["head to head"] = h2h
    out["as a law"] = law
    # the uncapped distances on all six sets: log10(rho_50 / N), no constant (orbits with the radius inside the ladder)
    six_law = {}
    for key in list(names) + ["rho_geo", "inv_E_perp"]:
        e, meds = {}, []
        for sname, t in [("lagrange (all 55)", T)] + [(s, cats[s][0]) for s in SETS]:
            Nv = (1.0 / t.E_perp.to_numpy()) if key == "inv_E_perp" else t[key].to_numpy()
            ok = (t.code == 0).to_numpy() & np.isfinite(Nv)
            y = np.log10(t.rho50.to_numpy()[ok] / Nv[ok])
            p16, med, p84 = np.percentile(y, [16, 50, 84])
            e[sname] = {"orbits": int(ok.sum()), "median": float(med), "half width": float((p84 - p16) / 2),
                        "rank correlation with rho_50": V.spearman(t.rho50.to_numpy()[ok], Nv[ok])}
            meds.append(float(med))
        e["sd of the set medians"] = float(np.std(meds, ddof=1))
        e["range of the set medians"] = [float(min(meds)), float(max(meds))]
        six_law[key] = e
    out["uncapped distances on the six sets"] = six_law
    # each distance as a radius on its own: c x N with one constant (median x = 0 on the tuning half), no rho_geo
    alone = {}
    for key in list(names) + ["inv_E_perp", "rho_geo"]:
        Nl = (1.0 / E) if key == "inv_E_perp" else geo if key == "rho_geo" else Ns[key]
        ca = 1.0 if key == "rho_geo" else tune(r50, lambda c, Nl=Nl: c * Nl, tune_m)
        e, shares, meds = {"c": ca}, [], []
        for sname, t, Sc, m in [(s, cats[s][0], cats[s][1], None) for s in SETS] + [("Lagrange scoring half", T, S, score_m)]:
            Nv = (1.0 / t.E_perp.to_numpy()) if key == "inv_E_perp" else t.rho_geo.to_numpy() if key == "rho_geo" else t[key].to_numpy()
            st = Sc.stats(ca * Nv, m)
            e[sname] = {k: st[k] for k in ("near_pairs", "near_right", "near_acc", "median_x", "half_width", "scored")}
            shares.append(st["near_acc"]); meds.append(st["median_x"])
        e["mean of six shares"], e["smallest share"], e["sd of six medians of x"] = float(np.mean(shares)), float(np.min(shares)), float(np.std(meds, ddof=1))
        alone[key] = e
    out["each distance alone, one constant"] = alone
    if len(SETS) == len(CL.SET_ORDER):
        pd.DataFrame(rows_dis).to_csv(CL.OUT / "disagreements.csv", index=False)
        CL.write_json(CL.OUT / "scores.json", out)

    # console summary
    print("Lagrange development set. x = log10(measured rho_50 / predicted radius). Tuned on 24 orbits; scoring half 24; pilot 7.")
    f = lambda st: "%+.2f / %.2f / %d of %d (%.3f) / %d within 2 [%d]" % (st["median_x"], st["half_width"], st["near_right"], st["near_pairs"], st["near_acc"],  # noqa: E731
                                                                            st["within_factor_2"], st.get("cap_binds", 0))
    print("%-14s %8s  %-48s %-48s" % ("form", "c", "scoring half: median x / half width / near pairs / [binds]", "pilot"))
    print("%-14s %8s  %-48s %-48s" % ("rho_geo", "-", f(out["rho_geo"]["scoring half"]), f(out["rho_geo"]["pilot"])))
    print("%-14s %8.3g  %-48s %-48s" % ("PE", C_E, f(out["PE"]["scoring half"]), f(out["PE"]["pilot"])))
    for key in names:
        e = out["forms"][key]
        print("%-14s %8.3g  %-48s %-48s" % (key, e["c_N"], f(e["tuned"]["scoring half"]), f(e["tuned"]["pilot"])))
    print("\nno harm (change of the share of near pairs right; [orbits where the cap binds]); mean of six shares; vs PE")
    for key in names:
        e = out["forms"][key]
        print("%-14s" % key, " ".join("%s %+.3f [%d]" % (s, e["no harm"][s]["change of the share of near pairs right"], e["no harm"][s]["cap binds"]) for s in SETS),
              "| mean6 %.3f" % e["six sets"]["mean of six shares"], "| minus PE %+.3f [%+.3f, %+.3f]" % (
                  h2h[key]["minus PE"]["mean of six shares: difference"], *h2h[key]["minus PE"]["mean of six shares: 95 % interval (orbits resampled inside each set)"]),
              "| set aside:", e["set aside on a catalogue set"] or "no")
    print("rho_geo mean6 %.3f; PE mean6 %.3f" % (out["rho_geo"]["six sets"]["mean of six shares"], out["PE"]["six sets"]["mean of six shares"]))


if __name__ == "__main__":
    main()
