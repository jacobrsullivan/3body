"""Step 5: put the pieces together for roadmap_case2 and score criteria against labeller A.

Inputs : results/032_boundary_physics/orbit_table__roadmap_case2.csv   (01, trajectory only)
         results/032_boundary_physics/fold__roadmap_case2.csv          (02, trajectory only)
         results/labels_rung0/liliao_large__roadmap_case2.jsonl        (labeller A: a, b, margin, verdict)
Outputs: results/032_boundary_physics/merged__roadmap_case2.csv, score_summary.json,
         boundary_points.csv; figures fig_*.png in the experiment folder.

Run:  .env/bin/python experiments/032_boundary_physics/05_score.py
"""
import json
import warnings

import numpy as np
import pandas as pd

import common as C

warnings.filterwarnings("ignore")
SEED = 32
BANDS = [0.0, 2.05, 5.05, 9.05, 14.05, 21.05, 40.0]      # m2 bands of the block split


# ------------------------------------------------------------------------------ data
def load():
    tab = pd.read_csv(C.RES / "orbit_table__roadmap_case2.csv")
    fold = pd.read_csv(C.RES / "fold__roadmap_case2.csv")
    lab = []
    for line in open(C.LABELS_CASE2):
        d = json.loads(line)
        a, b = d["runs"][-1]["coeffs"]
        lab.append({"id": d["id"], "a": a, "b": b, "margin": d["margin"], "verdict": d["verdict"]})
    df = tab.merge(pd.DataFrame(lab), on="id").merge(
        fold[["id", "ok", "dL_dtheta_fixedE", "dlnL2E_dtheta", "dlntau_dtheta"]], on="id")
    disc = df.a ** 2 - 4 * (df.b - 2)
    df["disc"] = disc
    df["rho1"] = (df.a + np.sqrt(disc)) / 2
    df["rho2"] = (df.a - np.sqrt(disc)) / 2
    df["stable"] = df.verdict == "stable"
    M = df.m1 + df.m2 + df.m3
    df["q_out"] = df.m1 / (df.m2 + df.m3)                       # outer body / inner pair
    df["q_in"] = np.minimum(df.m2, df.m3) / np.maximum(df.m2, df.m3)
    df["beta"] = 27 * (df.m1 * df.m2 + df.m2 * df.m3 + df.m3 * df.m1) / M ** 2
    df["ln_m1"], df["ln_m2"] = np.log(df.m1), np.log(df.m2)
    df["hill_ratio"] = df.L2E / df[["L2E_coll_mid1", "L2E_coll_mid2", "L2E_coll_mid3"]].max(axis=1)
    df["hill_ratio_min"] = df.L2E / df[["L2E_coll_mid1", "L2E_coll_mid2", "L2E_coll_mid3"]].min(axis=1)
    # scale-free signed angular momentum, normalised by its value for the circular Lagrange orbit
    df["ell"] = df.L * np.sqrt(np.abs(df.E)) / np.sqrt(df.L2E_lagrange)
    df["fold_D"] = df.dL_dtheta_fixedE * np.sqrt(np.abs(df.E)) / np.sqrt(df.L2E_lagrange)   # d ell / d theta
    df["r13_ratio"] = df.rmin_13 / df.rmax_23
    # published hierarchical-triple criteria (formulas as read in arXiv:2207.03151, eqs 1, 2, 4)
    Rp = df.a_out_mean * (1 - df.e_out_mean)
    ma = 2.8 * ((1 + df.q_out) * (1 + df.e_out_mean) / np.sqrt(1 - df.e_out_mean)) ** 0.4
    df["MA01_coplanar"] = Rp / df.a_in_mean / ma                    # > 1 : "stable"
    df["MA01_retro"] = Rp / df.a_in_mean / (ma * (1 - 0.3))         # i_mut = pi
    Y = Rp / (df.a_in_mean * (1 + df.e_in_mean))
    qo3, qi3 = df.q_out ** (-1 / 3), df.q_in ** (-1 / 3)
    ycrit = 1 + 3.7 / qo3 - 2.2 / (1 + qo3) + 1.4 / qi3 * (qo3 - 1) / (qo3 + 1)
    df["EK95"] = Y / ycrit
    vcrit = 2.4 * ((1 + df.q_out) / ((1 + df.e_in_mean) * np.sqrt(1 - df.e_out_mean))) ** 0.4 \
        * (((1 - 0.2 * df.e_in_mean + df.e_out_mean) / 8) * (-2.0) + 1)
    df["V22_retro"] = Y / vcrit
    # quadrupole secular apsidal angles per period [MEM], from the orbit's mean elements
    al = df.a_in_mean / df.a_out_mean
    df["g_in_T"] = 2 * np.pi * 3 * 0.75 * df.q_out * al ** 3 * np.sqrt(1 - df.e_in_mean ** 2) / (1 - df.e_out_mean ** 2) ** 1.5
    df["g_out_T"] = 2 * np.pi * 0.75 * (df.m2 * df.m3 / (df.m2 + df.m3) ** 2) * al ** 2 * (1 + 1.5 * df.e_in_mean ** 2) / (1 - df.e_out_mean ** 2) ** 2
    df["phi1"] = np.arccos(np.clip(df.rho1 / 2, -1, 1))
    df["phi2"] = np.arccos(np.clip(df.rho2 / 2, -1, 1))
    df["band"] = np.digitize(df.m2, BANDS) - 1
    return df.sort_values(["m2", "m1"]).reset_index(drop=True)


# ------------------------------------------------------------------------------ metrics
def confusion(y, p):
    y, p = np.asarray(y, bool), np.asarray(p, bool)
    tp, tn = int(np.sum(y & p)), int(np.sum(~y & ~p))
    fp, fn = int(np.sum(~y & p)), int(np.sum(y & ~p))
    tpr = tp / max(tp + fn, 1)
    tnr = tn / max(tn + fp, 1)
    return {"tp": tp, "tn": tn, "fp": fp, "fn": fn, "bal_acc": 0.5 * (tpr + tnr), "acc": (tp + tn) / len(y)}


def strata(df, p):
    out = {}
    am = df.margin.abs().values
    for name, lo, hi in (("|margin|<1e-3", 0, 1e-3), ("1e-3..1e-2", 1e-3, 1e-2), (">=1e-2", 1e-2, np.inf)):
        s = (am >= lo) & (am < hi)
        y = df.stable.values[s]
        out[name] = {"n": int(s.sum()), "n_stable": int(y.sum()), "errors": int(np.sum(y != np.asarray(p)[s])),
                     "error_rate": float(np.mean(y != np.asarray(p)[s])) if s.sum() else None}
    return out


def row_boundary_error(df, p):
    """Per m2 row: |number of cells predicted unstable - number truly unstable| * 0.1 (mass
    units of m1); exact boundary displacement when each row has a single transition."""
    g = pd.DataFrame({"m2": df.m2.values, "y": df.stable.values, "p": np.asarray(p, bool)}).groupby("m2")
    e = (g.p.sum() - g.y.sum()).abs() * 0.1
    return {"rows": int(len(e)), "median": float(e.median()), "p95": float(e.quantile(0.95)), "max": float(e.max())}


def auc(y, s):
    from sklearn.metrics import roc_auc_score
    return float(roc_auc_score(y, s))


def best_threshold(x, y):
    """Best single threshold and direction for balanced accuracy (fit)."""
    xs = np.unique(np.quantile(x, np.linspace(0, 1, 400)))
    best = (0.0, None, 1)
    P, N = y.sum(), (~y).sum()
    for t in xs:
        for sgn in (1, -1):
            p = (x > t) if sgn > 0 else (x <= t)
            ba = 0.5 * (np.sum(p & y) / P + np.sum(~p & ~y) / N)
            if ba > best[0]:
                best = (float(ba), float(t), sgn)
    return best


def apply_threshold(x, t, sgn):
    return (x > t) if sgn > 0 else (x <= t)


def quad_features(X):
    a, b = X[:, 0], X[:, 1]
    return np.column_stack([a, b, a * a, a * b, b * b])


def fit_quadratic(X, y):
    """Logistic regression on a quadratic form in two variables (6 coefficients)."""
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    return make_pipeline(StandardScaler(), LogisticRegression(C=1e4, max_iter=5000)).fit(quad_features(X), y)


PAIRS = {"masses (ln m1, ln m2)": ["ln_m1", "ln_m2"],
         "orbit shape (e_in, e_out)": ["e_in_mean", "e_out_mean"],
         "approach (ln m2, rmin13/rmax23)": ["ln_m2", "r13_ratio"]}


def predictors(train, test):
    """All fitted predictors: returns {name: predicted stable (bool array on test)}."""
    from sklearn.neighbors import KNeighborsClassifier
    out = {}
    ytr = train.stable.values
    out["majority class"] = np.full(len(test), ytr.mean() > 0.5)
    for nm, col in (("threshold on m1/m3", "m1"), ("threshold on m2/m3", "m2"),
                    ("threshold on m1/(m2+m3)", "q_out"), ("threshold on m1/m2", None)):
        xtr = train[col].values if col else (train.m1 / train.m2).values
        xte = test[col].values if col else (test.m1 / test.m2).values
        ba, t, sgn = best_threshold(xtr, ytr)
        out[nm] = apply_threshold(xte, t, sgn)
    for k in (1, 5):
        out[f"kNN k={k} on (m1, m2)"] = KNeighborsClassifier(k).fit(train[["m1", "m2"]], ytr).predict(test[["m1", "m2"]])
    out["kNN k=5 on (ln m1, ln m2)"] = KNeighborsClassifier(5).fit(train[["ln_m1", "ln_m2"]], ytr).predict(test[["ln_m1", "ln_m2"]])
    # published criteria with the threshold re-fitted on the training part
    for col in ("hill_ratio", "MA01_retro", "EK95", "V22_retro", "beta"):
        ba, t, sgn = best_threshold(train[col].values, ytr)
        out[f"{col}, threshold refitted"] = apply_threshold(test[col].values, t, sgn)
    # one quadratic form fitted directly to the verdict
    for nm, cols in PAIRS.items():
        out[f"verdict ~ one quadratic in {nm}"] = fit_quadratic(train[cols].values, ytr).predict(quad_features(test[cols].values))
    # event-typed criteria
    fold_ok = test.fold_D.values > 0                       # index 1 elliptic (no fit)
    out["fold functional alone (D > 0)"] = fold_ok
    for nm, cols in PAIRS.items():
        pd_ok = fit_quadratic(train[cols].values, (train.rho2 > -2).values).predict(quad_features(test[cols].values))
        out[f"P3: fold AND quadratic for index 2 in {nm}"] = fold_ok & pd_ok
        i1_ok = fit_quadratic(train[cols].values, (train.rho1 < 2).values).predict(quad_features(test[cols].values))
        out[f"two quadratics (index 1, index 2) in {nm}"] = i1_ok & pd_ok
    return out


if __name__ == "__main__":
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from rfi import catalog
    df = load()
    df.to_csv(C.RES / "merged__roadmap_case2.csv", index=False)
    S = {"n": int(len(df)), "n_stable": int(df.stable.sum()), "fold_converged": int(df.ok.sum())}

    # ---------------- Q2: which index crosses what
    typ = np.where((df.rho1 > 2) & (df.rho2 < -2), "HI", np.where(df.rho1 > 2, "HE", np.where(df.rho2 < -2, "EI", "EE")))
    df["type"] = typ
    S["types"] = {k: int(v) for k, v in zip(*np.unique(typ, return_counts=True))}
    S["min_discriminant"] = float(df.disc.min())
    S["min_index_gap"] = float(np.sqrt(df.disc.min()))
    S["rho1_range"] = [float(df.rho1.min()), float(df.rho1.max())]
    S["rho2_range"] = [float(df.rho2.min()), float(df.rho2.max())]
    S["stable_margin_max"] = float(df.margin[df.stable].max())
    bpts = []
    for m2, g in df.groupby("m2"):
        x = g.m1.values
        for col, thr, lab in (("rho1", 2.0, "rho1=+2"), ("rho2", -2.0, "rho2=-2"), ("fold_D", 0.0, "fold D=0")):
            y = g[col].values - thr
            for k in np.where((y[:-1] * y[1:] < 0) & (np.diff(x) < 0.11))[0]:
                w = y[k] / (y[k] - y[k + 1])
                other = g["rho2" if col != "rho2" else "rho1"].values[k]
                on_bnd = bool(g.stable.values[k] != g.stable.values[k + 1])
                bpts.append({"event": lab, "m2": m2, "m1": x[k] + w * 0.1, "other_index": other, "on_stability_boundary": on_bnd})
    bp = pd.DataFrame(bpts)
    bp.to_csv(C.RES / "boundary_points.csv", index=False)
    S["boundary_rows"] = {ev: {"crossings": int((bp.event == ev).sum()),
                               "on_stability_boundary": int(((bp.event == ev) & bp.on_stability_boundary).sum()),
                               "m2_range_on_boundary": [float(bp[(bp.event == ev) & bp.on_stability_boundary].m2.min()),
                                                        float(bp[(bp.event == ev) & bp.on_stability_boundary].m2.max())]}
                          for ev in ("rho1=+2", "rho2=-2")}
    # fold zero against rho1 = 2 zero, row by row
    a = bp[bp.event == "rho1=+2"].sort_values(["m2", "m1"]).reset_index(drop=True)
    f = bp[bp.event == "fold D=0"].sort_values(["m2", "m1"]).reset_index(drop=True)
    S["fold_vs_rho1"] = {"sign_agreement": float(np.mean((df.fold_D > 0) == (df.rho1 < 2))),
                         "n_disagree": int(np.sum((df.fold_D > 0) != (df.rho1 < 2))),
                         "n_rho1_crossings": int(len(a)), "n_fold_crossings": int(len(f))}
    if len(a) == len(f):
        d = np.abs(a.m1.values - f.m1.values)
        S["fold_vs_rho1"].update({"location_diff_median": float(np.median(d)), "location_diff_max": float(d.max())})
    S["lnL2E_version_disagreements"] = int(np.sum((df.dlnL2E_dtheta > 0) != (df.rho1 < 2)))
    S["n_negative_L"] = int((df.L < 0).sum())

    # ---------------- the family's edge (cells next to a "non-periodic" mass point)
    cls = catalog._module("liliao_large").load_roadmap_classification(2)      # development tier table
    npk = {(round(float(c["m1"]) * 10), round(float(c["m2"]) * 10)) for c in cls if c["cls"] == "non_periodic"}
    S["classification_counts"] = {k: int(v) for k, v in zip(*np.unique([c["cls"] for c in cls], return_counts=True))}
    key = list(zip(np.round(df.m1 * 10).astype(int), np.round(df.m2 * 10).astype(int)))
    edge = np.array([any((i + di, j + dj) in npk for di, dj in ((1, 0), (-1, 0), (0, 1), (0, -1))) for i, j in key])
    df["edge"] = edge
    e = df[edge]
    S["family_edge"] = {"cells": int(edge.sum()), "stable": int(e.stable.sum()),
                        "rho1_minus_2": [float(e.rho1.min() - 2), float((e.rho1 - 2).median()), float(e.rho1.max() - 2)],
                        "rho2": [float(e.rho2.min()), float(e.rho2.median()), float(e.rho2.max())],
                        "n_within_1e-3_of_rho1_2": int((np.abs(e.rho1 - 2) < 1e-3).sum()),
                        "n_within_1e-2_of_rho2_m2": int((np.abs(e.rho2 + 2) < 1e-2).sum()),
                        "index_gap_min": float(np.sqrt(e.disc.min())), "types": {k: int(v) for k, v in zip(*np.unique(e.type, return_counts=True))}}

    # ---------------- Q1 numbers
    S["description"] = {c: [float(df[c].min()), float(df[c].median()), float(df[c].max())] for c in
                        ("wind_23", "wind_12", "wind_13", "e_in_mean", "e_out_mean", "a_in_mean", "a_out_mean",
                         "Rout_min", "rmin_23", "rmax_23", "ell", "hill_ratio", "hill_ratio_min", "sym_half_resid",
                         "evec_out_arg", "tau", "E", "L", "T")}
    S["description"]["a_out_over_a_in"] = [float(v) for v in np.quantile(df.a_out_mean / df.a_in_mean, [0, 0.5, 1])]
    S["description"]["abs_evec_in_arg_minus_pi_max"] = float(np.max(np.abs(np.abs(df.evec_in_arg) - np.pi)))
    S["description"]["order_t0"] = {k: int(v) for k, v in df.order_t0.astype(str).value_counts().items()}
    S["description"]["order_half"] = {k: int(v) for k, v in df.order_half.astype(str).value_counts().items()}
    S["description"]["nperi_23"] = {int(k): int(v) for k, v in df.nperi_23.value_counts().items()}

    # ---------------- Q3: stability angles against quadrupole secular angles
    st = df[df.stable]
    from scipy.stats import spearmanr
    S["secular_comparison_stable_orbits"] = {
        "n": int(len(st)),
        "phi1_range": [float(st.phi1.min()), float(st.phi1.max())], "phi2_range": [float(st.phi2.min()), float(st.phi2.max())],
        "g_in_T_range": [float(st.g_in_T.min()), float(st.g_in_T.max())], "g_out_T_range": [float(st.g_out_T.min()), float(st.g_out_T.max())],
        "spearman": {f"{a}~{b}": float(spearmanr(st[a], st[b])[0]) for a in ("phi1", "phi2") for b in ("g_in_T", "g_out_T")},
        "ratio_phi2_over_g_in_T": [float(v) for v in np.quantile(st.phi2 / st.g_in_T, [0, 0.5, 1])],
        "ratio_phi1_over_g_out_T": [float(v) for v in np.quantile(st.phi1 / st.g_out_T, [0, 0.5, 1])],
        "ratio_phi1_over_g_sum_T": [float(v) for v in np.quantile(st.phi1 / (st.g_in_T + st.g_out_T), [0, 0.5, 1])]}

    # ---------------- Q4: published criteria as stated
    y = df.stable.values
    pub = {}
    for name, col, thr in (("Hill-type: L^2|E| >= largest collinear value", "hill_ratio", 1.0),
                           ("Hill-type: L^2|E| >= smallest collinear value", "hill_ratio_min", 1.0),
                           ("Mardling-Aarseth 2001, coplanar form", "MA01_coplanar", 1.0),
                           ("Mardling-Aarseth 2001 with inclination factor at i = pi", "MA01_retro", 1.0),
                           ("Eggleton-Kiseleva 1995", "EK95", 1.0),
                           ("Vynatheya et al. 2022 at i = pi", "V22_retro", 1.0)):
        p = df[col].values > thr
        ba, t, sgn = best_threshold(df[col].values, y)
        pub[name] = {"as_stated": confusion(y, p), "predicted_stable": int(p.sum()),
                     "value_range": [float(df[col].min()), float(df[col].max())],
                     "auc_higher_is_stable": auc(y, df[col].values),
                     "best_threshold_in_sample": {"bal_acc": ba, "threshold": t, "direction": "stable above" if sgn > 0 else "stable below"}}
    p = df.beta.values < 1
    ba, t, sgn = best_threshold(df.beta.values, y)
    pub["Routh-Gascheau beta < 1"] = {"as_stated": confusion(y, p), "predicted_stable": int(p.sum()),
                                      "value_range": [float(df.beta.min()), float(df.beta.max())],
                                      "auc_higher_is_stable": auc(y, df.beta.values),
                                      "best_threshold_in_sample": {"bal_acc": ba, "threshold": t, "direction": "stable above" if sgn > 0 else "stable below"}}
    S["published_criteria"] = pub

    # ---------------- Q5: scoring. (i) in-sample; (ii) leave-one-m2-band-out; (iii) piece A <-> piece B
    def score_split(name, folds):
        acc = {}
        for tr, te in folds:
            pr = predictors(df[tr], df[te])
            for k, p in pr.items():
                acc.setdefault(k, np.zeros(len(df), bool))[te] = np.asarray(p, bool)
        cov = np.zeros(len(df), bool)
        for tr, te in folds:
            cov |= te
        sub = df[cov]
        res = {}
        for k, p in acc.items():
            res[k] = {**confusion(sub.stable.values, p[cov]), "strata": strata(sub, p[cov]),
                      "row_boundary_error": row_boundary_error(sub, p[cov])}
        S.setdefault("scores", {})[name] = {"n_test": int(cov.sum()), "n_test_stable": int(sub.stable.sum()), "results": res}
        return acc

    allm = np.ones(len(df), bool)
    score_split("in-sample (fit and test on all orbits)", [(allm, allm)])
    bands = [(df.band.values != b, df.band.values == b) for b in range(len(BANDS) - 1)]
    S["bands"] = [{"m2_lo": BANDS[b], "m2_hi": BANDS[b + 1], "n": int((df.band == b).sum()), "n_stable": int(df.stable[df.band == b].sum())}
                  for b in range(len(BANDS) - 1)]
    acc_bands = score_split("leave one m2 band out (6 bands)", bands)
    lo = df.m2.values <= 11.35      # piece A lives at m2 <= 11.3, piece B at m2 >= 11.6
    score_split("train m2 <= 11.3 (piece A side), test m2 > 11.3", [(lo, ~lo)])
    score_split("train m2 > 11.3 (piece B side), test m2 <= 11.3", [(~lo, lo)])
    json.dump(S, open(C.RES / "score_summary.json", "w"), indent=1)

    # ---------------- figures
    npm = np.array([(float(c["m1"]), float(c["m2"])) for c in cls if c["cls"] == "non_periodic"])
    fig, ax = plt.subplots(1, 3, figsize=(18, 5.6))
    col = {"EE": "#4c9be8", "HE": "#f5a623", "EI": "#5cb85c", "HI": "#d9534f"}
    for t, c in col.items():
        s = df.type == t
        ax[0].scatter(df.m1[s], df.m2[s], s=2, marker="s", color=c, label={"EE": "both indices in (-2, 2): linearly stable", "HE": "index 1 > +2 only", "EI": "index 2 < -2 only", "HI": "index 1 > +2 and index 2 < -2"}[t])
    ax[0].scatter(npm[:, 0], npm[:, 1], s=2, marker="s", color="0.3", label='catalogue class "non-periodic"')
    ax[0].legend(markerscale=5, fontsize=8, loc="upper right")
    ax[0].set_title("Which index is outside (-2, 2)  (labeller A)")
    sc = ax[1].scatter(df.m1, df.m2, c=np.clip(df.rho1 - 2, -0.05, 0.05), s=2, marker="s", cmap="RdBu")
    plt.colorbar(sc, ax=ax[1], label="index 1 minus 2 (clipped)")
    fz = bp[bp.event == "fold D=0"]
    ax[1].plot(fz.m1, fz.m2, "k.", ms=1.5, label="zero of the fold functional D (orbits only)")
    ax[1].legend(fontsize=8, loc="upper right")
    ax[1].set_title("Index 1 and the fold of the family in theta")
    sc = ax[2].scatter(df.m1, df.m2, c=np.clip(df.rho2, -4, 2), s=2, marker="s", cmap="RdBu", vmin=-6, vmax=2)
    plt.colorbar(sc, ax=ax[2], label="index 2 (clipped at -4)")
    pz = bp[bp.event == "rho2=-2"]
    ax[2].plot(pz.m1, pz.m2, "k.", ms=1.5, label="index 2 = -2 (period doubling)")
    ax[2].legend(fontsize=8, loc="upper right")
    ax[2].set_title("Index 2")
    for a_ in ax:
        a_.set_xlabel("m1 / m3 (outer body)")
        a_.set_ylabel("m2 / m3 (heavier or lighter member of the close pair)")
    fig.tight_layout()
    fig.savefig(C.EXP / "fig_mass_plane.png", dpi=95)

    fig, ax = plt.subplots(1, 2, figsize=(13, 5.2))
    s = np.abs(df.rho1 - 2) < 0.06
    ax[0].scatter(df.fold_D[s], df.rho1[s] - 2, s=1, c=df.m2[s], cmap="viridis")
    ax[0].axhline(0, color="gray", lw=0.6)
    ax[0].axvline(0, color="gray", lw=0.6)
    ax[0].set_xlim(-3, 3)
    ax[0].set_xlabel("fold functional D = d ell / d theta at fixed masses (from orbits only)")
    ax[0].set_ylabel("index 1 minus 2 (from the monodromy matrix)")
    ax[0].set_title("All points lie in the second and fourth quadrants")
    key_name = "P3: fold AND quadratic for index 2 in masses (ln m1, ln m2)"
    p = acc_bands[key_name]
    ok = p == df.stable.values
    ax[1].scatter(df.m1[ok & df.stable], df.m2[ok & df.stable], s=2, marker="s", color="#4c9be8", label="linearly stable, predicted so")
    ax[1].scatter(df.m1[ok & ~df.stable], df.m2[ok & ~df.stable], s=2, marker="s", color="#f2c9c7", label="linearly unstable, predicted so")
    ax[1].scatter(df.m1[~ok], df.m2[~ok], s=3, marker="s", color="k", label="wrong")
    for b in BANDS[1:-1]:
        ax[1].axhline(b, color="gray", lw=0.5, ls=":")
    ax[1].legend(markerscale=4, fontsize=8)
    ax[1].set_xlabel("m1 / m3")
    ax[1].set_ylabel("m2 / m3")
    ax[1].set_title("P3 (masses version), each m2 band predicted from the other five")
    fig.tight_layout()
    fig.savefig(C.EXP / "fig_fold_and_p3.png", dpi=95)

    fig, ax = plt.subplots(1, 3, figsize=(17, 4.8))
    for a_, (c, lab) in zip(ax, (("e_in_mean", "mean eccentricity of the close pair"), ("e_out_mean", "mean eccentricity of the outer orbit"), ("hill_ratio", "L^2|E| / largest collinear value"))):
        sc = a_.scatter(df.m1, df.m2, c=df[c], s=2, marker="s", cmap="viridis")
        plt.colorbar(sc, ax=a_, label=lab)
        b_ = bp[bp.on_stability_boundary & (bp.event != "fold D=0")]
        a_.plot(b_.m1, b_.m2, "w.", ms=1.5)
        a_.set_xlabel("m1 / m3")
        a_.set_ylabel("m2 / m3")
    fig.suptitle("Orbit descriptors over the mass plane (white: stability boundary)")
    fig.tight_layout()
    fig.savefig(C.EXP / "fig_descriptors.png", dpi=95)

    # ---------------- console summary
    pd.set_option("display.width", 250)
    print(json.dumps({k: S[k] for k in ("n", "n_stable", "types", "min_index_gap", "boundary_rows", "fold_vs_rho1", "family_edge", "bands")}, indent=1))
    for name, d in pub.items():
        print(f"{name:58s} predicted stable {d['predicted_stable']:6d}  BA {d['as_stated']['bal_acc']:.3f}  AUC {d['auc_higher_is_stable']:.3f}  best-threshold BA {d['best_threshold_in_sample']['bal_acc']:.3f}")
    for name, sp in S["scores"].items():
        print("\n==", name, " n_test", sp["n_test"], " stable", sp["n_test_stable"])
        for k, r in sp["results"].items():
            print(f"  {k:62s} BA {r['bal_acc']:.4f} acc {r['acc']:.4f} fp {r['fp']:5d} fn {r['fn']:5d} | row bnd err med {r['row_boundary_error']['median']:.2f} p95 {r['row_boundary_error']['p95']:.2f} | err rate by |margin|: "
                  + " ".join(f"{v['error_rate']:.3f}" for v in r["strata"].values()))
    print("strata sizes:", {k: (v["n"], v["n_stable"]) for k, v in next(iter(S["scores"]["in-sample (fit and test on all orbits)"]["results"].values()))["strata"].items()})
