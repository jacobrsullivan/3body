"""Experiment 106 (judge): loader, guards and the judge's own scoring functions.

DEVELOPMENT PHASE, EXPLORATORY. Reads results/104_dev_master/ (the master table of development
orbits) and stored outputs of experiments 101 and 105; writes only under
results/106_refine_judge/. Never sets RFI_UNSEAL_LOCKBOX and refuses to run if it is set. Loads no
catalogue, opens no file under data/*/sealed/. The candidate lists of the coming frozen test
(results/102_round3_sets/A_candidates.json, D_candidates.json) are searched as text for id strings
only, to assert that no orbit worked on here is one of them.

Scoring (written from the task text, not copied from experiments 101 or 105):
  x            log10(measured rho_50 / predicted radius); x > 0: the prediction is too strict
  inside       the measured radius is inside the ladder (censoring code 0)
  per set      median, 16 % and 84 % points of x over orbits inside the ladder; half width =
               (84 % point - 16 % point) / 2
  Spearman     rank correlation of predicted with measured radius over ALL orbits of the set
               (a censored radius enters with its coded value); also over the inside orbits only
  near pair    an (orbit, measured rung) pair with |log10(rung / measured rho_50)| <= 0.5 (coded
               value for a censored radius); the rule "regular at rho when rho <= predicted" is
               right for the pair when [rung <= predicted] == [share of regular neighbours >= 1/2]
  transfer     over the sets opened, R4, pilot2, R3, R2b_t20: standard deviation (n - 1) and range
               of the per-set medians of x
  pooled       spread about the common median: every set gets the same total weight; common
               median = weighted median of x; pooled half width = half of the weighted 16-84 %
               range; pooled p68 = weighted 68 % point of |x - common median|
"""
from __future__ import annotations

import os
import pathlib
import re

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[_k] = "1"
if os.environ.get("RFI_UNSEAL_LOCKBOX"):
    raise SystemExit("REFUSED: RFI_UNSEAL_LOCKBOX is set. Experiment 106 is development work and never unseals.")

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "results" / "106_refine_judge"
MASTER = ROOT / "results" / "104_dev_master"
TEST_LISTS = [ROOT / "results" / "102_round3_sets" / "A_candidates.json",
              ROOT / "results" / "102_round3_sets" / "D_candidates.json"]

SEED = 20261229
SCORE_SETS = ["opened", "R4", "pilot2", "R3", "R2b", "R2b_t20"]
TRANSFER_SETS = ["opened", "R4", "pilot2", "R3", "R2b_t20"]
TRANSFER_SETS_R2B_ALL = ["opened", "R4", "pilot2", "R3", "R2b"]
LABELS = ["v2", "off", "primary"]
NEAR_HALF_DECADE = 0.5


def test_orbit_id_strings():
    """Every quoted string of the two candidate files that looks like a record id. Nothing else of
    the files is parsed, used or printed."""
    ids = set()
    for p in TEST_LISTS:
        ids |= set(re.findall(r'"((?:liliao_large|hristov)[:\-][A-Za-z0-9_:\-]*[0-9._]+)"', p.read_text()))
    return ids


def load_orbits(assert_no_test_orbit: bool = True) -> pd.DataFrame:
    df = pd.read_parquet(MASTER / "dev_orbits.parquet").reset_index(drop=True)
    assert len(df) == 441 and (df["verdict"] == "linearly stable").all() and (df["twist_status"] == "ok").all()
    if assert_no_test_orbit:
        hit = set(df["orbit_id"]) & test_orbit_id_strings()
        assert not hit, f"{len(hit)} development orbits are listed as test orbits"
    return df


def load_shares() -> pd.DataFrame:
    return pd.read_parquet(MASTER / "dev_share_curves.parquet")


def set_mask(df: pd.DataFrame, name: str) -> np.ndarray:
    if name == "R2b_t20":
        return ((df["set"] == "R2b") & (df["turns_slow_angle"] >= 20.0)).to_numpy()
    return (df["set"] == name).to_numpy()


# ----------------------------------------------------------------------------------------------
# weighted quantiles
# ----------------------------------------------------------------------------------------------
def wquant(v, w, q):
    """Weighted quantile by linear interpolation of the cumulative weight at mid-points
    (equals numpy.percentile's default for equal weights)."""
    v = np.asarray(v, float)
    w = np.asarray(w, float)
    o = np.argsort(v)
    v, w = v[o], w[o]
    if len(v) == 1:
        return float(v[0])
    cw = np.cumsum(w) - w
    cw = cw / cw[-1]                      # 0 ... 1, as numpy's (i / (n - 1)) for equal weights
    return float(np.interp(q, cw, v))


def spearman(a, b):
    a = pd.Series(np.asarray(a, float)).rank().to_numpy()
    b = pd.Series(np.asarray(b, float)).rank().to_numpy()
    if a.std() == 0 or b.std() == 0:
        return np.nan
    return float(np.corrcoef(a, b)[0, 1])


# ----------------------------------------------------------------------------------------------
# a compact data object: everything the scoring needs, as arrays
# ----------------------------------------------------------------------------------------------
class Data:
    """Per label: measured radius, censoring code; per (orbit, rung): rho, share. Orbits are the
    rows of the master table (index 0..440)."""

    def __init__(self, df: pd.DataFrame, sh: pd.DataFrame):
        self.df = df
        self.n = len(df)
        self.rho50 = {lab: df[f"rho50_{lab}_final"].to_numpy(float) for lab in LABELS}
        self.code = {lab: df[f"rho50_code_{lab}_final"].to_numpy(int) for lab in LABELS}
        key = {(s, o): i for i, (s, o) in enumerate(zip(df["set"], df["orbit_id"]))}
        self.pair_orbit = np.array([key[(s, o)] for s, o in zip(sh["set"], sh["orbit_id"])])
        self.pair_rho = sh["rho"].to_numpy(float)
        self.pair_share = {lab: sh[f"share_{lab}_final"].to_numpy(float) for lab in LABELS}
        self.masks = {name: set_mask(df, name) for name in SCORE_SETS}
        self.near = {}
        for lab in LABELS:
            r = self.rho50[lab][self.pair_orbit]
            self.near[lab] = np.abs(np.log10(self.pair_rho / r)) <= NEAR_HALF_DECADE + 1e-12
        # pairs of each orbit, for fast resampling
        self.pairs_of = [np.flatnonzero(self.pair_orbit == i) for i in range(self.n)]

    def x(self, pred, lab="v2"):
        """log ratio; NaN where the radius is censored or the prediction is not finite and positive."""
        pred = np.asarray(pred, float)
        ok = (self.code[lab] == 0) & np.isfinite(pred) & (pred > 0)
        out = np.full(self.n, np.nan)
        out[ok] = np.log10(self.rho50[lab][ok] / pred[ok])
        return out

    def pair_right(self, pred, lab="v2"):
        """Per (orbit, rung) pair: 1.0 when the rule is right, NaN outside the near pairs or when
        the prediction is NaN. An infinite prediction says yes at every rung."""
        pred = np.asarray(pred, float)
        p = pred[self.pair_orbit]
        say = self.pair_rho <= p
        z = self.pair_share[lab] >= 0.5
        right = (say == z).astype(float)
        right[~self.near[lab] | np.isnan(p)] = np.nan
        return right

    def orbit_near_counts(self, pred, lab="v2"):
        """Per orbit: number of near pairs and number right (for fast bootstrap over orbits)."""
        r = self.pair_right(pred, lab)
        ok = ~np.isnan(r)
        n = np.bincount(self.pair_orbit[ok], minlength=self.n).astype(float)
        k = np.bincount(self.pair_orbit[ok], weights=r[ok], minlength=self.n)
        return n, k


def set_stats(D: Data, pred, name, lab="v2"):
    """The per-set headline numbers for one predicted radius per orbit."""
    m = D.masks[name]
    pred = np.asarray(pred, float)
    x = D.x(pred, lab)[m]
    xi = x[~np.isnan(x)]
    out = {"n_orbits": int(m.sum()), "n_inside": int(((D.code[lab] == 0) & m).sum()), "n_scored": int(len(xi)),
           "n_pred_nan": int(np.isnan(pred[m]).sum()), "n_pred_inf": int(np.isinf(pred[m]).sum())}
    if len(xi):
        p16, med, p84 = np.percentile(xi, [16, 50, 84])
        out.update(median=float(med), p16=float(p16), p84=float(p84), half_width=float((p84 - p16) / 2),
                   abs_p68=float(np.percentile(np.abs(xi), 68)),
                   n_off_factor3_strict=int((xi > np.log10(3)).sum()),
                   n_off_factor3_generous=int((xi < -np.log10(3)).sum()))
    pr = np.where(np.isinf(pred[m]), 1e300, pred[m])
    okp = ~np.isnan(pr)
    out["spearman_all"] = spearman(pr[okp], D.rho50[lab][m][okp])
    ins = okp & (D.code[lab][m] == 0)
    out["spearman_inside"] = spearman(pr[ins], D.rho50[lab][m][ins])
    n, k = D.orbit_near_counts(pred, lab)
    out["near_pairs"] = int(n[m].sum())
    out["near_right"] = int(k[m].sum())
    out["near_acc"] = float(k[m].sum() / n[m].sum()) if n[m].sum() else np.nan
    return out


def transfer_stats(xs_by_set):
    """xs_by_set: list of arrays of log ratios (NaN removed), one per transfer set."""
    med = np.array([np.median(x) for x in xs_by_set])
    v = np.concatenate(xs_by_set)
    w = np.concatenate([np.full(len(x), 1.0 / len(x)) for x in xs_by_set])
    common = wquant(v, w, 0.5)
    p16, p84 = wquant(v, w, 0.16), wquant(v, w, 0.84)
    dev = np.abs(v - common)
    return {"sd_med": float(np.std(med, ddof=1)), "range_med": float(med.max() - med.min()),
            "common_median": common, "pooled_half_width": (p84 - p16) / 2,
            "pooled_p68": wquant(dev, w, 0.68), "pooled_abs_p68": wquant(np.abs(v), w, 0.68),
            "pooled_half_width_unweighted": float((np.percentile(v, 84) - np.percentile(v, 16)) / 2),
            "mean_abs_median": float(np.mean(np.abs(med)))}


def transfer(D: Data, pred, sets=TRANSFER_SETS, lab="v2"):
    x = D.x(pred, lab)
    return transfer_stats([x[D.masks[s]][~np.isnan(x[D.masks[s]])] for s in sets])


def boot_indices(D: Data, sets, n_boot, rng):
    """For each replicate and set: orbit indices resampled with replacement inside the set."""
    idx = {s: np.flatnonzero(D.masks[s]) for s in sets}
    return [{s: rng.choice(idx[s], size=len(idx[s]), replace=True) for s in sets} for _ in range(n_boot)]


def fmt(v, nd=3, sign=False):
    if v is None or (isinstance(v, float) and np.isnan(v)):
        return "-"
    return f"{v:+.{nd}f}" if sign else f"{v:.{nd}f}"


def ci(a, lo=2.5, hi=97.5):
    a = np.asarray(a, float)
    a = a[~np.isnan(a)]
    return [float(np.percentile(a, lo)), float(np.percentile(a, hi))]


def dump(obj, path):
    import json

    def conv(o):
        if isinstance(o, (np.floating,)):
            return float(o)
        if isinstance(o, (np.integer,)):
            return int(o)
        if isinstance(o, np.ndarray):
            return o.tolist()
        if isinstance(o, (np.bool_,)):
            return bool(o)
        raise TypeError(type(o))

    pathlib.Path(path).write_text(json.dumps(obj, indent=1, default=conv))
