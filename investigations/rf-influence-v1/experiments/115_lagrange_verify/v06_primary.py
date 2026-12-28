"""Experiment 115, step 6: the six development sets, six candidates (rho_geo, rho_S2,
rho_cov x 0.637, each with and without the cap), and what the rules without mechanism do to the
catalogue sets.

DEVELOPMENT PHASE, exploratory. Reads the outputs of v01_radii.py and v02_frames.py and the master
table of experiment 104. Runs no orbit. The cap is capped_radius.rho_capped with C_E = 1.41 for
every base radius (the constant tuned for rho_geo on the tuning half).

The sixth set is the scoring half of the Lagrange development set (24 orbits; the constant was
tuned on the other 24). The 55 orbits together and the 7 pilot orbits are shown beside it.

Run from the campaign folder (about 20 seconds, one process):
    .env/bin/python -B experiments/115_lagrange_verify/v06_primary.py
Writes results/115_lagrange_verify/primary.json and primary.md.
"""
from __future__ import annotations

import math

import capped_radius as CR
import v_data as D
import v_lib as V
from v_lib import np

BASES = {"rho_geo": "rho_geo", "rho_S2": "rho_S2", "rho_cov x 0.637": "rho_cov_c"}
N_BOOT = 1000


def main():
    print(V.BANNER, flush=True)
    df, S = D.lagrange()
    cat, sets = D.catalogue()
    sc = (df.half == "scoring").to_numpy()
    pil = (df.half == "pilot").to_numpy()
    cands = {}
    for name, col in BASES.items():
        cands[name] = col
        cands[f"min({name}, 1.41 / E_lin)"] = (col, CR.C_E)

    def pred(d, spec):
        if isinstance(spec, str):
            return d[spec].to_numpy()
        col, c = spec
        return np.array([CR.rho_capped(r, e, c) for r, e in zip(d[col], d.E_perp)])

    out = {"status": V.BANNER, "candidates": {}}
    setnames = list(V.SET_ORDER) + ["Lagrange, scoring half"]
    for cname, spec in cands.items():
        e = {}
        for sname in V.SET_ORDER:
            d, Sc = sets[sname]
            p = pred(d, spec)
            st = Sc.stats(p)
            st["cap_binds"] = 0 if isinstance(spec, str) else int(sum(CR.cap_binds(r, x, spec[1]) for r, x in zip(d[spec[0]], d.E_perp)))
            e[sname] = st
        p = pred(df, spec)
        for label, m in (("Lagrange, scoring half", sc), ("Lagrange, pilot", pil), ("Lagrange, all 55", np.ones(len(df), bool))):
            st = S.stats(p, m)
            st["cap_binds"] = 0 if isinstance(spec, str) else int(sum(CR.cap_binds(r, x, spec[1]) for r, x, mm in zip(df[spec[0]], df.E_perp, m) if mm))
            e[label] = st
        acc = [e[s]["near_acc"] for s in setnames]
        med = [e[s]["median_x"] for s in setnames]
        e["summary"] = {"mean of the six shares of near pairs right": float(np.mean(acc)), "smallest of the six": float(np.min(acc)),
                        "pooled over the six sets": sum(e[s]["near_right"] for s in setnames) / sum(e[s]["near_pairs"] for s in setnames),
                        "pooled over the five catalogue sets": sum(e[s]["near_right"] for s in V.SET_ORDER) / sum(e[s]["near_pairs"] for s in V.SET_ORDER),
                        "sd of the six set medians of x": float(np.std(med, ddof=1)), "largest |median x| of a set": float(np.max(np.abs(med))),
                        "sd of the five catalogue medians": float(np.std(med[:5], ddof=1))}
        out["candidates"][cname] = e
    # trivial comparator C0 per set: one radius, refitted on the set itself
    c0 = {}
    for sname in V.SET_ORDER:
        d, Sc = sets[sname]
        r = Sc.best_single_radius()
        c0[sname] = {"radius": r, **Sc.stats(r)}
    r = S.best_single_radius(sc)
    c0["Lagrange, scoring half"] = {"radius": r, **S.stats(r, sc)}
    out["one radius refitted on each set (C0)"] = c0

    # paired resampling of the orbits inside each set: difference of the mean of six shares
    rng = np.random.default_rng([V.SEED, 6])
    objs = [(sets[s][0], sets[s][1], np.ones(len(sets[s][0]), bool)) for s in V.SET_ORDER] + [(df, S, sc)]
    preds = {c: [pred(d, spec) for d, _, _ in objs] for c, spec in cands.items()}

    def counts_per_orbit(Sc, p):
        pp = np.asarray(p, float)[Sc.po]
        ok = Sc.near
        right = ok & ((Sc.pr <= pp) == (Sc.ps >= 0.5))
        n = np.bincount(Sc.po[ok], minlength=Sc.n)
        k = np.bincount(Sc.po[right], minlength=Sc.n)
        return n, k
    per = {c: [counts_per_orbit(o[1], p) for o, p in zip(objs, preds[c])] for c in cands}
    ref = "min(rho_geo, 1.41 / E_lin)"
    diffs = {c: [] for c in cands if c != ref}
    for _ in range(N_BOOT):
        idxs = []
        for d, Sc, m in objs:
            pool = np.flatnonzero(m)
            idxs.append(rng.choice(pool, len(pool)))
        val = {}
        for c in cands:
            accs = []
            for (n, k), ix in zip(per[c], idxs):
                accs.append(k[ix].sum() / max(1, n[ix].sum()))
            val[c] = float(np.mean(accs))
        for c in diffs:
            diffs[c].append(val[ref] - val[c])
    out["mean of six shares: capped rho_geo minus the candidate (orbits resampled inside each set, %d times)" % N_BOOT] = {
        c: {"mean": float(np.mean(v)), "2.5 %": float(np.percentile(v, 2.5)), "97.5 %": float(np.percentile(v, 97.5)), "share above 0": float((np.array(v) > 0).mean())}
        for c, v in diffs.items()}

    # ---------- the rules without mechanism on the catalogue sets (constants tuned on the Lagrange tuning half) ----------
    import json
    att = json.loads((V.OUT / "attack.json").read_text())["B_rules_without_mechanism"]["fixed split of experiment 113"]
    cst = {k: v["c tuned on the tuning half"] for k, v in att.items() if isinstance(v, dict) and "c tuned on the tuning half" in v}

    def rivals(d):
        ms = np.sort(d[["m1", "m2", "m3"]].to_numpy(), axis=1)
        mmin, mmid, M = ms[:, 0], ms[:, 1], ms.sum(axis=1)
        g = d.rho_geo.to_numpy()
        kap = d.kappa_exact_here.to_numpy()
        ell = d.ell.to_numpy()
        return {
            "min(rho_geo, c / E_lin)  [the proposal]": np.minimum(g, cst["min(rho_geo, c / E_lin)  [the proposal]"] / d.E_perp.to_numpy()),
            "c x rho_geo  [one factor for the family]": cst["c x rho_geo  [one factor for the family]"] * g,
            "min(rho_geo, c)  [one radius as a cap]": np.minimum(g, cst["min(rho_geo, c)  [one radius as a cap]"]),
            "min(rho_geo, c sqrt(m3 / M))  [smallest mass alone]": np.minimum(g, cst["min(rho_geo, c sqrt(m3 / M))  [smallest mass alone]"] * np.sqrt(mmin / M)),
            "min(rho_geo, c sqrt(q))  [mass ratio alone]": np.minimum(g, cst["min(rho_geo, c sqrt(q))  [mass ratio alone]"] * np.sqrt(mmin / mmid)),
            "min(rho_geo, c / sqrt(kappa_exact))  [the conversion number alone]": np.minimum(g, cst["min(rho_geo, c / sqrt(kappa_exact))  [the conversion number alone]"] / np.sqrt(kap)),
            "min(rho_geo, c / (E_lin ell))  [excursion in units of the triangle side]": np.minimum(
                g, cst["min(rho_geo, c / (E_lin ell))  [excursion in units of the triangle side]"] / (d.E_perp.to_numpy() * ell)),
            "min(rho_geo, c / E_full)": np.minimum(g, cst["min(rho_geo, c / E_full)"] / d.E_full.to_numpy()),
            "min(rho_geo, c / E_turn)": np.minimum(g, cst["min(rho_geo, c / E_turn)"] / d.E_turn.to_numpy()),
        }
    rv = {}
    for sname in V.SET_ORDER:
        d, Sc = sets[sname]
        base = Sc.stats(d.rho_geo.to_numpy())
        for name, p in rivals(d).items():
            st = Sc.stats(p)
            rv.setdefault(name, {})[sname] = {"orbits changed": int((p < d.rho_geo.to_numpy() * (1 - 1e-12)).sum()), "of": int(len(d)),
                                              "near_right": st["near_right"], "near_pairs": st["near_pairs"], "near_acc": st["near_acc"], "median_x": st["median_x"],
                                              "near_right_before": base["near_right"]}
    for name in rv:
        rv[name]["pooled"] = {"near_right": sum(rv[name][s]["near_right"] for s in V.SET_ORDER), "near_pairs": sum(rv[name][s]["near_pairs"] for s in V.SET_ORDER),
                              "orbits changed": sum(rv[name][s]["orbits changed"] for s in V.SET_ORDER)}
        rv[name]["pooled"]["near_acc"] = rv[name]["pooled"]["near_right"] / rv[name]["pooled"]["near_pairs"]
        rv[name]["c"] = cst[name]
    out["rules without mechanism on the five catalogue sets"] = rv
    V.write_json(V.OUT / "primary.json", out)

    L = ["# Experiment 115: six development sets, six candidates", "",
         "**" + V.BANNER + "** Written by `experiments/115_lagrange_verify/v06_primary.py`. Cap: `capped_radius.rho_capped`, C_E = 1.41, the same "
         "for every base radius. x = log10(measured rho_50 / predicted radius), x < 0: too generous. Each cell: median x / half width / near pairs right "
         "(share); in brackets the number of orbits on which the cap binds. The sixth set is the scoring half of the Lagrange development set (the constant was "
         "tuned on the other half); the pilot orbits and all 55 orbits are shown beside it and are not out of sample.", "",
         "| candidate | " + " | ".join(setnames + ["Lagrange, pilot", "Lagrange, all 55"]) + " | mean of six shares | smallest | pooled, five catalogue sets | sd of six medians |",
         "|---|" + "---|" * (len(setnames) + 6)]
    for cname, e in out["candidates"].items():
        cells = []
        for s in setnames + ["Lagrange, pilot", "Lagrange, all 55"]:
            st = e[s]
            cells.append("%+.2f / %.2f / %d of %d (%.3f)%s" % (st["median_x"], st["half_width"], st["near_right"], st["near_pairs"], st["near_acc"],
                                                               (" [%d]" % st["cap_binds"]) if "min(" in cname else ""))
        sm = e["summary"]
        L.append("| %s | %s | %.3f | %.3f | %.3f | %.3f |" % (cname, " | ".join(cells), sm["mean of the six shares of near pairs right"], sm["smallest of the six"],
                                                           sm["pooled over the five catalogue sets"], sm["sd of the six set medians of x"]))
    L.append("| one radius refitted on each set (C0) | " + " | ".join("%+.2f / %.2f / %d of %d (%.3f)" % (
        c0[s]["median_x"], c0[s]["half_width"], c0[s]["near_right"], c0[s]["near_pairs"], c0[s]["near_acc"]) for s in setnames) + " | - | - | %.3f | - | - | - |" % np.mean(
        [c0[s]["near_acc"] for s in setnames]))
    L += ["", "## Rules with one tuned number and no mechanism, applied unchanged to the five catalogue sets", "",
          "Constants tuned on the Lagrange tuning half (median x = 0 there; `attack.json`). 'Changed': orbits whose radius differs from rho_geo.", "",
          "| rule | c | " + " | ".join(V.SET_ORDER) + " | pooled near pairs right (rho_geo: 535 of 639) | orbits changed (of 307) |", "|---|---|" + "---|" * 7]
    for name, e in rv.items():
        L.append("| %s | %.4g | %s | %d of %d (%.3f) | %d |" % (name, e["c"], " | ".join("%d of %d, %d changed" % (e[s]["near_right"], e[s]["near_pairs"], e[s]["orbits changed"])
                                                                                    for s in V.SET_ORDER),
                                                              e["pooled"]["near_right"], e["pooled"]["near_pairs"], e["pooled"]["near_acc"], e["pooled"]["orbits changed"]))
    (V.OUT / "primary.md").write_text("\n".join(L) + "\n")
    print("\n".join(L))
    print(json.dumps(out["mean of six shares: capped rho_geo minus the candidate (orbits resampled inside each set, %d times)" % N_BOOT], indent=1))


if __name__ == "__main__":
    main()
