"""Shared helpers of experiment 105 (resonance widths and overlap). DEVELOPMENT, exploratory.

Reads only results/104_dev_master/ (the development master table and the order-3 jets) and one
number pair of results/101_predictor_dev/assess.json (the frozen coefficients of a * L^b).
Writes only under results/105_refine_widths/. No catalogue is loaded, RFI_UNSEAL_LOCKBOX is never
set (this module refuses to run if it is), no file under data/*/sealed/ is opened.

Contents
  load()                  master table joined with the jets, one dict per (set, orbit)
  ham_coeffs(jet)         size |A_k| of the resonant Hamiltonian monomial of each resonance vector k
                          of order 3 (from the quadratic terms B of the map) and of order 4 (from
                          the cubic terms R after the quadratic step)
  tau_without(jet, K)     twist matrix with the order-3 resonances K kept in the map (their small
                          divisors do not enter the twist)
  zones(...)              borders of the resonance zones along a ray of action space
  score(...)              the one scoring function used for every candidate

Normalisation (README section 3). Eigen-coordinates u = (z_1, conj z_1, z_2, conj z_2) of the
reduced return map, Poisson bracket {z_j, conj z_j} = i sigma_j, signed action
I_j = 2 pi sigma_j |z_j|^2 conjugate to the angle phi_j in turns (z_j = |z_j| exp(2 pi i phi_j)).
Rotation vector (turns per return) nu = omega + tau I.
"""
from __future__ import annotations

import itertools
import json
import math
import os
import pathlib
import sys

os.environ.setdefault("PYTHONDONTWRITEBYTECODE", "1")
sys.dont_write_bytecode = True
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ[_k] = "1"
if os.environ.get("RFI_UNSEAL_LOCKBOX"):
    raise SystemExit("REFUSED: RFI_UNSEAL_LOCKBOX is set. Experiment 105 is development work and never unseals.")

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from scipy.stats import spearmanr  # noqa: E402

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MASTER = ROOT / "results" / "104_dev_master"
OUT = ROOT / "results" / "105_refine_widths"
TEST_LISTS = (ROOT / "results/102_round3_sets/A_candidates.json", ROOT / "results/102_round3_sets/D_candidates.json")

RUNGS = [1e-05, 3e-05, 0.0001, 0.0003, 0.001, 0.003, 0.01, 0.03, 0.1, 0.178, 0.3, 0.56, 1.0]
SETS_ALL = ("opened", "R2", "R2b", "R3", "R4", "pilot1", "pilot2")
LABEL = "v2"                      # candidate "c" of experiment 100
SEED = 20261228                   # bootstrap seed of this experiment
TURNS_MIN = 20.0                  # R2b restricted to omega_1 x N >= 20
#: frozen coefficients of the reference a * L^b (experiment 101, departure bound off, fitted on
#: the 141 linearly stable orbits of the opened family): log10 a = -1.848417..., b = -1.68
L_LOG10_A, L_B = -1.848417029456494, -1.68

#: resonance vectors, one of each pair +-k (first non-zero component positive), order 1 to 4
KLIST = [(k1, k2) for k1 in range(0, 5) for k2 in range(-4, 5)
         if 0 < abs(k1) + abs(k2) <= 4 and not (k1 == 0 and k2 < 0)]


def canon(k):
    if k[0] < 0 or (k[0] == 0 and k[1] < 0):
        return (-k[0], -k[1])
    return (k[0], k[1])


def kvec(comp, idx):
    """As rfi.normal_form._kvec: resonance vector of the monomial u^idx in component comp."""
    k = [0, 0]
    for i in idx:
        k[i // 2] += 1 if i % 2 == 0 else -1
    k[comp // 2] -= 1 if comp % 2 == 0 else -1
    return (k[0], k[1])


def sym(t):
    """Symmetrise a tensor in its lower indices (all but the first)."""
    n = t.ndim - 1
    out = np.zeros_like(t)
    perms = list(itertools.permutations(range(1, n + 1)))
    for p in perms:
        out = out + np.transpose(t, (0,) + p)
    return out / len(perms)


# ------------------------------------------------------------------------------------------------
# data
# ------------------------------------------------------------------------------------------------
def test_ids():
    """Record ids of the test orbits of the coming frozen test (text search for ids only)."""
    import re
    ids = set()
    for p in TEST_LISTS:
        ids.update(re.findall(r"[a-z_]+:[A-Za-z0-9_]+:[A-Za-z0-9_.\-]+", p.read_text()))
    return ids


def load():
    """Master table (DataFrame indexed 0..440) and a dict (set, orbit_id) -> jet arrays."""
    df = pd.read_parquet(MASTER / "dev_orbits.parquet")
    jets = {}
    for s in SETS_ALL:
        z = np.load(MASTER / "jets" / f"{s}.npz", allow_pickle=False)
        ids = [str(x) for x in z["orbit_id"]]
        for i, oid in enumerate(ids):
            jets[(s, oid)] = {k: z[k][i] for k in z.files if k != "orbit_id"}
    assert all((r.set, r.orbit_id) in jets for r in df.itertuples())
    return df, jets


# ------------------------------------------------------------------------------------------------
# resonant Hamiltonian monomials
# ------------------------------------------------------------------------------------------------
def _monomial_exponents(k):
    """Exponents (z1, conj z1, z2, conj z2) of the monomial m_k of lowest degree with resonance
    vector k (canonical k: first non-zero component positive)."""
    e = [0, 0, 0, 0]
    for m in range(2):
        if k[m] > 0:
            e[2 * m] = k[m]
        elif k[m] < 0:
            e[2 * m + 1] = -k[m]
    return e


def r_symplectic(jet):
    """Cubic terms of the map after a SYMPLECTIC quadratic step.  The code's step u = w + H2 ww is
    symplectic to second order only; the time-one flow of the cubic generating function behind H2
    is w + H2 ww + H2(w, H2 ww) + ..., and with it the cubic terms of the conjugated map are
    R - den3 * sym(H2 . H2).  Terms of order 0 (den3 = 0: the twist) do not change."""
    h3 = sym(np.einsum("cak,kbd->cabd", jet["H2"], jet["H2"]))
    return jet["R"] - jet["den3"] * h3


def ham_coeffs(jet):
    """For each canonical k of order 3 or 4: the coefficient A_k of the real resonant term
    g_k = A_k m_k(z) + conj(A_k) conj(m_k(z)) of the generating Hamiltonian, read from the map
    z_j -> lam_j (z_j + i sigma_j dg/d(conj z_j)).  Order 3: map tensor B (quadratic terms).
    Order 4: tensor r_symplectic(jet) (cubic terms after a symplectic quadratic step).  Each component z_j that occurs in
    m_k gives one estimate; returned: {k: {"A": mean modulus, "est": [moduli], "spread": relative
    spread of the estimates, "Ac": complex mean}}."""
    lam, sig = jet["lam"], jet["sigma"]
    Rs = r_symplectic(jet)
    out = {}
    for k in KLIST:
        order = abs(k[0]) + abs(k[1])
        if order not in (3, 4):
            continue
        T = jet["B"] if order == 3 else Rs
        e = _monomial_exponents(k)
        ests = []
        for j in range(2):
            # (a) m_k holds z_j^p, p > 0: conj(m_k) holds conj(z_j)^p; d/d conj z_j gives
            #     p * conj(m_k) / conj(z_j) with coefficient conj(A)
            # (b) m_k holds conj(z_j)^p: d/d conj z_j of m_k gives p * m_k / conj(z_j), coefficient A
            for which in ("a", "b"):
                ee = list(e)
                if which == "a":
                    p = e[2 * j]
                    if p == 0:
                        continue
                    cc = [ee[1], ee[0], ee[3], ee[2]]         # exponents of conj(m_k)
                    cc[2 * j + 1] -= 1
                    mono = cc
                else:
                    p = e[2 * j + 1]
                    if p == 0:
                        continue
                    ee[2 * j + 1] -= 1
                    mono = ee
                idx = tuple(i for i in range(4) for _ in range(mono[i]))
                mult = len(set(itertools.permutations(idx)))
                coef = mult * T[(2 * j,) + idx]
                val = coef / (1j * sig[j] * lam[2 * j] * p)
                ests.append(np.conj(val) if which == "a" else val)
        ests = np.array(ests)
        mod = np.abs(ests)
        out[k] = {"A": float(mod.mean()), "est": mod.tolist(), "Ac": complex(ests.mean()),
                  "spread": float((mod.max() - mod.min()) / mod.mean()) if mod.mean() > 0 and len(mod) > 1 else 0.0}
    return out


def tau_without(jet, K):
    """Twist matrix when the quadratic monomials of the order-3 resonance vectors in K are kept in
    the map (not removed by the normalising transformation), so that their small divisors do not
    enter the twist.  With Psi(w) = w + h ww and B' = the kept quadratic terms, the cubic terms of
    the conjugated map are C + 2 B(w, h ww) - 2 h(Lam w, B' ww)."""
    K = {canon(k) for k in K}
    B, C, den2, lam, sig = jet["B"], jet["C"], jet["den2"], jet["lam"], jet["sigma"]
    keep = np.zeros(B.shape, dtype=bool)
    for c in range(4):
        for i in range(4):
            for k in range(4):
                if canon(kvec(c, (i, k))) in K:
                    keep[c, i, k] = True
    h = np.where(keep, 0.0, B / den2)
    Bres = np.where(keep, B, 0.0)
    R = C + 2.0 * sym(np.einsum("jkb,kcd->jbcd", B, h)) - 2.0 * sym(np.einsum("cak,a,kbd->cabd", h, lam, Bres))
    d = np.zeros((2, 2), dtype=complex)
    for j in range(2):
        for l in range(2):
            mult = 3.0 if l == j else 6.0
            d[j, l] = mult * R[2 * j, 2 * j, 2 * l, 2 * l + 1] / lam[2 * j]
    tau = np.array([[sig[l] * d[j, l].imag / (4 * math.pi ** 2) for l in range(2)] for j in range(2)])
    return 0.5 * (tau + tau.T)


# ------------------------------------------------------------------------------------------------
# resonance lines and zones along a ray of action space
# ------------------------------------------------------------------------------------------------
def lines(omega):
    """Distinct resonance lines k.nu = k0 that have a vector of order <= 4.  A line is (k, k0)
    divided by the greatest common divisor of (k1, k2, k0); its order is |k1| + |k2| of the reduced
    vector.  Returns a list of dicts k (reduced), k0, order, d = k0 - k.omega."""
    seen, out = set(), []
    for k in KLIST:
        x = k[0] * omega[0] + k[1] * omega[1]
        k0 = int(round(x))
        g = math.gcd(math.gcd(abs(k[0]), abs(k[1])), abs(k0))
        kk, kk0 = (k[0] // g, k[1] // g), k0 // g
        if (kk, kk0) in seen:
            continue
        seen.add((kk, kk0))
        out.append({"k": kk, "k0": kk0, "order": abs(kk[0]) + abs(kk[1]),
                    "d": kk0 - (kk[0] * omega[0] + kk[1] * omega[1])})
    return out


RHO_GRID = np.logspace(-8, 1.5, 3801)        # 0.0025 dex per step


def _first_interval(g):
    """g: values on RHO_GRID; inside where g <= 0.  Returns (rho_in, rho_out) of the first
    interval, log-linearly interpolated; (inf, inf) when never inside; rho_out = inf when the
    interval reaches the end of the grid."""
    ins = g <= 0
    if not ins.any():
        return math.inf, math.inf
    lr = np.log(RHO_GRID)
    i0 = int(np.argmax(ins))
    if i0 == 0:
        rin = RHO_GRID[0]
    else:
        t = g[i0 - 1] / (g[i0 - 1] - g[i0])
        rin = math.exp(lr[i0 - 1] + t * (lr[i0] - lr[i0 - 1]))
    rest = ~ins[i0:]
    if not rest.any():
        return rin, math.inf
    i1 = i0 + int(np.argmax(rest))
    t = g[i1 - 1] / (g[i1 - 1] - g[i1])
    rout = math.exp(lr[i1 - 1] + t * (lr[i1] - lr[i1 - 1]))
    return rin, rout


def zones(omega, sigma, tau, kap, A, tau_k=None, xterm=False, widths=True):
    """Resonance zones along the ray I_j(rho) = 2 pi sigma_j kap_j rho^2 (raw units), i.e.
    |z_j|^2 = kap_j rho^2.

    For a line (k, k0) of order n with resonant coefficient A_k (orders 3 and 4):
        F(rho)   = 2 |A_k| kap_1^(|k1|/2) kap_2^(|k2|/2) rho^n        amplitude of the resonant term
        M        = k . tau k                                           curvature along k
        inside   when |d - a rho^2| <= 2 sqrt(F |M|) [+ X]             (pendulum, frequency form)
        a        = k . tau (2 pi sigma kap)
        X        = F |sum_j k_j |k_j| / (2 I_j)|  (only with xterm: shift of the fixed points by the
                   amplitude dependence of F)
    Lines of order 1 and 2 have no width here: centre only, rho_c = sqrt(d / a) when d / a > 0.
    tau_k: optional dict line-vector -> twist matrix to use for that line (order-3 lines with
    their own small divisor taken out).  Returns a list of dicts per line."""
    e = 2 * math.pi * np.asarray(sigma, float) * np.asarray(kap, float)
    out = []
    r = RHO_GRID
    for ln in lines(omega):
        k, n, d = ln["k"], ln["order"], ln["d"]
        t = tau if tau_k is None or k not in tau_k else tau_k[k]
        kv = np.array(k, float)
        a = float(kv @ t @ e)
        M = float(kv @ t @ kv)
        rc = math.sqrt(d / a) if a != 0 and d / a > 0 else math.inf
        rec = dict(ln, a=a, M=M, rho_c=rc, A=None, F1=None, W=None, rho_in=rc, rho_out=rc)
        if n in (3, 4) and widths and k in A:
            Ak = A[k]["A"]
            f = 2 * Ak * kap[0] ** (abs(k[0]) / 2) * kap[1] ** (abs(k[1]) / 2)
            W = 2 * math.sqrt(f * abs(M))
            g = np.abs(d - a * r * r) - W * r ** (n / 2)
            X = 0.0
            if xterm:
                # F * sum_j k_j |k_j| / (2 I_j); a mode with kap_j = 0 that the line involves makes F = 0
                s = sum(k[j] * abs(k[j]) / (2 * e[j]) for j in range(2) if k[j] != 0 and e[j] != 0)
                X = f * abs(s)
                g = g - X * r ** (n - 2)
            rin, rout = _first_interval(g)
            rec.update(A=Ak, F1=f, W=W, X=X, rho_in=rin, rho_out=rout)
        out.append(rec)
    return out


# ------------------------------------------------------------------------------------------------
# scoring: one function for every candidate
# ------------------------------------------------------------------------------------------------
SCORE_SETS = ("opened", "R4", "pilot2", "R3", "R2b", "R2b_turns20")
TRANSFER_SETS = ("opened", "R4", "pilot2", "R3", "R2b_turns20")


def set_mask(df, name):
    if name == "R2b_turns20":
        return ((df["set"] == "R2b") & (df["turns_slow_angle"] >= TURNS_MIN)).to_numpy()
    return (df["set"] == name).to_numpy()


def _share_matrix(df):
    cols = [f"share_{LABEL}_final_r{i:02d}" for i in range(len(RUNGS))]
    return df[cols].to_numpy(float)


def score(df, pred, n_boot=2000, seed=SEED):
    """Score a predicted radius (array aligned with df; inf = 'no limit found', nan = undefined).

    Per set of SCORE_SETS:
      n, n_inside (measured rho_50 inside the ladder, code 0), n_undefined (pred nan),
      n_inf (pred inf); med, p16, p84 of log10(measured rho_50 / pred) over inside orbits with a
      finite prediction; half = (p84 - p16) / 2;
      spearman of pred with the coded rho_50 over all orbits with a defined prediction (a censored
      radius enters with its coded value; inf enters as the largest rank), with a 95 % bootstrap
      interval over orbits; spearman_inside: the same over the inside orbits only;
      near_n, near_acc: (orbit, rung) pairs with |log10(rung / coded rho_50)| <= 0.5; share of them
      for which [rung <= pred] equals Z = [share >= 1/2] (label v2, final horizon).
    Transfer (over TRANSFER_SETS):
      med_range, med_sd: range and standard deviation of the per-set medians;
      pooled_med_w, pooled_half_w: median of the pooled log ratios and half the 16-84 % width about
      it, every set weighted equally; pooled_rms_w: weighted root mean square about the pooled
      median; pooled_half_unw: the same half width with every orbit weighted equally;
      the same with R2b (all) in place of R2b_turns20 under key transfer_R2b_all."""
    pred = np.asarray(pred, float)
    rho50 = df[f"rho50_{LABEL}_final"].to_numpy(float)
    code = df[f"rho50_code_{LABEL}_final"].to_numpy(int)
    shares = _share_matrix(df)
    rng = np.random.default_rng(seed)
    out = {"sets": {}}
    logs = {}
    for name in SCORE_SETS:
        m = set_mask(df, name)
        p, r, c, sh = pred[m], rho50[m], code[m], shares[m]
        defined = ~np.isnan(p)
        ins = (c == 0) & defined & np.isfinite(p) & (p > 0)
        lr = np.log10(r[ins] / p[ins])
        logs[name] = lr
        rec = {"n": int(m.sum()), "n_inside": int((c == 0).sum()), "n_undefined": int((~defined).sum()),
               "n_inf": int(np.isinf(p).sum()), "n_ratio": int(ins.sum())}
        if len(lr):
            q = np.percentile(lr, [16, 50, 84])
            rec.update(med=float(q[1]), p16=float(q[0]), p84=float(q[2]), half=float((q[2] - q[0]) / 2),
                       within2=float(np.mean(np.abs(lr - q[1]) <= math.log10(2))),
                       n_off3=int(np.sum(np.abs(lr) > math.log10(3))))
        else:
            rec.update(med=None, p16=None, p84=None, half=None, within2=None, n_off3=None)
        # Spearman
        pp = np.where(np.isinf(p), 1e30, p)
        d = defined
        if d.sum() >= 4 and np.unique(pp[d]).size > 1 and np.unique(r[d]).size > 1:
            rs = float(spearmanr(pp[d], r[d]).statistic)
            idx = np.flatnonzero(d)
            bs = []
            for _ in range(n_boot):
                ii = rng.choice(idx, size=len(idx), replace=True)
                if np.unique(pp[ii]).size > 1 and np.unique(r[ii]).size > 1:
                    bs.append(spearmanr(pp[ii], r[ii]).statistic)
            lo, hi = np.percentile(bs, [2.5, 97.5]) if bs else (np.nan, np.nan)
            rec.update(spearman=rs, spearman_lo=float(lo), spearman_hi=float(hi))
        else:
            rec.update(spearman=None, spearman_lo=None, spearman_hi=None)
        rec["spearman_inside"] = (float(spearmanr(pp[ins], r[ins]).statistic)
                                  if ins.sum() >= 4 and np.unique(pp[ins]).size > 1 else None)
        # near pairs
        lrung = np.log10(np.array(RUNGS))[None, :]
        near = (np.abs(lrung - np.log10(r)[:, None]) <= 0.5) & ~np.isnan(sh) & defined[:, None]
        Z = sh >= 0.5
        P = np.array(RUNGS)[None, :] <= p[:, None]
        ok = (Z == P)
        rec["near_n"] = int(near.sum())
        rec["near_acc"] = float(ok[near].mean()) if near.any() else None
        allp = ~np.isnan(sh) & defined[:, None]
        rec["all_pairs_n"] = int(allp.sum())
        rec["all_pairs_acc"] = float(ok[allp].mean()) if allp.any() else None
        out["sets"][name] = rec

    def transfer(names):
        meds = [out["sets"][s]["med"] for s in names if out["sets"][s]["med"] is not None]
        if len(meds) < 2:
            return None
        vals = np.concatenate([logs[s] for s in names])
        w = np.concatenate([np.full(len(logs[s]), 1.0 / max(len(logs[s]), 1)) for s in names])
        o = np.argsort(vals)
        cw = np.cumsum(w[o]) / w.sum()
        wq = lambda q: float(vals[o][min(np.searchsorted(cw, q), len(vals) - 1)])
        pm = wq(0.5)
        return {"sets": list(names), "n_sets": len(meds), "med_range": float(max(meds) - min(meds)),
                "med_sd": float(np.std(meds, ddof=1)), "pooled_med_w": pm,
                "pooled_half_w": float((wq(0.84) - wq(0.16)) / 2),
                "pooled_rms_w": float(math.sqrt(np.sum(w * (vals - pm) ** 2) / w.sum())),
                "pooled_med_unw": float(np.median(vals)),
                "pooled_half_unw": float((np.percentile(vals, 84) - np.percentile(vals, 16)) / 2),
                "n_orbits": int(len(vals))}
    out["transfer"] = transfer(TRANSFER_SETS)
    out["transfer_R2b_all"] = transfer(("opened", "R4", "pilot2", "R3", "R2b"))
    out["transfer_liliao"] = transfer(("opened", "R4", "pilot2", "R3"))
    return out


def fmt(x, nd=2):
    return "-" if x is None or (isinstance(x, float) and not math.isfinite(x)) else f"{x:.{nd}f}"


def score_row(name, sc):
    """One markdown row: per-set median [p16, p84], Spearman, near accuracy; transfer."""
    cells = [name]
    for s in SCORE_SETS:
        r = sc["sets"][s]
        cells.append(f"{fmt(r['med'])} [{fmt(r['p16'])}, {fmt(r['p84'])}] n={r['n_ratio']}")
    t = sc["transfer"]
    cells.append(f"{fmt(t['med_range'])} / {fmt(t['med_sd'])}" if t else "-")
    cells.append(f"{fmt(t['pooled_half_w'])} / {fmt(t['pooled_rms_w'])}" if t else "-")
    return "| " + " | ".join(cells) + " |"


def dump(obj, path):
    def conv(o):
        if isinstance(o, (np.floating,)):
            return float(o)
        if isinstance(o, (np.integer,)):
            return int(o)
        if isinstance(o, np.ndarray):
            return o.tolist()
        if isinstance(o, complex):
            return [o.real, o.imag]
        raise TypeError(type(o))
    pathlib.Path(path).write_text(json.dumps(obj, indent=1, default=conv, allow_nan=True))


def transfer_boot(df, preds, ref, names=TRANSFER_SETS, n_boot=1000, seed=SEED + 1):
    """Paired bootstrap of the transfer scores.  Orbits are resampled with replacement inside each
    set, the same resample for every candidate.  Returns {candidate: {metric: [point, lo, hi],
    metric + "_minus_ref": [point, lo, hi]}} for metric in med_range, med_sd, pooled_half_w."""
    rho50 = df[f"rho50_{LABEL}_final"].to_numpy(float)
    code = df[f"rho50_code_{LABEL}_final"].to_numpy(int)
    idx = {s: np.flatnonzero(set_mask(df, s)) for s in names}
    logs = {}
    for c, p in preds.items():
        p = np.asarray(p, float)
        with np.errstate(divide="ignore", invalid="ignore"):
            lr = np.log10(rho50 / p)
        lr[(code != 0) | ~np.isfinite(lr)] = np.nan
        logs[c] = lr

    def metrics(sel):
        out = {}
        for c, lr in logs.items():
            parts = [lr[sel[s]] for s in names]
            parts = [x[~np.isnan(x)] for x in parts]
            if min(len(x) for x in parts) < 3:
                out[c] = (np.nan, np.nan, np.nan)
                continue
            meds = [np.median(x) for x in parts]
            vals = np.concatenate(parts)
            w = np.concatenate([np.full(len(x), 1.0 / len(x)) for x in parts])
            o = np.argsort(vals)
            cw = np.cumsum(w[o]) / w.sum()
            q16, q84 = (vals[o][min(np.searchsorted(cw, q), len(vals) - 1)] for q in (0.16, 0.84))
            out[c] = (max(meds) - min(meds), float(np.std(meds, ddof=1)), (q84 - q16) / 2)
        return out
    point = metrics(idx)
    rng = np.random.default_rng(seed)
    boots = {c: [] for c in logs}
    for _ in range(n_boot):
        sel = {s: rng.choice(idx[s], size=len(idx[s]), replace=True) for s in names}
        m = metrics(sel)
        for c in logs:
            boots[c].append(m[c])
    res = {}
    rb = np.array(boots[ref])
    for c in logs:
        b = np.array(boots[c])
        rec = {}
        for j, name in enumerate(("med_range", "med_sd", "pooled_half_w")):
            lo, hi = np.nanpercentile(b[:, j], [2.5, 97.5])
            rec[name] = [float(point[c][j]), float(lo), float(hi)]
            dlo, dhi = np.nanpercentile(b[:, j] - rb[:, j], [2.5, 97.5])
            rec[name + "_minus_ref"] = [float(point[c][j] - point[ref][j]), float(dlo), float(dhi)]
        res[c] = rec
    return res


def near_boot(df, preds, ref, names=TRANSFER_SETS, n_boot=1000, seed=SEED + 2):
    """Paired bootstrap (orbits resampled inside each set) of the near-pair accuracy of T4.
    Returns {candidate: {set: [acc, lo, hi], set + "_minus_ref": [diff, lo, hi], "mean_sets": ...}};
    mean_sets is the unweighted mean of the per-set accuracies over `names`."""
    rho50 = df[f"rho50_{LABEL}_final"].to_numpy(float)
    sh = _share_matrix(df)
    rungs = np.array(RUNGS)
    near = (np.abs(np.log10(rungs)[None, :] - np.log10(rho50)[:, None]) <= 0.5) & ~np.isnan(sh)
    Z = sh >= 0.5
    n_near = near.sum(axis=1)
    ok = {}
    for c, p in preds.items():
        p = np.asarray(p, float)
        P = rungs[None, :] <= p[:, None]
        ok[c] = ((P == Z) & near).sum(axis=1)
    idx = {s: np.flatnonzero(set_mask(df, s)) for s in names}

    def acc(sel):
        out = {}
        for c in preds:
            a = [ok[c][sel[s]].sum() / max(n_near[sel[s]].sum(), 1) for s in names]
            out[c] = a + [float(np.mean(a))]
        return out
    point = acc(idx)
    rng = np.random.default_rng(seed)
    boots = {c: [] for c in preds}
    for _ in range(n_boot):
        sel = {s: rng.choice(idx[s], size=len(idx[s]), replace=True) for s in names}
        a = acc(sel)
        for c in preds:
            boots[c].append(a[c])
    res = {}
    rb = np.array(boots[ref])
    keys = list(names) + ["mean_sets"]
    for c in preds:
        b = np.array(boots[c])
        rec = {}
        for j, k in enumerate(keys):
            lo, hi = np.percentile(b[:, j], [2.5, 97.5])
            rec[k] = [float(point[c][j]), float(lo), float(hi)]
            dlo, dhi = np.percentile(b[:, j] - rb[:, j], [2.5, 97.5])
            rec[k + "_minus_ref"] = [float(point[c][j] - point[ref][j]), float(dlo), float(dhi)]
        res[c] = rec
    return res
