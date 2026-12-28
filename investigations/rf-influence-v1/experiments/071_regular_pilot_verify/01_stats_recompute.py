"""Experiment 071, check (3) STATISTICS and part of (4) INTERPRETATION.

    .env/bin/python experiments/071_regular_pilot_verify/01_stats_recompute.py

Recomputes the headline numbers of experiments/070_regular_pilot/README.md from the pilot's RAW
outputs (sample.json, prep.jsonl, neighbours.jsonl, conversion.jsonl, modewise.jsonl,
recheck_*.jsonl) with code that imports nothing from the pilot's folder and does not call
rfi.neighbourhood.classify / share_table / regular_radius. The pilot's assembled orbits.jsonl
and summary.json are read ONLY to compare with, at the end.

No integration is done here. One process, about 1 minute.
Outputs (results/071_regular_pilot_verify/): stats_recompute.json, stats_tables.md.
"""
from __future__ import annotations

import collections
import json
import math
import warnings

warnings.filterwarnings("ignore", category=FutureWarning)     # scikit-learn's renaming of C

import v_common as V  # noqa: E402
from v_common import OUT, PILOT

import numpy as np  # noqa: E402
from scipy import stats  # noqa: E402

STRATA = ("st1", "st2", "st3", "st4", "un1", "un2", "un3", "un4", "un5")
BANDS = (("at most 1e-4", ("st1", "un1")), ("1e-4 to 1e-3", ("st2", "un2")), ("1e-3 to 1e-2", ("st3", "un3")),
         ("above 1e-2", ("st4", "un4", "un5")))
SCORES = ("S0_margin", "S1_resdist", "S2_twist_reach", "S3_nf_radius", "S4_combined", "S5_twist_cond")
SH = {"S0_margin": "S0", "S1_resdist": "S1", "S2_twist_reach": "S2", "S3_nf_radius": "S3", "S4_combined": "S4",
      "S5_twist_cond": "S5"}
N_BOOT = 2000
LADDER = (1e-4, 3e-4, 1e-3, 3e-3, 1e-2)
VARIANTS = {          # name: keyword arguments of v_common.my_label
    "primary": dict(),                                   # drift 1e-7, MEGNO 3, departed on
    "plain": dict(amplification=None),                   # departed off
    "drift_x0.1": dict(drift=1e-8),
    "drift_x10": dict(drift=1e-6),
    "drift_off": dict(drift=None),                       # MEGNO only, departed on (PROTOCOL v1.0 label)
    "drift_off_plain": dict(drift=None, amplification=None),
}


# ---------------------------------------------------------------------------------------------
# per-orbit summaries from the raw neighbour runs
# ---------------------------------------------------------------------------------------------
def share_curve(runs, horizon, **kw):
    """Per ladder index: (n, counts by label, regular share)."""
    out = []
    for j in range(len(LADDER)):
        rs = [r for r in runs if r["rho_index"] == j]
        cnt = collections.Counter(V.my_label(r, horizon, **kw) for r in rs)
        out.append({"n": len(rs), "counts": dict(cnt), "share": cnt.get("regular", 0) / len(rs) if rs else float("nan")})
    return out


def rho50(shares, factor=3.0):
    """(value, code): log-interpolated rho where the share first falls through 1/2; code -1 if it is
    below 1/2 already at the smallest rho (value rho_min / factor), +1 if it never falls through
    1/2 on the ladder (value rho_max * factor)."""
    if shares[0] < 0.5:
        return LADDER[0] / factor, -1
    for i in range(len(shares) - 1):
        a, b = shares[i], shares[i + 1]
        if a >= 0.5 > b:
            w = (a - 0.5) / (a - b)
            return math.exp(math.log(LADDER[i]) + w * (math.log(LADDER[i + 1]) - math.log(LADDER[i]))), 0
    return LADDER[-1] * factor, 1


def bal_acc(y, p, w=None):
    y, p = np.asarray(y, int), np.asarray(p, int)
    w = np.ones(len(y)) if w is None else np.asarray(w, float)
    pos, neg = w[y == 1].sum(), w[y == 0].sum()
    if pos == 0 or neg == 0:
        return float("nan")
    return 0.5 * (w[(y == 1) & (p == 1)].sum() / pos + w[(y == 0) & (p == 0)].sum() / neg)


def table(y, p):
    y, p = np.asarray(y, int), np.asarray(p, int)
    return [int(((p == 1) & (y == 1)).sum()), int(((p == 1) & (y == 0)).sum()),
            int(((p == 0) & (y == 1)).sum()), int(((p == 0) & (y == 0)).sum())]


def boot(stat, groups, tag, n_boot=N_BOOT, stratified=True):
    """Percentile 95 % interval; resampling of ORBITS, inside groups when stratified."""
    rng = V.rng_for("boot", tag)
    groups = np.asarray(groups)
    idx_by = [np.nonzero(groups == g)[0] for g in sorted(set(groups.tolist()))] if stratified else [np.arange(len(groups))]
    vals = []
    for _ in range(n_boot):
        ix = np.concatenate([rng.choice(i, len(i), replace=True) for i in idx_by])
        v = stat(ix)
        if v is not None and np.all(np.isfinite(v)):
            vals.append(v)
    if len(vals) < n_boot / 2:
        return None
    vals = np.array(vals)
    lo, hi = np.quantile(vals, [0.025, 0.975], axis=0)
    return {"lo": lo.tolist() if vals.ndim > 1 else float(lo), "hi": hi.tolist() if vals.ndim > 1 else float(hi),
            "sd": vals.std(axis=0).tolist() if vals.ndim > 1 else float(vals.std()), "usable": len(vals) / n_boot}


def spearman(x, y):
    x, y = np.asarray(x, float), np.asarray(y, float)
    if len(x) < 3 or np.ptp(x) == 0 or np.ptp(y) == 0:
        return float("nan")
    return float(stats.spearmanr(x, y).statistic)


def lobo(X, y, blocks, kind):
    """Leave-one-block-out predictions; features standardised on the training folds."""
    from sklearn.linear_model import LogisticRegression
    from sklearn.neighbors import KNeighborsClassifier
    from sklearn.preprocessing import StandardScaler
    y = np.asarray(y, int)
    pred = np.zeros(len(y), int)
    for b in sorted(set(blocks.tolist())):
        te, tr = blocks == b, blocks != b
        if tr.sum() == 0:
            continue
        if len(set(y[tr].tolist())) < 2:
            pred[te] = int(round(y[tr].mean() + 1e-9))
            continue
        sc = StandardScaler().fit(X[tr])
        m = (LogisticRegression(C=1.0, class_weight="balanced", max_iter=1000) if kind == "logistic"
             else KNeighborsClassifier(n_neighbors=min(3, int(tr.sum()))))
        m.fit(sc.transform(X[tr]), y[tr])
        pred[te] = m.predict(sc.transform(X[te]))
    return pred


# ---------------------------------------------------------------------------------------------
def family(name):
    prep, sample, neigh = V.load_family(name)
    d = V.FAMILIES[name]
    conv = {r["id"]: r for r in V.read_jsonl(d / "conversion.jsonl") if r.get("status") == "ok"}
    mw = collections.defaultdict(list)
    for r in V.read_jsonl(d / "modewise.jsonl"):
        mw[r["orbit"]].append(r)
    pop = sample["population"]
    orbs = []
    for s in sample["sample"]:
        p, runs = prep[s["id"]], neigh.get(s["id"], [])
        o = {"id": s["id"], "stratum": s["stratum"], "draw": s["draw"], "block": s["block"], "S_bin": p["S_bin"],
             "margin": p["label"]["margin"], "verdict": p["label"]["verdict"], "lam_max": p["label"].get("lam_max"),
             "angles": p["label"].get("angles_turns"), "scores": p["scores"], "features": p["features"],
             "twist_status": (p.get("twist") or {}).get("status"), "twist": p.get("twist") or {},
             "n_runs": len(runs), "n_ids": len({r["id"] for r in runs})}
        o["curve"] = {(v, h): share_curve(runs, h, **kw) for v, kw in VARIANTS.items() for h in (1000, 2000)}
        o["runs"] = runs
        c = conv.get(s["id"])
        if c:
            a = np.array(c["rows"])
            rho_of = np.array(LADDER)[a[:, 0].astype(int)]
            k = (a[:, 3] + a[:, 4]) / rho_of ** 2
            o["conv"] = {"kappa_tot": float(k.mean()), "kappa_1": float(np.mean(a[:, 3] / rho_of ** 2)),
                         "kappa_2": float(np.mean(a[:, 4] / rho_of ** 2)), "action_unit": c["action_unit"],
                         "p95_over_p05": float(np.percentile(k, 95) / np.percentile(k, 5)), "rows": c["rows"]}
        o["mw"] = mw.get(s["id"])
        orbs.append(o)
    return {"name": name, "orbs": orbs, "pop": pop, "sample": sample}


def Y(o, variant="primary", horizon=2000, rho_index=0, level=0.9):
    return int(o["curve"][(variant, horizon)][rho_index]["share"] >= level)


def h_regular(fam):
    orbs, pop = fam["orbs"], fam["pop"]
    strata = np.array([o["stratum"] for o in orbs])
    n_in = collections.Counter(strata.tolist())
    w = np.array([pop[s] / n_in[s] for s in strata])
    sbin = np.array([o["S_bin"] for o in orbs])
    out = {"n": len(orbs), "variants": {}}
    spec = {"primary rho=1e-4 N=2000": dict(), "plain rho=1e-4 N=2000": dict(variant="plain"),
            "primary rho=3e-4 N=2000": dict(rho_index=1), "plain rho=3e-4 N=2000": dict(variant="plain", rho_index=1),
            "primary rho=1e-4 N=1000": dict(horizon=1000),
            "drift x0.1": dict(variant="drift_x0.1"), "drift x10": dict(variant="drift_x10"),
            "drift off (MEGNO only, departed on)": dict(variant="drift_off")}
    for key, kw in spec.items():
        y = np.array([Y(o, **kw) for o in orbs])
        v = {"table_S1Y1_S1Y0_S0Y1_S0Y0": table(y, sbin), "n_Y1": int(y.sum()), "n_Y0": int((1 - y).sum()),
             "Y1_by_stratum": {s: int(y[strata == s].sum()) for s in STRATA if (strata == s).any()},
             "accuracy": float((y == sbin).mean())}
        if 0 < y.sum() < len(y):
            v["balanced_accuracy"] = bal_acc(y, sbin)
            v["balanced_accuracy_weighted"] = bal_acc(y, sbin, w)
            v["ci"] = boot(lambda ix: bal_acc(y[ix], sbin[ix]), strata, f"{fam['name']}:{key}:ba")
            v["ci_weighted"] = boot(lambda ix: bal_acc(y[ix], sbin[ix], w[ix]), strata, f"{fam['name']}:{key}:baw")
            v["ci_not_stratified"] = boot(lambda ix: bal_acc(y[ix], sbin[ix]), strata, f"{fam['name']}:{key}:ba:ns",
                                          stratified=False)
        out["variants"][key] = v
    # margin bands, primary
    y = np.array([Y(o) for o in orbs])
    out["bands"] = []
    for text, names in BANDS:
        m = np.isin(strata, names)
        if m.any():
            row = {"band": text, "n": int(m.sum()), "table": table(y[m], sbin[m]), "balanced_accuracy": bal_acc(y[m], sbin[m])}
            if math.isfinite(row["balanced_accuracy"]):
                row["ci"] = boot(lambda ix: bal_acc(y[m][ix], sbin[m][ix]), strata[m], f"{fam['name']}:band:{text}")
            out["bands"].append(row)
    out["agree_by_stratum"] = {s: [int((y[strata == s] == sbin[strata == s]).sum()), int((strata == s).sum()),
                                   *V.wilson(int((y[strata == s] == sbin[strata == s]).sum()), int((strata == s).sum()))]
                               for s in STRATA if (strata == s).any()}
    # baselines (primary outcome)
    if 0 < y.sum() < len(y):
        blocks = np.array([o["block"] for o in orbs])
        f = [o["features"] for o in orbs]
        X4 = np.array([[math.log(a["Tstar"]), a["dmin_over_rmax"], math.log(a["m1_over_m3"]), math.log(a["m2_over_m3"])] for a in f])
        X2 = X4[:, 2:]
        base = {"blocks": {b: [int((blocks == b).sum()), int(y[blocks == b].sum())] for b in sorted(set(blocks.tolist()))},
                "majority": {"accuracy": float((y == int(round(y.mean()))).mean()), "balanced_accuracy": 0.5}}
        for kind, X in (("logistic", X4), ("knn", X2)):
            p = lobo(X, y, blocks, kind)
            b = {"table_P1Y1_P1Y0_P0Y1_P0Y0": table(y, p), "balanced_accuracy": bal_acc(y, p), "accuracy": float((y == p).mean()),
                 "balanced_accuracy_weighted": bal_acc(y, p, w),
                 "ci": boot(lambda ix, p=p: bal_acc(y[ix], p[ix]), strata, f"{fam['name']}:{kind}"),
                 "S_bin_minus": bal_acc(y, sbin) - bal_acc(y, p),
                 "S_bin_minus_ci": boot(lambda ix, p=p: bal_acc(y[ix], sbin[ix]) - bal_acc(y[ix], p[ix]), strata,
                                        f"{fam['name']}:{kind}:diff"),
                 "S_bin_minus_weighted": bal_acc(y, sbin, w) - bal_acc(y, p, w),
                 "S_bin_minus_weighted_ci": boot(lambda ix, p=p: bal_acc(y[ix], sbin[ix], w[ix]) - bal_acc(y[ix], p[ix], w[ix]),
                                                 strata, f"{fam['name']}:{kind}:diffw")}
            # not in the pilot: the baseline REFITTED inside every bootstrap replicate (the pilot keeps the
            # predictions of the one fit fixed, which leaves the baseline's own fitting noise out)
            b["S_bin_minus_ci_refit"] = boot(
                lambda ix, X=X, kind=kind: bal_acc(y[ix], sbin[ix]) - bal_acc(y[ix], lobo(X[ix], y[ix], blocks[ix], kind)),
                strata, f"{fam['name']}:{kind}:refit", n_boot=500)
            base[kind] = b
        out["baselines"] = base
    # the 0 of n cell: exact one-sided 95 % upper bounds
    un = [s for s in STRATA if s.startswith("un") and (strata == s).any()]
    if un:
        n_un = int(sum((strata == s).sum() for s in un))
        k_un = int(sum(y[strata == s].sum() for s in un))
        wsh = np.array([pop[s] for s in un], float)
        wsh /= wsh.sum()
        n_s = np.array([(strata == s).sum() for s in un])
        out["unstable_with_Y1"] = {
            "count": k_un, "n": n_un,
            "upper95_unweighted_if_zero": 1 - 0.05 ** (1 / n_un),
            "family_weights_of_unstable_strata": dict(zip(un, wsh.tolist())),
            # exact bound on the WEIGHTED share when every stratum shows zero: maximise sum w_i p_i
            # subject to prod (1 - p_i)^n_i >= 0.05; with these weights the maximum puts all of it in
            # the heaviest stratum (checked by a grid over two-strata splits below)
            "upper95_weighted_if_zero": float(max(wsh[i] * (1 - 0.05 ** (1 / n_s[i])) for i in range(len(un)))),
            "upper95_weighted_if_zero_n32": float(max(wsh) * (1 - 0.05 ** (1 / 32))),
            "upper95_weighted_if_zero_n64": float(max(wsh) * (1 - 0.05 ** (1 / 64))),
        }
    return out


def sensitivity(fam):
    """The 2 x 2 table under every combination of departed switch, drift test, rho, horizon and level."""
    orbs = fam["orbs"]
    sbin = np.array([o["S_bin"] for o in orbs])
    rows = []
    for variant in ("primary", "plain", "drift_off", "drift_off_plain"):
        for horizon in (1000, 2000):
            for j, rho in enumerate(LADDER):
                for level in (0.5, 0.7, 0.8, 0.9, 0.95, 1.0):
                    y = np.array([Y(o, variant, horizon, j, level) for o in orbs])
                    rows.append({"variant": variant, "horizon": horizon, "rho": rho, "level": level, "table": table(y, sbin),
                                 "balanced_accuracy": bal_acc(y, sbin),
                                 "unstable_Y1_ids": [V.short(o["id"]) for o, yy in zip(orbs, y) if yy == 1 and o["S_bin"] == 0]})
    return rows


def amp_sensitivity(fam):
    """The 2 x 2 table at rho = 1e-4, N = 2000, level 0.9 for several values of the 'departed'
    amplification bound, with the drift test on (pilot) and off (PROTOCOL.md version 1.0)."""
    orbs = fam["orbs"]
    sbin = np.array([o["S_bin"] for o in orbs])
    rows = []
    for dname, drift in (("drift on", 1e-7), ("drift off", None)):
        for amp in (None, 5.0, 10.0, 20.0, 30.0, 50.0, 100.0):
            ys, n_dep = [], 0
            for o in orbs:
                rs = [r for r in o["runs"] if r["rho_index"] == 0]
                labs = [V.my_label(r, 2000, drift=drift, amplification=amp) for r in rs]
                ys.append(int(labs.count("regular") / len(rs) >= 0.9))
            n_dep = sum(V.my_label(r, 2000, drift=drift, amplification=amp) == "departed" for o in orbs for r in o["runs"])
            ys = np.array(ys)
            rows.append({"drift_test": dname, "amplification_bound": amp, "table": table(ys, sbin),
                         "balanced_accuracy": bal_acc(ys, sbin), "departed_labels_all_rho": int(n_dep),
                         "unstable_Y1": [V.short(o["id"]) for o, y in zip(orbs, ys) if y == 1 and o["S_bin"] == 0],
                         "Y1_by_stratum": {s: int(sum(y for o, y in zip(orbs, ys) if o["stratum"] == s)) for s in STRATA}})
    return rows


def extras(fam):
    """Smaller README numbers: exploratory S_reg, rho_50 rank agreement between horizons, outcome
    counts of the mode-wise runs."""
    orbs = fam["orbs"]
    out = {}
    y = np.array([Y(o) for o in orbs])
    sbin = np.array([o["S_bin"] for o in orbs])
    strata = np.array([o["stratum"] for o in orbs])

    def rho_pred(o):
        c, s4 = o.get("conv"), (o["scores"] or {}).get("S4_combined")
        return math.sqrt(s4 * c["action_unit"] / (2 * math.pi * c["kappa_tot"])) if c and s4 else 0.0
    sreg = np.array([int(o["S_bin"] == 1 and rho_pred(o) >= LADDER[0]) for o in orbs])
    if 0 < y.sum() < len(y):
        out["S_reg"] = {"table": table(y, sreg), "balanced_accuracy": bal_acc(y, sreg),
                        "ci": boot(lambda ix: bal_acc(y[ix], sreg[ix]), strata, f"{fam['name']}:sreg"),
                        "minus_S_bin": bal_acc(y, sreg) - bal_acc(y, sbin),
                        "minus_S_bin_ci": boot(lambda ix: bal_acc(y[ix], sreg[ix]) - bal_acc(y[ix], sbin[ix]), strata, f"{fam['name']}:sreg-sbin")}
    st = [o for o in orbs if o["S_bin"] == 1]
    a = [rho50([c["share"] for c in o["curve"][("primary", 1000)]])[0] for o in st]
    b = [rho50([c["share"] for c in o["curve"][("primary", 2000)]])[0] for o in st]
    out["rho50_spearman_N1000_vs_N2000"] = spearman(a, b)
    mwl = collections.Counter(V.my_label(r, 2000) for o in orbs if o.get("mw") for r in o["mw"])
    out["modewise_labels"] = dict(mwl)
    out["modewise_orbits"] = int(sum(bool(o.get("mw")) for o in orbs))
    flips = collections.Counter()
    for o in st:
        for r in o["runs"]:
            a_, b_ = V.my_label(r, 1000) == "regular", V.my_label(r, 2000) == "regular"
            flips[(r["rho_index"], "n")] += 1
            flips[(r["rho_index"], "flip")] += a_ != b_
    out["flip_rate_by_rho_linearly_stable"] = [flips[(j, "flip")] / flips[(j, "n")] for j in range(len(LADDER))]
    return out


def graded(fams):
    """Spearman of each score with rho_50 (and variants), linearly stable orbits with twist ok."""
    out = {}
    rows_all = []
    for fam in fams:
        for o in fam["orbs"]:
            if o["S_bin"] == 1 and o["twist_status"] == "ok":
                rows_all.append((fam["name"], o))
    for name in [f["name"] for f in fams] + ["pooled"]:
        rows = [(f, o) for f, o in rows_all if name in ("pooled", f)]
        if len(rows) < 4:
            continue
        grp = np.array([f for f, _ in rows])
        S = {s: np.array([o["scores"][s] for _, o in rows], float) for s in SCORES}
        blk = {"n": len(rows), "targets": {}}
        targets = {"rho50 primary N=2000": ("primary", 2000), "rho50 plain N=2000": ("plain", 2000),
                   "rho50 primary N=1000": ("primary", 1000), "rho50 drift x0.1": ("drift_x0.1", 2000),
                   "rho50 drift x10": ("drift_x10", 2000), "rho50 drift off": ("drift_off", 2000)}
        for tname, (variant, h) in targets.items():
            rc = [rho50([c["share"] for c in o["curve"][(variant, h)]]) for _, o in rows]
            y = np.array([r[0] for r in rc])
            codes = collections.Counter(r[1] for r in rc)
            t = {"censoring_inside_below_above": [codes.get(0, 0), codes.get(-1, 0), codes.get(1, 0)], "spearman": {}, "difference": {}}
            for s in SCORES:
                t["spearman"][SH[s]] = {"rho": spearman(S[s], y),
                                        "ci": boot(lambda ix, s=s: spearman(S[s][ix], y[ix]), grp, f"{name}:{tname}:{s}")}
            for a, b in (("S2_twist_reach", "S0_margin"), ("S3_nf_radius", "S0_margin"), ("S4_combined", "S0_margin"),
                         ("S2_twist_reach", "S1_resdist")):
                t["difference"][f"{SH[a]}-{SH[b]}"] = {
                    "value": spearman(S[a], y) - spearman(S[b], y),
                    "ci": boot(lambda ix, a=a, b=b: spearman(S[a][ix], y[ix]) - spearman(S[b][ix], y[ix]), grp,
                               f"{name}:{tname}:{a}-{b}")}
            if tname == "rho50 primary N=2000":
                # not in the pilot: how much of the rank correlation is carried by the censored block
                unc = np.array([r[1] == 0 for r in rc])
                t["uncensored_only"] = {"n": int(unc.sum()), **{SH[s]: spearman(S[s][unc], y[unc]) for s in SCORES}}
                cens = np.array([r[1] for r in rc])
                t["kendall_tau_b"] = {SH[s]: float(stats.kendalltau(S[s], y).statistic) for s in SCORES}
                t["spearman_with_censoring_code_only"] = {SH[s]: spearman(S[s], cens) for s in SCORES}
            blk["targets"][tname] = t
        # mean share over the ladder as the target
        ms = np.array([np.mean([c["share"] for c in o["curve"][("primary", 2000)]]) for _, o in rows])
        blk["mean_share"] = {SH[s]: spearman(S[s], ms) for s in SCORES}
        blk["mean_share"]["S4-S0"] = {"value": spearman(S["S4_combined"], ms) - spearman(S["S0_margin"], ms),
                                      "ci": boot(lambda ix: spearman(S["S4_combined"][ix], ms[ix]) - spearman(S["S0_margin"][ix], ms[ix]),
                                                 grp, f"{name}:meanshare")}
        blk["S0_vs_S1"] = spearman(S["S0_margin"], S["S1_resdist"])
        blk["p95_over_p05_kappa_median"] = float(np.median([o["conv"]["p95_over_p05"] for _, o in rows if o.get("conv")]))
        blk["kappa_tot_min_max"] = [float(min(o["conv"]["kappa_tot"] for _, o in rows if o.get("conv"))),
                                    float(max(o["conv"]["kappa_tot"] for _, o in rows if o.get("conv")))]
        out[name] = blk
    return out


def a50_I1(o):
    r, code = rho50([c["share"] for c in o["curve"][("primary", 2000)]])
    if code != 0 or not o.get("conv"):
        return None
    return 2 * math.pi * o["conv"]["kappa_tot"] * r ** 2 / o["conv"]["action_unit"]


def a50_I2(o):
    """Per-neighbour actions, logistic curve of 'regular' against log10 A; midpoint; None when it
    is not inside the sampled actions or regularity does not fall with A (the pilot's rule)."""
    from sklearn.linear_model import LogisticRegression
    if not o.get("conv"):
        return None
    lab = {(r["rho_index"], r["k"]): V.my_label(r, 2000) == "regular" for r in o["runs"]}
    xs, ys = [], []
    for j, k, _, z1, z2, _ in o["conv"]["rows"]:
        a = 2 * math.pi * (z1 + z2) / o["conv"]["action_unit"]
        if (int(j), int(k)) in lab and a > 0:
            xs.append(math.log10(a))
            ys.append(int(lab[(int(j), int(k))]))
    xs, ys = np.array(xs), np.array(ys)
    if len(xs) == 0 or ys.all() or not ys.any():
        return None
    m = LogisticRegression(C=1000.0, max_iter=2000).fit(xs[:, None], ys)
    c1, c0 = float(m.coef_[0, 0]), float(m.intercept_[0])
    if c1 >= 0:
        return None
    x50 = -c0 / c1
    if x50 > xs.max() or x50 < xs.min():
        return None
    return 10 ** x50


def a50_M(o):
    """Mode-wise draw: per type, share per rung; A_50 where the share first falls through 1/2
    (log interpolation in the nominal rho, action proportional to rho^2); smallest over types."""
    if not o.get("mw"):
        return None
    best = None
    for typ in ("mode1", "mode2", "mixed"):
        sel = [r for r in o["mw"] if r["type"] == typ and r.get("status") != "error"]
        if not sel:
            continue
        shares, acts = [], []
        for j in range(len(LADDER)):
            rs = [r for r in sel if r["rho_index"] == j]
            shares.append(sum(V.my_label(r, 2000) == "regular" for r in rs) / len(rs))
            acts.append(float(np.mean([r["A1"] + r["A2"] for r in rs])))
        r50, code = rho50(shares)
        if code == 0:
            a = acts[0] * (r50 / LADDER[0]) ** 2
            best = a if best is None else min(best, a)
    return best


def calibration(fam):
    rows = [o for o in fam["orbs"] if o["S_bin"] == 1 and o["twist_status"] == "ok"]
    out = {}
    for est, fn in (("I1", a50_I1), ("I2", a50_I2), ("M", a50_M)):
        vals = [(o, fn(o)) for o in rows]
        for s in ("S2_twist_reach", "S3_nf_radius", "S4_combined"):
            sub = [(o["scores"][s], a) for o, a in vals if a and o["scores"].get(s)]
            if len(sub) < 4:
                out[f"{SH[s]}~{est}"] = {"n": len(sub)}
                continue
            x, y = np.log10([a for a, _ in sub]), np.log10([b for _, b in sub])
            b, a = np.polyfit(x, y, 1)

            def fit(ix, x=x, y=y):
                if np.ptp(x[ix]) == 0:
                    return None
                return np.array(np.polyfit(x[ix], y[ix], 1))
            ci = boot(fit, np.zeros(len(x), int), f"{fam['name']}:cal:{s}:{est}")
            out[f"{SH[s]}~{est}"] = {"n": len(sub), "slope": float(b), "intercept": float(a),
                                     "slope_ci": [ci["lo"][0], ci["hi"][0]] if ci else None,
                                     "median_log10_A50_over_S": float(np.median(y - x))}
    return out


def convergence(fam):
    orbs = fam["orbs"]
    out = {"by_stratum": {}}
    tot = collections.Counter()
    for s in STRATA:
        c = collections.Counter()
        for o in orbs:
            if o["stratum"] != s:
                continue
            for r in o["runs"]:
                a, b = V.my_label(r, 1000) == "regular", V.my_label(r, 2000) == "regular"
                c["n"] += 1
                c["reg_to_not"] += a and not b
                c["not_to_reg"] += b and not a
        if c["n"]:
            out["by_stratum"][s] = dict(c)
            tot.update(c)
    out["all"] = dict(tot)
    y1, y2 = [Y(o, horizon=1000) for o in orbs], [Y(o) for o in orbs]
    out["Y_flips_0_to_1"] = [V.short(o["id"]) for o, a, b in zip(orbs, y1, y2) if a == 0 and b == 1]
    out["Y_flips_1_to_0"] = [V.short(o["id"]) for o, a, b in zip(orbs, y1, y2) if a == 1 and b == 0]
    # outcome counts over all isotropic neighbours
    out["labels_N2000_primary"] = dict(collections.Counter(V.my_label(r, 2000) for o in orbs for r in o["runs"]))
    out["labels_N2000_plain"] = dict(collections.Counter(V.my_label(r, 2000, amplification=None) for o in orbs for r in o["runs"]))
    out["max_energy_err"] = float(max(r.get("energy_err", 0.0) for o in orbs for r in o["runs"]))
    # tolerance re-check: same neighbours at tolerance 1e-15
    d = V.FAMILIES[fam["name"]]
    base = {(r["orbit"], r["rho_index"], r["k"]): r for o in orbs for r in o["runs"]}
    n = flips = anych = 0
    for r in V.read_jsonl(d / "recheck_tol.jsonl"):
        a = base.get((r["orbit"], r["rho_index"], r["k"]))
        if a is None:
            continue
        la, lb = V.my_label(a, 2000), V.my_label(r, 2000)
        n += 1
        flips += (la == "regular") != (lb == "regular")
        anych += la != lb
    out["recheck_tol"] = {"n": n, "flips_regular_vs_not": flips, "any_label_change": anych}
    mp = V.read_jsonl(d / "recheck_mp.jsonl")
    ref = {(r["orbit"], r["rho_index"], r["k"]): r for r in mp if "|mpref|" in r["id"]}
    n = flips = anych = 0
    for r in mp:
        if "|mp|" in r["id"]:
            a = ref.get((r["orbit"], r["rho_index"], r["k"]))
            if a is not None:
                la, lb = V.my_label(a, 500), V.my_label(r, 500)
                n += 1
                flips += (la == "regular") != (lb == "regular")
                anych += la != lb
    out["recheck_mp"] = {"n": n, "flips_regular_vs_not": flips, "any_label_change": anych}
    return out


def disagreements(fam):
    out = []
    for o in fam["orbs"]:
        if o["S_bin"] != Y(o):
            c = o["curve"][("primary", 2000)][0]["counts"]
            om = (o["twist"].get("omega") or o["angles"] or [None])[0]
            conv, s4 = o.get("conv"), o["scores"].get("S4_combined")
            alive = [r for r in o["runs"] if r["rho_index"] == 0 and r["horizons"].get("2000", {}).get("alive")]
            d_only = sum(r["horizons"]["2000"]["drift"] > 1e-7 and r["horizons"]["2000"]["megno"] <= 3.0 for r in alive)
            m_flag = sum(r["horizons"]["2000"]["megno"] > 3.0 for r in alive)
            out.append({
                "orbit": V.short(o["id"]), "stratum": o["stratum"], "margin": o["margin"],
                "share_N1000": o["curve"][("primary", 1000)][0]["share"], "share_N2000": o["curve"][("primary", 2000)][0]["share"],
                "counts_reg_dep_flag_esc_close": [c.get(k, 0) for k in ("regular", "departed", "chaotic", "escape", "close")],
                "share_drift_x10": o["curve"][("drift_x10", 2000)][0]["share"],
                "share_drift_off": o["curve"][("drift_off", 2000)][0]["share"],
                "slow_angle": om, "slow_periods_in_half_window": 1000 * om if om else None,
                "S4_as_rho": math.sqrt(s4 * conv["action_unit"] / (2 * math.pi * conv["kappa_tot"])) if conv and s4 else None,
                "flag_drift_only": int(d_only), "flag_megno": int(m_flag)})
    return out


def main():
    fams = [family("roadmap_case2"), family("roadmap_case1")]
    res = {"integrity": {}, "h_regular": {}, "sensitivity": {}, "calibration": {}, "convergence": {}, "disagreements": {}}
    for fam in fams:
        n = fam["name"]
        res["integrity"][n] = {
            "orbits": len(fam["orbs"]), "runs_per_orbit": sorted(set(o["n_runs"] for o in fam["orbs"])),
            "duplicate_run_ids": int(sum(o["n_runs"] - o["n_ids"] for o in fam["orbs"])),
            "error_runs": int(sum(r.get("status") == "error" for o in fam["orbs"] for r in o["runs"])),
            "S_bin": dict(collections.Counter(o["S_bin"] for o in fam["orbs"])),
            "verdicts": dict(collections.Counter(o["verdict"] for o in fam["orbs"])),
            "twist_status_of_S_bin_1": dict(collections.Counter(o["twist_status"] for o in fam["orbs"] if o["S_bin"] == 1)),
            "population": fam["pop"]}
        res["h_regular"][n] = h_regular(fam)
        res["sensitivity"][n] = sensitivity(fam)
        res.setdefault("amp_sensitivity", {})[n] = amp_sensitivity(fam)
        res.setdefault("extras", {})[n] = extras(fam)
        res["calibration"][n] = calibration(fam)
        res["convergence"][n] = convergence(fam)
        res["disagreements"][n] = disagreements(fam)
    res["h_graded"] = graded(fams)
    V.write_json(OUT / "stats_recompute.json", res)

    # ---- comparison with the pilot's own summary (read only here) ----
    summ = json.loads((PILOT / "analysis" / "summary.json").read_text())
    res["pilot_summary_keys"] = list(summ.keys())
    V.write_json(OUT / "stats_recompute.json", res)
    print("written", OUT / "stats_recompute.json")
    hr = res["h_regular"]["roadmap_case2"]
    for k, v in hr["variants"].items():
        print(k, v["table_S1Y1_S1Y0_S0Y1_S0Y0"], {a: (round(b, 4) if isinstance(b, float) else b) for a, b in v.items()
                                               if a in ("balanced_accuracy", "balanced_accuracy_weighted", "accuracy")},
              "ci", v.get("ci"), "ciw", v.get("ci_weighted"))


if __name__ == "__main__":
    main()
