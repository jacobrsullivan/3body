"""P3: recommended frozen procedure from experiment 032 (boundary physics). DRAFT FOR FREEZING.

Statement of size. Per orbit P3 reads: the masses (m1, m2; m3 = 1), and ONE number computed from
the orbit and two re-converged neighbours of the same family at rotation angles theta0 +- DELTA
at the same masses: the fold functional

    D = d( L |E|^(1/2) ) / d theta   at fixed masses        (central difference, DELTA = 2e-4)

(L total angular momentum, E total energy, G = 1; any positive mass normalisation may multiply D,
only its sign is used). No variational equations and no monodromy matrix enter D: the neighbours
are found by common.correct, whose Jacobian is a finite difference of the half-period map in the
four unknowns (x1, v1, v2, T).

Fitted part ("training step", uses labelled orbits of a declared training part of the family;
the labels are the reduced characteristic coefficients (a, b) of an independent labeller):
  * events per training orbit:  plus  = an index above +2,  minus = an index below -2,
    cplx = indices complex (a^2 - 4 (b - 2) < 0);
  * one bit sigma: the sign for which [sigma * D < 0] agrees best with `plus` on the training part;
  * for `minus` and for `cplx`: one quadratic form in (ln m1, ln m2), 6 coefficients each, fitted
    by logistic regression (C = 1e4, standardised inputs); an event with a single class in the
    training part is predicted constant;
  * diagnostic: agreement of [sigma * D < 0] with `plus` on the training part. If it is below
    FOLD_MIN_AGREEMENT the family has multiplier-at-(+1) events that are not folds (symmetry
    breaking); P3 then also fits a quadratic form for `plus` and reports that it did.
Prediction: linearly stable  <=>  no event predicted.
Formula size: 1 bit + at most 18 fitted coefficients; degree 2 in (ln m1, ln m2).
"""
from __future__ import annotations

import numpy as np

DELTA = 2.0e-4
FOLD_MIN_AGREEMENT = 0.99
LOGISTIC_C = 1.0e4


def events_from_coeffs(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    disc = a * a - 4.0 * (b - 2.0)
    s = np.sqrt(np.abs(disc))
    hi, lo = (a + s) / 2.0, (a - s) / 2.0
    cplx = disc < 0
    return {"plus": ~cplx & (hi > 2.0), "minus": ~cplx & (lo < -2.0), "cplx": cplx}


def _quad(m1, m2):
    x, y = np.log(np.asarray(m1, float)), np.log(np.asarray(m2, float))
    return np.column_stack([x, y, x * x, x * y, y * y])


class P3:
    def fit(self, m1, m2, D, a, b):
        from sklearn.linear_model import LogisticRegression
        from sklearn.pipeline import make_pipeline
        from sklearn.preprocessing import StandardScaler
        ev = events_from_coeffs(a, b)
        D = np.asarray(D, float)
        agree = {s: float(np.mean((s * D < 0) == ev["plus"])) for s in (+1, -1)}
        self.sigma = max(agree, key=agree.get)
        self.fold_agreement = agree[self.sigma]
        self.use_fold = self.fold_agreement >= FOLD_MIN_AGREEMENT
        self.models = {}
        X = _quad(m1, m2)
        for name in (("minus", "cplx") if self.use_fold else ("plus", "minus", "cplx")):
            y = ev[name]
            if y.all() or not y.any():
                self.models[name] = bool(y[0])
            else:
                self.models[name] = make_pipeline(StandardScaler(), LogisticRegression(C=LOGISTIC_C, max_iter=5000)).fit(X, y)
        return self

    def predict_events(self, m1, m2, D):
        X = _quad(m1, m2)
        out = {}
        if self.use_fold:
            out["plus"] = self.sigma * np.asarray(D, float) < 0
        for name, mdl in self.models.items():
            out[name] = np.full(len(X), mdl) if isinstance(mdl, bool) else mdl.predict(X).astype(bool)
        return out

    def predict_stable(self, m1, m2, D):
        ev = self.predict_events(m1, m2, D)
        bad = np.zeros(len(np.asarray(m1)), bool)
        for v in ev.values():
            bad |= v
        return ~bad

    def describe(self):
        d = {"sigma": int(self.sigma), "fold_agreement_on_training": self.fold_agreement, "use_fold": bool(self.use_fold)}
        for name, mdl in self.models.items():
            if isinstance(mdl, bool):
                d[name] = {"constant": mdl}
            else:
                sc, lr = mdl.steps[0][1], mdl.steps[1][1]
                d[name] = {"scaler_mean": sc.mean_.tolist(), "scaler_scale": sc.scale_.tolist(),
                           "coef": lr.coef_[0].tolist(), "intercept": float(lr.intercept_[0]),
                           "features": ["ln m1", "ln m2", "(ln m1)^2", "ln m1 ln m2", "(ln m2)^2"]}
        return d
