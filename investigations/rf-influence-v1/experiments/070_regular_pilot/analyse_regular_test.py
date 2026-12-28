"""Experiment 070: analysis of the outputs of run_regular_test.py (reads nothing else).

    .env/bin/python experiments/070_regular_pilot/analyse_regular_test.py \
        --config experiments/070_regular_pilot/config_pilot.json \
        --out results/070_regular_pilot/analysis  RUN_DIR [RUN_DIR ...]

Each RUN_DIR is an output folder of run_regular_test.py (one family). No integration is done
here. Outputs in --out: summary.json (every number), tables.md (every table), orbit_table.csv
(one row per sampled orbit), fig_*.png.

Sections (letters as in the task): (a) H-regular, (b) H-graded, (c) O1 x O3 by margin stratum
with the list of disagreements, (d) convergence, then cost and planning numbers.
All intervals are percentile bootstrap intervals over ORBITS (resampled inside margin strata,
and inside families when families are pooled). They are not the protocol's "resampling of whole
families": one run holds one family.
"""
from __future__ import annotations

import argparse
import collections
import csv
import json
import math
import pathlib
import warnings

import pilot_lib as pl

import numpy as np  # noqa: E402
from scipy import stats  # noqa: E402

from rfi import neighbourhood as nb  # noqa: E402

warnings.filterwarnings("ignore", category=FutureWarning)     # scikit-learn's renaming of C

SCORE_SHORT = {"S0_margin": "S0", "S1_resdist": "S1", "S2_twist_reach": "S2", "S3_nf_radius": "S3",
               "S4_combined": "S4", "S5_twist_cond": "S5"}
BANDS = (("|margin| <= 1e-4", ("st1", "un1")), ("1e-4 to 1e-3", ("st2", "un2")), ("1e-3 to 1e-2", ("st3", "un3")),
         ("above 1e-2", ("st4", "un4", "un5")))


# ---------------------------------------------------------------------------------------------
# small tools
# ---------------------------------------------------------------------------------------------
def fmt(x, nd=3):
    if x is None or (isinstance(x, float) and not math.isfinite(x)):
        return "-"
    if isinstance(x, (int, np.integer)):
        return str(int(x))
    ax = abs(x)
    if ax != 0 and (ax < 1e-3 or ax >= 1e4):
        return f"{x:.{max(nd - 1, 1)}e}"
    return f"{x:.{nd}f}"


def ci(v):
    return "-" if v is None or v[0] is None else f"[{fmt(v[0], 2)}, {fmt(v[1], 2)}]"


def md_table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out) + "\n"


def bal_acc(y, p, w=None):
    """Balanced accuracy (mean of the two class recalls) and the 2 x 2 counts. NaN if a class of
    y is absent."""
    y, p = np.asarray(y, dtype=int), np.asarray(p, dtype=int)
    w = np.ones(len(y)) if w is None else np.asarray(w, dtype=float)
    pos, neg = w[y == 1].sum(), w[y == 0].sum()
    tp, tn = w[(y == 1) & (p == 1)].sum(), w[(y == 0) & (p == 0)].sum()
    if pos == 0 or neg == 0:
        return float("nan")
    return float(0.5 * (tp / pos + tn / neg))


def confusion(y, p):
    y, p = np.asarray(y, dtype=int), np.asarray(p, dtype=int)
    return {"S1_Y1": int(((p == 1) & (y == 1)).sum()), "S1_Y0": int(((p == 1) & (y == 0)).sum()),
            "S0_Y1": int(((p == 0) & (y == 1)).sum()), "S0_Y0": int(((p == 0) & (y == 0)).sum())}


def boot_indices(groups, n_boot, rng):
    """Resampling of items inside each group (stratified bootstrap)."""
    groups = np.asarray(groups)
    idx_by = [np.nonzero(groups == g)[0] for g in sorted(set(groups.tolist()))]
    for _ in range(n_boot):
        yield np.concatenate([rng.choice(ix, len(ix), replace=True) for ix in idx_by])


def boot_ci(stat, groups, acfg, tag):
    """Percentile interval of stat(index array). Returns (lo, hi, sd, share of replicates usable)."""
    rng = pl.stable_rng(acfg["bootstrap_seed"], tag)
    vals = []
    nb_ = int(acfg["bootstrap_n"])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for ix in boot_indices(groups, nb_, rng):
            v = stat(ix)
            if v is not None and np.all(np.isfinite(v)):
                vals.append(v)
    if len(vals) < 0.5 * nb_:
        return None, None, None, len(vals) / nb_
    a = (1 - acfg["interval"]) / 2
    vals = np.array(vals)
    lo, hi = np.quantile(vals, [a, 1 - a], axis=0)
    if vals.ndim > 1:                       # vector statistic: lists per component
        return (lo.tolist(), hi.tolist(), vals.std(axis=0).tolist(), len(vals) / nb_)
    return (float(lo), float(hi), float(vals.std()), len(vals) / nb_)


def spearman(x, y):
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    if len(x) < 3 or np.ptp(x) == 0 or np.ptp(y) == 0:
        return float("nan")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return float(stats.spearmanr(x, y).statistic)


# ---------------------------------------------------------------------------------------------
# loading
# ---------------------------------------------------------------------------------------------
def load_run(d, cfg):
    d = pathlib.Path(d)
    used = json.loads((d / "config_used.json").read_text())
    run = {"dir": str(d), "name": f"{used['source']}/{used['subset']}", "short": used["subset"], "used": used,
           "sample": json.loads((d / "sample.json").read_text()),
           "labels_summary": json.loads((d / "labels_summary.json").read_text()),
           "orbits": pl.read_jsonl(d / "orbits.jsonl"), "stages": pl.read_jsonl(d / "stages.jsonl")}
    neigh = collections.defaultdict(list)
    for r in pl.read_jsonl(d / "neighbours.jsonl"):
        neigh[r["orbit"]].append(r)
    run["neigh"] = neigh
    run["conv"] = {r["id"]: r for r in pl.read_jsonl(d / "conversion.jsonl") if r.get("status") == "ok"}
    mw = collections.defaultdict(list)
    for r in pl.read_jsonl(d / "modewise.jsonl"):
        mw[r["orbit"]].append(r)
    run["mw"] = mw
    run["recheck_tol"] = pl.read_jsonl(d / "recheck_tol.jsonl")
    run["recheck_mp"] = pl.read_jsonl(d / "recheck_mp.jsonl")
    run["config_matches"] = used["config"] == cfg
    for o in run["orbits"]:
        o["family"] = run["short"]
    return run


def usable(o):
    return o.get("prep_status") == "ok" and (o.get("o3") or {}).get("complete")


# ---------------------------------------------------------------------------------------------
# (a) H-regular
# ---------------------------------------------------------------------------------------------
def outcome(o, variant):
    b = o["o3"]
    return {"primary": b["primary"]["Y"], "plain": b["plain"]["Y"], "primary_next_rho": b["primary"]["Y_next"],
            "plain_next_rho": b["plain"]["Y_next"], "primary_check_horizon": b["primary_check_horizon"]["Y"],
            "plain_check_horizon": b["plain_check_horizon"]["Y"]}[variant]


def features(o, names):
    f = o["features"]
    vals = {"log_Tstar": math.log(f["Tstar"]), "dmin_over_rmax": f["dmin_over_rmax"],
            "log_m1_over_m3": math.log(f["m1_over_m3"]), "log_m2_over_m3": math.log(f["m2_over_m3"])}
    return [vals[n] for n in names]


def lobo_predictions(orbs, y, bcfg):
    """Leave-one-block-out predictions of Y by the two baselines that use no linearised equation."""
    from sklearn.linear_model import LogisticRegression
    from sklearn.neighbors import KNeighborsClassifier
    from sklearn.preprocessing import StandardScaler
    blocks = np.array([o["block"] for o in orbs])
    y = np.asarray(y, dtype=int)
    preds = {"logistic": np.zeros(len(y), dtype=int), "knn": np.zeros(len(y), dtype=int)}
    notes = []
    for b in sorted(set(blocks.tolist())):
        te, tr = blocks == b, blocks != b
        if tr.sum() == 0:
            notes.append(f"block {b}: no training orbit")
            continue
        maj = int(round(y[tr].mean() + 1e-9))
        for name in ("logistic", "knn"):
            X = np.array([features(o, bcfg[name]["features"]) for o in orbs])
            if len(set(y[tr].tolist())) < 2:
                preds[name][te] = maj
                notes.append(f"block {b}, {name}: one class in training, majority used")
                continue
            sc = StandardScaler().fit(X[tr])
            if name == "logistic":
                m = LogisticRegression(C=bcfg[name]["C"], class_weight=bcfg[name]["class_weight"], max_iter=1000)
            else:
                m = KNeighborsClassifier(n_neighbors=min(int(bcfg[name]["k"]), int(tr.sum())))
            m.fit(sc.transform(X[tr]), y[tr])
            preds[name][te] = m.predict(sc.transform(X[te]))
    return preds, sorted(set(notes))


def h_regular(run, cfg):
    acfg = cfg["analysis"]
    orbs = [o for o in run["orbits"] if usable(o)]
    res = {"n_usable": len(orbs), "n_sampled": len(run["orbits"]),
           "not_usable": [o["id"] for o in run["orbits"] if not usable(o)], "variants": {}}
    if not orbs:
        return res
    pop = run["sample"]["population"]
    strata = np.array([o["stratum"] for o in orbs])
    n_in = collections.Counter(strata.tolist())
    w = np.array([pop[s] / n_in[s] for s in strata])
    sbin = np.array([o["S_bin"] for o in orbs])
    verdict = np.array([o["label"]["verdict"] for o in orbs])
    res["undecided_in_sample"] = int((verdict == "undecided").sum())
    for variant in ("primary", "plain", "primary_next_rho", "plain_next_rho", "primary_check_horizon"):
        y = np.array([outcome(o, variant) for o in orbs])
        v = {"table": confusion(y, sbin), "n_Y1": int(y.sum()), "n_Y0": int((1 - y).sum()),
             "balanced_accuracy": bal_acc(y, sbin), "balanced_accuracy_population_weighted": bal_acc(y, sbin, w),
             "accuracy": float((y == sbin).mean()), "accuracy_population_weighted": float(np.average(y == sbin, weights=w))}
        tag = f"{run['name']}:{variant}"
        v["balanced_accuracy_ci"] = boot_ci(lambda ix: bal_acc(y[ix], sbin[ix]), strata, acfg, tag + ":ba")
        v["balanced_accuracy_population_weighted_ci"] = boot_ci(lambda ix: bal_acc(y[ix], sbin[ix], w[ix]), strata,
                                                               acfg, tag + ":baw")
        # undecided three ways (S_bin itself is the sign of the margin)
        und = verdict == "undecided"
        v["undecided_three_ways"] = {
            "removed": bal_acc(y[~und], sbin[~und]) if (~und).any() else None,
            "counted_stable": bal_acc(y, np.where(und, 1, sbin)), "counted_unstable": bal_acc(y, np.where(und, 0, sbin))}
        # per stratum (S_bin is constant inside a stratum, so balanced accuracy is not defined there)
        v["by_stratum"] = []
        for s in cfg["sample"]["strata"]:
            m = strata == s["name"]
            if not m.any():
                v["by_stratum"].append({"stratum": s["name"], "n": 0})
                continue
            agree = int((y[m] == sbin[m]).sum())
            lo, hi = nb.wilson(agree, int(m.sum()))
            v["by_stratum"].append({"stratum": s["name"], "n": int(m.sum()), "S_bin_1": int(sbin[m].sum()),
                                    "Y_1": int(y[m].sum()), "agree": agree, "agree_rate": agree / int(m.sum()),
                                    "agree_wilson": [lo, hi]})
        v["by_margin_band"] = []
        for text, names in BANDS:
            m = np.isin(strata, names)
            row = {"band": text, "n": int(m.sum())}
            if m.any():
                row.update({"table": confusion(y[m], sbin[m]), "balanced_accuracy": bal_acc(y[m], sbin[m])})
                if math.isfinite(row["balanced_accuracy"]):
                    row["balanced_accuracy_ci"] = boot_ci(lambda ix: bal_acc(y[m][ix], sbin[m][ix]), strata[m], acfg,
                                                          tag + ":band:" + text)
            v["by_margin_band"].append(row)
        # baselines
        if 0 < y.sum() < len(y):
            maj = int(round(y.mean() + 1e-9))
            preds, notes = lobo_predictions(orbs, y, acfg["baselines"])
            base = {"majority": {"prediction": maj, "balanced_accuracy": 0.5, "accuracy": float((y == maj).mean())}}
            for name, p in preds.items():
                base[name] = {"table": confusion(y, p), "balanced_accuracy": bal_acc(y, p),
                              "balanced_accuracy_population_weighted": bal_acc(y, p, w),
                              "S_bin_minus_baseline_population_weighted": bal_acc(y, sbin, w) - bal_acc(y, p, w),
                              "S_bin_minus_baseline_population_weighted_ci": boot_ci(
                                  lambda ix, p=p: bal_acc(y[ix], sbin[ix], w[ix]) - bal_acc(y[ix], p[ix], w[ix]), strata,
                                  acfg, tag + ":diffw:" + name),
                              "accuracy": float((y == p).mean()),
                              "balanced_accuracy_ci": boot_ci(lambda ix, p=p: bal_acc(y[ix], p[ix]), strata, acfg,
                                                              tag + ":" + name),
                              "S_bin_minus_baseline": bal_acc(y, sbin) - bal_acc(y, p),
                              "S_bin_minus_baseline_ci": boot_ci(
                                  lambda ix, p=p: bal_acc(y[ix], sbin[ix]) - bal_acc(y[ix], p[ix]), strata, acfg,
                                  tag + ":diff:" + name)}
            base["notes"] = notes
            base["blocks"] = dict(collections.Counter(o["block"] for o in orbs))
            base["blocks_Y1"] = dict(collections.Counter(o["block"] for o, yy in zip(orbs, y) if yy == 1))
            v["baselines"] = base
        else:
            v["baselines"] = {"note": "one outcome class only: balanced accuracy and baselines are not defined"}
        res["variants"][variant] = v
    # sensitivity to the drift threshold (one decade either side), primary outcome
    res["drift_sensitivity"] = {}
    hp = cfg["o3"]["primary_horizon"]
    for f in [1.0] + list(acfg["drift_variants"]) + [math.inf]:
        ys = np.array([pl.summarise_orbit(run["neigh"][o["id"]], hp, pl.thresholds(cfg, True, f), cfg)["Y"] for o in orbs])
        res["drift_sensitivity"]["off (MEGNO only)" if f == math.inf else str(f)] = {
            "table": confusion(ys, sbin), "balanced_accuracy": bal_acc(ys, sbin), "n_Y1": int(ys.sum()),
            "Y1_by_stratum": {s["name"]: int(sum(y for y, o in zip(ys, orbs) if o["stratum"] == s["name"]))
                              for s in cfg["sample"]["strata"]}}
    # EXPLORATORY (not one of the two hypotheses): a yes/no rule built from the graded score with no
    # free number: S_reg = [S_bin = 1, twist computable, and S4 converted to the O3 norm with the
    # orbit's mean factor kappa_tot is at least the smallest rho of the ladder].
    rho0 = cfg["o3"]["rho_ladder"][0]
    sreg = np.array([int(o["S_bin"] == 1 and (rho_pred(o, "S4_combined") or 0.0) >= rho0) for o in orbs])
    yp = np.array([outcome(o, "primary") for o in orbs])
    res["exploratory_S_reg"] = {"table": confusion(yp, sreg), "balanced_accuracy": bal_acc(yp, sreg),
                                "balanced_accuracy_ci": boot_ci(lambda ix: bal_acc(yp[ix], sreg[ix]), strata, acfg,
                                                                f"{run['name']}:sreg"),
                                "S_reg_minus_S_bin": bal_acc(yp, sreg) - bal_acc(yp, sbin),
                                "S_reg_minus_S_bin_ci": boot_ci(
                                    lambda ix: bal_acc(yp[ix], sreg[ix]) - bal_acc(yp[ix], sbin[ix]), strata, acfg,
                                    f"{run['name']}:sreg-sbin"),
                                "by_stratum": {s["name"]: [int(sreg[strata == s["name"]].sum()), int(yp[strata == s["name"]].sum()),
                                                           int((sreg[strata == s["name"]] == yp[strata == s["name"]]).sum())]
                                               for s in cfg["sample"]["strata"] if (strata == s["name"]).any()}}
    return res


def rho_pred(o, score, kappa="kappa_tot"):
    """A predicted action (S2, S3 or S4, scale-free) converted to the O3 norm with the orbit's own
    mean conversion factor: rho = sqrt(S U / (2 pi kappa)). None without twist or conversion."""
    c, v = o.get("conversion") or {}, (o.get("scores") or {}).get(score)
    if not v or not c.get(kappa):
        return None
    return math.sqrt(v * c["action_unit"] / (2 * math.pi * c[kappa]))


# ---------------------------------------------------------------------------------------------
# (b) H-graded
# ---------------------------------------------------------------------------------------------
def a50_isotropic_mean(o, cfg, which="primary", kappa="kappa_tot"):
    """I1: A_50 = 2 pi kappa rho_50^2 / U, kappa = mean over the orbit's isotropic draw of
    |z|^2 / rho^2 (kappa_tot: both modes; kappa_1, kappa_2: one mode). None when rho_50 is
    censored or no conversion exists."""
    c = o.get("conversion") or {}
    r50, code = pl.rho50_coded(o["o3"][which], cfg)
    if code != 0 or kappa not in c:
        return None
    return 2 * math.pi * c[kappa] * r50 ** 2 / c["action_unit"]


def a50_pooled(o, run, cfg, mode=None):
    """I2: every isotropic neighbour of the orbit has its own first-order action
    A = 2 pi (|z_1|^2 + |z_2|^2) / U (mode None) or 2 pi |z_mode|^2 / U. A logistic curve
    P(regular) = 1 / (1 + exp(-(c0 + c1 log10 A))) is fitted to all neighbours of the ladder;
    A_50 = 10^(-c0 / c1). Returns (A_50 or None, code, n): code 0 fitted with c1 < 0; +1 all
    regular, or fitted midpoint above the largest sampled A (A_50 above it, returned as that A);
    -1 none regular, or midpoint below the smallest sampled A; 2 regularity does not fall with A
    (c1 >= 0): no estimate."""
    from sklearn.linear_model import LogisticRegression
    c = run["conv"].get(o["id"])
    if not c:
        return None, None, 0
    thr = pl.thresholds(cfg, True)
    lab = {(r["rho_index"], r["k"]): nb.classify(r, cfg["o3"]["primary_horizon"], thr) == "regular"
           for r in run["neigh"][o["id"]]}
    xs, ys = [], []
    for j, k, _, z1, z2, _ in c["rows"]:
        key = (int(j), int(k))
        if key in lab:
            a = 2 * math.pi * ((z1 + z2) if mode is None else (z1, z2)[mode]) / c["action_unit"]
            if a > 0:
                xs.append(math.log10(a))
                ys.append(int(lab[key]))
    xs, ys = np.array(xs), np.array(ys)
    if len(xs) == 0:
        return None, None, 0
    if ys.all():
        return float(10 ** xs.max()), 1, len(xs)
    if not ys.any():
        return float(10 ** xs.min()), -1, len(xs)
    m = LogisticRegression(C=1.0 / cfg["analysis"]["pooled_logistic_ridge"], max_iter=2000).fit(xs[:, None], ys)
    c1, c0 = float(m.coef_[0, 0]), float(m.intercept_[0])
    if c1 >= 0:
        return None, 2, len(xs)
    x50 = -c0 / c1
    if x50 > xs.max():                      # the fitted midpoint lies outside the sampled actions:
        return float(10 ** xs.max()), 1, len(xs)      # an extrapolation, reported as censored
    if x50 < xs.min():
        return float(10 ** xs.min()), -1, len(xs)
    return float(10 ** x50), 0, len(xs)


def modewise_summary(o, run, cfg):
    """M: neighbours placed along normal modes. Per type: share per rung, the exact action of
    each rung, and A_50 by log interpolation where the share first falls through 1/2."""
    rs = run["mw"].get(o["id"])
    if not rs:
        return None
    thr = pl.thresholds(cfg, True)
    hp = cfg["o3"]["primary_horizon"]
    out = {}
    for typ in cfg["modewise"]["types"]:
        sel = [r for r in rs if r["type"] == typ and r.get("status") != "error"]
        if not sel:
            continue
        rows = sorted(nb.share_table(sel, hp, thr), key=lambda r: r["rho_index"])
        acts = []
        for row in rows:
            a = [r["A1"] + r["A2"] for r in sel if r["rho_index"] == row["rho_index"]]
            acts.append(float(np.mean(a)))
        rr = nb.regular_radius(rows, cfg["o3"]["regular_radius_level"])
        r50 = rr["rho_50"]
        if r50 is None:
            a50, code = acts[-1], 1
        elif r50 == 0.0:
            a50, code = acts[0], -1
        else:
            a50, code = acts[0] * (r50 / rows[0]["rho"]) ** 2, 0
        out[typ] = {"share": [r["share"] for r in rows], "n": [r["n"] for r in rows], "action": acts,
                    "rho_nominal": [r["rho"] for r in rows], "A_50": a50, "code": code,
                    "o3_norm_mean": [float(np.mean([r["o3_norm"] for r in sel if r["rho_index"] == row["rho_index"]]))
                                     for row in rows]}
    return out


def graded_rows(runs, cfg):
    """One row per linearly stable orbit with a computable twist and complete O3."""
    rows = []
    for run in runs:
        for o in run["orbits"]:
            if not usable(o) or o["S_bin"] != 1:
                continue
            tw = o["twist"]
            row = {"id": o["id"], "family": run["short"], "stratum": o["stratum"], "twist_status": tw.get("status"),
                   "scores": o["scores"], "margin": o["label"]["margin"]}
            for which in ("primary", "plain"):
                r50, code = pl.rho50_coded(o["o3"][which], cfg)
                row[f"rho50_{which}"], row[f"rho50_code_{which}"] = r50, code
                row[f"mean_share_{which}"] = o["o3"][which]["mean_share"]
                row[f"regular_radius_{which}"] = o["o3"][which]["regular_radius"]
            r50c, codec = pl.rho50_coded(o["o3"]["primary_check_horizon"], cfg)
            row["rho50_primary_check_horizon"], row["rho50_code_primary_check_horizon"] = r50c, codec
            for f, nm in [(f, f"drift_x{f:g}") for f in cfg["analysis"]["drift_variants"]] + [(math.inf, "drift_off")]:
                sm = pl.summarise_orbit(run["neigh"][o["id"]], cfg["o3"]["primary_horizon"], pl.thresholds(cfg, True, f), cfg)
                row[f"rho50_{nm}"], row[f"rho50_code_{nm}"] = pl.rho50_coded(sm, cfg)
                row[f"mean_share_{nm}"] = sm["mean_share"]
            for sname in ("S2_twist_reach", "S3_nf_radius", "S4_combined"):
                row[f"rho_pred_{SCORE_SHORT[sname]}"] = rho_pred(o, sname)
            if tw.get("status") == "ok":
                det = tw.get("s2_detail") or {}
                jstar = det.get("mode")
                row["s2_mode"], row["s2_k"] = jstar, (det.get("k") or []) + [det.get("k0")]
                row["A50_I1_tot"] = a50_isotropic_mean(o, cfg)
                row["A50_I1_jstar"] = a50_isotropic_mean(o, cfg, kappa=f"kappa_{jstar + 1}") if jstar is not None else None
                a, code, n = a50_pooled(o, run, cfg)
                row["A50_I2_tot"], row["A50_I2_tot_code"] = (a if code == 0 else None), code
                if jstar is not None:
                    a, code, n = a50_pooled(o, run, cfg, mode=jstar)
                    row["A50_I2_jstar"], row["A50_I2_jstar_code"] = (a if code == 0 else None), code
                row["kappa"] = {k: (o.get("conversion") or {}).get(k) for k in ("kappa_1", "kappa_2", "kappa_tot",
                                                                                "kappa_tot_p05_p50_p95")}
                mw = modewise_summary(o, run, cfg)
                if mw:
                    row["modewise"] = mw
                    ok = {t: v["A_50"] for t, v in mw.items() if v["code"] == 0}
                    row["A50_M_min"] = min(ok.values()) if ok else None
                    row["A50_M_min_type"] = min(ok, key=ok.get) if ok else None
                    key = f"mode{jstar + 1}" if jstar is not None else None
                    row["A50_M_jstar"] = ok.get(key)
            rows.append(row)
    return rows


def h_graded(rows, cfg, tag):
    acfg = cfg["analysis"]
    res = {"n_stable_usable": len(rows),
           "twist_status": dict(collections.Counter(r["twist_status"] for r in rows))}
    g = [r for r in rows if r["twist_status"] == "ok"]
    res["n"] = len(g)
    res["rho50_codes_primary"] = dict(collections.Counter(int(r["rho50_code_primary"]) for r in g))
    res["rho50_codes_plain"] = dict(collections.Counter(int(r["rho50_code_plain"]) for r in g))
    if len(g) < 4:
        res["note"] = "fewer than 4 orbits: no correlation computed"
        return res
    fam = np.array([r["family"] for r in g])
    res["rank"] = {}
    extra = [f"rho50_drift_x{f:g}" for f in acfg["drift_variants"]] + ["rho50_drift_off", "mean_share_drift_off",
                                                                       "rho50_primary_check_horizon"]
    for target in ["rho50_primary", "mean_share_primary", "rho50_plain", "mean_share_plain", "A50_I1_tot",
                   "A50_I2_tot", "A50_M_min"] + extra:
        sub = [r for r in g if r.get(target) is not None]
        if len(sub) < 4:
            res["rank"][target] = {"n": len(sub), "note": "fewer than 4 orbits"}
            continue
        y = np.array([r[target] for r in sub], dtype=float)
        fsub = np.array([r["family"] for r in sub])
        S = {s: np.array([r["scores"][s] for r in sub], dtype=float) for s in acfg["graded_scores"]}
        block = {"n": len(sub), "spearman": {}, "difference": {}}
        for s in acfg["graded_scores"]:
            block["spearman"][SCORE_SHORT[s]] = {
                "rho": spearman(S[s], y),
                "ci": boot_ci(lambda ix, s=s: spearman(S[s][ix], y[ix]), fsub, acfg, f"{tag}:{target}:{s}")}
        for a, b in acfg["graded_differences"]:
            block["difference"][f"{SCORE_SHORT[a]}-{SCORE_SHORT[b]}"] = {
                "value": spearman(S[a], y) - spearman(S[b], y),
                "ci": boot_ci(lambda ix, a=a, b=b: spearman(S[a][ix], y[ix]) - spearman(S[b][ix], y[ix]), fsub, acfg,
                              f"{tag}:{target}:{a}-{b}")}
        res["rank"][target] = block
    # EXPLORATORY: the predicted actions converted to the O3 norm (orbit's mean factor) against rho_50
    res["exploratory_rho_pred"] = {}
    for sh in ("S2", "S3", "S4"):
        sub = [r for r in g if r.get(f"rho_pred_{sh}")]
        if len(sub) >= 4:
            x = np.array([r[f"rho_pred_{sh}"] for r in sub])
            y = np.array([r["rho50_primary"] for r in sub])
            unc = np.array([r["rho50_code_primary"] == 0 for r in sub])
            fsub = np.array([r["family"] for r in sub])
            res["exploratory_rho_pred"][sh] = {
                "n": len(sub), "spearman": spearman(x, y),
                "ci": boot_ci(lambda ix: spearman(x[ix], y[ix]), fsub, acfg, f"{tag}:rhopred:{sh}"),
                "n_uncensored": int(unc.sum()),
                "median_log10_rho50_over_pred_uncensored": float(np.median(np.log10(y[unc] / x[unc]))) if unc.any() else None,
                "below_ladder_predicted_and_measured": [int(((x < cfg["o3"]["rho_ladder"][0]) & (np.array([r["rho50_code_primary"] for r in sub]) == -1)).sum()),
                                                        int((x < cfg["o3"]["rho_ladder"][0]).sum()),
                                                        int((np.array([r["rho50_code_primary"] for r in sub]) == -1).sum())]}
    # the two baselines on every linearly stable orbit (twist not needed)
    allr = [r for r in rows if r["scores"].get("S1_resdist") is not None]
    if len(allr) >= 4:
        y = np.array([r["rho50_primary"] for r in allr])
        res["baselines_all_stable"] = {"n": len(allr), **{
            SCORE_SHORT[s]: spearman([r["scores"][s] for r in allr], y) for s in ("S0_margin", "S1_resdist")}}
    # calibration: log10 A_50 = a + b log10 S
    res["calibration"] = {}
    for s in acfg["calibration_scores"]:
        for target in ("A50_I1_tot", "A50_I1_jstar", "A50_I2_tot", "A50_I2_jstar", "A50_M_min", "A50_M_jstar"):
            if s != "S2_twist_reach" and target.endswith("jstar"):
                continue                      # only S2 names a mode
            sub = [r for r in g if r.get(target) and r["scores"].get(s)]
            key = f"{SCORE_SHORT[s]}~{target}"
            if len(sub) < 4:
                res["calibration"][key] = {"n": len(sub), "note": "fewer than 4 orbits"}
                continue
            x = np.log10([r["scores"][s] for r in sub])
            y = np.log10([r[target] for r in sub])
            fsub = np.array([r["family"] for r in sub])

            def fit(ix, x=x, y=y):
                if np.ptp(x[ix]) == 0:
                    return None
                b, a = np.polyfit(x[ix], y[ix], 1)
                return np.array([b, a])
            b, a = np.polyfit(x, y, 1)
            lohi = boot_ci(fit, fsub, acfg, f"{tag}:cal:{key}")
            resid = y - (a + b * x)
            block = {"n": len(sub), "slope": float(b), "intercept": float(a),
                     "residual_sd": float(resid.std(ddof=2)) if len(sub) > 2 else None,
                     "r2": float(1 - resid.var() / y.var()) if y.var() > 0 else None,
                     "median_log10_A50_over_S": float(np.median(y - x)),
                     "spearman": spearman(x, y)}
            if lohi[0] is not None:
                block["slope_ci"] = [lohi[0][0], lohi[1][0]]
                block["intercept_ci"] = [lohi[0][1], lohi[1][1]]
            res["calibration"][key] = block
    # direction test on the mode-wise subset
    dt = []
    for r in g:
        mw = r.get("modewise")
        if mw and r.get("s2_mode") is not None:
            a = {t: (v["A_50"], v["code"]) for t, v in mw.items()}
            small = None                 # which single mode has the smaller A_50, censoring respected
            if "mode1" in a and "mode2" in a:
                (v1, c1), (v2, c2) = a["mode1"], a["mode2"]
                if c1 != c2:
                    small = "mode1" if c1 < c2 else "mode2"      # below the ladder < measured < above the ladder
                elif c1 == 0:
                    small = "mode1" if v1 < v2 else "mode2"
            dt.append({"id": r["id"], "s2_mode": r["s2_mode"] + 1, "s2_k": r["s2_k"], "A50": a,
                       "smallest_single_mode": small,
                       "agrees": (None if small is None else bool(small == f"mode{r['s2_mode'] + 1}"))})
    res["direction_test"] = dt
    res["direction_test_summary"] = {"n": len(dt), "decided": int(sum(d["agrees"] is not None for d in dt)),
                                     "agree": int(sum(d["agrees"] is True for d in dt))}
    return res


# ---------------------------------------------------------------------------------------------
# (c) O1 x O3 by stratum, disagreements
# ---------------------------------------------------------------------------------------------
def diagnose(o, run, cfg):
    """One line on an orbit where S_bin and Y disagree, built from stored numbers only."""
    p, pc, plain = o["o3"]["primary"], o["o3"]["primary_check_horizon"], o["o3"]["plain"]
    c0, n0 = p["counts"][0], p["n"][0]
    fl = p["flags"][0]
    lab = o["label"]
    N = cfg["o3"]["primary_horizon"]
    vtext = {"stable": "verdict linearly stable", "unstable": "verdict linearly unstable"}.get(lab["verdict"],
                                                                                           f"verdict {lab['verdict']}")
    parts = [f"margin {lab['margin']:+.2e} ({vtext})",
             f"share at rho = {p['rho'][0]:g}: {p['share'][0]:.2f} (plain {plain['share'][0]:.2f}; "
             f"N = {pc['horizon']}: {pc['share'][0]:.2f})",
             "counts regular/departed/chaotic/escape/close/other = "
             f"{c0['regular']}/{c0['departed']}/{c0['chaotic']}/{c0['escape']}/{c0['close']}/"
             f"{c0['steplimit'] + c0['unreliable'] + c0['fail']}"]
    res = run["neigh"][o["id"]]
    r0 = [r for r in res if r["rho_index"] == 0]
    if o["S_bin"] == 1:
        om = (o["twist"].get("omega") or lab.get("angles_turns") or [None])[0]
        if c0["chaotic"]:
            parts.append(f"flagged by drift only / MEGNO only / both = {fl['flag_drift_only']}/{fl['flag_megno_only']}/"
                         f"{fl['flag_both']}")
        y10 = pl.summarise_orbit(res, N, pl.thresholds(cfg, True, 10.0), cfg)["share"][0]
        yoff = pl.summarise_orbit(res, N, pl.thresholds(cfg, True, math.inf), cfg)["share"][0]
        parts.append(f"share with drift threshold x10: {y10:.2f}, with the drift test off: {yoff:.2f}")
        if om:
            parts.append(f"slow angle {om:.2e} turns: half window holds {N / 2 * om:.1f} slow periods "
                         f"(experiment 050 asks for at least 4)")
        conv, s4 = o.get("conversion") or {}, o["scores"].get("S4_combined")
        if s4 and conv.get("kappa_tot"):
            rho_pred = math.sqrt(s4 * conv["action_unit"] / (2 * math.pi * conv["kappa_tot"]))
            parts.append(f"S4 converted to this norm with the mean factor: rho about {rho_pred:.1e}")
        gone = c0["escape"] + c0["close"]
        if gone >= max(c0["chaotic"], c0["departed"], 1):
            why = "READING: neighbours leave (escape or close approach); a regular region, if any, is smaller than the smallest rho"
        elif c0["departed"] >= max(c0["chaotic"], 1):
            why = "READING: neighbours pass both indicators but move away from the orbit (amplification above the bound)"
        elif om and N / 2 * om < 4 and fl["flag_drift_only"] >= 0.9 * c0["chaotic"]:
            why = ("READING: flagged by the drift indicator alone while the half window holds fewer than 4 periods of "
                   "the slow angle: not resolved at this N (experiment 050, section 8)"
                   + ("; passes with the drift test off" if yoff >= cfg["o3"]["y_share_level"] else
                      "; does not reach the level with the drift test off either"))
        elif y10 >= cfg["o3"]["y_share_level"]:
            why = "READING: decided by the drift threshold (passes at drift x10)"
        elif om and N / 2 * om < 4:
            why = ("READING: flagged chaotic, some by MEGNO as well, while the half window holds fewer than 4 periods of "
                   "the slow angle: not resolved at this N")
        else:
            why = "READING: neighbours flagged chaotic by the indicators although the slow angle is resolved"
    else:
        lam = lab.get("lam_max")
        if lam and lam > 1:
            growth = N * math.log(lam)
            parts.append(f"largest multiplier {lam:.6f}: e-folding time {1 / math.log(lam):.0f} periods, "
                         f"linear growth over N = {N}: exp({growth:.1f})")
        amps = [nb.amplification(r, N) for r in r0]
        amps = [a for a in amps if a is not None]
        if amps:
            parts.append(f"amplification of the neighbours alive: median {np.median(amps):.1f}, max {max(amps):.1f}")
        parts.append("shares along the ladder: " + ", ".join(f"{s:.2f}" for s in p["share"]))
        if lam and lam > 1 and N * math.log(lam) < math.log(cfg["o3"]["amplification_primary"]):
            why = "READING: the linear instability is too slow to move a neighbour by the amplification bound in N periods"
        else:
            why = ("READING: linear growth is large over N periods, yet the neighbours stay close and pass both "
                   "indicators: the instability saturates at small amplitude")
    return "; ".join(parts) + ". " + why


def o1_o3(run, cfg):
    orbs = [o for o in run["orbits"] if usable(o)]
    rows, dis = [], []
    for s in cfg["sample"]["strata"]:
        sub = [o for o in orbs if o["stratum"] == s["name"]]
        row = {"stratum": s["name"], "text": s["text"], "population": run["sample"]["population"].get(s["name"], 0),
               "n": len(sub)}
        if sub:
            sh = [o["o3"]["primary"]["share"][0] for o in sub]
            row.update({
                "S_bin_1": sum(o["S_bin"] for o in sub),
                "verdict_undecided": sum(o["label"]["verdict"] == "undecided" for o in sub),
                "Y1_primary": sum(o["o3"]["primary"]["Y"] for o in sub),
                "Y1_plain": sum(o["o3"]["plain"]["Y"] for o in sub),
                "Y1_next_rho": sum(o["o3"]["primary"]["Y_next"] for o in sub),
                "share_rho0_median": float(np.median(sh)), "share_rho0_min": float(min(sh)),
                "share_rho0_max": float(max(sh)),
                "mean_share_median": float(np.median([o["o3"]["primary"]["mean_share"] for o in sub])),
                "disagree": sum(o["S_bin"] != o["o3"]["primary"]["Y"] for o in sub),
                "stratum_changed_by_refinement": sum(o["stratum_refined"] != o["stratum"] for o in sub)})
        rows.append(row)
    for o in orbs:
        if o["S_bin"] != o["o3"]["primary"]["Y"]:
            dis.append({"id": o["id"], "stratum": o["stratum"], "S_bin": o["S_bin"], "Y": o["o3"]["primary"]["Y"],
                        "diagnosis": diagnose(o, run, cfg)})
    return {"rows": rows, "disagreements": dis}


# ---------------------------------------------------------------------------------------------
# (d) convergence
# ---------------------------------------------------------------------------------------------
def convergence(run, cfg):
    hp, hc = cfg["o3"]["primary_horizon"], cfg["o3"]["check_horizon"]
    orbs = [o for o in run["orbits"] if usable(o)]
    thr = pl.thresholds(cfg, True)
    out = {"by_stratum": [], "by_rho": []}
    for s in cfg["sample"]["strata"]:
        res = [r for o in orbs if o["stratum"] == s["name"] for r in run["neigh"][o["id"]]]
        if res:
            out["by_stratum"].append({"stratum": s["name"], **nb.flip_rate(res, hc, hp, thr)})
    for j, rho in enumerate(cfg["o3"]["rho_ladder"]):
        for cls, sel in (("S_bin = 1", 1), ("S_bin = 0", 0)):
            res = [r for o in orbs if o["S_bin"] == sel for r in run["neigh"][o["id"]] if r["rho_index"] == j]
            if res:
                out["by_rho"].append({"rho": rho, "class": cls, **nb.flip_rate(res, hc, hp, thr)})
    allres = [r for o in orbs for r in run["neigh"][o["id"]]]
    out["all"] = nb.flip_rate(allres, hc, hp, thr)
    out["all_plain"] = nb.flip_rate(allres, hc, hp, pl.thresholds(cfg, False))
    y_c = [o["o3"]["primary_check_horizon"]["Y"] for o in orbs]
    y_p = [o["o3"]["primary"]["Y"] for o in orbs]
    out["orbit_Y_flips"] = {"n": len(orbs), "1_to_0": int(sum(a == 1 and b == 0 for a, b in zip(y_c, y_p))),
                            "0_to_1": int(sum(a == 0 and b == 1 for a, b in zip(y_c, y_p))),
                            "ids": [o["id"] for o, a, b in zip(orbs, y_c, y_p) if a != b]}
    st = [o for o in orbs if o["S_bin"] == 1]
    if len(st) >= 4:
        a = [pl.rho50_coded(o["o3"]["primary_check_horizon"], cfg)[0] for o in st]
        b = [pl.rho50_coded(o["o3"]["primary"], cfg)[0] for o in st]
        out["rho50_rank_agreement"] = {"n": len(st), "spearman": spearman(a, b),
                                       "median_ratio": float(np.median(np.array(b) / np.array(a)))}
    # same neighbours at the looser tolerance; and in multiprecision
    if run["recheck_tol"]:
        out["recheck_tol"] = {"tol": cfg["recheck_tol"]["tol"],
                              **nb.paired_flip_rate(allres, run["recheck_tol"], hp, thr),
                              "check_horizon": nb.paired_flip_rate(allres, run["recheck_tol"], hc, thr)}
    mp = [r for r in run["recheck_mp"] if "|mp|" in r["id"]]
    ref = [r for r in run["recheck_mp"] if "|mpref|" in r["id"]]
    if mp and ref:
        h = cfg["recheck_mp"]["horizons"][-1]
        out["recheck_mp"] = {"prec": cfg["recheck_mp"]["prec"], "horizon": h, "orbits": sorted({r["orbit"] for r in mp}),
                             **nb.paired_flip_rate(ref, mp, h, thr),
                             "errors": int(sum(r.get("status") == "error" for r in mp))}
        dd = []
        key = lambda r: (r["orbit"], r["rho_index"], r["k"])  # noqa: E731
        mref = {key(r): r for r in ref}
        for r in mp:
            a, b = mref.get(key(r), {}).get("horizons", {}).get(str(h)), r.get("horizons", {}).get(str(h))
            if a and b and a.get("alive") and b.get("alive") and a["drift"] > 0:
                dd.append(abs(math.log10(max(b["drift"], 1e-300) / a["drift"])))
        out["recheck_mp"]["drift_log10_ratio_abs_median"] = float(np.median(dd)) if dd else None
        out["recheck_mp"]["both_alive"] = len(dd)
    out["max_energy_err"] = float(max((o["o3"]["max_energy_err"] for o in orbs), default=0.0))
    return out


# ---------------------------------------------------------------------------------------------
# cost and planning
# ---------------------------------------------------------------------------------------------
def cost(run, cfg):
    orbs = [o for o in run["orbits"] if usable(o)]
    rows = []
    for s in cfg["sample"]["strata"]:
        sub = [o for o in orbs if o["stratum"] == s["name"]]
        if not sub:
            continue
        c = np.array([o["cost"]["cpu_o3"] for o in sub])
        rows.append({"stratum": s["name"], "n": len(sub), "cpu_o3_mean": float(c.mean()), "cpu_o3_median": float(np.median(c)),
                     "cpu_o3_max": float(c.max()),
                     "cpu_prep_mean": float(np.mean([o["cost"]["cpu_prep"] for o in sub])),
                     "fraction_integrated_mean": float(np.mean([o["o3"]["mean_fraction_integrated"] for o in sub])),
                     "steps_per_period_median": float(np.median([o["features"]["steps_per_period"] for o in sub])),
                     "samples_per_period": sorted({o["orb"]["samples_per_period"] for o in sub})})
    mw = [r for rs in run["mw"].values() for r in rs]
    return {"by_stratum": rows,
            "cpu_o3_total": float(sum(o["cost"]["cpu_o3"] for o in orbs)),
            "cpu_prep_total": float(sum(o["cost"]["cpu_prep"] for o in orbs)),
            "cpu_labels_family": run["labels_summary"]["cpu_seconds_total"],
            "cpu_labels_per_orbit": run["labels_summary"]["cpu_seconds_total"] / max(run["labels_summary"]["n_labelled"], 1),
            "cpu_recheck_tol": float(sum(r.get("cpu_integrate", 0) + r.get("cpu_indicators", 0) for r in run["recheck_tol"])),
            "cpu_recheck_mp": float(sum(r.get("cpu_integrate", 0) + r.get("cpu_indicators", 0) for r in run["recheck_mp"])),
            "cpu_modewise": float(sum(r.get("cpu_integrate", 0) + r.get("cpu_indicators", 0) for r in mw)),
            "modewise_orbits": len(run["mw"]),
            "cpu_conversion": float(sum(r.get("cpu_seconds", 0) for r in run["conv"].values())),
            "stages_wall": [{"stage": s["stage"], "wall_seconds": s["wall_seconds"], "load_average": s["load_average"]}
                            for s in run["stages"]]}


def planning(runs, summ, cfg):
    """Numbers for choosing n per stratum: how the pilot's interval widths scale with n."""
    out = {}
    for run in runs:
        name = run["short"]
        hr = summ["families"][name]["h_regular"]["variants"].get("primary")
        if not hr:
            continue
        rates = {r["stratum"]: (r["agree_rate"], r["n"], r["Y_1"]) for r in hr["by_stratum"] if r.get("n")}
        cst = {r["stratum"]: r["cpu_o3_mean"] for r in summ["families"][name]["cost"]["by_stratum"]}
        pos = [s for s in rates if s.startswith("st")]
        neg = [s for s in rates if s.startswith("un")]
        table = []
        for n in (8, 16, 24, 32, 48, 64):
            # outcome-class recall cannot be planned without the outcome; plan the predictor-side rates:
            # P(Y = 1 | S_bin = 1) and P(Y = 0 | S_bin = 0), equal-weight means over strata, binomial variance
            # with the Laplace-smoothed pilot rate of each stratum.
            def se(names):
                v = 0.0
                for s in names:
                    a, npil, _ = rates[s]
                    p = (a * npil + 1) / (npil + 2)
                    v += p * (1 - p) / n
                return math.sqrt(v) / max(len(names), 1)
            table.append({"n_per_stratum": n, "se_agreement_stable_strata": se(pos) if pos else None,
                          "se_agreement_unstable_strata": se(neg) if neg else None,
                          "cpu_hours_o3": sum(n * cst.get(s, 0.0) for s in rates) / 3600.0})
        out[name] = {"pilot_rates": rates, "by_n": table}
    g = summ.get("h_graded", {})
    out["graded_sd"] = {}
    for fam, block in g.items():
        tgt = (block.get("rank") or {}).get("rho50_primary") or {}
        if "difference" in tgt:
            out["graded_sd"][fam] = {"n": tgt["n"], **{k: (v["ci"][2] if v["ci"] and v["ci"][2] is not None else None)
                                                       for k, v in tgt["difference"].items()}}
    return out


# ---------------------------------------------------------------------------------------------
# figures
# ---------------------------------------------------------------------------------------------
INK, INK2, GRID = "#191919", "#666666", "#e3e3e3"
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600"]          # fixed order (skill palette, light surface)
MARK = ["o", "s", "^", "D"]


def _style(ax):
    for sp in ("top", "right"):
        ax.spines[sp].set_visible(False)
    for sp in ("left", "bottom"):
        ax.spines[sp].set_color(GRID)
    ax.tick_params(colors=INK2, labelsize=8)
    ax.grid(True, color=GRID, lw=0.6)
    ax.set_axisbelow(True)


def fig_share(run, cfg, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    strata = [s for s in cfg["sample"]["strata"] if any(o["stratum"] == s["name"] and usable(o) for o in run["orbits"])]
    if not strata:
        return False
    ncol = 3
    nrow = int(math.ceil(len(strata) / ncol))
    fig, axes = plt.subplots(nrow, ncol, figsize=(4.6 * ncol, 3.5 * nrow), squeeze=False)
    kmax = int(cfg["analysis"]["figure_orbits_per_stratum"])
    for ax in axes.ravel():
        ax.set_visible(False)
    for ax, s in zip(axes.ravel(), strata):
        ax.set_visible(True)
        _style(ax)
        sub = sorted([o for o in run["orbits"] if o["stratum"] == s["name"] and usable(o)], key=lambda o: o["draw"])[:kmax]
        for i, o in enumerate(sub):
            p, q = o["o3"]["primary"], o["o3"]["plain"]
            x = np.array(p["rho"]) * (1 + 0.035 * (i - (len(sub) - 1) / 2))
            lo = [max(a - w[0], 0.0) for a, w in zip(p["share"], p["wilson"])]
            hi = [max(w[1] - a, 0.0) for a, w in zip(p["share"], p["wilson"])]
            lab = f"m1 {o['masses'][0]:g}, m2 {o['masses'][1]:g} (margin {o['label']['margin']:+.1e})"
            ax.errorbar(x, p["share"], yerr=[lo, hi], color=SERIES[i], marker=MARK[i], ms=5, lw=2, elinewidth=0.8,
                        capsize=2, label=lab, mec="white", mew=0.8)
            if q["share"] != p["share"]:
                ax.plot(x, q["share"], color=SERIES[i], lw=1.2, ls=(0, (2, 2)), marker=MARK[i], ms=4, mfc="white")
        ax.axhline(cfg["o3"]["y_share_level"], color=INK2, lw=0.8, ls=":")
        ax.set_xscale("log")
        ax.set_ylim(-0.04, 1.04)
        ax.set_title(s["text"], fontsize=9, color=INK, loc="left")
        ax.set_xlabel("distance rho (scale-free norm of rfi.neighbourhood)", fontsize=8, color=INK2)
        ax.set_ylabel(f"share regular for N = {cfg['o3']['primary_horizon']} periods", fontsize=8, color=INK2)
        ax.legend(fontsize=6.5, frameon=False, loc="best", labelcolor=INK)
    fig.suptitle(f"{run['name']}: regular share against distance, first {kmax} sampled orbits of each margin stratum\n"
                 "solid: regular and not departed (primary outcome), bars = Wilson 95 % interval; dashed, open "
                 "markers: plain regular share where it differs; dotted line: level of Y",
                 fontsize=9.5, color=INK, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.965))
    fig.savefig(path, dpi=140, facecolor="white")
    plt.close(fig)
    return True


def fig_scores(rows, cfg, path, fam):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    sub = [r for r in rows if r["twist_status"] == "ok" and r["family"] == fam]
    names = list(cfg["analysis"]["graded_scores"])
    if not sub:
        return False
    ncol = 3
    nrow = int(math.ceil(len(names) / ncol))
    fig, axes = plt.subplots(nrow, ncol, figsize=(4.3 * ncol, 3.5 * nrow), squeeze=False)
    ladder = cfg["o3"]["rho_ladder"]
    for ax in axes.ravel():
        ax.set_visible(False)
    for j, s in enumerate(names):
        ax = axes.ravel()[j]
        ax.set_visible(True)
        _style(ax)
        for code, mk, lab in ((0, "o", "rho_50 inside the ladder"), (-1, "v", "share below 1/2 at the smallest rho"),
                              (1, "^", "share never below 1/2 on the ladder")):
            pts = [r for r in sub if r["rho50_code_primary"] == code and r["scores"].get(s)]
            if pts:
                ax.scatter([r["scores"][s] for r in pts], [r["rho50_primary"] for r in pts], s=36, marker=mk,
                           color=SERIES[0] if code == 0 else SERIES[1], edgecolor="white", linewidth=0.8, label=lab)
        ax.set_xscale("log")
        ax.set_yscale("log")
        ax.set_ylim(ladder[0] / 5, ladder[-1] * 5)
        ax.axhspan(ladder[0], ladder[-1], color="#f4f4f4", zorder=0)
        x = [r["scores"][s] for r in sub if r["scores"].get(s)]
        y = [r["rho50_primary"] for r in sub if r["scores"].get(s)]
        ax.set_title(f"{SCORE_SHORT[s]}: Spearman {spearman(x, y):+.2f} (n = {len(x)})", fontsize=9, color=INK, loc="left")
        ax.set_xlabel(s, fontsize=8, color=INK2)
        ax.set_ylabel("rho_50 (primary outcome)", fontsize=8, color=INK2)
        if j == 0:
            ax.legend(fontsize=7, frameon=False, loc="best", labelcolor=INK)
    fig.suptitle(f"{fam}: scores computed from the orbit alone against the measured rho_50 (linearly stable orbits with a "
                 "computable twist)\nGrey band: the rho ladder. Triangles are censored values, drawn outside it",
                 fontsize=9.5, color=INK, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    fig.savefig(path, dpi=140, facecolor="white")
    plt.close(fig)
    return True


def fig_calibration(rows, cfg, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    g = [r for r in rows if r["twist_status"] == "ok"]
    names = cfg["analysis"]["calibration_scores"]
    targets = (("A50_I1_tot", "I1: isotropic draw, mean conversion"), ("A50_I2_tot", "I2: isotropic draw, per-neighbour actions"),
               ("A50_M_min", "M: mode-wise draw, smallest of the three types"))
    fams = sorted({r["family"] for r in g})
    if not g:
        return False
    fig, axes = plt.subplots(len(targets), len(names), figsize=(4.0 * len(names), 3.5 * len(targets)), squeeze=False)
    for i, (tg, text) in enumerate(targets):
        for j, s in enumerate(names):
            ax = axes[i][j]
            _style(ax)
            allx, ally = [], []
            for f, fam in enumerate(fams):
                pts = [r for r in g if r["family"] == fam and r.get(tg) and r["scores"].get(s)]
                if pts:
                    x, y = [r["scores"][s] for r in pts], [r[tg] for r in pts]
                    ax.scatter(x, y, s=34, marker=MARK[f], color=SERIES[f], edgecolor="white", linewidth=0.8, label=fam)
                    allx += x
                    ally += y
            if allx:
                lo, hi = min(allx + ally) / 3, max(allx + ally) * 3
                ax.plot([lo, hi], [lo, hi], color=INK2, lw=1, ls=(0, (4, 3)), label="A_50 = score")
                ax.set_xlim(lo, hi)
                ax.set_ylim(lo, hi)
            ax.set_xscale("log")
            ax.set_yscale("log")
            ax.set_title(f"{SCORE_SHORT[s]} against {text}", fontsize=8.5, color=INK, loc="left")
            ax.set_xlabel(f"{s} (predicted scale-free action)", fontsize=8, color=INK2)
            ax.set_ylabel("measured A_50 = 2 pi |z|^2 / U", fontsize=8, color=INK2)
            if i == 0 and j == 0:
                ax.legend(fontsize=7, frameon=False, labelcolor=INK)
    fig.suptitle("Calibration: measured action at which the regular share falls to 1/2 against the predicted action "
                 "(dashed: equality). Orbits with a censored A_50 are not drawn", fontsize=9.5, color=INK, x=0.01, ha="left")
    fig.tight_layout(rect=(0, 0, 1, 0.975))
    fig.savefig(path, dpi=140, facecolor="white")
    plt.close(fig)
    return True


def fig_o1_o3(runs, cfg, path):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, len(runs), figsize=(6.4 * len(runs), 3.9), squeeze=False)
    for i, run in enumerate(runs):
        ax = axes[0][i]
        _style(ax)
        orbs = [o for o in run["orbits"] if usable(o)]
        x = [o["label"]["margin"] for o in orbs]
        ax.scatter(x, [o["o3"]["plain"]["share"][0] for o in orbs], s=30, marker="s", facecolor="white",
                   edgecolor=SERIES[1], linewidth=1.2, label="plain regular share")
        ax.scatter(x, [o["o3"]["primary"]["share"][0] for o in orbs], s=30, marker="o", color=SERIES[0],
                   edgecolor="white", linewidth=0.8, label="regular and not departed (primary)")
        ax.set_xscale("symlog", linthresh=1e-5)
        ax.axvline(0, color=INK2, lw=0.8)
        ax.axhline(cfg["o3"]["y_share_level"], color=INK2, lw=0.8, ls=":")
        ax.set_ylim(-0.04, 1.04)
        ax.set_title(f"{run['name']}: share at rho = {cfg['o3']['rho_ladder'][0]:g}, N = {cfg['o3']['primary_horizon']}",
                     fontsize=9, color=INK, loc="left")
        ax.set_xlabel("signed linear-stability margin (symmetric log axis; linear inside +-1e-5)", fontsize=8, color=INK2)
        ax.set_ylabel("share of 32 neighbours", fontsize=8, color=INK2)
        ax.tick_params(axis="x", labelsize=6.5)
        ax.legend(fontsize=7, frameon=False, labelcolor=INK, loc="center left")
    fig.tight_layout()
    fig.savefig(path, dpi=140, facecolor="white")
    plt.close(fig)
    return True


# ---------------------------------------------------------------------------------------------
# tables.md
# ---------------------------------------------------------------------------------------------
def write_tables(summ, runs, rows, cfg, path):
    L = []
    add = L.append
    add("# Experiment 070: tables written by analyse_regular_test.py\n")
    add("Every number is computed from the output folders of run_regular_test.py listed in summary.json.\n")
    for run in runs:
        name = run["short"]
        f = summ["families"][name]
        add(f"\n## Family {run['name']}\n")
        add(f"Orbits in the family: {run['sample']['n_family']}. Verdict codes of labeller A at rung 0 (the code "
            f"'stable' means linearly stable, nothing more): "
            f"{run['sample']['verdicts_family']}. Outside every stratum: {run['sample']['not_in_any_stratum']['n']}. "
            f"Undecided by stratum: {run['sample']['undecided_by_stratum']}.\n")
        add("\n### (c) O1 x O3 by margin stratum (primary outcome: regular and not departed, smallest rho)\n")
        add(md_table(["stratum", "orbits in family", "sampled", "S_bin = 1", "undecided", "Y = 1", "Y = 1 plain share",
                      "Y = 1 at next rho", "share at smallest rho: median [min, max]", "mean share over ladder (median)",
                      "S_bin != Y"],
                     [[r["text"], r["population"], r["n"]] + ([r["S_bin_1"], r["verdict_undecided"], r["Y1_primary"],
                                                              r["Y1_plain"], r["Y1_next_rho"],
                                                              f"{r['share_rho0_median']:.2f} [{r['share_rho0_min']:.2f}, {r['share_rho0_max']:.2f}]",
                                                              f"{r['mean_share_median']:.2f}", r["disagree"]]
                                                             if r["n"] else ["-"] * 8) for r in f["o1_o3"]["rows"]]))
        add("\nOrbits where S_bin and Y disagree:\n")
        if not f["o1_o3"]["disagreements"]:
            add("None.\n")
        for d in f["o1_o3"]["disagreements"]:
            add(f"- `{d['id']}` ({d['stratum']}; S_bin = {d['S_bin']}, Y = {d['Y']}): {d['diagnosis']}\n")
        add("\n### (a) H-regular\n")
        hr = f["h_regular"]
        vr = []
        for v, text in (("primary", "regular and not departed, smallest rho, N = primary horizon"),
                        ("plain", "plain regular share, smallest rho"),
                        ("primary_next_rho", "regular and not departed, next rho"),
                        ("plain_next_rho", "plain regular share, next rho"),
                        ("primary_check_horizon", "regular and not departed, smallest rho, check horizon")):
            x = hr["variants"].get(v)
            if not x:
                continue
            t = x["table"]
            vr.append([text, t["S1_Y1"], t["S1_Y0"], t["S0_Y1"], t["S0_Y0"], fmt(x["balanced_accuracy"]),
                       ci(x["balanced_accuracy_ci"]), fmt(x["balanced_accuracy_population_weighted"]),
                       ci(x["balanced_accuracy_population_weighted_ci"])])
        add(md_table(["outcome Y", "S=1, Y=1", "S=1, Y=0", "S=0, Y=1", "S=0, Y=0", "balanced accuracy", "95 % interval",
                      "weighted to the family", "95 % interval"], vr))
        x = hr["variants"].get("primary")
        if x:
            add("\nPer margin stratum (primary outcome; S_bin is constant inside a stratum, so the entry is the "
                "share of orbits with Y = S_bin):\n")
            add(md_table(["stratum", "n", "S_bin = 1", "Y = 1", "Y = S_bin", "Wilson 95 %"],
                         [[r["stratum"], r["n"]] + ([r["S_bin_1"], r["Y_1"], f"{r['agree']} ({r['agree_rate']:.2f})",
                                                    ci(r["agree_wilson"])] if r["n"] else ["-"] * 4)
                          for r in x["by_stratum"]]))
            add("\nBy size of the margin (stable and unstable strata of the same size together):\n")
            add(md_table(["|margin|", "n", "S=1,Y=1", "S=1,Y=0", "S=0,Y=1", "S=0,Y=0", "balanced accuracy", "95 % interval"],
                         [[r["band"], r["n"]] + ([r["table"]["S1_Y1"], r["table"]["S1_Y0"], r["table"]["S0_Y1"],
                                                  r["table"]["S0_Y0"], fmt(r["balanced_accuracy"]),
                                                  ci(r.get("balanced_accuracy_ci"))] if r["n"] else ["-"] * 6)
                          for r in x["by_margin_band"]]))
            b = x["baselines"]
            if "majority" in b:
                add("\nBaselines for Y that use no linearised equation (leave one mass-plane block out):\n")
                br = [["S_bin (sign of the margin)", fmt(x["balanced_accuracy"]), ci(x["balanced_accuracy_ci"]),
                       fmt(x["accuracy"]), "-", "-", fmt(x["balanced_accuracy_population_weighted"]), "-", "-"],
                      ["majority class", "0.500", "-", fmt(b["majority"]["accuracy"]), fmt(x["balanced_accuracy"] - 0.5), "-",
                       "0.500", fmt(x["balanced_accuracy_population_weighted"] - 0.5), "-"]]
                for nme, text in (("logistic", "logistic regression on (log T*, d_min / r_max, log m1/m3, log m2/m3)"),
                                  ("knn", f"{cfg['analysis']['baselines']['knn']['k']} nearest neighbours in (log m1/m3, log m2/m3)")):
                    br.append([text, fmt(b[nme]["balanced_accuracy"]), ci(b[nme]["balanced_accuracy_ci"]),
                               fmt(b[nme]["accuracy"]), fmt(b[nme]["S_bin_minus_baseline"]), ci(b[nme]["S_bin_minus_baseline_ci"]),
                               fmt(b[nme]["balanced_accuracy_population_weighted"]),
                               fmt(b[nme]["S_bin_minus_baseline_population_weighted"]),
                               ci(b[nme]["S_bin_minus_baseline_population_weighted_ci"])])
                add(md_table(["predictor", "balanced accuracy", "95 % interval", "accuracy", "S_bin minus it", "95 % interval",
                              "balanced accuracy weighted to the family", "S_bin minus it (weighted)", "95 % interval"], br))
                add(f"\nBlocks (sampled orbits, of which Y = 1): " + ", ".join(
                    f"{k}: {v} ({b['blocks_Y1'].get(k, 0)})" for k, v in sorted(b["blocks"].items())) + ". "
                    + ("Notes: " + "; ".join(b["notes"]) + "." if b["notes"] else "") + "\n")
            else:
                add(f"\nBaselines: {b['note']}.\n")
        add("\nSensitivity of the primary table to the drift threshold (not a tuning: the frozen value is x 1):\n")
        add(md_table(["drift threshold x", "S=1,Y=1", "S=1,Y=0", "S=0,Y=1", "S=0,Y=0", "balanced accuracy", "Y = 1 by stratum"],
                     [[k, v["table"]["S1_Y1"], v["table"]["S1_Y0"], v["table"]["S0_Y1"], v["table"]["S0_Y0"],
                       fmt(v["balanced_accuracy"]), " ".join(f"{a}:{b}" for a, b in v["Y1_by_stratum"].items() if a in
                                                              {r["stratum"] for r in hr["variants"]["primary"]["by_stratum"] if r["n"]})]
                      for k, v in hr["drift_sensitivity"].items()]))
        e = hr["exploratory_S_reg"]
        add("\nEXPLORATORY, not one of the two hypotheses: S_reg = [S_bin = 1, twist computable, and S4 converted to the "
            "O3 norm with the orbit's mean factor is at least the smallest rho]. Table against the primary Y: "
            f"S=1,Y=1 {e['table']['S1_Y1']}; S=1,Y=0 {e['table']['S1_Y0']}; S=0,Y=1 {e['table']['S0_Y1']}; S=0,Y=0 {e['table']['S0_Y0']}; "
            f"balanced accuracy {fmt(e['balanced_accuracy'])} {ci(e['balanced_accuracy_ci'])}; minus that of S_bin: "
            f"{fmt(e['S_reg_minus_S_bin'])} {ci(e['S_reg_minus_S_bin_ci'])}. Per stratum (S_reg = 1, Y = 1, agree): "
            + ", ".join(f"{k}: {v[0]}, {v[1]}, {v[2]}" for k, v in e["by_stratum"].items()) + ".\n")
        add("\n### (d) Convergence\n")
        cv = f["convergence"]
        hc, hp = cfg["o3"]["check_horizon"], cfg["o3"]["primary_horizon"]
        add(md_table(["stratum", "neighbours", f"flips {hc} -> {hp}", "regular -> not", "not -> regular", "rate"],
                     [[r["stratum"], r["n"], r["flips"], r["regular_to_not"], r["not_to_regular"], f"{100 * r['rate']:.1f} %"]
                      for r in cv["by_stratum"]]
                     + [["all", cv["all"]["n"], cv["all"]["flips"], cv["all"]["regular_to_not"], cv["all"]["not_to_regular"],
                         f"{100 * cv['all']['rate']:.1f} %"]]))
        add("\n" + md_table(["rho", "orbits", "neighbours", "flips", "regular -> not", "not -> regular", "rate"],
                            [[f"{r['rho']:g}", r["class"], r["n"], r["flips"], r["regular_to_not"], r["not_to_regular"],
                              f"{100 * r['rate']:.1f} %"] for r in cv["by_rho"]]))
        add(f"\nOrbit level: Y changes between N = {hc} and N = {hp} for {cv['orbit_Y_flips']['1_to_0']} orbits (1 to 0) "
            f"and {cv['orbit_Y_flips']['0_to_1']} (0 to 1) of {cv['orbit_Y_flips']['n']}: {cv['orbit_Y_flips']['ids']}.\n")
        if "rho50_rank_agreement" in cv:
            add(f"rho_50 of the linearly stable orbits at the two horizons: Spearman {fmt(cv['rho50_rank_agreement']['spearman'])}, "
                f"median ratio {fmt(cv['rho50_rank_agreement']['median_ratio'])} (n = {cv['rho50_rank_agreement']['n']}).\n")
        if "recheck_tol" in cv:
            r = cv["recheck_tol"]
            add(f"Same neighbours at tolerance {r['tol']:g}: {r['n']} matched, {r['flips']} flips between regular and not "
                f"({r['a_regular_b_not']} regular -> not, {r['a_not_b_regular']} the reverse), {r['label_changes_any']} "
                f"label changes of any kind, at N = {hp}.\n")
        if "recheck_mp" in cv:
            r = cv["recheck_mp"]
            add(f"{r['prec']}-bit re-run at N = {r['horizon']} ({len(r['orbits'])} orbits): {r['n']} matched, {r['flips']} "
                f"flips, {r['label_changes_any']} label changes of any kind, {r['errors']} errors; neighbours alive in "
                f"both: {r['both_alive']}, median |log10 drift ratio| {fmt(r['drift_log10_ratio_abs_median'])}.\n")
        add(f"Worst relative energy error over all neighbour runs: {cv['max_energy_err']:.1e}.\n")
        add("\n### Cost (CPU seconds, process time under the machine's load)\n")
        c = f["cost"]
        add(md_table(["stratum", "orbits", "O3 per orbit: mean", "median", "max", "prep per orbit", "mean fraction of N integrated",
                      "steps per period (median)", "samples per period"],
                     [[r["stratum"], r["n"], fmt(r["cpu_o3_mean"], 1), fmt(r["cpu_o3_median"], 1), fmt(r["cpu_o3_max"], 1),
                       fmt(r["cpu_prep_mean"], 2), fmt(r["fraction_integrated_mean"], 2), fmt(r["steps_per_period_median"], 0),
                       r["samples_per_period"]] for r in c["by_stratum"]]))
        add(f"\nTotals: O3 {c['cpu_o3_total']:.0f} s; prep {c['cpu_prep_total']:.0f} s; labels of the whole family "
            f"{c['cpu_labels_family']:.0f} s ({1000 * c['cpu_labels_per_orbit']:.1f} ms per orbit); tolerance re-check "
            f"{c['cpu_recheck_tol']:.0f} s; multiprecision re-check {c['cpu_recheck_mp']:.0f} s; conversion "
            f"{c['cpu_conversion']:.0f} s; mode-wise runs {c['cpu_modewise']:.0f} s for {c['modewise_orbits']} orbits.\n")
        add("\nWall time per stage: " + "; ".join(f"{s['stage']} {s['wall_seconds']:.0f} s (load {s['load_average'][0]:.0f})"
                                                 for s in c["stages_wall"]) + ".\n")
    add("\n## (b) H-graded: linearly stable orbits with a computable twist\n")
    for fam, g in summ["h_graded"].items():
        add(f"\n### {fam}\n")
        add(f"Linearly stable orbits with complete O3: {g['n_stable_usable']}; twist status: {g['twist_status']}; used: {g['n']}. "
            f"rho_50 (primary): inside the ladder {g['rho50_codes_primary'].get(0, 0)}, below the smallest rho "
            f"{g['rho50_codes_primary'].get(-1, 0)}, above the largest {g['rho50_codes_primary'].get(1, 0)}.\n")
        if "rank" not in g:
            add(g.get("note", "") + "\n")
            continue
        for target, text in (("rho50_primary", "rho_50, primary outcome (censored values placed outside the ladder)"),
                             ("mean_share_primary", "mean share over the ladder, primary outcome"),
                             ("rho50_plain", "rho_50, plain regular share"), ("mean_share_plain", "mean share, plain"),
                             ("A50_I1_tot", "A_50, isotropic draw with mean conversion (uncensored orbits only)"),
                             ("A50_I2_tot", "A_50, isotropic draw with per-neighbour actions (fitted orbits only)"),
                             ("A50_M_min", "A_50, mode-wise draw, smallest of the types (subset)"),
                             ("rho50_primary_check_horizon", "rho_50 at the check horizon (primary thresholds)"),
                             ("rho50_drift_x0.1", "rho_50 with the drift threshold x 0.1"),
                             ("rho50_drift_x10", "rho_50 with the drift threshold x 10"),
                             ("rho50_drift_off", "rho_50 with the drift threshold off (MEGNO only)"),
                             ("mean_share_drift_off", "mean share with the drift threshold off (MEGNO only)")):
            blk = g["rank"].get(target)
            if not blk:
                continue
            if "spearman" not in blk:
                add(f"\nSpearman with {text}: n = {blk['n']}, {blk['note']}.\n")
                continue
            add(f"\nSpearman rank correlation with {text}; n = {blk['n']}:\n")
            add(md_table(["score", "Spearman", "95 % interval"],
                         [[k, fmt(v["rho"]), ci(v["ci"])] for k, v in blk["spearman"].items()]
                         + [["difference " + k, fmt(v["value"]), ci(v["ci"])] for k, v in blk["difference"].items()]))
        if g.get("exploratory_rho_pred"):
            add("\nEXPLORATORY: predicted action converted to the O3 norm with the orbit's mean factor, "
                "rho_pred = sqrt(S U / (2 pi kappa_tot)), against rho_50 (primary):\n")
            add(md_table(["score", "n", "Spearman", "95 % interval", "orbits with rho_50 inside the ladder",
                          "median log10(rho_50 / rho_pred) of those", "rho_pred below the ladder / of which measured below / measured below"],
                         [[k, v["n"], fmt(v["spearman"]), ci(v["ci"]), v["n_uncensored"],
                           fmt(v["median_log10_rho50_over_pred_uncensored"], 2),
                           f"{v['below_ladder_predicted_and_measured'][1]} / {v['below_ladder_predicted_and_measured'][0]} / {v['below_ladder_predicted_and_measured'][2]}"]
                          for k, v in g["exploratory_rho_pred"].items()]))
        if "baselines_all_stable" in g:
            b = g["baselines_all_stable"]
            add(f"\nOn all {b['n']} linearly stable orbits (twist not needed): Spearman with rho_50 is {fmt(b['S0'])} for S0 "
                f"and {fmt(b['S1'])} for S1.\n")
        add("\nCalibration, log10 A_50 = intercept + slope x log10 score (the scores predict slope 1, intercept near 0):\n")
        add(md_table(["score ~ measured A_50", "n", "slope", "95 % interval", "intercept", "95 % interval",
                      "median log10(A_50 / score)", "residual sd (dex)", "Spearman"],
                     [[k, v["n"]] + ([fmt(v["slope"], 2), ci(v.get("slope_ci")), fmt(v["intercept"], 2), ci(v.get("intercept_ci")),
                                      fmt(v["median_log10_A50_over_S"], 2), fmt(v["residual_sd"], 2), fmt(v["spearman"], 2)]
                                     if "slope" in v else [v["note"]] + ["-"] * 6)
                      for k, v in g["calibration"].items()]))
        if g["direction_test"]:
            add("\nDirection test (mode-wise subset): the mode S2 names against the measured A_50 per type "
                "(value, code: 0 measured, -1 below the ladder, +1 above it):\n")
            add(md_table(["orbit", "S2 mode", "S2 resonance (k1, k2, k0)", "A_50 mode 1", "A_50 mode 2", "A_50 mixed",
                          "smaller single-mode A_50"],
                         [[d["id"].split(":")[-1], d["s2_mode"], d["s2_k"]]
                          + [f"{fmt(d['A50'][t][0])} ({d['A50'][t][1]:+d})" if t in d["A50"] else "-" for t in ("mode1", "mode2", "mixed")]
                          + [d["smallest_single_mode"] or "not decided"] for d in g["direction_test"]]))
            ds = g["direction_test_summary"]
            add(f"\nThe mode S2 names has the smaller measured single-mode A_50 for {ds['agree']} of the {ds['decided']} "
                f"orbits where the two can be ordered ({ds['n']} orbits in the subset).\n")
    add("\n## Per-orbit table of the linearly stable orbits\n")
    add(md_table(["family", "orbit (m1_m2)", "stratum", "margin", "twist", "S1", "S2", "S3", "S5", "rho_50 (code)", "mean share",
                  "kappa_tot", "A_50 I1", "A_50 I2", "A_50 M (type)"],
                 [[r["family"], r["id"].split(":")[-1], r["stratum"], fmt(r["margin"]), r["twist_status"],
                   fmt(r["scores"].get("S1_resdist")), fmt(r["scores"].get("S2_twist_reach")), fmt(r["scores"].get("S3_nf_radius")),
                   fmt(r["scores"].get("S5_twist_cond")), f"{fmt(r['rho50_primary'])} ({r['rho50_code_primary']:+d})",
                   fmt(r["mean_share_primary"], 2), fmt((r.get("kappa") or {}).get("kappa_tot")), fmt(r.get("A50_I1_tot")),
                   fmt(r.get("A50_I2_tot")), (f"{fmt(r.get('A50_M_min'))} ({r.get('A50_M_min_type')})" if r.get("A50_M_min") else "-")]
                  for r in rows]))
    pathlib.Path(path).write_text("\n".join(L))


def write_orbit_csv(runs, rows, cfg, path):
    gr = {r["id"]: r for r in rows}
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["family", "id", "m1", "m2", "m3", "stratum", "block", "margin_family", "margin", "verdict", "S_bin",
                    "closure_catalogue", "closure_used", "twist_status", "S1", "S2", "S3", "S4", "S5", "Tstar",
                    "dmin_over_rmax", "Y_primary", "Y_plain", "Y_next_rho"]
                   + [f"share_primary_rho{j}" for j in range(len(cfg["o3"]["rho_ladder"]))]
                   + [f"share_plain_rho{j}" for j in range(len(cfg["o3"]["rho_ladder"]))]
                   + ["rho50_primary", "rho50_code", "mean_share_primary", "regular_radius_primary", "kappa_tot",
                      "A50_I1_tot", "A50_I2_tot", "A50_M_min", "cpu_o3"])
        for run in runs:
            for o in run["orbits"]:
                if not usable(o):
                    w.writerow([run["short"], o["id"]] + [""] * 3 + [o.get("stratum"), o.get("block"), o.get("margin_family")]
                               + ["not usable: " + str(o.get("prep_error") or "O3 incomplete")])
                    continue
                g = gr.get(o["id"], {})
                p, q = o["o3"]["primary"], o["o3"]["plain"]
                r50, code = pl.rho50_coded(p, cfg)
                sc = o["scores"]
                w.writerow([run["short"], o["id"], *o["masses"], o["stratum"], o["block"], o["margin_family"],
                            o["label"]["margin"], o["label"]["verdict"], o["S_bin"], o["refine"]["closure_catalogue"],
                            o["refine"]["closure_used"], o["twist"].get("status"), sc.get("S1_resdist"),
                            sc.get("S2_twist_reach"), sc.get("S3_nf_radius"), sc.get("S4_combined"), sc.get("S5_twist_cond"),
                            o["features"]["Tstar"], o["features"]["dmin_over_rmax"], p["Y"], q["Y"], p["Y_next"],
                            *p["share"], *q["share"], r50, code, p["mean_share"], p["regular_radius"],
                            (o.get("conversion") or {}).get("kappa_tot"), g.get("A50_I1_tot"), g.get("A50_I2_tot"),
                            g.get("A50_M_min"), o["cost"]["cpu_o3"]])


# ---------------------------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--config", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("runs", nargs="+")
    a = ap.parse_args()
    cfg = json.loads(pathlib.Path(a.config).read_text())
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    runs = [load_run(d, cfg) for d in a.runs]
    summ = {"config_file": str(pathlib.Path(a.config).resolve()), "config_sha256": pl.sha256(a.config),
            "analysis_code_sha256": pl.sha256(__file__),
            "runs": [{"dir": r["dir"], "name": r["name"], "config_matches": r["config_matches"],
                      "config_sha256": r["used"]["config_sha256"], "code_sha256": r["used"]["code_sha256"],
                      "code_changed_during_run": r["used"].get("code_changed_during_run", [])} for r in runs],
            "families": {}}
    for run in runs:
        if not run["config_matches"]:
            print(f"WARNING: {run['dir']} was produced with a config that differs from {a.config}")
        orbs = [o for o in run["orbits"] if o.get("prep_status") == "ok"]
        summ["families"][run["short"]] = {
            "name": run["name"], "sample": {k: run["sample"][k] for k in (
                "n_family", "population", "verdicts_family", "undecided_by_stratum", "not_in_any_stratum", "block_edges",
                "block_population", "rule", "seed", "n_per_stratum")},
            "labels_summary": run["labels_summary"],
            "refine": {"n": len(orbs), "attempted": sum(o["refine"]["attempted"] for o in orbs),
                       "accepted": sum(o["refine"]["accepted"] for o in orbs),
                       "meets_bound": sum(o["refine"]["meets_bound"] for o in orbs),
                       "closure_catalogue_median_max": [float(np.median([o["refine"]["closure_catalogue"] for o in orbs])),
                                                        float(max(o["refine"]["closure_catalogue"] for o in orbs))] if orbs else None,
                       "closure_used_median_max": [float(np.median([o["refine"]["closure_used"] for o in orbs])),
                                                   float(max(o["refine"]["closure_used"] for o in orbs))] if orbs else None,
                       "margin_change_max": float(max(abs(o["label"]["margin"] - o["margin_family"]) for o in orbs)) if orbs else None,
                       "sign_changed": [o["id"] for o in orbs if (o["label"]["margin"] > 0) != (o["margin_family"] > 0)],
                       "stratum_changed": [o["id"] for o in orbs if o["stratum_refined"] != o["stratum"]],
                       "not_meeting_bound": [o["id"] for o in orbs if not o["refine"]["meets_bound"]]},
            "twist_status_by_stratum": {s["name"]: dict(collections.Counter(
                o["twist"].get("status") for o in orbs if o["stratum"] == s["name"])) for s in cfg["sample"]["strata"]},
            "conversion": {"n": len(run["conv"]),
                           "residual_median_by_rho_max_over_orbits": (np.max([c["residual_median_by_rho"] for c in run["conv"].values()], axis=0).tolist()
                                                                      if run["conv"] else None),
                           "kappa_tot_min_median_max": ([float(f(np.array([c["kappa_tot"] for c in run["conv"].values()])))
                                                         for f in (np.min, np.median, np.max)] if run["conv"] else None),
                           "kappa_spread_p95_over_p05_median": (float(np.median([c["kappa_tot_p05_p50_p95"][2] / c["kappa_tot_p05_p50_p95"][0]
                                                                                 for c in run["conv"].values()])) if run["conv"] else None)},
            "h_regular": h_regular(run, cfg), "o1_o3": o1_o3(run, cfg), "convergence": convergence(run, cfg),
            "cost": cost(run, cfg)}
    rows = graded_rows(runs, cfg)
    summ["h_graded"] = {run["short"]: h_graded([r for r in rows if r["family"] == run["short"]], cfg, run["name"]) for run in runs}
    if len(runs) > 1:
        summ["h_graded"]["pooled (bootstrap inside families)"] = h_graded(rows, cfg, "pooled")
    summ["graded_rows"] = rows
    summ["planning"] = planning(runs, summ, cfg)
    figs = {}
    for run in runs:
        p = out / f"fig_share_{run['short']}.png"
        figs[p.name] = fig_share(run, cfg, p)
    for run in runs:
        p = out / f"fig_scores_rho50_{run['short']}.png"
        figs[p.name] = fig_scores(rows, cfg, p, run["short"])
    figs["fig_calibration.png"] = fig_calibration(rows, cfg, out / "fig_calibration.png")
    figs["fig_o1_o3.png"] = fig_o1_o3(runs, cfg, out / "fig_o1_o3.png")
    summ["figures"] = figs
    pl.write_json(out / "summary.json", summ)
    write_tables(summ, runs, rows, cfg, out / "tables.md")
    write_orbit_csv(runs, rows, cfg, out / "orbit_table.csv")
    print(f"wrote {out}/summary.json, tables.md, orbit_table.csv and figures {[k for k, v in figs.items() if v]}")


if __name__ == "__main__":
    main()
