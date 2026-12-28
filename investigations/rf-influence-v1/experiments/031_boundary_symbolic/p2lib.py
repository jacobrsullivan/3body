"""Library for procedure P2 (experiment 031): a short formula in the masses for the linear-stability
boundary of one mass family. Every number that the frozen procedure uses is in FROZEN below.

The functions here never load a catalogue; they take arrays. Loading (and tier enforcement) is the
caller's job, through rfi.catalog.
"""
from __future__ import annotations

import json
import math
import os
import time

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")

import numpy as np
import pandas as pd

# --------------------------------------------------------------------------------------------
# Frozen settings. The grammar, the complexity cap, the search effort and the seed were fixed on
# 24 Dec 2026 before the first search. The loss scales, the selection score and the primary block
# design were changed after the first Lagrange test and the development variants; README.md,
# section "What was changed after looking", lists every change and what had been seen.
# --------------------------------------------------------------------------------------------
FROZEN = dict(
    variables=["x1", "x2", "mu1", "mu2", "mu3", "sigma2", "sigma3"],   # see features()
    binary_operators=["+", "-", "*", "/"],
    unary_operators=["square"],
    maxsize=20,                 # complexity cap: nodes (operators + variables + constants)
    niterations=300,
    populations=16,
    population_size=27,
    ncycles_per_iteration=380,
    precision=64,
    seed=20261224,
    n_search=4000,              # training points given to the search (seeded subsample)
    sat_scales=("q50", "edge"), # one search per scale; candidates of both are pooled. "q50": s = median
                                # of |y| over the training points; "edge": s = median |y| over training
                                # points that have a grid neighbour of opposite sign
    active_min_share=0.001,     # a target is fitted only if each sign has >= max(5, 0.1 % n) points
    active_min_count=5,
    selection="sign",           # validation score of the one-standard-error rule: share of validation
                                # points where sign(f) differs from sign(y)
    se_cells=8,                 # 8 x 8 cells of the unit box for the block standard error
    grid_blocks=8,              # 8 x 8 blocks for the primary split S8
)

# colour of block (i, j) of the 4 x 4 grid, i along m1, j along m2: i XOR g[j], g = (0, 2, 1, 3)
_LATIN_G = (0, 2, 1, 3)


def features(m1, m2, m3) -> pd.DataFrame:
    """The frozen variable set. All are invariant under a common rescaling of the masses."""
    m1, m2, m3 = (np.asarray(x, dtype=float) for x in (m1, m2, m3))
    M = m1 + m2 + m3
    return pd.DataFrame(dict(
        x1=m1 / m3, x2=m2 / m3,
        mu1=m1 / M, mu2=m2 / M, mu3=m3 / M,
        sigma2=(m1 * m2 + m2 * m3 + m3 * m1) / M**2,
        sigma3=m1 * m2 * m3 / M**3,
    ))


def unit_box(m1, m2):
    m1, m2 = np.asarray(m1, float), np.asarray(m2, float)
    u = (m1 - m1.min()) / (m1.max() - m1.min())
    v = (m2 - m2.min()) / (m2.max() - m2.min())
    return u, v


def split(name: str, m1, m2) -> np.ndarray:
    """Block membership: array of 'train' / 'valid' / 'test'. Blocks are defined in the unit box
    of the family's mass points (masses are not sealed in any tier).

    S8   (primary) interleaved 8 x 8 blocks; colour of block (i, j) = (i mod 4) XOR g[j mod 4],
         g = (0, 2, 1, 3); colours 0, 1 train (32 blocks), 2 valid (16), 3 test (16)
    S1   the same with 4 x 4 blocks (8 train, 4 valid, 4 test); used in the development study only
    S2   bands in m2: lowest 40 % train, next 20 % valid, top 40 % test
    S2r  bands in m2: top 40 % train, middle 20 % valid, lowest 40 % test
    S3   bands in m1: lowest 40 % train, next 20 % valid, top 40 % test
    S3r  bands in m1: top 40 % train, middle 20 % valid, lowest 40 % test
    """
    u, v = unit_box(m1, m2)
    out = np.empty(len(u), dtype=object)
    if name in ("S1", "S8"):
        nb = 4 if name == "S1" else FROZEN["grid_blocks"]
        i = np.minimum((u * nb).astype(int), nb - 1)
        j = np.minimum((v * nb).astype(int), nb - 1)
        c = (i % 4) ^ np.array(_LATIN_G)[j % 4]
        out[:] = np.where(c <= 1, "train", np.where(c == 2, "valid", "test"))
        return out
    w = {"S2": v, "S2r": 1 - v, "S3": u, "S3r": 1 - u}[name]
    out[:] = np.where(w < 0.4, "train", np.where(w < 0.6, "valid", "test"))
    return out


def se_cells(m1, m2) -> np.ndarray:
    u, v = unit_box(m1, m2)
    n = FROZEN["se_cells"]
    return np.minimum((u * n).astype(int), n - 1) * n + np.minimum((v * n).astype(int), n - 1)


def targets(a, b) -> pd.DataFrame:
    """Edge functions of the two non-trivial pairs (indices = roots of rho^2 - a rho + b - 2).
    y_D = a^2 - 4 (b - 2); for y_D >= 0: y_hi = 2 - rho_max, y_lo = 2 + rho_min (NaN otherwise).
    The orbit is linearly stable exactly when y_D > 0, y_hi > 0 and y_lo > 0."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    D = a * a - 4.0 * (b - 2.0)
    s = np.sqrt(np.where(D >= 0, D, np.nan))
    return pd.DataFrame(dict(y_D=D, y_hi=2.0 - (a + s) / 2.0, y_lo=2.0 + (a - s) / 2.0))


def edge_points(m1, m2, y, h1: float, h2: float, mask) -> np.ndarray:
    """True for points (inside mask, finite y) that have a grid neighbour (inside mask) of opposite sign."""
    i1 = np.round(np.asarray(m1) / h1).astype(np.int64)
    i2 = np.round(np.asarray(m2) / h2).astype(np.int64)
    y = np.asarray(y, float)
    ok = np.asarray(mask, bool) & np.isfinite(y)
    d = pd.DataFrame(dict(i1=i1[ok], i2=i2[ok], y=y[ok], k=np.flatnonzero(ok)))
    hit = np.zeros(len(y), bool)
    for di, dj in ((1, 0), (0, 1)):
        j = d.merge(d.assign(i1=d.i1 - di, i2=d.i2 - dj), on=["i1", "i2"], suffixes=("", "_n"))
        j = j[j.y * j.y_n < 0]
        hit[j.k.values] = True
        hit[j.k_n.values] = True
    return hit


def sat_scale(m1, m2, y, h1, h2, train_mask, rule: str) -> float:
    y = np.asarray(y, float)
    tr = np.asarray(train_mask, bool) & np.isfinite(y)
    if rule == "edge":
        e = edge_points(m1, m2, y, h1, h2, tr)
        return float(np.median(np.abs(y[e])))
    return float(np.quantile(np.abs(y[tr]), float(rule[1:]) / 100.0))


def is_active(y) -> bool:
    y = np.asarray(y, float)
    y = y[np.isfinite(y)]
    need = max(FROZEN["active_min_count"], FROZEN["active_min_share"] * len(y))
    return bool((y > 0).sum() >= need and (y < 0).sum() >= need)


# --------------------------------------------------------------------------------------------
# Expressions
# --------------------------------------------------------------------------------------------
def evaluate(equation: str, X: pd.DataFrame) -> np.ndarray:
    env = {c: X[c].values for c in X.columns}
    env["square"] = np.square
    with np.errstate(all="ignore"):
        out = eval(equation, {"__builtins__": {}}, env)  # noqa: S307  (strings come from our own search)
    return np.broadcast_to(np.asarray(out, float), (len(X),)).copy()


def n_constants(equation: str) -> int:
    import re
    return len(re.findall(r"(?<![A-Za-z_0-9.])\d+\.?\d*(?:[eE][-+]?\d+)?", re.sub(r"[A-Za-z_]+\d+", "v", equation)))


def loss_values(pred, y, kind: str) -> np.ndarray:
    """Per-point loss. kind 'sat': y is tanh(target / s), pred approximates target / s."""
    with np.errstate(all="ignore"):
        r = (np.tanh(pred) - y) if kind == "sat" else (pred - y)
    r = np.where(np.isfinite(r), r, 2.0 if kind == "sat" else np.inf)
    return r * r


_OBJ = {
    "sat": """
function rfi_objective(tree, dataset::Dataset{T,L}, options)::L where {T,L}
    Main.RFI_EVALS[] += 1
    pred, ok = eval_tree_array(tree, dataset.X, options)
    !ok && return L(Inf)
    return sum(i -> (tanh(pred[i]) - dataset.y[i])^2, eachindex(pred)) / dataset.n
end
""",
    "l2": """
function rfi_objective(tree, dataset::Dataset{T,L}, options)::L where {T,L}
    Main.RFI_EVALS[] += 1
    pred, ok = eval_tree_array(tree, dataset.X, options)
    !ok && return L(Inf)
    return sum(i -> (pred[i] - dataset.y[i])^2, eachindex(pred)) / dataset.n
end
""",
}


def sr_search(X: pd.DataFrame, y: np.ndarray, kind: str, settings: dict | None = None) -> dict:
    """One symbolic-regression search (PySR, serial and deterministic). Returns the Pareto front
    (best expression found at each size) and the number of loss evaluations (every candidate
    expression is evaluated at least once; constant optimisation adds repeated evaluations)."""
    st = dict(FROZEN)
    st.update(settings or {})
    from pysr import PySRRegressor
    from juliacall import Main as jl
    if not jl.seval("isdefined(Main, :RFI_EVALS)"):
        jl.seval("const RFI_EVALS = Ref(0)")
    jl.seval("RFI_EVALS[] = 0")
    model = PySRRegressor(
        niterations=st["niterations"], populations=st["populations"], population_size=st["population_size"],
        ncycles_per_iteration=st["ncycles_per_iteration"], maxsize=st["maxsize"],
        binary_operators=st["binary_operators"], unary_operators=st["unary_operators"],
        precision=st["precision"], parallelism="serial", deterministic=True, random_state=st["seed"],
        loss_function=_OBJ[kind], progress=False, verbosity=0, temp_equation_file=True,
    )
    t0 = time.time()
    model.fit(X.values, np.asarray(y, float), variable_names=list(X.columns))
    eq = model.equations_
    front = [dict(size=int(r.complexity), train_loss_search=float(r.loss), equation=str(r.equation))
             for r in eq.itertuples()]
    return dict(front=front, n_loss_evaluations=int(jl.seval("RFI_EVALS[]")), seconds=time.time() - t0)


def sr_job(item: dict) -> dict:
    """Job wrapper for rfi.jobs.run: item = {id, npz, kind, settings}. The npz holds X (search
    sample), names, y."""
    d = np.load(item["npz"], allow_pickle=True)
    X = pd.DataFrame(d["X"], columns=[str(c) for c in d["names"]])
    res = sr_search(X, d["y"], item["kind"], item.get("settings"))
    res["id"] = item["id"]
    res["kind"] = item["kind"]
    res["n_search_points"] = int(len(X))
    return res


def select_one_se(front, Xv: pd.DataFrame, yv_by_scale, cells, kind: str, rule: str | None = None):
    """Selection rule: the smallest expression whose validation score is within one standard error
    of the best validation score among the candidates (ties in size: the lower score). The
    standard error is that of the best candidate, computed over the means of the validation
    points in each cell of an 8 x 8 grid of the unit box.
    rule 'sign': score = share of validation points where sign(f) differs from sign(y).
    rule 'loss': score = the search loss on the validation block (one loss scale only).
    front: list of dicts with 'equation', 'size' and optionally 'scale_rule';
    yv_by_scale: {scale_rule: validation target as the search saw it}, or one array."""
    rule = rule or FROZEN["selection"]
    rows = []
    for f in front:
        yv = yv_by_scale[f["scale_rule"]] if isinstance(yv_by_scale, dict) else yv_by_scale
        p = evaluate(f["equation"], Xv)
        lv = loss_values(p, yv, kind)
        sv = ((np.where(np.isfinite(p), p, 0.0) > 0) != (np.asarray(yv) > 0)).astype(float)
        r = dict(f)
        for nm, val in (("loss", lv), ("sign", sv)):
            cm = pd.Series(val).groupby(np.asarray(cells)).mean()
            r[f"valid_{nm}"] = float(np.mean(val))
            r[f"valid_{nm}_se"] = float(cm.std(ddof=1) / math.sqrt(len(cm))) if len(cm) > 1 else float("nan")
        rows.append(r)
    t = pd.DataFrame(rows)
    for nm in ("loss", "sign"):
        best = t.loc[t[f"valid_{nm}"].idxmin()]
        se = best[f"valid_{nm}_se"] if np.isfinite(best[f"valid_{nm}_se"]) else 0.0
        ok = t[t[f"valid_{nm}"] <= best[f"valid_{nm}"] + se]
        t[f"chosen_{nm}"] = t.index == ok.sort_values(["size", f"valid_{nm}"]).index[0]
    chosen = t[t[f"chosen_{rule}"]].iloc[0]
    return chosen.to_dict(), t


# --------------------------------------------------------------------------------------------
# Scores
# --------------------------------------------------------------------------------------------
def confusion(y_true, y_pred) -> dict:
    y, p = np.asarray(y_true).astype(bool), np.asarray(y_pred).astype(bool)
    tp, tn = int((y & p).sum()), int((~y & ~p).sum())
    fp, fn = int((~y & p).sum()), int((y & ~p).sum())
    P, N = tp + fn, tn + fp
    ba = 0.5 * (tp / P + tn / N) if P and N else float("nan")
    return dict(tp=tp, tn=tn, fp=fp, fn=fn, n_stable=P, n_unstable=N, balanced_accuracy=ba,
                accuracy=(tp + tn) / max(P + N, 1))


def crossings(m1, m2, F, h1: float, h2: float, mask=None) -> np.ndarray:
    """Zero crossings of F between neighbouring grid points (linear interpolation), as an array of
    (m1 / h1, m2 / h2) positions, i.e. in grid steps. With `mask`, both end points must be inside."""
    i1 = np.round(np.asarray(m1) / h1).astype(np.int64)
    i2 = np.round(np.asarray(m2) / h2).astype(np.int64)
    F = np.asarray(F, float)
    mk = np.ones(len(F), bool) if mask is None else np.asarray(mask, bool)
    d = pd.DataFrame(dict(i1=i1, i2=i2, F=F, mk=mk))
    out = []
    for di, dj in ((1, 0), (0, 1)):
        e = d.assign(i1=d.i1 - di, i2=d.i2 - dj)          # the neighbour, shifted back onto its partner
        j = d.merge(e, on=["i1", "i2"], suffixes=("", "_n"))
        j = j[(j.F * j.F_n < 0) & j.mk & j.mk_n]
        t = j.F / (j.F - j.F_n)
        out.append(np.column_stack([j.i1 + di * t, j.i2 + dj * t]))
    return np.vstack(out) if out else np.zeros((0, 2))


def boundary_error(true_all, true_test, pred_all, pred_test) -> dict:
    """Distances in grid steps. forward: from each true crossing in the test block to the nearest
    predicted crossing anywhere. reverse: from each predicted crossing in the test block to the
    nearest true crossing anywhere."""
    from scipy.spatial import cKDTree
    out = dict(n_true_test=int(len(true_test)), n_pred_test=int(len(pred_test)))
    for name, src, dst in (("fwd", true_test, pred_all), ("rev", pred_test, true_all)):
        if len(src) == 0:
            out.update({f"{name}_median": float("nan"), f"{name}_p95": float("nan"), f"{name}_max": float("nan")})
        elif len(dst) == 0:
            out.update({f"{name}_median": float("inf"), f"{name}_p95": float("inf"), f"{name}_max": float("inf")})
        else:
            dd, _ = cKDTree(dst).query(src)
            out.update({f"{name}_median": float(np.median(dd)), f"{name}_p95": float(np.percentile(dd, 95)),
                        f"{name}_max": float(dd.max())})
    return out


def score_decision(m1, m2, F_true, F_pred, block, h1, h2, which="test") -> dict:
    """Verdict and boundary scores of a decision function F_pred (> 0 means linearly stable)
    against the true margin F_true, on one block."""
    sel = np.asarray(block) == which
    res = confusion(np.asarray(F_true)[sel] > 0, np.asarray(F_pred)[sel] > 0)
    Fp = np.where(np.isfinite(F_pred), F_pred, -1.0)
    res.update(boundary_error(crossings(m1, m2, F_true, h1, h2), crossings(m1, m2, F_true, h1, h2, sel),
                              crossings(m1, m2, Fp, h1, h2), crossings(m1, m2, Fp, h1, h2, sel)))
    return res


def dump(obj, path):
    with open(path, "w") as fh:
        json.dump(obj, fh, indent=1, default=float)
