"""DEVELOPMENT, EXPLORATORY. The rule P, its baselines, and how they are fitted and scored.

Data of one set under one label (function `load`): per orbit the verdict, the sampling stratum
and weight, the outcome Z on every rung (Z = 1 when at least half of the neighbours at that
rung are regular by the label), the outcome Y (share at rho = 1e-4 at least 0.9), and the
per-orbit quantities ("features") that the rules read.

Every rule predicts 0 for an orbit whose verdict is 'unstable' (linearly unstable) and abstains
for an orbit whose verdict is 'undecided' or whose twist could not be computed. For a linearly
stable orbit o:

  threshold rules     P(o, rho) = 1  when  log10 rho <= A + b * log10 x(o)
                      (x a per-orbit quantity; A = log10 a and b fixed in advance or fitted)
        the rule assessed:  x = rho_S2 (one of the conversions below), b = 1, a = c
        baselines:          x = 1 (single radius), the linear margin, the largest entry of
                            |tau_hat|, the distance delta4 to the nearest resonance of order
                            <= 4, the median linear transient amplification L
  logistic baseline   P(o, rho) = 1 when a logistic model on (log10 rho, log10 margin, m1, m2,
                      log10 T*) gives probability >= 1/2 (classes weighted equally)

For the per-orbit outcome Y the same quantities are used with rho fixed at 1e-4: a threshold
rule predicts Y = 1 when s * log10 x(o) >= t (direction s and threshold t fitted for the
baselines; for the rule assessed: c * rho_S2 >= 1e-4).

A fitted threshold maximises the balanced accuracy on the fitting data; among the maximising
values the middle of the widest interval is taken.
"""
from __future__ import annotations

import json
import math
import warnings

import numpy as np

import pred_lib as pl

B_GRID = np.round(np.arange(-3.0, 3.0001, 0.02), 2)

#: conversions of S2 to a distance: feature name -> (text, which kappa)
RHO_VARIANTS = {
    "rho_S2_draw": "rho_S2 with kappa_tot of the measurement's draw (the conversion of experiment 084)",
    "rho_S2_exact": "rho_S2 with kappa_exact (orbit alone: mean over phase and direction)",
    "rho_S2_q50": "rho_S2 with kappa_q50 (orbit alone: median over phase and direction)",
    "rho_S2_q90": "rho_S2 with kappa_q90 (orbit alone: 90th percentile over phase and direction)",
    "rho_FM_q50": "frequency-map distance, median neighbour (orbit alone)",
    "rho_FM_q90": "frequency-map distance, 90th-percentile neighbour (orbit alone)",
}


def _stored_kappa(name):
    f = pl.SETS[name]["folder"] / "conversion.jsonl"
    if not f.exists():
        return {}
    return {r["id"]: r["kappa_tot"] for r in pl.read_jsonl(f) if r.get("status") == "ok"}


def load(name, label, orbits=None):
    """Arrays of one data set under one label. Orbits in the order of orbits.json."""
    orbits = orbits if orbits is not None else pl.load_orbits()
    os_ = [o for o in orbits if o["set"] == name]
    n = len(os_)
    ladder = np.array(os_[0]["ladder"])
    stored = _stored_kappa(name)
    D = {"name": name, "label": label, "n": n, "ladder": ladder, "logrho": np.log10(ladder), "R": len(ladder),
         "ids": [o["id"] for o in os_], "y_rung": os_[0]["y_rung"],
         "verdict": np.array([o["verdict"] for o in os_]),
         "stratum": np.array([o["stratum"] or "" for o in os_]),
         "group": np.unique(np.array([o["stratum_sampling"] for o in os_]), return_inverse=True)[1],
         "w": np.array([o["weight"] if o["weight"] is not None else 1.0 for o in os_], dtype=float),
         "has_weights": os_[0]["weight"] is not None}
    cols = pl.load_neigh(name)
    share, nn = pl.shares(cols, pl.LABELS[label], n, len(ladder))
    D["share"], D["nn"] = share, nn
    D["Z"] = share >= pl.Z_LEVEL
    D["Y"] = share[:, D["y_rung"]] >= pl.Y_LEVEL
    r50 = [pl.rho50_coded(share[i], ladder) for i in range(n)]
    D["rho50"] = np.array([r[0] for r in r50])
    D["rho50_code"] = np.array([r[1] for r in r50])
    twist_ok = np.array([o["twist_status"] == "ok" and o.get("q", {}).get("status") == "ok" for o in os_])
    D["stable"] = (D["verdict"] == "stable") & twist_ok          # the rule can say yes
    D["unstable"] = D["verdict"] == "unstable"                   # the rule says no
    D["abstain"] = ~(D["stable"] | D["unstable"])
    D["scored"] = ~D["abstain"]
    F = {k: np.full(n, np.nan) for k in list(RHO_VARIANTS) + ["sqrtS2", "margin", "tau_hat_max", "delta4", "L",
                                                               "m1", "m2", "Tstar", "one", "S2", "lin_share"]}
    for i, o in enumerate(os_):
        F["m1"][i], F["m2"][i], F["Tstar"][i] = o["masses"][0], o["masses"][1], o["Tstar"]
        F["margin"][i] = o["margin"] if o["margin"] is not None else np.nan
        F["one"][i] = 1.0
        if not D["stable"][i]:
            continue
        q, U, S2 = o["q"], float(o["action_unit"]), float(o["S2"])
        F["S2"][i] = S2
        F["sqrtS2"][i] = math.sqrt(S2)
        kd = stored.get(o["id"], q["draw"]["kappa_tot"])
        F["rho_S2_draw"][i] = pl.rho_from_action(S2, U, kd)
        F["rho_S2_exact"][i] = pl.rho_from_action(S2, U, q["exact"]["kappa_tot"])
        F["rho_S2_q50"][i] = pl.rho_from_action(S2, U, q["exact"]["kappa_q50"])
        F["rho_S2_q90"][i] = pl.rho_from_action(S2, U, q["exact"]["kappa_q90"])
        l50, l90 = q["fm"]["lam_q50"], q["fm"]["lam_q90"]
        F["rho_FM_q50"][i] = 1.0 / math.sqrt(l50) if l50 > 0 else 1e3      # never reaches a resonance: very large
        F["rho_FM_q90"][i] = 1.0 / math.sqrt(l90) if l90 > 0 else 1e3
        F["tau_hat_max"][i] = o["tau_hat_max"]
        F["delta4"][i] = o["delta4"]
        F["L"][i] = q["lin"]["amp_median"]
        F["lin_share"][i] = q["lin"]["share_above_10"]
    D["F"] = F
    return D


def subset(D, mask):
    """The same structure restricted to the orbits of a boolean mask."""
    E = dict(D)
    for k in ("verdict", "stratum", "group", "w", "share", "nn", "Z", "Y", "rho50", "rho50_code", "stable",
              "unstable", "abstain", "scored"):
        E[k] = D[k][mask]
    E["F"] = {k: v[mask] for k, v in D["F"].items()}
    E["ids"] = [i for i, m in zip(D["ids"], mask) if m]
    E["n"] = int(mask.sum())
    return E


# ---------------------------------------------------------------------------------------------
# threshold rules for Z(o, rho)
# ---------------------------------------------------------------------------------------------
def _best_threshold(v, pos, w, const_tp=0.0, const_fp=0.0, const_fn=0.0, const_tn=0.0):
    """Threshold A that maximises the balanced accuracy of 'predict 1 when v <= A'.
    v, pos (bool), w: flat arrays of the items that the threshold decides; const_*: weighted
    counts of items whose prediction does not depend on A. Returns (A, balanced accuracy)."""
    order = np.argsort(v, kind="stable")
    v, pos, w = v[order], pos[order], w[order]
    wp, wn = w * pos, w * (~pos)
    P, N = wp.sum() + const_tp + const_fn, wn.sum() + const_fp + const_tn
    # cut after item i (i = -1: nothing predicted 1)
    tp = np.concatenate([[0.0], np.cumsum(wp)]) + const_tp
    fp = np.concatenate([[0.0], np.cumsum(wn)]) + const_fp
    with np.errstate(invalid="ignore", divide="ignore"):
        ba = 0.5 * (tp / P + (N - fp) / N)
    # cuts are only allowed between distinct values
    ok = np.concatenate([[True], v[1:] != v[:-1], [True]])
    ba = np.where(ok, ba, -np.inf)
    best = np.nanmax(ba)
    idx = np.flatnonzero(ba >= best - 1e-12)
    # interval of A for cut i: (v[i-1], v[i]); ends: one unit beyond the data
    lo = np.concatenate([[v[0] - 1.0], v])
    hi = np.concatenate([v, [v[-1] + 1.0]])
    width = hi[idx] - lo[idx]
    j = idx[np.argmax(width)]
    return float(0.5 * (lo[j] + hi[j])), float(best)


def fit_thr(D, feat, b=None, A=None, weighted=False):
    """Fit log10 a (= A) and b of the threshold rule on the scored orbits of D. b or A given:
    kept fixed. Returns {"A", "b", "ba_fit"}."""
    st, un = D["stable"], D["unstable"]
    w = D["w"] if weighted else np.ones(D["n"])
    Z = D["Z"]
    lx = np.log10(D["F"][feat][st])
    lr = D["logrho"]
    wst = np.repeat(w[st][:, None], D["R"], axis=1)
    zst = Z[st]
    c_fn = float((w[un][:, None] * Z[un]).sum())
    c_tn = float((w[un][:, None] * (~Z[un])).sum())
    if A is not None and b is not None:
        return {"A": float(A), "b": float(b), "ba_fit": None}
    best = None
    for bb in ([b] if b is not None else B_GRID):
        v = lr[None, :] - bb * lx[:, None]
        if A is not None:
            pred = v <= A
            tp, fp = (wst * (pred & zst)).sum(), (wst * (pred & ~zst)).sum()
            fn, tn = (wst * (~pred & zst)).sum() + c_fn, (wst * (~pred & ~zst)).sum() + c_tn
            a_, ba = A, pl.bal_acc(tp, fp, fn, tn)
        else:
            a_, ba = _best_threshold(v.ravel(), zst.ravel(), wst.ravel(), const_fn=c_fn, const_tn=c_tn)
        if best is None or ba > best["ba_fit"] + 1e-12:
            best = {"A": float(a_), "b": float(bb), "ba_fit": float(ba)}
    return best


def predict_thr(D, feat, A, b):
    """Prediction (n x R, bool) of a threshold rule; False for orbits that are not 'stable'."""
    pred = np.zeros((D["n"], D["R"]), dtype=bool)
    st = D["stable"]
    lx = np.log10(D["F"][feat][st])
    pred[st] = D["logrho"][None, :] <= A + b * lx[:, None]
    return pred


def radius_thr(D, feat, A, b):
    """Predicted radius 10^(A + b log10 x) per orbit (NaN where the rule does not say yes)."""
    r = np.full(D["n"], np.nan)
    st = D["stable"]
    r[st] = 10.0 ** (A + b * np.log10(D["F"][feat][st]))
    return r


# ---------------------------------------------------------------------------------------------
# logistic baseline
# ---------------------------------------------------------------------------------------------
def _logit_X(D, with_rho):
    st = D["stable"]
    F = D["F"]
    base = np.column_stack([np.log10(F["margin"][st]), F["m1"][st], F["m2"][st], np.log10(F["Tstar"][st])])
    if not with_rho:
        return base
    n, R = base.shape[0], D["R"]
    return np.column_stack([np.repeat(base, R, axis=0), np.tile(D["logrho"], n)])


def fit_logit(D, outcome="Z", weighted=False):
    """Logistic model among the linearly stable orbits; classes weighted equally (so that it
    aims at balanced accuracy); features standardised; weak L2 penalty (C = 100). Returns a
    dict that predict_logit reads, or None when the fitting data hold one class only."""
    from sklearn.linear_model import LogisticRegression
    st = D["stable"]
    X = _logit_X(D, outcome == "Z")
    y = (D["Z"][st].ravel() if outcome == "Z" else D["Y"][st]).astype(int)
    w = D["w"][st] if weighted else np.ones(int(st.sum()))
    sw = np.repeat(w, D["R"]) if outcome == "Z" else w
    if y.min() == y.max():
        return None
    mu, sd = X.mean(0), X.std(0)
    sd = np.where(sd > 0, sd, 1.0)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        m = LogisticRegression(C=100.0, class_weight="balanced", max_iter=2000)
        m.fit((X - mu) / sd, y, sample_weight=sw)
    return {"mu": mu, "sd": sd, "coef": m.coef_[0].copy(), "intercept": float(m.intercept_[0]), "outcome": outcome}


def predict_logit(D, model):
    st = D["stable"]
    if model["outcome"] == "Z":
        pred = np.zeros((D["n"], D["R"]), dtype=bool)
        if st.any():
            X = (_logit_X(D, True) - model["mu"]) / model["sd"]
            pred[st] = ((X @ model["coef"] + model["intercept"]) >= 0).reshape(int(st.sum()), D["R"])
        return pred
    pred = np.zeros(D["n"], dtype=bool)
    if st.any():
        X = (_logit_X(D, False) - model["mu"]) / model["sd"]
        pred[st] = (X @ model["coef"] + model["intercept"]) >= 0
    return pred


# ---------------------------------------------------------------------------------------------
# rules for the per-orbit outcome Y
# ---------------------------------------------------------------------------------------------
def fit_y(D, feat, direction=None, t=None, weighted=False):
    """Rule 'Y = 1 when linearly stable and s * log10 x >= t'. direction s (+1 / -1) and t
    fitted unless given. Returns {"s", "t", "ba_fit"}."""
    st, un = D["stable"], D["unstable"]
    w = D["w"] if weighted else np.ones(D["n"])
    Y = D["Y"]
    lx = np.log10(D["F"][feat][st])
    c_fn, c_tn = float(w[un][Y[un]].sum()), float(w[un][~Y[un]].sum())
    if direction is not None and t is not None:
        return {"s": int(direction), "t": float(t), "ba_fit": None}
    best = None
    for s in ([direction] if direction is not None else (1, -1)):
        # predict 1 when -s*lx <= -t  ->  threshold on v = -s*lx
        a_, ba = _best_threshold(-s * lx, Y[st], w[st], const_fn=c_fn, const_tn=c_tn)
        if best is None or ba > best["ba_fit"] + 1e-12:
            best = {"s": int(s), "t": float(-a_), "ba_fit": float(ba)}
    return best


def predict_y(D, feat, s, t):
    pred = np.zeros(D["n"], dtype=bool)
    st = D["stable"]
    pred[st] = s * np.log10(D["F"][feat][st]) >= t
    return pred


# ---------------------------------------------------------------------------------------------
# scoring
# ---------------------------------------------------------------------------------------------
def cells(pred, truth):
    """Per-orbit counts TP, FP, FN, TN: array (n, 4). pred, truth: (n,) or (n, R) bool."""
    pred = pred.reshape(len(pred), -1)
    truth = truth.reshape(len(truth), -1)
    return np.stack([(pred & truth).sum(1), (pred & ~truth).sum(1), (~pred & truth).sum(1), (~pred & ~truth).sum(1)],
                    axis=1).astype(float)


def score(c, w=None, mask=None):
    """Totals and balanced accuracy from per-orbit cells c (n, 4), weights w, orbit mask."""
    w = np.ones(len(c)) if w is None else w
    if mask is not None:
        c, w = c[mask], w[mask]
    tot = (w[:, None] * c).sum(0)
    tp, fp, fn, tn = tot
    return {"TP": float(tp), "FP": float(fp), "FN": float(fn), "TN": float(tn), "ba": pl.bal_acc(tp, fp, fn, tn),
            "accuracy": float((tp + tn) / tot.sum()) if tot.sum() > 0 else float("nan"),
            "sensitivity": float(tp / (tp + fn)) if tp + fn > 0 else float("nan"),
            "specificity": float(tn / (tn + fp)) if tn + fp > 0 else float("nan")}


def boot_ba(c, counts, w=None, mask=None):
    """Balanced accuracy in every bootstrap replicate. counts: (B, n) from pl.boot_indices."""
    w = np.ones(len(c)) if w is None else w
    if mask is not None:
        c, w, counts = c[mask], w[mask], counts[:, mask]
    tot = (counts * w[None, :]) @ c
    return pl.ba_from_cells(tot)


def boot_acc(c, counts, w=None, mask=None):
    w = np.ones(len(c)) if w is None else w
    if mask is not None:
        c, w, counts = c[mask], w[mask], counts[:, mask]
    tot = (counts * w[None, :]) @ c
    with np.errstate(invalid="ignore", divide="ignore"):
        return (tot[:, 0] + tot[:, 3]) / tot.sum(1)
