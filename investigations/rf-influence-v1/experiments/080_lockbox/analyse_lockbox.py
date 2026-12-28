"""Experiment 080: analysis of one run folder (reads stage outputs only; integrates nothing).

    .env/bin/python experiments/080_lockbox/analyse_lockbox.py \
        --config experiments/080_lockbox/config_lockbox.json --run RUN_DIR --out RUN_DIR/analysis

Writes summary.json (every number), verdicts.json (one verdict per hypothesis by the table of
PROTOCOL.md section 7), tables.md (every table) and orbit_table.csv, and prints the verdict table.

What is computed (PROTOCOL sections 6 and 7; items "reported whatever the outcome" included):
  H-regular   Y from the neighbours at o3.y_rho; PRIMARY label "regular and near" WITHOUT the
              drift test, and beside it the label with the drift test; the 2 x 2 table of S_bin
              against Y; balanced accuracy weighted to the family (primary) and equal-strata,
              with intervals; both error rates of S_bin; leave-one-block-out baselines; the
              O1 x O3 table by stratum; undecided orbits three ways; horizon flips.
  H-graded    rho_50 with censoring codes; Spearman of S0..S5 with rho_50 on linearly stable
              sampled orbits with a computable twist; S4 - S0 with its interval; censored
              share; calibration slope of log A_50 on log S4 from the mode-wise draw.
  H-compress  balanced accuracy of C1-K at each K against labeller A's verdict.
  H-boundary  P1 and every label-only baseline at each anchor size; boundary error; the
              post-freeze scores when RUN_DIR/postfreeze/postfreeze_scores.json exists.
  Descriptive labeller B against labeller A on the sampled orbits; catalogue flags against
              labeller A's verdicts for every orbit of the family (needs flags.json).

Conventions fixed here (each is also stated in README.md, "Readings of the protocol"):
  * S_bin = [margin > 0] with the margin of labeller A's label of record (stage A; for sampled
    orbits undecided at rung 0, the ladder of stage B). Orbits still undecided are handled
    three ways (removed, counted stable, counted unstable); the verdict of a bar is taken with
    them REMOVED and the two other ways are printed beside it.
  * Weights: each sampled orbit weighs (orbits of its SAMPLING stratum in the family, stage A)
    / (usable sampled orbits of that stratum). The "undecided" stratum is a sampling stratum.
  * Intervals: percentile bootstrap, orbits resampled inside sampling strata; a "95 % lower
    bound" from the bootstrap is the lower end of the two-sided 95 % interval. Baselines fitted
    to Y are refitted inside every replicate. Bar (ii) of H-regular uses the exact stratified
    bound of PROTOCOL section 7, and bar (i) the exact lower bound for the stratum with margin above 1e-2.
  * Every H-regular table (2 x 2 table, error rates, strata, the three ways, baselines) is
    given for each label of o3.labels: primary (no drift test, departure bound 10), with the
    drift test, and departure bounds 30, 100 and off.
  * A run folder made by the pilot (experiments/070) is also read: its config supplies the
    ladder and thresholds, this config supplies y_rho, the label rule and the bars.
"""
from __future__ import annotations

import argparse
import collections
import csv
import json
import math
import pathlib
import warnings

import lockbox_lib as pl

import numpy as np  # noqa: E402
from scipy import stats  # noqa: E402

from rfi import neighbourhood as nb  # noqa: E402

warnings.filterwarnings("ignore", category=FutureWarning)

SCORE_SHORT = {"S0_margin": "S0", "S1_resdist": "S1", "S2_twist_reach": "S2", "S3_nf_radius": "S3",
               "S4_combined": "S4", "S5_twist_cond": "S5"}
MAIN_LABELS = ("primary", "with_drift")
LABEL_TEXT = {"primary": "PRIMARY: regular and near, no drift test, departure bound 10",
              "with_drift": "with the drift test added (departure bound 10)",
              "departure_30": "no drift test, departure bound 30", "departure_100": "no drift test, departure bound 100",
              "departure_off": "no drift test, departure bound off"}
UNDECIDED = "undecided"


# ---------------------------------------------------------------------------------------------
# small tools (bal_acc, confusion, md_table, fmt, spearman as in the pilot's analysis script)
# ---------------------------------------------------------------------------------------------
def fmt(x, nd=3):
    if x is None or (isinstance(x, float) and not math.isfinite(x)):
        return "-"
    if isinstance(x, (bool, np.bool_)):
        return "yes" if x else "no"
    if isinstance(x, (int, np.integer)):
        return str(int(x))
    if abs(x) < 1e-12:                  # round-off of an interval end that is zero
        x = 0.0
    ax = abs(x)
    if ax != 0 and (ax < 1e-3 or ax >= 1e4):
        return f"{x:.{max(nd - 1, 1)}e}"
    return f"{x:.{nd}f}"


def ci(v, nd=3):
    return "-" if v is None or v[0] is None else f"[{fmt(v[0], nd)}, {fmt(v[1], nd)}]"


def md_table(headers, rows):
    out = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out) + "\n"


def bal_acc(y, p, w=None):
    """Balanced accuracy (mean of the two class recalls of y). NaN if a class of y is absent."""
    y, p = np.asarray(y, dtype=int), np.asarray(p, dtype=int)
    w = np.ones(len(y)) if w is None else np.asarray(w, dtype=float)
    pos, neg = w[y == 1].sum(), w[y == 0].sum()
    if pos == 0 or neg == 0:
        return float("nan")
    return float(0.5 * (w[(y == 1) & (p == 1)].sum() / pos + w[(y == 0) & (p == 0)].sum() / neg))


def cond_share(event, given, w=None):
    """Weighted share of `event` among the items where `given` holds. NaN if none."""
    event, given = np.asarray(event, dtype=bool), np.asarray(given, dtype=bool)
    w = np.ones(len(event)) if w is None else np.asarray(w, dtype=float)
    den = w[given].sum()
    return float(w[given & event].sum() / den) if den > 0 else float("nan")


def confusion(y, p):
    y, p = np.asarray(y, dtype=int), np.asarray(p, dtype=int)
    return {"S1_Y1": int(((p == 1) & (y == 1)).sum()), "S1_Y0": int(((p == 1) & (y == 0)).sum()),
            "S0_Y1": int(((p == 0) & (y == 1)).sum()), "S0_Y0": int(((p == 0) & (y == 0)).sum())}


def spearman(x, y):
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    if len(x) < 3 or np.ptp(x) == 0 or np.ptp(y) == 0:
        return float("nan")
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        return float(stats.spearmanr(x, y).statistic)


def boot(stat, groups, acfg, tag):
    """Percentile bootstrap of a vector statistic stat(index array) -> 1-d array; items are
    resampled inside each group. Returns one dict per component: lo, hi (ends of the two-sided
    interval), sd, usable (share of replicates with a finite value). lo/hi are None when fewer
    than half of the replicates are finite."""
    rng = pl.stable_rng(acfg["bootstrap_seed"], tag)
    groups = np.asarray(groups)
    idx_by = [np.nonzero(groups == g)[0] for g in sorted(set(groups.tolist()))]
    nb_ = int(acfg["bootstrap_n"])
    vals = []
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        for _ in range(nb_):
            ix = np.concatenate([rng.choice(i, len(i), replace=True) for i in idx_by])
            vals.append(np.atleast_1d(np.asarray(stat(ix), dtype=float)))
    vals = np.array(vals)
    a = (1 - acfg["interval"]) / 2
    out = []
    for j in range(vals.shape[1]):
        v = vals[:, j]
        v = v[np.isfinite(v)]
        if len(v) < 0.5 * nb_:
            out.append({"lo": None, "hi": None, "sd": None, "usable": len(v) / nb_})
        else:
            lo, hi = np.quantile(v, [a, 1 - a])
            out.append({"lo": float(lo), "hi": float(hi), "sd": float(v.std()), "usable": len(v) / nb_})
    return out


def pair(b):
    return [b["lo"], b["hi"]]


def clopper_pearson_upper(k, n, conf):
    """One-sided upper confidence bound for a binomial share k / n."""
    if n == 0:
        return None
    if k >= n:
        return 1.0
    return float(stats.beta.ppf(conf, k + 1, n - k))


# ---------------------------------------------------------------------------------------------
# loading
# ---------------------------------------------------------------------------------------------
def load(run_dir, cfg_an):
    d = pathlib.Path(run_dir)
    used = json.loads((d / "config_used.json").read_text())
    cfg_run = used["config"]
    cfg = dict(cfg_run)
    cfg["o3"] = dict(cfg_run["o3"])
    cfg["o3"]["y_rho"] = cfg_an["o3"]["y_rho"]
    cfg["o3"]["labels"] = cfg_an["o3"]["labels"]
    cfg["analysis"] = cfg_an["analysis"]
    for k in ("hcompress", "hboundary"):
        cfg[k] = cfg_run.get(k) or cfg_an[k]
    run = {"dir": str(d), "used": used, "cfg": cfg, "name": f"{used['source']}/{used['subset']}",
           "tier": used.get("tier"), "config_is_analysis_config": cfg_run == cfg_an,
           "sample": json.loads((d / "sample.json").read_text()),
           "prep": {r["id"]: r for r in pl.read_jsonl(d / "prep.jsonl")},
           "stages": pl.read_jsonl(d / "stages.jsonl")}
    neigh = collections.defaultdict(list)
    for r in pl.read_jsonl(d / "neighbours.jsonl"):
        neigh[r["orbit"]].append(r)
    run["neigh"] = neigh
    mw = collections.defaultdict(list)
    for r in pl.read_jsonl(d / "modewise.jsonl"):
        mw[r["orbit"]].append(r)
    run["mw"] = mw
    run["recheck_tol"] = pl.read_jsonl(d / "recheck_tol.jsonl")
    run["recheck_mp"] = pl.read_jsonl(d / "recheck_mp.jsonl")
    run["labeller_b"] = {r["id"]: r for r in pl.read_jsonl(d / "labeller_b.jsonl")}
    run["hcompress"] = {r["id"]: r for r in pl.read_jsonl(d / "hcompress.jsonl")}
    for name, f in (("hboundary", d / "hboundary.json"), ("flags", d / "flags.json"),
                    ("postfreeze", d / "postfreeze" / "postfreeze_scores.json"),
                    ("postfreeze_manifest", d / "postfreeze" / "MANIFEST.json")):
        run[name] = json.loads(f.read_text()) if f.exists() else None
    run["labels_path"] = d / "labels.jsonl"
    return run


def expected_neighbours(cfg):
    o3 = cfg["o3"]
    return len(o3["rho_ladder"]) * int(o3["n_neighbours"]) + int((o3.get("extra") or {}).get("n") or 0)


def build_orbits(run):
    """One dict per sampled orbit with everything the tables need."""
    cfg, samp = run["cfg"], run["sample"]
    o3 = cfg["o3"]
    hp, hc = int(o3["primary_horizon"]), int(o3["check_horizon"])
    expect = expected_neighbours(cfg)
    orbs = []
    for s in samp["sample"]:
        p = run["prep"].get(s["id"]) or {}
        margin = s.get("margin", s.get("margin_family"))
        verdict = s.get("verdict", s.get("verdict_family"))
        o = {"id": s["id"], "stratum": s["stratum"], "stratum_sampling": s.get("stratum_sampling", s["stratum"]),
             "draw": s["draw"], "block": s["block"], "margin": margin, "verdict": verdict,
             "margin_family": s.get("margin_family"), "verdict_family": s.get("verdict_family"),
             "margin_rho": s.get("margin_rho"), "label_prec": s.get("label_prec"),
             "S_bin": int(s["S_bin"]) if "S_bin" in s else int(margin is not None and margin > 0),
             "prep_status": p.get("status"), "prep_error": p.get("error")}
        res = run["neigh"].get(s["id"], [])
        o["n_results"], o["n_expected"] = len(res), expect
        o["usable"] = bool(p.get("status") == "ok" and len(res) == expect)
        if p.get("status") == "ok":
            lab = p["label"]
            o.update({"masses": p["masses"], "features": p["features"], "scores": p["scores"],
                      "twist_status": (p.get("twist") or {}).get("status"),
                      "margin_refined": lab.get("margin"), "verdict_refined": lab.get("verdict"),
                      "S_bin_refined": p.get("S_bin_refined", p.get("S_bin")),
                      "refine": {k: p["refine"].get(k) for k in ("closure_catalogue", "closure_used", "accepted",
                                                                  "attempted", "meets_bound", "method")},
                      "lam_max": lab.get("lam_max"), "angles_turns": lab.get("angles_turns")})
        if o["usable"]:
            o["o3"] = {}
            for v in cfg["o3"]["labels"]:
                thr = pl.label_thresholds(cfg, v)
                o["o3"][v] = pl.summarise_orbit(res, hp, thr, cfg)
                o["o3"][v + "_check"] = pl.summarise_orbit(res, hc, thr, cfg)
            o["o3"]["n_error"] = int(sum(r.get("status") == "error" for r in res))
            o["o3"]["max_energy_err"] = float(max(r.get("energy_err", 0.0) for r in res))
            o["o3"]["cpu_seconds"] = float(sum(r.get("cpu_integrate", 0.0) + r.get("cpu_indicators", 0.0) for r in res))
        orbs.append(o)
    # weights by sampling stratum (shares of the family from stage A)
    pop = samp["population"]
    n_in = collections.Counter(o["stratum_sampling"] for o in orbs if o["usable"])
    for o in orbs:
        o["population_sampling_stratum"] = pop.get(o["stratum_sampling"])
        o["weight"] = (pop[o["stratum_sampling"]] / n_in[o["stratum_sampling"]]) if o["usable"] else None
    return orbs


def side(stratum, cfg):
    for s in cfg["sample"]["strata"]:
        if s["name"] == stratum:
            return "stable" if (s["lo"] is not None and s["lo"] >= 0) else "unstable"
    return None


# ---------------------------------------------------------------------------------------------
# H-regular
# ---------------------------------------------------------------------------------------------
def exact_weighted_upper(n, k, W, alpha):
    """Exact upper bound of bar (ii), PROTOCOL section 7: the largest value of sum_i W_i p_i
    (W normalised to sum 1) over stratum shares p_i for which
    prod_i P(Binomial(n_i, p_i) <= k_i) >= alpha.
    P(Binomial(n, p) <= k) is the survival function at p of a Beta(k + 1, n - k) variable, whose
    logarithm is concave in p, so the problem is convex: at the maximum W_i = lam * h_i(p_i)
    for the strata with p_i > 0, h_i = Beta density / Beta survival function (increasing in p).
    Solved by two nested bisections (on p_i for a given lam, and on lam). A stratum with
    k_i = n_i has no constraint and gets p_i = 1. Returns (bound, list of p_i)."""
    n, k, W = np.asarray(n, dtype=float), np.asarray(k, dtype=float), np.asarray(W, dtype=float)
    use = (n > 0) & (W > 0)
    if not use.any():
        return None, []
    W = np.where(use, W, 0.0) / W[use].sum()
    free = use & (k >= n)
    con = use & ~free
    p = np.where(free, 1.0, 0.0)
    if not con.any():
        return float((W * p).sum()), p.tolist()
    la = math.log(alpha)

    def logF(i, x):
        return float(stats.beta.logsf(x, k[i] + 1, n[i] - k[i]))

    def hazard(i, x):
        return math.exp(float(stats.beta.logpdf(x, k[i] + 1, n[i] - k[i])) - logF(i, x))

    def p_of(i, lam):
        target = W[i] / lam
        lo, hi = 0.0, 1.0 - 1e-13
        if hazard(i, 1e-300 if k[i] > 0 else 0.0) >= target:
            return 0.0
        for _ in range(200):
            mid = 0.5 * (lo + hi)
            if hazard(i, mid) < target:
                lo = mid
            else:
                hi = mid
        return 0.5 * (lo + hi)
    idx = np.nonzero(con)[0]

    def G(loglam):
        lam = math.exp(loglam)
        ps = [p_of(i, lam) for i in idx]
        return sum(logF(i, x) for i, x in zip(idx, ps)), ps
    lo, hi = -60.0, 60.0                       # G(lo) -> -inf (all p_i -> 1), G(hi) -> 0 (all p_i -> 0)
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if G(mid)[0] < la:
            lo = mid
        else:
            hi = mid
    _, ps = G(hi)                              # feasible side
    for i, x in zip(idx, ps):
        p[i] = x
    return float((W * p).sum()), p.tolist()


def weighted_cells(y, s, w):
    """Weighted masses of the four cells of the 2 x 2 table (family-scaled)."""
    y, s, w = np.asarray(y, dtype=int), np.asarray(s, dtype=int), np.asarray(w, dtype=float)
    return (float(w[(s == 1) & (y == 1)].sum()), float(w[(s == 1) & (y == 0)].sum()),
            float(w[(s == 0) & (y == 1)].sum()), float(w[(s == 0) & (y == 0)].sum()))


def bal_acc_with_unstable_share(y, s, w, u):
    """Weighted balanced accuracy with the share of linearly unstable orbits that have Y = 1
    set to u (the masses of the two cells with S = 0 are redistributed; the cells with S = 1 are
    kept): the second lower bound of bar (i), PROTOCOL section 7."""
    A, B, C, D = weighted_cells(y, s, w)
    U = C + D
    Cu, Du = u * U, (1.0 - u) * U
    if A + Cu == 0 or B + Du == 0:
        return float("nan")
    return float(0.5 * (A / (A + Cu) + Du / (B + Du)))


def lobo_fit_predict(Xs, blocks, y, bcfg):
    """Leave-one-block-out predictions of Y by the two baselines that use no linearised
    equation (as in the pilot: features standardised on the training folds, unweighted fit).
    Xs: dict name -> feature matrix. Returns (dict name -> 0/1 predictions, notes)."""
    from sklearn.linear_model import LogisticRegression
    from sklearn.neighbors import KNeighborsClassifier
    from sklearn.preprocessing import StandardScaler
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
            X = Xs[name]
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


def features(o, names):
    f = o["features"]
    vals = {"log_Tstar": math.log(f["Tstar"]), "dmin_over_rmax": f["dmin_over_rmax"],
            "log_m1_over_m3": math.log(f["m1_over_m3"]), "log_m2_over_m3": math.log(f["m2_over_m3"])}
    return [vals[n] for n in names]


def regular_stats(y, s, w, groups, acfg, tag, base=None):
    """One predictor s of the outcome y on a weighted stratified sample: table, balanced
    accuracy (weighted to the family and equal-strata), both error rates, bootstrap intervals,
    the exact upper bound of bar (ii) and the two lower bounds of bar (i).
    base (optional): {"Xs": feature matrices, "blocks": array, "cfg": baselines config}; the
    baselines are then fitted leave-one-block-out, and REFITTED inside every bootstrap
    replicate (PROTOCOL section 6)."""
    y, s, w, groups = np.asarray(y, dtype=int), np.asarray(s, dtype=int), np.asarray(w, dtype=float), np.asarray(groups)
    names = ["logistic", "knn"] if base else []

    def stat(ix, full=False):
        yy, ss, ww = y[ix], s[ix], w[ix]
        v = [bal_acc(yy, ss), bal_acc(yy, ss, ww), cond_share(yy == 1, ss == 0, ww), cond_share(yy == 0, ss == 1, ww),
             cond_share(yy == 1, ss == 0), cond_share(yy == 0, ss == 1)]
        if base:
            if 0 < yy.sum() < len(yy):
                pr, notes = lobo_fit_predict({k: X[ix] for k, X in base["Xs"].items()}, base["blocks"][ix], yy, base["cfg"])
                for nme in names:
                    pp = pr[nme]
                    v += [bal_acc(yy, pp), bal_acc(yy, pp, ww), bal_acc(yy, ss) - bal_acc(yy, pp),
                          bal_acc(yy, ss, ww) - bal_acc(yy, pp, ww)]
                if full:
                    stat.preds, stat.notes = pr, notes
            else:
                v += [float("nan")] * (4 * len(names))
        return v
    full = stat(np.arange(len(y)), full=True)
    b = boot(stat, groups, acfg, tag)
    n0, k0 = int((s == 0).sum()), int(((s == 0) & (y == 1)).sum())
    n1, k1 = int((s == 1).sum()), int(((s == 1) & (y == 0)).sum())
    # exact bound of bar (ii): strata of the linearly unstable orbits
    rows = []
    for g in sorted(set(groups[s == 0].tolist())):
        m = (groups == g) & (s == 0)
        rows.append({"stratum": g, "n": int(m.sum()), "k": int((y[m] == 1).sum()), "weight": float(w[m].sum())})
    ub, ps = exact_weighted_upper([r["n"] for r in rows], [r["k"] for r in rows], [r["weight"] for r in rows],
                                  acfg["exact_bound_alpha"]) if rows else (None, [])
    tot = sum(r["weight"] for r in rows)
    for r, pv in zip(rows, ps):
        r["weight_share"] = r["weight"] / tot if tot else None
        r["p_at_the_bound"] = pv
    # exact bound of bar (i) (PROTOCOL section 7 as frozen): linearly stable orbits of the strata
    # named in bars.h_regular.healthy_strata (margin above 1e-2); upper bound of the weighted share with Y = 0, hence a lower bound of
    # the weighted share with Y = 1
    hb = acfg["bars"]["h_regular"]
    hrows = []
    for g in hb["healthy_strata"]:
        m = (groups == g) & (s == 1)
        if m.any():
            hrows.append({"stratum": g, "n": int(m.sum()), "k_Y0": int((y[m] == 0).sum()), "weight": float(w[m].sum())})
    hub, hps = exact_weighted_upper([r["n"] for r in hrows], [r["k_Y0"] for r in hrows], [r["weight"] for r in hrows],
                                    acfg["exact_bound_alpha"]) if hrows else (None, [])
    htot = sum(r["weight"] for r in hrows)
    for r, pv in zip(hrows, hps):
        r["weight_share"] = r["weight"] / htot if htot else None
        r["p_Y0_at_the_bound"] = pv
    hn = sum(r["n"] for r in hrows)
    hk = sum(r["k_Y0"] for r in hrows)
    hshare = (1.0 - sum(r["weight"] * r["k_Y0"] / r["n"] for r in hrows) / htot) if htot else None
    ba_ub = bal_acc_with_unstable_share(y, s, w, ub) if ub is not None else float("nan")
    lows = [v for v in (b[1]["lo"], ba_ub) if v is not None and math.isfinite(v)]
    out = {"n": int(len(y)), "table": confusion(y, s), "n_Y1": int(y.sum()), "n_Y0": int((1 - y).sum()),
           "weighted_table_family_scaled": dict(zip(("S1_Y1", "S1_Y0", "S0_Y1", "S0_Y0"), weighted_cells(y, s, w))),
           "balanced_accuracy_weighted": full[1], "balanced_accuracy_weighted_ci": pair(b[1]),
           "balanced_accuracy_equal_strata": full[0], "balanced_accuracy_equal_strata_ci": pair(b[0]),
           "bootstrap_usable_share": b[1]["usable"],
           "balanced_accuracy_weighted_with_unstable_share_at_its_upper_bound": ba_ub,
           "balanced_accuracy_weighted_lower_bound_of_the_bar": min(lows) if len(lows) == 2 else None,
           "unstable_with_Y1": {"count": k0, "n_unstable": n0, "share_unweighted": full[4],
                                "share_weighted": full[2], "share_weighted_bootstrap_ci": pair(b[2]),
                                "exact_upper_bound": ub, "exact_bound_alpha": acfg["exact_bound_alpha"], "strata": rows},
           "healthy_stable_with_Y1": {"strata": hrows, "n": hn, "count_Y1": hn - hk, "share_weighted": hshare,
                                      "exact_lower_bound": (1.0 - hub) if hub is not None else None,
                                      "exact_bound_alpha": acfg["exact_bound_alpha"]},
           "stable_with_Y0": {"count": k1, "n_stable": n1, "share_unweighted": full[5], "share_unweighted_ci": pair(b[5]),
                              "share_weighted": full[3], "share_weighted_ci": pair(b[3])},
           "baselines": {}}
    if base and hasattr(stat, "preds"):
        for j, nme in enumerate(names):
            o = 6 + 4 * j
            out["baselines"][nme] = {
                "table": confusion(y, stat.preds[nme]),
                "balanced_accuracy_weighted": full[o + 1], "balanced_accuracy_weighted_ci": pair(b[o + 1]),
                "balanced_accuracy_equal_strata": full[o], "balanced_accuracy_equal_strata_ci": pair(b[o]),
                "S_bin_minus_baseline_weighted": full[o + 3], "S_bin_minus_baseline_weighted_ci": pair(b[o + 3]),
                "S_bin_minus_baseline_equal_strata": full[o + 2], "S_bin_minus_baseline_equal_strata_ci": pair(b[o + 2]),
                "bootstrap_usable_share": b[o + 3]["usable"]}
        out["baseline_notes"] = stat.notes
        out["baselines_refitted_in_every_bootstrap_replicate"] = True
    return out


def regular_verdict(st, strata_pop, bars):
    """The rule of PROTOCOL section 7 for H-regular, from one regular_stats result."""
    lo = st["balanced_accuracy_weighted_lower_bound_of_the_bar"]
    ub = st["unstable_with_Y1"]["exact_upper_bound"]
    unin = []
    if st["n_Y1"] < bars["min_orbits_per_Y_class"] or st["n_Y0"] < bars["min_orbits_per_Y_class"]:
        unin.append(f"fewer than {bars['min_orbits_per_Y_class']} sampled orbits in a class of Y "
                    f"(Y = 1: {st['n_Y1']}, Y = 0: {st['n_Y0']})")
    if min(strata_pop["stable"], strata_pop["unstable"]) < bars["min_populated_strata_per_side"]:
        unin.append(f"fewer than {bars['min_populated_strata_per_side']} populated strata on a side of zero "
                    f"(linearly stable side: {strata_pop['stable']}, unstable side: {strata_pop['unstable']})")
    hs = st["healthy_stable_with_Y1"]
    hl = hs["exact_lower_bound"]
    if hs["n"] < bars["min_healthy_orbits"]:
        unin.append(f"fewer than {bars['min_healthy_orbits']} sampled linearly stable orbits with margin above 1e-2 ({hs['n']})")
    c1 = hl is not None and hl >= bars["healthy_Y1_share_lower_min"]
    c2 = ub is not None and ub <= bars["unstable_Y1_share_upper_max"]
    v = "uninformative" if unin else ("met" if (c1 and c2) else "not met")
    return {"verdict": v, "uninformative_because": unin,
            "condition_i": {"what": "weighted share with Y = 1 among linearly stable orbits of the strata named in bars.h_regular.healthy_strata (margin above 1e-2)",
                            "count_Y1": hs["count_Y1"], "n": hs["n"], "weighted_share": hs["share_weighted"],
                            "exact_lower_bound": hl, "needs_at_least": bars["healthy_Y1_share_lower_min"], "holds": bool(c1)},
            "reported_balanced_accuracy": {"weighted": st["balanced_accuracy_weighted"],
                            "bootstrap_lower_bound": st["balanced_accuracy_weighted_ci"][0],
                            "value_with_unstable_share_at_its_upper_bound":
                                st["balanced_accuracy_weighted_with_unstable_share_at_its_upper_bound"],
                            "smaller_of_the_two": lo},
            "condition_ii": {"weighted_share": st["unstable_with_Y1"]["share_weighted"], "exact_upper_bound": ub,
                             "needs_at_most": bars["unstable_Y1_share_upper_max"], "holds": bool(c2)}}


def h_regular(orbs, run, variant, horizon="", with_baselines=False, sbin_key="S_bin"):
    """H-regular for one regularity label. Undecided orbits three ways (PROTOCOL section 3):
    removed (the way the verdict is taken from), counted stable, counted unstable."""
    cfg = run["cfg"]
    acfg, bars = cfg["analysis"], cfg["analysis"]["bars"]["h_regular"]
    U = [o for o in orbs if o["usable"]]
    res = {"variant": variant + horizon, "label": cfg["o3"]["labels"][variant], "n_sampled": len(orbs), "n_usable": len(U),
           "not_usable": [{"id": o["id"], "prep_status": o["prep_status"], "n_results": o["n_results"],
                           "n_expected": o["n_expected"]} for o in orbs if not o["usable"]]}
    if not U:
        res["verdict"] = {"verdict": "uninformative", "uninformative_because": ["no usable orbit"]}
        return res
    y = np.array([o["o3"][variant + horizon]["Y"] for o in U])
    s = np.array([o[sbin_key] if o.get(sbin_key) is not None else o["S_bin"] for o in U])
    w = np.array([o["weight"] for o in U])
    g = np.array([o["stratum_sampling"] for o in U])
    und = np.array([o["verdict"] not in ("stable", "unstable") for o in U])
    keep = ~und
    tag = f"{run['name']}:{variant}{horizon}:{sbin_key}"
    res["undecided_in_sample"] = int(und.sum())

    def pop_strata(mask):
        c = collections.Counter(side(st, cfg) for st in {U[i]["stratum"] for i in np.nonzero(mask)[0]})
        return {"stable": c.get("stable", 0), "unstable": c.get("unstable", 0)}
    base = None
    if with_baselines:
        blocks = np.array([o["block"] for o in U])
        if len(set(blocks[keep].tolist())) < 2:
            res["baseline_notes"] = ["fewer than two populated blocks: the leave-one-block-out baselines are not computed"]
        elif not (0 < y[keep].sum() < keep.sum()):
            res["baseline_notes"] = ["one outcome class only: balanced accuracy and baselines are not defined"]
        else:
            Xs = {k: np.array([features(o, acfg["baselines"][k]["features"]) for o in U]) for k in ("logistic", "knn")}
            base = {"Xs": {k: X[keep] for k, X in Xs.items()}, "blocks": blocks[keep], "cfg": acfg["baselines"]}
            res["blocks"] = dict(collections.Counter(blocks[keep].tolist()))
            res["blocks_Y1"] = dict(collections.Counter(blocks[keep][y[keep] == 1].tolist()))
            maj = int(round(y[keep].mean() + 1e-9))
            res["majority_class"] = {"prediction": maj, "balanced_accuracy": 0.5, "accuracy": float((y[keep] == maj).mean())}
    ways = {}
    if keep.any():
        # the weights stay those of the sampling design: the orbits of the "undecided" sampling
        # stratum that the ladder decided keep the weight of their pool
        ways["removed"] = regular_stats(y[keep], s[keep], w[keep], g[keep], acfg, tag + ":removed", base)
    ways["counted_stable"] = regular_stats(y, np.where(und, 1, s), w, g, acfg, tag + ":und1")
    ways["counted_unstable"] = regular_stats(y, np.where(und, 0, s), w, g, acfg, tag + ":und0")
    masks = {"removed": keep, "counted_stable": np.ones(len(U), bool), "counted_unstable": np.ones(len(U), bool)}
    res["ways"] = {k: {"stats": v, "populated_strata": pop_strata(masks[k]),
                       "verdict": regular_verdict(v, pop_strata(masks[k]), bars)} for k, v in ways.items()}
    first = "removed" if "removed" in ways else "counted_stable"
    res["verdict_taken_from"] = first
    res["stats"] = ways[first]
    res["verdict"] = dict(res["ways"][first]["verdict"])
    res["verdict"]["same_under_all_three_ways"] = bool(
        all(v["verdict"]["verdict"] == res["verdict"]["verdict"] for v in res["ways"].values()))
    res["verdict"]["by_way"] = {k: v["verdict"]["verdict"] for k, v in res["ways"].items()}
    # per stratum (final stratum; all usable orbits, S_bin by the sign of the margin for the undecided row)
    rows = []
    for name in [x["name"] for x in cfg["sample"]["strata"]] + [UNDECIDED]:
        m = np.array([o["stratum"] == name for o in U])
        row = {"stratum": name, "n": int(m.sum())}
        if m.any():
            agree = int((y[m] == s[m]).sum())
            n1, n0 = int((s[m] == 1).sum()), int((s[m] == 0).sum())
            k1, k0 = int(((s[m] == 1) & (y[m] == 0)).sum()), int(((s[m] == 0) & (y[m] == 1)).sum())
            row.update({"S_bin_1": n1, "Y_1": int(y[m].sum()), "agree": agree, "agree_wilson": list(nb.wilson(agree, int(m.sum()))),
                        "stable_with_Y0": k1, "stable_with_Y0_wilson": list(nb.wilson(k1, n1)) if n1 else None,
                        "unstable_with_Y1": k0, "unstable_with_Y1_wilson": list(nb.wilson(k0, n0)) if n0 else None})
        rows.append(row)
    res["by_stratum"] = rows
    return res


def o1_o3(orbs, run):
    cfg, samp = run["cfg"], run["sample"]
    U = [o for o in orbs if o["usable"]]
    texts = {s["name"]: s["text"] for s in cfg["sample"]["strata"]}
    texts[UNDECIDED] = "undecided by labeller A after the ladder"
    rows = []
    for name in [x["name"] for x in cfg["sample"]["strata"]] + [UNDECIDED]:
        allo = [o for o in orbs if o["stratum"] == name]
        sub = [o for o in U if o["stratum"] == name]
        row = {"stratum": name, "text": texts[name], "population_stage_A": samp["population"].get(name, 0),
               "sampled": len(allo), "usable": len(sub),
               "from_undecided_pool": sum(o["stratum_sampling"] == UNDECIDED for o in allo)}
        if sub:
            jy = sub[0]["o3"]["primary"]["y_rho_index"]
            sh = [o["o3"]["primary"]["share"][jy] for o in sub]
            cnt = collections.Counter()
            for o in sub:
                cnt.update(o["o3"]["primary"]["counts"][jy])
            row.update({"S_bin_1": sum(o["S_bin"] for o in sub),
                        "verdict_undecided": sum(o["verdict"] not in ("stable", "unstable") for o in sub),
                        "Y1_primary": sum(o["o3"]["primary"]["Y"] for o in sub),
                        "Y1_with_drift": sum(o["o3"]["with_drift"]["Y"] for o in sub),
                        "Y1_primary_check_horizon": sum(o["o3"]["primary_check"]["Y"] for o in sub),
                        "Y1_by_label": {v: sum(o["o3"][v]["Y"] for o in sub) for v in cfg["o3"]["labels"]},
                        "share_median": float(np.median(sh)), "share_min": float(min(sh)), "share_max": float(max(sh)),
                        "share_with_drift_median": float(np.median([o["o3"]["with_drift"]["share"][jy] for o in sub])),
                        "neighbour_labels_at_y_rho": dict(cnt),
                        "disagree_primary": sum(o["S_bin"] != o["o3"]["primary"]["Y"] for o in sub),
                        "disagree_with_drift": sum(o["S_bin"] != o["o3"]["with_drift"]["Y"] for o in sub)})
        rows.append(row)
    dis = []
    for o in U:
        p = o["o3"]["primary"]
        if o["S_bin"] != p["Y"]:
            jy = p["y_rho_index"]
            dis.append({"id": o["id"], "stratum": o["stratum"], "S_bin": o["S_bin"], "Y": p["Y"], "margin": o["margin"],
                        "margin_rho": o.get("margin_rho"), "verdict": o["verdict"], "share": p["share"][jy],
                        "share_with_drift": o["o3"]["with_drift"]["share"][jy],
                        "share_check_horizon": o["o3"]["primary_check"]["share"][jy], "counts": p["counts"][jy],
                        "lam_max": o.get("lam_max"), "slow_angle_turns": (o.get("angles_turns") or [None])[0]})
    return {"rows": rows, "disagreements": dis}


# ---------------------------------------------------------------------------------------------
# H-graded
# ---------------------------------------------------------------------------------------------
def modewise_summary(o, run, variant):
    """Mode-wise draw of one orbit (as in the pilot): per type the share per rung, the exact
    action of each rung, and A_50 by log interpolation where the share first falls through 1/2."""
    cfg = run["cfg"]
    rs = run["mw"].get(o["id"])
    if not rs:
        return None
    thr = pl.label_thresholds(cfg, variant)
    hp = cfg["o3"]["primary_horizon"]
    out = {}
    for typ in cfg["modewise"]["types"]:
        sel = [r for r in rs if r["type"] == typ and r.get("status") != "error"]
        if not sel:
            continue
        rows = sorted(nb.share_table(sel, hp, thr), key=lambda r: r["rho_index"])
        acts = [float(np.mean([r["A1"] + r["A2"] for r in sel if r["rho_index"] == row["rho_index"]])) for row in rows]
        r50 = nb.regular_radius(rows, cfg["o3"]["regular_radius_level"])["rho_50"]
        if r50 is None:
            a50, code = acts[-1], 1
        elif r50 == 0.0:
            a50, code = acts[0], -1
        else:
            a50, code = acts[0] * (r50 / rows[0]["rho"]) ** 2, 0
        out[typ] = {"share": [r["share"] for r in rows], "n": [r["n"] for r in rows], "action": acts, "A_50": a50,
                    "code": code}
    return out


def h_graded(orbs, run, variant, horizon="", undecided_counted_stable=False):
    """H-graded on the linearly stable sampled orbits with a computable twist. Linearly stable =
    decided verdict of labeller A; with undecided_counted_stable the undecided orbits are added
    (the third way, "counted unstable", equals the first for this hypothesis)."""
    cfg = run["cfg"]
    acfg, bars = cfg["analysis"], cfg["analysis"]["bars"]["h_graded"]
    st = [o for o in orbs if o["usable"] and (o["verdict"] == "stable" or (
        undecided_counted_stable and o["verdict"] not in ("stable", "unstable")))]
    res = {"variant": variant + horizon, "undecided_counted_stable": undecided_counted_stable,
           "n_linearly_stable_usable": len(st),
           "twist_status": dict(collections.Counter(str(o.get("twist_status")) for o in st))}
    g = [o for o in st if o.get("twist_status") == "ok" and o["scores"].get("S4_combined") is not None]
    rows = []
    for o in g:
        r50, code = pl.rho50_coded(o["o3"][variant + horizon], cfg)
        rows.append({"id": o["id"], "stratum": o["stratum"], "stratum_sampling": o["stratum_sampling"],
                     "margin": o["margin"], "scores": o["scores"], "rho50": r50, "code": code,
                     "mean_share": o["o3"][variant + horizon]["mean_share"]})
    n = len(rows)
    codes = collections.Counter(r["code"] for r in rows)
    cens = (n - codes.get(0, 0)) / n if n else None
    res.update({"n": n, "rho50_inside_ladder": codes.get(0, 0), "rho50_below_ladder": codes.get(-1, 0),
                "rho50_above_ladder": codes.get(1, 0), "censored_share": cens, "rows": rows})
    unin = []
    if n < bars["min_orbits"]:
        unin.append(f"fewer than {bars['min_orbits']} linearly stable sampled orbits with a computable twist ({n})")
    if cens is not None and cens > bars["max_censored_share"]:
        unin.append(f"more than one third of them with a censored rho_50 ({codes.get(-1, 0) + codes.get(1, 0)} of {n})")
    if n < 4:
        res["verdict"] = {"verdict": "uninformative", "uninformative_because": unin or ["fewer than 4 orbits"]}
        return res
    y = np.array([r["rho50"] for r in rows], dtype=float)
    grp = np.array([r["stratum_sampling"] for r in rows])
    S = {k: np.array([np.nan if r["scores"].get(k) is None else r["scores"][k] for r in rows], dtype=float)
         for k in acfg["graded_scores"]}

    def sp(k, ix):
        m = np.isfinite(S[k][ix])
        return spearman(S[k][ix][m], y[ix][m])

    def spd(a, b_, ix):
        m = np.isfinite(S[a][ix]) & np.isfinite(S[b_][ix])
        return spearman(S[a][ix][m], y[ix][m]) - spearman(S[b_][ix][m], y[ix][m])
    names = list(acfg["graded_scores"])
    diffs = [tuple(d) for d in acfg["graded_differences"]]

    def stat(ix):
        return [sp(k, ix) for k in names] + [spd(a, b_, ix) for a, b_ in diffs]
    full = stat(np.arange(n))
    b = boot(stat, grp, acfg, f"{run['name']}:graded:{variant}{horizon}:{undecided_counted_stable}")
    res["spearman"] = {SCORE_SHORT[k]: {"rho": full[i], "ci": pair(b[i]), "n": int(np.isfinite(S[k]).sum())}
                       for i, k in enumerate(names)}
    # beside it, NOT used by the bar: the same bootstrap with the orbits resampled as one group
    # (resampling inside margin strata keeps the composition in S0 fixed, which narrows intervals
    # of statistics that involve S0)
    b1 = boot(stat, np.zeros(n, dtype=int), acfg, f"{run['name']}:graded1:{variant}{horizon}:{undecided_counted_stable}")
    res["difference"] = {f"{SCORE_SHORT[a]}-{SCORE_SHORT[b_]}": {"value": full[len(names) + j], "ci": pair(b[len(names) + j]),
                                                                 "sd": b[len(names) + j]["sd"],
                                                                 "ci_one_group_not_used_by_the_bar": pair(b1[len(names) + j])}
                         for j, (a, b_) in enumerate(diffs)}
    d = res["difference"]["S4-S0"]
    c1 = math.isfinite(d["value"]) and d["value"] >= bars["min_difference"]
    c2 = d["ci"][0] is not None and d["ci"][0] > bars["lower_bound_above"]
    res["verdict"] = {"verdict": "uninformative" if unin else ("met" if (c1 and c2) else "not met"),
                      "uninformative_because": unin,
                      "difference_S4_minus_S0": d["value"], "needs_at_least": bars["min_difference"],
                      "lower_bound": d["ci"][0], "lower_bound_needs_above": bars["lower_bound_above"],
                      "holds": bool(c1 and c2)}
    # the two baselines on every linearly stable usable orbit (twist not needed)
    allr = [o for o in st if o["scores"].get("S1_resdist") is not None]
    if len(allr) >= 4:
        yy = [pl.rho50_coded(o["o3"][variant + horizon], cfg)[0] for o in allr]
        res["baselines_all_linearly_stable"] = {"n": len(allr), "S0": spearman([o["scores"]["S0_margin"] for o in allr], yy),
                                                "S1": spearman([o["scores"]["S1_resdist"] for o in allr], yy)}
    return res


def calibration(orbs, run, variant):
    """Slope of log10 A_50 on log10 S4, A_50 from the mode-wise draw (smallest of the types whose
    share falls through 1/2 inside the ladder). No bar."""
    cfg = run["cfg"]
    acfg = cfg["analysis"]
    key = acfg["calibration_score"]
    per, pts = [], []
    for o in orbs:
        if not o["usable"] or o["id"] not in run["mw"]:
            continue
        mw = modewise_summary(o, run, variant)
        if not mw:
            continue
        ok = {t: v["A_50"] for t, v in mw.items() if v["code"] == 0}
        a50 = min(ok.values()) if ok else None
        s4 = (o.get("scores") or {}).get(key)
        per.append({"id": o["id"], "stratum": o["stratum"], "score": s4, "A_50": a50,
                    "type": min(ok, key=ok.get) if ok else None, "codes": {t: v["code"] for t, v in mw.items()},
                    "A_50_by_type": {t: v["A_50"] for t, v in mw.items()}})
        if a50 and s4 and s4 > 0:
            pts.append((math.log10(s4), math.log10(a50)))
    res = {"variant": variant, "score": SCORE_SHORT[key], "n_orbits_run": len(per), "n_with_A50_inside_ladder": len(pts),
           "orbits": per, "expected_slope": 1.0}
    if len(pts) >= 4:
        x, yv = np.array([p[0] for p in pts]), np.array([p[1] for p in pts])

        def fit(ix):
            if np.ptp(x[ix]) == 0:
                return [np.nan, np.nan]
            sl, ic = np.polyfit(x[ix], yv[ix], 1)
            return [sl, ic]
        full = fit(np.arange(len(x)))
        b = boot(fit, np.zeros(len(x), dtype=int), acfg, f"{run['name']}:cal:{variant}")
        res.update({"slope": float(full[0]), "slope_ci": pair(b[0]), "intercept": float(full[1]), "intercept_ci": pair(b[1]),
                    "median_log10_A50_over_score": float(np.median(yv - x))})
    else:
        res["note"] = "fewer than 4 orbits with A_50 inside the ladder: no slope"
    return res


# ---------------------------------------------------------------------------------------------
# convergence: horizon flips and re-checks
# ---------------------------------------------------------------------------------------------
def convergence(orbs, run):
    cfg = run["cfg"]
    hp, hc = cfg["o3"]["primary_horizon"], cfg["o3"]["check_horizon"]
    U = [o for o in orbs if o["usable"]]
    out = {"horizons": [hc, hp]}
    allres = [r for o in U for r in run["neigh"][o["id"]]]
    for v in MAIN_LABELS:
        thr = pl.label_thresholds(cfg, v)
        blk = {"by_stratum": [], "all": nb.flip_rate(allres, hc, hp, thr) if allres else None}
        for name in [x["name"] for x in cfg["sample"]["strata"]] + [UNDECIDED]:
            res = [r for o in U if o["stratum"] == name for r in run["neigh"][o["id"]]]
            if res:
                blk["by_stratum"].append({"stratum": name, **nb.flip_rate(res, hc, hp, thr)})
        yc = [o["o3"][v + "_check"]["Y"] for o in U]
        yp = [o["o3"][v]["Y"] for o in U]
        blk["orbit_Y_flips"] = {"n": len(U), "1_to_0": int(sum(a == 1 and b == 0 for a, b in zip(yc, yp))),
                                "0_to_1": int(sum(a == 0 and b == 1 for a, b in zip(yc, yp))),
                                "ids": [o["id"] for o, a, b in zip(U, yc, yp) if a != b]}
        st = [o for o in U if o["verdict"] == "stable"]
        if len(st) >= 4:
            a = [pl.rho50_coded(o["o3"][v + "_check"], cfg)[0] for o in st]
            b = [pl.rho50_coded(o["o3"][v], cfg)[0] for o in st]
            blk["rho50_rank_agreement"] = {"n": len(st), "spearman": spearman(a, b)}
        if run["recheck_tol"]:
            blk["recheck_tol"] = {"tol": cfg["recheck_tol"]["tol"], **nb.paired_flip_rate(allres, run["recheck_tol"], hp, thr)}
        mp = [r for r in run["recheck_mp"] if "|mp|" in r["id"]]
        ref = [r for r in run["recheck_mp"] if "|mpref|" in r["id"]]
        if mp and ref:
            h = cfg["recheck_mp"]["horizons"][-1]
            blk["recheck_mp"] = {"prec": cfg["recheck_mp"]["prec"], "horizon": h, "orbits": sorted({r["orbit"] for r in mp}),
                                 **nb.paired_flip_rate(ref, mp, h, thr),
                                 "errors": int(sum(r.get("status") == "error" for r in mp))}
        out[v] = blk
    out["max_energy_err"] = float(max((o["o3"]["max_energy_err"] for o in U), default=0.0))
    out["neighbour_errors"] = int(sum(o["o3"]["n_error"] for o in U))
    return out


# ---------------------------------------------------------------------------------------------
# H-compress
# ---------------------------------------------------------------------------------------------
def h_compress(orbs, run):
    cfg = run["cfg"]
    acfg, bars, hc = cfg["analysis"], cfg["analysis"]["bars"]["h_compress"], cfg["hcompress"]
    if not run["hcompress"]:
        return {"note": "hcompress.jsonl not found: stage F was not run on this folder",
                "verdict": {"verdict": "not evaluated", "why": "stage output missing"}}
    pop = run["sample"]["population"]
    have = [o for o in orbs if o["id"] in run["hcompress"]]
    n_in = collections.Counter(o["stratum_sampling"] for o in have)
    w_all = np.array([pop[o["stratum_sampling"]] / n_in[o["stratum_sampling"]] for o in have])
    dec = np.array([o["verdict"] in ("stable", "unstable") for o in have])
    lab = np.array([o["S_bin"] for o in have])                 # equals the verdict where decided
    grp = np.array([o["stratum_sampling"] for o in have])
    res = {"n_sampled": len(orbs), "n_with_output": len(have), "n_decided": int(dec.sum()),
           "n_linearly_stable": int((dec & (lab == 1)).sum()), "n_linearly_unstable": int((dec & (lab == 0)).sum()),
           "table_not_converged": [o["id"] for o in have if run["hcompress"][o["id"]].get("status") == "ok"
                                   and not run["hcompress"][o["id"]].get("table_converged")],
           "errors": [o["id"] for o in have if run["hcompress"][o["id"]].get("status") != "ok"],
           "clock_p": hc["clock_p"], "by_K": {}}
    for K in hc["K"]:
        pred, fail, marg = [], [], []
        for o in have:
            h = run["hcompress"][o["id"]]
            k = (h.get("K") or {}).get(str(int(K)))
            bad = h.get("status") != "ok" or not h.get("table_converged") or k is None
            fail.append(bad)
            marg.append(bool(k and k.get("marginal")))
            # a failure of the candidate is scored as a wrong prediction (020 README section 6, item 4)
            pred.append((1 - o["S_bin"]) if bad else int(k["predicted_stable"]))
        pred, fail, marg = np.array(pred), np.array(fail), np.array(marg)

        def stat(ix, pred=pred):
            m = dec[ix]
            return [bal_acc(lab[ix][m], pred[ix][m]), bal_acc(lab[ix][m], pred[ix][m], w_all[ix][m])]
        full = stat(np.arange(len(have)))
        b = boot(stat, grp, acfg, f"{run['name']}:hcompress:{K}")
        keep = dec & ~marg
        blk = {"K": int(K), "table": confusion(lab[dec], pred[dec]), "failures_scored_wrong": int((fail & dec).sum()),
               "predicted_stable": int(pred[dec].sum()), "marginal_predictions": int((marg & dec).sum()),
               "balanced_accuracy": full[0], "balanced_accuracy_ci": pair(b[0]),
               "balanced_accuracy_weighted": full[1], "balanced_accuracy_weighted_ci": pair(b[1]),
               "balanced_accuracy_marginal_predictions_removed": bal_acc(lab[keep], pred[keep]),
               "undecided_three_ways": {"removed": full[0], "counted_stable": bal_acc(np.where(dec, lab, 1), pred),
                                        "counted_unstable": bal_acc(np.where(dec, lab, 0), pred)}}
        res["by_K"][str(int(K))] = blk
    res["constant_classifiers"] = {"always_unstable_or_always_stable": 0.5, "majority": 0.5,
                                   "K_0": (res["by_K"].get("0") or {}).get("balanced_accuracy")}
    unin = []
    if min(res["n_linearly_stable"], res["n_linearly_unstable"]) < bars["min_orbits_per_verdict"]:
        unin.append(f"fewer than {bars['min_orbits_per_verdict']} sampled orbits of a verdict (linearly stable: "
                    f"{res['n_linearly_stable']}, linearly unstable: {res['n_linearly_unstable']})")
    bk = res["by_K"][str(int(hc["bar_K"]))]
    ok = math.isfinite(bk["balanced_accuracy"]) and bk["balanced_accuracy"] >= bars["min_bal_acc"]
    res["verdict"] = {"verdict": "uninformative" if unin else ("met" if ok else "not met"), "uninformative_because": unin,
                      "K": int(hc["bar_K"]), "balanced_accuracy": bk["balanced_accuracy"], "needs_at_least": bars["min_bal_acc"],
                      "holds": bool(ok)}
    return res


# ---------------------------------------------------------------------------------------------
# H-boundary
# ---------------------------------------------------------------------------------------------
def _ba(x):
    return x if (x is not None and isinstance(x, (int, float)) and math.isfinite(x)) else None


def h_boundary(run):
    cfg = run["cfg"]
    bars, hb = cfg["analysis"]["bars"]["h_boundary"], run["hboundary"]
    if hb is None:
        return {"note": "hboundary.json not found: stage G was not run on this folder",
                "verdict": {"verdict": "not evaluated", "why": "stage output missing"}}
    metric = bars["boundary_metric"]
    res = {"n_family": hb["n_family"], "n_decided": hb["n_decided"], "grid_step": hb["grid_step"],
           "true_boundary_edges": hb["true_boundary_edges"], "sizes": {}, "boundary_metric_of_the_bar": metric}
    for n, s in hb["sizes"].items():
        p = s["P1"]["scores"]["nonanchor"]
        best = s["best_baseline"]
        bb = s["baselines"][best]["scores"]["nonanchor"] if best else None
        row = {"n_anchors": s["n_anchors"], "anchors_skipped": len(s["anchors_skipped_unusable"]),
               "anchors_without_decided_verdict": s["anchors_without_decided_verdict"], "n_test": s["n_test"],
               "test_linearly_stable": p["TP"] + p["FN"], "test_linearly_unstable": p["FP"] + p["TN"],
               "P1": {"bal_acc": _ba(p["bal_acc"]), "TP": p["TP"], "FN": p["FN"], "FP": p["FP"], "TN": p["TN"],
                      "boundary": p["boundary"], "rms_a": s["P1"]["rms_a"], "rms_b": s["P1"]["rms_b"],
                      "loo_verdict_mismatches": s["P1"]["diagnostics"]["loo_verdict_mismatches"],
                      "strata_bs_lib": p.get("strata"), "protocol_strata": s["P1"]["protocol_strata"]},
               "baselines": {k: {"bal_acc": _ba(v["scores"]["nonanchor"]["bal_acc"]),
                                 "wrong": v["scores"]["nonanchor"]["FN"] + v["scores"]["nonanchor"]["FP"],
                                 "boundary_t2p_mean": v["scores"]["nonanchor"]["boundary"]["t2p_mean"],
                                 "boundary_sym_mean": v["scores"]["nonanchor"]["boundary"]["sym_mean"],
                                 "chosen": v.get("chosen"), "note": v.get("note")}
                             for k, v in s["baselines"].items() if "scores" in v},
               "baseline_errors": {k: v["error"] for k, v in s["baselines"].items() if "error" in v},
               "best_baseline": best, "best_baseline_bal_acc": _ba(bb["bal_acc"]) if bb else None,
               "best_baseline_boundary": bb["boundary"] if bb else None,
               "best_baseline_strata_bs_lib": bb.get("strata") if bb else None,
               "smallest_baseline_boundary": s["smallest_baseline_boundary"]}
        if bb:
            row["gain_bal_acc"] = (p["bal_acc"] - bb["bal_acc"]) if _ba(p["bal_acc"]) is not None and _ba(bb["bal_acc"]) is not None else None
        res["sizes"][n] = row
    bar_n = str(int(cfg["hboundary"]["bar_size"]))
    v = {"anchor_size_of_the_bar": int(bar_n), "registered_size_in_protocol": 1000,
         "is_registered_size": int(bar_n) == 1000}
    unin, parts = [], {}
    row = res["sizes"].get(bar_n)
    if row is None or row.get("best_baseline") is None:
        res["verdict"] = {**v, "verdict": "not evaluated", "why": f"no result at {bar_n} anchors"}
        return res
    if min(row["test_linearly_stable"], row["test_linearly_unstable"]) < bars["min_orbits_per_verdict"]:
        unin.append(f"fewer than {bars['min_orbits_per_verdict']} orbits of a verdict among non-anchor orbits "
                    f"(linearly stable: {row['test_linearly_stable']}, linearly unstable: {row['test_linearly_unstable']})")
    gain = row.get("gain_bal_acc")
    parts["balanced_accuracy_gain"] = {"P1": row["P1"]["bal_acc"], "best_baseline": row["best_baseline_bal_acc"],
                                       "which": row["best_baseline"], "gain": gain, "needs_at_least": bars["min_bal_acc_gain"],
                                       "holds": bool(gain is not None and gain >= bars["min_bal_acc_gain"])}
    e1, e0 = row["P1"]["boundary"][metric], row["best_baseline_boundary"][metric]
    holds_b = (e1 is not None and e0 is not None and not (isinstance(e1, float) and math.isnan(e1))
               and not (isinstance(e0, float) and math.isnan(e0)) and e1 <= bars["max_boundary_error_ratio"] * e0)
    alt = {}
    for m in ("t2p_mean", "sym_mean"):
        sm = row["smallest_baseline_boundary"][m][0]
        pm = row["P1"]["boundary"][m]
        alt[f"{m}_against_best_balanced_accuracy_baseline"] = bool(pm <= bars["max_boundary_error_ratio"] * row["best_baseline_boundary"][m]) \
            if all(isinstance(q, (int, float)) and not math.isnan(q) for q in (pm, row["best_baseline_boundary"][m])) else None
        alt[f"{m}_against_smallest_baseline_error"] = bool(pm <= bars["max_boundary_error_ratio"] * sm) \
            if sm is not None and isinstance(pm, (int, float)) and not math.isnan(pm) else None
    parts["boundary_error"] = {"metric": metric, "P1": e1, "best_baseline": e0, "needs_at_most_ratio": bars["max_boundary_error_ratio"],
                               "holds": bool(holds_b), "other_readings_not_used_by_the_verdict": alt}
    pf = run["postfreeze"]
    pf_ok = None
    if pf is None or "evaluation" not in pf or bar_n not in pf["evaluation"]["sizes"]:
        parts["postfreeze"] = {"note": "no post-freeze scores in this folder"
                               + ("" if pf is None else f" ({pf.get('note', 'size missing')})"),
                               "n_generated": None if pf is None else pf.get("n_generated")}
        unin.append("fewer than %d post-freeze orbits of a verdict (none scored)" % bars["postfreeze_min_orbits_per_verdict"])
    else:
        ps = pf["evaluation"]["sizes"][bar_n]
        c = ps["P1"]["scores"]["postfreeze"]
        n_s, n_u = c["TP"] + c["FN"], c["FP"] + c["TN"]
        bab = {k: _ba(b["scores"]["postfreeze"]["bal_acc"]) for k, b in ps["baselines"].items() if "scores" in b}
        best_pf = ps.get("best_baseline_postfreeze")
        pf_ok = _ba(c["bal_acc"]) is not None and c["bal_acc"] >= bars["postfreeze_min_bal_acc"]
        parts["postfreeze"] = {"n_scored": n_s + n_u, "linearly_stable": n_s, "linearly_unstable": n_u,
                               "P1": {k: c[k] for k in ("TP", "FN", "FP", "TN")}, "P1_bal_acc": _ba(c["bal_acc"]),
                               "needs_at_least": bars["postfreeze_min_bal_acc"], "holds": bool(pf_ok),
                               "baselines_bal_acc": bab, "best_baseline_on_postfreeze": best_pf,
                               "best_baseline_on_postfreeze_bal_acc": bab.get(best_pf) if best_pf else None,
                               "same_baseline_as_in_the_catalogue_bal_acc": bab.get(row["best_baseline"]),
                               "breakdown": (pf.get("p1_breakdown") or {}).get(bar_n),
                               "n_generated": pf.get("n_generated"),
                               "n_other_fingerprint_excluded": pf.get("n_other_fingerprint_excluded"),
                               "catalogue_scores_equal_stage_G": (pf.get("catalogue_scores_equal_stage_G") or {}).get(bar_n)}
        if min(n_s, n_u) < bars["postfreeze_min_orbits_per_verdict"]:
            unin.append(f"fewer than {bars['postfreeze_min_orbits_per_verdict']} post-freeze orbits of a verdict "
                        f"(linearly stable: {n_s}, linearly unstable: {n_u})")
    met = parts["balanced_accuracy_gain"]["holds"] and parts["boundary_error"]["holds"] and bool(pf_ok)
    res["verdict"] = {**v, "verdict": "uninformative" if unin else ("met" if met else "not met"),
                      "uninformative_because": unin, "parts": parts}
    return res


# ---------------------------------------------------------------------------------------------
# descriptive: labeller B, flag audit, statuses
# ---------------------------------------------------------------------------------------------
def labeller_b(orbs, run):
    if not run["labeller_b"]:
        return {"note": "labeller_b.jsonl not found: stage C was not run on this folder"}
    pairs, dis, mixed, diffs = collections.Counter(), [], [], []
    for o in orbs:
        b = run["labeller_b"].get(o["id"])
        if b is None:
            pairs[(str(o["verdict"]), "missing")] += 1
            continue
        vb = str(b.get("verdict"))
        pairs[(str(o["verdict"]), vb)] += 1
        row = {"id": o["id"], "stratum": o["stratum"], "A_verdict": o["verdict"], "A_margin": o["margin"],
               "A_margin_family": o["margin_family"], "A_margin_rho": o.get("margin_rho"), "B_verdict": vb,
               "B_margin": b.get("margin"), "B_margin_err": b.get("margin_err"), "B_rung": b.get("rung"),
               "B_reason": b.get("reason"), "B_error": b.get("error"), "B_active_term": b.get("active_term"),
               "B_s1_s2": [b.get("s1"), b.get("s2")]}
        if {o["verdict"], vb} == {"stable", "unstable"}:
            dis.append(row)
        elif o["verdict"] != vb:
            mixed.append(row)
        s12 = [x for x in (b.get("s1"), b.get("s2")) if x is not None]
        if s12 and o.get("margin_rho") is not None:
            diffs.append(abs(min(s12) - o["margin_rho"]))
    return {"n": len(orbs), "verdict_pairs_A_B": {f"{a} / {b}": n for (a, b), n in sorted(pairs.items())},
            "opposite_verdicts": dis, "one_decided_one_not": mixed,
            "abs_difference_of_margin_rho_median_max": [float(np.median(diffs)), float(max(diffs))] if diffs else None}


def flag_audit(run):
    fl = run["flags"]
    if fl is None:
        return {"note": "flags.json not found: the flags stage was not run on this folder"}
    if not fl.get("available"):
        return {"note": "the catalogue flags are not available (sealed loader, or the source has no flag)", "n_flags": 0}
    cnt, dis = collections.Counter(), []
    n = 0
    with open(run["labels_path"]) as fh:
        for line in fh:
            try:
                r = json.loads(line)
            except json.JSONDecodeError:
                continue
            f = fl["flags"].get(r["id"])
            if f is None:
                continue
            n += 1
            v = str(r.get("verdict"))
            cnt[("S" if f else "U", v)] += 1
            if (f and v == "unstable") or ((not f) and v == "stable"):
                dis.append({"id": r["id"], "flag": "S" if f else "U", "verdict": v, "margin": r.get("margin"),
                            "margin_err": r.get("margin_err"), "margin_rho": r.get("margin_rho"), "closure": r.get("closure")})
    am = np.array([abs(d["margin"]) for d in dis if d["margin"] is not None], dtype=float)
    dec = sum(v for (f, vd), v in cnt.items() if vd in ("stable", "unstable"))
    return {"n_flags": fl["n_flags"], "n_compared": n, "field": fl["field"], "stability_kind": fl.get("stability_kind"),
            "table_flag_verdict": {f"{f} / {v}": k for (f, v), k in sorted(cnt.items())},
            "n_decided": dec, "n_disagreements": len(dis),
            "agreement_among_decided": (1 - len(dis) / dec) if dec else None,
            "disagreements_by_kind": dict(collections.Counter(f"flag {d['flag']}, verdict {d['verdict']}" for d in dis)),
            "abs_margin_of_disagreements_quantiles_0_25_50_75_100": ([float(q) for q in np.quantile(am, [0, 0.25, 0.5, 0.75, 1])]
                                                                     if len(am) else None),
            "disagreements_with_abs_margin_below_1e-4": int((am < 1e-4).sum()) if len(am) else 0,
            "disagreements": sorted(dis, key=lambda d: -abs(d["margin"] or 0.0))}


def statuses(orbs, run):
    cfg = run["cfg"]
    U = [o for o in orbs if o["prep_status"] == "ok"]
    out = {"prep_errors": [{"id": o["id"], "error": o["prep_error"]} for o in orbs if o["prep_status"] != "ok"],
           "twist_status_by_stratum": {}, "S_bin_differs_from_refined_state_sign": [
               {"id": o["id"], "margin": o["margin"], "margin_refined": o.get("margin_refined")} for o in U
               if o.get("S_bin_refined") is not None and o["S_bin_refined"] != o["S_bin"]],
           "refined_and_accepted": int(sum(bool(o["refine"]["accepted"]) for o in U)),
           "closure_used_max": float(max((o["refine"]["closure_used"] for o in U), default=float("nan"))),
           "closure_not_meeting_bound": [o["id"] for o in U if not o["refine"]["meets_bound"]]}
    for name in [x["name"] for x in cfg["sample"]["strata"]] + [UNDECIDED]:
        sub = [o for o in U if o["stratum"] == name]
        if sub:
            out["twist_status_by_stratum"][name] = dict(collections.Counter(str(o.get("twist_status")) for o in sub))
    out["scores_available"] = {SCORE_SHORT[k]: int(sum((o.get("scores") or {}).get(k) is not None for o in U))
                               for k in cfg["analysis"]["graded_scores"]}
    return out


def health(orbs, run):
    """Usability flags and warnings (a run can end with exit 0 and nothing usable in it), the
    comparison of the code checksums of the run with the files now on disk and with
    FREEZE_MANIFEST.txt, and the linearly unstable orbits whose instability is too slow to show
    within the horizon."""
    cfg = run["cfg"]
    acfg = cfg["analysis"]
    here = pathlib.Path(__file__).resolve().parent
    root = here.parents[1]
    n = len(orbs)
    ok = [o for o in orbs if o["prep_status"] == "ok"]
    dec = [o for o in orbs if o["verdict"] in ("stable", "unstable")]
    st = [o for o in ok if o["S_bin"] == 1]
    shares = {"prep_ok": len(ok) / n if n else None,
              "usable_O3": sum(o["usable"] for o in orbs) / n if n else None,
              "closure_bound_met": (sum(bool(o["refine"]["meets_bound"]) for o in ok) / len(ok)) if ok else None,
              "decided_verdict": len(dec) / n if n else None,
              "twist_ok_among_S_bin_1": (sum(o.get("twist_status") == "ok" for o in st) / len(st)) if st else None}
    warn = [f"only {100 * v:.0f} % of the sampled orbits pass '{k}'" for k, v in shares.items()
            if v is not None and v < acfg["health_min_share"]]
    blocks = collections.Counter(o["block"] for o in orbs if o["usable"])
    if len(blocks) < 2:
        warn.append("fewer than two populated blocks: no leave-one-block-out baseline")
    # code checksums
    code = {"recorded_code_changed_during_run": run["used"].get("code_changed_during_run", [])}
    now = {}
    for k in (run["used"].get("code_sha256") or {}):
        if k.startswith("rfi/") or k.startswith("rfi_b/"):
            f = root / "src" / k
        elif k.startswith("030/"):
            f = root / "experiments" / "030_boundary_surrogate" / k[4:]
        else:
            f = here / k
        now[k] = pl.sha256(f) if f.exists() else None
    code["files_differing_from_the_run"] = sorted(k for k, v in now.items() if v != run["used"]["code_sha256"][k])
    man = here / "FREEZE_MANIFEST.txt"
    if man.exists():
        want = dict(reversed(ln.split("  ", 1)) for ln in man.read_text().splitlines() if ln.strip())
        code["freeze_manifest_sha256"] = pl.sha256(man)
        code["files_differing_from_freeze_manifest"] = sorted(k for k, v in want.items() if not (root / k).exists()
                                                              or pl.sha256(root / k) != v)
    else:
        code["freeze_manifest_sha256"] = None
    if code["recorded_code_changed_during_run"]:
        warn.append(f"code changed while the run folder was being filled: {code['recorded_code_changed_during_run']}")
    if code["files_differing_from_the_run"]:
        warn.append(f"files on disk differ from those the run used: {code['files_differing_from_the_run']}")
    if code.get("files_differing_from_freeze_manifest"):
        warn.append(f"files differ from FREEZE_MANIFEST.txt: {code['files_differing_from_freeze_manifest']}")
    # slow instabilities: linear growth over the horizon below a factor (no label at N can show them)
    N = cfg["o3"]["primary_horizon"]
    slow = {"horizon": N, "sampled": {}, "family": {}}
    uns = [o for o in ok if o["verdict"] == "unstable" and o.get("lam_max")]
    for f in acfg["slow_instability_growth_factors"]:
        slow["sampled"][f"growth_below_{f:g}"] = [o["id"] for o in uns if o["lam_max"] > 0 and N * math.log(max(o["lam_max"], 1.0)) < math.log(f)]
    if run["labels_path"].exists():
        cnt = collections.Counter()
        with open(run["labels_path"]) as fh:
            for line in fh:
                try:
                    r = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if r.get("verdict") == "unstable" and r.get("lam_max"):
                    cnt["n_unstable"] += 1
                    for f in acfg["slow_instability_growth_factors"]:
                        cnt[f"growth_below_{f:g}"] += int(N * math.log(max(r["lam_max"], 1.0)) < math.log(f))
        slow["family"] = dict(cnt)
    return {"shares": shares, "min_share": acfg["health_min_share"], "populated_blocks": len(blocks), "warnings": warn,
            "usable": not any("only" in x for x in warn), "code": code, "slow_instabilities": slow}


INPUT_FILES = ("config_used.json", "labels.jsonl", "sample.json", "ladder.jsonl", "labeller_b.jsonl", "prep.jsonl",
               "neighbours.jsonl", "recheck_tol.jsonl", "recheck_mp.jsonl", "modewise.jsonl", "hcompress.jsonl",
               "hboundary.json", "flags.json", "postfreeze/postfreeze_scores.json", "postfreeze/MANIFEST.json")


def inputs_key(run_dir, config):
    """One SHA-256 over every input of the analysis: the stage files that exist, the analysis
    config, this script, FREEZE_MANIFEST.txt when present, and the code files whose checksums
    the analysis compares with the run's."""
    import hashlib
    here = pathlib.Path(__file__).resolve().parent
    h = hashlib.sha256()
    root = here.parents[1]
    files = [pathlib.Path(run_dir) / f for f in INPUT_FILES] + [pathlib.Path(config), pathlib.Path(__file__),
                                                               here / "FREEZE_MANIFEST.txt"]
    # the code whose checksums the usability section compares with those recorded by the run
    files += [here / f for f in ("lockbox_lib.py", "run_regular_test.py", "stage_hcompress.py", "stage_hboundary.py",
                                 "postfreeze.py")]
    files += sorted((root / "src" / "rfi").glob("*.py")) + sorted((root / "src" / "rfi_b").glob("*.py"))
    files += [root / "experiments" / "030_boundary_surrogate" / f for f in ("p1_procedure.py", "p1_definition.json",
                                                                           "bs_run.py", "bs_lib.py")]
    for f in files:
        h.update(f.name.encode())
        h.update(pl.sha256(f).encode() if f.exists() else b"absent")
    return h.hexdigest()


def strict(o):
    """JSON-safe copy: NaN -> null, +-inf -> "inf" / "-inf", numpy scalars and arrays -> Python."""
    if isinstance(o, dict):
        return {str(k): strict(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [strict(v) for v in o]
    if isinstance(o, np.ndarray):
        return strict(o.tolist())
    if isinstance(o, (np.bool_,)):
        return bool(o)
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, (float, np.floating)):
        o = float(o)
        if math.isnan(o):
            return None
        if math.isinf(o):
            return "inf" if o > 0 else "-inf"
        return o
    if isinstance(o, pathlib.Path):
        return str(o)
    return o


def write_strict_json(path, obj):
    pathlib.Path(path).write_text(json.dumps(strict(obj), indent=1, allow_nan=False) + "\n")


def cost(orbs, run):
    cfg = run["cfg"]
    U = [o for o in orbs if o["usable"]]
    rows = []
    for name in [x["name"] for x in cfg["sample"]["strata"]] + [UNDECIDED]:
        sub = [o for o in U if o["stratum"] == name]
        if sub:
            c = np.array([o["o3"]["cpu_seconds"] for o in sub])
            rows.append({"stratum": name, "n": len(sub), "cpu_o3_mean": float(c.mean()), "cpu_o3_max": float(c.max())})
    cpu = lambda rs: float(sum(r.get("cpu_integrate", 0) + r.get("cpu_indicators", 0) for r in rs))  # noqa: E731
    return {"o3_by_stratum": rows, "cpu_o3_total": float(sum(o["o3"]["cpu_seconds"] for o in U)),
            "cpu_recheck_tol": cpu(run["recheck_tol"]), "cpu_recheck_mp": cpu(run["recheck_mp"]),
            "cpu_modewise": cpu([r for rs in run["mw"].values() for r in rs]), "modewise_orbits": len(run["mw"]),
            "cpu_hcompress": float(sum(r.get("cpu_seconds") or 0 for r in run["hcompress"].values())),
            "cpu_labeller_b": float(sum(r.get("cpu_seconds") or 0 for r in run["labeller_b"].values())),
            "stages_wall": [{"stage": s["stage"], "wall_seconds": s["wall_seconds"], "started": s.get("started")}
                            for s in run["stages"]]}


# ---------------------------------------------------------------------------------------------
# output
# ---------------------------------------------------------------------------------------------
def verdict_table(summ):
    rows = []
    for h, key in (("H-regular (primary)", "h_regular"), ("H-graded", "h_graded"), ("H-boundary", "h_boundary"),
                   ("H-compress", "h_compress")):
        v = summ["verdicts"][key]
        rows.append([h, v["verdict"], v["numbers"], "; ".join(v.get("uninformative_because") or []) or "-"])
    return md_table(["hypothesis", "verdict", "numbers of the bar", "uninformative because"], rows)


def make_verdicts(summ):
    r = summ["h_regular"]["primary"]
    rv, st = r["verdict"], r.get("stats")
    g = summ["h_graded"]["primary"]["verdict"]
    b = summ["h_boundary"]["verdict"]
    c = summ["h_compress"]["verdict"]
    out = {"h_regular": {**rv, "numbers": "-" if st is None else (
               f"(i) linearly stable orbits with margin above 1e-2 that have Y = 1: {st['healthy_stable_with_Y1']['count_Y1']} of "
               f"{st['healthy_stable_with_Y1']['n']} sampled, weighted share {fmt(st['healthy_stable_with_Y1']['share_weighted'])}, "
               f"exact 95 % lower bound {fmt(st['healthy_stable_with_Y1']['exact_lower_bound'])} (needs >= 0.85); (ii) linearly unstable orbits with "
               f"Y = 1: {st['unstable_with_Y1']['count']} of {st['unstable_with_Y1']['n_unstable']} sampled, weighted share "
               f"{fmt(st['unstable_with_Y1']['share_weighted'])}, exact 95 % upper bound "
               f"{fmt(st['unstable_with_Y1']['exact_upper_bound'])} (needs <= 0.05); Y = 1 / Y = 0: {st['n_Y1']} / {st['n_Y0']}; "
               f"reported, no bar: weighted balanced accuracy {fmt(st['balanced_accuracy_weighted'])} "
               f"{ci(st['balanced_accuracy_weighted_ci'])}, {fmt(st['balanced_accuracy_weighted_with_unstable_share_at_its_upper_bound'])} "
               f"with the unstable share at its upper bound; "
               f"removed / counted stable / counted unstable: {' / '.join(rv['by_way'].values())}")},
           "h_graded": {**g, "numbers": (f"Spearman(S4) - Spearman(S0) = {fmt(g.get('difference_S4_minus_S0'))} (needs >= 0.10), "
                                         f"lower bound {fmt(g.get('lower_bound'))} (needs > 0); n = "
                                         f"{summ['h_graded']['primary'].get('n')}, censored share "
                                         f"{fmt(summ['h_graded']['primary'].get('censored_share'))}")},
           "h_boundary": {**b, "numbers": "-"}, "h_compress": {**c, "numbers": "-"}}
    if "parts" in b:
        p = b["parts"]
        pf = p["postfreeze"]
        out["h_boundary"]["numbers"] = (
            f"at {b['anchor_size_of_the_bar']} anchors"
            + ("" if b["is_registered_size"] else " (NOT the registered 1,000)")
            + f": balanced accuracy P1 {fmt(p['balanced_accuracy_gain']['P1'], 5)}, best baseline "
            f"{fmt(p['balanced_accuracy_gain']['best_baseline'], 5)} ({p['balanced_accuracy_gain']['which']}), gain "
            f"{fmt(p['balanced_accuracy_gain']['gain'], 5)} (needs >= 0.005); boundary error ({p['boundary_error']['metric']}) P1 "
            f"{fmt(p['boundary_error']['P1'], 4)}, that baseline {fmt(p['boundary_error']['best_baseline'], 4)} (needs <= half); "
            + (f"post-freeze balanced accuracy {fmt(pf.get('P1_bal_acc'))} on {pf.get('linearly_stable')} linearly stable + "
               f"{pf.get('linearly_unstable')} linearly unstable orbits (needs >= 0.95)" if "P1_bal_acc" in pf else pf["note"]))
    if "balanced_accuracy" in c:
        out["h_compress"]["numbers"] = (f"K = {c['K']}: balanced accuracy {fmt(c['balanced_accuracy'])} (needs >= 0.90); "
                                        f"linearly stable / unstable sampled: {summ['h_compress']['n_linearly_stable']} / "
                                        f"{summ['h_compress']['n_linearly_unstable']}")
    return out


def write_tables(summ, run, path):
    cfg = run["cfg"]
    L = []
    add = L.append
    y_rho, hp, hc = cfg["o3"]["y_rho"], cfg["o3"]["primary_horizon"], cfg["o3"]["check_horizon"]
    add(f"# Experiment 080: tables written by analyse_lockbox.py for {run['name']}\n")
    add(f"Run folder `{run['dir']}`; data tier **{run['tier']}**"
        + ("" if run["tier"] == "lockbox" else " (not the sealed family: these verdicts carry no weight)") + ". "
        f"Every number is computed from the stage outputs of that folder. \"Regular\" means regular for N = {hp} periods at "
        f"the stated distance by the indicators of rfi.neighbourhood. Verdict codes 'stable' / 'unstable' of the labellers "
        "mean linearly stable / linearly unstable for perturbations in the plane.\n")
    add("\n## Verdicts by the table of PROTOCOL.md section 7\n")
    add(verdict_table(summ))
    s = run["sample"]
    add("\n## Family and sample\n")
    add(f"Orbits in the family: {s['n_family']}. Verdict codes of labeller A at rung 0: {s['verdicts_family']}. "
        f"Outside every stratum: {s['not_in_any_stratum']['n']}. Orbits drawn per stratum: {s['n_per_stratum']}. Ladder for "
        f"sampled undecided orbits: {s.get('ladder', '-')}. "
        f"Blocks (edges {s['block_edges']}): {s['block_population']}.\n")
    add("\n## O1 x O3 by stratum\n")
    add(f"Y = [share of 'regular and near' neighbours at rho = {y_rho:g} after {hp} periods >= {cfg['o3']['y_share_level']}]. "
        "Neighbour labels are summed over the usable orbits of the stratum, primary label.\n")
    add(md_table(["stratum", "orbits in family (stage A)", "sampled", "usable", "from the undecided pool", "S_bin = 1", "still undecided",
                  "Y = 1 (primary)", "Y = 1 (with drift test)", f"Y = 1 (primary, N = {hc})", "share at the Y rung: median [min, max]",
                  "neighbour labels at the Y rung", "S_bin != Y (primary)"],
                 [[r["text"], r["population_stage_A"], r["sampled"], r["usable"], r["from_undecided_pool"]]
                  + ([r["S_bin_1"], r["verdict_undecided"], r["Y1_primary"], r["Y1_with_drift"], r["Y1_primary_check_horizon"],
                      f"{r['share_median']:.2f} [{r['share_min']:.2f}, {r['share_max']:.2f}]",
                      ", ".join(f"{k} {v}" for k, v in r["neighbour_labels_at_y_rho"].items() if v), r["disagree_primary"]]
                     if r["usable"] else ["-"] * 8) for r in summ["o1_o3"]["rows"]]))
    add(f"\nOrbits where S_bin and Y (primary) disagree: {len(summ['o1_o3']['disagreements'])}.\n")
    if summ["o1_o3"]["disagreements"]:
        add(md_table(["orbit", "stratum", "S_bin", "Y", "margin", "margin_rho", "share (primary)", "share (with drift)",
                      f"share at N = {hc}", "regular / departed / chaotic / escape / close / other"],
                     [[d["id"].split(":")[-1], d["stratum"], d["S_bin"], d["Y"], fmt(d["margin"]), fmt(d["margin_rho"]),
                       f"{d['share']:.2f}", f"{d['share_with_drift']:.2f}", f"{d['share_check_horizon']:.2f}",
                       "{regular} / {departed} / {chaotic} / {escape} / {close} / ".format(**d["counts"])
                       + str(d["counts"]["steplimit"] + d["counts"]["unreliable"] + d["counts"]["fail"])]
                      for d in summ["o1_o3"]["disagreements"]]))
    add("\n## H-regular\n")
    add("S_bin = [margin of labeller A > 0], computed from the linearised equations along the orbit; Y from direct "
        "simulation of displaced neighbours. Undecided orbits are removed in the rows below (the two other ways follow). "
        "Bar (i): the lower bound is the smaller of the bootstrap bound and the value with the share of bar (ii) at its "
        "exact upper bound. Bar (ii): exact stratified 95 % upper bound of the weighted share of linearly unstable orbits "
        "with Y = 1.\n")
    rows = []
    order = [(k, LABEL_TEXT.get(k, k) + f", N = {hp}") for k in cfg["o3"]["labels"]]
    order += [("primary_check", f"primary label at N = {hc}"), ("with_drift_check", f"with the drift test at N = {hc}"),
              ("primary_S_bin_refined", "primary label, S_bin from the refined state (check)")]
    for key, text in order:
        r = summ["h_regular"].get(key)
        if not r or "stats" not in r:
            continue
        st, vd = r["stats"], r["verdict"]
        t = st["table"]
        rows.append([text, t["S1_Y1"], t["S1_Y0"], t["S0_Y1"], t["S0_Y0"], fmt(st["balanced_accuracy_weighted"]),
                     ci(st["balanced_accuracy_weighted_ci"]),
                     fmt(st["balanced_accuracy_weighted_with_unstable_share_at_its_upper_bound"]),
                     fmt(st["balanced_accuracy_equal_strata"]), ci(st["balanced_accuracy_equal_strata_ci"]),
                     f"{st['unstable_with_Y1']['count']} of {st['unstable_with_Y1']['n_unstable']}",
                     fmt(st["unstable_with_Y1"]["share_weighted"]), fmt(st["unstable_with_Y1"]["exact_upper_bound"]),
                     vd["verdict"], "/".join(vd["by_way"].values())])
    add(md_table(["label of Y", "S=1, Y=1", "S=1, Y=0", "S=0, Y=1", "S=0, Y=0", "balanced accuracy weighted to the family",
                  "bootstrap 95 % interval", "with the unstable share at its upper bound", "equal-strata", "95 % interval",
                  "linearly unstable with Y = 1 (sampled)", "weighted share", "exact 95 % upper bound", "verdict by the bar",
                  "verdict: removed / counted stable / counted unstable"], rows))
    for key in cfg["o3"]["labels"]:
        r = summ["h_regular"][key]
        if "stats" not in r:
            continue
        text = LABEL_TEXT.get(key, key)
        st = r["stats"]
        u, v = st["unstable_with_Y1"], st["stable_with_Y0"]
        add(f"\n### {text}\n")
        add(f"Error rates of S_bin. Linearly unstable orbits with Y = 1: {u['count']} of {u['n_unstable']} sampled; weighted "
            f"share {fmt(u['share_weighted'])}; exact 95 % upper bound {fmt(u['exact_upper_bound'])} (the bootstrap interval "
            f"{ci(u['share_weighted_bootstrap_ci'])} is not used by the bar: it cannot widen a zero count). Linearly stable "
            f"orbits with Y = 0: {v['count']} of {v['n_stable']} sampled; weighted share {fmt(v['share_weighted'])} "
            f"{ci(v['share_weighted_ci'])}.\n")
        add(md_table(["sampling stratum of the linearly unstable orbits", "sampled", "with Y = 1", "share of the weight",
                      "share p at the exact bound"],
                     [[x["stratum"], x["n"], x["k"], fmt(x["weight_share"]), fmt(x["p_at_the_bound"])] for x in u["strata"]]))
        add("\nBy stratum (all usable orbits; an undecided orbit is listed by the sign of its margin):\n")
        add(md_table(["stratum", "usable", "S_bin = 1", "Y = 1", "Y = S_bin", "Wilson 95 %", "linearly stable with Y = 0",
                      "Wilson 95 %", "linearly unstable with Y = 1", "Wilson 95 %"],
                     [[x["stratum"], x["n"]] + ([x["S_bin_1"], x["Y_1"], x["agree"], ci(x["agree_wilson"], 2), x["stable_with_Y0"],
                                                ci(x["stable_with_Y0_wilson"], 2), x["unstable_with_Y1"],
                                                ci(x["unstable_with_Y1_wilson"], 2)] if x["n"] else ["-"] * 8)
                      for x in r["by_stratum"]]))
        add(f"\nUndecided orbits in the sample: {r['undecided_in_sample']}. The three ways:\n")
        add(md_table(["undecided orbits", "n", "S=1,Y=1", "S=1,Y=0", "S=0,Y=1", "S=0,Y=0", "weighted balanced accuracy",
                      "balanced accuracy, smaller of its two lower bounds (reported)", "exact upper bound of bar (ii)", "verdict by the bar"],
                     [[k.replace("_", " "), w["stats"]["n"], w["stats"]["table"]["S1_Y1"], w["stats"]["table"]["S1_Y0"],
                       w["stats"]["table"]["S0_Y1"], w["stats"]["table"]["S0_Y0"], fmt(w["stats"]["balanced_accuracy_weighted"]),
                       fmt(w["stats"]["balanced_accuracy_weighted_lower_bound_of_the_bar"]),
                       fmt(w["stats"]["unstable_with_Y1"]["exact_upper_bound"]), w["verdict"]["verdict"]]
                      for k, w in r["ways"].items()]))
        if st["baselines"]:
            add("\nBaselines fitted to Y, leave one mass-plane block out, refitted in every bootstrap replicate. S_bin is not "
                "fitted to Y.\n")
            br = [["S_bin (sign of the margin)", fmt(st["balanced_accuracy_weighted"]), ci(st["balanced_accuracy_weighted_ci"]),
                   fmt(st["balanced_accuracy_equal_strata"]), ci(st["balanced_accuracy_equal_strata_ci"]), "-", "-", "-", "-"],
                  ["majority class", "0.500", "-", "0.500", "-", fmt(st["balanced_accuracy_weighted"] - 0.5), "-",
                   fmt(st["balanced_accuracy_equal_strata"] - 0.5), "-"]]
            for nme, tx in (("logistic", "logistic regression on (log T*, d_min / r_max, log m1/m3, log m2/m3)"),
                            ("knn", f"{cfg['analysis']['baselines']['knn']['k']} nearest neighbours in (log m1/m3, log m2/m3)")):
                bz = st["baselines"][nme]
                br.append([tx, fmt(bz["balanced_accuracy_weighted"]), ci(bz["balanced_accuracy_weighted_ci"]),
                           fmt(bz["balanced_accuracy_equal_strata"]), ci(bz["balanced_accuracy_equal_strata_ci"]),
                           fmt(bz["S_bin_minus_baseline_weighted"]), ci(bz["S_bin_minus_baseline_weighted_ci"]),
                           fmt(bz["S_bin_minus_baseline_equal_strata"]), ci(bz["S_bin_minus_baseline_equal_strata_ci"])])
            add(md_table(["predictor", "balanced accuracy weighted", "95 % interval", "equal-strata", "95 % interval",
                          "S_bin minus it (weighted)", "95 % interval", "S_bin minus it (equal-strata)", "95 % interval"], br))
            add("\nSampled orbits per block (of which Y = 1): "
                + ", ".join(f"{k}: {v} ({r['blocks_Y1'].get(k, 0)})" for k, v in sorted(r["blocks"].items())) + ". "
                + ("Notes: " + "; ".join(st.get("baseline_notes") or []) + "." if st.get("baseline_notes") else "") + "\n")
        elif r.get("baseline_notes"):
            add(f"\nBaselines: {'; '.join(r['baseline_notes'])}.\n")
    add("\n## Horizon flips and re-checks\n")
    cv = summ["convergence"]
    for key, text in (("primary", "primary label"), ("with_drift", "with the drift test")):
        b = cv[key]
        add(f"\nLabel changes between N = {hc} and N = {hp}, {text}:\n")
        add(md_table(["stratum", "neighbours", "flips", "regular -> not", "not -> regular", "rate"],
                     [[x["stratum"], x["n"], x["flips"], x["regular_to_not"], x["not_to_regular"], f"{100 * x['rate']:.1f} %"]
                      for x in b["by_stratum"]]
                     + ([["all", b["all"]["n"], b["all"]["flips"], b["all"]["regular_to_not"], b["all"]["not_to_regular"],
                          f"{100 * b['all']['rate']:.1f} %"]] if b["all"] else [])))
        f = b["orbit_Y_flips"]
        add(f"\nY changes for {f['1_to_0']} orbits (1 to 0) and {f['0_to_1']} (0 to 1) of {f['n']}"
            + (f"; rho_50 of the linearly stable orbits at the two horizons: Spearman {fmt(b['rho50_rank_agreement']['spearman'])}"
               if "rho50_rank_agreement" in b else "") + ".\n")
        if "recheck_tol" in b:
            x = b["recheck_tol"]
            add(f"Same neighbours at tolerance {x['tol']:g}: {x['n']} matched, {x['flips']} changes between regular and not "
                f"({x['a_regular_b_not']} regular -> not, {x['a_not_b_regular']} the reverse), {x['label_changes_any']} label "
                "changes of any kind.\n")
        if "recheck_mp" in b:
            x = b["recheck_mp"]
            add(f"{x['prec']}-bit re-run at N = {x['horizon']} ({len(x['orbits'])} orbits): {x['n']} matched, {x['flips']} changes "
                f"between regular and not, {x['label_changes_any']} label changes of any kind, {x['errors']} errors.\n")
    add(f"\nWorst relative energy error over all neighbour runs: {cv['max_energy_err']:.1e}. Neighbour runs that ended in an "
        f"error (counted as not regular): {cv['neighbour_errors']}.\n")
    add("\n## H-graded\n")
    for key, text in (("primary", "primary label"), ("with_drift", "with the drift test"), ("primary_check", f"primary label, N = {hc}")):
        g = summ["h_graded"].get(key)
        if not g:
            continue
        add(f"\n{text}: linearly stable usable orbits {g['n_linearly_stable_usable']}, twist status {g['twist_status']}; used "
            f"{g['n']}; rho_50 inside the ladder {g.get('rho50_inside_ladder')}, below {g.get('rho50_below_ladder')}, above "
            f"{g.get('rho50_above_ladder')}; censored share {fmt(g.get('censored_share'))}. Verdict by the bar: "
            f"**{g['verdict']['verdict']}**" + (f" ({'; '.join(g['verdict']['uninformative_because'])})"
                                                if g["verdict"].get("uninformative_because") else "") + ".\n")
        if "spearman" in g:
            add(md_table(["score", "Spearman with rho_50", "95 % interval (orbits resampled inside strata)", "n",
                          "interval with one resampling group (not used by the bar)"],
                         [[k, fmt(v["rho"]), ci(v["ci"]), v["n"], "-"] for k, v in g["spearman"].items()]
                         + [["difference " + k, fmt(v["value"]), ci(v["ci"]), "-", ci(v["ci_one_group_not_used_by_the_bar"])]
                            for k, v in g["difference"].items()]))
    for key, text in (("primary", "primary label"), ("with_drift", "with the drift test")):
        c = summ["calibration"][key]
        add(f"\nCalibration from the mode-wise draw ({text}): {c['n_orbits_run']} orbits run, {c['n_with_A50_inside_ladder']} "
            "with A_50 inside the ladder; "
            + (f"slope of log10 A_50 on log10 {c['score']} = {fmt(c['slope'], 2)} {ci(c['slope_ci'], 2)}, intercept "
               f"{fmt(c['intercept'], 2)} {ci(c['intercept_ci'], 2)} (expected slope near 1; no bar)" if "slope" in c else c["note"])
            + ".\n")
    add("\n## H-compress\n")
    hcx = summ["h_compress"]
    if "by_K" in hcx:
        add(f"C1-K against labeller A's verdict on the sampled orbits with a decided verdict ({hcx['n_linearly_stable']} linearly "
            f"stable, {hcx['n_linearly_unstable']} linearly unstable); clock exponent {hcx['clock_p']}; tables not converged: "
            f"{len(hcx['table_not_converged'])}; errors: {len(hcx['errors'])}. Verdict by the bar: **{hcx['verdict']['verdict']}**.\n")
        add(md_table(["K", "pred. stable & stable", "pred. stable & unstable", "pred. unstable & stable", "pred. unstable & unstable",
                      "balanced accuracy", "95 % interval", "weighted to the family", "95 % interval", "marginal predictions",
                      "failures scored wrong"],
                     [[k, v["table"]["S1_Y1"], v["table"]["S1_Y0"], v["table"]["S0_Y1"], v["table"]["S0_Y0"], fmt(v["balanced_accuracy"]),
                       ci(v["balanced_accuracy_ci"]), fmt(v["balanced_accuracy_weighted"]), ci(v["balanced_accuracy_weighted_ci"]),
                       v["marginal_predictions"], v["failures_scored_wrong"]] for k, v in hcx["by_K"].items()]))
        add("\nThe constant classifiers (always linearly unstable, which is K = 0 on development data, and the majority class) "
            "have balanced accuracy 0.5.\n")
    else:
        add(hcx["note"] + "\n")
    add("\n## H-boundary\n")
    hbx = summ["h_boundary"]
    if "sizes" in hbx:
        add(f"Family of {hbx['n_family']} orbits, {hbx['n_decided']} with a decided verdict; grid step {hbx['grid_step']}; true "
            f"boundary: {hbx['true_boundary_edges']} grid edges. Scores on non-anchor orbits with a decided verdict; positive class "
            f"= linearly stable. Verdict by the bar: **{hbx['verdict']['verdict']}**.\n")
        add(md_table(["anchors", "test orbits", "P1 bal. acc.", "P1 wrong", "best baseline", "its bal. acc.", "its wrong", "gain",
                      "P1 boundary t2p / sym", "that baseline's t2p / sym", "smallest baseline t2p", "P1 LOO mismatches", "anchors skipped"],
                     [[n, r["n_test"], fmt(r["P1"]["bal_acc"], 5), r["P1"]["FN"] + r["P1"]["FP"], r["best_baseline"],
                       fmt(r["best_baseline_bal_acc"], 5), r["baselines"][r["best_baseline"]]["wrong"] if r["best_baseline"] else "-",
                       fmt(r.get("gain_bal_acc"), 5),
                       f"{fmt(r['P1']['boundary']['t2p_mean'], 4)} / {fmt(r['P1']['boundary']['sym_mean'], 4)}",
                       (f"{fmt(r['best_baseline_boundary']['t2p_mean'], 4)} / {fmt(r['best_baseline_boundary']['sym_mean'], 4)}"
                        if r["best_baseline_boundary"] else "-"),
                       f"{fmt(r['smallest_baseline_boundary']['t2p_mean'][0], 4)} ({r['smallest_baseline_boundary']['t2p_mean'][1]})",
                       r["P1"]["loo_verdict_mismatches"], r["anchors_skipped"]] for n, r in hbx["sizes"].items()]))
        for n, r in hbx["sizes"].items():
            add(f"\nEvery label-only baseline at {n} anchors (balanced accuracy; wrong verdicts; boundary t2p):\n")
            add(md_table(["baseline", "balanced accuracy", "wrong", "boundary t2p mean", "chosen by cross-validation"],
                         [[k, fmt(v["bal_acc"], 5), v["wrong"], fmt(v["boundary_t2p_mean"], 4), v.get("chosen") or v.get("note") or "-"]
                          for k, v in r["baselines"].items()]))
            if r["baseline_errors"]:
                add(f"\nBaselines that failed: {r['baseline_errors']}.\n")
            add(f"\nMargin-stratified table at {n} anchors, wrong / orbits (protocol strata, P1):\n")
            add(md_table([x["stratum"] for x in r["P1"]["protocol_strata"]],
                         [[f"{x['wrong']} / {x['n']}" for x in r["P1"]["protocol_strata"]]]))
            if r["P1"]["strata_bs_lib"]:
                bins = ["0-0.001", "0.001-0.003", "0.003-0.01", "0.01-0.032", "0.032-1", "above 1"]
                rws = [["P1"] + [f"{a[1] + a[2]} / {sum(a)} ({a[1]}+{a[2]})" for a in r["P1"]["strata_bs_lib"]]]
                if r["best_baseline_strata_bs_lib"]:
                    rws.append([f"best baseline ({r['best_baseline']})"]
                               + [f"{a[1] + a[2]} / {sum(a)} ({a[1]}+{a[2]})" for a in r["best_baseline_strata_bs_lib"]])
                add("\nBy |margin| (strata of bs_lib.py; wrong / orbits, linearly stable wrong + linearly unstable wrong):\n")
                add(md_table(["model"] + bins, rws))
        pfp = (hbx["verdict"].get("parts") or {}).get("postfreeze")
        if pfp:
            add("\nPost-freeze orbits (outside the catalogue's mass box):\n")
            if "P1_bal_acc" in pfp:
                add(f"generated {pfp['n_generated']}, excluded for another fingerprint {pfp['n_other_fingerprint_excluded']}, scored "
                    f"{pfp['n_scored']} with a decided verdict ({pfp['linearly_stable']} linearly stable, {pfp['linearly_unstable']} "
                    f"linearly unstable). P1: {pfp['P1']}, balanced accuracy {fmt(pfp['P1_bal_acc'])}. Best baseline there "
                    f"({pfp['best_baseline_on_postfreeze']}): {fmt(pfp['best_baseline_on_postfreeze_bal_acc'])}; the catalogue's best "
                    f"baseline there: {fmt(pfp['same_baseline_as_in_the_catalogue_bal_acc'])}. Catalogue scores equal to stage G: "
                    f"{pfp['catalogue_scores_equal_stage_G']}.\n")
                add(md_table(["baseline", "balanced accuracy on post-freeze orbits"],
                             [[k, fmt(v)] for k, v in pfp["baselines_bal_acc"].items()]))
                if pfp.get("breakdown"):
                    add("\nP1 by log distance from the box (decided orbits):\n")
                    add(md_table(["distance", "TP", "FN", "FP", "TN", "balanced accuracy"],
                                 [[f"{x['lo']:g} to {x['hi']:g}", x["TP"], x["FN"], x["FP"], x["TN"], fmt(x["bal_acc"])]
                                  for x in pfp["breakdown"]["by_log_distance_to_box"]]))
            else:
                add(pfp["note"] + "\n")
    else:
        add(hbx["note"] + "\n")
    add("\n## Labeller B against labeller A on the sampled orbits\n")
    lb = summ["labeller_b"]
    if "verdict_pairs_A_B" in lb:
        add(f"Verdict pairs (A / B): {lb['verdict_pairs_A_B']}. Opposite verdicts: {len(lb['opposite_verdicts'])}. One decided and "
            f"the other not: {len(lb['one_decided_one_not'])}. |min(2 - |rho|) of B - margin_rho of A|: median and max "
            f"{lb['abs_difference_of_margin_rho_median_max']}.\n")
        for title, rows in (("Opposite verdicts", lb["opposite_verdicts"]), ("One decided, the other not", lb["one_decided_one_not"])):
            if rows:
                add(f"\n{title}:\n")
                add(md_table(["orbit", "stratum", "A verdict", "A margin", "B verdict", "B margin", "B error estimate", "B rung", "B reason"],
                             [[d["id"].split(":")[-1], d["stratum"], d["A_verdict"], fmt(d["A_margin"]), d["B_verdict"], fmt(d["B_margin"]),
                               fmt(d["B_margin_err"]), d["B_rung"], d["B_reason"] or d["B_error"]] for d in rows]))
    else:
        add(lb["note"] + "\n")
    add("\n## Flag audit (descriptive; catalogue flags are never labels or inputs)\n")
    fa = summ["flag_audit"]
    if "table_flag_verdict" in fa:
        add(f"Flags compared: {fa['n_compared']} (field {fa['field']}). Flag / verdict of labeller A at rung 0: "
            f"{fa['table_flag_verdict']}. Disagreements among decided verdicts: {fa['n_disagreements']} of {fa['n_decided']} "
            f"({fa['disagreements_by_kind']}); |margin| of the disagreements, quantiles 0, 25, 50, 75, 100 %: "
            f"{fa['abs_margin_of_disagreements_quantiles_0_25_50_75_100']}; with |margin| below 1e-4: "
            f"{fa['disagreements_with_abs_margin_below_1e-4']}.\n")
        if fa["disagreements"]:
            add("\nDisagreements (largest |margin| first; at most 60 shown, all in summary.json):\n")
            add(md_table(["orbit", "flag", "verdict", "margin", "error estimate", "margin_rho", "closure"],
                         [[d["id"].split(":")[-1], d["flag"], d["verdict"], fmt(d["margin"]), fmt(d["margin_err"]), fmt(d["margin_rho"]),
                           fmt(d["closure"])] for d in fa["disagreements"][:60]]))
    else:
        add(fa["note"] + "\n")
    add("\n## Usability, code checksums, slow instabilities\n")
    hl = summ["health"]
    add(f"Shares of the sampled orbits: {hl['shares']}; populated blocks: {hl['populated_blocks']}. Warnings: "
        + ("; ".join(hl["warnings"]) if hl["warnings"] else "none") + ".\n")
    add(f"\nCode: recorded changes during the run {hl['code']['recorded_code_changed_during_run']}; files now differing from "
        f"the run's {hl['code']['files_differing_from_the_run']}; FREEZE_MANIFEST.txt SHA-256 {hl['code']['freeze_manifest_sha256']}, "
        f"files differing from it {hl['code'].get('files_differing_from_freeze_manifest')}.\n")
    sl = hl["slow_instabilities"]
    add(f"\nLinearly unstable orbits whose linear growth over N = {sl['horizon']} periods stays below a factor (no label at "
        f"that N can show the instability): sampled {dict((k, len(v)) for k, v in sl['sampled'].items())}; family {sl['family']}.\n")
    add("\n## Statuses and cost\n")
    stt = summ["statuses"]
    add(f"Prep errors: {len(stt['prep_errors'])}. Twist status by stratum: {stt['twist_status_by_stratum']}. Scores available: "
        f"{stt['scores_available']}. Refined and accepted: {stt['refined_and_accepted']}; largest closure error of a state in "
        f"use: {fmt(stt['closure_used_max'])}; states above the closure bound: {len(stt['closure_not_meeting_bound'])}. Orbits whose "
        f"S_bin differs from the sign of the refined state's margin: {len(stt['S_bin_differs_from_refined_state_sign'])}.\n")
    c = summ["cost"]
    add(f"\nCPU seconds: O3 {c['cpu_o3_total']:.0f}; tolerance re-check {c['cpu_recheck_tol']:.0f}; 113-bit re-check "
        f"{c['cpu_recheck_mp']:.0f}; mode-wise {c['cpu_modewise']:.0f} ({c['modewise_orbits']} orbits); H-compress "
        f"{c['cpu_hcompress']:.0f}; labeller B {c['cpu_labeller_b']:.0f}. O3 per orbit by stratum (mean, max): "
        + ", ".join(f"{r['stratum']} {r['cpu_o3_mean']:.0f}, {r['cpu_o3_max']:.0f}" for r in c["o3_by_stratum"]) + ".\n")
    pathlib.Path(path).write_text("\n".join(L))


def write_csv(orbs, run, path):
    cfg = run["cfg"]
    nr = len(cfg["o3"]["rho_ladder"])
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["id", "m1", "m2", "m3", "stratum_sampling", "stratum", "block", "weight", "margin_family", "verdict_family",
                    "margin", "verdict", "margin_rho", "S_bin", "margin_refined", "verdict_refined", "twist_status",
                    "S1", "S2", "S3", "S4", "S5", "usable", "Y_primary", "Y_with_drift", "Y_primary_check_horizon"]
                   + [f"share_primary_rho{j}" for j in range(nr)] + [f"share_with_drift_rho{j}" for j in range(nr)]
                   + ["rho50_primary", "rho50_code_primary", "rho50_with_drift", "rho50_code_with_drift", "labeller_B_verdict",
                      "labeller_B_margin"] + [f"C1_K{int(K)}_predicted_stable" for K in cfg["hcompress"]["K"]])
        for o in orbs:
            sc = o.get("scores") or {}
            row = [o["id"], *(o.get("masses") or ["", "", ""]), o["stratum_sampling"], o["stratum"], o["block"], o["weight"],
                   o["margin_family"], o["verdict_family"], o["margin"], o["verdict"], o.get("margin_rho"), o["S_bin"],
                   o.get("margin_refined"), o.get("verdict_refined"), o.get("twist_status"), sc.get("S1_resdist"),
                   sc.get("S2_twist_reach"), sc.get("S3_nf_radius"), sc.get("S4_combined"), sc.get("S5_twist_cond"), int(o["usable"])]
            if o["usable"]:
                p, q = o["o3"]["primary"], o["o3"]["with_drift"]
                r1, r2 = pl.rho50_coded(p, cfg), pl.rho50_coded(q, cfg)
                row += [p["Y"], q["Y"], o["o3"]["primary_check"]["Y"], *p["share"], *q["share"], r1[0], r1[1], r2[0], r2[1]]
            else:
                row += [""] * (3 + 2 * nr + 4)
            b = run["labeller_b"].get(o["id"]) or {}
            row += [b.get("verdict"), b.get("margin")]
            h = (run["hcompress"].get(o["id"]) or {}).get("K") or {}
            row += [(h.get(str(int(K))) or {}).get("predicted_stable") for K in cfg["hcompress"]["K"]]
            w.writerow(row)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--config", required=True)
    ap.add_argument("--run", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    cfg_an = json.loads(pathlib.Path(a.config).read_text())
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    # resume: nothing is recomputed when no input, config or code file has changed
    key = inputs_key(a.run, a.config)
    done = out / "analysis_done.json"
    if done.exists() and json.loads(done.read_text()).get("key") == key and (out / "verdicts.json").exists():
        v = json.loads((out / "verdicts.json").read_text())
        print(f"VERDICT TABLE for {v['family']} (data tier {v['data_tier']}"
              + ("" if v["carries_weight"] else "; development data: carries no weight") + ")")
        print(verdict_table(v))
        for wmsg in v.get("warnings") or []:
            print("WARNING: " + wmsg)
        print("RESUME SUMMARY analysis: inputs, config and code unchanged; jobs run now 0, already done and skipped 1")
        return
    run = load(a.run, cfg_an)
    orbs = build_orbits(run)
    summ = {"run": run["dir"], "family": run["name"], "data_tier": run["tier"],
            "carries_weight": run["tier"] == "lockbox",
            "analysis_config_file": str(pathlib.Path(a.config).resolve()), "analysis_config_sha256": pl.sha256(a.config),
            "run_config_sha256": run["used"]["config_sha256"], "run_config_is_analysis_config": run["config_is_analysis_config"],
            "analysis_code_sha256": pl.sha256(__file__), "run_code_sha256": run["used"].get("code_sha256"),
            "code_changed_during_run": run["used"].get("code_changed_during_run", []),
            "y_rho": run["cfg"]["o3"]["y_rho"], "rho_ladder": run["cfg"]["o3"]["rho_ladder"],
            "neighbours_expected_per_orbit": expected_neighbours(run["cfg"]),
            "sample": {k: v for k, v in run["sample"].items() if k != "sample"}}
    summ["health"] = health(orbs, run)
    summ["h_regular"] = {v: h_regular(orbs, run, v, with_baselines=True) for v in run["cfg"]["o3"]["labels"]}
    summ["h_regular"].update({
        "primary_check": h_regular(orbs, run, "primary", "_check"),
        "with_drift_check": h_regular(orbs, run, "with_drift", "_check"),
        "primary_S_bin_refined": h_regular(orbs, run, "primary", sbin_key="S_bin_refined")})
    summ["o1_o3"] = o1_o3(orbs, run)
    summ["convergence"] = convergence(orbs, run)
    summ["h_graded"] = {"primary": h_graded(orbs, run, "primary"), "with_drift": h_graded(orbs, run, "with_drift"),
                        "primary_check": h_graded(orbs, run, "primary", "_check"),
                        "primary_undecided_counted_stable": h_graded(orbs, run, "primary", undecided_counted_stable=True)}
    summ["calibration"] = {v: calibration(orbs, run, v) for v in MAIN_LABELS}
    summ["h_compress"] = h_compress(orbs, run)
    summ["h_boundary"] = h_boundary(run)
    summ["labeller_b"] = labeller_b(orbs, run)
    summ["flag_audit"] = flag_audit(run)
    summ["statuses"] = statuses(orbs, run)
    summ["cost"] = cost(orbs, run)
    summ["verdicts"] = make_verdicts(summ)
    write_strict_json(out / "summary.json", summ)
    write_strict_json(out / "verdicts.json", {"family": run["name"], "data_tier": run["tier"],
                                              "carries_weight": summ["carries_weight"],
                                              "protocol": "PROTOCOL.md version 1.0, section 7",
                                              "code_check": summ["health"]["code"], "warnings": summ["health"]["warnings"],
                                              "verdicts": summ["verdicts"]})
    write_tables(summ, run, out / "tables.md")
    write_csv(orbs, run, out / "orbit_table.csv")
    print(f"VERDICT TABLE for {run['name']} (data tier {run['tier']}"
          + ("" if summ["carries_weight"] else "; development data: carries no weight") + ")")
    print(verdict_table(summ))
    for wmsg in summ["health"]["warnings"]:
        print("WARNING: " + wmsg)
    print(f"wrote {out}/summary.json, verdicts.json, tables.md, orbit_table.csv")
    write_strict_json(done, {"key": key})
    print("RESUME SUMMARY analysis: jobs run now 1, already done and skipped 0")


if __name__ == "__main__":
    main()
