"""Shared evaluation code for experiment 030: fit every surrogate and every label-only baseline
on one anchor set and score them on given test sets. Deterministic (fixed seeds)."""
from __future__ import annotations

import warnings

import numpy as np

import bs_lib as L

_T = {}


def table():
    if not _T:
        t = L.load_table()
        _T["t"] = t
        _T["grid"] = L.Grid(t["m1"], t["m2"])
    return _T["t"], _T["grid"]


POLY_DEGREES = (1, 2, 3, 4, 5, 6, 8, 10, 12, 14, 16, 20)
TENSOR_DEGREES = (2, 3, 4, 6, 8, 10)
RATIONALS = ((2, 1), (2, 2), (3, 2), (4, 2), (4, 4), (6, 2), (6, 4), (8, 4))
KERNELS = ("thin_plate_spline", "cubic", "quintic")
OVERSAMPLING = 2.0          # least-squares classes need n >= OVERSAMPLING * (number of terms)


def specs_for(n, light=False):
    out = [("poly", d) for d in POLY_DEGREES if L.n_terms(d) * OVERSAMPLING <= n]
    if not light:
        out += [("tensor", d) for d in TENSOR_DEGREES if L.n_terms(d, "tensor") * OVERSAMPLING <= n]
        out += [("rat", d, e) for d, e in RATIONALS if (L.n_terms(d) + L.n_terms(e) - 1) * OVERSAMPLING <= n]
    out += [("rbf", k) for k in KERNELS if n >= 10]
    return out


def _compact(c):
    r = {k: c[k] for k in ("TP", "FN", "FP", "TN", "bal_acc", "acc")}
    if "strata" in c:
        r["strata"] = [[s["TP"], s["FN"], s["FP"], s["TN"]] for s in c["strata"]]
    if "boundary" in c:
        r["boundary"] = c["boundary"]
    return r


def score_all(t, grid, pred, tests, mask):
    """tests: dict name -> index array. The first entry is the main test set (gets strata and the
    boundary error); the others get the confusion table only."""
    out = {}
    for i, (name, idx) in enumerate(tests.items()):
        if i == 0:
            out[name] = _compact(L.score(t, grid, pred, idx, mask))
        else:
            out[name] = _compact(L.confusion(t["stable"][idx], pred[idx]))
    return out


def surrogate_rows(X, anc, tests, mask=None, specs=None, targets=("ab", "rho", "g_asinh", "margin", "label")):
    t, grid = table()
    rows = []
    main = next(iter(tests.values()))
    for spec in specs:
        for target in targets:
            if spec[0] == "rat" and target in ("margin", "g_asinh"):
                continue
            row = {"kind": "surrogate" if target != "label" else "baseline", "model": list(spec),
                   "target": target, "size": L.spec_size(spec, len(anc))}
            try:
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore")
                    P = L.make_model(spec).fit(X[anc], L.target_matrix(t, target, anc)).predict(X)
                sc, ah, bh = L.decide(target, P)
                sc = np.nan_to_num(sc, nan=-1.0)
                row["scores"] = score_all(t, grid, sc > 0, tests, mask)
                if ah is not None:
                    row["rms_a"] = float(np.sqrt(np.mean((ah[main] - t["a"][main]) ** 2)))
                    row["rms_b"] = float(np.sqrt(np.mean((bh[main] - t["b"][main]) ** 2)))
                    row["max_a"] = float(np.max(np.abs(ah[main] - t["a"][main])))
            except Exception as exc:  # noqa: BLE001
                row["error"] = repr(exc)[:200]
            rows.append(row)
    return rows


# ----------------------------------------------------------------------------------------------
# label-only baselines (scikit-learn); hyper-parameters chosen by cross-validation on the anchors
# ----------------------------------------------------------------------------------------------
def _cv(y):
    from sklearn.model_selection import StratifiedKFold
    k = int(min(5, np.bincount(y.astype(int), minlength=2).min()))
    return StratifiedKFold(k, shuffle=True, random_state=0) if k >= 2 else None


def baseline_rows(X, anc, tests, mask=None, logit_degrees=(1, 2, 3, 4, 6, 8)):
    from sklearn.ensemble import GradientBoostingClassifier
    from sklearn.linear_model import LogisticRegression
    from sklearn.model_selection import GridSearchCV, cross_val_score
    from sklearn.neighbors import KNeighborsClassifier
    from sklearn.neural_network import MLPClassifier
    from sklearn.svm import SVC

    t, grid = table()
    y = t["stable"][anc].astype(int)
    n = len(anc)
    rows = []

    def add(name, pred, extra=None):
        row = {"kind": "baseline", "model": [name], "target": "label",
               "scores": score_all(t, grid, np.asarray(pred, bool), tests, mask)}
        row.update(extra or {})
        rows.append(row)

    if y.min() == y.max():                      # one class only among the anchors
        const = np.full(len(X), bool(y[0]))
        for name in ("logit_cv", "knn_cv", "gbt", "mlp", "svm_rbf"):
            add(name, const, {"note": "anchors hold one class; constant prediction"})
        return rows
    cv = _cv(y)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        # logistic regression on the same polynomial basis
        best = None
        for d in logit_degrees:
            if L.n_terms(d) * OVERSAMPLING > n and d > 1:
                continue
            F = L.poly_design(X, d)[:, 1:]
            for C in (1.0, 1e2, 1e4):
                clf = LogisticRegression(C=C, max_iter=3000)
                s = cross_val_score(clf, F[anc], y, cv=cv).mean() if cv is not None else 0.0
                clf.fit(F[anc], y)
                pred = clf.predict(F) == 1
                if C == 1e4:
                    add(f"logit_poly{d}", pred, {"size": L.n_terms(d)})
                if best is None or s > best[0] + 1e-12:
                    best = (s, d, C, pred)
        add("logit_cv", best[3], {"chosen": {"degree": best[1], "C": best[2]}, "size": L.n_terms(best[1])})
        # k nearest neighbours
        ks = [k for k in (1, 3, 5, 9) if k <= n * 0.8 - 1] or [1]
        if cv is not None:
            gs = GridSearchCV(KNeighborsClassifier(), {"n_neighbors": ks}, cv=cv).fit(X[anc], y)
            add("knn_cv", gs.predict(X) == 1, {"chosen": gs.best_params_})
        add("knn1", KNeighborsClassifier(1).fit(X[anc], y).predict(X) == 1)
        # gradient-boosted trees
        gbt = GradientBoostingClassifier(n_estimators=200, max_depth=3, learning_rate=0.1, random_state=0)
        add("gbt", gbt.fit(X[anc], y).predict(X) == 1)
        # small neural network
        if cv is not None:
            gs = GridSearchCV(MLPClassifier(hidden_layer_sizes=(32, 32), activation="tanh", solver="lbfgs",
                                            max_iter=3000, random_state=0),
                              {"alpha": [1e-4, 1e-2]}, cv=cv).fit(X[anc], y)
            add("mlp", gs.predict(X) == 1, {"chosen": gs.best_params_})
        else:
            mlp = MLPClassifier(hidden_layer_sizes=(32, 32), activation="tanh", solver="lbfgs",
                                max_iter=3000, random_state=0, alpha=1e-4).fit(X[anc], y)
            add("mlp", mlp.predict(X) == 1)
        # support-vector machine, radial kernel
        if cv is not None:
            gs = GridSearchCV(SVC(kernel="rbf"), {"C": [1, 10, 100, 1e3, 1e4], "gamma": [0.1, 0.3, 1, 3, 10]},
                              cv=cv).fit(X[anc], y)
            add("svm_rbf", gs.predict(X) == 1, {"chosen": gs.best_params_})
        else:
            add("svm_rbf", SVC(kernel="rbf", C=100, gamma=1).fit(X[anc], y).predict(X) == 1)
    return rows
