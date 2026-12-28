"""Campaign 2, phase 0, experiment 004: an explicit symbolic search, scored by leaving whole family
groups out. Library used by search.py, null.py, report_tables.py and figures.py.

DEVELOPMENT work on the development table of campaign 2 (every orbit was measured in campaign 1).
Nothing computed here is a test result.

The search space (every formula predicts log10 P; x_i = log10 of input i; "free number" = a real
number fitted by least squares on the training groups):

  C0    c                                                    1 free number   (one best radius)
  L1f   c + s x_i,                s in S8                    1 free number
  L2ff  c + s1 x_i + s2 x_j,      s1, s2 in S8, i < j        1 free number   (added after the first run)
  L1    c + a x_i                                            2 free numbers
  L2f   c + a x_i + s x_j,        s in S8                    2 free numbers
  L2    c + a x_i + b x_j                                    3 free numbers
  L3    c + a x_i + b x_j + s x_k, s in S4                   3 free numbers
  M2    op(c1 + s1 x_i, c2 + s2 x_j),  s1, s2 in S6, i < j   2 free numbers   op = min or max
  M2c   op(c1 + s1 x_i, c2),           s1 in S6              2 free numbers
  M3    op(c1 + a x_i, c2 + s2 x_j),   a on AGRID, s2 in S6  3 free numbers
  M3c   op(c1 + a x_i, c2),            a on AGRID            3 free numbers

In min / max formulas the offset d = c2 - c1 is taken from a grid of NQ quantile points of
(first term - second term) over all orbits (inputs only, no outcome), which includes both pure
terms, and the exponent a from AGRID; c1 is then the weighted mean residual. Where the training
groups leave the offset or the exponent undetermined (several grid points with the same training
loss within 1e-9), the first grid point in the order (a ascending, d ascending) is taken. Loss: mean square of
log10(rho_50 / P), every training group weighing the same.
"""
import itertools
import os

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
V2 = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(V2, "results", "004_symbolic_search")

S8 = [-2.0, -1.0, -0.5, -1.0 / 3.0, 1.0 / 3.0, 0.5, 1.0, 2.0]
S4 = [-1.0, -0.5, 0.5, 1.0]
S6 = [-2.0, -1.0, -0.5, 0.5, 1.0, 2.0]
AGRID = [-3.0, -2.0, -1.5, -1.0, -0.75, -0.5, -0.25, 0.25, 0.5, 0.75, 1.0, 1.5, 2.0, 3.0]
NQ = 31
TIE = 1e-9  # candidates of a min / max fit whose training loss is within TIE of the smallest count as tied; the first in grid order is taken

# name: (how it is formed from columns of dev_orbits.csv / orbit_features.csv, words)
FEATURES = {
    # stored ingredients of the rule of campaign 1 (round-4 library)
    "E_perp": "E_perp (stored): excursion per unit rho",
    "rho_geo": "rho_geo (stored): base radius of form R",
    "rho_res": "rho_res (stored): base radius of form V",
    "rho_S2": "rho_S2 (stored): closed form of rounds 1 and 2",
    "kappa_hat": "kappa_exact / action_unit: mode action per unit rho^2, in units of T|E|",
    "N3c": "1 / sqrt(h3_max * kappa_exact): the cubic-term radius of round 3, formed from stored columns",
    # linear stability and lowest-order normal form (stored)
    "angle_min": "angle_min (stored): smaller of min(omega, 1 - omega) over the two stability angles",
    "angle_max": "larger of min(omega, 1 - omega) over the two stability angles",
    "angle_distance_min": "angle_distance_min (stored): smallest distance of an angle from 0, 1/2, 1",
    "delta4": "delta4 (stored): distance to the nearest resonance line of order at most 4",
    "S1_resdist": "S1_resdist (stored): order-weighted distance to resonance lines, round 1",
    "S2_twist_reach": "S2_twist_reach (stored): scale-free action at which a resonance of order <= 4 is reached",
    "S3_nf_radius": "S3_nf_radius (stored): scale-free action at which the normalising transformation fails",
    "S5_twist_cond": "S5_twist_cond (stored): ratio of the eigenvalues of the twist matrix",
    "abs_det_tau_hat": "|det_tau_hat| (stored): size of the determinant of the scale-free twist matrix",
    "margin": "margin (stored): linear-stability margin",
    # masses and time
    "light_over_heavy": "smallest mass / largest mass",
    "mid_over_heavy": "middle mass / largest mass",
    "companions_over_heavy": "(total mass - largest mass) / largest mass",
    "Tstar": "Tstar (stored): T |E|^1.5 / M^2.5, the period in units of the natural time",
    # geometry of the orbit over one period (orbit_features.py)
    "dmin_over_ell": "smallest mutual distance over the period / ell",
    "dmin_over_meanmax": "smallest mutual distance / time mean of the largest mutual distance",
    "inertia_ratio": "largest / smallest value over the period of sum m |q|^2 (eccentricity-like)",
    "closepair_ratio": "largest / smallest separation of the pair that makes the closest approach",
    "widepair_ratio": "largest / smallest value over the period of the largest mutual distance",
    "u_frac_tightest": "time mean of the share of the potential energy held by the tightest pair",
    "hill_light_min": "min over the period of (separation of the two lightest bodies / their Hill scale about the third)",
    "hill_any_min": "min over the period and the three pairs of (pair separation / Hill scale of the pair about the third body)",
    "kinetic_ratio": "largest / smallest kinetic energy over the period",
}
FNAMES = list(FEATURES)
# Inputs that campaign 1 showed to be quantities of the RECORD, not of the orbit: h2_max and h3_max
# depend on the starting phase of the stored state and on the numbering of the bodies
# (rf-influence-v1/results/117_validity_cap/cap_study.md, section 3; logbook entry 17).
RECORD_INPUTS = ["N3c", "S3_nf_radius"]


def set_inputs(which):
    """'all': the 29 inputs. 'orbit': without the two inputs of the record."""
    global FNAMES, P
    FNAMES = [n for n in FEATURES if which == "all" or n not in RECORD_INPUTS]
    P = len(FNAMES)


def parse_args(argv):
    """<grouping> then any of: orbit_inputs, orbit_weights. Returns (grouping, tag)."""
    global UNIT_WEIGHT
    grouping = argv[0] if argv else "family_group"
    tag = grouping
    if "orbit_inputs" in argv:
        set_inputs("orbit")
        tag += "_orbit_inputs"
    if "orbit_weights" in argv:
        UNIT_WEIGHT = "orbits"
        tag += "_orbit_weights"
    return grouping, tag
CLASSES = {
    "rule": ["E_perp", "rho_geo", "rho_res", "rho_S2", "kappa_hat", "N3c"],
    "normal_form": ["S2_twist_reach", "S3_nf_radius", "S5_twist_cond", "abs_det_tau_hat"],  # twist matrix; S3 also h2, h3
    "linear": ["angle_min", "angle_max", "angle_distance_min", "delta4", "S1_resdist", "margin"],
    "mass_time": ["light_over_heavy", "mid_over_heavy", "companions_over_heavy", "Tstar"],
    "geometry": ["dmin_over_ell", "dmin_over_meanmax", "inertia_ratio", "closepair_ratio", "widepair_ratio",
                 "u_frac_tightest", "hill_light_min", "hill_any_min", "kinetic_ratio"],
}
P = len(FNAMES)


# ------------------------------------------------------------------------------------------------
# data
# ------------------------------------------------------------------------------------------------
def load(grouping="family_group"):
    d = pd.read_csv(os.path.join(V2, "data", "dev_table", "dev_orbits.csv"), low_memory=False)
    f = pd.read_csv(os.path.join(OUT, "orbit_features.csv"))
    d = d.merge(f, on="uid", how="left")
    keep = (d.role.isin(["in_scope", "hierarchical_in_scope"]) & (d.n_periods == 2000) & (d.rho50_code == 0)
            & d.P_R.notna())
    d = d[keep].copy()
    d["kappa_hat"] = d.kappa_exact / d.action_unit
    d["N3c"] = 1.0 / np.sqrt(d.h3_max * d.kappa_exact)
    o1 = np.minimum(d.omega_1, 1 - d.omega_1)
    o2 = np.minimum(d.omega_2, 1 - d.omega_2)
    d["angle_max"] = np.maximum(o1, o2)
    d["abs_det_tau_hat"] = d.det_tau_hat.abs()
    d["light_over_heavy"] = d.light_share / d.heavy_share
    d["mid_over_heavy"] = d.mid_share / d.heavy_share
    d["companions_over_heavy"] = (1 - d.heavy_share) / d.heavy_share
    X = d[FNAMES].to_numpy(float)
    if not (np.isfinite(X).all() and (X > 0).all()):
        bad = [n for n, c in zip(FNAMES, X.T) if not (np.isfinite(c).all() and (c > 0).all())]
        raise SystemExit("inputs not positive and finite: %s" % bad)
    d["y"] = np.log10(d.rho50)
    d = d.sort_values([grouping, "family_group", "uid"]).reset_index(drop=True)
    X = np.log10(d[FNAMES].to_numpy(float))
    units = sorted(d[grouping].unique())
    unit = d[grouping].map({u: i for i, u in enumerate(units)}).to_numpy()
    return d, X, d.y.to_numpy(), unit, units


def shuffled_y(d, y, rng, how="within"):
    """rho_50 shuffled among the orbits of each family group (how='within') or among all orbits."""
    ys = y.copy()
    if how == "within":
        for g, idx in d.groupby("family_group").indices.items():
            ys[idx] = y[rng.permutation(idx)]
    else:
        ys = y[rng.permutation(len(y))]
    return ys


# ------------------------------------------------------------------------------------------------
# formulas
# ------------------------------------------------------------------------------------------------
def formula_table():
    """One row per formula: fam, i, j, k, s1, s2, op (op: 0 none, 1 min, 2 max). -1 = not used."""
    rows = []
    rows.append(("C0", -1, -1, -1, 0.0, 0.0, 0))
    for i in range(P):
        for s in S8:
            rows.append(("L1f", i, -1, -1, s, 0.0, 0))
    for i, j in itertools.combinations(range(P), 2):
        for s1 in S8:
            for s2 in S8:
                rows.append(("L2ff", i, j, -1, s1, s2, 0))
    for i in range(P):
        rows.append(("L1", i, -1, -1, 0.0, 0.0, 0))
    for i in range(P):
        for j in range(P):
            if i != j:
                for s in S8:
                    rows.append(("L2f", i, j, -1, 0.0, s, 0))
    for i, j in itertools.combinations(range(P), 2):
        rows.append(("L2", i, j, -1, 0.0, 0.0, 0))
    for i, j in itertools.combinations(range(P), 2):
        for k in range(P):
            if k not in (i, j):
                for s in S4:
                    rows.append(("L3", i, j, k, 0.0, s, 0))
    for op in (1, 2):
        for i, j in itertools.combinations(range(P), 2):
            for s1 in S6:
                for s2 in S6:
                    rows.append(("M2", i, j, -1, s1, s2, op))
        for i in range(P):
            for s1 in S6:
                rows.append(("M2c", i, -1, -1, s1, 0.0, op))
        for i in range(P):
            for j in range(P):
                if i != j:
                    for s2 in S6:
                        rows.append(("M3", i, j, -1, 0.0, s2, op))
        for i in range(P):
            rows.append(("M3c", i, -1, -1, 0.0, 0.0, op))
    return pd.DataFrame(rows, columns=["fam", "i", "j", "k", "s1", "s2", "op"])


def uses_only(F, names):
    """True for the formulas whose inputs all lie in `names`."""
    ok = np.array([n in names for n in FNAMES] + [True])  # index -1 (unused) -> True
    return ok[F.i.to_numpy()] & ok[F.j.to_numpy()] & ok[F.k.to_numpy()]


NFREE = {"C0": 1, "L1f": 1, "L2ff": 1, "L1": 2, "L2f": 2, "L2": 3, "L3": 3, "M2": 2, "M2c": 2, "M3": 3, "M3c": 3}


def fmt_s(s):
    for v, t in ((1 / 3, "1/3"), (-1 / 3, "-1/3"), (0.5, "1/2"), (-0.5, "-1/2")):
        if abs(s - v) < 1e-12:
            return t
    return "%g" % s


def text(row):
    """The formula in words; A, B, a, b are the free numbers."""
    n = lambda q: FNAMES[int(q)]
    fam = row["fam"]
    if fam == "C0":
        return "P = A"
    if fam == "L1f":
        return "P = A * %s^(%s)" % (n(row["i"]), fmt_s(row["s1"]))
    if fam == "L2ff":
        return "P = A * %s^(%s) * %s^(%s)" % (n(row["i"]), fmt_s(row["s1"]), n(row["j"]), fmt_s(row["s2"]))
    if fam == "L1":
        return "P = A * %s^a" % n(row["i"])
    if fam == "L2f":
        return "P = A * %s^a * %s^(%s)" % (n(row["i"]), n(row["j"]), fmt_s(row["s2"]))
    if fam == "L2":
        return "P = A * %s^a * %s^b" % (n(row["i"]), n(row["j"]))
    if fam == "L3":
        return "P = A * %s^a * %s^b * %s^(%s)" % (n(row["i"]), n(row["j"]), n(row["k"]), fmt_s(row["s2"]))
    op = "min" if row["op"] == 1 else "max"
    if fam == "M2":
        return "P = %s(A * %s^(%s), B * %s^(%s))" % (op, n(row["i"]), fmt_s(row["s1"]), n(row["j"]), fmt_s(row["s2"]))
    if fam == "M2c":
        return "P = %s(A * %s^(%s), B)" % (op, n(row["i"]), fmt_s(row["s1"]))
    if fam == "M3":
        return "P = %s(A * %s^a, B * %s^(%s))" % (op, n(row["i"]), n(row["j"]), fmt_s(row["s2"]))
    if fam == "M3c":
        return "P = %s(A * %s^a, B)" % (op, n(row["i"]))
    raise ValueError(fam)


# ------------------------------------------------------------------------------------------------
# training sets: all units; each unit left out; each pair of units left out
# ------------------------------------------------------------------------------------------------
UNIT_WEIGHT = "equal"  # "equal": every training unit weighs the same; "orbits": every training orbit


def training_sets(U, counts=None):
    sets = [((), tuple(range(U)))]
    for g in range(U):
        sets.append(((g,), tuple(u for u in range(U) if u != g)))
    for g, h in itertools.combinations(range(U), 2):
        sets.append(((g, h), tuple(u for u in range(U) if u not in (g, h))))
    W = np.zeros((len(sets), U))
    for t, (_, tr) in enumerate(sets):
        w = np.ones(len(tr)) if UNIT_WEIGHT == "equal" else np.asarray(counts, float)[list(tr)]
        W[t, list(tr)] = w / w.sum()
    return sets, W


# ------------------------------------------------------------------------------------------------
# batched scoring
# ------------------------------------------------------------------------------------------------
def _score_linear(F, X, y, unit, U, sets, W):
    """Linear formulas through the second moments of every unit."""
    n = len(y)
    mu = X.mean(0)
    Z = np.column_stack([np.ones(n), X - mu, y - y.mean()])
    yc = P + 1
    Gu = np.stack([Z[unit == g].T @ Z[unit == g] / (unit == g).sum() for g in range(U)])
    Gt = np.einsum("tu,uab->tab", W, Gu)
    nF = len(F)
    ins = np.full(nF, np.nan)
    lgo = np.full((nF, U), np.nan)
    inner = np.zeros((nF, U))
    fam = F.fam.to_numpy()
    for name, r in (("C0", 1), ("L1f", 1), ("L2ff", 1), ("L1", 2), ("L2f", 2), ("L2", 3), ("L3", 3)):
        idx = np.where(fam == name)[0]
        if len(idx) == 0:
            continue
        sub = F.iloc[idx]
        R = np.zeros((len(idx), r), int)
        fixed = np.zeros(len(idx), int)  # column of the fixed-exponent input (0 with s = 0: none)
        s = np.zeros(len(idx))
        fixed2 = np.zeros(len(idx), int)
        sb = np.zeros(len(idx))
        if name == "L1f":
            fixed, s = sub.i.to_numpy() + 1, sub.s1.to_numpy()
        elif name == "L2ff":
            fixed, s = sub.i.to_numpy() + 1, sub.s1.to_numpy()
            fixed2, sb = sub.j.to_numpy() + 1, sub.s2.to_numpy()
        elif name == "L1":
            R[:, 1] = sub.i.to_numpy() + 1
        elif name == "L2f":
            R[:, 1] = sub.i.to_numpy() + 1
            fixed, s = sub.j.to_numpy() + 1, sub.s2.to_numpy()
        elif name == "L2":
            R[:, 1], R[:, 2] = sub.i.to_numpy() + 1, sub.j.to_numpy() + 1
        elif name == "L3":
            R[:, 1], R[:, 2] = sub.i.to_numpy() + 1, sub.j.to_numpy() + 1
            fixed, s = sub.k.to_numpy() + 1, sub.s2.to_numpy()
        cols = np.column_stack([R, fixed, fixed2, np.full(len(idx), yc)])

        def solve(G):
            A = G[R[:, :, None], R[:, None, :]]
            b = G[R, yc] - s[:, None] * G[R, fixed[:, None]] - sb[:, None] * G[R, fixed2[:, None]]
            th = np.einsum("fij,fj->fi", np.linalg.pinv(A, rcond=1e-10, hermitian=True), b)
            return np.column_stack([-th, -s, -sb, np.ones(len(idx))])

        def loss(v, G):
            return np.einsum("fi,fij,fj->f", v, G[cols[:, :, None], cols[:, None, :]], v)

        for t, (left, _) in enumerate(sets):
            v = solve(Gt[t])
            if len(left) == 0:
                ins[idx] = loss(v, Gt[t])
            elif len(left) == 1:
                lgo[idx, left[0]] = loss(v, Gu[left[0]])
            else:
                g, h = left
                inner[idx, g] += loss(v, Gu[h])
                inner[idx, h] += loss(v, Gu[g])
    return ins, lgo, inner


def minmax_sums(row, X, y, starts, counts):
    """For one min / max formula: the candidate (a, d) pairs and, per candidate and unit, the mean
    and the mean square of y - op(a x_i, d + s2 x_j)."""
    xi = X[:, int(row.i)]
    fam = row.fam
    a = np.array(AGRID) if fam in ("M3", "M3c") else np.array([row.s1])
    w = row.s2 * X[:, int(row.j)] if fam in ("M2", "M3") else np.zeros(len(y))
    u = a[:, None] * xi[None, :]
    dgrid = np.quantile(u - w[None, :], np.linspace(0, 1, NQ), axis=1).T  # (A, NQ)
    second = dgrid[:, :, None] + w[None, None, :]
    g = np.minimum(u[:, None, :], second) if row.op == 1 else np.maximum(u[:, None, :], second)
    r = y[None, None, :] - g
    S1 = np.add.reduceat(r, starts, axis=2) / counts
    S2 = np.add.reduceat(r * r, starts, axis=2) / counts
    A, D, U = S1.shape
    return np.repeat(a, D), dgrid.ravel(), S1.reshape(A * D, U), S2.reshape(A * D, U)


def _score_minmax(F, X, y, unit, U, sets, W):
    starts = np.searchsorted(unit, np.arange(U))
    counts = np.bincount(unit, minlength=U).astype(float)
    nF = len(F)
    ins = np.full(nF, np.nan)
    lgo = np.full((nF, U), np.nan)
    inner = np.zeros((nF, U))
    singles = [(t, left[0]) for t, (left, _) in enumerate(sets) if len(left) == 1]
    pairs = [(t, left[0], left[1]) for t, (left, _) in enumerate(sets) if len(left) == 2]
    tp = np.array([t for t, _, _ in pairs])
    gp = np.array([g for _, g, _ in pairs])
    hp = np.array([h for _, _, h in pairs])
    ts = np.array([t for t, _ in singles])
    gs = np.array([g for _, g in singles])
    Wt = W.T
    nT = len(sets)
    ar = np.arange(nT)
    for f in np.where(F.op.to_numpy() > 0)[0]:
        _, _, S1, S2 = minmax_sums(F.iloc[f], X, y, starts, counts)
        m = S1 @ Wt
        L = S2 @ Wt - m * m
        best = (L <= L.min(0) + TIE).argmax(0)
        c = m[best, ar]
        ins[f] = L[best[0], 0]
        b, cc = best[ts], c[ts]
        lgo[f, gs] = S2[b, gs] - 2 * cc * S1[b, gs] + cc * cc
        b, cc = best[tp], c[tp]
        eh = S2[b, hp] - 2 * cc * S1[b, hp] + cc * cc
        eg = S2[b, gp] - 2 * cc * S1[b, gp] + cc * cc
        np.add.at(inner[f], gp, eh)
        np.add.at(inner[f], hp, eg)
    return ins, lgo, inner


def score_all(F, X, y, unit, U):
    """Returns, per formula: the in-sample loss, the loss on every left-out unit (fit on the others)
    and, per outer unit G, the mean loss over the other units H of a fit without G and H."""
    sets, W = training_sets(U, np.bincount(unit, minlength=U))
    lin = F.op.to_numpy() == 0
    i1, l1, n1 = _score_linear(F, X, y, unit, U, sets, W)
    i2, l2, n2 = _score_minmax(F, X, y, unit, U, sets, W)
    ins = np.where(lin, i1, i2)
    lgo = np.where(lin[:, None], l1, l2)
    inner = np.where(lin[:, None], n1, n2) / (U - 1)
    return ins, lgo, inner


def nested(lgo, inner):
    """For every outer unit G: the formula with the smallest inner score (which never used G), and
    its loss on G."""
    pick = inner.argmin(0)
    return pick, lgo[pick, np.arange(lgo.shape[1])]


# ------------------------------------------------------------------------------------------------
# one formula in detail: free numbers and predictions for a training set
# ------------------------------------------------------------------------------------------------
def fit_predict(row, X, y, unit, train_units):
    """Fit on the orbits of train_units (every unit weighing the same); returns (free numbers as a
    dict, predicted log10 P for all orbits)."""
    U = unit.max() + 1
    tr = np.isin(unit, list(train_units))
    counts = np.bincount(unit, minlength=U).astype(float)
    wgt = np.where(tr, 1.0 / counts[unit] if UNIT_WEIGHT == "equal" else 1.0, 0.0)
    fam = row.fam
    if row.op == 0:
        cols = [np.ones(len(y))]
        names = ["log10_A"]
        off = np.zeros(len(y))
        if fam == "L1f":
            off = row.s1 * X[:, int(row.i)]
        if fam == "L2ff":
            off = row.s1 * X[:, int(row.i)] + row.s2 * X[:, int(row.j)]
        if fam in ("L1", "L2f", "L2", "L3"):
            cols.append(X[:, int(row.i)])
            names.append("a")
        if fam in ("L2", "L3"):
            cols.append(X[:, int(row.j)])
            names.append("b")
        if fam == "L2f":
            off = row.s2 * X[:, int(row.j)]
        if fam == "L3":
            off = row.s2 * X[:, int(row.k)]
        A = np.column_stack(cols)
        sw = np.sqrt(wgt)
        th = np.linalg.lstsq(A * sw[:, None], (y - off) * sw, rcond=1e-10)[0]
        return dict(zip(names, th)), A @ th + off
    starts = np.searchsorted(unit, np.arange(U))
    a, d, S1, S2 = minmax_sums(row, X, y, starts, counts)
    wu = np.zeros(U)
    wu[list(train_units)] = 1.0 if UNIT_WEIGHT == "equal" else counts[list(train_units)]
    wu /= wu.sum()
    m = S1 @ wu
    L = S2 @ wu - m * m
    b = int((L <= L.min() + TIE).argmax())
    c1 = m[b]
    xi = X[:, int(row.i)]
    w = row.s2 * X[:, int(row.j)] if fam in ("M2", "M3") else np.zeros(len(y))
    t1 = c1 + a[b] * xi
    t2 = c1 + d[b] + w
    pred = np.minimum(t1, t2) if row.op == 1 else np.maximum(t1, t2)
    par = {"log10_A": c1, "log10_B": c1 + d[b]}
    if fam in ("M3", "M3c"):
        par["a"] = a[b]
    par["share_first_term"] = float(np.mean((t1 <= t2) if row.op == 1 else (t1 >= t2)))
    return par, pred


def spearman(a, b):
    ra = pd.Series(a).rank().to_numpy()
    rb = pd.Series(b).rank().to_numpy()
    if ra.std() == 0 or rb.std() == 0:
        return float("nan")
    return float(np.corrcoef(ra, rb)[0, 1])


def xstats(x, pred=None, yv=None):
    """Median, 16 % and 84 % points (linear interpolation), width, root mean square of x; rank
    correlation of the predicted with the measured radius."""
    p16, p50, p84 = np.percentile(x, [16, 50, 84])
    out = {"n": len(x), "median_x": p50, "p16_x": p16, "p84_x": p84, "width_16_84": p84 - p16,
           "rms_x": float(np.sqrt(np.mean(x * x)))}
    if pred is not None:
        out["spearman"] = spearman(pred, yv)
    return out
