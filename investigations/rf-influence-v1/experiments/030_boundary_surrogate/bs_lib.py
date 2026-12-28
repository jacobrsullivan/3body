"""Library for experiment 030: sparse-anchor surrogates of the stability coefficients.

Everything here is deterministic. Nothing reads a catalogue except through the NPZ table that
s00_build_table.py wrote from rfi.catalog (development tier, liliao_large / roadmap_case2).

Conventions
-----------
* Masses enter only through the scale-free ratios m1/m3, m2/m3 (the catalogue has m3 = 1).
* A "variable set" maps (m1, m2, m3) to two raw variables. They are then mapped affinely to
  [-1, 1]^2 using the bounding box of the mass points handed to `Normaliser` (label-free).
* (a, b): reduced characteristic coefficients. The two stability indices are the roots of
  rho^2 - a rho + (b - 2). Exact decision rule: rfi.labels.margin_two_pairs(a, b) > 0.
* Label: +1 = linearly stable (Labeller A, rung 0), -1 = linearly unstable.
"""
from __future__ import annotations

import pathlib

import numpy as np
from numpy.polynomial import chebyshev as _cheb
from scipy.spatial import cKDTree

ROOT = pathlib.Path(__file__).resolve().parents[2]
RES = ROOT / "results" / "030_boundary_surrogate"

MARGIN_BINS = (0.0, 1e-3, 3e-3, 1e-2, 3.2e-2, 1.0, np.inf)   # |margin| strata, fixed in advance


# ----------------------------------------------------------------------------------------------
# data
# ----------------------------------------------------------------------------------------------
def load_table():
    d = np.load(RES / "dev_table.npz")
    t = {k: d[k] for k in d.files}
    t["stable"] = t["verdict"] == "stable"
    assert set(np.unique(t["verdict"])) <= {"stable", "unstable"}
    t["rho_hi"] = np.maximum(t["rho1_re"], t["rho2_re"])
    t["rho_lo"] = np.minimum(t["rho1_re"], t["rho2_re"])
    return t


# ----------------------------------------------------------------------------------------------
# exact decision rule (vectorised copy of rfi.labels.margin_two_pairs; checked against it in
# s01_map.py)
# ----------------------------------------------------------------------------------------------
def margin_two_pairs(a, b):
    a = np.asarray(a, float)
    b = np.asarray(b, float)
    disc = a * a - 4.0 * (b - 2.0)
    s = np.sqrt(np.abs(disc))
    r1, r2 = (a + s) / 2.0, (a - s) / 2.0
    m = np.minimum(np.minimum(2.0 - np.abs(r1), 2.0 - np.abs(r2)), s)
    return np.where(disc < 0, -s, m)


# ----------------------------------------------------------------------------------------------
# variables
# ----------------------------------------------------------------------------------------------
def _sym(m1, m2, m3):
    M = m1 + m2 + m3
    u1, u2, u3 = m1 / M, m2 / M, m3 / M
    return np.column_stack([u1 * u2 + u2 * u3 + u3 * u1, u1 * u2 * u3])


VARSETS = {
    # mass ratios
    "m": lambda m1, m2, m3: np.column_stack([m1 / m3, m2 / m3]),
    # logarithms of the mass ratios
    "logm": lambda m1, m2, m3: np.column_stack([np.log(m1 / m3), np.log(m2 / m3)]),
    # mass fractions m_i / M
    "frac": lambda m1, m2, m3: np.column_stack([m1 / (m1 + m2 + m3), m2 / (m1 + m2 + m3)]),
    # square roots of the mass ratios
    "sqrtm": lambda m1, m2, m3: np.column_stack([np.sqrt(m1 / m3), np.sqrt(m2 / m3)]),
    # elementary symmetric functions of the mass fractions (Routh's variable and the product)
    "sym": _sym,
}


class Normaliser:
    """Affine map of a variable set to [-1, 1]^2 from the bounding box of given mass points
    (label-free). A variable-set name ending in '_iso' uses ONE scale for both variables (half the
    larger side of the box), so distances keep their meaning in the raw variables."""

    def __init__(self, varset, m1, m2, m3=None):
        self.iso = varset.endswith("_iso")
        self.varset = varset[:-4] if self.iso else varset
        m3 = np.ones_like(m1) if m3 is None else m3
        raw = VARSETS[self.varset](m1, m2, m3)
        self.lo, self.hi = raw.min(0), raw.max(0)
        self.centre = (self.lo + self.hi) / 2.0
        half = (self.hi - self.lo) / 2.0
        self.scale = np.full(2, half.max()) if self.iso else half

    def __call__(self, m1, m2, m3=None):
        m3 = np.ones_like(m1) if m3 is None else m3
        raw = VARSETS[self.varset](m1, m2, m3)
        return (raw - self.centre) / self.scale


# ----------------------------------------------------------------------------------------------
# anchor rules (no label information)
# ----------------------------------------------------------------------------------------------
def fps_order(X, nmax):
    """Greedy farthest-point ordering of the rows of X (Euclidean). The first point is the row
    nearest to the centre of the bounding box; ties are broken by the lowest row index
    (np.argmax / np.argmin). The first n entries are the n-anchor design, so designs are nested."""
    X = np.asarray(X, float)
    c = (X.min(0) + X.max(0)) / 2.0
    first = int(np.argmin(((X - c) ** 2).sum(1)))
    order = [first]
    dmin = ((X - X[first]) ** 2).sum(1)
    for _ in range(1, min(nmax, len(X))):
        nxt = int(np.argmax(dmin))
        order.append(nxt)
        dmin = np.minimum(dmin, ((X - X[nxt]) ** 2).sum(1))
    return np.array(order)


def random_order(N, nmax, seed):
    return np.random.default_rng(seed).permutation(N)[:nmax]


# ----------------------------------------------------------------------------------------------
# function classes
# ----------------------------------------------------------------------------------------------
def poly_exponents(d, kind="total"):
    if kind == "total":
        return [(i, j) for i in range(d + 1) for j in range(d + 1 - i)]
    if kind == "tensor":
        return [(i, j) for i in range(d + 1) for j in range(d + 1)]
    raise ValueError(kind)


def poly_design(X, d, kind="total"):
    """Chebyshev product basis T_i(x) T_j(y); i + j <= d ('total') or i, j <= d ('tensor')."""
    Vx = _cheb.chebvander(X[:, 0], d)
    Vy = _cheb.chebvander(X[:, 1], d)
    ex = poly_exponents(d, kind)
    return np.column_stack([Vx[:, i] * Vy[:, j] for i, j in ex])


def n_terms(d, kind="total"):
    return (d + 1) * (d + 2) // 2 if kind == "total" else (d + 1) ** 2


def lstsq(A, Y, rcond=1e-12):
    """Least squares with columns scaled to unit norm; singular values below rcond dropped."""
    s = np.linalg.norm(A, axis=0)
    s[s == 0] = 1.0
    C, *_ = np.linalg.lstsq(A / s, Y, rcond=rcond)
    return C / (s[:, None] if C.ndim == 2 else s)


class PolyModel:
    """Linear least-squares fit of each target column in a polynomial basis."""

    def __init__(self, d, kind="total"):
        self.d, self.kind = d, kind
        self.size = n_terms(d, kind)

    def fit(self, X, Y):
        self.C = lstsq(poly_design(X, self.d, self.kind), np.asarray(Y, float))
        return self

    def predict(self, X):
        return poly_design(X, self.d, self.kind) @ self.C


class RationalModel:
    """P_d / Q_e per target column, Q = 1 + (terms of degree 1..e), fitted by the
    Sanathanan-Koerner iteration (fixed number of sweeps, deterministic)."""

    def __init__(self, d, e, sweeps=10):
        self.d, self.e, self.sweeps = d, e, sweeps
        self.size = n_terms(d) + n_terms(e) - 1

    def _fit1(self, X, y):
        P = poly_design(X, self.d)
        Q = poly_design(X, self.e)[:, 1:]
        w = np.ones(len(y))
        best = None
        for _ in range(self.sweeps):
            A = np.column_stack([P, -y[:, None] * Q]) * w[:, None]
            c = lstsq(A, y * w)
            cp, cq = c[: P.shape[1]], c[P.shape[1]:]
            den = 1.0 + Q @ cq
            res = np.sqrt(np.mean((P @ cp / den - y) ** 2))
            if best is None or res < best[0]:
                best = (res, cp, cq)
            if np.any(np.abs(den) < 1e-8):
                break
            w = 1.0 / np.abs(den)
        return best[1], best[2]

    def fit(self, X, Y):
        Y = np.asarray(Y, float)
        self.coef = [self._fit1(X, Y[:, k]) for k in range(Y.shape[1])]
        return self

    def predict(self, X):
        P = poly_design(X, self.d)
        Q = poly_design(X, self.e)[:, 1:]
        return np.column_stack([P @ cp / (1.0 + Q @ cq) for cp, cq in self.coef])


class RBFModel:
    """Polyharmonic-spline interpolant through the anchors (scipy RBFInterpolator).
    kernel 'thin_plate_spline' (r^2 log r, linear tail), 'cubic' (r^3, linear tail) or
    'quintic' (r^5, quadratic tail). Number of terms = number of anchors + tail terms."""

    TAIL = {"thin_plate_spline": 1, "cubic": 1, "quintic": 2}

    def __init__(self, kernel="thin_plate_spline"):
        self.kernel = kernel

    def fit(self, X, Y):
        from scipy.interpolate import RBFInterpolator
        self.size = len(X) + n_terms(self.TAIL[self.kernel])
        self.f = RBFInterpolator(X, np.asarray(Y, float), kernel=self.kernel,
                                 degree=self.TAIL[self.kernel], smoothing=0.0)
        return self

    def predict(self, X):
        out = [self.f(X[i:i + 20000]) for i in range(0, len(X), 20000)]
        return np.concatenate(out, 0)


def make_model(spec):
    """spec: ('poly', d) | ('tensor', d) | ('rat', d, e) | ('rbf', kernel)."""
    if spec[0] == "poly":
        return PolyModel(spec[1], "total")
    if spec[0] == "tensor":
        return PolyModel(spec[1], "tensor")
    if spec[0] == "rat":
        return RationalModel(spec[1], spec[2])
    if spec[0] == "rbf":
        return RBFModel(spec[1])
    raise ValueError(spec)


def spec_size(spec, n):
    if spec[0] == "poly":
        return n_terms(spec[1])
    if spec[0] == "tensor":
        return n_terms(spec[1], "tensor")
    if spec[0] == "rat":
        return n_terms(spec[1]) + n_terms(spec[2]) - 1
    return n + n_terms(RBFModel.TAIL[spec[1]])


# ----------------------------------------------------------------------------------------------
# targets and decision rules
# ----------------------------------------------------------------------------------------------
def target_matrix(t, target, idx):
    a, b = t["a"][idx], t["b"][idx]
    if target == "ab":
        return np.column_stack([a, b])
    if target == "g_asinh":      # asinh of p(+2) = b - 2a + 2 and p(-2) = b + 2a + 2
        return np.column_stack([np.arcsinh(b - 2 * a + 2), np.arcsinh(b + 2 * a + 2)])
    if target == "rho":
        return np.column_stack([t["rho_hi"][idx], t["rho_lo"][idx]])
    if target == "margin":
        return t["margin"][idx][:, None]
    if target == "label":
        return np.where(t["stable"][idx], 1.0, -1.0)[:, None]
    raise ValueError(target)


def decide(target, P):
    """Predicted signed margin-like score from fitted target columns; verdict = score > 0.
    Returns (score, a_hat, b_hat) with a_hat, b_hat None when the target is not coefficient-like."""
    if target == "ab":
        a, b = P[:, 0], P[:, 1]
        return margin_two_pairs(a, b), a, b
    if target == "g_asinh":
        gp, gm = np.sinh(P[:, 0]), np.sinh(P[:, 1])
        a, b = (gm - gp) / 4.0, (gp + gm) / 2.0 - 2.0
        return margin_two_pairs(a, b), a, b
    if target == "rho":
        r1, r2 = P[:, 0], P[:, 1]
        a, b = r1 + r2, r1 * r2 + 2.0
        return np.minimum(np.minimum(2 - np.abs(r1), 2 - np.abs(r2)), np.abs(r1 - r2)), a, b
    if target in ("margin", "label"):
        return P[:, 0], None, None
    raise ValueError(target)


# ----------------------------------------------------------------------------------------------
# metrics
# ----------------------------------------------------------------------------------------------
def confusion(y_true, y_pred):
    """Positive class = linearly stable. Returns dict TP, FN, FP, TN, bal_acc, acc."""
    y_true = np.asarray(y_true, bool)
    y_pred = np.asarray(y_pred, bool)
    TP = int((y_true & y_pred).sum())
    FN = int((y_true & ~y_pred).sum())
    FP = int((~y_true & y_pred).sum())
    TN = int((~y_true & ~y_pred).sum())
    tpr = TP / (TP + FN) if TP + FN else float("nan")
    tnr = TN / (TN + FP) if TN + FP else float("nan")
    ba = (tpr + tnr) / 2 if TP + FN and TN + FP else float("nan")
    n = TP + FN + FP + TN
    return {"TP": TP, "FN": FN, "FP": FP, "TN": TN, "tpr": tpr, "tnr": tnr, "bal_acc": ba,
            "acc": (TP + TN) / n if n else float("nan")}


def stratified(y_true, y_pred, margin):
    """Confusion per |margin| stratum (MARGIN_BINS)."""
    out = []
    am = np.abs(margin)
    for lo, hi in zip(MARGIN_BINS[:-1], MARGIN_BINS[1:]):
        k = (am >= lo) & (am < hi)
        c = confusion(y_true[k], y_pred[k])
        c.update({"lo": lo, "hi": hi, "n": int(k.sum())})
        out.append(c)
    return out


class Grid:
    """The catalogue as a set of points on the regular mass grid (step h in both masses), with
    the list of 4-neighbour edges whose two ends are both catalogue points."""

    def __init__(self, m1, m2, h=0.1):
        self.h = h
        self.i1 = np.round(m1 / h).astype(int)
        self.i2 = np.round(m2 / h).astype(int)
        assert np.allclose(self.i1 * h, m1) and np.allclose(self.i2 * h, m2)
        shape = (self.i1.max() + 2, self.i2.max() + 2)
        self.index = np.full(shape, -1)
        self.index[self.i1, self.i2] = np.arange(len(m1))
        e = []
        for d1, d2 in ((1, 0), (0, 1)):
            nb = self.index[self.i1 + d1, self.i2 + d2]
            k = nb >= 0
            e.append(np.column_stack([np.nonzero(k)[0], nb[k]]))
        self.edges = np.concatenate(e)
        self.mid = np.column_stack([(m1[self.edges[:, 0]] + m1[self.edges[:, 1]]) / 2,
                                    (m2[self.edges[:, 0]] + m2[self.edges[:, 1]]) / 2])

    def boundary(self, verdict, mask=None):
        """Mid-points (m1, m2) of the edges whose two ends have different verdicts. With `mask`
        (boolean per catalogue point) only edges with both ends inside the mask are used."""
        v = np.asarray(verdict, bool)
        k = v[self.edges[:, 0]] != v[self.edges[:, 1]]
        if mask is not None:
            k &= mask[self.edges[:, 0]] & mask[self.edges[:, 1]]
        return self.mid[k]


def boundary_error(grid, y_true, y_pred, mask=None):
    """Boundary location error, in mass units (the catalogue grid step is grid.h).

    B_true = mid-points of catalogue grid edges that join a stable and an unstable orbit by the
    labeller; B_pred = the same with the predicted verdicts (anchors keep their predicted, not
    their known, verdict). With a mask, both sets use only edges inside the mask.
      t2p  = distances from each point of B_true to the nearest point of B_pred
      p2t  = distances from each point of B_pred to the nearest point of B_true
    Reported: mean, 95th percentile and maximum of t2p and of p2t, and the symmetric mean
    (mean(t2p) + mean(p2t)) / 2. A perfect prediction gives 0. The resolution is the grid: an
    error below about h / 2 cannot be seen. If B_pred is empty while B_true is not, the t2p
    numbers are infinite (no boundary was predicted)."""
    Bt = grid.boundary(y_true, mask)
    Bp = grid.boundary(y_pred, mask)
    out = {"n_true": int(len(Bt)), "n_pred": int(len(Bp))}
    inf = float("inf")
    if len(Bt) == 0 and len(Bp) == 0:
        out.update({"t2p_mean": float("nan"), "p2t_mean": float("nan"), "sym_mean": float("nan"),
                    "t2p_p95": float("nan"), "p2t_p95": float("nan"),
                    "t2p_max": float("nan"), "p2t_max": float("nan")})
        return out
    if len(Bp) == 0 or len(Bt) == 0:
        out.update({"t2p_mean": inf, "p2t_mean": inf, "sym_mean": inf, "t2p_p95": inf,
                    "p2t_p95": inf, "t2p_max": inf, "p2t_max": inf})
        return out
    t2p = cKDTree(Bp).query(Bt)[0]
    p2t = cKDTree(Bt).query(Bp)[0]
    out.update({"t2p_mean": float(t2p.mean()), "p2t_mean": float(p2t.mean()),
                "sym_mean": float((t2p.mean() + p2t.mean()) / 2),
                "t2p_p95": float(np.quantile(t2p, 0.95)), "p2t_p95": float(np.quantile(p2t, 0.95)),
                "t2p_max": float(t2p.max()), "p2t_max": float(p2t.max())})
    return out


def score(t, grid, pred_stable, test_idx, mask=None):
    """All scores of one prediction. `pred_stable` is over the whole catalogue; class scores use
    test_idx only; the boundary error uses edges inside `mask` (default: the whole catalogue)."""
    y = t["stable"]
    c = confusion(y[test_idx], pred_stable[test_idx])
    c["strata"] = stratified(y[test_idx], pred_stable[test_idx], t["margin"][test_idx])
    c["boundary"] = boundary_error(grid, y, pred_stable, mask)
    c["n_test"] = int(len(test_idx))
    return c


# ----------------------------------------------------------------------------------------------
# self-contained polyharmonic-spline interpolant with leave-one-out errors (numpy only)
# ----------------------------------------------------------------------------------------------
PHS = {"thin_plate_spline": (2, 1), "cubic": (3, 1), "quintic": (5, 2)}   # (power k, tail degree)


def _phs_kernel(r, k):
    if k % 2:                       # odd power: r^k
        return r ** k
    with np.errstate(divide="ignore", invalid="ignore"):   # even power: r^k log r
        return np.where(r > 0, r ** k * np.log(np.where(r > 0, r, 1.0)), 0.0)


def _phs_tail(X, deg):
    return np.column_stack([X[:, 0] ** i * X[:, 1] ** j for i in range(deg + 1) for j in range(deg + 1 - i)])


class PHSModel:
    """s(x) = sum_i w_i phi(|x - x_i|) + p(x), phi(r) = r^2 log r | r^3 | r^5, p a polynomial of
    degree 1 | 1 | 2, with the usual side conditions sum_i w_i q(x_i) = 0 for every polynomial q
    of that degree. Interpolates the anchors exactly. Terms: n + 3 | n + 3 | n + 6 per target.
    `loo()` returns the leave-one-out residual at every anchor (Rippa's formula
    e_i = c_i / (A^-1)_ii on the augmented system), with no further labeller calls."""

    def __init__(self, kernel="quintic"):
        self.kernel = kernel
        self.k, self.deg = PHS[kernel]

    def fit(self, X, Y):
        X = np.asarray(X, float)
        Y = np.asarray(Y, float)
        Y = Y[:, None] if Y.ndim == 1 else Y
        n = len(X)
        r = np.sqrt(((X[:, None, :] - X[None, :, :]) ** 2).sum(-1))
        P = _phs_tail(X, self.deg)
        q = P.shape[1]
        A = np.zeros((n + q, n + q))
        A[:n, :n] = _phs_kernel(r, self.k)
        A[:n, n:] = P
        A[n:, :n] = P.T
        rhs = np.zeros((n + q, Y.shape[1]))
        rhs[:n] = Y
        self.Ainv = np.linalg.inv(A)
        self.coef = np.linalg.solve(A, rhs)
        self.Xa, self.n, self.size = X, n, n + q
        return self

    def loo(self):
        d = np.diag(self.Ainv)[: self.n]
        return self.coef[: self.n] / d[:, None]

    def predict(self, X, chunk=4000):
        X = np.asarray(X, float)
        out = np.empty((len(X), self.coef.shape[1]))
        for i in range(0, len(X), chunk):
            x = X[i:i + chunk]
            r = np.sqrt(((x[:, None, :] - self.Xa[None, :, :]) ** 2).sum(-1))
            out[i:i + chunk] = _phs_kernel(r, self.k) @ self.coef[: self.n] + _phs_tail(x, self.deg) @ self.coef[self.n:]
        return out
