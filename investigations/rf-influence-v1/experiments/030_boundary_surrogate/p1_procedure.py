"""PROCEDURE P1 (recommended, frozen): sparse-anchor spline surrogate of the reduced
characteristic coefficients (a, b) over the mass plane of ONE continuation family.

Self-contained: numpy only. No free parameter: every number below is part of the definition.

Input   masses (N, 3) of the family's orbits (distinct mass points), and a labeller that returns
        the reduced characteristic coefficients (a, b) of an orbit (rfi.labels: runs[-1].coeffs,
        two non-trivial multiplier pairs, planar perturbations).
Output  for every orbit: a_hat, b_hat, margin_hat = exact margin formula applied to
        (a_hat, b_hat), verdict "linearly stable" iff margin_hat > 0.

Definition
 1. Variables. u = ln(m1 / m3), v = ln(m2 / m3). x = ((u, v) - c) / s with c the centre of the
    bounding box of the family's (u, v) points and s half its LONGER side (one scale for both
    variables). (The fitted function does not depend on c or s; they only condition the algebra.)
 2. Anchors, chosen from the masses alone. Sort the orbits by (m1, m2, m3) ascending. Farthest-
    point ordering in x: the first anchor is the orbit nearest to x = (0, 0); each next anchor is
    the orbit whose distance to the nearest anchor so far is largest; ties go to the earlier
    orbit in the sorted order. For this step only, x is rounded to 9 decimals and distances are
    compared as dx*dx + dy*dy in IEEE double precision, so that rounding in the logarithms
    cannot change the ordering. The anchor set of size n is the first n orbits of this ordering
    (so the sets are nested). N_ANCHORS = 1000. Declared secondary sizes (the same ordering cut
    short): 30, 100, 300.
    An anchor is USABLE when the labeller returns finite (a, b), its closure error is at most
    1e-6, and (when the labeller ran twice, as rfi.labels does) its last two runs agree to
    1e-7 (1 + |value|) in both a and b. An unusable orbit is skipped and the ordering continues
    until n usable anchors are found; skipped orbits are reported.
 3. Target. The two numbers (a, b) at each anchor, untransformed.
 4. Function class. For each of a and b the quintic polyharmonic spline
        s(x) = sum_{i=1..n} w_i |x - x_i|^5 + sum_{p+q<=2} c_pq x1^p x2^q
    that interpolates the anchors, with the six side conditions sum_i w_i x_i1^p x_i2^q = 0
    (p + q <= 2). Size: n + 6 terms per coefficient, 2 (n + 6) fitted numbers in all.
 5. Decision. disc = a^2 - 4 (b - 2). If disc < 0: margin = -sqrt(-disc). Otherwise
    rho_1,2 = (a +- sqrt(disc)) / 2 and margin = min(2 - |rho_1|, 2 - |rho_2|, sqrt(disc)).
    Verdict: linearly stable iff margin > 0 (identical to rfi.labels.margin_two_pairs).
 6. Scoring. Anchors are training data. Scores are computed on the non-anchor orbits only.
 7. Diagnostics reported with the prediction, not used by it: leave-one-out residuals of (a, b)
    at the anchors (Rippa's formula) and the number of anchors whose leave-one-out verdict
    differs from their own.

P1C (optional compact variant, NOT the recommendation): same variables, same anchors, same target
and decision; function class = polynomial of total degree 12 in x (91 terms per coefficient,
Chebyshev product basis, least squares). See README for where it works and where it does not.
"""
from __future__ import annotations

import json
import pathlib

import numpy as np

N_ANCHORS = 1000
SECONDARY_SIZES = (30, 100, 300)
KERNEL_POWER = 5
TAIL_DEGREE = 2
CLOSURE_MAX = 1e-6
ORDER_DECIMALS = 9        # x is rounded to this many decimals for the anchor ordering only
AGREE_REL = 1e-7          # two labeller runs must agree to AGREE_REL * (1 + |value|)
P1C_DEGREE = 12


# ---- step 1: variables -------------------------------------------------------------------------
def variables(masses, frame=None):
    """Returns x (N, 2) and the frame (centre, scale). Pass the frame of the family to map
    further points consistently."""
    m = np.asarray(masses, float)
    uv = np.column_stack([np.log(m[:, 0] / m[:, 2]), np.log(m[:, 1] / m[:, 2])])
    if frame is None:
        lo, hi = uv.min(0), uv.max(0)
        frame = ((lo + hi) / 2.0, float(((hi - lo) / 2.0).max()))
    return (uv - frame[0]) / frame[1], frame


# ---- step 2: anchors ---------------------------------------------------------------------------
def anchor_order(masses, nmax=N_ANCHORS):
    """Indices (into the given rows) of the farthest-point ordering, first nmax entries."""
    m = np.asarray(masses, float)
    srt = np.lexsort((m[:, 2], m[:, 1], m[:, 0]))          # by m1, then m2, then m3
    ms = m[srt]
    if len(ms) > 1 and np.any(np.all(np.diff(ms, axis=0) == 0, axis=1)):
        raise ValueError("P1 needs distinct mass points")
    x = np.round(variables(ms)[0], ORDER_DECIMALS)       # rounding makes ties reproducible
    first = int(np.argmin((x ** 2).sum(1)))
    order = [first]
    dmin = ((x - x[first]) ** 2).sum(1)
    for _ in range(1, min(nmax, len(x))):
        nxt = int(np.argmax(dmin))
        order.append(nxt)
        dmin = np.minimum(dmin, ((x - x[nxt]) ** 2).sum(1))
    return srt[np.array(order)]


# ---- step 4: quintic polyharmonic spline -------------------------------------------------------
def _tail(x):
    return np.column_stack([x[:, 0] ** p * x[:, 1] ** q
                            for p in range(TAIL_DEGREE + 1) for q in range(TAIL_DEGREE + 1 - p)])


def _dist(x, y):
    return np.sqrt(((x[:, None, :] - y[None, :, :]) ** 2).sum(-1))


def fit(masses_family, anchor_idx, a, b):
    """Fit P1. masses_family: (N, 3) of the whole family (fixes the frame); anchor_idx: rows used
    as anchors; a, b: coefficients at those anchors. Returns the model (a dict of arrays)."""
    x_all, frame = variables(masses_family)
    xa = x_all[np.asarray(anchor_idx)]
    n = len(xa)
    P = _tail(xa)
    q = P.shape[1]
    A = np.zeros((n + q, n + q))
    A[:n, :n] = _dist(xa, xa) ** KERNEL_POWER
    A[:n, n:] = P
    A[n:, :n] = P.T
    rhs = np.zeros((n + q, 2))
    rhs[:n, 0], rhs[:n, 1] = a, b
    coef = np.linalg.solve(A, rhs)
    loo = coef[:n] / np.diag(np.linalg.inv(A))[:n, None]       # leave-one-out residuals (a, b)
    return {"centre": frame[0], "scale": frame[1], "xa": xa, "w": coef[:n], "c": coef[n:],
            "loo": loo, "anchor_ab": np.column_stack([a, b]).astype(float)}


def predict_ab(model, masses, chunk=4000):
    x, _ = variables(masses, (model["centre"], model["scale"]))
    out = np.empty((len(x), 2))
    for i in range(0, len(x), chunk):
        xx = x[i:i + chunk]
        out[i:i + chunk] = _dist(xx, model["xa"]) ** KERNEL_POWER @ model["w"] + _tail(xx) @ model["c"]
    return out[:, 0], out[:, 1]


# ---- step 5: decision --------------------------------------------------------------------------
def margin(a, b):
    a = np.asarray(a, float)
    b = np.asarray(b, float)
    disc = a * a - 4.0 * (b - 2.0)
    s = np.sqrt(np.abs(disc))
    r1, r2 = (a + s) / 2.0, (a - s) / 2.0
    return np.where(disc < 0, -s, np.minimum(np.minimum(2.0 - np.abs(r1), 2.0 - np.abs(r2)), s))


def predict(model, masses):
    a, b = predict_ab(model, masses)
    mg = margin(a, b)
    return {"a_hat": a, "b_hat": b, "margin_hat": mg, "stable": mg > 0}


def diagnostics(model):
    ab = model["anchor_ab"]
    loo_pred = ab - model["loo"]
    m_true, m_loo = margin(ab[:, 0], ab[:, 1]), margin(loo_pred[:, 0], loo_pred[:, 1])
    return {"n_anchors": int(len(ab)),
            "loo_rms_a": float(np.sqrt(np.mean(model["loo"][:, 0] ** 2))),
            "loo_rms_b": float(np.sqrt(np.mean(model["loo"][:, 1] ** 2))),
            "loo_median_abs_margin_error": float(np.median(np.abs(m_loo - m_true))),
            "loo_verdict_mismatches": int(((m_loo > 0) != (m_true > 0)).sum()),
            "anchors_stable": int((m_true > 0).sum())}


# ---- the whole procedure -----------------------------------------------------------------------
def usable(rec):
    """rec: None, or a dict with 'coeffs' = (a, b) of the labeller's last run, optionally
    'coeffs_prev' = (a, b) of the run before it, and 'closure'."""
    if rec is None or rec.get("coeffs") is None or len(rec["coeffs"]) != 2:
        return False
    a, b = map(float, rec["coeffs"])
    if not (np.isfinite(a) and np.isfinite(b)):
        return False
    if rec.get("closure") is not None and not float(rec["closure"]) <= CLOSURE_MAX:
        return False
    prev = rec.get("coeffs_prev")
    if prev is not None:
        if abs(a - float(prev[0])) > AGREE_REL * (1 + abs(a)) or abs(b - float(prev[1])) > AGREE_REL * (1 + abs(b)):
            return False
    return True


def from_rfi_label(out):
    """Adapter: the dict written by rfi.labels.label_record -> the record `usable` expects."""
    if out is None or out.get("verdict") == "error" or not out.get("runs"):
        return None
    runs = out["runs"]
    return {"coeffs": runs[-1]["coeffs"], "closure": runs[-1]["closure"],
            "coeffs_prev": runs[-2]["coeffs"] if len(runs) > 1 else None}


def run(masses, labeller, n=N_ANCHORS):
    """masses: (N, 3). labeller(i) -> record for row i (see `usable`); it is called only for the
    orbits of the anchor ordering, in order, until n usable anchors are found.
    Returns predictions for all rows, the anchor rows, skipped rows, and the diagnostics."""
    masses = np.asarray(masses, float)
    order = anchor_order(masses, nmax=len(masses))
    idx, A, B, skipped = [], [], [], []
    for i in order:
        rec = labeller(int(i))
        if not usable(rec):
            skipped.append(int(i))
            continue
        idx.append(int(i))
        A.append(float(rec["coeffs"][0]))
        B.append(float(rec["coeffs"][1]))
        if len(idx) == n:
            break
    model = fit(masses, idx, np.array(A), np.array(B))
    out = predict(model, masses)
    is_anchor = np.zeros(len(masses), bool)
    is_anchor[idx] = True
    out.update({"anchors": np.array(idx), "is_anchor": is_anchor, "skipped": skipped,
                "diagnostics": diagnostics(model), "model": model})
    return out


# ---- optional compact variant P1C ---------------------------------------------------------------
def p1c_fit_predict(masses_family, anchor_idx, a, b, masses):
    from numpy.polynomial import chebyshev as C
    x_all, frame = variables(masses_family)
    ex = [(i, j) for i in range(P1C_DEGREE + 1) for j in range(P1C_DEGREE + 1 - i)]

    def design(x):
        vx, vy = C.chebvander(x[:, 0], P1C_DEGREE), C.chebvander(x[:, 1], P1C_DEGREE)
        return np.column_stack([vx[:, i] * vy[:, j] for i, j in ex])
    D = design(x_all[np.asarray(anchor_idx)])
    sc = np.linalg.norm(D, axis=0)
    coef = np.linalg.lstsq(D / sc, np.column_stack([a, b]), rcond=1e-12)[0] / sc[:, None]
    P = design(variables(masses, frame)[0]) @ coef
    mg = margin(P[:, 0], P[:, 1])
    return {"a_hat": P[:, 0], "b_hat": P[:, 1], "margin_hat": mg, "stable": mg > 0, "terms": len(ex)}


DEFINITION = {
    "name": "P1",
    "status": "recommended by experiment 030; frozen only when the coordinator records its checksum",
    "applies_to": "one continuation family of planar periodic orbits with two non-trivial multiplier pairs, indexed by distinct mass points",
    "variables": {"u": "ln(m1/m3)", "v": "ln(m2/m3)",
                  "frame": "centre = centre of bounding box of the family's (u, v); scale = half the longer side; x = ((u, v) - centre) / scale"},
    "anchor_rule": {"type": "farthest-point ordering in x over the family's mass points",
                    "sort_before": "(m1, m2, m3) ascending", "first": "point nearest x = (0, 0)",
                    "ties": "earlier row in sorted order",
                    "rounding": "x rounded to 9 decimals for the ordering only", "uses_labels": False,
                    "n": N_ANCHORS, "secondary_sizes_nested": list(SECONDARY_SIZES),
                    "usable_anchor": f"finite (a, b); closure <= {CLOSURE_MAX}; last two labeller runs agree to {AGREE_REL} (1 + |value|); otherwise skip and continue the ordering"},
    "target": "reduced characteristic coefficients (a, b) at the anchors, untransformed",
    "function_class": {"type": "polyharmonic spline interpolant", "kernel": "r^5",
                       "tail": "polynomial of total degree 2 (6 terms) with matching side conditions",
                       "terms_per_coefficient": "n + 6", "fitted_numbers": "2 (n + 6)", "smoothing": 0},
    "decision_rule": "margin = rfi.labels.margin_two_pairs(a_hat, b_hat); linearly stable iff margin > 0",
    "scored_on": "non-anchor orbits only",
    "diagnostics": "leave-one-out residuals at anchors (reported, not used)",
    "code": "experiments/030_boundary_surrogate/p1_procedure.py",
    "optional_compact_variant_P1C": {"function_class": f"polynomial of total degree {P1C_DEGREE} in x, least squares",
                                     "terms_per_coefficient": (P1C_DEGREE + 1) * (P1C_DEGREE + 2) // 2,
                                     "status": "secondary, not recommended as primary"},
}

if __name__ == "__main__":
    out = pathlib.Path(__file__).with_name("p1_definition.json")
    out.write_text(json.dumps(DEFINITION, indent=1))
    print("wrote", out)
