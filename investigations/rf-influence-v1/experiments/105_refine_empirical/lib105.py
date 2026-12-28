"""Shared code of experiment 105 (least-theory refinement of the size estimate).
DEVELOPMENT PHASE, EXPLORATORY.  Nothing here is a test.

Reads only the development master table of experiment 104 (results/104_dev_master/) and, for
the frozen coefficients of the reference a*L^b, results/101_predictor_dev/assess.json.  Writes
only under results/105_refine_empirical/.  Never sets RFI_UNSEAL_LOCKBOX (refuses to run if it is
set), loads no catalogue, opens no file under data/*/sealed/, and asserts that no orbit of the
test lists of experiment 102 is among the orbits it works on.

The one scoring function of the experiment is `score` (with `score_table` to print it); every
table of the README is made with it.
"""
from __future__ import annotations

import json
import math
import os
import pathlib
import re
import sys

os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
sys.dont_write_bytecode = True
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
if os.environ.get("RFI_UNSEAL_LOCKBOX"):
    raise SystemExit("REFUSED: RFI_UNSEAL_LOCKBOX is set. Experiment 105 is development work and never unseals.")

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import rankdata  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MASTER = ROOT / "results" / "104_dev_master"
OUT = ROOT / "results" / "105_refine_empirical"
TEST_LISTS = (ROOT / "results/102_round3_sets/A_candidates.json", ROOT / "results/102_round3_sets/D_candidates.json")
SEED = 20261228

#: global rungs of the master table (m_lib.RUNGS of experiment 104)
RUNGS = np.array([1e-05, 3e-05, 0.0001, 0.0003, 0.001, 0.003, 0.01, 0.03, 0.1, 0.178, 0.3, 0.56, 1.0])
LABEL = "v2"                       # candidate "c" of experiment 100 (label_v2.py)
TURNS_MIN = 20.0                   # "long horizon": omega_1 * N >= 20

#: the scoring sets, in table order.  Each is (set name in the master table, extra filter).
SCORE_SETS = {
    "opened": ("opened", None),
    "R4": ("R4", None),
    "pilot2": ("pilot2", None),
    "R3": ("R3", None),
    "R2b": ("R2b", None),
    "R2b_t20": ("R2b", "turns20"),
}
#: sets whose medians enter the transfer score (R2b only where the horizon is long)
TRANSFER_SETS = ("opened", "R4", "pilot2", "R3", "R2b_t20")
TRANSFER_SETS_ALL_R2B = ("opened", "R4", "pilot2", "R3", "R2b")
#: fitting groups for leave-one-set-out (R4 and pilot2 are one family, kept apart as sets)
FIT_SETS = ("opened", "R4", "pilot2", "R3", "R2b_t20", "R2b")


def test_orbit_ids():
    """Ids in the candidate files of the coming frozen test, searched as text only."""
    ids = set()
    for p in TEST_LISTS:
        ids |= set(re.findall(r'"((?:liliao_large|hristov)[:\-][A-Za-z0-9_:\-]*[0-9._]+)"', p.read_text()))
    return ids


def load_orbits():
    """The master table of experiment 104 with a few derived columns."""
    d = pd.read_parquet(MASTER / "dev_orbits.parquet")
    hit = set(d.orbit_id) & test_orbit_ids()
    assert not hit, f"development orbits that are test candidates: {sorted(hit)[:3]}"
    d = d.reset_index(drop=True)
    d["rho50"] = d[f"rho50_{LABEL}_final"]
    d["code"] = d[f"rho50_code_{LABEL}_final"].astype(int)
    d["rho50_half"] = d[f"rho50_{LABEL}_half"]
    d["code_half"] = d[f"rho50_code_{LABEL}_half"].astype(int)
    d["turns"] = d["turns_slow_angle"]
    d["kap"] = d["kappa_exact"]
    d["msum"] = d.m1 + d.m2 + d.m3
    return d


def set_mask(d, name):
    base, extra = SCORE_SETS[name]
    m = (d["set"] == base).to_numpy().copy()
    if extra == "turns20":
        m = m & (d["turns"] >= TURNS_MIN).to_numpy()
    return m


# ----------------------------------------------------------------------------------------------
# resonances and single-mode actions for any order cap (the stored columns stop at order 4)
# ----------------------------------------------------------------------------------------------
def klist(kmax):
    """Resonance vectors with 0 < |k1|+|k2| <= kmax, one of each pair +-k (first non-zero
    component positive): the convention of rfi.normal_form.resonances / m_lib.KLIST."""
    return [(k1, k2) for k1 in range(0, kmax + 1) for k2 in range(-kmax, kmax + 1)
            if 0 < abs(k1) + abs(k2) <= kmax and not (k1 == 0 and k2 < 0)]


def pair_table(d, kmax=6):
    """Long table: one row per (orbit row, resonance k, mode j).  I is the raw signed
    single-mode action d_k / (tau^T k)_j, I_hat = I / U, adm the sign rule of
    rfi.normal_form.resonance_action (I * sigma_j >= 0 and (tau^T k)_j != 0).  `prim` is True
    when k is the lowest-order vector of its resonance line (gcd of (k1, k2, k0) is 1)."""
    ks = np.array(klist(kmax), dtype=float)                       # (K, 2)
    om = d[["omega_1", "omega_2"]].to_numpy()                     # (n, 2)
    sg = d[["sigma_1", "sigma_2"]].to_numpy().astype(float)
    tau = np.stack([d[["tau_11", "tau_12"]].to_numpy(), d[["tau_21", "tau_22"]].to_numpy()], axis=1)  # (n,2,2)
    x = om @ ks.T                                                 # (n, K)
    k0 = np.round(x)
    dk = k0 - x
    tk = np.einsum("nlj,kl->nkj", tau, ks)                        # (tau^T k)_j = sum_l tau_lj k_l
    with np.errstate(divide="ignore", invalid="ignore"):
        act = dk[:, :, None] / tk
    adm = (act * sg[:, None, :] >= 0) & (tk != 0)
    n, K = x.shape
    rows = {
        "row": np.repeat(np.arange(n), K * 2),
        "k1": np.tile(np.repeat(ks[:, 0].astype(int), 2), n),
        "k2": np.tile(np.repeat(ks[:, 1].astype(int), 2), n),
        "k0": np.repeat(k0.astype(int).ravel(), 2),
        "d": np.repeat(dk.ravel(), 2),
        "mode": np.tile(np.array([1, 2]), n * K),
        "I": act.ravel(),
        "tauk": tk.ravel(),
        "adm": adm.ravel(),
    }
    t = pd.DataFrame(rows)
    t["order"] = t.k1.abs() + t.k2.abs()
    g = np.gcd(np.gcd(t.k1.abs().to_numpy(), t.k2.abs().to_numpy()), t.k0.abs().to_numpy())
    t["prim"] = g == 1
    t["U"] = d["U"].to_numpy()[t.row.to_numpy()]
    t["I_hat"] = t.I / t.U
    return t


def s2_from_pairs(t, n, mask=None):
    """Smallest |I_hat| over admissible pairs (optionally restricted by a boolean mask over the
    rows of t) for each of n orbit rows; NaN where no pair is left."""
    m = t.adm.to_numpy() if mask is None else (t.adm.to_numpy() & np.asarray(mask))
    out = np.full(n, np.nan)
    sub = t.loc[m, ["row", "I_hat"]]
    mn = sub.I_hat.abs().groupby(sub.row).min()
    out[mn.index.to_numpy()] = mn.to_numpy()
    return out


def to_radius(action_hat, U, kappa):
    """Distance at which the mean first-order action of a displacement equals the scale-free
    action `action_hat`: sqrt(action_hat * U / (2 pi kappa))."""
    return np.sqrt(np.asarray(action_hat) * np.asarray(U) / (2.0 * math.pi * np.asarray(kappa)))


# ----------------------------------------------------------------------------------------------
# share curves (outcome Z per rung)
# ----------------------------------------------------------------------------------------------
def share_matrix(d, label=LABEL, horizon="final"):
    """(n, 13) array of the share of regular neighbours per global rung; NaN where not measured."""
    cols = [f"share_{label}_{horizon}_r{g:02d}" for g in range(len(RUNGS))]
    return d[cols].to_numpy(dtype=float)


def spearman(a, b):
    a = np.asarray(a, float)
    b = np.asarray(b, float)
    if len(a) < 3 or np.all(a == a[0]) or np.all(b == b[0]):
        return float("nan")
    ra, rb = rankdata(a), rankdata(b)
    return float(np.corrcoef(ra, rb)[0, 1])


def _wquantile(x, w, q):
    o = np.argsort(x)
    x, w = np.asarray(x)[o], np.asarray(w)[o]
    c = (np.cumsum(w) - 0.5 * w) / np.sum(w)
    return float(np.interp(q, c, x))


# ----------------------------------------------------------------------------------------------
# THE scoring function
# ----------------------------------------------------------------------------------------------
def score(d, pred, n_boot=1000, seed=SEED, sets=tuple(SCORE_SETS), rho_col="rho50", code_col="code",
          label=LABEL, horizon="final"):
    """Score a predicted radius `pred` (array aligned with the rows of d; NaN = undefined).

    Per scoring set:
      n            orbits of the set
      n_undef      orbits with pred NaN, not positive or infinite (left out of everything below)
      n_inside     orbits with a defined pred whose measured radius lies inside the ladder (code 0)
      med, p16, p84, half_width
                   of x = log10(measured rho_50 / pred) over the n_inside orbits;
                   half_width = (p84 - p16) / 2
      abs_p68, within_f2
                   68 % point of |x| and share of orbits with |x| <= log10(2), same orbits
      spearman, sp_lo, sp_hi
                   rank correlation of pred with the measured radius over all orbits with a
                   defined pred (a censored radius enters with its coded value, as in experiment
                   101), with the 2.5 % and 97.5 % points of a bootstrap over orbits
      spearman_inside   the same over the n_inside orbits only
      near_n, near_acc  (orbit, measured rung) pairs with |log10(rung / measured rho_50)| <= 0.5
                   (coded value for a censored radius) and the share of them for which
                   [rung <= pred] equals Z = [share of regular neighbours at the rung >= 1/2]
    Transfer (key "transfer", over TRANSFER_SETS; key "transfer_all_R2b" with all of R2b):
      sd_med, range_med   sample standard deviation and max - min of the per-set medians
      common_med          median of x pooled over the sets, every set given the same total weight
      pooled_p68          68 % point of |x - common_med| with the same weights
      pooled_within_f2    weighted share of orbits with |x - common_med| <= log10(2)
      pooled_abs_p68      68 % point of |x| (no common factor removed: what c = 1 gets)
    """
    pred = np.asarray(pred, dtype=float)
    rho = d[rho_col].to_numpy(dtype=float)
    code = d[code_col].to_numpy()
    shares = share_matrix(d, label, horizon)
    ok = np.isfinite(pred) & (pred > 0)
    with np.errstate(divide="ignore", invalid="ignore"):
        x_all = np.log10(rho / pred)
    rng = np.random.default_rng(seed)
    out = {}
    xs = {}
    for name in sets:
        m = set_mask(d, name)
        mo = m & ok
        mi = mo & (code == 0)
        x = x_all[mi]
        r = {"n": int(m.sum()), "n_undef": int((m & ~ok).sum()), "n_inside": int(mi.sum())}
        if len(x):
            p16, med, p84 = np.percentile(x, [16, 50, 84])
            r.update(med=float(med), p16=float(p16), p84=float(p84), half_width=float((p84 - p16) / 2),
                     abs_p68=float(np.percentile(np.abs(x), 68)), within_f2=float(np.mean(np.abs(x) <= math.log10(2))))
        else:
            r.update(med=float("nan"), p16=float("nan"), p84=float("nan"), half_width=float("nan"),
                     abs_p68=float("nan"), within_f2=float("nan"))
        r["spearman"] = spearman(pred[mo], rho[mo])
        r["spearman_inside"] = spearman(pred[mi], rho[mi])
        if n_boot and mo.sum() >= 5:
            idx = np.flatnonzero(mo)
            bs = []
            for _ in range(n_boot):
                s = rng.choice(idx, size=len(idx), replace=True)
                bs.append(spearman(pred[s], rho[s]))
            bs = np.array(bs)
            bs = bs[np.isfinite(bs)]
            r["sp_lo"], r["sp_hi"] = (float(np.percentile(bs, 2.5)), float(np.percentile(bs, 97.5))) if len(bs) else (float("nan"),) * 2
        else:
            r["sp_lo"] = r["sp_hi"] = float("nan")
        # near pairs
        sh = shares[mo]
        lr = np.log10(RUNGS)[None, :] - np.log10(rho[mo])[:, None]
        near = np.isfinite(sh) & (np.abs(lr) <= 0.5)
        z = sh >= 0.5
        p = RUNGS[None, :] <= pred[mo][:, None]
        r["near_n"] = int(near.sum())
        r["near_acc"] = float((z == p)[near].mean()) if near.any() else float("nan")
        out[name] = r
        xs[name] = x
    for key, tsets in (("transfer", TRANSFER_SETS), ("transfer_all_R2b", TRANSFER_SETS_ALL_R2B)):
        tsets = [s for s in tsets if s in out and out[s]["n_inside"] > 0]
        meds = np.array([out[s]["med"] for s in tsets])
        xx = np.concatenate([xs[s] for s in tsets]) if tsets else np.array([])
        ww = np.concatenate([np.full(len(xs[s]), 1.0 / len(xs[s])) for s in tsets]) if tsets else np.array([])
        t = {"sets": list(tsets)}
        if len(tsets) >= 2:
            cm = _wquantile(xx, ww, 0.5)
            dev = np.abs(xx - cm)
            t.update(sd_med=float(np.std(meds, ddof=1)), range_med=float(meds.max() - meds.min()),
                     common_med=cm, pooled_p68=_wquantile(dev, ww, 0.68),
                     pooled_within_f2=float(np.sum(ww[dev <= math.log10(2)]) / np.sum(ww)),
                     pooled_abs_p68=_wquantile(np.abs(xx), ww, 0.68))
        out[key] = t
    return out


def flat(name, sc, extra=None):
    """One flat record (for a csv row) from a score."""
    r = {"candidate": name}
    if extra:
        r.update(extra)
    for s in SCORE_SETS:
        if s not in sc:
            continue
        for k in ("n", "n_undef", "n_inside", "med", "p16", "p84", "half_width", "abs_p68", "within_f2", "spearman",
                  "sp_lo", "sp_hi", "spearman_inside", "near_n", "near_acc"):
            r[f"{s}:{k}"] = sc[s][k]
    for key in ("transfer", "transfer_all_R2b"):
        for k in ("sd_med", "range_med", "common_med", "pooled_p68", "pooled_within_f2", "pooled_abs_p68"):
            r[f"{key}:{k}"] = sc[key].get(k, float("nan"))
    return r


def score_table(records, boot=True):
    """Markdown table from flat records: per set 'median [p16, p84] | Spearman [lo, hi] | near'."""
    def f(v, n=2):
        return "nan" if v is None or not np.isfinite(v) else f"{v:+.{n}f}" if n == 2 else f"{v:.{n}f}"
    head = ["candidate"]
    for s in SCORE_SETS:
        head += [f"{s}: median log ratio [16 %, 84 %] (inside)", f"{s}: Spearman" + (" [95 %]" if boot else ""), f"{s}: near accuracy (pairs)"]
    head += ["sd of medians", "range of medians", "common median", "pooled 68 % deviation", "pooled 68 % of abs(x)",
             "sd of medians, all R2b", "pooled 68 % deviation, all R2b"]
    lines = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for r in records:
        row = [r["candidate"]]
        for s in SCORE_SETS:
            row.append(f"{f(r[f'{s}:med'])} [{f(r[f'{s}:p16'])}, {f(r[f'{s}:p84'])}] ({r[f'{s}:n_inside']})")
            sp = f"{r[f'{s}:spearman']:.2f}"
            if boot and np.isfinite(r.get(f"{s}:sp_lo", np.nan)):
                sp += f" [{r[f'{s}:sp_lo']:.2f}, {r[f'{s}:sp_hi']:.2f}]"
            row.append(sp)
            row.append(f"{r[f'{s}:near_acc']:.3f} ({r[f'{s}:near_n']})")
        row += [f"{r['transfer:sd_med']:.3f}", f"{r['transfer:range_med']:.3f}", f"{r['transfer:common_med']:+.3f}",
                f"{r['transfer:pooled_p68']:.3f}", f"{r['transfer:pooled_abs_p68']:.3f}",
                f"{r['transfer_all_R2b:sd_med']:.3f}", f"{r['transfer_all_R2b:pooled_p68']:.3f}"]
        lines.append("| " + " | ".join(str(c) for c in row) + " |")
    return "\n".join(lines)


def short_table(records):
    """Compact markdown table: per-set median and the transfer scores only."""
    head = ["candidate"] + [f"{s} med" for s in SCORE_SETS] + ["sd of medians", "pooled 68 % dev.", "pooled 68 % abs",
                                                              "mean Spearman", "mean near acc."]
    lines = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for r in records:
        row = [r["candidate"]] + [f"{r[f'{s}:med']:+.2f}" for s in SCORE_SETS]
        row += [f"{r['transfer:sd_med']:.3f}", f"{r['transfer:pooled_p68']:.3f}", f"{r['transfer:pooled_abs_p68']:.3f}",
                f"{np.nanmean([r[f'{s}:spearman'] for s in TRANSFER_SETS]):.2f}",
                f"{np.nanmean([r[f'{s}:near_acc'] for s in TRANSFER_SETS]):.3f}"]
        lines.append("| " + " | ".join(row) + " |")
    return "\n".join(lines)


# ----------------------------------------------------------------------------------------------
# the two references
# ----------------------------------------------------------------------------------------------
L_REF_A, L_REF_B = 10.0 ** -1.848417029456494, -1.68   # results/101_predictor_dev/assess.json, labels/departure_off/fits_opened/Z/"(iv) a * L^b" (A = log10 a, b); README of experiment 101 section 7 prints a = 0.0142


def ref_rho_s2(d):
    return d["rho_S2"].to_numpy(dtype=float)


def ref_L(d):
    return L_REF_A * d["L"].to_numpy(dtype=float) ** L_REF_B


def frozen_L_coefficients():
    """a, b of the rule (iv) of experiment 101 as stored (full precision), bound-off label."""
    a = json.loads((ROOT / "results/101_predictor_dev/assess.json").read_text())
    return a


def write_json(path, obj):
    def _default(o):
        if isinstance(o, (np.floating, np.integer)):
            return o.item()
        if isinstance(o, np.ndarray):
            return o.tolist()
        if isinstance(o, np.bool_):
            return bool(o)
        return str(o)
    pathlib.Path(path).write_text(json.dumps(obj, indent=1, default=_default) + "\n")


def to_md(df, index=True, digits=3):
    """A DataFrame as a markdown table (pandas' to_markdown needs a package that is not in .env)."""
    if index:
        df = df.reset_index()

    def cell(v):
        if isinstance(v, (float, np.floating)):
            if not np.isfinite(v):
                return "nan"
            return f"{v:.{digits}g}" if (abs(v) < 1e-3 and v != 0) or abs(v) >= 1e5 else f"{round(float(v), digits):g}"
        return str(v)
    head = [str(c) for c in df.columns]
    lines = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)]
    for row in df.itertuples(index=False):
        lines.append("| " + " | ".join(cell(v) for v in row) + " |")
    return "\n".join(lines)
