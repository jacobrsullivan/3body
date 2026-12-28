"""The one scoring function of experiment 105. DEVELOPMENT, exploratory.

score_candidate(D, pred) scores one predicted radius per orbit against the measured radius
rho_50 (label v2 of experiment 100, final horizon) on each development set and across sets.

Per set (SCORE_SETS):
  n, n_inside         orbits; orbits whose measured rho_50 is inside the ladder (code 0)
  n_pred_inf          orbits for which the candidate gives no finite radius
  med, p16, p84       median and 16 % / 84 % points of log10(measured / predicted) over the
                      orbits inside the ladder with a finite prediction
  half_width          (p84 - p16) / 2
  spearman, ci        Spearman rank correlation of predicted with measured radius over the same
                      orbits; 95 % bootstrap interval (orbits resampled, 2,000 replicates)
  spearman_coded      the same over all orbits of the set, a censored radius entering with its
                      coded value (smallest rung / 3, largest rung x 3) and an infinite
                      prediction as the largest rank
  near_pairs, near_acc  (orbit, measured rung) pairs with |log10 rho - log10 rho_50| <= 0.5 (coded
                      value for a censored radius, the definition of experiment 101 section 10),
                      and the share of them for which "regular at rho when rho <= predicted" equals
                      Z (Z = 1 when the share of regular-and-near neighbours is at least 1/2)
Across sets (TRANSFER_SETS = opened, R4, pilot2, R3, R2b_long):
  set_median_range, set_median_sd   largest minus smallest, and standard deviation (n - 1), of the
                      per-set medians of log10(measured / predicted)
  pooled_median, pooled_half_width  median and (p84 - p16) / 2 of the log ratios of all orbits of
                      the five sets pooled; pooled_rms: root mean square about the pooled median
  balanced_*          the same with every set given the same total weight
The same with R2b (all orbits) in place of R2b_long is stored under the suffix "_R2ball".
"""
from __future__ import annotations

import numpy as np
from scipy import stats

RUNGS = [1e-05, 3e-05, 0.0001, 0.0003, 0.001, 0.003, 0.01, 0.03, 0.1, 0.178, 0.3, 0.56, 1.0]
SCORE_SETS = ("opened", "R4", "pilot2", "R3", "R2b", "R2b_long")
TRANSFER_SETS = ("opened", "R4", "pilot2", "R3", "R2b_long")
TRANSFER_SETS_R2BALL = ("opened", "R4", "pilot2", "R3", "R2b")
N_BOOT = 2000
SEED_BOOT = [20261228, 3]
MIN_TURNS = 20.0


def set_mask(D, name):
    """Boolean mask of the rows of the orbit table D that belong to a scoring set."""
    if name == "R2b_long":
        return ((D["set"] == "R2b") & (D["turns_slow_angle"] >= MIN_TURNS)).to_numpy()
    return (D["set"] == name).to_numpy()


def _wq(v, w, q):
    o = np.argsort(v)
    v, w = v[o], w[o]
    cw = (np.cumsum(w) - 0.5 * w) / w.sum()
    return float(np.interp(q, cw, v))


def log_ratio(D, pred):
    """log10(measured rho_50 / predicted) where the measured radius is inside the ladder and the
    prediction is finite and positive; NaN elsewhere."""
    pred = np.asarray(pred, dtype=float)
    ok = (D["rho50_code_v2_final"].to_numpy() == 0) & np.isfinite(pred) & (pred > 0)
    out = np.full(len(D), np.nan)
    out[ok] = np.log10(D["rho50_v2_final"].to_numpy()[ok] / pred[ok])
    return out


def near_counts(D, pred):
    """Per orbit: (number of near pairs, number of them the yes/no reading gets right)."""
    pred = np.asarray(pred, dtype=float)
    lr50 = np.log10(D["rho50_v2_final"].to_numpy())
    n = np.zeros(len(D), dtype=int)
    ok = np.zeros(len(D), dtype=int)
    for g, rho in enumerate(RUNGS):
        sh = D[f"share_v2_final_r{g:02d}"].to_numpy()
        m = np.isfinite(sh) & (np.abs(np.log10(rho) - lr50) <= 0.5)
        z = np.where(m, sh >= 0.5, False)
        p = rho <= pred
        n += m
        ok += m & (z == p)
    return n, ok


def near_pairs(D, pred, mask):
    """(n_pairs, accuracy) of the yes/no reading on the pairs near the measured radius."""
    n, ok = near_counts(D, pred)
    n, ok = int(n[mask].sum()), int(ok[mask].sum())
    return n, (ok / n if n else float("nan"))


def score_candidate(D, pred, n_boot=N_BOOT):
    pred = np.asarray(pred, dtype=float)
    lr = log_ratio(D, pred)
    meas = D["rho50_v2_final"].to_numpy()
    out = {"sets": {}}
    rng = np.random.default_rng(SEED_BOOT)
    for name in SCORE_SETS:
        m = set_mask(D, name)
        v = lr[m & np.isfinite(lr)]
        s = {"n": int(m.sum()), "n_inside": int((m & (D["rho50_code_v2_final"].to_numpy() == 0)).sum()),
             "n_pred_inf": int((m & ~np.isfinite(pred)).sum()), "n_scored": int(len(v))}
        if len(v) >= 3:
            p16, med, p84 = np.percentile(v, [16, 50, 84])
            s.update(med=float(med), p16=float(p16), p84=float(p84), half_width=float((p84 - p16) / 2))
            mi = np.flatnonzero(m & np.isfinite(lr))
            a, b = pred[mi], meas[mi]
            s["spearman"] = float(stats.spearmanr(a, b)[0]) if np.ptp(a) > 0 and np.ptp(b) > 0 else float("nan")
            bs = []
            for _ in range(n_boot):
                j = rng.integers(0, len(mi), len(mi))
                if np.ptp(a[j]) > 0 and np.ptp(b[j]) > 0:
                    bs.append(stats.spearmanr(a[j], b[j])[0])
            s["spearman_ci"] = [float(x) for x in np.percentile(bs, [2.5, 97.5])] if bs else [float("nan")] * 2
        else:
            s.update(med=float("nan"), p16=float("nan"), p84=float("nan"), half_width=float("nan"),
                     spearman=float("nan"), spearman_ci=[float("nan")] * 2)
        pm = np.where(np.isfinite(pred[m]), pred[m], 1e300)
        s["spearman_coded"] = float(stats.spearmanr(pm, meas[m])[0]) if np.ptp(pm) > 0 and np.ptp(meas[m]) > 0 else float("nan")
        s["near_pairs"], s["near_acc"] = near_pairs(D, pred, m)
        out["sets"][name] = s
    for suffix, names in (("", TRANSFER_SETS), ("_R2ball", TRANSFER_SETS_R2BALL)):
        meds = np.array([out["sets"][n]["med"] for n in names])
        vals, wts = [], []
        for n in names:
            v = lr[set_mask(D, n) & np.isfinite(lr)]
            vals.append(v)
            wts.append(np.full(len(v), 1.0 / max(len(v), 1)))
        v, w = np.concatenate(vals), np.concatenate(wts)
        t = {"set_median_range": float(np.nanmax(meds) - np.nanmin(meds)),
             "set_median_sd": float(np.nanstd(meds, ddof=1)), "n_pooled": int(len(v))}
        if len(v):
            p16, med, p84 = np.percentile(v, [16, 50, 84])
            t.update(pooled_median=float(med), pooled_half_width=float((p84 - p16) / 2),
                     pooled_rms=float(np.sqrt(np.mean((v - med) ** 2))))
            bm = _wq(v, w, 0.5)
            t.update(balanced_median=bm, balanced_half_width=(_wq(v, w, 0.84) - _wq(v, w, 0.16)) / 2,
                     balanced_rms=float(np.sqrt(np.sum(w * (v - bm) ** 2) / w.sum())))
        out["transfer" + suffix] = t
    return out


def one_line(name, sc):
    """Compact text row: per-set median (half width) / Spearman / near accuracy, then transfer."""
    parts = [f"{name:34s}"]
    for n in SCORE_SETS:
        s = sc["sets"][n]
        parts.append(f"{s['med']:+.2f}({s['half_width']:.2f}) r{s['spearman']:+.2f} a{s['near_acc']:.2f}")
    t = sc["transfer"]
    parts.append(f"| rng {t['set_median_range']:.2f} sd {t['set_median_sd']:.2f} pool {t['pooled_half_width']:.2f} "
                 f"rms {t['pooled_rms']:.2f} bal {t['balanced_half_width']:.2f}")
    return "  ".join(parts)
