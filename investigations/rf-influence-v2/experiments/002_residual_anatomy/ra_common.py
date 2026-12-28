"""Common helpers of experiment 002 (residual anatomy) of campaign 2.

DEVELOPMENT DATA: every orbit read here was measured in campaign 1; nothing computed here is a
test result. Reads V2/data/dev_table and, read-only, stored result files of campaign 1 (never a
`sealed` or `raw` folder). Writes only under V2/results/002_residual_anatomy/.
"""
import os
import math
import numpy as np
import pandas as pd
from scipy.stats import rankdata

if os.environ.get("RFI_UNSEAL_LOCKBOX"):
    raise SystemExit("RFI_UNSEAL_LOCKBOX is set: stop")

HERE = os.path.dirname(os.path.abspath(__file__))
V2 = os.path.abspath(os.path.join(HERE, "..", ".."))
V1 = os.path.abspath(os.path.join(V2, "..", "rf-influence-v1"))
DEV = os.path.join(V2, "data", "dev_table")
OUT = os.path.join(V2, "results", "002_residual_anatomy")
TAB = os.path.join(OUT, "tables")
FIG = os.path.join(OUT, "figures")
for p in (TAB, FIG):
    os.makedirs(p, exist_ok=True)

SEED = 20261228
NBOOT = 2000
CAP_CONSTANT = 1.41
GROUPS = ["G01_opened", "G02_case1", "G03_case2", "G05_lagrange", "G06_hier_retro",
          "G07_hier_pro", "G08_quasi_satellite", "G09_resonant"]
ROUND3_TEST = ["A", "D", "C2", "L", "H", "U"]
ROUND4_TEST = ["K", "U4", "N2", "N3"]


def v1_path(rel):
    """Path of a stored file of campaign 1; refuses sealed and raw folders."""
    parts = rel.replace("\\", "/").split("/")
    if "sealed" in parts or "raw" in parts or not rel.startswith("results/"):
        raise ValueError("refused path: " + rel)
    return os.path.join(V1, rel)


def test_run_dir(s):
    base = "results/110_round3_test/test_run/" if s in ROUND3_TEST else "results/137_round4_test/test_run/"
    return base + s


def load_orbits():
    d = pd.read_csv(os.path.join(DEV, "dev_orbits.csv"), low_memory=False)
    return d


def analysis_sample(d=None, hierarchical=False):
    """In-scope orbits measured over 2,000 periods with a stored predicted radius and rho_50
    inside the ladder. The hierarchical members of N2 are left out unless asked for."""
    if d is None:
        d = load_orbits()
    roles = ["in_scope"] + (["hierarchical_in_scope"] if hierarchical else [])
    u = d[d.role.isin(roles) & d.P_R.notna() & (d.n_periods == 2000) & (d.rho50_code == 0)].copy()
    u["lr"] = np.log10(u.rho50)
    u["lE"] = np.log10(u.E_perp)
    u["lc"] = u.lr + u.lE                      # log10 of the constant c with rho50 = c / E_perp
    u["lgeo"] = np.log10(u.rho_geo)
    u["lres"] = np.log10(u.rho_res)
    u["lS2"] = np.log10(u.rho_S2)
    u["xbase_R"] = u.lr - u.lgeo
    u["xbase_V"] = u.lr - u.lres
    u["light_total_share"] = 1.0 - u.heavy_share
    u["lmu"] = np.log10(u.light_total_share)
    return u


def load_curves():
    return pd.read_csv(os.path.join(DEV, "dev_share_curves.csv"), low_memory=False)


def q3(s):
    s = pd.Series(s).dropna()
    if len(s) == 0:
        return (0, np.nan, np.nan, np.nan)
    return (len(s), float(s.quantile(0.16)), float(s.median()), float(s.quantile(0.84)))


def rng(tag=0):
    return np.random.default_rng(SEED + tag)


def boot_ci(fun, n, tag=0, nboot=NBOOT):
    """95 % percentile interval of fun(index array) over resamples of n orbits."""
    g = rng(tag)
    vals = []
    for _ in range(nboot):
        idx = g.integers(0, n, n)
        try:
            v = fun(idx)
        except Exception:
            v = np.nan
        vals.append(v)
    vals = np.array(vals, float)
    vals = vals[np.isfinite(vals)]
    if len(vals) == 0:
        return (np.nan, np.nan)
    return (float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5)))


def spearman(a, b):
    a = rankdata(np.asarray(a, float))
    b = rankdata(np.asarray(b, float))
    if a.std() == 0 or b.std() == 0:
        return np.nan
    return float(np.corrcoef(a, b)[0, 1])


def spearman_ci(a, b, tag=0):
    a = np.asarray(a, float)
    b = np.asarray(b, float)
    ok = np.isfinite(a) & np.isfinite(b)
    a, b = a[ok], b[ok]
    if len(a) < 8:
        return (len(a), np.nan, np.nan, np.nan)
    r = spearman(a, b)
    lo, hi = boot_ci(lambda i: spearman(a[i], b[i]), len(a), tag)
    return (len(a), r, lo, hi)


def ols(y, X):
    """Least squares with intercept. Returns coefficients (intercept first), R2, residual SD."""
    y = np.asarray(y, float)
    X = np.column_stack([np.ones(len(y))] + [np.asarray(c, float) for c in X])
    b = np.linalg.lstsq(X, y, rcond=None)[0]
    r = y - X @ b
    tot = ((y - y.mean()) ** 2).sum()
    return b, (1 - (r ** 2).sum() / tot if tot > 0 else np.nan), float(r.std())


CENSOR = 3.0


def rho50_coded(rhos, shares, level=0.5):
    """rho_50 as campaign 1 reads it (src/rfi/neighbourhood.py, regular_radius): the first pair of
    consecutive rungs at which the share goes from at least `level` to below it, interpolated
    linearly in log rho. Code -1 below the ladder, +1 above."""
    pairs = sorted(zip(rhos, shares))
    if pairs[0][1] < level:
        return pairs[0][0] / CENSOR, -1
    for (ra, sa), (rb, sb) in zip(pairs[:-1], pairs[1:]):
        if sa >= level > sb:
            w = (sa - level) / (sa - sb)
            return float(math.exp(math.log(ra) + w * (math.log(rb) - math.log(ra)))), 0
    return pairs[-1][0] * CENSOR, 1


def write(df, name):
    p = os.path.join(TAB, name)
    df.to_csv(p, index=False, float_format="%.6g")
    print("wrote", os.path.relpath(p, V2), len(df), "rows")
    return p
